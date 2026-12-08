import math
import os
import pathlib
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def col(ramp, idx):
    return PAL[ramp][idx]


def px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, rgba)


def draw_pitch_pine_stump():
    """16x16 squat pine stump: pale oval cut face, deep side cleft, thick amber resin bead."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft ground contact shadow (opaque dark pixels)
    hline(img, 2, 13, 14, col("ink", 0))
    hline(img, 1, 14, 13, col("ink", 0))

    # Squat bark trunk & flaring root silhouette outlined in darkwood[0] / wood[0]
    hline(img, 5, 10, 1, col("wood", 0))
    hline(img, 3, 12, 2, col("wood", 0))
    draw.rectangle([2, 3, 13, 10], fill=col("darkwood", 0))
    draw.rectangle([1, 10, 14, 12], fill=col("darkwood", 0))

    # Root toes at y=13 with shadow tucked between roots
    hline(img, 1, 4, 13, col("darkwood", 0))
    hline(img, 6, 9, 13, col("darkwood", 0))
    hline(img, 11, 14, 13, col("darkwood", 0))

    # Left bark lobe (lit from top-left, left of the deep cleft)
    vline(img, 3, 5, 7, col("wood", 4))
    vline(img, 3, 8, 10, col("wood", 3))
    vline(img, 2, 10, 11, col("wood", 3))
    px(img, 2, 12, col("wood", 2))
    px(img, 3, 12, col("wood", 1))

    # Center-left bark ridge right of the cleft (catching top-left light on x=6)
    vline(img, 6, 7, 9, col("wood", 4))
    vline(img, 6, 10, 11, col("wood", 3))
    px(img, 6, 12, col("darkwood", 2))

    vline(img, 7, 7, 9, col("wood", 3))
    vline(img, 7, 10, 11, col("wood", 2))
    px(img, 7, 12, col("darkwood", 2))

    px(img, 8, 7, col("darkwood", 3))
    vline(img, 8, 8, 11, col("darkwood", 2))
    px(img, 8, 12, col("darkwood", 1))

    # Dark front-right pine bark plates & right root flare
    for x in (9, 10):
        vline(img, x, 7, 10, col("darkwood", 2))
        vline(img, x, 11, 12, col("darkwood", 1))
    vline(img, 11, 6, 8, col("darkwood", 3))
    vline(img, 11, 9, 11, col("darkwood", 2))
    px(img, 11, 12, col("darkwood", 1))
    vline(img, 12, 5, 12, col("darkwood", 1))
    vline(img, 13, 10, 12, col("darkwood", 1))

    # Pale oval cut face on top (3/4 top plane, y=2..6) with subtle heartwood rings
    row2 = [col("cream", 5), col("cream", 6), col("cream", 5), col("cream", 5), col("cream", 4), col("cedar", 5)]
    for i, c in enumerate(row2):
        px(img, 5 + i, 2, c)

    row3 = [
        col("cream", 6), col("cream", 6), col("cream", 5), col("cedar", 5),
        col("cedar", 4), col("cedar", 4), col("cedar", 5), col("cream", 5),
        col("cream", 4), col("cedar", 5),
    ]
    for i, c in enumerate(row3):
        px(img, 3 + i, 3, c)

    row4 = [
        col("cream", 5),
        col("darkwood", 0), col("wood", 1),  # deep cleft cutting inward
        col("cream", 6),                     # bright top-left lit lip of cleft
        col("cedar", 3), col("cedar", 4),    # heartwood center
        col("cedar", 5), col("cream", 5), col("cream", 4), col("cedar", 4),
    ]
    for i, c in enumerate(row4):
        px(img, 3 + i, 4, c)

    px(img, 3, 5, col("cedar", 4))
    px(img, 4, 5, col("darkwood", 0))
    px(img, 5, 5, col("darkwood", 0))
    row5_right = [col("cream", 5), col("cream", 5), col("cream", 4), col("cream", 4), col("cedar", 5), col("cedar", 3)]
    for i, c in enumerate(row5_right):
        px(img, 6 + i, 5, c)

    row6_front = [col("cedar", 5), col("cream", 4), col("cream", 4), col("cedar", 5), col("cedar", 4)]
    for i, c in enumerate(row6_front):
        px(img, 6 + i, 6, c)

    # Deep vertical cleft splitting down the left-front side (x=4..5, y=4..12)
    vline(img, 4, 4, 9, col("darkwood", 0))
    vline(img, 4, 10, 11, col("darkwood", 2))
    vline(img, 5, 5, 9, col("darkwood", 0))
    vline(img, 5, 10, 11, col("darkwood", 1))
    px(img, 5, 12, col("darkwood", 0))

    # Thick amber bead of resin oozing on the dark front bark (x=8..11, y=7..11)
    px(img, 9, 7, col("orange", 0))

    px(img, 8, 8, col("orange", 1))
    px(img, 9, 8, col("orange", 3))
    px(img, 10, 8, col("orange", 0))

    px(img, 8, 9, col("orange", 1))
    px(img, 9, 9, col("yellow", 5))   # specular amber glint
    px(img, 10, 9, col("orange", 4))
    px(img, 11, 9, col("orange", 0))

    px(img, 8, 10, col("orange", 0))
    px(img, 9, 10, col("orange", 4))
    px(img, 10, 10, col("orange", 3))
    px(img, 11, 10, col("orange", 0))

    px(img, 9, 11, col("orange", 0))
    px(img, 10, 11, col("orange", 0))

    return img


def draw_bezier_blade(img, p0, p1, p2, r_base, r_tip, layer="front"):
    """Draws a curved blue-green cattail blade with teal[0] outline and 3/4 top-left shading."""
    body = {}
    steps = 90
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        cx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        cy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]

        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / tlen, tx / tlen
        if nx + ny > 0:
            nx, ny = -nx, -ny  # ensure (nx, ny) points toward top-left light

        rad = r_base * (1.0 - t) + r_tip * t
        ix0 = int(math.floor(cx - rad - 1))
        ix1 = int(math.ceil(cx + rad + 1))
        iy0 = int(math.floor(cy - rad - 1))
        iy1 = int(math.ceil(cy + rad + 1))
        for py in range(iy0, iy1 + 1):
            for px_x in range(ix0, ix1 + 1):
                dx = px_x - cx
                dy = py - cy
                dist = math.hypot(dx, dy)
                if dist <= rad:
                    light_proj = dx * nx + dy * ny
                    prev = body.get((px_x, py))
                    if prev is None or light_proj > prev[0]:
                        body[(px_x, py)] = (light_proj, t, rad)

    # 4-connected outline in teal[0]
    outline = set()
    for (bx, by) in body:
        for ox, oy in ((bx - 1, by), (bx + 1, by), (bx, by - 1), (bx, by + 1)):
            if (ox, oy) not in body:
                outline.add((ox, oy))

    for (ox, oy) in outline:
        px(img, ox, oy, col("teal", 0))

    # Sharp 1px tip cap
    px(img, int(round(p2[0])), int(round(p2[1])), col("teal", 0))

    for (bx, by), (lproj, t, rad) in body.items():
        if layer == "back":
            c = col("teal", 2) if lproj >= 0.0 else col("teal", 1)
        elif layer == "mid":
            if lproj > 0.25:
                c = col("teal", 4) if 0.3 < t < 0.75 else col("teal", 3)
            elif lproj >= -0.25:
                c = col("teal", 2)
            else:
                c = col("teal", 1)
        else:  # front hero blade
            if lproj > 0.22:
                c = col("teal", 5) if 0.32 < t < 0.68 else col("teal", 4)
            elif lproj >= -0.25:
                c = col("teal", 3)
            else:
                c = col("teal", 2)
        px(img, bx, by, c)


def draw_cattail_head(img, x0, y0, y1):
    """Draws a 5px-wide thick cylindrical brown cattail head in 3/4 top-down view."""
    spike_x = x0 + 2
    px(img, spike_x, y0 - 2, col("wood", 1))
    px(img, spike_x, y0 - 1, col("wood", 2))

    # Rounded top outline
    hline(img, x0 + 1, x0 + 3, y0, col("wood", 0))

    # 3/4 visible top cap of cylinder (top-left lit)
    px(img, x0, y0 + 1, col("wood", 0))
    px(img, x0 + 1, y0 + 1, col("cha", 6))
    px(img, x0 + 2, y0 + 1, col("wood", 5))
    px(img, x0 + 3, y0 + 1, col("wood", 3))
    px(img, x0 + 4, y0 + 1, col("wood", 0))

    px(img, x0, y0 + 2, col("wood", 0))
    px(img, x0 + 1, y0 + 2, col("wood", 5))
    px(img, x0 + 2, y0 + 2, col("cha", 5))
    px(img, x0 + 3, y0 + 2, col("wood", 4))
    px(img, x0 + 4, y0 + 2, col("wood", 0))

    # Plush velvety brown body
    for y in range(y0 + 3, y1 - 1):
        px(img, x0, y, col("wood", 0))
        left_c = col("wood", 5) if (y - y0) % 3 != 0 else col("wood", 4)
        mid_c = col("wood", 4) if (y - y0) % 2 == 0 else col("wood", 3)
        px(img, x0 + 1, y, left_c)
        px(img, x0 + 2, y, mid_c)
        px(img, x0 + 3, y, col("wood", 2))
        px(img, x0 + 4, y, col("wood", 0))

    # Shaded lower cylindrical taper
    px(img, x0, y1 - 1, col("wood", 0))
    px(img, x0 + 1, y1 - 1, col("wood", 3))
    px(img, x0 + 2, y1 - 1, col("wood", 2))
    px(img, x0 + 3, y1 - 1, col("wood", 1))
    px(img, x0 + 4, y1 - 1, col("wood", 0))

    # Rounded bottom outline
    hline(img, x0 + 1, x0 + 3, y1, col("wood", 0))


def build_mud_crescent():
    """Computes pixel map of the low 3/4 crescent of wet ochre mud."""
    mud_bounds = {}
    for x in range(3, 29):
        dx = x - 15.5
        bump = 0.35 * math.sin(x * 0.85)
        cy = 26.2 - 0.023 * (dx * dx) + bump
        norm = abs(dx) / 13.2
        th = max(1.0, 2.85 * math.sqrt(max(0.12, 1.0 - norm * norm)))
        y_top = int(round(cy - th))
        y_bot = int(round(cy + th))
        mud_bounds[x] = (y_top, y_bot)
    return mud_bounds


def render_mud_crescent(img, mud_bounds, front_only=False):
    mud_set = set()
    for x, (yt, yb) in mud_bounds.items():
        for y in range(yt, yb + 1):
            mud_set.add((x, y))

    if not front_only:
        # Contact shadow under mud crescent
        for x, (_, yb) in mud_bounds.items():
            px(img, x, yb + 1, col("soil", 0))
            if 9 <= x <= 22:
                px(img, x, yb + 1, col("ink", 0))

    for (x, y) in sorted(mud_set):
        yt, yb = mud_bounds[x]
        if front_only:
            # Redraw only the front lip wrapping in front of rooted blades
            if 8 <= x <= 23 and y < yt + 2:
                continue
            if (x < 8 or x > 23) and y < yt + 1:
                continue

        is_edge = any(
            (nx, ny) not in mud_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            px(img, x, y, col("yellow", 0))
            continue

        span = max(1, yb - yt)
        rel_y = (y - yt) / span
        if rel_y < 0.38:
            c = col("yellow", 3) if x <= 21 else col("yellow", 2)
        elif rel_y < 0.68:
            c = col("yellow", 2) if (x + y) % 3 != 0 else col("floorwood", 3)
        else:
            c = col("yellow", 1) if x <= 22 else col("floorwood", 2)
        px(img, x, y, c)

    # Wet ochre specular moisture streaks & dark mud crevices
    wet_spots = [
        (6, 22, col("yellow", 4)), (7, 23, col("yellow", 5)),
        (11, 26, col("yellow", 4)), (12, 26, col("yellow", 5)), (13, 26, col("yellow", 4)),
        (19, 26, col("yellow", 4)), (20, 26, col("yellow", 4)),
        (25, 23, col("yellow", 3)),
    ]
    for wx, wy, wc in wet_spots:
        if (wx, wy) in mud_set:
            px(img, wx, wy, wc)
            if (wx, wy + 1) in mud_set and wy + 1 < mud_bounds[wx][1]:
                px(img, wx, wy + 1, col("yellow", 1))


def draw_camp_cattails():
    """32x32 three thick brown cattail heads above a fan of blue-green blades in wet ochre mud."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    mud_bounds = build_mud_crescent()
    render_mud_crescent(img, mud_bounds, front_only=False)

    # Back layer of blue-green fan blades
    draw_bezier_blade(img, (12, 24), (7, 18), (3, 12), 0.85, 0.35, layer="back")
    draw_bezier_blade(img, (14, 24), (12, 18), (12, 11), 0.75, 0.35, layer="back")
    draw_bezier_blade(img, (18, 24), (19, 18), (19, 12), 0.75, 0.35, layer="back")
    draw_bezier_blade(img, (20, 24), (25, 18), (28, 12), 0.85, 0.35, layer="back")

    # Sturdy vertical cattail stalks rising from clump center
    for sx, sy0, sy1, hi in ((8, 13, 24, 3), (15, 12, 25, 3), (22, 14, 24, 2)):
        vline(img, sx, sy0, sy1, col("teal", 0))
        vline(img, sx + 1, sy0, sy1, col("teal", hi))
        vline(img, sx + 2, sy0, sy1, col("teal", 0))

    # Mid & front fan of blue-green blades radiating across width
    draw_bezier_blade(img, (11, 24), (5, 19), (2, 16), 0.95, 0.38, layer="mid")
    draw_bezier_blade(img, (10, 25), (5, 21), (2, 21), 0.85, 0.35, layer="front")
    draw_bezier_blade(img, (21, 24), (26, 19), (29, 16), 0.95, 0.38, layer="mid")
    draw_bezier_blade(img, (21, 25), (26, 21), (29, 21), 0.85, 0.35, layer="mid")

    draw_bezier_blade(img, (13, 25), (9, 19), (5, 14), 0.95, 0.38, layer="front")
    draw_bezier_blade(img, (19, 25), (23, 19), (26, 14), 0.95, 0.38, layer="front")
    draw_bezier_blade(img, (15, 25), (12, 20), (8, 17), 0.90, 0.38, layer="front")
    draw_bezier_blade(img, (17, 25), (20, 20), (23, 17), 0.90, 0.38, layer="front")
    draw_bezier_blade(img, (16, 25), (15, 20), (16, 16), 0.90, 0.38, layer="front")

    # Three thick brown cattail heads rising cleanly above the blade fan
    draw_cattail_head(img, 7, 5, 13)    # Left head
    draw_cattail_head(img, 14, 3, 12)   # Tallest center head
    draw_cattail_head(img, 21, 6, 14)   # Right head

    # Front lip of wet ochre mud crescent wrapping around the rooted blade bases
    render_mud_crescent(img, mud_bounds, front_only=True)
    for rx in range(9, 23):
        yt = mud_bounds[rx][0]
        px(img, rx, yt + 1, col("yellow", 0))

    return img


