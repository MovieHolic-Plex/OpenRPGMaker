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


ALLOWED_RGB = {hex_to_rgb(h) for ramp in PALETTE.values() for h in ramp}


class SpriteCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, color_hex: str) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = hex_to_rgba(color_hex)

    def hline(self, x1: int, x2: int, y: int, color_hex: str) -> None:
        if 0 <= y < self.h:
            lo = max(0, min(x1, x2))
            hi = min(self.w - 1, max(x1, x2))
            rgba = hex_to_rgba(color_hex)
            for x in range(lo, hi + 1):
                self.px_access[x, y] = rgba

    def vline(self, x: int, y1: int, y2: int, color_hex: str) -> None:
        if 0 <= x < self.w:
            lo = max(0, min(y1, y2))
            hi = min(self.h - 1, max(y1, y2))
            rgba = hex_to_rgba(color_hex)
            for y in range(lo, hi + 1):
                self.px_access[x, y] = rgba

    def rect(self, x1: int, y1: int, x2: int, y2: int, fill: str, outline: str | None = None) -> None:
        self.draw.rectangle(
            [x1, y1, x2, y2],
            fill=hex_to_rgba(fill),
            outline=hex_to_rgba(outline) if outline else None,
        )

    def ellipse(self, x1: int, y1: int, x2: int, y2: int, fill: str, outline: str | None = None) -> None:
        self.draw.ellipse(
            [x1, y1, x2, y2],
            fill=hex_to_rgba(fill),
            outline=hex_to_rgba(outline) if outline else None,
        )

    def poly(self, pts: list[tuple[int, int]], fill: str, outline: str | None = None) -> None:
        self.draw.polygon(
            pts,
            fill=hex_to_rgba(fill),
            outline=hex_to_rgba(outline) if outline else None,
        )


