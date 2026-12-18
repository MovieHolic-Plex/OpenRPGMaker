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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_contact_shadow(img, cx, cy, rx, ry, outer_col, inner_col):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 <= 0.56:
                    img.putpixel((x, y), inner_col)
                else:
                    img.putpixel((x, y), outer_col)


def is_mask_outline(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


# ---------------------------------------------------------------------------
# Sprite 1: fa-saguaro-fork (32x48)
# ---------------------------------------------------------------------------
def build_saguaro_fork():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fol = PAL["foliage"]
    red = PAL["red"]
    yel = PAL["yellow"]
    straw = PAL["straw"]
    soil = PAL["soil"]

    # Soft opaque desert contact shadow shifted slightly down-right from top-left light
    draw_contact_shadow(img, 16.0, 44.2, 8.2, 2.5, soil[1], soil[0])

    mask = [[False] * w for _ in range(h)]

    # Left taller arm (x = 3..13, crown y = 3..8, vertical shaft y = 6..25)
    for x in range(6, 11):
        mask[3][x] = True
    for x in range(4, 13):
        mask[4][x] = True
    for y in range(5, 26):
        for x in range(3, 14):
            mask[y][x] = True

    # Right shorter arm (x = 18..28, crown y = 14..16 under blossom, shaft y = 16..25)
    for x in range(20, 27):
        mask[14][x] = True
    for x in range(19, 28):
        mask[15][x] = True
    for y in range(16, 26):
        for x in range(18, 29):
            mask[y][x] = True

    # Fork crotch U-saddle & curved elbows merging into stout central trunk (x = 10..21)
    mask[23][14] = True
    mask[23][17] = True

    elbow_bounds = {
        24: (3, 28),
        25: (3, 28),
        26: (4, 27),
        27: (4, 27),
        28: (5, 26),
        29: (6, 25),
        30: (7, 24),
        31: (8, 23),
        32: (9, 22),
        33: (9, 22),
    }
    for y, (xl, xr) in elbow_bounds.items():
        for x in range(xl, xr + 1):
            mask[y][x] = True

    # Stout lower trunk (y = 34..44) with rounded 3/4 cylinder bottom
    for y in range(34, 43):
        for x in range(10, 22):
            mask[y][x] = True
    for x in range(11, 21):
        mask[43][x] = True
    for x in range(12, 20):
        mask[44][x] = True

    # Shade interior & outline of the saguaro body
    # Column maps for crisp deep vertical ribs (top-left lit cylinder + pleated grooves)
    left_arm_cols = {
        4: 5,
        5: 2,   # rib groove 1
        6: 6,
        7: 4,
        8: 1,   # deep central rib groove 2
        9: 4,
        10: 3,
        11: 1,  # deep right rib groove 3
        12: 2,
    }
    right_arm_cols = {
        19: 5,
        20: 2,  # rib groove 1
        21: 5,
        22: 4,
        23: 1,  # deep central rib groove 2
        24: 3,
        25: 2,
        26: 1,  # deep right rib groove 3
        27: 1,
    }
    trunk_cols = {
        11: 5,
        12: 1,  # deep trunk groove 1
        13: 5,
        14: 4,
        15: 1,  # deep trunk groove 2
        16: 4,
        17: 3,
        18: 1,  # deep trunk groove 3
        19: 2,
        20: 1,
    }

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_mask_outline(mask, x, y, w, h):
                img.putpixel((x, y), fol[0])
                continue

            shade = 3
            if y <= 24 and x <= 13:
                shade = left_arm_cols.get(x, 3)
                if x == 4 and y <= 15:
                    shade = 6
                if x == 6 and y >= 19:
                    shade = 5
            elif y <= 24 and x >= 18:
                shade = right_arm_cols.get(x, 3)
            elif y >= 33:
                shade = trunk_cols.get(x, 3)
                if x == 13 and 33 <= y <= 38:
                    shade = 6
                if y >= 41 and shade > 1:
                    shade -= 1
            else:
                # Smoothly curve vertical arm ribs through the 3/4 elbows into trunk ribs
                t = (y - 24.0) / 9.0
                if x <= 15:
                    shift = 3.6 * t
                    src_x = int(round(x - shift))
                    shade = left_arm_cols.get(src_x, 4)
                    # Darken lower-left outer elbow underside slightly
                    if x - (3 + 6 * t) < 1.8 and y >= 28:
                        shade = max(1, shade - 1)
                else:
                    shift = 4.2 * t
                    src_x = int(round(x + shift))
                    shade = right_arm_cols.get(src_x, 2)
                    # Darken lower-right outer elbow underside
                    if (28 - 6 * t) - x < 2.2 and y >= 27:
                        shade = max(1, shade - 1)

            img.putpixel((x, y), fol[shade])

    # Sculpt 3/4 top dome plane on the taller left arm (y = 4..8, x = 4..12)
    # Clearly visible elliptical crown with radial rib lobes around a recessed apex at (8, 6)
    left_crown_map = {
        4: " ..66554.. ",
        5: " .6635534. ",
        6: " .6541s23. ",
        7: " .6454332. ",
        8: " .62641412 ",
    }
    for y, row_str in left_crown_map.items():
        cells = row_str.strip()
        for idx, ch in enumerate(cells):
            px_x = 3 + idx
            if ch == "." or is_mask_outline(mask, px_x, y, w, h):
                continue
            if ch == "s":
                put_px(img, px_x, y, straw[3])
            else:
                put_px(img, px_x, y, fol[int(ch)])

    # Sculpt 3/4 top saddle plane at the fork crotch (x = 13..18, y = 24..28)
    saddle_coords = [
        (13, 24, 5), (14, 24, 5), (17, 24, 3), (18, 24, 4),
        (13, 25, 5), (14, 25, 5), (15, 25, 4), (16, 25, 4), (17, 25, 3), (18, 25, 3),
        (14, 26, 4), (15, 26, 3), (16, 26, 3), (17, 26, 2),
        (14, 27, 2), (15, 27, 1), (16, 27, 2),
    ]
    for sx, sy, s_idx in saddle_coords:
        if mask[sy][sx] and not is_mask_outline(mask, sx, sy, w, h):
            put_px(img, sx, sy, fol[s_idx])

    # Continuous vertical rib grooves through the fork junction into trunk grooves (x = 12, 15, 18)
    groove_paths = [
        # Left arm outer/mid grooves curving into trunk x = 12
        [(8, 25, 1), (9, 26, 1), (9, 27, 1), (10, 28, 1), (11, 29, 1), (11, 30, 1), (12, 31, 1), (12, 32, 1)],
        [(5, 25, 2), (6, 26, 2), (6, 27, 2), (7, 28, 2), (8, 29, 2), (9, 30, 2)],
        # Central fork crease feeding trunk central groove x = 15
        [(11, 25, 1), (12, 26, 1), (13, 27, 1), (14, 28, 1), (15, 28, 1), (15, 29, 1), (15, 30, 1), (15, 31, 1), (15, 32, 1)],
        # Right arm grooves curving into trunk x = 15 and x = 18
        [(20, 25, 2), (19, 26, 2), (18, 27, 1), (17, 28, 1), (16, 29, 1)],
        [(23, 25, 1), (22, 26, 1), (22, 27, 1), (21, 28, 1), (20, 29, 1), (19, 30, 1), (18, 31, 1), (18, 32, 1)],
        [(26, 25, 1), (25, 26, 1), (25, 27, 1), (24, 28, 1), (23, 29, 1), (22, 30, 1), (21, 31, 1), (20, 32, 1)],
    ]
    for path in groove_paths:
        for gx, gy, g_idx in path:
            if mask[gy][gx] and not is_mask_outline(mask, gx, gy, w, h):
                put_px(img, gx, gy, fol[g_idx])

    # Crisp lit rib highlights alongside the grooves
    highlight_pts = [
        (10, 26, 4), (10, 27, 4), (11, 28, 5), (12, 29, 5), (13, 30, 6), (13, 31, 6), (13, 32, 6),
        (16, 30, 4), (16, 31, 4), (16, 32, 4),
        (21, 25, 5), (20, 26, 4), (20, 27, 4), (19, 28, 4),
    ]
    for hx, hy, h_idx in highlight_pts:
        if mask[hy][hx] and not is_mask_outline(mask, hx, hy, w, h):
            put_px(img, hx, hy, fol[h_idx])

    # Subtle spine clusters spaced along the rib crests
    lit_spines = [(6, 11), (6, 16), (6, 21), (13, 32), (13, 36), (13, 40), (21, 19), (21, 23)]
    mid_spines = [(9, 13), (9, 18), (9, 23), (16, 34), (16, 38), (16, 41), (24, 20)]
    for sx, sy in lit_spines:
        put_px(img, sx, sy, straw[4])
    for sx, sy in mid_spines:
        put_px(img, sx, sy, fol[5])

    # 3/4 Coral Blossom crowning the shorter right arm tip (x = 17..29, y = 7..16)
    blossom_grid = [
        "...000.000...",  # y = 7
        ".00554045400.",  # y = 8
        "0554434443430",  # y = 9
        "05432YyY23320",  # y = 10
        "0432yYoyo2320",  # y = 11
        ".04432o23430.",  # y = 12
        ".04543443210.",  # y = 13
        "..033433210..",  # y = 14
        "...0022100...",  # y = 15
        "....gGggg....",  # y = 16
    ]
    blossom_legend = {
        "0": red[0],
        "1": red[1],
        "2": red[2],
        "3": red[3],
        "4": red[4],
        "5": red[5],
        "Y": yel[5],
        "y": yel[4],
        "o": yel[2],
        "g": fol[1],
        "G": fol[3],
    }
    for dy, row in enumerate(blossom_grid):
        py = 7 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, 17 + dx, py, blossom_legend[ch])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-prickly-pear-fan (32x32)
