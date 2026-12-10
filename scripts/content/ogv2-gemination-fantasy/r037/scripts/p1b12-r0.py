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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def ellipse_fill(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def outline_mask(img, mask, out_col):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if (x, y) in mask:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if (nx, ny) not in mask:
                        put(img, x, y, out_col)
                        break


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x},{y}) not in palette")


def draw_stag_statue():
    # 32x48 px: Limestone stag statue standing sideways on a rectangular plinth,
    # turning its head back so two thick forked antlers rise above the unbroken line of its back.
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    st = PAL["stone"]       # limestone warm stone [0..6]
    cn = PAL["concrete"]    # plinth cool limestone [0..6]
    ms = PAL["moss"]        # subtle temple moss accents [0..5]
    ink = PAL["ink"]        # opaque contact shadow

    # 1. Soft opaque contact shadow on ground under plinth
    ellipse_fill(img, 15.5, 45.2, 14.5, 2.2, ink[0])
    hline(img, 3, 28, 46, ink[1])
    hline(img, 5, 26, 47, ink[0])

    # 2. Rectangular 3/4 top-down plinth (top plane y=32..37, front face y=38..45)
    # Bottom molding base
    rect(img, 2, 43, 29, 45, cn[0])
    rect(img, 3, 43, 28, 44, cn[2])
    hline(img, 3, 27, 43, cn[3])
    vline(img, 28, 43, 44, cn[1])

    # Main plinth block front face (y=38..42)
    rect(img, 3, 38, 28, 42, cn[0])
    rect(img, 4, 38, 27, 41, cn[2])
    # Recessed carved panel on plinth front
    rect(img, 6, 39, 25, 41, cn[1])
    hline(img, 7, 24, 40, cn[2])
    hline(img, 6, 25, 38, cn[3])
    vline(img, 4, 38, 41, cn[3])
    vline(img, 27, 38, 41, cn[1])

    # Plinth top plane (3/4 top-down clearly visible surface: y=32..37, 6px tall vs 8px front)
    rect(img, 3, 32, 28, 37, cn[0])
    rect(img, 4, 33, 27, 36, cn[4])
    hline(img, 4, 26, 33, cn[5])
    hline(img, 4, 20, 34, cn[5])
    hline(img, 4, 27, 37, cn[6])  # bright top-front lip highlight
    put(img, 3, 37, cn[0])
    put(img, 28, 37, cn[0])
    vline(img, 27, 33, 36, cn[3])

    # Contact shadows of hooves on plinth top plane
    for hx in (7, 10, 21, 24):
        hline(img, hx - 1, hx + 2, 35, cn[2])
        hline(img, hx, hx + 1, 36, cn[1])

    # Small weathered moss patches on plinth corner
    put(img, 4, 41, ms[1])
    put(img, 5, 41, ms[2])
    put(img, 5, 42, ms[1])
    put(img, 26, 36, ms[2])

    # 3. Build Stag Statue mask & shading
    # Stag faces LEFT (chest at x=6..10, rump at x=21..26), head turned BACK (facing right, x=9..18, y=12..18)
    # Unbroken horizontal/arched line of its back at y=19..20 from x=10 to x=25.
    # Two thick forked antlers rise clearly ABOVE the back line (y=2..16 across x=11..28).

    stag = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stag)

    # Far legs (slightly darker, shifted 2-3px right/up)
    # Far front leg
    sd.polygon([(10, 25), (12, 25), (11, 34), (9, 34)], fill=st[2])
    # Far hind leg
    sd.polygon([(22, 24), (25, 24), (25, 34), (23, 34)], fill=st[2])

    # Near legs
    # Near front leg
    sd.polygon([(6, 25), (9, 25), (9, 35), (6, 35)], fill=st[4])
    # Near hind leg (haunch tapering to hoof)
    sd.polygon([(19, 23), (24, 23), (22, 30), (22, 35), (19, 35), (19, 29)], fill=st[4])

    # Main torso + unbroken back + chest + short tail
    # Top plane of back visible in 3/4 view (y=19..21), side barrel (y=21..26)
    sd.polygon([
        (6, 21),   # chest front
        (8, 18),   # base of neck
        (11, 19),  # withers
        (24, 19),  # unbroken line of back to croup
        (26, 21),  # tail root
        (27, 23),  # short sculpted tail tip
        (25, 25),  # lower rump
        (20, 26),  # flank
        (10, 26),  # brisket
        (6, 24),   # lower chest
    ], fill=st[4])

    # Neck rising on left (x=6..11, y=13..21), twisting backward
    sd.polygon([
        (6, 21),
        (5, 16),
        (7, 12),
        (11, 12),
        (12, 18),
        (10, 21),
    ], fill=st[4])

    # Head turned back to the right (crown at x=8..12, snout pointing right to x=17, y=12..17)
    sd.polygon([
        (8, 12),   # poll / crown
        (13, 12),  # forehead facing right-down
        (17, 14),  # nose bridge
        (17, 16),  # muzzle tip
        (13, 17),  # jaw
        (9, 16),   # cheek / throat twist
    ], fill=st[5])

    # Sculpted ears swept left/out from poll
    sd.polygon([(6, 11), (8, 11), (8, 13), (5, 12)], fill=st[4])
    sd.polygon([(8, 10), (10, 10), (10, 12)], fill=st[3])

    # Two thick forked antlers rising high above the unbroken back (back is at y=19; antlers occupy y=2..16)
    # Far antler (slightly darker stone, swept further back x=12..28, y=2..12)
    far_antler_pts = [
        # Main beam from crown (11,11) sweeping right-up
        [(11, 11), (13, 10), (19, 8), (25, 5), (27, 3), (27, 5), (25, 7), (19, 10), (12, 12)],
        # First brow/bez fork rising vertically
        [(15, 9), (16, 4), (18, 2), (18, 5), (17, 9)],
        # Second royal fork rising mid-beam
        [(20, 8), (22, 3), (23, 2), (24, 4), (22, 8)],
        # Rear crown fork pointing right
        [(24, 6), (28, 6), (28, 8), (24, 8)],
    ]
    for poly in far_antler_pts:
        sd.polygon(poly, fill=st[3])

    # Near antler (brighter limestone, thick forked beams in foreground x=9..23, y=3..13)
    near_antler_pts = [
        # Main thick beam sweeping up and back over the back
        [(9, 11), (11, 9), (16, 8), (21, 6), (23, 4), (23, 7), (20, 9), (15, 10), (10, 12)],
        # Front upright tine fork
        [(11, 9), (11, 4), (13, 3), (13, 8)],
        # Middle forked tine
        [(16, 8), (17, 4), (19, 3), (19, 5), (18, 8)],
        # Lower back tine extending parallel above back (still leaving gap y=14..18 above back!)
        [(17, 10), (22, 11), (22, 12), (17, 11)],
    ]
    for poly in near_antler_pts:
        sd.polygon(poly, fill=st[5])

    # Extract mask for clean limestone outline (st[0])
    sp = stag.load()
    mask = {(x, y) for y in range(48) for x in range(32) if sp[x, y][3] == 255}

    # Apply outline first on exterior boundary pixels
    outline_mask(stag, mask, st[0])

    # Refine internal 3/4 top-down volume, planes, highlights, and carved details
    # Far antler shading & dark separation
    for x, y in [(16, 4), (17, 3), (22, 3), (23, 3), (26, 4)]:
        put(stag, x, y, st[4])
    for x, y in [(14, 10), (18, 10), (21, 9), (25, 7), (26, 7)]:
        put(stag, x, y, st[1])

    # Near antler bright top-left ridge highlights (st[6]) and underside depth (st[2])
    for x, y in [
        (12, 4), (12, 5), (12, 6),
        (18, 4), (18, 5),
        (22, 5), (21, 6),
        (13, 9), (14, 9), (15, 8), (19, 7),
    ]:
        put(stag, x, y, st[6])
    for x, y in [(12, 11), (14, 10), (16, 10), (19, 9), (20, 11), (21, 11)]:
        put(stag, x, y, st[2])

    # Clear sky gap guarantee between turned head/antlers and the unbroken back line (y=19)
    # Head details (turned back looking right)
    hline(stag, 9, 13, 13, st[6])   # bright top plane of skull/forehead
    hline(stag, 14, 16, 14, st[5])  # nasal bridge top
    put(stag, 16, 15, st[3])        # nostril carve
    put(stag, 12, 14, st[1])        # carved eye socket looking back
    put(stag, 11, 14, st[2])
    hline(stag, 10, 15, 16, st[2])  # jaw underside shadow
    put(stag, 7, 11, st[5])         # ear highlight

    # Neck twist crease (shows head turning back over shoulder)
    vline(stag, 6, 14, 20, st[5])   # lit front-left neck crest
    put(stag, 7, 13, st[6])
    put(stag, 7, 15, st[5])
    # Diagonal neck muscle fold
    for x, y in [(9, 15), (9, 16), (10, 17), (10, 18), (11, 19)]:
        put(stag, x, y, st[2])
    vline(stag, 8, 15, 19, st[4])

    # Unbroken line of the back: 3/4 top plane clearly lit (y=19 outline, y=20..21 broad lit dorsal plane)
    hline(stag, 11, 24, 19, st[0])  # crisp unbroken dorsal outline
    hline(stag, 10, 24, 20, st[6])  # bright top plane of back
    hline(stag, 9, 23, 21, st[5])   # upper back curvature
    hline(stag, 8, 24, 22, st[4])   # mid torso
    hline(stag, 7, 24, 23, st[4])
    hline(stag, 7, 23, 24, st[3])   # lower flank rounding
    hline(stag, 8, 20, 25, st[2])   # belly shadow
    hline(stag, 10, 19, 26, st[0])  # belly bottom outline

    # Chest & shoulder volume (left-lit)
    put(stag, 7, 21, st[6])
    put(stag, 7, 22, st[5])
    put(stag, 8, 22, st[5])
    put(stag, 9, 24, st[3])

    # Haunch & tail volume (right-shaded)
    put(stag, 25, 21, st[5])
    put(stag, 25, 22, st[3])
    put(stag, 26, 22, st[3])
    put(stag, 25, 24, st[2])
    put(stag, 22, 23, st[5])  # hip highlight

    # Legs shading (near legs bright left edge, far legs dark recessed)
    # Far front leg (x=10..11)
    vline(stag, 10, 27, 34, st[2])
    vline(stag, 11, 27, 34, st[1])
    put(stag, 10, 34, st[0])
    put(stag, 11, 34, st[0])

    # Near front leg (x=7..8)
    vline(stag, 7, 25, 34, st[5])
    vline(stag, 8, 26, 34, st[3])
    hline(stag, 6, 9, 35, st[0])

    # Far hind leg (x=23..24)
    vline(stag, 23, 26, 34, st[2])
    vline(stag, 24, 26, 34, st[1])
    hline(stag, 23, 25, 34, st[0])

    # Near hind leg (x=20..21)
    vline(stag, 20, 25, 34, st[5])
    vline(stag, 21, 26, 34, st[3])
    hline(stag, 19, 22, 35, st[0])

    # Subtle weathered stone texture dots + tiny moss hint on statue base
    for x, y in [(14, 22), (18, 23), (21, 21)]:
        put(stag, x, y, st[3])
    put(stag, 16, 21, st[6])
    put(stag, 20, 34, ms[2])

    # Composite stag onto plinth
    for y in range(48):
        for x in range(32):
            c = stag.getpixel((x, y))
            if c[3] == 255:
                put(img, x, y, c)

    return img


