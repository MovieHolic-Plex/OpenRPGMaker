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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)
    else:
        raise ValueError(f"Pixel out of bounds: ({x}, {y}) for size {img.size}")


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def fill_rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, color)


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_w, idx // expected_w
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % expected_w, idx // expected_w
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_whale_tail_desk() -> Image.Image:
    """48x32 px: Blue-gray whale-tail reading table on a thick oak pedestal with a closed cream folio."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    tile = PAL["tile"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    white = PAL["white"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the oak pedestal
    hline(img, 14, 34, 27, pave[0])
    hline(img, 12, 36, 28, pave[0])
    hline(img, 14, 35, 28, ink[0])
    hline(img, 12, 36, 29, pave[0])
    hline(img, 14, 34, 29, ink[0])
    hline(img, 15, 33, 30, pave[0])
    hline(img, 18, 30, 30, ink[0])

    # 2. Thick oak pedestal (stepped 3/4 flared plinth + heavy fluted trunk)
    # Flared base plinth (y=25..29, x=13..34)
    hline(img, 15, 32, 25, wood[0])
    hline(img, 14, 33, 26, wood[0])
    for x in range(15, 33):
        if x < 21:
            c = cedar[5] if x < 18 else wood[6]
        elif x < 27:
            c = wood[5]
        else:
            c = wood[3]
        put(img, x, 26, c)

    for y in (27, 28):
        put(img, 13, y, wood[0])
        put(img, 34, y, wood[0])
        for x in range(14, 34):
            if x < 17:
                c = wood[5] if y == 27 else wood[4]
            elif x < 23:
                c = wood[6] if y == 27 else wood[5]
            elif x < 29:
                c = wood[4] if y == 27 else wood[3]
            else:
                c = wood[2] if y == 27 else wood[1]
            put(img, x, y, c)
    hline(img, 14, 33, 29, wood[0])

    # Thick oak trunk (x=17..30, y=15..25)
    for y in range(15, 26):
        put(img, 17, y, wood[0])
        put(img, 30, y, wood[0])
        for x in range(18, 30):
            if x == 18:
                c = wood[4]
            elif x in (19, 20):
                c = wood[6] if (x + y) % 5 != 0 else wood[5]
            elif x in (21, 22, 23):
                c = wood[5] if (x * 3 + y) % 6 != 0 else wood[4]
            elif x in (24, 25, 26):
                c = wood[4] if (x + y) % 5 != 0 else wood[3]
            elif x in (27, 28):
                c = wood[2]
            else:
                c = wood[1]
            put(img, x, y, c)

    # Carved recessed panel detail on front of oak pedestal (x=21..26, y=19..23)
    hline(img, 21, 26, 19, wood[2])
    vline(img, 21, 19, 23, wood[2])
    hline(img, 22, 26, 23, wood[5])
    vline(img, 26, 20, 23, wood[5])
    fill_rect(img, 22, 20, 25, 22, wood[4])
    put(img, 22, 20, wood[3])
    put(img, 24, 21, wood[5])

    # Molding collar & cast shadow under the whale-tail tabletop overhang (y=16..18)
    hline(img, 16, 31, 16, wood[0])
    hline(img, 16, 31, 17, wood[0])
    put(img, 16, 18, wood[0])
    put(img, 31, 18, wood[0])
    for x in range(17, 31):
        put(img, x, 18, wood[1] if x >= 23 else wood[2])
    hline(img, 25, 29, 19, wood[1])

    # 3. Blue-gray whale-tail reading table top
    # Column map xm in 1..23 -> (y_top, y_bot, front_thickness)
    whale_cols = {
        1: (4, 5, 1),
        2: (3, 6, 2),
        3: (3, 8, 2),
        4: (2, 9, 3),
        5: (2, 10, 3),
        6: (2, 11, 3),
        7: (2, 11, 3),
        8: (2, 12, 3),
        9: (2, 12, 3),
        10: (2, 13, 3),
        11: (2, 13, 3),
        12: (2, 14, 3),
        13: (2, 14, 3),
        14: (2, 14, 3),
        15: (2, 14, 3),
        16: (3, 14, 3),
        17: (3, 14, 3),
        18: (4, 13, 3),
        19: (5, 13, 3),
        20: (6, 13, 3),
        21: (7, 13, 3),
        22: (8, 14, 3),
        23: (9, 14, 3),
    }

    def col_bounds(x: int) -> tuple[int, int, int]:
        xm = x if x <= 23 else 47 - x
        return whale_cols[xm]

    table_mask: set[tuple[int, int]] = set()
    top_plane_mask: set[tuple[int, int]] = set()
    for x in range(1, 47):
        yt, yb, th = col_bounds(x)
        for y in range(yt, yb + 1):
            top_plane_mask.add((x, y))
            table_mask.add((x, y))
        for y in range(yb + 1, yb + th + 1):
            table_mask.add((x, y))

    # Paint top surface and 3D front rim
    for x in range(1, 47):
        yt, yb, th = col_bounds(x)
        y_end = yb + th
        for y in range(yt, y_end + 1):
            is_outer = any(
                (x + dx, y + dy) not in table_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outer:
                put(img, x, y, tile[0])
                continue

            if y <= yb:
                # Top horizontal reading surface
                if y == yt + 1 and (x <= 18 or (24 <= x <= 38)):
                    c = tile[6] if x <= 16 or (24 <= x <= 31) else tile[5]
                elif y == yb:
                    # Front bevel edge highlight catching top-left light
                    if x < 18:
                        c = tile[6]
                    elif x < 33:
                        c = tile[5]
                    else:
                        c = tile[4]
                else:
                    light_val = (46 - x) * 0.55 + (15 - y) * 1.35
                    if light_val > 32:
                        c = tile[5]
                    elif light_val > 19:
                        c = tile[4]
                    else:
                        c = tile[3]
                put(img, x, y, c)
            else:
                # Vertical front edge thickness of tabletop
                if x < 12:
                    c = tile[3] if y == yb + 1 else tile[2]
                elif x < 28:
                    c = tile[2]
                else:
                    c = tile[2] if y == yb + 1 and x < 37 else tile[1]
                put(img, x, y, c)

    # Subtle surface grain / sheen streaks across both broad lobes
    hline(img, 6, 13, 5, tile[6])
    hline(img, 8, 16, 8, tile[5])
    hline(img, 10, 17, 11, tile[4])
    hline(img, 32, 41, 4, tile[5])
    hline(img, 19, 23, 11, tile[4])

    # 4. Closed cream folio resting on the right lobe (x=29..38, y=5..10)
    # Subtle contact shadow from folio on the blue-gray surface
    hline(img, 30, 39, 11, tile[2])
    vline(img, 39, 6, 11, tile[2])

    # Folio dark cream outline
    hline(img, 29, 38, 5, cream[0])
    hline(img, 29, 38, 10, cream[0])
    vline(img, 29, 5, 10, cream[0])
    vline(img, 38, 5, 10, cream[0])

    # Bound spine on left side of folio (x=30, y=6..9)
    put(img, 30, 6, cream[4])
    put(img, 30, 7, cream[6])  # raised spine band
    put(img, 30, 8, cream[3])
    put(img, 30, 9, cream[5])  # raised spine band

    # Folio top cover (x=31..37, y=6..8)
    for y in range(6, 9):
        for x in range(31, 38):
            if y == 6 and x <= 35:
                c = cream[6]
            elif x + y <= 41:
                c = cream[5]
            else:
                c = cream[4]
            put(img, x, y, c)
    # Embossed central library crest on folio cover
    put(img, 33, 7, cream[3])
    put(img, 34, 7, cream[2])

    # Closed front page-block thickness (x=31..37, y=9) with tiny clasp
    for x in range(31, 38):
        put(img, x, 9, white[6] if x < 36 else cream[4])
    put(img, 34, 9, cream[2])

    return img


def draw_book_tunnel_shelf() -> Image.Image:
    """48x48 px: Three wide oak cylinders nested in a triangle on two wedge feet, filled with colored book spines."""
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    cream = PAL["cream"]
    white = PAL["white"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Floor contact shadow under both wedge feet and bottom cylinders
    hline(img, 3, 44, 43, pave[0])
    hline(img, 2, 45, 44, pave[0])
    hline(img, 4, 21, 44, ink[0])
    hline(img, 26, 43, 44, ink[0])
    hline(img, 2, 45, 45, pave[0])
    hline(img, 3, 14, 45, ink[0])
    hline(img, 33, 44, 45, ink[0])
    hline(img, 4, 20, 46, pave[0])
    hline(img, 27, 43, 46, pave[0])

    # 2. Central deep recessed oak shadow backing where the three barrels meet
    fill_rect(img, 19, 24, 28, 36, darkwood[0])

    # 3. Two chunky 3/4 oak wedge feet (left x=2..12, right x=35..45, y=35..45)
    # Left wedge foot: 3/4 top bevel plane (y=35..38) + front wedge block (y=39..45)
    for y in range(35, 39):
        x_end = 7 + (y - 35)
        put(img, 2, y, wood[0])
        put(img, x_end, y, wood[0])
        for x in range(3, x_end):
            put(img, x, y, wood[0] if y == 35 else (cedar[5] if x <= 5 else wood[5]))
    for y in range(39, 45):
        x_end = 9 + (y - 39) // 2
        put(img, 2, y, wood[0])
        put(img, x_end, y, wood[0])
        for x in range(3, x_end):
            if y == 39:
                c = cedar[5] if x <= 5 else wood[5]
            elif x <= 4:
                c = wood[5]
            elif x <= 7:
                c = wood[4]
            else:
                c = wood[3]
            put(img, x, y, c)
    hline(img, 2, 12, 45, wood[0])

    # Right wedge foot: 3/4 top bevel plane (y=35..38) + front wedge block (y=39..45)
    for y in range(35, 39):
        x_start = 40 - (y - 35)
        put(img, x_start, y, wood[0])
        put(img, 45, y, wood[0])
        for x in range(x_start + 1, 45):
            put(img, x, y, wood[0] if y == 35 else (wood[4] if x <= 42 else wood[3]))
    for y in range(39, 45):
        x_start = 38 - (y - 39) // 2
        put(img, x_start, y, wood[0])
        put(img, 45, y, wood[0])
        for x in range(x_start + 1, 45):
            if y == 39:
                c = wood[4]
            elif x <= 39:
                c = wood[3]
            elif x <= 42:
                c = wood[2]
            else:
                c = wood[1]
            put(img, x, y, c)
    hline(img, 35, 45, 45, wood[0])

    # Helper to draw one wide 3/4 oak cylinder + dark circular opening + short row of colored books
    def draw_oak_tunnel(
        cx: float,
        cy_front: float,
        depth: int,
        books: list[tuple[str, int, int, tuple[int, int, int, int]]],
        top_shadow_side: str = "none",
    ) -> None:
        rx_out, ry_out = 11.0, 9.0
        rx_in, ry_in = 8.0, 6.0
        cy_back = cy_front - depth

        def in_ellipse(px: int, py: int, ecx: float, ecy: float, rx: float, ry: float) -> bool:
            dx = (px - ecx) / rx
            dy = (py - ecy) / ry
            return (dx * dx + dy * dy) < 1.0

        barrel_mask: set[tuple[int, int]] = set()
        front_mask: set[tuple[int, int]] = set()
        inner_mask: set[tuple[int, int]] = set()

        x_min = int(math.floor(cx - rx_out - 1))
        x_max = int(math.ceil(cx + rx_out + 1))
        y_min = int(math.floor(cy_back - ry_out - 1))
        y_max = int(math.ceil(cy_front + ry_out + 1))

        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if in_ellipse(x, y, cx, cy_front, rx_out, ry_out):
                    front_mask.add((x, y))
                    barrel_mask.add((x, y))
                else:
                    for step in range(depth + 1):
                        if in_ellipse(x, y, cx, cy_back + step, rx_out, ry_out):
                            barrel_mask.add((x, y))
                            break
                if in_ellipse(x, y, cx, cy_front, rx_in, ry_in):
                    inner_mask.add((x, y))

        # A. Paint receding 3/4 curved oak barrel body
        stave_offsets = {-7, -3, 2, 6}
        for (x, y) in sorted(barrel_mask):
            if (x, y) in front_mask:
                continue
            is_outer = any(
                (x + dx, y + dy) not in barrel_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outer:
                put(img, x, y, wood[0])
                continue

            nx = (x - cx) / rx_out
            rel_x = int(round(x - cx))

            # Cylindrical top-left lighting across barrel top
            if nx < -0.72:
                shade = 4
            elif nx < -0.35:
                shade = 6
            elif nx < 0.12:
                shade = 5
            elif nx < 0.48:
                shade = 4
            elif nx < 0.78:
                shade = 3
            else:
                shade = 2

            # Subtle plank stave seams receding front-to-back
            if rel_x in stave_offsets:
                shade = max(1, shade - 1)
            elif (x + y * 2) % 9 == 0 and shade < 6:
                shade += 1

            # Contact occlusion on lower cylinders where the top cylinder rests on them
            if top_shadow_side == "right" and nx > 0.25:
                shade = min(shade, 2 if nx < 0.6 else 1)
            elif top_shadow_side == "left" and nx < -0.25:
                shade = min(shade, 3 if nx > -0.6 else 1)

            if shade == 6 and -0.58 <= nx <= -0.18 and y > cy_back - ry_out + 2:
                col = cedar[5]
            else:
                col = wood[shade]
            put(img, x, y, col)

        # B. Paint front 3px thick oak ring face
        for (x, y) in sorted(front_mask):
            if (x, y) in inner_mask:
                continue

            out_barrel = any(
                (x + dx, y + dy) not in barrel_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if out_barrel:
                put(img, x, y, wood[0])
                continue

            touches_inner = any(
                (x + dx, y + dy) in inner_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            touches_barrel_top = (x, y - 1) not in front_mask and (x, y - 1) in barrel_mask

            nx = (x - cx) / rx_out
            ny = (y - cy_front) / ry_out

            if touches_inner:
                # Inner circular rim: dark overhang shadow at top/left, lit inner oak lip at bottom
                if ny < 0.15:
                    col = wood[0]
                elif nx < 0.25:
                    col = cedar[5] if ny > 0.45 else wood[5]
                else:
                    col = wood[4]
            elif touches_barrel_top:
                # Front bevel crease / highlight separating barrel top plane from front ring face
                if nx < 0.18:
                    col = cedar[5]
                elif nx < 0.55:
                    col = wood[5]
                else:
                    col = wood[3]
            else:
                # Flat laminated oak front ring face
                val = -nx * 0.65 - ny * 0.55
                if val > 0.35:
                    col = wood[6]
                elif val > -0.05:
                    col = wood[5]
                elif val > -0.45:
                    col = wood[4]
                else:
                    col = wood[3]
            put(img, x, y, col)

        # C. Paint deep dark circular tunnel opening interior
        x_in_left = int(math.ceil(cx - rx_in))
        y_in_top = int(math.ceil(cy_front - ry_in))
        for (x, y) in sorted(inner_mask):
            nx_i = (x - cx) / rx_in
            ny_i = (y - cy_front) / ry_in
            if ny_i < -0.25 or nx_i < -0.45:
                col = darkwood[0]
            elif ny_i < 0.25:
                col = darkwood[1]
            else:
                col = darkwood[2] if (y - y_in_top) % 2 == 0 else darkwood[3]
            put(img, x, y, col)

        # D. Short row of colored book spines standing inside the dark circular opening
        # Books start 1px inset from left inner wall so dark circular opening frames both sides & top
        cur_x = x_in_left + 1
        for ramp_name, bw, top_row, band_col in books:
            ramp = PAL[ramp_name]
            y_book_top = y_in_top + top_row
            for bx in range(cur_x, cur_x + bw):
                local_col = bx - cur_x
                for by in range(y_book_top - 1, y_in_top + 12):
                    if (bx, by) not in inner_mask:
                        continue
                    if by == y_book_top - 1:
                        # Subtle dark separation edge above book top
                        put(img, bx, by, darkwood[0])
                    elif by == y_book_top:
                        # 3/4 visible top page-edge plane of book receding into tunnel
                        if local_col == 0:
                            put(img, bx, by, ramp[4])
                        elif local_col == bw - 1 and bw >= 3:
                            put(img, bx, by, ramp[2])
                        else:
                            put(img, bx, by, cream[5])
                    else:
                        # Vertical colored book spine with left highlight, right shade & spine band
                        if by == y_book_top + 2 and (bw == 2 or local_col < bw - 1):
                            c = band_col
                        elif local_col == 0:
                            c = ramp[4]
                        elif local_col == bw - 1:
                            c = ramp[1] if bw >= 3 else ramp[2]
                        else:
                            c = ramp[3]
                        put(img, bx, by, c)
            cur_x += bw

        # Re-enforce crisp 1px dark inner outline along the lower arc under the books
        for (x, y) in sorted(inner_mask):
            if y > cy_front + 2 and (x, y + 1) not in inner_mask:
                # 1px warm inner oak lip right below the clipped book bottoms is on front_mask;
                # darken bottom pixel of book edge slightly for grounded seating
                r, g, b, _ = img.getpixel((x, y))
                if (r, g, b) not in (darkwood[0][:3], darkwood[1][:3]):
                    # Keep crisp contact shadow only at very bottom pixel row if below cy_front + 4.5
                    if y >= int(cy_front + 5.5):
                        put(img, x, y, wood[0])

    # Lower-left oak cylinder (cx=12.5, cy_front=35.5, depth=9)
    books_left = [
        ("teal", 2, 4, cream[5]),
        ("orange", 3, 3, PAL["yellow"][5]),
        ("navy", 2, 5, white[5]),
        ("red", 3, 3, cream[5]),
        ("green", 3, 4, PAL["green"][5]),
    ]
    draw_oak_tunnel(12.5, 35.5, 9, books_left, top_shadow_side="right")

    # Lower-right oak cylinder (cx=34.5, cy_front=35.5, depth=9)
    books_right = [
        ("blue", 3, 3, white[5]),
        ("cream", 2, 5, PAL["red"][3]),
        ("maple", 2, 3, PAL["yellow"][4]),
        ("teal", 3, 4, cream[5]),
        ("yellow", 3, 4, PAL["orange"][2]),
    ]
    draw_oak_tunnel(34.5, 35.5, 9, books_right, top_shadow_side="left")

    # Cast shadow on upper-inner shoulders of lower cylinders right under the top cylinder
    for x, y in ((15, 27), (16, 28), (17, 29), (18, 30), (29, 30), (30, 29), (31, 28), (32, 27)):
        put(img, x, y, wood[1])

    # Top-center oak cylinder nested in the triangle saddle (cx=23.5, cy_front=20.5, depth=10)
    books_top = [
        ("red", 3, 4, PAL["yellow"][5]),
        ("blue", 2, 3, cream[5]),
        ("yellow", 3, 5, PAL["red"][3]),
        ("green", 2, 3, cream[5]),
        ("pink", 3, 4, white[6]),
    ]
    draw_oak_tunnel(23.5, 20.5, 10, books_top, top_shadow_side="none")

    return img


def draw_a_frame_browser() -> Image.Image:
    """32x32 px: Two enormous red wooden book covers spread apart as an A-frame with 3 bright picture books on a chunky ledge."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    maple = PAL["maple"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    cream = PAL["cream"]
    white = PAL["white"]
    blue = PAL["blue"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    green = PAL["green"]
    pink = PAL["pink"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Separate contact shadows under the two spread-apart lower edges (preserving open A-frame floor gap!)
    # Far cover lower edge contact shadow (y=22, x=1..6)
    hline(img, 1, 6, 22, pave[0])
    hline(img, 2, 5, 22, ink[0])
    # Near cover lower edge contact shadow (y=28..30, x=6..30)
    hline(img, 7, 30, 28, pave[0])
    hline(img, 6, 30, 29, pave[0])
    hline(img, 8, 29, 29, ink[0])
    hline(img, 9, 28, 30, pave[0])

    # 2. Far enormous red wooden book cover (sloping backward-down from spine y=4 to lower edge y=21)
    def far_left_x(y: int) -> int:
        if y <= 8:
            return 4
        if y <= 12:
            return 3
        if y <= 16:
            return 2
        return 1

    def near_left_x(y: int) -> int:
        if y <= 12:
            return 5
        if y <= 20:
            return 6
        return 7

    for y in range(5, 22):
        fx = far_left_x(y)
        nx = near_left_x(y)
        # Outer silhouette of far red wooden cover
        put(img, fx, y, red[0])
        if y == 21:
            # Lower edge of far cover resting on floor
            hline(img, fx, nx, 21, red[0])
            continue
        # Painted red wooden face & warm exposed wooden plank bevel of far cover
        if fx + 1 < nx:
            put(img, fx + 1, y, red[3] if y < 13 else red[2])
        if fx + 2 < nx:
            put(img, fx + 2, y, wood[3] if y < 14 else wood[2])
        # Deep A-frame interior space between the two spread-apart covers
        for gx in range(fx + 3, nx):
            put(img, gx, y, darkwood[0] if y < 13 else darkwood[1])

    # Wooden A-frame spreader brace connecting the two covers inside the A-gap (y=15..16)
    hline(img, 3, 5, 15, wood[4])
    hline(img, 3, 5, 16, wood[0])

    # 3. Top rounded bound red book spine joining the two enormous covers (y=2..5, x=5..28)
    hline(img, 6, 27, 2, red[0])
    put(img, 5, 3, red[0])
    put(img, 28, 3, red[0])
    for x in range(6, 28):
        if x in (10, 17, 24):
            c = yellow[4]  # decorative brass/gold book-spine rib band
        elif x < 21:
            c = red[5]
        else:
            c = red[4]
        put(img, x, 3, c)

    put(img, 4, 4, red[0])
    put(img, 28, 4, red[0])
    put(img, 5, 4, cream[5])  # open-book cloth headband tucked inside spine arch
    for x in range(6, 28):
        if x in (10, 17, 24):
            c = yellow[3]
        elif x < 20:
            c = red[4]
        else:
            c = red[3]
        put(img, x, 4, c)

    put(img, 5, 5, red[0])
    put(img, 29, 5, red[0])
    put(img, 6, 5, wood[4])  # wooden cover board corner at spine hinge
    for x in range(7, 29):
        # French-joint spine groove separating spine from near book cover
        put(img, x, 5, maple[1] if x >= 20 else red[1])

    # 4. Near enormous red wooden book cover (y=6..28, sloping down-forward to lower edge y=28)
    for y in range(6, 29):
        xl = near_left_x(y)
        xr = 29 if y <= 20 else 30
        if y == 28:
            hline(img, xl, xr, 28, red[0])
            continue
        put(img, xl, y, red[0])
        put(img, xr, y, red[0])
        # Thick left wooden board bevel of the near red cover
        put(img, xl + 1, y, wood[5] if y < 18 else wood[4])
        # Broad painted red wooden book cover surface
        for x in range(xl + 2, xr):
            if y == 6:
                c = red[5] if x < 22 else red[4]
            else:
                val = (30 - x) * 0.6 + (28 - y) * 0.85
                if val > 25:
                    c = red[4]
                elif val > 14:
                    c = red[3]
                else:
                    c = red[2]
                # Subtle horizontal wood-grain flecks on the red board
                if (x * 3 + y * 5) % 19 == 0 and c == red[3]:
                    c = red[2]
            put(img, x, y, c)

    # Classic embossed hardcover decorative border & brass corner accents on the enormous red cover
    hline(img, 9, 27, 7, red[2])
    put(img, 9, 7, yellow[4])
    put(img, 10, 7, yellow[3])
    put(img, 9, 8, yellow[3])
    put(img, 27, 7, yellow[3])
    put(img, 26, 7, yellow[2])
    put(img, 27, 8, yellow[2])
    hline(img, 10, 28, 26, maple[2])
    put(img, 10, 26, yellow[3])
    put(img, 28, 26, yellow[2])

    # 5. Chunky 3/4 oak ledge across the near cover (y=20..23, x=6..30)
    # Cast shadow underneath the chunky ledge onto the lower red cover apron (y=24)
    hline(img, 8, 29, 24, red[0])
    hline(img, 9, 28, 25, red[1])

    # Ledge top horizontal plane (y=20)
    put(img, 6, 20, wood[0])
    put(img, 30, 20, wood[0])
    for x in range(7, 30):
        put(img, x, 20, cedar[5] if x < 20 else wood[5])

    # Ledge front top highlight bevel (y=21)
    put(img, 6, 21, wood[0])
    put(img, 30, 21, wood[0])
    for x in range(7, 30):
        if x < 17:
            c = cedar[6]
        elif x < 25:
            c = wood[6]
        else:
            c = wood[5]
        put(img, x, 21, c)

    # Ledge chunky front vertical rail (y=22) + bottom outline (y=23)
    put(img, 6, 22, wood[0])
    put(img, 30, 22, wood[0])
    for x in range(7, 30):
        if x < 16:
            c = wood[4] if x != 11 else wood[5]
        elif x < 25:
            c = wood[3]
        else:
            c = wood[2]
        put(img, x, 22, c)
    hline(img, 6, 30, 23, wood[0])

    # 6. Three bright picture books resting face-out on the chunky ledge
    # Book 1 (Left, x=8..13, y=10..19): Bright Sky Blue picture book with sun & cloud motif
    hline(img, 8, 13, 10, blue[0])
    vline(img, 8, 10, 19, blue[0])
    vline(img, 13, 10, 19, blue[0])
    hline(img, 9, 12, 11, white[6])  # 3/4 top white page edges
    put(img, 9, 11, blue[5])
    for y in range(12, 20):
        put(img, 9, y, blue[5] if y < 17 else blue[4])  # left spine highlight
        for x in range(10, 13):
            put(img, x, y, blue[4] if (x + y) < 26 else blue[3])
    # Tiny golden sun + white cloud picture on blue cover
    put(img, 10, 13, yellow[5])
    put(img, 11, 13, yellow[4])
    put(img, 10, 14, yellow[4])
    hline(img, 10, 12, 17, white[6])
    put(img, 11, 16, white[5])
    vline(img, 14, 11, 19, red[1])  # 1px cast shadow onto red cover

    # Book 2 (Middle, x=15..20, y=9..19): Bright Golden Yellow picture book with tree/blossom motif
    hline(img, 15, 20, 9, yellow[0])
    vline(img, 15, 9, 19, yellow[0])
    vline(img, 20, 9, 19, yellow[0])
    hline(img, 16, 19, 10, white[6])  # 3/4 top white page edges
    put(img, 16, 10, yellow[5])
    for y in range(11, 20):
        put(img, 16, y, yellow[5] if y < 17 else yellow[4])
        for x in range(17, 20):
            put(img, x, y, yellow[4] if (x + y) < 33 else yellow[3])
    # Tiny storybook tree & orange bloom on yellow cover
    put(img, 18, 12, orange[3])
    put(img, 17, 13, green[4])
    put(img, 18, 13, green[3])
    put(img, 18, 14, green[3])
    put(img, 18, 15, wood[4])
    hline(img, 17, 19, 17, green[3])
    vline(img, 21, 10, 19, red[1])  # 1px cast shadow onto red cover

    # Book 3 (Right, x=22..27, y=10..19): Bright Emerald Green picture book with sailboat/blossom motif
    hline(img, 22, 27, 10, green[0])
    vline(img, 22, 10, 19, green[0])
    vline(img, 27, 10, 19, green[0])
    hline(img, 23, 26, 11, cream[6])  # 3/4 top cream page edges
    put(img, 23, 11, green[5])
    for y in range(12, 20):
        put(img, 23, y, green[5] if y < 17 else green[4])
        for x in range(24, 27):
            put(img, x, y, green[4] if (x + y) < 40 else green[3])
    # Tiny white sail & pink hull motif on green cover
    put(img, 25, 13, white[6])
    put(img, 24, 14, white[6])
    put(img, 25, 14, white[5])
    hline(img, 24, 26, 16, pink[4])
    hline(img, 24, 26, 18, blue[4])
    vline(img, 28, 11, 19, maple[1])  # 1px cast shadow onto red cover

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Confirm ImageDraw is functional per Pillow import contract
    _probe = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    ImageDraw.Draw(_probe)

    sprites = [
        ("fa-library-whale-tail-desk", (48, 32), draw_whale_tail_desk()),
        ("fa-library-book-tunnel-shelf", (48, 48), draw_book_tunnel_shelf()),
        ("fa-library-a-frame-browser", (32, 32), draw_a_frame_browser()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()