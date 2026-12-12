import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP_RGBA = {
    name: [(*hex_to_rgb(c), 255) for c in colors]
    for name, colors in PALETTE.items()
}

ALLOWED_RGB = {
    hex_to_rgb(c)
    for colors in PALETTE.values()
    for c in colors
}


def col(ramp, idx):
    return RAMP_RGBA[ramp][idx]


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def pset(self, x, y, rgba):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), rgba)

    def pget(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, rgba):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.pset(x, y, rgba)

    def vline(self, x, y1, y2, rgba):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.pset(x, y, rgba)

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        self.draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)

    def fill_mask(self, mask_points, outline_rgba, shade_fn):
        pts = {(x, y) for (x, y) in mask_points if 0 <= x < self.w and 0 <= y < self.h}
        for (x, y) in pts:
            is_edge = (
                (x - 1, y) not in pts
                or (x + 1, y) not in pts
                or (x, y - 1) not in pts
                or (x, y + 1) not in pts
            )
            if is_edge:
                self.pset(x, y, outline_rgba)
            else:
                self.pset(x, y, shade_fn(x, y, pts))


def draw_leaf_lapdesk_sled():
    c = PixelCanvas(32, 32)

    # 1. Ground contact shadows under runners and sled frame
    c.hline(4, 10, 29, col("asphalt", 0))
    c.hline(3, 11, 28, col("asphalt", 1))
    c.hline(21, 27, 29, col("asphalt", 0))
    c.hline(20, 28, 28, col("asphalt", 1))
    c.hline(10, 21, 27, col("asphalt", 1))
    c.hline(11, 20, 26, col("asphalt", 0))

    # 2. Rear runner heels & riser posts peeking from behind the raised leaf back
    # Left rear runner heel
    for y in range(7, 14):
        c.pset(3, y, col("wood", 0))
        c.pset(4, y, col("wood", 5 if y < 10 else 4))
        c.pset(5, y, col("wood", 3))
        c.pset(6, y, col("wood", 0))
    c.hline(4, 5, 6, col("wood", 0))
    c.hline(4, 5, 14, col("wood", 0))

    # Right rear runner heel (shaded darker on right side)
    for y in range(7, 14):
        c.pset(25, y, col("wood", 0))
        c.pset(26, y, col("wood", 3 if y < 10 else 2))
        c.pset(27, y, col("wood", 2 if y < 10 else 1))
        c.pset(28, y, col("wood", 0))
    c.hline(26, 27, 6, col("wood", 0))
    c.hline(26, 27, 14, col("wood", 0))

    # 3. Front carved wooden crossbar / sled apron between runners (front face depth)
    c.hline(8, 23, 21, col("wood", 0))
    for x in range(8, 24):
        c.pset(x, 22, col("wood", 5 if x < 14 else (4 if x < 19 else 3)))
        c.pset(x, 23, col("wood", 4 if x < 13 else (3 if x < 19 else 2)))
        if x <= 11 or x >= 20:
            c.pset(x, 24, col("wood", 2 if x < 16 else 1))
            c.pset(x, 25, col("wood", 0))
        else:
            # Arched elven cutout under the apron
            c.pset(x, 24, col("wood", 0))
    # Decorative carved wood dowel highlights on apron
    c.pset(10, 23, col("wood", 6))
    c.pset(21, 23, col("wood", 4))

    # 4. Two curved wood runners extending forward with upward scroll curls
    left_runner = set()
    # Front strut & lower ski base
    for y in range(19, 28):
        for x in range(6, 9):
            left_runner.add((x, y))
    for x in range(4, 9):
        for y in range(26, 29):
            left_runner.add((x, y))
    # Front upward scroll curl on left runner
    curl_left = [
        (3, 25), (4, 25), (5, 25),
        (2, 24), (3, 24), (4, 24),
        (2, 23), (3, 23), (4, 23),
        (2, 22), (3, 22), (4, 22),
        (3, 21), (4, 21), (5, 21),
        (4, 26), (3, 26), (5, 27), (4, 27),
    ]
    left_runner.update(curl_left)
    left_runner.discard((8, 28))

    def shade_left_runner(x, y, pts):
        if y <= 23 and x <= 4:
            return col("wood", 6)
        if x <= 4 or (x == 6 and y < 25):
            return col("wood", 5)
        if y >= 27:
            return col("wood", 2)
        return col("wood", 4 if x <= 6 else 3)

    c.fill_mask(left_runner, col("wood", 0), shade_left_runner)
    # Extra crisp inner scroll detail on left curl
    c.pset(4, 22, col("wood", 6))
    c.pset(5, 22, col("wood", 0))

    right_runner = {(31 - x, y) for (x, y) in left_runner}

    def shade_right_runner(x, y, pts):
        if y <= 23 and x >= 27:
            return col("wood", 5)
        if x <= 24 and y < 25:
            return col("wood", 4)
        if y >= 27 or x >= 28:
            return col("wood", 1)
        return col("wood", 3 if x <= 26 else 2)

    c.fill_mask(right_runner, col("wood", 0), shade_right_runner)
    c.pset(27, 22, col("wood", 5))
    c.pset(26, 22, col("wood", 0))

    # 5. Broad copper-colored beech leaf sloping writing surface (top plane)
    # Petiole / stem at top
    c.pset(14, 1, col("orange", 0))
    c.pset(15, 1, col("orange", 0))
    c.pset(14, 2, col("orange", 0))
    c.pset(15, 2, col("orange", 4))
    c.pset(16, 2, col("orange", 0))
    c.pset(15, 3, col("orange", 4))
    c.pset(16, 3, col("orange", 2))
    c.pset(14, 3, col("orange", 0))
    c.pset(17, 3, col("orange", 0))

    # Beech leaf blade with characteristic serrated wave teeth along margins
    leaf_spans = {
        3: (12, 19),
        4: (9, 22),
        5: (7, 24),
        6: (5, 26),   # tooth
        7: (6, 25),
        8: (5, 26),
        9: (4, 27),   # tooth
        10: (5, 26),
        11: (4, 27),
        12: (3, 28),  # widest tooth
        13: (4, 27),
        14: (5, 26),
        15: (4, 27),  # tooth
        16: (6, 25),
        17: (7, 24),
        18: (8, 23),
    }
    leaf_pts = set()
    for y, (x1, x2) in leaf_spans.items():
        for x in range(x1, x2 + 1):
            leaf_pts.add((x, y))

    def shade_copper_leaf(x, y, pts):
        # Central midrib
        if x == 15 and 4 <= y <= 16:
            return col("orange", 2)
        if x == 16 and 4 <= y <= 16:
            return col("orange", 4 if y < 11 else 3)

        # Parallel herringbone beech lateral veins
        if x < 15:
            d = (15 - x)
            vein_phase = (y + (d * 2) // 5) % 3
            if vein_phase == 0 and d >= 2:
                return col("orange", 2 if x > 9 else 3)
            if vein_phase == 1 and d >= 2 and y < 13:
                return col("orange", 5 if x < 12 and y < 10 else 4)
        else:
            d = (x - 16)
            vein_phase = (y + (d * 2) // 5) % 3
            if vein_phase == 0 and d >= 2:
                return col("orange", 1)
            if vein_phase == 1 and d >= 2 and y < 12:
                return col("orange", 3)

        # Smooth top-left to bottom-right burnished copper gradient
        score = (x - 5) * 0.7 + (y - 4) * 0.85
        if score < 6.5:
            return col("orange", 5)
        if score < 12.5:
            return col("orange", 4)
        if score < 19.5:
            return col("orange", 3)
        return col("orange", 2)

    c.fill_mask(leaf_pts, col("orange", 0), shade_copper_leaf)
    # Re-open stem join cleanly
    c.pset(15, 3, col("orange", 4))
    c.pset(16, 3, col("orange", 3))

    # 6. Blank sheet resting on the sloping leaf surface
    # Cast shadow of sheet onto copper leaf on right side
    for y in range(8, 17):
        sx = 21 if y < 10 else 22
        c.pset(sx, y, col("orange", 1))

    sheet_pts = set()
    for y in range(7, 18):
        x1, x2 = (11, 20) if y < 10 else (10, 21)
        for x in range(x1, x2 + 1):
            sheet_pts.add((x, y))

    def shade_blank_sheet(x, y, pts):
        # Subtle turned top-right corner cue
        if x == 19 and y == 8:
            return col("white", 4)
        score = (x - 10) + (y - 7)
        if score < 7:
            return col("white", 6)
        if score < 14:
            return col("white", 5)
        return col("white", 4)

    c.fill_mask(sheet_pts, col("white", 0), shade_blank_sheet)

    # 7. Folded lower edge of the copper beech leaf overlapping & holding the blank sheet
    fold_pts = set()
    for x in range(7, 25):
        # Gentle upward curve at outer wings of the folded leaf lip
        wing = 1 if (x <= 9 or x >= 22) else 0
        y_top = 16 - wing
        y_bot = 21 - wing
        for y in range(y_top, y_bot + 1):
            fold_pts.add((x, y))

    def shade_folded_lip(x, y, pts):
        wing = 1 if (x <= 9 or x >= 22) else 0
        rel_y = y - (16 - wing)
        # Rolled upper lip catching bright top-left light right below top outline
        if rel_y == 1:
            if x < 16:
                return col("orange", 5)
            if x < 21:
                return col("orange", 4)
            return col("orange", 3)
        # Underside vein ribs curving around the folded pocket front face
        if x in (11, 15, 19) and rel_y >= 2:
            return col("orange", 2 if rel_y == 2 else 1)
        if rel_y == 2:
            return col("orange", 4 if x < 13 else (3 if x < 19 else 2))
        if rel_y == 3:
            return col("orange", 3 if x < 12 else (2 if x < 18 else 1))
        return col("orange", 1)

    c.fill_mask(fold_pts, col("orange", 0), shade_folded_lip)

    return c.img


def draw_poppy_parade_drum():
    c = PixelCanvas(32, 32)

    # 1. Ground contact shadow under forked stand base
    c.hline(8, 23, 30, col("asphalt", 0))
    c.hline(7, 24, 29, col("asphalt", 1))

    # 2. Forked wooden stand (carved base, Y-hub, and sweeping fork arms)
    stand_pts = set()
    # Arched base feet
    for x in range(7, 25):
        for y in range(27, 30):
            if not (13 <= x <= 18 and y == 29):
                stand_pts.add((x, y))
    # Central pedestal hub
    for x in range(12, 20):
        for y in range(23, 28):
            stand_pts.add((x, y))
    # Left fork arm curving up to hold angled drum (higher pivot on left)
    for y in range(10, 26):
        t = (25 - y) / 15.0
        cx = 13.0 - 9.2 * (t ** 0.78)
        for x in range(int(round(cx - 1.5)), int(round(cx + 1.6)) + 1):
            stand_pts.add((x, y))
    # Right fork arm curving up to hold angled drum (lower pivot on right)
    for y in range(12, 26):
        t = (25 - y) / 13.0
        cx = 18.0 + 9.2 * (t ** 0.78)
        for x in range(int(round(cx - 1.5)), int(round(cx + 1.6)) + 1):
            stand_pts.add((x, y))

    def shade_stand(x, y, pts):
        # Top-left lighting on wooden stand
        if (x, y - 1) not in pts or ((x - 1, y) not in pts and x < 18):
            return col("wood", 6 if x < 15 else 5)
        if x < 10:
            return col("wood", 5 if y < 18 else 4)
        if x > 22:
            return col("wood", 3 if y < 18 else 2)
        if y >= 27:
            return col("wood", 4 if x < 15 else 2)
        return col("wood", 3)

    c.fill_mask(stand_pts, col("wood", 0), shade_stand)

    # Drum tilt helper: drum rests at a clear jaunty angle in the forked stand
    def drum_tilt(x):
        return 0.14 * (x - 15.5)

    # 3. Lower drum resonant base & golden parade collar sitting in stand fork
    base_pts = set()
    for x in range(10, 22):
        ty = drum_tilt(x)
        y_bot = int(round(23.5 + ty - 0.06 * ((x - 15.5) ** 2)))
        for y in range(19, y_bot + 1):
            base_pts.add((x, y))

    def shade_drum_base(x, y, pts):
        if (x, y + 1) not in pts or (x, y + 2) not in pts:
            # Golden elven bottom trim ring
            return col("yellow", 4 if x < 14 else (3 if x < 18 else 2))
        return col("red", 2 if x < 16 else 1)

    c.fill_mask(base_pts, col("red", 0), shade_drum_base)

    # 4. Petal 1 (Back-Left poppy petal cupping upper-left of drumhead)
    petal1_pts = set()
    for y in range(2, 14):
        for x in range(4, 17):
            dx = (x - 10.6) * math.cos(-0.28) - (y - 7.6) * math.sin(-0.28)
            dy = (x - 10.6) * math.sin(-0.28) + (y - 7.6) * math.cos(-0.28)
            scallop = 0.08 * math.sin((x - 5) * 1.1)
            if (dx / 6.1) ** 2 + (dy / 4.7) ** 2 <= 1.0 + scallop:
                petal1_pts.add((x, y))

    def shade_petal1(x, y, pts):
        if y <= 5 or (x <= 7 and y <= 9):
            return col("red", 5)
        if y <= 7 or x <= 9:
            return col("red", 4)
        return col("red", 3 if x < 14 else 2)

    c.fill_mask(petal1_pts, col("red", 0), shade_petal1)

    # 5. Petal 2 (Back-Right poppy petal overlapping Petal 1 and cupping upper-right)
    petal2_pts = set()
    for y in range(3, 15):
        for x in range(14, 27):
            dx = (x - 20.2) * math.cos(0.30) - (y - 9.0) * math.sin(0.30)
            dy = (x - 20.2) * math.sin(0.30) + (y - 9.0) * math.cos(0.30)
            scallop = 0.08 * math.sin((x - 14) * 1.1)
            if (dx / 6.1) ** 2 + (dy / 4.7) ** 2 <= 1.0 + scallop:
                petal2_pts.add((x, y))

    def shade_petal2(x, y, pts):
        if y <= 6 and x < 23:
            return col("red", 4)
        if y <= 9 and x < 24:
            return col("red", 3)
        return col("red", 2 if x < 24 else 1)

    c.fill_mask(petal2_pts, col("red", 0), shade_petal2)

    # 6. Taut angled cream drumhead (top plane, ~38% of drum height)
    head_pts = set()
    for y in range(5, 18):
        for x in range(6, 26):
            ty = drum_tilt(x)
            nx = (x - 15.5) / 9.1
            ny = (y - (10.8 + ty)) / 4.6
            if nx * nx + ny * ny <= 1.0:
                head_pts.add((x, y))

    def shade_drumhead(x, y, pts):
        ty = drum_tilt(x)
        cy = 10.8 + ty
        # Subtle resonant center ring cue
        dist_c = math.hypot((x - 15.5) * 0.55, y - cy)
        if 1.7 <= dist_c <= 2.3 and x >= 14:
            return col("cream", 4)
        score = (x - 7) * 0.45 + (y - (cy - 4.0)) * 1.1
        if score < 4.5:
            return col("cream", 6)
        if score < 8.8:
            return col("cream", 5)
        if score < 11.8:
            return col("cream", 4)
        return col("cream", 3)

    c.fill_mask(head_pts, col("cream", 0), shade_drumhead)

    # 7. Petal 4 (Front-Right poppy petal cupping lower-right drumhead & forming front shell)
    petal4_pts = set()
    for y in range(10, 24):
        for x in range(13, 27):
            ty = drum_tilt(x)
            # Outer broad drum shell contour
            nx = (x - 15.8) / 10.4
            ny = (y - (14.4 + ty)) / 8.0
            # Scalloped upper cupping lip rising over lower-right rim of cream drumhead
            upper_lip = 14.1 + 0.14 * (x - 16) - 0.038 * ((x - 16) ** 2)
            if nx * nx + ny * ny <= 1.0 and y >= upper_lip:
                petal4_pts.add((x, y))

    def shade_petal4(x, y, pts):
        # Crisp bright curled upper petal lip right below top outline
        if (x, y - 1) in pts and (x, y - 2) not in pts and x <= 24:
            return col("red", 4)
        # Dark poppy petal basal accent near bottom center
        if 16 <= x <= 19 and y >= 20:
            return col("red", 0 if y == 21 and x == 18 else 1)
        # Subtle shadow cast by overlapping Petal 3 along x=18..19
        if x <= 18:
            return col("red", 1 if y > 18 else 2)
        if x >= 24 or y >= 21:
            return col("red", 1)
        if y <= 16 and x <= 22:
            return col("red", 3)
        return col("red", 2)

    c.fill_mask(petal4_pts, col("red", 0), shade_petal4)

    # 8. Petal 3 (Front-Left poppy petal cupping lower-left drumhead & overlapping Petal 4)
    petal3_pts = set()
    for y in range(8, 24):
        for x in range(5, 19):
            ty = drum_tilt(x)
            nx = (x - 15.3) / 10.4
            ny = (y - (14.2 + ty)) / 8.0
            upper_lip = 9.0 + 0.60 * (x - 5) - 0.015 * ((x - 5) ** 2)
            right_overlap = 17.9 - 0.065 * ((y - 16.5) ** 2)
            if nx * nx + ny * ny <= 1.0 and y >= upper_lip and x <= right_overlap:
                petal3_pts.add((x, y))

    def shade_petal3(x, y, pts):
        # Bright top-left lit curled lip cupping the cream drumhead
        if (x, y - 1) in pts and (x, y - 2) not in pts:
            return col("red", 5 if x < 14 else 4)
        # Characteristic dark poppy basal blotch near base of petal
        if 11 <= x <= 14 and y >= 19:
            return col("red", 0 if (x == 12 and y == 20) else 1)
        # Delicate radial petal rib highlights
        if (x + y) % 5 == 0 and 8 <= x <= 15 and 13 <= y <= 18:
            return col("red", 4)
        score = (x - 5) * 0.45 + (y - 10) * 0.75
        if score < 4.2:
            return col("red", 5)
        if score < 7.8:
            return col("red", 4)
        if score < 11.2:
            return col("red", 3)
        return col("red", 2)

    c.fill_mask(petal3_pts, col("red", 0), shade_petal3)

    # 9. Outer fork arm clasp tips & brass pivot studs flanking the drum sides
    # Left fork tip & brass stud at (4, 11)
    c.rect(2, 9, 5, 14, fill=col("wood", 5), outline=col("wood", 0))
    c.vline(3, 10, 13, col("wood", 6))
    c.pset(3, 11, col("yellow", 5))
    c.pset(4, 11, col("yellow", 3))
    c.pset(3, 12, col("yellow", 3))
    c.pset(4, 12, col("yellow", 0))

    # Right fork tip & brass stud at (27, 13)
    c.rect(26, 11, 29, 16, fill=col("wood", 3), outline=col("wood", 0))
    c.vline(28, 12, 15, col("wood", 2))
    c.pset(27, 13, col("yellow", 4))
    c.pset(28, 13, col("yellow", 2))
    c.pset(27, 14, col("yellow", 2))
    c.pset(28, 14, col("yellow", 0))

    return c.img


def draw_seedpod_bowling_ramp():
    c = PixelCanvas(48, 16)

    # Smooth linear slope offset from left raised end (x=5 -> dy=0) to right lower end (x=43 -> dy=4)
    def pod_dy(x):
        if x <= 5:
            return 0
        if x >= 43:
            return 4
        return int(round((x - 5) * 4.0 / 38.0))

    # 1. Ground contact shadows under low wooden wedge and lower pod touchdown
    c.hline(4, 29, 15, col("asphalt", 0))
    c.pset(3, 15, col("asphalt", 1))
    c.pset(30, 15, col("asphalt", 1))
    c.hline(38, 44, 15, col("asphalt", 0))
    c.pset(37, 15, col("asphalt", 1))
    c.pset(45, 15, col("asphalt", 1))

    # 2. Low wooden wedge supporting the raised left/middle section (3/4 top-down block)
    # Left 3/4 receding end-face of the wooden wedge block (x=3..5, y=9..14)
    for y in range(9, 15):
        for x in range(3, 6):
            if y == 9 or y == 14 or x == 3:
                c.pset(x, y, col("wood", 0))
            else:
                c.pset(x, y, col("wood", 5 if y <= 11 else 4))

    # Front tapering face + visible 3/4 upper cradle ledge of the wooden wedge (x=6..30)
    for x in range(6, 31):
        dy = pod_dy(x)
        y_top = 10 + dy
        if y_top >= 14:
            c.pset(x, 14, col("wood", 0))
            continue
        # Bottom outline on floor
        c.pset(x, 14, col("wood", 0))
        # Vertical corner highlight where 3/4 left face meets front wedge face
        if x == 6:
            for y in range(10, 14):
                c.pset(6, y, col("wood", 6 if y <= 11 else 5))
            continue
        # Wedge toe outline
        if x >= 29:
            for y in range(y_top, 14):
                c.pset(x, y, col("wood", 0 if x == 30 else 2))
            continue
        # 3/4 visible top bevel ledge directly beneath the pod belly
        c.pset(x, y_top + 1, col("wood", 6 if x < 17 else (5 if x < 24 else 4)))
        # Woodgrain front face rows
        for y in range(y_top + 2, 14):
            grain = ((x // 4) + y) % 2
            if y == 12:
                c.pset(x, y, col("wood", 4 if grain == 0 and x < 20 else 3))
            else:
                c.pset(x, y, col("wood", 3 if grain == 0 and x < 16 else 2))
    # Small carved wooden peg accent on the wedge front face
    c.pset(11, 12, col("cedar", 5))
    c.pset(12, 12, col("wood", 1))

    # 3. Split green pod with curled lips forming a 3/4 sloping lane (x=5..43)
    for x in range(5, 44):
        dy = pod_dy(x)
        lit_left = x < 23
        # Back curled lip (top outline, rolled green crest, overhang inner shadow)
        c.pset(x, dy + 1, col("foliage", 0))
        c.pset(x, dy + 2, col("foliage", 6 if lit_left else 5))
        c.pset(x, dy + 3, col("foliage", 2 if (x % 9 != 0) else 3))

        # Interior concave sloping bowling lane (top plane of the split pod)
        c.pset(x, dy + 4, col("moss", 3))
        c.pset(x, dy + 5, col("moss", 5 if x < 26 else 4))
        c.pset(x, dy + 6, col("moss", 2))

        # Front curled lip (bright outward-rolled crest + dark curl-under crease)
        c.pset(x, dy + 7, col("foliage", 6 if x < 27 else 5))
        c.pset(x, dy + 8, col("foliage", 2))

        # Exterior rounded green pod front face / belly + natural pod segment ribs
        is_rib = (x in (11, 17, 23, 29, 35, 41))
        if is_rib:
            c.pset(x, dy + 9, col("foliage", 3 if x < 26 else 2))
        else:
            c.pset(x, dy + 9, col("foliage", 4 if x < 28 else 3))

        # Bottom dark foliage outline of the pod
        c.pset(x, dy + 10, col("foliage", 0))

    # Smooth 1px step-transition corners along the top & bottom pod outlines
    for x in (9, 19, 28, 38):
        dy = pod_dy(x)
        c.pset(x + 1, dy + 1, col("foliage", 0))
        c.pset(x, dy + 11, col("foliage", 0))

    # 4. Raised left pod calyx end-cap & curled stem (x=1..4)
    # Closed curved end-wall of the split pod at x=4 wrapping the raised end
    c.pset(4, 2, col("foliage", 0))
    c.pset(4, 3, col("foliage", 6))
    c.pset(4, 4, col("foliage", 5))
    c.pset(4, 5, col("foliage", 5))
    c.pset(4, 6, col("foliage", 4))
    c.pset(4, 7, col("foliage", 5))
    c.pset(4, 8, col("foliage", 3))
    c.pset(4, 9, col("foliage", 0))
    # Curled green pod stem at x=1..3
    for pt in [(3, 2), (2, 1), (1, 1), (1, 2), (1, 3), (2, 4), (3, 5), (3, 7), (3, 8)]:
        c.pset(pt[0], pt[1], col("foliage", 0))
    c.pset(2, 2, col("foliage", 6))
    c.pset(2, 3, col("foliage", 5))
    c.pset(3, 3, col("foliage", 5))
    c.pset(3, 4, col("foliage", 4))
    c.pset(3, 6, col("foliage", 4))

    # 5. Lower right tapered open pod spout tip (x=44..46) where the lane exits
    c.pset(44, 6, col("foliage", 0))
    c.pset(44, 7, col("foliage", 5))
    c.pset(44, 8, col("moss", 3))
    c.pset(44, 9, col("moss", 4))
    c.pset(44, 10, col("moss", 3))
    c.pset(44, 11, col("foliage", 5))
    c.pset(44, 12, col("foliage", 3))
    c.pset(44, 13, col("foliage", 0))

    c.pset(45, 7, col("foliage", 0))
    c.pset(45, 8, col("foliage", 4))
    c.pset(45, 9, col("moss", 4))
    c.pset(45, 10, col("foliage", 4))
    c.pset(45, 11, col("foliage", 2))
    c.pset(45, 12, col("foliage", 0))

    c.pset(46, 9, col("foliage", 0))
    c.pset(46, 10, col("foliage", 0))

    # 6. One ivory ball nestled at the raised left end of the sloping lane (x=6..10, y=2..6)
    # Contact & cast shadow of the ball inside the green lane trough
    c.pset(11, 4, col("moss", 2))
    c.pset(11, 5, col("moss", 1))
    c.pset(11, 6, col("moss", 0))
    c.pset(12, 5, col("moss", 2))

    ball_pts = set()
    for y in range(2, 7):
        for x in range(6, 11):
            if abs(x - 8) + abs(y - 4) < 4:
                ball_pts.add((x, y))

    ball_shades = {
        (7, 3): 6,
        (8, 3): 5,
        (7, 4): 5,
        (9, 3): 4,
        (8, 4): 4,
        (7, 5): 4,
        (9, 4): 3,
        (8, 5): 3,
        (9, 5): 2,
    }

    def shade_ivory_ball(x, y, pts):
        return col("cream", ball_shades.get((x, y), 4))

    c.fill_mask(ball_pts, col("cream", 0), shade_ivory_ball)

    # Front curled pod lip gently overlapping the very bottom of the ball so it sits inside the lane
    c.hline(7, 9, 7, col("foliage", 6))

    return c.img


def validate_sprite(sprite_id, img, expected_size):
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
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-leaf-lapdesk-sled", (32, 32), draw_leaf_lapdesk_sled()),
        ("fa-elven-poppy-parade-drum", (32, 32), draw_poppy_parade_drum()),
        ("fa-elven-seedpod-bowling-ramp", (48, 16), draw_seedpod_bowling_ramp()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()