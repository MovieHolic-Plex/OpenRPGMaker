import math
import os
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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.img.putpixel((ix, iy), color)

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.img.getpixel((ix, iy))
        return (0, 0, 0, 0)

    def hspan(self, y, x0, x1, color):
        for x in range(int(x0), int(x1) + 1):
            self.px(x, y, color)

    def poly(self, pts, fill):
        self.draw.polygon(pts, fill=fill)

    def rect(self, x0, y0, x1, y1, fill):
        self.draw.rectangle([x0, y0, x1, y1], fill=fill)


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    x = u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0]
    y = u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1]
    return (x, y)


def stamp_ellipse_mask(mask, cx, cy, rx, ry, w, h):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    rx_safe = max(rx, 0.45)
    ry_safe = max(ry, 0.45)
    for iy in range(y0, y1 + 1):
        dy = (iy - cy) / ry_safe
        for ix in range(x0, x1 + 1):
            dx = (ix - cx) / rx_safe
            if dx * dx + dy * dy <= 1.05:
                mask.add((ix, iy))
    ix_c, iy_c = int(round(cx)), int(round(cy))
    if 0 <= ix_c < w and 0 <= iy_c < h:
        mask.add((ix_c, iy_c))


def is_border_4(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-wilds-root-plate (48x32)
# ---------------------------------------------------------------------------
def build_root_plate():
    w, h = 48, 32
    cv = SpriteCanvas(w, h)

    W = PAL["white"]
    INK = PAL["ink"]
    CED = PAL["cedar"]
    SOIL = PAL["soil"]
    FW = PAL["floorwood"]

    # 1. Opaque ground contact shadow under fallen trunk and upright root plate
    shadow_mask = set()
    for sx in range(24, 46):
        t = (sx - 24) / 21.0
        sy = 21.2 + 1.6 * t
        stamp_ellipse_mask(shadow_mask, sx, sy, 1.4, 1.3, w, h)
    for cx, cy, rx, ry in [
        (16, 28.0, 12.0, 2.3),
        (9, 27.2, 6.0, 2.2),
        (23, 27.0, 6.2, 2.2),
        (6, 25.5, 3.2, 1.6),
    ]:
        stamp_ellipse_mask(shadow_mask, cx, cy, rx, ry, w, h)

    for (x, y) in shadow_mask:
        if is_border_4(shadow_mask, x, y):
            cv.px(x, y, SOIL[0])
        else:
            cv.px(x, y, INK[0])

    # 2. Fallen white birch trunk resting behind the upright root fan (right side)
    trunk_mask = set()
    trunk_axis = {}
    for ix in range(19, 44):
        t = (ix - 19) / 24.0
        cy = 15.2 + 2.0 * t
        rad = 5.5 - 0.7 * t
        trunk_axis[ix] = (cy, rad)
        y_top = int(round(cy - rad))
        y_bot = int(round(cy + rad))
        for iy in range(y_top, y_bot + 1):
            if 0 <= iy < h:
                trunk_mask.add((ix, iy))

    # Jagged snapped wood splinters on the far right end (x = 42..46)
    splinter_spans = {
        13: (42, 44),
        14: (42, 45),
        15: (41, 43),
        16: (42, 46),
        17: (42, 46),
        18: (41, 44),
        19: (42, 45),
        20: (41, 44),
        21: (41, 43),
    }
    wood_end_mask = set()
    for sy, (x0, x1) in splinter_spans.items():
        for sx in range(x0, x1 + 1):
            wood_end_mask.add((sx, sy))
            if sx <= 43:
                trunk_mask.add((sx, sy))

    # Render birch bark cylinder in 3/4 top-down view
    for (x, y) in trunk_mask:
        if (x, y) in wood_end_mask and x >= 42:
            continue
        cy, rad = trunk_axis.get(x, (17.2, 4.8))
        u = (y - cy) / max(rad, 1.0)
        is_edge = (
            (x - 1, y) not in trunk_mask
            or (x, y - 1) not in trunk_mask
            or (x, y + 1) not in trunk_mask
        )
        if is_edge:
            col = W[0]
        else:
            if u < -0.58:
                idx = 5
            elif u < -0.18:
                idx = 6  # clear top-left lit top plane
            elif u < 0.14:
                idx = 5
            elif u < 0.42:
                idx = 4
            elif u < 0.68:
                idx = 3
            else:
                idx = 1
            # Cast shadow from the upright root fan onto the birch trunk behind it
            shadow_line = 29 + (1 if u > 0.1 else 0) + (1 if u > 0.5 else 0)
            if x <= shadow_line:
                idx = max(1, idx - 3)
            elif x == shadow_line + 1:
                idx = max(2, idx - 1)
            col = W[idx]
        cv.px(x, y, col)

    # Render broken splintered wood cross-section at far-right end
    for (x, y) in wood_end_mask:
        if x < 42 and (x + 1, y) in wood_end_mask:
            continue
        out_right = (x + 1, y) not in wood_end_mask
        out_top = (x, y - 1) not in wood_end_mask and (x, y - 1) not in trunk_mask
        out_bot = (x, y + 1) not in wood_end_mask and (x, y + 1) not in trunk_mask
        if out_right or out_top or out_bot:
            cv.px(x, y, CED[0])
        else:
            if y <= 15:
                cv.px(x, y, CED[6] if x == 43 else CED[5])
            elif y <= 18:
                cv.px(x, y, CED[5] if (x + y) % 2 == 0 else CED[3])
            else:
                cv.px(x, y, CED[2] if y >= 20 else CED[3])

    # Characteristic dark birch lenticels and triangular branch scar
    lenticels = [
        (31, 13, INK[1]), (32, 13, INK[1]),
        (30, 17, INK[0]), (31, 17, INK[0]), (32, 17, W[0]),
        (35, 14, W[6]),
        (35, 15, INK[1]),
        (34, 16, INK[0]), (35, 16, INK[0]), (36, 16, INK[1]),
        (35, 17, W[0]),
        (38, 13, INK[1]), (39, 13, W[0]),
        (37, 19, INK[0]), (38, 19, INK[0]), (39, 19, INK[1]),
        (40, 16, INK[1]), (41, 16, W[0]),
        (33, 20, INK[0]), (34, 20, INK[1]),
    ]
    for lx, ly, lcol in lenticels:
        if (lx, ly) in trunk_mask:
            cv.px(lx, ly, lcol)

    # 3. Core earthen plate backing behind the root forks
    earth_plate = set()
    plate_blobs = [
        (16, 15, 8.5, 9.5),
        (12, 10, 5.0, 4.5),
        (19, 9, 5.2, 4.2),
        (9, 15, 4.5, 5.0),
        (23, 15, 4.8, 5.2),
        (11, 21, 5.0, 4.5),
        (19, 22, 5.2, 4.5),
        (15, 6, 4.5, 2.5),
    ]
    for cx, cy, rx, ry in plate_blobs:
        stamp_ellipse_mask(earth_plate, cx, cy, rx, ry, w, h)

    for (x, y) in earth_plate:
        if is_border_4(earth_plate, x, y):
            cv.px(x, y, SOIL[0])
        else:
            # Top rim of earthen plate catches 3/4 top-left light
            if (x, y - 1) not in earth_plate or (x, y - 2) not in earth_plate:
                cv.px(x, y, SOIL[4] if x < 17 and (x + y) % 3 == 0 else SOIL[3])
            elif y < 11 and x < 20:
                cv.px(x, y, SOIL[2] if (x + y) % 2 == 0 else SOIL[3])
            elif (x * 5 + y * 3) % 7 == 0:
                cv.px(x, y, SOIL[0])
            else:
                cv.px(x, y, SOIL[1] if y > 16 or x > 19 else SOIL[2])

    # Helper to render a batch of gnarled 3D ochre roots
    def render_root_group(branches):
        group_mask = set()
        spine_samples = []
        for p0, p1, p2, r0, r1 in branches:
            steps = 36
            for i in range(steps + 1):
                t = i / float(steps)
                cx, cy = quad_bezier(p0, p1, p2, t)
                rad = r0 * (1.0 - t) + r1 * t
                stamp_ellipse_mask(group_mask, cx, cy, rad, rad, w, h)
                spine_samples.append((cx, cy, max(rad, 0.8)))

        for (x, y) in group_mask:
            if is_border_4(group_mask, x, y):
                cv.px(x, y, FW[0])
            else:
                best_d2 = 1e9
                nx, ny, nrad = 0.0, 0.0, 1.0
                for sx, sy, srad in spine_samples:
                    d2 = (x - sx) ** 2 + (y - sy) ** 2
                    if d2 < best_d2:
                        best_d2 = d2
                        nx = (x - sx) / srad
                        ny = (y - sy) / srad
                        nrad = srad
                # Top-left directional lighting across cylindrical root thickness
                lit = -0.52 * nx - 0.85 * ny
                if y < 9:
                    lit += 0.16
                if x > 23:
                    lit -= 0.12
                if lit > 0.42:
                    col = FW[5]
                elif lit > 0.10:
                    col = FW[4]
                elif lit > -0.25:
                    col = FW[3]
                elif lit > -0.55:
                    col = FW[2]
                else:
                    col = FW[1]
                cv.px(x, y, col)

    # 3B. Secondary outer rootlets forming feathery fan tips
    outer_rootlets = [
        ((10, 6), (8, 3), (6, 2), 1.3, 0.7),
        ((15, 5), (14, 2), (13, 1), 1.3, 0.7),
        ((20, 5), (21, 2), (22, 1), 1.3, 0.7),
        ((24, 8), (26, 6), (28, 4), 1.3, 0.7),
        ((6, 11), (3, 10), (1, 9), 1.3, 0.7),
        ((5, 18), (3, 19), (1, 19), 1.3, 0.7),
        ((7, 23), (5, 25), (3, 26), 1.3, 0.7),
        ((26, 14), (29, 13), (31, 13), 1.3, 0.7),
        ((26, 21), (29, 22), (31, 23), 1.2, 0.7),
    ]
    render_root_group(outer_rootlets)

    # 3C. Primary forked ochre roots (Pass 1: Upper & Right fan overlapping trunk)
    roots_pass_1 = [
        ((18, 15), (15, 9), (10, 2), 2.3, 1.1),
        ((15, 9), (17, 5), (18, 1), 1.8, 1.0),
        ((19, 14), (23, 9), (26, 3), 2.2, 1.1),
        ((23, 9), (26, 9), (29, 8), 1.7, 1.0),
        ((20, 16), (25, 15), (30, 17), 2.2, 1.1),
        ((25, 15), (27, 19), (28, 23), 1.8, 1.0),
    ]
    render_root_group(roots_pass_1)

    # Pass 2: Left, Bottom fan & Central gnarled buttress hub
    roots_pass_2 = [
        ((16, 15), (18, 16), (20, 17), 2.9, 2.6),
        ((16, 14), (10, 10), (4, 5), 2.4, 1.1),
        ((10, 10), (6, 11), (2, 12), 1.8, 1.0),
        ((15, 16), (9, 16), (2, 15), 2.4, 1.1),
        ((9, 16), (6, 19), (3, 22), 1.8, 1.0),
        ((16, 18), (11, 22), (6, 28), 2.3, 1.1),
        ((11, 22), (12, 26), (12, 29), 1.8, 1.0),
        ((19, 19), (19, 24), (17, 29), 2.3, 1.1),
        ((19, 24), (22, 26), (25, 28), 1.8, 1.0),
    ]
    render_root_group(roots_pass_2)

    # 3D. Dark soil clods wedged snugly inside the root forks (with 3/4 top planes)
    def draw_wedged_clod(blobs):
        cmask = set()
        min_y = h
        for cx, cy, rx, ry in blobs:
            stamp_ellipse_mask(cmask, cx, cy, rx, ry, w, h)
            min_y = min(min_y, int(cy - ry))
        for (x, y) in cmask:
            if is_border_4(cmask, x, y):
                cv.px(x, y, SOIL[0])
            else:
                # Clear 3/4 top plane on upper 35% of each wedged clod
                if (x, y - 1) in cmask and (x, y - 2) not in cmask:
                    cv.px(x, y, SOIL[4] if (x + y) % 3 == 0 else SOIL[3])
                elif y <= min_y + 2:
                    cv.px(x, y, SOIL[3])
                elif (x * 3 + y * 5) % 6 == 0:
                    cv.px(x, y, SOIL[0])
                else:
                    cv.px(x, y, SOIL[1] if y > min_y + 3 else SOIL[2])

    clods = [
        [(14.2, 5.2, 2.3, 2.0), (15.5, 5.8, 1.8, 1.7)],       # Top fork clod
        [(25.5, 6.8, 2.1, 1.8), (24.4, 7.3, 1.6, 1.5)],       # Upper-right fork clod
        [(6.3, 8.8, 2.4, 2.0), (7.6, 9.4, 1.8, 1.7)],         # Upper-left fork clod
        [(12.2, 12.2, 2.3, 2.1), (13.4, 12.8, 1.8, 1.8)],     # Inner-left crotch clod
        [(5.8, 18.2, 2.5, 2.1), (7.2, 17.8, 1.9, 1.8)],       # Mid-left fork clod
        [(9.4, 25.4, 2.5, 2.1), (10.6, 26.0, 1.9, 1.7)],      # Lower-left fork clod
        [(20.8, 26.2, 2.6, 2.0), (22.2, 26.5, 1.9, 1.6)],     # Bottom-right fork clod
        [(26.6, 18.5, 2.2, 2.1), (25.4, 19.2, 1.8, 1.7)],     # Right fork clod
    ]
    for clod_blobs in clods:
        draw_wedged_clod(clod_blobs)

    # 3E. Interlocking foreground root tendrils clamping over the wedged clods
    clasping_tendrils = [
        ((16, 11), (13, 12), (10, 13), 1.35, 0.85),
        ((10, 16), (7, 17), (4, 19), 1.35, 0.85),
        ((12, 22), (10, 24), (8, 27), 1.35, 0.85),
        ((21, 15), (24, 16), (27, 17), 1.35, 0.85),
    ]
    render_root_group(clasping_tendrils)

    return cv.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-wilds-agave (32x32)
# ---------------------------------------------------------------------------
def build_agave():
    w, h = 32, 32
    cv = SpriteCanvas(w, h)

    G = PAL["glass"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # 1. Soft opaque ground contact shadow beneath the low agave star
    shadow_mask = set()
    stamp_ellipse_mask(shadow_mask, 15.5, 20.5, 11.5, 6.8, w, h)
    shadow_tips = [
        (3.5, 13.0, 2.5, 1.3),
        (27.5, 13.0, 2.5, 1.3),
        (2.8, 20.0, 2.4, 1.4),
        (28.2, 20.0, 2.4, 1.4),
        (4.0, 24.8, 2.6, 1.5),
        (27.0, 24.8, 2.6, 1.5),
        (8.0, 28.8, 3.2, 1.6),
        (23.0, 28.8, 3.2, 1.6),
    ]
    for cx, cy, rx, ry in shadow_tips:
        stamp_ellipse_mask(shadow_mask, cx, cy, rx, ry, w, h)

    for (x, y) in shadow_mask:
        if is_border_4(shadow_mask, x, y):
            cv.px(x, y, PAV[0])
        else:
            cv.px(x, y, INK[0])

    # Helper for thick 3D succulent blue agave leaves
    def draw_agave_leaf(p0, p1, p2, w_max, keel_drop, y_squash=0.88, broad_curl=False, shade_shift=0):
        top_mask = set()
        full_mask = set()
        spine = []
        steps = 56
        for i in range(steps + 1):
            t = i / float(steps)
            cx, cy = quad_bezier(p0, p1, p2, t)
            if t < 0.88:
                env = math.sin(math.pi * (0.22 + 0.68 * (t / 0.88)))
                rad = max(1.22, w_max * env)
            else:
                u = (t - 0.88) / 0.12
                rad = 1.22 * (1.0 - u)
            ry = max(0.55, rad * y_squash) if t >= 0.88 else max(1.18, rad * y_squash)
            stamp_ellipse_mask(top_mask, cx, cy, rad, ry, w, h)
            spine.append((cx, cy, max(rad, 0.8), t))

            # Add thick fleshy 3/4 underside keel below the upper leaf blade
            k_amt = keel_drop * math.sin(math.pi * min(1.0, t * 1.05))
            if k_amt >= 0.45 and t < 0.92:
                max_dy = int(math.ceil(k_amt))
                for dy in range(1, max_dy + 1):
                    frac = min(1.0, k_amt / float(dy))
                    stamp_ellipse_mask(full_mask, cx, cy + dy * 0.85, rad * 0.92 * frac, ry * 0.85, w, h)

        full_mask |= top_mask

        for (x, y) in full_mask:
            # Nearest spine sample
            best_d2 = 1e9
            sx_b, sy_b, srad_b, st_b = 15.5, 17.5, 1.5, 0.5
            for sx, sy, srad, st in spine:
                d2 = (x - sx) ** 2 + (y - sy) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    sx_b, sy_b, srad_b, st_b = sx, sy, srad, st

            # 1px ramp[0] dark outline around each material silhouette
            if is_border_4(full_mask, x, y):
                cv.px(x, y, G[0])
                continue

            # Fleshy 3D lower keel / underside face
            if (x, y) not in top_mask:
                keel_col = G[2] if (x < 16 and (x, y - 1) in top_mask) else G[1]
                cv.px(x, y, keel_col)
                continue

            # Upper blade margin detection (pale leaf edges)
            dist = math.sqrt(best_d2)
            near_outer_edge = (
                is_border_4(top_mask, x, y)
                or dist >= srad_b * 0.62
            )

            if broad_curl:
                # Broad curling front leaves: bold pale edges + arched roll highlight + deep channel
                very_edge = is_border_4(top_mask, x, y) or dist >= srad_b * 0.72
                inner_rim = dist >= srad_b * 0.46
                if st_b > 0.82:
                    # Downward-curled foreshortened tip
                    col = G[5] if x <= sx_b else G[3]
                elif very_edge:
                    col = G[6] if (x <= sx_b + 1 or st_b < 0.68) else G[5]
                elif inner_rim:
                    col = G[5] if st_b < 0.75 else G[4]
                else:
                    # Concave inner trough rolling over the forward bend (st ~ 0.48..0.68)
                    if 0.46 <= st_b <= 0.70:
                        col = G[5] if x < sx_b else G[4]
                    elif st_b < 0.24:
                        col = G[2]
                    else:
                        col = G[3] if x <= sx_b else G[2]
                cv.px(x, y, col)
            else:
                # Low radial ground-star agave leaves
                top_lit_rim = (x, y - 1) not in top_mask or (x - 1, y) not in top_mask
                if near_outer_edge and top_lit_rim:
                    idx = 6 if (shade_shift >= 0 and st_b < 0.72) else 5
                elif near_outer_edge:
                    idx = 5 + shade_shift
                else:
                    # Concave trough in middle of leaf
                    idx = (3 if dist < srad_b * 0.35 else 4) + shade_shift
                    if st_b < 0.22:
                        idx -= 1
                idx = max(1, min(6, idx))
                cv.px(x, y, G[idx])

    # 2. Low star of thick blue agave leaves on the ground (back-to-front)
    # Upper-back V leaves framing the upright central spear
    draw_agave_leaf((14.2, 15.5), (10.0, 9.8), (6.0, 5.0), w_max=2.3, keel_drop=1.1, y_squash=0.88, shade_shift=0)
    draw_agave_leaf((16.8, 15.5), (21.0, 9.8), (25.0, 5.0), w_max=2.3, keel_drop=1.1, y_squash=0.88, shade_shift=-1)

    # Upper-side star leaves
    draw_agave_leaf((13.5, 16.2), (7.5, 13.0), (2.0, 11.2), w_max=2.5, keel_drop=1.5, y_squash=0.82, shade_shift=0)
    draw_agave_leaf((17.5, 16.2), (23.5, 13.0), (29.0, 11.2), w_max=2.5, keel_drop=1.5, y_squash=0.82, shade_shift=-1)

    # Horizontal ground-hugging star leaves
    draw_agave_leaf((13.0, 17.5), (6.5, 17.2), (1.2, 18.8), w_max=2.7, keel_drop=1.8, y_squash=0.80, shade_shift=0)
    draw_agave_leaf((18.0, 17.5), (24.5, 17.2), (29.8, 18.8), w_max=2.7, keel_drop=1.8, y_squash=0.80, shade_shift=-1)

    # Lower-diagonal spreading star leaves
    draw_agave_leaf((13.2, 18.2), (7.2, 21.0), (2.5, 24.0), w_max=2.5, keel_drop=1.8, y_squash=0.84, shade_shift=0)
    draw_agave_leaf((17.8, 18.2), (23.8, 21.0), (28.5, 24.0), w_max=2.5, keel_drop=1.8, y_squash=0.84, shade_shift=-1)

    # 3. Tight upright central spear rising vertically from the rosette heart
    spear_spans = {
        2: (15, 15),
        3: (15, 16),
        4: (14, 16),
        5: (14, 17),
        6: (14, 17),
        7: (13, 17),
        8: (13, 18),
        9: (13, 18),
        10: (13, 18),
        11: (12, 18),
        12: (12, 18),
        13: (12, 19),
        14: (12, 19),
        15: (12, 19),
        16: (12, 19),
        17: (12, 19),
        18: (13, 18),
    }
    for sy, (x0, x1) in spear_spans.items():
        if sy == 2:
            cv.px(15, 2, G[0])
            continue
        if sy == 3:
            cv.px(14, 3, G[0])
            cv.px(15, 3, G[6])
            cv.px(16, 3, G[0])
            continue
        for sx in range(x0, x1 + 1):
            if sx == x0 or sx == x1:
                cv.px(sx, sy, G[0])
            elif sx == x0 + 1:
                cv.px(sx, sy, G[6] if sy <= 14 else G[5])
            elif sx == x1 - 1:
                cv.px(sx, sy, G[1] if sy >= 9 else G[2])
            else:
                # Tightly furled diagonal wrap seam across the upright spear
                seam_x = 15 + ((sy - 7) // 4)
                if sx == seam_x and sy >= 7:
                    cv.px(sx, sy, G[2])
                elif sx < seam_x:
                    cv.px(sx, sy, G[5] if sy <= 12 else G[4])
                else:
                    cv.px(sx, sy, G[3])

    # Short cupped heart bract clasping the base of the spear
    for sy in range(17, 23):
        half = 3 if sy <= 20 else 2
        x0, x1 = 15 - half, 16 + half
        for sx in range(x0, x1 + 1):
            if sx == x0 or sx == x1 or sy == 22:
                cv.px(sx, sy, G[0])
            elif sy == 17:
                cv.px(sx, sy, G[6] if sx <= 16 else G[5])
            elif sx == x0 + 1:
                cv.px(sx, sy, G[5])
            elif sx == x1 - 1:
                cv.px(sx, sy, G[1])
            else:
                cv.px(sx, sy, G[3] if sy <= 19 else G[2])

    # 4. Two broad pale-edged front leaves curling toward the viewer
    draw_agave_leaf(
        (13.8, 17.8), (8.2, 21.8), (7.8, 28.8),
        w_max=3.85, keel_drop=2.2, y_squash=0.92, broad_curl=True
    )
    draw_agave_leaf(
        (17.2, 17.8), (22.8, 21.8), (23.2, 28.8),
        w_max=3.85, keel_drop=2.2, y_squash=0.92, broad_curl=True
    )

    # Crisp 1px pale marginal teeth accents on the broad front curling leaves
    teeth = [
        (5, 21, G[6]), (4, 24, G[6]), (11, 25, G[5]),
        (26, 21, G[5]), (27, 24, G[5]), (20, 25, G[6]),
    ]
    for tx, ty, tcol in teeth:
        if cv.get(tx, ty)[3] == 255:
            cv.px(tx, ty, tcol)

    return cv.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-wilds-cushion-moss (16x16)
# ---------------------------------------------------------------------------
def build_cushion_moss():
    w, h = 16, 16
    cv = SpriteCanvas(w, h)

    FOL = PAL["foliage"]
    KURO = PAL["kuro"]
    INK = PAL["ink"]

    # Hand-tuned 16x16 pixel map for maximum 1x readability:
    # Thick lime-green moss cushion crown (rows 1..7) + ragged lower fringe (rows 7..9)
    # overhanging an exposed craggy dark granite front face (rows 8..14) + contact shadow.
    cmap = {
        "o": FOL[0],   # moss darkest outline (#0e2024)
        "d": FOL[1],   # moss deep fringe crevice (#163428)
        "c": FOL[2],   # moss dark cushion cleft (#204c2c)
        "m": FOL[3],   # moss lower shade (#2f6a36)
        "g": FOL[4],   # moss mid vibrant green (#4b8c3c)
        "l": FOL[5],   # moss bright lime-green (#73b83e)
        "h": FOL[6],   # moss top-left pale lime highlight (#a4d468)
        "K": KURO[0],  # granite darkest outline (#14121f)
        "1": KURO[1],  # granite overhang & deep shadow (#201e30)
        "2": KURO[2],  # granite dark face (#2f2e42)
        "3": KURO[3],  # granite mid facet (#414257)
        "4": KURO[4],  # granite lit facet (#575a6c)
        "5": KURO[5],  # granite crystal highlight (#727685)
        "s": INK[0],   # soft opaque ground contact shadow (#1a1226)
    }

    grid = [
        "................",
        "....oooooooo....",
        "..oolhhhhllgoo..",
        ".olhhhlchhllggo.",
        ".olhhlglghhllgo.",
        ".olllggcgllllmo.",
        ".olggmcooglgmmo.",
        ".odgmmo11ogmmdo.",
        ".K1oo144311oo1K.",
        ".K311454331121K.",
        ".K334443321232K.",
        ".K233433221221K.",
        ".K123332211211K.",
        "..K1122211111Ks.",
        "..sKKKKKKKKKKss.",
        "....sssssssss...",
    ]

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != ".":
                cv.px(x, y, cmap[ch])

    return cv.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wilds-root-plate", 48, 32, build_root_plate()),
        ("fa-wilds-agave", 32, 32, build_agave()),
        ("fa-wilds-cushion-moss", 16, 16, build_cushion_moss()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()