# ---------------------------------------------------------------------------
def draw_cactus_pad(img, cx, cy, rx, ry, angle_deg, subtle_areoles=None):
    w, h = img.size
    teal = PAL["teal"]
    rad = math.radians(angle_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)

    mask = [[False] * w for _ in range(h)]
    local_coords = {}

    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            # Rotate into local pad space (ly < 0 is upper rim, ly > 0 is base)
            lx = dx * cos_a + dy * sin_a
            ly = -dx * sin_a + dy * cos_a
            v = ly / ry
            if abs(v) <= 1.05:
                # Obovate profile: broader near upper half, tapered toward base
                w_scale = 1.0 - 0.18 * v
                u = lx / (rx * max(0.35, w_scale))
                r2 = u * u + v * v
                if r2 <= 1.0:
                    mask[y][x] = True
                    local_coords[(x, y)] = (u, v, r2)

    # Cast soft 1-2px occlusion shadow onto previously drawn pads behind this pad
    teal_interior_set = set(teal[1:])
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                continue
            cur = img.getpixel((x, y))
            if cur in teal_interior_set:
                near = False
                for ny in range(max(0, y - 2), min(h, y + 3)):
                    for nx in range(max(0, x - 2), min(w, x + 3)):
                        if mask[ny][nx] and (nx - x) ** 2 + (ny - y) ** 2 <= 3:
                            near = True
                            break
                    if near:
                        break
                if near:
                    img.putpixel((x, y), teal[1])

    # Render 1px dark teal[0] outline, 3/4 thick top rim bevel, and curved front-top volume
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_mask_outline(mask, x, y, w, h):
                img.putpixel((x, y), teal[0])
                continue

            u, v, r2 = local_coords[(x, y)]
            # Detect 2px 3/4 upper rim plane just inside the top outline
            top_dist = 0
            for step in range(1, 4):
                if y - step < 0 or not mask[y - step][x]:
                    top_dist = step
                    break

            if top_dist in (2, 3) and v < 0.22:
                # 3/4 visible upper rim thickness of the fleshy pad
                if u < 0.28 and (x - cx) < rx * 0.45:
                    col = teal[5]
                else:
                    col = teal[4]
            else:
                # Directional top-left lighting + plump center curvature
                world_nx = (x - cx) / max(1.0, rx)
                world_ny = (y - cy) / max(1.0, ry)
                light = -0.52 * world_nx - 0.48 * world_ny + 0.22 * (1.0 - r2)
                if light > 0.36:
                    col = teal[4]
                elif light > -0.08:
                    col = teal[3]
                elif light > -0.42:
                    col = teal[2]
                else:
                    col = teal[1]
            img.putpixel((x, y), col)

    if subtle_areoles:
        for ax, ay, s_idx in subtle_areoles:
            if 0 <= ax < w and 0 <= ay < h and mask[ay][ax] and not is_mask_outline(mask, ax, ay, w, h):
                img.putpixel((ax, ay), teal[s_idx])

    return mask


