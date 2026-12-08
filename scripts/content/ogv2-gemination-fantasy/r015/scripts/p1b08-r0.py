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

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def validate_sprite(img, name):
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_counterweight(img, x0, w, y_top, h_top, h_front):
    st = PAL["steel"]
    x1 = x0 + w - 1
    y_mid = y_top + h_top
    y_bot = y_mid + h_front - 1

    # Top lifting loop (thick iron ring standing in 3/4 view)
    cx = (x0 + x1) // 2
    lw = max(5, (w // 2) | 1)
    lx0 = cx - lw // 2
    lx1 = lx0 + lw - 1
    ly0 = y_top - 4
    ly1 = y_top + 1

    # Loop outer shell
    for y in range(ly0, ly1 + 1):
        for x in range(lx0, lx1 + 1):
            if (x in (lx0, lx1)) and y == ly0:
                continue
            put_px(img, x, y, st[0])
    # Loop metal body
    for y in range(ly0 + 1, ly1 + 1):
        for x in range(lx0 + 1, lx1):
            if y == ly0 + 1:
                col = st[5] if x < cx else st[4]
            else:
                col = st[4] if x < cx else st[2]
            put_px(img, x, y, col)
    put_px(img, lx0 + 1, ly0 + 1, st[6])

    # Inner hole of the lifting loop (punched through above top plane)
    hx0 = lx0 + 2
    hx1 = lx1 - 2
    if hx1 >= hx0:
        for x in range(hx0, hx1 + 1):
            put_px(img, x, ly0 + 2, (0, 0, 0, 0))
            put_px(img, x, ly0 + 1, st[0])
            put_px(img, x, ly0 + 3, st[1])
        if hx0 - 1 > lx0:
            put_px(img, hx0 - 1, ly0 + 2, st[4])
        if hx1 + 1 < lx1:
            put_px(img, hx1 + 1, ly0 + 2, st[1])

    # Counterweight main iron block (chamfered top corners)
    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            if y == y_top and (x == x0 or x == x1):
                continue
            # Border outline
            is_outline = (
                (y == y_top and x0 < x < x1)
                or (y == y_top + 1 and (x == x0 or x == x1))
                or (y > y_top + 1 and (x == x0 or x == x1))
                or (y == y_bot)
            )
            if is_outline:
                put_px(img, x, y, st[0])
                continue

            if y < y_mid - 1:
                # Top plane (clearly visible 3/4 surface, top-left lit)
                if y == y_top + 1 and x < cx:
                    put_px(img, x, y, st[5])
                elif x == x1 - 1:
                    put_px(img, x, y, st[3])
                else:
                    put_px(img, x, y, st[4])
            elif y == y_mid - 1:
                # Bright front bevel edge between top plane and front face
                if x == x0 + 1:
                    put_px(img, x, y, st[6])
                elif x < x1 - 2:
                    put_px(img, x, y, st[5])
                else:
                    put_px(img, x, y, st[3])
            else:
                # Front vertical face with left-to-right cylindrical/block shading
                rel_x = (x - (x0 + 1)) / max(1, (w - 3))
                if rel_x < 0.25:
                    col = st[4]
                elif rel_x < 0.68:
                    col = st[3]
                else:
                    col = st[2]
                if y == y_bot - 1:
                    col = st[1] if rel_x >= 0.3 else st[2]
                put_px(img, x, y, col)

    # Re-seat loop base collar onto top plane so it looks forged/anchored into block
    collar_y = y_top + 2
    for x in range(lx0, lx1 + 1):
        if x0 < x < x1:
            if x == lx0:
                put_px(img, x, collar_y - 1, st[3])
                put_px(img, x, collar_y, st[1])
            elif x == lx1:
                put_px(img, x, collar_y - 1, st[1])
                put_px(img, x, collar_y, st[0])
            else:
                put_px(img, x, collar_y - 1, st[2])
                put_px(img, x, collar_y, st[1])

    # Stamped weight mark / recessed panel detail on front face
    if w >= 9 and h_front >= 7:
        py = y_mid + 2
        fill_rect(img, cx - 1, py, cx + 1, py + 2, st[1])
        put_px(img, cx - 1, py + 3, st[4])
        put_px(img, cx, py + 3, st[4])
        put_px(img, cx + 1, py + 3, st[3])
        # Corner rivets
        put_px(img, x0 + 2, y_mid + 1, st[5])
        put_px(img, x1 - 2, y_mid + 1, st[2])


def make_counterweight_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["steel"]
    pv = PAL["pavement"]

    # 1. Soft opaque contact shadow under sled and upturned front runners
    fill_ellipse(img, 24, 28, 20, 2.6, pv[1])
    fill_ellipse(img, 23, 28, 17, 1.8, pv[0])

    # 2. Far-side oak runner & upturned tip (peeking behind deck on right-front)
    # Far runner body behind deck edge
    fill_rect(img, 8, 16, 38, 19, wd[0])
    fill_rect(img, 9, 17, 37, 18, wd[3])
    # Far upturned runner horn at front-right (x=37..43, curving up to y=13)
    far_horn = [
        (37, 16), (38, 16), (39, 15), (40, 14), (41, 13), (42, 13),
        (43, 14), (42, 16), (40, 18), (38, 19)
    ]
    draw = ImageDraw.Draw(img)
    draw.polygon(far_horn, fill=wd[3], outline=wd[0])
    put_px(img, 40, 14, wd[5])
    put_px(img, 41, 14, wd[5])
    # Iron wear shoe under far horn
    put_px(img, 42, 16, st[2])
    put_px(img, 41, 17, st[1])

    # 3. Oak sled top deck (3/4 top plane clearly visible: y=17..23)
    # Slight perspective skew so front-right aligns with runner horns
    deck_x0, deck_x1 = 5, 39
    deck_y0, deck_y1 = 17, 24
    fill_rect(img, deck_x0, deck_y0, deck_x1, deck_y1, wd[0])

    # Individual oak planks across top deck (3 horizontal planks in 3/4 view)
    plank_rows = [(18, 19, wd[5], wd[6]), (20, 21, wd[4], wd[5]), (22, 23, wd[5], wd[6])]
    for py0, py1, base_c, hi_c in plank_rows:
        for x in range(deck_x0 + 1, deck_x1):
            put_px(img, x, py0, hi_c if x < 24 else base_c)
            put_px(img, x, py1, base_c if x < 30 else wd[3])
    # Plank seams and wood grain knots
    for x in range(deck_x0 + 1, deck_x1):
        if x % 6 == 0:
            put_px(img, x, 19, wd[3])
            put_px(img, x, 21, wd[2])
    # Cross-batten cleat edges visible on left & right of deck
    fill_rect(img, 6, 18, 7, 23, wd[6])
    fill_rect(img, 37, 18, 38, 23, wd[3])

    # Sled front apron / deck thickness (y=24..25)
    fill_rect(img, deck_x0, 24, deck_x1, 25, wd[0])
    for x in range(deck_x0 + 1, deck_x1):
        put_px(img, x, 24, wd[3] if x < 26 else wd[2])

    # 4. Near-side heavy oak runner along bottom (y=25..29) + upturned front horn
    # Main runner beam with 2 short skid blocks / bolster posts
    fill_rect(img, 6, 25, 39, 29, wd[0])
    for x in range(7, 39):
        put_px(img, x, 25, wd[5] if x < 22 else wd[4])
        put_px(img, x, 26, wd[4] if x < 25 else wd[3])
        put_px(img, x, 27, wd[2])
        # Iron runner shoe along bottom contact edge
        put_px(img, x, 28, st[2] if x < 24 else st[1])
        put_px(img, x, 29, st[0])

    # Cut slight arch gap under middle of runner for unmistakable sled silhouette
    for x in range(15, 21):
        put_px(img, x, 28, pv[0])
        put_px(img, x, 29, pv[0])
        put_px(img, x, 27, wd[0])
    for x in range(26, 32):
        put_px(img, x, 28, pv[0])
        put_px(img, x, 29, pv[0])
        put_px(img, x, 27, wd[0])

    # Iron bolt heads on near runner bolsters
    for bx in (10, 23, 35):
        put_px(img, bx, 26, st[5])
        put_px(img, bx + 1, 26, st[1])

    # Near upturned runner horn at front-right (x=38..45, curving up to y=17)
    near_horn = [
        (38, 25), (40, 24), (42, 21), (43, 18), (45, 18),
        (45, 20), (44, 23), (42, 26), (39, 28)
    ]
    draw.polygon(near_horn, fill=wd[4], outline=wd[0])
    # Highlight top-left curve of upturned runner, iron shoe underneath
    put_px(img, 41, 23, wd[5])
    put_px(img, 42, 21, wd[6])
    put_px(img, 43, 19, cd[5])
    put_px(img, 44, 19, wd[4])
    # Iron nose cap & pull ring on upturned runner tip
    put_px(img, 44, 23, st[2])
    put_px(img, 43, 25, st[2])
    put_px(img, 41, 27, st[1])

    # Rear runner slight bevel kick at left (x=4..6)
    put_px(img, 5, 24, wd[0])
    put_px(img, 4, 25, wd[0])
    put_px(img, 5, 25, wd[4])
    put_px(img, 5, 26, wd[3])
    put_px(img, 5, 27, wd[0])

    # 5. Contact shadows of the three counterweights cast onto the oak deck
    fill_rect(img, 8, 21, 20, 22, wd[1])
    fill_rect(img, 20, 21, 30, 22, wd[1])
    fill_rect(img, 30, 21, 38, 22, wd[1])

    # 6. Three iron counterweights of descending size standing on the sled
    # Large weight (left): width 11, top plane 5px, front face 10px -> y=6..20
    draw_counterweight(img, x0=8, w=11, y_top=6, h_top=5, h_front=10)

    # Medium weight (center): width 9, top plane 4px, front face 8px -> y=9..20
    draw_counterweight(img, x0=20, w=9, y_top=9, h_top=4, h_front=8)

    # Small weight (right): width 7, top plane 4px, front face 6px -> y=11..20
    draw_counterweight(img, x0=30, w=7, y_top=11, h_top=4, h_front=6)

    return img


def make_clay_amphora():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ak = PAL["aka"]
    br = PAL["brick"]
    rd = PAL["red"]
    st = PAL["stone"]
    ik = PAL["ink"]
    pv = PAL["pavement"]

    cx = 15.5

    # 1. Ground contact shadow under stone collar
    fill_ellipse(img, 15.5, 28.5, 11.5, 2.3, pv[1])
    fill_ellipse(img, 15.5, 28.5, 9.5, 1.5, pv[0])

    # 2. Low stone collar stand (back rim drawn first, front half wraps amphora base)
    # Stone collar occupies y=22..29, rx=10
    for y in range(22, 30):
        for x in range(5, 27):
            dx = (x - cx) / 10.2
            # Top ellipse of stone collar centered at y=24.0, ry=2.4
            dy_top = (y - 24.0) / 2.4
            # Bottom ellipse of stone collar centered at y=27.2, ry=2.4
            dy_bot = (y - 27.2) / 2.4

            in_top = (dx * dx + dy_top * dy_top) <= 1.0
            in_cyl = (abs(dx) <= 1.0) and (24.0 <= y <= 27.2)
            in_bot = (dx * dx + dy_bot * dy_bot) <= 1.0 and y >= 27.0

            if in_top or in_cyl or in_bot:
                # Check outline proximity
                on_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    ndx = (nx - cx) / 10.2
                    ndy_t = (ny - 24.0) / 2.4
                    ndy_b = (ny - 27.2) / 2.4
                    nin = (
                        (ndx * ndx + ndy_t * ndy_t <= 1.0)
                        or (abs(ndx) <= 1.0 and 24.0 <= ny <= 27.2)
                        or (ndx * ndx + ndy_b * ndy_b <= 1.0 and ny >= 27.0)
                    )
                    if not nin:
                        on_edge = True
                        break
                if on_edge:
                    put_px(img, x, y, st[0])
                elif in_top and y <= 25:
                    # Top bevel of stone ring
                    put_px(img, x, y, st[5] if x < 14 else (st[4] if x < 20 else st[3]))
                else:
                    # Front cylindrical wall of stone collar
                    if x < 11:
                        col = st[4]
                    elif x < 18:
                        col = st[3]
                    elif x < 22:
                        col = st[2]
                    else:
                        col = st[1]
                    if y >= 28:
                        col = st[1]
                    put_px(img, x, y, col)

    # Carved masonry joint lines on stone collar
    put_px(img, 11, 26, st[1])
    put_px(img, 11, 27, st[1])
    put_px(img, 20, 26, st[0])
    put_px(img, 20, 27, st[0])

    # 3. Two thick clay loop handles rising above shoulders (drawn behind rim/shoulders, refined on top)
    # Left handle: arches from outer shoulder (x=5..7, y=13..17) up to y=5..6 and into neck (x=9..10, y=7..9)
    left_handle_pts = [
        # Outer arch
        (9, 7), (8, 6), (7, 5), (6, 5), (5, 6), (4, 7), (4, 8), (4, 9),
        (4, 10), (4, 11), (5, 12), (5, 13), (6, 14),
        # Thickness (3px thick strap handle)
        (9, 8), (8, 7), (7, 6), (6, 6), (5, 7), (5, 8), (5, 9), (5, 10), (5, 11), (6, 12), (6, 13),
        (8, 8), (7, 7), (6, 7), (6, 8), (6, 9), (6, 10), (6, 11), (7, 12),
    ]
    right_handle_pts = [(31 - x, y) for (x, y) in left_handle_pts]

    handle_set = set(left_handle_pts + right_handle_pts)
    for (hx, hy) in handle_set:
        is_edge = any((hx + dx, hy + dy) not in handle_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, hx, hy, br[0])
        else:
            if hx < 16:
                col = ak[6] if hy <= 7 else (ak[5] if hx <= 6 else ak[4])
            else:
                col = ak[4] if hy <= 7 else (ak[3] if hx <= 25 else ak[2])
            put_px(img, hx, hy, col)
    # Extra top highlights on handle crests rising above shoulders
    put_px(img, 6, 6, ak[7])
    put_px(img, 7, 6, ak[6])
    put_px(img, 24, 6, ak[5])
    put_px(img, 25, 6, ak[4])

    # 4. Broad red storage amphora body sitting inside the stone collar
    # Profile table: y -> half-width radius from cx=15.5
    body_profile = {
        8: 5.5,   # neck below rim
        9: 5.8,   # neck base
        10: 7.8,  # upper shoulder slope (top plane)
        11: 9.6,  # broad shoulder (top plane)
        12: 10.6, # shoulder-belly transition
        13: 11.2, # broad upper belly
        14: 11.5, # widest belly
        15: 11.5,
        16: 11.3,
        17: 10.9,
        18: 10.4,
        19: 9.7,
        20: 8.9,
        21: 8.0,
        22: 7.1,
        23: 6.2,
        24: 5.2,  # tucked inside stone collar front lip
    }

    body_pixels = set()
    for y, rad in body_profile.items():
        for x in range(32):
            if abs(x - cx) <= rad:
                body_pixels.add((x, y))

    for (x, y) in sorted(body_pixels, key=lambda p: p[1]):
        rad = body_profile[y]
        # Check left/right/bottom outline
        is_side_edge = (abs((x - 1) - cx) > rad) or (abs((x + 1) - cx) > rad)
        # Bottom edge inside stone collar recess
        is_bot_edge = (y == 24) or ((x, y + 1) not in body_pixels and y > 15)

        if is_side_edge:
            put_px(img, x, y, br[0])
            continue
        if is_bot_edge:
            # Dark crease where amphora rests into stone collar
            put_px(img, x, y, br[0] if x >= 15 else br[1])
            continue

        # 3D spherical/ovoid lighting from top-left (light dir ~ (-0.55, -0.60, 0.58))
        nx = (x - cx) / rad
        ny = (y - 14.2) / 8.5
        nz_sq = max(0.05, 1.0 - min(0.95, nx * nx * 0.75 + ny * ny * 0.55))
        nz = math.sqrt(nz_sq)
        light = (-0.52 * nx) + (-0.58 * ny) + (0.63 * nz)

        if y == 9:
            # Neck shadow under flaring lip
            col = br[2] if x < 15 else br[1]
        elif light > 0.76:
            col = ak[6]
        elif light > 0.56:
            col = ak[5]
        elif light > 0.34:
            col = ak[4]
        elif light > 0.12:
            col = br[3]
        elif light > -0.10:
            col = br[2]
        else:
            col = br[1]

        # Subtle decorative incised clay band around upper belly (y=13 and y=15)
        if y == 13 and abs(x - cx) < rad - 1.2:
            col = br[2] if light > 0.3 else br[1]
        elif y == 14 and abs(x - cx) < rad - 1.2 and 9 <= x <= 14:
            col = ak[6]

        put_px(img, x, y, col)

    # Specular clay sheen spot on top-left broad shoulder (3/4 top plane cue)
    put_px(img, 10, 11, ak[7])
    put_px(img, 11, 11, ak[7])
    put_px(img, 9, 12, ak[7])
    put_px(img, 10, 12, ak[6])

    # Front lip of stone collar overlapping amphora base (3/4 depth wrap at y=24..25)
    for x in range(8, 24):
        dx = (x - cx) / 8.5
        if abs(dx) <= 1.0:
            put_px(img, x, 25, st[5] if x < 14 else (st[4] if x < 19 else st[3]))
            if 10 <= x <= 21:
                put_px(img, x, 24, st[0])

    # Re-anchor front handle roots cleanly onto shoulders (x=5..7, y=13..15 and x=24..26, y=13..15)
    fill_rect(img, 5, 12, 7, 14, ak[5])
    put_px(img, 4, 12, br[0])
    put_px(img, 4, 13, br[0])
    put_px(img, 5, 14, br[1])
    put_px(img, 6, 15, br[2])
    put_px(img, 6, 12, ak[6])

    fill_rect(img, 24, 12, 26, 14, br[3])
    put_px(img, 27, 12, br[0])
    put_px(img, 27, 13, br[0])
    put_px(img, 26, 14, br[1])
    put_px(img, 25, 15, br[1])
    put_px(img, 25, 12, ak[4])

    # 5. Thick Rolled Clay Rim & Black Open Mouth in 3/4 Top-Down View (y=3..9)
    # Outer rim ellipse centered at (15.5, 6.2), rx=6.8, ry=3.1
    for y in range(3, 10):
        for x in range(8, 24):
            dx = (x - cx) / 6.8
            dy = (y - 6.2) / 3.1
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Check outer boundary of rim
                is_rim_outline = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    ndx = (nx - cx) / 6.8
                    ndy = (ny - 6.2) / 3.1
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_rim_outline = True
                        break
                if is_rim_outline:
                    put_px(img, x, y, br[0])
                else:
                    # Top-left lit rolled clay lip
                    if y <= 5:
                        put_px(img, x, y, ak[6] if x < 16 else ak[5])
                    elif y <= 7:
                        put_px(img, x, y, ak[6] if x < 13 else (ak[5] if x < 18 else ak[4]))
                    else:
                        put_px(img, x, y, ak[5] if x < 14 else (ak[4] if x < 19 else br[3]))

    put_px(img, 11, 4, ak[7])
    put_px(img, 12, 4, ak[7])
    put_px(img, 11, 7, ak[7])

    # Dark open mouth interior (ink[0] darkest shade, inner shaded wall br[0]/ik[1])
    for y in range(4, 8):
        for x in range(11, 21):
            dx = (x - cx) / 4.4
            dy = (y - 5.9) / 1.75
            if dx * dx + dy * dy <= 1.0:
                if y == 4:
                    # Far inner clay wall catching faint rim shadow
                    put_px(img, x, y, br[0])
                else:
                    put_px(img, x, y, ik[0])

    return img


def draw_thick_rail(img, x0, y0, x1, y1, w, ramp, is_back=False):
    # Draws a sturdy wooden stile with darkest ramp outline and lit top/front planes
    steps = max(abs(x1 - x0), abs(y1 - y0)) * 2
    pts = set()
    for i in range(steps + 1):
        t = i / max(1, steps)
        cx = int(round(x0 + (x1 - x0) * t))
        cy = int(round(y0 + (y1 - y0) * t))
        for dx in range(w):
            pts.add((cx + dx, cy))
            pts.add((cx + dx, cy + 1))

    for (px, py) in pts:
        is_edge = any((px + dx, py + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, px, py, ramp[0])
        else:
            # Shade across width of rail
            if is_back:
                col = ramp[3] if (px - x0) < 2 else ramp[2]
            else:
                # Top-left side brighter
                if (px - 1, py) not in pts or (px, py - 1) not in pts:
                    col = ramp[5]
                elif (px + 2, py) not in pts:
                    col = ramp[3]
                else:
                    col = ramp[4]
            put_px(img, px, py, col)


def make_ladder_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    rd = PAL["red"]
    st = PAL["steel"]
    pv = PAL["pavement"]

    # Design: A portable A-frame oak step-ladder standing open on FOUR splayed feet
    # Viewed in strict 3/4 top-down slightly angled so all 4 splayed feet, the broad top
    # red hinge cap, the back support legs, and the 3 broad oak step-rungs on the near
    # climbing face are unmistakably readable with rich 3D top planes.
    #
    # Four splayed feet positions:
    # - Back-left foot (far-left rear):   around (8, 25)
    # - Back-right foot (far-right rear): around (38, 24)
    # - Front-left foot (near-left):      around (11, 29)
    # - Front-right foot (near-right):    around (35, 29)
    # Peak / Red hinge cap spanning top ridge: x=14..33, y=3..9

    # 1. Opaque ground contact shadows under the 4 splayed feet + faint cross-shadow
    fill_ellipse(img, 9.5, 26.0, 4.5, 1.8, pv[1])
    fill_ellipse(img, 38.5, 25.5, 4.5, 1.8, pv[1])
    fill_ellipse(img, 12.5, 29.5, 5.0, 1.8, pv[1])
    fill_ellipse(img, 35.5, 29.5, 5.0, 1.8, pv[1])
    # Connecting soft ground shadow bar under ladder footprint
    fill_rect(img, 11, 28, 36, 29, pv[1])
    fill_ellipse(img, 12.5, 29.5, 3.5, 1.2, pv[0])
    fill_ellipse(img, 35.5, 29.5, 3.5, 1.2, pv[0])
    fill_ellipse(img, 9.5, 26.0, 3.0, 1.1, pv[0])
    fill_ellipse(img, 38.5, 25.5, 3.0, 1.1, pv[0])

    # 2. Far/Rear splayed leg frame (darker oak Shades so near side pops forward)
    # Rear-left splayed leg: from peak-left (14, 7) out-left to back-left foot (6, 25)
    draw_thick_rail(img, 14, 7, 6, 24, w=4, ramp=wd, is_back=True)
    # Rear-right splayed leg: from peak-right (31, 7) out-right to back-right foot (38, 24)
    draw_thick_rail(img, 30, 7, 38, 23, w=4, ramp=wd, is_back=True)

    # Rear cross-brace Tie bar between back legs (y=17..19) for structural realism
    fill_rect(img, 10, 16, 36, 18, wd[0])
    fill_rect(img, 11, 17, 35, 17, wd[2])

    # Iron spreader hinge bars connecting front & back legs on left and right sides
    # Left spreader bar
    fill_rect(img, 9, 18, 14, 20, st[0])
    fill_rect(img, 10, 19, 13, 19, st[3])
    # Right spreader bar
    fill_rect(img, 33, 18, 38, 20, st[0])
    fill_rect(img, 34, 19, 37, 19, st[2])

    # Flared oak/skid foot blocks on the two rear splayed feet
    # Rear-left foot pad
    fill_rect(img, 5, 23, 10, 26, wd[0])
    fill_rect(img, 6, 24, 9, 25, wd[3])
    put_px(img, 6, 24, wd[4])
    # Rear-right foot pad
    fill_rect(img, 37, 23, 42, 26, wd[0])
    fill_rect(img, 38, 24, 41, 25, wd[2])
    put_px(img, 38, 24, wd[3])

    # 3. Near-side climbing stiles (left & right heavy oak rails splayed outward toward bottom)
    # Near-left rail: from peak (15, 7) down-left to front-left foot (10, 28)
    draw_thick_rail(img, 15, 7, 10, 27, w=5, ramp=wd, is_back=False)
    # Near-right rail: from peak (29, 7) down-right to front-right foot (34, 28)
    draw_thick_rail(img, 28, 7, 33, 27, w=5, ramp=wd, is_back=False)

    # 4. Three broad oak step-rungs on the near side (each with a visible 3/4 top step plane + front face!)
    # Rung 1 (upper): y=11..14, x=15..32
    # Rung 2 (middle): y=17..20, x=13..34
    # Rung 3 (lower): y=23..26, x=12..35
    rungs = [
        (15, 32, 11),
        (14, 33, 17),
        (12, 35, 23),
    ]
    for (rx0, rx1, ry) in rungs:
        # Cast shadow under rung onto the rails
        put_px(img, rx0, ry + 4, wd[1])
        put_px(img, rx0 + 1, ry + 4, wd[1])
        put_px(img, rx1 - 1, ry + 4, wd[1])
        put_px(img, rx1, ry + 4, wd[1])

        # Rung outer outline (4px tall: 2px visible 3/4 top tread + 1px front lip + outline)
        fill_rect(img, rx0, ry, rx1, ry + 3, wd[0])
        for x in range(rx0 + 1, rx1):
            # Top plane of broad step tread (bright warm oak/cedar highlight)
            put_px(img, x, ry + 1, cd[5] if x < 24 else wd[6])
            # Front edge bevel & front thickness of broad rung
            put_px(img, x, ry + 2, wd[5] if x < 26 else wd[4])
        # Extra top-left highlight pixel & subtle tread groove texture
        put_px(img, rx0 + 1, ry + 1, cd[6])
        put_px(img, rx0 + 2, ry + 1, cd[6])
        for gx in range(rx0 + 4, rx1 - 2, 4):
            put_px(img, gx, ry + 1, wd[5])

        # Mortise tenon / iron bolt pins on outer rail faces at each rung end
        put_px(img, rx0 - 1, ry + 2, st[4])
        put_px(img, rx1 + 1, ry + 2, st[2])

    # Reinforce bright top-left bevel along the near oak stiles between rungs
    for y in range(9, 27):
        t = (y - 7) / 20.0
        lx = int(round(15 + (10 - 15) * t)) + 1
        rx = int(round(28 + (33 - 28) * t)) + 1
        if img.getpixel((lx, y)) == wd[4]:
            put_px(img, lx, y, wd[6])
        if img.getpixel((rx, y)) == wd[4]:
            put_px(img, rx, y, wd[5])

    # Flared sturdy front splayed feet blocks with non-slip iron/darkwood shoes (y=27..30)
    # Front-left splayed foot
    fill_rect(img, 9, 27, 15, 30, wd[0])
    fill_rect(img, 10, 28, 14, 28, wd[5])
    fill_rect(img, 10, 29, 14, 29, wd[3])
    put_px(img, 10, 28, wd[6])
    # Front-right splayed foot
    fill_rect(img, 32, 27, 38, 30, wd[0])
    fill_rect(img, 33, 28, 37, 28, wd[4])
    fill_rect(img, 33, 29, 37, 29, wd[2])
    put_px(img, 33, 28, wd[5])

    # 5. Red Hinge Cap at the Peak (y=3..9, spanning x=13..34)
    # Heavy painted red metal/wood hinge cap saddle crowning the peak of the A-frame
    # Includes broad 3/4 top platform plane (y=4..6) + side hinge ears overlapping rails (y=6..9)
    cap_x0, cap_x1 = 13, 34
    fill_rect(img, cap_x0 + 1, 3, cap_x1 - 1, 8, rd[0])
    fill_rect(img, cap_x0, 4, cap_x1, 8, rd[0])
    # Side hinge bracket ears dropping down at left (x=13..17, y=8..9) and right (x=30..34, y=8..9)
    fill_rect(img, 13, 7, 17, 9, rd[0])
    fill_rect(img, 30, 7, 34, 9, rd[0])

    # Top plane of red hinge cap (y=4..5: clearly visible 3/4 top surface)
    for x in range(cap_x0 + 1, cap_x1):
        put_px(img, x, 4, rd[4] if x < 25 else rd[3])
        put_px(img, x, 5, rd[4] if x < 22 else rd[3])
    # Bright specular edge along top-left ridge of red hinge cap
    for x in range(cap_x0 + 1, 24):
        put_px(img, x, 4, rd[5])
    put_px(img, cap_x0 + 1, 5, rd[5])

    # Front bevel & vertical lip of red hinge cap (y=6..7)
    for x in range(cap_x0 + 1, cap_x1):
        put_px(img, x, 6, rd[3] if x < 24 else rd[2])
        put_px(img, x, 7, rd[2] if x < 26 else rd[1])

    # Left & right hinge ear plates with steel pivot rivets
    fill_rect(img, 14, 7, 16, 8, rd[3])
    put_px(img, 15, 7, st[5])  # Left hinge pivot bolt
    fill_rect(img, 31, 7, 33, 8, rd[2])
    put_px(img, 32, 7, st[4])  # Right hinge pivot bolt

    # Center seam line across top of hinge cap showing dual-leaf hinge mechanism
    for x in range(16, 32, 3):
        put_px(img, x, 5, rd[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-counterweight-sled": (make_counterweight_sled(), (48, 32)),
        "fa-clay-amphora": (make_clay_amphora(), (32, 32)),
        "fa-ladder-sled": (make_ladder_sled(), (48, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()