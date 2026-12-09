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
TRANSPARENT = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_leather_bow_case() -> Image.Image:
    """32x16: Closed oxblood leather bow case lying diagonally in a crescent,
    with capped tips and a broad tan carrying loop folded across its middle."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    maple = PAL["maple"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # Column-by-column (y_top, y_bot) defining the diagonal crescent from (1,7) down through (14,14) up to (30,3)
    profile = {
        1: (6, 8),
        2: (5, 8),
        3: (5, 9),
        4: (6, 10),
        5: (6, 11),
        6: (7, 11),
        7: (7, 12),
        8: (7, 12),
        9: (8, 13),
        10: (8, 13),
        11: (8, 13),
        12: (8, 14),
        13: (8, 14),
        14: (8, 14),
        15: (8, 14),
        16: (8, 14),
        17: (7, 13),
        18: (7, 13),
        19: (7, 13),
        20: (6, 12),
        21: (6, 12),
        22: (5, 11),
        23: (5, 10),
        24: (4, 9),
        25: (3, 8),
        26: (3, 7),
        27: (2, 6),
        28: (2, 6),
        29: (1, 5),
        30: (2, 4),
    }

    # Soft opaque ground contact shadow beneath the resting crescent belly and tips
    for x, (_, yb) in profile.items():
        if 3 <= x <= 27 and yb + 1 < 16:
            shade = ink[0] if 8 <= x <= 21 else ink[1]
            px(img, x, yb + 1, shade)
    px(img, 2, 9, ink[1])
    px(img, 28, 7, ink[1])

    # Main oxblood leather crescent body (x = 6..25) in 3/4 top-down perspective
    for x in range(6, 26):
        yt, yb = profile[x]
        h = yb - yt + 1
        px(img, x, yt, maple[0])
        px(img, x, yb, maple[0])

        # Upper top-plane highlight bevel (top-left lighting)
        if x <= 12:
            top_bevel = maple[5] if 7 <= x <= 11 else maple[4]
        elif x <= 21:
            top_bevel = maple[4]
        else:
            top_bevel = maple[3]
        px(img, x, yt + 1, top_bevel)

        # Broad 3/4 top plane + closed flap stitch welt + shaded front thickness
        if h >= 7:
            px(img, x, yt + 2, maple[3] if x <= 20 else maple[2])
            px(img, x, yt + 3, maple[3] if x <= 18 else maple[2])
            welt_col = maple[4] if (x % 2 == 0 and x <= 21) else maple[2]
            px(img, x, yb - 2, welt_col)
            px(img, x, yb - 1, maple[1])
        elif h == 6:
            px(img, x, yt + 2, maple[3] if x <= 22 else maple[2])
            welt_col = maple[4] if (x % 2 == 0 and x <= 22) else maple[2]
            px(img, x, yb - 2, welt_col)
            px(img, x, yb - 1, maple[1])
        else:
            px(img, x, yt + 2, maple[2])
            px(img, x, yb - 1, maple[1])

    # Left capped tip (x = 1..5): reinforced dark-leather cap + burnished brass collar at x = 5
    left_cap = {
        1: [wood[0], wood[3], wood[0]],
        2: [wood[0], wood[5], wood[3], wood[0]],
        3: [wood[0], wood[5], wood[4], wood[2], wood[0]],
        4: [wood[0], wood[4], wood[3], wood[1], wood[0]],
        5: [yellow[0], yellow[5], yellow[4], yellow[3], yellow[1], yellow[0]],
    }
    for x, cols in left_cap.items():
        yt, _ = profile[x]
        for dy, c in enumerate(cols):
            px(img, x, yt + dy, c)

    # Right capped tip (x = 26..30): burnished brass collar at x = 26 + reinforced dark-leather cap
    right_cap = {
        26: [yellow[0], yellow[4], yellow[3], yellow[2], yellow[0]],
        27: [wood[0], wood[4], wood[3], wood[1], wood[0]],
        28: [wood[0], wood[4], wood[3], wood[1], wood[0]],
        29: [wood[0], wood[3], wood[2], wood[1], wood[0]],
        30: [wood[0], wood[2], wood[0]],
    }
    for x, cols in right_cap.items():
        yt, _ = profile[x]
        for dy, c in enumerate(cols):
            px(img, x, yt + dy, c)

    # Broad tan carrying loop folded across the middle of the case (x = 10..19, y = 2..14)
    # 1) Upper slack arch of the folded carrying loop with open eye at (14..15, 5)
    upper_loop = [
        (13, 2, cedar[0]), (14, 2, cedar[0]), (15, 2, cedar[0]), (16, 2, cedar[0]),
        (11, 3, cedar[0]), (12, 3, cedar[0]), (13, 3, cedar[6]), (14, 3, cedar[6]),
        (15, 3, cedar[5]), (16, 3, cedar[4]), (17, 3, cedar[0]),
        (10, 4, cedar[0]), (11, 4, cedar[5]), (12, 4, cedar[4]), (13, 4, cedar[3]),
        (14, 4, cedar[0]), (15, 4, cedar[0]), (16, 4, cedar[4]), (17, 4, cedar[3]), (18, 4, cedar[0]),
        (10, 5, cedar[0]), (11, 5, cedar[4]), (12, 5, cedar[3]), (13, 5, cedar[0]),
        (16, 5, cedar[0]), (17, 5, cedar[4]), (18, 5, cedar[3]), (19, 5, cedar[0]),
        (10, 6, cedar[0]), (11, 6, cedar[3]), (12, 6, cedar[2]), (13, 6, cedar[0]),
        (15, 6, cedar[0]), (16, 6, cedar[5]), (17, 6, cedar[4]), (18, 6, cedar[3]), (19, 6, cedar[0]),
        (11, 7, cedar[0]), (12, 7, cedar[2]), (13, 7, cedar[1]), (14, 7, cedar[0]),
        (15, 7, cedar[0]), (16, 7, cedar[6]), (17, 7, cedar[5]), (18, 7, cedar[4]), (19, 7, cedar[0]),
    ]
    for x, y, c in upper_loop:
        px(img, x, y, c)

    # 2) Cast shadow on the oxblood leather immediately right of the folded strap
    cast_shadow = [
        (19, 8, maple[1]), (19, 9, maple[1]),
        (18, 10, maple[1]), (18, 11, maple[1]),
        (18, 12, maple[0]), (17, 13, maple[0]),
    ]
    for x, y, c in cast_shadow:
        px(img, x, y, c)

    # 3) Broad folded front band wrapping over the top plane and down the front face of the bow case
    front_fold = [
        (14, 8, cedar[0]), (15, 8, cedar[6]), (16, 8, cedar[5]), (17, 8, cedar[4]), (18, 8, cedar[0]),
        (14, 9, cedar[0]), (15, 9, cedar[5]), (16, 9, cedar[4]), (17, 9, cedar[3]), (18, 9, cedar[0]),
        (13, 10, cedar[0]), (14, 10, cedar[5]), (15, 10, cedar[4]), (16, 10, cedar[3]), (17, 10, cedar[0]),
        (13, 11, cedar[0]), (14, 11, cedar[4]), (15, 11, yellow[4]), (16, 11, cedar[3]), (17, 11, cedar[0]),
        (13, 12, cedar[0]), (14, 12, cedar[3]), (15, 12, cedar[2]), (16, 12, cedar[2]), (17, 12, cedar[0]),
        (13, 13, cedar[0]), (14, 13, cedar[2]), (15, 13, cedar[2]), (16, 13, cedar[1]), (17, 13, cedar[0]),
        (13, 14, cedar[0]), (14, 14, cedar[0]), (15, 14, cedar[0]), (16, 14, cedar[0]),
    ]
    for x, y, c in front_fold:
        px(img, x, y, c)

    return img


def rasterize_barred_feather(
    img: Image.Image,
    bx: float,
    by: float,
    tx: float,
    ty: float,
    half_width: float,
    bar_offset: float = 0.0,
    shade_bias: int = 0,
) -> None:
    """Draws a single broad barred brown-and-cream fletching feather with central quill."""
    wood = PAL["wood"]
    cha = PAL["cha"]
    cream = PAL["cream"]

    dx = tx - bx
    dy = ty - by
    length = math.hypot(dx, dy)
    if length < 1.0:
        return
    ux, uy = dx / length, dy / length
    # Normal vector oriented toward top-left light source
    nx, ny = -uy, ux
    if nx + ny > 0:
        nx, ny = -nx, -ny

    min_x = max(0, int(math.floor(min(bx, tx) - half_width - 2)))
    max_x = min(img.size[0] - 1, int(math.ceil(max(bx, tx) + half_width + 2)))
    min_y = max(0, int(math.floor(min(by, ty) - half_width - 2)))
    max_y = min(img.size[1] - 1, int(math.ceil(max(by, ty) + half_width + 2)))

    mask: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            rx = x - bx
            ry = y - by
            t = rx * ux + ry * uy
            if t < 0.0 or t > length:
                continue
            s = t / length
            d = rx * nx + ry * ny

            # Broad fletching vane profile
            if s < 0.22:
                w = half_width * (0.42 + 0.58 * (s / 0.22))
            elif s <= 0.74:
                w = half_width
            else:
                u_tip = min(1.0, (s - 0.74) / 0.26)
                w = half_width * math.sqrt(max(0.0, 1.0 - u_tip * u_tip))

            # Subtle barb notch along the outer edge for organic feather silhouette
            if 0.50 <= s <= 0.57 and d < 0:
                w -= 0.65
            elif 0.66 <= s <= 0.72 and d > 0:
                w -= 0.55

            if abs(d) <= w:
                mask[(x, y)] = (t, s, d)

    for (x, y), (t, s, d) in mask.items():
        is_outline = any(
            (nxp, nyp) not in mask
            for nxp, nyp in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        # 2px-thick chevron barring bands alternating rich brown and warm cream
        chevron_t = t - 0.35 * abs(d) + bar_offset
        band_is_cream = (int(math.floor(chevron_t / 2.15)) % 2) == 1
        lit_side = d >= 0.0

        if is_outline:
            if band_is_cream and lit_side and s > 0.25:
                col = cream[0]
            else:
                col = wood[0]
        else:
            # Central pale quill shaft (rachis)
            if abs(d) <= 0.52 and 0.08 <= s <= 0.88:
                col = cream[5] if s > 0.45 else cream[4]
            elif band_is_cream:
                if lit_side:
                    idx = max(2, min(6, 5 + shade_bias + (1 if s > 0.6 else 0)))
                else:
                    idx = max(1, min(5, 3 + shade_bias))
                col = cream[idx]
            else:
                if lit_side:
                    idx = max(1, min(6, 4 + shade_bias))
                    col = cha[idx]
                else:
                    idx = max(1, min(5, 2 + shade_bias))
                    col = wood[idx]

        px(img, x, y, col)


def draw_feather_hamper() -> Image.Image:
    """32x32: Three broad bunches of barred brown and cream fletching feathers
    fan out of a low wicker hamper with a thick braided front rim."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    straw = PAL["straw"]
    wood = PAL["wood"]
    ink = PAL["ink"]

    # 1) Soft opaque ground contact shadow under the low wicker hamper
    draw.rectangle([7, 29, 24, 29], fill=ink[0])
    draw.rectangle([5, 28, 26, 28], fill=ink[1])
    px(img, 5, 29, ink[1])
    px(img, 6, 29, ink[1])
    px(img, 25, 29, ink[1])
    px(img, 26, 29, ink[1])
    draw.rectangle([9, 30, 22, 30], fill=ink[0])
    px(img, 7, 30, ink[1])
    px(img, 8, 30, ink[1])
    px(img, 23, 30, ink[1])
    px(img, 24, 30, ink[1])

    # 2) Back rim of the low wicker hamper & dark interior cavity (3/4 top-down opening)
    for x in range(4, 28):
        dx_n = (x - 15.5) / 12.0
        back_y = int(round(14.2 + 2.3 * (dx_n * dx_n)))
        px(img, x, back_y, straw[0])
        px(img, x, back_y + 1, straw[3] if x < 16 else straw[2])
        for y in range(back_y + 2, 21):
            px(img, x, y, wood[0] if y >= back_y + 3 else wood[1])

    # 3) Three broad bunches of barred brown and cream fletching feathers
    # Left bunch (fanning up-left from x = 7..11)
    rasterize_barred_feather(img, 8.0, 18.5, 2.0, 8.0, 2.4, bar_offset=0.4, shade_bias=0)
    rasterize_barred_feather(img, 10.2, 18.5, 8.0, 4.0, 2.3, bar_offset=1.1, shade_bias=0)
    rasterize_barred_feather(img, 9.0, 19.0, 4.2, 2.8, 2.8, bar_offset=0.0, shade_bias=1)

    # Right bunch (fanning up-right from x = 20..24)
    rasterize_barred_feather(img, 23.0, 18.5, 29.0, 8.0, 2.4, bar_offset=0.6, shade_bias=-1)
    rasterize_barred_feather(img, 20.8, 18.5, 23.0, 4.0, 2.3, bar_offset=1.3, shade_bias=-1)
    rasterize_barred_feather(img, 22.0, 19.0, 26.8, 2.8, 2.8, bar_offset=0.2, shade_bias=0)

    # Center bunch (fanning tall and broad upright from x = 14..17)
    rasterize_barred_feather(img, 14.2, 18.5, 12.2, 2.2, 2.4, bar_offset=0.8, shade_bias=0)
    rasterize_barred_feather(img, 16.8, 18.5, 18.8, 2.2, 2.4, bar_offset=0.8, shade_bias=-1)
    rasterize_barred_feather(img, 15.5, 19.2, 15.5, 1.0, 3.0, bar_offset=0.0, shade_bias=1)

    # Deepen shadow pockets at the base between the 3 distinct bunches inside the basket mouth
    for sx in (11, 12, 19, 20):
        for sy in (16, 17, 18):
            px(img, sx, sy, wood[0])

    # 4) Low wicker hamper front body (woven texture below the thick braided rim)
    def front_rim_top(col_x: int) -> int:
        dx_n = (col_x - 15.5) / 12.5
        return int(round(18.4 - 2.4 * (dx_n * dx_n)))

    for y in range(19, 30):
        if y <= 23:
            xl, xr = 4, 27
        elif y <= 26:
            xl, xr = 5, 26
        elif y == 27:
            xl, xr = 6, 25
        else:
            xl, xr = 7, 24

        for x in range(xl, xr + 1):
            rt = front_rim_top(x)
            rb = rt + 4  # bottom outline of the thick front rim
            if y <= rb:
                continue

            dx_n = abs(x - 15.5) / 11.5
            bot_curve = int(round(28.8 - 1.5 * (dx_n * dx_n)))
            if y > bot_curve:
                continue

            if x == xl or x == xr or y == bot_curve:
                px(img, x, y, straw[0] if x < 22 else wood[0])
            elif y == rb + 1:
                # Deep overhang shadow cast by the thick braided rim
                px(img, x, y, straw[0] if x < 18 else wood[0])
            elif y == bot_curve - 1:
                # Woven base foot trim
                base_col = straw[2] if x < 14 else (straw[1] if x < 21 else straw[0])
                px(img, x, y, base_col)
            else:
                # Checkerboard horizontal/vertical wicker basket weave with top-left cylinder lighting
                course = (y - 20) // 2
                cell = (x + 2 * (course % 2)) % 4
                is_stake_tuck = (cell == 3)
                is_upper_reed = ((y - 20) % 2 == 0)

                if x < 11:
                    shade_idx = 2 if is_stake_tuck else (4 if is_upper_reed else 3)
                elif x <= 19:
                    shade_idx = 1 if is_stake_tuck else (3 if is_upper_reed else 2)
                else:
                    shade_idx = 0 if is_stake_tuck else (2 if is_upper_reed else 1)
                px(img, x, y, straw[shade_idx])

    # 5) Thick braided front rim (5px vertical assembly: top outline + 3px twisted braid + bottom outline)
    for x in range(3, 29):
        rt = front_rim_top(x)
        if x in (3, 28):
            # Overhanging rounded rim ears
            px(img, x, rt + 1, straw[0])
            px(img, x, rt + 2, straw[4] if x == 3 else straw[1])
            px(img, x, rt + 3, straw[3] if x == 3 else straw[1])
            px(img, x, rt + 4, straw[0])
            continue

        px(img, x, rt, straw[0])
        px(img, x, rt + 4, straw[0])

        for ry in range(3):
            y = rt + 1 + ry
            # Diagonal 3-strand rope-braid twist pattern marching across the thick front rim
            phase = (x + ry) % 3
            if phase == 0:
                # Diagonal tuck crevice between braided wicker strands
                col = straw[1] if x < 19 else straw[0]
            elif phase == 1:
                # Sunlit upper-left ridge of each braided twist
                if ry == 0:
                    col = straw[5] if x <= 17 else (straw[4] if x <= 23 else straw[3])
                elif ry == 1:
                    col = straw[4] if x <= 17 else (straw[3] if x <= 23 else straw[2])
                else:
                    col = straw[3] if x <= 18 else straw[2]
            else:
                # Rounded body of each braided twist
                if ry == 0:
                    col = straw[4] if x <= 17 else straw[3]
                elif ry == 1:
                    col = straw[3] if x <= 18 else straw[2]
                else:
                    col = straw[2] if x <= 18 else straw[1]
            px(img, x, y, col)

    return img


