import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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
    name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for cols in PAL.values() for (r, g, b, _) in cols
}


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.pix = self.img.load()

    def px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_racing_shell() -> Image.Image:
    c = PixelCanvas(48, 16)
    fw = PAL["floorwood"]
    org = PAL["orange"]
    kuro = PAL["kuro"]
    red = PAL["red"]
    soil = PAL["soil"]
    shd = PAL["asphalt"]

    # Soft opaque contact shadows beneath the two support blocks
    for bx in (10, 32):
        c.hline(bx, bx + 6, 15, shd[0])
        c.px(bx - 1, 14, shd[1])
        c.px(bx, 15, shd[1])
        c.px(bx + 6, 14, shd[0])
        c.px(bx + 7, 14, shd[1])
        c.px(bx + 6, 15, shd[1])

    # Two low 3/4 support blocks cradling the hull
    for bx, outer_left in ((10, True), (32, False)):
        # Top plane of block
        c.rect(bx, 10, bx + 5, 11, soil[4])
        c.vline(bx, 10, 14, soil[0])
        c.vline(bx + 5, 10, 14, soil[0])
        c.hline(bx, bx + 5, 14, soil[0])
        if outer_left:
            c.px(bx, 9, soil[0])
            c.px(bx + 1, 9, soil[5])
            c.px(bx + 1, 10, soil[5])
        else:
            c.px(bx + 4, 9, soil[4])
            c.px(bx + 5, 9, soil[0])
            c.px(bx + 1, 10, soil[5])
        # Front face & shaded right edge of block
        c.hline(bx + 1, bx + 3, 11, soil[4])
        c.px(bx + 4, 11, soil[3])
        c.rect(bx + 1, 12, bx + 2, 13, soil[3])
        c.vline(bx + 3, 12, 13, soil[2])
        c.vline(bx + 4, 12, 13, soil[1])

    # Slender varnished racing boat hull & crowned top deck (x = 1..46)
    for x in range(1, 47):
        d = min(x - 1, 46 - x)
        if d == 0:
            c.px(x, 5, fw[0])
            continue
        elif d == 1:
            y_top, y_gun, y_bot = 4, 5, 6
        elif d <= 3:
            y_top, y_gun, y_bot = 4, 5, 7
        elif d <= 6:
            y_top, y_gun, y_bot = 4, 6, 8
        elif d <= 10:
            y_top, y_gun, y_bot = 3, 6, 9
        elif d <= 14:
            y_top, y_gun, y_bot = 3, 7, 10
        elif d <= 17:
            y_top, y_gun, y_bot = 2, 7, 10
        else:
            y_top, y_gun, y_bot = 2, 8, 11

        is_right = x > 28
        # Far deck sheer outline and bottom keel outline
        c.px(x, y_top, fw[0])
        c.px(x, y_bot, fw[0])

        # Visible 3/4 top deck plane (crowned varnished wood with centerline stringer)
        for y in range(y_top + 1, y_gun + 1):
            rel = y - (y_top + 1)
            deck_h = y_gun - y_top
            if rel == 0:
                if 5 <= x <= 14:
                    col = org[5]
                elif 33 <= x <= 38:
                    col = org[5] if x <= 35 else fw[5]
                else:
                    col = fw[5] if not is_right else fw[4]
            elif deck_h >= 3 and rel == deck_h // 2:
                # Subtle centerline deck stringer seam
                col = fw[3] if not is_right else fw[2]
            elif y == y_gun:
                # Lit near gunwale chine separating top plane from front hull
                col = fw[5] if x < 24 else fw[4]
            else:
                col = fw[4] if not is_right else fw[3]
            c.px(x, y, col)

        # Front curved hull side face
        for y in range(y_gun + 1, y_bot):
            if y == y_gun + 1 and y_bot - y_gun >= 3:
                col = fw[3] if x < 26 else fw[2]
            else:
                col = fw[2] if x < 20 else fw[1]
            c.px(x, y, col)

    # Single black cockpit framed by the pointed varnished ends (x = 15..32)
    c.px(15, 5, kuro[0])
    c.px(32, 5, kuro[0])

    c.px(16, 4, kuro[0])
    c.px(16, 5, kuro[4])
    c.px(16, 6, kuro[0])

    c.px(31, 4, kuro[0])
    c.px(31, 5, kuro[2])
    c.px(31, 6, kuro[0])

    c.px(17, 3, kuro[0])
    c.px(17, 4, kuro[3])
    c.px(17, 5, kuro[1])
    c.px(17, 6, kuro[4])
    c.px(17, 7, kuro[0])

    c.px(30, 3, kuro[0])
    c.px(30, 4, kuro[2])
    c.px(30, 5, kuro[1])
    c.px(30, 6, kuro[3])
    c.px(30, 7, kuro[0])

    for x in range(18, 30):
        c.px(x, 2, kuro[0])
        c.px(x, 3, kuro[2] if x < 24 else kuro[1])
        c.px(x, 4, kuro[0])
        c.px(x, 5, kuro[1])
        c.px(x, 6, kuro[1])
        c.px(x, 7, kuro[4] if x < 25 else kuro[3])
        c.px(x, 8, kuro[0])

    # Foot-stretcher and subtle sliding-seat tracks inside the black cockpit
    c.px(18, 4, kuro[3])
    c.px(19, 5, kuro[3])
    c.px(19, 6, kuro[2])
    for x in (20, 21, 27, 28):
        c.px(x, 4, kuro[2])
        c.px(x, 6, kuro[2])

    # Bright red rower's seat centered in the black cockpit (x = 22..26, y = 3..6)
    c.hline(23, 25, 3, red[0])
    c.px(22, 4, red[0])
    c.px(23, 4, red[5])
    c.px(24, 4, red[5])
    c.px(25, 4, red[4])
    c.px(26, 4, red[0])

    c.px(22, 5, red[1])
    c.px(23, 5, red[4])
    c.px(24, 5, red[4])
    c.px(25, 5, red[3])
    c.px(26, 5, red[0])

    c.px(22, 6, red[0])
    c.px(23, 6, red[3])
    c.px(24, 6, red[2])
    c.px(25, 6, red[1])
    c.px(26, 6, red[0])

    return c.img


