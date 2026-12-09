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
VALID_RGBS = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: RGB {(r, g, b)} not in palette at ({x}, {y})")


def build_napkin_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    white = PAL["white"]
    red = PAL["red"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under the broad hamper (offset slightly bottom-right)
    draw.rectangle([5, 29, 28, 30], fill=sh_soft)
    draw.rectangle([4, 28, 29, 29], fill=sh_soft)
    draw.rectangle([5, 28, 28, 29], fill=sh_dark)
    set_px(img, 29, 27, sh_soft)

    # 2. Braided side ear-handles
    for y in range(13, 19):
        if y in (13, 18):
            set_px(img, 2, y, cedar[0])
            set_px(img, 29, y, cedar[0])
        else:
            set_px(img, 1, y, cedar[0])
            set_px(img, 2, y, cedar[5] if y == 14 else (cedar[2] if y in (15, 16) else cedar[3]))
            set_px(img, 30, y, cedar[0])
            set_px(img, 29, y, cedar[3] if y == 14 else (cedar[1] if y in (15, 16) else cedar[2]))

    # 3. Back/side basket walls cradling the bulging linen + front wicker wall
    draw.rectangle([3, 9, 28, 27], fill=cedar[2])
    for y in range(9, 17):
        set_px(img, 3, y, cedar[0])
        set_px(img, 4, y, cedar[5] if y < 13 else cedar[4])
        set_px(img, 27, y, cedar[3] if y < 13 else cedar[2])
        set_px(img, 28, y, cedar[0])

    # Front wicker basket body (y=18..28, x=3..28)
    for x in range(4, 28):
        set_px(img, x, 28, cedar[0])
    for y in range(18, 28):
        set_px(img, 3, y, cedar[0])
        set_px(img, 28, y, cedar[0])
    set_px(img, 3, 27, (0, 0, 0, 0))
    set_px(img, 28, 27, sh_soft)
    set_px(img, 4, 27, cedar[0])
    set_px(img, 27, 27, cedar[0])

    # Woven wicker pattern on front face (y=19..27, x=4..27)
    for y in range(19, 27):
        offset = 0 if (y % 2 == 0) else 2
        for x in range(4, 28):
            phase = (x + offset) % 4
            if x < 11:
                base_idx = 4
            elif x < 20:
                base_idx = 3
            else:
                base_idx = 2

            if y == 19:
                # Subtle rim overhang shadow
                col = cedar[max(1, base_idx - 2)]
            elif phase == 0:
                # Vertical reed shadow slot
                col = cedar[max(0, base_idx - 2)]
            elif phase == 2:
                # Crown of horizontal woven reed
                col = cedar[min(6, base_idx + 1)]
            else:
                col = cedar[base_idx]
            set_px(img, x, y, col)

    # Braided bottom base trim at y=27
    for x in range(5, 27):
        idx = (3 if x % 2 == 0 else 2) if x < 18 else (2 if x % 2 == 0 else 1)
        set_px(img, x, 27, cedar[idx])

    # 4. Bulging folded cream table linen stacks (3 distinct overlapping folded piles, y=2..15)
    # Center-back tall folded pile (x=10..21, y=2..12)
    for y in range(2, 13):
        if y == 2:
            x0, x1 = 12, 19
        elif y == 3:
            x0, x1 = 10, 21
        else:
            x0, x1 = 10, 21
        for x in range(x0, x1 + 1):
            if y == 2 or (y == 3 and x in (10, 11, 20, 21)) or x in (10, 21):
                col = cream[0]
            elif y <= 6:
                if x <= 15 and y <= 5:
                    col = cream[6]
                elif x <= 18:
                    col = cream[5]
                else:
                    col = cream[4]
            elif y in (7, 9, 11):
                # Folded towel layer creases
                col = cream[2] if x < 17 else cream[1]
            else:
                col = cream[5] if x < 16 else cream[4]
            set_px(img, x, y, col)

    # Right folded linen pile (x=18..27, y=5..15)
    for y in range(5, 16):
        if y == 5:
            x0, x1 = 20, 25
        elif y == 6:
            x0, x1 = 19, 26
        else:
            x0, x1 = 18, 27
        for x in range(x0, x1 + 1):
            if y == 5 or (y == 6 and x in (19, 26)) or (y == 7 and x == 27) or x == 27:
                col = cream[0]
            elif x == 18 and y >= 7:
                col = cream[1]
            elif y <= 9:
                col = cream[5] if x <= 22 else (cream[4] if x <= 24 else cream[3])
            elif y in (10, 12, 14):
                col = cream[2] if x <= 22 else cream[1]
            else:
                col = cream[4] if x <= 23 else cream[3]
            set_px(img, x, y, col)

    # Left plump folded linen pile (x=4..14, y=4..15)
    for y in range(4, 16):
        if y == 4:
            x0, x1 = 7, 12
        elif y == 5:
            x0, x1 = 5, 13
        else:
            x0, x1 = 4, 14
        for x in range(x0, x1 + 1):
            if y == 4 or (y == 5 and x in (5, 6, 13)) or (y == 6 and x == 4) or x == 4:
                col = cream[0]
            elif x == 14 and y >= 6:
                col = cream[1]
            elif y <= 8:
                col = cream[6] if x <= 10 else cream[5]
            elif y in (9, 11, 13):
                col = cream[2] if x <= 10 else cream[1]
            elif y == 15:
                col = cream[3] if x <= 10 else cream[2]
            else:
                col = cream[6] if (y == 10 and 6 <= x <= 9) else (cream[5] if x <= 11 else cream[4])
            set_px(img, x, y, col)

    # 5. Low rolled braided front wicker rim (y=16..18, x=3..28)
    for x in range(4, 28):
        set_px(img, x, 15, cream[2] if x < 18 else cream[1])
    for y in range(16, 19):
        set_px(img, 3, y, cedar[0])
        set_px(img, 28, y, cedar[0])
        for x in range(4, 28):
            twist = (x + (y - 16)) % 3
            right_shade = 0 if x < 14 else (1 if x < 22 else 2)
            if y == 16:
                # Top lit crest of rolled wicker rim
                idx = (6 if twist == 0 else (5 if twist == 1 else 3)) - right_shade
            elif y == 17:
                # Mid curve of rolled rim
                idx = (5 if twist == 0 else (4 if twist == 1 else 2)) - right_shade
            else:
                # Bottom lip of rolled rim
                idx = 1 if x < 20 else 0
            set_px(img, x, y, cedar[max(0, min(6, idx))])

    # 6. Red-checkered cloth spilling over the low front rim (y=11..26)
    cloth_spans = {
        11: (15, 21),
        12: (14, 22),
        13: (13, 23),
        14: (13, 23),
        15: (13, 23),
        16: (13, 24),
        17: (13, 24),
        18: (13, 24),
        19: (13, 24),
        20: (13, 24),
        21: (13, 24),
        22: (13, 23),
        23: (14, 23),
        24: (15, 22),
        25: (16, 20),
        26: (17, 19),
    }

    # Cast shadow onto wicker wall & rim to the right and bottom of hanging cloth
    for y, (x0, x1) in cloth_spans.items():
        if y >= 16:
            if x1 + 1 <= 27:
                set_px(img, x1 + 1, y, cedar[0])
            if y + 1 <= 27:
                for sx in range(x0 + 1, min(27, x1 + 2)):
                    set_px(img, sx, y + 1, cedar[0])

    cloth_mask = {
        (x, y)
        for y, (x0, x1) in cloth_spans.items()
        for x in range(x0, x1 + 1)
    }

    for (x, y) in cloth_mask:
        is_border = any(
            (nx, ny) not in cloth_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            set_px(img, x, y, red[0])
            continue

        # Slight ripple fold shift in middle columns
        y_pat = y - (1 if 17 <= x <= 19 else 0)
        gx = (x - 14) // 2
        gy = (y_pat - 12) // 2
        check_sum = (gx % 2) + (gy % 2)

        if y in (16, 17):
            zone = "crest"
        elif y <= 15:
            zone = "top"
        elif x >= 21 or y >= 24:
            zone = "shade"
        else:
            zone = "front"

        if check_sum == 0:
            # Cream/white check square
            if zone == "crest":
                col = white[6]
            elif zone == "top":
                col = cream[6]
            elif zone == "front":
                col = cream[5]
            else:
                col = cream[3]
        elif check_sum == 1:
            # Mid-red gingham check square
            if zone == "crest":
                col = red[5]
            elif zone == "top":
                col = red[4]
            elif zone == "front":
                col = red[3]
            else:
                col = red[2]
        else:
            # Deep-red gingham intersection square
            if zone == "crest":
                col = red[3]
            elif zone == "top":
                col = red[2]
            elif zone == "front":
                col = red[1]
            else:
                col = red[0]

        set_px(img, x, y, col)

    return img


def draw_copper_pail(img, cx):
    orange = PAL["orange"]
    steel = PAL["steel"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Grounded contact shadow under squat pail
    for y in range(27, 31):
        for x in range(cx - 8, cx + 10):
            dx = (x - (cx + 0.6)) / 8.2
            dy = (y - 28.0) / 2.4
            d = dx * dx + dy * dy
            if d <= 1.0:
                set_px(img, x, y, sh_dark if d < 0.68 else sh_soft)

    # 2. Squat cylindrical copper body (y=13..28)
    body_hw = {
        13: 8, 14: 8, 15: 8, 16: 8, 17: 8, 18: 8, 19: 8, 20: 8, 21: 8, 22: 8,
        23: 7, 24: 7, 25: 7, 26: 6, 27: 5, 28: 3,
    }
    rng = random.Random(100 + cx)
    for y, hw in body_hw.items():
        for dx in range(-hw, hw + 1):
            x = cx + dx
            is_bottom_outline = (
                y == 28
                or (y >= 22 and abs(dx) > body_hw.get(y + 1, -1))
                or abs(dx) == hw
            )
            if is_bottom_outline:
                set_px(img, x, y, orange[0])
                continue

            u = dx / float(hw)
            if u < -0.62:
                idx = 3
            elif u < -0.25:
                idx = 5 if (y < 25 and u < -0.38) else 4
            elif u < 0.16:
                idx = 3
            elif u < 0.56:
                idx = 2
            elif u < 0.80:
                idx = 1
            else:
                idx = 2  # subtle rim bounce light on right

            # Subtle hammered copper facet dither
            if 16 <= y <= 25 and rng.random() < 0.16 and 1 < idx < 5:
                idx += -1 if (x + y) % 2 == 0 else 0

            set_px(img, x, y, orange[idx])

    # Curved horizontal copper reinforcing hoop + steel rivets
    for dx in range(-7, 8):
        x = cx + dx
        u = dx / 8.0
        curve = int(round(1.8 * math.sqrt(max(0.0, 1.0 - u * u))))
        yh = 20 + curve
        if abs(dx) == 7:
            set_px(img, x, yh, orange[0])
            set_px(img, x, yh + 1, orange[0])
        else:
            top_idx = 5 if dx < -1 else (4 if dx < 2 else (3 if dx < 5 else 2))
            bot_idx = 2 if dx < -1 else (1 if dx < 4 else 0)
            set_px(img, x, yh, orange[top_idx])
            set_px(img, x, yh + 1, orange[bot_idx])

    for rdx in (-5, 0, 5):
        rx = cx + rdx
        u = rdx / 8.0
        ry = 20 + int(round(1.8 * math.sqrt(max(0.0, 1.0 - u * u))))
        set_px(img, rx, ry, steel[5] if rdx <= 0 else steel[4])

    # 3. 3/4 oval top opening, rolled copper rim, and dark porter ale with foam inside
    rim_hw = {10: 4, 11: 6, 12: 7, 13: 8, 14: 8, 15: 7, 16: 6, 17: 4}
    for y, hw in rim_hw.items():
        for dx in range(-hw, hw + 1):
            x = cx + dx
            on_outer = (
                y in (10, 17)
                or abs(dx) == hw
                or abs(dx) > rim_hw.get(y - 1, -1)
                or abs(dx) > rim_hw.get(y + 1, -1)
            )
            if on_outer:
                if y == 10 or abs(dx) == hw:
                    set_px(img, x, y, orange[0])
                elif y == 17:
                    set_px(img, x, y, orange[0] if dx > 2 else orange[1])
                elif y <= 12:
                    set_px(img, x, y, orange[4] if dx < 0 else orange[3])
                else:
                    set_px(img, x, y, orange[5] if dx <= 1 else orange[3])
                continue

            # Rolled copper inner lip vs ale interior
            in_lip = (y == 11) or (y == 16) or (abs(dx) == hw - 1)
            if in_lip:
                if y == 11:
                    col = orange[4] if dx <= 0 else orange[3]
                elif y == 16:
                    col = orange[5] if dx <= 1 else orange[4]
                else:
                    col = orange[4] if dx < 0 else orange[2]
                set_px(img, x, y, col)
            else:
                # Interior wall (y=12) and dark rich porter ale + cream foam meniscus (y=13..15)
                if y == 12:
                    col = orange[1] if dx < 2 else orange[0]
                elif y == 13 and abs(dx) >= hw - 2:
                    col = cream[4] if dx < 0 else cream[3]
                elif y == 15 and abs(dx) <= 3:
                    col = cream[4] if dx <= 0 else cream[2]
                else:
                    col = wood[2] if (dx < -1 and y == 14) else (darkwood[2] if dx < 2 else darkwood[1])
                set_px(img, x, y, col)

    # 4. Outer iron ring handle & side lugs
    outer_dir = -1 if cx < 24 else 1
    hx = cx + outer_dir * 9
    lx = cx + outer_dir * 8
    set_px(img, lx, 15, steel[4] if outer_dir < 0 else steel[3])
    set_px(img, lx, 16, steel[1])
    set_px(img, hx, 15, steel[0])
    set_px(img, hx, 16, steel[5] if outer_dir < 0 else steel[4])
    set_px(img, hx, 17, steel[3] if outer_dir < 0 else steel[2])
    set_px(img, hx, 18, steel[0])


def build_porter_yoke():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    darkwood = PAL["darkwood"]
    orange = PAL["orange"]

    # 1. Draw both squat copper ale pails planted on the floor (gap x=19..28)
    draw_copper_pail(img, 10)
    draw_copper_pail(img, 37)

    # 2. Cast shadow of the oak yoke arms across the pail rims/ale (y=15..16)
    for x in list(range(3, 17)) + list(range(31, 45)):
        r, g, b, a = img.getpixel((x, 15))
        if a == 255:
            if (r, g, b, 255) in orange:
                set_px(img, x, 15, orange[1])
            else:
                set_px(img, x, 15, darkwood[0])

    # 3. Curved oak shoulder yoke spanning x=1..46 across both pails, arching high over gap x=19..28
    yoke_spans = {}
    for x in range(1, 47):
        d = abs(x - 23.5)
        if d >= 12.0:
            # Horizontal oak arms resting squarely across both pails
            if x in (1, 46):
                y0, y1 = 12, 14
            else:
                y0, y1 = 11, 15
        elif d >= 10.5:
            y0, y1 = 10, 14
        elif d >= 9.5:
            y0, y1 = 9, 14
        elif d >= 8.5:
            y0, y1 = 8, 13
        elif d >= 7.5:
            y0, y1 = 6, 12
        elif d >= 6.5:
            y0, y1 = 5, 11
        elif d >= 5.5:
            y0, y1 = 4, 10
        else:
            # Raised arch right above the open gap (x=19..28)
            if d <= 2.0:
                # Subtle carved ergonomic neck saddle in the very center
                y0, y1 = 3, 9
            else:
                y0, y1 = 2, 9
        yoke_spans[x] = (y0, y1)

    # Draw bare oak yoke beam first across x=1..46
    yoke_mask = {
        (x, y)
        for x, (y0, y1) in yoke_spans.items()
        for y in range(y0, y1 + 1)
    }
    for x, (y0, y1) in yoke_spans.items():
        for y in range(y0, y1 + 1):
            is_outline = any(
                (nx, ny) not in yoke_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_outline:
                set_px(img, x, y, wood[0])
                continue

            rel = y - y0
            span_h = y1 - y0
            right_dim = 1 if x > 31 else 0
            if rel == 1:
                # Bright 3/4 top bevel of oak yoke
                col = cedar[5] if (x < 16 and x % 5 != 0) else wood[6 - right_dim]
            elif rel <= max(2, span_h // 2):
                # 3/4 top oak plane with subtle wood grain
                grain = -1 if (x + y * 2) % 6 == 0 else 0
                col = wood[max(3, 5 - right_dim + grain)]
            else:
                # Thick front vertical oak face
                col = wood[max(1, 3 - right_dim - (1 if rel == span_h - 1 else 0))]
            set_px(img, x, y, col)

    # 4. Raised padded middle cushion wrapped around the center arch (x=18..29, above gap x=19..28)
    pad_spans = {}
    for x in range(18, 30):
        y0, y1 = yoke_spans[x]
        # Bolster padding sits 1px thicker around the raised center arch
        py0 = y0 if x in (18, 29) else max(1, y0 - 1)
        py1 = y1 if x in (18, 29) else y1 + 1
        pad_spans[x] = (py0, py1)

    pad_mask = {
        (x, y)
        for x, (y0, y1) in pad_spans.items()
        for y in range(y0, y1 + 1)
    }

    for x, (y0, y1) in pad_spans.items():
        for y in range(y0, y1 + 1):
            # Dark leather binding straps securing left & right ends of shoulder pad
            if x in (18, 29):
                if y in (y0, y1):
                    set_px(img, x, y, darkwood[0])
                elif y == y0 + 1:
                    set_px(img, x, y, wood[5] if x == 18 else wood[4])
                elif y <= y0 + 3:
                    set_px(img, x, y, darkwood[4] if x == 18 else darkwood[3])
                else:
                    set_px(img, x, y, darkwood[2])
                continue

            is_outline = any(
                (nx, ny) not in pad_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_outline:
                set_px(img, x, y, cream[0])
                continue

            rel = y - y0
            span_h = y1 - y0
            is_quilt_seam = x in (21, 26)
            right_shade = 1 if x >= 26 else 0

            if is_quilt_seam:
                idx = max(1, (4 if rel <= 2 else 2) - right_shade)
            elif rel == 1:
                idx = 6 - right_shade
            elif rel <= span_h // 2:
                idx = 5 - right_shade
            elif rel < span_h - 1:
                idx = 4 - right_shade
            else:
                idx = 2
            set_px(img, x, y, cream[idx])

    # Carved neck hollow dark inner shadow rim along back center (x=22..25)
    for x in range(22, 26):
        set_px(img, x, 3, cream[2])

    # 5. Iron yoke-to-pail coupling clasps over the center of each pail (x=9..10 and x=37..38)
    for cx_clasp in (9, 37):
        for dx in (0, 1):
            x = cx_clasp + dx
            set_px(img, x, 11, steel[0])
            set_px(img, x, 12, steel[5] if dx == 0 else steel[4])
            set_px(img, x, 13, steel[4] if dx == 0 else steel[3])
            set_px(img, x, 14, steel[2] if dx == 0 else steel[1])
            set_px(img, x, 15, steel[0])

    return img


def compute_rope_ring_pixels(cx, cy, rx_out, ry_out, rx_in, ry_in, tilt_slope=0.0):
    straw = PAL["straw"]
    z_slices = (-0.6, -0.3, 0.0, 0.3, 0.6)
    ring_info = {}

    x_min = int(math.floor(cx - rx_out - 2))
    x_max = int(math.ceil(cx + rx_out + 2))
    y_min = int(math.floor(cy - ry_out - 3))
    y_max = int(math.ceil(cy + ry_out + 3))

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            yc = cy + tilt_slope * (x - cx)
            best_z = None
            for z in z_slices:
                yz = yc - z
                d_out = ((x - cx) / rx_out) ** 2 + ((y - yz) / ry_out) ** 2
                d_in = ((x - cx) / rx_in) ** 2 + ((y - yz) / ry_in) ** 2
                if d_out <= 1.0 and d_in >= 1.0:
                    best_z = z
            if best_z is not None:
                ring_info[(x, y)] = (best_z, yc)

    colored = {}
    for (x, y), (best_z, yc) in ring_info.items():
        missing_up = (x, y - 1) not in ring_info
        missing_dn = (x, y + 1) not in ring_info
        missing_lt = (x - 1, y) not in ring_info
        missing_rt = (x + 1, y) not in ring_info

        if missing_up or missing_dn or missing_lt or missing_rt:
            # Inner upper lip of the front arc gets straw[1] so the front rope stays plump
            d_mid = ((x - cx) / ((rx_out + rx_in) * 0.5)) ** 2 + ((y - yc) / ((ry_out + ry_in) * 0.5)) ** 2
            if missing_up and not missing_dn and y > yc and d_mid < 1.0:
                colored[(x, y)] = straw[1]
            else:
                colored[(x, y)] = straw[0]
            continue

        theta = math.atan2((y - yc) / ry_out, (x - cx) / rx_out)
        twist = int(round((theta * 7.0 / math.pi) + (x - y) * 0.45)) % 3

        # Top-left directional lighting + 3D tube top highlight
        nx = (x - cx) / rx_out
        ny = (y - yc) / ry_out
        light = -0.55 * nx - 0.65 * ny + (0.45 if best_z >= 0.3 else -0.25)

        if light > 0.35:
            base = 4
        elif light > -0.15:
            base = 3
        else:
            base = 2

        shade = base + (1 if twist == 2 else (-1 if twist == 0 else 0))
        colored[(x, y)] = straw[max(1, min(5, shade))]

    return colored


def build_ring_toss():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Contact shadows under the cross-shaped oak foot & overhanging front ring
    draw.rectangle([3, 21, 10, 21], fill=sh_dark)
    set_px(img, 2, 21, sh_soft)
    draw.rectangle([20, 21, 28, 21], fill=sh_dark)
    set_px(img, 29, 20, sh_soft)
    set_px(img, 29, 21, sh_soft)
    draw.rectangle([12, 30, 23, 30], fill=sh_dark)
    set_px(img, 11, 30, sh_soft)
    set_px(img, 24, 29, sh_soft)
    set_px(img, 24, 30, sh_soft)
    set_px(img, 20, 11, sh_soft)
    set_px(img, 20, 12, sh_soft)

    # 2. Cross-shaped oak foot (+ layout in strict 3/4 top-down perspective)
    # Back oak arm (x=11..19, y=8..13)
    for y in range(8, 14):
        for x in range(11, 20):
            if y == 8:
                if 12 <= x <= 18:
                    set_px(img, x, y, wood[0])
            elif x in (11, 19):
                set_px(img, x, y, wood[0])
            elif x == 12:
                set_px(img, x, y, wood[6])
            else:
                grain = -1 if (x == 15 or (x == 17 and y >= 10)) else 0
                set_px(img, x, y, wood[5 + grain])

    # Horizontal oak beam: left arm (x=2..10), center lap (x=11..19), right arm (x=20..28), y=13..20
    for y in range(13, 21):
        for x in range(2, 29):
            if y == 13:
                if 3 <= x <= 10 or 20 <= x <= 27:
                    set_px(img, x, y, wood[0])
                elif 12 <= x <= 18:
                    set_px(img, x, y, wood[5])
                elif x in (11, 19):
                    set_px(img, x, y, wood[0])
                continue

            if y == 20:
                if x <= 10 or x >= 20:
                    set_px(img, x, y, wood[0])
                continue

            if x in (2, 28):
                set_px(img, x, y, wood[0])
                continue

            if y <= 17:
                # 3/4 top plane of horizontal arms & center intersection
                if x in (11, 19):
                    col = wood[3]  # half-lap carpentry seam
                elif y == 14:
                    col = cedar[5] if x < 10 else (wood[6] if x < 22 else wood[5])
                elif y == 17 and (x <= 10 or x >= 20):
                    col = wood[6] if x <= 10 else wood[5]
                else:
                    base = 5 if x < 23 else 4
                    grain = -1 if (x + y * 3) % 7 == 0 else 0
                    col = wood[base + grain]
                set_px(img, x, y, col)
            else:
                # Front vertical face of left & right oak arms (y=18..19)
                if x <= 10:
                    col = wood[3] if y == 18 else wood[2]
                    set_px(img, x, y, col)
                elif x >= 20:
                    col = wood[2] if y == 18 else wood[1]
                    set_px(img, x, y, col)

    # Front oak arm jutting forward (x=11..19, y=18..29)
    for y in range(18, 30):
        for x in range(11, 20):
            if y == 29:
                set_px(img, x, y, wood[0])
            elif x in (11, 19):
                set_px(img, x, y, wood[0])
            elif y <= 25:
                # 3/4 top plane of front oak arm
                if x == 12:
                    col = wood[6]
                elif x == 18:
                    col = wood[4]
                else:
                    grain = -1 if (x in (14, 17) and y % 4 != 0) else 0
                    col = wood[5 + grain]
                set_px(img, x, y, col)
            elif y == 26:
                # Front bevel lip of front arm
                set_px(img, x, y, wood[4] if x <= 15 else wood[3])
            else:
                # End-grain vertical front face (y=27..28)
                ring_grain = 1 if (y == 27 and x in (14, 16)) else 0
                base = 2 if y == 27 else 1
                set_px(img, x, y, wood[base + ring_grain])

    # 3. First broad rope ring encircling the base of the peg (cx=15.0, cy=15.3)
    ring1 = compute_rope_ring_pixels(
        cx=15.0, cy=15.3, rx_out=8.0, ry_out=3.6, rx_in=4.1, ry_in=1.9, tilt_slope=0.0
    )

    # Cast shadow of Ring 1 onto the oak cross arms
    for (x, y) in ring1:
        for sx, sy in ((x + 1, y + 1), (x, y + 1)):
            if (sx, sy) not in ring1 and 0 <= sx < 32 and 0 <= sy < 32:
                cur = img.getpixel((sx, sy))
                if cur in wood[2:]:
                    set_px(img, sx, sy, wood[2] if sy <= 18 else wood[3])

    # Draw back half of Ring 1 BEFORE the red peg
    for (x, y), col in ring1.items():
        if y <= 15:
            set_px(img, x, y, col)

    # 4. Thick red peg rising from center of cross (x=12..18, y=1..17)
    # Cylindrical shaft (y=4..17)
    shaft_cols = {
        12: red[0],
        13: red[3],
        14: red[5],
        15: red[4],
        16: red[2],
        17: red[1],
        18: red[0],
    }
    for y in range(4, 18):
        for x in range(12, 19):
            col = shaft_cols[x]
            if y == 6 and 13 <= x <= 17:
                # Turned wooden peg collar groove
                idx = max(0, red.index(col) - 1)
                col = red[idx]
            elif y == 7 and 13 <= x <= 16:
                idx = min(5, red.index(col) + 1)
                col = red[idx]
            elif y >= 15 and x in (14, 15):
                # Subtle ambient shading where peg enters rope ring
                idx = max(1, red.index(col) - 1)
                col = red[idx]
            set_px(img, x, y, col)

    # 3/4 oval top plane cap of thick red peg (y=1..4)
    for x in range(13, 18):
        set_px(img, x, 1, red[0])
    for y in (2, 3):
        set_px(img, 12, y, red[0])
        set_px(img, 18, y, red[0])
        for x in range(13, 18):
            if x <= 15 and y == 2:
                col = red[5]
            elif x <= 14 and y == 3:
                col = red[5]
            elif x <= 16:
                col = red[4]
            else:
                col = red[3]
            set_px(img, x, y, col)
    # Front rim highlight separating peg top plane from cylindrical shaft
    set_px(img, 13, 4, red[4])
    set_px(img, 14, 4, red[5])
    set_px(img, 15, 4, red[5])
    set_px(img, 16, 4, red[4])
    set_px(img, 17, 4, red[2])

    # Draw front half of Ring 1 AFTER the red peg so it wraps around its base
    for (x, y), col in ring1.items():
        if y >= 16:
            set_px(img, x, y, col)

    # 5. Second broad rope ring lying tilted across the front oak arm (cx=16.5, cy=25.0)
    ring2 = compute_rope_ring_pixels(
        cx=16.5, cy=25.0, rx_out=7.6, ry_out=3.6, rx_in=3.8, ry_in=1.9, tilt_slope=0.11
    )

    # Cast shadow of Ring 2 onto the oak front arm (visible inside the hole & below)
    for (x, y) in ring2:
        for sx, sy in ((x, y + 1), (x + 1, y + 1)):
            if (sx, sy) not in ring2 and 0 <= sx < 32 and 0 <= sy < 32:
                cur = img.getpixel((sx, sy))
                if cur in wood[1:]:
                    idx = max(1, wood.index(cur) - 2)
                    set_px(img, sx, sy, wood[idx])

    for (x, y), col in ring2.items():
        set_px(img, x, y, col)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-napkin-hamper", (32, 32), build_napkin_hamper()),
        ("fa-porter-yoke", (48, 32), build_porter_yoke()),
        ("fa-ring-toss", (32, 32), build_ring_toss()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()