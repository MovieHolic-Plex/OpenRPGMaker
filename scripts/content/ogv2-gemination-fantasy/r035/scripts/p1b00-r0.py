import sys
import os
import math
import random
from pathlib import Path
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
ALLOWED_RGB = set()
for ramp in PAL.values():
    for r, g, b, _ in ramp:
        ALLOWED_RGB.add((r, g, b))


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
    y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, color)


def validate_image(img, name):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{name}: invalid mode or size {img.mode} {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: illegal RGB {(r,g,b)} at ({x},{y})")


def draw_slipper_bath_flask():
    """
    fa-slipper-bath-flask: 32x32 px.
    A floor flask of teal glass has a short open neck at the heel and a long upturned toe,
    with amber liquid filling the lower half.
    3/4 top-down perspective: heel open neck on left, long sleek slipper belly extending right
    with top glass deck visible, curling into an upturned pointed toe on the right.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    teal = PAL["teal"]
    glass = PAL["glass"]
    amber = PAL["orange"]
    gold = PAL["yellow"]
    shadow = PAL["asphalt"]

    # Soft opaque contact shadow on floor underneath heel-to-sole
    fill_ellipse(img, 14.5, 28.0, 11.5, 2.6, shadow[1])
    fill_ellipse(img, 14.0, 27.6, 9.5, 1.8, shadow[0])

    # Build slipper silhouette mask and zones (1 = glass body)
    mask = [[0] * 32 for _ in range(32)]

    # Scanline definition of the 3/4 slipper body (heel left x~3..12, sole middle x~10..23, upturned toe right x~21..29)
    # Main slipper body (vamp + belly + sole)
    body_spans = {
        9:  [(26, 27)],                                 # high upturned toe tip
        10: [(25, 28)],
        11: [(24, 28)],
        12: [(5, 12), (24, 29)],                        # heel rim top & toe curl
        13: [(4, 13), (23, 29)],
        14: [(4, 13), (22, 29)],
        15: [(4, 14), (21, 29)],
        16: [(3, 16), (19, 29)],                        # bridge joins vamp to toe
        17: [(3, 28)],
        18: [(3, 28)],
        19: [(3, 28)],
        20: [(3, 27)],
        21: [(3, 27)],
        22: [(3, 26)],
        23: [(4, 25)],
        24: [(4, 24)],
        25: [(5, 22)],
        26: [(6, 20)],
        27: [(8, 17)],
    }

    for y, spans in body_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                mask[y][x] = 1

    # Helper to test boundary for outline
    def is_edge(x, y):
        if mask[y][x] == 0:
            return False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if nx < 0 or nx >= 32 or ny < 0 or ny >= 32 or mask[ny][nx] == 0:
                return True
        return False

    # 1) Fill interior teal glass & amber liquid (lower half: y >= 20, plus 3/4 elliptical liquid top surface at y 19..21)
    for y in range(32):
        for x in range(32):
            if not mask[y][x]:
                continue
            if is_edge(x, y):
                # Material-matched dark outline: teal[0] everywhere, slightly warmer dark at bottom amber sole if desired,
                # keeping teal[0] for crisp teal glass casing around liquid
                put_px(img, x, y, teal[0])
                continue

            # Determine if pixel is inside the amber liquid chamber (inset by 1px glass wall from outer silhouette)
            # Check distance from outer air >= 2 for inner cavity
            inner_cavity = True
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < 32 and 0 <= ny < 32) or mask[ny][nx] == 0:
                        inner_cavity = False
                        break
                if not inner_cavity:
                    break

            # Liquid fills lower half of flask (y >= 20 in main belly, rising slightly into toe curve up to y=19)
            in_liquid = inner_cavity and (y >= 21 or (y == 20 and 5 <= x <= 25) or (y == 19 and 7 <= x <= 24))

            if in_liquid:
                # 3/4 top surface meniscus of the amber liquid visible through clear teal glass!
                if y == 19 or (y == 20 and (x <= 7 or x >= 23)):
                    # Bright glowing amber/gold top plane of liquid
                    if x < 16:
                        put_px(img, x, y, gold[4])
                    else:
                        put_px(img, x, y, amber[4])
                elif y == 20:
                    # Front meniscus rim highlight
                    put_px(img, x, y, amber[5] if x < 14 else amber[4])
                else:
                    # Deep glowing amber body shaded top-left to bottom-right
                    depth = (y - 20) + (x - 10) * 0.18
                    if depth < 2.2:
                        put_px(img, x, y, amber[4])
                    elif depth < 3.8:
                        put_px(img, x, y, amber[3])
                    elif depth < 5.2:
                        put_px(img, x, y, amber[2])
                    else:
                        put_px(img, x, y, amber[1])
            else:
                # Teal glass shading: clearly distinct 3/4 top deck vs front wall vs upturned toe
                # Top plane of vamp / bridge (y <= 19 in middle, or left-top shoulder)
                is_top_plane = (
                    (12 <= x <= 22 and y <= 18)
                    or (22 < x <= 27 and y <= 15)
                    or (x < 12 and y <= 15)
                )
                if is_top_plane:
                    if x < 18:
                        put_px(img, x, y, teal[4])
                    else:
                        put_px(img, x, y, teal[3])
                else:
                    # Front/right glass wall or thick glass base floor
                    if y >= 25:
                        put_px(img, x, y, teal[1])
                    elif x > 23:
                        put_px(img, x, y, teal[2])
                    elif x < 8:
                        put_px(img, x, y, teal[3])
                    else:
                        put_px(img, x, y, teal[2])

    # 2) Paint the 3/4 Top-Down Open Neck at the Heel (left side: center ~(8.5, 13.5))
    # Outer glass lip ellipse (x: 4..13, y: 11..15)
    for y in range(11, 16):
        for x in range(4, 14):
            dx = (x - 8.5) / 4.6
            dy = (y - 13.2) / 2.2
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.68:
                    # Glass lip ring: bright top-left, mid bottom-right, dark outer edge at very top
                    if y == 11 or (y == 12 and (x == 4 or x == 13)):
                        put_px(img, x, y, teal[0])
                    elif x <= 8 and y <= 13:
                        put_px(img, x, y, teal[5])
                    elif y == 15:
                        put_px(img, x, y, teal[4])
                    else:
                        put_px(img, x, y, teal[3])
                else:
                    # Dark open throat inside the heel neck showing depth into flask
                    if y <= 12:
                        put_px(img, x, y, teal[1])
                    elif x >= 9:
                        put_px(img, x, y, teal[2])
                    else:
                        put_px(img, x, y, teal[0])

    # Short neck collar shadow under the heel lip (y=16, x=5..12)
    for x in range(5, 12):
        put_px(img, x, 16, teal[2] if x < 9 else teal[1])

    # 3) Distinct 3/4 Top Deck / Vamp Highlight & Specular Glass Reflections
    # Bright ridge along top-left of the slipper vamp curving up into the upturned toe
    vamp_highlight = [
        (5, 17), (6, 18), (7, 18), (8, 18), (9, 18),
        (11, 17), (12, 17), (13, 17), (14, 17), (15, 17), (16, 17), (17, 17), (18, 17),
        (19, 16), (20, 16), (21, 15), (22, 14), (23, 13), (24, 12), (25, 11), (26, 10)
    ]
    for idx, (hx, hy) in enumerate(vamp_highlight):
        put_px(img, hx, hy, teal[5] if idx % 4 != 3 else glass[6])

    # Extra crisp specular glints on heel shoulder, mid-belly glass over amber, and upturned toe bulb
    glints = [(5, 19), (5, 20), (6, 21), (10, 21), (11, 21), (26, 11), (27, 12)]
    for gx, gy in glints:
        put_px(img, gx, gy, glass[6])

    # Subtle glass thickness refractive rim along bottom sole inside outline
    sole_refract = [(7, 25), (8, 26), (9, 26), (10, 26), (11, 26), (12, 26), (13, 26), (14, 26), (15, 26)]
    for sx, sy in sole_refract:
        put_px(img, sx, sy, teal[3] if sx < 12 else teal[2])

    # Toe tip curl bead detail (rightmost curled tip at (26..28, 9..12))
    put_px(img, 26, 9, teal[0])
    put_px(img, 27, 9, teal[0])
    put_px(img, 26, 10, glass[6])
    put_px(img, 27, 10, teal[4])
    put_px(img, 27, 11, teal[3])

    return img


def draw_bellows_bottle():
    """
    fa-bellows-bottle: 32x32 px.
    A squat violet bottle stands on a flat brass foot, with three deep accordion folds
    around its belly and a broad cork at the top.
    Strict 3/4 top-down perspective: broad circular cork top plane prominently visible,
    wide violet glass collar, three deeply pleated elliptical accordion ridges (each showing
    a lit upper bevel and shaded lower fold in 3/4 ellipse arcs), resting on a flat brass foot ring.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ramps:
    # Violet glass: ink (darkest violet outlines/crevices) + navy/pink/rooftile violet tones
    # Wait: let's inspect exact violet/purple hexes in palette!
    # ink: #1a1226, #2b203f, #3d2f52 (deep violet-purple)
    # concrete[0..2]: #3a3452, #544c68, #706a80 (muted lavender-violet)
    # navy: #0e1030, #181c4c, #262e6c, #3a468c, #5a68a8, #8690c4 (indigo-violet!)
    # pink: #3c1c38, #6a3050, #984c6a, #c47088, #e09aa8 (plum-magenta-violet!)
    # white[0..3]: #6e6a84, #9490a4, #b4b0be, #d0ccd4 (pale lilac-violet highlights!)
    violet_dark = PAL["ink"][0]       # #1a1226 outline
    violet_crevice = PAL["ink"][1]    # #2b203f deep accordion valley
    violet_shadow = PAL["pink"][0]    # #3c1c38 warm dark plum shadow
    violet_mid_dk = PAL["navy"][3]    # #3a468c rich royal violet-indigo
    violet_mid = PAL["navy"][4]       # #5a68a8 bright violet
    violet_plum = PAL["pink"][1]      # #6a3050 rich violet-plum core
    violet_light = PAL["navy"][5]     # #8690c4 light periwinkle-violet top bevel
    violet_hi = PAL["white"][2]       # #b4b0be pale lilac highlight
    violet_spec = PAL["white"][4]     # #e4e0e2 crisp glass glint

    # Brass foot ramp: yellow (#4a3020, #7a5420, #aa8024, #d4ac38, #ecd060, #f8eca0)
    brass = PAL["yellow"]
    # Cork ramp: cedar / straw / wood
    cork = PAL["cedar"]
    shadow = PAL["asphalt"]

    cx = 15.5

    # 1) Soft contact shadow beneath the flat brass foot
    fill_ellipse(img, cx + 0.5, 28.2, 11.2, 2.8, shadow[1])
    fill_ellipse(img, cx, 27.8, 9.8, 2.1, shadow[0])

    # 2) Flat Brass Foot (y: 23..28, rx=10.2, ry=3.0) with visible flat ledge & front rim thickness
    for y in range(22, 29):
        for x in range(4, 28):
            # Bottom edge of brass disc centered at (cx, 25.3) and top plane centered at (cx, 24.0)
            dx = (x - cx) / 10.2
            dy_top = (y - 24.2) / 2.8
            dy_bot = (y - 25.6) / 2.8
            in_top = (dx * dx + dy_top * dy_top) <= 1.0
            in_bot = (dx * dx + dy_bot * dy_bot) <= 1.0 and y >= 24
            if not (in_top or in_bot):
                continue

            # Check outline of brass foot
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                ndx = (nx - cx) / 10.2
                ndy_t = (ny - 24.2) / 2.8
                ndy_b = (ny - 25.6) / 2.8
                nin = ((ndx * ndx + ndy_t * ndy_t) <= 1.0) or (((ndx * ndx + ndy_b * ndy_b) <= 1.0) and ny >= 24)
                if not nin:
                    edge = True
                    break
            if edge:
                put_px(img, x, y, brass[0])
            elif in_top and not ((dx * dx + ((y + 1 - 24.2) / 2.8) ** 2) > 1.0 and y >= 25):
                # Flat top flange of brass foot
                if x < 12:
                    put_px(img, x, y, brass[4])
                elif x < 19:
                    put_px(img, x, y, brass[3])
                else:
                    put_px(img, x, y, brass[2])
            else:
                # Front vertical thickness of flat brass foot
                if x < 11:
                    put_px(img, x, y, brass[3])
                elif x < 15:
                    put_px(img, x, y, brass[4])  # metallic reflection band
                elif x < 21:
                    put_px(img, x, y, brass[2])
                else:
                    put_px(img, x, y, brass[1])

    # 3) Three Deep Accordion Folds (Squat Belly) in 3/4 Top-Down View
    # Draw from bottom fold to top fold so upper folds naturally overlap lower valleys in 3/4 perspective!
    # Each fold consists of:
    # - A narrow pinched inner waist below/inside
    # - A wide sharp outer ridge ellipse with a tall lit 3/4 upper bevel and a dark tucked underside
    folds = [
        # (cy_ridge, rx_outer, ry_outer, cy_upper_waist, rx_waist, ry_waist)
        (21.6, 10.8, 3.1, 19.6, 8.2, 2.2),  # Fold 3 (lowest, resting on brass foot)
        (17.8, 11.4, 3.2, 15.6, 8.4, 2.3),  # Fold 2 (middle, widest squat belly fold)
        (13.8, 10.8, 3.1, 11.4, 7.8, 2.2),  # Fold 1 (upper fold below neck shoulder)
    ]

    # First draw dark inner waist core underneath each fold so crevices are sealed and deep
    for cy_r, rx_o, ry_o, cy_w, rx_w, ry_w in folds:
        # Base waist connection beneath fold
        fill_ellipse(img, cx, cy_r + 1.4, rx_w + 0.4, ry_w, violet_dark)
        fill_ellipse(img, cx, cy_r + 1.2, rx_w - 0.5, ry_w - 0.4, violet_crevice)

        # Now sculpt the 3D accordion pleat (frustum from upper waist to outer ridge, plus tucked lower bevel)
        y_min = int(math.floor(cy_w - ry_w - 1))
        y_max = int(math.ceil(cy_r + ry_o + 1))
        for y in range(y_min, y_max + 1):
            for x in range(2, 30):
                # Interpolate cross-section ellipse between upper waist, outer ridge crest, and lower tuck
                # In 3/4 view, a point belongs to the pleat volume if it falls inside the envelope
                # formed by sweeping ellipses from t=0 (upper waist) to t=1 (ridge crest) to t=1.35 (lower tuck)
                best_zone = None  # 'upper', 'crest', 'lower'
                min_d = 999.0
                best_t = 0.0

                # Sample envelope cleanly
                for step in range(15):
                    t = step / 10.0  # 0.0 .. 1.4
                    if t <= 1.0:
                        ecy = cy_w + t * (cy_r - cy_w)
                        erx = rx_w + t * (rx_o - rx_w)
                        ery = ry_w + t * (ry_o - ry_w)
                    else:
                        u = (t - 1.0) / 0.4
                        ecy = cy_r + u * 1.1
                        erx = rx_o - u * (rx_o - (rx_w + 0.3))
                        ery = ry_o - u * 0.7
                    dx = (x - cx) / erx
                    dy = (y - ecy) / ery
                    d = dx * dx + dy * dy
                    if d <= 1.0:
                        # Prefer the most forward/visible surface (front half dy >= 0 or higher t on top bevel)
                        if best_zone is None or t > best_t:
                            best_zone = "hit"
                            best_t = t
                            min_d = d

                if best_zone is None:
                    continue

                # Check if pixel is on the silhouette left/right/bottom boundary of this pleat
                is_side_outline = abs(x - cx) >= (rx_o - 0.75) and abs(y - cy_r) <= 1.6
                # Exact outer silhouette check across x-neighbors
                out_l = True
                out_r = True
                for step in range(15):
                    t = step / 10.0
                    if t <= 1.0:
                        ecy = cy_w + t * (cy_r - cy_w)
                        erx = rx_w + t * (rx_o - rx_w)
                        ery = ry_w + t * (ry_o - ry_w)
                    else:
                        u = (t - 1.0) / 0.4
                        ecy = cy_r + u * 1.1
                        erx = rx_o - u * (rx_o - (rx_w + 0.3))
                        ery = ry_o - u * 0.7
                    if ((x - 1 - cx) / erx) ** 2 + ((y - ecy) / ery) ** 2 <= 1.0:
                        out_l = False
                    if ((x + 1 - cx) / erx) ** 2 + ((y - ecy) / ery) ** 2 <= 1.0:
                        out_r = False

                # Check bottom edge of this pleat (creates crisp dark accordion crease line!)
                out_b = True
                for step in range(15):
                    t = step / 10.0
                    if t <= 1.0:
                        ecy = cy_w + t * (cy_r - cy_w)
                        erx = rx_w + t * (rx_o - rx_w)
                        ery = ry_w + t * (ry_o - ry_w)
                    else:
                        u = (t - 1.0) / 0.4
                        ecy = cy_r + u * 1.1
                        erx = rx_o - u * (rx_o - (rx_w + 0.3))
                        ery = ry_o - u * 0.7
                    if ((x - cx) / erx) ** 2 + ((y + 1 - ecy) / ery) ** 2 <= 1.0:
                        out_b = False

                if out_l or out_r or out_b:
                    put_px(img, x, y, violet_dark)
                    continue

                # Determine whether pixel sits on the 3/4 UPWARD-FACING BEVEL, SHARP CREST, or DOWNWARD UNDERSIDE
                # Front ridge crest curve at x: y_crest = cy_r + ry_o * sqrt(max(0, 1 - ((x-cx)/rx_o)^2))
                nx_norm = (x - cx) / rx_o
                rad = max(0.0, 1.0 - nx_norm * nx_norm)
                y_crest_front = cy_r + (ry_o - 0.6) * math.sqrt(rad)

                if y < y_crest_front - 0.7:
                    # 3/4 Top-facing sloping bevel of the accordion fold! Clearly catches top-left light
                    if x < 10:
                        col = violet_light
                    elif x < 16:
                        col = violet_light if y > cy_w + 1 else violet_mid
                    elif x < 21:
                        col = violet_mid
                    else:
                        col = violet_mid_dk
                    # Deep crevice shadow immediately under the fold above it
                    if y <= cy_w + 1.3 and y > 11:
                        col = violet_crevice if x >= 13 else violet_plum
                    put_px(img, x, y, col)
                elif abs(y - y_crest_front) <= 0.85:
                    # Sharp outer accordion pleat crest! High-contrast highlight on left-center
                    if 7 <= x <= 12:
                        put_px(img, x, y, violet_spec if x in (9, 10) else violet_hi)
                    elif x < 18:
                        put_px(img, x, y, violet_light)
                    elif x < 22:
                        put_px(img, x, y, violet_mid)
                    else:
                        put_px(img, x, y, violet_plum)
                else:
                    # Downward-facing underside of the accordion fold: deeply shaded
                    if x < 12:
                        put_px(img, x, y, violet_plum)
                    elif x < 19:
                        put_px(img, x, y, violet_shadow)
                    else:
                        put_px(img, x, y, violet_crevice)

    # Outline top back contour of Fold 1 shoulder so top silhouette is cleanly outlined
    for x in range(5, 27):
        for y in range(8, 14):
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y - 1))[3] == 0:
                put_px(img, x, y, violet_dark)

    # 4) Broad Glass Lip / Collar around the Cork (center (cx, 9.2), rx=8.2, ry=2.6)
    for y in range(6, 13):
        for x in range(6, 26):
            dx = (x - cx) / 8.2
            dy_t = (y - 9.0) / 2.5
            dy_b = (y - 10.1) / 2.5
            in_lip = (dx * dx + dy_t * dy_t <= 1.0) or (dx * dx + dy_b * dy_b <= 1.0 and y >= 9)
            if not in_lip:
                continue
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                ndx = (nx - cx) / 8.2
                if not ((ndx * ndx + ((ny - 9.0) / 2.5) ** 2 <= 1.0) or (ndx * ndx + ((ny - 10.1) / 2.5) ** 2 <= 1.0 and ny >= 9)):
                    edge = True
                    break
            if edge:
                put_px(img, x, y, violet_dark)
            elif dx * dx + dy_t * dy_t <= 1.0 and y <= 10:
                # Glass rim top plane
                if x < 14:
                    put_px(img, x, y, violet_hi)
                elif x < 20:
                    put_px(img, x, y, violet_light)
                else:
                    put_px(img, x, y, violet_mid)
            else:
                # Front glass collar rim
                put_px(img, x, y, violet_light if x < 13 else (violet_mid_dk if x < 20 else violet_shadow))

    # 5) Broad Cork Stopper at the Top (3/4 top-down short wide cylinder: top plane at y=5.8, base seated in neck at y=8.8)
    # rx_top = 6.6, ry_top = 2.3; slightly tapered base rx_bot = 6.0, ry_bot = 2.1
    for y in range(3, 12):
        for x in range(8, 24):
            dx_t = (x - cx) / 6.6
            dy_t = (y - 5.8) / 2.2
            in_cork_top = (dx_t * dx_t + dy_t * dy_t) <= 1.0

            # Cork side body between y=5.8 and y=8.6
            in_cork_side = False
            if 5 <= y <= 10:
                t = max(0.0, min(1.0, (y - 5.8) / 2.8))
                rx_s = 6.6 - t * 0.6
                cy_s = 5.8 + t * 2.8
                ry_s = 2.2 - t * 0.2
                if ((x - cx) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2 <= 1.0:
                    in_cork_side = True

            if not (in_cork_top or in_cork_side):
                continue

            # Cork outline check
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                nt_in = ((nx - cx) / 6.6) ** 2 + ((ny - 5.8) / 2.2) ** 2 <= 1.0
                ns_in = False
                if 5 <= ny <= 10:
                    tt = max(0.0, min(1.0, (ny - 5.8) / 2.8))
                    rxs = 6.6 - tt * 0.6
                    cys = 5.8 + tt * 2.8
                    rys = 2.2 - tt * 0.2
                    if ((nx - cx) / rxs) ** 2 + ((ny - cys) / rys) ** 2 <= 1.0:
                        ns_in = True
                if not (nt_in or ns_in):
                    edge = True
                    break

            if edge:
                put_px(img, x, y, cork[0])
            elif in_cork_top:
                # Broad flat 3/4 top face of cork with porous texture speckles
                if (x + y * 3) % 7 == 0:
                    put_px(img, x, y, cork[3])
                elif x < 15 and y <= 6:
                    put_px(img, x, y, cork[6])
                elif x < 19:
                    put_px(img, x, y, cork[5])
                else:
                    put_px(img, x, y, cork[4])
            else:
                # Front cylindrical wall of broad cork
                # Draw subtle dark boundary line separating cork top plane from front wall
                on_top_rim = ((x - cx) / 6.6) ** 2 + ((y - 1 - 5.8) / 2.2) ** 2 <= 1.0
                if on_top_rim and x < 16:
                    put_px(img, x, y, cork[5])
                elif (x * 5 + y) % 6 == 0:
                    put_px(img, x, y, cork[2])  # cork pore pit
                elif x < 13:
                    put_px(img, x, y, cork[4])
                elif x < 18:
                    put_px(img, x, y, cork[3])
                else:
                    put_px(img, x, y, cork[2])

    return img


def draw_heart_tonic_flask():
    """
    fa-heart-tonic-flask: 32x32 px.
    Two round shoulders give this ruby glass flask a heart outline, with an open white lip
    between them and its pointed bottom seated in a low oak foot.
    Strict 3/4 top-down perspective:
    - Plump 3D heart-shaped ruby glass body showing rounded 3/4 top-facing shoulder domes on left and right,
      converging downward into a pointed heart tip at bottom-center.
    - Nestled in the cleft between the two round shoulders is a crisp 3/4 elliptical open white porcelain/opal glass lip.
    - Seated securely inside a low carved oak foot at the bottom with visible top rim socket and wood grain.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ruby = PAL["red"]          # #3a1030, #641a30, #8e2a30, #b84434, #d86a44, #ee9a6a
    maple = PAL["maple"]       # #2c1024, #4c1428, #701c2c, #942c30, #b44c3c, #d07850 (deeper ruby/crimson tones)
    pink = PAL["pink"]         # #f4c8cc specular glass glint
    white = PAL["white"]       # #6e6a84 .. #fcfaf4 for open white lip
    oak = PAL["wood"]          # #1e1420 .. #b88c5c for low oak foot
    shadow = PAL["asphalt"]

    cx = 15.5

    # 1) Soft opaque floor contact shadow beneath low oak foot
    fill_ellipse(img, cx + 0.5, 29.0, 9.2, 2.2, shadow[1])
    fill_ellipse(img, cx, 28.6, 7.6, 1.6, shadow[0])

    # 2) Low Oak Foot (y: 23..29, cradling the pointed ruby bottom)
    # 3/4 wooden pedestal ring/cup: wider flat base ellipse at y=26.8 (rx=8.2, ry=2.3)
    # and upper socket rim ellipse at y=24.6 (rx=6.8, ry=2.0)
    oak_mask = [[0] * 32 for _ in range(32)]
    for y in range(22, 30):
        for x in range(6, 26):
            in_top = ((x - cx) / 6.8) ** 2 + ((y - 24.5) / 2.0) ** 2 <= 1.0
            in_bot = ((x - cx) / 8.2) ** 2 + ((y - 26.6) / 2.3) ** 2 <= 1.0
            in_mid = 24 <= y <= 27 and abs(x - cx) <= 7.5
            if in_top or in_bot or (in_mid and ((x - cx) / 7.6) ** 2 + ((y - 25.6) / 2.2) ** 2 <= 1.05):
                oak_mask[y][x] = 1

    for y in range(22, 30):
        for x in range(6, 26):
            if not oak_mask[y][x]:
                continue
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32) or oak_mask[ny][nx] == 0:
                    edge = True
                    break
            if edge:
                put_px(img, x, y, oak[0])
            else:
                in_top_rim = ((x - cx) / 6.8) ** 2 + ((y - 24.5) / 2.0) ** 2 <= 1.0
                if in_top_rim and y <= 25:
                    # Visible 3/4 top bevel of oak socket cradling the ruby tip
                    put_px(img, x, y, oak[6] if x < 14 else (oak[5] if x < 19 else oak[4]))
                else:
                    # Low oak foot front face with horizontal wood grain streaks
                    grain = (y + (x // 4)) % 2 == 0
                    if x < 11:
                        put_px(img, x, y, oak[5] if grain else oak[4])
                    elif x < 16:
                        put_px(img, x, y, oak[4] if grain else oak[3])
                    elif x < 20:
                        put_px(img, x, y, oak[3] if grain else oak[2])
                    else:
                        put_px(img, x, y, oak[2] if grain else oak[1])

    # 3) Heart-Shaped Ruby Glass Body (y: 5..26, x: 3..28)
    # Two round shoulders on left (center 10.2, 11.8) and right (center 20.8, 11.8) with a central cleft at x=15.5,
    # tapering smoothly into a pointed bottom seated at (15.5, 25.5) inside the oak foot!
    heart_mask = [[0] * 32 for _ in range(32)]

    # Explicit symmetrical pixel-crafted heart scanlines for unmistakable 1x readability
    heart_rows = {
        5:  [(7, 11), (20, 24)],
        6:  [(5, 13), (18, 26)],
        7:  [(4, 14), (17, 27)],
        8:  [(4, 15), (16, 27)],
        9:  [(3, 28)],
        10: [(3, 28)],
        11: [(3, 28)],
        12: [(3, 28)],
        13: [(3, 28)],
        14: [(4, 27)],
        15: [(4, 27)],
        16: [(5, 26)],
        17: [(6, 25)],
        18: [(7, 24)],
        19: [(8, 23)],
        20: [(9, 22)],
        21: [(10, 21)],
        22: [(11, 20)],
        23: [(12, 19)],
        24: [(13, 18)],
        25: [(14, 17)],
        26: [(15, 16)],
    }
    for y, spans in heart_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                heart_mask[y][x] = 1

    for y in range(4, 28):
        for x in range(2, 30):
            if not heart_mask[y][x]:
                continue
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32) or heart_mask[ny][nx] == 0:
                    edge = True
                    break

            if edge:
                # Darkest ruby ramp outline (maple[0] #2c1024 / ruby[0] #3a1030)
                put_px(img, x, y, maple[0] if (x > 16 or y > 18) else ruby[0])
                continue

            # 3/4 Top-Down Volumetric Shading of the Two Round Ruby Shoulders + Pointed Heart Belly
            # Compute distance to left shoulder dome top (9.2, 9.2) and right shoulder dome top (20.2, 9.5)
            dl = math.hypot((x - 9.0) / 4.8, (y - 9.2) / 3.4)
            dr = math.hypot((x - 21.2) / 4.8, (y - 9.6) / 3.4)

            # Top plane of the heart (3/4 view): upper 35% of flask height (y: 6..13) clearly reads as upward-facing rounded glass domes
            is_top_dome = (dl <= 1.05) or (dr <= 1.05) or (y <= 12)

            # Inner tonic glow inside lower belly (rich ruby tonic glowing warmly in lower-left center)
            inner_glow = math.hypot((x - 13.5) / 5.5, (y - 17.5) / 5.0)

            if dl <= 0.52:
                # Left shoulder top-left primary highlight dome
                put_px(img, x, y, ruby[5])
            elif dl <= 0.88:
                put_px(img, x, y, ruby[4])
            elif dr <= 0.55:
                # Right shoulder top dome also catches top light in 3/4 view!
                put_px(img, x, y, ruby[4])
            elif dr <= 0.92:
                put_px(img, x, y, ruby[3])
            elif is_top_dome:
                # Saddle / cleft between the two round shoulders
                put_px(img, x, y, maple[3] if x < 16 else maple[2])
            else:
                # Front face of heart tapering down to pointed tip seated in oak foot
                # Left side illuminated, central core glowing crimson, right/bottom side deep shaded ruby
                shade_val = (x - 8) * 0.55 + (y - 13) * 0.45
                if inner_glow < 0.65 and x <= 16:
                    put_px(img, x, y, ruby[4])
                elif shade_val < 4.5:
                    put_px(img, x, y, ruby[3])
                elif shade_val < 7.8:
                    put_px(img, x, y, maple[3])
                elif shade_val < 10.5:
                    put_px(img, x, y, ruby[1])
                else:
                    put_px(img, x, y, maple[1])

    # Crisp glass specular highlights on both round shoulders and a sweeping reflection down the left heart curve
    spec_pixels = [
        (7, 7), (8, 7), (9, 7), (7, 8), (8, 8),       # Left shoulder main gleam
        (20, 7), (21, 7), (20, 8),                    # Right shoulder top plane glint
        (5, 11), (5, 12), (5, 13), (6, 15), (7, 16),  # Left glass contour reflection
    ]
    for sx, sy in spec_pixels:
        put_px(img, sx, sy, pink[5] if sy <= 8 and sx < 12 else ruby[5])

    # Subtle internal ruby tonic meniscus line across upper-mid heart (3/4 elliptical arc around y=13..14)
    for x in range(6, 26):
        my = 14 if 9 <= x <= 22 else 13
        if heart_mask[my][x] and not (x <= 5 or x >= 26):
            cur = img.getpixel((x, my))
            if cur not in (maple[0], ruby[0]):
                put_px(img, x, my, ruby[4] if x < 18 else ruby[3])

    # Overlap front lip of the oak socket slightly at the very tip (y=25..26) so the pointed bottom looks seated IN the oak cup
    put_px(img, 13, 25, oak[5])
    put_px(img, 14, 26, oak[5])
    put_px(img, 15, 26, oak[4])
    put_px(img, 16, 26, oak[4])
    put_px(img, 17, 26, oak[3])
    put_px(img, 18, 25, oak[3])
    # Dark socket shadow crease right where ruby glass meets oak cup
    for sx, sy in [(13, 24), (14, 25), (15, 25), (16, 25), (17, 25), (18, 24)]:
        put_px(img, sx, sy, maple[0])

    # 4) Open White Lip Between the Two Round Shoulders (center ~(15.5, 7.8))
    # Short white ceramic/opal glass neck & rolled open lip seated in the heart cleft (x: 12..19, y: 5..10)
    # First draw short white neck collar seated into the cleft (y: 8..10, x: 13..18)
    for y in range(8, 11):
        for x in range(12, 20):
            dx = (x - 15.5) / 3.6
            dy = (y - 8.8) / 1.8
            if dx * dx + dy * dy <= 1.0:
                if abs(x - 15.5) > 2.7 or y == 10:
                    put_px(img, x, y, white[0])  # white ramp darkest outline (#6e6a84)
                elif x < 15:
                    put_px(img, x, y, white[5])
                elif x < 17:
                    put_px(img, x, y, white[4])
                else:
                    put_px(img, x, y, white[2])

    # Broad 3/4 elliptical open white lip at (15.5, 7.0), rx=3.9, ry=2.0
    for y in range(5, 10):
        for x in range(11, 21):
            dx = (x - 15.5) / 3.9
            dy = (y - 7.0) / 2.0
            d = dx * dx + dy * dy
            if d <= 1.05:
                # Outer outline of white lip using white[0]
                out_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - 15.5) / 3.9) ** 2 + ((ny - 7.0) / 2.0) ** 2 > 1.05:
                        out_edge = True
                        break
                if out_edge:
                    # Keep bottom collar seamless while outlining top/sides cleanly with white[0]
                    put_px(img, x, y, white[0])
                elif d <= 0.36:
                    # Open dark mouth interior peering down into ruby tonic throat!
                    put_px(img, x, y, ruby[0] if x <= 15 else maple[2])
                else:
                    # Rolled white lip top plane: crisp pure white on top-left, soft cool shadow on bottom-right
                    if x <= 15 and y <= 7:
                        put_px(img, x, y, white[6])
                    elif y == 8:
                        put_px(img, x, y, white[5] if x <= 16 else white[4])
                    else:
                        put_px(img, x, y, white[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-slipper-bath-flask": draw_slipper_bath_flask(),
        "fa-bellows-bottle": draw_bellows_bottle(),
        "fa-heart-tonic-flask": draw_heart_tonic_flask(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()