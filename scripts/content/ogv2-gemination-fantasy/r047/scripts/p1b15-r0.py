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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


class PixelCanvas:
    def __init__(self, width=32, height=32):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hspan(self, x0, x1, y, color):
        for x in range(x0, x1 + 1):
            self.put(x, y, color)

    def vspan(self, x, y0, y1, color):
        for y in range(y0, y1 + 1):
            self.put(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        self.draw.rectangle([x0, y0, x1, y1], fill=color)

    def poly(self, pts, color):
        self.draw.polygon(pts, fill=color)


def is_border_4(x, y, mask):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def in_ellipse(x, y, cx, cy, rx, ry):
    if rx <= 0 or ry <= 0:
        return False
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def build_bear_honey_statue():
    c = PixelCanvas(32, 32)
    kuro = RAMPS["kuro"]
    pave = RAMPS["pavement"]
    cream = RAMPS["cream"]
    yellow = RAMPS["yellow"]
    ink = RAMPS["ink"]
    asph = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the plinth
    c.hspan(5, 27, 30, ink[0])
    c.put(4, 30, asph[0])
    c.put(28, 30, asph[0])
    c.vspan(29, 25, 29, asph[0])
    c.put(28, 29, ink[0])

    # 2. Stone plinth (x=3..28, y=22..29) in 3/4 view
    plinth_mask = set()
    for y in range(22, 30):
        for x in range(3, 29):
            if (x in (3, 28) and y in (22, 29)):
                continue
            plinth_mask.add((x, y))

    for (x, y) in plinth_mask:
        if is_border_4(x, y, plinth_mask):
            c.put(x, y, pave[0])
        elif y <= 25:
            # Top plane of plinth
            if y == 23 and x <= 16:
                c.put(x, y, pave[5])
            elif x <= 10:
                c.put(x, y, pave[5] if y == 24 else pave[4])
            elif x <= 21:
                c.put(x, y, pave[4])
            else:
                c.put(x, y, pave[3])
        elif y == 26:
            # Front beveled lip of plinth
            if x <= 13:
                c.put(x, y, pave[5])
            elif x <= 21:
                c.put(x, y, pave[4])
            else:
                c.put(x, y, pave[3])
        elif y == 27:
            if x <= 12:
                c.put(x, y, pave[3])
            elif x <= 21:
                c.put(x, y, pave[2])
            else:
                c.put(x, y, pave[1])
        else:  # y == 28
            if x <= 13:
                c.put(x, y, pave[2])
            else:
                c.put(x, y, pave[1])

    c.put(4, 23, pave[6])
    # Ambient shadow around bear seat on plinth top plane
    c.rect(6, 23, 25, 25, pave[1])
    # Masonry chisel crack on exposed center plinth front face
    c.put(15, 27, pave[1])
    c.put(15, 28, pave[0])
    c.put(16, 27, pave[3])

    # 3. Squat basalt bear torso and haunches
    body_mask = set()
    for y in range(8, 25):
        for x in range(5, 27):
            if in_ellipse(x, y, 15.5, 13.8, 9.6, 5.6) or in_ellipse(x, y, 15.5, 19.2, 10.2, 5.2):
                body_mask.add((x, y))

    for (x, y) in body_mask:
        if is_border_4(x, y, body_mask):
            c.put(x, y, kuro[0])
        else:
            nx = (x - 15.5) / 10.0
            ny = (y - 14.0) / 8.0
            light = -0.65 * nx - 0.55 * ny
            if light > 0.48:
                col = kuro[5]
            elif light > 0.18:
                col = kuro[4]
            elif light > -0.15:
                col = kuro[3]
            elif light > -0.45:
                col = kuro[2]
            else:
                col = kuro[1]
            c.put(x, y, col)

    # Top-left basalt shoulder highlights & subtle stone pitting
    c.put(8, 10, kuro[6])
    c.put(9, 10, kuro[6])
    c.put(8, 11, kuro[5])
    c.put(22, 13, kuro[1])
    c.put(23, 18, kuro[1])

    # 4. Broad hind feet projecting forward OVER the plinth front lip (y=21..27)
    # Cast shadows onto plinth front face (y=28) beneath overhanging feet
    c.hspan(5, 12, 28, pave[1])
    c.hspan(7, 10, 28, pave[0])
    c.hspan(19, 26, 28, pave[0])

    # Left broad foot (x=4..12, y=21..27)
    lfoot = set()
    for y in range(21, 28):
        for x in range(4, 13):
            if (x in (4, 12) and y in (21, 27)):
                continue
            lfoot.add((x, y))
    for (x, y) in lfoot:
        if is_border_4(x, y, lfoot):
            if y == 21 and 6 <= x <= 10:
                c.put(x, y, kuro[1])
            else:
                c.put(x, y, kuro[0])
        else:
            if y <= 23:
                c.put(x, y, kuro[5] if x <= 8 else kuro[4])
            elif y == 24:
                c.put(x, y, kuro[5] if x in (5, 6, 8, 10) else kuro[4])
            else:
                # 3 carved broad toes separated at x=7 and x=9
                if x in (7, 9):
                    c.put(x, y, kuro[1] if y == 25 else kuro[0])
                else:
                    c.put(x, y, kuro[4] if y == 25 and x <= 9 else kuro[3])
    c.put(6, 22, kuro[6])

    # Right broad foot (x=19..27, y=21..27)
    rfoot = set()
    for y in range(21, 28):
        for x in range(19, 28):
            if (x in (19, 27) and y in (21, 27)):
                continue
            rfoot.add((x, y))
    for (x, y) in rfoot:
        if is_border_4(x, y, rfoot):
            if y == 21 and 21 <= x <= 25:
                c.put(x, y, kuro[1])
            else:
                c.put(x, y, kuro[0])
        else:
            if y <= 23:
                c.put(x, y, kuro[4] if x <= 22 else kuro[3])
            elif y == 24:
                c.put(x, y, kuro[4] if x in (20, 21, 23, 25) else kuro[3])
            else:
                # 3 carved broad toes separated at x=22 and x=24
                if x in (22, 24):
                    c.put(x, y, kuro[1] if y == 25 else kuro[0])
                else:
                    c.put(x, y, kuro[3] if y == 25 and x <= 23 else kuro[2])

    # 5. Bear round ears & squat head (3/4 top-down)
    # Left ear (x=6..12, y=1..7)
    lear = {(x, y) for y in range(1, 8) for x in range(6, 13) if in_ellipse(x, y, 9.0, 4.0, 2.9, 2.9)}
    for (x, y) in lear:
        if is_border_4(x, y, lear):
            c.put(x, y, kuro[0])
        elif 8 <= x <= 10 and 3 <= y <= 5:
            c.put(x, y, kuro[1] if x == 9 else kuro[2])
        else:
            c.put(x, y, kuro[5] if x + y <= 11 else kuro[4])
    c.put(8, 2, kuro[6])

    # Right ear (x=19..25, y=1..7)
    rear = {(x, y) for y in range(1, 8) for x in range(19, 26) if in_ellipse(x, y, 22.0, 4.0, 2.9, 2.9)}
    for (x, y) in rear:
        if is_border_4(x, y, rear):
            c.put(x, y, kuro[0])
        elif 21 <= x <= 23 and 3 <= y <= 5:
            c.put(x, y, kuro[1])
        else:
            c.put(x, y, kuro[4] if x <= 22 and y <= 3 else kuro[2])

    # Head cranium dome (x=9..22, y=2..12)
    head = {(x, y) for y in range(2, 13) for x in range(9, 23) if in_ellipse(x, y, 15.5, 7.2, 6.4, 4.9)}
    for (x, y) in head:
        if is_border_4(x, y, head):
            if y >= 11 and 11 <= x <= 20:
                c.put(x, y, kuro[1])
            else:
                c.put(x, y, kuro[0])
        else:
            nx = (x - 15.5) / 6.0
            ny = (y - 6.8) / 4.8
            light = -0.6 * nx - 0.65 * ny
            if light > 0.42:
                c.put(x, y, kuro[5])
            elif light > 0.10:
                c.put(x, y, kuro[4])
            elif light > -0.25:
                c.put(x, y, kuro[3])
            else:
                c.put(x, y, kuro[2])

    # Top-left head stone specular & carved brows/eyes/snout
    c.hspan(12, 14, 4, kuro[6])
    c.put(12, 5, kuro[6])

    # Carved eyes
    c.put(11, 6, kuro[5])
    c.put(12, 6, kuro[5])
    c.put(11, 7, kuro[0])
    c.put(12, 7, kuro[1])

    c.put(19, 6, kuro[4])
    c.put(20, 6, kuro[3])
    c.put(19, 7, kuro[1])
    c.put(20, 7, kuro[0])

    # Protruding carved snout (x=13..18, y=7..11)
    c.hspan(14, 16, 7, kuro[5])
    c.put(17, 7, kuro[4])
    c.hspan(13, 15, 8, kuro[5])
    c.hspan(16, 18, 8, kuro[3])
    # Nose & muzzle
    c.put(13, 9, kuro[4])
    c.put(14, 9, kuro[5])  # nose top-left catchlight
    c.hspan(15, 17, 9, kuro[0])
    c.put(18, 9, kuro[2])
    c.put(13, 10, kuro[3])
    c.put(14, 10, kuro[2])
    c.hspan(15, 16, 10, kuro[0])
    c.put(17, 10, kuro[2])
    c.put(18, 10, kuro[1])
    c.hspan(14, 17, 11, kuro[1])
    c.hspan(14, 17, 12, kuro[0])

    # 6. Pale stone honey pot cupped on lap (x=11..20, y=13..23)
    # Shadow under pot on bear belly
    c.hspan(12, 19, 23, kuro[1])
    c.hspan(13, 18, 24, kuro[0])

    pot_belly = {(x, y) for y in range(15, 24) for x in range(11, 21) if in_ellipse(x, y, 15.5, 19.2, 4.7, 4.1)}
    pot_rim = {(x, y) for y in range(13, 17) for x in range(12, 20) if in_ellipse(x, y, 15.5, 14.6, 3.8, 1.9)}
    pot_mask = pot_belly | pot_rim

    for (x, y) in pot_mask:
        if is_border_4(x, y, pot_mask):
            c.put(x, y, cream[0])
        else:
            nx = (x - 15.5) / 4.5
            ny = (y - 18.0) / 4.5
            light = -0.65 * nx - 0.5 * ny
            if light > 0.42:
                col = cream[5]
            elif light > 0.12:
                col = cream[4]
            elif light > -0.20:
                col = cream[3]
            elif light > -0.50:
                col = cream[2]
            else:
                col = cream[1]
            c.put(x, y, col)

    # Pot belly highlight, stoneware collar groove, and honey inside mouth
    c.put(13, 17, cream[6])
    c.put(13, 18, cream[6])
    c.put(14, 17, cream[5])
    c.hspan(13, 18, 16, cream[2])  # neck groove under rolled rim
    c.put(13, 16, cream[4])
    c.hspan(13, 15, 13, cream[5])
    c.put(14, 13, cream[6])
    # Honey visible inside open pot mouth + tiny front honey drip
    c.hspan(13, 15, 14, yellow[3])
    c.hspan(16, 18, 14, yellow[2])
    c.put(13, 15, yellow[5])
    c.hspan(14, 16, 15, yellow[4])
    c.hspan(17, 18, 15, yellow[3])
    c.put(14, 16, yellow[4])
    c.put(14, 17, yellow[3])

    # 7. Bear forepaws wrapping around and cupping the pale stone honey pot
    # Left forearm & paw (x=5..12, y=12..20)
    lpaw = set()
    for y in range(12, 21):
        for x in range(5, 13):
            if in_ellipse(x, y, 8.6, 16.2, 3.8, 4.1):
                lpaw.add((x, y))
    # Sculpt 3 distinct basalt digits cupping left side of pot at x=12
    lpaw.discard((12, 17))
    lpaw.discard((12, 19))
    lpaw.add((12, 16))
    lpaw.add((12, 18))
    lpaw.add((12, 20))
    lpaw.add((11, 20))

    for (x, y) in lpaw:
        if is_border_4(x, y, lpaw):
            # Seamless join into upper-left shoulder
            if y <= 14 and 6 <= x <= 10:
                c.put(x, y, kuro[4] if x <= 8 else kuro[2])
            else:
                c.put(x, y, kuro[0])
        else:
            if x <= 8 and y <= 16:
                c.put(x, y, kuro[5])
            elif x <= 10 and y <= 18:
                c.put(x, y, kuro[4])
            else:
                c.put(x, y, kuro[3])
    c.put(7, 14, kuro[6])
    c.put(11, 16, kuro[4])
    c.put(11, 18, kuro[4])

    # Right forearm & paw (x=19..26, y=12..20)
    rpaw = set()
    for y in range(12, 21):
        for x in range(19, 27):
            if in_ellipse(x, y, 22.4, 16.2, 3.8, 4.1):
                rpaw.add((x, y))
    rpaw.discard((19, 17))
    rpaw.discard((19, 19))
    rpaw.add((19, 16))
    rpaw.add((19, 18))
    rpaw.add((19, 20))
    rpaw.add((20, 20))

    for (x, y) in rpaw:
        if is_border_4(x, y, rpaw):
            if y <= 14 and 21 <= x <= 25:
                c.put(x, y, kuro[2])
            else:
                c.put(x, y, kuro[0])
        else:
            if x <= 22 and y <= 17:
                c.put(x, y, kuro[3])
            else:
                c.put(x, y, kuro[2] if y <= 18 else kuro[1])
    c.put(20, 16, kuro[3])
    c.put(20, 18, kuro[3])

    return c.img


def sample_curve(pts, steps=80):
    out = []
    n = len(pts) - 1
    for i in range(steps + 1):
        t = (i / steps) * n
        idx = min(int(t), n - 1)
        lt = t - idx
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        # Smooth interpolation with cosine easing per segment
        st = (1.0 - math.cos(lt * math.pi)) * 0.5 if n == 1 else lt
        out.append((x0 + (x1 - x0) * st, y0 + (y1 - y0) * st))
    return out


def catmull_rom_chain(pts, steps_per_seg=25):
    if len(pts) < 2:
        return pts
    ext = [pts[0]] + list(pts) + [pts[-1]]
    samples = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(steps_per_seg):
            t = s / steps_per_seg
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            samples.append((x, y))
    samples.append(pts[-1])
    return samples


def build_ceremonial_knot_stool():
    c = PixelCanvas(32, 32)
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]
    dwood = RAMPS["darkwood"]
    ink = RAMPS["ink"]
    asph = RAMPS["asphalt"]

    # 1. Ground contact shadows under tripod feet & stool center
    c.hspan(4, 8, 27, ink[0])
    c.put(3, 27, asph[0])
    c.put(9, 27, asph[0])

    c.hspan(23, 27, 27, ink[0])
    c.put(22, 27, asph[0])
    c.put(28, 27, asph[0])

    c.hspan(10, 21, 27, asph[0])
    c.hspan(12, 19, 28, asph[0])
    c.hspan(14, 17, 30, ink[0])
    c.put(13, 29, ink[0])
    c.put(18, 29, ink[0])
    c.put(19, 29, asph[0])

    # 2. Darkwood underside ring & THREE dark wooden feet (tripod in 3/4 view)
    # Recessed darkwood seat base frame connecting the 3 feet
    ring_mask = {(x, y) for y in range(19, 24) for x in range(6, 26) if in_ellipse(x, y, 15.5, 20.8, 9.6, 2.4)}
    for (x, y) in ring_mask:
        if is_border_4(x, y, ring_mask):
            c.put(x, y, dwood[0])
        else:
            c.put(x, y, dwood[2] if x <= 14 else dwood[1])

    # Foot 1: Left dark wooden foot (x=3..7, y=19..26)
    f1 = set()
    for y in range(19, 27):
        for x in range(3, 8):
            if y == 26 and x in (3, 7):
                continue
            if y == 19 and x == 3:
                continue
            f1.add((x, y))
    for (x, y) in f1:
        if is_border_4(x, y, f1):
            c.put(x, y, dwood[0])
        else:
            if x == 4:
                c.put(x, y, dwood[5] if 21 <= y <= 23 else dwood[4])
            elif x == 5:
                c.put(x, y, dwood[3])
            else:
                c.put(x, y, dwood[2] if y <= 23 else dwood[1])

    # Foot 2: Right dark wooden foot (x=24..28, y=19..26)
    f2 = set()
    for y in range(19, 27):
        for x in range(24, 29):
            if y == 26 and x in (24, 28):
                continue
            if y == 19 and x == 28:
                continue
            f2.add((x, y))
    for (x, y) in f2:
        if is_border_4(x, y, f2):
            c.put(x, y, dwood[0])
        else:
            if x == 25:
                c.put(x, y, dwood[4] if 21 <= y <= 23 else dwood[3])
            elif x == 26:
                c.put(x, y, dwood[2])
            else:
                c.put(x, y, dwood[1])

    # Foot 3: Center-front dark wooden foot (x=13..18, y=21..29)
    f3 = set()
    for y in range(21, 30):
        for x in range(13, 19):
            if y == 29 and x in (13, 18):
                continue
            f3.add((x, y))
    for (x, y) in f3:
        if is_border_4(x, y, f3):
            c.put(x, y, dwood[0])
        else:
            if y == 22:
                # Cast shadow from knot seat overhang
                c.put(x, y, dwood[1])
            elif y == 25:
                # Turned decorative groove on wooden leg
                c.put(x, y, dwood[3] if x == 14 else (dwood[2] if x == 15 else dwood[1]))
            else:
                if x == 14:
                    c.put(x, y, dwood[5] if 23 <= y <= 27 else dwood[4])
                elif x == 15:
                    c.put(x, y, dwood[4] if y <= 26 else dwood[3])
                elif x == 16:
                    c.put(x, y, dwood[2])
                else:
                    c.put(x, y, dwood[1])

    # 3. Single oversized knot of saffron cord forming a round 3/4 seat (x=3..28, y=3..21)
    knot_pixels = {}

    # Solid inner knot core so interwoven strands leave zero gaps
    for y in range(4, 21):
        for x in range(4, 28):
            if in_ellipse(x, y, 15.5, 12.6, 11.2, 7.6):
                knot_pixels[(x, y)] = orange[1]

    # Interwoven thick cord segments rendered in strict over-under weave order
    strands = [
        # 1. Back-top braided loop (forms back 3/4 crown)
        ([(5.8, 12.0), (8.2, 6.8), (15.5, 5.2), (22.8, 6.8), (25.2, 12.0)], 2.7, 2.3),
        # 2. Under-diagonal: top-left sweeping down to bottom-right bight
        ([(7.8, 7.8), (13.0, 10.2), (19.5, 13.5), (25.2, 15.2), (22.0, 18.6)], 2.8, 2.4),
        # 3. Over-diagonal: bottom-left sweeping over center to top-right bight
        ([(9.0, 18.6), (5.8, 14.8), (10.8, 11.2), (18.2, 8.4), (24.2, 8.8), (25.6, 13.0)], 2.8, 2.4),
        # 4. Top-left over-bight weaving across center-top into right-front
        ([(5.8, 10.6), (11.5, 7.2), (16.8, 10.6), (20.2, 15.2), (23.8, 17.6)], 2.7, 2.3),
        # 5. Front-left plump cord coil sweeping into central knot tie
        ([(6.2, 15.8), (9.8, 18.8), (14.5, 18.6), (17.5, 15.5)], 2.7, 2.4),
        # 6. Front-right plump cord coil crossing into central knot tie
        ([(24.8, 15.8), (21.2, 18.8), (16.5, 18.6), (13.5, 15.5)], 2.7, 2.4),
        # 7. Central horizontal ceremonial binding loop on front face
        ([(12.5, 15.8), (15.5, 15.0), (18.5, 15.8)], 2.4, 2.1),
    ]

    for ctrl_pts, rx, ry in strands:
        curve = catmull_rom_chain(ctrl_pts, steps_per_seg=28)
        strand_dist = {}
        for x in range(2, 30):
            for y in range(2, 23):
                best_d = 999.0
                best_dx = 0.0
                best_dy = 0.0
                for cx, cy in curve:
                    dx = (x - cx) / rx
                    dy = (y - cy) / ry
                    d = math.hypot(dx, dy)
                    if d < best_d:
                        best_d = d
                        best_dx = dx
                        best_dy = dy
                if best_d <= 1.0:
                    strand_dist[(x, y)] = (best_d, best_dx, best_dy)

        strand_set = set(strand_dist.keys())
        for (x, y), (d, dx, dy) in strand_dist.items():
            if is_border_4(x, y, strand_set):
                # Crisp tuck crease where this cord crosses over underlying cords
                if (x, y) in knot_pixels:
                    knot_pixels[(x, y)] = orange[0] if (dx + dy > 0.55) else orange[1]
                else:
                    knot_pixels[(x, y)] = orange[1]
            else:
                local_l = -0.62 * dx - 0.72 * dy
                global_l = -0.45 * ((x - 14.5) / 12.5) - 0.58 * ((y - 10.5) / 9.5)
                # Diagonal cord-ply twist texture
                twist = 0.13 if ((x + y) % 3 == 0) else (-0.09 if ((x - y) % 4 == 0) else 0.0)
                lit = 0.50 * local_l + 0.50 * global_l + twist
                if lit > 0.44:
                    col = orange[5]
                elif lit > 0.16:
                    col = orange[4]
                elif lit > -0.14:
                    col = orange[3]
                elif lit > -0.42:
                    col = orange[2]
                else:
                    col = orange[1]
                knot_pixels[(x, y)] = col

    knot_mask = set(knot_pixels.keys())
    for (x, y), col in knot_pixels.items():
        if is_border_4(x, y, knot_mask):
            c.put(x, y, orange[0])
        else:
            c.put(x, y, col)

    # Extra golden-saffron gleam on top-left cord crown
    c.put(10, 6, yellow[5])
    c.put(11, 6, orange[5])
    c.put(9, 7, orange[5])

    # 4. Two blunt tassels resting against the front (flanking center foot, emerging from central tie)
    # Left blunt tassel (x=8..12, y=16..25)
    for y in range(16, 26):
        for x in range(8, 13):
            if y == 16 and x in (8, 9, 12):
                continue
            if y == 17 and x == 8:
                continue
            if x in (8, 12) or y == 25 or (y == 16 and x in (10, 11)) or (y == 17 and x == 9):
                if y == 16 and x in (10, 11):
                    c.put(x, y, orange[1])
                else:
                    c.put(x, y, orange[0])
            elif y == 17:
                # Cord neck curving out from knot tie
                c.put(x, y, orange[4] if x == 10 else orange[3])
            elif y == 18:
                # Tassel cap
                c.put(x, y, orange[5] if x == 9 else (orange[4] if x == 10 else orange[3]))
            elif y == 19:
                # Tightly bound ceremonial gold-saffron collar wrap
                c.put(x, y, yellow[5] if x == 9 else (yellow[4] if x == 10 else yellow[2]))
            else:
                # Blunt squared-off fringe strands (y=20..24)
                if x == 9:
                    c.put(x, y, orange[5] if y <= 22 else orange[4])
                elif x == 10:
                    c.put(x, y, orange[2] if y >= 21 else orange[3])
                else:
                    c.put(x, y, orange[4] if y <= 21 else orange[3])

    # Right blunt tassel (x=19..23, y=16..25)
    for y in range(16, 26):
        for x in range(19, 24):
            if y == 16 and x in (19, 22, 23):
                continue
            if y == 17 and x == 23:
                continue
            if x in (19, 23) or y == 25 or (y == 16 and x in (20, 21)) or (y == 17 and x == 22):
                if y == 16 and x in (20, 21):
                    c.put(x, y, orange[1])
                else:
                    c.put(x, y, orange[0])
            elif y == 17:
                c.put(x, y, orange[3] if x == 20 else orange[2])
            elif y == 18:
                c.put(x, y, orange[4] if x == 20 else (orange[3] if x == 21 else orange[2]))
            elif y == 19:
                c.put(x, y, yellow[4] if x == 20 else (yellow[3] if x == 21 else yellow[1]))
            else:
                if x == 20:
                    c.put(x, y, orange[4] if y <= 22 else orange[3])
                elif x == 21:
                    c.put(x, y, orange[1] if y >= 21 else orange[2])
                else:
                    c.put(x, y, orange[3] if y <= 21 else orange[2])

    return c.img


