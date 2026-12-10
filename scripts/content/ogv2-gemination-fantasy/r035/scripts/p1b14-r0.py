import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def validate_image(img, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode is {img.mode}, expected RGBA")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_bread_ring_cushion():
    # 32x16 px: Fat bread-ring foot cushion resting flat on the floor,
    # open center, tan stitched sides, oversized cream seed patches across the crown.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    cedar = PAL["cedar"]      # 0..6 tan bread/fabric ramp
    cream = PAL["cream"]      # 0..6 cream seed patches & stitches
    pave = PAL["pavement"]    # 0..6 soft floor contact shadow
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on floor (shifted slightly bottom-right for top-left light)
    for y in range(15):
        pass
    for y in range(6, 16):
        for x in range(1, 31):
            dx = (x - 16.0) / 14.2
            dy = (y - 10.5) / 5.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                px[x, y] = pave[0] if d < 0.78 else pave[1]

    # Clear center floor hole shadow (make open center show floor shadow edge + transparency)
    for y in range(6, 9):
        for x in range(12, 20):
            dx = (x - 15.5) / 3.8
            dy = (y - 7.0) / 1.6
            if dx * dx + dy * dy < 0.65:
                px[x, y] = (0, 0, 0, 0)

    # 2. Cushion geometry: 3/4 top-down torus
    # Top crown ellipse centered around (15.5, 6.2), rx=13.5, ry=5.2
    # Front/side thickness drops down to y=13..14
    top_mask = set()
    side_mask = set()
    hole_mask = set()

    for y in range(1, 15):
        for x in range(2, 30):
            # Hole opening (inner ring)
            hdx = (x - 15.5) / 4.6
            hdy = (y - 6.0) / 1.9
            hd = hdx * hdx + hdy * hdy
            if hd <= 1.0:
                hole_mask.add((x, y))
                continue

            # Top crown region
            tdx = (x - 15.5) / 13.4
            tdy = (y - 6.0) / 4.9
            td = tdx * tdx + tdy * tdy

            # Lower extruded body (front face of fat cushion)
            bdx = (x - 15.5) / 13.6
            bdy = (y - 9.2) / 5.3
            bd = bdx * bdx + bdy * bdy

            if td <= 1.0:
                top_mask.add((x, y))
            elif y >= 6 and bd <= 1.0:
                side_mask.add((x, y))

    body_mask = top_mask | side_mask

    # Inside back wall of the donut hole (visible because of 3/4 view!)
    # Looking down at 3/4 angle, we see the upper inner wall of the hole (around y=4..6)
    inner_wall = set()
    for (x, y) in list(hole_mask):
        hdx = (x - 15.5) / 4.6
        # Upper arch of the hole reveals inner cushion thickness (about 2px tall)
        upper_y = 6.0 - 1.9 * math.sqrt(max(0.0, 1.0 - hdx * hdx))
        if y <= upper_y + 2.1 and y < 7:
            inner_wall.add((x, y))
            hole_mask.remove((x, y))

    # Re-clear open floor hole pixels where cushion isn't covering
    for (x, y) in hole_mask:
        # Leave 1px contact shadow along top-left inside of hole on floor
        if y == 7 and 13 <= x <= 18:
            px[x, y] = pave[0]
        else:
            px[x, y] = (0, 0, 0, 0)

    all_cushion = body_mask | inner_wall

    # 3. Shade top crown, front tan side, and inner hole wall
    for (x, y) in all_cushion:
        # Check if outer outline
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in all_cushion:
                is_outline = True
                break

        if is_outline:
            # Darkest shade of material ramp (cedar[0])
            # Slightly lighter dark shade on top-left rim for soft 3/4 lighting
            if y <= 3 and x < 18 and (x, y - 1) not in all_cushion:
                px[x, y] = cedar[1]
            else:
                px[x, y] = cedar[0]
            continue

        if (x, y) in inner_wall:
            # Inner hole wall faces down-right on left/top, catches slight bounce on right
            if x < 16:
                px[x, y] = cedar[1]
            elif x < 18:
                px[x, y] = cedar[2]
            else:
                px[x, y] = cedar[3]
        elif (x, y) in top_mask:
            # Baked golden-tan crown with top-left light source
            # Compute radial ring distance so crown puffs up nicely in middle of ring
            tdx = (x - 15.5) / 13.4
            tdy = (y - 6.0) / 4.9
            r = math.sqrt(tdx * tdx + tdy * tdy)
            puff = 1.0 - abs(r - 0.65) * 1.8
            light = ((18.0 - x) * 0.035 + (7.0 - y) * 0.11) + puff * 0.35

            if light > 0.58:
                px[x, y] = cedar[6]
            elif light > 0.36:
                px[x, y] = cedar[5]
            elif light > 0.14:
                px[x, y] = cedar[4]
            else:
                px[x, y] = cedar[3]
        else:
            # Tan stitched side (front vertical face)
            light_x = (16.0 - x) / 14.0
            depth_y = (y - 8.0) / 6.0
            val = light_x * 0.45 - depth_y * 0.35
            if val > 0.18:
                px[x, y] = cedar[4]
            elif val > -0.10:
                px[x, y] = cedar[3]
            elif val > -0.32:
                px[x, y] = cedar[2]
            else:
                px[x, y] = cedar[1]

    # Crisp crease / seam line separating puffed crown from stitched side skirt
    for x in range(3, 29):
        # Find lowest top_mask y in column x (front half only)
        front_ys = [y for y in range(6, 13) if (x, y) in top_mask]
        if front_ys:
            sy = max(front_ys)
            if (x, sy + 1) in side_mask:
                # Seam shadow + tan Piping highlight above
                px[x, sy] = cedar[4] if x < 19 else cedar[3]
                if sy + 1 < 14 and (x, sy + 2) in all_cushion:
                    px[x, sy + 1] = cedar[2] if x < 16 else cedar[1]

    # 4. Tan/Cream stitches along the front & side seam skirt
    # Alternating dashed stitch marks following the curved front side
    stitch_xs = [4, 5, 7, 8, 10, 11, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26]
    for sx in range(4, 28):
        side_ys = [y for y in range(7, 14) if (sx, y) in side_mask and (sx, y + 1) in all_cushion]
        if len(side_ys) >= 2:
            mid_y = side_ys[len(side_ys) // 2]
            if sx % 3 in (0, 1):
                # Cream thread dash with subtle shading rightwards
                if sx < 14:
                    px[sx, mid_y] = cream[5]
                elif sx < 21:
                    px[sx, mid_y] = cream[4]
                else:
                    px[sx, mid_y] = cream[2]
            else:
                # Stitch pinch dimple
                px[sx, mid_y] = cedar[1] if sx >= 16 else cedar[2]

    # Vertical pleated upholstery seams on the fat cushion sides
    for px_x in (6, 11, 16, 21, 25):
        for py in range(8, 14):
            if (px_x, py) in side_mask and (px_x, py + 1) in all_cushion:
                if px[px_x, py] not in (cream[5], cream[4], cream[2]):
                    px[px_x, py] = cedar[1] if px_x >= 16 else cedar[2]

    # 5. Oversized cream seed patches across the crown (sesame/oat applique patches)
    # Each seed patch is a chunky 2x2 or 3x2 pixel cluster with cream shading + dark outline/tuck
    patches = [
        # (cx, cy, shape_offsets)
        (6, 5, [(0, 0), (1, 0), (0, 1)]),              # left crown
        (9, 3, [(0, 0), (1, 0), (2, 0), (1, 1)]),      # upper-left crown
        (15, 2, [(0, 0), (1, 0), (1, 1), (2, 1)]),     # top back crown
        (21, 3, [(0, 0), (1, 0), (0, 1), (1, 1)]),     # upper-right crown
        (25, 5, [(0, 0), (1, 0), (1, 1)]),             # right crown
        (9, 8, [(0, 0), (1, 0), (2, 0), (1, 1)]),      # front-left crown
        (15, 9, [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1)]),  # front-center crown
        (21, 8, [(0, 0), (1, 0), (1, 1), (2, 1)]),     # front-right crown
    ]

    for bx, by, offs in patches:
        pts = [(bx + ox, by + oy) for ox, oy in offs]
        for idx, (sx, sy) in enumerate(pts):
            if (sx, sy) in top_mask:
                # Top-left pixel of patch gets brightest cream, bottom-right gets shaded cream
                is_tl = (sx - 1, sy) not in pts and (sx, sy - 1) not in pts
                if sx < 18 and is_tl:
                    px[sx, sy] = cream[6]
                elif sx < 22:
                    px[sx, sy] = cream[5]
                else:
                    px[sx, sy] = cream[4]
                # Tiny dark-cream / tan tuck shadow right below seed patch
                if (sx, sy + 1) in top_mask and (sx, sy + 1) not in pts:
                    if px[sx, sy + 1] not in (cream[6], cream[5], cream[4]):
                        px[sx, sy + 1] = cream[1] if sx >= 18 else cedar[3]

    return img


def draw_onion_soup_tureen():
    # 32x32 px: A cream onion-shaped soup pot stands on three short feet,
    # with a pointed green lid tipped against one handle to expose the brown broth.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cream = PAL["cream"]          # 0..6 ceramic body
    cha = PAL["cha"]              # 0..7 rich brown onion soup broth & toasted crouton/onion
    foliage = PAL["foliage"]      # 0..6 pointed green ceramic/leaf lid
    midori = PAL["midori"]        # 0..7 sage-green glaze accents
    pave = PAL["pavement"]        # 0..6 floor shadow

    # 1. Soft floor contact shadow under pot & feet (centered around x=14, y=28)
    for y in range(25, 31):
        for x in range(5, 25):
            dx = (x - 14.5) / 9.2
            dy = (y - 28.0) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                px[x, y] = pave[0] if d < 0.72 else pave[1]

    # Extra shadow rightwards under the tipped green lid overhang
    for y in range(26, 30):
        for x in range(21, 28):
            dx = (x - 24.0) / 3.5
            dy = (y - 28.0) / 1.8
            if dx * dx + dy * dy <= 1.0:
                if px[x, y][3] == 0:
                    px[x, y] = pave[1]

    # 2. Three short ceramic feet (front-left, front-right, and peeking center-back/offset)
    # Tureen center is x=14.0 so the tipped lid on the right handle fits cleanly within 32x32.
    # Foot 1: back-center-left peeking foot (x=12..14, y=26..28)
    # Foot 2: front-left short stubby paw foot (x=7..10, y=25..29)
    # Foot 3: front-right short stubby paw foot (x=18..21, y=25..29)
    feet_pixels = {}

    # Back third foot (slightly higher & darker in shadow under belly)
    for y in range(26, 29):
        for x in range(13, 16):
            if y == 28 or x in (13, 15):
                feet_pixels[(x, y)] = cream[0]
            else:
                feet_pixels[(x, y)] = cream[1]

    # Front-left foot (x=7..10, y=25..29)
    fl_shape = [
        (7, 26), (8, 26), (9, 26), (10, 26),
        (7, 27), (8, 27), (9, 27), (10, 27),
        (7, 28), (8, 28), (9, 28), (10, 28),
        (7, 29), (8, 29), (9, 29)
    ]
    fl_set = set(fl_shape)
    for (fx, fy) in fl_shape:
        if fy == 29 or fx == 7 or (fx == 10 and fy >= 27):
            feet_pixels[(fx, fy)] = cream[0]
        elif fx == 8 and fy <= 27:
            feet_pixels[(fx, fy)] = cream[5]
        elif fx == 8:
            feet_pixels[(fx, fy)] = cream[4]
        else:
            feet_pixels[(fx, fy)] = cream[2]

    # Front-right foot (x=17..20, y=25..29)
    fr_shape = [
        (18, 26), (19, 26), (20, 26), (21, 26),
        (18, 27), (19, 27), (20, 27), (21, 27),
        (18, 28), (19, 28), (20, 28), (21, 28),
        (19, 29), (20, 29), (21, 29)
    ]
    for (fx, fy) in fr_shape:
        if fy == 29 or fx == 21 or (fx == 18 and fy >= 27):
            feet_pixels[(fx, fy)] = cream[0]
        elif fx == 19 and fy <= 27:
            feet_pixels[(fx, fy)] = cream[3]
        else:
            feet_pixels[(fx, fy)] = cream[1]

    for (fx, fy), col in feet_pixels.items():
        px[fx, fy] = col

    # 3. Cream onion-shaped soup pot body
    # Bulbous squat onion profile: wide lower-middle belly, tapering up to flanged neck/rim,
    # vertical onion-rib fluting along the cream glaze!
    cx = 14.0
    pot_mask = set()
    row_radii = {}
    for y in range(8, 28):
        if y <= 10:
            # Flared rim lip at top
            rx = 7.6 + (10 - y) * 0.25
        elif y <= 12:
            # Pinched neck below rim
            rx = 7.4
        else:
            # Squat bulbous onion curve (max width at y=19..20, rx=10.2)
            t = (y - 12.0) / 15.0  # 0.0 to 1.0
            rx = 7.4 + 3.0 * math.sin(t * math.pi * 0.88)
            if y >= 24:
                # Rounded base tuck
                bt = (y - 23.0) / 4.2
                rx = 9.2 * math.sqrt(max(0.0, 1.0 - bt * bt * 0.78))
        row_radii[y] = rx
        for x in range(2, 27):
            if abs(x - cx) <= rx:
                pot_mask.add((x, y))

    # Also extend top ellipse back arc (y=5..8) and front rim arc (y=8..12) for 3/4 mouth
    mouth_outer = set()
    for y in range(5, 13):
        for x in range(5, 24):
            dx = (x - cx) / 8.0
            dy = (y - 8.5) / 3.3
            if dx * dx + dy * dy <= 1.0:
                mouth_outer.add((x, y))
                pot_mask.add((x, y))

    # Left ear handle (looping ceramic lug handle at x=2..5, y=13..18)
    left_handle = [
        (3, 13), (4, 13), (5, 13),
        (2, 14), (3, 14), (5, 14),
        (2, 15), (4, 15),
        (2, 16), (3, 16), (4, 16),
        (3, 17), (4, 17), (5, 17),
    ]
    # Right ear handle (at x=23..26, y=13..18 - partly cradled by the tipped green lid)
    right_handle = [
        (23, 13), (24, 13), (25, 13),
        (23, 14), (25, 14), (26, 14),
        (24, 15), (26, 15),
        (24, 16), (25, 16), (26, 16),
        (23, 17), (24, 17), (25, 17),
    ]

    # Shade pot body with onion ribs & top-left specular highlight
    for (x, y) in pot_mask:
        is_out = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in pot_mask and (nx, ny) not in feet_pixels:
                is_out = True
                break
        if is_out:
            if y <= 7 and x < 15 and (x, y - 1) not in pot_mask:
                px[x, y] = cream[1]
            else:
                px[x, y] = cream[0]
            continue

        rx = max(1.0, row_radii.get(y, 8.0))
        nx_norm = (x - cx) / rx  # -1 (left) to +1 (right)
        ny_norm = (y - 17.5) / 9.5

        # Subtle onion vertical ribs (5 lobes across front)
        rib_phase = math.cos(nx_norm * math.pi * 3.5) * 0.08
        # Directional light from top-left (-0.6, -0.5)
        light = -nx_norm * 0.55 - ny_norm * 0.35 + rib_phase

        # Specular glossy highlight on upper-left onion cheek
        spec_dist = ((x - 9.5) ** 2) / 5.0 + ((y - 16.0) ** 2) / 9.0
        if spec_dist < 1.0:
            px[x, y] = cream[6]
        elif light > 0.36:
            px[x, y] = cream[5]
        elif light > 0.10:
            px[x, y] = cream[4]
        elif light > -0.18:
            px[x, y] = cream[3]
        elif light > -0.44:
            px[x, y] = cream[2]
        else:
            px[x, y] = cream[1]

    # Pronounced vertical onion rib grooves on the belly
    for rib_angle in (-0.58, -0.18, 0.24, 0.62):
        for y in range(13, 26):
            rx = row_radii.get(y, 8.5)
            gx = int(round(cx + rib_angle * rx))
            if (gx, y) in pot_mask and px[gx, y] != cream[0]:
                # Darken by 1 step in cream ramp for organic onion fluting
                cur = px[gx, y]
                idx = cream.index(cur)
                if idx > 1:
                    px[gx, y] = cream[idx - 1]

    # Draw left and right handles
    lh_set = set(left_handle)
    for (hx, hy) in left_handle:
        if hx == 2 or hy in (13, 17) or (hx == 4 and hy == 15):
            px[hx, hy] = cream[0]
        elif hy == 14 and hx == 3:
            px[hx, hy] = cream[6]
        else:
            px[hx, hy] = cream[4]
    # Soften top-left outline of left handle slightly
    px[3, 13] = cream[1]
    px[3, 15] = cream[5]
    px[3, 16] = cream[3]

    for (hx, hy) in right_handle:
        if hx == 26 or hy in (13, 17):
            px[hx, hy] = cream[0]
        else:
            px[hx, hy] = cream[2]

    # 4. Exposed 3/4 open mouth & rich brown onion soup broth!
    # Outer ceramic rim lip around mouth
    for y in range(5, 13):
        for x in range(6, 23):
            dx = (x - cx) / 7.4
            dy = (y - 8.5) / 2.9
            d = dx * dx + dy * dy
            if 0.72 <= d <= 1.05:
                # Ceramic lip highlight on front-left and back-left
                if y >= 9 and x < 16:
                    px[x, y] = cream[6]
                elif x < 16:
                    px[x, y] = cream[5]
                else:
                    px[x, y] = cream[3]
            elif d < 0.72:
                # Inside bowl cavity: upper crescent is inner cream wall, lower is brown broth
                broth_dy = (y - 9.1) / 2.2
                broth_d = dx * dx + broth_dy * broth_dy
                if y < 7 or (y == 7 and abs(x - cx) > 4.2):
                    # Inner ceramic rim wall above soup level
                    px[x, y] = cream[2] if x < 14 else cream[4]
                else:
                    # Rich brown French onion broth (cha ramp)
                    if y == 7:
                        px[x, y] = cha[2]  # meniscus shadow under back wall
                    elif (x - 12) ** 2 + (y - 9) ** 2 <= 2.2:
                        # Floating golden-brown melted gruyere crouton / caramelized onion ring!
                        px[x, y] = cha[6] if x <= 12 else cha[5]
                    elif (x - 16.5) ** 2 + (y - 8.8) ** 2 <= 1.5:
                        # Second small onion curl / glistening broth highlight
                        px[x, y] = cha[5]
                    else:
                        # Glossy dark savory brown broth with subtle swirl
                        if x < 12 and y >= 9:
                            px[x, y] = cha[4]
                        elif x > 16 and y == 8:
                            px[x, y] = cha[1]
                        else:
                            px[x, y] = cha[3]

    # Tiny bright broth highlight speck and floating chive fleck
    px[11, 9] = cream[6]
    px[15, 9] = foliage[5]

    # Dark crisp rim boundary under front lip of pot neck (y=12..13) so top plane reads unmistakably
    for x in range(8, 21):
        dy_front = 8.5 + 3.1 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 7.8) ** 2))
        ry = int(round(dy_front))
        if 10 <= ry <= 12:
            px[x, ry] = cream[5] if x < 15 else cream[3]
            if (x, ry + 1) in pot_mask:
                px[x, ry + 1] = cream[2] if x < 15 else cream[1]

    # 5. Pointed green lid tipped at an angle against the right handle!
    # The lid is shaped like an onion sprout / pointed leaf dome with a pointed finial tip,
    # resting tilted (~55 degrees) from upper-right rim (x=20, y=7) down past the right handle
    # to lower-right (x=29, y=22), with its pointed green sprout tip pointing up-right!
    # Let's build the tilted lid cleanly using local tilted coordinates:
    # Lid base plane center at (23.0, 14.5), tilted normal pointing up-right at angle -28 deg.
    angle = math.radians(58)  # lid rim runs from top-left (20,7) to bottom-right (26,22)
    ca, sa = math.cos(angle), math.sin(angle)
    lx0, ly0 = 22.8, 14.8

    lid_dome = set()
    lid_underside = set()
    lid_tip = set()

    for y in range(4, 25):
        for x in range(18, 31):
            # Transform to lid-local coords:
            # u: along the lid diameter (-7.5 to +7.5)
            # v: height outward toward the pointed green finial (0 to +7.5), negative is underside flange
            dx = x - lx0
            dy = y - ly0
            u = dx * ca + dy * sa
            v = dx * sa - dy * ca  # positive points up-right!

            # Underside inner flange resting against pot rim & handle
            if -1.6 <= v <= 0.4 and abs(u) <= 6.8:
                if (u / 6.8) ** 2 + ((v + 0.5) / 1.4) ** 2 <= 1.0:
                    lid_underside.add((x, y))

            # Pointed onion-top green dome (ogee curve tapering into a sharp sprout finial!)
            if 0.0 <= v <= 7.8:
                t = v / 7.8  # 0 at wide lid rim, 1 at pointed tip
                # Ogee profile: wide near base, concave taper to sharp onion-shoot point
                if t < 0.55:
                    half_w = 7.2 * math.cos((t / 0.55) * (math.pi * 0.36))
                else:
                    # Pointed finial spire
                    st = (t - 0.55) / 0.45
                    half_w = 3.1 * (1.0 - st) ** 1.15 + 0.45
                if abs(u) <= half_w:
                    lid_dome.add((x, y))
                    if t >= 0.72:
                        lid_tip.add((x, y))

    # Add an extra crisp 2px pointed green onion-sprout tip curling slightly up at top-right!
    sprout_extra = [(28, 9), (29, 9), (29, 8), (30, 8)]
    for pt in sprout_extra:
        lid_dome.add(pt)
        lid_tip.add(pt)

    all_lid = lid_dome | lid_underside

    # Cast contact shadow from tipped lid onto right side of cream pot (x=19..23, y=10..21)
    for (x, y) in all_lid:
        for sx in (x - 2, x - 1):
            sy = y + 1
            if (sx, sy) in pot_mask and (sx, sy) not in all_lid:
                if px[sx, sy] in (cream[3], cream[4], cream[2]):
                    px[sx, sy] = cream[1]

    # Paint lid with dark green ramp outline (foliage[0]) and lush ribbed green ceramic shading
    for (x, y) in all_lid:
        is_out = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in all_lid:
                is_out = True
                break
        if is_out:
            # Top-left facing edge gets foliage[1], bottom/right gets foliage[0]
            if (x - 1, y) not in all_lid and (x, y - 1) not in all_lid and y < 14:
                px[x, y] = foliage[1]
            else:
                px[x, y] = foliage[0]
            continue

        dx = x - lx0
        dy = y - ly0
        u = dx * ca + dy * sa
        v = dx * sa - dy * ca

        if (x, y) in lid_underside and v < 0.1:
            # Cream/sage glazed underside rim catching shadow
            px[x, y] = midori[2] if u > 0 else midori[3]
        else:
            # Leaf-ribbed green dome lit from top-left (negative u = upper-left side of tilted lid!)
            rib = math.cos(u * 0.95) * 0.12
            light = -u * 0.13 + (v - 2.0) * 0.05 + rib
            if light > 0.48:
                px[x, y] = foliage[6]
            elif light > 0.22:
                px[x, y] = foliage[5]
            elif light > -0.05:
                px[x, y] = foliage[4]
            elif light > -0.32:
                px[x, y] = foliage[3]
            else:
                px[x, y] = foliage[2]

    # Highlight ridge along the lid's rolled rim and bright gleam on the pointed finial
    for y in range(6, 23):
        for x in range(19, 29):
            if (x, y) in lid_dome and px[x, y] != foliage[0]:
                dx = x - lx0
                dy = y - ly0
                u = dx * ca + dy * sa
                v = dx * sa - dy * ca
                if 0.2 <= v <= 1.1 and u < 1.5:
                    px[x, y] = foliage[5] if u < -2.0 else foliage[4]
    if (28, 9) in all_lid:
        px[28, 9] = foliage[5]
    if (27, 10) in all_lid:
        px[27, 10] = foliage[6]

    return img


