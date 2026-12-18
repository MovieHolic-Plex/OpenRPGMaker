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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {rgb for ramp in PAL.values() for rgb in ramp}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((int(x), int(y)), (rgb[0], rgb[1], rgb[2], 255))

    def erase(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((int(x), int(y)), (0, 0, 0, 0))

    def alpha_at(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((int(x), int(y)))[3]
        return 0

    def hline(self, x1, x2, y, rgb):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.px(x, y, rgb)

    def vline(self, x, y1, y2, rgb):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.px(x, y, rgb)

    def rect(self, x1, y1, x2, y2, rgb):
        self.draw.rectangle([int(x1), int(y1), int(x2), int(y2)], fill=(*rgb, 255))

    def poly(self, pts, rgb):
        self.draw.polygon([(int(x), int(y)) for x, y in pts], fill=(*rgb, 255))

    def ellipse_fill(self, cx, cy, rx, ry, rgb):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, rgb)


def in_ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def build_watercress_pan():
    """fa-garden-watercress-pan: 32x16 px shallow oval zinc pan with rooted watercress and water wedge."""
    c = SpriteCanvas(32, 16)
    st = PAL["steel"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    fo = PAL["foliage"]
    mo = PAL["moss"]
    sw = PAL["straw"]
    pv = PAL["pavement"]
    ap = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the oval pan base (shifted slightly bottom-right)
    for y in range(9, 16):
        for x in range(3, 30):
            if in_ellipse(x, y, 16.4, 11.4, 12.6, 3.6):
                c.px(x, y, pv[0])
            if in_ellipse(x, y, 16.5, 11.5, 10.6, 2.8):
                c.px(x, y, ap[0])

    # 2. Pan outer mask: top rolled rim ellipse + tapered shallow front basin wall
    cx, rim_cy = 15.5, 7.2
    rim_rx, rim_ry = 13.6, 4.3
    base_cy, base_rx, base_ry = 9.9, 11.8, 3.7

    pan_mask = [[False] * 32 for _ in range(16)]
    for y in range(16):
        for x in range(32):
            in_top = in_ellipse(x, y, cx, rim_cy, rim_rx, rim_ry)
            in_bot = in_ellipse(x, y, cx, base_cy, base_rx, base_ry)
            # Connect outer side tangents between rim_cy and base_cy
            in_mid = False
            if rim_cy <= y <= base_cy:
                t = (y - rim_cy) / (base_cy - rim_cy)
                rx_t = rim_rx * (1.0 - t) + base_rx * t
                if abs(x - cx) <= rx_t:
                    in_mid = True
            if in_top or in_bot or in_mid:
                pan_mask[y][x] = True

    # Shade shallow front wall & pan exterior first
    for y in range(16):
        for x in range(32):
            if not pan_mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < 32 and 0 <= ny < 16) or not pan_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                c.px(x, y, st[0])
            else:
                # Exterior zinc shading from top-left light
                if x < 7:
                    shade = st[4] if y <= 10 else st[3]
                elif x <= 13:
                    shade = st[5] if y == 11 else st[4]
                elif x <= 20:
                    shade = st[3] if y <= 12 else st[2]
                elif x <= 24:
                    shade = st[2]
                else:
                    shade = st[1] if y >= 10 else st[2]
                c.px(x, y, shade)

    # 3. Pan interior basin cavity (holds water wedge on right, watercress bed on left)
    cav_cx, cav_cy, cav_rx, cav_ry = 15.5, 7.4, 11.9, 3.1
    for y in range(3, 12):
        for x in range(3, 29):
            if not in_ellipse(x, y, cav_cx, cav_cy, cav_rx, cav_ry):
                continue
            # Top 1px inner back zinc wall beneath the back rolled rim
            if not in_ellipse(x, y - 1, cav_cx, cav_cy, cav_rx, cav_ry):
                # Inside-right wall catches top-left light; inside-left is shaded
                c.px(x, y, st[4] if x >= 22 else (st[3] if x >= 17 else st[2]))
            else:
                # Clear shallow water filling the pan cavity
                if x < 18:
                    wcol = gl[1]
                elif x < 20:
                    wcol = gl[2] if y <= 7 else gl[1]
                elif x < 23:
                    wcol = gl[3] if y <= 8 else gl[2]
                elif x < 26:
                    wcol = gl[4] if y <= 8 else gl[3]
                else:
                    wcol = gl[5] if y <= 7 else gl[4]
                c.px(x, y, wcol)

    # Submerged pale watercress rootlets & dark wet root shadow trailing into the water wedge
    submerged_roots = [
        (17, 7, sw[3]), (18, 7, sw[4]), (19, 8, sw[3]), (20, 8, gl[2]),
        (17, 9, sw[4]), (18, 9, sw[3]), (19, 9, mo[2]),
        (18, 6, mo[2]), (19, 6, sw[3]), (20, 7, gl[2]),
    ]
    for rx_p, ry_p, rcol in submerged_roots:
        if in_ellipse(rx_p, ry_p, cav_cx, cav_cy, cav_rx, cav_ry):
            c.px(rx_p, ry_p, rcol)

    # Crisp specular water surface glints & meniscus highlights inside the right water wedge
    c.hline(21, 23, 6, gl[6])
    c.px(24, 6, cw[5])
    c.px(25, 7, gl[6])
    c.hline(21, 22, 8, gl[5])
    c.hline(23, 24, 9, gl[6])
    c.px(26, 8, gl[5])

    # 4. Rolled zinc rim (back rim arc & overlapping front rolled rim in front of the water wedge)
    for y in range(2, 14):
        for x in range(1, 31):
            in_outer = in_ellipse(x, y, cx, rim_cy, rim_rx, rim_ry)
            in_inner = in_ellipse(x, y, cav_cx, cav_cy, cav_rx, cav_ry)
            if in_outer and not in_inner:
                # Outer silhouette of rim on top/sides
                out_top_side = False
                for dx, dy in ((-1, 0), (1, 0), (0, -1)):
                    if not pan_mask[y + dy][x + dx]:
                        out_top_side = True
                        break
                if out_top_side and y <= 8:
                    c.px(x, y, st[0])
                elif y >= 7:
                    # Front rolled rim overlapping the water wedge and front wall
                    # Check if this pixel is the underside crease of the front rolled lip
                    if not in_ellipse(x, y + 1, cx, rim_cy, rim_rx, rim_ry):
                        if pan_mask[y + 1][x]:
                            c.px(x, y, st[1] if x < 21 else st[0])
                        else:
                            c.px(x, y, st[0])
                    else:
                        if 5 <= x <= 14:
                            c.px(x, y, st[6])
                        elif 3 <= x <= 22:
                            c.px(x, y, st[5])
                        elif x <= 26:
                            c.px(x, y, st[4])
                        else:
                            c.px(x, y, st[3])
                else:
                    # Back rolled rim top bead
                    c.px(x, y, st[5] if x < 18 else (st[4] if x < 25 else st[3]))

    # Re-enforce clean outer pan outline on extreme left/right rim tips
    c.px(2, 7, st[0])
    c.px(2, 8, st[0])
    c.px(29, 7, st[0])
    c.px(29, 8, st[0])

    # 5. Rooted watercress mound crowding the left/center-left end of the pan
    cress_mask = [[False] * 32 for _ in range(16)]
    cress_blobs = [
        (6.0, 6.2, 4.2, 3.5),
        (10.0, 5.2, 4.8, 4.1),
        (14.0, 5.8, 4.3, 3.8),
        (16.8, 6.8, 2.8, 2.8),
        (8.5, 8.2, 4.6, 2.5),
        (13.2, 8.4, 4.2, 2.3),
    ]
    for y in range(1, 12):
        for x in range(2, 21):
            for bcx, bcy, brx, bry in cress_blobs:
                if in_ellipse(x, y, bcx, bcy, brx, bry):
                    cress_mask[y][x] = True
                    break

    # Trim bottom of cress slightly at front-center so front rolled zinc rim stays prominent
    for x in range(11, 21):
        cress_mask[11][x] = False
        if x >= 15:
            cress_mask[10][x] = False

    # Base dark under-foliage & outline
    for y in range(1, 12):
        for x in range(2, 21):
            if not cress_mask[y][x]:
                continue
            c.px(x, y, fo[1])

    # Crisp pale stems & root crowns emerging at the water margin
    stems = [
        (15, 6, mo[4]), (16, 7, mo[5]), (17, 7, sw[4]),
        (13, 8, mo[4]), (14, 8, mo[5]), (15, 9, sw[4]), (16, 9, sw[3]),
        (16, 5, mo[3]), (17, 6, mo[4]),
    ]
    for sx, sy, scol in stems:
        c.px(sx, sy, scol)

    # Distinct round watercress penny-leaf clusters (ordered back/right to front/top-left)
    # tier: 0 = shaded lower-right, 1 = mid, 2 = bright upper, 3 = top-left lit highlight
    round_leaves = [
        (17, 6, 0), (16, 8, 0), (14, 9, 1), (11, 9, 1), (7, 9, 1),
        (15, 4, 1), (13, 6, 2), (10, 7, 2), (5, 7, 2),
        (12, 3, 2), (8, 5, 3), (6, 4, 3), (9, 3, 3),
    ]
    for lx, ly, tier in round_leaves:
        # 1px dark tuck shadow on bottom/right of each round leaflet so clusters separate cleanly
        for dx, dy in ((0, 2), (1, 2), (2, 1), (2, 0)):
            tx, ty = lx + dx, ly + dy
            if 0 <= tx < 32 and 0 <= ty < 16 and cress_mask[ty][tx]:
                c.px(tx, ty, fo[1] if tier >= 2 else fo[0])
        # 3x2 / 3x3 rounded penny-leaf pad
        base_col = fo[2 + min(2, tier)]
        hi_col = fo[3 + min(3, tier)]
        rim_col = fo[1 + min(2, tier)]
        pad = [
            (0, 0, hi_col), (1, 0, hi_col if tier >= 2 else base_col),
            (-1, 1, hi_col if tier == 3 else base_col), (0, 1, base_col), (1, 1, rim_col),
            (0, -1, hi_col if tier >= 2 else base_col),
        ]
        for dx, dy, lcol in pad:
            px_x, px_y = lx + dx, ly + dy
            if 0 <= px_x < 32 and 0 <= px_y < 16 and cress_mask[px_y][px_x]:
                c.px(px_x, px_y, lcol)

    # Enforce dark foliage[0] outline on every cress pixel bordering transparent space
    for y in range(1, 12):
        for x in range(2, 21):
            if not cress_mask[y][x]:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < 32 and 0 <= ny < 16) or c.alpha_at(nx, ny) == 0:
                    c.px(x, y, fo[0])
                    break

    return c.img


