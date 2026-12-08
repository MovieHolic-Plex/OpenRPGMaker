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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


class SpriteCanvas:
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

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, col)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode: {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for r, g, b, a in img.getdata():
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} detected")
        if a == 255 and (r, g, b) not in VALID_RGB:
            raise ValueError(f"Color {(r, g, b)} is outside locked palette")


# ---------------------------------------------------------------------------
# Sprite 1: fa-winter-curling-stones (32x16)
# ---------------------------------------------------------------------------
def draw_single_curling_stone(cv, cx, sy, arch_variant):
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    coolwhite = PAL["coolwhite"]
    kawara = PAL["kawara"]
    red = PAL["red"]

    # Soft ice contact shadow underneath and slightly to bottom-right
    cv.hline(cx + 5, cx + 7, sy + 9, kawara[2])
    cv.hline(cx - 4, cx + 7, sy + 10, kawara[2])
    cv.hline(cx - 2, cx + 5, sy + 10, kawara[1])
    cv.hline(cx - 3, cx + 5, sy + 11, kawara[2])
    cv.hline(cx - 1, cx + 3, sy + 11, kawara[1])

    # Squat granite stone profile (15px wide x 11px tall body)
    half_widths = {
        0: 4,
        1: 6,
        2: 7,
        3: 7,
        4: 7,
        5: 7,
        6: 7,
        7: 7,
        8: 6,
        9: 5,
        10: 3,
    }

    for dy, hw in half_widths.items():
        y = sy + dy
        for dx in range(-hw, hw + 1):
            x = cx + dx

            # Material outline test
            is_top_edge = (dy == 0) or (dy > 0 and abs(dx) > half_widths[dy - 1])
            is_bot_edge = (dy == 10) or (dy < 10 and abs(dx) > half_widths[dy + 1])
            is_side_edge = abs(dx) == hw

            # Dark striking band wraps in 3D around equator
            in_band = (
                (dy == 5 and abs(dx) >= 5)
                or (dy == 6)
                or (dy == 7 and abs(dx) <= 4)
            )

            if is_top_edge or is_bot_edge or is_side_edge:
                cv.put(x, y, kuro[0] if in_band else steel[0])
                continue

            if in_band:
                # Unpolished dark gray striking band around the belly
                if dx <= -5:
                    col = kuro[3]
                elif dx <= -3:
                    col = kuro[4] if (dy == 6 and dx == -4) else kuro[3]
                elif dx <= 1:
                    col = kuro[2]
                elif dx <= 4:
                    col = kuro[1]
                else:
                    col = kuro[1]
                cv.put(x, y, col)
            elif dy <= 4:
                # Polished pale gray top plane & rounded upper rim
                if dy == 4:
                    # Shoulder catch-light separating top plane from front face
                    if dx <= -2:
                        col = coolwhite[5] if dx == -3 else steel[6]
                    elif dx <= 2:
                        col = steel[5]
                    else:
                        col = steel[4]
                else:
                    if dx <= -3:
                        col = coolwhite[5] if (dy == 2 and dx == -4) else steel[6]
                    elif dx <= 2:
                        col = steel[5]
                    else:
                        col = steel[4]
                cv.put(x, y, col)
            elif dy == 5:
                # Upper pale gray belly center above curved dark band
                if dx <= -2:
                    col = steel[6]
                elif dx <= 1:
                    col = steel[5]
                else:
                    col = steel[4]
                cv.put(x, y, col)
            else:
                # Lower pale gray polished granite belly below dark band
                if dx <= -3:
                    col = steel[5]
                elif dx <= 0:
                    col = steel[4]
                elif dx <= 2:
                    col = steel[3]
                else:
                    col = steel[2]
                cv.put(x, y, col)

    # Recessed granite shadow under arch handle on top plane
    cv.hline(cx - 2, cx + 2, sy + 2, steel[3])
    cv.hline(cx - 1, cx + 1, sy + 3, steel[4])

    # Broad red arch handle on top
    if arch_variant == 0:
        # Handle anchored on right-center post, arching boldly left
        cv.hline(cx - 2, cx + 2, sy - 1, red[0])

        cv.put(cx - 3, sy, red[0])
        cv.put(cx - 2, sy, red[5])
        cv.put(cx - 1, sy, red[5])
        cv.put(cx, sy, red[4])
        cv.put(cx + 1, sy, red[4])
        cv.put(cx + 2, sy, red[3])
        cv.put(cx + 3, sy, red[0])

        cv.put(cx - 4, sy + 1, red[0])
        cv.put(cx - 3, sy + 1, red[4])
        cv.put(cx - 2, sy + 1, red[3])
        cv.put(cx - 1, sy + 1, red[3])
        cv.put(cx, sy + 1, red[2])
        cv.put(cx + 1, sy + 1, red[2])
        cv.put(cx + 2, sy + 1, red[3])
        cv.put(cx + 3, sy + 1, red[2])
        cv.put(cx + 4, sy + 1, red[0])

        # Left overhanging grip tip + open granite gap + right post base
        cv.put(cx - 3, sy + 2, red[0])
        cv.put(cx - 2, sy + 2, red[0])
        cv.put(cx - 1, sy + 2, steel[2])
        cv.put(cx, sy + 2, steel[3])
        cv.put(cx + 1, sy + 2, red[0])
        cv.put(cx + 2, sy + 2, red[3])
        cv.put(cx + 3, sy + 2, red[1])
        cv.put(cx + 4, sy + 2, red[0])

        cv.put(cx + 1, sy + 3, red[0])
        cv.put(cx + 2, sy + 3, red[1])
        cv.put(cx + 3, sy + 3, red[0])
    else:
        # Handle anchored on left-center post, arching boldly right
        cv.hline(cx - 2, cx + 2, sy - 1, red[0])

        cv.put(cx - 3, sy, red[0])
        cv.put(cx - 2, sy, red[5])
        cv.put(cx - 1, sy, red[5])
        cv.put(cx, sy, red[4])
        cv.put(cx + 1, sy, red[4])
        cv.put(cx + 2, sy, red[3])
        cv.put(cx + 3, sy, red[0])

        cv.put(cx - 4, sy + 1, red[0])
        cv.put(cx - 3, sy + 1, red[4])
        cv.put(cx - 2, sy + 1, red[3])
        cv.put(cx - 1, sy + 1, red[2])
        cv.put(cx, sy + 1, red[2])
        cv.put(cx + 1, sy + 1, red[3])
        cv.put(cx + 2, sy + 1, red[3])
        cv.put(cx + 3, sy + 1, red[2])
        cv.put(cx + 4, sy + 1, red[0])

        # Left post base + open granite gap + right overhanging grip tip
        cv.put(cx - 4, sy + 2, red[0])
        cv.put(cx - 3, sy + 2, red[3])
        cv.put(cx - 2, sy + 2, red[2])
        cv.put(cx - 1, sy + 2, red[0])
        cv.put(cx, sy + 2, steel[2])
        cv.put(cx + 1, sy + 2, steel[3])
        cv.put(cx + 2, sy + 2, red[0])
        cv.put(cx + 3, sy + 2, red[0])

        cv.put(cx - 3, sy + 3, red[0])
        cv.put(cx - 2, sy + 3, red[1])
        cv.put(cx - 1, sy + 3, red[0])


