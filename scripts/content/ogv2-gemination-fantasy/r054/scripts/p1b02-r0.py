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
        self.px = self.img.load()

    def set(self, x, y, rgb):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            if rgb is None:
                self.px[ix, iy] = (0, 0, 0, 0)
            else:
                self.px[ix, iy] = (rgb[0], rgb[1], rgb[2], 255)

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px[ix, iy]
        return (0, 0, 0, 0)

    def is_opaque(self, x, y):
        return self.get(x, y)[3] == 255

    def hline(self, x0, x1, y, rgb):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(int(x0), int(x1) + 1):
            self.set(x, y, rgb)

    def vline(self, x, y0, y1, rgb):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(int(y0), int(y1) + 1):
            self.set(x, y, rgb)

    def rect(self, x0, y0, x1, y1, rgb):
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.set(x, y, rgb)

    def poly_mask(self, points):
        m = Image.new("1", (self.w, self.h), 0)
        d = ImageDraw.Draw(m)
        d.polygon([(int(px), int(py)) for px, py in points], fill=1)
        mp = m.load()
        out = set()
        for y in range(self.h):
            for x in range(self.w):
                if mp[x, y]:
                    out.add((x, y))
        return out


def ellipse_set(w, h, cx, cy, rx, ry):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def is_border4(pt, mask):
    x, y = pt
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def dist_point_to_seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    projx = ax + t * vx
    projy = ay + t * vy
    return math.hypot(px - projx, py - projy)