def draw_magenta_fruit(img, cx, cy, rx, ry, angle_deg):
    w, h = img.size
    pink = PAL["pink"]
    teal = PAL["teal"]
    rad = math.radians(angle_deg)
    cos_a = math.cos(rad)
    sin_a = math.sin(rad)

    mask = [[False] * w for _ in range(h)]
    local_coords = {}

    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            lx = dx * cos_a + dy * sin_a
            ly = -dx * sin_a + dy * cos_a
            v = ly / ry
            if abs(v) <= 1.05:
                # Plump barrel/ovoid tuna fruit, slightly broader near the top crown
                w_scale = 1.04 - 0.14 * v
                u = lx / (rx * w_scale)
                r2 = u * u + v * v
                if r2 <= 1.0:
                    mask[y][x] = True
                    local_coords[(x, y)] = (u, v, r2)

    # Small dark contact seating on the cactus pad rim right beneath the fruit
    teal_interior_set = set(teal[2:])
    for y in range(h):
        for x in range(w):
            if not mask[y][x] and y - 1 >= 0 and mask[y - 1][x]:
                if img.getpixel((x, y)) in teal_interior_set:
                    img.putpixel((x, y), teal[1])

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_mask_outline(mask, x, y, w, h):
                img.putpixel((x, y), pink[0])
                continue

            u, v, r2 = local_coords[(x, y)]
            # 3/4 top circular floral scar / crown dimple near v = -0.35
            crown_d2 = (u * 1.15) ** 2 + ((v + 0.36) * 1.5) ** 2
            if crown_d2 <= 0.14:
                col = pink[1]
            elif crown_d2 <= 0.42 and v < 0.0:
                col = pink[4] if u <= 0.15 else pink[3]
            else:
                light = -0.55 * u - 0.45 * v + 0.15 * (1.0 - r2)
                if light > 0.32:
                    col = pink[4]
                elif light > -0.05:
                    col = pink[3]
                elif light > -0.38:
                    col = pink[2]
                else:
                    col = pink[1]
            img.putpixel((x, y), col)


