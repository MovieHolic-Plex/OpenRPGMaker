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


VALID_RGBS = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def px(self, x, y, hex_col):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            r, g, b = hex_to_rgb(hex_col)
            self.pix[ix, iy] = (r, g, b, 255)

    def hline(self, x1, x2, y, hex_col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.px(x, y, hex_col)

    def vline(self, x, y1, y2, hex_col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.px(x, y, hex_col)

    def rect(self, x1, y1, x2, y2, hex_col):
        for y in range(int(y1), int(y2) + 1):
            self.hline(x1, x2, y, hex_col)

    def blit_mask(self, mask, color_fn, outline_hex=None):
        for (x, y) in mask:
            if outline_hex is not None and (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y - 1) not in mask
                or (x, y + 1) not in mask
            ):
                self.px(x, y, outline_hex)
            else:
                self.px(x, y, color_fn(x, y))


def ellipse_set(w, h, cx, cy, rx, ry):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def poly_set(w, h, vertices):
    m = Image.new("1", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.polygon(vertices, fill=1, outline=1)
    pts = set()
    mp = m.load()
    for y in range(h):
        for x in range(w):
            if mp[x, y] != 0:
                pts.add((x, y))
    return pts


def spline_tube_set(w, h, control_pts, steps_per_seg=24):
    samples = []
    for i in range(len(control_pts) - 1):
        x0, y0, r0 = control_pts[i]
        x1, y1, r1 = control_pts[i + 1]
        for s in range(steps_per_seg + 1):
            t = s / steps_per_seg
            samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t))
    pts = set()
    for y in range(h):
        for x in range(w):
            for sx, sy, sr in samples:
                if (x - sx) ** 2 + (y - sy) ** 2 <= sr * sr:
                    pts.add((x, y))
                    break
    return pts


def extrude_down(mask, dy_max, h):
    out = set(mask)
    for (x, y) in mask:
        for dy in range(1, dy_max + 1):
            if y + dy < h:
                out.add((x, y + dy))
    return out