def draw_fuchsia_leaf(c, cx, cy, orient):
    """Small pointed green fuchsia leaf outlined in foliage[0]."""
    fo = PAL["foliage"]
    if orient == "up_left":
        pts = [
            (-2, -1, fo[0]), (-1, -1, fo[0]), (0, -1, fo[0]),
            (-2, 0, fo[0]), (-1, 0, fo[6]), (0, 0, fo[5]), (1, 0, fo[0]),
            (-1, 1, fo[0]), (0, 1, fo[4]), (1, 1, fo[3]), (2, 1, fo[0]),
            (0, 2, fo[0]), (1, 2, fo[0]),
        ]
    elif orient == "up_right":
        pts = [
            (0, -1, fo[0]), (1, -1, fo[0]), (2, -1, fo[0]),
            (-1, 0, fo[0]), (0, 0, fo[5]), (1, 0, fo[4]), (2, 0, fo[0]),
            (-2, 1, fo[0]), (-1, 1, fo[4]), (0, 1, fo[3]), (1, 1, fo[0]),
            (-1, 2, fo[0]), (0, 2, fo[0]),
        ]
    elif orient == "left":
        pts = [
            (-2, 0, fo[0]), (-1, -1, fo[0]), (0, -1, fo[0]), (1, -1, fo[0]),
            (-1, 0, fo[6]), (0, 0, fo[5]), (1, 0, fo[3]), (2, 0, fo[0]),
            (-1, 1, fo[0]), (0, 1, fo[3]), (1, 1, fo[2]),
            (0, 2, fo[0]), (1, 2, fo[0]),
        ]
    else:
        pts = [
            (-1, -1, fo[0]), (0, -1, fo[0]), (1, -1, fo[0]), (2, 0, fo[0]),
            (-2, 0, fo[0]), (-1, 0, fo[4]), (0, 0, fo[4]), (1, 0, fo[3]),
            (-1, 1, fo[2]), (0, 1, fo[2]), (1, 1, fo[0]),
            (-1, 2, fo[0]), (0, 2, fo[0]),
        ]
    for dx, dy, col in pts:
        c.px(cx + dx, cy + dy, col)


