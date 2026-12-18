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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(int(x1), int(x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(int(y1), int(y2) + 1):
        px(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_cave_raft_float_cask():
    """48x32: Two sealed black casks side by side beneath a short plank seat,
    with both round ends and wide binding straps visible at the front."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft stepped ground contact shadow beneath both casks and between them
    for cx in (13.0, 34.0):
        fill_ellipse(img, cx + 0.5, 28.4, 9.2, 2.2, pave[0])
        fill_ellipse(img, cx + 0.3, 28.2, 7.6, 1.6, ink[0])
    draw.rectangle([19, 25, 28, 29], fill=pave[0])
    draw.rectangle([20, 24, 27, 28], fill=ink[0])

    # 2. Swept 3/4 cylindrical bodies for the two sealed black casks
    for cx in (13.0, 34.0):
        cask_map = {}
        steps = 48
        for i in range(steps + 1):
            s = (i / float(steps)) * 0.94
            yc = 8.4 + s * 14.1
            bulge = math.sin(s * math.pi)
            is_front_strap = 0.68 <= s <= 0.91
            rx = 7.5 + 1.15 * bulge + 0.55 * s + (0.65 if is_front_strap else 0.0)
            ry = 5.4 + 0.75 * bulge + 0.45 * s + (0.45 if is_front_strap else 0.0)

            x0 = int(math.floor(cx - rx - 1))
            x1 = int(math.ceil(cx + rx + 1))
            y0 = int(math.floor(yc - ry - 1))
            y1 = int(math.ceil(yc + ry + 1))
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if 0 <= x < w and 0 <= y < h:
                        nx = (x - cx) / rx
                        ny = (y - yc) / ry
                        d2 = nx * nx + ny * ny
                        if d2 <= 1.0:
                            cask_map[(x, y)] = (s, nx, ny, is_front_strap)

        for (x, y), (s, nx, ny, is_front_strap) in cask_map.items():
            on_edge = any(
                (x + dx, y + dy) not in cask_map
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            light = -0.52 * nx - 0.78 * ny
            if is_front_strap:
                # Wide leather/webbing binding strap wrapped around front of cask
                strap_border = s < 0.72 or s > 0.88
                if on_edge or strap_border:
                    px(img, x, y, cha[0] if on_edge else cha[1])
                else:
                    if light > 0.58:
                        col = cha[6]
                    elif light > 0.30:
                        col = cha[5]
                    elif light > 0.0:
                        col = cha[4]
                    elif light > -0.35:
                        col = cha[3]
                    else:
                        col = cha[2]
                    px(img, x, y, col)
            elif 0.07 <= s <= 0.17:
                # Rear iron hoop peeking out behind plank seat
                if on_edge:
                    px(img, x, y, steel[0])
                elif light > 0.50:
                    px(img, x, y, steel[4])
                elif light > 0.15:
                    px(img, x, y, steel[3])
                else:
                    px(img, x, y, steel[1])
            else:
                # Pitched black cask staves
                if on_edge:
                    px(img, x, y, kuro[0])
                else:
                    angle = math.atan2(ny, nx)
                    stave_seam = abs(((angle + math.pi) % 0.52) - 0.26) > 0.21
                    if stave_seam:
                        px(img, x, y, kuro[0] if light < 0.1 else kuro[1])
                    else:
                        if light > 0.68:
                            col = kuro[6]
                        elif light > 0.48:
                            col = kuro[5]
                        elif light > 0.22:
                            col = kuro[4]
                        elif light > -0.05:
                            col = kuro[3]
                        elif light > -0.35:
                            col = kuro[2]
                        else:
                            col = kuro[1]
                        px(img, x, y, col)

    # 3. Wide front horizontal cinch strap + iron buckle bridging between the two casks
    draw.rectangle([20, 16, 27, 23], fill=cha[0])
    draw.rectangle([20, 17, 27, 22], fill=cha[3])
    hline(img, 20, 26, 17, cha[5])
    hline(img, 20, 26, 18, cha[4])
    hline(img, 20, 27, 22, cha[1])
    # Center iron buckle clamping the front binding strap between casks
    draw.rectangle([22, 17, 25, 22], fill=steel[0])
    draw.rectangle([22, 17, 25, 21], fill=steel[3])
    px(img, 22, 17, steel[5])
    px(img, 23, 17, steel[5])
    px(img, 22, 18, steel[4])
    draw.rectangle([23, 18, 24, 20], fill=cha[2])
    px(img, 23, 19, steel[6])  # buckle prong

    # 4. Short transverse plank seat resting atop the twin black casks
    # Cast shadow under front edge of seat onto casks
    for x in range(4, 44):
        if img.getpixel((x, 14))[3] == 255:
            px(img, x, 14, kuro[0])

    # Back plank (y=5..8, x=3..44)
    draw.rectangle([3, 5, 44, 8], fill=wood[0])
    for y in range(6, 9):
        for x in range(4, 44):
            shade = 5 if x < 24 else (4 if x < 37 else 3)
            if y == 6:
                col = cedar[5] if x < 30 else wood[5]
            elif (x + y * 5) % 9 == 0:
                col = wood[shade - 1]
            elif (x * 3 + y) % 11 == 0:
                col = wood[min(6, shade + 1)]
            else:
                col = wood[shade]
            px(img, x, y, col)

    # Plank seam gap at y=9
    hline(img, 3, 44, 9, wood[0])
    for x in (8, 18, 28, 39):
        px(img, x, 9, wood[1])

    # Front plank (y=9..13, x=2..45): top plane y=10..11, front thickness y=12..13
    draw.rectangle([2, 10, 45, 13], fill=wood[0])
    for y in (10, 11):
        for x in range(3, 45):
            shade = 5 if x < 22 else (4 if x < 36 else 3)
            if y == 10 and x < 28:
                col = wood[6]
            elif (x + y * 7) % 8 == 0:
                col = wood[shade - 1]
            else:
                col = wood[shade]
            px(img, x, y, col)
    # Front plank vertical edge thickness (y=12..13)
    for x in range(3, 45):
        px(img, x, 12, wood[3] if x < 24 else wood[2])
        px(img, x, 13, wood[0])
    px(img, 2, 10, wood[0])
    px(img, 45, 10, wood[0])
    # Plank end nails
    for nx in (5, 42):
        px(img, nx, 7, steel[4])
        px(img, nx, 11, steel[4])

    # 5. Wide lashing straps passing over the plank seat into the front cask straps
    for sx in (11, 32):
        # 4px wide strap (sx..sx+3) clamping across seat and down front edge
        for y in range(5, 16):
            px(img, sx, y, cha[0])
            px(img, sx + 3, y, cha[0])
            if y == 5:
                px(img, sx + 1, y, cha[0])
                px(img, sx + 2, y, cha[0])
            elif y <= 11:
                # Top plane of strap across planks
                px(img, sx + 1, y, cha[6] if y < 10 else cha[7])
                px(img, sx + 2, y, cha[5] if y < 10 else cha[6])
                if y == 9:
                    px(img, sx + 1, y, cha[4])
                    px(img, sx + 2, y, cha[3])
            else:
                # Front vertical drop clamping seat to front cask binding band
                px(img, sx + 1, y, cha[4])
                px(img, sx + 2, y, cha[3])
        # Front steel buckle/clamp plate on each front strap (y=12..14)
        draw.rectangle([sx, 12, sx + 3, 14], fill=steel[0])
        px(img, sx + 1, 12, steel[6])
        px(img, sx + 2, 12, steel[4])
        px(img, sx + 1, 13, cha[3])
        px(img, sx + 2, 13, steel[5])
        px(img, sx + 1, 14, steel[2])
        px(img, sx + 2, 14, steel[1])

    # Outer side strap wraps clamping ends of plank seat to outer cask ribs
    for ox, is_left in ((3, True), (43, False)):
        for y in range(12, 19):
            px(img, ox, y, cha[0])
            px(img, ox + (1 if is_left else -1), y, cha[5] if is_left else cha[3])
        px(img, ox + (1 if is_left else -1), 15, steel[5] if is_left else steel[3])

    # 6. Both sealed round front cask ends facing forward (y=16..29)
    for cx in (13.0, 34.0):
        yc = 22.5
        rx_out, ry_out = 8.2, 6.5
        rx_in, ry_in = 5.7, 4.4
        head_mask = set()
        x0 = int(math.floor(cx - rx_out - 1))
        x1 = int(math.ceil(cx + rx_out + 1))
        y0 = int(math.floor(yc - ry_out - 1))
        y1 = int(math.ceil(yc + ry_out + 1))

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx_out
                dy = (y - yc) / ry_out
                if dx * dx + dy * dy <= 1.0:
                    head_mask.add((x, y))

        for (x, y) in head_mask:
            on_outer = any(
                (x + dx, y + dy) not in head_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            nx = (x - cx) / rx_out
            ny = (y - yc) / ry_out
            din2 = ((x - cx) / rx_in) ** 2 + ((y - yc) / ry_in) ** 2

            if on_outer:
                px(img, x, y, kuro[0])
            elif din2 > 1.0:
                # Raised black barrel chime rim at front
                rim_light = -0.60 * nx - 0.75 * ny
                if rim_light > 0.55:
                    col = kuro[6]
                elif rim_light > 0.25:
                    col = kuro[5]
                elif rim_light > -0.10:
                    col = kuro[4]
                elif rim_light > -0.45:
                    col = kuro[2]
                else:
                    col = kuro[1]
                px(img, x, y, col)
            else:
                # Recessed flat sealed cask head
                in_nx = (x - cx) / rx_in
                in_ny = (y - yc) / ry_in
                # Overhanging chime casts inner shadow along upper-left crescent
                if in_nx + in_ny < -0.55 or din2 > 0.84:
                    col = kuro[0] if (in_nx + in_ny < -0.25) else kuro[1]
                else:
                    # Subtle vertical head plank seams + pitched surface sheen
                    ix = int(round(x - cx))
                    if ix in (-3, 0, 3):
                        col = kuro[1]
                    elif in_nx > 0.15 and in_ny > 0.10:
                        col = kuro[3]
                    elif in_nx < -0.10 and in_ny < 0.0:
                        col = kuro[3]
                    else:
                        col = kuro[2]
                px(img, x, y, col)

        # Steel rivets on front chime hoop
        icx = int(cx)
        for rx_p, ry_p, sc in (
            (icx - 6, 19, steel[5]),
            (icx, 17, steel[5]),
            (icx + 6, 20, steel[3]),
            (icx - 6, 25, steel[3]),
            (icx + 5, 26, steel[2]),
        ):
            px(img, rx_p, ry_p, sc)

        # Sealed pitch-ringed bung plug on each round cask end
        bx, by = icx - 2, 22
        draw.rectangle([bx - 1, by - 1, bx + 1, by + 1], fill=kuro[0])
        px(img, bx, by, wood[4])
        px(img, bx + 1, by, wood[2])
        px(img, bx, by + 1, wood[1])
        px(img, bx - 1, by - 1, kuro[4])

    return img


def draw_slumped_shield_pannier():
    """32x32: A deep wicker pannier sits between two battered kite shields,
    with its oval mouth visible from above and the nearer shield's blunt tip touching the ground."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]
    steel = PAL["steel"]
    tile = PAL["tile"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadows (left shield tip, pannier base, nearer shield blunt tip)
    fill_ellipse(img, 6.0, 25.5, 4.2, 1.6, pave[0])
    fill_ellipse(img, 6.0, 25.3, 2.8, 1.0, ink[0])
    fill_ellipse(img, 14.5, 28.0, 7.8, 2.0, pave[0])
    fill_ellipse(img, 14.5, 27.8, 6.2, 1.4, ink[0])
    fill_ellipse(img, 21.2, 29.5, 4.2, 1.4, pave[0])
    fill_ellipse(img, 21.0, 29.3, 2.8, 1.0, ink[0])

    # 2. Far/left battered kite shield leaning behind/left of the pannier
    left_shield_spans = {
        3: (5, 9),
        4: (3, 11),
        5: (2, 12),
        6: (1, 13),
        7: (1, 13),
        8: (3, 13),   # battle notch chipped out of upper-left rim
        9: (2, 13),
        10: (1, 12),
        11: (2, 12),
        12: (2, 12),
        13: (2, 11),
        14: (2, 11),
        15: (3, 11),
        16: (3, 10),
        17: (3, 10),
        18: (3, 10),
        19: (4, 9),
        20: (4, 9),
        21: (4, 9),
        22: (4, 8),
        23: (5, 8),
        24: (5, 8),
        25: (5, 7),
    }
    left_mask = {
        (x, y)
        for y, (x0, x1) in left_shield_spans.items()
        for x in range(x0, x1 + 1)
    }
    for (x, y) in left_mask:
        x0, x1 = left_shield_spans[y]
        on_edge = any(
            (x + dx, y + dy) not in left_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_edge:
            if y == 3 or (y == 4 and x <= 7):
                px(img, x, y, steel[0])
            elif y in (8, 9) and x <= 3:
                px(img, x, y, wood[0])  # raw chipped notch outline
            else:
                px(img, x, y, steel[0])
        elif y == 4 or x == x0 + 1:
            # 3/4 lit steel rim along top and left curve
            if y in (8, 9) and x <= 4:
                px(img, x, y, wood[4])
            elif y < 14:
                px(img, x, y, steel[5] if y <= 6 else steel[4])
            else:
                px(img, x, y, steel[3] if y < 21 else steel[2])
        else:
            # Painted slate-blue kite shield face + cream heraldic bar + battle gash
            if y in (10, 11):
                px(img, x, y, cream[4] if x < 7 else cream[2])
            elif x + y in (18, 19) and 12 <= y <= 16:
                px(img, x, y, wood[3] if x + y == 18 else wood[1])
            else:
                px(img, x, y, tile[4] if (x < 6 and y < 15) else (tile[3] if y < 19 else tile[2]))

    # 3. Deep wicker pannier sitting in the middle (x=7..23, y=5..28)
    pannier_spans = {}
    for y in range(8, 29):
        if y <= 15:
            pannier_spans[y] = (7, 23)
        elif y <= 23:
            pannier_spans[y] = (8, 22)
        elif y <= 26:
            pannier_spans[y] = (8, 21)
        elif y == 27:
            pannier_spans[y] = (9, 20)
        else:
            pannier_spans[y] = (11, 18)

    for y, (x0, x1) in pannier_spans.items():
        width = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28 or (
                y == 27 and x in (9, 10, 19, 20)
            ):
                px(img, x, y, straw[0])
                continue

            u = (x - x0) / float(width)
            if u < 0.28:
                base = 4
            elif u < 0.56:
                base = 3
            elif u < 0.78:
                base = 2
            else:
                base = 1

            # Reinforced braided horizontal bands at mid-body and foot
            if y in (17, 18, 26):
                braid = (x + y) % 2 == 0
                if braid:
                    px(img, x, y, straw[min(5, base + 1)])
                else:
                    px(img, x, y, cedar[max(1, base)])
            else:
                # Crisscross woven wicker reed & stake texture
                phase = (x + (y % 2) * 2) % 3
                if phase == 0:
                    shade = max(0, base - 1)
                elif phase == 1:
                    shade = min(5, base + 1)
                else:
                    shade = base
                if y >= 24:
                    shade = max(1, shade - 1)
                px(img, x, y, straw[shade])

    # Small leather strap loop on upper-left front of pannier
    draw.rectangle([9, 13, 10, 16], fill=cha[0])
    px(img, 9, 13, cha[5])
    px(img, 9, 14, cha[4])
    px(img, 9, 15, cha[2])

    # Oval mouth of the deep wicker pannier clearly visible from above (y=5..12)
    mcx, mcy = 15.0, 8.5
    mrx_out, mry_out = 8.2, 3.6
    mrx_in, mry_in = 5.8, 2.0
    mouth_mask = set()
    for y in range(4, 14):
        for x in range(6, 25):
            if ((x - mcx) / mrx_out) ** 2 + ((y - mcy) / mry_out) ** 2 <= 1.0:
                mouth_mask.add((x, y))

    for (x, y) in mouth_mask:
        on_outer = any(
            (x + dx, y + dy) not in mouth_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        din2 = ((x - mcx) / mrx_in) ** 2 + ((y - mcy) / mry_in) ** 2
        if on_outer:
            px(img, x, y, straw[0])
        elif din2 > 1.0:
            # Thick braided wicker top rim
            nx = (x - mcx) / mrx_out
            ny = (y - mcy) / mry_out
            braid_tick = ((x + y) % 3 == 0)
            if nx < 0.15 and ny < 0.4:
                col = straw[4] if braid_tick else straw[5]
            elif nx < 0.55:
                col = straw[3] if braid_tick else straw[4]
            else:
                col = straw[2] if braid_tick else straw[3]
            px(img, x, y, col)
        else:
            # Deep hollow interior of the open oval mouth
            in_nx = (x - mcx) / mrx_in
            in_ny = (y - mcy) / mry_in
            if din2 > 0.76 and in_ny < 0.2:
                px(img, x, y, straw[0])
            elif in_nx < -0.05 or in_ny < -0.15:
                # Overhanging front-left rim casts deep shadow inside
                px(img, x, y, darkwood[0] if in_nx < -0.35 else darkwood[1])
            else:
                # Back-right interior wicker wall catching angled top-left light
                weave = (x + y) % 2 == 0
                px(img, x, y, wood[3] if weave else straw[1])

    # 4. Nearer battered kite shield slumped on the right, blunt tip touching ground at y=29
    near_shield_spans = {
        9: (23, 26),
        10: (21, 28),
        11: (20, 29),
        12: (18, 30),
        13: (18, 30),
        14: (18, 30),
        15: (18, 29),
        16: (18, 29),
        17: (18, 29),
        18: (18, 27),  # battered dent/notch knocked into right rim
        19: (18, 27),
        20: (18, 28),
        21: (18, 27),
        22: (19, 26),
        23: (19, 26),
        24: (19, 25),
        25: (19, 24),
        26: (19, 24),
        27: (19, 23),
        28: (20, 22),
        29: (20, 22),  # blunt tip touching the ground
    }

    # Cast contact shadow from nearer shield onto right side of wicker pannier
    for y in range(12, 27):
        sx0 = near_shield_spans[y][0]
        if img.getpixel((sx0 - 1, y))[3] == 255:
            px(img, sx0 - 1, y, straw[0])

    near_mask = {
        (x, y)
        for y, (x0, x1) in near_shield_spans.items()
        for x in range(x0, x1 + 1)
    }

    for (x, y) in near_mask:
        x0, x1 = near_shield_spans[y]
        on_edge = any(
            (x + dx, y + dy) not in near_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        # Slanted centerline from top (24.5, 10) to blunt tip (21.0, 29)
        t = (y - 9.0) / 20.0
        cx_line = 24.4 - 3.4 * t

        if on_edge:
            if y in (18, 19) and x == x1:
                px(img, x, y, wood[0])
            else:
                px(img, x, y, steel[0])
        elif y <= 10 or x == x0 + 1:
            # Thick top-left lit steel rim & 3/4 edge thickness
            if y <= 13:
                px(img, x, y, steel[6] if y <= 11 else steel[5])
            elif y <= 22:
                px(img, x, y, steel[4])
            else:
                px(img, x, y, steel[3])
        elif x == x1 - 1 or y >= 27:
            # Shaded right steel rim & reinforced scuffed blunt metal tip touching ground
            if y in (18, 19):
                px(img, x, y, wood[3])
            elif y >= 27:
                px(img, x, y, steel[3] if x <= 21 else steel[2])
            else:
                px(img, x, y, steel[2] if y < 20 else steel[1])
        else:
            # Painted curved kite shield field (weathered slate-blue + cream cross band)
            dx = x - cx_line
            on_cross_v = abs(dx) < 1.1 and y < 25
            on_cross_h = y in (15, 16)
            if on_cross_v or on_cross_h:
                px(img, x, y, cream[5] if dx < 0 else cream[3])
            else:
                if dx < -1.5 and y < 18:
                    col = tile[5]
                elif dx < 0.8 and y < 22:
                    col = tile[4]
                elif dx < 2.2:
                    col = tile[3]
                else:
                    col = tile[2]
                px(img, x, y, col)

    # Raised battered steel boss (umbo) on nearer shield around (23, 15..17)
    draw.rectangle([22, 14, 25, 17], fill=steel[0])
    px(img, 23, 15, steel[6])
    px(img, 24, 15, steel[4])
    px(img, 23, 16, steel[4])
    px(img, 24, 16, steel[2])

    # Deep diagonal battle gashes exposing splintered wood on nearer shield
    for gx, gy, gc in (
        (21, 19, wood[0]),
        (22, 20, wood[0]),
        (23, 21, wood[0]),
        (24, 22, wood[0]),
        (21, 20, wood[5]),
        (22, 21, wood[4]),
        (23, 22, wood[3]),
        (25, 13, wood[0]),
        (26, 14, wood[0]),
        (25, 14, wood[4]),
    ):
        px(img, gx, gy, gc)

    return img


def draw_cave_chalk_saddlebag():
    """32x16: A broad rust-red saddlebag lies open on its side, with three thick white
    chalk blocks wedged under the lifted flap and one projecting over the front seam."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    brick = PAL["brick"]
    cha = PAL["cha"]
    darkwood = PAL["darkwood"]
    white = PAL["white"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under broad lying saddlebag and overhanging chalk block
    hline(img, 3, 28, 14, ink[0])
    px(img, 2, 14, pave[0])
    px(img, 29, 14, pave[0])
    hline(img, 6, 25, 15, pave[0])
    hline(img, 11, 19, 15, ink[0])

    # 2. Side saddle-strap tabs and steel D-rings (left x=1..2, right x=29..30)
    draw.rectangle([1, 8, 2, 10], fill=steel[0])
    px(img, 1, 8, steel[5])
    px(img, 1, 9, steel[4])
    px(img, 2, 9, cha[4])
    draw.rectangle([29, 8, 30, 10], fill=steel[0])
    px(img, 30, 8, steel[3])
    px(img, 30, 9, steel[2])
    px(img, 29, 9, cha[2])

    # 3. Main rust-red leather saddlebag body & side gussets lying on its side
    bag_spans = {
        4: (4, 27),
        5: (3, 28),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (3, 28),
        13: (4, 27),
    }
    for y, (x0, x1) in bag_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 13:
                px(img, x, y, brick[0])
            elif x <= 5:
                # Left rounded leather gusset (lit from top-left)
                if y <= 7 and x <= 4:
                    px(img, x, y, brick[6] if y == 6 else brick[5])
                elif y <= 10:
                    px(img, x, y, brick[4])
                else:
                    px(img, x, y, brick[3])
            elif x >= 26:
                # Right rounded leather gusset (shaded)
                if y <= 8:
                    px(img, x, y, brick[3] if x == 26 else brick[2])
                else:
                    px(img, x, y, brick[1])
            else:
                # Dark open interior cavity of the lying saddlebag
                px(img, x, y, darkwood[0] if y <= 7 else brick[0])

    # 4. Left (#1) and Right (#3) thick white chalk blocks wedged inside under lifted flap
    # Left chalk block (#1): x=6..11, y=5..10 (tucked behind front seam at y=10)
    for y in range(5, 10):
        for x in range(6, 12):
            if x == 6:
                px(img, x, y, white[0] if y >= 8 else white[2])
            elif x == 11:
                px(img, x, y, white[0])
            elif x == 10:
                # Shaded right bevel of left block
                px(img, x, y, white[2] if y == 5 else (white[4] if y <= 7 else white[2]))
            else:
                if y == 5:
                    px(img, x, y, white[3])  # shadow cast by lifted flap
                elif y in (6, 7):
                    px(img, x, y, white[6])  # bright 3/4 top plane
                else:
                    px(img, x, y, white[4])  # vertical front face above seam

    # Right chalk block (#3): x=20..25, y=5..10 (tucked behind front seam at y=10)
    for y in range(5, 10):
        for x in range(20, 26):
            if x == 20:
                px(img, x, y, white[1] if y == 5 else white[3])
            elif x == 25:
                px(img, x, y, white[0])
            elif x == 24:
                # Shaded 3/4 right side face
                px(img, x, y, white[1] if y >= 7 else white[3])
            else:
                if y == 5:
                    px(img, x, y, white[3])  # shadow cast by lifted flap
                elif y in (6, 7):
                    px(img, x, y, white[6] if x <= 22 else white[5])  # 3/4 top plane
                else:
                    px(img, x, y, white[4] if x <= 22 else white[3])  # front face

    # 5. Front seam and lower front leather wall of the open saddlebag (y=10..13)
    # Raised stitched front seam ridge at y=10 across x=4..27
    for x in range(4, 28):
        if x < 16:
            px(img, x, 10, brick[5] if x % 3 != 0 else cha[6])
        else:
            px(img, x, 10, brick[4] if x % 3 != 0 else cha[5])
    # Shaded lower front wall below the front seam (y=11..12)
    for x in range(4, 28):
        px(img, x, 11, brick[3] if x < 15 else brick[2])
        px(img, x, 12, brick[2] if x < 13 else brick[1])
    hline(img, 4, 27, 13, brick[0])

    # Lower steel buckle loops on front bag wall at x=8 and x=23
    for bx in (8, 23):
        px(img, bx, 11, steel[4] if bx < 16 else steel[3])
        px(img, bx, 12, steel[2] if bx < 16 else steel[1])

    # Small chalk dust crumbs on the rust-red front seam
    px(img, 10, 10, white[4])
    px(img, 20, 10, white[3])

    # 6. Center thick white chalk block (#2) wedged under flap and PROJECTING OVER front seam
    # Spans x=12..18, y=5..13 (crosses right over y=10..11 front seam, hanging out to y=13)
    # Cast shadow from projecting block onto rust-red front wall (right & underneath)
    vline(img, 19, 10, 13, brick[0])
    px(img, 18, 13, brick[0])

    for y in range(5, 14):
        for x in range(12, 19):
            if y == 13:
                px(img, x, y, white[0])
            elif x == 12:
                px(img, x, y, white[0] if y >= 9 else white[2])
            elif x == 18:
                px(img, x, y, white[0])
            elif x == 17:
                # 3/4 shaded right side wall of the thick projecting block
                px(img, x, y, white[2] if (6 <= y <= 9) else white[1])
            else:
                # Interior columns x=13..16
                if y == 5:
                    px(img, x, y, white[3])  # tucked under lifted flap shadow
                elif 6 <= y <= 9:
                    # Broad bright 3/4 top plane sloping out over the front seam
                    if y == 6:
                        px(img, x, y, white[5])
                    else:
                        px(img, x, y, white[6] if x <= 15 else white[5])
                else:
                    # Thick 3px vertical front face (y=10..12) jutting past front seam
                    if x == 15 and y == 11:
                        px(img, x, y, white[2])  # subtle chalk chip texture
                    elif x <= 14:
                        px(img, x, y, white[4])
                    else:
                        px(img, x, y, white[3])

    # 7. Lifted rust-red saddlebag flap arched across the top (y=1..6), propping over blocks
    flap_spans = {
        1: (6, 25),
        2: (4, 27),
        3: (3, 28),
        4: (3, 28),
    }
    for y, (x0, x1) in flap_spans.items():
        for x in range(x0, x1 + 1):
            if y == 1 or x == x0 or x == x1 or (y == 2 and x in (4, 5, 26, 27)):
                px(img, x, y, brick[0])
            elif y == 2:
                # Top-left lit leather fold
                px(img, x, y, brick[6] if x < 17 else brick[5])
            elif y == 3:
                # Broad top plane of lifted flap with subtle stitch dots
                if x in (6, 10, 14, 18, 22, 25):
                    px(img, x, y, cha[6] if x < 18 else brick[5])
                else:
                    px(img, x, y, brick[5] if x < 16 else brick[4])
            elif y == 4:
                # Front leather lip of lifted flap arching above the three wedged chalk blocks
                if 6 <= x <= 25:
                    px(img, x, y, brick[1] if x > 18 else brick[2])
                else:
                    px(img, x, y, brick[4] if x < 16 else brick[3])

    # Drooping outer flap corners (x=3..5 and x=26..28 at y=5..6) & dark underside crease
    for x in (4, 5):
        px(img, x, 5, brick[3])
        px(img, x, 6, brick[0])
    for x in (26, 27):
        px(img, x, 5, brick[2])
        px(img, x, 6, brick[0])
    # Underside shadow edge of lifted flap resting directly atop the 3 wedged chalk blocks
    for x in range(6, 26):
        if x in (11, 12, 18, 19):
            px(img, x, 5, brick[0])

    # Two lifted leather buckle straps + bright steel tips on the open flap (x=8, x=23)
    for sx, is_left in ((8, True), (23, False)):
        px(img, sx, 2, cha[5] if is_left else cha[4])
        px(img, sx, 3, cha[6] if is_left else cha[5])
        px(img, sx, 4, steel[6] if is_left else steel[5])
        px(img, sx + 1, 3, cha[1])
        px(img, sx + 1, 4, steel[1])

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-raft-float-cask", 48, 32, draw_cave_raft_float_cask),
        ("fa-slumped-shield-pannier", 32, 32, draw_slumped_shield_pannier),
        ("fa-cave-chalk-saddlebag", 32, 16, draw_cave_chalk_saddlebag),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()