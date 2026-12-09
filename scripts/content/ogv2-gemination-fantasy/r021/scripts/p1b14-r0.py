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


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def c(ramp_name, idx):
    return hex_to_rgba(PALETTE[ramp_name][idx])


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        x = int(x)
        y = int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.px(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.px(x, y, color)

    def line(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts, fill=None, outline=None):
        ipts = [(int(x), int(y)) for x, y in pts]
        if fill is not None:
            self.draw.polygon(ipts, fill=fill)
        if outline is not None:
            n = len(ipts)
            for i in range(n):
                x0, y0 = ipts[i]
                x1, y1 = ipts[(i + 1) % n]
                self.line(x0, y0, x1, y1, outline)

    def ellipse(self, cx, cy, rx, ry, fill, outline=None):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        filled = set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / float(rx) if rx > 0 else 0.0
                ny = (y - cy) / float(ry) if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, fill)
                    filled.add((x, y))
        if outline is not None:
            for x, y in filled:
                if (
                    (x - 1, y) not in filled
                    or (x + 1, y) not in filled
                    or (x, y - 1) not in filled
                    or (x, y + 1) not in filled
                ):
                    self.px(x, y, outline)

    def outline_mask(self, region_pts, outline_color):
        for x, y in list(region_pts):
            if self.get(x, y)[3] == 0:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < self.w and 0 <= ny < self.h) or self.get(nx, ny)[3] == 0:
                    self.px(x, y, outline_color)
                    break


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def draw_buttress_root_fan():
    cv = SpriteCanvas(48, 32)

    # 1. Ground contact shadow (opaque dark earth/wood ramp shades)
    cv.ellipse(18, 28, 14.5, 2.8, c("soil", 0))
    cv.ellipse(35, 24, 9.5, 2.6, c("soil", 0))
    cv.ellipse(18, 28, 12.5, 2.0, c("darkwood", 0))
    cv.ellipse(35, 24, 7.5, 1.8, c("darkwood", 0))

    # 2. Short trunk stub on the right in 3/4 top-down view (x=27..45, y=11..24)
    # Main trunk body
    stub_top_poly = [(27, 12), (41, 12), (43, 16), (28, 17)]
    stub_front_poly = [(28, 17), (43, 16), (42, 23), (27, 24)]
    cv.poly(stub_top_poly, fill=c("floorwood", 4))
    cv.poly(stub_front_poly, fill=c("floorwood", 2))

    # Top plane lighting & bark ridges (35-40% of stub height)
    cv.hline(28, 41, 12, c("floorwood", 0))
    cv.hline(28, 40, 13, c("floorwood", 5))
    cv.hline(30, 38, 13, c("yellow", 3))
    cv.hline(28, 41, 14, c("floorwood", 4))
    cv.hline(32, 36, 14, c("floorwood", 5))
    cv.hline(28, 42, 15, c("floorwood", 3))
    cv.hline(34, 40, 15, c("floorwood", 4))
    cv.hline(28, 42, 16, c("floorwood", 3))

    # Shaded front face of stub with longitudinal bark crevices
    cv.hline(28, 41, 17, c("floorwood", 2))
    cv.hline(30, 35, 17, c("floorwood", 3))
    cv.hline(28, 41, 18, c("floorwood", 2))
    cv.hline(33, 39, 18, c("floorwood", 1))
    cv.hline(28, 41, 19, c("floorwood", 1))
    cv.hline(29, 34, 19, c("floorwood", 2))
    cv.hline(28, 41, 20, c("floorwood", 1))
    cv.hline(35, 40, 20, c("wood", 2))
    cv.hline(28, 41, 21, c("wood", 2))
    cv.hline(28, 41, 22, c("floorwood", 0))
    cv.hline(27, 41, 23, c("wood", 0))

    # Buttress flares sweeping from upright root plate onto the short trunk stub
    cv.poly([(27, 9), (32, 11), (36, 14), (30, 15), (27, 13)], fill=c("floorwood", 4))
    cv.line(28, 9, 35, 13, c("yellow", 3))
    cv.line(28, 8, 33, 11, c("floorwood", 0))
    cv.line(30, 15, 36, 14, c("floorwood", 2))

    cv.poly([(27, 18), (33, 19), (37, 22), (31, 23), (27, 22)], fill=c("floorwood", 2))
    cv.line(28, 18, 35, 21, c("floorwood", 4))
    cv.line(28, 19, 36, 22, c("floorwood", 3))
    cv.line(28, 23, 37, 23, c("wood", 0))

    # Snapped/splintered cross-section end of trunk stub on far right (x=40..45, y=13..22)
    cv.poly(
        [(41, 12), (43, 13), (45, 15), (44, 17), (45, 19), (43, 22), (41, 23), (40, 18)],
        fill=c("cream", 3),
        outline=c("floorwood", 0),
    )
    cv.vline(41, 14, 21, c("floorwood", 4))
    cv.vline(42, 14, 21, c("cream", 4))
    cv.vline(43, 15, 20, c("yellow", 3))
    cv.px(42, 17, c("floorwood", 3))
    cv.px(42, 18, c("floorwood", 1))
    cv.px(44, 15, c("cream", 5))
    cv.px(44, 19, c("cream", 4))

    # 3. Uprooted ocher root plate standing on edge (x=2..31, y=1..28)
    # Thick 3D wooden backing disk & upper rim shelf
    plate_core = [
        (5, 19), (5, 12), (8, 6), (13, 3), (18, 3),
        (24, 4), (28, 8), (30, 14), (29, 23), (24, 27), (10, 27), (6, 24),
    ]
    cv.poly(plate_core, fill=c("floorwood", 3), outline=c("floorwood", 0))

    # Upper 3/4 top rim shelf of the root plate (catches top-left sunlight)
    rim_top = [
        (6, 15), (7, 9), (11, 5), (17, 4), (23, 5),
        (27, 8), (29, 13), (27, 15), (23, 11), (17, 9), (11, 10), (8, 15),
    ]
    cv.poly(rim_top, fill=c("yellow", 3))
    cv.line(9, 7, 16, 5, c("yellow", 4))
    cv.line(17, 5, 23, 6, c("floorwood", 5))

    # Seven blunt ocher roots flaring radially around the upper rim
    # Each tuple: (top_plane_pts, front_side_pts, blunt_tip_pts, highlight_pts)
    blunt_roots = [
        # R1: Low-left lateral blunt root
        (
            [(2, 17), (6, 16), (8, 18), (3, 19)],
            [(2, 19), (8, 18), (8, 20), (3, 21)],
            [(2, 17), (3, 18), (3, 20), (2, 19)],
            [(3, 17), (5, 17)],
        ),
        # R2: Mid-left blunt root
        (
            [(3, 11), (7, 10), (9, 12), (4, 13)],
            [(3, 13), (9, 12), (9, 14), (4, 15)],
            [(3, 11), (4, 12), (4, 14), (3, 13)],
            [(4, 11), (6, 11)],
        ),
        # R3: Upper-left blunt root
        (
            [(6, 5), (9, 5), (12, 8), (8, 9)],
            [(6, 7), (8, 9), (11, 10), (7, 9)],
            [(6, 5), (8, 5), (7, 7), (6, 7)],
            [(7, 6), (8, 6), (9, 7)],
        ),
        # R4: Crown-left blunt root
        (
            [(11, 2), (15, 2), (16, 6), (12, 7)],
            [(12, 6), (16, 6), (16, 9), (12, 9)],
            [(11, 2), (15, 2), (15, 3), (11, 3)],
            [(12, 3), (13, 3), (13, 4), (14, 4)],
        ),
        # R5: Crown-center broad blunt root
        (
            [(17, 1), (22, 1), (22, 5), (17, 5)],
            [(17, 5), (22, 5), (22, 9), (17, 9)],
            [(17, 1), (22, 1), (22, 2), (17, 2)],
            [(18, 2), (19, 2), (20, 2), (18, 3), (19, 3)],
        ),
        # R6: Upper-right blunt root
        (
            [(23, 3), (27, 4), (27, 7), (23, 7)],
            [(23, 7), (27, 7), (26, 10), (23, 9)],
            [(25, 3), (27, 4), (27, 5), (25, 4)],
            [(24, 4), (25, 5)],
        ),
        # R7: Mid-right blunt root above trunk collar
        (
            [(27, 7), (31, 8), (31, 10), (27, 10)],
            [(27, 10), (31, 10), (30, 12), (27, 12)],
            [(30, 8), (31, 8), (31, 11), (30, 11)],
            [(28, 8), (29, 8)],
        ),
    ]

    for idx, (t_pts, f_pts, tip_pts, hi_pts) in enumerate(blunt_roots):
        top_col = c("yellow", 3) if idx <= 4 else c("floorwood", 4)
        side_col = c("floorwood", 3) if idx <= 3 else c("floorwood", 2)
        cv.poly(f_pts, fill=side_col, outline=c("floorwood", 0))
        cv.poly(t_pts, fill=top_col, outline=c("yellow", 0) if idx <= 4 else c("floorwood", 0))
        cv.poly(tip_pts, fill=c("yellow", 2))
        # Re-stroke outer boundary cleanly in dark wood/ocher outline
        for x, y in tip_pts:
            if x <= 3 or y <= 1 or x >= 31:
                cv.px(x, y, c("floorwood", 0))
        for hx, hy in hi_pts:
            cv.px(hx, hy, c("yellow", 4) if idx != 4 else c("yellow", 5))

    # Extra bright specular touch on top-left crown roots
    cv.px(13, 3, c("yellow", 5))
    cv.px(18, 2, c("yellow", 5))
    cv.px(7, 6, c("yellow", 4))

    # Inner ocher root ribs descending from upper rim before earth overlaps
    cv.poly([(7, 13), (10, 11), (10, 23), (7, 23)], fill=c("floorwood", 3))
    cv.vline(8, 12, 22, c("floorwood", 4))
    cv.vline(7, 14, 23, c("floorwood", 0))

    cv.poly([(25, 11), (29, 12), (29, 24), (25, 24)], fill=c("floorwood", 2))
    cv.vline(26, 11, 22, c("floorwood", 3))
    cv.vline(28, 13, 23, c("floorwood", 1))

    # 4. Dark earth packed across the front of the root plate & spilled front apron
    earth_front = [
        (9, 12), (13, 9), (19, 9), (25, 11), (27, 17),
        (29, 25), (25, 28), (16, 29), (8, 28), (6, 24), (8, 17),
    ]
    cv.poly(earth_front, fill=c("darkwood", 2), outline=c("darkwood", 0))

    # Deep undercut crevice shadow right beneath the overhanging upper ocher root rim
    cv.line(10, 11, 14, 9, c("darkwood", 0))
    cv.line(15, 9, 21, 10, c("darkwood", 0))
    cv.line(22, 10, 25, 12, c("darkwood", 1))
    cv.hline(11, 22, 10, c("darkwood", 1))

    # Sculpted 3D clods of packed dark earth (top-left lit soil[2..3]/darkwood[4], shaded crevices darkwood[0..1])
    clods = [
        (12, 14, 2.8, 2.0),
        (18, 13, 3.2, 2.2),
        (23, 15, 2.6, 2.2),
        (11, 19, 3.0, 2.4),
        (17, 18, 3.4, 2.5),
        (23, 20, 2.9, 2.3),
        (10, 24, 3.5, 2.2),
        (17, 24, 4.0, 2.5),
        (24, 25, 3.6, 2.2),
    ]
    for cx, cy, rx, ry in clods:
        cv.ellipse(cx, cy + 1, rx, ry, c("darkwood", 1))
        cv.ellipse(cx, cy, rx - 0.3, ry - 0.3, c("soil", 1))
        cv.ellipse(cx - 0.6, cy - 0.5, rx * 0.55, ry * 0.5, c("soil", 2))
        cv.px(int(cx - rx * 0.35), int(cy - ry * 0.35), c("soil", 3))

    # Dark crevice fissures between packed earth clods
    cv.line(10, 16, 15, 15, c("darkwood", 0))
    cv.line(15, 15, 20, 16, c("darkwood", 1))
    cv.line(13, 21, 21, 21, c("darkwood", 0))
    cv.line(20, 17, 25, 18, c("darkwood", 0))
    cv.line(9, 26, 26, 27, c("darkwood", 1))
    cv.hline(8, 26, 28, c("darkwood", 0))

    # Gnarled ocher root tendons gripping into and through the packed earth
    # Top-center hanging root finger
    cv.line(15, 8, 15, 14, c("floorwood", 4))
    cv.line(16, 8, 16, 15, c("floorwood", 2))
    cv.px(15, 15, c("floorwood", 3))
    # Left root claw gripping front dirt
    cv.line(8, 15, 11, 18, c("floorwood", 4))
    cv.line(8, 16, 11, 19, c("floorwood", 2))
    # Right root tendon weaving down toward trunk base
    cv.line(25, 12, 23, 17, c("floorwood", 3))
    cv.line(26, 13, 24, 17, c("floorwood", 1))
    # Fine torn rootlets poking from packed dirt
    for rx, ry, col in [
        (11, 13, c("floorwood", 4)),
        (12, 13, c("floorwood", 3)),
        (20, 12, c("floorwood", 4)),
        (21, 13, c("floorwood", 3)),
        (14, 20, c("floorwood", 4)),
        (14, 21, c("floorwood", 2)),
        (22, 22, c("floorwood", 3)),
        (9, 23, c("floorwood", 3)),
    ]:
        cv.px(rx, ry, col)

    # Embedded small stones in the packed earth
    cv.px(19, 16, c("stone", 3))
    cv.px(20, 16, c("stone", 2))
    cv.px(12, 22, c("stone", 4))
    cv.px(13, 22, c("stone", 2))
    cv.px(22, 25, c("stone", 3))

    return cv.img


