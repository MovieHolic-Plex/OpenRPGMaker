import math
import os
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


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def composite_layer(base_img, layer_dict, outline_col=None):
    w, h = base_img.size
    coords = set(layer_dict.keys())
    for (x, y), col in layer_dict.items():
        if not (0 <= x < w and 0 <= y < h):
            continue
        if outline_col is not None:
            is_edge = (
                (x - 1, y) not in coords
                or (x + 1, y) not in coords
                or (x, y - 1) not in coords
                or (x, y + 1) not in coords
            )
            base_img.putpixel((x, y), outline_col if is_edge else col)
        else:
            base_img.putpixel((x, y), col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x},{y}) not in palette")


def draw_witch_hat_bellows():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    p_out = PAL["ink"][0]
    p_sh1 = PAL["ink"][1]
    p_sh2 = PAL["ink"][2]
    p_warm = PAL["rooftile"][1]
    p_mid = PAL["concrete"][1]
    p_lit = PAL["white"][0]
    p_hi = PAL["white"][1]
    gold = PAL["yellow"]
    cha = PAL["cha"]

    # 1. Soft opaque contact shadow under the broad brim
    for y in range(21, 31):
        for x in range(1, 31):
            dx = (x - 15.6) / 14.2
            dy = (y - 25.4) / 5.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                col = PAL["asphalt"][0] if d2 < 0.72 else PAL["pavement"][0]
                put_px(img, x, y, col)

    # 2. Broad purple felt brim in 3/4 top-down view (top surface + 2px front rim thickness)
    brim = {}
    for x in range(1, 30):
        wave = 0.55 * math.sin((x - 2.0) * 0.46)
        nx = (x - 14.8) / 13.8
        if abs(nx) > 1.0:
            continue
        span_y = 4.7 * math.sqrt(max(0.0, 1.0 - nx * nx))
        yc = 23.1 + wave
        y_top = int(math.ceil(yc - span_y))
        y_top_end = int(math.floor(yc + span_y))
        y_bot = y_top_end + 2  # 2px front felt thickness
        for y in range(y_top, y_bot + 1):
            if y > y_top_end:
                # Front thickness wall of the felt brim
                col = p_sh2 if x < 14 else p_sh1
            else:
                # Clearly visible 3/4 top surface of the brim
                ny = (y - yc) / 4.8
                in_crown_shadow = ((x - 16.5) / 8.8) ** 2 + ((y - 22.8) / 3.3) ** 2 < 1.0
                if in_crown_shadow:
                    col = p_sh1
                elif nx < -0.35 and ny < 0.25:
                    col = p_hi if (y <= y_top + 1 or x <= 4) else p_lit
                elif nx < 0.15 and ny < 0.0:
                    col = p_lit
                elif nx < 0.38 and ny < 0.45:
                    col = p_mid
                elif nx < 0.65:
                    col = p_sh2
                else:
                    col = p_sh1
            brim[(x, y)] = col
    composite_layer(img, brim, outline_col=p_out)

    # 3. Leather bellows base collar / hatband where crown meets brim
    band = {}
    for y in range(19, 25):
        for x in range(7, 22):
            dx = (x - 14.2) / 7.0
            dy = (y - 21.6) / 2.3
            if dx * dx + dy * dy <= 1.0:
                if dx < -0.35:
                    col = cha[5]
                elif dx < 0.15:
                    col = cha[3]
                else:
                    col = cha[1]
                band[(x, y)] = col
    composite_layer(img, band, outline_col=cha[0])
    for rx, ry in [(10, 22), (14, 23), (18, 22)]:
        put_px(img, rx, ry, gold[4])

    # 4. Crown with THREE distinct accordion folds + bent tip
    # Keyframes: (yc, cx, rx) from neck down to base across 3 accordion pleats
    # V3 (neck) -> R3 (fold 3) -> V2 -> R2 (fold 2) -> V1 -> R1 (fold 1) -> V0 (base)
    fold_nodes = [
        (7.2, 14.0, 4.2),   # Valley 3 (top of folds)
        (9.5, 13.9, 6.7),   # Ridge 3 (upper accordion fold)
        (11.8, 14.0, 4.9),  # Valley 2
        (14.1, 14.1, 7.5),  # Ridge 2 (middle accordion fold)
        (16.4, 14.1, 5.5),  # Valley 1
        (18.8, 14.2, 8.2),  # Ridge 1 (lower accordion fold)
        (21.1, 14.2, 6.2),  # Valley 0 (meets collar)
    ]

    crown = {}
    # Sample fine vertical slices so curved 3/4 elliptical ridges fill cleanly
    steps = 140
    for i in range(steps + 1):
        t = i / steps * (len(fold_nodes) - 1)
        seg = min(len(fold_nodes) - 2, int(t))
        lt = t - seg
        yc0, cx0, rx0 = fold_nodes[seg]
        yc1, cx1, rx1 = fold_nodes[seg + 1]
        yc = yc0 + (yc1 - yc0) * lt
        cx = cx0 + (cx1 - cx0) * lt
        rx = rx0 + (rx1 - rx0) * lt

        is_upper_slope = (seg % 2 == 0)  # Valley -> Ridge faces UPWARD toward light

        x_min = int(math.floor(cx - rx))
        x_max = int(math.ceil(cx + rx))
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / rx
            if abs(nx) > 1.0:
                continue
            # 3/4 perspective downward curve across the front of the cone
            front_drop = 1.85 * math.sqrt(max(0.0, 1.0 - nx * nx))
            y = int(round(yc + front_drop))

            if is_upper_slope:
                # Upward-facing top pleat plane of each accordion fold
                near_crest = lt > 0.72
                if lt < 0.16:
                    col = p_sh2 if nx < 0.0 else p_sh1
                elif nx < -0.25:
                    col = p_hi if near_crest else p_lit
                elif nx < 0.25:
                    col = p_lit if near_crest else p_mid
                elif nx < 0.62:
                    col = p_mid
                else:
                    col = p_sh2
            else:
                # Downward-facing underside of pleat pinching into valley crease
                if lt > 0.78:
                    col = p_out if nx > -0.35 else p_sh1
                elif nx < -0.25:
                    col = p_warm if lt < 0.45 else p_sh2
                elif nx < 0.35:
                    col = p_sh1
                else:
                    col = p_sh1
            crown[(x, y)] = col

    # Bent tip arching from top of 3rd fold (14.0, 7.2) up and over to the right (21.0, 6.8)
    tip_pts = [
        (14.0, 7.2, 4.1),
        (14.2, 5.2, 3.6),
        (15.4, 3.8, 3.1),
        (17.4, 3.6, 2.8),
        (19.4, 4.7, 2.5),
        (21.0, 6.4, 2.3),
    ]
    for s_idx in range(len(tip_pts) - 1):
        x0, y0, r0 = tip_pts[s_idx]
        x1, y1, r1 = tip_pts[s_idx + 1]
        for k in range(24):
            kt = k / 23.0
            px = x0 + (x1 - x0) * kt
            py = y0 + (y1 - y0) * kt
            pr = r0 + (r1 - r0) * kt
            for y in range(int(py - pr - 1), int(py + pr + 2)):
                for x in range(int(px - pr - 1), int(px + pr + 2)):
                    dist = math.hypot(x - px, y - py)
                    if dist <= pr:
                        # Top-left lighting across curved tip
                        light = -(x - px) * 0.35 - (y - py) * 0.85
                        if light > pr * 0.42:
                            col = p_hi if y <= 3 else p_lit
                        elif light > 0.0:
                            col = p_mid
                        elif light > -pr * 0.42:
                            col = p_sh2
                        else:
                            col = p_sh1
                        if (x, y) not in crown or py < 7.0:
                            crown[(x, y)] = col

    # Outline left/right/top outer silhouette of crown + bent tip in ink[0]
    coords_crown = set(crown.keys())
    for (x, y), col in list(crown.items()):
        is_edge = (
            (x - 1, y) not in coords_crown
            or (x + 1, y) not in coords_crown
            or (x, y - 1) not in coords_crown
            or (x, y + 1) not in coords_crown
        )
        if is_edge:
            put_px(img, x, y, p_out)
        else:
            put_px(img, x, y, col)

    # Reinforce crisp accordion fold highlights & valley creases so all 3 folds pop at 1x
    for yc_ridge, cx_r, rx_r in [(9.5, 13.9, 6.7), (14.1, 14.1, 7.5), (18.8, 14.2, 8.2)]:
        for x in range(int(cx_r - rx_r) + 1, int(cx_r + rx_r)):
            nx = (x - cx_r) / rx_r
            if abs(nx) >= 0.92:
                continue
            yf = int(round(yc_ridge + 1.85 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if nx < -0.15:
                put_px(img, x, yf, p_hi)
                put_px(img, x, yf - 1, p_lit)
            elif nx < 0.35:
                put_px(img, x, yf, p_lit)
            else:
                put_px(img, x, yf, p_mid)
            put_px(img, x, yf + 1, p_sh1)

    for yc_val, cx_v, rx_v in [(7.4, 14.0, 4.2), (11.8, 14.0, 4.9), (16.4, 14.1, 5.5)]:
        for x in range(int(cx_v - rx_v) + 1, int(cx_v + rx_v)):
            nx = (x - cx_v) / rx_v
            if abs(nx) >= 0.88:
                continue
            yv = int(round(yc_val + 1.75 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            put_px(img, x, yv, p_out if nx > -0.2 else p_sh1)

    # 5. Chunky brass nozzle emerging from the bent tip
    ux, uy = 0.78, 0.625
    vx, vy = 0.625, -0.78  # Points up-right (top side of cylinder)
    p0x, p0y = 20.6, 6.3
    nozzle = {}
    for y in range(4, 16):
        for x in range(18, 31):
            dx = x - p0x
            dy = y - p0y
            s = dx * ux + dy * uy
            v = dx * vx + dy * vy
            if s < -0.4 or s > 8.7:
                continue
            if s <= 2.3:
                rad = 3.25  # Chunky mounting collar
            elif s <= 6.3:
                rad = 2.45 - 0.10 * (s - 2.3)  # Stout tapered barrel
            else:
                rad = 2.85  # Chunky flared muzzle bead

            if abs(v) <= rad:
                nv = v / rad
                # Groove seams separating collar, barrel, and flared muzzle lip
                if 2.05 <= s <= 2.45 or 6.05 <= s <= 6.45:
                    col = gold[1] if nv < 0.3 else gold[2]
                elif nv > 0.45:
                    col = gold[5] if (s < 1.8 or s > 6.8) else gold[4]
                elif nv > 0.05:
                    col = gold[4] if s < 1.8 else gold[3]
                elif nv > -0.42:
                    col = gold[2]
                else:
                    col = gold[1]
                nozzle[(x, y)] = col

    composite_layer(img, nozzle, outline_col=gold[0])

    # Open bore hole at the chunky nozzle's 3/4 end face + specular gleams
    put_px(img, 27, 12, p_out)
    put_px(img, 28, 12, p_out)
    put_px(img, 27, 11, gold[1])
    put_px(img, 28, 11, gold[3])
    put_px(img, 22, 5, gold[5])
    put_px(img, 21, 6, gold[5])
    put_px(img, 28, 10, gold[5])

    return img


def draw_moon_mending_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    tile = PAL["tile"]
    steel = PAL["steel"]
    cw = PAL["coolwhite"]
    gold = PAL["yellow"]
    red = PAL["red"]

    # 1. Soft opaque contact shadow under the sewing basket
    for y in range(23, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.4
            dy = (y - 26.5) / 3.7
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(img, x, y, PAL["asphalt"][0] if d2 < 0.72 else PAL["pavement"][0])

    # 2. Low blue sewing basket (back rim + quilted interior cushion drawn first)
    basket_back = {}
    for y in range(13, 29):
        for x in range(2, 30):
            # Top opening ellipse: center (15.5, 19.0), rx=13.0, ry=4.6
            dx_top = (x - 15.5) / 13.0
            dy_top = (y - 19.0) / 4.6
            d_top = dx_top * dx_top + dy_top * dy_top

            # Base ellipse: center (15.5, 24.3), rx=11.0, ry=3.8
            t_wall = max(0.0, min(1.0, (y - 19.0) / 5.3))
            rx_w = 13.0 - 2.0 * t_wall
            yc_w = 19.0 + 5.3 * t_wall
            ry_w = 4.6 - 0.8 * t_wall
            d_wall = ((x - 15.5) / rx_w) ** 2 + ((y - yc_w) / ry_w) ** 2

            if d_top <= 1.0 or (y >= 19 and d_wall <= 1.0):
                # Interior lining ellipse
                d_in = ((x - 15.5) / 11.2) ** 2 + ((y - 19.5) / 3.4) ** 2
                if d_in <= 1.0:
                    # Quilted dark-blue sewing cushion interior
                    stitch = ((x + y) % 4 == 0) and ((x - y) % 4 == 0)
                    if dx_top < -0.25:
                        col = tile[3] if not stitch else tile[2]
                    elif dx_top < 0.3:
                        col = tile[2] if not stitch else tile[1]
                    else:
                        col = tile[1] if not stitch else tile[0]
                else:
                    # Braided top rim & back wall
                    braid = (x + y) % 2 == 0
                    if y <= 19 and dx_top < 0.15:
                        col = blue[5] if braid else blue[4]
                    elif dx_top < 0.35:
                        col = blue[4] if braid else blue[3]
                    else:
                        col = blue[3] if braid else blue[2]
                basket_back[(x, y)] = col

    # Small side wicker handles on left and right of basket rim
    for hx, hy in [(1, 18), (1, 19), (2, 17), (2, 20), (29, 17), (29, 20), (30, 18), (30, 19)]:
        basket_back[(hx, hy)] = blue[4] if hx < 16 else blue[2]

    composite_layer(img, basket_back, outline_col=blue[0])

    # Tiny red pincushion with silver pin tucked into left corner of sewing basket
    pincushion = {
        (5, 19): red[4], (6, 19): red[3], (7, 19): red[2],
        (5, 20): red[3], (6, 20): red[2], (7, 20): red[1],
    }
    for (px, py), pcol in pincushion.items():
        put_px(img, px, py, pcol)
    put_px(img, 4, 19, red[0])
    put_px(img, 4, 20, red[0])
    put_px(img, 5, 18, red[0])
    put_px(img, 6, 18, red[0])
    put_px(img, 7, 18, red[0])
    put_px(img, 5, 17, cw[5])  # Pinhead
    put_px(img, 6, 18, steel[4])

    # 3. Thick silver crescent standing on edge inside the basket + chipped lower horn + broad gold patch
    def in_raw_crescent(fx, fy):
        d_out = math.hypot(fx - 15.2, fy - 13.6)
        d_in = math.hypot(fx - 19.3, fy - 12.3)
        if not (d_out <= 9.8 and d_in >= 6.65):
            return False
        # Blunt & chip the lower horn tip (upper horn stays sleek and sharp at y~5)
        if fy > 13.0:
            # Oblique chipped truncation at the very tip of the lower horn
            if (fx - 23.1) + 0.45 * (17.5 - fy) > 0.45:
                return False
            # Distinct V-shaped chip bitten out of the lower horn's upper-inner edge
            if 20.6 <= fx <= 22.8 and 15.0 <= fy <= 17.5:
                if abs(fx - 21.7) + (fy - 15.0) * 0.75 < 1.45:
                    return False
        return True

    moon_silver = {}
    moon_gold = {}

    for y in range(1, 25):
        for x in range(4, 26):
            front = in_raw_crescent(x, y)
            # 3/4 top-down 3D slab extrusion shifted (+1.2, +1.9) so top plane appears above/left
            top_plane = in_raw_crescent(x + 1.15, y + 1.85)
            mid_bridge = in_raw_crescent(x + 0.6, y + 0.95)
            if not (front or top_plane or mid_bridge):
                continue

            # Broad gold patch band wrapping around the lower horn (just below/across the chip)
            # Lower horn axis runs up-right along (0.78, -0.62) through (18.0, 19.6)
            s_horn = (x - 18.0) * 0.78 + (y - 19.6) * (-0.62)
            is_patch = (y >= 15) and (x >= 14) and (-3.1 <= s_horn <= 2.6)

            is_upward_bevel = (top_plane or mid_bridge) and not front

            if is_patch:
                if is_upward_bevel:
                    col = gold[5] if x < 18 else gold[4]
                else:
                    # Cylindrical shading across the broad gold patch wrap
                    across = (x - 18.0) * 0.62 + (y - 19.6) * 0.78
                    if across < -1.2:
                        col = gold[5]
                    elif across < 0.3:
                        col = gold[4]
                    elif across < 1.6:
                        col = gold[3]
                    elif across < 2.7:
                        col = gold[2]
                    else:
                        col = gold[1]
                moon_gold[(x, y)] = col
            else:
                if is_upward_bevel:
                    # Bright upward-facing 3/4 thickness plane of the silver crescent
                    col = cw[5] if (y < 10 or x < 14) else cw[4]
                else:
                    # Vertical front face of thick silver crescent with top-left lighting
                    nx = (x - 15.2) / 9.8
                    ny = (y - 13.6) / 9.8
                    if ny < -0.35 and nx < 0.25:
                        col = cw[4]
                    elif nx < -0.25:
                        col = cw[3] if ny < 0.35 else cw[2]
                    elif ny > 0.55:
                        col = cw[1] if nx < 0.1 else cw[0]
                    else:
                        col = cw[2]
                moon_silver[(x, y)] = col

    # Slight 1px proud overlap on the broad gold patch so it visibly wraps around the silver horn
    gold_expanded = dict(moon_gold)
    for (gx, gy), gcol in list(moon_gold.items()):
        s_h = (gx - 18.0) * 0.78 + (gy - 19.6) * (-0.62)
        if -2.4 <= s_h <= 2.0:
            for ox, oy in [(0, -1), (0, 1)]:
                nb = (gx + ox, gy + oy)
                if nb not in gold_expanded and nb not in moon_silver and 15 <= nb[1] <= 22:
                    gold_expanded[nb] = gold[3] if oy < 0 else gold[1]

    composite_layer(img, moon_silver, outline_col=steel[0])
    # Ensure upper horn tip & chipped lower horn tip show crisp bright silver facets inside 1px outline
    put_px(img, 20, 4, cw[5])
    put_px(img, 19, 4, cw[4])
    put_px(img, 22, 16, cw[5])  # Bright chipped silver facet right past the gold patch
    put_px(img, 23, 16, cw[3])
    put_px(img, 22, 17, steel[3])
    put_px(img, 21, 16, steel[0])  # Crisp V-chip notch shadow edge

    composite_layer(img, gold_expanded, outline_col=gold[0])
    # Add gold mending rivets / seam highlights on the broad gold patch
    put_px(img, 16, 18, gold[5])
    put_px(img, 18, 17, gold[5])
    put_px(img, 17, 20, gold[4])
    put_px(img, 19, 19, gold[4])
    put_px(img, 20, 20, gold[2])

    # 4. Front braided rim and low woven blue front wall of the basket (overlaps bottom of crescent)
    basket_front = {}
    for x in range(2, 30):
        nx_t = (x - 15.5) / 13.0
        if abs(nx_t) <= 1.0:
            y_rim_front = 19.0 + 4.6 * math.sqrt(max(0.0, 1.0 - nx_t * nx_t))
        else:
            continue

        y_start = int(round(y_rim_front)) - 1
        for y in range(max(19, y_start), 29):
            t_wall = max(0.0, min(1.0, (y - 19.0) / 5.3))
            rx_w = 13.0 - 2.0 * t_wall
            yc_w = 19.0 + 5.3 * t_wall
            ry_w = 4.6 - 0.8 * t_wall
            d_wall = ((x - 15.5) / rx_w) ** 2 + ((y - yc_w) / ry_w) ** 2
            if d_wall <= 1.0:
                is_rim = y <= int(round(y_rim_front)) + 1
                if is_rim:
                    # Braided blue basket front rim
                    braid = (x + y) % 2 == 0
                    if nx_t < -0.35:
                        col = blue[5] if braid else blue[4]
                    elif nx_t < 0.25:
                        col = blue[4] if braid else blue[3]
                    else:
                        col = blue[3] if braid else blue[2]
                else:
                    # Woven wicker texture on the low front wall
                    weave = ((x // 2) + y) % 2 == 0
                    if nx_t < -0.35:
                        col = blue[4] if weave else blue[3]
                    elif nx_t < 0.25:
                        col = blue[3] if weave else blue[2]
                    else:
                        col = blue[2] if weave else blue[1]
                basket_front[(x, y)] = col

    # Composite front basket wall with crisp blue[0] outlines along top rim and bottom base
    front_coords = set(basket_front.keys())
    for (x, y), col in basket_front.items():
        is_edge = (
            (x - 1, y) not in front_coords
            or (x + 1, y) not in front_coords
            or (x, y - 1) not in front_coords
            or (x, y + 1) not in front_coords
        )
        put_px(img, x, y, blue[0] if is_edge else col)

    return img


def draw_wishing_bone_chair():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    gold = PAL["yellow"]
    plum_out = PAL["brick"][0]     # #2e1830 dark plum outline
    plum_sh2 = PAL["pink"][0]      # #3c1c38 deep plum shadow
    plum_sh1 = PAL["brick"][1]     # #4a2236 dark plum
    plum_mid0 = PAL["rooftile"][1] # #562945 rich plum
    plum_mid1 = PAL["pink"][1]     # #6a3050 mid plum
    plum_lit = PAL["pink"][2]      # #984c6a top-lit plum
    plum_hi = PAL["pink"][3]       # #c47088 velvet highlight

    # 1. Opaque contact shadow beneath the four chair legs and under the seat
    for y in range(39, 47):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.5
            dy = (y - 43.0) / 3.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(img, x, y, PAL["asphalt"][0] if d2 < 0.68 else PAL["pavement"][0])

    # 2. Back golden legs (shorter/higher on canvas for 3/4 depth)
    back_legs = {}
    for y in range(35, 42):
        for x in range(7, 11):
            col = gold[2] if x == 8 else gold[1]
            back_legs[(x, y)] = col
        for x in range(21, 25):
            col = gold[2] if x == 22 else gold[1]
            back_legs[(x, y)] = col
    composite_layer(img, back_legs, outline_col=gold[0])

    # 3. Front golden legs + curved golden under-seat stretcher rail
    front_legs = {}
    for y in range(36, 46):
        shift = 1 if y >= 42 else 0
        # Front-left golden branch leg
        lx0, lx1 = 5 - shift, 8 - shift
        for x in range(lx0, lx1 + 1):
            if x == lx0 + 1:
                col = gold[4] if y < 42 else gold[3]
            elif x == lx0 + 2:
                col = gold[3] if y < 42 else gold[2]
            else:
                col = gold[1]
            front_legs[(x, y)] = col
        # Front-right golden branch leg
        rx0, rx1 = 23 + shift, 26 + shift
        for x in range(rx0, rx1 + 1):
            if x == rx0 + 1:
                col = gold[3]
            elif x == rx0 + 2:
                col = gold[2]
            else:
                col = gold[1]
            front_legs[(x, y)] = col

    # Smooth curved golden front apron rail right beneath the plum seat
    for x in range(7, 25):
        ry = 38 + (1 if 11 <= x <= 20 else 0)
        front_legs[(x, ry - 1)] = gold[3] if x < 16 else gold[2]
        front_legs[(x, ry)] = gold[2] if x < 16 else gold[1]

    composite_layer(img, front_legs, outline_col=gold[0])

    # 4. Plum-colored chair seat in strict 3/4 top-down perspective
    # Wide visible top cushion plane (y=23..33) + plump front upholstered face (y=34..38)
    seat = {}
    for y in range(23, 39):
        if y <= 33:
            # Perspektive rounded trapezoid widening from back (x=7..24) to front (x=4..27)
            t = (y - 23) / 10.0
            half_w = 8.8 + 2.8 * math.sin(t * math.pi * 0.55)
            if y == 23:
                half_w = 7.5
            elif y == 33:
                half_w = 11.2
        else:
            # Front vertical thickness apron curving slightly at corners
            half_w = 11.4 - 0.5 * (y - 34)
            if y == 38:
                half_w = 8.5

        x_left = int(round(15.5 - half_w))
        x_right = int(round(15.5 + half_w))
        for x in range(x_left, x_right + 1):
            nx = (x - 15.5) / max(1.0, half_w)
            # Curved front cushion welt seam separating 3/4 top plane from front vertical face
            seam_y = 33 + (1 if abs(nx) < 0.62 else 0)

            if y < seam_y:
                # Clearly visible 3/4 TOP PLANE of the plum seat cushion
                ny = (y - 23) / 10.0
                if nx < -0.25 and ny < 0.65:
                    col = plum_hi if (nx > -0.75 and 0.15 < ny < 0.52) else plum_lit
                elif nx < 0.25 and ny < 0.78:
                    col = plum_lit if ny < 0.48 else plum_mid1
                elif nx < 0.58:
                    col = plum_mid1
                else:
                    col = plum_mid0
                # Slight cast shadow on rear corners under the rising golden branches
                if y <= 26 and (7 <= x <= 12 or 19 <= x <= 24):
                    col = plum_mid0 if x < 16 else plum_sh1
            elif y == seam_y:
                # Piped cushion welt along front edge
                col = plum_hi if nx < -0.15 else (plum_lit if nx < 0.35 else plum_mid1)
            else:
                # Upholstered FRONT FACE of the plum seat (darker for crisp 3/4 plane break)
                if nx < -0.28:
                    col = plum_mid1 if y == seam_y + 1 else plum_mid0
                elif nx < 0.28:
                    col = plum_mid0 if y == seam_y + 1 else plum_sh1
                else:
                    col = plum_sh1 if y == seam_y + 1 else plum_sh2
            seat[(x, y)] = col

    composite_layer(img, seat, outline_col=plum_out)

    # Subtle velvet button-tuft dimples on the 3/4 top cushion plane
    for tx, ty in [(11, 28), (20, 28)]:
        put_px(img, tx, ty, plum_sh1)
        put_px(img, tx + 1, ty + 1, plum_hi if tx < 16 else plum_lit)

    # 5. Two smooth golden branches rising from the plum seat and curling toward each other,
    #    framing a tall 17px teardrop opening (y=6..22) in the back
    # Exact anti-jag left-branch row spans (x_outer, x_inner); mirrored to right (31-x_in, 31-x_out)
    branch_rows = {
        2: (11, 13),
        3: (10, 14),
        4: (9, 15),
        5: (9, 15),
        6: (8, 14),   # Teardrop apex starts at x=15..16 (2px wide)
        7: (8, 13),   # Opening x=14..17 (4px)
        8: (8, 13),   # Opening x=14..17 (4px)
        9: (7, 12),   # Opening x=13..18 (6px)
        10: (7, 12),  # Opening x=13..18 (6px)
        11: (7, 11),  # Opening x=12..19 (8px)
        12: (6, 11),  # Opening x=12..19 (8px)
        13: (6, 10),  # Opening x=11..20 (10px)
        14: (6, 10),  # Opening x=11..20 (10px)
        15: (5, 9),   # Opening x=10..21 (12px)
        16: (5, 9),   # Opening x=10..21 (12px)
        17: (5, 9),   # Opening x=10..21 (12px - widest rounded belly)
        18: (5, 9),   # Opening x=10..21 (12px)
        19: (5, 9),   # Opening x=10..21 (12px)
        20: (6, 10),  # Opening x=11..20 (10px)
        21: (6, 11),  # Opening x=12..19 (8px)
        22: (7, 13),  # Opening x=14..17 (4px - smooth rounded teardrop base)
        23: (7, 12),  # Branch bases socket into rear of plum seat (seat closes y=23 at x=13..18)
        24: (7, 11),
        25: (8, 10),
    }

    left_branch = {}
    right_branch = {}
    for y, (xo, xi) in branch_rows.items():
        w_span = max(1, xi - xo)
        # Left branch (top-left lit on outer-left side and top arch)
        for x in range(xo, xi + 1):
            u = (x - xo) / w_span
            if y <= 3:
                col = gold[5] if u < 0.6 else gold[4]
            elif u <= 0.35:
                col = gold[5] if y < 16 else gold[4]
            elif u <= 0.68:
                col = gold[4] if y < 12 else gold[3]
            else:
                col = gold[2] if y < 18 else gold[1]
            left_branch[(x, y)] = col

        # Right branch (top-left light catches its 3/4 inner-left face facing the teardrop!)
        rxo, rxi = 31 - xi, 31 - xo
        for x in range(rxo, rxi + 1):
            u = (x - rxo) / w_span  # u=0 is inner-left edge facing top-left light
            if y <= 3:
                col = gold[5] if u < 0.45 else gold[4]
            elif u <= 0.35:
                col = gold[4] if y < 18 else gold[3]
            elif u <= 0.68:
                col = gold[3] if y < 15 else gold[2]
            else:
                col = gold[1]
            right_branch[(x, y)] = col

    # Composite left and right branches separately so their kissing curled tips at x=15 | x=16
    # retain a crisp 1px dark-gold outline seam showing two distinct branches curling together
    composite_layer(img, left_branch, outline_col=gold[0])
    composite_layer(img, right_branch, outline_col=gold[0])

    # Refine the two inward-curling branch tips (y=3..5) with internal scroll creases & gleams
    # Left curled volute
    put_px(img, 11, 3, gold[5])
    put_px(img, 12, 3, gold[5])
    put_px(img, 13, 3, gold[4])
    put_px(img, 13, 4, gold[5])
    put_px(img, 14, 4, gold[4])
    put_px(img, 14, 5, gold[3])
    put_px(img, 12, 4, gold[1])  # Inner curl spiral groove
    put_px(img, 12, 5, gold[0])  # Curl tuck crease
    put_px(img, 13, 5, gold[2])

    # Right curled volute
    put_px(img, 18, 3, gold[4])
    put_px(img, 19, 3, gold[5])
    put_px(img, 20, 3, gold[4])
    put_px(img, 17, 4, gold[4])
    put_px(img, 18, 4, gold[4])
    put_px(img, 17, 5, gold[2])
    put_px(img, 19, 4, gold[1])  # Inner curl spiral groove
    put_px(img, 19, 5, gold[0])  # Curl tuck crease
    put_px(img, 18, 5, gold[2])

    # Upward-facing 3/4 catch-lights at bottom curve of teardrop & root collars on plum seat
    put_px(img, 11, 22, gold[4])
    put_px(img, 12, 22, gold[4])
    put_px(img, 19, 22, gold[4])
    put_px(img, 20, 22, gold[3])
    put_px(img, 9, 24, gold[4])
    put_px(img, 22, 24, gold[3])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-witch-hat-bellows", (32, 32), draw_witch_hat_bellows()),
        ("fa-moon-mending-basket", (32, 32), draw_moon_mending_basket()),
        ("fa-wishing-bone-chair", (32, 48), draw_wishing_bone_chair()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()