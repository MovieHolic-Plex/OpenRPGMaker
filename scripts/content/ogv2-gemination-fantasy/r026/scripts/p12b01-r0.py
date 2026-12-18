import sys
import os
import math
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def set_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, col)

def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                set_px(img, x, y, col)

def draw_fa_barrel_stove_shell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kuro = PAL["kuro"]      # Cast iron stove shell
    steel = PAL["steel"]    # Stovepipe section
    wood = PAL["wood"]      # Wooden workshop cradle
    cedar = PAL["cedar"]    # Light wood highlights
    asph = PAL["asphalt"]   # Soft ground contact shadow

    # 1. Ground contact shadows (opaque dark asphalt ramp)
    fill_ellipse(img, 11.5, 28.2, 10.5, 2.5, asph[1])
    fill_ellipse(img, 12.0, 28.5, 9.0, 1.8, asph[0])
    fill_ellipse(img, 26.2, 27.2, 4.6, 2.3, asph[1])
    fill_ellipse(img, 26.2, 27.4, 3.6, 1.6, asph[0])

    # 2. Wooden Cradle - Back cross-beam & chocks (visible slightly behind/under stove)
    # Left back chock top corner peeking out on left
    fill_rect(img, 2, 18, 4, 21, wood[0])
    set_px(img, 3, 19, wood[4])
    set_px(img, 3, 20, wood[3])

    # Connecting side timber rails (left and right sides running front-to-back in 3/4 view)
    # Left side rail
    for i in range(4):
        x = 2 + i
        y_top = 22 + (i // 2)
        set_px(img, x, y_top - 1, wood[0])
        set_px(img, x, y_top, wood[5])      # Top plane of side rail
        set_px(img, x, y_top + 1, wood[3])  # Front/outer face
        set_px(img, x, y_top + 2, wood[1])
        set_px(img, x, y_top + 3, wood[0])

    # Right side rail (under right side of stove)
    for i in range(4):
        x = 18 + i
        y_top = 23 - (i // 2)
        set_px(img, x, y_top - 1, wood[0])
        set_px(img, x, y_top, wood[4])
        set_px(img, x, y_top + 1, wood[2])
        set_px(img, x, y_top + 2, wood[1])
        set_px(img, x, y_top + 3, wood[0])

    # 3. Pot-bellied Cast Iron Stove Body (no legs, smooth rounded front without grill/vent)
    # Build vertical profile row-by-row for a distinctly bulbous pot-belly silhouette
    # Center X = 11.5, Y spans 4..25
    stove_cx = 11.5
    # Define half-widths per Y row from top shoulder down to rounded bottom belly
    row_radii = {
        5: 5.5,
        6: 7.0,
        7: 8.0,
        8: 8.6,
        9: 9.0,
        10: 9.3,
        11: 9.5,
        12: 9.8,
        13: 10.2,  # Upper belly seam
        14: 10.5,  # Widest pot-belly bulge
        15: 10.6,
        16: 10.5,
        17: 10.3,
        18: 9.9,
        19: 9.4,
        20: 8.8,
        21: 8.0,
        22: 7.0,
        23: 5.6,
        24: 3.8,
    }

    # First construct body mask
    stove_mask = set()
    for y, r in row_radii.items():
        x_min = int(math.ceil(stove_cx - r))
        x_max = int(math.floor(stove_cx + r))
        for x in range(x_min, x_max + 1):
            stove_mask.add((x, y))

    # Add 1px top & bottom outline caps
    for (x, y) in list(stove_mask):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            pass

    # Render cast iron volume with top-left light source (no grill/face on front!)
    # Light center around (8.0, 9.5)
    for (x, y) in stove_mask:
        # Check if boundary of stove_mask -> outline in kuro[0]
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in stove_mask:
                is_edge = True
                break
        if is_edge:
            set_px(img, x, y, kuro[0])
            continue

        # Normalized coordinates for 3D spherical/pot-belly shading
        nx = (x - stove_cx) / 10.5
        ny = (y - 14.5) / 10.0

        # Top plane zone vs front belly zone (3/4 top-down view: y=5..11 is top dome/shoulder)
        # Light direction from top-left (-0.55, -0.65, 0.52)
        nz_sq = max(0.05, 1.0 - nx * nx * 0.85 - ny * ny * 0.75)
        nz = math.sqrt(nz_sq)
        dot = (-0.52 * nx) + (-0.60 * ny) + (0.61 * nz)

        if dot > 0.74:
            col = kuro[5]
        elif dot > 0.58:
            col = kuro[4]
        elif dot > 0.36:
            col = kuro[3]
        elif dot > 0.12:
            col = kuro[2]
        else:
            col = kuro[1]

        set_px(img, x, y, col)

    # Specular sheen on top-left cast-iron shoulder & pot-belly curve
    for px, py in [(7, 8), (8, 8), (6, 9), (7, 9), (6, 12), (7, 13)]:
        if (px, py) in stove_mask:
            set_px(img, px, py, kuro[6])

    # Cast-iron horizontal molding rib / belly seam (curved in 3/4 perspective, unbroken smooth iron)
    # Curve dips down in front center: y_rib(x) = 13 + round(1.8 * sqrt(1 - ((x-11.5)/10.5)^2))
    for x in range(2, 22):
        dx = (x - stove_cx) / 10.6
        if abs(dx) < 0.96:
            y_rib = int(round(12.6 + 2.1 * math.sqrt(1.0 - dx * dx)))
            if (x, y_rib) in stove_mask and (x, y_rib + 1) in stove_mask:
                # Avoid overwriting outer outline
                if img.getpixel((x, y_rib)) != kuro[0]:
                    # Top highlight of raised cast rib
                    if x < 10:
                        set_px(img, x, y_rib, kuro[5])
                    elif x < 16:
                        set_px(img, x, y_rib, kuro[4])
                    else:
                        set_px(img, x, y_rib, kuro[3])
                if img.getpixel((x, y_rib + 1)) != kuro[0]:
                    # Under-shadow of raised cast rib
                    if x < 13:
                        set_px(img, x, y_rib + 1, kuro[1])
                    else:
                        set_px(img, x, y_rib + 1, kuro[0])

    # Second subtle upper shoulder collar ring (3/4 ellipse around top plane)
    for x in range(4, 20):
        dx = (x - stove_cx) / 8.2
        if abs(dx) <= 1.0:
            y_col = int(round(8.2 + 2.2 * math.sqrt(1.0 - dx * dx)))
            if (x, y_col) in stove_mask and img.getpixel((x, y_col)) != kuro[0]:
                set_px(img, x, y_col, kuro[4] if x < 13 else kuro[2])

    # 4. Open Round Top Hole / Neck Collar on top plane of stove (3/4 perspective ellipse)
    # Top plane sits clearly at y=4..10. Draw raised cast-iron lip and deep dark hollow interior.
    hole_cx, hole_cy = 11.5, 6.8
    # Outer collar rim
    for y in range(3, 11):
        for x in range(6, 18):
            dx = (x - hole_cx) / 5.2
            dy = (y - hole_cy) / 3.1
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.68:
                    # Raised collar rim
                    if y <= 5 and x <= 13:
                        set_px(img, x, y, kuro[5])
                    elif y >= 9 or x >= 15:
                        set_px(img, x, y, kuro[1])
                    else:
                        set_px(img, x, y, kuro[3])
                else:
                    # Open hollow interior of stove!
                    # Back inner wall catches faint top-left rim shadow, deep pitch dark inside
                    if dy > -0.35 and dy < 0.2 and dx > 0.1:
                        set_px(img, x, y, kuro[1])  # Inner right wall thickness
                    else:
                        set_px(img, x, y, kuro[0])  # Deep dark interior cavity

    # Crisp outer top edge outline for the raised neck lip protruding slightly at very top (y=3..4)
    for x in range(8, 16):
        set_px(img, x, 3, kuro[0])
    set_px(img, 7, 4, kuro[0])
    set_px(img, 16, 4, kuro[0])
    # Highlight on front-left rim of open hole so opening reads unmistakably
    for px, py in [(8, 8), (9, 9), (10, 9), (11, 9), (12, 9)]:
        set_px(img, px, py, kuro[5])
    set_px(img, 7, 7, kuro[4])
    set_px(img, 15, 7, kuro[2])
    # Ensure center of hole is unmistakably dark hollow
    for y in range(5, 8):
        for x in range(9, 15):
            if (x - 11.5) ** 2 / 9.0 + (y - 6.5) ** 2 / 2.6 <= 1.0:
                set_px(img, x, y, kuro[0])
    # Subtle inner back wall gleam just under back rim to show hollow cylinder depth
    set_px(img, 12, 5, kuro[1])
    set_px(img, 13, 5, kuro[1])
    set_px(img, 13, 6, kuro[1])

    # 5. Front Wooden Cradle Beam & Angled Chock Blocks (supporting the legless belly in front)
    # Front horizontal timber beam spanning x=3..20, y=24..28 with angled cradle chocks at ends
    # Left chock block (x=3..7, cradles left lower curve of pot-belly)
    # Right chock block (x=16..20, cradles right lower curve of pot-belly)
    cradle_mask = set()
    # Main front timber cross-beam (x=3..20, y=24..28)
    for y in range(24, 29):
        for x in range(3, 21):
            cradle_mask.add((x, y))
    # Left angled chock block rising up to cradle stove belly
    for y in range(20, 25):
        x_end = 7 - (24 - y) // 2
        for x in range(3, x_end + 2):
            cradle_mask.add((x, y))
    # Right angled chock block rising up to cradle stove belly
    for y in range(20, 25):
        x_start = 16 + (24 - y) // 2
        for x in range(x_start - 1, 21):
            cradle_mask.add((x, y))

    # Carve out smooth V-notch in the middle top of the front cradle beam where the belly sits
    for x in range(7, 17):
        if (x, 24) in cradle_mask and (x, 23) in stove_mask:
            pass  # overlaps slightly in front of bottom-most stove pixels

    # Paint wooden cradle with clear 3/4 top planes & wood grain front face
    for (x, y) in cradle_mask:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in cradle_mask:
                is_edge = True
                break
        if is_edge:
            set_px(img, x, y, wood[0])
        else:
            # Top plane of chocks and exposed top edge of front beam
            if (x, y - 1) not in cradle_mask or (x, y - 2) not in cradle_mask and y <= 25:
                # Top bevel / top face of wood
                if x < 14:
                    set_px(img, x, y, cedar[4] if x < 8 else wood[6])
                else:
                    set_px(img, x, y, wood[5])
            elif y == 25:
                # Upper front face
                set_px(img, x, y, wood[5] if x < 13 else wood[4])
            elif y == 26:
                # Mid front face with subtle wood grain
                if x in (6, 7, 12, 13, 17):
                    set_px(img, x, y, wood[3])
                else:
                    set_px(img, x, y, wood[4] if x < 15 else wood[3])
            elif y == 27:
                # Lower shaded face of timber
                set_px(img, x, y, wood[2] if x < 15 else wood[1])

    # Re-sharpen junction where dark iron belly rests inside the wooden cradle V-chocks
    for x in range(8, 16):
        set_px(img, x, 24, wood[0])
        set_px(img, x, 25, wood[5] if x < 13 else wood[4])
    # Top flat planes on left and right wooden chock blocks
    set_px(img, 4, 21, cedar[4])
    set_px(img, 5, 21, wood[6])
    set_px(img, 4, 22, wood[5])
    set_px(img, 5, 22, wood[4])
    set_px(img, 6, 23, wood[5])

    set_px(img, 18, 21, wood[5])
    set_px(img, 19, 21, wood[5])
    set_px(img, 18, 22, wood[4])
    set_px(img, 19, 22, wood[3])
    set_px(img, 17, 23, wood[4])

    # End-grain / joint pegs on front cradle beam (adds crisp wooden workshop detail, not a face)
    set_px(img, 5, 26, wood[2])
    set_px(img, 18, 26, wood[1])

    # 6. Stovepipe Section Standing Beside It (right side: x=22..30, y=13..27)
    # Vertical sheet-metal / steel flue pipe section with 3/4 open top ellipse and longitudinal seam
    pipe_x0, pipe_x1 = 22, 30
    pipe_cx = 26.0
    pipe_top_cy = 15.0
    pipe_bot_cy = 25.5

    pipe_mask = set()
    # Cylinder body
    for y in range(15, 26):
        for x in range(pipe_x0, pipe_x1 + 1):
            pipe_mask.add((x, y))
    # Top ellipse cap
    for y in range(13, 18):
        for x in range(pipe_x0, pipe_x1 + 1):
            dx = (x - pipe_cx) / 4.3
            dy = (y - pipe_top_cy) / 2.2
            if dx * dx + dy * dy <= 1.0:
                pipe_mask.add((x, y))
    # Rounded bottom rim in 3/4 view
    for y in range(24, 28):
        for x in range(pipe_x0, pipe_x1 + 1):
            dx = (x - pipe_cx) / 4.3
            dy = (y - pipe_bot_cy) / 2.0
            if dx * dx + dy * dy <= 1.0:
                pipe_mask.add((x, y))

    # Paint stovepipe body using steel ramp (distinct cooler metallic sheet steel beside dark cast iron)
    for (x, y) in pipe_mask:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in pipe_mask:
                is_edge = True
                break
        if is_edge:
            set_px(img, x, y, steel[0])
            continue

        # Cylindrical horizontal shading (light from top-left)
        if x == 23:
            col = steel[4]
        elif x == 24:
            col = steel[5]  # Bright vertical highlight strip
        elif x == 25:
            col = steel[4]
        elif x == 26:
            col = steel[3]
        elif x == 27:
            col = steel[2]
        elif x == 28:
            col = steel[1]
        else:
            col = steel[1]
        set_px(img, x, y, col)

    # Crimped bead ring near top/bottom of stovepipe section
    for x in range(23, 30):
        y_ring = 19 if x in (23, 29) else 20
        if (x, y_ring) in pipe_mask and img.getpixel((x, y_ring)) != steel[0]:
            set_px(img, x, y_ring, steel[5] if x <= 25 else steel[3])
        if (x, y_ring + 1) in pipe_mask and img.getpixel((x, y_ring + 1)) != steel[0]:
            set_px(img, x, y_ring + 1, steel[1])

    # Vertical lock-seam line down the stovepipe
    for y in range(18, 26):
        set_px(img, 27, y, steel[1])

    # Open hollow top of the stovepipe section (3/4 ellipse opening)
    for y in range(13, 18):
        for x in range(22, 31):
            dx = (x - pipe_cx) / 4.2
            dy = (y - pipe_top_cy) / 2.1
            d = dx * dx + dy * dy
            if d <= 1.0:
                if (x, y) not in pipe_mask:
                    continue
                # Outer outline preserved
                is_edge = any((x + ox, y + oy) not in pipe_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if is_edge:
                    set_px(img, x, y, steel[0])
                elif d > 0.52:
                    # Thin sheet-metal top rim highlight
                    set_px(img, x, y, steel[6] if (x <= 26 and y >= 15) else steel[4])
                else:
                    # Hollow inside of pipe: shaded inner wall on right, dark on left
                    set_px(img, x, y, steel[0] if x <= 26 else steel[1])

    # Extra crisp rim pixels on front lip of stovepipe opening
    set_px(img, 24, 16, steel[6])
    set_px(img, 25, 17, steel[5])
    set_px(img, 26, 17, steel[5])
    set_px(img, 27, 16, steel[4])
    # Hollow center pixels of stovepipe
    for hx in range(24, 29):
        set_px(img, hx, 15, steel[0] if hx <= 26 else steel[1])
    set_px(img, 25, 14, steel[0])
    set_px(img, 26, 14, steel[0])
    set_px(img, 27, 14, steel[1])

    return img

def verify_sprite(img, expected_size=(32, 32)):
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"Expected mode RGBA, got {img.mode}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette")

def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-barrel-stove-shell"
    img = draw_fa_barrel_stove_shell()
    verify_sprite(img, (32, 32))
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, "PNG")

if __name__ == "__main__":
    main()