def draw_crinkled_leaf(cv, poly_pts, notch_pt, tip_pt, vein_branches, pucker_Spots, front_lip_pts, light_bias=0):
    # Base fill and crisp foliage[0] outline
    base_idx = max(2, min(4, 3 + light_bias))
    cv.poly(poly_pts, fill=c("foliage", base_idx), outline=c("foliage", 0))

    # Turned-down 3/4 front/lower leaf margin for volume
    for lx0, ly0, lx1, ly1, shade in front_lip_pts:
        cv.line(lx0, ly0, lx1, ly1, c("foliage", shade))

    # Crinkled puckered pillows between veins (lit dome + shaded crease trough)
    for px_c, py_c, rx, ry, hi_lvl in pucker_Spots:
        cv.ellipse(px_c + 0.4, py_c + 0.7, rx, ry, c("foliage", 2))
        cv.ellipse(px_c, py_c, rx, ry * 0.85, c("foliage", min(6, hi_lvl - 1)))
        if hi_lvl >= 5:
            cv.ellipse(px_c - 0.4, py_c - 0.3, rx * 0.55, ry * 0.5, c("foliage", min(6, hi_lvl)))

    # Main midrib (crimson flush at basal attachment transitioning to bright green vein)
    nx, ny = notch_pt
    tx, ty = tip_pt
    cv.line(nx, ny, tx, ty, c("foliage", 5 if light_bias < 0 else 6))
    # Crimson petiole flush on first 2-3 px of midrib
    dx = 1 if tx > nx else (-1 if tx < nx else 0)
    dy = 1 if ty > ny else (-1 if ty < ny else 0)
    cv.px(nx, ny, c("maple", 4))
    cv.px(nx + dx, ny + dy, c("red", 4))

    # Lateral branching veins with crinkle shadow right beside them
    for vx0, vy0, vx1, vy1 in vein_branches:
        cv.line(vx0, vy0 + 1, vx1, vy1 + 1, c("foliage", 2))
        cv.line(vx0, vy0, vx1, vy1, c("foliage", 5))

    # Re-enforce crisp outer outline in foliage[0] around leaf perimeter
    xs = [p[0] for p in poly_pts]
    ys = [p[1] for p in poly_pts]
    temp = SpriteCanvas(cv.w, cv.h)
    temp.poly(poly_pts, fill=c("foliage", 3), outline=c("foliage", 0))
    for y in range(max(0, min(ys) - 1), min(cv.h, max(ys) + 2)):
        for x in range(max(0, min(xs) - 1), min(cv.w, max(xs) + 2)):
            if temp.get(x, y)[3] == 255:
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if temp.get(x + ox, y + oy)[3] == 0:
                        is_edge = True
                        break
                if is_edge:
                    cv.px(x, y, c("foliage", 0))


