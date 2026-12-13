import math
import os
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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


def c(ramp, idx):
    r = RAMPS[ramp]
    return r[max(0, min(len(r) - 1, idx))]


class Layer:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x, y, color):
        ix, iy = int(round(x)), int(round(y))
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = color

    def get_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def despur(self):
        to_clear = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[x, y][3] == 255:
                    n = 0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        if self.get_px(x + dx, y + dy)[3] == 255:
                            n += 1
                    if n <= 1:
                        to_clear.append((x, y))
        for x, y in to_clear:
            self.px[x, y] = (0, 0, 0, 0)

    def outline_outside(self, outline_color):
        border = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[x, y][3] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        if self.get_px(x + dx, y + dy)[3] == 255:
                            border.append((x, y))
                            break
        for x, y in border:
            self.px[x, y] = outline_color

    def composite_onto(self, target):
        for y in range(self.h):
            for x in range(self.w):
                col = self.px[x, y]
                if col[3] == 255:
                    target.px[x, y] = col


def fill_ellipse_shaded(layer, cx, cy, rx, ry, shader_fn):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(layer.w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(layer.h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                col = shader_fn(x, y, nx, ny, d2)
                if col is not None:
                    layer.px[x, y] = col


def draw_hop_cone(target, cx, cy, rx, ry, tilt=0.0):
    cone = Layer(target.w, target.h)
    cos_t = math.cos(tilt)
    sin_t = math.sin(tilt)
    for y in range(target.h):
        for x in range(target.w):
            dx = x - cx
            dy = y - cy
            lx = (dx * cos_t + dy * sin_t) / rx
            ly = (-dx * sin_t + dy * cos_t) / ry
            # Slightly narrower toward tip (bottom of cone)
            taper = 1.0 - 0.14 * ly
            nx = lx / max(0.5, taper)
            ny = ly
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                # Top-left directional lighting + layered hop bract scales
                light = -0.55 * nx - 0.65 * ny
                tier_pos = (ly + 1.0) * 2.4 + 0.35 * abs(nx)
                tier_frac = tier_pos - math.floor(tier_pos)

                if tier_frac < 0.26 and ly > -0.65:
                    # Dark bract overlap crease
                    col = c("foliage", 3 if light > -0.1 else 2)
                elif light > 0.42:
                    col = c("moss", 5) if tier_frac < 0.6 else c("foliage", 6)
                elif light > 0.10:
                    col = c("foliage", 6) if tier_frac < 0.52 else c("foliage", 5)
                elif light > -0.25:
                    col = c("foliage", 5) if tier_frac < 0.45 else c("foliage", 4)
                else:
                    col = c("foliage", 3) if light > -0.55 else c("foliage", 2)
                cone.px[x, y] = col
    cone.despur()
    cone.outline_outside(c("foliage", 0))
    cone.composite_onto(target)


def draw_leaf_cluster(target, points_poly, light_bias=0):
    leaf = Layer(target.w, target.h)
    leaf.draw.polygon(points_poly, fill=c("foliage", 2))
    xs = [p[0] for p in points_poly]
    ys = [p[1] for p in points_poly]
    cx = sum(xs) / len(xs)
    cy = sum(ys) / len(ys)
    for y in range(target.h):
        for x in range(target.w):
            if leaf.px[x, y][3] == 255:
                dx = x - cx
                dy = y - cy
                val = -dx * 0.45 - dy * 0.55 + light_bias
                if abs(dx + dy * 0.3) < 0.7:
                    leaf.px[x, y] = c("foliage", 4)
                elif val > 0.8:
                    leaf.px[x, y] = c("foliage", 4)
                elif val > -0.4:
                    leaf.px[x, y] = c("foliage", 3)
                elif val > -1.6:
                    leaf.px[x, y] = c("foliage", 2)
                else:
                    leaf.px[x, y] = c("foliage", 1)
    leaf.outline_outside(c("foliage", 0))
    leaf.composite_onto(target)


def build_wild_hops_stump():
    canvas = Layer(32, 32)

    # 1. Ground contact shadow (opaque dark ramp shades)
    fill_ellipse_shaded(
        canvas, 15.5, 26.2, 12.2, 2.5,
        lambda x, y, nx, ny, d2: c("ink", 0) if d2 < 0.58 else c("asphalt", 1)
    )
    fill_ellipse_shaded(
        canvas, 17.5, 28.5, 6.2, 1.8,
        lambda x, y, nx, ny, d2: c("ink", 0) if d2 < 0.55 else c("asphalt", 1)
    )

    # 2. Low gray stump with flaring roots & crescent of pale heartwood on top
    stump = Layer(32, 32)
    top_cx, top_cy, top_rx, top_ry = 14.8, 9.0, 9.4, 3.8

    # Vertical stump trunk + 3 root flares
    for y in range(9, 27):
        t = max(0.0, (y - 9.0) / 16.0)
        flare_l = 2.6 * (t ** 2.1)
        flare_r = 2.2 * (t ** 2.0)
        left_x = top_cx - top_rx - flare_l
        right_x = top_cx + top_rx + flare_r

        for x in range(int(math.floor(left_x)), int(math.ceil(right_x)) + 1):
            nx = (x - top_cx) / (top_rx + 0.5 * (flare_l + flare_r))
            # Sculpted wavy bottom root profile
            root_wave = (
                1.4 * math.cos((x - 5.0) * 0.62)
                + 0.7 * math.sin((x - 11.0) * 0.9)
            )
            max_y = 24.4 + 0.9 * (1.0 - abs(nx) * 0.35) + root_wave * (t ** 1.4)
            if y <= max_y:
                # Bark vertical ridges and grooves
                curve_x = x + 1.8 * nx * (t ** 1.5)
                groove = math.sin(curve_x * 1.65) + 0.45 * math.cos(curve_x * 2.9)
                base_shade = 4.3 - 2.3 * nx - 0.6 * t + 0.85 * groove
                # Cast shadow on stump right/center behind hop cascade
                if x >= 11 and y >= 12:
                    base_shade -= 1.35
                idx = int(round(max(1, min(6, base_shade))))
                stump.px[x, y] = c("ibushi", idx)

    # Stump cut top plane (bark ring + pale cream heartwood)
    for y in range(4, 15):
        for x in range(4, 26):
            nx = (x - top_cx) / top_rx
            ny = (y - top_cy) / top_ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.72:
                    # Outer gray bark rim of top cut
                    rim_s = 5 if (-nx - ny) > 0.2 else (4 if nx < 0.3 else 3)
                    if ny > 0.55:
                        rim_s = max(2, rim_s - 2)
                    stump.px[x, y] = c("ibushi", rim_s)
                elif d2 > 0.58:
                    # Inner cambium ring framing heartwood
                    stump.px[x, y] = c("cream", 1 if (-nx - ny) > 0 else 0)
                else:
                    # Pale heartwood interior with concentric ring & top-left highlight
                    r = math.sqrt(d2)
                    light = -0.5 * nx - 0.6 * ny
                    if r < 0.14:
                        col = c("cream", 2)
                    elif 0.33 < r < 0.43:
                        col = c("cream", 3 if light > -0.1 else 2)
                    else:
                        if light > 0.22:
                            col = c("cream", 6)
                        elif light > -0.08:
                            col = c("cream", 5)
                        else:
                            col = c("cream", 4)
                    stump.px[x, y] = col

    # Crisp front bark lip shadow below the cut top plane
    for x in range(6, 24):
        nx = (x - top_cx) / top_rx
        if abs(nx) < 0.95:
            rim_y = int(round(top_cy + top_ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if 0 <= rim_y + 1 < 32 and stump.px[x, rim_y + 1][3] == 255:
                stump.px[x, rim_y + 1] = c("ibushi", 2 if nx < -0.1 else 1)

    stump.outline_outside(c("ibushi", 0))
    stump.composite_onto(canvas)

    # 3. Dark green hop vine leaves & curling tendrils framing the cascade
    # Positioned on front-right and lower front so upper-left heartwood crescent stays clear
    draw_leaf_cluster(canvas, [(20, 7), (26, 6), (27, 10), (22, 12)], light_bias=0.4)
    draw_leaf_cluster(canvas, [(22, 14), (28, 15), (27, 19), (22, 19)], light_bias=-0.2)
    draw_leaf_cluster(canvas, [(10, 14), (15, 13), (15, 18), (9, 17)], light_bias=0.5)
    draw_leaf_cluster(canvas, [(9, 22), (14, 21), (14, 26), (9, 26)], light_bias=0.2)

    # Small curling vine tendrils
    for tx, ty, col in [
        (17, 7, c("foliage", 0)), (18, 7, c("foliage", 3)), (19, 8, c("foliage", 2)),
        (28, 11, c("foliage", 2)), (29, 12, c("foliage", 0)), (28, 13, c("foliage", 0)),
        (9, 27, c("foliage", 2)), (8, 28, c("foliage", 0)),
    ]:
        canvas.set_px(tx, ty, col)

    # 4. Cascade of plump green hop cones tumbling nearly to the ground (y=29)
    # Leaves upper-left & top pale heartwood exposed as a crisp crescent (x=7..19, y=6..11)
    cones = [
        (21.5, 11.2, 2.5, 3.0, -0.20),
        (16.8, 12.6, 2.5, 3.0, 0.15),
        (22.4, 17.0, 2.5, 3.1, -0.18),
        (15.0, 17.8, 2.6, 3.1, 0.20),
        (21.4, 22.5, 2.5, 3.1, -0.12),
        (18.5, 19.2, 2.7, 3.2, 0.05),
        (14.5, 23.8, 2.5, 3.1, 0.18),
        (18.4, 25.1, 2.5, 3.1, -0.05),
    ]
    for cx, cy, rx, ry, tilt in cones:
        draw_hop_cone(canvas, cx, cy, rx, ry, tilt)

    return canvas.img


def draw_broad_shoot(target, p0, p1, p2, direction):
    shoot = Layer(target.w, target.h)
    steps = 90
    curve = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = max(1e-5, math.hypot(tx, ty))
        tx /= tlen
        ty /= tlen
        # Ensure normal points upward (negative y) for consistent top/bottom blade plane
        nx, ny = -ty, tx
        if ny > 0:
            nx, ny = -nx, -ny
        # Broad palm shoot profile: swells broadly in middle, tapers to sharp tip
        if t < 0.22:
            hw = 1.0 + 1.65 * (t / 0.22)
        elif t < 0.65:
            hw = 2.65
        else:
            hw = 2.65 * (1.0 - ((t - 0.65) / 0.35) ** 1.15)
        curve.append((bx, by, nx, ny, max(0.35, hw), t))

    for y in range(target.h):
        for x in range(target.w):
            best_dist = 999.0
            best_s = 0.0
            best_hw = 1.0
            best_t = 0.0
            for bx, by, nx, ny, hw, t in curve:
                dx = x - bx
                dy = y - by
                d = math.hypot(dx, dy)
                if d < best_dist:
                    best_dist = d
                    # Signed perpendicular offset (< 0 is upper/top-lit blade half)
                    best_s = -(dx * nx + dy * ny)
                    best_hw = hw
                    best_t = t
            if best_dist <= best_hw:
                rel_s = best_s / max(0.6, best_hw)
                if abs(best_s) <= 0.48 and 0.08 < best_t < 0.88:
                    # Crisp palm midrib vein
                    col = c("moss", 5) if best_t < 0.62 else c("foliage", 5)
                elif rel_s < -0.15:
                    # Upper broad top-facing leaf plane
                    if direction < 0:
                        col = c("foliage", 6) if (0.18 < best_t < 0.72) else c("foliage", 5)
                    else:
                        col = c("foliage", 6) if (0.12 < best_t < 0.56 and rel_s < -0.45) else c("foliage", 5)
                elif rel_s < 0.42:
                    col = c("foliage", 4)
                else:
                    col = c("foliage", 3 if best_t < 0.68 else 2)
                shoot.px[x, y] = col

    shoot.outline_outside(c("foliage", 0))
    shoot.composite_onto(target)


def build_fallen_coconut_sprout_pair():
    canvas = Layer(32, 32)

    # 1. Ground contact shadow under horizontal coconut
    fill_ellipse_shaded(
        canvas, 15.5, 26.8, 11.4, 2.4,
        lambda x, y, nx, ny, d2: c("ink", 0) if d2 < 0.55 else c("soil", 0)
    )

    # 2. Split brown coconut resting on its side
    husk = Layer(32, 32)
    cx, cy = 15.5, 21.0
    rx = 11.4
    for y in range(13, 28):
        for x in range(3, 29):
            nx = (x - cx) / rx
            if abs(nx) <= 1.0:
                # Lemon/football-like tapered horizontal coconut husk
                local_ry = 6.2 * (1.0 - 0.34 * (nx * nx))
                ny = (y - cy) / max(0.8, local_ry)
                if abs(ny) <= 1.0:
                    # Split notch carved slightly into the top center where shoots emerge
                    if y <= 15 and abs(x - 15.5) <= 2.5:
                        continue
                    # Longitudinal curved coir fiber texture
                    fiber_y = ny + 0.18 * (nx * nx)
                    fiber = math.sin(fiber_y * 7.5 + nx * 1.8)
                    light = -0.42 * nx - 0.68 * ny + 0.22 * fiber
                    if light > 0.48:
                        col = c("cedar", 5)
                    elif light > 0.22:
                        col = c("cedar", 4) if fiber > 0 else c("wood", 6)
                    elif light > -0.05:
                        col = c("wood", 5)
                    elif light > -0.32:
                        col = c("wood", 4) if fiber > -0.2 else c("wood", 3)
                    elif light > -0.58:
                        col = c("wood", 2)
                    else:
                        col = c("wood", 1)
                    husk.px[x, y] = col

    husk.outline_outside(c("wood", 0))
    # Fibrous coir tufts at left and right horizontal poles
    for fx, fy, col in [
        (2, 21, c("wood", 0)), (3, 20, c("wood", 3)),
        (29, 21, c("wood", 0)), (28, 20, c("wood", 2)),
    ]:
        husk.set_px(fx, fy, col)
    husk.composite_onto(canvas)

    # 3. Split upper-front crack & bright wedge of white flesh
    # Wide open horizontal V-wedge spanning x=8..23, y=15..22
    for x in range(8, 24):
        dx = abs(x - 15.5) / 7.5  # 0 at center, 1 at ends (x=8, x=23)
        if dx <= 1.0:
            # Lower V-lip of split wedge dips down to y=21 at center front
            bot_y = int(round(21.2 - 3.8 * (dx ** 1.25)))
            top_y = int(round(15.2 + 1.6 * (dx ** 1.4)))

            # Dark hard endocarp shell rim framing the bright white flesh
            canvas.set_px(x, bot_y + 1, c("wood", 0) if x > 14 else c("wood", 1))
            canvas.set_px(x, top_y - 1, c("wood", 0))

            for y in range(top_y, bot_y + 1):
                # Inner hollow cup right behind the front white flesh wedge
                if y <= top_y + 1 and dx < 0.62:
                    canvas.set_px(x, y, c("white", 1 if y == top_y else 2))
                else:
                    # Thick bright wedge of white coconut meat
                    if y == bot_y and dx < 0.85:
                        col = c("white", 3 if x < 16 else 1)
                    elif x < 15:
                        col = c("white", 6 if y <= bot_y - 1 else 5)
                    elif x < 19:
                        col = c("white", 6 if y == top_y + 2 else 5)
                    else:
                        col = c("white", 4 if y <= bot_y - 1 else 3)
                    canvas.set_px(x, y, col)

    # Sharp white flesh split corners with dark shell outline
    canvas.set_px(7, 17, c("wood", 0))
    canvas.set_px(8, 17, c("white", 5))
    canvas.set_px(24, 17, c("wood", 0))
    canvas.set_px(23, 17, c("white", 3))

    # 4. Two broad green shoots pointing in opposite directions above the white flesh
    draw_broad_shoot(canvas, (14.6, 14.8), (8.8, 4.8), (2.0, 10.2), direction=-1)
    draw_broad_shoot(canvas, (16.4, 14.8), (22.2, 4.2), (29.0, 9.4), direction=1)

    # Central sprout collar sheath emerging cleanly right above the white flesh wedge
    sheath = Layer(32, 32)
    for sx, sy, col in [
        (15, 12, c("moss", 5)), (16, 12, c("foliage", 5)),
        (14, 13, c("moss", 5)), (15, 13, c("moss", 4)), (16, 13, c("foliage", 4)),
        (14, 14, c("foliage", 5)), (15, 14, c("moss", 4)), (16, 14, c("foliage", 4)), (17, 14, c("foliage", 3)),
        (15, 15, c("foliage", 4)), (16, 15, c("foliage", 3)),
    ]:
        sheath.set_px(sx, sy, col)
    sheath.outline_outside(c("foliage", 0))
    sheath.composite_onto(canvas)

    # Restore gleaming top highlight of white flesh directly below sprout collar (y=16..17)
    for wx, wy, col in [
        (13, 16, c("white", 3)), (14, 16, c("white", 2)), (15, 16, c("white", 1)),
        (16, 16, c("white", 1)), (17, 16, c("white", 2)), (18, 16, c("white", 3)),
        (12, 17, c("white", 6)), (13, 17, c("white", 6)), (14, 17, c("white", 5)),
        (15, 17, c("white", 5)), (16, 17, c("white", 5)), (17, 17, c("white", 5)),
        (18, 17, c("white", 4)),
    ]:
        canvas.set_px(wx, wy, col)

    return canvas.img


def draw_rosette_leaf(layer, x0, y0, x1, y1, max_hw, light_shift=0):
    steps = 36
    dx_total = x1 - x0
    dy_total = y1 - y0
    elen = max(1e-5, math.hypot(dx_total, dy_total))
    nx, ny = -dy_total / elen, dx_total / elen
    if ny > 0:
        nx, ny = -nx, -ny

    pts = []
    for i in range(steps + 1):
        t = i / steps
        bx = x0 + dx_total * t
        by = y0 + dy_total * t
        hw = max_hw * math.sin(math.pi * (t ** 0.72))
        pts.append((bx, by, max(0.3, hw), t))

    for y in range(layer.h):
        for x in range(layer.w):
            best_d = 999.0
            best_s = 0.0
            best_hw = 1.0
            best_t = 0.0
            for bx, by, hw, t in pts:
                d = math.hypot(x - bx, y - by)
                if d < best_d:
                    best_d = d
                    best_s = -((x - bx) * nx + (y - by) * ny)
                    best_hw = hw
                    best_t = t
            if best_d <= best_hw:
                if abs(best_s) < 0.42 and 0.15 < best_t < 0.85:
                    col = c("moss", 4 if light_shift >= 0 else 3)
                else:
                    shade = 4 + light_shift + (1 if best_s < -0.2 else (-1 if best_s > 0.35 else 0))
                    col = c("foliage", max(1, min(6, shade)))
                layer.px[x, y] = col


def draw_hooked_bract(layer, p0, p1, p2, p3, is_left):
    steps = 70
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = (
            (mt ** 3) * p0[0]
            + 3 * (mt ** 2) * t * p1[0]
            + 3 * mt * (t ** 2) * p2[0]
            + (t ** 3) * p3[0]
        )
        by = (
            (mt ** 3) * p0[1]
            + 3 * (mt ** 2) * t * p1[1]
            + 3 * mt * (t ** 2) * p2[1]
            + (t ** 3) * p3[1]
        )
        ix, iy = int(round(bx)), int(round(by))
        if t < 0.35:
            # Thick cradle base
            col_main = c("foliage", 5 if is_left else 4)
            col_sub = c("foliage", 3 if is_left else 2)
            layer.set_px(ix, iy, col_main)
            layer.set_px(ix, iy + 1, col_sub)
        elif t < 0.82:
            col_main = c("foliage", 6 if (is_left and t > 0.5) else (5 if is_left else 4))
            layer.set_px(ix, iy, col_main)
        else:
            # Upward-hooking slender tip
            layer.set_px(ix, iy, c("moss", 5) if is_left else c("foliage", 5))


def draw_teasel_head(target, cx, cy, rx, ry):
    head = Layer(target.w, target.h)
    # 3/4 top-down crown center shifted near top of oval head
    crown_cy = cy - ry * 0.48
    crown_rx = rx * 0.72
    crown_ry = ry * 0.34

    for y in range(target.h):
        for x in range(target.w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                cnx = (x - cx) / max(0.5, crown_rx)
                cny = (y - crown_cy) / max(0.5, crown_ry)
                cd2 = cnx * cnx + cny * cny

                prickle = ((x + y) % 2 == 0)
                light = -0.52 * nx - 0.55 * ny

                if cd2 <= 1.0:
                    # 3/4 visible top dome of the brown oval seed head
                    if cd2 < 0.16:
                        col = c("wood", 4)  # subtle apical whorl dimple
                    elif cnx + cny < -0.25:
                        col = c("cedar", 6 if prickle else 5)
                    else:
                        col = c("cedar", 5 if prickle else 4)
                else:
                    # Cylindrical/ovoid prickly brown burr front face
                    if light > 0.32:
                        col = c("cedar", 5) if prickle else c("wood", 5)
                    elif light > 0.02:
                        col = c("wood", 6) if prickle else c("wood", 4)
                    elif light > -0.28:
                        col = c("wood", 5) if prickle else c("wood", 3)
                    elif light > -0.56:
                        col = c("wood", 4) if prickle else c("wood", 2)
                    else:
                        col = c("wood", 2) if prickle else c("wood", 1)
                head.px[x, y] = col

    head.despur()
    head.outline_outside(c("wood", 0))
    head.composite_onto(target)


def build_wild_teasel_fork():
    canvas = Layer(32, 32)

    # 1. Ground contact shadow beneath single low rosette
    fill_ellipse_shaded(
        canvas, 15.5, 27.6, 11.4, 2.3,
        lambda x, y, nx, ny, d2: c("ink", 0) if d2 < 0.56 else c("soil", 0)
    )

    # 2. Single low basal rosette in 3/4 top-down perspective
    rosette = Layer(32, 32)
    rcx, rcy = 15.5, 25.2
    # Back rosette leaves first
    draw_rosette_leaf(rosette, rcx, rcy, 7.0, 21.2, 1.6, light_shift=-1)
    draw_rosette_leaf(rosette, rcx, rcy, 24.0, 21.2, 1.6, light_shift=-2)
    draw_rosette_leaf(rosette, rcx, rcy, 15.5, 21.0, 1.5, light_shift=-2)
    # Broad lateral leaves
    draw_rosette_leaf(rosette, rcx, rcy, 3.5, 24.5, 2.0, light_shift=1)
    draw_rosette_leaf(rosette, rcx, rcy, 27.5, 24.5, 2.0, light_shift=-1)
    # Foreshortened front leaves
    draw_rosette_leaf(rosette, rcx, rcy, 6.5, 28.0, 1.8, light_shift=1)
    draw_rosette_leaf(rosette, rcx, rcy, 24.5, 28.0, 1.8, light_shift=0)
    draw_rosette_leaf(rosette, rcx, rcy, 15.5, 28.6, 1.8, light_shift=0)

    # Shaded rosette center cup
    for sx in (14, 15, 16, 17):
        for sy in (24, 25):
            rosette.set_px(sx, sy, c("foliage", 1 if sy == 24 else 2))

    rosette.outline_outside(c("foliage", 0))
    rosette.composite_onto(canvas)

    # 3. Forked stem rising from the single low rosette + long upward-hooking bracts
    stems = Layer(32, 32)
    # Single basal trunk (y=21..25)
    for y in range(21, 26):
        stems.set_px(15, y, c("foliage", 5))
        stems.set_px(16, y, c("foliage", 3))

    # Left taller fork branch -> (8.2, 14.0)
    for i in range(28):
        t = i / 27.0
        bx = 15.2 * (1 - t) + 8.2 * t - 0.8 * math.sin(math.pi * t)
        by = 21.5 * (1 - t) + 13.8 * t
        stems.set_px(bx, by, c("foliage", 5))
        stems.set_px(bx + 1, by, c("foliage", 3))

    # Right shorter fork branch -> (23.2, 18.0)
    for i in range(24):
        t = i / 23.0
        bx = 16.0 * (1 - t) + 23.0 * t + 0.6 * math.sin(math.pi * t)
        by = 21.5 * (1 - t) + 17.8 * t
        stems.set_px(bx, by, c("foliage", 4))
        stems.set_px(bx + 1, by, c("foliage", 2))

    # Long upward-hooking bracts cradling Head A (taller left head: cx=8.2, cy=8.0, base y=13.5)
    draw_hooked_bract(
        stems, (6.8, 13.6), (1.8, 13.2), (1.6, 7.5), (3.4, 4.5), is_left=True
    )
    draw_hooked_bract(
        stems, (9.6, 13.6), (14.4, 13.2), (14.4, 7.6), (12.8, 4.8), is_left=False
    )

    # Long upward-hooking bracts cradling Head B (lower right head: cx=23.2, cy=13.0, base y=17.6)
    draw_hooked_bract(
        stems, (21.8, 17.6), (17.5, 17.2), (17.5, 12.2), (19.0, 9.5), is_left=True
    )
    draw_hooked_bract(
        stems, (24.6, 17.6), (29.4, 17.2), (29.4, 12.2), (27.8, 9.5), is_left=False
    )

    stems.outline_outside(c("foliage", 0))
    stems.composite_onto(canvas)

    # 4. Two large oval brown seed heads at clearly different heights
    # Taller left oval head (spans y=2..14)
    draw_teasel_head(canvas, 8.2, 8.0, 3.4, 5.3)
    # Shorter right oval head (spans y=8..18)
    draw_teasel_head(canvas, 23.2, 13.0, 3.3, 4.6)

    # 5. Front 3/4 involucral cradle bracts hooking slightly up over the base of each oval head
    front_bracts = Layer(32, 32)
    # Front collar & upward tooth on Head A
    for px_x, px_y, col in [
        (7, 14, c("foliage", 5)), (8, 14, c("foliage", 4)), (9, 14, c("foliage", 3)),
        (8, 13, c("foliage", 5)), (8, 12, c("moss", 5)),
    ]:
        front_bracts.set_px(px_x, px_y, col)
    # Front collar & upward tooth on Head B
    for px_x, px_y, col in [
        (22, 18, c("foliage", 5)), (23, 18, c("foliage", 4)), (24, 18, c("foliage", 3)),
        (23, 17, c("foliage", 5)), (23, 16, c("moss", 5)),
    ]:
        front_bracts.set_px(px_x, px_y, col)

    front_bracts.outline_outside(c("foliage", 0))
    front_bracts.composite_onto(canvas)

    return canvas.img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-wild-hops-stump": build_wild_hops_stump(),
        "fa-fallen-coconut-sprout-pair": build_fallen_coconut_sprout_pair(),
        "fa-wild-teasel-fork": build_wild_teasel_fork(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()