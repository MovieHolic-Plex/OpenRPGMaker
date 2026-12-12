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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        self.draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_spiral_end(c, x0, y0, saffron, bright=True):
    """Draws a 10x6 rolled saffron spiral front face at (x0..x0+9, y0..y0+5)."""
    top_hi = saffron[5] if bright else saffron[4]
    mid_hi = saffron[4] if bright else saffron[3]
    mid = saffron[3]
    shd = saffron[2]
    crease = saffron[1]
    out = saffron[0]

    # y0 (top arc)
    c.hline(x0 + 2, x0 + 7, y0, out)
    # y0 + 1
    c.hline(x0, x0 + 1, y0 + 1, out)
    c.hline(x0 + 2, x0 + 5, y0 + 1, top_hi)
    c.hline(x0 + 6, x0 + 7, y0 + 1, mid_hi)
    c.hline(x0 + 8, x0 + 9, y0 + 1, out)
    # y0 + 2 (upper spiral curl)
    c.px(x0, y0 + 2, out)
    c.px(x0 + 1, y0 + 2, top_hi)
    c.px(x0 + 2, y0 + 2, mid_hi)
    c.hline(x0 + 3, x0 + 6, y0 + 2, crease)
    c.px(x0 + 7, y0 + 2, mid)
    c.px(x0 + 8, y0 + 2, shd)
    c.px(x0 + 9, y0 + 2, out)
    # y0 + 3 (spiral core)
    c.px(x0, y0 + 3, out)
    c.px(x0 + 1, y0 + 3, mid_hi)
    c.px(x0 + 2, y0 + 3, crease)
    c.hline(x0 + 3, x0 + 5, y0 + 3, top_hi)
    c.px(x0 + 6, y0 + 3, mid)
    c.px(x0 + 7, y0 + 3, crease)
    c.px(x0 + 8, y0 + 3, shd)
    c.px(x0 + 9, y0 + 3, out)
    # y0 + 4 (bottom inner curve)
    c.hline(x0, x0 + 1, y0 + 4, out)
    c.px(x0 + 2, y0 + 4, mid)
    c.hline(x0 + 3, x0 + 5, y0 + 4, shd)
    c.hline(x0 + 6, x0 + 7, y0 + 4, crease)
    c.hline(x0 + 8, x0 + 9, y0 + 4, out)
    # y0 + 5 (bottom arc)
    c.hline(x0 + 2, x0 + 7, y0 + 5, out)


