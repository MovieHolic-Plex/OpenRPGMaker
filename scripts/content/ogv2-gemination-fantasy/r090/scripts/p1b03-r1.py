import os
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


def hex_to_rgba(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


ALLOWED_RGB = set()
for _ramp_shades in PALETTE.values():
    for _hex_code in _ramp_shades:
        ALLOWED_RGB.add((int(_hex_code[1:3], 16), int(_hex_code[3:5], 16), int(_hex_code[5:7], 16)))


def px(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def hline(img, x1, x2, y, hex_color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, hex_color)


def check_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_scalloped_powder_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    crm = PALETTE["cream"]
    red = PALETTE["red"]
    brk = PALETTE["brick"]
    aka = PALETTE["aka"]
    ink = PALETTE["ink"]
    pav = PALETTE["pavement"]

    # Soft opaque contact shadow beneath ceramic bin base
    draw.rectangle([5, 28, 27, 29], fill=hex_to_rgba(pav[0]))
    draw.line([(7, 29), (25, 29)], fill=hex_to_rgba(ink[0]))
    draw.line([(8, 30), (24, 30)], fill=hex_to_rgba(pav[0]))
    draw.line([(11, 30), (21, 30)], fill=hex_to_rgba(ink[0]))
    px(img, 28, 27, pav[0])
    px(img, 28, 28, pav[0])

    # High 3-scalloped back wall (x=5..26) flaring forward into broad scoop (x=2..29)
    top_y = {
        2: 14, 3: 11, 4: 8,
        5: 5, 6: 4, 7: 3, 8: 3, 9: 3, 10: 4,
        11: 5,
        12: 4, 13: 3, 14: 2, 15: 2, 16: 2, 17: 2, 18: 3, 19: 4,
        20: 5,
        21: 4, 22: 3, 23: 3, 24: 3, 25: 4, 26: 5,
        27: 8, 28: 11, 29: 14,
    }
    bottom_y = {
        2: 21, 3: 24, 4: 26, 5: 27,
        6: 28, 7: 28, 8: 28, 9: 28, 10: 28, 11: 28, 12: 28, 13: 28,
        14: 28, 15: 28, 16: 28, 17: 28, 18: 28, 19: 28, 20: 28, 21: 28,
        22: 28, 23: 28, 24: 28, 25: 28,
        26: 27, 27: 26, 28: 24, 29: 21,
    }

    # Scalloped ceramic back wall & concave scoop interior
    for x in range(5, 27):
        ty = top_y[x]
        px(img, x, ty, crm[0])
        px(img, x, ty + 1, crm[6] if x <= 17 else crm[5])
        px(img, x, ty + 2, crm[5] if x <= 16 else crm[4])
        px(img, x, ty + 3, crm[3] if x <= 14 else crm[4])

        for y in range(ty + 4, 22):
            if x <= 8:
                col = crm[2]
            elif x <= 13:
                col = crm[3]
            elif x <= 19:
                col = crm[4]
            else:
                col = crm[5] if y <= 12 else crm[4]
            if x == 11 and y <= 11:
                col = crm[2]
            elif x == 20 and y <= 11:
                col = crm[3]
            px(img, x, y, col)

    # Flared sloping left scoop wall in 3/4 view
    for y in range(6, 22):
        if y < 8:
            ox = 5
        elif y < 11:
            ox = 4
        elif y < 14:
            ox = 3
        else:
            ox = 2
        px(img, ox, y, crm[0])
        px(img, ox + 1, y, crm[6] if y <= 17 else crm[5])
        px(img, ox + 2, y, crm[5] if y <= 16 else crm[4])
        if y <= 18:
            px(img, ox + 3, y, crm[2] if y >= 11 else crm[3])

    # Flared sloping right scoop wall in 3/4 view
    for y in range(6, 22):
        if y < 8:
            ox = 26
        elif y < 11:
            ox = 27
        elif y < 14:
            ox = 28
        else:
            ox = 29
        px(img, ox, y, crm[0])
        px(img, ox - 1, y, crm[3] if y >= 15 else crm[4])
        px(img, ox - 2, y, crm[4] if y <= 15 else crm[3])
        if y <= 18:
            px(img, ox - 3, y, crm[2])

    for x in (2, 3, 4, 27, 28, 29):
        px(img, x, top_y[x], crm[0])

    # Mound of coral powder heaped inside the broad scoop above the low front lip
    powder_top = {
        5: 17, 6: 15, 7: 14, 8: 13, 9: 12, 10: 11, 11: 11,
        12: 10, 13: 9, 14: 9, 15: 9, 16: 9, 17: 10, 18: 10,
        19: 11, 20: 11, 21: 12, 22: 13, 23: 14, 24: 15, 25: 16, 26: 17,
    }
    random.seed(42)
    for x, py_top in powder_top.items():
        if x >= 19 and py_top - 1 >= 7:
            px(img, x, py_top - 1, crm[2] if x <= 22 else crm[1])
        for y in range(py_top, 22):
            dy = y - py_top
            if dy == 0:
                col = red[2] if x <= 17 else red[1]
            else:
                jitter = (random.randint(0, 2) - 1) * 0.35
                lit_score = (17 - x) * 0.55 + (16 - y) * 0.85 + jitter
                if lit_score > 6.2:
                    col = red[5]
                elif lit_score > 3.2:
                    col = aka[6] if (x + y) % 3 == 0 else red[4]
                elif lit_score > 0.2:
                    col = red[4] if (x * 3 + y) % 2 == 0 else brk[5]
                elif lit_score > -3.0:
                    col = red[3] if (x + y) % 2 == 0 else brk[4]
                else:
                    col = red[2]
            px(img, x, y, col)

    # Crisp powder crest highlights and scooped slip-ridge shading
    for hx, hy in [(13, 10), (14, 10), (15, 10), (11, 12), (12, 11), (9, 13), (15, 12)]:
        px(img, hx, hy, aka[7])
    for hx, hy in [(10, 12), (12, 12), (13, 11), (14, 11), (16, 11), (8, 14), (11, 14), (19, 12)]:
        px(img, hx, hy, red[5])
    for sx, sy in [(16, 12), (15, 13), (14, 15), (13, 16), (18, 13), (20, 13), (21, 15)]:
        px(img, sx, sy, red[3])
    for sx, sy in [(22, 16), (23, 17), (24, 17), (21, 18)]:
        px(img, sx, sy, brk[3])

    # Low curved front ceramic lip & rounded front face / moulded foot
    lip_y = {}
    for x in range(2, 30):
        if x in (2, 29):
            lip_y[x] = 18
        elif x in (3, 4, 27, 28):
            lip_y[x] = 19
        elif x in (5, 6, 7, 8, 23, 24, 25, 26):
            lip_y[x] = 20
        else:
            lip_y[x] = 21

    for x in range(2, 30):
        ly = lip_y[x]
        by = bottom_y[x]
        if 5 <= x <= 26:
            px(img, x, ly - 1, red[2] if x <= 18 else red[1])

        for y in range(ly, by + 1):
            if (
                y == by
                or x in (2, 29)
                or (x in (3, 28) and y >= 22)
                or (x in (4, 27) and y >= 25)
                or (x in (5, 26) and y >= 27)
            ):
                col = crm[0]
            elif y == ly:
                if x <= 17:
                    col = crm[6]
                elif x <= 23:
                    col = crm[5]
                else:
                    col = crm[4]
            elif y == ly + 1:
                if x <= 15:
                    col = crm[5]
                elif x <= 22:
                    col = crm[4]
                else:
                    col = crm[3]
            elif y == ly + 2:
                if x <= 10:
                    col = crm[4]
                elif x <= 20:
                    col = crm[3]
                else:
                    col = crm[2]
            else:
                if y == 26 and 6 <= x <= 25:
                    col = crm[3] if x <= 14 else (crm[2] if x <= 21 else crm[1])
                elif y == 27 and 6 <= x <= 25:
                    col = crm[5] if x <= 11 else (crm[4] if x <= 18 else (crm[2] if x <= 23 else crm[1]))
                else:
                    if x <= 6:
                        col = crm[5]
                    elif x <= 8:
                        col = crm[6] if y <= 25 else crm[5]
                    elif x <= 15:
                        col = crm[4]
                    elif x <= 20:
                        col = crm[3]
                    elif x <= 24:
                        col = crm[2]
                    else:
                        col = crm[1]
            px(img, x, y, col)

    return img


def draw_teardrop_head(img, cx, tip_y, hws, ramp, spec_hex):
    glass = PALETTE["glass"]
    cwhite = PALETTE["coolwhite"]
    n_rows = len(hws)

    # Frosted ground-glass neck collar & tapered stopper peg seated inside dark oak socket
    px(img, cx - 2, 18, glass[0])
    px(img, cx - 1, 18, cwhite[5])
    px(img, cx, 18, cwhite[3])
    px(img, cx + 1, 18, glass[4])
    px(img, cx + 2, 18, glass[0])

    px(img, cx - 1, 19, cwhite[4])
    px(img, cx, 19, cwhite[2])
    px(img, cx + 1, 19, glass[3])
    px(img, cx - 1, 20, cwhite[3])
    px(img, cx, 20, glass[4])
    px(img, cx + 1, 20, glass[2])
    px(img, cx, 21, glass[2])

    # Broad point-up translucent glass teardrop head
    for idx in range(n_rows):
        hw = hws[idx]
        y = tip_y + idx
        t = idx / max(1, n_rows - 1)
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if idx == 0:
                col = ramp[0]
            elif idx == n_rows - 1:
                col = ramp[0] if abs(dx) == hw else ramp[1]
            elif abs(dx) == hw:
                col = ramp[0]
            else:
                if hw >= 3 and dx == hw - 1:
                    col = ramp[1]
                elif hw >= 3 and dx == -(hw - 1) and 0.35 <= t <= 0.72:
                    col = ramp[4]
                elif dx in (0, 1) and 0.62 <= t <= 0.84 and hw >= 3:
                    col = ramp[5] if (dx == 1 and 0.68 <= t <= 0.78) else ramp[4]
                elif dx <= 0 and t <= 0.68:
                    col = ramp[4] if (dx <= -1 and t >= 0.25) else ramp[3]
                elif dx <= 1 and t <= 0.80:
                    col = ramp[3] if dx <= 0 else ramp[2]
                else:
                    col = ramp[2] if dx <= 1 else ramp[1]
            px(img, x, y, col)

    # Top-left glossy specular highlight
    belly_y = tip_y + int(n_rows * 0.56)
    px(img, cx - 2, belly_y, spec_hex)
    px(img, cx - 2, belly_y + 1, spec_hex)
    px(img, cx - 1, belly_y - 1, spec_hex)
    px(img, cx - 1, belly_y, ramp[5])
    px(img, cx - 2, belly_y + 2, ramp[5])
    if n_rows >= 14:
        px(img, cx - 1, tip_y + 4, ramp[5])


def draw_teardrop_stopper_rack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    dw = PALETTE["darkwood"]
    org = PALETTE["orange"]
    tel = PALETTE["teal"]
    pnk = PALETTE["pink"]
    crm = PALETTE["cream"]
    cwh = PALETTE["coolwhite"]
    wht = PALETTE["white"]
    ink = PALETTE["ink"]
    pav = PALETTE["pavement"]

    # Soft opaque contact shadow under dark oak block
    draw.line([(2, 29), (30, 29)], fill=hex_to_rgba(pav[0]))
    draw.line([(3, 30), (29, 30)], fill=hex_to_rgba(pav[0]))
    draw.line([(5, 30), (27, 30)], fill=hex_to_rgba(ink[0]))
    px(img, 30, 28, pav[0])

    # Dark oak block in 3/4 top-down view (top plane y=18..23, front face y=24..29)
    hline(img, 2, 29, 18, dw[0])

    px(img, 1, 19, dw[0])
    px(img, 30, 19, dw[0])
    for x in range(2, 30):
        px(img, x, 19, dw[5] if x <= 17 else dw[4])

    for y in range(20, 23):
        px(img, 1, y, dw[0])
        px(img, 30, y, dw[0])
        for x in range(2, 30):
            if x <= 4:
                col = dw[5]
            elif x <= 23:
                col = dw[4]
            else:
                col = dw[3]
            px(img, x, y, col)

    for gx, gy in [(9, 20), (10, 20), (11, 20), (19, 21), (20, 21), (10, 22), (11, 22)]:
        px(img, gx, gy, dw[3])

    # Beveled front horizontal edge catching top-left light
    px(img, 1, 23, dw[0])
    px(img, 30, 23, dw[0])
    for x in range(2, 30):
        if x <= 19:
            col = dw[5]
        elif x <= 26:
            col = dw[4]
        else:
            col = dw[3]
        px(img, x, 23, col)

    # Oak front face with woodgrain & right-end shading
    for y in range(24, 28):
        px(img, 1, y, dw[0])
        px(img, 30, y, dw[0])
        for x in range(2, 30):
            if x <= 4:
                col = dw[4] if y <= 25 else dw[3]
            elif x <= 21:
                col = dw[3] if y <= 25 else dw[2]
            elif x <= 26:
                col = dw[2]
            else:
                col = dw[1]
            px(img, x, y, col)

    px(img, 2, 28, dw[0])
    px(img, 29, 28, dw[0])
    for x in range(3, 29):
        px(img, x, 28, dw[2] if x <= 15 else dw[1])
    hline(img, 3, 28, 29, dw[0])

    for gx, gy in [(4, 24), (5, 24), (6, 24), (7, 24), (13, 25), (14, 25), (15, 25), (9, 26), (10, 26)]:
        px(img, gx, gy, dw[4])
    for gx, gy in [
        (5, 26), (6, 26), (7, 26), (8, 26),
        (15, 26), (16, 26), (17, 26), (18, 26), (19, 26),
        (8, 27), (9, 27), (10, 27), (11, 27), (12, 27),
        (21, 25), (22, 25), (23, 25), (20, 27), (21, 27), (22, 27),
    ]:
        px(img, gx, gy, dw[1])

    # Three recessed bored sockets on oak top plane at cx = 5, 15, 25
    for cx in (5, 15, 25):
        hline(img, cx - 2, cx + 2, 20, dw[1])
        hline(img, cx - 1, cx + 1, 20, dw[0])
        hline(img, cx - 2, cx + 2, 21, dw[0])
        px(img, cx - 2, 21, dw[1])
        px(img, cx + 2, 21, dw[2])
        px(img, cx, 22, dw[5])
        px(img, cx + 1, 22, dw[5])
        px(img, cx - 1, 22, dw[3])

    # Three broad point-up teardrop glass stoppers at distinct heights with 1px silhouette separation
    amber_hws = [0, 1, 1, 2, 2, 3, 3, 4, 4, 4, 4, 3, 3, 2]
    draw_teardrop_head(img, 5, 4, amber_hws, org, crm[6])

    teal_hws = [0, 1, 1, 2, 2, 2, 3, 3, 4, 4, 4, 4, 4, 3, 3, 3, 2]
    draw_teardrop_head(img, 15, 1, teal_hws, tel, cwh[5])

    rose_hws = [0, 1, 2, 2, 3, 4, 4, 4, 4, 3, 2]
    draw_teardrop_head(img, 25, 7, rose_hws, pnk, wht[6])

    return img


def draw_root(img, spans, min_x, max_x, crown_x_end, top_lit_bias, crm, wht, mos):
    for x in range(min_x, max_x + 1):
        y0, y1 = spans[x]
        h = y1 - y0 + 1
        for y in range(y0, y1 + 1):
            if x == min_x or x == max_x or y == y0 or y == y1:
                px(img, x, y, crm[0])
                continue

            # Blunt cut crown cross-section at left end in 3/4 view
            if x <= crown_x_end:
                if x == crown_x_end:
                    col = crm[3] if y <= y0 + (h // 2) else crm[2]
                else:
                    if y == (y0 + y1) // 2 and x == min_x + 1:
                        col = mos[2]
                    elif y <= y0 + 2:
                        col = wht[6]
                    else:
                        col = crm[6] if x == min_x + 1 else crm[5]
                px(img, x, y, col)
                continue

            # Stout cylindrical ivory root body & crooked tapering tip
            rel = (y - y0) / max(1, h - 1)
            if h <= 3:
                col = crm[5] if (top_lit_bias and x < max_x - 2) else crm[4]
            else:
                if rel <= 0.28:
                    col = crm[6] if top_lit_bias else crm[5]
                elif rel <= 0.55:
                    col = crm[5] if top_lit_bias else crm[4]
                elif rel <= 0.78:
                    col = crm[3]
                else:
                    col = crm[2] if top_lit_bias else crm[1]

                if x in (7, 10, 16, 19, 22) and 0.30 <= rel <= 0.70:
                    col = crm[3] if col in (crm[5], crm[6]) else crm[2]
                elif x in (8, 17) and rel <= 0.35 and top_lit_bias:
                    col = crm[6]

            px(img, x, y, col)

        if x > min_x:
            py0, py1 = spans[x - 1]
            for uy in range(min(y0, py0), max(y0, py0) + 1):
                if y0 <= uy <= y1:
                    px(img, x, uy, crm[0])
                elif py0 <= uy <= py1:
                    px(img, x - 1, uy, crm[0])
            for ly in range(min(y1, py1), max(y1, py1) + 1):
                if y0 <= ly <= y1:
                    px(img, x, ly, crm[0])
                elif py0 <= ly <= py1:
                    px(img, x - 1, ly, crm[0])


def draw_horseradish_root_bundle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    crm = PALETTE["cream"]
    wht = PALETTE["white"]
    mos = PALETTE["moss"]
    fol = PALETTE["foliage"]
    ink = PALETTE["ink"]
    pav = PALETTE["pavement"]

    # Soft opaque contact shadow beneath bundle and lower crooked tip
    draw.line([(4, 15), (20, 15)], fill=hex_to_rgba(pav[0]))
    draw.line([(6, 15), (18, 15)], fill=hex_to_rgba(ink[0]))
    hline(img, 19, 20, 14, ink[0])
    hline(img, 21, 23, 15, pav[0])
    px(img, 22, 15, ink[0])
    hline(img, 24, 25, 13, pav[0])
    hline(img, 26, 27, 14, pav[0])

    # Back/upper stout ivory horseradish root
    spans_a = {
        3: (2, 4), 4: (1, 5), 5: (1, 5),
        6: (1, 5), 7: (1, 5), 8: (1, 5), 9: (1, 5), 10: (1, 5), 11: (1, 5),
        12: (2, 5), 13: (2, 5), 14: (2, 5),
        15: (1, 5), 16: (1, 5), 17: (1, 5),
        18: (1, 4), 19: (1, 4),
        20: (1, 3), 21: (1, 3),
        22: (2, 4), 23: (2, 4), 24: (2, 4),
        25: (1, 3), 26: (1, 3),
        27: (2, 3), 28: (2, 2),
    }
    draw_root(img, spans_a, 3, 28, 5, True, crm, wht, mos)

    # Front/lower stout ivory horseradish root
    spans_c = {
        3: (10, 13), 4: (9, 14), 5: (9, 14),
        6: (9, 14), 7: (9, 14), 8: (9, 14), 9: (9, 14), 10: (9, 14), 11: (9, 14),
        12: (9, 13), 13: (9, 13), 14: (9, 13),
        15: (9, 14), 16: (9, 14), 17: (9, 14), 18: (9, 14),
        19: (10, 13), 20: (10, 13),
        21: (11, 14), 22: (11, 14), 23: (11, 13),
        24: (10, 12), 25: (10, 12),
        26: (11, 13), 27: (12, 13), 28: (13, 13),
    }
    draw_root(img, spans_c, 3, 28, 5, False, crm, wht, mos)

    # Middle nested stout ivory horseradish root
    spans_b = {
        1: (5, 8), 2: (4, 9), 3: (4, 9), 4: (4, 9),
        5: (4, 9), 6: (4, 9), 7: (4, 9), 8: (4, 9), 9: (4, 9), 10: (4, 9), 11: (4, 9),
        12: (5, 9), 13: (5, 9), 14: (5, 9),
        15: (4, 9), 16: (4, 9), 17: (4, 9), 18: (4, 9),
        19: (5, 8), 20: (5, 8), 21: (5, 8),
        22: (6, 9), 23: (6, 8),
        24: (6, 8),
        25: (5, 7), 26: (5, 7),
        27: (6, 8), 28: (6, 8),
        29: (6, 7), 30: (7, 7),
    }
    draw_root(img, spans_b, 1, 30, 4, True, crm, wht, mos)

    for x in (6, 8, 9, 11, 16, 18):
        px(img, x, 4, crm[1])
        px(img, x, 9, crm[1])

    crm0_rgb = hex_to_rgba(crm[0])[:3]
    for y in range(2, 14):
        cur = img.getpixel((15, y))
        if cur[3] == 255 and cur[:3] != crm0_rgb:
            px(img, 15, y, crm[2] if y <= 8 else crm[1])

    # Snug dark green tie wrapping around all three roots with front knot
    for y in range(2, 14):
        tx0 = 11 if 5 <= y <= 9 else 12
        tx1 = 14 if 5 <= y <= 9 else 15
        if y in (2, 13):
            hline(img, 12, 14, y, fol[0])
        else:
            px(img, tx0, y, fol[0])
            px(img, tx1, y, fol[0])
            for tx in range(tx0 + 1, tx1):
                if y <= 4:
                    col = fol[4] if tx == tx0 + 1 else fol[3]
                elif y <= 8:
                    col = fol[3] if tx == tx0 + 1 else fol[2]
                elif y <= 11:
                    col = fol[2] if tx == tx0 + 1 else fol[1]
                else:
                    col = fol[1]
                px(img, tx, y, col)

    px(img, 12, 6, fol[4])
    px(img, 13, 6, fol[4])
    px(img, 14, 6, fol[2])
    px(img, 12, 7, fol[3])
    px(img, 13, 7, fol[0])
    px(img, 14, 7, fol[3])
    px(img, 15, 6, fol[0])
    px(img, 15, 7, fol[3])
    px(img, 16, 6, fol[0])
    px(img, 15, 8, fol[0])
    px(img, 15, 9, fol[2])
    px(img, 16, 9, fol[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-scalloped-powder-bin", (32, 32), draw_scalloped_powder_bin()),
        ("fa-teardrop-stopper-rack", (32, 32), draw_teardrop_stopper_rack()),
        ("fa-horseradish-root-bundle", (32, 16), draw_horseradish_root_bundle()),
    ]

    for sprite_id, expected_size, img in sprites:
        check_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()