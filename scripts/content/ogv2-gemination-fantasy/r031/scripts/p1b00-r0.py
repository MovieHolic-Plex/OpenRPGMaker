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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / ry
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                if dx * dx + dy * dy <= 1.0:
                    self.px[x, y] = col


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_palace_wig_stand() -> Image.Image:
    c = Canvas(32, 48)
    W = PAL["wood"]
    WH = PAL["white"]
    PAV = PAL["pavement"]
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow beneath circular base
    c.ellipse(15.5, 44.3, 10.6, 2.5, PAV[0])
    c.ellipse(15.5, 44.2, 8.6, 1.8, INK[0])

    # 2. Stepped circular walnut pedestal base in 3/4 top-down view
    # Lower rim thickness (extruded elliptical cylinder)
    for cy_off in (42.2, 41.4, 40.5):
        c.ellipse(15.5, cy_off, 9.6, 2.7, W[0])
    # Vertical front edge of walnut base disk
    for y in range(41, 44):
        for x in range(7, 25):
            if c.get(x, y) == W[0]:
                # Keep bottom/outer 1px outline
                if c.get(x, y + 1) in (CLEAR, PAV[0], INK[0]) or c.get(x - 1, y) in (CLEAR, PAV[0], INK[0]) or c.get(x + 1, y) in (CLEAR, PAV[0], INK[0]):
                    continue
                if x <= 9:
                    c.put(x, y, W[3])
                elif x <= 13:
                    c.put(x, y, W[4])
                elif x <= 17:
                    c.put(x, y, W[3])
                elif x <= 21:
                    c.put(x, y, W[2])
                else:
                    c.put(x, y, W[1])

    # Visible top plane of walnut pedestal base
    c.ellipse(15.5, 40.2, 9.6, 2.6, W[0])
    for y in range(38, 43):
        for x in range(7, 25):
            dy = (y - 40.2) / 1.95
            dx = (x - 15.5) / 8.7
            if dx * dx + dy * dy <= 1.0:
                # Top-left directional lighting across circular wood top plane
                val = -dx * 0.65 - dy * 0.45
                if val > 0.35:
                    col = W[6] if (y == 39 and 9 <= x <= 12) else W[5]
                elif val > -0.05:
                    col = W[4]
                elif val > -0.45:
                    col = W[3]
                else:
                    col = W[2]
                c.put(x, y, col)

    # Upper stepped collar ring on base top
    c.ellipse(15.5, 39.2, 5.4, 1.7, W[1])
    c.ellipse(15.5, 38.7, 5.2, 1.5, W[0])
    for y in range(38, 40):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.4
            dy = (y - 38.7) / 1.05
            if dx * dx + dy * dy <= 1.0:
                if x <= 13:
                    c.put(x, y, W[5])
                elif x <= 16:
                    c.put(x, y, W[4])
                elif x <= 18:
                    c.put(x, y, W[3])
                else:
                    c.put(x, y, W[2])

    # 3. Tall turned walnut baluster shaft & slender neck inside open wig gap
    # Profile tuple: (y, half_width) centered around 15.5 -> spans [16-hw .. 15+hw]
    shaft_profile = [
        (38, 3),
        (37, 3),
        (36, 2),
        (35, 3),
        (34, 4),
        (33, 4),
        (32, 4),
        (31, 3),
        (30, 2),
        (29, 2),
        (28, 3),
    ]
    for y, hw in shaft_profile:
        xL = 16 - hw
        xR = 15 + hw
        c.put(xL, y, W[0])
        c.put(xR, y, W[0])
        span = xR - xL - 1
        for i in range(span):
            x = xL + 1 + i
            t = i / max(1, span - 1)
            if y in (32, 28):
                # Upper shoulders of turned urn & collar catch top-left light
                if t < 0.35:
                    col = W[6] if (y == 32 and i == 1) else W[5]
                elif t < 0.7:
                    col = W[4]
                else:
                    col = W[2]
            elif y in (35, 37):
                # Lower curve of turned urn shaded darker
                if t < 0.35:
                    col = W[3]
                elif t < 0.7:
                    col = W[2]
                else:
                    col = W[1]
            else:
                if t < 0.25:
                    col = W[5]
                elif t < 0.55:
                    col = W[4]
                elif t < 0.8:
                    col = W[3]
                else:
                    col = W[2]
            c.put(x, y, col)

    # Slender turned neck (x = 14..17, 4px wide) rising through the open gap beneath the fringe
    # Leaves clear open transparent gaps at x = 11..13 (left) and x = 18..20 (right)
    for y in range(13, 28):
        c.put(14, y, W[0])
        c.put(17, y, W[0])
        if y <= 15:
            # Cast shadow directly beneath the overhanging white fringe
            c.put(15, y, W[2])
            c.put(16, y, W[1])
        elif y == 20:
            # Subtle turned ring highlight on neck
            c.put(15, y, W[6])
            c.put(16, y, W[4])
        elif y == 21:
            c.put(15, y, W[3])
            c.put(16, y, W[2])
        else:
            c.put(15, y, W[5])
            c.put(16, y, W[3])

    # 4. Powdered white court wig (3/4 top-down crown dome, front fringe, 3 broad rolls per side)
    # Upper 3/4 crown top plane (y = 2..12, x = 4..27)
    crown_rows = {
        2: (9, 22),
        3: (7, 24),
        4: (5, 26),
        5: (4, 27),
        6: (4, 27),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (3, 28),
    }
    for y, (xL, xR) in crown_rows.items():
        for x in range(xL, xR + 1):
            is_edge = (x == xL or x == xR or y == 2)
            if y == 3 and (x in (7, 8, 23, 24)):
                is_edge = True
            if y == 4 and (x in (5, 6, 25, 26)):
                is_edge = True
            if y == 5 and (x in (4, 27)):
                is_edge = True
            if y == 7 and (x in (3, 28)):
                is_edge = True
            if is_edge:
                c.put(x, y, WH[0])
            else:
                # Pillowy twin-lobed powdered hair top plane
                if y == 2:
                    c.put(x, y, WH[0])
                else:
                    dx = (x - 15.5) / 12.0
                    dy = (y - 6.5) / 5.0
                    # Subtle center hair part valley along x = 15..16 near top-back
                    if x in (15, 16) and 3 <= y <= 7:
                        c.put(x, y, WH[0] if y == 3 else (WH[3] if y <= 5 else WH[4]))
                    elif dx < -0.05:
                        # Left lobe catches strong top-left light
                        if 4 <= y <= 7 and 7 <= x <= 13:
                            c.put(x, y, WH[6])
                        elif y <= 8 and x >= 5:
                            c.put(x, y, WH[5])
                        else:
                            c.put(x, y, WH[4])
                    else:
                        # Right lobe gently shaded
                        if 4 <= y <= 6 and 17 <= x <= 21:
                            c.put(x, y, WH[6] if (y == 4 and x <= 19) else WH[5])
                        elif x <= 23 and y <= 8:
                            c.put(x, y, WH[4])
                        elif x <= 25:
                            c.put(x, y, WH[3])
                        else:
                            c.put(x, y, WH[2])

    # Subtle powder texture flecks on crown top plane
    for px_x, px_y, col in [
        (6, 6, WH[5]), (9, 8, WH[5]), (12, 5, WH[5]),
        (19, 6, WH[5]), (22, 5, WH[4]), (24, 8, WH[2]),
    ]:
        c.put(px_x, px_y, col)

    # Sculpted front fringe / brow roll (y = 9..14, x = 10..21) above open gap
    # Crease separating 3/4 crown top surface from puffed front fringe
    c.hline(11, 14, 9, WH[3])
    c.hline(15, 20, 9, WH[2])
    # Puffed fringe highlight & curve
    c.hline(10, 15, 10, WH[6])
    c.hline(16, 19, 10, WH[5])
    c.hline(20, 21, 10, WH[4])

    c.hline(10, 14, 11, WH[5])
    c.hline(15, 19, 11, WH[4])
    c.hline(20, 21, 11, WH[3])

    c.hline(10, 13, 12, WH[4])
    c.hline(14, 18, 12, WH[3])
    c.hline(19, 21, 12, WH[2])

    # Crisp arched bottom outline of the fringe (leaving open gap beneath y = 13/14!)
    c.hline(12, 19, 13, WH[0])
    c.put(11, 13, WH[2])
    c.put(20, 13, WH[1])
    c.put(11, 14, WH[0])
    c.put(20, 14, WH[0])

    # Three broad horizontal cylindrical rolls on EITHER side (left: x = 2..10, right: x = 21..29)
    for roll_idx in range(3):
        y0 = 12 + roll_idx * 5  # y0 = 12, 17, 22 (each roll is 5px tall)
        is_last = (roll_idx == 2)

        # --- LEFT SIDE BROAD ROLL (x = 2..10, 9px wide) ---
        x_out_bulge = 3 if is_last else 2
        x_out_indent = 4 if is_last else 3
        for dy in range(5):
            y = y0 + dy
            if dy == 0:
                c.put(x_out_indent, y, WH[0])
                c.hline(x_out_indent + 1, 8, y, WH[4] if roll_idx == 0 else WH[3])
                c.put(9, y, WH[3])
                c.put(10, y, WH[0])
            elif dy == 1:
                c.put(x_out_bulge, y, WH[0])
                c.put(x_out_bulge + 1, y, WH[5])
                c.hline(x_out_bulge + 2, 8, y, WH[6])
                c.put(9, y, WH[5])
                c.put(10, y, WH[0])
            elif dy == 2:
                c.put(x_out_bulge, y, WH[0])
                c.hline(x_out_bulge + 1, 7, y, WH[5])
                c.put(8, y, WH[2])  # Subtle inner curl spiral dimple
                c.put(9, y, WH[4])
                c.put(10, y, WH[0])
            elif dy == 3:
                c.put(x_out_bulge, y, WH[0])
                c.hline(x_out_bulge + 1, 7, y, WH[3])
                c.put(8, y, WH[2])
                c.put(9, y, WH[2])
                c.put(10, y, WH[0])
            elif dy == 4:
                if is_last:
                    c.hline(x_out_indent, 9, y, WH[0])
                else:
                    c.put(x_out_indent, y, WH[0])
                    c.hline(x_out_indent + 1, 8, y, WH[1])
                    c.put(9, y, WH[0])
                    # Clear outer notch pixel so silhouette visibly scallops into 3 distinct rolls
                    c.put(x_out_bulge, y, CLEAR)
                    c.put(10, y, CLEAR)

        # --- RIGHT SIDE BROAD ROLL (x = 21..29, 9px wide, shaded slightly cooler) ---
        rx_out_bulge = 28 if is_last else 29
        rx_out_indent = 27 if is_last else 28
        for dy in range(5):
            y = y0 + dy
            if dy == 0:
                c.put(21, y, WH[0])
                c.put(22, y, WH[3])
                c.hline(23, rx_out_indent - 1, y, WH[3] if roll_idx == 0 else WH[2])
                c.put(rx_out_indent, y, WH[0])
            elif dy == 1:
                c.put(21, y, WH[0])
                c.put(22, y, WH[4])
                c.hline(23, rx_out_bulge - 2, y, WH[5])
                c.put(rx_out_bulge - 1, y, WH[4])
                c.put(rx_out_bulge, y, WH[0])
            elif dy == 2:
                c.put(21, y, WH[0])
                c.put(22, y, WH[3])
                c.put(23, y, WH[1])  # Matching inner curl spiral dimple
                c.hline(24, rx_out_bulge - 2, y, WH[4])
                c.put(rx_out_bulge - 1, y, WH[3])
                c.put(rx_out_bulge, y, WH[0])
            elif dy == 3:
                c.put(21, y, WH[0])
                c.put(22, y, WH[2])
                c.hline(23, rx_out_bulge - 2, y, WH[2])
                c.put(rx_out_bulge - 1, y, WH[1])
                c.put(rx_out_bulge, y, WH[0])
            elif dy == 4:
                if is_last:
                    c.hline(22, rx_out_indent, y, WH[0])
                else:
                    c.put(21, y, CLEAR)
                    c.put(22, y, WH[0])
                    c.hline(23, rx_out_indent - 1, y, WH[1])
                    c.put(rx_out_indent, y, WH[0])
                    c.put(rx_out_bulge, y, CLEAR)

    return c.img


