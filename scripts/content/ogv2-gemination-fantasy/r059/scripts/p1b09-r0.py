import sys
import os
import math
import random
from pathlib import Path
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


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def apply_mask_with_outline(img, mask, color_grid, outline_color):
    h = len(mask)
    w = len(mask[0])
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                px(img, x, y, outline_color)
            else:
                px(img, x, y, color_grid[y][x])


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_ships_bottle_press():
    """
    32x48 px: A green rum bottle stands in the open fork of an oak floor press,
    beneath a broad brass lever that projects sideways over the blue front brace.
    """
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    green = PAL["green"]
    blue = PAL["blue"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow on floor
    draw.ellipse([2, 42, 28, 46], fill=pave[1])
    draw.ellipse([4, 43, 26, 45], fill=pave[0])
    px(img, 2, 42, (0, 0, 0, 0))
    px(img, 28, 42, (0, 0, 0, 0))

    # 2. Oak floor press base platform (3/4 top-down bed with open recessed center)
    fill_rect(img, 3, 32, 26, 41, wood[0])
    # Top plane of oak floor bed (y=33..38)
    fill_rect(img, 4, 33, 25, 38, wood[4])
    fill_rect(img, 4, 33, 15, 35, wood[5])
    fill_rect(img, 4, 33, 9, 34, wood[6])
    # Plank grain seams on base top plane
    for x in range(4, 26):
        px(img, x, 35, wood[3] if x < 18 else wood[2])
    fill_rect(img, 20, 34, 25, 38, wood[3])
    # Shaded seat under the bottle
    fill_rect(img, 10, 36, 19, 38, wood[2])
    fill_rect(img, 11, 37, 18, 38, wood[1])

    # 3. Left & Right Oak Uprights
    # Left upright post (x=3..8, y=6..36)
    fill_rect(img, 3, 6, 8, 36, wood[0])
    fill_rect(img, 4, 7, 7, 8, wood[6])    # 3/4 top cap
    fill_rect(img, 4, 9, 4, 35, wood[5])   # lit left bevel
    fill_rect(img, 5, 9, 6, 35, wood[4])   # front oak face
    fill_rect(img, 7, 9, 7, 35, wood[2])   # shaded inner right face
    for gy in (13, 18, 25, 30):
        px(img, 5, gy, wood[3])
        px(img, 6, gy + 1, wood[3])

    # Right guide/catch upright post (x=21..26, y=15..36) beneath projecting lever
    fill_rect(img, 21, 15, 26, 36, wood[0])
    fill_rect(img, 22, 16, 25, 17, wood[5])  # 3/4 top cap under lever
    px(img, 22, 16, wood[6])
    fill_rect(img, 22, 18, 22, 35, wood[4])
    fill_rect(img, 23, 18, 24, 35, wood[3])
    fill_rect(img, 25, 18, 25, 35, wood[1])
    for gy in (20, 26, 31):
        px(img, 23, gy, wood[2])
        px(img, 24, gy + 1, wood[2])

    # Rear oak cross-yoke behind bottle neck/shoulders (x=8..21, y=19..24)
    fill_rect(img, 8, 19, 21, 24, wood[0])
    fill_rect(img, 8, 20, 21, 21, wood[5])
    fill_rect(img, 16, 20, 21, 21, wood[4])
    fill_rect(img, 8, 22, 21, 23, wood[2])

    # 4. Green Rum Bottle standing upright in the open center fork (x=10..19, y=14..38)
    # Cork stopper at top (x=13..16, y=14..16)
    fill_rect(img, 13, 14, 16, 16, cedar[0])
    px(img, 14, 14, cedar[5])
    px(img, 15, 14, cedar[4])
    px(img, 14, 15, cedar[4])
    px(img, 15, 15, cedar[3])

    # Bottle silhouette mask
    b_mask = [[False] * w for _ in range(h)]
    b_col = [[green[2]] * w for _ in range(h)]
    row_spans = {
        16: (12, 17),
        17: (12, 17),
        18: (13, 16),
        19: (13, 16),
        20: (13, 16),
        21: (13, 16),
        22: (12, 17),
        23: (11, 18),
        24: (10, 19),
    }
    for y in range(25, 38):
        row_spans[y] = (10, 19)
    row_spans[38] = (11, 18)

    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            b_mask[y][x] = True
            # Cylindrical glass shading + top-left shoulder highlight
            rel = (x - x0) / max(1.0, float(x1 - x0))
            if y == 17:
                c = green[4] if rel < 0.55 else green[2]
            elif y <= 21:
                c = green[4] if x == 14 else green[2]
            elif y <= 25:
                if rel < 0.35:
                    c = green[5] if (x in (12, 13) and y in (23, 24)) else green[4]
                elif rel < 0.65:
                    c = green[3]
                else:
                    c = green[1]
            else:
                if x == 11:
                    c = green[3]
                elif x == 12 and y <= 34:
                    c = green[5] if y <= 26 else green[4]
                elif x in (13, 14):
                    c = green[3] if y <= 29 else green[2]
                elif x == 15:
                    c = green[2]
                elif x in (16, 17):
                    c = green[3] if (y in (35, 36) and x == 16) else green[1]
                else:
                    c = green[1]
                if y == 37 and x in (13, 14, 15):
                    c = green[3]
            b_col[y][x] = c

    apply_mask_with_outline(img, b_mask, b_col, green[0])
    # Extra crisp highlight on glass lip & shoulder
    px(img, 13, 17, green[5])
    px(img, 12, 24, green[5])
    px(img, 13, 24, green[5])
    px(img, 12, 25, green[5])

    # 5. Forward-projecting Oak Open-Fork Prongs wrapping around left & right of bottle
    # Left fork prong (x=6..10, y=21..27)
    fill_rect(img, 6, 21, 10, 27, wood[0])
    fill_rect(img, 7, 22, 9, 23, wood[5])
    px(img, 7, 22, wood[6])
    px(img, 8, 22, wood[6])
    fill_rect(img, 7, 24, 9, 26, wood[4])
    px(img, 9, 25, wood[3])
    px(img, 9, 26, wood[3])

    # Right fork prong (x=19..23, y=21..27)
    fill_rect(img, 19, 21, 23, 27, wood[0])
    fill_rect(img, 20, 22, 22, 23, wood[5])
    px(img, 22, 23, wood[4])
    fill_rect(img, 20, 24, 22, 26, wood[3])
    fill_rect(img, 22, 24, 22, 26, wood[2])

    # 6. Blue Front Brace spanning across the front legs & lower apron (x=2..27, y=28..44)
    brace_mask = [[False] * w for _ in range(h)]
    brace_col = [[blue[2]] * w for _ in range(h)]
    for y in range(28, 45):
        for x in range(2, 28):
            in_left_wing = (2 <= x <= 9 and 29 <= y <= 44)
            in_right_wing = (20 <= x <= 27 and 28 <= y <= 44)
            in_cross_beam = (8 <= x <= 21 and 38 <= y <= 44)
            if in_left_wing or in_right_wing or in_cross_beam:
                # Trim outer corners for sturdy chamfered bracket shape
                if (x == 2 and y in (29, 44)) or (x == 27 and y in (28, 44)):
                    continue
                brace_mask[y][x] = True

    for y in range(28, 45):
        for x in range(2, 28):
            if not brace_mask[y][x]:
                continue
            # 3/4 Top planes of left bracket, right bracket, and center front brace
            is_top_plane = (
                (3 <= x <= 8 and y in (30, 31))
                or (21 <= x <= 26 and y in (29, 30))
                or (9 <= x <= 20 and y in (39, 40))
            )
            if is_top_plane:
                brace_col[y][x] = blue[5] if (x <= 14 and y in (29, 30, 39)) else blue[4]
            else:
                if x <= 8:
                    brace_col[y][x] = blue[4] if x == 3 else (blue[3] if y <= 40 else blue[2])
                elif x <= 20:
                    brace_col[y][x] = blue[3] if y <= 41 else blue[2]
                else:
                    brace_col[y][x] = blue[3] if (x <= 22 and y <= 38) else (blue[2] if x <= 24 else blue[1])
                if y == 43:
                    brace_col[y][x] = blue[1]

    apply_mask_with_outline(img, brace_mask, brace_col, blue[0])

    # Steel rivets on the blue front brace
    for rx, ry in ((5, 33), (5, 41), (9, 41), (20, 41), (24, 32), (24, 41)):
        px(img, rx, ry, steel[5])
        px(img, rx, ry + 1, blue[1])

    # 7. Broad Brass Lever & Plunger projecting sideways over the blue front brace
    # Vertical brass corking plunger above bottle cork (x=12..17, y=10..14)
    fill_rect(img, 13, 10, 16, 13, yellow[0])
    fill_rect(img, 12, 12, 17, 14, yellow[0])
    px(img, 14, 11, yellow[4])
    px(img, 15, 11, yellow[2])
    px(img, 13, 13, yellow[5])
    px(img, 14, 13, yellow[4])
    px(img, 15, 13, yellow[3])
    px(img, 16, 13, yellow[2])

    # Left brass pivot saddle on top of left oak post (x=3..8, y=4..11)
    fill_rect(img, 3, 4, 8, 11, yellow[0])
    fill_rect(img, 4, 5, 7, 10, yellow[3])
    fill_rect(img, 4, 5, 6, 6, yellow[5])

    # Broad brass lever sweeping from x=1 to x=30 (projecting sideways out right)
    lever_mask = [[False] * w for _ in range(h)]
    lever_col = [[yellow[3]] * w for _ in range(h)]
    for x in range(1, 31):
        y_top = int(round(3.4 + 0.21 * x))
        # Broaden into a wide paddle handle as it projects sideways (x >= 20)
        extra = 1 if x >= 19 else 0
        if x >= 24:
            extra = 2
        y_bot = y_top + 6 + extra
        if x in (1, 30):
            y_top += 1
            y_bot -= 1
        for y in range(y_top, y_bot + 1):
            lever_mask[y][x] = True
            dy = y - y_top
            top_plane_h = 3 + (1 if x >= 21 else 0)
            if dy <= top_plane_h:
                if dy == 1 and x <= 25:
                    lever_col[y][x] = yellow[5]
                else:
                    lever_col[y][x] = yellow[5] if x <= 11 else yellow[4]
            else:
                if dy == y_bot - y_top - 1:
                    lever_col[y][x] = yellow[2] if x <= 18 else yellow[1]
                else:
                    lever_col[y][x] = yellow[3] if x <= 23 else yellow[2]

    apply_mask_with_outline(img, lever_mask, lever_col, yellow[0])

    # Pivot pin detail on left end of brass lever
    px(img, 5, 7, steel[5])
    px(img, 6, 7, steel[3])
    px(img, 5, 8, steel[2])
    px(img, 6, 8, steel[0])

    return img


def _quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
    return x, y


def _render_curved_pod(img, p0, p1, p2, base_r, cha, y_clip_max=99):
    w, h = img.size
    samples = []
    steps = 80
    for i in range(steps + 1):
        t = i / float(steps)
        sx, sy = _quad_bezier(p0, p1, p2, t)
        # Plump tamarind pod radius with 3 gentle seed-segment bulges
        taper = 1.0 - 0.24 * (t ** 3.2) - 0.12 * ((1.0 - t) ** 4.0)
        bulge = 0.28 * math.sin(t * 3.0 * math.pi + 0.3)
        r = max(1.8, base_r * taper + bulge)
        samples.append((t, sx, sy, r))

    mask = [[False] * w for _ in range(h)]
    col = [[cha[3]] * w for _ in range(h)]
    meta = [[None] * w for _ in range(h)]

    for y in range(h):
        if y > y_clip_max:
            continue
        for x in range(w):
            best_norm = 999.0
            best_info = None
            for t, sx, sy, r in samples:
                dx = x - sx
                dy = y - sy
                d = math.hypot(dx, dy)
                norm = d / r
                if norm < best_norm:
                    best_norm = norm
                    best_info = (t, dx, dy, d, r)
            if best_norm <= 1.0:
                t, dx, dy, d, r = best_info
                mask[y][x] = True
                meta[y][x] = (t, dx, dy, d, r)
                nx = dx / r
                ny = dy / r
                nz = math.sqrt(max(0.0, 1.0 - min(1.0, best_norm * best_norm)))
                # Top-left directional light
                light = -0.58 * nx - 0.62 * ny + 0.52 * nz
                if light > 0.66:
                    c = cha[7]
                elif light > 0.44:
                    c = cha[6]
                elif light > 0.20:
                    c = cha[5]
                elif light > -0.04:
                    c = cha[4]
                elif light > -0.28:
                    c = cha[3]
                elif light > -0.50:
                    c = cha[2]
                else:
                    c = cha[1]
                col[y][x] = c

    apply_mask_with_outline(img, mask, col, cha[0])
    return mask, meta


def draw_tamarind_cargo_hamper():
    """
    32x32 px: Three fat curved brown pods protrude from a squat red wicker hamper,
    with one split pod hooked over the low front rim to show its dark seeds.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    aka = PAL["aka"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    darkwood = PAL["darkwood"]
    pave = PAL["pavement"]

    # 1. Opaque floor contact shadow
    draw.ellipse([4, 27, 27, 30], fill=pave[1])
    draw.ellipse([6, 28, 25, 30], fill=pave[0])

    # 2. Back rim and dark interior of squat red wicker hamper (3/4 open top ellipse)
    back_mask = [[False] * w for _ in range(h)]
    back_col = [[red[0]] * w for _ in range(h)]
    cx, cy = 15.5, 15.3
    for y in range(10, 21):
        for x in range(3, 29):
            val = ((x - cx) / 12.6) ** 2 + ((y - cy) / 4.2) ** 2
            if val <= 1.0:
                back_mask[y][x] = True
                inner = ((x - cx) / 10.4) ** 2 + ((y - (cy + 0.4)) / 2.9) ** 2
                if inner <= 1.0:
                    back_col[y][x] = aka[0] if y >= 15 else red[0]
                else:
                    # Braided back rim
                    twist = (x + y) % 3
                    if x < 14:
                        back_col[y][x] = red[4] if twist == 0 else red[3]
                    else:
                        back_col[y][x] = red[3] if twist == 0 else red[2]
    apply_mask_with_outline(img, back_mask, back_col, red[0])

    # Subtle packing straw wisps inside hamper corners
    for sx, sy, sc in ((7, 15, straw[3]), (8, 15, straw[4]), (23, 15, straw[2]), (24, 15, straw[3])):
        px(img, sx, sy, sc)

    # 3. Back two fat curved brown tamarind pods protruding upward from inside hamper
    # Pod 1: Fat curved pod arching high up and hooking left
    _render_curved_pod(
        img,
        p0=(11.6, 17.0),
        p1=(8.8, 2.2),
        p2=(3.8, 6.2),
        base_r=3.25,
        cha=cha,
        y_clip_max=19,
    )
    px(img, 2, 7, cha[0])  # tiny pod tip stem

    # Pod 2: Fat curved pod arching high up and hooking right
    _render_curved_pod(
        img,
        p0=(19.0, 17.0),
        p1=(20.6, 0.8),
        p2=(27.2, 6.2),
        base_r=3.3,
        cha=cha,
        y_clip_max=19,
    )
    px(img, 29, 7, cha[0])  # tiny pod tip stem

    # 4. Squat Red Wicker Hamper Front Wall, Side Loop Handles & Low Front Rim
    # Side wicker handles
    for hx, hy, hc in (
        (1, 19, red[0]), (1, 20, red[0]), (1, 21, red[0]), (2, 18, red[0]), (2, 22, red[0]),
        (2, 19, red[5]), (2, 20, red[4]), (2, 21, red[3]), (3, 19, red[0]), (3, 21, red[0]),
        (30, 19, red[0]), (30, 20, red[0]), (30, 21, red[0]), (29, 18, red[0]), (29, 22, red[0]),
        (29, 19, red[3]), (29, 20, red[2]), (29, 21, red[1]), (28, 19, red[0]), (28, 21, red[0]),
    ):
        px(img, hx, hy, hc)

    body_mask = [[False] * w for _ in range(h)]
    body_col = [[red[3]] * w for _ in range(h)]
    for x in range(3, 29):
        # Curved 3/4 low front rim arc
        dx_n = (x - 15.5) / 12.6
        rim_top = int(round(14.8 + 2.6 * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
        # Taper squat basket sides slightly near bottom
        taper = max(0, int(round(abs(x - 15.5) - 10.2)))
        bot_y = 28 - (1 if abs(x - 15.5) > 10.8 else 0) - (1 if abs(x - 15.5) > 11.8 else 0)
        for y in range(rim_top, bot_y + 1):
            if y < 15 and (7 <= x <= 24):
                continue
            body_mask[y][x] = True
            dy_rim = y - rim_top
            # Low braided front rim (top 3px of front wall)
            if dy_rim <= 2:
                braid = (x + y) % 3
                if x < 12:
                    body_col[y][x] = red[5] if (braid != 0 and dy_rim == 1) else red[4]
                elif x < 21:
                    body_col[y][x] = red[4] if braid != 0 else red[3]
                else:
                    body_col[y][x] = red[3] if braid == 1 else red[2]
                if dy_rim == 2 and braid == 0:
                    body_col[y][x] = red[1]
            elif y >= bot_y - 1:
                # Braided bottom foot ring
                body_col[y][x] = red[3] if (x < 16 and x % 2 == 0) else (red[2] if x < 22 else red[1])
            else:
                # Woven red wicker checkerboard plaiting
                row_band = (y - 18) // 2
                phase = (x + row_band * 2) % 4
                is_gap = (phase == 0) or ((y - 18) % 2 == 1 and phase == 2)
                if x < 10:
                    c = red[2] if is_gap else (red[5] if phase == 1 else red[4])
                elif x < 19:
                    c = red[1] if is_gap else (red[4] if phase == 1 else red[3])
                elif x < 24:
                    c = red[1] if is_gap else (red[3] if phase == 1 else red[2])
                else:
                    c = red[0] if is_gap else (red[2] if phase == 1 else red[1])
                body_col[y][x] = c

    apply_mask_with_outline(img, body_mask, body_col, red[0])
    # Highlight braided front rim top edge inside outline so the low rim pops
    for x in range(5, 27):
        dx_n = (x - 15.5) / 12.6
        rim_top = int(round(14.8 + 2.6 * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
        px(img, x, rim_top + 1, red[5] if (x < 18 and x % 3 != 0) else red[4] if x < 22 else red[3])

    # Cast shadow on front wicker below the hooked pod
    for sx in range(13, 23):
        for sy in range(23, 26):
            if body_mask[sy][sx]:
                px(img, sx, sy, red[0] if sy == 24 else red[1])

    # 5. Third Fat Curved Pod: Split open and hooked over the low front rim
    p3_mask, p3_meta = _render_curved_pod(
        img,
        p0=(11.8, 15.0),
        p1=(17.8, 14.5),
        p2=(20.6, 23.2),
        base_r=3.25,
        cha=cha,
    )

    # Carve split cavity along the front curve of Pod 3 to expose fibrous pulp & dark seeds
    for y in range(13, 26):
        for x in range(11, 24):
            info = p3_meta[y][x]
            if info is None:
                continue
            t, dx, dy, d, r = info
            if 0.20 <= t <= 0.88:
                # Offset split slightly toward the upper-front face of the hooked pod
                split_d = math.hypot(dx - 0.25, dy + 0.15)
                if split_d <= 1.35:
                    px(img, x, y, cream[3] if (x + y) % 2 == 0 else cha[6])
                elif split_d <= 2.05:
                    # Cracked pale inner shell rim
                    is_border = any(
                        not p3_mask[y + oy][x + ox]
                        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if 0 <= x + ox < w and 0 <= y + oy < h
                    )
                    if not is_border:
                        px(img, x, y, cream[4] if dy < 0 else cha[5])

    # Place 3 distinct glossy dark tamarind seeds separated by pale inner pulp
    seeds = [
        # Seed 1 (upper-left of split)
        ([(14, 16), (15, 16), (14, 17), (15, 17)], (14, 16)),
        # Seed 2 (middle of split)
        ([(17, 17), (18, 17), (17, 18), (18, 18), (17, 19)], (17, 17)),
        # Seed 3 (lower-right of split)
        ([(19, 20), (20, 20), (19, 21), (20, 21)], (19, 20)),
    ]
    # Ensure clean pale pulp collar around seeds first
    for coords, _ in seeds:
        for sx, sy in coords:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = sx + ox, sy + oy
                if p3_meta[ny][nx] is not None:
                    is_edge = any(
                        not p3_mask[ny + ey][nx + ex]
                        for ex, ey in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    )
                    if not is_edge:
                        px(img, nx, ny, cream[3])

    for coords, glint in seeds:
        for sx, sy in coords:
            px(img, sx, sy, darkwood[0] if (sx + sy) % 2 == 0 else darkwood[1])
        px(img, glint[0], glint[1], cream[5])

    return img


def draw_scallop_sailing_sledge():
    """
    48x32 px: A single pink scallop shell stands upright as a sail over a flat
    driftwood sled, with its fan ribs facing forward and two blunt runners resting on sand.
    """
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cream = PAL["cream"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    pink = PAL["pink"]
    pave = PAL["pavement"]

    # 1. Rippled Beach Sand Patch & Opaque Contact Shadow underneath
    sand_mask = [[False] * w for _ in range(h)]
    sand_col = [[cream[3]] * w for _ in range(h)]
    for y in range(20, 31):
        for x in range(2, 46):
            # Organic double-swelled beach sand bed under the sled and runners
            swell = 0.7 * math.sin((x - 5) * 0.28) + 0.5 * math.cos((x + 2) * 0.17)
            cx_n = (x - 23.5) / 21.8
            ry = 4.6 + 0.55 * swell
            cy_s = 25.4 + 0.35 * math.sin(x * 0.22)
            if (cx_n ** 2) + (((y - cy_s) / ry) ** 2) <= 1.0:
                sand_mask[y][x] = True

    # Soft ground contact shadow under the sand patch bottom edge
    for x in range(6, 42):
        for y in range(28, 31):
            if not sand_mask[y][x] and y > 0 and sand_mask[y - 1][x]:
                px(img, x, y, pave[0] if 10 <= x <= 37 else pave[1])

    for y in range(20, 31):
        for x in range(2, 46):
            if not sand_mask[y][x]:
                continue
            # Sand ripples + soft dark contact shadow directly under sled & runners
            under_sled = (8 <= x <= 39 and 21 <= y <= 24)
            under_left_runner = (7 <= x <= 16 and 22 <= y <= 28)
            under_right_runner = (28 <= x <= 37 and 22 <= y <= 28)
            bow_wave = (6 <= x <= 12 and y == 28) or (27 <= x <= 33 and y == 28)

            if bow_wave:
                c = cream[5] if x % 2 == 0 else cream[6]
            elif under_left_runner or under_right_runner:
                c = cream[1] if y <= 27 else cream[2]
            elif under_sled:
                c = cream[1] if 11 <= x <= 36 else cream[2]
            else:
                ripple = (x + y * 2) % 7
                if x < 18 and y <= 25:
                    c = cream[6] if ripple == 0 else (cream[5] if ripple < 4 else cream[4])
                elif y <= 26 and x < 34:
                    c = cream[5] if ripple == 1 else (cream[4] if ripple < 5 else cream[3])
                else:
                    c = cream[4] if ripple == 0 else cream[3]
            sand_col[y][x] = c

    apply_mask_with_outline(img, sand_mask, sand_col, cream[0])

    # 2. Rear Tails of the Two Blunt Runners peeking behind the flat driftwood sled
    for rx0 in (12, 33):
        fill_rect(img, rx0, 12, rx0 + 4, 14, wood[0])
        fill_rect(img, rx0 + 1, 13, rx0 + 3, 13, wood[5] if rx0 < 20 else wood[4])

    # 3. Flat Driftwood Sled (3/4 top-down deck of 3 weathered driftwood planks)
    deck_mask = [[False] * w for _ in range(h)]
    deck_col = [[cedar[4]] * w for _ in range(h)]
    plank_rows = [
        (14, 15, 7, 41),   # Rear driftwood plank
        (16, 17, 5, 42),   # Middle uneven driftwood plank
        (18, 21, 6, 41),   # Front driftwood plank (top y=18..19, front face y=20)
    ]
    for y0, y1, x0, x1 in plank_rows:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                deck_mask[y][x] = True

    for y in range(14, 22):
        for x in range(5, 43):
            if not deck_mask[y][x]:
                continue
            if y == 20:
                # Front plank thickness face
                deck_col[y][x] = cedar[3] if x < 24 else (cedar[2] if x < 36 else cedar[1])
            elif y in (16, 18) and 8 <= x <= 39 and x % 5 != 0:
                # Plank separation grooves across the flat 3/4 deck
                deck_col[y][x] = cedar[2] if y == 16 else cedar[3]
            else:
                grain = (x * 3 + y * 5) % 7
                if x < 18:
                    c = cedar[6] if grain in (0, 1) else cedar[5]
                elif x < 32:
                    c = cedar[5] if grain < 4 else cedar[4]
                else:
                    c = cedar[4] if grain < 3 else cedar[3]
                if (x, y) in ((11, 17), (35, 19), (15, 19)):
                    c = cedar[2]  # weathered driftwood knots
                deck_col[y][x] = c

    apply_mask_with_outline(img, deck_mask, deck_col, cedar[0])
    # Restore crisp internal plank seam lines on the flat driftwood top plane
    for x in range(8, 40):
        if x % 6 != 0:
            px(img, x, 16, cedar[1])
            px(img, x, 18, cedar[2])

    # 4. Two Blunt Runners protruding forward onto the sand in 3/4 perspective
    for rx0, is_left in ((7, True), (28, False)):
        r_mask = [[False] * w for _ in range(h)]
        r_col = [[wood[3]] * w for _ in range(h)]
        for y in range(21, 28):
            # Slight 3/4 forward-left shift + thick blunt rounded prow
            shift = 0 if y >= 23 else 1
            x_start = rx0 + shift
            x_end = rx0 + 6 + shift
            if y == 27:
                x_start += 1
                x_end -= 1
            for x in range(x_start, x_end + 1):
                r_mask[y][x] = True
                rel_x = x - x_start
                if y <= 23:
                    # 3/4 top bevel of runner
                    r_col[y][x] = (wood[6] if (is_left and rel_x <= 2) else wood[5]) if rel_x <= 3 else wood[4]
                elif y <= 25:
                    # Blunt upturned thick timber nose
                    if rel_x <= 1:
                        r_col[y][x] = wood[5] if is_left else wood[4]
                    elif rel_x <= 4:
                        r_col[y][x] = wood[4] if is_left else wood[3]
                    else:
                        r_col[y][x] = wood[2] if is_left else wood[1]
                else:
                    r_col[y][x] = wood[2] if rel_x <= 3 else wood[1]

        apply_mask_with_outline(img, r_mask, r_col, wood[0])

        # Hemp rope lashing binding flat driftwood plank over each runner
        lx = rx0 + 2
        for dx in range(4):
            px(img, lx + dx, 19, straw[5] if dx < 2 else straw[4])
            px(img, lx + dx, 20, straw[4] if dx < 2 else straw[3])
            px(img, lx + dx, 21, straw[0])
        px(img, lx - 1, 20, straw[0])
        px(img, lx + 4, 20, straw[0])

    # 5. Single Pink Scallop Shell standing upright as a sail with fan ribs facing forward
    shell_mask = [[False] * w for _ in range(h)]
    shell_col = [[pink[3]] * w for _ in range(h)]
    cx_s, cy_s = 23.5, 17.5

    for y in range(1, 19):
        for x in range(10, 38):
            dx = x - cx_s
            dy = cy_s - y
            dx_n = dx * 0.88
            theta = math.atan2(dx_n, max(0.4, dy))
            rho = math.hypot(dx_n, max(0.0, dy))

            # 7 radial fan ribs centered at u = -3, -2, -1, 0, +1, +2, +3
            u = (theta / 0.95) * 3.5
            wave = math.cos(2.0 * math.pi * u)
            rim_undulation = 0.85 * wave * min(1.0, max(0.0, (rho - 5.0) / 6.5))
            r_max = 15.6 - 1.15 * (theta * theta) + rim_undulation

            in_fan = (abs(theta) <= 0.97) and (rho <= r_max) and (y <= 15)
            # Iconic scallop bottom hinge & auricle ears (y=14..17)
            in_ears = (14 <= y <= 17) and (abs(dx) <= 7.6) and not (y == 14 and abs(dx) > 6.8)
            in_umbo = (y == 18) and (abs(dx) <= 3.6)

            if in_fan or in_ears or in_umbo:
                shell_mask[y][x] = True

                if y >= 15 and abs(dx) > 4.2:
                    # Scallop wing ears shading
                    if dx < 0:
                        c = pink[5] if y == 15 else pink[4]
                    else:
                        c = pink[3] if y == 15 else pink[2]
                else:
                    att = min(1.0, max(0.0, (rho - 2.2) / 4.2))
                    rib_h = wave * att
                    rib_slope = math.sin(2.0 * math.pi * u) * att
                    dome = -0.28 * (dx / 12.5) + 0.22 * ((15.0 - y) / 14.0)
                    ring = 0.12 if int(round(rho)) in (8, 12) else 0.0
                    score = 0.50 + 0.36 * rib_h + 0.20 * rib_slope + dome + ring

                    # Force crisp radiating grooves between the 7 forward-facing fan ribs
                    if att > 0.35 and wave < -0.58:
                        c = pink[2] if (dx < -2 and y < 11) else pink[1]
                    elif score > 0.84:
                        c = pink[5]
                    elif score > 0.62:
                        c = pink[4]
                    elif score > 0.38:
                        c = pink[3]
                    elif score > 0.18:
                        c = pink[2]
                    else:
                        c = pink[1]
                shell_col[y][x] = c

    apply_mask_with_outline(img, shell_mask, shell_col, pink[0])

    # Driftwood mast-step chocks & hemp rope lashings securing the upright scallop hinge
    for mx0, is_left in ((17, True), (27, False)):
        px(img, mx0, 17, straw[0])
        px(img, mx0 + 1, 16, straw[0])
        px(img, mx0 + 1, 17, straw[5] if is_left else straw[4])
        px(img, mx0 + 2, 17, straw[4] if is_left else straw[3])
        px(img, mx0 + 1, 18, straw[3] if is_left else straw[2])
        px(img, mx0 + 2, 18, straw[0])
        px(img, mx0 + 3, 17, straw[0])

    # Center mast-step driftwood cleat in front of umbo base (y=17..18)
    fill_rect(img, 21, 17, 26, 18, cedar[0])
    px(img, 22, 17, straw[5])
    px(img, 23, 17, cedar[5])
    px(img, 24, 17, cedar[4])
    px(img, 25, 17, straw[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ships-bottle-press", (32, 48), draw_ships_bottle_press),
        ("fa-tamarind-cargo-hamper", (32, 32), draw_tamarind_cargo_hamper),
        ("fa-scallop-sailing-sledge", (48, 32), draw_scallop_sailing_sledge),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()