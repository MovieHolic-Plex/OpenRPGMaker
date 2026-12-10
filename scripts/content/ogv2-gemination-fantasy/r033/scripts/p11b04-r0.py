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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for shades in PAL.values() for c in shades}


class SpriteCanvas:
    def __init__(self, width=32, height=32):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, color)

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        if fill is not None:
            self.draw.rectangle([x1, y1, x2, y2], fill=fill)
        if outline is not None:
            self.draw.rectangle([x1, y1, x2, y2], outline=outline)

    def line(self, x1, y1, x2, y2, color):
        self.draw.line([x1, y1, x2, y2], fill=color, width=1)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: unexpected mode/size {img.mode} {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_clipper_bow_seat():
    """
    fa-harbor-clipper-bow-seat (32x32):
    A cut-down teal wooden ship bow pointing left in 3/4 top-down perspective,
    resting stably on a wide flat timber cradle foot. Curved V-shaped wooden
    gunwales enclose a recessed triangular athwartships-planked cream bench seat,
    with painted cream/gold sheer trim, curved teal hull strakes, and a riveted
    copper keel strip along the forefoot and keel.
    """
    c = SpriteCanvas(32, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    teal = PAL["teal"]
    cream = PAL["cream"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow (opaque dark ramp pixels)
    c.hline(7, 28, 30, asphalt[0])
    c.hline(5, 6, 30, pavement[0])
    c.hline(29, 30, 30, pavement[0])
    c.put(5, 29, pavement[0])
    c.put(30, 29, pavement[0])

    # 2. Wide flat timber cradle foot / skid base (y=26..29)
    c.rect(5, 27, 29, 29, fill=wood[2], outline=wood[0])
    # Lit top bevel of the flat timber foot (y=27)
    c.hline(6, 11, 27, wood[6])
    c.hline(12, 18, 27, wood[5])
    c.hline(19, 24, 27, wood[4])
    c.hline(25, 28, 27, wood[3])
    # Front face wood grain & joinery details (y=28)
    c.hline(6, 14, 28, wood[3])
    c.hline(15, 23, 28, wood[2])
    c.hline(24, 28, 28, wood[1])
    c.put(8, 28, wood[4])
    c.put(9, 28, wood[4])
    c.put(17, 28, wood[3])
    # Chock seams and iron bolts on timber base
    c.vline(10, 27, 28, wood[1])
    c.vline(24, 27, 28, wood[1])
    c.put(8, 28, steel[2])
    c.put(26, 28, steel[1])
    # Fore & aft stepped timber cradle chocks supporting the keel ends (y=26)
    c.put(6, 26, wood[0])
    c.put(7, 26, wood[4])
    c.put(8, 26, wood[3])
    c.put(26, 26, wood[2])
    c.put(27, 26, wood[1])
    c.put(28, 26, wood[0])

    # Helper curves for the V-shaped clipper bow (x in 3..28)
    def y_far(x):
        if x <= 4:
            return 8
        if x <= 6:
            return 7
        if x <= 12:
            return 6
        return 5

    def y_near(x):
        if x <= 3:
            return 9
        if x <= 5:
            return 10
        if x <= 8:
            return 11
        if x <= 12:
            return 12
        if x <= 18:
            return 13
        return 14

    def x_stem(y):
        table = {
            8: 2, 9: 2, 10: 2,
            11: 3, 12: 3, 13: 3,
            14: 4, 15: 4, 16: 4,
            17: 5, 18: 5, 19: 5,
            20: 6, 21: 6,
            22: 7, 23: 7,
            24: 8, 25: 9,
        }
        return table.get(y, 9)

    # 3. Front outer hull face: teal wooden planking + painted trim (up to x=27)
    for y in range(10, 25):
        xs = x_stem(y) + 1
        for x in range(xs, 28):
            yn = y_near(x)
            if y >= yn + 2:
                dy = y - (yn + 2)
                # Base shading across curved clipper bow (top-left light, darker toward keel & aft)
                if y >= 23:
                    col = teal[0] if x >= 21 else teal[1]
                elif dy <= 2 and x <= 14:
                    col = teal[4] if (x <= 10 and dy == 1) else teal[3]
                elif dy <= 4 and x <= 20:
                    col = teal[3] if x <= 13 else teal[2]
                elif x >= 23 or y >= 21:
                    col = teal[1]
                else:
                    col = teal[2]

                # Curved clinker hull plank strake seams following the sheer
                if dy in (3, 6, 9):
                    if col in (teal[4], teal[3]):
                        col = teal[1]
                    else:
                        col = teal[0]
                c.put(x, y, col)

    # Subtle vertical hull plank butt-joints and treenails
    c.put(12, 18, teal[1])
    c.put(12, 19, teal[1])
    c.put(19, 20, teal[0])
    c.put(19, 21, teal[0])
    c.put(15, 22, teal[0])

    # Painted sheer trim band right under the near gunwale + gold bow trailboard scroll
    for x in range(4, 28):
        yt = y_near(x) + 2
        if x <= 13:
            c.put(x, yt, cream[5])
        elif x <= 21:
            c.put(x, yt, cream[4])
        else:
            c.put(x, yt, cream[2])

    # Gold pinstripe & hawsehole accent near the bow prow
    for x in range(5, 13):
        yg = y_near(x) + 3
        c.put(x, yg, yellow[4] if x <= 9 else yellow[3])
    # Classic bow hawsehole ring
    c.put(7, 14, yellow[3])
    c.put(8, 14, darkwood[0])
    c.put(9, 14, yellow[2])

    # 4. Top plane interior: V-shaped gunwales, recessed far bulwark, & triangular cream plank seat
    for x in range(4, 28):
        yf = y_far(x)
        yn = y_near(x)

        # Far gunwale rail (2px: wood[0] outer outline + lit cedar top)
        c.put(x, yf, wood[0])
        if x <= 12:
            c.put(x, yf + 1, cedar[5] if 6 <= x <= 10 else cedar[4])
        elif x <= 21:
            c.put(x, yf + 1, cedar[4])
        else:
            c.put(x, yf + 1, cedar[3])

        # Fill interior between yf+2 and yn-1
        top_in = yf + 2
        bot_in = yn - 1
        if top_in <= bot_in:
            if x <= 5:
                # Narrow recessed forepeak hollow right behind the stem
                for y in range(top_in, bot_in + 1):
                    c.put(x, y, darkwood[1] if y == top_in else teal[0])
            elif x <= 25:
                # Far inner teal bulwark wall (1px visible above recessed seat where wide enough)
                seat_top = top_in
                if bot_in - top_in >= 2 and x >= 8:
                    c.put(x, top_in, teal[0] if x >= 20 else teal[1])
                    seat_top = top_in + 1

                # Triangular cream-painted wooden plank seat spanning across the V-bow
                is_seam = x in (10, 14, 18, 22)
                is_end_lip = (x == 25)
                for y in range(seat_top, bot_in + 1):
                    if is_end_lip:
                        c.put(x, y, cream[1] if y < bot_in else cream[0])
                    elif is_seam:
                        c.put(x, y, cream[1] if y < bot_in else cream[0])
                    else:
                        # Top-left lit plank shading across each athwartships board
                        plank_offset = (x - 6) % 4
                        if y == seat_top and x <= 18:
                            col = cream[2]  # subtle recess shadow under far inner wall
                        elif y == bot_in:
                            col = cream[3] if x <= 18 else cream[2]
                        elif plank_offset == 1 and x <= 20:
                            col = cream[6] if x <= 13 else cream[5]
                        else:
                            col = cream[5] if x <= 16 else cream[4]
                        c.put(x, y, col)

                # Tiny plank fastener pegs near top & bottom of wider seat boards
                if x in (12, 16, 20, 24) and bot_in - seat_top >= 2:
                    c.put(x, seat_top + 1, cream[2])
                    if bot_in - seat_top >= 3:
                        c.put(x, bot_in - 1, cream[1])
            else:
                # Cut-open aft end (x=26..27) showing hull depth & dark floor ribs below seat
                c.put(x, top_in, teal[0])
                for y in range(top_in + 1, bot_in + 1):
                    c.put(x, y, darkwood[0] if (x == 26 or y == top_in + 1) else darkwood[2])

        # Near gunwale rail (2px: bright cedar top plane + dark wood lower overhang lip)
        if x <= 15:
            c.put(x, yn, cedar[5] if 6 <= x <= 12 else cedar[4])
        elif x <= 23:
            c.put(x, yn, cedar[4])
        else:
            c.put(x, yn, cedar[3])
        c.put(x, yn + 1, wood[1] if x <= 20 else wood[0])

    # 5. Cut-off right hull bulkhead cross-section (x=28..29)
    c.vline(28, 5, 24, wood[2])
    c.vline(28, 15, 24, wood[1])
    c.put(28, 5, wood[0])
    c.vline(29, 6, 24, wood[0])

    # 6. Clipper prow cap, carved stempost, and copper keel strip
    # Stub bowsprit / prow figurehead scroll at left tip (x=1..4, y=8..11)
    c.put(1, 8, wood[0])
    c.put(1, 9, wood[0])
    c.put(2, 8, wood[0])
    c.put(2, 9, cedar[4])
    c.put(3, 8, wood[0])
    c.put(3, 9, cedar[5])
    c.put(3, 10, yellow[4])
    c.put(4, 11, yellow[3])

    # Upper wooden stempost (y=10..17)
    for y in range(10, 18):
        xs = x_stem(y)
        c.put(xs, y, wood[0])
        c.put(xs + 1, y, cedar[4] if y <= 13 else wood[4])

    # Gleaming copper forefoot sheathing (y=18..24)
    for y in range(18, 25):
        xs = x_stem(y)
        c.put(xs, y, orange[0])
        c.put(xs + 1, y, orange[4] if y <= 21 else orange[3])
        if y >= 21:
            c.put(xs + 2, y, orange[2] if (y % 2 == 1) else orange[3])

    # Horizontal riveted copper keel strip right above the flat timber foot (x=9..25, y=25..26)
    for x in range(9, 26):
        if x <= 14:
            top_c = orange[5] if (x % 3 == 0) else orange[4]
            bot_c = orange[2]
        elif x <= 20:
            top_c = orange[4] if (x % 3 == 0) else orange[3]
            bot_c = orange[1]
        else:
            top_c = orange[3] if (x % 3 == 0) else orange[2]
            bot_c = orange[0]
        c.put(x, 25, top_c)
        c.put(x, 26, bot_c)
    c.put(8, 25, orange[0])

    return c.img


def draw_tarred_crow_nest():
    """
    fa-harbor-tarred-crow-nest (32x32):
    A round barrel-shaped ship's lookout basket made of flared tarred dark-wood
    staves bound with curved iron hoops, lying on its side on the dock in 3/4
    top-down view. Features an open spindle wooden railing around its top rim,
    an empty hollow oval opening with a deep boarding notch in the near rim,
    and a braided hemp-and-wood rope ladder hanging down from the notch onto the dock.
    """
    c = SpriteCanvas(32, 32)
    darkwood = PAL["darkwood"]
    kuro = PAL["kuro"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadows (under barrel, lower handrail rim, and draped rope ladder)
    c.hline(5, 22, 23, asphalt[0])
    c.hline(4, 23, 22, asphalt[0])
    c.put(3, 21, pavement[0])
    c.hline(6, 21, 24, pavement[0])
    # Shadow under lower handrail ring
    c.hline(22, 26, 24, asphalt[0])
    c.put(27, 24, pavement[0])
    # Shadow under rope ladder on dock foreground
    c.hline(12, 18, 26, asphalt[0])
    c.hline(11, 17, 28, asphalt[0])
    c.hline(10, 17, 30, pavement[0])
    c.put(18, 29, pavement[0])

    # Geometry helpers for the 3D oval mouth and outer railing ring
    mouth_cx, mouth_cy = 19.5, 13.5
    mouth_rx, mouth_ry = 3.5, 8.5

    rail_cx, rail_cy = 24.0, 13.5
    rail_rx, rail_ry = 4.0, 9.5

    def x_rail_far(y):
        dy = (y - rail_cy) / rail_ry
        if abs(dy) > 1.0:
            return None
        return int(round(rail_cx + rail_rx * math.sqrt(max(0.0, 1.0 - dy * dy))))

    def x_rail_near(y):
        dy = (y - rail_cy) / rail_ry
        if abs(dy) > 1.0:
            return None
        return int(round(rail_cx - rail_rx * math.sqrt(max(0.0, 1.0 - dy * dy))))

    def x_mouth_far(y):
        dy = (y - mouth_cy) / mouth_ry
        if abs(dy) > 1.0:
            return None
        return int(round(mouth_cx + mouth_rx * math.sqrt(max(0.0, 1.0 - dy * dy))))

    def x_mouth_near(y):
        dy = (y - mouth_cy) / mouth_ry
        if abs(dy) > 1.0:
            return None
        base = int(round(mouth_cx - mouth_rx * math.sqrt(max(0.0, 1.0 - dy * dy))))
        # Deep U-shaped boarding notch cut into the near rim (y=13..17)
        if y in (14, 15, 16):
            return base - 3
        if y in (13, 17):
            return base - 2
        return base

    # 2. Far side of the top-rim railing (drawn behind the mouth rim, leaving open transparent gaps)
    far_spindle_rows = [
        (6, wood[0], cedar[3]),
        (10, wood[3], wood[1]),
        (15, wood[2], wood[0]),
        (19, wood[1], wood[0]),
    ]
    for sy, top_col, bot_col in far_spindle_rows:
        xm = x_mouth_far(sy)
        xr = x_rail_far(sy)
        if xm is not None and xr is not None:
            c.hline(xm, xr - 1, sy, top_col)
            xr2 = x_rail_far(sy + 1)
            xm2 = x_mouth_far(sy + 1)
            if xm2 is not None and xr2 is not None:
                c.hline(xm2, xr2 - 1, sy + 1, bot_col)

    # Far arc of the outer wooden handrail ellipse (x=24..28, y=4..23)
    for y in range(4, 24):
        xr = x_rail_far(y)
        if xr is None:
            continue
        c.put(xr, y, wood[0])
        if y in (4, 23):
            c.put(xr - 1, y, wood[0])
        elif y <= 9:
            c.put(xr - 1, y, cedar[3])
        elif y <= 14:
            c.put(xr - 1, y, wood[4])
        elif y <= 19:
            c.put(xr - 1, y, wood[2])
        else:
            c.put(xr - 1, y, wood[1])

    # 3. Empty oval opening interior & far basket rim (x=13..23, y=5..22)
    for y in range(5, 23):
        x_start = x_mouth_near(y)
        x_end = x_mouth_far(y)
        if x_start is None or x_end is None:
            continue
        for x in range(x_start, x_end + 1):
            if x == x_end:
                c.put(x, y, darkwood[0])
            elif x == x_end - 1 and y not in (5, 22):
                c.put(x, y, wood[2] if y <= 13 else darkwood[2])
            elif y in (5, 22):
                c.put(x, y, darkwood[0])
            else:
                # Deep hollow interior with faint concave inner staves & inner iron hoop
                if y <= 12 or x <= 17:
                    col = kuro[0] if (y % 3 != 0) else darkwood[0]
                else:
                    if y in (15, 18, 20):
                        col = darkwood[0]
                    elif x == 20:
                        col = steel[1] if y <= 17 else steel[0]
                    else:
                        col = darkwood[2] if (y >= 16 and x >= 19) else darkwood[1]
                c.put(x, y, col)

    # 4. Flared tarred-wood barrel body & curved iron barrel hoops (x=2..19, y=5..22)
    def y_barrel_top(x):
        if x <= 5:
            return 7
        if x <= 10:
            return 6
        return 5

    def y_barrel_bot(x):
        if x <= 5:
            return 19
        if x <= 9:
            return 20
        if x <= 14:
            return 21
        return 22

    def x_barrel_left(y):
        dy = (y - 13.0) / 6.5
        if abs(dy) > 1.0:
            return 6
        return int(round(4.6 - 2.6 * math.sqrt(max(0.0, 1.0 - dy * dy))))

    def hoop_curve(y):
        dy = (y - 13.5) / 9.0
        if abs(dy) > 1.0:
            return 0
        return int(round(-2.0 * math.sqrt(max(0.0, 1.0 - dy * dy))))

    for y in range(5, 23):
        xl = x_barrel_left(y)
        x_limit = x_mouth_near(y)
        if x_limit is None:
            x_limit = 19
        hc = hoop_curve(y)
        hoop1_xs = {7 + hc, 8 + hc}
        hoop2_xs = {13 + hc, 14 + hc}

        for x in range(xl, x_limit + 1):
            yt = y_barrel_top(x)
            yb = y_barrel_bot(x)
            if y < yt or y > yb:
                continue

            v = (y - yt) / float(max(1, yb - yt))
            is_rim_edge = (x == x_limit)
            is_in_notch = (13 <= y <= 17)
            is_iron_collar = (not is_in_notch) and (x in (x_limit - 1, x_limit))
            is_hoop = (x in hoop1_xs) or (x in hoop2_xs) or is_iron_collar

            if x == xl:
                c.put(x, y, darkwood[0])
            elif x == xl + 1 and yt < y < yb:
                # Recessed tarred bottom end-cap chime on the left
                c.put(x, y, darkwood[2] if v < 0.5 else darkwood[1])
            elif is_hoop:
                # Material-matched steel outline at top/bottom contour
                if y == yt or y == yb:
                    c.put(x, y, steel[0])
                elif v < 0.22:
                    c.put(x, y, steel[4])
                elif v < 0.38:
                    # Specular rivet highlight on upper-left hoop face
                    c.put(x, y, steel[5] if (x in (7 + hc, 13 + hc) and y in (8, 9)) else steel[4])
                elif v < 0.62:
                    c.put(x, y, steel[3] if (x % 2 == 0) else steel[2])
                elif v < 0.82:
                    c.put(x, y, steel[1])
                else:
                    c.put(x, y, steel[0])
            elif is_rim_edge and is_in_notch:
                # Wooden coaming trim outlining the U-shaped boarding notch
                c.put(x, y, wood[3] if y <= 14 else wood[1])
            elif y == yt or y == yb:
                c.put(x, y, darkwood[0])
            else:
                # 5 longitudinal tarred wooden staves with dark stave seams & pitch sheen
                if abs(v - 0.19) < 0.035 or abs(v - 0.39) < 0.035 or abs(v - 0.60) < 0.035 or abs(v - 0.80) < 0.035:
                    col = darkwood[0] if (x % 4 != 0) else darkwood[1]
                elif v < 0.19:
                    col = darkwood[4] if x <= 14 else darkwood[3]
                elif v < 0.39:
                    if 6 <= x <= 15 and v < 0.31:
                        col = darkwood[5]
                    else:
                        col = darkwood[4] if (x + y) % 5 != 0 else kuro[2]
                elif v < 0.60:
                    col = darkwood[3] if x <= 11 else (kuro[2] if (x + y) % 4 == 0 else darkwood[2])
                elif v < 0.80:
                    col = darkwood[2] if x <= 9 else kuro[1]
                else:
                    col = darkwood[1] if x <= 10 else kuro[0]
                c.put(x, y, col)

    # Reinforce top & bottom horizontal edge of the boarding notch (y=13 and y=17)
    c.hline(14, 16, 13, wood[4])
    c.hline(14, 16, 17, wood[1])

    # 5. Near side of the top-rim railing (spindle posts + near wooden handrail with boarding gap)
    # Near stanchion posts connecting near barrel rim to near handrail
    # Top spindle (y=4..5)
    c.hline(19, 24, 4, wood[0])
    c.hline(19, 24, 5, cedar[5])
    # Upper-front spindle (y=8..9)
    c.hline(17, 21, 8, cedar[4])
    c.hline(17, 21, 9, wood[1])
    # Upper boarding-gate spindle (y=12)
    c.hline(15, 20, 12, cedar[5])
    c.hline(16, 20, 11, wood[0])
    # Lower boarding-gate spindle (y=18)
    c.hline(16, 20, 18, wood[3])
    c.hline(16, 20, 19, wood[0])
    # Bottom spindle near dock (y=21..22)
    c.hline(18, 23, 21, wood[2])
    c.hline(19, 24, 22, wood[0])

    # Near arc of the wooden handrail (split at y=13..17 for the boarding opening)
    for y in range(4, 24):
        if 13 <= y <= 17:
            continue
        xn = x_rail_near(y)
        if xn is None:
            continue
        if y == 4 or y == 23:
            c.put(xn, y, wood[0])
            c.put(xn + 1, y, wood[0])
        elif y <= 12:
            c.put(xn, y, wood[0])
            c.put(xn + 1, y, cedar[5] if y <= 9 else cedar[4])
            if y == 12:
                c.put(xn + 2, y, cedar[3])
        else:
            c.put(xn, y, wood[0])
            c.put(xn + 1, y, wood[3] if y <= 20 else wood[2])

    # 6. Rope ladder hanging from the boarding notch down onto the dock (x=10..20, y=14..29)
    # Path of left & right braided hemp side-ropes (hanging y=14..23, draping forward-left y=24..29)
    left_rope_x = {
        14: 14, 15: 14, 16: 14, 17: 14, 18: 14, 19: 14, 20: 14,
        21: 13, 22: 13, 23: 13, 24: 13,
        25: 12, 26: 12,
        27: 11, 28: 11,
        29: 10,
    }
    right_rope_x = {
        15: 19, 16: 19, 17: 19, 18: 19, 19: 19, 20: 19,
        21: 18, 22: 18, 23: 18, 24: 18,
        25: 17, 26: 17,
        27: 16, 28: 16,
        29: 15,
    }

    # Wooden rungs spanning between the two hemp ropes before/with rope knots
    rungs = [
        (16, 15, 18, cedar[4], wood[1]),
        (20, 14, 18, cedar[4], wood[0]),
        (24, 13, 17, cedar[5], wood[1]),
        (27, 12, 15, cedar[5], wood[0]),
    ]
    for ry, rx1, rx2, top_c, bot_c in rungs:
        c.hline(rx1, rx2, ry, top_c)
        c.hline(rx1, rx2, ry + 1, bot_c)

    # Draw left 2px braided hemp rope
    c.put(14, 13, straw[0])
    c.put(15, 13, straw[3])
    for y, lx in left_rope_x.items():
        lit = straw[5] if y in (16, 20, 24, 27) else (straw[4] if (y % 2 == 0) else straw[3])
        shd = straw[1] if y < 28 else straw[0]
        c.put(lx - 1, y, straw[0])
        c.put(lx, y, lit)
        if y == 29:
            c.put(lx + 1, y, shd)

    # Draw right 2px braided hemp rope
    c.put(19, 14, straw[0])
    c.put(20, 14, straw[3])
    for y, rx in right_rope_x.items():
        lit = straw[5] if y in (16, 20, 24, 27) else (straw[3] if (y % 2 == 0) else straw[2])
        c.put(rx, y, lit)
        c.put(rx + 1, y, straw[0])
        if y == 29:
            c.put(rx - 1, y, straw[2])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-clipper-bow-seat": draw_clipper_bow_seat(),
        "fa-harbor-tarred-crow-nest": draw_tarred_crow_nest(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()