def draw_fallen_sunflower_fork() -> Image.Image:
    c = SpriteCanvas(32, 16)
    fol = PALETTE["foliage"]
    yel = PALETTE["yellow"]
    ora = PALETTE["orange"]
    wod = PALETTE["wood"]
    flw = PALETTE["floorwood"]
    cha = PALETTE["cha"]
    crm = PALETTE["cream"]
    stw = PALETTE["straw"]
    sol = PALETTE["soil"]
    ink = PALETTE["ink"]

    # Ground contact shadows (opaque dark ramp pixels)
    c.rect(2, 13, 10, 14, sol[0])
    c.hline(3, 9, 14, ink[0])
    c.hline(4, 8, 15, sol[0])

    c.rect(10, 9, 21, 10, sol[0])
    c.rect(12, 12, 19, 14, sol[0])
    c.rect(13, 14, 18, 15, sol[0])
    c.hline(14, 17, 14, ink[0])

    c.rect(21, 13, 29, 14, sol[0])
    c.hline(22, 28, 14, ink[0])
    c.hline(23, 27, 15, sol[0])

    # Small wilted stem leaves behind fork arms
    c.poly([(11, 3), (13, 2), (15, 4), (13, 5)], fill=fol[3], outline=fol[0])
    c.px(12, 3, fol[5])
    c.px(13, 3, fol[4])
    c.px(13, 4, fol[2])

    c.poly([(18, 10), (20, 9), (21, 11), (19, 12)], fill=fol[2], outline=fol[0])
    c.px(19, 10, fol[4])
    c.px(20, 10, fol[3])

    # --- LEFT FLOWER HEAD (facing left in 3/4 view) ---
    c.poly(
        [(2, 4), (4, 1), (7, 1), (9, 3), (9, 11), (7, 13), (3, 13), (1, 10), (1, 6)],
        fill=yel[3],
        outline=yel[0],
    )
    # Ray petal tips & top-left sunlit highlights
    c.px(2, 2, yel[0])
    c.hline(4, 7, 1, yel[0])
    c.px(3, 2, yel[5])
    c.px(4, 2, yel[5])
    c.px(5, 2, yel[5])
    c.px(6, 2, yel[4])
    c.px(7, 2, yel[4])
    c.px(2, 3, yel[4])
    c.px(3, 3, yel[5])
    c.px(4, 3, yel[3])
    c.px(6, 3, yel[4])

    # Far-left splaying petals
    c.px(1, 4, yel[0])
    c.px(1, 5, yel[4])
    c.px(2, 4, yel[5])
    c.px(2, 5, yel[4])
    c.px(1, 6, yel[0])
    c.px(2, 6, ora[2])
    c.px(1, 7, yel[0])
    c.px(2, 7, yel[4])
    c.px(1, 8, yel[0])
    c.px(1, 9, yel[3])
    c.px(2, 8, yel[3])
    c.px(2, 9, yel[2])
    c.px(1, 10, yel[0])
    c.px(2, 10, ora[2])

    # Bottom heavy drooping petals of left head
    c.px(2, 11, yel[0])
    c.px(3, 11, yel[3])
    c.px(4, 11, ora[2])
    c.px(5, 11, yel[3])
    c.px(2, 12, yel[0])
    c.px(3, 12, yel[2])
    c.px(4, 12, yel[1])
    c.px(5, 12, yel[2])
    c.px(6, 12, ora[2])
    c.px(7, 12, yel[1])
    c.hline(3, 7, 13, yel[0])
    c.px(5, 13, yel[1])
    c.px(5, 14, yel[0])

    # Left head dark seed disc (foreshortened 3/4 oval facing left)
    c.ellipse(3, 4, 6, 10, fill=wod[2], outline=wod[0])
    c.px(4, 5, cha[5])
    c.px(5, 5, wod[4])
    c.px(3, 6, wod[1])
    c.px(4, 6, wod[3])
    c.px(5, 6, flw[3])
    c.px(3, 7, wod[2])
    c.px(4, 7, cha[4])
    c.px(5, 7, wod[2])
    c.px(3, 8, wod[1])
    c.px(4, 8, wod[3])
    c.px(5, 8, wod[1])
    c.px(4, 9, wod[1])
    c.px(5, 9, wod[0])

    # Overlapping inner-right petals of left head
    c.px(6, 3, yel[5])
    c.px(7, 3, yel[4])
    c.px(8, 3, yel[3])
    c.px(6, 4, yel[4])
    c.px(7, 4, yel[3])
    c.px(6, 5, yel[5])
    c.px(7, 5, yel[4])
    c.px(8, 5, yel[3])
    c.px(6, 6, ora[2])
    c.px(7, 6, yel[2])
    c.px(6, 7, yel[4])
    c.px(7, 7, yel[3])
    c.px(8, 7, yel[2])
    c.px(6, 8, yel[2])
    c.px(7, 8, yel[1])
    c.px(6, 9, yel[3])
    c.px(7, 9, yel[2])
    c.px(8, 9, ora[2])
    c.px(6, 10, yel[2])
    c.px(7, 10, yel[1])
    c.px(6, 11, yel[2])
    c.px(7, 11, yel[1])
    c.px(8, 11, yel[0])

    # Green involucre / calyx cup gripping left head
    c.poly([(8, 5), (9, 4), (11, 5), (11, 9), (9, 10), (8, 9)], fill=fol[3], outline=fol[0])
    c.px(8, 4, fol[0])
    c.px(8, 5, fol[5])
    c.px(9, 5, fol[5])
    c.px(10, 5, fol[4])
    c.px(7, 6, fol[4])
    c.px(8, 6, fol[4])
    c.px(9, 6, fol[4])
    c.px(10, 6, fol[3])
    c.px(8, 7, fol[3])
    c.px(9, 7, fol[3])
    c.px(10, 7, fol[3])
    c.px(7, 8, fol[2])
    c.px(8, 8, fol[2])
    c.px(9, 8, fol[2])
    c.px(10, 8, fol[2])
    c.px(8, 9, fol[1])
    c.px(9, 9, fol[1])
    c.px(10, 9, fol[1])

    # --- RIGHT FLOWER HEAD (facing right in 3/4 view) ---
    c.poly(
        [(22, 3), (24, 1), (27, 1), (29, 4), (30, 6), (30, 10), (28, 13), (24, 13), (22, 11)],
        fill=yel[3],
        outline=yel[0],
    )
    # Top & far-right golden petals
    c.hline(24, 27, 1, yel[0])
    c.px(29, 2, yel[0])
    c.px(24, 2, yel[5])
    c.px(25, 2, yel[5])
    c.px(26, 2, yel[4])
    c.px(27, 2, yel[4])
    c.px(28, 2, yel[3])
    c.px(25, 3, yel[4])
    c.px(27, 3, yel[3])
    c.px(28, 3, yel[4])
    c.px(29, 3, yel[0])

    c.px(30, 4, yel[0])
    c.px(30, 5, yel[4])
    c.px(29, 4, yel[4])
    c.px(29, 5, yel[3])
    c.px(30, 6, yel[0])
    c.px(29, 6, ora[2])
    c.px(30, 7, yel[0])
    c.px(29, 7, yel[3])
    c.px(30, 8, yel[0])
    c.px(30, 9, yel[2])
    c.px(29, 8, yel[3])
    c.px(29, 9, ora[2])
    c.px(30, 10, yel[0])
    c.px(29, 10, yel[1])

    # Bottom drooping heavy petals of right head
    c.px(29, 11, yel[0])
    c.px(28, 11, yel[2])
    c.px(27, 11, ora[2])
    c.px(26, 11, yel[2])
    c.px(29, 12, yel[0])
    c.px(28, 12, yel[1])
    c.px(27, 12, ora[2])
    c.px(26, 12, yel[2])
    c.px(25, 12, yel[1])
    c.px(24, 12, yel[2])
    c.hline(24, 28, 13, yel[0])
    c.px(26, 13, yel[1])
    c.px(26, 14, yel[0])

    # Right head dark seed disc (foreshortened 3/4 oval facing right)
    c.ellipse(25, 4, 28, 10, fill=wod[2], outline=wod[0])
    c.px(26, 5, cha[5])
    c.px(27, 5, wod[3])
    c.px(26, 6, flw[3])
    c.px(27, 6, wod[3])
    c.px(28, 6, wod[1])
    c.px(26, 7, wod[3])
    c.px(27, 7, cha[4])
    c.px(28, 7, wod[1])
    c.px(26, 8, wod[2])
    c.px(27, 8, wod[1])
    c.px(28, 8, wod[0])
    c.px(26, 9, wod[1])
    c.px(27, 9, wod[0])

    # Overlapping inner-left petals of right head
    c.px(23, 3, yel[5])
    c.px(24, 3, yel[5])
    c.px(25, 3, yel[4])
    c.px(24, 4, yel[4])
    c.px(25, 4, yel[3])
    c.px(23, 5, yel[4])
    c.px(24, 5, yel[5])
    c.px(25, 5, yel[4])
    c.px(24, 6, ora[2])
    c.px(25, 6, yel[2])
    c.px(23, 7, yel[3])
    c.px(24, 7, yel[4])
    c.px(25, 7, yel[3])
    c.px(24, 8, yel[1])
    c.px(25, 8, yel[2])
    c.px(23, 9, yel[2])
    c.px(24, 9, yel[3])
    c.px(25, 9, ora[2])
    c.px(24, 10, yel[2])
    c.px(25, 10, yel[1])
    c.px(23, 11, yel[0])
    c.px(24, 11, yel[1])
    c.px(25, 11, yel[2])

    # Green involucre / calyx cup gripping right head
    c.poly([(20, 5), (22, 4), (23, 5), (23, 9), (22, 10), (20, 9)], fill=fol[3], outline=fol[0])
    c.px(23, 4, fol[0])
    c.px(21, 5, fol[5])
    c.px(22, 5, fol[4])
    c.px(23, 5, fol[4])
    c.px(21, 6, fol[4])
    c.px(22, 6, fol[4])
    c.px(23, 6, fol[3])
    c.px(24, 6, fol[3])
    c.px(21, 7, fol[3])
    c.px(22, 7, fol[3])
    c.px(23, 7, fol[2])
    c.px(21, 8, fol[2])
    c.px(22, 8, fol[2])
    c.px(23, 8, fol[2])
    c.px(24, 8, fol[2])
    c.px(21, 9, fol[1])
    c.px(22, 9, fol[1])
    c.px(23, 9, fol[1])

    # --- THICK FORKED GREEN STEM & FORWARD PALE SNAPPED END ---
    c.hline(11, 20, 5, fol[0])
    c.px(10, 6, fol[4])
    c.px(11, 6, fol[5])
    c.px(12, 6, fol[6])
    c.px(13, 6, fol[5])
    c.px(14, 6, fol[5])
    c.px(15, 6, fol[4])
    c.px(16, 6, fol[4])
    c.px(17, 6, fol[5])
    c.px(18, 6, fol[5])
    c.px(19, 6, fol[4])
    c.px(20, 6, fol[4])

    c.hline(10, 14, 7, fol[4])
    c.px(15, 7, fol[5])
    c.px(16, 7, fol[4])
    c.hline(17, 20, 7, fol[3])

    c.hline(10, 13, 8, fol[2])
    c.px(11, 8, fol[1])
    c.hline(18, 20, 8, fol[1])
    c.px(19, 8, fol[2])
    c.hline(11, 12, 9, fol[0])
    c.hline(19, 20, 9, fol[0])

    # Forward thick stem shaft
    c.px(13, 9, fol[0])
    c.px(13, 10, fol[0])
    c.px(18, 9, fol[0])
    c.px(18, 10, fol[0])

    c.px(14, 8, fol[5])
    c.px(15, 8, fol[4])
    c.px(16, 8, fol[3])
    c.px(17, 8, fol[2])

    c.px(14, 9, fol[5])
    c.px(15, 9, fol[5])
    c.px(16, 9, fol[4])
    c.px(17, 9, fol[2])

    c.px(14, 10, fol[6])
    c.px(15, 10, fol[4])
    c.px(16, 10, fol[3])
    c.px(17, 10, fol[1])

    # Pale snapped fibrous end facing forward in 3/4 view
    c.px(13, 11, fol[0])
    c.px(14, 11, crm[5])
    c.px(15, 11, crm[6])
    c.px(16, 11, crm[5])
    c.px(17, 11, fol[2])
    c.px(18, 11, fol[0])

    c.px(13, 12, stw[0])
    c.px(14, 12, crm[6])
    c.px(15, 12, crm[5])
    c.px(16, 12, crm[3])
    c.px(17, 12, crm[4])
    c.px(18, 12, stw[0])

    c.px(12, 13, stw[0])
    c.px(13, 13, crm[4])
    c.px(14, 13, crm[5])
    c.px(15, 13, crm[2])
    c.px(16, 13, crm[4])
    c.px(17, 13, crm[2])
    c.px(18, 13, stw[0])

    c.px(13, 14, stw[0])
    c.px(14, 14, stw[0])
    c.px(15, 14, crm[3])
    c.px(16, 14, stw[0])
    c.px(17, 14, stw[0])
    c.px(15, 15, stw[0])

    return c.img


