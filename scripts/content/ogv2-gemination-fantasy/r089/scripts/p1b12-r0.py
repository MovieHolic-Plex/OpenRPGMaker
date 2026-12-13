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


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


class Layer:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        if 0 <= y < self.h:
            xa = max(0, x1)
            xb = min(self.w - 1, x2)
            for x in range(xa, xb + 1):
                self.px_access[x, y] = col

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        if 0 <= x < self.w:
            ya = max(0, y1)
            yb = min(self.h - 1, y2)
            for y in range(ya, yb + 1):
                self.px_access[x, y] = col

    def rect(self, x1, y1, x2, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, col)

    def poly(self, pts, col):
        self.draw.polygon(pts, fill=col)

    def line(self, x0, y0, x1, y1, col):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx, cy, rx, ry, col):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px_access[x, y] = col

    def outline(self, col):
        to_set = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px_access[x, y][3] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h:
                            if self.px_access[nx, ny][3] == 255:
                                to_set.append((x, y))
                                break
        for x, y in to_set:
            self.px_access[x, y] = col

    def paste_over(self, dst):
        dp = dst.px_access
        sp = self.px_access
        for y in range(self.h):
            for x in range(self.w):
                if sp[x, y][3] == 255:
                    dp[x, y] = sp[x, y]


