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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def C(ramp_name, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp_name][idx])
    return (r, g, b, 255)


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal color ({r}, {g}, {b}) at ({x}, {y})")


def draw_moon_harp():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the soundbox
    for y in range(42, 47):
        for x in range(4, 29):
            dx = (x - 16.3) / 12.0
            dy = (y - 44.2) / 2.5
            d2 = dx * dx + dy * dy
            if d2 <= 0.55:
                put_px(img, x, y, C("asphalt", 0))
            elif d2 <= 1.0:
                put_px(img, x, y, C("asphalt", 1))

    # 2. Broad blue soundbox in 3/4 top-down view
    # Top plane: y = 27..33 (7 px tall top deck)
    for y in range(27, 34):
        t = (y - 27) / 6.0
        xl = int(round(7 - 2 * t))
        xr = int(round(25 + 2 * t))
        for x in range(xl, xr + 1):
            if y == 27 or x == xl or x == xr:
                put_px(img, x, y, C("blue", 0))
            elif y == 33:
                # Front bevel ridge separating top plane from front face
                if x < 14:
                    put_px(img, x, y, C("blue", 5))
                elif x < 22:
                    put_px(img, x, y, C("blue", 4))
                else:
                    put_px(img, x, y, C("blue", 3))
            else:
                if x < 13 and y <= 30:
                    put_px(img, x, y, C("blue", 4))
                elif x < 21:
                    put_px(img, x, y, C("blue", 3))
                else:
                    put_px(img, x, y, C("blue", 2))

    # Subtle inlaid border highlight on top deck
    draw.line([(8, 28), (18, 28)], fill=C("blue", 4))

    # Front face of soundbox: y = 34..44 (11 px tall), x = 5..27
    for y in range(34, 45):
        for x in range(5, 28):
            if y == 44:
                if 6 <= x <= 26:
                    put_px(img, x, y, C("blue", 0))
                continue
            if x == 5 or x == 27:
                put_px(img, x, y, C("blue", 0))
            elif (x == 6 and y == 43) or (x == 26 and y == 43):
                put_px(img, x, y, C("blue", 0))
            elif x == 6:
                put_px(img, x, y, C("blue", 4) if y < 38 else C("blue", 3))
            elif x == 26 or y == 43:
                put_px(img, x, y, C("blue", 1))
            else:
                val = x + (y - 34) * 1.1
                if val < 14:
                    put_px(img, x, y, C("blue", 3))
                elif val < 24:
                    put_px(img, x, y, C("blue", 2))
                else:
                    put_px(img, x, y, C("blue", 1))

    # Subtle corner accents on front face
    put_px(img, 7, 35, C("blue", 4))
    put_px(img, 8, 35, C("blue", 4))
    put_px(img, 7, 36, C("blue", 4))
    for x in range(8, 25):
        put_px(img, x, 42, C("blue", 1))

    # Diamond cutout centered on the front face at (16, 39)
    cx, cy = 16, 39
    for y in range(35, 44):
        for x in range(12, 21):
            md = abs(x - cx) + abs(y - cy)
            if md == 4:
                if (x - cx) + (y - cy) <= 0:
                    put_px(img, x, y, C("blue", 0))
                else:
                    put_px(img, x, y, C("blue", 5) if y >= 40 and x >= 17 else C("blue", 4))
            elif md == 3:
                if (x - cx) + (y - cy) < 0:
                    put_px(img, x, y, C("ink", 0))
                else:
                    put_px(img, x, y, C("wood", 4) if x >= 17 else C("wood", 3))
            elif md <= 2:
                if (x - cx) + (y - cy) <= 0:
                    put_px(img, x, y, C("navy", 0))
                else:
                    put_px(img, x, y, C("blue", 0))

    # 3. Carved bridge bar on the top plane of the blue soundbox
    for x in range(10, 23):
        put_px(img, x, 31, C("wood", 0))
        if x in (10, 22):
            put_px(img, x, 30, C("wood", 0))
        else:
            put_px(img, x, 30, C("wood", 5) if x < 17 else C("wood", 4))
    for x in range(11, 22):
        put_px(img, x, 29, C("wood", 2))

    # 4. Three thick gold strings (2 px wide each) stretching up from the bridge
    string_cols = [(11, 12), (15, 16), (19, 20)]
    for xl, xr in string_cols:
        for y in range(5, 31):
            if y == 30:
                put_px(img, xl, y, C("yellow", 4))
                put_px(img, xr, y, C("yellow", 1))
            elif y <= 8:
                put_px(img, xl, y, C("yellow", 3))
                put_px(img, xr, y, C("yellow", 1))
            elif y < 16:
                put_px(img, xl, y, C("yellow", 5))
                put_px(img, xr, y, C("yellow", 3))
            elif y < 25:
                put_px(img, xl, y, C("yellow", 4))
                put_px(img, xr, y, C("yellow", 2))
            else:
                put_px(img, xl, y, C("yellow", 3))
                put_px(img, xr, y, C("yellow", 2))

    # 5. Crescent of ivory wood sweeping up from left of soundbox over the strings
    mask = set()
    for y in range(2, 32):
        for x in range(2, 28):
            outer = ((x - 15.2) / 12.4) ** 2 + ((y - 17.5) / 15.5) ** 2 <= 1.0
            inner = ((x - 18.5) / 9.7) ** 2 + ((y - 18.8) / 12.0) ** 2 <= 1.0
            if outer and not inner:
                if x > 13 and y > 13:
                    continue
                if y >= 28 and x > 10:
                    continue
                if y == 31 and (x < 6 or x > 9):
                    continue
                mask.add((x, y))

    # Ensure crisp crescent upper horn point
    mask.add((25, 10))
    mask.add((26, 10))
    mask.add((26, 11))

    # Shade ivory wood crescent with 3/4 top-plane volume and cream[0] outline
    outline = set()
    for (x, y) in mask:
        if any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            outline.add((x, y))

    for (x, y) in mask:
        if (x, y) in outline:
            put_px(img, x, y, C("cream", 0))
        else:
            top_dist1 = (x, y - 1) in outline
            top_dist2 = (x, y - 2) in outline and y < 11
            left_edge = (x - 1, y) in outline
            bot_edge = (x, y + 1) in outline
            right_edge = (x + 1, y) in outline

            if top_dist1 or top_dist2:
                # 3/4 visible top thickness plane of the ivory crescent
                put_px(img, x, y, C("cream", 6) if x < 18 else C("cream", 5))
            elif left_edge:
                put_px(img, x, y, C("cream", 5) if y < 22 else C("cream", 4))
            elif bot_edge:
                put_px(img, x, y, C("cream", 1) if x > 12 else C("cream", 2))
            elif right_edge:
                put_px(img, x, y, C("cream", 2))
            else:
                put_px(img, x, y, C("cream", 4) if (x + y < 28) else C("cream", 3))

    # Decorative carved scroll accent on the broad left curve & base collar
    put_px(img, 5, 17, C("cream", 6))
    put_px(img, 5, 18, C("cream", 5))
    put_px(img, 6, 19, C("cream", 2))
    put_px(img, 7, 29, C("cream", 5))
    put_px(img, 8, 29, C("cream", 4))
    put_px(img, 9, 29, C("cream", 2))

    # Gold tuning pegs mounted into the upper crescent arch above each string
    peg_coords = [(11, 5), (15, 4), (19, 5)]
    for px_x, px_y in peg_coords:
        put_px(img, px_x, px_y, C("yellow", 5))
        put_px(img, px_x + 1, px_y, C("yellow", 3))
        put_px(img, px_x, px_y + 1, C("yellow", 2))
        put_px(img, px_x + 1, px_y + 1, C("yellow", 0))

    return img