def draw_wild_rhubarb_frost_cup() -> Image.Image:
    c = SpriteCanvas(32, 16)
    fol = PALETTE["foliage"]
    grn = PALETTE["green"]
    mid = PALETTE["midori"]
    cwh = PALETTE["coolwhite"]
    wht = PALETTE["white"]
    red = PALETTE["red"]
    mpl = PALETTE["maple"]
    pnk = PALETTE["pink"]
    kin = PALETTE["kinari"]
    sol = PALETTE["soil"]
    ink = PALETTE["ink"]

    # Ground contact shadow underneath curled leaf cup & forward red stalk
    c.ellipse(3, 10, 23, 14, fill=sol[0])
    c.hline(6, 20, 14, ink[0])
    c.poly([(15, 12), (29, 13), (30, 14), (27, 15), (16, 14)], fill=sol[0])
    c.hline(18, 27, 14, ink[0])

    # Solid leaf cup silhouette
    c.ellipse(2, 2, 24, 13, fill=fol[2], outline=fol[0])

    # Concave interior green basin of the curled cup
    c.ellipse(4, 3, 22, 9, fill=fol[3])
    # Shaded inner top-left wall (facing down-right away from top-left light)
    c.hline(5, 11, 3, fol[1])
    c.hline(4, 10, 4, fol[1])
    c.hline(4, 9, 5, fol[2])
    c.hline(4, 8, 6, fol[2])
    c.px(5, 7, fol[2])
    c.px(6, 4, grn[1])
    c.px(7, 4, grn[1])
    c.px(5, 5, grn[1])
    c.px(6, 5, grn[1])

    # Lit inner bottom-right basin floor & wall (facing top-left light)
    c.hline(13, 19, 4, fol[4])
    c.hline(12, 21, 5, fol[4])
    c.hline(11, 21, 6, fol[4])
    c.hline(10, 20, 7, fol[5])
    c.hline(9, 19, 8, fol[4])
    c.px(16, 5, fol[5])
    c.px(17, 5, fol[5])
    c.px(18, 6, fol[5])
    c.px(19, 6, fol[6])
    c.px(17, 7, fol[6])
    c.px(15, 6, fol[5])

    # Radiating rhubarb leaf veins inside the cup
    c.px(14, 8, mpl[3])
    c.px(15, 8, red[3])
    c.px(14, 7, pnk[2])
    c.px(16, 8, mpl[3])
    # Left branched vein
    c.px(13, 7, mid[5])
    c.px(11, 6, mid[5])
    c.px(9, 5, fol[4])
    c.px(7, 4, fol[3])
    # Center vein
    c.px(14, 6, mid[6])
    c.px(13, 5, mid[5])
    c.px(13, 4, fol[5])
    # Right branched vein
    c.px(16, 7, fol[6])
    c.px(18, 5, fol[6])
    c.px(20, 4, mid[6])

    # --- FROSTED SCALLOPED LIP (back, sides, and curled front rim) ---
    # Back-left scallop
    c.hline(6, 8, 1, cwh[0])
    c.px(5, 2, cwh[0])
    c.hline(6, 8, 2, wht[6])
    c.px(9, 2, cwh[3])
    c.px(10, 2, cwh[1])

    # Back-center scallop
    c.hline(11, 14, 1, cwh[0])
    c.hline(11, 13, 2, wht[6])
    c.px(14, 2, cwh[5])
    c.px(15, 2, cwh[2])
    c.px(16, 2, cwh[1])

    # Back-right scallop
    c.hline(17, 19, 1, cwh[0])
    c.hline(17, 19, 2, cwh[5])
    c.px(20, 2, cwh[0])

    # Inner frost rime transition along back lip
    c.px(6, 3, cwh[3])
    c.px(7, 3, cwh[2])
    c.px(9, 3, mid[6])
    c.px(11, 3, cwh[4])
    c.px(12, 3, cwh[3])
    c.px(15, 3, mid[6])
    c.px(17, 3, cwh[3])
    c.px(18, 3, cwh[4])
    c.px(20, 3, cwh[2])

    # Far-left curled frost scallop
    c.px(3, 3, cwh[0])
    c.px(4, 3, wht[6])
    c.vline(2, 4, 7, cwh[0])
    c.px(3, 4, wht[6])
    c.px(3, 5, wht[6])
    c.px(3, 6, cwh[5])
    c.px(4, 5, cwh[4])
    c.px(4, 6, cwh[3])

    # Far-right curled frost scallop
    c.px(21, 3, cwh[4])
    c.px(22, 3, cwh[0])
    c.px(23, 3, cwh[0])
    c.vline(24, 4, 7, cwh[0])
    c.px(22, 4, cwh[4])
    c.px(23, 4, cwh[4])
    c.px(23, 5, cwh[4])
    c.px(23, 6, cwh[3])
    c.px(22, 5, cwh[5])
    c.px(21, 5, cwh[4])

    # Front-left outer & inner frosted scallops curling toward front stalk cleft
    c.px(3, 7, cwh[5])
    c.px(4, 7, wht[6])
    c.px(5, 7, cwh[4])
    c.px(6, 7, mid[6])
    c.px(5, 8, wht[6])
    c.px(6, 8, cwh[5])
    c.px(7, 8, cwh[3])
    c.px(4, 8, cwh[2])
    c.px(5, 9, cwh[2])
    c.px(6, 9, mid[5])
    c.px(7, 9, cwh[1])

    c.px(9, 8, cwh[3])
    c.px(10, 8, mid[6])
    c.px(12, 8, cwh[2])
    c.px(8, 9, cwh[5])
    c.px(9, 9, wht[6])
    c.px(10, 9, wht[6])
    c.px(11, 9, cwh[5])
    c.px(12, 9, cwh[4])
    c.px(13, 9, cwh[3])
    c.px(8, 10, mid[5])
    c.px(9, 10, cwh[3])
    c.px(10, 10, cwh[4])
    c.px(11, 10, cwh[2])
    c.px(12, 10, mid[5])

    # Front-right frosted scallop curling down into right side of stalk cleft
    c.px(18, 9, cwh[3])
    c.px(19, 9, cwh[5])
    c.px(20, 8, wht[6])
    c.px(21, 8, cwh[5])
    c.px(22, 7, cwh[4])
    c.px(23, 7, cwh[2])
    c.px(19, 10, cwh[2])
    c.px(20, 9, cwh[4])
    c.px(21, 9, cwh[3])
    c.px(22, 8, mid[5])

    # --- EXTERIOR FRONT WALL OF CURLED GREEN LEAF CUP ---
    # Left front puckered leaf belly
    c.px(2, 8, fol[0])
    c.px(3, 8, fol[0])
    c.px(3, 9, fol[0])
    c.px(4, 9, fol[4])
    c.px(4, 10, fol[3])
    c.px(4, 11, fol[0])
    c.px(5, 10, fol[4])
    c.px(6, 10, fol[4])
    c.px(7, 10, fol[2])
    c.px(8, 11, fol[4])
    c.px(9, 11, fol[4])
    c.px(10, 11, fol[3])
    c.px(11, 11, fol[3])
    c.px(12, 11, fol[2])
    c.px(13, 11, fol[1])

    c.px(5, 11, fol[2])
    c.px(6, 11, fol[3])
    c.px(7, 11, fol[1])
    c.px(8, 12, fol[2])
    c.px(9, 12, fol[2])
    c.px(10, 12, fol[2])
    c.px(11, 12, fol[1])
    c.px(12, 12, fol[1])
    c.px(13, 12, fol[1])

    c.px(5, 12, fol[0])
    c.px(6, 12, fol[0])
    c.px(7, 12, fol[0])
    c.hline(8, 13, 13, fol[0])

    # Right front shaded leaf wall
    c.px(23, 8, fol[2])
    c.px(24, 8, fol[0])
    c.px(22, 9, fol[3])
    c.px(23, 9, fol[1])
    c.px(24, 9, fol[0])
    c.px(20, 10, fol[2])
    c.px(21, 10, fol[2])
    c.px(22, 10, fol[1])
    c.px(23, 10, fol[0])
    c.px(20, 11, fol[1])
    c.px(21, 11, fol[1])
    c.px(22, 11, fol[0])
    c.hline(19, 21, 12, fol[0])

    # --- THICK RED STALK EXTENDING FROM THE FRONT ---
    # Emerging out of the front cup sinus (x=13..18, y=9..12)
    c.px(14, 9, red[4])
    c.px(15, 9, red[3])
    c.px(16, 9, mpl[3])
    c.px(17, 9, mpl[0])

    c.px(13, 10, mpl[0])
    c.px(14, 10, pnk[4])
    c.px(15, 10, red[4])
    c.px(16, 10, red[2])
    c.px(17, 10, pnk[4])

    c.px(13, 11, mpl[0])
    c.px(14, 11, red[3])
    c.px(15, 11, red[2])
    c.px(16, 11, mpl[2])
    c.px(17, 11, red[3])

    c.px(14, 12, mpl[0])
    c.px(15, 12, mpl[1])
    c.px(16, 12, mpl[1])
    c.px(17, 12, mpl[2])
    c.px(15, 13, mpl[0])

    # Mid segment (x=18..20, y=9..13)
    c.hline(18, 20, 9, mpl[0])
    c.px(18, 10, red[4])
    c.px(19, 10, red[4])
    c.px(20, 10, pnk[3])
    c.px(18, 11, red[2])
    c.px(19, 11, mpl[3])
    c.px(20, 11, red[3])
    c.px(18, 12, red[1])
    c.px(19, 12, mpl[2])
    c.px(20, 12, red[1])
    c.hline(16, 20, 13, mpl[0])

    # Forefront thick segment (x=21..25, y=10..14)
    c.hline(21, 25, 10, mpl[0])
    c.px(21, 11, red[4])
    c.px(22, 11, pnk[4])
    c.px(23, 11, red[4])
    c.px(24, 11, red[4])
    c.px(25, 11, pnk[3])
    c.px(21, 12, red[2])
    c.px(22, 12, red[3])
    c.px(23, 12, mpl[3])
    c.px(24, 12, red[2])
    c.px(25, 12, red[3])
    c.px(21, 13, mpl[2])
    c.px(22, 13, red[1])
    c.px(23, 13, mpl[1])
    c.px(24, 13, red[1])
    c.px(25, 13, mpl[2])
    c.hline(21, 25, 14, mpl[0])

    # Flared pale rose-cream plucked base tip at front-right (x=26..30, y=10..14)
    c.hline(26, 28, 10, mpl[0])
    c.px(29, 11, pnk[0])
    c.px(26, 11, pnk[4])
    c.px(27, 11, pnk[5])
    c.px(28, 11, wht[5])

    c.px(26, 12, red[3])
    c.px(27, 12, pnk[4])
    c.px(28, 12, pnk[5])
    c.px(29, 12, kin[5])
    c.px(30, 12, pnk[0])

    c.px(26, 13, red[1])
    c.px(27, 13, pnk[2])
    c.px(28, 13, pnk[4])
    c.px(29, 13, pnk[3])
    c.px(30, 13, pnk[0])
    c.hline(26, 29, 14, mpl[0])

    return c.img


