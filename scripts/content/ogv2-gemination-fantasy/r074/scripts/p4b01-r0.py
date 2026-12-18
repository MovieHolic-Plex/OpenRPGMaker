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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def col(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def prune_nubs(mask):
    cleaned = set(mask)
    changed = True
    while changed:
        changed = False
        to_remove = set()
        for x, y in cleaned:
            n4 = sum(
                1 for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                if (nx, ny) in cleaned
            )
            if n4 <= 1:
                to_remove.add((x, y))
        if to_remove:
            cleaned -= to_remove
            changed = True
    return cleaned


def paint_region(img, mask, fill_fn, outline_color):
    for x, y in sorted(mask):
        is_border = (
            x == 0
            or x == img.width - 1
            or y == 0
            or y == img.height - 1
            or any(
                (nx, ny) not in mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
        )
        if is_border and outline_color is not None:
            put_px(img, x, y, outline_color)
        else:
            put_px(img, x, y, fill_fn(x, y))


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Palette violation RGB {(r, g, b)} at ({x}, {y})")


def cubic_bezier(p0, p1, p2, p3, t):
    mt = 1.0 - t
    x = (
        (mt ** 3) * p0[0]
        + 3 * (mt ** 2) * t * p1[0]
        + 3 * mt * (t ** 2) * p2[0]
        + (t ** 3) * p3[0]
    )
    y = (
        (mt ** 3) * p0[1]
        + 3 * (mt ** 2) * t * p1[1]
        + 3 * mt * (t ** 2) * p2[1]
        + (t ** 3) * p3[1]
    )
    return x, y


def draw_snowbound_cabbage_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow beneath tilted basket and banked snow
    shadow_mask = set()
    for y in range(24, 31):
        for x in range(3, 30):
            d_basket = ((x - 13.5) / 9.2) ** 2 + ((y - 26.8) / 2.6) ** 2
            d_snow = ((x - 21.0) / 8.2) ** 2 + ((y - 27.0) / 2.5) ** 2
            if d_basket <= 1.0 or d_snow <= 1.0:
                shadow_mask.add((x, y))
    shadow_mask = prune_nubs(shadow_mask)
    paint_region(
        img,
        shadow_mask,
        lambda x, y: col("pavement", 0),
        col("pavement", 1),
    )

    # Thick carrying bow curve points (front-left mount to back-right rim)
    p0 = (7.0, 16.0)
    p1 = (4.2, -0.2)
    p2 = (18.8, -1.0)
    p3 = (21.5, 10.5)
    bow_samples_back = [cubic_bezier(p0, p1, p2, p3, t / 120.0) for t in range(62, 121)]
    bow_samples_front = [cubic_bezier(p0, p1, p2, p3, t / 120.0) for t in range(0, 68)]

    def bow_shade(x, y, samples):
        best_d = 99.0
        best_pt = (x, y)
        for sx, sy in samples:
            d = math.hypot(x - sx, y - sy)
            if d < best_d:
                best_d = d
                best_pt = (sx, sy)
        # Top-left side of bow gets warm split-wood highlight
        rel = (x - best_pt[0]) * 0.55 + (y - best_pt[1]) * 0.85
        if rel < -0.25 and x < 17:
            return col("cedar", 5)
        if rel < 0.25:
            return col("wood", 6) if x < 16 else col("wood", 5)
        return col("wood", 4) if x < 18 else col("wood", 3)

    # 2. Back half of carrying bow (tucks behind back-right rim and pears)
    back_bow_mask = set()
    for y in range(1, 14):
        for x in range(11, 25):
            if min(math.hypot(x - sx, y - sy) for sx, sy in bow_samples_back) <= 1.62:
                back_bow_mask.add((x, y))
    paint_region(
        img,
        back_bow_mask,
        lambda x, y: bow_shade(x, y, bow_samples_back),
        col("wood", 0),
    )

    # 3. Tilted split-wood basket body & interior (tilted ~14.5 deg down-right)
    cx, cy = 14.5, 12.3
    theta = 0.255
    cos_t, sin_t = math.cos(theta), math.sin(theta)

    def to_uv(x, y):
        dx, dy = x - cx, y - cy
        return dx * cos_t + dy * sin_t, -dx * sin_t + dy * cos_t

    basket_mask = set()
    rim_mask = set()
    opening_mask = set()

    for y in range(6, 29):
        for x in range(3, 27):
            u, v = to_uv(x, y)
            rim_d = (u / 9.8) ** 2 + (v / 4.8) ** 2
            open_d = (u / 8.3) ** 2 + (v / 3.5) ** 2
            if rim_d <= 1.0:
                rim_mask.add((x, y))
                basket_mask.add((x, y))
            if open_d <= 1.0:
                opening_mask.add((x, y))
            if 0.0 <= v <= 13.8:
                t_depth = v / 13.8
                half_w = 9.4 - 2.4 * (t_depth ** 1.35)
                bottom_round = max(0.0, (v - 8.6) / 5.0) ** 2
                if (u / half_w) ** 2 + bottom_round <= 1.0:
                    basket_mask.add((x, y))

    basket_mask = prune_nubs(basket_mask)

    def basket_body_fill(x, y):
        u, v = to_uv(x, y)
        # Split-wood weave bands parallel to tilted rim + radial vertical staves
        band = int(math.floor((v + 6.0) / 2.6))
        stave = int(math.floor((u + 12.0) / 3.4))
        band_edge = ((v + 6.0) % 2.6) < 0.75
        stave_gap = ((u + 12.0) % 3.4) < 0.75
        checker = (band + stave) % 2

        # Base lighting from top-left across curved basket cylinder
        norm_u = u / 9.5
        if norm_u < -0.35:
            shade = 5
        elif norm_u < 0.15:
            shade = 4
        elif norm_u < 0.55:
            shade = 3
        else:
            shade = 2

        if v > 10.2:
            shade = max(1, shade - 1)
        if band_edge or stave_gap:
            shade = max(1, shade - 2)
        elif checker == 0 and shade >= 4:
            return col("cedar", 5) if shade == 5 else col("wood", 6)

        return col("wood", min(6, max(1, shade)))

    paint_region(img, basket_mask, basket_body_fill, col("wood", 0))

    # Back rim lip and recessed basket interior
    for x, y in sorted(rim_mask):
        u, v = to_uv(x, y)
        if (x, y) in opening_mask:
            # Deep interior wood shadow, slightly lighter on right inner back wall
            if v < -1.2 and u > -2.0:
                put_px(img, x, y, col("wood", 2) if u < 4.5 else col("wood", 1))
            elif v < 0.0:
                put_px(img, x, y, col("wood", 1))
            else:
                put_px(img, x, y, col("darkwood", 0))
        elif v <= 0.6:
            # Back half of thick woven rim collar
            is_outer = any(
                (nx, ny) not in basket_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            is_inner = any(
                (nx, ny) in opening_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_outer:
                put_px(img, x, y, col("wood", 0))
            elif is_inner:
                put_px(img, x, y, col("wood", 1))
            else:
                put_px(img, x, y, col("cedar", 5) if u < 1.5 else col("wood", 5))

    # 4. Three golden pears protruding from the open basket
    def draw_golden_pear(bx, by, tx, ty, r_base, r_top, stem_pts, leaf_pts=None):
        pear_mask = set()
        for py in range(4, 20):
            for px in range(5, 26):
                # Capsule/pear blend between bulbous base and tapered top neck
                best_val = 99.0
                for s in (0.0, 0.25, 0.5, 0.75, 1.0):
                    cx_p = bx + (tx - bx) * s
                    cy_p = by + (ty - by) * s
                    rad = r_base * (1.0 - s) + r_top * s
                    if 0.2 < s < 0.8:
                        rad *= 0.96
                    val = ((px - cx_p) / rad) ** 2 + ((py - cy_p) / (rad * 0.95)) ** 2
                    if val < best_val:
                        best_val = val
                if best_val <= 1.0:
                    pear_mask.add((px, py))

        def pear_fill(px, py):
            dx = (px - (bx * 0.55 + tx * 0.45)) / r_base
            dy = (py - (by * 0.45 + ty * 0.55)) / r_base
            light = dx * 0.72 + dy * 0.68
            if light < -0.42:
                return col("yellow", 5)
            if light < -0.05:
                return col("yellow", 4)
            if light < 0.35:
                return col("yellow", 3)
            if light < 0.62:
                return col("orange", 3) if dx > 0.2 else col("yellow", 2)
            return col("yellow", 1)

        paint_region(img, pear_mask, pear_fill, col("yellow", 0))

        for i, (sx, sy) in enumerate(stem_pts):
            put_px(img, sx, sy, col("wood", 4) if i == 0 else col("darkwood", 2))
        if leaf_pts:
            for lx, ly, shade in leaf_pts:
                put_px(img, lx, ly, col("foliage", shade))

    # Back-center pear (with small green leaf)
    draw_golden_pear(
        14.9, 11.4, 14.9, 8.6, 3.1, 1.9,
        stem_pts=[(15, 6)],
        leaf_pts=[(16, 6, 4), (17, 6, 2), (16, 7, 1)],
    )
    # Left pear
    draw_golden_pear(
        10.8, 12.8, 10.5, 10.1, 3.0, 1.85,
        stem_pts=[(10, 7)],
    )
    # Front-right pear (tilted slightly right toward low side)
    draw_golden_pear(
        18.6, 13.8, 19.2, 11.1, 3.1, 1.9,
        stem_pts=[(20, 8)],
    )

    # 5. Front rim collar wrapping cleanly in front of pear bases
    front_rim = {
        (x, y)
        for (x, y) in rim_mask
        if (x, y) not in opening_mask and to_uv(x, y)[1] > 0.4
    }
    for x, y in sorted(front_rim):
        u, v = to_uv(x, y)
        in_open_above = (x, y - 1) in opening_mask or (x, y - 1) not in rim_mask
        out_below = (x, y + 1) not in rim_mask
        on_side = (x - 1, y) not in basket_mask or (x + 1, y) not in basket_mask
        if on_side or (in_open_above and v > 1.0):
            put_px(img, x, y, col("wood", 0))
        elif out_below:
            put_px(img, x, y, col("wood", 1) if u > -3.0 else col("wood", 2))
        else:
            if u < -2.5:
                put_px(img, x, y, col("cedar", 5))
            elif u < 3.5:
                put_px(img, x, y, col("wood", 6))
            else:
                put_px(img, x, y, col("wood", 4))

    # 6. Front half of exposed thick carrying bow & side fastening lash
    front_bow_mask = set()
    for y in range(1, 18):
        for x in range(4, 18):
            if min(math.hypot(x - sx, y - sy) for sx, sy in bow_samples_front) <= 1.62:
                front_bow_mask.add((x, y))
    paint_region(
        img,
        front_bow_mask,
        lambda x, y: bow_shade(x, y, bow_samples_front),
        col("wood", 0),
    )
    # Fastening wrap where carrying bow meets front-left basket side
    put_px(img, 7, 15, col("cedar", 4))
    put_px(img, 7, 16, col("wood", 3))
    put_px(img, 8, 16, col("wood", 1))

    # 7. Snow banked high against the low (right / front-right) side of the basket
    snow_mask = set()
    mounds = [
        (24.2, 19.6, 4.7, 5.4),  # High bank piled up to low rim
        (21.6, 23.6, 6.4, 4.1),  # Mid-right snow drift
        (16.4, 25.6, 5.4, 2.5),  # Lower-front snow tongue
        (23.8, 15.2, 2.3, 1.6),  # Crest resting against low rim lip
        (6.4, 25.8, 2.4, 1.5),   # Small snow patch at left ground corner
    ]
    for y in range(13, 29):
        for x in range(4, 30):
            for mx, my, rx, ry in mounds:
                if ((x - mx) / rx) ** 2 + ((y - my) / ry) ** 2 <= 1.0:
                    snow_mask.add((x, y))
                    break
    snow_mask = prune_nubs(snow_mask)

    def snow_fill(x, y):
        # Clear 3/4 top snow plane vs shaded lower-right front bank
        has_top_clear = (x, y - 2) not in snow_mask or (x - 1, y - 2) not in snow_mask
        if has_top_clear and x < 26:
            if (x + y) % 3 != 0 and y < 25:
                return col("white", 6)
            return col("coolwhite", 5)
        if y < 22 and x < 26:
            return col("coolwhite", 5) if x < 24 else col("coolwhite", 4)
        if y < 25:
            return col("coolwhite", 4) if x < 22 else col("coolwhite", 3)
        return col("coolwhite", 2) if x > 18 else col("coolwhite", 3)

    paint_region(img, snow_mask, snow_fill, col("coolwhite", 0))
    # Extra crisp snow crest highlight along upper-left ridge of main drift
    for hx, hy in [(23, 15), (24, 15), (22, 17), (23, 17), (20, 21), (21, 21), (16, 24), (17, 24)]:
        if (hx, hy) in snow_mask:
            put_px(img, hx, hy, col("white", 6))

    return img


def draw_winter_walrus_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque contact shadow beneath rectangular ice plinth
    for y in range(28, 31):
        for x in range(3, 29):
            if (x in (3, 28) and y in (28, 30)):
                continue
            c = col("tile", 0) if (x in (3, 28) or y == 30) else col("asphalt", 0)
            put_px(img, x, y, c)

    # 2. Rectangular blue-ice plinth in strict 3/4 top-down perspective
    # Top plane: y=20..24 (back width x=6..25 widening slightly to front x=4..27)
    plinth_mask = set()
    for y in range(20, 30):
        t = max(0.0, min(1.0, (y - 20) / 4.0))
        x_left = int(round(6 - 2 * t))
        x_right = int(round(25 + 2 * t))
        for x in range(x_left, x_right + 1):
            plinth_mask.add((x, y))

    def plinth_fill(x, y):
        if y == 24:
            # Crisp front bevel edge between top plane and front face
            return col("glass", 6) if x < 20 else col("glass", 5)
        if y < 24:
            # Plinth top plane (3/4 view) with cast shadow under seated walrus
            if 8 <= x <= 24 and 21 <= y <= 23:
                return col("glass", 2) if x < 18 else col("glass", 1)
            return col("glass", 5) if x < 16 else col("glass", 4)
        # Front vertical face of plinth (y=25..28) with chiseled ice facets
        facet = (x + (y - 25)) // 4
        if x < 11:
            base = 4 if facet % 2 == 0 else 3
        elif x < 20:
            base = 3 if (x + y) % 5 != 0 else 4
        else:
            base = 2 if y < 28 else 1
        if y == 25 and x < 15:
            base = 5
        return col("glass", base)

    paint_region(img, plinth_mask, plinth_fill, col("glass", 0))
    # Chiseled vertical block seams & icy specular glints on plinth front
    for y in range(25, 29):
        put_px(img, 11, y, col("glass", 2))
        put_px(img, 12, y, col("glass", 5) if y < 27 else col("glass", 4))
        put_px(img, 20, y, col("glass", 1))
        put_px(img, 21, y, col("glass", 3))

    # 3. Seated blue-ice walrus body & hindquarters
    body_mask = set()
    for y in range(7, 23):
        for x in range(6, 26):
            # Broad blubbery torso widening into seated haunches on plinth
            d_torso = ((x - 15.5) / 7.2) ** 2 + ((y - 14.5) / 6.8) ** 2
            d_base = ((x - 15.5) / 8.0) ** 2 + ((y - 19.2) / 3.4) ** 2
            if d_torso <= 1.0 or (y >= 16 and d_base <= 1.0):
                body_mask.add((x, y))
    body_mask = prune_nubs(body_mask)

    def body_fill(x, y):
        dx = (x - 15.5) / 7.5
        dy = (y - 13.5) / 7.0
        # Faceted chiseled ice planes lit from top-left
        if dx < -0.45 and y < 16:
            return col("glass", 6) if y < 12 else col("glass", 5)
        if dx < -0.05:
            return col("glass", 4) if y < 18 else col("glass", 3)
        if dx < 0.42:
            return col("glass", 3) if y < 17 else col("glass", 2)
        return col("glass", 2) if (x + y) % 4 == 0 else col("glass", 1)

    paint_region(img, body_mask, body_fill, col("glass", 0))

    # Carved chest ice-fold creases & crystalline facet edges
    for x in range(13, 19):
        put_px(img, x, 16, col("glass", 2))
        put_px(img, x, 17, col("glass", 4) if x < 16 else col("glass", 3))
        put_px(img, x, 19, col("glass", 2))

    # 4. Splayed front flippers resting on plinth top plane
    left_flipper = set()
    right_flipper = set()
    for y in range(18, 24):
        for x in range(5, 13):
            if ((x - 8.5) / 3.6) ** 2 + ((y - 20.8) / 2.3) ** 2 <= 1.0:
                left_flipper.add((x, y))
        for x in range(19, 27):
            if ((x - 22.5) / 3.6) ** 2 + ((y - 20.8) / 2.3) ** 2 <= 1.0:
                right_flipper.add((x, y))

    paint_region(
        img,
        left_flipper,
        lambda x, y: col("glass", 6) if (y <= 20 and x <= 9) else (col("glass", 5) if y <= 21 else col("glass", 4)),
        col("glass", 0),
    )
    paint_region(
        img,
        right_flipper,
        lambda x, y: col("glass", 4) if y <= 20 else (col("glass", 3) if x <= 23 else col("glass", 2)),
        col("glass", 0),
    )
    # Carved toe notches on front flippers
    for tx in (7, 9, 22, 24):
        put_px(img, tx, 22, col("glass", 1))

    # 5. Walrus skull crown (clear 3/4 top plane) & broad bilobed muzzle
    head_mask = set()
    for y in range(2, 12):
        for x in range(9, 23):
            if ((x - 15.5) / 5.8) ** 2 + ((y - 6.3) / 4.3) ** 2 <= 1.0:
                head_mask.add((x, y))

    def head_fill(x, y):
        # Strong top-left lighting on top dome of skull (y=3..6)
        if y <= 5:
            if x <= 15:
                return col("glass", 6)
            if x <= 18:
                return col("glass", 5)
            return col("glass", 4)
        if x <= 13:
            return col("glass", 5)
        if x <= 18:
            return col("glass", 4)
        return col("glass", 3) if x <= 20 else col("glass", 2)

    paint_region(img, head_mask, head_fill, col("glass", 0))

    # Broad bilobed whisker-pad muzzle jutting forward (x=8..23, y=8..13)
    muzzle_mask = set()
    for y in range(8, 14):
        for x in range(8, 24):
            d_left = ((x - 12.2) / 4.2) ** 2 + ((y - 10.6) / 2.7) ** 2
            d_right = ((x - 18.8) / 4.2) ** 2 + ((y - 10.6) / 2.7) ** 2
            if d_left <= 1.0 or d_right <= 1.0:
                muzzle_mask.add((x, y))
    muzzle_mask = prune_nubs(muzzle_mask)

    def muzzle_fill(x, y):
        # Visible 3/4 top bridge of muzzle at y=8..9
        if y <= 9:
            if x in (15, 16):
                return col("glass", 3)
            return col("glass", 6) if x < 15 else col("glass", 5)
        # Central cleft between puffy whisker pads
        if x == 15:
            return col("glass", 2)
        if x == 16:
            return col("glass", 1) if y >= 11 else col("glass", 3)
        if x < 15:
            return col("glass", 5) if y == 10 else col("glass", 4)
        return col("glass", 4) if (y == 10 and x < 20) else (col("glass", 3) if x < 21 else col("glass", 2))

    paint_region(img, muzzle_mask, muzzle_fill, col("glass", 0))
    # Blend upper bridge of muzzle smoothly into face below eyes
    for x in range(10, 22):
        put_px(img, x, 8, col("glass", 5) if x < 16 else col("glass", 4))
    # Carved nostrils on top of snout & whisker follicle stipples
    put_px(img, 14, 8, col("glass", 1))
    put_px(img, 17, 8, col("glass", 1))
    for wx, wy, ws in [(10, 11, 2), (12, 10, 6), (13, 11, 2), (11, 12, 2), (18, 11, 1), (20, 11, 1), (19, 12, 1)]:
        put_px(img, wx, wy, col("glass", ws))

    # Carved blue-ice eyes with sharp specular glints
    draw.rectangle([11, 6, 12, 7], fill=col("glass", 0))
    put_px(img, 11, 6, col("glass", 6))
    draw.rectangle([19, 6, 20, 7], fill=col("glass", 0))
    put_px(img, 19, 6, col("glass", 6))

    # 6. Two blunt white tusks extending straight below the broad muzzle
    # Left tusk (core x=11..12, y=13..18; blunt flat tip at y=18..19)
    for y in range(13, 19):
        put_px(img, 10, y, col("coolwhite", 0))
        put_px(img, 11, y, col("white", 6) if y < 18 else col("white", 5))
        put_px(img, 12, y, col("white", 5) if y < 16 else col("coolwhite", 4))
        put_px(img, 13, y, col("coolwhite", 0))
    put_px(img, 11, 19, col("coolwhite", 0))
    put_px(img, 12, 19, col("coolwhite", 0))

    # Right tusk (core x=19..20, y=13..18; blunt flat tip at y=18..19)
    for y in range(13, 19):
        put_px(img, 18, y, col("coolwhite", 0))
        put_px(img, 19, y, col("white", 6) if y < 16 else col("white", 5))
        put_px(img, 20, y, col("coolwhite", 4) if y < 16 else col("coolwhite", 3))
        put_px(img, 21, y, col("coolwhite", 0))
    put_px(img, 19, 19, col("coolwhite", 0))
    put_px(img, 20, 19, col("coolwhite", 0))

    # Crisp bottom muzzle overlap shadow right at top of tusks
    for tx in (11, 12, 19, 20):
        put_px(img, tx, 13, col("coolwhite", 3))

    return img


def draw_frost_fair_handbell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow beneath flattened ring foot
    shadow_mask = set()
    for y in range(26, 31):
        for x in range(5, 26):
            if ((x - 15.0) / 9.6) ** 2 + ((y - 28.2) / 2.2) ** 2 <= 1.0:
                shadow_mask.add((x, y))
    paint_region(
        img,
        shadow_mask,
        lambda x, y: col("asphalt", 0),
        col("pavement", 0),
    )

    # 2. Flattened brass ring foot below (3/4 elliptical ring flange + rim thickness)
    foot_mask = set()
    for y in range(23, 30):
        for x in range(6, 25):
            d_top = ((x - 15.0) / 8.5) ** 2 + ((y - 25.8) / 2.3) ** 2
            d_front = ((x - 15.0) / 8.5) ** 2 + ((y - 26.8) / 2.3) ** 2
            if d_top <= 1.0 or (y >= 26 and d_front <= 1.0):
                foot_mask.add((x, y))
    foot_mask = prune_nubs(foot_mask)

    def foot_fill(x, y):
        # Inner recessed ring channel showing ring structure around bell base
        d_inner = ((x - 15.0) / 5.4) ** 2 + ((y - 25.6) / 1.35) ** 2
        if d_inner <= 1.0:
            return col("yellow", 0) if y <= 25 else col("yellow", 1)
        if y >= 28:
            return col("yellow", 2) if x < 15 else col("yellow", 1)
        if x < 11:
            return col("yellow", 5) if y <= 26 else col("yellow", 4)
        if x < 16:
            return col("yellow", 4) if y <= 26 else col("yellow", 3)
        if x < 20:
            return col("yellow", 3)
        return col("yellow", 2)

    paint_region(img, foot_mask, foot_fill, col("yellow", 0))

    # 3. Hollow brass sleigh bell globe (centered at x=15, y=8..25)
    bell_mask = set()
    for y in range(8, 26):
        for x in range(4, 27):
            # Slightly oblate sleigh-bell globe with visible 3/4 upper shoulder dome
            d_globe = ((x - 15.0) / 10.6) ** 2 + ((y - 16.6) / 8.7) ** 2
            if d_globe <= 1.0:
                bell_mask.add((x, y))
    bell_mask = prune_nubs(bell_mask)

    def bell_fill(x, y):
        nx = (x - 15.0) / 10.6
        ny = (y - 16.6) / 8.7

        # Classic sleigh-bell equatorial waist molding curving in 3/4 view
        band_y = 16.6 + 1.4 * math.sqrt(max(0.0, 1.0 - nx * nx))
        if abs(y - band_y) < 0.65:
            return col("yellow", 5) if nx < -0.2 else (col("yellow", 4) if nx < 0.35 else col("yellow", 2))
        if 0.65 <= (y - band_y) < 1.35:
            return col("yellow", 2) if nx < 0.1 else col("yellow", 1)

        # Spherical metallic brass shading with top-left light & subtle bottom-right bounce
        light_d = math.hypot(nx + 0.42, ny + 0.45)
        if light_d < 0.34:
            return col("yellow", 5)
        if light_d < 0.68:
            return col("yellow", 4)
        if light_d < 1.05:
            return col("yellow", 3)
        if light_d < 1.34:
            return col("yellow", 2) if ny < 0.35 else col("orange", 2)
        # Rim bounce light near far bottom-right curve
        if nx > 0.55 and ny > 0.45:
            return col("yellow", 2)
        return col("yellow", 1)

    paint_region(img, bell_mask, bell_fill, col("yellow", 0))

    # Brass top collar / bezel framing the red cushion cap (y=8..12, x=7..23)
    collar_mask = set()
    for y in range(8, 13):
        for x in range(7, 24):
            if ((x - 15.0) / 7.4) ** 2 + ((y - 10.0) / 2.3) ** 2 <= 1.0:
                collar_mask.add((x, y))
    for x, y in sorted(collar_mask):
        is_edge = any(
            (nx, ny) not in collar_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge and y >= 11:
            put_px(img, x, y, col("yellow", 1) if x > 14 else col("yellow", 2))
        elif is_edge and y < 10:
            put_px(img, x, y, col("yellow", 0))
        else:
            put_px(img, x, y, col("yellow", 5) if x < 13 else (col("yellow", 4) if x < 18 else col("yellow", 2)))

    # 4. Deep cross-shaped slit cut into the front of the hollow brass bell
    # Vertical arm: x=14..16, y=13..23; Horizontal arm: x=10..20, y=17..19
    cross_slit = set()
    for y in range(13, 24):
        for x in range(14, 17):
            cross_slit.add((x, y))
    for y in range(17, 20):
        for x in range(10, 21):
            cross_slit.add((x, y))

    # Outer brass cut outline & bright catch-light along bottom/right cut metal edges
    for x, y in sorted(cross_slit):
        if (x, y - 1) not in cross_slit:
            put_px(img, x, y - 1, col("yellow", 0))
        if (x - 1, y) not in cross_slit:
            put_px(img, x - 1, y, col("yellow", 0))
        if (x, y + 1) not in cross_slit and (x, y + 1) in bell_mask:
            put_px(img, x, y + 1, col("yellow", 5) if x < 16 else col("yellow", 4))
        if (x + 1, y) not in cross_slit and (x + 1, y) in bell_mask:
            put_px(img, x + 1, y, col("yellow", 4) if y < 21 else col("yellow", 3))

    # Fill cross slit showing 1px inner brass wall thickness + deep hollow cavity
    for x, y in sorted(cross_slit):
        top_wall = (x, y - 1) not in cross_slit
        left_wall = (x - 1, y) not in cross_slit
        if top_wall and left_wall:
            put_px(img, x, y, col("yellow", 0))
        elif top_wall or (left_wall and y not in (18, 19)):
            put_px(img, x, y, col("yellow", 1))
        else:
            put_px(img, x, y, col("darkwood", 0) if (x + y) % 2 == 0 else col("ink", 0))

    # Glimpse of metallic clapper pea deep inside the hollow center-bottom
    put_px(img, 15, 19, col("yellow", 3))
    put_px(img, 16, 19, col("yellow", 2))
    put_px(img, 15, 20, col("yellow", 1))

    # 5. Plump red round cushion capping the top of the bell (3/4 top plane + curved roll)
    cushion_mask = set()
    for y in range(2, 11):
        for x in range(8, 23):
            if ((x - 15.0) / 6.8) ** 2 + ((y - 6.3) / 4.0) ** 2 <= 1.0:
                cushion_mask.add((x, y))
    cushion_mask = prune_nubs(cushion_mask)

    def cushion_fill(x, y):
        # Distinct 3/4 oval top plane of cushion (y=3..7) vs curved front/side rim (y=8..9)
        in_top_plane = ((x - 15.0) / 5.5) ** 2 + ((y - 5.1) / 2.4) ** 2 <= 1.0
        if in_top_plane:
            if x <= 14 and y <= 5:
                return col("red", 5) if (x + y) <= 17 else col("red", 4)
            if x <= 17 and y <= 6:
                return col("red", 4)
            return col("red", 3)
        # Rounded front/lower cushion roll
        if y <= 7:
            return col("red", 4) if x < 13 else (col("red", 3) if x < 18 else col("red", 2))
        if x < 13:
            return col("red", 3) if y == 8 else col("red", 2)
        if x < 18:
            return col("red", 2) if y == 8 else col("red", 1)
        return col("red", 1)

    paint_region(img, cushion_mask, cushion_fill, col("red", 0))
    # Subtle plush center tuft dimple on the cushion's 3/4 top plane
    put_px(img, 15, 5, col("red", 1))
    put_px(img, 14, 5, col("red", 2))
    put_px(img, 15, 6, col("red", 4))

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-snowbound-cabbage-basket": draw_snowbound_cabbage_basket(),
        "fa-winter-walrus-statue": draw_winter_walrus_statue(),
        "fa-frost-fair-handbell": draw_frost_fair_handbell(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()