def draw_rocking_horse():
    w, h = 48, 32
    base = Layer(w, h)

    # 1. Ground contact shadow under snowbank (opaque dark ramp shades)
    base.hline(5, 42, 29, P["tile"][1])
    base.hline(10, 37, 29, P["tile"][0])
    base.hline(8, 39, 30, P["tile"][1])
    base.hline(12, 35, 30, P["tile"][0])

    # 2. Main 3/4 snowbank mound
    snow_back = Layer(w, h)
    snow_rows = [
        (18, 10, 23, P["white"][6]),
        (18, 26, 37, P["coolwhite"][5]),
        (19, 7, 24, P["white"][6]),
        (19, 25, 39, P["coolwhite"][5]),
        (20, 5, 21, P["coolwhite"][5]),
        (20, 22, 41, P["coolwhite"][4]),
        (21, 4, 16, P["coolwhite"][5]),
        (21, 17, 36, P["coolwhite"][4]),
        (21, 37, 42, P["coolwhite"][3]),
        (22, 4, 31, P["coolwhite"][4]),
        (22, 32, 43, P["coolwhite"][3]),
        (23, 4, 17, P["coolwhite"][4]),
        (23, 18, 37, P["coolwhite"][3]),
        (23, 38, 43, P["coolwhite"][2]),
        (24, 4, 28, P["coolwhite"][3]),
        (24, 29, 43, P["coolwhite"][2]),
        (25, 5, 18, P["coolwhite"][3]),
        (25, 19, 37, P["coolwhite"][2]),
        (25, 38, 42, P["coolwhite"][1]),
        (26, 6, 29, P["coolwhite"][2]),
        (26, 30, 41, P["coolwhite"][1]),
        (27, 9, 21, P["coolwhite"][2]),
        (27, 22, 38, P["coolwhite"][1]),
    ]
    for y, x1, x2, col in snow_rows:
        snow_back.hline(x1, x2, y, col)
    # Top-left bright snow highlights
    snow_back.hline(9, 18, 20, P["white"][6])
    snow_back.hline(6, 11, 21, P["white"][6])
    snow_back.outline(P["coolwhite"][0])
    snow_back.paste_over(base)

    # 3. Far wooden rocker & 3/4 wooden cross-stretchers
    far_rocker = Layer(w, h)
    # Left upturned tip
    far_rocker.hline(6, 7, 15, P["cedar"][5])
    far_rocker.hline(6, 7, 16, P["cedar"][5])
    far_rocker.px(8, 16, P["cedar"][3])
    far_rocker.hline(7, 9, 17, P["cedar"][5])
    far_rocker.px(10, 17, P["cedar"][3])
    far_rocker.hline(9, 13, 18, P["cedar"][4])
    far_rocker.px(9, 18, P["cedar"][2])
    # Center rail
    far_rocker.hline(12, 35, 19, P["cedar"][4])
    far_rocker.hline(13, 34, 20, P["cedar"][2])
    # Right upturned tip
    far_rocker.hline(34, 38, 18, P["cedar"][4])
    far_rocker.hline(37, 39, 17, P["cedar"][4])
    far_rocker.px(40, 17, P["cedar"][2])
    far_rocker.hline(39, 40, 16, P["cedar"][4])
    far_rocker.px(41, 16, P["cedar"][2])
    far_rocker.px(40, 15, P["cedar"][5])
    far_rocker.px(41, 15, P["cedar"][3])
    # Cross-stretchers bridging far rocker (y=19) to near rocker (y=24)
    for y in range(19, 25):
        far_rocker.px(13, y, P["cedar"][5])
        far_rocker.px(14, y, P["cedar"][4])
        far_rocker.px(15, y, P["cedar"][2])
        far_rocker.px(32, y, P["cedar"][4])
        far_rocker.px(33, y, P["cedar"][3])
        far_rocker.px(34, y, P["cedar"][2])
    far_rocker.outline(P["wood"][0])
    far_rocker.paste_over(base)

    # Snow drift partially burying the middle of the far rocker
    base.hline(19, 29, 19, P["white"][6])
    base.hline(18, 30, 20, P["coolwhite"][5])
    base.hline(18, 30, 21, P["coolwhite"][4])
    base.px(18, 19, P["coolwhite"][0])
    base.px(30, 19, P["coolwhite"][0])

    # 4. Far legs of the carved red horse (receding onto far rocker)
    far_legs = Layer(w, h)
    for dy, x0 in enumerate((15, 14, 14, 13, 13)):
        y = 15 + dy
        far_legs.px(x0, y, P["red"][2])
        far_legs.px(x0 + 1, y, P["red"][1])
    far_legs.hline(13, 14, 19, P["wood"][2])
    for dy, x0 in enumerate((30, 30, 31, 31, 31)):
        y = 15 + dy
        far_legs.px(x0, y, P["red"][2])
        far_legs.px(x0 + 1, y, P["red"][1])
    far_legs.hline(31, 32, 19, P["wood"][2])
    far_legs.outline(P["red"][0])
    far_legs.paste_over(base)

    # 5. Carved blocky tail (matches broad squared mane)
    tail = Layer(w, h)
    tail.hline(35, 37, 10, P["cream"][6])
    tail.px(38, 10, P["cream"][5])
    tail.hline(36, 38, 11, P["cream"][5])
    tail.px(39, 11, P["cream"][4])
    tail.hline(37, 38, 12, P["cream"][4])
    tail.hline(39, 40, 12, P["cream"][3])
    tail.hline(37, 40, 13, P["cream"][2])  # carved groove
    tail.hline(37, 38, 14, P["cream"][4])
    tail.hline(39, 40, 14, P["cream"][3])
    tail.hline(38, 40, 15, P["cream"][2])  # carved groove
    tail.hline(38, 39, 16, P["cream"][3])
    tail.px(40, 16, P["cream"][2])
    tail.outline(P["cream"][0])
    tail.paste_over(base)

    # 6. Carved Red Horse Statue (head, neck, barrel torso, near legs)
    horse = Layer(w, h)
    # Carved ears
    horse.vline(11, 3, 4, P["red"][3])
    horse.vline(13, 3, 4, P["red"][4])
    # Head & squared snout (3/4 top bridge + side cheek)
    horse.hline(10, 13, 5, P["red"][5])
    horse.hline(14, 15, 5, P["red"][4])
    horse.hline(8, 11, 6, P["red"][5])
    horse.hline(12, 15, 6, P["red"][4])
    horse.px(16, 6, P["red"][3])
    horse.hline(8, 10, 7, P["red"][4])
    horse.hline(11, 15, 7, P["red"][3])
    horse.px(16, 7, P["red"][2])
    horse.hline(8, 11, 8, P["red"][3])
    horse.hline(12, 16, 8, P["red"][2])
    horse.px(17, 8, P["red"][3])
    horse.hline(9, 12, 9, P["red"][2])
    horse.hline(13, 14, 9, P["red"][4])
    horse.hline(15, 18, 9, P["red"][3])
    # Neck & top plane of barrel torso
    horse.hline(14, 16, 10, P["red"][5])
    horse.hline(17, 19, 10, P["red"][4])
    horse.px(20, 10, P["red"][3])
    horse.hline(29, 32, 10, P["red"][5])
    horse.hline(33, 34, 10, P["red"][4])

    horse.hline(14, 18, 11, P["red"][5])
    horse.hline(19, 33, 11, P["red"][4])
    horse.hline(34, 35, 11, P["red"][3])

    horse.hline(14, 17, 12, P["red"][5])
    horse.hline(18, 32, 12, P["red"][4])
    horse.hline(33, 35, 12, P["red"][3])

    horse.hline(14, 17, 13, P["red"][4])
    horse.hline(18, 33, 13, P["red"][3])
    horse.hline(34, 35, 13, P["red"][2])

    horse.hline(15, 16, 14, P["red"][4])
    horse.hline(17, 32, 14, P["red"][3])
    horse.hline(33, 35, 14, P["red"][2])

    horse.hline(15, 29, 15, P["red"][3])
    horse.hline(30, 33, 15, P["red"][2])
    horse.hline(34, 35, 15, P["red"][1])

    horse.hline(16, 29, 16, P["red"][2])
    horse.hline(30, 34, 16, P["red"][1])

    horse.hline(17, 19, 17, P["red"][3])
    horse.hline(20, 29, 17, P["red"][1])
    horse.hline(30, 34, 17, P["red"][2])

    # Near front leg (planted on near wooden rocker at y=24)
    front_leg = [
        (18, 16, [P["red"][4], P["red"][3], P["red"][2], P["red"][1]]),
        (19, 16, [P["red"][4], P["red"][3], P["red"][2]]),
        (20, 15, [P["red"][4], P["red"][3], P["red"][2]]),
        (21, 15, [P["red"][4], P["red"][3], P["red"][1]]),
        (22, 14, [P["red"][3], P["red"][2], P["red"][1]]),
        (23, 14, [P["wood"][4], P["wood"][3], P["wood"][1]]),
    ]
    for y, x0, cols in front_leg:
        for i, c in enumerate(cols):
            horse.px(x0 + i, y, c)

    # Near hind leg (planted on near wooden rocker at y=24)
    hind_leg = [
        (18, 30, [P["red"][4], P["red"][3], P["red"][3], P["red"][2], P["red"][1]]),
        (19, 31, [P["red"][4], P["red"][3], P["red"][2], P["red"][1]]),
        (20, 31, [P["red"][3], P["red"][3], P["red"][2], P["red"][1]]),
        (21, 32, [P["red"][3], P["red"][2], P["red"][1]]),
        (22, 32, [P["red"][3], P["red"][2], P["red"][1]]),
        (23, 32, [P["wood"][4], P["wood"][2], P["wood"][1]]),
    ]
    for y, x0, cols in hind_leg:
        for i, c in enumerate(cols):
            horse.px(x0 + i, y, c)

    horse.outline(P["red"][0])

    # Bridle, carved eye, nostril, and folk-painted chest strap details
    horse.px(11, 6, P["ink"][0])  # eye
    horse.px(8, 7, P["red"][0])   # nostril
    horse.vline(9, 6, 8, P["cream"][4])  # noseband
    horse.hline(10, 13, 8, P["cream"][4])  # cheek strap
    horse.px(10, 8, P["yellow"][4])  # brass bit ring
    # Carved chest & haunch folk trim
    horse.hline(15, 18, 13, P["cream"][5])
    horse.px(16, 14, P["yellow"][4])
    horse.px(18, 14, P["yellow"][4])
    horse.hline(31, 34, 13, P["cream"][4])
    horse.paste_over(base)

    # 7. Broad Squared Mane (boxy carved 3/4 crest along poll and neck)
    mane = Layer(w, h)
    mane.hline(15, 18, 3, P["cream"][6])
    mane.hline(15, 17, 4, P["cream"][6])
    mane.hline(18, 19, 4, P["cream"][5])
    mane.hline(16, 18, 5, P["cream"][5])
    mane.hline(19, 20, 5, P["cream"][4])
    mane.px(16, 6, P["cream"][4])
    mane.hline(17, 20, 6, P["cream"][2])  # carved horizontal chisel groove
    mane.hline(17, 18, 7, P["cream"][4])
    mane.hline(19, 20, 7, P["cream"][3])
    mane.px(17, 8, P["cream"][4])
    mane.hline(18, 20, 8, P["cream"][2])  # carved groove
    mane.hline(17, 18, 9, P["cream"][4])
    mane.hline(19, 20, 9, P["cream"][3])
    mane.hline(18, 20, 10, P["cream"][2])  # carved groove
    mane.hline(18, 19, 11, P["cream"][3])
    mane.px(20, 11, P["cream"][2])
    mane.outline(P["cream"][0])
    # Soften inner attachment seam against red neck
    mane.px(15, 5, P["red"][2])
    mane.px(15, 6, P["red"][2])
    mane.px(16, 7, P["red"][2])
    mane.px(16, 8, P["red"][2])
    mane.px(16, 9, P["red"][2])
    mane.px(17, 10, P["red"][2])
    mane.px(17, 11, P["red"][2])
    mane.paste_over(base)

    # 8. Saddle & White Snow Cap on its saddle
    saddle = Layer(w, h)
    saddle.hline(22, 28, 12, P["floorwood"][4])
    saddle.hline(22, 28, 13, P["floorwood"][3])
    saddle.hline(23, 27, 14, P["floorwood"][3])
    saddle.hline(23, 27, 15, P["floorwood"][2])
    saddle.vline(24, 16, 17, P["floorwood"][1])  # girth strap
    saddle.outline(P["floorwood"][0])
    saddle.paste_over(base)

    cap = Layer(w, h)
    cap.hline(22, 26, 9, P["white"][6])
    cap.hline(27, 28, 9, P["coolwhite"][5])
    cap.hline(21, 25, 10, P["white"][6])
    cap.hline(26, 27, 10, P["coolwhite"][5])
    cap.px(28, 10, P["coolwhite"][4])
    cap.hline(21, 23, 11, P["coolwhite"][5])
    cap.hline(24, 26, 11, P["coolwhite"][4])
    cap.hline(27, 28, 11, P["coolwhite"][3])
    cap.hline(23, 25, 12, P["coolwhite"][3])
    cap.hline(26, 27, 12, P["coolwhite"][2])
    cap.outline(P["coolwhite"][0])
    cap.paste_over(base)

    # 9. Near Wooden Rocker
    near_rocker = Layer(w, h)
    # Left upturned bow
    near_rocker.px(5, 20, P["cedar"][6])
    near_rocker.px(6, 20, P["cedar"][5])
    near_rocker.hline(5, 6, 21, P["cedar"][6])
    near_rocker.px(7, 21, P["cedar"][4])
    near_rocker.hline(6, 8, 22, P["cedar"][5])
    near_rocker.px(9, 22, P["cedar"][3])
    near_rocker.px(8, 23, P["cedar"][3])
    near_rocker.hline(9, 12, 23, P["cedar"][5])
    # Center runner beam
    near_rocker.hline(10, 36, 24, P["cedar"][5])
    near_rocker.hline(12, 24, 25, P["cedar"][3])
    near_rocker.hline(25, 35, 25, P["cedar"][2])
    # Right upturned stern
    near_rocker.hline(35, 37, 23, P["cedar"][5])
    near_rocker.hline(38, 39, 23, P["cedar"][2])
    near_rocker.hline(38, 39, 22, P["cedar"][4])
    near_rocker.hline(40, 41, 22, P["cedar"][2])
    near_rocker.px(40, 21, P["cedar"][4])
    near_rocker.hline(41, 42, 21, P["cedar"][2])
    near_rocker.px(41, 20, P["cedar"][5])
    near_rocker.px(42, 20, P["cedar"][2])
    near_rocker.outline(P["wood"][0])
    near_rocker.paste_over(base)

    # 10. Foreground snowdrifts sinking the near rocker into the snowbank
    # Center drift burying rocker mid-span (blended smoothly into lower snowbank)
    base.hline(19, 28, 23, P["coolwhite"][0])
    base.hline(19, 25, 24, P["white"][6])
    base.hline(26, 29, 24, P["coolwhite"][5])
    base.px(18, 24, P["coolwhite"][0])
    base.px(30, 24, P["coolwhite"][0])
    base.hline(18, 24, 25, P["coolwhite"][5])
    base.hline(25, 30, 25, P["coolwhite"][4])
    base.px(17, 25, P["coolwhite"][0])
    base.px(31, 25, P["coolwhite"][0])
    base.hline(17, 26, 26, P["coolwhite"][3])
    base.hline(27, 31, 26, P["coolwhite"][2])
    # Side snow heaps around left and right rocker curves
    base.hline(9, 12, 25, P["coolwhite"][0])
    base.hline(8, 12, 26, P["coolwhite"][4])
    base.hline(9, 13, 27, P["coolwhite"][2])
    base.hline(35, 38, 25, P["coolwhite"][0])
    base.hline(35, 39, 26, P["coolwhite"][3])
    base.hline(34, 38, 27, P["coolwhite"][1])

    return base.img


