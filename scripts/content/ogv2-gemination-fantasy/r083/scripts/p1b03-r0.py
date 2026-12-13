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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set_px(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set_px(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_px(x, y, col)

    def poly(self, pts: list[tuple[int, int]], col: tuple[int, int, int, int]) -> None:
        self.draw.polygon(pts, fill=col)

    def line(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        self.draw.line([(x1, y1), (x2, y2)], fill=col, width=1)


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: color ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-hammerhead-log-split-bin (48x32)
# ---------------------------------------------------------------------------
def draw_hammerhead_log_split_bin() -> Image.Image:
    c = Canvas(48, 32)
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    floorwood = PAL["floorwood"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under short handle base
    c.hline(14, 33, 29, asphalt[0])
    c.hline(16, 31, 30, asphalt[0])
    c.hline(15, 32, 28, asphalt[0])
    c.hline(17, 30, 29, ink[0])
    c.hline(19, 28, 30, ink[0])

    # 2. Short handle base (forged iron collar + stout shaft + flared pommel foot)
    # Socket boss under the central hammer eye
    c.rect(19, 22, 28, 23, kuro[1])
    c.vline(19, 22, 23, kuro[0])
    c.vline(28, 22, 23, kuro[0])
    c.set_px(20, 23, kuro[3])
    c.set_px(21, 23, kuro[4])
    c.set_px(22, 23, kuro[3])
    c.set_px(23, 23, kuro[2])

    # Short stout cylindrical handle column (y=24..26, x=20..27)
    for y in range(24, 27):
        c.set_px(20, y, kuro[0])
        c.set_px(21, y, kuro[4])
        c.set_px(22, y, kuro[5] if y == 24 else kuro[4])
        c.set_px(23, y, kuro[3])
        c.set_px(24, y, kuro[3] if y != 25 else kuro[2])
        c.set_px(25, y, kuro[2])
        c.set_px(26, y, kuro[1])
        c.set_px(27, y, kuro[0])
    # Grip ring groove
    c.hline(21, 26, 25, kuro[2])
    c.set_px(21, 25, kuro[3])
    c.set_px(26, 25, kuro[1])

    # Flared pommel foot (3/4 top bevel y=26..27, front face y=28, bottom outline y=29)
    c.hline(17, 30, 26, kuro[0])
    c.hline(18, 21, 26, kuro[5])
    c.hline(22, 25, 26, kuro[4])
    c.hline(26, 29, 26, kuro[3])

    c.set_px(16, 27, kuro[0])
    c.hline(17, 20, 27, kuro[5])
    c.hline(21, 25, 27, kuro[4])
    c.hline(26, 28, 27, kuro[3])
    c.hline(29, 30, 27, kuro[2])
    c.set_px(31, 27, kuro[0])

    c.set_px(16, 28, kuro[0])
    c.hline(17, 19, 28, kuro[3])
    c.hline(20, 24, 28, kuro[2])
    c.hline(25, 30, 28, kuro[1])
    c.set_px(31, 28, kuro[0])
    # Foot rivets
    c.set_px(19, 28, kuro[5])
    c.set_px(28, 28, kuro[4])
    c.hline(17, 30, 29, kuro[0])

    # 3. Broad Black Iron Hammerhead Silhouette (left bell - neck - central eye block - neck - right bell)
    # Profile tuple per x: (y_top, y_front_ridge, y_bot)
    profile: dict[int, tuple[int, int, int]] = {}
    for x in range(7, 41):
        if x == 7 or x == 40:
            profile[x] = (6, 13, 21)
        elif x == 8 or x == 39:
            profile[x] = (5, 13, 22)
        elif 9 <= x <= 15 or 32 <= x <= 38:
            profile[x] = (4, 12, 23)
        elif x == 16 or x == 31:
            profile[x] = (5, 12, 22)
        elif 17 <= x <= 19 or 28 <= x <= 30:
            # Pinched hammer necks
            profile[x] = (6, 12, 21)
        elif x == 20 or x == 27:
            profile[x] = (5, 12, 22)
        else:
            # Swelled central hammer-eye block (21..26)
            profile[x] = (4, 12, 23)

    for x, (yt, ym, yb) in profile.items():
        # Back top outline
        c.set_px(x, yt, kuro[0])
        # 3/4 Top plane (yt+1 .. ym)
        for y in range(yt + 1, ym):
            if x < 17:
                col = kuro[5] if y == yt + 1 else kuro[4]
            elif x <= 19 or (28 <= x <= 30):
                col = kuro[4] if y == yt + 1 else kuro[3]
            elif 20 <= x <= 27:
                col = kuro[5] if (y == yt + 1 and x <= 24) else kuro[4]
            else:
                col = kuro[4] if (y == yt + 1 and x <= 35) else kuro[3]
            c.set_px(x, y, col)

        # Crisp front-top bevel highlight along ym
        if x <= 16:
            c.set_px(x, ym, kuro[6] if 9 <= x <= 15 else kuro[5])
        elif 21 <= x <= 26:
            c.set_px(x, ym, kuro[6] if x <= 24 else kuro[5])
        elif 32 <= x <= 38:
            c.set_px(x, ym, kuro[5] if x <= 36 else kuro[4])
        else:
            c.set_px(x, ym, kuro[4])

        # Front vertical/chamfered iron face (ym+1 .. yb-1)
        for y in range(ym + 1, yb):
            rel = y - (ym + 1)
            span = max(1, (yb - 1) - (ym + 1))
            if rel == 0:
                base = kuro[3] if x < 31 else kuro[2]
            elif rel < span * 0.55:
                base = kuro[3] if x < 16 else (kuro[2] if x < 34 else kuro[1])
            elif rel < span * 0.85:
                base = kuro[2] if x < 26 else kuro[1]
            else:
                base = kuro[1]
            c.set_px(x, y, base)

        # Bottom outline
        c.set_px(x, yb, kuro[0])

    # Left & right outer outline edges
    c.vline(7, 6, 21, kuro[0])
    c.vline(40, 6, 21, kuro[0])

    # Vertical chamfer creases at neck joints and central block cheeks
    for y in range(6, 22):
        if 7 <= y <= 20:
            c.set_px(16, y, kuro[2] if y < 12 else kuro[1])
            c.set_px(17, y, kuro[3] if y < 12 else kuro[1])
            c.set_px(20, y, kuro[5] if y <= 12 else kuro[4])
            c.set_px(27, y, kuro[2] if y <= 12 else kuro[1])
            c.set_px(30, y, kuro[2] if y < 12 else kuro[1])
            c.set_px(31, y, kuro[4] if y <= 12 else kuro[3])

    # Central hammer-eye socket on the top plane (x=22..25, y=6..10)
    c.rect(21, 6, 26, 10, kuro[2])
    c.rect(22, 7, 25, 9, kuro[0])
    c.set_px(22, 7, wood[3])
    c.set_px(23, 7, wood[4])
    c.set_px(24, 7, wood[3])
    c.set_px(25, 7, darkwood[2])
    # Iron wedge driven across the handle tenon
    c.hline(22, 25, 8, steel[5])
    c.set_px(25, 8, steel[3])
    c.set_px(22, 9, darkwood[3])
    c.set_px(23, 9, wood[3])
    c.set_px(24, 9, darkwood[2])
    c.set_px(25, 9, darkwood[1])
    c.hline(21, 26, 10, kuro[5])

    # Forged rivets on front cheeks
    rivets = [(14, 15), (14, 20), (21, 15), (26, 15), (21, 20), (26, 20), (33, 15), (33, 20)]
    for rx, ry in rivets:
        c.set_px(rx, ry, kuro[5])
        c.set_px(rx, ry + 1, kuro[1])

    # 4. Hollow Open Mouths on Both Hammerhead Ends
    # Left hollow bell opening (scooped back to x=12 so logs clearly pack inside)
    for y in range(5, 23):
        x_rim = 12 if 7 <= y <= 19 else (11 if 6 <= y <= 21 else 10)
        for x in range(7, x_rim + 1):
            c.set_px(x, y, kuro[0] if (y in (5, 22) or x == x_rim) else kuro[1])
        if 6 <= y <= 21:
            c.set_px(x_rim + 1, y, kuro[5] if y <= 13 else kuro[3])

    # Right hollow bell opening (scooped back to x=35 so kindling clearly packs inside)
    for y in range(5, 23):
        x_rim = 35 if 7 <= y <= 19 else (36 if 6 <= y <= 21 else 37)
        for x in range(x_rim, 41):
            c.set_px(x, y, kuro[0] if (y in (5, 22) or x == x_rim) else kuro[1])
        if 6 <= y <= 21:
            c.set_px(x_rim - 1, y, kuro[4] if y <= 13 else kuro[2])

    # 5. Split Firewood Logs Filling the Left Open End (x=1..12, y=5..22)
    def draw_split_log(x_tip: int, x_in: int, y_top: int, bark_top: bool) -> None:
        # 4px tall chunky split log with pale wedge end-face & bark/heartwood sides
        c.hline(x_tip + 1, x_in, y_top, darkwood[0])
        c.hline(x_tip + 1, x_in, y_top + 4, darkwood[0])
        c.vline(x_tip, y_top + 1, y_top + 3, wood[0])
        if bark_top:
            # Rounded dark bark on top, pale split inner heartwood plane below
            c.hline(x_tip + 3, x_in, y_top + 1, wood[4])
            c.set_px(x_tip + 4, y_top + 1, wood[5])
            c.set_px(x_in - 1, y_top + 1, wood[2])
            c.hline(x_tip + 3, x_in, y_top + 2, cedar[5])
            c.hline(x_tip + 3, x_in, y_top + 3, cedar[3])
            c.set_px(x_in, y_top + 2, cedar[3])
            c.set_px(x_in, y_top + 3, wood[2])
        else:
            # Bright flat split wood plane on top, dark bark underside
            c.hline(x_tip + 3, x_in, y_top + 1, cream[5])
            c.set_px(x_in - 1, y_top + 1, cedar[5])
            c.set_px(x_in, y_top + 1, cedar[4])
            c.hline(x_tip + 3, x_in, y_top + 2, cedar[5])
            c.set_px(x_in, y_top + 2, cedar[3])
            c.hline(x_tip + 3, x_in, y_top + 3, wood[2])
            c.set_px(x_tip + 4, y_top + 3, wood[3])

        # Triangular/wedge split end-grain face on left (x_tip+1 .. x_tip+2)
        c.set_px(x_tip + 1, y_top + 1, cream[5])
        c.set_px(x_tip + 2, y_top + 1, cream[4])
        c.set_px(x_tip + 1, y_top + 2, cream[4])
        c.set_px(x_tip + 2, y_top + 2, cedar[4])
        c.set_px(x_tip + 1, y_top + 3, cedar[4])
        c.set_px(x_tip + 2, y_top + 3, wood[3])

    draw_split_log(3, 11, 5, bark_top=False)
    draw_split_log(1, 12, 8, bark_top=True)
    draw_split_log(3, 12, 12, bark_top=False)
    draw_split_log(1, 11, 15, bark_top=True)
    draw_split_log(4, 11, 18, bark_top=False)

    # Extra front iron lip clasp overlapping bottom of logs so they sit inside bin
    c.vline(8, 20, 22, kuro[0])
    c.set_px(9, 21, kuro[2])
    c.set_px(9, 22, kuro[0])
    c.set_px(10, 21, kuro[2])
    c.set_px(10, 22, kuro[0])

    # 6. Bundled Kindling Twigs & Splinters Filling the Right Open End (x=36..46, y=5..22)
    # Pack dark crevices first inside x=36..40
    c.rect(36, 6, 40, 21, wood[0])

    # Staggered thin kindling sticks (y_row, x_end, light_col, mid_col, shadow_col, tip_dy)
    sticks = [
        (6, 44, straw[5], straw[3], straw[0], -1),
        (8, 46, cedar[6], cedar[4], wood[1], 0),
        (9, 42, straw[4], straw[2], straw[0], 0),
        (11, 45, floorwood[5], floorwood[3], wood[0], -1),
        (13, 46, straw[5], straw[4], straw[1], 0),
        (14, 43, cedar[5], cedar[3], wood[1], 0),
        (16, 46, cream[4], cedar[4], wood[0], 1),
        (18, 44, floorwood[4], wood[4], wood[1], 0),
        (19, 42, straw[4], straw[2], straw[0], 0),
        (21, 45, cedar[5], wood[4], darkwood[0], 1),
    ]
    for sy, x_end, c_hi, c_mid, c_sh, dy in sticks:
        for x in range(36, x_end):
            col = c_mid if x < 38 else (c_hi if x < x_end - 1 else c_mid)
            c.set_px(x, sy, col)
            if sy + 1 <= 22 and x < x_end - 1:
                c.set_px(x, sy + 1, c_sh)
        # Crisp splinter/fork tip with dark outline pixel
        ty = sy + dy
        c.set_px(x_end, ty, c_hi)
        c.set_px(x_end + 1 if x_end < 46 else x_end, ty + (1 if dy >= 0 else 0), wood[0])
        if dy != 0:
            c.set_px(x_end - 1, ty, c_mid)

    # Right iron lower lip overlapping bottom kindling so bundle rests inside right mouth
    c.vline(39, 20, 22, kuro[0])
    c.set_px(38, 21, kuro[1])
    c.set_px(38, 22, kuro[0])
    c.set_px(37, 21, kuro[2])
    c.set_px(37, 22, kuro[0])

    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-copper-helmet-cellar-rack (32x48)
# ---------------------------------------------------------------------------
def draw_copper_helmet_cellar_rack() -> Image.Image:
    c = Canvas(32, 48)
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    kuro = PAL["kuro"]
    aka = PAL["aka"]
    orange = PAL["orange"]
    brick = PAL["brick"]
    cream = PAL["cream"]
    white = PAL["white"]
    kinari = PAL["kinari"]
    pink = PAL["pink"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under rack feet and bottom helmet overhang
    c.hline(3, 28, 46, asphalt[0])
    c.hline(4, 9, 47, ink[0])
    c.hline(22, 27, 47, ink[0])
    c.hline(4, 27, 45, asphalt[0])
    c.hline(4, 8, 46, ink[0])
    c.hline(23, 27, 46, ink[0])

    # 2. Narrow Wooden Floor Rack (x=3..28, y=2..46)
    # 3/4 Top Plank Deck (y=2..10, x=4..27)
    c.rect(4, 2, 27, 10, darkwood[0])
    for y in range(3, 10):
        for x in range(5, 27):
            if y in (5, 8):
                col = wood[2] if x < 18 else darkwood[2]
            else:
                if x < 11:
                    col = wood[6] if y == 3 else wood[5]
                elif x < 20:
                    col = wood[5] if y == 3 else wood[4]
                else:
                    col = wood[4] if y == 3 else wood[3]
            c.set_px(x, y, col)

    # Forged iron corner straps on top plane of rack
    for lx in (4, 5):
        c.set_px(lx, 2, kuro[0])
        c.set_px(lx, 3, kuro[4])
        c.set_px(lx, 9, kuro[4])
    for rx in (26, 27):
        c.set_px(rx, 2, kuro[0])
        c.set_px(rx, 3, kuro[3])
        c.set_px(rx, 9, kuro[3])

    # Front thickness rim of rack top board (y=10..11)
    c.hline(4, 15, 10, wood[3])
    c.hline(16, 26, 10, wood[2])
    c.set_px(4, 10, darkwood[0])
    c.set_px(27, 10, darkwood[0])
    c.hline(4, 27, 11, darkwood[0])

    # Left & Right Vertical Frame Posts + Pegged Feet (y=9..46)
    for y in range(9, 46):
        # Left post (x=3..6)
        c.set_px(3, y, darkwood[0])
        c.set_px(4, y, wood[5] if y < 28 else wood[4])
        c.set_px(5, y, wood[4] if y < 32 else wood[3])
        c.set_px(6, y, darkwood[1])
        # Right post (x=25..28)
        c.set_px(25, y, darkwood[0])
        c.set_px(26, y, wood[3] if y < 26 else wood[2])
        c.set_px(27, y, darkwood[3] if y < 26 else darkwood[2])
        c.set_px(28, y, darkwood[0])

    # Bottom wooden stretcher bar & wider foot blocks (y=43..46)
    c.rect(7, 43, 24, 45, darkwood[2])
    c.hline(7, 24, 43, darkwood[0])
    c.hline(7, 24, 45, darkwood[0])
    # Left foot block
    c.rect(3, 43, 7, 46, darkwood[0])
    c.rect(4, 43, 6, 45, wood[4])
    c.set_px(6, 44, wood[3])
    c.set_px(5, 44, kuro[3])
    # Right foot block
    c.rect(24, 43, 28, 46, darkwood[0])
    c.rect(25, 43, 27, 45, wood[2])
    c.set_px(27, 44, darkwood[2])
    c.set_px(26, 44, kuro[2])

    # Dark cellar interior cavity + horizontal wooden drawer-slide rails
    c.rect(7, 12, 24, 42, darkwood[0])
    for ry in (13, 25, 37):
        c.hline(6, 8, ry, wood[3])
        c.hline(23, 25, ry, wood[2])
        c.hline(6, 8, ry + 1, darkwood[2])
        c.hline(23, 25, ry + 1, darkwood[1])

    # Helper for drawing an upturned copper helmet projecting like a drawer
    def draw_helmet_back_and_cavity(x1: int, x2: int, y_top: int) -> None:
        # Back rolled copper brim arc + dark interior bowl
        c.hline(x1 + 2, x2 - 2, y_top, aka[0])
        c.hline(x1 + 1, x2 - 1, y_top + 1, aka[0])
        for x in range(x1 + 2, x2 - 1):
            col = orange[4] if x < 13 else (aka[5] if x < 19 else aka[3])
            c.set_px(x, y_top + 1, col)
        # Side brim drawer-runner lugs resting on wooden cleats
        c.set_px(x1, y_top + 2, aka[0])
        c.set_px(x1, y_top + 3, orange[4])
        c.set_px(x1, y_top + 4, aka[0])
        c.set_px(x2, y_top + 2, aka[0])
        c.set_px(x2, y_top + 3, aka[3])
        c.set_px(x2, y_top + 4, aka[0])

        # Hollow dark interior of upturned helmet (y_top+2 .. y_top+4)
        for y in range(y_top + 2, y_top + 5):
            c.set_px(x1 + 1, y, orange[4] if y == y_top + 2 else orange[3])
            c.set_px(x2 - 1, y, aka[3] if y == y_top + 2 else aka[2])
            for x in range(x1 + 2, x2 - 1):
                # Subtle inner copper glow on inner right wall from top-left light
                if x >= x2 - 4 and y >= y_top + 3:
                    ic = brick[1]
                elif x >= x2 - 6 and y == y_top + 3:
                    ic = aka[1]
                else:
                    ic = aka[0]
                c.set_px(x, y, ic)

    def draw_helmet_front_and_dome(x1: int, x2: int, y_top: int) -> None:
        # Front rolled brim + projecting helmet visor peak (acts like drawer pull!)
        yf = y_top + 4
        c.set_px(x1 + 1, yf, aka[0])
        c.set_px(x2 - 1, yf, aka[0])
        for x in range(x1 + 2, x2 - 1):
            if x < 13:
                col = orange[5] if x < 11 else orange[4]
            elif x <= 18:
                col = orange[5]
            else:
                col = aka[5] if x < 22 else aka[3]
            c.set_px(x, yf, col)

        # Projecting front visor peak lip at center (x=12..19, yf+1)
        c.hline(x1 + 2, x2 - 2, yf + 1, aka[2])
        c.hline(12, 19, yf + 1, orange[4])
        c.hline(13, 16, yf + 1, orange[5])
        c.set_px(11, yf + 1, aka[0])
        c.set_px(20, yf + 1, aka[0])
        c.hline(12, 19, yf + 2, aka[0])

        # Upturned rounded copper helmet dome hanging below brim (yf+2 .. yf+7)
        dome_rows = [
            (yf + 2, x1 + 2, x2 - 2),
            (yf + 3, x1 + 2, x2 - 2),
            (yf + 4, x1 + 3, x2 - 3),
            (yf + 5, x1 + 4, x2 - 4),
            (yf + 6, x1 + 6, x2 - 6),
        ]
        for idx, (y, lx, rx) in enumerate(dome_rows):
            c.set_px(lx, y, aka[0])
            c.set_px(rx, y, aka[0])
            span = max(1, rx - lx)
            for x in range(lx + 1, rx):
                t = (x - lx) / span
                if idx == 4:
                    # Lower contour outline + subtle bounce
                    col = aka[2] if t < 0.5 else aka[1]
                elif t < 0.22:
                    col = orange[4] if idx < 2 else orange[3]
                elif t < 0.42:
                    col = orange[5] if idx == 1 else (orange[4] if idx < 3 else aka[5])
                elif t < 0.62:
                    col = orange[3] if idx < 2 else aka[4]
                elif t < 0.82:
                    col = aka[3] if idx < 3 else aka[2]
                else:
                    col = aka[2] if idx < 2 else aka[1]
                c.set_px(x, y, col)

        # Bottom outline of dome + protruding dorsal helmet crest keel
        bot_y = yf + 7
        c.hline(x1 + 6, x2 - 6, bot_y, aka[0])
        # Raised central helmet comb/keel ridge running down center (x=15..16)
        for y in range(yf + 2, bot_y):
            c.set_px(15, y, orange[5] if y < yf + 5 else orange[4])
            c.set_px(16, y, aka[2])
        c.set_px(15, bot_y, orange[3])
        c.set_px(16, bot_y, aka[1])
        c.set_px(14, bot_y, aka[0])
        c.set_px(17, bot_y, aka[0])
        c.set_px(15, bot_y + 1, aka[0])
        c.set_px(16, bot_y + 1, aka[0])

        # Riveted brow band right below brim (y = yf + 2)
        for rx in (x1 + 4, 13, 18, x2 - 4):
            if x1 + 2 < rx < x2 - 2:
                c.set_px(rx, yf + 2, orange[5])
                c.set_px(rx, yf + 3, aka[1])

    # 3. Draw Top Helmet (y_top=10, x=6..25)
    draw_helmet_back_and_cavity(6, 25, 10)
    draw_helmet_front_and_dome(6, 25, 10)

    # 4. Draw Middle Helmet Back & Cavity (pulled out wider/forward: x=5..26, y_top=22)
    draw_helmet_back_and_cavity(5, 26, 22)

    # 5. Pale Turnip Nestled Inside Middle Helmet & Rising Above Its Brim (y=13..26)
    # Leafy green stalk tuft rising from crown (y=13..18)
    # Left leaf
    c.set_px(12, 15, foliage[0])
    c.set_px(13, 14, foliage[0])
    c.set_px(14, 14, foliage[0])
    c.set_px(13, 15, foliage[6])
    c.set_px(14, 15, foliage[5])
    c.set_px(13, 16, foliage[0])
    c.set_px(14, 16, foliage[4])
    c.set_px(15, 16, foliage[3])
    # Center shoot
    c.set_px(15, 13, foliage[0])
    c.set_px(16, 13, foliage[0])
    c.set_px(15, 14, moss[5])
    c.set_px(16, 14, foliage[5])
    c.set_px(15, 15, moss[4])
    c.set_px(16, 15, foliage[4])
    c.set_px(16, 16, foliage[3])
    c.set_px(15, 17, foliage[3])
    c.set_px(16, 17, foliage[2])
    # Right leaf
    c.set_px(17, 14, foliage[0])
    c.set_px(18, 14, foliage[0])
    c.set_px(19, 15, foliage[0])
    c.set_px(17, 15, foliage[5])
    c.set_px(18, 15, foliage[4])
    c.set_px(17, 16, foliage[4])
    c.set_px(18, 16, foliage[2])
    c.set_px(19, 16, foliage[0])
    c.set_px(14, 17, foliage[0])
    c.set_px(17, 17, foliage[0])

    # Plump pale turnip bulb (x=10..21, y=18..26)
    turnip_spans = {
        18: (13, 18),
        19: (11, 20),
        20: (10, 21),
        21: (10, 21),
        22: (10, 21),
        23: (10, 21),
        24: (11, 20),
        25: (12, 19),
    }
    for ty, (lx, rx) in turnip_spans.items():
        c.set_px(lx, ty, cream[0] if ty >= 20 else kinari[0])
        c.set_px(rx, ty, cream[0])
        for x in range(lx + 1, rx):
            if ty == 18:
                c.set_px(x, ty, kinari[0])
            elif ty == 19:
                # Subtle rosy-pale turnip crown blush
                col = pink[5] if x <= 14 else (kinari[4] if x <= 17 else pink[3])
                c.set_px(x, ty, col)
            elif ty == 20:
                col = white[6] if x <= 14 else (kinari[5] if x <= 17 else kinari[3])
                c.set_px(x, ty, col)
            else:
                # Pale creamy-white root body shaded left-to-right
                if x <= 13:
                    col = white[6] if ty <= 22 else cream[6]
                elif x <= 16:
                    col = cream[6] if ty <= 22 else cream[5]
                elif x <= 18:
                    col = cream[5] if ty <= 21 else cream[4]
                else:
                    col = cream[3] if ty <= 23 else cream[2]
                c.set_px(x, ty, col)
    # Fine root striation detail on pale bulb
    c.set_px(17, 22, cream[3])
    c.set_px(18, 22, cream[3])
    c.set_px(13, 24, cream[4])
    c.set_px(14, 24, cream[4])

    # 6. Draw Middle Helmet Front Brim & Dome OVER bottom of turnip so turnip sits inside
    draw_helmet_front_and_dome(5, 26, 22)

    # 7. Draw Bottom Helmet (y_top=34, x=6..25)
    draw_helmet_back_and_cavity(6, 25, 34)
    draw_helmet_front_and_dome(6, 25, 34)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-stone-grain-scoop-chair (32x32)
# ---------------------------------------------------------------------------
def draw_stone_grain_scoop_chair() -> Image.Image:
    c = Canvas(32, 32)
    concrete = PAL["concrete"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under the two chiseled feet (clear arch gap at y=26..28)
    c.hline(5, 13, 29, ink[0])
    c.hline(6, 12, 30, asphalt[0])
    c.hline(4, 13, 28, asphalt[0])

    c.hline(18, 26, 29, ink[0])
    c.hline(19, 25, 30, asphalt[0])
    c.hline(18, 27, 28, asphalt[0])
    # Subtle soft shadow under raised center arch on ground floor only
    c.hline(14, 17, 29, asphalt[0])

    # 2. Short Squared Handle Rising Behind the Back (x=12..19, y=1..7)
    # Chiseled square top plane (y=1..4)
    c.hline(12, 18, 1, pavement[0])
    c.set_px(12, 2, pavement[0])
    c.hline(13, 15, 2, concrete[6])
    c.hline(16, 17, 2, concrete[5])
    c.set_px(18, 2, pavement[0])
    c.set_px(19, 2, pavement[0])

    c.set_px(12, 3, pavement[0])
    c.set_px(13, 3, concrete[6])
    c.hline(14, 16, 3, concrete[5])
    c.set_px(17, 3, concrete[4])
    c.set_px(18, 3, pavement[2])
    c.set_px(19, 3, pavement[0])

    # Front ridge + squared vertical shaft descending behind the backrest (y=4..7)
    c.set_px(12, 4, pavement[0])
    c.hline(13, 15, 4, concrete[5])
    c.hline(16, 17, 4, concrete[4])
    c.set_px(18, 4, pavement[2])
    c.set_px(19, 4, pavement[0])

    for y in range(5, 8):
        c.set_px(12, y, pavement[0])
        c.set_px(13, y, concrete[4])
        c.set_px(14, y, concrete[3])
        c.set_px(15, y, concrete[3] if y == 5 else pavement[3])
        c.set_px(16, y, pavement[3] if y == 5 else pavement[2])
        c.set_px(17, y, pavement[2])
        c.set_px(18, y, pavement[1])
        c.set_px(19, y, pavement[0])

    # 3. Two Chiseled Granite Feet (left x=5..12, right x=19..26, y=25..29)
    def draw_chiseled_foot(x1: int, x2: int, is_left: bool) -> None:
        c.hline(x1 + 1, x2 - 1, 29, pavement[0])
        for y in range(25, 29):
            c.set_px(x1, y, pavement[0])
            c.set_px(x2, y, pavement[0])
            # 3 faceted chisel planes: left bevel, front face, right shadow facet
            c.set_px(x1 + 1, y, concrete[5] if is_left else concrete[4])
            c.set_px(x1 + 2, y, concrete[4] if is_left else concrete[3])
            c.set_px(x1 + 3, y, concrete[3] if is_left else pavement[3])
            c.set_px(x1 + 4, y, pavement[3] if is_left else pavement[2])
            c.set_px(x1 + 5, y, pavement[2])
            c.set_px(x1 + 6, y, pavement[1])
        # Chisel bevel notch at bottom corners
        c.set_px(x1, 29, asphalt[0])
        c.set_px(x2, 29, asphalt[0])

    draw_chiseled_foot(5, 12, is_left=True)
    draw_chiseled_foot(19, 26, is_left=False)

    # 4. Hollow Granite Scoop Chair Body (x=3..28, y=6..25)
    # Outer contour per row
    outer_spans: dict[int, tuple[int, int]] = {
        6: (9, 22),
        7: (7, 24),
        8: (5, 26),
        9: (4, 27),
        10: (4, 27),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
    }

    # Base fill with outline
    for y, (lx, rx) in outer_spans.items():
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y in (6, 25):
                c.set_px(x, y, pavement[0])
            else:
                c.set_px(x, y, concrete[3])
    # Smooth outer curve outline transitions
    for y in range(7, 25):
        lx, rx = outer_spans[y]
        plx, prx = outer_spans[y - 1]
        for x in range(min(lx, plx), max(lx, plx) + 1):
            if x < max(lx, plx):
                c.set_px(x, y if lx < plx else y - 1, pavement[0])
        for x in range(min(rx, prx), max(rx, prx) + 1):
            if x > min(rx, prx):
                c.set_px(x, y if rx > prx else y - 1, pavement[0])

    # Continuous back rim outline at y=6..7 passing IN FRONT of squared handle base
    c.hline(9, 22, 6, pavement[0])
    c.set_px(7, 7, pavement[0])
    c.set_px(8, 7, pavement[0])
    c.set_px(23, 7, pavement[0])
    c.set_px(24, 7, pavement[0])

    # High arched granite backrest top rim (3/4 top plane, y=7..9, 3px thick wall)
    for x in range(8, 24):
        c.set_px(x, 7, concrete[6] if x <= 15 else concrete[5])
        c.set_px(x, 8, concrete[5] if x <= 17 else concrete[4])
    for x in range(6, 26):
        if x <= 8 or x >= 23:
            c.set_px(x, 8, concrete[5] if x < 16 else concrete[4])
            c.set_px(x, 9, concrete[5] if x < 16 else concrete[4])
    # Inner rim edge crease along top of hollow scoop cavity
    c.hline(9, 22, 9, pavement[1])

    # Concave hollow inner granite backrest bowl (x=8..23, y=10..17)
    # Opposing internal lighting: left inside wall in self-shadow, right inside wall lit!
    for y in range(10, 18):
        c.set_px(7, y, pavement[0])
        c.set_px(24, y, concrete[5] if y <= 14 else concrete[4])
        for x in range(8, 24):
            if x <= 9:
                col = pavement[1]
            elif x <= 11:
                col = pavement[2]
            elif x <= 14:
                col = pavement[3] if y > 11 else pavement[2]
            elif x <= 18:
                col = concrete[3] if y > 10 else pavement[3]
            elif x <= 21:
                col = concrete[4] if y > 10 else concrete[3]
            else:
                col = concrete[5] if (12 <= y <= 16 and x == 22) else concrete[4]
            c.set_px(x, y, col)

    # Wide Cutaway Front — Sweeping Side Armrest Rims & Outer Cheeks (y=9..21)
    # Left wall (x=3..7) & right wall (x=24..28) slope forward and downward to front scoop lip
    for y in range(9, 22):
        lx, rx = outer_spans[y]
        # Left swept cutaway rim + lit outer cheek
        for x in range(lx + 1, 8):
            if y <= 13:
                col = concrete[6] if x == lx + 1 else concrete[5]
            elif y <= 18:
                col = concrete[5] if x >= 6 else concrete[4]
            else:
                col = concrete[5] if x >= 5 else concrete[3]
            c.set_px(x, y, col)

        # Right swept cutaway rim (top bevel at x=24..25) + shaded outer right cheek (x=26..rx-1)
        for x in range(24, rx):
            if x <= 25 and y <= 20:
                # Top chiseled bevel of right cutaway wall
                col = concrete[4] if y <= 15 else concrete[3]
            elif x == 26 and y <= 17:
                col = pavement[2]
            else:
                col = pavement[1]
            c.set_px(x, y, col)

    # Crisp dark inner edge defining the wide U-shaped cutaway opening (x=8..23)
    for y in range(10, 20):
        c.set_px(7, y, pavement[0] if y < 16 else pavement[1])
        c.set_px(23, y, pavement[3] if y < 16 else concrete[3])

    # Deep Scooped Granite Seat Pan (3/4 top plane inside cutaway front, x=7..24, y=17..21)
    c.hline(9, 22, 17, pavement[2])
    for y in range(18, 22):
        for x in range(7, 25):
            if y == 21:
                # Scooped front blade bevel highlight across wide cutaway front
                col = concrete[6] if 8 <= x <= 17 else (concrete[5] if x <= 22 else concrete[4])
            elif x <= 9:
                col = pavement[2]
            elif x <= 12:
                col = pavement[3] if y == 18 else concrete[3]
            elif x <= 20:
                col = concrete[4] if y >= 19 else concrete[3]
            else:
                col = concrete[3]
            c.set_px(x, y, col)

    # Chiseled Front Scoop Lip & Curved Under-Apron (y=22..24, x=5..26)
    for x in range(5, 27):
        if x in (4, 27):
            continue
        # Sharp upper front edge of scoop blade at y=22
        if x == 5 or x == 26:
            c.set_px(x, 22, pavement[0])
        elif x <= 16:
            c.set_px(x, 22, concrete[5])
        elif x <= 22:
            c.set_px(x, 22, concrete[4])
        else:
            c.set_px(x, 22, pavement[3])

    for y in (23, 24):
        c.set_px(5, y, pavement[0])
        c.set_px(26, y, pavement[0])
        for x in range(6, 26):
            if y == 23:
                col = concrete[3] if x <= 11 else (pavement[3] if x <= 18 else pavement[2])
            else:
                col = pavement[2] if x <= 13 else pavement[1]
            c.set_px(x, y, col)
    c.hline(6, 25, 25, pavement[0])

    # 5. Intentional Granite Mineral Speckles & Chisel Facet Marks
    granite_flecks = [
        (10, 8, concrete[6]),
        (19, 8, pavement[3]),
        (5, 13, pavement[3]),
        (5, 16, concrete[6]),
        (11, 13, pavement[1]),
        (16, 12, pavement[2]),
        (20, 14, concrete[5]),
        (18, 16, pavement[3]),
        (14, 19, concrete[5]),
        (19, 20, pavement[3]),
        (26, 13, concrete[1]),
        (27, 16, pavement[2]),
        (9, 23, pavement[2]),
        (16, 23, concrete[3]),
        (22, 23, pavement[1]),
        (7, 27, concrete[5]),
        (21, 27, pavement[1]),
    ]
    for fx, fy, fcol in granite_flecks:
        c.set_px(fx, fy, fcol)

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-hammerhead-log-split-bin", (48, 32), draw_hammerhead_log_split_bin()),
        ("fa-copper-helmet-cellar-rack", (32, 48), draw_copper_helmet_cellar_rack()),
        ("fa-stone-grain-scoop-chair", (32, 32), draw_stone_grain_scoop_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()