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


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def is_mask_boundary(mask, x, y, w, h):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_shadow_oval(img, cx, cy, rx, ry, inner_col, outer_col):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                put_px(img, x, y, inner_col)
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, outer_col)


def draw_twig_segments(img, segments, ramp, cut_ends=None):
    """Draw organic shaded 3D twigs from [(x0, y0, r0, x1, y1, r1), ...] with 1px ramp[0] outline."""
    w, h = img.size
    pixel_info = {}
    for x0, y0, r0, x1, y1, r1 in segments:
        dx = x1 - x0
        dy = y1 - y0
        seg_len = math.hypot(dx, dy)
        steps = max(4, int(seg_len * 4))
        if seg_len > 1e-5:
            # Perpendicular normal pointing toward top-left light (-0.7, -0.7)
            nx1, ny1 = -dy / seg_len, dx / seg_len
            if nx1 * (-0.7) + ny1 * (-0.7) < 0:
                nx1, ny1 = -nx1, -ny1
        else:
            nx1, ny1 = -0.707, -0.707

        for i in range(steps + 1):
            t = i / steps
            cx = x0 + dx * t
            cy = y0 + dy * t
            cr = r0 + (r1 - r0) * t
            for py in range(max(0, int(cy - cr - 1)), min(h, int(cy + cr + 2))):
                for px in range(max(0, int(cx - cr - 1)), min(w, int(cx + cr + 2))):
                    dist = math.hypot(px - cx, py - cy)
                    if dist <= cr:
                        off = ((px - cx) * nx1 + (py - cy) * ny1) / max(0.5, cr)
                        if (px, py) not in pixel_info or off > pixel_info[(px, py)]:
                            pixel_info[(px, py)] = off

    mask = set(pixel_info.keys())
    for (px, py), off in pixel_info.items():
        if is_mask_boundary(mask, px, py, w, h):
            put_px(img, px, py, ramp[0])
        else:
            grain = ((px * 3 + py * 5) % 7 == 0)
            if off > 0.35:
                col = ramp[5] if grain else ramp[6]
            elif off > -0.05:
                col = ramp[3] if grain else ramp[4]
            elif off > -0.45:
                col = ramp[3]
            else:
                col = ramp[2]
            put_px(img, px, py, col)

    if cut_ends:
        for cx, cy in cut_ends:
            put_px(img, int(round(cx)), int(round(cy)), PAL["cedar"][5])


