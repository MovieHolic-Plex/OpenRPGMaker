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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = set(c[:3] for ramp in PALETTE.values() for c in ramp)


def verify_sprite(img, expected_size, name):
    if img.size != expected_size:
        raise ValueError(f"{name}: size {img.size} != {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: non-palette color {(r, g, b)} at ({x},{y})")


def set_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    w, h = img.size
    px = img.load()
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px[x, y] = col


def draw_saddle_flask():
    """
    fa-saddle-flask: 32x32 px.
    Single round leather-covered green glass flask with ONE neck and a cork,
    lying flat in 3/4 top-down perspective, with an amber liquid window visible
    in the glass and a leather strap looped around it.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    ink = PALETTE["ink"]
    leather = PALETTE["wood"]       # dark leather casing
    strap_c = PALETTE["floorwood"]  # warmer tan strap
    glass_g = PALETTE["midori"]     # green glass
    amber = PALETTE["orange"]       # amber liquid inside glass
    cork_c = PALETTE["cedar"]       # natural cork
    brass = PALETTE["yellow"]       # buckle

    # 1. Soft opaque contact shadow on ground (offset down-right)
    fill_ellipse(img, 15.5, 22.5, 11.5, 6.8, ink[0])
    fill_ellipse(img, 24.5, 25.5, 5.5, 3.2, ink[0])  # strap loop shadow
    fill_ellipse(img, 15.0, 22.0, 10.2, 5.8, ink[1])

    # 2. Looped leather strap resting around/under right-bottom side of flask
    # Back loop behind flask top-right
    strap_pts_back = [
        (20, 9), (21, 8), (22, 8), (23, 8), (24, 9), (25, 10), (26, 11), (26, 12)
    ]
    for sx, sy in strap_pts_back:
        set_px(img, sx, sy, strap_c[0])
        set_px(img, sx, sy + 1, strap_c[2])
        set_px(img, sx + 1, sy, strap_c[0])

    # Front/right loop resting on table
    loop_outer = [
        (23, 18), (24, 18), (25, 19), (26, 19), (27, 20), (28, 21), (29, 22), (29, 23),
        (29, 24), (28, 25), (27, 26), (26, 27), (25, 27), (24, 27), (23, 27), (22, 27),
        (21, 26), (20, 26), (19, 25), (18, 25)
    ]
    for sx, sy in loop_outer:
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if abs(dx) + abs(dy) <= 1:
                    set_px(img, sx + dx, sy + dy, strap_c[0])
    for sx, sy in loop_outer:
        shade = strap_c[4] if sy < 23 else strap_c[2]
        if sx > 27:
            shade = strap_c[3]
        set_px(img, sx, sy, shade)
        if sy < 26:
            set_px(img, sx, sy - 1, strap_c[0] if sy < 19 else strap_c[4])
    # Re-outline outer border of strap cleanly
    for y in range(17, 29):
        for x in range(17, 31):
            if px[x, y][3] == 255 and px[x, y] in strap_c[1:]:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < 32 and 0 <= ny < 32) or px[nx, ny][3] == 0 or px[nx, ny] in ink:
                        # keep outline crisp on exterior
                        pass

    # Clean explicit strap loop ring on right-bottom
    for y in range(18, 29):
        for x in range(17, 31):
            # elliptical ring centered at (23.5, 23.2)
            dx = (x - 23.5) / 6.2
            dy = (y - 23.2) / 4.2
            d = dx * dx + dy * dy
            if 0.42 <= d <= 1.05:
                if d > 0.80 or d < 0.56:
                    px[x, y] = strap_c[0]
                else:
                    if y < 22 and x < 26:
                        px[x, y] = strap_c[4]
                    elif y < 25:
                        px[x, y] = strap_c[3]
                    else:
                        px[x, y] = strap_c[1]

    # 3. Flask main body (lying flat: plump circular/oval canteen in 3/4 view)
    # Center of body around (14.5, 17.0), rx=10.5, ry=8.5 (with 4px front thickness)
    cx, cy_top = 14.5, 15.2
    rx, ry_top = 10.2, 6.8
    front_depth = 4.2

    # Draw front/side thickness first (bottom half extruded downward)
    for y in range(8, 28):
        for x in range(3, 27):
            # Check if inside extruded cylinder/cushion silhouette
            dx = (x - cx) / rx
            if abs(dx) <= 1.0:
                y_span = ry_top * math.sqrt(max(0.0, 1.0 - dx * dx))
                y_min = cy_top - y_span
                y_max = cy_top + y_span + front_depth * math.sqrt(max(0.0, 1.0 - 0.35 * dx * dx))
                if y_min <= y <= y_max:
                    # Determine if border
                    is_border = (
                        y - y_min < 1.05
                        or y_max - y < 1.05
                        or abs(dx) > 0.91
                    )
                    if is_border:
                        px[x, y] = leather[0]
                    else:
                        # Top plane vs front curved wall
                        in_top = y <= (cy_top + y_span - 0.6)
                        if in_top:
                            # Light from top-left
                            light = -0.55 * dx - 0.65 * ((y - cy_top) / ry_top)
                            if light > 0.35:
                                px[x, y] = leather[5]
                            elif light > 0.0:
                                px[x, y] = leather[4]
                            elif light > -0.35:
                                px[x, y] = leather[3]
                            else:
                                px[x, y] = leather[2]
                        else:
                            # Front face showing depth & material thickness
                            if dx < -0.35:
                                px[x, y] = leather[3]
                            elif dx < 0.25:
                                px[x, y] = leather[2]
                            else:
                                px[x, y] = leather[1]

    # 4. Central/upper-left exposed green glass window + amber liquid inside
    # Leather covers the lower half & rim like a classic saddle canteen jacket,
    # leaving an oval cutout on the upper top plane + upper-left shoulder showing green glass & amber liquid
    w_cx, w_cy = 13.8, 14.2
    w_rx, w_ry = 6.2, 3.9
    for y in range(9, 20):
        for x in range(7, 21):
            dx = (x - w_cx) / w_rx
            dy = (y - w_cy) / w_ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.74:
                    # Stitched leather bezel rim around glass window
                    px[x, y] = leather[0] if dy < 0 else leather[1]
                else:
                    # Inside glass window: amber liquid visible in lower/middle belly, green glass above & specular
                    if y >= 14:
                        # Amber liquid glowing through green glass
                        if y == 14:
                            px[x, y] = amber[4] if x < 14 else amber[3]  # liquid meniscus line
                        elif x < 12:
                            px[x, y] = amber[3]
                        elif x < 16:
                            px[x, y] = amber[2]
                        else:
                            px[x, y] = amber[1]
                    else:
                        # Green glass upper dome
                        if x < 12 and y < 13:
                            px[x, y] = glass_g[6]
                        elif x < 15:
                            px[x, y] = glass_g[4]
                        else:
                            px[x, y] = glass_g[2]

    # Specular glint on glass dome (top-left)
    set_px(img, 10, 12, glass_g[7])
    set_px(img, 11, 12, glass_g[7])
    set_px(img, 10, 13, glass_g[6])

    # Leather stitching dots along leather jacket seam
    for sx, sy in [(7, 16), (9, 18), (12, 19), (15, 19), (18, 18), (20, 16)]:
        set_px(img, sx, sy, leather[6])

    # 5. Leather strap band wrapped diagonally across the flask body + brass buckle
    for x in range(6, 24):
        # Diagonal band from top-right (19, 9) to bottom-left (10, 24) or top-left to bottom-right
        # Let's wrap from top-left-ish (11, 9) across to right-front (21, 20) to connect cleanly to the right loop!
        pass
    # Connect strap band over flask from (13, 9) down-right to (22, 19) where loop emerges
    for t in range(0, 28):
        fx = 12.0 + t * 0.38
        fy = 8.8 + t * 0.42
        ix, iy = int(round(fx)), int(round(fy))
        for ox, oy in ((0, 0), (1, 0), (0, 1), (-1, 0)):
            tx, ty = ix + ox, iy + oy
            if 0 <= tx < 32 and 0 <= ty < 32:
                # Only draw on flask surface
                dx = (tx - cx) / rx
                if abs(dx) <= 0.98:
                    if ox == -1 or oy == 1:
                        px[tx, ty] = strap_c[0]
                    elif ty < 15:
                        px[tx, ty] = strap_c[4]
                    else:
                        px[tx, ty] = strap_c[3]
    # Outline strap edges cleanly on flask
    for t in range(0, 26):
        fx = 12.0 + t * 0.38
        fy = 8.8 + t * 0.42
        ix, iy = int(round(fx)), int(round(fy))
        set_px(img, ix - 1, iy + 1, strap_c[0])
        set_px(img, ix + 2, iy, strap_c[0])

    # Small brass buckle on the strap at (18, 15)
    for bx in range(17, 21):
        for by in range(14, 18):
            if bx in (17, 20) or by in (14, 17):
                set_px(img, bx, by, brass[1])
            else:
                set_px(img, bx, by, strap_c[2])
    set_px(img, 17, 14, brass[4])
    set_px(img, 18, 14, brass[5])
    set_px(img, 17, 15, brass[4])
    set_px(img, 18, 16, brass[3])

    # 6. ONE green glass neck + cork projecting from the upper-left end of the lying flask
    # Positioned at upper-left (around x=4..10, y=5..12), angled slightly up-left in 3/4 view
    # Green glass neck collar where it exits leather body
    neck_pixels = [
        # (x, y, shade_idx)
        (6, 9, 0), (7, 8, 0), (8, 8, 0), (9, 9, 0),
        (6, 10, 0), (7, 9, 5), (8, 9, 4), (9, 10, 2), (10, 10, 0),
        (5, 10, 0), (6, 11, 4), (7, 10, 6), (8, 10, 4), (9, 11, 2), (10, 11, 0),
        (5, 11, 0), (6, 12, 3), (7, 11, 5), (8, 11, 3), (9, 12, 1), (10, 12, 0),
        (6, 13, 0), (7, 12, 2), (8, 12, 2), (9, 13, 0),
        # Flared glass lip rim around cork
        (4, 7, 0), (5, 6, 0), (6, 6, 0), (7, 6, 0), (8, 7, 0),
        (4, 8, 0), (5, 7, 6), (6, 7, 7), (7, 7, 5), (8, 8, 2), (9, 8, 0),
        (4, 9, 0), (5, 8, 5), (6, 8, 5), (7, 8, 3), (8, 9, 1),
        (5, 9, 3), (6, 9, 3),
    ]
    for nx, ny, si in neck_pixels:
        set_px(img, nx, ny, glass_g[si])

    # Cork stopper sticking out of the single glass neck (top-left: x=2..6, y=4..8)
    cork_pixels = [
        (3, 4, 0), (4, 4, 0), (5, 4, 0),
        (2, 5, 0), (3, 5, 5), (4, 5, 6), (5, 5, 4), (6, 5, 0),
        (2, 6, 0), (3, 6, 5), (4, 6, 4), (5, 6, 3), (6, 6, 1), (7, 6, 0),
        (2, 7, 0), (3, 7, 3), (4, 7, 3), (5, 7, 2), (6, 7, 0),
        (3, 8, 0), (4, 8, 1), (5, 8, 0),
    ]
    for cx_p, cy_p, si in cork_pixels:
        set_px(img, cx_p, cy_p, cork_c[si])

    return img


def draw_single_root_stick(img, x0, x1, y_top, height, bark_ramp, cut_ramp, seed_offset=0):
    """
    Draws one horizontal dry brown licorice root stick in 3/4 top-down view:
    - Pale yellow fibrous oval cut end on the left (x0..x0+3)
    - Bark-textured cylindrical stick body from x0+2 to x1, with轻微 natural crook
    - Top plane lit, bottom side shaded, material-matched dark outline.
    """
    rng = random.Random(100 + seed_offset)
    px = img.load()
    w, h = img.size

    # Slight organic wave along length
    for x in range(x0 + 2, x1 + 1):
        wave = int(round(0.6 * math.sin((x + seed_offset * 3) * 0.35)))
        yt = y_top + wave
        yb = yt + height - 1

        for y in range(yt, yb + 1):
            if not (0 <= x < w and 0 <= y < h):
                continue
            if y == yt or y == yb or x == x1:
                px[x, y] = bark_ramp[0]
            else:
                rel = (y - yt) / max(1, height - 1)
                # Bark longitudinal ridges + knots
                grain = rng.choice([-1, 0, 0, 0, 1])
                if rel < 0.38:
                    idx = min(len(bark_ramp) - 1, max(1, 4 + grain))
                elif rel < 0.72:
                    idx = min(len(bark_ramp) - 1, max(1, 3 + (1 if grain > 0 else 0)))
                else:
                    idx = 1 if grain <= 0 else 2
                # Right tip rounding
                if x == x1 - 1:
                    idx = max(1, idx - 1)
                px[x, y] = bark_ramp[idx]

    # Cut fibrous pale-yellow end cap facing forward-left (3/4 view oval at x0..x0+3)
    wave0 = int(round(0.6 * math.sin((x0 + 2 + seed_offset * 3) * 0.35)))
    yt0 = y_top + wave0
    yb0 = yt0 + height - 1
    ymid = 0.5 * (yt0 + yb0)
    ry = max(1.5, 0.5 * (height - 1))
    rx = 2.1

    for y in range(yt0 - 1, yb0 + 2):
        for x in range(x0 - 1, x0 + 4):
            if not (0 <= x < w and 0 <= y < h):
                continue
            dx = (x - (x0 + 1.2)) / rx
            dy = (y - ymid) / (ry + 0.35)
            d = dx * dx + dy * dy
            if d <= 1.15:
                if d > 0.72:
                    # Bark outer ring around the cut face
                    px[x, y] = bark_ramp[0] if (x <= x0 or y >= yb0) else bark_ramp[2]
                else:
                    # Fibrous pale-yellow interior with pith center dot
                    if abs(dx) < 0.28 and abs(dy) < 0.28:
                        px[x, y] = cut_ramp[2]  # darker fibrous core/pith
                    elif dx + dy < -0.15:
                        px[x, y] = cut_ramp[5]  # bright pale yellow highlight
                    elif dy < 0.2:
                        px[x, y] = cut_ramp[4]
                    else:
                        px[x, y] = cut_ramp[3]


def draw_licorice_root_stack():
    """
    fa-licorice-root-stack: strictly 32x16 px per sprite ID contract.
    Neat horizontal stack/pyramid of dry brown licorice root sticks tied in the middle
    with twine, lying horizontally in 3/4 top-down perspective, with pale yellow
    fibrous cut ends clearly visible on the left-front end.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    ink = PALETTE["ink"]
    bark = PALETTE["wood"]       # rich dry brown root bark (7 shades)
    bark_alt = PALETTE["cha"]    # warm variation for adjacent sticks so sticks separate clearly
    cut_c = PALETTE["cream"]     # pale yellow fibrous interior
    cut_y = PALETTE["yellow"]    # warm yellow pith accents
    twine = PALETTE["straw"]     # natural hemp/twine tie in middle

    # Mix fibrous cut ramp (dark to pale yellow)
    fibrous = [bark[0], cut_y[1], cut_y[2], cut_y[4], cut_c[4], cut_c[6]]

    # 1. Ground contact shadow beneath horizontal bundle (x=2..30, y=12..15)
    for y in range(11, 16):
        for x in range(2, 31):
            dx = (x - 16.5) / 14.2
            dy = (y - 13.0) / 2.4
            if dx * dx + dy * dy <= 1.0:
                px[x, y] = ink[0] if y >= 14 else ink[1]

    # 2. Back row of sticks (top plane depth in 3/4 view, higher on Y)
    draw_single_root_stick(img, 4, 28, 1, 4, bark_alt[:7], fibrous, seed_offset=1)
    draw_single_root_stick(img, 3, 29, 3, 4, bark, fibrous, seed_offset=2)

    # 3. Middle tier sticks (overlapping neatly, creating clear stacked silhouette)
    draw_single_root_stick(img, 2, 29, 5, 5, bark_alt[:7], fibrous, seed_offset=3)
    draw_single_root_stick(img, 5, 30, 6, 4, bark, fibrous, seed_offset=4)

    # 4. Front/bottom row of sticks resting on ground (y=8..13)
    draw_single_root_stick(img, 2, 28, 8, 5, bark, fibrous, seed_offset=5)
    draw_single_root_stick(img, 4, 29, 10, 5, bark_alt[:7], fibrous, seed_offset=6)

    # 5. Upper-center crown stick sitting atop the bundle so 3/4 top plane reads unmistakably
    draw_single_root_stick(img, 4, 27, 4, 5, bark, fibrous, seed_offset=7)

    # Accentuate individual cut-end faces on the left so every stick in the stack pops at 1x
    cut_centers = [
        (4, 3),   # back-top stick
        (3, 6),   # mid-left stick
        (5, 6),   # top-crown stick
        (3, 10),  # front-bottom-left stick
        (5, 12),  # front-lowest stick
    ]
    for cx, cy in cut_centers:
        # Outer dark bark outline around circular/oval cut end
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                dist = dx * dx + dy * dy
                if dist <= 4:
                    tx, ty = cx + dx, cy + dy
                    if 0 <= tx < 32 and 0 <= ty < 16:
                        if dist >= 3:
                            px[tx, ty] = bark[0]
                        elif dx == 0 and dy == 0:
                            px[tx, ty] = cut_y[3]  # golden fibrous pith dot
                        elif dx <= 0 and dy <= 0:
                            px[tx, ty] = cut_c[6]  # bright pale-yellow highlight
                        elif dy <= 0:
                            px[tx, ty] = cut_y[5]  # pale yellow fiber
                        else:
                            px[tx, ty] = cut_c[3]  # shaded lower fiber

    # Add subtle horizontal bark highlights along top edges of visible sticks
    for x in range(8, 26):
        if x not in (14, 15, 16, 17, 18):
            if px[x, 2][3] == 255 and px[x, 2] != bark[0]:
                px[x, 2] = bark_alt[5]
            if px[x, 5][3] == 255 and px[x, 5] != bark[0]:
                px[x, 5] = bark[6] if x % 3 != 0 else bark[5]
            if px[x, 9][3] == 255 and px[x, 9] != bark[0]:
                px[x, 9] = bark[5]
            if px[x, 11][3] == 255 and px[x, 11] != bark[0]:
                px[x, 11] = bark_alt[4]

    # 6. Twine binding tied snugly around the middle of the stack (x=14..18)
    # Curves slightly right to follow the rounded 3/4 cross-section of the bundle
    for y in range(1, 15):
        # Curve offset: slightly left at top/bottom, slightly right across front belly
        curve = 1 if 5 <= y <= 11 else 0
        tx_left = 14 + curve
        tx_right = 17 + curve

        # Only wrap where bundle exists (y=1..14)
        if 1 <= y <= 14:
            set_px(img, tx_left - 1, y, twine[0])
            set_px(img, tx_right + 1, y, twine[0])
            for tx in range(tx_left, tx_right + 1):
                if y == 1 or y == 14:
                    set_px(img, tx, y, twine[0])
                else:
                    # Twisted 2-strand twine texture + top-left lighting
                    strand = (tx + y) % 2
                    if y <= 4:
                        col = twine[5] if strand == 0 else twine[4]
                    elif y <= 9:
                        col = twine[4] if strand == 0 else twine[3]
                    elif y <= 12:
                        col = twine[3] if strand == 0 else twine[2]
                    else:
                        col = twine[1]
                    set_px(img, tx, y, col)

    # Tied twine knot + two short loose ends on upper-front face (around x=16, y=6..10)
    set_px(img, 15, 6, twine[0])
    set_px(img, 16, 6, twine[5])
    set_px(img, 17, 6, twine[5])
    set_px(img, 18, 6, twine[0])
    set_px(img, 16, 7, twine[4])
    set_px(img, 17, 7, twine[2])
    # Short dangling twine tails
    set_px(img, 15, 8, twine[4])
    set_px(img, 14, 9, twine[3])
    set_px(img, 14, 10, twine[0])
    set_px(img, 18, 8, twine[3])
    set_px(img, 19, 9, twine[2])
    set_px(img, 19, 10, twine[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-saddle-flask", (32, 32), draw_saddle_flask()),
        ("fa-licorice-root-stack", (32, 16), draw_licorice_root_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()