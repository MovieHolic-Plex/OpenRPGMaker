import math
import os
import pathlib
import random
import sys
from PIL import Image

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, color)


def intersect_interval(a0, a1, b0, b1):
    lo = a0 if a0 > b0 else b0
    hi = a1 if a1 < b1 else b1
    return lo, hi


def linear_bound(c, rhs_min, rhs_max):
    # Solves rhs_min <= c * y <= rhs_max for y
    if abs(c) < 1e-9:
        if rhs_min <= 0.0 <= rhs_max:
            return -1e9, 1e9
        return 1e9, -1e9
    y0 = rhs_min / c
    y1 = rhs_max / c
    if y0 > y1:
        y0, y1 = y1, y0
    return y0, y1


def ray_aabb(x, sy, x0, x1, y0, y1, z0, z1):
    # Orthographic 3/4 ray: X = x, Z = sy + Y_up
    if x < x0 or x > x1:
        return None
    lo, hi = intersect_interval(y0, y1, z0 - sy, z1 - sy)
    if lo > hi:
        return None
    y_hit = hi
    z_hit = sy + y_hit
    if abs(z_hit - z1) <= abs(y_hit - y1) + 1e-6 and abs(z_hit - z1) < 1e-4:
        face = "front"
    elif abs(y_hit - y1) < 1e-4:
        face = "top"
    else:
        face = "front"
    return (y_hit, face, x - x0, y_hit - y0, z_hit - z0)


def ray_wedge(x, sy, x0, x1, x_crest, y_low, y_high, z0, z1):
    # Right-rising floor wedge from (x0, y_low) up to (x_crest, y_high), flat top x_crest..x1
    if x < x0 or x > x1:
        return None
    if x <= x_crest:
        t = (x - x0) / (x_crest - x0)
        y_top = y_low + t * (y_high - y_low)
    else:
        y_top = y_high
    lo, hi = intersect_interval(0.0, y_top, z0 - sy, z1 - sy)
    if lo > hi:
        return None
    y_hit = hi
    z_hit = sy + y_hit
    if abs(z_hit - z1) < 1e-4 and abs(y_hit - y_top) > 0.35:
        face = "front"
    elif abs(y_hit - y_top) < 1e-4:
        face = "slope" if x <= x_crest else "top"
    else:
        face = "front"
    return (y_hit, face, x - x0, y_hit, z_hit - z0, y_top)


def ray_tilted_folio(x, sy, x_br, y_br, theta_deg, thick, length, z0, z1):
    # 3D book tilted clockwise by theta_deg from vertical around bottom-right spine point (x_br, y_br)
    th = math.radians(theta_deg)
    ct = math.cos(th)
    st = math.sin(th)
    dx = x - x_br

    # u = thick + dx*ct - (Y_up - y_br)*st  in [0, thick]
    # => dx*ct + thick - thick <= (Y_up - y_br)*st <= dx*ct + thick
    dy_u0, dy_u1 = linear_bound(st, dx * ct, dx * ct + thick)

    # v = dx*st + (Y_up - y_br)*ct  in [0, length]
    # => -dx*st <= (Y_up - y_br)*ct <= length - dx*st
    dy_v0, dy_v1 = linear_bound(ct, -dx * st, length - dx * st)

    lo, hi = intersect_interval(y_br + dy_u0, y_br + dy_u1, y_br + dy_v0, y_br + dy_v1)
    lo, hi = intersect_interval(lo, hi, z0 - sy, z1 - sy)
    if lo > hi:
        return None

    y_hit = hi
    z_hit = sy + y_hit
    dy = y_hit - y_br
    u = thick + dx * ct - dy * st
    v = dx * st + dy * ct

    d_front = abs(z_hit - z1)
    d_top = abs(v - length)
    d_left = abs(u - 0.0)
    if d_front <= d_top + 1e-5 and d_front <= d_left + 1e-5:
        face = "spine"
    elif d_top <= d_left + 1e-5:
        face = "head"
    else:
        face = "cover"
    return (y_hit, face, u, v, z_hit - z0)


