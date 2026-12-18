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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def bresenham(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    pts: list[tuple[int, int]] = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def fill_ellipse_shadow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    outer: tuple[int, int, int, int],
    inner: tuple[int, int, int, int],
) -> None:
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.68:
                put(img, x, y, inner)
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put(img, x, y, outer)


def draw_court_fanfold_desk() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    pave = PAL["pavement"]

    # 1. Opaque soft contact shadows under feet and desk footprint
    fill_ellipse_shadow(img, 13.5, 25.8, 3.2, 1.3, pave[1], pave[0])
    fill_ellipse_shadow(img, 33.5, 25.8, 3.2, 1.3, pave[1], pave[0])
    fill_ellipse_shadow(img, 23.5, 28.6, 12.0, 1.4, pave[1], pave[1])
    fill_ellipse_shadow(img, 8.5, 29.0, 4.4, 1.6, pave[1], pave[0])
    fill_ellipse_shadow(img, 38.5, 29.0, 4.4, 1.6, pave[1], pave[0])

    # 2. Rear legs tucked in shadow
    for y in range(17, 26):
        # Left rear leg
        lx0, lx1 = 12, 14
        if y == 25:
            put(img, 13, y, dwood[0])
            put(img, 14, y, dwood[0])
        else:
            put(img, lx0, y, dwood[0])
            put(img, lx0 + 1, y, dwood[2])
            put(img, lx1, y, dwood[0])
        # Right rear leg
        rx0, rx1 = 33, 35
        if y == 25:
            put(img, 33, y, dwood[0])
            put(img, 34, y, dwood[0])
        else:
            put(img, rx0, y, dwood[0])
            put(img, rx0 + 1, y, dwood[1])
            put(img, rx1, y, dwood[0])

    # 3. Under-wing walnut skirt connecting fan wings to curved legs & drawer
    for x in range(3, 45):
        put(img, x, 15, wood[0] if x in (3, 44) else wood[1])
    for x in range(4, 44):
        c = wood[0] if x in (4, 43) else (wood[3] if x < 14 else wood[2])
        put(img, x, 16, c)
    for x in range(5, 15):
        put(img, x, 17, wood[0] if x == 5 else wood[3])
    for x in range(33, 43):
        put(img, x, 17, wood[0] if x == 42 else wood[2])

    # Carved knee brackets flanking the central drawer
    for y, span in ((18, (11, 13)), (19, (11, 13)), (20, (12, 13))):
        for x in range(span[0], span[1] + 1):
            put(img, x, y, wood[0] if x == span[0] else wood[2])
    for y, span in ((18, (34, 36)), (19, (34, 36)), (20, (34, 35))):
        for x in range(span[0], span[1] + 1):
            put(img, x, y, wood[0] if x == span[1] else wood[1])

    # 4. Two curved front cabriole legs
    left_leg_spans = {
        16: (6, 11),
        17: (5, 10),
        18: (5, 9),
        19: (4, 8),
        20: (4, 8),
        21: (4, 8),
        22: (5, 8),
        23: (5, 9),
        24: (6, 9),
        25: (7, 10),
        26: (7, 10),
        27: (7, 11),
        28: (6, 11),
        29: (7, 10),
    }
    for y, (x0, x1) in left_leg_spans.items():
        for x in range(x0, x1 + 1):
            if y == 29 or x == x0 or x == x1 or (y == 28 and x == 6):
                put(img, x, y, wood[0])
            elif x == x0 + 1 and y <= 24:
                put(img, x, y, wood[5] if y <= 21 else wood[4])
            elif x <= (x0 + x1) // 2:
                put(img, x, y, wood[4])
            else:
                put(img, x, y, wood[2])

        # Mirrored right curved leg (shaded slightly darker for top-left light)
        rx0, rx1 = 47 - x1, 47 - x0
        for x in range(rx0, rx1 + 1):
            if y == 29 or x == rx0 or x == rx1 or (y == 28 and x == 41):
                put(img, x, y, wood[0])
            elif x == rx0 + 1 and y <= 25:
                put(img, x, y, wood[4] if y <= 20 else wood[3])
            elif x <= (rx0 + rx1) // 2:
                put(img, x, y, wood[3])
            else:
                put(img, x, y, wood[1])

    # 5. Forward-facing central drawer housing
    draw.rectangle([13, 15, 34, 22], fill=wood[2], outline=wood[0])
    for x in range(14, 34):
        put(img, x, 15, wood[1])
    for y in range(16, 22):
        put(img, 14, y, wood[4])
        put(img, 15, y, wood[3])
        put(img, 32, y, wood[2])
        put(img, 33, y, wood[1])

    # Decorative carved apron drop under drawer center
    for x in range(20, 28):
        put(img, x, 22, wood[2] if x >= 24 else wood[3])
        put(img, x, 23, wood[0])
    put(img, 19, 22, wood[0])
    put(img, 28, 22, wood[0])

    # Inset drawer face
    draw.rectangle([16, 16, 31, 21], fill=wood[3], outline=dwood[1])
    for x in range(17, 31):
        put(img, x, 17, wood[5] if x < 25 else wood[4])
        put(img, x, 20, wood[2])
    for y in range(17, 21):
        put(img, 17, y, wood[5] if y < 20 else wood[4])
        put(img, 30, y, wood[2])
    for y in range(18, 20):
        for x in range(24, 30):
            put(img, x, y, wood[2])

    # Brass drawer pull
    put(img, 22, 18, yellow[5])
    put(img, 25, 18, yellow[3])
    put(img, 23, 18, wood[1])
    put(img, 24, 18, wood[1])
    put(img, 22, 19, dwood[2])
    put(img, 23, 19, yellow[5])
    put(img, 24, 19, yellow[4])
    put(img, 25, 19, yellow[1])

    # 6. Broad semicircular fan tabletop (y = 3..14, ~44% of desk height)
    fan_mask = [[False] * w for _ in range(h)]
    cx, cy = 23.5, 13.8
    rx, ry = 21.5, 10.8

    for y in range(2, 14):
        for x in range(2, 46):
            dx = (x - cx) / rx
            dy = (cy - y) / ry
            if dy < 0:
                continue
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            fold = min(7, max(0, int(theta / (math.pi / 8.0))))
            local_t = (theta - fold * (math.pi / 8.0)) / (math.pi / 8.0)
            r_max = 0.95 + 0.055 * math.sin(local_t * math.pi)
            if r <= r_max:
                fan_mask[y][x] = True
                if r > r_max - 0.15:
                    # Outer scalloped walnut border
                    if theta > 0.48 * math.pi:
                        col = wood[6] if r < r_max - 0.07 else wood[5]
                    elif theta > 0.22 * math.pi:
                        col = wood[4]
                    else:
                        col = wood[3]
                else:
                    # Accordion-pleated walnut fan sectors
                    base = 4 if theta > 0.52 * math.pi else (3 if theta > 0.20 * math.pi else 2)
                    pleat = 1 if local_t < 0.5 else 0
                    col = wood[min(5, max(2, base + pleat))]
                put(img, x, y, col)

    # Front baseline of tabletop at y = 14
    for x in range(2, 46):
        fan_mask[14][x] = True
        if x < 20:
            put(img, x, 14, wood[6] if 6 <= x <= 16 else wood[5])
        elif x <= 27:
            put(img, x, 14, cream[5] if x <= 23 else cream[4])
        else:
            put(img, x, 14, wood[4] if x <= 38 else wood[3])

    # Pale radial ribs converging toward the central hub above the drawer
    for k in range(1, 8):
        ang = k * (math.pi / 8.0)
        x0 = int(round(cx + math.cos(ang) * rx * 0.19))
        y0 = int(round(cy - math.sin(ang) * ry * 0.19))
        x1 = int(round(cx + math.cos(ang) * rx * 0.85))
        y1 = int(round(cy - math.sin(ang) * ry * 0.85))
        pts = bresenham(x0, y0, x1, y1)
        for px_x, px_y in pts:
            if fan_mask[px_y][px_x]:
                if px_x + 1 < w and fan_mask[px_y][px_x + 1] and px_y < 13:
                    put(img, px_x + 1, px_y, wood[2])
        for px_x, px_y in pts:
            if fan_mask[px_y][px_x]:
                rc = cream[6] if (px_x < 22 and px_y < 11) else (cream[5] if px_x <= 29 else cream[4])
                put(img, px_x, px_y, rc)

    # Horizontal front guard ribs meeting the hub
    for x in range(5, 20):
        put(img, x, 13, cream[6] if x < 14 else cream[5])
    for x in range(28, 43):
        put(img, x, 13, cream[5] if x < 35 else cream[4])

    # Semicircular pale fan-hub medallion right above the central drawer
    for y in range(10, 14):
        for x in range(19, 29):
            hdx = (x - cx) / 4.2
            hdy = (13.8 - y) / 3.0
            hr = math.hypot(hdx, hdy)
            if hr <= 1.0 and fan_mask[y][x]:
                if hr > 0.72:
                    put(img, x, y, cream[3] if x > 23 else cream[4])
                else:
                    put(img, x, y, cream[6] if (x <= 23 and y <= 12) else cream[5])
    put(img, 23, 13, yellow[5])
    put(img, 24, 13, yellow[3])

    # Crisp walnut dark outline around the fan perimeter
    for y in range(2, 15):
        for x in range(2, 46):
            if not fan_mask[y][x]:
                continue
            if y == 14:
                if x in (2, 45):
                    put(img, x, y, wood[0])
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not fan_mask[ny][nx]:
                    put(img, x, y, wood[0])
                    break

    return img


