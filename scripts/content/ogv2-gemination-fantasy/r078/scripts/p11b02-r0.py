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
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode or size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_chestnut_song_shell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    white = PAL["white"]
    green = PAL["green"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the lower chestnut shell
    for y in range(26, 31):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.4) ** 2 + ((y - 28.1) / 2.2) ** 2
            if d <= 1.0:
                put(img, x, y, asphalt[0] if d < 0.55 else asphalt[1])

    # 2. Open pointed chestnut lid (tilted up in 3/4 view, spiky outside, smooth cream inside)
    put(img, 15, 1, wood[4])
    put(img, 16, 1, wood[0])

    lid_bounds = {}
    for y in range(2, 15):
        t = (y - 2) / 12.0
        hw = 1.0 + 9.2 * (t ** 0.72)
        xl = int(round(15.5 - hw))
        xr = int(round(15.5 + hw))
        lid_bounds[y] = (xl, xr)
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 2:
                put(img, x, y, wood[0])
            elif x == xl + 1 or x == xr - 1 or y <= 4:
                if x < 15.5:
                    put(img, x, y, wood[6] if (y <= 5 or x == xl + 1) else wood[5])
                else:
                    put(img, x, y, wood[3] if y < 8 else wood[2])
            else:
                # Smooth concave cream interior of the open lid
                if x == xl + 2 or y == 5:
                    put(img, x, y, cream[1])
                elif x == xr - 2:
                    put(img, x, y, cream[3])
                elif x == 15 and 6 <= y <= 12:
                    put(img, x, y, cream[2])
                elif x + y < 23:
                    put(img, x, y, cream[3])
                elif x + y < 27:
                    put(img, x, y, cream[4])
                else:
                    put(img, x, y, cream[5])

    # Spiky burr projections around the lid's outer brown shell
    for sy in (3, 5, 8, 11):
        xl, xr = lid_bounds[sy]
        # Left lit spikes
        put(img, xl - 1, sy, cedar[5])
        put(img, xl - 1, sy + 1, wood[4])
        put(img, xl - 2, sy, wood[0])
        # Right shaded spikes
        put(img, xr + 1, sy, wood[3])
        put(img, xr + 1, sy + 1, wood[2])
        put(img, xr + 2, sy, wood[0])

    # 3. Lower chestnut shell bowl front/side exterior wall (spiky brown hull)
    def bowl_y_bot(x):
        if x in (15, 16):
            return 28
        dx = abs(x - 15.5) / 11.5
        return int(round(27.6 - 8.6 * (dx ** 1.75)))

    for x in range(4, 28):
        yb = bowl_y_bot(x)
        for y in range(17, yb + 1):
            if y == yb or x == 4 or x == 27:
                put(img, x, y, wood[0])
            else:
                nx = (x - 15.5) / 11.5
                ny = (y - 18.0) / 10.0
                light = -0.65 * nx - 0.45 * ny
                if y >= yb - 2 and 12 <= x <= 19:
                    # Pale chestnut hilum base patch
                    put(img, x, y, cedar[4] if x <= 15 else cedar[3])
                elif light > 0.24:
                    put(img, x, y, wood[5])
                elif light > -0.06:
                    put(img, x, y, wood[4])
                elif light > -0.34:
                    put(img, x, y, wood[3])
                elif light > -0.58:
                    put(img, x, y, wood[2])
                else:
                    put(img, x, y, wood[1])

    put(img, 14, 26, straw[3])
    put(img, 15, 27, cedar[5])

    # 4. Lower bowl 3/4 top rim and smooth cream recessed interior
    for y in range(13, 23):
        for x in range(4, 28):
            d_out = ((x - 15.5) / 11.6) ** 2 + ((y - 17.6) / 4.4) ** 2
            d_in = ((x - 15.5) / 9.3) ** 2 + ((y - 17.6) / 3.2) ** 2
            if d_out <= 1.0:
                if d_in <= 1.0:
                    if y <= 15 or (x <= 8 and y <= 17):
                        put(img, x, y, cream[1] if d_in > 0.72 else cream[2])
                    elif x + y < 33:
                        put(img, x, y, cream[3])
                    else:
                        put(img, x, y, cream[4])
                else:
                    if d_out > 0.80 and (y <= 15 or x <= 5 or x >= 26):
                        put(img, x, y, wood[0])
                    elif d_in < 1.25 and y >= 19:
                        put(img, x, y, wood[2])
                    elif x + y < 33:
                        put(img, x, y, wood[6] if (x < 13 and y < 18) else wood[5])
                    else:
                        put(img, x, y, wood[4] if x < 21 else wood[3])

    # Small brass hinges joining upper and lower shell halves
    for hx in (9, 22):
        put(img, hx, 13, yellow[0])
        put(img, hx, 14, yellow[4] if hx < 16 else yellow[3])
        put(img, hx + 1, 14, yellow[2])

    # Exterior burr spikes along lower bowl sides and across front brown hull
    # Side spikes at rim & mid-bowl
    put(img, 3, 17, cedar[5])
    put(img, 2, 16, cedar[6])
    put(img, 3, 18, wood[0])
    put(img, 3, 20, cedar[5])
    put(img, 2, 20, wood[5])
    put(img, 3, 21, wood[0])

    put(img, 28, 17, wood[4])
    put(img, 29, 16, wood[3])
    put(img, 28, 18, wood[0])
    put(img, 28, 20, wood[3])
    put(img, 29, 20, wood[2])
    put(img, 28, 21, wood[0])

    # Bottom-curve spikes anchored directly to bowl_y_bot
    for sx in (6, 9, 12):
        sy = bowl_y_bot(sx)
        put(img, sx - 1, sy, cedar[5] if sx < 10 else wood[5])
        put(img, sx - 1, sy + 1, wood[0])
    for sx in (25, 22, 19):
        sy = bowl_y_bot(sx)
        put(img, sx + 1, sy, wood[3] if sx < 23 else wood[2])
        put(img, sx + 1, sy + 1, wood[0])

    # Raised prickly thorns across front chestnut shell face
    front_thorns = [(7, 21), (10, 23), (13, 24), (17, 24), (20, 23), (23, 21), (15, 23)]
    for tx, ty in front_thorns:
        put(img, tx, ty, cedar[5] if tx <= 15 else wood[5])
        put(img, tx + 1, ty + 1, wood[1] if tx <= 15 else wood[0])

    # 5. Rolled music scroll resting inside the smooth cream bowl (no vertical teeth folds)
    # Left half of scroll cylinder (x = 8..14, y = 16..20)
    for y in range(17, 20):
        put(img, 8, y, cream[0])
    for x in range(9, 15):
        put(img, x, 16, cream[0])
        put(img, x, 17, white[6])
        put(img, x, 18, cream[6])
        put(img, x, 19, cream[4])
        put(img, x, 20, cream[0])

    # Right half of scroll cylinder angled 1px higher (x = 17..21, y = 15..19)
    for x in range(17, 22):
        put(img, x, 15, cream[0])
        put(img, x, 16, white[6] if x < 21 else cream[6])
        put(img, x, 17, cream[6])
        put(img, x, 18, cream[4])
        put(img, x, 19, cream[0])
        put(img, x, 20, cream[1])  # soft cast shadow on cream bowl floor

    # Coiled spiral opening on the right end of the rolled scroll (x = 21..23)
    put(img, 22, 15, cream[0])
    put(img, 23, 16, cream[0])
    put(img, 23, 17, cream[0])
    put(img, 23, 18, cream[0])
    put(img, 22, 19, cream[0])
    put(img, 22, 16, cream[5])
    put(img, 21, 17, cream[3])
    put(img, 22, 17, wood[0])   # hollow spiral core of rolled parchment
    put(img, 22, 18, cream[3])

    # Subtle horizontal musical staff/note ink marks on the parchment cylinder
    put(img, 11, 18, cream[1])
    put(img, 12, 17, cream[2])
    put(img, 19, 17, cream[1])
    put(img, 20, 16, cream[2])

    # Re-tuck very bottom front wood rim pixel in front of scroll edges
    for x in (9, 10, 11, 12):
        put(img, x, 21, wood[5])

    # 6. Green ribbon tied around the middle of the scroll with bow and draping tails
    put(img, 14, 16, green[0])
    put(img, 14, 19, green[0])
    for y, col in ((16, green[5]), (17, green[4]), (18, green[3]), (19, green[1])):
        put(img, 15, y, col)
    for y, col in ((16, green[4]), (17, green[3]), (18, green[2]), (19, green[0])):
        put(img, 16, y, col)

    # Bow loops above the scroll
    put(img, 13, 14, green[0])
    put(img, 14, 14, green[0])
    put(img, 12, 15, green[0])
    put(img, 13, 15, green[5])
    put(img, 14, 15, green[4])
    put(img, 15, 15, green[2])
    put(img, 16, 15, green[3])
    put(img, 17, 14, green[0])
    put(img, 17, 15, green[4])
    put(img, 18, 15, green[0])
    put(img, 17, 16, green[0])

    # Short green ribbon tails draping over the front bowl lip
    put(img, 14, 20, green[3])
    put(img, 13, 21, green[4])
    put(img, 13, 22, green[0])
    put(img, 16, 20, green[2])
    put(img, 17, 21, green[3])
    put(img, 17, 22, green[0])

    return img


