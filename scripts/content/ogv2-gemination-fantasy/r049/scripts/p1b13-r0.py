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
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


class PixelCanvas:
    def __init__(self, w: int = 32, h: int = 32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=color)

    def poly(self, pts: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
        self.draw.polygon(pts, fill=color)

    def line(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.draw.line([x1, y1, x2, y2], fill=color, width=1)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.put(x, y, color)


def outline_region(
    canvas: PixelCanvas,
    region_colors: set[tuple[int, int, int, int]],
    outline_color: tuple[int, int, int, int],
) -> None:
    to_outline = []
    for y in range(canvas.h):
        for x in range(canvas.w):
            c = canvas.get(x, y)
            if c in region_colors:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    nc = canvas.get(nx, ny)
                    if nc[3] == 0:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        canvas.put(x, y, outline_color)


def draw_snowbound_umbrella() -> Image.Image:
    c = PixelCanvas(32, 32)
    mp = PAL["maple"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    st = PAL["steel"]
    wd = PAL["wood"]
    pv = PAL["pavement"]

    # 1. Contact shadows under snow drift, canopy base, and handle
    c.hline(5, 21, 29, pv[1])
    c.hline(3, 22, 28, pv[1])
    c.hline(6, 19, 28, pv[0])
    c.hline(23, 29, 24, pv[1])
    c.hline(24, 29, 23, pv[0])
    c.hline(19, 23, 21, pv[1])

    # 2. Ground snow drift (under & around bottom of umbrella)
    snow_rows = {
        22: (4, 20),
        23: (3, 22),
        24: (2, 23),
        25: (2, 23),
        26: (3, 22),
        27: (5, 20),
    }
    for y, (x1, x2) in snow_rows.items():
        c.hline(x1, x2, y, cw[0])
    for y in range(23, 27):
        x1, x2 = snow_rows[y]
        for x in range(x1 + 1, x2):
            if y == 23:
                col = wh[6] if x < 13 else wh[5]
            elif y == 24:
                col = wh[5] if x < 11 else cw[4]
            elif y == 25:
                col = cw[3] if x < 13 else cw[2]
            else:
                col = cw[2] if x < 11 else cw[1]
            c.put(x, y, col)
    c.hline(6, 14, 22, cw[0])

    # 3. Open concave umbrella mouth on the right (interior dark underside + ribs)
    for y in range(6, 25):
        for x in range(14, 22):
            dx = (x - 17.6) / 3.6
            dy = (y - 15.2) / 9.2
            if dx * dx + dy * dy <= 1.0:
                if y < 14:
                    col = mp[0] if x > 19 else mp[1]
                else:
                    col = mp[1] if x < 19 else mp[2]
                c.put(x, y, col)
    # Far right mouth outline
    for y in range(6, 25):
        for x in range(18, 22):
            if c.get(x, y) in set(mp):
                if c.get(x + 1, y)[3] == 0 or c.get(x, y - 1)[3] == 0 or c.get(x, y + 1)[3] == 0:
                    c.put(x, y, mp[0])
    # Radial interior steel stretcher ribs converging to central runner (16, 15)
    c.line(16, 15, 19, 8, st[3])
    c.line(16, 15, 20, 12, st[4])
    c.line(16, 15, 20, 19, st[3])
    c.line(16, 15, 18, 23, st[2])

    # 4. Exterior burgundy umbrella canopy lying on its side (3/4 top-down)
    # Top-most & upper-front panels (3/4 top plane, broad and top-left lit)
    c.poly([(3, 15), (5, 10), (9, 6), (14, 5), (18, 6), (17, 10), (16, 14), (3, 15)], mp[4])
    # Highlight upper dome
    c.poly([(5, 11), (9, 7), (14, 6), (17, 7), (15, 9), (8, 11)], mp[5])
    # Mid-lower & bottom panels (bent/pressed downward into snow by heavy wedge)
    c.poly([(3, 15), (16, 14), (15, 20), (18, 24), (13, 25), (8, 24), (5, 20), (3, 16)], mp[2])
    # Lit left cone side near ferrule
    c.poly([(3, 15), (10, 13), (9, 18), (6, 20), (4, 17)], mp[3])
    # Bent lower panel creases & scalloped hems pressed flat against snow
    c.poly([(7, 21), (11, 20), (11, 24), (8, 24)], mp[3])
    c.poly([(14, 21), (17, 21), (18, 24), (14, 25)], mp[1])
    c.hline(8, 10, 23, mp[4])
    c.hline(15, 17, 23, mp[2])

    # Canopy panel rib seams radiating from left apex (3, 15)
    c.line(4, 14, 17, 9, mp[2])
    c.line(5, 13, 16, 8, mp[5])
    c.line(4, 15, 15, 14, mp[1])
    c.line(4, 16, 10, 23, mp[1])
    c.line(5, 16, 16, 24, mp[0])

    # Canopy outer self-outline in maple[0]
    canopy_top_outline = [
        (3, 14), (4, 12), (4, 11), (5, 10), (6, 9), (7, 8), (8, 7), (9, 6),
        (10, 6), (11, 5), (12, 5), (13, 5), (14, 5), (15, 5), (16, 5), (17, 6), (18, 6),
    ]
    for px, py in canopy_top_outline:
        c.put(px, py, mp[0])
    canopy_bot_outline = [
        (3, 17), (4, 18), (4, 19), (5, 20), (5, 21), (6, 22), (7, 23),
        (8, 24), (9, 25), (10, 25), (11, 25), (14, 25), (15, 25), (16, 25), (17, 25), (18, 24),
    ]
    for px, py in canopy_bot_outline:
        c.put(px, py, mp[0])
    # Scalloped front rim edge separating exterior panels from dark concave interior
    for px, py in [(18, 7), (17, 8), (17, 9), (17, 10), (16, 11), (16, 12), (16, 21), (17, 22), (17, 23)]:
        c.put(px, py, mp[0])
    # Exposed steel rib tips on canopy edge (including two bent down into snow)
    for rx, ry in [(18, 6), (17, 10), (11, 25), (17, 25)]:
        c.put(rx, ry, st[5])

    # Left steel ferrule / tip of umbrella
    c.put(1, 15, st[0])
    c.put(1, 16, st[0])
    c.put(2, 14, st[0])
    c.put(2, 17, st[0])
    c.put(2, 15, st[6])
    c.put(2, 16, st[3])
    c.put(3, 15, st[4])
    c.put(3, 16, st[1])

    # 5. Heavy white snow wedge bending two front panels down into the snow
    # 3D triangular wedge: broad 3/4 top slope + thick left & right front cliff facets
    # Outer silhouette filled with coolwhite[0] outline first
    c.poly([(10, 9), (16, 11), (17, 16), (14, 22), (11, 22), (7, 18), (7, 14)], cw[0])
    # Top 3/4 plane of snow wedge (y=10..16)
    c.poly([(10, 10), (15, 11), (15, 15), (13, 16), (8, 14)], wh[6])
    c.hline(12, 15, 12, wh[5])
    c.hline(13, 15, 13, wh[5])
    # Front-left thick snow wedge facet (y=15..21)
    c.poly([(8, 15), (13, 17), (12, 21), (8, 18)], cw[4])
    c.hline(8, 12, 15, wh[6])
    c.hline(9, 12, 19, cw[3])
    c.hline(10, 12, 20, cw[3])
    # Front-right shaded wedge cliff facet (y=13..21)
    c.poly([(13, 17), (16, 13), (16, 16), (13, 21)], cw[2])
    c.vline(15, 15, 18, cw[1])
    c.put(14, 19, cw[1])
    c.put(13, 20, cw[1])
    # Snow spill connecting bottom nose of wedge into ground snow between the two bent panels
    c.put(12, 22, wh[5])
    c.put(13, 22, cw[3])
    c.put(12, 23, wh[6])
    c.put(13, 23, cw[4])
    c.put(11, 23, cw[0])
    c.put(14, 23, cw[0])

    # 6. Central steel shaft & hooked wooden handle jutting right
    # Steel shaft emerging from center of open mouth (16, 15) -> (22, 16)
    c.hline(18, 22, 14, st[0])
    c.hline(16, 22, 15, st[5])
    c.put(18, 15, st[6])
    c.put(19, 15, st[6])
    c.hline(17, 22, 16, st[2])
    c.hline(19, 22, 17, st[0])
    # Metal handle collar at x=22
    c.put(22, 14, st[0])
    c.put(22, 15, st[6])
    c.put(22, 16, st[3])
    c.put(22, 17, st[0])

    # Hooked wooden J-handle jutting right (x=23..30, y=14..23) with clear open 2x2 inner loop
    # Top straight shank (x=23..28)
    c.hline(23, 28, 14, wd[0])
    c.hline(23, 27, 15, wd[6])
    c.put(28, 15, wd[5])
    c.put(29, 15, wd[0])
    c.hline(23, 27, 16, wd[4])
    c.put(28, 16, wd[5])
    c.put(29, 16, wd[3])
    c.put(30, 16, wd[0])
    c.hline(23, 26, 17, wd[0])
    c.put(27, 17, wd[0])
    c.put(28, 17, wd[4])
    c.put(29, 17, wd[2])
    c.put(30, 17, wd[0])

    # Right descending curve of hook (y=18..20, leaving x=25..26, y=18..19 transparent!)
    for hy in (18, 19, 20):
        c.put(27, hy, wd[0])
        c.put(28, hy, wd[4] if hy < 20 else wd[3])
        c.put(29, hy, wd[2] if hy < 20 else wd[1])
        c.put(30, hy, wd[0])

    # Bottom bend of hook (y=21..23)
    c.hline(25, 26, 20, wd[0])
    c.put(23, 21, wd[0])
    c.put(24, 21, wd[4])
    c.hline(25, 27, 21, wd[4])
    c.put(28, 21, wd[3])
    c.put(29, 21, wd[0])
    c.put(24, 22, wd[0])
    c.hline(25, 27, 22, wd[2])
    c.put(28, 22, wd[1])
    c.put(29, 22, wd[0])
    c.hline(25, 28, 23, wd[0])

    # Upturned hook tip on left of loop (x=23..24, y=18..20)
    c.put(23, 18, wd[0])
    c.put(24, 18, wd[0])
    c.put(22, 19, wd[0])
    c.put(23, 19, wd[5])
    c.put(24, 19, wd[0])
    c.put(22, 20, wd[0])
    c.put(23, 20, wd[3])
    c.put(24, 20, wd[2])

    return c.img


def draw_birch_skate_swing() -> Image.Image:
    c = PixelCanvas(32, 32)
    st = PAL["steel"]
    cr = PAL["cream"]
    rd = PAL["red"]
    yl = PAL["yellow"]
    pv = PAL["pavement"]

    # 1. Ground contact shadows under both parallel skate blades
    c.hline(6, 25, 22, pv[0])
    c.hline(5, 26, 23, pv[1])
    c.hline(10, 28, 28, pv[0])
    c.hline(9, 29, 29, pv[1])
    c.hline(12, 26, 30, pv[1])

    # 2. Far oversized curved skate blade (steel, shifted up-left for 3/4 depth)
    # Turned-up curled front blade tip (x=1..6, y=11..18)
    c.hline(3, 4, 11, st[0])
    c.put(2, 12, st[0]); c.put(3, 12, st[5]); c.put(4, 12, st[4]); c.put(5, 12, st[0])
    c.put(1, 13, st[0]); c.put(2, 13, st[5]); c.put(3, 13, st[3]); c.put(4, 13, st[0])
    c.put(1, 14, st[0]); c.put(2, 14, st[5]); c.put(3, 14, st[2]); c.put(4, 14, st[0])
    c.put(1, 15, st[0]); c.put(2, 15, st[4]); c.put(3, 15, st[3]); c.put(4, 15, st[0])
    c.put(2, 16, st[0]); c.put(3, 16, st[4]); c.put(4, 16, st[2]); c.put(5, 16, st[0])
    c.put(2, 17, st[0]); c.put(3, 17, st[4]); c.put(4, 17, st[3]); c.put(5, 17, st[2]); c.put(6, 17, st[0])
    c.put(3, 18, st[0]); c.put(4, 18, st[4]); c.put(5, 18, st[3]); c.put(6, 18, st[2]); c.hline(7, 25, 18, st[0])
    # Far horizontal runner body
    c.put(4, 19, st[0]); c.hline(5, 25, 19, st[4]); c.put(26, 19, st[0])
    c.put(5, 20, st[0]); c.hline(6, 25, 20, st[2]); c.put(26, 20, st[3]); c.put(27, 20, st[0])
    c.put(6, 21, st[0]); c.hline(7, 24, 21, st[5]); c.hline(25, 26, 21, st[0])
    c.hline(7, 24, 22, st[0])
    # Far skate stanchions & upper rail
    for sx in (10, 20):
        c.vline(sx - 1, 15, 18, st[0])
        c.vline(sx, 15, 18, st[3])
        c.vline(sx + 1, 15, 18, st[0])
    c.hline(9, 22, 14, st[0])
    c.hline(9, 22, 15, st[3])

    # 3. Birch cross-frame struts bridging between far and near blades
    # Rear birch cross-strut
    c.poly([(19, 14), (21, 14), (25, 19), (23, 19)], cr[3])
    c.line(18, 14, 22, 19, cr[0])
    c.line(22, 14, 26, 19, cr[0])
    c.put(21, 16, cr[1])
    # Front birch cross-strut
    c.poly([(9, 14), (11, 14), (15, 19), (13, 19)], cr[4])
    c.line(8, 14, 12, 19, cr[0])
    c.line(12, 14, 16, 19, cr[0])

    # 4. Near oversized curved skate blade (foreground steel, bold curve & stanchion cutout)
    # Turned-up curled front blade tip (x=4..10, y=14..23)
    c.hline(6, 7, 14, st[0])
    c.put(5, 15, st[0]); c.put(6, 15, st[6]); c.put(7, 15, st[5]); c.put(8, 15, st[0])
    c.put(4, 16, st[0]); c.put(5, 16, st[6]); c.put(6, 16, st[4]); c.put(7, 16, st[0])
    c.put(4, 17, st[0]); c.put(5, 17, st[6]); c.put(6, 17, st[3]); c.put(7, 17, st[0])
    c.put(4, 18, st[0]); c.put(5, 18, st[5]); c.put(6, 18, st[3]); c.put(7, 18, st[0])
    c.put(4, 19, st[0]); c.put(5, 19, st[5]); c.put(6, 19, st[4]); c.put(7, 19, st[2]); c.put(8, 19, st[0])
    c.put(5, 20, st[0]); c.put(6, 20, st[5]); c.put(7, 20, st[4]); c.put(8, 20, st[2]); c.put(9, 20, st[0])
    c.put(5, 21, st[0]); c.put(6, 21, st[5]); c.put(7, 21, st[4]); c.put(8, 21, st[3]); c.put(9, 21, st[2]); c.put(10, 21, st[0])
    c.put(6, 22, st[0]); c.put(7, 22, st[5]); c.put(8, 22, st[4]); c.put(9, 22, st[3]); c.put(10, 22, st[2]); c.put(11, 22, st[0])
    c.put(7, 23, st[0]); c.put(8, 23, st[5]); c.put(9, 23, st[4]); c.put(10, 23, st[3]); c.hline(11, 28, 23, st[0])
    # Near oversized runner body (y=24..28)
    c.put(8, 24, st[0]); c.hline(9, 28, 24, st[5]); c.put(29, 24, st[6]); c.put(30, 24, st[0])
    c.put(9, 25, st[0]); c.hline(10, 29, 25, st[4]); c.hline(14, 21, 25, st[6]); c.put(30, 25, st[0])
    c.put(9, 26, st[0]); c.hline(10, 28, 26, st[2]); c.put(29, 26, st[3]); c.put(30, 26, st[0])
    c.put(10, 27, st[0]); c.hline(11, 27, 27, st[6]); c.hline(28, 29, 27, st[0])
    c.hline(11, 27, 28, st[0])
    # Near blade stanchions & mounting plate (leaving clean skate arch cutout x=16..22, y=20..22)
    for sx in (14, 24):
        c.vline(sx - 1, 19, 23, st[0])
        c.vline(sx, 19, 23, st[4])
        c.vline(sx + 1, 19, 23, st[2])
        c.vline(sx + 2, 19, 23, st[0])
    c.hline(12, 27, 18, st[0])
    c.hline(13, 26, 19, st[5])
    c.put(12, 19, st[0])
    c.put(27, 19, st[0])

    # 5. Red saddle seat (3/4 top-down contoured seat bowl + pommel + cantle + side skirt)
    # Saddle top plane (y=7..13, ~45% of seat height)
    # Outline back/top contour
    c.hline(25, 27, 6, rd[0])
    c.hline(14, 16, 7, rd[0])
    c.hline(17, 24, 8, rd[0])
    # Fill top plane of saddle
    c.rect(14, 8, 16, 12, rd[4])    # Front pommel swell
    c.rect(17, 9, 24, 13, rd[3])    # Dipped seat bowl top surface
    c.rect(24, 7, 28, 12, rd[4])    # Raised rear cantle scoop
    # Highlights on top plane (top-left light)
    c.hline(14, 16, 8, rd[5])
    c.put(14, 9, rd[5])
    c.hline(17, 23, 9, rd[4])
    c.hline(25, 27, 7, rd[5])
    c.hline(25, 26, 8, rd[5])
    # Contoured inner bowl shading & near roll highlight
    c.hline(18, 23, 11, rd[2])
    c.put(24, 10, rd[2])
    c.put(24, 11, rd[2])
    c.hline(15, 25, 13, rd[4])

    # Saddle front/near side skirt (y=13..18) showing thickness and leather flap
    c.rect(14, 14, 27, 16, rd[2])
    c.rect(17, 16, 23, 17, rd[1])
    c.hline(22, 27, 15, rd[1])
    c.hline(23, 26, 16, rd[1])
    # Brass saddle studs
    c.put(16, 15, yl[4])
    c.put(20, 16, yl[4])
    c.put(24, 15, yl[4])
    # Red saddle self-outline (red[0])
    c.vline(13, 8, 15, rd[0])
    c.vline(28, 7, 15, rd[0])
    c.put(27, 16, rd[0])
    c.hline(14, 16, 16, rd[0])
    c.put(16, 17, rd[0])
    c.hline(17, 23, 18, rd[0])
    c.put(24, 17, rd[0])
    c.hline(24, 26, 17, rd[0])

    # 6. Stout birch handgrip rising at the front (birch riser post + 3/4 T-bar handgrip)
    # Stout vertical birch post (x=9..13, y=6..19)
    c.vline(9, 6, 18, cr[0])
    c.vline(10, 6, 18, cr[6])
    c.vline(11, 6, 19, cr[4])
    c.vline(12, 6, 19, cr[2])
    c.vline(13, 7, 19, cr[0])
    c.hline(10, 12, 19, cr[0])
    # Signature dark horizontal birch-bark lenticels on stout post
    c.put(10, 9, cr[1]); c.put(11, 9, cr[0])
    c.put(11, 12, cr[0]); c.put(12, 12, cr[0])
    c.put(10, 15, cr[0]); c.put(11, 15, cr[1])
    c.put(11, 17, cr[1]); c.put(12, 17, cr[0])

    # Stout 3/4 transverse birch T-bar handgrip at top (x=6..16, y=2..9)
    # Spanning from far-left (6..9, 2..5) to near-right (13..16, 5..9)
    c.hline(7, 10, 2, cr[0])
    c.put(6, 3, cr[0]); c.hline(7, 10, 3, cr[6]); c.hline(11, 12, 3, cr[0])
    c.put(6, 4, cr[0]); c.hline(7, 11, 4, cr[6]); c.put(12, 4, cr[5]); c.hline(13, 14, 4, cr[0])
    c.put(6, 5, cr[0]); c.hline(7, 8, 5, cr[3]); c.hline(9, 12, 5, cr[5]); c.hline(13, 14, 5, cr[6]); c.put(15, 5, cr[0])
    c.hline(7, 8, 6, cr[0]); c.hline(9, 10, 6, cr[3]); c.hline(11, 13, 6, cr[4]); c.hline(14, 15, 6, cr[3]); c.put(16, 6, cr[0])
    c.put(11, 7, cr[0]); c.hline(12, 13, 7, cr[2]); c.put(14, 7, cr[4]); c.put(15, 7, cr[1]); c.put(16, 7, cr[0])
    c.hline(12, 13, 8, cr[0]); c.hline(14, 15, 8, cr[2]); c.put(16, 8, cr[0])
    c.hline(14, 15, 9, cr[0])
    # Birch bark flecks on handgrip top plane
    c.put(8, 3, cr[1])
    c.put(9, 4, cr[0])
    c.put(12, 5, cr[1])

    return c.img


def draw_mitten_handwarmer_stove() -> Image.Image:
    c = PixelCanvas(32, 32)
    bl = PAL["blue"]
    tl = PAL["tile"]
    cw = PAL["coolwhite"]
    og = PAL["orange"]
    yl = PAL["yellow"]
    pv = PAL["pavement"]

    # 1. Opaque ground contact shadow
    c.fill_ellipse(14.5, 28.5, 10.2, 2.0, pv[1])
    c.fill_ellipse(14.5, 28.3, 8.0, 1.3, pv[0])

    # 2. Thick ribbed ceramic cuff base (x=5..23, y=20..29)
    # Curved cuff cylinder + 3/4 elliptical top collar
    for y in range(20, 30):
        for x in range(5, 24):
            in_top = ((x - 14.0) / 9.2) ** 2 + ((y - 21.6) / 2.2) ** 2 <= 1.0
            in_bot = ((x - 14.0) / 9.2) ** 2 + ((y - 27.2) / 2.2) ** 2 <= 1.0
            in_mid = 21 <= y <= 27 and 5 <= x <= 23
            if in_top or in_bot or in_mid:
                if y <= 22:
                    # 3/4 top collar plane of thick cuff
                    col = tl[6] if x < 12 else (tl[5] if x < 18 else tl[4])
                else:
                    # Vertically ribbed front cuff wall
                    is_groove = (x in (8, 11, 14, 17, 20))
                    if x < 10:
                        col = tl[2] if is_groove else tl[5]
                    elif x < 15:
                        col = tl[2] if is_groove else tl[4]
                    elif x < 19:
                        col = tl[1] if is_groove else tl[3]
                    else:
                        col = tl[1] if is_groove else tl[2]
                    if y == 23 and not is_groove:
                        col = tl[3] if x < 15 else tl[2]
                c.put(x, y, col)

    outline_region(c, set(tl), tl[0])
    # Accentuate front 3/4 cuff collar rim highlight
    c.hline(7, 13, 22, tl[6])
    c.hline(14, 19, 22, tl[5])

    # 3. Blunt thumb jutting out to the right side (x=20..27, y=11..21)
    thumb_rows = {
        11: (22, 25),
        12: (21, 26),
        13: (20, 27),
        14: (20, 27),
        15: (20, 27),
        16: (20, 27),
        17: (20, 27),
        18: (20, 27),
        19: (20, 26),
        20: (20, 25),
        21: (21, 24),
    }
    for y, (x1, x2) in thumb_rows.items():
        for x in range(x1, x2 + 1):
            if x == x2 or y == 11 or y == 21 or (y == 12 and x in (21, 26)) or (y == 20 and x == 25):
                c.put(x, y, bl[0])
            elif y <= 14:
                # 3/4 top plane of blunt thumb
                col = bl[5] if (x <= 23 and y <= 13) else bl[4]
                if x == 26:
                    col = bl[3]
                c.put(x, y, col)
            else:
                # Shaded cylindrical front/right wall of thumb
                if x <= 22:
                    col = bl[3] if y < 19 else bl[2]
                elif x <= 24:
                    col = bl[2] if y < 19 else bl[1]
                else:
                    col = bl[1]
                c.put(x, y, col)

    # 4. Upright rounded blue ceramic mitten body (x=6..21, y=2..22)
    for y in range(2, 23):
        for x in range(6, 22):
            in_top_dome = ((x - 13.5) / 7.8) ** 2 + ((y - 6.8) / 4.8) ** 2 <= 1.0
            in_body = 7 <= y <= 20 and 6 <= x <= 21
            in_waist = ((x - 13.5) / 7.8) ** 2 + ((y - 20.2) / 2.0) ** 2 <= 1.0
            if in_top_dome or in_body or in_waist:
                if y <= 10:
                    # Clear 3/4 rounded top dome plane (~33% of stove height)
                    if x < 13 and y < 8:
                        col = bl[5]
                    elif x < 18:
                        col = bl[4]
                    else:
                        col = bl[3]
                else:
                    # Cylindrical front face with top-left lighting
                    if x <= 8:
                        col = bl[4]
                    elif x <= 12:
                        col = bl[3]
                    elif x <= 17:
                        col = bl[2]
                    else:
                        col = bl[1]
                c.put(x, y, col)

    # Outer outline of blue mitten body in blue[0] where touching transparent pixels
    for y in range(2, 22):
        for x in range(6, 22):
            if c.get(x, y) in set(bl):
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if c.get(nx, ny)[3] == 0:
                        c.put(x, y, bl[0])
                        break

    # Curved waist seam where upright mitten sits inside thick cuff collar
    c.hline(7, 9, 21, bl[1])
    c.hline(10, 17, 22, bl[0])
    c.hline(18, 20, 21, bl[0])

    # Crisp crease separating blunt thumb from right side of mitten palm
    c.vline(21, 15, 20, bl[0])
    c.put(20, 14, bl[1])
    c.put(21, 13, bl[2])

    # Ceramic 3/4 top crown detail + glossy specular glaze shine on top-left dome
    c.hline(11, 16, 5, bl[3])
    c.put(10, 6, bl[3])
    c.put(17, 6, bl[3])
    c.hline(11, 16, 8, bl[5])
    c.put(10, 7, bl[5])
    c.put(9, 4, cw[5])
    c.put(10, 4, cw[5])
    c.put(9, 5, cw[5])
    # Subtle front brow transition at y=10
    c.hline(8, 12, 10, bl[4])
    c.hline(13, 17, 10, bl[3])
    c.hline(18, 19, 10, bl[2])

    # 5. Single glowing vent beneath its rounded top (centered on front face x=9..17, y=11..17)
    # Recessed ceramic hood arch
    c.hline(10, 16, 11, bl[0])
    c.put(9, 12, bl[0]); c.put(17, 12, bl[0])
    c.put(10, 12, og[0]); c.hline(11, 15, 12, og[2]); c.put(16, 12, og[0])
    # Glowing fire & ember aperture (single wide stove vent)
    c.put(9, 13, og[0]); c.put(10, 13, og[2]); c.put(11, 13, og[3]); c.hline(12, 14, 13, og[4]); c.put(15, 13, og[3]); c.put(16, 13, og[1]); c.put(17, 13, og[0])
    c.put(9, 14, og[0]); c.put(10, 14, og[3]); c.put(11, 14, og[4]); c.hline(12, 14, 14, og[5]); c.put(15, 14, og[4]); c.put(16, 14, og[2]); c.put(17, 14, og[0])
    c.put(9, 15, og[0]); c.put(10, 15, og[3]); c.put(11, 15, og[5]); c.hline(12, 14, 15, yl[5]); c.put(15, 15, og[5]); c.put(16, 15, og[2]); c.put(17, 15, og[0])
    # Warm-lit lower ceramic vent sill catching ember glow
    c.put(9, 16, bl[0]); c.put(10, 16, og[1]); c.hline(11, 15, 16, og[4]); c.put(16, 16, og[1]); c.put(17, 16, bl[0])
    c.hline(11, 15, 17, bl[4])
    c.put(10, 17, bl[3])
    c.put(16, 17, bl[2])

    return c.img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-snowbound-umbrella": draw_snowbound_umbrella(),
        "fa-birch-skate-swing": draw_birch_skate_swing(),
        "fa-mitten-handwarmer-stove": draw_mitten_handwarmer_stove(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()