def draw_lotus_panel(canvas, cx, top_y, bot_y, rx, notch_depth, shade_shift, z_side="mid"):
    """
    Draws one broad lotus-leaf lacquer panel with:
    - 3/4 top-down thick upper rim plane (25%+ visual thickness + angled fold depth)
    - Deep central V/U notch in its top edge
    - Broad rounded lotus-leaf outline tapering slightly at base
    - Gold-veined / carved lotus ribbing & short gold feet at bottom
    """
    gr = PAL["green"]    # rich green lacquer [0..5]
    md = PAL["midori"]   # muted jade/green lacquer accents [0..7]
    yl = PAL["yellow"]   # gold feet & trim [0..5]

    panel = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    h = bot_y - top_y

    # Determine lotus leaf silhouette row by row
    # Broad upper lobes around 35% down, deep notch at x == cx on top edge, gently rounded base
    top_rim_thickness = 5  # 3/4 top-down visible upper bevel/thickness plane of the thick carved screen panel

    mask = set()
    top_edge_y = {}

    for dx in range(-rx, rx + 1):
        nx = abs(dx) / float(rx)
        if nx > 1.0:
            continue
        # Outer dome arch of lotus leaf lobe
        lobe_arch = int(round((nx ** 2.1) * 7.0))
        # Deep notch in the center of the top edge!
        if abs(dx) <= 4:
            # Deep cleft dipping down 5-6 px at center
            notch = int(round((1.0 - abs(dx) / 4.5) * notch_depth))
        else:
            notch = 0
        ty = top_y + lobe_arch + notch
        top_edge_y[cx + dx] = ty

    for y in range(top_y, bot_y + 1):
        t = (y - top_y) / float(max(1, h))
        # Lotus leaf width profile: widest across upper-mid lobes, tapering smoothly toward bottom
        if t < 0.45:
            cur_rx = rx
        else:
            shrink = ((t - 0.45) / 0.55) ** 1.6
            cur_rx = int(round(rx * (1.0 - 0.24 * shrink)))

        for dx in range(-cur_rx, cur_rx + 1):
            x = cx + dx
            ty = top_edge_y.get(x, top_y + 8)
            if y >= ty:
                # Round bottom corners slightly
                if y >= bot_y - 1 and abs(dx) >= cur_rx - 1:
                    continue
                mask.add((x, y))

    # Fill panel interior with 3/4 top-down lighting (top thickness plane vs front lacquer face)
    for (x, y) in mask:
        dx = x - cx
        ty = top_edge_y.get(x, top_y)
        dy_from_top = y - ty

        if dy_from_top <= 2:
            # Visible 3/4 top edge thickness plane of the thick wooden lacquer leaf screen
            if dx < 2:
                col = gr[min(5, 4 + max(0, shade_shift))]
            else:
                col = gr[max(1, 3 + shade_shift)]
        elif dy_from_top == 3:
            # Crisp front-top bevel highlight separating top plane from front face
            col = gr[min(5, 5 + min(0, shade_shift))] if dx <= 3 else gr[max(2, 4 + shade_shift)]
        else:
            # Front lacquer face: top-left lit, right/bottom shaded
            light_val = -dx * 0.12 - (y - top_y) * 0.15 + shade_shift * 1.1
            if light_val > 0.7:
                col = gr[4]
            elif light_val > -0.8:
                col = gr[3]
            elif light_val > -2.3:
                col = gr[2]
            else:
                col = gr[1]
        put(panel, x, y, col)

    # Radiating lotus leaf veins from lower-center hub (cx, bot_y - 4)
    hub_x, hub_y = cx, bot_y - 3
    vein_targets = [
        (cx, top_y + notch_depth + 2),   # central notch vein
        (cx - 5, top_y + 4),
        (cx + 5, top_y + 4),
        (cx - 8, top_y + 10),
        (cx + 8, top_y + 10),
    ]
    for vx, vy in vein_targets:
        steps = max(abs(vx - hub_x), abs(vy - hub_y), 1)
        for s in range(1, steps):
            px = int(round(hub_x + (vx - hub_x) * s / steps))
            py = int(round(hub_y + (vy - hub_y) * s / steps))
            if (px, py) in mask and py > top_edge_y.get(px, top_y) + 3:
                put(panel, px, py, md[5] if px <= cx else gr[2])

    # Small gold lacquer lotus hub motif near bottom center
    for hx, hy, hc in [
        (hub_x, hub_y - 1, yl[4]),
        (hub_x - 1, hub_y, yl[3]),
        (hub_x, hub_y, yl[5]),
        (hub_x + 1, hub_y, yl[2]),
    ]:
        if (hx, hy) in mask:
            put(panel, hx, hy, hc)

    # Material-matched darkest green outline (gr[0])
    outline_mask(panel, mask, gr[0])

    # Reinforce gold trim dots along top notch rim corners if foreground/mid
    for (x, y) in mask:
        ty = top_edge_y.get(x, top_y)
        if y == ty and (x - 1, y) in mask and (x + 1, y) in mask:
            # Keep dark outer rim at y==ty, bright top plane just inside at y==ty+1
            if y + 1 in range(canvas.height) and (x, y + 1) in mask:
                put(panel, x, y + 1, gr[5] if x <= cx + 1 else gr[4])

    # Composite panel onto main canvas (with optional drop shadow onto back panels)
    for (x, y) in mask:
        if z_side != "back":
            # Cast 1-2px shadow onto any already-drawn panel behind it
            for sx in (x - 1, x + 1, x + 2):
                if 0 <= sx < canvas.width and 0 <= y + 1 < canvas.height:
                    bg = canvas.getpixel((sx, y + 1))
                    if bg[3] == 255 and (sx, y + 1) not in mask:
                        if bg in gr:
                            put(canvas, sx, y + 1, gr[0] if sx == x + 1 else gr[1])

    for y in range(canvas.height):
        for x in range(canvas.width):
            c = panel.getpixel((x, y))
            if c[3] == 255:
                put(canvas, x, y, c)

    # Short gold feet under this panel (2 sculpted bracket feet per panel, visible in 3/4 view)
    foot_xs = [cx - int(rx * 0.52), cx + int(rx * 0.52)]
    for fx in foot_xs:
        fy = bot_y
        # 4px wide x 4px tall short gold bracket foot with dark gold outline yl[0]
        rect(canvas, fx - 2, fy, fx + 1, fy + 3, yl[0])
        # Top cap / collar of gold foot
        put(canvas, fx - 1, fy, yl[4])
        put(canvas, fx, fy, yl[3])
        # Lit left & mid gold body
        put(canvas, fx - 1, fy + 1, yl[5])
        put(canvas, fx, fy + 1, yl[3])
        put(canvas, fx - 1, fy + 2, yl[4])
        put(canvas, fx, fy + 2, yl[2])


