import math
import os
from pathlib import Path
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def pset(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def draw_line_pts(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def draw_moonleaf_floor_cushion():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Asymmetric 3/4 foreshortened ginkgo-leaf fan (narrow petiole/tassel on left,
    # broad rounded bilobed fan opening right with a deep central V-notch at y=5..7).
    top_spans = {
        1: (20, 25),
        2: (16, 27),
        3: (12, 28),
        4: (9, 28),
        5: (7, 25),
        6: (6, 22),
        7: (7, 27),
        8: (9, 29),
        9: (11, 30),
        10: (14, 29),
        11: (18, 26),
    }

    top_set = set()
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            top_set.add((x, y))

    # Plump 3px vertical cushion sidewall (gusset) below any lower/front edge of top plane
    gusset_set = set()
    for (x, y) in top_set:
        if (x, y + 1) not in top_set:
            for dy in (1, 2, 3):
                ny = y + dy
                if ny < h - 1 and (x, ny) not in top_set:
                    gusset_set.add((x, ny))

    body_set = top_set | gusset_set

    # Soft grounding contact shadow 1px beneath the cushion base and stem tassel
    for (x, y) in body_set:
        if (x, y + 1) not in body_set and y + 1 < h:
            if y >= 8:
                col = PAL["asphalt"][0] if 14 <= x <= 27 else PAL["asphalt"][1]
                pset(px, w, h, x, y + 1, col)

    for sx in range(1, 5):
        pset(px, w, h, sx, 12 if sx <= 2 else 11, PAL["asphalt"][1])
    pset(px, w, h, 2, 12, PAL["asphalt"][0])

    # Shade the 3D vertical gusset (gold-green / warm bronze-straw upholstery)
    for (x, y) in sorted(gusset_set):
        is_bottom_outline = (x, y + 1) not in body_set
        is_right_outline = (x + 1, y) not in body_set
        is_left_outline = (x - 1, y) not in body_set and x > 6

        if is_bottom_outline or is_right_outline or is_left_outline:
            outline_col = PAL["moss"][0] if x >= 15 else PAL["straw"][0]
            pset(px, w, h, x, y, outline_col)
        else:
            # Inside notch vs front bolster face
            if y <= 7 and x >= 22:
                pset(px, w, h, x, y, PAL["moss"][2])
            else:
                # Subtle vertical gather pleats along the plump bolster
                if x in (14, 19, 24):
                    pset(px, w, h, x, y, PAL["straw"][1] if y >= 12 else PAL["moss"][2])
                elif x < 16:
                    pset(px, w, h, x, y, PAL["moss"][4] if (x, y - 1) in top_set else PAL["moss"][3])
                elif x < 24:
                    pset(px, w, h, x, y, PAL["straw"][2] if (x, y - 1) in top_set else PAL["moss"][2])
                else:
                    pset(px, w, h, x, y, PAL["moss"][2] if (x, y - 1) in top_set else PAL["moss"][1])

    # Shade the pale-gold / gold-green top cushion plane
    for (x, y) in sorted(top_set):
        up_out = (x, y - 1) not in body_set
        right_out = (x + 1, y) not in body_set
        left_out = (x - 1, y) not in body_set and x > 7
        down_gusset = (x, y + 1) in gusset_set

        if up_out or right_out or left_out:
            # Material-matched dark outline (warm straw[0] on lit side, moss[0] in deep notch/right)
            if x >= 24 and y >= 5:
                pset(px, w, h, x, y, PAL["moss"][0])
            else:
                pset(px, w, h, x, y, PAL["straw"][0])
        elif down_gusset:
            # Raised piped welting seam along the front lip of the top plane
            if x <= 18:
                pset(px, w, h, x, y, PAL["yellow"][5])
            elif x <= 25:
                pset(px, w, h, x, y, PAL["straw"][5])
            else:
                pset(px, w, h, x, y, PAL["straw"][4])
        else:
            # Smooth plump cushion volume with top-left light and subtle gold-green edge tint
            d_lobe1 = math.hypot((x - 17.5) / 6.0, (y - 3.6) / 2.2)
            d_lobe2 = math.hypot((x - 18.0) / 6.5, (y - 8.3) / 2.3)
            puff = min(d_lobe1, d_lobe2)

            if puff < 0.48:
                col = PAL["yellow"][5]
            elif puff < 0.82:
                col = PAL["straw"][5] if (x + y) % 3 != 0 else PAL["yellow"][4]
            elif x >= 24 or y >= 10:
                col = PAL["moss"][5] if x < 27 else PAL["straw"][3]
            else:
                col = PAL["straw"][4] if y <= 6 else PAL["yellow"][4]
            pset(px, w, h, x, y, col)

    # Quilted cleft crease leading gently into the deep central ginkgo notch
    for cx, cy, ccol in [
        (17, 6, PAL["straw"][3]),
        (18, 6, PAL["moss"][4]),
        (19, 6, PAL["straw"][3]),
        (20, 6, PAL["moss"][3]),
        (21, 6, PAL["moss"][2]),
    ]:
        pset(px, w, h, cx, cy, ccol)

    # Stitched radiating ginkgo vein lines (running-stitch rhythm, soft gold-green tones)
    vein_rays = [
        [(10, 5), (11, 5), (13, 4), (14, 4), (16, 3), (17, 3), (19, 2), (20, 2), (22, 2), (23, 2)],
        [(11, 6), (12, 6), (14, 5), (15, 5), (17, 4), (18, 4), (20, 4), (21, 4), (23, 4), (25, 4)],
        [(10, 7), (11, 7), (13, 7), (14, 7), (16, 8), (17, 8), (19, 8), (20, 8), (22, 8), (23, 8), (25, 8), (26, 8)],
        [(12, 8), (13, 8), (15, 9), (16, 9), (18, 10), (19, 10), (21, 10), (22, 10), (24, 10), (25, 10)],
    ]
    for ray in vein_rays:
        for idx, (vx, vy) in enumerate(ray):
            if (vx, vy) in top_set and (vx, vy + 1) not in gusset_set and (vx, vy - 1) in body_set:
                stitch_col = PAL["moss"][4] if idx < len(ray) - 2 else PAL["straw"][3]
                pset(px, w, h, vx, vy, stitch_col)

    # Short stuffed stem & silky golden tassel at the narrow left end (x=1..6)
    # Stuffed stem neck (x=5..6)
    pset(px, w, h, 5, 5, PAL["straw"][0])
    pset(px, w, h, 6, 5, PAL["straw"][0])
    pset(px, w, h, 5, 6, PAL["straw"][5])
    pset(px, w, h, 6, 6, PAL["straw"][4])
    pset(px, w, h, 5, 7, PAL["moss"][4])
    pset(px, w, h, 6, 7, PAL["moss"][5])
    pset(px, w, h, 5, 8, PAL["moss"][3])
    pset(px, w, h, 6, 8, PAL["moss"][3])
    pset(px, w, h, 5, 9, PAL["moss"][0])
    pset(px, w, h, 6, 9, PAL["moss"][0])

    # Tied golden cord ring (x=4)
    pset(px, w, h, 4, 6, PAL["yellow"][0])
    pset(px, w, h, 4, 7, PAL["yellow"][5])
    pset(px, w, h, 4, 8, PAL["yellow"][3])
    pset(px, w, h, 4, 9, PAL["yellow"][0])

    # Short fanned pale-gold stem tassel resting on floor (x=1..3, y=6..11)
    tassel_outline = [(3, 6), (2, 7), (1, 8), (1, 9), (1, 10), (2, 11), (3, 10)]
    for tx, ty in tassel_outline:
        pset(px, w, h, tx, ty, PAL["yellow"][0])
    pset(px, w, h, 3, 7, PAL["yellow"][4])
    pset(px, w, h, 3, 8, PAL["cream"][5])
    pset(px, w, h, 2, 8, PAL["yellow"][5])
    pset(px, w, h, 2, 9, PAL["yellow"][4])
    pset(px, w, h, 3, 9, PAL["yellow"][3])
    pset(px, w, h, 2, 10, PAL["cream"][4])

    return img


def draw_chestnut_shell_bass_drum():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Ground contact shadows under wooden cradle stand & mallet
    for y in range(25, 31):
        for x in range(4, 31):
            d_stand = ((x - 13.5) / 9.2) ** 2 + ((y - 27.2) / 2.2) ** 2
            d_mallet = ((x - 23.5) / 7.2) ** 2 + ((y - 29.0) / 1.6) ** 2
            if d_stand <= 1.0 or d_mallet <= 1.0:
                core = d_stand <= 0.58 or d_mallet <= 0.55
                pset(px, w, h, x, y, PAL["asphalt"][0] if core else PAL["asphalt"][1])

    # 2. Rear pale-wood stand leg & horizontal stretcher rail (behind shell)
    rear_leg = set()
    for y in range(19, 27):
        for x in range(5, 9):
            if not (x == 5 and y == 26):
                rear_leg.add((x, y))
    # Horizontal stretcher connecting rear leg to front cradle
    for x in range(7, 15):
        yc = 23 + (x - 7) // 4
        for dy in (0, 1, 2):
            rear_leg.add((x, yc + dy))

    for (x, y) in rear_leg:
        is_out = any((x + dx, y + dy) not in rear_leg for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_out:
            pset(px, w, h, x, y, PAL["cedar"][0])
        else:
            pset(px, w, h, x, y, PAL["cedar"][3] if y <= 23 else PAL["cedar"][2])

    # 3. Deep barrel-shaped chestnut-husk drum shell lying on its side (x=2..21, y=3..22)
    # Front hoop geometry (angled 3/4 oval on the viewer-facing right side)
    rim_cx, rim_cy = 20.5, 13.5
    rim_rx, rim_ry = 6.3, 9.5
    hide_cx, hide_cy = 20.8, 13.5
    hide_rx, hide_ry = 4.4, 7.3

    def in_rim_outer(x, y):
        # Slight horizontal pointed chestnut pip on the far-right bezel (x=27..28, y=13)
        if x == 27 and 12 <= y <= 14:
            return True
        if x == 28 and y == 13:
            return True
        return ((x - rim_cx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2 <= 1.0

    def in_hide(x, y):
        return ((x - hide_cx) / hide_rx) ** 2 + ((y - hide_cy) / hide_ry) ** 2 <= 1.0

    shell_set = set()
    shell_bounds = {}
    for x in range(2, 21):
        t = (x - 2.0) / 18.0
        cy = 12.4 + 1.1 * t
        # Plump rounded chestnut kettle profile swelling wider in the middle
        if t <= 0.0:
            ry = 1.6
        else:
            ry = 9.7 * (t ** 0.36) * (1.06 - 0.09 * (t ** 1.5))
        y0 = int(math.ceil(cy - ry))
        y1 = int(math.floor(cy + ry))
        shell_bounds[x] = (cy, max(1.0, ry))
        for y in range(y0, y1 + 1):
            if not in_rim_outer(x, y):
                shell_set.add((x, y))

    # Rear chestnut apex tip at (1, 12)
    shell_set.add((1, 12))
    shell_bounds[1] = (12.0, 1.0)

    # Render base 3D shaded brown chestnut shell
    for (x, y) in sorted(shell_set):
        is_out = any(
            (x + dx, y + dy) not in shell_set and not in_rim_outer(x + dx, y + dy)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_out:
            col = PAL["darkwood"][0] if y >= 18 else PAL["wood"][0]
            pset(px, w, h, x, y, col)
        else:
            cy, ry = shell_bounds[x]
            ny = (y - cy) / ry
            nx = (x - 11.0) / 9.5
            # Top-left directional illumination across the curved barrel top & side
            light = -0.68 * ny - 0.24 * nx + 0.32 * math.sqrt(max(0.0, 1.0 - min(1.0, ny * ny)))
            if light > 0.62:
                col = PAL["wood"][6] if (x + y) % 2 == 0 else PAL["wood"][5]
            elif light > 0.36:
                col = PAL["wood"][5]
            elif light > 0.12:
                col = PAL["wood"][4]
            elif light > -0.14:
                col = PAL["wood"][3]
            elif light > -0.38:
                col = PAL["wood"][2]
            else:
                col = PAL["wood"][1] if y < 20 else PAL["darkwood"][2]
            pset(px, w, h, x, y, col)

    # Radial protruding chestnut husk spines around the outer barrel silhouette
    # Each tuple: (tip_x, tip_y, base_x, base_y, shadow_x, shadow_y, tip_col)
    outer_spines = [
        # Top dome spines (catching bright top-left light)
        (6, 2, 6, 3, 7, 2, PAL["cedar"][5]),
        (9, 1, 9, 2, 10, 2, PAL["cedar"][6]),
        (12, 1, 12, 2, 13, 2, PAL["cedar"][6]),
        (15, 1, 15, 2, 16, 2, PAL["cedar"][5]),
        (18, 2, 18, 3, 19, 2, PAL["cedar"][4]),
        # Upper-left curve spines
        (3, 5, 4, 6, 3, 6, PAL["cedar"][5]),
        (2, 7, 3, 8, 2, 8, PAL["cedar"][5]),
        (1, 10, 2, 10, 1, 11, PAL["cedar"][4]),
        # Lower-left curve spines (shaded brown)
        (1, 14, 2, 14, 1, 15, PAL["wood"][4]),
        (2, 17, 3, 17, 3, 18, PAL["wood"][3]),
        (4, 20, 5, 19, 5, 20, PAL["wood"][3]),
    ]
    for tx, ty, bx, by, sx, sy, tcol in outer_spines:
        pset(px, w, h, sx, sy, PAL["wood"][0])
        pset(px, w, h, bx, by, tcol)
        pset(px, w, h, tx, ty, PAL["wood"][0])
        # Crisp bright thorn pixel right inside the dark silhouette tip
        pset(px, w, h, bx, by, tcol)

    # Add extra 2px protruding outlined thorns along the top/left husk silhouette
    thorn_peaks = [
        (8, 2, PAL["cedar"][6]),
        (11, 2, PAL["cedar"][6]),
        (14, 2, PAL["cedar"][5]),
        (5, 4, PAL["cedar"][5]),
        (3, 7, PAL["cedar"][5]),
        (2, 10, PAL["cedar"][4]),
        (2, 12, PAL["cedar"][4]),
        (2, 14, PAL["wood"][4]),
        (3, 16, PAL["wood"][4]),
    ]
    for px_x, px_y, pcol in thorn_peaks:
        pset(px, w, h, px_x, px_y, pcol)
        for dx, dy in [(-1, 0), (0, -1)]:
            nx, ny = px_x + dx, px_y + dy
            if 1 <= nx < w and 1 <= ny < h and px[nx, ny][3] == 0:
                pset(px, w, h, nx, ny, PAL["wood"][0])

    # Interior spiky chestnut burr clusters across the curved shell surface
    burrs = [
        (6, 6, True), (9, 5, True), (12, 5, True), (15, 5, True),
        (5, 9, True), (8, 8, True), (11, 8, True), (14, 8, True),
        (4, 12, False), (7, 11, True), (10, 11, True), (13, 11, False),
        (5, 15, False), (8, 14, False), (11, 14, False), (13, 15, False),
        (7, 17, False), (10, 17, False),
    ]
    for bx, by, is_lit in burrs:
        if (bx, by) in shell_set:
            if is_lit:
                pset(px, w, h, bx, by, PAL["cedar"][6] if by <= 7 else PAL["cedar"][5])
                if (bx - 1, by - 1) in shell_set and bx > 4:
                    pset(px, w, h, bx - 1, by - 1, PAL["cedar"][4])
                if (bx + 1, by + 1) in shell_set:
                    pset(px, w, h, bx + 1, by + 1, PAL["wood"][1])
            else:
                pset(px, w, h, bx, by, PAL["wood"][5] if by <= 15 else PAL["wood"][4])
                if (bx + 1, by + 1) in shell_set:
                    pset(px, w, h, bx + 1, by + 1, PAL["darkwood"][1])

    # 4 rawhide drum tension cleats/laces fastening the front rim to the husk kettle
    for ly in (6, 10, 15, 19):
        lx = 15 if ly in (6, 19) else 13
        pset(px, w, h, lx, ly, PAL["cream"][4] if ly <= 10 else PAL["cream"][3])
        pset(px, w, h, lx + 1, ly, PAL["cream"][5] if ly <= 10 else PAL["cream"][4])
        pset(px, w, h, lx, ly + 1, PAL["wood"][0])

    # 4. Low fork wooden stand cradling the front underside of the drum (pale cedar wood)
    front_stand = set()
    # Left fork arm rising up the lower-left side of the barrel + splayed left foot
    for pt in draw_line_pts(11, 18, 13, 23):
        for dx in (0, 1, 2):
            front_stand.add((pt[0] + dx, pt[1]))
    for pt in draw_line_pts(13, 23, 10, 28):
        for dx in (0, 1, 2):
            front_stand.add((pt[0] + dx, pt[1]))
    # Curved cradle cross-saddle supporting the barrel bottom
    for x in range(12, 21):
        yc = 22 if x in (12, 13, 20) else 23
        for dy in (0, 1, 2):
            front_stand.add((x, yc + dy))
    # Right fork arm & splayed right foot
    for pt in draw_line_pts(19, 22, 21, 27):
        for dx in (0, 1, 2):
            front_stand.add((pt[0] + dx, pt[1]))

    # Remove stand pixels that overlap the front glossy rim so the tilted head projects forward
    front_stand = {p for p in front_stand if not in_rim_outer(p[0], p[1]) or p[1] >= 23}

    for (x, y) in sorted(front_stand):
        is_out = any((x + dx, y + dy) not in front_stand for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_out:
            pset(px, w, h, x, y, PAL["cedar"][0])
        else:
            if (x, y - 2) not in front_stand or x <= 12:
                col = PAL["cedar"][6] if y <= 23 else PAL["cedar"][5]
            elif y >= 26 or x >= 20:
                col = PAL["cedar"][3]
            else:
                col = PAL["cedar"][4]
            pset(px, w, h, x, y, col)

    # 5. Glossy brown rim (with horizontal right pointed tip) + taut cream hide drumhead
    rim_set = set()
    hide_set = set()
    for y in range(3, 25):
        for x in range(13, 29):
            if in_hide(x, y):
                hide_set.add((x, y))
            elif in_rim_outer(x, y):
                rim_set.add((x, y))

    # Render glossy brown chestnut rim (cha ramp)
    for (x, y) in sorted(rim_set):
        is_outer = any(
            (x + dx, y + dy) not in rim_set and (x + dx, y + dy) not in hide_set
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_outer:
            # Left join blends against dark shell outline; outer border uses cha[0]
            pset(px, w, h, x, y, PAL["cha"][0])
        else:
            ang = math.atan2(y - rim_cy, x - rim_cx)
            # Specular gloss highlight arc on top-left & pointed right tip sheen
            if -2.65 <= ang <= -1.05:
                col = PAL["cha"][7] if -2.2 <= ang <= -1.55 else PAL["cha"][6]
            elif -3.15 <= ang < -2.65 or -1.05 < ang <= -0.35:
                col = PAL["cha"][5]
            elif x >= 26 and 12 <= y <= 14:
                col = PAL["cha"][5] if y == 13 else PAL["cha"][3]
            elif 0.5 <= ang <= 2.1:
                col = PAL["cha"][2] if (x + y) % 3 != 0 else PAL["cha"][3]
            else:
                col = PAL["cha"][3]
            pset(px, w, h, x, y, col)

    # Extra crisp specular gloss gleam pixels on upper-left hoop & pointed right bezel tip
    pset(px, w, h, 17, 6, PAL["cha"][7])
    pset(px, w, h, 18, 5, PAL["cha"][7])
    pset(px, w, h, 19, 5, PAL["cha"][6])
    pset(px, w, h, 16, 8, PAL["cha"][6])
    pset(px, w, h, 27, 13, PAL["cha"][5])

    # Render smooth taut pale cream hide drumhead (zero facial-like marks)
    for (x, y) in sorted(hide_set):
        left_rim = (x - 1, y) in rim_set
        up_rim = (x, y - 1) in rim_set
        right_rim = (x + 1, y) in rim_set
        down_rim = (x, y + 1) in rim_set

        if (left_rim and up_rim) or (left_rim and y <= 14) or (up_rim and x <= 21):
            # Subtle recessed cast shadow from the raised glossy hoop along upper-left inner lip
            col = PAL["cream"][2] if (x + y) % 2 == 0 else PAL["cream"][1]
        elif right_rim or down_rim:
            col = PAL["cream"][3]
        else:
            # Smooth diagonal parchment lighting across the flat drumskin
            g = (x - 17.0) * 0.45 + (y - 7.0) * 0.35
            if g < 2.2:
                col = PAL["cream"][6]
            elif g < 4.8:
                col = PAL["cream"][5]
            else:
                col = PAL["cream"][4]
        pset(px, w, h, x, y, col)

    # 6. Padded bass-drum mallet lying beside the drum in the front-right foreground
    # Turned wooden shaft from (16, 29) to (25, 26)
    handle_core = draw_line_pts(16, 29, 24, 26)
    handle_set = set()
    for hx, hy in handle_core:
        handle_set.add((hx, hy))
        handle_set.add((hx, hy + 1))

    # Outline around wooden mallet handle
    for (hx, hy) in handle_set:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = hx + dx, hy + dy
            if (nx, ny) not in handle_set and nx <= 25:
                pset(px, w, h, nx, ny, PAL["floorwood"][0])

    for hx, hy in handle_core:
        pset(px, w, h, hx, hy, PAL["floorwood"][5] if hx % 2 == 0 else PAL["floorwood"][4])
        pset(px, w, h, hx, hy + 1, PAL["floorwood"][2])

    # Crimson cord collar binding the wool beater ball to the wooden shaft (x=25, y=25..27)
    pset(px, w, h, 25, 24, PAL["maple"][0])
    pset(px, w, h, 25, 25, PAL["maple"][4])
    pset(px, w, h, 25, 26, PAL["maple"][3])
    pset(px, w, h, 25, 27, PAL["maple"][1])
    pset(px, w, h, 25, 28, PAL["maple"][0])

    # Round fluffy white wool/felt bass-drum beater head (x=26..30, y=23..28)
    beater_pixels = {
        (27, 23): PAL["white"][0], (28, 23): PAL["white"][0],
        (26, 24): PAL["white"][0], (27, 24): PAL["white"][6], (28, 24): PAL["white"][5], (29, 24): PAL["white"][0],
        (26, 25): PAL["white"][6], (27, 25): PAL["white"][6], (28, 25): PAL["white"][5], (29, 25): PAL["white"][3], (30, 25): PAL["white"][0],
        (26, 26): PAL["white"][5], (27, 26): PAL["white"][4], (28, 26): PAL["white"][3], (29, 26): PAL["white"][2], (30, 26): PAL["white"][0],
        (26, 27): PAL["white"][0], (27, 27): PAL["white"][3], (28, 27): PAL["white"][2], (29, 27): PAL["white"][0],
        (27, 28): PAL["white"][0], (28, 28): PAL["white"][0],
    }
    for (bx, by), bcol in beater_pixels.items():
        pset(px, w, h, bx, by, bcol)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to ensure PIL drawing pipeline compatibility
    _ = ImageDraw

    sprites = [
        ("fa-moonleaf-floor-cushion", (32, 16), draw_moonleaf_floor_cushion()),
        ("fa-chestnut-shell-bass-drum", (32, 32), draw_chestnut_shell_bass_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()