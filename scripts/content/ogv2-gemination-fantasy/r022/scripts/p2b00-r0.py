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


PAL = {name: [hex_to_rgba(c) for c in colors] for name, colors in PALETTE_RAW.items()}
VALID_RGBS = {rgba[:3] for colors in PAL.values() for rgba in colors}


def pset(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def pget(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def draw_ellipse_filled(img, cx, cy, rx, ry, color):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                pset(img, x, y, color)


def draw_thick_segment(img, x0, y0, x1, y1, r, color):
    steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 2))
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        for dy in range(-int(r) - 1, int(r) + 2):
            for dx in range(-int(r) - 1, int(r) + 2):
                if dx * dx + dy * dy <= r * r:
                    pset(img, int(round(cx + dx)), int(round(cy + dy)), color)


def draw_beam(img, x0, y0, x1, y1, w, ramp, flip_light=False):
    """Draws a stout 3D wooden strut with ramp[0] outline and directional lighting."""
    dx = x1 - x0
    dy = y1 - y0
    length = max(1.0, math.hypot(dx, dy))
    nx = -dy / length
    ny = dx / length
    if ny > 0 or (ny == 0 and nx > 0):
        nx, ny = -nx, -ny

    min_x = max(0, int(min(x0, x1) - w - 2))
    max_x = min(img.width - 1, int(max(x0, x1) + w + 2))
    min_y = max(0, int(min(y0, y1) - w - 2))
    max_y = min(img.height - 1, int(max(y0, y1) + w + 2))

    ux, uy = dx / length, dy / length

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            px, py = x - x0, y - y0
            along = px * ux + py * uy
            perp = px * nx + py * ny
            if -0.8 <= along <= length + 0.8 and abs(perp) <= w:
                # Edge checks for outline
                if along < 0.3 or along > length - 0.3 or abs(perp) > w - 1.05:
                    pset(img, x, y, ramp[0])
                else:
                    t = perp / max(0.5, (w - 1.0))  # -1 to 1
                    if flip_light:
                        t = -t
                    if t < -0.35:
                        c = ramp[5]
                    elif t < 0.2:
                        c = ramp[4]
                    elif t < 0.65:
                        c = ramp[3]
                    else:
                        c = ramp[2]
                    pset(img, x, y, c)


def validate_sprite(img, name):
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")