def _stamp_outlined_shoot(
    c: SpriteCanvas,
    pixels: list[tuple[int, int, str]],
    outline_hex: str,
    socket_max_y: int = 12,
) -> None:
    grid: dict[tuple[int, int], str] = {}
    for x, y, col in pixels:
        if 0 <= x < c.w and 0 <= y < c.h:
            grid[(x, y)] = col

    outlines: list[tuple[int, int]] = []
    for (x, y) in list(grid.keys()):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < c.w and 0 <= ny < c.h and (nx, ny) not in grid:
                if ny <= socket_max_y or nx < 8 or nx > 23:
                    outlines.append((nx, ny))

    for ox, oy in outlines:
        c.px(ox, oy, outline_hex)
    for (x, y), col in grid.items():
        c.px(x, y, col)


def draw_willow_pollard() -> Image.Image:
    c = SpriteCanvas(32, 32)
    ibu = PALETTE["ibushi"]
    stn = PALETTE["stone"]
    crm = PALETTE["cream"]
    sol = PALETTE["soil"]
    mos = PALETTE["moss"]
    stw = PALETTE["straw"]
    fol = PALETTE["foliage"]
    ink = PALETTE["ink"]

    # --- SOIL PATCH & GROUND CONTACT SHADOW (y=24..30, x=4..27) ---
    c.ellipse(4, 25, 27, 30, fill=sol[0])
    c.hline(9, 22, 30, ink[0])
    c.ellipse(5, 24, 26, 29, fill=sol[2])

    # Top-left lit soil clods & shaded bottom-right earth
    c.hline(7, 14, 25, sol[4])
    c.hline(6, 13, 26, sol[3])
    c.px(7, 26, sol[5])
    c.px(8, 26, sol[4])
    c.px(10, 27, sol[4])
    c.px(11, 28, sol[3])
    c.hline(18, 25, 27, sol[1])
    c.hline(14, 24, 28, sol[1])
    c.hline(8, 23, 29, sol[0])

    # Tiny moss flecks nestled at root collar
    c.px(8, 25, mos[3])
    c.px(9, 25, mos[2])
    c.px(22, 27, mos[2])

    # --- SHORT GRAY TRUNK FLARING INTO THE SOIL (y=17..28, x=6..25) ---
    c.poly(
        [
            (10, 17),
            (21, 17),
            (21, 21),
            (25, 25),
            (24, 27),
            (21, 27),
            (19, 28),
            (16, 27),
            (13, 28),
            (10, 28),
            (7, 27),
            (6, 25),
            (10, 21),
        ],
        fill=ibu[3],
        outline=ibu[0],
    )

    # Root 1: Far-left sunlit flaring root buttress
    c.px(9, 21, ibu[0])
    c.px(8, 22, ibu[0])
    c.px(7, 23, ibu[0])
    c.px(6, 24, ibu[0])
    c.px(6, 25, ibu[0])
    c.px(9, 22, ibu[5])
    c.px(8, 23, ibu[6])
    c.px(9, 23, ibu[5])
    c.px(7, 24, ibu[6])
    c.px(8, 24, ibu[5])
    c.px(7, 25, ibu[5])
    c.px(8, 25, ibu[4])
    c.px(7, 26, ibu[4])
    c.px(8, 26, sol[3])
    c.px(9, 27, sol[2])

    # Root 2: Front-left flaring root ridge
    c.vline(10, 19, 20, ibu[0])
    c.vline(11, 19, 25, ibu[5])
    c.px(10, 24, ibu[5])
    c.px(10, 25, ibu[5])
    c.px(10, 26, ibu[4])
    c.px(10, 27, ibu[3])
    c.vline(12, 19, 26, ibu[4])
    c.px(11, 27, ibu[4])
    c.px(12, 27, ibu[3])
    c.px(11, 28, sol[2])
    c.px(12, 28, sol[2])
    c.vline(13, 19, 26, ibu[3])
    c.vline(14, 20, 25, ibu[2])
    c.px(14, 26, ibu[1])
    c.px(15, 25, ibu[1])
    c.px(15, 26, ibu[0])
    c.px(14, 27, sol[2])
    c.px(15, 27, sol[1])
    c.px(13, 27, ibu[2])
    c.px(13, 28, sol[1])

    # Root 3: Front-right flaring root ridge + dark bark knot hollow
    c.vline(16, 19, 25, ibu[4])
    c.vline(17, 19, 25, ibu[3])
    c.px(17, 26, ibu[3])
    c.px(18, 26, ibu[3])
    c.px(18, 27, ibu[2])
    c.px(19, 28, sol[1])
    c.px(16, 26, ibu[1])
    c.px(16, 27, sol[1])
    c.px(17, 27, sol[1])

    # Gnarled bark hollow at (16..17, 21..23)
    c.px(17, 21, ibu[1])
    c.px(16, 22, ibu[1])
    c.px(17, 22, ibu[0])
    c.px(17, 23, ibu[4])

    c.vline(18, 19, 25, ibu[2])
    c.vline(19, 20, 26, ibu[2])
    c.px(19, 27, ibu[1])
    c.px(20, 25, ibu[1])
    c.px(20, 26, ibu[1])
    c.px(20, 27, sol[1])

    # Root 4: Far-right shaded flaring root buttress
    c.vline(21, 19, 21, ibu[0])
    c.px(22, 22, ibu[0])
    c.px(23, 23, ibu[0])
    c.px(24, 24, ibu[0])
    c.px(25, 25, ibu[0])
    c.px(21, 22, ibu[2])
    c.px(21, 23, ibu[2])
    c.px(22, 23, ibu[2])
    c.px(22, 24, ibu[2])
    c.px(23, 24, ibu[2])
    c.px(23, 25, ibu[1])
    c.px(24, 25, ibu[1])
    c.px(23, 26, ibu[1])
    c.px(24, 26, sol[1])
    c.px(21, 24, ibu[1])
    c.px(22, 25, ibu[1])
    c.px(21, 26, sol[1])
    c.px(22, 26, sol[1])

    # Overhang cast shadow right beneath the broad knobby pollard crown
    c.hline(10, 21, 18, ibu[0])
    c.px(11, 19, ibu[2])
    c.px(12, 19, ibu[2])
    c.hline(13, 20, 19, ibu[1])
    c.px(21, 19, ibu[0])

    # --- BROAD KNOBBY TOP (POLLARD HEAD / BOLLING, y=11..18, x=6..25) ---
    c.ellipse(6, 11, 25, 18, fill=ibu[3], outline=ibu[0])

    # 3/4 Top plane of the pollard crown (callus bark rim + pale weathered wood sockets)
    c.hline(9, 16, 12, ibu[6])
    c.hline(17, 22, 12, ibu[4])
    c.px(7, 13, ibu[6])
    c.px(8, 13, ibu[6])
    c.px(14, 13, ibu[5])
    c.px(23, 13, ibu[3])
    c.px(24, 13, ibu[2])

    # Pale pollard scar wood sockets on the 3/4 top plane
    c.px(8, 14, crm[3])
    c.px(9, 14, stn[5])
    c.px(10, 14, stn[3])

    c.px(11, 13, crm[4])
    c.px(12, 13, stn[5])
    c.px(13, 13, stn[3])

    c.px(15, 13, crm[4])
    c.px(16, 13, stn[5])
    c.px(17, 13, stn[3])

    c.px(18, 13, stn[5])
    c.px(19, 13, crm[3])
    c.px(20, 13, stn[2])

    c.px(21, 14, stn[4])
    c.px(22, 14, crm[2])
    c.px(23, 14, stn[2])

    # Sculpted bulbous front knobs / burls (4 rounded burls across x=6..25)
    # Burl 1 (left)
    c.vline(6, 14, 16, ibu[0])
    c.hline(7, 9, 17, ibu[0])
    c.px(7, 14, ibu[6])
    c.px(8, 14, ibu[5])
    c.px(7, 15, ibu[5])
    c.px(8, 15, ibu[5])
    c.px(9, 15, ibu[4])
    c.px(7, 16, ibu[3])
    c.px(8, 16, ibu[3])
    c.px(9, 16, ibu[2])
    c.px(10, 15, ibu[2])
    c.px(10, 16, ibu[1])
    c.px(10, 17, ibu[0])

    # Burl 2 (front-left)
    c.hline(11, 14, 18, ibu[0])
    c.px(11, 15, ibu[6])
    c.px(12, 15, ibu[6])
    c.px(13, 15, ibu[5])
    c.px(14, 15, ibu[4])
    c.px(11, 16, ibu[5])
    c.px(12, 16, ibu[5])
    c.px(13, 16, ibu[4])
    c.px(14, 16, ibu[3])
    c.px(11, 17, ibu[3])
    c.px(12, 17, ibu[3])
    c.px(13, 17, ibu[2])
    c.px(14, 17, ibu[1])
    c.px(15, 15, ibu[2])
    c.px(15, 16, ibu[1])
    c.px(15, 17, ibu[0])
    c.px(15, 18, ibu[0])

    # Burl 3 (front-right)
    c.hline(16, 19, 18, ibu[0])
    c.px(16, 15, ibu[5])
    c.px(17, 15, ibu[4])
    c.px(18, 15, ibu[4])
    c.px(19, 15, ibu[3])
    c.px(16, 16, ibu[4])
    c.px(17, 16, ibu[3])
    c.px(18, 16, ibu[3])
    c.px(19, 16, ibu[2])
    c.px(16, 17, ibu[2])
    c.px(17, 17, ibu[2])
    c.px(18, 17, ibu[1])
    c.px(19, 17, ibu[1])
    c.px(20, 15, ibu[2])
    c.px(20, 16, ibu[1])
    c.px(20, 17, ibu[0])

    # Burl 4 (right shaded)
    c.vline(25, 14, 16, ibu[0])
    c.hline(21, 24, 17, ibu[0])
    c.px(21, 15, ibu[4])
    c.px(22, 15, ibu[3])
    c.px(23, 15, ibu[2])
    c.px(24, 15, ibu[1])
    c.px(21, 16, ibu[2])
    c.px(22, 16, ibu[2])
    c.px(23, 16, ibu[1])
    c.px(24, 16, ibu[1])

    # --- FIVE FRESH WILLOW SHOOTS BURSTING LIKE A BRUSH ---
    # Shoot 1: Far-left arcing shoot (base x=9, y=14 -> tip x=3, y=5)
    shoot_1 = [
        (9, 14, stw[3]),
        (9, 13, stw[4]),
        (8, 13, fol[4]),
        (8, 12, stw[4]),
        (7, 12, fol[5]),
        (9, 12, fol[3]),
        (7, 11, stw[4]),
        (6, 11, fol[6]),
        (8, 11, fol[4]),
        (6, 10, mos[4]),
        (5, 10, fol[5]),
        (7, 10, fol[3]),
        (5, 9, mos[4]),
        (4, 9, fol[6]),
        (6, 9, fol[4]),
        (4, 8, fol[5]),
        (5, 8, fol[4]),
        (3, 7, fol[6]),
        (4, 7, fol[4]),
        (3, 6, fol[5]),
        (4, 6, fol[3]),
        (3, 5, fol[6]),
    ]

    # Shoot 5: Far-right arcing shoot (base x=22, y=14 -> tip x=28, y=5)
    shoot_5 = [
        (22, 14, stw[2]),
        (22, 13, stw[3]),
        (23, 13, fol[2]),
        (23, 12, stw[3]),
        (22, 12, fol[4]),
        (24, 12, fol[2]),
        (24, 11, stw[3]),
        (23, 11, fol[4]),
        (25, 11, fol[2]),
        (25, 10, mos[3]),
        (24, 10, fol[5]),
        (26, 10, fol[2]),
        (26, 9, mos[3]),
        (25, 9, fol[4]),
        (27, 9, fol[2]),
        (26, 8, fol[4]),
        (27, 8, fol[3]),
        (27, 7, fol[5]),
        (28, 7, fol[2]),
        (27, 6, fol[4]),
        (28, 6, fol[3]),
        (28, 5, fol[5]),
    ]

    # Shoot 2: Inner-left tall shoot (base x=12, y=13 -> tip x=8, y=2)
    shoot_2 = [
        (12, 13, stw[4]),
        (12, 12, stw[4]),
        (11, 12, fol[5]),
        (11, 11, stw[4]),
        (10, 11, fol[6]),
        (12, 11, fol[3]),
        (11, 10, mos[4]),
        (10, 10, fol[5]),
        (10, 9, mos[4]),
        (9, 9, fol[6]),
        (11, 9, fol[3]),
        (10, 8, fol[4]),
        (9, 8, fol[5]),
        (9, 7, mos[4]),
        (8, 7, fol[6]),
        (9, 6, fol[4]),
        (8, 6, fol[5]),
        (9, 5, fol[3]),
        (8, 5, fol[6]),
        (8, 4, fol[5]),
        (9, 4, fol[4]),
        (8, 3, fol[6]),
        (8, 2, fol[5]),
    ]

    # Shoot 4: Inner-right tall shoot (base x=19, y=13 -> tip x=23, y=2)
    shoot_4 = [
        (19, 13, stw[3]),
        (19, 12, stw[3]),
        (20, 12, fol[3]),
        (20, 11, stw[3]),
        (19, 11, fol[5]),
        (21, 11, fol[2]),
        (20, 10, mos[3]),
        (21, 10, fol[3]),
        (21, 9, mos[3]),
        (20, 9, fol[5]),
        (22, 9, fol[2]),
        (21, 8, fol[4]),
        (22, 8, fol[3]),
        (22, 7, mos[3]),
        (21, 7, fol[5]),
        (22, 6, fol[4]),
        (23, 6, fol[2]),
        (22, 5, fol[5]),
        (23, 5, fol[3]),
        (22, 4, fol[5]),
        (23, 4, fol[3]),
        (23, 3, fol[4]),
        (23, 2, fol[5]),
    ]

    # Shoot 3: Center tallest brush shoot (base x=15..16, y=13 -> tip x=15, y=1)
    shoot_3 = [
        (15, 13, stw[4]),
        (16, 13, stw[3]),
        (15, 12, stw[4]),
        (16, 12, fol[3]),
        (14, 12, fol[5]),
        (15, 11, stw[4]),
        (14, 11, fol[6]),
        (16, 11, fol[4]),
        (15, 10, mos[4]),
        (16, 10, fol[3]),
        (15, 9, mos[4]),
        (14, 9, fol[6]),
        (16, 9, fol[4]),
        (15, 8, fol[5]),
        (16, 8, fol[3]),
        (15, 7, mos[4]),
        (14, 7, fol[6]),
        (16, 7, fol[3]),
        (15, 6, fol[5]),
        (16, 6, fol[4]),
        (15, 5, fol[6]),
        (16, 5, fol[3]),
        (15, 4, fol[5]),
        (16, 4, fol[4]),
        (15, 3, fol[6]),
        (16, 3, fol[3]),
        (15, 2, fol[5]),
        (15, 1, fol[6]),
    ]

    _stamp_outlined_shoot(c, shoot_1, fol[0])
    _stamp_outlined_shoot(c, shoot_5, fol[0])
    _stamp_outlined_shoot(c, shoot_2, fol[0])
    _stamp_outlined_shoot(c, shoot_4, fol[0])
    _stamp_outlined_shoot(c, shoot_3, fol[0])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-fallen-sunflower-fork", (32, 16), draw_fallen_sunflower_fork()),
        ("fa-wild-rhubarb-frost-cup", (32, 16), draw_wild_rhubarb_frost_cup()),
        ("fa-willow-pollard", (32, 32), draw_willow_pollard()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()