def draw_folded_lotus_screen():
    # 48x32 px: Three overlapping green lacquer panels stand on short gold feet,
    # each cut to a broad lotus-leaf outline with a deep notch in its top edge.
    # Folded zig-zag arrangement in 3/4 top-down perspective!
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    yl = PAL["yellow"]

    # 1. Zig-zag 3/4 ground contact shadows under the three folded panels
    # Left panel sits slightly back (y_bot=25), center panel stepped forward (y_bot=27), right panel slightly back/angled (y_bot=25)
    ellipse_fill(img, 11.5, 27.5, 10.0, 2.2, ink[0])
    ellipse_fill(img, 36.5, 27.5, 10.0, 2.2, ink[0])
    ellipse_fill(img, 24.0, 29.2, 12.0, 2.3, ink[0])
    hline(img, 4, 43, 28, ink[1])
    hline(img, 14, 33, 30, ink[1])

    # 2. Draw Left & Right angled wings first (recessed in 3/4 folded zig-zag), then overlapping Center panel forward
    # Left panel: cx=11, top_y=2, bot_y=24, rx=9, deep top notch=5
    draw_lotus_panel(img, cx=11, top_y=2, bot_y=24, rx=9, notch_depth=5, shade_shift=0, z_side="back")

    # Right panel: cx=36, top_y=2, bot_y=24, rx=10, deep top notch=5 (slightly darker right-side lighting)
    draw_lotus_panel(img, cx=36, top_y=2, bot_y=24, rx=10, notch_depth=5, shade_shift=-1, z_side="back")

    # Center overlapping foreground panel: cx=24, stepped 2px lower/forward (top_y=4, bot_y=26), rx=10, deep top notch=6
    draw_lotus_panel(img, cx=24, top_y=4, bot_y=26, rx=10, notch_depth=6, shade_shift=1, z_side="front")

    # 3. Gold hinge clasps joining the overlapping folded panels (2 hinges per fold seam)
    for hx in (14, 34):
        for hy in (12, 20):
            rect(img, hx - 1, hy, hx + 1, hy + 1, yl[0])
            put(img, hx - 1, hy, yl[5])
            put(img, hx, hy, yl[3])
            put(img, hx, hy + 1, yl[2])

    return img