def draw_fuchsia_blossom(c, cx, ty):
    """Large pendant purple bell beneath four distinct swept-back red petals."""
    rd = PAL["red"]
    ik = PAL["ink"]
    nv = PAL["navy"]
    rt = PAL["rooftile"]
    pk = PAL["pink"]

    # 1. Dangling pink stamens/pistil below the bell mouth, outlined in pink[0]
    stamen_pixels = [
        (-2, 13, pk[0]), (-1, 13, pk[4]), (0, 13, pk[3]), (1, 13, pk[4]), (2, 13, pk[0]),
        (-2, 14, pk[0]), (-1, 14, pk[5]), (0, 14, pk[4]), (1, 14, pk[5]), (2, 14, pk[0]),
        (-1, 15, pk[0]), (0, 15, pk[5]), (1, 15, pk[0]),
        (0, 16, pk[0]),
    ]
    for dx, dy, col in stamen_pixels:
        c.px(cx + dx, ty + dy, col)

    # 2. Large flared purple bell (corolla) with 3/4 dark hollow opening at bottom
    I0, I1, I2 = ik[0], ik[1], ik[2]
    N3, N4, N5 = nv[3], nv[4], nv[5]
    P1, P2, P3, P4 = pk[1], pk[2], pk[3], pk[4]
    V1 = rt[1]

    bell_rows = {
        4: [(-1, I0), (0, I2), (1, I0)],
        5: [(-2, I0), (-1, P2), (0, P1), (1, V1), (2, I0)],
        6: [(-2, I0), (-1, N4), (0, N3), (1, V1), (2, I0)],
        7: [(-3, I0), (-2, N4), (-1, N5), (0, N3), (1, V1), (2, I2), (3, I0)],
        8: [(-3, I0), (-2, N4), (-1, N5), (0, N3), (1, I2), (2, I2), (3, I0)],
        9: [(-3, I0), (-2, N4), (-1, N5), (0, V1), (1, I2), (2, I1), (3, I0)],
        10: [(-3, I0), (-2, N3), (-1, N4), (0, V1), (1, I2), (2, I1), (3, I0)],
        11: [(-3, I0), (-2, I2), (-1, I1), (0, I0), (1, I1), (2, I1), (3, I0)],
        12: [(-2, I0), (-1, P3), (0, P4), (1, P2), (2, I0)],
    }
    for dy, row in bell_rows.items():
        for dx, col in row:
            c.px(cx + dx, ty + dy, col)
    # Complete bottom outline around bell skirt lobes while keeping central stamen exit clean
    c.px(cx - 2, ty + 12, I0)
    c.px(cx + 2, ty + 12, I0)

    # 3. Four swept-back red petals (sepals) & red calyx tube above the purple bell
    R0, R1, R2, R3, R4, R5 = rd[0], rd[1], rd[2], rd[3], rd[4], rd[5]
    sepal_rows = {
        -3: [(-2, R0), (-1, R0), (1, R0), (2, R0)],
        -2: [(-3, R0), (-2, R5), (-1, R0), (1, R0), (2, R4), (3, R0)],
        -1: [(-4, R0), (-3, R0), (-2, R5), (-1, R4), (1, R3), (2, R4), (3, R0), (4, R0)],
        0: [(-4, R0), (-3, R5), (-2, R0), (-1, R4), (0, R3), (1, R3), (2, R0), (3, R4), (4, R0)],
        1: [(-4, R0), (-3, R4), (-2, R4), (-1, R5), (0, R4), (1, R3), (2, R3), (3, R3), (4, R0)],
        2: [(-3, R0), (-2, R0), (-1, R4), (0, R3), (1, R2), (2, R0), (3, R0)],
        3: [(-2, R0), (-1, R4), (0, R3), (1, R1), (2, R0)],
        4: [(-2, R0), (-1, R0), (0, R2), (1, R0), (2, R0)],
    }
    for dy, row in sepal_rows.items():
        for dx, col in row:
            c.px(cx + dx, ty + dy, col)


