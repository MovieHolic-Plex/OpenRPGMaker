import math
import os
import pathlib
import random
import sys
from PIL import Image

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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: non-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_cave_draft_vane() -> Image.Image:
    """32x32 wooden windmill-like draft wheel with four cloth vanes on a short post set in a rock."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    stone = PAL["stone"]
    moss = PAL["moss"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    steel = PAL["steel"]

    # 1. Soft opaque contact shadow beneath the rock base
    for y in range(28, 32):
        for x in range(4, 28):
            d = ((x - 15.5) / 11.4) ** 2 + ((y - 29.2) / 2.3) ** 2
            if d <= 0.68:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, stone[0])

    # 2. 3/4 top-down boulder base (y = 20..30) with clear top plane & chiseled post socket
    rock_spans = {
        20: (10, 21),
        21: (8, 23),
        22: (6, 25),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (5, 25),
        28: (6, 25),
        29: (8, 23),
        30: (10, 20),
    }
    rock_mask = set()
    for ry, (x0, x1) in rock_spans.items():
        for rx in range(x0, x1 + 1):
            rock_mask.add((rx, ry))

    def rock_lip_y(rx: int) -> int:
        if rx <= 8:
            return 24
        if rx <= 19:
            return 25
        if rx <= 22:
            return 24
        return 23

    for rx, ry in sorted(rock_mask):
        is_border = any(
            (rx + dx, ry + dy) not in rock_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put_px(img, rx, ry, stone[0])
            continue

        lip = rock_lip_y(rx)
        if ry <= lip:
            # Top plane of boulder (about 45% of rock height)
            if rx <= 13:
                col = stone[5]
                if ry == lip and 8 <= rx <= 13:
                    col = stone[6]
                elif ry == 21 and 9 <= rx <= 12:
                    col = stone[6]
            elif rx <= 19:
                col = stone[4]
                if ry == lip and 14 <= rx <= 18:
                    col = stone[5]
            else:
                col = stone[3]
                if ry >= 23:
                    col = stone[2]
            put_px(img, rx, ry, col)
        else:
            # Shaded front and right rock cliff faces
            if rx <= 11:
                col = stone[3] if ry == lip + 1 else stone[2]
            elif rx <= 18:
                col = stone[2]
                if (rx == 14 and 26 <= ry <= 28) or (rx == 15 and ry == 29):
                    col = stone[1]
            else:
                col = stone[1]
                if (rx == 22 and ry in (26, 27)) or (rx >= 21 and ry >= 28):
                    col = stone[0]
            put_px(img, rx, ry, col)

    # Socket depression carved into the rock's top plane around the post base
    for rx in range(13, 20):
        put_px(img, rx, 23, stone[1])
    for rx in range(14, 19):
        put_px(img, rx, 22, stone[1])
        put_px(img, rx, 23, stone[0])
        put_px(img, rx, 24, stone[5])

    # Small cave moss patch on left rock shoulder
    moss_pixels = {
        (6, 25): moss[0],
        (8, 25): moss[1],
        (7, 25): moss[2],
        (8, 24): moss[2],
        (7, 24): moss[3],
    }
    for (mx, my), mcol in moss_pixels.items():
        put_px(img, mx, my, mcol)

    # 3. Short wooden post socketed in the rock, rising behind the wheel axle
    # Base wooden collar block (3/4 top bevel + front/right sides)
    for px in range(13, 20):
        put_px(img, px, 21, wood[0] if px in (13, 19) else (wood[5] if px <= 16 else wood[3]))
        put_px(img, px, 22, wood[0] if px in (13, 19) else (wood[4] if px <= 15 else (wood[3] if px <= 17 else wood[1])))
    for px in range(14, 19):
        put_px(img, px, 23, wood[0])

    # Vertical post shaft (x = 14..18, y = 11..21) with visible top cap at y = 10..11
    for px in range(15, 19):
        put_px(img, px, 10, wood[0])
    put_px(img, 14, 11, wood[0])
    put_px(img, 15, 11, wood[6])
    put_px(img, 16, 11, wood[5])
    put_px(img, 17, 11, wood[4])
    put_px(img, 18, 11, wood[0])

    for py in range(12, 22):
        put_px(img, 14, py, wood[0])
        shade_drop = py <= 16
        put_px(img, 15, py, wood[3] if shade_drop else wood[5])
        put_px(img, 16, py, wood[2] if shade_drop else wood[4])
        put_px(img, 17, py, wood[1] if shade_drop else wood[3])
        put_px(img, 18, py, wood[0])

    # 4. Inner wooden wheel brace ring connecting the four spars around central hub
    cx, cy = 15.0, 12.5
    sy = 0.92

    # 3/4 depth rim offset (+0.8, +0.8)
    for py in range(6, 20):
        for px in range(8, 23):
            d_back = math.hypot(px - (cx + 0.8), (py - (cy + 0.8)) / sy)
            if 3.4 <= d_back <= 4.7:
                put_px(img, px, py, wood[0])

    ring_mask = set()
    for py in range(6, 20):
        for px in range(8, 23):
            d_ring = math.hypot(px - cx, (py - cy) / sy)
            if 3.35 <= d_ring <= 4.65:
                ring_mask.add((px, py))

    for px, py in ring_mask:
        is_edge = any(
            (px + dx, py + dy) not in ring_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge and img.getpixel((px, py))[3] == 0:
            put_px(img, px, py, wood[0])
        else:
            lit = -(px - cx) - (py - cy)
            if is_edge and lit < -1.5:
                put_px(img, px, py, wood[0])
            elif lit > 2.0:
                put_px(img, px, py, wood[5])
            elif lit > -1.0:
                put_px(img, px, py, wood[4])
            else:
                put_px(img, px, py, wood[2])

    # 5. Four radiating wooden spars & broad pinwheel cloth vanes
    # Rotated X angles so the short post & rock socket stay clearly visible between lower vanes
    angles_deg = [-158.0, -68.0, 22.0, 112.0]

    for idx, deg in enumerate(angles_deg):
        rad = math.radians(deg)
        ux, uy = math.cos(rad), math.sin(rad)
        # Clockwise perpendicular direction for pinwheel sailcloth
        vx, vy = -uy, ux

        sail_mask = {}
        spar_mask = {}

        for py in range(w):
            for px in range(h):
                dx = px - cx
                dy = (py - cy) / sy
                r = dx * ux + dy * uy
                wv = dx * vx + dy * vy

                spar_half = 1.22 if r <= 12.2 else 0.88
                if 1.6 <= r <= 13.3 and -spar_half <= wv <= spar_half:
                    spar_mask[(px, py)] = (r, wv)

                w_max = 4.45 + 0.11 * max(0.0, r - 3.6)
                if 3.55 <= r <= 12.65 and 0.45 <= wv <= w_max:
                    sail_mask[(px, py)] = (r, wv, w_max)

        # Draw cloth sail first
        for (px, py), (r, wv, w_max) in sail_mask.items():
            if (px, py) in spar_mask:
                continue
            is_cloth_outline = any(
                (px + ndx, py + ndy) not in sail_mask
                and (px + ndx, py + ndy) not in spar_mask
                for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_cloth_outline:
                put_px(img, px, py, cream[0])
                continue

            # Wooden cross-battens holding the cloth sail
            if abs(r - 6.5) < 0.44 or abs(r - 9.6) < 0.44:
                b_lit = -(px - cx) - (py - cy)
                put_px(img, px, py, wood[4] if b_lit > 0 else wood[3])
                continue

            # Top-left directional lighting + convex sail billow
            frac = max(0.0, min(1.0, (wv - 0.5) / max(0.1, w_max - 0.5)))
            billow = math.sin(math.pi * frac)
            dot = (-0.707 * (px - cx) - 0.707 * (py - cy)) / 13.5
            val = 0.50 + 0.28 * dot + 0.22 * billow
            if wv < 1.65:
                val -= 0.14
            if idx in (2, 3):
                val -= 0.06

            if val >= 0.76:
                ccol = cream[6]
            elif val >= 0.64:
                ccol = cream[5]
            elif val >= 0.51:
                ccol = cream[4]
            elif val >= 0.38:
                ccol = cream[3]
            elif val >= 0.25:
                ccol = cream[2]
            else:
                ccol = cream[1]
            put_px(img, px, py, ccol)

        # Draw sturdy wooden main spar radiating cleanly from the central hub
        for (px, py), (r, wv) in spar_mask.items():
            is_spar_edge = any(
                (px + ndx, py + ndy) not in spar_mask
                and math.hypot((px + ndx) - cx, ((py + ndy) - cy) / sy) > 2.3
                for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            touches_outside = any(
                (px + ndx, py + ndy) not in spar_mask
                and (px + ndx, py + ndy) not in sail_mask
                and math.hypot((px + ndx) - cx, ((py + ndy) - cy) / sy) > 2.5
                for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if touches_outside or r > 12.45 or wv < -0.58:
                put_px(img, px, py, wood[0])
            elif is_spar_edge and wv > 0.58:
                put_px(img, px, py, wood[1])
            else:
                dot = (-0.707 * (px - cx) - 0.707 * (py - cy)) / 13.0
                if dot > 0.25:
                    put_px(img, px, py, cedar[5] if r < 9.5 else wood[6])
                elif dot > -0.2:
                    put_px(img, px, py, wood[5])
                else:
                    put_px(img, px, py, wood[4])

    # 6. Central 3/4 wooden wheel hub & front iron axle pin
    for py in range(9, 17):
        for px in range(11, 20):
            if math.hypot(px - (cx + 0.7), (py - (cy + 0.7)) / sy) <= 2.85:
                put_px(img, px, py, wood[0])

    hub_mask = set()
    for py in range(9, 17):
        for px in range(11, 19):
            if math.hypot(px - cx, (py - cy) / sy) <= 2.75:
                hub_mask.add((px, py))

    for px, py in hub_mask:
        r_hub = math.hypot(px - cx, (py - cy) / sy)
        is_hub_border = any(
            (px + dx, py + dy) not in hub_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_hub_border:
            put_px(img, px, py, wood[0])
        else:
            lit = -(px - cx) - (py - cy)
            if lit > 1.0:
                put_px(img, px, py, wood[6])
            elif lit > -0.5:
                put_px(img, px, py, wood[5])
            else:
                put_px(img, px, py, wood[2] if r_hub > 1.8 else wood[3])

    # Protruding iron axle cap at front-center of hub
    put_px(img, 14, 12, steel[6])
    put_px(img, 15, 12, steel[4])
    put_px(img, 14, 13, steel[3])
    put_px(img, 15, 13, steel[0])

    return img


def draw_fused_shield_stack() -> Image.Image:
    """32x16 three round wooden shields stacked flat in 3/4 view, slightly offset, iron rims & bosses, rust welds."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]

    # Painter's order: bottom-right -> middle-center -> top-left
    shields = [
        {"cx": 23.6, "cy": 9.5, "rx": 6.6, "ry": 4.0, "th": 1.1, "bx": 24, "by": 9},
        {"cx": 15.8, "cy": 7.2, "rx": 6.6, "ry": 4.0, "th": 1.1, "bx": 16, "by": 7},
        {"cx": 8.0, "cy": 4.8, "rx": 6.6, "ry": 4.0, "th": 1.1, "bx": 8, "by": 5},
    ]

    # Precompute masks for cast shadows & ground contact shadows
    masks = []
    for sh in shields:
        cx, cy, rx, ry, th = sh["cx"], sh["cy"], sh["rx"], sh["ry"], sh["th"]
        m = {}
        for py in range(h):
            for px in range(w):
                d_top = math.hypot((px - cx) / rx, (py - cy) / ry)
                d_wall = math.hypot((px - cx) / rx, (py - (cy + th)) / ry)
                if d_top <= 1.0:
                    m[(px, py)] = ("top", d_top)
                elif py > cy and d_wall <= 1.0:
                    m[(px, py)] = ("wall", d_wall)
        masks.append(m)

    all_shield_px = set().union(*(m.keys() for m in masks))

    # 1. Opaque ground contact shadow directly beneath the stack overhangs & bottom shield
    contact_pts = [
        (3, 10), (4, 10), (5, 10), (6, 10), (7, 10), (8, 10),
        (9, 12), (10, 12), (11, 12), (12, 13), (13, 13), (14, 13), (15, 13), (16, 13),
        (18, 14), (19, 15), (20, 15), (21, 15), (22, 15), (23, 15),
        (24, 15), (25, 15), (26, 15), (27, 15), (28, 15), (29, 14),
    ]
    for sx, sy_px in contact_pts:
        if (sx, sy_px) not in all_shield_px:
            put_px(img, sx, sy_px, ink[0] if 19 <= sx <= 27 or sy_px in (10, 13, 15) else steel[0])

    # 2. Render each shield from bottom to top, including cast shadows from upper shields
    for idx, sh in enumerate(shields):
        cx, cy, rx, ry = sh["cx"], sh["cy"], sh["rx"], sh["ry"]
        bx, by = sh["bx"], sh["by"]
        m = masks[idx]

        # Check if upper shield casts a drop shadow onto this pixel
        upper_mask = masks[idx + 1] if idx + 1 < len(shields) else None

        for (px, py), (part, d_val) in m.items():
            is_outline = any(
                (px + dx, py + dy) not in m
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outline:
                put_px(img, px, py, steel[0])
                continue

            in_cast_shadow = False
            if upper_mask is not None:
                if (px - 1, py - 1) in upper_mask or (px - 2, py - 1) in upper_mask or (px - 1, py) in upper_mask:
                    in_cast_shadow = True

            if part == "wall":
                # 3/4 vertical front rim depth
                if in_cast_shadow or px > cx + 2.0:
                    put_px(img, px, py, steel[1])
                elif px < cx - 1.0:
                    put_px(img, px, py, steel[3])
                else:
                    put_px(img, px, py, steel[2])
            else:
                # Top plane: outer iron rim vs inner wooden plank face
                if d_val >= 0.73:
                    # Broad metallic iron rim
                    if in_cast_shadow:
                        put_px(img, px, py, steel[1])
                    else:
                        lit = -(px - cx) / rx - (py - cy) / ry
                        if lit > 0.85:
                            put_px(img, px, py, steel[6])
                        elif lit > 0.30:
                            put_px(img, px, py, steel[5])
                        elif lit > -0.35:
                            put_px(img, px, py, steel[4])
                        else:
                            put_px(img, px, py, steel[2])
                else:
                    # Wooden plank shield face with horizontal plank seams
                    is_seam = (py == by - 1 and px % 2 == 0) or (py == by + 1)
                    if in_cast_shadow:
                        put_px(img, px, py, wood[0] if is_seam else wood[1])
                    elif d_val >= 0.65 and ((px - cx) + (py - cy) < 0):
                        # Subtle inner bezel shadow where wood tucks under top-left iron rim
                        put_px(img, px, py, wood[2])
                    elif is_seam:
                        put_px(img, px, py, wood[2] if (px - cx) > 0 else wood[3])
                    else:
                        w_lit = -(px - cx) - 1.3 * (py - cy)
                        if w_lit > 2.2:
                            put_px(img, px, py, cedar[5])
                        elif w_lit > 0.4:
                            put_px(img, px, py, wood[6])
                        elif w_lit > -1.8:
                            put_px(img, px, py, wood[5])
                        else:
                            put_px(img, px, py, wood[4])

        # Central domed 3x3 iron boss on each shield
        boss_cluster = {
            (bx - 1, by - 1): steel[4],
            (bx, by - 1): steel[5],
            (bx + 1, by - 1): steel[1],
            (bx - 1, by): steel[5],
            (bx, by): steel[6],
            (bx + 1, by): steel[2],
            (bx - 1, by + 1): steel[1],
            (bx, by + 1): steel[0],
            (bx + 1, by + 1): steel[0],
        }
        for (bpx, bpy), bcol in boss_cluster.items():
            if (bpx, bpy) in m:
                put_px(img, bpx, bpy, bcol)

    # 3. Crusty rust spots welding the adjacent shields and rims together
    rust_welds = {
        # Upper junction welding Top shield rim to Middle shield rim
        (13, 3): orange[0],
        (14, 3): orange[1],
        (13, 4): orange[3],
        (14, 4): orange[4],
        (15, 4): orange[1],
        (14, 5): orange[2],
        # Lower/front seam welding Top shield rim onto Middle shield face & rim
        (11, 8): orange[3],
        (12, 8): orange[4],
        (13, 8): orange[2],
        (14, 8): orange[1],
        (10, 9): orange[1],
        (11, 9): orange[2],
        (12, 9): orange[3],
        (13, 9): orange[1],
        (11, 10): orange[0],
        (12, 10): orange[1],
        # Upper junction welding Middle shield rim to Bottom shield rim
        (21, 5): orange[0],
        (21, 6): orange[3],
        (22, 6): orange[4],
        (23, 6): orange[1],
        (22, 7): orange[2],
        # Lower/front seam welding Middle shield rim onto Bottom shield face & rim
        (19, 10): orange[3],
        (20, 10): orange[4],
        (21, 10): orange[2],
        (18, 11): orange[1],
        (19, 11): orange[2],
        (20, 11): orange[3],
        (21, 11): orange[1],
        (19, 12): orange[0],
        (20, 12): orange[1],
        # Aged rust spots on outer iron rims
        (4, 8): orange[3],
        (5, 8): orange[2],
        (5, 9): orange[1],
        (28, 11): orange[2],
        (29, 11): orange[1],
        (28, 12): orange[0],
    }

    for (rx_p, ry_p), rcol in rust_welds.items():
        put_px(img, rx_p, ry_p, rcol)

    # Ensure any rust pixel bordering transparent pixels uses orange[0] outline
    for rx_p, ry_p in list(rust_welds.keys()):
        touches_air = any(
            not (0 <= rx_p + dx < w and 0 <= ry_p + dy < h)
            or img.getpixel((rx_p + dx, ry_p + dy))[3] == 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if touches_air:
            put_px(img, rx_p, ry_p, orange[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-draft-vane", (32, 32), draw_cave_draft_vane()),
        ("fa-fused-shield-stack", (32, 16), draw_fused_shield_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()