def draw_royal_sleigh_bed() -> Image.Image:
    c = Canvas(48, 32)
    W = PAL["wood"]
    B = PAL["blue"]
    Y = PAL["yellow"]
    CR = PAL["cream"]
    PAV = PAL["pavement"]
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow beneath bed and sleigh feet
    c.hline(5, 42, 27, PAV[0])
    c.hline(3, 44, 28, PAV[0])
    c.hline(5, 42, 29, PAV[0])
    c.hline(6, 41, 27, INK[0])
    c.hline(5, 42, 28, INK[0])

    # 2. Rear walnut bed rail (y = 7..9, x = 9..38) framing back of 3/4 top plane
    c.hline(9, 38, 7, W[0])
    c.hline(9, 25, 8, W[5])
    c.hline(26, 38, 8, W[4])
    c.hline(9, 38, 9, W[2])

    # 3. Mattress / royal linen top plane (y = 10..17, x = 11..36)
    for y in range(10, 18):
        for x in range(11, 37):
            if y == 10:
                col = CR[4]
            elif y in (11, 12):
                col = CR[6] if x <= 25 else CR[5]
            elif y in (13, 14, 15):
                col = CR[5] if x <= 29 else CR[4]
            elif y == 16:
                col = CR[4]
            else:
                col = CR[3]
            c.put(x, y, col)

    # Subtle quilted linen tufts and bolster cast shadows on mattress top plane
    for tx, ty in [(16, 12), (21, 14), (26, 12), (31, 14), (18, 15), (28, 15)]:
        c.put(tx, ty, CR[4])
        c.put(tx + 1, ty, CR[6] if ty <= 13 else CR[5])
    for y in range(10, 18):
        c.put(12, y, CR[2] if y >= 14 else CR[3])
        c.put(13, y, CR[3] if y >= 15 else CR[4])
        c.put(35, y, CR[3])

    # 4. Upward-curled walnut scroll ends (3/4 top-down curved hoods + sleigh outer profiles)
    # Left walnut scroll hood (x = 1..9, y = 3..12)
    c.hline(4, 7, 3, W[0])
    c.put(3, 4, W[0])
    c.hline(4, 7, 4, W[5])
    c.put(8, 4, W[0])

    c.put(2, 5, W[0])
    c.hline(3, 4, 5, W[5])
    c.hline(5, 7, 5, W[6])
    c.put(8, 5, W[4])
    c.put(9, 5, W[0])

    c.put(2, 6, W[0])
    c.put(3, 6, W[5])
    c.hline(4, 7, 6, W[6])
    c.put(8, 6, W[3])
    c.put(9, 6, W[0])

    for y in range(7, 11):
        c.put(1, y, W[0])
        c.put(2, y, W[4] if y >= 9 else W[5])
        for x in range(3, 8):
            if y == 7:
                c.put(x, y, W[5])
            elif y == 8:
                c.put(x, y, W[6] if x <= 5 else W[5])
            elif y == 9:
                c.put(x, y, W[4])
            else:
                c.put(x, y, W[2])  # Crease right behind front gilded scroll crest
        if y == 7:
            c.put(8, y, W[0])

    # Right walnut scroll hood (x = 38..46, y = 3..12, mirrored geometry, top-left lighting)
    c.hline(40, 43, 3, W[0])
    c.put(39, 4, W[0])
    c.hline(40, 43, 4, W[4])
    c.put(44, 4, W[0])

    c.put(38, 5, W[0])
    c.put(39, 5, W[5])
    c.hline(40, 43, 5, W[4])
    c.put(44, 5, W[3])
    c.put(45, 5, W[0])

    c.put(38, 6, W[0])
    c.hline(39, 41, 6, W[5])
    c.hline(42, 44, 6, W[3])
    c.put(45, 6, W[0])

    for y in range(7, 11):
        if y == 7:
            c.put(39, y, W[0])
        for x in range(40, 45):
            if y in (7, 8):
                c.put(x, y, W[4] if x <= 42 else W[3])
            elif y == 9:
                c.put(x, y, W[3])
            else:
                c.put(x, y, W[2])
        c.put(45, y, W[2])
        c.put(46, y, W[0])

    # Outer sleigh curve profiles and deep front walnut fascia body (y = 11..28)
    left_outer_x = {
        11: 1, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1,
        17: 2, 18: 2, 19: 2, 20: 2,
        21: 3, 22: 3, 23: 3, 24: 4, 25: 4,
    }
    for y, xL in left_outer_x.items():
        xR = 47 - xL
        # Fill full walnut body across below y=19, or scroll cheeks on sides for y=11..18
        if y <= 18:
            c.put(xL, y, W[0])
            for x in range(xL + 1, 6):
                c.put(x, y, W[4] if x <= xL + 2 else W[3])
            c.put(xR, y, W[0])
            for x in range(42, xR):
                c.put(x, y, W[2] if x < xR - 1 else W[1])
        else:
            c.put(xL, y, W[0])
            c.put(xR, y, W[0])
            for x in range(xL + 1, xR):
                if y == 20:
                    col = W[1]  # Cast shadow directly beneath continuous gilded edge
                elif y == 25:
                    col = W[2] if x < 28 else W[1]
                else:
                    if x < 11:
                        col = W[4] if x <= 7 else W[3]
                    elif x > 36:
                        col = W[2] if x <= 40 else W[1]
                    else:
                        col = W[3]
                c.put(x, y, col)

    # Carved recessed Empire panel on the deep walnut side panel (x = 11..36, y = 21..24)
    c.hline(11, 36, 21, W[1])
    c.vline(11, 21, 23, W[1])
    for y in (22, 23):
        for x in range(12, 36):
            if y == 22 and 14 <= x <= 23:
                c.put(x, y, W[4])
            elif x <= 28:
                c.put(x, y, W[3])
            else:
                c.put(x, y, W[2])
    c.hline(12, 26, 24, W[5])
    c.hline(27, 36, 24, W[4])
    c.vline(36, 22, 24, W[4])

    # Bottom walnut outline & integrated Empire sleigh bracket feet (y = 26..28)
    c.hline(11, 36, 26, W[0])
    # Left sleigh foot (x = 4..10, y = 26..28)
    c.put(4, 26, W[0])
    c.hline(5, 9, 26, W[3])
    c.put(10, 26, W[2])
    c.put(11, 26, W[0])
    c.put(4, 27, W[0])
    c.hline(5, 8, 27, W[4])
    c.put(9, 27, W[2])
    c.put(10, 27, W[0])
    c.hline(5, 9, 28, W[0])

    # Right sleigh foot (x = 37..43, y = 26..28)
    c.put(36, 26, W[0])
    c.put(37, 26, W[2])
    c.hline(38, 42, 26, W[2])
    c.put(43, 26, W[0])
    c.put(37, 27, W[0])
    c.hline(38, 41, 27, W[2])
    c.put(42, 27, W[1])
    c.put(43, 27, W[0])
    c.hline(38, 42, 28, W[0])

    # 5. Cylindrical blue bolsters tucked inside BOTH upward-curled ends
    # Left blue bolster: cylindrical 3/4 top surface (y = 6..11, x = 5..11) + round front end-cap (y = 12..17)
    c.hline(6, 10, 6, B[0])
    for y in range(7, 12):
        c.put(5, y, B[0])
        c.put(6, y, B[3])
        c.put(7, y, B[5] if y <= 9 else B[4])
        c.put(8, y, B[5] if y <= 8 else B[4])
        c.put(9, y, B[3])
        c.put(10, y, B[2])
        c.put(11, y, B[0])

    # Left bolster round front face (cradled inside the front C-curl)
    for y in range(12, 18):
        for x in range(5, 12):
            if x == 11:
                if 13 <= y <= 16:
                    c.put(x, y, B[0])
                elif y in (12, 17):
                    c.put(10, y, B[0])
            else:
                if y == 12 and x == 10:
                    c.put(x, y, B[0])
                elif y == 17 and x == 10:
                    c.put(x, y, B[0])
                else:
                    dx = x - 7.8
                    dy = y - 14.5
                    if dx + dy < -1.2:
                        col = B[4]
                    elif dx + dy < 0.8:
                        col = B[3]
                    elif dx + dy < 2.2:
                        col = B[2]
                    else:
                        col = B[1]
                    c.put(x, y, col)
    c.put(7, 13, B[5])
    c.put(8, 15, Y[4])  # Golden center button tuft on left bolster
    c.put(8, 16, B[1])

    # Right blue bolster: cylindrical 3/4 top surface (y = 6..11, x = 36..42) + round front end-cap (y = 12..17)
    c.hline(37, 41, 6, B[0])
    for y in range(7, 12):
        c.put(36, y, B[0])
        c.put(37, y, B[4])
        c.put(38, y, B[5] if y <= 8 else B[4])
        c.put(39, y, B[3])
        c.put(40, y, B[2])
        c.put(41, y, B[1])
        c.put(42, y, B[0])

    # Right bolster round front face
    for y in range(12, 18):
        for x in range(36, 43):
            if x == 36:
                if 13 <= y <= 16:
                    c.put(x, y, B[0])
            elif (y in (12, 17)) and x == 37:
                c.put(x, y, B[0])
            else:
                dx = x - 39.2
                dy = y - 14.5
                if dx + dy < -1.0:
                    col = B[4]
                elif dx + dy < 0.8:
                    col = B[3]
                elif dx + dy < 2.2:
                    col = B[2]
                else:
                    col = B[1]
                c.put(x, y, col)
    c.put(38, 13, B[4])
    c.put(39, 15, Y[4])  # Golden center button tuft on right bolster
    c.put(39, 16, B[1])

    # 6. Continuous gilded edge sweeping unbroken from left scroll curl, along deep side panel, into right scroll curl
    # Left C-scroll gilded rim + inward volute curl
    left_gilt = [
        # Top arch over left bolster
        (5, 10, Y[5]), (6, 10, Y[5]), (7, 10, Y[5]), (8, 10, Y[4]),
        (5, 11, Y[4]), (6, 11, Y[3]), (7, 11, Y[3]), (8, 11, Y[3]), (9, 11, Y[4]),
        # Inward coiled golden volute tip
        (9, 12, Y[5]), (10, 12, Y[3]), (10, 13, Y[2]), (9, 13, Y[0]),
        # Left vertical sweep around bolster
        (4, 11, Y[5]), (4, 12, Y[5]), (5, 12, Y[3]),
        (3, 13, Y[4]), (4, 13, Y[5]), (5, 13, Y[2]),
        (3, 14, Y[4]), (4, 14, Y[5]), (5, 14, Y[2]),
        (3, 15, Y[4]), (4, 15, Y[4]), (5, 15, Y[2]),
        (4, 16, Y[4]), (5, 16, Y[3]),
        (4, 17, Y[4]), (5, 17, Y[5]), (6, 17, Y[3]),
        # Sweep under left bolster into horizontal rail
        (5, 18, Y[5]), (6, 18, Y[5]), (7, 18, Y[5]), (8, 18, Y[5]),
        (9, 18, Y[4]), (10, 18, Y[4]), (11, 18, Y[5]),
        (5, 19, Y[3]), (6, 19, Y[3]), (7, 19, Y[3]), (8, 19, Y[3]),
        (9, 19, Y[2]), (10, 19, Y[2]), (11, 19, Y[3]),
    ]
    for gx, gy, gcol in left_gilt:
        c.put(gx, gy, gcol)

    # Continuous gilded edge across the entire upper rim of the deep side panel (x = 12..35, y = 18..19)
    for x in range(12, 36):
        c.put(x, 18, Y[5] if x <= 23 else Y[4])
        c.put(x, 19, Y[3] if x <= 27 else Y[2])

    # Right C-scroll gilded rim + inward volute curl
    right_gilt = [
        # Sweep under right bolster from horizontal rail
        (36, 18, Y[4]), (37, 18, Y[4]), (38, 18, Y[4]), (39, 18, Y[4]),
        (40, 18, Y[3]), (41, 18, Y[3]), (42, 18, Y[3]),
        (36, 19, Y[2]), (37, 19, Y[2]), (38, 19, Y[2]), (39, 19, Y[2]),
        (40, 19, Y[1]), (41, 19, Y[1]), (42, 19, Y[1]),
        # Right vertical sweep around bolster
        (41, 17, Y[2]), (42, 17, Y[4]), (43, 17, Y[3]),
        (42, 16, Y[2]), (43, 16, Y[3]),
        (42, 15, Y[2]), (43, 15, Y[3]), (44, 15, Y[2]),
        (42, 14, Y[2]), (43, 14, Y[4]), (44, 14, Y[2]),
        (42, 13, Y[2]), (43, 13, Y[4]), (44, 13, Y[2]),
        (42, 12, Y[2]), (43, 12, Y[3]), (43, 11, Y[3]),
        # Top arch over right bolster
        (39, 10, Y[4]), (40, 10, Y[4]), (41, 10, Y[4]), (42, 10, Y[4]),
        (38, 11, Y[4]), (39, 11, Y[3]), (40, 11, Y[3]), (41, 11, Y[2]), (42, 11, Y[2]),
        # Inward coiled golden volute tip
        (38, 12, Y[4]), (37, 12, Y[3]), (37, 13, Y[1]), (38, 13, Y[0]),
    ]
    for gx, gy, gcol in right_gilt:
        c.put(gx, gy, gcol)

    return c.img