def draw_camp_rain_cloak():
    """32x32 mustard oilcloth cloak over squat gray boulder, collapsed hood on top, two parted front folds."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Ground contact shadow under boulder and pooled cloak hems
    draw.ellipse([3, 25, 28, 29], fill=col("ink", 0))
    hline(img, 3, 10, 28, col("ink", 0))
    hline(img, 21, 28, 28, col("ink", 0))

    # Squat gray boulder base & faceted front face (ibushi ramp)
    boulder_poly = [
        (9, 7), (22, 7), (26, 11), (27, 19), (25, 25),
        (21, 27), (10, 27), (6, 25), (4, 19), (5, 11),
    ]
    draw.polygon(boulder_poly, fill=col("ibushi", 3), outline=col("ibushi", 0))

    # Detailed rock facets on the front boulder area revealed between the parted cloak folds (x=10..21, y=13..27)
    for y in range(13, 27):
        for x in range(10, 22):
            if y == 26 and (x <= 11 or x >= 20):
                px(img, x, y, col("ibushi", 0))
            elif y <= 15:
                px(img, x, y, col("ibushi", 1))
            elif x <= 16 and y <= 23 and (x + y) <= 37:
                # Top-left facing stone plane
                px(img, x, y, col("ibushi", 5))
            elif x <= 18 and y <= 24:
                px(img, x, y, col("ibushi", 4))
            else:
                px(img, x, y, col("ibushi", 3) if y < 25 else col("ibushi", 2))

    # Crisp stone highlights, diagonal rock fissure, and bottom stone rim
    hline(img, 13, 15, 18, col("ibushi", 6))
    hline(img, 12, 14, 19, col("ibushi", 6))
    px(img, 13, 18, col("ibushi", 7))
    px(img, 14, 18, col("ibushi", 7))

    # Rock fissure crack & shaded lower ledge
    for cx, cy in ((16, 17), (16, 18), (15, 19), (15, 20), (14, 21), (14, 22), (13, 23), (13, 24)):
        px(img, cx, cy, col("ibushi", 2))
        px(img, cx + 1, cy, col("ibushi", 3))
    hline(img, 11, 20, 26, col("ibushi", 1))
    hline(img, 11, 20, 27, col("ibushi", 0))

    # Build mask for the mustard oilcloth cloak spread over the boulder with two broad parted front folds
    cloak_pixels = set()
    left_part_edge = {}
    right_part_edge = {}

    for y in range(5, 29):
        if y < 12:
            t = (12 - y) / 7.0
            half_w = 12.8 * math.sqrt(max(0.08, 1.0 - (t * 0.88) ** 2))
            x_min = int(round(15.5 - half_w))
            x_max = int(round(15.5 + half_w))
        elif y <= 23:
            flare = (y - 12) * 0.14
            x_min = int(round(3.3 - flare))
            x_max = int(round(27.7 + flare))
        else:
            x_min, x_max = 2, 29

        # Parting opening below throat (y >= 13)
        if y >= 13:
            dy = y - 13
            lp = int(round(14.8 - 0.36 * dy))
            rp = int(round(16.2 + 0.36 * dy))
            left_part_edge[y] = lp
            right_part_edge[y] = rp
        else:
            lp, rp = 16, 15  # no gap above y=13

        for x in range(x_min, x_max + 1):
            if y >= 13 and lp < x < rp:
                continue
            # Scalloped double-pleat bottom hems on left & right wings
            if x <= 15:
                if x in (2, 10):
                    y_hem = 26
                elif x in (3, 4, 5):
                    y_hem = 27
                elif x == 6:
                    y_hem = 26
                else:
                    y_hem = 27 if y < 28 else 28
                    if x not in (7, 8, 9):
                        y_hem = 26
                    else:
                        y_hem = 28
            else:
                if x in (21, 29):
                    y_hem = 26
                elif x in (22, 23, 24):
                    y_hem = 28
                elif x == 25:
                    y_hem = 26
                elif x in (26, 27, 28):
                    y_hem = 27
                else:
                    y_hem = 26
            if y <= y_hem:
                cloak_pixels.add((x, y))

    # Cast shadow from parted cloak edges onto the exposed front boulder
    for y in range(13, 27):
        lp = left_part_edge[y]
        rp = right_part_edge[y]
        px(img, lp + 1, y, col("ibushi", 1))
        if y <= 17:
            px(img, lp + 2, y, col("ibushi", 2))
        px(img, rp - 1, y, col("ibushi", 2))

    # Shade cloak body & two broad diagonal front folds
    for (x, y) in sorted(cloak_pixels):
        is_outline = any(
            (nx, ny) not in cloak_pixels
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            px(img, x, y, col("yellow", 0))
            continue

        if y <= 12:
            # Top dome over boulder shoulders
            if x < 13:
                c = col("yellow", 4) if (x + y) <= 20 else col("yellow", 3)
            elif x <= 19:
                c = col("yellow", 3)
            else:
                c = col("yellow", 3) if y <= 9 and x <= 23 else col("yellow", 2)
                if x >= 25:
                    c = col("yellow", 1)
        elif x <= 15:
            # Left broad fold (two heavy diagonal pleats rolling down-left, lit from top-left)
            lp = left_part_edge[y]
            dist_from_lapel = lp - x  # 1..12
            if 1 <= dist_from_lapel <= 2:
                c = col("yellow", 4)  # thick bright front-left lapel roll
            elif dist_from_lapel == 3:
                c = col("yellow", 3)
            elif dist_from_lapel == 4:
                c = col("yellow", 1) if y >= 17 else col("yellow", 2)  # deep fold valley
            elif 5 <= dist_from_lapel <= 6:
                c = col("yellow", 4) if y <= 21 else col("yellow", 3)  # outer-left pleat ridge
            elif dist_from_lapel == 7:
                c = col("yellow", 3) if y <= 20 else col("yellow", 2)
            else:
                c = col("yellow", 2) if y <= 21 else col("yellow", 1)
        else:
            # Right broad fold (two heavy diagonal pleats rolling down-right, shaded right side)
            rp = right_part_edge[y]
            dist_from_lapel = x - rp  # 1..12
            if 1 <= dist_from_lapel <= 2:
                c = col("yellow", 3)  # upper-left facing bevel of right lapel
            elif dist_from_lapel == 3:
                c = col("yellow", 2)
            elif dist_from_lapel == 4:
                c = col("yellow", 1)  # deep fold trough between right pleats
            elif 5 <= dist_from_lapel <= 6:
                c = col("yellow", 2) if y <= 23 else col("yellow", 1)  # outer-right pleat ridge
            else:
                c = col("yellow", 1)

        px(img, x, y, c)

    # Waxy waterproof oilcloth specular highlights on top-left shoulder & left fold ridges
    oilcloth_glints = [
        (6, 9), (7, 8), (8, 8),
        (12, 16), (11, 17), (11, 18), (10, 20), (9, 22),
        (7, 17), (6, 18),
    ]
    for gx, gy in oilcloth_glints:
        if (gx, gy) in cloak_pixels:
            px(img, gx, gy, col("yellow", 5))
    for gx, gy in ((19, 17), (20, 18)):
        if (gx, gy) in cloak_pixels:
            px(img, gx, gy, col("yellow", 4))

    # Collapsed hood resting on the top plane of the boulder (x=9..21, y=4..12)
    # 1. Slumped hood crown & pointed tail folded toward upper-left
    hood_crown = [
        (12, 4), (18, 4), (20, 6), (20, 8),
        (10, 8), (9, 7), (10, 5),
    ]
    draw.polygon(hood_crown, fill=col("yellow", 3), outline=col("yellow", 0))
    hline(img, 11, 16, 5, col("yellow", 4))
    hline(img, 10, 15, 6, col("yellow", 4))
    px(img, 12, 5, col("yellow", 5))
    px(img, 13, 5, col("yellow", 5))
    px(img, 11, 6, col("yellow", 5))
    hline(img, 16, 19, 6, col("yellow", 3))
    hline(img, 17, 19, 7, col("yellow", 2))

    # Crease shadow separating collapsed crown from rolled cowl collar
    hline(img, 10, 13, 8, col("yellow", 0))
    hline(img, 11, 19, 7, col("yellow", 1))

    # 2. Rolled hood brim & collapsed dark cowl opening facing front
    draw.rectangle([11, 8, 20, 11], fill=col("yellow", 2), outline=col("yellow", 0))
    hline(img, 12, 16, 8, col("yellow", 4))
    hline(img, 17, 19, 8, col("yellow", 3))
    px(img, 12, 9, col("yellow", 4))
    px(img, 19, 9, col("yellow", 2))

    # Dark interior hollow of collapsed hood
    hline(img, 13, 18, 9, col("yellow", 1))
    hline(img, 14, 17, 10, col("yellow", 0))
    px(img, 13, 10, col("yellow", 1))
    px(img, 18, 10, col("yellow", 1))
    hline(img, 13, 18, 11, col("yellow", 0))

    # Throat clasp fastening the cloak just above the parting folds
    px(img, 15, 12, col("cream", 5))
    px(img, 16, 12, col("cedar", 3))
    px(img, 14, 12, col("yellow", 0))
    px(img, 17, 12, col("yellow", 0))

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pitch-pine-stump", (16, 16), draw_pitch_pine_stump()),
        ("fa-camp-cattails", (32, 32), draw_camp_cattails()),
        ("fa-camp-rain-cloak", (32, 32), draw_camp_rain_cloak()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()