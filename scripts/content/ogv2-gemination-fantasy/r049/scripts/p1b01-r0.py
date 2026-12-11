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


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for cols in P.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def bresenham(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(f"{name}: invalid RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite is completely transparent")


def draw_sunburst_rug_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under chair and wedge feet
    hline(img, 5, 26, 28, P["pavement"][0])
    hline(img, 7, 24, 28, P["asphalt"][0])
    hline(img, 5, 26, 29, P["pavement"][0])
    hline(img, 8, 23, 29, P["asphalt"][0])
    hline(img, 6, 10, 30, P["pavement"][0])
    hline(img, 21, 25, 30, P["pavement"][0])

    # 2. Low darkwood frame & two dark wedge feet
    hline(img, 10, 21, 25, P["darkwood"][1])
    hline(img, 10, 21, 26, P["darkwood"][0])

    # Left wedge foot (tapered block)
    for y, (x1, x2) in [(25, (6, 10)), (26, (6, 10)), (27, (6, 10)), (28, (6, 9)), (29, (7, 9))]:
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 29:
                px(img, x, y, P["darkwood"][0])
            elif x == x1 + 1:
                px(img, x, y, P["darkwood"][4] if y <= 27 else P["darkwood"][3])
            elif x == x1 + 2:
                px(img, x, y, P["darkwood"][2])
            else:
                px(img, x, y, P["darkwood"][1])

    # Right wedge foot (tapered block)
    for y, (x1, x2) in [(25, (21, 25)), (26, (21, 25)), (27, (21, 25)), (28, (22, 25)), (29, (22, 24))]:
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 29:
                px(img, x, y, P["darkwood"][0])
            elif x == x1 + 1:
                px(img, x, y, P["darkwood"][3] if y <= 27 else P["darkwood"][2])
            else:
                px(img, x, y, P["darkwood"][1])

    # 3. Broad semicircular pleated fan back (saffron kilim)
    cx, cy = 15.5, 15.5
    rx, ry = 13.8, 13.7
    pleats = 9.0

    def fan_metrics(x, y):
        if y < 2 or y > 15 or x < 2 or x > 29:
            return False, 0.0, 0.0, 0.0, 0.0
        dx = (x - cx) / rx
        dy = (cy - y) / ry
        r = math.hypot(dx, dy)
        theta = math.atan2(cy - y, cx - x)  # 0 (left) .. pi (right)
        p = (theta / math.pi) * pleats
        frac = p - math.floor(p)
        r_lim = 0.90 + 0.10 * (1.0 - abs(2.0 * frac - 1.0))
        return (r <= r_lim), r, r_lim, theta, frac

    for y in range(2, 16):
        for x in range(2, 30):
            inside, r, r_lim, theta, frac = fan_metrics(x, y)
            if not inside:
                continue

            is_edge = False
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ny = y + oy
                if ny <= 15:
                    n_in, _, _, _, _ = fan_metrics(x + ox, ny)
                    if not n_in:
                        is_edge = True
                        break

            if is_edge:
                px(img, x, y, P["orange"][0])
                continue

            lit_facet = frac < 0.5
            # 3/4 top edge thickness along the scalloped upper perimeter
            if r > r_lim - 0.13 and y <= 13:
                if lit_facet:
                    col = P["yellow"][5] if theta < 0.62 * math.pi else P["yellow"][4]
                else:
                    col = P["orange"][5] if theta < 0.55 * math.pi else P["orange"][4]
                px(img, x, y, col)
                continue

            # Pleat shading index (top-left light across radial accordion folds)
            if lit_facet:
                s = 4 if theta < 0.58 * math.pi else 3
            else:
                s = 2 if theta < 0.65 * math.pi else 1

            # Sharp valley crease lines between pleats
            if (frac < 0.09 or frac > 0.91) and r > 0.28:
                s = max(1, s - 1)

            # Woven sunburst kilim rings wrapping across the pleats
            if r < 0.16:
                col = P["yellow"][5] if lit_facet else P["orange"][4]
            elif r < 0.30:
                col = P["red"][min(5, s + 1)]
            elif r < 0.38:
                col = P["cream"][min(6, s + 2)]
            elif r < 0.56:
                col = P["yellow"][s] if lit_facet else P["orange"][s]
            elif r < 0.69:
                if 0.60 <= r <= 0.65 and (0.35 <= frac <= 0.65):
                    col = P["navy"][min(4, s)]
                else:
                    col = P["red"][min(5, s + 1)]
            else:
                col = P["yellow"][min(5, s + 1)] if lit_facet else P["orange"][min(5, s + 1)]
            px(img, x, y, col)

    # 4. Exposed low wooden side rails flanking the seat
    for y in range(15, 25):
        px(img, 4, y, P["darkwood"][0])
        px(img, 27, y, P["darkwood"][0])
        if y == 15 or y == 24:
            px(img, 5, y, P["darkwood"][0])
            px(img, 26, y, P["darkwood"][0])
        elif y <= 20:
            px(img, 5, y, P["darkwood"][4] if y <= 18 else P["darkwood"][3])
            px(img, 26, y, P["darkwood"][3] if y <= 17 else P["darkwood"][2])
        else:
            px(img, 5, y, P["darkwood"][2])
            px(img, 26, y, P["darkwood"][1])

    # 5. Square seat top plane (y=15..20, x=6..25) in 3/4 view
    for x in range(6, 26):
        if x == 6 or x == 25:
            vline(img, x, 15, 24, P["orange"][0])
        else:
            # Back crease shadow where pleated fan meets seat
            crease = P["orange"][1] if (x % 3 != 0 and x < 19) else P["orange"][0]
            px(img, x, 15, crease)

    for y in range(16, 21):
        for x in range(7, 25):
            if x == 7:
                col = P["red"][4] if y <= 18 else P["red"][3]
            elif x == 24:
                col = P["red"][2]
            elif x + y <= 31:
                col = P["yellow"][4]
            elif x < 21:
                col = P["orange"][4]
            else:
                col = P["orange"][3]
            px(img, x, y, col)

    # Woven geometric kilim medallion on the seat top
    seat_motif = [
        (16, {14: P["red"][4], 15: P["cream"][5], 16: P["cream"][5], 17: P["red"][3]}),
        (17, {12: P["red"][4], 13: P["red"][4], 14: P["navy"][3], 15: P["yellow"][5], 16: P["yellow"][5], 17: P["navy"][2], 18: P["red"][3], 19: P["red"][3]}),
        (18, {12: P["red"][4], 13: P["red"][3], 14: P["navy"][2], 15: P["yellow"][4], 16: P["orange"][4], 17: P["navy"][2], 18: P["red"][3], 19: P["red"][2]}),
        (19, {14: P["red"][3], 15: P["cream"][5], 16: P["cream"][4], 17: P["red"][2]}),
    ]
    for y, row_map in seat_motif:
        for x, col in row_map.items():
            px(img, x, y, col)

    # 6. Draped front face of saffron kilim & cream fringe (y=21..26)
    for x in range(7, 25):
        # Front fold highlight
        if x < 15:
            px(img, x, 21, P["yellow"][5])
        elif x < 21:
            px(img, x, 21, P["orange"][4])
        else:
            px(img, x, 21, P["orange"][3])

        # Geometric kilim front border
        if x % 2 == 0:
            px(img, x, 22, P["red"][3] if x < 17 else P["red"][2])
        else:
            px(img, x, 22, P["cream"][5] if x < 17 else P["cream"][3])

        # Shaded front saffron drop
        px(img, x, 23, P["orange"][3] if x < 15 else P["orange"][2])
        if x in (9, 13, 17, 21):
            px(img, x, 23, P["yellow"][3] if x < 17 else P["orange"][3])
        px(img, x, 24, P["orange"][1] if x >= 16 else P["orange"][2])

    # Cream kilim fringe dangling over the darkwood front rail
    for x in range(7, 25):
        if x % 2 == 1:
            px(img, x, 25, P["cream"][5] if x < 16 else P["cream"][3])
            px(img, x, 26, P["cream"][0])
        else:
            px(img, x, 25, P["orange"][0])

    return img


def draw_pistachio_harvest_sack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow
    hline(img, 5, 26, 27, P["pavement"][0])
    hline(img, 4, 27, 28, P["pavement"][0])
    hline(img, 7, 24, 28, P["asphalt"][0])
    hline(img, 6, 25, 29, P["pavement"][0])
    hline(img, 9, 22, 29, P["asphalt"][0])

    # 2. Gaping back rim of the low indigo sack
    for y in range(6, 15):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 12.0) / 5.5
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.76:
                    px(img, x, y, P["navy"][0])
                elif y <= 8 and x < 18:
                    px(img, x, y, P["navy"][3])
                else:
                    px(img, x, y, P["navy"][1])

    # 3. Mound of pale split pistachio shells (y=5..17, x=6..25)
    for x in range(6, 26):
        u = (x - 15.5) / 10.2
        y_top = 5 + int(round((u * u) * 6.2))
        for y in range(y_top, 18):
            if y == y_top:
                px(img, x, y, P["cream"][0])
            else:
                if x + y < 24:
                    px(img, x, y, P["cream"][4])
                elif x + y < 31:
                    px(img, x, y, P["cream"][3])
                else:
                    px(img, x, y, P["cream"][2])

    # Individual mini split pistachio shells packed across the mound
    mini_shells = [
        (13, 6, True), (16, 6, False), (10, 7, True), (19, 7, True),
        (8, 9, False), (12, 8, True), (15, 8, True), (18, 9, False), (21, 9, True),
        (7, 11, True), (10, 10, False), (14, 10, True), (17, 11, True), (20, 11, False), (23, 11, True),
        (8, 13, True), (11, 12, True), (19, 13, True), (22, 13, False),
        (9, 15, False), (21, 15, True),
    ]
    for sx, sy, has_green in mini_shells:
        bright = (sx + sy) < 25
        c_hi = P["cream"][6] if bright else P["cream"][5]
        c_mid = P["cream"][5] if bright else P["cream"][4]
        c_lo = P["cream"][2] if bright else P["cream"][1]
        px(img, sx, sy, c_hi)
        px(img, sx + 1, sy, c_mid)
        px(img, sx, sy + 1, c_mid)
        px(img, sx + 1, sy + 1, P["foliage"][5] if (has_green and bright) else (P["foliage"][3] if has_green else P["wood"][1]))
        px(img, sx + 2, sy + 1, c_lo)
        if sy + 2 <= 16:
            px(img, sx + 1, sy + 2, c_lo)

    # 4. Low indigo sack body (broad squat belly + pinched bottom corners)
    sack_spans = {
        13: (4, 27),
        14: (4, 27),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (3, 28),
        25: (3, 28),
        26: (3, 28),
        27: (6, 25),
    }

    def cuff_top_y(x):
        u = (x - 15.5) / 12.5
        return int(round(16.2 - 4.5 * (u * u)))

    for y, (x1, x2) in sack_spans.items():
        for x in range(x1, x2 + 1):
            # Carve slight notch between bottom sack ears and rounded center base at y=26
            if y == 26 and x in (5, 26):
                px(img, x, y, P["navy"][0])
                continue
            cy_top = cuff_top_y(x)
            if y < cy_top:
                continue

            is_border = (
                x == x1
                or x == x2
                or y == 27
                or (y == 26 and (x <= 5 or x >= 26))
                or y == cy_top
            )
            if is_border:
                px(img, x, y, P["navy"][0])
                continue

            # Rolled outward folded cuff (4px thick)
            dy_cuff = y - cy_top
            if dy_cuff == 1:
                if x < 12:
                    col = P["navy"][5]
                elif x < 21:
                    col = P["navy"][4]
                else:
                    col = P["navy"][3]
            elif dy_cuff == 2:
                if x < 11:
                    col = P["navy"][4]
                elif x < 20:
                    col = P["navy"][3]
                else:
                    col = P["navy"][2]
            elif dy_cuff == 3:
                col = P["navy"][2] if x < 14 else P["navy"][1]
            elif dy_cuff == 4:
                # Deep crease shadow directly beneath the rolled cuff
                col = P["navy"][1] if x < 9 else P["navy"][0]
            else:
                # Lower sack belly volume + subtle woven sackcloth texture
                if x < 10 and y < 24:
                    col = P["navy"][4] if ((x + y) % 3 == 0 and x < 8) else P["navy"][3]
                elif x < 17 and y < 25:
                    col = P["navy"][3] if ((x + y) % 4 == 0 and y < 23) else P["navy"][2]
                elif x < 23 and y < 26:
                    col = P["navy"][2] if ((x + y) % 4 == 0 and y < 23) else P["navy"][1]
                else:
                    col = P["navy"][1]

                # Diagonal corner ear tension folds
                if (x, y) in [(5, 25), (6, 24), (7, 23)]:
                    col = P["navy"][4]
                elif (x, y) in [(6, 25), (7, 24), (25, 25), (24, 24)]:
                    col = P["navy"][0]
            px(img, x, y, col)

    # 5. Oversized split pistachio shell showing its vivid green kernel over the folded front edge
    stamp_map = {
        "O": P["cream"][0],
        "D": P["wood"][1],
        "1": P["cream"][3],
        "2": P["cream"][4],
        "3": P["cream"][5],
        "4": P["cream"][6],
        "g": P["foliage"][1],
        "k": P["foliage"][4],
        "K": P["foliage"][5],
        "L": P["foliage"][6],
        "p": P["maple"][3],
        "S": P["navy"][0],
    }
    hero_shell = [
        "..OOOO....",
        ".O4443OO..",
        "O44332gKO.",
        "O32DDgLLKO",
        "ODpKKLLkOO",
        ".OOgkk232O",
        "..O233211O",
        "...OOOOOO.",
        "....SSSS..",
    ]
    ox, oy = 11, 13
    for ry, row in enumerate(hero_shell):
        for rx_i, ch in enumerate(row):
            if ch != ".":
                px(img, ox + rx_i, oy + ry, stamp_map[ch])

    return img


