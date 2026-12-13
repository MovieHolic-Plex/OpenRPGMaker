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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


VALID_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x: int, y: int, color_hex: str):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = hex_to_rgba(color_hex)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color_hex: str):
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa <= xb and ya <= yb:
            self.draw.rectangle([xa, ya, xb, yb], fill=hex_to_rgba(color_hex))

    def poly(self, pts: list[tuple[int, int]], color_hex: str):
        self.draw.polygon(pts, fill=hex_to_rgba(color_hex))

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color_hex: str):
        rgba = hex_to_rgba(color_hex)
        for y in range(max(0, int(cy - ry - 1)), min(self.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(self.w, int(cx + rx + 2))):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px[x, y] = rgba


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette at ({x}, {y})"
                    )


def draw_walking_ink_blotter() -> Image.Image:
    c = PixelCanvas(32, 32)
    rng = random.Random(101)

    yel = PALETTE["yellow"]
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    kuro = PALETTE["kuro"]
    ink = PALETTE["ink"]
    conc = PALETTE["concrete"]
    pave = PALETTE["pavement"]
    asph = PALETTE["asphalt"]
    wht = PALETTE["white"]
    roof = PALETTE["rooftile"]

    # 1. Soft opaque contact shadows under clogs and center arch
    c.ellipse_fill(8.5, 28.5, 6.2, 2.0, pave[0])
    c.ellipse_fill(23.0, 28.5, 6.2, 2.0, pave[0])
    c.rect(11, 26, 20, 28, pave[0])
    c.ellipse_fill(8.5, 28.3, 4.8, 1.4, asph[0])
    c.ellipse_fill(23.0, 28.3, 4.8, 1.4, asph[0])

    # 2. Outsized yellow clogs (chunky Dutch-style clogs facing outward-forward)
    left_spans = {
        20: (7, 13),
        21: (5, 14),
        22: (2, 14),
        23: (2, 14),
        24: (2, 14),
        25: (3, 14),
        26: (3, 14),
        27: (4, 14),
        28: (5, 13),
    }
    right_spans = {
        20: (18, 24),
        21: (17, 26),
        22: (17, 29),
        23: (17, 29),
        24: (17, 29),
        25: (17, 28),
        26: (17, 28),
        27: (17, 27),
        28: (18, 26),
    }

    def render_clog(spans: dict[int, tuple[int, int]], is_left: bool):
        pts = set()
        for y, (xa, xb) in spans.items():
            for x in range(xa, xb + 1):
                pts.add((x, y))
        for (x, y) in pts:
            is_edge = any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_edge:
                c.put(x, y, yel[0])
            else:
                if y == 27:
                    c.put(x, y, yel[1])
                elif is_left:
                    if x <= 7 and y <= 24:
                        c.put(x, y, yel[4])
                    elif x <= 10 and y <= 25:
                        c.put(x, y, yel[3])
                    elif x <= 12 and y <= 26:
                        c.put(x, y, yel[2])
                    else:
                        c.put(x, y, yel[1])
                else:
                    if 19 <= x <= 23 and y <= 24:
                        c.put(x, y, yel[4])
                    elif x <= 25 and y <= 25:
                        c.put(x, y, yel[3])
                    elif x <= 27 and y <= 26:
                        c.put(x, y, yel[2])
                    else:
                        c.put(x, y, yel[1])

    render_clog(left_spans, True)
    render_clog(right_spans, False)

    # Clog specular toe highlights, carved vamp ridge, and ankle opening
    for px_x, px_y in [(4, 22), (5, 22), (3, 23), (4, 23)]:
        c.put(px_x, px_y, yel[5])
    for px_x in range(6, 11):
        c.put(px_x, 25, yel[2])
    c.rect(8, 20, 12, 21, wood[0])
    c.rect(9, 21, 11, 21, wood[1])

    for px_x, px_y in [(20, 22), (21, 22), (27, 22), (27, 23)]:
        c.put(px_x, px_y, yel[5])
    for px_x in range(20, 25):
        c.put(px_x, 25, yel[2])
    c.rect(19, 20, 23, 21, wood[0])
    c.rect(20, 21, 22, 21, wood[1])

    # 3. Rocker curve geometry for blotter body & thick black felt edge
    felt_bot = {}
    felt_top = {}
    front_rim = {}
    back_rim = {}
    for x in range(2, 30):
        dx = (x - 15.5) / 13.5
        fb = int(round(22.6 - 4.6 * (dx * dx)))
        ft = fb - 3
        fr = int(round(14.6 - 1.5 * (dx * dx)))
        br = int(round(6.6 - 0.8 * (dx * dx)))
        felt_bot[x] = fb
        felt_top[x] = ft
        front_rim[x] = fr
        back_rim[x] = br

    # Cast 1px contact shade from felt pad onto clog tops
    for x in range(4, 28):
        sy = felt_bot[x] + 1
        if (x in range(5, 14) or x in range(18, 27)) and sy <= 24:
            c.put(x, sy, yel[0])

    # Thick black felt edge across the front
    for x in range(2, 30):
        ya, yb = felt_top[x], felt_bot[x]
        for y in range(ya, yb + 1):
            if x in (2, 29) or y == yb or y == ya:
                c.put(x, y, kuro[0])
            else:
                if x < 12 and y == ya + 1:
                    c.put(x, y, kuro[3])
                elif (x + y + rng.randint(0, 1)) % 2 == 0 and x < 22:
                    c.put(x, y, kuro[2])
                else:
                    c.put(x, y, kuro[1])
    # Subtle blotted violet ink marks on the black felt pad
    for ix, iy, col in [(13, 21, ink[2]), (14, 21, ink[1]), (15, 22, ink[1]), (18, 21, ink[1]), (9, 19, ink[1])]:
        c.put(ix, iy, col)

    # 4. Curved violet ink blotter front cheek (rocker thickness above felt)
    for x in range(2, 30):
        ya = front_rim[x] + 1
        yb = felt_top[x] - 1
        for y in range(ya, yb + 1):
            if x in (2, 29):
                c.put(x, y, ink[0])
            elif y == yb and 9 <= x <= 21:
                c.put(x, y, roof[1])
            elif x < 10:
                c.put(x, y, conc[1])
            elif x < 21:
                c.put(x, y, ink[2])
            else:
                c.put(x, y, ink[1])

    # 5. Violet top plane (3/4 top-down deck)
    for x in range(2, 30):
        dx = abs(x - 15.5) / 13.5
        ya = back_rim[x]
        yb = front_rim[x]
        # Slight perspective taper at back corners
        if x in (2, 29):
            ya += 2
        elif x in (3, 28):
            ya += 1
        for y in range(ya, yb + 1):
            if x in (2, 29) or y == ya or (x in (3, 28) and y == ya):
                c.put(x, y, ink[0])
            elif y == yb:
                # Crisp front bevel highlight separating top plane from front cheek
                if x < 12:
                    c.put(x, y, wht[2])
                elif x < 22:
                    c.put(x, y, wht[1])
                else:
                    c.put(x, y, wht[0])
            else:
                # Top plane gradient from top-left to bottom-right
                val = (x - 3) * 0.045 + (y - 6) * 0.07
                if y == ya + 1 and 4 <= x <= 25:
                    c.put(x, y, wht[2] if x < 16 else wht[1])
                elif val < 0.45:
                    c.put(x, y, wht[1])
                elif val < 0.85:
                    c.put(x, y, wht[0])
                elif val < 1.20:
                    c.put(x, y, conc[1])
                else:
                    c.put(x, y, ink[2])

    # Inset decorative border groove on top deck
    for x in range(5, 27):
        gy_top = back_rim[x] + 2
        gy_bot = front_rim[x] - 2
        if gy_top < gy_bot:
            c.put(x, gy_top, conc[1] if x < 16 else ink[2])
            c.put(x, gy_bot, wht[0] if x < 18 else conc[1])

    # 6. Round wooden grip on top
    # Drop shadow from knob onto violet deck
    for sx in range(14, 22):
        for sy in range(9, 13):
            if ((sx - 17.5) / 4.0) ** 2 + ((sy - 10.5) / 2.0) ** 2 <= 1.0:
                c.put(sx, sy, ink[1] if sx > 17 else ink[2])

    # Brass mounting washer & wooden neck stem
    for x in range(13, 19):
        c.put(x, 11, yel[0] if x in (13, 18) else (yel[4] if x <= 15 else yel[2]))
    for y in range(9, 11):
        for x in range(13, 19):
            if x in (13, 18):
                c.put(x, y, wood[0])
            elif x == 14:
                c.put(x, y, wood[4])
            elif x in (15, 16):
                c.put(x, y, wood[3])
            else:
                c.put(x, y, wood[1])

    # Turned spherical wooden knob (x=11..20, y=2..9)
    knob_pts = set()
    for y in range(2, 10):
        for x in range(11, 21):
            if ((x - 15.5) / 4.7) ** 2 + ((y - 5.5) / 3.8) ** 2 <= 1.0:
                knob_pts.add((x, y))

    for (x, y) in knob_pts:
        is_edge = any((x + dx, y + dy) not in knob_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.put(x, y, wood[0])
        else:
            d = math.hypot(x - 13.6, y - 3.9)
            if d < 1.3:
                c.put(x, y, cedar[5])
            elif d < 2.4:
                c.put(x, y, wood[6])
            elif d < 3.6:
                c.put(x, y, wood[5])
            elif d < 4.8:
                c.put(x, y, wood[4])
            elif d < 5.8:
                c.put(x, y, wood[3])
            else:
                c.put(x, y, wood[2] if x < 18 else wood[1])

    return c.img


def draw_thunderbolt_coat_chest() -> Image.Image:
    c = PixelCanvas(48, 32)

    blu = PALETTE["blue"]
    nav = PALETTE["navy"]
    yel = PALETTE["yellow"]
    org = PALETTE["orange"]
    stl = PALETTE["steel"]
    pave = PALETTE["pavement"]
    asph = PALETTE["asphalt"]

    # 1. Contact shadow beneath low chest and spilling cloth
    c.rect(4, 28, 43, 29, pave[0])
    c.rect(3, 28, 10, 30, pave[0])
    c.rect(37, 28, 44, 30, pave[0])
    c.rect(14, 28, 28, 30, pave[0])
    c.rect(5, 28, 42, 28, asph[0])
    c.rect(4, 29, 9, 29, asph[0])
    c.rect(38, 29, 43, 29, asph[0])
    c.rect(15, 28, 27, 29, asph[0])

    # 2. Low blue chest front body & bracket feet (y=17..28, x=3..44)
    c.rect(10, 27, 37, 27, nav[0])  # under-clearance shadow between feet

    for y in range(17, 29):
        for x in range(3, 45):
            in_foot_gap = (y >= 27) and (10 <= x <= 37)
            if in_foot_gap:
                continue
            is_outer = (
                x in (3, 44)
                or y == 17
                or (y == 28 and (x <= 9 or x >= 38))
                or (y == 26 and 10 <= x <= 37)
                or (y >= 27 and x in (9, 38))
            )
            if is_outer:
                c.put(x, y, blu[0])
            elif y == 18:
                c.put(x, y, nav[1])  # lid overhang cast shadow
            elif x <= 7:
                # Left corner post
                c.put(x, y, blu[3] if x <= 5 else blu[2])
            elif x >= 40:
                # Right corner post
                c.put(x, y, blu[2] if x == 40 else blu[1])
            elif y == 25:
                c.put(x, y, blu[2] if x < 24 else blu[1])
            else:
                # Recessed front blue chest panels
                if x in (8, 39):
                    c.put(x, y, blu[0])
                elif y == 19:
                    c.put(x, y, nav[1])
                elif y == 24:
                    c.put(x, y, blu[3] if x < 26 else blu[2])
                elif y == 22:
                    c.put(x, y, blu[1])
                else:
                    c.put(x, y, blu[2] if x < 26 else blu[1])

    # Corner rivets on chest stiles
    for rx, ry, col in [(5, 20, stl[5]), (5, 25, stl[5]), (42, 20, stl[4]), (42, 25, stl[4])]:
        c.put(rx, ry, col)
        c.put(rx + 1, ry, stl[1])

    # 3. Bold lightning zigzag lid split geometry (y=4..17)
    zig_center = {
        4: 26,
        5: 24,
        6: 22,
        7: 20,
        8: 19,
        9: 23,
        10: 28,
        11: 26,
        12: 24,
        13: 22,
        14: 20,
        15: 19,
        16: 19,
        17: 19,
    }

    # Dark interior gap behind the cloth
    for y in range(4, 18):
        zc = zig_center[y]
        c.rect(zc - 3, y, zc + 3, y, nav[0])
        if y <= 7:
            c.put(zc - 2, y, blu[0])
            c.put(zc + 2, y, blu[1])

    # Build Left & Right lid half masks (3/4 perspective widening from back y=4 to front y=15)
    left_lid = set()
    right_lid = set()
    for y in range(4, 18):
        taper = max(0, (14 - min(y, 14)) // 5)
        xl_min = 2 + taper
        xr_max = 45 - taper
        zc = zig_center[y]
        for x in range(xl_min, zc - 2):
            left_lid.add((x, y))
        for x in range(zc + 3, xr_max + 1):
            right_lid.add((x, y))

    # Render Left Lid Half
    for (x, y) in left_lid:
        is_edge = any((x + dx, y + dy) not in left_lid for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        zc = zig_center[y]
        if is_edge and (y in (4, 17) or (x - 1, y) not in left_lid or (x + 1, y) not in left_lid):
            c.put(x, y, blu[0])
        elif y == 15:
            c.put(x, y, blu[5])
        elif y == 16:
            c.put(x, y, blu[3] if x < 13 else blu[2])
        elif y == 5 or (x + 2, y) not in left_lid and y in (8, 9, 10):
            c.put(x, y, blu[5])
        elif (x + 2, y) not in left_lid:
            c.put(x, y, blu[4])
        else:
            # Inset panel molding on left lid top plane
            if y == 7 and 6 <= x <= zc - 6:
                c.put(x, y, blu[2])
            elif y == 13 and 5 <= x <= zc - 6:
                c.put(x, y, blu[5])
            elif x == 5 and 7 <= y <= 13:
                c.put(x, y, blu[2])
            else:
                c.put(x, y, blu[4] if (x + y < 24) else blu[3])

    # Render Right Lid Half
    for (x, y) in right_lid:
        is_edge = any((x + dx, y + dy) not in right_lid for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        zc = zig_center[y]
        if is_edge and (y in (4, 17) or (x - 1, y) not in right_lid or (x + 1, y) not in right_lid):
            c.put(x, y, blu[0])
        elif y == 15:
            c.put(x, y, blu[4] if x < 36 else blu[3])
        elif y == 16:
            c.put(x, y, blu[2] if x < 35 else blu[1])
        elif (x - 2, y) not in right_lid and y < 15:
            # Top-left light catching the jagged lightning edge of the right lid half
            c.put(x, y, blu[5] if y <= 11 else blu[4])
        elif y == 5:
            c.put(x, y, blu[4] if x < 36 else blu[3])
        else:
            if y == 7 and zc + 6 <= x <= 41:
                c.put(x, y, blu[1])
            elif y == 13 and zc + 6 <= x <= 42:
                c.put(x, y, blu[4])
            elif x == 42 and 7 <= y <= 13:
                c.put(x, y, blu[4])
            else:
                c.put(x, y, blu[3] if x < 35 else blu[2])

    # 4. Thick fold of gold cloth caught in the lightning gap & spilling over front
    # Part A: Gold cloth wedged inside the lightning zigzag gap (y=5..14)
    for y in range(5, 15):
        zc = zig_center[y]
        for x in range(zc - 2, zc + 3):
            if x == zc - 2:
                c.put(x, y, yel[1] if y > 6 else yel[0])
            elif x == zc + 2:
                c.put(x, y, org[2] if y % 3 == 0 else yel[1])
            elif x == zc - 1:
                c.put(x, y, yel[5] if y in (7, 8, 11, 12, 14) else yel[4])
            elif x == zc:
                c.put(x, y, org[2] if y in (9, 13) else yel[4])
            else:
                c.put(x, y, yel[3])

    # Part B: Thick folded gold cloak spilling over the front rim (y=14..26)
    drape_spans = {
        14: [(17, 23)],
        15: [(16, 24)],
        16: [(15, 25)],
        17: [(15, 26)],
        18: [(14, 26)],
        19: [(14, 26)],
        20: [(14, 27)],
        21: [(14, 27)],
        22: [(14, 27)],
        23: [(14, 27)],
        24: [(15, 26)],
        25: [(15, 20), (21, 26)],
        26: [(16, 19), (22, 25)],
    }

    drape_pts = set()
    for y, segs in drape_spans.items():
        for xa, xb in segs:
            for x in range(xa, xb + 1):
                drape_pts.add((x, y))

    # Cast drop shadow from spilling cloth onto blue chest front
    for (x, y) in drape_pts:
        for sx, sy in [(x + 1, y + 1), (x + 2, y + 1)]:
            if (sx, sy) not in drape_pts and 18 <= sy <= 26 and sx <= 43:
                c.put(sx, sy, nav[0] if sx == x + 1 else blu[0])

    # Shade spilling gold cloth with 3 lush vertical/diagonal folds
    for (x, y) in drape_pts:
        is_edge = any((x + dx, y + dy) not in drape_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and y > 14:
            c.put(x, y, yel[0])
        else:
            # Fold coordinates relative to spilling taper
            fold_pos = x - (14 if y >= 18 else 15)
            if y in (14, 15, 16) and 16 <= x <= 19:
                c.put(x, y, yel[5])  # bright rollover highlight on chest lip
            elif fold_pos in (1, 2):
                c.put(x, y, yel[5] if y <= 19 else yel[4])
            elif fold_pos == 3:
                c.put(x, y, yel[3])
            elif fold_pos == 4:
                c.put(x, y, yel[2])
            elif fold_pos in (5, 6):
                # Deep central cloth fold crease
                c.put(x, y, org[2] if fold_pos == 5 else yel[1])
            elif fold_pos in (7, 8):
                # Second thick fold ridge
                c.put(x, y, yel[4] if (fold_pos == 8 and y <= 22) else yel[3])
            elif fold_pos == 9:
                c.put(x, y, yel[3] if y <= 20 else yel[2])
            elif fold_pos == 10:
                c.put(x, y, yel[2])
            else:
                c.put(x, y, yel[1])

            # Warm gold hem trim stitch near bottom of drape
            if (x, y + 2) not in drape_pts and (x, y + 1) in drape_pts and y >= 23:
                c.put(x, y, org[3] if fold_pos % 2 == 0 else yel[4])

    return c.img


def draw_folded_fan_bed() -> Image.Image:
    c = PixelCanvas(48, 32)

    ink = PALETTE["ink"]
    conc = PALETTE["concrete"]
    pave = PALETTE["pavement"]
    asph = PALETTE["asphalt"]
    wht = PALETTE["white"]
    roof = PALETTE["rooftile"]
    wood = PALETTE["wood"]
    yel = PALETTE["yellow"]
    crm = PALETTE["cream"]

    cx, cy = 23.5, 5.0
    max_deg = 65.0
    num_pleats = 9
    seg_deg = (2.0 * max_deg) / num_pleats
    rx_scale = 23.2
    ry_scale = 15.0

    def fan_polar(x: float, y: float) -> tuple[float, float, int, float, float]:
        dx = (x - cx) / rx_scale
        dy = (y - cy) / ry_scale
        r = math.hypot(dx, dy)
        deg = math.degrees(math.atan2(dx, max(1e-5, dy)))
        if dy < 0:
            deg = 180.0 if dx >= 0 else -180.0
        seg = min(num_pleats - 1, max(0, int((deg + max_deg) / seg_deg)))
        u = ((deg + max_deg) - seg * seg_deg) / seg_deg
        u = min(1.0, max(0.0, u))
        r_scallop = 1.0 + 0.088 * math.sin(u * math.pi)
        return r, deg, seg, u, r_scallop

    # Determine top-plane membership and scalloped front edge y per column x
    top_pts = {}
    front_top_y = {}
    front_seg_u = {}

    for x in range(2, 46):
        col_ys = []
        for y in range(4, 25):
            r, deg, seg, u, r_sc = fan_polar(x, y)
            if -max_deg <= deg <= max_deg and 0.12 <= r <= r_sc:
                top_pts[(x, y)] = (r, deg, seg, u, r_sc)
                col_ys.append((y, seg, u))
        if col_ys:
            yb, seg_b, u_b = col_ys[-1]
            front_top_y[x] = yb
            front_seg_u[x] = (seg_b, u_b)

    # 1. Soft opaque contact shadow beneath the broad scalloped foot and low bed legs
    for x, yb in front_top_y.items():
        seg_b, u_b = front_seg_u[x]
        has_foot = (seg_b in (0, 2, 4, 6, 8)) and (0.28 <= u_b <= 0.72)
        bed_bot = yb + (7 if has_foot else 6)
        for sy in range(bed_bot + 1, min(31, bed_bot + 3)):
            c.put(x, sy, asph[0] if sy == bed_bot + 1 else pave[0])

    # 2. Broad scalloped front face (vertical thickness of low fan bed + wooden rib frame/feet)
    for x, yb in front_top_y.items():
        seg_b, u_b = front_seg_u[x]
        has_foot = (seg_b in (0, 2, 4, 6, 8)) and (0.28 <= u_b <= 0.72)
        is_side_border = (x == min(front_top_y)) or (x == max(front_top_y))

        # Padded violet scalloped front face (dy = 1..4)
        for dy in range(1, 5):
            y = yb + dy
            if is_side_border:
                c.put(x, y, ink[0])
            elif u_b < 0.12 or u_b > 0.88:
                # Deep vertical scallop notch crease
                c.put(x, y, ink[0] if x > 30 else ink[1])
            elif dy == 4:
                c.put(x, y, ink[1] if x > 22 else ink[2])
            else:
                # Cylindrical shading across each of the 9 scallops + global top-left light
                if u_b < 0.52:
                    if x < 18:
                        c.put(x, y, wht[0])
                    elif x < 32:
                        c.put(x, y, conc[1])
                    else:
                        c.put(x, y, ink[2])
                else:
                    if x < 16:
                        c.put(x, y, conc[1])
                    elif x < 30:
                        c.put(x, y, ink[2])
                    else:
                        c.put(x, y, ink[1])

        # Low wooden fan-rib base rail (dy = 5..6) and stubby carved feet (dy = 7)
        y_rail_top = yb + 5
        y_rail_bot = yb + 6
        if is_side_border:
            c.put(x, y_rail_top, wood[0])
            c.put(x, y_rail_bot, wood[0])
        else:
            # Tiny gold bamboo-rib end tips centered under each scallop
            if 0.43 <= u_b <= 0.57:
                c.put(x, y_rail_top, yel[3] if x < 26 else yel[2])
            else:
                c.put(x, y_rail_top, wood[4] if x < 18 else (wood[3] if x < 32 else wood[2]))

            if has_foot:
                c.put(x, y_rail_bot, wood[3] if x < 24 else wood[2])
                c.put(x, yb + 7, wood[0])
            else:
                c.put(x, y_rail_bot, wood[0])

    # 3. Violet pleated fan top plane (sleeping surface)
    for (x, y), (r, deg, seg, u, r_sc) in top_pts.items():
        # Check if on outer back-left / back-right guard boundary
        is_top_back = (x, y - 1) not in top_pts and y < front_top_y[x]
        if y == front_top_y[x]:
            # Crisp scalloped front piping highlight
            if u < 0.11 or u > 0.89:
                c.put(x, y, conc[1] if x < 25 else ink[2])
            elif x < 20 and u < 0.65:
                c.put(x, y, wht[2])
            elif x < 34:
                c.put(x, y, wht[1])
            else:
                c.put(x, y, wht[0])
            continue

        if is_top_back:
            c.put(x, y, ink[0])
            continue

        # Accordion pleat shading + decorative royal-plum & gold border motif
        r_ratio = r / r_sc
        global_shade = (x - 8) * 0.022 + (y - 6) * 0.025

        if 0.74 <= r_ratio <= 0.83:
            # Ornamental fan border stripe parallel to the scalloped foot
            if 0.44 <= u <= 0.56 and abs(r_ratio - 0.78) < 0.035:
                c.put(x, y, yel[4] if x < 25 else yel[3])
            elif u < 0.10 or u > 0.90:
                c.put(x, y, ink[0] if x > 28 else ink[1])
            elif u < 0.50:
                c.put(x, y, roof[1] if x < 32 else ink[2])
            else:
                c.put(x, y, ink[1])
        else:
            if u < 0.09 or u > 0.91:
                # Radiating valley crease between pleats
                c.put(x, y, ink[2] if x < 22 else ink[1])
            elif 0.46 <= u <= 0.53:
                # Radiating upper ridge highlight of each pleat
                c.put(x, y, wht[2] if global_shade < 0.55 else wht[1])
            elif u < 0.46:
                # Left-facing lit facet of pleat
                if global_shade < 0.45:
                    c.put(x, y, wht[1])
                elif global_shade < 0.80:
                    c.put(x, y, wht[0])
                else:
                    c.put(x, y, conc[1])
            else:
                # Right-facing shaded facet of pleat
                if global_shade < 0.45:
                    c.put(x, y, wht[0])
                elif global_shade < 0.80:
                    c.put(x, y, conc[1])
                else:
                    c.put(x, y, ink[2])

    # 4. Lacquered wooden outer guard sticks (oyabone) along left and right fan wings
    for step in range(24):
        t = step / 23.0
        # Left guard stick from pivot (20, 6) out to (2, 12)
        lx = int(round(20.0 + t * (2.0 - 20.0)))
        ly = int(round(5.5 + t * (11.5 - 5.5)))
        c.put(lx, ly - 1, wood[0])
        c.put(lx, ly, wood[5] if t < 0.6 else wood[4])
        c.put(lx, ly + 1, wood[2])

        # Right guard stick from pivot (27, 6) out to (45, 12)
        rx = int(round(27.0 + t * (45.0 - 27.0)))
        ry = int(round(5.5 + t * (11.5 - 5.5)))
        c.put(rx, ry - 1, wood[0])
        c.put(rx, ry, wood[3] if t < 0.5 else wood[2])
        c.put(rx, ry + 1, wood[0])

    # 5. Brass pivot assembly at top-center (x=19..28, y=1..7)
    # Decorative brass finial ring behind pivot
    for x in range(22, 26):
        c.put(x, 1, yel[0])
    c.put(21, 2, yel[0])
    c.put(22, 2, yel[4])
    c.put(23, 2, asph[0])
    c.put(24, 2, asph[0])
    c.put(25, 2, yel[2])
    c.put(26, 2, yel[0])

    pivot_pts = set()
    for y in range(3, 8):
        for x in range(19, 29):
            if ((x - 23.5) / 4.3) ** 2 + ((y - 5.0) / 2.4) ** 2 <= 1.0:
                pivot_pts.add((x, y))

    for (x, y) in pivot_pts:
        is_edge = any((x + dx, y + dy) not in pivot_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.put(x, y, yel[0])
        elif x in (23, 24) and y == 5:
            c.put(x, y, yel[5] if x == 23 else yel[3])  # central brass rivet pin
        elif x <= 23 and y <= 5:
            c.put(x, y, yel[4])
        elif x <= 25:
            c.put(x, y, yel[3])
        else:
            c.put(x, y, yel[2] if y <= 5 else yel[1])

    # 6. Plump crescent pillow tucked right against the brass pivot (x=15..32, y=6..13)
    pillow_pts = set()
    for y in range(6, 14):
        for x in range(15, 33):
            in_outer = ((x - 23.5) / 8.5) ** 2 + ((y - 6.7) / 5.6) ** 2 <= 1.0
            out_inner = ((x - 23.5) / 5.0) ** 2 + ((y - 4.5) / 3.2) ** 2 >= 1.0
            if in_outer and out_inner and y >= 6:
                pillow_pts.add((x, y))

    # Soft cast shadow from crescent pillow onto violet pleats
    for (x, y) in pillow_pts:
        if (x + 1, y + 1) not in pillow_pts and (x + 1, y + 1) in top_pts:
            c.put(x + 1, y + 1, ink[1])

    for (x, y) in pillow_pts:
        is_edge = any((x + dx, y + dy) not in pillow_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.put(x, y, crm[0])
        else:
            # Plump curved cushion shading lit from top-left
            d_light = math.hypot((x - 20.5) * 0.7, (y - 8.5) * 1.1)
            if d_light < 1.8:
                c.put(x, y, crm[6])
            elif d_light < 3.4:
                c.put(x, y, crm[5])
            elif d_light < 5.2:
                c.put(x, y, crm[4])
            elif d_light < 6.8:
                c.put(x, y, crm[3])
            else:
                c.put(x, y, crm[2])

    # Tiny gold corner tassels on the two crescent pillow horns
    c.put(15, 7, yel[4])
    c.put(14, 8, yel[2])
    c.put(32, 7, yel[3])
    c.put(33, 8, yel[1])

    return c.img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-walking-ink-blotter", (32, 32), draw_walking_ink_blotter()),
        ("fa-thunderbolt-coat-chest", (48, 32), draw_thunderbolt_coat_chest()),
        ("fa-folded-fan-bed", (48, 32), draw_folded_fan_bed()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()