def build_potted_fuchsia():
    """fa-garden-potted-fuchsia: 32x32 px squat ochre pot with two opposite arching branches and fuchsia bells."""
    c = SpriteCanvas(32, 32)
    og = PAL["orange"]
    so = PAL["soil"]
    wd = PAL["wood"]
    fo = PAL["foliage"]
    pv = PAL["pavement"]
    ik = PAL["ink"]

    # 1. Soft opaque contact shadow beneath squat ochre pot
    for y in range(27, 31):
        for x in range(9, 24):
            if in_ellipse(x, y, 16.0, 28.8, 6.6, 1.9):
                c.px(x, y, pv[0])
            if in_ellipse(x, y, 16.2, 28.9, 4.9, 1.3):
                c.px(x, y, ik[0])

    # 2. Squat ochre pot in 3/4 top-down view (x = 10..21, y = 17..29)
    pot_mask = [[False] * 32 for _ in range(32)]
    for y in range(17, 30):
        for x in range(10, 22):
            # Top 3/4 rim ellipse (y = 17..21)
            if in_ellipse(x, y, 15.5, 19.3, 6.0, 2.3):
                pot_mask[y][x] = True
            # Rolled collar band (y = 19..22)
            elif 19 <= y <= 21 and 10 <= x <= 21:
                pot_mask[y][x] = True
            # Squat rounded pot belly tapering smoothly toward flat-curved base
            elif 22 <= y <= 29:
                if y <= 25:
                    half_w = 5.8
                elif y == 26:
                    half_w = 5.3
                elif y == 27:
                    half_w = 4.7
                elif y == 28:
                    half_w = 4.0
                else:
                    half_w = 2.8
                if abs(x - 15.5) <= half_w:
                    pot_mask[y][x] = True

    for y in range(17, 30):
        for x in range(10, 22):
            if not pot_mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if not pot_mask[y + dy][x + dx]:
                    is_edge = True
                    break
            if is_edge:
                c.px(x, y, og[0])
            else:
                # Squat ochre shading with rolled collar & subtle terracotta groove
                if x <= 12:
                    col = og[5] if y <= 24 else og[4]
                elif x <= 15:
                    col = og[4] if y <= 26 else og[3]
                elif x <= 18:
                    col = og[3] if y <= 26 else og[2]
                else:
                    col = og[2] if y <= 23 else og[1]
                # Under-collar shadow crease at y = 22
                if y == 22:
                    col = og[2] if x <= 14 else og[1]
                # Bright front-left rolled rim highlight at y = 21
                elif y == 21:
                    col = og[5] if x <= 15 else (og[4] if x <= 18 else og[2])
                c.px(x, y, col)

    # Dark potting soil visible inside the 3/4 top plane of the pot
    for y in range(18, 21):
        for x in range(11, 21):
            if in_ellipse(x, y, 15.5, 19.2, 4.7, 1.3):
                scol = so[1] if y == 18 else (so[2] if (x + y) % 2 == 0 else so[0])
                if x in (13, 17) and y == 19:
                    scol = so[3]
                c.px(x, y, scol)

    # 3. Back crown leaves behind the main fork
    draw_fuchsia_leaf(c, 13, 6, "up_left")
    draw_fuchsia_leaf(c, 18, 6, "up_right")
    draw_fuchsia_leaf(c, 15, 4, "up_left")
    draw_fuchsia_leaf(c, 12, 13, "left")
    draw_fuchsia_leaf(c, 19, 13, "right")

    # 4. Central woody trunk rising from soil and splitting into two opposite arching branches
    trunk_px = [
        (14, 19, wd[0]), (15, 19, wd[3]), (16, 19, wd[2]), (17, 19, wd[0]),
        (14, 18, wd[0]), (15, 18, wd[4]), (16, 18, wd[2]), (17, 18, wd[0]),
        (14, 17, wd[0]), (15, 17, wd[4]), (16, 17, wd[2]), (17, 17, wd[0]),
        (14, 16, wd[0]), (15, 16, wd[4]), (16, 16, wd[3]), (17, 16, wd[0]),
        (14, 15, wd[0]), (15, 15, wd[4]), (16, 15, wd[2]), (17, 15, wd[0]),
        (14, 14, fo[0]), (15, 14, wd[4]), (16, 14, wd[3]), (17, 14, fo[0]),
    ]
    for tx, ty_p, tcol in trunk_px:
        c.px(tx, ty_p, tcol)

    # Left arching branch: bends gracefully from central stem (15, 14) over left side down to (4, 10)
    left_arch_core = [
        (14, 13), (13, 12), (12, 10), (11, 9), (10, 8), (9, 7),
        (8, 7), (7, 7), (6, 7), (5, 8), (4, 9), (4, 10),
    ]
    # Right arching branch: bends gracefully from central stem (16, 14) over right side down to (27, 11)
    right_arch_core = [
        (17, 13), (18, 12), (19, 10), (20, 9), (21, 8), (22, 8),
        (23, 8), (24, 8), (25, 8), (26, 9), (27, 10), (27, 11),
    ]

    # Outline both arching branches in foliage[0], then draw lit green stem core
    for core in (left_arch_core, right_arch_core):
        for bx, by in core:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                c.px(bx + dx, by + dy, fo[0])
    for i, (bx, by) in enumerate(left_arch_core):
        c.px(bx, by, fo[5] if 3 <= i <= 8 else fo[4])
    for i, (bx, by) in enumerate(right_arch_core):
        c.px(bx, by, fo[4] if 3 <= i <= 8 else fo[3])

    # Foreground paired leaves along the upper crown without obscuring the two opposite arches
    draw_fuchsia_leaf(c, 10, 4, "up_left")
    draw_fuchsia_leaf(c, 21, 5, "up_right")
    draw_fuchsia_leaf(c, 14, 10, "left")
    draw_fuchsia_leaf(c, 17, 10, "right")

    # 5. Two large pendant fuchsia blossoms at the ends of the opposite branches
    draw_fuchsia_blossom(c, 4, 11)
    draw_fuchsia_blossom(c, 27, 12)

    # Re-stitch branch pedicel tips cleanly into the top of each blossom
    c.px(4, 8, fo[0])
    c.px(4, 9, fo[4])
    c.px(4, 10, fo[3])
    c.px(27, 9, fo[0])
    c.px(27, 10, fo[3])
    c.px(27, 11, fo[2])

    return c.img


