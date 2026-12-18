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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}
TRANSPARENT = (0, 0, 0, 0)


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0, x1, y, color):
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = color

    def vline(self, x, y0, y1, color):
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = color

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = color

    def fill_ellipse(self, cx, cy, rx, ry, color):
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px[x, y] = color


def validate_image(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{name}: non-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_herbal_bath_press():
    c = PixelCanvas(32, 48)
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    green = RAMP["green"]
    foliage = RAMP["foliage"]
    moss = RAMP["moss"]
    white = RAMP["white"]
    steel = RAMP["steel"]
    ink = RAMP["ink"]

    # 1. Contact shadow beneath wooden press base
    c.hline(4, 27, 45, ink[0])
    c.hline(6, 25, 46, ink[1])
    c.put(3, 44, ink[0])
    c.put(28, 44, ink[0])

    # 2. Oak press base slab (3/4 top plane y=37..41, front face y=42..44)
    c.hline(4, 27, 37, wood[0])
    for y in range(38, 42):
        c.put(2, y, wood[0])
        c.put(29, y, wood[0])
        for x in range(3, 29):
            if x < 10:
                col = cedar[4] if (x + y) % 5 != 0 else wood[4]
            elif x < 20:
                col = wood[4] if y < 40 else cedar[3]
            else:
                col = wood[3]
            c.put(x, y, col)
    # Cast shadow of crock and post on base top plane
    c.hline(9, 27, 39, wood[2])
    c.hline(10, 27, 40, wood[1])
    c.hline(4, 9, 40, wood[2])
    # Base front bevel & vertical front face
    for x in range(3, 29):
        c.put(x, 41, cedar[4] if x < 14 else (wood[4] if x < 23 else wood[3]))
        c.put(x, 42, wood[4] if x < 11 else (wood[3] if x < 22 else wood[2]))
        c.put(x, 43, wood[3] if x < 10 else (wood[2] if x < 22 else wood[1]))
    # Wood grain details on base front
    c.hline(6, 9, 42, cedar[3])
    c.hline(15, 19, 43, wood[1])
    c.put(2, 42, wood[0])
    c.put(29, 42, wood[0])
    c.put(2, 43, wood[0])
    c.put(29, 43, wood[0])
    c.hline(3, 28, 44, wood[0])

    # 3. Left upright oak press post (x=3..8, y=2..40)
    # Top 3/4 cap of post (rear cheek visible behind lever)
    c.hline(4, 7, 2, wood[0])
    c.put(3, 3, wood[0])
    c.put(8, 3, wood[0])
    c.hline(4, 6, 3, cedar[5])
    c.put(7, 3, cedar[4])
    for y in range(4, 41):
        c.put(3, y, wood[0])
        c.put(8, y, wood[0])
        c.put(4, y, cedar[4] if y < 28 else wood[4])
        c.put(5, y, wood[4] if y % 6 != 0 else cedar[3])
        c.put(6, y, wood[4] if y < 20 else wood[3])
        c.put(7, y, wood[2])
    # Vertical grain lines on post
    c.vline(5, 14, 22, wood[3])
    c.vline(6, 25, 35, wood[2])
    c.hline(4, 7, 40, wood[1])

    # 4. Deep green crock - back rim and dark interior mouth
    c.fill_ellipse(18.5, 22.5, 9.6, 3.8, green[0])
    c.fill_ellipse(18.5, 22.5, 8.6, 2.9, green[2])
    c.fill_ellipse(18.5, 23.0, 7.4, 2.2, green[0])
    c.fill_ellipse(18.5, 23.2, 6.8, 1.8, foliage[1])
    # Top highlight on back-left rim of crock
    for x in range(10, 15):
        if c.get(x, 20) != TRANSPARENT:
            c.put(x, 20, green[4])

    # 5. Bulging white herb bag pressed into open mouth (x=10..27, y=13..25)
    bag_mask = set()
    for y in range(13, 26):
        for x in range(10, 28):
            # Left bulge, right bulge, and compressed central pillow
            d_left = ((x - 13.5) / 3.7) ** 2 + ((y - 19.2) / 4.8) ** 2
            d_right = ((x - 23.5) / 3.7) ** 2 + ((y - 19.2) / 4.8) ** 2
            d_mid = ((x - 18.5) / 6.8) ** 2 + ((y - 20.5) / 4.4) ** 2
            if d_left <= 1.0 or d_right <= 1.0 or d_mid <= 1.0:
                # Flatten/indent center top under press plunger (x=15..22, y<=15)
                if 15 <= x <= 22 and y < 16:
                    continue
                bag_mask.add((x, y))

    for (x, y) in bag_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in bag_mask:
                is_edge = True
                break
        if is_edge and y < 24:
            c.put(x, y, white[0])
        else:
            # 3D pillow shading with top-left light and center compression folds
            if x <= 14:
                if y <= 17 and x <= 13:
                    col = white[6]
                elif y <= 20:
                    col = white[5]
                else:
                    col = white[4]
            elif x >= 23:
                if y <= 17 and x <= 24:
                    col = white[5]
                elif x <= 25 and y <= 20:
                    col = white[3]
                else:
                    col = white[1]
            else:
                # Compressed center under press block
                if y <= 17:
                    col = white[2]
                elif y <= 20:
                    col = white[5] if x < 19 else white[4]
                else:
                    col = white[3] if x < 20 else white[2]
            c.put(x, y, col)

    # Pleat creases & crushed herbal green moisture near bottom of bag
    c.put(14, 17, white[2])
    c.put(15, 18, white[2])
    c.put(16, 19, white[3])
    c.put(22, 17, white[1])
    c.put(21, 18, white[2])
    c.put(18, 17, white[1])
    c.put(18, 18, white[2])
    # Subtle herbal dampness where herbs are squeezed near rim/spout
    c.put(16, 22, moss[4])
    c.put(17, 23, moss[3])
    c.put(18, 23, green[4])
    c.put(19, 23, moss[3])
    c.put(20, 22, moss[4])
    c.put(13, 22, moss[5])

    # 6. Crock barrel body (y=23..41, x=8..29)
    for y in range(23, 42):
        if y <= 25:
            x0, x1 = 9, 28
        elif y <= 28:
            x0, x1 = 9, 28
        elif y <= 35:
            x0, x1 = 8, 29
        elif y <= 38:
            x0, x1 = 9, 28
        elif y <= 40:
            x0, x1 = 10, 27
        else:
            x0, x1 = 12, 25

        for x in range(x0, x1 + 1):
            # Keep upper back opening intact where herb bag is visible
            if y == 23 and 11 <= x <= 26:
                continue
            if y == 24 and 13 <= x <= 24:
                continue

            if x == x0 or x == x1 or y == 41 or (y == 40 and (x <= 11 or x >= 26)):
                c.put(x, y, green[0])
            else:
                rel = (x - x0) / float(x1 - x0)
                if rel < 0.14:
                    col = green[2]
                elif rel < 0.32:
                    col = green[3]
                elif rel < 0.56:
                    col = green[2]
                elif rel < 0.80:
                    col = green[1]
                else:
                    col = foliage[1]

                # Raised decorative horizontal ceramic rib at y=33..34
                if y == 33:
                    if rel < 0.38:
                        col = green[4]
                    elif rel < 0.65:
                        col = green[3]
                    else:
                        col = green[2]
                elif y == 35 and 0.1 < rel < 0.9:
                    col = green[1] if rel < 0.55 else foliage[1]

                c.put(x, y, col)

    # Ceramic specular gloss highlight along left belly of deep green crock
    c.vline(11, 27, 32, green[4])
    c.vline(12, 28, 31, green[5])
    c.put(11, 33, green[5])
    c.vline(11, 35, 37, green[4])

    # Front rolled ceramic rim (wrapping in front of herb bag on left & right of spout)
    for x in range(9, 29):
        ry = 23 if (x <= 10 or x >= 27) else (24 if (x <= 13 or x >= 24) else 25)
        if 15 <= x <= 22:
            continue  # Open for projecting pouring lip
        c.put(x, ry - 1, green[0])
        c.put(x, ry, green[4] if x < 16 else green[3])
        if x in (11, 12, 13):
            c.put(x, ry, green[5])
        c.put(x, ry + 1, green[2] if x < 16 else green[1])
        c.put(x, ry + 2, green[1] if x < 22 else green[0])

    # 7. Projecting pouring lip at front center (x=15..22, y=24..30)
    # Cast shadow beneath projecting lip onto crock front
    c.hline(16, 21, 31, green[0])
    c.hline(17, 20, 32, green[1])

    # Spout outer contour (jutting forward and downward in 3/4 view)
    c.hline(15, 22, 24, green[0])
    for y, (sx0, sx1) in enumerate([(15, 22), (15, 22), (15, 22), (16, 21), (16, 21), (17, 20)], start=25):
        for x in range(sx0, sx1 + 1):
            if x == sx0 or x == sx1 or y == 30:
                c.put(x, y, green[0])
            else:
                c.put(x, y, green[2] if x <= 18 else green[1])

    # Left & right raised lip walls of the spout (lit from top-left)
    c.vline(16, 24, 27, green[5])
    c.put(16, 28, green[4])
    c.vline(21, 24, 27, green[3])
    c.put(17, 29, green[4])
    c.put(18, 29, green[3])
    c.put(19, 29, green[3])
    c.put(20, 29, green[2])

    # Deep recessed pouring trough interior & glistening herbal extract bead
    for y in range(24, 29):
        for x in range(17, 21):
            if y == 28 and (x == 17 or x == 20):
                continue
            c.put(x, y, green[1] if x >= 19 else green[0])
    # Herbal liquid trickle inside pouring lip
    c.put(18, 25, green[3])
    c.put(18, 26, foliage[5])
    c.put(18, 27, foliage[6])
    c.put(19, 27, green[4])
    c.put(18, 28, green[5])

    # 8. Oak pressing plunger block under lever (x=14..22, y=10..16)
    c.rect(14, 10, 22, 16, wood[0])
    for y in range(11, 16):
        c.put(15, y, cedar[4])
        c.put(16, y, cedar[3])
        c.put(17, y, wood[4])
        c.put(18, y, wood[4])
        c.put(19, y, wood[3])
        c.put(20, y, wood[3])
        c.put(21, y, wood[2])
    # Shadow just beneath lever onto plunger top
    c.hline(15, 21, 11, wood[2])

    # 9. Broad oak lever (x=1..30, y=3..12, strict 3/4 with wide top plane + thick front face)
    for x in range(1, 31):
        # Gentle downward press angle from left to right (2px slope across 30px)
        y_off = (x - 1) // 13
        yt = 4 + y_off  # Top outline
        # Broad 3/4 top plane: 3px deep, front face: 3px tall
        if x == 1 or x == 30:
            c.vline(x, yt + 1, yt + 6, wood[0])
            continue
        if x == 2 or x == 29:
            c.put(x, yt, wood[0])
            c.put(x, yt + 1, cedar[4] if x == 2 else cedar[3])
            c.put(x, yt + 2, cedar[5] if x == 2 else cedar[4])
            c.put(x, yt + 3, cedar[4] if x == 2 else wood[4])
            c.put(x, yt + 4, wood[4] if x == 2 else wood[3])
            c.put(x, yt + 5, wood[3] if x == 2 else wood[2])
            c.put(x, yt + 6, wood[0])
            continue

        c.put(x, yt, wood[0])
        # Top plane of broad oak lever (3px visible depth)
        c.put(x, yt + 1, cedar[4] if (x % 7 != 0) else cedar[3])
        c.put(x, yt + 2, cedar[5] if x < 22 else cedar[4])
        # Bright front-top bevel edge catching top-left light
        c.put(x, yt + 3, cedar[6] if x < 16 else cedar[5])
        # Thick front vertical face of oak lever
        c.put(x, yt + 4, wood[4] if x < 21 else wood[3])
        c.put(x, yt + 5, wood[3] if x < 18 else wood[2])
        c.put(x, yt + 6, wood[2] if x < 14 else wood[1])
        c.put(x, yt + 7, wood[0])

    # Oak grain streaks across broad lever top and front
    c.hline(10, 15, 5, cedar[3])
    c.hline(19, 25, 6, cedar[3])
    c.hline(11, 17, 9, wood[2])
    c.hline(21, 26, 10, wood[1])

    # Front clevis cheek of left post & iron pivot bolt holding the lever
    c.rect(4, 6, 7, 11, wood[4])
    c.vline(3, 6, 11, wood[0])
    c.vline(8, 6, 11, wood[0])
    c.vline(4, 6, 11, cedar[4])
    c.vline(7, 6, 11, wood[2])
    c.hline(4, 7, 5, wood[0])
    c.hline(4, 7, 6, cedar[5])
    # Steel pivot pin head
    c.rect(5, 8, 6, 9, steel[4])
    c.put(5, 8, steel[6])
    c.put(6, 9, steel[2])

    return c.img


def draw_split_pigment_palette():
    c = PixelCanvas(48, 32)
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    red = RAMP["red"]
    yellow = RAMP["yellow"]
    blue = RAMP["blue"]
    ink = RAMP["ink"]

    # Precompute smooth 3/4 kidney top-plane bounds y_top(x), y_bot(x) for x in 2..45
    top_bounds = {}
    for x in range(2, 46):
        u = (x - 23.5) / 21.6
        u_clamped = max(-0.995, min(0.995, u))
        rad = math.sqrt(max(0.0, 1.0 - u_clamped * u_clamped))
        yt = int(round(11.3 - 7.3 * rad))
        # Kidney front indentation centered near x=22.5
        notch = 4.6 * math.exp(-((u + 0.04) / 0.34) ** 2)
        yb = int(round(11.5 + 7.5 * rad - notch))
        if yb < yt + 2:
            yb = yt + 2
        top_bounds[x] = (yt, yb)

    # 1. Contact shadows under each of the three stubby legs (distinct tripod reading)
    # Back-center leg shadow (x=20..27, y=24..25)
    c.hline(20, 27, 25, ink[0])
    c.hline(21, 26, 26, ink[1])
    # Front-left leg shadow (x=6..14, y=28..29)
    c.hline(6, 14, 28, ink[0])
    c.hline(7, 13, 29, ink[1])
    # Front-right leg shadow (x=33..41, y=28..29)
    c.hline(33, 41, 28, ink[0])
    c.hline(34, 40, 29, ink[1])

    # 2. Three stubby oak legs
    # Leg B: Back-center leg peeking beneath the kidney arch (x=21..26, y=18..25)
    for y in range(18, 25):
        c.put(21, y, wood[0])
        c.put(26, y, wood[0])
        c.put(22, y, wood[3] if y > 20 else wood[2])
        c.put(23, y, wood[2])
        c.put(24, y, wood[2] if y > 21 else wood[1])
        c.put(25, y, wood[1])
    c.hline(22, 25, 25, wood[0])

    # Leg A: Front-left stubby leg (x=7..13, y=21..28)
    for y in range(21, 28):
        c.put(7, y, wood[0])
        c.put(13, y, wood[0])
        c.put(8, y, cedar[4] if y > 22 else wood[3])
        c.put(9, y, wood[4] if y > 22 else wood[3])
        c.put(10, y, wood[4] if y > 23 else wood[3])
        c.put(11, y, wood[3])
        c.put(12, y, wood[2])
    c.hline(8, 12, 28, wood[0])
    c.put(7, 27, TRANSPARENT)
    c.put(13, 27, TRANSPARENT)
    c.put(8, 27, wood[0])
    c.put(12, 27, wood[0])

    # Leg C: Front-right stubby leg (x=34..40, y=21..28)
    for y in range(21, 28):
        c.put(34, y, wood[0])
        c.put(40, y, wood[0])
        c.put(35, y, wood[4] if y > 22 else wood[3])
        c.put(36, y, wood[4] if y > 23 else wood[3])
        c.put(37, y, wood[3])
        c.put(38, y, wood[2])
        c.put(39, y, wood[1])
    c.hline(35, 39, 28, wood[0])
    c.put(34, 27, TRANSPARENT)
    c.put(40, 27, TRANSPARENT)
    c.put(35, 27, wood[0])
    c.put(39, 27, wood[0])

    # 3. Thick oak slab front vertical face (4px thickness below y_bot)
    slab_thick = 4
    for x in range(2, 46):
        yt, yb = top_bounds[x]
        if x == 2 or x == 45:
            c.vline(x, yt, yb + slab_thick - 1, wood[0])
            continue
        for dy in range(1, slab_thick + 1):
            y = yb + dy
            if dy == slab_thick:
                c.put(x, y, wood[0])
            else:
                # Shade front thickness: lit on left lobe & right-lobe left curve, darker in notch & far right
                if x < 16:
                    col = wood[4] if dy == 1 else (wood[3] if x < 13 else wood[2])
                elif x < 28:
                    # Concave kidney bay
                    col = wood[2] if x < 23 else wood[3]
                    if dy == 3:
                        col = wood[1] if x < 23 else wood[2]
                elif x < 37:
                    col = wood[4] if dy == 1 else wood[3]
                else:
                    col = wood[2] if dy < 3 else wood[1]
                c.put(x, y, col)

    # 4. Kidney-shaped oak top plane
    top_mask = set()
    for x in range(2, 46):
        yt, yb = top_bounds[x]
        for y in range(yt, yb + 1):
            top_mask.add((x, y))

    for (x, y) in top_mask:
        yt, yb = top_bounds[x]
        if x == 2 or x == 45 or y == yt:
            c.put(x, y, wood[0])
        elif (x - 1, y) not in top_mask or (x + 1, y) not in top_mask:
            c.put(x, y, wood[0])
        elif y == yb:
            # Front bevel highlight where top plane meets front vertical face
            if x < 17:
                c.put(x, y, cedar[5])
            elif x < 27:
                c.put(x, y, cedar[4])
            elif x < 39:
                c.put(x, y, cedar[5])
            else:
                c.put(x, y, cedar[3])
        elif y == yt + 1 and x < 32:
            # Top-left back rim light
            c.put(x, y, cedar[5] if x < 20 else cedar[4])
        else:
            # Warm oak wood plank surface with longitudinal grain
            base = cedar[4] if (x + y * 2) < 42 else cedar[3]
            if x > 38:
                base = wood[4]
            # Subtle horizontal oak grain lines
            if y in (7, 11, 15) and (x + y) % 4 != 0:
                base = cedar[3] if base == cedar[4] else wood[4]
            elif y in (9, 13) and (x % 6 in (1, 2, 3)) and x < 34:
                base = cedar[5]
            c.put(x, y, base)

    # 5. Broad thumbhole at left end (centered at cx=10.5, cy=12.0, rx=3.8, ry=2.6)
    hole_mask = set()
    for y in range(8, 17):
        for x in range(5, 17):
            dx = (x - 10.5) / 3.7
            dy = (y - 12.0) / 2.5
            if dx * dx + dy * dy <= 1.0:
                hole_mask.add((x, y))

    # Outline & rim highlight around thumbhole on top plane
    for (x, y) in list(hole_mask):
        is_rim = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in hole_mask:
                is_rim = True
                # Catch light on lower-right outer lip of thumbhole
                if ny > y or nx > x:
                    if (nx, ny) in top_mask and ny < top_bounds[nx][1]:
                        c.put(nx, ny, cedar[6] if ny > y else cedar[5])
        if is_rim:
            c.put(x, y, wood[0])
        else:
            # Inside the hole: upper portion shows inner vertical thickness of the oak slab;
            # bottom sliver cuts cleanly through to transparent air!
            dx_b = (x - 10.5) / 3.7
            dy_b = (y - (12.0 + 3.1)) / 2.5
            if dx_b * dx_b + dy_b * dy_b > 1.0:
                # Inner vertical oak wall of the thumbhole
                if dy_b * dy_b + dx_b * dx_b > 0.72 and y >= 12:
                    c.put(x, y, wood[0])  # Bottom edge of inner hole wall
                else:
                    c.put(x, y, wood[2] if x <= 10 else wood[3])
            else:
                c.put(x, y, TRANSPARENT)

    # 6. Three thick pools of pigment across the top (raised 3D viscous impasto pools)
    def draw_pigment_pool(cx, cy, rx, ry, lobe_x, lobe_y, ramp):
        pool = set()
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                d1 = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                d2 = ((x - lobe_x) / (rx * 0.65)) ** 2 + ((y - lobe_y) / (ry * 0.68)) ** 2
                if (d1 <= 1.0 or d2 <= 1.0) and (x, y) in top_mask:
                    pool.add((x, y))

        # Subtle 1px drop shadow on oak surface to bottom-right of thick pigment mound
        for (x, y) in pool:
            if (x + 1, y + 1) not in pool and (x + 1, y + 1) in top_mask:
                yt, yb = top_bounds[x + 1]
                if yt < y + 1 < yb:
                    c.put(x + 1, y + 1, wood[3])

        for (x, y) in pool:
            is_border = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in pool:
                    is_border = True
                    break
            if is_border:
                # Material-specific darkest ramp outline
                c.put(x, y, ramp[0])
            else:
                nx_rel = (x - cx) / rx
                ny_rel = (y - cy) / ry
                light_val = -0.65 * nx_rel - 0.75 * ny_rel
                if light_val > 0.35:
                    col = ramp[4]
                elif light_val > -0.05:
                    col = ramp[3]
                elif light_val > -0.45:
                    col = ramp[2]
                else:
                    col = ramp[1]
                c.put(x, y, col)

        # Glossy wet specular ridge & thick swirl highlight
        hx = int(round(cx - rx * 0.32))
        hy = int(round(cy - ry * 0.28))
        c.put(hx, hy, ramp[5])
        c.put(hx + 1, hy, ramp[5])
        c.put(hx, hy + 1, ramp[4])
        c.put(int(round(cx + 1)), int(round(cy)), ramp[4])

    # Pool 1: Thick Vermilion Red pool (center-left)
    draw_pigment_pool(19.5, 8.6, 4.1, 2.7, 21.5, 9.5, red)
    # Pool 2: Thick Ochre Gold pool (upper-center)
    draw_pigment_pool(28.8, 7.8, 4.1, 2.6, 26.8, 8.5, yellow)
    # Pool 3: Thick Ultramarine Blue pool (right lobe)
    draw_pigment_pool(37.8, 10.8, 4.3, 2.9, 36.2, 12.0, blue)

    return c.img


def draw_potion_bottle_lamp():
    c = PixelCanvas(32, 32)
    orange = RAMP["orange"]
    yellow = RAMP["yellow"]
    red = RAMP["red"]
    cream = RAMP["cream"]
    straw = RAMP["straw"]
    wood = RAMP["wood"]
    kuro = RAMP["kuro"]
    white = RAMP["white"]
    ink = RAMP["ink"]

    # 1. Contact shadow beneath black iron shoe
    c.hline(4, 27, 29, ink[0])
    c.hline(7, 24, 30, ink[1])

    # 2. Black iron shoe - back collar & base sole (drawn partially behind, then wrapped in front)
    # Flared iron sole foot (x=3..28, y=25..28, slightly projecting rounded toe at front y=28..29)
    c.fill_ellipse(15.5, 26.8, 12.6, 2.4, kuro[0])
    c.fill_ellipse(15.5, 26.3, 11.6, 1.8, kuro[3])
    # Top-left rim highlight on flared iron sole ledge
    for x in range(4, 15):
        if c.get(x, 25) != TRANSPARENT:
            c.put(x, 25, kuro[5] if x < 10 else kuro[4])
    for x in range(4, 28):
        if c.get(x, 28) != TRANSPARENT and 6 <= x <= 25:
            c.put(x, 28, kuro[0])
        if c.get(x, 27) != TRANSPARENT and 5 <= x <= 26:
            c.put(x, 27, kuro[2] if x < 14 else (kuro[1] if x < 22 else kuro[0]))

    # 3. Flattened amber flask body (x=5..26, y=11..24)
    # Wide cushion-shaped front silhouette + narrow right edge bevel showing flattened depth
    flask_mask = set()
    for y in range(11, 25):
        if y == 11:
            x0, x1 = 9, 22
        elif y == 12:
            x0, x1 = 7, 24
        elif y == 13:
            x0, x1 = 6, 25
        elif 14 <= y <= 21:
            x0, x1 = 5, 26
        elif y == 22:
            x0, x1 = 6, 25
        else:
            x0, x1 = 7, 24
        for x in range(x0, x1 + 1):
            flask_mask.add((x, y))

    for (x, y) in flask_mask:
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in flask_mask:
                is_outline = True
                break
        if is_outline:
            c.put(x, y, orange[0])
            continue

        # Narrow flattened right side-wall plane (x >= 23) separated by bevel ridge at x=22
        if x >= 24:
            c.put(x, y, orange[1])
            continue
        if x == 23:
            c.put(x, y, orange[1] if y >= 15 else orange[2])
            continue

        # 3/4 Top shoulder plane of flattened flask (y=12..14): wide shallow oval shoulder
        if y <= 14:
            if x < 13:
                col = orange[4] if y <= 13 else orange[3]
            elif x < 19:
                col = orange[3]
            else:
                col = orange[2]
            c.put(x, y, col)
        elif y <= 17:
            # Upper chamber above the oil line: deeper smoky amber glass for crisp oil-line contrast
            if y == 16 and 9 <= x <= 21:
                # Subtle 3/4 rear meniscus rim of the oil surface seen through front glass
                col = orange[3] if x < 17 else orange[2]
            else:
                col = orange[2] if x < 14 else orange[1]
            c.put(x, y, col)
        else:
            # Lower chamber filled with glowing golden-amber lamp oil (y >= 18)
            if x < 11:
                col = orange[4]
            elif x < 17:
                col = orange[4] if y <= 20 else orange[3]
            elif x < 21:
                col = orange[3]
            else:
                col = orange[2]
            c.put(x, y, col)

    # Submerged broad wick shadow faintly visible dipping into the oil inside flask
    for y in range(13, 18):
        c.put(15, y, orange[2])
        c.put(16, y, orange[1])
    c.put(15, 19, yellow[3])
    c.put(15, 20, orange[3])

    # Crisp glass shoulder highlight (top-left light + warm flame reflection) and side bevel ridge
    c.put(8, 13, yellow[5])
    c.put(9, 13, orange[5])
    c.put(7, 14, orange[5])
    c.put(7, 15, orange[4])
    c.put(7, 16, orange[3])
    # Narrow flattened side-bevel highlight edge at x=22
    c.vline(22, 14, 21, orange[2])
    c.put(22, 18, yellow[4])

    # BRIGHT OIL LINE across the broad front face of the flattened flask (y=17..18)
    c.put(6, 17, yellow[4])
    c.put(7, 17, yellow[5])
    for x in range(8, 22):
        c.put(x, 18, yellow[5] if x < 18 else yellow[4])
        # Luminous meniscus glow immediately below the bright oil line
        c.put(x, 19, orange[5] if x < 15 else orange[4])
    c.put(22, 17, yellow[4])
    c.put(23, 17, orange[4])

    # 4. Black iron shoe - snug fitted front cradle collar & boot body (y=21..28)
    # Wraps around lower third of flattened flask with dipped front shoe opening
    for x in range(5, 27):
        # Dipped front collar curve (higher at sides y=21, dipping to y=23 across front center)
        if x in (5, 26):
            y_rim = 21
        elif x in (6, 7, 24, 25):
            y_rim = 22
        else:
            y_rim = 23

        c.put(x, y_rim, kuro[0])
        if 6 <= x <= 25:
            # Top metallic bevel of iron shoe collar catching light & oil glow
            c.put(x, y_rim + 1, kuro[5] if x < 13 else (kuro[4] if x < 20 else kuro[3]))
            for y in range(y_rim + 2, 28):
                if x == 5 or x == 26:
                    c.put(x, y, kuro[0])
                elif x < 10:
                    c.put(x, y, kuro[3])
                elif x < 18:
                    c.put(x, y, kuro[2])
                elif x < 23:
                    c.put(x, y, kuro[1])
                else:
                    c.put(x, y, kuro[0])

    # Outer left/right outlines & projecting iron shoe sole edge
    c.vline(5, 21, 26, kuro[0])
    c.vline(26, 21, 26, kuro[0])
    c.hline(4, 27, 26, kuro[4])
    c.hline(17, 27, 26, kuro[2])
    c.put(3, 26, kuro[0])
    c.put(28, 26, kuro[0])
    c.put(3, 27, kuro[0])
    c.put(28, 27, kuro[0])
    for x in range(4, 28):
        c.put(x, 27, kuro[3] if x < 12 else (kuro[2] if x < 20 else kuro[1]))
    c.hline(4, 27, 28, kuro[0])

    # Forged iron rivets along the shoe collar
    c.put(9, 25, kuro[6])
    c.put(15, 25, kuro[5])
    c.put(21, 25, kuro[4])

    # 5. Wide flattened flask mouth / glass lip collar (x=10..21, y=8..12)
    c.fill_ellipse(15.5, 10.0, 6.0, 2.2, orange[0])
    c.fill_ellipse(15.5, 10.0, 5.0, 1.4, orange[2])
    # Dark mouth opening behind/around wick
    c.hline(12, 19, 9, orange[0])
    c.hline(12, 19, 10, orange[1])
    # Front glass mouth rim glowing warmly from the flame overhead
    c.hline(11, 20, 11, orange[5])
    c.hline(13, 18, 11, yellow[5])
    c.hline(12, 19, 12, orange[3])
    c.put(10, 10, orange[4])
    c.put(21, 10, orange[2])

    # 6. Broad flat woven ribbon wick emerging from mouth (x=12..19, y=7..10)
    for x in range(12, 20):
        c.put(x, 10, cream[3] if x % 2 == 0 else straw[3])
        c.put(x, 9, cream[4] if x < 17 else straw[2])
        # Charred glowing upper wick edge where flame ignites
        c.put(x, 8, wood[1] if x % 2 == 0 else red[2])
    c.put(11, 9, wood[0])
    c.put(20, 9, wood[0])

    # 7. Broad burning flame rising from the broad wick (x=11..20, y=1..8)
    # Warm dark-crimson/amber self-outline around flame mantle
    flame_rows = {
        1: (15, 15),
        2: (14, 16),
        3: (13, 18),
        4: (12, 19),
        5: (11, 20),
        6: (11, 20),
        7: (11, 20),
    }
    for y, (fx0, fx1) in flame_rows.items():
        for x in range(fx0, fx1 + 1):
            if x == fx0 or x == fx1 or y == 1 or (y == 2 and x == 16) or (y == 3 and x == 18):
                c.put(x, y, orange[2] if y <= 3 else red[2])
            else:
                c.put(x, y, orange[4])

    # Secondary flicker tip on right side of broad flame
    c.put(18, 2, orange[2])
    c.put(17, 3, orange[4])

    # Inner golden & white-hot core of the broad flame
    c.hline(13, 18, 7, yellow[5])
    c.hline(14, 17, 7, white[6])
    c.hline(12, 19, 6, yellow[4])
    c.hline(13, 18, 6, yellow[5])
    c.hline(14, 17, 6, white[6])
    c.hline(13, 18, 5, yellow[4])
    c.hline(14, 16, 5, yellow[5])
    c.put(15, 5, white[6])
    c.hline(13, 17, 4, yellow[4])
    c.hline(14, 16, 4, yellow[5])
    c.put(14, 3, yellow[4])
    c.put(15, 3, yellow[5])
    c.put(15, 2, yellow[4])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-herbal-bath-press", (32, 48), draw_herbal_bath_press()),
        ("fa-split-pigment-palette", (48, 32), draw_split_pigment_palette()),
        ("fa-potion-bottle-lamp", (32, 32), draw_potion_bottle_lamp()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()