# ==============================================================================
# SPRITE 1: fa-sawhorse-log (48x32)
# Two stout X-shaped trestles cradle a single bark-covered log, with its pale
# round end projecting past the near pair of splayed feet.
# ==============================================================================
def make_sawhorse_log():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadows under feet & log overhang
    draw_ellipse_filled(img, 14, 25, 11, 3, pavement[0])
    draw_ellipse_filled(img, 28, 28, 13, 3, pavement[0])
    draw_ellipse_filled(img, 13, 25, 8, 2, asphalt[0])
    draw_ellipse_filled(img, 27, 28, 10, 2, asphalt[0])
    draw_ellipse_filled(img, 38, 28, 6, 2, pavement[0])

    # 2. Far X-trestle (upper-left along log axis, centered around x=15)
    # Far-right leg (backmost) & Far-left leg
    draw_beam(img, 15, 13, 23, 23, 2.2, wood)
    draw_beam(img, 16, 13, 6, 25, 2.3, cedar)
    # Far trestle upper forks (visible behind/above log)
    draw_beam(img, 15, 13, 9, 6, 2.2, cedar)
    draw_beam(img, 14, 13, 21, 5, 2.2, cedar)

    # Low horizontal stretcher tie connecting far and near trestles (left side)
    draw_beam(img, 9, 21, 22, 25, 1.8, wood)
    # Right-side low stretcher tie
    draw_beam(img, 21, 20, 34, 24, 1.7, wood)

    # Near trestle BACK forks (drawn before the log so log sits INSIDE the V-cradle)
    # Back-right upper arm of near X-trestle
    draw_beam(img, 28, 17, 35, 9, 2.3, cedar)
    # Lower-right splayed leg of near X-trestle
    draw_beam(img, 27, 17, 37, 27, 2.4, cedar)

    # 3. Bark-covered cylindrical log running from upper-left (5,9) to front-right cut face (40,18)
    x_start, y_start = 6.0, 9.5
    x_end, y_end = 39.0, 18.0
    rx_end, ry_end = 4.6, 5.6
    steps = 80

    # First pass: solid darkwood[0] silhouette for log body
    for i in range(steps + 1):
        t = i / steps
        cx = x_start + (x_end - x_start) * t
        cy = y_start + (y_end - y_start) * t
        rx = 4.0 + 0.6 * t
        ry = 4.8 + 0.8 * t
        draw_ellipse_filled(img, cx, cy, rx, ry, darkwood[0])

    # Second pass: bark cylinder shading & longitudinal bark ridges (3/4 top-left lighting)
    rng = random.Random(4201)
    ridge_offsets = [-0.72, -0.42, -0.15, 0.18, 0.48, 0.76]
    for i in range(1, steps):
        t = i / steps
        cx = x_start + (x_end - x_start) * t
        cy = y_start + (y_end - y_start) * t
        rx = 4.0 + 0.6 * t
        ry = 4.8 + 0.8 * t

        for dy in range(-int(ry), int(ry) + 1):
            for dx in range(-int(rx), int(rx) + 1):
                px, py = int(round(cx + dx)), int(round(cy + dy))
                nx = dx / rx
                ny = dy / ry
                if nx * nx + ny * ny <= 0.78:
                    # Top plane vs front/bottom face on cylinder
                    # Furrow wave along log length for chunky bark texture
                    furrow = math.sin(i * 0.45 + ny * 7.5)
                    if ny < -0.45:
                        col = darkwood[5] if furrow > -0.2 else darkwood[4]
                    elif ny < -0.05:
                        col = darkwood[4] if furrow > 0.0 else darkwood[3]
                    elif ny < 0.38:
                        col = darkwood[3] if furrow > 0.1 else darkwood[2]
                    elif ny < 0.70:
                        col = darkwood[2] if furrow > 0.2 else darkwood[1]
                    else:
                        col = darkwood[1]
                    pset(img, px, py, col)

    # Extra crisp bark fissures & moss/knot flecks along the top-left lit bark plane
    for k in range(14):
        t = (k + 1) / 16.0
        bx = int(round(x_start + (x_end - x_start) * t))
        by = int(round(y_start + (y_end - y_start) * t))
        pset(img, bx, by - 3, wood[5])
        pset(img, bx + 1, by - 3, darkwood[5])
        if k % 3 == 0:
            pset(img, bx - 1, by, darkwood[1])
            pset(img, bx, by + 1, darkwood[1])
        if k == 6:
            # Small bark knot
            pset(img, bx, by - 1, darkwood[1])
            pset(img, bx + 1, by - 1, wood[4])

    # Clean rear rounded bark end cap at (6, 9.5)
    for dy in range(-5, 6):
        for dx in range(-4, 2):
            px, py = int(x_start + dx), int(y_start + dy)
            dist = (dx / 4.0) ** 2 + (dy / 4.8) ** 2
            if 0.72 < dist <= 1.05:
                pset(img, px, py, darkwood[0])

    # 4. Pale round cut end projecting past the near splayed feet at (40, 18.2)
    ecx, ecy = 40.2, 18.2
    erx, ery = 4.6, 5.8
    for y in range(int(ecy - ery - 1), int(ecy + ery + 2)):
        for x in range(int(ecx - erx - 1), int(ecx + erx + 2)):
            dx = (x - ecx) / erx
            dy = (y - ecy) / ery
            d = math.hypot(dx, dy)
            if d <= 1.05:
                if d > 0.84:
                    # Bark rim around cut face
                    pset(img, x, y, darkwood[0] if dy > 0 else darkwood[2])
                elif d > 0.70:
                    # Inner cambium border
                    pset(img, x, y, cedar[3] if (dx + dy) > 0.2 else cream[4])
                elif d > 0.48:
                    # Outer sapwood ring
                    pset(img, x, y, cream[4] if (dx + dy) > 0.3 else cream[5])
                elif d > 0.32:
                    # Growth ring line
                    pset(img, x, y, cream[2] if (dx + dy) > 0 else cream[3])
                elif d > 0.16:
                    # Inner heartwood pale ring
                    pset(img, x, y, cream[5] if (dx + dy) < 0.2 else cream[4])
                else:
                    # Pith center
                    pset(img, x, y, cedar[2])

    # Radial crack detail on cut end
    pset(img, 40, 18, cedar[2])
    pset(img, 41, 19, cream[2])
    pset(img, 39, 16, cream[6])
    pset(img, 38, 17, cream[6])

    # 5. Near X-trestle FRONT leg & fork (overlapping front of log to cradle it!)
    # Front-left splayed leg extending down to (19, 29) and up-left fork to (21, 9)
    # Wait: an X-trestle has two straight diagonal beams crossing at (28, 17)!
    # Beam A: top-left (21, 9) -> pivot (28, 17) -> bottom-right (36, 27)
    # Beam B: top-right (35, 9) -> pivot (28, 17) -> bottom-left (20, 29)
    # Notice: Beam A's upper half (21,9)->(28,17) is IN FRONT of the log!
    # And Beam B's lower half (28,17)->(20,29) is IN FRONT of the log!
    draw_beam(img, 21, 9, 28, 17, 2.4, cedar)
    draw_beam(img, 28, 17, 20, 29, 2.5, cedar)
    # Redraw lower half of Beam A in front of log bottom so near X-joint is complete and chunky:
    draw_beam(img, 28, 17, 36, 27, 2.4, cedar)
    # Re-overlap Beam B near the X intersection so one strut clearly crosses over the other
    draw_beam(img, 30, 14, 20, 29, 2.4, cedar)
    # Wait: (30,14) would overlap the log's front face slightly if too high; stop at (29, 16) right under log center!
    # Let's re-touch the projecting log section from x=31..44 so the log clearly projects PAST the near trestle!
    for i in range(int(steps * 0.72), steps):
        t = i / steps
        cx = x_start + (x_end - x_start) * t
        cy = y_start + (y_end - y_start) * t
        rx = 4.0 + 0.6 * t
        ry = 4.8 + 0.8 * t
        for dy in range(-int(ry), int(ry) + 1):
            for dx in range(-int(rx), int(rx) + 1):
                px, py = int(round(cx + dx)), int(round(cy + dy))
                nx = dx / rx
                ny = dy / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 > 0.78:
                        # Do not overwrite the pale cut face at x >= 36
                        if px < 37:
                            pset(img, px, py, darkwood[0])
                    else:
                        if px < 37:
                            furrow = math.sin(i * 0.45 + ny * 7.5)
                            if ny < -0.45:
                                col = darkwood[5] if furrow > -0.2 else darkwood[4]
                            elif ny < -0.05:
                                col = darkwood[4] if furrow > 0.0 else darkwood[3]
                            elif ny < 0.38:
                                col = darkwood[3] if furrow > 0.1 else darkwood[2]
                            elif ny < 0.70:
                                col = darkwood[2] if furrow > 0.2 else darkwood[1]
                            else:
                                col = darkwood[1]
                            pset(img, px, py, col)

    # Re-stamp the pale round cut end cleanly on top so it projects vividly past the splayed feet
    for y in range(int(ecy - ery - 1), int(ecy + ery + 2)):
        for x in range(int(ecx - erx - 1), int(ecx + erx + 2)):
            dx = (x - ecx) / erx
            dy = (y - ecy) / ery
            d = math.hypot(dx, dy)
            if d <= 1.05:
                if d > 0.84:
                    pset(img, x, y, darkwood[0] if dy > -0.2 else darkwood[2])
                elif d > 0.70:
                    pset(img, x, y, cedar[3] if (dx + dy) > 0.2 else cream[4])
                elif d > 0.48:
                    pset(img, x, y, cream[4] if (dx + dy) > 0.3 else cream[5])
                elif d > 0.32:
                    pset(img, x, y, cream[2] if (dx + dy) > 0 else cream[3])
                elif d > 0.16:
                    pset(img, x, y, cream[5] if (dx + dy) < 0.2 else cream[4])
                else:
                    pset(img, x, y, cedar[2])
    pset(img, 39, 16, cream[6])
    pset(img, 38, 17, cream[6])
    pset(img, 40, 15, cream[6])
    pset(img, 41, 20, cream[2])

    # Redraw front-left upper fork tip (21,9 -> 26,15) in front of the log so the log sits IN the X-cradle
    draw_beam(img, 21, 9, 26, 15, 2.3, cedar)

    # Iron bolt/pin at each X-trestle pivot
    # Far trestle bolt around (14, 15)
    pset(img, 14, 15, steel[0])
    pset(img, 13, 15, steel[4])
    # Near trestle bolt around (27, 19)
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            pset(img, 27 + dx, 19 + dy, steel[0])
    pset(img, 27, 19, steel[5])
    pset(img, 27, 20, steel[2])

    # Highlight top-facing bevels of the near and far wooden X-arms
    pset(img, 21, 8, cedar[6])
    pset(img, 22, 8, cedar[5])
    pset(img, 9, 5, cedar[5])
    pset(img, 21, 5, cedar[5])

    return img