def draw_daffodil_blossom(layer, cx, cy, tx, ty):
    # Outer 6-petal yellow corona (3/4 top-left lit)
    petals = Layer(layer.w, layer.h)
    petals.hline(cx - 1, cx + 1, cy - 2, P["yellow"][5])
    petals.hline(cx - 2, cx + 1, cy - 1, P["yellow"][5])
    petals.px(cx + 2, cy - 1, P["yellow"][4])
    petals.hline(cx - 2, cx, cy, P["yellow"][5])
    petals.hline(cx + 1, cx + 2, cy, P["yellow"][4])
    petals.px(cx - 2, cy + 1, P["yellow"][4])
    petals.hline(cx - 1, cx + 1, cy + 1, P["yellow"][4])
    petals.px(cx + 2, cy + 1, P["yellow"][3])
    petals.hline(cx - 1, cx + 1, cy + 2, P["yellow"][3])
    petals.outline(P["yellow"][0])
    petals.paste_over(layer)

    # Broad flared golden daffodil trumpet cup protruding toward (tx, ty)
    # 3x3 broad bell rim + shaded throat + dark cup center
    layer.hline(tx - 1, tx + 1, ty - 1, P["orange"][4])
    layer.px(tx - 1, ty, P["orange"][4])
    layer.px(tx, ty, P["orange"][1])  # deep trumpet hollow
    layer.px(tx + 1, ty, P["orange"][3])
    layer.px(tx - 1, ty + 1, P["yellow"][3])
    layer.px(tx, ty + 1, P["orange"][3])
    layer.px(tx + 1, ty + 1, P["orange"][2])
    # Subtle darker cup base outline separating trumpet from lower-right petals
    layer.px(tx + 2, ty, P["orange"][1])
    layer.px(tx + 1, ty + 2, P["orange"][1])
    layer.px(tx, ty + 2, P["orange"][2])