def draw_sand_buried_chariot():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the desert sand drift
    hline(img, 5, 42, 28, P["soil"][0])
    hline(img, 4, 43, 29, P["cedar"][0])
    hline(img, 8, 39, 29, P["soil"][0])
    hline(img, 10, 35, 30, P["cedar"][0])

    # 2. Background sand dune crest behind the plunged nose and cab
    def bg_sand_top(x):
        if x < 2 or x > 45:
            return 99
        if x <= 7:
            return 22 - int((x - 2) * 1.4)
        if x <= 14:
            return 14
        if x <= 25:
            return 14 + int((x - 14) * 0.55)
        if x <= 38:
            return 20 + int((x - 25) * 0.25)
        return 23 + int((x - 38) * 0.45)

    def sand_bot(x):
        if x < 2 or x > 45:
            return -1
        if x <= 5:
            return 24 + (x - 2)
        if x >= 41:
            return 28 - int((x - 41) * 0.8)
        return 28

    for x in range(2, 46):
        yt = bg_sand_top(x)
        yb = sand_bot(x)
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 2 or x == 45:
                px(img, x, y, P["cedar"][0])
            elif y == yt + 1 and x < 20:
                px(img, x, y, P["cream"][6] if x < 14 else P["cream"][5])
            elif x >= 11 and x <= 19 and y >= 16 and y <= 20:
                # Shaded crash depression where the chariot nose & pole plunged in
                px(img, x, y, P["cream"][2] if y < 19 else P["cedar"][3])
            elif y >= yb - 1:
                px(img, x, y, P["cedar"][3])
            else:
                px(img, x, y, P["cream"][4] if x < 22 else P["cream"][3])

    # 3. Plunged wooden draft pole & bronze yoke finial sticking out of the left sand ridge
    for lx, ly in bresenham(6, 17, 16, 19):
        px(img, lx, ly - 1, P["wood"][0])
        px(img, lx, ly, P["wood"][4] if lx < 12 else P["wood"][3])
        px(img, lx, ly + 1, P["wood"][2])
        px(img, lx, ly + 2, P["wood"][0])

    # Bronze yoke tip emerging at left end of pole (x=4..7, y=15..18)
    yoke_pixels = [
        (5, 15, P["yellow"][0]), (6, 15, P["yellow"][0]),
        (4, 16, P["yellow"][0]), (5, 16, P["yellow"][5]), (6, 16, P["yellow"][4]), (7, 16, P["yellow"][0]),
        (4, 17, P["yellow"][0]), (5, 17, P["yellow"][3]), (6, 17, P["yellow"][2]),
        (5, 18, P["yellow"][0]),
    ]
    for x, y, c in yoke_pixels:
        px(img, x, y, c)

    # 4. Open-backed crescent cab tipped nose-down into the sand (x=13..32, y=3..21)
    # Far crescent wall top arch: x=13..26
    def far_rail_y(x):
        # Sweeps from front nose (13, 12) up-right to far rear post (26, 3)
        t = (x - 13) / 13.0
        return int(round(12.0 - 9.0 * math.sin(t * math.pi * 0.52)))

    # Near crescent wall top arch: x=13..31
    def near_rail_y(x):
        # Sweeps from front nose (13, 12) down to (19, 15) then up to near rear post (31, 10)
        if x <= 19:
            t = (x - 13) / 6.0
            return int(round(12.0 + 3.0 * math.sin(t * math.pi * 0.5)))
        t = (x - 19) / 12.0
        return int(round(15.0 - 5.0 * (t ** 1.15)))

    def near_bot_y(x):
        if x <= 19:
            return 21
        t = (x - 19) / 12.0
        return int(round(21.0 - 6.0 * t))

    # 4a. Tilted open D-shaped wooden cab floor (visible right through the open back!)
    draw = ImageDraw.Draw(img)
    floor_poly = [
        (14, 16), (17, 11), (21, 8), (26, 7),  # far inner floor curve
        (31, 14),                              # open rear deck edge (26,7)->(31,14)
        (24, 16), (18, 18),                    # near inner floor curve
    ]
    draw.polygon(floor_poly, fill=P["wood"][3])

    # Plank lines & interior nose shadow on the tilted cab floor
    for y in range(7, 19):
        for x in range(14, 32):
            if img.getpixel((x, y)) == P["wood"][3]:
                if x < 19:
                    px(img, x, y, P["wood"][1] if x < 17 else P["wood"][2])
                elif (x + y) % 3 == 0:
                    px(img, x, y, P["wood"][2])
                elif x >= 26:
                    px(img, x, y, P["wood"][5] if (x + y) % 2 == 0 else P["wood"][4])
                else:
                    px(img, x, y, P["wood"][4])

    # Exposed open-back rear platform sill from (26, 7) to (31, 14)
    for lx, ly in bresenham(26, 7, 31, 14):
        px(img, lx, ly, P["wood"][5])
        px(img, lx + 1, ly, P["wood"][2])
        px(img, lx + 1, ly + 1, P["wood"][0])

    # 4b. Far curved crescent wall (concave interior + sunlit bronze handrail)
    for x in range(13, 27):
        yt = far_rail_y(x)
        yb = yt + 4
        for y in range(yt, yb + 1):
            if y == yt:
                px(img, x, y, P["yellow"][0])
            elif y == yt + 1:
                px(img, x, y, P["yellow"][5] if x < 22 else P["yellow"][4])
            elif y == yb:
                px(img, x, y, P["wood"][1])
            else:
                if x % 4 == 0:
                    px(img, x, y, P["wood"][2])
                else:
                    px(img, x, y, P["cedar"][2] if x < 18 else P["cedar"][4])
    # Far rear post outline
    vline(img, 27, 4, 7, P["wood"][0])

    # 4c. Near curved exterior crescent wall (carved wood panels + bronze trim)
    for x in range(13, 32):
        yt = near_rail_y(x)
        yb = near_bot_y(x)
        for y in range(yt, yb + 1):
            if x == 13 or x == 31 or y == yb:
                px(img, x, y, P["wood"][0] if y > yt + 1 else P["yellow"][0])
            elif y == yt:
                px(img, x, y, P["yellow"][0])
            elif y == yt + 1:
                px(img, x, y, P["yellow"][5] if x < 23 else P["yellow"][4])
            elif y == yb - 1:
                px(img, x, y, P["yellow"][3] if x < 23 else P["yellow"][2])
            else:
                if x < 19:
                    col = P["floorwood"][5] if y <= yt + 3 else P["floorwood"][4]
                elif x < 25:
                    col = P["floorwood"][4] if y <= yt + 3 else P["floorwood"][3]
                else:
                    col = P["floorwood"][2]
                if x in (17, 22, 27) and y == yt + 3:
                    col = P["yellow"][4]
                px(img, x, y, col)

    # Rear-right bronze handhold loop at the open back of the crescent cab
    for x, y, c in [
        (31, 9, P["yellow"][0]), (32, 9, P["yellow"][0]),
        (31, 10, P["yellow"][4]), (32, 10, P["yellow"][3]), (33, 10, P["yellow"][0]),
        (32, 11, P["yellow"][2]), (33, 11, P["yellow"][0]),
        (32, 12, P["yellow"][0]),
    ]:
        px(img, x, y, c)

    # 5. Foreground heaped sand drift spilling over the buried nose & draft pole
    def fg_sand_top(x):
        if x < 3 or x > 44:
            return 99
        if x <= 8:
            return 22 - int((x - 3) * 0.6)
        if x <= 16:
            return 17
        if x <= 23:
            return 17 + int((x - 16) * 0.7)
        if x <= 36:
            return 22 + int((x - 23) * 0.15)
        return 24 + int((x - 36) * 0.35)

    for x in range(3, 45):
        yt = fg_sand_top(x)
        yb = sand_bot(x)
        for y in range(yt, yb + 1):
            if y == yb or x == 3 or x == 44:
                px(img, x, y, P["cedar"][0])
            elif y == yt:
                # Heaped sunlit sand crest spilling over buried front nose
                if 10 <= x <= 22:
                    px(img, x, y, P["cream"][6] if x <= 17 else P["cream"][5])
                else:
                    px(img, x, y, P["cream"][5] if x < 28 else P["cream"][4])
            elif y == yt + 1:
                px(img, x, y, P["cream"][5] if x < 24 else P["cream"][4])
            elif y >= yb - 1:
                px(img, x, y, P["cedar"][3])
            else:
                # Wind-blown desert ripples
                ripple = (x + 2 * y) % 7
                if ripple == 0 and x < 34:
                    px(img, x, y, P["cream"][5])
                elif ripple == 1:
                    px(img, x, y, P["cream"][2])
                else:
                    px(img, x, y, P["cream"][4] if x < 24 else P["cream"][3])

    # Crisp dark sand contact line where cab nose plunges under the sand crest
    for x in range(12, 22):
        yt = fg_sand_top(x)
        px(img, x, yt - 1, P["cedar"][1] if x >= 18 else P["cream"][2])

    # 6. Axle stub connecting cab underside to the exposed tall red spoked wheel
    fill_rect(img, 26, 17, 30, 19, P["wood"][2])
    hline(img, 26, 30, 17, P["wood"][4])
    hline(img, 26, 30, 19, P["wood"][0])

    # 7. One tall red spoked wheel still exposed (center=(31, 18), rx=8, ry=9 -> 17x19 px)
    wcx, wcy = 31.0, 18.0
    wrx, wry = 8.2, 9.2

    # 7a. 3D back-left tire rim thickness (-1 px offset)
    for y in range(9, 28):
        for x in range(22, 40):
            d_back = math.hypot((x - (wcx - 1.0)) / wrx, (y - wcy) / wry)
            if 0.75 <= d_back <= 1.0:
                if d_back >= 0.89 or d_back <= 0.81:
                    px(img, x, y, P["red"][0])
                else:
                    px(img, x, y, P["red"][1])

    # 7b. Six radial spokes (outlined with red[0] so open windows stay crisp)
    spoke_targets = [
        (31, 10, True),   # North
        (38, 14, True),   # North-East
        (38, 22, False),  # South-East
        (31, 26, False),  # South
        (24, 22, False),  # South-West
        (24, 14, True),   # North-West
    ]
    for tx, ty, is_upper in spoke_targets:
        pts = bresenham(31, 18, tx, ty)
        # First pass: dark red outline offset by 1px on shadow side
        for sx, sy in pts[1:-1]:
            if sx == 31:
                px(img, sx + 1, sy, P["red"][0])
            else:
                px(img, sx, sy + 1, P["red"][0])
        # Second pass: bright painted red spoke core
        for sx, sy in pts[1:-1]:
            px(img, sx, sy, P["red"][4] if is_upper else P["red"][3])

    # 7c. Tall front red wheel rim (felloe)
    for y in range(9, 28):
        for x in range(22, 41):
            dx = (x - wcx) / wrx
            dy = (y - wcy) / wry
            d = math.hypot(dx, dy)
            if 0.72 <= d <= 1.0:
                # Check outer/inner 1px rim boundary for crisp pixel outline
                is_outer = any(
                    math.hypot((x + ox - wcx) / wrx, (y + oy - wcy) / wry) > 1.0
                    for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                )
                is_inner = any(
                    math.hypot((x + ox - wcx) / wrx, (y + oy - wcy) / wry) < 0.72
                    for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
                )
                if is_outer or is_inner:
                    px(img, x, y, P["red"][0])
                else:
                    if dx + dy < -0.45:
                        px(img, x, y, P["red"][5])
                    elif dx + dy < 0.25:
                        px(img, x, y, P["red"][4])
                    elif dx + dy < 0.75:
                        px(img, x, y, P["red"][3])
                    else:
                        px(img, x, y, P["red"][2])

    # 7d. Golden bronze wheel hubcap & lynchpin
    hub_stamp = [
        ".OOO.",
        "O543O",
        "O453O",
        "O332O",
        ".OOO.",
    ]
    hub_cols = {
        "O": P["yellow"][0],
        "2": P["yellow"][2],
        "3": P["yellow"][3],
        "4": P["yellow"][4],
        "5": P["yellow"][5],
    }
    for ry, row in enumerate(hub_stamp):
        for rx_i, ch in enumerate(row):
            if ch != ".":
                px(img, 29 + rx_i, 16 + ry, hub_cols[ch])

    # 7e. Small sand ripple tucking over the very bottom edge of the wheel
    hline(img, 28, 34, 26, P["cream"][5])
    hline(img, 27, 35, 27, P["cream"][3])
    hline(img, 27, 35, 28, P["cedar"][0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sunburst-rug-chair", (32, 32), draw_sunburst_rug_chair()),
        ("fa-pistachio-harvest-sack", (32, 32), draw_pistachio_harvest_sack()),
        ("fa-sand-buried-chariot", (48, 32), draw_sand_buried_chariot()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()