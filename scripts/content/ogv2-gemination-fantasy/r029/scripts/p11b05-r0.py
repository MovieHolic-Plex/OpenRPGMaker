import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols
}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def get_px(img: Image.Image, x: int, y: int) -> tuple[int, int, int, int]:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def hull_sheer(t: float) -> float:
    return 1.8 * (abs(2.0 * t - 1.0) ** 3.2)


def hull_bounds(x: int, x0: int, y0: float, y1: float, span: int = 36) -> tuple[float, int, int, int]:
    t = (x - x0) / float(span)
    yc = y0 + t * (y1 - y0) - hull_sheer(t)
    s_prof = math.sin(math.pi * max(0.0, min(1.0, t)))
    hw = 1.95 * (s_prof ** 0.65)
    y_top = int(round(yc - hw))
    y_gun_low = int(round(yc + hw))
    if x == x0 or x == x0 + span:
        y_top = int(round(yc)) - 1
        y_gun_low = int(round(yc))
        side_h = 2
    elif x == x0 + 1 or x == x0 + span - 1:
        side_h = 3
    else:
        side_h = int(round(2.0 + 2.5 * (s_prof ** 0.55)))
    y_keel = y_gun_low + side_h
    return t, y_top, y_gun_low, y_keel


def draw_single_canoe_hull(
    img: Image.Image,
    x0: int,
    y0: float,
    y1: float,
    span: int = 36,
) -> None:
    teal = RAMPS["teal"]
    cedar = RAMPS["cedar"]
    wood = RAMPS["wood"]

    for x in range(x0, x0 + span + 1):
        dx = x - x0
        t, y_top, y_gun_low, y_keel = hull_bounds(x, x0, y0, y1, span)

        # Sharp upturned prow and stern tips
        if dx == 0:
            put_px(img, x, y_top, cedar[0])
            put_px(img, x, y_gun_low, cedar[5])
            put_px(img, x, y_gun_low + 1, teal[4])
            put_px(img, x, y_keel, teal[0])
            continue
        if dx == span:
            put_px(img, x, y_top, cedar[0])
            put_px(img, x, y_gun_low, cedar[3])
            put_px(img, x, y_gun_low + 1, teal[1])
            put_px(img, x, y_keel, teal[0])
            continue

        # Fore and aft wooden end-decks (manu covers)
        is_end_deck = (t < 0.14) or (t > 0.86)
        if is_end_deck:
            put_px(img, x, y_top, cedar[0])
            for y in range(y_top + 1, y_gun_low + 1):
                if t < 0.14:
                    col = cedar[6] if (y == y_gun_low and dx <= 3) else cedar[5]
                else:
                    col = cedar[4] if y == y_gun_low else cedar[3]
                put_px(img, x, y, col)
        else:
            # Upper gunwale outline & rail
            put_px(img, x, y_top, cedar[0])
            if y_top + 1 < y_gun_low:
                upper_rail = cedar[5] if t < 0.55 else cedar[4]
                put_px(img, x, y_top + 1, upper_rail)

            # Dark open hollow canoe interior with curved wooden ribs & thwarts
            is_thwart = dx in (12, 24)
            is_rib = dx in (8, 16, 20, 28)
            for y in range(y_top + 2, y_gun_low):
                if is_thwart:
                    put_px(img, x, y, cedar[4] if y == y_gun_low - 1 else cedar[3])
                elif y == y_top + 2:
                    put_px(img, x, y, wood[0] if not is_rib else wood[2])
                else:
                    put_px(img, x, y, wood[2] if not is_rib else wood[4])

            # Lower (near) wooden gunwale rail catching top-left light
            if t < 0.42:
                near_rail = cedar[6]
            elif t < 0.74:
                near_rail = cedar[5]
            else:
                near_rail = cedar[4]
            put_px(img, x, y_gun_low, near_rail)

        # Turquoise painted outer canoe hull side (top-left lit, curving to dark keel)
        side_span = max(1, y_keel - y_gun_low)
        for y in range(y_gun_low + 1, y_keel + 1):
            if y == y_keel:
                put_px(img, x, y, teal[0])
            elif dx == 1:
                put_px(img, x, y, teal[5] if y == y_gun_low + 1 else teal[3])
            elif dx == span - 1:
                put_px(img, x, y, teal[1] if y < y_keel - 1 else teal[0])
            else:
                rel = (y - (y_gun_low + 1)) / float(max(1, side_span - 1))
                if rel < 0.28:
                    if 0.10 <= t <= 0.34:
                        col = teal[5]
                    elif t < 0.72:
                        col = teal[4]
                    else:
                        col = teal[3]
                elif rel < 0.62:
                    if t < 0.48:
                        col = teal[3]
                    elif t < 0.78:
                        col = teal[2]
                    else:
                        col = teal[1]
                else:
                    col = teal[2] if t < 0.36 else teal[1]
                put_px(img, x, y, col)