def draw_single_thimble_drum(img, cx, top_cy, top_rx, top_ry, bot_cy, bot_rx, bot_ry):
    w, h = img.size
    brass = PAL["yellow"]
    cream = PAL["cream"]

    # 1. Build tapered thimble body + top rim + rounded base mask
    body_mask = set()
    half_widths = {}
    for y in range(h):
        for x in range(w):
            in_top = ((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2 <= 1.0
            in_bot = ((x - cx) / bot_rx) ** 2 + ((y - bot_cy) / bot_ry) ** 2 <= 1.0
            in_cone = False
            if top_cy <= y <= bot_cy:
                t = (y - top_cy) / max(1.0, bot_cy - top_cy)
                hw = (top_rx - 0.35) * (1.0 - t) + bot_rx * t
                half_widths[y] = hw
                if abs(x - cx) <= hw:
                    in_cone = True
            if in_top or in_bot or in_cone:
                body_mask.add((x, y))

    # 2. Shade tapered brass thimble body and dimples
    collar_rx, collar_ry = top_rx + 0.1, top_ry + 0.75
    for (x, y) in body_mask:
        if is_mask_boundary(body_mask, x, y, w, h):
            put_px(img, x, y, brass[0])
            continue

        hw = half_widths.get(y, bot_rx)
        nx = (x - cx) / max(1.0, hw)
        ny = (y - top_cy) / max(1.0, (bot_cy + bot_ry) - top_cy)

        if nx < -0.68:
            idx = 3
        elif nx < -0.22:
            idx = 5 if ny < 0.48 else 4
        elif nx < 0.22:
            idx = 3
        elif nx < 0.62:
            idx = 2
        else:
            idx = 1

        if ny > 0.88:
            idx = max(1, idx - 1)

        # Dimpled thimble texture below the top brass collar
        in_collar_zone = ((x - cx) / collar_rx) ** 2 + ((y - (top_cy + 0.7)) / collar_ry) ** 2 <= 1.0
        far_from_edge = (
            (x - 1, y) in body_mask
            and (x + 1, y) in body_mask
            and (x, y + 1) in body_mask
            and not is_mask_boundary(body_mask, x - 1, y, w, h)
            and not is_mask_boundary(body_mask, x + 1, y, w, h)
        )
        if not in_collar_zone and far_from_edge:
            row = y - int(round(top_cy + top_ry))
            if row >= 0 and row % 2 == 0:
                shift = 1 if ((row // 2) % 2 == 1) else 0
                col_mod = (x - int(round(cx)) + shift) % 3
                if col_mod == 0:
                    idx = max(0, idx - 2)
                elif col_mod == 1 and idx >= 2:
                    idx = min(5, idx + 1)

        put_px(img, x, y, brass[idx])

    # 3. Brass rim lip and wide cream drumhead on top plane
    head_cy = top_cy - 0.15
    head_rx = top_rx - 1.25
    head_ry = top_ry - 0.95

    rim_mask = set()
    head_mask = set()
    for y in range(h):
        for x in range(w):
            d_rim = ((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2
            if d_rim <= 1.0:
                rim_mask.add((x, y))
                d_head = ((x - cx) / head_rx) ** 2 + ((y - head_cy) / head_ry) ** 2
                if d_head <= 1.0:
                    head_mask.add((x, y))

    # Underside crease & tension stitch lugs along front of brass collar
    for x in range(int(cx - top_rx), int(cx + top_rx + 2)):
        for y in range(int(top_cy), int(top_cy + top_ry + 2)):
            if (x, y) not in rim_mask and (x, y - 1) in rim_mask and (x, y) in body_mask:
                if not is_mask_boundary(body_mask, x, y, w, h):
                    if (x - int(cx)) % 3 == 0:
                        put_px(img, x, y, cream[4])
                    else:
                        put_px(img, x, y, brass[1])

    # Color brass rim
    for (x, y) in rim_mask:
        if (x, y) in head_mask:
            continue
        if is_mask_boundary(body_mask, x, y, w, h):
            put_px(img, x, y, brass[0])
        else:
            if (x - cx) + (y - top_cy) * 1.4 < -1.0:
                put_px(img, x, y, brass[5])
            elif (x - cx) < 2.5:
                put_px(img, x, y, brass[4])
            else:
                put_px(img, x, y, brass[3])

    # Color taut cream drumhead
    for (x, y) in head_mask:
        if is_mask_boundary(head_mask, x, y, w, h):
            if y < head_cy and x < cx + 1:
                put_px(img, x, y, cream[2])
            else:
                put_px(img, x, y, cream[3])
        else:
            lx = (x - (cx - head_rx * 0.28)) / head_rx
            ly = (y - (head_cy - head_ry * 0.28)) / head_ry
            ld = math.hypot(lx, ly)
            if ld < 0.45:
                put_px(img, x, y, cream[6])
            elif ld < 0.85:
                put_px(img, x, y, cream[5])
            elif ld < 1.25:
                put_px(img, x, y, cream[4])
            else:
                put_px(img, x, y, cream[3])


def make_thimble_kettledrums():
    """fa-fairy-thimble-kettledrums: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    foliage = PAL["foliage"]
    asphalt = PAL["asphalt"]

    # Ground contact shadows
    draw_shadow_oval(img, 9.5, 27.0, 7.8, 2.5, asphalt[0], asphalt[1])
    draw_shadow_oval(img, 22.0, 27.2, 7.2, 2.3, asphalt[0], asphalt[1])
    draw_shadow_oval(img, 15.8, 27.8, 4.5, 1.8, asphalt[0], asphalt[1])

    # Back elements of low twig frame
    back_twigs = [
        (2.0, 18.5, 1.2, 16.0, 19.2, 1.2),
        (16.0, 19.2, 1.2, 29.5, 19.5, 1.15),
        (6.0, 21.0, 1.1, 5.2, 26.2, 1.1),
        (25.0, 21.5, 1.1, 25.8, 26.2, 1.1),
    ]
    draw_twig_segments(img, back_twigs, wood, cut_ends=[(2, 18), (29, 19)])

    # Tiny leaf sprout on far-left twig tip
    leaf_px = [
        (1, 16, foliage[0]), (2, 16, foliage[0]),
        (1, 17, foliage[0]), (2, 17, foliage[5]), (3, 17, foliage[0]),
        (2, 18, foliage[3]),
    ]
    for lx, ly, col in leaf_px:
        put_px(img, lx, ly, col)

    # Two oversized brass thimble kettledrums (left larger bass, right slightly smaller treble)
    draw_single_thimble_drum(img, cx=9.5, top_cy=9.5, top_rx=7.5, top_ry=4.2, bot_cy=22.2, bot_rx=4.5, bot_ry=2.2)
    draw_single_thimble_drum(img, cx=22.5, top_cy=11.0, top_rx=6.5, top_ry=3.7, bot_cy=22.6, bot_rx=3.9, bot_ry=2.0)

    # Front cradling low twig frame and splayed feet
    front_twigs = [
        (2.8, 27.5, 1.25, 4.5, 22.8, 1.2),
        (4.5, 22.8, 1.15, 9.5, 24.3, 1.15),
        (9.5, 24.3, 1.15, 15.2, 22.0, 1.2),
        (15.6, 28.0, 1.3, 15.8, 20.8, 1.2),
        (15.8, 20.8, 1.1, 14.5, 19.2, 1.0),
        (15.8, 20.8, 1.1, 17.3, 19.6, 1.0),
        (16.2, 22.2, 1.2, 22.5, 24.5, 1.15),
        (22.5, 24.5, 1.15, 27.2, 23.0, 1.15),
        (27.2, 23.0, 1.2, 28.8, 27.5, 1.25),
    ]
    draw_twig_segments(img, front_twigs, wood, cut_ends=[(3, 28), (16, 28), (29, 28)])

    return img


def make_poppy_seed_dispenser():
    """fa-fairy-poppy-seed-dispenser: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w, h = img.size
    ochre = PAL["yellow"]
    green = PAL["green"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    cx = 13.0

    # 1. Contact shadow under wooden foot and front scoop
    draw_shadow_oval(img, cx, 27.5, 9.2, 2.6, asphalt[0], asphalt[1])
    draw_shadow_oval(img, cx, 28.5, 5.5, 2.0, asphalt[0], asphalt[1])

    # 2. Green wooden foot (pedestal base + upper cup socket)
    foot_mask = set()
    foot_hw = {}
    for y in range(18, 30):
        for x in range(3, 24):
            in_cup_top = ((x - cx) / 7.0) ** 2 + ((y - 20.4) / 2.5) ** 2 <= 1.0
            in_base_bot = ((x - cx) / 8.3) ** 2 + ((y - 26.2) / 2.7) ** 2 <= 1.0
            in_stem = False
            if 20 <= y <= 26:
                t = (y - 20.0) / 6.0
                # Turned wooden waist curve
                hw = 6.8 * (1.0 - t) + 8.1 * t - 1.3 * math.sin(math.pi * t)
                foot_hw[y] = hw
                if abs(x - cx) <= hw:
                    in_stem = True
            if in_cup_top or in_base_bot or in_stem:
                foot_mask.add((x, y))

    # Merge protruding front scoop outer silhouette into green wooden foot
    scoop_shell = set()
    for y in range(22, 30):
        for x in range(8, 19):
            if ((x - cx) / 4.7) ** 2 + ((y - 25.8) / 3.1) ** 2 <= 1.0:
                scoop_shell.add((x, y))
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        if is_mask_boundary(foot_mask, x, y, w, h):
            put_px(img, x, y, green[0])
        else:
            hw = foot_hw.get(y, 7.8)
            nx = (x - cx) / max(1.0, hw)
            if nx < -0.55:
                idx = 4
            elif nx < -0.15:
                idx = 5 if y in (20, 25) else 4
            elif nx < 0.25:
                idx = 3
            elif nx < 0.60:
                idx = 2
            else:
                idx = 1
            # Turned wood groove under upper socket lip
            if y == 23 and (x, y) not in scoop_shell and idx > 1:
                idx -= 1
            put_px(img, x, y, green[idx])

    # 3. Plump ochre poppy pod standing crown-up in the green wooden foot
    pod_cy = 14.6
    pod_rx, pod_ry = 7.7, 6.4
    pod_mask = set()
    for y in range(7, 22):
        for x in range(4, 22):
            in_globe = ((x - cx) / pod_rx) ** 2 + ((y - pod_cy) / pod_ry) ** 2 <= 1.0
            in_neck = (7 <= y <= 10) and (abs(x - cx) <= 4.1)
            if in_globe or in_neck:
                pod_mask.add((x, y))

    rib_angles = (-1.05, -0.52, 0.0, 0.52, 1.05)
    for (x, y) in pod_mask:
        if is_mask_boundary(pod_mask, x, y, w, h):
            put_px(img, x, y, ochre[0])
            continue

        # Sphere lighting from top-left
        dy_norm = (y - pod_cy) / pod_ry
        local_rx = pod_rx * math.sqrt(max(0.08, 1.0 - min(0.95, dy_norm * dy_norm)))
        nx = (x - cx) / max(1.0, local_rx)

        lx = (x - (cx - 2.6)) / pod_rx
        ly = (y - (pod_cy - 2.4)) / pod_ry
        ld = math.hypot(lx, ly)

        if y <= 9:
            # Pinched neck in shadow under overhanging crown
            idx = 2 if nx < 0.1 else 1
        else:
            if ld < 0.36:
                idx = 5
            elif ld < 0.72:
                idx = 4
            elif ld < 1.08:
                idx = 3
            elif ld < 1.38:
                idx = 2
            else:
                idx = 1

            # Subtle vertical poppy capsule ribs
            ang = math.asin(max(-1.0, min(1.0, nx)))
            for ra in rib_angles:
                if abs(ang - ra) < 0.09 and 10 <= y <= 19:
                    idx = max(1, idx - 1)
                    break

        put_px(img, x, y, ochre[idx])

    # Dark poppy pores tucked under the crown rim
    for px in (10, 12, 14, 16):
        put_px(img, px, 8, ochre[0])

    # Re-draw front arc of green wooden cup lip overlapping the pod base for 3/4 seating
    for y in range(20, 23):
        for x in range(6, 21):
            d_cup = ((x - cx) / 7.0) ** 2 + ((y - 20.3) / 2.4) ** 2
            if y >= 20 and 0.62 <= d_cup <= 1.05:
                if y == 20 and abs(x - cx) < 6.2:
                    put_px(img, x, y, green[0])
                elif y == 21 and abs(x - cx) < 6.4:
                    col = green[5] if x < cx - 1 else (green[4] if x < cx + 2 else green[2])
                    put_px(img, x, y, col)

    # 4. Scalloped star crown on top of poppy pod (3/4 top disk)
    crown_cy = 5.0
    crown_rx, crown_ry = 6.2, 2.8
    crown_mask = set()
    for y in range(1, 10):
        for x in range(5, 22):
            dx = (x - cx) / crown_rx
            dy = (y - crown_cy) / crown_ry
            ang = math.atan2(dy, dx)
            lobe = 0.94 + 0.10 * math.cos(8.0 * ang)
            if math.hypot(dx, dy) <= lobe:
                crown_mask.add((x, y))

    for (x, y) in crown_mask:
        if is_mask_boundary(crown_mask, x, y, w, h):
            put_px(img, x, y, ochre[0])
        else:
            dx = x - cx
            dy = (y - crown_cy) * (crown_rx / crown_ry)
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            spoke = math.cos(8.0 * ang)
            if dist < 1.1:
                put_px(img, x, y, ochre[1])
            elif spoke > 0.35:
                put_px(img, x, y, ochre[1] if y > crown_cy + 1 else ochre[2])
            else:
                put_px(img, x, y, ochre[5] if (dx + dy < 0.5) else ochre[4])

    # 5. Broad crank on the right side (steel hub & broad paddle arm + turned wooden handle)
    # Axle collar attached to right side of pod
    hub_mask = set()
    for y in range(13, 18):
        for x in range(20, 24):
            if ((x - 21.5) / 1.8) ** 2 + ((y - 15.5) / 2.1) ** 2 <= 1.0:
                hub_mask.add((x, y))
    for (x, y) in hub_mask:
        if is_mask_boundary(hub_mask, x, y, w, h):
            put_px(img, x, y, steel[0])
        else:
            put_px(img, x, y, steel[5] if y <= 15 else steel[3])

    # Broad crank arm angling up-right
    arm_mask = set()
    arm_off = {}
    ax0, ay0, ax1, ay1 = 22.2, 15.6, 26.8, 10.6
    adx, ady = ax1 - ax0, ay1 - ay0
    alen = math.hypot(adx, ady)
    anx, any_ = ady / alen, -adx / alen  # upper-left bevel normal (-0.7, -0.7)
    if anx * (-0.7) + any_ * (-0.7) < 0:
        anx, any_ = -anx, -any_

    for i in range(36):
        t = i / 35.0
        px_c = ax0 + adx * t
        py_c = ay0 + ady * t
        rad = 2.05  # broad 4-5px wide crank arm
        for py in range(7, 20):
            for px in range(19, 31):
                if math.hypot(px - px_c, py - py_c) <= rad:
                    arm_mask.add((px, py))
                    off = ((px - px_c) * anx + (py - py_c) * any_) / rad
                    arm_off[(px, py)] = max(arm_off.get((px, py), -2.0), off)

    for (x, y) in arm_mask:
        if is_mask_boundary(arm_mask, x, y, w, h):
            put_px(img, x, y, steel[0])
        else:
            off = arm_off[(x, y)]
            if off > 0.35:
                put_px(img, x, y, steel[6])
            elif off > -0.15:
                put_px(img, x, y, steel[4])
            else:
                put_px(img, x, y, steel[2])
    put_px(img, 23, 15, steel[1])  # crank axle pin

    # Wooden crank grip knob jutting out horizontally at top-right
    knob_mask = set()
    for y in range(8, 13):
        for x in range(26, 31):
            if ((x - 28.2) / 2.2) ** 2 + ((y - 10.3) / 1.7) ** 2 <= 1.0:
                knob_mask.add((x, y))
    for (x, y) in knob_mask:
        if is_mask_boundary(knob_mask, x, y, w, h):
            put_px(img, x, y, wood[0])
        elif y == 9:
            put_px(img, x, y, wood[6])
        elif y == 10:
            put_px(img, x, y, wood[5] if x < 29 else wood[4])
        else:
            put_px(img, x, y, wood[3])

    # 6. Front scoop basin and single black poppy seed
    # Small dark chute opening above scoop
    put_px(img, 12, 22, wood[0])
    put_px(img, 13, 22, wood[0])
    put_px(img, 14, 22, wood[0])
    put_px(img, 13, 23, wood[1])

    # Outer green rim of scoop and pale carved cedar wood hollow bowl
    bowl_mask = set()
    rim_scoop = set()
    for y in range(23, 29):
        for x in range(9, 18):
            d_out = ((x - cx) / 4.4) ** 2 + ((y - 25.6) / 2.6) ** 2
            d_in = ((x - cx) / 3.3) ** 2 + ((y - 25.4) / 1.9) ** 2
            if d_out <= 1.0:
                rim_scoop.add((x, y))
            if d_in <= 1.0:
                bowl_mask.add((x, y))

    for (x, y) in rim_scoop:
        if (x, y) in bowl_mask:
            continue
        if is_mask_boundary(foot_mask, x, y, w, h):
            put_px(img, x, y, green[0])
        elif y <= 25:
            put_px(img, x, y, green[5] if x < cx else green[4])
        else:
            put_px(img, x, y, green[3] if x < cx else green[2])

    for (x, y) in bowl_mask:
        if y == 24:
            put_px(img, x, y, cedar[4])
        elif x <= cx:
            put_px(img, x, y, cedar[6])
        else:
            put_px(img, x, y, cedar[5])

    # Single black seed resting cleanly inside the front scoop
    put_px(img, 13, 25, kuro[2])
    put_px(img, 14, 25, kuro[0])
    put_px(img, 13, 26, kuro[0])
    put_px(img, 14, 26, kuro[1])

    return img


def draw_grass_patch(img, blades, turf_cx, turf_cy, turf_rx, turf_ry):
    """Draw a 3/4 grass turf cushion and crisp pointed grass blades using the green ramp."""
    w, h = img.size
    green = PAL["green"]

    if turf_rx > 0 and turf_ry > 0:
        turf_mask = set()
        for y in range(max(0, int(turf_cy - turf_ry - 1)), min(h, int(turf_cy + turf_ry + 2))):
            for x in range(max(0, int(turf_cx - turf_rx - 1)), min(w, int(turf_cx + turf_rx + 2))):
                if ((x - turf_cx) / turf_rx) ** 2 + ((y - turf_cy) / turf_ry) ** 2 <= 1.0:
                    turf_mask.add((x, y))
        for (x, y) in turf_mask:
            if is_mask_boundary(turf_mask, x, y, w, h):
                put_px(img, x, y, green[0])
            else:
                if y < turf_cy - 0.5:
                    put_px(img, x, y, green[4] if x < turf_cx + 2 else green[3])
                elif y < turf_cy + 1.0:
                    put_px(img, x, y, green[3] if x < turf_cx else green[2])
                else:
                    put_px(img, x, y, green[1])

    # Individual pointed grass blades: (bx, by, height, lean_dx, shade_bias)
    for bx, by, bh, lean, bias in blades:
        for step in range(bh):
            t = step / max(1, bh - 1)
            px = int(round(bx + lean * (t ** 1.3)))
            py = by - step
            if step == bh - 1:
                put_px(img, px, py, green[min(5, 4 + bias)])
                if 0 <= py - 1 < h and img.getpixel((px, py - 1))[3] == 0:
                    put_px(img, px, py - 1, green[0])
            else:
                col = green[min(5, 3 + bias)] if step > bh // 2 else green[2 + max(0, bias)]
                put_px(img, px, py, col)
                put_px(img, px + 1, py, green[1] if step < bh // 2 else green[0])
                if img.getpixel((max(0, px - 1), py))[3] == 0:
                    put_px(img, px - 1, py, green[0])


def make_oak_leaf_bathtub_slide():
    """fa-fairy-oak-leaf-bathtub-slide: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    w, h = img.size
    foliage = PAL["foliage"]
    gold = PAL["yellow"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows (under forked twig, arching slide span, and grass landing)
    draw_shadow_oval(img, 8.5, 27.8, 5.8, 2.0, asphalt[0], asphalt[1])
    draw_shadow_oval(img, 20.5, 27.6, 8.5, 1.8, asphalt[1], asphalt[1])
    draw_shadow_oval(img, 37.5, 28.0, 8.5, 2.4, asphalt[0], asphalt[1])

    # 2. Back grass tufts (around base of forked twig & landing cushion on the right)
    left_blades = [
        (4, 27, 4, -1.0, 0),
        (6, 27, 3, -0.5, 1),
        (11, 27, 3, 1.0, 0),
        (13, 27, 4, 1.2, 1),
    ]
    draw_grass_patch(img, left_blades, 8.5, 27.0, 4.8, 1.6)

    right_back_blades = [
        (29, 25, 4, -1.2, 0),
        (32, 24, 5, -1.0, 1),
        (35, 24, 5, -0.4, 1),
        (38, 24, 5, 0.8, 1),
        (41, 24, 5, 1.2, 1),
        (44, 25, 4, 1.5, 0),
    ]
    draw_grass_patch(img, right_back_blades, 37.5, 26.5, 8.2, 2.6)

    # 3. Forked twig support: trunk, root spurs, and back fork prong (behind upper leaf)
    back_fork_twigs = [
        (5.5, 27.5, 1.2, 8.5, 25.2, 1.8),
        (11.5, 27.5, 1.2, 8.8, 25.2, 1.7),
        (8.6, 26.2, 2.0, 8.5, 16.5, 1.9),
        (8.5, 16.5, 1.8, 6.8, 10.0, 1.55),
        (6.8, 10.0, 1.55, 5.8, 3.8, 1.35),
        (6.2, 6.5, 1.1, 3.5, 5.0, 0.95),
    ]
    draw_twig_segments(img, back_fork_twigs, wood, cut_ends=[(6, 4), (3, 5)])

    # 4. Long lobed oak leaf curving from forked twig support down to the grass
    def oak_lobe_profile(u):
        if u < 0.85:
            # 4 plump rounded oak lobes with deep rounded U-sinuses
            phase = (u - 0.01) / 0.21
            wave = 0.5 * (1.0 - math.cos(2.0 * math.pi * phase))
            return 0.52 + 0.50 * (wave ** 0.72)
        else:
            # Rounded terminal oak leaf tip lobe
            ut = (u - 0.85) / 0.15
            return 0.82 * math.sin(math.pi * min(1.0, 0.14 + 0.86 * ut))

    trough_uv = {}  # (x, y) -> (s, v) where v in [-1 (back rim), 0 (central rib), +1 (front curled lip)]
    front_wall_pixels = {}  # (x, y) -> s
    rib_points = []
    lobe_crest_s = (0.115, 0.325, 0.535, 0.745)
    upper_lobe_tips = {}
    lower_lobe_tips = {}

    steps_s = 360
    for i in range(steps_s + 1):
        s = i / steps_s
        xr = 6.2 + 36.0 * s
        # Concave slide slope: steeper drop from twig fork, leveling smoothly onto grass
        yr = 8.2 + 16.8 * (1.0 - (1.0 - s) ** 1.65)
        rib_points.append((xr, yr, s))

        # Broad cupped bathtub head on left, sleek slide chute down to right
        basin_taper = 0.85 + 0.22 * math.sin(math.pi * min(1.0, s * 1.15 + 0.12))
        if s > 0.88:
            basin_taper *= max(0.25, math.sin(math.pi * 0.5 * (1.0 - s) / 0.12))

        lobe_b = oak_lobe_profile(s)
        lobe_f = oak_lobe_profile(min(0.99, max(0.0, s - 0.015)))

        back_dist = 6.4 * basin_taper * lobe_b
        front_dist = 4.2 * basin_taper * lobe_f

        # Lobes angle obliquely toward leaf tip in 3/4 top-down view
        bx = xr + 0.42 * back_dist
        by = yr - 1.00 * back_dist
        fx = xr - 0.16 * front_dist
        fy = yr + 0.95 * front_dist

        for idx_l, cs in enumerate(lobe_crest_s):
            if abs(s - cs) < 0.003:
                upper_lobe_tips[idx_l] = (xr, yr, bx, by)
                lower_lobe_tips[idx_l] = (xr, yr, fx, fy)

        # Sweep cross-section of concave top trough from back rim (v=-1) through rib (v=0) to front lip (v=+1)
        cross_steps = 28
        for j in range(cross_steps + 1):
            v = -1.0 + 2.0 * (j / cross_steps)
            if v <= 0.0:
                a = -v
                px_f = xr * (1.0 - a) + bx * a
                py_f = yr * (1.0 - a) + by * a
            else:
                a = v
                px_f = xr * (1.0 - a) + fx * a
                py_f = yr * (1.0 - a) + fy * a

            for oy in (0, 1):
                for ox in (0, 1):
                    px_i = int(math.floor(px_f)) + ox
                    py_i = int(math.floor(py_f)) + oy
                    if 0 <= px_i < w and 0 <= py_i < h:
                        if math.hypot(px_i - px_f, py_i - py_f) <= 0.82:
                            # Prefer v closer to interior/front lip for crisp shading
                            if (px_i, py_i) not in trough_uv or abs(v) < abs(trough_uv[(px_i, py_i)][1]):
                                trough_uv[(px_i, py_i)] = (s, v)

        # Outer 3/4 front face / curled underside thickness below front lip
        wall_h = (3.4 * (1.0 - 0.45 * s)) * (0.75 + 0.25 * lobe_f)
        if s > 0.93:
            wall_h *= (1.0 - s) / 0.07
        wall_steps = max(3, int(wall_h * 3))
        for k in range(1, wall_steps + 1):
            wt = k / wall_steps
            wx_f = fx
            wy_f = fy + wall_h * wt
            px_i = int(round(wx_f))
            py_i = int(round(wy_f))
            if 0 <= px_i < w and 0 <= py_i < h:
                front_wall_pixels[(px_i, py_i)] = s
                if px_i + 1 < w and wt < 0.85:
                    front_wall_pixels[(px_i + 1, py_i)] = s

    trough_mask = set(trough_uv.keys())
    wall_only_mask = set(front_wall_pixels.keys()) - trough_mask
    total_leaf_mask = trough_mask | wall_only_mask

    # Golden petiole (leaf stem) jutting out top-left into the twig fork
    petiole_mask = set()
    for px, py in ((3, 7), (4, 7), (5, 7), (6, 8), (4, 8), (5, 8)):
        petiole_mask.add((px, py))
    for (px, py) in petiole_mask:
        if is_mask_boundary(petiole_mask | total_leaf_mask, px, py, w, h):
            put_px(img, px, py, gold[0])
        else:
            put_px(img, px, py, gold[4] if py == 7 else gold[3])

    # Shade entire oak leaf trough and outer 3/4 front face
    for (x, y) in total_leaf_mask:
        if is_mask_boundary(total_leaf_mask, x, y, w, h):
            put_px(img, x, y, foliage[0])
            continue

        if (x, y) in wall_only_mask:
            # Front/underside outer wall of curled oak leaf
            if (x, y - 1) in trough_mask:
                put_px(img, x, y, foliage[2])
            elif (x, y + 1) not in total_leaf_mask or is_mask_boundary(total_leaf_mask, x, y + 1, w, h):
                put_px(img, x, y, foliage[1])
            else:
                put_px(img, x, y, foliage[2] if x < 22 else foliage[1])
        else:
            s, v = trough_uv[(x, y)]
            # Upturned front curled lip of the bathtub-slide catches top-left light
            is_front_lip = ((x, y + 1) in wall_only_mask) or (v > 0.76)
            if is_front_lip:
                put_px(img, x, y, foliage[6] if s < 0.45 else foliage[5])
            elif v < -0.68:
                put_px(img, x, y, foliage[6] if s < 0.70 else foliage[5])
            elif v < -0.25:
                put_px(img, x, y, foliage[5])
            elif v < 0.12:
                put_px(img, x, y, foliage[4])
            else:
                # Concave hollow shadow inside curled front wall
                put_px(img, x, y, foliage[3])

    # Subtle branching lateral veins into the rounded oak lobes
    for idx_l, (rx0, ry0, bx1, by1) in upper_lobe_tips.items():
        for step in range(1, 5):
            vt = step / 5.5
            vx = int(round(rx0 + (bx1 - rx0) * vt))
            vy = int(round(ry0 + (by1 - ry0) * vt))
            if (vx, vy) in trough_mask and not is_mask_boundary(total_leaf_mask, vx, vy, w, h):
                put_px(img, vx, vy, gold[3] if step <= 2 else foliage[6])

    for idx_l, (rx0, ry0, fx1, fy1) in lower_lobe_tips.items():
        for step in range(1, 3):
            vt = step / 4.2
            vx = int(round(rx0 + (fx1 - rx0) * vt))
            vy = int(round(ry0 + (fy1 - ry0) * vt))
            if (vx, vy) in trough_mask and not is_mask_boundary(total_leaf_mask, vx, vy, w, h):
                put_px(img, vx, vy, gold[2])

    # Gleaming golden central rib following the full slope of the slide
    rib_by_x = {}
    for xr, yr, s in rib_points:
        xi = int(round(xr))
        if 6 <= xi <= 41:
            rib_by_x[xi] = (yr, s)

    for xi in sorted(rib_by_x.keys()):
        yr, s = rib_by_x[xi]
        yi = int(round(yr))
        if (xi, yi) in total_leaf_mask and not is_mask_boundary(total_leaf_mask, xi, yi, w, h):
            top_gold = gold[5] if s < 0.30 else (gold[4] if s < 0.78 else gold[3])
            put_px(img, xi, yi, top_gold)
        if s < 0.90 and (xi, yi + 1) in total_leaf_mask and not is_mask_boundary(total_leaf_mask, xi, yi + 1, w, h):
            bot_gold = gold[3] if s < 0.55 else gold[2]
            put_px(img, xi, yi + 1, bot_gold)

    # 5. Front prong of the forked twig support cradling the near side of the oak-leaf basin
    front_fork_twigs = [
        (8.6, 18.0, 1.8, 10.8, 15.0, 1.55),
        (10.8, 15.0, 1.5, 12.6, 12.2, 1.35),
    ]
    draw_twig_segments(img, front_fork_twigs, wood, cut_ends=[(13, 12)])

    # 6. Foreground grass blades framing the bottom landing tip of the slide
    front_landing_blades = [
        (33, 28, 4, -0.8, 0),
        (36, 29, 4, -0.5, 1),
        (39, 29, 4, 0.5, 1),
        (42, 29, 4, 1.0, 1),
        (45, 28, 4, 1.2, 0),
    ]
    draw_grass_patch(img, front_landing_blades, 0, 0, 0, 0)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-thimble-kettledrums", (32, 32), make_thimble_kettledrums()),
        ("fa-fairy-poppy-seed-dispenser", (32, 32), make_poppy_seed_dispenser()),
        ("fa-fairy-oak-leaf-bathtub-slide", (48, 32), make_oak_leaf_bathtub_slide()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()