def make_saffron_robe_rolls():
    # 32x16: Three saffron robes rolled in a shallow triangular bundle,
    # wide burgundy cuffs around near ends, one square sleeve unfolded across the top.
    c = Canvas(32, 16)
    saf = PAL["orange"]
    bur = PAL["maple"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow beneath the bundle
    c.px(2, 14, ink[1])
    c.hline(11, 20, 14, ink[0])
    c.px(29, 14, ink[1])
    c.px(2, 15, ink[1])
    c.hline(3, 11, 15, ink[0])
    c.hline(12, 19, 15, ink[1])
    c.hline(20, 28, 15, ink[0])
    c.px(29, 15, ink[1])

    # Deep pocket shadow between bottom two rolls under top roll
    c.hline(10, 21, 12, ink[0])
    c.hline(10, 21, 13, ink[0])

    # 2. Bottom-left roll receding cylinder (x=1..11, y=4..10)
    c.hline(4, 9, 4, saf[0])
    c.px(3, 5, saf[0])
    c.hline(4, 6, 5, saf[5])
    c.hline(7, 9, 5, saf[4])
    c.px(10, 5, saf[0])
    c.px(2, 6, saf[0])
    c.hline(3, 6, 6, saf[5])
    c.hline(7, 9, 6, saf[4])
    c.px(10, 6, saf[3])

    # Left wide burgundy cuff wrapping near end (y=7..10)
    c.px(2, 7, bur[0])
    c.hline(3, 6, 7, bur[4])
    c.hline(7, 9, 7, bur[3])
    c.px(10, 7, bur[2])
    c.px(1, 8, bur[0])
    c.hline(2, 3, 8, bur[3])
    c.hline(4, 7, 8, bur[4])
    c.hline(8, 9, 8, bur[2])
    c.px(10, 8, bur[1])
    c.px(1, 9, bur[0])
    c.hline(2, 3, 9, bur[2])
    c.hline(8, 10, 9, bur[1])
    c.px(1, 10, bur[0])

    # 3. Bottom-right roll receding cylinder (x=20..30, y=4..10)
    c.hline(22, 27, 4, saf[0])
    c.px(21, 5, saf[0])
    c.hline(22, 24, 5, saf[4])
    c.hline(25, 27, 5, saf[3])
    c.px(28, 5, saf[0])
    c.px(21, 6, saf[3])
    c.hline(22, 25, 6, saf[4])
    c.hline(26, 28, 6, saf[3])
    c.px(29, 6, saf[0])

    # Right wide burgundy cuff wrapping near end (y=7..10)
    c.px(21, 7, bur[2])
    c.hline(22, 25, 7, bur[4])
    c.hline(26, 28, 7, bur[3])
    c.px(29, 7, bur[0])
    c.px(21, 8, bur[2])
    c.hline(22, 25, 8, bur[3])
    c.hline(26, 28, 8, bur[2])
    c.px(29, 8, bur[1])
    c.px(30, 8, bur[0])
    c.hline(21, 23, 9, bur[1])
    c.hline(28, 29, 9, bur[1])
    c.px(30, 9, bur[0])
    c.px(30, 10, bur[0])

    # Draw bottom-left and bottom-right spiral saffron ends (y=9..14)
    draw_spiral_end(c, 1, 9, saf, bright=True)
    draw_spiral_end(c, 21, 9, saf, bright=False)

    # 4. Top-center roll body & wide burgundy cuff (x=11..20, y=2..8)
    c.hline(15, 18, 2, saf[0])
    c.hline(15, 17, 3, saf[4])
    c.px(18, 3, saf[3])
    c.px(19, 3, saf[0])
    c.hline(15, 17, 4, saf[4])
    c.hline(18, 19, 4, saf[3])
    c.px(20, 4, saf[0])

    # Center roll wide burgundy cuff (y=5..8)
    c.px(11, 5, bur[0])
    c.hline(12, 16, 5, bur[4])
    c.hline(17, 19, 5, bur[3])
    c.px(20, 5, bur[0])
    c.px(10, 6, bur[0])
    c.hline(11, 12, 6, bur[3])
    c.hline(13, 16, 6, bur[4])
    c.hline(17, 19, 6, bur[2])
    c.px(20, 6, bur[1])
    c.px(21, 6, bur[0])
    c.px(10, 7, bur[0])
    c.hline(11, 13, 7, bur[2])
    c.hline(18, 20, 7, bur[1])
    c.px(21, 7, bur[0])
    c.px(10, 8, bur[0])
    c.px(21, 8, bur[0])

    # Center roll spiral saffron end perched higher (x=11..20, y=7..12) -> shallow triangle
    draw_spiral_end(c, 11, 7, saf, bright=True)

    # 5. One square sleeve unfolded flat across the top plane (x=6..15, y=1..5)
    # Foreshortened 10x5 square in 3/4 view with burgundy cuff border at open left mouth
    c.hline(6, 7, 1, bur[0])
    c.hline(8, 15, 1, saf[0])
    for sy in range(2, 5):
        c.px(6, sy, bur[0])
        c.px(7, sy, bur[4] if sy < 4 else bur[3])
        c.px(8, sy, saf[4])
        c.hline(9, 13, sy, saf[5])
        c.px(14, sy, saf[4])
        c.px(15, sy, saf[2])  # crease joining top roll
    # Subtle diagonal cloth fold inside the square sleeve
    c.px(11, 3, saf[4])
    c.px(10, 4, saf[4])
    c.px(12, 4, saf[3])
    # Crisp straight square bottom hem of sleeve at y=5 + subtle cast shadow at y=6
    c.hline(6, 7, 5, bur[0])
    c.hline(8, 14, 5, saf[0])
    c.px(15, 5, saf[1])
    c.hline(7, 10, 6, saf[2])  # slight contact shade onto left roll top
    c.hline(11, 14, 6, bur[2])  # slight contact shade onto center burgundy cuff

    return c.img


def make_lamp_lighter_statue():
    # 32x48: Limestone attendant statue leans from a square plinth to tip a stout pitcher
    # over a knee-high lamp, leaving a clear gap beneath the outstretched arm.
    c = Canvas(32, 48)
    stn = PAL["stone"]
    cha = PAL["cha"]
    lmp = PAL["ibushi"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    ink = PAL["ink"]

    # 1. Ground contact shadows (leaving x=17..20 completely transparent for the clear gap)
    c.px(1, 45, ink[1])
    c.px(2, 46, ink[1])
    c.hline(3, 15, 46, ink[0])
    c.px(16, 46, ink[1])

    c.px(30, 45, ink[1])
    c.px(21, 46, ink[1])
    c.hline(22, 29, 46, ink[0])
    c.px(30, 46, ink[1])

    # 2. Square limestone plinth (x=1..16, y=34..45)
    # Top square plane in 3/4 view (y=34..38)
    c.hline(3, 14, 34, stn[0])
    c.px(2, 35, stn[0])
    c.hline(3, 10, 35, stn[6])
    c.hline(11, 14, 35, stn[5])
    c.px(15, 35, stn[0])

    for py in (36, 37):
        c.px(2, py, stn[0])
        c.hline(3, 9, py, stn[5])
        c.hline(10, 13, py, stn[4])
        c.px(14, py, stn[3])
        c.px(15, py, stn[0])

    # Front lip of plinth top plane
    c.px(2, 38, stn[0])
    c.hline(3, 10, 38, stn[6])
    c.hline(11, 14, 38, stn[4])
    c.px(15, 38, stn[0])

    # Plinth front face (y=39..45)
    c.px(2, 39, stn[0])
    c.hline(3, 14, 39, stn[1])
    c.px(15, 39, stn[0])

    for py in range(40, 44):
        c.px(2, py, stn[0])
        c.px(3, py, stn[4])
        c.px(4, py, stn[2])
        c.hline(5, 11, py, stn[3])
        c.px(12, py, stn[1])
        c.hline(13, 14, py, stn[2])
        c.px(15, py, stn[0])
    # Carved relief panel detail on front of plinth
    c.hline(6, 10, 41, stn[4])
    c.hline(7, 9, 42, stn[2])

    # Stepped plinth base molding (y=44..45)
    c.px(1, 44, stn[0])
    c.hline(2, 9, 44, stn[5])
    c.hline(10, 13, 44, stn[3])
    c.hline(14, 15, 44, stn[2])
    c.px(16, 44, stn[0])
    c.hline(1, 16, 45, stn[0])

    # 3. Knee-high temple lamp on the right (x=21..30, y=26..45)
    # Top oil basin in 3/4 view (y=26..31)
    c.hline(23, 28, 26, lmp[0])
    c.hline(21, 22, 27, lmp[0])
    c.hline(23, 25, 27, lmp[6])
    c.hline(26, 28, 27, lmp[4])
    c.hline(29, 30, 27, lmp[0])

    c.px(21, 28, lmp[0])
    c.px(22, 28, lmp[5])
    c.px(23, 28, lmp[1])
    c.hline(24, 26, 28, yel[4])  # glowing golden oil pool
    c.px(25, 28, yel[5])  # bright wick highlight
    c.px(27, 28, org[3])
    c.px(28, 28, lmp[2])
    c.px(29, 28, lmp[3])
    c.px(30, 28, lmp[0])

    c.px(21, 29, lmp[0])
    c.hline(22, 24, 29, lmp[5])
    c.hline(25, 27, 29, lmp[4])
    c.hline(28, 29, 29, lmp[2])
    c.px(30, 29, lmp[0])

    c.px(22, 30, lmp[0])
    c.hline(23, 25, 30, lmp[3])
    c.hline(26, 28, 30, lmp[1])
    c.px(29, 30, lmp[0])

    c.px(23, 31, lmp[0])
    c.hline(24, 25, 31, lmp[4])
    c.hline(26, 27, 31, lmp[2])
    c.px(28, 31, lmp[0])

    # Lamp pillar shaft (y=32..40)
    for ly in range(32, 41):
        if ly == 36:
            c.px(23, ly, lmp[0])
            c.hline(24, 25, ly, lmp[5])
            c.hline(26, 27, ly, lmp[3])
            c.px(28, ly, lmp[0])
        else:
            c.px(24, ly, lmp[0])
            c.px(25, ly, lmp[4])
            c.px(26, ly, lmp[2])
            c.px(27, ly, lmp[0])

    # Stepped lamp base (y=41..45)
    c.px(22, 41, lmp[0])
    c.hline(23, 25, 41, lmp[5])
    c.hline(26, 28, 41, lmp[3])
    c.px(29, 41, lmp[0])

    c.px(21, 42, lmp[0])
    c.hline(22, 25, 42, lmp[5])
    c.hline(26, 29, 42, lmp[3])
    c.px(30, 42, lmp[0])

    for ly in (43, 44):
        c.px(21, ly, lmp[0])
        c.hline(22, 25, ly, lmp[3])
        c.hline(26, 29, ly, lmp[1])
        c.px(30, ly, lmp[0])
    c.hline(21, 30, 45, lmp[0])

    # 4. Leaning Limestone Attendant Statue (y=2..37)
    # Feet & lower robe hem planted inside the square plinth top plane (y=35..37)
    c.hline(10, 13, 37, stn[2])  # contact cast shadow on plinth top
    c.px(5, 36, stn[0])
    c.hline(6, 7, 36, stn[5])
    c.px(8, 36, stn[1])
    c.hline(9, 10, 36, stn[4])
    c.px(11, 36, stn[0])
    c.hline(6, 7, 37, stn[0])
    c.hline(9, 10, 37, stn[0])

    # Lower draped robe / skirt leaning gradually right as it rises (y=23..35)
    skirt_rows = [
        # (y, x_left, x_right)
        (35, 5, 11),
        (34, 5, 11),
        (33, 5, 11),
        (32, 5, 11),
        (31, 5, 12),
        (30, 5, 12),
        (29, 5, 12),
        (28, 5, 12),
        (27, 5, 12),
        (26, 5, 13),
        (25, 6, 13),
        (24, 6, 13),
        (23, 6, 13),
    ]
    for sy, xl, xr in skirt_rows:
        c.px(xl, sy, stn[0])
        c.px(xl + 1, sy, stn[5])
        c.px(xl + 2, sy, stn[4])
        if xr - xl >= 6:
            c.px(xl + 3, sy, stn[2] if sy % 3 != 0 else stn[3])  # carved robe fold
            c.px(xl + 4, sy, stn[4] if sy < 30 else stn[3])
        if xr - xl >= 7:
            c.px(xl + 5, sy, stn[2])
        if xr - xl >= 8:
            c.px(xl + 6, sy, stn[1])
        c.px(xr - 1, sy, stn[1] if sy > 28 else stn[2])
        c.px(xr, sy, stn[0])
    # Highlight along upper-left hip ridge
    c.vline(7, 24, 29, stn[6])

    # Carved waist sash (y=21..22, x=6..14)
    c.px(6, 21, stn[0])
    c.hline(7, 10, 21, stn[6])
    c.hline(11, 12, 21, stn[4])
    c.px(13, 21, stn[3])
    c.px(14, 21, stn[0])

    c.px(6, 22, stn[0])
    c.hline(7, 10, 22, stn[3])
    c.hline(11, 13, 22, stn[2])
    c.px(14, 22, stn[0])

    # Leaning torso & tucked near arm (y=13..20, x=6..15)
    # y=20 (under tucked forearm)
    c.px(6, 20, stn[0])
    c.hline(7, 11, 20, stn[1])
    c.hline(12, 13, 20, stn[2])
    c.px(14, 20, stn[0])

    # y=18..19 (tucked left forearm across chest)
    c.px(6, 19, stn[0])
    c.hline(7, 11, 19, stn[4])
    c.hline(12, 13, 19, stn[3])
    c.px(14, 19, stn[0])

    c.px(6, 18, stn[0])
    c.hline(7, 11, 18, stn[6])
    c.hline(12, 13, 18, stn[5])
    c.px(14, 18, stn[2])

    # y=15..17 (upper chest, diagonal monastic lapel, left upper arm)
    c.px(6, 17, stn[0])
    c.hline(7, 8, 17, stn[5])
    c.px(9, 17, stn[2])
    c.hline(10, 12, 17, stn[4])
    c.px(13, 17, stn[2])
    c.px(14, 17, stn[3])

    c.px(6, 16, stn[0])
    c.hline(7, 9, 16, stn[5])
    c.px(10, 16, stn[4])
    c.px(11, 16, stn[2])  # lapel crease
    c.hline(12, 13, 16, stn[4])

    c.px(7, 15, stn[0])
    c.hline(8, 10, 15, stn[6])
    c.px(11, 15, stn[5])
    c.px(12, 15, stn[2])
    c.px(13, 15, stn[5])

    # Shoulders top plane (y=13..14)
    c.px(7, 14, stn[0])
    c.hline(8, 11, 14, stn[6])
    c.hline(12, 13, 14, stn[5])

    c.hline(8, 10, 13, stn[0])
    c.hline(11, 14, 13, stn[5])

    # Outstretched right arm reaching across to tip the pitcher (x=14..21, y=13..18)
    # Note: everything below y=18 in x=15..20 remains transparent alpha=0!
    c.hline(15, 19, 13, stn[0])
    c.hline(14, 17, 14, stn[6])
    c.hline(18, 19, 14, stn[5])
    c.px(20, 14, stn[0])

    c.hline(14, 17, 15, stn[5])
    c.hline(18, 20, 15, stn[4])  # carved stone hand gripping pitcher handle
    c.px(21, 15, stn[0])

    c.hline(14, 17, 16, stn[3])  # hanging temple sleeve cuff
    c.px(18, 16, stn[2])
    c.hline(19, 20, 16, stn[0])

    c.hline(15, 17, 17, stn[2])
    c.px(18, 17, stn[0])
    c.hline(15, 17, 18, stn[0])  # crisp bottom outline above the clear gap

    # Attendant Head & Serene Topknot leaning right (x=9..16, y=2..12)
    c.hline(11, 12, 2, stn[0])
    c.px(10, 3, stn[0])
    c.px(11, 3, stn[6])
    c.px(12, 3, stn[4])
    c.px(13, 3, stn[0])
    c.px(10, 4, stn[0])
    c.hline(11, 12, 4, stn[2])
    c.px(13, 4, stn[0])

    c.hline(10, 14, 5, stn[0])
    c.px(9, 6, stn[0])
    c.hline(10, 12, 6, stn[6])
    c.hline(13, 14, 6, stn[5])
    c.px(15, 6, stn[0])

    c.px(9, 7, stn[0])
    c.hline(10, 11, 7, stn[5])
    c.hline(12, 14, 7, stn[6])
    c.px(15, 7, stn[4])
    c.px(16, 7, stn[0])

    c.px(9, 8, stn[0])
    c.px(10, 8, stn[4])
    c.px(11, 8, stn[2])
    c.hline(12, 14, 8, stn[5])
    c.px(15, 8, stn[4])
    c.px(16, 8, stn[0])

    c.px(9, 9, stn[0])
    c.px(10, 9, stn[5])
    c.px(11, 9, stn[4])
    c.px(12, 9, stn[1])  # serene downcast near eye
    c.hline(13, 14, 9, stn[5])
    c.px(15, 9, stn[1])  # downcast far eye
    c.px(16, 9, stn[0])

    c.px(9, 10, stn[0])
    c.px(10, 10, stn[3])
    c.hline(11, 12, 10, stn[5])
    c.px(13, 10, stn[4])
    c.px(14, 10, stn[6])  # nose highlight
    c.px(15, 10, stn[3])
    c.px(16, 10, stn[0])

    c.px(10, 11, stn[0])
    c.px(11, 11, stn[3])
    c.hline(12, 14, 11, stn[4])
    c.px(15, 11, stn[2])
    c.px(16, 11, stn[0])

    c.px(10, 12, stn[0])
    c.hline(11, 12, 12, stn[4])
    c.hline(13, 14, 12, stn[1])
    c.px(15, 12, stn[0])

    # 5. Tipped Stout Pitcher held over the knee-high lamp (x=20..28, y=13..21)
    c.hline(21, 23, 13, cha[0])  # upper handle loop
    c.px(20, 14, cha[0])
    c.px(21, 14, cha[6])
    c.px(22, 14, cha[5])
    c.hline(23, 25, 14, cha[0])

    c.px(21, 15, cha[0])
    c.hline(22, 23, 15, cha[7])
    c.hline(24, 25, 15, cha[5])
    c.px(26, 15, cha[0])

    c.px(20, 16, cha[0])
    c.px(21, 16, cha[6])
    c.hline(22, 23, 16, cha[7])
    c.hline(24, 25, 16, cha[5])
    c.px(26, 16, cha[4])
    c.px(27, 16, cha[0])

    c.px(20, 17, cha[0])
    c.px(21, 17, cha[5])
    c.hline(22, 24, 17, cha[6])
    c.px(25, 17, cha[4])
    c.px(26, 17, cha[3])
    c.hline(27, 28, 17, cha[0])

    c.px(20, 18, cha[0])
    c.px(21, 18, cha[4])
    c.hline(22, 24, 18, cha[5])
    c.px(25, 18, cha[3])
    c.px(26, 18, cha[6])  # tilted spout rim
    c.px(27, 18, cha[4])
    c.px(28, 18, cha[0])

    c.px(20, 19, cha[0])
    c.hline(21, 22, 19, cha[3])
    c.hline(23, 24, 19, cha[4])
    c.px(25, 19, cha[2])
    c.px(26, 19, cha[1])  # dark pouring spout opening
    c.px(27, 19, cha[3])
    c.px(28, 19, cha[0])

    c.px(21, 20, cha[0])
    c.hline(22, 24, 20, cha[2])
    c.px(25, 20, cha[0])
    c.px(26, 20, cha[1])
    c.px(27, 20, cha[0])

    c.hline(22, 26, 21, cha[0])

    return c.img


def make_mooncake_press_chest():
    # 32x32: Low dark lacquer chest stands open with a single scalloped golden mooncake
    # filling its square tray and a matching flower hollow in the raised lid.
    c = Canvas(32, 32)
    lac = PAL["darkwood"]
    gld = PAL["orange"]
    brs = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow beneath low chest (y=29..30)
    c.px(2, 29, ink[1])
    c.hline(8, 23, 29, ink[0])
    c.px(29, 29, ink[1])
    c.px(2, 30, ink[1])
    c.hline(3, 28, 30, ink[0])
    c.px(29, 30, ink[1])

    # 2. Raised Open Lid at the back (x=3..28, y=1..14)
    # Top thickness plane of open lid (y=1..2)
    c.hline(4, 13, 1, lac[0])
    c.hline(14, 17, 1, brs[0])  # upper brass catch tab outline
    c.hline(18, 27, 1, lac[0])

    c.px(3, 2, lac[0])
    c.hline(4, 13, 2, lac[5])
    c.hline(14, 15, 2, brs[4])
    c.hline(16, 17, 2, brs[3])
    c.hline(18, 27, 2, lac[4])
    c.px(28, 2, lac[0])

    # Lid inner face wooden frame (y=3..13)
    c.px(3, 3, lac[0])
    c.hline(4, 13, 3, lac[1])
    c.hline(14, 17, 3, brs[0])
    c.hline(18, 27, 3, lac[1])
    c.px(28, 3, lac[0])

    for ly in range(4, 14):
        c.px(3, ly, lac[0])
        c.hline(4, 5, ly, lac[4])
        c.hline(6, 14, ly, lac[3])
        c.hline(15, 25, ly, lac[3] if ly < 9 else lac[2])
        c.hline(26, 27, ly, lac[2])
        c.px(28, ly, lac[0])

    # Brass hinges connecting lid to lower square tray (y=13..14)
    c.hline(3, 28, 14, lac[0])
    for hx in (6, 24):
        c.hline(hx, hx + 1, 13, brs[0])
        c.px(hx, 14, brs[4])
        c.px(hx + 1, 14, brs[2])

    # Matching 8-petal scalloped flower hollow carved into the raised lid (x=9..22, y=4..12)
    # Concave lighting: top/left inner cliff walls dark (lac[0..1]), bottom/right inner rims bright (lac[4..5])
    hollow_spans = {
        4: [(12, 14), (17, 19)],
        5: [(10, 21)],
        6: [(9, 22)],
        7: [(9, 22)],
        8: [(10, 21)],  # side scallop pinch
        9: [(9, 22)],
        10: [(9, 22)],
        11: [(10, 21)],
        12: [(12, 14), (17, 19)],
    }
    for hy, spans in hollow_spans.items():
        for sx0, sx1 in spans:
            for hx in range(sx0, sx1 + 1):
                is_top = hy <= 5 or (hy == 6 and (hx <= 10 or hx >= 21))
                is_left = hx <= sx0 + 1
                is_bot = hy >= 11 or (hy == 10 and (hx <= 10 or hx >= 21))
                is_right = hx >= sx1 - 1
                if is_top or is_left:
                    col = lac[0]
                elif is_bot or is_right:
                    col = lac[5] if (is_bot and is_right) else lac[4]
                else:
                    col = lac[1] if (hx + hy) % 2 == 0 else lac[2]
                c.px(hx, hy, col)

    # Carved petal ribs & central flower boss cavity inside the lid's flower hollow
    c.hline(14, 17, 6, lac[0])
    c.vline(12, 7, 9, lac[0])
    c.vline(19, 7, 9, lac[2])
    c.px(15, 7, lac[4])
    c.px(16, 7, lac[4])
    c.px(14, 8, lac[0])
    c.px(15, 8, lac[0])
    c.px(16, 8, lac[3])
    c.px(17, 8, lac[4])
    c.px(15, 9, lac[3])
    c.px(16, 9, lac[4])

    # 3. Horizontal Square Tray Top Plane (x=2..29, y=15..23)
    for ty in range(15, 23):
        c.px(2, ty, lac[0])
        c.px(3, ty, lac[5])
        c.hline(4, 5, ty, lac[4])
        # Dark recessed square tray interior corners (x=6..25)
        c.px(6, ty, lac[0])
        c.hline(7, 24, ty, lac[1])
        c.px(25, ty, lac[2])
        c.hline(26, 27, ty, lac[3])
        c.px(28, ty, lac[2])
        c.px(29, ty, lac[0])

    # Crisp square inner border of tray at y=15 and y=22 so square tray shape reads clearly
    c.hline(6, 25, 15, lac[0])
    c.hline(6, 25, 22, lac[0])

    # Glossy front rim of square tray (y=23)
    c.px(2, 23, lac[0])
    c.hline(3, 13, 23, lac[5])
    c.hline(14, 17, 23, brs[4])
    c.hline(18, 27, 23, lac[4])
    c.px(28, 23, lac[3])
    c.px(29, 23, lac[0])

    # 4. Single Scalloped Golden Mooncake filling the square tray (x=7..24, y=13..22)
    # 8-petal scalloped flower silhouette matching the lid hollow above!
    # y=13 (top two scalloped petals rising slightly above back tray rim)
    c.hline(12, 14, 13, gld[0])
    c.hline(17, 19, 13, gld[0])

    # y=14
    c.hline(10, 11, 14, gld[0])
    c.hline(12, 14, 14, gld[5])
    c.hline(15, 16, 14, gld[0])  # top scallop notch
    c.hline(17, 19, 14, gld[4])
    c.hline(20, 21, 14, gld[0])

    # y=15
    c.hline(8, 9, 15, gld[0])
    c.hline(10, 14, 15, gld[5])
    c.hline(15, 16, 15, gld[4])
    c.hline(17, 21, 15, gld[4])
    c.hline(22, 23, 15, gld[0])

    # y=16 (upper side scalloped petals bulge to x=7..24)
    c.px(7, 16, gld[0])
    c.hline(8, 10, 16, gld[5])
    c.hline(11, 20, 16, gld[2])  # embossed recessed ring
    c.hline(21, 23, 16, gld[3])
    c.px(24, 16, gld[0])

    # y=17 (side scallop pinch to x=8..23)
    c.px(8, 17, gld[0])
    c.hline(9, 10, 17, gld[5])
    c.px(11, 17, gld[2])
    c.hline(12, 19, 17, gld[4])
    c.px(20, 17, gld[2])
    c.hline(21, 22, 17, gld[3])
    c.px(23, 17, gld[0])

    # y=18 (lower side scalloped petals bulge to x=7..24)
    c.px(7, 18, gld[0])
    c.hline(8, 10, 18, gld[4])
    c.hline(11, 20, 18, gld[2])  # embossed recessed ring
    c.hline(21, 23, 18, gld[3])
    c.px(24, 18, gld[0])

    # Embossed central golden flower motif on top of the mooncake (x=13..18, y=16..18)
    c.hline(14, 15, 16, gld[5])
    c.hline(16, 17, 16, gld[4])
    c.px(13, 17, gld[5])
    c.px(14, 17, gld[5])
    c.px(15, 17, gld[2])  # flower center stamp
    c.px(16, 17, gld[2])
    c.px(17, 17, gld[4])
    c.px(18, 17, gld[4])
    c.hline(14, 15, 18, gld[4])
    c.hline(16, 17, 18, gld[3])

    # y=19 (front scalloped crown rim of mooncake top face)
    c.px(7, 19, gld[0])
    c.hline(8, 11, 19, gld[4])
    c.hline(12, 14, 19, gld[5])
    c.hline(15, 16, 19, gld[3])  # front scallop dip
    c.hline(17, 19, 19, gld[4])
    c.hline(20, 23, 19, gld[3])
    c.px(24, 19, gld[0])

    # y=20..22 (plump fluted baked front side wall of the mooncake inside tray)
    c.px(8, 20, gld[0])
    c.hline(9, 10, 20, gld[3])
    c.px(11, 20, gld[1])  # vertical scallop flute crease
    c.hline(12, 14, 20, gld[4])
    c.hline(15, 16, 20, gld[1])  # center scallop flute crease
    c.hline(17, 19, 20, gld[3])
    c.px(20, 20, gld[1])  # right scallop flute crease
    c.hline(21, 22, 20, gld[2])
    c.px(23, 20, gld[0])

    c.hline(8, 10, 21, gld[0])
    c.px(11, 21, gld[0])
    c.hline(12, 14, 21, gld[3])
    c.hline(15, 16, 21, gld[0])
    c.hline(17, 19, 21, gld[2])
    c.px(20, 21, gld[0])
    c.hline(21, 23, 21, gld[0])

    c.hline(12, 14, 22, gld[0])
    c.hline(17, 19, 22, gld[0])

    # 5. Low Dark Lacquer Chest Front Face, Brass Lock Plate & Bracket Feet (y=24..29)
    # y=24
    c.px(2, 24, lac[0])
    c.hline(3, 13, 24, lac[2])
    c.px(14, 24, brs[0])
    c.px(15, 24, brs[4])
    c.px(16, 24, brs[3])
    c.px(17, 24, brs[0])
    c.hline(18, 28, 24, lac[1])
    c.px(29, 24, lac[0])

    # y=25
    c.px(2, 25, lac[0])
    c.hline(3, 5, 25, lac[4])
    c.hline(6, 13, 25, lac[3])
    c.px(14, 25, brs[0])
    c.px(15, 25, brs[3])
    c.px(16, 25, lac[0])  # keyhole
    c.px(17, 25, brs[0])
    c.hline(18, 25, 25, lac[2])
    c.hline(26, 28, 25, lac[2])
    c.px(29, 25, lac[0])

    # y=26
    c.px(2, 26, lac[0])
    c.hline(3, 5, 26, lac[3])
    c.hline(6, 13, 26, lac[2])
    c.hline(14, 17, 26, brs[0])
    c.hline(18, 25, 26, lac[1])
    c.hline(26, 28, 26, lac[2])
    c.px(29, 26, lac[0])

    # y=27 (bottom apron molding)
    c.px(2, 27, lac[0])
    c.hline(3, 15, 27, lac[3])
    c.hline(16, 28, 27, lac[1])
    c.px(29, 27, lac[0])

    # y=28..29 (low bracket feet on left & right)
    c.px(2, 28, lac[0])
    c.hline(3, 6, 28, lac[2])
    c.px(7, 28, lac[0])
    c.hline(8, 23, 28, lac[0])
    c.px(24, 28, lac[0])
    c.hline(25, 28, 28, lac[1])
    c.px(29, 28, lac[0])

    c.hline(3, 7, 29, lac[0])
    c.hline(24, 28, 29, lac[0])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-saffron-robe-rolls", (32, 16), make_saffron_robe_rolls()),
        ("fa-temple-lamp-lighter-statue", (32, 48), make_lamp_lighter_statue()),
        ("fa-temple-mooncake-press-chest", (32, 32), make_mooncake_press_chest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()