def draw_ice_skate_flower_box():
    w, h = 32, 32
    base = Layer(w, h)

    # 1. Ground contact shadow under silver blade
    base.hline(4, 27, 29, P["tile"][1])
    base.hline(8, 24, 29, P["tile"][0])
    base.hline(6, 26, 30, P["tile"][0])

    # 2. Silver ice skate blade with front toe-pick curl and two stanchion pillars
    blade = Layer(w, h)
    # Upturned toe-pick curl at left
    blade.px(3, 21, P["steel"][6])
    blade.vline(3, 22, 24, P["steel"][6])
    blade.vline(4, 24, 26, P["steel"][5])
    blade.vline(5, 25, 27, P["steel"][6])
    # Long 3/4 runner blade (top flange gleam + vertical side)
    blade.hline(5, 19, 27, P["steel"][6])
    blade.hline(20, 28, 27, P["steel"][5])
    blade.hline(6, 18, 28, P["steel"][4])
    blade.hline(19, 28, 28, P["steel"][3])
    # Front and rear mounting stanchions
    blade.hline(9, 12, 24, P["steel"][5])
    blade.hline(9, 12, 25, P["steel"][4])
    blade.hline(10, 11, 26, P["steel"][5])
    blade.hline(21, 24, 24, P["steel"][4])
    blade.hline(21, 24, 25, P["steel"][3])
    blade.hline(22, 23, 26, P["steel"][4])
    blade.outline(P["steel"][0])
    # Toe-pick serration teeth
    blade.px(2, 23, P["steel"][4])
    blade.px(2, 25, P["steel"][4])
    blade.paste_over(base)

    # 3. Dark wood skate sole and stacked heel block
    sole = Layer(w, h)
    sole.hline(5, 11, 22, P["wood"][4])
    sole.hline(12, 19, 22, P["wood"][3])
    sole.hline(20, 26, 21, P["wood"][3])
    sole.hline(20, 26, 22, P["wood"][2])
    sole.hline(21, 26, 23, P["wood"][1])
    sole.outline(P["darkwood"][0])
    sole.paste_over(base)

    # 4. Large Blue Skate Boot (3/4 top-down toe box, laced vamp, wide open cuff)
    boot = Layer(w, h)
    # Rounded toe box & lower vamp
    boot.hline(6, 13, 17, P["blue"][4])
    boot.hline(6, 9, 17, P["blue"][5])  # 3/4 top plane specular highlight
    boot.hline(5, 15, 18, P["blue"][4])
    boot.hline(5, 7, 18, P["blue"][5])
    boot.hline(5, 14, 19, P["blue"][3])
    boot.hline(5, 10, 20, P["blue"][3])
    boot.hline(11, 16, 20, P["blue"][2])
    boot.hline(6, 19, 21, P["blue"][1])

    # Sloping laced instep & cylindrical ankle quarter
    boot.hline(15, 25, 10, P["blue"][3])
    boot.hline(14, 26, 11, P["blue"][3])
    boot.hline(14, 26, 12, P["blue"][3])
    boot.hline(13, 20, 13, P["blue"][4])
    boot.hline(21, 26, 13, P["blue"][2])
    boot.hline(12, 20, 14, P["blue"][4])
    boot.hline(21, 26, 14, P["blue"][2])
    boot.hline(11, 19, 15, P["blue"][3])
    boot.hline(20, 24, 15, P["blue"][2])
    boot.hline(25, 26, 15, P["blue"][1])
    boot.hline(10, 19, 16, P["blue"][3])
    boot.hline(20, 23, 16, P["blue"][2])
    boot.hline(24, 26, 16, P["blue"][1])

    for y in range(17, 21):
        boot.hline(15, 19, y, P["blue"][3])
        boot.hline(20, 23, y, P["blue"][2])
        boot.hline(24, 26, y, P["blue"][1])

    # Stitched heel-counter seam
    boot.px(17, 20, P["blue"][1])
    boot.px(18, 19, P["blue"][1])
    boot.hline(19, 24, 18, P["blue"][1])
    boot.hline(19, 23, 17, P["blue"][4])

    boot.outline(P["blue"][0])

    # Tongue & crisp white skate laces along the instep
    boot.hline(11, 13, 16, P["navy"][1])
    boot.hline(12, 14, 15, P["navy"][1])
    boot.hline(13, 15, 14, P["navy"][1])
    boot.hline(10, 12, 16, P["coolwhite"][5])
    boot.px(13, 16, P["steel"][5])
    boot.hline(11, 13, 15, P["coolwhite"][4])
    boot.px(14, 15, P["steel"][5])
    boot.hline(12, 14, 14, P["coolwhite"][5])
    boot.px(15, 14, P["steel"][5])
    boot.hline(13, 15, 13, P["coolwhite"][4])
    boot.paste_over(base)

    # 5. Open cuff packed brimming-full with snow (3/4 elliptical opening)
    cuff_snow = Layer(w, h)
    cuff_snow.hline(16, 24, 9, P["white"][6])
    cuff_snow.hline(15, 22, 10, P["white"][6])
    cuff_snow.hline(23, 26, 10, P["coolwhite"][5])
    cuff_snow.hline(14, 20, 11, P["white"][6])
    cuff_snow.hline(21, 26, 11, P["coolwhite"][4])
    cuff_snow.hline(15, 20, 12, P["coolwhite"][5])
    cuff_snow.hline(21, 25, 12, P["coolwhite"][3])
    cuff_snow.hline(17, 19, 13, P["coolwhite"][4])  # small snow spill over front cuff
    cuff_snow.outline(P["coolwhite"][0])
    cuff_snow.paste_over(base)

    # Re-establish crisp front blue cuff rim cradling the snow (with small snow overhang)
    base.hline(14, 16, 13, P["blue"][5])
    base.hline(20, 23, 13, P["blue"][4])
    base.hline(24, 26, 13, P["blue"][3])
    base.hline(15, 16, 14, P["blue"][3])
    base.hline(17, 19, 14, P["coolwhite"][3])  # spilled snow lip
    base.hline(20, 25, 14, P["blue"][2])

    # 6. Green daffodil leaves & stems rising out of the snow-packed cuff
    leaves = Layer(w, h)
    # Left arching strap leaf
    leaves.px(11, 10, P["foliage"][5])
    leaves.hline(12, 13, 9, P["foliage"][5])
    leaves.hline(13, 15, 10, P["foliage"][4])
    leaves.hline(15, 16, 11, P["foliage"][3])
    # Center stems
    leaves.vline(19, 7, 10, P["foliage"][4])
    leaves.vline(20, 7, 10, P["foliage"][2])
    # Right strap leaf
    leaves.hline(25, 27, 10, P["foliage"][4])
    leaves.hline(27, 28, 9, P["foliage"][5])
    leaves.px(29, 9, P["foliage"][3])
    leaves.px(25, 11, P["foliage"][2])
    leaves.outline(P["foliage"][0])
    leaves.paste_over(base)

    # Restore clean snow tuft overlapping bottom of stem bases inside cuff
    base.hline(15, 18, 11, P["white"][6])
    base.hline(19, 21, 11, P["coolwhite"][5])
    base.hline(22, 25, 11, P["coolwhite"][4])

    # 7. Three broad yellow daffodil trumpets
    flowers = Layer(w, h)
    # Top-center daffodil
    draw_daffodil_blossom(flowers, 19, 4, 19, 4)
    # Left daffodil (tilted forward-left)
    draw_daffodil_blossom(flowers, 13, 7, 12, 7)
    # Right daffodil (tilted forward-right)
    draw_daffodil_blossom(flowers, 25, 7, 25, 7)
    flowers.paste_over(base)

    return base.img


