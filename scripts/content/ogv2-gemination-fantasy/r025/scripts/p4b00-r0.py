import sys
import os
import math
import random
import pathlib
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
VALID_RGB = {c[:3] for cols in PAL.values() for c in cols}

def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)

def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put(img, x, y, col)

def vline(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        put(img, x, y, col)

def validate_image(img, sprite_id):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: Color {(r, g, b)} not in palette at ({x}, {y})")


def draw_slider_block():
    """
    fa-labyrinth-slider-block (32x32):
    A square basalt block rests on two low bronze runners, with a thick recessed
    handhold in front and a single raised arrow on top.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    kuro = PAL["kuro"]        # Basalt: [0..7] dark basalt to light grey highlight
    bronze = PAL["yellow"]    # Bronze: [0..5] dark warm bronze to bright metallic gleam
    shadow = PAL["ink"][0]    # Opaque ground contact shadow

    # 1. Ground contact shadow beneath runners and front overhang
    hline(img, 5, 26, 29, shadow)
    hline(img, 4, 27, 28, shadow)
    hline(img, 5, 26, 30, PAL["ink"][1])
    rect(img, 6, 30, 11, 30, shadow)
    rect(img, 20, 30, 25, 30, shadow)

    # 2. Two low bronze runners protruding under the block (left: x=5..11, right: x=20..26)
    for rx0, rx1, is_right in [(5, 11, False), (20, 26, True)]:
        # Outline of runner
        rect(img, rx0, 25, rx1, 29, bronze[0])
        # Front bevel / sled nose of runner
        mid_b = bronze[2] if is_right else bronze[3]
        hi_b = bronze[3] if is_right else bronze[4]
        dark_b = bronze[1]
        # Top visible lip of runner peeking out in front of block
        hline(img, rx0 + 1, rx1 - 1, 26, hi_b)
        put(img, rx0 + 1, 26, bronze[5] if not is_right else bronze[4])
        # Vertical face of runner
        hline(img, rx0 + 1, rx1 - 1, 27, mid_b)
        hline(img, rx0 + 1, rx1 - 1, 28, dark_b)
        # Right edge darker shading
        put(img, rx1 - 1, 27, dark_b)
        put(img, rx1 - 1, 28, bronze[0])

    # Tiny rear tips of bronze runners peeking out at back corners (y=2..3)
    for rx0, rx1 in [(6, 10), (21, 25)]:
        hline(img, rx0, rx1, 1, bronze[0])
        hline(img, rx0 + 1, rx1 - 1, 2, bronze[2])

    # 3. Square Basalt Block (x=3..28, y=2..26)
    # Top plane: y=2..13 (12px tall, ~46% of block height 25px -> strict 3/4 view)
    # Front face: y=14..26 (13px tall)

    # Outer silhouette with rounded/chamfered 1px corners in kuro[0]
    rect(img, 4, 2, 27, 26, kuro[0])
    rect(img, 3, 3, 28, 25, kuro[0])

    # Fill Top Plane (x=4..27, y=3..13)
    rect(img, 4, 3, 27, 13, kuro[4])
    # Top-left light gradient on top plane
    hline(img, 4, 26, 3, kuro[5])
    vline(img, 4, 3, 12, kuro[5])
    put(img, 4, 3, kuro[6])
    put(img, 5, 3, kuro[6])
    put(img, 4, 4, kuro[6])
    # Right and back-right slight falloff on top plane
    vline(img, 27, 4, 13, kuro[3])
    hline(img, 5, 27, 12, kuro[3])

    # Subtle basalt stone texture speckles & micro-cracks on top plane
    for _ in range(18):
        tx = rng.randint(5, 26)
        ty = rng.randint(4, 11)
        put(img, tx, ty, kuro[3] if (tx + ty) % 2 == 0 else kuro[5])
    # Small chipped bevel on right edge
    put(img, 27, 6, kuro[2])
    put(img, 26, 6, kuro[3])
    put(img, 5, 9, kuro[5])
    put(img, 6, 9, kuro[3])

    # Horizontal bevel separating top plane and front face (y=13..14)
    hline(img, 4, 26, 13, kuro[6])   # Crisp lit front ridge
    hline(img, 23, 27, 13, kuro[5])  # Slightly dimmer toward right
    put(img, 27, 13, kuro[4])

    # 4. Raised Arrow on Top Plane (pointing UP / North, centered at x=15..16, y=4..11)
    # Cast shadow on right & bottom of raised basalt arrow
    # Arrow head: y=4..7, shaft: y=8..11
    arrow_pixels = []
    # Tip y=4: x=15..16
    for x in range(15, 17):
        arrow_pixels.append((x, 4))
    # y=5: x=13..18
    for x in range(13, 19):
        arrow_pixels.append((x, 5))
    # y=6: x=11..20
    for x in range(11, 21):
        arrow_pixels.append((x, 6))
    # y=7: x=10..21
    for x in range(10, 22):
        arrow_pixels.append((x, 7))
    # Shaft y=8..10: x=14..17
    for y in range(8, 11):
        for x in range(14, 18):
            arrow_pixels.append((x, y))

    arrow_set = set(arrow_pixels)
    # Draw 1px drop shadow/extrusion below & right of arrow in kuro[1] / kuro[2]
    for (ax, ay) in arrow_pixels:
        if (ax, ay + 1) not in arrow_set and ay + 1 <= 12:
            put(img, ax, ay + 1, kuro[1])
        if (ax + 1, ay) not in arrow_set and ax + 1 <= 26:
            put(img, ax + 1, ay, kuro[2])
        if (ax + 1, ay + 1) not in arrow_set and ay + 1 <= 12 and ax + 1 <= 26:
            put(img, ax + 1, ay + 1, kuro[1])

    # Draw raised arrow body with top-left bevel highlight
    for (ax, ay) in arrow_pixels:
        col = kuro[5]
        if (ax - 1, ay) not in arrow_set or (ax, ay - 1) not in arrow_set:
            col = kuro[6]
        if ax <= 15 and ((ax, ay - 1) not in arrow_set):
            col = kuro[7]
        if (ax + 1, ay) not in arrow_set and ax >= 17:
            col = kuro[4]
        put(img, ax, ay, col)

    # 5. Front Face of Basalt Block (x=4..27, y=14..25)
    rect(img, 4, 14, 27, 25, kuro[2])
    # Left lit vertical column & upper front band
    vline(img, 4, 14, 25, kuro[3])
    vline(img, 5, 14, 24, kuro[3])
    hline(img, 4, 25, 14, kuro[3])
    # Right side deeper shadow
    vline(img, 26, 14, 25, kuro[1])
    vline(img, 27, 14, 25, kuro[1])
    hline(img, 4, 27, 25, kuro[1])

    # Stone block masonry / basalt chiseled texture on front face
    for (cx, cy, ccol) in [
        (6, 16, kuro[1]), (7, 16, kuro[1]), (6, 17, kuro[3]),
        (24, 17, kuro[1]), (25, 18, kuro[0]), (23, 22, kuro[1]),
        (7, 23, kuro[1]), (8, 23, kuro[3]), (22, 15, kuro[2]),
    ]:
        put(img, cx, cy, ccol)

    # Decorative carved side vertical grooves framing the front face
    vline(img, 6, 15, 24, kuro[1])
    vline(img, 25, 15, 24, kuro[1])

    # 6. Thick Recessed Handhold in Front (centered: x=9..22, y=17..23)
    # Outer recessed bevel border
    hline(img, 9, 22, 16, kuro[1])      # Upper lip overhang shadow line
    rect(img, 9, 17, 22, 23, kuro[0])   # Deep dark cavity interior
    # Inner cavity depth shading (top is deepest shadow under overhang, bottom lip catches top-left light!)
    hline(img, 10, 21, 17, kuro[0])
    hline(img, 10, 21, 18, kuro[0])
    hline(img, 10, 21, 19, kuro[1])
    hline(img, 10, 21, 20, kuro[1])
    # Grip bar / recessed inner back wall texture
    hline(img, 10, 19, 21, kuro[2])
    hline(img, 20, 21, 21, kuro[1])
    # Inner right wall of recess catches slight light from top-left, left wall is shadowed
    vline(img, 10, 18, 21, kuro[0])
    vline(img, 21, 19, 21, kuro[2])
    # Thick lower beveled sill of handhold catching top-left light
    hline(img, 9, 21, 22, kuro[4])
    hline(img, 10, 18, 22, kuro[5])
    hline(img, 9, 22, 23, kuro[2])
    # Left & right outer vertical bevels of handhold
    vline(img, 8, 17, 22, kuro[3])
    vline(img, 23, 17, 22, kuro[1])

    # Small bronze corner brackets / rivets at bottom corners where block meets runners
    for bx in [6, 10, 21, 25]:
        put(img, bx, 25, bronze[0])
        put(img, bx, 24, bronze[3] if bx < 16 else bronze[2])

    return img


def draw_stone_puzzle_pawn():
    """
    fa-stone-puzzle-pawn (32x32):
    A knee-high chess pawn carved from white marble has a ball crown,
    a narrow neck and a broad stepped foot chipped on one side.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    m = PAL["white"]         # White marble: [0..6] (#6e6a84 to #fcfaf4)
    st = PAL["stone"]        # Deeper stone shadow accents if needed (stone[1] #4a3a52)
    shadow = PAL["ink"][1]   # Contact shadow (#2b203f)
    shadow_dark = PAL["ink"][0]

    cx = 15.5  # Center X of pawn

    # 1. Ground Contact Shadow (elliptical under broad base y=27..30)
    for y in range(27, 31):
        for x in range(4, 28):
            dx = (x - 16.0) / 11.5
            dy = (y - 28.2) / 2.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, shadow_dark if d < 0.72 else shadow)

    # Helper to draw a horizontal 3/4 cylindrical marble disk / ring
    # Shows subtle elliptical curvature across front and top rim
    def draw_lathe_slice(y, half_w, top_exposure=False, chip_right=False):
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        if chip_right:
            x1 -= 2  # Chipped missing chunk on right side!
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put(img, x, y, m[0])
                continue
            # Normalized horizontal position [-1..1] across full unchipped width
            nx = (x - cx) / max(half_w, 1.0)
            if top_exposure:
                # Lit upward-facing bevel/step
                if nx < -0.35:
                    col = m[5]
                elif nx < 0.15:
                    col = m[6]
                elif nx < 0.55:
                    col = m[4]
                else:
                    col = m[3]
            else:
                # Cylindrical shading with top-left light & soft core shadow + subtle right bounce
                if nx < -0.65:
                    col = m[3]
                elif nx < -0.20:
                    col = m[5]
                elif nx < 0.05:
                    col = m[6]
                elif nx < 0.40:
                    col = m[4]
                elif nx < 0.72:
                    col = m[2]
                else:
                    col = m[1]
            put(img, x, y, col)

    # 2. Broad Stepped Foot / Base (y=21..28), chipped on the right side!
    # Lowest broad plinth step: y=25..28, half_w = 10.5 (x=5..26, chipped on right x=23..26)
    # Bottom curved ellipse outline at y=28..29
    for y, hw, top_exp, chip in [
        # Lower broad step (plinth)
        (24, 9.5, True, False),
        (25, 10.5, True, True),
        (26, 10.5, False, True),
        (27, 10.5, False, True),
        (28, 9.5, False, True),
    ]:
        draw_lathe_slice(y, hw, top_exposure=top_exp, chip_right=chip)

    # Crisp bottom outline of the broad foot (curved 3/4 front arc)
    hline(img, 7, 22, 29, m[0])
    put(img, 6, 28, m[0])
    put(img, 5, 27, m[0])
    put(img, 23, 28, m[0])

    # Detail the jagged chip on the right side of the broad stepped foot (x=21..25, y=23..28)
    # Jagged fracture plane showing darker rough inner marble facets & crisp dark outline
    chip_facets = [
        (22, 24, m[0]), (23, 24, m[0]),
        (21, 25, m[3]), (22, 25, m[1]), (23, 25, m[0]),
        (20, 26, m[4]), (21, 26, m[2]), (22, 26, m[1]), (23, 26, m[0]),
        (21, 27, m[2]), (22, 27, m[1]), (23, 27, m[0]),
        (21, 28, m[1]), (22, 28, m[0]),
    ]
    for fx, fy, fcol in chip_facets:
        put(img, fx, fy, fcol)
    # Tiny broken marble crumb sitting on the ground to the right of the chip!
    put(img, 25, 28, m[0])
    put(img, 26, 28, m[0])
    put(img, 25, 27, m[4])
    put(img, 26, 27, m[2])
    put(img, 27, 28, m[0])

    # Upper stepped torus ring of the foot (y=21..23)
    draw_lathe_slice(21, 7.5, top_exposure=True, chip_right=False)
    draw_lathe_slice(22, 8.5, top_exposure=True, chip_right=False)
    draw_lathe_slice(23, 8.5, top_exposure=False, chip_right=False)
    # Step crease shadow between upper step and lower plinth
    hline(img, 8, 21, 24, m[2])
    hline(img, 17, 22, 24, m[1])
    put(img, 7, 24, m[0])
    put(img, 23, 24, m[0])

    # 3. Tapered Body / Waist curving up into Narrow Neck (y=13..20)
    body_profile = [
        (20, 6.5, False),
        (19, 5.5, False),
        (18, 4.8, False),
        (17, 4.2, False),
        (16, 3.6, False),
        (15, 3.2, False),  # Narrow neck!
        (14, 3.2, False),  # Narrow neck!
    ]
    for y, hw, top_exp in body_profile:
        draw_lathe_slice(y, hw, top_exposure=top_exp)

    # Sharp sculpted collar ring right under the ball crown (y=12..13)
    draw_lathe_slice(12, 4.8, top_exposure=True)
    draw_lathe_slice(13, 4.8, top_exposure=False)
    # Collar cast shadow onto the narrow neck below (y=14)
    for x in range(13, 19):
        put(img, x, 14, m[1] if x >= 15 else m[2])
    put(img, 12, 14, m[0])
    put(img, 19, 14, m[0])

    # 4. Ball Crown at Top (centered at cx=15.5, cy=7.0, radius=5.2 -> y=2..12, x=10..21)
    # Rendered in 3/4 view with top-left specular gleam, smooth spherical volume, dark marble outline
    rc = 5.2
    cy_ball = 7.0
    for y in range(2, 13):
        for x in range(10, 22):
            dx = x - cx
            dy = y - cy_ball
            dist = math.hypot(dx, dy)
            if dist <= rc:
                # Check if boundary pixel on the sphere (don't overwrite collar seamlessly at bottom center)
                is_edge = False
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    if math.hypot((x + ox) - cx, (y + oy) - cy_ball) > rc:
                        is_edge = True
                        break
                if is_edge:
                    # Bottom join with collar at y=12 uses soft ambient crease
                    if y >= 11 and 12 <= x <= 19:
                        put(img, x, y, m[1] if x >= 16 else m[2])
                    else:
                        put(img, x, y, m[0])
                else:
                    # Spherical light calculation from top-left (-0.55, -0.60, 0.58)
                    nx = dx / rc
                    ny = dy / rc
                    nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
                    dot = (-0.55 * nx) + (-0.62 * ny) + (0.56 * nz)
                    if dot > 0.80:
                        col = m[6]
                    elif dot > 0.58:
                        col = m[5]
                    elif dot > 0.30:
                        col = m[4]
                    elif dot > 0.05:
                        col = m[3]
                    elif dot > -0.22:
                        col = m[2]
                    else:
                        col = m[1]
                    put(img, x, y, col)

    # Extra crisp specular highlight cluster on top-left of marble ball crown
    put(img, 13, 4, m[6])
    put(img, 14, 4, m[6])
    put(img, 13, 5, m[6])

    # 5. Subtle Marble Veining across ball, body, and foot so it unmistakably reads as carved marble
    veins = [
        # Ball vein
        (17, 5, m[3]), (16, 6, m[3]), (17, 7, m[2]),
        # Body diagonal marble vein
        (14, 16, m[3]), (15, 17, m[3]), (16, 18, m[2]), (16, 19, m[3]), (17, 20, m[2]),
        # Base marble vein
        (11, 22, m[4]), (12, 23, m[3]), (10, 26, m[3]), (11, 26, m[4]), (12, 27, m[2]),
    ]
    for vx, vy, vcol in veins:
        put(img, vx, vy, vcol)

    # Reinforce top-most step highlight on the broad stepped foot for clear 3/4 top-plane readability
    hline(img, 10, 15, 21, m[6])
    hline(img, 7, 14, 25, m[6])

    return img