def draw_tumble_bookcase():
    w, h = 48, 32
    canvas = PixelCanvas(w, h)

    # 1. Soft opaque contact shadow on floor under walnut rack and wedge
    for y in range(27, 30):
        for x in range(2, 46):
            if y == 29 and (x < 4 or x > 44 or (32 <= x <= 35)):
                continue
            if y == 27 and 33 <= x <= 35:
                continue
            outer = (y == 29) or (x <= 3) or (x >= 44) or (33 <= x <= 35 and y == 28)
            canvas.set(x, y, PAL["pavement"][0] if outer else PAL["ink"][0])

    folios = [
        # (obj_id, ramp, x_br, y_br, theta_deg, thick, length)
        (1, "maple", 10.7, 3.8, 8.0, 5.2, 14.7),
        (2, "midori", 16.3, 3.8, 25.0, 5.2, 14.6),
        (3, "brick", 21.8, 3.8, 46.0, 5.2, 14.6),
        (4, "blue", 28.3, 3.6, 75.0, 5.2, 14.6),
    ]

    hit_grid = [[None for _ in range(w)] for _ in range(h)]

    for py in range(h):
        sy = py + 0.5
        for px in range(w):
            x = px + 0.5
            best = None  # (y_hit, obj_id, mat_ramp, color)

            # Walnut rack back rail
            r = ray_aabb(x, sy, 5.0, 31.2, 3.6, 9.4, 19.6, 20.9)
            if r is not None:
                yh, face, lx, ly, lz = r
                if face == "top":
                    col = PAL["wood"][4] if lx < 14 else PAL["darkwood"][5]
                else:
                    col = PAL["darkwood"][2] if ly < 2.5 else PAL["darkwood"][3]
                best = (yh, 10, "darkwood", col)

            # Walnut rack trough shelf & front apron
            r = ray_aabb(x, sy, 5.0, 31.2, 1.0, 3.8, 19.6, 28.0)
            if r is not None and (best is None or r[0] > best[0]):
                yh, face, lx, ly, lz = r
                if face == "top":
                    col = PAL["darkwood"][2] if lx < 22 else PAL["darkwood"][3]
                else:
                    if ly > 2.0:
                        col = PAL["wood"][4] if lx < 13 else PAL["darkwood"][5]
                    elif ly > 1.0:
                        col = PAL["darkwood"][4] if ((px + py) % 5 != 0) else PAL["wood"][3]
                    else:
                        col = PAL["darkwood"][2]
                best = (yh, 11, "darkwood", col)

            # Walnut rack left upright post (with stub foot)
            r = ray_aabb(x, sy, 2.0, 5.5, 0.0, 12.2, 19.6, 28.0)
            if r is not None and (best is None or r[0] > best[0]):
                yh, face, lx, ly, lz = r
                if face == "top":
                    if lx < 1.3 or lz < 1.4:
                        col = PAL["wood"][5]
                    elif lx > 2.5:
                        col = PAL["darkwood"][5]
                    else:
                        col = PAL["wood"][4]
                else:
                    if ly > 10.8:
                        col = PAL["wood"][5]
                    elif lx < 1.4:
                        col = PAL["wood"][4]
                    elif lx < 2.5:
                        col = PAL["darkwood"][4] if (py % 3 != 0) else PAL["wood"][3]
                    else:
                        col = PAL["darkwood"][2]
                best = (yh, 12, "darkwood", col)

            # Walnut rack low right end-stop
            r = ray_aabb(x, sy, 29.8, 32.8, 0.0, 4.0, 19.6, 28.0)
            if r is not None and (best is None or r[0] > best[0]):
                yh, face, lx, ly, lz = r
                if face == "top":
                    col = PAL["wood"][4] if lx < 1.5 else PAL["darkwood"][4]
                else:
                    if ly > 3.0:
                        col = PAL["darkwood"][5]
                    elif lx < 1.6:
                        col = PAL["darkwood"][3]
                    else:
                        col = PAL["darkwood"][2]
                best = (yh, 13, "darkwood", col)

            # Cedar wedge beyond the rack
            rw = ray_wedge(x, sy, 35.0, 45.5, 44.3, 1.0, 8.7, 20.5, 27.5)
            if rw is not None and (best is None or rw[0] > best[0]):
                yh, face, lx, ly, lz, y_top = rw
                if face in ("slope", "top"):
                    # Folio 4 casts a contact shadow on the left-center part of the wedge ramp
                    if x < 42.7 and 1.2 < lz < 6.2:
                        col = PAL["cedar"][3] if x < 41.2 else PAL["cedar"][4]
                    elif face == "top":
                        col = PAL["cedar"][6] if lz < 2.2 else PAL["cedar"][5]
                    else:
                        if lz > 5.6:
                            col = PAL["cedar"][6]
                        elif ((px + py) % 4 == 0):
                            col = PAL["cedar"][4]
                        else:
                            col = PAL["cedar"][5]
                else:
                    if y_top - ly < 1.0:
                        col = PAL["cedar"][5]
                    elif lx > 9.2:
                        col = PAL["cedar"][2]
                    elif (px + py * 2) % 5 == 0:
                        col = PAL["cedar"][2]
                    else:
                        col = PAL["cedar"][3]
                best = (yh, 20, "cedar", col)

            # Four thick leaning folios
            for fid, ramp, x_br, y_br, th, thick, length in folios:
                rf = ray_tilted_folio(x, sy, x_br, y_br, th, thick, length, 20.6, 27.3)
                if rf is not None and (best is None or rf[0] > best[0]):
                    yh, face, u, v, lz = rf
                    cols = PAL[ramp]
                    mat = ramp

                    if face == "head":
                        # Top plane: 1px leather cover boards wrapping a cream page block
                        if u < 0.95 or u > thick - 0.95:
                            col = cols[4] if u < 1.0 else cols[3]
                        else:
                            mat = "cream"
                            stripe = int(u * 2.2 + lz * 0.4) % 3
                            if lz < 1.2:
                                col = PAL["cream"][6]
                            elif stripe == 0:
                                col = PAL["cream"][4]
                            elif u > thick - 1.8:
                                col = PAL["cream"][3]
                            else:
                                col = PAL["cream"][5]

                    elif face == "cover":
                        # Upper-left leaning cover face, tilted toward top-left light
                        in_border = (1.6 < v < length - 1.6) and (1.1 < lz < 5.5)
                        on_frame = (
                            (1.5 <= v <= 2.4 or length - 2.4 <= v <= length - 1.5) and (1.1 <= lz <= 5.5)
                        ) or (
                            (1.0 <= lz <= 1.8 or 4.8 <= lz <= 5.6) and (1.5 <= v <= length - 1.5)
                        )
                        center_emblem = (
                            fid == 4
                            and abs(v - length * 0.53) + abs(lz - 3.3) * 1.3 < 2.1
                        )
                        if fid == 4 and (center_emblem or (on_frame and (px + py) % 2 == 0)):
                            mat = "yellow"
                            col = PAL["yellow"][5] if center_emblem else PAL["yellow"][3]
                        else:
                            if v > length - 2.0 or lz < 1.4:
                                col = cols[5]
                            elif in_border and (px + py) % 4 == 0:
                                col = cols[3]
                            elif v < 3.0:
                                col = cols[3]
                            else:
                                col = cols[4]

                    else:
                        # Front spine face with cylindrical shading and 3 raised gold spine ribs
                        rib = (
                            abs(v - 3.2) < 0.62
                            or abs(v - 7.4) < 0.62
                            or abs(v - 11.6) < 0.62
                        )
                        if rib and 0.6 < u < thick - 0.6:
                            mat = "yellow"
                            if u < 2.1:
                                col = PAL["yellow"][5]
                            elif u < 3.6:
                                col = PAL["yellow"][4]
                            else:
                                col = PAL["yellow"][2]
                        else:
                            if u < 1.5:
                                col = cols[4]
                            elif u < 2.8:
                                col = cols[5] if v > 8.0 else cols[4]
                            elif u < 4.0:
                                col = cols[3]
                            else:
                                col = PAL["navy"][1] if ramp == "blue" else cols[2]

                    best = (yh, fid, mat, col)

            hit_grid[py][px] = best

    # Material-locked outlining pass (darkest shade of each material's own ramp)
    for py in range(h):
        for px in range(w):
            cell = hit_grid[py][px]
            if cell is None:
                continue
            yh, oid, mat, col = cell
            is_outline = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = px + dx, py + dy
                if not (0 <= nx < w and 0 <= ny < h):
                    is_outline = True
                    break
                ncell = hit_grid[ny][nx]
                if ncell is None:
                    is_outline = True
                    break
                nyh, noid, _, _ = ncell
                if noid != oid and yh > nyh + 0.45:
                    # Foreground object overlapping a background object
                    if not (10 <= oid <= 13 and 10 <= noid <= 13 and yh - nyh < 1.2):
                        is_outline = True
                        break

            if is_outline:
                out_col = PAL["navy"][0] if mat == "blue" else PAL[mat][0]
                canvas.set(px, py, out_col)
            else:
                canvas.set(px, py, col)

    return canvas.img