def draw_wild_rhubarb():
    cv = SpriteCanvas(32, 32)

    # 1. Ground contact shadow and earthen root crown at base (x=5..27, y=25..30)
    cv.ellipse(16, 28.5, 9.5, 2.2, c("soil", 0))
    cv.ellipse(8, 25.5, 4.2, 1.5, c("foliage", 0))
    cv.ellipse(24, 26.5, 4.2, 1.5, c("foliage", 0))

    # Soil clods at clump base
    cv.ellipse(15.5, 27.5, 5.2, 2.0, c("soil", 1))
    cv.hline(12, 19, 27, c("soil", 2))
    cv.px(13, 26, c("soil", 3))
    cv.px(17, 27, c("soil", 3))
    cv.hline(10, 21, 29, c("soil", 0))

    # Deep under-canopy shadow tucked high behind the top of the front stalk bay (y=10..15)
    # Kept strictly above y=15 so wide gaps at the front remain open below!
    cv.poly([(9, 11), (22, 12), (20, 15), (11, 15)], fill=c("foliage", 1), outline=c("foliage", 0))
    cv.hline(12, 19, 13, c("foliage", 0))

    # 2. Leaf 1: Enormous upper-center crinkled leaf forming top back canopy (x=5..25, y=1..13)
    leaf1_pts = [
        (15, 11), (12, 13), (8, 12), (5, 9), (5, 5), (8, 2),
        (12, 1), (16, 2), (20, 1), (24, 4), (25, 8), (23, 12), (18, 13),
    ]
    leaf1_lips = [
        (6, 10, 12, 12, 1),
        (18, 12, 23, 11, 1),
        (23, 6, 24, 10, 2),
    ]
    leaf1_puckers = [
        (9.5, 5.0, 2.6, 1.8, 6),
        (12.5, 3.2, 2.2, 1.5, 6),
        (9.0, 8.5, 2.5, 1.7, 5),
        (19.5, 4.2, 2.6, 1.7, 6),
        (21.0, 8.0, 2.5, 1.8, 5),
        (17.5, 9.5, 2.0, 1.5, 4),
    ]
    leaf1_veins = [
        (15, 9, 9, 7),
        (15, 6, 10, 3),
        (15, 9, 21, 8),
        (15, 6, 21, 4),
    ]
    draw_crinkled_leaf(
        cv, leaf1_pts, (15, 11), (15, 2), leaf1_veins, leaf1_puckers, leaf1_lips, light_bias=1
    )

    # 3. Leaf 2: Enormous mid-left crinkled leaf sweeping left, leaving wide front-left gap (x=1..12, y=9..24)
    leaf2_pts = [
        (11, 16), (9, 12), (6, 9), (3, 10), (1, 14),
        (1, 19), (3, 23), (7, 24), (9, 22), (10, 19),
    ]
    leaf2_lips = [
        (2, 20, 8, 23, 1),
        (2, 19, 8, 22, 2),
        (9, 18, 10, 21, 1),
    ]
    leaf2_puckers = [
        (5.5, 11.8, 2.4, 1.7, 6),
        (4.0, 15.2, 2.5, 1.8, 6),
        (5.5, 19.0, 2.4, 1.6, 5),
        (8.5, 14.2, 1.8, 1.5, 5),
    ]
    leaf2_veins = [
        (8, 15, 5, 11),
        (6, 16, 3, 13),
        (6, 16, 4, 20),
    ]
    draw_crinkled_leaf(
        cv, leaf2_pts, (10, 16), (2, 16), leaf2_veins, leaf2_puckers, leaf2_lips, light_bias=1
    )

    # 4. Leaf 3: Enormous lower-right crinkled leaf (uneven canopy height), leaving wide front-right gap (x=19..30, y=11..25)
    leaf3_pts = [
        (20, 17), (21, 13), (25, 11), (28, 12), (30, 16),
        (30, 21), (28, 24), (24, 25), (22, 23), (21, 20),
    ]
    leaf3_lips = [
        (23, 23, 29, 22, 1),
        (23, 24, 28, 23, 1),
        (29, 16, 29, 21, 2),
    ]
    leaf3_puckers = [
        (24.8, 13.5, 2.4, 1.6, 6),
        (26.8, 16.5, 2.4, 1.7, 5),
        (25.5, 20.5, 2.5, 1.7, 4),
        (22.5, 16.0, 1.8, 1.5, 5),
    ]
    leaf3_veins = [
        (23, 17, 26, 13),
        (25, 17, 28, 15),
        (25, 18, 27, 22),
    ]
    draw_crinkled_leaf(
        cv, leaf3_pts, (21, 17), (29, 18), leaf3_veins, leaf3_puckers, leaf3_lips, light_bias=0
    )

    # Extra ruffled edge notches on all three leaves for unmistakable crinkled texture
    for rx, ry, col in [
        (7, 3, c("foliage", 6)), (13, 2, c("foliage", 6)), (19, 2, c("foliage", 5)),
        (3, 12, c("foliage", 6)), (2, 17, c("foliage", 5)), (25, 12, c("foliage", 5)),
        (10, 11, c("foliage", 2)), (20, 11, c("foliage", 2)),
    ]:
        cv.px(rx, ry, col)

    # 5. Thick crimson stalks showing prominently through the wide front gaps
    # Center thick stalk rising from crown (14..17, 27) straight up to Leaf 1 notch (14..16, 11)
    for y in range(11, 28):
        x_off = 0 if y < 20 else 0
        xl = 14 + x_off
        cv.px(xl - 1, y, c("maple", 0))
        cv.px(xl, y, c("red", 4) if y < 23 else c("maple", 4))
        cv.px(xl + 1, y, c("maple", 3))
        cv.px(xl + 2, y, c("maple", 1))
        cv.px(xl + 3, y, c("maple", 0))
    # Bright rib highlight along upper-left of center stalk
    cv.vline(14, 13, 21, c("red", 5))
    cv.vline(15, 12, 24, c("maple", 4))

    # Left thick stalk arching from crown (12..14, 27) out-left through wide gap to Leaf 2 notch (10, 16)
    left_stalk_spine = [
        (13, 27), (13, 25), (12, 24), (12, 22), (11, 21),
        (11, 19), (10, 18), (10, 17), (10, 16),
    ]
    for sx, sy in left_stalk_spine:
        cv.px(sx - 2, sy, c("maple", 0))
        cv.px(sx - 1, sy, c("red", 4))
        cv.px(sx, sy, c("maple", 3))
        cv.px(sx + 1, sy, c("maple", 1))
        cv.px(sx + 2, sy, c("maple", 0))
    cv.px(9, 17, c("red", 5))
    cv.px(10, 19, c("red", 5))
    cv.px(10, 20, c("red", 5))
    cv.px(9, 15, c("maple", 0))
    cv.px(10, 15, c("red", 4))
    cv.px(11, 15, c("maple", 2))

    # Right thick stalk arching from crown (17..19, 27) out-right through wide gap to Leaf 3 notch (21, 17)
    right_stalk_spine = [
        (18, 27), (18, 25), (19, 24), (19, 22), (20, 21),
        (20, 19), (21, 18), (21, 17),
    ]
    for sx, sy in right_stalk_spine:
        cv.px(sx - 2, sy, c("maple", 0))
        cv.px(sx - 1, sy, c("maple", 4))
        cv.px(sx, sy, c("maple", 3))
        cv.px(sx + 1, sy, c("maple", 1))
        cv.px(sx + 2, sy, c("maple", 0))
    cv.px(19, 20, c("red", 4))
    cv.px(19, 21, c("red", 4))
    cv.px(20, 18, c("red", 4))
    cv.px(20, 16, c("maple", 3))
    cv.px(21, 16, c("maple", 2))
    cv.px(22, 16, c("maple", 0))

    # Basal crimson stipule sheaths & root crown detail tying the three stalks into the earth
    cv.poly([(11, 27), (14, 25), (15, 28), (11, 28)], fill=c("maple", 2), outline=c("maple", 0))
    cv.poly([(16, 28), (17, 25), (20, 27), (20, 28)], fill=c("maple", 1), outline=c("maple", 0))
    cv.px(13, 26, c("maple", 4))
    cv.px(15, 26, c("red", 4))
    cv.px(18, 26, c("maple", 3))
    cv.hline(11, 20, 28, c("soil", 1))
    cv.px(12, 28, c("soil", 2))
    cv.px(16, 28, c("soil", 2))
    cv.px(19, 28, c("soil", 0))

    return cv.img


