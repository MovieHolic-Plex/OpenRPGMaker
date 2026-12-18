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


P = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def draw_line(img, x0, y0, x1, y1, col):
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


def draw_ellipse_shadow(img, cx, cy, rx, ry, outer_col, inner_col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            nx = (x - cx) / max(0.5, rx)
            ny = (y - cy) / max(0.5, ry)
            d = nx * nx + ny * ny
            if d <= 0.58:
                put(img, x, y, inner_col)
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put(img, x, y, outer_col)


def is_mask_edge(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def build_concert_harp():
    """fa-elven-concert-harp: 32x48 px, 3/4 top-down view."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    fol = P["foliage"]
    sil_dark = P["steel"][0]
    sil_mid0 = P["steel"][2]
    cw = P["coolwhite"]
    wh = P["white"]
    amb_out = P["floorwood"][0]
    ora = P["orange"]
    yel = P["yellow"]

    # 1. Soft opaque contact shadow under the broad leaf-shaped foot
    draw_ellipse_shadow(img, 15.5, 42.0, 13.0, 4.2, P["pavement"][0], P["asphalt"][0])

    # 2. Broad leaf-shaped foot in 3/4 perspective (top blade plane + 2px front thickness)
    leaf_spans = {
        3: [(35, 36), (39, 40)],
        4: [(34, 36), (38, 41)],
        5: [(33, 42)],
        6: [(32, 42)],
        7: [(32, 43)],
        8: [(32, 43)],
        9: [(32, 43)],
        10: [(31, 43)],
        11: [(32, 43)],
        12: [(32, 43)],
        13: [(32, 43)],
        14: [(32, 43)],
        15: [(32, 43)],
        16: [(33, 42)],
        17: [(33, 43)],
        18: [(33, 42)],
        19: [(34, 42)],
        20: [(34, 42)],
        21: [(34, 41)],
        22: [(35, 41)],
        23: [(35, 41)],
        24: [(36, 40)],
        25: [(36, 40)],
        26: [(37, 39)],
        27: [(37, 39)],
        28: [(38, 38)],
    }
    top_leaf = set()
    for x, spans in leaf_spans.items():
        for y0, y1 in spans:
            for y in range(y0, y1 + 1):
                top_leaf.add((x, y))

    full_leaf = set(top_leaf)
    for x, y in list(top_leaf):
        full_leaf.add((x, y + 1))
        full_leaf.add((x, y + 2))

    for x, y in full_leaf:
        if is_mask_edge(full_leaf, x, y):
            put(img, x, y, fol[0])
        elif (x, y) not in top_leaf:
            # Front 3D thickness of the carved leaf platform
            put(img, x, y, fol[2] if x < 16 else fol[1])
        else:
            # Top plane of the leaf foot
            if x <= 17 and y <= 37:
                put(img, x, y, fol[5])
            elif y >= 41 or x >= 23:
                put(img, x, y, fol[3])
            else:
                put(img, x, y, fol[4])
            # Front bevel highlight along lower edge of leaf top plane
            if (x, y + 1) not in top_leaf and (x, y + 1) in full_leaf and x < 23:
                put(img, x, y, fol[5] if x < 16 else fol[4])

    # Leaf midrib & lateral veins on top plane
    draw_line(img, 5, 37, 26, 38, fol[6])
    draw_line(img, 11, 37, 14, 34, fol[6])
    draw_line(img, 12, 38, 15, 41, fol[5])
    draw_line(img, 17, 37, 20, 35, fol[6])
    draw_line(img, 18, 38, 21, 40, fol[5])

    # 3. Silverwood pedestal cradle connecting pillar base and soundbox heel
    ped_mask = set()
    for x in range(5, 18):
        y_top = 34 if x < 11 else 35
        y_bot = 39 if 6 <= x <= 15 else 38
        for y in range(y_top, y_bot + 1):
            ped_mask.add((x, y))
    for x, y in ped_mask:
        if is_mask_edge(ped_mask, x, y):
            put(img, x, y, sil_dark)
        elif y <= 35:
            put(img, x, y, cw[5] if x < 12 else cw[4])
        elif y == 36:
            put(img, x, y, cw[3])
        else:
            put(img, x, y, cw[2] if x < 11 else cw[1])

    # 4. Deep amber soundbox along the front-right diagonal edge (wide top soundboard + 3D front/right chest)
    sb_top = set()
    sb_side = set()
    rib_coords = {}
    for y in range(11, 39):
        t = (y - 11) / 27.0
        x_left = int(round(22.0 - 12.2 * t))
        w_top = int(round(4.2 + 1.8 * t))
        w_side = 3 if 13 <= y <= 35 else (2 if 11 <= y <= 37 else 1)
        for x in range(x_left, x_left + w_top):
            sb_top.add((x, y))
        for x in range(x_left + w_top, x_left + w_top + w_side):
            sb_side.add((x, y))
        rib_coords[y] = x_left + (w_top // 2)

    sb_full = sb_top | sb_side
    for x, y in sb_full:
        if is_mask_edge(sb_full, x, y):
            put(img, x, y, amb_out)
        elif (x, y) in sb_top:
            # Upward-facing deep amber soundboard top plane
            if (x - 1, y) not in sb_full or (x - 1, y) in {p for p in sb_full if is_mask_edge(sb_full, *p)}:
                put(img, x, y, ora[5] if y < 26 else ora[4])
            elif (x + 1, y) in sb_side:
                # Ridge highlight separating top soundboard from front-right wall
                put(img, x, y, ora[4] if y < 30 else ora[3])
            else:
                put(img, x, y, ora[4] if y < 23 else ora[3])
            if x == rib_coords.get(y) and 13 <= y <= 37:
                put(img, x, y, ora[1])
        else:
            # Front-right resonant soundbox side face
            put(img, x, y, ora[2] if y < 24 else ora[1])

    # Soundholes on the deep amber front-right face
    for sy in (20, 21, 28, 29):
        rx = rib_coords[sy] + 3
        if (rx, sy) in sb_side and not is_mask_edge(sb_full, rx, sy):
            put(img, rx, sy, amb_out)

    # 5. Gold strings (6 crisp vertical strings with 1px transparent gaps)
    string_xs = [12, 14, 16, 18, 20, 22]
    for sx in string_xs:
        # Find where this string meets the central string rib on the amber soundboard
        end_y = 36
        for y in range(13, 38):
            if rib_coords.get(y, 99) <= sx:
                end_y = y
                break
        start_y = 8 if sx <= 14 else (9 if sx <= 18 else 10)
        for y in range(start_y, end_y):
            if y <= start_y + 3:
                col = yel[5]
            elif y <= (start_y + end_y) // 2 + 2:
                col = yel[4]
            else:
                col = yel[3]
            put(img, sx, y, col)
        # Gold anchor bridge pin on the soundboard rib
        put(img, sx, end_y, yel[4])
        put(img, sx, min(37, end_y + 1), yel[2])

    # 6. Tall sculpted silverwood forepillar on the left (completing the triangular silverwood frame)
    pillar_mask = set()
    for y in range(3, 38):
        if y <= 6:
            x0, x1 = 4, 9
        elif y <= 9:
            x0, x1 = 4, 8
        elif y <= 33:
            x0, x1 = 5, 9
        else:
            x0, x1 = 5, 10
        for x in range(x0, x1 + 1):
            pillar_mask.add((x, y))
    # Remove tiny corner pixels on crown for sculpted elven finial
    pillar_mask.discard((4, 3))
    pillar_mask.discard((9, 3))

    for x, y in pillar_mask:
        if is_mask_edge(pillar_mask, x, y):
            put(img, x, y, sil_dark)
        elif y <= 5:
            # 3/4 top cap plane of the silverwood pillar
            put(img, x, y, wh[6] if x <= 7 else cw[5])
        elif y == 6:
            put(img, x, y, cw[4])
        else:
            # Vertical fluted silverwood column
            if x <= 6:
                put(img, x, y, wh[6] if y < 16 else cw[5])
            elif x == 7:
                put(img, x, y, cw[3])
            else:
                put(img, x, y, cw[1] if y < 28 else cw[0])

    # Carved silverwood leaf-rings along the pillar + silverwood trim clasp at soundbox knee
    for ry in (14, 22, 30):
        put(img, 6, ry, wh[6])
        put(img, 7, ry, cw[5])
        put(img, 8, ry, cw[2])
        put(img, 6, ry + 1, cw[2])
        put(img, 7, ry + 1, cw[1])
        put(img, 8, ry + 1, sil_mid0)

    # Silverwood upper knee molding where soundbox meets neck
    for x in range(23, 28):
        put(img, x, 13, cw[4] if x < 26 else cw[2])
        put(img, x, 14, sil_dark)

    # 7. Sweeping green S-curved harmonic neck (visible 3px top plane + 2px front face + gold tuning pins)
    neck_top = set()
    neck_front = set()
    neck_pin_y = {}
    for x in range(8, 29):
        if x <= 23:
            u = (x - 8) / 15.0
            yc = 4.2 + 4.0 * math.sin(u * math.pi * 0.78)
        else:
            # Graceful upward leaf-scroll curl at front-right tip
            yc = 7.8 - 0.55 * (x - 23)
        y_top0 = int(round(yc)) - 2
        y_top1 = int(round(yc))
        y_fr1 = y_top1 + 2
        if x >= 26:
            y_fr1 = y_top1 + 3
        for y in range(y_top0, y_top1 + 1):
            neck_top.add((x, y))
        for y in range(y_top1 + 1, y_fr1 + 1):
            neck_front.add((x, y))
        neck_pin_y[x] = y_top1 + 1

    # Add curled scroll tip tuck
    neck_front.add((28, 9))
    neck_front.add((29, 8))
    neck_top.add((29, 7))

    neck_full = neck_top | neck_front
    for x, y in neck_full:
        if is_mask_edge(neck_full, x, y):
            put(img, x, y, fol[0])
        elif (x, y) in neck_top:
            if (x, y - 1) in neck_full and is_mask_edge(neck_full, x, y - 1):
                put(img, x, y, fol[6] if x < 21 else fol[5])
            else:
                put(img, x, y, fol[5] if x < 24 else fol[4])
        else:
            put(img, x, y, fol[3] if x < 20 else fol[2])

    # Gold tuning pins along the front face of the sweeping green neck
    for sx in string_xs:
        py = neck_pin_y.get(sx, 8)
        put(img, sx, py, yel[4])

    return img


def build_seedpod_cradle():
    """fa-elven-seedpod-cradle: 48x32 px, 3/4 top-down view."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = P["wood"]
    ced = P["cedar"]
    brk = P["brick"]
    cha = P["cha"]
    mid = P["midori"]
    mos = P["moss"]

    # 1. Soft opaque contact shadows under both curved rockers and center hull
    draw_ellipse_shadow(img, 13.5, 28.5, 6.8, 2.0, P["pavement"][0], P["asphalt"][0])
    draw_ellipse_shadow(img, 33.5, 28.5, 6.8, 2.0, P["pavement"][0], P["asphalt"][0])
    draw_ellipse_shadow(img, 23.5, 27.5, 8.5, 1.8, P["pavement"][0], P["pavement"][0])

    # 2. Two curved wooden rockers underneath the left and right thirds of the seedpod
    for rcx in (13.5, 33.5):
        rocker_mask = set()
        x_start = int(rcx - 5.5)
        x_end = int(rcx + 5.5)
        # Support strut linking pod belly to rocker center
        for sx in range(int(rcx - 1.5), int(rcx + 2.5)):
            for sy in range(21, 27):
                rocker_mask.add((sx, sy))
        # Crescent curved rocker skid
        for x in range(x_start, x_end + 1):
            dx = x - rcx
            yc = 28.0 - 0.11 * (dx * dx)
            y0 = int(round(yc)) - 2
            y1 = int(round(yc)) + 1
            for y in range(y0, y1 + 1):
                rocker_mask.add((x, y))
        # Curled rocker tips at both ends of each rocker
        for tip_x in (x_start, x_end):
            rocker_mask.add((tip_x, 23))
            rocker_mask.add((tip_x, 24))

        for x, y in rocker_mask:
            if is_mask_edge(rocker_mask, x, y):
                put(img, x, y, wd[0])
            else:
                if (x, y - 1) in rocker_mask and is_mask_edge(rocker_mask, x, y - 1):
                    # Visible 3/4 top edge of the curved rocker blade
                    put(img, x, y, ced[5] if x <= rcx else ced[4])
                else:
                    put(img, x, y, ced[3] if x <= rcx else wd[3])

    # 3. Split mahogany seedpod geometry (lengthwise, wide open top plane + deep curved front face)
    pod_mask = set()
    back_top = {}
    front_lip = {}
    pod_bot = {}

    for x in range(2, 46):
        if x <= 4:
            # Curled woody botanical stem tip on left
            y_bt = 7 + (4 - x)
            y_bt_low = 12 - (4 - x) // 2
            for y in range(y_bt, y_bt_low + 1):
                pod_mask.add((x, y))
            continue
        if x >= 43:
            # Pointed seedpod apex on right
            y_bt = 10 + (x - 43)
            y_bt_low = 13 - (x - 44 if x > 44 else 0)
            for y in range(y_bt, max(y_bt, y_bt_low) + 1):
                pod_mask.add((x, y))
            continue

        u = (x - 23.5) / 19.5  # [-0.95 .. 0.95]
        arch = math.sqrt(max(0.0, 1.0 - u * u))
        # Slightly raised head-hood curve toward the left end like a natural cradle pod
        head_tilt = -1.1 * max(0.0, -u)
        y_bt = int(round(10.0 - 5.8 * arch + head_tilt))
        y_fl = int(round(10.5 + 5.6 * arch + 0.4 * head_tilt))
        y_bo = int(round(12.0 + 12.4 * (arch ** 1.15)))

        back_top[x] = y_bt
        front_lip[x] = y_fl
        pod_bot[x] = y_bo
        for y in range(y_bt, y_bo + 1):
            pod_mask.add((x, y))

    # Draw outer mahogany shell & back inner rim first
    for x, y in pod_mask:
        if is_mask_edge(pod_mask, x, y):
            put(img, x, y, brk[0])
            continue

        if x <= 5:
            # Woody calyx / stem cap accent at left tip
            put(img, x, y, mos[2] if y <= 9 else wd[3])
            continue
        if x >= 42:
            put(img, x, y, brk[3] if y <= 11 else brk[1])
            continue

        y_bt = back_top[x]
        y_fl = front_lip[x]
        y_bo = pod_bot[x]

        if y <= y_bt + 2:
            # Far (back) split mahogany rim
            if y == y_bt + 1:
                put(img, x, y, cha[5] if x < 28 else brk[4])
            else:
                put(img, x, y, brk[1])
        elif y < y_fl:
            # Interior recess shadow before laying cushion
            put(img, x, y, brk[0])
        else:
            # Curved front face of the mahogany seedpod hull
            depth_t = (y - y_fl) / max(1.0, (y_bo - y_fl))
            horiz_t = (x - 6) / 36.0
            shade = 0.65 * depth_t + 0.35 * horiz_t
            if y == y_bo - 1:
                col = brk[1]
            elif shade < 0.28:
                col = brk[4]
            elif shade < 0.52:
                col = brk[3]
            elif shade < 0.76:
                col = brk[2]
            else:
                col = brk[1]
            put(img, x, y, col)

    # Organic longitudinal seedpod ribs curving across the front mahogany face
    for x in range(8, 40):
        y_fl = front_lip[x]
        y_bo = pod_bot[x]
        if y_bo - y_fl >= 5:
            ry1 = y_fl + (y_bo - y_fl) // 2
            put(img, x, ry1, brk[2] if x < 26 else brk[1])
            if ry1 + 1 < y_bo - 1:
                put(img, x, ry1 + 1, brk[4] if x < 24 else brk[3])

    # 4. Pale green cushion nestled inside the split pod (with quilted tufts & left head-pillow)
    cushion_mask = set()
    for x in range(7, 40):
        y0 = back_top[x] + 2
        y1 = front_lip[x] - 1
        if x in (7, 39):
            y0 += 1
        for y in range(y0, y1 + 1):
            cushion_mask.add((x, y))

    for x, y in cushion_mask:
        if is_mask_edge(cushion_mask, x, y):
            put(img, x, y, mid[3] if y < front_lip[x] - 1 else mid[2])
        else:
            if x <= 26 and y <= back_top[x] + 5:
                put(img, x, y, mid[7])
            elif x >= 33 or y >= front_lip[x] - 2:
                put(img, x, y, mid[5])
            else:
                put(img, x, y, mid[6])

    # Plump pale-green baby pillow resting on the left side of the cushion
    pillow_mask = set()
    for x in range(8, 17):
        for y in range(back_top[x] + 2, front_lip[x] - 1):
            dx = (x - 12.2) / 4.2
            dy = (y - 9.8) / 3.4
            if dx * dx + dy * dy <= 1.0:
                pillow_mask.add((x, y))
    for x, y in pillow_mask:
        if x == 16 or (x == 15 and (x + 1, y) not in pillow_mask):
            # Soft crease shadow cast onto mattress
            put(img, x, y, mid[4])
        elif is_mask_edge(pillow_mask, x, y):
            put(img, x, y, mid[5])
        elif x <= 13 and y <= 10:
            put(img, x, y, mid[7])
        else:
            put(img, x, y, mid[6])

    # Subtle quilted dimples on the mattress
    for tx, ty in ((22, 11), (29, 11), (34, 11)):
        if (tx, ty) in cushion_mask:
            put(img, tx, ty, mid[4])
            put(img, tx + 1, ty, mid[7])

    # 5. Near split lip bevel + row of 7 blunt seed-shaped bumps along the near lip
    for x in range(7, 41):
        yl = front_lip[x]
        put(img, x, yl - 1, brk[0])
        put(img, x, yl, cha[4] if x < 28 else brk[3])

    bump_xs = [10, 14, 19, 24, 29, 34, 38]
    for bx in bump_xs:
        by = front_lip[bx]
        # 3D blunt oval seed-shaped nodule protruding along the near lip
        # Dark separation outline around bump
        for dx in (-1, 0, 1, 2):
            put(img, bx + dx, by - 2, brk[0])
            put(img, bx + dx, by + 2, brk[1] if dx in (0, 1) else brk[0])
        for dy in (-1, 0, 1):
            put(img, bx - 2, by + dy, brk[0])
            put(img, bx + 2, by + dy, brk[0])

        # Lit blunt seed bump interior (top-left light)
        put(img, bx - 1, by - 1, cha[6])
        put(img, bx, by - 1, cha[6])
        put(img, bx + 1, by - 1, cha[5])

        put(img, bx - 1, by, cha[5])
        put(img, bx, by, cha[5])
        put(img, bx + 1, by, brk[4])

        put(img, bx - 1, by + 1, brk[4])
        put(img, bx, by + 1, brk[3])
        put(img, bx + 1, by + 1, brk[2])

    return img


def draw_carved_foot(img, x0, x1, y0, y1, is_back=False):
    wd = P["wood"]
    ced = P["cedar"]
    foot_mask = set()
    for y in range(y0, y1 + 1):
        # Slight flared paw at bottom row before outline
        pad = 1 if y == y1 - 1 else 0
        for x in range(x0 - pad, x1 + 1):
            foot_mask.add((x, y))
    for x, y in foot_mask:
        if is_mask_edge(foot_mask, x, y):
            put(img, x, y, wd[0])
        elif is_back:
            put(img, x, y, ced[2] if x <= (x0 + x1) // 2 else wd[2])
        else:
            if x <= x0 + 1:
                put(img, x, y, ced[5] if y <= y0 + 2 else ced[4])
            else:
                put(img, x, y, ced[2] if y <= y0 + 2 else wd[3])


def draw_ivory_pole(img, x0, x1, y_top):
    crm = P["cream"]
    yel = P["yellow"]
    for x in range(x0, x1 + 1):
        if x in (x0, x1):
            # Rounded ivory pole end caps
            put(img, x, y_top + 1, crm[0])
            put(img, x, y_top + 2, crm[0])
            continue
        if x in (x0 + 1, x1 - 1):
            put(img, x, y_top, crm[0])
            put(img, x, y_top + 1, crm[4])
            put(img, x, y_top + 2, crm[2])
            put(img, x, y_top + 3, crm[0])
            continue

        # Gold ornamental ferrule rings near pole ends
        if x in (x0 + 3, x1 - 3):
            put(img, x, y_top, yel[0])
            put(img, x, y_top + 1, yel[4])
            put(img, x, y_top + 2, yel[2])
            put(img, x, y_top + 3, yel[0])
        else:
            put(img, x, y_top, crm[0])
            put(img, x, y_top + 1, crm[6] if x < 24 else crm[5])
            put(img, x, y_top + 2, crm[3] if x < 26 else crm[2])
            put(img, x, y_top + 3, crm[0])


def build_leaf_palanquin():
    """fa-elven-leaf-palanquin: 48x32 px, 3/4 top-down view."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    fol = P["foliage"]
    pnk = P["pink"]
    rtf = P["rooftile"]
    ink = P["ink"]
    yel = P["yellow"]

    # 1. Soft opaque contact shadows under all four short feet and the litter belly
    draw_ellipse_shadow(img, 9.5, 25.8, 3.2, 1.4, P["pavement"][0], P["asphalt"][0])
    draw_ellipse_shadow(img, 37.5, 25.8, 3.2, 1.4, P["pavement"][0], P["asphalt"][0])
    draw_ellipse_shadow(img, 13.5, 29.0, 3.8, 1.6, P["pavement"][0], P["asphalt"][0])
    draw_ellipse_shadow(img, 33.5, 29.0, 3.8, 1.6, P["pavement"][0], P["asphalt"][0])
    draw_ellipse_shadow(img, 23.5, 27.5, 11.5, 2.0, P["pavement"][0], P["pavement"][0])

    # 2. Far (back) ivory carrying pole projecting clearly beyond both sides of the seat
    draw_ivory_pole(img, 2, 45, 11)

    # 3. Back pair of short carved feet (visible at outer rear corners in 3/4 perspective)
    draw_carved_foot(img, 8, 11, 21, 26, is_back=True)
    draw_carved_foot(img, 36, 39, 21, 26, is_back=True)

    # 4. Open lotus-leaf litter back wall & lower scalloped leaf platform
    base_mask = set()
    for x in range(11, 37):
        # Scalloped 3-lobed lotus-leaf back crest
        lobe_wave = int(round(0.9 * abs(math.sin((x - 11) / 25.0 * math.pi * 3.0))))
        y_top = 4 - lobe_wave + (1 if x in (11, 12, 35, 36) else 0)
        # Scalloped lower lotus-leaf apron
        bot_wave = 1 if ((x - 11) % 6 in (2, 3)) else 0
        y_bot = 23 + bot_wave - (1 if x in (11, 36) else 0)
        for y in range(y_top, y_bot + 1):
            base_mask.add((x, y))

    for x, y in base_mask:
        if is_mask_edge(base_mask, x, y):
            put(img, x, y, fol[0])
        elif y <= 5:
            # Rolled upper edge of the open back lotus leaf
            put(img, x, y, fol[6] if x < 24 else fol[5])
        elif y <= 10:
            # Concave inner lotus-leaf back wall
            put(img, x, y, fol[4] if x < 23 else fol[3])
        elif y >= 19:
            # Front green lotus-leaf seat platform apron
            put(img, x, y, fol[3] if x < 23 else fol[2])
        else:
            put(img, x, y, fol[1])

    # Radiating pale-green lotus veins on the open back leaf wall
    for vx0, vx1 in ((15, 14), (19, 18), (23, 23), (28, 29), (32, 33)):
        draw_line(img, vx0, 9, vx1, 5, fol[5])

    # 5. Lush plum cushion nestled between the raised green sides (broad top plane + front bolster)
    cush_top = set()
    cush_front = set()
    for x in range(14, 34):
        yt0 = 9 if 15 <= x <= 32 else 10
        yt1 = 16
        yf1 = 19 if 15 <= x <= 32 else 18
        for y in range(yt0, yt1 + 1):
            cush_top.add((x, y))
        for y in range(yt1 + 1, yf1 + 1):
            cush_front.add((x, y))

    cush_full = cush_top | cush_front
    for x, y in cush_full:
        if is_mask_edge(cush_full, x, y):
            put(img, x, y, pnk[0] if y >= 16 else ink[0])
        elif (x, y) in cush_top:
            if y == 16:
                # Rounded front roll of the plum seat cushion
                put(img, x, y, pnk[3] if x < 25 else pnk[2])
            elif x <= 25 and y <= 13:
                put(img, x, y, pnk[3])
            elif x >= 30 or y == 10:
                put(img, x, y, pnk[1])
            else:
                put(img, x, y, pnk[2])
        else:
            # Front vertical face of the plum cushion
            put(img, x, y, pnk[1] if x < 23 else rtf[1])

    # Velvety plum button tufts on the cushion top plane
    for tx, ty in ((19, 13), (24, 13), (28, 13)):
        put(img, tx, ty, rtf[1])
        put(img, tx + 1, ty, pnk[3])

    # 6. Raised green lotus-leaf sides (curled left & right leaf walls flanking the plum cushion)
    for side in ("left", "right"):
        side_mask = set()
        top_roll = set()
        for y in range(5, 22):
            t = (y - 5) / 16.0
            if side == "left":
                x_out = 8 if 7 <= y <= 16 else (9 if 6 <= y <= 19 else 10)
                x_in = 14 if y <= 10 else (15 if y <= 18 else 14)
                for x in range(x_out, x_in + 1):
                    side_mask.add((x, y))
                    # Broad curled 3/4 top rim of the raised green leaf side
                    if y <= 14 and x <= x_out + 3 and y <= 8 + (x - x_out) * 2:
                        top_roll.add((x, y))
                    elif 9 <= y <= 15 and x in (x_in - 2, x_in - 1):
                        top_roll.add((x, y))
            else:
                x_in = 33 if y <= 10 else (32 if y <= 18 else 33)
                x_out = 39 if 7 <= y <= 16 else (38 if 6 <= y <= 19 else 37)
                for x in range(x_in, x_out + 1):
                    side_mask.add((x, y))
                    if y <= 14 and x >= x_out - 3 and y <= 8 + (x_out - x) * 2:
                        top_roll.add((x, y))
                    elif 9 <= y <= 15 and x in (x_in + 1, x_in + 2):
                        top_roll.add((x, y))

        for x, y in side_mask:
            if is_mask_edge(side_mask, x, y):
                put(img, x, y, fol[0])
            elif (x, y) in top_roll:
                if side == "left":
                    put(img, x, y, fol[6] if (y <= 9 or x <= 11) else fol[5])
                else:
                    put(img, x, y, fol[5] if x <= 35 else fol[4])
            else:
                # Front/outer sculpted leaf side face
                if side == "left":
                    put(img, x, y, fol[4] if x <= 11 else fol[3])
                else:
                    put(img, x, y, fol[3] if x <= 35 else fol[2])

        # Botanical leaf vein ribs on the raised green sides
        if side == "left":
            draw_line(img, 10, 8, 12, 17, fol[5])
            draw_line(img, 13, 12, 13, 19, fol[2])
        else:
            draw_line(img, 36, 8, 35, 17, fol[4])
            draw_line(img, 37, 13, 37, 19, fol[1])

    # 7. Front pair of short carved feet
    draw_carved_foot(img, 12, 15, 23, 29, is_back=False)
    draw_carved_foot(img, 32, 35, 23, 29, is_back=False)

    # 8. Near (front) ivory carrying pole projecting beyond the seat + gold mounting brackets
    draw_ivory_pole(img, 1, 46, 20)

    for bx in (15, 31):
        for dx in range(3):
            put(img, bx + dx, 19, yel[0])
            put(img, bx + dx, 24, yel[0])
        for dy in range(20, 24):
            put(img, bx, dy, yel[0] if dy in (20, 23) else yel[4])
            put(img, bx + 1, dy, yel[5] if dy == 20 else (yel[3] if dy == 21 else yel[2]))
            put(img, bx + 2, dy, yel[0] if dy in (20, 23) else yel[1])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-concert-harp", (32, 48), build_concert_harp()),
        ("fa-elven-seedpod-cradle", (48, 32), build_seedpod_cradle()),
        ("fa-elven-leaf-palanquin", (48, 32), build_leaf_palanquin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()