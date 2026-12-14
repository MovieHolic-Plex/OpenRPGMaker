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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = color

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0, y0, x1, y1, fill=None, outline=None):
        if fill is not None:
            self.draw.rectangle([x0, y0, x1, y1], fill=fill)
        if outline is not None:
            self.draw.rectangle([x0, y0, x1, y1], outline=outline)


def draw_shipwheel_quilt_frame():
    """48x32 px: A ship's wheel tilted back on two oak feet holds a red quilt
    taut across its center, leaving six blunt handles clear around the rim."""
    c = SpriteCanvas(48, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under oak feet, lower wheel rim & front handles
    c.hline(5, 42, 29, sh_soft)
    c.hline(7, 40, 30, sh_soft)
    c.rect(4, 28, 11, 29, fill=sh_soft)
    c.rect(36, 28, 43, 29, fill=sh_soft)
    c.rect(5, 29, 10, 29, fill=sh_dark)
    c.rect(37, 29, 42, 29, fill=sh_dark)
    c.hline(13, 34, 28, sh_soft)
    c.hline(14, 17, 28, sh_dark)
    c.hline(30, 33, 28, sh_dark)
    c.hline(18, 29, 27, sh_soft)

    # 2. Rear support struts of the two oak feet behind the tilted wheel
    for lx in (6, 39):
        c.rect(lx, 16, lx + 2, 21, fill=cedar[1], outline=cedar[0])
        c.px(lx + 1, 17, cedar[2])
        c.px(lx + 1, 18, cedar[2])

    # Helper for diagonal blunt handles (computed on left, mirrored cleanly for right)
    def paint_diagonal_handle(x0, y0, x1, y1, mirror_right=False):
        dx = x1 - x0
        dy = y1 - y0
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        # Perpendicular vector; orient toward top-left later per actual pixel
        vx, vy = -uy, ux

        inside = set()
        coords = {}
        for py in range(0, 31):
            for px in range(0, 24):
                rx = px - x0
                ry = py - y0
                along = rx * ux + ry * uy
                perp = rx * vx + ry * vy
                if -0.2 <= along <= length:
                    if along < 1.5:
                        w = 1.55
                    elif along < 2.5:
                        w = 1.7
                    else:
                        w = 2.05
                    # Flat blunt end cap with tiny corner chamfer
                    cap_limit = length - 0.30 * max(0.0, abs(perp) - 1.1)
                    if along <= cap_limit and abs(perp) <= w:
                        tx = (47 - px) if mirror_right else px
                        inside.add((tx, py))
                        coords[(tx, py)] = (along, tx, py)

        # Anchor coordinates in target space for top-left lighting vector
        ax = (47.0 - x0) if mirror_right else x0
        ay = y0
        bx = (47.0 - x1) if mirror_right else x1
        by = y1
        tux = (bx - ax) / length
        tuy = (by - ay) / length
        # Choose normal pointing toward top-left (negative x + negative y)
        tvx, tvy = -tuy, tux
        if tvx + tvy > 0:
            tvx, tvy = -tvx, -tvy

        for (tx, py) in inside:
            along, _, _ = coords[(tx, py)]
            is_edge = False
            for nx, ny in ((tx - 1, py), (tx + 1, py), (tx, py - 1), (tx, py + 1)):
                if (nx, ny) not in inside:
                    is_edge = True
                    break
            if is_edge and along > 0.7:
                c.px(tx, py, wood[0])
            else:
                light_p = (tx - ax) * tvx + (py - ay) * tvy
                if along >= length - 1.15:
                    # Blunt flat end-grain face
                    col = wood[4] if (not mirror_right and light_p >= 0) else wood[3]
                elif 1.5 <= along < 2.5:
                    # Turned collar groove
                    col = wood[4] if light_p > 0.3 else wood[2]
                else:
                    top_hi = wood[6] if not mirror_right else wood[5]
                    if light_p > 0.65:
                        col = top_hi
                    elif light_p > -0.25:
                        col = wood[5] if not mirror_right else wood[4]
                    elif light_p > -1.0:
                        col = wood[3]
                    else:
                        col = wood[1]
                c.px(tx, py, col)

    # 3. Upper-left & upper-right blunt handles (protruding behind/above rim)
    paint_diagonal_handle(15.5, 6.8, 11.8, 1.5, mirror_right=False)
    paint_diagonal_handle(15.5, 6.8, 11.8, 1.5, mirror_right=True)

    # 4. Left & right horizontal blunt handles (clear at 180 deg and 0 deg)
    # Left handle: x=1..9, y=12..16
    c.vline(1, 13, 15, wood[0])
    for x in range(2, 10):
        c.px(x, 12, wood[0])
        c.px(x, 16, wood[0])
        if x == 2:
            # Blunt chamfered cap highlight
            c.px(x, 13, wood[6])
            c.px(x, 14, wood[5])
            c.px(x, 15, wood[3])
        elif x in (3, 4, 5):
            # Chunky blunt cylinder head
            c.px(x, 13, wood[6])
            c.px(x, 14, wood[5])
            c.px(x, 15, wood[2])
        elif x == 6:
            # Turned collar ring
            c.px(x, 13, wood[4])
            c.px(x, 14, wood[3])
            c.px(x, 15, wood[1])
        else:
            # Neck entering wheel rim
            c.px(x, 13, wood[5])
            c.px(x, 14, wood[4])
            c.px(x, 15, wood[2])

    # Right handle: x=38..46, y=12..16
    c.vline(46, 13, 15, wood[0])
    for x in range(38, 46):
        c.px(x, 12, wood[0])
        c.px(x, 16, wood[0])
        if x == 45:
            c.px(x, 13, wood[4])
            c.px(x, 14, wood[3])
            c.px(x, 15, wood[1])
        elif x in (42, 43, 44):
            c.px(x, 13, wood[5])
            c.px(x, 14, wood[4])
            c.px(x, 15, wood[2])
        elif x == 41:
            c.px(x, 13, wood[3])
            c.px(x, 14, wood[2])
            c.px(x, 15, wood[1])
        else:
            c.px(x, 13, wood[4])
            c.px(x, 14, wood[3])
            c.px(x, 15, wood[1])

    # 5. Tilted Ship's Wheel Rim (3D front depth + top foreshortened plane)
    cx, cy = 23.5, 13.5
    rx_out, ry_out = 15.2, 8.6
    rx_in, ry_in = 11.2, 5.7
    rim_depth = 3

    def in_outer(px, py, cy_off=0.0):
        return ((px - cx) / rx_out) ** 2 + ((py - (cy + cy_off)) / ry_out) ** 2 <= 1.0

    def in_inner(px, py, cy_off=0.0):
        return ((px - cx) / rx_in) ** 2 + ((py - (cy + cy_off)) / ry_in) ** 2 <= 1.0

    # Front 3D cylinder depth of the wooden wheel rim
    wall_pixels = set()
    for py in range(4, 28):
        for px in range(7, 41):
            for dz in range(1, rim_depth + 1):
                if in_outer(px, py, dz) and not in_outer(px, py, 0.0):
                    wall_pixels.add((px, py))
                    break

    for (px, py) in wall_pixels:
        if (px, py + 1) not in wall_pixels and not in_outer(px, py + 1, 0.0):
            c.px(px, py, wood[0])
        elif px - 1 < 7 or ((px - 1, py) not in wall_pixels and not in_outer(px - 1, py, 0.0)):
            c.px(px, py, wood[0])
        elif px + 1 > 40 or ((px + 1, py) not in wall_pixels and not in_outer(px + 1, py, 0.0)):
            c.px(px, py, wood[0])
        else:
            if px < 19:
                c.px(px, py, wood[4] if py < 22 else wood[3])
            elif px < 28:
                c.px(px, py, wood[3] if py < 23 else wood[2])
            else:
                c.px(px, py, wood[2] if py < 22 else wood[1])

    # Top plane of wooden wheel rim
    top_rim = set()
    for py in range(4, 24):
        for px in range(7, 41):
            if in_outer(px, py, 0.0) and not in_inner(px, py, 0.0):
                top_rim.add((px, py))

    for (px, py) in top_rim:
        outer_edge = False
        inner_edge = False
        for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if not in_outer(nx, ny, 0.0):
                outer_edge = True
            if in_inner(nx, ny, 0.0):
                inner_edge = True
        if outer_edge:
            c.px(px, py, wood[0])
        elif inner_edge:
            c.px(px, py, wood[0] if py < 14 else wood[1])
        else:
            # Top-left lighting across curved wooden wheel face
            angle_score = (cx - px) / rx_out + (cy - py) / ry_out
            if angle_score > 0.75:
                col = wood[6]
            elif angle_score > 0.15:
                col = wood[5]
            elif angle_score > -0.55:
                col = wood[4]
            else:
                col = wood[3]
            # Subtle curved wood-grain texture
            ring_d = math.hypot((px - cx) / rx_out, (py - cy) / ry_out)
            if 0.83 < ring_d < 0.89 and (px + py) % 3 == 0 and col != wood[6]:
                col = wood[5] if angle_score > -0.2 else wood[3]
            c.px(px, py, col)

    # Brass spoke/handle pin rivets around the wooden rim
    brass_pins = [(10, 14), (37, 14), (16, 7), (31, 7), (17, 20), (30, 20)]
    for bx, by in brass_pins:
        c.px(bx, by, yellow[4])
        if bx < 24:
            c.px(bx + 1, by, yellow[2])
        else:
            c.px(bx - 1, by, yellow[2])

    # 6. Taut Red Quilt stretched across the inner wheel center
    quilt_pixels = set()
    for py in range(7, 21):
        for px in range(12, 36):
            if in_inner(px, py, 0.0):
                quilt_pixels.add((px, py))

    # Inner wooden frame lip at the back top of the opening (3/4 recess depth)
    for (px, py) in sorted(quilt_pixels):
        if (px, py - 1) not in quilt_pixels:
            c.px(px, py, wood[2] if px < 25 else wood[1])
        else:
            edge = False
            for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if (nx, ny) not in quilt_pixels or (nx, ny - 1) not in quilt_pixels:
                    if (nx, ny) not in quilt_pixels:
                        edge = True
            if edge or (px, py - 2) not in quilt_pixels:
                c.px(px, py, red[0])
            else:
                # Quilted diamond patchwork pattern stretched drum-taut
                u = px + py
                v = px - py + 40
                on_seam = (u % 5 == 0) or (v % 5 == 0)
                patch_parity = ((u // 5) + (v // 5)) % 2
                light = (cx - px) * 0.06 + (cy - py) * 0.11

                if on_seam:
                    if light > 0.35:
                        col = red[2]
                    else:
                        col = red[1]
                else:
                    # Center puff highlight inside each quilted diamond
                    in_puff = (u % 5 in (2, 3)) and (v % 5 in (2, 3))
                    if patch_parity == 0:
                        if in_puff and light > -0.1:
                            col = red[5] if light > 0.25 else red[4]
                        elif light > 0.2:
                            col = red[4]
                        elif light > -0.45:
                            col = red[3]
                        else:
                            col = red[2]
                    else:
                        if in_puff and light > 0.0:
                            col = red[4]
                        elif light > 0.25:
                            col = red[3]
                        elif light > -0.4:
                            col = red[2]
                        else:
                            col = red[1]
                c.px(px, py, col)

    # Taut cream lacing stitches fastening the red quilt around the inner rim
    lace_ties = [
        (14, 12), (14, 15), (17, 10), (21, 9), (26, 9), (30, 10),
        (33, 12), (33, 15), (30, 17), (26, 18), (21, 18), (17, 17),
    ]
    for lx, ly in lace_ties:
        c.px(lx, ly, cream[5] if lx < 26 else cream[4])

    # 7. Front-lower blunt handles (clear at ~115 deg and ~65 deg between the two oak feet)
    paint_diagonal_handle(17.2, 21.2, 14.3, 27.2, mirror_right=False)
    paint_diagonal_handle(17.2, 21.2, 14.3, 27.2, mirror_right=True)

    # 8. Two sturdy honey-oak stand feet (left x=4..10, right x=37..43) cradling the wheel
    def draw_oak_foot(x_start, is_left):
        # Upper cradle post + steel bracket clamping onto the wheel
        bx0 = x_start + 2 if is_left else x_start + 1
        bx1 = x_start + 5 if is_left else x_start + 4
        c.rect(bx0, 19, bx1, 22, fill=cedar[3], outline=cedar[0])
        # Steel mounting strap & rivet
        sx = bx0 + 1 if is_left else bx1 - 2
        c.px(sx, 20, steel[5] if is_left else steel[4])
        c.px(sx + 1, 20, steel[3])
        c.px(sx, 21, steel[2])
        c.px(sx + 1, 21, steel[0])

        # Forward-stepping oak foot block (3/4 top plane y=22..24, front face y=25..28)
        fx0, fx1 = x_start, x_start + 6
        c.hline(fx0 + 1, fx1 - 1, 21, cedar[0])
        # Top plane of oak foot
        for py in (22, 23):
            c.px(fx0, py, cedar[0])
            c.px(fx1, py, cedar[0])
            for px in range(fx0 + 1, fx1):
                if is_left:
                    col = cedar[6] if (py == 22 and px <= fx0 + 3) else cedar[5]
                else:
                    col = cedar[5] if (py == 22 and px <= fx0 + 3) else cedar[4]
                c.px(px, py, col)
        # Front bevel edge at y=24
        c.px(fx0, 24, cedar[0])
        c.px(fx1, 24, cedar[0])
        for px in range(fx0 + 1, fx1):
            c.px(px, 24, cedar[5] if is_left else cedar[4])

        # Front vertical oak face (y=25..28) with carved arch notch at base
        for py in range(25, 29):
            c.px(fx0, py, cedar[0])
            c.px(fx1, py, cedar[0])
            for px in range(fx0 + 1, fx1):
                rel = px - fx0
                if is_left:
                    col = cedar[4] if rel <= 2 else (cedar[3] if rel <= 4 else cedar[2])
                else:
                    col = cedar[3] if rel <= 2 else (cedar[2] if rel <= 4 else cedar[1])
                # Vertical oak grain streak
                if rel == 2 and py in (26, 27):
                    col = cedar[3] if is_left else cedar[2]
                c.px(px, py, col)

        # Bottom outline with carved arch step in middle
        c.hline(fx0 + 1, fx1 - 1, 29, cedar[0])
        c.px(fx0 + 3, 28, cedar[0])
        c.px(fx0 + 3, 29, sh_dark)

    draw_oak_foot(4, is_left=True)
    draw_oak_foot(37, is_left=False)

    return c.img


def draw_ship_biscuit_dog_bed():
    """32x32 px: A shallow square biscuit tin has a low scoop cut into its blue
    front and a thick cream cushion punched with four biscuit dimples."""
    c = SpriteCanvas(32, 32)
    blue = PAL["blue"]
    cream = PAL["cream"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Soft opaque contact shadow on floor (y=29..30)
    c.hline(3, 28, 29, sh_dark)
    c.px(2, 29, sh_soft)
    c.px(29, 29, sh_soft)
    c.hline(4, 27, 30, sh_soft)

    # 2. Back & Side Rolled Rim of the Square Blue Biscuit Tin (top plane y=6..15)
    # Outer back edge y=6, rounded corners at x=2..29
    c.hline(4, 27, 6, blue[0])
    c.px(3, 7, blue[0])
    c.px(28, 7, blue[0])

    # Gleaming top-left rolled metal back lip (y=7)
    c.hline(4, 15, 7, blue[5])
    c.hline(16, 23, 7, blue[4])
    c.hline(24, 27, 7, blue[3])

    # Left and Right side rolled rims (y=8..15)
    for y in range(8, 16):
        # Left side wall rim
        c.px(2, y, blue[0])
        c.px(3, y, blue[5] if y <= 12 else blue[4])
        c.px(4, y, blue[1])
        # Right side wall rim
        c.px(27, y, blue[1])
        c.px(28, y, blue[3] if y <= 11 else blue[2])
        c.px(29, y, blue[0])

    # 3. Thick Cream Biscuit Cushion (top plane y=7..15, plus thick front face y=16..21)
    # Top surface of the plush square ship-biscuit cushion (x=4..27, y=7..15)
    for y in range(8, 16):
        for x in range(5, 27):
            # Pillowy top-left lit gradient
            if y == 8:
                col = cream[6] if x <= 17 else cream[5]
            elif x == 5:
                col = cream[6] if y <= 13 else cream[5]
            elif x == 26:
                col = cream[3]
            elif y == 15:
                col = cream[5] if x <= 15 else cream[4]
            else:
                if x + y <= 23:
                    col = cream[5]
                elif x + y <= 33:
                    col = cream[4]
                else:
                    col = cream[3]
            c.px(x, y, col)

    # Rounded biscuit corners & subtle crimped edge pips inside the tin corners
    c.px(5, 8, cream[3])
    c.px(26, 8, cream[2])
    c.px(5, 15, cream[3])
    c.px(26, 15, cream[2])
    for gx in (8, 12, 16, 20, 24):
        c.px(gx, 8, cream[4] if gx > 16 else cream[5])

    # Four crisp biscuit dimples punched in a 2x2 grid on the cushion top
    dimple_origins = [(10, 9), (20, 9), (10, 12), (20, 12)]
    for dx, dy in dimple_origins:
        # Recessed punch (dark top-left shadow inside hole, warm mid bottom-right)
        c.px(dx, dy, cream[0])
        c.px(dx + 1, dy, cream[1])
        c.px(dx, dy + 1, cream[1])
        c.px(dx + 1, dy + 1, cream[2])
        # Soft bevel entering top/left of dimple & bright catchlight on bottom/right rim
        c.px(dx, dy - 1, cream[3])
        c.px(dx - 1, dy, cream[3])
        c.px(dx + 1, dy + 2, cream[6])
        c.px(dx + 2, dy + 1, cream[6])
        c.px(dx, dy + 2, cream[5])

    # Exposed thick front face of the cream cushion inside the front scoop (x=9..22, y=16..21)
    for y in range(16, 22):
        for x in range(9, 23):
            if y == 16:
                # Rounded front-top crown of the thick cushion
                col = cream[6] if x <= 14 else (cream[5] if x <= 19 else cream[4])
            elif y == 17:
                col = cream[5] if x <= 13 else (cream[4] if x <= 19 else cream[3])
            elif y == 18:
                # Subtle horizontal biscuit center-seam crease across the thick cushion edge
                col = cream[3] if x <= 15 else cream[2]
            elif y == 19:
                col = cream[4] if x <= 14 else (cream[3] if x <= 19 else cream[2])
            elif y == 20:
                col = cream[2] if x <= 16 else cream[1]
            else:
                # Deep tuck outline resting on the tin scoop lip at y=21
                col = cream[0]
            c.px(x, y, col)

    # 4. Blue Tin Front Face (y=16..28) with Low U-Shaped Scoop Cutout (x=9..22, y=16..21)
    for y in range(16, 29):
        for x in range(2, 30):
            # Skip inside the low front scoop opening (with rounded bottom corners)
            in_scoop = (9 <= x <= 22 and y <= 21) and not (y == 21 and x in (9, 22))
            if in_scoop:
                continue

            # Outer silhouette outline of the blue tin front
            if y == 28:
                if x in (2, 29):
                    continue
                c.px(x, y, blue[0])
                continue
            if x in (2, 29):
                c.px(x, y, blue[0])
                continue

            # Top rolled front rim on left & right pillars (y=16)
            if y == 16 and (x <= 8 or x >= 23):
                if x == 8 or x == 23:
                    c.px(x, y, blue[0])
                elif x <= 7:
                    c.px(x, y, blue[5] if x <= 6 else blue[4])
                else:
                    c.px(x, y, blue[4] if x <= 25 else blue[3])
                continue

            # Rolled metal trim framing the vertical sides & curved bottom of the low scoop
            if y <= 21 and x == 8:
                c.px(x, y, blue[4] if y < 21 else blue[5])
                c.px(x - 1, y, blue[2])
                continue
            if y <= 21 and x == 23:
                c.px(x, y, blue[0])
                continue
            if y == 21 and x in (9, 22):
                c.px(x, y, blue[4] if x == 9 else blue[3])
                continue
            if y == 22 and 9 <= x <= 22:
                # Gleaming rolled metal lip across the bottom of the low front scoop
                c.px(x, y, blue[5] if x <= 16 else blue[4])
                continue

            # Main vertical blue tin front face shading (top-left lit)
            if x == 3:
                col = blue[4]
            elif x <= 8:
                col = blue[3]
            elif x <= 18:
                col = blue[3] if y <= 25 else blue[2]
            elif x <= 26:
                col = blue[2]
            else:
                col = blue[1]
            c.px(x, y, col)

    # Crisp dark blue shadow line directly beneath the rolled front rims + embossed tin panel detail
    c.hline(4, 7, 17, blue[1])
    c.hline(24, 27, 17, blue[1])
    c.hline(9, 22, 23, blue[1])
    # Embossed rectangular tin trim on left panel, right panel, and low front threshold
    c.rect(4, 19, 6, 25, outline=blue[2])
    c.vline(4, 19, 25, blue[4])
    c.hline(4, 6, 19, blue[4])

    c.rect(25, 19, 27, 25, outline=blue[1])
    c.vline(25, 19, 25, blue[3])

    c.hline(9, 22, 25, blue[4])
    c.hline(9, 22, 26, blue[1])

    return c.img


def draw_cutlass_leg_card_chair():
    """32x32 px: Two broad silver cutlass shapes form the curved side legs of a
    red card chair, with a black spade-shaped back rising behind the seat."""
    c = SpriteCanvas(32, 32)
    kuro = PAL["kuro"]
    red = PAL["red"]
    steel = PAL["steel"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Ground contact shadow under cutlass leg tips and chair frame
    c.hline(6, 25, 29, sh_soft)
    c.hline(7, 24, 30, sh_soft)
    c.rect(6, 29, 9, 30, fill=sh_dark)
    c.rect(22, 29, 25, 30, fill=sh_dark)
    c.hline(8, 23, 27, sh_soft)
    c.hline(9, 22, 28, sh_soft)
    c.rect(9, 26, 11, 27, fill=sh_dark)
    c.rect(20, 26, 22, 27, fill=sh_dark)

    # 2. Subtle dark steel rear leg tips peeking beneath back seat corners for 3D stability
    for rx in (9, 21):
        c.rect(rx, 24, rx + 1, 26, fill=steel[1])
        c.px(rx, 24, steel[2])
        c.px(rx, 26, steel[0])
        c.px(rx + 1, 26, steel[0])

    # 3. Black Spade-Shaped Back rising behind the seat (y=1..14, x=8..23)
    spade_rows = {
        1: [(15, 16)],
        2: [(14, 17)],
        3: [(13, 18)],
        4: [(11, 20)],
        5: [(10, 21)],
        6: [(9, 22)],
        7: [(8, 23)],
        8: [(8, 23)],
        9: [(8, 23)],
        10: [(8, 23)],
        11: [(9, 12), (14, 17), (19, 22)],
        12: [(10, 11), (14, 17), (20, 21)],
        13: [(13, 18)],
        14: [(12, 19)],
    }
    spade_mask = set()
    for y, spans in spade_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                spade_mask.add((x, y))

    for (x, y) in spade_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in spade_mask:
                is_edge = True
                break
        if is_edge:
            c.px(x, y, kuro[0])
        else:
            # 3/4 top-left bevel along upper rim of the thick black spade backrest
            if (x, y - 2) not in spade_mask and y <= 8:
                col = kuro[4] if x <= 15 else kuro[2]
            elif (x - 2, y) not in spade_mask and x <= 13 and y <= 10:
                col = kuro[3]
            elif 10 <= x <= 15 and 5 <= y <= 9:
                col = kuro[2]
            else:
                col = kuro[1]
            c.px(x, y, col)

    # Specular sheen on the upper-left curve of the black spade
    c.px(11, 6, kuro[3])
    c.px(10, 7, kuro[3])
    c.px(10, 8, kuro[3])

    # 4. Red Card Chair Seat (strict 3/4 view: top cushion plane y=14..20, front face y=21..23)
    # Back top edge of red cushion at y=14
    c.hline(9, 22, 14, red[0])

    # Plush top plane of red seat (y=15..20, x=8..23)
    for y in range(15, 21):
        for x in range(8, 24):
            if y == 15:
                col = red[4] if x <= 16 else red[3]
            elif y == 20:
                # Rounded front crown of the red seat cushion
                col = red[5] if x <= 12 else (red[4] if x <= 19 else red[3])
            else:
                if x <= 13 and y <= 17:
                    col = red[4]
                elif x <= 19:
                    col = red[3]
                else:
                    col = red[2]
            c.px(x, y, col)

    # Top-left highlight sheen & two upholstered card-chair button tufts on seat top
    c.hline(9, 13, 16, red[5])
    c.px(9, 17, red[5])
    for tx in (12, 19):
        c.px(tx, 17, red[1])
        c.px(tx + 1, 18, red[5] if tx == 12 else red[4])

    # Front vertical cushion apron / skirt (y=21..23, x=8..23)
    for x in range(8, 24):
        c.px(x, 21, red[3] if x <= 13 else (red[2] if x <= 19 else red[1]))
        c.px(x, 22, red[2] if x <= 14 else red[1])
        c.px(x, 23, red[0])

    # 5. Two Broad Silver Cutlass Shapes forming the curved side legs (left & right)
    # Left Hilt & Open Curved Silver D-Guard (x=1..8, y=11..15)
    c.px(3, 11, steel[0])
    c.px(4, 11, steel[5])
    c.px(5, 11, steel[6])
    c.px(6, 11, steel[0])
    for y in (12, 13, 14):
        c.px(1, y, steel[0])
        c.px(2, y, steel[6] if y <= 13 else steel[5])
        # (3, y) and (4, y) remain transparent inside the curved D-guard knuckle bow
        c.px(5, y, steel[4] if y != 13 else steel[3])
        c.px(6, y, steel[2] if y != 13 else steel[1])
        c.px(7, y, steel[0])
    c.px(8, 14, steel[0])  # Upturned inner quillon tip

    # Left horizontal cutlass crossguard (y=15, x=1..8)
    left_guard = [steel[0], steel[6], steel[6], steel[5], steel[5], steel[4], steel[3], steel[0]]
    for i, col in enumerate(left_guard):
        c.px(1 + i, 15, col)

    # Right Hilt & Open Curved Silver D-Guard (mirrored at x=23..30, y=11..15, top-left lit)
    c.px(25, 11, steel[0])
    c.px(26, 11, steel[5])
    c.px(27, 11, steel[4])
    c.px(28, 11, steel[0])
    for y in (12, 13, 14):
        c.px(24, y, steel[0])
        c.px(25, y, steel[4] if y != 13 else steel[3])
        c.px(26, y, steel[2] if y != 13 else steel[1])
        # (27, y) and (28, y) remain transparent inside the curved D-guard knuckle bow
        c.px(29, y, steel[4] if y <= 13 else steel[3])
        c.px(30, y, steel[0])
    c.px(23, 14, steel[0])  # Upturned inner quillon tip

    # Right horizontal cutlass crossguard (y=15, x=23..30)
    right_guard = [steel[0], steel[5], steel[5], steel[4], steel[4], steel[3], steel[2], steel[0]]
    for i, col in enumerate(right_guard):
        c.px(23 + i, 15, col)

    # Broad Curved Silver Cutlass Blades (y=16..29) forming the sweeping left & right chair legs
    # Each entry: (y, x_start_left, left_shades_indices, right_shades_indices_left_to_right)
    blade_rows = [
        (16, 2, [0, 5, 4, 2, 3, 0], [0, 4, 2, 3, 4, 0]),
        (17, 2, [0, 6, 5, 2, 4, 0], [0, 5, 2, 4, 5, 0]),
        (18, 1, [0, 6, 5, 4, 2, 3, 0], [0, 5, 3, 2, 4, 5, 0]),
        (19, 1, [0, 6, 6, 4, 2, 3, 0], [0, 5, 4, 2, 5, 5, 0]),
        (20, 1, [0, 6, 5, 4, 2, 3, 0], [0, 5, 3, 2, 4, 5, 0]),
        (21, 1, [0, 5, 5, 3, 2, 3, 0], [0, 4, 3, 2, 4, 4, 0]),
        (22, 2, [0, 6, 5, 3, 2, 0], [0, 4, 2, 3, 5, 0]),
        (23, 2, [0, 6, 5, 4, 2, 3, 0], [0, 4, 2, 3, 4, 5, 0]),
        (24, 3, [0, 6, 5, 3, 2, 0], [0, 4, 2, 3, 5, 0]),
        (25, 3, [0, 5, 5, 4, 2, 0], [0, 3, 3, 4, 4, 0]),
        (26, 4, [0, 6, 5, 3, 0], [0, 4, 4, 5, 0]),
        (27, 5, [0, 6, 4, 0], [0, 3, 5, 0]),
        (28, 6, [0, 5, 0], [0, 4, 0]),
        (29, 7, [0, 0], [0, 0]),
    ]
    for y, xl, l_idx, r_idx in blade_rows:
        width = len(l_idx)
        for i, idx in enumerate(l_idx):
            c.px(xl + i, y, steel[idx])
        xr_start = 31 - (xl + width - 1)
        for i, idx in enumerate(r_idx):
            c.px(xr_start + i, y, steel[idx])

    return c.img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-shipwheel-quilt-frame", (48, 32), draw_shipwheel_quilt_frame),
        ("fa-ship-biscuit-dog-bed", (32, 32), draw_ship_biscuit_dog_bed),
        ("fa-cutlass-leg-card-chair", (32, 32), draw_cutlass_leg_card_chair),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()