def draw_basalt_prism(cv, top_pts, front_chain, bottom_chain, top_shades, facet_shades, ridge_shade):
    # top_shades: (fill_col, bevel_hi_col, right_edge_col)
    # facet_shades: list of fill colors for each near facet quad
    num_facets = len(front_chain) - 1
    for i in range(num_facets):
        v0 = front_chain[i]
        v1 = front_chain[i + 1]
        b1 = bottom_chain[i + 1]
        b0 = bottom_chain[i]
        quad = [v0, v1, b1, b0]
        f_col = facet_shades[i]
        cv.poly(quad, fill=f_col)

        # Columnar axial striations & subtle fracture texture along prism lean
        mx_top = (v0[0] + v1[0]) // 2
        my_top = (v0[1] + v1[1]) // 2
        mx_bot = (b0[0] + b1[0]) // 2
        my_bot = (b0[1] + b1[1]) // 2
        tex_col = c("asphalt", 3) if i == 0 else c("asphalt", 1)
        cv.line(mx_top, my_top + 2, mx_bot, my_bot - 2, tex_col)

        # Horizontal basalt cooling joint crack partway down facet
        t = 0.48 if (i % 2 == 0) else 0.62
        jx0 = int(round(v0[0] + (b0[0] - v0[0]) * t))
        jy0 = int(round(v0[1] + (b0[1] - v0[1]) * t))
        jx1 = int(round(v1[0] + (b1[0] - v1[0]) * t))
        jy1 = int(round(v1[1] + (b1[1] - v1[1]) * t))
        cv.line(jx0, jy0, jx1, jy1, c("kuro", 1) if i == 0 else c("kuro", 0))

    # Crisp axial arête ridges between adjacent near facets
    for i in range(1, num_facets):
        vx, vy = front_chain[i]
        bx, by = bottom_chain[i]
        cv.line(vx, vy + 1, bx, by - 1, ridge_shade)

    # Dark charcoal outer side edges of prism
    cv.line(front_chain[0][0], front_chain[0][1], bottom_chain[0][0], bottom_chain[0][1], c("kuro", 0))
    cv.line(front_chain[-1][0], front_chain[-1][1], bottom_chain[-1][0], bottom_chain[-1][1], c("kuro", 0))

    # Broad gray polygonal top plane (30-42% of prism height)
    cv.poly(top_pts, fill=top_shades[0], outline=c("kuro", 0))

    # Inner top-left bevel highlight & subtle chiseled plane variation on top polygon
    for i in range(len(top_pts)):
        p0 = top_pts[i]
        p1 = top_pts[(i + 1) % len(top_pts)]
        # Top-left / upper edges catch bright bevel inside the dark 1px outline
        if p1[1] <= p0[1] and p0[0] <= top_pts[2][0]:
            cv.line(p0[0] + 1, p0[1] + 1, p1[0], p1[1] + 1, top_shades[1])

    # Crisp bright front brink where broad gray polygonal top meets sheer charcoal near faces
    for i in range(num_facets):
        v0 = front_chain[i]
        v1 = front_chain[i + 1]
        brink_col = top_shades[1] if i == 0 else top_shades[2]
        cv.line(v0[0], v0[1], v1[0], v1[1], brink_col)

    # Restore outer silhouette boundary pixels on left/right corners to kuro[0]
    cv.px(front_chain[0][0], front_chain[0][1], c("kuro", 0))
    cv.px(front_chain[-1][0], front_chain[-1][1], c("kuro", 0))


