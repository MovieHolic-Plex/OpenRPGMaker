import math
import os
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def put_px(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def fill_span(img, y, x0, x1, hex_color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, hex_color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    pixels = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_onion_dome_hamper():
    """
    fa-market-onion-dome-hamper: 32x32 px.
    A bulbous purple wicker hamper has an onion-shaped lid that tapers into a
    twisted green grip, with a broad pale seam around its shoulder.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Purple wicker ramp (dark outline -> bright lavender wicker highlight)
    pur = [
        PALETTE["ink"][0],       # 0: #1a1226 (outline)
        PALETTE["ink"][1],       # 1: #2b203f (deep crevice/shadow)
        PALETTE["ink"][2],       # 2: #3d2f52 (dark purple wicker)
        PALETTE["concrete"][1],  # 3: #544c68 (mid purple wicker)
        PALETTE["white"][0],     # 4: #6e6a84 (lit purple wicker)
        PALETTE["white"][1],     # 5: #9490a4 (highlight wicker)
        PALETTE["white"][2],     # 6: #b4b0be (specular glint)
    ]

    # Broad pale seam ramp
    seam = [
        PALETTE["cream"][0],  # 0: #5e4f5c (outline / dark binding)
        PALETTE["cream"][1],  # 1: #857466 (shadow seam)
        PALETTE["cream"][2],  # 2: #ab9a78 (mid-shadow seam)
        PALETTE["cream"][3],  # 3: #cdbd92 (mid seam)
        PALETTE["cream"][4],  # 4: #e4d6a8 (lit pale seam)
        PALETTE["cream"][5],  # 5: #f2e8c4 (highlight seam)
        PALETTE["cream"][6],  # 6: #faf3dc (bright top-left lip)
    ]

    # Twisted green grip ramp
    grn = PALETTE["foliage"]  # 0:#0e2024 .. 6:#a4d468

    # 1. Soft opaque contact shadow beneath hamper base
    draw.rectangle([9, 28, 22, 29], fill=hex_to_rgba(PALETTE["pavement"][0]))
    draw.rectangle([7, 29, 24, 29], fill=hex_to_rgba(PALETTE["pavement"][0]))
    draw.rectangle([10, 30, 21, 30], fill=hex_to_rgba(PALETTE["pavement"][0]))
    draw.rectangle([9, 29, 22, 29], fill=hex_to_rgba(PALETTE["ink"][0]))
    draw.rectangle([11, 30, 20, 30], fill=hex_to_rgba(PALETTE["ink"][0]))

    # 2. Bulbous purple wicker body (y = 15..29)
    body_bounds = {
        15: (4, 27),
        16: (4, 27),
        17: (3, 28),
        18: (3, 28),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (3, 28),
        23: (3, 28),
        24: (4, 27),
        25: (5, 26),
        26: (6, 25),
        27: (8, 23),
        28: (10, 21),
    }

    for y, (xl, xr) in body_bounds.items():
        prev_xl, prev_xr = body_bounds.get(y - 1, (xl, xr))
        next_xl, next_xr = body_bounds.get(y + 1, (xl + 2, xr - 2))
        for x in range(xl, xr + 1):
            # Continuous dark material outline on outer silhouette
            is_outline = (
                x == xl
                or x == xr
                or y == 28
                or x < prev_xl
                or x > prev_xr
                or x < next_xl
                or x > next_xr
            )
            if is_outline:
                put_px(img, x, y, pur[0])
                continue

            # 3/4 curved basketweave rings following the bulbous contour
            nx = (x - 15.5) / 13.5
            front_dip = int(round(2.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            wy = y - front_dip
            course = wy // 2
            course_top = (wy % 2) == 0
            reed_pos = (x + (course % 2) * 2) % 4

            # Spherical lighting from top-left (x ~ 10, y ~ 19)
            lx = (x - 10.0) / 13.0
            ly = (y - 19.0) / 9.0
            dist = math.sqrt(lx * lx + ly * ly)
            base_lvl = 4.6 - dist * 2.5
            if x > 18:
                base_lvl -= 0.45
            if y > 24:
                base_lvl -= 0.55

            # Over-under wicker relief
            if reed_pos == 0:
                weave_delta = -1.0
            elif reed_pos in (1, 2):
                weave_delta = 0.7 if course_top else 0.1
            else:
                weave_delta = -0.2

            idx = int(round(base_lvl + weave_delta))
            idx = max(1, min(6, idx))
            put_px(img, x, y, pur[idx])

    # 3. Onion-shaped purple wicker lid (y = 6..16)
    dome_bounds = {
        6: (13, 18),
        7: (12, 19),
        8: (10, 21),
        9: (7, 24),
        10: (5, 26),
        11: (4, 27),
        12: (4, 27),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
    }

    for y, (xl, xr) in dome_bounds.items():
        prev_xl, prev_xr = dome_bounds.get(y - 1, (14, 17))
        for x in range(xl, xr + 1):
            is_outline = (x == xl or x == xr or x < prev_xl - 1 or x > prev_xr + 1)
            if is_outline:
                put_px(img, x, y, pur[0])
                continue

            # Radial onion-dome ribs converging toward apex (15.5, 6.0)
            dx = x - 15.5
            dy = max(1.0, y - 5.5)
            angle_slot = int(round((dx / (dy * 0.45 + 2.0)) * 3.2))
            is_rib_groove = (abs(dx - angle_slot * (dy * 0.14 + 0.65)) < 0.48) and y >= 8
            horiz_band = ((y + int(abs(dx) * 0.25)) % 2 == 0)

            lx = (x - 11.0) / 11.0
            ly = (y - 10.0) / 6.5
            dist = math.sqrt(lx * lx + ly * ly)
            base_lvl = 5.1 - dist * 2.5
            if x > 17:
                base_lvl -= 0.55

            delta = -0.9 if is_rib_groove else (0.55 if horiz_band else 0.0)
            idx = max(1, min(6, int(round(base_lvl + delta))))
            put_px(img, x, y, pur[idx])

    # 4. Broad pale seam wrapping around the shoulder in 3/4 perspective
    for x in range(4, 28):
        nx = (x - 15.5) / 12.0
        curve = int(round(2.7 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        y_top = 13 + curve
        y_bot = 16 + curve  # 4px tall broad pale seam

        if x in (4, 27):
            for yy in range(y_top, y_bot + 1):
                put_px(img, x, yy, seam[0])
            continue

        # Shadow crease of lid sitting directly inside the pale rim
        if y_top - 1 >= 12 and 5 < x < 26:
            put_px(img, x, y_top - 1, pur[1] if x < 18 else pur[0])

        # Directional lighting across the circular pale shoulder band
        if x < 11:
            lit = 5
        elif x < 17:
            lit = 4
        elif x < 22:
            lit = 3
        else:
            lit = 2

        # Top rolled lip of pale seam
        put_px(img, x, y_top, seam[min(6, lit + 1)] if 5 < x < 24 else seam[0])

        # Broad middle woven seam rows with diagonal braided cord texture
        stitch_A = ((x + 1) % 3 == 0)
        stitch_B = ((x + 2) % 3 == 0)
        put_px(img, x, y_top + 1, seam[max(1, lit - 1)] if stitch_A else seam[min(6, lit + 1)])
        put_px(img, x, y_top + 2, seam[max(1, lit - 2)] if stitch_B else seam[lit])

        # Bottom bound edge of pale seam + cast shadow on bulbous purple shoulder
        put_px(img, x, y_bot, seam[0] if x >= 19 else seam[1])
        if 4 < x < 27:
            put_px(img, x, y_bot + 1, pur[1] if x < 18 else pur[0])

    # 5. Twisted green grip tapering from dome apex (y = 1..8)
    grip_rows = {
        1: [(15, grn[0]), (16, grn[0])],
        2: [(14, grn[0]), (15, grn[6]), (16, grn[4]), (17, grn[0])],
        3: [(14, grn[0]), (15, grn[5]), (16, grn[2]), (17, grn[4]), (18, grn[0])],
        4: [(13, grn[0]), (14, grn[6]), (15, grn[4]), (16, grn[1]), (17, grn[3]), (18, grn[0])],
        5: [(13, grn[0]), (14, grn[2]), (15, grn[5]), (16, grn[4]), (17, grn[1]), (18, grn[0])],
        6: [(13, grn[0]), (14, grn[5]), (15, grn[4]), (16, grn[2]), (17, grn[3]), (18, grn[0])],
        7: [
            (12, grn[0]), (13, grn[4]), (14, grn[6]), (15, grn[5]),
            (16, grn[4]), (17, grn[3]), (18, grn[1]), (19, grn[0]),
        ],
        8: [(13, grn[0]), (14, grn[2]), (15, grn[4]), (16, grn[3]), (17, grn[1]), (18, grn[0])],
    }
    for y, pixels in grip_rows.items():
        for x, col in pixels:
            put_px(img, x, y, col)

    return img


def draw_melon_slice_rack():
    """
    fa-market-melon-slice-rack: 32x16 px.
    Three thick yellow melon wedges stand upright in a grooved wooden rack,
    with pale cut faces and curved rind bottoms visible from the front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    W0, W1, W2, W3, W4, W5, W6 = PALETTE["wood"]
    C_HI = PALETTE["cedar"][5]   # #d2ac78 top wood highlight
    C_TOP = PALETTE["cedar"][6]  # #e6c898 bright wood corner glint

    Y0, Y1, Y2, Y3, Y4, Y5 = PALETTE["yellow"]
    O_CORE = PALETTE["orange"][4]  # #e8a448 warm sweet melon top accent
    P3 = PALETTE["cream"][3]       # #cdbd92
    P4 = PALETTE["cream"][4]       # #e4d6a8
    P5 = PALETTE["cream"][5]       # #f2e8c4
    P6 = PALETTE["cream"][6]       # #faf3dc

    G0, G1, G2, G3, G4, G5, G6 = PALETTE["foliage"]

    # 1. Soft opaque contact shadow under rack & between feet (y = 14..15)
    fill_span(img, 14, 2, 29, PALETTE["pavement"][0])
    fill_span(img, 15, 3, 28, PALETTE["pavement"][0])
    fill_span(img, 15, 6, 25, PALETTE["ink"][0])

    # 2. Grooved wooden rack (3/4 top-down: back rail + grooved top bed + notched front rail + feet)
    # Back top edge of wooden rack (y = 7)
    fill_span(img, 7, 1, 30, W0)

    # Top plane of rack (y = 8..10) with 3 recessed dark groove pockets
    for y in (8, 9, 10):
        put_px(img, 1, y, W0)
        put_px(img, 30, y, W0)
        for x in range(2, 30):
            # Posts at x=2, x=10..11, x=20..21, x=29; dark grooves under wedges
            in_groove = (3 <= x <= 8) or (13 <= x <= 18) or (23 <= x <= 28)
            if in_groove:
                put_px(img, x, y, W1 if y < 10 else W0)
            else:
                if y == 8:
                    put_px(img, x, y, C_HI if x < 22 else W6)
                elif y == 9:
                    put_px(img, x, y, W6 if x < 22 else W5)
                else:
                    # Front-top bevel ridge of wooden rack posts
                    put_px(img, x, y, C_TOP if x in (2, 10, 20) else C_HI)

    # Front notched face of grooved wooden rack (y = 11..13)
    for x in range(1, 31):
        if x in (1, 30):
            for y in (11, 12, 13):
                put_px(img, x, y, W0)
            continue

        # U-shaped grooves carved into front rail so curved rind bottoms show clearly
        in_deep_groove = (4 <= x <= 7) or (14 <= x <= 17) or (24 <= x <= 27)
        in_groove_lip = x in (3, 8, 13, 18, 23, 28)

        # y = 11: high wooden posts between grooves
        if in_deep_groove:
            put_px(img, x, 11, W1)
        elif in_groove_lip:
            put_px(img, x, 11, W2)
        else:
            put_px(img, x, 11, W5 if x < 20 else W4)

        # y = 12: cradle wall beneath curved melon rinds
        if in_deep_groove:
            put_px(img, x, 12, W1)
        elif in_groove_lip:
            put_px(img, x, 12, W3)
        else:
            put_px(img, x, 12, W4 if x < 20 else W3)

        # y = 13: continuous lower wooden front beam with wood grain
        if x < 9:
            beam_col = W5 if (x % 4 != 0) else W4
        elif x < 21:
            beam_col = W4 if (x % 5 != 0) else W5
        else:
            beam_col = W3 if (x % 4 != 0) else W2
        put_px(img, x, 13, beam_col)

    # Bottom outline of wooden beam + sturdy left/right rack feet (y = 14..15)
    fill_span(img, 14, 1, 30, W0)
    # Left foot (x = 2..5)
    put_px(img, 2, 14, W0)
    put_px(img, 3, 14, W4)
    put_px(img, 4, 14, W3)
    put_px(img, 5, 14, W0)
    fill_span(img, 15, 2, 5, W0)
    # Right foot (x = 26..29)
    put_px(img, 26, 14, W0)
    put_px(img, 27, 14, W3)
    put_px(img, 28, 14, W2)
    put_px(img, 29, 14, W0)
    fill_span(img, 15, 26, 29, W0)

    # 3. Three thick upright yellow melon wedges (8px wide each at x = 2, 12, 22)
    # Top plane (y=2..4): thick golden-yellow flesh (~35% height)
    # Front plane (y=5..8): pale cream-yellow cut face
    # Bottom arc (y=6..12): semicircular curved green rind bottom resting in rack groove
    wedge_template = [
        # y = 1: top outline of thick yellow melon wedge
        [None, Y0, Y0, Y0, Y0, Y0, Y0, None],
        # y = 2: top yellow plane (back)
        [Y0, Y5, Y4, Y3, O_CORE, Y4, Y3, Y0],
        # y = 3: top yellow plane (mid, thick 3D depth)
        [Y0, Y5, Y5, Y4, Y4, Y3, Y2, Y0],
        # y = 4: top yellow plane front crescent + pale bevel corners
        [Y0, P6, Y5, Y4, Y3, Y4, P4, Y0],
        # y = 5: crisp front ridge of pale cut face
        [G0, P6, P6, P6, P5, P5, P4, G0],
        # y = 6: pale cut face center + upper tips of curved green rind
        [G0, G5, P6, P5, P5, P4, G3, G0],
        # y = 7: pale cut face transitioning into yellow flesh & curved rind
        [G0, G4, Y5, P5, P4, Y3, G2, G0],
        # y = 8: lower yellow flesh cradled by curved rind (6px arc)
        [None, G0, G5, Y5, Y4, G3, G0, None],
        # y = 9: curved inner rind pith & green rind (6px arc)
        [None, G0, G4, G6, G5, G2, G0, None],
        # y = 10: thick curved green rind bottom visible from front (6px arc)
        [None, G0, G4, G5, G3, G1, G0, None],
        # y = 11: lower curved green rind bottom nested in groove (4px arc)
        [None, None, G0, G3, G2, G0, None, None],
        # y = 12: bottom-most curved rind outline seated in rack groove (2px arc)
        [None, None, None, G0, G0, None, None, None],
    ]

    for idx_w, x_off in enumerate((2, 12, 22)):
        for dy, row in enumerate(wedge_template):
            y = 1 + dy
            for dx, col in enumerate(row):
                if col is None:
                    continue
                # Subtle global right-side shading on rightmost wedge while preserving local contrast
                c = col
                if idx_w == 2 and dx == 5 and col == P5:
                    c = P4
                elif idx_w == 2 and dx == 5 and col == P4:
                    c = P3
                put_px(img, x_off + dx, y, c)

    return img


def draw_brocade_bow_bolts():
    """
    fa-market-brocade-bow-bolts: 32x32 px.
    Two short plum-colored silk bolts lie side by side beneath an oversized
    gold cloth bow, their spiral ends facing forward.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Plum silk ramp (dark plum outline -> bright silk sheen)
    P0 = PALETTE["brick"][0]     # #2e1830 (darkest plum-brown outline)
    P1 = PALETTE["pink"][0]      # #3c1c38 (deep spiral crease / crevice)
    P2 = PALETTE["rooftile"][1]  # #562945 (dark plum shadow)
    P3 = PALETTE["pink"][1]      # #6a3050 (mid-dark plum)
    P4 = PALETTE["pink"][2]      # #984c6a (rich mid plum)
    P5 = PALETTE["pink"][3]      # #c47088 (lit plum silk)
    P6 = PALETTE["pink"][4]      # #e09aa8 (silk sheen highlight)

    # Gold brocade cloth bow ramp
    G0, G1, G2, G3, G4, G5 = PALETTE["yellow"]
    G6 = PALETTE["cream"][6]     # #faf3dc (brocade glint)
    GW = PALETTE["orange"][3]    # #d07a2c (warm gold brocade weave dot)

    # 1. Soft opaque contact shadow beneath both silk bolts (y = 28..30)
    for bx in (2, 16):
        fill_span(img, 29, bx + 2, bx + 11, PALETTE["pavement"][0])
        fill_span(img, 30, bx + 3, bx + 10, PALETTE["pavement"][0])
        fill_span(img, 29, bx + 3, bx + 10, PALETTE["ink"][0])
        fill_span(img, 30, bx + 4, bx + 9, PALETTE["ink"][0])
    fill_span(img, 28, 14, 17, PALETTE["ink"][0])
    fill_span(img, 29, 14, 17, PALETTE["pavement"][0])

    # 2. Top receding cylindrical bodies of the two short plum silk bolts (y = 9..21)
    # Left bolt: x = 2..15 (14px wide), Right bolt: x = 16..29 (14px wide)
    cyl_shade = [P0, P4, P5, P6, P5, P5, P4, P4, P4, P3, P3, P2, P2, P0]

    for bolt_idx, bx in enumerate((2, 16)):
        for y in range(9, 22):
            if y == 9:
                d0, d1 = 3, 10
            elif y == 10:
                d0, d1 = 1, 12
            else:
                d0, d1 = 0, 13

            for dx in range(d0, d1 + 1):
                x = bx + dx
                # Outline around back curved rim and outer/inner sides
                if y == 9 or (y == 10 and dx in (1, 2, 11, 12)) or (y == 11 and dx in (0, 13)):
                    put_px(img, x, y, P0)
                    continue
                if dx in (0, 13):
                    put_px(img, x, y, P0 if not (bolt_idx == 0 and dx == 13) else P1)
                    continue

                col = cyl_shade[dx]
                # Global right-side attenuation on right bolt
                if bolt_idx == 1 and dx >= 8 and col == P4:
                    col = P3
                # Subtle silk brocade damask shimmer pattern on top planes
                if 11 <= y <= 17 and ((dx + y) % 5 == 0) and 2 <= dx <= 9:
                    col = P6 if dx <= 4 else P5
                # Bright front-top edge right above the front spiral face
                if y == 17 and 4 <= dx <= 9:
                    col = P6 if dx <= 6 else P5
                put_px(img, x, y, col)

    # 3. Gold brocade band wrapping tightly around both bolts' mid-waists (y = 12..16)
    for bolt_idx, bx in enumerate((2, 16)):
        for dx in range(0, 14):
            x = bx + dx
            arch = 0 if 3 <= dx <= 10 else 1
            yt = 12 + arch
            if dx in (0, 13):
                for yy in range(yt, yt + 4):
                    put_px(img, x, yy, G0)
                continue
            band_lit = G5 if dx <= 4 else (G4 if dx <= 8 else (G3 if dx <= 10 else G2))
            if bolt_idx == 1 and band_lit == G5 and dx >= 4:
                band_lit = G4
            put_px(img, x, yt, G1)
            put_px(img, x, yt + 1, GW if (dx % 3 == 1 and dx <= 9) else band_lit)
            put_px(img, x, yt + 2, G3 if band_lit in (G4, G5) else G2)
            put_px(img, x, yt + 3, G0)

    # 4. Two front-facing spiral ends (14x12 oval each at y = 18..29)
    # Verified 2.5-turn pixel spiral with >=1px lit cloth separation on every turn:
    # '.' = outside oval, 'R' = upper cut rim, 'O' = outer dark outline,
    # 'C' = dark spiral cloth crease, 'H/L/M/D' = top-left-lit silk spiral layers
    spiral_grid = [
        "....RRRRRR....",
        "..RRHHHLLMRR..",
        ".RHHLCCCCCLLMO.",
        "OHHLCLHHHLCMDO",
        "OHLCLHCCCLLCDO",
        "OHCLHCHHLCLCDO",
        "OLCLHCLLLCLCDO",
        "OLLCLICCLCLCDO",
        "OMLCLMMMLCMDCO",
        ".OMLCCCCCMMDO.",
        "..OOMMMDDDOO..",
        "....OOOOOO....",
    ]

    for bolt_idx, bx in enumerate((2, 16)):
        for dy, row_str in enumerate(spiral_grid):
            y = 18 + dy
            for dx in range(14):
                # Mirror the spiral crease geometry on right bolt while keeping top-left light
                src_dx = dx if bolt_idx == 0 else (13 - dx)
                ch = row_str[src_dx]
                if ch == ".":
                    continue
                x = bx + dx
                if ch == "O":
                    col = P0
                elif ch == "R":
                    # Top cut bevel separating top cylinder from flat front spiral face
                    col = P2 if dx <= 7 else P1
                elif ch == "C":
                    # Crisp spiral fold crease
                    col = P1 if (dx + dy) < 13 else P0
                else:
                    # Directional top-left lighting across the flat spiral silk end
                    score = (13 - dx) * 0.55 + (11 - dy) * 0.65
                    if ch in ("H", "I"):
                        score += 1.4
                    elif ch == "D":
                        score -= 1.2
                    if bolt_idx == 1:
                        score -= 0.45

                    if score >= 11.2:
                        col = P6
                    elif score >= 8.5:
                        col = P5
                    elif score >= 5.8:
                        col = P4
                    elif score >= 3.6:
                        col = P3
                    else:
                        col = P2
                put_px(img, x, y, col)

    # 5. Oversized gold cloth bow sitting atop both bolts (x = 1..30, y = 2..18)
    # 5a. Short swallowtail ribbon tails draping into the central cleft above/between spirals
    left_tail = {
        12: (11, 14),
        13: (11, 14),
        14: (11, 14),
        15: (11, 14),
        16: (11, 14),
        17: (11, 14),
    }
    for y, (x0, x1) in left_tail.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                put_px(img, x, y, G0)
            else:
                put_px(img, x, y, G4 if y < 15 else G3)
    # Swallowtail V-notch tip at y = 17..18 (strictly inside central valley x = 12..14)
    put_px(img, 12, 17, G3)
    put_px(img, 13, 17, G0)
    put_px(img, 12, 18, G0)
    put_px(img, 14, 18, G0)

    right_tail = {
        12: (17, 20),
        13: (17, 20),
        14: (17, 20),
        15: (17, 20),
        16: (17, 20),
        17: (17, 20),
    }
    for y, (x0, x1) in right_tail.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                put_px(img, x, y, G0)
            else:
                put_px(img, x, y, G3 if y < 15 else G2)
    put_px(img, 18, 17, G0)
    put_px(img, 19, 17, G2)
    put_px(img, 17, 18, G0)
    put_px(img, 19, 18, G0)

    # 5b. Left & Right oversized billowing gold bow loops (x = 1..13 and x = 18..30, y = 2..12)
    left_loop_rows = {
        2:  (5, [G0, G0, G0, G0, G0]),
        3:  (3, [G0, G0, G5, G6, G5, G5, G4, G3, G0]),
        4:  (2, [G0, G5, G6, G5, G4, GW, G4, G4, G3, G2, G0]),
        5:  (2, [G0, G5, G5, G4, G3, G1, G0, G1, G3, G3, G2, G0]),
        6:  (1, [G0, G5, G5, G4, G1, G0, G0, G1, G2, G3, G3, G2, G0]),
        7:  (1, [G0, G5, G4, G3, G1, G1, G2, G2, G4, G4, G3, G2, G0]),
        8:  (1, [G0, G4, G5, G4, G3, G2, G1, G3, G5, G4, G3, G2, G0]),
        9:  (2, [G0, G4, G4, GW, G3, G3, G4, G4, G3, G2, G1, G0]),
        10: (2, [G0, G3, G3, G2, G3, G4, G3, G2, G2, G1, G0]),
        11: (3, [G0, G2, G2, G3, G3, G2, G1, G0, G0]),
        12: (4, [G0, G0, G0, G0, G0]),
    }

    for y, (x_start, cols) in left_loop_rows.items():
        for i, c in enumerate(cols):
            put_px(img, x_start + i, y, c)

    # Cast shadow under left bow loop onto plum bolt
    for sx in range(4, 11):
        put_px(img, sx, 13, P2 if sx < 7 else P1)

    right_loop_rows = {
        2:  (22, [G0, G0, G0, G0, G0]),
        3:  (20, [G0, G4, G5, G5, G4, G4, G3, G0, G0]),
        4:  (19, [G0, G3, G4, G5, G4, GW, G4, G3, G3, G2, G0]),
        5:  (18, [G0, G3, G4, G4, G2, G1, G0, G1, G3, G3, G2, G0]),
        6:  (18, [G0, G2, G3, G3, G2, G1, G0, G0, G1, G3, G3, G2, G0]),
        7:  (18, [G0, G2, G3, G4, G3, G2, G2, G1, G1, G3, G3, G2, G0]),
        8:  (18, [G0, G2, G3, G4, G4, G3, G1, G2, G3, G3, G2, G1, G0]),
        9:  (18, [G0, G1, G2, G3, G4, G3, G3, G2, GW, G2, G1, G0]),
        10: (19, [G0, G1, G2, G2, G3, G3, G2, G2, G1, G1, G0]),
        11: (20, [G0, G0, G1, G2, G2, G2, G1, G1, G0]),
        12: (23, [G0, G0, G0, G0, G0]),
    }

    for y, (x_start, cols) in right_loop_rows.items():
        for i, c in enumerate(cols):
            put_px(img, x_start + i, y, c)

    # Cast shadow under right bow loop onto right plum bolt
    for sx in range(21, 28):
        put_px(img, sx, 13, P1)

    # 5c. Plump gathered center gold cloth knot (x = 13..18, y = 5..12)
    knot_rows = {
        5:  (14, [G0, G0, G0, G0]),
        6:  (13, [G0, G5, G6, G5, G4, G0]),
        7:  (13, [G0, G5, G5, G4, G3, G0]),
        8:  (13, [G0, G3, G2, G4, G2, G0]),
        9:  (13, [G0, G5, G4, GW, G3, G0]),
        10: (13, [G0, G4, G3, G3, G2, G0]),
        11: (13, [G0, G2, G2, G1, G1, G0]),
        12: (14, [G0, G0, G0, G0]),
    }
    for y, (x_start, cols) in knot_rows.items():
        for i, c in enumerate(cols):
            put_px(img, x_start + i, y, c)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-onion-dome-hamper", (32, 32), draw_onion_dome_hamper()),
        ("fa-market-melon-slice-rack", (32, 16), draw_melon_slice_rack()),
        ("fa-market-brocade-bow-bolts", (32, 32), draw_brocade_bow_bolts()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()