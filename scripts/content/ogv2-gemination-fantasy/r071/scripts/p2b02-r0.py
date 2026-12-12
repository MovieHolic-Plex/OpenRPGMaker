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


def put_px(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_iron_kettle_bails():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Soft grounded contact shadow beneath the oak block
    for x in range(2, 30):
        put_px(px, x, 30, ink[0] if 3 <= x <= 28 else pavement[0])
    put_px(px, 2, 29, pavement[0])
    put_px(px, 29, 29, pavement[0])
    put_px(px, 30, 29, pavement[0])

    # Oak block: 3/4 top-down top plane (y=19..23) and front face (y=24..29)
    # Back edge outline of oak block
    for x in range(2, 30):
        put_px(px, x, 18, wood[0])
    for y in range(19, 29):
        put_px(px, 1, y, wood[0])
        put_px(px, 30, y, wood[0])
    for x in range(2, 30):
        put_px(px, x, 29, wood[0])

    # Top plane fill with top-left lighting gradient and oak wood grain
    for y in range(19, 23):
        for x in range(2, 30):
            if x < 11:
                c = cedar[5] if y in (19, 21) else cedar[4]
            elif x < 21:
                c = cedar[4] if y != 20 else wood[6]
            else:
                c = wood[6] if y != 21 else wood[5]
            put_px(px, x, y, c)

    # Subtle oak top grain streaks
    for x in (5, 6, 13, 14, 15, 22, 23):
        put_px(px, x, 20, wood[4])
    for x in (8, 9, 16, 17, 25, 26):
        put_px(px, x, 22, wood[5])

    # Front top bevel edge (y=23) catching overhead top-left light
    for x in range(2, 30):
        if x < 14:
            put_px(px, x, 23, cedar[6])
        elif x < 23:
            put_px(px, x, 23, cedar[5])
        else:
            put_px(px, x, 23, wood[6])

    # Front vertical face of oak block (y=24..28)
    for y in range(24, 29):
        for x in range(2, 30):
            if y == 28:
                c = wood[2] if x < 18 else wood[1]
            elif x < 11:
                c = wood[4] if y < 27 else wood[3]
            elif x < 22:
                c = wood[3] if y < 27 else wood[2]
            else:
                c = wood[2] if y < 27 else wood[1]
            put_px(px, x, y, c)

    # Wood grain & small central oak knot on front face
    draw.line([(3, 25), (12, 25)], fill=wood[3])
    draw.line([(13, 26), (18, 26)], fill=wood[2])
    draw.line([(20, 25), (28, 25)], fill=wood[1])
    put_px(px, 15, 25, wood[1])
    put_px(px, 16, 25, wood[2])
    put_px(px, 15, 26, wood[4])

    # Three transverse slots cut across the oak block top plane
    for x in range(2, 30):
        put_px(px, x, 19, wood[0] if 2 <= x <= 29 else wood[0])
    for x in range(5, 27):
        put_px(px, x, 21, wood[1] if x in (5, 26) else wood[0])
    for x in range(9, 23):
        put_px(px, x, 22, wood[1] if x in (9, 22) else wood[0])
    # Slot rear-lip catchlights
    for x in range(13, 19):
        put_px(px, x, 20, cedar[5])

    # Build three graduated semicircular cauldron handles (bails)
    # Spec: (cx, cy, R_mid, x_left, x_right, y_slot)
    bails = [
        (15.5, 13.5, 12.5, 3, 28, 19),  # Outer / largest bail
        (15.5, 15.6, 8.5, 7, 24, 21),   # Middle / medium bail
        (15.5, 17.3, 4.5, 11, 20, 22),  # Inner / smallest bail
    ]

    for idx, (cx, cy, r_mid, xl, xr, y_slot) in enumerate(bails):
        core = set()
        # Semicircular arch centerline
        for y in range(0, int(math.ceil(cy)) + 1):
            for x in range(0, 32):
                dist = math.hypot(x - cx, y - cy)
                tol = 0.72 if (idx < 2 and y < cy - 2.5 and 12 <= x <= 19) else 0.60
                if abs(dist - r_mid) <= tol:
                    core.add((x, y))

        # Straight vertical legs down into the oak slot
        for y in range(int(math.floor(cy)), y_slot + 1):
            core.add((xl, y))
            core.add((xr, y))

        # Dilate by 4-neighbors to form a crisp 3-4px wrought-iron arch
        body = set(core)
        for (x, y) in list(core):
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < 32 and 0 <= ny <= y_slot:
                    body.add((nx, ny))

        # Render outline and top-left lit metallic volume
        for (x, y) in body:
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if ny <= y_slot and (nx, ny) not in body:
                    is_edge = True
                    break
            if is_edge and y < y_slot:
                put_px(px, x, y, steel[0])
            else:
                # Normal direction from arch center for top-left lighting
                nx_v = (x - cx) / max(1.0, r_mid)
                ny_v = (y - cy) / max(1.0, r_mid)
                light = -0.65 * nx_v - 0.75 * ny_v
                if (x, y - 1) not in body or light > 0.55:
                    c = steel[6] if x <= 17 else steel[5]
                elif light > 0.15:
                    c = steel[5]
                elif light > -0.25:
                    c = steel[4]
                else:
                    c = steel[3]
                put_px(px, x, y, c)

        # Central forged kettle-hook swell at top apex of each bail
        apex_y = int(round(cy - r_mid))
        put_px(px, 15, apex_y, steel[0])
        put_px(px, 16, apex_y, steel[0])
        put_px(px, 15, apex_y + 1, steel[6])
        put_px(px, 16, apex_y + 1, steel[5])

        # Slot channels leading forward to front edge & flattened hinge tabs
        for lx in (xl, xr):
            # Forward iron strap seated in transverse/notched slot on top plane
            for sy in range(y_slot, 23):
                put_px(px, lx - 1, sy, wood[0])
                put_px(px, lx, sy, steel[4] if lx < 16 else steel[3])
                put_px(px, lx + 1, sy, steel[0])

            # Flattened hinge tab protruding along front edge (3px wide, y=23..27)
            is_left_half = lx < 16
            # Top bend over the front edge bevel (y=23)
            put_px(px, lx - 1, 23, steel[0])
            put_px(px, lx, 23, steel[6] if is_left_half else steel[5])
            put_px(px, lx + 1, 23, steel[0])

            # Flattened rounded eyelet ear on front face (y=24..27)
            for ty in (24, 25, 26):
                put_px(px, lx - 1, ty, steel[5] if is_left_half else steel[4])
                put_px(px, lx, ty, steel[4] if is_left_half else steel[3])
                put_px(px, lx + 1, ty, steel[0])
            # Left dark border outline on wood next to tab where space permits
            if px[lx - 1, 24] != steel[0]:
                put_px(px, lx - 1, 24, steel[4] if is_left_half else steel[3])
            # Punched dark hinge rivet hole in center of flattened tab
            put_px(px, lx, 25, steel[0])
            put_px(px, lx - 1, 25, steel[5] if is_left_half else steel[4])
            put_px(px, lx, 26, steel[6] if is_left_half else steel[5])
            # Rounded bottom tip of hinge tab + subtle cast shadow on oak face
            put_px(px, lx - 1, 27, steel[0])
            put_px(px, lx, 27, steel[0])
            put_px(px, lx + 1, 27, wood[1])
            put_px(px, lx, 28, wood[1])

    return img


def draw_copper_bath_boiler_jacket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    orange = PAL["orange"]
    brick = PAL["brick"]
    rooftile = PAL["rooftile"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    cx = 15.5
    rx_out = 13.5
    ry_out = 4.5
    rx_in = 11.5
    ry_in = 3.4
    ty = 6.5
    wall_h = 19.0

    # Spread front opening spans x = 11..20; left front edge at x=10, right at x=21
    x_gap_l = 10
    x_gap_r = 21

    # 1. Ground contact shadow following the C-shaped standing bottom rim
    for x in range(1, 31):
        dx_n = max(-1.0, min(1.0, (x - cx) / rx_out))
        sin_t = math.sqrt(max(0.0, 1.0 - dx_n * dx_n))
        if x <= x_gap_l or x >= x_gap_r:
            y_bot = int(round(ty + wall_h + ry_out * sin_t))
            put_px(px, x, y_bot + 1, ink[0] if 2 <= x <= 29 else pavement[0])
            if 3 <= x <= x_gap_l or x_gap_r <= x <= 28:
                put_px(px, x, y_bot, ink[0])
        else:
            # Shadow directly beneath the recessed back bottom rim
            y_back_bot = int(round(ty + wall_h - ry_out * sin_t))
            put_px(px, x, y_back_bot + 1, ink[0])
            put_px(px, x, y_back_bot + 2, pavement[0])

    # 2. Dark hollow interior back wall (visible through top C-ellipse & front spread gap)
    for x in range(3, 29):
        dx_out = (x - cx) / rx_out
        if abs(dx_out) > 1.0:
            continue
        sin_out = math.sqrt(max(0.0, 1.0 - dx_out * dx_out))
        y_top_back = int(round(ty - ry_out * sin_out))
        y_bot_back = int(round(ty + wall_h - ry_out * sin_out))

        for y in range(y_top_back + 2, y_bot_back + 1):
            # Concave interior shading: shadowed behind left wing, warm dark copper reflection on right-center
            if x <= 11:
                c = darkwood[0]
            elif x <= 14:
                c = wood[0] if y < y_bot_back - 1 else darkwood[0]
            elif x <= 17:
                c = brick[0] if (x + y) % 5 != 0 else orange[0]
            elif x <= 20:
                c = orange[0] if y < 18 else brick[0]
                if x == 19 and 7 <= y <= 17:
                    c = brick[1]
            else:
                c = brick[0]

            # Subtle interior horizontal boiler seam band
            if y == y_top_back + 9 and 12 <= x <= 20:
                c = darkwood[0] if x < 16 else brick[0]
            put_px(px, x, y, c)

        # Recessed inner back bottom rim visible across the spread gap
        if x_gap_l < x < x_gap_r:
            put_px(px, x, y_bot_back - 1, brick[1] if x >= 15 else orange[0])
            put_px(px, x, y_bot_back, brick[0])

    # 3. Exterior curved left & right copper jacket flanks (standing on bottom rim)
    for x in range(2, 30):
        if x_gap_l < x < x_gap_r:
            continue
        dx_out = max(-1.0, min(1.0, (x - cx) / rx_out))
        sin_out = math.sqrt(max(0.0, 1.0 - dx_out * dx_out))
        # Front-half curve from side silhouette (x=2, 29) forward to spread edges (x=10, 21)
        y_top_f = int(round(ty + ry_out * sin_out))
        if x in (2, 29):
            y_top_f = int(round(ty))
        y_bot_f = int(round(ty + wall_h + ry_out * sin_out))

        for y in range(y_top_f, y_bot_f + 1):
            # Outer vertical outline & bottom outline in darkest copper ramp shade
            if x in (2, 29) or y == y_bot_f:
                put_px(px, x, y, brick[0])
                continue

            # Left wing (x=3..10): strongly lit from top-left
            if x <= x_gap_l:
                if x == 3:
                    c = orange[2]
                elif x == 4:
                    c = orange[4] if y < y_bot_f - 4 else orange[3]
                elif x in (5, 6):
                    c = orange[5] if y < y_top_f + 11 else orange[4]
                elif x in (7, 8):
                    c = orange[4] if y < y_top_f + 7 else orange[3]
                elif x == 9:
                    c = orange[3]
                else:  # x == 10: spread left cut edge
                    c = brick[0]
            # Right wing (x=21..28): curving away from top-left light, catchlight on cut inner lip
            else:
                if x == 21:  # spread right cut edge catches top-left light through the gap
                    c = orange[4] if y < y_bot_f - 3 else orange[3]
                elif x == 22:
                    c = orange[3] if y < y_top_f + 10 else orange[2]
                elif x in (23, 24):
                    c = orange[2]
                elif x in (25, 26):
                    c = orange[1]
                elif x == 27:
                    c = brick[2]
                else:  # x == 28
                    c = orange[0]

            # Horizontal hammered boiler belt crease midway up the copper jacket
            if y == y_top_f + 9 and x not in (10, 21):
                c = orange[2] if x < 10 else orange[0]
            elif y == y_top_f + 10 and x in (4, 5, 6, 22, 23):
                c = orange[5] if x < 10 else orange[3]

            put_px(px, x, y, c)

        # Dark interior edge separator right inside x=21 cut face
        if x == 21:
            for y in range(y_top_f + 1, y_bot_f):
                put_px(px, 20, y, darkwood[0])

    # 4. Flared / rolled standing bottom rim along both curved sides (protruding 1px at base)
    for x in list(range(1, x_gap_l + 1)) + list(range(x_gap_r, 31)):
        cx_clamped = max(2, min(29, x))
        dx_out = max(-1.0, min(1.0, (cx_clamped - cx) / rx_out))
        sin_out = math.sqrt(max(0.0, 1.0 - dx_out * dx_out))
        y_bot_f = int(round(ty + wall_h + ry_out * sin_out))

        if x in (1, 30):
            put_px(px, x, y_bot_f - 2, brick[0])
            put_px(px, x, y_bot_f - 1, orange[2] if x == 1 else orange[0])
            put_px(px, x, y_bot_f, brick[0])
        elif x in (x_gap_l, x_gap_r):
            put_px(px, x, y_bot_f - 2, brick[0] if x == x_gap_l else orange[4])
            put_px(px, x, y_bot_f - 1, brick[0] if x == x_gap_l else orange[3])
            put_px(px, x, y_bot_f, brick[0])
        else:
            # Embossed bottom rim crease, bright copper roll, and dark bottom outline
            put_px(px, x, y_bot_f - 3, orange[1] if x < 16 else brick[0])
            if x < 16:
                rim_hi = orange[5] if 4 <= x <= 7 else orange[4]
                rim_mid = orange[3]
            else:
                rim_hi = orange[3] if x <= 24 else orange[2]
                rim_mid = orange[1] if x <= 25 else orange[0]
            put_px(px, x, y_bot_f - 2, rim_hi)
            put_px(px, x, y_bot_f - 1, rim_mid)
            put_px(px, x, y_bot_f, brick[0])

    # 5. Top C-shaped rolled copper rim (2-3px wide in 3/4 top-down perspective)
    rim_mask = set()
    for y in range(1, 13):
        for x in range(2, 30):
            # Exclude open front arc between spread edges
            if y > ty and x_gap_l < x < x_gap_r:
                continue
            d_out = ((x - cx) / rx_out) ** 2 + ((y - ty) / ry_out) ** 2
            d_in = ((x - cx) / rx_in) ** 2 + ((y - ty) / ry_in) ** 2
            if d_out <= 1.08 and d_in >= 0.86:
                rim_mask.add((x, y))

    for (x, y) in rim_mask:
        is_outer_or_inner_border = False
        for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in rim_mask:
                # Top silhouette, inner hollow rim edge, or spread gap ends get crisp outline
                if ny < y or (ny > y and y < ty) or (x_gap_l < nx < x_gap_r) or nx < 2 or nx > 29:
                    is_outer_or_inner_border = True
        if is_outer_or_inner_border:
            put_px(px, x, y, brick[0])
        else:
            # Bright top-left lit rolled copper lip
            if x < 14:
                c = orange[5] if y <= 7 else orange[4]
            elif x < 22:
                c = orange[4] if y <= 4 else orange[3]
            else:
                c = orange[3] if y <= 6 else rooftile[4]
            put_px(px, x, y, c)

    # Highlight tips where spread front edges meet top rolled rim
    put_px(px, x_gap_l - 1, 10, orange[5])
    put_px(px, x_gap_r, 10, orange[5])

    # 6. Two vertical rows of large 2x2 rivet holes flanking the spread front edges
    hole_rows_y = (12, 16, 20, 24)
    for hy in hole_rows_y:
        # Left row at x=7..8
        for dx in (0, 1):
            for dy in (0, 1):
                put_px(px, 7 + dx, hy + dy, darkwood[0] if (dx == 0 and dy == 0) else brick[0])
        put_px(px, 6, hy, orange[2])
        put_px(px, 7, hy - 1, orange[2])
        put_px(px, 8, hy + 2, orange[5])
        put_px(px, 9, hy + 1, orange[5])

        # Right row at x=23..24
        for dx in (0, 1):
            for dy in (0, 1):
                put_px(px, 23 + dx, hy + dy, darkwood[0] if (dx == 0 and dy == 0) else brick[0])
        put_px(px, 23, hy - 1, orange[0])
        put_px(px, 25, hy + 1, orange[0])
        put_px(px, 22, hy + 1, orange[4])
        put_px(px, 23, hy + 2, orange[3])

    return img


def v_add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def v_mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def v_norm(a):
    l = math.sqrt(max(1e-12, v_dot(a, a)))
    return (a[0] / l, a[1] / l, a[2] / l)


def draw_giants_bell_shaped_weight():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    yellow = PAL["yellow"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 3/4 top-down orthographic camera looking down at 35 degrees
    pitch = math.radians(35.0)
    cp, sp = math.cos(pitch), math.sin(pitch)
    r_cam = (1.0, 0.0, 0.0)
    v_down = (0.0, -cp, sp)
    d_cam = (0.0, -sp, -cp)  # From camera into scene
    view_dir = (0.0, sp, cp)  # From surface to camera

    # Giant top resting on its side on floor Y = 0:
    # Broad shoulder rim (s=0, R=10.8) and conical point (s=20.2, R=0.42) both touch Y = 0
    r_max = 10.8
    r_tip = 0.42
    s_tip = 20.2
    k_slope = (r_max - r_tip) / s_tip
    u_y = -k_slope / math.sqrt(1.0 + k_slope * k_slope)
    u_horiz = math.sqrt(1.0 - u_y * u_y)

    # Rotate 21 deg so stubby brass spindle & stepped shoulder face front-left, cone points right
    az = math.radians(21.0)
    u_axis = (u_horiz * math.cos(az), u_y, -u_horiz * math.sin(az))
    o_axis = (0.0, r_max * u_horiz, 0.0)

    ox, oy = 11.1, 23.9

    # Analytical rotational primitives:
    # Frustums: (s1, s2, r1, r2, material, part_id)
    frustums = [
        (-7.7, -7.0, 1.8, 2.6, "brass", "brass_knob"),
        (-7.0, -5.8, 2.6, 2.6, "brass", "brass_knob"),
        (-5.8, -5.2, 2.6, 2.1, "brass", "brass_shaft"),
        (-5.2, -3.5, 2.1, 2.1, "brass", "brass_shaft"),
        (-3.5, -1.8, 5.2, 5.4, "iron", "step1_rim"),
        (-1.8, -0.1, 8.1, 8.3, "iron", "step2_rim"),
        (-0.1, 2.2, 10.8, 10.6, "iron", "bell_body"),
        (2.2, 4.6, 10.6, 9.1, "iron", "bell_body"),
        (4.6, 7.0, 9.1, 6.5, "iron", "bell_body"),
        (7.0, 9.2, 6.5, 5.1, "iron", "bell_body"),
        (9.2, 10.1, 5.4, 5.2, "iron", "bell_collar"),
        (10.1, s_tip, 4.6, r_tip, "steel", "cone"),
    ]

    # Annular step / cap disks: (s_disk, r_in, r_out, sign_u, material, part_id)
    disks = [
        (-7.7, 0.0, 1.8, -1.0, "brass", "brass_cap"),
        (-3.5, 2.1, 5.2, -1.0, "iron", "step1_face"),
        (-1.8, 5.4, 8.1, -1.0, "iron", "step2_face"),
        (-0.1, 8.3, 10.8, -1.0, "iron", "step3_face"),
        (9.2, 5.1, 5.4, -1.0, "iron", "bell_collar"),
        (10.1, 4.6, 5.2, 1.0, "iron", "bell_end"),
        (s_tip, 0.0, r_tip, 1.0, "steel", "cone"),
    ]

    ds = v_dot(d_cam, u_axis)
    b_vec = v_sub(d_cam, v_mul(u_axis, ds))
    bb = v_dot(b_vec, b_vec)

    hits = [[None for _ in range(32)] for _ in range(32)]

    for py in range(32):
        for px_i in range(32):
            p0 = v_add(
                v_add(v_mul(r_cam, px_i - ox), v_mul(v_down, py - oy)),
                v_mul(d_cam, -50.0),
            )
            w0 = v_sub(p0, o_axis)
            s0 = v_dot(w0, u_axis)
            a_vec = v_sub(w0, v_mul(u_axis, s0))
            ab = v_dot(a_vec, b_vec)
            aa = v_dot(a_vec, a_vec)

            best = None

            # Intersect disks
            if abs(ds) > 1e-7:
                for (s_d, r_in, r_out, sign_u, mat, pid) in disks:
                    t = (s_d - s0) / ds
                    if best is not None and t >= best[0]:
                        continue
                    v_p = v_add(a_vec, v_mul(b_vec, t))
                    r2 = v_dot(v_p, v_p)
                    if r_in * r_in - 1e-5 <= r2 <= r_out * r_out + 1e-5:
                        nrm = v_mul(u_axis, sign_u)
                        best = (t, mat, pid, s_d, nrm)

            # Intersect frustums
            for (s1, s2, r1, r2, mat, pid) in frustums:
                m = (r2 - r1) / (s2 - s1)
                c0 = r1 - m * s1 + m * s0
                c1 = m * ds
                qa = bb - c1 * c1
                qb = 2.0 * (ab - c0 * c1)
                qc = aa - c0 * c0

                roots = []
                if abs(qa) < 1e-8:
                    if abs(qb) > 1e-8:
                        roots.append(-qc / qb)
                else:
                    disc = qb * qb - 4.0 * qa * qc
                    if disc >= 0.0:
                        sq = math.sqrt(disc)
                        roots.append((-qb - sq) / (2.0 * qa))
                        roots.append((-qb + sq) / (2.0 * qa))

                for t in roots:
                    if best is not None and t >= best[0]:
                        continue
                    s_val = s0 + t * ds
                    if s1 - 1e-5 <= s_val <= s2 + 1e-5:
                        rad = c0 + t * c1
                        if rad >= -1e-5:
                            e_r = v_norm(v_add(a_vec, v_mul(b_vec, t)))
                            nrm = v_norm(v_sub(e_r, v_mul(u_axis, m)))
                            best = (t, mat, pid, s_val, nrm)

            hits[py][px_i] = best

    # Top-left directional key light
    light_dir = v_norm((-0.55, 0.72, 0.42))
    half_dir = v_norm(v_add(light_dir, view_dir))

    # Floor contact footprint points for grounded contact shadow on Y = 0
    f0_x, f0_z = 0.4, 0.7
    f1_x = s_tip * u_axis[0] + 0.4
    f1_z = s_tip * u_axis[2] + 0.5
    fdx, fdz = f1_x - f0_x, f1_z - f0_z
    flen2 = fdx * fdx + fdz * fdz

    # Render contact shadow on background pixels where ray hits Y = 0 beneath the resting top
    for py in range(32):
        for px_i in range(32):
            if hits[py][px_i] is not None:
                continue
            p0 = v_add(
                v_add(v_mul(r_cam, px_i - ox), v_mul(v_down, py - oy)),
                v_mul(d_cam, -50.0),
            )
            if abs(d_cam[1]) > 1e-6:
                t_fl = -p0[1] / d_cam[1]
                pf = v_add(p0, v_mul(d_cam, t_fl))
                xf, zf = pf[0], pf[2]
                u_proj = ((xf - f0_x) * fdx + (zf - f0_z) * fdz) / flen2
                u_clamped = max(-0.08, min(1.02, u_proj))
                cx_s = f0_x + u_clamped * fdx
                cz_s = f0_z + u_clamped * fdz
                # Broad shadow pad under bell rim tapering neatly to conical tip
                if u_clamped < 0.25:
                    w_allow = 4.6 - 4.0 * max(0.0, u_clamped)
                else:
                    w_allow = max(0.85, 3.6 * (1.04 - u_clamped))
                dist_f = math.hypot((xf - cx_s) * 0.85, (zf - cz_s) * 1.15)
                if dist_f <= w_allow:
                    # Keep contact shadow tucked near object base
                    near_body = False
                    for ny in range(max(0, py - 3), min(32, py + 2)):
                        for nx in range(max(0, px_i - 2), min(32, px_i + 2)):
                            if hits[ny][nx] is not None:
                                near_body = True
                                break
                        if near_body:
                            break
                    if near_body:
                        c_sh = ink[0] if dist_f <= w_allow * 0.72 else pavement[0]
                        put_px(px, px_i, py, c_sh)

    # Render material-locked outlines, crisp stepped shoulder edges, and 3D shading
    bayer2 = ((0, 2), (3, 1))
    for py in range(32):
        for px_i in range(32):
            h = hits[py][px_i]
            if h is None:
                continue
            t, mat, pid, s_val, nrm = h

            # 1. Material-specific outer silhouette outline (darkest shade of its own ramp)
            is_silhouette = False
            occluded_crevice = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = px_i + dx, py + dy
                if not (0 <= nx < 32 and 0 <= ny < 32) or hits[ny][nx] is None:
                    is_silhouette = True
                    break
                nh = hits[ny][nx]
                # Recessed step crevice where a closer step/spindle overlaps a farther face
                if nh[2] != pid and (t - nh[0]) > 0.75:
                    occluded_crevice = True

            if is_silhouette:
                if mat == "brass":
                    put_px(px, px_i, py, yellow[0])
                elif mat == "iron":
                    put_px(px, px_i, py, kuro[0])
                else:
                    put_px(px, px_i, py, steel[0])
                continue

            ndotl = v_dot(nrm, light_dir)
            spec = max(0.0, v_dot(nrm, half_dir))
            dith = (bayer2[py & 1][px_i & 1] - 1.5) * 0.045

            if mat == "brass":
                # Stubby turned brass spindle
                val = ndotl + 0.35 * (spec ** 6) + dith
                if occluded_crevice:
                    c = yellow[1]
                elif val > 0.78:
                    c = yellow[5]
                elif val > 0.50:
                    c = yellow[4]
                elif val > 0.18:
                    c = yellow[3]
                elif val > -0.15:
                    c = yellow[2]
                else:
                    c = yellow[1]
                put_px(px, px_i, py, c)

            elif mat == "iron":
                # Broad stepped shoulder & heavy bell-shaped cast-iron body
                is_step_face = pid.endswith("_face")
                # Crisp bright bevel highlight right along each stepped shoulder corner
                on_step_corner = (
                    (pid == "step1_rim" and s_val < -3.05)
                    or (pid == "step2_rim" and s_val < -1.35)
                    or (pid == "bell_body" and s_val < 0.45)
                    or pid == "bell_collar"
                )
                val = ndotl + (0.12 if on_step_corner and ndotl > 0.0 else 0.0) + dith

                if occluded_crevice:
                    c = kuro[0] if is_step_face else kuro[1]
                elif is_step_face:
                    # Concentric elliptical step faces angled toward front-left
                    if val > 0.55:
                        c = kuro[5]
                    elif val > 0.30:
                        c = kuro[4]
                    elif val > 0.05:
                        c = kuro[3]
                    else:
                        c = kuro[2]
                else:
                    if on_step_corner and val > 0.62:
                        c = kuro[6]
                    elif val > 0.68:
                        c = kuro[5]
                    elif val > 0.38:
                        c = kuro[4]
                    elif val > 0.08:
                        c = kuro[3]
                    elif val > -0.25:
                        c = kuro[2]
                    else:
                        c = kuro[1]
                put_px(px, px_i, py, c)

            else:
                # Polished conical steel point: sharp longitudinal gleam & high-contrast sheen
                val = ndotl + 0.55 * (spec ** 8)
                if occluded_crevice:
                    c = steel[1]
                elif val > 0.96:
                    c = coolwhite[4]
                elif val > 0.72:
                    c = steel[6]
                elif val > 0.44:
                    c = steel[5]
                elif val > 0.14:
                    c = steel[4]
                elif val > -0.22:
                    c = steel[2]
                else:
                    # Slight subtle ground bounce on bottom-most shadow ridge
                    c = steel[3] if nrm[1] < -0.75 else steel[1]
                put_px(px, px_i, py, c)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-iron-kettle-bails": draw_iron_kettle_bails(),
        "fa-copper-bath-boiler-jacket": draw_copper_bath_boiler_jacket(),
        "fa-giants-bell-shaped-weight": draw_giants_bell_shaped_weight(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()