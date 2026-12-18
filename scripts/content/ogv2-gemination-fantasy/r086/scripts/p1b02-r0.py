import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def ramp_rgba(name):
    return [(*hex_to_rgb(c), 255) for c in PALETTE[name]]


VALID_RGBS = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGBS:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(f"{sprite_id}: color {(r, g, b)} not in palette at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_giant_brass_carabiner():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    yel = ramp_rgba("yellow")
    stl = ramp_rgba("steel")
    pav = ramp_rgba("pavement")

    # 1. Build 3/4 top-plane mask of the D-shaped brass frame + broad near-end hinge
    brass_top = [[False] * w for _ in range(h)]
    segments = [
        (24.2, 6.2, 2.0, 20.5, 4.5, 2.4),
        (20.5, 4.5, 2.4, 13.5, 4.1, 2.6),
        (13.5, 4.1, 2.6, 8.0, 6.2, 3.0),
        (8.0, 6.2, 3.0, 5.6, 10.8, 3.4),
        (5.6, 10.8, 3.4, 5.5, 15.8, 3.5),
        (5.5, 15.8, 3.5, 8.0, 20.2, 3.2),
        (8.0, 20.2, 3.2, 14.2, 21.5, 2.9),
        (14.2, 21.5, 2.9, 19.0, 21.2, 2.9),
    ]
    for x1, y1, r1, x2, y2, r2 in segments:
        steps = 40
        for i in range(steps + 1):
            t = i / steps
            cx = x1 + (x2 - x1) * t
            cy = y1 + (y2 - y1) * t
            cr = r1 + (r2 - r1) * t
            r2_sq = cr * cr
            for py in range(max(0, int(cy - cr - 1)), min(h, int(cy + cr + 2))):
                for px in range(max(0, int(cx - cr - 1)), min(w, int(cx + cr + 2))):
                    if (px - cx) ** 2 + (py - cy) ** 2 <= r2_sq:
                        brass_top[py][px] = True

    # Broad clevis hinge block at the near-right end (x=18..27, y=18..23)
    hinge_corners = {(18, 18), (27, 18), (27, 23)}
    for py in range(18, 24):
        for px in range(18, 28):
            if (px, py) not in hinge_corners:
                brass_top[py][px] = True

    # Carve slot for the straight silver latch (x=21..25, y=7..20)
    latch_mask = [[False] * w for _ in range(h)]
    for py in range(7, 21):
        for px in range(21, 26):
            brass_top[py][px] = False
            latch_mask[py][px] = True
    # Exposed 3D right wall of the latch cylinder between nose and broad hinge
    for py in range(7, 18):
        latch_mask[py][26] = True

    # 2. Extrude 4px vertical front face (3/4 depth) below brass_top
    extrude_h = 4
    brass_front = [[0] * w for _ in range(h)]
    for py in range(h):
        for px in range(w):
            if not brass_top[py][px] and not latch_mask[py][px]:
                for dy in range(1, extrude_h + 1):
                    if py - dy >= 0 and brass_top[py - dy][px]:
                        brass_front[py][px] = dy
                        break

    brass_all = [[brass_top[py][px] or brass_front[py][px] > 0 for px in range(w)] for py in range(h)]
    solid_all = [[brass_all[py][px] or latch_mask[py][px] for px in range(w)] for py in range(h)]

    # 3. Ground contact shadow directly beneath grounded lower edges & inner arch overhang
    for py in range(h - 1):
        for px in range(w):
            if solid_all[py][px] and not solid_all[py + 1][px]:
                if py >= 23 or (9 <= px <= 20 and 9 <= py <= 12):
                    shade = pav[1] if (px <= 6 or px >= 26) else pav[0]
                    put_px(img, px, py + 1, shade)
    for px in range(10, 25):
        if img.getpixel((px, 28))[3] == 255 and not solid_all[29][px]:
            if 12 <= px <= 22:
                put_px(img, px, 29, pav[1])

    # 4. Render brass top plane & 3/4 front vertical faces
    def is_brass_interior_top(px, py, dist):
        for oy in range(-dist, dist + 1):
            for ox in range(-dist, dist + 1):
                nx, ny = px + ox, py + oy
                if not (0 <= nx < w and 0 <= ny < h and brass_top[ny][nx]):
                    return False
        return True

    for py in range(h):
        for px in range(w):
            if not brass_all[py][px]:
                continue
            # Material outline on exterior boundary
            is_outline = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = px + ox, py + oy
                if not (0 <= nx < w and 0 <= ny < h) or not solid_all[ny][nx]:
                    is_outline = True
                    break
            if is_outline:
                put_px(img, px, py, yel[0])
                continue

            if brass_top[py][px]:
                # Front bevel ridge where top plane meets front vertical face
                if py + 1 < h and brass_front[py + 1][px] > 0:
                    if px <= 14 and py >= 18:
                        put_px(img, px, py, yel[5])
                    elif px <= 22:
                        put_px(img, px, py, yel[4])
                    else:
                        put_px(img, px, py, yel[3])
                    continue

                # Top-left rim highlight & forged spine channel
                if px <= 11 and 7 <= py <= 20 and is_brass_interior_top(px, py, 2):
                    # Recessed forged I-beam groove along the thick curved spine
                    if px <= 5:
                        put_px(img, px, py, yel[2])
                    else:
                        put_px(img, px, py, yel[3])
                else:
                    if px + py <= 17:
                        put_px(img, px, py, yel[5] if (px <= 11 and py <= 10) else yel[4])
                    elif px + py <= 31:
                        put_px(img, px, py, yel[4] if px <= 15 else yel[3])
                    else:
                        put_px(img, px, py, yel[3])
            else:
                # 3/4 vertical front walls (inner top hole wall & outer front/bottom wall)
                dy = brass_front[py][px]
                if py <= 13:
                    # Inner top arch vertical wall visible inside D-hole
                    if dy == 1:
                        put_px(img, px, py, yel[1])
                    elif px <= 13:
                        put_px(img, px, py, yel[2])
                    else:
                        put_px(img, px, py, yel[1])
                else:
                    # Outer front vertical wall
                    if px <= 7:
                        put_px(img, px, py, yel[3] if dy <= 2 else yel[2])
                    elif 9 <= px <= 11 and dy <= 2:
                        put_px(img, px, py, yel[4] if dy == 1 else yel[3])
                    elif px <= 19:
                        put_px(img, px, py, yel[2] if dy <= 2 else yel[1])
                    elif px <= 24:
                        put_px(img, px, py, yel[2] if dy == 1 else yel[1])
                    else:
                        put_px(img, px, py, yel[1])

    # Broad hinge clevis step & slot seams
    for py in range(19, 26):
        if brass_all[py][18] and img.getpixel((18, py)) != yel[0]:
            put_px(img, 18, py, yel[1] if py >= 22 else yel[2])
    for py in range(21, 26):
        put_px(img, 21, py, yel[0])
        put_px(img, 25, py, yel[0])
    # Broad hinge rivet pin on top bridge & protruding pin end on outer cheek
    put_px(img, 22, 22, yel[1])
    put_px(img, 23, 22, stl[6])
    put_px(img, 24, 22, stl[3])
    put_px(img, 26, 23, stl[5])
    put_px(img, 26, 24, stl[2])

    # 5. Render straight silver latch (steel ramp)
    # Nose hook notch at y=7
    put_px(img, 21, 7, stl[0])
    put_px(img, 22, 7, stl[0])
    put_px(img, 23, 7, stl[5])
    put_px(img, 24, 7, stl[3])
    put_px(img, 25, 7, stl[0])
    put_px(img, 26, 7, stl[0])
    # Nose locking pin detail on brass nose above latch
    put_px(img, 23, 5, stl[5])
    put_px(img, 23, 6, yel[0])

    knurl_rows = {12, 14, 16}
    for py in range(8, 20):
        put_px(img, 21, py, stl[0])
        if py in knurl_rows:
            put_px(img, 22, py, stl[4])
            put_px(img, 23, py, stl[2])
            put_px(img, 24, py, stl[1])
            put_px(img, 25, py, stl[1])
        else:
            put_px(img, 22, py, stl[6] if py <= 18 else stl[5])
            put_px(img, 23, py, stl[5])
            put_px(img, 24, py, stl[4])
            put_px(img, 25, py, stl[2])
        if py <= 17:
            put_px(img, 26, py, stl[0])

    # Latch base tongue entering broad hinge yoke at y=20
    put_px(img, 21, 20, stl[0])
    put_px(img, 22, 20, stl[4])
    put_px(img, 23, 20, stl[3])
    put_px(img, 24, 20, stl[2])
    put_px(img, 25, 20, stl[0])
    # Pivot seam on latch tongue
    put_px(img, 23, 19, stl[2])

    return img


def draw_thick_curve(mask, pts, radius):
    h = len(mask)
    w = len(mask[0])
    r_sq = radius * radius
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        steps = max(8, int(math.hypot(x2 - x1, y2 - y1) * 4))
        for s in range(steps + 1):
            t = s / steps
            cx = x1 + (x2 - x1) * t
            cy = y1 + (y2 - y1) * t
            for py in range(max(0, int(cy - radius - 1)), min(h, int(cy + radius + 2))):
                for px in range(max(0, int(cx - radius - 1)), min(w, int(cx + radius + 2))):
                    if (px - cx) ** 2 + (py - cy) ** 2 <= r_sq:
                        mask[py][px] = True


def render_iron_mask(img, mask, kur, light_bias=0):
    h = len(mask)
    w = len(mask[0])
    for py in range(h):
        for px in range(w):
            if not mask[py][px]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = px + ox, py + oy
                if not (0 <= nx < w and 0 <= ny < h) or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                # Keep top surfaces slightly lit if thick enough, else dark iron outline
                has_above = py > 0 and mask[py - 1][px]
                has_below = py + 1 < h and mask[py + 1][px]
                if not has_above and has_below and (py + 2 < h and mask[py + 2][px]):
                    put_px(img, px, py, kur[0])
                else:
                    put_px(img, px, py, kur[0])
            else:
                top_dist = 0
                ty = py
                while ty > 0 and mask[ty - 1][px]:
                    top_dist += 1
                    ty -= 1
                idx = 4 + light_bias if top_dist <= 1 else 2 + light_bias
                idx = max(1, min(5, idx))
                put_px(img, px, py, kur[idx])


def draw_hammered_copper_baby_sleigh():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cop = ramp_rgba("orange")
    kur = ramp_rgba("kuro")
    pav = ramp_rgba("pavement")

    # 1. Contact shadow beneath runners
    for px in range(6, 40):
        shade = pav[1] if (px <= 8 or px >= 37) else pav[0]
        put_px(img, px, 29, shade)
    for px in range(4, 7):
        put_px(img, px, 25, pav[1])

    # 2. Far black iron runner (rear tip + front scroll curling above low front lip)
    far_runner = [[False] * w for _ in range(h)]
    draw_thick_curve(
        far_runner,
        [(3.8, 22.8), (5.5, 24.0), (8.0, 24.0)],
        1.15,
    )
    draw_thick_curve(
        far_runner,
        [
            (35.0, 15.0),
            (37.5, 12.0),
            (39.2, 8.8),
            (39.4, 5.8),
            (37.8, 3.9),
            (35.5, 4.0),
            (34.6, 5.6),
            (36.0, 6.8),
        ],
        1.25,
    )
    render_iron_mask(img, far_runner, kur, light_bias=-1)
    # Subtle highlight on crest of far runner curl
    put_px(img, 36, 4, kur[3])
    put_px(img, 37, 4, kur[3])

    # 3. Hammered copper sleigh hull & 3/4 open interior with deep scooped seat
    # Column profile (y_far, y_near, y_bot) for x = 5..37
    hull_cols = {
        5: (4, 9, 18),
        6: (3, 11, 19),
        7: (2, 12, 20),
        8: (2, 13, 21),
        9: (2, 14, 21),
        10: (2, 14, 22),
        11: (2, 15, 22),
        12: (2, 15, 23),
        13: (3, 15, 23),
        14: (3, 16, 23),
        15: (4, 16, 23),
        16: (5, 16, 23),
        17: (6, 17, 23),
        18: (7, 17, 23),
        19: (8, 17, 23),
        20: (8, 18, 23),
        21: (9, 18, 23),
        22: (9, 18, 23),
        23: (10, 18, 23),
        24: (10, 18, 23),
        25: (10, 18, 23),
        26: (10, 18, 23),
        27: (10, 18, 23),
        28: (10, 17, 23),
        29: (10, 17, 23),
        30: (10, 17, 23),
        31: (10, 16, 22),
        32: (10, 16, 22),
        33: (10, 15, 21),
        34: (9, 15, 21),
        35: (9, 14, 20),
        36: (10, 14, 19),
        37: (11, 13, 17),
    }

    seat_top = {
        9: 11, 10: 11, 11: 11, 12: 11,
        13: 12, 14: 12, 15: 12, 16: 12, 17: 12, 18: 12,
        19: 13, 20: 13, 21: 13, 22: 13, 23: 13, 24: 13,
        25: 12, 26: 12, 27: 12, 28: 13,
    }

    # Left rounded back wrap (x = 3..4)
    for py in range(8, 14):
        put_px(img, 3, py, cop[0])
    put_px(img, 4, 5, cop[0])
    put_px(img, 4, 6, cop[0])
    put_px(img, 4, 7, cop[5])
    put_px(img, 4, 8, cop[5])
    for py in range(9, 16):
        put_px(img, 4, py, cop[4] if py <= 13 else cop[3])
    put_px(img, 4, 16, cop[0])
    put_px(img, 4, 17, cop[0])

    # Main columns x = 5..37
    for px in range(5, 38):
        y_far, y_near, y_bot = hull_cols[px]

        # Far outline & rolled far rim
        put_px(img, px, y_far, cop[0])
        if y_far + 1 < y_near:
            rim_col = cop[5] if 7 <= px <= 13 else (cop[4] if px <= 35 else cop[3])
            put_px(img, px, y_far + 1, rim_col)

        # Open 3/4 interior: concave high backrest, deep scooped seat & front footwell
        for py in range(y_far + 2, y_near):
            if px in seat_top and py >= seat_top[px]:
                if px == 28:
                    # Front lip of scooped seat dropping down into footwell
                    put_px(img, px, py, cop[1] if py > seat_top[px] else cop[4])
                elif py == seat_top[px]:
                    # Deep crease separating backrest from scooped seat pan
                    put_px(img, px, py, cop[0] if px <= 13 else cop[1])
                else:
                    # Contoured top surface of deep scooped seat
                    if 24 <= px <= 27 and py <= seat_top[px] + 2:
                        put_px(img, px, py, cop[5] if py == seat_top[px] + 1 else cop[4])
                    elif 13 <= px <= 26:
                        put_px(img, px, py, cop[4] if (px + py) % 5 != 0 else cop[3])
                    else:
                        put_px(img, px, py, cop[3] if px >= 11 else cop[2])
            elif px >= 29:
                # Recessed front footwell behind low front lip
                put_px(img, px, py, cop[1] if (px <= 31 or py >= y_near - 1) else cop[2])
            else:
                # Concave interior of high rounded back & far inner side wall
                if px <= 11:
                    base_idx = 1 if py <= y_far + 5 else 2
                elif px <= 19:
                    base_idx = 2
                else:
                    base_idx = 2 if py == y_far + 2 else 3
                # Subtle interior hammer facet
                if (px + (py // 2) * 2) % 4 == 0 and py > y_far + 2:
                    base_idx = min(3, base_idx + 1)
                put_px(img, px, py, cop[base_idx])

        # Rolled near rim
        near_rim = cop[5] if (px <= 13 or 34 <= px <= 36) else cop[4]
        put_px(img, px, y_near, near_rim)

        # Exterior front-facing hammered copper hull (y_near + 1 .. y_bot)
        for py in range(y_near + 1, y_bot):
            if py == y_near + 1 and px >= 9:
                # Crisp under-rim molding shadow
                put_px(img, px, py, cop[1] if px >= 13 else cop[2])
                continue

            # Volume lighting across curved high back & side hull
            if px <= 9:
                base_idx = 4 if py <= 14 else (3 if py <= 18 else 2)
            elif px <= 16:
                base_idx = 3 if py <= 19 else 2
            elif px <= 31:
                base_idx = 3 if py <= 19 else (2 if py <= 21 else 1)
            else:
                base_idx = 3 if py <= 16 else (2 if py <= 19 else 1)

            if py == y_bot - 1 and px >= 10:
                base_idx = 1
            else:
                # Staggered hammered copper dimple facets
                cell_x = (px + (py // 2) * 2) % 4
                cell_y = py % 2
                if cell_y == 0 and cell_x == 1:
                    base_idx = max(1, base_idx - 1)
                elif cell_y == 1 and cell_x in (2, 3):
                    max_hi = 5 if (px <= 12 and py <= 15) else 4
                    base_idx = min(max_hi, base_idx + 1)

            put_px(img, px, py, cop[base_idx])

        # Bottom copper hull outline
        put_px(img, px, y_bot, cop[0])

    # Front nose outline of low front lip at x = 38
    for py in range(12, 17):
        put_px(img, 38, py, cop[0])

    # 4. Tie-rod between far curl and near curl + nose-stay iron brace
    put_px(img, 38, 6, kur[0])
    put_px(img, 39, 6, kur[3])
    put_px(img, 39, 7, kur[0])
    put_px(img, 40, 7, kur[3])

    for px in range(39, 44):
        put_px(img, px, 16, kur[0])
        put_px(img, px, 17, kur[3])
        put_px(img, px, 18, kur[0])

    # 5. Near black iron runner, wrought-iron struts & front scroll curling above front lip
    near_runner = [[False] * w for _ in range(h)]
    draw_thick_curve(
        near_runner,
        [
            (5.2, 25.4),
            (7.2, 27.3),
            (38.5, 27.3),
            (41.2, 25.8),
            (43.2, 22.5),
            (44.3, 17.5),
            (44.4, 12.2),
            (43.2, 8.6),
            (41.0, 7.0),
            (38.8, 7.5),
            (38.2, 9.4),
            (39.8, 10.6),
        ],
        1.3,
    )
    render_iron_mask(img, near_runner, kur, light_bias=0)

    # Crisp flat runner blade on ground (x=7..39, y=27..28)
    for px in range(7, 39):
        put_px(img, px, 26, kur[0])
        put_px(img, px, 27, kur[4] if px <= 26 else kur[3])
        put_px(img, px, 28, kur[0])

    # Two wrought-iron struts with scroll braces under copper belly (y=23..26)
    for sx in (13, 28):
        for py in range(23, 27):
            put_px(img, sx - 1, py, kur[0])
            put_px(img, sx, py, kur[3] if py <= 25 else kur[2])
            put_px(img, sx + 1, py, kur[0])
        put_px(img, sx - 2, 24, kur[0])
        put_px(img, sx + 2, 24, kur[0])
        put_px(img, sx - 2, 25, kur[2])
        put_px(img, sx + 2, 25, kur[1])

    # Specular glint on top crest of near runner curl
    put_px(img, 40, 7, kur[5])
    put_px(img, 41, 7, kur[5])
    put_px(img, 43, 10, kur[4])
    put_px(img, 44, 13, kur[4])

    return img


def draw_kettlebell_body(img, cx, cy, rx, ry, y_top, y_flat, kur, medallion_box, tick_xs):
    w, h = img.size
    body = [[False] * w for _ in range(h)]
    for py in range(y_top, y_flat + 1):
        for px in range(w):
            dx = (px - cx) / rx
            dy = (py - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                body[py][px] = True

    lx = cx - rx * 0.36
    ly = cy - ry * 0.42
    max_d = rx * 1.65

    for py in range(y_top, y_flat + 1):
        for px in range(w):
            if not body[py][px]:
                continue
            is_edge = (py == y_flat) or (py == y_top)
            if not is_edge:
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = px + ox, py + oy
                    if not (0 <= nx < w and 0 <= ny < h) or not body[ny][nx]:
                        is_edge = True
                        break
            if is_edge:
                put_px(img, px, py, kur[0])
                continue

            # Smooth 3/4 top-dome + front-face spherical cast-iron lighting
            dist = math.hypot(px - lx, py - ly) / max_d
            if dist < 0.16:
                shade = kur[6]
            elif dist < 0.34:
                shade = kur[5]
            elif dist < 0.56:
                shade = kur[4]
            elif dist < 0.78:
                shade = kur[3]
            elif dist < 0.96:
                shade = kur[2]
            else:
                shade = kur[1]

            # Flat-bottom grounding bevel
            if py == y_flat - 1:
                shade = kur[1]
            elif py == y_flat - 2 and abs(px - cx) < rx * 0.45 and shade == kur[1]:
                shade = kur[2]

            put_px(img, px, py, shade)

    # Recessed flat front weight medallion stamp
    mx0, my0, mx1, my1 = medallion_box
    for px in range(mx0 + 1, mx1):
        put_px(img, px, my0, kur[1])
    for py in range(my0 + 1, my1 + 1):
        for px in range(mx0, mx1 + 1):
            if (px in (mx0, mx1)) and (py in (my0 + 1, my1)):
                continue
            put_px(img, px, py, kur[2] if px >= (mx0 + mx1) // 2 else kur[3])
    for tx in tick_xs:
        put_px(img, tx, my0 + 2, kur[4])
        if my0 + 3 <= my1:
            put_px(img, tx, my0 + 3, kur[4])


def draw_iron_kettlebell_pair():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    kur = ramp_rgba("kuro")
    pav = ramp_rgba("pavement")

    # 1. Ground contact shadows under both flat bottoms
    for px in range(4, 18):
        put_px(img, px, 26, pav[1] if px in (4, 17) else pav[0])
    for px in range(7, 15):
        put_px(img, px, 27, pav[1])

    for px in range(16, 29):
        put_px(img, px, 29, pav[1] if px in (16, 28) else pav[0])
    for px in range(19, 26):
        put_px(img, px, 30, pav[1])

    # 2. Larger kettlebell (left/back: x=2..19, y=2..25)
    draw_kettlebell_body(
        img,
        cx=10.5,
        cy=18.0,
        rx=8.9,
        ry=8.3,
        y_top=10,
        y_flat=25,
        kur=kur,
        medallion_box=(7, 17, 13, 21),
        tick_xs=(9, 11),
    )

    # Thick squared handle of larger kettlebell (x=3..18, y=2..12)
    # Top horizontal bar with 3/4 top plane (y=3..4) + front face (y=5)
    for px in range(4, 18):
        put_px(img, px, 2, kur[0])
    for py in (3, 4, 5):
        put_px(img, 3, py, kur[0])
        put_px(img, 18, py, kur[0])
    for px in range(4, 18):
        if px <= 8:
            put_px(img, px, 3, kur[6] if 5 <= px <= 7 else kur[5])
        elif px <= 14:
            put_px(img, px, 3, kur[5])
        else:
            put_px(img, px, 3, kur[4])
        put_px(img, px, 4, kur[4] if px <= 14 else kur[3])
        put_px(img, px, 5, kur[3] if px <= 8 else (kur[2] if px <= 16 else kur[1]))
    # Bottom inner outline of handle top bar above window (x=7..14)
    for px in range(7, 15):
        put_px(img, px, 6, kur[0])
    put_px(img, 3, 6, kur[0])
    put_px(img, 18, 6, kur[0])
    put_px(img, 4, 6, kur[4])
    put_px(img, 5, 6, kur[3])
    put_px(img, 6, 6, kur[2])
    put_px(img, 15, 6, kur[2])
    put_px(img, 16, 6, kur[2])
    put_px(img, 17, 6, kur[1])

    # Thick vertical squared posts framing open window (y=7..9) & planting into top dome (y=10..12)
    for py in range(7, 12):
        # Left post (x=3..6)
        put_px(img, 3, py, kur[0])
        put_px(img, 4, py, kur[4] if py <= 10 else kur[5])
        put_px(img, 5, py, kur[3] if py <= 10 else kur[4])
        if py <= 9:
            put_px(img, 6, py, kur[0])
        else:
            put_px(img, 6, py, kur[2])
        # Right post (x=15..18)
        if py <= 9:
            put_px(img, 15, py, kur[0])
        else:
            put_px(img, 15, py, kur[1])
        put_px(img, 16, py, kur[3] if py <= 9 else kur[2])
        put_px(img, 17, py, kur[1])
        put_px(img, 18, py, kur[0])
    # Weld collars on top dome of larger sphere (y=12)
    put_px(img, 4, 12, kur[2])
    put_px(img, 5, 12, kur[1])
    put_px(img, 6, 12, kur[1])
    put_px(img, 15, 12, kur[1])
    put_px(img, 16, 12, kur[1])
    put_px(img, 17, 12, kur[0])

    # Ambient occlusion cast by smaller foreground kettlebell onto right flank of larger one
    for py in range(15, 25):
        for px in (13, 14, 15):
            cur = img.getpixel((px, py))
            if cur[3] == 255 and cur != kur[0]:
                put_px(img, px, py, kur[1])

    # 3. Smaller kettlebell tucked forward on the right (x=15..29, y=10..28)
    draw_kettlebell_body(
        img,
        cx=22.0,
        cy=22.5,
        rx=7.4,
        ry=6.7,
        y_top=16,
        y_flat=28,
        kur=kur,
        medallion_box=(20, 22, 24, 25),
        tick_xs=(22,),
    )

    # Thick squared handle of smaller kettlebell (x=16..28, y=10..18)
    for px in range(17, 28):
        put_px(img, px, 10, kur[0])
    for py in (11, 12):
        put_px(img, 16, py, kur[0])
        put_px(img, 28, py, kur[0])
    for px in range(17, 28):
        if px <= 20:
            put_px(img, px, 11, kur[6] if px in (18, 19) else kur[5])
        elif px <= 24:
            put_px(img, px, 11, kur[5])
        else:
            put_px(img, px, 11, kur[4])
        put_px(img, px, 12, kur[3] if px <= 21 else (kur[2] if px <= 26 else kur[1]))

    put_px(img, 16, 13, kur[0])
    put_px(img, 17, 13, kur[4])
    put_px(img, 18, 13, kur[2])
    for px in range(19, 26):
        put_px(img, px, 13, kur[0])
    put_px(img, 26, 13, kur[2])
    put_px(img, 27, 13, kur[1])
    put_px(img, 28, 13, kur[0])

    # Posts framing 2px-tall open window (y=14..15) & planting onto top dome (y=16..18)
    for py in range(14, 18):
        put_px(img, 16, py, kur[0])
        put_px(img, 17, py, kur[4] if py <= 16 else kur[3])
        if py <= 15:
            put_px(img, 18, py, kur[0])
        else:
            put_px(img, 18, py, kur[2])

        if py <= 15:
            put_px(img, 26, py, kur[0])
        else:
            put_px(img, 26, py, kur[1])
        put_px(img, 27, py, kur[2] if py <= 15 else kur[1])
        put_px(img, 28, py, kur[0])

    # Weld collars on smaller sphere top dome (y=18)
    put_px(img, 17, 18, kur[2])
    put_px(img, 18, 18, kur[1])
    put_px(img, 26, 18, kur[1])
    put_px(img, 27, 18, kur[1])

    return img


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giant-brass-carabiner", (32, 32), draw_giant_brass_carabiner()),
        ("fa-hammered-copper-baby-sleigh", (48, 32), draw_hammered_copper_baby_sleigh()),
        ("fa-iron-kettlebell-pair", (32, 32), draw_iron_kettlebell_pair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()