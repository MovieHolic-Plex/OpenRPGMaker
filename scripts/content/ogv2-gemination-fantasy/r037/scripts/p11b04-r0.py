import sys
import os
import math
import random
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

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}

def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)

def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), col)

def validate_sprite(img, name):
    if img.size != (32, 32):
        raise ValueError(f"{name}: expected 32x32, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: invalid RGB {(r,g,b)} at ({x},{y})")


def draw_stone_acorn():
    """
    fa-temple-stone-acorn: Upright grey granite acorn sculpture on a square 3/4 stone plinth.
    Strict 3/4 top-down: visible square plinth top plane, smooth rounded upright nut body
    tapering slightly toward a bottom point seated in a carved socket, distinct textured
    knobbly cap crowning the top with its 3/4 top plane visible, and a short bent stone stem.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Ramps:
    # Plinth: pavement (cool dark stone base)
    # Nut body: concrete (smooth light grey granite)
    # Acorn cap & stem: stone / flagstone (warmer/darker textured carved granite so cap contrasts clearly)
    pl = PAL["pavement"]
    gr = PAL["concrete"]
    cp = PAL["ibushi"]
    sh = PAL["asphalt"]
    ms = PAL["moss"]

    # 1. Soft opaque contact shadow under the square plinth
    fill_ellipse(img, 16.0, 28.5, 13.0, 2.6, sh[0])
    draw.rectangle([4, 29, 27, 30], fill=sh[0])
    draw.rectangle([6, 30, 25, 30], fill=sh[1])

    # 2. Square 3/4 top-down stone plinth (bottom tier + stepped upper collar)
    # Outer plinth bounds: x=4..27, top plane y=21..25, front vertical face y=25..29
    # Plinth outline box
    draw.rectangle([4, 21, 27, 29], fill=pl[0])
    # Plinth top plane (3/4 perspective flat rectangle with slight corner chamfers)
    put(img, 4, 21, (0, 0, 0, 0))
    put(img, 27, 21, (0, 0, 0, 0))
    put(img, 4, 29, (0, 0, 0, 0))
    put(img, 27, 29, (0, 0, 0, 0))
    put(img, 5, 21, pl[0])
    put(img, 26, 21, pl[0])

    # Top plane fill (y=22..25): lit top-left, slightly shaded right
    for y in range(22, 26):
        for x in range(5, 27):
            col = pl[4]
            if x < 10 and y <= 23:
                col = pl[5]
            elif x > 21:
                col = pl[3]
            put(img, x, y, col)

    # Top front edge highlight (bevel line separating top plane from front face)
    for x in range(5, 27):
        put(img, x, 25, pl[5] if x < 19 else pl[4])

    # Front vertical face of plinth (y=26..28)
    for y in range(26, 29):
        for x in range(5, 27):
            if y == 28:
                col = pl[1]
            elif x < 11:
                col = pl[3]
            elif x < 21:
                col = pl[2]
            else:
                col = pl[1]
            put(img, x, y, col)

    # Carved vertical mason joints & subtle temple moss speck on plinth front
    put(img, 11, 26, pl[1]); put(img, 11, 27, pl[1])
    put(img, 20, 26, pl[0]); put(img, 20, 27, pl[0])
    put(img, 6, 28, ms[1]); put(img, 7, 28, ms[2]); put(img, 24, 28, ms[1])

    # Inner recessed/stepped saddle ring on plinth top (anchors the upright acorn tip)
    fill_ellipse(img, 15.5, 23.8, 7.2, 2.2, pl[1])
    fill_ellipse(img, 15.5, 23.4, 6.4, 1.8, pl[2])
    # Contact cast shadow of the acorn body onto plinth top (shifted slightly bottom-right)
    fill_ellipse(img, 16.5, 23.8, 5.8, 1.6, pl[0])

    # 3. Upright smooth grey granite Acorn Nut Body
    # Geometry: wide under the cap (y=12..17), tapering smoothly to a rounded bottom point at y=24
    nut_mask = set()
    for y in range(11, 25):
        # Normalized vertical t from top of nut (y=11) to bottom tip (y=24)
        t = (y - 11) / 13.0
        # Classic upright acorn profile: full shoulder, gentle taper to a blunt point at bottom
        if t < 0.35:
            half_w = 6.8 + 0.5 * math.sin((t / 0.35) * (math.pi / 2))
        else:
            u = (t - 0.35) / 0.65
            half_w = 7.3 * (1.0 - 0.68 * (u ** 1.45))
        if y == 24:
            half_w = 1.6
        for x in range(6, 26):
            if abs(x - 15.5) <= half_w:
                nut_mask.add((x, y))

    # Draw smooth shaded granite nut interior + outline in concrete[0]
    for (x, y) in nut_mask:
        is_edge = any((x + dx, y + dy) not in nut_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, gr[0])
        else:
            # 3D spherical/ovoid lighting from top-left (-0.55, -0.45)
            nx = (x - 15.5) / 7.2
            ny = (y - 16.5) / 7.5
            # Light distance
            d = math.hypot(nx + 0.42, ny + 0.35)
            if d < 0.32:
                col = gr[6]  # specular smooth granite gleam
            elif d < 0.62:
                col = gr[5]
            elif d < 0.95:
                col = gr[4]
            elif d < 1.28:
                col = gr[3]
            elif d < 1.55:
                col = gr[2]
            else:
                col = gr[1]

            # Shadow directly beneath the overhanging cap rim (y=12..13)
            if y <= 13:
                col = gr[1] if x > 15 else gr[2]
            # Subtle granite speckle (very sparse so nut stays clearly smooth vs knobbly cap)
            if (x, y) in ((18, 17), (14, 20), (19, 20)):
                col = gr[2]
            if (x, y) in ((12, 18),):
                col = gr[5]
            put(img, x, y, col)

    # Small bottom finial point detail seated cleanly in socket
    put(img, 15, 24, gr[0])
    put(img, 16, 24, gr[0])
    put(img, 15, 23, gr[3])
    put(img, 16, 23, gr[1])

    # 4. Textured Knobbly Acorn Cap (Cupule) crowning the top in 3/4 view
    # Wider than the nut body (x=7..24, y=4..13) with a curved front rim dipping to y=13
    # and a clearly visible 3/4 elliptical top plane (y=4..9)
    cap_mask = set()
    for y in range(4, 14):
        for x in range(6, 26):
            dx = (x - 15.5)
            # Dome envelope: elliptical top + overhanging scalloped rim
            # Top ellipse centered at (15.5, 8.8), rx=8.6, ry=4.6
            in_dome = ((dx / 8.6) ** 2 + ((y - 8.8) / 4.6) ** 2) <= 1.0
            # Lower overhanging front skirt of cap curving down in 3/4 perspective
            rim_y = 11.4 + 1.5 * math.cos(min(1.0, abs(dx) / 8.5) * (math.pi / 2))
            in_skirt = (y >= 8) and (y <= rim_y) and (abs(dx) <= 8.5)
            if in_dome or in_skirt:
                cap_mask.add((x, y))

    for (x, y) in cap_mask:
        is_edge = any((x + dx, y + dy) not in cap_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, cp[0])
        else:
            # Separate 3/4 top plane of cap (y <= 8) from curved front band (y >= 9)
            nx = (x - 15.5) / 8.5
            # Checker/diamond scale pattern for unmistakable knobbly acorn cupule texture
            knob = ((x + (y % 2)) % 2 == 0)

            if y <= 8:
                # Top plane of cap: well-lit from top-left
                base_idx = 5 if nx < -0.15 else (4 if nx < 0.35 else 3)
                if y == 5 and nx < 0.1:
                    base_idx = 6
                idx = base_idx + (1 if knob else -1)
            else:
                # Front knobbly band of cap: shows depth and bold scale relief
                if nx < -0.45:
                    base_idx = 5
                elif nx < 0.05:
                    base_idx = 4
                elif nx < 0.45:
                    base_idx = 3
                else:
                    base_idx = 2
                if y >= 11:
                    base_idx -= 1
                idx = base_idx + (1 if knob else -1)

            idx = max(1, min(6, idx))
            put(img, x, y, cp[idx])

    # Crisp dark scalloped under-rim shadow separating knobbly cap from smooth nut body
    for x in range(8, 24):
        dx = abs(x - 15.5)
        ry = int(round(11.4 + 1.5 * math.cos(min(1.0, dx / 8.5) * (math.pi / 2))))
        put(img, x, ry, cp[0])
        # Highlight knobs just above the rim on the lit left/center side
        if 9 <= x <= 18 and (x % 2 == 1):
            put(img, x, ry - 1, cp[5] if x < 15 else cp[4])

    # Subtle recessed ring on cap top plane around the stem base
    for x in range(14, 18):
        put(img, x, 6, cp[1])

    # 5. Short bent granite stem rising from top center of the cap (x=14..19, y=1..6)
    stem_pixels = {
        # Outline (cp[0])
        (14, 5): cp[0], (14, 4): cp[0], (14, 3): cp[0],
        (15, 2): cp[0], (16, 1): cp[0], (17, 1): cp[0], (18, 1): cp[0],
        (19, 2): cp[0], (19, 3): cp[0], (18, 4): cp[0], (17, 5): cp[0],
        (15, 6): cp[0], (16, 6): cp[0],
        # Lit top/left & shaded bottom/right interior of bent stem
        (15, 5): cp[4], (16, 5): cp[2],
        (15, 4): cp[5], (16, 4): cp[3], (17, 4): cp[1],
        (15, 3): cp[6], (16, 3): cp[4], (17, 3): cp[2], (18, 3): cp[2],
        (16, 2): cp[6], (17, 2): cp[5], (18, 2): cp[4],  # cut tip top face
    }
    for (sx, sy), scol in stem_pixels.items():
        put(img, sx, sy, scol)

    return img


def draw_marigold_puff(img, cx, cy, size, rng):
    """
    Draws a single round marigold flower head (2x2 or 3x3 cluster) with ruffled
    top-left highlight, rich orange body, and warm shadow on bottom-right.
    """
    or_r = PAL["orange"]
    yl_r = PAL["yellow"]

    if size == 3:
        # 3x3 cross/round blossom so adjacent puffs read as distinct round flowers on a string
        coords = [
                      (0, -1),
            (-1,  0), (0,  0), (1,  0),
                      (0,  1),
            (-1, -1),          (1,  1)
        ]
        # Base dark outline/crevice tucked on bottom-right
        put(img, cx + 1, cy + 1, or_r[1])
        put(img, cx, cy + 1, or_r[2])
        put(img, cx + 1, cy, or_r[3])
        # Mid orange petals
        put(img, cx - 1, cy, or_r[4])
        put(img, cx, cy - 1, or_r[4])
        # Bright golden marigold highlight on top-left & center
        put(img, cx - 1, cy - 1, yl_r[4] if rng.random() < 0.6 else or_r[5])
        put(img, cx, cy, or_r[5] if rng.random() < 0.5 else yl_r[3])
    else:
        # Compact 2x2 round marigold puff
        put(img, cx, cy, yl_r[4] if rng.random() < 0.45 else or_r[5])
        put(img, cx + 1, cy, or_r[4])
        put(img, cx, cy + 1, or_r[3])
        put(img, cx + 1, cy + 1, or_r[1])


def draw_garland_ring(img, points, outline_only=False, rng=None):
    """
    Draws a continuous thick beaded garland loop of round orange marigold blossoms.
    First pass lays down dark orange[0] outline around the beaded path; second pass
    renders distinct round marigold puffs along the loop so it unmistakably reads
    as strung flower loops rather than a flat blob or animal face.
    """
    or_r = PAL["orange"]
    if outline_only:
        for (px, py, sz) in points:
            if sz == 3:
                for dy in range(-2, 3):
                    for dx in range(-2, 3):
                        if abs(dx) + abs(dy) <= 3:
                            put(img, px + dx, py + dy, or_r[0])
            else:
                for dy in range(-1, 3):
                    for dx in range(-1, 3):
                        if not ((dx == -1 and dy == -1) or (dx == 2 and dy == -1) or (dx == -1 and dy == 2) or (dx == 2 and dy == 2)):
                            put(img, px + dx, py + dy, or_r[0])
    else:
        for (px, py, sz) in points:
            draw_marigold_puff(img, px, py, sz, rng)


def sample_ellipse_beads(cx, cy, rx, ry, count, angle_offset=0.0, size_pattern=(3, 2)):
    pts = []
    for i in range(count):
        ang = angle_offset + (2.0 * math.pi * i) / count
        x = int(round(cx + rx * math.cos(ang)))
        y = int(round(cy + ry * math.sin(ang)))
        sz = size_pattern[i % len(size_pattern)]
        pts.append((x, y, sz))
    return pts


def draw_garland_basket():
    """
    fa-temple-garland-basket: Low wide red wicker basket seen from 3/4 top-down angle,
    filled with clearly visible coiled loops of round orange marigold flower garlands,
    plus one complete flower garland ring tipped over the near front-right rim touching
    the ground. Carefully avoids any symmetrical eye/snout spots (zero face pareidolia).
    """
    rng = random.Random(202612)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ramps:
    # Red lacquered/dyed wicker basket: brick / red / aka
    # Marigold flowers: orange + yellow highlights
    # Sparse green calyx/stem flecks: foliage
    # Contact shadow: asphalt
    wk = PAL["brick"]
    rd = PAL["red"]
    or_r = PAL["orange"]
    yl_r = PAL["yellow"]
    fl = PAL["foliage"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow on ground under basket + under spilled front-right garland ring
    fill_ellipse(img, 15.0, 24.8, 12.8, 4.2, sh[0])
    fill_ellipse(img, 20.5, 28.2, 6.8, 2.4, sh[0])
    fill_ellipse(img, 15.0, 24.5, 11.2, 3.2, sh[1])

    # 2. Low Wide Red Wicker Basket Body (front/side woven wall + back rim)
    # Basket center: cx=15.0, top opening ellipse centered at cy=13.5 (rx=12.5, ry=5.5)
    # Bottom base ellipse centered at cy=22.5 (rx=10.2, ry=4.2) -> clearly low, wide, 3/4 top-down!
    basket_wall = set()
    for y in range(8, 27):
        for x in range(2, 29):
            # Interpolate horizontal radius between rim (y=13.5) and base (y=22.5)
            if y <= 13:
                # Upper half of top opening ellipse
                dx = (x - 15.0) / 12.6
                dy = (y - 13.5) / 5.6
                if dx * dx + dy * dy <= 1.0:
                    basket_wall.add((x, y))
            else:
                t = min(1.0, max(0.0, (y - 13.5) / 9.0))
                rx_y = 12.6 * (1.0 - t) + 10.2 * t
                cy_y = 13.5 * (1.0 - t) + 22.2 * t
                ry_y = 5.6 * (1.0 - t) + 4.2 * t
                # Check if inside swept frustum of the low basket
                dx = (x - 15.0) / rx_y
                dy = (y - cy_y) / ry_y
                if abs(x - 15.0) <= rx_y and y <= cy_y + ry_y * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx))):
                    basket_wall.add((x, y))

    # Render woven red wicker exterior (outline in brick[0], rich red/brick weave shading)
    for (x, y) in basket_wall:
        is_edge = any((x + dx, y + dy) not in basket_wall for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, wk[0])
        else:
            nx = (x - 15.0) / 12.0
            # Horizontal & diagonal wicker weave texture
            weave_hi = ((x + y) % 3 == 0) and (y % 2 == 0)
            weave_lo = ((x - y) % 3 == 0) and (y % 2 == 1)

            if nx < -0.45:
                base = 4
            elif nx < 0.15:
                base = 3
            elif nx < 0.55:
                base = 2
            else:
                base = 1

            # Darken toward bottom curvature of basket
            if y >= 24:
                base = max(1, base - 1)

            idx = base + (1 if weave_hi else (-1 if weave_lo else 0))
            idx = max(1, min(5, idx))
            # Mix red & brick ramps for warm dyed red wicker look
            col = rd[idx - 1] if (y % 2 == 0 and idx >= 2) else wk[idx]
            put(img, x, y, col)

    # Dark interior hollow of the open basket top plane (rx=11.0, ry=4.4 around (15.0, 13.5))
    for y in range(9, 19):
        for x in range(3, 28):
            dx = (x - 15.0) / 10.8
            dy = (y - 13.5) / 4.3
            if dx * dx + dy * dy <= 1.0:
                # Deep shaded basket interior (dark red-brown wicker + green leaf lining)
                put(img, x, y, wk[0] if y < 12 else wk[1])

    # Thick braided red wicker Back Rim (upper arc of opening y=8..14)
    for x in range(3, 28):
        for y in range(8, 15):
            dx = (x - 15.0) / 12.0
            dy = (y - 13.5) / 5.0
            d2 = dx * dx + dy * dy
            if y <= 13 and 0.72 <= d2 <= 1.05:
                if d2 > 0.94 or d2 < 0.77:
                    put(img, x, y, wk[0])
                else:
                    twist = (x % 3 == 0)
                    if x < 14:
                        put(img, x, y, rd[4] if twist else rd[3])
                    elif x < 21:
                        put(img, x, y, rd[3] if twist else rd[2])
                    else:
                        put(img, x, y, wk[2] if twist else wk[1])

    # 3. Coiled Orange Marigold Flower Garlands INSIDE the basket
    # To guarantee zero animal-face pareidolia and clearly show coiled strings of round flowers:
    # Draw overlapping nested elliptical garland coils at varied angles with dark crevices
    # and green calyx flecks between loops so each coil reads as a loop of round blossoms.

    # Layer A: Deep base coil nestled on left-back of basket interior
    coil_a = sample_ellipse_beads(12.5, 13.0, 6.2, 2.4, 13, angle_offset=0.2, size_pattern=(2, 2, 3))
    draw_garland_ring(img, coil_a, outline_only=True)
    draw_garland_ring(img, coil_a, outline_only=False, rng=rng)

    # Dark crevice + green leaf/stem knots separating coils
    for gx, gy in ((9, 13), (14, 12), (18, 12), (11, 15), (16, 14)):
        put(img, gx, gy, fl[1])
        put(img, gx + 1, gy, fl[3])

    # Layer B: Second coiled garland loop shifted right-back inside basket
    coil_b = sample_ellipse_beads(18.0, 12.8, 5.8, 2.3, 12, angle_offset=0.55, size_pattern=(3, 2))
    draw_garland_ring(img, coil_b, outline_only=True)
    draw_garland_ring(img, coil_b, outline_only=False, rng=rng)

    # Layer C: Upper central coiled garland loop resting prominently across top of pile
    # Notice its hollow dark interior center is off-axis (cx=14.2, cy=13.8) showing a clear loop hole!
    coil_c = sample_ellipse_beads(14.2, 13.6, 7.2, 2.7, 15, angle_offset=0.1, size_pattern=(3, 2, 3, 2))
    draw_garland_ring(img, coil_c, outline_only=True)
    # Re-open small dark hollow center inside coil_c so it unmistakably reads as a coiled loop/ring
    for hx in range(12, 17):
        put(img, hx, 13, or_r[0])
        put(img, hx, 14, wk[1])
    put(img, 13, 13, fl[2]); put(img, 15, 14, fl[1])
    draw_garland_ring(img, coil_c, outline_only=False, rng=rng)

    # 4. Red Wicker Front Rim (drawn OVER the inside coils so they clearly sit inside the basket,
    # before drawing the spilled garland ring that drapes OVER this front rim!)
    for x in range(3, 28):
        dx = (x - 15.0) / 12.1
        if abs(dx) <= 1.0:
            ry_center = 13.5 + 5.1 * math.sqrt(max(0.0, 1.0 - dx * dx))
            y_top = int(round(ry_center - 1.2))
            y_bot = int(round(ry_center + 1.1))
            if y_top >= 14:
                put(img, x, y_top, wk[0])
                for ry in range(y_top + 1, y_bot):
                    twist = ((x + ry) % 3 == 0)
                    if x < 12:
                        col = rd[4] if twist else rd[3]
                    elif x < 20:
                        col = rd[3] if twist else rd[2]
                    else:
                        col = wk[3] if twist else wk[2]
                    put(img, x, ry, col)
                put(img, x, y_bot, wk[0])

    # Crisp woven vertical ribs on visible front-left basket wall (x=5..15, y=19..25)
    for rx in (6, 9, 12, 15):
        for ry in range(19, 25):
            if (rx, ry) in basket_wall and img.getpixel((rx, ry)) != wk[0]:
                if ry <= 23:
                    put(img, rx, ry, rd[3] if rx < 12 else wk[3])
                    put(img, rx + 1, ry, wk[1])

    # 5. Complete Marigold Flower Ring Tipped Over the Near Front-Right Rim & Touching Ground
    # Positioned asymmetrically on front-right (cx=20.0, cy=22.2, tilted from rim at y=16 down to ground y=28)
    # With a clear open hollow center showing the red wicker wall AND dark ground shadow through the ring!
    spilled_ring = []
    num_beads = 16
    for i in range(num_beads):
        ang = (2.0 * math.pi * i) / num_beads
        # Tilted ellipse: top-left drapes over rim (16, 16), bottom-right rests on ground (25, 28)
        ux = 6.2 * math.cos(ang)
        uy = 4.6 * math.sin(ang)
        # Rotate by ~28 degrees so it drapes naturally over the curved front-right rim
        ca, sa = math.cos(0.48), math.sin(0.48)
        px = int(round(19.8 + ux * ca - uy * sa))
        py = int(round(22.2 + ux * sa + uy * ca))
        sz = 3 if (i % 2 == 0) else 2
        spilled_ring.append((px, py, sz))

    # Cast dark shadow of the draped ring onto the front basket wall just to its right/bottom
    for (px, py, _) in spilled_ring:
        if (px + 1, py + 2) in basket_wall and py + 2 <= 25:
            if img.getpixel((px + 1, py + 2)) != wk[0]:
                put(img, px + 1, py + 2, wk[0])

    # Draw outline then individual round marigold blossoms of the complete spilled ring
    draw_garland_ring(img, spilled_ring, outline_only=True)
    draw_garland_ring(img, spilled_ring, outline_only=False, rng=rng)

    # Accentuate individual round flower separation & tiny green calyx/string ties on the front ring
    put(img, 16, 18, fl[2])
    put(img, 23, 20, fl[2])
    put(img, 22, 27, fl[1])
    # Extra bright golden petal tips on top-lit blossoms of the spilled ring and top coil
    for hx, hy in ((15, 16), (18, 16), (14, 20), (11, 12), (15, 11), (19, 11)):
        put(img, hx, hy, yl_r[5])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-stone-acorn": draw_stone_acorn(),
        "fa-temple-garland-basket": draw_garland_basket(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()