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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(int(x1), int(x2) + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(int(y1), int(y2) + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(int(y1), int(y2) + 1):
        hline(img, x1, x2, y, col)


def line(img, x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def ellipse_fill(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.01, rx)
            dy = (y - cy) / max(0.01, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def validate_image(img, name):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: disallowed RGB {(r,g,b)} at ({x},{y})")


def draw_banana_leaf_fan():
    """
    fa-oasis-banana-leaf-fan: 32x48 px.
    A single broad banana-leaf fan tilts forward on a forked acacia stand,
    with a scalloped green outline above a wide sandstone foot.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    fol = PAL["foliage"]    # 7 shades dark->light
    wd = PAL["wood"]        # acacia wood stand
    st = PAL["cream"]       # warm sandstone ramp
    st_dark = PAL["stone"][0]
    sh_col = PAL["ink"][0]
    sh_col2 = PAL["pavement"][0]
    straw = PAL["straw"]    # rope lashing

    # 1. Contact shadow beneath wide sandstone foot
    ellipse_fill(img, 16, 44, 13, 2.6, sh_col2)
    ellipse_fill(img, 16, 44, 11, 1.8, sh_col)

    # 2. Wide sandstone foot (3/4 top-down: visible top plane + front bevel/face)
    # Foot sits around y=37..44, x=5..26 (width 22)
    # Bottom outline & front face (y=41..44)
    for y in range(37, 45):
        for x in range(5, 27):
            # Rounded octagonal / oval sandstone slab
            dx = abs(x - 15.5)
            if y == 37 and dx > 8.5:
                continue
            if y == 38 and dx > 9.5:
                continue
            if y in (39, 40, 41, 42) and dx > 10.5:
                continue
            if y == 43 and dx > 9.5:
                continue
            if y == 44 and dx > 8.0:
                continue

            # Determine top plane (y=37..40) vs front face (y=41..44)
            is_edge = (
                y == 37 or y == 44 or
                (y == 38 and dx > 8.5) or
                (y in (39, 40, 41, 42) and dx > 9.5) or
                (y == 43 and dx > 8.5)
            )
            if is_edge:
                put(img, x, y, st[0])
            elif y <= 40:
                # Top surface of sandstone foot (lit from top-left)
                if x < 12 and y <= 39:
                    put(img, x, y, st[5])
                elif x < 19:
                    put(img, x, y, st[4])
                else:
                    put(img, x, y, st[3])
            elif y == 41:
                # Top-front bevel highlight
                put(img, x, y, st[5] if x < 15 else st[3])
            else:
                # Front vertical carved stone face
                if x < 10:
                    put(img, x, y, st[3])
                elif x < 20:
                    put(img, x, y, st[2])
                else:
                    put(img, x, y, st[1])

    # Sandstone carved notch details & socket collar on top plane
    put(img, 11, 42, st[1])
    put(img, 11, 43, st[0])
    put(img, 20, 42, st[0])
    put(img, 20, 43, st[0])
    # Raised sandstone socket ring around stand base (x=13..18, y=36..39)
    rect(img, 13, 37, 18, 39, st[2])
    hline(img, 13, 18, 36, st[0])
    put(img, 12, 37, st[0])
    put(img, 19, 37, st[0])
    put(img, 12, 38, st[0])
    put(img, 19, 38, st[0])
    hline(img, 13, 18, 39, st[1])
    hline(img, 14, 16, 37, st[5])
    put(img, 17, 37, st[3])

    # 3. Forked acacia stand (central trunk y=31..37, forks out y=23..31 to hold fan ribs)
    # Central trunk (x=14..17, y=31..37)
    for y in range(31, 38):
        put(img, 14, y, wd[0])
        put(img, 15, y, wd[5] if y < 35 else wd[4])
        put(img, 16, y, wd[3])
        put(img, 17, y, wd[0])
    # Cast shadow of trunk onto sandstone top right
    put(img, 18, 38, st[1])
    put(img, 19, 38, st[2])
    put(img, 20, 39, st[2])

    # Y-Fork branches reaching up-left (to x=9, y=24) and up-right (to x=22, y=24)
    for step in range(8):
        y = 31 - step
        xl = 14 - int(step * 0.75)
        xr = 17 + int(step * 0.75)
        # Left branch (3px thick)
        put(img, xl - 1, y, wd[0])
        put(img, xl, y, wd[5])
        put(img, xl + 1, y, wd[3])
        put(img, xl + 2, y, wd[0])
        # Right branch (3px thick, shaded slightly darker)
        put(img, xr - 2, y, wd[0])
        put(img, xr - 1, y, wd[4])
        put(img, xr, y, wd[2])
        put(img, xr + 1, y, wd[0])

    # Crotch / inner V outline cleanup
    hline(img, 14, 17, 30, wd[4])
    put(img, 15, 29, wd[0])
    put(img, 16, 29, wd[0])

    # Horizontal acacia crossbar / brace between forks at y=28
    hline(img, 11, 20, 27, wd[0])
    hline(img, 11, 20, 28, wd[4])
    put(img, 18, 28, wd[2])
    put(img, 19, 28, wd[2])
    hline(img, 11, 20, 29, wd[0])

    # 4. Broad Banana-Leaf Fan tilting forward in 3/4 view (y=2..27, x=2..29)
    # Because it tilts forward toward the viewer in 3/4 top-down:
    # - The upper arch (y=3..14) is the broad top/upper plane catching direct top-left sun!
    # - The lower plane (y=15..26) curves downward into the stem base, showing depth and ribs.
    # - Scalloped green outline: distinct leaf lobes separated by V-notches around the perimeter!
    cx, cy = 15.5, 24.0
    leaf_mask = {}

    for y in range(2, 27):
        for x in range(2, 30):
            dx = (x - cx)
            dy = (cy - y)  # positive going up
            if dy < -2:
                continue
            # Polar coordinates for fan geometry
            # Stretch x slightly so it's a broad lush fan (rx ~ 13.5, ry ~ 21)
            nx = dx / 13.5
            ny = dy / 21.0
            r = math.hypot(nx, ny)
            angle = math.atan2(ny, nx)  # 0 (right) to pi (left), pi/2 straight up

            # Fan spans angle from ~0.08*pi to ~0.92*pi, tapering into petiole at bottom
            if dy >= 0:
                if angle < 0.06 * math.pi or angle > 0.94 * math.pi:
                    continue
                # Scalloped lobes! 7 distinct banana-leaf segments across the fan arc
                t = (angle - 0.06 * math.pi) / (0.88 * math.pi)
                lobes = 7.0
                # Smooth lobe bump + sharp cleft splits typical of banana leaf segments
                lobe_phase = abs(((t * lobes) % 1.0) - 0.5) * 2.0  # 0 at lobe center, 1 at cleft
                scallop = 1.02 - 0.13 * (lobe_phase ** 2.2)
                # Deepen 2 natural tropical banana-leaf splits slightly
                if abs(t - 0.285) < 0.028 or abs(t - 0.715) < 0.028:
                    scallop -= 0.11

                # Forward-tilted foreshortened top arch
                arch_boost = 1.0 + 0.06 * math.sin(angle)
                max_r = scallop * arch_boost
                if r <= max_r:
                    leaf_mask[(x, y)] = (r / max_r, angle, t, lobe_phase)
            else:
                # Base gather into stem wrap (y=25..26)
                if abs(dx) <= 3.2 - abs(dy) * 0.6:
                    leaf_mask[(x, y)] = (0.1, math.pi / 2, 0.5, 0.0)

    # Paint leaf interior using foliage ramp (7 shades: 0 darkest outline .. 6 bright highlight)
    for (x, y), (nr, angle, t, lobe_phase) in leaf_mask.items():
        # Check if outline pixel (4-neighbor outside leaf_mask)
        is_outline = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in leaf_mask:
                is_outline = True
                break

        if is_outline:
            put(img, x, y, fol[0])
            continue

        # 3/4 forward-tilt lighting:
        # Upper tilted crown (y <= 14) faces up toward light; left side (x < 16) brightest.
        # Lower curving belly (y > 15) faces forward/down, shaded deeper green.
        light = 0.0
        # Top-down tilt plane bonus (top 45% of leaf height)
        if y <= 13:
            light += 1.5
        elif y <= 17:
            light += 0.7

        # Top-left directional light
        light += (16.0 - x) * 0.09 + (16.0 - y) * 0.05

        # Subtle ridge volume on each scalloped banana-leaf segment
        ridge = (1.0 - lobe_phase) * 0.55
        # Slight shade in segment crease
        crease = -0.65 if lobe_phase > 0.84 and nr > 0.35 else 0.0

        val = 3.1 + light + ridge + crease
        idx = max(1, min(6, int(round(val))))
        put(img, x, y, fol[idx])

    # 5. Central banana-leaf midrib (spine) curving slightly forward from base (15,26) to top (15,4)
    for y in range(5, 26):
        # Slight 3/4 forward bow to the left-of-center to show forward tilt curve
        rib_x = 15 if y > 17 or y < 8 else 14
        put(img, rib_x, y, straw[4] if y < 15 else straw[3])
        put(img, rib_x + 1, y, fol[5] if y < 14 else fol[4])
        # Dark groove right of midrib for crisp 1x readability
        if (rib_x + 2, y) in leaf_mask and y > 7:
            put(img, rib_x + 2, y, fol[2])

    # Lateral banana-leaf veins radiating cleanly to scalloped lobes
    veins = [
        (15, 21, 6, 17),
        (15, 18, 5, 12),
        (14, 14, 7, 7),
        (14, 10, 11, 4),
        (16, 21, 25, 17),
        (16, 18, 26, 12),
        (15, 14, 24, 7),
        (15, 10, 20, 4),
    ]
    for x0, y0, x1, y1 in veins:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(1, steps):
            vx = int(round(x0 + (x1 - x0) * s / steps))
            vy = int(round(y0 + (y1 - y0) * s / steps))
            if (vx, vy) in leaf_mask:
                # Don't overwrite outer outline
                if all((vx + ox, vy + oy) in leaf_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    vcol = fol[6] if vx < 16 and vy < 15 else (fol[5] if vy < 17 else fol[4])
                    put(img, vx, vy, vcol)
                    # Subtle vein shadow underneath
                    if (vx, vy + 1) in leaf_mask and all((vx + ox, vy + 1 + oy) in leaf_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                        if vy > 11:
                            put(img, vx, vy + 1, fol[2] if vx > 16 else fol[3])

    # 6. Forked acacia tips & woven fiber bindings clasping the forward-tilted fan sides
    # Left fork clasp at (8..10, 22..25), right fork clasp at (21..23, 22..25), center stem wrap (14..17, 25..27)
    # Left clasp
    rect(img, 8, 22, 10, 24, wd[0])
    put(img, 9, 22, straw[4])
    put(img, 9, 23, straw[3])
    put(img, 10, 23, straw[2])
    # Right clasp
    rect(img, 21, 22, 23, 24, wd[0])
    put(img, 22, 22, straw[3])
    put(img, 22, 23, straw[2])
    put(img, 21, 23, straw[1])
    # Center petiole lashing onto crossbar (x=14..17, y=25..28)
    rect(img, 13, 25, 18, 27, straw[0])
    hline(img, 14, 17, 25, straw[4])
    hline(img, 14, 16, 26, straw[3])
    put(img, 17, 26, straw[2])
    hline(img, 14, 17, 27, straw[1])

    return img


def draw_caravan_cushion_chair():
    """
    fa-caravan-cushion-chair: 32x32 px.
    A low indigo folding chair rests on broad leather skids,
    with two triangular side straps holding its ochre back cushion upright.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ind = PAL["navy"]        # indigo fabric seat & folding sling (6 shades)
    och = PAL["yellow"]      # ochre back cushion (6 shades) + orange accents
    ora = PAL["orange"]      # rich warm ochre shadow tones
    lth = PAL["cha"]         # broad tanned leather skids & triangular straps (8 shades)
    wd = PAL["darkwood"]     # dark folding wood frame bars & dowels
    gold = PAL["straw"]      # brass rivets / stitching highlights
    sh1 = PAL["ink"][0]
    sh2 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under chair & skids (y=26..30)
    rect(img, 3, 28, 28, 29, sh2)
    hline(img, 5, 26, 30, sh2)
    rect(img, 5, 27, 26, 28, sh1)
    hline(img, 2, 8, 29, sh1)
    hline(img, 23, 29, 29, sh1)

    # 2. Broad Leather Skids resting flat on ground (3/4 top-down: visible flat top surface + front edge)
    # Left skid: x=2..9, y=22..29; Right skid: x=22..29, y=22..29
    # Slight front flare/curl on leather runner tips at y=26..29
    for side, (x0, x1) in enumerate([(2, 9), (22, 29)]):
        is_right = (side == 1)
        # Rear part of skid extending slightly behind chair (y=21..24)
        for y in range(21, 30):
            sx0, sx1 = x0, x1
            if y == 21:
                sx0, sx1 = x0 + 1, x1 - 1
            elif y == 29:
                sx0, sx1 = x0 + 1, x1 - 1

            for x in range(sx0, sx1 + 1):
                on_border = (
                    y in (21, 29) or x in (sx0, sx1) or
                    (y == 22 and x in (x0, x1)) or
                    (y == 28 and x in (x0, x1))
                )
                if on_border:
                    put(img, x, y, lth[0])
                elif y <= 26:
                    # Broad flat top plane of leather skid
                    if not is_right and x <= sx0 + 2:
                        put(img, x, y, lth[6])
                    elif x <= (sx0 + sx1) // 2:
                        put(img, x, y, lth[5] if not is_right else lth[4])
                    else:
                        put(img, x, y, lth[4] if not is_right else lth[3])
                elif y == 27:
                    # Upturned front lip highlight of broad leather skid
                    put(img, x, y, lth[6] if x < (sx0 + sx1) // 2 else lth[5])
                else:
                    # Front thickness of leather skid (y=28)
                    put(img, x, y, lth[3] if not is_right else lth[2])

        # Stitched edge detail & brass rivet on each broad leather skid
        put(img, x0 + 2, 26, gold[4])
        put(img, x1 - 2, 26, gold[3])
        vline(img, x0 + 1, 23, 26, lth[3])
        vline(img, x1 - 1, 23, 26, lth[2])

    # 3. Low Folding Wood X-Frame legs connecting seat down onto the broad leather skids
    # Front rail & crossed folding struts under seat (y=19..26)
    # Left folding X-leg (x=4..8, y=18..25)
    line(img, 5, 18, 8, 25, wd[3])
    line(img, 4, 18, 7, 25, wd[0])
    line(img, 8, 18, 5, 25, wd[4])
    line(img, 9, 18, 6, 25, wd[0])
    # Right folding X-leg (x=23..27, y=18..25)
    line(img, 23, 18, 26, 25, wd[2])
    line(img, 22, 18, 25, 25, wd[0])
    line(img, 26, 18, 23, 25, wd[3])
    line(img, 27, 18, 24, 25, wd[0])

    # Lower cross-stretcher bar between skids (x=8..23, y=24..25)
    hline(img, 8, 23, 24, wd[3])
    hline(img, 8, 23, 25, wd[0])

    # 4. Upright Ochre Back Cushion (y=3..15, x=6..25)
    # 3/4 view: clearly visible plump top edge plane (y=3..6) + rich tufted front face (y=7..15)
    for y in range(3, 16):
        for x in range(6, 26):
            # Rounded cushion corners
            if y == 3 and (x <= 7 or x >= 24):
                continue
            if y == 4 and (x == 6 or x == 25):
                continue
            if y == 15 and (x == 6 or x == 25):
                continue

            is_border = (
                y == 3 or y == 15 or x == 6 or x == 25 or
                (y == 4 and x in (7, 24))
            )
            if is_border:
                put(img, x, y, och[0])
            elif y <= 6:
                # Top plane of ochre back cushion (lit strongly from top-left)
                if x < 14 and y <= 5:
                    put(img, x, y, och[5])
                elif x < 20:
                    put(img, x, y, och[4])
                else:
                    put(img, x, y, och[3])
            elif y == 7:
                # Crown ridge between top plane and front cushion face
                put(img, x, y, och[5] if x < 17 else och[4])
            else:
                # Front upright face of ochre cushion with plump bolster shading
                dist_bottom = 15 - y
                if dist_bottom <= 1:
                    put(img, x, y, ora[2] if x > 15 else och[2])
                elif x < 11:
                    put(img, x, y, och[4])
                elif x < 19:
                    put(img, x, y, och[3])
                else:
                    put(img, x, y, ora[3] if y < 12 else ora[2])

    # Two caravan button tufts / woven diamond accents on the ochre back cushion
    for tx in (12, 19):
        put(img, tx, 10, och[1])
        put(img, tx, 9, och[2])
        put(img, tx - 1, 10, och[2])
        put(img, tx + 1, 11, och[5] if tx == 12 else och[4])
        put(img, tx, 11, och[4])

    # 5. Low Indigo Folding Seat Cushion / Sling (3/4 top-down: deep visible top plane y=14..20 + front apron y=21..24)
    # Seat spans x=5..26, y=14..24 -> 7px top plane + 4px front roll = unmistakable 3/4 view!
    for y in range(14, 25):
        for x in range(5, 27):
            # Slight perspective taper (narrower at back y=14..16, wider at front y=19..24)
            margin = 1 if y <= 16 else 0
            if x < 5 + margin or x > 26 - margin:
                continue
            if y == 24 and (x <= 5 or x >= 26):
                continue

            is_border = (
                y == 14 or y == 24 or
                x == 5 + margin or x == 26 - margin or
                (y == 17 and x in (5, 26))
            )
            if is_border:
                put(img, x, y, ind[0])
            elif y <= 19:
                # Broad top seat plane (indigo cloth with subtle central sit-dip)
                dip = (11 <= x <= 20 and 16 <= y <= 18)
                if y == 15:
                    # Cast shadow right under ochre back cushion
                    put(img, x, y, ind[1] if x > 14 else ind[2])
                elif dip:
                    put(img, x, y, ind[3] if x < 16 else ind[2])
                else:
                    if x < 12:
                        put(img, x, y, ind[4])
                    elif x < 21:
                        put(img, x, y, ind[3])
                    else:
                        put(img, x, y, ind[2])
            elif y == 20:
                # Front padded bolster highlight across indigo seat edge
                put(img, x, y, ind[5] if x < 14 else (ind[4] if x < 22 else ind[3]))
            else:
                # Front vertical face / hanging canvas apron of indigo seat (y=21..23)
                if y == 21:
                    put(img, x, y, ind[3] if x < 17 else ind[2])
                elif y == 22:
                    put(img, x, y, ind[2] if x < 16 else ind[1])
                else:
                    put(img, x, y, ind[1])

    # Woven caravan trim stripe along front apron of indigo seat (y=22)
    for x in range(7, 25, 2):
        put(img, x, 22, ind[4] if x < 18 else ind[3])

    # Wooden front dowel tips peeking out at sides of indigo seat roll (y=20..21)
    rect(img, 4, 20, 5, 21, wd[0])
    put(img, 4, 20, wd[5])
    rect(img, 26, 20, 27, 21, wd[0])
    put(img, 27, 20, wd[3])

    # 6. Two Triangular Leather Side Straps holding the ochre back cushion upright!
    # Left triangular side gusset/strap: vertices near top-back (6, 8), front-seat anchor (4, 19), back-seat corner (8, 17)
    # Right triangular side gusset/strap: vertices near top-back (25, 8), front-seat anchor (27, 19), back-seat corner (23, 17)
    # Drawn prominently on both sides with dark leather outline, warm leather fill, and brass rivet anchors!
    left_tri = {}
    for y in range(7, 20):
        t = (y - 7) / 12.0  # 0 at top (y=7), 1 at bottom (y=19)
        x_front = int(round(6 - 2.2 * t))   # angles forward from x=6 down to x=4
        x_back = int(round(7 + 2.2 * t))    # angles inward/back from x=7 down to x=9
        for x in range(x_front, x_back + 1):
            left_tri[(x, y)] = (x == x_front or x == x_back or y == 7 or y == 19)

    for (x, y), is_edge in left_tri.items():
        if is_edge:
            put(img, x, y, lth[0])
        else:
            # Lit left triangular leather strap
            if x <= 5:
                put(img, x, y, lth[6])
            elif y < 14:
                put(img, x, y, lth[5])
            else:
                put(img, x, y, lth[4])

    right_tri = {}
    for y in range(7, 20):
        t = (y - 7) / 12.0
        x_back = int(round(24 - 2.2 * t))   # angles inward from x=24 down to x=22
        x_front = int(round(25 + 2.2 * t))  # angles forward from x=25 down to x=27
        for x in range(x_back, x_front + 1):
            right_tri[(x, y)] = (x == x_front or x == x_back or y == 7 or y == 19)

    for (x, y), is_edge in right_tri.items():
        if is_edge:
            put(img, x, y, lth[0])
        else:
            # Shaded right triangular leather strap
            if x <= 24 and y < 15:
                put(img, x, y, lth[4])
            else:
                put(img, x, y, lth[3] if y < 16 else lth[2])

    # Brass rivets fastening the triangular straps at top cushion corners & lower seat frame
    put(img, 6, 9, gold[5])
    put(img, 5, 18, gold[4])
    put(img, 8, 18, gold[3])

    put(img, 25, 9, gold[4])
    put(img, 26, 18, gold[3])
    put(img, 23, 18, gold[2])

    return img


def draw_sandstone_cobra_statue():
    """
    fa-sandstone-cobra-statue: 32x48 px.
    A sandstone cobra statue rises from a single thick carved coil on a square base,
    its wide hood framing a narrow upright neck.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Warm desert sandstone ramp: cream + soil/earth/stone accents for deep carved crevices
    ss = PAL["cream"]        # 7 shades: 0=#5e4f5c .. 6=#faf3dc
    er = PAL["earth"]        # warm sandstone mid-shadows
    so = PAL["soil"]         # deep carved sandstone outlines (so[0]=#2a1a24, so[1]=#44282a)
    sh1 = PAL["ink"][0]
    sh2 = PAL["pavement"][0]

    OUT = so[0]              # richest dark sandstone outline (no #000000)
    DEEP = so[1]
    SHAD = ss[1]             # #857466
    MIDD = ss[2]             # #ab9a78
    MID = ss[3]              # #cdbd92
    LIT = ss[4]              # #e4d6a8
    HI = ss[5]               # #f2e8c4
    SPEC = ss[6]             # #faf3dc

    # 1. Ground contact shadow under square pedestal base (y=42..46)
    rect(img, 3, 44, 29, 45, sh2)
    hline(img, 5, 27, 46, sh2)
    rect(img, 4, 43, 28, 45, sh1)

    # 2. Square Sandstone Base in strict 3/4 top-down view (NOT isometric diamond!)
    # Top plane of square base: horizontal rectangle with slight perspective foreshortening:
    # Back edge y=34 (x=6..25), Front edge y=40 (x=4..27), Front vertical plinth face y=41..44 (x=4..27)
    for y in range(34, 45):
        if y <= 40:
            t = (y - 34) / 6.0
            x0 = int(round(6 - 2 * t))
            x1 = int(round(25 + 2 * t))
        else:
            x0, x1 = 4, 27

        for x in range(x0, x1 + 1):
            is_border = (
                y == 34 or y == 44 or x == x0 or x == x1
            )
            if is_border:
                put(img, x, y, OUT)
            elif y < 40:
                # Flat square top plane of pedestal
                if x < 12 and y < 38:
                    put(img, x, y, HI)
                elif x < 20:
                    put(img, x, y, LIT)
                else:
                    put(img, x, y, MID)
            elif y == 40:
                # Chamfered top-front edge highlight of square stone base
                put(img, x, y, SPEC if x < 13 else (HI if x < 22 else MID))
            else:
                # Front vertical face of square sandstone base (y=41..43)
                if y == 41:
                    put(img, x, y, MID if x < 17 else MIDD)
                elif y == 42:
                    # Recessed carved frieze band across front face
                    if 7 <= x <= 24 and x % 3 != 0:
                        put(img, x, y, SHAD if x > 15 else MIDD)
                    else:
                        put(img, x, y, MID if x < 16 else SHAD)
                else:
                    put(img, x, y, SHAD if x < 19 else DEEP)

    # Subtle weathered cracks on square base front & top
    put(img, 9, 41, SHAD)
    put(img, 10, 42, DEEP)
    put(img, 22, 43, OUT)
    # Shadow cast by coil onto right side of square base top plane
    rect(img, 22, 36, 25, 39, SHAD)
    rect(img, 20, 38, 24, 39, SHAD)

    # 3. Single Thick Carved Coil resting atop the square base (y=26..39, x=6..25)
    # A single massive torus-like serpent coil:
    # - Back half of the thick coil curves behind the rising neck (y=26..33)
    # - Front half of the thick coil wraps massively across the front (y=30..39), tapering to a carved tail tip on right
    coil_px = {}
    cx, cy = 15.5, 32.5
    for y in range(26, 40):
        for x in range(6, 26):
            # Outer ellipse of thick coil: rx=9.8, ry=6.2
            dx = (x - cx) / 9.8
            dy = (y - cy) / 6.2
            d_out = dx * dx + dy * dy
            # Inner hole of single coil (offset slightly up-back to show thick front tube):
            ihx = (x - 15.5) / 3.8
            ihy = (y - 30.8) / 1.9
            d_in = ihx * ihx + ihy * ihy
            if d_out <= 1.0 and d_in >= 0.85:
                coil_px[(x, y)] = (dx, dy, d_out, d_in)

    for (x, y), (dx, dy, d_out, d_in) in coil_px.items():
        # Check outer or inner outline
        is_outer_edge = any((x + ox, y + oy) not in coil_px for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer_edge:
            # Inner hollow crease uses DEEP/OUT so coil ring reads clearly
            put(img, x, y, OUT if y >= 37 or x in (6, 25) or y == 26 else DEEP)
            continue

        # Cylindrical tube shading on the single thick coil:
        # Front ring center line is around y=34.5; back ring center line around y=28.5
        if y >= 31:
            # Front thick half of the coil (highly visible!)
            tube_ny = (y - 34.5) / 4.2  # -1 at top of front tube, +1 at bottom resting on base
            light = -tube_ny * 1.6 + (15.5 - x) * 0.09
            if light > 1.2:
                col = SPEC if x < 13 else HI
            elif light > 0.45:
                col = HI if x < 17 else LIT
            elif light > -0.35:
                col = LIT if x < 17 else MID
            elif light > -1.0:
                col = MIDD
            else:
                col = SHAD
            put(img, x, y, col)
        else:
            # Back half of the single thick coil (partially shaded behind neck/hood)
            tube_ny = (y - 28.2) / 2.5
            if tube_ny < -0.1 and x < 16:
                put(img, x, y, HI)
            elif tube_ny < 0.3:
                put(img, x, y, LIT if x < 18 else MID)
            else:
                put(img, x, y, MIDD if x < 18 else SHAD)

    # Carved transverse scale ribs / segments across the thick front coil for unmistakable serpent texture
    for sx in (10, 13, 16, 19, 22):
        for sy in range(32, 38):
            if (sx, sy) in coil_px and sy < 38:
                cur = img.getpixel((sx, sy))
                if cur != OUT:
                    put(img, sx, sy, MIDD if sy < 35 else SHAD)
    # Tucked carved tail tip resting neatly at front-right of the single coil (x=21..25, y=35..38)
    put(img, 24, 36, MID)
    put(img, 25, 37, OUT)
    put(img, 23, 37, SHAD)

    # 4. Wide Carved Cobra Hood framing a Narrow Upright Neck (y=3..32)
    # Let's sculpt:
    # - Head crown at top (y=3..9, x=11..20): flat-topped carved serpent head in 3/4 top-down view, snout jutting forward!
    # - Wide Cobra Hood flaring dramatically outward (y=7..25, width up to x=4..27 -> 24px wide!)
    # - Narrow Upright Neck rising down the center from the coil (x=13..18, y=10..32) framed inside the wide hood wings!

    hood_px = {}
    for y in range(6, 30):
        # Hood width profile: flares out wide from head (y=6) to max width at y=13..16 (rx=11.5 -> x=4..27),
        # then tapers gracefully back into the rising stem at y=26..29
        if y < 14:
            t = (y - 6) / 8.0
            hw = 4.5 + 7.2 * math.sin(t * math.pi / 2.0)  # 4.5 -> 11.7
        elif y <= 17:
            hw = 11.7 - (y - 14) * 0.25                   # 11.7 -> 10.9
        else:
            t = (y - 17) / 12.0
            hw = 10.9 * (1.0 - t * 0.68)                  # tapers down into base of neck (hw ~ 3.5 at y=29)

        for x in range(3, 29):
            if abs(x - 15.5) <= hw:
                hood_px[(x, y)] = hw

    # Paint Wide Hood first (concave inner wings + thick carved outer rim catching top-left light)
    for (x, y), hw in hood_px.items():
        dx = x - 15.5
        adx = abs(dx)
        is_edge = any((x + ox, y + oy) not in hood_px for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and y < 29:
            put(img, x, y, OUT)
            continue

        # Outer thick bevelled rim of the wide sandstone hood (outer ~2.5 px on each wing)
        dist_from_rim = hw - adx
        if dist_from_rim <= 2.3:
            # Raised hood rim! Left wing & upper shoulder strongly lit
            if x < 15:
                put(img, x, y, SPEC if y < 14 else HI)
            else:
                put(img, x, y, LIT if y < 13 else (MID if y < 20 else MIDD))
        else:
            # Recessed inner hood flare framing the narrow upright neck (concave shadow pocket!)
            if x < 15:
                # Left inner recess receives partial angled light, darker right next to central neck
                put(img, x, y, MID if dist_from_rim > 4.2 else MIDD)
            else:
                # Right inner recess cast in deeper shadow by the central upright neck
                put(img, x, y, DEEP if adx < 5.0 else SHAD)

    # Carved decorative horizontal ribs / royal Egyptian-style hood striations inside both hood wings
    for y in range(11, 24, 3):
        hw = hood_px.get((15, y), 0)
        if hw > 6:
            # Left wing rib
            lx0 = int(round(15.5 - hw + 2.5))
            lx1 = 11
            if lx0 <= lx1:
                hline(img, lx0, lx1, y, SHAD)
                hline(img, lx0, lx1, y + 1, LIT)
            # Right wing rib
            rx0 = 20
            rx1 = int(round(15.5 + hw - 2.5))
            if rx0 <= rx1:
                hline(img, rx0, rx1, y, DEEP)
                hline(img, rx0, rx1, y + 1, MID)

    # 5. Narrow Upright Neck rising cleanly out of the coil center, framed by the wide hood!
    # Neck spans x=13..18 (6px total width including dark carved grooves at x=13 and x=18 -> 4px bright cylindrical column!)
    # From y=10 down to y=32 where it emerges seamlessly from the coil hollow
    for y in range(10, 33):
        # Deep carved framing grooves separating the narrow upright neck from the wide hood wings
        if y <= 26:
            put(img, 12, y, DEEP if y < 22 else SHAD)
            put(img, 19, y, OUT if y < 23 else DEEP)

        # Narrow cylindrical neck column (x=13..18)
        put(img, 13, y, SHAD if y < 26 else OUT)
        put(img, 14, y, HI if y < 24 else LIT)
        put(img, 15, y, LIT if y < 26 else MID)
        put(img, 16, y, MID)
        put(img, 17, y, MIDD if y < 25 else SHAD)
        put(img, 18, y, DEEP if y < 26 else OUT)

        # Carved horizontal ventral belly plates (scutes) up the narrow upright neck!
        if y % 2 == 1 and 11 <= y <= 30:
            put(img, 14, y, SPEC if y < 21 else HI)
            put(img, 15, y, HI if y < 23 else LIT)
            put(img, 16, y, LIT if y < 21 else MID)
        elif y % 2 == 0 and 12 <= y <= 30:
            # Subtle horizontal plate seam
            put(img, 14, y, MID)
            put(img, 15, y, MIDD)
            put(img, 16, y, SHAD)

    # Blend neck smoothly into the rising coil body at y=31..33
    hline(img, 14, 17, 32, MID)
    put(img, 13, 32, MIDD)
    put(img, 18, 32, SHAD)

    # 6. Carved Sandstone Cobra Head in 3/4 Top-Down View (y=2..10, x=10..21)
    # Top flat-angled cranial shield clearly visible at y=3..7, projecting forward over brow & fierce carved eyes at y=7..9!
    for y in range(2, 11):
        for x in range(10, 22):
            dx = abs(x - 15.5)
            if y == 2 and dx > 3.5:
                continue
            if y == 3 and dx > 4.5:
                continue
            if y in (4, 5, 6, 7) and dx > 5.5:
                continue
            if y == 8 and dx > 4.8:
                continue
            if y == 9 and dx > 3.8:
                continue
            if y == 10 and dx > 2.8:
                continue

            is_border = (
                y == 2 or
                (y == 3 and dx > 3.5) or
                (y in (4, 5, 6) and dx > 4.5) or
                (y == 7 and dx > 4.8) or
                (y == 8 and dx > 3.8) or
                (y == 10 and dx > 1.8)
            )
            if is_border and y <= 8:
                put(img, x, y, OUT)
            elif y <= 6:
                # Visible 3/4 top cranial plate of the cobra head!
                if x < 15 and y <= 5:
                    put(img, x, y, SPEC)
                elif x < 18:
                    put(img, x, y, HI)
                else:
                    put(img, x, y, LIT)
            elif y == 7:
                # Sharp supraorbital brow ridge overhanging the eyes & snout
                put(img, x, y, SPEC if x < 16 else HI)
            elif y in (8, 9):
                # Front snout / upper jaw face
                put(img, x, y, LIT if x < 16 else MID)
            else:
                # Under-chin shadow above narrow upright neck (y=10)
                put(img, x, y, DEEP)

    # Carved cranial scale suture lines on top of head shield
    put(img, 15, 4, MID)
    put(img, 16, 4, MID)
    put(img, 15, 5, LIT)

    # Fierce recessed stone eyes beneath overhanging brow ridge (y=8)
    put(img, 12, 8, OUT)
    put(img, 13, 8, DEEP)
    put(img, 18, 8, DEEP)
    put(img, 19, 8, OUT)

    # Nostril pits & carved mouth line / stone fangs hint on front snout (y=9..10)
    put(img, 14, 8, SHAD)
    put(img, 17, 8, SHAD)
    hline(img, 13, 18, 9, DEEP)
    put(img, 14, 10, HI)   # left carved stone fang tip
    put(img, 17, 10, MID)  # right carved stone fang tip

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-oasis-banana-leaf-fan": (32, 48, draw_banana_leaf_fan),
        "fa-caravan-cushion-chair": (32, 32, draw_caravan_cushion_chair),
        "fa-sandstone-cobra-statue": (32, 48, draw_sandstone_cobra_statue),
    }

    for sprite_id, (w, h, fn) in sprites.items():
        img = fn()
        if img.mode != "RGBA" or img.size != (w, h):
            raise ValueError(f"{sprite_id}: expected RGBA {(w, h)}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()