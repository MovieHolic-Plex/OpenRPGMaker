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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(h) + (255,) for h in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE_HEX.values() for h in shades}


def c(ramp, idx):
    return PAL[ramp][idx]


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_lodge_blanket_bolster():
    """32x16: Thick red plaid bolster on its side, dark leather end disc at front, short tied corners at back."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on the ground underneath bolster
    hline(img, 4, 15, 15, c("pavement", 0))
    hline(img, 5, 13, 14, c("asphalt", 0))
    hline(img, 14, 21, 14, c("pavement", 0))
    hline(img, 12, 20, 13, c("asphalt", 0))
    hline(img, 21, 25, 13, c("pavement", 0))
    hline(img, 20, 24, 12, c("asphalt", 0))
    hline(img, 26, 29, 11, c("pavement", 0))

    # 2. Short tied plaid corners projecting at the back (right-back end x=25..30)
    # Upper-back tied corner (flares up-right y=1..5)
    upper_ear = {
        26: (3, 5),
        27: (2, 5),
        28: (1, 4),
        29: (1, 4),
        30: (2, 3),
    }
    for x, (yt, yb) in upper_ear.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb or (x == 30) or (x == 28 and y == 1):
                px(img, x, y, c("red", 0))
            elif x == 28:
                px(img, x, y, c("kuro", 2) if y == yt + 1 else c("maple", 1))
            else:
                px(img, x, y, c("red", 4) if y <= yt + 1 else c("red", 3))
    px(img, 29, 2, c("red", 5))

    # Lower-back tied corner (projects out-right y=6..10)
    lower_ear = {
        26: (6, 9),
        27: (6, 10),
        28: (7, 10),
        29: (7, 10),
        30: (8, 9),
    }
    for x, (yt, yb) in lower_ear.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 30:
                px(img, x, y, c("maple", 0))
            elif x == 28:
                px(img, x, y, c("kuro", 1))
            else:
                px(img, x, y, c("red", 3) if y == yt + 1 else c("red", 2))
    px(img, 27, 7, c("red", 4))

    # 3. Thick cylindrical red plaid bolster body (x=6..25, slight 3/4 front-left to back-right angle)
    bounds = {}
    for x in range(6, 12):
        bounds[x] = (3, 14)
    for x in range(12, 19):
        bounds[x] = (2, 13)
    for x in range(19, 23):
        bounds[x] = (2, 12)
    bounds[23] = (2, 11)
    bounds[24] = (3, 10)
    bounds[25] = (3, 9)

    for x, (yt, yb) in bounds.items():
        h = yb - yt
        mid_y = (yt + yb) / 2.0
        for y in range(yt, yb + 1):
            # Curved circumferential coordinate wrapping parallel to the front end disc
            dy = y - mid_y
            wrap_x = int(round(x - 0.11 * (dy * dy)))
            mod_x = wrap_x % 5
            is_dark_col = mod_x in (3, 4)
            is_gold_col = (wrap_x % 10 == 1)

            rel_y = y - yt
            # Longitudinal tartan bands across cylinder height
            is_dark_row = rel_y in (4, 5, 9)
            is_gold_row = (rel_y == 2)

            # Top & bottom material-specific outlines
            if y == yt or y == yb:
                out_col = c("maple", 0) if is_dark_col else c("red", 0)
                px(img, x, y, out_col)
                continue

            # Lighting zones: top plane (25-45% height) brightly lit, front face shaded
            if rel_y <= max(3, int(h * 0.38)):
                zone = 0  # Top plane (top-left light)
            elif rel_y <= int(h * 0.72):
                zone = 1  # Mid front face
            else:
                zone = 2  # Lower curved underside

            # Classic Mackinaw / lodge red buffalo plaid shading
            if is_dark_col and is_dark_row:
                col = [c("kuro", 2), c("kuro", 1), c("maple", 0)][zone]
            elif is_dark_col or is_dark_row:
                col = [c("maple", 4), c("maple", 2), c("red", 1)][zone]
            elif is_gold_col or is_gold_row:
                if is_gold_col and is_gold_row:
                    col = [c("orange", 5), c("orange", 4), c("orange", 2)][zone]
                else:
                    col = [c("red", 5), c("red", 4), c("red", 2)][zone]
            else:
                col = [c("red", 4), c("red", 3), c("red", 1)][zone]
                if zone == 0 and rel_y in (1, 2) and x < 18:
                    col = c("red", 5)

            px(img, x, y, col)

    # Gathered fabric pleats converging into back cinch (x=22..25)
    px(img, 22, 4, c("maple", 2))
    px(img, 23, 5, c("maple", 1))
    px(img, 22, 8, c("maple", 1))
    px(img, 23, 7, c("maple", 0))

    # Dark leather cinch cord binding the back tied corners (x=24..25, y=3..9)
    px(img, 24, 3, c("darkwood", 0))
    px(img, 25, 3, c("darkwood", 0))
    px(img, 24, 4, c("darkwood", 4))
    px(img, 25, 4, c("darkwood", 3))
    px(img, 24, 5, c("darkwood", 5))
    px(img, 25, 5, c("darkwood", 3))
    px(img, 24, 6, c("darkwood", 3))
    px(img, 25, 6, c("darkwood", 2))
    px(img, 24, 7, c("darkwood", 2))
    px(img, 25, 7, c("darkwood", 1))
    px(img, 24, 8, c("darkwood", 1))
    px(img, 25, 8, c("darkwood", 0))
    px(img, 24, 9, c("darkwood", 0))

    # 4. Dark leather end disc at the front (front-left 3/4 oval x=2..10, y=3..14)
    cx, cy = 6.0, 8.5
    rx, ry = 4.2, 5.7
    for y in range(3, 15):
        for x in range(2, 11):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.05:
                # Check if boundary pixel of the leather disc
                is_edge = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nnx = (x + dx - cx) / rx
                    nny = (y + dy - cy) / ry
                    if nnx * nnx + nny * nny > 1.05:
                        is_edge = True
                        break
                if is_edge:
                    # Dark leather piping seam outline
                    if x >= 8 and 5 <= y <= 12:
                        px(img, x, y, c("darkwood", 0))
                    elif x <= 4 and y <= 6:
                        px(img, x, y, c("darkwood", 1))
                    else:
                        px(img, x, y, c("darkwood", 0))
                else:
                    # 3D shaded dark leather face lit from top-left
                    light = -0.6 * nx - 0.7 * ny
                    if light > 0.42:
                        col = c("darkwood", 5)
                    elif light > 0.12:
                        col = c("darkwood", 4)
                    elif light > -0.22:
                        col = c("darkwood", 3)
                    elif light > -0.52:
                        col = c("darkwood", 2)
                    else:
                        col = c("darkwood", 1)
                    px(img, x, y, col)

    # Stitched inner ring & tufted center button on the dark leather end disc
    px(img, 4, 6, c("darkwood", 5))
    px(img, 5, 5, c("wood", 5))
    px(img, 8, 6, c("darkwood", 2))
    px(img, 4, 11, c("darkwood", 2))
    px(img, 8, 11, c("darkwood", 1))
    # Center leather button / rivet at (6, 8..9)
    px(img, 5, 8, c("darkwood", 1))
    px(img, 6, 8, c("wood", 5))
    px(img, 7, 8, c("darkwood", 2))
    px(img, 6, 9, c("darkwood", 0))
    px(img, 5, 9, c("darkwood", 2))

    return img


def draw_hunters_lantern_case():
    """32x32: Open square leather case holding broad amber lantern upright, black loop rising above stiff lid folded against ground."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under square leather case & folded stiff lid
    hline(img, 3, 20, 29, c("asphalt", 0))
    hline(img, 2, 21, 30, c("pavement", 0))
    px(img, 2, 29, c("pavement", 0))
    # Shadow cavern under the open sloped stiff lid resting on the ground
    for y in range(24, 30):
        x_start = 19
        x_end = min(30, 19 + (y - 18) * 2)
        hline(img, x_start, x_end, y, c("asphalt", 0))
    hline(img, 20, 30, 30, c("pavement", 0))
    px(img, 30, 29, c("pavement", 0))

    # 2. Stiff square leather lid hinged at right rim (x=19, y=13..19) and folded down-right against the ground (x=29..30, y=22..29)
    # Polygon of stiff lid top/inner plane: (19,13) -> (30,21) -> (30,28) -> (19,20)
    for x in range(19, 31):
        t = (x - 19) / 11.0
        y_back = int(round(13 + 8 * t))
        y_front = int(round(19 + 9 * t))
        # Thick rigid front edge slab (2px thick stiff leather lid edge)
        y_slab = y_front + 1
        for y in range(y_back, y_slab + 1):
            if y == y_back or y == y_slab or x == 30:
                px(img, x, y, c("cha", 0))
            elif y == y_front:
                # Front-facing rigid lid thickness
                px(img, x, y, c("cha", 3) if x < 25 else c("cha", 2))
            elif y == y_back + 1:
                # Raised upper flange of stiff box-lid
                px(img, x, y, c("cha", 5) if x < 26 else c("cha", 4))
            elif y == y_front - 1 or x == 29:
                # Raised lower/outer flange of stiff box-lid
                px(img, x, y, c("cha", 4) if x < 24 else c("cha", 3))
            else:
                # Recessed inner suede/leather lining of the open stiff lid
                if (x + y) % 5 == 0:
                    px(img, x, y, c("cedar", 3))
                elif y <= y_back + 3:
                    px(img, x, y, c("cha", 3))
                else:
                    px(img, x, y, c("cedar", 4) if x < 26 else c("cha", 4))

    # Brass clasp tongue / strap on outer edge of lid resting against the ground (x=28..30, y=25..28)
    px(img, 28, 25, c("yellow", 2))
    px(img, 29, 25, c("yellow", 4))
    px(img, 29, 26, c("yellow", 5))
    px(img, 30, 26, c("yellow", 2))
    px(img, 29, 27, c("yellow", 3))
    px(img, 30, 27, c("yellow", 1))
    px(img, 30, 28, c("cha", 0))

    # 3. Open square leather case: 3/4 top rim & dark padded interior (x=2..19, y=12..19)
    # Slight 1px perspective taper on back row y=12..13
    hline(img, 3, 18, 12, c("cha", 0))
    hline(img, 3, 18, 13, c("cha", 5))
    px(img, 2, 13, c("cha", 0))
    px(img, 19, 13, c("cha", 0))

    for y in range(14, 19):
        px(img, 2, y, c("cha", 0))
        px(img, 3, y, c("cha", 6) if y <= 16 else c("cha", 5))
        px(img, 4, y, c("cha", 3))
        # Deep interior cavity of the open square case
        for x in range(5, 17):
            px(img, x, y, c("darkwood", 0) if y <= 15 else c("darkwood", 1))
        px(img, 17, y, c("cha", 2))
        px(img, 18, y, c("cha", 4))
        px(img, 19, y, c("cha", 1))

    # Leather hinge straps joining case right rim to folded lid
    px(img, 19, 14, c("ibushi", 3))
    px(img, 19, 15, c("ibushi", 2))
    px(img, 19, 17, c("ibushi", 3))
    px(img, 19, 18, c("ibushi", 2))

    # 4. Broad amber lantern standing upright inside the open case (centered x=10.5, width 12px: x=5..16)
    # Lower metal fount/base nestled inside the open case (x=6..15, y=16..18)
    for y in range(16, 19):
        for x in range(6, 16):
            if x == 6 or x == 15:
                px(img, x, y, c("kuro", 0))
            elif x <= 9:
                px(img, x, y, c("kuro", 3))
            elif x <= 12:
                px(img, x, y, c("kuro", 2))
            else:
                px(img, x, y, c("kuro", 1))

    # Broad glowing amber glass drum / globe (x=5..16, y=8..16)
    for y in range(8, 17):
        x_min = 6 if y in (8, 16) else 5
        x_max = 15 if y in (8, 16) else 16
        for x in range(x_min, x_max + 1):
            # Outer black iron cage side struts
            if x == x_min:
                px(img, x, y, c("kuro", 0) if y in (8, 16) else c("kuro", 1))
                continue
            if x == x_max:
                px(img, x, y, c("kuro", 0))
                continue

            # Radial glowing amber lantern core centered around (10.3, 12.2)
            dx = (x - 10.3) / 4.5
            dy = (y - 12.2) / 4.2
            dist = math.sqrt(dx * dx + dy * dy)

            if dist < 0.25:
                col = c("cream", 6)
            elif dist < 0.45:
                col = c("yellow", 5)
            elif dist < 0.68:
                col = c("yellow", 4)
            elif dist < 0.88:
                col = c("orange", 4)
            elif dist < 1.08:
                col = c("orange", 3)
            else:
                col = c("orange", 2) if x < 11 else c("orange", 1)
            px(img, x, y, col)

    # Top-left glass specular highlight & thin protective wire guard ring across globe
    px(img, 7, 9, c("cream", 6))
    px(img, 7, 10, c("yellow", 5))
    px(img, 8, 9, c("yellow", 5))
    # Horizontal wire guard at y=12 (warm dark bronze/iron over amber glass)
    for x in range(6, 16):
        if x in (6, 15):
            px(img, x, 12, c("kuro", 1))
        elif x in (10, 11):
            px(img, x, 12, c("orange", 4))
        else:
            px(img, x, 12, c("orange", 2))

    # Broad black metal ventilator hood / cap (x=5..16, y=4..7)
    # Wide hood brim at y=7
    hline(img, 5, 16, 7, c("kuro", 0))
    hline(img, 6, 9, 7, c("kuro", 4))
    hline(img, 10, 12, 7, c("kuro", 2))
    hline(img, 13, 15, 7, c("kuro", 1))
    # Domed cap y=5..6
    px(img, 6, 6, c("kuro", 0))
    hline(img, 7, 10, 6, c("kuro", 3))
    hline(img, 11, 13, 6, c("kuro", 2))
    px(img, 14, 6, c("kuro", 1))
    px(img, 15, 6, c("kuro", 0))

    px(img, 7, 5, c("kuro", 0))
    px(img, 8, 5, c("kuro", 4))
    px(img, 9, 5, c("kuro", 3))
    hline(img, 10, 12, 5, c("kuro", 2))
    px(img, 13, 5, c("kuro", 1))
    px(img, 14, 5, c("kuro", 0))

    # Vent crown y=4
    px(img, 9, 4, c("kuro", 0))
    px(img, 10, 4, c("kuro", 3))
    px(img, 11, 4, c("kuro", 2))
    px(img, 12, 4, c("kuro", 0))

    # 5. Prominent black loop rising upright above everything (x=7..14, y=1..5)
    # Thick readable black metal arch with open center (x=9..12, y=3)
    hline(img, 9, 12, 1, c("kuro", 0))
    hline(img, 8, 13, 2, c("kuro", 0))
    # Carve inner hollow of loop at y=2..4
    px(img, 10, 2, c("kuro", 1))
    px(img, 11, 2, c("kuro", 1))
    px(img, 9, 2, c("kuro", 3))  # top-left glint on black loop
    px(img, 10, 1, c("kuro", 2))
    # Left & right vertical loop sides
    for y in (3, 4):
        px(img, 7, y, c("kuro", 0))
        px(img, 8, y, c("kuro", 2) if y == 3 else c("kuro", 1))
        px(img, 13, y, c("kuro", 1))
        px(img, 14, y, c("kuro", 0))
    # Clear hollow inside loop
    for y in (3, 4):
        for x in range(9, 13):
            if y == 4 and x in (9, 10, 11, 12):
                continue
            img.putpixel((x, y), (0, 0, 0, 0))
    img.putpixel((9, 4), c("kuro", 0))
    img.putpixel((12, 4), c("kuro", 0))
    img.putpixel((10, 4), c("kuro", 3))
    img.putpixel((11, 4), c("kuro", 2))
    img.putpixel((8, 3), c("kuro", 3))

    # 6. Front rim & front wall of open square leather case (drawn over lantern bottom y=18..28)
    # Front rim top edge y=18..19 (warm amber bounce highlight in middle from lantern!)
    px(img, 2, 18, c("cha", 0))
    hline(img, 3, 7, 18, c("cha", 6))
    hline(img, 8, 13, 18, c("cha", 7))  # lantern glow on front leather lip
    hline(img, 14, 18, 18, c("cha", 5))
    px(img, 19, 18, c("cha", 0))

    px(img, 2, 19, c("cha", 0))
    hline(img, 3, 10, 19, c("cha", 4))
    hline(img, 11, 18, 19, c("cha", 3))
    px(img, 19, 19, c("cha", 0))

    # Front leather face y=20..28
    for y in range(20, 28):
        px(img, 2, y, c("cha", 0))
        px(img, 19, y, c("cha", 0))
        for x in range(3, 19):
            # Stitched corner reinforcement panels (x=3..4 and x=17..18)
            if x in (3, 4):
                col = c("cha", 5) if (x == 3 and y < 25) else c("cha", 4)
            elif x in (17, 18):
                col = c("cha", 2) if x == 17 else c("cha", 1)
            else:
                # Recessed front saddle-leather panel shaded top-left to bottom-right
                if y == 20:
                    col = c("cha", 2)
                elif y == 27:
                    col = c("cha", 1)
                elif x + (y - 20) < 14:
                    col = c("cha", 4)
                elif x + (y - 20) < 19:
                    col = c("cha", 3)
                else:
                    col = c("cha", 2)
            px(img, x, y, col)

    # Corner stitch accents
    for y in (21, 23, 25):
        px(img, 4, y, c("cha", 6))
        px(img, 17, y, c("cha", 3))

    # Bottom leather outline y=28
    hline(img, 2, 19, 28, c("cha", 0))

    # Center leather strap keeper & brass buckle receiver on front wall (x=9..12, y=21..26)
    rect(img, 9, 21, 12, 26, c("cha", 1))
    rect(img, 10, 21, 11, 26, c("cha", 2))
    # Gleaming brass buckle frame (x=9..12, y=22..25)
    rect(img, 9, 22, 12, 25, c("yellow", 2))
    px(img, 9, 22, c("yellow", 5))
    px(img, 10, 22, c("yellow", 4))
    px(img, 9, 23, c("yellow", 4))
    px(img, 10, 23, c("cha", 1))
    px(img, 11, 23, c("cha", 0))
    px(img, 10, 24, c("yellow", 3))
    px(img, 11, 24, c("yellow", 3))

    return img