def build_prickly_pear_fan():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soil = PAL["soil"]
    yel = PAL["yellow"]

    # Wide soft ground contact shadow beneath the low 5-pad fan
    draw_contact_shadow(img, 16.0, 27.6, 12.6, 2.7, soil[1], soil[0])

    # Pad 1 (Upper back-left) & Pad 2 (Upper back-right)
    draw_cactus_pad(
        img, cx=11.6, cy=14.8, rx=5.1, ry=6.5, angle_deg=-20.0,
        subtle_areoles=[(8, 12, 5), (11, 12, 4), (8, 15, 4)],
    )
    draw_magenta_fruit(img, cx=6.8, cy=7.2, rx=2.3, ry=2.8, angle_deg=-24.0)
    draw_magenta_fruit(img, cx=11.6, cy=6.0, rx=2.4, ry=2.8, angle_deg=-8.0)

    draw_cactus_pad(
        img, cx=19.9, cy=14.8, rx=5.1, ry=6.5, angle_deg=20.0,
        subtle_areoles=[(20, 12, 4), (23, 13, 3), (22, 15, 2)],
    )
    draw_magenta_fruit(img, cx=20.0, cy=6.0, rx=2.4, ry=2.8, angle_deg=8.0)
    draw_magenta_fruit(img, cx=24.8, cy=7.2, rx=2.3, ry=2.8, angle_deg=24.0)

    # Pad 3 (Lower outer-left fan) & Pad 4 (Lower outer-right fan)
    draw_cactus_pad(
        img, cx=7.2, cy=21.2, rx=4.7, ry=5.9, angle_deg=-54.0,
        subtle_areoles=[(5, 19, 5), (7, 22, 4)],
    )
    draw_magenta_fruit(img, cx=3.3, cy=14.3, rx=2.2, ry=2.6, angle_deg=-38.0)

    draw_cactus_pad(
        img, cx=24.3, cy=21.2, rx=4.7, ry=5.9, angle_deg=54.0,
        subtle_areoles=[(25, 19, 3), (26, 22, 2)],
    )
    draw_magenta_fruit(img, cx=28.2, cy=14.3, rx=2.2, ry=2.6, angle_deg=38.0)

    # Pad 5 (Foremost broad center pad)
    front_mask = draw_cactus_pad(img, cx=15.7, cy=21.8, rx=6.4, ry=7.1, angle_deg=0.0)

    # Crisp ochre spine dots arranged in staggered rows across the foremost pad
    ochre_dots = [
        (12, 18, True), (16, 18, True), (19, 18, False),
        (11, 21, True), (14, 21, True), (17, 21, False), (20, 21, False),
        (13, 24, False), (16, 24, False), (19, 24, False),
        (14, 26, False), (17, 26, False),
    ]
    for sx, sy, is_bright in ochre_dots:
        if front_mask[sy][sx] and not is_mask_outline(front_mask, sx, sy, w, h):
            put_px(img, sx, sy, yel[4] if is_bright else yel[3])
            if sy + 1 < h and front_mask[sy + 1][sx] and not is_mask_outline(front_mask, sx, sy + 1, w, h):
                put_px(img, sx, sy + 1, yel[2])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-desert-agave (32x16)
