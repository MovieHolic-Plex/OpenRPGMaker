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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def pset(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def in_ellipse(x, y, cx, cy, rx, ry):
    if rx <= 0 or ry <= 0:
        return False
    dx = (x - cx) / rx
    dy = (y - cy) / ry
    return (dx * dx + dy * dy) <= 1.0


def mask_outline(mask):
    h = len(mask)
    w = len(mask[0])
    out = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if x == 0 or x == w - 1 or y == 0 or y == h - 1:
                out[y][x] = True
            elif not (mask[y - 1][x] and mask[y + 1][x] and mask[y][x - 1] and mask[y][x + 1]):
                out[y][x] = True
    return out


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_copper_soaking_boot():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cu = PAL["orange"]
    dw = PAL["darkwood"]
    lf = PAL["foliage"]
    tl = PAL["teal"]
    ch = PAL["cha"]
    sh_in = PAL["asphalt"][0]
    sh_out = PAL["pavement"][0]

    # 1. Soft opaque contact shadow beneath broad sole
    def in_shadow(x, y):
        return (
            in_ellipse(x, y, 12.2, 25.6, 8.8, 3.8)
            or in_ellipse(x, y, 20.8, 26.8, 8.4, 3.7)
            or in_ellipse(x, y, 16.5, 26.2, 7.2, 3.7)
        )

    sh_mask = [[in_shadow(x, y) for x in range(32)] for y in range(32)]
    sh_edge = mask_outline(sh_mask)
    for y in range(32):
        for x in range(32):
            if sh_mask[y][x]:
                pset(img, x, y, sh_out if sh_edge[y][x] else sh_in)

    # 2. Broad sole (2px vertical thickness + wide welt flange around heel & projecting toe)
    def in_sole_slice(x, y, dy):
        return (
            in_ellipse(x, y, 11.2, 23.4 + dy, 8.2, 3.5)
            or in_ellipse(x, y, 20.0, 24.8 + dy, 8.0, 3.6)
            or in_ellipse(x, y, 15.6, 24.1 + dy, 6.8, 3.5)
        )

    sole_top = [[in_sole_slice(x, y, 0.0) for x in range(32)] for y in range(32)]
    sole_all = [
        [in_sole_slice(x, y, 0.0) or in_sole_slice(x, y, 1.0) or in_sole_slice(x, y, 1.9) for x in range(32)]
        for y in range(32)
    ]
    sole_edge = mask_outline(sole_all)
    for y in range(32):
        for x in range(32):
            if not sole_all[y][x]:
                continue
            if sole_edge[y][x]:
                pset(img, x, y, dw[0])
            elif sole_top[y][x]:
                # Top exposed sole welt
                c = dw[5] if (x + y < 34) else (dw[4] if x < 22 else dw[3])
                pset(img, x, y, c)
            else:
                # Front/side thickness of broad sole
                c = dw[3] if x < 14 else (dw[2] if x < 22 else dw[1])
                pset(img, x, y, c)

    # Sole welt stitch/tack dots
    for sx, sy in [(5, 24), (8, 26), (12, 27), (16, 27), (20, 28), (24, 27), (26, 25)]:
        if sole_all[sy][sx] and not sole_edge[sy][sx]:
            pset(img, sx, sy, ch[5])

    # 3. Squat copper boot vat body (cylindrical shaft + forward-right rounded toe)
    def in_boot_body(x, y):
        # Vertical cylindrical shaft
        in_shaft = (4.7 <= x <= 18.3) and (7.5 <= y <= 22.8)
        if in_shaft:
            if y > 20.0 and not in_ellipse(x, y, 11.5, 20.5, 6.8, 3.3):
                in_shaft = False
        in_cuff_base = in_ellipse(x, y, 11.5, 8.0, 6.9, 3.4)
        # Heel base
        in_heel = in_ellipse(x, y, 11.5, 22.4, 6.8, 3.2)
        # Sloping instep & vamp bridging shaft into rounded toe
        in_instep = in_ellipse(x, y, 15.4, 19.8, 6.2, 4.3) or in_ellipse(x, y, 14.0, 17.8, 5.4, 3.7)
        # Rounded bulbous toe cap projecting forward-right (top dome + vertical front wall)
        in_toe_dome = in_ellipse(x, y, 19.8, 21.3, 6.6, 4.2)
        in_toe_wall = in_ellipse(x, y, 19.8, 23.4, 6.6, 3.3) or (
            13.4 <= x <= 26.3 and 21.0 <= y <= 23.5 and in_ellipse(x, 21.3, 19.8, 21.3, 6.6, 4.2)
        )
        return in_shaft or in_cuff_base or in_heel or in_instep or in_toe_dome or in_toe_wall

    boot_mask = [[in_boot_body(x, y) for x in range(32)] for y in range(32)]
    boot_edge = mask_outline(boot_mask)

    for y in range(32):
        for x in range(32):
            if not boot_mask[y][x]:
                continue
            if boot_edge[y][x]:
                pset(img, x, y, cu[0])
                continue

            # Determine shading region: shaft vs instep bend vs bulbous rounded toe
            if x >= 15 and y >= 15:
                # 3D rounded toe dome & front wall
                nx = (x - 19.6) / 6.6
                ny = (y - 20.6) / 4.6
                # Top-left directional light
                light = -0.62 * nx - 0.72 * ny + 0.35
                if y >= 24 or (x >= 24 and y >= 22):
                    col = cu[1]
                elif light > 0.52:
                    col = cu[5]
                elif light > 0.24:
                    col = cu[4]
                elif light > -0.12:
                    col = cu[3]
                elif light > -0.42:
                    col = cu[2]
                else:
                    col = cu[1]
            else:
                # Cylindrical copper shaft (lit from top-left)
                nx = (x - 11.5) / 6.8
                if nx < -0.52:
                    col = cu[3]
                elif nx < -0.15:
                    col = cu[5] if (-0.42 <= nx <= -0.25 and 10 <= y <= 20) else cu[4]
                elif nx < 0.28:
                    col = cu[3]
                elif nx < 0.62:
                    col = cu[2]
                else:
                    col = cu[1]
                # Crease shadow where ankle bends into projecting instep
                if 13 <= x <= 17 and 14 <= y <= 17 and (x + y >= 29):
                    col = cu[1] if x >= 16 else cu[2]
                # Bottom bounce/occlusion near sole
                if y >= 23:
                    col = cu[1] if x >= 12 else cu[2]

            pset(img, x, y, col)

    # Hammered copper specular highlight on rounded toe top plane
    for hx, hy in [(18, 18), (19, 18), (20, 18), (18, 19), (19, 19)]:
        if boot_mask[hy][hx] and not boot_edge[hy][hx]:
            pset(img, hx, hy, cu[5])

    # Riveted copper vertical shaft seam & arched toe-cap seam
    for sy in range(11, 23):
        if boot_mask[sy][11] and not boot_edge[sy][11]:
            pset(img, 11, sy, cu[2] if sy % 2 == 0 else cu[1])
        if sy in (13, 16, 19, 22) and boot_mask[sy][10]:
            pset(img, 10, sy, cu[5])

    toe_seam = [(14, 22), (15, 20), (16, 18), (17, 17), (19, 16), (21, 16)]
    for sx, sy in toe_seam:
        if boot_mask[sy][sx] and not boot_edge[sy][sx]:
            pset(img, sx, sy, cu[1])
        if boot_mask[sy + 1][sx + 1] and not boot_edge[sy + 1][sx + 1]:
            pset(img, sx + 1, sy + 1, cu[4])

    # Horizontal copper reinforcing band around upper vat shaft
    for bx in range(5, 19):
        by = 12 + (1 if 8 <= bx <= 14 else 0)
        if boot_mask[by][bx] and not boot_edge[by][bx]:
            pset(img, bx, by, cu[4] if bx < 11 else (cu[3] if bx < 15 else cu[2]))
        if boot_mask[by + 1][bx] and not boot_edge[by + 1][bx]:
            pset(img, bx, by + 1, cu[1])

    # 4. Open rolled copper cuff at top + soaking liquid + mounded green leaves
    cuff_outer = [[in_ellipse(x, y, 11.5, 7.2, 7.4, 3.8) for x in range(32)] for y in range(32)]
    cuff_inner = [[in_ellipse(x, y, 11.5, 7.1, 5.6, 2.5) for x in range(32)] for y in range(32)]
    cuff_edge = mask_outline(cuff_outer)

    for y in range(32):
        for x in range(32):
            if not cuff_outer[y][x]:
                continue
            if cuff_edge[y][x]:
                pset(img, x, y, cu[0])
            elif cuff_inner[y][x]:
                # Dark herbal soaking bath inside cuff
                pset(img, x, y, tl[0] if (x + y) % 2 == 0 else tl[1])
            else:
                # Thick rolled copper rim
                if y <= 6:
                    c = cu[5] if x < 11 else (cu[4] if x < 15 else cu[2])
                else:
                    c = cu[5] if x < 10 else (cu[4] if x < 14 else cu[2])
                pset(img, x, y, c)

    # Inner dark lip below back rim
    for x in range(6, 17):
        for y in range(5, 8):
            if cuff_inner[y][x] and not cuff_inner[y - 1][x]:
                pset(img, x, y, cu[1])

    # Lush soaking green leaves packed inside and mounding slightly above the open cuff
    leaves = [
        # (cx, cy, rx, ry, angle_deg, base_idx)
        (8.2, 5.8, 3.2, 2.0, -28, 3),
        (14.6, 5.7, 3.3, 2.0, 26, 2),
        (11.4, 4.6, 3.5, 2.2, -8, 4),
        (9.4, 7.3, 3.1, 1.8, 15, 4),
        (13.6, 7.4, 3.0, 1.8, -18, 3),
        (11.5, 6.4, 2.8, 1.8, 6, 5),
    ]

    leaf_owner = [[-1] * 32 for _ in range(32)]
    leaf_local = [[(0.0, 0.0)] * 32 for _ in range(32)]
    for idx, (lcx, lcy, lrx, lry, ang, _) in enumerate(leaves):
        rad = math.radians(ang)
        ca, sa = math.cos(rad), math.sin(rad)
        for y in range(2, 11):
            for x in range(4, 19):
                # Keep leaves tucked behind the front copper rim lip
                if y >= 9 and not cuff_inner[y][x]:
                    continue
                dx = x - lcx
                dy = y - lcy
                ux = (dx * ca + dy * sa) / lrx
                uy = (-dx * sa + dy * ca) / lry
                if ux * ux + uy * uy <= 1.0:
                    leaf_owner[y][x] = idx
                    leaf_local[y][x] = (ux, uy)

    leaf_mask = [[leaf_owner[y][x] >= 0 for x in range(32)] for y in range(32)]
    leaf_edge = mask_outline(leaf_mask)

    for y in range(2, 11):
        for x in range(4, 19):
            idx = leaf_owner[y][x]
            if idx < 0:
                continue
            if leaf_edge[y][x] and (y <= 7 or not cuff_inner[y][x]):
                pset(img, x, y, lf[0])
                continue
            ux, uy = leaf_local[y][x]
            base = leaves[idx][5]
            # Leaf midrib vein + top-left lighting
            if abs(uy) < 0.22 and ux > -0.6:
                shade = min(6, base + 2)
            elif ux + uy < -0.35:
                shade = min(6, base + 1)
            elif ux + uy > 0.45:
                shade = max(1, base - 2)
            else:
                shade = base
            # Crevice outline between overlapping leaves
            for nx, ny in ((x - 1, y), (x, y - 1)):
                if 0 <= nx < 32 and 0 <= ny < 32 and leaf_owner[ny][nx] not in (-1, idx):
                    shade = max(1, min(shade, 2))
            pset(img, x, y, lf[shade])

    # Redraw front-most rolled copper cuff lip so leaves clearly sit inside the open cuff
    for y in range(8, 12):
        for x in range(5, 19):
            if cuff_outer[y][x] and not cuff_inner[y][x] and y >= 8:
                if cuff_edge[y][x]:
                    pset(img, x, y, cu[0])
                elif y == 8 and (x <= 6 or x >= 17):
                    continue
                else:
                    c = cu[5] if x < 10 else (cu[4] if x < 14 else (cu[3] if x < 16 else cu[2]))
                    pset(img, x, y, c)

    return img


def draw_seed_oil_flask_raft():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ck = PAL["cedar"]
    rp = PAL["straw"]
    yl = PAL["yellow"]
    wh = PAL["white"]
    sh_in = PAL["asphalt"][0]
    sh_out = PAL["pavement"][0]

    rng = random.Random(1337)

    # 1. Soft opaque contact shadow under the three cork logs
    for y in range(25, 31):
        for x in range(2, 29):
            in_main = (4 <= x <= 26 and 26 <= y <= 29) or in_ellipse(x, y, 5.0, 27.5, 2.8, 2.2) or in_ellipse(x, y, 25.0, 27.5, 2.8, 2.2)
            if in_main:
                is_outer = (y == 29 or x <= 3 or x >= 26 or (y == 28 and (x == 4 or x == 25)))
                pset(img, x, y, sh_out if is_outer else sh_in)

    # 2. Three thick horizontal cork logs lashed side-by-side (3/4 top-down stacked back-to-front)
    logs = [
        # (x0, x1, y0, y1, end_rx)
        (3, 25, 4, 11, 2.1),   # Back cork log
        (2, 26, 11, 19, 2.3),  # Middle cork log (staggered 1px wider)
        (3, 25, 19, 28, 2.2),  # Front cork log (shows top plane + thick front bark face)
    ]

    for li, (x0, x1, y0, y1, erx) in enumerate(logs):
        cy = 0.5 * (y0 + y1)
        ry = 0.5 * (y1 - y0) + 0.35
        log_mask = [[False] * 32 for _ in range(32)]
        left_face = [[False] * 32 for _ in range(32)]

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                in_left = in_ellipse(x, y, x0 + erx, cy, erx + 0.3, ry)
                in_right = in_ellipse(x, y, x1 - erx, cy, erx + 0.3, ry)
                in_mid = (x0 + erx <= x <= x1 - erx) and (abs(y - cy) <= ry)
                if in_left or in_right or in_mid:
                    log_mask[y][x] = True
                    if in_ellipse(x, y, x0 + erx - 0.2, cy, erx, ry - 0.2):
                        left_face[y][x] = True

        log_edge = mask_outline(log_mask)

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if not log_mask[y][x]:
                    continue
                if log_edge[y][x]:
                    pset(img, x, y, ck[0])
                    continue

                if left_face[y][x]:
                    # Cut circular cork end-grain on left end of each log
                    dist = math.hypot((x - (x0 + erx)) / max(1.0, erx), (y - cy) / max(1.0, ry))
                    if dist < 0.36:
                        c = ck[2]  # Dark cork pith center
                    elif dist < 0.72:
                        c = ck[5] if (y <= cy) else ck[4]
                    else:
                        c = ck[4] if (y <= cy) else ck[3]
                    pset(img, x, y, c)
                else:
                    # 3/4 cylindrical cork bark surface (top plane brighter, front/bottom shaded)
                    ny = (y - y0) / max(1.0, (y1 - y0))
                    if ny < 0.28:
                        idx = 5
                    elif ny < 0.52:
                        idx = 4
                    elif ny < 0.76:
                        idx = 3
                    else:
                        idx = 2

                    # Right-side falloff from top-left light
                    if x >= x1 - 3:
                        idx = max(1, idx - 1)
                    if li == 1 and 9 <= x <= 21:
                        # Cradle recess shadow under flask
                        idx = max(1, idx - 1)

                    # Porous rough cork bark speckles & fissures
                    rval = rng.random()
                    if rval < 0.14:
                        idx = max(1, idx - 1)
                    elif rval > 0.90 and ny < 0.55:
                        idx = min(6, idx + 1)

                    pset(img, x, y, ck[idx])

    # 3. Rope lashings binding the three logs side by side (left at x=6..7, right at x=21..22)
    for lx in (6, 21):
        for y in range(4, 29):
            # Only draw lashing where a log exists
            has_log = any(img.getpixel((lx, y))[3] == 255 or img.getpixel((lx + 1, y))[3] == 255 for _ in (0,))
            if not has_log:
                continue
            is_groove = y in (11, 19)
            is_end = y in (4, 28)
            for dx in (-1, 0, 1, 2):
                px = lx + dx
                if img.getpixel((px, y))[3] == 0 and not is_groove:
                    continue
                if dx in (-1, 2):
                    if is_groove:
                        pset(img, px, y, rp[0])
                    elif img.getpixel((px, y))[3] == 255:
                        # Subtle rope border shadow on bark
                        pset(img, px, y, ck[0] if y >= 24 else ck[1])
                else:
                    if is_end or is_groove:
                        c = rp[1] if (dx == 1 and is_groove) else (rp[3] if not is_end else rp[0])
                        if is_groove and dx == 0:
                            c = rp[4]
                    else:
                        # Twisted double-strand rope shading in 3/4 view
                        twist = (y + dx) % 2 == 0
                        if y < 19:
                            c = rp[5] if twist else rp[3]
                        elif y < 23:
                            c = rp[4] if twist else rp[3]
                        elif y < 26:
                            c = rp[3] if twist else rp[2]
                        else:
                            c = rp[1]
                    pset(img, px, y, c)

    # Cradle shadow cast by the square flask onto the logs
    for y in range(19, 22):
        for x in range(8, 23):
            if img.getpixel((x, y))[3] == 255:
                pset(img, x, y, ck[1] if y == 21 else ck[0])

    # 4. Flat square glass flask of yellow oil cradled in center (3/4 top square + front thickness)
    fx0, fx1 = 8, 21
    fy_top0, fy_top1 = 5, 15   # 14x11 foreshortened flat square top plane
    fy_bot = 20                # 5px vertical glass thickness front wall

    for y in range(fy_top0, fy_bot + 1):
        for x in range(fx0, fx1 + 1):
            # Rounded square corners
            if (x in (fx0, fx1) and y in (fy_top0, fy_bot)) or (x in (fx0, fx1) and y == fy_top0 + 1 and x == fx1):
                continue

            is_border = (
                x == fx0
                or x == fx1
                or y == fy_top0
                or y == fy_bot
                or (x == fx0 + 1 and y in (fy_top0, fy_bot))
                or (x == fx1 - 1 and y in (fy_top0, fy_bot))
            )
            if is_border:
                pset(img, x, y, yl[0])
                continue

            if y < fy_top1:
                # Top flat square face of the oil flask
                if x == fx0 + 1 or y == fy_top0 + 1:
                    # Bright top-left thick glass inner bevel
                    c = wh[6] if (x <= fx0 + 5 and y <= fy_top0 + 3) else yl[5]
                elif x == fx1 - 1 or y == fy_top1 - 1:
                    c = yl[3]
                else:
                    # Luminous golden seed oil interior gradient
                    diag = (x - fx0) + (y - fy_top0)
                    if diag <= 7:
                        c = yl[5]
                    elif diag <= 13:
                        c = yl[4]
                    elif diag <= 17:
                        c = yl[3]
                    else:
                        c = yl[2]
                pset(img, x, y, c)
            elif y == fy_top1:
                # Front glass shoulder ridge between top face and front face
                c = wh[6] if x <= fx0 + 4 else (yl[5] if x <= fx1 - 4 else yl[4])
                pset(img, x, y, c)
            else:
                # Front vertical face of flat square flask showing oil depth
                if x == fx0 + 1:
                    c = yl[4] if y <= fy_top1 + 2 else yl[3]
                elif x == fx1 - 1:
                    c = yl[3] if y == fy_top1 + 1 else yl[1]
                else:
                    if y == fy_top1 + 1:
                        c = yl[3] if x < 16 else yl[2]
                    elif y == fy_bot - 1:
                        c = yl[1]
                    else:
                        c = yl[2] if x < 16 else yl[1]
                pset(img, x, y, c)

    # Glass specular shine & golden oil air-bubble meniscus on top face
    pset(img, 11, 8, wh[6])
    pset(img, 12, 8, wh[6])
    pset(img, 11, 9, yl[5])
    pset(img, 17, 13, yl[3])

    # 5. Short corked glass neck pointing right over the right end of the middle log
    # Glass neck channel (x=21..24, y=10..15) + flared glass lip (x=25, y=9..16)
    for y in range(10, 16):
        for x in range(21, 25):
            if y in (10, 15):
                pset(img, x, y, yl[0])
            elif y == 11:
                pset(img, x, y, wh[5] if x < 24 else yl[5])
            elif y == 12:
                pset(img, x, y, yl[4])
            elif y == 13:
                pset(img, x, y, yl[3])
            else:
                pset(img, x, y, yl[1])

    # Flared glass bottle lip at x=25
    for y in range(9, 17):
        if y in (9, 16):
            pset(img, 25, y, yl[0])
        elif y == 10:
            pset(img, 25, y, wh[6])
        elif y in (11, 12):
            pset(img, 25, y, yl[5])
        elif y in (13, 14):
            pset(img, 25, y, yl[3])
        else:
            pset(img, 25, y, yl[1])

    # Tapered cork stopper projecting over the log end (x=26..29, y=10..15)
    for y in range(10, 16):
        for x in range(26, 30):
            if x == 29 and y in (10, 15):
                continue
            is_edge = (
                y == 10
                or y == 15
                or x == 29
                or (x == 28 and y in (10, 15))
            )
            if is_edge:
                pset(img, x, y, ck[0])
            elif y == 11:
                pset(img, x, y, ck[6] if x == 26 else ck[5])
            elif y == 12:
                pset(img, x, y, ck[5] if x < 28 else ck[4])
            elif y == 13:
                pset(img, x, y, ck[4] if x == 26 else ck[3])
            else:
                pset(img, x, y, ck[2])

    return img


def draw_wool_dauber(img, handle_pts, collar_center, collar_ang, puffs, ramp):
    wd = PAL["cedar"]
    rp = PAL["straw"]
    cr = PAL["cream"]

    # 1. Stout wooden stick handle descending into the tub
    draw = ImageDraw.Draw(img)
    draw.polygon(handle_pts, fill=wd[3], outline=wd[0])
    # Highlight left edge of handle
    xs = [p[0] for p in handle_pts]
    ys = [p[1] for p in handle_pts]
    for y in range(max(0, min(ys)), min(32, max(ys) + 1)):
        row_x = [x for x in range(max(0, min(xs) - 1), min(32, max(xs) + 2)) if img.getpixel((x, y)) == wd[3]]
        if row_x:
            pset(img, row_x[0], y, wd[5])
            if len(row_x) >= 3:
                pset(img, row_x[-1], y, wd[2])

    # 2. Fist-wide bumpy wool head formed from clustered round tufts
    wool_mask = [[False] * 32 for _ in range(32)]
    puff_owner = [[-1] * 32 for _ in range(32)]
    min_x, max_x, min_y, max_y = 31, 0, 31, 0

    for pi, (pcx, pcy, pr) in enumerate(puffs):
        for y in range(32):
            for x in range(32):
                if (x - pcx) ** 2 + (y - pcy) ** 2 <= pr * pr:
                    wool_mask[y][x] = True
                    puff_owner[y][x] = pi
                    min_x = min(min_x, x)
                    max_x = max(max_x, x)
                    min_y = min(min_y, y)
                    max_y = max(max_y, y)

    wool_edge = mask_outline(wool_mask)
    hcx = 0.5 * (min_x + max_x)
    hcy = 0.5 * (min_y + max_y)
    hrx = max(1.0, 0.5 * (max_x - min_x))
    hry = max(1.0, 0.5 * (max_y - min_y))
    hi = len(ramp) - 1

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            if not wool_mask[y][x]:
                continue
            if wool_edge[y][x]:
                pset(img, x, y, ramp[0])
                continue

            # 3/4 top-left spherical shading + fleecy tuft dimples
            nx = (x - hcx) / hrx
            ny = (y - hcy) / hry
            light = -0.62 * nx - 0.68 * ny + 0.25

            if light > 0.62:
                idx = hi
            elif light > 0.28:
                idx = hi - 1
            elif light > -0.08:
                idx = max(2, hi - 2)
            elif light > -0.42:
                idx = max(1, hi - 3)
            else:
                idx = 1

            # Subtle wool tuft crease texture where sub-puffs meet
            pi = puff_owner[y][x]
            if pi > 0 and ((x + y * 2) % 5 == 0):
                idx = max(1, idx - 1)
            for dx, dy in ((-1, 0), (0, -1)):
                if 0 <= x + dx < 32 and 0 <= y + dy < 32:
                    opi = puff_owner[y + dy][x + dx]
                    if opi != -1 and opi != pi and light < 0.35:
                        idx = max(1, idx - 1)

            pset(img, x, y, ramp[idx])

    # 3. Twine binding collar at base of wool head (+ tiny peek of natural cream wool at cinch)
    rad = math.radians(collar_ang)
    ca, sa = math.cos(rad), math.sin(rad)
    ccx, ccy = collar_center
    for y in range(max(0, int(ccy) - 4), min(32, int(ccy) + 5)):
        for x in range(max(0, int(ccx) - 5), min(32, int(ccx) + 6)):
            dx = x - ccx
            dy = y - ccy
            ux = dx * ca + dy * sa
            uy = -dx * sa + dy * ca
            if abs(ux) <= 2.6 and abs(uy) <= 1.25:
                if abs(ux) > 1.9 or abs(uy) > 0.85:
                    pset(img, x, y, rp[0])
                else:
                    pset(img, x, y, rp[5] if ux < -0.4 else (rp[4] if ux < 0.9 else rp[2]))
            elif abs(ux) <= 1.8 and -2.0 <= uy < -1.25 and wool_mask[y][x] and not wool_edge[y][x]:
                if (x + y) % 2 == 0:
                    pset(img, x, y, cr[4])


def draw_dye_swab_bucket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    st = PAL["steel"]
    oc = PAL["yellow"]
    br = PAL["brick"]
    ig = PAL["navy"]
    sh_in = PAL["asphalt"][0]
    sh_out = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under the low wooden tub
    for y in range(25, 31):
        for x in range(4, 28):
            if in_ellipse(x, y, 16.0, 27.3, 11.2, 3.3):
                edge = not in_ellipse(x, y, 16.0, 27.1, 10.0, 2.5)
                pset(img, x, y, sh_out if edge else sh_in)

    # 2. Back half of the low wooden tub's open elliptical mouth & dark stave interior
    rim_cx, rim_cy = 15.5, 16.6
    rim_rx, rim_ry = 11.6, 3.7
    in_rx, in_ry = 9.8, 2.5

    for y in range(12, 21):
        for x in range(3, 29):
            if in_ellipse(x, y, rim_cx, rim_cy, rim_rx, rim_ry):
                if not in_ellipse(x, y, rim_cx, rim_cy, rim_rx - 1.0, rim_ry - 0.8):
                    pset(img, x, y, wd[0])
                elif in_ellipse(x, y, rim_cx, rim_cy + 0.2, in_rx, in_ry):
                    # Dark coopered interior cavity
                    stave_seam = (x in (8, 12, 16, 20, 23))
                    c = wd[0] if (stave_seam or y <= 15) else (wd[2] if x < 15 else wd[1])
                    pset(img, x, y, c)
                else:
                    # Back wooden rim plane
                    c = wd[5] if x < 12 else (wd[4] if x < 20 else wd[3])
                    pset(img, x, y, c)

    # 3. Three fist-wide wool daubers fanning out of the tub (Ochre, Brick Red, Indigo)
    # Center dauber: Brick Red (tallest, slightly back)
    center_puffs = [
        (15.5, 5.8, 4.1),
        (13.0, 4.5, 2.3),
        (18.0, 4.5, 2.3),
        (15.5, 3.1, 2.3),
        (12.6, 6.8, 2.2),
        (18.4, 6.8, 2.2),
        (15.5, 7.8, 2.4),
    ]
    draw_wool_dauber(
        img,
        handle_pts=[(14, 11), (17, 11), (17, 19), (14, 19)],
        collar_center=(15.5, 10.6),
        collar_ang=0.0,
        puffs=center_puffs,
        ramp=br,
    )

    # Left dauber: Ochre (fanning out upper-left)
    left_puffs = [
        (6.0, 8.0, 4.0),
        (3.6, 7.2, 2.2),
        (5.2, 5.2, 2.3),
        (8.0, 5.8, 2.2),
        (3.8, 9.6, 2.2),
        (8.4, 8.6, 2.2),
        (6.4, 10.2, 2.2),
    ]
    draw_wool_dauber(
        img,
        handle_pts=[(8, 12), (11, 11), (14, 19), (11, 19)],
        collar_center=(9.1, 11.8),
        collar_ang=-32.0,
        puffs=left_puffs,
        ramp=oc,
    )

    # Right dauber: Indigo (fanning out upper-right)
    right_puffs = [
        (25.0, 8.0, 4.0),
        (27.4, 7.2, 2.2),
        (25.8, 5.2, 2.3),
        (23.0, 5.8, 2.2),
        (27.2, 9.6, 2.2),
        (22.6, 8.6, 2.2),
        (24.6, 10.2, 2.2),
    ]
    draw_wool_dauber(
        img,
        handle_pts=[(20, 11), (23, 12), (20, 19), (17, 19)],
        collar_center=(21.9, 11.8),
        collar_ang=32.0,
        puffs=right_puffs,
        ramp=ig,
    )

    # 4. Front half of the low wooden tub (overlapping handle bases for true 3/4 depth)
    base_cy = 25.4
    base_rx, base_ry = 10.3, 3.0

    def in_tub_front(x, y):
        if y < 17:
            return False
        # Front half of top rim
        in_front_rim = in_ellipse(x, y, rim_cx, rim_cy, rim_rx, rim_ry) and not in_ellipse(
            x, y, rim_cx, rim_cy + 0.2, in_rx, in_ry
        )
        if in_front_rim and y >= 17:
            return True
        # Tapered coopered front stave wall below the rim ellipse
        if 17 <= y <= 29:
            t = max(0.0, min(1.0, (y - rim_cy) / (base_cy - rim_cy)))
            cur_rx = rim_rx * (1.0 - t) + base_rx * t
            if y <= base_cy:
                # Must lie below the inner cavity opening so back cavity stays visible
                if abs(x - rim_cx) <= cur_rx:
                    if not in_ellipse(x, y, rim_cx, rim_cy + 0.2, in_rx, in_ry):
                        return True
            else:
                if in_ellipse(x, y, rim_cx, base_cy, base_rx, base_ry):
                    return True
        return False

    tub_front = [[in_tub_front(x, y) for x in range(32)] for y in range(32)]

    for y in range(17, 30):
        for x in range(3, 29):
            if not tub_front[y][x]:
                continue

            # Outer boundary outline of the wooden tub
            is_left_right_bottom_edge = (
                not tub_front[y][x - 1]
                or not tub_front[y][x + 1]
                or not tub_front[y + 1][x]
            )
            is_inner_rim_top = (not tub_front[y - 1][x]) and in_ellipse(x, y - 1, rim_cx, rim_cy + 0.2, in_rx, in_ry)

            if is_left_right_bottom_edge:
                pset(img, x, y, wd[0])
                continue

            # Front arc of the thick wooden rim (y roughly 17..20)
            in_rim_band = in_ellipse(x, y, rim_cx, rim_cy, rim_rx, rim_ry)
            if in_rim_band or is_inner_rim_top:
                if is_inner_rim_top and y == 18:
                    c = wd[2]
                else:
                    c = wd[6] if x < 13 else (wd[5] if x < 19 else (wd[4] if x < 24 else wd[3]))
                pset(img, x, y, c)
                continue

            # Vertical coopered wooden staves (lit top-left, shaded right & bottom)
            nx = (x - rim_cx) / base_rx
            if nx < -0.58:
                idx = 4
            elif nx < -0.15:
                idx = 6 if y < 23 else 5
            elif nx < 0.25:
                idx = 4
            elif nx < 0.62:
                idx = 3
            else:
                idx = 2 if y < 25 else 1

            if y >= 26:
                idx = max(1, idx - 1)

            # Vertical stave joints
            if x in (8, 12, 16, 20, 24):
                idx = max(1, idx - 2)

            pset(img, x, y, wd[idx])

    # Tiny dye stains on the front wooden rim matching each dauber above it
    pset(img, 8, 19, oc[3])
    pset(img, 15, 20, br[3])
    pset(img, 22, 19, ig[3])

    # Curved riveted iron hoop wrapping the low wooden tub
    for x in range(5, 27):
        nx = (x - rim_cx) / 10.8
        curve_y = int(round(22.2 + 2.1 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for dy in (0, 1):
            hy = curve_y + dy
            if 0 <= hy < 32 and tub_front[hy][x]:
                if x in (5, 26):
                    pset(img, x, hy, st[0])
                elif dy == 1:
                    c = st[2] if nx < 0.1 else (st[1] if nx < 0.55 else st[0])
                    pset(img, x, hy, c)
                else:
                    if nx < -0.55:
                        c = st[3]
                    elif nx < -0.10:
                        c = st[5]
                    elif nx < 0.30:
                        c = st[4]
                    elif nx < 0.65:
                        c = st[2]
                    else:
                        c = st[1]
                    # Bright iron rivets
                    if x in (10, 21):
                        c = st[6] if x == 10 else st[4]
                    pset(img, x, hy, c)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-copper-soaking-boot": draw_copper_soaking_boot(),
        "fa-seed-oil-flask-raft": draw_seed_oil_flask_raft(),
        "fa-dye-swab-bucket": draw_dye_swab_bucket(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()