def draw_labyrinth_ball_board():
    """
    fa-labyrinth-ball-board (48x32):
    A low square oak tray holds a single large iron ball between chunky raised
    ridges that turn twice around a round central well.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(303)

    oak = PAL["wood"]        # Dark-to-warm oak: [0..6] (#1e1420 to #b88c5c)
    cedar = PAL["cedar"]     # Lighter oak highlights / end-grain accents: [4..6]
    iron = PAL["steel"]      # Iron ball: [0..6] (#1c1c2c to #cdd2d0)
    shadow = PAL["ink"][0]
    shadow_soft = PAL["ink"][1]

    # Note on proportions:
    # A "low square oak tray" in strict 3/4 top-down view on a 48x32 canvas:
    # In 3/4 top-down RPG projection (~35-45 deg pitch), a wide square board occupies
    # x=5..42 (38px wide), top plane y=2..23 (22px deep foreshortened square),
    # plus low front oak wall y=24..28 (5px tall front thickness).
    # Let's keep width=36 (x=6..41) and top-plane depth=22 (y=2..23) + front face y=24..28 (total height 27px),
    # giving a crisp, chunky foreshortened square tray filling the 48x32 canvas cleanly!

    tx0, tx1 = 6, 41
    ty_top0, ty_top1 = 2, 23
    ty_front1 = 28

    # 1. Contact Shadow beneath the low oak tray (y=28..30)
    hline(img, tx0 + 1, tx1 + 1, 29, shadow)
    hline(img, tx0 + 2, tx1, 30, shadow_soft)
    vline(img, tx1 + 1, 5, 28, shadow_soft)

    # 2. Outer Oak Tray Silhouette (x=6..41, y=2..28) with 1px chamfered corners
    rect(img, tx0 + 1, ty_top0, tx1 - 1, ty_front1, oak[0])
    rect(img, tx0, ty_top0 + 1, tx1, ty_front1 - 1, oak[0])

    # 3. Low Front Face of the Oak Tray (y=24..27, x=7..40)
    rect(img, tx0 + 1, 24, tx1 - 1, 27, oak[3])
    hline(img, tx0 + 1, tx1 - 1, 24, oak[5])   # Lit upper front bevel edge
    hline(img, tx0 + 2, 28, 24, oak[6])        # Brightest top-left rim gleam
    hline(img, tx0 + 1, tx1 - 1, 27, oak[1])   # Dark lower base molding
    vline(img, tx0 + 1, 24, 27, oak[4])        # Left edge catchlight
    vline(img, tx1 - 1, 24, 27, oak[1])        # Right edge shadow
    vline(img, tx1 - 2, 25, 27, oak[2])

    # Wood grain streaks & Brass/Darkwood dovetail joinery on front oak wall
    for gx in range(10, 38, 5):
        hline(img, gx, gx + 2, 25, oak[4] if gx < 26 else oak[2])
        hline(img, gx + 1, gx + 3, 26, oak[2] if gx < 28 else oak[1])
    # Corner finger-joint / miter details on front oak frame
    rect(img, tx0 + 1, 25, tx0 + 2, 26, oak[2])
    rect(img, tx1 - 2, 25, tx1 - 1, 26, oak[1])

    # 4. Tray Floor (recessed interior bed: x=9..38, y=5..21)
    # First draw outer rim top plane (3px thick chunky oak frame around the tray)
    # Top rim: y=3..4, Bottom rim: y=22..23, Left rim: x=7..8, Right rim: x=39..40
    rect(img, tx0 + 1, ty_top0 + 1, tx1 - 1, ty_top1, oak[5])
    # Shade outer frame top surface with top-left light and wood grain
    hline(img, tx0 + 1, tx1 - 2, ty_top0 + 1, oak[6])
    vline(img, tx0 + 1, ty_top0 + 1, ty_top1, oak[6])
    vline(img, tx1 - 1, ty_top0 + 2, ty_top1, oak[4])
    hline(img, 26, tx1 - 1, ty_top1, oak[4])

    # Recessed Tray Floor interior (x=9..38, y=5..21)
    fx0, fx1 = 9, 38
    fy0, fy1 = 5, 21
    rect(img, fx0, fy0, fx1, fy1, oak[3])

    # Plank lines & subtle wood grain on tray floor
    for py in [9, 13, 17]:
        hline(img, fx0, fx1, py, oak[2])
    for _ in range(28):
        wx = rng.randint(fx0 + 1, fx1 - 1)
        wy = rng.randint(fy0 + 1, fy1 - 1)
        if wy not in (9, 13, 17):
            put(img, wx, wy, oak[4] if (wx + wy) % 3 == 0 else oak[2])

    # Inner shadow cast by top & left outer tray walls onto the floor!
    hline(img, fx0, fx1, fy0, oak[0])      # Crisp inner upper wall base outline
    hline(img, fx0, fx1, fy0 + 1, oak[1])  # Vertical inner face of back oak rim (3/4 depth!)
    hline(img, fx0, fx1, fy0 + 2, oak[2])  # Floor cast shadow
    vline(img, fx0, fy0, fy1, oak[1])      # Left inner wall shadow
    vline(img, fx0 + 1, fy0 + 2, fy1, oak[2])
    # Inner right & bottom wall edges
    vline(img, fx1, fy0 + 1, fy1, oak[0])
    hline(img, fx0, fx1, fy1, oak[1])

    # 5. Round Central Well (centered at x=23.5, y=13.5, rx=4.2, ry=3.3)
    # A sunken circular hole/well in the center of the labyrinth board
    wcx, wcy = 23.5, 13.5
    wrx, wry = 4.3, 3.3
    for y in range(9, 19):
        for x in range(18, 30):
            dx = (x - wcx) / wrx
            dy = (y - wcy) / wry
            d = dx * dx + dy * dy
            if d <= 1.28:
                if d > 0.92:
                    # Beveled wooden rim around the central well
                    if dy < -0.2 and dx < 0.3:
                        put(img, x, y, oak[2])  # Top-left rim curves down into shadow
                    elif dy > 0.25:
                        put(img, x, y, oak[5])  # Bottom rim catches top-left light!
                    else:
                        put(img, x, y, oak[4])
                else:
                    # Inside the sunken round well: deep dark pit with visible curved back oak wall
                    if dy < -0.35:
                        put(img, x, y, oak[0])  # Upper overhang outline
                    elif dy < 0.05:
                        put(img, x, y, oak[1])  # Curved inner vertical wall of well
                    else:
                        put(img, x, y, PAL["darkwood"][0])  # Deepest pit bottom

    # 6. Chunky Raised Ridges that Turn Twice Around the Round Central Well
    # Helper to draw a chunky 3D raised oak ridge block (top plane + 1px dark outline/front face)
    # Because ridges are inside the tray, each ridge has a lit top surface (oak[5]/cedar[4])
    # and a visible 2px front vertical face (oak[2]/oak[1]) for unmistakable 3/4 chunkiness!
    ridge_top_cells = set()

    def add_ridge_rect(rx0, ry0, rx1, ry1):
        for ry in range(ry0, ry1 + 1):
            for rx in range(rx0, rx1 + 1):
                ridge_top_cells.add((rx, ry))

    # Labyrinth layout turning twice around the central well (x=19..28, y=10..17):
    # Outer ring / first turn loop:
    # Left vertical ridge (x=13..14, y=7..17) -> turns right along bottom (x=13..30, y=18..19)
    # -> turns up on right (x=33..34, y=8..19)
    add_ridge_rect(13, 8, 14, 18)     # Left vertical ridge
    add_ridge_rect(13, 18, 28, 19)    # Lower horizontal turn 1
    # Inner second turn wrapping closer around the central well:
    # Top horizontal ridge above well (x=18..34, y=7..8) -> turns down right (x=33..34, y=7..16)
    add_ridge_rect(18, 7, 34, 8)      # Upper horizontal turn 2 around well
    add_ridge_rect(33, 7, 34, 16)     # Right vertical ridge turning down
    # Short inner baffle stub completing the double-turn labyrinth channel around well:
    add_ridge_rect(18, 11, 19, 15)    # Inner left curved guard next to central well
    add_ridge_rect(28, 11, 29, 16)    # Inner right guard next to central well

    # Render front extrusion (y+1, y+2) and right shadow (x+1) of chunky raised ridges first
    for (rx, ry) in sorted(ridge_top_cells, key=lambda p: (p[1], p[0])):
        # Right drop shadow on tray floor
        if (rx + 1, ry) not in ridge_top_cells and rx + 1 <= fx1 - 1:
            put(img, rx + 1, ry, oak[1])
        # Front vertical face of ridge (2px tall chunky 3/4 depth: y+1 is oak[2], y+2 is oak[0]/shadow)
        if (rx, ry + 1) not in ridge_top_cells and ry + 1 <= fy1:
            put(img, rx, ry + 1, oak[2])
            if (rx + 1, ry + 1) not in ridge_top_cells and rx + 1 <= fx1 - 1:
                put(img, rx + 1, ry + 1, oak[1])
        if (rx, ry + 2) not in ridge_top_cells and (rx, ry + 1) not in ridge_top_cells and ry + 2 <= fy1:
            put(img, rx, ry + 2, oak[0])

    # Render lit top surfaces of the chunky ridges
    for (rx, ry) in ridge_top_cells:
        col = oak[5]
        # Top or left exposed edge of ridge gets warm highlight
        top_edge = (rx, ry - 1) not in ridge_top_cells
        left_edge = (rx - 1, ry) not in ridge_top_cells
        right_edge = (rx + 1, ry) not in ridge_top_cells
        bot_edge = (rx, ry + 1) not in ridge_top_cells

        if top_edge and left_edge:
            col = cedar[5]
        elif top_edge or left_edge:
            col = oak[6]
        elif right_edge and bot_edge:
            col = oak[4]

        put(img, rx, ry, col)
        # Dark outline above top edge so ridge pops crisply from floor behind it
        if top_edge and ry - 1 >= fy0 + 1:
            put(img, rx, ry - 1, oak[0])
        if left_edge and rx - 1 >= fx0 + 1 and (rx - 1, ry) not in ridge_top_cells:
            put(img, rx - 1, ry, oak[1])

    # Re-clean outer tray inner borders so ridges join walls cleanly
    hline(img, tx0 + 2, tx1 - 2, ty_top1 - 1, oak[5])
    hline(img, tx0 + 2, 26, ty_top1 - 1, oak[6])
    hline(img, tx0 + 1, tx1 - 1, ty_top1, oak[0])  # Crisp front rim separation line above front face
    hline(img, tx0 + 2, tx1 - 2, ty_top1, oak[4])
    put(img, tx0 + 1, ty_top1, oak[4])
    put(img, tx1 - 1, ty_top1, oak[2])

    # 7. Single Large Iron Ball sitting in the labyrinth channel (between outer left rim & first turn ridge,
    # or nestled prominently in the upper-left / front-right track so it reads huge and unmistakable!)
    # Let's place the large iron ball in the wide open channel at x=29..37, y=15..22 (radius ~3.8 -> 8x8 px!)
    # Wait: let's check channel clearance: right outer wall is x=39, inner right guard is x=28..29,
    # right vertical ridge ends at y=16 (x=33..34). What about top-left open channel?
    # Left wall is x=9, ridge is x=13..14 (only 4px wide).
    # Between ridge x=14..18 and y=9..17: x=15..17 (3px).
    # Let's widen a dedicated pocket/channel at bottom-right (x=30..37, y=14..21) by trimming right ridge to y=7..13!
    # Wait—let's check before placing! Instead of trimming after drawing, let's inspect coordinates:
    # At x=30..37, y=14..21:
    # Let's place the ball in a clear 8x8 channel space! Where is the widest channel right now?
    # Look at x=15..21, y=3..6? No, floor starts at y=5.
    # Let's adjust the ball position OR make sure the 8x8 iron ball sits snugly on the track at (bcx=33.5, bcy=17.5)
    # where the track turns around! Even better, a ball sitting right in the front-right channel (x=30..37, y=14..21)
    # overlaps the floor in front of the y=7..14 right ridge naturally in 3/4 perspective!
    bcx, bry_c = 33.5, 17.5
    br = 3.8

    # Cast dark contact shadow of the heavy iron ball onto the oak tray floor (shifted slightly bottom-right)
    for y in range(15, 23):
        for x in range(30, 39):
            sdx = (x - (bcx + 0.9)) / 4.0
            sdy = (y - (bry_c + 1.2)) / 2.8
            if sdx * sdx + sdy * sdy <= 1.0 and x <= fx1 and y <= fy1:
                put(img, x, y, oak[0])

    # Draw the Large Iron Ball (8x8 px metallic sphere with high-contrast steel ramp + specular shine)
    for y in range(13, 23):
        for x in range(29, 39):
            dx = x - bcx
            dy = y - bry_c
            dist = math.hypot(dx, dy)
            if dist <= br:
                # Check 4-neighbor boundary for crisp dark steel[0] outline
                is_edge = False
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    if math.hypot((x + ox) - bcx, (y + oy) - bry_c) > br:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, iron[0])
                else:
                    nx = dx / br
                    ny = dy / br
                    nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
                    # Metallic iron shader: tight bright highlight + dark core + subtle warm bounce
                    dot = (-0.58 * nx) + (-0.60 * ny) + (0.55 * nz)
                    if dot > 0.82:
                        col = iron[6]
                    elif dot > 0.62:
                        col = iron[5]
                    elif dot > 0.35:
                        col = iron[4]
                    elif dot > 0.05:
                        col = iron[3]
                    elif dot > -0.25:
                        col = iron[2]
                    else:
                        col = iron[1]
                    put(img, x, y, col)

    # Extra crisp metallic 2px specular glint on top-left of iron ball
    put(img, 32, 15, iron[6])
    put(img, 31, 16, iron[5])
    put(img, 32, 16, iron[5])
    # Subtle reflected oak rim light on bottom-right inner pixel of iron ball
    put(img, 35, 19, iron[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-labyrinth-slider-block": (draw_slider_block(), (32, 32)),
        "fa-stone-puzzle-pawn": (draw_stone_puzzle_pawn(), (32, 32)),
        "fa-labyrinth-ball-board": (draw_labyrinth_ball_board(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Expected mode RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()