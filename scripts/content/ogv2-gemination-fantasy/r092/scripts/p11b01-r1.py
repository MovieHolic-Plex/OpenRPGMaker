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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {hex_to_rgba(col)[:3] for ramp in PALETTE.values() for col in ramp}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def set_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_sweet_potato_split_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow beneath the low woven reed basket
    for y in range(27, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.8
            dy = (y - 28.2) / 2.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                draw.point((x, y), fill=c("ink", 0) if d2 < 0.58 else c("pavement", 0))

    # 2. Front woven reed basket wall (y=16..28) with horizontal over-under reed weave
    row_spans = {
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (4, 27),
        24: (4, 27),
        25: (5, 26),
        26: (6, 25),
        27: (8, 23),
        28: (10, 21),
    }
    for y, (x0, x1) in row_spans.items():
        next_span = row_spans.get(y + 1)
        for x in range(x0, x1 + 1):
            exposed_bottom = (next_span is None) or (x < next_span[0] or x > next_span[1])
            if x == x0 or x == x1 or exposed_bottom:
                set_px(img, x, y, c("straw", 0))
                continue

            band = (y - 20) // 2
            sub = (y - 20) % 2
            cell = (x + (2 if band % 2 else 0)) % 4
            light_bias = 1 if x < 11 else (0 if x < 20 else -1)

            if cell == 0:
                idx = 2 if (sub == 0 and light_bias >= 0) else 1
                if light_bias == -1 and sub == 1:
                    idx = 0
            else:
                if sub == 0:
                    idx = 3 + light_bias + (1 if cell == 2 and light_bias == 1 else 0)
                else:
                    idx = 2 + light_bias
            set_px(img, x, y, c("straw", max(0, min(5, idx))))

    # 3. 3/4 top-down basket opening cavity and braided reed rim
    rim_pts = set()
    inner_pts = set()
    for y in range(9, 22):
        for x in range(2, 30):
            d_outer = ((x - 15.5) / 13.6) ** 2 + ((y - 15.2) / 5.8) ** 2
            if d_outer <= 1.0:
                rim_pts.add((x, y))
                d_inner = ((x - 15.5) / 11.2) ** 2 + ((y - 15.3) / 3.9) ** 2
                if d_inner <= 1.0:
                    inner_pts.add((x, y))

    for (x, y) in rim_pts:
        if (x, y) in inner_pts:
            if (x * 5 + y * 3) % 7 == 0 and y >= 13:
                set_px(img, x, y, c("straw", 2))
            elif y <= 13 or x >= 20:
                set_px(img, x, y, c("straw", 0))
            else:
                set_px(img, x, y, c("straw", 1))
        else:
            is_outer_edge = any(
                (x + dx, y + dy) not in rim_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            is_inner_edge = any(
                (x + dx, y + dy) in inner_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            exposed_lr = ((x - 1, y) not in rim_pts) or ((x + 1, y) not in rim_pts)
            if is_outer_edge and (exposed_lr or (y <= 15 and (x, y - 1) not in rim_pts)):
                set_px(img, x, y, c("straw", 0))
            elif is_outer_edge and y >= 19:
                set_px(img, x, y, c("straw", 0 if x >= 17 else 1))
            elif is_inner_edge and y <= 18:
                set_px(img, x, y, c("straw", 1 if x < 18 else 0))
            else:
                twist = (x + y) % 3
                base = 4 if (x < 17 and y <= 20) else (3 if x < 23 else 2)
                val = base + (1 if twist == 0 and x < 14 else (-1 if twist == 2 else 0))
                set_px(img, x, y, c("straw", max(1, min(5, val))))

    # Helper to draw horizontal plump roasted purple sweet potato tubers
    def draw_whole_tuber(cx, cy, rx, ry, angle_deg):
        ang = math.radians(angle_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        pts = {}
        for y in range(7, 24):
            for x in range(2, 30):
                ux = (x - cx) * ca + (y - cy) * sa
                uy = -(x - cx) * sa + (y - cy) * ca
                nx = ux / rx
                if abs(nx) > 1.0:
                    continue
                taper = math.sqrt(max(0.0, 1.0 - nx * nx))
                eff_ry = ry * (0.26 + 0.74 * taper)
                if eff_ry <= 0.2:
                    continue
                ny = uy / eff_ry
                if abs(ny) <= 1.0:
                    pts[(x, y)] = (nx, ny)
        for (x, y), (nx, ny) in pts.items():
            if any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                set_px(img, x, y, c("aka", 0))
            else:
                light = -0.35 * nx - 0.75 * ny
                if light > 0.42:
                    col = c("pink", 3)
                elif light > 0.12:
                    col = c("pink", 2)
                elif light > -0.18:
                    col = c("rooftile", 2)
                elif light > -0.45:
                    col = c("pink", 1)
                else:
                    col = c("rooftile", 1)
                if (x * 7 + y * 11) % 19 == 0 and light < 0.22:
                    col = c("aka", 0)
                set_px(img, x, y, col)

    # 4. Two whole purple roasted sweet potatoes lying side-by-side in the back of the basket
    draw_whole_tuber(cx=9.6, cy=13.2, rx=5.9, ry=3.0, angle_deg=-6)
    draw_whole_tuber(cx=21.5, cy=13.4, rx=5.9, ry=3.0, angle_deg=8)

    # Top-left roasted skin highlights strictly inside the tuber outlines
    set_px(img, 7, 12, c("pink", 4))
    set_px(img, 8, 12, c("pink", 3))
    set_px(img, 19, 12, c("pink", 3))
    set_px(img, 20, 12, c("pink", 3))

    # 5. Third sweet potato in front, broken in half showing bright golden flesh over the rim
    draw_whole_tuber(cx=11.4, cy=17.9, rx=6.4, ry=3.2, angle_deg=6)
    draw_whole_tuber(cx=19.8, cy=17.9, rx=6.2, ry=3.1, angle_deg=-7)

    golden_pts = set()
    for y in range(15, 23):
        for x in range(9, 22):
            dl = ((x - 13.3) / 3.9) ** 2 + ((y - 18.4) / 3.4) ** 2
            dr = ((x - 18.6) / 2.6) ** 2 + ((y - 18.3) / 2.8) ** 2
            if dl <= 1.0 or dr <= 1.0:
                if x == 17 and y == 15:
                    continue
                golden_pts.add((x, y))

    for (x, y) in golden_pts:
        is_edge = any(
            (x + dx, y + dy) not in golden_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            if y >= 21 or x <= 10 or x >= 21:
                set_px(img, x, y, c("aka", 0))
            elif y == 20 and (x <= 11 or x >= 20):
                set_px(img, x, y, c("rooftile", 1))
            elif y <= 16:
                set_px(img, x, y, c("aka", 0) if x in (10, 20) else c("orange", 2))
            else:
                set_px(img, x, y, c("orange", 2) if x in (17, 18) else c("rooftile", 1))
        else:
            if x == 17 and 16 <= y <= 19:
                set_px(img, x, y, c("orange", 1) if y <= 17 else c("orange", 2))
            elif y == 20:
                set_px(img, x, y, c("orange", 3))
            else:
                dist_center = math.hypot(x - 13.2, y - 17.8)
                if dist_center < 1.7 or (x == 19 and y == 18):
                    set_px(img, x, y, c("yellow", 5))
                elif dist_center < 2.7 or (x in (18, 19) and y in (17, 18, 19)):
                    set_px(img, x, y, c("yellow", 4) if (x + y) % 3 != 0 else c("yellow", 3))
                else:
                    set_px(img, x, y, c("orange", 4) if (x + y) % 2 == 0 else c("yellow", 3))

    set_px(img, 16, 21, c("aka", 0))
    for x in (7, 8, 9):
        set_px(img, x, 20, c("straw", 4 if x < 9 else 3))
        set_px(img, x, 21, c("straw", 1))
    for x in (21, 22, 23):
        set_px(img, x, 20, c("straw", 2))
        set_px(img, x, 21, c("straw", 0))

    # 6. Asymmetric S-curling steam plume rising from the split golden flesh
    steam_pixels = [
        (14, 14, 6), (15, 14, 2),
        (15, 13, 6), (16, 13, 1),
        (14, 12, 5), (15, 12, 6), (16, 12, 0),
        (13, 11, 5), (14, 11, 3),
        (13, 9, 5), (14, 9, 6), (15, 9, 0),
        (14, 8, 6), (15, 8, 3), (16, 8, 0),
        (14, 7, 4), (15, 7, 1),
        (13, 5, 5), (14, 5, 6), (15, 5, 0),
        (13, 4, 6), (14, 4, 2),
        (14, 3, 4), (15, 3, 0),
        (18, 13, 5), (19, 13, 1),
        (18, 12, 6), (19, 12, 3),
        (19, 10, 4), (20, 10, 0),
    ]
    for sx, sy, sidx in steam_pixels:
        set_px(img, sx, sy, c("white", sidx))

    return img


def draw_ribbon_melon_bundle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under both side-by-side oval melons
    draw.line([(3, 14), (13, 14)], fill=c("ink", 0))
    draw.line([(5, 15), (11, 15)], fill=c("ink", 0))
    set_px(img, 4, 15, c("pavement", 0))
    set_px(img, 12, 15, c("pavement", 0))

    draw.line([(18, 14), (28, 14)], fill=c("ink", 0))
    draw.line([(20, 15), (26, 15)], fill=c("ink", 0))
    set_px(img, 19, 15, c("pavement", 0))
    set_px(img, 27, 15, c("pavement", 0))

    draw.line([(14, 13), (17, 13)], fill=c("ink", 0))
    set_px(img, 15, 14, c("pavement", 0))
    set_px(img, 16, 14, c("pavement", 0))

    # 2. Two yellow oval melons lying side-by-side (Left: x=1..15, Right: x=16..30, y=4..14)
    melon_mask = set()

    def draw_oval_melon(x0, x1, is_right=False):
        cx = (x0 + x1) / 2.0
        cy = 9.0
        rx = (x1 - x0) / 2.0 + 0.35
        ry = 5.25
        pts = {}
        for y in range(4, 15):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    pts[(x, y)] = (nx, ny)
                    melon_mask.add((x, y))

        for (x, y), (nx, ny) in pts.items():
            is_outline = any(
                (x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outline:
                if not is_right and x == x1 and 7 <= y <= 11:
                    set_px(img, x, y, c("yellow", 1))
                else:
                    set_px(img, x, y, c("yellow", 0))
                continue

            ridge_upper = 5.8 + 0.9 * (nx * nx)
            ridge_lower = 11.4 - 0.8 * (nx * nx)
            on_u = abs(y - ridge_upper) < 0.42 and abs(nx) < 0.70
            on_l = abs(y - ridge_lower) < 0.45 and abs(nx) < 0.72

            light = -0.28 * nx - 0.80 * ny - (0.07 if is_right else 0.0)
            if light > 0.38:
                idx = 4 if on_u else 5
            elif light > 0.10:
                idx = 3 if on_u else 4
            elif light > -0.20:
                idx = 2 if on_l else 3
            elif light > -0.48:
                idx = 1 if on_l else 2
            else:
                idx = 1
            set_px(img, x, y, c("yellow", idx))

    draw_oval_melon(1, 15, is_right=False)
    draw_oval_melon(16, 30, is_right=True)

    # 3. Back arc of the green ribbon glimpsed behind the upper cleft between the melons
    for x in range(12, 20):
        if img.getpixel((x, 5))[3] == 0:
            set_px(img, x, 5, c("green", 1))
        if 13 <= x <= 18 and img.getpixel((x, 4))[3] == 0:
            set_px(img, x, 4, c("green", 0))

    # 4. Single 3D-contoured green ribbon wrapped around both yellow oval melons
    ribbon_pts = {}
    for x in range(1, 31):
        if x in (1, 2, 3, 28, 29, 30) or x in (13, 14, 17, 18):
            ry0, ry1 = 7, 9
        elif x in (15, 16):
            ry0, ry1 = 5, 9
        else:
            ry0, ry1 = 8, 10

        for y in range(ry0, ry1 + 1):
            if (x, y) in melon_mask or (13 <= x <= 18):
                ribbon_pts[(x, y)] = (ry0, ry1)

    for (x, y), (ry0, ry1) in ribbon_pts.items():
        touches_air = any(
            img.getpixel((x + dx, y + dy))[3] == 0 and (x + dx, y + dy) not in ribbon_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            if 0 <= x + dx < 32 and 0 <= y + dy < 16
        )
        if touches_air or x in (1, 30):
            set_px(img, x, y, c("green", 0))
        elif x in (15, 16):
            if y == ry1:
                set_px(img, x, y, c("green", 0))
            elif x == 15:
                set_px(img, x, y, c("green", 3 if y <= 7 else 2))
            else:
                set_px(img, x, y, c("green", 2 if y <= 7 else 1))
        else:
            is_far_right = x >= 26
            is_lit = (4 <= x <= 10) or (19 <= x <= 23)
            if y == ry0:
                set_px(img, x, y, c("green", 1 if is_far_right else 2))
            elif y == ry1:
                set_px(img, x, y, c("green", 0 if (is_far_right or x in (13, 14, 17, 18)) else 1))
            else:
                if x in (5, 6, 7):
                    set_px(img, x, y, c("green", 5 if x in (5, 6) else 4))
                elif is_lit:
                    set_px(img, x, y, c("green", 4))
                elif is_far_right:
                    set_px(img, x, y, c("green", 2))
                else:
                    set_px(img, x, y, c("green", 3))

    # 5. Small green bow on top at center (x=11..20, y=0..6)
    bow_pixels = [
        (12, 0, 0), (13, 0, 0),
        (11, 1, 0), (12, 1, 5), (13, 1, 4), (14, 1, 0),
        (11, 2, 0), (12, 2, 4), (13, 2, 1), (14, 2, 3),
        (11, 3, 0), (12, 3, 3), (13, 3, 3), (14, 3, 2),
        (12, 4, 0), (13, 4, 0),
        (15, 2, 0), (16, 2, 0),
        (15, 3, 5), (16, 3, 4),
        (15, 4, 2), (16, 4, 1),
        (18, 0, 0), (19, 0, 0),
        (17, 1, 0), (18, 1, 4), (19, 1, 3), (20, 1, 0),
        (17, 2, 2), (18, 2, 1), (19, 2, 3), (20, 2, 0),
        (17, 3, 2), (18, 3, 3), (19, 3, 2), (20, 3, 0),
        (18, 4, 0), (19, 4, 0),
        (14, 4, 4), (13, 5, 4), (14, 5, 2), (12, 5, 0), (13, 6, 0),
        (17, 4, 3), (17, 5, 2), (18, 5, 3), (19, 5, 0), (18, 6, 0),
    ]
    for bx, by, bidx in bow_pixels:
        set_px(img, bx, by, c("green", bidx))

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-sweet-potato-split-basket", (32, 32), draw_sweet_potato_split_basket()),
        ("fa-market-ribbon-melon-bundle", (32, 16), draw_ribbon_melon_bundle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()