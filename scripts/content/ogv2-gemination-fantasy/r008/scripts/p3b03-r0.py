import sys
import os
import math
import random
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
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def line_bresenham(img, x0, y0, x1, y1, col):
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


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if ((x - cx) / max(0.5, rx)) ** 2 + ((y - cy) / max(0.5, ry)) ** 2 <= 1.0:
                put(img, x, y, col)


def validate_image(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_swan_harp():
    """32x48 px: Ivory floor harp curving into a swan neck above a broad triangular opening,
    with golden strings descending to a green wing-shaped soundbox at the front foot."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    iv = PAL["cream"]       # 0..6 ivory ramp
    gr = PAL["green"]       # 0..5 green wing soundbox
    fo = PAL["foliage"]     # 0..6 leaf/wing accents
    gd = PAL["yellow"]      # 0..5 golden strings & beak/trim
    sh = PAL["pavement"]    # 0,1 contact shadow

    # 1. Soft opaque contact shadow on floor under pedestal & soundbox (3/4 top-down footprint)
    fill_ellipse(img, 16, 44, 12, 3, sh[0])
    fill_ellipse(img, 16, 43, 10, 2, sh[1])

    # 2. Ivory carved base pedestal (y=40..45) showing 3/4 top plane + front thickness
    d.polygon([(5, 42), (14, 39), (27, 41), (25, 45), (8, 45)], fill=iv[0])
    # Top plane of pedestal
    d.polygon([(6, 42), (14, 40), (26, 41), (18, 43)], fill=iv[5])
    line_bresenham(img, 7, 42, 14, 40, iv[6])
    # Front face of pedestal
    d.polygon([(7, 43), (18, 43), (25, 42), (24, 44), (8, 44)], fill=iv[3])
    line_bresenham(img, 8, 44, 24, 44, iv[1])
    # Golden trim scroll on pedestal front
    put(img, 12, 43, gd[3])
    put(img, 13, 43, gd[4])
    put(img, 14, 44, gd[2])
    put(img, 19, 43, gd[3])
    put(img, 20, 43, gd[2])

    # 3. Golden strings inside the broad triangular opening (drawn behind foreground rim)
    # Strings connect from upper harmonic curve down to the soundboard top deck
    string_anchors = [
        (9, 13, 10, 36),
        (11, 14, 12, 35),
        (13, 14, 14, 34),
        (15, 13, 16, 33),
        (17, 13, 18, 31),
        (19, 12, 20, 30),
        (21, 11, 22, 28),
        (23, 11, 24, 26),
    ]
    for idx, (sx0, sy0, sx1, sy1) in enumerate(string_anchors):
        for t in range(28):
            f = t / 27.0
            px = int(round(sx0 + (sx1 - sx0) * f))
            py = int(round(sy0 + (sy1 - sy0) * f))
            # Alternate bright/mid gold for crisp individual string separation + top-left glint
            if f < 0.25:
                scol = gd[5] if idx % 2 == 0 else gd[4]
            elif f < 0.75:
                scol = gd[4] if idx % 2 == 0 else gd[3]
            else:
                scol = gd[3] if idx % 2 == 0 else gd[2]
            put(img, px, py, scol)
        # Tuning pin at top
        put(img, sx0, sy0, gd[1])

    # 4. Green wing-shaped soundbox rising diagonally from front-left foot (x=8,y=41) to back-right (x=28,y=22)
    # Soundbox 3/4 top soundboard plane (visible angled deck where strings enter)
    soundboard_top = [(9, 37), (25, 22), (28, 23), (13, 39)]
    d.polygon(soundboard_top, fill=gr[4])
    line_bresenham(img, 9, 37, 25, 22, gr[0])
    line_bresenham(img, 10, 37, 25, 23, gr[5])  # bright top-left highlight edge
    # Golden string-hole strip down center of soundboard top plane
    line_bresenham(img, 11, 37, 26, 23, gd[2])
    for k in range(0, 15, 2):
        put(img, 11 + k, 37 - k, gd[4])

    # Front/side sculpted feathered wing body of soundbox
    wing_front = [(9, 39), (13, 39), (28, 23), (29, 27), (26, 34), (20, 40), (12, 42)]
    d.polygon(wing_front, fill=gr[2])
    # Outline wing soundbox in darkest green
    wing_outline = [(9, 38), (12, 42), (20, 40), (26, 34), (29, 27), (28, 22), (25, 22)]
    for i in range(len(wing_outline) - 1):
        line_bresenham(img, wing_outline[i][0], wing_outline[i][1],
                       wing_outline[i + 1][0], wing_outline[i + 1][1], gr[0])

    # Layered overlapping wing feathers across the green soundbox face
    feather_rows = [
        [(13, 39), (18, 36), (23, 31), (27, 25)],
        [(14, 41), (19, 38), (24, 33), (28, 27)],
    ]
    for r_idx, frow in enumerate(feather_rows):
        for i in range(len(frow) - 1):
            x0, y0 = frow[i]
            x1, y1 = frow[i + 1]
            line_bresenham(img, x0, y0, x1, y1, gr[3] if r_idx == 0 else gr[1])
            put(img, (x0 + x1) // 2, (y0 + y1) // 2 - 1, fo[5] if r_idx == 0 else gr[3])
    # Individual wing feather tips & golden elven filigree vein
    put(img, 15, 38, gr[4])
    put(img, 16, 38, gr[4])
    put(img, 19, 35, gr[4])
    put(img, 20, 34, gr[4])
    put(img, 23, 30, gr[4])
    put(img, 24, 29, gr[3])
    put(img, 17, 40, gr[1])
    put(img, 21, 37, gr[1])
    put(img, 25, 33, gr[1])
    line_bresenham(img, 13, 40, 22, 34, gd[3])
    put(img, 14, 40, gd[4])

    # 5. Ivory forepillar (left curved column) + upper swan-neck harmonic arm + swan head
    # Forepillar curves gracefully from front foot (8, 41) out to left (3, 24) and up into swan breast (4, 13)
    pillar_pts = [
        (9, 41), (7, 37), (5, 32), (4, 26), (4, 20), (5, 14), (7, 10)
    ]
    # Draw thick 4-5px ivory pillar with 3/4 top-left highlight & inner shadow
    for i in range(len(pillar_pts) - 1):
        x0, y0 = pillar_pts[i]
        x1, y1 = pillar_pts[i + 1]
        for dx in range(-1, 4):
            col = iv[0] if dx in (-1, 3) else (iv[6] if dx == 0 else (iv[5] if dx == 1 else iv[2]))
            line_bresenham(img, x0 + dx, y0, x1 + dx, y1, col)

    # Upper harmonic S-curve arm sweeping from swan chest (7, 11) across top of triangular opening to back post (27, 22)
    arm_pts = [
        (7, 11), (11, 12), (15, 12), (19, 10), (23, 9), (26, 11), (27, 16), (26, 22)
    ]
    for i in range(len(arm_pts) - 1):
        x0, y0 = arm_pts[i]
        x1, y1 = arm_pts[i + 1]
        # 3/4 top plane on upper rows, shaded front face below
        line_bresenham(img, x0, y0 - 2, x1, y1 - 2, iv[0])
        line_bresenham(img, x0, y0 - 1, x1, y1 - 1, iv[6])
        line_bresenham(img, x0, y0, x1, y1, iv[5])
        line_bresenham(img, x0, y0 + 1, x1, y1 + 1, iv[3])
        line_bresenham(img, x0, y0 + 2, x1, y1 + 2, iv[0])

    # Decorative scroll finial at back-right shoulder (x=24..28, y=8..13)
    fill_ellipse(img, 26, 10, 2, 2, iv[0])
    put(img, 25, 9, iv[6])
    put(img, 26, 9, iv[5])
    put(img, 26, 10, gd[4])
    put(img, 27, 10, iv[3])

    # 6. Swan neck & head crowning the top-left of the harp (y=2..12, x=4..14)
    # Neck arches up from (6, 11) to (5, 5), curves over top at (8, 3) and nods gracefully down to (12, 6)
    neck_backbone = [
        (6, 11), (5, 8), (5, 5), (7, 3), (9, 3), (11, 4), (11, 6)
    ]
    # Dark ivory outline pass first
    for x, y in neck_backbone:
        fill_ellipse(img, x, y, 2.2, 2.0, iv[0])
    # Mid & bright ivory interior showing 3/4 top plane on upper arc
    for x, y in neck_backbone:
        fill_ellipse(img, x, y, 1.3, 1.2, iv[4])
        put(img, x - 1, y - 1, iv[6])
        put(img, x, y - 1, iv[6])
        put(img, x, y, iv[5])
        put(img, x + 1, y + 1, iv[2])

    # Sculpted swan head & crown detail (around x=10..13, y=4..7)
    put(img, 10, 3, iv[6])
    put(img, 11, 3, iv[6])
    put(img, 12, 4, iv[5])
    put(img, 12, 5, iv[4])
    put(img, 11, 5, iv[0])  # dark serene swan eye
    # Golden swan beak pointing down-right toward the strings (x=13..15, y=6..8)
    put(img, 12, 6, gd[1])
    put(img, 13, 6, gd[4])
    put(img, 13, 7, gd[3])
    put(img, 14, 7, gd[5])
    put(img, 14, 8, gd[1])
    put(img, 13, 8, gd[0])

    # Carved ivory plumage ridges on swan breast (x=4..8, y=12..17)
    put(img, 5, 13, iv[6])
    put(img, 6, 14, iv[4])
    put(img, 7, 15, iv[2])
    put(img, 5, 16, iv[6])
    put(img, 6, 17, iv[3])

    return img


def draw_leaf_cradle():
    """32x16 px: Two curled willow leaves cup a cream wool mattress between pointed ends,
    with a thick silver midrib following the near leaf down to crescent rockers."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    lf = PAL["foliage"]     # 0..6 rich willow leaf green
    md = PAL["midori"]      # 0..7 soft sage inner leaf & shadows
    cr = PAL["cream"]       # 0..6 cream wool mattress
    sv = PAL["steel"]       # 0..6 silver midrib & crescent rockers
    sh = PAL["pavement"]    # 0,1 floor shadow

    # 1. Contact shadow beneath crescent rockers (y=14..15)
    d.rectangle([5, 14, 26, 15], fill=sh[0])
    d.rectangle([7, 14, 24, 14], fill=sh[1])
    put(img, 5, 15, (0, 0, 0, 0))
    put(img, 26, 15, (0, 0, 0, 0))

    # 2. Silver crescent rockers at bottom (y=12..15) - front & peek of back rocker in 3/4 view
    # Left & right curved crescent rocker rails
    rocker_pts = [
        (5, 12), (6, 13), (8, 14), (11, 15), (14, 15),
        (17, 15), (20, 15), (23, 14), (25, 13), (26, 12)
    ]
    for x, y in rocker_pts:
        put(img, x, y - 1, sv[1])
        put(img, x, y, sv[5])
        if y < 15:
            put(img, x, y + 1, sv[0])
    # Curled silver scroll tips of crescent rockers
    put(img, 4, 11, sv[1])
    put(img, 4, 12, sv[6])
    put(img, 5, 11, sv[5])
    put(img, 27, 11, sv[1])
    put(img, 27, 12, sv[4])
    put(img, 26, 11, sv[3])
    # Struts linking cradle belly to rocker rail
    for sx in (10, 16, 21):
        put(img, sx, 13, sv[4])
        put(img, sx + 1, 13, sv[2])

    # 3. Far curled willow leaf forming the back rim (y=1..7, x=2..29) - clearly opens top plane
    back_leaf = [
        (1, 5), (4, 3), (9, 1), (16, 1), (23, 1), (27, 3), (30, 5),
        (27, 8), (16, 8), (4, 8)
    ]
    d.polygon(back_leaf, fill=lf[3])
    # Outline upper rim of back willow leaf
    back_rim = [(1, 5), (4, 3), (9, 1), (16, 1), (23, 1), (27, 3), (30, 5)]
    for i in range(len(back_rim) - 1):
        line_bresenham(img, back_rim[i][0], back_rim[i][1],
                       back_rim[i + 1][0], back_rim[i + 1][1], lf[0])
    # Top-left highlight along curled upper edge of back leaf + subtle inner leaf veins
    line_bresenham(img, 3, 4, 9, 2, lf[6])
    line_bresenham(img, 10, 2, 21, 2, lf[5])
    line_bresenham(img, 22, 2, 27, 4, lf[4])
    for vx in (8, 12, 16, 20, 24):
        put(img, vx, 3, lf[2])
        put(img, vx + 1, 4, lf[1])

    # 4. Cream wool mattress + plump little bolster pillow nestled in the 3/4 top opening (y=3..9, x=5..26)
    mattress_poly = [
        (5, 6), (9, 4), (16, 3), (23, 4), (26, 6),
        (24, 9), (16, 10), (7, 9)
    ]
    d.polygon(mattress_poly, fill=cr[5])
    # Outline top junction against back leaf in warm dark cream
    line_bresenham(img, 6, 5, 10, 4, cr[1])
    line_bresenham(img, 11, 3, 20, 3, cr[1])
    line_bresenham(img, 21, 4, 25, 5, cr[1])
    # Fluffy wool tufts, quilting dimples & top-left bright highlights on mattress
    for hx in range(8, 23):
        put(img, hx, 4, cr[6])
    for hx in range(7, 24):
        put(img, hx, 5, cr[5] if hx % 3 != 0 else cr[6])
        put(img, hx, 6, cr[4] if (hx + 1) % 4 == 0 else cr[5])
        put(img, hx, 7, cr[3])
    # Quilted wool dimples
    for qx in (11, 15, 19, 22):
        put(img, qx, 5, cr[3])
        put(img, qx, 6, cr[2])
    # Small cream wool pillow at left head end (x=6..10, y=4..7)
    d.rectangle([7, 4, 10, 6], fill=cr[6])
    put(img, 7, 4, cr[5])
    line_bresenham(img, 10, 4, 10, 6, cr[3])
    line_bresenham(img, 7, 7, 10, 7, cr[2])

    # 5. Curled pointed willow leaf ends on left (x=0..6, y=3..9) and right (x=25..31, y=3..9)
    # Left pointed leaf curl curving upward and inward
    left_tip = [(0, 4), (2, 3), (5, 5), (6, 8), (3, 9), (1, 7)]
    d.polygon(left_tip, fill=lf[4])
    line_bresenham(img, 0, 4, 2, 3, lf[0])
    line_bresenham(img, 0, 4, 1, 7, lf[0])
    line_bresenham(img, 1, 7, 3, 9, lf[0])
    put(img, 1, 4, lf[6])
    put(img, 2, 4, lf[6])
    put(img, 3, 5, lf[5])
    put(img, 4, 6, md[6])  # pale underside curl

    # Right pointed leaf curl curving upward and inward
    right_tip = [(31, 4), (29, 3), (26, 5), (25, 8), (28, 9), (30, 7)]
    d.polygon(right_tip, fill=lf[3])
    line_bresenham(img, 31, 4, 29, 3, lf[0])
    line_bresenham(img, 31, 4, 30, 7, lf[0])
    line_bresenham(img, 30, 7, 28, 9, lf[0])
    put(img, 29, 4, lf[5])
    put(img, 28, 5, lf[4])
    put(img, 27, 6, md[5])

    # 6. Near curled willow leaf cupping the front face (y=6..13, x=3..28)
    near_leaf = [
        (3, 7), (8, 8), (16, 8), (23, 8), (28, 7),
        (26, 11), (21, 13), (10, 13), (5, 11)
    ]
    d.polygon(near_leaf, fill=lf[3])
    # Rolled upper lip of near leaf catching top-left light
    near_top = [(3, 7), (9, 8), (16, 8), (22, 8), (28, 7)]
    for i in range(len(near_top) - 1):
        line_bresenham(img, near_top[i][0], near_top[i][1] - 1,
                       near_top[i + 1][0], near_top[i + 1][1] - 1, lf[0])
        line_bresenham(img, near_top[i][0], near_top[i][1],
                       near_top[i + 1][0], near_top[i + 1][1], lf[5])
    # Highlight left half of rolled lip
    for lx in range(4, 16):
        put(img, lx, 8, lf[6] if lx < 11 else lf[5])
    # Shaded lower belly of near willow leaf + leaf veins radiating from midrib
    for lx in range(6, 26):
        put(img, lx, 12, lf[1])
    line_bresenham(img, 5, 11, 10, 13, lf[0])
    line_bresenham(img, 10, 13, 21, 13, lf[0])
    line_bresenham(img, 21, 13, 26, 11, lf[0])
    # Diagonal lateral veins on near leaf
    for vx in (8, 12, 19, 23):
        put(img, vx, 9, lf[4])
        put(img, vx + (1 if vx < 16 else -1), 11, lf[2])

    # 7. Thick silver midrib following the near leaf from pointed ends down and branching into the crescent rockers
    # Midrib sweeps from left tip (2, 5) down along near leaf center (y=10..11) to right tip (29, 5)
    # and sends sturdy silver keel branches at x=9..11 and x=20..22 straight into the crescent rockers
    midrib_curve = [
        (2, 5), (4, 7), (6, 9), (9, 10), (12, 11), (16, 11),
        (19, 11), (22, 10), (25, 9), (27, 7), (29, 5)
    ]
    # Dark steel outline around thick 2px silver midrib
    for i in range(len(midrib_curve) - 1):
        x0, y0 = midrib_curve[i]
        x1, y1 = midrib_curve[i + 1]
        line_bresenham(img, x0, y0 - 1, x1, y1 - 1, sv[1])
        line_bresenham(img, x0, y0 + 2, x1, y1 + 2, sv[0])
    for i in range(len(midrib_curve) - 1):
        x0, y0 = midrib_curve[i]
        x1, y1 = midrib_curve[i + 1]
        # Top pixel bright silver, bottom pixel mid steel for cylindrical 3D rib
        line_bresenham(img, x0, y0, x1, y1, sv[6] if x0 < 18 else sv[5])
        line_bresenham(img, x0, y0 + 1, x1, y1 + 1, sv[4] if x0 < 18 else sv[3])

    # Silver midrib keel extensions curving down to join the crescent rockers seamlessly
    for kx in (10, 16, 21):
        put(img, kx - 1, 12, sv[1])
        put(img, kx, 12, sv[6] if kx <= 16 else sv[5])
        put(img, kx + 1, 12, sv[3])
        put(img, kx, 13, sv[5])
        put(img, kx, 14, sv[4])

    return img


def draw_acorn_hamper():
    """16x32 px: A tapered golden wicker hamper stands on a root foot with a broad brown
    acorn-cap lid and a leaf-shaped green latch on its front."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    cp = PAL["wood"]        # 0..6 brown acorn-cap lid
    dk = PAL["darkwood"]    # 0..5 deep crevices & root shadow
    wk = PAL["yellow"]      # 0..5 golden wicker body
    fl = PAL["floorwood"]   # 0..5 warm amber wicker shadows & root highlights
    gr = PAL["foliage"]     # 0..6 leaf-shaped green latch
    sh = PAL["pavement"]    # 0,1 floor contact shadow

    # 1. Contact shadow beneath splayed root foot (y=29..31)
    fill_ellipse(img, 7.5, 29.5, 6.5, 1.8, sh[0])
    fill_ellipse(img, 7.5, 29.2, 5.0, 1.2, sh[1])

    # 2. Twisted woody root foot base (y=25..30, x=2..13)
    # Three gnarled roots splaying left, center-front, and right
    # Outline in darkwood[0]
    root_poly = [(2, 29), (4, 26), (11, 26), (13, 29), (11, 30), (8, 29), (7, 30), (4, 30)]
    d.polygon(root_poly, fill=dk[1])
    # Left root toe (lit from top-left)
    line_bresenham(img, 5, 26, 2, 29, cp[4])
    line_bresenham(img, 5, 27, 3, 29, cp[5])
    put(img, 2, 30, dk[0])
    put(img, 3, 30, dk[0])
    # Center twisted root knuckle protruding forward
    d.rectangle([6, 26, 9, 29], fill=cp[3])
    put(img, 6, 27, cp[5])
    put(img, 7, 27, cp[5])
    put(img, 7, 28, cp[4])
    put(img, 8, 29, cp[2])
    put(img, 7, 30, dk[0])
    put(img, 8, 30, dk[0])
    # Right shaded root toe
    line_bresenham(img, 10, 26, 13, 29, cp[2])
    line_bresenham(img, 10, 27, 12, 29, cp[3])
    put(img, 13, 29, dk[0])
    put(img, 12, 30, dk[0])
    # Collar ring where roots wrap base of hamper (y=25..26)
    line_bresenham(img, 4, 26, 11, 26, dk[2])
    put(img, 5, 26, cp[5])
    put(img, 6, 26, cp[4])
    put(img, 9, 26, cp[3])

    # 3. Tapered golden wicker hamper body (y=12..26)
    # Wide under the lid (x=2..13 at y=13) tapering cleanly like an acorn nut down to (x=4..11 at y=25)
    for y in range(12, 26):
        t = (y - 12) / 13.0
        # Slight convex acorn curve as it tapers
        half_w = 5.8 - 2.1 * (t ** 1.35)
        x_left = int(round(7.5 - half_w))
        x_right = int(round(7.5 + half_w))

        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right:
                # Dark golden-brown material outline
                put(img, x, y, wk[0])
            else:
                # Cylindrical top-left lighting across horizontal & vertical woven wicker pattern
                nx = (x - x_left) / max(1.0, (x_right - x_left))
                # Checkerboard weave alternating reed over/under
                weave = ((x + y) % 2 == 0)
                rib_row = (y % 3 == 0)

                if y <= 13:
                    # Cast shadow directly under overhanging acorn-cap lid
                    col = wk[1] if nx > 0.5 else wk[2]
                elif nx < 0.25:
                    col = wk[5] if weave else wk[4]
                elif nx < 0.58:
                    col = wk[4] if weave else (fl[4] if rib_row else wk[3])
                elif nx < 0.82:
                    col = wk[3] if weave else wk[2]
                else:
                    col = wk[2] if weave else wk[1]
                put(img, x, y, col)

    # Braided golden wicker rim collar right beneath the cap & at the lower waist
    for x in range(5, 11):
        put(img, x, 25, wk[0] if x in (5, 10) else (wk[3] if x < 8 else wk[1]))

    # 4. Broad brown acorn-cap lid in 3/4 top-down view (y=1..13, x=1..14)
    # Clearly displays broad dome top plane (~38% of sprite height: y=1..12) + front scaly rim
    # Stem / woody knob at the crown of the acorn cap (y=1..3, x=7..9)
    put(img, 7, 1, dk[0])
    put(img, 8, 1, dk[0])
    put(img, 6, 2, dk[0])
    put(img, 7, 2, cp[6])  # lit top-left of stem
    put(img, 8, 2, cp[4])
    put(img, 9, 2, dk[1])
    put(img, 7, 3, cp[5])
    put(img, 8, 3, cp[3])

    # Acorn cap dome & broad overhanging brim (x=1..14, y=3..12)
    cap_rows = [
        (3, 4, 11),
        (4, 3, 12),
        (5, 2, 13),
        (6, 1, 14),
        (7, 1, 14),
        (8, 1, 14),
        (9, 1, 14),
        (10, 1, 14),
        (11, 2, 13),
        (12, 4, 11),
    ]
    for y, xl, xr in cap_rows:
        for x in range(xl, xr + 1):
            if x == xl or x == xr or (y == 3 and x in (4, 5, 10, 11)):
                put(img, x, y, cp[0])
            else:
                # 3/4 top plane sits on y=3..8, curving down into front scaly rim y=9..12
                nx = (x - xl) / max(1.0, (xr - xl))
                ny = (y - 3) / 9.0
                # Diamond acorn-cupule scale texture
                scale_crevice = ((x + y) % 2 == 0 and y >= 5)
                light = (1.0 - nx) * 0.58 + (1.0 - ny) * 0.42

                if scale_crevice:
                    if light > 0.62:
                        col = cp[4]
                    elif light > 0.36:
                        col = cp[2]
                    else:
                        col = cp[1]
                else:
                    if light > 0.68:
                        col = cp[6]
                    elif light > 0.48:
                        col = cp[5]
                    elif light > 0.30:
                        col = cp[4]
                    else:
                        col = cp[2]
                put(img, x, y, col)

    # Re-stamp stem cleanly onto center of top plane so it reads as emerging from the cap's top surface
    put(img, 7, 2, cp[6])
    put(img, 8, 2, cp[4])
    put(img, 6, 3, cp[1])
    put(img, 7, 3, cp[5])
    put(img, 8, 3, cp[3])
    put(img, 9, 3, cp[1])
    put(img, 7, 4, cp[2])
    put(img, 8, 4, cp[1])

    # Crisp curved bottom lip of the acorn-cap lid overhanging the golden hamper front (y=11..13)
    lip_pts = [(1, 10), (2, 11), (4, 12), (6, 12), (9, 12), (11, 12), (13, 11), (14, 10)]
    for x, y in lip_pts:
        put(img, x, y, cp[3] if x < 8 else cp[2])
        put(img, x, y + 1, cp[0])

    # 5. Leaf-shaped green latch clasping the front center from cap rim down onto wicker (x=5..10, y=11..18)
    # Pointed elven leaf pointing downward with central golden/bright-green vein clasp
    latch_outline = [
        (7, 11), (8, 11),
        (6, 12), (9, 12),
        (5, 13), (10, 13),
        (5, 14), (10, 14),
        (6, 15), (9, 15),
        (6, 16), (9, 16),
        (7, 17), (8, 17),
        (7, 18),
    ]
    # Fill leaf interior first
    d.polygon([(7, 11), (10, 13), (9, 16), (7, 18), (6, 16), (5, 13)], fill=gr[3])
    for x, y in latch_outline:
        put(img, x, y, gr[0])
    # Leaf shading & bright top-left highlight facets
    put(img, 6, 13, gr[6])
    put(img, 7, 12, gr[5])
    put(img, 6, 14, gr[5])
    put(img, 7, 13, gr[5])
    put(img, 8, 13, gr[4])
    put(img, 7, 14, gr[6])  # bright central leaf vein
    put(img, 7, 15, gr[5])
    put(img, 7, 16, gr[4])
    put(img, 8, 14, gr[3])
    put(img, 9, 14, gr[2])
    put(img, 8, 15, gr[2])
    # Tiny golden catch pin at top of leaf latch on the cap border
    put(img, 7, 12, wk[5])
    put(img, 8, 12, wk[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-swan-harp": (draw_swan_harp(), (32, 48)),
        "fa-elven-leaf-cradle": (draw_leaf_cradle(), (32, 16)),
        "fa-elven-acorn-hamper": (draw_acorn_hamper(), (16, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()