def draw_jesters_drum_seat() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    red = PAL["red"]
    yellow = PAL["yellow"]
    white = PAL["white"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the squat drum
    fill_ellipse_shadow(img, 15.5, 28.4, 11.4, 2.3, pave[1], pave[0])

    # Helper for 3/4 cylindrical curve across drum width x in [5..26]
    def drum_curve(x: int) -> int:
        nx = (x - 15.5) / 10.5
        return int(round(2.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    # 2. Squat red drum cylinder and lower wooden hoop
    for x in range(5, 27):
        cy_off = drum_curve(x)
        y_bot = 26 + cy_off
        y_hoop_top = y_bot - 2
        y_shell_top = 12 + cy_off

        # Red drum shell
        for y in range(y_shell_top, y_hoop_top):
            if x in (5, 26):
                col = red[0]
            else:
                if x <= 7:
                    shade = 2
                elif x <= 10:
                    shade = 5 if (x in (9, 10) and y > y_shell_top + 1) else 4
                elif x <= 13:
                    shade = 4
                elif x <= 17:
                    shade = 3
                elif x <= 21:
                    shade = 2
                else:
                    shade = 1
                if y <= y_shell_top + 1:
                    shade = max(1, shade - 1)
                col = red[shade]
            put(img, x, y, col)

        # Lower wooden drum hoop
        for y in range(y_hoop_top, y_bot + 1):
            if x in (5, 26) or y == y_bot or y == y_hoop_top:
                if y == y_hoop_top and x not in (5, 26):
                    put(img, x, y, wood[1])
                else:
                    put(img, x, y, wood[0])
            else:
                if x <= 8:
                    wc = wood[4]
                elif x <= 13:
                    wc = wood[5]
                elif x <= 18:
                    wc = wood[4]
                elif x <= 22:
                    wc = wood[3]
                else:
                    wc = wood[2]
                put(img, x, y, wc)

    # 3. White lacing crossing the curved red front in 3 bold X-crosses
    rope_a = [(6, 15), (12, 24), (19, 16), (25, 23)]
    rope_b = [(6, 23), (12, 16), (19, 24), (25, 15)]
    lace_pts: list[tuple[int, int]] = []
    for rope in (rope_a, rope_b):
        for i in range(len(rope) - 1):
            x0, y0 = rope[i]
            x1, y1 = rope[i + 1]
            lace_pts.extend(bresenham(x0, y0, x1, y1))

    # Subtle dark-red drop shadow immediately under each lace strand on the drum
    for lx, ly in lace_pts:
        if 6 <= lx <= 25:
            cy_off = drum_curve(lx)
            if 12 + cy_off < ly + 1 < 24 + cy_off:
                put(img, lx, ly + 1, red[0] if lx >= 19 else red[1])

    # Crisp white cords shaded along the curved cylinder
    for lx, ly in lace_pts:
        if 6 <= lx <= 25:
            if lx <= 13:
                wc = white[6]
            elif lx <= 19:
                wc = white[5]
            elif lx <= 22:
                wc = white[4]
            else:
                wc = white[3]
            put(img, lx, ly, wc)

    # Brass tension hooks at lower hoop anchor points
    for ax, ay in ((6, 24), (12, 26), (19, 26), (25, 24)):
        put(img, ax, ay, yellow[4] if ax < 18 else yellow[3])

    # 4. Upper drum rim hoop (right under the thick seat cushion)
    for x in range(4, 28):
        nx = (x - 15.5) / 11.5
        ry_off = int(round(2.4 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        y_rim = 12 + ry_off
        for dy in range(2):
            y = y_rim + dy
            if x in (4, 27):
                put(img, x, y, wood[0])
            elif dy == 1:
                put(img, x, y, wood[0] if x >= 22 else wood[1])
            else:
                wc = wood[5] if x <= 13 else (wood[4] if x <= 19 else wood[2])
                put(img, x, y, wc)

    # 5. Thick diamond-patterned cushioned seat (top plane y = 2..10, plush sidewall y = 10..13)
    seat_mask = [[False] * w for _ in range(h)]
    top_mask = [[False] * w for _ in range(h)]

    for y in range(2, 15):
        for x in range(3, 29):
            d_top = math.hypot((x - 15.5) / 11.8, (y - 6.1) / 4.3)
            d_bot = math.hypot((x - 15.5) / 12.3, (y - 8.9) / 4.6)
            in_top = d_top <= 1.0
            in_side = (y >= 6) and (d_bot <= 1.0) and (abs(x - 15.5) <= 12.2)
            if in_top or in_side:
                seat_mask[y][x] = True
                if in_top:
                    top_mask[y][x] = True

    for y in range(2, 15):
        for x in range(3, 29):
            if not seat_mask[y][x]:
                continue
            is_top = top_mask[y][x]
            # Wrap diamond coordinates smoothly from top surface down the thick front edge
            y_proj = y if is_top else (9.5 + (y - 9.5) * 0.45)
            u = int(math.floor((x - 3) + 2.0 * (y_proj - 2)))
            v = int(math.floor((x - 3) - 2.0 * (y_proj - 2) + 35))
            is_blue = ((u // 6 + v // 6) % 2) == 0
            on_seam = (u % 6 == 0) or (v % 6 == 0)

            # Dome lighting from top-left
            light_dist = math.hypot((x - 11.0) / 11.0, (y - 4.8) / 4.5)
            if is_top:
                if light_dist < 0.48:
                    tier = 3
                elif light_dist < 0.95:
                    tier = 2
                else:
                    tier = 1
                if on_seam:
                    tier = max(1, tier - 1)
            else:
                tier = 1 if x < 18 else 0
                if on_seam and tier > 0:
                    tier -= 1

            if is_blue:
                shades = [blue[1], blue[2], blue[4], blue[5]]
                put(img, x, y, shades[tier])
            else:
                shades = [cream[2], cream[3], cream[5], cream[6]]
                put(img, x, y, shades[tier])

    # Outline each diamond along the seat edge with the darkest shade of its own material ramp
    for y in range(2, 15):
        for x in range(3, 29):
            if not seat_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not seat_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                y_proj = y if top_mask[y][x] else (9.5 + (y - 9.5) * 0.45)
                u = int(math.floor((x - 3) + 2.0 * (y_proj - 2)))
                v = int(math.floor((x - 3) - 2.0 * (y_proj - 2) + 35))
                is_blue = ((u // 6 + v // 6) % 2) == 0
                put(img, x, y, blue[0] if is_blue else cream[0])

    # 6. Three broad yellow tassels jutting prominently from the upper drum rim
    # Left broad tassel (x = 1..6, y = 11..18)
    left_tassel = {
        11: (4, 6),
        12: (3, 6),
        13: (2, 6),
        14: (1, 6),
        15: (1, 6),
        16: (1, 6),
        17: (1, 5),
    }
    for y, (x0, x1) in left_tassel.items():
        for x in range(x0, x1 + 1):
            if y == 11 or x == x0 or (x == x1 and y >= 13):
                put(img, x, y, yellow[0])
            elif y == 12:
                put(img, x, y, yellow[5] if x <= 4 else yellow[4])
            elif y == 17:
                put(img, x, y, yellow[0] if x % 2 == 0 else yellow[4])
            else:
                if x == 2:
                    put(img, x, y, yellow[5])
                elif x == 4 and y >= 15:
                    put(img, x, y, yellow[2])
                else:
                    put(img, x, y, yellow[4] if x <= 3 else yellow[3])
    for fx in (1, 3, 5):
        put(img, fx, 18, yellow[0])

    # Right broad tassel (x = 25..30, y = 11..18)
    for y, (lx0, lx1) in left_tassel.items():
        x0, x1 = 31 - lx1, 31 - lx0
        for x in range(x0, x1 + 1):
            if y == 11 or x == x1 or (x == x0 and y >= 13):
                put(img, x, y, yellow[0])
            elif y == 12:
                put(img, x, y, yellow[4] if x <= 27 else yellow[3])
            elif y == 17:
                put(img, x, y, yellow[0] if x % 2 == 1 else yellow[3])
            else:
                if x == 27:
                    put(img, x, y, yellow[4])
                elif x == 28 and y >= 15:
                    put(img, x, y, yellow[1])
                else:
                    put(img, x, y, yellow[3] if x <= 28 else yellow[2])
    for fx in (26, 28, 30):
        put(img, fx, 18, yellow[0])

    # Center-front broad tassel (x = 13..18, y = 13..19, leaving center lace cross below y=19 clear)
    center_tassel = {
        13: (14, 17),
        14: (14, 17),
        15: (13, 18),
        16: (13, 18),
        17: (13, 18),
        18: (13, 18),
    }
    for y, (x0, x1) in center_tassel.items():
        for x in range(x0, x1 + 1):
            if y == 13 or x == x0 or x == x1:
                put(img, x, y, yellow[0])
            elif y == 14:
                put(img, x, y, yellow[5] if x == 15 else yellow[4])
            elif y == 15:
                put(img, x, y, yellow[2] if x >= 16 else yellow[3])
            elif y == 18:
                put(img, x, y, yellow[4] if x in (14, 16) else yellow[2])
            else:
                if x == 14:
                    put(img, x, y, yellow[5])
                elif x == 16 and y >= 16:
                    put(img, x, y, yellow[2])
                else:
                    put(img, x, y, yellow[4] if x <= 15 else yellow[3])
    for fx in range(13, 19):
        put(img, fx, 19, yellow[0] if fx in (13, 15, 17, 18) else yellow[3])
    put(img, 14, 20, yellow[0])
    put(img, 16, 20, yellow[0])

    return img


def draw_duchess_slipper_bath() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    pave = PAL["pavement"]

    # 1. Ground contact shadows under heel, sole, and upturned toe overhang
    fill_ellipse_shadow(img, 8.2, 29.0, 4.3, 1.5, pave[1], pave[0])
    fill_ellipse_shadow(img, 14.0, 29.0, 3.0, 1.1, pave[1], pave[1])
    fill_ellipse_shadow(img, 26.5, 29.0, 12.2, 1.7, pave[1], pave[0])
    fill_ellipse_shadow(img, 38.5, 28.2, 3.2, 1.2, pave[1], pave[1])

    # 2. Slipper bath profile tables: raised heel (left), broad open basin (center), upturned toe (right)
    y_far = {
        4: 4, 5: 3, 6: 2, 7: 2, 8: 2, 9: 2, 10: 3, 11: 3, 12: 4, 13: 4,
        14: 5, 15: 5, 16: 6, 17: 6, 18: 6, 19: 7, 20: 7, 21: 7, 22: 7,
        23: 7, 24: 7, 25: 7, 26: 7, 27: 7, 28: 7, 29: 7, 30: 7, 31: 7,
        32: 7, 33: 7, 34: 7, 35: 7, 36: 7, 37: 7, 38: 7, 39: 6, 40: 6,
        41: 5, 42: 5, 43: 4, 44: 4, 45: 5,
    }
    y_near = {
        4: 6, 5: 8, 6: 9, 7: 10, 8: 11, 9: 11, 10: 12, 11: 12, 12: 13, 13: 13,
        14: 14, 15: 14, 16: 15, 17: 15, 18: 15, 19: 16, 20: 16, 21: 16, 22: 16,
        23: 16, 24: 16, 25: 16, 26: 16, 27: 16, 28: 16, 29: 16, 30: 16, 31: 15,
        32: 15, 33: 15, 34: 14, 35: 14, 36: 14, 37: 13, 38: 13, 39: 12, 40: 11,
        41: 10, 42: 8, 43: 6, 44: 5, 45: 5,
    }
    y_bot = {
        4: 8, 5: 27, 6: 28, 7: 28, 8: 28, 9: 28, 10: 28, 11: 27,
        12: 25, 13: 25, 14: 25, 15: 26, 16: 27, 17: 27, 18: 28, 19: 28,
        20: 28, 21: 28, 22: 28, 23: 28, 24: 28, 25: 28, 26: 28, 27: 28,
        28: 28, 29: 28, 30: 28, 31: 28, 32: 28, 33: 27, 34: 27, 35: 26,
        36: 26, 37: 25, 38: 24, 39: 23, 40: 21, 41: 19, 42: 17, 43: 14,
        44: 11, 45: 8,
    }

    tub_mask = [[False] * w for _ in range(h)]
    for x in range(4, 46):
        for y in range(y_far[x], y_bot[x] + 1):
            # Sculpted ankle waist on left side above the slipper heel block
            if x == 5 and 13 <= y <= 19:
                continue
            tub_mask[y][x] = True

    # 3. Shade porcelain interior basin, rolled rim, raised heel, and upturned toe
    for x in range(4, 46):
        yf = y_far[x]
        yn = y_near[x]
        yb = y_bot[x]
        for y in range(yf, yb + 1):
            if not tub_mask[y][x]:
                continue

            if y == yf + 1 and yn > yf + 1:
                # Far rolled rim highlight
                put(img, x, y, white[6] if x <= 36 else white[5])
            elif yf + 1 < y < yn:
                # Open hollow porcelain basin interior
                if y == yf + 2:
                    # Inner rim crease
                    put(img, x, y, cwhite[1] if x < 15 else cwhite[2])
                else:
                    depth_t = (y - (yf + 2)) / max(1.0, float(yn - (yf + 2)))
                    if x < 14:
                        # Shaded inner wall under raised heel overhang
                        col = cwhite[1] if depth_t > 0.55 else cwhite[2]
                    elif x < 20:
                        col = cwhite[2] if depth_t > 0.6 else cwhite[3]
                    else:
                        # Far-right curved inner wall catching top-left light
                        if depth_t < 0.35:
                            col = white[6] if 24 <= x <= 35 else white[5]
                        elif depth_t < 0.72:
                            col = white[4]
                        else:
                            col = cwhite[3]
                    put(img, x, y, col)
            elif y == yn or (y == yn - 1 and x >= 42):
                # Near rolled porcelain rim gleam
                put(img, x, y, white[6] if x <= 34 or x >= 42 else white[5])
            elif y == yn + 1:
                # Rolled lip underside shadow
                put(img, x, y, cwhite[2] if x < 34 else cwhite[1])
            else:
                # Exterior porcelain body, heel, sole, and upturned toe
                dist_bot = yb - y
                if x <= 11:
                    # Raised heel backrest & sculpted heel pedestal
                    if y == 21 and x >= 6:
                        col = cwhite[2]  # Molded heel seam
                    elif y == 22 and x >= 6:
                        col = white[5]
                    elif x <= 8 and y <= 19:
                        col = white[6]
                    elif dist_bot <= 1:
                        col = cwhite[2]
                    elif x <= 9:
                        col = white[5]
                    else:
                        col = cwhite[3] if y >= 21 else white[4]
                elif x <= 16:
                    # Arch transition
                    col = cwhite[2] if dist_bot <= 2 else (white[5] if y <= 18 else white[4])
                elif x <= 34:
                    # Broad central belly
                    if dist_bot == 1:
                        col = cwhite[2]  # Molded sole trim
                    elif dist_bot == 2:
                        col = cwhite[3]
                    elif y <= yn + 4 and x <= 26:
                        col = white[5]
                    else:
                        col = white[4]
                else:
                    # Upturned toe curving away from top-left light
                    if dist_bot <= 1:
                        col = cwhite[1]
                    elif dist_bot <= 3 or x >= 42:
                        col = cwhite[2] if y > yn + 3 else white[4]
                    elif y <= yn + 3:
                        col = white[5] if x <= 39 else white[4]
                    else:
                        col = cwhite[3]
                put(img, x, y, col)

    # Small metallic bathtub drain inside the open basin
    put(img, 20, 14, steel[2])
    put(img, 21, 14, steel[4])

    # Porcelain outer outline using darkest shade of coolwhite/white ramps
    for y in range(h):
        for x in range(w):
            if not tub_mask[y][x]:
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not tub_mask[ny][nx]:
                    put(img, x, y, white[0] if (x <= 14 and y <= 12) else cwhite[0])
                    break

    # 4. Large blue bow molded in relief onto the near side of the porcelain bath
    bow_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    # Flowing swallowtail ribbon tails (tucked beneath knot)
    left_tail = {
        22: (20, 23),
        23: (19, 23),
        24: (19, 22),
        25: (18, 22),
        26: (18, 21),
    }
    for y, (x0, x1) in left_tail.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 26 and x in (19, 20)):
                bow_pixels[(x, y)] = blue[0]
            elif x == x0 + 1:
                bow_pixels[(x, y)] = blue[4]
            else:
                bow_pixels[(x, y)] = blue[3]
    bow_pixels[(18, 27)] = blue[0]
    bow_pixels[(21, 27)] = blue[0]

    right_tail = {
        22: (26, 29),
        23: (26, 30),
        24: (27, 30),
        25: (27, 31),
        26: (28, 31),
    }
    for y, (x0, x1) in right_tail.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 26 and x in (29, 30)):
                bow_pixels[(x, y)] = blue[0]
            elif x == x0 + 1:
                bow_pixels[(x, y)] = blue[3]
            else:
                bow_pixels[(x, y)] = blue[2]
    bow_pixels[(28, 27)] = blue[0]
    bow_pixels[(31, 27)] = blue[0]

    # Broad left bow loop (x = 15..22, y = 17..23)
    left_loop = {
        17: (16, 20),
        18: (15, 21),
        19: (15, 22),
        20: (15, 22),
        21: (15, 22),
        22: (15, 21),
        23: (16, 20),
    }
    for y, (x0, x1) in left_loop.items():
        for x in range(x0, x1 + 1):
            if y in (17, 23) or x == x0 or (y in (18, 22) and x in (15, 21)):
                bow_pixels[(x, y)] = blue[0]
            elif y == 20 and 17 <= x <= 21:
                bow_pixels[(x, y)] = blue[1] if x >= 18 else blue[2]
            elif y <= 19:
                bow_pixels[(x, y)] = blue[5] if x <= 19 else blue[4]
            else:
                bow_pixels[(x, y)] = blue[4] if x <= 18 else blue[3]

    # Broad right bow loop (x = 27..34, y = 17..23)
    for y, (lx0, lx1) in left_loop.items():
        x0, x1 = 49 - lx1, 49 - lx0
        for x in range(x0, x1 + 1):
            if y in (17, 23) or x == x1 or (y in (18, 22) and x in (28, 34)):
                bow_pixels[(x, y)] = blue[0]
            elif y == 20 and 28 <= x <= 32:
                bow_pixels[(x, y)] = blue[1]
            elif y <= 19:
                bow_pixels[(x, y)] = blue[4] if x <= 31 else blue[3]
            else:
                bow_pixels[(x, y)] = blue[3] if x <= 30 else blue[2]

    # Plump central ribbon knot (x = 22..27, y = 18..22)
    for y in range(18, 23):
        for x in range(22, 28):
            if (x in (22, 27)) and (y in (18, 22)):
                continue
            if y in (18, 22):
                bow_pixels[(x, y)] = blue[0]
            elif x in (22, 27):
                bow_pixels[(x, y)] = blue[1]
            elif y == 19:
                bow_pixels[(x, y)] = blue[5] if x <= 24 else blue[4]
            elif y == 20:
                bow_pixels[(x, y)] = blue[5] if x == 23 else (blue[4] if x <= 25 else blue[3])
            else:
                bow_pixels[(x, y)] = blue[3] if x <= 24 else blue[2]

    # Molded relief shadow on porcelain immediately right/below the bow
    for bx, by in bow_pixels:
        sx, sy = bx + 1, by + 1
        if (sx, sy) not in bow_pixels and 0 <= sx < w and 0 <= sy < h and tub_mask[sy][sx]:
            if sy < y_bot[sx]:
                put(img, sx, sy, cwhite[1])

    # Stamp the molded blue bow
    for (bx, by), col in bow_pixels.items():
        put(img, bx, by, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-fanfold-desk", (48, 32), draw_court_fanfold_desk()),
        ("fa-jesters-drum-seat", (32, 32), draw_jesters_drum_seat()),
        ("fa-duchess-slipper-bath", (48, 32), draw_duchess_slipper_bath()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()