def draw_pointed_peach(canvas, cx, base_y, rx, height, ramp, highlight_col=None):
    """
    Draws a large pointed longevity peach sitting in 3/4 view:
    - Plump rounded base, curved vertical cleft crease, distinct pointed tip at top!
    - 3-5 shades from its palette ramp + dark material outline ramp[0].
    """
    peach = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    mask = set()

    top_y = base_y - height
    for y in range(top_y, base_y + 1):
        # t=0 at pointed tip, t=1 at plump base
        t = (y - top_y) / float(max(1, height))
        if t < 0.22:
            # Pointed tip! Sharp taper at top curving out
            u = t / 0.22
            w = rx * (0.12 + 0.36 * (u ** 1.3))
        elif t < 0.72:
            # Broad plump cheeks of the peach
            u = (t - 0.22) / 0.50
            w = rx * (0.48 + 0.52 * math.sin(u * math.pi * 0.65))
        else:
            # Rounded bottom tucked onto tray/table
            u = (t - 0.72) / 0.28
            w = rx * (1.0 - 0.34 * (u ** 1.7))

        half_w = int(round(w))
        # Slight curve to the pointed tip (tilts 1px left at very top for organic look)
        tip_shift = -1 if t < 0.14 else 0
        for dx in range(-half_w, half_w + 1):
            mask.add((cx + dx + tip_shift, y))

    # Add explicit sharp 1px tip pixel at top
    tip_px = (cx - 1, top_y - 1)
    mask.add(tip_px)

    # Shade peach volume (top-left light source)
    n_shades = len(ramp)
    c_out = ramp[0]
    c_dark = ramp[1]
    c_mid_dark = ramp[2]
    c_mid = ramp[min(3, n_shades - 1)]
    c_light = ramp[min(4, n_shades - 1)]
    c_hi = highlight_col if highlight_col is not None else ramp[min(5, n_shades - 1)]

    for (x, y) in mask:
        nx = (x - (cx - 1.8)) / float(max(1, rx))
        ny = (y - (top_y + height * 0.35)) / float(max(1, height * 0.65))
        dist = math.sqrt(nx * nx * 0.85 + ny * ny * 0.9)

        if dist < 0.28:
            col = c_hi
        elif dist < 0.58:
            col = c_light
        elif dist < 0.92:
            col = c_mid
        elif dist < 1.25:
            col = c_mid_dark
        else:
            col = c_dark
        put(peach, x, y, col)

    # Outline with darkest shade of peach ramp
    outline_mask(peach, mask, c_out)

    # Characteristic peach vertical cleft crease curving from near pointed tip down right-center cheek
    for s in range(2, height - 2):
        t = s / float(height)
        crease_x = cx + int(round(1.4 * math.sin(t * math.pi)))
        crease_y = top_y + s
        if (crease_x, crease_y) in mask and (crease_x + 1, crease_y) in mask:
            put(peach, crease_x, crease_y, c_mid_dark if t < 0.5 else c_dark)
            if (crease_x - 1, crease_y) in mask and t < 0.65:
                put(peach, crease_x - 1, crease_y, c_hi if t < 0.35 else c_light)

    # Composite onto canvas
    for y in range(canvas.height):
        for x in range(canvas.width):
            c = peach.getpixel((x, y))
            if c[3] == 255:
                put(canvas, x, y, c)