# ---------------------------------------------------------------------------
def eval_cubic_bezier(p0, p1, p2, p3, t):
    mt = 1.0 - t
    c0 = mt * mt * mt
    c1 = 3.0 * mt * mt * t
    c2 = 3.0 * mt * t * t
    c3 = t * t * t
    x = c0 * p0[0] + c1 * p1[0] + c2 * p2[0] + c3 * p3[0]
    y = c0 * p0[1] + c1 * p1[1] + c2 * p2[1] + c3 * p3[1]
    return x, y


def draw_agave_blade(img, p0, p1, p2, p3, base_hw, swell_hw, tip_hw, rust_start_t, light_bias=0.0, front_curl=False):
    w, h = img.size
    mid = PAL["midori"]
    brk = PAL["brick"]

    steps = 72
    samples = []
    for i in range(steps + 1):
        t = i / float(steps)
        bx, by = eval_cubic_bezier(p0, p1, p2, p3, t)
        if front_curl:
            # Extra broad foreground blade swelling across the front then curling to a pointed tip
            if t < 0.45:
                u = t / 0.45
                hw = base_hw + (swell_hw - base_hw) * math.sin(u * math.pi * 0.5)
            else:
                u = (t - 0.45) / 0.55
                hw = swell_hw * (1.0 - u) + tip_hw * u
        else:
            if t < 0.40:
                u = t / 0.40
                hw = base_hw + (swell_hw - base_hw) * math.sin(u * math.pi * 0.5)
            else:
                u = (t - 0.40) / 0.60
                hw = swell_hw * ((1.0 - u) ** 0.85) + tip_hw * (u ** 0.85)
        samples.append((t, bx, by, hw))

    mask = [[False] * w for _ in range(h)]
    meta = {}

    for y in range(h):
        for x in range(w):
            best_ratio = 999.0
            best_info = None
            for t, bx, by, hw in samples:
                dist = math.hypot(x - bx, y - by)
                ratio = dist / max(0.35, hw)
                if ratio < best_ratio:
                    best_ratio = ratio
                    best_info = (t, x - bx, y - by, hw, dist)
            if best_ratio <= 1.0 and best_info is not None:
                mask[y][x] = True
                meta[(x, y)] = best_info

    # Cast 1px occlusion shadow onto underlying rosette blades
    mid_interior = set(mid[2:])
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                if img.getpixel((x, y)) in mid_interior:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < w and 0 <= ny < h and mask[ny][nx]:
                            img.putpixel((x, y), mid[1])
                            break

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            t, dx, dy, hw, dist = meta[(x, y)]
            is_rust = (rust_start_t is not None) and (t >= rust_start_t)

            if is_mask_outline(mask, x, y, w, h):
                # Material-specific darkest ramp shade outline (midori[0] vs brick[0])
                img.putpixel((x, y), brk[0] if is_rust else mid[0])
                continue

            if is_rust:
                # Rust-red outward curl shading (top-left lit)
                rust_u = (t - rust_start_t) / max(0.05, 1.0 - rust_start_t)
                if dy < -0.25 * hw and light_bias >= -0.1:
                    col = brk[5] if rust_u < 0.55 else brk[4]
                elif dy < 0.25 * hw:
                    col = brk[4] if light_bias >= 0.0 else brk[3]
                else:
                    col = brk[2] if light_bias >= 0.0 else brk[1]
                img.putpixel((x, y), col)
            else:
                # Silver-green fleshy blade: darkens deeply toward central cup (t -> 0),
                # bright concave upper face (dy <= 0.22*hw) above shaded lower 3/4 keel (dy > 0.22*hw)
                if t < 0.16:
                    idx = 1
                elif t < 0.28:
                    idx = 2 if dy >= 0 else 3
                else:
                    if dy > 0.28 * hw:
                        # Thick 3/4 front/lower underside keel of the agave blade
                        idx = 3 if light_bias >= 0.0 else 2
                    elif dy < -0.22 * hw:
                        # Silvery upper-left blade margin highlight
                        idx = 7 if light_bias >= 0.0 else 6
                    else:
                        # Broad concave silver-green top plane
                        idx = 6 if (light_bias >= 0.0 and t < 0.62) else 5
                        if light_bias < -0.15:
                            idx -= 1

                    # Warm transition pixel right before the rust-red tip on the broad front blades
                    if front_curl and rust_start_t is not None and t >= rust_start_t - 0.08:
                        idx = max(3, idx - 1)

                idx = max(1, min(7, idx))
                img.putpixel((x, y), mid[idx])