def _draw_single_diving_boot(
    c: PixelCanvas,
    cuff_x0: int,
    sole_x0: int,
    ty: int,
) -> None:
    fw = PAL["floorwood"]
    rt = PAL["rooftile"]
    dw = PAL["darkwood"]
    st = PAL["steel"]
    yl = PAL["yellow"]
    sw = PAL["straw"]

    # 1) Heel/midfoot gray lead sole base (11px wide under heel, flaring to 14px toe sole)
    ank_x0 = cuff_x0 + 1  # 11px wide ankle shaft: ank_x0 .. ank_x0 + 10
    for y in range(ty + 12, ty + 17):
        c.hline(ank_x0 - 1, ank_x0 + 11, y, st[2])
        c.px(ank_x0 - 1, y, st[0])
        c.px(ank_x0, y, st[4])
        c.px(ank_x0 + 10, y, st[1])
        c.px(ank_x0 + 11, y, st[0])

    # 2) Front thick gray lead sole (14px wide: sole_x0 .. sole_x0 + 13)
    for i in range(14):
        x = sole_x0 + i
        dx = min(i, 13 - i)
        if dx == 0:
            y_top, y_bot = ty + 16, ty + 20
        elif dx == 1:
            y_top, y_bot = ty + 15, ty + 21
        elif dx <= 3:
            y_top, y_bot = ty + 14, ty + 22
        else:
            y_top, y_bot = ty + 14, ty + 23

        c.px(x, y_top, st[0])
        c.px(x, y_bot, st[0])
        if dx == 0:
            c.vline(x, y_top + 1, y_bot - 1, st[0])
            continue

        # Projecting top welt rim of the lead sole
        welt_col = st[5] if i <= 4 else (st[4] if i <= 9 else st[3])
        for y in range(y_top + 1, y_bot - 2):
            c.px(x, y, welt_col)

        # Thick 2-3px front vertical lead face with lug notches
        bevel_col = st[5] if i <= 4 else (st[4] if i <= 8 else st[3])
        face_top = st[4] if i <= 4 else (st[3] if i <= 9 else st[2])
        face_bot = st[3] if i <= 3 else (st[2] if i <= 8 else st[1])
        if i in (3, 7, 10) and dx >= 2:
            face_top = st[1]
            face_bot = st[1]
        elif i in (4, 8) and dx >= 2:
            face_top = st[4]
        c.px(x, y_bot - 3, bevel_col)
        c.px(x, y_bot - 2, face_top)
        c.px(x, y_bot - 1, face_bot)

    # 3) Squat ochre canvas/leather upper shaft (11px wide: ank_x0 .. ank_x0 + 10)
    for y in range(ty + 6, ty + 15):
        for i in range(11):
            x = ank_x0 + i
            if i == 0 or i == 10:
                col = fw[0]
            elif y == ty + 7:
                # Shadow crease right under the rolled wide cuff
                col = fw[2] if i <= 5 else fw[1]
            elif i <= 2:
                col = rt[5] if i == 2 else fw[5]
            elif i <= 5:
                col = fw[4]
            elif i <= 7:
                col = fw[3]
            else:
                col = fw[2] if i == 8 else fw[1]
            c.px(x, y, col)

    # Front lace gusset detail on the squat ochre instep
    for ly in (ty + 8, ty + 10):
        c.px(ank_x0 + 3, ly, fw[1])
        c.hline(ank_x0 + 4, ank_x0 + 6, ly, sw[4])
        c.px(ank_x0 + 7, ly, fw[1])

    # 4) Bulbous brass toe cap (12px wide: sole_x0 + 1 .. sole_x0 + 12)
    bx0 = sole_x0 + 1
    for i in range(12):
        x = bx0 + i
        dx = min(i, 11 - i)
        if dx == 0:
            y_top, y_bot = ty + 14, ty + 17
        elif dx == 1:
            y_top, y_bot = ty + 13, ty + 18
        elif dx == 2:
            y_top, y_bot = ty + 12, ty + 19
        else:
            y_top, y_bot = ty + 11, ty + 19

        c.px(x, y_top, yl[0])
        c.px(x, y_bot, yl[0])
        if dx == 0:
            c.vline(x, y_top + 1, y_bot - 1, yl[0])
            continue

        for y in range(y_top + 1, y_bot):
            rel_y = y - y_top
            # Top plane of bulbous brass dome vs curved front vertical face
            if rel_y <= 4:
                if 2 <= i <= 4 and 2 <= rel_y <= 3:
                    col = yl[5]
                elif 1 <= i <= 6 and rel_y <= 4:
                    col = yl[4]
                elif i <= 8:
                    col = yl[3]
                else:
                    col = yl[2]
            else:
                if i <= 3:
                    col = yl[3]
                elif i <= 7:
                    col = yl[2] if rel_y == 5 else yl[1]
                else:
                    col = yl[1]
            c.px(x, y, col)

    # Brass flange rivets along back arch of toe cap + subtle bounce highlight
    for rx, ry in ((bx0 + 3, ty + 12), (bx0 + 6, ty + 12), (bx0 + 9, ty + 13)):
        c.px(rx, ry, yl[5])
    c.hline(bx0 + 4, bx0 + 6, ty + 17, yl[3])

    # 5) Wide open ochre cuff (13px wide: cuff_x0 .. cuff_x0 + 12, y = ty .. ty + 6)
    c.hline(cuff_x0 + 2, cuff_x0 + 10, ty, fw[0])

    # Back rim of cuff
    c.px(cuff_x0 + 1, ty + 1, fw[0])
    c.hline(cuff_x0 + 2, cuff_x0 + 7, ty + 1, rt[5])
    c.hline(cuff_x0 + 8, cuff_x0 + 10, ty + 1, fw[4])
    c.px(cuff_x0 + 11, ty + 1, fw[0])

    # Wide open dark interior tunnel (9px wide x 3px tall inside 13px flared collar)
    for dy in (2, 3, 4):
        y = ty + dy
        c.px(cuff_x0, y, fw[0])
        c.px(cuff_x0 + 1, y, rt[5] if dy <= 3 else fw[5])
        for ix in range(2, 11):
            if dy == 2 or ix <= 5:
                icol = dw[0]
            elif ix <= 7:
                icol = dw[1]
            else:
                icol = dw[2] if dy == 3 else fw[1]
            c.px(cuff_x0 + ix, y, icol)
        c.px(cuff_x0 + 11, y, fw[3] if dy == 2 else fw[2])
        c.px(cuff_x0 + 12, y, fw[0])

    # Near lip of wide open cuff (top edge + thick rolled front collar)
    c.px(cuff_x0 + 1, ty + 5, fw[0])
    c.hline(cuff_x0 + 2, cuff_x0 + 6, ty + 5, rt[5])
    c.hline(cuff_x0 + 7, cuff_x0 + 9, ty + 5, fw[4])
    c.px(cuff_x0 + 10, ty + 5, fw[3])
    c.px(cuff_x0 + 11, ty + 5, fw[0])

    c.px(cuff_x0 + 1, ty + 6, fw[0])
    c.hline(cuff_x0 + 2, cuff_x0 + 5, ty + 6, fw[4])
    c.hline(cuff_x0 + 6, cuff_x0 + 8, ty + 6, fw[3])
    c.hline(cuff_x0 + 9, cuff_x0 + 10, ty + 6, fw[2])
    c.px(cuff_x0 + 11, ty + 6, fw[0])