def draw_carpet_slipper_bed():
    """48x32: Giant teal slipper on a thick woven sole, gold-tasseled curling toe,
    open heel fitted with a violet mattress."""
    w, h = 48, 32
    c = SpriteCanvas(w, h)

    teal = PALETTE["teal"]
    straw = PALETTE["straw"]
    yellow = PALETTE["yellow"]
    red = PALETTE["red"]
    asphalt = PALETTE["asphalt"]
    violet = [
        PALETTE["ink"][0],       # #1a1226
        PALETTE["ink"][1],       # #2b203f
        PALETTE["ink"][2],       # #3d2f52
        PALETTE["concrete"][1],  # #544c68
        PALETTE["white"][0],     # #6e6a84
        PALETTE["white"][1],     # #9490a4
        PALETTE["white"][2],     # #b4b0be
    ]
    plum_crease = PALETTE["rooftile"][1]  # #562945

    # 1. Base footprint of the woven sole (3/4 top plane + 5px extruded thick front wall)
    sole_top = (
        ellipse_set(w, h, 16.5, 18.0, 8.2, 5.6)
        | ellipse_set(w, h, 25.5, 18.0, 6.8, 4.9)
        | ellipse_set(w, h, 34.8, 18.0, 9.5, 5.6)
    )
    # Upturned sole backing under the left toe sweep
    sole_upturn = spline_tube_set(
        w,
        h,
        [
            (13.0, 20.5, 4.2),
            (8.5, 19.2, 3.5),
            (5.2, 15.8, 2.5),
            (4.0, 12.2, 1.6),
        ],
    )
    sole_mask = extrude_down(sole_top, 5, h) | sole_upturn

    # Opaque soft contact shadow beneath the sole (shifted +1,+1 from top-left light)
    shadow_outer = set()
    shadow_inner = set()
    for (x, y) in sole_mask:
        if y >= 21:
            if y + 1 < h and x + 1 < w:
                shadow_inner.add((x + 1, y + 1))
            for dx, dy in ((0, 1), (2, 1), (1, 2)):
                if 0 <= x + dx < w and 0 <= y + dy < h:
                    shadow_outer.add((x + dx, y + dy))
    for (x, y) in shadow_outer:
        c.px(x, y, asphalt[1])
    for (x, y) in shadow_inner:
        c.px(x, y, asphalt[0])

    # Render thick woven sole with braided straw texture
    def sole_color(x, y):
        if (x, y) in sole_top and (x, y - 3) not in sole_top:
            return straw[5] if x < 28 else straw[4]
        if (x, y) in sole_top:
            return straw[4] if x < 32 else straw[3]
        # Front vertical woven wall
        base = 3 if x < 20 else (2 if x < 35 else 1)
        if y >= 27:
            base = max(1, base - 1)
        # Herringbone braided straw texture
        if y == 25:
            weave = -1 if (x % 2 == 0) else 0
        else:
            weave = 1 if ((x + y) % 3 == 0) else (-1 if ((x - y) % 4 == 0) else 0)
        idx = max(1, min(5, base + weave))
        return straw[idx]

    c.blit_mask(sole_mask, sole_color, outline_hex=straw[0])

    # 2. Open heel fitted with a plush violet mattress (3/4 top plane + plump side wall)
    matt_top = (
        ellipse_set(w, h, 24.0, 17.2, 6.8, 4.4)
        | ellipse_set(w, h, 34.2, 17.2, 8.8, 4.8)
    )
    matt_mask = extrude_down(matt_top, 3, h)

    def matt_color(x, y):
        if (x, y) in matt_top:
            # Deep hood shadow where mattress tucks inside the slipper vamp
            if x <= 21:
                return violet[1]
            if x <= 23:
                return violet[2]
            # Top-left lit plush mattress plane
            if y <= 14 and x < 37:
                return violet[6] if (x + y) % 2 == 0 else violet[5]
            if y <= 18 and x < 39:
                return violet[5] if x < 34 else violet[4]
            return violet[4] if x < 37 else violet[3]
        # Plump mattress front cushion side wall
        if x <= 23:
            return violet[1]
        if y >= 23 or x >= 39:
            return violet[2]
        return violet[3]

    c.blit_mask(matt_mask, matt_color, outline_hex=violet[1])

    # Quilted tufting dimples & rolled violet bolster pillow at the heel end
    for bx, by in ((27, 15), (32, 15), (29, 18), (34, 18)):
        c.px(bx, by, plum_crease)
        c.px(bx - 1, by - 1, violet[6])
        c.px(bx + 1, by, violet[3])

    bolster_top = ellipse_set(w, h, 39.2, 15.8, 2.7, 3.8)
    bolster_mask = extrude_down(bolster_top, 2, h)

    def bolster_color(x, y):
        if (x, y) in bolster_top:
            if x <= 38 and y <= 15:
                return violet[6]
            if y <= 16 and x <= 39:
                return violet[5]
            return violet[4]
        return violet[2] if x >= 40 else violet[3]

    c.blit_mask(bolster_mask, bolster_color, outline_hex=violet[1])
    # Gold piping button on bolster center
    c.px(39, 16, yellow[3])

    # 3. Giant teal slipper vamp + high curling toe
    vamp_top = ellipse_set(w, h, 16.8, 17.5, 8.2, 5.4)
    vamp_raw = extrude_down(vamp_top, 4, h)
    # Cut 3/4 concave arched opening on the right facing the open heel mattress
    vamp_mask = set()
    for (x, y) in vamp_raw:
        x_open = 19.8 + 0.14 * ((y - 16.2) ** 2)
        if x <= x_open:
            vamp_mask.add((x, y))

    curl_pts = [
        (14.5, 17.4, 5.1),
        (9.6, 16.6, 4.5),
        (5.8, 13.4, 3.7),
        (5.4, 8.5, 2.9),
        (7.8, 4.4, 2.3),
        (11.0, 3.8, 1.9),
        (13.2, 5.0, 1.3),
    ]
    curl_mask = spline_tube_set(w, h, curl_pts)
    slipper_mask = vamp_mask | curl_mask

    def slipper_color(x, y):
        # High curling toe shading (top-left light, dark underside/right curve)
        if y < 12 or x < 9:
            if y <= 4 and 6 <= x <= 11:
                return teal[5] if y <= 3 else teal[4]
            if x <= 5 and y <= 13:
                return teal[5] if x <= 4 and y <= 10 else teal[4]
            if x <= 7 and y <= 15:
                return teal[3]
            if y >= 5 and x >= 10 and y <= 7:
                return teal[2]
            return teal[2] if (y > 14 or x > 8) else teal[3]

        # Broad 3/4 top dome of the vamp vs front-facing side wall
        if y <= 14:
            return teal[5] if (11 <= x <= 16 and y <= 13) else teal[4]
        if y <= 17:
            return teal[4] if x <= 15 else teal[3]
        if y <= 20:
            return teal[2]
        return teal[1]

    c.blit_mask(slipper_mask, slipper_color, outline_hex=teal[0])

    # Cast soft dark interior shadow from vamp hood onto the violet mattress
    for y in range(13, 23):
        x_edge = int(round(19.8 + 0.14 * ((y - 16.2) ** 2)))
        if (x_edge + 1, y) in matt_mask:
            c.px(x_edge + 1, y, violet[0])
        if (x_edge + 2, y) in matt_mask and 14 <= y <= 21:
            c.px(x_edge + 2, y, violet[1])

    # Gold brocade collar trim along the arched slipper opening
    for y in range(13, 23):
        x_edge = int(round(19.8 + 0.14 * ((y - 16.2) ** 2)))
        if (x_edge, y) in slipper_mask:
            col = yellow[4] if y <= 16 else (yellow[3] if y <= 19 else yellow[2])
            c.px(x_edge, y, col)
            if (x_edge - 1, y) in slipper_mask and 14 <= y <= 21:
                c.px(x_edge - 1, y, yellow[1] if y > 18 else yellow[2])

    # Small woven carpet medallion embroidered on the top plane of the teal vamp
    c.px(15, 15, red[3])
    c.px(14, 15, yellow[4])
    c.px(16, 15, yellow[3])
    c.px(15, 14, yellow[5])
    c.px(15, 16, yellow[2])
    c.px(13, 15, red[2])
    c.px(17, 15, red[2])

    # 4. Gold cap on the curled toe tip + dangling gold tassel in the open arch
    # Tip cap at (13..14, 5..6)
    c.px(13, 4, yellow[0])
    c.px(14, 4, yellow[0])
    c.px(13, 5, yellow[5])
    c.px(14, 5, yellow[3])
    c.px(15, 5, yellow[0])
    c.px(13, 6, yellow[2])
    c.px(14, 6, yellow[4])
    # Tassel knot at y=7
    c.px(13, 7, yellow[0])
    c.px(14, 7, yellow[5])
    c.px(15, 7, yellow[0])
    # Flared tassel bell & fringed strands at y=8..11 (hanging cleanly above vamp y=13)
    c.px(12, 8, yellow[0])
    c.px(13, 8, yellow[5])
    c.px(14, 8, yellow[3])
    c.px(15, 8, yellow[2])
    c.px(16, 8, yellow[0])

    c.px(12, 9, yellow[0])
    c.px(13, 9, yellow[4])
    c.px(14, 9, yellow[3])
    c.px(15, 9, yellow[1])
    c.px(16, 9, yellow[0])

    c.px(12, 10, yellow[1])
    c.px(13, 10, yellow[4])
    c.px(14, 10, yellow[2])
    c.px(15, 10, yellow[3])
    c.px(16, 10, yellow[0])

    # Individual tassel fringe tips at y=11
    c.px(12, 11, yellow[2])
    c.px(14, 11, yellow[3])
    c.px(15, 11, yellow[1])

    return c.img


