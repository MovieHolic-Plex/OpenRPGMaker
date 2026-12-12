import math
import os
import random
import sys
from PIL import Image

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
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_guard_bootlocker_seat() -> Image.Image:
    c = Canvas(48, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    cha = PAL["cha"]
    red = PAL["red"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Contact shadow under bench chest and protruding iron-shod boot toes
    c.hline(3, 44, 29, pave[0])
    c.hline(5, 42, 29, ink[0])
    c.hline(4, 6, 30, pave[0])
    c.hline(41, 43, 30, pave[0])
    c.hline(8, 18, 30, pave[0])
    c.hline(9, 17, 30, ink[0])
    c.hline(28, 38, 30, pave[0])
    c.hline(29, 37, 30, ink[0])

    # Lower oak chest body (x=3..44, y=15..28)
    c.rect(3, 15, 44, 28, wood[0])

    # Left oak corner post (x=3..6)
    c.vline(3, 15, 28, wood[0])
    c.vline(4, 16, 26, wood[5])
    c.vline(5, 16, 26, wood[4])
    c.vline(6, 16, 27, wood[2])
    c.hline(4, 6, 15, wood[1])
    c.set(4, 27, wood[3])
    c.set(5, 27, wood[3])
    c.hline(3, 6, 28, wood[0])
    # Left lower iron corner bracket
    c.rect(3, 25, 6, 27, steel[0])
    c.vline(4, 25, 27, steel[4])
    c.vline(5, 25, 27, steel[3])
    c.vline(6, 25, 27, steel[1])
    c.set(4, 26, steel[5])

    # Center oak divider post (x=22..25)
    c.vline(22, 15, 27, wood[1])
    c.vline(23, 16, 26, wood[4])
    c.vline(24, 16, 26, wood[3])
    c.vline(25, 15, 27, wood[1])
    c.set(23, 15, wood[2])
    c.set(24, 15, wood[1])
    c.set(23, 27, wood[3])
    c.set(24, 27, wood[2])
    c.hline(22, 25, 28, wood[0])

    # Right oak corner post (x=41..44)
    c.vline(41, 15, 27, wood[1])
    c.vline(42, 16, 26, wood[3])
    c.vline(43, 16, 26, wood[2])
    c.vline(44, 15, 28, wood[0])
    c.hline(41, 43, 15, wood[1])
    c.set(42, 27, wood[2])
    c.set(43, 27, wood[1])
    c.hline(41, 44, 28, wood[0])
    # Right lower iron corner bracket
    c.rect(41, 25, 44, 27, steel[0])
    c.vline(41, 25, 27, steel[1])
    c.vline(42, 25, 27, steel[3])
    c.vline(43, 25, 27, steel[2])
    c.set(42, 26, steel[4])

    # Two broad open bays (left: x=7..21, right: x=26..40)
    for bx0, bx1 in ((7, 21), (26, 40)):
        # Top apron rail under bench overhang
        c.hline(bx0, bx1, 15, wood[1])
        c.hline(bx0, (bx0 + bx1) // 2, 16, wood[3])
        c.hline((bx0 + bx1) // 2 + 1, bx1, 16, wood[2])

        # Deep recessed bay interior
        c.rect(bx0, 17, bx1, 20, dwood[0])
        c.rect(bx0, 21, bx1, 22, dwood[1])
        c.hline(bx0, bx1, 23, dwood[1])
        c.hline(bx0, bx1, 24, dwood[2])
        c.rect(bx0, 25, bx1, 26, dwood[3])

        # 3/4 interior right side-wall thickness inside bay
        c.vline(bx1 - 1, 18, 25, dwood[2])
        c.vline(bx1, 18, 25, dwood[1])

        # Floor plank seam & front oak sill
        c.vline(bx0 + 2, 24, 26, dwood[1])
        c.vline(bx1 - 2, 24, 26, dwood[2])
        c.hline(bx0, bx1, 27, wood[3])
        c.hline(bx0, bx0 + 3, 27, wood[4])
        c.hline(bx0, bx1, 28, wood[0])

        # Upper corner timber corbels
        c.set(bx0, 17, wood[2])
        c.set(bx1, 17, wood[1])

    # Square-toed iron-shod boots emerging from each bay
    for x0 in (9, 29):
        # Cast shadow on bay floor to right of boot
        c.vline(x0 + 9, 24, 26, dwood[0])
        c.set(x0 + 9, 27, wood[1])

        # Upper leather boot shaft receding into bay shadow
        c.hline(x0 + 2, x0 + 6, 18, cha[0])
        c.hline(x0 + 2, x0 + 4, 18, cha[1])
        for y in (19, 20):
            c.set(x0 + 1, y, cha[0])
            c.set(x0 + 2, y, cha[3])
            c.set(x0 + 3, y, cha[3])
            c.set(x0 + 4, y, cha[2])
            c.set(x0 + 5, y, cha[2])
            c.set(x0 + 6, y, cha[1])
            c.set(x0 + 7, y, cha[0])

        # Ankle strap with small iron buckle
        c.set(x0 + 1, 21, cha[0])
        c.set(x0 + 2, 21, cha[4])
        c.set(x0 + 3, 21, cha[4])
        c.set(x0 + 4, 21, steel[5])
        c.set(x0 + 5, 21, steel[3])
        c.set(x0 + 6, 21, cha[2])
        c.set(x0 + 7, 21, cha[0])

        # Sloping leather vamp
        c.set(x0 + 1, 22, cha[0])
        c.hline(x0 + 2, x0 + 3, 22, cha[5])
        c.hline(x0 + 4, x0 + 5, 22, cha[4])
        c.set(x0 + 6, 22, cha[2])
        c.set(x0 + 7, 22, cha[0])

        c.set(x0, 23, cha[0])
        c.hline(x0 + 1, x0 + 3, 23, cha[5])
        c.hline(x0 + 4, x0 + 5, 23, cha[4])
        c.hline(x0 + 6, x0 + 7, 23, cha[3])
        c.set(x0 + 8, 23, cha[0])

        # Broad square iron-shod toe cap (9px wide boxy square front, y=24..28)
        # Row 24: riveted back overlap of steel plate
        c.set(x0, 24, steel[0])
        c.set(x0 + 1, 24, steel[2])
        c.hline(x0 + 2, x0 + 4, 24, steel[4])
        c.hline(x0 + 5, x0 + 6, 24, steel[3])
        c.set(x0 + 7, 24, steel[1])
        c.set(x0 + 8, 24, steel[0])

        # Row 25: flat gleaming top plane of square iron toe
        c.set(x0, 25, steel[0])
        c.hline(x0 + 1, x0 + 3, 25, steel[6])
        c.hline(x0 + 4, x0 + 5, 25, steel[5])
        c.hline(x0 + 6, x0 + 7, 25, steel[4])
        c.set(x0 + 8, 25, steel[0])

        # Row 26: crisp square horizontal front bevel
        c.set(x0, 26, steel[0])
        c.hline(x0 + 1, x0 + 2, 26, steel[5])
        c.hline(x0 + 3, x0 + 5, 26, steel[3])
        c.hline(x0 + 6, x0 + 7, 26, steel[2])
        c.set(x0 + 8, 26, steel[0])

        # Row 27: vertical flat front face of iron-shod toe & heavy sole plate
        c.set(x0, 27, steel[0])
        c.hline(x0 + 1, x0 + 2, 27, steel[3])
        c.hline(x0 + 3, x0 + 5, 27, steel[2])
        c.hline(x0 + 6, x0 + 7, 27, steel[1])
        c.set(x0 + 8, 27, steel[0])

        # Row 28: flat squared bottom outline projecting forward
        c.hline(x0, x0 + 8, 28, steel[0])

    # Oak bench top plane (x=2..45, y=4..14)
    c.hline(3, 44, 4, wood[0])
    for y in range(5, 13):
        c.set(2, y, wood[0])
        c.set(45, y, wood[0])
        for x in range(3, 45):
            if y == 5:
                col = cedar[5] if x < 18 else (wood[6] if x < 34 else wood[5])
            elif y == 9:
                col = wood[3] if x < 24 else wood[2]
            elif y == 12:
                col = cedar[5] if x < 17 else (wood[6] if x < 33 else wood[5])
            else:
                col = wood[6] if x < 15 else (wood[5] if x < 33 else wood[4])
            c.set(x, y, col)

    # Subtle oak wood grain lines on top planks
    c.hline(8, 12, 7, cedar[5])
    c.hline(7, 11, 10, wood[4])
    c.hline(35, 39, 7, wood[3])
    c.hline(36, 40, 11, wood[3])

    # Front overhanging lip of oak bench top (y=13..14)
    c.set(2, 13, wood[0])
    c.hline(3, 16, 13, wood[4])
    c.hline(17, 33, 13, wood[3])
    c.hline(34, 44, 13, wood[2])
    c.set(45, 13, wood[0])
    c.hline(2, 45, 14, wood[0])

    # Wrought-iron binding straps on left and right ends of bench top
    for sx, is_left in ((4, True), (41, False)):
        c.hline(sx, sx + 2, 4, steel[0])
        c.hline(sx, sx + 2, 14, steel[0])
        for y in range(5, 12):
            c.set(sx, y, steel[1])
            c.set(sx + 1, y, steel[4] if is_left else steel[3])
            c.set(sx + 2, y, steel[2])
        c.set(sx + 1, 5, steel[5] if is_left else steel[4])
        c.set(sx + 1, 8, steel[6] if is_left else steel[5])
        c.set(sx, 12, steel[2] if is_left else steel[1])
        c.set(sx + 1, 12, steel[5] if is_left else steel[4])
        c.set(sx + 2, 12, steel[3] if is_left else steel[2])
        c.set(sx, 13, steel[1])
        c.set(sx + 1, 13, steel[3] if is_left else steel[2])
        c.set(sx + 2, 13, steel[1])

    # Cast shadow of the round shield onto the oak bench top (bottom-right)
    for x in range(16, 37):
        nx = (x - 24.3) / 12.0
        if abs(nx) <= 1.0:
            dy = 5.7 * math.sqrt(1.0 - nx * nx)
            yb = int(math.floor(8.6 + dy))
            for y in range(max(7, yb - 1), min(13, yb + 1)):
                if c.get(x, y) != wood[0]:
                    c.set(x, y, wood[2] if y < 12 else wood[3])

    # Round shield seat mounted centrally on the bench top (x=12..35, y=2..14)
    cx, cy, rx, ry = 23.5, 7.6, 11.8, 5.7
    col_bounds: dict[int, tuple[int, int]] = {}
    for x in range(12, 36):
        nx = (x - cx) / rx
        if abs(nx) <= 1.0:
            dy = ry * math.sqrt(1.0 - nx * nx)
            y0 = int(math.ceil(cy - dy))
            y1 = int(math.floor(cy + dy))
            col_bounds[x] = (y0, y1)

    # 1px extruded front steel rim thickness of shield
    for x, (y0, y1) in col_bounds.items():
        c.set(x, y1 + 1, steel[0])
        if 15 <= x <= 32:
            c.set(x, y1, steel[2] if x < 23 else steel[1])

    # Shield top surface: steel rim, painted crimson planks, domed steel boss
    for x, (y0, y1) in col_bounds.items():
        for y in range(y0, y1 + 1):
            is_edge = (
                x == 12
                or x == 35
                or y == y0
                or y == y1
                or (x - 1 in col_bounds and (y < col_bounds[x - 1][0] or y > col_bounds[x - 1][1]))
                or (x + 1 in col_bounds and (y < col_bounds[x + 1][0] or y > col_bounds[x + 1][1]))
            )
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d = math.sqrt(nx * nx + ny * ny)
            light = -0.65 * nx - 0.75 * ny

            if is_edge:
                if y == y1 and 14 <= x <= 33:
                    c.set(x, y, steel[4] if x < 22 else (steel[3] if x < 28 else steel[2]))
                else:
                    c.set(x, y, steel[0])
            elif d >= 0.73:
                # Steel shield rim
                if light > 0.45:
                    col = steel[6]
                elif light > 0.15:
                    col = steel[5]
                elif light > -0.15:
                    col = steel[4]
                elif light > -0.45:
                    col = steel[3]
                else:
                    col = steel[2]
                c.set(x, y, col)
            elif d >= 0.66:
                # Recessed inner rim groove
                c.set(x, y, red[0] if light < 0.1 else red[1])
            elif d >= 0.27:
                # Painted crimson wooden shield planks
                if y == 7 or y == 9:
                    col = red[1] if light > 0 else red[0]
                else:
                    if light > 0.32:
                        col = red[4]
                    elif light > 0.05:
                        col = red[3]
                    elif light > -0.25:
                        col = red[2]
                    else:
                        col = red[1]
                c.set(x, y, col)
            elif d >= 0.20:
                # Steel boss collar ring
                c.set(x, y, steel[1] if light < 0.2 else steel[2])
            else:
                # Raised central steel boss dome
                blight = -(x - cx) / 2.8 - (y - cy) / 1.5
                if blight > 0.55:
                    col = steel[6]
                elif blight > 0.15:
                    col = steel[5]
                elif blight > -0.25:
                    col = steel[4]
                else:
                    col = steel[3]
                c.set(x, y, col)

    # Crisp boss highlight & rim rivets
    c.set(22, 7, steel[6])
    c.set(23, 7, steel[6])
    c.set(25, 8, steel[2])
    for rx_p, ry_p, rcol in (
        (18, 4, steel[6]),
        (28, 4, steel[5]),
        (14, 7, steel[6]),
        (33, 8, steel[4]),
        (18, 11, steel[5]),
        (29, 11, steel[3]),
    ):
        c.set(rx_p, ry_p, rcol)

    return c.img


def draw_tunnel_porter_yoke() -> Image.Image:
    c = Canvas(48, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Contact shadows under the two squat iron lanterns
    for lx0 in (2, 30):
        c.set(lx0 - 1, 29, pave[0])
        c.set(lx0 + 16, 29, pave[0])
        c.hline(lx0, lx0 + 15, 30, pave[0])
        c.hline(lx0 + 1, lx0 + 14, 30, ink[0])

    # Draw the two squat iron lanterns (left: x0=3..16, right: x0=31..44)
    for x0 in (3, 31):
        # 3/4 top hood of squat lantern (y=11..15)
        c.hline(x0 + 1, x0 + 12, 11, kuro[0])
        for y in (12, 13):
            c.set(x0, y, kuro[0])
            c.hline(x0 + 1, x0 + 5, y, kuro[5] if y == 13 else kuro[2])
            c.hline(x0 + 6, x0 + 9, y, kuro[4] if y == 13 else kuro[1])
            c.hline(x0 + 10, x0 + 12, y, kuro[3] if y == 13 else kuro[1])
            c.set(x0 + 13, y, kuro[0])

        # Overhanging squat roof eave (x=x0-1..x0+14, y=14..15)
        c.set(x0 - 1, 14, kuro[0])
        c.hline(x0, x0 + 5, 14, kuro[6])
        c.hline(x0 + 6, x0 + 10, 14, kuro[5])
        c.hline(x0 + 11, x0 + 13, 14, kuro[4])
        c.set(x0 + 14, 14, kuro[0])

        c.set(x0 - 1, 15, kuro[0])
        c.hline(x0, x0 + 5, 15, kuro[3])
        c.hline(x0 + 6, x0 + 10, 15, kuro[2])
        c.hline(x0 + 11, x0 + 13, 15, kuro[1])
        c.set(x0 + 14, 15, kuro[0])

        # Squat iron body housing (x=x0..x0+13, y=16..26)
        c.rect(x0, 16, x0 + 13, 26, kuro[0])
        c.hline(x0 + 1, x0 + 12, 16, kuro[1])

        # Left forged iron pillar
        c.vline(x0, 16, 26, kuro[0])
        c.vline(x0 + 1, 17, 25, kuro[5])
        c.vline(x0 + 2, 17, 25, kuro[3])
        c.set(x0 + 1, 18, kuro[6])
        c.set(x0 + 1, 24, kuro[6])

        # Right forged iron pillar
        c.vline(x0 + 11, 17, 25, kuro[2])
        c.vline(x0 + 12, 17, 25, kuro[2])
        c.vline(x0 + 13, 16, 26, kuro[0])
        c.set(x0 + 12, 18, kuro[4])
        c.set(x0 + 12, 24, kuro[4])

        # Glowing amber front window (x=x0+3..x0+10, y=17..25)
        c.rect(x0 + 3, 17, x0 + 10, 25, orange[2])
        c.rect(x0 + 4, 18, x0 + 9, 24, orange[4])
        c.rect(x0 + 5, 19, x0 + 8, 24, yellow[3])
        c.rect(x0 + 5, 20, x0 + 8, 23, yellow[4])
        c.rect(x0 + 6, 20, x0 + 7, 23, yellow[5])
        c.set(x0 + 6, 19, yellow[5])

        # Arched window top corners & inner bezel shading
        c.set(x0 + 3, 17, orange[0])
        c.set(x0 + 10, 17, orange[0])
        c.hline(x0 + 4, x0 + 9, 17, orange[1])
        c.vline(x0 + 10, 18, 24, orange[1])
        c.set(x0 + 4, 18, cream[6])

        # Backlit thin horizontal protective iron cage bar across window
        c.set(x0 + 3, 22, orange[0])
        c.set(x0 + 4, 22, orange[1])
        c.hline(x0 + 5, x0 + 8, 22, orange[2])
        c.set(x0 + 9, 22, orange[1])
        c.set(x0 + 10, 22, orange[0])

        # Lower sill catching warm amber light
        c.hline(x0 + 1, x0 + 3, 26, kuro[4])
        c.hline(x0 + 4, x0 + 9, 26, yellow[1])
        c.hline(x0 + 10, x0 + 12, 26, kuro[2])

        # Wide squat flared base feet (x=x0-1..x0+14, y=27..29)
        c.set(x0 - 1, 27, kuro[0])
        c.hline(x0, x0 + 4, 27, kuro[5])
        c.hline(x0 + 5, x0 + 8, 27, orange[2])
        c.hline(x0 + 9, x0 + 13, 27, kuro[3])
        c.set(x0 + 14, 27, kuro[0])

        c.set(x0 - 1, 28, kuro[0])
        c.hline(x0, x0 + 4, 28, kuro[3])
        c.set(x0 + 5, 28, kuro[2])
        c.hline(x0 + 6, x0 + 7, 28, kuro[0])
        c.hline(x0 + 8, x0 + 10, 28, kuro[2])
        c.hline(x0 + 11, x0 + 13, 28, kuro[1])
        c.set(x0 + 14, 28, kuro[0])

        c.hline(x0 - 1, x0 + 5, 29, kuro[0])
        c.hline(x0 + 6, x0 + 7, 29, ink[0])
        c.hline(x0 + 8, x0 + 14, 29, kuro[0])

    # Cast shadow of the oak yoke across the 3/4 top roofs of both lanterns
    for x0 in (3, 31):
        c.hline(x0 + 1, x0 + 12, 12, kuro[1])
        c.hline(x0 + 2, x0 + 11, 13, kuro[3])

    # Bowed oak carrying yoke with broad semicircular shoulder notch between lanterns (x=1..46)
    yoke_cols: dict[int, tuple[int, int, int]] = {}
    for x in range(1, 47):
        dx = abs(x - 23.5)
        # Smoothly bowed rear contour across the entire span
        if dx <= 8.5:
            yb = 2
        elif dx <= 13.5:
            yb = 3
        elif dx <= 17.5:
            yb = 4
        elif dx <= 20.5:
            yb = 5
        else:
            yb = 6

        # Front lip of 3/4 top plane: thick shoulder horns & sculpted broad center notch (x=18..29)
        if dx <= 1.5:
            yft = 5
        elif dx <= 2.5:
            yft = 5
        elif dx <= 3.5:
            yft = 6
        elif dx <= 4.5:
            yft = 7
        elif dx <= 5.5:
            yft = 8
        elif dx <= 7.5:
            yft = 10
        elif dx <= 13.5:
            yft = 9
        elif dx <= 20.5:
            yft = 9
        else:
            yft = 9

        # Vertical front face thickness (3px)
        yfb = yft + (2 if dx >= 21.5 else 3)
        yoke_cols[x] = (yb, yft, yfb)

    for x, (yb, yft, yfb) in yoke_cols.items():
        # Top/back outline
        c.set(x, yb, wood[0])
        # Bottom front outline
        c.set(x, yfb, wood[0])

        # 3/4 top oak surface (yb+1 .. yft)
        for y in range(yb + 1, yft + 1):
            if x == 1 or x == 46:
                c.set(x, y, wood[0])
                continue
            # Step outlines whereyb changes
            if (x - 1 in yoke_cols and y < yoke_cols[x - 1][0]) or (
                x + 1 in yoke_cols and y < yoke_cols[x + 1][0]
            ):
                c.set(x, y, wood[0])
                continue

            if y == yb + 1:
                col = cedar[5] if x < 22 else (wood[6] if x < 35 else wood[5])
            elif y == yft:
                # Sculpted front bevel lip (extra bright on right inner slope of shoulder notch)
                if 24 <= x <= 29:
                    col = cedar[6]
                elif 18 <= x <= 23:
                    col = wood[5]
                elif x < 20:
                    col = cedar[5]
                elif x < 34:
                    col = wood[6]
                else:
                    col = wood[5]
            else:
                if x < 16:
                    col = wood[6]
                elif x < 32:
                    col = wood[5]
                else:
                    col = wood[4]
            c.set(x, y, col)

        # Curved oak grain accents following the bow
        if 7 <= x <= 14 and yb + 2 < yft:
            c.set(x, yb + 2, cedar[5])
        if 11 <= x <= 16 and yb + 4 < yft:
            c.set(x, yb + 4, wood[4])
        if 32 <= x <= 39 and yb + 2 < yft:
            c.set(x, yb + 2, wood[5])
        if 31 <= x <= 36 and yb + 4 < yft:
            c.set(x, yb + 4, wood[3])

        # Vertical front thickness face (yft+1 .. yfb-1)
        for y in range(yft + 1, yfb):
            if x == 1 or x == 46:
                c.set(x, y, wood[0])
                continue
            if 18 <= x <= 22:
                # Left inner slope of concave shoulder notch faces away from top-left light
                col = wood[2] if y == yft + 1 else wood[1]
            elif 23 <= x <= 25:
                # Center bridge inside broad shoulder notch
                col = wood[3] if y == yft + 1 else wood[2]
            elif 26 <= x <= 29:
                # Right inner slope of concave shoulder notch catches top-left light
                col = wood[5] if y == yft + 1 else wood[3]
            elif x < 18:
                col = wood[4] if y == yft + 1 else wood[3]
            else:
                col = wood[3] if y == yft + 1 else wood[2]
            c.set(x, y, col)

    # Carved collar burnish accent around the broad shoulder notch rim (x=18..29)
    for x in range(19, 29):
        _, yft, _ = yoke_cols[x]
        if yft - 1 > yoke_cols[x][0] + 1:
            c.set(x, yft - 1, wood[4] if x < 24 else cedar[4])

    # Iron binding ferrules & lantern saddle clamps on the yoke arms
    for sx, is_left in ((5, True), (41, False)):
        yb, yft, yfb = yoke_cols[sx]
        for x in (sx, sx + 1):
            c.set(x, yb, steel[0])
            c.set(x, yfb, steel[0])
            for y in range(yb + 1, yft):
                c.set(x, y, steel[4] if (x == sx and is_left) else steel[3])
            c.set(x, yft, steel[5] if is_left else steel[4])
            for y in range(yft + 1, yfb):
                c.set(x, y, steel[2] if is_left else steel[1])

    # Iron cradle pins clamping yoke onto top of each squat lantern
    for cx_pin in (9, 38):
        _, yft, yfb = yoke_cols[cx_pin]
        c.vline(cx_pin, yft, yfb + 1, steel[0])
        c.vline(cx_pin + 1, yft, yfb + 1, steel[3] if cx_pin < 24 else steel[2])
        c.set(cx_pin + 1, yfb + 1, steel[0])

    # Small wrought-iron porter rope hooks beneath the outer tips of the yoke
    for hx in (2, 44):
        _, _, yfb = yoke_cols[hx]
        c.set(hx, yfb + 1, steel[0])
        c.set(hx + 1, yfb + 1, steel[4] if hx < 24 else steel[3])
        c.set(hx, yfb + 2, steel[0])
        c.set(hx + 1, yfb + 2, steel[0])
        c.set(hx + 2, yfb + 2, steel[0])

    return c.img


def draw_giant_button_stool() -> Image.Image:
    c = Canvas(32, 32)
    yellow = PAL["yellow"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Contact shadow under the two heavy leather loop feet
    c.set(4, 28, pave[0])
    c.set(27, 28, pave[0])
    c.hline(4, 27, 29, pave[0])
    c.hline(5, 13, 29, ink[0])
    c.hline(18, 26, 29, ink[0])
    c.hline(6, 12, 30, pave[0])
    c.hline(19, 25, 30, pave[0])

    # Left heavy loop of leather (x=4..14, y=17..28) with 3/4 strap depth & pass-through loop hole
    c.vline(4, 17, 26, cha[0])
    c.vline(5, 17, 18, cha[2])
    c.vline(5, 19, 22, cha[6])
    c.vline(5, 23, 26, cha[5])
    c.vline(6, 17, 18, cha[1])
    c.vline(6, 19, 23, cha[5])
    c.vline(6, 24, 26, cha[4])
    # 3/4 receding inner strap depth wall
    c.vline(7, 18, 19, cha[1])
    c.vline(7, 20, 22, cha[3])
    c.vline(7, 23, 25, cha[2])
    c.vline(8, 19, 24, cha[0])
    # Top & bottom outline around open pass-through hole (x=9..10, y=21..24 stays transparent)
    c.hline(9, 10, 20, cha[0])
    c.hline(9, 10, 25, cha[0])
    # Inner ascending strap leg of left loop
    c.vline(11, 19, 24, cha[0])
    c.vline(12, 18, 19, cha[1])
    c.vline(12, 20, 23, cha[4])
    c.vline(12, 24, 26, cha[3])
    c.vline(13, 18, 19, cha[1])
    c.vline(13, 20, 22, cha[3])
    c.vline(13, 23, 26, cha[2])
    c.vline(14, 19, 26, cha[0])
    # Curved weight-bearing leather base of left loop
    c.set(8, 25, cha[3])
    c.set(11, 25, cha[3])
    c.hline(7, 10, 26, cha[4])
    c.hline(11, 12, 26, cha[3])
    c.set(5, 27, cha[0])
    c.hline(6, 8, 27, cha[4])
    c.hline(9, 11, 27, cha[3])
    c.set(12, 27, cha[2])
    c.set(13, 27, cha[0])
    c.hline(6, 12, 28, cha[0])
    c.set(5, 21, cha[7])
    c.set(6, 26, cha[6])

    # Right heavy loop of leather (x=17..27, y=17..28) in matching 3/4 perspective
    c.vline(17, 19, 26, cha[0])
    c.vline(18, 18, 19, cha[1])
    c.vline(18, 20, 23, cha[5])
    c.vline(18, 24, 26, cha[4])
    # 3/4 receding inner strap depth wall
    c.vline(19, 18, 19, cha[1])
    c.vline(19, 20, 22, cha[3])
    c.vline(19, 23, 25, cha[2])
    c.vline(20, 19, 24, cha[0])
    # Open pass-through loop hole (x=21..22, y=21..24 stays transparent)
    c.hline(21, 22, 20, cha[0])
    c.hline(21, 22, 25, cha[0])
    # Outer descending right strap leg
    c.vline(23, 19, 24, cha[0])
    c.vline(24, 17, 19, cha[1])
    c.vline(24, 20, 23, cha[4])
    c.vline(24, 24, 26, cha[3])
    c.vline(25, 17, 19, cha[1])
    c.vline(25, 20, 22, cha[3])
    c.vline(25, 23, 26, cha[2])
    c.vline(26, 17, 26, cha[1])
    c.vline(26, 21, 24, cha[2])
    c.vline(27, 17, 26, cha[0])
    # Curved weight-bearing leather base of right loop
    c.set(20, 25, cha[2])
    c.set(23, 25, cha[3])
    c.set(19, 26, cha[4])
    c.hline(20, 23, 26, cha[3])
    c.set(18, 27, cha[0])
    c.hline(19, 21, 27, cha[3])
    c.hline(22, 24, 27, cha[2])
    c.set(25, 27, cha[1])
    c.set(26, 27, cha[0])
    c.hline(19, 25, 28, cha[0])
    c.set(18, 21, cha[6])

    # Thick four-hole bronze coat button seat (x=2..29, y=2..18)
    cx, cy_top, cy_bot, rx, ry = 15.5, 7.5, 12.7, 13.8, 5.6
    top_bounds: dict[int, tuple[int, int]] = {}
    bot_bounds: dict[int, int] = {}
    for x in range(2, 30):
        nx = (x - cx) / rx
        if abs(nx) <= 1.0:
            dy = ry * math.sqrt(1.0 - nx * nx)
            y0 = int(math.ceil(cy_top - dy))
            y1_top = int(math.floor(cy_top + dy))
            y1_bot = int(math.floor(cy_bot + dy))
            top_bounds[x] = (y0, y1_top)
            bot_bounds[x] = y1_bot

    # Cylindrical thick bronze side wall (below top ellipse down to y1_bot)
    for x in range(2, 30):
        _, y1_top = top_bounds[x]
        y1_bot = bot_bounds[x]
        for y in range(y1_top + 1, y1_bot + 1):
            is_side_outline = (
                x == 2
                or x == 29
                or y == y1_bot
                or (x - 1 in bot_bounds and y > bot_bounds[x - 1])
                or (x + 1 in bot_bounds and y > bot_bounds[x + 1])
            )
            if is_side_outline:
                c.set(x, y, yellow[0])
                continue

            # Cylindrical metallic shading with subtle turned horizontal groove
            is_groove = y == y1_bot - 2
            if x <= 5:
                col = yellow[2] if is_groove else yellow[3]
            elif x <= 11:
                col = yellow[3] if is_groove else yellow[4]
                if x in (8, 9) and y == y1_top + 1:
                    col = yellow[5]
            elif x <= 17:
                col = yellow[2] if is_groove else yellow[3]
            elif x <= 22:
                col = yellow[1] if is_groove else yellow[2]
            elif x in (25, 26) and not is_groove:
                col = yellow[2]
            else:
                col = yellow[1]
            c.set(x, y, col)

    # 3/4 top face of the bronze coat button: raised rim + recessed inner dish
    for x, (y0, y1_top) in top_bounds.items():
        for y in range(y0, y1_top + 1):
            is_outer_back = (
                x == 2
                or x == 29
                or y == y0
                or (x - 1 in top_bounds and y < top_bounds[x - 1][0])
                or (x + 1 in top_bounds and y < top_bounds[x + 1][0])
            )
            is_front_lip = (
                y == y1_top
                or (x - 1 in top_bounds and y > top_bounds[x - 1][1])
                or (x + 1 in top_bounds and y > top_bounds[x + 1][1])
            )

            if is_outer_back:
                c.set(x, y, yellow[0])
                continue
            if is_front_lip:
                # Gleaming front rim bevel connecting top face to bronze side wall
                if x <= 5:
                    col = yellow[3]
                elif x <= 14:
                    col = yellow[5] if 7 <= x <= 11 else yellow[4]
                elif x <= 21:
                    col = yellow[3]
                else:
                    col = yellow[2]
                c.set(x, y, col)
                continue

            nx = (x - cx) / rx
            ny = (y - cy_top) / ry
            d = math.sqrt(nx * nx + ny * ny)
            light = -0.65 * nx - 0.75 * ny

            if d >= 0.73:
                # Raised outer torus rim
                if light > 0.48:
                    col = yellow[5]
                elif light > 0.12:
                    col = yellow[4]
                elif light > -0.22:
                    col = yellow[3]
                elif light > -0.52:
                    col = yellow[2]
                else:
                    col = yellow[1]
                c.set(x, y, col)
            elif d >= 0.64:
                # Inner bevel step dropping into recessed button dish
                if nx * 0.55 + ny * 0.85 < -0.05:
                    col = yellow[0] if (nx * 0.55 + ny * 0.85 < -0.32) else yellow[1]
                else:
                    col = yellow[4] if (nx * 0.55 + ny * 0.85 > 0.28) else yellow[3]
                c.set(x, y, col)
            else:
                # Flat recessed bronze dish floor
                if nx * 0.5 + ny * 0.8 < -0.18:
                    col = yellow[2]
                elif nx * 0.5 + ny * 0.8 > 0.25:
                    col = yellow[3]
                else:
                    col = yellow[3] if (x + y) % 5 != 0 else yellow[2]
                c.set(x, y, col)

    # Four distinct buttonholes (2x2) in the recessed dish showing threaded leather inside
    for hx in (10, 19):
        for hy in (5, 9):
            c.set(hx, hy, yellow[0])
            c.set(hx + 1, hy, cha[0])
            c.set(hx + 2, hy, yellow[0])

            c.set(hx, hy + 1, cha[0])
            c.set(hx + 1, hy + 1, cha[2])
            c.set(hx + 2, hy + 1, yellow[0])

            # Bronze hole lip highlight catching top-left light on bottom-right edge
            c.set(hx + 1, hy + 2, yellow[4])
            c.set(hx + 2, hy + 2, yellow[4])

    return c.img


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-guard-bootlocker-seat", (48, 32), draw_guard_bootlocker_seat()),
        ("fa-tunnel-porter-yoke", (48, 32), draw_tunnel_porter_yoke()),
        ("fa-giant-button-stool", (32, 32), draw_giant_button_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()