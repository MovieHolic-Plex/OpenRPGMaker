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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in RAMPS.values() for c in ramp}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def is_mask_border(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def dist_point_to_seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at pixel index {idx} is not in locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-brass-tub-rocker (32x32)
# "A deep brass basin tilts forward between two black iron hoops,
#  exposing its gold interior above the curved rocker feet.."
# ---------------------------------------------------------------------------
def draw_brass_tub_rocker():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    brass = RAMPS["yellow"]
    warm = RAMPS["orange"]
    iron = RAMPS["kuro"]
    ink = RAMPS["ink"]
    pave = RAMPS["pavement"]

    # 1. Soft opaque contact shadow under the curved rocker feet and tub base
    for y in range(27, 31):
        for x in range(3, 29):
            px, py = x + 0.5, y + 0.5
            # Left rocker ground contact, right rocker ground contact, and center bridge shadow
            d_left = ((px - 6.8) / 4.6) ** 2 + ((py - 29.0) / 1.7) ** 2
            d_right = ((px - 25.2) / 4.6) ** 2 + ((py - 29.0) / 1.7) ** 2
            d_mid = ((px - 16.0) / 8.5) ** 2 + ((py - 28.4) / 1.4) ** 2
            d = min(d_left, d_right, d_mid)
            if d <= 1.0:
                put_px(img, x, y, ink[0] if d < 0.58 else pave[0])

    # 2. Recessed dark iron cross-stretcher bar tying the two rockers under the tub
    draw.rectangle([7, 25, 24, 27], fill=iron[0])
    for x in range(8, 24):
        put_px(img, x, 26, iron[2] if x < 16 else iron[1])

    # Helper mask for curved rocker feet (left & right crescent sled runners)
    rocker_mask = [[False] * w for _ in range(h)]
    for y in range(21, 30):
        for x in range(1, 31):
            px, py = x + 0.5, y + 0.5
            # Left curved rocker runner: sweeps down at x=6.3 and curls upward at front toe (x=11) & rear heel (x=1.5)
            if 1.0 <= px <= 11.8:
                yc = 27.3 - 0.165 * ((px - 6.3) ** 2)
                if abs(py - yc) <= 1.38:
                    rocker_mask[y][x] = True
                # Rolled front rocker scroll toe
                if math.hypot(px - 10.7, py - 24.3) <= 1.25:
                    rocker_mask[y][x] = True
                # Short iron pedestal strut connecting left hoop base to rocker runner
                if 3.2 <= px <= 6.2 and 22.0 <= py <= 26.8:
                    rocker_mask[y][x] = True

            # Right curved rocker runner (mirror across x = 16.0)
            mx = 32.0 - px
            if 1.0 <= mx <= 11.8:
                yc = 27.3 - 0.165 * ((mx - 6.3) ** 2)
                if abs(py - yc) <= 1.38:
                    rocker_mask[y][x] = True
                if math.hypot(mx - 10.7, py - 24.3) <= 1.25:
                    rocker_mask[y][x] = True
                if 3.2 <= mx <= 6.2 and 22.0 <= py <= 26.8:
                    rocker_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not rocker_mask[y][x]:
                continue
            if is_mask_border(rocker_mask, x, y, w, h):
                # Top-facing inner bevel highlight vs outer dark iron outline
                if y > 0 and not rocker_mask[y - 1][x] and y < 27 and x not in (1, 30):
                    put_px(img, x, y, iron[0])
                else:
                    put_px(img, x, y, iron[0])
            else:
                # Lit top-left iron sheen on curved runner interior
                top_lit = not rocker_mask[y - 1][x] or (y >= 2 and not rocker_mask[y - 2][x])
                if top_lit and x < 26:
                    put_px(img, x, y, iron[5] if x < 12 else iron[4])
                else:
                    put_px(img, x, y, iron[3] if x < 16 else iron[2])

    # Crisp 1px metallic highlight along top curve of both rocker feet
    for x in range(2, 11):
        for y in range(23, 28):
            if rocker_mask[y][x] and not rocker_mask[y - 1][x]:
                if y + 1 < h and rocker_mask[y + 1][x] and not is_mask_border(rocker_mask, x, y + 1, w, h):
                    put_px(img, x, y + 1, iron[5])
    for x in range(21, 30):
        for y in range(23, 28):
            if rocker_mask[y][x] and not rocker_mask[y - 1][x]:
                if y + 1 < h and rocker_mask[y + 1][x] and not is_mask_border(rocker_mask, x, y + 1, w, h):
                    put_px(img, x, y + 1, iron[4])

    # 3. Back arcs of the two vertical black iron hoops (behind the brass tub edges)
    def in_left_hoop(px, py):
        d_out = ((px - 4.7) / 3.4) ** 2 + ((py - 14.8) / 8.4) ** 2
        d_in = ((px - 5.0) / 1.55) ** 2 + ((py - 14.8) / 5.4) ** 2
        # Solid elliptical hoop ring with horizontal pivot crossbar across the center
        in_ring = (d_out <= 1.0) and (d_in > 1.0)
        in_bar = (1.6 <= px <= 7.8) and (13.3 <= py <= 15.8)
        return in_ring or in_bar

    hoop_back_mask = [[False] * w for _ in range(h)]
    hoop_front_mask = [[False] * w for _ in range(h)]
    for y in range(5, 25):
        for x in range(0, 32):
            px, py = x + 0.5, y + 0.5
            # Left hoop: x <= 4 (plus pivot clamp at y=13..15, x<=6) is front; x >= 5 is rear arc
            if in_left_hoop(px, py):
                if x <= 4 or (13 <= y <= 15 and x <= 6):
                    hoop_front_mask[y][x] = True
                else:
                    hoop_back_mask[y][x] = True
            # Right hoop (mirrored)
            mx = 32.0 - px
            if in_left_hoop(mx, py):
                if x >= 27 or (13 <= y <= 15 and x >= 25):
                    hoop_front_mask[y][x] = True
                else:
                    hoop_back_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if hoop_back_mask[y][x]:
                if is_mask_border(hoop_back_mask, x, y, w, h):
                    put_px(img, x, y, iron[0])
                else:
                    put_px(img, x, y, iron[2] if x < 16 else iron[1])

    # 4. Deep brass basin tilted forward, exposing its gold interior
    cx, cy_mouth = 16.0, 10.4
    rx_mouth, ry_mouth = 9.8, 7.2
    rx_in, ry_in = 8.1, 5.6

    tub_mask = [[False] * w for _ in range(h)]
    mouth_mask = [[False] * w for _ in range(h)]
    interior_mask = [[False] * w for _ in range(h)]

    for y in range(2, 26):
        for x in range(5, 27):
            px, py = x + 0.5, y + 0.5
            d_mouth = ((px - cx) / rx_mouth) ** 2 + ((py - cy_mouth) / ry_mouth) ** 2
            d_inner = ((px - cx) / rx_in) ** 2 + ((py - (cy_mouth + 0.3)) / ry_in) ** 2
            if d_mouth <= 1.0:
                tub_mask[y][x] = True
                mouth_mask[y][x] = True
                if d_inner <= 1.0:
                    interior_mask[y][x] = True
            # Deep rounded brass belly hanging below the tilted mouth plane
            if py >= cy_mouth:
                t = (py - cy_mouth) / 14.3
                if t <= 1.0:
                    hw = rx_mouth * math.sqrt(max(0.0, 1.0 - (t ** 2.15)))
                    if abs(px - cx) <= hw:
                        tub_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not tub_mask[y][x]:
                continue
            px, py = x + 0.5, y + 0.5

            # Outer silhouette outline of brass basin in darkest brass ramp shade
            if is_mask_border(tub_mask, x, y, w, h):
                put_px(img, x, y, brass[0])
                continue

            if interior_mask[y][x]:
                # Concave gold interior: top-left inner wall is overhung in warm shadow;
                # lower-right & inner bowl wall face directly into top-left light
                u = (px - cx) / rx_in
                v = (py - (cy_mouth + 0.3)) / ry_in
                # Inner boundary crease under the rolled rim
                if is_mask_border(interior_mask, x, y, w, h):
                    put_px(img, x, y, brass[0] if (u + v) < 0.1 else brass[2])
                    continue

                # Subtle recessed circular floor seam deep inside the tilted basin
                d_floor = ((px - 16.2) / 4.8) ** 2 + ((py - 11.8) / 3.1) ** 2
                concave_light = 0.62 * u + 0.72 * v
                if 0.86 <= d_floor <= 1.08:
                    col = brass[2] if concave_light < 0.05 else brass[3]
                elif concave_light < -0.36:
                    col = brass[1]
                elif concave_light < -0.14:
                    col = warm[2]
                elif concave_light < 0.08:
                    col = brass[2]
                elif concave_light < 0.34:
                    col = brass[3]
                elif concave_light < 0.58:
                    col = brass[4]
                else:
                    col = brass[5]
                put_px(img, x, y, col)

            elif mouth_mask[y][x]:
                # Thick rolled brass rim framing the open gold interior
                ang = math.atan2((py - cy_mouth) / ry_mouth, (px - cx) / rx_mouth)
                # Top-left angle is around -2.35 rad (-135 deg)
                rim_lit = math.cos(ang + 2.35)
                if rim_lit > 0.68:
                    col = brass[5]
                elif rim_lit > 0.22:
                    col = brass[4]
                elif rim_lit > -0.35:
                    col = brass[3]
                else:
                    col = brass[2]
                put_px(img, x, y, col)

            else:
                # Deep exterior rounded brass belly below the front lip
                t = (py - cy_mouth) / 14.3
                hw = max(1.0, rx_mouth * math.sqrt(max(0.0, 1.0 - (t ** 2.15))))
                nx = (px - cx) / hw
                ny = t
                # Top-left 3D sphere/cylinder illumination + hammered horizontal rib
                lit = -0.68 * nx - 0.32 * (ny - 0.55)
                # Decorative embossed band 2-3 px below the front rim
                mouth_front_y = cy_mouth + ry_mouth * math.sqrt(max(0.0, 1.0 - ((px - cx) / rx_mouth) ** 2))
                rib_dy = py - mouth_front_y
                if 2.1 <= rib_dy <= 3.1:
                    lit += 0.22
                elif 3.1 < rib_dy <= 3.9:
                    lit -= 0.20

                if lit > 0.50:
                    col = brass[5]
                elif lit > 0.24:
                    col = brass[4]
                elif lit > -0.04:
                    col = brass[3]
                elif lit > -0.32:
                    col = brass[2]
                else:
                    # Subtle reflected rim light near far-right edge
                    col = brass[2] if nx > 0.84 else brass[1]
                put_px(img, x, y, col)

    # 5. Front arcs of the two black iron hoops + trunnion pivot brackets clamping the tub
    for y in range(h):
        for x in range(w):
            if not hoop_front_mask[y][x]:
                continue
            if is_mask_border(hoop_front_mask, x, y, w, h):
                put_px(img, x, y, iron[0])
            else:
                # Metallic top-left lighting on each black iron hoop
                if y <= 10 or (x in (2, 28) and y < 18):
                    put_px(img, x, y, iron[5] if x < 16 else iron[4])
                elif y <= 17:
                    put_px(img, x, y, iron[3] if x < 16 else iron[2])
                else:
                    put_px(img, x, y, iron[2] if x < 16 else iron[1])

    # Crisp iron edge glints on the hoops and gleaming brass trunnion pivot pins
    for y in (8, 9, 10, 11, 16, 17):
        if hoop_front_mask[y][2]:
            put_px(img, 2, y, iron[5])
        if hoop_front_mask[y][29] and hoop_front_mask[y][28]:
            put_px(img, 28, y, iron[4])

    # Brass pivot rivets securing the tilting tub to the left and right iron hoops
    put_px(img, 5, 14, brass[4])
    put_px(img, 4, 14, brass[2])
    put_px(img, 26, 14, brass[3])
    put_px(img, 27, 14, brass[1])

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-iron-spoked-stove (32x32)
# "A squat three-footed iron firepot has three thick spokes across its open
#  ember bed and a wedge-shaped ash drawer pulled forward.."
# ---------------------------------------------------------------------------
def draw_iron_spoked_stove():
    random.seed(1042)
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    iron = RAMPS["kuro"]
    red = RAMPS["red"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]
    ash = RAMPS["concrete"]
    ink = RAMPS["ink"]
    pave = RAMPS["pavement"]

    # 1. Ground contact shadows under all 3 tripod feet and the pulled-out ash drawer
    shadow_zones = [
        (3.0, 23.8, 2.5, 1.3),   # Under Foot 1 (left)
        (28.5, 23.8, 2.5, 1.3),  # Under Foot 2 (right-side)
        (23.0, 28.5, 3.0, 1.5),  # Under Foot 3 (front-right)
        (11.5, 28.4, 6.8, 2.0),  # Under pulled-forward wedge ash drawer
        (16.0, 24.5, 8.5, 2.6),  # Soft base shadow under squat firepot
    ]
    for y in range(21, 31):
        for x in range(1, 31):
            px, py = x + 0.5, y + 0.5
            d_min = min(((px - sx) / rx) ** 2 + ((py - sy) / ry) ** 2 for sx, sy, rx, ry in shadow_zones)
            if d_min <= 1.0:
                put_px(img, x, y, ink[0] if d_min < 0.55 else pave[0])

    # Helper to draw a chunky cast-iron tripod foot from a mask
    def render_iron_part(mask, bias=0):
        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    continue
                if is_mask_border(mask, x, y, w, h):
                    put_px(img, x, y, iron[0])
                else:
                    top_open = (y > 0 and not mask[y - 1][x]) or (y > 1 and not mask[y - 2][x])
                    left_open = (x > 0 and not mask[y][x - 1]) or (x > 1 and not mask[y][x - 2])
                    idx = 3 + bias
                    if top_open and left_open:
                        idx = 5 + bias
                    elif top_open or left_open:
                        idx = 4 + bias
                    elif x + 1 < w and not mask[y][x + 1]:
                        idx = 2 + bias
                    idx = max(1, min(6, idx))
                    put_px(img, x, y, iron[idx])

    # 2. Foot 1 (Left tripod leg) and Foot 2 (Upper-right tripod leg)
    foot1_mask = [[False] * w for _ in range(h)]
    foot2_mask = [[False] * w for _ in range(h)]
    for y in range(15, 25):
        for x in range(1, 31):
            px, py = x + 0.5, y + 0.5
            # Foot 1: flares outward left from pot side (5.5, 17.5) down to pad at (2.8, 22.8)
            if dist_point_to_seg(px, py, 5.8, 17.2, 2.8, 22.2) <= 1.85:
                foot1_mask[y][x] = True
            if 1.0 <= px <= 5.0 and 21.2 <= py <= 23.9:
                foot1_mask[y][x] = True

            # Foot 2: flares outward right from pot side (26.2, 17.2) down to pad at (29.2, 22.2)
            if dist_point_to_seg(px, py, 26.2, 17.2, 29.2, 22.2) <= 1.85:
                foot2_mask[y][x] = True
            if 27.0 <= px <= 31.0 and 21.2 <= py <= 23.9:
                foot2_mask[y][x] = True

    render_iron_part(foot1_mask, bias=0)
    render_iron_part(foot2_mask, bias=-1)

    # 3. Squat Cast-Iron Firepot Body + Overhanging Rim Collar
    cx, cy_top = 16.0, 9.2
    rx_rim, ry_rim = 11.8, 5.8
    rx_in, ry_in = 8.9, 4.1

    pot_mask = [[False] * w for _ in range(h)]
    collar_mask = [[False] * w for _ in range(h)]
    for y in range(3, 25):
        for x in range(4, 28):
            px, py = x + 0.5, y + 0.5
            # Overhanging thick cast-iron top collar extruded 1.8 px
            for dz in (0.0, 0.6, 1.2, 1.8):
                if ((px - cx) / rx_rim) ** 2 + ((py - (cy_top + dz)) / ry_rim) ** 2 <= 1.0:
                    pot_mask[y][x] = True
                    collar_mask[y][x] = True
                    break
            # Squat rounded pot belly underneath collar down to cy_bot = 18.8
            if cy_top + 1.0 <= py <= 23.6:
                t = max(0.0, min(1.0, (py - 10.2) / 8.8))
                rx_b = 10.6 - 0.8 * (t ** 1.6)
                ry_b = 4.6
                if py <= 18.8:
                    if abs(px - cx) <= rx_b:
                        pot_mask[y][x] = True
                else:
                    if ((px - cx) / rx_b) ** 2 + ((py - 18.8) / ry_b) ** 2 <= 1.0:
                        pot_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not pot_mask[y][x]:
                continue
            px, py = x + 0.5, y + 0.5
            if is_mask_border(pot_mask, x, y, w, h):
                put_px(img, x, y, iron[0])
                continue

            if collar_mask[y][x]:
                # Top plane vs front vertical lip of collar
                on_top_face = ((px - cx) / rx_rim) ** 2 + ((py - cy_top) / ry_rim) ** 2 <= 1.0
                nx = (px - cx) / rx_rim
                if on_top_face:
                    ang = math.atan2((py - cy_top) / ry_rim, nx)
                    lit = math.cos(ang + 2.30)
                    # Bright front-left bevel where top rim steps down to collar lip
                    next_on_top = ((px - cx) / rx_rim) ** 2 + ((py + 1.0 - cy_top) / ry_rim) ** 2 <= 1.0
                    if not next_on_top and py > cy_top and nx < 0.35:
                        col = iron[6] if nx < -0.15 else iron[5]
                    elif lit > 0.62:
                        col = iron[5]
                    elif lit > 0.10:
                        col = iron[4]
                    elif lit > -0.45:
                        col = iron[3]
                    else:
                        col = iron[2]
                else:
                    # Vertical overhang lip of collar
                    if is_mask_border(collar_mask, x, y, w, h):
                        col = iron[0]
                    elif nx < -0.35:
                        col = iron[4]
                    elif nx < 0.15:
                        col = iron[3]
                    elif nx < 0.60:
                        col = iron[2]
                    else:
                        col = iron[1]
                put_px(img, x, y, col)
            else:
                # Squat cast-iron cylinder belly with molded horizontal rib
                nx = (px - cx) / 10.4
                rib_y = 14.8 + 3.6 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
                lit = -0.75 * nx + 0.12
                # Shadow directly under overhanging top collar
                if y > 0 and collar_mask[y - 1][x]:
                    lit -= 0.45
                elif abs(py - rib_y) <= 0.55:
                    lit += 0.25

                if lit > 0.52:
                    col = iron[5]
                elif lit > 0.22:
                    col = iron[4]
                elif lit > -0.12:
                    col = iron[3]
                elif lit > -0.45:
                    col = iron[2]
                else:
                    col = iron[2] if nx > 0.85 else iron[1]
                put_px(img, x, y, col)

    # 4. Open Ember Bed & Three Thick Iron Spokes across the top opening
    ember_mask = [[False] * w for _ in range(h)]
    for y in range(4, 15):
        for x in range(6, 26):
            px, py = x + 0.5, y + 0.5
            if ((px - cx) / rx_in) ** 2 + ((py - cy_top) / ry_in) ** 2 <= 1.0:
                ember_mask[y][x] = True

    # Hot coal bed inside opening
    hot_spots = [
        (13.5, 7.2), (18.2, 7.3),   # Top ember sector
        (10.8, 9.8), (12.8, 11.2),  # Front-left ember sector
        (21.0, 9.8), (19.2, 11.2),  # Front-right ember sector
    ]
    for y in range(h):
        for x in range(w):
            if not ember_mask[y][x]:
                continue
            px, py = x + 0.5, y + 0.5
            if is_mask_border(ember_mask, x, y, w, h):
                put_px(img, x, y, iron[0])
                continue
            # Sunken back-inner firepot wall just below top rim arc
            in_dropped = ((px - cx) / rx_in) ** 2 + ((py - (cy_top + 1.1)) / ry_in) ** 2 <= 1.0
            if not in_dropped:
                put_px(img, x, y, red[0] if (x + y) % 2 == 0 else iron[1])
                continue

            d_hot = min(math.hypot((px - hx) * 0.85, py - hy) for hx, hy in hot_spots)
            jitter = (random.random() - 0.5) * 0.65
            heat = 2.4 - d_hot + jitter
            if heat > 1.55:
                col = yellow[5]
            elif heat > 1.15:
                col = orange[5]
            elif heat > 0.72:
                col = orange[4]
            elif heat > 0.30:
                col = orange[3]
            elif heat > -0.15:
                col = red[3]
            else:
                col = red[2] if (x * 3 + y) % 2 == 0 else red[1]
            put_px(img, x, y, col)

    # Three thick radial iron spokes meeting at central hub across the open ember bed
    spokes = [
        (16.0, 9.3, 7.3, 6.8),   # Spoke 1: Top-left (~205 deg)
        (16.0, 9.3, 24.7, 6.8),  # Spoke 2: Top-right (~335 deg)
        (16.0, 9.3, 16.0, 13.6), # Spoke 3: Front-bottom (90 deg)
    ]
    spoke_mask = [[False] * w for _ in range(h)]
    for y in range(4, 15):
        for x in range(6, 26):
            if not ember_mask[y][x]:
                continue
            px, py = x + 0.5, y + 0.5
            in_hub = ((px - 16.0) / 2.35) ** 2 + ((py - 9.3) / 1.55) ** 2 <= 1.0
            d_sp = min(dist_point_to_seg(px, py, ax, ay, bx, by) for ax, ay, bx, by in spokes)
            if in_hub or d_sp <= 1.52:
                spoke_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not spoke_mask[y][x]:
                continue
            px, py = x + 0.5, y + 0.5
            # Crisp dark iron / heat-tinted edge against the glowing embers
            if is_mask_border(spoke_mask, x, y, w, h) and not is_mask_border(ember_mask, x, y, w, h):
                # Bottom/right edge catches warm dark ember underglow, top/left gets dark iron outline
                if (y + 1 < h and not spoke_mask[y + 1][x] and ember_mask[y + 1][x]):
                    put_px(img, x, y, orange[0])
                else:
                    put_px(img, x, y, iron[0])
            else:
                in_hub_core = ((px - 15.8) / 1.4) ** 2 + ((py - 9.1) / 0.9) ** 2 <= 1.0
                if in_hub_core:
                    put_px(img, x, y, iron[6] if px < 16.0 else iron[5])
                else:
                    put_px(img, x, y, iron[5] if px < 17.5 else iron[4])

    # 5. Foot 3 (Front-Right Cast-Iron Leg)
    foot3_mask = [[False] * w for _ in range(h)]
    for y in range(19, 29):
        for x in range(19, 27):
            px, py = x + 0.5, y + 0.5
            if dist_point_to_seg(px, py, 21.8, 20.8, 23.2, 26.8) <= 2.0:
                foot3_mask[y][x] = True
            if 20.8 <= px <= 25.6 and 25.5 <= py <= 28.4:
                foot3_mask[y][x] = True
    render_iron_part(foot3_mask, bias=0)

    # 6. Wedge-Shaped Ash Drawer Pulled Forward (front-left/center bay x=5..18, y=17..28)
    # Dark drawer housing slot cut into lower front stove belly
    for y in range(17, 21):
        for x in range(9, 17):
            if y == 17 and 9 < x < 16:
                put_px(img, x, y, iron[4])  # Cast-iron slot lintel
            else:
                put_px(img, x, y, iron[0])

    # Wedge geometry: narrow 5px throat at stove wall (y=19) flaring radially to 13px curved front (y=24..25)
    drawer_mask = [[False] * w for _ in range(h)]
    ash_bed_mask = [[False] * w for _ in range(h)]
    front_plate_mask = [[False] * w for _ in range(h)]

    for y in range(18, 29):
        for x in range(4, 19):
            px, py = x + 0.5, y + 0.5
            # Front arc top curve of the pulled-out wedge faceplate
            u_front = (px - 11.5) / 6.3
            y_front_top = 23.7 + 1.05 * max(0.0, 1.0 - u_front * u_front)

            if 18.8 <= py <= y_front_top:
                t = max(0.0, (py - 18.8) / max(0.1, (24.2 - 18.8)))
                xl = 9.8 - 4.5 * t
                xr = 14.8 + 3.0 * t
                if xl <= px <= xr:
                    drawer_mask[y][x] = True
                    if xl + 1.6 <= px <= xr - 1.6 and py >= 19.4 and py <= y_front_top - 0.7:
                        ash_bed_mask[y][x] = True

            # Vertical front faceplate of the wedge drawer (3.2 px tall)
            if abs(u_front) <= 1.0 and y_front_top - 0.6 <= py <= y_front_top + 3.1:
                drawer_mask[y][x] = True
                front_plate_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not drawer_mask[y][x]:
                continue
            px, py = x + 0.5, y + 0.5

            if is_mask_border(drawer_mask, x, y, w, h):
                put_px(img, x, y, iron[0])
                continue

            if ash_bed_mask[y][x]:
                # Powdery grey ash mound inside the open wedge tray
                d_ash = math.hypot((px - 11.8) * 0.7, py - 22.0)
                if (x, y) == (11, 22):
                    col = orange[3]  # Tiny live cinder in the ash
                elif (x, y) == (13, 21):
                    col = red[3]
                elif d_ash < 1.5:
                    col = ash[5]
                elif d_ash < 2.6:
                    col = ash[4]
                elif px < 10.5:
                    col = ash[2]
                else:
                    col = ash[3]
                put_px(img, x, y, col)
            elif front_plate_mask[y][x]:
                u_front = (px - 11.5) / 6.3
                y_front_top = 23.7 + 1.05 * max(0.0, 1.0 - u_front * u_front)
                if py <= y_front_top + 0.45:
                    # Gleaming top bevel of the curved front drawer faceplate
                    col = iron[6] if px < 12.5 else iron[5]
                else:
                    col = iron[4] if px < 9.5 else (iron[3] if px < 14.0 else iron[2])
                put_px(img, x, y, col)
            else:
                # Flaring wedge side rails
                col = iron[5] if px < 11.5 else iron[4]
                put_px(img, x, y, col)

    # Drawer pull knob / loop protruding from center of the curved front faceplate
    for y in range(25, 29):
        for x in range(10, 14):
            if y in (25, 28) or x in (10, 13):
                put_px(img, x, y, iron[0])
    put_px(img, 11, 26, iron[6])
    put_px(img, 12, 26, iron[5])
    put_px(img, 11, 27, iron[4])
    put_px(img, 12, 27, iron[2])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-brass-counterpoise-stack (32x16)
# "Three thick brass scale weights lie stacked off-center, with broad wedge
#  slots cut from their rims and the lowest slot opening toward the viewer.."
# ---------------------------------------------------------------------------
def draw_brass_counterpoise_stack():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    brass = RAMPS["yellow"]
    warm = RAMPS["orange"]
    ink = RAMPS["ink"]
    pave = RAMPS["pavement"]

    def in_slotted_disc(u, v, slot_ang, half_wedge, keyhole_r):
        r2 = u * u + v * v
        if r2 > 1.0 or r2 < keyhole_r * keyhole_r:
            return False
        ang = math.atan2(v, u)
        d_ang = abs(((ang - slot_ang + math.pi) % (2.0 * math.pi)) - math.pi)
        if d_ang < half_wedge:
            return False
        return True

    # 1. Soft opaque contact shadow under the lowest weight & overhanging middle weight
    #    (notched open at the front mouth of the lowest weight's wedge slot!)
    for y in range(11, 16):
        for x in range(1, 30):
            px, py = x + 0.5, y + 0.5
            u1 = (px - 11.5) / 10.2
            v1 = (py - 12.2) / 3.2
            in_s1 = in_slotted_disc(u1, v1, math.pi / 2.0, 0.36, 0.14)
            d2 = ((px - 20.5) / 8.8) ** 2 + ((py - 12.6) / 2.6) ** 2
            if in_s1 or (px > 18.0 and d2 <= 1.0):
                core = (u1 * u1 + v1 * v1 < 0.72) or (d2 < 0.55)
                put_px(img, x, y, ink[0] if core else pave[0])

    # Helper to render one thick 3D slotted brass counterpoise disc
    def render_weight(cx, cy_top, rx, ry, thick, slot_ang, half_wedge, keyhole_r, upper_shadow_fn=None):
        all_mask = [[False] * w for _ in range(h)]
        top_mask = [[False] * w for _ in range(h)]
        hit_info = [[None] * w for _ in range(h)]

        steps = 16
        for y in range(h):
            for x in range(w):
                px, py = x + 0.5, y + 0.5
                u0 = (px - cx) / rx
                v0 = (py - cy_top) / ry
                if in_slotted_disc(u0, v0, slot_ang, half_wedge, keyhole_r):
                    all_mask[y][x] = True
                    top_mask[y][x] = True
                    hit_info[y][x] = ("top", u0, v0, 0.0)
                else:
                    for s in range(1, steps + 1):
                        dz = thick * (s / steps)
                        vz = (py - (cy_top + dz)) / ry
                        if in_slotted_disc(u0, vz, slot_ang, half_wedge, keyhole_r):
                            all_mask[y][x] = True
                            hit_info[y][x] = ("wall", u0, vz, dz)
                            break

        for y in range(h):
            for x in range(w):
                if not all_mask[y][x]:
                    continue
                px, py = x + 0.5, y + 0.5

                # Crisp 1px dark brass outline around the entire slotted weight silhouette
                if is_mask_border(all_mask, x, y, w, h):
                    put_px(img, x, y, brass[0])
                    continue

                kind, u, v, dz = hit_info[y][x]
                r = math.hypot(u, v)
                ang = math.atan2(v, u)

                if kind == "top":
                    # Check if pixel sits on the front/inner bevel crease stepping down to a vertical wall
                    front_bevel = (y + 1 < h) and all_mask[y + 1][x] and (not top_mask[y + 1][x])
                    left_bevel = (x + 1 < w) and all_mask[y][x + 1] and (not top_mask[y][x + 1])

                    # Cast shadow from the off-center weight stacked directly above
                    in_cast_shadow = upper_shadow_fn is not None and upper_shadow_fn(px, py)

                    if in_cast_shadow:
                        col = brass[1] if (u + v) > -0.1 else brass[2]
                    elif front_bevel:
                        # Bright specular rim highlight on top-left / front-left edge
                        col = brass[5] if u < 0.15 else (brass[4] if u < 0.65 else brass[3])
                    elif left_bevel and v > -0.3:
                        col = brass[4]
                    else:
                        # Machined recessed ring detail + top-left directional sheen on brass disc
                        top_lit = -0.62 * u - 0.58 * v
                        in_groove = 0.56 <= r <= 0.68
                        if in_groove:
                            top_lit -= 0.24
                        if top_lit > 0.42:
                            col = brass[5]
                        elif top_lit > 0.06:
                            col = brass[4]
                        elif top_lit > -0.32:
                            col = brass[3]
                        else:
                            col = brass[2]
                    put_px(img, x, y, col)

                else:
                    # Vertical cylindrical outer rim OR cut inner radial wall of the broad wedge slot!
                    signed_d = ((ang - slot_ang + math.pi) % (2.0 * math.pi)) - math.pi
                    d_ang = abs(signed_d)
                    if d_ang < half_wedge + 0.22 and r < 0.94:
                        # Flat radial cut wall inside the wedge slot!
                        if signed_d > 0:
                            n_ang = slot_ang + half_wedge - math.pi / 2.0
                        else:
                            n_ang = slot_ang - half_wedge + math.pi / 2.0
                        nx, ny = math.cos(n_ang), math.sin(n_ang)
                    elif r < keyhole_r + 0.16:
                        nx, ny = -u / max(0.01, r), -v / max(0.01, r)
                    else:
                        nx, ny = u / max(0.01, r), v / max(0.01, r)

                    # Dot product with top-left light vector (-0.78, -0.62)
                    wall_lit = -0.78 * nx - 0.42 * ny
                    if upper_shadow_fn is not None and upper_shadow_fn(px, py - dz):
                        wall_lit -= 0.35

                    if wall_lit > 0.45:
                        col = brass[4]
                    elif wall_lit > 0.08:
                        col = brass[3]
                    elif wall_lit > -0.30:
                        col = brass[2]
                    elif wall_lit > -0.62:
                        col = brass[1]
                    else:
                        col = warm[1] if dz > thick * 0.5 else brass[1]
                    put_px(img, x, y, col)

    # Shadow footprint testers for realistic occlusion between stacked off-center weights
    def shadow_from_w2(px, py):
        u = (px - 20.1) / 9.2
        v = (py - 8.9) / 2.8
        return in_slotted_disc(u, v, 0.38, 0.42, 0.22)

    def shadow_from_w3(px, py):
        u = (px - 14.9) / 8.2
        v = (py - 6.0) / 2.5
        return in_slotted_disc(u, v, 2.38, 0.44, 0.22)

    # Weight 1 (Lowest): anchored left-center, broad wedge slot opening straight toward viewer (pi/2)
    render_weight(
        cx=11.5, cy_top=8.8, rx=9.6, ry=2.8, thick=2.95,
        slot_ang=math.pi / 2.0, half_wedge=0.45, keyhole_r=0.22,
        upper_shadow_fn=shadow_from_w2,
    )

    # Dark throat shadow on the ground visible right through Weight 1's front-opening keyhole slot
    for y in range(10, 13):
        for x in range(10, 13):
            if img.getpixel((x, y))[3] == 0:
                put_px(img, x, y, ink[0])

    # Weight 2 (Middle): stacked off-center right, broad wedge slot opening front-right (~22 deg)
    render_weight(
        cx=19.8, cy_top=6.0, rx=8.8, ry=2.6, thick=2.85,
        slot_ang=0.38, half_wedge=0.44, keyhole_r=0.22,
        upper_shadow_fn=shadow_from_w3,
    )

    # Weight 3 (Top): stacked off-center left of Weight 2, broad wedge slot opening front-left (~136 deg)
    render_weight(
        cx=14.5, cy_top=3.1, rx=7.8, ry=2.35, thick=2.75,
        slot_ang=2.38, half_wedge=0.45, keyhole_r=0.22,
        upper_shadow_fn=None,
    )

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-brass-tub-rocker", (32, 32), draw_brass_tub_rocker()),
        ("fa-iron-spoked-stove", (32, 32), draw_iron_spoked_stove()),
        ("fa-brass-counterpoise-stack", (32, 16), draw_brass_counterpoise_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()