def build_desert_agave():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soil = PAL["soil"]
    mid = PAL["midori"]
    brk = PAL["brick"]

    # Grounded desert contact shadow under the low rosette and its two broad curled front leaves
    draw_contact_shadow(img, 16.0, 12.5, 11.8, 2.3, soil[1], soil[0])
    draw_contact_shadow(img, 8.2, 13.4, 5.8, 1.8, soil[1], soil[0])
    draw_contact_shadow(img, 23.2, 13.4, 5.8, 1.8, soil[1], soil[0])

    # Back-row blades (radiating up-left, straight back, and up-right in foreshortened 3/4 perspective)
    draw_agave_blade(
        img, (13.8, 6.2), (10.5, 3.6), (7.8, 2.1), (5.5, 1.4),
        base_hw=1.7, swell_hw=2.0, tip_hw=0.65, rust_start_t=0.88, light_bias=0.2,
    )
    draw_agave_blade(
        img, (17.2, 6.2), (20.5, 3.6), (23.2, 2.1), (25.5, 1.4),
        base_hw=1.7, swell_hw=2.0, tip_hw=0.65, rust_start_t=0.88, light_bias=-0.2,
    )
    draw_agave_blade(
        img, (15.5, 6.0), (15.5, 4.2), (15.5, 2.5), (15.5, 1.1),
        base_hw=2.0, swell_hw=2.3, tip_hw=0.70, rust_start_t=0.88, light_bias=0.1,
    )

    # Upper-lateral silver-green blades spreading wide across the 32px width
    draw_agave_blade(
        img, (13.2, 6.4), (9.0, 4.5), (4.8, 3.8), (1.3, 4.2),
        base_hw=1.8, swell_hw=2.15, tip_hw=0.65, rust_start_t=0.90, light_bias=0.2,
    )
    draw_agave_blade(
        img, (17.8, 6.4), (22.0, 4.5), (26.2, 3.8), (29.7, 4.2),
        base_hw=1.8, swell_hw=2.15, tip_hw=0.65, rust_start_t=0.90, light_bias=-0.25,
    )

    # Mid-lateral silver-green blades filling the wide rosette fan
    draw_agave_blade(
        img, (13.2, 7.1), (8.8, 6.6), (4.6, 6.9), (1.4, 7.7),
        base_hw=1.9, swell_hw=2.25, tip_hw=0.65, rust_start_t=0.90, light_bias=0.15,
    )
    draw_agave_blade(
        img, (17.8, 7.1), (22.2, 6.6), (26.4, 6.9), (29.6, 7.7),
        base_hw=1.9, swell_hw=2.25, tip_hw=0.65, rust_start_t=0.90, light_bias=-0.25,
    )

    # Sculpt the deep dark central cup (cx = 15.5, cy = 6.3) from which all blades radiate
    for y in range(4, 9):
        for x in range(11, 21):
            dx = (x - 15.5) / 3.6
            dy = (y - 6.3) / 1.85
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 <= 0.30:
                    put_px(img, x, y, mid[0])
                elif d2 <= 0.68:
                    put_px(img, x, y, mid[1])
                else:
                    put_px(img, x, y, mid[2])
    # Tiny central tight leaf cone tip tucked inside the dark cup
    put_px(img, 15, 5, mid[3])
    put_px(img, 16, 5, mid[2])

    # Two broadest front leaves sweeping forward and curling outward to prominent rust-red tips
    draw_agave_blade(
        img,
        p0=(15.8, 7.4), p1=(18.6, 12.1), p2=(23.8, 12.7), p3=(28.3, 10.3),
        base_hw=2.25, swell_hw=2.85, tip_hw=0.80,
        rust_start_t=0.64, light_bias=-0.18, front_curl=True,
    )
    draw_agave_blade(
        img,
        p0=(15.2, 7.4), p1=(12.4, 12.1), p2=(7.2, 12.7), p3=(2.7, 10.3),
        base_hw=2.25, swell_hw=2.85, tip_hw=0.80,
        rust_start_t=0.64, light_bias=0.22, front_curl=True,
    )

    # Re-deepen the immediate front lip of the dark central cup so the cup contrast reads crisply at 1x
    cup_polish = [
        (14, 6, mid[0]), (15, 6, mid[0]), (16, 6, mid[0]), (17, 6, mid[1]),
        (13, 6, mid[1]), (18, 6, mid[1]),
        (14, 7, mid[1]), (15, 7, mid[0]), (16, 7, mid[1]), (17, 7, mid[1]),
        (13, 7, mid[2]), (18, 7, mid[2]),
    ]
    for cx_p, cy_p, col in cup_polish:
        put_px(img, cx_p, cy_p, col)

    # Crisp marginal teeth glints & rust-red curled tip accents for unmistakable 1x readability
    detail_accents = [
        # Marginal silver teeth along broad front blades
        (10, 9, mid[7]), (8, 10, mid[7]), (21, 9, mid[6]), (23, 10, mid[6]),
        # Left outward-curled rust-red tip polish
        (2, 10, brk[0]), (3, 10, brk[5]), (4, 10, brk[4]), (5, 11, brk[4]), (4, 11, brk[3]), (3, 11, brk[2]),
        # Right outward-curled rust-red tip polish
        (29, 10, brk[0]), (28, 10, brk[4]), (27, 10, brk[4]), (26, 11, brk[3]), (27, 11, brk[3]), (28, 11, brk[2]),
    ]
    for ax, ay, col in detail_accents:
        if img.getpixel((ax, ay))[3] == 255:
            put_px(img, ax, ay, col)

    return img


# ---------------------------------------------------------------------------
# Validation & Entrypoint
# ---------------------------------------------------------------------------
def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    random.seed(16034)
    # Touch ImageDraw to ensure PIL drawing module availability per contract
    _ = ImageDraw

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-saguaro-fork", (32, 48), build_saguaro_fork()),
        ("fa-prickly-pear-fan", (32, 32), build_prickly_pear_fan()),
        ("fa-desert-agave", (32, 16), build_desert_agave()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()