def draw_butterfly_chair():
    w, h = 32, 32
    base = Layer(w, h)

    # 1. Ground contact shadow under snowbank
    base.hline(4, 27, 29, P["tile"][1])
    base.hline(9, 22, 29, P["tile"][0])
    base.hline(7, 24, 30, P["tile"][0])

    # 2. Snowbank base & shoulders (3/4 mound with shaded hollow beneath seat)
    snow = Layer(w, h)
    snow_rows = [
        (17, 22, 26, P["coolwhite"][5]),
        (18, 5, 9, P["white"][6]),
        (18, 21, 27, P["coolwhite"][5]),
        (19, 4, 10, P["white"][6]),
        (19, 21, 28, P["coolwhite"][4]),
        (20, 3, 10, P["white"][6]),
        (20, 11, 20, P["coolwhite"][2]),
        (20, 21, 28, P["coolwhite"][4]),
        (21, 3, 9, P["coolwhite"][5]),
        (21, 10, 21, P["coolwhite"][1]),
        (21, 22, 28, P["coolwhite"][4]),
        (22, 3, 9, P["coolwhite"][5]),
        (22, 10, 21, P["coolwhite"][0]),  # deep shadow under sagging chair seat
        (22, 22, 28, P["coolwhite"][3]),
        (23, 3, 9, P["coolwhite"][4]),
        (23, 10, 21, P["coolwhite"][0]),
        (23, 22, 28, P["coolwhite"][3]),
        (24, 3, 9, P["coolwhite"][4]),
        (24, 10, 21, P["coolwhite"][1]),
        (24, 22, 28, P["coolwhite"][3]),
        (25, 4, 10, P["coolwhite"][3]),
        (25, 11, 20, P["coolwhite"][2]),
        (25, 21, 27, P["coolwhite"][2]),
        (26, 4, 15, P["coolwhite"][3]),
        (26, 16, 27, P["coolwhite"][2]),
        (27, 5, 14, P["coolwhite"][2]),
        (27, 15, 26, P["coolwhite"][1]),
        (28, 8, 23, P["coolwhite"][1]),
    ]
    for y, x1, x2, col in snow_rows:
        snow.hline(x1, x2, y, col)
    snow.outline(P["coolwhite"][0])
    snow.paste_over(base)

    # 3. Crossed Birch Feet (pale birch X-legs with dark bark lenticels)
    birch = Layer(w, h)
    # Side/rear birch frame legs descending into snow shoulders
    for i in range(5):
        birch.px(7 + (i // 2), 17 + i, P["cream"][5])
        birch.px(8 + (i // 2), 17 + i, P["cream"][3])
        birch.px(24 - (i // 2), 18 + i, P["cream"][4])
        birch.px(25 - (i // 2), 18 + i, P["cream"][2])

    # Prominent front crossed X-feet underneath the sagging seat
    # Leg 1 (/): upper-right (20..21, 19) -> lower-left (10..11, 27)
    for dy in range(9):
        y = 19 + dy
        x = int(round(20 - dy * (10.0 / 8.0)))
        birch.px(x, y, P["cream"][5])
        birch.px(x + 1, y, P["cream"][3])

    # Leg 2 (\): upper-left (10..11, 19) -> lower-right (20..21, 27)
    for dy in range(9):
        y = 19 + dy
        x = int(round(10 + dy * (10.0 / 8.0)))
        birch.px(x, y, P["cream"][6])
        birch.px(x + 1, y, P["cream"][4])

    # Tiny birch pole tips at the four butterfly chair corner pockets
    birch.px(7, 2, P["cream"][6])
    birch.px(24, 3, P["cream"][5])
    birch.px(5, 15, P["cream"][5])
    birch.px(26, 16, P["cream"][4])

    birch.outline(P["cream"][0])

    # Characteristic dark horizontal birch-bark lenticel ticks + X-pin
    birch.px(12, 20, P["wood"][0])
    birch.px(18, 25, P["wood"][0])
    birch.px(19, 20, P["wood"][0])
    birch.px(12, 25, P["wood"][0])
    birch.px(8, 19, P["wood"][0])
    birch.px(15, 23, P["steel"][2])  # center pivot rivet of crossed birch legs
    birch.paste_over(base)

    # Small snow puffs lapping over the bottom ends of the crossed birch feet
    base.hline(8, 12, 27, P["coolwhite"][4])
    base.hline(9, 12, 28, P["coolwhite"][2])
    base.hline(19, 23, 27, P["coolwhite"][3])
    base.hline(19, 22, 28, P["coolwhite"][1])

    # 4. Half-Folded Red Canvas Butterfly Chair
    # Two high cloth corners rising above a 3/4 concave sagging seat bowl
    chair = Layer(w, h)

    # Left high cloth wing corner (peaking at y=3, outline at y=2)
    chair.hline(7, 8, 3, P["red"][5])
    chair.hline(7, 9, 4, P["red"][4])
    chair.px(7, 4, P["red"][5])
    chair.hline(6, 10, 5, P["red"][3])
    chair.hline(6, 7, 5, P["red"][5])
    chair.hline(6, 11, 6, P["red"][2])
    chair.hline(6, 7, 6, P["red"][5])
    chair.px(8, 6, P["red"][4])
    chair.hline(6, 13, 7, P["red"][2])
    chair.hline(6, 7, 7, P["red"][5])
    chair.px(8, 7, P["red"][3])

    # Right high cloth wing corner (peaking at y=4, outline at y=3)
    chair.hline(23, 24, 4, P["red"][5])
    chair.hline(21, 24, 5, P["red"][4])
    chair.px(21, 5, P["red"][5])
    chair.hline(20, 25, 6, P["red"][4])
    chair.px(20, 6, P["red"][5])
    chair.px(25, 6, P["red"][3])
    chair.hline(18, 25, 7, P["red"][4])
    chair.px(18, 7, P["red"][5])
    chair.px(25, 7, P["red"][2])

    # Joined half-folded backrest & concave 3/4 sagging seat bowl (y=8..16)
    bowl_spans = {
        8: (6, 25),
        9: (6, 25),
        10: (7, 25),
        11: (7, 24),
        12: (7, 24),
        13: (7, 24),
        14: (6, 24),
        15: (6, 25),
        16: (8, 25),
    }
    for y, (x1, x2) in bowl_spans.items():
        for x in range(x1, x2 + 1):
            if x <= x1 + 1:
                col = P["red"][5] if y <= 12 else P["red"][4]
            elif x < 14:
                col = P["red"][2]
            elif x == 14:
                col = P["red"][1]
            elif x == 15:
                col = P["maple"][1]  # deep half-folded center crease
            elif x <= 22:
                col = P["red"][4] if y <= 13 else P["red"][3]
            elif x == 23:
                col = P["red"][3]
            else:
                col = P["red"][2]
            chair.px(x, y, col)

    # Tension fold creases inside left and right wings
    chair.line(9, 7, 13, 14, P["red"][1])
    chair.line(22, 7, 17, 15, P["red"][3])
    chair.hline(14, 17, 8, P["red"][4])  # top backrest catenary rim highlight
    chair.px(15, 8, P["red"][3])

    # Drooping underside/front pouch of the sagging seat (y=17..20)
    chair.hline(9, 23, 17, P["red"][2])
    chair.hline(13, 19, 17, P["red"][1])
    chair.hline(10, 21, 18, P["red"][2])
    chair.hline(13, 19, 18, P["red"][1])
    chair.hline(11, 20, 19, P["red"][1])
    chair.hline(14, 18, 19, P["maple"][1])
    chair.hline(13, 18, 20, P["maple"][1])

    # Crisp 3/4 front catenary rim seam separating inner bowl from drooping seat front
    rim_pts = [
        (7, 14, P["red"][5]),
        (8, 15, P["red"][5]),
        (9, 15, P["red"][5]),
        (10, 16, P["red"][5]),
        (11, 16, P["red"][5]),
        (12, 16, P["red"][4]),
        (13, 17, P["red"][4]),
        (14, 17, P["red"][4]),
        (15, 17, P["red"][3]),
        (16, 17, P["red"][4]),
        (17, 17, P["red"][4]),
        (18, 17, P["red"][4]),
        (19, 16, P["red"][4]),
        (20, 16, P["red"][4]),
        (21, 16, P["red"][4]),
        (22, 15, P["red"][4]),
        (23, 15, P["red"][3]),
        (24, 15, P["red"][3]),
    ]
    for rx, ry, rcol in rim_pts:
        chair.px(rx, ry, rcol)

    chair.outline(P["red"][0])
    chair.paste_over(base)

    # Small snow tufts clinging where the chair flanks sink into the snowbank shoulders
    base.hline(6, 8, 18, P["white"][6])
    base.px(9, 18, P["coolwhite"][4])
    base.hline(23, 25, 18, P["coolwhite"][5])
    base.px(22, 18, P["coolwhite"][4])

    return base.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(
                f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at pixel index {idx} not in palette"
            )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowbound-rocking-horse", (48, 32), draw_rocking_horse()),
        ("fa-ice-skate-flower-box", (32, 32), draw_ice_skate_flower_box()),
        ("fa-snowbound-butterfly-chair", (32, 32), draw_butterfly_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()