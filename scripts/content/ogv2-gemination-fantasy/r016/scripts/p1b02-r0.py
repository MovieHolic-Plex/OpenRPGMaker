import sys
import os
import math
import random
from PIL import Image, ImageDraw

PALETTE_JSON = {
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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {
    name: [hex_to_rgba(c) for c in colors]
    for name, colors in PALETTE_JSON.items()
}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse_exact(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if 0 <= x < img.width and 0 <= y < img.height:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    img.putpixel((x, y), color)


def validate_image(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: Invalid mode or size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: Off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_wire_spool():
    """
    fa-forge-wire-spool: 32x32 px.
    Bright copper wire bulges between two broad wooden spool ends,
    with a square axle hole in the near disc and a timber wedge beneath its rim.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    copper = PAL["orange"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on ground
    fill_ellipse_exact(img, 16, 28, 12.5, 2.5, ink[0])
    fill_ellipse_exact(img, 16, 27.5, 10.5, 1.8, ink[1])

    # 2. Far wooden spool flange (shifted back/up-right in 3/4 view)
    # Center around (19, 13), broad circular/slightly elliptical disc
    far_cx, far_cy, far_rx, far_ry = 19.5, 13.5, 8.8, 9.5
    for y in range(2, 26):
        for x in range(8, 30):
            dx = (x - far_cx) / far_rx
            dy = (y - far_cy) / far_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Edge outline
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    ndx = (nx - far_cx) / far_rx
                    ndy = (ny - far_cy) / far_ry
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put_px(img, x, y, wood[0])
                else:
                    # Top-left rim thickness vs darker inner face
                    if y < far_cy - 4 and x < far_cx + 3:
                        put_px(img, x, y, wood[5])
                    elif y < far_cy:
                        put_px(img, x, y, wood[4])
                    elif x > far_cx + 3 or y > far_cy + 4:
                        put_px(img, x, y, wood[2])
                    else:
                        put_px(img, x, y, wood[3])

    # 3. Bulging bright copper wire wound tightly between far and near flanges
    # Spans roughly from near center (12.5, 17.5) to far center (19.5, 13.5)
    # Bulges out thick (almost reaching flange radius!)
    for step in range(28, -1, -1):
        t = step / 28.0
        w_cx = 12.5 + t * (19.5 - 12.5)
        w_cy = 17.0 + t * (13.5 - 17.0)
        # Barrel bulge in the middle of the spool
        bulge = 1.0 + 0.16 * math.sin(t * math.pi)
        w_rx = 7.3 * bulge
        w_ry = 7.9 * bulge
        strand_idx = int(t * 9)

        for y in range(int(w_cy - w_ry - 1), int(w_cy + w_ry + 2)):
            for x in range(int(w_cx - w_rx - 1), int(w_cx + w_rx + 2)):
                dx = (x - w_cx) / w_rx
                dy = (y - w_cy) / w_ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Check outer silhouette of the wire drum
                    if d2 > 0.84:
                        put_px(img, x, y, copper[0])
                    else:
                        # Lighting along cylinder normal (top-left light: -dx - dy)
                        light = (-dx * 0.45 - dy * 0.85)
                        # Ribbed strand groove modulation
                        groove = -0.18 if (step % 4 == 0) else (0.08 if (step % 4 == 2) else 0.0)
                        val = light + groove
                        if val > 0.52:
                            col = copper[5]
                        elif val > 0.25:
                            col = copper[4]
                        elif val > -0.10:
                            col = copper[3]
                        elif val > -0.45:
                            col = copper[2]
                        else:
                            col = copper[1]
                        put_px(img, x, y, col)

    # Extra crisp copper wire strand highlights & wrap lines across top plane
    for k in range(5):
        sx = 12 + k * 2
        sy = 9 - (k // 2)
        put_px(img, sx, sy, copper[5])
        put_px(img, sx + 1, sy + 1, copper[4])
        put_px(img, sx + 2, sy + 3, copper[3])
    # Loose trailing copper wire tip tucked near front-right
    put_px(img, 20, 18, copper[0])
    put_px(img, 21, 18, copper[4])
    put_px(img, 22, 19, copper[5])
    put_px(img, 22, 20, copper[3])
    put_px(img, 21, 20, copper[0])

    # 4. Near wooden spool flange (3/4 view showing rim thickness + broad front disc)
    # Rim thickness ring shifted 2px back-right from front face
    near_cx, near_cy, near_rx, near_ry = 11.5, 17.5, 8.8, 9.6
    rim_cx, rim_cy = 13.2, 16.5

    # Draw wooden rim thickness first
    for y in range(5, 29):
        for x in range(2, 24):
            dx = (x - rim_cx) / near_rx
            dy = (y - rim_cy) / near_ry
            if dx * dx + dy * dy <= 1.0:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - rim_cx) / near_rx) ** 2 + ((ny - rim_cy) / near_ry) ** 2 > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put_px(img, x, y, wood[0])
                else:
                    light = -(x - rim_cx) / near_rx * 0.4 - (y - rim_cy) / near_ry * 0.85
                    if light > 0.35:
                        put_px(img, x, y, wood[6])
                    elif light > 0.0:
                        put_px(img, x, y, wood[5])
                    elif light > -0.35:
                        put_px(img, x, y, wood[3])
                    else:
                        put_px(img, x, y, wood[1])

    # Draw near broad wooden disc face
    for y in range(6, 29):
        for x in range(2, 22):
            dx = (x - near_cx) / near_rx
            dy = (y - near_cy) / near_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - near_cx) / near_rx) ** 2 + ((ny - near_cy) / near_ry) ** 2 > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    # Top-right transition between face and rim gets crisp highlight/bevel, outer edge gets wood[0]
                    in_rim = (((x + 1 - rim_cx) / near_rx) ** 2 + ((y - 1 - rim_cy) / near_ry) ** 2 <= 0.92)
                    if in_rim and (dx > -0.3 and dy < 0.4):
                        put_px(img, x, y, wood[6] if dy < -0.1 else wood[2])
                    else:
                        put_px(img, x, y, wood[0])
                else:
                    # Plank grain lines & 3/4 shading on the flat disc face
                    light = -dx * 0.45 - dy * 0.55
                    grain = math.sin((y - x * 0.25) * 1.3) * 0.14
                    # plank seam
                    is_seam = (y - int(x * 0.2)) in (13, 19)
                    if is_seam:
                        col = wood[2] if light > -0.2 else wood[1]
                    else:
                        v = light + grain
                        if v > 0.38:
                            col = wood[6]
                        elif v > 0.10:
                            col = wood[5]
                        elif v > -0.22:
                            col = wood[4]
                        else:
                            col = wood[3]
                    put_px(img, x, y, col)

    # Reinforcing inner wooden hub collar around axle hole
    for y in range(14, 22):
        for x in range(8, 16):
            dx = (x - 11.5) / 3.8
            dy = (y - 17.5) / 4.0
            d2 = dx * dx + dy * dy
            if 0.55 <= d2 <= 1.0:
                if dx + dy < 0:
                    put_px(img, x, y, wood[6])
                else:
                    put_px(img, x, y, wood[2])

    # 5. Square axle hole in the near disc (clearly visible square aperture with inner depth)
    # Center around (11, 17)-(12, 18), 4x4 interior + 1px bevel/outline
    hx0, hy0, hx1, hy1 = 9, 15, 13, 19
    for y in range(hy0, hy1 + 1):
        for x in range(hx0, hx1 + 1):
            if x == hx0 or x == hx1 or y == hy0 or y == hy1:
                # Rim of the square hole: dark top/left lip, lit bottom/right catch-light
                if x == hx1 and y > hy0:
                    put_px(img, x, y, wood[5])
                elif y == hy1 and x > hx0:
                    put_px(img, x, y, wood[5])
                else:
                    put_px(img, x, y, wood[0])
            else:
                # Inside the square hole: tunnel depth
                if x == hx0 + 1 or y == hy0 + 1:
                    put_px(img, x, y, wood[0])
                else:
                    put_px(img, x, y, wood[1])

    # Small iron bolts/dowels on the wooden spool face
    for bx, by in ((6, 15), (16, 19), (11, 11), (11, 23)):
        put_px(img, bx, by, wood[1])
        put_px(img, bx, by - 1, wood[5])

    # 6. Timber wedge (chock) tucked tightly beneath the near rim (front-right/bottom)
    # Using cedar ramp so it reads distinctly as a lighter sawn timber wedge against dark wood spool
    # Top sloped face of wedge: slopes up toward the spool rim (left/up), front vertical triangular cheek
    draw = ImageDraw.Draw(img)
    # Wedge coordinates around x=14..24, y=23..29
    # Sloped top plane of timber chock
    top_poly = [(14, 25), (18, 23), (24, 26), (20, 28)]
    # Front/side face of timber chock
    front_poly = [(14, 25), (20, 28), (20, 29), (13, 28)]
    right_poly = [(20, 28), (24, 26), (24, 28), (20, 29)]

    draw.polygon(top_poly, fill=cedar[5])
    draw.polygon(front_poly, fill=cedar[3])
    draw.polygon(right_poly, fill=cedar[2])

    # Outline and crisp pixel detail on the timber wedge
    wedge_pixels = set()
    for y in range(22, 31):
        for x in range(12, 26):
            c = img.getpixel((x, y))
            if c in cedar:
                wedge_pixels.add((x, y))

    # Add clean cedar[0] outline around wedge
    for (x, y) in list(wedge_pixels):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in wedge_pixels:
                # Keep interior contact against spool crisp dark cedar[0]
                put_px(img, x, y, cedar[0])
                break

    # Refine wedge interior shading & wood grain so it pops cleanly
    for x in range(15, 23):
        # Sloped upper plane highlight
        if 16 <= x <= 20:
            put_px(img, x, 25, cedar[5])
        if 17 <= x <= 19:
            put_px(img, x, 24, cedar[6])
    put_px(img, 15, 26, cedar[4])
    put_px(img, 16, 26, cedar[5])
    put_px(img, 17, 26, cedar[5])
    put_px(img, 18, 26, cedar[4])
    put_px(img, 19, 27, cedar[6])  # front corner ridge highlight
    put_px(img, 18, 27, cedar[4])
    put_px(img, 17, 27, cedar[3])
    put_px(img, 15, 27, cedar[3])
    put_px(img, 21, 27, cedar[2])
    put_px(img, 22, 27, cedar[2])

    # Second smaller chock shadow tuck on far-left bottom for stability
    put_px(img, 6, 27, cedar[0])
    put_px(img, 7, 27, cedar[3])
    put_px(img, 8, 27, cedar[2])
    put_px(img, 6, 28, cedar[0])
    put_px(img, 7, 28, cedar[0])
    put_px(img, 8, 28, cedar[0])

    return img


def draw_swage_block():
    """
    fa-forge-swage-block: 32x32 px.
    A squat blue-black iron block has a square hole and a round hole through
    its polished top, with deep semicircular notches cut along the front edge.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    # Kawara & kuro provide authentic blue-black forged iron shades
    iron = PAL["kawara"]  # 8 shades: #1b1a33 (dark blue-black) -> #d2d2cc (bright specular)
    kuro = PAL["kuro"]    # deeper blue-black shadows #14121f -> #b9bdbc
    ink = PAL["ink"]

    # 1. Soft ground contact shadow under the heavy iron block
    for y in range(25, 30):
        for x in range(2, 30):
            dx = (x - 16.0) / 13.8
            dy = (y - 26.8) / 2.6
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, ink[0] if dy > 0.2 else ink[1])

    # 3/4 Top-Down Block Geometry (strict 3/4 box with slight perspective depth on right cheek, NOT isometric diamond):
    # Top polished plane: y = 6..16 (11 px tall, ~39% of block height 6..26)
    # Back edge: y = 6, x = 6..27
    # Front edge: y = 16, x = 3..25
    # Right side cheek visible: x goes from 25 (front) to 28 (back), giving solid 3D mass
    # Front vertical face: y = 16..26 (10 px tall)

    # Helper for block bounds:
    # Left slant from (6, 6) down-left to (3, 16)
    # Right slant from (28, 6) down-left to (25, 16)
    def left_x_at_top(y):
        return int(round(6 - (y - 6) * 3.0 / 10.0))

    def right_x_at_top(y):
        return int(round(28 - (y - 6) * 3.0 / 10.0))

    # Semicircular notches cut along the front edge (and continuing vertically as half-round swage grooves down the front face!)
    # Three distinct semicircular swage notches along front edge:
    # Small left (cx=7, r=2.0), Large center (cx=14, r=3.0), Medium right (cx=21, r=2.2)
    notches = [
        (7.5, 1.8),
        (14.0, 2.8),
        (20.5, 2.0),
    ]

    def notch_depth_at_x(x):
        """How many pixels into the top plane (up from y=16) the semicircular notch cuts at column x."""
        for ncx, nr in notches:
            dx = abs(x - ncx)
            if dx <= nr:
                # Semicircle recessed into top plane (scaled slightly by 3/4 foreshortening ~0.75)
                dy = math.sqrt(max(0.0, nr * nr - dx * dx)) * 0.85
                return int(round(dy)), ncx, nr
        return 0, None, None

    # 2. Draw Right Side Face (shaded dark blue-black iron, y from back corner down to bottom)
    for y in range(6, 27):
        if y <= 16:
            rx_front = right_x_at_top(y)
            x_start = rx_front
            x_end = 28
        else:
            x_start = 25
            # Bottom right tapers up from (25, 26) to (28, 16)
            x_end = int(round(28 - (y - 16) * 3.0 / 10.0))
        for x in range(x_start, x_end + 1):
            if x == x_end or y == 26 or (y == 6 and x == 28):
                put_px(img, x, y, kuro[0])
            else:
                # Subtle vertical side groove (swage side indentation)
                if 10 <= y <= 21 and x == x_start + 1:
                    put_px(img, x, y, iron[1])
                else:
                    put_px(img, x, y, iron[2] if y < 15 else iron[1])

    # 3. Draw Front Vertical Face (y = 16..26, x = 3..25)
    # Features vertical half-cylinder swage channels matching the semicircular front-edge notches,
    # plus V-notches along the bottom edge typical of blacksmith swage blocks.
    bottom_notches = [(7.5, 1.3), (14.0, 1.6), (20.5, 1.3)]

    for x in range(3, 26):
        ndepth, ncx, nr = notch_depth_at_x(x)
        y_top_edge = 16 - ndepth

        # Check bottom arch cutout for feet/bottom swages
        b_cut = 0
        for bcx, br in bottom_notches:
            if abs(x - bcx) <= br:
                b_cut = 1

        y_bot_edge = 26 - b_cut

        for y in range(y_top_edge, y_bot_edge + 1):
            if x == 3 or x == 25 or y == y_bot_edge:
                put_px(img, x, y, kuro[0])
                continue

            if ndepth > 0 and ncx is not None:
                # Inside a concave semicircular vertical swage groove!
                # Normal points inward: left wall of notch faces right (away from top-left light -> dark),
                # right wall of notch faces left (catches top-left light -> brighter!)
                rel = (x - ncx) / nr  # -1 (left wall) to +1 (right wall)
                if y == y_top_edge:
                    put_px(img, x, y, kuro[0])  # crisp recessed lip outline
                elif rel < -0.35:
                    put_px(img, x, y, kuro[1])  # deep shadow on left inner wall
                elif rel < 0.15:
                    put_px(img, x, y, iron[1] if y > 21 else iron[2])
                elif rel < 0.65:
                    put_px(img, x, y, iron[3] if y < 22 else iron[2])
                else:
                    put_px(img, x, y, iron[4] if y < 21 else iron[3])  # specular catch on right inner wall
            else:
                # Flat vertical front face between semicircular notches
                if y == 16:
                    # Sharp polished front bevel highlight!
                    put_px(img, x, y, iron[6] if x < 18 else iron[5])
                elif y == 17:
                    put_px(img, x, y, iron[4] if x < 16 else iron[3])
                elif y < 22:
                    # Subtle hammered iron texture
                    tex = ((x * 7 + y * 13) % 5 == 0)
                    put_px(img, x, y, iron[3] if (x < 17 and not tex) else iron[2])
                else:
                    put_px(img, x, y, iron[1] if y > 24 else iron[2])

    # 4. Draw Polished Top Plane (y = 6..16) excluding the front semicircular notches
    for y in range(6, 17):
        lx = left_x_at_top(y)
        rx = right_x_at_top(y)
        for x in range(lx, rx + 1):
            ndepth, ncx, nr = notch_depth_at_x(x)
            front_y_here = 16 - ndepth
            if y > front_y_here:
                continue  # Carved away by semicircular front-edge notch

            # Outline borders of top plane
            if y == 6 or x == lx:
                put_px(img, x, y, kuro[0])
            elif x == rx:
                # Right top ridge bevel separating top plane from dark right face
                put_px(img, x, y, iron[3] if y > 7 else kuro[0])
            elif y == front_y_here:
                if ndepth > 0:
                    # Curved rim of semicircular notch along the polished top
                    rel = (x - ncx) / nr
                    put_px(img, x, y, kuro[0] if rel < 0.2 else iron[6])
                else:
                    # Front lip highlight
                    put_px(img, x, y, iron[6] if x < 18 else iron[5])
            else:
                # Polished blue-black metallic sheen across top face (diagonal specular band from top-left)
                diag = (x - lx) * 0.7 + (y - 6) * 1.3
                if y == 7 and x < rx - 1:
                    col = iron[6]  # bright top-left bevel catch-light
                elif 7.5 <= diag <= 11.5:
                    col = iron[6]  # bright polished steel-blue reflection band
                elif 5.0 <= diag <= 15.0:
                    col = iron[5]
                elif diag < 5.0:
                    col = iron[5]
                elif diag < 20.0:
                    col = iron[4]
                else:
                    col = iron[3]
                put_px(img, x, y, col)

    # Extra crisp specular gleam pixels on polished top surface
    put_px(img, 7, 7, iron[7])
    put_px(img, 8, 7, iron[7])
    put_px(img, 6, 8, iron[6])
    put_px(img, 11, 15, iron[7])
    put_px(img, 18, 15, iron[6])

    # 5. Through-Holes in the Polished Top:
    # Left: Square hardy/punch hole (around x=8..13, y=8..12)
    sq_x0, sq_y0, sq_x1, sq_y1 = 8, 8, 13, 12
    for y in range(sq_y0, sq_y1 + 1):
        for x in range(sq_x0, sq_x1 + 1):
            if y == sq_y0 or x == sq_x0:
                # Top & left inner edge outline
                put_px(img, x, y, kuro[0])
            elif y == sq_y1 or x == sq_x1:
                # Bottom & right rim catches top-left light sharply!
                put_px(img, x, y, iron[7] if (x == sq_x1 and y == sq_y1) else iron[6])
            else:
                # Interior vertical shaft walls of the square hole:
                # Back/top wall (y == sq_y0 + 1) and left wall (x == sq_x0 + 1) are visible in 3/4 view or deep void
                if y == sq_y0 + 1:
                    put_px(img, x, y, iron[2])  # inner back wall thickness
                elif x == sq_x0 + 1:
                    put_px(img, x, y, iron[1])  # inner left wall shadow
                else:
                    put_px(img, x, y, kuro[0])  # deep dark shaft through block

    # Right: Round pritchel/swage hole (around cx=20.0, cy=10.2, rx=3.1, ry=2.4 for 3/4 foreshortening)
    rcx, rcy, rrx, rry = 20.0, 10.2, 3.1, 2.4
    for y in range(7, 14):
        for x in range(16, 25):
            dx = (x - rcx) / rrx
            dy = (y - rcy) / rry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Check if rim pixel
                is_rim = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - rcx) / rrx) ** 2 + ((ny - rcy) / rry) ** 2 > 1.0:
                        is_rim = True
                        break
                if is_rim:
                    # Top-left rim dark, bottom-right rim bright polished highlight
                    if dx + dy > 0.25:
                        put_px(img, x, y, iron[6])
                    elif dx + dy > -0.2:
                        put_px(img, x, y, iron[3])
                    else:
                        put_px(img, x, y, kuro[0])
                else:
                    # Inside cylindrical bore: upper wall catches slight vertical wall tone, lower is deep void
                    if dy < -0.15:
                        put_px(img, x, y, iron[1])
                    else:
                        put_px(img, x, y, kuro[0])

    return img