def draw_copper_bowl(img: Image.Image, x0: int, y0: int) -> None:
    """Draws an 11x7 flush oval copper bowl with a gleaming rim and deep shaded concave basin."""
    orange = PAL["orange"]

    # Top and bottom outer flush rim outlines (dy = 0, dy = 6)
    for dx in range(2, 9):
        px(img, x0 + dx, y0 + 0, orange[0])
        px(img, x0 + dx, y0 + 6, orange[0])

    # Upper and lower bright oval rim arcs (dy = 1, dy = 5)
    px(img, x0 + 1, y0 + 1, orange[0])
    px(img, x0 + 9, y0 + 1, orange[0])
    px(img, x0 + 1, y0 + 5, orange[0])
    px(img, x0 + 9, y0 + 5, orange[0])

    top_rim = [orange[5], orange[5], orange[5], orange[4], orange[4], orange[4], orange[4]]
    bot_rim = [orange[4], orange[4], orange[5], orange[5], orange[5], orange[4], orange[4]]
    for i, dx in enumerate(range(2, 9)):
        px(img, x0 + dx, y0 + 1, top_rim[i])
        px(img, x0 + dx, y0 + 5, bot_rim[i])

    # Deep concave interior rows (dy = 2..4): top-left inner wall in rim shadow, bottom-right catching copper sheen
    interior_rows = [
        [0, 0, 1, 1, 1, 2, 2],
        [0, 1, 1, 2, 2, 3, 3],
        [1, 1, 2, 2, 3, 4, 3],
    ]
    for r_idx, row_shades in enumerate(interior_rows):
        dy = 2 + r_idx
        px(img, x0 + 0, y0 + dy, orange[0])
        px(img, x0 + 10, y0 + dy, orange[0])
        px(img, x0 + 1, y0 + dy, orange[5] if r_idx < 2 else orange[4])
        px(img, x0 + 9, y0 + dy, orange[4])
        for i, s_idx in enumerate(row_shades):
            px(img, x0 + 2 + i, y0 + dy, orange[s_idx])


