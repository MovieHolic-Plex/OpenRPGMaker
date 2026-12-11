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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(hex_str):
    h = hex_str.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}

def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        set_px(img, x, y, color)

def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        set_px(img, x, y, color)

def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                set_px(img, x, y, color)

def validate_image(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_seed_canoe_book_bin():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    fol = P["foliage"]
    mos = P["moss"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    yl = P["yellow"]
    rd = P["red"]
    nv = P["navy"]
    tl = P["teal"]
    ink = P["ink"]

    # Contact shadow (opaque dark ramp shades)
    fill_ellipse(img, 23.5, 27.5, 17.5, 3.0, ink[0])
    fill_ellipse(img, 23.5, 27.0, 14.5, 2.0, ink[1])

    # Two carved wooden feet underneath (at x=11..17 and x=30..36)
    for fx, is_right in [(11, False), (30, True)]:
        # Outline of curved elven cradle foot
        for dx in range(7):
            for dy in range(23, 29):
                if dy == 28 and (dx == 0 or dx == 6):
                    continue
                set_px(img, fx + dx, dy, wd[0])
        # Flared toe left/right
        set_px(img, fx - 1, 27, wd[0])
        set_px(img, fx - 1, 28, wd[0])
        set_px(img, fx + 7, 27, wd[0])
        set_px(img, fx + 7, 28, wd[0])
        # Wood shading inside foot (top-left lit)
        for dy in range(24, 28):
            set_px(img, fx + 1, dy, wd[5] if not is_right else wd[4])
            set_px(img, fx + 2, dy, wd[4])
            set_px(img, fx + 3, dy, wd[3])
            set_px(img, fx + 4, dy, wd[2])
            set_px(img, fx + 5, dy, wd[1])
        set_px(img, fx, 27, wd[4])
        set_px(img, fx + 6, 27, wd[2])
        # Carved highlight notch
        set_px(img, fx + 1, 26, cd[5])
        set_px(img, fx + 2, 25, wd[5])

    # Compute canoe geometry per column x in 2..45
    # Top opening: back rim y_back(x), front rim y_front(x), bottom keel y_bot(x)
    # Left & right pointed tips curl upwards & inwards (x=2..9 and x=38..45)
    back_rim = {}
    front_rim = {}
    keel_bot = {}

    for x in range(4, 44):
        nx = (x - 23.5) / 20.0  # -1.0 to 1.0
        # Back rim arches down in middle (y=11), rises smoothly toward tips (y=5)
        y_b = int(round(11.2 - 5.8 * (nx ** 2)))
        # Front rim sits lower to show 3/4 open top plane (~35-40% height): y=17 in center, rises to tips
        y_f = int(round(17.5 - 9.5 * (nx ** 2)))
        # Bottom keel: y=25 in center, sweeps up sharply to meet curling tips
        y_k = int(round(25.2 - 14.5 * (nx ** 2) - 2.5 * (nx ** 4)))
        back_rim[x] = y_b
        front_rim[x] = max(y_b + 1, y_f)
        keel_bot[x] = max(front_rim[x] + 2, y_k)

    # 1. Draw back wall interior of the split green seedpod (visible above front rim)
    for x in range(5, 43):
        yb = back_rim[x]
        yf = front_rim[x]
        for y in range(yb, yf + 2):
            if y == yb:
                set_px(img, x, y, fol[0])
            elif y == yb + 1:
                # Upper inner lip of back wall catches light on right-inner curve or warm moss
                c = mos[4] if x > 22 else mos[3]
                set_px(img, x, y, c)
            else:
                # Pale fibrous seedpod interior cavity
                depth = y - (yb + 1)
                if depth <= 1:
                    c = mos[3] if x < 26 else mos[4]
                elif depth <= 3:
                    c = mos[2]
                else:
                    c = mos[1]
                # Subtle seed-chamber ribs inside pod
                if x in (11, 18, 29, 36) and depth >= 1:
                    c = mos[1] if c != mos[1] else mos[0]
                set_px(img, x, y, c)

    # 2. Draw THREE LARGE BOOKS tucked into the open center (x=12..35), rising above back rim
    # Book 1 (Left, tilted slightly right, Crimson/Red & Gold leather tome): x=12..19
    # Book 2 (Center, upright thick Sapphire/Navy grimoire): x=19..27
    # Book 3 (Right, leaning slightly, Emerald-Teal & Cedar tome): x=27..35

    def draw_book(x_left, width, y_top, y_base, cov_ramp, page_ramp, accent_col):
        # 3/4 view book standing spine-up/tilted:
        # Top plane (pages block + cover edges) clearly visible for 3-4 px, front spine & front cover face below
        x_right = x_left + width - 1
        spine_w = 3
        # Outline entire book silhouette with darkest shade of cover ramp
        for bx in range(x_left, x_right + 1):
            for by in range(y_top, y_base + 1):
                set_px(img, bx, by, cov_ramp[0])

        # Top plane of book (y_top+1 .. y_top+3): cream pages block framed by front/back leather boards
        for bx in range(x_left + 1, x_right):
            # Back cover top edge
            set_px(img, bx, y_top + 1, cov_ramp[4] if bx < x_left + spine_w else cov_ramp[3])
            # Pages top plane
            if bx >= x_left + spine_w:
                set_px(img, bx, y_top + 2, page_ramp[6] if bx < x_right - 1 else page_ramp[4])
                set_px(img, bx, y_top + 3, page_ramp[5] if bx < x_right - 1 else page_ramp[3])
            else:
                # Rounded spine crown (top-left lit)
                set_px(img, bx, y_top + 2, cov_ramp[5] if bx == x_left + 1 else cov_ramp[4])
                set_px(img, bx, y_top + 3, cov_ramp[4] if bx == x_left + 1 else cov_ramp[3])
            # Front cover top lip
            if bx >= x_left + spine_w:
                set_px(img, bx, y_top + 4, cov_ramp[4])

        # Vertical spine face (left part of book) + front cover board face (right part of book)
        for by in range(y_top + 4, y_base):
            # Spine columns
            set_px(img, x_left + 1, by, cov_ramp[4])
            set_px(img, x_left + 2, by, cov_ramp[3])
            # Spine groove
            if x_left + 3 < x_right:
                set_px(img, x_left + 3, by, cov_ramp[1])
            # Front cover face
            for bx in range(x_left + 4, x_right):
                shade = cov_ramp[3] if (by < y_top + 9 and bx < x_right - 1) else cov_ramp[2]
                set_px(img, bx, by, shade)

        # Gold / metallic spine bands & cover corner/emblem detail
        for band_y in (y_top + 6, y_top + 9, y_top + 12):
            if band_y < y_base - 1:
                set_px(img, x_left + 1, band_y, accent_col[4])
                set_px(img, x_left + 2, band_y, accent_col[3])
        # Cover emblem pixel
        if x_left + 5 < x_right and y_top + 7 < y_base:
            set_px(img, x_left + 5, y_top + 7, accent_col[4])
            set_px(img, x_left + 5, y_top + 8, accent_col[3])

    # Draw the 3 large books so they sit deep inside the canoe cavity (down to y=19) and rise to y=5..7
    draw_book(13, 7, 7, 19, rd, cr, yl)       # Left crimson tome
    draw_book(27, 8, 7, 19, cd, cr, yl)       # Right warm leather/cedar tome
    draw_book(19, 9, 5, 19, nv, cr, yl)       # Center tall sapphire/navy tome overlapping neighbors slightly

    # Cast small dark contact shadow from books onto inside cavity at left/right gaps
    for x in (11, 12):
        for y in range(13, 18):
            set_px(img, x, y, mos[0])
    for x in (35, 36):
        for y in range(13, 18):
            set_px(img, x, y, mos[0])

    # 3. Draw front shell of the green seedpod (occluding bottom halves of the 3 books!)
    for x in range(4, 44):
        yf = front_rim[x]
        yk = keel_bot[x]
        height = max(1, yk - yf)
        nx = (x - 23.5) / 20.0  # -1 (left, lit) to +1 (right, shaded)

        for y in range(yf, yk + 1):
            if y == yf:
                # Darkest outline along inner edge where front lip meets books/cavity,
                # followed immediately by bright 3/4 rim highlight on y == yf+1
                set_px(img, x, y, fol[0])
            elif y == yk:
                set_px(img, x, y, fol[0])
            else:
                rel_y = (y - yf) / float(height)
                if y == yf + 1:
                    # Prominent rounded upper lip of front pod wall (top plane of lip)
                    if nx < -0.15:
                        c = fol[6]
                    elif nx < 0.45:
                        c = fol[5]
                    else:
                        c = fol[4]
                elif rel_y < 0.42:
                    if nx < -0.25:
                        c = fol[5]
                    elif nx < 0.35:
                        c = fol[4]
                    else:
                        c = fol[3]
                elif rel_y < 0.75:
                    if nx < -0.1:
                        c = fol[4]
                    elif nx < 0.4:
                        c = fol[3]
                    else:
                        c = fol[2]
                else:
                    c = fol[2] if nx < 0.1 else fol[1]

                # Organic longitudinal seedpod ridge & subtle pea-swell bumps along the hull
                if y == yf + int(round(height * 0.52)) and 8 <= x <= 39:
                    # Central lateral vein ridge along the pod
                    c = fol[5] if nx < 0.1 else fol[4]
                # Subtle organic pod swell highlights at 3 seed segments
                for seg_cx in (14, 23, 32):
                    if abs(x - seg_cx) <= 2 and 0.25 <= rel_y <= 0.45:
                        if nx < 0.25 and c == fol[4]:
                            c = fol[5]

                set_px(img, x, y, c)

    # Outer left/right silhouette outlines of main hull ends
    for y in range(back_rim[4], keel_bot[4] + 1):
        set_px(img, 4, y, fol[0])
    for y in range(back_rim[43], keel_bot[43] + 1):
        set_px(img, 43, y, fol[0])

    # 4. Sculpt the dramatic pointed curling ends of the split seedpod (curling UP and INWARD above ends)
    # Left tendril curl (x=1..9, y=2..11): sweeps up from x=4..6, arches over to an inward-pointing tip at (8, 5)
    left_curl_fill = [
        (3, 8, fol[5]), (4, 8, fol[5]), (5, 8, fol[4]),
        (2, 7, fol[5]), (3, 7, fol[6]), (4, 7, fol[5]), (5, 7, fol[4]),
        (2, 6, fol[5]), (3, 6, fol[6]), (4, 6, fol[5]),
        (2, 5, fol[6]), (3, 5, fol[6]), (4, 5, fol[5]),
        (3, 4, fol[6]), (4, 4, fol[6]), (5, 4, fol[5]), (6, 4, fol[4]),
        (5, 3, fol[6]), (6, 3, fol[5]), (7, 3, fol[4]),
        (7, 4, fol[5]), (8, 4, fol[4]),
        (8, 5, fol[3]), (9, 6, fol[3])
    ]
    # Draw foliage[0] 1px outline around left curl pixels first
    for cx, cy, _ in left_curl_fill:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            set_px(img, cx + ox, cy + oy, fol[0])
    for cx, cy, col in left_curl_fill:
        set_px(img, cx, cy, col)
    # Crisp pointed inward tip
    set_px(img, 9, 6, fol[4])
    set_px(img, 10, 7, fol[0])

    # Right tendril curl (x=38..46, y=2..11): sweeps up on right, curls inward to tip at (38, 6)
    right_curl_fill = [
        (42, 8, fol[3]), (43, 8, fol[4]), (44, 8, fol[3]),
        (42, 7, fol[3]), (43, 7, fol[4]), (44, 7, fol[3]), (45, 7, fol[2]),
        (43, 6, fol[4]), (44, 6, fol[4]), (45, 6, fol[2]),
        (43, 5, fol[5]), (44, 5, fol[4]), (45, 5, fol[3]),
        (41, 4, fol[5]), (42, 4, fol[5]), (43, 4, fol[4]), (44, 4, fol[3]),
        (40, 3, fol[5]), (41, 3, fol[5]), (42, 3, fol[4]),
        (39, 4, fol[5]), (40, 4, fol[4]),
        (39, 5, fol[4]), (38, 6, fol[3])
    ]
    for cx, cy, _ in right_curl_fill:
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            set_px(img, cx + ox, cy + oy, fol[0])
    for cx, cy, col in right_curl_fill:
        set_px(img, cx, cy, col)
    set_px(img, 38, 6, fol[4])
    set_px(img, 37, 7, fol[0])

    return img


def draw_tulip_linen_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pk = P["pink"]
    cr = P["cream"]
    kn = P["kinari"]
    wd = P["wood"]
    cd = P["cedar"]
    fol = P["foliage"]
    ink = P["ink"]

    # Contact shadow at bottom (y=27..30)
    fill_ellipse(img, 15.5, 28.5, 11.5, 2.2, ink[0])
    fill_ellipse(img, 15.5, 28.0, 9.5, 1.5, ink[1])

    # Woven wooden/sepal base ring at bottom of tulip hamper (x=7..24, y=26..29)
    for x in range(7, 25):
        nx = (x - 15.5) / 9.0
        y_bot = 29 if abs(nx) < 0.65 else 28
        for y in range(26, y_bot + 1):
            if y == y_bot or x in (7, 24):
                set_px(img, x, y, fol[0])
            else:
                # Calyx / green-wood base ring cradling the pink tulip petals
                c = fol[4] if nx < -0.2 else (fol[3] if nx < 0.35 else fol[2])
                if y == 26:
                    c = fol[1]
                set_px(img, x, y, c)

    # 1. Back broad pink wicker petal (forms the tall rounded back wall of the tulip cup, x=6..25, y=3..17)
    for x in range(6, 26):
        nx = (x - 15.5) / 10.0
        # Tulip petal crown: gentle central peak at x=15..16 (y=3), curving down at sides (y=8)
        arch = int(round(3.0 + 5.2 * (nx ** 2) - 0.8 * math.cos(nx * math.pi)))
        y_top = max(2, arch)
        for y in range(y_top, 19):
            if y == y_top or x in (6, 25):
                set_px(img, x, y, pk[0])
            elif y == y_top + 1:
                # Rolled wicker top rim of back petal (catches top-left light)
                set_px(img, x, y, pk[5] if nx < 0.2 else pk[4])
            else:
                # Concave inner wicker face of back petal (shaded inside cup, slightly lighter on right inner wall)
                base_idx = 2 if nx < 0.0 else 3
                if y > 12:
                    base_idx = max(1, base_idx - 1)
                # Wicker weave texture inside back petal
                weave = ((x + y) % 2 == 0)
                idx = base_idx if weave else max(1, base_idx - 1)
                set_px(img, x, y, pk[idx])

    # Dark interior cavity depth behind towels
    for x in range(8, 24):
        for y in range(11, 22):
            set_px(img, x, y, pk[1])

    # 2. TWO ROLLED IVORY TOWELS nestled upright/angled in the open center, clearly visible
    #    from top plane all the way down through the low V-notch between front-left and front-right petals!
    def draw_rolled_towel(cx, cy_top, radius_x, y_bottom, tilt_dx=0):
        # Top spiral plane of rolled ivory towel (3/4 view ellipse: height ~5px)
        for dy in range(-3, 4):
            for dx in range(-radius_x - 1, radius_x + 2):
                dist = (dx / float(radius_x + 0.4)) ** 2 + (dy / 2.8) ** 2
                if dist <= 1.25:
                    px, py = cx + dx, cy_top + dy
                    if dist > 0.88:
                        set_px(img, px, py, cr[0])  # Dark cream outline
                    else:
                        set_px(img, px, py, cr[6] if (dx + dy < 1) else cr[5])

        # Distinct spiral roll lines on top face of the towel!
        # Outer spiral ring & center swirl in cr[2] / cr[3]
        set_px(img, cx, cy_top, cr[2])
        set_px(img, cx - 1, cy_top, cr[3])
        set_px(img, cx, cy_top - 1, cr[3])
        set_px(img, cx + 1, cy_top, cr[4])
        set_px(img, cx + 1, cy_top + 1, cr[2])
        set_px(img, cx, cy_top + 1, cr[2])
        set_px(img, cx - 1, cy_top + 1, cr[3])
        set_px(img, cx - 2, cy_top, cr[3])
        set_px(img, cx - 1, cy_top - 1, cr[4])
        set_px(img, cx + 2, cy_top - 1, cr[3])

        # Cylindrical body of rolled towel descending down into the low front notch
        for y in range(cy_top + 2, y_bottom + 1):
            shift = int(round(tilt_dx * ((y - cy_top) / 10.0)))
            x0 = cx - radius_x + shift
            x1 = cx + radius_x + shift
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1 or y == y_bottom:
                    set_px(img, x, y, cr[0])
                else:
                    rel = (x - x0) / float(max(1, x1 - x0))
                    if rel < 0.35:
                        c = cr[6]
                    elif rel < 0.65:
                        c = cr[5]
                    elif rel < 0.85:
                        c = cr[4]
                    else:
                        c = cr[3]
                    # Vertical folded towel edge seam & soft horizontal plush texture
                    if x == cx + 1 + shift and y % 2 == 0:
                        c = cr[2]
                    set_px(img, x, y, c)

    # Left rolled ivory towel (slightly taller, x~12, top at y=8, goes down to y=23)
    draw_rolled_towel(12, 9, 4, 23, tilt_dx=0)
    # Right rolled ivory towel (snuggled beside/slightly forward, x~19, top at y=10, goes down to y=23)
    draw_rolled_towel(19, 10, 4, 23, tilt_dx=0)

    # Ensure crisp separation crease between the two rolled towels so "two rolled ivory towels" reads instantly at 1x
    for y in range(10, 23):
        set_px(img, 15, y, cr[1])
        set_px(img, 16, y, cr[0])

    # 3. TWO BROAD FRONT-SIDE PINK WICKER PETALS wrapping around left & right,
    #    meeting low at the bottom front (y=21..26) to leave a deep open V-notch (y=13..21) in the center!
    # Left broad front petal: covers x=3..16, rises to a petal peak at x=6..8 (y=7), sweeps down into low front notch at x=15 (y=21)
    for x in range(3, 17):
        # Upper edge of left petal: arches up at x=6 (y=7), slopes cleanly down to x=16 (y=22)
        if x <= 7:
            y_top = 7 + int(round(((7 - x) / 4.0) ** 2 * 5.0))
        else:
            t = (x - 7) / 9.0
            y_top = int(round(7 + 15.0 * (t ** 1.35)))

        # Outer bottom curve of tulip bowl
        if x < 7:
            y_bot = 21 + int(round((x - 3) * 1.4))
        else:
            y_bot = 26

        for y in range(y_top, y_bot + 1):
            is_border = (
                y == y_top
                or y == y_bot
                or x == 3
                or (x == 16 and y >= y_top)
                or (x < 7 and y >= y_bot - 1)
            )
            if is_border:
                set_px(img, x, y, pk[0])
            elif y == y_top + 1:
                # Thick braided wicker petal rim catching bright top-left light!
                set_px(img, x, y, pk[5])
            elif y == y_top + 2 and x <= 12:
                set_px(img, x, y, pk[4])
            else:
                # Curved 3D tulip petal volume (lit strongly from top-left)
                rel_x = (x - 3) / 13.0
                rel_y = (y - 7) / 19.0
                light = 1.0 - 0.45 * rel_x - 0.45 * rel_y
                # Basket wicker weave texture (alternating horizontal & diagonal reed)
                weave_hi = ((x // 2 + y) % 2 == 0)
                if light > 0.68:
                    c = pk[5] if weave_hi else pk[4]
                elif light > 0.45:
                    c = pk[4] if weave_hi else pk[3]
                else:
                    c = pk[3] if weave_hi else pk[2]
                # Ribbed wicker vertical stakes at x=7, 11
                if x in (7, 11) and y > y_top + 2:
                    c = pk[4] if y < 19 else pk[3]
                set_px(img, x, y, c)

    # Right broad front petal: covers x=15..28, overlaps left petal slightly at very bottom (y=22..26),
    # sweeps down from peak at x=24..25 (y=7) to the low front notch at x=15 (y=22), shaded darker on right
    for x in range(15, 29):
        if x >= 24:
            y_top = 7 + int(round(((x - 24) / 4.0) ** 2 * 5.0))
        else:
            t = (24 - x) / 9.0
            y_top = int(round(7 + 15.0 * (t ** 1.35)))

        if x > 24:
            y_bot = 21 + int(round((28 - x) * 1.4))
        else:
            y_bot = 26

        for y in range(y_top, y_bot + 1):
            is_border = (
                y == y_top
                or y == y_bot
                or x == 28
                or (x == 15 and y >= y_top)
                or (x > 24 and y >= y_bot - 1)
            )
            if is_border:
                set_px(img, x, y, pk[0])
            elif y == y_top + 1:
                # Inner-left facing rim of right petal catches top-left light!
                set_px(img, x, y, pk[5] if x < 23 else pk[4])
            else:
                rel_x = (x - 15) / 13.0
                rel_y = (y - 7) / 19.0
                # Right side of hamper turns away from top-left light -> darker shades
                light = 0.72 - 0.45 * rel_x - 0.35 * rel_y
                weave_hi = ((x // 2 + y) % 2 == 0)
                if light > 0.50:
                    c = pk[4] if weave_hi else pk[3]
                elif light > 0.28:
                    c = pk[3] if weave_hi else pk[2]
                else:
                    c = pk[2] if weave_hi else pk[1]
                # Ribbed wicker vertical stakes at x=20, 24
                if x in (20, 24) and y > y_top + 2:
                    c = pk[3] if y < 18 else pk[2]
                set_px(img, x, y, c)

    return img


def draw_moon_sickle_cradle_rack():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    # Silver wooden crescent: "ibushi" / "steel" / "coolwhite" give lush silvered elven moonwood with grain
    sv = P["steel"]      # 7 shades: #1c1c2c .. #cdd2d0
    cw = P["coolwhite"]  # 6 shades: #5c6480 .. #eef2f2 (high gleam silver highlights)
    nv = P["navy"]       # 6 shades: #0e1030 .. #8690c4 (indigo cloak!)
    bl = P["blue"]       # accent highlight on indigo fold
    yl = P["yellow"]     # small golden elven clasp/trim on cloak or base
    ink = P["ink"]

    # 1. Contact shadow under flared foot (y=41..46)
    fill_ellipse(img, 16.0, 43.5, 11.5, 3.2, ink[0])
    fill_ellipse(img, 16.0, 43.0, 9.0, 2.2, ink[1])

    # 2. Flared silver-wood pedestal foot in 3/4 top-down perspective (y=34..45, x=5..26)
    # Bottom front rim & stepped bevels + clearly visible 3/4 top surface of the flared foot!
    # Lower tier of flared foot: oval top plane centered at (16, 40.5), rx=10, ry=3.2, with 3px vertical front skirt down to y=44
    for y in range(38, 46):
        for x in range(5, 28):
            # Skirt / front depth below y=40.5
            dx = (x - 16.0) / 10.2
            # Top ellipse of base plate
            in_top = (dx ** 2 + ((y - 40.2) / 3.0) ** 2) <= 1.0
            # Bottom ellipse of base plate (shifted down by 3px for 3/4 front thickness)
            in_bot = (dx ** 2 + ((y - 42.5) / 3.0) ** 2) <= 1.0 and y >= 40
            if in_top or in_bot:
                # Check 4-neighbor boundary for crisp steel[0] outline
                edge = False
                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    ndx = (x + ox - 16.0) / 10.2
                    nt = (ndx ** 2 + ((y + oy - 40.2) / 3.0) ** 2) <= 1.0
                    nb = (ndx ** 2 + ((y + oy - 42.5) / 3.0) ** 2) <= 1.0 and (y + oy) >= 40
                    if not (nt or nb):
                        edge = True
                        break
                if edge:
                    set_px(img, x, y, sv[0])
                elif in_top:
                    # 3/4 top plane of flared silver wooden foot! (bright top-left, subtle concentric wood grain)
                    if dx < -0.25 and y <= 41:
                        c = cw[4]
                    elif dx < 0.25:
                        c = sv[6]
                    elif dx < 0.6:
                        c = sv[5]
                    else:
                        c = sv[4]
                    # Subtle wood-grain arc on top plane
                    if int(round(abs(dx * 6) + (y - 38))) % 4 == 0 and c == sv[6]:
                        c = sv[5]
                    set_px(img, x, y, c)
                else:
                    # Front thickness bevel of flared foot
                    if dx < -0.3:
                        c = sv[5]
                    elif dx < 0.2:
                        c = sv[3]
                    else:
                        c = sv[2] if dx < 0.65 else sv[1]
                    set_px(img, x, y, c)

    # Flared stem collar connecting base plate up to the thick crescent belly (x=11..21, y=33..41)
    for y in range(34, 41):
        half_w = 2.8 + ((y - 34) / 6.0) ** 1.4 * 3.5
        for x in range(int(16 - half_w - 1), int(16 + half_w + 2)):
            dist = abs(x - 16.0)
            if dist <= half_w + 0.5:
                if dist > half_w - 0.5 or y == 40:
                    set_px(img, x, y, sv[0])
                else:
                    rel = (x - (16.0 - half_w)) / (2.0 * half_w)
                    if rel < 0.3:
                        c = cw[4] if y < 38 else sv[6]
                    elif rel < 0.6:
                        c = sv[5]
                    elif rel < 0.82:
                        c = sv[3]
                    else:
                        c = sv[2]
                    set_px(img, x, y, c)

    # 3. THICK SILVER WOODEN CRESCENT standing tips-up!
    # Asymmetric elven sickle-cradle:
    #   - Right horn is the TALLER horn (sweeping high up to y=3..4, completely exposed!)
    #   - Left horn is the LOWER horn (rising to y=13..14, over which the folded indigo cloak is draped!)
    #   - 3/4 top-down thickness: we construct a 3D extruded crescent with:
    #       * An upper/inner 3/4 top-bevel plane visible inside the cradle bowl and along the horns
    #       * A thick front face below it showing silver wood grain & carved elven trim!

    # Outer circle centered at (15.5, 20.0), R_out = 13.8
    # Inner cutout circle shifted up-left to (13.8, 15.2), R_in = 9.4 -> creates a thick bottom cradle belly (7px thick),
    # a tall right horn reaching y=3, and a lower left horn terminating around y=13!
    crescent_front = set()
    crescent_top = set()

    def in_2d_crescent(px, py):
        # Asymmetric outer boundary
        dx_o = (px - 15.8) / 13.2
        dy_o = (py - 19.5) / 15.5
        if dx_o ** 2 + dy_o ** 2 > 1.0:
            return False
        # Inner sickle cutout shifted left & up so right horn rises high (y=4) while left horn stops lower (y=14)
        dx_i = (px - 13.4) / 8.8
        dy_i = (py - 14.2) / 11.2
        if dx_i ** 2 + dy_i ** 2 < 1.0:
            return False
        # Trim above horns cleanly:
        # Left side (px < 14): cut off above line tapering to sharp horn tip at (4, 13)
        if px < 13 and py < 12 + (13 - px) * 0.15 and dx_i > -0.75:
            pass
        if px < 11 and py < 13:
            return False
        # Right side (px >= 14): sweeps up to graceful sharp tip at (21, 3)
        if py < 3:
            return False
        return True

    # Build 3/4 extruded volume: top slice at (x, y) and front depth extruded +3 px downward (y+1..y+3)
    for y in range(2, 38):
        for x in range(2, 30):
            if in_2d_crescent(x, y):
                crescent_top.add((x, y))
                for extrude_dy in range(1, 4):
                    crescent_front.add((x, y + extrude_dy))

    # Sculpt sharp, graceful pointed tips on both horns:
    # Tall exposed right horn tip curling slightly inward at top (x=20..24, y=2..7)
    tall_tip_pts = [
        (20, 3), (21, 3),
        (21, 4), (22, 4), (23, 4),
        (22, 5), (23, 5), (24, 5),
        (23, 6), (24, 6), (25, 6),
    ]
    for pt in tall_tip_pts:
        crescent_top.add(pt)
        crescent_front.add((pt[0], pt[1] + 1))

    # Lower left horn tip at (3..6, 12..15) before cloak drapes over its arm
    low_tip_pts = [
        (3, 13), (4, 13),
        (3, 14), (4, 14), (5, 14),
        (4, 15), (5, 15), (6, 15),
    ]
    for pt in low_tip_pts:
        crescent_top.add(pt)
        crescent_front.add((pt[0], pt[1] + 1))

    all_crescent = crescent_top | crescent_front

    # Render crescent with crisp dark-silver outline (sv[0]), bright 3/4 top plane, and wood-grained front face
    for (x, y) in sorted(all_crescent, key=lambda p: (p[1], p[0])):
        is_outline = False
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (x + ox, y + oy) not in all_crescent:
                is_outline = True
                break
        if is_outline:
            set_px(img, x, y, sv[0])
            continue

        # Determine if pixel belongs to visible 3/4 TOP PLANE (upper surface of cradle/horns)
        # vs vertical FRONT FACE below the upper rim
        is_top_plane = (x, y) in crescent_top and (
            (x, y + 3) in all_crescent and ((x, y - 1) not in crescent_top or (x, y - 2) not in crescent_top or y > 24)
        )
        # Specifically highlight the wide upward-facing concave cradle bowl (y=23..30) & upper ridges of horns
        in_concave_bowl = ((x, y) in crescent_top) and (
            ((x, y - 1) not in all_crescent) or ((x, y - 2) not in all_crescent) or ((x, y - 3) not in all_crescent and 10 <= x <= 23 and y >= 22)
        )

        if in_concave_bowl:
            # Gleaming 3/4 top plane of the thick silver wooden crescent!
            if x < 18 and y < 28:
                c = cw[5] if (x + y) % 5 != 0 else cw[4]
            elif x < 23:
                c = cw[4] if y < 20 else sv[6]
            else:
                c = sv[6] if y < 16 else sv[5]
            set_px(img, x, y, c)
        else:
            # Front/side depth face of the thick silver wooden crescent
            # Shade by top-left light + curved horn normal + wood grain lines following crescent curve
            nx = (x - 15.5) / 13.0
            ny = (y - 19.0) / 16.0
            angle_grain = int(round(math.hypot(x - 14.0, y - 15.0) * 1.6)) % 3

            # Inner bevel border separating 3/4 top plane from front vertical face
            if (x, y - 1) in crescent_top and (x, y - 3) not in all_crescent and 9 <= x <= 24 and y >= 25:
                c = sv[4]
            elif nx < -0.2 and ny < 0.35:
                c = sv[6] if angle_grain != 0 else sv[5]
            elif nx < 0.35 and ny < 0.45:
                c = sv[5] if angle_grain == 1 else sv[4]
            elif nx < 0.65 and ny < 0.7:
                c = sv[4] if angle_grain == 1 else sv[3]
            else:
                c = sv[3] if angle_grain == 1 else sv[2]

            # Carved elven moon-rune / silver filigree accent on the exposed tall right horn!
            if x in (25, 26) and y in (13, 15, 17):
                c = cw[4] if x == 25 else sv[2]

            set_px(img, x, y, c)

    # Extra crisp highlight on the exposed tall upper-right horn tip so it gleams unmistakably
    set_px(img, 21, 4, cw[5])
    set_px(img, 22, 5, cw[5])
    set_px(img, 23, 6, cw[4])
    set_px(img, 24, 7, cw[4])
    set_px(img, 24, 8, sv[6])

    # Cast a small contact shadow onto the silver cradle just to the right of where the cloak hangs (x=13..15, y=25..33)
    for y in range(25, 34):
        for x in (13, 14):
            if (x, y) in all_crescent and img.getpixel((x, y)) != sv[0]:
                set_px(img, x, y, sv[2] if x == 14 else sv[1])

    # 4. FOLDED INDIGO CLOAK draped neatly over the LOWER (left) horn (x=4..13, y=15..36),
    #    leaving the very tip of the left horn peeking at x=3..4, y=13..14 and the ENTIRE taller right horn exposed!
    #    3/4 view of draped folded cloak:
    #      - Broad top folded saddle plane resting across the lower crescent horn (x=5..13, y=16..22)
    #      - Thick layered vertical front folds hanging straight down to y=35..36 (with gold hem trim)
    cloak_pixels = {}

    # Saddle / top plane draped over the lower horn curve (x=5..13, y=16..22)
    for x in range(5, 14):
        # Follows curve of left lower horn downward toward cradle center
        y_saddle_top = 15 + int(round((x - 5) * 0.45))
        y_hang_bot = 34 + (1 if x in (7, 8, 10, 11) else 0) + (1 if x in (8, 11) else 0)
        if x == 5:
            y_hang_bot = 32
        elif x == 13:
            y_hang_bot = 33

        for y in range(y_saddle_top, y_hang_bot + 1):
            cloak_pixels[(x, y)] = (y_saddle_top, y_hang_bot)

    # Back-side fold peeking slightly behind the horn on far left (x=4, y=18..29)
    for y in range(18, 30):
        cloak_pixels[(4, y)] = (18, 29)

    # Render indigo cloak with navy[0] outline, distinct 3/4 top folded plane, and rich vertical pleats
    for (x, y), (yt, yb) in cloak_pixels.items():
        is_edge = False
        for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if (x + ox, y + oy) not in cloak_pixels:
                is_edge = True
                break
        if is_edge:
            set_px(img, x, y, nv[0])
            continue

        # Top plane of folded cloak draped over the thick horn ( ~30% of cloak height: yt+1 .. yt+5 )
        depth_from_top = y - yt
        if depth_from_top <= 4 and x >= 5:
            # Bright top-left lit indigo cloth saddle!
            if depth_from_top <= 2:
                c = nv[5] if x <= 10 else nv[4]
            else:
                c = nv[4] if x <= 10 else nv[3]
            # Layered fold crease across the top plane showing it is a neatly FOLDED cloak
            if x == 9 and depth_from_top >= 1:
                c = nv[3]
            if depth_from_top == 4:
                # Rounded front shoulder where cloth bends downward into hanging folds
                c = nv[5] if x in (6, 7, 10) else nv[4]
            set_px(img, x, y, c)
        else:
            # Hanging vertical pleats of the folded indigo cloak
            if x == 5:
                c = nv[3]
            elif x in (6, 7):
                # Left lit pleat ridge
                c = nv[4] if (x == 6 and y < 29) else nv[3]
            elif x == 8:
                # Deep fold valley between the two main pleats
                c = nv[1] if y > 23 else nv[2]
            elif x in (9, 10):
                # Second folded layer pleat ridge
                c = nv[4] if (x == 9 and y < 28) else nv[3]
            elif x == 11:
                # Inner fold recess
                c = nv[2] if y < 27 else nv[1]
            else:
                # Shaded right edge of folded cloak thickness (showing layered cloth edge!)
                c = nv[2] if y % 3 != 0 else nv[3]

            # Subtle woven elven gold border trim near bottom hem of cloak (2px above bottom outline)
            if y == yb - 2 and 6 <= x <= 12:
                c = yl[4] if x in (6, 7, 9, 10) else yl[2]

            set_px(img, x, y, c)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-seed-canoe-book-bin": (draw_seed_canoe_book_bin(), (48, 32)),
        "fa-elven-tulip-linen-hamper": (draw_tulip_linen_hamper(), (32, 32)),
        "fa-elven-moon-sickle-cradle-rack": (draw_moon_sickle_cradle_rack(), (32, 48)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()