def draw_royal_letter_drum() -> Image.Image:
    c = Canvas(32, 32)
    B = PAL["blue"]
    NV = PAL["navy"]
    Y = PAL["yellow"]
    PAV = PAL["pavement"]
    INK = PAL["ink"]

    # Octagonal 2:1 bevel offset helper across x = 3..28 (26px wide squat octagonal footprint)
    def oct_off(x: int) -> int:
        if x in (3, 28):
            return 0
        if x in (4, 5, 26, 27):
            return 1
        if x in (6, 7, 24, 25):
            return 2
        if x in (8, 9, 22, 23):
            return 3
        return 4  # x in 10..21 (12px center front facet)

    # 1. Opaque octagonal contact shadow under elevated drum and brass feet
    for y in range(24, 30):
        for x in range(4, 28):
            dx = abs(x - 15.5)
            dy = abs(y - 26.5)
            if dx <= 11.5 and dy <= 2.6 and (dx + dy * 2.4) <= 14.5:
                c.put(x, y, PAV[0])
            if dx <= 8.5 and dy <= 1.8 and (dx + dy * 2.2) <= 10.8:
                c.put(x, y, INK[0])

    # 2. Squat octagonal blue drum body (y_lid(x)+1 .. y_lid(x)+10)
    for x in range(3, 29):
        off = oct_off(x)
        y_lid = 10 + off
        y_top = y_lid + 1
        y_bot = y_lid + 10

        if x in (3, 28):
            c.vline(x, 7, y_bot, B[0])
            continue

        for y in range(y_top, y_bot + 1):
            if y == y_bot:
                c.put(x, y, B[0])
            elif y == y_top:
                # Overhanging sloping lid shadow crease
                c.put(x, y, B[1] if x <= 21 else B[0])
            elif x <= 8:
                # Left angled front facet (faces top-left light directly)
                if y == y_bot - 1:
                    col = B[4]
                elif 5 <= x <= 7 and (y_top + 2) <= y <= (y_bot - 2):
                    # Subtle recessed panel with sunlit bottom-right catch bevel
                    if y == y_top + 2 or x == 5:
                        col = B[3]
                    elif y == y_bot - 2 or x == 7:
                        col = B[5]
                    else:
                        col = B[4]
                else:
                    col = B[4] if y <= y_top + 4 else B[3]
                c.put(x, y, col)
            elif x == 9:
                # Crisp bright octagonal corner ridge between left facet and center front facet
                c.put(x, y, B[5] if y <= y_top + 5 else B[4])
            elif x <= 21:
                # Center flat front facet (12px wide, holds gold latch in middle)
                if y == y_bot - 1:
                    col = B[4] if x <= 16 else B[3]
                elif x in (11, 12) and (y_top + 2) <= y <= (y_bot - 2):
                    col = B[2] if (y == y_top + 2 or x == 11) else B[3]
                elif x in (19, 20) and (y_top + 2) <= y <= (y_bot - 2):
                    col = B[1] if (y == y_top + 2 or x == 19) else B[2]
                else:
                    col = B[3] if (x + y) <= 34 else B[2]
                c.put(x, y, col)
            elif x == 22:
                # Shaded octagonal corner ridge turning away from light
                c.put(x, y, B[1])
            else:
                # Right angled front facet (shaded deep royal blue)
                if 24 <= x <= 26 and (y_top + 2) <= y <= (y_bot - 2):
                    col = B[1] if not (y == y_bot - 2 and x == 26) else B[2]
                else:
                    col = B[2] if y <= y_top + 3 else B[1]
                c.put(x, y, col)

    # 3. Forward-sloping octagonal lid (y_back(x) .. y_lid(x))
    for x in range(3, 29):
        off = oct_off(x)
        y_back = 7 - off       # y = 3 across back edge (x=10..21), stepping to y = 7 at x=3, 28
        y_lid = 10 + off       # y = 14 across front lip (x=10..21), stepping to y = 10 at x=3, 28

        if x in (3, 28):
            c.vline(x, y_back, y_lid, B[0])
            continue

        for y in range(y_back, y_lid + 1):
            if y == y_back:
                c.put(x, y, B[0])
            elif y == y_lid:
                # Molded front overhanging lid lip
                if x <= 9:
                    c.put(x, y, B[3])
                elif x <= 21:
                    c.put(x, y, B[2])
                else:
                    c.put(x, y, B[1])
            elif y == y_lid - 1:
                # Crisp bevel highlight along sloping lid front edge
                if x <= 9:
                    c.put(x, y, B[5])
                elif x <= 18:
                    c.put(x, y, B[5] if x <= 13 else B[4])
                elif x <= 21:
                    c.put(x, y, B[4])
                else:
                    c.put(x, y, B[3])
            else:
                # Sloping octagonal top plane (higher at back y=4, sloping forward to y=13)
                if x <= 9:
                    # Left sloping lid bevel catches direct top-left sun
                    col = B[5] if y <= y_back + 3 else B[4]
                elif x <= 21:
                    # Broad central forward-sloping dispatch lid
                    if y == 4:
                        col = B[5] if x <= 17 else B[4]
                    elif y <= 7:
                        col = B[4]
                    else:
                        col = B[3]
                else:
                    # Right sloping lid bevel turns away from sun
                    col = B[3] if y <= y_back + 2 else B[2]
                c.put(x, y, col)

    # 4. Broad dispatch slot across the sloping lid (x = 8..23, y = 7..10)
    # Recessed upper bevel wall
    c.put(8, 7, B[2])
    c.hline(9, 22, 7, B[1])
    c.put(23, 7, B[1])
    # 2px tall, 14px wide deep hollow dispatch slot opening (y = 8..9)
    for y in (8, 9):
        c.put(8, y, B[0])
        c.put(9, y, B[0])
        c.hline(10, 21, y, NV[0])
        c.put(22, y, B[0])
        c.put(23, y, B[0])
    # Sunlit lower catch-lip of the slot on the sloping lid (y = 10)
    c.put(8, 10, B[3])
    c.hline(9, 17, 10, B[5])
    c.hline(18, 22, 10, B[4])
    c.put(23, 10, B[2])

    # 5. Four sculpted brass feet at the visible octagonal corners (standing clear off the ground)
    # Outer-left brass foot (x = 3..6, y = 20..25)
    c.hline(4, 6, 20, Y[0])
    for y in (21, 22):
        c.put(3, y, Y[0])
        c.put(4, y, Y[4])
        c.put(5, y, Y[3])
        c.put(6, y, Y[0])
    for y in (23, 24):
        c.put(3, y, Y[0])
        c.put(4, y, Y[5] if y == 23 else Y[4])
        c.put(5, y, Y[3] if y == 23 else Y[2])
        c.put(6, y, Y[0])
    c.hline(3, 5, 25, Y[0])

    # Outer-right brass foot (x = 25..28, y = 20..25)
    c.hline(25, 27, 20, Y[0])
    for y in (21, 22):
        c.put(25, y, Y[0])
        c.put(26, y, Y[2])
        c.put(27, y, Y[1])
        c.put(28, y, Y[0])
    for y in (23, 24):
        c.put(25, y, Y[0])
        c.put(26, y, Y[2])
        c.put(27, y, Y[1])
        c.put(28, y, Y[0])
    c.hline(26, 28, 25, Y[0])

    # Front-left brass foot (x = 8..12, y = 23..28)
    c.hline(9, 11, 23, Y[0])
    for y in range(24, 28):
        c.put(8, y, Y[0])
        c.put(9, y, Y[5] if y == 25 else Y[4])
        c.put(10, y, Y[3])
        c.put(11, y, Y[2] if y <= 25 else Y[1])
        c.put(12, y, Y[0])
    c.hline(8, 11, 28, Y[0])

    # Front-right brass foot (x = 19..23, y = 23..28)
    c.hline(20, 22, 23, Y[0])
    for y in range(24, 28):
        c.put(19, y, Y[0])
        c.put(20, y, Y[3])
        c.put(21, y, Y[2])
        c.put(22, y, Y[1])
        c.put(23, y, Y[0])
    c.hline(20, 23, 28, Y[0])

    # 6. Ornate royal gold latch on the front center facet (x = 13..18, y = 13..21)
    # Upper hinged clasp mounted across the lid lip
    c.put(13, 13, Y[0])
    c.put(14, 13, Y[5])
    c.put(15, 13, Y[4])
    c.put(16, 13, Y[4])
    c.put(17, 13, Y[3])
    c.put(18, 13, Y[0])

    c.put(13, 14, Y[0])
    c.put(14, 14, Y[5])
    c.put(15, 14, Y[4])
    c.put(16, 14, Y[3])
    c.put(17, 14, Y[2])
    c.put(18, 14, Y[0])

    # Shield escutcheon plate & central hasp toggle on front face (y = 15..21)
    for y in range(15, 20):
        c.put(13, y, Y[0])
        c.put(18, y, Y[0])
        c.put(14, y, Y[4] if y <= 17 else Y[3])
        c.put(17, y, Y[2] if y <= 16 else Y[1])
        c.put(15, y, Y[3])
        c.put(16, y, Y[3] if y <= 16 else Y[2])

    # Raised latch stud & dark keyhole detail
    c.put(15, 16, Y[5])
    c.put(16, 16, Y[4])
    c.put(15, 18, Y[0])
    c.put(16, 18, Y[1])

    # Tapered bottom tip of gold latch plate
    c.put(13, 20, CLEAR)
    c.put(14, 20, Y[0])
    c.put(15, 20, Y[2])
    c.put(16, 20, Y[1])
    c.put(17, 20, Y[0])
    c.hline(15, 16, 21, Y[0])

    # Restore blue front wall pixels adjacent to tapered latch bottom
    c.put(13, 20, B[3])
    c.put(18, 20, B[2])

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-palace-wig-stand", (32, 48), draw_palace_wig_stand()),
        ("fa-royal-sleigh-bed", (48, 32), draw_royal_sleigh_bed()),
        ("fa-royal-letter-drum", (32, 32), draw_royal_letter_drum()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()