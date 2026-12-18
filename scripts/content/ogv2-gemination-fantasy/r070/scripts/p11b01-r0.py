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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def draw_red_dye_wool_tub() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    def put(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < 32 and 0 <= y < 32:
            px[x, y] = color

    def hline(x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(x1, x2 + 1):
            put(x, y, color)

    cedar = RAMPS["cedar"]
    steel = RAMPS["steel"]
    cream = RAMPS["cream"]
    maple = RAMPS["maple"]
    red = RAMPS["red"]
    pink = RAMPS["pink"]
    asphalt = RAMPS["asphalt"]

    # Geometry definitions for a 3/4 coopered pale wooden dye tub
    rim_outer = {
        6: (11, 20),
        7: (8, 23),
        8: (6, 25),
        9: (4, 27),
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
        13: (4, 27),
        14: (6, 25),
        15: (8, 23),
        16: (11, 20),
    }

    rim_inner = {
        8: (11, 20),
        9: (8, 23),
        10: (6, 25),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
        14: (11, 20),
    }

    body_span = {
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
        28: (12, 19),
    }

    # 1. Soft opaque contact shadow under the tub (offset slightly bottom-right)
    hline(6, 26, 26, asphalt[1])
    hline(7, 26, 27, asphalt[1])
    hline(8, 25, 27, asphalt[0])
    hline(9, 25, 28, asphalt[1])
    hline(10, 23, 28, asphalt[0])
    hline(11, 22, 29, asphalt[1])
    hline(12, 20, 29, asphalt[0])

    # Helper to query rim lower limit per column
    def rim_bot_at(x: int) -> int:
        vals = [y for y, (xl, xr) in rim_outer.items() if xl <= x <= xr]
        return max(vals) if vals else -1

    def in_body(x: int, y: int) -> bool:
        if y not in body_span:
            return False
        xl, xr = body_span[y]
        return xl <= x <= xr

    # 2. Coopered pale cedar tub front wall & vertical staves
    stave_seams = {7, 11, 15, 19, 23}
    for y, (xl, xr) in body_span.items():
        for x in range(xl, xr + 1):
            is_edge = (x == xl) or (x == xr) or (not in_body(x, y + 1))
            if is_edge:
                put(x, y, cedar[0])
                continue

            if x <= 6:
                idx = 4
            elif x <= 10:
                idx = 6 if (x in (8, 9) and y <= 22) else 5
            elif x <= 14:
                idx = 5 if (x == 12 and y <= 21) else 4
            elif x <= 18:
                idx = 3
            elif x <= 22:
                idx = 2
            else:
                idx = 1

            # Vertical stave seams
            if x in stave_seams:
                idx = max(1, idx - 2) if x < 23 else 0
            # Subtle wood grain modulation
            elif (x + y * 3) % 7 == 0 and 8 <= x <= 21:
                idx = max(1, idx - 1)

            # Cast shadow immediately under front wooden rim
            rb = rim_bot_at(x)
            if y == rb + 1:
                idx = max(1, idx - 2)

            put(x, y, cedar[idx])

    # 3. Two curved steel hoops wrapping around the coopered staves
    arch_offsets = [0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 3, 3]
    for x in range(4, 28):
        dx_idx = min(11, int(abs(x - 15.5)))
        arch = arch_offsets[dx_idx]
        for base_y in (18, 24):
            yt = base_y - arch
            yb = base_y + 1 - arch
            for hy, is_top in ((yt, True), (yb, False)):
                if not in_body(x, hy):
                    continue
                # Do not overwrite bottom wood outline of the tub
                if not in_body(x, hy + 1):
                    continue
                # Do not draw above the top rim front lip
                if hy <= rim_bot_at(x):
                    continue
                xl, xr = body_span[hy]
                if x == xl or x == xr:
                    put(x, hy, steel[0])
                elif is_top:
                    if x in (8, 9):
                        put(x, hy, steel[6])
                    elif x <= 11:
                        put(x, hy, steel[5])
                    elif x <= 17:
                        put(x, hy, steel[4])
                    elif x <= 21:
                        put(x, hy, steel[3])
                    elif x <= 24:
                        put(x, hy, steel[2])
                    else:
                        put(x, hy, steel[1])
                else:
                    if x <= 11:
                        put(x, hy, steel[2])
                    elif x <= 18:
                        put(x, hy, steel[1])
                    else:
                        put(x, hy, steel[0])

            # Small metallic rivets on the hoops
            if x == 10 and in_body(x, yt) and yt > rim_bot_at(x):
                put(x, yt, steel[6])
                if in_body(x, yb) and in_body(x, yb + 1):
                    put(x, yb, steel[0])
            elif x == 21 and in_body(x, yt) and yt > rim_bot_at(x):
                put(x, yt, steel[4])
                if in_body(x, yb) and in_body(x, yb + 1):
                    put(x, yb, steel[0])

    # 4. Tub top elliptical wooden rim & inner wooden wall above waterline
    def in_rim_outer(x: int, y: int) -> bool:
        if y not in rim_outer:
            return False
        xl, xr = rim_outer[y]
        return xl <= x <= xr

    for y, (xl, xr) in rim_outer.items():
        for x in range(xl, xr + 1):
            if y in rim_inner and rim_inner[y][0] <= x <= rim_inner[y][1]:
                continue

            is_outer_sil = (
                (not in_rim_outer(x, y - 1) and y <= 11)
                or (x == xl)
                or (x == xr)
            )
            is_front_lip = not in_rim_outer(x, y + 1) and y >= 12

            if is_outer_sil:
                put(x, y, cedar[0])
            elif is_front_lip:
                put(x, y, cedar[1] if x < 15 else cedar[0])
            else:
                if x <= 12 and y <= 12:
                    put(x, y, cedar[6] if (x + y) % 3 != 0 else cedar[5])
                elif x <= 18:
                    put(x, y, cedar[5] if x <= 15 else cedar[4])
                elif x <= 23:
                    put(x, y, cedar[3])
                else:
                    put(x, y, cedar[2])

    # Inner wooden back/side wall visible above the liquid level (reversed cylinder lighting)
    for x in range(11, 21):
        put(x, 8, cedar[1] if x <= 15 else cedar[2])
    for x in range(8, 24):
        if x <= 10:
            put(x, 9, cedar[1])
        elif x >= 21:
            put(x, 9, cedar[3])
    put(6, 10, cedar[1])
    put(7, 10, cedar[1])
    put(24, 10, cedar[3])
    put(25, 10, cedar[4])

    # 5. Deep red dye liquid bath filling the tub interior
    dye_spans = {
        9: (11, 20),
        10: (8, 23),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
        14: (11, 20),
    }
    for y, (xl, xr) in dye_spans.items():
        for x in range(xl, xr + 1):
            if y == 9 or x <= xl + 1:
                put(x, y, maple[0])
            elif x >= 18 and 11 <= y <= 13:
                put(x, y, maple[3] if (20 <= x <= 22 and y == 12) else maple[2])
            elif y == 14:
                put(x, y, maple[1] if x <= 15 else maple[2])
            else:
                put(x, y, maple[1])

    # Horizontal glossy surface ripples so the dye bath reads unmistakably as liquid
    put(7, 11, maple[3])
    put(8, 11, pink[3])
    put(9, 11, maple[4])
    put(8, 12, maple[3])
    put(9, 12, maple[2])

    put(20, 11, maple[3])
    put(21, 11, pink[3])
    put(22, 11, pink[3])
    put(23, 11, maple[4])
    put(19, 12, maple[3])
    put(20, 12, maple[3])
    put(21, 12, maple[4])

    # 6. Pale cream end of the coiled wool skein piled high at the back (3 parallel twisted coils)
    # Subtle shadow cast by the high cream pile onto the back-right rim
    put(17, 7, cedar[3])
    put(18, 7, cedar[3])
    put(18, 8, cedar[1])

    cream_rows = {
        3: [
            (10, cream[0]), (11, cream[0]), (12, cream[0]), (13, cream[0]),
        ],
        4: [
            (8, cream[0]), (9, cream[0]),
            (10, cream[6]), (11, cream[6]), (12, cream[5]),
            (13, cream[0]),
            (14, cream[0]), (15, cream[0]),
        ],
        5: [
            (7, cream[0]),
            (8, cream[6]), (9, cream[6]),
            (10, cream[1]),
            (11, cream[6]), (12, cream[5]), (13, cream[4]),
            (14, cream[1]),
            (15, cream[5]), (16, cream[0]),
        ],
        6: [
            (7, cream[0]),
            (8, cream[6]), (9, cream[4]),
            (10, cream[1]),
            (11, cream[5]), (12, cream[4]), (13, cream[3]),
            (14, cream[1]),
            (15, cream[5]), (16, cream[3]), (17, cream[0]),
        ],
        7: [
            (7, cream[0]),
            (8, cream[5]), (9, cream[3]),
            (10, cream[1]),
            (11, cream[6]), (12, cream[5]), (13, cream[3]),
            (14, cream[1]),
            (15, cream[4]), (16, cream[2]), (17, cream[0]),
        ],
        8: [
            (7, cream[0]),
            (8, cream[4]), (9, cream[2]),
            (10, cream[1]),
            (11, cream[5]), (12, cream[4]), (13, cream[2]),
            (14, cream[1]),
            (15, cream[4]), (16, cream[2]), (17, cream[0]),
        ],
        9: [
            (8, cream[0]),
            (9, cream[4]), (10, cream[3]),
            (11, cream[1]),
            (12, cream[5]), (13, cream[3]),
            (14, cream[1]),
            (15, cream[3]), (16, cream[2]), (17, cream[0]),
        ],
        # Straight horizontal waterline wicking row where the cream coils enter the dye bath
        10: [
            (9, maple[0]),
            (10, pink[3]),
            (11, pink[1]),
            (12, pink[4]), (13, pink[3]),
            (14, pink[1]),
            (15, pink[3]), (16, red[2]),
            (17, maple[0]),
        ],
    }
    for y, row_pixels in cream_rows.items():
        for x, col in row_pixels:
            put(x, y, col)

    # 7. Submerged wool skein curving through the deep red dye bath + immersion ripples
    submerged_rows = {
        11: [
            (10, pink[3]),
            (11, red[2]), (12, red[2]),
            (13, maple[1]),
            (14, red[2]), (15, maple[3]),
            (16, maple[1]), (17, maple[0]),
            (18, maple[4]),
        ],
        12: [
            (11, maple[3]),
            (12, maple[0]),
            (13, maple[2]), (14, maple[2]),
            (15, maple[0]),
            (16, maple[2]), (17, maple[2]),
            (18, maple[0]),
        ],
        13: [
            (12, pink[3]),
            (13, maple[0]),
            (14, red[2]), (15, red[2]),
            (16, maple[1]),
            (17, red[2]), (18, maple[3]),
            (19, maple[0]),
            (20, maple[4]),
        ],
    }
    for y, row_pixels in submerged_rows.items():
        for x, col in row_pixels:
            put(x, y, col)

    # 8. Wet cast shadow on front staves/hoops behind & right of overhanging red skein
    # Keep (16..17, 22..23) warm shaded cedar so the hollow loop window reads clearly!
    put(16, 22, cedar[3])
    put(17, 22, cedar[2])
    put(16, 23, cedar[3])
    put(17, 23, cedar[2])

    shadow_coords = [
        (21, 16), (21, 17), (20, 17), (21, 19), (20, 20),
        (21, 21), (21, 22), (21, 23), (21, 24), (20, 25),
        (19, 26), (17, 27), (18, 27),
    ]
    for sx, sy in shadow_coords:
        if in_body(sx, sy):
            cur = px[sx, sy]
            if cur in steel:
                put(sx, sy, steel[0])
            else:
                put(sx, sy, cedar[1])

    # 9. Dye-red twisted skein end flopping over the front rim in a braided yarn loop
    red_skein_rows = {
        14: [
            (14, maple[0]), (15, red[3]), (16, red[2]),
            (17, maple[1]), (18, red[3]), (19, maple[0]),
        ],
        15: [
            (13, maple[0]), (14, red[4]), (15, red[4]), (16, red[2]),
            (17, maple[1]), (18, red[3]), (19, red[2]), (20, maple[0]),
        ],
        16: [
            (13, maple[0]), (14, red[3]), (15, red[4]), (16, red[3]),
            (17, red[1]), (18, maple[1]), (19, red[2]), (20, maple[0]),
        ],
        17: [
            (13, maple[0]), (14, red[3]), (15, red[2]),
            (16, maple[1]), (17, red[3]), (18, red[2]), (19, maple[0]),
        ],
        18: [
            (14, maple[0]), (15, red[4]), (16, red[3]),
            (17, maple[1]), (18, red[2]), (19, red[1]), (20, maple[0]),
        ],
        19: [
            (13, maple[0]), (14, red[3]), (15, red[3]), (16, red[2]),
            (17, red[1]), (18, maple[1]), (19, red[2]), (20, maple[0]),
        ],
        20: [
            (14, maple[0]), (15, red[3]), (16, maple[1]),
            (17, red[3]), (18, red[2]), (19, maple[0]),
        ],
        21: [
            (13, maple[0]), (14, red[4]), (15, red[2]), (16, maple[0]),
            (17, maple[0]), (18, red[3]), (19, red[1]), (20, maple[0]),
        ],
        # Open skein hank loop at y=22..23 (x=16..17 reveals cedar wood staves behind loop)
        22: [
            (13, maple[0]), (14, red[3]), (15, maple[0]),
            (18, maple[0]), (19, red[2]), (20, maple[0]),
        ],
        23: [
            (13, maple[0]), (14, red[3]), (15, maple[0]),
            (18, maple[0]), (19, red[2]), (20, maple[0]),
        ],
        24: [
            (13, maple[0]), (14, red[3]), (15, red[2]), (16, maple[0]),
            (17, maple[0]), (18, red[2]), (19, red[1]), (20, maple[0]),
        ],
        25: [
            (14, maple[0]), (15, red[3]), (16, red[2]),
            (17, maple[1]), (18, red[1]), (19, maple[0]),
        ],
        26: [
            (15, maple[0]), (16, red[2]), (17, maple[0]), (18, maple[0]),
        ],
        # Glistening red dye drop dripping from the bottom of the wet skein loop
        27: [
            (16, red[3]),
        ],
        28: [
            (16, maple[0]),
        ],
        # Small fallen dye splash on the ground contact shadow
        29: [
            (18, red[2]), (19, maple[0]),
        ],
    }
    for y, row_pixels in red_skein_rows.items():
        for x, col in row_pixels:
            put(x, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_red_dye_wool_tub()
    validate_sprite(sprite, (32, 32))

    out_path = os.path.join(out_dir, "fa-red-dye-wool-tub.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()