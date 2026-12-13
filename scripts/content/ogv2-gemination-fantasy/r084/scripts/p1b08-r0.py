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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL: dict[str, list[tuple[int, int, int]]] = {
    name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    rgb for cols in PAL.values() for rgb in cols
}


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def set_px(self, x: int, y: int, rgb: tuple[int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (rgb[0], rgb[1], rgb[2], 255)

    def hline(self, x1: int, x2: int, y: int, rgb: tuple[int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set_px(x, y, rgb)

    def vline(self, x: int, y1: int, y2: int, rgb: tuple[int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set_px(x, y, rgb)

    def rect(self, x1: int, y1: int, x2: int, y2: int, rgb: tuple[int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, rgb)

    def line(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, rgb)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, rgb: tuple[int, int, int]
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.set_px(x, y, rgb)

    def fill_poly(
        self, pts: list[tuple[int, int]], rgb: tuple[int, int, int]
    ) -> None:
        mask = Image.new("1", (self.w, self.h), 0)
        draw = ImageDraw.Draw(mask)
        draw.polygon(pts, fill=1, outline=1)
        mpx = mask.load()
        for y in range(self.h):
            for x in range(self.w):
                if mpx[x, y]:
                    self.set_px(x, y, rgb)


def validate_sprite(
    img: Image.Image, expected_size: tuple[int, int], sprite_id: str
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_skiff_rocking_toy() -> Image.Image:
    """48x32: Red wooden skiff with single saddle seat, blue lower hull, and two broad crescent rockers."""
    c = PixelCanvas(48, 32)
    red = PAL["red"]
    blue = PAL["blue"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fwood = PAL["floorwood"]
    yellow = PAL["yellow"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow under front & back crescent rockers
    for x in range(7, 41):
        u = (x - 23.5) / 17.5
        yc = int(round(28.5 - 4.0 * (u * u)))
        c.hline(x, x, yc, pave[0])
        if abs(u) < 0.88:
            c.set_px(x, min(30, yc + 1), pave[0])
        if abs(u) < 0.72:
            c.set_px(x, yc, asph[0])
            c.set_px(x, min(30, yc + 1), pave[0])
    c.hline(14, 33, 29, asph[0])
    c.hline(16, 31, 30, pave[0])

    # 2. Back broad crescent rocker (shifted higher by 5px in 3/4 view, visible at both ends & under belly)
    for x in range(3, 45):
        ub = (x - 23.5) / 20.5
        y_bot = int(round(23.4 - 8.2 * (ub * ub)))
        thick = 4 if abs(ub) < 0.75 else 3
        y_top = y_bot - thick
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x in (3, 44):
                col = wood[0]
            elif y == y_top + 1:
                col = cedar[3] if x < 24 else wood[4]
            else:
                col = wood[3] if x < 26 else wood[2]
            c.set_px(x, y, col)
    # Rounded scroll tips on back crescent rocker
    for tx, shade_hi in ((3, cedar[4]), (44, wood[4])):
        c.rect(tx, 12, tx + (1 if tx == 3 else -1), 14, wood[0])
        c.set_px(tx + (1 if tx == 3 else 0), 13, shade_hi)

    # Transverse wooden cross-stretchers joining back rocker to front rocker
    for bx_start, fx_start in ((10, 9), (36, 37)):
        pts = [
            (bx_start, 18),
            (bx_start + 2, 18),
            (fx_start + 2, 24),
            (fx_start, 24),
        ]
        c.fill_poly(pts, wood[3])
        c.line(bx_start, 18, fx_start, 24, wood[0])
        c.line(bx_start + 2, 18, fx_start + 2, 24, wood[0])
        c.line(bx_start + 1, 18, fx_start + 1, 23, cedar[3])

    # 3. Skiff geometry curves (x in 4..43, pointed double-ended skiff)
    y_back_map: dict[int, int] = {}
    y_front_map: dict[int, int] = {}
    y_keel_map: dict[int, int] = {}

    for x in range(4, 44):
        u = (x - 23.5) / 19.5
        yb = int(round(3.0 + 6.0 * (u * u)))
        yf = int(round(12.2 - 3.2 * (u * u)))
        if x <= 10:
            yk = int(round(9.0 + (x - 4) * (10.0 / 6.0)))
        elif x >= 37:
            yk = int(round(9.0 + (43 - x) * (10.0 / 6.0)))
        else:
            vm = (x - 23.5) / 13.5
            yk = int(round(22.0 - 3.0 * (vm * vm)))
        yk = max(yk, yf)
        y_back_map[x] = yb
        y_front_map[x] = yf
        y_keel_map[x] = yk

    # 3a. Top plane of red wooden skiff (gunwales, bow/stern pointed deck caps, planked interior)
    for x in range(4, 44):
        yb = y_back_map[x]
        yf = y_front_map[x]
        for y in range(yb, yf + 1):
            # Pointed bow & stern deck caps (x <= 12 or x >= 35)
            if x <= 12 or x >= 35:
                if y == yb or x in (4, 43):
                    col = red[0]
                elif y == yb + 1:
                    col = red[5] if x <= 12 else red[4]
                elif y == yf:
                    col = red[2] if x <= 12 else red[1]
                else:
                    col = red[4] if x <= 12 else red[3]
                if x in (12, 35) and yb < y < yf:
                    col = red[0]
                c.set_px(x, y, col)
            else:
                # Back gunwale rim (2px) & interior cockpit planks
                if y == yb:
                    col = red[0]
                elif y == yb + 1:
                    col = red[4] if x < 28 else red[3]
                elif y == yb + 2:
                    col = red[0]
                elif y == yf:
                    col = red[5] if x < 26 else red[4]
                else:
                    # Deep interior of skiff: dark shaded red-brown hull planks + ribs
                    is_rib = (x - 13) % 4 == 0
                    if y >= yf - 2:
                        col = wood[1] if is_rib else red[1]
                    else:
                        col = red[1] if is_rib else red[2]
                c.set_px(x, y, col)

    # 3b. Exterior front face of skiff: upper red sheer strake + lower blue hull
    for x in range(4, 44):
        yf = y_front_map[x]
        yk = y_keel_map[x]
        u = (x - 23.5) / 19.5
        y_split = yf + 3 if (x <= 7 or x >= 40) else yf + 4

        for y in range(yf, yk + 1):
            if y <= y_split or x in (4, 5, 42, 43):
                # Red wooden upper skiff strake
                if x in (4, 43) or (y == yk and x in (5, 42)):
                    col = red[0]
                elif y == yf:
                    if x < 18:
                        col = red[5]
                    elif x < 33:
                        col = red[4]
                    else:
                        col = red[3]
                elif y == yf + 1:
                    col = red[4] if x < 26 else red[3]
                elif y == y_split:
                    col = red[0]
                else:
                    col = red[3] if x < 22 else (red[2] if x < 35 else red[1])
                c.set_px(x, y, col)
            else:
                # Blue lower hull
                is_stem_edge = (x <= 10 and y >= yk - 1) or (x >= 37 and y >= yk - 1)
                if y == yk or is_stem_edge or x in (6, 41):
                    col = blue[0]
                elif y == y_split + 1:
                    if x < 16:
                        col = blue[5] if x in (10, 11, 12, 13) else blue[4]
                    elif x < 30:
                        col = blue[4]
                    else:
                        col = blue[3]
                elif y == y_split + 3:
                    # Subtle lapstrake plank seam on blue hull
                    col = blue[2] if x < 26 else blue[1]
                elif y >= yk - 1:
                    col = blue[1]
                else:
                    if x < 19:
                        col = blue[4]
                    elif x < 32:
                        col = blue[3]
                    else:
                        col = blue[2]
                c.set_px(x, y, col)

    # 4. Single sculpted wooden saddle seat centered between the pointed ends (x=18..28)
    # Seat skirt & base resting across gunwales
    for x in range(18, 29):
        if x in (18, 19, 20):
            # Raised saddle pommel (front-left horn)
            yt, yb = (5 if x in (19, 20) else 6), 11
        elif x in (21, 22, 23, 24):
            # Contoured saddle seat dip
            yt, yb = 6, 12
        else:
            # Raised curved cantle (backrest on right)
            yt = 4 if x in (26, 27) else 5
            yb = 11

        for y in range(yt, yb + 1):
            if y == yt or y == yb or x in (18, 28):
                col = fwood[0]
            elif y == yt + 1:
                if x in (19, 20, 26):
                    col = fwood[5]
                elif x <= 25:
                    col = fwood[4]
                else:
                    col = fwood[3]
            elif y <= yt + 3:
                col = fwood[4] if x < 23 else (fwood[3] if x < 26 else fwood[2])
            else:
                # Saddle side skirt overlapping front gunwale
                col = fwood[2] if x < 24 else fwood[1]
            c.set_px(x, y, col)
    # Small brass saddle rivets & rider hand-grip peg
    c.set_px(20, 10, yellow[4])
    c.set_px(25, 10, yellow[3])
    c.set_px(16, 4, cedar[5])
    c.set_px(16, 5, wood[0])
    c.set_px(16, 11, cedar[5])
    c.set_px(16, 12, wood[0])

    # 5. Wooden cradle riser chocks under the blue hull
    for rx in (13, 31):
        c.rect(rx, 21, rx + 3, 24, wood[0])
        c.rect(rx + 1, 21, rx + 2, 23, cedar[3] if rx < 20 else wood[4])
        c.set_px(rx + 1, 21, cedar[4])

    # 6. Front broad crescent rocker sweeping beneath the blue hull (x=2..45)
    for x in range(2, 46):
        u = (x - 23.5) / 21.5
        y_bot = int(round(28.3 - 8.3 * (u * u)))
        thick = 4 if abs(u) < 0.78 else 3
        y_top = y_bot - thick
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x in (2, 45):
                col = wood[0]
            elif y == y_top + 1:
                # 3/4 top bevel plane of the broad crescent rocker
                if x < 18:
                    col = cedar[5]
                elif x < 33:
                    col = cedar[4]
                else:
                    col = cedar[3]
            elif y == y_top + 2:
                if x < 20:
                    col = cedar[4]
                elif x < 34:
                    col = cedar[3]
                else:
                    col = wood[4]
            else:
                col = wood[4] if x < 22 else (wood[3] if x < 35 else wood[2])
            c.set_px(x, y, col)

    # Sculpted rounded scroll tips at both ends of front crescent rocker
    for tx, inner_x, hi_col, mid_col in (
        (2, 3, cedar[5], cedar[4]),
        (45, 44, cedar[4], cedar[3]),
    ):
        c.rect(min(tx, inner_x), 16, max(tx, inner_x) + (1 if tx == 2 else 0) - (1 if tx == 45 else 0), 19, wood[0])
        c.rect(2, 16, 4, 19, wood[0]) if tx == 2 else c.rect(43, 16, 45, 19, wood[0])
    c.set_px(3, 17, cedar[5])
    c.set_px(3, 18, cedar[4])
    c.set_px(4, 18, cedar[4])
    c.set_px(44, 17, cedar[4])
    c.set_px(44, 18, cedar[3])
    c.set_px(43, 18, cedar[3])

    return c.img


def draw_captains_globe_bar() -> Image.Image:
    """32x48: Open sea-green globe bar on three mahogany legs with 3 amber rum bottles inside."""
    c = PixelCanvas(32, 48)
    teal = PAL["teal"]
    midori = PAL["midori"]
    straw = PAL["straw"]
    cha = PAL["cha"]
    maple = PAL["maple"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor under the tripod stand
    c.fill_ellipse(15.5, 43.2, 10.5, 2.8, pave[0])
    c.fill_ellipse(6.5, 44.8, 3.6, 1.5, pave[0])
    c.fill_ellipse(24.5, 44.8, 3.6, 1.5, pave[0])
    c.fill_ellipse(15.5, 41.2, 3.4, 1.4, pave[0])
    c.fill_ellipse(6.5, 44.5, 2.2, 1.0, asph[0])
    c.fill_ellipse(24.5, 44.5, 2.2, 1.0, asph[0])
    c.fill_ellipse(15.5, 41.2, 2.2, 1.0, asph[0])

    # 2. Third (center-back) mahogany leg (y=33..41)
    for y in range(33, 42):
        wide = y in (35, 36, 37)
        x1, x2 = (14, 17) if wide else (14, 16)
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 41:
                col = cha[0]
            elif y >= 40:
                col = yellow[2]
            elif x == x1 + 1:
                col = cha[3]
            else:
                col = maple[1]
            c.set_px(x, y, col)

    # 3. Lower mahogany circular stretcher ring joining all 3 legs (cy=38.2)
    for y in range(35, 42):
        for x in range(5, 27):
            nx = (x - 15.5) / 9.8
            ny = (y - 38.2) / 2.6
            d = math.sqrt(nx * nx + ny * ny)
            if 0.66 <= d <= 1.05:
                if d >= 0.94 or d <= 0.74:
                    col = cha[0]
                elif y <= 38 and x < 18:
                    col = cha[5]
                elif x < 16:
                    col = cha[4]
                else:
                    col = maple[2] if y >= 39 else cha[3]
                c.set_px(x, y, col)
    # Turned central finial hub on lower stretcher
    c.rect(14, 37, 17, 40, cha[0])
    c.set_px(15, 37, cha[5])
    c.set_px(16, 37, cha[4])
    c.set_px(15, 38, cha[4])
    c.set_px(16, 38, maple[2])
    c.set_px(15, 39, cha[2])
    c.set_px(16, 39, cha[1])

    # 4. Sea-green lower globe bowl (hemisphere below horizon ring, x=6..25, y=22..35)
    for y in range(22, 36):
        for x in range(6, 26):
            nx = (x - 15.5) / 9.8
            ny = (y - 22.5) / 12.2
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                r = math.sqrt(r2)
                if r >= 0.89:
                    col = teal[0]
                else:
                    nz = math.sqrt(max(0.0, 1.0 - r2))
                    dot = -0.58 * nx - 0.45 * ny + 0.68 * nz
                    # Subtle cartography landmasses on the sea-green globe
                    is_land = (
                        (-0.55 <= nx <= -0.10 and 0.25 <= ny <= 0.62)
                        or (0.18 <= nx <= 0.58 and 0.18 <= ny <= 0.52)
                    )
                    is_grid = (abs(nx) < 0.06) or (abs(ny - 0.45) < 0.05)
                    if is_land:
                        col = midori[5] if dot > 0.35 else (straw[2] if dot > 0.05 else midori[2])
                    elif is_grid and dot < 0.45:
                        col = teal[1]
                    else:
                        if dot > 0.56:
                            col = teal[5]
                        elif dot > 0.32:
                            col = teal[4]
                        elif dot > 0.06:
                            col = teal[3]
                        elif dot > -0.22:
                            col = teal[2]
                        else:
                            col = teal[1]
                c.set_px(x, y, col)

    # Brass south-pole cup beneath lower globe bowl
    c.rect(14, 34, 17, 35, yellow[0])
    c.set_px(15, 34, yellow[4])
    c.set_px(16, 34, yellow[2])

    # 5. Back half of mahogany horizon ring & recessed dark lower bowl cavity
    for y in range(16, 28):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.6
            ny = (y - 21.0) / 4.6
            d_outer = nx * nx + ny * ny
            ny_skirt = (y - 22.3) / 4.6
            d_skirt = nx * nx + ny_skirt * ny_skirt

            if d_outer <= 1.0:
                nx_in = (x - 15.5) / 9.2
                ny_in = (y - 20.8) / 3.1
                if nx_in * nx_in + ny_in * ny_in <= 1.0:
                    # Dark mahogany inner bar well
                    if ny_in < -0.65:
                        col = dwood[0]
                    elif x < 16:
                        col = dwood[1]
                    else:
                        col = dwood[2]
                else:
                    # Flat top plane of mahogany horizon ring
                    if d_outer >= 0.87:
                        col = cha[0]
                    elif (x + y) % 5 == 0 and 0.68 < d_outer < 0.84:
                        col = cha[6] if x < 18 else cha[4]
                    elif x < 12 and y <= 22:
                        col = cha[6] if y <= 19 else cha[5]
                    elif x < 21:
                        col = cha[4] if y <= 22 else maple[3]
                    else:
                        col = cha[3] if y <= 21 else cha[2]
                c.set_px(x, y, col)
            elif y >= 21 and d_skirt <= 1.0:
                # Vertical front thickness skirt of the mahogany horizon ring
                if d_skirt >= 0.86:
                    col = cha[0]
                elif x < 15:
                    col = maple[3]
                elif x < 22:
                    col = cha[2]
                else:
                    col = cha[1]
                c.set_px(x, y, col)

    # 6. Raised upper half of the sea-green globe (tilted open at top, x=6..25, y=1..17)
    # Brass top finial knob
    c.rect(14, 1, 17, 2, yellow[0])
    c.set_px(15, 1, yellow[5])
    c.set_px(16, 1, yellow[3])
    c.set_px(15, 2, yellow[4])
    c.set_px(16, 2, yellow[2])

    for x in range(6, 26):
        nx = (x - 15.5) / 9.8
        if abs(nx) > 1.0:
            continue
        # Outer upper dome curve & upward-arching open equatorial rim
        y_dome_top = int(round(12.2 - 10.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        y_arch = int(round(8.2 + 7.2 * (nx * nx)))
        y_cavity_bot = int(round(16.8 - 1.2 * (nx * nx)))

        for y in range(y_dome_top, y_cavity_bot + 1):
            if x in (6, 25) or y == y_dome_top:
                col = teal[0] if y <= y_arch else cha[0]
            elif y < y_arch - 1:
                # Sea-green outer upper dome surface with top-left light & continents
                ny_s = (y - 12.0) / 10.0
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + 0.5 * ny_s * ny_s)))
                dot = -0.60 * nx - 0.50 * ny_s + 0.62 * nz
                is_land = (
                    (-0.52 <= nx <= -0.05 and -0.82 <= ny_s <= -0.45)
                    or (0.20 <= nx <= 0.62 and -0.75 <= ny_s <= -0.42)
                )
                if is_land:
                    col = midori[6] if dot > 0.55 else (midori[4] if dot > 0.25 else straw[2])
                elif abs(nx - 0.05) < 0.06:
                    col = teal[2]
                else:
                    if dot > 0.68:
                        col = teal[5]
                    elif dot > 0.42:
                        col = teal[4]
                    elif dot > 0.15:
                        col = teal[3]
                    else:
                        col = teal[2]
            elif y in (y_arch - 1, y_arch):
                # Arched mahogany equatorial rim of the raised upper half
                if y == y_arch - 1:
                    col = cha[0]
                else:
                    col = cha[6] if x < 14 else (cha[5] if x < 20 else cha[3])
            else:
                # Recessed dark concave interior of the raised lid (high-contrast backdrop for bottles)
                if y == y_arch + 1:
                    col = cha[1]
                elif (x, y) in ((10, 12), (16, 10), (21, 13)):
                    col = cream[2]
                else:
                    col = dwood[1] if x < 16 else dwood[2]
            c.set_px(x, y, col)

    # Brass hinges connecting raised upper lid to back of lower bowl
    for hx in (9, 21):
        c.rect(hx, 16, hx + 1, 17, yellow[0])
        c.set_px(hx, 16, yellow[5])
        c.set_px(hx + 1, 16, yellow[3])
        c.set_px(hx, 17, yellow[3])

    # 7. Three amber rum bottles nested inside the lower bowl
    def draw_rum_bottle(bx: int, top_y: int, bot_y: int, bright_left: bool) -> None:
        # bx is left edge of 5px-wide bottle body (bx..bx+4)
        # Cork stopper (3px wide: bx+1..bx+3)
        c.set_px(bx + 1, top_y, cedar[5] if bright_left else cedar[4])
        c.set_px(bx + 2, top_y, cedar[4] if bright_left else cedar[3])
        c.set_px(bx + 3, top_y, cha[1])
        # Bottle neck (2 rows)
        for ny in (top_y + 1, top_y + 2):
            c.set_px(bx + 1, ny, orange[0])
            c.set_px(bx + 2, ny, yellow[4] if ny == top_y + 1 else orange[4])
            c.set_px(bx + 3, ny, orange[0])
        # Shoulder row
        sy = top_y + 3
        c.set_px(bx, sy, orange[0])
        c.set_px(bx + 1, sy, yellow[5] if bright_left else yellow[4])
        c.set_px(bx + 2, sy, orange[4])
        c.set_px(bx + 3, sy, orange[2])
        c.set_px(bx + 4, sy, orange[0])
        # Bottle body
        label_y1 = top_y + 6
        label_y2 = top_y + 7
        for by in range(top_y + 4, bot_y + 1):
            c.set_px(bx, by, orange[0])
            c.set_px(bx + 4, by, orange[0])
            if label_y1 <= by <= label_y2:
                c.set_px(bx + 1, by, cream[5] if bright_left else cream[4])
                c.set_px(bx + 2, by, cream[4] if bright_left else cream[3])
                c.set_px(bx + 3, by, cream[2])
            else:
                if by == top_y + 4:
                    c.set_px(bx + 1, by, yellow[5] if bright_left else orange[4])
                else:
                    c.set_px(bx + 1, by, orange[4])
                c.set_px(bx + 2, by, orange[3])
                c.set_px(bx + 3, by, orange[1] if by >= bot_y - 1 else orange[2])

    # Center-back bottle first, then left-front and right-front bottles
    draw_rum_bottle(13, 11, 22, True)
    draw_rum_bottle(7, 13, 23, True)
    draw_rum_bottle(19, 13, 23, False)

    # 8. Redraw front inner lip & front arc of mahogany horizon ring so bottles nest inside bowl
    for y in range(22, 28):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.6
            ny = (y - 21.0) / 4.6
            d_outer = nx * nx + ny * ny
            ny_skirt = (y - 22.3) / 4.6
            d_skirt = nx * nx + ny_skirt * ny_skirt
            nx_in = (x - 15.5) / 9.2
            ny_in = (y - 20.8) / 3.1
            d_in = nx_in * nx_in + ny_in * ny_in

            if d_in > 0.96 and (d_outer <= 1.0 or d_skirt <= 1.0):
                if d_outer <= 1.0:
                    if d_in <= 1.15:
                        col = cha[0]
                    elif d_outer >= 0.87:
                        col = cha[0]
                    elif x < 15:
                        col = cha[5]
                    elif x < 21:
                        col = cha[4]
                    else:
                        col = cha[3]
                else:
                    if d_skirt >= 0.86:
                        col = cha[0]
                    elif x < 15:
                        col = maple[3]
                    elif x < 22:
                        col = cha[2]
                    else:
                        col = cha[1]
                c.set_px(x, y, col)

    # 9. Left-front & right-front turned mahogany legs (y=24..44)
    for leg_cx, is_left in ((6.5, True), (24.5, False)):
        for y in range(24, 45):
            # Turned baluster profile
            if y in (24, 25, 26, 27, 32, 33, 34, 37, 38):
                x1, x2 = int(leg_cx - 1.5), int(leg_cx + 1.5)  # 4px wide
            elif y >= 43:
                x1, x2 = int(leg_cx - 0.5), int(leg_cx + 0.5)  # 2px brass caster foot
            else:
                x1, x2 = (5, 7) if is_left else (24, 26)        # 3px shaft

            for x in range(x1, x2 + 1):
                if y >= 43:
                    if y == 44:
                        col = yellow[0]
                    else:
                        col = yellow[4] if (x == x1 and is_left) else yellow[2]
                elif x == x1 or x == x2 or y == 24:
                    col = cha[0]
                elif y in (28, 35):
                    # Turned ring groove
                    col = cha[2] if x == x1 + 1 else cha[1]
                else:
                    if x == x1 + 1:
                        col = cha[6] if (is_left and y in (26, 33)) else (cha[5] if is_left else cha[4])
                    else:
                        col = maple[3] if is_left else cha[2]
                c.set_px(x, y, col)

    return c.img


def draw_sailcloth_trousers() -> Image.Image:
    """32x32: Indigo sailor trousers spread on deck with broad cream waistband & striped bell cuffs."""
    c = PixelCanvas(32, 32)
    navy = PAL["navy"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Grounded contact shadow on the deck beneath spread legs, hips, and bulky bell cuffs
    c.hline(12, 19, 16, pave[0])
    c.hline(13, 18, 17, asph[0])
    for x in range(2, 15):
        c.set_px(x, 28, asph[0])
        c.set_px(x, 29, pave[0])
    c.hline(4, 12, 30, pave[0])
    for x in range(17, 30):
        c.set_px(x, 28, asph[0])
        c.set_px(x, 29, pave[0])
    c.hline(19, 27, 30, pave[0])
    # Slight right-edge drop shadow along right leg & hip
    for y in range(6, 20):
        rx = 24 if y < 10 else int(round(24 + (y - 10) * 0.45))
        c.set_px(min(30, rx + 1), y + 1, pave[0])

    # 2. Broad cream waistband in 3/4 view (open oval top mouth y=2..4 + broad front band y=4..9)
    # 2a. Open elliptical top waist opening showing inner back waistband lining
    for x in range(9, 23):
        u = (x - 15.5) / 6.8
        y_back = 2 if abs(u) < 0.78 else 3
        c.set_px(x, y_back, cream[0])
        c.set_px(x, y_back + 1, blue[1] if x % 3 == 0 else cream[2])
        if abs(u) < 0.80:
            c.set_px(x, y_back + 2, navy[0])

    # 2b. Broad front cream canvas waistband wrapping cylindrically (y=4..9, x=8..23)
    for x in range(8, 24):
        u = (x - 15.5) / 7.8
        dip = 1 if abs(u) < 0.62 else 0
        yt = 4 + dip
        yb = 8 + dip
        for y in range(yt, yb + 1):
            if x in (8, 23) or y == yt or y == yb:
                col = cream[0]
            elif y == yt + 1:
                # Top-lit rolled rim of the broad cream waistband
                col = cream[6] if x < 17 else cream[5]
            elif y == yb - 1:
                # Lower stitched edge of waistband
                col = cream[3] if x < 16 else cream[2]
            else:
                if x < 14:
                    col = cream[5]
                elif x < 19:
                    col = cream[4]
                else:
                    col = cream[3]
            c.set_px(x, y, col)

    # Classic sailor broad-fall brass buttons & belt-tab stitches on cream waistband
    c.set_px(12, 7, yellow[4])
    c.set_px(13, 7, yellow[2])
    c.set_px(18, 7, yellow[4])
    c.set_px(19, 7, yellow[2])
    c.vline(10, 5, 7, cream[2])
    c.vline(21, 5, 7, cream[1])

    # 3. Indigo sailcloth pelvis & two wide flaring bell-bottom legs (y=9..21)
    # 3a. Pelvis / hip block (y=9..15)
    for y in range(9, 16):
        t = (y - 9) / 6.0
        xl = int(round(8.0 - 2.0 * t))
        xr = int(round(23.0 + 2.0 * t))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or (y == 15 and 14 <= x <= 17):
                col = navy[0]
            else:
                # Sailor U-shaped broad-fall front flap seam & hip volume
                is_flap_seam = (
                    (y in (10, 11, 12) and x in (11, 20))
                    or (y == 13 and 12 <= x <= 19)
                )
                is_pocket = (y == 11 and x in (9, 10, 21, 22))
                if is_flap_seam or is_pocket:
                    col = navy[1]
                elif y == 14 and 12 <= x <= 18:
                    col = navy[4]
                elif x < xl + 4:
                    col = navy[5] if y <= 12 else navy[4]
                elif x < 16:
                    col = navy[4] if y <= 13 else navy[3]
                elif x < xr - 3:
                    col = navy[3]
                else:
                    col = navy[2] if x < xr - 1 else navy[1]
            c.set_px(x, y, col)

    # 3b. Left flaring indigo leg (y=15..20) & right flaring indigo leg (y=15..20)
    for y in range(15, 21):
        t = (y - 15) / 5.0
        # Left leg bounds flaring out toward bell cuff
        l_xl = int(round(6.0 - 3.0 * t))
        l_xr = int(round(14.5 - 1.2 * t))
        for x in range(l_xl, l_xr + 1):
            if x in (l_xl, l_xr):
                col = navy[0]
            elif y >= 19:
                # Crease shadow cast by turned-up cuff right below
                col = navy[1] if x > l_xl + 2 else navy[2]
            else:
                # Diagonal cloth fold ridge catching top-left light
                fold_x = int(round(9.5 - 2.2 * t))
                if x == fold_x or x == fold_x - 1:
                    col = navy[5]
                elif x == fold_x + 1:
                    col = navy[2]
                elif x <= l_xl + 3:
                    col = navy[4]
                elif x <= l_xr - 3:
                    col = navy[3]
                else:
                    # 3D right/inner thickness wall of left leg
                    col = navy[1] if x == l_xr - 1 else navy[2]
            c.set_px(x, y, col)

        # Right leg bounds flaring out toward bell cuff
        r_xl = int(round(17.5 + 1.2 * t))
        r_xr = int(round(25.0 + 3.0 * t))
        for x in range(r_xl, r_xr + 1):
            if x in (r_xl, r_xr):
                col = navy[0]
            elif y >= 19:
                col = navy[1]
            else:
                fold_x = int(round(20.5 + 1.8 * t))
                if x == fold_x:
                    col = navy[5]
                elif x == fold_x + 1:
                    col = navy[4]
                elif x == fold_x + 2:
                    col = navy[2]
                elif x <= r_xl + 3:
                    col = navy[4] if x > r_xl + 1 else navy[3]
                elif x <= r_xr - 3:
                    col = navy[3]
                else:
                    # Shaded right outer thickness wall of right leg
                    col = navy[1] if x >= r_xr - 2 else navy[2]
            c.set_px(x, y, col)

    # 4. Two wide bell-shaped turned-up cuffs showing nautical striped lining (y=19..28)
    # Left bell cuff: x flares from 3..13 at y=19..20 out to 1..14 at y=25..27
    for y in range(19, 29):
        t = max(0.0, min(1.0, (y - 19.5) / 6.0))
        xl = int(round(3.0 - 2.0 * t))
        xr = int(round(13.0 + 1.0 * t))
        for x in range(xl, xr + 1):
            # Curved upper fold arch & lower deck-resting hem
            arch_top = 19 if (xl + 2 <= x <= xr - 2) else 20
            if y < arch_top:
                continue
            if y == 28 and (x <= xl + 1 or x >= xr - 1):
                continue

            if x in (xl, xr) or y == arch_top:
                col = cream[0]
            elif y >= 26:
                # 3/4 front face & open lower mouth of the bell cuff resting on the deck
                if y == 26 and xl + 2 <= x <= xr - 2:
                    col = cream[0]
                elif y == 27 and xl + 3 <= x <= xr - 3:
                    # Dark recessed hollow leg opening
                    col = ink[0] if x > xl + 4 else navy[0]
                elif y == 28:
                    col = navy[0]
                else:
                    col = cream[2] if x < 8 else cream[1]
            else:
                # Turned-up bell cuff surface with crisp angled cream & blue ticking stripes
                s = int(round((x - 1) + 0.30 * (y - 24)))
                is_blue_stripe = (s % 3 == 2)
                is_top_lip = (y == arch_top + 1)
                if is_blue_stripe:
                    if x <= 7:
                        col = blue[4] if is_top_lip else blue[3]
                    elif x <= 10:
                        col = blue[2]
                    else:
                        col = blue[1]
                else:
                    if x <= 7:
                        col = cream[6] if is_top_lip else cream[5]
                    elif x <= 10:
                        col = cream[4]
                    else:
                        col = cream[3]
            c.set_px(x, y, col)

    # Right bell cuff: x flares from 18..28 at y=19..20 out to 17..30 at y=25..27
    for y in range(19, 29):
        t = max(0.0, min(1.0, (y - 19.5) / 6.0))
        xl = int(round(18.0 - 1.0 * t))
        xr = int(round(28.0 + 2.0 * t))
        for x in range(xl, xr + 1):
            arch_top = 19 if (xl + 2 <= x <= xr - 2) else 20
            if y < arch_top:
                continue
            if y == 28 and (x <= xl + 1 or x >= xr - 1):
                continue

            if x in (xl, xr) or y == arch_top:
                col = cream[0]
            elif y >= 26:
                # 3/4 front face & open lower mouth of right bell cuff resting on the deck
                if y == 26 and xl + 2 <= x <= xr - 2:
                    col = cream[0]
                elif y == 27 and xl + 3 <= x <= xr - 3:
                    col = ink[0] if x > xl + 4 else navy[0]
                elif y == 28:
                    col = navy[0]
                else:
                    col = cream[2] if x < 24 else cream[1]
            else:
                # Turned-up bell cuff surface with angled cream & blue ticking stripes
                s = int(round((x - 18) - 0.30 * (y - 24)))
                is_blue_stripe = (s % 3 == 2)
                is_top_lip = (y == arch_top + 1)
                if is_blue_stripe:
                    if x <= 23:
                        col = blue[4] if is_top_lip else blue[3]
                    elif x <= 26:
                        col = blue[2]
                    else:
                        col = blue[1]
                else:
                    if x <= 23:
                        col = cream[6] if is_top_lip else cream[5]
                    elif x <= 26:
                        col = cream[4]
                    else:
                        col = cream[3]
            c.set_px(x, y, col)

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-skiff-rocking-toy", (48, 32), draw_skiff_rocking_toy()),
        ("fa-captains-globe-bar", (32, 48), draw_captains_globe_bar()),
        ("fa-sailcloth-trousers", (32, 32), draw_sailcloth_trousers()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()