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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, a)


ALLOWED_RGBS = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color, 255))


def clear(img: Image.Image, x: int, y: int) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (0, 0, 0, 0))


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_leash_basket() -> Image.Image:
    """
    fa-lodge-leash-basket (32x32):
    Round woven wicker basket in 3/4 top-down view with a tall braided russet
    leather leash looped over it as a handle, an asymmetric coiled leather leash
    (with its loose clip draping over the front-left rim) and a small gleaming
    brass bell tucked inside on the right.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PALETTE["straw"]
    brick = PALETTE["brick"]
    yellow = PALETTE["yellow"]
    wood = PALETTE["wood"]
    pavement = PALETTE["pavement"]

    # 1. Soft opaque contact shadow underneath the round basket base
    for y in range(25, 31):
        for x in range(5, 28):
            d_outer = ((x - 16.3) / 10.6) ** 2 + ((y - 27.9) / 2.6) ** 2
            d_inner = ((x - 15.8) / 9.2) ** 2 + ((y - 27.5) / 2.0) ** 2
            if d_inner <= 1.0:
                put(img, x, y, pavement[0])
            elif d_outer <= 1.0:
                put(img, x, y, pavement[1])

    # 2. Woven wicker basket bowl (front 3/4 cylinder/tapered round base)
    bowl_spans = {
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (5, 26),
        24: (6, 25),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
        28: (12, 19),
    }
    bowl_mask = set()
    for y, (x0, x1) in bowl_spans.items():
        for x in range(x0, x1 + 1):
            bowl_mask.add((x, y))

    for (x, y) in sorted(bowl_mask):
        is_edge = (
            (x - 1, y) not in bowl_mask
            or (x + 1, y) not in bowl_mask
            or (x, y + 1) not in bowl_mask
        )
        if is_edge:
            put(img, x, y, straw[0])
            continue

        nx = (x - 15.5) / 12.5
        ny = (y - 15.0) / 13.0
        lum = -0.65 * nx - 0.35 * ny
        if lum > 0.20:
            base = 4
        elif lum > -0.12:
            base = 3
        elif lum > -0.45:
            base = 2
        else:
            base = 1

        # Curved 3D horizontal wicker courses with staggered vertical reed stitches
        sag = int(round(2.3 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 13.0) ** 2))))
        yc = y - sag
        band = yc // 2
        in_band_y = yc % 2
        seg_x = (x + (band % 2) * 2) % 4

        if seg_x == 0:
            shade = max(1, base - 1)
        elif in_band_y == 0:
            shade = min(5, base + 1) if nx < 0.35 else base
        else:
            shade = base if y < 26 else max(1, base - 1)

        put(img, x, y, straw[shade])

    # 3. Oval top plane: rolled wicker rim + shadowed interior cavity
    cx_rim, cy_rim = 15.5, 14.5
    rx_out, ry_out = 13.0, 4.8
    rx_in, ry_in = 10.4, 3.1

    rim_outer_mask = set()
    cavity_mask = set()
    for y in range(9, 21):
        for x in range(2, 30):
            do = ((x - cx_rim) / rx_out) ** 2 + ((y - cy_rim) / ry_out) ** 2
            di = ((x - cx_rim) / rx_in) ** 2 + ((y - cy_rim) / ry_in) ** 2
            if do <= 1.0:
                rim_outer_mask.add((x, y))
            if di <= 1.0:
                cavity_mask.add((x, y))

    rim_band_mask = rim_outer_mask - cavity_mask

    # Cast shadow on front bowl immediately under the overhanging rolled front rim
    for x in range(4, 28):
        rim_ys = [y for (rx_x, y) in rim_outer_mask if rx_x == x]
        if rim_ys:
            y_under = max(rim_ys) + 1
            if (x, y_under) in bowl_mask and (x + 1, y_under) in bowl_mask and (x - 1, y_under) in bowl_mask:
                put(img, x, y_under, straw[1] if x < 21 else straw[0])

    def render_rim_pixel(x: int, y: int) -> None:
        outer_border = any(
            (x + dx, y + dy) not in rim_outer_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        inner_border = any(
            (x + dx, y + dy) in cavity_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if outer_border:
            # Front lower overhang uses dark straw[0]/straw[1] to separate rim from wall
            if y >= 18 and 6 <= x <= 19:
                put(img, x, y, straw[1])
            else:
                put(img, x, y, straw[0])
            return
        if inner_border and y <= 14:
            put(img, x, y, straw[0])
            return

        nx = (x - cx_rim) / rx_out
        ny = (y - cy_rim) / ry_out
        lum = -0.55 * nx - 0.45 * ny
        if lum > 0.25:
            s = 5
        elif lum > -0.05:
            s = 4
        elif lum > -0.35:
            s = 3
        else:
            s = 2

        # Diagonal rope twist texture along rolled wicker rim
        twist = (x + y) % 3
        if twist == 0:
            s = min(5, s + 1)
        elif twist == 2:
            s = max(1, s - 1)
        put(img, x, y, straw[s])

    for (x, y) in sorted(rim_band_mask):
        render_rim_pixel(x, y)

    # Dark interior basket cavity lining
    for (x, y) in sorted(cavity_mask):
        if y <= 12:
            put(img, x, y, straw[0])
        elif y == 13 and x < 20:
            put(img, x, y, wood[1])
        else:
            put(img, x, y, straw[1] if x > 18 else wood[1])

    # 4. Asymmetric interior contents:
    # (A) Coiled russet leather leash on the left-center of the interior (x=6..18, y=12..17)
    cx_coil, cy_coil = 12.3, 15.0
    for y in range(12, 18):
        for x in range(6, 19):
            if (x, y) not in cavity_mask:
                continue
            dx = (x - cx_coil) / 6.0
            dy = (y - cy_coil) / 2.7
            r = math.sqrt(dx * dx + dy * dy)
            if r > 1.02:
                continue
            lit = (-0.65 * dx - 0.55 * dy)
            if r >= 0.86:
                put(img, x, y, brick[0])
            elif r >= 0.56:
                # Outer leather coil turn
                if lit > 0.25:
                    put(img, x, y, brick[6])
                elif lit > -0.05:
                    put(img, x, y, brick[5])
                elif lit > -0.35:
                    put(img, x, y, brick[4])
                else:
                    put(img, x, y, brick[2])
            elif r >= 0.41:
                # Dark spiral crevice between leather turns
                put(img, x, y, brick[0] if lit < 0.1 else brick[1])
            elif r >= 0.16:
                # Inner leather coil turn
                if lit > 0.12:
                    put(img, x, y, brick[5])
                elif lit > -0.2:
                    put(img, x, y, brick[4])
                else:
                    put(img, x, y, brick[2])
            else:
                # Center coil hollow
                put(img, x, y, brick[0])

    # (B) Small gleaming brass bell tucked on the right side of the basket interior (x=19..24, y=12..17)
    bell_pixels = {
        # Top brass loop
        (21, 12): yellow[0], (22, 12): yellow[3],
        # Upper bell dome with top-left specular shine
        (20, 13): yellow[0], (21, 13): yellow[5], (22, 13): yellow[4], (23, 13): yellow[0],
        (19, 14): yellow[0], (20, 14): yellow[5], (21, 14): yellow[4], (22, 14): yellow[3], (23, 14): yellow[2], (24, 14): yellow[0],
        # Equatorial raised bell ridge
        (19, 15): yellow[0], (20, 15): yellow[4], (21, 15): yellow[5], (22, 15): yellow[3], (23, 15): yellow[2], (24, 15): yellow[0],
        # Lower hemisphere with dark clapper sound slot
        (19, 16): yellow[0], (20, 16): yellow[3], (21, 16): yellow[0], (22, 16): yellow[0], (23, 16): yellow[1], (24, 16): yellow[0],
        (20, 17): yellow[0], (21, 17): yellow[2], (22, 17): yellow[1], (23, 17): yellow[0],
    }
    for (bx, by), col in bell_pixels.items():
        put(img, bx, by, col)

    # 5. Re-draw the front half of the rolled wicker rim so the coil and bell sit INSIDE the basket
    for (x, y) in sorted(rim_band_mask):
        if y >= 16:
            render_rim_pixel(x, y)

    # 6. Loose end of the coiled leather leash + small brass clip draping over front-left rim (x=8..11)
    leash_tail = {
        (8, 17): brick[0], (9, 17): brick[5], (10, 17): brick[4], (11, 17): brick[0],
        (8, 18): brick[0], (9, 18): brick[6], (10, 18): brick[5], (11, 18): brick[0],
        (8, 19): brick[0], (9, 19): brick[5], (10, 19): brick[4], (11, 19): brick[0],
        (8, 20): brick[0], (9, 20): brick[4], (10, 20): brick[3], (11, 20): brick[0],
        (8, 21): brick[0], (9, 21): brick[3], (10, 21): brick[2], (11, 21): brick[0],
        # Small brass swivel snap hook at end of draping strap
        (8, 22): yellow[0], (9, 22): yellow[5], (10, 22): yellow[3], (11, 22): yellow[0],
        (8, 23): yellow[0], (9, 23): yellow[4], (10, 23): yellow[1], (11, 23): yellow[0],
        (9, 24): yellow[0], (10, 24): yellow[0],
    }
    for (lx, ly), col in leash_tail.items():
        put(img, lx, ly, col)

    # 7. Tall braided russet leather leash handle arching over the basket (y=2..16)
    arch_samples = []
    num_samples = 240
    for i in range(num_samples + 1):
        t = math.pi * i / num_samples
        ax = 15.5 - 10.5 * math.cos(t)
        ay = 14.8 - 11.4 * math.sin(t)
        arch_samples.append((t, ax, ay))

    handle_info = {}
    for y in range(1, 17):
        for x in range(2, 30):
            best_d = 999.0
            best_t = 0.0
            best_side = 0.0
            for (t, ax, ay) in arch_samples:
                d = math.hypot(x - ax, y - ay)
                if d < best_d:
                    best_d = d
                    best_t = t
                    # Radial outward offset relative to arch center (15.5, 14.8)
                    rad_curr = math.hypot(x - 15.5, (y - 14.8) * (10.5 / 11.4))
                    best_side = rad_curr - 10.5
            if best_d <= 1.92 and y <= 15:
                handle_info[(x, y)] = (best_t, best_side)

    # Anchor tabs wrapping onto left and right sides of the basket rim
    for ax_tab in (4, 5, 6):
        handle_info[(ax_tab, 15)] = (0.0, 0.0)
        handle_info[(ax_tab, 16)] = (0.0, 0.0)
    for ax_tab in (25, 26, 27):
        handle_info[(ax_tab, 15)] = (math.pi, 0.0)
        handle_info[(ax_tab, 16)] = (math.pi, 0.0)

    handle_mask = set(handle_info.keys())
    for (x, y) in sorted(handle_mask):
        is_outline = any(
            (x + dx, y + dy) not in handle_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put(img, x, y, brick[0])
        else:
            t, side = handle_info[(x, y)]
            # Alternating 2-strand plait pattern along the braided leather handle
            b_idx = int(round(t * 11.0))
            strand = (b_idx + (1 if side < 0 else 0)) % 2
            on_lit_half = t < 2.05
            if strand == 0:
                if on_lit_half and side >= -0.2:
                    col = brick[6] if t > 0.55 else brick[5]
                elif on_lit_half:
                    col = brick[5]
                else:
                    col = brick[4]
            else:
                col = brick[3] if on_lit_half else brick[2]
            put(img, x, y, col)

    # Brass attachment rivets at left and right handle leather cuffs
    put(img, 5, 15, yellow[5])
    put(img, 5, 14, brick[2])
    put(img, 26, 15, yellow[3])
    put(img, 26, 14, brick[1])

    return img


def draw_berry_boot_jug() -> Image.Image:
    """
    fa-lodge-berry-boot-jug (32x32):
    Cream stoneware boot-shaped pitcher in strict 3/4 top-down view facing left,
    standing on a flat brown stoneware sole with a distinct boot arch and heel,
    the upturned toe pinched into an open pouring spout, a wide open oval cuff on
    top, a loop handle at the back, and red raspberries with green leaves painted
    on its side.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cream = PALETTE["cream"]
    cha = PALETTE["cha"]
    maple = PALETTE["maple"]
    red = PALETTE["red"]
    foliage = PALETTE["foliage"]
    pavement = PALETTE["pavement"]

    # 1. Soft opaque contact shadow under forefoot sole, arch, and heel
    for y in range(25, 31):
        for x in range(3, 27):
            d_fore = ((x - 9.8) / 7.0) ** 2 + ((y - 28.0) / 2.2) ** 2
            d_heel = ((x - 20.8) / 5.4) ** 2 + ((y - 28.0) / 2.2) ** 2
            d_arch = ((x - 15.8) / 4.2) ** 2 + ((y - 28.0) / 1.7) ** 2
            d_min = min(d_fore, d_heel, d_arch)
            if d_min <= 0.68:
                put(img, x, y, pavement[0])
            elif d_min <= 1.0:
                put(img, x, y, pavement[1])

    # 2. Cream stoneware loop handle rising behind the heel/shaft (x=23..30, y=8..22)
    handle_outer = set()
    handle_hole = set()
    for y in range(7, 24):
        for x in range(23, 31):
            do = ((x - 25.8) / 4.4) ** 2 + ((y - 15.0) / 7.0) ** 2
            di = ((x - 25.3) / 1.95) ** 2 + ((y - 15.2) / 3.85) ** 2
            if do <= 1.0:
                handle_outer.add((x, y))
            if di <= 1.0 and x >= 25:
                handle_hole.add((x, y))

    handle_mask = handle_outer - handle_hole
    for (x, y) in sorted(handle_mask):
        is_edge = any(
            (x + dx, y + dy) not in handle_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, cream[0])
        else:
            if y <= 10:
                put(img, x, y, cream[5])
            elif y <= 14:
                put(img, x, y, cream[4])
            elif y <= 18:
                put(img, x, y, cream[3])
            else:
                put(img, x, y, cream[2])

    # 3. Boot profile column table: x -> (y_cream_top, y_cream_bot, y_sole_bot_or_None)
    boot_cols = {
        2: (17, 20, None),
        3: (16, 23, 25),
        4: (16, 24, 26),
        5: (16, 24, 27),
        6: (17, 25, 27),
        7: (18, 25, 28),
        8: (18, 25, 28),
        9: (17, 25, 28),
        10: (17, 25, 28),
        11: (16, 25, 28),
        12: (14, 25, 28),
        13: (9, 25, 28),
        14: (8, 25, 28),
        15: (8, 24, 27),  # Arch step up
        16: (8, 24, 27),  # Arch
        17: (8, 24, 27),  # Arch
        18: (8, 25, 28),  # Heel block front
        19: (8, 25, 28),
        20: (8, 25, 28),
        21: (8, 25, 28),
        22: (8, 25, 28),
        23: (8, 24, 27),
        24: (8, 23, 26),
    }

    # Draw flat dark stoneware sole & blocky boot heel (cha ramp)
    sole_mask = set()
    for x, (_, y_cbot, y_sbot) in boot_cols.items():
        if y_sbot is not None:
            for y in range(y_cbot + 1, y_sbot + 1):
                sole_mask.add((x, y))

    for (x, y) in sorted(sole_mask):
        is_bottom_or_side = (
            (x - 1, y) not in sole_mask
            or (x + 1, y) not in sole_mask
            or (x, y + 1) not in sole_mask
        )
        if is_bottom_or_side:
            put(img, x, y, cha[0])
        else:
            if x <= 9:
                put(img, x, y, cha[5] if y == boot_cols[x][1] + 1 else cha[3])
            elif x <= 14:
                put(img, x, y, cha[4] if y == boot_cols[x][1] + 1 else cha[2])
            elif x <= 17:
                put(img, x, y, cha[2])
            elif x <= 21:
                put(img, x, y, cha[3] if y == boot_cols[x][1] + 1 else cha[2])
            else:
                put(img, x, y, cha[1])

    # 4. Cream stoneware boot body (shaft + ankle + 3/4 instep + toe spout)
    cream_mask = set()
    for x, (y_top, y_cbot, _) in boot_cols.items():
        for y in range(y_top, y_cbot + 1):
            cream_mask.add((x, y))

    for (x, y) in sorted(cream_mask):
        y_top, y_cbot, y_sbot = boot_cols[x]
        # Check exterior outline (excluding top cuff join at y == 8 and bottom sole seam)
        out_left = (x - 1, y) not in cream_mask
        out_right = (x + 1, y) not in cream_mask
        out_up = (x, y - 1) not in cream_mask and y > 8
        out_down = (x, y + 1) not in cream_mask and y_sbot is None

        if out_left or out_right or out_up or out_down:
            put(img, x, y, cream[0])
            continue

        # Subtle glaze shadow right above the brown stoneware sole welt
        if y == y_cbot:
            put(img, x, y, cream[2] if x <= 14 else cream[1])
            continue

        if x <= 12:
            # Forefoot, 3/4 top instep plane, and rounded toe wall
            depth_from_top = y - y_top
            if depth_from_top == 1:
                put(img, x, y, cream[6] if 5 <= x <= 11 else cream[5])
            elif depth_from_top <= 3:
                put(img, x, y, cream[5])
            elif y <= 22:
                put(img, x, y, cream[4])
            else:
                put(img, x, y, cream[3])
        else:
            # Cylindrical vertical boot shaft (x=13..23), lit from top-left
            if x == 13:
                s = 4 if y >= 13 else 5
            elif x in (14, 15):
                s = 6 if (x == 15 and 11 <= y <= 15) else 5
            elif x in (16, 17, 18):
                s = 4
            elif x in (19, 20):
                s = 3
            elif x in (21, 22):
                s = 2
            else:
                s = 1

            # Soften overhang shadow just beneath the flared cuff rim
            if y <= 10:
                s = max(1, s - 1)
            put(img, x, y, cream[s])

    # Seamless stoneware join where the back loop handle meets the right shaft wall (x=24)
    put(img, 24, 9, cream[3])
    put(img, 24, 10, cream[3])
    put(img, 24, 20, cream[2])
    put(img, 24, 21, cream[2])

    # Sculpt the 3/4 open toe pouring spout trough at the upturned boot tip (x=2..6, y=16..20)
    spout_pixels = {
        (3, 16): cream[0], (4, 16): cream[0], (5, 16): cream[0],
        # Open dark hollow pouring channel visible from 3/4 top-down
        (2, 17): cream[0], (3, 17): cream[1], (4, 17): cream[0], (5, 17): cream[1], (6, 17): cream[0],
        # Crisp bright ceramic front lip of the pouring toe spout
        (2, 18): cream[0], (3, 18): cream[6], (4, 18): cream[6], (5, 18): cream[5], (6, 18): cream[5],
        (2, 19): cream[0], (3, 19): cream[5], (4, 19): cream[5],
        (2, 20): cream[0],
    }
    for (sx, sy), col in spout_pixels.items():
        put(img, sx, sy, col)

    # 5. Hand-painted red raspberries & crisp green leaves on the cream shaft side
    berry_art = {
        # Green raspberry stems, crowns/calyxes, and serrated leaves
        (17, 13): foliage[5], (18, 13): foliage[4], (19, 13): foliage[3], (21, 13): foliage[3],
        (16, 14): foliage[4], (18, 14): foliage[3], (20, 14): foliage[4], (21, 14): foliage[2],
        (17, 15): foliage[3],
        (14, 16): foliage[5], (15, 16): foliage[4],
        (15, 17): foliage[4], (16, 17): foliage[3], (17, 17): foliage[2],

        # Raspberry 1 (front-left ankle/shaft, bumpy drupelet cluster)
        (14, 18): red[3],   (15, 18): red[5],   (16, 18): maple[3], (17, 18): maple[2],
        (14, 19): red[4],   (15, 19): maple[3], (16, 19): red[4],   (17, 19): maple[1],
        (14, 20): maple[3], (15, 20): red[4],   (16, 20): maple[2], (17, 20): maple[1],
        (14, 21): maple[2], (15, 21): maple[3], (16, 21): maple[2], (17, 21): maple[1],
        (15, 22): maple[2], (16, 22): maple[1],

        # Raspberry 2 (mid-right shaft, shaded around cylinder curve)
        (19, 15): red[3],   (20, 15): red[4],   (21, 15): maple[3], (22, 15): maple[1],
        (19, 16): red[4],   (20, 16): maple[2], (21, 16): red[3],   (22, 16): maple[1],
        (19, 17): maple[3], (20, 17): red[3],   (21, 17): maple[2], (22, 17): maple[1],
        (19, 18): maple[2], (20, 18): maple[3], (21, 18): maple[1],
        (20, 19): maple[1], (21, 19): maple[1],
    }
    for (bx, by), col in berry_art.items():
        put(img, bx, by, col)

    # 6. Wide open 3/4 oval cuff at top of boot shaft (x=11..25, y=2..10)
    cx_cuff, cy_cuff = 18.0, 6.0
    rx_co, ry_co = 7.2, 3.8
    rx_ci, ry_ci = 5.0, 2.0

    cuff_outer = set()
    cuff_inner = set()
    for y in range(2, 11):
        for x in range(10, 27):
            do = ((x - cx_cuff) / rx_co) ** 2 + ((y - cy_cuff) / ry_co) ** 2
            di = ((x - cx_cuff) / rx_ci) ** 2 + ((y - cy_cuff) / ry_ci) ** 2
            if do <= 1.0:
                cuff_outer.add((x, y))
            if di <= 1.0:
                cuff_inner.add((x, y))

    cuff_rim = cuff_outer - cuff_inner
    for (x, y) in sorted(cuff_rim):
        is_outer = any(
            (x + dx, y + dy) not in cuff_outer
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_inner = any(
            (x + dx, y + dy) in cuff_inner
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            if y >= 9 and 14 <= x <= 20:
                put(img, x, y, cream[1])
            else:
                put(img, x, y, cream[0])
        elif is_inner and y <= 5:
            put(img, x, y, cream[0])
        else:
            nx = (x - cx_cuff) / rx_co
            ny = (y - cy_cuff) / ry_co
            lum = -0.6 * nx - 0.4 * ny
            if lum > 0.22:
                put(img, x, y, cream[6])
            elif lum > -0.08:
                put(img, x, y, cream[5])
            elif lum > -0.35:
                put(img, x, y, cream[4])
            else:
                put(img, x, y, cream[3])

    # Reverse-lit hollow ceramic throat inside the wide open boot cuff
    for (x, y) in sorted(cuff_inner):
        if y <= 4 or x <= 14:
            put(img, x, y, cream[0])
        elif x <= 17:
            put(img, x, y, cream[1])
        elif x <= 20:
            put(img, x, y, cream[2])
        else:
            put(img, x, y, cream[3] if y >= 6 else cream[2])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-lodge-leash-basket": draw_leash_basket(),
        "fa-lodge-berry-boot-jug": draw_berry_boot_jug(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()