def draw_offering_peaches():
    # 32x32 px: Three large pointed peaches in cream, rose and coral sit on a
    # black lacquer offering table with a scalloped front apron and short red feet.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kr = PAL["kuro"]     # black lacquer offering table [0..7]
    rd = PAL["red"]      # red lacquer feet, rim trim & coral peach [0..5]
    cr = PAL["cream"]    # cream peach [0..6]
    pk = PAL["pink"]     # rose peach [0..5]
    fl = PAL["foliage"]  # small fresh peach leaf accents [0..6]
    yl = PAL["yellow"]   # subtle gold lacquer dots on table apron
    ink = PAL["ink"]     # ground contact shadow

    # 1. Soft opaque contact shadow under offering table (y=28..30)
    ellipse_fill(img, 15.5, 28.8, 13.5, 2.0, ink[0])
    hline(img, 4, 27, 29, ink[1])
    hline(img, 6, 25, 30, ink[0])

    # 2. Black lacquer offering table in 3/4 top-down view
    # Table top plane: y=14..20 (7px tall clearly visible 3/4 top surface)
    # Front lip + scalloped apron + short red feet: y=21..29 (9px front height -> ~44% top plane!)

    # Back short red feet (peeking slightly under inner corners in 3/4 depth)
    rect(img, 5, 25, 7, 27, rd[0])
    put(img, 6, 25, rd[2])
    put(img, 6, 26, rd[1])

    rect(img, 24, 25, 26, 27, rd[0])
    put(img, 25, 25, rd[1])
    put(img, 25, 26, rd[1])

    # Front short red feet (curved cabriole/bracket temple feet at left x=3..6 and right x=25..28, y=24..29)
    # Left red foot
    rect(img, 3, 24, 6, 29, rd[0])
    vline(img, 4, 24, 28, rd[4])  # bright top-left highlight
    vline(img, 5, 24, 28, rd[2])
    put(img, 4, 24, rd[5])
    put(img, 6, 29, (0, 0, 0, 0))  # inward notch taper at foot toe
    put(img, 5, 29, rd[0])

    # Right red foot
    rect(img, 25, 24, 28, 29, rd[0])
    vline(img, 26, 24, 28, rd[3])
    vline(img, 27, 24, 28, rd[1])
    put(img, 25, 29, (0, 0, 0, 0))  # inward notch taper
    put(img, 26, 29, rd[0])

    # Scalloped black lacquer front apron (x=3..28, y=21..25 with cloud-scallop cutouts along bottom edge)
    # Scallop profile across x=4..27: three graceful arches / cloud lobes
    apron_mask = set()
    for x in range(3, 29):
        # Determine bottom y of scalloped apron at column x
        dx_center = abs(x - 15.5)
        if x in (3, 4, 27, 28):
            by = 25  # corner leg brackets drop down to meet red feet
        elif dx_center <= 2.5:
            by = 25  # central decorative drop cusp
        elif 5.5 <= dx_center <= 8.5:
            by = 23  # high arched scallop cutout!
        else:
            by = 24  # smooth transition curve
        for y in range(21, by + 1):
            apron_mask.add((x, y))

    for (x, y) in apron_mask:
        if y == 21:
            col = kr[3] if x < 20 else kr[2]
        elif y == 22:
            col = kr[2] if x < 18 else kr[1]
        else:
            col = kr[1]
        put(img, x, y, col)
    outline_mask(img, apron_mask, kr[0])

    # Subtle gold/red lacquer trim motif on central apron cusp & horizontal molding
    hline(img, 4, 27, 21, rd[2])
    hline(img, 5, 16, 21, rd[3])
    put(img, 15, 23, yl[4])
    put(img, 16, 23, yl[3])
    put(img, 7, 22, yl[2])
    put(img, 24, 22, yl[2])

    # Rectangular black lacquer tabletop with slightly raised tray rim in 3/4 perspective (x=2..29, y=13..20)
    top_mask = set()
    for y in range(13, 21):
        # Slight perspective taper: narrower by 2px at back edge y=13 than front edge y=20
        inset = (20 - y) // 3  # 2 at y=13..14, 1 at y=15..17, 0 at y=18..20
        for x in range(2 + inset, 30 - inset):
            top_mask.add((x, y))

    for (x, y) in top_mask:
        # Glossy black lacquer top plane reflection gradient (top-left specular sheen)
        if y == 14:
            col = kr[4] if x < 18 else kr[3]
        elif y == 20:
            col = kr[5] if x < 22 else kr[3]  # crisp front rim highlight
        else:
            # Recessed glossy lacquer tray surface
            diag = (x - 4) + (y - 14) * 2
            if diag < 10:
                col = kr[3]
            elif diag < 20:
                col = kr[2]
            else:
                col = kr[1]
        put(img, x, y, col)

    outline_mask(img, top_mask, kr[0])
    # Red lacquer inner pin-stripe border around top tray rim
    hline(img, 5, 26, 14, rd[2])
    hline(img, 3, 27, 19, kr[4])

    # Contact shadows of the three peaches on the glossy black tabletop
    ellipse_fill(img, 10.0, 16.5, 5.5, 1.8, kr[0])
    ellipse_fill(img, 21.5, 16.5, 5.5, 1.8, kr[0])
    ellipse_fill(img, 16.0, 18.2, 6.0, 1.8, kr[0])

    # Small fresh green peach leaves tucked under the peaches on the offering tray
    leaf_pixels = [
        # Left leaf peeking out
        (4, 16, fl[1]), (5, 15, fl[3]), (6, 15, fl[4]), (5, 16, fl[2]), (6, 16, fl[3]),
        (4, 17, fl[0]), (5, 17, fl[0]),
        # Right leaf peeking out
        (27, 16, fl[1]), (26, 15, fl[3]), (25, 15, fl[4]), (26, 16, fl[2]), (25, 16, fl[2]),
        (27, 17, fl[0]), (26, 17, fl[0]),
        # Front-left leaf under center peach
        (9, 18, fl[2]), (10, 18, fl[4]), (11, 18, fl[3]), (10, 19, fl[1]),
        # Front-right leaf under center peach
        (21, 18, fl[3]), (22, 18, fl[2]), (21, 19, fl[1]),
    ]
    for lx, ly, lc in leaf_pixels:
        put(img, lx, ly, lc)

    # 3. Three large pointed peaches in cream, rose, and coral!
    # Back-left peach: CREAM (PAL["cream"], pointed tip reaching y=2, base at y=16, cx=9, rx=5)
    draw_pointed_peach(img, cx=9, base_y=16, rx=5, height=13, ramp=cr, highlight_col=cr[6])

    # Back-right peach: CORAL (PAL["red"] warm coral-red shades [0..5], pointed tip reaching y=2, base at y=16, cx=22, rx=5)
    draw_pointed_peach(img, cx=22, base_y=16, rx=5, height=13, ramp=rd, highlight_col=rd[5])

    # Front-center overlapping peach: ROSE (PAL["pink"] rose shades [0..5], pointed tip reaching y=4, base at y=18, cx=16, rx=6)
    # Cast slight shadow onto the two back peaches before drawing front rose peach
    for sy in range(8, 17):
        for sx in range(10, 22):
            if ((sx - 16) / 6.5) ** 2 + ((sy - 12) / 6.5) ** 2 <= 1.0:
                cur = img.getpixel((sx, sy))
                if cur in cr[2:]:
                    put(img, sx, sy, cr[1])
                elif cur in rd[2:]:
                    put(img, sx, sy, rd[1])

    draw_pointed_peach(img, cx=16, base_y=18, rx=6, height=13, ramp=pk, highlight_col=pk[5])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-stag-statue": (draw_stag_statue(), (32, 48)),
        "fa-temple-folded-lotus-screen": (draw_folded_lotus_screen(), (48, 32)),
        "fa-temple-offering-peaches": (draw_offering_peaches(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()