# ==============================================================================
# SPRITE 2: fa-coiled-climbing-rope (32x16)
# A thick ochre climbing rope lies in three broad concentric loops, with a dark
# central opening and a chunky stopper knot protruding at the front.
# ==============================================================================
def make_coiled_rope():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # Ocher climbing rope ramp (darkest outline -> shadow -> mid-ochre -> lit ochre -> highlight)
    # Using yellow[0] (#4a3020), yellow[1] (#7a5420), yellow[2] (#aa8024),
    # yellow[3] (#d4ac38), yellow[4] (#ecd060), yellow[5] (#f8eca0)
    ochre = yellow

    # 1. Contact shadow beneath coil & protruding front knot
    draw_ellipse_filled(img, 16, 8.8, 14.0, 6.0, pavement[0])
    draw_ellipse_filled(img, 16, 13.5, 5.5, 2.0, asphalt[0])

    cx, cy = 15.5, 7.2
    aspect = 2.15  # 3/4 top-down foreshortening (broad width ~28px, height ~13px)

    # Three broad concentric rope loops around a dark central opening:
    # Inner opening radius (normalized in y-space): 0.0 .. 1.55
    # Loop 1 (inner): r in [1.55, 2.85]
    # Loop 2 (middle): r in [2.85, 4.15]
    # Loop 3 (outer): r in [4.15, 5.55]
    # Front face thickness adds +2px vertical depth on the front outer wall (y > cy)!

    # First draw the front vertical cylinder skirt (3/4 thickness of outer coil)
    for y in range(7, 15):
        for x in range(2, 30):
            dx = (x - cx) / aspect
            dy = (y - 1.8) - cy
            r = math.hypot(dx, dy)
            if r <= 5.65 and y >= cy + 1:
                if r > 5.05 or y == 14:
                    pset(img, x, y, ochre[0])
                else:
                    # Diagonal rope twist texture on front skirt
                    twist = (x + y) % 3
                    if dx < -2.0:
                        c = ochre[2] if twist != 0 else ochre[1]
                    elif dx < 2.0:
                        c = ochre[2] if twist == 1 else ochre[1]
                    else:
                        c = ochre[1] if twist != 0 else ochre[0]
                    pset(img, x, y, c)

    # Top plane of the 3 concentric loops + dark central opening
    loop_bounds = [
        (1.45, 2.80),  # Inner loop
        (2.80, 4.18),  # Middle loop
        (4.18, 5.65),  # Outer loop
    ]

    for y in range(1, 14):
        for x in range(1, 31):
            dx = (x - cx) / aspect
            dy = y - cy
            r = math.hypot(dx, dy)

            if r < 1.45:
                # Dark central opening (shows shadowy ground & inner wall shadow)
                if dy < -0.3:
                    # Inner back edge shadow of inner loop
                    pset(img, x, y, ochre[0])
                else:
                    pset(img, x, y, ink[0] if r < 0.95 else pavement[0])
            elif r <= 5.68:
                # Find which of the 3 concentric loops this pixel belongs to
                for idx, (r_in, r_out) in enumerate(loop_bounds):
                    if r_in <= r <= r_out:
                        t = (r - r_in) / (r_out - r_in)  # 0 at inner crease, 1 at outer crease
                        # Outer silhouette outline or deep groove between loops
                        if idx == 2 and t > 0.78:
                            pset(img, x, y, ochre[0])
                        elif idx == 0 and t < 0.20:
                            pset(img, x, y, ochre[0])
                        elif t < 0.16 or t > 0.86:
                            # Distinct dark crease separating the three concentric loops
                            # Soften top-left inner crease slightly vs deep shadow crease on bottom-right
                            angle_light = (-dx * 0.6 - dy * 0.8) / max(0.5, r)
                            pset(img, x, y, ochre[1] if angle_light > 0.25 else ochre[0])
                        else:
                            # Laid rope strand twist pattern radiating diagonally around loop
                            theta = math.atan2(dy, dx)
                            strand = math.sin(theta * 14.0 + idx * 2.1 + r * 1.4)
                            # Directional top-left light across the coil + local crown of the rope tube
                            crown = 1.0 - abs(t - 0.5) * 1.6
                            global_light = (-dx * 0.45 - dy * 0.75) / 5.5
                            lum = crown * 0.65 + global_light * 0.45 + strand * 0.22

                            if lum > 0.68:
                                col = ochre[4]
                            elif lum > 0.36:
                                col = ochre[3]
                            elif lum > 0.05:
                                col = ochre[2]
                            else:
                                col = ochre[1]

                            # Crisp specular twist flecks on top-left quadrant of each loop
                            if dx < -0.5 and dy < 0.5 and strand > 0.65 and 0.3 < t < 0.7:
                                col = ochre[5]
                            pset(img, x, y, col)
                        break

    # Reinforce dark central opening so it reads unmistakably at 1x (6x2 dark well)
    for hx in range(13, 19):
        pset(img, hx, 7, ink[0])
        if 14 <= hx <= 17:
            pset(img, hx, 6, ochre[0])
            pset(img, hx, 8, ochre[0])
    pset(img, 12, 7, ochre[0])
    pset(img, 19, 7, ochre[0])

    # 3. Chunky figure-eight / Ashley stopper knot protruding at the front-center (x=11..20, y=10..15)
    # Short rope neck emerging from under/front of outer loop at (13, 11) -> knot body at (14..20, 11..15)
    kx0, ky0 = 12, 10
    # Draw dark outline box/rounded blob for chunky stopper knot protruding forward to y=15
    knot_mask = [
        "  OOOOOO  ",
        " O344321O ",
        "O35434321O",
        "O23213421O",
        " O112211O ",
        "  OOOOOO  ",
    ]
    for row_i, row in enumerate(knot_mask):
        for col_i, ch in enumerate(row):
            if ch == ' ':
                continue
            px = 11 + col_i
            py = 10 + row_i
            if ch == 'O':
                pset(img, px, py, ochre[0])
            else:
                shade_idx = int(ch)
                pset(img, px, py, ochre[shade_idx])

    # Internal dark tuck crease inside the chunky stopper knot & whipped end tip
    pset(img, 15, 12, ochre[0])
    pset(img, 16, 13, ochre[1])
    # Short Bitter-end tail peeking right of stopper knot (x=20..22, y=12..14) with red/brick whipping band
    brick = PAL["brick"]
    pset(img, 20, 12, brick[1])
    pset(img, 20, 13, brick[3])
    pset(img, 21, 12, ochre[3])
    pset(img, 21, 13, ochre[2])
    pset(img, 22, 12, ochre[0])
    pset(img, 22, 13, ochre[0])
    pset(img, 21, 11, ochre[0])
    pset(img, 21, 14, ochre[0])

    return img