def draw_stair_spine_desk():
    w, h = 48, 32
    canvas = PixelCanvas(w, h)

    # Rounded cylinder vertical arch profile across a 12px wide book spine
    curve = [0, 1, 1, 2, 2, 2, 2, 2, 2, 1, 1, 0]

    # Three upright blue volumes at staggered forward Z-depths:
    # Left: base_y=23 (peaks y=25), Center: base_y=25 (peaks y=27), Right: base_y=27 (peaks y=29)
    volumes = [
        (6, 23, 0),   # recessed under slab overhang
        (18, 25, 2),  # projects 2px forward at slab lip
        (30, 27, 4),  # projects 4px forward out from under slab lip
    ]

    # 1. Staggered floor contact shadow under the three projecting spines
    for vx, base_y, _ in volumes:
        for i in range(12):
            x = vx + i
            yb = base_y + curve[i]
            canvas.set(x, yb + 1, PAL["ink"][0])
            if 1 <= i <= 10:
                canvas.set(x, yb + 2, PAL["pavement"][0])
    canvas.set(5, 24, PAL["pavement"][0])
    canvas.set(42, 28, PAL["pavement"][0])

    # 2. Draw the three upright blue volumes beneath the writing slab (y >= 15)
    for idx, (vx, base_y, protrude) in enumerate(volumes):
        for i in range(12):
            x = vx + i
            c_dy = curve[i]
            y_bot = base_y + c_dy
            y_spine_top = 14 + max(0, protrude - 2) + (c_dy if protrude > 0 else 0)
            if idx == 1:
                y_spine_top = 14 + (1 if c_dy == 2 else 0)
            elif idx == 2:
                y_spine_top = 15 + c_dy

            # Protruding 3/4 top cap of the volume (page block + curved blue spine arch)
            if y_spine_top > 15:
                for y in range(15, y_spine_top):
                    if i == 0:
                        canvas.set(x, y, PAL["navy"][0] if idx == 0 else PAL["blue"][3])
                    elif i == 11:
                        canvas.set(x, y, PAL["navy"][0])
                    elif y == 15:
                        # Subtle overhang shadow from the slab onto the protruding page block
                        canvas.set(x, y, PAL["cream"][2] if i > 7 else PAL["cream"][3])
                    else:
                        # Cream page block with gold/blue headband right behind spine rim
                        if y == y_spine_top - 1 and (i % 2 == 0):
                            canvas.set(x, y, PAL["yellow"][3])
                        else:
                            canvas.set(x, y, PAL["cream"][5] if i < 7 else PAL["cream"][4])

            # Cylindrical blue spine shading from y_spine_top down to y_bot
            for y in range(max(15, y_spine_top), y_bot + 1):
                # Outer left/right borders and bottom outline
                if y == y_bot:
                    canvas.set(x, y, PAL["navy"][0])
                    continue
                if i == 0:
                    # Exposed left cover step where Center/Right volume projects ahead of neighbor
                    prev_bot = volumes[idx - 1][1] + curve[11] if idx > 0 else 0
                    if idx > 0 and y > 15 and (y > prev_bot or protrude > volumes[idx - 1][2]):
                        canvas.set(x, y, PAL["navy"][0] if y == 15 else PAL["blue"][3])
                    else:
                        canvas.set(x, y, PAL["navy"][0])
                    continue
                if i == 11:
                    canvas.set(x, y, PAL["navy"][0])
                    continue

                # Top rim highlight on protruding rounded spine lip
                if protrude > 0 and y == y_spine_top:
                    if i in (2, 3, 4, 5):
                        canvas.set(x, y, PAL["blue"][5])
                    elif i in (1, 6, 7, 8):
                        canvas.set(x, y, PAL["blue"][4])
                    else:
                        canvas.set(x, y, PAL["blue"][2])
                    continue

                # Cast shadow directly beneath slab overhang on recessed/flush areas
                if protrude == 0 and y in (15, 16):
                    canvas.set(x, y, PAL["navy"][1] if y == 15 else PAL["blue"][1])
                    continue
                if protrude == 2 and y == 15 and c_dy < 2:
                    canvas.set(x, y, PAL["blue"][1])
                    continue

                # Curved horizontal gold spine ribs following cylinder depth
                band1 = (base_y - 6) + c_dy
                band2 = (base_y - 2) + c_dy
                emblem = (y == (base_y - 4) + c_dy) and (i in (5, 6))
                if y in (band1, band2):
                    if i in (2, 3, 4):
                        canvas.set(x, y, PAL["yellow"][5])
                    elif i in (5, 6, 7):
                        canvas.set(x, y, PAL["yellow"][4])
                    elif i in (1, 8, 9):
                        canvas.set(x, y, PAL["yellow"][2])
                    else:
                        canvas.set(x, y, PAL["yellow"][1])
                    continue
                if emblem:
                    canvas.set(x, y, PAL["yellow"][4] if i == 5 else PAL["yellow"][3])
                    continue

                # Smooth 5-shade rounded cylindrical blue volume shading (top-left light)
                if i == 1:
                    col = PAL["blue"][3] if idx > 0 else PAL["blue"][2]
                elif i in (2, 3):
                    col = PAL["blue"][5] if y < base_y - 2 else PAL["blue"][4]
                elif i in (4, 5):
                    col = PAL["blue"][4]
                elif i in (6, 7):
                    col = PAL["blue"][3]
                elif i in (8, 9):
                    col = PAL["blue"][2]
                else:
                    col = PAL["blue"][1] if y < base_y - 3 else PAL["navy"][1]

                # Subtle leather grain texture pip
                if (x * 3 + y * 5) % 13 == 0 and 3 <= i <= 8:
                    col = PAL["blue"][3] if i <= 4 else PAL["blue"][2]
                canvas.set(x, y, col)

        # Crisp dark crease behind left step wall of projecting volumes
        if idx > 0:
            prev_x = vx - 1
            prev_bot = volumes[idx - 1][1] + curve[11]
            for y in range(15, prev_bot + 1):
                canvas.set(prev_x, y, PAL["navy"][0])

    # 3. Broad Cream Writing Slab resting across the tops of all three volumes
    # Top surface: x=2..45, y=1..11 (37% of object height); Front thickness: y=12..14
    for y in range(1, 15):
        for x in range(2, 46):
            # Chamfered outer slab corners
            if (y == 1 and x in (2, 45)) or (y == 14 and x in (2, 45)):
                continue

            # Material outline in cream[0]
            if (
                (y == 1 and 3 <= x <= 44)
                or (y == 14 and 3 <= x <= 44)
                or (x == 2 and 2 <= y <= 13)
                or (x == 45 and 2 <= y <= 13)
                or (y == 2 and x in (2, 45))
            ):
                canvas.set(x, y, PAL["cream"][0])
                continue

            # Top plane of broad cream writing slab (y = 2..10, front bevel at y = 11)
            if y <= 10:
                if y == 2 or x == 3:
                    col = PAL["cream"][6]
                elif x == 44:
                    col = PAL["cream"][3]
                elif (y == 4 and 6 <= x <= 41) or (y == 9 and 6 <= x <= 41) or (x in (6, 41) and 4 <= y <= 9):
                    # Subtle carved desk margin groove
                    if y == 4 or x == 6:
                        col = PAL["cream"][4]
                    else:
                        col = PAL["cream"][6] if x < 34 else PAL["cream"][5]
                else:
                    if x + y * 2 < 34:
                        col = PAL["cream"][5]
                    elif x + y * 2 < 52:
                        col = PAL["cream"][5] if (x + y) % 3 != 0 else PAL["cream"][4]
                    else:
                        col = PAL["cream"][4]
                    # Tiny bright polish flecks near top-left
                    if y == 3 and x in (8, 9, 10, 14, 15):
                        col = PAL["cream"][6]
                canvas.set(x, y, col)

            elif y == 11:
                # Top-to-front crisp edge highlight bevel
                if x < 26:
                    col = PAL["cream"][6]
                elif x < 39:
                    col = PAL["cream"][5]
                else:
                    col = PAL["cream"][4]
                canvas.set(x, y, col)

            elif y == 12:
                # Upper front slab thickness
                if x < 16:
                    col = PAL["cream"][4]
                elif x < 37:
                    col = PAL["cream"][3]
                else:
                    col = PAL["cream"][2]
                canvas.set(x, y, col)

            elif y == 13:
                # Lower front slab thickness
                if x < 34:
                    col = PAL["cream"][2]
                else:
                    col = PAL["cream"][1]
                canvas.set(x, y, col)

    return canvas.img


