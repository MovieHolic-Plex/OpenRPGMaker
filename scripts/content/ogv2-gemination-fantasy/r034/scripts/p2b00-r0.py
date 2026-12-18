import sys
import os
import math
import random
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for shades in PAL.values() for (r, g, b, _) in shades}


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: forbidden RGB {(r,g,b)} at ({x},{y})")


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def draw_line_pixels(px, w, h, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        put(px, w, h, x, y, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def draw_pouf():
    """
    fa-oasis-pouf: 32x16 px.
    Squat ochre leather pouf with eight wedge-shaped panels meeting at its sunken top
    and a broad turquoise seam around its bulging side.
    """
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ochre = PAL["orange"]   # 0..5: warm ochre leather
    yellow = PAL["yellow"]  # 0..5: bright golden ochre accents
    teal = PAL["teal"]      # 0..5: broad turquoise seam
    shadow_c = PAL["ink"][0]
    shadow_m = PAL["pavement"][0]

    cx, cy_top = 15.5, 4.5

    # 1. Soft opaque contact shadow at bottom (y=12..15)
    for y in range(11, 16):
        for x in range(1, 31):
            dx = (x - cx) / 14.5
            dy = (y - 13.0) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(px, w, h, x, y, shadow_c if d < 0.72 else shadow_m)

    # 2. Pouf body silhouette: squat bulging cylinder-cushion
    # Top oval center around (15.5, 4.8), rx=12.5, ry=4.2
    # Bulging side down to y=13.5, widest at y=8..9 (rx=14.2)
    inside = set()
    material = {}  # (x,y) -> 'leather' or 'teal'

    for y in range(0, 15):
        if y <= 5:
            # Upper dome / top edge transition
            rx = 12.2 + (y - 4.0) * 0.55 if y >= 4 else 12.6
            cy_slice = 4.8
            # Check top ellipse inclusion or upper bulge
            for x in range(1, 31):
                dx = (x - cx)
                # Top ellipse check
                d_top = (dx / 12.4) ** 2 + ((y - 4.7) / 4.1) ** 2
                if d_top <= 1.0:
                    inside.add((x, y))
        if 4 <= y <= 14:
            # Side bulge profile
            # Vertical t from y=4 (top rim) to y=13.5 (base)
            t = (y - 4.5) / 9.0
            if 0.0 <= t <= 1.0:
                bulge = math.sin(t * math.pi) * 2.1
                rx_side = 12.2 + bulge - (t ** 2) * 1.4
                # Bottom curve: pull up ends so bottom is rounded oval
                for x in range(1, 31):
                    dx = abs(x - cx)
                    if dx <= rx_side:
                        # Curved bottom cutoff
                        y_bot = 11.4 + 2.5 * math.sqrt(max(0.0, 1.0 - (dx / 13.6) ** 2))
                        if y <= y_bot:
                            inside.add((x, y))

    # Determine turquoise band along bulging side (following 3/4 curvature)
    for (x, y) in inside:
        dx = x - cx
        # Curve follows ellipse parallel to rim/bottom
        curve_y = 7.4 + 2.3 * math.sqrt(max(0.0, 1.0 - min(1.0, (dx / 14.2) ** 2)))
        # Ensure it's strictly on the front/side face below top plane
        d_top_inner = (dx / 11.4) ** 2 + ((y - 4.5) / 3.4) ** 2
        if d_top_inner > 0.88 and abs(y - curve_y) <= 1.25:
            material[(x, y)] = "teal"
        else:
            material[(x, y)] = "leather"

    # 3. Shade top plane (8 wedge-shaped panels + sunken center button) and bulging side
    btn_cx, btn_cy = 15.5, 4.8  # Sunken center

    for (x, y) in inside:
        mat = material[(x, y)]
        dx = x - cx
        # Check if on top plane
        d_top = (dx / 11.8) ** 2 + ((y - 4.6) / 3.6) ** 2

        if mat == "teal":
            # Broad turquoise piped/embroidered seam around bulging side
            nx = dx / 14.0
            curve_y = 7.4 + 2.3 * math.sqrt(max(0.0, 1.0 - min(1.0, (dx / 14.2) ** 2)))
            band_dy = y - curve_y  # -1.2 .. +1.2
            # Top-left lighting across cylinder + piping roundness
            light = -nx * 0.65 - band_dy * 0.35
            # Decorative stitch texture alternating every 2px
            stitch = ((x + int(round(curve_y))) % 3 == 0) and abs(band_dy) < 0.65
            if light > 0.38:
                col = teal[5] if stitch else teal[4]
            elif light > 0.05:
                col = teal[4] if stitch else teal[3]
            elif light > -0.32:
                col = teal[2] if not stitch else teal[3]
            else:
                col = teal[1]
            put(px, w, h, x, y, col)
        else:
            if d_top <= 1.0 and y <= 7.8:
                # Top plane: 8 wedge panels radiating from sunken center (btn_cx, btn_cy)
                vx = x - btn_cx
                vy = (y - btn_cy) * 2.7  # Unsquash 3/4 perspective for even 8 wedges
                dist = math.hypot(vx, vy)
                ang = math.atan2(vy, vx)  # -pi..pi

                # 8 seams at multiples of pi/4 (offset slightly by pi/8 or aligned)
                # Align seams at 0, 45, 90, 135, 180, -135, -90, -45 degrees
                wedge_idx = int(math.floor(((ang + math.pi) / (math.pi / 4.0)))) % 8
                # Distance to nearest seam line
                seam_ang = round(ang / (math.pi / 4.0)) * (math.pi / 4.0)
                perp_dist = abs(math.sin(ang - seam_ang)) * dist

                if dist <= 1.55:
                    # Sunken center tuft / button
                    if x <= 15 and y <= 4:
                        col = ochre[1]  # Shadow inside depression top-left
                    elif x >= 16 and y >= 5:
                        col = ochre[3]  # Opposite lip catchlight
                    else:
                        col = ochre[0]
                elif dist <= 2.6:
                    # Sunken bowl slope around tuft
                    slope_light = (vx * 0.5 + vy * 0.5) / max(1.0, dist)
                    col = ochre[2] if slope_light < 0 else ochre[3]
                elif perp_dist < 0.72 and dist > 2.2:
                    # Creased seam between the 8 leather wedges
                    col = ochre[1] if (vx < 0 and vy < 0) else ochre[2]
                else:
                    # Puffed wedge cushion lighting: each wedge slightly domed + global top-left light
                    # Wedge center angle
                    w_ang = (wedge_idx * (math.pi / 4.0)) - math.pi + (math.pi / 8.0)
                    # Global light from top-left (-0.7, -0.7)
                    g_light = -(vx / 12.0) * 0.55 - (vy / 10.0) * 0.55
                    # Local puff dome peak near mid-radius of wedge
                    puff = 0.25 * (1.0 - abs(dist - 6.5) / 5.5)
                    # Alternate slight tonal richness per wedge so 8 panels read clearly
                    alt = 0.08 if (wedge_idx % 2 == 0) else -0.06
                    val = g_light + puff + alt
                    if val > 0.42:
                        col = yellow[4]
                    elif val > 0.16:
                        col = ochre[4]
                    elif val > -0.14:
                        col = ochre[3]
                    else:
                        col = ochre[2]
                put(px, w, h, x, y, col)
            else:
                # Front/side leather above and below the turquoise seam
                nx = dx / 14.0
                curve_y = 7.4 + 2.3 * math.sqrt(max(0.0, 1.0 - min(1.0, (dx / 14.2) ** 2)))
                above_seam = y < curve_y
                light = -nx * 0.65 + (0.22 if above_seam else -0.28)
                # Subtle vertical gather creases matching the 8 top wedges onto the upper bulge
                crease = False
                if above_seam and int(round(abs(dx))) in (0, 6, 11):
                    crease = True
                if crease:
                    col = ochre[2] if light > 0 else ochre[1]
                else:
                    if light > 0.35:
                        col = yellow[4]
                    elif light > 0.06:
                        col = ochre[4]
                    elif light > -0.25:
                        col = ochre[3]
                    elif light > -0.52:
                        col = ochre[2]
                    else:
                        col = ochre[1]
                put(px, w, h, x, y, col)

    # 4. Material-matched outlines (never black box, darkest shade of each material ramp)
    for (x, y) in list(inside):
        is_edge = False
        for nx_off, ny_off in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + nx_off, y + ny_off) not in inside:
                is_edge = True
                break
        if is_edge:
            mat = material[(x, y)]
            if mat == "teal":
                # Darkest teal outline
                put(px, w, h, x, y, teal[0])
            else:
                # Top-left outer edge slightly lighter dark shade or darkest ochre[0]
                if y <= 3 and x < 16:
                    put(px, w, h, x, y, ochre[1] if y == 1 and 11 <= x <= 14 else ochre[0])
                else:
                    put(px, w, h, x, y, ochre[0])
                # Force outer silhouette to darkest ramp shade ochre[0] per Art Rule 2
                put(px, w, h, x, y, ochre[0])

    # Crisp radial wedge stitch highlights & dark seam definitions on top so 8 wedges are unmistakable
    spoke_targets = [
        (26, 5),   # E
        (23, 7),   # SE
        (16, 8),   # S
        (8, 7),    # SW
        (5, 5),    # W
        (8, 2),    # NW
        (16, 1),   # N
        (23, 2),   # NE
    ]
    for idx, (tx, ty) in enumerate(spoke_targets):
        # Draw subtle 1px seam rays from center (15..16, 4..5) outward, stopping inside outline
        steps = max(abs(tx - 16), abs(ty - 5))
        for s in range(1, steps):
            sx = int(round(15.5 + (tx - 15.5) * (s / steps)))
            sy = int(round(4.7 + (ty - 4.7) * (s / steps)))
            if (sx, sy) in inside and material.get((sx, sy)) == "leather":
                # Do not overwrite outer silhouette outline
                is_outer = any((sx + dx0, sy + dy0) not in inside for dx0, dy0 in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if not is_outer:
                    seam_col = ochre[1] if (sy >= 5 or sx >= 16) else ochre[2]
                    put(px, w, h, sx, sy, seam_col)

    # Center button sunken pit (2x2 dark core with catchlight)
    put(px, w, h, 15, 4, ochre[0])
    put(px, w, h, 16, 4, ochre[1])
    put(px, w, h, 15, 5, ochre[1])
    put(px, w, h, 16, 5, ochre[3])

    # Small highlight puffs on top-left wedges
    for hx, hy in ((11, 3), (12, 3), (13, 2), (14, 2), (9, 4), (10, 4), (18, 2), (12, 5)):
        if (hx, hy) in inside:
            put(px, w, h, hx, hy, yellow[5] if (hx < 13 and hy <= 3) else yellow[4])

    # Turquoise seam border crisp dark line below and highlight pip on left curve
    for x in range(3, 29):
        for y in range(6, 12):
            if material.get((x, y)) == "teal":
                is_outer = any((x + dx0, y + dy0) not in inside for dx0, dy0 in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if is_outer:
                    put(px, w, h, x, y, teal[0])
    for hx, hy in ((6, 8), (8, 9), (10, 9), (12, 9)):
        if material.get((hx, hy)) == "teal":
            put(px, w, h, hx, hy, teal[5])

    return img


def draw_ibis_statue():
    """
    fa-sandstone-ibis-statue: 32x48 px.
    A sandstone ibis statue stands on a rectangular plinth, its long downcurved bill
    clear of its breast and its folded wing picked out in blue.
    """
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Materials:
    # Sandstone ramp: cedar / cream blend using cedar[0..6] + cream[4..6] for warm desert sandstone
    # We keep outlines strictly cedar[0] (or floorwood[0]/cha[0]) for sandstone and blue[0]/teal[0] for painted blue wing
    sand = [
        PAL["cha"][0],     # 0: darkest outline (#24142a)
        PAL["cedar"][1],   # 1: deep crevice shadow (#5a3b38)
        PAL["cedar"][2],   # 2: dark shadow (#7a543e)
        PAL["cedar"][3],   # 3: mid shadow (#9a7048)
        PAL["cedar"][4],   # 4: base warm sandstone (#b88e5c)
        PAL["cedar"][5],   # 5: lit sandstone (#d2ac78)
        PAL["cream"][4],   # 6: top plane / bright highlight (#e4d6a8)
        PAL["cream"][5],   # 7: specular edge (#f2e8c4)
    ]
    lapis = [
        PAL["blue"][0],    # 0: dark blue outline (#101a40)
        PAL["blue"][1],    # 1: deep shadow (#1c3068)
        PAL["blue"][2],    # 2: mid-dark blue (#2c4c90)
        PAL["blue"][3],    # 3: rich lapis blue (#4470b0)
        PAL["blue"][4],    # 4: lit blue feather (#6c98cc)
        PAL["blue"][5],    # 5: highlight feather edge (#a0c0e0)
    ]
    turq_accent = PAL["glass"][4]  # Subtle faience sheen on wing coverts

    shadow_dark = PAL["ink"][0]
    shadow_mid = PAL["pavement"][0]

    # 1. Contact shadow under rectangular plinth (y=43..47, x=2..29)
    for y in range(42, 47):
        for x in range(2, 30):
            if 3 <= x <= 28 and 43 <= y <= 46:
                if (x in (3, 28) and y in (43, 46)):
                    put(px, w, h, x, y, shadow_mid)
                else:
                    put(px, w, h, x, y, shadow_dark)
            elif 2 <= x <= 29 and 44 <= y <= 45:
                put(px, w, h, x, y, shadow_mid)

    # 2. Rectangular sandstone plinth in strict 3/4 top-down view
    # Facing forward with clear top plane (y=32..37) and front tiered pedestal face (y=38..45)
    # Upper tier top plane: x=5..26, y=32..37 (6px tall top plane!)
    # Front molding lip: y=38
    # Main front carved block: x=5..26, y=39..42
    # Wider base footing: x=4..27, y=42..45 (with tiny 1px top ledge at y=42)

    # Base footing block (x=4..27, y=41..45)
    for y in range(41, 46):
        for x in range(4, 28):
            if y == 41 or y == 45 or x == 4 or x == 27:
                put(px, w, h, x, y, sand[0])
            elif y == 42:
                # Top step ledge of base footing
                put(px, w, h, x, y, sand[6] if x < 20 else sand[5])
            elif y == 43:
                put(px, w, h, x, y, sand[4] if x < 18 else sand[3])
            else:  # y == 44
                put(px, w, h, x, y, sand[2] if x < 16 else sand[1])

    # Main plinth block: top plane y=32..37, front face y=38..42, x=5..26
    for y in range(32, 43):
        for x in range(5, 27):
            if x == 5 or x == 26 or y == 32 or y == 42:
                put(px, w, h, x, y, sand[0])
            elif 33 <= y <= 37:
                # Visible 3/4 top plane of plinth
                # Light from top-left, slight contact shadow under ibis feet around center
                col = sand[6] if (x + y < 54) else sand[5]
                if y == 33 and x < 23:
                    col = sand[7]
                if x == 25:
                    col = sand[4]
                put(px, w, h, x, y, col)
            elif y == 38:
                # Crisp front bevel / cornice edge between top plane and front face
                put(px, w, h, x, y, sand[7] if x < 17 else sand[6])
            else:
                # Front face (y=39..41) with recessed cartouche/panel detail
                if 8 <= x <= 23 and 39 <= y <= 41:
                    if y == 39:
                        col = sand[2]  # recessed top inner shadow
                    elif x == 8:
                        col = sand[2]  # recessed left inner shadow
                    elif x == 23 or y == 41:
                        col = sand[4]  # recessed bottom-right bounce edge
                    else:
                        # Carved hieroglyphic sun-and-reed relief ticks inside panel
                        if y == 40 and x in (11, 13, 15, 16, 18, 20):
                            col = sand[5]
                        else:
                            col = sand[3]
                else:
                    col = sand[4] if x < 16 else sand[2]
                put(px, w, h, x, y, col)

    # Contact shadow of feet/claws on the plinth top plane (around x=13..21, y=35..36)
    for sx in range(12, 22):
        put(px, w, h, sx, 36, sand[3])
    for sx in range(13, 21):
        put(px, w, h, sx, 35, sand[4])

    # 3. Sandstone Ibis Statue standing in proud left-facing 3/4 profile on plinth!
    # Why left-facing 3/4?
    # - Bill curves out and down to the left (x=2..10, y=6..18), completely CLEAR of the breast (x=11..15, y=15..25) with open transparent air at x=6..10, y=10..20!
    # - Top of head, back of neck, broad back plane, and upper wing ridge clearly show the 3/4 top plane lit from top-left!
    # - Folded wing sits prominently across the side/back (x=14..27, y=15..29) picked out in rich lapis blue feathers!
    # - Sturdy carved legs (x=14..20, y=27..35) stand firmly on the plinth top plane (y=35..36).

    statue_mask = {}  # (x, y) -> 'sand' or 'blue'

    def add_disc(cx0, cy0, rx0, ry0, mat):
        x_min = int(math.floor(cx0 - rx0 - 1))
        x_max = int(math.ceil(cx0 + rx0 + 1))
        y_min = int(math.floor(cy0 - ry0 - 1))
        y_max = int(math.ceil(cy0 + ry0 + 1))
        for yy in range(max(0, y_min), min(h, y_max + 1)):
            for xx in range(max(0, x_min), min(w, x_max + 1)):
                if ((xx - cx0) / rx0) ** 2 + ((yy - cy0) / ry0) ** 2 <= 1.0:
                    statue_mask[(xx, yy)] = mat

    # Legs & carved stone support strut (sturdy stone statue legs, slightly staggered in 3/4 depth)
    # Far/left leg (slightly higher on plinth top plane: foot at x=12..16, y=34..35)
    for yy in range(26, 35):
        statue_mask[(14, yy)] = "sand"
        statue_mask[(15, yy)] = "sand"
    for xx in range(11, 16):
        statue_mask[(xx, 34)] = "sand"

    # Near/right leg (slightly lower on plinth top plane: foot at x=16..21, y=35..36)
    for yy in range(26, 36):
        statue_mask[(18, yy)] = "sand"
        statue_mask[(19, yy)] = "sand"
    for xx in range(15, 21):
        statue_mask[(xx, 35)] = "sand"
    # Thigh joints
    add_disc(15.0, 26.0, 2.0, 2.2, "sand")
    add_disc(18.8, 26.5, 2.2, 2.4, "sand")

    # Plump sculpted ibis body & breast (angled 3/4 top-down: breast at x=11..16, y=16..25; rump/tail to x=27, y=26..30)
    for t_i in range(25):
        t = t_i / 24.0
        bx = 13.8 + t * 10.5
        by = 19.2 + t * 6.2
        rx = 3.6 + math.sin(t * math.pi) * 2.4
        ry = 3.5 + math.sin(t * math.pi) * 2.0
        add_disc(bx, by, rx, ry, "sand")

    # Broad 3/4 top back plane above wing
    add_disc(17.5, 17.0, 4.8, 2.6, "sand")
    # Tail tip extending past wing at lower right
    add_disc(26.2, 27.5, 2.5, 1.8, "sand")
    statue_mask[(28, 28)] = "sand"
    statue_mask[(28, 29)] = "sand"
    statue_mask[(27, 29)] = "sand"

    # Upright S-curved neck rising from breast/shoulders (x=13..16, y=16) up to head (x=12..15, y=5..8)
    neck_pts = [
        (14.5, 16.5, 2.8, 2.2),
        (14.6, 14.5, 2.4, 2.0),
        (14.8, 12.5, 2.2, 1.8),
        (14.6, 10.5, 2.1, 1.8),
        (14.0, 8.5, 2.1, 1.8),
        (13.2, 6.8, 2.4, 2.0),
    ]
    for ncx, ncy, nrx, nry in neck_pts:
        add_disc(ncx, ncy, nrx, nry, "sand")

    # Sculpted ibis head (crown at y=3..4, x=10..15)
    add_disc(12.2, 5.4, 3.1, 2.3, "sand")
    add_disc(11.0, 5.6, 2.2, 1.8, "sand")

    # Long downcurved ibis bill extending FAR left & curving downward, completely clear of breast!
    # Breast leftmost edge is around x=10..11 at y=16..23.
    # Bill arcs from x=9, y=5.5 out to x=3, y=12..16! Gap of 6-8 transparent pixels between bill and breast!
    bill_curve = [
        (9.5, 5.6, 1.3),
        (8.2, 6.0, 1.25),
        (7.0, 6.6, 1.15),
        (5.9, 7.5, 1.1),
        (4.9, 8.6, 1.0),
        (4.1, 9.8, 0.95),
        (3.5, 11.1, 0.9),
        (3.1, 12.5, 0.85),
        (2.9, 13.9, 0.8),
        (2.9, 15.2, 0.7),
        (3.1, 16.3, 0.6),
    ]
    for bcx, bcy, br in bill_curve:
        add_disc(bcx, bcy, br + 0.35, br + 0.35, "sand")
    # Crisp slender tip of downcurved bill
    statue_mask[(3, 17)] = "sand"
    statue_mask[(2, 16)] = "sand"

    # Carve clean air space under chin/bill so bill silhouette is razor sharp and well clear of neck/breast
    for cy_clear in range(8, 22):
        for cx_clear in range(5, 11):
            if cx_clear == 10 and cy_clear >= 17:
                continue  # preserve breast outline
            if cy_clear == 8 and cx_clear <= 7:
                continue  # preserve upper bill base
            if cy_clear == 9 and cx_clear <= 6:
                continue
            if cy_clear == 10 and cx_clear <= 5:
                continue
            statue_mask.pop((cx_clear, cy_clear), None)

    # Folded wing picked out in blue!
    # Positioned over the side and 3/4 upper-side of the body: x=14..27, y=16..28
    # Teardrop / almond wing shape sloping from shoulder (15, 18) to primary tips (27, 27)
    wing_pixels = set()
    for yy in range(15, 29):
        for xx in range(13, 28):
            # Rotate coordinates along wing axis (~28 degrees downward-right)
            dx = xx - 20.2
            dy = yy - 22.0
            ca, sa = math.cos(-0.46), math.sin(-0.46)
            ux = dx * ca - dy * sa
            uy = dx * sa + dy * ca
            # Almond / folded wing envelope: rounded shoulder on left, tapered primaries on right
            rx_w = 7.0 if ux >= 0 else 5.6
            ry_w = 3.7 * (1.0 - 0.32 * max(0.0, ux / 7.2))
            if ry_w > 0.5 and (ux / rx_w) ** 2 + (uy / ry_w) ** 2 <= 1.0:
                wing_pixels.add((xx, yy))
                statue_mask[(xx, yy)] = "blue"

    # Extend three distinct layered primary feather tips at back of blue wing
    for fx, fy in ((26, 25), (27, 26), (25, 26), (26, 27), (27, 27)):
        wing_pixels.add((fx, fy))
        statue_mask[(fx, fy)] = "blue"

    # 4. Shade sandstone statue & blue folded wing with 3/4 top-left light and carved stone volume
    for (x, y), mat in statue_mask.items():
        if mat == "sand":
            # Compute local neighborhood normal / exposure to top-left
            up_open = (x, y - 1) not in statue_mask
            up2_open = (x, y - 2) not in statue_mask
            left_open = (x - 1, y) not in statue_mask
            right_open = (x + 1, y) not in statue_mask
            down_open = (x, y + 1) not in statue_mask

            # Bill shading (x <= 9, y <= 18)
            if x <= 9 and y <= 18:
                if up_open or left_open:
                    col = sand[0]
                elif right_open or down_open:
                    col = sand[0]
                else:
                    col = sand[6] if (x + y < 20) else sand[4]
                put(px, w, h, x, y, col)
                continue

            # Legs shading (y >= 28)
            if y >= 28 and x <= 22 and y > 29:
                is_edge = up_open or left_open or right_open or down_open
                if is_edge:
                    col = sand[0]
                else:
                    # Front-left of leg lit, right shaded
                    col = sand[5] if x in (14, 18) else sand[3]
                put(px, w, h, x, y, col)
                continue

            # Head, neck, breast, back plane, belly, tail
            # Top plane detection (crown of head y<=5, back ridge y<=17)
            score = 0.0
            if not up2_open:
                score -= 0.15
            else:
                score += 0.55
            # Left-to-right gradient across neck/body
            if y <= 15:
                # Head and neck
                center_x = 12.2 if y <= 7 else 14.5
                nx = (x - center_x) / 3.0
                ny = (y - 5.0) / 8.0 if y <= 7 else -0.1
                light = -nx * 0.65 - (0.35 if y > 6 else -0.45)
            else:
                # Breast, upper back plane, belly, tail
                # Upper back plane (y=15..18, x=14..22) faces straight UP in 3/4 view!
                if y <= 18 and 13 <= x <= 22:
                    light = 0.65 - (x - 14) * 0.04
                else:
                    light = -(x - 15.0) * 0.08 - (y - 19.0) * 0.07

            if light > 0.45:
                col = sand[7]
            elif light > 0.20:
                col = sand[6]
            elif light > -0.05:
                col = sand[5]
            elif light > -0.30:
                col = sand[4]
            elif light > -0.55:
                col = sand[3]
            else:
                col = sand[2]
            put(px, w, h, x, y, col)

        else:
            # Blue folded wing shading: top ridge catches bright 3/4 top-left light,
            # carved feather tiers step down toward dark lapis underside
            dx = x - 19.5
            dy = y - 21.5
            light = -dx * 0.07 - dy * 0.14
            # Carved diagonal feather rows (coverts -> secondaries -> primaries)
            tier_line = ((x - 14) + (y - 16) * 2) % 4 == 0
            feather_rib = ((x * 2 - y) % 4 == 0) and y >= 20

            if y <= 18 and x <= 22:
                col = lapis[5] if x <= 18 else lapis[4]
            elif light > 0.32:
                col = lapis[5]
            elif light > 0.08:
                col = turq_accent if (not tier_line and x <= 19 and y <= 21) else lapis[4]
            elif light > -0.18:
                col = lapis[2] if (tier_line or feather_rib) else lapis[3]
            elif light > -0.45:
                col = lapis[1] if feather_rib else lapis[2]
            else:
                col = lapis[1]
            put(px, w, h, x, y, col)

    # 5. Outlines per material (Art Rule 2: darkest shade of its own ramp)
    for (x, y), mat in list(statue_mask.items()):
        # Outer silhouette edge check (excluding clean join with plinth at y=34..35)
        is_outer = False
        for dx0, dy0 in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx0, ny0 = x + dx0, y + dy0
            if (nx0, ny0) not in statue_mask:
                # Allow leg base to sit cleanly into plinth top plane with dark contact crease
                is_outer = True
                break
        if is_outer:
            put(px, w, h, x, y, lapis[0] if mat == "blue" else sand[0])
        elif mat == "blue":
            # Internal material boundary around the carved blue wing so it pops cleanly against sandstone
            neighbors_sand = any(statue_mask.get((x + dx0, y + dy0)) == "sand" for dx0, dy0 in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if neighbors_sand:
                # Top-left seam catches bright edge or crisp blue[1]/blue[0] carved border
                if (x, y - 1) in statue_mask and statue_mask.get((x, y - 1)) == "sand":
                    put(px, w, h, x, y, lapis[0])
                elif (x - 1, y) in statue_mask and statue_mask.get((x - 1, y)) == "sand":
                    put(px, w, h, x, y, lapis[1])
                else:
                    put(px, w, h, x, y, lapis[0])

    # 6. Fine pixel-art polish on bill, eye, crown top-plane, wing feathers, and claws
    # Refine slender curved bill pixels explicitly so there are zero clumps and an unmistakable ibis curve
    # Clear old rough bill area (x=1..9, y=4..18) and hand-pixel a master-grade downcurved bill!
    for yy in range(4, 19):
        for xx in range(1, 10):
            if (xx, yy) in statue_mask:
                put(px, w, h, xx, yy, (0, 0, 0, 0))

    # Hand-crafted curved bill: starts at face (x=9, y=5..7) and arcs gracefully to (x=3, y=16)
    # Outline in sand[0], bright dorsal ridge in sand[6]/sand[5], shaded underside
    bill_pixels = {
        # Base at face x=9
        (9, 4): sand[0], (9, 5): sand[6], (9, 6): sand[4], (9, 7): sand[0],
        # x=8
        (8, 5): sand[0], (8, 6): sand[6], (8, 7): sand[4], (8, 8): sand[0],
        # x=7
        (7, 5): sand[0], (7, 6): sand[6], (7, 7): sand[3], (7, 8): sand[0],
        # x=6
        (6, 6): sand[0], (6, 7): sand[6], (6, 8): sand[3], (6, 9): sand[0],
        # x=5
        (5, 7): sand[0], (5, 8): sand[5], (5, 9): sand[3], (5, 10): sand[0],
        # x=4
        (4, 8): sand[0], (4, 9): sand[5], (4, 10): sand[5], (4, 11): sand[3], (4, 12): sand[0],
        # x=3 (curving straighter down toward tip)
        (3, 10): sand[0], (3, 11): sand[5], (3, 12): sand[5], (3, 13): sand[4], (3, 14): sand[3], (3, 15): sand[0],
        (4, 13): sand[0], (4, 14): sand[0],
        # x=2..3 slender tip
        (2, 12): sand[0], (2, 13): sand[0], (2, 14): sand[5], (2, 15): sand[3], (2, 16): sand[0],
        (3, 16): sand[0], (2, 17): sand[0],
    }
    for (bx, by), bcol in bill_pixels.items():
        put(px, w, h, bx, by, bcol)

    # Sculpted eye & brow on ibis head
    put(px, w, h, 11, 5, sand[0])  # Carved eye socket
    put(px, w, h, 12, 5, sand[2])
    put(px, w, h, 11, 4, sand[7])  # Lit brow ridge above eye
    put(px, w, h, 12, 4, sand[7])
    put(px, w, h, 13, 4, sand[6])

    # Crisp highlight along 3/4 top plane of back and breast shoulder
    for hx, hy in ((15, 15), (16, 15), (17, 15), (18, 16), (12, 18), (12, 19), (12, 20)):
        put(px, w, h, hx, hy, sand[6])

    # Crisp blue wing upper highlight & feather separation lines
    for hx, hy in ((16, 17), (17, 17), (18, 18), (19, 18), (20, 19)):
        put(px, w, h, hx, hy, lapis[5])
    for hx, hy in ((16, 19), (17, 19), (18, 20), (19, 20), (21, 21), (22, 22), (23, 23)):
        put(px, w, h, hx, hy, lapis[4])
    # Dark blue feather notches along trailing edge
    for dx0, dy0 in ((18, 22), (20, 23), (22, 24), (24, 25)):
        put(px, w, h, dx0, dy0, lapis[1])

    # Carved sandstone toes on plinth top plane
    # Far foot (y=34)
    put(px, w, h, 11, 34, sand[0])
    put(px, w, h, 12, 34, sand[5])
    put(px, w, h, 13, 34, sand[5])
    put(px, w, h, 14, 34, sand[4])
    put(px, w, h, 15, 34, sand[0])
    # Near foot (y=35)
    put(px, w, h, 15, 35, sand[0])
    put(px, w, h, 16, 35, sand[6])
    put(px, w, h, 17, 35, sand[5])
    put(px, w, h, 18, 35, sand[5])
    put(px, w, h, 19, 35, sand[3])
    put(px, w, h, 20, 35, sand[0])

    return img


def draw_tea_tray_table():
    """
    fa-caravan-tea-tray-table: 32x32 px.
    A broad scalloped brass tray rests on dark folding legs, with a raised lip
    catching the light above the open X-shaped front.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Materials:
    # Brass tray: yellow[0..5] + orange[2..3] for warm burnished brass richness
    brass = [
        PAL["yellow"][0],  # 0: darkest brass outline (#4a3020)
        PAL["yellow"][1],  # 1: deep shadow brass (#7a5420)
        PAL["orange"][2],  # 2: warm copper-brass shadow (#a85420)
        PAL["yellow"][2],  # 3: mid antique brass (#aa8024)
        PAL["yellow"][3],  # 4: bright polished brass (#d4ac38)
        PAL["yellow"][4],  # 5: lit gold-brass (#ecd060)
        PAL["yellow"][5],  # 6: specular gleam (#f8eca0)
    ]
    # Dark folding wooden legs: darkwood[0..5]
    dwood = PAL["darkwood"]  # 0 (#140c14) .. 5 (#744e3c)

    shadow_dark = PAL["ink"][0]
    shadow_mid = PAL["pavement"][0]

    # 1. Contact shadows on floor under the four feet of the folding X-stand
    # Rear feet land around y=26, x=8 and x=23
    # Front feet land around y=29, x=6 and x=25
    # Plus soft ambient shadow ellipse under the open stand so it sits grounded
    for sx in range(5, 27):
        if 7 <= sx <= 24:
            put(px, w, h, sx, 29, shadow_mid)
    # Distinct contact shadow pads under the four foot tips + connecting crossbar shadow
    for fx, fy in ((8, 26), (9, 26), (22, 26), (23, 26)):
        put(px, w, h, fx, fy, shadow_dark)
        put(px, w, h, fx, fy + 1, shadow_mid)
    for fx, fy in ((5, 29), (6, 29), (7, 29), (24, 29), (25, 29), (26, 29)):
        put(px, w, h, fx, fy, shadow_dark)
        put(px, w, h, fx, 30, shadow_mid)
    for sx in range(8, 24):
        put(px, w, h, sx, 30, shadow_mid)

    # 2. Dark folding X-legs underneath the tray (drawn back-to-front so front X is crisp & open!)
    # Top plane of tray occupies roughly y=2..15 (14px tall = 44% of height, generous 3/4 top-down!).
    # Raised front lip hangs to y=16..17.
    # Open X-shaped front spans y=16..29 between x=5 and x=26!

    def draw_wood_strut(x0, y0, x1, y1, half_w, is_rear=False):
        steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
        pts = set()
        for i in range(steps + 1):
            t = i / steps
            cx0 = x0 + (x1 - x0) * t
            cy0 = y0 + (y1 - y0) * t
            for yy in range(int(cy0 - half_w - 1), int(cy0 + half_w + 2)):
                for xx in range(int(cx0 - half_w - 1), int(cx0 + half_w + 2)):
                    if abs(xx - cx0) <= half_w and abs(yy - cy0) <= half_w:
                        if 0 <= xx < w and 0 <= yy < h:
                            pts.add((xx, yy))
        # Fill & outline strut
        for (xx, yy) in pts:
            is_edge = any((xx + dx0, yy + dy0) not in pts for dx0, dy0 in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                put(px, w, h, xx, yy, dwood[0])
            else:
                if is_rear:
                    col = dwood[2] if (xx < 16) else dwood[1]
                else:
                    # Top/left face of strut catches warm wood light
                    top_lit = (xx, yy - 1) not in pts or (xx - 1, yy) not in pts
                    col = dwood[4] if top_lit else dwood[3]
                    if yy <= 18:
                        col = dwood[2]  # Under-tray shadow cast onto top of legs!
                put(px, w, h, xx, yy, col)
        return pts

    # Rear X-frame (darker, slightly narrower & higher in 3/4 perspective: x=8..23, y=14..26)
    draw_wood_strut(9, 14, 22, 25, 0.9, is_rear=True)
    draw_wood_strut(22, 14, 9, 25, 0.9, is_rear=True)

    # Depth stretchers (connecting rear legs to front legs at top & mid-bottom)
    draw_wood_strut(6, 28, 9, 25, 0.75, is_rear=True)
    draw_wood_strut(25, 28, 22, 25, 0.75, is_rear=True)

    # Central pivot dowel connecting rear X pivot (15.5, 20) to front X pivot (15.5, 22)
    draw_wood_strut(15, 19, 16, 22, 0.8, is_rear=True)

    # Front X-shaped folding legs! Wide, clear, open X across the front (x=6..25, y=15..29)
    # Bar 1 (behind at crossing): top-right (24, 15) -> bottom-left (6, 28)
    bar1 = draw_wood_strut(24, 15, 6, 28, 1.15, is_rear=False)
    # Highlight upper-left edge of Bar 1 inside the wood
    for (xx, yy) in bar1:
        if (xx, yy - 1) in bar1 and (xx, yy - 2) not in bar1 and yy > 18:
            if px[xx, yy] != dwood[0]:
                put(px, w, h, xx, yy, dwood[4])

    # Bar 2 (in front at crossing): top-left (7, 15) -> bottom-right (25, 28)
    bar2 = draw_wood_strut(7, 15, 25, 28, 1.15, is_rear=False)
    for (xx, yy) in bar2:
        if (xx, yy - 1) in bar2 and (xx, yy - 2) not in bar2 and yy > 18:
            if px[xx, yy] != dwood[0]:
                put(px, w, h, xx, yy, dwood[5] if xx < 16 else dwood[4])

    # Brass pivot rivet pin right at the center of the front X crossing (x=15..16, y=21..22)
    put(px, w, h, 15, 21, brass[5])
    put(px, w, h, 16, 21, brass[3])
    put(px, w, h, 15, 22, brass[3])
    put(px, w, h, 16, 22, brass[1])

    # Turned darkwood foot caps at (6, 28..29) and (25, 28..29)
    for fx in (5, 6, 7):
        put(px, w, h, fx, 29, dwood[0])
    put(px, w, h, 6, 28, dwood[4])
    for fx in (24, 25, 26):
        put(px, w, h, fx, 29, dwood[0])
    put(px, w, h, 25, 28, dwood[3])

    # 3. Broad Scalloped Brass Tray resting on top in strict 3/4 top-down view!
    # Center of tray top ellipse: cx = 15.5, cy = 8.8
    # Outer radii: rx = 13.8, ry = 6.6 (spans x=1..30, y=2..16!)
    # 12 scalloped lobes around the perimeter!
    cx, cy = 15.5, 8.8
    n_lobes = 12

    def tray_r_factor(ang):
        # 12 rounded scalloped petals: abs(cos) or raised cosine gives crisp outward lobes and inward cusps
        return 0.94 + 0.085 * math.cos(n_lobes * ang)

    tray_top = set()
    tray_inner = set()
    tray_lip_front = set()

    # Populate top scalloped disc and sunken inner hammered platter
    for y in range(1, 18):
        for x in range(1, 31):
            nx = (x - cx) / 13.6
            ny = (y - cy) / 6.5
            ang = math.atan2(ny, nx)
            rf = tray_r_factor(ang)
            r = math.hypot(nx, ny)
            if r <= rf:
                tray_top.add((x, y))
                # Inner recessed tray floor (inside the raised scalloped rim)
                nx_in = (x - cx) / 11.2
                ny_in = (y - (cy + 0.35)) / 4.9
                r_in = math.hypot(nx_in, ny_in)
                rf_in = 0.95 + 0.05 * math.cos(n_lobes * ang)
                if r_in <= rf_in:
                    tray_inner.add((x, y))

    # Raised front/side outer lip thickness (2px tall scalloped skirt below front half of tray_top)
    for (x, y) in list(tray_top):
        if y >= 8:
            for dy_lip in (1, 2):
                if (x, y + dy_lip) not in tray_top:
                    tray_lip_front.add((x, y + dy_lip))

    all_tray = tray_top | tray_lip_front

    # Shade recessed inner brass floor (engraved arabesque rosette + hammered top-left sheen)
    for (x, y) in tray_inner:
        dx = x - cx
        dy = (y - (cy + 0.35)) * 2.15  # Perspective-corrected radius on tray floor
        dist = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)

        # Recessed rim cast shadow inside top-left of inner basin!
        # Since light comes from top-left, the raised top-left inner wall casts a crisp shadow on the top-left floor
        nx_in = (x - cx) / 11.2
        ny_in = (y - (cy + 0.35)) / 4.9
        r_in = math.hypot(nx_in, ny_in)

        if r_in > 0.78 and (dx < 3 and dy < 2):
            # Inner lip shadow on top-left floor
            col = brass[1] if (dx < -2 and dy < -1) else brass[3]
        else:
            # Diagonal metallic sheen across flat brass surface (top-left to bottom-right reflection band)
            sheen = -((x - cx) * 0.55 + (y - cy) * 1.1)
            if sheen > 4.5:
                col = brass[5]
            elif sheen > -1.5:
                col = brass[4]
            elif sheen > -6.5:
                col = brass[3]
            else:
                col = brass[2]

            # Engraved geometric star/rosette medallion in center of brass tray
            if dist < 1.6:
                col = brass[5] if (x <= 15 and y <= 9) else brass[2]
            elif 3.2 <= dist <= 4.3:
                # 8-pointed chased ring
                petal = abs(math.cos(4 * ang)) > 0.65
                if petal:
                    col = brass[5] if sheen > -2 else brass[4]
                else:
                    col = brass[2]
            elif 6.4 <= dist <= 7.2:
                # Outer chased concentric groove
                if (x + y) % 2 == 0:
                    col = brass[2] if col in (brass[3], brass[4]) else brass[3]

        put(px, w, h, x, y, col)

    # Shade raised scalloped rim (tray_top - tray_inner) — catching bright light!
    rim_top = tray_top - tray_inner
    for (x, y) in rim_top:
        dx = x - cx
        dy = y - cy
        # Is this the front raised lip (y > cy) or back raised lip (y <= cy)?
        # Top crest of the raised lip catches gleaming highlights!
        if y >= 9:
            # Front half of raised scalloped rim: strongly catches overhead/top-left light!
            if dx < -3:
                col = brass[6]  # Gleaming left-front scalloped crest!
            elif dx < 5:
                col = brass[5]  # Bright center-front raised lip catching light!
            else:
                col = brass[4]
            # Inner wall of front lip faces away from top-left -> slightly richer gold on inner pixel, bright on crest
            if (x, y - 1) in tray_inner:
                col = brass[6] if dx < 4 else brass[5]
        else:
            # Back/side half of raised scalloped rim
            if dx < 2:
                col = brass[6] if (y <= 4 or dx < -6) else brass[5]
            elif dx < 8:
                col = brass[4]
            else:
                col = brass[3]
        put(px, w, h, x, y, col)

    # Shade exterior vertical thickness of raised scalloped front lip (tray_lip_front)
    for (x, y) in tray_lip_front:
        dx = x - cx
        # Scallop cusp grooves (12 scallops -> darker vertical flutes at cusps!)
        ang = math.atan2((y - 1.5 - cy) / 6.5, dx / 13.6)
        is_cusp = math.cos(n_lobes * ang) < -0.55

        if is_cusp:
            col = brass[1] if dx > 0 else brass[2]
        else:
            if dx < -5:
                col = brass[5]  # Bright left curve of vertical lip
            elif dx < 2:
                col = brass[4]  # Warm lit front lip above the X legs
            elif dx < 8:
                col = brass[3]
            else:
                col = brass[1]
        put(px, w, h, x, y, col)

    # 4. Crisp brass outlines (brass[0]) on outer perimeter of tray, keeping scalloped lobes ultra-readable
    for (x, y) in all_tray:
        is_outer = any((x + dx0, y + dy0) not in all_tray for dx0, dy0 in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            put(px, w, h, x, y, brass[0])

    # Reinforce specular highlight gleam along the front raised lip right above the open X-shaped front
    # so "with a raised lip catching the light above the open X-shaped front" reads unmistakably at 1x!
    for x in range(5, 24):
        # Find the front rim crest y (just inside the front lip skirt)
         rim_ys = [y for y in range(10, 17) if (x, y) in rim_top]
         if rim_ys:
             yc = min(rim_ys)
             if x <= 17:
                 put(px, w, h, x, yc, brass[6])
             else:
                 put(px, w, h, x, yc, brass[5])

    # Add subtle radial scallop flute ticks on the top rim at the 12 cusps for unmistakable scalloped silhouette
    for k in range(n_lobes):
        c_ang = (k + 0.5) * (2.0 * math.pi / n_lobes)
        fx = int(round(cx + math.cos(c_ang) * 12.0))
        fy = int(round(cy + math.sin(c_ang) * 5.6))
        if (fx, fy) in rim_top:
            is_outer = any((fx + dx0, fy + dy0) not in all_tray for dx0, dy0 in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if not is_outer:
                put(px, w, h, fx, fy, brass[2] if fy < 9 else brass[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = {
        "fa-oasis-pouf": (draw_pouf(), (32, 16)),
        "fa-sandstone-ibis-statue": (draw_ibis_statue(), (32, 48)),
        "fa-caravan-tea-tray-table": (draw_tea_tray_table(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()