def draw_double_hull_canoe() -> Image.Image:
    random.seed(101)
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    asphalt = RAMPS["asphalt"]
    teal = RAMPS["teal"]
    cedar = RAMPS["cedar"]
    wood = RAMPS["wood"]
    floorwood = RAMPS["floorwood"]
    cream = RAMPS["cream"]
    straw = RAMPS["straw"]

    # Hull parameters: two long narrow parallel canoe hulls side-by-side at an angle
    far_x0, far_y0, far_y1 = 9, 5.0, 13.0
    near_x0, near_y0, near_y1 = 2, 17.0, 25.0
    span = 36

    # 1. Ground contact shadows underneath both hulls
    for x0, y0, y1 in ((far_x0, far_y0, far_y1), (near_x0, near_y0, near_y1)):
        for x in range(x0 + 1, x0 + span):
            t, _, _, y_keel = hull_bounds(x, x0, y0, y1, span)
            if 0.08 <= t <= 0.94:
                put_px(img, x, y_keel + 1, asphalt[0])
                if 0.20 <= t <= 0.82:
                    put_px(img, x + 1, y_keel + 1, asphalt[1])

    # 2. Far hull and near hull
    draw_single_canoe_hull(img, far_x0, far_y0, far_y1, span)
    draw_single_canoe_hull(img, near_x0, near_y0, near_y1, span)

    # Coordinate transform into hull/crossbeam parallelogram space (t along hull, s across hulls)
    def xy_to_ts(px_x: float, px_y: float) -> tuple[float, float]:
        dx = px_x - 9.0
        dy = px_y - 5.0
        det = 488.0  # 36 * 12 - (-7) * 8
        t_val = (12.0 * dx + 7.0 * dy) / det
        s_val = (36.0 * dy - 8.0 * dx) / det
        return t_val, s_val

    # 3. Thin longitudinal support stringers bridging the three crossbeams across the open gap
    for y in range(h):
        for x in range(w):
            t_val, s_val = xy_to_ts(x, y)
            if 0.21 <= t_val <= 0.79:
                if abs(s_val - 0.36) < 0.042 or abs(s_val - 0.66) < 0.042:
                    cur = get_px(img, x, y)
                    if cur[3] == 0 or cur in (asphalt[0], asphalt[1]):
                        put_px(img, x, y, cedar[2] if s_val > 0.5 else cedar[3])
                    elif cur in teal:
                        put_px(img, x, y, teal[1])

    # 4. Three wooden crossbeams joining both hulls, lashed to the gunwales
    t_beams = (0.21, 0.50, 0.79)
    for t_b in t_beams:
        fx = far_x0 + t_b * span
        fy = far_y0 + t_b * (far_y1 - far_y0) - hull_sheer(t_b)
        y_start = int(round(fy - 0.16 * 12.0))
        y_end = int(round(fy + 1.18 * 12.0))

        for y in range(y_start, y_end + 1):
            s_y = (y - fy) / 12.0
            xc = int(round(fx + s_y * (-7.0)))

            # Subtle cast shadow 1px to the right where beam crosses hull surfaces
            right_bg = get_px(img, xc + 2, y)
            if right_bg in teal and right_bg != teal[0]:
                idx = teal.index(right_bg)
                put_px(img, xc + 2, y, teal[max(0, idx - 2)])
            elif right_bg in wood and right_bg != wood[0]:
                idx = wood.index(right_bg)
                put_px(img, xc + 2, y, wood[max(0, idx - 1)])

            if y == y_start or y == y_end:
                put_px(img, xc - 1, y, floorwood[0])
                put_px(img, xc, y, floorwood[0])
                put_px(img, xc + 1, y, floorwood[0])
            elif y == y_end - 1:
                # Visible front-facing end-grain thickness of the crossbeam
                put_px(img, xc - 1, y, floorwood[0])
                put_px(img, xc, y, floorwood[3])
                put_px(img, xc + 1, y, floorwood[0])
            else:
                put_px(img, xc - 1, y, floorwood[0])
                is_lashing = (
                    (-0.10 <= s_y <= -0.02)
                    or (0.11 <= s_y <= 0.19)
                    or (0.81 <= s_y <= 0.89)
                    or (1.01 <= s_y <= 1.09)
                )
                if is_lashing:
                    put_px(img, xc, y, cream[5])
                    put_px(img, xc + 1, y, straw[2])
                else:
                    lit_timber = cedar[6] if (t_b < 0.6 and s_y < 0.55) else cedar[5]
                    put_px(img, xc, y, lit_timber)
                    put_px(img, xc + 1, y, floorwood[1])

        # Drop shadow under overhanging near-end of each crossbeam onto near hull's turquoise side
        xc_tip = int(round(fx + 1.18 * (-7.0)))
        for sx in (xc_tip - 1, xc_tip, xc_tip + 1):
            below = get_px(img, sx, y_end + 1)
            if below in teal:
                put_px(img, sx, y_end + 1, teal[0])

    # 5. Small planked wooden deck platform centered between the hulls on top of the crossbeams
    t_min, t_max = 0.33, 0.67
    s_min, s_max = 0.27, 0.75

    def in_platform(px_x: int, px_y: int) -> bool:
        tv, sv = xy_to_ts(px_x, px_y)
        return (t_min <= tv <= t_max) and (s_min <= sv <= s_max)

    # Platform drop shadow onto center crossbeam & far hull lower bilge
    for y in range(h):
        for x in range(w):
            if not in_platform(x, y) and (in_platform(x - 1, y) or in_platform(x, y - 1)):
                cur = get_px(img, x, y)
                if cur in teal and cur != teal[0]:
                    put_px(img, x, y, teal[max(0, teal.index(cur) - 2)])
                elif cur in cedar and cur != cedar[0]:
                    put_px(img, x, y, floorwood[1])

    for y in range(h):
        for x in range(w):
            if not in_platform(x, y):
                continue
            tv, sv = xy_to_ts(x, y)
            neighbors_in = (
                in_platform(x - 1, y)
                and in_platform(x + 1, y)
                and in_platform(x, y - 1)
                and in_platform(x, y + 1)
            )
            if not neighbors_in:
                put_px(img, x, y, cedar[0])
            elif not in_platform(x, y + 2) or not in_platform(x + 2, y):
                # Front/right thickness bevel of the deck platform
                if sv > 0.63 or tv > 0.60:
                    put_px(img, x, y, cedar[2])
                else:
                    put_px(img, x, y, cedar[4])
            else:
                # Lengthwise wooden deck planks with 1px plank seams
                if abs(sv - 0.43) < 0.036 or abs(sv - 0.59) < 0.036:
                    put_px(img, x, y, cedar[2])
                else:
                    if tv < 0.44 and sv < 0.55:
                        put_px(img, x, y, cedar[6])
                    elif tv < 0.56:
                        put_px(img, x, y, cedar[5])
                    else:
                        put_px(img, x, y, cedar[4])

    return img