def draw_hound_bowl_bench() -> Image.Image:
    """32x16: Two deep copper feeding bowls sit flush in a low oak plank
    on block feet, with both bright oval rims visible from above."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    wood = PAL["wood"]
    orange = PAL["orange"]
    ink = PAL["ink"]

    # 1) Ground contact shadow under the block feet and recessed span
    draw.rectangle([2, 14, 7, 14], fill=ink[0])
    px(img, 1, 14, ink[1])
    draw.rectangle([24, 14, 29, 14], fill=ink[0])
    px(img, 30, 14, ink[1])
    draw.rectangle([8, 13, 23, 13], fill=ink[1])

    # 2) Deep copper bowl undersides protruding beneath the oak plank between the block feet (y = 11..12)
    # Left bowl belly (x = 7..13)
    for x, c in ((7, 1), (8, 1), (9, 2), (10, 2), (11, 2), (12, 1), (13, 0)):
        px(img, x, 11, orange[c])
    for x in range(8, 13):
        px(img, x, 12, orange[0])

    # Right bowl belly (x = 18..24)
    for x, c in ((18, 0), (19, 1), (20, 2), (21, 2), (22, 2), (23, 1), (24, 1)):
        px(img, x, 11, orange[c])
    for x in range(19, 24):
        px(img, x, 12, orange[0])

    # 3) Sturdy oak block feet (y = 11..13)
    # Left block foot (x = 2..6, with 3D inner side face at x = 6)
    for y in range(11, 14):
        px(img, 2, y, wood[0])
        px(img, 7, y, wood[0])
    draw.rectangle([3, 11, 5, 11], fill=wood[2])
    px(img, 3, 12, wood[4])
    px(img, 4, 12, wood[3])
    px(img, 5, 12, wood[3])
    px(img, 6, 11, wood[1])
    px(img, 6, 12, wood[1])
    draw.rectangle([3, 13, 6, 13], fill=wood[0])

    # Right block foot (x = 25..29, shaded slightly darker on the right per top-left light)
    for y in range(11, 14):
        px(img, 25, y, wood[0])
        px(img, 29, y, wood[0])
    draw.rectangle([26, 11, 28, 11], fill=wood[1])
    px(img, 26, 12, wood[3])
    px(img, 27, 12, wood[2])
    px(img, 28, 12, wood[2])
    draw.rectangle([26, 13, 28, 13], fill=wood[0])

    # 4) Low oak plank top plane (y = 1..8) and front vertical slab face (y = 9..10)
    # Back outline
    draw.line([(2, 1), (29, 1)], fill=wood[0])

    # Trapezoidal 3/4 top surface (widening from x = 2..29 at back to x = 1..30 toward front)
    for y in range(2, 9):
        xl, xr = (2, 29) if y == 2 else (1, 30)
        px(img, xl, y, wood[0])
        px(img, xr, y, wood[0])
        for x in range(xl + 1, xr):
            if y == 2:
                col = wood[6] if x < 19 else wood[5]
            elif y == 8:
                # Crisp front bevel ridge separating horizontal top plane from vertical front face
                col = wood[6] if x < 14 else (wood[5] if x < 24 else wood[4])
            else:
                base = 5 if x < 18 else 4
                # Subtle horizontal oak wood grain lines
                if (y == 4 and x in (2, 3, 15, 16, 27)) or (y == 6 and x in (3, 15, 28, 29)):
                    base -= 1
                elif y == 3 and x in (2, 3, 15):
                    base = 6
                col = wood[base]
            px(img, x, y, col)

    # Vertical front face of the oak slab (y = 9..10)
    px(img, 1, 9, wood[0])
    px(img, 30, 9, wood[0])
    for x in range(2, 30):
        if x in (6, 15, 25):
            col = wood[2] if x < 20 else wood[1]
        else:
            col = wood[3] if x < 17 else wood[2]
        px(img, x, 9, col)

    # Underside plank edge at y = 10
    draw.line([(1, 10), (30, 10)], fill=wood[0])
    # Subtle mortise joint highlight/seam above the two block feet
    draw.line([(3, 10), (5, 10)], fill=wood[1])
    draw.line([(26, 10), (28, 10)], fill=wood[1])

    # 5) Two deep copper feeding bowls sitting flush in the oak plank (left at x=4, right at x=17)
    draw_copper_bowl(img, 4, 2)
    draw_copper_bowl(img, 17, 2)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-leather-bow-case", (32, 16), draw_leather_bow_case()),
        ("fa-lodge-feather-hamper", (32, 32), draw_feather_hamper()),
        ("fa-lodge-hound-bowl-bench", (32, 16), draw_hound_bowl_bench()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()