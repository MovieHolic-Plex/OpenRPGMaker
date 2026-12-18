import math
import os
from pathlib import Path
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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def clamp_idx(idx: int, ramp: list[tuple[int, int, int, int]]) -> int:
    return max(0, min(len(ramp) - 1, idx))


def draw_shadow_ellipse(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float
) -> None:
    asphalt = PAL["asphalt"]
    for y in range(max(0, int(cy - ry - 1)), min(32, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(32, int(cx + rx + 2))):
            d2 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d2 <= 1.0:
                col = asphalt[0] if d2 < 0.58 else asphalt[1]
                put_px(img, x, y, col)


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x},{y})"
                )


def draw_upright_loaf(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float, slash_dx: int = 0
) -> None:
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    mask: set[tuple[int, int]] = set()
    for y in range(max(0, int(cy - ry - 1)), min(32, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(32, int(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask.add((x, y))

    for x, y in mask:
        is_edge = any(
            (x + ox, y + oy) not in mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, cedar[0])
            continue
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        nz = math.sqrt(max(0.05, 1.0 - dx * dx - dy * dy))
        lit = -0.60 * dx - 0.62 * dy + 0.50 * nz
        if lit > 0.52:
            shade = 6
        elif lit > 0.30:
            shade = 5
        elif lit > 0.05:
            shade = 4
        elif lit > -0.20:
            shade = 3
        else:
            shade = 2
        put_px(img, x, y, cedar[shade])

    sx0 = int(round(cx - 0.5 + slash_dx))
    sy0 = int(round(cy - 1.0))
    for i in range(2):
        px, py = sx0 + i, sy0 + i
        if (px, py) in mask:
            put_px(img, px, py, cream[5])


def make_caravan_copper_bread_drum() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    orange = PAL["orange"]
    navy = PAL["navy"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]

    # Soft ground contact shadow
    draw_shadow_ellipse(img, 15.5, 28.2, 12.2, 2.6)

    # Bulging indigo shoulder straps on left and right sides
    for side in (-1, 1):
        anchor_x = 6.2 if side == -1 else 24.8
        cy_strap = 19.2
        rx_s = 5.3
        ry_s = 6.9
        strap_mask: set[tuple[int, int]] = set()
        x_range = range(1, 7) if side == -1 else range(25, 31)
        for y in range(12, 27):
            for x in x_range:
                dx = (x - anchor_x) / rx_s
                dy = (y - cy_strap) / ry_s
                if side * dx < 0:
                    continue
                r = math.hypot(dx, dy)
                if 0.36 <= r <= 1.02:
                    strap_mask.add((x, y))

        for x, y in strap_mask:
            is_edge = any(
                (x + ox, y + oy) not in strap_mask
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                put_px(img, x, y, navy[0])
            else:
                dy = (y - cy_strap) / ry_s
                outer_bias = abs(x - anchor_x) / rx_s
                lit = -0.55 * dy + (0.25 if side == -1 else -0.15) + 0.25 * outer_bias
                if lit > 0.42:
                    idx = 5
                elif lit > 0.18:
                    idx = 4
                elif lit > -0.08:
                    idx = 3
                elif lit > -0.32:
                    idx = 2
                else:
                    idx = 1
                put_px(img, x, y, navy[idx])

    # Main wide copper cylinder resting on its flat end (x = 6..25)
    cx = 15.5
    rx = 9.6
    cy_top = 11.0
    ry_top = 4.4
    cy_bot = 24.8
    ry_bot = 4.2

    front_rim_y: dict[int, int] = {}
    back_rim_y: dict[int, int] = {}
    bot_y: dict[int, int] = {}

    for x in range(6, 26):
        nx = (x - cx) / rx
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        front_rim_y[x] = int(round(cy_top + ry_top * arc))
        back_rim_y[x] = int(round(cy_top - ry_top * arc))
        bot_y[x] = int(round(cy_bot + ry_bot * arc))

    # Front cylinder wall and base
    for x in range(6, 26):
        nx = (x - cx) / rx
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top_col = back_rim_y[x]
        y_fr = front_rim_y[x]
        y_bt = bot_y[x]
        y_hoop = int(round(18.2 + 4.2 * arc))

        for y in range(y_top_col, y_bt + 1):
            if x in (6, 25) or y == y_bt:
                put_px(img, x, y, orange[0])
                continue

            if nx < -0.75:
                base = 2
            elif nx < -0.58:
                base = 4
            elif nx < -0.30:
                base = 5 if ((x + y) % 3 != 0) else 4
            elif nx < 0.08:
                base = 3
            elif nx < 0.45:
                base = 2
            else:
                base = 1

            # Subtle hammered copper facet texture
            if y > y_fr + 1 and y < y_bt - 1:
                if (x * 5 + y * 3) % 13 == 0 and base < 5:
                    base += 1
                elif (x * 7 + y * 11) % 17 == 0 and base > 1:
                    base -= 1

            # Raised horizontal copper hoop + crease
            if y == y_hoop:
                base = min(5, base + 1)
            elif y == y_hoop + 1:
                base = max(0, base - 2) if nx > 0.35 else 1

            # Rolled base bevel
            if y == y_bt - 1:
                base = max(1, base - 1)

            put_px(img, x, y, orange[clamp_idx(base, orange)])

        # Copper rivets above mid hoop
        if x in (9, 13, 18, 22) and y_hoop - 2 > y_fr + 1:
            riv_col = orange[5] if x <= 13 else orange[3]
            put_px(img, x, y_hoop - 2, riv_col)

    # Top opening ellipse (rim + dark interior cavity)
    for y in range(6, 16):
        for x in range(6, 26):
            dx = (x - cx) / rx
            dy = (y - cy_top) / ry_top
            d2 = dx * dx + dy * dy
            if d2 <= 1.03:
                if d2 >= 0.80:
                    if y <= back_rim_y.get(x, 6) or x in (6, 25):
                        put_px(img, x, y, orange[0])
                    else:
                        rim_lit = 5 if dx < -0.15 else (4 if dx < 0.35 else 2)
                        put_px(img, x, y, orange[rim_lit])
                else:
                    cav = wood[0] if (dx < 0.25 or dy < 0.0) else wood[1]
                    put_px(img, x, y, cav)

    # Upright oval bread loaves packed inside the open half of the drum
    draw_upright_loaf(img, 18.0, 8.8, 2.3, 3.2, slash_dx=0)
    draw_upright_loaf(img, 21.8, 10.4, 2.2, 3.2, slash_dx=0)
    draw_upright_loaf(img, 14.8, 10.7, 2.5, 3.4, slash_dx=-1)
    draw_upright_loaf(img, 18.5, 11.7, 2.5, 3.4, slash_dx=0)
    draw_upright_loaf(img, 11.6, 12.1, 2.2, 3.0, slash_dx=0)

    # Redraw front rolled copper rim over bottom of loaves so loaves sit inside drum
    for x in range(7, 25):
        nx = (x - cx) / rx
        y_fr = front_rim_y[x]
        put_px(img, x, y_fr - 1, orange[0])
        if nx < -0.25:
            rim_c = orange[5]
        elif nx < 0.25:
            rim_c = orange[4]
        elif nx < 0.65:
            rim_c = orange[3]
        else:
            rim_c = orange[2]
        put_px(img, x, y_fr, rim_c)
        if y_fr + 1 < bot_y[x]:
            put_px(img, x, y_fr + 1, orange[1] if nx > -0.2 else orange[2])

    # Brass strap brackets & indigo strap ends anchored onto cylinder sides
    for bx_list, strap_x in (((6, 7), 5), ((24, 23), 26)):
        for ay in (13, 24):
            draw.rectangle(
                [min(bx_list), ay, max(bx_list), ay + 1], fill=yellow[0]
            )
            put_px(
                img,
                bx_list[1],
                ay,
                yellow[4] if strap_x == 5 else yellow[3],
            )
            put_px(img, bx_list[0], ay, navy[2] if strap_x == 26 else navy[3])
            put_px(img, bx_list[0], ay + 1, navy[0])

    # Cast 1px lid shadow onto adjacent loaves along the half-open hinge chord
    for y in range(7, 15):
        for x in range(9, 17):
            if 21.8 < x + y <= 23.0:
                r0, g0, b0, a0 = img.getpixel((x, y))
                if a0 == 255 and (r0, g0, b0, 255) in PAL["cedar"][2:]:
                    idx = PAL["cedar"].index((r0, g0, b0, 255))
                    put_px(img, x, y, PAL["cedar"][max(1, idx - 2)])

    # Half-open hinged copper lid lifted on the back-left side
    lid_mask: set[tuple[int, int]] = set()
    lid_cx, lid_cy = 10.8, 8.2
    cos45 = math.sqrt(0.5)
    for y in range(2, 15):
        for x in range(4, 17):
            if x + y > 21.8:
                continue
            dx = x - lid_cx
            dy = y - lid_cy
            u = (dx - dy) * cos45
            v = (dx + dy) * cos45
            if (u / 6.3) ** 2 + (v / 4.3) ** 2 <= 1.0:
                lid_mask.add((x, y))

    for x, y in lid_mask:
        is_edge = any(
            (x + ox, y + oy) not in lid_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, orange[0])
            continue
        dx = (x - lid_cx) / 6.0
        dy = (y - lid_cy) / 4.5
        if x + y >= 20.5:
            # Bright bevel along lifted hinge/front edge of lid
            put_px(img, x, y, orange[4] if x < 12 else orange[3])
        else:
            lit = -0.62 * dx - 0.62 * dy
            if lit > 0.32:
                put_px(img, x, y, orange[5])
            elif lit > 0.02:
                put_px(img, x, y, orange[4])
            elif lit > -0.28:
                put_px(img, x, y, orange[3])
            else:
                put_px(img, x, y, orange[2])

    # Small copper loop handle on the angled half-open lid
    handle_pts = {
        (7, 4): orange[0],
        (8, 4): orange[0],
        (9, 4): orange[0],
        (7, 5): orange[0],
        (8, 5): orange[5],
        (9, 5): orange[4],
        (10, 5): orange[0],
        (7, 6): orange[4],
        (9, 6): orange[2],
    }
    for (hx, hy), hcol in handle_pts.items():
        put_px(img, hx, hy, hcol)

    return img


def draw_sesame_pod(
    img: Image.Image, px: int, py: int, pw: int, ph: int, shade_bias: int = 0
) -> None:
    straw = PAL["straw"]
    yellow = PAL["yellow"]

    # Stalk stem connecting pod downward into sheaf
    stem_x = px + pw // 2
    for sy in range(py + ph, min(17, py + ph + 3)):
        put_px(img, stem_x, sy, yellow[clamp_idx(3 + shade_bias, yellow)])
        if pw >= 4:
            put_px(img, stem_x - 1, sy, yellow[clamp_idx(4 + shade_bias, yellow)])

    # Pointed capsule beak breaking up top edge
    tip_x = px + (pw - 1) // 2
    put_px(img, tip_x, py - 1, straw[0])
    if pw >= 4:
        put_px(img, tip_x + 1, py - 1, straw[0])

    # Chunky upright 4-lobed sesame capsule body
    for dy in range(ph):
        y = py + dy
        for dx in range(pw):
            x = px + dx
            is_border = dx == 0 or dx == pw - 1 or dy == 0 or dy == ph - 1
            if is_border:
                if dy == ph - 1 and 0 < dx < pw - 1:
                    put_px(img, x, y, straw[clamp_idx(1 + shade_bias, straw)])
                else:
                    put_px(img, x, y, straw[0])
            else:
                if dx == 1:
                    s = 5 if dy <= 2 else 4
                elif pw >= 4 and dx == 2:
                    # Central pod groove / right lobe
                    s = 2 if dy >= 2 else 3
                else:
                    s = 3
                if dy == ph - 2:
                    s = max(1, s - 1)
                put_px(img, x, y, straw[clamp_idx(s + shade_bias, straw)])


def make_oasis_sesame_sheaf() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    yellow = PAL["yellow"]
    straw = PAL["straw"]
    navy = PAL["navy"]

    # Ground contact shadow
    draw_shadow_ellipse(img, 15.5, 28.5, 11.4, 2.3)

    cx = 15.5

    # Lower flared golden stalk skirt (y = 17..29)
    for y in range(17, 30):
        t = max(0.0, (y - 17.0) / 11.0)
        hw = 5.4 + 5.3 * (t**0.86)
        x_left = int(math.ceil(cx - hw))
        x_right = int(math.floor(cx + hw))
        for x in range(x_left, x_right + 1):
            nx = (x - cx) / hw
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            jag = (((x + 1) // 2) * 3) % 2
            y_bot_x = int(round(26.1 + 2.4 * arc + 0.6 * jag))
            if y > y_bot_x:
                continue

            if x in (x_left, x_right) or y == y_bot_x:
                put_px(img, x, y, yellow[0])
                continue

            # Radiating stalk bundles
            ray_pos = (nx + 1.0) * 5.0
            groove = abs(ray_pos - round(ray_pos)) > 0.36

            if nx < -0.35:
                s = 5 if not groove else 3
            elif nx < 0.08:
                s = 4 if not groove else 3
            elif nx < 0.48:
                s = 3 if not groove else 2
            else:
                s = 2 if not groove else 1

            # Cinch shadow directly under indigo tie
            tie_bot = int(round(18.5 + 1.6 * arc))
            if y <= tie_bot + 1:
                s = max(1, s - 2)
            elif y == y_bot_x - 1:
                s = max(1, s - 1)

            # Occasional dry olive-gold sesame stalk accent
            if not groove and (x * 3 + y) % 19 == 0:
                put_px(img, x, y, straw[clamp_idx(s, straw)])
            else:
                put_px(img, x, y, yellow[clamp_idx(s, yellow)])

    # Upper flared golden stalks converging from top crown into waist (y = 8..17)
    for y in range(8, 18):
        t = max(0.0, (17.0 - y) / 8.5)
        hw = 5.3 + 5.8 * (t**0.90)
        x_left = int(math.ceil(cx - hw))
        x_right = int(math.floor(cx + hw))
        for x in range(x_left, x_right + 1):
            nx = (x - cx) / hw
            if x in (x_left, x_right):
                put_px(img, x, y, yellow[0])
                continue
            ray_pos = (nx + 1.0) * 5.5
            groove = abs(ray_pos - round(ray_pos)) > 0.35
            if nx < -0.25:
                s = 5 if not groove else 3
            elif nx < 0.22:
                s = 4 if not groove else 2
            elif nx < 0.60:
                s = 3 if not groove else 2
            else:
                s = 2 if not groove else 1
            if y >= 15:
                s = max(1, s - 1)
            put_px(img, x, y, yellow[clamp_idx(s, yellow)])

    # 3/4 Top plane crown bed so stalks/foliage pack densely between seedpods
    for y in range(5, 13):
        for x in range(4, 28):
            dx = (x - cx) / 11.2
            dy = (y - 8.8) / 3.8
            if dx * dx + dy * dy <= 1.0:
                if dx * dx + dy * dy >= 0.86:
                    put_px(img, x, y, yellow[0])
                else:
                    s = 4 if dx < -0.2 else (3 if dx < 0.3 else 2)
                    put_px(img, x, y, yellow[s])

    # Back tier of chunky upright seedpods breaking up the top edge
    back_pods = [
        (5, 4, 3, 5, 0),
        (9, 2, 3, 6, 0),
        (14, 2, 4, 6, 0),
        (19, 2, 3, 6, -1),
        (23, 4, 3, 5, -1),
    ]
    for px, py, pw, ph, bias in back_pods:
        draw_sesame_pod(img, px, py, pw, ph, bias)

    # Golden stalk tips peeking between back pods
    for tx, ty, ts in ((8, 4, 4), (13, 3, 5), (18, 3, 4), (22, 4, 3)):
        put_px(img, tx, ty - 1, yellow[0])
        put_px(img, tx, ty, yellow[ts])

    # Middle tier of chunky upright seedpods across the 3/4 top plane
    mid_pods = [
        (3, 6, 3, 5, 0),
        (7, 5, 4, 5, 0),
        (12, 5, 3, 5, 0),
        (16, 5, 4, 5, 0),
        (21, 5, 3, 5, -1),
        (25, 6, 3, 5, -1),
    ]
    for px, py, pw, ph, bias in mid_pods:
        draw_sesame_pod(img, px, py, pw, ph, bias)

    # Front rim tier of chunky upright seedpods framing the 3/4 crown front edge
    front_pods = [
        (6, 8, 3, 5, 0),
        (10, 9, 3, 5, 0),
        (14, 9, 4, 5, 0),
        (19, 9, 3, 5, -1),
        (23, 8, 3, 5, -1),
    ]
    for px, py, pw, ph, bias in front_pods:
        draw_sesame_pod(img, px, py, pw, ph, bias)

    # Curved indigo cloth/cord tie cinching the sheaf waist in 3/4 view
    for x in range(10, 22):
        nx = (x - cx) / 5.8
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y0 = int(round(14.8 + 1.6 * arc))
        for dy in range(4):
            y = y0 + dy
            if x in (10, 21) or dy in (0, 3):
                put_px(img, x, y, navy[0])
            elif dy == 1:
                s = 5 if nx < -0.3 else (4 if nx < 0.25 else 3)
                put_px(img, x, y, navy[s])
            else:
                s = 3 if nx < -0.1 else (2 if nx < 0.45 else 1)
                put_px(img, x, y, navy[s])

    # Indigo knot and short hanging ribbon tails on front-right of waist
    for y in range(16, 20):
        for x in range(17, 21):
            if x in (17, 20) or y in (16, 19):
                put_px(img, x, y, navy[0])
            else:
                put_px(img, x, y, navy[5] if (x == 18 and y == 17) else navy[3])

    tails = [
        (17, 20, navy[0]), (18, 20, navy[3]), (19, 20, navy[0]),
        (17, 21, navy[0]), (18, 21, navy[2]), (19, 21, navy[0]),
        (18, 22, navy[0]),
        (20, 19, navy[0]), (21, 19, navy[2]), (22, 19, navy[0]),
        (20, 20, navy[0]), (21, 20, navy[1]), (22, 20, navy[0]),
        (21, 21, navy[0]),
    ]
    for tx, ty, tcol in tails:
        put_px(img, tx, ty, tcol)

    return img


def render_bottle_gourd(
    img: Image.Image,
    discs: list[tuple[float, float, float, float]],
    light_bias: float = 0.0,
    occlude_side: int = 0,
) -> set[tuple[int, int]]:
    cedar = PAL["cedar"]
    h_map: dict[tuple[int, int], float] = {}

    for y in range(32):
        for x in range(32):
            best_h = -1.0
            for cx, cy, rx, ry in discs:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    h = math.sqrt(max(0.0, 1.0 - d2))
                    if h > best_h:
                        best_h = h
            if best_h >= 0.0:
                h_map[(x, y)] = best_h

    mask = set(h_map.keys())

    # Darken existing neighbor pixels slightly where this gourd overlaps in front
    for x, y in mask:
        for ox, oy in ((-1, 0), (1, 0), (0, -1)):
            nb = (x + ox, y + oy)
            if nb not in mask and 0 <= nb[0] < 32 and 0 <= nb[1] < 32:
                r0, g0, b0, a0 = img.getpixel(nb)
                if a0 == 255 and (r0, g0, b0, 255) in cedar[2:]:
                    idx = cedar.index((r0, g0, b0, 255))
                    put_px(img, nb[0], nb[1], cedar[max(1, idx - 1)])

    belly_cx, belly_cy, belly_rx, _ = discs[0]

    for x, y in mask:
        is_edge = any(
            (x + ox, y + oy) not in mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, cedar[0])
            continue

        hl = h_map.get((x - 1, y), 0.0)
        hr = h_map.get((x + 1, y), 0.0)
        hu = h_map.get((x, y - 1), 0.0)
        hd = h_map.get((x, y + 1), 0.0)

        gx = (hl - hr) * 1.35
        gy = (hu - hd) * 1.35
        gz = max(0.25, h_map[(x, y)])
        norm = math.sqrt(gx * gx + gy * gy + gz * gz)
        nx, ny, nz = gx / norm, gy / norm, gz / norm

        lit = -0.62 * nx - 0.62 * ny + 0.48 * nz + light_bias

        # Subtle sun-dried calabash rib modulation on lower belly
        rel_x = (x - belly_cx) / belly_rx
        if y > belly_cy - 4:
            lit += 0.05 * math.cos(rel_x * 6.5)

        # Contact darkening between adjacent gourd bellies
        if occlude_side == 1 and x > belly_cx + 1.5 and y > 15:
            lit -= 0.18
        elif occlude_side == -1 and x < belly_cx - 1.5 and y > 15:
            lit -= 0.14

        if lit > 0.56:
            s = 6
        elif lit > 0.34:
            s = 5
        elif lit > 0.12:
            s = 4
        elif lit > -0.12:
            s = 3
        elif lit > -0.34:
            s = 2
        else:
            s = 1

        put_px(img, x, y, cedar[s])

    return mask


def make_sun_dried_gourd_stack() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    blue = PAL["blue"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]

    # Trefoil soft contact shadow under the three gourds
    draw_shadow_ellipse(img, 9.2, 26.4, 6.6, 2.2)
    draw_shadow_ellipse(img, 21.8, 26.4, 6.6, 2.2)
    draw_shadow_ellipse(img, 15.5, 28.8, 7.2, 2.2)

    # Gourd 1: Back-left large tan bottle gourd leaning neck inward to knot
    left_discs = [
        (8.5, 20.4, 6.4, 6.1),
        (9.5, 16.0, 4.2, 3.2),
        (10.5, 13.8, 3.3, 2.6),
        (11.3, 11.6, 2.2, 2.0),
        (12.0, 9.6, 1.9, 1.9),
        (12.5, 7.6, 1.8, 1.8),
        (12.7, 6.1, 1.7, 1.4),
    ]
    render_bottle_gourd(img, left_discs, light_bias=0.04, occlude_side=1)

    # Gourd 2: Back-right large tan bottle gourd leaning neck inward to knot
    right_discs = [
        (22.5, 20.4, 6.4, 6.1),
        (21.5, 16.0, 4.2, 3.2),
        (20.5, 13.8, 3.3, 2.6),
        (19.7, 11.6, 2.2, 2.0),
        (19.0, 9.6, 1.9, 1.9),
        (18.5, 7.6, 1.8, 1.8),
        (18.3, 6.1, 1.7, 1.4),
    ]
    render_bottle_gourd(img, right_discs, light_bias=-0.08, occlude_side=-1)

    # Gourd 3: Front-center large tan bottle gourd standing belly to belly
    front_discs = [
        (15.5, 23.0, 6.7, 6.2),
        (15.5, 18.2, 4.5, 3.3),
        (15.5, 15.6, 3.5, 2.6),
        (15.5, 13.0, 2.3, 2.1),
        (15.5, 10.6, 2.0, 2.0),
        (15.5, 8.2, 1.9, 1.9),
        (15.5, 6.0, 1.8, 1.5),
    ]
    render_bottle_gourd(img, front_discs, light_bias=0.02, occlude_side=0)

    # Highlight cut/dried neck caps peeking just above the cloth tie (y = 5..6)
    for ncx, shade_top in ((12.6, 5), (18.4, 4), (15.5, 5)):
        ix = int(round(ncx))
        put_px(img, ix, 5, cedar[0])
        put_px(img, ix, 6, cedar[shade_top])

    # Blue cloth wrapping tightly around all three narrow necks (y = 7..11)
    cx = 15.5
    for x in range(10, 22):
        nx = (x - cx) / 5.8
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y0 = int(round(6.6 + 1.2 * arc))
        for dy in range(4):
            y = y0 + dy
            if x in (10, 21) or dy in (0, 3):
                put_px(img, x, y, blue[0])
            elif dy == 1:
                s = 5 if nx < -0.25 else (4 if nx < 0.25 else 3)
                put_px(img, x, y, blue[s])
            else:
                s = 3 if nx < -0.15 else (2 if nx < 0.40 else 1)
                put_px(img, x, y, blue[s])

    # Blue cloth knot & fluttering cloth ends on the right side of the tie
    knot_pixels = {
        (18, 7): blue[0], (19, 7): blue[0], (20, 7): blue[0], (21, 7): blue[0],
        (18, 8): blue[0], (19, 8): blue[5], (20, 8): blue[4], (21, 8): blue[0],
        (22, 8): blue[0], (23, 8): blue[0],
        (18, 9): blue[0], (19, 9): blue[3], (20, 9): blue[2], (21, 9): blue[4],
        (22, 9): blue[3], (23, 9): blue[0], (24, 9): blue[0],
        (18, 10): blue[0], (19, 10): blue[0], (20, 10): blue[3], (21, 10): blue[0],
        (22, 10): blue[2], (23, 10): blue[2], (24, 10): blue[0],
        (19, 11): blue[0], (20, 11): blue[2], (21, 11): blue[0],
        (22, 11): blue[0], (23, 11): blue[0],
        (19, 12): blue[0], (20, 12): blue[1], (21, 12): blue[0],
        (20, 13): blue[0],
    }
    for (kx, ky), kcol in knot_pixels.items():
        put_px(img, kx, ky, kcol)

    # One crooked woody stem rising above the knot from the central gourd neck
    stem_core = {
        (15, 6): wood[3],
        (14, 5): wood[4],
        (15, 5): wood[2],
        (13, 4): wood[5],
        (14, 4): wood[3],
        (14, 3): wood[5],
        (15, 3): wood[3],
        (15, 2): wood[6],
        (16, 2): wood[5],
        (17, 2): wood[4],
        (16, 3): wood[2],
        (17, 3): wood[2],
    }
    for sx, sy in stem_core:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_p, ny_p = sx + ox, sy + oy
            if (nx_p, ny_p) not in stem_core and ny_p <= 6:
                put_px(img, nx_p, ny_p, wood[0])
    for (sx, sy), scol in stem_core.items():
        put_px(img, sx, sy, scol)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-caravan-copper-bread-drum": make_caravan_copper_bread_drum(),
        "fa-oasis-sesame-sheaf": make_oasis_sesame_sheaf(),
        "fa-sun-dried-gourd-stack": make_sun_dried_gourd_stack(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()