def draw_deck_mop_tub() -> Image.Image:
    random.seed(202)
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    asphalt = RAMPS["asphalt"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    steel = RAMPS["steel"]
    glass = RAMPS["glass"]
    coolwhite = RAMPS["coolwhite"]
    white = RAMPS["white"]
    cream = RAMPS["cream"]
    red = RAMPS["red"]
    aka = RAMPS["aka"]
    straw = RAMPS["straw"]

    cx = 15.5
    cy_top, rx_top, ry_top = 27.5, 12.5, 4.5
    cy_in, rx_in, ry_in = 27.6, 10.5, 3.3
    cy_wat, rx_wat, ry_wat = 28.4, 10.2, 2.9
    cy_bot, rx_bot, ry_bot = 41.2, 10.2, 3.4

    # 1. Soft opaque contact shadow under the wooden tub
    for y in range(38, 47):
        for x in range(3, 30):
            d_sh = ((x - 16.3) / 11.4) ** 2 + ((y - 42.7) / 3.7) ** 2
            if d_sh <= 0.72:
                put_px(img, x, y, asphalt[0])
            elif d_sh <= 1.0:
                put_px(img, x, y, asphalt[1])

    # 2. Coopered wooden tub body (tapered vertical staves + cylindrical top-left lighting)
    stave_seams = (-0.68, -0.36, -0.04, 0.28, 0.60)
    for y in range(27, 46):
        t_y = max(0.0, min(1.0, (y - cy_top) / (cy_bot - cy_top)))
        half_w = rx_top + (rx_bot - rx_top) * t_y
        x_min = int(math.ceil(cx - half_w))
        x_max = int(math.floor(cx + half_w))
        seam_xs = {int(round(cx + sg * half_w)) for sg in stave_seams}

        for x in range(x_min, x_max + 1):
            dx_top = abs(x - cx) / rx_top
            y_rim_front = cy_top + ry_top * math.sqrt(max(0.0, 1.0 - min(1.0, dx_top) ** 2))
            if y < int(math.floor(y_rim_front)):
                continue

            dx_bot = abs(x - cx) / rx_bot
            if dx_bot <= 1.0:
                y_bot_curve = cy_bot + ry_bot * math.sqrt(max(0.0, 1.0 - dx_bot ** 2))
            else:
                # Tapered side wall above cy_bot
                y_bot_curve = cy_top + (cy_bot - cy_top) * ((rx_top - abs(x - cx)) / (rx_top - rx_bot))

            y_bot_int = int(round(y_bot_curve))
            if y > y_bot_int:
                continue

            # Outer silhouette outline of wooden tub
            if x == x_min or x == x_max or y == y_bot_int:
                put_px(img, x, y, wood[0])
                continue

            u = (x - cx) / half_w
            if u < -0.78:
                s_idx = 3
            elif u < -0.58:
                s_idx = 5
            elif u < -0.30:
                s_idx = 6 if t_y < 0.62 else 5
            elif u < 0.00:
                s_idx = 5 if t_y < 0.72 else 4
            elif u < 0.30:
                s_idx = 4 if t_y < 0.70 else 3
            elif u < 0.60:
                s_idx = 3 if t_y < 0.68 else 2
            elif u < 0.82:
                s_idx = 2
            else:
                s_idx = 1

            # Overhanging rim lip cast shadow
            if y == int(round(y_rim_front)) + 1:
                s_idx = max(1, s_idx - 2)
            elif x in seam_xs:
                s_idx = max(1, s_idx - 1)
            elif ((x * 7 + y * 3) % 13 == 0) and s_idx > 1:
                s_idx -= 1

            put_px(img, x, y, wood[s_idx])

    # 3. Two curved steel barrel hoops with rivets
    for v_hoop in (0.28, 0.73):
        yc_h = cy_top + v_hoop * (cy_bot - cy_top)
        hw_h = rx_top + (rx_bot - rx_top) * v_hoop
        ry_h = ry_top + (ry_bot - ry_top) * v_hoop
        xh_min = int(math.ceil(cx - hw_h)) - 1
        xh_max = int(math.floor(cx + hw_h)) + 1

        for x in range(xh_min, xh_max + 1):
            u = max(-1.0, min(1.0, (x - cx) / hw_h))
            yh = int(round(yc_h + ry_h * math.sqrt(max(0.0, 1.0 - u * u))))
            if x == xh_min or x == xh_max:
                put_px(img, x, yh, steel[0])
                put_px(img, x, yh + 1, steel[0])
                continue

            if u < -0.72:
                c_top, c_bot = steel[3], steel[2]
            elif u < -0.30:
                c_top, c_bot = steel[5], steel[4]
            elif u < 0.12:
                c_top, c_bot = steel[4], steel[3]
            elif u < 0.52:
                c_top, c_bot = steel[3], steel[2]
            else:
                c_top, c_bot = steel[2], steel[1]

            # Small rivets on hoops
            if x in (13, 21):
                c_top = steel[6] if x == 13 else steel[4]

            put_px(img, x, yh, c_top)
            put_px(img, x, yh + 1, c_bot)

            # 1px shadow cast by hoop onto staves below
            under = get_px(img, x, yh + 2)
            if under in wood and under != wood[0]:
                put_px(img, x, yh + 2, wood[max(1, wood.index(under) - 1)])

    # 4. Top plane of wooden tub: outer rim, wet inner staves, and soapy water
    def in_outer_rim(px_x: int, px_y: int) -> bool:
        return ((px_x - cx) / rx_top) ** 2 + ((px_y - cy_top) / ry_top) ** 2 <= 1.0

    def in_inner_rim(px_x: int, px_y: int) -> bool:
        return ((px_x - cx) / rx_in) ** 2 + ((px_y - cy_in) / ry_in) ** 2 <= 1.0

    def in_water(px_x: int, px_y: int) -> bool:
        return in_inner_rim(px_x, px_y) and (
            ((px_x - cx) / rx_wat) ** 2 + ((px_y - cy_wat) / ry_wat) ** 2 <= 1.0
        )

    def draw_rim_pixel(px_x: int, px_y: int) -> None:
        edge = not (
            in_outer_rim(px_x - 1, px_y)
            and in_outer_rim(px_x + 1, px_y)
            and in_outer_rim(px_x, px_y - 1)
            and in_outer_rim(px_x, px_y + 1)
        )
        if edge:
            put_px(img, px_x, px_y, wood[0])
            return
        inner_adj = (
            in_inner_rim(px_x - 1, px_y)
            or in_inner_rim(px_x + 1, px_y)
            or in_inner_rim(px_x, px_y - 1)
            or in_inner_rim(px_x, px_y + 1)
        )
        light_score = (px_x - cx) / rx_top + (px_y - cy_top) / ry_top
        if inner_adj and px_y < cy_top:
            put_px(img, px_x, px_y, wood[2])
        elif light_score < -0.55:
            put_px(img, px_x, px_y, cedar[5])
        elif light_score < 0.05:
            put_px(img, px_x, px_y, wood[6])
        elif light_score < 0.65:
            put_px(img, px_x, px_y, wood[5])
        else:
            put_px(img, px_x, px_y, wood[4])

    for y in range(22, 34):
        for x in range(2, 30):
            if not in_outer_rim(x, y):
                continue
            if not in_inner_rim(x, y):
                draw_rim_pixel(x, y)
            elif not in_water(x, y):
                # Wet dark inner wooden staves visible above water along back wall
                stave_dark = (x in (9, 13, 17, 21))
                if stave_dark or y <= 24:
                    put_px(img, x, y, wood[1])
                else:
                    put_px(img, x, y, wood[2] if x < 18 else wood[1])
            else:
                # Blue-cyan soapy water base
                if y <= 26:
                    wcol = glass[2] if x < 20 else glass[1]
                elif y == 27:
                    wcol = glass[3] if x < 22 else glass[2]
                elif y <= 29:
                    wcol = glass[4] if x < 21 else glass[3]
                else:
                    wcol = glass[5] if 9 <= x <= 19 else glass[4]
                put_px(img, x, y, wcol)

    # Asymmetric frothy soap suds and scattered bubbles on the water surface
    foam_map = {
        (7, 27): glass[6],
        (8, 27): coolwhite[4],
        (7, 28): coolwhite[3],
        (18, 26): glass[6],
        (19, 26): coolwhite[4],
        (20, 26): coolwhite[5],
        (21, 26): coolwhite[3],
        (19, 27): glass[6],
        (20, 27): white[6],
        (21, 27): coolwhite[4],
        (22, 27): glass[6],
        (23, 28): coolwhite[4],
        (24, 28): glass[6],
        (17, 29): glass[6],
        (19, 29): coolwhite[5],
        (20, 29): glass[6],
        (16, 30): glass[5],
    }
    for (fx, fy), fcol in foam_map.items():
        if in_water(fx, fy):
            put_px(img, fx, fy, fcol)

    # 5. ONE rope mop standing in the tub, leaning left, with mop head soaking in the water
    # Radiating twisted cotton rope strands fanning into the soapy water from (13, 25)
    strand_offsets = (-4.2, -2.8, -1.4, 0.0, 1.4, 2.8, 4.0)
    for idx_s, off in enumerate(strand_offsets):
        for step in range(11):
            t_s = step / 10.0
            sx = int(round(13.3 + off * (0.28 + 0.78 * t_s)))
            sy = int(round(25.4 + 4.8 * t_s))
            if sy >= 27 and not in_water(sx, sy):
                continue
            if sy <= 26:
                col = cream[5] if off < 0 else (cream[4] if off < 2.0 else cream[3])
                if idx_s in (0, 6):
                    col = cream[1]
            elif sy == 27:
                if idx_s % 2 == 1:
                    col = cream[2] if off > 0 else cream[3]
                else:
                    col = cream[5] if off <= 0 else cream[4]
            elif sy == 28:
                # Half-submerged wet rope transition
                col = cream[3] if (idx_s % 2 == 0 and off <= 1.5) else coolwhite[2]
            else:
                # Submerged rope strands under blue soapy water
                col = glass[5] if (idx_s % 2 == 0) else glass[3]
            put_px(img, sx, sy, col)

    # Outline & strand creases on exposed upper crown of rope mop head (just above waterline)
    crown_details = {
        (11, 25): cream[0],
        (12, 26): cream[5],
        (13, 26): cream[4],
        (14, 26): cream[1],
        (15, 26): cream[3],
        (16, 26): cream[0],
        (10, 27): cream[1],
        (12, 27): cream[2],
        (14, 27): cream[2],
        # Soap suds lapping directly across the submerged rope strands
        (9, 28): coolwhite[5],
        (10, 29): glass[6],
        (12, 29): coolwhite[4],
        (15, 29): coolwhite[5],
        (16, 28): glass[6],
        (11, 30): white[6],
    }
    for (mx, my), mcol in crown_details.items():
        if my <= 26 or in_water(mx, my):
            put_px(img, mx, my, mcol)

    # Re-assert front wooden rim cleanly in front of water and mop head
    for y in range(29, 34):
        for x in range(3, 29):
            if in_outer_rim(x, y) and not in_inner_rim(x, y):
                draw_rim_pixel(x, y)

    # Mop steel collar / ferrule with red whipping cord binding at (12..15, 24..25)
    put_px(img, 11, 24, steel[0])
    put_px(img, 12, 24, steel[5])
    put_px(img, 13, 24, steel[3])
    put_px(img, 14, 24, steel[1])
    put_px(img, 15, 24, steel[0])

    put_px(img, 11, 25, red[0])
    put_px(img, 12, 25, red[4])
    put_px(img, 13, 25, red[3])
    put_px(img, 14, 25, red[1])
    put_px(img, 15, 25, red[0])

    # Leaning wooden mop handle (from collar y=23 up-left to top grip cap y=2)
    put_px(img, 5, 2, red[0])
    put_px(img, 6, 2, red[0])
    for y in range(3, 24):
        xl = int(round(4.0 + (y - 3) * (7.2 / 20.0)))
        if y <= 5:
            # Painted red handle grip cap at top
            put_px(img, xl, y, red[0])
            put_px(img, xl + 1, y, red[5] if y == 3 else red[4])
            put_px(img, xl + 2, y, red[3] if y == 3 else red[2])
            put_px(img, xl + 3, y, red[0])
        else:
            put_px(img, xl, y, cedar[0])
            put_px(img, xl + 1, y, cedar[6] if y < 14 else cedar[5])
            put_px(img, xl + 2, y, cedar[3])
            put_px(img, xl + 3, y, cedar[0])

    # 6. Wooden scrub brush with stiff golden straw bristles perched on the front-right rim
    brush_yb = {19: 32, 20: 32, 21: 31, 22: 31, 23: 30, 24: 30, 25: 29, 26: 29}

    # Cast shadow on tub rim & upper right staves directly below the scrub brush
    for bx, yb in brush_yb.items():
        sh_cur = get_px(img, bx, yb + 1)
        if sh_cur[3] == 255:
            put_px(img, bx, yb + 1, wood[0])
    if get_px(img, 27, 29)[3] == 255:
        put_px(img, 27, 29, wood[0])

    # Left and right end-cap outlines of scrub brush
    put_px(img, 18, 28, aka[0])
    put_px(img, 18, 29, aka[0])
    put_px(img, 18, 30, straw[0])
    put_px(img, 18, 31, straw[0])

    put_px(img, 27, 25, aka[0])
    put_px(img, 27, 26, aka[0])
    put_px(img, 27, 27, straw[0])
    put_px(img, 27, 28, straw[0])

    # Brush wooden back (aka hardwood) + striped bristle skirt (straw)
    for bx, yb in brush_yb.items():
        # Top outline of brush block
        put_px(img, bx, yb - 5, aka[0])

        # Lit top plane of contoured wooden brush block
        if bx <= 20:
            top_col = aka[7]
        elif bx <= 23:
            top_col = aka[6]
        elif bx <= 25:
            top_col = aka[5]
        else:
            top_col = aka[4]
        put_px(img, bx, yb - 4, top_col)

        # Shaded front bevel of wooden brush block
        if bx <= 21:
            side_col = aka[4]
        elif bx <= 24:
            side_col = aka[3]
        else:
            side_col = aka[2]
        put_px(img, bx, yb - 3, side_col)

        # Two rows of stiff vertical golden straw bristles
        is_bright_tuft = (bx % 2 == 0)
        if is_bright_tuft:
            b_up = straw[5] if bx <= 23 else straw[4]
            b_lo = straw[4] if bx <= 23 else straw[3]
        else:
            b_up = straw[3] if bx <= 23 else straw[2]
            b_lo = straw[2] if bx <= 23 else straw[1]
        put_px(img, bx, yb - 2, b_up)
        put_px(img, bx, yb - 1, b_lo)

        # Bristle tips resting on the wooden rim
        if bx in (19, 26):
            put_px(img, bx, yb, straw[0])
        else:
            put_px(img, bx, yb, straw[1] if not is_bright_tuft else straw[2])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-double-hull-canoe", 48, 32, draw_double_hull_canoe()),
        ("fa-deck-mop-tub", 32, 48, draw_deck_mop_tub()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()