def draw_tavern_mallet_drum():
    # 32x32 px: A low stave drum sits at a slant in an oak cradle,
    # with a broad treadle and a padded wooden beater resting against its cream hide front.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]            # 0..6 stave drum barrel & mallet shaft
    floorwood = PAL["floorwood"]  # 0..5 warm oak cradle & treadle
    darkwood = PAL["darkwood"]    # 0..5 deep cradle shadows / iron-dark joinery
    cream = PAL["cream"]          # 0..6 cream stretched hide drumhead
    kinari = PAL["kinari"]        # 0..5 soft felt/wool padded beater head
    steel = PAL["steel"]          # 0..6 iron hoop bands & pedal hinge pin
    pave = PAL["pavement"]        # 0..6 floor contact shadow

    # 1. Floor contact shadow under oak cradle skids and front treadle board
    for y in range(21, 31):
        for x in range(3, 29):
            # Cradle footprint + protruding front-right/center treadle footprint
            in_cradle_sh = (4 <= x <= 28 and 21 <= y <= 27 and
                            ((x - 16.0) / 12.2) ** 2 + ((y - 24.0) / 3.4) ** 2 <= 1.0)
            in_treadle_sh = (10 <= x <= 23 and 25 <= y <= 31 and
                             ((x - 16.5) / 6.5) ** 2 + ((y - 28.0) / 2.8) ** 2 <= 1.0)
            if in_cradle_sh or in_treadle_sh:
                px[x, y] = pave[0] if y < 30 else pave[1]

    # 2. Back parts of the Oak Cradle (visible behind/left/right of slanted stave drum)
    # Cradle has two sturdy oak X/U cheek uprights + base runner skids on left (x=3..8) & right (x=24..28)
    cradle_back = set()
    # Left back skid & rear upright post (x=4..8, y=12..24)
    for y in range(13, 25):
        for x in range(4, 8):
            if y >= 21 or x in (5, 6):
                cradle_back.add((x, y))
    # Right back upright post (x=24..27, y=13..25)
    for y in range(14, 25):
        for x in range(24, 28):
            if y >= 21 or x in (25, 26):
                cradle_back.add((x, y))

    for (x, y) in cradle_back:
        is_out = any((nx, ny) not in cradle_back for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_out:
            px[x, y] = wood[0]
        else:
            px[x, y] = floorwood[3] if x < 16 else floorwood[1]

    # 3. Slanted Stave Drum Barrel + Stretched Cream Hide Front!
    # The drum sits LOW and AT A SLANT in the cradle:
    # - Back/top wooden stave shell tilts up-back toward top-left/top-center (y=3..18),
    #   clearly showing the curved top stave plane (about 35-40% of drum height!).
    # - Slanted cream hide front drumhead faces forward and slightly upward (3/4 view + upward tilt!),
    #   centered around (16.0, 15.8), rx=8.8, ry=6.8!
    # Let's construct the stave cylinder extending from back ellipse C_back=(14.5, 9.2)
    # forward-down-right to front drumhead ellipse C_front=(16.2, 16.0).
    stave_shell = set()
    hide_rim = set()
    hide_face = set()

    steps = 24
    for i in range(steps + 1):
        t = i / steps  # 0 = back rim, 1 = front rim
        cx_t = 14.6 + t * 1.6
        cy_t = 9.0 + t * 6.8
        # Slight barrel bulge in the middle of the wooden staves!
        bulge = 1.0 + 0.08 * math.sin(t * math.pi)
        rx_t = (8.4 + t * 0.5) * bulge
        ry_t = (5.4 + t * 1.3) * bulge
        for y in range(2, 25):
            for x in range(4, 28):
                dx = (x - cx_t) / rx_t
                dy = (y - cy_t) / ry_t
                if dx * dx + dy * dy <= 1.0:
                    stave_shell.add((x, y))

    # Front slanted cream hide head + tension hoop at C_front=(16.2, 16.0), rx=8.9, ry=6.8
    fcx, fcy = 16.2, 16.0
    frx, fry = 8.9, 6.8
    for y in range(8, 24):
        for x in range(6, 26):
            dx = (x - fcx) / frx
            dy = (y - fcy) / fry
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.72:
                    hide_rim.add((x, y))
                else:
                    hide_face.add((x, y))
                stave_shell.discard((x, y))

    all_drum = stave_shell | hide_rim | hide_face

    # Paint wooden stave shell (top plane & left/right barrel flanks, iron hoop strap, stave seams)
    for (x, y) in stave_shell:
        is_out = any((nx, ny) not in all_drum for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_out:
            if y <= 5 and x < 17 and (x, y - 1) not in all_drum:
                px[x, y] = wood[1]
            else:
                px[x, y] = wood[0]
            continue

        # Approximate angle around the slanted barrel axis to draw distinct wooden staves
        ang = math.atan2((y - 12.5) / 6.2, (x - 15.2) / 9.2)
        # Iron hoop band wrapping midway across the top/side staves!
        # Midway slice corresponds to points roughly 3-4 px behind hide_rim
        dist_to_front = math.sqrt(((x - fcx) / frx) ** 2 + ((y - fcy) / fry) ** 2)
        is_iron_band = (1.16 <= dist_to_front <= 1.32)

        # Stave seam lines radiating from front to back along barrel
        stave_idx = int(round((ang + math.pi) / (math.pi / 5.5)))
        stave_frac = abs(((ang + math.pi) / (math.pi / 5.5)) - stave_idx)
        is_seam = stave_frac < 0.13

        # Top-left lighting across curved barrel top plane
        light = (15.5 - x) * 0.06 + (11.5 - y) * 0.09

        if is_iron_band:
            # Riveted dark steel barrel band
            if light > 0.35:
                px[x, y] = steel[4]
            elif light > 0.0:
                px[x, y] = steel[2]
            else:
                px[x, y] = steel[1]
        elif is_seam:
            px[x, y] = wood[2] if light > 0.2 else wood[1]
        else:
            if light > 0.52:
                px[x, y] = wood[6]
            elif light > 0.28:
                px[x, y] = wood[5]
            elif light > 0.02:
                px[x, y] = wood[4]
            elif light > -0.25:
                px[x, y] = wood[3]
            else:
                px[x, y] = wood[2]

    # Paint front wooden hoop / rope-laced counterhoop around the hide head
    for (x, y) in hide_rim:
        is_out = any((nx, ny) not in all_drum for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_out:
            px[x, y] = wood[0]
            continue
        # Hoop rim catches strong top-left light on upper-left & lower-right interior bevel
        ang = math.atan2(y - fcy, x - fcx)
        # Rope lacing / tension ears spaced around rim
        ear = (int(round((ang + math.pi) * 3.2)) % 2 == 0)
        if y < fcy and x < fcx + 2:
            px[x, y] = cream[4] if ear and ((x + y) % 3 == 0) else wood[5]
        elif x < fcx:
            px[x, y] = wood[4]
        else:
            px[x, y] = cream[2] if ear and ((x + y) % 3 == 0) else wood[2]

    # Paint slanted Cream Hide Front!
    # Because the drum tilts upward in its cradle, the hide catches warm top-left light across its face,
    # with a subtle recessed rim shadow under the upper-left wooden hoop and faint strike-wear ring in center.
    for (x, y) in hide_face:
        # Tuck shadow directly inside upper-left of wooden counterhoop
        if (x - 1, y) in hide_rim and (x, y - 1) in hide_rim:
            px[x, y] = cream[2]
            continue
        if (x, y - 1) in hide_rim and y < 12:
            px[x, y] = cream[3]
            continue

        dx = (x - 15.0) / 7.0
        dy = (y - 14.8) / 5.2
        r = math.sqrt(dx * dx + dy * dy)
        light = -dx * 0.28 - dy * 0.32

        # Center strike wear zone on calfskin hide (slightly warmer/darker tan ring around center)
        center_d = math.sqrt((x - 16.2) ** 2 + (y - 16.0) ** 2)
        if 1.8 <= center_d <= 2.9 and (x + y) % 2 == 0:
            px[x, y] = cream[4]
        elif light > 0.16:
            px[x, y] = cream[6]
        elif light > -0.12:
            px[x, y] = cream[5]
        elif light > -0.35:
            px[x, y] = cream[4]
        else:
            px[x, y] = cream[3]

    # 4. Front Oak Cradle cheeks, crossbar, and floor skids embracing the slanted drum!
    # Left front oak cradle arm & skid foot (x=3..10, y=15..26)
    # Right front oak cradle arm & skid foot (x=22..29, y=16..26)
    # Low front oak cradle tie-beam under the drum (x=8..24, y=22..25)
    cradle_front = set()

    # Left cradle cheek + notched horn holding drum + bottom runner foot
    for y in range(15, 26):
        for x in range(3, 10):
            # Upright horn at x=4..6 (y=15..24) + flared foot at y=22..25 (x=3..9)
            if (4 <= x <= 7 and 15 <= y <= 24) or (3 <= x <= 9 and 22 <= y <= 25):
                # Carve curved cradle notch on inner edge so drum sits snugly inside
                if x >= 7 and y <= 21:
                    continue
                cradle_front.add((x, y))

    # Right cradle cheek + notched horn + bottom runner foot
    for y in range(16, 26):
        for x in range(23, 30):
            if (25 <= x <= 28 and 16 <= y <= 24) or (23 <= x <= 29 and 22 <= y <= 25):
                if x <= 24 and y <= 21:
                    continue
                cradle_front.add((x, y))

    # Sturdy oak front cross-stretcher beam under drum belly (y=22..24, x=8..24)
    for y in range(22, 25):
        for x in range(8, 24):
            # Keep drum's lowest rim overlapping y=22 in middle (x=13..19) so drum rests IN cradle
            if y == 22 and 12 <= x <= 20:
                continue
            cradle_front.add((x, y))

    for (x, y) in cradle_front:
        is_out = any((nx, ny) not in cradle_front for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_out:
            # Top-facing flat ledges of oak cradle arms get dark-warm bevel or wood[0] outline
            if (x, y - 1) not in cradle_front and y in (15, 16, 22) and 4 <= x <= 27:
                px[x, y] = floorwood[0]
            else:
                px[x, y] = wood[0]
        else:
            # Show 3/4 top edge of oak horns & stretcher beam clearly!
            if (x, y - 2) not in cradle_front and y <= 23:
                px[x, y] = floorwood[5] if x < 18 else floorwood[4]
            elif x < 12:
                px[x, y] = floorwood[4] if y < 24 else floorwood[3]
            elif x < 22:
                px[x, y] = floorwood[3] if y == 23 else floorwood[2]
            else:
                px[x, y] = floorwood[2] if y < 24 else floorwood[1]

    # Wooden peg dowels on cradle joints
    px[5, 23] = wood[6]
    px[26, 23] = wood[4]

    # 5. Broad Oak Foot Treadle + Rocker Linkage + Padded Wooden Beater resting against cream hide!
    # - Broad treadle pedal board extends forward-left/center on the floor from the hinge axle
    #   under the cross-beam (y=24..30, x=9..20), angled slightly in 3/4 view with a wide flat top face
    #   (clearly showing top plane + 2px front thickness!).
    treadle = set()
    treadle_top = set()
    for y in range(24, 31):
        # Broad trapezoidal/rounded foot pedal board widening slightly toward the player's boot toe
        # Slanted slightly left-to-right for dynamic 3/4 readability
        half_w = 3.4 + (y - 24) * 0.28
        tcx = 14.2 - (y - 24) * 0.25
        for x in range(8, 21):
            if abs(x - tcx) <= half_w:
                if y == 30 and abs(x - tcx) > half_w - 1.0:
                    continue
                treadle.add((x, y))
                if y <= 28:
                    treadle_top.add((x, y))

    for (x, y) in treadle:
        is_out = any((nx, ny) not in treadle for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_out:
            if y == 24 and (x, y - 1) not in treadle:
                px[x, y] = floorwood[0]
            else:
                px[x, y] = wood[0]
            continue

        if y == 29:
            # Front vertical thickness of broad oak treadle board
            px[x, y] = floorwood[2] if x < 14 else floorwood[1]
        else:
            # Broad top plane of foot treadle with carved boot-grip grooves!
            if y in (26, 28) and 11 <= x <= 16:
                px[x, y] = floorwood[2]  # grip groove
            elif x < 14:
                px[x, y] = floorwood[5] if y <= 26 else floorwood[4]
            else:
                px[x, y] = floorwood[4] if y <= 26 else floorwood[3]

    # Iron rocker pivot bracket & axle connecting treadle heel (x=15..19, y=23..25) to beater shaft
    pivot_pts = [
        (16, 23), (17, 23), (18, 23),
        (16, 24), (17, 24), (18, 24), (19, 24),
        (17, 25), (18, 25)
    ]
    for (bx, by) in pivot_pts:
        if bx in (16, 19) or by == 25:
            px[bx, by] = steel[0]
        elif bx == 17 and by == 23:
            px[bx, by] = steel[5]
        else:
            px[bx, by] = steel[3]

    # Cast soft shadow of the wooden beater shaft & padded head onto the cream hide face!
    # Beater leans from pivot (18, 23) up-left to center of cream hide (16, 15)!
    for sy in range(14, 23):
        sx = 18 if sy >= 19 else 17
        # Shadow falls 1-2px right/down on the cream hide behind the angled shaft
        if (sx + 1, sy) in hide_face:
            px[sx + 1, sy] = cream[2]
        if (sx + 2, sy) in hide_face and sy >= 17:
            px[sx + 2, sy] = cream[3]

    # Contact shadow around where the fat padded beater head presses directly against the cream hide!
    # Beater head centered at (15.5, 14.5)
    for y in range(12, 18):
        for x in range(13, 20):
            if (x - 16.2) ** 2 + (y - 15.2) ** 2 <= 9.5:
                if (x, y) in hide_face:
                    px[x, y] = cream[1] if (x >= 16 and y >= 15) else cream[2]

    # Wooden beater shaft rising from rocker pivot (18, 23) up to padded mallet head (16, 17)
    shaft_cols = [
        # (x, y, color)
        (17, 22, wood[0]), (18, 22, wood[5]), (19, 22, wood[0]),
        (17, 21, wood[0]), (18, 21, wood[5]), (19, 21, wood[0]),
        (16, 20, wood[0]), (17, 20, wood[5]), (18, 20, wood[3]), (19, 20, wood[0]),
        (16, 19, wood[0]), (17, 19, wood[6]), (18, 19, wood[3]), (19, 19, wood[0]),
        (16, 18, wood[0]), (17, 18, wood[5]), (18, 18, wood[0]),
        (15, 17, wood[0]), (16, 17, wood[5]), (17, 17, wood[3]), (18, 17, wood[0]),
    ]
    for sx, sy, col in shaft_cols:
        px[sx, sy] = col

    # Plump padded wool/leather beater head resting snugly against the cream hide front!
    # Using kinari + brick/red tie collar so the soft padded mallet head pops clearly against the cream hide!
    # Wait: let's check description: "a padded wooden beater resting against its cream hide front"
    # Using kinari (warm off-white/taupe felt) with dark kinari[0] outline + red/leather cinch cord at neck
    # gives crisp contrast against cream[4..6] hide while clearly reading as padded felt/lambswool!
    beater_head = set()
    for y in range(11, 17):
        for x in range(12, 19):
            dx = (x - 15.2) / 3.1
            dy = (y - 13.8) / 2.6
            if dx * dx + dy * dy <= 1.0:
                beater_head.add((x, y))

    for (x, y) in beater_head:
        is_out = any((nx, ny) not in beater_head for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_out:
            px[x, y] = kinari[0]
        else:
            # Puffed padded wool/leather ball lit from top-left
            if x <= 14 and y <= 13:
                px[x, y] = PAL["white"][6]
            elif x <= 15 and y <= 14:
                px[x, y] = kinari[5]
            elif x <= 16 and y <= 15:
                px[x, y] = kinari[3]
            else:
                px[x, y] = kinari[2]

    # Gathered leather/cord cinch collar & wooden button cap at base/top of padded beater head
    px[15, 16] = PAL["brick"][2]
    px[16, 16] = PAL["brick"][4]
    px[17, 16] = PAL["brick"][1]
    # Small wooden finial peg peeking at top-front of beater pad
    px[14, 12] = kinari[5]
    px[15, 12] = PAL["white"][6]

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bread-ring-cushion": (draw_bread_ring_cushion(), (32, 16)),
        "fa-onion-soup-tureen": (draw_onion_soup_tureen(), (32, 32)),
        "fa-tavern-mallet-drum": (draw_tavern-mallet_drum() if False else draw_tavern_mallet_drum(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size {img.size} != expected {expected_size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()