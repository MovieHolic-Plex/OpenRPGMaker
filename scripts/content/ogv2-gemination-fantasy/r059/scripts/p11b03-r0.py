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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {rgb for cols in PAL.values() for rgb in cols}


def px(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def draw_oval_shadow(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float, outer_rgb: tuple[int, int, int], inner_rgb: tuple[int, int, int]
) -> None:
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.48:
                px(img, x, y, inner_rgb)
            elif d <= 1.0:
                px(img, x, y, outer_rgb)


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def build_bottle_bottom_skylamp() -> Image.Image:
    """Hanging dome lamp: iron ring frame holding many small green bottle bottoms, top chain, warm light inside."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    green = PAL["green"]
    foliage = PAL["foliage"]
    teal = PAL["teal"]
    midori = PAL["midori"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Small opaque floor shadow below hanging lamp (gap at y=26..28 shows suspension)
    draw_oval_shadow(img, 15.5, 29.5, 5.6, 1.2, asphalt[1], ink[0])

    # 2. Warm glowing light inside / lower bulb diffuser peeking underneath the iron ring (y=21..25)
    for y in range(20, 26):
        for x in range(8, 24):
            nd = math.sqrt(((x - 15.5) / 6.8) ** 2 + ((y - 21.8) / 3.6) ** 2)
            if nd <= 1.0:
                if nd > 0.83:
                    px(img, x, y, orange[1] if x > 16 or y >= 24 else orange[2])
                elif nd > 0.64:
                    px(img, x, y, orange[3] if x > 17 else orange[4])
                elif nd > 0.42:
                    px(img, x, y, yellow[4])
                elif nd > 0.22:
                    px(img, x, y, yellow[5])
                else:
                    px(img, x, y, cream[6])

    # 3. Dome filled with 13 small circular green glass bottle bottoms (y=7..20)
    bottles = [
        # Upper tier (3 small bottle bottoms)
        (11.0, 9.3),
        (15.5, 8.9),
        (20.0, 9.3),
        # Middle tier (4 small bottle bottoms)
        (7.8, 13.1),
        (12.8, 12.6),
        (18.2, 12.6),
        (23.2, 13.1),
        # Lower front tier above iron ring (6 small bottle bottoms)
        (5.5, 16.5),
        (9.5, 17.3),
        (13.5, 17.8),
        (17.5, 17.8),
        (21.5, 17.3),
        (25.5, 16.5),
    ]

    def ring_front_top_y(xf: float) -> float:
        t = max(0.0, 1.0 - ((xf - 15.5) / 12.5) ** 2)
        return 17.0 + 3.2 * math.sqrt(t)

    dome_mask: set[tuple[int, int]] = set()
    for y in range(7, 21):
        u = max(0.0, (17.6 - y) / 11.0)
        if u > 1.0:
            continue
        half_w = 12.1 * math.sqrt(max(0.0, 1.0 - u * u))
        y_r_limit = ring_front_top_y
        for x in range(3, 29):
            if abs(x - 15.5) <= half_w and y <= y_r_limit(x) + 0.4:
                dome_mask.add((x, y))

    for x, y in sorted(dome_mask):
        # Outer 1px silhouette outline of glass dome
        is_border = False
        for dx_n, dy_n in ((-1, 0), (1, 0), (0, -1)):
            if (x + dx_n, y + dy_n) not in dome_mask and y < 18:
                is_border = True
                break
        if is_border:
            px(img, x, y, green[0] if x <= 19 else foliage[0])
            continue

        # Nearest two bottle-bottom centers
        dists = []
        for idx, (bx, by) in enumerate(bottles):
            # Mild horizontal foreshortening near far left/right dome edges
            edge_scale = 1.18 if abs(bx - 15.5) > 8.5 else 1.0
            d = math.hypot((x - bx) * edge_scale, y - by)
            dists.append((d, idx, bx, by))
        dists.sort(key=lambda item: item[0])
        d1, idx1, bx, by = dists[0]
        d2 = dists[1][0]
        gap = d2 - d1

        # Warm interior glow shining through inner chinks near the central bulb
        in_warm_zone = 9 <= x <= 21 and 13 <= y <= 19
        if gap < 0.52 or d1 > 2.15:
            if in_warm_zone and d1 > 2.05 and d2 > 2.05 and 11 <= x <= 19 and 14 <= y <= 17:
                px(img, x, y, yellow[4] if y >= 15 else orange[4])
            else:
                # Dark lead came / dark green bottle rim separating each circular bottle base
                px(img, x, y, green[0] if x <= 18 else foliage[0])
            continue

        dx_b = x - bx
        dy_b = y - by
        warm_bottle = idx1 in (4, 5, 8, 9, 10, 11)
        hot_center_bottle = idx1 in (9, 10)
        shaded_right = bx > 20.5

        if d1 < 0.78:
            # Bottle punt dimple center (transmits warm interior light on central/lower bottles)
            if hot_center_bottle:
                px(img, x, y, yellow[4] if dy_b >= 0 else foliage[6])
            elif warm_bottle:
                px(img, x, y, foliage[6] if not shaded_right else foliage[4])
            elif shaded_right:
                px(img, x, y, green[1])
            else:
                px(img, x, y, green[3])
        elif dx_b <= -0.25 and dy_b <= -0.25 and d1 <= 1.75:
            # Top-left curved glass highlight on each bottle bottom
            if idx1 in (0, 1, 3, 4):
                px(img, x, y, teal[5] if x < 14 else green[5])
            elif shaded_right:
                px(img, x, y, midori[5])
            else:
                px(img, x, y, green[5])
        else:
            # Thick bottle-bottom glass ring shaded by local + global dome light
            local_lit = (dx_b * -0.7 + dy_b * -0.7) > -0.15
            if shaded_right:
                px(img, x, y, green[2] if local_lit else green[1])
            elif warm_bottle:
                px(img, x, y, green[4] if local_lit else foliage[4])
            else:
                px(img, x, y, green[4] if local_lit else green[2])

    # 4. Round forged iron ring frame wrapping around dome equator (3/4 front arc + side ears)
    rivet_xs = {5, 10, 15, 20, 25}
    for x in range(3, 29):
        yt = int(round(ring_front_top_y(x)))
        # Side wrap thickness 3px, front band thickness 3px
        yb = yt + 2
        for y in range(yt, yb + 1):
            if x in (3, 28):
                px(img, x, y, kuro[0])
                continue
            if y == yt:
                # Upper rim of iron ring
                if x in (4, 27):
                    px(img, x, y, kuro[0])
                elif x < 13:
                    px(img, x, y, kuro[5])
                elif x < 20:
                    px(img, x, y, kuro[4])
                else:
                    px(img, x, y, kuro[2])
            elif y == yb:
                # Lower rim of iron ring (catches warm interior bulb reflection near middle)
                if 11 <= x <= 20:
                    px(img, x, y, straw[1] if x <= 16 else yellow[0])
                else:
                    px(img, x, y, kuro[0])
            else:
                # Middle cylindrical band of iron ring + rivets
                if x in rivet_xs:
                    px(img, x, y, kuro[6] if x < 18 else kuro[4])
                elif (x - 1) in rivet_xs and x < 27:
                    px(img, x, y, kuro[1])
                else:
                    if x < 10:
                        px(img, x, y, kuro[4])
                    elif x < 18:
                        px(img, x, y, kuro[3])
                    elif x < 24:
                        px(img, x, y, kuro[2])
                    else:
                        px(img, x, y, kuro[1])

        # Clean dark top seam where iron ring clasps the glass dome
        if 5 <= x <= 26:
            px(img, x, yt - 1, kuro[0])

    # Small iron side-ear loops at x=3, 28
    px(img, 3, 16, kuro[0])
    px(img, 4, 16, kuro[4])
    px(img, 4, 17, kuro[5])
    px(img, 27, 16, kuro[2])
    px(img, 28, 16, kuro[0])

    # 5. Forged iron apex cap gripping top of glass dome (y=5..7)
    for x in range(12, 20):
        px(img, x, 7, kuro[0])
    for x, col in zip(range(12, 20), [kuro[0], kuro[5], kuro[6], kuro[4], kuro[3], kuro[2], kuro[1], kuro[0]]):
        px(img, x, 6, col)
    for x, col in zip(range(13, 19), [kuro[0], kuro[5], kuro[4], kuro[3], kuro[1], kuro[0]]):
        px(img, x, 5, col)

    # 6. Iron hanging chain at the top (y=0..4)
    # Link 1 (top slim vertical link y=0..1)
    px(img, 14, 0, kuro[0])
    px(img, 15, 0, kuro[5])
    px(img, 16, 0, kuro[2])
    px(img, 17, 0, kuro[0])

    # Link 2 (open oval chain link y=1..3)
    for x, col in zip(range(13, 19), [kuro[0], kuro[5], kuro[4], kuro[3], kuro[1], kuro[0]]):
        px(img, x, 1, col)
    for y_link in (2, 3):
        px(img, 13, y_link, kuro[0])
        px(img, 14, y_link, kuro[5] if y_link == 2 else kuro[4])
        px(img, 15, y_link, kuro[0])
        px(img, 16, y_link, kuro[0])
        px(img, 17, y_link, kuro[2] if y_link == 2 else kuro[1])
        px(img, 18, y_link, kuro[0])

    # Link 3 (connecting link into apex cap y=4)
    px(img, 14, 4, kuro[0])
    px(img, 15, 4, kuro[6])
    px(img, 16, 4, kuro[3])
    px(img, 17, 4, kuro[0])

    return img


def draw_spyglass_leg(
    img: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
) -> None:
    """Draws one straight, widening 3-stage brass spyglass leg with stepped collar rings and blue glass lens end."""
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    glass = PAL["glass"]
    blue = PAL["blue"]

    vx = x1 - x0
    vy = y1 - y0
    length = math.hypot(vx, vy)
    ux = vx / length
    uy = vy / length
    # Normal pointing toward top-left light side
    nx = -uy
    ny = ux

    min_x = max(0, int(math.floor(min(x0, x1) - 5)))
    max_x = min(31, int(math.ceil(max(x0, x1) + 5)))
    min_y = max(0, int(math.floor(min(y0, y1) - 3)))
    max_y = min(31, int(math.ceil(max(y0, y1) + 4)))

    # Draw widening stepped brass telescope tubes & rings
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            rx_p = x - x0
            ry_p = y - y0
            along = rx_p * ux + ry_p * uy
            perp = rx_p * nx + ry_p * ny
            t = along / length

            if t < -0.05 or t > 0.96:
                continue

            # Three widening telescope segments + 3 protruding brass collar rings
            is_ring = False
            is_joint_shadow = False
            if t < 0.27:
                rad = 1.72  # Narrow upper draw-tube
            elif t < 0.35:
                rad = 2.42  # First brass telescope ring
                is_ring = True
            elif t < 0.60:
                rad = 2.08  # Middle barrel segment
                if t < 0.40:
                    is_joint_shadow = True
            elif t < 0.68:
                rad = 2.75  # Second brass telescope ring
                is_ring = True
            elif t < 0.86:
                rad = 2.45  # Lower wide objective barrel
                if t < 0.73:
                    is_joint_shadow = True
            else:
                rad = 2.92  # Flared bottom brass objective bezel ring
                is_ring = True

            aperp = abs(perp)
            if aperp > rad:
                continue

            # Material-matched dark brass outline
            if aperp > rad - 0.92 or t > 0.925:
                px(img, x, y, yellow[0])
                continue

            if is_joint_shadow:
                px(img, x, y, yellow[0] if perp < 0 else orange[1])
                continue

            s = perp / max(0.5, rad - 0.85)  # +1 = lit top-left side, -1 = shaded right/bottom side
            if is_ring:
                if s > 0.42:
                    px(img, x, y, cream[6])
                elif s > -0.05:
                    px(img, x, y, yellow[5])
                elif s > -0.52:
                    px(img, x, y, yellow[3])
                else:
                    px(img, x, y, yellow[1])
            else:
                if s > 0.45:
                    px(img, x, y, yellow[5])
                elif s > 0.02:
                    px(img, x, y, yellow[4])
                elif s > -0.45:
                    px(img, x, y, yellow[3])
                else:
                    px(img, x, y, orange[2])

    # Convex blue glass objective lens visible at the bottom flared end
    lcx = x0 + ux * (length * 0.97)
    lcy = y0 + uy * (length * 0.97)
    rad_perp = 2.35
    rad_along = 1.45

    glint_placed = False
    for y in range(int(math.floor(lcy - 3)), int(math.ceil(lcy + 3)) + 1):
        for x in range(int(math.floor(lcx - 4)), int(math.ceil(lcx + 4)) + 1):
            dx = x - lcx
            dy = y - lcy
            da = (dx * ux + dy * uy) / rad_along
            dp = (dx * nx + dy * ny) / rad_perp
            d2 = da * da + dp * dp
            if d2 <= 1.05:
                if d2 > 0.68:
                    # Dark blue-glass outline along bottom edge, brass bezel junction along top
                    px(img, x, y, yellow[0] if da < -0.25 else glass[0])
                else:
                    if dp > 0.22 and da <= 0.25 and not glint_placed:
                        px(img, x, y, glass[6])
                        glint_placed = True
                    elif dp > 0.05:
                        px(img, x, y, glass[5])
                    elif dp > -0.35:
                        px(img, x, y, glass[4])
                    else:
                        px(img, x, y, blue[2])


def build_spyglass_leg_stool() -> Image.Image:
    """Round wooden stool with blue cushion seat on 3 splayed straight ringed brass spyglass legs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Asymmetrically rotated 3-leg tripod (all 3 widening barrels & blue glass ends clearly visible, zero human silhouette)
    legs = [
        (9.2, 12.8, 3.6, 25.0),   # Left splayed spyglass leg
        (15.2, 13.8, 17.4, 28.0), # Front splayed spyglass leg
        (22.2, 12.6, 28.0, 24.6), # Right splayed spyglass leg
    ]

    # 1. Soft opaque contact shadows under each of the 3 spyglass feet
    draw_oval_shadow(img, 3.8, 26.3, 3.0, 1.15, asphalt[1], ink[0])
    draw_oval_shadow(img, 17.6, 29.3, 3.3, 1.15, asphalt[1], ink[0])
    draw_oval_shadow(img, 28.0, 25.9, 2.9, 1.15, asphalt[1], ink[0])

    # 2. Draw all 3 straight ringed brass spyglass legs
    for x0, y0, x1, y1 in legs:
        draw_spyglass_leg(img, x0, y0, x1, y1)

    # Small brass mounting brackets under the wooden seat rim
    for bx, by in ((9, 14), (15, 15), (22, 14)):
        px(img, bx - 1, by, yellow[0])
        px(img, bx, by, yellow[4])
        px(img, bx + 1, by, yellow[0])

    # 3. Round turned wooden stool base / seat apron (x=4..27, y=7..14)
    w_cx, w_cy = 15.5, 9.6
    w_rx, w_ry = 11.6, 3.6
    apron_h = 2.8

    for y in range(6, 16):
        for x in range(4, 28):
            nx_e = (x - w_cx) / w_rx
            if abs(nx_e) > 1.0:
                continue
            span_y = w_ry * math.sqrt(max(0.0, 1.0 - nx_e * nx_e))
            y_top_edge = w_cy - span_y
            y_front_lip = w_cy + span_y
            y_bot_edge = y_front_lip + apron_h

            if y < int(round(y_top_edge)) or y > int(round(y_bot_edge)):
                continue

            is_left_right_edge = abs(nx_e) > 0.91
            is_bot_outline = y >= int(round(y_bot_edge))
            is_top_outline = y == int(round(y_top_edge))

            if is_left_right_edge or is_bot_outline or is_top_outline:
                px(img, x, y, wood[0])
                continue

            # Front vertical wooden apron vs upper wooden bevel lip
            on_upper_lip = y <= int(round(y_front_lip))
            grain = ((x + y * 3) % 5 == 0)

            if x < 10:
                col = cedar[5] if on_upper_lip else (wood[5] if grain else wood[6])
            elif x < 17:
                col = wood[6] if on_upper_lip else (wood[4] if grain else wood[5])
            elif x < 23:
                col = wood[4] if on_upper_lip else (wood[2] if grain else wood[3])
            else:
                col = wood[2] if on_upper_lip else wood[1]

            # Subtle turned groove line 1px above bottom outline
            if y == int(round(y_bot_edge)) - 1 and 7 <= x <= 24:
                col = wood[3] if x < 14 else (wood[2] if x < 20 else wood[1])

            px(img, x, y, col)

    # 4. Plush round navy/blue upholstered cushion seat sitting on the wooden stool base (x=5..26, y=2..11)
    c_cx, c_cy = 15.5, 6.4
    c_rx, c_ry = 10.4, 3.7
    bolster_h = 1.7

    for y in range(2, 13):
        for x in range(5, 27):
            nx_c = (x - c_cx) / c_rx
            if abs(nx_c) > 1.0:
                continue
            span_cy = c_ry * math.sqrt(max(0.0, 1.0 - nx_c * nx_c))
            cy_top = int(round(c_cy - span_cy))
            cy_piping = int(round(c_cy + span_cy))
            cy_bot = int(round(c_cy + span_cy + bolster_h))

            if y < cy_top or y > cy_bot:
                continue

            # Cushion perimeter outline (own dark navy[0] ramp)
            if abs(nx_c) > 0.90 or y == cy_top or y == cy_bot:
                px(img, x, y, navy[0])
                continue

            if y == cy_piping:
                # Stitched welt piping separating top cushion plane from front bolster
                if x < 12:
                    px(img, x, y, blue[4])
                elif x < 19:
                    px(img, x, y, navy[4])
                else:
                    px(img, x, y, navy[2])
            elif y > cy_piping:
                # Rounded front cushion bolster sitting inside wooden seat lip
                if x < 11:
                    px(img, x, y, navy[3])
                elif x < 19:
                    px(img, x, y, navy[2])
                else:
                    px(img, x, y, navy[1])
            else:
                # Top plane of blue cushion (clearly visible 3/4 oval, top-left lit)
                light_val = ((c_cx - x) / c_rx) * 0.65 + ((c_cy - y) / c_ry) * 0.55
                radial = math.hypot((x - c_cx) / c_rx, (y - c_cy) / c_ry)
                if light_val > 0.44 and radial < 0.78:
                    px(img, x, y, blue[5])
                elif light_val > 0.14:
                    px(img, x, y, blue[4])
                elif light_val > -0.18:
                    px(img, x, y, blue[3])
                elif light_val > -0.48:
                    px(img, x, y, navy[3])
                else:
                    px(img, x, y, navy[2])

    # Single central upholstered tuft button & subtle fabric creases on cushion top plane
    px(img, 15, 6, navy[1])
    px(img, 16, 6, navy[2])
    px(img, 16, 7, blue[4])
    px(img, 13, 5, blue[3])
    px(img, 18, 5, navy[3])
    px(img, 13, 7, navy[3])
    px(img, 18, 7, navy[2])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bottle-bottom-skylamp": build_bottle_bottom_skylamp(),
        "fa-spyglass-leg-stool": build_spyglass_leg_stool(),
    }

    for sprite_id, image in sprites.items():
        validate_sprite(image, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        image.save(save_path, format="PNG")


if __name__ == "__main__":
    main()