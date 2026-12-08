import os
import sys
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def draw_ellipse_filled(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if rx > 0 and ry > 0:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    put_px(img, x, y, col)


def draw_snow_mound(img, points, ramp_cool, ramp_white):
    """Draws a chunky pixel-art snow heap with top-left lighting and coolwhite dark outline."""
    mask = Image.new("L", (img.width, img.height), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.polygon(points, fill=255)

    w, h = img.width, img.height
    mdata = mask.load()

    # Find bounding box for shading gradient
    ys = [y for y in range(h) if any(mdata[x, y] > 0 for x in range(w))]
    xs = [x for x in range(w) if any(mdata[x, y] > 0 for y in range(h))]
    if not ys or not xs:
        return
    min_y, max_y = min(ys), max(ys)
    min_x, max_x = min(xs), max(xs)
    dy_span = max(1, max_y - min_y)
    dx_span = max(1, max_x - min_x)

    for y in range(h):
        for x in range(w):
            if mdata[x, y] == 0:
                continue
            # Check if border pixel
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or mdata[nx, ny] == 0:
                    is_border = True
                    break
            if is_border:
                # Top-left border slightly lighter than bottom-right outline
                if (y - min_y) / dy_span < 0.35 and (x - min_x) / dx_span < 0.65:
                    put_px(img, x, y, ramp_cool[1])
                else:
                    put_px(img, x, y, ramp_cool[0])
            else:
                # Interior shading from top-left (bright white) to bottom-right (cool shadow)
                ny_norm = (y - min_y) / dy_span
                nx_norm = (x - min_x) / dx_span
                light = 1.0 - (0.62 * ny_norm + 0.38 * nx_norm)
                if light > 0.72:
                    col = ramp_white[6]
                elif light > 0.54:
                    col = ramp_white[5]
                elif light > 0.38:
                    col = ramp_cool[4]
                elif light > 0.22:
                    col = ramp_cool[3]
                else:
                    col = ramp_cool[2]
                put_px(img, x, y, col)


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: invalid RGB {(r,g,b)} at ({x},{y})")


def build_snow_plough():
    """
    fa-winter-snow-plough: 48x32 px.
    3/4 top-down V-shaped wooden snow plough pointing forward/down-front toward viewer (x=23, y=28),
    resting on two timber runners, internal A-frame crossbeams visible in top plane,
    iron-shod nose & bottom cutting edges, heaps of snow pushed aside at each wing,
    and a coiled/trailing tow rope extending backward.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["wood"]
    CW = PAL["cedar"]
    DW = PAL["darkwood"]
    ST = PAL["steel"]
    WH = PAL["white"]
    CL = PAL["coolwhite"]
    SW = PAL["straw"]
    PV = PAL["pavement"]

    # 1. Soft opaque contact shadow on the snow/ground under plough, wings, and rope
    draw_ellipse_filled(img, 23, 22, 18, 8, CL[0])
    draw_ellipse_filled(img, 8, 19, 7, 5, CL[0])
    draw_ellipse_filled(img, 39, 19, 7, 5, CL[0])
    draw.polygon([(14, 15), (32, 15), (25, 30), (21, 30)], fill=PV[1])

    # 2. Trailing tow rope behind the plough (top-center / upper-right curve)
    rope_pts = [
        (23, 12), (23, 10), (24, 8), (25, 6), (27, 5), (29, 4), (32, 4),
        (35, 5), (37, 6), (38, 4), (36, 3), (33, 2), (29, 2), (26, 3)
    ]
    # Rope dark outline + contact shadow
    for rx, ry in [(24, 9), (25, 7), (27, 6), (30, 5), (33, 5), (36, 6), (38, 5)]:
        put_px(img, rx, ry + 1, PV[1])
    for i in range(len(rope_pts) - 1):
        x0, y0 = rope_pts[i]
        x1, y1 = rope_pts[i + 1]
        draw.line([(x0, y0), (x1, y1)], fill=SW[0], width=3)
    for i in range(len(rope_pts) - 1):
        x0, y0 = rope_pts[i]
        x1, y1 = rope_pts[i + 1]
        draw.line([(x0, y0), (x1, y1)], fill=SW[3], width=1)
    # Rope braided highlights (alternating pixels)
    for rx, ry in [(23, 10), (25, 6), (28, 4), (31, 4), (34, 4), (37, 5), (35, 3), (31, 2), (27, 3)]:
        put_px(img, rx, ry, SW[4])
    for rx, ry in [(24, 8), (29, 4), (32, 2)]:
        put_px(img, rx, ry, SW[5])

    # 3. Rear parts of the two timber runners sticking out behind the V-wings (y=4..12)
    # Left runner (around x=14..17) and Right runner (around x=29..32)
    for rx0 in (14, 29):
        # Outline
        draw.rectangle([rx0, 4, rx0 + 3, 15], fill=DW[0])
        # Top plane of runner
        draw.rectangle([rx0 + 1, 5, rx0 + 2, 13], fill=W[4] if rx0 == 14 else W[3])
        put_px(img, rx0 + 1, 5, W[5])
        put_px(img, rx0 + 1, 6, W[5])
        # Side thickness
        for yy in range(6, 14):
            put_px(img, rx0 + 2, yy, W[2])

    # 4. Interior recessed cavity & structural cross-braces (visible from 3/4 top-down inside the V)
    # Fill interior shadow between the two wings
    draw.polygon([(9, 10), (37, 10), (23, 22)], fill=DW[1])

    # Rear cross-brace timber (connecting left wing to right wing inside the V at y=9..12)
    draw.rectangle([10, 8, 36, 12], fill=W[0])
    draw.rectangle([11, 9, 35, 10], fill=CW[4])  # sunlit top face of rear brace
    draw.line([(11, 9), (24, 9)], fill=CW[5])
    draw.rectangle([11, 11, 35, 11], fill=W[2])  # front vertical face of rear brace

    # Center longitudinal drawbar / spine beam from nose back to tow-rope iron ring
    draw.rectangle([21, 6, 25, 21], fill=W[0])
    draw.rectangle([22, 7, 24, 20], fill=CW[4])
    draw.line([(22, 7), (22, 19)], fill=CW[5])
    draw.line([(24, 7), (24, 19)], fill=W[3])

    # Middle cross-strut (y=14..17) inside the V
    draw.rectangle([15, 14, 31, 17], fill=W[0])
    draw.rectangle([16, 15, 30, 15], fill=CW[4])
    draw.line([(16, 15), (22, 15)], fill=CW[5])
    draw.rectangle([16, 16, 30, 16], fill=W[2])

    # Iron tow-hitch bracket on center spine at rear (x=22..24, y=8..10)
    draw.rectangle([21, 8, 25, 10], fill=ST[0])
    put_px(img, 22, 9, ST[4])
    put_px(img, 23, 9, ST[5])
    put_px(img, 24, 9, ST[2])

    # 5. Back/Rear snow spray behind wings (gives strong snow-plough context)
    draw_snow_mound(
        img,
        [(2, 15), (6, 10), (10, 11), (10, 17), (3, 18)],
        CL, WH
    )
    draw_snow_mound(
        img,
        [(36, 11), (41, 10), (45, 15), (43, 18), (36, 17)],
        CL, WH
    )

    # 6. Front timber runners peeking under bottom edges near wings/mid-body
    # Left runner front skid tip
    draw.polygon([(13, 21), (16, 21), (16, 24), (13, 23)], fill=DW[0])
    put_px(img, 14, 22, W[2])
    put_px(img, 15, 22, W[3])
    # Right runner front skid tip
    draw.polygon([(30, 21), (33, 21), (33, 23), (30, 24)], fill=DW[0])
    put_px(img, 31, 22, W[1])
    put_px(img, 32, 22, W[2])

    # 7. V-Shaped Wooden Plough Blades (Left Wing & Right Wing meeting at Nose x=23)
    # Geometry:
    # Nose apex: top=(23, 19), bottom=(23, 29) -> 10px tall vertical prow!
    # Left wing outer rear end: top=(7, 8), bottom=(7, 17)
    # Right wing outer rear end: top=(39, 8), bottom=(39, 17)
    # Board top thickness = 3px perpendicular in 3/4 view so top plane is bold and crisp.

    # --- LEFT WING BOARD (faces bottom-left, lit strongly by top-left light) ---
    left_front_poly = [
        (7, 10), (22, 21), (22, 29), (7, 18)
    ]
    draw.polygon(left_front_poly, fill=W[0])

    # Fill left board front face plank rows (2 horizontal heavy planks)
    for x in range(8, 22):
        # Interpolate top and bottom y along the wing
        t = (x - 7) / 15.0
        y_top = int(round(10 + t * 11))
        y_bot = int(round(18 + t * 11))
        y_mid = (y_top + y_bot) // 2
        for y in range(y_top + 1, y_bot):
            if y == y_mid:
                col = W[1]  # horizontal plank seam
            elif y < y_mid:
                col = W[5] if (x + y) % 5 != 0 else CW[4]  # upper plank sunlit
            else:
                col = W[4] if (x - y) % 4 != 0 else W[3]  # lower plank
            put_px(img, x, y, col)

    # Left board top plane (3px wide bright timber rim)
    left_top_poly = [
        (7, 8), (10, 7), (23, 17), (22, 21), (7, 10)
    ]
    draw.polygon(left_top_poly, fill=W[0])
    for x in range(8, 23):
        t = (x - 7) / 15.0
        yt0 = int(round(8 + t * 10))
        yt1 = int(round(10 + t * 11))
        for y in range(yt0, yt1 + 1):
            if y == yt0:
                put_px(img, x, y, W[0])
            elif y == yt1:
                put_px(img, x, y, CW[5])  # bright front bevel highlight
            else:
                put_px(img, x, y, CW[4])

    # --- RIGHT WING BOARD (faces bottom-right, shaded side in top-left lighting) ---
    right_front_poly = [
        (24, 21), (39, 10), (39, 18), (24, 29)
    ]
    draw.polygon(right_front_poly, fill=W[0])

    for x in range(25, 39):
        t = (39 - x) / 15.0
        y_top = int(round(10 + t * 11))
        y_bot = int(round(18 + t * 11))
        y_mid = (y_top + y_bot) // 2
        for y in range(y_top + 1, y_bot):
            if y == y_mid:
                col = DW[1]  # plank seam
            elif y < y_mid:
                col = W[3] if (x + y) % 5 != 0 else W[4]
            else:
                col = W[2] if (x - y) % 4 != 0 else W[1]
            put_px(img, x, y, col)

    # Right board top plane (still catches overhead light, slightly cooler/darker than left top)
    right_top_poly = [
        (23, 17), (36, 7), (39, 8), (39, 10), (24, 21)
    ]
    draw.polygon(right_top_poly, fill=W[0])
    for x in range(24, 39):
        t = (39 - x) / 15.0
        yt0 = int(round(8 + t * 10))
        yt1 = int(round(10 + t * 11))
        for y in range(yt0, yt1 + 1):
            if y == yt0:
                put_px(img, x, y, W[0])
            elif y == yt1:
                put_px(img, x, y, W[5])
            else:
                put_px(img, x, y, W[4])

    # 8. Iron Cutting Edges along the bottom of both blades + Heavy Iron-Shod Nose Prow
    # Left iron cutting strip (bottom 2-3 px of left wing)
    for x in range(7, 22):
        t = (x - 7) / 15.0
        yb = int(round(18 + t * 11))
        put_px(img, x, yb - 2, ST[1])
        put_px(img, x, yb - 1, ST[4] if x % 3 != 0 else ST[5])  # gleaming steel bevel
        put_px(img, x, yb, ST[0])

    # Right iron cutting strip (shaded steel along bottom of right wing)
    for x in range(25, 40):
        t = (39 - x) / 15.0
        yb = int(round(18 + t * 11))
        put_px(img, x, yb - 2, ST[0])
        put_px(img, x, yb - 1, ST[2] if x % 3 != 0 else ST[3])
        put_px(img, x, yb, ST[0])

    # Iron-shod Nose / Prow Plate where the two boards meet at center (x=21..25, y=17..30)
    # Top iron nose cap
    draw.polygon([(21, 19), (23, 17), (25, 19), (23, 21)], fill=ST[0])
    put_px(img, 22, 19, ST[5])
    put_px(img, 23, 18, ST[4])
    put_px(img, 23, 19, ST[6])  # bright glint on iron nose top
    put_px(img, 24, 19, ST[3])
    put_px(img, 23, 20, ST[5])

    # Vertical iron nose sheath & rivets (x=21..25, y=21..30)
    for y in range(21, 30):
        put_px(img, 20, y, ST[0] if y >= 23 else W[0])
        put_px(img, 21, y, ST[4] if y < 27 else ST[3])
        put_px(img, 22, y, ST[5] if y < 26 else ST[4])
        put_px(img, 23, y, ST[6] if y in (22, 23, 24) else ST[4])  # sharp central ridge
        put_px(img, 24, y, ST[2])
        put_px(img, 25, y, ST[1])
        put_px(img, 26, y, ST[0] if y >= 23 else W[0])
    # Pointed iron foot at bottom of prow
    put_px(img, 22, 30, ST[0])
    put_px(img, 23, 30, ST[0])
    put_px(img, 24, 30, ST[0])
    # Rivet details on iron nose straps
    for ry in (22, 25, 28):
        put_px(img, 19, ry, ST[3])
        put_px(img, 27, ry, ST[2])

    # Outer iron corner brackets on wing tips
    for y in range(10, 18):
        put_px(img, 7, y, ST[0])
        put_px(img, 8, y, ST[3] if y % 2 == 0 else ST[4])
        put_px(img, 38, y, ST[2] if y % 2 == 0 else ST[1])
        put_px(img, 39, y, ST[0])

    # 9. White Snow Banked Along Cutting Edges & Big Heaps Pushed Aside at Each Wing
    # Left large snow heap curling out from the left wing (x=1..14, y=13..24)
    draw_snow_mound(
        img,
        [(1, 18), (3, 14), (7, 13), (11, 16), (14, 21), (11, 24), (4, 23), (1, 21)],
        CL, WH
    )
    # Snow ridge banked right along left iron cutting edge toward the nose
    draw_snow_mound(
        img,
        [(10, 20), (14, 20), (19, 25), (21, 28), (18, 29), (13, 26), (9, 23)],
        CL, WH
    )

    # Right large snow heap curling out from the right wing (x=33..46, y=13..24)
    draw_snow_mound(
        img,
        [(36, 16), (40, 13), (44, 14), (46, 18), (46, 21), (42, 23), (36, 24), (33, 21)],
        CL, WH
    )
    # Snow ridge banked along right iron cutting edge
    draw_snow_mound(
        img,
        [(26, 28), (28, 25), (33, 20), (37, 20), (38, 23), (34, 26), (29, 29)],
        CL, WH
    )

    # Re-expose a glint of the iron prow & lower steel cutting edge peeking sharply between/above snow banks
    put_px(img, 23, 28, ST[5])
    put_px(img, 22, 28, ST[4])
    put_px(img, 24, 28, ST[2])
    put_px(img, 23, 29, ST[3])
    put_px(img, 23, 30, ST[0])

    # A small dusting of snow resting on the rear crossbeam & left wing top ledge
    for sx, sy, sc in [
        (12, 9, WH[6]), (13, 9, WH[5]), (14, 9, CL[4]),
        (31, 9, WH[5]), (32, 9, CL[4]),
        (10, 10, WH[6]), (11, 11, WH[5]),
    ]:
        put_px(img, sx, sy, sc)

    return img


def draw_fir_bough(img, cx, cy, side_dir, width_px, drop_px, snow_Load=True):
    """
    Draws a distinct layered conifer bough sweeping out from trunk with jagged pine needle clusters,
    clear dark foliage outline, 4 green ramp shades, and an optional crisp snow patch on top.
    """
    FL = PAL["foliage"]
    MD = PAL["midori"]
    WH = PAL["white"]
    CL = PAL["coolwhite"]

    # Draw pine needle cluster body
    for i in range(width_px + 1):
        t = i / max(1, width_px)
        x = cx + side_dir * i
        # Drooping curve
        y_center = cy + int(round((t ** 1.3) * drop_px))
        # Thickness tapers toward tip, with锯齿 (serrated needle tufts)
        jag = 1 if (i % 3 == 1 and i < width_px - 1) else 0
        thick_up = max(1, int(round(2.2 * (1.0 - 0.65 * t))))
        thick_dn = max(1, int(round(2.6 * (1.0 - 0.55 * t))) + jag)

        y0 = y_center - thick_up
        y1 = y_center + thick_dn

        for y in range(y0, y1 + 1):
            if y == y0 or y == y1 or i == width_px:
                put_px(img, x, y, FL[0])  # outline in foliage[0]
            else:
                # Top-left lighting: left boughs brighter than right boughs; upper needles brighter than lower
                rel = (y - y0) / max(1, (y1 - y0))
                if side_dir < 0:
                    if rel < 0.38:
                        col = FL[5] if i % 2 == 0 else FL[4]
                    elif rel < 0.72:
                        col = FL[3]
                    else:
                        col = FL[2] if i % 2 == 0 else FL[1]
                else:
                    if rel < 0.35:
                        col = FL[4] if i % 2 == 0 else FL[3]
                    elif rel < 0.68:
                        col = FL[2]
                    else:
                        col = FL[1] if i % 2 == 0 else MD[1]
                put_px(img, x, y, col)

    # Snow resting on the upper surface of the green branch (leaves lower green needles unmistakably visible!)
    if snow_Load and width_px >= 4:
        s_len = max(3, int(width_px * 0.78))
        for i in range(1, s_len + 1):
            t = i / max(1, width_px)
            x = cx + side_dir * i
            y_top = cy + int(round((t ** 1.3) * drop_px)) - max(1, int(round(2.2 * (1.0 - 0.65 * t))))
            # 1-2 px thick snow cushion sitting right on top of the branch
            put_px(img, x, y_top - 1, CL[0] if i == s_len else (CL[1] if side_dir > 0 and i == 1 else CL[0]))
            if side_dir < 0:
                put_px(img, x, y_top, WH[6] if i < s_len - 1 else WH[5])
                if i % 2 == 1 and i < s_len - 1:
                    put_px(img, x, y_top + 1, CL[4])
            else:
                put_px(img, x, y_top, WH[5] if i < s_len - 1 else CL[4])
                if i % 2 == 1 and i < s_len - 1:
                    put_px(img, x, y_top + 1, CL[3])


def build_snow_bent_fir():
    """
    fa-winter-snow-bent-fir: 32x32 px.
    A young fir tree rooted at bottom-left-center (x=11, y=28), whose trunk rises and bends over
    in a clear sweeping arc to the right under a thick heavy white snow cap, its pointed crown
    dipping down toward the ground on the right (around x=27, y=23).
    Unmistakable green layered conifer branches and warm brown trunk visible below the snow cap,
    with distinct snow cushions on each lower tier so it never reads as a ghost or hand.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["wood"]
    DW = PAL["darkwood"]
    FL = PAL["foliage"]
    MD = PAL["midori"]
    WH = PAL["white"]
    CL = PAL["coolwhite"]
    PV = PAL["pavement"]

    # 1. Ground snow base & soft contact shadow underneath tree base and under the drooping crown
    draw_ellipse_filled(img, 15, 28, 12, 3, CL[0])
    draw_ellipse_filled(img, 12, 28, 7, 2, PV[1])
    draw_ellipse_filled(img, 24, 28, 5, 2, PV[1])

    # Small snow mound around the root base (3/4 top-down ground anchor)
    draw_snow_mound(
        img,
        [(4, 28), (8, 26), (15, 26), (18, 28), (16, 30), (6, 30)],
        CL, WH
    )

    # 2. Curved Wooden Fir Trunk rising from (11, 28) -> (10, 20) -> (11, 13) -> arching over to (19, 9) -> (25, 16)
    trunk_pts = [
        (11, 28), (11, 25), (10, 22), (10, 19), (10, 16),
        (11, 13), (13, 10), (16, 9), (19, 10), (22, 12), (24, 15), (26, 19)
    ]
    # Trunk outline (3-4px thick at base, tapering toward bent crown)
    for idx in range(len(trunk_pts) - 1):
        x0, y0 = trunk_pts[idx]
        x1, y1 = trunk_pts[idx + 1]
        w_line = 4 if idx < 3 else (3 if idx < 7 else 2)
        draw.line([(x0, y0), (x1, y1)], fill=DW[0], width=w_line)

    # Trunk bark shading (sunlit left bark, shaded right bark)
    for y in range(14, 28):
        tx = 11 if y >= 24 else 10
        put_px(img, tx, y, W[4] if y % 2 == 0 else W[5])
        put_px(img, tx + 1, y, W[2] if y % 3 != 0 else W[3])

    # 3. Layered Green Fir Boughs along the lower and middle trunk (sweeping slightly left & right)
    # Drawn back-to-front (bottom tiers first, then overlapping upper tiers, with trunk glimpses between tiers)

    # Tier 1 (lowest skirt boughs near y=23..27, sweeping wide so conifer silhouette is unmistakable)
    draw_fir_bough(img, 10, 23, -1, 8, 4, snow_Load=True)   # Left lowest bough -> reaches x=2, y=27
    draw_fir_bough(img, 12, 23, +1, 9, 4, snow_Load=True)   # Right lowest bough -> reaches x=21, y=27
    # Front central conifer tuft overlapping trunk at y=24..27 (leaves bark visible at y=27..28 and y=21..22)
    draw.polygon([(8, 25), (11, 23), (15, 25), (13, 27), (9, 27)], fill=FL[0])
    draw.polygon([(9, 25), (11, 24), (14, 25), (12, 26), (10, 26)], fill=FL[3])
    put_px(img, 10, 24, FL[5])
    put_px(img, 11, 24, WH[5])
    put_px(img, 12, 24, CL[4])

    # Re-expose 2px glimpse of wooden trunk between Tier 1 and Tier 2
    put_px(img, 10, 21, W[4])
    put_px(img, 11, 21, W[2])
    put_px(img, 10, 22, W[3])

    # Tier 2 (mid-lower boughs at y=18..22, sweeping outward)
    draw_fir_bough(img, 9, 18, -1, 7, 4, snow_Load=True)    # Left mid-low bough -> reaches x=2, y=22
    draw_fir_bough(img, 12, 18, +1, 8, 4, snow_Load=True)   # Right mid-low bough -> reaches x=20, y=22
    # Front central needle cluster at y=18..21
    draw.polygon([(8, 19), (11, 17), (14, 19), (12, 21), (9, 21)], fill=FL[0])
    put_px(img, 9, 19, FL[4])
    put_px(img, 10, 18, FL[5])
    put_px(img, 10, 19, FL[3])
    put_px(img, 11, 19, FL[3])
    put_px(img, 12, 19, FL[2])
    put_px(img, 11, 20, FL[2])

    # Re-expose glimpse of wooden trunk around y=15..16
    put_px(img, 10, 16, W[4])
    put_px(img, 11, 16, W[2])

    # Tier 3 (upper-middle boughs at y=13..17 where the tree begins bending right)
    draw_fir_bough(img, 10, 13, -1, 7, 3, snow_Load=True)   # Left upper bough -> x=3..10
    draw_fir_bough(img, 13, 14, +1, 7, 4, snow_Load=False)  # Right inner bough tucked under the arch

    # 4. Bent Green Crown Needles underneath the heavy snow cap (arching from x=12,y=10 down to pointed tip x=28,y=25)
    # Drawing the lush dark & mid green pine foliage of the bent crown FIRST so it protrudes clearly from beneath
    # the snow cap along its underside and pointed drooping tip!
    crown_foliage_poly = [
        (11, 11), (16, 8), (22, 10), (26, 15), (29, 22), (28, 25),
        (25, 23), (23, 19), (19, 15), (15, 13), (11, 13)
    ]
    draw.polygon(crown_foliage_poly, fill=FL[0])

    # Shade green needle tufts along the underside and pointed tip of the bent crown
    crown_inner = [
        (12, 11), (16, 9), (21, 11), (25, 15), (28, 22), (27, 24),
        (25, 22), (23, 18), (19, 14), (15, 12)
    ]
    draw.polygon(crown_inner, fill=FL[2])

    # Individual jagged pine needle tips hanging down from the bent arc & pointed crown apex
    needle_tufts = [
        # (x, y, shade_idx)
        (14, 13, 3), (15, 14, 0), (15, 13, 4),
        (17, 14, 3), (18, 15, 0), (18, 14, 2),
        (20, 16, 3), (21, 17, 0), (21, 16, 2),
        (22, 19, 3), (23, 20, 0), (23, 18, 4),
        (24, 22, 3), (25, 23, 2), (25, 24, 0),
        (26, 23, 4), (27, 24, 3), (27, 25, 2), (28, 25, 3), (28, 26, 0), (29, 25, 0),
        # Outer right green fringe peeking out
        (28, 21, 4), (29, 22, 3), (29, 23, 2), (30, 23, 0),
    ]
    for nx, ny, s_idx in needle_tufts:
        put_px(img, nx, ny, FL[s_idx])

    # Bright green highlights on left-facing needle clusters just below the snow cap
    for hx, hy in [(12, 11), (13, 11), (14, 12), (25, 21), (26, 22), (27, 23)]:
        put_px(img, hx, hy, FL[4])
    for hx, hy in [(11, 12), (26, 23)]:
        put_px(img, hx, hy, FL[5])

    # 5. One Thick Heavy White Snow Cap Bending the Crown Almost Double in a Smooth Arc
    # Smooth, continuous rounded arch from upper-left crown shoulder (x=7, y=9) over the top (x=15, y=2)
    # curving down-right to a tapered snow hood at (x=28, y=20) — NO finger-like prongs (avoids "hand"),
    # and rich green lower tree prevents any "ghost" reading!
    cap_mask = Image.new("L", (32, 32), 0)
    cdraw = ImageDraw.Draw(cap_mask)
    cap_poly = [
        (6, 10), (8, 6), (12, 3), (17, 2), (22, 4), (26, 8),
        (29, 14), (29, 19), (27, 21), (25, 19), (23, 15),
        (20, 12), (16, 10), (12, 10), (8, 11)
    ]
    cdraw.polygon(cap_poly, fill=255)
    cm = cap_mask.load()

    for y in range(32):
        for x in range(32):
            if cm[x, y] == 0:
                continue
            # Check border of snow cap
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= 32 or ny < 0 or ny >= 32 or cm[nx, ny] == 0:
                    is_border = True
                    break

            if is_border:
                # Top-left sunlit snow rim uses coolwhite[1], underside/right shadow edge uses coolwhite[0]
                if y <= 7 and x <= 21:
                    put_px(img, x, y, CL[1])
                else:
                    put_px(img, x, y, CL[0])
            else:
                # 3/4 top-down volumetric snow dome shading:
                # Top plane of the curved cap (upper 45% of cap thickness) is bright crisp snow white;
                # Front/underside roll shades through coolwhite[4] -> coolwhite[3] -> coolwhite[2].
                # Compute local vertical thickness at column x
                col_ys = [yy for yy in range(32) if cm[x, yy] > 0]
                y_min_c, y_max_c = min(col_ys), max(col_ys)
                span_c = max(1, y_max_c - y_min_c)
                v_rel = (y - y_min_c) / span_c
                h_rel = (x - 6) / 23.0

                light = 1.0 - (0.68 * v_rel + 0.25 * h_rel)
                if light > 0.68:
                    col = WH[6]  # pure sunlit top plane
                elif light > 0.52:
                    col = WH[5]
                elif light > 0.38:
                    col = CL[4]
                elif light > 0.24:
                    col = CL[3]
                else:
                    col = CL[2]
                put_px(img, x, y, col)

    # Extra crisp specular snow highlight along upper-left crest of the bent snow cap
    for sx, sy in [(11, 4), (12, 4), (13, 3), (14, 3), (15, 3), (16, 3), (17, 3), (9, 6), (10, 5)]:
        put_px(img, sx, sy, WH[6])

    # Small fallen clump of snow on the ground right below the dipping pointed tip (x=24..29, y=27..29)
    draw_snow_mound(
        img,
        [(23, 28), (25, 26), (29, 27), (30, 29), (24, 29)],
        CL, WH
    )

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-winter-snow-plough": (build_snow_plough(), (48, 32)),
        "fa-winter-snow-bent-fir": (build_snow_bent_fir(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()