def draw_moonbeam_cradle_lute():
    """32x48: Pearl-white lute resting in a forked black floor stand, full-moon body
    broader than the short neck, dark crescent sound hole visible on the front."""
    w, h = 32, 48
    c = SpriteCanvas(w, h)

    kuro = PALETTE["kuro"]
    white = PALETTE["white"]
    cwhite = PALETTE["coolwhite"]
    ink = PALETTE["ink"]
    asphalt = PALETTE["asphalt"]

    # 1. Opaque soft contact shadow under the 3/4 oval floor stand base
    sh_outer = ellipse_set(w, h, 16.2, 41.8, 12.2, 4.0)
    sh_inner = ellipse_set(w, h, 16.0, 41.6, 10.8, 3.2)
    for (x, y) in sh_outer:
        c.px(x, y, asphalt[1])
    for (x, y) in sh_inner:
        c.px(x, y, asphalt[0])

    # 2. Forked Black Floor Stand (3/4 base + rear post + lower & upper fork arms)
    base_top = ellipse_set(w, h, 15.5, 39.2, 11.2, 3.6)
    base_mask = extrude_down(base_top, 3, h)

    def base_color(x, y):
        if (x, y) in base_top:
            # Recessed inner cradle dish on the stand's top plane
            dx = (x - 15.5) / 7.8
            dy = (y - 39.4) / 2.1
            if dx * dx + dy * dy <= 1.0:
                return kuro[1] if x > 15 else kuro[2]
            if y <= 38 and x <= 18:
                return kuro[4] if x <= 12 else kuro[3]
            return kuro[3] if x < 16 else kuro[2]
        # Front vertical thickness of the stand base
        if y >= 44:
            return kuro[1]
        return kuro[3] if x <= 11 else (kuro[2] if x <= 19 else kuro[1])

    c.blit_mask(base_mask, base_color, outline_hex=kuro[0])

    # Rear spine post & rear fork bars (behind the lute)
    rear_post = set()
    for y in range(11, 39):
        for x in range(14, 18):
            rear_post.add((x, y))
    # Upper U-fork back crossbar
    for y in range(10, 14):
        for x in range(9, 23):
            rear_post.add((x, y))
    # Lower wide fork cradle arms sweeping around left and right of moon body
    left_fork_arm = spline_tube_set(
        w, h, [(14.5, 37.5, 2.0), (8.5, 36.2, 1.9), (5.5, 32.5, 1.7), (6.5, 29.5, 1.4)]
    )
    right_fork_arm = spline_tube_set(
        w, h, [(16.5, 37.5, 2.0), (22.5, 36.2, 1.9), (25.5, 32.5, 1.7), (24.5, 29.5, 1.4)]
    )
    stand_back = rear_post | left_fork_arm | right_fork_arm

    def stand_back_color(x, y):
        if y <= 11:
            return kuro[4] if x < 16 else kuro[3]
        if x < 10:
            return kuro[3] if y < 34 else kuro[2]
        if x > 21:
            return kuro[2] if y < 33 else kuro[1]
        return kuro[3] if x <= 15 else kuro[1]

    c.blit_mask(stand_back, stand_back_color, outline_hex=kuro[0])

    # 3. Pearl-White Lute: broad full-moon body + short neck + 3/4 tilted pegbox
    # Vaulted 3/4 upper/back bowl volume + slightly lower front soundboard plane
    moon_vault = ellipse_set(w, h, 15.5, 25.0, 11.3, 10.2)
    moon_face = ellipse_set(w, h, 15.8, 26.3, 10.2, 9.1)
    moon_body = moon_vault | moon_face

    # Short narrow neck (width 6px vs 23px moon body!) + backward-angled 3/4 pegbox
    neck_mask = poly_set(w, h, [(13, 7), (18, 7), (18, 17), (13, 17)])
    pegbox_top = poly_set(w, h, [(12, 2), (19, 2), (18, 7), (13, 7)])

    lute_mask = moon_body | neck_mask | pegbox_top

    def lute_color(x, y):
        # 3/4 backward-tilted pegbox top plane
        if y <= 7:
            if y <= 4 and x <= 16:
                return white[6]
            return white[5] if x <= 16 else cwhite[3]

        # Short neck pearl sides
        if y <= 15 and (x, y) not in moon_body:
            return white[6] if x <= 14 else cwhite[3]

        # Vaulted 3/4 top-back bowl plane visible above the front soundboard
        if (x, y) not in moon_face:
            if x + y <= 34:
                return white[6]
            if x <= 19 and y <= 23:
                return cwhite[5]
            if x <= 22 and y <= 28:
                return cwhite[3]
            return cwhite[1]

        # Subtle 1px pearl purfling rim separating top vaulted bowl from front face
        if (x, y - 1) not in moon_face or (x - 1, y) not in moon_face:
            return cwhite[3] if x + y <= 38 else cwhite[2]

        # Luminous pearl-white front soundboard lit from top-left
        d_tl = math.hypot(x - 11.5, y - 21.0)
        if d_tl < 5.2:
            return white[6]
        if d_tl < 9.5:
            return white[5] if (x + y) % 3 != 0 else cwhite[5]
        if d_tl < 13.0:
            return white[4]
        return white[3] if x < 23 else cwhite[2]

    c.blit_mask(lute_mask, lute_color, outline_hex=cwhite[0])

    # Tuning pegs protruding left & right from the 3/4 pegbox
    for py in (4, 6):
        c.px(10, py, cwhite[0])
        c.px(11, py, white[6])
        c.px(20, py, cwhite[3])
        c.px(21, py, cwhite[0])
    # Dark recessed peg slot on the pegbox top plane
    for py in range(3, 6):
        c.px(15, py, kuro[1])
        c.px(16, py, kuro[2])

    # Short dark fretboard + gleaming pearl frets
    for fy in range(8, 18):
        c.px(14, fy, kuro[2])
        c.px(15, fy, kuro[1])
        c.px(16, fy, kuro[1])
        c.px(17, fy, kuro[0])
    for fret_y in (10, 13, 16):
        c.hline(14, 16, fret_y, cwhite[4])

    # Bold Dark Crescent Sound Hole on the front of the full-moon body
    crescent = set()
    for y in range(19, 32):
        for x in range(8, 20):
            in_outer = (x - 14.3) ** 2 + (y - 25.2) ** 2 <= 5.25 ** 2
            out_inner = (x - 16.9) ** 2 + (y - 25.2) ** 2 > 4.55 ** 2
            if in_outer and out_inner:
                crescent.add((x, y))

    for (x, y) in crescent:
        # 1px 3/4 soundboard cutout wall thickness at top-left inner rim
        if (x - 1, y) not in crescent and (x, y - 1) not in crescent:
            c.px(x, y, ink[2])
        else:
            c.px(x, y, ink[0])
        # Moonbeam catch-light on the outer right/bottom rim of the crescent
        if (x + 1, y + 1) not in crescent and (x + 1, y + 1) in moon_face:
            c.px(x + 1, y + 1, white[6])

    # Compact dark ebony & pearl bridge below the crescent + subtle pearl string glint
    for sy in range(18, 32):
        if (16, sy) not in crescent:
            c.px(16, sy, cwhite[3])
    c.hline(13, 18, 32, kuro[1])
    c.hline(13, 18, 33, kuro[0])
    c.hline(14, 17, 32, white[6])

    # 4. Foreground Prongs of the Forked Black Stand wrapping forward in 3/4 view
    # Upper neck fork left & right prongs jutting forward around the neck
    for px_start, is_left in ((9, True), (20, False)):
        prong = poly_set(
            w, h, [(px_start, 11), (px_start + 2, 11), (px_start + 2, 15), (px_start, 15)]
        )
        c.blit_mask(
            prong,
            lambda x, y, il=is_left: (kuro[4] if y <= 12 and il else (kuro[3] if y <= 13 else kuro[2])),
            outline_hex=kuro[0],
        )

    # Lower cradle fork hooks overlapping the bottom-left and bottom-right of moon body
    left_hook = poly_set(w, h, [(6, 33), (10, 33), (10, 37), (7, 37)])
    right_hook = poly_set(w, h, [(21, 33), (25, 33), (24, 37), (21, 37)])
    c.blit_mask(
        left_hook,
        lambda x, y: kuro[4] if y <= 34 else kuro[2],
        outline_hex=kuro[0],
    )
    c.blit_mask(
        right_hook,
        lambda x, y: kuro[3] if y <= 34 else kuro[1],
        outline_hex=kuro[0],
    )

    return c.img