def draw_satchel_backrest():
    w, h = 32, 32
    canvas = PixelCanvas(w, h)

    # 1. Floor contact shadow under open satchel seat and around/inside flat floor handle
    for x in range(5, 28):
        canvas.set(x, 26, PAL["ink"][0])
        if 6 <= x <= 26:
            canvas.set(x, 27, PAL["pavement"][0])
    # Shadow around and through the flat floor handle loop
    for x in range(11, 21):
        canvas.set(x, 27, PAL["ink"][0])
        canvas.set(x, 30, PAL["pavement"][0])
    canvas.set(28, 25, PAL["pavement"][0])

    # 2. Upright stiff chestnut flap braced at the back (x=5..26, y=1..12)
    for y in range(1, 13):
        x_min = 7 if y == 1 else (6 if y == 2 else 5)
        x_max = 24 if y == 1 else (25 if y == 2 else 26)
        for x in range(x_min, x_max + 1):
            is_border = (
                y == 1
                or (y == 2 and x in (6, 25))
                or (y == 3 and x in (5, 26))
                or x == x_min
                or x == x_max
            )
            if is_border:
                canvas.set(x, y, PAL["cha"][0])
                continue

            # 2px visible 3/4 top thickness plane of the upright stiff leather flap
            if y == 2:
                canvas.set(x, y, PAL["cha"][6] if x < 19 else PAL["cha"][5])
            elif y == 3:
                canvas.set(x, y, PAL["cha"][5] if x < 18 else PAL["cha"][4])
            else:
                # Upright front/inner face of stiff flap
                if x == 6 or y == 4:
                    # Saddle-stitched inner flap trim
                    stitch = ((x + y) % 2 == 0) and (7 <= x <= 24)
                    canvas.set(x, y, PAL["cha"][6] if stitch else PAL["cha"][4])
                elif x == 25:
                    stitch = (y % 2 == 0)
                    canvas.set(x, y, PAL["cha"][5] if stitch else PAL["cha"][2])
                elif y >= 10:
                    canvas.set(x, y, PAL["cha"][2])
                elif x + y < 24:
                    canvas.set(x, y, PAL["cha"][4])
                elif x > 20:
                    canvas.set(x, y, PAL["cha"][2])
                else:
                    canvas.set(x, y, PAL["cha"][3])

    # Two vertical satchel buckle straps & brass tongues on the upright flap
    for sx in (9, 21):
        for y in range(2, 9):
            canvas.set(sx, y, PAL["floorwood"][3] if y < 6 else PAL["floorwood"][2])
            canvas.set(sx + 1, y, PAL["floorwood"][2] if y < 6 else PAL["floorwood"][1])
        # Brass strap tip / buckle hardware
        canvas.set(sx, 5, PAL["yellow"][5])
        canvas.set(sx + 1, 5, PAL["yellow"][4])
        canvas.set(sx, 6, PAL["yellow"][3])
        canvas.set(sx + 1, 6, PAL["yellow"][2])

    # Center vintage brass turn-lock eyelet plate on the flap
    canvas.rect(14, 5, 17, 6, PAL["yellow"][3])
    canvas.set(14, 5, PAL["yellow"][5])
    canvas.set(15, 5, PAL["yellow"][4])
    canvas.set(17, 6, PAL["yellow"][1])

    # 3. Side leather gusset braces holding the stiff flap upright (left x=3..6, right x=25..28)
    for y in range(7, 15):
        # Left angled gusset brace (lit by top-left light)
        lx = 4 if y < 10 else 3
        canvas.set(lx, y, PAL["cha"][0])
        for x in range(lx + 1, 6):
            canvas.set(x, y, PAL["cha"][5] if x == lx + 1 else PAL["cha"][4])
        # Right angled gusset brace (shaded side)
        rx = 27 if y < 10 else 28
        canvas.set(rx, y, PAL["cha"][0])
        for x in range(26, rx):
            canvas.set(x, y, PAL["cha"][3] if y < 10 else PAL["cha"][2])
    # Brass gusset rivets
    canvas.set(5, 9, PAL["yellow"][5])
    canvas.set(26, 9, PAL["yellow"][3])

    # 4. Open chestnut satchel seat base (side walls & front tray cradling cushion)
    for y in range(13, 26):
        x0 = 3 if y < 23 else (4 if y < 25 else 5)
        x1 = 28 if y < 23 else (27 if y < 25 else 26)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 25:
                canvas.set(x, y, PAL["cha"][0])
            elif x <= 6 and y < 22:
                # Left open leather wall rim (3/4 top edge + outer cheek)
                canvas.set(x, y, PAL["cha"][5] if x == 4 else PAL["cha"][4])
            elif x >= 25 and y < 22:
                # Right open leather wall rim
                canvas.set(x, y, PAL["cha"][3] if x == 26 else PAL["cha"][2])
            elif y == 22:
                canvas.set(x, y, PAL["cha"][5] if x < 14 else (PAL["cha"][4] if x < 22 else PAL["cha"][3]))
            elif y == 23:
                canvas.set(x, y, PAL["cha"][4] if x < 12 else (PAL["cha"][3] if x < 22 else PAL["cha"][2]))
            elif y == 24:
                canvas.set(x, y, PAL["cha"][2] if x < 18 else PAL["cha"][1])

    # Matching lower brass buckle receivers on the front satchel base wall
    for sx in (9, 21):
        canvas.set(sx, 23, PAL["yellow"][4])
        canvas.set(sx + 1, 23, PAL["yellow"][3])
        canvas.set(sx, 24, PAL["floorwood"][1])
        canvas.set(sx + 1, 24, PAL["yellow"][2])

    # 5. Plump square blue cushion nestled inside the open satchel seat (x=6..25, y=11..22)
    for y in range(11, 23):
        for x in range(6, 26):
            if (y == 11 and x in (6, 25)) or (y == 22 and x in (6, 25)):
                continue
            # Dark blue/navy material outline around cushion where it meets backrest & leather tray
            if y == 11 or y == 22 or x == 6 or x == 25:
                canvas.set(x, y, PAL["blue"][0] if y < 20 else PAL["navy"][0])
                continue

            # Top plane of square blue cushion (y = 12..18, 7px interior + 2px borders = ~35% top view)
            if y <= 18:
                if (y == 12 and 8 <= x <= 16) or (x == 7 and 12 <= y <= 15):
                    col = PAL["blue"][5]
                elif x + y < 27:
                    col = PAL["blue"][4]
                elif x >= 22 or (y == 12 and x >= 19):
                    col = PAL["blue"][2]
                else:
                    col = PAL["blue"][3]
                canvas.set(x, y, col)

            elif y == 19:
                # Corded front cushion piping seam separating top plane from front bolster
                if x < 15:
                    col = PAL["blue"][5] if x < 10 else PAL["blue"][4]
                elif x < 21:
                    col = PAL["blue"][3]
                else:
                    col = PAL["blue"][2]
                canvas.set(x, y, col)

            elif y == 20:
                # Plush front cushion bolster
                col = PAL["blue"][3] if x < 11 else (PAL["blue"][2] if x < 20 else PAL["blue"][1])
                canvas.set(x, y, col)

            elif y == 21:
                # Shaded underside of front cushion bolster tucked into leather rim
                col = PAL["blue"][1] if x < 17 else PAL["navy"][1]
                canvas.set(x, y, col)

    # Central tufted cushion button & subtle diagonal pleat creases on top plane
    canvas.set(15, 15, PAL["navy"][1])
    canvas.set(16, 15, PAL["blue"][2])
    canvas.set(15, 16, PAL["blue"][2])
    canvas.set(16, 16, PAL["blue"][5])
    canvas.set(14, 14, PAL["blue"][2])
    canvas.set(17, 14, PAL["blue"][2])
    canvas.set(14, 17, PAL["blue"][4])
    canvas.set(17, 17, PAL["blue"][2])

    # 6. Chestnut carry handle lying flat against the floor in front (x=10..21, y=25..30)
    # Brass D-ring mounts attaching handle to lower front satchel edge
    canvas.set(11, 25, PAL["yellow"][5])
    canvas.set(12, 25, PAL["yellow"][3])
    canvas.set(19, 25, PAL["yellow"][4])
    canvas.set(20, 25, PAL["yellow"][2])

    # Left and right handle strap arms flat on floor
    for y in (26, 27, 28):
        canvas.set(10, y, PAL["cha"][0])
        canvas.set(11, y, PAL["cha"][5])
        canvas.set(12, y, PAL["cha"][4] if y < 28 else PAL["cha"][5])
        canvas.set(13, y, PAL["cha"][0])

        canvas.set(18, y, PAL["cha"][0])
        canvas.set(19, y, PAL["cha"][4])
        canvas.set(20, y, PAL["cha"][3])
        canvas.set(21, y, PAL["cha"][0])

    # Hollow floor gap clearly visible inside the flat handle loop (x=14..17, y=26..27)
    for x in range(14, 18):
        canvas.set(x, 26, PAL["ink"][0])
        canvas.set(x, 27, PAL["pavement"][0])
        canvas.set(x, 28, PAL["cha"][0])

    # Horizontal grip bar lying flat on the floor (y=28..30)
    for x in range(11, 21):
        if x in (11, 12, 13, 14, 15):
            grip_col = PAL["cha"][6] if x in (13, 14, 15) else PAL["cha"][5]
        elif x in (16, 17, 18):
            grip_col = PAL["cha"][5]
        else:
            grip_col = PAL["cha"][3]
        canvas.set(x, 29, grip_col)
        canvas.set(x, 30, PAL["cha"][0])
    canvas.set(10, 29, PAL["cha"][0])
    canvas.set(21, 29, PAL["cha"][0])

    return canvas.img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")

    px = img.load()
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-tumble-bookcase", 48, 32, draw_tumble_bookcase),
        ("fa-library-stair-spine-desk", 48, 32, draw_stair_spine_desk),
        ("fa-library-satchel-backrest", 32, 32, draw_satchel_backrest),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, exp_w, exp_h, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()