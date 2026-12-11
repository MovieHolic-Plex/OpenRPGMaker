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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_ellipse_mask(w, h, cx, cy, rx, ry):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_bract(img, tip_x, tip_y, half_w, height, lean_dx, globe_cx=15.5):
    """Draws one overlapping pointed artichoke leaf/bract with top-left shading."""
    fol = PAL["foliage"]
    moss = PAL["moss"]
    for dy in range(height + 1):
        t = dy / max(1, height)
        # Plump pointed arch profile: narrow tip, quick flare, rounded shoulders
        cur_hw = half_w * math.sin(t * math.pi * 0.58) / math.sin(math.pi * 0.58)
        row_cx = tip_x + lean_dx * (1.0 - t)
        y = tip_y + dy
        x_min = int(math.floor(row_cx - cur_hw))
        x_max = int(math.ceil(row_cx + cur_hw))
        for x in range(x_min, x_max + 1):
            dist = abs(x - row_cx)
            if dist > cur_hw + 0.35:
                continue
            is_edge = (dy == 0) or (dist >= cur_hw - 0.55 and dy < height - 1)
            if is_edge:
                put_px(img, x, y, fol[0])
                continue

            # Combine global sphere lighting with local leaf convexity
            global_nx = (x - globe_cx) / 10.5
            local_nx = (x - row_cx) / max(1.0, cur_hw)
            light = -0.58 * global_nx - 0.30 * local_nx + 0.32 * (1.0 - t)

            if dy <= 2 and light > 0.15:
                col = fol[6] if light > 0.38 else moss[5]
            elif light > 0.42:
                col = fol[6]
            elif light > 0.18:
                col = fol[5]
            elif light > -0.06:
                col = fol[4]
            elif light > -0.30:
                col = fol[3]
            elif light > -0.52:
                col = fol[2]
            else:
                col = fol[1]

            # Darken base crease where next lower row will overlap
            if dy >= height - 1 and col in (fol[5], fol[6], moss[5]):
                col = fol[3]
            put_px(img, x, y, col)


