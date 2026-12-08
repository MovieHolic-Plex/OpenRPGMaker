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
VALID_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_snow_roller_curl():
    """Draw 32x32 lumpy rolled snowball with a flat bare-ground track behind it and no spiral end."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    cw = PAL["coolwhite"]
    wh = PAL["white"]
    so = PAL["soil"]
    ea = PAL["earth"]
    ms = PAL["moss"]
    st = PAL["straw"]
    ti = PAL["tile"]

    # 1. Flat track of bare ground behind the snowball (extending from upper-left x=1..16 into snowball base)
    berm_mask = set()
    dirt_mask = set()

    for x in range(1, 17):
        cy = 13.6 + (x - 2) * 0.42
        half_h = 3.1 + (x - 2) * 0.17
        wob_t = 0.45 * math.sin(x * 1.15)
        wob_b = 0.45 * math.cos(x * 0.95)
        d_top = cy - half_h + wob_t
        d_bot = cy + half_h + wob_b

        for y in range(6, 28):
            # Rounded start cap at the back-left of the track
            if x < 4:
                cap_dx = (3.6 - x) * 1.45
                cap_dy = abs(y - cy)
                dist = math.hypot(cap_dx, cap_dy)
                if dist <= half_h + 0.3:
                    dirt_mask.add((x, y))
                elif dist <= half_h + 2.1:
                    berm_mask.add((x, y))
            else:
                if d_top <= y <= d_bot:
                    dirt_mask.add((x, y))
                elif (d_top - 2.2 <= y < d_top) or (d_bot < y <= d_bot + 2.4):
                    berm_mask.add((x, y))

    # Render pushed-aside snow ridges bordering the bare track
    all_track = berm_mask | dirt_mask
    for (x, y) in sorted(berm_mask):
        cy = 13.6 + (x - 2) * 0.42
        is_edge = any(
            (x + dx, y + dy) not in all_track
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            if y > cy + 2:
                px(img, x, y, cw[0])
            else:
                px(img, x, y, cw[0])
        else:
            if y < cy:
                # Upper snow ridge
                px(img, x, y, wh[5] if (x + y) % 3 != 0 else cw[4])
            else:
                # Lower snow ridge (lit top edge next to dirt, shaded lower slope)
                if (x, y - 1) in dirt_mask:
                    px(img, x, y, cw[5])
                else:
                    px(img, x, y, cw[3] if x % 2 == 0 else cw[2])

    # Render flat exposed bare earth inside the rolled path
    for (x, y) in sorted(dirt_mask):
        cy = 13.6 + (x - 2) * 0.42
        # Step shadow just under the upper snow bank where snow was peeled up
        if (x, y - 1) in berm_mask or (x - 1, y) in berm_mask and y < cy:
            col = so[1]
        elif (x, y + 1) in berm_mask:
            col = so[2]
        else:
            # Directional compression streaks parallel to the roll angle
            streak = int(round((y - (13.6 + (x - 2) * 0.42)) * 1.4))
            if streak in (-1, 1):
                col = so[3]
            elif streak == 0:
                col = ea[3] if (x % 4 != 0) else so[3]
            else:
                col = so[2]
            if rng.random() < 0.14:
                col = so[1] if rng.random() < 0.4 else ea[2]
        px(img, x, y, col)

    # Flattened winter grass & tiny uncollected snow crumbs inside the bare track
    px(img, 5, 13, ms[1])
    px(img, 6, 13, ms[2])
    px(img, 8, 17, st[2])
    px(img, 9, 17, st[1])
    px(img, 7, 15, ms[2])
    px(img, 4, 15, cw[3])
    px(img, 10, 15, cw[2])

    # 2. Define lumpy snowball silhouette from overlapping asymmetric lobes (no cylinder, no spiral)
    lobes = [
        (20.5, 17.0, 8.8, 9.0),   # core body
        (16.2, 11.2, 4.9, 4.5),   # upper-left lobe
        (21.3,  9.5, 5.1, 4.2),   # top lumpy crest
        (25.4, 12.7, 4.4, 4.7),   # upper-right lobe
        (13.7, 16.9, 3.8, 4.9),   # left track-contact bulge
        (15.6, 22.4, 5.0, 4.3),   # front-left lobe
        (21.1, 23.7, 6.1, 4.1),   # heavy settled bottom lobe
        (25.8, 20.6, 4.5, 4.9),   # lower-right shadow lobe
        (27.0, 16.7, 3.5, 4.1),   # far-right bulge
    ]

    snow_mask = set()
    for y in range(4, 30):
        for x in range(9, 32):
            for lx, ly, rx, ry in lobes:
                if ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2 <= 1.0:
                    snow_mask.add((x, y))
                    break

    # Darken bare ground right behind/under the snowball as ambient occlusion
    for (x, y) in dirt_mask:
        near_ball = any(
            (x + dx, y + dy) in snow_mask
            for dx in range(0, 4)
            for dy in range(-2, 3)
        )
        if near_ball:
            very_close = any(
                (x + dx, y + dy) in snow_mask
                for dx in range(0, 2)
                for dy in range(-1, 2)
            )
            px(img, x, y, so[0] if very_close else so[1])

    # Opaque soft contact shadow beneath the snowball
    for y in range(25, 30):
        for x in range(11, 30):
            if (x, y) in snow_mask:
                continue
            d = ((x - 20.8) / 8.8) ** 2 + ((y - 27.3) / 2.2) ** 2
            if d <= 1.0:
                if (x, y) in dirt_mask:
                    px(img, x, y, so[0])
                else:
                    px(img, x, y, PAL["ink"][1] if d < 0.58 else ti[1])

    # 3. Shade the big lumpy snowball with 3/4 top-left directional volume + bumpy surface sub-domes
    bumps = [
        (16.0, 10.7, 3.7, 3.1),
        (21.5,  9.7, 3.9, 2.9),
        (14.5, 16.2, 3.3, 3.7),
        (19.3, 14.5, 4.2, 3.5),
        (24.7, 13.3, 3.5, 3.3),
        (16.4, 21.3, 3.9, 3.2),
        (21.7, 19.7, 4.1, 3.5),
        (25.4, 19.6, 3.4, 3.5),
    ]

    for (x, y) in sorted(snow_mask):
        is_outline = any(
            (x + dx, y + dy) not in snow_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            # Material-matched dark snow ramp outline
            px(img, x, y, cw[0])
            continue

        # Global 3D normal across the mass
        gnx = (x - 20.4) / 10.4
        gny = (y - 16.8) / 11.2
        gnz_sq = max(0.05, 1.0 - gnx * gnx - gny * gny)
        gnz = math.sqrt(gnz_sq)
        g_light = -0.56 * gnx - 0.61 * gny + 0.56 * gnz

        # Local bumpy snow clump perturbation
        bump_offset = 0.0
        best_w = 0.0
        for bx, by, brx, bry in bumps:
            d2 = ((x - bx) / brx) ** 2 + ((y - by) / bry) ** 2
            if d2 < 1.0:
                w = 1.0 - d2
                if w > best_w:
                    best_w = w
                    bnx = (x - bx) / brx
                    bny = (y - by) / bry
                    bnz = math.sqrt(max(0.05, 1.0 - d2))
                    b_light = -0.60 * bnx - 0.62 * bny + 0.50 * bnz
                    bump_offset = (b_light - 0.32) * 0.34

        lit = g_light + bump_offset

        if lit > 0.72:
            col = wh[6]
        elif lit > 0.56:
            col = wh[5]
        elif lit > 0.40:
            col = cw[5]
        elif lit > 0.22:
            col = cw[4]
        elif lit > 0.04:
            col = cw[3]
        elif lit > -0.16:
            col = cw[2]
        else:
            col = cw[1]

        px(img, x, y, col)

    # Hand-placed crisp bump creases and lump highlights for clear 1x readability (strictly irregular, zero spiral)
    creases_mid = [
        (16, 13), (17, 13), (18, 12),
        (21, 12), (22, 12),
        (19, 17), (20, 17), (21, 16),
        (15, 19), (16, 19),
    ]
    for cx, cy in creases_mid:
        if (cx, cy) in snow_mask:
            px(img, cx, cy, cw[3])

    creases_dark = [
        (23, 16), (24, 16), (25, 15),
        (17, 24), (18, 24),
        (22, 22), (23, 22), (24, 21),
        (26, 22), (27, 21),
    ]
    for cx, cy in creases_dark:
        if (cx, cy) in snow_mask:
            px(img, cx, cy, cw[2])

    highlights = [
        (15, 9), (16, 9), (15, 10),
        (20, 8), (21, 8),
        (18, 13), (19, 13),
        (13, 15), (14, 15),
        (16, 20), (20, 18),
    ]
    for hx, hy in highlights:
        if (hx, hy) in snow_mask:
            px(img, hx, hy, wh[6])

    # Tiny specks of earth/grass picked up onto the snow surface from rolling across bare ground
    px(img, 14, 18, so[3])
    px(img, 14, 19, so[2])
    px(img, 18, 22, so[3])
    px(img, 21, 24, st[2])

    return img


def draw_ice_fishing_shanty_seat():
    """Draw 32x32 wooden box seat with padded lid (4+ rows), leaning fishing rod, and round ice hole beside it."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    rd = PAL["red"]
    yl = PAL["yellow"]
    st = PAL["steel"]
    gl = PAL["glass"]
    ti = PAL["tile"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]

    # 1. Ice patch on the shanty floor grounding the wooden seat and surrounding the round ice hole
    ice_mask = set()
    for y in range(16, 30):
        for x in range(3, 31):
            # Main ice sheet around the fishing hole on the right + connecting base under the seat
            in_right_slab = ((x - 23.0) / 7.8) ** 2 + ((y - 23.0) / 6.2) ** 2 <= 1.0
            in_bridge = (13 <= x <= 21) and (19 <= y <= 28) and (
                ((x - 17.5) / 5.5) ** 2 + ((y - 23.8) / 4.8) ** 2 <= 1.0
            )
            in_seat_shadow = (3 <= x <= 17) and (25 <= y <= 27)
            if in_right_slab or in_bridge or in_seat_shadow:
                ice_mask.add((x, y))

    for (x, y) in sorted(ice_mask):
        is_outline = any(
            (x + dx, y + dy) not in ice_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, x, y, ti[1] if y >= 25 else ti[2])
        else:
            # Front thickness bevel on the bottom inner row of the ice slab
            if (x, y + 1) not in ice_mask or (
                (x, y + 2) not in ice_mask and y >= 27
            ):
                px(img, x, y, ti[4] if x < 24 else ti[3])
            else:
                if x + y < 40:
                    px(img, x, y, cw[5])
                elif x + y < 46:
                    px(img, x, y, gl[6] if (x + y) % 3 == 0 else cw[4])
                else:
                    px(img, x, y, ti[6])

    # Contact shadow cast by the wooden box seat onto the ice floor (bottom and right side)
    for x in range(3, 17):
        px(img, x, 27, ti[0])
    for y in range(20, 27):
        px(img, 17, y, ti[1])
        if y >= 23:
            px(img, 18, y, ti[2])

    # 2. Round hole in the ice beside the seat (centered at x=24, y=23)
    hcx, hcy = 24.0, 23.0
    # Chipped slush/snow rim around the drilled hole
    for y in range(18, 29):
        for x in range(18, 31):
            d_rim = ((x - hcx) / 5.4) ** 2 + ((y - hcy) / 4.3) ** 2
            d_hole = ((x - hcx) / 4.1) ** 2 + ((y - hcy) / 3.2) ** 2
            if d_hole > 1.0 and d_rim <= 1.0 and (x, y) in ice_mask:
                if (x - hcx) + (y - hcy) < -1.0:
                    px(img, x, y, wh[6] if (x + y) % 2 == 0 else cw[5])
                elif (x - hcx) + (y - hcy) < 2.0:
                    px(img, x, y, cw[4])
                else:
                    px(img, x, y, cw[3])

    # Open round hole showing cut vertical ice wall at the top and deep dark water inside
    hole_pixels = set()
    for y in range(19, 28):
        for x in range(19, 30):
            if ((x - hcx) / 4.1) ** 2 + ((y - hcy) / 3.2) ** 2 <= 1.0:
                hole_pixels.add((x, y))

    for (x, y) in sorted(hole_pixels):
        is_rim = any(
            (x + dx, y + dy) not in hole_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        # Water surface sits ~1.6px below the top ice surface inside the circular shaft
        in_water = ((x - hcx) / 3.8) ** 2 + ((y - (hcy + 1.3)) / 2.5) ** 2 <= 1.0

        if is_rim and y <= 22:
            px(img, x, y, ti[2])
        elif is_rim and y > 22:
            px(img, x, y, gl[1])
        elif not in_water:
            # Cut vertical wall of thick pale-cyan ice visible on the back/upper inside of the hole
            px(img, x, y, gl[5] if x <= 24 else gl[4])
        else:
            # Deep cold water inside the ice hole
            if not (((x - hcx) / 3.8) ** 2 + (((y - 1) - (hcy + 1.3)) / 2.5) ** 2 <= 1.0):
                px(img, x, y, gl[0])
            elif y >= 25:
                px(img, x, y, gl[2])
            else:
                px(img, x, y, gl[1])

    # Subtle water ripple & tiny red-and-white bobber floating in the center of the hole
    px(img, 22, 24, gl[3])
    px(img, 26, 24, gl[3])
    px(img, 23, 24, gl[4])
    px(img, 25, 24, gl[5])
    px(img, 24, 23, rd[4])  # red bobber top
    px(img, 24, 24, wh[6])  # white bobber bottom

    # 3. Small wooden box seat (x=2..16, y=8..26)
    # 3a. Padded red wool lid seen from above: y=8..14 (7 full rows, ~37% of box height)
    for y in range(8, 15):
        for x in range(2, 17):
            # Slightly rounded top outer corners
            if y == 8 and x in (2, 16):
                continue
            is_border = (
                (y == 8 and 3 <= x <= 15)
                or (x in (2, 16) and 9 <= y <= 14)
                or (y == 9 and x in (2, 16))
            )
            if is_border:
                px(img, x, y, rd[0])
            elif y == 14:
                # Plump front roll of the cushion pad above the wooden lid rim
                px(img, x, y, rd[1] if x >= 13 else rd[2])
            elif y == 9:
                px(img, x, y, rd[5] if x <= 10 else rd[4])
            elif y == 13:
                px(img, x, y, rd[2] if x >= 12 else rd[3])
            else:
                if x <= 5:
                    px(img, x, y, rd[4])
                elif x >= 14:
                    px(img, x, y, rd[2])
                else:
                    px(img, x, y, rd[3])

    # Upholstery button tufts & soft wool puffs on the top surface of the padded lid
    px(img, 6, 11, rd[1])
    px(img, 5, 10, rd[5])
    px(img, 7, 11, rd[2])
    px(img, 12, 11, rd[1])
    px(img, 11, 10, rd[4])
    px(img, 13, 11, rd[2])
    px(img, 8, 10, rd[4])
    px(img, 9, 10, rd[4])

    # 3b. Wooden lid rim (y=15) & wooden box front face (y=16..26)
    draw.rectangle([2, 15, 16, 26], outline=wd[0], fill=wd[4])

    # Wooden lid frame lip at y=15 and overhang shadow seam at y=16
    for x in range(3, 16):
        if x <= 8:
            px(img, x, 15, cd[4])
        elif x <= 12:
            px(img, x, 15, cd[3])
        else:
            px(img, x, 15, wd[4])
        px(img, x, 16, wd[1] if x >= 11 else wd[2])

    # Left & right vertical wooden corner posts (x=3 and x=15, y=17..25)
    for y in range(17, 26):
        px(img, 3, y, cd[4] if y <= 21 else cd[3])
        px(img, 15, y, wd[3] if y <= 21 else wd[2])

    # Horizontal wooden planks & base rail on the front face (x=4..14, y=17..25)
    for x in range(4, 15):
        px(img, x, 17, cd[3] if x <= 9 else wd[5])
        px(img, x, 18, wd[5] if x <= 10 else wd[4])
        px(img, x, 19, wd[2])  # horizontal plank seam
        px(img, x, 25, wd[3] if x <= 9 else wd[2])  # solid wooden bottom sill

    # Recessed wooden front drawer panel (x=5..13, y=20..24)
    for x in range(5, 14):
        px(img, x, 20, wd[2])
        px(img, x, 21, cd[3] if x <= 10 else wd[5])
        px(img, x, 22, wd[5] if x <= 9 else wd[4])
        px(img, x, 23, wd[4] if x <= 10 else wd[3])
        px(img, x, 24, wd[1])
    for y in range(20, 25):
        px(img, 4, y, wd[5] if y <= 22 else wd[4])
        px(img, 14, y, wd[3])

    # Small brass lid clasp (x=9, y=15..16) and brass drawer knob (x=9, y=22)
    px(img, 9, 15, yl[4])
    px(img, 9, 16, yl[3])
    px(img, 9, 17, wd[1])
    px(img, 8, 22, yl[3])
    px(img, 9, 22, yl[4])
    px(img, 9, 23, wd[1])

    # 4. Fishing rod leaning against the right corner of the wooden box seat, extending over the ice hole
    # Subtle contact shadow where the rod leans on the upper-right edge of the wooden box
    px(img, 15, 15, wd[2])
    px(img, 15, 16, wd[1])
    px(img, 15, 21, wd[2])

    # Cork handle resting near the front-right base of the box (y=22..27)
    px(img, 14, 27, dw[0])
    px(img, 15, 27, dw[2])
    px(img, 14, 26, wd[0])
    px(img, 15, 26, cd[5])
    px(img, 16, 26, wd[1])
    px(img, 15, 25, cd[6])
    px(img, 16, 25, cd[3])
    px(img, 15, 24, cd[5])
    px(img, 16, 24, cd[3])
    px(img, 16, 23, cd[5])
    px(img, 17, 23, wd[2])
    px(img, 16, 22, st[5])  # metallic reel seat collar
    px(img, 17, 22, st[2])

    # Compact spinning reel mounted beneath the handle (x=17..19, y=23..25)
    px(img, 18, 23, st[4])
    px(img, 17, 24, st[3])
    px(img, 18, 24, st[5])
    px(img, 19, 24, st[1])
    px(img, 18, 25, st[0])

    # Tapered rod blank angling up-right past the box lid corner (16,15) to the curved tip at (24,5)
    rod_segments = [
        (17, 21, cd[4]), (18, 21, dw[0]),
        (17, 20, cd[4]), (18, 20, dw[0]),
        (18, 19, cd[5]), (19, 19, st[4]),
        (18, 18, cd[4]), (19, 18, dw[0]),
        (18, 17, cd[4]), (19, 17, dw[0]),
        (19, 16, cd[5]), (20, 16, dw[0]),
        (19, 15, cd[5]), (20, 15, dw[0]),
        (19, 14, cd[4]), (20, 14, dw[0]),
        (20, 13, cd[5]), (21, 13, st[5]),
        (20, 12, cd[4]), (21, 12, dw[0]),
        (21, 11, cd[5]), (22, 11, dw[0]),
        (21, 10, cd[4]), (22, 10, dw[0]),
        (22,  9, cd[5]), (23,  9, dw[0]),
        (22,  8, cd[5]), (23,  8, st[5]),
        (22,  7, cd[5]), (23,  7, dw[0]),
        (22,  6, cd[6]), (23,  6, dw[1]),
        (23,  5, cd[6]), (23,  4, dw[1]),
        (24,  4, dw[0]), (24,  5, st[5]),
    ]
    for rx, ry, rcol in rod_segments:
        px(img, rx, ry, rcol)

    # Taut vertical fishing line dropping from rod tip (24,5) straight into the ice hole bobber (24,23)
    for y in range(6, 23):
        if y <= 16:
            px(img, 24, y, cw[2] if y % 2 == 0 else ti[4])
        elif y <= 21:
            px(img, 24, y, ti[2])
        else:
            px(img, 24, y, cw[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-snow-roller-curl": draw_snow_roller_curl(),
        "fa-ice-fishing-shanty-seat": draw_ice_fishing_shanty_seat(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()