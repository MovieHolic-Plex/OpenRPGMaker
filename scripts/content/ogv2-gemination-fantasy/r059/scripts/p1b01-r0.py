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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {
    name: [(*hex_to_rgb(c), 255) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    hex_to_rgb(c)
    for shades in PALETTE_HEX.values()
    for c in shades
}


def pset(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def clamp_idx(idx, ramp):
    return max(0, min(len(ramp) - 1, idx))


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_copper_crescent_bread_bin():
    """
    fa-copper-crescent-bread-bin (32x32):
    A hammered copper bread bin curves into a fat crescent on short feet,
    with its upper panel slid back to expose two round loaves between the horns.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cop = RAMPS["orange"]      # 6 shades: #4a2028 .. #f6cc7c
    foot = RAMPS["cha"]        # 8 shades: dark bronze/wood feet
    dark = RAMPS["darkwood"]   # 6 shades: interior shadow
    bread = RAMPS["cedar"]     # 7 shades: golden crust
    crumb = RAMPS["cream"]     # 7 shades: flour slash
    shad_d = RAMPS["ink"][0]
    shad_m = RAMPS["pavement"][0]

    # Sample fat crescent spine in 3/4 top-down view (back arch at top, horns curving forward-down)
    arc_samples = []
    steps = 160
    t_min = -0.14 * math.pi
    t_max = 1.14 * math.pi
    for i in range(steps + 1):
        th = t_min + (t_max - t_min) * (i / steps)
        cx = 15.5 - 9.7 * math.cos(th)
        cy = 15.2 - 6.8 * math.sin(th)
        s = max(0.0, math.sin(th))
        rx = 3.8 + 2.8 * s
        ry = 3.1 + 3.2 * s
        arc_samples.append((cx, cy, rx, ry))

    top_dist = [[99.0] * 32 for _ in range(32)]
    in_top = [[False] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            best = 99.0
            for cx, cy, rx, ry in arc_samples:
                d = math.hypot((x - cx) / rx, (y - cy) / ry)
                if d < best:
                    best = d
            top_dist[y][x] = best
            if best <= 1.0:
                in_top[y][x] = True

    # Extrude 3/4 vertical front wall 7 px downward from the top crescent
    wall_h = 7
    in_body = [[False] * 32 for _ in range(32)]
    y_top_min = [99] * 32
    y_top_max = [-1] * 32
    y_body_max = [-1] * 32

    for x in range(32):
        for y in range(32):
            if in_top[y][x]:
                if y < y_top_min[x]:
                    y_top_min[x] = y
                if y > y_top_max[x]:
                    y_top_max[x] = y
                for dy in range(wall_h + 1):
                    if y + dy < 32:
                        in_body[y + dy][x] = True
        for y in range(32):
            if in_body[y][x] and y > y_body_max[x]:
                y_body_max[x] = y

    # Contact shadows under the four short feet and crescent belly
    draw.rectangle([3, 30, 8, 30], fill=shad_m)
    draw.rectangle([4, 30, 7, 30], fill=shad_d)
    draw.rectangle([23, 30, 28, 30], fill=shad_m)
    draw.rectangle([24, 30, 27, 30], fill=shad_d)
    draw.rectangle([10, 24, 14, 24], fill=shad_m)
    draw.rectangle([11, 24, 13, 24], fill=shad_d)
    draw.rectangle([17, 24, 21, 24], fill=shad_m)
    draw.rectangle([18, 24, 20, 24], fill=shad_d)
    for x in range(13, 19):
        pset(img, x, 23, shad_m)

    # Four short sturdy feet (2 under front horns, 2 under inner crescent waist)
    feet_specs = [
        (4, 27, 7, 29),
        (24, 27, 27, 29),
        (11, 21, 13, 23),
        (18, 21, 20, 23),
    ]
    for x0, y0, x1, y1 in feet_specs:
        for fy in range(y0, y1 + 1):
            for fx in range(x0, x1 + 1):
                if fx == x0 or fx == x1 or fy == y1:
                    pset(img, fx, fy, foot[0])
                elif fx == x0 + 1:
                    pset(img, fx, fy, foot[3] if fy < y1 - 1 else foot[2])
                else:
                    pset(img, fx, fy, foot[1])

    # Hammered dimple offset helper
    def hammer_delta(x, y):
        cell = ((x // 2) * 7 + (y // 2) * 13) % 5
        sub_tl = (x % 2 == 0) and (y % 2 == 0)
        sub_br = (x % 2 == 1) and (y % 2 == 1)
        if cell in (0, 2):
            if sub_tl:
                return 1
            if sub_br:
                return -1
        elif cell == 3:
            if sub_tl:
                return -1
            if sub_br:
                return 1
        return 0

    # Render front copper wall first, then top crescent plane
    for y in range(32):
        for x in range(32):
            if not in_body[y][x]:
                continue
            is_outer_edge = (
                x == 0 or x == 31 or y == 0 or y == 31
                or not in_body[y - 1][x]
                or not in_body[y + 1][x]
                or not in_body[y][x - 1]
                or not in_body[y][x + 1]
            )
            if not in_top[y][x]:
                # Front vertical face of the crescent
                if is_outer_edge or y == y_body_max[x]:
                    pset(img, x, y, cop[0])
                    continue
                rel_y = y - y_top_max[x]
                # Directional light from top-left across curving crescent horns + inner concave waist
                nx = (x - 15.5) / 14.0
                if x < 10:
                    # Left horn curves from left-lit (x=3..6) toward inner-right shadow (x=8..9)
                    h_light = 3.6 - 0.35 * max(0, x - 5)
                elif x > 21:
                    # Right horn faces front-left at x=22..24, curves away to dark right at x=26..28
                    h_light = 3.2 - 0.45 * max(0, x - 23)
                else:
                    # Concave inner waist: right-center catches slightly more top-left oblique light
                    h_light = 2.5 + 0.4 * ((x - 15.5) / 6.0)

                v_drop = 0.28 * max(0, rel_y - 1)
                idx = round(h_light - v_drop) + hammer_delta(x, y)

                # Rolled decorative copper molding near bottom edge
                if y == y_body_max[x] - 1:
                    idx = max(1, idx - 1)
                elif rel_y == 1:
                    idx = max(1, idx - 1)  # crisp shadow tuck just beneath top rim bevel

                pset(img, x, y, cop[clamp_idx(idx, cop)])

    # Render 3/4 top crescent plane (horns, rim, slid-back upper panel, open bread bay)
    for y in range(32):
        for x in range(32):
            if not in_top[y][x]:
                continue
            top_outer = (
                y == 0 or x == 0 or x == 31
                or (not in_top[y - 1][x] and not in_body[y - 1][x])
                or (not in_top[y][x - 1] and not in_body[y][x - 1])
                or (not in_top[y][x + 1] and not in_body[y][x + 1])
            )
            front_rim = (y < 31 and not in_top[y + 1][x])

            if top_outer:
                pset(img, x, y, cop[0])
                continue

            # Front copper rim bevel separating top plane from front vertical wall
            if front_rim:
                rim_idx = 5 if x < 13 else (4 if x < 23 else 3)
                pset(img, x, y, cop[rim_idx])
                continue

            # Slid-back upper panel curvature line & open central chamber
            y_lid_lip = round(6.5 + 0.038 * ((x - 15.5) ** 2))
            in_chamber = (
                top_dist[y][x] <= 0.77
                and abs(x - 15.5) <= 8.0
                and y > y_lid_lip
                and y <= y_top_max[x] - 1
            )

            if in_chamber:
                # Dark copper-lined interior recess
                if y == y_lid_lip + 1 or top_dist[y][x] > 0.68:
                    pset(img, x, y, dark[0])
                else:
                    pset(img, x, y, dark[1])
                continue

            # Slid-back upper panel on rear arch (raised tambour/curved hood)
            in_slid_panel = (abs(x - 15.5) <= 9.5 and y <= y_lid_lip)
            if in_slid_panel:
                if y == y_lid_lip:
                    # Bright front lip of slid-back copper hood
                    lip_idx = 5 if x < 17 else 4
                    pset(img, x, y, cop[lip_idx])
                elif abs(x - 15.5) >= 8.6:
                    # Side track seam of slid-back panel
                    pset(img, x, y, cop[1])
                else:
                    # Curved top hood with subtle roll-top ribs + hammered sheen
                    base = 4.3 - 0.08 * max(0, x - 10) - 0.18 * max(0, 4 - y)
                    rib = -1 if (y % 2 == 1 and x > 18) else 0
                    idx = round(base) + rib + (hammer_delta(x, y) // 2)
                    pset(img, x, y, cop[clamp_idx(max(2, idx), cop)])
            else:
                # Solid hammered copper horn tops and inner rim
                base = 4.2 - 0.11 * max(0, x - 8) - 0.06 * max(0, y - 10)
                idx = round(base) + hammer_delta(x, y)
                pset(img, x, y, cop[clamp_idx(max(1, idx), cop)])

    # Small copper pull handle on the slid-back upper panel
    pset(img, 14, 5, cop[1])
    pset(img, 15, 5, cop[5])
    pset(img, 16, 5, cop[4])
    pset(img, 17, 5, cop[1])

    # Two round crusty loaves nestled side by side in the open chamber between the horns
    loaves = [
        (12.0, 10.7, 3.25, 2.75),
        (19.0, 10.7, 3.25, 2.75),
    ]
    for lcx, lcy, lrx, lry in loaves:
        for y in range(7, 15):
            for x in range(8, 24):
                # Keep the front copper crescent rim intact in front of the loaves
                if y >= y_top_max[x]:
                    continue
                dx = (x - lcx) / lrx
                dy = (y - lcy) / lry
                d = math.hypot(dx, dy)
                if d <= 1.02:
                    if d > 0.84 or y == y_top_max[x] - 1:
                        # Dark baked crust outline / crevice between loaves
                        pset(img, x, y, bread[0] if dy < 0.3 else dark[0])
                    else:
                        # Top-left spherical boule shading
                        light = -0.55 * dx - 0.65 * dy + 0.55 * (1.0 - d)
                        b_idx = clamp_idx(round(2.6 + 3.2 * light), bread)
                        pset(img, x, y, bread[max(1, b_idx)])

        # Pale flour-dusted artisan score slash across top of each round loaf
        sx = int(round(lcx))
        pset(img, sx - 1, 9, crumb[6])
        pset(img, sx, 9, crumb[5])
        pset(img, sx, 10, crumb[6])
        pset(img, sx + 1, 10, bread[6])

    return img


def draw_oasis_watermelon_seat():
    """
    fa-oasis-watermelon-seat (32x16):
    A thick watermelon wedge carved from wood stands on its flat rind,
    with a scooped red seat on top and a striped green curve across the front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    red = RAMPS["red"]         # 6 shades: #3a1030 .. #ee9a6a
    grn = RAMPS["green"]       # 6 shades: #0e2a2c .. #a0dca0
    fol = RAMPS["foliage"]     # 7 shades: #0e2024 .. #a4d468
    pith = RAMPS["cedar"]      # 7 shades: warm carved wood rind pith & bevels
    seed = RAMPS["darkwood"]   # 6 shades: dark carved wood seeds
    shad_d = RAMPS["ink"][0]
    shad_m = RAMPS["pavement"][0]

    # Grounded contact shadow under the flat rind base (y=15)
    for x in range(6, 26):
        pset(img, x, 15, shad_d if 8 <= x <= 23 else shad_m)

    # Per-column contour for 3/4 scooped wedge bench standing on flat rind (x=8..23 at y=14)
    for x in range(2, 30):
        dx = abs(x - 15.5)
        u = (x - 15.5) / 13.5

        if dx >= 13.0:  # x = 2, 29 (carved wooden wedge tips)
            y_back, y_lip, y_bot = 3, 4, 5
        elif dx >= 12.0:  # x = 3, 28
            y_back, y_lip, y_bot = 2, 4, 8
        elif dx >= 11.0:  # x = 4, 27
            y_back, y_lip, y_bot = 1, 5, 10
        elif dx >= 10.0:  # x = 5, 26
            y_back, y_lip, y_bot = 1, 5, 11
        elif dx >= 9.0:   # x = 6, 25
            y_back, y_lip, y_bot = 2, 6, 12
        elif dx >= 8.0:   # x = 7, 24
            y_back, y_lip, y_bot = 2, 6, 13
        elif dx >= 6.0:   # x = 8..9, 22..23
            y_back, y_lip, y_bot = 2, 7, 14
        elif dx >= 3.0:   # x = 10..12, 19..21
            y_back, y_lip, y_bot = 3, 7 if dx >= 4.0 else 8, 14
        else:             # x = 13..18 (deepest center scoop & flat bottom rind)
            y_back, y_lip, y_bot = 3, 8, 14

        for y in range(y_back, y_bot + 1):
            # Carved wooden tips at far left and right ends
            if dx >= 13.0:
                if y == y_back or y == y_bot:
                    pset(img, x, y, pith[0])
                else:
                    pset(img, x, y, pith[5] if x < 15 else pith[3])
                continue

            # Back outline of the scooped red wooden seat
            if y == y_back:
                pset(img, x, y, pith[0] if dx >= 11.5 else red[0])
                continue

            # 3/4 Top plane: scooped red wooden seat
            if y < y_lip:
                if dx >= 12.0:
                    # Inner carved wood rim around the wedge tips
                    pset(img, x, y, pith[5] if x < 15 else pith[3])
                else:
                    # Concave saddle scoop shading (left slope dips away, center-right bowls toward top-left light)
                    v_rel = (y - y_back) / max(1.0, (y_lip - y_back))
                    scoop_light = 2.8 + 1.3 * math.sin(u * 1.9) - 0.55 * (u ** 2) + 0.5 * (1.0 - v_rel)
                    # Subtle horizontal carved wood-grain streaks across the red stain
                    grain = 0.35 if ((x + y * 3) % 5 == 0) else 0.0
                    r_idx = clamp_idx(round(scoop_light + grain), red)
                    pset(img, x, y, red[max(1, r_idx)])
                continue

            # Warm carved-wood inner rind pith lip separating top red seat from front green rind
            if y == y_lip:
                if x < 10:
                    p_idx = 6
                elif x < 21:
                    p_idx = 5
                elif x < 26:
                    p_idx = 4
                else:
                    p_idx = 3
                pset(img, x, y, pith[p_idx])
                continue

            # Bottom outline (flat rind base at y=14 for x=8..23, curved rind flanks outside)
            if y == y_bot:
                pset(img, x, y, fol[0])
                continue

            # Front face: striped green curve across the front
            if dx >= 12.0 and y >= y_bot - 1:
                pset(img, x, y, fol[0])
                continue

            # Radial/curved stripe coordinate wrapping slightly inward toward the flat base
            depth_t = (y - y_lip) / max(1.0, (y_bot - y_lip))
            stripe_x = (x - 15.5) * (1.0 + 0.16 * depth_t)
            wave = 0.45 * math.sin((y - y_lip) * 1.4)
            is_dark_stripe = (int(math.floor((stripe_x + wave + 24.0) / 2.2)) % 2 == 0)

            # 3D top-left illumination across the convex front curve
            side_shade = -1 if x > 22 else (1 if x < 11 else 0)
            low_shade = -1 if (y >= y_bot - 1) else 0

            if is_dark_stripe:
                # Dark forest-green watermelon stripe
                base_idx = 2 + max(0, side_shade) + low_shade
                if y == y_lip + 1 and x < 18:
                    base_idx = 3
                pset(img, x, y, fol[clamp_idx(max(1, base_idx), fol)])
            else:
                # Bright melon-green stripe with crisp upper curve sheen
                base_idx = 3 + side_shade + low_shade
                if y == y_lip + 1 and x < 20:
                    base_idx += 1
                pset(img, x, y, grn[clamp_idx(max(1, base_idx), grn)])

    # Small carved wood grain chisel notches on the pale wooden pith rim
    pset(img, 4, 4, pith[4])
    pset(img, 27, 4, pith[2])
    pset(img, 11, 7, pith[4])
    pset(img, 19, 7, pith[4])

    # Carved dark-wood watermelon seeds inlaid into the scooped red seat
    seeds = [(7, 3), (10, 5), (13, 5), (16, 6), (19, 5), (23, 4)]
    for sx, sy in seeds:
        pset(img, sx, sy, seed[0])
        if sy + 1 < 7 and sx in (13, 19):
            pset(img, sx + 1, sy, red[5])  # tiny carved bevel catchlight

    return img


def draw_caravan_tea_carrier():
    """
    fa-caravan-tea-carrier (32x32):
    Two squat copper teapots sit back to back in a blue wooden carrier,
    their stout spouts pointing out beneath one broad overhead grip.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    blu = RAMPS["blue"]        # 6 shades: #101a40 .. #a0c0e0
    cop = RAMPS["orange"]      # 6 shades: #4a2028 .. #f6cc7c
    peg = RAMPS["cedar"]       # 7 shades: exposed wood joinery pegs
    dark = RAMPS["darkwood"]   # 6 shades: spout openings & deep recess
    shad_d = RAMPS["ink"][0]
    shad_m = RAMPS["pavement"][0]

    # 1. Grounded contact shadow under the carrier's short feet
    draw.rectangle([4, 30, 27, 30], fill=shad_m)
    draw.rectangle([5, 30, 8, 30], fill=shad_d)
    draw.rectangle([14, 30, 17, 30], fill=shad_d)
    draw.rectangle([23, 30, 26, 30], fill=shad_d)
    draw.rectangle([9, 29, 13, 29], fill=shad_m)
    draw.rectangle([18, 29, 22, 29], fill=shad_m)

    # 2. Rear rim and dark interior tray of the blue wooden carrier (behind the teapots)
    draw.rectangle([5, 15, 26, 15], fill=blu[0])
    draw.rectangle([5, 16, 26, 16], fill=blu[2])
    draw.rectangle([5, 17, 26, 20], fill=dark[0])

    # 3. Two squat copper teapots sitting back to back (left pot & right pot)
    pots = [
        (9.6, 16.5, True),   # Left squat teapot (spout left, handle right against divider)
        (21.4, 16.5, False), # Right squat teapot (spout right, handle left against divider)
    ]

    for pcx, pcy, is_left in pots:
        # Small back-to-back copper rear handles tucked near the central divider post
        if is_left:
            for hy in range(11, 15):
                pset(img, 13, hy, cop[4] if hy == 11 else cop[2])
        else:
            for hy in range(11, 15):
                pset(img, 18, hy, cop[3] if hy == 11 else cop[1])

        # Squat bulbous copper belly (wider than tall: rx=4.6, ry=4.2)
        rx, ry = 4.6, 4.2
        for y in range(12, 21):
            for x in range(4, 28):
                dx = (x - pcx) / rx
                dy = (y - pcy) / ry
                d = math.hypot(dx, dy)
                if d <= 1.0:
                    if d > 0.83:
                        pset(img, x, y, cop[0])
                    else:
                        # Strict top-left light on each squat sphere + subtle hammered facet
                        light = -0.58 * dx - 0.62 * dy + 0.45 * (1.0 - d)
                        facet = 0.28 if ((x + y) % 3 == 0 and dx < 0.3) else 0.0
                        c_idx = clamp_idx(round(2.6 + 3.1 * light + facet), cop)
                        # Subtle hammered waist band across y=16
                        if y == 16 and 0.1 < abs(dx) < 0.72:
                            c_idx = clamp_idx(c_idx + (1 if dx < 0 else -1), cop)
                        pset(img, x, y, cop[max(1, c_idx)])

        # Distinct 3/4 round copper lid & top finial knob
        lx0 = 7 if is_left else 19
        lx1 = 12 if is_left else 24
        for lx in range(lx0, lx1 + 1):
            pset(img, lx, 13, cop[0])  # dark collar seam between lid and belly
            if lx == lx0 or lx == lx1:
                pset(img, lx, 11, cop[0])
                pset(img, lx, 12, cop[0])
            else:
                rel = lx - lx0
                pset(img, lx, 10, cop[0])
                pset(img, lx, 11, cop[5] if rel <= 2 else cop[3])
                pset(img, lx, 12, cop[4] if rel <= 2 else (cop[3] if rel == 3 else cop[2]))

        # Finial knob on top of lid (y=8..10, leaving clean 1px gap below overhead grip at y=6)
        kx = 9 if is_left else 21
        pset(img, kx, 8, cop[0])
        pset(img, kx + 1, 8, cop[0])
        pset(img, kx - 1, 9, cop[0])
        pset(img, kx, 9, cop[5] if is_left else cop[4])
        pset(img, kx + 1, 9, cop[3] if is_left else cop[2])
        pset(img, kx + 2, 9, cop[0])
        pset(img, kx, 10, cop[2])
        pset(img, kx + 1, 10, cop[1])

    # Stout Left Spout pointing outward (x=1..5, y=12..18) beneath left end of broad grip
    left_spout = {
        5: [(14, 4), (15, 3), (16, 2), (17, 1)],
        4: [(13, 0), (14, 4), (15, 3), (16, 2), (17, 1), (18, 0)],
        3: [(12, 0), (13, 5), (14, 4), (15, 3), (16, 1), (17, 0)],
        2: [(12, 0), (13, 4), (14, 3), (15, 2), (16, 0)],
        1: [(12, 0), (13, -1), (14, 2), (15, 0)],
    }
    for sx, col_data in left_spout.items():
        for sy, shade in col_data:
            pset(img, sx, sy, dark[0] if shade == -1 else cop[shade])

    # Stout Right Spout pointing outward (x=26..30, y=12..18) beneath right end of broad grip
    right_spout = {
        26: [(14, 3), (15, 2), (16, 2), (17, 1)],
        27: [(13, 0), (14, 4), (15, 3), (16, 2), (17, 1), (18, 0)],
        28: [(12, 0), (13, 4), (14, 3), (15, 2), (16, 1), (17, 0)],
        29: [(12, 0), (13, 3), (14, 2), (15, 1), (16, 0)],
        30: [(12, 0), (13, -1), (14, 1), (15, 0)],
    }
    for sx, col_data in right_spout.items():
        for sy, shade in col_data:
            pset(img, sx, sy, dark[0] if shade == -1 else cop[shade])

    # 4. Central blue wooden divider post rising between the back-to-back pots (x=14..17, y=7..20)
    for y in range(7, 21):
        pset(img, 14, y, blu[0])
        pset(img, 15, y, blu[4] if y < 15 else blu[3])
        pset(img, 16, y, blu[2])
        pset(img, 17, y, blu[0])
    # Wooden flared gusset brackets under center of broad grip
    pset(img, 13, 7, blu[2])
    pset(img, 13, 8, blu[0])
    pset(img, 18, 7, blu[1])
    pset(img, 18, 8, blu[0])

    # 5. Broad overhead blue wooden grip spanning above both pots and spouts (x=5..26, y=2..7)
    for x in range(7, 25):
        pset(img, x, 2, blu[0])
    for x in range(6, 26):
        if x in (6, 25):
            pset(img, x, 3, blu[0])
        elif x < 17:
            pset(img, x, 3, blu[5])  # bright 3/4 top wood plane
        elif x < 22:
            pset(img, x, 3, blu[4])
        else:
            pset(img, x, 3, blu[3])
    for x in range(5, 27):
        if x in (5, 26):
            pset(img, x, 4, blu[0])
        elif x < 15:
            pset(img, x, 4, blu[5] if x in (9, 10, 11) else blu[4])
        elif x < 22:
            pset(img, x, 4, blu[3])
        else:
            pset(img, x, 4, blu[2])
    # Front vertical edge of broad wooden grip (y=5)
    for x in range(5, 27):
        if x in (5, 26):
            pset(img, x, 5, blu[0])
        elif x < 15:
            pset(img, x, 5, blu[3])
        elif x < 22:
            pset(img, x, 5, blu[2])
        else:
            pset(img, x, 5, blu[1])
    # Wooden joinery dowel pins at grip ends
    pset(img, 7, 5, peg[5])
    pset(img, 24, 5, peg[4])

    # Bottom outline of grip + rounded downturned end-ears + seamless center post join
    for x in range(8, 13):
        pset(img, x, 6, blu[0])
    for x in range(19, 24):
        pset(img, x, 6, blu[0])
    pset(img, 13, 6, blu[3])
    pset(img, 14, 6, blu[3])
    pset(img, 15, 6, blu[3])
    pset(img, 16, 6, blu[2])
    pset(img, 17, 6, blu[2])
    pset(img, 18, 6, blu[1])
    # Left grip ear (x=5..7, y=6..7)
    pset(img, 5, 6, blu[0])
    pset(img, 6, 6, blu[2])
    pset(img, 7, 6, blu[0])
    pset(img, 5, 7, blu[0])
    pset(img, 6, 7, blu[0])
    # Right grip ear (x=24..26, y=6..7)
    pset(img, 24, 6, blu[0])
    pset(img, 25, 6, blu[1])
    pset(img, 26, 6, blu[0])
    pset(img, 25, 7, blu[0])
    pset(img, 26, 7, blu[0])

    # 6. Front blue wooden carrier cradle, paneled front face, and short block feet (y=18..29)
    # Low side walls notched below the spouts
    pset(img, 4, 18, blu[0])
    pset(img, 5, 18, blu[0])
    pset(img, 4, 19, blu[0])
    pset(img, 5, 19, blu[4])
    pset(img, 26, 18, blu[0])
    pset(img, 27, 18, blu[0])
    pset(img, 26, 19, blu[3])
    pset(img, 27, 19, blu[0])

    # Inner dark rim edge (y=20) and 3/4 lit top bevel of front carrier board (y=21)
    pset(img, 4, 20, blu[0])
    pset(img, 27, 20, blu[0])
    for x in range(5, 27):
        pset(img, x, 20, blu[0])
        if x < 14:
            pset(img, x, 21, blu[5] if x < 10 else blu[4])
        elif x <= 17:
            pset(img, x, 21, blu[4])
        elif x < 24:
            pset(img, x, 21, blu[4] if x < 21 else blu[3])
        else:
            pset(img, x, 21, blu[3])
    pset(img, 4, 21, blu[0])
    pset(img, 27, 21, blu[0])

    # Framed front wooden wall (y=22..27) with two recessed plank bays & center tenon stile
    for y in range(22, 28):
        pset(img, 4, y, blu[0])
        pset(img, 27, y, blu[0])
        for x in range(5, 27):
            in_left_bay = (6 <= x <= 13 and 23 <= y <= 26)
            in_right_bay = (18 <= x <= 25 and 23 <= y <= 26)
            if in_left_bay:
                if y == 23:
                    pset(img, x, y, blu[1])
                elif y == 26:
                    pset(img, x, y, blu[3])
                else:
                    pset(img, x, y, blu[3] if (x in (7, 8) and y == 24) else blu[2])
            elif in_right_bay:
                if y == 23 or x == 25:
                    pset(img, x, y, blu[1])
                elif y == 26:
                    pset(img, x, y, blu[2])
                else:
                    pset(img, x, y, blu[2] if x < 23 else blu[1])
            else:
                # Outer frame rails and central divider stile
                if y == 22:
                    pset(img, x, y, blu[3] if x < 18 else blu[2])
                elif y == 27:
                    pset(img, x, y, blu[2] if x < 16 else blu[1])
                elif x == 5:
                    pset(img, x, y, blu[3])
                elif x in (14, 15):
                    pset(img, x, y, blu[3])
                elif x in (16, 17):
                    pset(img, x, y, blu[2])
                else:
                    pset(img, x, y, blu[1])

    # Exposed wood joinery pegs on carrier frame corners and center stile
    pset(img, 6, 22, peg[5])
    pset(img, 15, 22, peg[4])
    pset(img, 25, 22, peg[4])

    # Bottom outline & three short wooden block feet (y=28..29)
    for x in range(4, 28):
        pset(img, x, 28, blu[0])
    for fx0, c_l, c_r in [(5, blu[3], blu[2]), (14, blu[2], blu[1]), (23, blu[2], blu[1])]:
        pset(img, fx0, 28, blu[0])
        pset(img, fx0 + 1, 28, c_l)
        pset(img, fx0 + 2, 28, c_r)
        pset(img, fx0 + 3, 28, blu[0])
        for fx in range(fx0, fx0 + 4):
            pset(img, fx, 29, blu[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-crescent-bread-bin", (32, 32), draw_copper_crescent_bread_bin()),
        ("fa-oasis-watermelon-seat", (32, 16), draw_oasis_watermelon_seat()),
        ("fa-caravan-tea-carrier", (32, 32), draw_caravan_tea_carrier()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()