def dist_to_segment(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px - x1, py - y1
    l2 = vx * vx + vy * vy
    if l2 == 0:
        return math.hypot(px - x1, py - y1), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = x1 + t * vx
    proj_y = y1 + t * vy
    return math.hypot(px - proj_x, py - proj_y), t


def build_boxwood_teapot():
    """fa-garden-boxwood-teapot: 32x32 px dark green boxwood shrub on short trunk clipped into plump teapot."""
    c = SpriteCanvas(32, 32)
    fo = PAL["foliage"]
    wd = PAL["wood"]
    pv = PAL["pavement"]
    ap = PAL["asphalt"]
    ik = PAL["ink"]

    # 1. Soft opaque contact shadow on the ground beneath the trunk & plump belly
    for y in range(27, 31):
        for x in range(8, 24):
            if in_ellipse(x, y, 15.5, 29.0, 6.8, 1.8):
                c.px(x, y, pv[0])
            if in_ellipse(x, y, 15.6, 29.0, 4.8, 1.2):
                c.px(x, y, ap[0])
            if in_ellipse(x, y, 15.6, 29.0, 3.0, 0.8):
                c.px(x, y, ik[0])

    # 2. Short exposed woody trunk with root flare (y = 23..29, x = 11..19)
    trunk_rows = {
        23: [(13, wd[0]), (14, wd[1]), (15, wd[1]), (16, wd[1]), (17, wd[0])],
        24: [(13, wd[0]), (14, wd[2]), (15, wd[1]), (16, wd[1]), (17, wd[0])],
        25: [(13, wd[0]), (14, wd[4]), (15, wd[2]), (16, wd[1]), (17, wd[0])],
        26: [(13, wd[0]), (14, wd[4]), (15, wd[3]), (16, wd[2]), (17, wd[0])],
        27: [(12, wd[0]), (13, wd[4]), (14, wd[5]), (15, wd[3]), (16, wd[2]), (17, wd[1]), (18, wd[0])],
        28: [(11, wd[0]), (12, wd[4]), (13, wd[3]), (14, wd[2]), (15, wd[3]), (16, wd[2]), (17, wd[2]), (18, wd[1]), (19, wd[0])],
        29: [(11, wd[0]), (12, wd[0]), (13, wd[0]), (15, wd[0]), (16, wd[0]), (18, wd[0]), (19, wd[0])],
    }
    for y, row in trunk_rows.items():
        for x, col in row:
            c.px(x, y, col)

    # 3. Build unified silhouette mask for the clipped boxwood teapot
    mask = [[False] * 32 for _ in range(32)]

    # Plump teapot body + flattened 3/4 top lid shoulder + round finial knob
    for y in range(2, 26):
        for x in range(1, 31):
            # Plump lower & mid belly
            if in_ellipse(x, y, 15.0, 16.2, 7.4, 7.9) and y >= 9:
                mask[y][x] = True
            # 3/4 top shoulder & clipped lid plateau
            if in_ellipse(x, y, 15.0, 10.6, 6.2, 3.2):
                mask[y][x] = True
            if in_ellipse(x, y, 15.0, 9.6, 4.7, 2.2):
                mask[y][x] = True
            # Plump round finial knob on top of lid
            if in_ellipse(x, y, 15.0, 5.2, 2.4, 2.2):
                mask[y][x] = True
            if y == 7 and 14 <= x <= 16:
                mask[y][x] = True

    # Rising spout on the left: curves outward from lower-left belly and rises to 3/4 oval spout mouth
    spout_segs = [
        (8.8, 19.0, 6.0, 17.6, 2.6, 2.2),
        (6.0, 17.6, 4.1, 14.5, 2.2, 1.9),
        (4.1, 14.5, 3.1, 10.6, 1.9, 1.7),
    ]
    for y in range(7, 23):
        for x in range(1, 11):
            for x1, y1, x2, y2, r1, r2 in spout_segs:
                d, t = dist_to_segment(x, y, x1, y1, x2, y2)
                if d <= r1 * (1.0 - t) + r2 * t:
                    mask[y][x] = True
            # Flared 3/4 oval clipped spout tip at top of rising spout
            if in_ellipse(x, y, 3.0, 9.4, 2.2, 1.5):
                mask[y][x] = True

    # Ensure crisp V-gap between rising spout neck and upper-left teapot shoulder
    for y in range(8, 14):
        for x in range(6, 8):
            if y <= 12 or x == 6:
                mask[y][x] = False
    mask[13][7] = False

    # Wide D-curved handle on the right with an unmistakable 5x7 transparent opening
    for y in range(9, 23):
        for x in range(21, 31):
            # Upper handle arch
            if 9 <= y <= 12 and 21 <= x <= 29:
                if not (y == 9 and x >= 28) and not (y == 9 and x == 21):
                    mask[y][x] = True
            # Outer vertical handle strap
            if 11 <= y <= 20 and 28 <= x <= 30:
                if not (x == 30 and y in (11, 20)):
                    mask[y][x] = True
            # Lower handle return
            if 20 <= y <= 22 and 21 <= x <= 29:
                if not (y == 22 and x >= 28):
                    mask[y][x] = True

    # Carve out wide transparent opening through the handle (5px wide x 7px tall)
    for y in range(13, 20):
        for x in range(23, 28):
            if (x, y) not in ((23, 13), (27, 13), (23, 19), (27, 19)):
                mask[y][x] = False

    # Subtle 1px outer topiary leaf tufts (keeping handle hole & spout gap untouched)
    leaf_bumps = [(13, 3), (10, 8), (8, 13), (9, 22), (20, 8), (30, 15), (26, 9)]
    for bx, by in leaf_bumps:
        mask[by][bx] = True

    # 4. Shade dark green boxwood volume with top-left light and 3/4 lid plane
    for y in range(2, 26):
        for x in range(1, 31):
            if not mask[y][x]:
                continue
            # Check 4-neighbor boundary for foliage[0] outline
            is_outline = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if not mask[y + dy][x + dx]:
                    is_outline = True
                    break
            if is_outline:
                c.px(x, y, fo[0])
                continue

            # Determine sub-part shading (dark green boxwood palette: mostly foliage[1..4], crisp [5] highlights)
            if y <= 7 and 13 <= x <= 17:
                # Lid knob (finial)
                if x <= 14 and y <= 5:
                    col = fo[5]
                elif x <= 15 and y <= 5:
                    col = fo[4]
                elif y == 6:
                    col = fo[2] if x >= 15 else fo[3]
                else:
                    col = fo[1]
            elif x <= 7:
                # Rising spout
                if y <= 10:
                    col = fo[4] if x <= 3 else fo[3]
                else:
                    # Top-left ridge of rising spout catches light; bottom-right shaded
                    col = fo[4] if (x + y * 0.45) < 10.6 else (fo[3] if (x + y * 0.45) < 12.2 else fo[2])
                    if x >= 6 and y >= 19:
                        col = fo[1]
            elif x >= 22:
                # Handle loop
                if y <= 12:
                    col = fo[4] if y == 10 else fo[2]
                elif y >= 20:
                    col = fo[3] if y == 20 else fo[1]
                else:
                    col = fo[3] if y <= 15 else fo[2]
            else:
                # Plump teapot body & 3/4 top lid plane
                nx = (x - 15.0) / 7.5
                ny = (y - 15.5) / 8.0
                light = -0.62 * nx - 0.68 * ny + 0.35
                if light > 0.62:
                    col = fo[4]
                elif light > 0.25:
                    col = fo[3]
                elif light > -0.15:
                    col = fo[2]
                else:
                    col = fo[1]
            c.px(x, y, col)

    # 5. Sculpt 3/4 clipped lid ring groove, spout opening dimple, and crisp boxwood leaf clusters
    # Elliptical clipped lid seam on the 3/4 top plane
    for y in range(8, 13):
        for x in range(10, 21):
            d_lid = ((x - 15.0) / 4.6) ** 2 + ((y - 10.2) / 2.0) ** 2
            if 0.72 <= d_lid <= 1.18 and y >= 9:
                if mask[y][x] and all(mask[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    c.px(x, y, fo[1] if x <= 16 else fo[0])
            elif d_lid < 0.72 and y >= 8:
                if mask[y][x] and all(mask[y + dy][x + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    c.px(x, y, fo[4] if x <= 15 else fo[3])

    # Cast shadow under the round lid finial knob onto the 3/4 lid top
    c.px(15, 7, fo[1])
    c.px(16, 7, fo[0])
    c.px(16, 8, fo[1])

    # Clipped spout mouth dimple in 3/4 view at top of rising spout
    c.px(2, 9, fo[0])
    c.px(3, 9, fo[1])
    c.px(2, 10, fo[4])
    c.px(3, 10, fo[4])

    # Hand-placed boxwood leaf cluster highlights & tuck crevices (staying strictly inside outline)
    leaf_accents = [
        # Finial & 3/4 lid top highlights
        (14, 4, fo[6]), (15, 4, fo[5]), (12, 9, fo[5]), (13, 9, fo[5]), (12, 10, fo[4]),
        # Spout ridge leaf tufts
        (3, 12, fo[5]), (4, 14, fo[5]), (5, 16, fo[4]),
        # Upper-left plump belly leaf clusters (highlight above dark leaf tuck)
        (10, 12, fo[5]), (11, 12, fo[5]), (11, 13, fo[2]),
        (9, 14, fo[5]), (10, 15, fo[4]), (10, 16, fo[1]),
        (13, 13, fo[4]), (14, 13, fo[4]), (14, 14, fo[2]),
        (12, 16, fo[4]), (13, 16, fo[3]), (13, 17, fo[1]),
        (16, 14, fo[3]), (17, 15, fo[1]),
        (15, 18, fo[3]), (16, 19, fo[1]),
        (11, 19, fo[3]), (12, 20, fo[1]),
        (18, 17, fo[2]), (19, 18, fo[0]),
        (18, 20, fo[2]), (14, 21, fo[2]),
        # Handle top & outer strap leaf clusters
        (24, 10, fo[5]), (26, 10, fo[5]), (25, 11, fo[2]),
        (29, 13, fo[4]), (29, 14, fo[2]), (29, 16, fo[3]), (29, 17, fo[1]),
        (25, 21, fo[3]),
    ]
    for lx, ly, lcol in leaf_accents:
        if mask[ly][lx] and all(mask[ly + dy][lx + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            c.px(lx, ly, lcol)

    return c.img


def validate_sprite(img, expected_size, sprite_id):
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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-watercress-pan", (32, 16), build_watercress_pan()),
        ("fa-garden-potted-fuchsia", (32, 32), build_potted_fuchsia()),
        ("fa-garden-boxwood-teapot", (32, 32), build_boxwood_teapot()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()