def build_copper_rain_cloud_basin():
    c = PixelCanvas(32, 32)
    brick = RAMPS["brick"]
    cha = RAMPS["cha"]
    blue = RAMPS["blue"]
    glass = RAMPS["glass"]
    ink = RAMPS["ink"]
    asph = RAMPS["asphalt"]

    # 8-lobe auspicious cloud-shaped scalloped contour in 3/4 perspective (~44% top plane)
    outer_lobes = [
        (15.5, 10.3, 4.5, 2.5),  # 1. Back-center lobe
        (9.6, 11.4, 3.8, 2.3),   # 2. Back-left lobe
        (21.4, 11.4, 3.8, 2.3),  # 3. Back-right lobe
        (5.8, 14.0, 3.8, 2.4),   # 4. Mid-left lobe
        (25.2, 14.0, 3.8, 2.4),  # 5. Mid-right lobe
        (9.6, 16.5, 4.0, 2.4),   # 6. Front-left lobe
        (21.4, 16.5, 4.0, 2.4),  # 7. Front-right lobe
        (15.5, 17.6, 4.9, 2.5),  # 8. Front-center lobe (hosts pouring notch)
        (15.5, 14.0, 8.0, 3.7),  # Central cloud filler
    ]

    inner_lobes = [
        (15.5, 10.6, 2.7, 1.3),
        (9.8, 11.7, 2.1, 1.2),
        (21.2, 11.7, 2.1, 1.2),
        (6.4, 14.1, 2.0, 1.2),
        (24.6, 14.1, 2.0, 1.2),
        (9.8, 16.3, 2.2, 1.2),
        (21.2, 16.3, 2.2, 1.2),
        (15.5, 17.2, 3.1, 1.3),
        (15.5, 14.1, 6.3, 2.6),
    ]

    top_outer = set()
    interior = set()
    for y in range(6, 23):
        for x in range(1, 31):
            if any(in_ellipse(x, y, lx, ly, rx, ry) for lx, ly, rx, ry in outer_lobes):
                top_outer.add((x, y))
            if any(in_ellipse(x, y, lx, ly, rx, ry) for lx, ly, rx, ry in inner_lobes):
                interior.add((x, y))

    # Project low hammered-copper bowl exterior downward (dy = 1..7) + gentle bowl taper
    body = set(top_outer)
    for dy in range(1, 8):
        shrink = 0.0 if dy <= 4 else (0.45 if dy == 5 else (0.95 if dy == 6 else 1.6))
        for y in range(7, 29):
            for x in range(1, 31):
                sx = 15.5 + (x - 15.5) * (1.0 + shrink * 0.08)
                sy = y - dy
                if any(in_ellipse(sx, sy, lx, ly, rx, ry) for lx, ly, rx, ry in outer_lobes):
                    body.add((x, y))

    # Low molded copper foot-ring under center-bottom (y=27)
    for x in range(10, 22):
        body.add((x, 27))

    # 1. Soft opaque contact shadow hugging underside of cloud basin
    shadow_pts = set()
    for (x, y) in body:
        if (x, y + 1) not in body:
            shadow_pts.add((x, y + 1))
        if x >= 22 and (x + 1, y + 1) not in body:
            shadow_pts.add((x + 1, y + 1))
    for (x, y) in shadow_pts:
        if (x, y) not in body:
            c.put(x, y, ink[0] if 8 <= x <= 24 else asph[0])

    # 2. Exterior low copper wall & scalloped cloud rim
    rim_set = top_outer - interior
    for (x, y) in body:
        if is_border_4(x, y, body):
            c.put(x, y, brick[0])
        elif (x, y) in rim_set:
            # Scalloped cloud rim top surface
            if any((nx, ny) in interior for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
                c.put(x, y, brick[2] if y <= 14 else brick[3])
            else:
                nx = (x - 15.5) / 13.0
                ny = (y - 13.5) / 6.0
                lit = -0.6 * nx - 0.55 * ny
                if lit > 0.35:
                    c.put(x, y, cha[7])
                elif lit > 0.05:
                    c.put(x, y, brick[6])
                elif lit > -0.28:
                    c.put(x, y, brick[5])
                else:
                    c.put(x, y, brick[4])
        elif (x, y) not in interior:
            # Curved front exterior hammered copper wall
            # Find distance below the front rim at this x column
            rim_ys = [ry for (rx, ry) in top_outer if rx == x]
            front_rim_y = max(rim_ys) if rim_ys else y - 3
            depth = y - front_rim_y

            # Vertical scallop flutes at cloud lobe cusps (x=6, x=11, x=20, x=25)
            flute = 0.0
            if x in (6, 11):
                flute = -0.32
            elif x in (7, 12):
                flute = 0.28
            elif x in (20, 25):
                flute = -0.35
            elif x == 21:
                flute = 0.22

            nx = (x - 15.5) / 13.5
            lit = -0.58 * nx + 0.18 * (1.0 - depth / 5.5) + flute
            if depth >= 6 or y == 26:
                col = brick[2] if x <= 16 else brick[1]
            elif lit > 0.42:
                col = cha[7] if depth <= 2 else brick[6]
            elif lit > 0.16:
                col = brick[5]
            elif lit > -0.12:
                col = brick[4]
            elif lit > -0.38:
                col = brick[3]
            else:
                col = brick[2] if x <= 25 else brick[1]
            c.put(x, y, col)

    # 3. Interior copper back wall & blue water pool inside cloud rim
    for (x, y) in sorted(interior, key=lambda p: p[1]):
        # 2px interior vertical copper wall visible along back/sides before meeting water surface
        if (x, y - 1) not in interior and y <= 15:
            c.put(x, y, brick[1] if x <= 17 else (brick[3] if x <= 22 else brick[4]))
        elif (x, y - 2) not in interior and y <= 15:
            c.put(x, y, brick[2] if x <= 15 else (brick[4] if x <= 20 else brick[5]))
        else:
            # Blue water surface
            if (x, y - 3) not in interior and y <= 14 and x <= 19:
                col = blue[1]
            else:
                nx = (x - 15.5) / 11.0
                ny = (y - 14.5) / 4.0
                wlit = 0.35 * nx + 0.55 * ny
                if wlit < -0.25:
                    col = blue[2]
                elif wlit < 0.22:
                    col = blue[3]
                else:
                    col = blue[4]

            # Subtle concentric rain-ripple ring on water surface
            rdist = math.hypot((x - 14.0) / 3.8, (y - 14.8) / 1.8)
            if 0.82 <= rdist <= 1.12 and (x + y) % 2 == 0:
                col = blue[5]
            c.put(x, y, col)

    # Bright water surface sparkles & front meniscus reflection
    c.put(12, 14, glass[6])
    c.put(13, 14, glass[6])
    c.put(18, 15, blue[5])
    c.put(19, 15, blue[5])
    c.put(9, 16, blue[5])
    c.put(10, 17, blue[5])
    c.put(21, 17, blue[5])

    # 4. Broad pouring notch cut cleanly into the front-center cloud lobe (x=13..18)
    # Left & right intact shoulders of front lobe (x=11..12 and x=19..20) highlight contrast
    c.put(12, 18, cha[7])
    c.put(12, 19, brick[6])
    c.put(19, 18, brick[5])
    c.put(19, 19, brick[4])

    # Left inner cut cheek of notch (x=13, faces right away from top-left light)
    c.put(13, 18, brick[2])
    c.put(13, 19, brick[1])
    c.put(13, 20, brick[1])
    c.put(13, 21, brick[2])
    c.put(13, 22, brick[4])

    # Right inner cut cheek of notch (x=18, faces left catching top-left light!)
    c.put(18, 18, brick[5])
    c.put(18, 19, cha[7])
    c.put(18, 20, brick[6])
    c.put(18, 21, brick[6])
    c.put(18, 22, brick[5])

    # Open broad notch channel (x=14..17): blue water extends forward to lowered copper weir (y=22)
    for x in range(14, 18):
        c.put(x, 18, blue[4])
        c.put(x, 19, blue[4])
        c.put(x, 20, blue[5] if x in (15, 16) else blue[4])
        c.put(x, 21, blue[5])  # water meniscus against lowered pouring lip

    c.put(15, 20, glass[6])  # glint right in pouring throat

    # Lowered U-cut copper pouring lip & front wall beneath notch (x=14..17, y=22..26)
    c.put(14, 22, cha[7])
    c.put(15, 22, cha[7])
    c.put(16, 22, brick[6])
    c.put(17, 22, brick[5])

    c.put(14, 23, brick[5])
    c.put(15, 23, brick[5])
    c.put(16, 23, brick[4])
    c.put(17, 23, brick[4])

    c.hspan(14, 15, 24, brick[4])
    c.hspan(16, 17, 24, brick[3])
    c.hspan(14, 15, 25, brick[3])
    c.hspan(16, 17, 25, brick[2])
    c.hspan(12, 19, 26, brick[2])
    c.hspan(10, 21, 27, brick[0])

    return c.img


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
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-stone-bear-honey-statue", (32, 32), build_bear_honey_statue()),
        ("fa-ceremonial-knot-stool", (32, 32), build_ceremonial_knot_stool()),
        ("fa-copper-rain-cloud-basin", (32, 32), build_copper_rain_cloud_basin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()