def draw_diving_boots() -> Image.Image:
    c = PixelCanvas(32, 32)
    shd = PAL["asphalt"]

    # Ground contact shadows beneath both heavy lead soles
    c.rect(3, 27, 14, 28, shd[0])
    c.hline(5, 12, 29, shd[0])
    c.px(2, 27, shd[1])
    c.px(4, 29, shd[1])
    c.px(13, 29, shd[1])
    c.vline(15, 22, 28, shd[0])
    c.vline(16, 22, 28, shd[1])

    c.rect(18, 28, 29, 29, shd[0])
    c.hline(20, 28, 30, shd[0])
    c.px(19, 30, shd[1])
    c.px(29, 30, shd[1])
    c.vline(30, 25, 29, shd[1])

    # Left diving shoe (cuff x=3..15, sole x=1..14, top y=5)
    _draw_single_diving_boot(c, cuff_x0=3, sole_x0=1, ty=5)
    # Right diving shoe (cuff x=16..28, sole x=17..30, top y=6)
    _draw_single_diving_boot(c, cuff_x0=16, sole_x0=17, ty=6)

    return c.img


def draw_ship_lantern_pair() -> Image.Image:
    c = PixelCanvas(32, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    kuro = PAL["kuro"]
    red = PAL["red"]
    aka = PAL["aka"]
    grn = PAL["green"]
    mid = PAL["midori"]
    yl = PAL["yellow"]
    shd = PAL["asphalt"]

    # 1) Soft opaque contact shadow under the teak board
    c.hline(3, 29, 29, shd[0])
    c.hline(5, 28, 30, shd[1])
    c.px(2, 28, shd[1])
    c.px(3, 30, shd[1])
    c.px(29, 30, shd[1])
    c.vline(30, 26, 29, shd[0])
    c.px(30, 30, shd[1])

    # 2) Teak mounting board in 3/4 top-down perspective (x = 2..29, y = 19..28)
    c.hline(4, 27, 19, wood[0])
    c.px(3, 20, wood[0])
    c.px(28, 20, wood[0])
    c.hline(4, 15, 20, wood[6])
    c.hline(16, 27, 20, wood[5])

    for y in range(21, 25):
        c.px(2, y, wood[0])
        c.px(29, y, wood[0])
        for x in range(3, 29):
            if x >= 24 and y <= 23:
                # Cast shadow from right lantern onto teak top surface
                col = wood[2] if x <= 26 else wood[3]
            elif (x + y * 3) % 7 == 0:
                col = wood[4]
            elif x <= 14:
                col = wood[6] if y <= 22 else wood[5]
            else:
                col = wood[5] if y <= 22 else wood[4]
            c.px(x, y, col)

    # Brass corner mounting screws on teak board top face
    for sx, sy in ((4, 21), (4, 24), (27, 21), (27, 24)):
        c.px(sx, sy, yl[4])

    # Beveled front-top edge and thick front face of teak board
    c.px(2, 25, wood[0])
    c.hline(3, 14, 25, cedar[5])
    c.hline(15, 22, 25, wood[6])
    c.hline(23, 28, 25, wood[5])
    c.px(29, 25, wood[0])

    for y in (26, 27):
        c.px(2, y, wood[0])
        c.px(29, y, wood[0])
        for x in range(3, 29):
            if y == 26:
                col = wood[4] if x <= 15 else (wood[3] if x <= 24 else wood[2])
                if x in (8, 9, 19, 20, 21):
                    col = wood[2]
            else:
                col = wood[3] if x <= 13 else (wood[2] if x <= 23 else wood[1])
            c.px(x, y, col)

    c.hline(3, 28, 28, wood[0])

    # 3) Back-to-back central seam plates between the two lanterns (x = 15..16)
    c.vline(15, 7, 20, kuro[0])
    c.vline(16, 7, 20, kuro[0])
    c.vline(15, 8, 11, kuro[1])

    # Wedge profile lookup indexed by dx = 0 (inner flat back) .. 10 (outer wedge tip)
    y_back_lut = [5, 5, 6, 6, 6, 7, 7, 7, 8, 8, 9]
    y_brow_lut = [10, 11, 11, 12, 12, 12, 12, 11, 11, 10, 9]

    # 4) Left Wedge Lantern (Port = Curved RED lens, x = 4..14) & Right Wedge Lantern (Starboard = Curved GREEN lens, x = 17..27)
    for side in ("left", "right"):
        for dx in range(11):
            x = (14 - dx) if side == "left" else (17 + dx)
            ybk = y_back_lut[dx]
            ybr = y_brow_lut[dx]
            ybs = ybr + 10

            # Separate black wedge cap top plane (ybk .. ybr)
            c.px(x, ybk, kuro[0])
            c.px(x, ybr, kuro[0])
            for y in range(ybk + 1, ybr):
                if dx == 0 or dx == 10:
                    col = kuro[0] if side == "right" and dx == 10 else kuro[1]
                elif side == "left":
                    if y == ybr - 1:
                        col = kuro[5] if dx >= 4 else kuro[4]
                    elif dx >= 5:
                        col = kuro[4]
                    else:
                        col = kuro[3]
                else:
                    if y == ybr - 1:
                        col = kuro[4] if dx <= 5 else kuro[2]
                    elif dx <= 4:
                        col = kuro[3]
                    elif dx <= 7:
                        col = kuro[2]
                    else:
                        col = kuro[1]
                c.px(x, y, col)

            # Housing posts at inner back corner (dx=0) and outer wedge corner (dx=9..10)
            if dx == 0 or dx >= 9:
                for y in range(ybr + 1, ybs):
                    if dx == 10:
                        col = kuro[0]
                    elif side == "left" and dx == 9:
                        col = kuro[3] if y < ybs - 2 else kuro[2]
                    elif side == "right" and dx == 0:
                        col = kuro[3] if y < ybs - 2 else kuro[2]
                    else:
                        col = kuro[1]
                    c.px(x, y, col)
                c.px(x, ybs, kuro[0])
                continue

            # Curved Red (left) or Green (right) Fresnel glass lens (8 rows: ybr+1 .. ybs-2)
            for row in range(8):
                y = ybr + 1 + row
                if side == "left":
                    if row == 0 or row == 7 or dx in (1, 8):
                        col = red[0] if (row == 7 or dx == 1) else red[1]
                    elif row in (2, 3) and dx in (5, 6):
                        col = aka[7] if (row == 2 and dx == 6) else red[5]
                    elif row in (2, 4):
                        col = red[5] if dx >= 5 else (red[4] if dx >= 3 else red[3])
                    elif row in (1, 3, 5):
                        col = red[4] if dx >= 5 else (red[3] if dx >= 3 else red[2])
                    else:
                        col = red[2] if dx >= 4 else red[1]
                else:
                    if row == 0 or row == 7 or dx in (1, 8):
                        col = grn[0] if (row == 7 or dx == 8) else grn[1]
                    elif row in (2, 3) and dx in (2, 3):
                        col = mid[7] if (row == 2 and dx == 2) else grn[5]
                    elif row in (2, 4):
                        col = grn[5] if dx <= 3 else (grn[4] if dx <= 5 else grn[3])
                    elif row in (1, 3, 5):
                        col = grn[4] if dx <= 3 else (grn[3] if dx <= 5 else grn[2])
                    else:
                        col = grn[2] if dx <= 4 else grn[1]
                c.px(x, y, col)

            # Curved dark metal base skirt bolting lantern to teak board (ybs-1 .. ybs)
            if side == "left":
                skirt_col = kuro[4] if dx >= 5 else kuro[3]
            else:
                skirt_col = kuro[3] if dx <= 4 else kuro[1]
            c.px(x, ybs - 1, skirt_col)
            c.px(x, ybs, kuro[0])

    # Tiny brass side-latch accents on outer wedge posts
    c.px(5, 14, yl[4])
    c.px(26, 14, yl[3])

    # 5) Two separate tiered black ventilator chimney hoods atop each wedge cap
    for tx in (9, 18):
        # Finial ring at very top
        c.px(tx + 2, 2, kuro[0])
        c.px(tx + 1, 3, kuro[0])
        c.px(tx + 2, 3, kuro[4])
        c.px(tx + 3, 3, kuro[0])
        # Tiered round black vent hood
        c.px(tx, 4, kuro[0])
        c.px(tx + 1, 4, kuro[5])
        c.px(tx + 2, 4, kuro[4])
        c.px(tx + 3, 4, kuro[2])
        c.px(tx + 4, 4, kuro[0])

        c.px(tx, 5, kuro[0])
        c.px(tx + 1, 5, kuro[4])
        c.px(tx + 2, 5, kuro[3])
        c.px(tx + 3, 5, kuro[1])
        c.px(tx + 4, 5, kuro[0])

        c.hline(tx + 1, tx + 3, 6, kuro[0])
        c.px(tx + 4, 6, kuro[1])

    return c.img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Output directory path required in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-racing-shell", (48, 16), draw_racing_shell()),
        ("fa-harbor-diving-boots", (32, 32), draw_diving_boots()),
        ("fa-harbor-ship-lantern-pair", (32, 32), draw_ship_lantern_pair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()