def draw_sleeping_scroll_cat_statue():
    """32x32: Curled jade cat statue hugging a single ivory scroll on a square plinth,
    ears above the roll and carved tail crossing the front edge."""
    w, h = 32, 32
    c = SpriteCanvas(w, h)

    jade = PALETTE["green"]
    cream = PALETTE["cream"]
    ibushi = PALETTE["ibushi"]
    aka = PALETTE["aka"]
    asphalt = PALETTE["asphalt"]

    # 1. Opaque contact shadow beneath the square plinth
    for y in range(28, 31):
        for x in range(2, 30):
            if (x in (2, 29) and y == 30) or (y == 28 and x < 3):
                continue
            col = asphalt[1] if (x in (2, 29) or y == 30) else asphalt[0]
            c.px(x, y, col)

    # 2. Square Plinth in strict 3/4 top-down view (axis-aligned top plane + carved front face)
    plinth_top = set()
    for y in range(14, 23):
        for x in range(3, 29):
            if (x in (3, 28)) and (y in (14, 22)):
                continue
            plinth_top.add((x, y))

    plinth_front = set()
    for y in range(23, 28):
        for x in range(3, 29):
            plinth_front.add((x, y))
    for y in range(28, 30):
        for x in range(2, 30):
            if y == 28 and x in (2, 29):
                continue
            plinth_front.add((x, y))

    plinth_mask = plinth_top | plinth_front

    def plinth_color(x, y):
        # Top plane of the square pedestal (y = 14..22)
        if y <= 21:
            # Ambient shadow on stone directly under/around the curled statue
            if 6 <= x <= 26 and 15 <= y <= 21:
                return ibushi[2] if x > 18 else ibushi[3]
            return ibushi[5] if x + y < 34 else ibushi[4]
        # Crisp sunlit front bevel edge of the square plinth top slab (y = 22)
        if y == 22:
            return ibushi[6] if x < 15 else (ibushi[5] if x < 23 else ibushi[4])
        # Under-cornice shadow groove (y = 23)
        if y == 23:
            return ibushi[1]
        # Stepped base foot molding (y = 28)
        if y == 28:
            return ibushi[4] if x < 16 else ibushi[3]
        # Carved recessed front panel (y = 24..27)
        if 7 <= x <= 24 and 25 <= y <= 26:
            if y == 25 or x == 7:
                return ibushi[1]
            return ibushi[3] if x < 17 else ibushi[2]
        return ibushi[3] if x < 15 else ibushi[2]

    c.blit_mask(plinth_mask, plinth_color, outline_hex=ibushi[0])

    # 3. Curled Jade Cat Body & Haunches resting on the plinth top plane
    cat_body = (
        ellipse_set(w, h, 9.5, 14.0, 4.3, 4.8)
        | ellipse_set(w, h, 15.8, 11.8, 6.8, 4.6)
        | ellipse_set(w, h, 21.5, 15.0, 4.8, 5.5)
    )

    def body_color(x, y):
        if x + y <= 21:
            return jade[5] if x <= 10 else jade[4]
        if y <= 12 and x <= 20:
            return jade[4]
        if x >= 23 or y >= 18:
            return jade[1] if (x >= 24 and y >= 17) else jade[2]
        return jade[3] if x <= 20 else jade[2]

    c.blit_mask(cat_body, body_color, outline_hex=jade[0])
    # Carved spiral hip line on the right jade haunch
    c.px(22, 14, jade[4])
    c.px(23, 15, jade[4])
    c.px(23, 16, jade[1])
    c.px(22, 17, jade[1])

    # 4. Single Ivory Scroll held horizontally across the cat's embrace (y = 14..19)
    scroll_mask = set()
    for y in range(14, 20):
        for x in range(7, 24):
            if (x == 7 or x == 23) and (y == 14 or y == 19):
                continue
            scroll_mask.add((x, y))

    def scroll_color(x, y):
        # Left spiral rolled end (x = 7..10)
        if x <= 10:
            if x == 9 and y in (16, 17):
                return aka[2]
            if x == 8 and y == 16:
                return cream[6]
            return cream[5] if y <= 16 else cream[3]
        # Cylindrical ivory parchment shading
        if y == 15:
            return cream[6] if x <= 19 else cream[5]
        if y == 16:
            return cream[5] if x <= 18 else cream[4]
        if y == 17:
            return cream[4] if x <= 15 else cream[3]
        return cream[2]

    c.blit_mask(scroll_mask, scroll_color, outline_hex=cream[0])
    # Right scroll roller dowel tip & central crimson scroll tie ribbon
    c.px(24, 16, aka[3])
    c.px(24, 17, aka[0])
    for ry, rcol in ((15, aka[4]), (16, aka[3]), (17, aka[2]), (18, aka[1])):
        c.px(15, ry, rcol)

    # 5. Hugging Jade Front Paws draped over the upper edge of the ivory scroll
    left_paw = poly_set(w, h, [(9, 12), (12, 12), (12, 16), (10, 16), (9, 15)])
    right_paw = poly_set(w, h, [(18, 12), (21, 12), (21, 15), (20, 16), (18, 16)])

    for paw_mask, px_mid in ((left_paw, 10), (right_paw, 19)):
        for (x, y) in paw_mask:
            if y == 16 or x in (paw_mask and (9 if px_mid == 10 else 18), (12 if px_mid == 10 else 21)):
                if y >= 14:
                    c.px(x, y, jade[0])
                    continue
            if y <= 13 and x <= px_mid:
                c.px(x, y, jade[5] if px_mid == 10 else jade[4])
            elif y <= 14:
                c.px(x, y, jade[4] if px_mid == 10 else jade[3])
            else:
                c.px(x, y, jade[3] if x <= px_mid else jade[2])

    # 6. Sleeping Jade Cat Head & Pointed Ears Clearly Above the Scroll Roll
    head_oval = ellipse_set(w, h, 14.5, 9.3, 5.4, 4.4)
    left_ear = poly_set(w, h, [(10, 2), (9, 6), (13, 6)])
    right_ear = poly_set(w, h, [(19, 2), (16, 6), (20, 6)])
    head_mask = head_oval | left_ear | right_ear

    def head_color(x, y):
        # Glossy top-left carved jade forehead highlight
        if 11 <= x <= 13 and 6 <= y <= 7:
            return jade[5]
        if y <= 5:
            return jade[4] if x <= 14 else jade[3]
        if x <= 14 and y <= 10:
            return jade[4]
        if x >= 18 or y >= 12:
            return jade[2]
        return jade[3]

    c.blit_mask(head_mask, head_color, outline_hex=jade[0])

    # Crisp pointed ear tips, highlights, and recessed inner-ear hollows
    c.px(10, 2, jade[0])
    c.px(10, 3, jade[5])
    c.px(10, 4, jade[4])
    c.px(11, 4, jade[1])
    c.px(11, 5, jade[1])

    c.px(19, 2, jade[0])
    c.px(18, 3, jade[4])
    c.px(18, 4, jade[1])
    c.px(18, 5, jade[1])
    c.px(19, 4, jade[3])

    # Peaceful closed sleeping eyes & tiny carved nose above the scroll
    c.px(11, 10, jade[0])
    c.px(12, 11, jade[0])
    c.px(13, 10, jade[0])

    c.px(16, 10, jade[0])
    c.px(17, 11, jade[0])
    c.px(18, 10, jade[0])

    c.px(14, 11, jade[1])
    c.px(15, 11, jade[1])

    # 7. Carved Jade Tail sweeping from right haunch & crossing the plinth's front edge (y=22)
    tail_mask = spline_tube_set(
        w,
        h,
        [
            (23.2, 19.2, 1.9),
            (21.2, 21.8, 1.9),
            (17.5, 23.6, 1.8),
            (13.5, 24.1, 1.8),
            (11.2, 23.4, 1.9),
        ],
    )
    # Cast 1px drop shadow onto the stone plinth front face directly under the overhanging tail
    for (x, y) in tail_mask:
        if (x, y + 1) not in tail_mask and (x, y + 1) in plinth_front:
            c.px(x, y + 1, ibushi[0])

    def tail_color(x, y):
        # Specular jade glint on curled tail tip and where tail bends over the front edge
        if (10 <= x <= 12 and y <= 23) or (20 <= x <= 21 and y <= 21):
            return jade[5]
        if (x, y - 1) not in tail_mask or (x, y - 2) not in tail_mask:
            return jade[4] if x < 21 else jade[3]
        # Subtle carved jade ring bands
        if x in (15, 19):
            return jade[2]
        return jade[3] if y <= 23 else jade[2]

    c.blit_mask(tail_mask, tail_color, outline_hex=jade[0])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-carpet-slipper-bed", (48, 32), draw_carpet_slipper_bed()),
        ("fa-moonbeam-cradle-lute", (32, 48), draw_moonbeam_cradle_lute()),
        ("fa-sleeping-scroll-cat-statue", (32, 32), draw_sleeping_scroll_cat_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()