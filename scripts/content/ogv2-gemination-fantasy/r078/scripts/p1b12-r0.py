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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect_fill(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def draw_grid_mask(img, x0, y0, rows, ramp):
    for dy, row in enumerate(rows):
        tokens = row.split()
        for dx, tok in enumerate(tokens):
            if tok != ".":
                put(img, x0 + dx, y0 + dy, ramp[int(tok)])


def validate_sprite(img, expected_size, sprite_id):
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
                raise ValueError(
                    f"{sprite_id}: illegal RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def draw_dockside_sack_slide():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    dw = PAL["darkwood"]
    wd = PAL["wood"]
    ku = PAL["kuro"]
    bl = PAL["blue"]
    cr = PAL["cream"]
    st = PAL["steel"]
    cd = PAL["cedar"]
    sh0 = PAL["ink"][0]
    sh1 = PAL["pavement"][0]

    def yb(x):
        xc = max(5, min(41, x))
        return 3 + ((xc - 5) * 10) // 36

    def yf(x):
        xc = max(8, min(44, x))
        return 15 + ((xc - 8) * 10) // 36

    # 1. Soft opaque contact shadow under both rear legs, raised span, and grounded right end
    hline(img, 3, 8, 23, sh1)
    hline(img, 4, 8, 24, sh0)
    hline(img, 7, 14, 28, sh0)
    hline(img, 8, 13, 29, sh1)
    put(img, 7, 29, sh1)
    put(img, 14, 29, sh1)

    for x in range(14, 46):
        sy_top = 27 - ((x - 14) * 3) // 31
        sy_bot = 29 if x < 44 else 28
        for y in range(sy_top, sy_bot + 1):
            if y == sy_top or y == sy_bot or x == 45:
                put(img, x, y, sh1)
            else:
                put(img, x, y, sh0)
    for x in range(38, 46):
        for y in range(18 + (x - 38), 28):
            if x >= 44 and y <= 26:
                put(img, x, y, sh1)

    # 2. Back-left stout tarred-oak rear leg (x=4..8, y=8..23)
    for y in range(8, 24):
        put(img, 4, y, dw[0])
        put(img, 8, y, dw[0])
        if y == 23:
            hline(img, 4, 8, y, dw[0])
        else:
            put(img, 5, y, dw[4] if y < 18 else dw[3])
            put(img, 6, y, dw[3] if y < 20 else ku[1])
            put(img, 7, y, dw[2] if y < 19 else dw[1])
    put(img, 6, 15, ku[1])
    put(img, 5, 21, ku[1])

    # Cross-brace timber connecting back leg to front leg
    for dx in range(0, 5):
        bx = 6 + dx
        by = 17 + (dx * 3) // 4
        put(img, bx, by - 1, dw[0])
        put(img, bx, by, dw[3])
        put(img, bx, by + 1, dw[1])
        put(img, bx, by + 2, dw[0])

    # 3. Tarred-oak chute bed & rear/landing end beams
    # Rear left header beam connecting back corner (x=5) to front corner (x=8)
    for x in range(5, 9):
        yt = yb(x) + 1
        yb_end = 9 + (x - 5) * 3
        for y in range(yt, yb_end + 1):
            if x == 5 or y == yb_end:
                put(img, x, y, dw[0])
            elif y <= yt + 2:
                put(img, x, y, dw[4])
            else:
                put(img, x, y, dw[2])

    # Main sloped tarred-oak chute trough bed (top plane clearly visible)
    for x in range(6, 45):
        y_top = yb(x) + 4 if x <= 41 else 14 + (x - 41)
        y_bot = yf(x) + 1 if x >= 8 else 11 + (x - 6) * 2
        for y in range(y_top, y_bot + 1):
            rel = y - yb(min(x, 41))
            if rel <= 4:
                col = dw[1]
            elif rel in (5, 6):
                col = wd[3] if (14 <= x <= 36 and rel == 6) else dw[3]
                if (x + rel) % 7 == 0:
                    col = ku[1]
            elif rel == 7:
                col = dw[0]
            elif rel in (8, 9):
                col = dw[5] if (12 <= x <= 35 and rel == 8) else dw[4]
                if x > 35:
                    col = dw[3]
                if (x * 3 + rel) % 11 == 0:
                    col = ku[2]
            elif rel == 10:
                col = dw[0]
            else:
                col = dw[3] if x < 34 else dw[2]
                if (x + y) % 9 == 0:
                    col = ku[1]
            put(img, x, y, col)

    # Iron-bound grounded landing lip at right end (x=41..45)
    for dx in range(0, 4):
        lx = 42 + dx
        ly_top = 15 + dx * 2
        ly_bot = min(26, ly_top + 6)
        for y in range(ly_top, ly_bot + 1):
            if lx == 45 or y == ly_top or y == ly_bot:
                put(img, lx, y, st[0])
            elif lx == 44:
                put(img, lx, y, st[2] if y > ly_top + 2 else st[4])
            else:
                put(img, lx, y, st[4] if y <= ly_top + 2 else st[3])

    # 4. Back blue side rail (x=5..41)
    for x in range(5, 42):
        yt = yb(x)
        if x == 5 or x == 41:
            vline(img, x, yt, yt + 4, bl[0])
        else:
            put(img, x, yt, bl[0])
            put(img, x, yt + 1, bl[5] if x < 24 else bl[4])
            put(img, x, yt + 2, bl[4] if x < 30 else bl[3])
            put(img, x, yt + 3, bl[2])
            put(img, x, yt + 4, bl[1])
            if x == 6:
                vline(img, x, yt + 1, yt + 3, bl[3])
            elif x == 40:
                vline(img, x, yt + 2, yt + 4, bl[1])

    # 5. Cast shadow of the sack down-slope onto the tarred chute bed
    for x in range(29, 35):
        y_top = yb(x) + 5
        y_bot = yf(x)
        for y in range(y_top, y_bot + 1):
            if x - 29 + (y - y_top) // 3 <= 5:
                put(img, x, y, dw[0] if x <= 31 else dw[1])

    # 6. Bulging cream sack caught halfway between the blue rails (x=15..31, y=6..19)
    sack_mask = set()
    for x in range(18, 32):
        dx = (x - 24.4) / 6.8
        val = 1.0 - dx * dx
        if val <= 0:
            continue
        cy = 12.3 + (x - 24.4) * 0.28
        hh = 5.9 * math.sqrt(val)
        if x >= 24:
            hh += 0.55 * (1.0 - abs(x - 27.0) / 5.0)
        y0 = int(math.floor(cy - hh + 0.5))
        y1 = int(math.ceil(cy + hh - 0.5))
        for y in range(y0, y1 + 1):
            sack_mask.add((x, y))

    # Gathered burlap sack ears on upper-left (x=15..18, y=6..11)
    ear_pixels = [
        (15, 6), (16, 6), (15, 7), (16, 7), (17, 7),
        (16, 8), (17, 8), (18, 8),
        (16, 9), (17, 9), (18, 9),
        (15, 10), (16, 10), (17, 10), (18, 10),
        (15, 11), (16, 11), (17, 11),
    ]
    for p in ear_pixels:
        sack_mask.add(p)

    for (x, y) in sorted(sack_mask):
        is_edge = any(
            (x + nx, y + ny) not in sack_mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, cr[0])
        else:
            # Top-left directional lighting across the plump bulging sack
            light = (25.5 - x) * 0.35 + (13.0 - y) * 0.65
            if light >= 3.2:
                col = cr[6]
            elif light >= 1.8:
                col = cr[5]
            elif light >= 0.4:
                col = cr[4]
            elif light >= -1.2:
                col = cr[3]
            elif light >= -2.5:
                col = cr[2]
            else:
                col = cr[1]
            put(img, x, y, col)

    # Cinch rope tie at sack neck + radiating burlap pinch folds & side stitch seam
    put(img, 17, 7, wd[0])
    put(img, 17, 8, cd[4])
    put(img, 18, 8, cd[5])
    put(img, 17, 9, cd[3])
    put(img, 18, 9, cd[2])
    put(img, 17, 10, wd[1])
    put(img, 18, 10, wd[0])

    # Crease folds radiating from tied neck & pinched side rails
    for px, py, cidx in [
        (19, 9, 3), (20, 9, 3), (21, 10, 4),
        (19, 11, 2), (20, 11, 2), (21, 12, 3),
        (23, 15, 2), (24, 16, 2), (25, 16, 1),
        (27, 15, 2), (28, 16, 1),
    ]:
        if (px, py) in sack_mask:
            put(img, px, py, cr[cidx])

    # Subtle burlap stitch dots along curved side seam
    for px, py in [(21, 13), (23, 14), (25, 14), (27, 14), (29, 14)]:
        if (px, py) in sack_mask:
            put(img, px, py, cr[2])

    # 7. Front-left stout tarred-oak rear leg (x=8..13, y=19..28)
    for y in range(19, 29):
        put(img, 8, y, dw[0])
        put(img, 13, y, dw[0])
        if y == 28:
            hline(img, 8, 13, y, dw[0])
        else:
            put(img, 9, y, dw[5] if y < 23 else (dw[4] if y < 26 else ku[1]))
            put(img, 10, y, dw[4] if y < 25 else (dw[3] if y < 27 else dw[1]))
            put(img, 11, y, dw[2] if y < 27 else dw[1])
            put(img, 12, y, dw[1])
    put(img, 11, 23, st[3])

    # 8. Front blue side rail (x=8..44) & tarred-oak side stringer underneath
    for x in range(8, 45):
        yt = yf(x)
        taper = 1 if x >= 42 else 0
        rail_h = 5 - taper
        if x == 8 or x == 44:
            vline(img, x, yt, yt + rail_h, bl[0])
        else:
            # Inner top outline (pinching snugly against the bulging cream sack)
            put(img, x, yt, bl[0])
            # Top plane of front blue rail
            in_sack_shadow = 28 <= x <= 32
            top_c1 = bl[3] if in_sack_shadow else (bl[5] if x < 28 else bl[4])
            top_c2 = bl[2] if in_sack_shadow else (bl[4] if x < 34 else bl[3])
            put(img, x, yt + 1, top_c1)
            put(img, x, yt + 2, top_c2)
            # Outer front vertical face of blue rail
            put(img, x, yt + 3, bl[3] if x < 34 else bl[2])
            if rail_h >= 5:
                put(img, x, yt + 4, bl[1])
            put(img, x, yt + rail_h, bl[0])

            if x == 9:
                vline(img, x, yt + 1, yt + rail_h - 1, bl[3])
            elif x in (12, 19, 26, 33, 40) and rail_h >= 5:
                put(img, x, yt + 3, st[4])

        # Tarred-oak side stringer under front rail
        if x <= 42:
            sy = yt + rail_h + 1
            if sy <= 27:
                put(img, x, sy, dw[3] if x < 28 else dw[2])
            if sy + 1 <= 28:
                put(img, x, sy + 1, dw[0])

    return img


def draw_rain_hood(img, cx, top_y, rx, h, open_side, yl):
    mask = set()
    for y in range(top_y, top_y + h):
        t = (y - top_y) / float(max(1, h - 1))
        # Peaked oilskin hood crown widening smoothly into shoulder folds
        if t < 0.45:
            u = t / 0.45
            cur_rx = rx * math.pow(u, 0.58)
        else:
            cur_rx = rx * (1.0 - 0.08 * ((t - 0.45) / 0.55))
        x0 = int(math.floor(cx - cur_rx + 0.35))
        x1 = int(math.ceil(cx + cur_rx - 0.35))
        for x in range(x0, x1 + 1):
            mask.add((x, y))
    # Slight rain-hood peak pixel at top center
    mask.add((int(round(cx)), top_y))

    for (x, y) in sorted(mask):
        is_edge = any(
            (x + nx, y + ny) not in mask
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge and y < top_y + h - 1:
            put(img, x, y, yl[0])
        elif (x - 1, y) not in mask or (x + 1, y) not in mask:
            put(img, x, y, yl[0])
        else:
            rel_x = (x - cx) / max(1.0, rx)
            rel_y = (y - top_y) / max(1.0, h)
            light = -rel_x * 1.1 - rel_y * 1.2
            if light >= 0.35:
                col = yl[5]
            elif light >= -0.15:
                col = yl[4]
            elif light >= -0.65:
                col = yl[3]
            elif light >= -1.15:
                col = yl[2]
            else:
                col = yl[1]
            put(img, x, y, col)

    # Distinct cowl opening (shadowed interior face hollow + bright folded oilskin brim)
    icx = int(round(cx + open_side * 0.8))
    iy0 = top_y + 3
    for y in range(iy0, iy0 + 5):
        for x in range(icx - 2, icx + 2):
            if (x, y) not in mask:
                continue
            if y == iy0:
                put(img, x, y, yl[5] if x <= icx else yl[4])
            elif (open_side >= 0 and x == icx - 2) or (open_side < 0 and x == icx + 1):
                put(img, x, y, yl[4] if y <= iy0 + 2 else yl[3])
            else:
                put(img, x, y, yl[0] if y <= iy0 + 2 else yl[1])


def draw_ferry_cape_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    ch = PAL["cha"]
    yl = PAL["yellow"]
    st = PAL["steel"]
    sh0 = PAL["ink"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under the hamper
    hline(img, 5, 26, 29, sh0)
    put(img, 4, 29, sh1)
    put(img, 27, 29, sh1)
    hline(img, 6, 25, 30, sh1)

    # 2. Deep square wicker hamper back rim, foreshortened side rims, and dark interior
    hline(img, 5, 26, 8, ch[0])
    for x in range(6, 26):
        put(img, x, 9, ch[6] if (x % 3 != 0 and x < 18) else (ch[5] if x < 21 else ch[4]))
    rect_fill(img, 6, 10, 25, 15, ch[0])
    rect_fill(img, 7, 11, 24, 15, ch[1])

    # Foreshortened square top-plane side rims (y=9..15 stepping out 1px to front corners x=4, x=27)
    for y in range(9, 16):
        lx = 5 if y < 12 else 4
        rx = 26 if y < 12 else 27
        put(img, lx, y, ch[0])
        put(img, lx + 1, y, ch[7] if (y % 2 == 0) else ch[6])
        put(img, lx + 2, y, ch[3])

        put(img, rx - 2, y, ch[1])
        put(img, rx - 1, y, ch[4] if (y % 2 == 0) else ch[3])
        put(img, rx, y, ch[0])

    # 3. Three mustard-yellow rain hoods poking above the square hamper
    # Center-back hood first, then left and right overlapping cleanly in front
    draw_rain_hood(img, cx=15.5, top_y=2, rx=4.4, h=13, open_side=0, yl=yl)
    draw_rain_hood(img, cx=9.2, top_y=4, rx=4.1, h=11, open_side=1, yl=yl)
    draw_rain_hood(img, cx=22.0, top_y=4, rx=4.1, h=11, open_side=-1, yl=yl)

    # 4. Deep square wicker hamper front braided rim (y=14..16) & woven front wall (y=17..28)
    hline(img, 5, 26, 14, ch[0])
    put(img, 4, 15, ch[0])
    put(img, 27, 15, ch[0])
    for x in range(5, 27):
        braid = (x % 3)
        if x < 16:
            c_top = ch[7] if braid == 0 else (ch[6] if braid == 1 else ch[5])
            c_bot = ch[5] if braid != 2 else ch[3]
        else:
            c_top = ch[6] if braid == 0 else (ch[5] if braid == 1 else ch[4])
            c_bot = ch[4] if braid != 2 else ch[2]
        put(img, x, 15, c_top)
        put(img, x, 16, c_bot)
    put(img, 4, 16, ch[0])
    put(img, 27, 16, ch[0])

    # Deep woven wicker front wall (y=17..28, x=4..27)
    for y in range(17, 29):
        put(img, 4, y, ch[0])
        put(img, 27, y, ch[0])
        if y == 28:
            hline(img, 4, 27, 28, ch[0])
            continue
        if y == 27:
            # Sturdy braided bottom base trim
            for x in range(5, 27):
                if x < 16:
                    put(img, x, y, ch[5] if x % 2 == 0 else ch[3])
                else:
                    put(img, x, y, ch[3] if x % 2 == 0 else ch[2])
            continue

        # Left and right braided corner posts
        put(img, 5, y, ch[6] if y % 2 == 0 else ch[5])
        put(img, 26, y, ch[3] if y % 2 == 0 else ch[2])

        # Interlaced 3x2 basketweave pattern across x=6..25
        r = (y - 17) // 2
        sub_y = (y - 17) % 2
        for x in range(6, 26):
            c = (x - 6) // 3
            sub_x = (x - 6) % 3
            # Top-left to bottom-right lighting level (0 = bright, 1 = mid, 2 = shaded)
            shade = 0 if (x + y < 34) else (1 if (x + y < 43) else 2)
            if y == 17:
                # Subtle rim under-shadow
                shade = min(2, shade + 1)

            if (r + c) % 2 == 0:
                # Horizontal reed bundle
                if sub_x == 2:
                    idx = 3 - shade
                elif sub_y == 0:
                    idx = 6 - shade
                else:
                    idx = 5 - shade
            else:
                # Vertical reed bundle
                if sub_x == 2 or sub_y == 1 and sub_x == 1:
                    idx = 3 - shade
                elif sub_x == 0:
                    idx = 6 - shade
                else:
                    idx = 5 - shade
            put(img, x, y, ch[max(1, min(7, idx))])

    # 5. Broad mustard-yellow cape flap folded over the front rim (x=8..21, y=13..23)
    # Cast shadow of the hanging flap onto the wicker weave
    for y in range(16, 24):
        put(img, 22, y, ch[1] if y < 21 else ch[0])
    for x in range(10, 22):
        put(img, x, 24, ch[1])
    hline(img, 11, 19, 24, ch[0])

    # Broad cape flap silhouette & oilskin pleat shading
    hline(img, 9, 20, 13, yl[0])
    for y in range(14, 24):
        if y <= 19:
            x0, x1 = 8, 21
        elif y <= 21:
            x0, x1 = 9, 20
        elif y == 22:
            x0, x1 = 10, 19
        else:
            x0, x1 = 11, 18

        if y == 23:
            hline(img, x0, x1, y, yl[0])
            continue

        put(img, x0, y, yl[0])
        put(img, x1, y, yl[0])
        for x in range(x0 + 1, x1):
            if y == 14:
                # Rounded top fold catching bright top-left light right over the rim
                col = yl[5] if x <= 15 else yl[4]
            elif y == 15:
                col = yl[4] if x <= 17 else yl[3]
            elif y == 22:
                # Stitched bottom oilskin hem
                col = yl[2] if x >= 16 else yl[3]
            else:
                # Broad hanging oilskin drape with a soft vertical pleat
                if x <= 11:
                    col = yl[4]
                elif x <= 14:
                    col = yl[3]
                elif x == 15:
                    col = yl[2]
                elif x <= 17:
                    col = yl[3]
                elif x == 18:
                    col = yl[2]
                else:
                    col = yl[1]
            put(img, x, y, col)

    # Metal snap clasp near corner of the folded rain cape flap
    put(img, 12, 20, st[5])
    put(img, 12, 21, yl[1])

    return img


def draw_cargo_hook_nest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    rd = PAL["red"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    st = PAL["steel"]
    sh0 = PAL["ink"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under the low red timber box
    hline(img, 4, 27, 27, sh0)
    put(img, 3, 27, sh1)
    put(img, 28, 27, sh1)
    hline(img, 6, 25, 28, sh1)

    # 2. Low red timber box: back wall, foreshortened side walls, and shadowed interior floor
    hline(img, 4, 27, 10, rd[0])
    for x in range(5, 27):
        put(img, x, 11, rd[4] if x < 18 else rd[3])
        put(img, x, 12, rd[1])
        put(img, x, 13, rd[0] if x > 22 else rd[1])

    # Interior dark dunnage plank floor (x=5..26, y=14..19)
    for y in range(14, 20):
        for x in range(5, 27):
            if y == 16:
                put(img, x, y, dw[0])
            elif y == 14:
                put(img, x, y, dw[1])
            else:
                put(img, x, y, dw[2] if x < 18 else dw[1])

    # Foreshortened left & right red timber side rims (y=11..19)
    for y in range(11, 20):
        lx = 4 if y < 14 else 3
        rx = 27 if y < 14 else 28
        put(img, lx, y, rd[0])
        put(img, lx + 1, y, rd[5] if y < 16 else rd[4])
        put(img, lx + 2, y, rd[2] if y > 13 else rd[3])

        put(img, rx - 2, y, rd[1])
        put(img, rx - 1, y, rd[3] if y < 15 else rd[2])
        put(img, rx, y, rd[0])

    # 3. Hook A (rear lane): sideways shank & T-handle inside box, blunt C-shaped curve rising above LEFT end
    # Sideways shank lying inside back half of box (x=8..18, y=13..16)
    hline(img, 9, 18, 13, st[0])
    hline(img, 8, 18, 14, st[5])
    hline(img, 8, 18, 15, st[3])
    hline(img, 8, 18, 16, st[0])

    # Stout oak T-handle grip of Hook A inside box (x=18..21, y=12..17)
    for y in range(12, 18):
        for x in range(18, 22):
            if x in (18, 21) or y in (12, 17):
                put(img, x, y, wd[0])
            else:
                put(img, x, y, wd[5] if (x == 19 and y <= 14) else (wd[4] if y <= 15 else wd[2]))
    put(img, 18, 14, st[4])
    put(img, 18, 15, st[2])

    # Blunt C-shaped curve rising high above the left end of the box (x=2..13, y=3..16)
    left_hook_rows = [
        ". . . 0 0 0 0 0 0 . . .",
        ". . 0 5 6 6 5 5 4 0 0 .",
        ". 0 5 6 4 4 3 4 5 4 3 0",
        "0 5 6 4 2 0 0 0 4 3 2 0",
        "0 5 4 3 0 . . 0 2 1 0 .",
        "0 6 4 2 0 . . . 0 0 . .",
        "0 5 4 2 0 . . . . . . .",
        "0 5 4 2 0 . . . . . . .",
        "0 5 4 3 0 . . . . . . .",
        ". 0 5 4 3 0 . . . . . .",
        ". 0 4 4 4 3 0 0 . . . .",
        ". . 0 4 4 5 5 5 . . . .",
        ". . . 0 3 3 3 3 . . . .",
        ". . . . 0 0 0 0 . . . .",
    ]
    draw_grid_mask(img, 2, 3, left_hook_rows, st)

    # 4. Hook B (front lane): sideways shank & T-handle inside box, blunt C-shaped curve rising above RIGHT end
    # Sideways shank lying inside front half of box (x=12..24, y=15..18)
    hline(img, 12, 23, 15, st[0])
    hline(img, 12, 24, 16, st[5])
    hline(img, 12, 24, 17, st[3])
    hline(img, 12, 23, 18, st[1])
    hline(img, 12, 23, 19, st[0])

    # Stout oak T-handle grip of Hook B inside left-center of box (x=9..12, y=14..19)
    for y in range(14, 20):
        for x in range(9, 13):
            if x in (9, 12) or y in (14, 19):
                put(img, x, y, wd[0])
            else:
                put(img, x, y, wd[5] if (x == 10 and y <= 16) else (wd[4] if y <= 17 else wd[2]))
    put(img, 12, 16, st[4])
    put(img, 12, 17, st[2])

    # Blunt C-shaped curve rising high above the right end of the box (x=18..29, y=4..18)
    right_hook_rows = [
        ". . . 0 0 0 0 0 0 . . .",
        ". 0 0 5 6 5 5 4 3 0 . .",
        "0 5 5 4 3 3 4 4 3 2 0 .",
        "0 4 3 2 0 0 0 4 4 3 2 0",
        ". 0 2 1 0 . . 0 5 3 2 0",
        ". . 0 0 . . . 0 5 4 2 0",
        ". . . . . . . 0 5 3 2 0",
        ". . . . . . . 0 4 3 1 0",
        ". . . . . . . 0 4 3 1 0",
        ". . . . . . 0 4 4 3 2 0",
        ". . . . . 0 4 4 3 2 0 .",
        ". . . . 0 5 4 4 3 0 . .",
        ". . . . 5 5 4 3 2 0 . .",
        ". . . . 3 3 2 1 0 . . .",
        ". . . . 0 0 0 0 . . . .",
    ]
    draw_grid_mask(img, 18, 4, right_hook_rows, st)

    # 5. Front wall of the low red timber box (x=3..28, y=19..26) overlapping bottom of the nested hooks
    # Front corner side-rim caps so both hooks visibly sit inside the box corners
    put(img, 3, 18, rd[0])
    put(img, 4, 18, rd[4])
    put(img, 27, 18, rd[2])
    put(img, 28, 18, rd[0])

    hline(img, 4, 27, 19, rd[0])
    put(img, 3, 19, rd[0])
    put(img, 28, 19, rd[0])

    # Lit top plane of the thick front red timber plank (y=20)
    put(img, 3, 20, rd[0])
    put(img, 28, 20, rd[0])
    for x in range(4, 28):
        put(img, x, 20, rd[5] if x < 14 else (rd[4] if x < 23 else rd[3]))

    # Low front timber planks (y=21..25) + dark iron corner brackets + bottom outline (y=26)
    for y in range(21, 26):
        put(img, 3, y, rd[0])
        put(img, 28, y, rd[0])
        for x in range(4, 28):
            if y == 23:
                # Horizontal timber plank seam
                col = rd[0] if x >= 20 else rd[1]
            elif y in (21, 24):
                col = rd[4] if (x < 9 and y == 21) else (rd[3] if x < 19 else rd[2])
                if (x + y * 3) % 7 == 0 and x < 22:
                    col = rd[4] if x < 14 else rd[3]
            else:
                col = rd[3] if x < 12 else (rd[2] if x < 22 else rd[1])
            put(img, x, y, col)

        # Iron corner reinforcing straps at left (x=4..5) and right (x=26..27)
        if y in (21, 22, 24, 25):
            put(img, 4, y, st[3] if y in (21, 24) else st[2])
            put(img, 5, y, st[1])
            put(img, 26, y, st[2] if y in (21, 24) else st[1])
            put(img, 27, y, st[0])

    hline(img, 3, 28, 26, rd[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dockside-sack-slide", (48, 32), draw_dockside_sack_slide),
        ("fa-ferry-cape-hamper", (32, 32), draw_ferry_cape_hamper),
        ("fa-cargo-hook-nest", (32, 32), draw_cargo_hook_nest),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()