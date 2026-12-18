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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def in_ellipse(x, y, cx, cy, rx, ry):
    if rx <= 0 or ry <= 0:
        return False
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def dist_to_segment(px, py, x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    len_sq = dx * dx + dy * dy
    if len_sq == 0:
        return math.hypot(px - x1, py - y1), 0.0
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / len_sq))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y), t


def render_masked_layer(img, mask, outline_col, shade_fn):
    for (x, y) in mask:
        is_border = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if is_border:
            put_px(img, x, y, outline_col)
        else:
            put_px(img, x, y, shade_fn(x, y))


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 RGBA, got {img.size} {img.mode}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_ale_stein_footstool():
    """
    fa-ale-stein-footstool (32x32):
    A knee-high oak tankard stands on its pewter base with a cream foam-shaped
    cushion filling the rim and a thick square handle at one side.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under base and handle overhang
    for y in range(23, 31):
        for x in range(2, 30):
            d_base = ((x - 13.0) / 11.2) ** 2 + ((y - 27.3) / 3.0) ** 2
            d_hndl = ((x - 24.5) / 4.6) ** 2 + ((y - 25.8) / 2.0) ** 2
            if d_base <= 1.0 or d_hndl <= 1.0:
                if d_base <= 0.62:
                    put_px(img, x, y, ink[0])
                else:
                    put_px(img, x, y, pavement[0])

    # 2. Thick square handle on the right side (3/4 view showing top plane & square hole)
    handle_mask = set()
    for y in range(12, 25):
        for x in range(20, 30):
            in_hole = (22 <= x <= 25) and (16 <= y <= 20)
            if not in_hole:
                handle_mask.add((x, y))

    def shade_handle(x, y):
        if y == 13:
            # 3/4 top plane of upper square handle bar
            return wood[6] if x <= 25 else wood[5]
        if y == 14:
            return wood[4] if x <= 26 else wood[3]
        if y == 22 and x <= 26:
            # Visible top inner ledge of lower square bar
            return wood[4]
        if y >= 22:
            return wood[2] if x <= 26 else wood[1]
        # Vertical square outer post (x in 27..28)
        if x == 27:
            return wood[4] if y <= 18 else wood[3]
        return wood[2] if y <= 19 else wood[1]

    render_masked_layer(img, handle_mask, wood[0], shade_handle)
    # Reinforce crisp square corner bevels on handle
    put_px(img, 27, 15, wood[4])
    put_px(img, 28, 15, wood[2])
    put_px(img, 27, 21, wood[3])
    put_px(img, 28, 21, wood[1])

    # 3. Flared sculpted pewter base
    base_mask = set()
    cx = 13.0
    for y in range(21, 30):
        for x in range(2, 25):
            in_foot = in_ellipse(x, y, cx, 25.8, 10.4, 3.1)
            in_collar = in_ellipse(x, y, cx, 23.6, 9.7, 2.7)
            in_neck = (23 <= y <= 26) and abs(x - cx) <= 9.7
            if in_foot or in_collar or in_neck:
                base_mask.add((x, y))

    def shade_pewter_base(x, y):
        u = (x - cx) / 10.0
        # Stepped molding ridge along the pewter base
        y_ridge = 24.4 + 1.8 * math.sqrt(max(0.0, 1.0 - min(1.0, u * u)))
        on_ridge_hi = abs(y - (y_ridge + 0.6)) < 0.55
        on_ridge_groove = abs(y - (y_ridge - 0.4)) < 0.50

        if u < -0.72:
            idx = 3
        elif u < -0.38:
            idx = 5
        elif u < -0.04:
            idx = 4
        elif u < 0.30:
            idx = 3
        elif u < 0.64:
            idx = 2
        else:
            idx = 1

        if on_ridge_groove:
            idx = max(1, idx - 1)
        elif on_ridge_hi and u < 0.35:
            idx = min(6, idx + 1)
        return steel[idx]

    render_masked_layer(img, base_mask, steel[0], shade_pewter_base)
    # Small pewter base rivets
    for rx_pos, col_hi, col_sh in [(7, steel[6], steel[3]), (13, steel[5], steel[2]), (19, steel[3], steel[1])]:
        ry_pos = 26 if rx_pos == 13 else 25
        put_px(img, rx_pos, ry_pos, col_hi)
        put_px(img, rx_pos, ry_pos + 1, col_sh)

    # 4. Tapered oak tankard stave body
    oak_mask = set()
    for y in range(6, 26):
        t = max(0.0, min(1.0, (y - 9.5) / (22.3 - 9.5)))
        rx_y = 8.8 + t * (9.5 - 8.8)
        for x in range(3, 24):
            in_top = in_ellipse(x, y, cx, 9.5, 8.8, 3.6)
            in_bot = in_ellipse(x, y, cx, 22.3, 9.5, 2.6)
            in_shaft = (9.5 <= y <= 22.3) and (abs(x - cx) <= rx_y)
            if in_top or in_bot or in_shaft:
                oak_mask.add((x, y))

    def shade_oak_body(x, y):
        t = max(0.0, min(1.0, (y - 9.5) / 12.8))
        rx_y = 8.8 + t * 0.7
        u = (x - cx) / rx_y

        # Front oak rim lip right beneath the foam cushion
        y_rim_front = 9.6 + 3.4 * math.sqrt(max(0.0, 1.0 - min(1.0, u * u)))
        if y <= y_rim_front + 0.9:
            if abs(y - (y_rim_front + 0.6)) < 0.55:
                return wood[1] if u > 0.2 else wood[2]
            if u < -0.25:
                return wood[6]
            if u < 0.25:
                return wood[5]
            return wood[3] if u < 0.65 else wood[2]

        # Vertical oak stave seams
        for seam_u in (-0.54, -0.16, 0.22, 0.58):
            if abs(u - seam_u) < (0.058 if rx_y > 9.0 else 0.062):
                return wood[2] if u < -0.2 else wood[1]

        # Cylindrical top-left lit oak staves with subtle wood grain
        if u < -0.56:
            base_idx = 4 if y < 19 else 3
        elif u < -0.18:
            base_idx = 6 if y < 16 else 5
        elif u < 0.20:
            base_idx = 4 if y < 18 else 3
        elif u < 0.56:
            base_idx = 3 if y < 17 else 2
        else:
            base_idx = 2 if y < 15 else 1

        # Subtle vertical wood grain texture
        if (x + y * 2) % 7 == 0 and base_idx > 1 and u > -0.45:
            base_idx -= 1
        elif (x * 3 + y) % 11 == 0 and base_idx < 6 and u < 0.2:
            base_idx += 1
        return wood[base_idx]

    render_masked_layer(img, oak_mask, wood[0], shade_oak_body)

    # 5. Cream foam-shaped cushion filling the top rim (3/4 top surface ~38% of height)
    foam_puffs = [
        (13.0, 8.2, 8.0, 3.6),   # Rim-filling cushion base
        (8.7, 7.2, 3.7, 3.1),    # Left puff
        (12.3, 5.5, 4.5, 3.4),   # Tall top-left-center crown puff
        (16.5, 6.8, 4.0, 3.1),   # Top-right puff
        (9.6, 9.3, 3.9, 2.5),    # Front-left roll
        (15.2, 9.3, 4.3, 2.5),   # Front-right roll
        (10.6, 11.0, 2.3, 2.2),  # Classic foam-drip cushion lobe overlapping rim
    ]
    foam_mask = set()
    for y in range(1, 15):
        for x in range(3, 23):
            for (px_c, py_c, prx, pry) in foam_puffs:
                if in_ellipse(x, y, px_c, py_c, prx, pry):
                    foam_mask.add((x, y))
                    break

    def shade_foam_cushion(x, y):
        # Soft dome lighting from top-left across billowy foam cushion
        dx = (x - 10.5) / 8.5
        dy = (y - 5.2) / 6.5
        d = math.hypot(dx, dy)
        if y >= 11:
            return cream[3] if x <= 11 else cream[2]
        if d < 0.36:
            return cream[6]
        if d < 0.68:
            return cream[5]
        if d < 0.98:
            return cream[4]
        if d < 1.25:
            return cream[3]
        return cream[2] if x < 18 else cream[1]

    render_masked_layer(img, foam_mask, cream[0], shade_foam_cushion)

    # Sculpted plush cushion dimples & foam-puff highlights
    foam_details = [
        (10, 4, cream[6]), (11, 4, cream[6]), (12, 4, cream[6]),
        (7, 6, cream[6]), (8, 6, cream[6]),
        (15, 5, cream[5]), (16, 5, cream[5]),
        (10, 10, cream[5]),
        # Tufted puff creases showing foam-cushion upholstery
        (10, 7, cream[3]), (11, 8, cream[3]),
        (14, 7, cream[3]), (15, 8, cream[2]),
        (12, 9, cream[3]), (13, 10, cream[2]),
        (18, 8, cream[2]), (19, 8, cream[1]),
    ]
    for fx, fy, fcol in foam_details:
        if (fx, fy) in foam_mask:
            put_px(img, fx, fy, fcol)

    return img


def draw_ham_carving_cradle():
    """
    fa-ham-carving-cradle (32x32):
    A whole brown smoked ham rests diagonally in a low V-shaped oak cradle,
    its narrow wrapped end lifted clear of the nearer support.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    brick = PAL["brick"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the low V-cradle trestles and rails
    for y in range(20, 31):
        for x in range(2, 30):
            d_far = ((x - 8.5) / 6.2) ** 2 + ((y - 23.8) / 2.2) ** 2
            d_near = ((x - 22.5) / 7.2) ** 2 + ((y - 28.2) / 2.3) ** 2
            d_rail, _ = dist_to_segment(x, y, 8.5, 23.8, 22.5, 28.0)
            if d_far <= 1.0 or d_near <= 1.0 or d_rail <= 2.3:
                if d_far <= 0.55 or d_near <= 0.55 or d_rail <= 1.1:
                    put_px(img, x, y, ink[0])
                else:
                    put_px(img, x, y, pavement[0])

    # 2. Far/rear V-support (back arm & base) + connecting longitudinal oak cradle rails
    back_cradle_mask = set()
    for y in range(8, 28):
        for x in range(3, 26):
            # Back-right V-arm of far support peeking behind upper-left of ham
            d_back_arm, _ = dist_to_segment(x, y, 9.0, 19.5, 13.5, 10.0)
            # Base block of far support
            in_far_base = (4 <= x <= 13) and (20 <= y <= 24) and (y - 20 <= (x - 2) * 0.6 + 2)
            # Upper-right longitudinal stretcher rail
            d_rail_hi, _ = dist_to_segment(x, y, 11.5, 18.0, 25.0, 23.0)
            # Lower-left longitudinal stretcher rail
            d_rail_lo, _ = dist_to_segment(x, y, 6.0, 21.5, 18.5, 26.8)
            # Center cradle trough plank supporting the ham's underside
            d_bed, _ = dist_to_segment(x, y, 8.5, 19.5, 17.0, 23.0)
            if (
                d_back_arm <= 2.1
                or in_far_base
                or d_rail_hi <= 1.75
                or d_rail_lo <= 1.75
                or d_bed <= 1.8
            ):
                back_cradle_mask.add((x, y))

    def shade_back_cradle(x, y):
        d_hi, _ = dist_to_segment(x, y, 11.5, 17.3, 25.0, 22.3)
        d_lo, _ = dist_to_segment(x, y, 6.0, 20.8, 18.5, 26.1)
        if y <= 13:
            return cedar[4] if x <= 13 else wood[4]
        if d_hi <= 1.0 or d_lo <= 1.0:
            return wood[5] if x < 17 else wood[4]
        return wood[3] if x < 14 else wood[2]

    render_masked_layer(img, back_cradle_mask, wood[0], shade_back_cradle)

    # 3. Whole brown smoked ham resting diagonally, tapering up-right
    # Centerline points (cx, cy, rx, ry) from plump butt (left) to lifted hock tip (upper-right)
    ham_spine = [
        (8.8, 13.8, 4.4, 4.6),
        (10.8, 13.2, 5.4, 5.5),
        (13.0, 12.4, 5.2, 5.1),
        (15.2, 11.5, 4.5, 4.3),
        (17.4, 10.6, 3.7, 3.5),
        (19.4, 9.8, 3.0, 2.8),
    ]
    wrap_spine = [
        (20.8, 9.2, 2.6, 2.6),
        (22.5, 8.5, 2.3, 2.3),
        (24.2, 7.8, 2.1, 2.0),
        (25.8, 7.2, 1.9, 1.8),
    ]
    tip_spine = [
        (27.3, 6.6, 1.6, 1.5),
        (28.4, 6.1, 1.3, 1.3),
    ]

    ham_mask = set()
    wrap_mask = set()
    tip_mask = set()

    for y in range(3, 21):
        for x in range(3, 31):
            for (scx, scy, srx, sry) in tip_spine:
                if in_ellipse(x, y, scx, scy, srx, sry):
                    tip_mask.add((x, y))
                    break
            for (scx, scy, srx, sry) in wrap_spine:
                if in_ellipse(x, y, scx, scy, srx, sry):
                    wrap_mask.add((x, y))
                    break
            # Slight flared parchment ruffle at x=20
            if in_ellipse(x, y, 20.3, 9.4, 1.6, 3.1):
                wrap_mask.add((x, y))
            for (scx, scy, srx, sry) in ham_spine:
                if in_ellipse(x, y, scx, scy, srx, sry):
                    ham_mask.add((x, y))
                    break

    # Protruding smoked hock bone tip at the far lifted end
    render_masked_layer(
        img,
        tip_mask,
        cha[0],
        lambda x, y: cha[6] if y <= 6 else cha[3],
    )

    # Whole smoked brown ham body
    def shade_smoked_ham(x, y):
        # Diagonal cylinder + spherical lighting from top-left
        axis_y = 13.6 - (x - 9.5) * 0.38
        rel_y = y - axis_y
        top_left_bias = (x - 11.0) * 0.12

        val = rel_y + top_left_bias
        if val < -2.6:
            col = cha[6]
        elif val < -1.1:
            col = cha[5]
        elif val < 0.6:
            col = cha[4]
        elif val < 2.2:
            col = cha[3]
        elif val < 3.5:
            col = cha[2]
        else:
            col = cha[1]

        # Subtle diamond-scored smoked glaze pattern on the top plane
        if -2.8 <= rel_y <= 1.2 and 7 <= x <= 17:
            if (x + y) % 4 == 0 and (x - y) % 4 == 0:
                return brick[3] if val >= -1.0 else cha[4]
        return col

    render_masked_layer(img, ham_mask, cha[0], shade_smoked_ham)
    # Warm glossy smoked glaze highlights on top-left curve
    for gx, gy, gcol in [
        (9, 9, cha[7]), (10, 9, cha[7]), (11, 9, cha[7]),
        (12, 9, cha[6]), (8, 10, cha[6]), (13, 8, cha[6]),
    ]:
        if (gx, gy) in ham_mask:
            put_px(img, gx, gy, gcol)

    # Narrow parchment/linen wrapped end lifted clear above the nearer support
    def shade_ham_wrap(x, y):
        axis_y = 9.3 - (x - 20.5) * 0.38
        rel_y = y - axis_y
        # Twine binding around middle of the parchment wrap
        if abs((x - 23.3) + (y - 8.2) * 0.35) < 0.65:
            return straw[4] if rel_y < 0 else straw[1]
        if rel_y < -1.0:
            return cream[6]
        if rel_y < 0.3:
            return cream[5]
        if rel_y < 1.3:
            return cream[3]
        return cream[2]

    render_masked_layer(img, wrap_mask, cream[0], shade_ham_wrap)

    # 4. Front-left V-horn of the far support (cradling the lower-left cheek of the ham)
    front_left_horn = set()
    for y in range(13, 24):
        for x in range(3, 10):
            d_horn, _ = dist_to_segment(x, y, 4.5, 14.5, 8.2, 21.5)
            if d_horn <= 1.95:
                front_left_horn.add((x, y))

    def shade_front_left_horn(x, y):
        if y <= 16 or x <= 5:
            return cedar[4] if y <= 15 else wood[5]
        return wood[3] if y <= 20 else wood[2]

    render_masked_layer(img, front_left_horn, wood[0], shade_front_left_horn)

    # 5. Nearer V-shaped oak support in foreground (well below the lifted narrow wrapped end)
    # Note: at x=20..28, wrapped end bottom is y=8..12, while nearer V-support starts at y=17..23,
    # leaving 5-10 pixels of completely clear open space beneath the lifted wrapped end.
    near_support_mask = set()
    for y in range(16, 30):
        for x in range(16, 30):
            # V-notch top profile: left peak at (17.5, 18.0), V-valley at (23.0, 23.0), right peak at (28.0, 17.0)
            if x <= 23:
                v_top = 18.0 + max(0.0, (x - 18.0)) * 1.0
            else:
                v_top = 23.0 - (x - 23.0) * 1.2

            # Bottom profile with carved trestle feet at sides
            if 21 <= x <= 24:
                y_bot = 27.2
            elif x < 21:
                y_bot = 28.8
            else:
                y_bot = 28.0

            if v_top <= y <= y_bot:
                near_support_mask.add((x, y))

    def shade_near_support(x, y):
        if x <= 23:
            v_top = 18.0 + max(0.0, (x - 18.0)) * 1.0
        else:
            v_top = 23.0 - (x - 23.0) * 1.2

        # Bright 3/4 top bevels along the V-shaped cradle notch
        if y <= v_top + 1.8:
            return cedar[5] if x <= 23 else cedar[4]
        if x >= 27:
            return wood[1]
        if x <= 19:
            return wood[4] if y <= 24 else wood[3]
        if x <= 24:
            return wood[3] if y <= 25 else wood[2]
        return wood[2]

    render_masked_layer(img, near_support_mask, wood[0], shade_near_support)

    return img


def draw_onion_braid_wreath():
    """
    fa-onion-braid-wreath (32x32):
    Six plump purple onions braided into a thick wreath lean against a short
    chopping block, leaving a clear round opening beneath the straw knot.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    pink = PAL["pink"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]

    # Protected clear round opening center & radius directly beneath the straw knot
    hole_cx, hole_cy, hole_r = 19.0, 14.5, 3.15

    def in_clear_opening(x, y):
        return (x - hole_cx) ** 2 + (y - hole_cy) ** 2 < (hole_r ** 2)

    # 1. Soft opaque contact shadow under short chopping block and leaning wreath
    for y in range(21, 31):
        for x in range(1, 30):
            d_blk = ((x - 8.2) / 7.2) ** 2 + ((y - 24.0) / 2.3) ** 2
            d_wrt = ((x - 19.2) / 8.5) ** 2 + ((y - 27.6) / 2.3) ** 2
            if d_blk <= 1.0 or d_wrt <= 1.0:
                if d_blk <= 0.58 or d_wrt <= 0.55:
                    put_px(img, x, y, ink[0])
                else:
                    put_px(img, x, y, pavement[0])

    # 2. Short butcher's chopping block at back-left (x=1..15, y=11..25)
    # 3/4 top end-grain plane ~45% of block height + short vertical stave/bark front
    blk_cx = 8.2
    blk_rx = 6.8
    block_side_mask = set()
    block_top_mask = set()

    for y in range(11, 26):
        for x in range(1, 16):
            if in_clear_opening(x, y):
                continue
            in_top = in_ellipse(x, y, blk_cx, 14.5, blk_rx, 3.2)
            in_bot = in_ellipse(x, y, blk_cx, 21.8, blk_rx, 2.7)
            in_wall = (14.5 <= y <= 21.8) and (abs(x - blk_cx) <= blk_rx)
            if in_top:
                block_top_mask.add((x, y))
            if in_top or in_bot or in_wall:
                block_side_mask.add((x, y))

    def shade_block_side(x, y):
        u = (x - blk_cx) / blk_rx
        # Vertical stave/bark grooves
        if x in (5, 9, 12):
            return wood[2] if x == 5 else wood[1]
        # Cast shadow on right side where the onion wreath leans against the block
        if x >= 11:
            return wood[1]
        if u < -0.4:
            return wood[4]
        if u < 0.15:
            return wood[5] if y < 20 else wood[4]
        return wood[3] if y < 21 else wood[2]

    render_masked_layer(img, block_side_mask, wood[0], shade_block_side)

    def shade_block_top(x, y):
        # Cast shadow from leaning wreath along right rim of chopping surface
        if x >= 12:
            return cedar[2]
        ring_d = math.hypot((x - blk_cx) / 4.2, (y - 14.5) / 1.9)
        if abs(ring_d - 0.85) < 0.22:
            return cedar[4] if x < 9 else cedar[3]
        if ring_d < 0.28:
            return cedar[3]
        if x <= 8 and y <= 14:
            return cedar[6]
        return cedar[5] if x <= 10 else cedar[4]

    render_masked_layer(img, block_top_mask, cedar[0], shade_block_top)
    # Small cleaver chop marks on the top plane
    put_px(img, 6, 14, cedar[2])
    put_px(img, 7, 14, cedar[2])
    put_px(img, 7, 15, cedar[6])

    # 3. Thick braided straw wreath core, inner ring collar, and top straw knot + loop
    straw_mask = set()
    for y in range(2, 27):
        for x in range(8, 30):
            if in_clear_opening(x, y):
                continue
            # Braided wreath ring around the clear round opening
            d_ring = math.hypot((x - 19.0) / 1.0, (y - 15.8) / 1.08)
            in_ring = (3.0 <= d_ring <= 7.6) and (y >= 7)

            # Prominent straw knot directly above the clear round opening (y=6..11, x=16..22)
            in_knot = in_ellipse(x, y, 19.0, 8.6, 3.4, 2.7)
            # Hanging braided straw loop at top (y=2..6)
            in_loop = in_ellipse(x, y, 19.0, 4.3, 2.2, 2.3) and not (x == 19 and y == 4)
            # Short flared straw ears sticking out from the knot
            in_ear_l = (x in (14, 15)) and (y in (5, 6)) and (x + y >= 19)
            in_ear_r = (x in (23, 24)) and (y in (5, 6)) and ((38 - x) + y >= 19)

            if in_ring or in_knot or in_loop or in_ear_l or in_ear_r:
                straw_mask.add((x, y))

    def shade_straw(x, y):
        # Top straw knot shading (horizontal wrap bands)
        if y <= 11 and 15 <= x <= 23:
            if y <= 5:
                return straw[5] if x <= 19 else straw[3]
            if y in (8, 10):
                return straw[2] if x >= 19 else straw[3]
            if x <= 18:
                return straw[5]
            if x <= 20:
                return straw[4]
            return straw[2]

        # Diagonal braided straw twist along the wreath torus
        twist = (x + y) % 3
        top_left = (x < 19) and (y < 18)
        if twist == 0:
            return straw[5] if top_left else straw[4]
        if twist == 1:
            return straw[3]
        return straw[2] if not top_left else straw[3]

    render_masked_layer(img, straw_mask, straw[0], shade_straw)

    # 4. Six plump purple onions braided symmetrically around the wreath
    # Ordered back-to-front in 3/4 view so lower onions naturally overlap upper ones slightly
    onions = [
        # (cx, cy, rx, ry, tail_dx, tail_dy)
        (12.0, 10.0, 3.8, 3.5, -4, -2),  # 1: Upper-left (leaning on block top-right rim)
        (26.0, 10.0, 3.8, 3.5, 4, -2),   # 2: Upper-right
        (10.6, 16.5, 4.0, 3.7, -4, 0),   # 3: Mid-left (leaning against block front-right)
        (26.8, 16.5, 3.8, 3.7, 4, 0),    # 4: Mid-right
        (14.5, 22.9, 4.0, 3.7, -3, 3),   # 5: Bottom-left
        (23.5, 22.9, 4.0, 3.7, 3, 3),    # 6: Bottom-right
    ]

    for (ocx, ocy, orx, ory, tdx, tdy) in onions:
        onion_mask = set()
        for y in range(int(ocy - ory - 2), int(ocy + ory + 3)):
            for x in range(int(ocx - orx - 2), int(ocx + orx + 3)):
                if in_clear_opening(x, y):
                    continue
                # Plump bulb + slight pointed neck toward the straw braid
                if in_ellipse(x, y, ocx, ocy, orx, ory):
                    onion_mask.add((x, y))

        def shade_onion(x, y, cx0=ocx, cy0=ocy, rx0=orx, ry0=ory):
            # Spherical top-left lighting + curved purple onion skin rib lines
            lx = (x - (cx0 - rx0 * 0.32)) / rx0
            ly = (y - (cy0 - ry0 * 0.35)) / ry0
            d = math.hypot(lx, ly)

            # Subtle longitudinal onion skin rib
            ux = (x - cx0) / rx0
            rib = abs(abs(ux) - 0.38) < 0.11

            if d < 0.34:
                return pink[5]
            if d < 0.68:
                return pink[3] if rib else pink[4]
            if d < 1.02:
                return pink[2] if rib else pink[3]
            if d < 1.32:
                return pink[2]
            return pink[1]

        render_masked_layer(img, onion_mask, pink[0], shade_onion)

        # Tiny dry papery onion root/sprout tuft on outer edge
        tx = int(round(ocx + tdx))
        ty = int(round(ocy + tdy))
        if 0 <= tx < 32 and 0 <= ty < 32 and not in_clear_opening(tx, ty):
            put_px(img, tx, ty, straw[3] if tdx < 0 else straw[2])

    # 5. Guarantee the clear round opening beneath the straw knot is 100% transparent
    for y in range(32):
        for x in range(32):
            if in_clear_opening(x, y):
                img.putpixel((x, y), (0, 0, 0, 0))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-ale-stein-footstool": draw_ale_stein_footstool(),
        "fa-ham-carving-cradle": draw_ham_carving_cradle(),
        "fa-onion-braid-wreath": draw_onion_braid_wreath(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()