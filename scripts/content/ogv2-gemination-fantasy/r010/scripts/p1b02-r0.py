import math
import os
from pathlib import Path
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
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def in_ellipse(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> bool:
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def ellipse_val(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> float:
    return math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)


def dist_to_polyline(px: float, py: float, pts: list[tuple[float, float]]) -> tuple[float, float, float]:
    best_d = 1e9
    best_vx, best_vy = 0.0, 0.0
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        dx, dy = x2 - x1, y2 - y1
        l2 = dx * dx + dy * dy
        if l2 == 0:
            t = 0.0
        else:
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
        cx = x1 + t * dx
        cy = y1 + t * dy
        vx, vy = px - cx, py - cy
        d = math.hypot(vx, vy)
        if d < best_d:
            best_d = d
            best_vx, best_vy = vx, vy
    return best_d, best_vx, best_vy


def draw_alchemical_pelican() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    teal = PAL["teal"]
    glass = PAL["glass"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cedar = PAL["cedar"]

    # 1. Soft opaque contact shadow under the flat cork foot
    for y in range(28, 32):
        for x in range(5, 27):
            d = ellipse_val(x, y, 15.8, 29.3, 9.6, 2.0)
            if d <= 1.0:
                put(img, x, y, ink[0] if d < 0.78 else ink[1])

    # 2. Flat 3/4 cork foot (visible top ring plane + front rim)
    foot_mask = set()
    for y in range(25, 31):
        for x in range(7, 25):
            if in_ellipse(x, y, 15.5, 26.8, 8.4, 2.1) or in_ellipse(x, y, 15.5, 28.1, 8.4, 2.1):
                foot_mask.add((x, y))
            elif 26.8 <= y <= 28.1 and abs(x - 15.5) <= 8.4:
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        is_edge = any((x + dx, y + dy) not in foot_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, cedar[0])
        else:
            if y <= 27:
                # 3/4 top plane of cork pad
                if x < 12:
                    col = cedar[6] if (x + y) % 3 == 0 else cedar[5]
                elif x < 18:
                    col = cedar[4]
                else:
                    col = cedar[3]
            else:
                # Front vertical thickness of flat cork foot
                if x < 12:
                    col = cedar[4]
                elif x < 18:
                    col = cedar[3] if (x + y) % 2 == 0 else cedar[2]
                else:
                    col = cedar[1]
            put(img, x, y, col)

    # 3. Central Pelican Vessel Mask (Bulb head, neck, bulbous belly)
    belly_mask = set()
    neck_mask = set()
    bulb_mask = set()

    for y in range(13, 28):
        for x in range(8, 24):
            if in_ellipse(x, y, 15.5, 20.6, 7.6, 6.7):
                belly_mask.add((x, y))

    for y in range(10, 15):
        for x in range(13, 19):
            neck_mask.add((x, y))

    for y in range(4, 11):
        for x in range(10, 22):
            if in_ellipse(x, y, 15.5, 7.4, 5.4, 3.3):
                bulb_mask.add((x, y))

    # Mouth lip collar at y=3..5
    lip_mask = set()
    for y in range(3, 6):
        for x in range(12, 20):
            if in_ellipse(x, y, 15.5, 4.1, 3.6, 1.3):
                lip_mask.add((x, y))

    # Two thick looping teal glass side tubes
    left_pts = [
        (12.2, 9.2),
        (8.2, 8.0),
        (4.6, 9.4),
        (3.0, 12.8),
        (3.0, 17.5),
        (4.8, 20.6),
        (8.8, 21.6),
    ]
    right_pts = [(31.0 - px, py) for (px, py) in left_pts]

    tube_info = {}
    for y in range(6, 25):
        for x in range(1, 31):
            dl, vxl, vyl = dist_to_polyline(x, y, left_pts)
            dr, vxr, vyr = dist_to_polyline(x, y, right_pts)
            if dl <= 2.15:
                tube_info[(x, y)] = ("L", dl, vxl, vyl)
            elif dr <= 2.15:
                tube_info[(x, y)] = ("R", dr, vxr, vyr)

    # Explicitly protect clear side openings so both loops leave crisp transparent windows
    clear_windows = set()
    for y in range(11, 19):
        for x in range(6, 26):
            if (x, y) not in belly_mask and (x, y) not in neck_mask and (x, y) not in bulb_mask:
                if 6 <= x <= 12 or 19 <= x <= 25:
                    if y <= 17 or (7 <= x <= 8) or (23 <= x <= 24):
                        if (x, y) not in tube_info:
                            clear_windows.add((x, y))

    vessel_all = belly_mask | neck_mask | bulb_mask | lip_mask | set(tube_info.keys())

    # 4. Draw Belly (Teal glass upper shoulder + 3/4 amber liquid meniscus + glowing amber body)
    for (x, y) in sorted(belly_mask):
        is_outer = any((x + dx, y + dy) not in vessel_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        in_amber = y >= 17 or in_ellipse(x, y, 15.5, 17.3, 6.2, 1.8)

        if is_outer:
            put(img, x, y, orange[0] if y >= 18 else teal[0])
            continue

        # 3/4 Top plane of the amber liquid inside the glass belly
        meniscus_d = ellipse_val(x, y, 15.5, 17.2, 6.0, 1.65)
        if meniscus_d <= 1.0:
            if y == 18 or meniscus_d > 0.72:
                col = yellow[5] if x < 16 else orange[5]
            elif y == 16:
                col = orange[3] if x > 16 else orange[4]
            else:
                col = orange[5] if x < 16 else orange[4]
            put(img, x, y, col)
        elif not in_amber:
            # Upper teal glass dome above the amber liquid
            if x < 13:
                col = teal[4] if y < 16 else teal[3]
            elif x < 18:
                col = teal[3] if y < 15 else teal[2]
            else:
                col = teal[1]
            put(img, x, y, col)
        else:
            # Volume-shaded amber belly with glass thickness & bounce light
            hd = math.hypot((x - 12.4), (y - 20.0) * 1.05)
            ed = ellipse_val(x, y, 15.5, 20.6, 7.6, 6.7)
            if ed > 0.80 and x > 17 and y > 22:
                col = orange[3]  # Refractive bottom-right glass bounce light
            elif hd < 2.2:
                col = yellow[5]
            elif hd < 4.0:
                col = orange[5]
            elif hd < 6.0:
                col = orange[4]
            elif hd < 7.8:
                col = orange[3]
            elif hd < 9.5:
                col = orange[2]
            else:
                col = orange[1]
            put(img, x, y, col)

    # Belly glass specular highlight (top-left)
    put(img, 10, 19, glass[6])
    put(img, 10, 20, glass[6])
    put(img, 10, 21, teal[5])
    put(img, 11, 18, glass[6])

    # Belly shadow cast onto cork foot seam
    for x in range(10, 22):
        if (x, 27) in belly_mask:
            put(img, x, 27, orange[0])

    # 5. Draw Teal Glass Neck, Bulb Head, and Mouth Collar
    for (x, y) in sorted(neck_mask | bulb_mask | lip_mask):
        if (x, y) in belly_mask and y >= 14:
            continue
        is_outer = any((x + dx, y + dy) not in vessel_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer and y > 3:
            put(img, x, y, teal[0])
            continue

        if (x, y) in lip_mask:
            if x in (12, 19) or y == 3:
                col = teal[0]
            elif x <= 15:
                col = teal[5] if y == 4 else teal[4]
            else:
                col = teal[3] if y == 4 else teal[2]
            put(img, x, y, col)
        elif (x, y) in bulb_mask:
            hd = math.hypot(x - 13.0, (y - 6.0) * 1.2)
            if hd < 1.7:
                col = glass[6]
            elif hd < 3.2:
                col = teal[5]
            elif hd < 4.8:
                col = teal[4]
            elif hd < 6.4:
                col = teal[3]
            elif hd < 7.8:
                col = teal[2]
            else:
                col = teal[1]
            put(img, x, y, col)
        else:
            # Neck cylinder shading
            if x == 14:
                col = teal[4]
            elif x == 15:
                col = teal[3]
            elif x == 16:
                col = teal[2]
            else:
                col = teal[1]
            put(img, x, y, col)

    # 6. Draw Two Thick Teal Glass Looping Tubes
    for (x, y), (side, d, vx, vy) in tube_info.items():
        # Blend cleanly into bulb/neck and belly walls
        if (x, y) in belly_mask and ((9 < x < 22) or y > 23):
            continue
        if (x, y) in bulb_mask and 11 < x < 20:
            continue

        is_outer = any((x + dx, y + dy) not in vessel_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            put(img, x, y, teal[0])
        else:
            # Light normal along tube cross-section (top-left light)
            light_dot = (-0.72 * vx - 0.72 * vy)
            if side == "R":
                light_dot -= 0.18  # Right tube slightly more shaded overall
            if light_dot > 0.68:
                col = teal[5]
            elif light_dot > 0.12:
                col = teal[4]
            elif light_dot > -0.45:
                col = teal[3]
            elif light_dot > -0.95:
                col = teal[2]
            else:
                col = teal[1]
            put(img, x, y, col)

    # Specular gleams on upper tube arches + warm amber condensate returning into belly
    for gx, gy in ((6, 8), (7, 8), (4, 11), (24, 8), (25, 8)):
        put(img, gx, gy, glass[6])
    for ax, ay, acol in (
        (6, 21, orange[4]),
        (7, 21, orange[4]),
        (8, 21, orange[5]),
        (8, 22, orange[3]),
        (25, 21, orange[3]),
        (24, 21, orange[3]),
        (23, 21, orange[4]),
        (23, 22, orange[2]),
    ):
        put(img, ax, ay, acol)

    # 7. Cork Stopper in top glass mouth (3/4 top ellipse + front taper)
    for x in range(14, 18):
        put(img, x, 1, cedar[0])
    put(img, 13, 2, cedar[0])
    put(img, 14, 2, cedar[6])
    put(img, 15, 2, cedar[6])
    put(img, 16, 2, cedar[5])
    put(img, 17, 2, cedar[4])
    put(img, 18, 2, cedar[0])

    put(img, 13, 3, cedar[0])
    put(img, 14, 3, cedar[4])
    put(img, 15, 3, cedar[3])
    put(img, 16, 3, cedar[3])
    put(img, 17, 3, cedar[2])
    put(img, 18, 3, cedar[0])

    # Guarantee clear transparent side windows
    for (wx, wy) in clear_windows:
        if (wx, wy) not in vessel_all and (wx, wy) not in foot_mask:
            put(img, wx, wy, TRANSPARENT)

    return img


def draw_terracotta_pan(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    wall_h: int,
    ramp: list[tuple[int, int, int, int]],
    shadow_col: tuple[int, int, int, int],
) -> set[tuple[int, int]]:
    # Contact shadow
    for y in range(int(cy), img.height):
        for x in range(max(0, int(cx - rx - 1)), min(img.width, int(cx + rx + 3))):
            if in_ellipse(x, y, cx + 0.8, cy + wall_h + 0.6, rx * 0.96, ry * 0.92):
                if img.getpixel((x, y))[3] == 0:
                    put(img, x, y, shadow_col)

    pan_mask = set()
    top_mask = set()
    for y in range(max(0, int(cy - ry - 2)), min(img.height, int(cy + ry + wall_h + 2))):
        for x in range(max(0, int(cx - rx - 2)), min(img.width, int(cx + rx + 2))):
            if in_ellipse(x, y, cx, cy, rx, ry):
                top_mask.add((x, y))
                pan_mask.add((x, y))
            else:
                for dy in range(1, wall_h + 1):
                    if in_ellipse(x, y, cx, cy + dy, rx * (1.0 - 0.02 * dy), ry):
                        pan_mask.add((x, y))
                        break

    for (x, y) in pan_mask:
        is_edge = any((x + dx, y + dy) not in pan_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, ramp[0])
        elif (x, y) not in top_mask:
            # Exterior front wall of low terracotta pan
            rel_x = (x - cx) / rx
            if rel_x < -0.35:
                col = ramp[4]
            elif rel_x < 0.2:
                col = ramp[3]
            elif rel_x < 0.6:
                col = ramp[2]
            else:
                col = ramp[1]
            put(img, x, y, col)
        else:
            # Top rim plane
            rel_x = (x - cx) / rx
            rel_y = (y - cy) / ry
            if rel_x < 0.15 and rel_y > 0.45:
                col = ramp[-1]
            elif rel_x < 0.35:
                col = ramp[-2]
            elif rel_x < 0.7:
                col = ramp[-3]
            else:
                col = ramp[-4]
            put(img, x, y, col)

    # Return interior basin mask
    basin_mask = set()
    irx = rx - 1.7
    iry = ry - 1.15
    for (x, y) in top_mask:
        if in_ellipse(x, y, cx, cy + 0.15, irx, iry):
            basin_mask.add((x, y))

    # Inner terracotta back wall (1px vertical drop inside rim)
    for (x, y) in basin_mask:
        if (x, y - 1) not in basin_mask:
            rel_x = (x - cx) / irx
            put(img, x, y, ramp[2] if rel_x < 0.1 else ramp[1])

    sediment_mask = {(x, y) for (x, y) in basin_mask if (x, y - 1) in basin_mask}
    return sediment_mask


def draw_chalk_settling_pans() -> Image.Image:
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = PAL["ink"]
    brick = PAL["brick"]
    red = PAL["red"]
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    cream = PAL["cream"]

    # 1. Back-left terracotta pan (milky wet chalk suspension)
    sed_bl = draw_terracotta_pan(img, cx=8.8, cy=4.5, rx=7.8, ry=3.3, wall_h=2, ramp=brick, shadow_col=ink[0])
    for (x, y) in sed_bl:
        d = ellipse_val(x, y, 8.5, 5.0, 5.8, 2.2)
        if (x, y - 1) not in sed_bl and x < 10:
            col = coolwhite[2]
        elif d < 0.42:
            col = white[6] if x < 9 else coolwhite[5]
        elif d < 0.75:
            col = coolwhite[4]
        else:
            col = coolwhite[3]
        put(img, x, y, col)

    # 2. Back-right terracotta pan (thickened drying cream chalk)
    sed_br = draw_terracotta_pan(img, cx=22.4, cy=4.5, rx=7.6, ry=3.3, wall_h=2, ramp=brick, shadow_col=ink[0])
    for (x, y) in sed_br:
        d = ellipse_val(x, y, 22.2, 5.0, 5.6, 2.2)
        if (x, y - 1) not in sed_br:
            col = cream[3]
        elif d < 0.5:
            col = cream[6]
        elif x < 23:
            col = cream[5]
        else:
            col = cream[4]
        put(img, x, y, col)
    # Subtle early drying cracks in back-right pan
    for cx_p, cy_p in ((21, 5), (22, 5), (22, 6), (25, 5)):
        if (cx_p, cy_p) in sed_br:
            put(img, cx_p, cy_p, cream[1])

    # 3. Foremost overlapping red-rimmed terracotta pan
    sed_front = draw_terracotta_pan(img, cx=16.0, cy=8.2, rx=10.6, ry=3.9, wall_h=3, ramp=red, shadow_col=ink[0])

    # Base pale chalk sediment inside foremost red rim
    for (x, y) in sed_front:
        top_tuck = (x, y - 1) not in sed_front
        if top_tuck:
            col = white[3] if x < 18 else white[2]
        elif x < 14:
            col = white[5]
        elif x < 20:
            col = cream[6] if (x + y) % 3 == 0 else white[5]
        else:
            col = white[4]
        put(img, x, y, col)

    # Broad polygonal chalk plates divided by crisp dark fissure cracks
    crack_coords = [
        # Left-center fissure
        (12, 7), (13, 8), (13, 9), (12, 10), (11, 11),
        # Left horizontal branch
        (8, 9), (9, 9), (10, 9), (11, 9), (12, 9),
        # Central transverse fissure
        (14, 8), (15, 8), (16, 9), (17, 9), (18, 8),
        # Right-center fissure
        (19, 7), (19, 8), (20, 9), (20, 10), (21, 11),
        # Right minor spur
        (21, 9), (22, 9), (23, 8),
    ]
    crack_set = {(x, y) for (x, y) in crack_coords if (x, y) in sed_front}

    for (x, y) in crack_set:
        # Deepest junction nodes slightly darker
        is_junction = sum(((x + dx, y + dy) in crack_set) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))) >= 3
        put(img, x, y, cream[0] if is_junction else white[0])

    # Bright top-left raised plate edges on each broad chalk slab
    for (x, y) in sed_front:
        if (x, y) in crack_set:
            continue
        if (x - 1, y) in crack_set or (x, y - 1) in crack_set:
            put(img, x, y, white[6])

    # Extra pale sheen on central chalk plates
    for px, py in ((9, 7), (10, 8), (15, 7), (16, 7), (15, 10), (16, 10), (21, 7), (22, 8)):
        if (px, py) in sed_front and (px, py) not in crack_set:
            put(img, px, py, white[6])

    return img


def draw_wood_block(
    img: Image.Image,
    mask: set[tuple[int, int]],
    wood: list[tuple[int, int, int, int]],
    top_y_max: int,
    right_side_dark: bool = False,
) -> None:
    for (x, y) in mask:
        is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, wood[0])
        else:
            is_top = (x, y - 1) not in mask or (y - 1 <= top_y_max and (x, y - 2) not in mask)
            if is_top:
                col = wood[5] if right_side_dark else wood[6]
            else:
                base_idx = 3 if right_side_dark else 4
                if (x + y * 2) % 4 == 0:
                    base_idx -= 1
                col = wood[max(1, base_idx)]
            put(img, x, y, col)


def draw_reagent_jar_cradle() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    green = PAL["green"]
    cedar = PAL["cedar"]

    # 1. Ground contact shadows under both forked oak feet and front crossbar
    for y in range(25, 31):
        for x in range(1, 31):
            in_left_sh = in_ellipse(x, y, 5.2, 28.0, 4.4, 2.2) or in_ellipse(x, y, 2.8, 24.8, 2.3, 1.4)
            in_right_sh = in_ellipse(x, y, 26.2, 28.0, 4.4, 2.2) or in_ellipse(x, y, 28.5, 24.8, 2.3, 1.4)
            in_mid_sh = in_ellipse(x, y, 15.5, 27.6, 8.5, 1.8)
            if in_left_sh or in_right_sh or in_mid_sh:
                edge_sh = y == 30 or x in (1, 30)
                put(img, x, y, ink[1] if edge_sh else ink[0])

    # 2. Rear splayed heels & rear fork prongs of the two oak feet
    left_rear_mask = set()
    right_rear_mask = set()
    # Rear splayed heels on ground (3/4 depth behind front feet)
    for y in range(21, 26):
        for x in range(1, 5):
            left_rear_mask.add((x, y))
        for x in range(27, 31):
            right_rear_mask.add((x, y))
    # Rear upper fork prongs cradling the carboy
    for y in range(8, 18):
        for x in range(4, 8):
            if not (y == 8 and x in (4, 7)):
                left_rear_mask.add((x, y))
        for x in range(24, 28):
            if not (y == 8 and x in (24, 27)):
                right_rear_mask.add((x, y))

    draw_wood_block(img, left_rear_mask, wood, top_y_max=10, right_side_dark=False)
    draw_wood_block(img, right_rear_mask, wood, top_y_max=10, right_side_dark=True)

    # 3. Tilted Wicker-Sheathed Green Carboy Body (x=7..24, y=2..21)
    carboy_mask = set()
    for y in range(2, 22):
        for x in range(7, 25):
            # Broad rounded upper/rear belly tapering forward toward front neck
            in_upper = in_ellipse(x, y, 15.5, 10.6, 8.4, 8.4)
            in_taper = in_ellipse(x, y, 15.5, 15.6, 7.1, 5.4)
            if in_upper or in_taper:
                carboy_mask.add((x, y))

    for (x, y) in sorted(carboy_mask):
        is_edge = any((x + dx, y + dy) not in carboy_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))

        # 3/4 forward-tilted basket opening revealing the green glass shoulder
        collar_d = ellipse_val(x, y, 15.5, 16.0, 6.2, 4.3)
        in_glass_dome = collar_d < 0.86
        in_braided_collar = 0.86 <= collar_d <= 1.08 and y >= 10

        if is_edge:
            put(img, x, y, green[0] if (in_glass_dome and y >= 18) else straw[0])
            continue

        # 3D sphere lighting normal (top-left light)
        nx = (x - 15.5) / 8.5
        ny = (y - 10.8) / 8.5
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        light = -0.58 * nx - 0.62 * ny + 0.53 * nz

        if in_glass_dome:
            # Exposed glossy emerald-green carboy glass shoulder
            if collar_d > 0.74:
                col = green[0] if y < 15 else green[1]  # Shadow tucked under wicker collar
            else:
                spec_d = math.hypot(x - 12.2, (y - 14.2) * 1.15)
                if spec_d < 1.8:
                    col = green[5]
                elif spec_d < 3.4 or light > 0.42:
                    col = green[4]
                elif light > 0.12:
                    col = green[3]
                elif light > -0.18:
                    col = green[2]
                else:
                    # Subtle bottom-right bottle reflection
                    col = green[3] if (18 <= x <= 19 and 17 <= y <= 18) else green[1]
            put(img, x, y, col)
        elif in_braided_collar:
            # Thick braided wicker rim hugging the green glass shoulder
            twist = (x + y) % 2 == 0
            if light > 0.35:
                col = straw[5] if twist else straw[4]
            elif light > 0.0:
                col = straw[4] if twist else straw[2]
            else:
                col = straw[2] if twist else straw[1]
            put(img, x, y, col)
        else:
            # Woven straw wicker basket sheath (top plane + curved flanks)
            weave_brick = ((x // 2) + y) % 2 == 0
            rib_line = x in (10, 15, 20) and (y % 2 == 0)
            if light > 0.55:
                idx = 5 if weave_brick else 4
            elif light > 0.25:
                idx = 4 if weave_brick else 3
            elif light > -0.05:
                idx = 3 if weave_brick else 2
            else:
                idx = 2 if weave_brick else 1
            if rib_line:
                idx = min(5, idx + 1)
            put(img, x, y, straw[idx])

    # 4. Front Fork Prongs & Splayed Front Feet of the Two Oak Stands
    left_front_oak = set()
    right_front_oak = set()

    # Outer-front fork horns forming a clear V-fork with the rear prongs
    for y in range(11, 20):
        x_shift = (y - 11) // 3
        for dx in range(4):
            lx = 1 + x_shift + dx
            if not (y == 11 and dx in (0, 3)):
                left_front_oak.add((lx, y))
            rx = 30 - x_shift - dx
            if not (y == 11 and dx in (0, 3)):
                right_front_oak.add((rx, y))

    # Sturdy lower posts & notched/forked front feet resting on ground
    for y in range(18, 30):
        for x in range(3, 8):
            if y == 29 and x in (3, 7):
                continue
            left_front_oak.add((x, y))
        for x in range(24, 29):
            if y == 29 and x in (24, 28):
                continue
            right_front_oak.add((x, y))

    draw_wood_block(img, left_front_oak, wood, top_y_max=13, right_side_dark=False)
    draw_wood_block(img, right_front_oak, wood, top_y_max=13, right_side_dark=True)

    # Highlight top surfaces of front feet toes (y=24..25)
    for x in range(4, 7):
        put(img, x, 24, wood[6])
        put(img, x, 25, wood[5])
    for x in range(25, 28):
        put(img, x, 24, wood[5])
        put(img, x, 25, wood[4])

    # 5. Low Front Oak Crossbar spanning between the two forked oak feet (y=21..25)
    for x in range(6, 26):
        put(img, x, 21, wood[0])
        put(img, x, 25, wood[0])
        in_neck_shadow = 11 <= x <= 20
        if in_neck_shadow:
            put(img, x, 22, wood[2])
            put(img, x, 23, wood[1])
            put(img, x, 24, wood[1])
        elif x < 11:
            put(img, x, 22, wood[6])  # Lit top plane of crossbar
            put(img, x, 23, wood[4])  # Front face
            put(img, x, 24, wood[3])
        else:
            put(img, x, 22, wood[5])  # Top plane right
            put(img, x, 23, wood[3])  # Front face right
            put(img, x, 24, wood[2])

    # Crossbar mortise tenon pins on outer oak posts
    put(img, 5, 23, wood[2])
    put(img, 4, 23, wood[5])
    put(img, 26, 23, wood[1])
    put(img, 27, 23, wood[4])

    # 6. Short Corked Green Glass Neck Jutting Forward Over the Low Front Crossbar
    # Short green glass neck cylinder (y=19..22, x=13..18)
    for y in range(19, 23):
        put(img, 13, y, green[0])
        put(img, 14, y, green[4])
        put(img, 15, y, green[3])
        put(img, 16, y, green[2])
        put(img, 17, y, green[1])
        put(img, 18, y, green[0])

    # Flared green glass lip collar jutting directly over crossbar top (y=21..24, x=12..19)
    for y in range(21, 25):
        for x in range(12, 20):
            if in_ellipse(x, y, 15.5, 22.6, 3.8, 1.8):
                if x in (12, 19) or (y == 21 and x in (13, 18)):
                    col = green[0]
                elif x <= 14:
                    col = green[5] if y <= 22 else green[4]
                elif x <= 16:
                    col = green[4] if y == 21 else green[3]
                else:
                    col = green[2] if y <= 22 else green[1]
                put(img, x, y, col)

    # Cork stopper jutting out of the green neck over the front face of crossbar (y=23..27)
    cork_mask = set()
    for y in range(23, 28):
        for x in range(13, 19):
            if (y in (23, 27) and x in (13, 18)):
                continue
            cork_mask.add((x, y))

    for (x, y) in cork_mask:
        is_cork_edge = any((x + dx, y + dy) not in cork_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_cork_edge:
            put(img, x, y, cedar[0])
        else:
            if y == 24:
                col = cedar[6] if x <= 15 else cedar[5]  # Tilted top cylinder of cork
            elif y == 25:
                col = cedar[5] if x == 14 else (cedar[4] if x == 15 else cedar[3])
            else:
                col = cedar[3] if x <= 15 else cedar[2]  # Circular front end-face of cork
            put(img, x, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} found at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Off-palette color {(r, g, b)} found at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(1337)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-alchemical-pelican", (32, 32), draw_alchemical_pelican()),
        ("fa-chalk-settling-pans", (32, 16), draw_chalk_settling_pans()),
        ("fa-reagent-jar-cradle", (32, 32), draw_reagent_jar_cradle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()