# ==============================================================================
# SPRITE 3: fa-camp-stool (32x32)
# A square brick-red canvas seat sags between two pale rails above chunky
# crossed oak legs with a round brass pivot facing forward.
# ==============================================================================
def make_camp_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    brick = PAL["brick"]
    aka = PAL["aka"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Contact shadow on ground connecting the four feet
    draw_ellipse_filled(img, 16, 27.5, 12.5, 3.2, pavement[0])
    draw_ellipse_filled(img, 16, 28.0, 9.5, 2.2, asphalt[0])

    # 3/4 Top-Down Geometry of Camp Stool:
    # Top plane (y = 3..13, ~38% of object's 27px height):
    #   Left pale rail runs front-to-back (slight perspective convergence):
    #     Back-left end: (7, 4) -> Front-left end: (4, 12)
    #   Right pale rail runs front-to-back:
    #     Back-right end: (24, 4) -> Front-right end: (27, 12)
    #   Square brick-red canvas seat stretches between left and right rails,
    #   sagging cleanly down in the middle (catenary curve dipping +3px at x=15.5)!
    #
    # Chunky crossed oak legs below (y = 11..29):
    #   Back pair of crossed oak legs (slightly narrower & darker behind):
    #     Back-Leg 1: (8, 6) -> (22, 25)
    #     Back-Leg 2: (23, 6) -> (9, 25)
    #   Low wooden stretcher dowels connecting front legs to back legs at bottom/top!
    #   Front pair of chunky crossed oak legs facing the viewer:
    #     Front-Leg A (top-right rail to bottom-left foot): (25, 12) -> (6, 28)
    #     Front-Leg B (top-left rail to bottom-right foot): (6, 12) -> (25, 28)
    #     Crossing center at (15.5, 20), capped with a gleaming round brass pivot facing forward!

    # 2. Draw BACK pair of crossed oak legs first (darkened oak = wood ramp shifted darker)
    back_oak = [wood[0], wood[0], wood[1], wood[2], wood[3], wood[4]]
    draw_beam(img, 9, 7, 22, 24, 2.1, back_oak)
    draw_beam(img, 22, 7, 9, 24, 2.1, back_oak)

    # Lower side stretchers connecting back feet to front feet (gives unmistakable 3D box depth)
    draw_beam(img, 9, 23, 6, 27, 1.8, wood)
    draw_beam(img, 22, 23, 25, 27, 1.8, wood)

    # 3. Draw FRONT pair of chunky crossed oak legs
    # Leg from top-right (25, 12) to bottom-left (6, 28) (behind at pivot)
    draw_beam(img, 25, 12, 6, 28, 2.6, wood)
    # Leg from top-left (6, 12) to bottom-right (25, 28) (in front at pivot)
    draw_beam(img, 6, 12, 25, 28, 2.6, wood)

    # Square off and ground the 4 oak feet with crisp wood[0] base outlines and wood grain
    for fx, fy in [(6, 28), (25, 28)]:
        for dx in range(-2, 3):
            pset(img, fx + dx, fy + 1, wood[0])
            pset(img, fx + dx, fy, wood[2] if dx > 0 else wood[3])
    # Subtle wood grain streaks along front oak legs
    for step in range(4, 13):
        gx1 = int(round(6 + step * 1.1))
        gy1 = int(round(12 + step * 0.95))
        pset(img, gx1, gy1, wood[5])
        gx2 = int(round(25 - step * 1.1))
        gy2 = int(round(12 + step * 0.95))
        if abs(gx2 - 16) > 3:
            pset(img, gx2, gy2 - 1, wood[5])

    # 4. Round brass pivot facing forward at the center of the crossed front legs (cx=15.5, cy=20.0)
    bcx, bcy = 15.5, 20.0
    for y in range(17, 24):
        for x in range(13, 19):
            dx = x - bcx
            dy = y - bcy
            d = math.hypot(dx, dy)
            if d <= 2.7:
                if d > 1.85:
                    pset(img, x, y, yellow[0])  # Dark brass outline
                else:
                    if dx < -0.2 and dy < -0.2:
                        pset(img, x, y, yellow[5])  # Specular brass glint
                    elif dx + dy < 0.4:
                        pset(img, x, y, yellow[4])  # Bright brass
                    elif dx + dy < 1.3:
                        pset(img, x, y, yellow[3])  # Mid brass
                    else:
                        pset(img, x, y, yellow[2])  # Shaded lower-right brass

    # 5. Square brick-red canvas seat sagging between the two pale side rails
    # Top plane occupies y = 3..15.
    # For each depth fraction v in [0..1] (0 = back edge, 1 = front edge):
    #   Left attachment x_L(v) = 7.5 - 3.0 * v, y_rail(v) = 4.0 + 7.5 * v
    #   Right attachment x_R(v) = 23.5 + 3.0 * v, y_rail(v) = 4.0 + 7.5 * v
    #   Across u in [0..1] (left to right):
    #     sag(u) = 3.2 * math.sin(math.pi * u)  -> dips smoothly in the middle!

    # First draw the front edge thickness / hem of the sagging canvas (2px thick folded canvas front apron)
    for ix in range(5, 27):
        u = (ix - 4.5) / 22.0
        u_clamped = max(0.0, min(1.0, u))
        sag = 3.2 * math.sin(math.pi * u_clamped)
        y_front = int(round(11.5 + sag))
        # Front hem thickness (y_front + 1, y_front + 2)
        pset(img, ix, y_front + 2, brick[0])
        # Folded front hem shaded darker than top surface, highlighted slightly on left curve
        hem_col = brick[2] if u_clamped < 0.45 else brick[1]
        pset(img, ix, y_front + 1, hem_col)

    # Fill the top plane of the sagging brick-red canvas
    for iv in range(0, 48):
        v = iv / 47.0
        xl = 7.5 - 3.0 * v
        xr = 23.5 + 3.0 * v
        y_base = 3.8 + 7.7 * v
        for iu in range(0, 64):
            u = iu / 63.0
            px = int(round(xl + (xr - xl) * u))
            sag = 3.2 * math.sin(math.pi * u)
            py = int(round(y_base + sag))

            if iv == 0:
                # Back edge outline of canvas
                pset(img, px, py, brick[0])
            elif iv == 47:
                # Stitch seam line just above front folded hem
                pset(img, px, py, brick[4] if (px % 2 == 0 and u < 0.65) else brick[2])
            else:
                # Top-left directional lighting across a concave sagging saddle!
                # Left inner slope faces away/down-right slightly (shaded),
                # Right inner slope faces UP-LEFT directly toward the top-left light source (brightest!),
                # Center trough has soft ambient bounce + weave texture.
                weave = ((px + py) % 2 == 0)
                if u < 0.16:
                    # Tucked down off the left pale rail -> cast shadow from left rail
                    col = brick[2] if weave else brick[1]
                elif u < 0.42:
                    # Left-center slope curving into the sag
                    col = brick[3] if weave else brick[2]
                elif u < 0.62:
                    # Bottom of sag & rising slope
                    col = brick[4] if weave else brick[3]
                elif u < 0.88:
                    # Right-side slope tilted directly toward top-left sun!
                    col = brick[5] if (weave and v < 0.75) else brick[4]
                else:
                    # Right edge curving up over right rail
                    col = brick[4] if weave else brick[3]

                # Back hem stitching line near v ~ 0.1
                if 3 <= iv <= 4 and px % 2 == 0:
                    col = brick[4]
                pset(img, px, py, col)

    # Reinforce clean brick[0] back edge and front hem underside outline
    for ix in range(8, 24):
        u = (ix - 7.5) / 16.0
        sag = 3.2 * math.sin(math.pi * max(0.0, min(1.0, u)))
        yb = int(round(3.8 + sag))
        pset(img, ix, yb - 1, brick[0])

    # 6. Two pale wooden side rails (cream/pale ash wood ramp: cream[0] outline, cream[2..6] body)
    # Left pale rail: back (7.5, 3.8) -> front (4.5, 12.0), wrapped on outer edge or exposed pale dowel
    # Description: "A square brick-red canvas seat sags between two pale rails"
    # Making the two side rails clearly visible pale wood cylinders with round pale end-caps facing forward!
    pale_rail = [cream[0], cream[1], cream[2], cream[3], cream[4], cream[5], cream[6]]

    def draw_pale_rail(x0, y0, x1, y1):
        steps_r = 32
        for i in range(steps_r + 1):
            t = i / steps_r
            cx_r = x0 + (x1 - x0) * t
            cy_r = y0 + (y1 - y0) * t
            rx_r = 2.0 + 0.3 * t
            ry_r = 2.1 + 0.3 * t
            for dy in range(-3, 4):
                for dx in range(-3, 4):
                    px, py = int(round(cx_r + dx)), int(round(cy_r + dy))
                    nx = dx / rx_r
                    ny = dy / ry_r
                    d2 = nx * nx + ny * ny
                    if d2 <= 1.05:
                        if d2 > 0.62 or i == 0:
                            pset(img, px, py, pale_rail[0])
                        else:
                            if ny < -0.25 or (nx < 0 and ny < 0.2):
                                pset(img, px, py, pale_rail[6])
                            elif ny < 0.25:
                                pset(img, px, py, pale_rail[5])
                            else:
                                pset(img, px, py, pale_rail[3])

        # Front circular pale dowel end-cap facing viewer at (x1, y1)
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                px, py = int(round(x1 + dx)), int(round(y1 + dy))
                d = math.hypot(dx / 2.3, dy / 2.4)
                if d <= 1.05:
                    if d > 0.68:
                        pset(img, px, py, pale_rail[0])
                    elif dx + dy < -0.3:
                        pset(img, px, py, pale_rail[6])
                    elif dx + dy < 0.8:
                        pset(img, px, py, pale_rail[4])
                    else:
                        pset(img, px, py, pale_rail[2])
        # Tiny brass/dark pin dot in center of front rail end-cap
        pset(img, int(round(x1)), int(round(y1)), pale_rail[2])

    draw_pale_rail(7.5, 4.0, 4.5, 12.0)
    draw_pale_rail(23.5, 4.0, 26.5, 12.0)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-sawhorse-log": (make_sawhorse_log(), (48, 32)),
        "fa-coiled-climbing-rope": (make_coiled_rope(), (32, 16)),
        "fa-camp-stool": (make_camp_stool(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Expected RGBA mode, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_sprite(img, sprite_id)
        img.save(out_dir / f"{sprite_id}.png", format="PNG")


if __name__ == "__main__":
    main()