def draw_moonleaf_dog_bed():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    coolwhite = PAL["coolwhite"]
    white = PAL["white"]
    steel = PAL["steel"]
    moss = PAL["moss"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under the wide low oval dog bed
    for y in range(24, 30):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.8) ** 2 + ((y - 26.6) / 2.9) ** 2
            if d <= 1.0:
                put(img, x, y, pavement[0] if d < 0.65 else pavement[1])

    # 2. Pointed curled silver leaf tip rising gently behind the back-right rim
    leaf_mask = set()
    for x in range(19, 29):
        t = (x - 19) / 9.0
        yc = 13.0 - 5.8 * (t ** 1.08)
        ht = 2.9 * (1.0 - 0.88 * t)
        y_lo = int(round(yc - ht))
        y_hi = int(round(yc + ht))
        for y in range(y_lo, y_hi + 1):
            leaf_mask.add((x, y))
    leaf_mask.add((28, 7))
    leaf_mask.add((29, 7))

    # Small secondary overlapping leaf point on the back-left rim
    for px_pt in [(5, 11), (6, 10), (6, 11), (7, 10), (7, 11), (8, 11)]:
        leaf_mask.add(px_pt)

    for x, y in leaf_mask:
        is_edge = any(
            (x + dx, y + dy) not in leaf_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, coolwhite[0] if (x + y < 35) else steel[0])
        else:
            t = max(0.0, (x - 19) / 9.0)
            yc = 13.0 - 5.8 * (t ** 1.08)
            if x >= 19 and abs(y - yc) < 0.55:
                put(img, x, y, white[6])  # bright silver leaf midrib
            elif y < yc or x < 12:
                put(img, x, y, coolwhite[5])
            else:
                put(img, x, y, coolwhite[3])

    # 3. Low wide oval bed woven from pale silver leaves (3/4 top-down bolster + base)
    cx, cy = 15.5, 17.6
    rx_out, ry_out = 14.2, 7.1

    bed_mask = set()
    col_floor = {}
    for x in range(1, 31):
        nx = (x - cx) / rx_out
        if abs(nx) <= 1.0:
            span = ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top = int(round(cy - span))
            y_flr = int(round(cy + span + 3.4 * math.sqrt(max(0.22, 1.0 - 0.65 * nx * nx))))
            col_floor[x] = y_flr
            for y in range(y_top, y_flr + 1):
                bed_mask.add((x, y))

    for x, y in bed_mask:
        is_outer = any(
            (x + dx, y + dy) not in bed_mask and (x + dx, y + dy) not in leaf_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        nx = (x - cx) / rx_out
        ny = (y - 18.0) / 9.0
        if is_outer:
            put(img, x, y, coolwhite[0] if (nx + ny < 0.15) else steel[0])
            continue

        # Base 3D lighting from top-left across the oval rim and front wall
        s = nx + ny
        if s < -0.35:
            base = 4
        elif s < 0.25:
            base = 3
        elif s < 0.85:
            base = 2
        else:
            base = 1

        y_flr = col_floor[x]
        if y < y_flr - 2:
            # Upper woven bolster ring: overlapping curved moonleaf blades
            ang = math.atan2(y - 17.8, (x - cx) * 0.55)
            phase = ((ang + math.pi) / (2.0 * math.pi) * 14.0 + 0.10 * (y - 14)) % 1.0
            if phase < 0.19:
                idx = max(0, base - 2)
                col = coolwhite[idx]
            elif phase < 0.48:
                if base >= 4 and s < -0.20:
                    col = white[6]
                else:
                    col = coolwhite[min(5, base + 1)]
            else:
                col = coolwhite[base]
        elif y == y_flr - 2 and (x // 2) % 2 == 0:
            # Braided horizontal tuck seam between bolster roll and woven base
            col = coolwhite[max(0, base - 1)]
        else:
            # Lower woven silver-leaf base row along the front face
            phase2 = ((x - 0.7 * y) / 4.2) % 1.0
            if phase2 < 0.23:
                col = coolwhite[max(0, base - 2)]
            elif phase2 < 0.55:
                col = coolwhite[min(5, base + 1)]
            else:
                col = coolwhite[base]

        put(img, x, y, col)

    # 4. Wide soft moss-green oval cushion inside the raised silver rim
    # Front bolster dips lower in the center (x = 10..21), exposing cushion front down to y = 23
    cush_mask = set()
    for y in range(13, 25):
        for x in range(5, 27):
            dip = 0.0
            if y > 18 and abs(x - cx) < 5.8:
                dip = 1.25 * (0.5 + 0.5 * math.cos(math.pi * (x - cx) / 5.8))
            ry_eff = 4.7 + dip
            d_cush = ((x - cx) / 10.3) ** 2 + ((y - 17.8) / ry_eff) ** 2
            if d_cush <= 1.0:
                cush_mask.add((x, y))

    for x, y in cush_mask:
        is_seam = any(
            (x + dx, y + dy) not in cush_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_seam:
            # Dark moss outline tucked inside the raised woven rim
            put(img, x, y, moss[0] if (y <= 15 or x <= 7) else moss[1])
        else:
            dc = math.sqrt(((x - 14.3) / 9.2) ** 2 + ((y - 17.0) / 4.2) ** 2)
            if y >= 22:
                put(img, x, y, moss[2])
            elif dc < 0.36:
                put(img, x, y, moss[5])
            elif dc < 0.68:
                put(img, x, y, moss[4])
            elif dc < 0.92:
                put(img, x, y, moss[3])
            else:
                put(img, x, y, moss[2])

    # Quilted plush pillow button-tuft dimples on the green cushion
    for tx, ty in ((10, 18), (15, 19), (20, 18)):
        put(img, tx, ty, moss[1])
        put(img, tx - 1, ty, moss[2])
        put(img, tx + 1, ty, moss[2])
        put(img, tx, ty - 1, moss[3])
        put(img, tx - 1, ty - 1, moss[5])
        put(img, tx + 1, ty - 1, moss[4] if tx > 15 else moss[5])

    # Highlight the gently dipped front silver bolster lip below the cushion threshold
    for x in range(11, 21):
        for y in range(22, 26):
            if (x, y) not in cush_mask and (x, y - 1) in cush_mask:
                put(img, x, y, coolwhite[4] if x < 17 else coolwhite[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-chestnut-song-shell": draw_chestnut_song_shell(),
        "fa-elven-moonleaf-dog-bed": draw_moonleaf_dog_bed(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()