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
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.px = self.img.load()

    def set_px(self, x, y, rgb):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = (rgb[0], rgb[1], rgb[2], 255)

    def clear_px(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = (0, 0, 0, 0)

    def get_px(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px[ix, iy]
        return (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, rgb):
        self.draw.rectangle([int(x0), int(y0), int(x1), int(y1)], fill=(*rgb, 255))

    def poly(self, pts, rgb):
        self.draw.polygon([(int(x), int(y)) for x, y in pts], fill=(*rgb, 255))

    def line(self, x0, y0, x1, y1, rgb):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, rgb)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_ellipse(self, cx, cy, rx, ry, rgb):
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.set_px(x, y, rgb)


def quad_bezier(p0, p1, p2, steps=48):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def tube_pixels(pts, r0, r1, w, h):
    info = {}
    n = max(1, len(pts) - 1)
    for idx, (cx, cy) in enumerate(pts):
        t = idx / n
        r = r0 + (r1 - r0) * t
        x0 = max(0, int(math.floor(cx - r - 1)))
        x1 = min(w - 1, int(math.ceil(cx + r + 1)))
        y0 = max(0, int(math.floor(cy - r - 1)))
        y1 = min(h - 1, int(math.ceil(cy + r + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = x - cx
                dy = y - cy
                d2 = dx * dx + dy * dy
                if d2 <= r * r:
                    prev = info.get((x, y))
                    if prev is None or d2 < prev[0]:
                        info[(x, y)] = (d2, dx / max(0.5, r), dy / max(0.5, r), t)
    return info


def is_boundary(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Invalid alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Color {(r, g, b)} not in locked palette at pixel index {idx}")


def draw_sycamore_corner_desk():
    w, h = 48, 32
    c = SpriteCanvas(w, h)
    ink = PAL["ink"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    fw = PAL["floorwood"]
    yel = PAL["yellow"]

    # 1. Opaque contact shadow on floor under root pedestal and cantilevered wing
    c.fill_ellipse(12.5, 28.4, 10.2, 2.2, ink[1])
    c.fill_ellipse(12.5, 28.4, 8.6, 1.5, ink[0])
    c.fill_ellipse(29.0, 27.6, 11.5, 1.7, ink[1])
    c.fill_ellipse(28.0, 27.7, 9.0, 1.0, ink[0])

    # 2. Gnarled root pedestal supporting the bulbous seed end on the left
    roots = [
        (quad_bezier((9.0, 15.0), (6.5, 22.5), (3.0, 28.0)), 2.2, 1.0),
        (quad_bezier((10.5, 15.0), (9.5, 23.0), (7.5, 29.0)), 2.4, 1.1),
        (quad_bezier((12.5, 15.0), (13.8, 23.0), (16.0, 29.0)), 2.4, 1.1),
        (quad_bezier((14.0, 16.0), (17.5, 23.0), (22.0, 28.0)), 2.1, 1.0),
        (quad_bezier((13.5, 17.5), (20.0, 15.5), (27.5, 16.0)), 1.9, 0.95),
    ]
    root_masks = [tube_pixels(pts, r0, r1, w, h) for pts, r0, r1 in roots]
    root_union = set()
    for rm in root_masks:
        root_union.update(rm.keys())
    for y in range(15, 24):
        for x in range(8, 16):
            if ((x - 11.8) / 4.2) ** 2 + ((y - 19.0) / 4.8) ** 2 <= 1.0:
                root_union.add((x, y))

    for (x, y) in sorted(root_union):
        if is_boundary(root_union, x, y, w, h):
            c.set_px(x, y, wood[0])
            continue
        best_i = -1
        best_d2 = 999.0
        best_nx, best_ny = 0.0, 0.0
        for idx, rm in enumerate(root_masks):
            if (x, y) in rm:
                d2, nx, ny, _ = rm[(x, y)]
                if d2 < best_d2:
                    best_d2 = d2
                    best_i = idx
                    best_nx, best_ny = nx, ny
        # Crevice shading between intertwined root strands
        second_close = False
        for idx, rm in enumerate(root_masks):
            if idx != best_i and (x, y) in rm and rm[(x, y)][0] < best_d2 + 0.45:
                second_close = True
                break
        if y <= 18:
            c.set_px(x, y, darkwood[1] if x > 12 else wood[1])
        elif second_close:
            c.set_px(x, y, wood[1])
        else:
            lit = -(0.65 * best_nx + 0.55 * best_ny) - 0.03 * (x - 9)
            if lit > 0.35:
                c.set_px(x, y, wood[5] if y > 21 else wood[4])
            elif lit > 0.02:
                c.set_px(x, y, wood[4])
            elif lit > -0.28:
                c.set_px(x, y, wood[3])
            else:
                c.set_px(x, y, wood[2])

    # Extra bark highlights on front-left knees of roots
    for bx, by in ((5, 25), (6, 24), (9, 23), (9, 24), (8, 26), (13, 23), (14, 25)):
        if (bx, by) in root_union and not is_boundary(root_union, bx, by, w, h):
            c.set_px(bx, by, wood[6] if bx <= 9 else wood[5])

    # 3. Sloping honey-colored maple seed wing desktop + corner cutout + upward curling tip
    yt_map = {}
    yb_map = {}
    for x in range(4, 41):
        if x <= 14:
            # Bulbous seed corner return on left
            dx = (x - 10.0) / 5.8
            yt = int(round(5.6 + 3.4 * max(0.0, (12.0 - x) / 8.0) ** 1.5))
            yb = int(round(19.3 - 3.6 * (dx * dx)))
        elif x <= 23:
            # Corner-desk inner seating curve along front, raised dorsal rib along back
            t = (x - 14.0) / 9.0
            yt = int(round(5.3 - 1.3 * math.sin(t * math.pi * 0.7)))
            yb = int(round(18.5 - 3.0 * math.sin(t * math.pi * 0.65)))
        elif x <= 34:
            # Broad maple samara wing blade sloping down-right
            t = (x - 23.0) / 11.0
            yt = int(round(4.3 + 2.5 * t))
            yb = int(round(15.8 + 0.8 * math.sin(t * math.pi) - 0.6 * t))
        else:
            # Tapering toward narrow right tip
            t = (x - 34.0) / 6.0
            yt = int(round(6.8 - 0.4 * t))
            yb = int(round(15.2 - 3.4 * t))
        yt_map[x] = yt
        yb_map[x] = yb

    top_plane = set()
    front_face = set()
    for x, yt in yt_map.items():
        yb = yb_map[x]
        for y in range(yt, yb + 1):
            top_plane.add((x, y))
        # 2-3px front thickness / apron for clear 3/4 depth
        thick = 3 if x <= 15 else 2
        for y in range(yb + 1, yb + thick + 1):
            front_face.add((x, y))

    # Upward-curling narrow tip at right (x = 38..45, y = 2..13)
    curl_pts = (
        quad_bezier((38.0, 10.0), (43.2, 9.2), (44.0, 5.5), 24)
        + quad_bezier((44.0, 5.5), (44.0, 2.5), (41.2, 2.8), 20)
        + quad_bezier((41.2, 2.8), (39.5, 3.3), (40.3, 5.2), 16)
    )
    curl_info = tube_pixels(curl_pts, 2.3, 1.05, w, h)
    curl_set = set(curl_info.keys())

    desk_all = top_plane | front_face | curl_set

    # Shade front apron / thickness first
    for (x, y) in sorted(front_face):
        yb = yb_map[x]
        if is_boundary(desk_all, x, y, w, h):
            c.set_px(x, y, fw[0])
        else:
            if x <= 14:
                c.set_px(x, y, fw[3] if y == yb + 1 else fw[2])
            elif x <= 28:
                c.set_px(x, y, fw[3] if y == yb + 1 else fw[1])
            else:
                c.set_px(x, y, fw[2] if y == yb + 1 else fw[1])

    # Shade broad sloping honey wing top surface
    for (x, y) in sorted(top_plane):
        yt = yt_map[x]
        yb = yb_map[x]
        if is_boundary(desk_all, x, y, w, h):
            c.set_px(x, y, yel[0] if (y == yt and x < 34) else fw[0])
            continue
        # Thickened dorsal leading-edge rib along the back of the maple wing
        if x >= 12 and y <= yt + 2:
            if y == yt + 1:
                c.set_px(x, y, yel[5] if x < 28 else yel[4])
            else:
                c.set_px(x, y, yel[3] if x < 30 else fw[4])
            continue
        if x >= 13 and y == yt + 3:
            c.set_px(x, y, fw[4] if x < 28 else fw[3])
            continue

        # Sloping honey-amber top gradient (top-left brighter, right/lower warmer)
        slope_val = (x - 12) * 0.65 + (y - yt) * 0.55
        if slope_val < 9.5:
            col = yel[4]
        elif slope_val < 16.5:
            col = yel[3]
        elif slope_val < 21.5:
            col = fw[5]
        else:
            col = fw[4]

        # Highlight along crisp front-left bevel of top plane
        if y == yb and x < 30:
            col = yel[4] if x < 21 else yel[3]
        c.set_px(x, y, col)

    # Branching samara wing veins fanning out across the honey desktop
    veins = [
        quad_bezier((14, 7), (17, 12), (18, 16), 20),
        quad_bezier((16, 6), (22, 10), (25, 14), 24),
        quad_bezier((20, 6), (27, 10), (32, 15), 24),
        quad_bezier((25, 7), (32, 10), (37, 13), 24),
        quad_bezier((30, 8), (35, 9), (39, 10), 16),
    ]
    for vpts in veins:
        for vx, vy in vpts:
            ix, iy = int(round(vx)), int(round(vy))
            if (ix, iy) in top_plane and not is_boundary(desk_all, ix, iy, w, h):
                if iy < yb_map.get(ix, 0):
                    c.set_px(ix, iy, yel[2] if ix < 27 else fw[3])

    # Bulbous seed pod dome on the left (x = 5..15, y = 7..18)
    for y in range(7, 19):
        for x in range(5, 16):
            nx = (x - 9.8) / 4.9
            ny = (y - 12.6) / 5.2
            r2 = nx * nx + ny * ny
            if r2 <= 1.0 and (x, y) in top_plane:
                if is_boundary(desk_all, x, y, w, h):
                    c.set_px(x, y, fw[0])
                    continue
                lit = -(0.65 * nx + 0.65 * ny)
                if r2 > 0.78 and x >= 13:
                    # Subtle crease where bulbous seed transitions into flat wing
                    c.set_px(x, y, fw[3] if y < 14 else fw[2])
                elif lit > 0.48:
                    c.set_px(x, y, yel[5])
                elif lit > 0.20:
                    c.set_px(x, y, yel[4])
                elif lit > -0.10:
                    c.set_px(x, y, fw[5])
                elif lit > -0.40:
                    c.set_px(x, y, fw[4])
                else:
                    c.set_px(x, y, fw[3])

    # Radial seed-pod dimple lines
    for sx, sy in ((11, 11), (12, 11), (11, 13), (12, 14), (9, 15), (10, 15)):
        if (sx, sy) in top_plane and not is_boundary(desk_all, sx, sy, w, h):
            c.set_px(sx, sy, fw[3])

    # Shade the upward-curling narrow right wing tip
    for (x, y) in sorted(curl_set):
        if is_boundary(desk_all, x, y, w, h):
            c.set_px(x, y, yel[0] if y <= 4 else fw[0])
            continue
        _, nx, ny, t = curl_info[(x, y)]
        if t > 0.62:
            # Curled upper scroll tip catching top-left light
            c.set_px(x, y, yel[5] if ny < 0 else yel[4])
        elif nx > 0.35 or ny > 0.45:
            # Outer/lower belly of upward curl
            c.set_px(x, y, fw[3] if ny < 0.65 else fw[2])
        else:
            c.set_px(x, y, yel[4] if y <= 6 else yel[3])

    # Crisp dark inner spiral tuck of the curled tip
    c.set_px(41, 5, fw[1])
    c.set_px(42, 5, fw[2])
    c.set_px(41, 3, yel[5])
    c.set_px(42, 3, yel[5])
    c.set_px(43, 4, yel[4])

    return c.img


def draw_acorn_shoe_cubby():
    w, h = 32, 48
    c = SpriteCanvas(w, h)
    ink = PAL["ink"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    soil = PAL["soil"]
    cream = PAL["cream"]

    # 1. Opaque contact shadow on ground
    c.fill_ellipse(15.5, 44.6, 11.2, 2.0, ink[1])
    c.fill_ellipse(15.5, 44.7, 9.2, 1.3, ink[0])

    # 2. Gnarled wooden root foot cradling the pointed acorn bottom
    foot_roots = [
        (quad_bezier((13.0, 38.0), (8.5, 41.5), (4.0, 44.0)), 2.0, 1.0),
        (quad_bezier((14.5, 38.5), (12.0, 42.5), (9.5, 45.0)), 2.1, 1.1),
        (quad_bezier((16.5, 38.5), (19.0, 42.5), (21.5, 45.0)), 2.1, 1.1),
        (quad_bezier((18.0, 38.0), (22.5, 41.5), (27.0, 44.0)), 2.0, 1.0),
    ]
    foot_masks = [tube_pixels(pts, r0, r1, w, h) for pts, r0, r1 in foot_roots]
    foot_union = set()
    for fm in foot_masks:
        foot_union.update(fm.keys())
    for y in range(37, 42):
        for x in range(11, 21):
            if abs(x - 15.5) <= 4.5 - (y - 37) * 0.4:
                foot_union.add((x, y))

    for (x, y) in sorted(foot_union):
        if is_boundary(foot_union, x, y, w, h):
            c.set_px(x, y, wood[0])
            continue
        best_i, best_d2, bnx, bny = -1, 999.0, 0.0, 0.0
        for idx, fm in enumerate(foot_masks):
            if (x, y) in fm and fm[(x, y)][0] < best_d2:
                best_d2, bnx, bny, _ = fm[(x, y)]
                best_i = idx
        crevice = any(
            idx != best_i and (x, y) in fm and fm[(x, y)][0] < best_d2 + 0.4
            for idx, fm in enumerate(foot_masks)
        )
        if y <= 39:
            c.set_px(x, y, wood[1])
        elif crevice:
            c.set_px(x, y, wood[1])
        else:
            lit = -(0.6 * bnx + 0.55 * bny) - 0.04 * (x - 15.5)
            if lit > 0.28:
                c.set_px(x, y, wood[5])
            elif lit > -0.05:
                c.set_px(x, y, wood[4])
            elif lit > -0.32:
                c.set_px(x, y, wood[3])
            else:
                c.set_px(x, y, wood[2])

    # 3. Upright split acorn body (smooth chestnut-brown outer shell + cut rim + hollow)
    nut_mask = set()
    nut_half_w = {}
    for y in range(14, 40):
        if y <= 25:
            hw = 11.6 - 0.03 * (y - 20) ** 2
        else:
            t = (y - 25.0) / 14.0
            hw = 10.8 * (1.0 - 0.72 * (t ** 1.45))
        nut_half_w[y] = hw
        for x in range(3, 29):
            if abs(x - 15.5) <= hw:
                nut_mask.add((x, y))

    for (x, y) in sorted(nut_mask):
        if is_boundary(nut_mask, x, y, w, h):
            c.set_px(x, y, cha[0])
            continue
        hw = max(1.0, nut_half_w[y])
        nx = (x - 15.5) / hw
        if y <= 18:
            c.set_px(x, y, cha[1])
        elif nx < -0.72:
            c.set_px(x, y, cha[3])
        elif nx < -0.38:
            c.set_px(x, y, cha[6] if y < 31 else cha[5])
        elif nx < 0.05:
            c.set_px(x, y, cha[5])
        elif nx < 0.50:
            c.set_px(x, y, cha[4])
        elif nx < 0.80:
            c.set_px(x, y, cha[3])
        else:
            c.set_px(x, y, cha[2])

    # Carved front opening of the split acorn + pale cut-shell rim
    open_outer = set()
    open_inner = set()
    for y in range(17, 38):
        hw_o = max(2.0, nut_half_w[y] - 3.0)
        if y >= 35:
            hw_o -= (y - 34) * 1.1
        hw_i = hw_o - 1.25
        for x in range(6, 26):
            dx = abs(x - 15.5)
            if dx <= hw_o and y <= 37:
                open_outer.add((x, y))
            if dx <= hw_i and 18 <= y <= 36:
                open_inner.add((x, y))

    # Pale inner shell bevel where the acorn is split open
    cut_rim = open_outer - open_inner
    for (x, y) in sorted(cut_rim):
        if y <= 18:
            c.set_px(x, y, cream[1])
        elif x < 15.5:
            c.set_px(x, y, cream[4] if y < 35 else cream[5])
        else:
            c.set_px(x, y, cream[2] if y < 35 else cream[3])

    # Hollow interior cavity for the two open shelves
    for (x, y) in sorted(open_inner):
        # Subtle top-left interior light falling onto lower-right back wall
        if y <= 19:
            c.set_px(x, y, darkwood[0])
        elif y in (28, 29):
            c.set_px(x, y, darkwood[0])
        else:
            dx = x - 15.5
            if dx < -3.0:
                c.set_px(x, y, darkwood[0])
            elif dx < 1.5:
                c.set_px(x, y, darkwood[1])
            elif dx < 4.5:
                c.set_px(x, y, darkwood[2])
            else:
                c.set_px(x, y, darkwood[3])

    # Upper shelf floor (3/4 visible horizontal top plane + front plank edge)
    for y in range(24, 28):
        for x in range(8, 24):
            if (x, y) not in open_inner:
                continue
            if y == 24:
                c.set_px(x, y, cedar[1] if x < 13 else cedar[2])
            elif y == 25:
                c.set_px(x, y, cedar[3] if x < 18 else cedar[2])
            elif y == 26:
                # Lit front-top bevel of upper shelf
                c.set_px(x, y, cedar[5] if 10 <= x <= 17 else cedar[4])
            elif y == 27:
                # Shelf front edge
                c.set_px(x, y, cedar[2] if x < 18 else cedar[1])
    for x in range(9, 23):
        if (x, 28) in open_inner:
            c.set_px(x, 28, cedar[0])

    # Lower shelf floor inside lower opening (y = 34..36)
    for y in range(34, 37):
        for x in range(9, 23):
            if (x, y) not in open_inner:
                continue
            if y == 34:
                c.set_px(x, y, cedar[2])
            elif y == 35:
                c.set_px(x, y, cedar[4] if x < 17 else cedar[3])
            else:
                c.set_px(x, y, cedar[2])

    # Toes of a pair of pale slippers visible side-by-side in the lower opening
    def draw_slipper_toe(x0, y0):
        # Dark slipper throat receding into cubby shadow
        c.set_px(x0 + 1, y0, darkwood[0])
        c.set_px(x0 + 2, y0, darkwood[0])
        # Outlined slipper toe silhouette (5px wide x 4px tall) using cream[0]
        toe_pts = [
            (x0 + 1, y0 + 1), (x0 + 2, y0 + 1), (x0 + 3, y0 + 1),
            (x0, y0 + 2), (x0 + 1, y0 + 2), (x0 + 2, y0 + 2), (x0 + 3, y0 + 2), (x0 + 4, y0 + 2),
            (x0, y0 + 3), (x0 + 1, y0 + 3), (x0 + 2, y0 + 3), (x0 + 3, y0 + 3), (x0 + 4, y0 + 3),
            (x0 + 1, y0 + 4), (x0 + 2, y0 + 4), (x0 + 3, y0 + 4),
        ]
        toe_set = set(toe_pts)
        for tx, ty in toe_set:
            c.set_px(tx, ty, cream[0])
        # Lit pale ivory vamp and upturned toe highlight
        c.set_px(x0 + 1, y0 + 1, cream[3])
        c.set_px(x0 + 2, y0 + 1, cream[2])
        c.set_px(x0 + 1, y0 + 2, cream[6])
        c.set_px(x0 + 2, y0 + 2, cream[5])
        c.set_px(x0 + 3, y0 + 2, cream[3])
        c.set_px(x0 + 1, y0 + 3, cream[5])
        c.set_px(x0 + 2, y0 + 3, cream[6])
        c.set_px(x0 + 3, y0 + 3, cream[4])

    draw_slipper_toe(10, 31)
    draw_slipper_toe(16, 31)

    # 4. Rough scaly overhanging acorn cap in 3/4 top-down view + top stem
    cap_mask = set()
    yt_cap = {}
    yb_cap = {}
    for x in range(2, 30):
        dx = x - 15.5
        yt = int(round(5.0 + 0.032 * dx * dx))
        scallop = 1 if (x % 3 == 1 and 5 <= x <= 26) else 0
        yb = int(round(17.8 - 0.016 * dx * dx)) + scallop
        yt_cap[x] = yt
        yb_cap[x] = yb
        for y in range(yt, yb + 1):
            cap_mask.add((x, y))

    # Overhang cast shadow directly beneath the rough cap brim
    for x in range(5, 27):
        sy = yb_cap[x] + 1
        if (x, sy) in open_inner:
            c.set_px(x, sy, darkwood[0])
        elif (x, sy) in cut_rim:
            c.set_px(x, sy, cream[1])
        elif (x, sy) in nut_mask and not is_boundary(nut_mask, x, sy, w, h):
            c.set_px(x, sy, cha[1])

    for (x, y) in sorted(cap_mask):
        if is_boundary(cap_mask, x, y, w, h):
            c.set_px(x, y, wood[0])
            continue
        nx = (x - 15.5) / 13.5
        ny = (y - 11.2) / 7.0
        lit = -(0.62 * nx + 0.58 * ny)

        # Staggered diamond cupule scales
        row = (y - 5) // 2
        col = (x + (row % 2) * 2) % 4
        is_scale_tip = ((y - 5) % 2 == 0) and (col in (0, 1))
        is_scale_notch = ((y - 5) % 2 == 1) and (col in (2, 3))

        if y >= yb_cap[x] - 1:
            c.set_px(x, y, soil[2] if is_scale_tip and lit > -0.1 else wood[1])
        elif is_scale_notch:
            c.set_px(x, y, soil[2] if lit > 0.15 else (soil[1] if lit > -0.25 else wood[1]))
        elif is_scale_tip:
            if lit > 0.25:
                c.set_px(x, y, soil[5])
            elif lit > -0.12:
                c.set_px(x, y, soil[4])
            else:
                c.set_px(x, y, soil[3])
        else:
            if lit > 0.22:
                c.set_px(x, y, soil[4])
            elif lit > -0.18:
                c.set_px(x, y, soil[3])
            else:
                c.set_px(x, y, soil[2])

    # Stem seated inside the top dome of the cap (proving 3/4 top-down angle)
    for sx in range(13, 19):
        c.set_px(sx, 7, wood[0])
    c.set_px(14, 8, wood[1])
    c.set_px(15, 8, wood[1])
    c.set_px(16, 8, wood[1])
    c.set_px(17, 8, wood[0])

    stem_pts = [
        (14, 6), (15, 6), (16, 6), (17, 6),
        (14, 5), (15, 5), (16, 5), (17, 5),
        (15, 4), (16, 4), (17, 4), (18, 4),
        (15, 3), (16, 3), (17, 3), (18, 3), (19, 3),
        (16, 2), (17, 2), (18, 2),
    ]
    stem_set = set(stem_pts)
    for (sx, sy) in stem_set:
        if is_boundary(stem_set, sx, sy, w, h):
            c.set_px(sx, sy, wood[0])
        else:
            c.set_px(sx, sy, wood[4] if sx <= 16 else wood[2])
    # Visible 3/4 cut wood top of stem
    c.set_px(17, 3, cedar[5])
    c.set_px(18, 3, cedar[4])
    c.set_px(15, 5, wood[5])
    c.set_px(15, 6, wood[4])

    return c.img


def draw_runner(c, offset_x, offset_y, ramp, outline_col):
    w, h = c.w, c.h
    # Thick sleigh runner blade + front-right bold spiral curl + back-left heel curl + 2 struts
    bar = quad_bezier((11 + offset_x, 27.0 + offset_y), (23 + offset_x, 27.2 + offset_y), (34 + offset_x, 27.0 + offset_y), 32)
    front_up = quad_bezier((34 + offset_x, 27.0 + offset_y), (41.5 + offset_x, 26.8 + offset_y), (42.0 + offset_x, 20.5 + offset_y), 24)
    front_top = quad_bezier((42.0 + offset_x, 20.5 + offset_y), (42.2 + offset_x, 15.8 + offset_y), (38.3 + offset_x, 15.8 + offset_y), 20)
    front_in = quad_bezier((38.3 + offset_x, 15.8 + offset_y), (35.5 + offset_x, 16.2 + offset_y), (36.8 + offset_x, 19.6 + offset_y), 18)

    back_up = quad_bezier((11 + offset_x, 27.0 + offset_y), (5.5 + offset_x, 26.8 + offset_y), (5.2 + offset_x, 22.8 + offset_y), 18)
    back_in = quad_bezier((5.2 + offset_x, 22.8 + offset_y), (5.2 + offset_x, 19.8 + offset_y), (8.2 + offset_x, 20.4 + offset_y), 14)

    strut1 = quad_bezier((15 + offset_x, 21.5 + offset_y), (14.5 + offset_x, 24.0 + offset_y), (14.5 + offset_x, 26.8 + offset_y), 12)
    strut2 = quad_bezier((29 + offset_x, 21.0 + offset_y), (29.5 + offset_x, 24.0 + offset_y), (29.5 + offset_x, 26.8 + offset_y), 12)

    parts = [
        tube_pixels(bar, 1.35, 1.35, w, h),
        tube_pixels(front_up, 1.35, 1.20, w, h),
        tube_pixels(front_top, 1.20, 1.05, w, h),
        tube_pixels(front_in, 1.05, 0.90, w, h),
        tube_pixels(back_up, 1.30, 1.10, w, h),
        tube_pixels(back_in, 1.10, 0.85, w, h),
        tube_pixels(strut1, 1.25, 1.20, w, h),
        tube_pixels(strut2, 1.25, 1.20, w, h),
    ]
    union = set()
    best_norm = {}
    for pm in parts:
        for pt, (d2, nx, ny, _) in pm.items():
            union.add(pt)
            if pt not in best_norm or d2 < best_norm[pt][0]:
                best_norm[pt] = (d2, nx, ny)

    # Keep the center hole of the front scroll open so the thick curl reads cleanly at 1x
    hole_cx = int(round(39.2 + offset_x))
    hole_cy = int(round(19.2 + offset_y))
    for hx in (hole_cx, hole_cx + 1):
        for hy in (hole_cy, hole_cy + 1):
            union.discard((hx, hy))

    for (x, y) in sorted(union):
        if is_boundary(union, x, y, w, h):
            c.set_px(x, y, outline_col)
        else:
            _, nx, ny = best_norm[(x, y)]
            lit = -(0.45 * nx + 0.75 * ny)
            if lit > 0.25:
                c.set_px(x, y, ramp[5])
            elif lit > -0.08:
                c.set_px(x, y, ramp[4])
            elif lit > -0.35:
                c.set_px(x, y, ramp[3])
            else:
                c.set_px(x, y, ramp[2])


def draw_lily_sleigh_bassinet():
    w, h = 48, 32
    c = SpriteCanvas(w, h)
    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    white = PAL["white"]
    green = PAL["green"]
    yel = PAL["yellow"]

    # 1. Opaque contact shadow under both sleigh runners
    c.fill_ellipse(25.5, 26.8, 15.5, 1.3, ink[1])
    c.fill_ellipse(23.5, 29.0, 17.5, 1.7, ink[1])
    c.fill_ellipse(23.5, 29.1, 14.5, 1.0, ink[0])

    # 2. Far/back thick curled wooden runner (offset +3 right, -3 up for 3/4 perspective)
    draw_runner(c, 3, -3, wood, wood[0])

    # 3. Green padded baby sled core (visible across open 3/4 top plane & cushioned foot prow)
    sled_mask = set()
    for x in range(9, 40):
        t = (x - 9.0) / 30.0
        yt = int(round(7.4 + 1.1 * math.sin(t * math.pi) + (1.2 if x > 35 else 0.0)))
        yb = int(round(17.5 + 1.5 * math.sin(t * math.pi)))
        for y in range(yt, yb + 1):
            if ((x - 24.0) / 15.6) ** 2 + ((y - 13.0) / 6.2) ** 2 <= 1.08:
                sled_mask.add((x, y))

    for (x, y) in sorted(sled_mask):
        if is_boundary(sled_mask, x, y, w, h):
            c.set_px(x, y, green[0])
            continue
        # Plump head pillow on left (x = 10..16)
        if x <= 16:
            nx = (x - 13.0) / 3.5
            ny = (y - 11.8) / 3.8
            lit = -(0.6 * nx + 0.6 * ny)
            if x == 16 and y >= 10:
                c.set_px(x, y, green[1])
            elif lit > 0.25:
                c.set_px(x, y, green[5])
            elif lit > -0.15:
                c.set_px(x, y, green[4])
            else:
                c.set_px(x, y, green[3])
        # Rounded cushioned green sled prow peeking at right foot (x = 34..39)
        elif x >= 34:
            lit = (13.0 - y) * 0.25 - (x - 35.0) * 0.15
            if lit > 0.55:
                c.set_px(x, y, green[5])
            elif lit > 0.0:
                c.set_px(x, y, green[4])
            else:
                c.set_px(x, y, green[3])
        # Quilted diamond-tufted green padded mattress & blanket across open 3/4 bed
        else:
            qx = (x - 17) % 4
            qy = (y - 8) % 4
            is_tuft = (qx == 0 and qy == 0) or (qx == 2 and qy == 2)
            is_puff_hi = (qx == 1 and qy == 1) or (qx == 3 and qy == 3)
            if y == 8 or y == 9:
                # Far padded bolster rim inside petal back
                c.set_px(x, y, green[5] if x < 28 else green[4])
            elif is_tuft:
                c.set_px(x, y, green[1] if y > 12 else green[2])
            elif is_puff_hi and y <= 13:
                c.set_px(x, y, green[5] if x < 29 else green[4])
            else:
                c.set_px(x, y, green[4] if y <= 13 else green[3])

    # Tiny golden calla-lily spadix tassel nestled beside the pillow
    c.set_px(15, 9, yel[5])
    c.set_px(16, 9, yel[4])
    c.set_px(17, 10, yel[3])

    # 4. Single ivory calla petal wrapping around the green sled and rising to a pointed headrest
    # 4a. Upper-back rim & concave inner funnel of the pointed headrest (3/4 view)
    inner_headrest = set()
    for x in range(2, 37):
        if x <= 16:
            # Pointed calla tip rising to (2, 3) and flaring down to the sled back rim
            t = (x - 2.0) / 14.0
            yt = int(round(2.3 + 5.2 * (t ** 1.25)))
            yb_in = int(round(3.5 + 10.5 * (t ** 0.9)))
            for y in range(yt, yb_in + 1):
                if x >= 11 and y >= 9 and (x, y) in sled_mask:
                    continue
                inner_headrest.add((x, y))
        else:
            # Back ivory petal lip wrapping behind the green padded sled top
            t = (x - 16.0) / 20.0
            yt = int(round(7.2 + 1.0 * t))
            for y in range(yt, yt + 2):
                inner_headrest.add((x, y))

    # 4b. Front & outer wrapped ivory calla petal body sweeping from pointed tip around the hull
    front_petal = set()
    front_top_y = {}
    front_bot_y = {}
    for x in range(2, 40):
        if x <= 13:
            t = (x - 2.0) / 11.0
            yt = int(round(3.0 + 11.2 * (t ** 1.05)))
            yb = int(round(3.8 + 18.4 * (t ** 0.72)))
        elif x <= 32:
            t = (x - 13.0) / 19.0
            yt = int(round(14.2 + 1.8 * math.sin(t * math.pi * 0.85)))
            yb = int(round(22.3 + 0.8 * math.sin(t * math.pi) - 0.6 * t))
        else:
            t = (x - 32.0) / 7.0
            yt = int(round(14.8 - 3.6 * t))
            yb = int(round(21.5 - 5.2 * (t ** 1.2)))
        front_top_y[x] = yt
        front_bot_y[x] = yb
        for y in range(yt, yb + 1):
            front_petal.add((x, y))

    petal_all = inner_headrest | front_petal

    # Shade concave inner face & back lip of ivory petal
    for (x, y) in sorted(inner_headrest):
        if is_boundary(petal_all, x, y, w, h):
            # Clean dark ramp outline on outer silhouette; crisp inner edge against green sled
            if (x, y + 1) in sled_mask or (x + 1, y) in sled_mask:
                c.set_px(x, y, white[6] if x < 24 else cream[5])
            else:
                c.set_px(x, y, cream[0])
            continue
        # Concave calla funnel shading: warm ivory hollow with radiating veins toward tip
        if (x + y) % 4 == 0 and 5 <= x <= 13 and y >= 5:
            c.set_px(x, y, cream[3])
        elif y <= 5 or x <= 6:
            c.set_px(x, y, cream[6])
        elif x <= 11:
            c.set_px(x, y, cream[5])
        else:
            c.set_px(x, y, cream[4])

    # Shade outer wrapped ivory petal face + rolled top lip + spiral overlap crease
    for (x, y) in sorted(front_petal):
        yt = front_top_y[x]
        yb = front_bot_y[x]
        if is_boundary(petal_all, x, y, w, h):
            if y == yt and 9 <= x <= 37 and (x, y - 1) in sled_mask:
                # Rolled ivory petal rim wrapping in front of the green padded bed
                c.set_px(x, y, cream[1])
            else:
                c.set_px(x, y, cream[0])
            continue

        # Rolled bright ivory lip immediately below the front petal edge
        if y == yt + 1 and 6 <= x <= 37:
            c.set_px(x, y, white[6] if x <= 27 else cream[6])
            continue

        # Diagonal calla-petal wrap overlap fold across the lower-right front face
        fold_y = int(round(23.5 - 0.36 * (x - 16)))
        if 18 <= x <= 36 and y == fold_y:
            c.set_px(x, y, cream[2])
            continue
        if 18 <= x <= 36 and y == fold_y - 1:
            c.set_px(x, y, cream[5])
            continue

        # Smooth cylindrical top-left to bottom-right shading across the curved ivory hull
        h_span = max(1.0, yb - yt)
        ny = (y - yt) / h_span
        lit = (1.0 - ny) - 0.016 * (x - 8)
        if lit > 0.72:
            c.set_px(x, y, white[6])
        elif lit > 0.48:
            c.set_px(x, y, cream[6])
        elif lit > 0.25:
            c.set_px(x, y, cream[5])
        elif lit > 0.02:
            c.set_px(x, y, cream[4])
        elif lit > -0.18:
            c.set_px(x, y, cream[3])
        else:
            c.set_px(x, y, cream[2])

    # Reinforce sharp pointed calla headrest tip at top-left
    c.set_px(2, 3, cream[0])
    c.set_px(3, 2, cream[0])
    c.set_px(4, 2, cream[0])
    c.set_px(3, 3, white[6])
    c.set_px(4, 3, white[6])
    c.set_px(4, 4, cream[6])

    # 5. Near/front thick curled wooden runner in warm cedar
    draw_runner(c, 0, 0, cedar, wood[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-sycamore-corner-desk", (48, 32), draw_sycamore_corner_desk),
        ("fa-elven-acorn-shoe-cubby", (32, 48), draw_acorn_shoe_cubby),
        ("fa-elven-lily-sleigh-bassinet", (48, 32), draw_lily_sleigh_bassinet),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_image(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()