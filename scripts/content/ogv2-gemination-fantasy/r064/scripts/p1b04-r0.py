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


VALID_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, hex_color, only_empty=False):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            if only_empty and self.px[ix, iy][3] != 0:
                return
            self.px[ix, iy] = hex_to_rgba(hex_color)

    def hline(self, x1, x2, y, hex_color, only_empty=False):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.put(x, y, hex_color, only_empty=only_empty)

    def vline(self, x, y1, y2, hex_color, only_empty=False):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.put(x, y, hex_color, only_empty=only_empty)

    def rect(self, x1, y1, x2, y2, hex_color):
        for y in range(int(y1), int(y2) + 1):
            self.hline(x1, x2, y, hex_color)

    def line(self, x0, y0, x1, y1, hex_color):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, hex_color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts, hex_color):
        self.draw.polygon(pts, fill=hex_to_rgba(hex_color))


def inner_outline(mask):
    out = set()
    for (x, y) in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            out.add((x, y))
    return out


def ellipse_mask(cx, cy, rx, ry, w, h):
    m = set()
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                m.add((x, y))
    return m


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def draw_pear_rowboat():
    w, h = 48, 32
    c = SpriteCanvas(w, h)
    fol = PALETTE["foliage"]
    moss = PALETTE["moss"]
    straw = PALETTE["straw"]
    cream = PALETTE["cream"]
    wood = PALETTE["wood"]
    ink = PALETTE["ink"]

    # Analytic 3/4 halved pear profile (stem prow on left, broad belly on right)
    top_bounds = {}
    hull_bounds = {}
    for x in range(10, 45):
        t = (x - 9.5) / 35.3
        cy_top = 11.5 + 0.85 * math.sin(math.pi * t) - 0.85 * ((1.0 - t) ** 2.2)
        base_w = math.sqrt(max(0.0, 1.0 - (2.0 * t - 1.0) ** 2))
        taper = 0.43 + 0.67 * t - 0.11 * math.sin(2.0 * math.pi * t)
        ry_top = max(1.1, 6.15 * base_w * taper)

        y_back = int(round(cy_top - ry_top))
        y_front = int(round(cy_top + ry_top))
        hull_drop = (2.0 + 1.50 * ry_top) * (base_w ** 0.28)
        y_bot = int(round(cy_top + ry_top + hull_drop))

        top_bounds[x] = (y_back, y_front, cy_top, ry_top)
        hull_bounds[x] = (y_back - 1, y_bot)

    # 1. Soft opaque contact shadow under the pear boat keel
    for x in range(12, 44):
        _, y_bot = hull_bounds[x]
        t = (x - 12) / 31.0
        pad = 2 if 0.35 < t < 0.88 else 1
        c.hline(x, x, min(30, y_bot + 1), ink[0])
        if pad == 2:
            c.hline(x, x, min(30, y_bot + 2), ink[1])
        c.put(x, y_bot, ink[1], only_empty=True)
    c.put(11, hull_bounds[12][1] + 1, ink[1], only_empty=True)
    c.put(44, hull_bounds[43][1] + 1, ink[1], only_empty=True)

    # 2. Outer green pear hull mask & 3/4 volumetric shading
    hull_mask = set()
    for x, (ybk, ybt) in hull_bounds.items():
        for y in range(ybk, ybt + 1):
            hull_mask.add((x, y))

    hull_out = inner_outline(hull_mask)
    for (x, y) in hull_mask:
        if (x, y) in hull_out:
            c.put(x, y, fol[0])
            continue
        _, y_front, _, _ = top_bounds[x]
        _, y_bot = hull_bounds[x]
        if y <= y_front:
            # Far outer green skin wrapping around top cut plane
            c.put(x, y, fol[5] if x < 33 else fol[4])
        else:
            depth_span = max(1.0, float(y_bot - y_front))
            vy = (y - y_front) / depth_span
            hx = (x - 10.0) / 34.0
            # Top-left lighting across curved pear belly
            light = (1.0 - vy) * 0.72 + (1.0 - hx) * 0.28
            if vy > 0.82 or (hx > 0.82 and vy > 0.55):
                col = fol[1]
            elif light < 0.36:
                col = fol[2]
            elif light < 0.54:
                col = fol[3]
            elif light < 0.74:
                col = fol[4]
            else:
                col = fol[5]
            c.put(x, y, col)

    # Highlight band & classic pear skin speckles on the front green hull
    for x in range(13, 33):
        _, y_front, _, _ = top_bounds[x]
        _, y_bot = hull_bounds[x]
        hy = y_front + 2
        if hy < y_bot - 1 and (x, hy) not in hull_out:
            if 15 <= x <= 27:
                c.put(x, hy, fol[6] if x % 3 != 0 else fol[5])
    speckles = [
        (16, 17, fol[6]), (19, 19, moss[4]), (22, 18, fol[6]), (24, 21, fol[3]),
        (27, 20, fol[6]), (29, 23, fol[2]), (32, 21, moss[4]), (34, 24, fol[2]),
        (36, 22, fol[4]), (38, 24, fol[1]), (40, 20, fol[3]), (26, 24, fol[2]),
    ]
    for sx, sy, scol in speckles:
        if (sx, sy) in hull_mask and (sx, sy) not in hull_out:
            c.put(sx, sy, scol)

    # 3. Cut pear flesh rim (gunwale) & scooped hollow interior
    top_mask = set()
    cavity_mask = set()
    for x, (y_back, y_front, cy_top, ry_top) in top_bounds.items():
        for y in range(y_back, y_front + 1):
            if (x, y) not in hull_out:
                top_mask.add((x, y))
            # Rim thickness is ~1.6px horizontally & vertically
            if 13 <= x <= 41 and ry_top > 2.3:
                if (y_back + 1) < y < (y_front - 1):
                    cavity_mask.add((x, y))

    # Paint freshly sliced creamy-green pear rim
    for (x, y) in top_mask:
        if (x, y) in cavity_mask:
            continue
        y_back, y_front, cy_top, _ = top_bounds[x]
        if y == y_front:
            # Crisp rind transition line between pale cut rim and green front hull
            c.put(x, y, moss[2] if x < 34 else moss[1])
        elif y <= cy_top and x < 35:
            c.put(x, y, straw[5])
        elif x < 28:
            c.put(x, y, moss[5])
        else:
            c.put(x, y, moss[4] if y < y_front - 1 else straw[4])

    # Paint hollowed pear belly interior (inner wall shadow at top, scooped floor below)
    for (x, y) in cavity_mask:
        y_back, y_front, cy_top, ry_top = top_bounds[x]
        cav_top = y_back + 2
        cav_bot = y_front - 2
        dy = y - cav_top
        if dy == 0:
            # Crisp inner shadow lip under the far gunwale
            c.put(x, y, straw[0])
        elif dy == 1:
            c.put(x, y, straw[1])
        elif dy == 2 and ry_top >= 4.2:
            c.put(x, y, straw[2])
        else:
            # Curved hollowed floor lit from top-left onto bottom-right bowl wall
            hx = (x - 13.0) / 28.0
            if x < 17 or (x > 39 and dy < 2):
                c.put(x, y, straw[2])
            elif y >= cav_bot - 1 and 20 <= x <= 38:
                c.put(x, y, straw[4])
            else:
                c.put(x, y, straw[3] if hx > 0.22 else straw[2])

    # Subtle carved scoop rib lines & core dimple inside the pear belly
    for x in range(19, 39):
        _, y_front, cy_top, ry_top = top_bounds[x]
        ry_line = int(round(cy_top + 0.8))
        if (x, ry_line) in cavity_mask and x % 2 == 0:
            c.put(x, ry_line, straw[4])
    c.put(26, 12, straw[1])
    c.put(27, 12, straw[1])

    # 4. Single cream bench across the broad belly (x = 30..35)
    bx0, bx1 = 30, 35
    y_bk_bench = top_bounds[32][0]
    y_fr_bench = top_bounds[32][1] - 1

    # Cast shadow of bench onto hollow interior floor to the right
    for y in range(y_bk_bench + 2, y_fr_bench):
        if (bx1 + 1, y) in cavity_mask:
            c.put(bx1 + 1, y, straw[1])
        if (bx1 + 2, y) in cavity_mask and y < y_bk_bench + 5:
            c.put(bx1 + 2, y, straw[1])

    # Draw bench plank with its own cream[0] material outline
    for y in range(y_bk_bench, y_fr_bench + 1):
        for x in range(bx0, bx1 + 1):
            if y == y_bk_bench or y == y_fr_bench or x == bx0 or x == bx1:
                c.put(x, y, cream[0])
            elif x == bx0 + 1:
                # Top-left lit plank bevel
                c.put(x, y, cream[6])
            elif x in (bx0 + 2, bx0 + 3):
                # Main cream bench top plane with subtle wood grain
                c.put(x, y, cream[4] if (x + y) % 5 == 0 else cream[5])
            else:
                # Right vertical thickness step of the bench plank
                c.put(x, y, cream[3] if y < (y_bk_bench + y_fr_bench) // 2 else cream[2])

    # Front lip thickness of bench where it meets the front pear gunwale
    for x in range(bx0 + 1, bx1):
        c.put(x, y_fr_bench, cream[2] if x < bx1 - 1 else cream[1])
    c.hline(bx0, bx1, y_fr_bench + 1, cream[0])

    # 5. Curved brown pear stem forming the prow (left) & tiny woody calyx (right)
    stem_centers = [
        (11.0, 11.0, 1.5),
        (9.8, 10.6, 1.45),
        (8.5, 10.0, 1.4),
        (7.2, 9.0, 1.4),
        (6.0, 7.8, 1.45),
        (5.0, 6.4, 1.5),
        (4.1, 5.0, 1.75),
        (3.5, 4.3, 1.65),
    ]
    stem_mask = set()
    for scx, scy, sr in stem_centers:
        stem_mask |= ellipse_mask(scx, scy, sr, sr, w, h)

    stem_out = inner_outline(stem_mask)
    for (x, y) in stem_mask:
        if (x, y) in stem_out:
            c.put(x, y, wood[0])
        else:
            # Top-left lit curved bark
            if x <= 5 and y <= 5:
                c.put(x, y, wood[6])
            elif (x - 1, y - 1) in stem_out or (x, y - 1) in stem_out:
                c.put(x, y, wood[5])
            elif (x + 1, y + 1) in stem_out or (x, y + 1) in stem_out:
                c.put(x, y, wood[2])
            else:
                c.put(x, y, wood[4])
    # Stem cut end highlight at prow tip
    c.put(3, 4, wood[6])
    c.put(4, 4, wood[5])
    c.put(10, 11, wood[3])

    # Tiny dried blossom calyx at the plump stern end (x = 44..46)
    calyx_pts = [(44, 11), (45, 10), (46, 10), (45, 11), (46, 12), (45, 12), (46, 13), (45, 13), (44, 12)]
    for cxp, cyp in calyx_pts:
        c.put(cxp, cyp, wood[0])
    c.put(44, 12, wood[3])
    c.put(45, 11, wood[4])
    c.put(45, 12, wood[2])

    return c.img


def draw_spool_roller(c, cx_near, cy_near, cx_far, cy_far):
    cha = PALETTE["cha"]
    cream = PALETTE["cream"]
    wood = PALETTE["wood"]
    w, h = c.w, c.h

    # A. Far wooden flange (top-back end of the broad spool)
    far_mask = set()
    for t in (0.0, 0.5, 1.0):
        far_mask |= ellipse_mask(cx_far, cy_far + t * 1.6, 5.6, 3.9, w, h)
    far_out = inner_outline(far_mask)
    for (x, y) in far_mask:
        if (x, y) in far_out:
            c.put(x, y, cha[0])
        else:
            dx = (x - cx_far) / 5.6
            dy = (y - cy_far) / 4.2
            if dy < -0.25 and dx < 0.25:
                c.put(x, y, cha[6])
            elif dx < -0.15:
                c.put(x, y, cha[5])
            elif dx < 0.35:
                c.put(x, y, cha[4])
            else:
                c.put(x, y, cha[2])

    # B. Recessed central barrel wrapped with cream thread
    barrel_mask = set()
    steps = 10
    for i in range(steps + 1):
        t = i / float(steps)
        bx = cx_far + (cx_near - cx_far) * t
        by = (cy_far + 1.5) + (cy_near - 1.5 - (cy_far + 1.5)) * t
        barrel_mask |= ellipse_mask(bx, by, 4.2, 2.7, w, h)

    barrel_out = inner_outline(barrel_mask)
    for (x, y) in barrel_mask:
        if (x, y) in barrel_out:
            # Left/right outer edges of the recessed thread barrel get cream[0] outline
            if (x - 1, y) not in barrel_mask or (x + 1, y) not in barrel_mask:
                c.put(x, y, cream[0])
            else:
                c.put(x, y, cream[1])
        else:
            mid_x = 0.5 * (cx_near + cx_far)
            dx = (x - mid_x) / 4.2
            groove = (y % 2 == 0)
            if dx < -0.35:
                c.put(x, y, cream[5] if not groove else cream[4])
            elif dx < 0.15:
                c.put(x, y, cream[6] if not groove else cream[4])
            elif dx < 0.55:
                c.put(x, y, cream[4] if not groove else cream[2])
            else:
                c.put(x, y, cream[2] if not groove else cream[1])

    # C. Near wooden flange (3/4 circular disk with rim thickness & center spool hole)
    near_rim_mask = ellipse_mask(cx_near + 0.5, cy_near - 1.1, 5.6, 5.3, w, h)
    near_face_mask = ellipse_mask(cx_near, cy_near, 5.5, 5.4, w, h)
    near_total = near_rim_mask | near_face_mask
    near_out = inner_outline(near_total)

    for (x, y) in near_total:
        if (x, y) in near_out:
            c.put(x, y, cha[0])
        elif (x, y) not in near_face_mask:
            # 1px upper-right wooden disk rim bevel facing top plane
            dx = x - cx_near
            c.put(x, y, cha[6] if dx < 1 else cha[3])
        else:
            dx = x - cx_near
            dy = y - cy_near
            r = math.hypot(dx, dy)
            # Dark round center spool hole & wooden axle pin
            if r <= 1.45:
                if dx <= 0 and dy <= 0 and r < 1.1:
                    c.put(x, y, wood[4])
                else:
                    c.put(x, y, cha[0] if r < 0.9 else cha[1])
            elif 3.0 <= r <= 3.7:
                # Turned concentric spool groove
                c.put(x, y, cha[3] if (dx + dy) < 0 else cha[2])
            else:
                # Top-left lit wooden spool face
                light = (-dx * 0.65 - dy * 0.75) / 5.5
                if light > 0.48:
                    c.put(x, y, cha[7] if r > 4.0 else cha[6])
                elif light > 0.15:
                    c.put(x, y, cha[5])
                elif light > -0.22:
                    c.put(x, y, cha[4])
                elif light > -0.55:
                    c.put(x, y, cha[3])
                else:
                    c.put(x, y, cha[2])


def draw_spool_pedal_car():
    w, h = 48, 32
    c = SpriteCanvas(w, h)
    wood = PALETTE["wood"]
    red = PALETTE["red"]
    maple = PALETTE["maple"]
    steel = PALETTE["steel"]
    fol = PALETTE["foliage"]
    ink = PALETTE["ink"]

    # 1. Ground contact shadow under both broad spool rollers & low frame
    for x in range(4, 16):
        c.put(x, 27, ink[0])
        c.put(x, 28, ink[0] if 6 <= x <= 13 else ink[1])
        if 6 <= x <= 13:
            c.put(x, 29, ink[1])
    for x in range(33, 45):
        c.put(x, 27, ink[0])
        c.put(x, 28, ink[0] if 35 <= x <= 42 else ink[1])
        if 35 <= x <= 42:
            c.put(x, 29, ink[1])
    for x in range(16, 33):
        c.put(x, 25, ink[1])
        if 18 <= x <= 30:
            c.put(x, 26, ink[1])

    # 2. Far-side low wooden chassis rail connecting the far hubs
    c.hline(14, 36, 11, wood[0])
    c.hline(14, 36, 12, wood[4])
    c.hline(14, 36, 13, wood[0])
    # Cross-brace floor slats in footwell
    for bx in (18, 22, 26):
        c.line(bx, 13, bx - 2, 20, wood[0])
        c.line(bx + 1, 13, bx - 1, 20, wood[3])

    # 3. Rear broad wooden thread spool roller (right) & Front spool roller (left)
    draw_spool_roller(c, 38.0, 21.0, 40.0, 11.0)
    draw_spool_roller(c, 9.0, 21.0, 11.0, 11.0)

    # 4. Near-side low wooden chassis rail connecting front and rear spool axles
    c.hline(14, 33, 20, wood[0])
    c.hline(13, 33, 21, wood[5])
    c.hline(13, 33, 22, wood[2])
    c.hline(14, 33, 23, wood[0])
    # Wooden hub pegs on both near spool faces
    c.put(9, 21, wood[5])
    c.put(8, 21, wood[6])
    c.put(38, 21, wood[5])
    c.put(37, 21, wood[6])

    # 5. Pedal cranks & offset wooden pedals in the low footwell (x = 16..22)
    # Upper-far pedal & steel crank arm
    c.line(18, 19, 18, 15, steel[0])
    c.put(19, 17, steel[3])
    c.rect(17, 14, 19, 15, wood[0])
    c.put(18, 14, wood[6])
    # Lower-near pedal & crank arm
    c.line(19, 19, 21, 18, steel[4])
    c.rect(20, 17, 22, 19, wood[0])
    c.hline(20, 21, 18, wood[5])

    # 6. Red leaf seat cupped low between the rollers (x = 21..35, y = 5..21)
    leaf_mask = set()
    # Cupped horizontal seat pan
    leaf_mask |= ellipse_mask(26.8, 16.8, 5.8, 3.6, w, h)
    # Curved broad backrest rising toward pointed leaf tip at (35, 5)
    back_RIB = [
        (28.0, 15.0, 4.8, 3.4),
        (29.4, 13.0, 4.6, 3.3),
        (30.8, 11.0, 4.1, 3.0),
        (32.0, 9.2, 3.3, 2.5),
        (33.2, 7.6, 2.3, 1.9),
        (34.3, 6.2, 1.4, 1.3),
    ]
    for lx, ly, lrx, lry in back_RIB:
        leaf_mask |= ellipse_mask(lx, ly, lrx, lry, w, h)
    # Crisp pointed leaf tip & slight organic lobes
    leaf_mask.add((35, 5))
    leaf_mask.add((34, 5))
    leaf_mask.add((35, 6))
    leaf_mask.discard((21, 15))
    leaf_mask.discard((21, 19))

    leaf_out = inner_outline(leaf_mask)
    for (x, y) in leaf_mask:
        if (x, y) in leaf_out:
            c.put(x, y, red[0])
        else:
            # Concave seat bowl shadow in middle, bright upturned top-left leaf rim
            dist_bowl = math.hypot((x - 27.5) / 3.8, (y - 15.8) / 2.6)
            if dist_bowl < 0.85:
                c.put(x, y, red[1])
            elif dist_bowl < 1.30 and y > 12:
                c.put(x, y, red[2])
            elif (x - 1, y) in leaf_out or (x, y - 1) in leaf_out:
                c.put(x, y, red[5] if y < 16 else red[4])
            elif x > 31 and y > 11:
                c.put(x, y, red[2])
            else:
                c.put(x, y, red[3] if y > 11 else red[4])

    # Central leaf midrib & lateral veins
    midrib = [(34, 6), (33, 8), (32, 10), (31, 12), (29, 14), (27, 16), (25, 17), (23, 17)]
    for mx, my in midrib:
        if (mx, my) in leaf_mask and (mx, my) not in leaf_out:
            c.put(mx, my, red[4] if my < 13 else maple[4])
            if (mx + 1, my + 1) in leaf_mask and (mx + 1, my + 1) not in leaf_out:
                c.put(mx + 1, my + 1, maple[1])
    # Lateral leaf veins
    veins = [
        (30, 10, red[5]), (29, 10, red[4]),
        (28, 12, red[4]), (27, 12, red[4]),
        (32, 13, red[3]), (30, 16, red[3]),
        (26, 18, red[4]), (25, 15, red[4]),
    ]
    for vx, vy, vcol in veins:
        if (vx, vy) in leaf_mask and (vx, vy) not in leaf_out:
            c.put(vx, vy, vcol)
    # Small petiole stem attaching front of leaf seat to frame
    c.put(20, 17, wood[0])
    c.put(21, 17, wood[4])
    c.put(20, 18, wood[2])

    # 7. Bent twig steering bar rising ahead of the seat (x = 14..21, y = 4..20)
    twig_mask = set()
    # Far steering stem from far rail (16, 12) up to (15, 6)
    for ty in range(6, 13):
        tx = 15 if ty < 9 else 16
        twig_mask |= {(tx, ty), (tx + 1, ty)}
    # Near steering stem from near rail (15, 20) curving up to (18, 9)
    near_post = [(15, 20), (15, 19), (16, 18), (16, 17), (16, 16), (17, 15), (17, 14), (17, 13), (17, 12), (18, 11), (18, 10)]
    for tx, ty in near_post:
        twig_mask |= {(tx, ty), (tx + 1, ty), (tx, ty - 1)}
    # Bent twig handlebar arching across top from (14, 5) through (18, 6) to (21, 9)
    bar_pts = [(14, 5), (15, 5), (16, 5), (17, 6), (18, 6), (19, 7), (20, 8), (20, 9), (21, 9)]
    for bx, by in bar_pts:
        twig_mask |= {(bx, by), (bx, by + 1), (bx + 1, by)}

    twig_out = inner_outline(twig_mask)
    for (x, y) in twig_mask:
        if (x, y) in twig_out:
            # Keep crisp wood[0] outline while preserving continuous 1px bright twig core inside
            c.put(x, y, wood[0])
        else:
            c.put(x, y, wood[5])

    # Re-thread continuous 1px lit bark ridge inside thin twig segments so handlebar reads super sharp
    lit_core = [
        (15, 5), (16, 5), (17, 6), (18, 6), (19, 7), (20, 8),
        (18, 10), (17, 12), (17, 14), (16, 16), (16, 18), (15, 19),
        (15, 7), (16, 9),
    ]
    for lx, ly in lit_core:
        c.put(lx, ly, wood[6] if ly <= 7 else wood[4])
    c.put(20, 9, wood[5])
    c.put(14, 5, wood[5])

    # Tiny green sprout leaf on the bent twig corner
    c.put(13, 4, fol[0])
    c.put(14, 3, fol[0])
    c.put(15, 3, fol[0])
    c.put(13, 5, fol[0])
    c.put(14, 4, fol[6])
    c.put(15, 4, fol[4])

    return c.img


def draw_hazelnut_wheel(c, cx, cy, is_left):
    cha = PALETTE["cha"]
    cream = PALETTE["cream"]
    w, h = c.w, c.h

    # Slight 3/4 inward tire thickness + plump hazelnut outward shell
    inward_dx = 1.1 if is_left else -1.1
    tread_mask = ellipse_mask(cx + inward_dx, cy, 3.2, 5.0, w, h)
    face_mask = ellipse_mask(cx, cy, 3.4, 5.0, w, h)
    # Slightly pointed bottom hazelnut tip
    face_mask.add((int(round(cx)), int(round(cy + 5))))
    total_mask = tread_mask | face_mask
    out = inner_outline(total_mask)

    for (x, y) in total_mask:
        if (x, y) in out:
            c.put(x, y, cha[0])
        elif (x, y) not in face_mask:
            # Inner tread wall facing the axle
            c.put(x, y, cha[2] if y < cy else cha[1])
        else:
            dx = x - cx
            dy = y - cy
            # Pale tan hazelnut basal cap (hilum) centered on outward wheel hub
            cap_dist = math.hypot((dx - (-0.3 if is_left else 0.3)) / 1.5, dy / 1.9)
            if cap_dist <= 0.55:
                # Wooden axle pin center
                c.put(x, y, cha[1])
            elif cap_dist <= 1.08:
                c.put(x, y, cream[4] if dy <= 0 else cream[2])
            else:
                # Glossy chestnut-brown hazelnut shell with vertical striation
                light = (-dx * 0.55 - dy * 0.75) / 4.5
                stripe = (int(x) % 2 == 0)
                if light > 0.45:
                    c.put(x, y, cha[7] if not stripe else cha[6])
                elif light > 0.12:
                    c.put(x, y, cha[5] if not stripe else cha[4])
                elif light > -0.25:
                    c.put(x, y, cha[4] if not stripe else cha[3])
                else:
                    c.put(x, y, cha[2] if light > -0.55 else cha[1])


def draw_poppy_bath_cart():
    w, h = 32, 32
    c = SpriteCanvas(w, h)
    red = PALETTE["red"]
    blue = PALETTE["blue"]
    cw = PALETTE["coolwhite"]
    wood = PALETTE["wood"]
    ink = PALETTE["ink"]

    # 1. Ground contact shadow under both hazelnut wheels & axle
    for x in range(3, 10):
        c.put(x, 28, ink[0])
        c.put(x, 29, ink[0] if 4 <= x <= 8 else ink[1])
        if 5 <= x <= 7:
            c.put(x, 30, ink[1])
    for x in range(22, 29):
        c.put(x, 28, ink[0])
        c.put(x, 29, ink[0] if 23 <= x <= 27 else ink[1])
        if 24 <= x <= 26:
            c.put(x, 30, ink[1])
    for x in range(10, 22):
        c.put(x, 28, ink[1])
        if 12 <= x <= 19:
            c.put(x, 29, ink[1])

    # 2. Petal 1: Back broad ruffled scarlet poppy petal cupping behind the bath
    back_petal = (
        ellipse_mask(12.2, 5.5, 5.8, 4.2, w, h)
        | ellipse_mask(19.3, 5.5, 5.8, 4.2, w, h)
        | ellipse_mask(15.7, 6.2, 7.5, 3.8, w, h)
    )
    back_out = inner_outline(back_petal)
    for (x, y) in back_petal:
        if (x, y) in back_out:
            c.put(x, y, red[0])
        else:
            if y <= 3:
                c.put(x, y, red[5] if x < 19 else red[4])
            elif y <= 5:
                c.put(x, y, red[4] if x < 18 else red[3])
            else:
                c.put(x, y, red[2] if x % 3 == 0 else red[3])

    # 3. Petal 2 (Left) & Petal 3 (Right): Broad side poppy petals cupping the tub
    left_petal = (
        ellipse_mask(5.5, 11.8, 4.6, 6.2, w, h)
        | ellipse_mask(4.5, 9.5, 3.6, 4.2, w, h)
    )
    left_out = inner_outline(left_petal)
    for (x, y) in left_petal:
        if (x, y) in left_out:
            c.put(x, y, red[0])
        else:
            if x <= 3 and y <= 12:
                c.put(x, y, red[5])
            elif x <= 5 and y <= 14:
                c.put(x, y, red[4] if (x + y) % 4 != 0 else red[3])
            elif y >= 16:
                c.put(x, y, red[2])
            else:
                c.put(x, y, red[3])

    right_petal = (
        ellipse_mask(26.0, 11.8, 4.6, 6.2, w, h)
        | ellipse_mask(27.0, 9.5, 3.6, 4.2, w, h)
    )
    right_out = inner_outline(right_petal)
    for (x, y) in right_petal:
        if (x, y) in right_out:
            c.put(x, y, red[0])
        else:
            if y <= 8 and x <= 27:
                c.put(x, y, red[4])
            elif x >= 28 or y >= 15:
                c.put(x, y, red[1] if y >= 15 and x >= 27 else red[2])
            else:
                c.put(x, y, red[3] if (x + y) % 4 != 0 else red[2])

    # 4. Blue bath cupped in the center (x = 6..25, y = 5..16)
    tub_outer = ellipse_mask(15.5, 10.6, 8.8, 5.2, w, h) | ellipse_mask(15.5, 11.6, 8.4, 4.8, w, h)
    tub_out = inner_outline(tub_outer)
    water_mask = ellipse_mask(15.5, 10.3, 7.0, 3.5, w, h)

    for (x, y) in tub_outer:
        if (x, y) in tub_out:
            c.put(x, y, blue[0])
        elif (x, y) not in water_mask:
            # Rounded blue enamel bath rim & front tub wall
            if y <= 8 and x <= 17:
                c.put(x, y, cw[5] if (y == 6 and 10 <= x <= 14) else blue[5])
            elif y <= 10:
                c.put(x, y, blue[4])
            elif x <= 14:
                c.put(x, y, blue[4] if y <= 14 else blue[3])
            else:
                c.put(x, y, blue[3] if y <= 14 else blue[2])
        else:
            # Shimmering blue bathwater surface in 3/4 top-down
            if (x, y - 1) not in water_mask:
                # Inner tub shadow lip right above water surface
                c.put(x, y, blue[1])
            elif (x, y - 2) not in water_mask and x < 20:
                c.put(x, y, blue[2])
            elif y <= 10:
                c.put(x, y, blue[3])
            else:
                c.put(x, y, blue[4])

    # Crisp water surface ripples & specular bath highlights
    c.hline(11, 16, 9, blue[5])
    c.put(12, 9, cw[5])
    c.hline(15, 20, 11, blue[5])
    c.hline(10, 14, 12, blue[5])
    c.put(18, 10, cw[4])

    # 5. Wooden axle & two hazelnut wheels (drawn BEFORE lowest front turned-down petal)
    c.hline(8, 23, 21, wood[0])
    c.hline(8, 23, 22, wood[5])
    c.hline(8, 23, 23, wood[2])
    c.hline(8, 23, 24, wood[0])
    # Cast shadow on axle next to where front petal drapes over it
    c.put(10, 22, wood[2])
    c.put(10, 23, wood[1])
    c.put(21, 22, wood[2])
    c.put(21, 23, wood[1])

    draw_hazelnut_wheel(c, 5.5, 23.0, is_left=True)
    draw_hazelnut_wheel(c, 26.0, 23.0, is_left=False)

    # 6. Petal 4: Lowest front scarlet poppy petal turned down over the axle
    # Upper waist hugs front of tub (x = 11..20, y = 14..18), lower ruffled skirt
    # drapes forward and down over the center of the axle (x = 10..21, y = 18..26),
    # leaving axle ends (x = 8..10 and x = 21..23) clearly visible entering the wheels!
    front_petal = set()
    for y in range(14, 27):
        if y == 14:
            x0, x1 = 11, 20
        elif y in (15, 16):
            x0, x1 = 10, 21
        elif y in (17, 18):
            x0, x1 = 11, 20
        elif y in (19, 20):
            x0, x1 = 10, 21
        elif y in (21, 22, 23, 24):
            x0, x1 = 10, 21
        elif y == 25:
            x0, x1 = 11, 20
        else:
            x0, x1 = 11, 20
        for x in range(x0, x1 + 1):
            # Ruffled double-lobed poppy petal bottom hem at y = 26
            if y == 26 and x in (11, 15, 16, 20):
                continue
            front_petal.add((x, y))

    front_out = inner_outline(front_petal)
    for (x, y) in front_petal:
        if (x, y) in front_out:
            c.put(x, y, red[0])
        else:
            # Bright rollover fold crest at y = 15..16 where petal turns downward
            if y == 15:
                c.put(x, y, red[5] if x <= 17 else red[4])
            elif y == 16:
                c.put(x, y, red[4] if x <= 16 else red[3])
            # Iconic dark velvety poppy base blotch just below the fold
            elif y in (17, 18) and 14 <= x <= 17:
                c.put(x, y, ink[0] if (y == 17 and x in (15, 16)) else red[0])
            elif y == 18 and x in (13, 18):
                c.put(x, y, red[1])
            # Subtle ridge highlight at y = 21 where petal drapes smoothly over the round axle underneath
            elif y == 21:
                c.put(x, y, red[5] if x <= 14 else (red[4] if x <= 18 else red[3]))
            elif y == 22:
                c.put(x, y, red[4] if x <= 15 else red[3])
            else:
                # Vertical poppy petal pleats shaded from top-left
                pleat = (x in (14, 18))
                if x <= 14:
                    c.put(x, y, red[2] if pleat else red[4])
                elif x <= 17:
                    c.put(x, y, red[3])
                else:
                    c.put(x, y, red[1] if pleat else red[2])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-fairy-pear-rowboat", 48, 32, draw_pear_rowboat),
        ("fa-fairy-spool-pedal-car", 48, 32, draw_spool_pedal_car),
        ("fa-fairy-poppy-bath-cart", 32, 32, draw_poppy_bath_cart),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, exp_w, exp_h, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()