def make_curling_stones():
    cv = SpriteCanvas(32, 16)
    # Back-left stone and slightly overlapping front-right offset stone
    draw_single_curling_stone(cv, cx=8, sy=2, arch_variant=0)
    draw_single_curling_stone(cv, cx=22, sy=4, arch_variant=1)
    return cv.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-winter-snow-plough (48x32)
# ---------------------------------------------------------------------------
def make_snow_plough():
    cv = SpriteCanvas(48, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under runners and V-blade snow bank
    cv.rect(12, 3, 17, 15, asphalt[1])
    cv.rect(31, 3, 36, 15, asphalt[1])
    for x in range(2, 46):
        if x <= 23:
            by = int(round(20 + 7 * (x - 2) / 21.0))
        else:
            by = int(round(20 + 7 * (45 - x) / 21.0))
        cv.hline(x, x, by + 2, asphalt[2])
        cv.hline(x, x, by + 3, asphalt[1])
    cv.hline(21, 26, 30, asphalt[1])

    # 2. Two heavy parallel longitudinal timber runners (left x=12..16, right x=31..35)
    for rx, is_left in [(12, True), (31, False)]:
        # Beveled rear skid heel with iron shoe wrap at y=1..2
        cv.hline(rx + 1, rx + 3, 1, wood[0])
        cv.put(rx, 2, wood[0])
        cv.put(rx + 1, 2, steel[4] if is_left else steel[3])
        cv.put(rx + 2, 2, steel[3] if is_left else steel[2])
        cv.put(rx + 3, 2, wood[2])
        cv.put(rx + 4, 2, wood[0])

        for y in range(3, 16):
            cv.put(rx, y, wood[0])
            # Sunlit top timber face (2px wide)
            top_hi = wood[6] if (is_left and y % 4 != 0) else wood[5]
            top_mid = wood[5] if is_left else wood[4]
            cv.put(rx + 1, y, top_hi)
            cv.put(rx + 2, y, top_mid)
            # Vertical right side wall of runner showing thickness + lower iron runner shoe glint
            side_col = steel[2] if y in (4, 9) else (wood[2] if is_left else wood[1])
            cv.put(rx + 3, y, side_col)
            cv.put(rx + 4, y, wood[0])

    # 3. Diagonal timber push-braces from runners out to V-wings
    for step in range(7):
        # Left diagonal strut: (12, 7) -> (6, 10)
        lx = 12 - step
        ly = 7 + step // 2
        cv.put(lx, ly - 1, wood[0])
        cv.put(lx, ly, cedar[5])
        cv.put(lx, ly + 1, wood[3])
        cv.put(lx, ly + 2, wood[0])

        # Right diagonal strut: (35, 7) -> (41, 10)
        rx = 35 + step
        ry = 7 + step // 2
        cv.put(rx, ry - 1, wood[0])
        cv.put(rx, ry, cedar[4])
        cv.put(rx, ry + 1, wood[2])
        cv.put(rx, ry + 2, wood[0])

    # 4. Rear & mid horizontal cross-beams bolted across both runners
    # Cast shadow onto runners below cross-beams
    cv.hline(13, 15, 8, darkwood[1])
    cv.hline(32, 34, 8, darkwood[1])

    # Rear cross-beam (x=10..37, y=5..7)
    cv.hline(10, 37, 5, wood[0])
    cv.put(10, 6, wood[0])
    cv.put(37, 6, wood[0])
    for x in range(11, 37):
        cv.put(x, 6, cedar[5] if x < 24 else cedar[4])
    cv.hline(10, 23, 7, wood[3])
    cv.hline(24, 37, 7, wood[2])
    cv.put(10, 7, wood[0])
    cv.put(37, 7, wood[0])
    cv.hline(10, 37, 8, wood[0])
    # Iron bolts over runners
    cv.put(14, 6, steel[5])
    cv.put(33, 6, steel[4])

    # Mid interior cross-brace (x=15..32, y=11..13)
    cv.hline(15, 32, 11, wood[0])
    for x in range(16, 32):
        cv.put(x, 12, cedar[4] if x < 24 else cedar[3])
    cv.hline(16, 31, 13, wood[2])
    cv.hline(16, 31, 14, wood[0])

    # Central longitudinal king-beam & iron tow ring (x=22..25, y=1..17)
    cv.hline(23, 24, 1, steel[0])
    cv.put(22, 2, steel[0])
    cv.put(23, 2, steel[5])
    cv.put(24, 2, steel[3])
    cv.put(25, 2, steel[0])

    for y in range(3, 17):
        cv.put(22, y, wood[0])
        cv.put(23, y, cedar[5] if y != 8 else wood[4])
        cv.put(24, y, cedar[4] if y != 8 else wood[3])
        cv.put(25, y, wood[0])
    cv.put(23, 6, steel[5])
    cv.put(24, 12, steel[4])

    # 5. Wide V-shaped timber blade pointing forward (x=2..45)
    # Outer vertical borders of left and right wings
    cv.vline(2, 10, 20, wood[0])
    cv.vline(45, 10, 20, wood[0])

    wing_top = {}
    wing_bot = {}

    for x in range(3, 45):
        if x <= 22:
            t = (x - 3) / 19.0
            ty = int(round(10 + 7 * t))
            is_left_wing = True
        elif x >= 25:
            t = (44 - x) / 19.0
            ty = int(round(10 + 7 * t))
            is_left_wing = False
        else:
            continue

        by = ty + 10
        wing_top[x] = ty
        wing_bot[x] = by

        # Back-top timber outline
        cv.put(x, ty - 1, wood[0])

        # 2px thick bevel-lit top edge of timber mouldboard
        if is_left_wing:
            cv.put(x, ty, cedar[6] if x % 5 != 0 else cedar[5])
            cv.put(x, ty + 1, cedar[5])
        else:
            cv.put(x, ty, cedar[5] if x % 5 != 0 else cedar[4])
            cv.put(x, ty + 1, cedar[3])

        # Planked front face (3 horizontal timber plank courses)
        for dy in range(2, 8):
            y = ty + dy
            if x in (3, 44):
                cv.put(x, y, wood[0])
                continue

            # Vertical forged iron reinforcing straps on wings
            if x in (10, 17) and dy >= 3:
                cv.put(x, y, steel[4] if dy % 2 == 1 else steel[2])
                continue
            if x in (30, 37) and dy >= 3:
                cv.put(x, y, steel[3] if dy % 2 == 1 else steel[1])
                continue

            if is_left_wing:
                if dy == 2:
                    col = floorwood[5] if x < 16 else floorwood[4]
                elif dy == 3:
                    col = floorwood[4]
                elif dy == 4:
                    col = wood[2]  # Plank seam 1
                elif dy == 5:
                    col = floorwood[4] if (x % 6 < 3) else floorwood[3]
                elif dy == 6:
                    col = wood[2]  # Plank seam 2
                else:
                    col = floorwood[3]
            else:
                if dy == 2:
                    col = wood[4]
                elif dy == 3:
                    col = wood[3]
                elif dy == 4:
                    col = wood[1]  # Plank seam 1
                elif dy == 5:
                    col = wood[3] if (x % 6 < 3) else wood[2]
                elif dy == 6:
                    col = wood[0]  # Plank seam 2
                else:
                    col = wood[2]
            cv.put(x, y, col)

        # Forged iron cutting edge along bottom of both wings (dy = 8..10)
        cv.put(x, ty + 8, steel[1] if is_left_wing else steel[0])
        if is_left_wing:
            rivet = (x % 4 == 1)
            cv.put(x, ty + 9, steel[2] if rivet else (steel[6] if x < 14 else steel[5]))
            cv.put(x, ty + 10, steel[4])
        else:
            rivet = (x % 4 == 2)
            cv.put(x, ty + 9, steel[1] if rivet else steel[3])
            cv.put(x, ty + 10, steel[2])
        cv.put(x, by + 1, steel[0])

    # Central iron-clad V-prow nose (x=23..24, y=16..28)
    wing_top[23] = wing_top[24] = 17
    wing_bot[23] = wing_bot[24] = 28
    cv.hline(23, 24, 16, steel[0])
    for y in range(17, 28):
        rivet = (y in (19, 22, 25))
        cv.put(22, y, steel[1] if y >= 25 else cv.get(22, y))
        cv.put(23, y, steel[3] if rivet else (steel[6] if y <= 19 else steel[5]))
        cv.put(24, y, steel[1] if rivet else steel[2])
    cv.hline(23, 24, 28, steel[0])

    # 6. White snow banked along both iron cutting edges (leaving upper iron edge & rivets clear)
    puff_cols = {5, 6, 7, 13, 14, 15, 20, 21, 22, 25, 26, 27, 32, 33, 34, 40, 41, 42}
    for x in range(1, 47):
        if x <= 3:
            base_y = 20
            is_left_side = True
        elif x >= 44:
            base_y = 20
            is_left_side = False
        else:
            base_y = wing_bot[x]
            is_left_side = (x <= 23)

        top_snow = base_y - (1 if x in puff_cols else 0)
        bot_snow = base_y + (2 if 4 <= x <= 43 else 1)
        if x in (22, 23, 24, 25):
            top_snow = 27
            bot_snow = 29

        for y in range(top_snow, bot_snow + 1):
            if y == bot_snow or x in (1, 46):
                cv.put(x, y, coolwhite[0])
            elif y == top_snow:
                cv.put(x, y, white[6] if is_left_side else white[5])
            elif y == top_snow + 1:
                if is_left_side:
                    cv.put(x, y, white[5] if (x + y) % 3 != 0 else coolwhite[4])
                else:
                    cv.put(x, y, coolwhite[3] if (x + y) % 2 == 0 else coolwhite[4])
            else:
                cv.put(x, y, coolwhite[2] if is_left_side else coolwhite[1])

    return cv.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-winter-mitten-basket (32x32)
# ---------------------------------------------------------------------------
def draw_heaped_mitten(cv, cx, cy, rx, ry, thumb_dx, thumb_dy, dark_variant=False):
    red = PAL["red"]
    maple = PAL["maple"]
    outline = maple[0] if dark_variant else red[0]

    # Collect pixels for main rounded mitten dome + thumb nub
    pts = set()
    tr_x, tr_y = 2.1, 1.9
    tcx, tcy = cx + thumb_dx, cy + thumb_dy

    for y in range(int(cy - ry - 3), int(cy + ry + 4)):
        for x in range(int(cx - rx - 4), int(cx + rx + 5)):
            d_main = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            d_thumb = ((x - tcx) / tr_x) ** 2 + ((y - tcy) / tr_y) ** 2
            if d_main <= 1.0 or d_thumb <= 1.0:
                pts.add((x, y))

    for (x, y) in pts:
        is_border = any((x + dx, y + dy) not in pts for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_border:
            cv.put(x, y, outline)
        else:
            # Top-left directional lighting + subtle woolen knit stitch texture
            lx = (x - cx) / rx
            ly = (y - cy) / ry
            light = -(lx * 0.65 + ly * 0.75)
            knit = ((x + y) % 2 == 0)
            if dark_variant:
                if light > 0.35:
                    col = maple[5] if knit else maple[4]
                elif light > -0.15:
                    col = maple[4] if knit else maple[3]
                else:
                    col = maple[2]
            else:
                if light > 0.42:
                    col = red[5] if knit else red[4]
                elif light > 0.0:
                    col = red[4] if knit else red[3]
                elif light > -0.4:
                    col = red[3] if knit else red[2]
                else:
                    col = red[1]
            cv.put(x, y, col)

    # Distinct thumb seam crease
    crease_x = int(round(cx + thumb_dx * 0.55))
    crease_y = int(round(cy + thumb_dy * 0.55 + 1))
    cv.put(crease_x, crease_y, outline)


def make_mitten_basket():
    cv = SpriteCanvas(32, 32)
    cha = PAL["cha"]
    red = PAL["red"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    # 1. Soft oval contact shadow beneath basket
    for y in range(26, 31):
        for x in range(4, 29):
            d = ((x - 16.5) / 11.5) ** 2 + ((y - 28.0) / 2.4) ** 2
            if d <= 1.0:
                cv.put(x, y, asphalt[1] if d < 0.65 else asphalt[2])

    # 2. Dark interior cavity & back braided willow rim (oval opening y=9..18, x=2..29)
    for y in range(9, 19):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.5) ** 2 + ((y - 13.5) / 4.5) ** 2
            if d <= 1.0:
                cv.put(x, y, cha[0] if y >= 13 else cha[1])

    # Back willow rim arc
    for x in range(3, 29):
        nx = (x - 15.5) / 13.5
        back_y = int(round(13.5 - 4.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        cv.put(x, back_y - 1, cha[0])
        braid = cha[6] if (x < 15 and x % 2 == 0) else (cha[5] if x < 20 else cha[4])
        cv.put(x, back_y, braid)
        cv.put(x, back_y + 1, cha[2])

    # Woven side loop ear-handles
    for y in range(13, 18):
        # Left loop handle
        cv.put(1, y, cha[0])
        cv.put(2, y, cha[6] if y in (14, 15) else cha[5])
        # Right loop handle
        cv.put(30, y, cha[0])
        cv.put(29, y, cha[4] if y in (14, 15) else cha[3])
    cv.put(2, 12, cha[0])
    cv.put(2, 18, cha[0])
    cv.put(29, 12, cha[0])
    cv.put(29, 18, cha[0])

    # 3. Bulky red wool mittens heaped inside the basket
    draw_heaped_mitten(cv, cx=11.0, cy=8.5, rx=4.4, ry=4.2, thumb_dx=3.0, thumb_dy=0.5, dark_variant=True)
    draw_heaped_mitten(cv, cx=19.5, cy=8.5, rx=4.6, ry=4.3, thumb_dx=-3.2, thumb_dy=0.8, dark_variant=False)
    draw_heaped_mitten(cv, cx=8.0, cy=12.5, rx=4.5, ry=3.9, thumb_dx=3.4, thumb_dy=-0.8, dark_variant=False)
    draw_heaped_mitten(cv, cx=23.0, cy=12.5, rx=4.3, ry=3.8, thumb_dx=-3.2, thumb_dy=-0.5, dark_variant=True)

    # 4. Low oval willow basket woven front wall (y=14..28)
    half_w_table = {
        14: 13.5, 15: 13.5, 16: 13.5, 17: 13.5, 18: 13.5,
        19: 13.5, 20: 13.2, 21: 12.8, 22: 12.3, 23: 11.6,
        24: 10.8, 25: 9.8, 26: 8.5, 27: 6.8, 28: 4.5,
    }

    def rim_y_at(x):
        nx = max(-1.0, min(1.0, (x - 15.5) / 13.5))
        return int(round(13.5 + 4.3 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    basket_pts = set()
    for y, hw in half_w_table.items():
        x_min = int(math.ceil(15.5 - hw))
        x_max = int(math.floor(15.5 + hw))
        for x in range(x_min, x_max + 1):
            if y > rim_y_at(x):
                basket_pts.add((x, y))

    for (x, y) in sorted(basket_pts):
        nx = (x - 15.5) / 13.5
        is_side_or_bot = (
            (x - 1, y) not in basket_pts and y > rim_y_at(x - 1)
        ) or (
            (x + 1, y) not in basket_pts and y > rim_y_at(x + 1)
        ) or (
            (x, y + 1) not in basket_pts
        )

        if is_side_or_bot:
            cv.put(x, y, cha[0])
            continue

        # Braided bottom foot ring
        if (x, y + 2) not in basket_pts:
            foot_col = cha[5] if (nx < 0 and x % 2 == 0) else (cha[4] if nx < 0.3 else cha[2])
            cv.put(x, y, foot_col)
            continue

        # Cast shadow directly under overhanging front braided rim
        if y == rim_y_at(x) + 1:
            cv.put(x, y, cha[2] if nx < -0.2 else cha[1])
            continue

        # Curved willow basketweave bricks
        curve_y = y - int(round(2.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        row_idx = curve_y // 2
        in_row = curve_y % 2
        brick_pos = (x + (row_idx % 2) * 2) % 4

        if nx < -0.35:
            base_l = 6
        elif nx < 0.2:
            base_l = 5
        elif nx < 0.6:
            base_l = 4
        else:
            base_l = 3
        if y >= 25:
            base_l = max(2, base_l - 1)

        if brick_pos == 3:
            shade = max(1, base_l - 2)
        elif in_row == 0 and brick_pos in (0, 1):
            shade = min(7, base_l + 1)
        elif in_row == 1 and brick_pos == 2:
            shade = max(1, base_l - 1)
        else:
            shade = base_l
        cv.put(x, y, cha[shade])

    # 5. Thick braided front willow rim (drawn over interior mitten bases)
    for x in range(2, 30):
        ry = rim_y_at(x)
        nx = (x - 15.5) / 13.5
        if 3 <= x <= 28:
            cv.put(x, ry - 2, cha[0])
        twist = (x % 3)
        if nx < -0.25:
            c_top = cha[7] if twist != 2 else cha[5]
            c_bot = cha[6] if twist == 0 else cha[4]
        elif nx < 0.35:
            c_top = cha[6] if twist != 2 else cha[4]
            c_bot = cha[5] if twist == 0 else cha[3]
        else:
            c_top = cha[5] if twist != 2 else cha[3]
            c_bot = cha[4] if twist == 0 else cha[2]
        if x in (2, 29):
            c_top = c_bot = cha[0]
        cv.put(x, ry - 1, c_top)
        cv.put(x, ry, c_bot)
        if 3 <= x <= 28:
            cv.put(x, ry + 1, cha[0] if nx >= 0.2 else cha[1])

    # 6. One cream cuff across the rim + bulky red mitten dangling thumb-out over woven front
    # Drop shadow cast onto woven willow front wall by dangling mitten & jutting thumb
    shadow_coords = [
        (20, 18), (20, 23), (21, 23), (22, 23), (23, 23), (24, 21), (24, 22),
        (20, 24), (20, 25), (19, 26), (14, 27), (15, 27), (16, 27), (17, 27), (18, 27),
    ]
    for sx, sy in shadow_coords:
        if (sx, sy) in basket_pts:
            cv.put(sx, sy, cha[1])

    # Ribbed cream wool cuff draped squarely across the front rim (x=11..19, y=14..18)
    cv.hline(12, 18, 14, cream[0])
    for y in range(15, 18):
        cv.put(11, y, cream[0])
        cv.put(19, y, cream[0])
        for x in range(12, 19):
            is_rib_ridge = (x % 2 == 0)
            if is_rib_ridge:
                if x <= 14:
                    col = cream[6] if y == 15 else cream[5]
                elif x == 16:
                    col = cream[5] if y == 15 else cream[4]
                else:
                    col = cream[4] if y == 15 else cream[3]
            else:
                col = cream[3] if x <= 15 else cream[2]
            cv.put(x, y, col)
    cv.hline(12, 18, 18, cream[0])
    cv.hline(13, 17, 18, cream[1])

    # Dangling bulky red mitten hand (x=11..19, y=19..26) + thumb sticking out right (x=19..23, y=19..22)
    hand_rows = {
        19: (11, 19),
        20: (11, 19),
        21: (11, 19),
        22: (11, 19),
        23: (11, 19),
        24: (11, 19),
        25: (12, 18),
        26: (13, 17),
    }
    for y, (x1, x2) in hand_rows.items():
        for x in range(x1, x2 + 1):
            if y == 26 or x == x1 or (x == x2 and y >= 22):
                cv.put(x, y, red[0])
            elif y == 19:
                cv.put(x, y, red[0] if x == 19 else (red[3] if x <= 15 else red[2]))
            else:
                knit = ((x + y) % 2 == 0)
                if x <= 14 and y <= 23:
                    col = red[5] if (knit and x <= 13 and y <= 22) else red[4]
                elif x <= 16 and y <= 24:
                    col = red[4] if knit else red[3]
                else:
                    col = red[2] if y <= 24 else red[1]
                cv.put(x, y, col)

    # Thumb jutting out cleanly to the right over the woven front (x=19..23, y=19..22)
    cv.hline(20, 22, 19, red[0])

    cv.put(19, 20, red[4])
    cv.put(20, 20, red[5])
    cv.put(21, 20, red[4])
    cv.put(22, 20, red[3])
    cv.put(23, 20, red[0])

    cv.put(19, 21, red[3])
    cv.put(20, 21, red[3])
    cv.put(21, 21, red[2])
    cv.put(22, 21, red[1])
    cv.put(23, 21, red[0])

    # Crisp thumb-crotch notch at (19, 22) and bottom outline of protruding thumb
    cv.hline(19, 22, 22, red[0])

    return cv.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-winter-curling-stones", (32, 16), make_curling_stones()),
        ("fa-winter-snow-plough", (48, 32), make_snow_plough()),
        ("fa-winter-mitten-basket", (32, 32), make_mitten_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()