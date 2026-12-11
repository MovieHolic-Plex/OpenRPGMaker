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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(draw: ImageDraw.ImageDraw, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    draw.point((x, y), fill=color)


def hline(draw: ImageDraw.ImageDraw, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw: ImageDraw.ImageDraw, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw.line([(x, y0), (x, y1)], fill=color)


def rect(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_peapod_spectacle_case() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    grn = PAL["green"]
    yel = PAL["yellow"]
    gls = PAL["glass"]
    shd_dark = PAL["ink"][0]
    shd_soft = PAL["pavement"][0]

    # 1. Opaque contact shadows under both separate objects
    px(d, 15, 9, shd_dark)
    px(d, 14, 10, shd_dark)
    px(d, 6, 11, shd_soft)
    px(d, 7, 11, shd_dark)
    px(d, 12, 11, shd_dark)
    px(d, 13, 11, shd_soft)
    px(d, 8, 12, shd_soft)
    hline(d, 9, 11, 12, shd_dark)
    px(d, 12, 12, shd_soft)

    px(d, 19, 13, shd_soft)
    hline(d, 20, 22, 13, shd_dark)
    px(d, 23, 13, shd_soft)
    px(d, 25, 13, shd_soft)
    hline(d, 26, 28, 13, shd_dark)
    px(d, 29, 13, shd_soft)

    # 2. Closed green pea-pod shaped spectacle case lying flat (x=1..16, y=1..11)
    d.polygon(
        [(6, 1), (13, 1), (15, 3), (16, 4), (16, 6), (15, 8), (13, 10), (11, 11), (8, 11), (6, 10), (4, 8), (4, 5)],
        fill=fol[4],
        outline=fol[0],
    )
    # Crisp outer contour of pod body in foliage[0]
    hline(d, 6, 13, 1, fol[0])
    px(d, 5, 2, fol[0])
    px(d, 14, 2, fol[0])
    px(d, 15, 3, fol[0])
    vline(d, 16, 4, 6, fol[0])
    vline(d, 15, 7, 8, fol[0])
    px(d, 14, 9, fol[0])
    hline(d, 12, 13, 10, fol[0])
    hline(d, 8, 11, 11, fol[0])
    hline(d, 6, 7, 10, fol[0])
    px(d, 5, 9, fol[0])
    vline(d, 4, 7, 8, fol[0])

    # Top 3/4 plane of closed pod: three plump pea-bump domes lit from top-left
    row2 = [5, 6, 5, 5, 6, 5, 5, 4]
    for i, idx in enumerate(row2):
        px(d, 6 + i, 2, fol[idx])

    row3 = [4, 6, 6, 4, 6, 6, 4, 6, 5, 4]
    for i, idx in enumerate(row3):
        px(d, 5 + i, 3, fol[idx])

    row4 = [5, 5, 4, 3, 5, 5, 3, 6, 5, 4, 4]
    for i, idx in enumerate(row4):
        px(d, 5 + i, 4, fol[idx])

    row5 = [4, 4, 3, 4, 4, 4, 3, 5, 4, 4, 3]
    for i, idx in enumerate(row5):
        px(d, 5 + i, 5, fol[idx])

    hline(d, 7, 12, 6, fol[4])
    px(d, 15, 6, fol[2])

    # Closed case split-seam line across front face
    for sx, sy in [(5, 6), (6, 6), (7, 7), (8, 7), (11, 7), (12, 7), (13, 6), (14, 6)]:
        px(d, sx, sy, fol[1])

    # Shaded lower front face of closed pod case (depth below seam)
    px(d, 5, 7, fol[3])
    px(d, 6, 7, fol[2])
    px(d, 13, 7, fol[3])
    px(d, 14, 7, fol[2])

    hline(d, 5, 7, 8, fol[3])
    px(d, 8, 8, fol[2])
    px(d, 11, 8, fol[3])
    hline(d, 12, 13, 8, fol[2])
    px(d, 14, 8, fol[1])

    hline(d, 6, 11, 9, fol[2])
    hline(d, 12, 13, 9, fol[1])
    hline(d, 8, 11, 10, fol[1])

    # Single tiny brass snap clasp centered on the closed seam
    px(d, 9, 7, yel[5])
    px(d, 10, 7, yel[3])
    px(d, 9, 8, yel[1])
    px(d, 10, 8, yel[0])

    # Curly stem & emerald calyx cap at left end of pod
    for cx, cy in [(2, 1), (3, 1), (1, 2), (4, 2), (1, 3), (2, 4), (3, 5), (3, 6)]:
        px(d, cx, cy, grn[0])
    px(d, 2, 2, grn[5])
    px(d, 3, 2, grn[4])
    px(d, 2, 3, grn[2])
    px(d, 3, 3, grn[5])
    px(d, 4, 3, grn[4])
    px(d, 3, 4, grn[4])
    px(d, 4, 4, grn[2])
    px(d, 4, 5, grn[4])
    px(d, 4, 6, grn[2])

    # 3. Pair of round brass spectacles lying folded BESIDE the case (x=18..30, y=3..12)
    # Column x=17 remains completely transparent so spectacles sit cleanly beside the pod
    # Folded temple arms on top plane behind frames (y=3..6)
    hline(d, 20, 26, 3, yel[0])
    px(d, 19, 4, yel[0])
    px(d, 20, 4, yel[4])
    hline(d, 21, 23, 4, yel[3])
    hline(d, 24, 25, 4, yel[2])
    px(d, 26, 4, yel[3])
    px(d, 27, 4, yel[0])

    px(d, 18, 5, yel[0])
    px(d, 19, 5, yel[3])
    hline(d, 20, 21, 5, yel[0])
    hline(d, 22, 23, 5, yel[4])
    hline(d, 24, 25, 5, yel[3])
    hline(d, 26, 27, 5, yel[2])
    px(d, 28, 5, yel[0])

    px(d, 18, 6, yel[0])
    px(d, 19, 6, yel[2])
    px(d, 21, 6, yel[0])
    px(d, 22, 6, yel[2])
    hline(d, 23, 26, 6, yel[0])
    hline(d, 27, 28, 6, yel[3])
    px(d, 29, 6, yel[0])

    # Two round 5x5 brass frames + hinges + arched nose bridge (y=7..12)
    # y=7: top rims
    hline(d, 18, 19, 7, yel[0])
    px(d, 20, 7, yel[5])
    px(d, 21, 7, yel[4])
    px(d, 22, 7, yel[3])
    hline(d, 23, 25, 7, yel[0])
    px(d, 26, 7, yel[5])
    px(d, 27, 7, yel[4])
    px(d, 28, 7, yel[3])
    hline(d, 29, 30, 7, yel[0])

    # y=8: upper glass row + bridge highlight + outer hinges
    px(d, 18, 8, yel[0])
    px(d, 19, 8, yel[4])
    px(d, 20, 8, gls[6])
    px(d, 21, 8, gls[5])
    px(d, 22, 8, gls[4])
    px(d, 23, 8, yel[3])
    px(d, 24, 8, yel[5])
    px(d, 25, 8, yel[3])
    px(d, 26, 8, gls[6])
    px(d, 27, 8, gls[5])
    px(d, 28, 8, gls[4])
    px(d, 29, 8, yel[2])
    px(d, 30, 8, yel[0])

    # y=9: middle glass row + bridge underside
    px(d, 18, 9, yel[0])
    px(d, 19, 9, yel[3])
    px(d, 20, 9, gls[5])
    px(d, 21, 9, gls[4])
    px(d, 22, 9, gls[3])
    px(d, 23, 9, yel[2])
    px(d, 24, 9, yel[0])
    px(d, 25, 9, yel[2])
    px(d, 26, 9, gls[5])
    px(d, 27, 9, gls[4])
    px(d, 28, 9, gls[3])
    px(d, 29, 9, yel[1])
    px(d, 30, 9, yel[0])

    # y=10: lower glass row with open nose notch at x=24
    px(d, 19, 10, yel[2])
    px(d, 20, 10, gls[4])
    px(d, 21, 10, gls[3])
    px(d, 22, 10, gls[2])
    px(d, 23, 10, yel[0])
    px(d, 25, 10, yel[1])
    px(d, 26, 10, gls[4])
    px(d, 27, 10, gls[3])
    px(d, 28, 10, gls[2])
    px(d, 29, 10, yel[0])

    # y=11: lower brass frame rims
    px(d, 19, 11, yel[0])
    px(d, 20, 11, yel[3])
    px(d, 21, 11, yel[2])
    px(d, 22, 11, yel[1])
    px(d, 23, 11, yel[0])

    px(d, 25, 11, yel[0])
    px(d, 26, 11, yel[3])
    px(d, 27, 11, yel[2])
    px(d, 28, 11, yel[1])
    px(d, 29, 11, yel[0])

    # y=12: 3/4 front bottom thickness outline of round frames
    hline(d, 20, 22, 12, yel[0])
    hline(d, 26, 28, 12, yel[0])

    return img


def draw_petal_ballet_slipper_sled() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    wod = PAL["wood"]
    ced = PAL["cedar"]
    pnk = PAL["pink"]
    kin = PAL["kinari"]
    shd_dark = PAL["ink"][0]
    shd_soft = PAL["pavement"][0]

    # 1. Contact shadows under sled runner & ground flower petals
    px(d, 5, 14, shd_soft)
    hline(d, 6, 24, 14, shd_dark)
    px(d, 25, 14, shd_soft)

    px(d, 2, 5, shd_dark)
    px(d, 1, 13, shd_dark)
    px(d, 2, 13, shd_soft)
    px(d, 29, 5, shd_dark)
    hline(d, 28, 29, 14, shd_dark)

    # 2. Small wooden sled in 3/4 top-down view (x=4..28, y=4..13)
    # Far (background) curled runner peeking behind right nose of deck
    px(d, 24, 4, wod[0])
    px(d, 25, 4, wod[3])
    px(d, 23, 5, wod[0])
    px(d, 25, 5, wod[3])
    px(d, 26, 5, wod[0])
    px(d, 25, 6, wod[2])
    px(d, 26, 6, wod[0])

    # Three vertical wooden struts under deck (leaving clean open air gaps between deck and runner)
    for sx in (6, 14, 20):
        vline(d, sx, 11, 12, wod[0])
        px(d, sx + 1, 11, wod[4])
        px(d, sx + 1, 12, wod[3])
        vline(d, sx + 2, 11, 12, wod[0])

    # Wooden slatted top deck (y=5..10, x=4..23)
    rect(d, 4, 5, 23, 9, ced[4])
    hline(d, 5, 22, 5, ced[0])
    vline(d, 4, 6, 9, ced[0])
    vline(d, 23, 6, 9, ced[0])

    # Slatted plank shading & grooves on top deck plane
    hline(d, 5, 8, 6, ced[5])
    px(d, 22, 6, ced[3])

    hline(d, 5, 22, 7, ced[2])
    hline(d, 7, 8, 7, ced[0])
    px(d, 19, 7, ced[0])
    px(d, 22, 7, ced[0])

    hline(d, 5, 8, 8, ced[5])
    px(d, 22, 8, ced[3])
    px(d, 18, 8, wod[2])

    hline(d, 5, 13, 9, ced[4])
    hline(d, 14, 22, 9, ced[3])

    # Front 3/4 board edge thickness of sled deck (y=10)
    px(d, 4, 10, wod[0])
    hline(d, 5, 8, 10, wod[3])
    hline(d, 9, 22, 10, wod[2])
    px(d, 23, 10, wod[0])

    # Near (foreground) runner bar + curled tail + bold gooseneck front curl
    px(d, 4, 12, wod[0])
    px(d, 5, 12, wod[5])
    px(d, 5, 13, wod[0])
    hline(d, 6, 24, 13, wod[4])
    for hx in (7, 15, 21, 24):
        px(d, hx, 13, wod[5])
    px(d, 25, 13, wod[0])

    # Front spiral runner curl (open loop center at x=24..26, y=9..11)
    px(d, 25, 12, wod[5])
    px(d, 26, 12, wod[0])
    px(d, 26, 11, wod[5])
    px(d, 27, 11, wod[0])
    px(d, 27, 10, wod[4])
    px(d, 28, 10, wod[0])
    px(d, 27, 9, wod[5])
    px(d, 28, 9, wod[0])
    px(d, 27, 8, ced[5])
    px(d, 28, 8, wod[0])
    px(d, 25, 7, wod[5])
    px(d, 26, 7, ced[5])
    px(d, 27, 7, wod[0])
    px(d, 24, 8, wod[0])
    px(d, 25, 8, wod[3])

    # 3. Pair of pink ballet slippers with long ribbons sitting on top of sled deck
    # Back pink ballet slipper (x=8..15, y=1..4)
    hline(d, 9, 14, 1, pnk[0])
    px(d, 8, 2, pnk[0])
    px(d, 9, 2, pnk[5])
    px(d, 10, 2, pnk[0])
    px(d, 11, 2, pnk[1])
    px(d, 12, 2, kin[3])
    px(d, 13, 2, pnk[5])
    px(d, 14, 2, pnk[4])
    px(d, 15, 2, pnk[0])

    px(d, 8, 3, pnk[0])
    px(d, 9, 3, pnk[4])
    hline(d, 10, 12, 3, pnk[3])
    px(d, 13, 3, pnk[4])
    px(d, 14, 3, pnk[3])
    px(d, 15, 3, pnk[0])
    hline(d, 9, 14, 4, pnk[0])

    # Front pink ballet slipper (x=10..18, y=4..8)
    hline(d, 11, 17, 4, pnk[0])
    px(d, 10, 5, pnk[0])
    px(d, 11, 5, pnk[5])
    px(d, 12, 5, pnk[0])
    px(d, 13, 5, pnk[1])
    px(d, 14, 5, kin[3])
    hline(d, 15, 16, 5, pnk[5])
    px(d, 17, 5, pnk[4])
    px(d, 18, 5, pnk[0])

    px(d, 10, 6, pnk[0])
    px(d, 11, 6, pnk[4])
    hline(d, 12, 13, 6, pnk[3])
    px(d, 14, 6, pnk[5])
    hline(d, 15, 16, 6, pnk[4])
    px(d, 17, 6, pnk[3])
    px(d, 18, 6, pnk[0])

    px(d, 10, 7, pnk[0])
    hline(d, 11, 12, 7, pnk[2])
    px(d, 13, 7, pnk[3])
    px(d, 14, 7, pnk[2])
    px(d, 15, 7, pnk[3])
    hline(d, 16, 17, 7, pnk[2])
    px(d, 18, 7, pnk[0])
    hline(d, 11, 17, 8, pnk[0])

    # Long flowing pink ribbons trailing across deck and draping over front rail
    # Ribbon 1 (streaming left across back-left of sled)
    px(d, 8, 5, pnk[5])
    px(d, 9, 5, pnk[4])
    px(d, 6, 6, pnk[4])
    px(d, 7, 6, pnk[5])
    px(d, 8, 6, pnk[1])
    px(d, 3, 7, pnk[0])
    px(d, 4, 7, pnk[4])
    px(d, 5, 7, pnk[5])
    px(d, 6, 7, pnk[1])
    px(d, 3, 8, pnk[0])
    px(d, 4, 8, pnk[3])
    px(d, 5, 8, pnk[0])

    # Ribbon 2 (draping down-front across deck planks and over front edge at x=9..10)
    px(d, 9, 7, pnk[5])
    px(d, 8, 8, pnk[4])
    px(d, 9, 8, pnk[5])
    px(d, 10, 8, pnk[1])
    px(d, 8, 9, pnk[1])
    px(d, 9, 9, pnk[5])
    px(d, 10, 9, pnk[4])
    px(d, 8, 10, pnk[0])
    px(d, 9, 10, pnk[4])
    px(d, 10, 10, pnk[3])
    px(d, 11, 10, pnk[0])
    px(d, 9, 11, pnk[5])
    px(d, 10, 11, pnk[0])

    # 4. Scattered pink flower petals around the sled and one on the deck
    # Petal 1: upper-left ground
    px(d, 1, 3, pnk[5])
    px(d, 2, 3, pnk[4])
    px(d, 1, 4, pnk[0])
    px(d, 2, 4, pnk[3])
    px(d, 3, 4, pnk[0])

    # Petal 2: lower-left ground
    px(d, 1, 11, pnk[5])
    px(d, 2, 11, pnk[4])
    px(d, 1, 12, pnk[3])
    px(d, 2, 12, pnk[0])

    # Petal 3: resting on front-right of wooden sled deck
    px(d, 20, 7, pnk[5])
    px(d, 21, 7, pnk[3])
    px(d, 20, 8, pnk[1])

    # Petal 4: upper-right ground
    px(d, 28, 3, pnk[5])
    px(d, 29, 3, pnk[4])
    px(d, 28, 4, pnk[3])
    px(d, 29, 4, pnk[2])
    px(d, 30, 4, pnk[0])

    # Petal 5: lower-right ground beside front curled runner
    px(d, 29, 12, pnk[5])
    px(d, 30, 12, pnk[4])
    px(d, 28, 13, pnk[3])
    px(d, 29, 13, pnk[4])
    px(d, 30, 13, pnk[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-peapod-spectacle-case": (draw_peapod_spectacle_case(), (32, 16)),
        "fa-petal-ballet-slipper-sled": (draw_petal_ballet_slipper_sled(), (32, 16)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()