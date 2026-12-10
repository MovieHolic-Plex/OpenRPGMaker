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
VALID_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def get_px(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def fill_ellipse_mask(w, h, cx, cy, rx, ry):
    mask = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask.add((x, y))
    return mask


def is_border_4(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def ang_diff(a, b):
    d = (a - b + math.pi) % (2.0 * math.pi) - math.pi
    return d


def draw_contact_shadow(img, cx, cy, rx, ry):
    outer = fill_ellipse_mask(img.width, img.height, cx, cy, rx, ry)
    inner = fill_ellipse_mask(img.width, img.height, cx - 0.3, cy - 0.2, rx * 0.78, ry * 0.74)
    for x, y in outer:
        put_px(img, x, y, PAL["pavement"][0])
    for x, y in inner:
        put_px(img, x, y, PAL["ink"][0])


# ---------------------------------------------------------------------------
# Sprite 1: fa-garden-braided-garlic-basket (32x32)
# ---------------------------------------------------------------------------
def draw_garlic_bulb(img, cx, cy, rx, ry, root_dir=None, seam_tilt=0.0):
    straw = PAL["straw"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    white = PAL["white"]

    mask = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if 0 <= x < img.width and 0 <= y < img.height:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                # Slight 3-clove plumpness modulation
                lobe = 0.06 * math.cos(3.0 * math.atan2(dy, dx + 0.01) + seam_tilt)
                if dx * dx + dy * dy <= 1.0 + lobe:
                    mask.add((x, y))

    for x, y in mask:
        nx = (x - cx) / max(1.0, rx)
        ny = (y - cy) / max(1.0, ry)
        if is_border_4(mask, x, y):
            if nx + ny < -0.25:
                put_px(img, x, y, kinari[0])
            else:
                put_px(img, x, y, cream[0])
        else:
            # Top-left lighting across ivory garlic skin
            light = -0.65 * nx - 0.75 * ny
            # Subtle vertical clove seam
            seam_x = (x - cx) + (y - cy) * 0.25 * seam_tilt
            is_seam = abs(seam_x) < 0.48 and ny > -0.35
            if is_seam:
                col = kinari[2] if light < 0.2 else cream[3]
            elif light > 0.55:
                col = white[6]
            elif light > 0.25:
                col = cream[6]
            elif light > -0.08:
                col = cream[5]
            elif light > -0.40:
                col = cream[4]
            else:
                col = kinari[2] if nx > 0.2 else cream[2]
            put_px(img, x, y, col)

    if root_dir is not None:
        rx_off = int(round(cx + math.cos(root_dir) * (rx + 0.4)))
        ry_off = int(round(cy + math.sin(root_dir) * (ry + 0.4)))
        put_px(img, rx_off, ry_off, straw[1])


def make_garlic_basket():
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    straw = PAL["straw"]
    wood = PAL["wood"]
    soil = PAL["soil"]

    # 1. Contact shadows (under shallow basket & overhanging braid tip)
    draw_contact_shadow(img, 15.0, 25.5, 10.8, 3.6)
    draw_contact_shadow(img, 23.0, 28.5, 4.8, 1.9)

    # 2. Shallow rush basket volume (3/4 view: wide top rim + woven front bowl)
    basket_mask = set()
    steps = 24
    for i in range(steps + 1):
        t = i / steps
        cy = 11.8 + 8.8 * t
        rx = 12.6 - 3.3 * (t ** 1.35)
        ry = 6.0 - 1.7 * t
        basket_mask |= fill_ellipse_mask(32, 32, 14.5, cy, rx, ry)

    rim_outer = fill_ellipse_mask(32, 32, 14.5, 11.8, 12.6, 6.0)
    rim_inner = fill_ellipse_mask(32, 32, 14.5, 12.0, 10.4, 4.4)

    # Woven rush side ear-handles
    left_handle = {(1, 10), (1, 11), (1, 12), (1, 13), (2, 9), (2, 10), (2, 13), (2, 14)}
    right_handle = {(27, 9), (27, 10), (27, 13), (27, 14), (28, 10), (28, 11), (28, 12), (28, 13)}
    full_basket = basket_mask | left_handle | right_handle

    # Front wall woven rush coils (below top rim plane)
    for x, y in basket_mask:
        if (x, y) in rim_outer:
            continue
        nx = (x - 14.5) / 12.0
        # Front rim reference curve for coiled rush rows
        clamped = max(-0.98, min(0.98, (x - 14.5) / 12.6))
        y_rim_front = 11.8 + 6.0 * math.sqrt(1.0 - clamped * clamped)
        dy = max(0.0, y - y_rim_front)
        coil_row = int(dy) // 2
        is_groove = (int(dy) % 2 == 1)
        stitch = (x + coil_row * 2) % 4

        if nx < -0.25:
            base = straw[2] if is_groove else (straw[4] if stitch < 2 else straw[3])
        elif nx < 0.28:
            base = straw[1] if is_groove else (straw[3] if stitch < 2 else straw[2])
        else:
            base = straw[0] if is_groove else (straw[2] if stitch == 0 else straw[1])
        put_px(img, x, y, base)

    # Basket interior hollow (rush bed)
    for x, y in rim_inner:
        nx = (x - 14.5) / 10.4
        ny = (y - 12.0) / 4.4
        if ny < -0.25 or nx < -0.45:
            # Inner rim shadow from top-left light
            col = soil[0] if (x + y) % 3 == 0 else straw[0]
        else:
            col = straw[2] if (x * 3 + y) % 5 == 0 else straw[1]
        put_px(img, x, y, col)

    # Braided rush rim ring
    rim_ring = rim_outer - rim_inner
    for x, y in rim_ring:
        nx = (x - 14.5) / 12.6
        ny = (y - 11.8) / 6.0
        twist = (x + y) % 3
        if is_border_4(rim_outer, x, y):
            col = straw[0]
        elif is_border_4(rim_ring, x, y) and ny < 0.2:
            col = straw[0]
        else:
            light = -0.6 * nx - 0.5 * ny
            if light > 0.25:
                col = straw[5] if twist == 0 else (straw[4] if twist == 1 else straw[3])
            elif light > -0.2:
                col = straw[4] if twist == 0 else (straw[3] if twist == 1 else straw[2])
            else:
                col = straw[3] if twist == 0 else (straw[2] if twist == 1 else straw[1])
        put_px(img, x, y, col)

    # Side handles detail & full basket outer outline
    for x, y in left_handle:
        put_px(img, x, y, straw[0] if x == 1 or y in (9, 14) else straw[4])
    for x, y in right_handle:
        put_px(img, x, y, straw[0] if x == 28 or y in (9, 14) else straw[2])

    for x, y in basket_mask:
        if is_border_4(full_basket, x, y):
            put_px(img, x, y, straw[0])

    # Loose rush wisps inside basket
    for wx, wy in ((6, 13), (7, 14), (21, 11), (22, 13), (12, 15)):
        put_px(img, wx, wy, straw[3])

    # 3. Background garlic bulbs nestled inside the shallow basket
    bg_bulbs = [
        (12.5, 7.5, 3.1, 2.5, -1.5, -0.5),
        (7.8, 9.2, 3.2, 2.6, -2.5, 0.6),
        (18.2, 8.6, 3.0, 2.5, -0.7, -0.4),
        (6.5, 12.6, 3.0, 2.5, 2.8, 0.8),
        (21.5, 11.6, 2.9, 2.4, 0.2, -0.7),
    ]
    for cx, cy, rx, ry, rdir, stilt in bg_bulbs:
        draw_garlic_bulb(img, cx, cy, rx, ry, rdir, stilt)

    # Cast shadow on the front lip and basket wall under the curling foreground braid
    for sy in range(16, 26):
        for sx in range(13, 23):
            if (sx, sy) in basket_mask and abs(sx - (15.5 + (sy - 16) * 0.45)) <= 3.2:
                cur = get_px(img, sx, sy)
                if cur in (straw[4], straw[3], straw[2]):
                    put_px(img, sx, sy, straw[1])
                elif cur == straw[1]:
                    put_px(img, sx, sy, straw[0])

    # 4. Thick foreground garlic braid curling across basket & over the front lip
    braid_pairs = [
        # (left/lower bulb, right/upper bulb, central plait knot)
        ((9.5, 11.5, 3.1, 2.6, 2.5, 0.5), (12.8, 9.6, 3.1, 2.6, -1.1, -0.5), (11, 11)),
        ((12.5, 13.8, 3.2, 2.7, 2.2, 0.7), (16.0, 11.4, 3.2, 2.6, -0.6, -0.6), (14, 13)),
        ((15.2, 16.2, 3.3, 2.7, 2.4, 0.6), (18.8, 14.0, 3.2, 2.7, -0.2, -0.7), (17, 15)),
        ((16.8, 19.2, 3.3, 2.8, 2.6, 0.8), (20.8, 17.2, 3.2, 2.7, 0.1, -0.6), (19, 18)),
        ((18.5, 22.2, 3.1, 2.6, 2.5, 0.7), (22.0, 20.5, 3.0, 2.6, 0.2, -0.5), (20, 21)),
        ((20.8, 24.0, 2.7, 2.3, 2.3, 0.4), None, (21, 23)),
    ]

    for b_left, b_right, knot in braid_pairs:
        if b_right is not None:
            draw_garlic_bulb(img, *b_right)
        draw_garlic_bulb(img, *b_left)
        kx, ky = knot
        # Central braided dry straw stem weaving between the bulbs
        put_px(img, kx, ky, straw[4])
        put_px(img, kx + 1, ky, straw[3])
        put_px(img, kx, ky + 1, straw[2])
        put_px(img, kx + 1, ky + 1, straw[5] if (kx + ky) % 2 == 0 else straw[3])

    # Re-tuck front-left basket lip pixel so braid clearly curls OVER the lip at x=14..22
    for lx in range(6, 13):
        clamped = (lx - 14.5) / 12.6
        ly = int(round(11.8 + 5.2 * math.sqrt(max(0.0, 1.0 - clamped * clamped))))
        put_px(img, lx, ly - 1, straw[0])
        put_px(img, lx, ly, straw[4] if lx % 2 == 0 else straw[3])

    # 5. Bound twine wrap & splayed golden straw tuft at bottom-right tip of braid
    # Twine tie around (21..24, 24..25)
    twine_pts = [
        (21, 25, wood[0]), (22, 24, wood[3]), (23, 24, wood[5]), (24, 24, wood[0]),
        (22, 25, wood[2]), (23, 25, wood[4]), (24, 25, wood[1]),
    ]
    for tx, ty, tc in twine_pts:
        put_px(img, tx, ty, tc)

    # Tuft of straw fanning out (x=20..29, y=25..30)
    tuft_fill = [
        (22, 26, straw[3]), (23, 26, straw[5]), (24, 26, straw[4]), (25, 26, straw[3]),
        (21, 27, straw[4]), (22, 27, straw[2]), (23, 27, straw[5]), (24, 27, straw[3]),
        (25, 27, straw[5]), (26, 27, straw[4]), (27, 27, straw[3]),
        (21, 28, straw[3]), (23, 28, straw[4]), (24, 28, straw[5]), (26, 28, straw[4]), (28, 28, straw[2]),
        (21, 29, straw[2]), (23, 29, straw[3]), (25, 29, straw[4]), (27, 29, straw[3]),
    ]
    tuft_coords = {(tx, ty) for tx, ty, _ in tuft_fill}
    # Outline tuft in straw[0] where adjacent to background/shadow
    for tx, ty in list(tuft_coords):
        for nx, ny in ((tx - 1, ty), (tx + 1, ty), (tx, ty - 1), (tx, ty + 1)):
            if (nx, ny) not in tuft_coords and ny >= 25:
                cur = get_px(img, nx, ny)
                if cur[3] == 0 or cur in (PAL["ink"][0], PAL["pavement"][0]):
                    put_px(img, nx, ny, straw[0])
    for tx, ty, tc in tuft_fill:
        put_px(img, tx, ty, tc)

    # Use rng slightly for 3 subtle dry peppered husk flecks on bulbs
    for _ in range(3):
        fx = rng.choice([10, 15, 19])
        fy = rng.choice([12, 16, 20])
        if get_px(img, fx, fy) == PAL["cream"][4]:
            put_px(img, fx, fy, PAL["cream"][3])

    draw.point((15, 11), fill=PAL["white"][6])
    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-garden-rhubarb-leaf-birdbath (32x32)
# ---------------------------------------------------------------------------
def rhubarb_radius(theta):
    # Broad cordate rhubarb leaf pointing left (pi) with deep lobes and right stem notch (0)
    r = 7.5
    # Deep cordate stem notch on right (theta = 0)
    d0 = ang_diff(theta, 0.0)
    r -= 3.6 * math.exp(-((d0 / 0.34) ** 2))
    # 5 pronounced rounded rhubarb lobes around perimeter
    lobes = [
        (-0.68, 4.1, 0.36),  # top-right basal lobe
        (-1.62, 4.3, 0.38),  # top-center lobe
        (math.pi, 4.5, 0.45),  # far-left apical lobe
        (1.70, 4.3, 0.38),   # front-left drooping lobe
        (0.68, 4.1, 0.36),   # front-right basal lobe
    ]
    for ang, amp, width in lobes:
        da = ang_diff(theta, ang)
        r += amp * math.exp(-((da / width) ** 2))
    return r


def make_rhubarb_birdbath():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    stone = PAL["stone"]
    cha = PAL["cha"]
    blue = PAL["blue"]
    coolwhite = PAL["coolwhite"]

    # 1. Contact shadow under stone foot
    draw_contact_shadow(img, 14.2, 28.2, 7.6, 2.3)

    # 2. Short stone foot (3/4 cylindrical pedestal + wider carved base plinth)
    foot_mask = set()
    # Plinth base (y=25..29)
    foot_mask |= fill_ellipse_mask(32, 32, 13.8, 27.2, 6.2, 2.2)
    foot_mask |= fill_ellipse_mask(32, 32, 13.8, 25.8, 6.0, 2.0)
    for y in range(25, 28):
        for x in range(8, 20):
            if abs(x - 13.8) <= 5.9:
                foot_mask.add((x, y))
    # Stout stone neck (y=21..25)
    for y in range(21, 26):
        for x in range(10, 18):
            if abs(x - 13.8) <= 4.0:
                foot_mask.add((x, y))

    for x, y in foot_mask:
        nx = (x - 13.8) / 6.0
        if is_border_4(foot_mask, x, y):
            put_px(img, x, y, stone[0])
        elif y <= 22:
            # Cast shadow directly under overhanging bronze leaf bowl
            put_px(img, x, y, stone[0] if nx > 0.1 else stone[1])
        elif y <= 24:
            # Stone neck
            col = stone[4] if nx < -0.3 else (stone[3] if nx < 0.15 else stone[1])
            put_px(img, x, y, col)
        elif y == 25:
            # Upper bevel of flared stone plinth
            col = stone[6] if nx < -0.35 else (stone[5] if nx < 0.1 else (stone[3] if nx < 0.5 else stone[2]))
            put_px(img, x, y, col)
        else:
            # Carved front face of stone plinth with masonry flutes
            if x in (11, 16) and y in (26, 27):
                col = stone[1]
            elif nx < -0.35:
                col = stone[5]
            elif nx < 0.10:
                col = stone[4]
            elif nx < 0.48:
                col = stone[2]
            else:
                col = stone[1]
            put_px(img, x, y, col)

    # 3. Cupped bronze outer underside belly (front face depth visible below front sinuses)
    cx, cy = 13.0, 12.2
    belly_mask = set()
    for y in range(13, 23):
        for x in range(4, 23):
            dx = (x - 13.2) / 9.2
            dy = (y - 14.6) / 7.3
            if dx * dx + dy * dy <= 1.0:
                belly_mask.add((x, y))

    for x, y in belly_mask:
        nx = (x - 13.2) / 9.2
        ny = (y - 14.6) / 7.3
        if is_border_4(belly_mask, x, y):
            put_px(img, x, y, cha[0])
        else:
            light = -0.65 * nx - 0.35 * ny
            if light > 0.25:
                col = cha[5]
            elif light > -0.05:
                col = cha[4]
            elif light > -0.32:
                col = cha[3]
            else:
                col = cha[1] if nx > 0.4 else cha[2]
            put_px(img, x, y, col)

    # 4. Broad bronze rhubarb leaf top basin & deep lobes (3/4 perspective)
    leaf_mask = set()
    for y in range(1, 24):
        for x in range(1, 26):
            dx = x - cx
            dy = (y - cy) / 0.72
            dist = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            if dist <= rhubarb_radius(theta):
                leaf_mask.add((x, y))

    for x, y in leaf_mask:
        dx = x - cx
        dy = (y - cy) / 0.72
        dist = math.hypot(dx, dy)
        theta = math.atan2(dy, dx)
        rmax = rhubarb_radius(theta)
        rnorm = dist / max(0.01, rmax)

        if is_border_4(leaf_mask, x, y):
            put_px(img, x, y, cha[0])
            continue

        # Concave basin shading: outer rim & top-left lobes catch bright metallic light;
        # inner upper-left slope dips into basin shadow while lower-right inner slope catches sun.
        nx = dx / 12.0
        ny = (y - cy) / 9.0
        if rnorm > 0.74:
            # Outer raised lobes & curled bronze margin
            rim_light = -0.65 * nx - 0.65 * ny
            if rim_light > 0.45:
                col = cha[7]
            elif rim_light > 0.15:
                col = cha[6]
            elif rim_light > -0.18:
                col = cha[5]
            elif rim_light > -0.48:
                col = cha[4]
            else:
                col = cha[3]
        else:
            # Concave inner bronze slope leading into water
            bowl_light = 0.45 * nx + 0.55 * ny
            if bowl_light < -0.22:
                col = cha[2]
            elif bowl_light < 0.05:
                col = cha[3]
            elif bowl_light < 0.30:
                col = cha[4]
            else:
                col = cha[5]
        put_px(img, x, y, col)

    # Radiating raised bronze veins from stem hub (17, 12) out into the 5 lobes
    vein_targets = [
        (2, 12),   # apical left vein
        (12, 4),   # top-center vein
        (20, 6),   # top-right vein
        (11, 19),  # front-left vein
        (20, 17),  # front-right vein
    ]
    for tx, ty in vein_targets:
        steps_v = max(abs(tx - 17), abs(ty - 12))
        for s in range(1, steps_v):
            vx = int(round(17 + (tx - 17) * (s / steps_v)))
            vy = int(round(12 + (ty - 12) * (s / steps_v)))
            if (vx, vy) in leaf_mask and not is_border_4(leaf_mask, vx, vy):
                put_px(img, vx, vy, cha[6] if vx < 14 else cha[5])
                if (vx, vy + 1) in leaf_mask and not is_border_4(leaf_mask, vx, vy + 1):
                    put_px(img, vx, vy + 1, cha[2])

    # 5. Cupped blue water pool inside the hollow of the bronze leaf
    water_mask = set()
    w_cx, w_cy = 12.5, 12.3
    for y in range(7, 18):
        for x in range(5, 20):
            dx = x - w_cx
            dy = (y - w_cy) / 0.72
            dist = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            # Smoothly scalloped water line matching the leaf's hollow
            w_rad = 0.50 * rhubarb_radius(theta) + 1.15
            if dist <= w_rad and x <= 17:
                water_mask.add((x, y))

    for x, y in water_mask:
        nx = (x - w_cx) / 6.5
        ny = (y - w_cy) / 4.2
        if is_border_4(water_mask, x, y):
            # Wet dark meniscus edge, deeper on shaded top-left bank
            if nx + ny < -0.1:
                put_px(img, x, y, blue[0])
            else:
                put_px(img, x, y, blue[2])
        else:
            depth_shade = 0.45 * nx + 0.65 * ny
            if depth_shade < -0.30:
                col = blue[1]
            elif depth_shade < 0.05:
                col = blue[2]
            elif depth_shade < 0.38:
                col = blue[3]
            else:
                col = blue[4]
            put_px(img, x, y, col)

    # Water ripples & bright surface sparkle
    ripple_pts = [
        (10, 11, blue[4]), (11, 10, blue[4]), (12, 10, blue[5]), (13, 10, blue[4]),
        (14, 11, blue[5]), (14, 13, blue[5]), (13, 14, blue[5]), (11, 14, blue[4]),
        (9, 13, blue[4]), (10, 11, coolwhite[5]), (11, 11, coolwhite[5]), (15, 13, blue[5]),
    ]
    for rx_p, ry_p, rcol in ripple_pts:
        if (rx_p, ry_p) in water_mask:
            put_px(img, rx_p, ry_p, rcol)

    # 6. Projecting curled bronze stem on the right side (x=17..30, y=8..17)
    stem_waypoints = [
        (16.8, 12.2, 1.65),
        (18.5, 12.6, 1.60),
        (20.5, 13.5, 1.55),
        (22.8, 14.5, 1.50),
        (25.2, 15.0, 1.45),
        (27.5, 14.6, 1.40),
        (29.2, 13.2, 1.35),
        (29.5, 11.2, 1.30),
        (28.3, 9.5, 1.25),
        (26.3, 9.2, 1.15),
        (24.9, 10.5, 1.08),
        (25.4, 12.0, 0.95),
    ]
    stem_mask = set()
    # Dense interpolation along smooth polyline
    samples = []
    for i in range(len(stem_waypoints) - 1):
        x0, y0, r0 = stem_waypoints[i]
        x1, y1, r1 = stem_waypoints[i + 1]
        for k in range(10):
            t = k / 10.0
            samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))
    samples.append(stem_waypoints[-1])

    for y in range(7, 19):
        for x in range(16, 32):
            for sx, sy, sr in samples:
                if (x - sx) ** 2 + (y - sy) ** 2 <= sr * sr:
                    stem_mask.add((x, y))
                    break

    # Keep central spiral eye open so curl reads clearly at 1x
    for hole_pt in ((27, 11), (27, 12), (28, 12)):
        stem_mask.discard(hole_pt)

    for x, y in stem_mask:
        if is_border_4(stem_mask, x, y):
            # Blend smoothly into leaf hub on left end
            if x <= 17 and (x, y) in leaf_mask:
                put_px(img, x, y, cha[5] if y <= 12 else cha[3])
            else:
                put_px(img, x, y, cha[0])
        else:
            # Cylindrical top-left highlight along stem tube
            has_top_border = (x, y - 1) not in stem_mask or is_border_4(stem_mask, x, y - 1)
            has_bot_border = (x, y + 1) not in stem_mask or is_border_4(stem_mask, x, y + 1)
            if has_top_border:
                col = cha[7] if x < 27 else cha[6]
            elif has_bot_border:
                col = cha[2]
            else:
                col = cha[5]
            put_px(img, x, y, col)

    draw.point((4, 11), fill=cha[7])
    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-garden-viola-boot-pair (32x16)
# ---------------------------------------------------------------------------
def draw_pansy(img, cx, cy, flip=False):
    ink = PAL["ink"]
    plum = PAL["rooftile"][1]   # #562945 rich royal plum
    p1 = PAL["pink"][1]         # #6a3050 deep magenta-purple
    p2 = PAL["pink"][2]         # #984c6a bright mauve-orchid
    lav = PAL["white"][1]       # #9490a4 pale lavender rim highlight
    yel = PAL["yellow"]

    # 5x5 pansy blossom template relative to center (0, 0)
    # Two upper overlapping velvet petals, two side wing petals, broad lower lip, yellow eye
    rel_pixels = [
        # Upper two velvet petals (y = -2, -1)
        (-1, -2, ink[0]), (0, -2, ink[2]), (1, -2, ink[0]),
        (-2, -1, ink[0]), (-1, -1, lav), (0, -1, plum), (1, -1, p2), (2, -1, ink[0]),
        # Side wing petals & bright yellow eye (y = 0)
        (-2, 0, p2), (-1, 0, p1), (0, 0, yel[5]), (1, 0, p2), (2, 0, ink[0]),
        # Lower broad pansy petal & dark velvet whisker blotch (y = +1, +2)
        (-2, 1, ink[0]), (-1, 1, p2), (0, 1, ink[1]), (1, 1, p1), (2, 1, ink[0]),
        (-1, 2, ink[0]), (0, 2, p2), (1, 2, ink[0]),
    ]
    for dx, dy, col in rel_pixels:
        px_x = cx - dx if flip else cx + dx
        put_px(img, px_x, cy + dy, col)


def make_viola_boots():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    yel = PAL["yellow"]
    soil = PAL["soil"]
    fol = PAL["foliage"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Contact shadows along ground (y=14..15) under both clogs
    draw.rectangle([2, 14, 14, 15], fill=pav[0])
    draw.rectangle([3, 14, 13, 15], fill=ink[0])
    draw.rectangle([17, 14, 30, 15], fill=pav[0])
    draw.rectangle([18, 14, 29, 15], fill=ink[0])
    put_px(img, 15, 14, pav[0])
    put_px(img, 16, 14, pav[0])

    # 2. Left Broad Yellow Wooden Clog (x=1..15, y=6..14), pointing RIGHT (toe at x=15)
    # 3/4 view: wide open heel mouth at x=2..8, y=6..9; broad domed vamp deck at x=9..15, y=6..9;
    # curved wooden front face at y=10..12; carved wooden heel/sole block at y=13..14.
    left_clog = {}
    # Top outline & upturned Dutch-clog toe nose
    for x in range(3, 9):
        left_clog[(x, 6)] = yel[0]
    for x in range(9, 13):
        left_clog[(x, 6)] = yel[0]
    left_clog[(13, 6)] = yel[0]
    left_clog[(14, 6)] = yel[0]

    # Row y=7: open heel interior + lit broad wooden vamp deck + upturned toe peak
    left_clog[(2, 7)] = yel[0]
    for x in range(3, 8):
        left_clog[(x, 7)] = soil[0] if x < 5 else soil[1]
    left_clog[(8, 7)] = yel[2]
    for x in range(9, 14):
        left_clog[(x, 7)] = yel[5]
    left_clog[(14, 7)] = yel[4]
    left_clog[(15, 7)] = yel[0]

    # Row y=8: open heel soil bed + broad 3/4 vamp top plane
    left_clog[(1, 8)] = yel[0]
    left_clog[(2, 8)] = yel[4]
    for x in range(3, 8):
        left_clog[(x, 8)] = soil[1] if x % 2 == 0 else soil[2]
    left_clog[(8, 8)] = yel[1]
    for x in range(9, 13):
        left_clog[(x, 8)] = yel[5]
    left_clog[(13, 8)] = yel[4]
    left_clog[(14, 8)] = yel[5]
    left_clog[(15, 8)] = yel[0]

    # Row y=9: front rim of open heel collar + front bevel of vamp deck
    left_clog[(1, 9)] = yel[0]
    for x in range(2, 9):
        left_clog[(x, 9)] = yel[4] if x < 7 else yel[5]
    for x in range(9, 14):
        left_clog[(x, 9)] = yel[4]
    left_clog[(14, 9)] = yel[3]
    left_clog[(15, 9)] = yel[0]

    # Row y=10..12: curved wooden clog front side wall (depth & material wood sheen)
    for y in (10, 11, 12):
        left_clog[(1, y)] = yel[0]
        for x in range(2, 15):
            if y == 10:
                col = yel[4] if x in (3, 4, 10, 11) else yel[3]
            elif y == 11:
                col = yel[3] if x < 11 else yel[2]
            else:
                col = yel[2] if x < 11 else yel[1]
            left_clog[(x, y)] = col
        left_clog[(15, y)] = yel[0] if y < 12 else None
    left_clog.pop((15, 12), None)
    left_clog[(14, 12)] = yel[0]

    # Row y=13..14: thick carved wooden heel block & fore-sole with arch notch at x=7
    left_clog[(1, 13)] = yel[0]
    for x in range(2, 7):
        left_clog[(x, 13)] = yel[1] if x > 2 else yel[2]
    left_clog[(7, 13)] = yel[0]  # carved wooden arch notch
    for x in range(8, 13):
        left_clog[(x, 13)] = yel[1]
    left_clog[(13, 13)] = yel[0]
    for x in range(2, 7):
        left_clog[(x, 14)] = yel[0]
    for x in range(8, 13):
        left_clog[(x, 14)] = yel[0]

    for (x, y), col in left_clog.items():
        if col is not None:
            put_px(img, x, y, col)

    # 3. Right Broad Yellow Wooden Clog (x=16..30, y=6..14), pointing LEFT (toe at x=16, toe-to-toe!)
    # Shaded consistently with top-left light (left-facing upturned toe bright, right heel shaded)
    right_clog = {}
    for x in range(17, 29):
        right_clog[(x, 6)] = yel[0]

    # Row y=7: upturned left toe peak + lit broad vamp deck + open right heel interior
    right_clog[(16, 7)] = yel[0]
    right_clog[(17, 7)] = yel[5]
    for x in range(18, 23):
        right_clog[(x, 7)] = yel[5] if x < 21 else yel[4]
    right_clog[(23, 7)] = yel[1]
    for x in range(24, 29):
        right_clog[(x, 7)] = soil[0] if x < 27 else soil[1]
    right_clog[(29, 7)] = yel[0]

    # Row y=8: upturned toe nose + broad top plane + open heel potting soil
    right_clog[(16, 8)] = yel[0]
    right_clog[(17, 8)] = yel[5]
    for x in range(18, 23):
        right_clog[(x, 8)] = yel[4] if x < 21 else yel[3]
    right_clog[(23, 8)] = yel[2]
    for x in range(24, 29):
        right_clog[(x, 8)] = soil[1] if x % 2 == 1 else soil[2]
    right_clog[(29, 8)] = yel[2]
    right_clog[(30, 8)] = yel[0]

    # Row y=9: vamp bevel + front wooden rim of open heel
    right_clog[(16, 9)] = yel[0]
    right_clog[(17, 9)] = yel[4]
    for x in range(18, 23):
        right_clog[(x, 9)] = yel[4] if x < 20 else yel[3]
    for x in range(23, 30):
        right_clog[(x, 9)] = yel[4] if x < 26 else yel[3]
    right_clog[(30, 9)] = yel[0]

    # Row y=10..12: front face of right wooden clog (shading darker toward far-right heel)
    for y in (10, 11, 12):
        if y < 12:
            right_clog[(16, y)] = yel[0]
        for x in range(17, 30):
            if y == 10:
                col = yel[3] if x < 26 else yel[2]
            elif y == 11:
                col = yel[3] if x < 22 else (yel[2] if x < 27 else yel[1])
            else:
                col = yel[2] if x < 23 else yel[1]
            right_clog[(x, y)] = col
        right_clog[(30, y)] = yel[0]
    right_clog[(17, 12)] = yel[0]

    # Row y=13..14: fore-sole, arch notch at x=24, and right heel block
    right_clog[(18, 13)] = yel[0]
    for x in range(19, 24):
        right_clog[(x, 13)] = yel[1]
    right_clog[(24, 13)] = yel[0]  # carved arch notch
    for x in range(25, 30):
        right_clog[(x, 13)] = yel[1]
    right_clog[(30, 13)] = yel[0]
    for x in range(19, 24):
        right_clog[(x, 14)] = yel[0]
    for x in range(25, 30):
        right_clog[(x, 14)] = yel[0]

    for (x, y), col in right_clog.items():
        if col is not None:
            put_px(img, x, y, col)

    # 4. Green viola leaves sprouting & spilling over the wooden clog rims
    left_leaves = [
        # Outer-left spilling leaf over back heel rim
        (0, 7, fol[0]), (1, 6, fol[0]), (2, 6, fol[4]),
        (0, 8, fol[0]), (1, 7, fol[5]), (2, 7, fol[3]),
        (1, 8, fol[4]), (2, 8, fol[2]), (1, 9, fol[0]),
        # Front spilling heart-leaves draping over front collar onto yellow side wall
        (4, 8, fol[4]), (5, 8, fol[5]), (6, 8, fol[3]), (7, 8, fol[4]),
        (3, 9, fol[0]), (4, 9, fol[5]), (5, 9, fol[4]), (6, 9, fol[5]), (7, 9, fol[3]), (8, 9, fol[0]),
        (4, 10, fol[0]), (5, 10, fol[4]), (6, 10, fol[3]), (7, 10, fol[2]), (8, 10, fol[0]),
        (5, 11, fol[0]), (6, 11, fol[3]), (7, 11, fol[0]),
        (6, 12, fol[0]), (7, 12, yel[1]),  # 1px leaf cast shadow on yellow clog wall
        # Inner leaf tuft behind pansies
        (9, 6, fol[4]), (10, 6, fol[5]), (11, 6, fol[0]),
        (9, 7, fol[3]), (10, 7, fol[2]), (11, 7, fol[0]),
    ]

    right_leaves = [
        # Inner-left leaf tuft toward center
        (20, 6, fol[0]), (21, 6, fol[5]), (22, 6, fol[4]),
        (20, 7, fol[0]), (21, 7, fol[3]), (22, 7, fol[2]),
        # Front spilling leaves draping over right clog's front collar rim
        (24, 8, fol[5]), (25, 8, fol[4]), (26, 8, fol[5]), (27, 8, fol[3]),
        (23, 9, fol[0]), (24, 9, fol[5]), (25, 9, fol[4]), (26, 9, fol[3]), (27, 9, fol[2]), (28, 9, fol[0]),
        (23, 10, fol[0]), (24, 10, fol[4]), (25, 10, fol[3]), (26, 10, fol[2]), (27, 10, fol[0]),
        (24, 11, fol[0]), (25, 11, fol[3]), (26, 11, fol[0]),
        (25, 12, fol[0]), (26, 12, yel[1]),  # 1px leaf cast shadow on yellow clog wall
        # Outer-right spilling leaf over far-right heel rim
        (29, 6, fol[4]), (30, 6, fol[0]),
        (29, 7, fol[4]), (30, 7, fol[3]), (31, 7, fol[0]),
        (29, 8, fol[2]), (30, 8, fol[3]), (31, 8, fol[0]),
        (30, 9, fol[0]),
    ]

    for lx, ly, lcol in left_leaves + right_leaves:
        put_px(img, lx, ly, lcol)

    # Small green calyx stems rising to flowers
    for sx, sy in ((3, 5), (6, 6), (25, 6), (28, 5)):
        put_px(img, sx, sy, fol[3])

    # 5. Purple pansies sprouting lushly from both open heels (y=0..6)
    # Left boot pansies: secondary bloom at (8, 4), hero upper bloom at (4, 2)
    draw_pansy(img, 8, 4, flip=False)
    draw_pansy(img, 4, 2, flip=False)
    # Tiny unopened purple viola bud on far left (1..2, 4..5)
    put_px(img, 1, 4, ink[0])
    put_px(img, 2, 4, PAL["pink"][2])
    put_px(img, 1, 5, PAL["rooftile"][1])
    put_px(img, 2, 5, fol[3])

    # Right boot pansies: secondary bloom at (23, 4), hero upper bloom at (27, 2)
    draw_pansy(img, 23, 4, flip=True)
    draw_pansy(img, 27, 2, flip=True)
    # Tiny unopened purple viola bud on far right (29..30, 4..5)
    put_px(img, 30, 4, ink[0])
    put_px(img, 29, 4, PAL["pink"][2])
    put_px(img, 30, 5, PAL["rooftile"][1])
    put_px(img, 29, 5, fol[3])

    return img


# ---------------------------------------------------------------------------
# Validation & Saving
# ---------------------------------------------------------------------------
def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-braided-garlic-basket", (32, 32), make_garlic_basket()),
        ("fa-garden-rhubarb-leaf-birdbath", (32, 32), make_rhubarb_birdbath()),
        ("fa-garden-viola-boot-pair", (32, 16), make_viola_boots()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()