def draw_basalt_fan():
    cv = SpriteCanvas(48, 32)

    # 1. Ground contact shadow and low earthen bed before sheer columns plunge in
    cv.ellipse(24, 28, 20.5, 2.8, c("soil", 0))
    cv.ellipse(24, 28.5, 18.5, 2.0, c("darkwood", 0))
    cv.poly([(4, 25), (14, 24), (34, 24), (44, 25), (43, 28), (5, 28)], fill=c("soil", 1))

    # 2. Five interlocking charcoal basalt prisms leaning outward in a low fan
    # Drawn from outer flanks inward so interlocking hexagonal walls overlap cleanly.

    # Prism 1: Far-left prism, leaning outward left (top x=2..11, base x=5..14)
    t1 = [(2, 13), (6, 10), (11, 11), (11, 15), (6, 17), (2, 15)]
    f1 = [(2, 15), (6, 17), (11, 15)]
    b1 = [(5, 25), (9, 27), (14, 25)]
    draw_basalt_prism(
        cv,
        t1,
        f1,
        b1,
        top_shades=(c("kuro", 6), c("kuro", 7), c("kuro", 5)),
        facet_shades=[c("kuro", 3), c("kuro", 2)],
        ridge_shade=c("kuro", 4),
    )
    # Surface weathering crack on T1 top
    cv.line(5, 13, 8, 14, c("kuro", 5))

    # Prism 5: Far-right prism, leaning outward right (top x=36..45, base x=33..42)
    t5 = [(36, 11), (41, 10), (45, 13), (45, 16), (41, 18), (36, 15)]
    f5 = [(36, 15), (41, 18), (45, 16)]
    b5 = [(33, 25), (38, 27), (42, 25)]
    draw_basalt_prism(
        cv,
        t5,
        f5,
        b5,
        top_shades=(c("kuro", 4), c("kuro", 6), c("kuro", 5)),
        facet_shades=[c("kuro", 2), c("kuro", 1)],
        ridge_shade=c("kuro", 3),
    )
    cv.line(39, 13, 42, 14, c("kuro", 5))

    # Prism 2: Mid-left prism, interlocking with #1 & #3, moderate left lean (top x=10..19, base x=12..20)
    t2 = [(10, 9), (14, 6), (19, 7), (19, 12), (15, 14), (10, 12)]
    f2 = [(10, 12), (15, 14), (19, 12)]
    b2 = [(12, 26), (16, 28), (20, 27)]
    draw_basalt_prism(
        cv,
        t2,
        f2,
        b2,
        top_shades=(c("kuro", 6), c("kuro", 7), c("kuro", 5)),
        facet_shades=[c("kuro", 3), c("kuro", 2)],
        ridge_shade=c("kuro", 4),
    )
    cv.line(13, 9, 16, 10, c("kuro", 5))
    cv.px(14, 8, c("kuro", 7))

    # Prism 4: Mid-right prism, interlocking with #3 & #5, moderate right lean (top x=28..37, base x=27..35)
    t4 = [(28, 7), (33, 6), (37, 9), (37, 13), (33, 15), (28, 12)]
    f4 = [(28, 12), (33, 15), (37, 13)]
    b4 = [(27, 27), (31, 28), (35, 26)]
    draw_basalt_prism(
        cv,
        t4,
        f4,
        b4,
        top_shades=(c("kuro", 5), c("kuro", 6), c("kuro", 4)),
        facet_shades=[c("kuro", 3), c("kuro", 1)],
        ridge_shade=c("kuro", 3),
    )
    cv.line(31, 9, 34, 11, c("kuro", 4))
    cv.px(32, 8, c("kuro", 6))

    # Prism 3: Center proud hexagonal prism, 3 visible sheer near facets descending straight into earth
    t3 = [(19, 7), (22, 4), (26, 4), (28, 7), (27, 11), (21, 11)]
    f3 = [(19, 7), (21, 11), (27, 11), (28, 7)]
    b3 = [(19, 27), (21, 29), (27, 29), (28, 27)]
    draw_basalt_prism(
        cv,
        t3,
        f3,
        b3,
        top_shades=(c("kuro", 5), c("kuro", 7), c("kuro", 6)),
        facet_shades=[c("kuro", 4), c("kuro", 2), c("kuro", 1)],
        ridge_shade=c("kuro", 4),
    )
    # Extra crisp sculpting on center prism's broad polygonal top and sheer front face
    cv.hline(22, 25, 5, c("kuro", 6))
    cv.px(22, 6, c("kuro", 7))
    cv.line(23, 7, 25, 8, c("kuro", 4))
    cv.vline(22, 12, 27, c("kuro", 3))
    cv.vline(25, 13, 27, c("asphalt", 1))
    cv.hline(21, 26, 11, c("kuro", 6))

    # 3. Crisp earthen turf/soil rim where the sheer basalt faces plunge straight into the earth
    # Dark insertion crease right where vertical rock cuts into soil, plus small pushed-up dirt clods
    soil_rim = [
        (5, 25), (6, 25), (7, 26), (8, 26), (9, 27), (10, 27), (11, 26),
        (12, 26), (13, 27), (14, 27), (15, 28), (16, 28), (17, 28), (18, 27),
        (19, 27), (20, 28), (21, 29), (22, 29), (23, 29), (24, 29), (25, 29), (26, 29), (27, 29),
        (28, 27), (29, 28), (30, 28), (31, 28), (32, 28), (33, 27), (34, 27), (35, 26),
        (36, 26), (37, 27), (38, 27), (39, 27), (40, 26), (41, 26), (42, 25),
    ]
    for sx, sy in soil_rim:
        cv.px(sx, sy, c("kuro", 0))
        if sy + 1 < 31:
            cv.px(sx, sy + 1, c("soil", 2) if (sx % 3 != 0) else c("soil", 1))
        if sy + 2 < 31:
            cv.px(sx, sy + 2, c("darkwood", 0) if (sx % 2 == 0) else c("soil", 0))

    # Small sunlit earth clods banked at the base joints
    for cx, cy, col in [
        (6, 26, c("soil", 3)), (9, 28, c("soil", 2)), (14, 28, c("soil", 3)),
        (19, 28, c("soil", 3)), (23, 30, c("soil", 1)), (29, 29, c("soil", 2)),
        (35, 27, c("soil", 3)), (40, 27, c("soil", 2)),
    ]:
        cv.px(cx, cy, col)

    return cv.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-buttress-root-fan", (48, 32), draw_buttress_root_fan()),
        ("fa-wild-rhubarb", (32, 32), draw_wild_rhubarb()),
        ("fa-basalt-fan", (48, 32), draw_basalt_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()