import math
import os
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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)

    def put(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.img.putpixel((ix, iy), color)

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.img.getpixel((ix, iy))
        return TRANSPARENT

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.put(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.put(x, y, color)

    def line(self, x0, y0, x1, y1, color):
        x0, y0 = int(round(x0)), int(round(y0))
        x1, y1 = int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def polygon_mask(self, pts):
        m = Image.new("1", (self.w, self.h), 0)
        d = ImageDraw.Draw(m)
        d.polygon([(int(round(px)), int(round(py))) for px, py in pts], fill=1, outline=1)
        return {(x, y) for y in range(self.h) for x in range(self.w) if m.getpixel((x, y))}


def is_boundary(mask_set, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask_set:
            return True
    return False


def draw_contact_shadow(cv, cx, cy, rx, ry):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                cv.put(x, y, PAL["ink"][0])
            elif d <= 1.0:
                cv.put(x, y, PAL["asphalt"][1])


# ---------------------------------------------------------------------------
# Sprite 1: fa-fairy-maple-seed-spectacle-stand (32x32)
# ---------------------------------------------------------------------------
def build_spectacle_stand():
    cv = Canvas(32, 32)
    cx = 15.5

    # 1. Soft opaque contact shadow
    draw_contact_shadow(cv, cx, 28.4, 10.6, 2.2)

    # 2. Flat chestnut base (3/4 top-down glossy mahogany chestnut slab with tan hilum)
    base_mask = set()
    top_mask = set()
    for y in range(19, 30):
        for x in range(5, 27):
            nx = (x - cx) / 9.8
            if abs(nx) <= 1.0:
                y_top = 23.0 - 3.1 * math.sqrt(max(0.0, 1.0 - nx * nx))
                y_top_front = 23.0 + 3.2 * math.sqrt(max(0.0, 1.0 - nx * nx)) + 0.4 * math.exp(-((nx / 0.35) ** 2))
                y_bot = y_top_front + 3.0 * math.sqrt(max(0.0, 1.0 - 0.55 * nx * nx))
                if y_top <= y <= y_bot:
                    base_mask.add((x, y))
                if y_top <= y <= y_top_front:
                    top_mask.add((x, y))

    for (x, y) in base_mask:
        if is_boundary(base_mask, x, y):
            cv.put(x, y, PAL["darkwood"][0])
            continue
        nx = (x - cx) / 9.8
        if (x, y) in top_mask:
            # Chestnut pale tan hilum patch in the center of the flat top plane
            hd = ((x - cx) / 5.0) ** 2 + ((y - 22.8) / 1.8) ** 2
            if hd <= 1.0:
                if x < 14 or y < 22:
                    cv.put(x, y, PAL["cedar"][4])
                elif x > 17 or y > 23:
                    cv.put(x, y, PAL["cedar"][2])
                else:
                    cv.put(x, y, PAL["cedar"][3])
            else:
                lit = -nx * 0.65 - ((y - 23.0) / 3.2) * 0.55
                if lit > 0.42:
                    cv.put(x, y, PAL["wood"][5])
                elif lit > 0.12:
                    cv.put(x, y, PAL["wood"][4])
                elif lit > -0.22:
                    cv.put(x, y, PAL["darkwood"][4])
                else:
                    cv.put(x, y, PAL["darkwood"][2])
        else:
            # Front curved chestnut wall with subtle vertical striations
            stripe = ((x + 1) % 3 == 0)
            if nx < -0.35:
                cv.put(x, y, PAL["darkwood"][4] if stripe else PAL["wood"][4])
            elif nx < 0.2:
                cv.put(x, y, PAL["darkwood"][3] if stripe else PAL["darkwood"][4])
            elif nx < 0.6:
                cv.put(x, y, PAL["darkwood"][2] if stripe else PAL["darkwood"][3])
            else:
                cv.put(x, y, PAL["darkwood"][1])

    # Rim bevel separating top plane and front face + glossy chestnut highlight
    for x in range(7, 25):
        nx = (x - cx) / 9.8
        yf = int(round(23.0 + 3.2 * math.sqrt(max(0.0, 1.0 - nx * nx)) + 0.4 * math.exp(-((nx / 0.35) ** 2))))
        if (x, yf) in base_mask and not is_boundary(base_mask, x, yf):
            cv.put(x, yf, PAL["wood"][5] if x < 15 else (PAL["darkwood"][4] if x < 20 else PAL["darkwood"][2]))
    cv.put(8, 22, PAL["wood"][6])
    cv.put(9, 21, PAL["cream"][5])
    cv.put(10, 21, PAL["wood"][6])

    # 3. Two upward-swept maple seeds (samaras)
    def make_wing_poly(is_right):
        rib = []
        inner = []
        steps = 28
        for i in range(steps + 1):
            t = i / steps
            rx = 13.0 * ((1 - t) ** 2) + 4.0 * 2 * (1 - t) * t + 2.2 * (t ** 2)
            ry = 21.6 * ((1 - t) ** 2) + 15.2 * 2 * (1 - t) * t + 4.5 * (t ** 2)
            ix = 14.6 * ((1 - t) ** 2) + 11.8 * 2 * (1 - t) * t + 5.8 * (t ** 2)
            iy = 19.6 * ((1 - t) ** 2) + 6.2 * 2 * (1 - t) * t + 3.0 * (t ** 2)
            if is_right:
                rx = 31.0 - rx
                ix = 31.0 - ix
            rib.append((rx, ry))
            inner.append((ix, iy))
        tip = [(3.6 if not is_right else 27.4, 3.0)]
        return rib + tip + inner[::-1]

    left_wing = cv.polygon_mask(make_wing_poly(False))
    right_wing = cv.polygon_mask(make_wing_poly(True))

    for is_right, wmask in ((False, left_wing), (True, right_wing)):
        for (x, y) in wmask:
            lx = (31 - x) if is_right else x
            if is_boundary(wmask, x, y):
                if y <= 5 or (lx >= 7 and y < 13):
                    cv.put(x, y, PAL["cha"][1] if not is_right else PAL["cha"][0])
                else:
                    cv.put(x, y, PAL["wood"][0])
                continue

            t_approx = max(0.0, min(1.0, (21.5 - y) / 18.0))
            rib_x = 13.0 * ((1 - t_approx) ** 2) + 4.0 * 2 * (1 - t_approx) * t_approx + 2.2 * (t_approx ** 2)
            dist_rib = lx - rib_x

            if dist_rib <= 1.6:
                if not is_right:
                    cv.put(x, y, PAL["cha"][5] if y < 12 else PAL["cha"][4])
                else:
                    cv.put(x, y, PAL["cha"][4] if y < 10 else PAL["cha"][3])
            else:
                if not is_right:
                    if y < 7:
                        cv.put(x, y, PAL["straw"][5])
                    elif y < 13:
                        cv.put(x, y, PAL["cedar"][6])
                    else:
                        cv.put(x, y, PAL["cedar"][5])
                else:
                    if y < 7:
                        cv.put(x, y, PAL["cedar"][5])
                    elif y < 13:
                        cv.put(x, y, PAL["cedar"][4])
                    else:
                        cv.put(x, y, PAL["cedar"][3])

    # Delicate branching samara veins on both wings
    left_veins = [
        ((4, 8), (8, 5)),
        ((5, 11), (10, 7)),
        ((7, 14), (11, 10)),
        ((9, 17), (12, 14)),
    ]
    for (x0, y0), (x1, y1) in left_veins:
        for step in range(8):
            u = step / 7.0
            vx = int(round(x0 + (x1 - x0) * u))
            vy = int(round(y0 + (y1 - y0) * u))
            if (vx, vy) in left_wing and not is_boundary(left_wing, vx, vy):
                cv.put(vx, vy, PAL["cedar"][3])
            rvx = 31 - vx
            if (rvx, vy) in right_wing and not is_boundary(right_wing, rvx, vy):
                cv.put(rvx, vy, PAL["cha"][3])

    # Joined thick seed pods planted firmly in the chestnut hilum
    seed_mask = set()
    for y in range(18, 25):
        for x in range(11, 21):
            dl = (((x - 13.7) * 0.85 + (y - 21.0) * 0.52) / 2.5) ** 2 + ((-(x - 13.7) * 0.52 + (y - 21.0) * 0.85) / 1.9) ** 2
            dr = (((x - 17.3) * 0.85 - (y - 21.0) * 0.52) / 2.5) ** 2 + (((x - 17.3) * 0.52 + (y - 21.0) * 0.85) / 1.9) ** 2
            if (dl <= 1.0 or dr <= 1.0) and y <= 23:
                seed_mask.add((x, y))

    for x in range(12, 20):
        cv.put(x, 23, PAL["darkwood"][1])
    cv.put(11, 22, PAL["cedar"][2])
    cv.put(20, 22, PAL["darkwood"][2])

    for (x, y) in seed_mask:
        if is_boundary(seed_mask, x, y):
            cv.put(x, y, PAL["wood"][0])
        elif x in (15, 16) and y >= 20:
            cv.put(x, y, PAL["wood"][1] if x == 16 else PAL["cha"][3])
        elif x < 15:
            cv.put(x, y, PAL["cha"][6] if (x <= 13 and y <= 20) else PAL["cha"][4])
        else:
            cv.put(x, y, PAL["cha"][4] if (x <= 18 and y <= 20) else PAL["cha"][2])

    # 4. Spectacle temple arms receding backward in 3/4 view over the maple wings
    cv.line(6, 11, 9, 7, PAL["cedar"][3])
    cv.line(25, 11, 22, 7, PAL["cha"][2])

    cv.line(5, 12, 8, 6, PAL["yellow"][0])
    cv.line(6, 12, 9, 6, PAL["yellow"][3])
    cv.put(9, 5, PAL["yellow"][3])
    cv.put(10, 5, PAL["yellow"][0])
    cv.put(10, 6, PAL["yellow"][2])

    cv.line(26, 12, 23, 6, PAL["yellow"][0])
    cv.line(25, 12, 22, 6, PAL["yellow"][2])
    cv.put(22, 5, PAL["yellow"][2])
    cv.put(21, 5, PAL["yellow"][0])
    cv.put(21, 6, PAL["yellow"][1])

    # 5. Round amber spectacles resting across the front cradle of the two maple seeds
    for lx_c in (9.5, 21.5):
        for x in range(int(lx_c - 3), int(lx_c + 5)):
            if (x, 19) in left_wing or (x, 19) in right_wing or (x, 19) in seed_mask:
                cv.put(x, 19, PAL["wood"][1])

    # Arched nose bridge connecting the two round frames
    cv.hline(14, 17, 12, PAL["yellow"][0])
    cv.hline(14, 17, 13, PAL["yellow"][4])
    cv.put(16, 13, PAL["yellow"][3])
    cv.hline(14, 17, 14, PAL["yellow"][1])
    cv.put(15, 11, PAL["yellow"][0])
    cv.put(16, 11, PAL["yellow"][0])
    cv.put(15, 12, PAL["yellow"][4])
    cv.put(16, 12, PAL["yellow"][3])

    for lens_cx in (9.5, 21.5):
        lens_cy = 14.3
        rx_out, ry_out = 4.6, 4.3
        rx_mid, ry_mid = 3.6, 3.3
        rx_in, ry_in = 2.8, 2.6

        for y in range(9, 20):
            for x in range(int(lens_cx - 5), int(lens_cx + 6)):
                dx = x - lens_cx
                dy = y - lens_cy
                d_out = (dx / rx_out) ** 2 + (dy / ry_out) ** 2
                d_mid = (dx / rx_mid) ** 2 + (dy / ry_mid) ** 2
                d_in = (dx / rx_in) ** 2 + (dy / ry_in) ** 2

                if d_out <= 1.0:
                    if d_mid > 1.0:
                        if dx < 0 and dy < 0:
                            cv.put(x, y, PAL["yellow"][0])
                        else:
                            cv.put(x, y, PAL["orange"][0] if dy < 1.5 else PAL["wood"][0])
                    elif d_in > 1.0:
                        if dx + dy < -1.2:
                            cv.put(x, y, PAL["yellow"][4])
                        elif dx + dy < 1.0:
                            cv.put(x, y, PAL["yellow"][3])
                        else:
                            cv.put(x, y, PAL["yellow"][2] if dy < 2.2 else PAL["yellow"][1])
                    else:
                        val = dx * 0.45 + dy * 0.55
                        if val < -1.1:
                            cv.put(x, y, PAL["orange"][1])
                        elif val < -0.2:
                            cv.put(x, y, PAL["orange"][2])
                        elif val < 0.9:
                            cv.put(x, y, PAL["orange"][3])
                        elif val < 1.7:
                            cv.put(x, y, PAL["orange"][4])
                        else:
                            cv.put(x, y, PAL["orange"][5])

        gx = int(round(lens_cx - 1.5))
        cv.put(gx, 12, PAL["cream"][6])
        cv.put(gx - 1, 13, PAL["yellow"][5])
        cv.put(gx, 13, PAL["orange"][4])

    # Side hinge lugs
    cv.put(4, 13, PAL["yellow"][0])
    cv.put(4, 14, PAL["yellow"][3])
    cv.put(27, 13, PAL["yellow"][0])
    cv.put(27, 14, PAL["yellow"][2])

    return cv.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-fairy-apple-bobbin-press (32x32)
# ---------------------------------------------------------------------------
def apple_board_bounds(nx, cy, ry):
    cleft_top = 2.4 * math.exp(-((nx / 0.23) ** 2))
    shoulders = 0.85 * math.exp(-(((abs(nx) - 0.55) / 0.34) ** 2))
    y_top = cy - ry * math.sqrt(max(0.0, 1.0 - nx * nx)) + cleft_top - shoulders

    nx_b = min(1.0, abs(nx) * 1.05)
    dimple_bot = 1.05 * math.exp(-((nx / 0.24) ** 2))
    y_bot = cy + (ry * 0.88) * math.sqrt(max(0.0, 1.0 - nx_b * nx_b)) - dimple_bot
    return y_top, y_bot


def build_apple_bobbin_press():
    cv = Canvas(32, 32)
    cx = 15.5

    # 1. Soft opaque contact shadow
    draw_contact_shadow(cv, cx, 28.6, 10.8, 2.2)

    # 2. Bottom red apple-shaped board
    bot_mask = set()
    bot_top_mask = set()
    for y in range(18, 29):
        for x in range(5, 27):
            nx = (x - cx) / 10.3
            if abs(nx) <= 1.0:
                yt, yb = apple_board_bounds(nx, 22.4, 4.5)
                if yt <= y <= yb + 2.8:
                    bot_mask.add((x, y))
                if yt <= y <= yb:
                    bot_top_mask.add((x, y))

    for (x, y) in bot_mask:
        if is_boundary(bot_mask, x, y):
            cv.put(x, y, PAL["maple"][0])
            continue
        nx = (x - cx) / 10.3
        if (x, y) in bot_top_mask:
            cv.put(x, y, PAL["cream"][3] if x < 16 else PAL["cream"][2])
        else:
            if nx < -0.35:
                cv.put(x, y, PAL["red"][3])
            elif nx < 0.25:
                cv.put(x, y, PAL["red"][2] if abs(x - cx) > 1.0 else PAL["maple"][2])
            else:
                cv.put(x, y, PAL["maple"][1])

    # 3. Broad violet blossom sandwiched between boards with petals protruding at front & sides
    petals = [
        (5.8, 19.8, 4.1, 2.3, -0.30, 0.10),
        (25.2, 19.8, 4.1, 2.3, 0.30, -0.25),
        (10.0, 22.3, 4.4, 3.3, -0.22, 0.15),
        (21.0, 22.3, 4.4, 3.3, 0.22, -0.15),
        (15.5, 23.0, 4.5, 3.5, 0.0, 0.05),
    ]

    for pcx, pcy, prx, pry, ang, bias in petals:
        ca, sa = math.cos(ang), math.sin(ang)
        pmask = set()
        for y in range(16, 28):
            for x in range(1, 31):
                dx = x - pcx
                dy = y - pcy
                ux = (dx * ca + dy * sa) / prx
                uy = (-dx * sa + dy * ca) / pry
                if ux * ux + uy * uy <= 1.0:
                    pmask.add((x, y))

        for (x, y) in pmask:
            if is_boundary(pmask, x, y):
                cv.put(x, y, PAL["ink"][0] if y >= pcy else PAL["navy"][0])
                continue
            dx = (x - pcx) / prx
            dy = (y - pcy) / pry
            if y <= 19:
                cv.put(x, y, PAL["rooftile"][1])
            else:
                shade = -dx * 0.35 + dy * 0.55 + bias
                if abs(dx) < 0.22 and dy < 0.25:
                    cv.put(x, y, PAL["rooftile"][1] if y < 22 else PAL["pink"][2])
                elif shade > 0.42:
                    cv.put(x, y, PAL["white"][2] if dx < 0.1 else PAL["navy"][5])
                elif shade > 0.12:
                    cv.put(x, y, PAL["navy"][5])
                elif shade > -0.18:
                    cv.put(x, y, PAL["navy"][4])
                else:
                    cv.put(x, y, PAL["navy"][3])

    cv.put(15, 21, PAL["yellow"][4])
    cv.put(16, 21, PAL["yellow"][3])

    # 4. Top red apple-shaped board (clear 3/4 apple top plane + front edge thickness)
    top_board_mask = set()
    top_plane_mask = set()
    front_lip_y = {}

    for x in range(5, 27):
        nx = (x - cx) / 10.5
        if abs(nx) <= 1.0:
            yt, yb = apple_board_bounds(nx, 13.5, 5.1)
            front_lip_y[x] = yb
            for y in range(7, 23):
                if yt <= y <= yb + 2.9:
                    top_board_mask.add((x, y))
                if yt <= y <= yb:
                    top_plane_mask.add((x, y))

    for (x, y) in top_board_mask:
        if (x, y + 1) not in top_board_mask and cv.get(x, y + 1)[3] == 255:
            cv.put(x, y + 1, PAL["ink"][1])

    for (x, y) in top_board_mask:
        nx = (x - cx) / 10.5
        if is_boundary(top_board_mask, x, y):
            cv.put(x, y, PAL["red"][0] if (x < 16 and y < 16) else PAL["maple"][0])
            continue

        if (x, y) in top_plane_mask:
            lit = -nx * 0.58 - ((y - 13.5) / 5.2) * 0.48
            grain = ((y + (x // 5)) % 3 == 0)
            if lit > 0.42:
                cv.put(x, y, PAL["red"][4] if not grain else PAL["red"][3])
            elif lit > 0.05:
                cv.put(x, y, PAL["red"][3] if not grain else PAL["maple"][4])
            elif lit > -0.30:
                cv.put(x, y, PAL["red"][2] if not grain else PAL["maple"][3])
            else:
                cv.put(x, y, PAL["maple"][2])
        else:
            yb = front_lip_y[x]
            if y >= yb + 1.8:
                cv.put(x, y, PAL["cedar"][5] if nx < 0.0 else PAL["cedar"][3])
            else:
                if nx < -0.35:
                    cv.put(x, y, PAL["red"][3])
                elif nx < 0.25:
                    cv.put(x, y, PAL["red"][2] if abs(x - cx) > 0.9 else PAL["maple"][2])
                else:
                    cv.put(x, y, PAL["maple"][1])

    for x in range(7, 25):
        if x in front_lip_y:
            yl = int(round(front_lip_y[x]))
            if (x, yl) in top_board_mask and not is_boundary(top_board_mask, x, yl):
                cv.put(x, yl, PAL["red"][4] if x < 15 else (PAL["red"][3] if x < 20 else PAL["maple"][3]))

    cv.put(8, 10, PAL["red"][5])
    cv.put(9, 9, PAL["red"][5])
    cv.put(10, 9, PAL["red"][5])
    cv.put(8, 11, PAL["red"][5])

    # Carved green leaf accent at the upper apple stem cleft
    cv.put(12, 9, PAL["foliage"][1])
    cv.put(11, 8, PAL["foliage"][1])
    cv.put(12, 8, PAL["foliage"][4])
    cv.put(13, 8, PAL["foliage"][3])

    # 5. Turned bobbin collar + chunky threaded wooden screw + T-handle rising through top
    for x in range(16, 22):
        for y in range(13, 17):
            if ((x - 16.8) / 4.2) ** 2 + ((y - 14.5) / 2.0) ** 2 <= 1.0:
                cv.put(x, y, PAL["maple"][1])

    collar_mask = set()
    for y in range(11, 17):
        for x in range(11, 21):
            d_top = ((x - cx) / 4.3) ** 2 + ((y - 13.0) / 1.8) ** 2
            d_bot = ((x - cx) / 4.3) ** 2 + ((y - 14.3) / 1.8) ** 2
            if d_top <= 1.0 or d_bot <= 1.0 or (11.3 <= x <= 19.7 and 13.0 <= y <= 14.3):
                collar_mask.add((x, y))

    for (x, y) in collar_mask:
        if is_boundary(collar_mask, x, y):
            cv.put(x, y, PAL["wood"][0])
        elif ((x - cx) / 3.4) ** 2 + ((y - 12.9) / 1.2) ** 2 <= 1.0:
            cv.put(x, y, PAL["cedar"][5] if x < 16 else PAL["cedar"][4])
        else:
            cv.put(x, y, PAL["wood"][4] if x < 15 else (PAL["wood"][3] if x < 18 else PAL["wood"][2]))

    # Helically threaded wooden screw shaft (x=13..18, y=4..13)
    for y in range(4, 14):
        cv.put(13, y, PAL["wood"][0])
        cv.put(18, y, PAL["wood"][0])
        for x in range(14, 18):
            helical = (y * 2 + (x - 14)) % 4
            if helical in (0, 1):
                if x == 14:
                    cv.put(x, y, PAL["cedar"][5])
                elif x == 15:
                    cv.put(x, y, PAL["cedar"][4])
                elif x == 16:
                    cv.put(x, y, PAL["cedar"][3])
                else:
                    cv.put(x, y, PAL["wood"][3])
            else:
                if x == 14:
                    cv.put(x, y, PAL["wood"][3])
                elif x in (15, 16):
                    cv.put(x, y, PAL["wood"][2])
                else:
                    cv.put(x, y, PAL["wood"][1])
    cv.hline(14, 17, 13, PAL["wood"][1])

    # Top crossbar handle with bobbin-turned end knobs (x=7..24, y=1..5)
    cv.hline(9, 22, 2, PAL["wood"][0])
    cv.hline(9, 22, 5, PAL["wood"][0])
    for x in range(9, 23):
        cv.put(x, 3, PAL["cedar"][5] if x < 16 else PAL["cedar"][4])
        cv.put(x, 4, PAL["wood"][4] if x < 16 else PAL["wood"][2])

    for kx0, is_r in ((7, False), (22, True)):
        for y in range(1, 6):
            for x in range(kx0, kx0 + 3):
                if y in (1, 5) or (x == kx0 and not is_r) or (x == kx0 + 2 and is_r):
                    if (y in (1, 5)) and ((x == kx0 and not is_r) or (x == kx0 + 2 and is_r)):
                        continue
                    cv.put(x, y, PAL["wood"][0])
                else:
                    if y == 2:
                        cv.put(x, y, PAL["cedar"][6] if not is_r else PAL["cedar"][4])
                    elif y == 3:
                        cv.put(x, y, PAL["cedar"][4] if not is_r else PAL["cedar"][3])
                    else:
                        cv.put(x, y, PAL["wood"][3] if not is_r else PAL["wood"][2])

    # Central rounded screw head hub (x=13..18, y=1..5)
    for y in range(1, 6):
        for x in range(13, 19):
            if x in (13, 18) and y in (1, 5):
                continue
            if y in (1, 5) or x in (13, 18):
                cv.put(x, y, PAL["wood"][0])
            elif y == 2:
                cv.put(x, y, PAL["cedar"][6] if x <= 15 else PAL["cedar"][5])
            elif y == 3:
                cv.put(x, y, PAL["cedar"][5] if x <= 15 else PAL["cedar"][4])
            else:
                cv.put(x, y, PAL["wood"][4] if x <= 15 else PAL["wood"][3])

    return cv.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-fairy-teacup-cello (32x48)
# ---------------------------------------------------------------------------
def build_teacup_cello():
    random.seed(42)
    cv = Canvas(32, 48)
    cup_cx = 14.0

    # 1. Soft opaque contact shadow
    draw_contact_shadow(cv, 14.5, 45.0, 10.5, 1.9)

    # 2. Cork block base in 3/4 top-down view (y=33..45, x=5..23)
    cork_mask = set()
    cork_top_mask = set()
    for y in range(33, 46):
        for x in range(5, 24):
            dx = abs(x - cup_cx)
            if dx <= 9.2:
                corner = max(0.0, dx - 6.8) * 0.75
                yt = 33.2 + corner
                yf = 38.6 - corner * 0.45
                yb = 44.6 - corner * 0.65
                if yt <= y <= yb:
                    cork_mask.add((x, y))
                if yt <= y <= yf:
                    cork_top_mask.add((x, y))

    for (x, y) in sorted(cork_mask):
        if is_boundary(cork_mask, x, y):
            cv.put(x, y, PAL["wood"][0])
            continue
        speck = random.random()
        if (x, y) in cork_top_mask:
            sd = ((x - cup_cx) / 5.5) ** 2 + ((y - 36.2) / 1.9) ** 2
            if sd <= 1.0:
                cv.put(x, y, PAL["wood"][2] if x >= cup_cx else PAL["cedar"][2])
            else:
                if speck < 0.16:
                    cv.put(x, y, PAL["cedar"][3])
                elif x < 12 or y >= 37:
                    cv.put(x, y, PAL["cedar"][6] if (x < 10 and y == 38) else PAL["cedar"][5])
                else:
                    cv.put(x, y, PAL["straw"][4] if speck < 0.5 else PAL["cedar"][4])
        else:
            if x < 10:
                base_c = PAL["cedar"][4]
                pore_c = PAL["cedar"][2]
            elif x < 18:
                base_c = PAL["cedar"][3]
                pore_c = PAL["wood"][3]
            else:
                base_c = PAL["cedar"][2]
                pore_c = PAL["wood"][2]

            if speck < 0.20:
                cv.put(x, y, pore_c)
            elif speck > 0.88 and x < 17:
                cv.put(x, y, PAL["cedar"][5])
            else:
                cv.put(x, y, base_c)

    for x in range(7, 22):
        if (x, 38) in cork_mask and not is_boundary(cork_mask, x, 38):
            sd = ((x - cup_cx) / 5.5) ** 2 + ((38 - 36.2) / 1.9) ** 2
            if sd > 1.0:
                cv.put(x, 38, PAL["cedar"][6] if x < 15 else PAL["cedar"][4])

    # 3. Ornate porcelain teacup handle on the right side (x=21..29, y=19..32)
    handle_mask = set()
    for y in range(19, 33):
        for x in range(20, 30):
            d_outer = ((x - 23.6) / 5.2) ** 2 + ((y - 25.4) / 6.3) ** 2
            d_inner = ((x - 23.8) / 2.7) ** 2 + ((y - 25.8) / 3.5) ** 2
            if x >= 21 and d_outer <= 1.0 and d_inner > 1.0:
                handle_mask.add((x, y))
    for hx in (23, 24, 25, 26):
        handle_mask.add((hx, 20))
    handle_mask.add((24, 19))
    handle_mask.add((25, 19))

    for (x, y) in handle_mask:
        if is_boundary(handle_mask, x, y):
            cv.put(x, y, PAL["blue"][0])
        else:
            if y <= 21:
                cv.put(x, y, PAL["white"][6] if x in (24, 25) else PAL["blue"][5])
            elif y <= 25:
                cv.put(x, y, PAL["blue"][4] if x <= 26 else PAL["blue"][3])
            elif y <= 29:
                cv.put(x, y, PAL["blue"][3] if x <= 26 else PAL["blue"][2])
            else:
                cv.put(x, y, PAL["blue"][1])

    # 4. Blue teacup foot & rounded porcelain belly (y=18..37, x=4..24)
    foot_mask = set()
    for y in range(34, 38):
        for x in range(9, 20):
            d = ((x - cup_cx) / 5.0) ** 2 + ((y - 35.8) / 1.7) ** 2
            if d <= 1.0:
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        if is_boundary(foot_mask, x, y):
            cv.put(x, y, PAL["blue"][0])
        elif y == 35:
            cv.put(x, y, PAL["blue"][3] if x < 15 else PAL["blue"][2])
        else:
            cv.put(x, y, PAL["coolwhite"][4] if x < 13 else (PAL["coolwhite"][3] if x < 16 else PAL["tile"][4]))

    # Teacup exterior bowl + 3/4 elliptical top mouth
    bowl_mask = set()
    rim_outer = set()
    rim_inner = set()

    for y in range(18, 36):
        t = max(0.0, (y - 21.0) / 14.0)
        rw = 9.8 - 5.1 * (t ** 1.38) if y >= 21 else 9.8
        for x in range(4, 25):
            dx = x - cup_cx
            d_rim_out = (dx / 9.8) ** 2 + ((y - 21.0) / 3.2) ** 2
            d_rim_in = (dx / 8.2) ** 2 + ((y - 21.1) / 2.1) ** 2
            if d_rim_out <= 1.0:
                rim_outer.add((x, y))
                bowl_mask.add((x, y))
                if d_rim_in <= 1.0:
                    rim_inner.add((x, y))
            elif y >= 21:
                y_bottom_curve = 33.8 + 1.6 * math.sqrt(max(0.0, 1.0 - min(1.0, (dx / 4.8) ** 2)))
                if abs(dx) <= rw and y <= y_bottom_curve:
                    bowl_mask.add((x, y))

    for (x, y) in bowl_mask:
        dx = x - cup_cx
        if is_boundary(bowl_mask, x, y):
            cv.put(x, y, PAL["blue"][0])
            continue

        if (x, y) in rim_outer:
            if (x, y) in rim_inner:
                if dx < -3.0:
                    cv.put(x, y, PAL["tile"][2])
                elif dx < 1.5:
                    cv.put(x, y, PAL["tile"][3])
                elif dx < 5.0:
                    cv.put(x, y, PAL["tile"][5])
                else:
                    cv.put(x, y, PAL["coolwhite"][3])
            else:
                if y >= 22 and dx < 2.0:
                    cv.put(x, y, PAL["white"][6])
                elif dx < 4.5:
                    cv.put(x, y, PAL["coolwhite"][4])
                else:
                    cv.put(x, y, PAL["coolwhite"][2])
        else:
            t = max(0.0, (y - 21.0) / 14.0)
            rw = max(4.5, 9.8 - 5.1 * (t ** 1.38))
            nx = dx / rw
            ny = (y - 26.5) / 8.5

            band_y = 23.6 + 1.9 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
            is_motif = (abs(y - band_y) <= 0.58) and ((x % 2) == 0)

            lit = -nx * 0.68 - ny * 0.38
            if is_motif:
                cv.put(x, y, PAL["white"][6] if nx < 0.0 else (PAL["coolwhite"][3] if nx < 0.55 else PAL["blue"][4]))
            elif lit > 0.52:
                cv.put(x, y, PAL["blue"][5])
            elif lit > 0.18:
                cv.put(x, y, PAL["blue"][4])
            elif lit > -0.18:
                cv.put(x, y, PAL["blue"][3])
            elif lit > -0.52:
                cv.put(x, y, PAL["blue"][2])
            else:
                cv.put(x, y, PAL["blue"][1])

    cv.put(7, 25, PAL["white"][6])
    cv.put(7, 26, PAL["white"][6])
    cv.put(8, 27, PAL["blue"][5])
    cv.put(8, 28, PAL["blue"][5])

    # Inner wooden neck-block brace anchored inside the center of the teacup mouth
    for y in range(19, 23):
        for x in range(11, 18):
            if (x, y) in rim_inner:
                cv.put(x, y, PAL["wood"][1] if x >= 15 else PAL["wood"][2])

    # 5. Rustic twig scroll, tuning pegs & broad twig fingerboard (x=11..17, y=1..27)
    for py in (6, 8):
        cv.put(8, py, PAL["wood"][0])
        cv.put(9, py - 1, PAL["wood"][0])
        cv.put(9, py, PAL["cedar"][5])
        cv.put(10, py, PAL["cedar"][4])
        cv.put(9, py + 1, PAL["wood"][0])
    for py in (5, 7):
        cv.put(20, py, PAL["wood"][0])
        cv.put(19, py - 1, PAL["wood"][0])
        cv.put(19, py, PAL["cedar"][4])
        cv.put(18, py, PAL["wood"][4])
        cv.put(19, py + 1, PAL["wood"][0])

    for y in range(2, 10):
        cv.put(11, y, PAL["darkwood"][0])
        cv.put(17, y, PAL["darkwood"][0])
        for x in range(12, 17):
            if y <= 3:
                cv.put(x, y, PAL["wood"][6] if x <= 14 else PAL["wood"][4])
            elif y == 4:
                cv.put(x, y, PAL["wood"][4] if x in (12, 16) else PAL["darkwood"][1])
            elif y <= 8:
                if x == 12:
                    cv.put(x, y, PAL["wood"][5])
                elif x == 16:
                    cv.put(x, y, PAL["wood"][3])
                else:
                    cv.put(x, y, PAL["darkwood"][1])

    cv.put(12, 1, PAL["darkwood"][0])
    cv.put(13, 1, PAL["darkwood"][0])
    cv.put(16, 1, PAL["darkwood"][0])
    cv.put(17, 1, PAL["darkwood"][0])
    cv.put(12, 2, PAL["wood"][6])
    cv.put(13, 2, PAL["cedar"][5])
    cv.put(14, 2, PAL["darkwood"][0])
    cv.put(15, 2, PAL["darkwood"][0])
    cv.put(16, 2, PAL["wood"][5])

    cv.put(11, 9, PAL["darkwood"][0])
    cv.hline(12, 16, 9, PAL["cream"][4])
    cv.put(12, 9, PAL["cream"][5])
    cv.put(17, 9, PAL["darkwood"][0])

    for y in range(10, 28):
        cv.put(11, y, PAL["darkwood"][0])
        cv.put(17, y, PAL["darkwood"][0])
        if y >= 19 and (18, y) in bowl_mask and not is_boundary(bowl_mask, 18, y):
            cv.put(18, y, PAL["blue"][1] if y >= 23 else PAL["tile"][2])

        if y == 27:
            cv.hline(11, 17, 27, PAL["darkwood"][0])
            continue

        for x in range(12, 17):
            if x == 12:
                cv.put(x, y, PAL["wood"][4] if (y % 4 != 0) else PAL["wood"][5])
            elif x in (13, 14):
                cv.put(x, y, PAL["darkwood"][3] if ((x + y) % 5 != 0) else PAL["darkwood"][4])
            else:
                cv.put(x, y, PAL["darkwood"][2] if (y % 4 != 0) else PAL["darkwood"][3])

    cv.put(10, 15, PAL["darkwood"][0])
    cv.put(10, 16, PAL["darkwood"][0])
    cv.put(11, 15, PAL["wood"][5])
    cv.put(11, 16, PAL["wood"][3])
    cv.hline(12, 17, 28, PAL["blue"][1])

    # 6. Carved wooden bridge, darkwood tailpiece & 3 separated upright-bass strings
    cv.hline(11, 17, 30, PAL["cedar"][5])
    cv.put(11, 30, PAL["wood"][0])
    cv.put(12, 30, PAL["cedar"][6])
    cv.put(17, 30, PAL["wood"][0])
    cv.put(12, 31, PAL["wood"][1])
    cv.put(16, 31, PAL["wood"][1])
    cv.put(13, 31, PAL["blue"][1])
    cv.put(15, 31, PAL["blue"][1])

    for y in range(33, 37):
        cv.put(12, y, PAL["darkwood"][0])
        cv.put(16, y, PAL["darkwood"][0])
        if y in (33, 36):
            cv.hline(13, 15, y, PAL["darkwood"][0] if y == 36 else PAL["wood"][4])
        else:
            cv.put(13, y, PAL["darkwood"][4])
            cv.put(14, y, PAL["darkwood"][3])
            cv.put(15, y, PAL["darkwood"][2])

    string_specs = [
        (12, 13, PAL["cream"][5], PAL["cream"][6]),
        (14, 14, PAL["cream"][4], PAL["cream"][5]),
        (16, 15, PAL["coolwhite"][3], PAL["coolwhite"][4]),
    ]
    for sx, tx, s_col, hi_col in string_specs:
        for y in range(6, 9):
            cv.put(sx, y, s_col)
        cv.put(sx, 9, hi_col)
        for y in range(10, 27):
            cv.put(sx, y, hi_col if (y % 6 == 0) else s_col)
        # Across the uncovered blue teacup belly to the bridge
        cv.put(sx, 28, s_col)
        cv.put(sx, 29, s_col)
        cv.put(sx, 30, hi_col)
        cv.put(sx, 31, s_col)
        cv.put(tx, 32, s_col)
        cv.put(tx, 33, hi_col)

    return cv.img


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has zero opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-maple-seed-spectacle-stand", (32, 32), build_spectacle_stand()),
        ("fa-fairy-apple-bobbin-press", (32, 32), build_apple_bobbin_press()),
        ("fa-fairy-teacup-cello", (32, 48), build_teacup_cello()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()