def draw_lodge_fishing_wader_tub():
    """32x32: Low oval pine tub holding folded green waders, with two thick boot soles projecting over opposite sides of the rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cx, cy = 15.5, 13.5
    rx_out, ry_out = 11.6, 5.4  # x=4..27, y=8..19

    # Precompute front rim curve and low stave bottom curve per column x in 4..27
    rim_front = {}
    tub_bot = {}
    for x in range(4, 28):
        nx = (x - cx) / rx_out
        val = max(0.0, 1.0 - nx * nx)
        dy = ry_out * math.sqrt(val)
        rim_front[x] = int(round(cy + dy))
        # Slight inward taper on low tub wall (x=5..26 full bottom)
        wall_h = 8.5 if abs(nx) < 0.85 else 6.5
        tub_bot[x] = int(round(cy + dy * 0.92 + wall_h))

    # 1. Soft opaque contact shadow under the oval pine tub (x=5..26)
    for x in range(5, 27):
        yb = tub_bot[x]
        px(img, x, yb + 1, c("asphalt", 0) if 7 <= x <= 24 else c("pavement", 0))
        if 8 <= x <= 23:
            px(img, x, yb + 2, c("pavement", 0))

    # 2. Low oval pine tub: back/top rim & dark interior basin (y=8..19)
    rx_in, ry_in = 9.6, 3.8
    for y in range(8, 20):
        for x in range(4, 28):
            nx = (x - cx) / rx_out
            ny = (y - cy) / ry_out
            d_out = nx * nx + ny * ny
            if d_out <= 1.05:
                nxi = (x - cx) / rx_in
                nyi = (y - (cy + 0.3)) / ry_in
                d_in = nxi * nxi + nyi * nyi
                if d_in < 1.0:
                    px(img, x, y, c("cedar", 1) if y < 13 else c("cedar", 2))
                else:
                    # Outer outline on back arc
                    is_outer = False
                    for dx, dy in ((-1, 0), (1, 0), (0, -1)):
                        if ((x + dx - cx) / rx_out) ** 2 + ((y + dy - cy) / ry_out) ** 2 > 1.05:
                            is_outer = True
                            break
                    if is_outer and y <= cy + 1:
                        px(img, x, y, c("cedar", 0))
                    else:
                        # Top wooden rim plane lit from top-left
                        if x + y < 26:
                            px(img, x, y, c("cedar", 6))
                        elif x + y < 32:
                            px(img, x, y, c("cedar", 5))
                        else:
                            px(img, x, y, c("cedar", 4))

    # 3. Low pine stave front wall (x=4..27, from rim_front[x] down to tub_bot[x])
    stave_seams = {8, 12, 16, 20, 24}
    for x in range(4, 28):
        yt = min(int(round(cy)), rim_front[x]) if x in (4, 27) else rim_front[x]
        yb = tub_bot[x]
        # Slight barrel taper: clip outer bottom corner of x=4 and x=27
        if x in (4, 27):
            yb -= 2
        for y in range(yt, yb + 1):
            if x in (4, 27) or y == yb or (x in (5, 26) and y >= yb - 1):
                px(img, x, y, c("cedar", 0))
                continue

            # Horizontal cylindrical lighting across pine staves (bright front-left -> shaded right)
            if x <= 8:
                base_idx = 5 if y < yb - 2 else 4
            elif x <= 13:
                base_idx = 5 if y <= yt + 2 else 4
            elif x <= 19:
                base_idx = 4 if y < yb - 2 else 3
            elif x <= 23:
                base_idx = 3 if y < yb - 2 else 2
            else:
                base_idx = 2 if y < yb - 2 else 1

            # Top-left bright pine highlight just under rim
            if 6 <= x <= 11 and yt + 1 <= y <= yt + 2:
                base_idx = 6

            # Vertical stave seam lines
            if x in stave_seams:
                base_idx = max(1, base_idx - 2)

            px(img, x, y, c("cedar", base_idx))

        # Riveted dark iron hoop band wrapping across middle of low pine staves
        if 5 <= x <= 26:
            yh = rim_front[x] + 4
            if yh < yb:
                if x <= 11:
                    h_top, h_bot = c("ibushi", 4), c("ibushi", 2)
                elif x <= 19:
                    h_top, h_bot = c("ibushi", 3), c("ibushi", 1)
                else:
                    h_top, h_bot = c("ibushi", 2), c("ibushi", 0)
                px(img, x, yh, h_top)
                if yh + 1 < yb:
                    px(img, x, yh + 1, h_bot)
                # Iron rivets
                if x in (7, 14, 21):
                    px(img, x, yh, c("ibushi", 6) if x < 18 else c("ibushi", 4))

    # 4. Folded green fishing waders piled inside the oval tub (x=6..25, y=5..17)
    # Bottom folded legs layer filling the basin (x=6..25, y=10..17)
    for y in range(10, 18):
        for x in range(6, 26):
            nxi = (x - cx) / 9.7
            nyi = (y - 13.7) / 4.0
            if nxi * nxi + nyi * nyi <= 1.0:
                if y >= 15 or x >= 22:
                    px(img, x, y, c("midori", 2))
                elif x <= 12:
                    px(img, x, y, c("midori", 4))
                else:
                    px(img, x, y, c("midori", 3))

    # Middle folded thigh/torso roll (x=7..24, y=8..14)
    for y in range(8, 15):
        for x in range(7, 25):
            nx = (x - 15.5) / 8.8
            ny = (y - 11.2) / 3.3
            if nx * nx + ny * ny <= 1.0:
                if y == 14 or (y == 13 and 9 <= x <= 22):
                    px(img, x, y, c("midori", 1))  # deep fold shadow crease
                elif y <= 9 and x <= 17:
                    px(img, x, y, c("midori", 5))
                elif x <= 18:
                    px(img, x, y, c("midori", 4))
                else:
                    px(img, x, y, c("midori", 2))

    # Top folded chest-bib flap rising slightly above back rim (x=9..22, y=5..11)
    for y in range(5, 12):
        for x in range(9, 23):
            nx = (x - 15.2) / 6.8
            ny = (y - 8.2) / 3.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                # Check top boundary above tub back rim (y <= 8) for dark midori[0] outline
                is_top_edge = (((x - 15.2) / 6.8) ** 2 + ((y - 1 - 8.2) / 3.2) ** 2 > 1.0)
                if is_top_edge and y <= 8:
                    px(img, x, y, c("midori", 0))
                elif y >= 10 and 10 <= x <= 20:
                    px(img, x, y, c("midori", 1))  # lower fold crease
                elif x <= 14 and y <= 7:
                    px(img, x, y, c("midori", 6))  # bright top-left rubberized fabric sheen
                elif x <= 17 and y <= 9:
                    px(img, x, y, c("midori", 5))
                elif x <= 19:
                    px(img, x, y, c("midori", 4))
                else:
                    px(img, x, y, c("midori", 3))

    # Brown web suspender strap & brass clip buckle draped over folded wader bib
    suspender_pts = [(12, 6), (13, 7), (13, 8), (14, 8), (14, 9), (14, 10), (15, 11)]
    for sx, sy in suspender_pts:
        px(img, sx, sy, c("cha", 4))
        px(img, sx + 1, sy, c("cha", 2))
    # Brass wader buckle at (13..14, 8..9)
    px(img, 13, 8, c("yellow", 5))
    px(img, 14, 8, c("yellow", 3))
    px(img, 13, 9, c("yellow", 3))
    px(img, 14, 9, c("yellow", 1))

    # Re-establish crisp front pine wooden rim lip in center (x=8..23) in front of folded waders
    for x in range(8, 24):
        yr = rim_front[x]
        px(img, x, yr - 2, c("cedar", 1))  # inner rim lip shadow
        px(img, x, yr - 1, c("cedar", 5) if x <= 15 else c("cedar", 4))
        px(img, x, yr, c("cedar", 3) if x <= 16 else c("cedar", 2))

    # 5. Two thick boot soles projecting over opposite sides of the rim (Left x=1..8, Right x=23..30)

    # --- LEFT BOOT & THICK LUGGED SOLE (projecting over left rim x=1..8, y=9..20) ---
    # Cast shadow on left outer pine stave wall under overhanging boot
    px(img, 4, 19, c("cedar", 0))
    px(img, 5, 19, c("cedar", 1))
    px(img, 5, 20, c("cedar", 1))
    px(img, 6, 20, c("cedar", 2))

    # Green rubber boot shaft/ankle draping out of waders over left wooden rim (x=4..8, y=10..17)
    for y in range(10, 18):
        x_end = 8 if y <= 15 else 7
        for x in range(4, x_end + 1):
            if y == 10 or (y == 17 and x <= 6):
                px(img, x, y, c("midori", 0))
            elif y == 11:
                px(img, x, y, c("midori", 5) if x <= 6 else c("midori", 4))
            elif y <= 14:
                px(img, x, y, c("midori", 3))
            else:
                px(img, x, y, c("midori", 1))

    # Thick midsole/welt profile slab behind left outsole (x=3..5, y=10..19)
    for y in range(10, 20):
        if y in (10, 19):
            px(img, 4, y, c("kuro", 0))
            px(img, 5, y, c("darkwood", 0))
        else:
            px(img, 4, y, c("kuro", 4) if y <= 14 else c("kuro", 3))
            px(img, 5, y, c("cha", 3) if y <= 15 else c("cha", 1))

    # Outward-facing thick lugged boot outsole footprint (x=1..4, y=10..20)
    # Classic boot-sole silhouette: broad toe pad (y=11..14), indented arch waist (y=15..16), chunky heel (y=17..19)
    left_sole_rows = {
        10: (2, 4),
        11: (1, 4),
        12: (1, 4),
        13: (1, 4),
        14: (1, 4),
        15: (2, 4),
        16: (2, 4),
        17: (1, 4),
        18: (1, 4),
        19: (1, 4),
        20: (2, 4),
    }
    for y, (xl, xr) in left_sole_rows.items():
        for x in range(xl, xr + 1):
            if y in (10, 20) or x == xl or x == xr:
                px(img, x, y, c("kuro", 0))
            elif y in (12, 14, 18):
                # Deep horizontal lug tread grooves
                px(img, x, y, c("kuro", 1))
            elif y in (15, 16):
                # Recessed arch waist
                px(img, x, y, c("kuro", 2))
            else:
                # Raised thick rubber tread pads
                px(img, x, y, c("kuro", 4) if x == 2 and y <= 14 else c("kuro", 3))

    # --- RIGHT BOOT & THICK LUGGED SOLE (projecting over right rim x=23..30, y=9..20) ---
    # Cast shadow on right outer pine stave wall under overhanging boot
    px(img, 27, 19, c("cedar", 0))
    px(img, 26, 19, c("cedar", 0))
    px(img, 26, 20, c("cedar", 1))
    px(img, 25, 20, c("cedar", 1))

    # Green rubber boot shaft/ankle draping out of waders over right wooden rim (x=23..27, y=10..17)
    for y in range(10, 18):
        x_start = 23 if y <= 15 else 24
        for x in range(x_start, 28):
            if y == 10 or (y == 17 and x >= 25):
                px(img, x, y, c("midori", 0))
            elif y == 11:
                px(img, x, y, c("midori", 4))
            elif y <= 14:
                px(img, x, y, c("midori", 2))
            else:
                px(img, x, y, c("midori", 1))

    # Thick midsole/welt profile slab behind right outsole (x=26..28, y=10..19)
    for y in range(10, 20):
        if y in (10, 19):
            px(img, 26, y, c("darkwood", 0))
            px(img, 27, y, c("kuro", 0))
        else:
            px(img, 26, y, c("cha", 2) if y <= 15 else c("cha", 1))
            px(img, 27, y, c("kuro", 3) if y <= 14 else c("kuro", 2))

    # Outward-facing thick lugged boot outsole footprint (x=27..30, y=10..20)
    right_sole_rows = {
        10: (27, 29),
        11: (27, 30),
        12: (27, 30),
        13: (27, 30),
        14: (27, 30),
        15: (27, 29),
        16: (27, 29),
        17: (27, 30),
        18: (27, 30),
        19: (27, 30),
        20: (27, 29),
    }
    for y, (xl, xr) in right_sole_rows.items():
        for x in range(xl, xr + 1):
            if y in (10, 20) or x == xl or x == xr:
                px(img, x, y, c("kuro", 0))
            elif y in (12, 14, 18):
                # Deep horizontal lug tread grooves
                px(img, x, y, c("kuro", 0) if x == 29 else c("kuro", 1))
            elif y in (15, 16):
                # Recessed arch waist
                px(img, x, y, c("kuro", 1))
            else:
                # Raised thick rubber tread pads (shaded slightly darker than left boot)
                px(img, x, y, c("kuro", 3) if x == 28 and y <= 14 else c("kuro", 2))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-blanket-bolster", (32, 16), draw_lodge_blanket_bolster()),
        ("fa-hunters-lantern-case", (32, 32), draw_hunters_lantern_case()),
        ("fa-lodge-fishing-wader-tub", (32, 32), draw_lodge_fishing_wader_tub()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()