def make_artichoke_carry_sling():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    straw = PAL["straw"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow on ground
    for x, y in fill_ellipse_mask(32, 32, 15.5, 28.6, 10.8, 2.2):
        put_px(img, x, y, pave[0])
    for x, y in fill_ellipse_mask(32, 32, 15.5, 28.5, 7.8, 1.4):
        put_px(img, x, y, ink[0])

    # 2. Rear rim of the low tan sling basket
    draw.rectangle([6, 15, 25, 20], fill=straw[1], outline=straw[0])

    # 3. Two thick woven loop handles (left & right) with open loop holes
    # Left thick loop handle (x=1..7, y=8..22), open hole at x=4..5, y=12..16
    left_rows = {
        8: (3, 6),
        9: (2, 7),
        10: (1, 7),
        11: (1, 7),
        12: (1, 7),
        13: (1, 7),
        14: (1, 7),
        15: (1, 7),
        16: (1, 7),
        17: (1, 7),
        18: (2, 7),
        19: (3, 7),
        20: (4, 7),
    }
    left_hole = {(x, y) for y in range(12, 17) for x in (4, 5)}
    for y, (x0, x1) in left_rows.items():
        for x in range(x0, x1 + 1):
            if (x, y) in left_hole:
                continue
            is_border = (
                x == x0
                or (x == x1 and y <= 10)
                or y == 8
                or (y == 9 and x in (2, 7))
                or ((x + 1, y) in left_hole)
                or ((x - 1, y) in left_hole)
                or ((x, y + 1) in left_hole)
                or ((x, y - 1) in left_hole)
            )
            if is_border:
                put_px(img, x, y, straw[0])
            else:
                twist = (x + y) % 3
                if y <= 12:
                    put_px(img, x, y, straw[5] if twist == 0 else straw[4])
                elif y <= 16:
                    put_px(img, x, y, straw[4] if twist != 2 else straw[3])
                else:
                    put_px(img, x, y, straw[3] if twist == 0 else straw[2])

    # Right thick loop handle (x=24..30, y=8..20), open hole at x=26..27, y=12..16
    right_rows = {y: (31 - x1, 31 - x0) for y, (x0, x1) in left_rows.items()}
    right_hole = {(31 - x, y) for (x, y) in left_hole}
    for y, (x0, x1) in right_rows.items():
        for x in range(x0, x1 + 1):
            if (x, y) in right_hole:
                continue
            is_border = (
                x == x1
                or (x == x0 and y <= 10)
                or y == 8
                or (y == 9 and x in (24, 29))
                or ((x + 1, y) in right_hole)
                or ((x - 1, y) in right_hole)
                or ((x, y + 1) in right_hole)
                or ((x, y - 1) in right_hole)
            )
            if is_border:
                put_px(img, x, y, straw[0])
            else:
                twist = (x + y) % 3
                if y <= 11:
                    put_px(img, x, y, straw[4] if twist == 0 else straw[3])
                elif y <= 16:
                    put_px(img, x, y, straw[3] if twist == 0 else straw[2])
                else:
                    put_px(img, x, y, straw[2] if twist == 0 else straw[1])

    # 4. Oversized green artichoke rising between the two thick loop handles
    # Solid dark core to guarantee no interior gaps between overlapping bracts
    for x, y in fill_ellipse_mask(32, 32, 15.5, 13.0, 9.2, 9.5):
        put_px(img, x, y, fol[1] if x < 16 else fol[0])

    # Back-most crown ring (3/4 top rosette visible at top of artichoke)
    draw_bract(img, 12, 2, 2.3, 5, -0.6)
    draw_bract(img, 19, 2, 2.3, 5, 0.6)
    draw_bract(img, 15.5, 1, 2.6, 6, 0.0)

    # Inner crown rosette leaves wrapping tightly around the bud center
    draw_bract(img, 10.0, 4, 2.6, 6, -0.8)
    draw_bract(img, 21.0, 4, 2.6, 6, 0.8)
    draw_bract(img, 13.5, 3, 2.7, 6, -0.3)
    draw_bract(img, 17.8, 3, 2.7, 6, 0.3)
    # Bright inner bud heart highlight at top plane center
    put_px(img, 15, 2, moss[5])
    put_px(img, 15, 3, fol[6])
    put_px(img, 16, 3, fol[5])

    # Upper-mid tier of overlapping pointed bracts
    draw_bract(img, 8.2, 7, 2.7, 7, -1.0)
    draw_bract(img, 22.8, 7, 2.7, 7, 1.0)
    draw_bract(img, 11.4, 6, 3.1, 7, -0.5)
    draw_bract(img, 19.6, 6, 3.1, 7, 0.5)
    draw_bract(img, 15.5, 6, 3.3, 7, 0.0)

    # Wide belly tier of plump pointed bracts
    draw_bract(img, 7.2, 11, 2.7, 7, -1.0)
    draw_bract(img, 23.8, 11, 2.7, 7, 1.0)
    draw_bract(img, 10.2, 10, 3.3, 8, -0.5)
    draw_bract(img, 20.8, 10, 3.3, 8, 0.5)
    draw_bract(img, 13.8, 10, 3.4, 8, -0.2)
    draw_bract(img, 17.5, 10, 3.4, 8, 0.2)

    # Lowest massive outer bracts tucking down into the low tan sling
    draw_bract(img, 8.2, 14, 3.0, 8, -0.7)
    draw_bract(img, 22.8, 14, 3.0, 8, 0.7)
    draw_bract(img, 11.8, 14, 3.5, 8, -0.3)
    draw_bract(img, 19.2, 14, 3.5, 8, 0.3)
    draw_bract(img, 15.5, 14, 3.7, 8, 0.0)

    # 5. Low tan woven sling basket cradling the oversized artichoke
    for x in range(4, 28):
        nx = (x - 15.5) / 11.5  # -1.0 .. 1.0
        # Curved sagging sling top lip and bowl bottom
        y_top = int(round(18.0 + 2.2 * (1.0 - nx * nx)))
        y_bot = int(round(21.5 + 6.8 * math.sqrt(max(0.0, 1.0 - nx * nx * 0.92))))
        if y_bot <= y_top:
            continue
        for y in range(y_top, y_bot + 1):
            # Outline along outer edges and bottom curve
            nx_next = ((x + (1 if nx >= 0 else -1)) - 15.5) / 11.5
            y_bot_adj = int(
                round(21.5 + 6.8 * math.sqrt(max(0.0, 1.0 - min(1.0, nx_next * nx_next * 0.92))))
            )
            if x in (4, 27) or y == y_bot or y > y_bot_adj:
                put_px(img, x, y, straw[0])
            elif y == y_top:
                # Dark tucked shadow line directly under artichoke leaves
                put_px(img, x, y, straw[0])
            elif y == y_top + 1:
                # Thick braided top sling rope rim
                braid = (x % 3 == 0)
                if nx < -0.15:
                    put_px(img, x, y, straw[5] if not braid else straw[3])
                elif nx < 0.35:
                    put_px(img, x, y, straw[4] if not braid else straw[2])
                else:
                    put_px(img, x, y, straw[3] if not braid else straw[1])
            elif y == y_top + 2:
                put_px(img, x, y, straw[2] if nx < 0.2 else straw[1])
            else:
                # Woven tan sling basket body with warp/weft texture & 3/4 shading
                vy = (y - y_top) / max(1.0, (y_bot - y_top))
                weave = ((x // 2) + y) % 2
                light = -0.55 * nx + 0.35 * (1.0 - vy)
                if vy > 0.78:
                    col = straw[1]
                elif light > 0.28:
                    col = straw[5] if weave == 0 else straw[4]
                elif light > 0.02:
                    col = straw[4] if weave == 0 else straw[3]
                elif light > -0.25:
                    col = straw[3] if weave == 0 else straw[2]
                else:
                    col = straw[2] if weave == 0 else straw[1]
                put_px(img, x, y, col)

    return img


def draw_wedge_cushion(img, apex_x, apex_y, radius, ang0_deg, ang1_deg, v_scale, cast_shadow_on_prev=False):
    """Draws one wedge-shaped woven cushion in 3/4 perspective with thick blue front binding."""
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    w, h = img.size

    # Optional overlap drop shadow cast onto underlying cushion to the left of ang1_deg
    if cast_shadow_on_prev:
        for y in range(h):
            for x in range(w):
                r_px, g_px, b_px, a_px = img.getpixel((x, y))
                if a_px == 0:
                    continue
                dx = x - apex_x
                dy = (y - apex_y) / v_scale
                dist = math.hypot(dx, dy)
                ang = math.degrees(math.atan2(dy, dx))
                if 1.0 <= dist <= radius + 3.5 and ang1_deg < ang <= ang1_deg + 8.5:
                    if (r_px, g_px, b_px) in {c[:3] for c in blue}:
                        put_px(img, x, y, blue[0] if ang <= ang1_deg + 3.5 else blue[1])
                    elif (r_px, g_px, b_px) in {c[:3] for c in straw + cedar}:
                        put_px(img, x, y, straw[0] if ang <= ang1_deg + 3.0 else straw[1])

    top_info = {}
    for y in range(h):
        for x in range(w):
            dx = x - apex_x
            dy = (y - apex_y) / v_scale
            dist = math.hypot(dx, dy)
            if dist < 1.2 or dist > radius:
                continue
            ang = math.degrees(math.atan2(dy, dx))
            if ang0_deg <= ang <= ang1_deg:
                top_info[(x, y)] = (dist, ang)

    top_set = set(top_info.keys())

    # 1. Draw vertical 3/4 front & side walls first (thickness tapers from 2px near apex to 4px at curved front)
    wall_pixels = {}
    for (x, y), (dist, ang) in top_info.items():
        is_front_arc = dist >= radius - 2.6
        thick = 4 if dist >= radius - 3.5 else (3 if dist >= radius * 0.5 else 2)
        for step in range(1, thick + 1):
            ny = y + step
            if ny >= h or (x, ny) in top_set:
                continue
            prev = wall_pixels.get((x, ny))
            # Prefer blue binding on curved front wall over straw side wall
            if prev is None or (is_front_arc and not prev[0]):
                wall_pixels[(x, ny)] = (is_front_arc, step, thick, ang, dist)

    wall_set = set(wall_pixels.keys())

    for (x, y), (is_front_arc, step, thick, ang, dist) in wall_pixels.items():
        is_bottom_or_outer = (
            (x, y + 1) not in wall_set
            or ((x - 1, y) not in wall_set and (x - 1, y) not in top_set)
            or ((x + 1, y) not in wall_set and (x + 1, y) not in top_set)
        )
        if is_front_arc:
            # Thick blue cloth binding wrapping the curved front face
            if is_bottom_or_outer or step == thick:
                col = blue[0]
            elif step == 1:
                col = blue[4] if ang > 88 else (blue[3] if ang > 60 else blue[2])
            elif step == 2:
                col = blue[3] if ang > 95 else blue[2]
            else:
                col = blue[1]
            put_px(img, x, y, col)
        else:
            # Exposed straight wicker side edge thickness
            if is_bottom_or_outer or step == thick:
                put_px(img, x, y, straw[0])
            else:
                put_px(img, x, y, straw[2] if x < apex_x + 4 else straw[1])

    # 2. Draw top plane (woven wicker interior + thick blue binding along curved front edge)
    for (x, y), (dist, ang) in top_info.items():
        neighbors_4 = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        on_top_perimeter = any(nb not in top_set for nb in neighbors_4)
        in_blue_binding = dist >= radius - 2.9

        if in_blue_binding:
            # Thick blue binding outlining the curved front edge
            is_outer_side = (
                ((x - 1, y) not in top_set and (x - 1, y) not in wall_set)
                or ((x + 1, y) not in top_set and (x + 1, y) not in wall_set)
                or ((x, y - 1) not in top_set and dist < radius - 0.5)
            )
            if is_outer_side:
                col = blue[0]
            elif dist < radius - 2.15:
                # Stitched inner seam of the blue binding
                col = blue[1]
            else:
                # Rounded top roll of the thick blue binding with top-left light
                if ang > 98:
                    col = blue[5] if (x + y) % 3 != 0 else blue[4]
                elif ang > 68:
                    col = blue[4] if dist < radius - 0.8 else blue[3]
                else:
                    col = blue[3] if dist < radius - 0.8 else blue[2]
            put_px(img, x, y, col)
        else:
            # Woven wicker wedge cushion top
            if on_top_perimeter:
                put_px(img, x, y, straw[0])
            else:
                # Crisp orthogonal/herringbone wicker weave + top-left illumination
                w1 = ((x // 2) + y) % 2
                w2 = (x + (y // 2)) % 2
                light = -0.025 * (x - 12) - 0.03 * (y - 9)
                if w1 == 0 and w2 == 0:
                    col = straw[5] if light > -0.15 else straw[4]
                elif w1 == 1 and w2 == 1:
                    col = straw[2] if light < 0.05 else straw[3]
                else:
                    col = straw[4] if light > -0.05 else cedar[4]
                put_px(img, x, y, col)


def make_wedge_wicker_cushion_stack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Render cushions onto a temp layer first so we can generate an exact form-fitting ground shadow
    fg = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Cushion 1: Leftmost bottom wedge in the open fan
    draw_wedge_cushion(
        fg, apex_x=14.5, apex_y=5.0, radius=18.6, ang0_deg=94.0, ang1_deg=134.0, v_scale=0.86
    )
    # Cushion 2: Middle wedge overlapping Cushion 1
    draw_wedge_cushion(
        fg,
        apex_x=15.0,
        apex_y=4.2,
        radius=20.2,
        ang0_deg=67.0,
        ang1_deg=110.0,
        v_scale=0.85,
        cast_shadow_on_prev=True,
    )
    # Cushion 3: Rightmost top wedge overlapping Cushion 2
    draw_wedge_cushion(
        fg,
        apex_x=15.5,
        apex_y=3.4,
        radius=18.2,
        ang0_deg=37.0,
        ang1_deg=81.0,
        v_scale=0.85,
        cast_shadow_on_prev=True,
    )

    # Soft stepped opaque contact shadow directly underneath the fanned stack
    for y in range(32):
        for x in range(32):
            if fg.getpixel((x, y))[3] == 255:
                for dx, dy, scol in [
                    (0, 2, pave[0]),
                    (1, 2, pave[0]),
                    (0, 1, ink[0]),
                    (1, 1, ink[0]),
                ]:
                    put_px(img, x + dx, y + dy, scol)

    # Composite foreground cushions over contact shadow
    for y in range(32):
        for x in range(32):
            px = fg.getpixel((x, y))
            if px[3] == 255:
                put_px(img, x, y, px)

    return img


def make_honeydew_melon_cradle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    midori = PAL["midori"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    green = PAL["green"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Opaque ground contact shadow (y=13..15)
    for x in range(3, 29):
        put_px(img, x, 14, pave[0])
    for x in range(5, 27):
        put_px(img, x, 14, ink[0])
    for x in range(13, 26):
        put_px(img, x, 15, pave[0])
    for x in range(15, 24):
        put_px(img, x, 15, ink[0])

    # 2. Rear prongs of the forked wooden cradle (behind melon bowl)
    # Left-rear bark fork prong rising to (2..5, 2..9)
    left_back_prong = [
        (2, 2, 4),
        (3, 2, 5),
        (4, 3, 6),
        (5, 3, 7),
        (6, 4, 7),
        (7, 5, 8),
        (8, 6, 9),
    ]
    for y, x0, x1 in left_back_prong:
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0 or x == x1:
                put_px(img, x, y, wood[0])
            elif y == 3 and x in (3, 4):
                put_px(img, x, y, cedar[5] if x == 3 else cedar[4])  # cut wood tip
            else:
                put_px(img, x, y, wood[4] if (x + y) % 2 == 0 else wood[2])

    # Right-rear bark fork prong rising to (25..29, 2..9)
    right_back_prong = [
        (2, 26, 28),
        (3, 25, 29),
        (4, 24, 28),
        (5, 23, 28),
        (6, 23, 27),
        (7, 22, 27),
        (8, 21, 26),
    ]
    for y, x0, x1 in right_back_prong:
        for x in range(x0, x1 + 1):
            if y == 2 or x == x0 or x == x1:
                put_px(img, x, y, wood[0])
            elif y == 3 and x in (26, 27, 28):
                put_px(img, x, y, cedar[4] if x < 28 else cedar[3])  # cut wood tip
            else:
                put_px(img, x, y, wood[3] if (x + y) % 2 == 0 else wood[1])

    # 3. Pale honeydew half resting cut-side up (x=5..24, y=1..11)
    # Lower hemispherical honeydew rind bowl (y=4..11)
    bowl_pts = set()
    for y in range(4, 12):
        for x in range(5, 25):
            dx = (x - 14.5) / 9.4
            dy = (y - 4.0) / 7.2
            if dx * dx + dy * dy <= 1.0:
                bowl_pts.add((x, y))

    for x, y in bowl_pts:
        on_edge = any((x + ox, y + oy) not in bowl_pts for ox, oy in [(-1, 0), (1, 0), (0, 1)])
        if on_edge:
            put_px(img, x, y, midori[0])
        else:
            nx = (x - 14.5) / 9.4
            ny = (y - 4.0) / 7.2
            light = -0.58 * nx + 0.35 * (1.0 - ny)
            if light > 0.32:
                col = midori[7]
            elif light > 0.10:
                col = midori[6]
            elif light > -0.10:
                col = midori[5]
            elif light > -0.32:
                col = midori[4]
            else:
                col = midori[2]
            put_px(img, x, y, col)

    # Flat cut-side-up top plane (3/4 ellipse, y=1..6, ~45% of melon height)
    top_pts = set()
    for y in range(1, 7):
        for x in range(5, 25):
            dx = (x - 14.5) / 9.2
            dy = (y - 3.6) / 2.7
            if dx * dx + dy * dy <= 1.0:
                top_pts.add((x, y))

    for x, y in top_pts:
        dx = (x - 14.5) / 9.2
        dy = (y - 3.6) / 2.7
        r2 = dx * dx + dy * dy
        on_back_rim = (y <= 3) and any(
            (x + ox, y + oy) not in top_pts for ox, oy in [(-1, 0), (1, 0), (0, -1)]
        )
        on_front_rim = (y >= 4) and any(
            (x + ox, y + oy) not in top_pts for ox, oy in [(-1, 0), (1, 0), (0, 1)]
        )

        # Central scooped seed cavity
        cav_dx = (x - 14.5) / 4.3
        cav_dy = (y - 3.6) / 1.25
        cav_r2 = cav_dx * cav_dx + cav_dy * cav_dy

        if on_back_rim:
            put_px(img, x, y, midori[1])
        elif on_front_rim:
            # Crisp thin green sub-rind edge along front cut lip
            put_px(img, x, y, fol[6] if x < 16 else moss[4])
        elif r2 > 0.72:
            # Pale green outer flesh transition ring
            put_px(img, x, y, midori[7] if x < 17 else moss[5])
        elif cav_r2 <= 1.0:
            # Concave golden-cream seed hollow (top-left inner wall shaded, bottom-right lit)
            if y <= 3 and x <= 15:
                put_px(img, x, y, cream[2] if x % 2 == 0 else straw[3])
            else:
                put_px(img, x, y, cream[5] if (x + y) % 3 == 0 else cream[3])
        else:
            # Pale creamy honeydew inner flesh
            put_px(img, x, y, cream[6] if x < 15 else (cream[5] if x < 20 else midori[7]))

    # 4. Front forked bark cradle log wrapping around base of honeydew half
    bark_pts = set()
    for x in range(1, 31):
        if x <= 7:
            # Left-front fork branch angling up-left
            y0 = 7 + (x // 3)
            y1 = 11 + (x // 3)
        elif x <= 23:
            # Low central bark saddle cradling the melon
            y0 = 10 if 10 <= x <= 19 else 9
            y1 = 13
        else:
            # Right-front fork branch angling up-right
            y0 = 9 - ((x - 23) // 3)
            y1 = 13 - ((x - 24) // 3)
        for y in range(y0, y1 + 1):
            bark_pts.add((x, y))

    for x, y in bark_pts:
        on_edge = any(
            (x + ox, y + oy) not in bark_pts for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        # Cut end-grain on left-front fork tip (x=1..2, y=8..10) & right-front tip (x=29, y=8..9)
        if x in (1, 2) and 8 <= y <= 10 and not (x == 1 and y in (7, 11)):
            if x == 1 or y in (7, 11):
                put_px(img, x, y, wood[0])
            else:
                put_px(img, x, y, cedar[5] if y == 8 else cedar[4])
            continue
        if x == 29 and y in (8, 9):
            put_px(img, x, y, cedar[3])
            continue
        if on_edge:
            put_px(img, x, y, wood[0])
        else:
            # Rough horizontal & knotted bark ridges with top-left light
            ridge = (x + y * 2) % 4
            if y <= 10 and x < 15:
                col = wood[5] if ridge == 0 else (wood[4] if ridge != 2 else wood[2])
            elif y >= 12 or x > 23:
                col = wood[1] if ridge == 2 else wood[2]
            else:
                col = wood[4] if ridge == 0 else (wood[3] if ridge != 2 else wood[1])
            put_px(img, x, y, col)

    # Dark cast shadow on the bark directly behind the pulled-forward green wedge
    for sx, sy in [(11, 10), (11, 11), (11, 12), (12, 9), (12, 10), (12, 11), (12, 12), (27, 10), (27, 11)]:
        if (sx, sy) in bark_pts:
            put_px(img, sx, sy, wood[0])

    # 5. Broad green wedge pulled forward against the bark (x=12..26, y=7..14)
    wedge_pts = {}
    for x in range(12, 27):
        nx = (x - 19.0) / 7.2  # -1.0 .. 1.0 across 15px broad wedge
        if abs(nx) > 1.0:
            continue
        # Crescent wedge geometry: slightly concave inner flesh ridge on top, deep convex green rind below
        y_top = int(round(7.4 + 1.3 * (nx * nx) - 0.3 * nx))
        y_rind_split = int(round(9.3 + 1.8 * (1.0 - nx * nx) - 0.2 * nx))
        y_bot = int(round(9.8 + 4.3 * math.sqrt(max(0.0, 1.0 - nx * nx)) - 0.2 * nx))
        for y in range(y_top, y_bot + 1):
            wedge_pts[(x, y)] = (nx, y_top, y_rind_split, y_bot)

    wedge_set = set(wedge_pts.keys())
    for (x, y), (nx, y_top, y_rind_split, y_bot) in wedge_pts.items():
        on_outer = any(
            (x + ox, y + oy) not in wedge_set for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if on_outer:
            # Crisp dark green outline around the green wedge
            put_px(img, x, y, fol[0])
        elif y <= y_rind_split:
            # Pale-to-lime juicy cut honeydew flesh on upper crescent face of the wedge
            if y == y_top + 1 and nx < 0.35:
                put_px(img, x, y, cream[5] if nx < -0.1 else midori[7])
            else:
                put_px(img, x, y, fol[6] if nx < 0.25 else moss[5])
        else:
            # Broad vibrant green rind front curving down toward ground
            ry = (y - y_rind_split) / max(1.0, (y_bot - y_rind_split))
            light = -0.50 * nx + 0.35 * (1.0 - ry)
            if light > 0.25:
                col = fol[5]
            elif light > 0.0:
                col = green[3] if (x + y) % 2 == 0 else fol[4]
            elif light > -0.25:
                col = fol[3]
            else:
                col = fol[2]
            put_px(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-artichoke-carry-sling", (32, 32), make_artichoke_carry_sling()),
        ("fa-wedge-wicker-cushion-stack", (32, 32), make_wedge_wicker_cushion_stack()),
        ("fa-honeydew-melon-cradle", (32, 16), make_honeydew_melon_cradle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()