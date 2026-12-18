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
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0, x1, y, col):
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = col

    def vline(self, x, y0, y1, col):
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = col

    def rect(self, x0, y0, x1, y1, col):
        self.draw.rectangle([x0, y0, x1, y1], fill=col)

    def ellipse_fill(self, cx, cy, rx, ry, col):
        for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.put(x, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


# ---------------------------------------------------------------------------
# Sprite 1: fa-harbor-mangrove-propagules (32x32)
# ---------------------------------------------------------------------------
def draw_mangrove_propagules():
    rng = random.Random(101)
    c = Canvas(32, 32)
    soil = PAL["soil"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    cha = PAL["cha"]
    foliage = PAL["foliage"]
    teal = PAL["teal"]
    asphalt = PAL["asphalt"]
    stone = PAL["stone"]

    # 1. Soft opaque contact shadow & tidal mud flat (3/4 top-down oval mound)
    c.ellipse_fill(16.2, 26.8, 14.0, 4.1, darkwood[0])
    c.ellipse_fill(16.0, 26.2, 13.8, 4.2, asphalt[0])

    # Mud top plane & thick front bank
    for y in range(19, 31):
        for x in range(2, 30):
            dx = (x - 15.8) / 13.3
            dy = (y - 25.0) / 4.7
            wobble = 0.06 * math.sin(x * 0.7 + y * 0.4)
            d2 = dx * dx + dy * dy + wobble
            if d2 <= 1.0:
                if d2 > 0.80 or y >= 29:
                    if y >= 27 and x > 14:
                        c.put(x, y, darkwood[0])
                    else:
                        c.put(x, y, soil[0])
                elif y >= 27:
                    c.put(x, y, soil[1] if x < 18 else darkwood[1])
                else:
                    # Cool dark wet silt base so warm pointed brown bases pop clearly
                    if dx + dy * 0.6 < -0.35:
                        c.put(x, y, soil[2])
                    elif dx + dy * 0.5 < 0.25:
                        c.put(x, y, stone[1])
                    else:
                        c.put(x, y, soil[1])

    # Wet tidal water puddles & mud ridge highlights
    for px_x, px_y, rx, ry in [(9.0, 25.5, 3.0, 1.3), (16.0, 23.6, 3.1, 1.2), (22.2, 25.6, 3.0, 1.3)]:
        c.ellipse_fill(px_x, px_y, rx, ry, teal[0])
        c.ellipse_fill(px_x - 0.3, px_y - 0.1, rx - 0.9, ry - 0.4, teal[1])

    # Mud highlights (top-left lit wet mud ripples)
    mud_highlights = [
        (5, 24, soil[3]), (6, 23, soil[4]), (7, 23, soil[3]),
        (12, 22, soil[3]), (13, 21, soil[4]), (12, 26, soil[3]), (13, 26, soil[4]),
        (18, 26, soil[3]), (19, 25, soil[3]), (20, 22, soil[2]),
        (25, 23, soil[2]), (26, 24, soil[2]), (8, 27, soil[2]), (15, 28, soil[2]),
        (6, 25, teal[2]), (14, 24, teal[2]), (24, 26, teal[1]),
    ]
    for mx, my, mcol in mud_highlights:
        c.put(mx, my, mcol)

    def draw_paddle_leaf(x0, y0, x1, y1, lit_bias=0):
        vx = x1 - x0
        vy = y1 - y0
        length = math.hypot(vx, vy)
        ux, uy = vx / length, vy / length
        nx, ny = -uy, ux

        interior = {}
        min_x = max(0, int(min(x0, x1) - 5))
        max_x = min(31, int(max(x0, x1) + 5))
        min_y = max(0, int(min(y0, y1) - 5))
        max_y = min(31, int(max(y0, y1) + 5))

        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                rx = x - x0
                ry = y - y0
                s = rx * ux + ry * uy
                t = s / length
                if -0.04 <= t <= 1.04:
                    p = rx * nx + ry * ny
                    # Paddle shape: narrow petiole widening into plump rounded blade
                    if t < 0.0:
                        half_w = 0.0
                    elif t < 0.22:
                        half_w = 0.55 + (t / 0.22) * 1.15
                    elif t <= 0.76:
                        u_mid = (t - 0.22) / 0.54
                        half_w = 1.70 + 0.65 * math.sin(u_mid * math.pi * 0.85)
                    elif t <= 1.0:
                        u_tip = (t - 0.76) / 0.24
                        half_w = 2.15 * math.sqrt(max(0.0, 1.0 - u_tip * u_tip))
                    else:
                        half_w = 0.0

                    if abs(p) <= half_w and half_w > 0.15:
                        # Top-left sunlight directional score
                        light_val = -(x - (x0 + vx * 0.5)) * 0.22 - (y - (y0 + vy * 0.5)) * 0.35 + lit_bias
                        if abs(p) < 0.48 and 0.16 < t < 0.82:
                            col = foliage[2] if light_val < -0.3 else foliage[3]
                        elif light_val > 0.55:
                            col = foliage[6]
                        elif light_val > -0.05:
                            col = foliage[5]
                        elif light_val > -0.65:
                            col = foliage[4]
                        else:
                            col = foliage[2]
                        interior[(x, y)] = col

        # 4-connected material outline in foliage[0]
        for (ix, iy) in interior:
            for ox, oy in ((ix - 1, iy), (ix + 1, iy), (ix, iy - 1), (ix, iy + 1)):
                if (ox, oy) not in interior:
                    c.put(ox, oy, foliage[0])
        for (ix, iy), col in interior.items():
            c.put(ix, iy, col)

    def draw_propagule_shaft(bx, by, ax, ay):
        vx = ax - bx
        vy = ay - by
        length = math.hypot(vx, vy)
        ux, uy = vx / length, vy / length
        # Right-pointing normal when vector goes upward (uy < 0 => -uy > 0)
        nx, ny = -uy, ux

        interior = {}
        is_brown = {}

        min_x = max(0, int(min(bx, ax) - 5))
        max_x = min(31, int(max(bx, ax) + 5))
        min_y = max(0, int(min(by, ay) - 5))
        max_y = min(31, int(max(by, ay) + 5))

        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                rx = x - bx
                ry = y - by
                s = rx * ux + ry * uy
                t = s / length
                p = rx * nx + ry * ny
                if 0.0 <= t <= 1.02:
                    if t < 0.34:
                        # Pointed brown base tapering down to sharp tip at t=0
                        half_w = 0.38 + (t / 0.34) * 1.45
                    elif t < 0.82:
                        # Thick club-like green propagule body
                        u_body = (t - 0.34) / 0.48
                        half_w = 1.83 + 0.25 * math.sin(u_body * math.pi)
                    else:
                        # Upper neck beneath leaf crown
                        u_top = (t - 0.82) / 0.20
                        half_w = 1.80 - 0.45 * min(1.0, u_top)

                    if abs(p) <= half_w:
                        norm_p = p / max(0.5, half_w)
                        # Slight downward curve on brown-green collar for 3/4 cylinder depth
                        t_collar = 0.37 - 0.03 * (norm_p * norm_p)
                        if t <= t_collar:
                            is_brown[(x, y)] = True
                            if t > t_collar - 0.05:
                                col = cha[3] if norm_p < 0.2 else wood[2]
                            elif norm_p < -0.35:
                                col = cha[6]
                            elif norm_p < 0.20:
                                col = cha[5]
                            elif norm_p < 0.62:
                                col = cha[4]
                            else:
                                col = wood[2]
                        else:
                            is_brown[(x, y)] = False
                            if norm_p < -0.42:
                                col = foliage[6] if t > 0.60 else foliage[5]
                            elif norm_p < 0.12:
                                col = foliage[4]
                            elif norm_p < 0.58:
                                col = foliage[3]
                            else:
                                col = foliage[2]
                        interior[(x, y)] = col

        # Guarantee crisp pointed brown tip pixel at exact base
        tip_pt = (int(round(bx)), int(round(by)))
        interior[tip_pt] = cha[4]
        is_brown[tip_pt] = True

        # Outline brown part with wood[0] and green part with foliage[0]
        for (ix, iy), brown_flag in is_brown.items():
            ocol = wood[0] if brown_flag else foliage[0]
            for ox, oy in ((ix - 1, iy), (ix + 1, iy), (ix, iy - 1), (ix, iy + 1)):
                if (ox, oy) not in interior:
                    c.put(ox, oy, ocol)

        for (ix, iy), col in interior.items():
            c.put(ix, iy, col)

        # Add 2 tiny lenticel speckles on the brown base & green body for texture
        for (ix, iy), brown_flag in list(interior.items()):
            if brown_flag and rng.random() < 0.14 and interior[(ix, iy)] in (cha[4], cha[5]):
                c.put(ix, iy, cha[6])

    # Propagule 2 (Center-back, tallest, slight tilt right)
    draw_paddle_leaf(16.2, 8.2, 9.5, 2.5, lit_bias=0.35)
    draw_propagule_shaft(16.0, 23.0, 16.5, 8.2)
    draw_paddle_leaf(16.6, 8.2, 23.2, 3.2, lit_bias=0.10)

    # Propagule 1 (Left, leaning noticeably left)
    draw_paddle_leaf(6.2, 13.0, 1.8, 7.8, lit_bias=0.35)
    draw_propagule_shaft(9.2, 25.0, 6.0, 13.0)
    draw_paddle_leaf(6.4, 13.2, 11.8, 15.0, lit_bias=0.05)

    # Propagule 3 (Right, leaning noticeably right)
    draw_paddle_leaf(25.2, 13.2, 20.0, 8.8, lit_bias=0.15)
    draw_propagule_shaft(22.0, 25.0, 25.5, 13.2)
    draw_paddle_leaf(25.6, 13.4, 29.8, 14.8, lit_bias=-0.10)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-harbor-amphora-shipping-cradle (48x32)
# ---------------------------------------------------------------------------
def draw_amphora_shipping_cradle():
    c = Canvas(48, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    brick = PAL["brick"]
    red = PAL["red"]
    aka = PAL["aka"]
    straw = PAL["straw"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under feet & softly beneath pointed amphora tips
    # Keep y=25..28 completely clear between feet (x=10..37) so pointed clay bottoms read unmistakably
    c.rect(4, 29, 10, 30, darkwood[0])
    c.rect(37, 29, 43, 30, darkwood[0])
    c.hline(5, 42, 30, asphalt[0])
    c.hline(14, 18, 29, asphalt[1])
    c.hline(29, 33, 29, asphalt[1])
    c.hline(13, 19, 30, darkwood[0])
    c.hline(28, 34, 30, darkwood[0])

    # 2. Back timber frame (back posts, back feet, back upper & lower rails)
    # Back-left post & foot (x=7..9, y=8..27)
    c.rect(7, 8, 9, 27, wood[0])
    c.vline(8, 9, 26, wood[2])
    # Back-right post & foot (x=38..40, y=8..27)
    c.rect(38, 8, 40, 27, wood[0])
    c.vline(39, 9, 26, wood[1])

    # Back lower rail (y=19..21, x=8..39)
    c.hline(8, 39, 19, wood[0])
    c.hline(8, 39, 20, wood[2])
    c.hline(8, 39, 21, wood[0])

    # Back upper rail (y=8..11, x=7..40) with 3/4 top wood edge
    c.hline(7, 40, 8, wood[0])
    c.hline(8, 39, 9, cedar[3])
    c.hline(8, 39, 10, wood[2])
    c.hline(7, 40, 11, wood[0])

    # 3. Two tall red amphoras standing shoulder to shoulder (cx=16 and cx=31)
    def draw_amphora(cx):
        # Loop handles FIRST (y=4..10) above the top rail, with open through-holes
        # Left loop handle
        lh_pixels = [
            (cx - 3, 5, brick[5]), (cx - 4, 5, brick[6]), (cx - 5, 5, brick[5]),
            (cx - 6, 6, brick[6]), (cx - 5, 6, brick[5]),
            (cx - 6, 7, brick[5]),
            (cx - 6, 8, brick[5]),
            (cx - 6, 9, brick[4]), (cx - 5, 9, brick[4]),
            (cx - 5, 10, brick[4]), (cx - 4, 10, brick[4]),
        ]
        # Right loop handle
        rh_pixels = [
            (cx + 3, 5, brick[4]), (cx + 4, 5, brick[4]), (cx + 5, 5, brick[3]),
            (cx + 5, 6, brick[3]), (cx + 6, 6, brick[4]),
            (cx + 6, 7, brick[3]),
            (cx + 6, 8, brick[3]),
            (cx + 5, 9, brick[2]), (cx + 6, 9, brick[2]),
            (cx + 4, 10, brick[3]), (cx + 5, 10, brick[2]),
        ]
        handle_pts = {(px_x, px_y): col for px_x, px_y, col in lh_pixels + rh_pixels}
        for (hx, hy) in handle_pts:
            for ox, oy in ((hx - 1, hy), (hx + 1, hy), (hx, hy - 1), (hx, hy + 1)):
                if (ox, oy) not in handle_pts:
                    c.put(ox, oy, brick[0])
        for (hx, hy), col in handle_pts.items():
            c.put(hx, hy, col)

        # Amphora body profile from mouth (y=1) to pointed clay bottom tip (y=28)
        # Shoulder half-width = 7 at y=11..15 so cx=16 (x=9..23) and cx=31 (x=24..38) touch shoulder to shoulder!
        profile = {
            1: 2,
            2: 3,
            3: 3,
            4: 3,
            5: 2,
            6: 2,
            7: 3,
            8: 4,
            9: 5,
            10: 6,
            11: 7,
            12: 7,
            13: 7,
            14: 7,
            15: 7,
            16: 6,
            17: 6,
            18: 6,
            19: 5,
            20: 5,
            21: 4,
            22: 4,
            23: 3,
            24: 3,
            25: 3,
            26: 2,
            27: 1,
            28: 0,
        }

        body = {}
        for y, hw in profile.items():
            for dx in range(-hw, hw + 1):
                x = cx + dx
                if y == 1:
                    col = brick[5] if dx <= 0 else brick[4]
                elif y in (2, 3):
                    # 3/4 oval rim & dark recessed mouth opening
                    if abs(dx) <= 1 or (y == 3 and abs(dx) == 2 and dx > 0):
                        col = brick[0] if dx >= 0 else brick[1]
                    elif dx < 0:
                        col = brick[6]
                    else:
                        col = brick[4]
                elif y == 4:
                    # Front lip of collared rim
                    col = brick[6] if dx < 0 else (brick[5] if dx == 0 else brick[3])
                elif y in (5, 6, 7):
                    # Neck
                    if dx < 0:
                        col = brick[5]
                    elif dx == 0:
                        col = brick[4]
                    else:
                        col = brick[2]
                elif 8 <= y <= 13:
                    # Broad 3/4 top-facing rounded red terracotta shoulder dome
                    norm_x = dx / max(1.0, float(hw))
                    top_light = -norm_x * 0.65 + (11.5 - y) * 0.14
                    if top_light > 0.58:
                        col = aka[6]
                    elif top_light > 0.25:
                        col = brick[6]
                    elif top_light > -0.05:
                        col = brick[5]
                    elif top_light > -0.32:
                        col = red[3]
                    elif top_light > -0.58:
                        col = brick[3]
                    else:
                        col = brick[2]
                else:
                    # Tapering red clay lower body & pointed bottom spike (y=14..28)
                    if hw == 0:
                        col = brick[3]
                    else:
                        norm_x = dx / float(hw)
                        if norm_x < -0.45:
                            col = brick[5]
                        elif norm_x < -0.05:
                            col = red[3] if y < 23 else brick[4]
                        elif norm_x < 0.42:
                            col = brick[3]
                        else:
                            col = brick[2] if y >= 25 else brick[1]
                body[(x, y)] = col

        # Decorative dark clay shoulder band at y=11 for unmistakable Mediterranean amphora read
        for dx in range(-5, 6):
            if (cx + dx, 11) in body:
                body[(cx + dx, 11)] = red[2] if dx < 0 else brick[2]

        # Outline entire amphora body in brick[0]
        for (bx, by) in body:
            for ox, oy in ((bx - 1, by), (bx + 1, by), (bx, by - 1), (bx, by + 1)):
                if (ox, oy) not in body:
                    c.put(ox, oy, brick[0])
        for (bx, by), col in body.items():
            c.put(bx, by, col)

    draw_amphora(16)
    draw_amphora(31)

    # 4. Side 3/4 top rails & center divider bar (showing flat top wooden surfaces)
    # Left side top rail stepping forward from (7, 9) to (4, 14)
    for i, y in enumerate(range(9, 14)):
        sx = 7 - (i * 3) // 4
        c.put(sx - 1, y, wood[0])
        c.put(sx, y, cedar[5])
        c.put(sx + 1, y, cedar[4])
        c.put(sx + 2, y, wood[0])

    # Right side top rail stepping forward from (39, 9) to (42, 14)
    for i, y in enumerate(range(9, 14)):
        sx = 39 + (i * 3) // 4
        c.put(sx - 1, y, wood[0])
        c.put(sx, y, cedar[4])
        c.put(sx + 1, y, cedar[3])
        c.put(sx + 2, y, wood[0])

    # Center front-to-back cross divider top plane between the two amphoras (x=23..24, y=10..13)
    for y in range(10, 14):
        c.put(22, y, wood[0])
        c.put(23, y, cedar[4])
        c.put(24, y, cedar[3])
        c.put(25, y, wood[0])

    # Left & right lower side stretchers in 3/4 view (y=20..22)
    for i, y in enumerate(range(20, 23)):
        lx = 7 - i
        rx = 39 + i
        c.hline(lx, lx + 2, y, cedar[3])
        c.put(lx - 1, y, wood[0])
        c.hline(rx - 1, rx + 1, y, wood[4])
        c.put(rx + 2, y, wood[0])

    # 5. Front open carrier rails, center vertical divider slat, and sturdy corner feet
    # Center vertical front divider connecting upper & lower front rails ONLY (stops at y=24 so bottom stays open!)
    c.rect(22, 16, 25, 23, wood[0])
    c.vline(23, 16, 22, wood[5])
    c.vline(24, 16, 22, wood[3])

    # Front upper horizontal rail (y=13..17, x=4..43) with 2px visible 3/4 top plane
    c.hline(4, 43, 13, wood[0])
    c.hline(5, 42, 14, cedar[5])
    c.hline(5, 42, 15, cedar[4])
    c.hline(5, 42, 16, wood[4])
    c.hline(4, 43, 17, wood[0])
    # Wood grain texture along front upper rail
    for gx in (10, 11, 18, 19, 28, 29, 36):
        c.put(gx, 14, cedar[4])
        c.put(gx + 1, 16, wood[3])

    # Rope lashing wraps securing amphoras to front top rail
    for rx in (15, 16, 31, 32):
        c.put(rx, 13, straw[1])
        c.put(rx, 14, straw[4])
        c.put(rx, 15, straw[3])
        c.put(rx, 16, straw[2])
        c.put(rx, 17, straw[0])

    # Front lower horizontal rail (y=21..24, x=4..43) holding lower cones while pointed bottoms hang below y=24
    c.hline(4, 43, 21, wood[0])
    c.hline(5, 42, 22, cedar[4])
    c.hline(5, 42, 23, wood[3])
    c.hline(4, 43, 24, wood[0])

    # Sturdy front-left corner leg & block foot (x=3..7, y=13..29)
    c.rect(3, 13, 7, 29, wood[0])
    c.hline(4, 6, 14, cedar[5])
    for y in range(15, 29):
        c.put(4, y, cedar[4] if y < 25 else cedar[3])
        c.put(5, y, wood[5] if y < 25 else wood[4])
        c.put(6, y, wood[3] if y < 25 else wood[2])
    # Flared inner foot block at y=26..29 (x=7..8)
    c.rect(7, 26, 8, 29, wood[0])
    c.vline(7, 27, 28, wood[2])

    # Sturdy front-right corner leg & block foot (x=40..44, y=13..29)
    c.rect(40, 13, 44, 29, wood[0])
    c.hline(41, 43, 14, cedar[4])
    for y in range(15, 29):
        c.put(41, y, wood[5] if y < 25 else wood[4])
        c.put(42, y, wood[4] if y < 25 else wood[3])
        c.put(43, y, wood[2] if y < 25 else wood[1])
    # Flared inner foot block at y=26..29 (x=39..40)
    c.rect(39, 26, 40, 29, wood[0])
    c.vline(40, 27, 28, wood[4])

    # Iron corner hardware bolts on front posts
    for bx, by in ((5, 16), (5, 23), (42, 16), (42, 23)):
        c.put(bx, by, steel[4])
        c.put(bx + 1, by, steel[1])

    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-harbor-binnacle (32x48)
# ---------------------------------------------------------------------------
def draw_binnacle():
    c = Canvas(32, 48)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    red = PAL["red"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    concrete = PAL["concrete"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow (opaque dark pixels at bottom-right bias)
    c.ellipse_fill(16.5, 44.2, 10.6, 2.5, darkwood[0])
    c.ellipse_fill(16.0, 43.8, 10.2, 2.3, asphalt[0])

    # 2. Squat Teak Pedestal Base Plinth (x=6..25, y=37..45)
    # Stepped octagonal/elliptical deck flange with clear 3/4 top bevel plane
    base_body = {}
    for y in range(37, 46):
        for x in range(6, 26):
            if y <= 41:
                dx = (x - 15.5) / 9.8
                dy = (y - 39.2) / 2.6
                if dx * dx + dy * dy <= 1.0:
                    # 3/4 top flange bevel
                    if dx + dy * 0.4 < -0.25:
                        col = cedar[4]
                    elif dx < 0.25:
                        col = floorwood[4]
                    else:
                        col = wood[4]
                    base_body[(x, y)] = col
            if y >= 40:
                dx = (x - 15.5) / 9.8
                # Vertical front wall curving down to y=44/45
                front_bot = 43.4 + 1.4 * math.sqrt(max(0.0, 1.0 - dx * dx))
                if abs(dx) <= 0.98 and y <= front_bot:
                    if y >= 40 and (x, y - 1) in base_body and y <= 41 and abs(dx) < 0.85:
                        pass
                    else:
                        if dx < -0.45:
                            col = floorwood[3]
                        elif dx < 0.05:
                            col = wood[4]
                        elif dx < 0.50:
                            col = wood[3]
                        else:
                            col = wood[1]
                        base_body[(x, y)] = col

    for (bx, by) in base_body:
        for ox, oy in ((bx - 1, by), (bx + 1, by), (bx, by - 1), (bx, by + 1)):
            if (ox, oy) not in base_body:
                c.put(ox, oy, wood[0])
    for (bx, by), col in base_body.items():
        c.put(bx, by, col)

    # Brass deck bolts on the base top plane
    for bx, by in ((8, 39), (12, 41), (19, 41), (23, 39)):
        c.put(bx, by, yellow[4])
        c.put(bx, by + 1, yellow[1])

    # 3. Squat Teak Pedestal Shaft (wide 16px shaft x=8..23, y=24..39)
    shaft = {}
    for y in range(25, 40):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.8
            bot_curve = 38.2 + 1.3 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if abs(dx) <= 0.98 and y <= bot_curve:
                # Vertical teak stave fluting & top-left lit cylindrical volume
                if x in (11, 15, 19):
                    col = wood[2] if x < 18 else wood[1]
                elif dx < -0.48:
                    col = cedar[4]
                elif dx < -0.05:
                    col = floorwood[4]
                elif dx < 0.38:
                    col = floorwood[3]
                elif dx < 0.70:
                    col = wood[3]
                else:
                    col = wood[1]
                shaft[(x, y)] = col

    # Outline left/right/bottom of shaft in wood[0]
    for (sx, sy) in shaft:
        for ox, oy in ((sx - 1, sy), (sx + 1, sy), (sx, sy + 1)):
            if (ox, oy) not in shaft:
                c.put(ox, oy, wood[0])
    for (sx, sy), col in shaft.items():
        c.put(sx, sy, col)

    # Curved horizontal brass clamping band around squat teak shaft (y=32..34)
    for x in range(8, 24):
        dx = (x - 15.5) / 7.8
        cy_band = int(round(32.2 + 0.9 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        if x in (8, 23):
            c.put(x, cy_band, yellow[0])
            c.put(x, cy_band + 1, yellow[0])
        else:
            bcol = yellow[5] if dx < -0.4 else (yellow[4] if dx < 0.1 else (yellow[2] if dx < 0.55 else yellow[1]))
            c.put(x, cy_band, bcol)
            c.put(x, cy_band + 1, yellow[0])

    # Small brass & dark-glass clinometer plaque on upper front of teak shaft
    c.rect(13, 28, 18, 30, yellow[0])
    c.hline(14, 17, 29, yellow[3])
    c.put(15, 29, kuro[1])
    c.put(16, 29, kuro[1])

    # Upper Teak Collar Table (x=7..24, y=21..26) carrying the compass & side brackets
    collar = {}
    for y in range(21, 27):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.8
            dy = (y - 23.0) / 2.3
            if y <= 24 and dx * dx + dy * dy <= 1.0:
                collar[(x, y)] = cedar[5] if dx < -0.3 else (floorwood[4] if dx < 0.3 else wood[4])
            elif 23 <= y <= 26:
                bot_c = 24.8 + 1.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
                if abs(dx) <= 0.98 and y <= bot_c and (x, y) not in collar:
                    collar[(x, y)] = floorwood[3] if dx < -0.2 else (wood[3] if dx < 0.4 else wood[1])

    for (cx_p, cy_p) in collar:
        for ox, oy in ((cx_p - 1, cy_p), (cx_p + 1, cy_p), (cx_p, cy_p - 1), (cx_p, cy_p + 1)):
            if (ox, oy) not in collar:
                c.put(ox, oy, wood[0])
    for (cx_p, cy_p), col in collar.items():
        c.put(cx_p, cy_p, col)

    # 4. Side Brackets & Round Iron Compensating Balls on Either Side
    # Left brass/iron bracket arm (x=3..7, y=21..24)
    c.rect(3, 22, 7, 24, yellow[0])
    c.hline(4, 7, 23, yellow[3])
    c.put(4, 21, kuro[0])
    c.put(4, 22, yellow[4])

    # Right brass/iron bracket arm (x=24..28, y=21..24)
    c.rect(24, 22, 28, 24, yellow[0])
    c.hline(24, 27, 23, yellow[2])
    c.put(27, 21, kuro[0])
    c.put(27, 22, yellow[2])

    def draw_iron_ball(cx, cy):
        # Crisp 7x7 round cast-iron sphere (radius 3.3 -> row widths 3,5,7,7,7,5,3)
        ball = {}
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                dist2 = dx * dx + dy * dy
                if dist2 <= 11:
                    x, y = cx + dx, cy + dy
                    if dist2 >= 8 or abs(dx) == 3 or abs(dy) == 3:
                        ball[(x, y)] = kuro[0]
                    else:
                        # Top-left spherical metallic iron shading
                        ld = math.hypot(dx + 1.1, dy + 1.2)
                        if ld < 0.85:
                            ball[(x, y)] = kuro[6]
                        elif ld < 1.65:
                            ball[(x, y)] = kuro[5]
                        elif ld < 2.35:
                            ball[(x, y)] = kuro[4]
                        elif ld < 3.05:
                            ball[(x, y)] = kuro[2]
                        else:
                            ball[(x, y)] = kuro[1]
        for (bx, by), col in ball.items():
            c.put(bx, by, col)

    draw_iron_ball(4, 18)
    draw_iron_ball(27, 18)

    # 5. Hooded Brass Compass Housing with Tilted Top-Facing Dial & Broad Red Needle
    # Brass hood dome (y=4..16, x=8..23) + lower brass compass bowl (y=15..23, x=9..22)
    hood = {}
    for y in range(4, 24):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.8
            if y <= 14:
                # Domed brass binnacle helmet over back & sides
                dy = (y - 11.5) / 7.6
                if dx * dx + dy * dy <= 1.0:
                    light = -dx * 0.65 - dy * 0.55
                    if light > 0.62:
                        col = yellow[5]
                    elif light > 0.28:
                        col = yellow[4]
                    elif light > -0.05:
                        col = yellow[3]
                    elif light > -0.35:
                        col = yellow[2]
                    elif light > -0.62:
                        col = orange[2]
                    else:
                        col = yellow[1]
                    hood[(x, y)] = col
            else:
                # Lower brass compass bowl resting on teak collar
                dx_b = (x - 15.5) / 7.0
                bot_y = 21.6 + 1.5 * math.sqrt(max(0.0, 1.0 - dx_b * dx_b))
                if abs(dx_b) <= 1.0 and y <= bot_y:
                    if dx_b < -0.45:
                        col = yellow[4]
                    elif dx_b < 0.08:
                        col = yellow[3]
                    elif dx_b < 0.52:
                        col = yellow[2]
                    else:
                        col = yellow[1]
                    hood[(x, y)] = col

    # Top brass hood vent finial cap (x=14..17, y=2..4)
    for x in range(14, 18):
        hood[(x, 3)] = yellow[5] if x == 14 else (yellow[4] if x == 15 else (yellow[3] if x == 16 else yellow[1]))
    hood[(15, 2)] = yellow[4]
    hood[(16, 2)] = yellow[3]

    # Outline brass hood + bowl in yellow[0]
    for (hx, hy) in hood:
        for ox, oy in ((hx - 1, hy), (hx + 1, hy), (hx, hy - 1), (hx, hy + 1)):
            if (ox, oy) not in hood:
                c.put(ox, oy, yellow[0])
    for (hx, hy), col in hood.items():
        c.put(hx, hy, col)

    # Rolled brass hood visor arch & bezel framing the 3/4 top-facing compass face (x=10..21, y=9..20)
    dial_cells = {}
    bezel_cells = {}
    for y in range(8, 21):
        for x in range(9, 23):
            dx = (x - 15.5) / 5.4
            dy = (y - 14.5) / 5.0
            r2 = dx * dx + dy * dy
            if r2 <= 0.86:
                # Cream compass card inside open front/top hood aperture
                if y <= 10:
                    # Slight interior visor cast shadow from the brass hood overhead
                    col = cream[3] if x < 16 else cream[2]
                elif dx + dy * 0.5 < -0.15:
                    col = cream[6]
                elif dx + dy * 0.5 < 0.45:
                    col = cream[5]
                else:
                    col = cream[4]
                dial_cells[(x, y)] = col
            elif r2 <= 1.24:
                # Gleaming brass bezel & rolled hood visor rim
                if y <= 9:
                    bcol = yellow[5] if dx < 0.0 else yellow[3]
                elif dx < -0.2:
                    bcol = yellow[4]
                elif dx < 0.35:
                    bcol = yellow[3]
                else:
                    bcol = yellow[1]
                bezel_cells[(x, y)] = bcol

    for (bx, by), col in bezel_cells.items():
        c.put(bx, by, col)
    # Crisp inner dark brass rim around compass glass
    for (dx_p, dy_p) in dial_cells:
        for ox, oy in ((dx_p - 1, dy_p), (dx_p + 1, dy_p), (dx_p, dy_p - 1), (dx_p, dy_p + 1)):
            if (ox, oy) not in dial_cells and oy <= 10:
                c.put(ox, oy, yellow[0])
    for (dx_p, dy_p), col in dial_cells.items():
        c.put(dx_p, dy_p, col)

    # Subtle cardinal degree ticks on cream compass card
    for tx, ty in ((15, 10), (20, 14), (16, 19), (11, 15)):
        if (tx, ty) in dial_cells:
            c.put(tx, ty, concrete[2])

    # Broad red compass needle visible from above (bold 3-4px wide lozenge across dial)
    needle_pixels = [
        # NNW bright red pointer blade
        (12, 11, red[4]), (13, 11, red[5]),
        (12, 12, red[3]), (13, 12, red[4]), (14, 12, red[5]),
        (13, 13, red[3]), (14, 13, red[4]), (15, 13, red[4]), (16, 13, red[3]),
        (13, 14, red[2]), (14, 14, red[3]), (16, 14, red[3]), (17, 14, red[2]),
        # SSE shaded red tail half
        (14, 15, red[2]), (15, 15, red[3]), (16, 15, red[3]), (17, 15, red[2]),
        (15, 16, red[2]), (16, 16, red[3]), (17, 16, red[2]), (18, 16, red[1]),
        (16, 17, red[2]), (17, 17, red[2]), (18, 17, red[1]),
        (18, 18, red[1]),
    ]
    for nx, ny, ncol in needle_pixels:
        c.put(nx, ny, ncol)

    # Gleaming brass center pivot cap & subtle glass specular glint
    c.put(15, 14, yellow[5])
    c.put(18, 12, coolwhite[5])
    c.put(19, 13, coolwhite[4])

    return c.img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    out_path = pathlib.Path(out_dir)

    sprites = [
        ("fa-harbor-mangrove-propagules", (32, 32), draw_mangrove_propagules()),
        ("fa-harbor-amphora-shipping-cradle", (48, 32), draw_amphora_shipping_cradle()),
        ("fa-harbor-binnacle", (32, 48), draw_binnacle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_path), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()