def draw_coal_scuttle():
    """
    fa-forge-coal-scuttle: 32x32 px.
    A sloped black iron scuttle carries chunky coal under a rigid copper handle,
    with a long scoop-shaped mouth and a riveted near cheek.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]        # Black forged iron sheet: #14121f -> #b9bdbc
    asphalt = PAL["asphalt"]  # Chunky anthracite coal tones: #1c1a2c -> #787684
    copper = PAL["orange"]    # Rigid copper handle & rivets: #4a2028 -> #f6cc7c
    ink = PAL["ink"]

    # 1. Ground contact shadow beneath flared pedestal base & body
    fill_ellipse_exact(img, 16, 28.5, 11.0, 2.2, ink[0])
    fill_ellipse_exact(img, 16, 28.0, 9.0, 1.5, ink[1])

    # Orientation for strict 3/4 top-down readability:
    # Scuttle faces forward-left (or forward-right): let's point the long scoop-shaped mouth
    # toward Top-Left / Front-Left (x=3..18) and sloped back rising toward Right (x=27),
    # OR mouth projecting forward-right (x=14..29) and rounded back on left (x=4..16) so the
    # broad riveted near cheek is prominently displayed in front and the open scoop mouth clearly
    # reveals chunky coal from the 3/4 top-down camera!
    # Let's make:
    # - Rounded back body on Left (x=5..17), sitting on a flared round iron foot (x=7..21, y=25..29)
    # - Long sloped scoop-shaped mouth projecting forward-right & slightly up (x=15..29, y=9..21),
    #   wide open toward top/3-4 viewer so a generous bed of chunky black coal fills the open mouth!
    # - Broad near side cheek facing viewer (y=13..26, x=6..27) with a curved line of bright rivets!
    # - Rigid arched copper bail handle spanning from the far rim over the coal to a pivot bracket on the near cheek,
    #   plus a small rear helper grip on the left back.

    # 2. Flared iron pedestal foot at bottom (y=25..29, x=7..21)
    for y in range(25, 30):
        half_w = 5.5 + (y - 25) * 0.6
        cx = 14.0
        for x in range(int(cx - half_w - 1), int(cx + half_w + 2)):
            dx = (x - cx) / half_w
            # Slight bottom curve
            y_curve = 28.2 + math.sqrt(max(0.0, 1.0 - dx * dx)) * 1.1
            if y <= y_curve and abs(dx) <= 1.0:
                if abs(dx) > 0.84 or y >= int(y_curve):
                    put_px(img, x, y, kuro[0])
                elif y == 25:
                    put_px(img, x, y, kuro[0])  # collar seam under body
                else:
                    if dx < -0.35:
                        put_px(img, x, y, kuro[4])  # left highlight
                    elif dx < 0.2:
                        put_px(img, x, y, kuro[3])
                    elif dx < 0.6:
                        put_px(img, x, y, kuro[2])
                    else:
                        put_px(img, x, y, kuro[1])

    # 3. Far inner wall of the long scoop mouth (visible behind/above the coal bed, y=7..16, x=7..29)
    # Sloped top rim: back-left at (7, 13), dipping slightly then sweeping out into a long flared scoop spout at (28, 9)..(29, 12)
    def far_rim_y(x):
        if x < 14:
            # Rounded back hood of scuttle
            return 12.5 - math.sqrt(max(0.0, 1.0 - ((x - 13.0) / 6.5) ** 2)) * 3.8
        else:
            # Long scoop spout extending up-right to x=28
            t = (x - 14.0) / 14.0
            return 8.7 - math.sin(t * math.pi * 0.85) * 1.8 + t * 1.2

    def near_rim_y(x):
        # Near cheek rim drops lower in front to reveal the wide scoop mouth (3/4 top-down opening: ~35-40% height!)
        if x < 12:
            return 13.5 + (x - 6.0) * 0.55
        elif x <= 23:
            return 16.8 + math.sin(((x - 12.0) / 11.0) * math.pi * 0.6) * 1.2
        else:
            # Sweeps smoothly up to meet the tip of the scoop spout at x=29, y=11
            t = (x - 23.0) / 6.0
            return 17.6 * (1.0 - t) + 11.0 * t

    def bottom_belly_y(x):
        # Sloped underside of scuttle body & long scoop chute
        if x < 15:
            # Rounded bucket belly resting on pedestal at y=25
            return 25.0 - max(0.0, (12.0 - x) * 0.55) ** 1.25 * 0.45
        else:
            # Sloped bottom of the projecting scoop chute rising smoothly toward tip (29, 11)
            t = (x - 15.0) / 14.0
            return 25.0 * (1.0 - t ** 1.15) + 11.5 * (t ** 1.15)

    # Paint interior far wall of scoop mouth first
    for x in range(6, 30):
        fy = int(round(far_rim_y(x)))
        ny = int(round(near_rim_y(x)))
        if ny >= fy:
            for y in range(fy, ny + 2):
                if y == fy or x == 6 or x == 29:
                    put_px(img, x, y, kuro[0])
                elif y == fy + 1:
                    # Rolled iron lip highlight along far rim
                    put_px(img, x, y, kuro[5] if x < 22 else kuro[4])
                else:
                    # Concave inner sheet metal of scoop (shaded darker deeper inside, catching light near dry spout tip)
                    if x > 23 and y < fy + 4:
                        put_px(img, x, y, kuro[3])
                    elif y < fy + 3:
                        put_px(img, x, y, kuro[2])
                    else:
                        put_px(img, x, y, kuro[1])

    # 4. Chunky Black Anthracite Coal heaped inside the scoop mouth (x=8..25, nestled between far_rim and near_rim)
    # Draw distinct multifaceted chunks with sharp specular coal facets so they read unmistakably as chunky coal
    coal_lumps = [
        (11, 13, 2.6, 2.0),
        (14, 11, 2.8, 2.1),
        (18, 11, 2.7, 2.0),
        (21, 11, 2.4, 1.8),
        (13, 14, 2.8, 2.2),
        (17, 14, 3.0, 2.3),
        (21, 14, 2.6, 2.0),
        (24, 13, 2.1, 1.7),
        (10, 15, 2.2, 1.8),
        (15, 16, 2.7, 2.0),
        (19, 16, 2.6, 1.9),
    ]
    for lcx, lcy, lrx, lry in coal_lumps:
        for y in range(int(lcy - lry - 1), int(lcy + lry + 2)):
            for x in range(int(lcx - lrx - 1), int(lcx + lrx + 2)):
                # Stay inside the mouth opening (can heap slightly above far rim in center!)
                fy_lim = far_rim_y(x) - (1.2 if 12 <= x <= 20 else -0.5)
                ny_lim = near_rim_y(x) + 1.0
                if y < fy_lim or y > ny_lim or x < 8 or x > 26:
                    continue
                dx = (x - lcx) / lrx
                dy = (y - lcy) / lry
                # Angular polygonal distance for chunky fractured coal look
                ang_d = max(abs(dx) * 0.85 + abs(dy) * 0.55, abs(dy) * 0.9 + abs(dx) * 0.35)
                if ang_d <= 1.0:
                    if ang_d > 0.78:
                        put_px(img, x, y, kuro[0])  # dark crevice between coal lumps
                    elif dx < -0.25 and dy < -0.15:
                        put_px(img, x, y, asphalt[5])  # glossy anthracite facet highlight
                    elif dx + dy < 0.0:
                        put_px(img, x, y, asphalt[3])
                    elif dx + dy < 0.45:
                        put_px(img, x, y, asphalt[1])
                    else:
                        put_px(img, x, y, asphalt[0])

    # Crisp glinting anthracite coal highlights on top facets
    for gx, gy in ((13, 10), (17, 10), (12, 13), (16, 13), (20, 13), (15, 15), (23, 12)):
        put_px(img, gx, gy, kuro[6])

    # 5. Sloped Near Cheek of the Black Iron Scuttle (covers front body & scoop side from near_rim_y down to bottom_belly_y)
    for x in range(6, 30):
        ny = int(round(near_rim_y(x)))
        by = int(round(bottom_belly_y(x)))
        if by < ny:
            continue
        for y in range(ny, by + 1):
            # Outer boundary check
            is_left_edge = (x == 6) or (x == 7 and y > 21)
            is_bot_edge = (y == by)
            is_tip = (x >= 28 and y >= ny)

            if is_left_edge or is_bot_edge or is_tip:
                put_px(img, x, y, kuro[0])
            elif y == ny:
                # Rolled iron rim along the near scoop cheek (catches bright top-left highlight!)
                put_px(img, x, y, kuro[6] if x < 23 else kuro[5])
            elif y == ny + 1:
                put_px(img, x, y, kuro[2])  # shadow directly beneath rolled lip
            else:
                # 3D cylindrical + sloped sheet-iron shading across the near cheek:
                # Left curve faces top-left light -> brighter kuro[4..5];
                # Lower right sloped underside turns away -> darker kuro[1..2]
                rel_y = (y - ny) / max(1.0, (by - ny))
                horiz_light = 1.0 - (x - 6.0) / 22.0
                shade = horiz_light * 0.6 + (1.0 - rel_y) * 0.5
                # Diagonal lap-seam across the iron sheet cheek (classic scuttle construction)
                seam_y = int(round(16.0 + (x - 8.0) * 0.45))
                if y == seam_y and 9 <= x <= 21:
                    col = kuro[1]
                elif y == seam_y + 1 and 9 <= x <= 21:
                    col = kuro[4]
                else:
                    if shade > 0.82:
                        col = kuro[5]
                    elif shade > 0.62:
                        col = kuro[4]
                    elif shade > 0.40:
                        col = kuro[3]
                    elif shade > 0.22:
                        col = kuro[2]
                    else:
                        col = kuro[1]
                put_px(img, x, y, col)

    # 6. Riveted Near Cheek Details (distinct metallic rivets along the lap seam and lower rim!)
    # Each rivet gets a crisp highlight dot and dark underside shadow so the riveted cheek reads unmistakably at 1x
    rivet_positions = [
        (9, 19),
        (12, 20),
        (15, 21),
        (18, 22),
        (21, 20),
        (24, 17),
    ]
    for rx, ry in rivet_positions:
        put_px(img, rx, ry, kuro[6])      # bright rivet dome highlight
        put_px(img, rx + 1, ry + 1, kuro[0])  # crisp drop shadow on iron cheek

    # Small rear iron loop handle on left back of scuttle (x=3..6, y=15..21)
    for y in range(15, 22):
        put_px(img, 5, y, kuro[0])
    put_px(img, 4, 15, kuro[0])
    put_px(img, 4, 16, kuro[4])
    put_px(img, 3, 16, kuro[0])
    put_px(img, 3, 17, kuro[4])
    put_px(img, 3, 18, kuro[3])
    put_px(img, 3, 19, kuro[2])
    put_px(img, 3, 20, kuro[0])
    put_px(img, 4, 20, kuro[2])
    put_px(img, 4, 21, kuro[0])
    put_px(img, 2, 17, kuro[0])
    put_px(img, 2, 18, kuro[0])
    put_px(img, 2, 19, kuro[0])

    # 7. Rigid Arched Copper Bail Handle spanning across the scuttle above the coal
    # Anchors at far side mount around (12, 8) -> arches high up to y=3 at x=15..18 -> curves down in front
    # to a copper pivot ear riveted onto the near cheek at (17, 19)!
    # First draw far anchor ear
    put_px(img, 11, 8, copper[0])
    put_px(img, 12, 8, copper[3])
    put_px(img, 13, 8, copper[0])

    # Trace rigid copper handle strap (2-3px thick with copper[0] outline and bright copper[4..5] metallic core)
    # Curve parameterized from t=0 at far ear (12, 8) through apex (16, 3) to near cheek bracket (17, 19)
    handle_core = []
    steps = 40
    for i in range(steps + 1):
        t = i / float(steps)
        # Quadratic Bezier in two segments or cubic Bezier:
        # P0=(12.0, 8.5), P1=(11.5, 2.0), P2=(20.5, 2.0), P3=(17.2, 19.0)
        u = 1.0 - t
        bx = (u ** 3) * 12.0 + 3 * (u ** 2) * t * 11.5 + 3 * u * (t ** 2) * 21.0 + (t ** 3) * 17.0
        by = (u ** 3) * 8.5 + 3 * (u ** 2) * t * 1.8 + 3 * u * (t ** 2) * 1.8 + (t ** 3) * 18.5
        ix, iy = int(round(bx)), int(round(by))
        if (ix, iy) not in handle_core:
            handle_core.append((ix, iy))
        # Widen the top wooden/copper grip barrel slightly at apex (y <= 4)
        if iy <= 4:
            if (ix, iy + 1) not in handle_core:
                handle_core.append((ix, iy + 1))

    handle_set = set(handle_core)

    # Copper[0] dark outline around the rigid copper handle
    for (hx, hy) in handle_core:
        for nx, ny in ((hx - 1, hy), (hx + 1, hy), (hx, hy - 1), (hx, hy + 1)):
            if (nx, ny) not in handle_set:
                put_px(img, nx, ny, copper[0])

    # Fill metallic copper core with directional top-left lighting
    for (hx, hy) in handle_core:
        if hy <= 3:
            put_px(img, hx, hy, copper[5])  # bright top arch highlight
        elif hy <= 5:
            put_px(img, hx, hy, copper[4] if hx < 18 else copper[3])
        elif hx >= 17 and hy < 14:
            # Front descending arm catches strong side highlight on left pixel
            put_px(img, hx, hy, copper[5] if hy < 10 else copper[4])
        elif hx < 14:
            # Far ascending arm slightly shaded
            put_px(img, hx, hy, copper[3])
        else:
            put_px(img, hx, hy, copper[3])

    # Near Cheek Copper Pivot Bracket / Ear Plate at (16..18, 18..20)
    for py in range(18, 21):
        for px in range(15, 19):
            if px in (15, 18) or py == 20:
                put_px(img, px, py, copper[0])
            else:
                put_px(img, px, py, copper[4] if py == 18 else copper[3])
    # Central bright copper pivot rivet pin
    put_px(img, 16, 18, copper[5])
    put_px(img, 17, 19, copper[2])
    put_px(img, 16, 17, copper[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-forge-wire-spool": draw_wire_spool(),
        "fa-forge-swage-block": draw_swage_block(),
        "fa-forge-coal-scuttle": draw_coal_scuttle(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()