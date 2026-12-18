import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


class Layer:
    """Sparse pixel buffer for a single material component with clean 1px ramp-0 outlining."""

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = {}

    def set(self, x, y, color):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            if color is None:
                self.px.pop((x, y), None)
            else:
                self.px[(x, y)] = color

    def get(self, x, y):
        return self.px.get((int(x), int(y)))

    def has(self, x, y):
        return (int(x), int(y)) in self.px

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.set(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.set(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            for x in range(int(x1), int(x2) + 1):
                self.set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, color, thickness=1):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thickness <= 1:
                self.set(x0, y0, color)
            else:
                r = thickness // 2
                for oy in range(-r, r + 1):
                    for ox in range(-r, r + 1):
                        if ox * ox + oy * oy <= r * r + 1:
                            self.set(x0 + ox, y0 + oy, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def polygon(self, pts, color):
        tmp = Image.new("L", (self.w, self.h), 0)
        draw = ImageDraw.Draw(tmp)
        draw.polygon([(int(x), int(y)) for x, y in pts], fill=255)
        data = tmp.load()
        for y in range(self.h):
            for x in range(self.w):
                if data[x, y] > 127:
                    self.set(x, y, color)

    def outline_border(self, outline_color):
        border = []
        for (x, y) in list(self.px.keys()):
            if (
                (x - 1, y) not in self.px
                or (x + 1, y) not in self.px
                or (x, y - 1) not in self.px
                or (x, y + 1) not in self.px
            ):
                border.append((x, y))
        for pt in border:
            self.px[pt] = outline_color

    def blit_to(self, img):
        pix = img.load()
        for (x, y), col in self.px.items():
            pix[x, y] = col


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_w
                y = idx // expected_w
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_pocket_cloud_satchel():
    """32x32: Plum leather bag standing open on a flat base, 3 connected white cloud lobes
    bulging over its brass jaws and curling against the front buckle."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    pink = PAL["pink"]
    rooftile = PAL["rooftile"]
    aka = PAL["aka"]
    yellow = PAL["yellow"]
    white = PAL["white"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque ground contact shadow under flat base
    shadow = Layer(w, h)
    shadow.ellipse(15.5, 28.6, 11.8, 2.0, pavement[0])
    shadow.ellipse(15.5, 28.4, 9.6, 1.4, ink[0])
    shadow.blit_to(img)

    # 2. Plum leather satchel body standing on flat base (3/4 top-down)
    bag = Layer(w, h)
    # Upper collar & open mouth walls
    bag.polygon([(6, 11), (25, 11), (27, 16), (4, 16)], pink[1])
    # Main standing leather body with wide flat bottom
    bag.rect(4, 16, 27, 26, pink[1])
    bag.hline(5, 26, 27, pink[1])
    bag.hline(6, 25, 28, pink[0])

    # Shade plum leather: top-left lit gusset & front belly, right/bottom shadow
    for (x, y) in list(bag.px.keys()):
        if x <= 7 and 16 <= y <= 26:
            # Left 3D side gusset panel (facing top-left light)
            if y <= 20:
                bag.set(x, y, pink[3] if x <= 6 else pink[2])
            elif y <= 24:
                bag.set(x, y, pink[2])
            else:
                bag.set(x, y, pink[1])
        elif x >= 24 and 16 <= y <= 26:
            # Right 3D side gusset panel (facing away from light)
            bag.set(x, y, pink[0] if x >= 25 or y >= 23 else rooftile[1])
        else:
            # Front leather face
            val = (x - 8) * 0.65 + (y - 16) * 0.9
            if val < 4.8:
                bag.set(x, y, pink[2])
            elif val < 9.8:
                bag.set(x, y, pink[1])
            elif val < 13.5:
                bag.set(x, y, rooftile[1])
            else:
                bag.set(x, y, pink[0])

    # Top-left leather specular highlight & vertical gusset seams
    bag.rect(9, 18, 11, 19, pink[3])
    bag.set(9, 18, pink[4])
    for sy in range(17, 27):
        bag.set(8, sy, pink[0] if sy % 2 == 0 else pink[2])
        bag.set(23, sy, aka[0] if sy % 2 == 0 else rooftile[1])

    # Flat base leather piping ridge at y=26
    for bx in range(6, 26):
        if bx < 13:
            bag.set(bx, 26, pink[2])
        elif bx < 20:
            bag.set(bx, 26, pink[1])
        else:
            bag.set(bx, 26, rooftile[1])

    # Vertical central buckle strap on front face
    for sy in range(18, 28):
        bag.set(14, sy, pink[0])
        bag.set(15, sy, pink[2] if sy < 23 else pink[1])
        bag.set(16, sy, pink[1] if sy < 24 else rooftile[1])
        bag.set(17, sy, pink[1] if sy < 22 else rooftile[1])
        bag.set(18, sy, aka[0])

    # Outline plum leather with darkest plum ramp shade pink[0] (and deep base crease aka[0])
    bag.outline_border(pink[0])
    bag.hline(6, 25, 28, aka[0])
    bag.set(5, 27, aka[0])
    bag.set(26, 27, aka[0])

    # Dark interior pocket mouth visible inside open jaws
    bag.polygon([(7, 11), (24, 11), (25, 15), (6, 15)], ink[0])
    bag.hline(8, 23, 14, ink[1])
    # Cast shadow under front brass jaw
    bag.hline(5, 26, 18, aka[0])
    bag.blit_to(img)

    # 3. Open hinged brass jaws on top plane + side hinge D-rings + front buckle
    brass = Layer(w, h)
    # Open top-plane hexagonal brass frame
    # Left jaw arm
    brass.polygon([(6, 10), (8, 10), (6, 16), (4, 15)], yellow[2])
    # Right jaw arm
    brass.polygon([(23, 10), (25, 10), (27, 15), (25, 16)], yellow[2])
    # Back jaw bar (peeking at corners behind clouds)
    brass.rect(7, 9, 24, 10, yellow[2])
    # Front horizontal jaw bar
    brass.rect(4, 15, 27, 17, yellow[2])
    # Side brass hinge tabs
    brass.rect(2, 14, 4, 16, yellow[2])
    brass.rect(27, 14, 29, 16, yellow[2])

    brass.outline_border(yellow[0])

    # Interior shading & specular highlights on brass jaws
    for bx in range(5, 27):
        if bx < 15:
            brass.set(bx, 15, yellow[4] if bx > 6 else yellow[5])
            brass.set(bx, 16, yellow[3])
        else:
            brass.set(bx, 15, yellow[3])
            brass.set(bx, 16, yellow[2] if bx < 22 else yellow[1])
    # Left & right angled jaw top bevels + hinge rivets
    for by in range(11, 15):
        brass.set(6 if by < 13 else 5, by, yellow[4])
        brass.set(25 if by < 13 else 26, by, yellow[2])
    brass.set(3, 15, yellow[4])
    brass.set(28, 15, yellow[2])
    brass.set(5, 15, yellow[5])

    # Front brass buckle (x=13..19, y=20..25)
    buckle = Layer(w, h)
    buckle.rect(14, 20, 18, 25, yellow[2])
    buckle.rect(13, 21, 19, 24, yellow[2])
    buckle.outline_border(yellow[0])
    # Top & left lit brass buckle frame
    buckle.hline(14, 18, 21, yellow[4])
    buckle.set(14, 21, yellow[5])
    buckle.vline(14, 22, 23, yellow[4])
    # Right & bottom shaded brass buckle frame
    buckle.vline(18, 22, 23, yellow[2])
    buckle.hline(14, 18, 24, yellow[3])
    buckle.set(18, 24, yellow[1])
    # Inner buckle window + center brass buckle prong
    buckle.rect(15, 22, 17, 23, aka[0])
    buckle.vline(16, 22, 23, yellow[5])

    brass.blit_to(img)
    buckle.blit_to(img)

    # 4. Cast shadow from bulging front cloud curl onto leather & jaw
    img_px = img.load()
    for sx, sy in [(10, 18), (9, 19), (9, 20), (9, 21), (10, 22), (11, 23), (12, 23)]:
        img_px[sx, sy] = aka[0]
    img_px[16, 16] = yellow[0]
    img_px[13, 22] = yellow[0]
    img_px[13, 23] = yellow[0]

    # 5. Three connected white cloud lobes bulging over jaws + front curl against buckle
    cloud = Layer(w, h)
    # Lobe 1: Left puff
    cloud.ellipse(10.0, 9.5, 4.3, 4.1, white[4])
    # Lobe 2: Center tall puff
    cloud.ellipse(15.8, 7.0, 5.0, 4.8, white[4])
    # Lobe 3: Right puff
    cloud.ellipse(21.4, 9.8, 4.1, 3.9, white[4])
    # Connected inner cloud belly inside open jaws (leaving dark mouth corners at x=7,24)
    cloud.ellipse(15.8, 12.2, 7.2, 2.8, white[4])

    # Curling front cloud lobe spilling over front brass jaw and hooking right against buckle
    cloud.ellipse(12.6, 15.6, 3.3, 2.7, white[4])
    cloud.ellipse(11.3, 18.8, 2.6, 2.5, white[4])
    cloud.ellipse(12.2, 20.8, 2.0, 1.7, white[4])
    cloud.set(13, 21, white[4])
    cloud.set(14, 21, white[4])

    # Volume shading across the 3 cloud lobes + curl (top-left light)
    for (x, y) in list(cloud.px.keys()):
        # Base directional shading
        if y <= 5:
            cloud.set(x, y, white[6] if x <= 16 else white[5])
        elif y <= 8:
            cloud.set(x, y, white[5] if x <= 19 else white[4])
        elif y <= 11:
            cloud.set(x, y, white[4] if x <= 20 else white[3])
        elif y <= 14:
            cloud.set(x, y, white[3] if x <= 18 else white[2])
        else:
            cloud.set(x, y, white[3])

    # Individual spherical top-left highlights on each of the 3 lobes
    # Left lobe highlight
    cloud.ellipse(9.2, 8.0, 2.3, 2.0, white[5])
    cloud.rect(8, 7, 9, 8, white[6])
    # Center lobe highlight
    cloud.ellipse(14.6, 5.6, 3.0, 2.4, white[5])
    cloud.rect(13, 4, 15, 5, white[6])
    cloud.set(12, 5, white[6])
    # Right lobe highlight
    cloud.ellipse(20.6, 8.4, 2.1, 1.8, white[5])
    cloud.rect(20, 7, 21, 8, white[6])

    # Crisp internal overlap creases separating the 3 connected lobes
    for cx, cy in [(11, 6), (11, 7), (12, 8), (12, 9), (13, 10)]:
        cloud.set(cx, cy, white[2])
    cloud.set(12, 9, white[1])
    for cx, cy in [(20, 7), (19, 8), (19, 9), (18, 10), (18, 11)]:
        cloud.set(cx, cy, white[2])
    cloud.set(19, 9, white[1])

    # Highlight & inner spiral crease on the front curl hugging the buckle
    cloud.rect(10, 15, 12, 17, white[5])
    cloud.set(11, 15, white[6])
    cloud.set(10, 18, white[5])
    cloud.set(11, 19, white[5])
    cloud.set(12, 20, white[4])
    # Inner curl tuck crease
    cloud.set(13, 18, white[2])
    cloud.set(12, 19, white[1])
    cloud.set(13, 19, white[1])
    cloud.set(13, 20, white[2])

    # Material outline in white[0]
    cloud.outline_border(white[0])
    # Keep hooked tip touching right up against buckle crisp and readable
    cloud.set(12, 20, white[4])
    cloud.set(13, 21, white[1])

    cloud.blit_to(img)
    return img


def draw_wizards_candle_chair():
    """32x48: A thick ivory candle forms the back of a plum wooden chair,
    with a small flame on its scooped top and broad wax folds running down to the seat."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    pink = PAL["pink"]
    rooftile = PAL["rooftile"]
    aka = PAL["aka"]
    cream = PAL["cream"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under all 4 chair legs
    shadow = Layer(w, h)
    shadow.ellipse(15.5, 43.0, 12.2, 2.8, pavement[0])
    shadow.ellipse(6.0, 44.2, 3.2, 1.5, ink[0])
    shadow.ellipse(25.0, 44.2, 3.2, 1.5, ink[0])
    shadow.ellipse(8.0, 41.0, 2.5, 1.2, ink[0])
    shadow.ellipse(23.0, 41.0, 2.5, 1.2, ink[0])
    shadow.blit_to(img)

    # 2. Plum wooden chair frame (rear legs, stretchers, backrest side brackets, broad 3/4 seat, front legs)
    chair = Layer(w, h)

    # Recessed rear legs & side stretcher bars
    chair.rect(7, 35, 9, 41, pink[0])
    chair.rect(22, 35, 24, 41, pink[0])
    chair.rect(6, 39, 9, 40, rooftile[1])
    chair.rect(22, 39, 25, 40, pink[0])

    # Low carved plum-wood backrest side posts cradling the thick candle
    chair.rect(5, 18, 7, 27, pink[1])
    chair.rect(24, 18, 26, 27, rooftile[1])
    chair.set(6, 17, pink[2])
    chair.set(25, 17, pink[1])

    # Broad 3/4 top-down seat plane (y=26..34, widening toward front) + front apron (y=35..37)
    chair.polygon([(5, 26), (26, 26), (28, 34), (3, 34)], pink[2])
    chair.rect(3, 34, 28, 36, pink[1])
    chair.hline(7, 24, 37, pink[0])

    # Front left & front right sturdy wooden legs
    chair.rect(4, 36, 7, 44, pink[1])
    chair.rect(24, 36, 27, 44, rooftile[1])

    # Outline plum wood cleanly with darkest plum shade aka[0]
    chair.outline_border(aka[0])

    # Detailed wood shading & plank grain on the broad seat top plane
    for y in range(27, 34):
        half_span = 10 + int((y - 26) * 2.0 / 8.0)
        x_left = 15 - half_span
        x_right = 16 + half_span
        for x in range(x_left, x_right + 1):
            if chair.get(x, y) == aka[0]:
                continue
            # Top-left light across flat plum wood seat
            if x + (y - 27) * 0.5 < 18:
                col = pink[2]
            elif x < 23:
                col = pink[1]
            else:
                col = rooftile[1]
            # Subtle shadow cast on rear of seat directly in front of candle wax folds
            if y <= 30 and 7 <= x <= 24:
                col = rooftile[1] if x < 18 else pink[0]
            chair.set(x, y, col)

    # Wood plank grooves & top-left highlights on seat
    chair.hline(5, 26, 30, rooftile[1])
    chair.hline(5, 16, 31, pink[3])
    chair.hline(4, 27, 32, rooftile[1])
    # Crisp front bevel lip separating seat top plane from vertical front apron
    for x in range(4, 28):
        if x < 15:
            chair.set(x, 34, pink[3])
        elif x < 23:
            chair.set(x, 34, pink[2])
        else:
            chair.set(x, 34, pink[1])
        # Front vertical apron face (y=35..36)
        chair.set(x, 35, pink[1] if x < 16 else rooftile[1])
        chair.set(x, 36, rooftile[1] if x < 14 else pink[0])

    # Shade side cradle posts & front legs with vertical wood grain
    chair.vline(6, 18, 25, pink[2])
    chair.set(6, 18, pink[3])
    chair.vline(25, 18, 25, pink[1])

    # Front-left leg shading
    chair.vline(5, 37, 43, pink[2])
    chair.set(5, 37, pink[3])
    chair.vline(6, 37, 43, pink[1])
    chair.hline(5, 6, 42, pink[2])

    # Front-right leg shading
    chair.vline(25, 37, 43, pink[1])
    chair.vline(26, 37, 43, rooftile[1])
    chair.hline(25, 26, 42, pink[1])

    chair.blit_to(img)

    # 3. Thick ivory candle backrest with scooped top & broad wax folds running down to the seat
    candle = Layer(w, h)
    # Main thick pillar body (x=6..25, width 20px)
    candle.rect(6, 12, 25, 27, cream[4])
    # Scooped elliptical top plane (y=8..16)
    candle.ellipse(15.5, 12.2, 9.6, 3.8, cream[4])

    # Broad sculpted wax folds pooling onto the plum wooden seat (y=26..30)
    # Left broad fold lobe
    candle.ellipse(9.2, 26.8, 3.2, 2.6, cream[4])
    # Center broad cascading fold lobe (widest, draping furthest onto seat)
    candle.ellipse(15.2, 27.6, 4.4, 2.8, cream[4])
    # Right broad fold lobe
    candle.ellipse(21.8, 26.8, 3.3, 2.6, cream[4])

    # Cylindrical base shading across the ivory pillar (top-left light)
    for (x, y) in list(candle.px.keys()):
        if x <= 9:
            candle.set(x, y, cream[5])
        elif x <= 15:
            candle.set(x, y, cream[5] if y < 20 else cream[4])
        elif x <= 20:
            candle.set(x, y, cream[4] if y < 18 else cream[3])
        else:
            candle.set(x, y, cream[2] if x >= 23 else cream[3])

    # Carve & shade the concave scooped top basin (y=9..15, x=8..23)
    for y in range(9, 16):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.8
            dy = (y - 12.3) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Concave basin: inner back-left wall shaded, center glowing from flame
                dist_wick = math.hypot(x - 15.5, (y - 12.2) * 1.5)
                if dist_wick < 2.2:
                    candle.set(x, y, yellow[5])
                elif dist_wick < 3.6:
                    candle.set(x, y, cream[6])
                elif x < 14 and y <= 12:
                    candle.set(x, y, cream[2] if y == 10 else cream[3])
                else:
                    candle.set(x, y, cream[5] if x > 15 else cream[4])

    # Bright ivory outer rim around the scooped top (slightly dipped in front center)
    for x in range(8, 24):
        # Back top rim highlight
        if 9 <= x <= 22 and candle.has(x, 9):
            candle.set(x, 9, cream[6] if x < 17 else cream[5])
    # Front scooped rim lip (y=14..16)
    for x in range(7, 25):
        ry = 15 if 11 <= x <= 20 else 14
        if 13 <= x <= 18:
            ry = 16
        candle.set(x, ry - 1, cream[6] if x < 18 else cream[5])
        candle.set(x, ry, cream[5] if x < 18 else cream[4])

    # Sculpt broad cascading wax folds running down from rim to seat
    # Fold 1 (Left broad fold, x=7..12): upper wave crest at y=20..21, lower pooling fold at y=27..29
    for fx, fy in [(7, 20), (8, 21), (9, 21), (10, 21), (11, 20)]:
        candle.set(fx, fy, cream[2])
        candle.set(fx, fy - 1, cream[6])
        candle.set(fx, fy + 1, cream[5])
    # Vertical fold valley between left fold and center fold (x=11..12, y=16..28)
    for fy in range(16, 29):
        vx = 11 if fy < 22 else 12
        candle.set(vx, fy, cream[2] if fy < 24 else cream[1])
        candle.set(vx + 1, fy, cream[5])
    # Left seat pool highlight
    candle.rect(8, 25, 10, 27, cream[5])
    candle.set(8, 26, cream[6])

    # Fold 2 (Center broad fold, x=12..19): prominent layered molten drape running down to seat
    for fx, fy in [(12, 21), (13, 22), (14, 23), (15, 23), (16, 22), (17, 21)]:
        candle.set(fx, fy, cream[1])
        candle.set(fx, fy - 1, cream[5] if fx < 16 else cream[4])
        candle.set(fx, fy - 2, cream[6] if fx < 15 else cream[5])
        candle.set(fx, fy + 1, cream[5] if fx < 16 else cream[4])
    # Lower broad center wax apron pooling onto the wooden seat (y=24..29)
    candle.rect(13, 25, 16, 28, cream[5])
    candle.rect(13, 26, 15, 27, cream[6])

    # Vertical fold valley between center fold and right fold (x=18..19, y=16..28)
    for fy in range(16, 29):
        vx = 18 if fy < 21 else 19
        candle.set(vx, fy, cream[1] if fy > 20 else cream[2])
        candle.set(vx + 1, fy, cream[4])

    # Fold 3 (Right broad fold, x=19..24): heavy shaded drape running down to right seat
    for fx, fy in [(20, 19), (21, 20), (22, 20), (23, 19)]:
        candle.set(fx, fy, cream[1])
        candle.set(fx, fy - 1, cream[4])
        candle.set(fx, fy + 1, cream[4] if fx < 22 else cream[3])
    candle.rect(20, 25, 22, 27, cream[4])

    # Outline ivory candle in darkest cream ramp shade cream[0]
    candle.outline_border(cream[0])

    # Burnt candle wick in center of scooped wax pool
    candle.set(15, 12, wood[0])
    candle.set(15, 11, wood[0])
    candle.set(16, 12, wood[1])

    candle.blit_to(img)

    # 4. Small glowing flame on the scooped top (y=2..10, x=13..18)
    flame = Layer(w, h)
    flame_pts = [
        (15, 2),
        (14, 3), (15, 3), (16, 3),
        (14, 4), (15, 4), (16, 4), (17, 4),
        (13, 5), (14, 5), (15, 5), (16, 5), (17, 5),
        (13, 6), (14, 6), (15, 6), (16, 6), (17, 6), (18, 6),
        (13, 7), (14, 7), (15, 7), (16, 7), (17, 7), (18, 7),
        (13, 8), (14, 8), (15, 8), (16, 8), (17, 8), (18, 8),
        (14, 9), (15, 9), (16, 9), (17, 9),
        (15, 10), (16, 10),
    ]
    for fx, fy in flame_pts:
        flame.set(fx, fy, orange[3])
    flame.outline_border(orange[0])

    # Inner luminous flame layers
    for fx, fy in [(15, 4), (14, 5), (15, 5), (16, 5), (14, 6), (17, 6), (14, 7), (17, 7), (14, 8), (17, 8)]:
        flame.set(fx, fy, orange[4])
    for fx, fy in [(15, 5), (15, 6), (16, 6), (15, 7), (16, 7), (15, 8), (16, 8), (15, 9), (16, 9)]:
        flame.set(fx, fy, yellow[4])
    for fx, fy in [(15, 6), (15, 7), (16, 7), (15, 8), (16, 8), (15, 9)]:
        flame.set(fx, fy, yellow[5])
    flame.set(15, 8, cream[6])
    flame.set(15, 9, cream[6])

    flame.blit_to(img)
    return img


def draw_giant_self_writing_slate():
    """32x48: A freestanding oval slate has an oversized white chalk stub gripped
    by a jointed brass arm, with a single sweeping white spiral on its black front."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wood = PAL["wood"]
    kuro = PAL["kuro"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under freestanding trestle base
    shadow = Layer(w, h)
    shadow.ellipse(13.8, 44.0, 12.2, 2.4, pavement[0])
    shadow.ellipse(6.2, 44.5, 4.0, 1.4, ink[0])
    shadow.ellipse(21.2, 44.5, 4.0, 1.4, ink[0])
    shadow.rect(9, 43, 18, 44, ink[0])
    shadow.blit_to(img)

    # 2. Freestanding wooden pedestal & thick 3/4 top-down oval frame
    frame = Layer(w, h)

    # Rear trestle heel stabilizers
    frame.rect(2, 35, 5, 38, wood[2])
    frame.rect(22, 35, 25, 38, wood[1])

    # Horizontal pedestal cradle shelf (top plane y=33..36, front face y=37..38)
    frame.polygon([(4, 33), (23, 33), (24, 36), (3, 36)], wood[5])
    frame.rect(3, 36, 24, 38, wood[3])

    # Lower horizontal stretcher crossbeam
    frame.rect(8, 39, 19, 41, wood[2])

    # Projecting freestanding trestle feet (top plane y=37..41, front toe block y=42..44)
    frame.polygon([(4, 37), (9, 37), (9, 44), (3, 44), (3, 41)], wood[4])
    frame.polygon([(18, 37), (23, 37), (24, 41), (24, 44), (18, 44)], wood[3])

    # Thick 3/4 top-down oval wooden frame:
    # Back/top thickness arch shifted up by 3.5px to expose broad top plane (y=2..8)
    frame.ellipse(13.5, 17.2, 10.8, 15.0, wood[5])
    # Front oval bezel face (y=5..35)
    frame.ellipse(13.5, 20.2, 10.8, 14.8, wood[3])

    frame.outline_border(wood[0])

    # Shade the broad curved top thickness arch of the oval frame (y=3..9)
    for y in range(3, 12):
        for x in range(3, 24):
            if not frame.has(x, y) or frame.get(x, y) == wood[0]:
                continue
            # Check if above the front bezel ridge
            dx_f = (x - 13.5) / 10.2
            dy_f = (y - 20.4) / 14.2
            in_front_bezel = (dx_f * dx_f + dy_f * dy_f) <= 1.0
            if not in_front_bezel:
                # Upward-facing top arch surface of thick oval frame
                if x < 14:
                    frame.set(x, y, wood[6] if y <= 5 else wood[5])
                elif x < 19:
                    frame.set(x, y, wood[5])
                else:
                    frame.set(x, y, wood[4])
            elif abs(dx_f * dx_f + dy_f * dy_f - 1.0) < 0.16 and y <= 10:
                # Front-top bezel ridge highlight separating top plane from front face
                frame.set(x, y, wood[6] if x < 16 else wood[5])

    # Shade front oval wooden bezel (y=7..34)
    for y in range(7, 35):
        for x in range(3, 25):
            if not frame.has(x, y) or frame.get(x, y) == wood[0]:
                continue
            dx_f = (x - 13.5) / 10.2
            dy_f = (y - 20.4) / 14.2
            if dx_f * dx_f + dy_f * dy_f <= 0.92:
                val = (x - 4) * 0.5 + (y - 7) * 0.45
                if val < 6.0:
                    frame.set(x, y, wood[4])
                elif val < 12.0:
                    frame.set(x, y, wood[3])
                elif val < 17.0:
                    frame.set(x, y, wood[2])
                else:
                    frame.set(x, y, wood[1])

    # Shade pedestal shelf top plane (y=33..36) & front edge (y=37..38)
    for x in range(4, 24):
        if frame.get(x, 35) != wood[0]:
            frame.set(x, 34, wood[5] if x < 15 else wood[4])
            frame.set(x, 35, wood[6] if x < 14 else wood[5])
        if frame.get(x, 36) != wood[0]:
            frame.set(x, 36, wood[6] if x < 12 else (wood[5] if x < 19 else wood[4]))
        if frame.get(x, 37) != wood[0]:
            frame.set(x, 37, wood[3] if x < 15 else wood[2])

    # Shade projecting trestle feet (clear top planes y=38..41 above front toe blocks y=42..43)
    for y in range(38, 42):
        for x in range(4, 9):
            if frame.get(x, y) != wood[0]:
                frame.set(x, y, wood[6] if (x <= 5 and y <= 40) else wood[5])
        for x in range(19, 24):
            if frame.get(x, y) != wood[0]:
                frame.set(x, y, wood[5] if x <= 20 else wood[4])
    # Front vertical toe faces & outlines of trestle feet
    frame.hline(4, 8, 41, wood[6])
    frame.rect(4, 42, 8, 43, wood[3])
    frame.vline(8, 42, 43, wood[2])
    frame.hline(3, 9, 44, wood[0])
    frame.vline(9, 38, 44, wood[0])

    frame.hline(19, 23, 41, wood[5])
    frame.rect(19, 42, 23, 43, wood[2])
    frame.vline(23, 42, 43, wood[1])
    frame.hline(18, 24, 44, wood[0])
    frame.vline(18, 38, 44, wood[0])

    # Crossbeam shading
    frame.hline(10, 17, 39, wood[0])
    frame.hline(10, 17, 40, wood[3])
    frame.hline(10, 17, 41, wood[1])
    frame.hline(10, 17, 42, wood[0])

    frame.blit_to(img)

    # 3. Black oval slate board set inside the wooden frame (x=6..21, y=8..33)
    slate = Layer(w, h)
    slate.ellipse(13.5, 20.5, 7.9, 12.3, kuro[1])
    for (x, y) in list(slate.px.keys()):
        # Recessed shadow along top & left under wooden bezel overhang
        if not slate.has(x, y - 1) or not slate.has(x - 1, y):
            slate.set(x, y, kuro[0])
        # Subtle top-left slate sheen
        elif x + y < 23:
            slate.set(x, y, kuro[2])
        # Deep slate shadow toward bottom-right
        elif x + y > 43:
            slate.set(x, y, kuro[0])

    # Tiny matte slate / chalk-dust texture accents in upper-left
    slate.set(9, 11, kuro[3])
    slate.set(10, 10, kuro[3])
    slate.set(8, 13, kuro[2])
    slate.blit_to(img)

    # 4. Single sweeping white spiral on the black front (center (14,20) -> tip (19,24))
    spiral_path = [
        (14, 20), (14, 19), (13, 18), (12, 18), (11, 19), (11, 20), (11, 21), (11, 22),
        (12, 23), (13, 24), (14, 24), (15, 24), (16, 23), (17, 22), (17, 21), (17, 20),
        (17, 19), (17, 18), (17, 17), (16, 16), (16, 15), (15, 14), (14, 13), (13, 13),
        (12, 13), (11, 13), (10, 14), (9, 15), (8, 16), (8, 17), (7, 18), (7, 19),
        (7, 20), (7, 21), (7, 22), (8, 23), (8, 24), (9, 25), (9, 26), (10, 27),
        (11, 28), (12, 28), (13, 29), (14, 29), (15, 29), (16, 28), (17, 28), (18, 27),
        (18, 26), (19, 25), (19, 24),
    ]
    pix = img.load()
    # Soft chalk-dust edge accents along outer sweep so spiral reads bold and chalky at 1x
    chalk_dust = [
        (13, 19), (12, 22), (16, 22), (16, 17), (14, 14), (11, 14), (9, 16),
        (8, 18), (8, 22), (10, 26), (12, 29), (16, 29), (17, 27), (18, 25),
    ]
    for dx, dy in chalk_dust:
        pix[dx, dy] = white[1]

    n_pts = len(spiral_path)
    for i, (sx, sy) in enumerate(spiral_path):
        if i < 10:
            pix[sx, sy] = white[4]
        elif i < n_pts - 12:
            pix[sx, sy] = white[5]
        else:
            pix[sx, sy] = white[6]

    # Cast shadow of chalk & arm onto black slate and right frame rim
    for sx, sy in [(20, 24), (20, 25), (21, 25)]:
        if slate.has(sx, sy):
            pix[sx, sy] = kuro[0]
    for sx, sy in [(22, 24), (23, 24), (23, 25), (24, 23)]:
        if frame.has(sx, sy) and pix[sx, sy] != wood[0]:
            pix[sx, sy] = wood[1]

    # 5. Jointed brass arm mounted to upper-right frame
    arm = Layer(w, h)
    # Brass mounting bracket on upper-right frame
    arm.rect(22, 8, 25, 12, yellow[3])
    # Upper brass arm segment angling out-right to elbow
    arm.polygon([(24, 9), (26, 9), (30, 13), (28, 15)], yellow[3])
    # Prominent round articulated brass elbow hinge (x=27..30, y=13..16)
    arm.rect(27, 13, 30, 16, yellow[3])
    # Lower brass forearm segment angling down-left to wrist clamp
    arm.polygon([(28, 15), (30, 16), (26, 21), (24, 19)], yellow[3])

    arm.outline_border(yellow[0])

    # Shade brass arm links & joints
    arm.set(23, 9, yellow[5])
    arm.set(24, 9, yellow[4])
    arm.set(23, 10, yellow[2])
    arm.set(24, 10, yellow[4])
    # Upper link highlight
    arm.line(25, 10, 28, 13, yellow[5])
    arm.line(25, 11, 27, 13, yellow[3])
    # Elbow hinge highlight & center pivot pin
    arm.set(28, 14, yellow[5])
    arm.set(29, 14, yellow[4])
    arm.set(28, 15, yellow[1])
    arm.set(29, 15, yellow[3])
    # Forearm highlight
    arm.line(27, 16, 25, 19, yellow[4])
    arm.line(28, 17, 26, 19, yellow[2])

    arm.blit_to(img)

    # 6. Oversized white chalk stub (thick 5px cylinder from butt (28,18) to writing tip (19,24))
    chalk = Layer(w, h)
    chalk.polygon([(19, 24), (20, 22), (26, 16), (28, 18), (28, 20), (22, 24)], white[4])
    chalk.outline_border(white[0])

    # Cylindrical top-left highlight & shaded underside on oversized chalk stub
    chalk.line(21, 22, 26, 17, white[6])
    chalk.line(21, 23, 27, 18, white[5])
    chalk.line(22, 23, 27, 19, white[3])
    # Circular rear butt end-plane of chalk cylinder
    chalk.set(27, 18, white[4])
    chalk.set(27, 19, white[3])
    # Bright active writing chalk tip touching the spiral's end at (19, 24)
    chalk.set(19, 24, white[6])
    chalk.set(20, 23, white[6])
    chalk.set(20, 24, white[5])

    chalk.blit_to(img)

    # 7. Brass gripper clamp collar wrapping over the middle waist of the oversized chalk stub
    clamp = Layer(w, h)
    clamp.polygon([(22, 19), (24, 18), (26, 21), (24, 23)], yellow[3])
    clamp.outline_border(yellow[0])
    clamp.set(23, 19, yellow[5])
    clamp.set(23, 20, yellow[4])
    clamp.set(24, 20, yellow[5])
    clamp.set(24, 21, yellow[3])
    clamp.set(25, 21, yellow[2])
    clamp.set(24, 22, yellow[2])

    clamp.blit_to(img)
    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pocket-cloud-satchel", (32, 32), draw_pocket_cloud_satchel),
        ("fa-wizards-candle-chair", (32, 48), draw_wizards_candle_chair),
        ("fa-giant-self-writing-slate", (32, 48), draw_giant_self_writing_slate),
    ]

    for sprite_id, (ew, eh), builder in sprites:
        img = builder()
        validate_sprite(img, ew, eh, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()