def validate_sprite(img, expected_size, sprite_id):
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
                        f"{sprite_id}: pixel #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def draw_tilted_oil_press():
    w, h = 48, 32
    c = SpriteCanvas(w, h)
    stone = PAL["stone"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    straw = PAL["straw"]
    steel = PAL["steel"]
    soil = PAL["soil"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cha = PAL["cha"]

    # 1. Ground contact shadows (opaque dark soil ramp shades)
    for x, y in ellipse_set(w, h, 6.0, 26.2, 4.4, 1.9):
        c.set(x, y, soil[1])
    for x, y in ellipse_set(w, h, 6.0, 26.0, 3.2, 1.2):
        c.set(x, y, soil[0])

    for x, y in ellipse_set(w, h, 19.8, 27.6, 10.6, 2.5):
        c.set(x, y, soil[1])
    for x, y in ellipse_set(w, h, 19.8, 27.4, 8.8, 1.8):
        c.set(x, y, soil[0])

    for x, y in ellipse_set(w, h, 38.8, 28.6, 7.6, 2.2):
        c.set(x, y, soil[1])
    for x, y in ellipse_set(w, h, 38.8, 28.4, 6.0, 1.5):
        c.set(x, y, soil[0])

    # 2. Back cheek of stone fulcrum upright (behind oak lever)
    back_pier = set()
    for y in range(3, 13):
        for x in range(5, 11):
            if y == 3 and x in (5, 10):
                continue
            back_pier.add((x, y))
    for x, y in back_pier:
        if is_border4((x, y), back_pier):
            c.set(x, y, stone[0])
        elif y <= 5:
            c.set(x, y, stone[6] if x <= 7 else stone[5])
        elif x <= 8:
            c.set(x, y, stone[3])
        else:
            c.set(x, y, stone[2])

    # 3. Carved stone press bed & projecting stone lip
    bed_top = ellipse_set(w, h, 19.5, 20.6, 9.6, 3.7)
    bed_body = set(bed_top)
    for x, y in list(bed_top):
        for dy in range(1, 5):
            bed_body.add((x, y + dy))

    # Projecting stone lip jutting rightwards over left rim of oil bowl
    lip_mask = set()
    for x in range(26, 35):
        y_top = 19 if x <= 32 else 20
        y_bot = 23 if x <= 33 else 22
        for y in range(y_top, y_bot + 1):
            lip_mask.add((x, y))

    full_stone_bed = bed_body | lip_mask
    for x, y in full_stone_bed:
        if is_border4((x, y), full_stone_bed):
            c.set(x, y, stone[0])
            continue
        if (x, y) in bed_top:
            if x + y <= 38:
                c.set(x, y, stone[6] if x < 15 else stone[5])
            elif x < 23:
                c.set(x, y, stone[4])
            else:
                c.set(x, y, stone[3])
        elif (x, y) in lip_mask and x >= 28:
            if y <= 20:
                c.set(x, y, stone[5] if x <= 31 else stone[4])
            elif y == 21:
                c.set(x, y, stone[4])
            else:
                c.set(x, y, stone[2] if x <= 31 else stone[1])
        else:
            # Front vertical carved stone wall
            if x in (14, 19, 24) and y >= 24:
                c.set(x, y, stone[1])
            elif x in (15, 20) and y >= 24:
                c.set(x, y, stone[4])
            elif x <= 14:
                c.set(x, y, stone[4] if y <= 25 else stone[3])
            elif x <= 22:
                c.set(x, y, stone[3] if y <= 25 else stone[2])
            else:
                c.set(x, y, stone[2] if y <= 25 else stone[1])

    # Recessed circular oil trough on top plane of stone press bed
    trough = ellipse_set(w, h, 19.5, 20.7, 7.6, 2.4)
    for x, y in trough:
        if (x, y - 1) not in trough:
            c.set(x, y, stone[1])
        else:
            if x <= 16:
                c.set(x, y, yellow[3] if (x + y) % 2 == 0 else orange[3])
            elif x <= 23:
                c.set(x, y, orange[3] if y >= 21 else orange[2])
            else:
                c.set(x, y, yellow[4] if y == 21 else orange[3])

    # Carved amber oil channel running out along the projecting stone lip
    for x in range(25, 35):
        c.set(x, 20, orange[2] if x < 31 else orange[3])
        c.set(x, 21, yellow[4] if x in (28, 31, 33, 34) else yellow[3])
        if x >= 28:
            c.set(x, 19, stone[5] if x <= 31 else stone[4])
            c.set(x, 18 if x <= 31 else 19, stone[0])
            c.set(x, 22, stone[4] if x <= 31 else stone[3])

    # 4. Stack of 3 round woven olive-press mats (scourtins)
    mat_specs = [
        (19.5, 19.3, 7.1, 2.1, 2),
        (19.5, 16.7, 7.3, 2.1, 2),
        (19.5, 14.1, 7.1, 2.2, 2),
    ]
    for idx, (mcx, mcy, mrx, mry, mthick) in enumerate(mat_specs):
        m_top = ellipse_set(w, h, mcx, mcy, mrx, mry)
        m_all = set(m_top)
        for x, y in list(m_top):
            for dy in range(1, mthick + 1):
                m_all.add((x, y + dy))
        for x, y in m_all:
            if is_border4((x, y), m_all):
                c.set(x, y, straw[0])
                continue
            if idx == 2 and (x, y) in m_top:
                # Clearly visible 3/4 woven top plane on uppermost mat
                weave = (x + y * 2) % 3
                if x <= 17:
                    c.set(x, y, straw[5] if weave == 0 else straw[4])
                elif x <= 22:
                    c.set(x, y, straw[4] if weave != 2 else straw[3])
                else:
                    c.set(x, y, straw[3] if weave == 0 else straw[2])
            else:
                # Bulging woven straw front edge with vertical/diagonal fiber ribs
                rib = (x + idx) % 2 == 0
                if x <= 15:
                    c.set(x, y, straw[4] if rib else straw[3])
                elif x <= 22:
                    c.set(x, y, straw[3] if rib else straw[2])
                else:
                    c.set(x, y, straw[2] if rib else straw[1])
        # Glistening pressed amber oil droplets seeping between mats
        c.set(16 + idx * 2, int(mcy + mry) + 1, orange[3])
        c.set(22 - idx, int(mcy + mry) + 1, yellow[3])

    # Heavy dark hardwood pressing platen centered atop the upper mat
    platen = set()
    for y in range(11, 15):
        for x in range(16, 24):
            if (y == 11 or y == 14) and x in (16, 23):
                continue
            platen.add((x, y))
    for x, y in platen:
        if is_border4((x, y), platen):
            c.set(x, y, darkwood[0])
        elif y <= 12:
            c.set(x, y, floorwood[4] if x <= 19 else floorwood[3])
        else:
            c.set(x, y, floorwood[2] if x <= 20 else floorwood[1])

    # 5. Heavy oak lever beam sloping from left fulcrum over press mats to right
    beam_mask = set()
    beam_y0 = {}
    for x in range(2, 46):
        y0 = int(round(3.1 + (x - 2) * 0.162))
        beam_y0[x] = y0
        for dy in range(8):
            beam_mask.add((x, y0 + dy))

    for x, y in beam_mask:
        y0 = beam_y0[x]
        dy = y - y0
        if is_border4((x, y), beam_mask):
            c.set(x, y, wood[0])
            continue
        if x == 44:
            # 3/4 end-grain cap on right tip
            c.set(x, y, wood[3] if dy <= 3 else wood[2])
        elif dy in (1, 2):
            # 3/4 visible top plane of oak beam (~35% of beam height)
            grain = (x + dy * 5) % 9 == 0
            if dy == 1 and x < 30:
                c.set(x, y, wood[5] if grain else wood[6])
            else:
                c.set(x, y, wood[4] if grain else wood[5])
        elif dy == 3:
            # Crisp 3/4 front-top bevel highlight ridge
            c.set(x, y, wood[6] if x < 26 else wood[5])
        elif dy == 4:
            grain = (x * 3 + y) % 7 == 0
            c.set(x, y, wood[3] if grain else wood[4])
        elif dy == 5:
            if x in (26, 27):
                c.set(x, y, wood[1])  # Oak knot
            else:
                c.set(x, y, wood[2] if (x + y) % 6 == 0 else wood[3])
        else:
            c.set(x, y, wood[2] if x < 22 else wood[1])

    # Forged iron reinforcing bands wrapped around the heavy oak beam
    for bx in (19, 40):
        for x in range(bx, bx + 2):
            y0 = beam_y0[x]
            c.set(x, y0, steel[0])
            c.set(x, y0 + 1, steel[5])
            c.set(x, y0 + 2, steel[4])
            c.set(x, y0 + 3, steel[6])
            c.set(x, y0 + 4, steel[3])
            c.set(x, y0 + 5, steel[2])
            c.set(x, y0 + 6, steel[1])
            c.set(x, y0 + 7, steel[0])
        c.set(bx, beam_y0[bx] + 4, steel[5])

    # 6. Front cheek of left stone fulcrum pier (in front of lever) + steel pivot pin
    front_pier = set()
    for y in range(7, 27):
        for x in range(3, 9):
            if y == 7 and x in (3, 8):
                continue
            if y == 26 and x in (3, 8):
                continue
            front_pier.add((x, y))

    for x, y in front_pier:
        if is_border4((x, y), front_pier):
            c.set(x, y, stone[0])
        elif y <= 9:
            # 3/4 top cap plane of stone upright
            c.set(x, y, stone[6] if x <= 5 else stone[5])
        elif y in (14, 19, 23):
            c.set(x, y, stone[1])
        elif x <= 5:
            c.set(x, y, stone[4] if y < 20 else stone[3])
        elif x == 6:
            c.set(x, y, stone[3] if y < 20 else stone[2])
        else:
            c.set(x, y, stone[2] if y < 19 else stone[1])

    # Steel pivot bolt pinning the oak lever
    c.set(5, 10, steel[5])
    c.set(6, 10, steel[3])
    c.set(5, 11, steel[2])
    c.set(6, 11, steel[0])

    # 7. Broad amber oil bowl nested under the projecting stone lip
    bowl_top = ellipse_set(w, h, 38.5, 23.0, 7.5, 2.9)
    bowl_mask = set(bowl_top)
    for y in range(23, 30):
        t = (y - 23.0) / 6.0
        rx = 7.5 * math.sqrt(max(0.18, 1.0 - 0.72 * t * t))
        for x in range(w):
            if abs(x - 38.5) <= rx:
                bowl_mask.add((x, y))

    for x, y in bowl_mask:
        if is_border4((x, y), bowl_mask):
            c.set(x, y, cha[0])
            continue
        if (x, y) in bowl_top:
            c.set(x, y, cha[7] if x <= 36 else cha[5])
        else:
            if x <= 34:
                c.set(x, y, orange[4] if y <= 26 else cha[5])
            elif x <= 39:
                c.set(x, y, orange[3] if y <= 26 else cha[4])
            elif x <= 42:
                c.set(x, y, cha[3] if y <= 27 else cha[2])
            else:
                c.set(x, y, cha[2] if y <= 26 else cha[1])

    # Luminous amber oil pool filling the broad bowl
    oil_pool = ellipse_set(w, h, 38.5, 23.2, 6.2, 2.0)
    for x, y in oil_pool:
        if (x, y - 1) not in oil_pool:
            c.set(x, y, orange[1] if x >= 38 else orange[2])
        else:
            d_splash = math.hypot((x - 35.0) * 0.75, (y - 23.2) * 1.6)
            if 1.3 <= d_splash <= 2.3:
                c.set(x, y, yellow[5] if x <= 36 else yellow[4])
            elif d_splash < 1.3:
                c.set(x, y, yellow[4])
            elif x <= 38:
                c.set(x, y, orange[4] if y == 23 else orange[3])
            else:
                c.set(x, y, yellow[3] if y == 23 and x <= 41 else orange[3])
    c.set(41, 23, yellow[4])

    # Glistening amber oil stream trickling off projecting stone lip into bowl
    c.set(34, 21, yellow[5])
    c.set(35, 21, orange[3])
    c.set(34, 22, yellow[5])
    c.set(35, 22, yellow[3])
    c.set(34, 23, yellow[5])
    c.set(35, 23, yellow[4])

    return c.img


def gong_dent_radius(x, y, cx, cy, rx, ry, theta):
    dx = x - cx
    dy = y - cy
    ct = math.cos(theta)
    st = math.sin(theta)
    ux = (dx * ct + dy * st) / rx
    uy = (-dx * st + dy * ct) / ry
    ang = math.atan2(uy, ux)
    # Two clear hammer/impact bends along the thick brass rim
    dent1 = 0.14 * math.exp(-(((ang + 0.58) / 0.30) ** 2))
    dent2 = 0.08 * math.exp(-(((ang - 2.75) / 0.28) ** 2))
    r_eff = 1.0 - dent1 - dent2
    r = math.hypot(ux, uy) / r_eff
    return r, ang, dent1 + dent2


def draw_sand_buried_gong():
    w, h = 32, 32
    c = SpriteCanvas(w, h)
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    cha = PAL["cha"]
    wood = PAL["wood"]

    # 1. Background flanks of the ochre sand mound behind left/right edges of gong
    back_sand = set()
    for x in range(2, 30):
        t = (x - 15.5) / 14.0
        y_top = int(round(18.5 + 3.2 * (t * t)))
        y_bot = int(round(27.5 - 2.5 * (t * t)))
        for y in range(y_top, y_bot + 1):
            back_sand.add((x, y))

    for x, y in back_sand:
        if is_border4((x, y), back_sand):
            c.set(x, y, cha[0])
        elif x < 11:
            c.set(x, y, cha[6] if y <= 20 else cha[5])
        else:
            # Cast shadow from tilted gong onto sand behind right flank
            c.set(x, y, cha[2] if y <= 21 else cha[1])

    # 2. Large tilted brass gong in 3/4 view (thick bent rim extruding top-left + front face + boss)
    fx, fy = 16.6, 16.0
    rx, ry = 10.4, 9.6
    theta = -0.20

    front_mask = set()
    rim_extrude_mask = set()
    front_r_map = {}

    for y in range(h):
        for x in range(w):
            r_front, ang, dent = gong_dent_radius(x, y, fx, fy, rx, ry, theta)
            front_r_map[(x, y)] = (r_front, ang, dent)
            if r_front <= 1.0:
                front_mask.add((x, y))
            # Extrude thick bent cylindrical rim backward toward top-left (-2.3, -2.6)
            for step in range(1, 8):
                s = step / 7.0
                r_back, _, _ = gong_dent_radius(
                    x + 2.3 * s, y + 2.6 * s, fx, fy, rx, ry, theta
                )
                if r_back <= 1.0:
                    rim_extrude_mask.add((x, y))
                    break

    gong_mask = front_mask | rim_extrude_mask

    for x, y in gong_mask:
        if is_border4((x, y), gong_mask):
            c.set(x, y, yellow[0])
            continue

        r_front, ang, dent = front_r_map[(x, y)]

        if (x, y) not in front_mask:
            # Visible 3/4 top & left cylindrical flange of the thick bent rim
            _, b_ang, b_dent = gong_dent_radius(
                x + 1.3, y + 1.5, fx, fy, rx, ry, theta
            )
            light = -0.68 * math.cos(b_ang) - 0.73 * math.sin(b_ang)
            if b_dent > 0.06:
                # Sharp buckled dent contrast on upper-right / left bent rim
                c.set(x, y, yellow[1] if (x + y) % 2 == 0 else yellow[5])
            elif light > 0.45:
                c.set(x, y, yellow[5])
            elif light > 0.0:
                c.set(x, y, yellow[4])
            elif light > -0.45:
                c.set(x, y, yellow[3])
            else:
                c.set(x, y, yellow[2])
        else:
            # Front tilted face of the brass gong
            if r_front >= 0.82:
                # Thick raised outer rim bezel ridge
                light = -0.65 * math.cos(ang) - 0.75 * math.sin(ang)
                if dent > 0.07:
                    c.set(x, y, yellow[1] if x % 2 == 0 else yellow[4])
                elif light > 0.35:
                    c.set(x, y, yellow[5])
                elif light > -0.15:
                    c.set(x, y, yellow[4])
                elif light > -0.55:
                    c.set(x, y, yellow[3])
                else:
                    c.set(x, y, yellow[2])
            elif r_front >= 0.69:
                # Recessed inner ring groove (inverted bevel lighting for depth)
                light = -0.65 * math.cos(ang) - 0.75 * math.sin(ang)
                if light > 0.25:
                    c.set(x, y, yellow[1])
                elif light > -0.25:
                    c.set(x, y, yellow[2])
                else:
                    c.set(x, y, yellow[3])
            else:
                # Broad hammered brass gong disc
                lx = (x - fx) / rx
                ly = (y - fy) / ry
                sheen = lx + ly
                hammer = (int(r_front * 13) + x * 2 + y) % 4 == 0
                if -0.55 <= sheen <= -0.18:
                    c.set(x, y, yellow[4] if hammer else yellow[5])
                elif sheen < -0.55:
                    c.set(x, y, yellow[3] if hammer else yellow[4])
                elif sheen < 0.20:
                    c.set(x, y, yellow[3] if not hammer else yellow[4])
                elif sheen < 0.55:
                    c.set(x, y, orange[2] if hammer else yellow[2])
                else:
                    c.set(x, y, yellow[1])

    # Small suspension cord holes & frayed rope knot at upper rim
    c.set(12, 7, yellow[0])
    c.set(11, 6, wood[3])
    c.set(16, 6, yellow[0])
    c.set(16, 5, wood[2])

    # 3. Prominent raised hemispherical central boss exposed above the sand
    bx, by = 16.4, 14.3
    brx, bry = 3.6, 3.3
    for y in range(int(by - 5), int(by + 6)):
        for x in range(int(bx - 5), int(bx + 6)):
            dx = (x - bx) / brx
            dy = (y - by) / bry
            d = math.hypot(dx, dy)
            if 1.0 < d <= 1.28 and dx > -0.1 and dy > -0.1:
                # Cast crescent shadow under bottom-right of raised boss
                c.set(x, y, yellow[0] if d <= 1.15 else yellow[1])
            elif d <= 1.0:
                if d >= 0.82:
                    c.set(x, y, yellow[1] if (dx + dy) > 0 else yellow[2])
                else:
                    nz = math.sqrt(max(0.0, 1.0 - d * d))
                    dot = -0.58 * dx - 0.60 * dy + 0.55 * nz
                    if dot > 0.80:
                        c.set(x, y, cream[6])
                    elif dot > 0.58:
                        c.set(x, y, yellow[5])
                    elif dot > 0.28:
                        c.set(x, y, yellow[4])
                    elif dot > -0.05:
                        c.set(x, y, yellow[3])
                    else:
                        c.set(x, y, yellow[2] if dot > -0.3 else yellow[1])

    # 4. Foreground ochre sand mound burying the lower third of the gong
    sand_top_y = {}
    sand_bot_y = {}
    fg_sand = set()
    for x in range(2, 30):
        t = (x - 15.5) / 14.0
        wave = 0.9 * math.sin((x - 4) * 0.42)
        yt = int(round(19.8 + wave + 1.8 * (t * t)))
        yb = int(round(29.0 - 3.2 * (t * t)))
        sand_top_y[x] = yt
        sand_bot_y[x] = yb
        for y in range(yt, yb + 1):
            fg_sand.add((x, y))

    # Ambient occlusion shadow right where brass meets the ochre sand crest
    for x in range(5, 27):
        yt = sand_top_y[x]
        if (x, yt - 1) in gong_mask:
            c.set(x, yt - 1, yellow[1] if x < 16 else yellow[0])

    for x, y in fg_sand:
        yt = sand_top_y[x]
        yb = sand_bot_y[x]
        # Outline outer/bottom boundary of sand mound, keeping burial crest crisp
        if y == yb or x in (2, 29) or ((x - 1, y) not in fg_sand and y > yt + 1) or (
            (x + 1, y) not in fg_sand and y > yt + 1
        ):
            c.set(x, y, cha[0])
            continue

        depth = y - yt
        if depth == 0:
            # Sunlit wind-blown dune crest overlapping the gong
            if x < 17:
                c.set(x, y, cha[7])
            elif x < 23:
                c.set(x, y, cha[6])
            else:
                c.set(x, y, orange[4])
        elif depth <= 3:
            # 3/4 top slope plane of ochre sand drift
            ripple = (x + y * 2) % 5 == 0
            if x < 15:
                c.set(x, y, cha[7] if ripple else cha[6])
            elif x < 22:
                c.set(x, y, orange[4] if ripple else cha[5])
            else:
                c.set(x, y, orange[3] if not ripple else cha[5])
        elif depth <= 6:
            # Warm ochre front dune slope
            speck = (x * 3 + y) % 7 == 0
            if x < 14:
                c.set(x, y, cha[5] if not speck else orange[3])
            elif x < 22:
                c.set(x, y, orange[3] if speck else cha[4])
            else:
                c.set(x, y, cha[3] if not speck else orange[2])
        else:
            c.set(x, y, cha[3] if x < 16 else cha[2])

    # Soft opaque ground contact shadow under the ochre sand mound
    for x in range(6, 26):
        yb = sand_bot_y[x]
        if yb + 1 < h:
            c.set(x, yb + 1, cha[0] if 10 <= x <= 21 else cha[1])

    return c.img


def draw_melon_canteen():
    w, h = 32, 32
    c = SpriteCanvas(w, h)
    green = PAL["green"]
    midori = PAL["midori"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    cha = PAL["cha"]
    cream = PAL["cream"]

    # 1. Organic desert sand pad underneath canteen base and looped strap
    sand_mask = set()
    for y in range(18, 30):
        for x in range(2, 30):
            d_left = ((x - 12.5) / 10.8) ** 2 + ((y - 24.5) / 5.0) ** 2
            d_right = ((x - 22.0) / 8.2) ** 2 + ((y - 23.8) / 5.8) ** 2
            if min(d_left, d_right) <= 1.0:
                sand_mask.add((x, y))

    for x, y in sand_mask:
        if is_border4((x, y), sand_mask):
            c.set(x, y, cha[0] if y >= 26 else cha[2])
            continue
        if y <= 23:
            ripple = (x + y * 2) % 6 == 0
            c.set(x, y, cream[5] if ripple else cha[7])
        elif y <= 26:
            c.set(x, y, cha[6] if (x + y) % 4 != 0 else cha[5])
        else:
            c.set(x, y, cha[4] if x < 18 else cha[3])

    # Contact shadow on sand directly beneath canteen's flattened base
    for x, y in ellipse_set(w, h, 12.8, 24.8, 7.8, 2.2):
        if (x, y) in sand_mask:
            c.set(x, y, cha[1] if y >= 25 else cha[2])

    # 2. Melon-shaped green ceramic canteen resting on its flattened base (3/4 view)
    cx, cy = 12.0, 16.2
    rx, ry = 8.8, 8.8
    pitch = 0.72  # ~41 deg 3/4 top-down pitch so top shoulder & radial ribs show clearly
    cp, sp = math.cos(pitch), math.sin(pitch)

    melon_mask = set()
    melon_data = {}

    for y in range(6, 26):
        for x in range(2, 23):
            nx = (x - cx) / rx
            ny_s = (y - cy) / ry
            # Slight plump widening toward lower-middle belly before flattened base
            belly_scale = 1.0 + 0.06 * max(0.0, ny_s)
            nx_b = nx / belly_scale
            r2_approx = nx_b * nx_b + ny_s * ny_s
            if r2_approx > 1.22:
                continue
            nz_s = math.sqrt(max(0.0, 1.18 - r2_approx))

            # Rotate from screen space into 3D canteen object space (+oz = up through neck)
            ox = nx_b
            oy = ny_s * sp + nz_s * cp
            oz = -ny_s * cp + nz_s * sp

            phi = math.atan2(ox, oy)
            # 8 broad meridional melon ribs around 360 deg (4-5 broad lobes visible)
            rib = math.cos(8.0 * phi)
            rib_slope = math.sin(8.0 * phi)

            r_eff = 1.0 + 0.065 * rib
            # Flattened resting base cut in 3D object space
            if oz < -0.76:
                continue
            if nx_b * nx_b + ny_s * ny_s <= r_eff * r_eff:
                melon_mask.add((x, y))
                melon_data[(x, y)] = (nx_b, ny_s, nz_s, oz, rib, rib_slope)

    for x, y in melon_mask:
        if is_border4((x, y), melon_mask):
            c.set(x, y, green[0])
            continue

        nx_b, ny_s, nz_s, oz, rib, rib_slope = melon_data[(x, y)]
        # Perturb normal per melon rib for rich 3D lobe volume
        pnx = nx_b + 0.24 * rib_slope
        pny = ny_s
        pnz = nz_s + 0.12 * rib
        plen = math.sqrt(pnx * pnx + pny * pny + pnz * pnz) + 1e-6
        pnx, pny, pnz = pnx / plen, pny / plen, pnz / plen

        # Top-left directional light
        dot = -0.58 * pnx - 0.58 * pny + 0.57 * pnz

        if rib < -0.68:
            # Deep glazed crease valley between broad melon ribs
            if dot > 0.35:
                c.set(x, y, green[2])
            else:
                c.set(x, y, green[1])
        elif oz < -0.64 or y >= 24:
            # Shaded turnover right above flattened base
            c.set(x, y, green[2] if x < 11 else green[1])
        else:
            if dot > 0.83 and rib > 0.35:
                c.set(x, y, midori[7])
            elif dot > 0.64:
                c.set(x, y, green[5])
            elif dot > 0.34:
                c.set(x, y, green[4])
            elif dot > 0.02:
                c.set(x, y, green[3])
            elif dot > -0.32:
                c.set(x, y, green[2])
            else:
                c.set(x, y, green[1])

    # Ceramic shoulder strap lugs on left and right upper flanks
    left_lug = {(3, 12), (4, 12), (2, 13), (3, 13), (4, 13), (3, 14), (4, 14)}
    for x, y in left_lug:
        if x == 2 or y in (12, 14):
            c.set(x, y, green[0])
        else:
            c.set(x, y, green[4])

    right_lug = {(20, 12), (21, 12), (20, 13), (21, 13), (22, 13), (20, 14), (21, 14)}
    for x, y in right_lug:
        if x == 22 or y in (12, 14):
            c.set(x, y, green[0])
        else:
            c.set(x, y, green[2])

    # 3. Glazed ceramic neck collar & cork stopper in 3/4 view
    neck_join = ellipse_set(w, h, 12.0, 9.0, 3.6, 1.6)
    for x, y in neck_join:
        c.set(x, y, green[1] if x >= 12 else green[2])

    neck_lip = ellipse_set(w, h, 12.0, 6.8, 4.1, 2.0) | ellipse_set(w, h, 12.0, 7.6, 3.8, 1.8)
    for x, y in neck_lip:
        if is_border4((x, y), neck_lip):
            c.set(x, y, green[0])
        elif y <= 6:
            c.set(x, y, green[5] if x <= 12 else green[4])
        else:
            c.set(x, y, green[4] if x <= 10 else (green[3] if x <= 13 else green[2]))

    # Dark inner throat opening
    for x in range(10, 15):
        c.set(x, 6, green[0])

    # Tapered cork stopper seated inside neck with clear 3/4 elliptical top plane
    cork_mask = set()
    for y in range(2, 7):
        for x in range(10, 15):
            if y == 2 and x in (10, 14):
                continue
            cork_mask.add((x, y))

    for x, y in cork_mask:
        if y == 2 or (y == 3 and x in (10, 14)):
            c.set(x, y, cedar[0])
        elif x in (10, 14) and y <= 5:
            c.set(x, y, cedar[0])
        elif y == 6 and x in (10, 14):
            c.set(x, y, green[0])
        elif y == 3:
            # Flat 3/4 top face of cork
            c.set(x, y, cedar[6] if x <= 12 else cedar[5])
        elif y == 6:
            c.set(x, y, cedar[2] if x == 11 else cedar[1])
        else:
            if x == 11:
                c.set(x, y, cedar[4])
            elif x == 12:
                c.set(x, y, cedar[2] if y == 5 else cedar[3])
            else:
                c.set(x, y, cedar[2])

    # 4. Thick leather carrying strap attached to lugs and looped onto the sand
    def draw_strap_chain(pts, radius=1.42):
        s_mask = set()
        for y in range(h):
            for x in range(w):
                dmin = 99.0
                for i in range(len(pts) - 1):
                    ax, ay = pts[i]
                    bx, by = pts[i + 1]
                    d = dist_point_to_seg(x, y, ax, ay, bx, by)
                    if d < dmin:
                        dmin = d
                if dmin <= radius:
                    s_mask.add((x, y))

        # Subtle contact shadow onto sand immediately below/right of resting strap
        for x, y in s_mask:
            if y >= 18 and (x + 1, y + 1) not in s_mask and (x + 1, y + 1) in sand_mask:
                c.set(x + 1, y + 1, cha[1])

        for x, y in s_mask:
            if is_border4((x, y), s_mask):
                c.set(x, y, wood[0])
            else:
                # Top-left lit leather core
                if (x, y - 1) not in s_mask or is_border4((x, y - 1), s_mask):
                    c.set(x, y, wood[6] if x < 22 else wood[5])
                elif (x - 1, y) not in s_mask or is_border4((x - 1, y), s_mask):
                    c.set(x, y, wood[5])
                else:
                    c.set(x, y, wood[4] if y < 25 else wood[3])

    # Under-strand dropping from right lug into the bottom-right loop on the sand
    under_pts = [
        (21.0, 14.0),
        (21.0, 18.0),
        (20.2, 23.0),
        (24.2, 27.8),
        (27.8, 25.8),
        (28.0, 22.8),
    ]
    draw_strap_chain(under_pts, radius=1.38)

    # Over-strand curling over top of open sand loop, crossing over at (20, 23),
    # sweeping across front sand and rising to left lug
    over_pts = [
        (28.0, 22.8),
        (27.6, 20.0),
        (24.2, 18.2),
        (20.2, 23.0),
        (16.2, 26.8),
        (11.0, 27.0),
        (6.2, 25.2),
        (3.4, 22.0),
        (2.8, 17.5),
        (3.2, 14.0),
    ]
    draw_strap_chain(over_pts, radius=1.38)

    # Small brass strap buckle below right ceramic lug
    c.set(21, 16, yellow[5])
    c.set(22, 16, yellow[3])
    c.set(21, 17, yellow[2])

    return c.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    out_path_base = pathlib.Path(out_dir)

    sprites = [
        ("fa-desert-tilted-oil-press", (48, 32), draw_tilted_oil_press()),
        ("fa-desert-sand-buried-gong", (32, 32), draw_sand_buried_gong()),
        ("fa-desert-melon-canteen", (32, 32), draw_melon_canteen()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_path_base), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()