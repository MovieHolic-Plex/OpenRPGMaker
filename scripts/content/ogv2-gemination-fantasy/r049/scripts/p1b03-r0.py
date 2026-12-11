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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def is_edge(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-caravan-fan-bellows (32x32)
# Broad fan-shaped leather bellows lying on sand, stepped indigo top,
# three ochre pleats, blunt brass nozzle projecting left.
# ---------------------------------------------------------------------------
def build_caravan_fan_bellows():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMP["ink"]
    navy = RAMP["navy"]
    ochre = RAMP["floorwood"]
    brass = RAMP["yellow"]

    def in_fan_sector(x, y, y_center, r_max, dx_min, pad_top=0.0, pad_bot=0.0):
        dx = x - 4.0
        if dx < dx_min:
            return False
        dy = (y - y_center) / 0.56
        if math.hypot(dx, dy) > r_max:
            return False
        dy_top = -3.4 - 0.56 * (dx - 5.0) + pad_top
        dy_bot = 3.2 + 0.50 * (dx - 5.0) - pad_bot
        return dy_top <= dy <= dy_bot

    def fan_y_center(dx, z_frac):
        # Hinged closer on the left nozzle neck, opening wider toward the broad fan tail
        open_h = 6.2 + 5.8 * min(1.0, max(0.0, (dx - 5.0) / 19.5))
        return 10.6 + z_frac * open_h

    # 1. Opaque contact shadow under fan body and nozzle
    shadow_mask = set()
    for y in range(h):
        for x in range(w):
            dx = max(5.0, x - 4.5)
            yc = fan_y_center(dx, 1.06) + 1.2
            if in_fan_sector(x - 1, y, yc, 24.8, 4.5, pad_top=0.4, pad_bot=-0.4):
                shadow_mask.add((x, y))
    for x in range(2, 10):
        for y in range(18, 21):
            if (x == 2 or x == 9) and y == 20:
                continue
            shadow_mask.add((x, y))
    for (x, y) in shadow_mask:
        if is_edge(shadow_mask, x, y, w, h):
            put_px(img, x, y, ink[1])
        else:
            put_px(img, x, y, ink[0])

    # 2. Bottom indigo base board lip under the third pleat
    bot_board = set()
    for y in range(h):
        for x in range(w):
            dx = max(5.0, x - 4.0)
            yc = fan_y_center(dx, 1.0)
            if in_fan_sector(x, y, yc, 24.4, 5.0):
                bot_board.add((x, y))
    for (x, y) in bot_board:
        if is_edge(bot_board, x, y, w, h):
            put_px(img, x, y, navy[0])
        else:
            put_px(img, x, y, navy[1] if x > 21 else navy[2])

    # 3. Three ochre leather pleats rendered as 3D stacked accordion fan folds (bottom to top)
    # Each pleat p in (2, 1, 0) spans z in [p/3, (p+1)/3] with an outward ridge at mid-pleat.
    for p in (2, 1, 0):
        z_top = p / 3.0
        z_mid = (p + 0.48) / 3.0
        z_bot = (p + 0.96) / 3.0

        # Lower shaded fold of pleat (from ridge down to lower crease)
        lower_mask = set()
        upper_mask = set()
        ridge_mask = set()

        for y in range(h):
            for x in range(9, w):
                dx = x - 4.0
                # Sample dense sub-slices so each pleat forms a watertight 3D accordion bulge
                for s in range(7):
                    t = s / 6.0
                    z = z_top + t * (z_bot - z_top)
                    bulge = math.sin(t * math.pi)
                    r_cur = 23.5 + 2.1 * bulge
                    pad = 0.45 * (1.0 - bulge)
                    yc = fan_y_center(dx, z)
                    if in_fan_sector(x, y, yc, r_cur, 5.0, pad_top=pad, pad_bot=pad):
                        if t >= 0.55:
                            lower_mask.add((x, y))
                        elif t <= 0.38:
                            upper_mask.add((x, y))
                        else:
                            ridge_mask.add((x, y))

        pleat_all = lower_mask | ridge_mask | upper_mask
        for (x, y) in sorted(pleat_all, key=lambda pt: pt[1]):
            if is_edge(pleat_all, x, y, w, h):
                # Outer silhouette & bottom accordion crease outlined in darkest ochre ramp shade
                put_px(img, x, y, ochre[0])
            else:
                right_shade = 1 if x >= 25 else 0
                far_right = 1 if x >= 28 else 0
                if (x, y) in ridge_mask:
                    idx = max(1, 5 - right_shade - far_right)
                    put_px(img, x, y, ochre[idx])
                elif (x, y) in upper_mask:
                    idx = max(1, 4 - right_shade - far_right)
                    if x < 19 and (x + y + p) % 4 != 0:
                        idx = min(5, idx + 1)
                    put_px(img, x, y, ochre[idx])
                else:
                    # Downward-facing underside of pleat
                    idx = max(1, 2 - right_shade)
                    put_px(img, x, y, ochre[idx])

    # 4. Stepped Indigo Top Board (3 concentric fan steps + front board thickness)
    # Front lip thickness of Tier 1
    tier1_lip = set()
    tier1_top = set()
    for y in range(h):
        for x in range(9, w):
            if in_fan_sector(x, y, 10.5, 24.8, 5.0):
                tier1_top.add((x, y))
            if in_fan_sector(x, y - 1, 10.5, 24.8, 5.0):
                tier1_lip.add((x, y))

    tier1_combined = tier1_top | tier1_lip
    for (x, y) in tier1_combined:
        if is_edge(tier1_combined, x, y, w, h):
            put_px(img, x, y, navy[0])
        elif (x, y) not in tier1_top:
            put_px(img, x, y, navy[1])
        else:
            # Top plane of outer indigo step
            if (x - 1, y) not in tier1_top or (x, y - 1) not in tier1_top:
                put_px(img, x, y, navy[4] if x < 24 else navy[3])
            elif (x + 1, y) not in tier1_top or (x, y + 1) not in tier1_top:
                put_px(img, x, y, navy[2])
            else:
                put_px(img, x, y, navy[3] if (x + y) % 7 != 0 else navy[2])

    # Brass perimeter studs on outer indigo deck
    stud_coords = [(13, 8), (19, 6), (24, 6), (27, 10), (25, 15), (19, 15), (13, 13)]
    for sx, sy in stud_coords:
        if (sx, sy) in tier1_top:
            put_px(img, sx, sy, brass[4])
            if (sx + 1, sy + 1) in tier1_top:
                put_px(img, sx + 1, sy + 1, navy[1])

    # Step 2: Raised middle indigo terrace
    tier2_top = set()
    tier2_riser = set()
    for y in range(h):
        for x in range(10, w):
            if in_fan_sector(x, y, 9.8, 19.6, 6.5, pad_top=2.1, pad_bot=2.1):
                tier2_top.add((x, y))
            if in_fan_sector(x, y - 1, 9.8, 19.6, 6.5, pad_top=2.1, pad_bot=2.1):
                tier2_riser.add((x, y))

    for (x, y) in tier2_riser - tier2_top:
        if (x, y) in tier1_top:
            put_px(img, x, y, navy[0] if x > 18 else navy[1])

    for (x, y) in tier2_top:
        if (x - 1, y) not in tier2_top or (x, y - 1) not in tier2_top:
            put_px(img, x, y, navy[5] if x < 20 else navy[4])
        elif (x + 1, y) not in tier2_top or (x, y + 1) not in tier2_top:
            put_px(img, x, y, navy[2])
        else:
            put_px(img, x, y, navy[4] if x < 18 else navy[3])

    # Step 3: Highest inner stepped indigo boss
    tier3_top = set()
    tier3_riser = set()
    for y in range(h):
        for x in range(11, w):
            if in_fan_sector(x, y, 9.2, 14.2, 7.8, pad_top=4.1, pad_bot=4.1):
                tier3_top.add((x, y))
            if in_fan_sector(x, y - 1, 9.2, 14.2, 7.8, pad_top=4.1, pad_bot=4.1):
                tier3_riser.add((x, y))

    for (x, y) in tier3_riser - tier3_top:
        if (x, y) in tier2_top:
            put_px(img, x, y, navy[1])

    for (x, y) in tier3_top:
        if (x - 1, y) not in tier3_top or (x, y - 1) not in tier3_top:
            put_px(img, x, y, navy[5])
        elif (x + 1, y) not in tier3_top or (x, y + 1) not in tier3_top:
            put_px(img, x, y, navy[3])
        else:
            put_px(img, x, y, navy[4])

    # 5. Blunt Brass Nozzle projecting left (x = 1..10)
    # Flanged brass collar clamping bellows neck (x = 7..10, y = 8..19)
    draw.rectangle([7, 8, 9, 19], fill=brass[0])
    put_px(img, 10, 9, brass[0])
    put_px(img, 10, 18, brass[0])
    for y in range(9, 19):
        if y == 9:
            c_l, c_r = brass[5], brass[4]
        elif y in (10, 11):
            c_l, c_r = brass[4], brass[3]
        elif y in (12, 13, 14):
            c_l, c_r = brass[3], brass[2]
        elif y in (15, 16):
            c_l, c_r = brass[2], brass[1]
        else:
            c_l, c_r = brass[1], brass[0]
        put_px(img, 8, y, c_l)
        put_px(img, 9, y, c_r)
        if 10 <= y <= 17:
            put_px(img, 10, y, brass[0] if y in (10, 17) else c_r)

    # Stout blunt cylindrical barrel & squared muzzle ring (x = 1..7, y = 10..17)
    nozzle_shades = {
        10: brass[0],
        11: brass[4],
        12: brass[5],
        13: brass[3],
        14: brass[2],
        15: brass[1],
        16: brass[1],
        17: brass[0],
    }
    for x in range(2, 8):
        for y in range(10, 18):
            if x in (4, 5, 6) and y == 10:
                # Slight barrel waist between muzzle ring (x=2..3) and collar (x=7..9)
                put_px(img, x, 10, (0, 0, 0, 0))
                continue
            if x in (4, 5, 6) and y == 11:
                put_px(img, x, y, brass[0])
            elif x in (4, 5, 6) and y == 12:
                put_px(img, x, y, brass[5] if x == 4 else brass[4])
            else:
                put_px(img, x, y, nozzle_shades[y])

    # Blunt left muzzle end-cap with dark bore hint (x = 1..2, y = 11..16)
    for y in range(11, 17):
        put_px(img, 1, y, brass[0])
    put_px(img, 2, 10, brass[0])
    put_px(img, 2, 11, brass[4])
    put_px(img, 2, 12, brass[3])
    put_px(img, 2, 13, brass[1])  # dark bore aperture
    put_px(img, 2, 14, brass[0])  # deep bore center
    put_px(img, 2, 15, brass[1])
    put_px(img, 2, 16, brass[2])
    put_px(img, 2, 17, brass[0])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-sandstone-crescent-lounger (48x32)
# Single crescent of red sandstone forming a low reclining couch,
# scooped ochre top, one raised headrest, dark undercut along the front.
# ---------------------------------------------------------------------------
def build_sandstone_crescent_lounger():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(107)

    ink = RAMP["ink"]
    sand = RAMP["brick"]
    ochre = RAMP["yellow"]

    # Precompute column bounds for the 3/4 crescent couch across x = 2..45
    col_bounds = {}
    for x in range(2, 46):
        u = (x - 24.0) / 22.0  # [-1.0, +1.0]
        if abs(u) >= 0.995:
            continue
        chord = math.sqrt(max(0.0, 1.0 - u * u))

        # Raised headrest swelling on the left horn (x = 3..14)
        headrest_lift = 5.6 * math.exp(-((u + 0.72) / 0.27) ** 2) + (1.4 if u < -0.78 else 0.0)
        foot_lift = 2.0 * max(0.0, u - 0.35) ** 1.4

        # Plan top-plane width (thick at left headrest & center scoop, tapering to crescent tip on right)
        top_depth = (8.8 * chord * (0.88 - 0.24 * u)) + 2.2 * math.exp(-((u + 0.70) / 0.24) ** 2)
        top_depth = max(2.0, top_depth)

        # Front lip of top plane curves forward in a sweeping crescent arc
        y_front_plan = 19.6 - 7.4 * (u * u)
        y_front = int(round(y_front_plan - 0.72 * headrest_lift - 0.65 * foot_lift))
        y_back = int(round(y_front - top_depth - 0.28 * headrest_lift))

        # Ground base of the curved sandstone front wall
        y_base = int(round(28.2 - 6.8 * (u * u) - 5.2 * max(0.0, u - 0.28) ** 1.6))
        y_base = max(y_front + 5, y_base)

        y_back = max(2, y_back)
        y_base = min(29, y_base)
        col_bounds[x] = (y_back, y_front, y_base, u)

    # 1. Opaque ground contact shadow beneath the dark undercut
    shadow_mask = set()
    for x, (_, _, y_base, u) in col_bounds.items():
        if 4 <= x <= 44:
            for y in range(y_base - 1, min(31, y_base + 2)):
                shadow_mask.add((x, y))
    for (x, y) in shadow_mask:
        if is_edge(shadow_mask, x, y, w, h):
            put_px(img, x, y, ink[1])
        else:
            put_px(img, x, y, ink[0])

    # 2. Full red sandstone body mask (top plane + front wall down to undercut overhang)
    body_mask = set()
    undercut_mask = set()
    top_plane_mask = set()

    for x, (y_back, y_front, y_base, u) in col_bounds.items():
        undercut_h = 3 if (6 <= x <= 41) else (2 if (4 <= x <= 43) else 1)
        y_overhang = y_base - undercut_h
        for y in range(y_back, y_overhang + 1):
            body_mask.add((x, y))
            if y <= y_front:
                top_plane_mask.add((x, y))
        # Recessed undercut plinth (tucked 1-2 px inward at left and right ends)
        if 5 <= x <= 43:
            for y in range(y_overhang + 1, y_base + 1):
                undercut_mask.add((x, y))

    # Draw dark undercut along the front
    for (x, y) in undercut_mask:
        _, _, y_base, u = col_bounds[x]
        if y == y_base:
            put_px(img, x, y, ink[0])
        elif y == y_base - 1:
            # Faint recessed sandstone plinth stone on sunlit left, deep undercut shadow across center/right
            if 7 <= x <= 17 and x % 3 != 0:
                put_px(img, x, y, sand[1])
            else:
                put_px(img, x, y, sand[0])
        else:
            # Deepest shadow directly beneath the sandstone front overhang
            put_px(img, x, y, ink[0] if x > 14 else sand[0])

    # Draw red sandstone couch body (front face + top rim + raised left headrest)
    for (x, y) in body_mask:
        y_back, y_front, y_base, u = col_bounds[x]
        undercut_h = 3 if (6 <= x <= 41) else (2 if (4 <= x <= 43) else 1)
        y_overhang = y_base - undercut_h

        if is_edge(body_mask, x, y, w, h):
            # Bottom overhanging edge above the dark undercut uses darkest sandstone shade
            put_px(img, x, y, sand[0])
            continue

        if y <= y_front:
            # Top plane sandstone (raised headrest bolster on left + crescent perimeter rim)
            if y == y_back + 1 or (x <= 9 and y <= y_back + 3):
                put_px(img, x, y, sand[6] if u < 0.25 else sand[5])
            elif x <= 9:
                # Sculpted raised red sandstone headrest scroll (x = 2..9)
                t_hr = (y - y_back) / max(1.0, float(y_front - y_back))
                if t_hr < 0.45:
                    put_px(img, x, y, sand[5])
                elif t_hr < 0.8:
                    put_px(img, x, y, sand[4])
                else:
                    put_px(img, x, y, sand[5])
            elif y == y_front:
                # Sunlit chiseled front lip of the crescent rim
                put_px(img, x, y, sand[6] if u < -0.05 else (sand[5] if u < 0.55 else sand[4]))
            else:
                put_px(img, x, y, sand[4] if u < 0.4 else sand[3])
        else:
            # Curved front vertical wall of red sandstone
            wall_h = max(1, y_overhang - y_front)
            vy = (y - y_front) / float(wall_h)

            # Horizontal lighting wraps smoothly from sunlit left bulge to shaded right crescent horn
            if u < -0.35:
                base_idx = 5
            elif u < 0.22:
                base_idx = 4
            elif u < 0.62:
                base_idx = 3
            else:
                base_idx = 2

            # Top bevel highlight & lower belly roll into the undercut
            if y == y_front + 1 and u < 0.55:
                idx = min(6, base_idx + 1)
            elif y >= y_overhang - 1:
                idx = max(1, base_idx - 2)
            elif vy > 0.68:
                idx = max(1, base_idx - 1)
            else:
                idx = base_idx

            # Subtle sedimentary sandstone strata & chiseled stone texture
            strata = int(round(y + 2.4 * (u * u)))
            if strata % 4 == 0 and 0.2 < vy < 0.82:
                idx = max(1, idx - 1)
            elif strata % 5 == 2 and u < 0.35 and rng.random() < 0.28:
                idx = min(6, idx + 1)

            put_px(img, x, y, sand[idx])

    # Headrest inner step ridge at x = 8..10 where raised sandstone bolster drops into the ochre scoop
    for x in (8, 9):
        if x in col_bounds:
            yb, yf, _, _ = col_bounds[x]
            for y in range(yb + 2, yf):
                if (x, y) in body_mask and not is_edge(body_mask, x, y, w, h):
                    put_px(img, x, y, sand[3] if x == 8 else sand[2])

    # 3. Scooped Ochre Top (x = 9..41), rising onto the headrest incline on the left
    scoop_mask = set()
    for x in range(9, 42):
        if x not in col_bounds:
            continue
        y_back, y_front, _, u = col_bounds[x]
        # Keep a 1-2 px carved red sandstone rim around the scooped ochre basin
        rim_back = 2 if x < 38 else 1
        rim_front = 1
        sy0 = y_back + rim_back
        sy1 = y_front - rim_front
        if x == 9:
            sy0 += 1
        if sy1 >= sy0:
            for y in range(sy0, sy1 + 1):
                if (x, y) in body_mask and not is_edge(body_mask, x, y, w, h):
                    scoop_mask.add((x, y))

    for (x, y) in scoop_mask:
        y_back, y_front, _, u = col_bounds[x]
        rim_back = 2 if x < 38 else 1
        sy0 = y_back + rim_back + (1 if x == 9 else 0)
        sy1 = y_front - 1
        span = max(1.0, float(sy1 - sy0))
        t_v = (y - sy0) / span  # 0.0 at back inner rim -> 1.0 at front inner rim

        # Outline / seam of the ochre scoop using darkest shades of ochre ramp
        if x == 9 or (x - 1, y) not in scoop_mask:
            # Shadow cast by the raised left headrest onto the neck of the scoop
            put_px(img, x, y, ochre[0] if t_v < 0.5 else ochre[1])
            continue
        if (x + 1, y) not in scoop_mask and x >= 39:
            put_px(img, x, y, ochre[1])
            continue

        if x <= 13:
            # Inclined ochre headrest pillow slope (tilted right, top-left crest catches highlight)
            if t_v < 0.22:
                idx = 1
            elif t_v < 0.5:
                idx = 3 if x >= 11 else 2
            else:
                idx = 4 if x >= 11 else 3
            if x in (11, 12) and t_v > 0.65:
                idx = 5
        else:
            # Concave scoop shading under top-left light:
            # Back-upper inner wall faces down-right (dark), lower-front & right upward curve face up-left (bright)
            right_tilt_bonus = 1 if (u > 0.28 and t_v > 0.30) else 0
            if y == sy0:
                idx = 1  # dark concave shadow right below the back sandstone rim
            elif t_v < 0.36:
                idx = 2 + right_tilt_bonus
            elif t_v < 0.72:
                idx = 3 + right_tilt_bonus
            else:
                idx = min(5, 4 + right_tilt_bonus)

            # Subtle specular ochre gleam along the sunlit lower-inner curve
            if t_v >= 0.80 and -0.15 < u < 0.58 and x % 4 != 0:
                idx = 5

        put_px(img, x, y, ochre[min(5, max(0, idx))])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-oasis-water-clock-bowls (32x48)
# Three turquoise bowls at staggered heights on a forked datewood stand,
# each with a broad pouring lip over the bowl below.
# ---------------------------------------------------------------------------
def build_oasis_water_clock_bowls():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = RAMP["ink"]
    wood = RAMP["wood"]
    teal = RAMP["teal"]
    glass = RAMP["glass"]

    # 1. Opaque ground contact shadow under forked datewood stand base
    shadow_mask = set()
    for y in range(42, 47):
        for x in range(5, 28):
            dx = (x - 16.0) / 11.2
            dy = (y - 44.2) / 2.3
            if dx * dx + dy * dy <= 1.0:
                shadow_mask.add((x, y))
    for (x, y) in shadow_mask:
        if is_edge(shadow_mask, x, y, w, h):
            put_px(img, x, y, ink[1])
        else:
            put_px(img, x, y, ink[0])

    # Helper to rasterize thick datewood branches with radius into a set of pixels
    def add_branch_segment(mask, x0, y0, x1, y1, r0, r1):
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
        for i in range(steps + 1):
            t = i / float(steps)
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            r = r0 + (r1 - r0) * t
            ir = int(math.ceil(r)) + 1
            for py in range(int(cy) - ir, int(cy) + ir + 1):
                for px in range(int(cx) - ir, int(cx) + ir + 1):
                    if 0 <= px < w and 0 <= py < h:
                        if math.hypot(px - cx, py - cy) <= r:
                            mask.add((px, py))

    # 2. Forked Datewood Stand (base roots, central trunk, and 3 staggered Y-fork cradles)
    stand_mask = set()
    # Splayed 3/4 root feet on ground
    add_branch_segment(stand_mask, 7.0, 43.0, 15.5, 40.5, 1.7, 2.3)
    add_branch_segment(stand_mask, 25.0, 43.0, 16.5, 40.5, 1.7, 2.3)
    add_branch_segment(stand_mask, 11.5, 44.0, 16.0, 41.0, 1.5, 2.1)
    add_branch_segment(stand_mask, 20.5, 44.0, 16.0, 41.0, 1.5, 2.1)

    # Central trunk rising from base
    add_branch_segment(stand_mask, 16.0, 41.5, 15.5, 31.0, 2.3, 2.0)
    add_branch_segment(stand_mask, 15.5, 31.0, 14.5, 25.5, 2.0, 1.8)

    # Lower-left fork cradling Bowl 3 (cx=11, cy=31, bottom ~39)
    add_branch_segment(stand_mask, 15.5, 39.5, 10.5, 38.5, 1.8, 1.6)
    add_branch_segment(stand_mask, 10.5, 38.5, 5.5, 36.0, 1.5, 1.2)   # left Y-prong
    add_branch_segment(stand_mask, 11.5, 38.5, 16.5, 36.5, 1.5, 1.2)  # right Y-prong

    # Mid-right fork cradling Bowl 2 (cx=22, cy=18, bottom ~26)
    add_branch_segment(stand_mask, 16.0, 33.0, 20.5, 28.5, 1.8, 1.6)
    add_branch_segment(stand_mask, 20.5, 28.5, 22.0, 25.0, 1.6, 1.5)
    add_branch_segment(stand_mask, 21.5, 25.5, 17.5, 23.5, 1.4, 1.1)  # inner Y-prong
    add_branch_segment(stand_mask, 22.5, 25.5, 27.5, 23.0, 1.4, 1.1)  # outer Y-prong

    # Upper-left fork curving cleanly to the left of Stream 2 up to Bowl 1 (cx=10, cy=5, bottom ~13)
    add_branch_segment(stand_mask, 14.5, 26.0, 9.2, 20.5, 1.7, 1.5)
    add_branch_segment(stand_mask, 9.2, 20.5, 9.8, 12.5, 1.5, 1.5)
    add_branch_segment(stand_mask, 9.5, 13.0, 5.2, 10.5, 1.4, 1.1)   # left Y-prong
    add_branch_segment(stand_mask, 10.2, 13.0, 14.8, 11.0, 1.4, 1.1)  # right Y-prong

    # Shade datewood stand with 3/4 cylindrical lighting + fibrous palm-bark rings
    for (x, y) in stand_mask:
        if is_edge(stand_mask, x, y, w, h):
            put_px(img, x, y, wood[0])
            continue
        left_open = (x - 1, y) not in stand_mask or (x - 2, y) not in stand_mask
        top_open = (x, y - 1) not in stand_mask or (x, y - 2) not in stand_mask
        right_near = (x + 1, y) not in stand_mask or (x + 2, y) not in stand_mask

        if top_open and left_open:
            idx = 6
        elif left_open or (top_open and not right_near):
            idx = 5
        elif right_near:
            idx = 2
        else:
            idx = 4

        # Datewood horizontal/chevron bark scale notches
        if (y + (x // 3)) % 3 == 0:
            idx = max(1, idx - 2)
        elif y >= 42 and not top_open:
            idx = max(1, idx - 1)

        put_px(img, x, y, wood[idx])

    # 3. Helper to draw a 3/4 top-down turquoise water-clock bowl with a broad pouring lip
    def draw_turquoise_bowl(cx, cy, rx, lip_side):
        # Top plane ellipse centered at (cx, cy) with radii (rx, 2.7)
        # Rounded ceramic belly extends down to cy + 8 (total height 11 px; top plane ~45%)
        ry_top = 2.7
        belly_h = 5.4
        bowl_mask = set()
        top_mask = set()

        for y in range(cy - 3, cy + 9):
            for x in range(cx - rx - 1, cx + rx + 2):
                dx = (x - cx) / float(rx)
                # Open top ellipse
                dy_top = (y - cy) / ry_top
                if dx * dx + dy_top * dy_top <= 1.04:
                    bowl_mask.add((x, y))
                    top_mask.add((x, y))
                # Lower curved 3/4 ceramic belly
                if y >= cy:
                    t_b = (y - cy) / (ry_top + belly_h)
                    if t_b <= 1.0:
                        half_w = rx * math.sqrt(max(0.0, 1.0 - (t_b ** 1.75)))
                        if abs(x - cx) <= half_w + 0.15:
                            bowl_mask.add((x, y))

        # Broad pouring lip mask (5 px projection, 5-6 px tall open U-channel spout)
        lip_mask = set()
        lip_channel = set()
        lip_near_wall = set()
        lip_far_wall = set()

        if lip_side == "right":
            x_start, x_end = cx + rx - 2, cx + rx + 4
            for lx in range(x_start, x_end + 1):
                prog = (lx - x_start) / float(max(1, x_end - x_start))
                drop = 1 if prog > 0.55 else 0
                for ly in range(cy - 1 + drop, cy + 5 + drop):
                    if lx == x_end and ly in (cy - 1 + drop, cy + 4 + drop):
                        continue
                    lip_mask.add((lx, ly))
                    if ly == cy + drop:
                        lip_far_wall.add((lx, ly))
                    elif ly in (cy + 1 + drop, cy + 2 + drop):
                        lip_channel.add((lx, ly))
                    elif ly == cy + 3 + drop:
                        lip_near_wall.add((lx, ly))
        else:
            x_start, x_end = cx - rx - 4, cx - rx + 2
            for lx in range(x_start, x_end + 1):
                prog = (x_end - lx) / float(max(1, x_end - x_start))
                drop = 1 if prog > 0.55 else 0
                for ly in range(cy - 1 + drop, cy + 5 + drop):
                    if lx == x_start and ly in (cy - 1 + drop, cy + 4 + drop):
                        continue
                    lip_mask.add((lx, ly))
                    if ly == cy + drop:
                        lip_far_wall.add((lx, ly))
                    elif ly in (cy + 1 + drop, cy + 2 + drop):
                        lip_channel.add((lx, ly))
                    elif ly == cy + 3 + drop:
                        lip_near_wall.add((lx, ly))

        full_ceramic = bowl_mask | lip_mask

        # Render ceramic exterior & rim
        for (x, y) in full_ceramic:
            if is_edge(full_ceramic, x, y, w, h):
                put_px(img, x, y, teal[0])
                continue

            if (x, y) in lip_mask and (x, y) not in bowl_mask:
                if (x, y) in lip_far_wall:
                    put_px(img, x, y, teal[4])
                elif (x, y) in lip_channel:
                    put_px(img, x, y, glass[5] if (x + y) % 2 == 0 else glass[4])
                elif (x, y) in lip_near_wall:
                    put_px(img, x, y, teal[5] if lip_side == "left" else teal[4])
                else:
                    put_px(img, x, y, teal[1])
                continue

            dx_norm = (x - cx) / float(rx)
            if (x, y) in top_mask:
                # Ceramic rim vs open interior
                dx_in = (x - cx) / float(rx - 1.25)
                dy_in = (y - (cy + 0.15)) / (ry_top - 0.85)
                if dx_in * dx_in + dy_in * dy_in > 1.0:
                    # Top ceramic rim
                    if dx_norm < -0.25 or y < cy:
                        put_px(img, x, y, teal[5] if dx_norm < -0.15 else teal[4])
                    elif dx_norm < 0.45:
                        put_px(img, x, y, teal[4])
                    else:
                        put_px(img, x, y, teal[3])
                else:
                    # Inside bowl: upper row shows shaded turquoise inner wall + hour ticks; below is water
                    if y <= cy - 1:
                        if x % 3 == 0 and abs(x - cx) <= rx - 3:
                            put_px(img, x, y, teal[4])  # water-clock graduation tick
                        else:
                            put_px(img, x, y, teal[1] if dx_norm < 0.0 else teal[2])
                    else:
                        # Luminous oasis water pool inside bowl
                        if y == cy and dx_norm < 0.2:
                            put_px(img, x, y, glass[3])
                        elif (x + y) % 4 == 0:
                            put_px(img, x, y, glass[5])
                        else:
                            put_px(img, x, y, glass[4])
            else:
                # Curved turquoise ceramic front belly
                vy = (y - (cy + 2)) / max(1.0, float(cy + 8 - (cy + 2)))
                if dx_norm < -0.45:
                    idx = 4
                elif dx_norm < 0.10:
                    idx = 4 if vy < 0.38 else 3
                elif dx_norm < 0.52:
                    idx = 3 if vy < 0.45 else 2
                else:
                    idx = 1

                # Wet ceramic specular highlight on upper-left belly
                if -0.58 <= dx_norm <= -0.25 and y in (cy + 3, cy + 4):
                    idx = 5
                # Decorative horizontal carved water-clock groove around mid-belly
                elif y == cy + 5 and -0.55 < dx_norm < 0.65:
                    idx = max(1, idx - 1)
                elif y >= cy + 7:
                    idx = max(1, idx - 1)

                put_px(img, x, y, teal[idx])

        # Blend spout water channel smoothly out from the bowl water pool
        if lip_side == "right":
            for lx in range(cx + rx - 3, cx + rx + 4):
                drop = 1 if lx >= cx + rx + 1 else 0
                put_px(img, lx, cy + 1 + drop, glass[6] if lx % 2 == 0 else glass[5])
                put_px(img, lx, cy + 2 + drop, glass[4] if lx < cx + rx + 2 else glass[5])
        else:
            for lx in range(cx - rx - 3, cx - rx + 4):
                drop = 1 if lx <= cx - rx - 1 else 0
                put_px(img, lx, cy + 1 + drop, glass[6] if lx % 2 == 0 else glass[5])
                put_px(img, lx, cy + 2 + drop, glass[5] if lx > cx - rx - 2 else glass[4])

    # Draw the 3 staggered bowls + overlapping front fork tips gripping each bowl underside
    # Bowl 3 (bottom-left, broad pouring lip right)
    draw_turquoise_bowl(cx=11, cy=31, rx=7, lip_side="right")
    for fx, fy, fc in [(6, 37, wood[5]), (6, 38, wood[0]), (15, 38, wood[4]), (15, 39, wood[0])]:
        put_px(img, fx, fy, fc)

    # Bowl 2 (middle-right, broad pouring lip left over Bowl 3)
    draw_turquoise_bowl(cx=22, cy=18, rx=7, lip_side="left")
    for fx, fy, fc in [(18, 24, wood[5]), (18, 25, wood[0]), (26, 24, wood[3]), (26, 25, wood[0])]:
        put_px(img, fx, fy, fc)

    # Bowl 1 (top-left, broad pouring lip right over Bowl 2)
    draw_turquoise_bowl(cx=10, cy=5, rx=7, lip_side="right")
    for fx, fy, fc in [(6, 11, wood[5]), (6, 12, wood[0]), (14, 12, wood[4]), (14, 13, wood[0])]:
        put_px(img, fx, fy, fc)

    # 4. Cascading water streams from each upper pouring lip into the bowl below
    # Stream 1: from Bowl 1 right lip (x=20..21, y=8..18) into Bowl 2 water
    for sy in range(8, 19):
        put_px(img, 19, sy, glass[0] if sy < 15 else glass[2])
        put_px(img, 20, sy, glass[6] if sy % 3 != 1 else glass[5])
        put_px(img, 21, sy, glass[4] if sy % 2 == 0 else glass[5])
        if sy < 15:
            put_px(img, 22, sy, glass[0])
    # Splash ripple inside Bowl 2
    put_px(img, 20, 18, glass[6])
    put_px(img, 21, 18, glass[6])
    put_px(img, 19, 19, glass[5])
    put_px(img, 22, 19, glass[5])

    # Stream 2: from Bowl 2 left lip (x=11..12, y=21..31) into Bowl 3 water
    for sy in range(21, 32):
        if sy < 28:
            put_px(img, 10, sy, glass[0])
        put_px(img, 11, sy, glass[6] if sy % 3 != 2 else glass[5])
        put_px(img, 12, sy, glass[4] if sy % 2 == 0 else glass[5])
        put_px(img, 13, sy, glass[0] if sy < 28 else glass[2])
    # Splash ripple inside Bowl 3
    put_px(img, 11, 31, glass[6])
    put_px(img, 12, 31, glass[6])
    put_px(img, 10, 32, glass[5])
    put_px(img, 13, 32, glass[5])

    # Measured water-clock droplet poised at Bowl 3's broad pouring lip (x=22..23, y=35..38)
    for dx, dy, dc in [
        (22, 35, glass[5]),
        (23, 35, glass[0]),
        (21, 36, glass[0]),
        (22, 36, glass[6]),
        (23, 36, glass[4]),
        (24, 36, glass[0]),
        (22, 37, glass[0]),
        (23, 37, glass[0]),
    ]:
        put_px(img, dx, dy, dc)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-caravan-fan-bellows", 32, 32, build_caravan_fan_bellows),
        ("fa-sandstone-crescent-lounger", 48, 32, build_sandstone_crescent_lounger),
        ("fa-oasis-water-clock-bowls", 32, 48, build_oasis_water_clock_bowls),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, exp_w, exp_h, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()