def draw_spellbook_steps():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque contact shadow at base of crooked stack
    for y in range(27, 32):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.8
            dy = (y - 29.3) / 2.3
            d2 = dx * dx + dy * dy
            if d2 <= 0.55:
                put_px(img, x, y, C("asphalt", 0))
            elif d2 <= 1.0:
                put_px(img, x, y, C("asphalt", 1))

    # Helper to draw a closed oversized spellbook in 3/4 view with crooked tilt
    def render_book(x_front_l, x_front_r, y_front_fn, back_depth, side_dir, side_w, cover_ramp, cover_shades):
        c_out, c_dark, c_mid, c_lit, c_hi = [C(cover_ramp, idx) for idx in cover_shades]

        # Top plane of cover
        for x in range(x_front_l, x_front_r + 1):
            yf = y_front_fn(x)
            yb = yf - back_depth
            for y in range(yb, yf):
                if y == yb:
                    put_px(img, x, y, c_out)
                elif (side_dir == 1 and x == x_front_l) or (side_dir == -1 and x == x_front_r):
                    put_px(img, x, y, c_out)
                elif y == yb + 1 or (side_dir == 1 and x == x_front_l + 1):
                    put_px(img, x, y, c_lit)
                else:
                    if (x - x_front_l) + (y - yb) * 1.3 < (x_front_r - x_front_l) * 0.65:
                        put_px(img, x, y, c_mid)
                    else:
                        put_px(img, x, y, c_dark)

        # Front face: overhanging top cover lip + 4px thick cream page block + bottom cover rim
        for x in range(x_front_l, x_front_r + 1):
            yf = y_front_fn(x)
            # Top cover front lip
            if x == x_front_l or x == x_front_r:
                put_px(img, x, yf, c_out)
            else:
                put_px(img, x, yf, c_hi if x < (x_front_l + x_front_r) // 2 else c_lit)

            # Bottom cover rim & outline (yf+5, yf+6)
            if x == x_front_l or x == x_front_r:
                put_px(img, x, yf + 5, c_out)
            else:
                put_px(img, x, yf + 5, c_mid if x < (x_front_l + x_front_r) // 2 else c_dark)
            put_px(img, x, yf + 6, c_out)

            # Thick cream page block (recessed 1px inside cover ends)
            if x == x_front_l:
                for dy in range(1, 5):
                    if side_dir == -1:
                        put_px(img, x, yf + dy, C("cream", 2))
                    else:
                        put_px(img, x, yf + dy, C("cream", 0))
            elif x == x_front_r:
                for dy in range(1, 5):
                    if side_dir == 1:
                        put_px(img, x, yf + dy, C("cream", 2))
                    else:
                        put_px(img, x, yf + dy, C("cream", 0))
            else:
                rel = (x - x_front_l) / max(1, (x_front_r - x_front_l))
                # Row 1: shadow directly under top cover overhang
                put_px(img, x, yf + 1, C("cream", 3) if rel < 0.45 else C("cream", 2))
                # Row 2: bright lit page block
                if rel < 0.35:
                    put_px(img, x, yf + 2, C("cream", 6))
                elif rel < 0.72:
                    put_px(img, x, yf + 2, C("cream", 5))
                else:
                    put_px(img, x, yf + 2, C("cream", 3))
                # Row 3: horizontal page-layer striation
                if rel < 0.35:
                    put_px(img, x, yf + 3, C("cream", 4) if x % 3 != 0 else C("cream", 5))
                elif rel < 0.72:
                    put_px(img, x, yf + 3, C("cream", 3) if x % 2 == 0 else C("cream", 4))
                else:
                    put_px(img, x, yf + 3, C("cream", 2))
                # Row 4: lower page block above bottom cover
                if rel < 0.45:
                    put_px(img, x, yf + 4, C("cream", 5))
                elif rel < 0.78:
                    put_px(img, x, yf + 4, C("cream", 4))
                else:
                    put_px(img, x, yf + 4, C("cream", 2))

        # Angled side face showing 3/4 depth (receding up-right if side_dir==1, up-left if side_dir==-1)
        base_x = x_front_r if side_dir == 1 else x_front_l
        base_y = y_front_fn(base_x)
        for step in range(1, side_w + 1):
            sx = base_x + step * side_dir
            sy = base_y - step * 2
            # Connect top plane slice above side face
            yb_target = (y_front_fn(base_x) - back_depth)
            for ty in range(yb_target, sy):
                if ty == yb_target or step == side_w:
                    put_px(img, sx, ty, c_out)
                else:
                    put_px(img, sx, ty, c_dark if side_dir == 1 else c_lit)
            # Side cover lips & side cream page block
            put_px(img, sx, sy, c_out if step == side_w else (c_dark if side_dir == 1 else c_lit))
            if step > 1:
                put_px(img, sx, sy - 1, c_out if step == side_w else c_dark)
            for dy in range(1, 5):
                if step == side_w:
                    put_px(img, sx, sy + dy, C("cream", 0))
                else:
                    shade = 1 if (side_dir == 1 and dy % 2 == 1) else (2 if side_dir == 1 else 4)
                    put_px(img, sx, sy + dy, C("cream", shade))
            put_px(img, sx, sy + 5, c_out if step == side_w else c_dark)
            put_px(img, sx, sy + 6, c_out)
            if step < side_w:
                put_px(img, sx, sy + 7, c_out)

    # 2. Bottom Spellbook (Book 1): deep teal tome shifted left, tilted +1px down-right
    render_book(
        x_front_l=2,
        x_front_r=24,
        y_front_fn=lambda x: 23 if x < 14 else 24,
        back_depth=6,
        side_dir=1,
        side_w=3,
        cover_ramp="teal",
        cover_shades=(0, 1, 2, 3, 4),
    )
    # Cast shadow on Book 1's top cover where Book 2 sits
    for x in range(6, 26):
        put_px(img, x, 22 if x < 16 else 23, C("teal", 0))
        put_px(img, x, 21 if x < 16 else 22, C("teal", 1))
    # Little red bookmark ribbon peeking from Book 1's cream pages
    put_px(img, 8, 26, C("red", 3))
    put_px(img, 8, 27, C("red", 4))
    put_px(img, 7, 28, C("red", 2))

    # 3. Middle Spellbook (Book 2): crimson tome shifted right, tilted opposite way (-1px up-right)
    render_book(
        x_front_l=8,
        x_front_r=29,
        y_front_fn=lambda x: 17 if x < 19 else 16,
        back_depth=6,
        side_dir=-1,
        side_w=3,
        cover_ramp="maple",
        cover_shades=(0, 1, 2, 4, 5),
    )
    # Gold corner trim on Book 2's exposed right cover corner
    put_px(img, 27, 15, C("yellow", 4))
    put_px(img, 28, 15, C("yellow", 3))
    put_px(img, 28, 14, C("yellow", 3))
    # Cast shadow on Book 2's top cover under Book 3
    for x in range(7, 25):
        put_px(img, x, 15, C("maple", 0))

    # 4. Top Spellbook (Book 3): purple top cover with prominent brass clasp facing forward
    # Draw custom multi-ramp purple top cover using ink + concrete/pink shades for rich volume
    x3_l, x3_r = 4, 23
    y3_fn = lambda x: 9 if x < 14 else 10
    back3 = 7

    # Side & page structure first
    render_book(
        x_front_l=x3_l,
        x_front_r=x3_r,
        y_front_fn=y3_fn,
        back_depth=back3,
        side_dir=1,
        side_w=3,
        cover_ramp="ink",
        cover_shades=(0, 1, 2, 2, 2),
    )

    # Enrich the purple top plane with 5 distinct purple/plum palette shades
    for x in range(x3_l, x3_r + 1):
        yf = y3_fn(x)
        yb = yf - back3
        for y in range(yb, yf):
            if y == yb or x == x3_l:
                put_px(img, x, y, C("ink", 0))
            elif y == yb + 1 or x == x3_l + 1:
                put_px(img, x, y, C("concrete", 2) if x < 15 else C("concrete", 1))
            else:
                val = (x - x3_l) + (y - yb) * 1.4
                if val < 8:
                    put_px(img, x, y, C("concrete", 1))
                elif val < 15:
                    put_px(img, x, y, C("rooftile", 1))
                elif val < 20:
                    put_px(img, x, y, C("ink", 2))
                else:
                    put_px(img, x, y, C("ink", 1))
        # Highlighted front cover lip
        if x3_l < x < x3_r:
            put_px(img, x, yf, C("pink", 2) if x < 13 else C("concrete", 1))

    # Gold corner brackets & embossed arcane motif on the purple top cover
    put_px(img, 5, 8, C("yellow", 4))
    put_px(img, 6, 8, C("yellow", 3))
    put_px(img, 5, 7, C("yellow", 4))
    put_px(img, 22, 9, C("yellow", 3))
    put_px(img, 21, 9, C("yellow", 2))
    put_px(img, 22, 8, C("yellow", 2))

    # Arcane glyph inset on purple cover
    for gx, gy in ((12, 5), (15, 5), (13, 4), (14, 4), (13, 6), (14, 6)):
        put_px(img, gx, gy, C("pink", 2))
    put_px(img, 13, 5, C("yellow", 4))
    put_px(img, 14, 5, C("yellow", 3))

    # 5. Brass clasp on the front center of the purple top cover latching over the cream pages
    # Clasp spans x = 12..15, folding from top cover (y=7..9) down across pages (y=10..14)
    for x in range(11, 17):
        for y in range(7, 16):
            if x in (11, 16):
                if 8 <= y <= 14:
                    put_px(img, x, y, C("yellow", 0))
            else:
                if y == 7 or y == 15:
                    put_px(img, x, y, C("yellow", 0))
                elif y == 8:
                    # Top hinge plate resting on purple cover
                    put_px(img, x, y, C("yellow", 5) if x in (12, 13) else C("yellow", 4))
                elif y == 9:
                    # Bright front bend over the cover edge
                    put_px(img, x, y, C("yellow", 5) if x < 15 else C("yellow", 4))
                elif y in (10, 11, 13):
                    put_px(img, x, y, C("yellow", 4) if x == 12 else (C("yellow", 3) if x < 15 else C("yellow", 2)))
                elif y == 12:
                    # Dark keyhole / rivet detail in the middle of the clasp
                    if x in (13, 14):
                        put_px(img, x, y, C("yellow", 0))
                    else:
                        put_px(img, x, y, C("yellow", 4) if x == 12 else C("yellow", 2))
                elif y == 14:
                    put_px(img, x, y, C("yellow", 2) if x < 14 else C("yellow", 1))

    return img


def draw_mage_hat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Cohesive 7-shade plum felt ramp from locked palette
    PLUM = [
        C("pink", 0),      # 0: #3c1c38 darkest plum outline
        C("brick", 1),     # 1: #4a2236 deep fold shadow
        C("rooftile", 1),  # 2: #562945 dark plum shadow
        C("pink", 1),      # 3: #6a3050 mid plum felt
        C("pink", 2),      # 4: #984c6a lit plum felt
        C("pink", 3),      # 5: #c47088 bright highlight ridge
        C("pink", 4),      # 6: #e09aa8 sharp top-left specular felt fuzz
    ]

    # 1. Opaque contact shadow beneath broad brim
    for y in range(24, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.8
            dy = (y - 26.5) / 4.2
            d2 = dx * dx + dy * dy
            if d2 <= 0.58:
                put_px(img, x, y, C("asphalt", 0))
            elif d2 <= 1.0:
                put_px(img, x, y, C("asphalt", 1))

    # 2. Broad folded brim in 3/4 top-down perspective (x = 1..29, y = 15..28)
    brim_mask = set()
    for y in range(15, 29):
        for x in range(1, 30):
            wave = 0.55 * math.sin((x - 3) * 0.48)
            dx = (x - 15.0) / 14.0
            dy = (y - (21.6 + wave)) / 6.1
            if dx * dx + dy * dy <= 1.0:
                brim_mask.add((x, y))
            # Add extra front folded cuff thickness
            dy_thick = (y - (22.3 + wave)) / 6.1
            if y >= 22 and dx * dx + dy_thick * dy_thick <= 0.98:
                brim_mask.add((x, y))

    brim_outline = {
        (x, y)
        for (x, y) in brim_mask
        if any((x + dx, y + dy) not in brim_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
    }

    for (x, y) in brim_mask:
        if (x, y) in brim_outline:
            put_px(img, x, y, PLUM[0])
            continue

        wave = 0.55 * math.sin((x - 3) * 0.48)
        dx = (x - 15.0) / 14.0
        dy = (y - (21.6 + wave)) / 6.1
        r = math.sqrt(dx * dx + dy * dy)

        # Front thickness wall just above bottom outline
        if y >= 23 and ((x, y + 1) in brim_outline or (x, y + 2) in brim_outline and y >= 26):
            if (x, y + 1) in brim_outline:
                put_px(img, x, y, PLUM[3] if x < 12 else (PLUM[2] if x < 21 else PLUM[1]))
            else:
                # Rolled top lip of the folded front brim
                put_px(img, x, y, PLUM[5] if x < 13 else (PLUM[4] if x < 20 else PLUM[3]))
        elif r >= 0.76:
            # Upward-folded outer brim cuff
            if x < 11 and y < 24:
                put_px(img, x, y, PLUM[5])
            elif x < 17:
                put_px(img, x, y, PLUM[4])
            elif x < 24:
                put_px(img, x, y, PLUM[3])
            else:
                put_px(img, x, y, PLUM[2])
        elif 0.63 <= r < 0.76 and y >= 19:
            # Distinct fold crease trough separating rolled outer cuff from inner brim floor
            put_px(img, x, y, PLUM[1] if x >= 13 else PLUM[2])
        else:
            # Inner top plane of the broad brim (with crown cast shadow on the right)
            if x < 11:
                put_px(img, x, y, PLUM[4] if y < 22 else PLUM[3])
            elif x < 18:
                put_px(img, x, y, PLUM[3])
            elif x < 23:
                put_px(img, x, y, PLUM[2])
            else:
                put_px(img, x, y, PLUM[1])

    # Crisp diagonal felt overlap folds on left and front-right of brim
    for fx, fy in ((3, 21), (4, 22), (5, 22), (6, 23)):
        put_px(img, fx, fy, PLUM[1])
        put_px(img, fx, fy - 1, PLUM[5])
    for fx, fy in ((22, 25), (23, 25), (24, 24), (25, 24)):
        put_px(img, fx, fy, PLUM[0])
        put_px(img, fx, fy - 1, PLUM[3])

    # 3. Conical crown with sharply crooked tip hanging over to the right
    crown_spans = {
        2: [(13, 16)],
        3: [(12, 18)],
        4: [(11, 20)],
        5: [(11, 21)],
        6: [(10, 23)],
        7: [(10, 24)],
        8: [(10, 18), (21, 25)],
        9: [(10, 18), (23, 26)],
        10: [(10, 18), (25, 27)],
        11: [(9, 18)],
        12: [(9, 19)],
        13: [(9, 19)],
        14: [(9, 20)],
        15: [(8, 21)],
        16: [(8, 21)],
        17: [(8, 22)],
        18: [(8, 22)],
    }

    crown_mask = set()
    for y, spans in crown_spans.items():
        for xl, xr in spans:
            for x in range(xl, xr + 1):
                crown_mask.add((x, y))

    crown_outline = {
        (x, y)
        for (x, y) in crown_mask
        if y < 17 and any((x + dx, y + dy) not in crown_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
    }
    for y in (17, 18):
        for x in (8, 22):
            crown_outline.add((x, y))

    for (x, y) in crown_mask:
        if (x, y) in crown_outline:
            put_px(img, x, y, PLUM[0])
            continue

        # Top-left lit ridge along cone slope & top of crooked bend
        is_top_ridge = (x, y - 1) in crown_outline
        is_left_lit = (x - 1, y) in crown_outline or (x - 2, y) in crown_outline

        if (x in (13, 14, 15) and y in (3, 4)):
            put_px(img, x, y, PLUM[6])
        elif is_top_ridge and x < 23:
            put_px(img, x, y, PLUM[5] if x < 19 else PLUM[4])
        elif is_left_lit:
            put_px(img, x, y, PLUM[5] if y < 12 else PLUM[4])
        elif (x, y + 1) in crown_outline and x >= 19:
            put_px(img, x, y, PLUM[1])
        else:
            if x <= 13:
                put_px(img, x, y, PLUM[4])
            elif x <= 16:
                put_px(img, x, y, PLUM[3])
            elif x <= 18:
                put_px(img, x, y, PLUM[2])
            else:
                put_px(img, x, y, PLUM[2] if y <= 6 else PLUM[1])

    # Sharp felt crook creases at the bend & mid-cone pinch
    for cx_p, cy_p in ((14, 6), (15, 6), (16, 7), (17, 7), (18, 7), (19, 7)):
        put_px(img, cx_p, cy_p, PLUM[0] if cx_p >= 17 else PLUM[1])
    for cx_p, cy_p in ((13, 5), (14, 5), (15, 5), (16, 6)):
        put_px(img, cx_p, cy_p, PLUM[4])
    for cx_p, cy_p in ((12, 12), (13, 12), (14, 13), (15, 13), (16, 13)):
        put_px(img, cx_p, cy_p, PLUM[2])
    for cx_p, cy_p in ((11, 11), (12, 11), (13, 11)):
        put_px(img, cx_p, cy_p, PLUM[5])

    # 4. Curved dark leather hatband wrapping around the base of the crown
    for x in range(8, 23):
        curve = int(round(2.4 * math.sin((x - 8) / 14.0 * math.pi)))
        yb = 16 + curve
        for dy in range(4):
            y = yb + dy
            if x in (8, 22) or dy in (0, 3):
                put_px(img, x, y, C("darkwood", 0))
            else:
                if x < 12:
                    put_px(img, x, y, C("darkwood", 4) if dy == 1 else C("darkwood", 3))
                elif x < 18:
                    put_px(img, x, y, C("darkwood", 3) if dy == 1 else C("darkwood", 2))
                else:
                    put_px(img, x, y, C("darkwood", 1))

    # 5. Square brass buckle facing forward on the hatband (centered at x=15, y=19)
    # Outer dark brass outline hugging the 5x5 gold square frame (13..17 x 17..21)
    for x in range(13, 18):
        put_px(img, x, 16, C("yellow", 0))
        put_px(img, x, 22, C("yellow", 0))
    for y in range(17, 22):
        put_px(img, 12, y, C("yellow", 0))
        put_px(img, 18, y, C("yellow", 0))

    # 5x5 square brass frame
    top_bar = [5, 4, 4, 3, 2]
    bot_bar = [2, 3, 2, 1, 1]
    left_bar = [5, 4, 4, 3, 2]
    right_bar = [2, 3, 2, 1, 1]
    for i, shade in enumerate(top_bar):
        put_px(img, 13 + i, 17, C("yellow", shade))
    for i, shade in enumerate(bot_bar):
        put_px(img, 13 + i, 21, C("yellow", shade))
    for i, shade in enumerate(left_bar):
        put_px(img, 13, 17 + i, C("yellow", shade))
    for i, shade in enumerate(right_bar):
        put_px(img, 17, 17 + i, C("yellow", shade))

    # 3x3 inner buckle opening with dark leather strap & brass prong
    for y in range(18, 21):
        for x in range(14, 17):
            put_px(img, x, y, C("darkwood", 0) if (x == 14 and y == 18) else C("darkwood", 1))
    put_px(img, 16, 19, C("darkwood", 2))
    put_px(img, 14, 19, C("yellow", 5))
    put_px(img, 15, 19, C("yellow", 4))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-moon-harp", (32, 48), draw_moon_harp()),
        ("fa-spellbook-steps", (32, 32), draw_spellbook_steps()),
        ("fa-mage-hat", (32, 32), draw_mage_hat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()