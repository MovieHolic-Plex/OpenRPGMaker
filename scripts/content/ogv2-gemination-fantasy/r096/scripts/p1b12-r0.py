import os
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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), c)

    def pxs(self, points, c):
        for x, y in points:
            self.px(x, y, c)

    def hline(self, x0, x1, y, c):
        if x0 > x1:
            x0, x1 = x1, x0
        if 0 <= y < self.h:
            x0 = max(0, x0)
            x1 = min(self.w - 1, x1)
            if x0 <= x1:
                self.draw.line([(x0, y), (x1, y)], fill=c)

    def vline(self, x, y0, y1, c):
        if y0 > y1:
            y0, y1 = y1, y0
        if 0 <= x < self.w:
            y0 = max(0, y0)
            y1 = min(self.h - 1, y1)
            if y0 <= y1:
                self.draw.line([(x, y0), (x, y1)], fill=c)

    def rect(self, x0, y0, x1, y1, c):
        self.draw.rectangle([x0, y0, x1, y1], fill=c)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)

    def row_colors(self, x0, y, colors):
        for i, c in enumerate(colors):
            if c is not None:
                self.px(x0 + i, y, c)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_paired_maple_leaf_bud():
    c = SpriteCanvas(32, 16)

    # Soil & ground contact shadow colors
    S0 = col("darkwood", 0)  # #140c14 contact shadow
    S1 = col("soil", 0)      # #2a1a24 soil outline / deep crevice
    S2 = col("soil", 1)      # #44282a dark soil front face
    S3 = col("soil", 2)      # #604034 mid soil clod
    S4 = col("soil", 3)      # #7e5c44 lit top soil plane
    S5 = col("soil", 4)      # #9c7a5a pebble speck

    # Short brown stem colors
    W0 = col("wood", 0)      # #1e1420 stem outline
    W1 = col("wood", 2)      # #4a2e2c shaded right stem
    W2 = col("wood", 4)      # #7e5536 mid brown stem
    W3 = col("wood", 5)      # #9b6f44 lit left stem

    # Scarlet maple leaf colors
    M0 = col("maple", 0)     # #2c1024 deep shadow outline
    R0 = col("red", 0)       # #3a1030 lit-side scarlet outline
    R1 = col("red", 1)       # #641a30 curled front leaf thickness
    R2 = col("red", 2)       # #8e2a30 shaded scarlet / vein groove
    R3 = col("red", 3)       # #b84434 main rich scarlet blade
    R4 = col("red", 4)       # #d86a44 sunlit top-left lobe plane
    R5 = col("red", 5)       # #ee9a6a bright ridge / tip catchlight

    # 1. Soft opaque contact shadows under spreading leaves
    c.hline(3, 13, 12, S0)
    c.hline(2, 12, 13, S0)
    c.hline(3, 7, 14, S0)
    c.hline(19, 29, 13, S0)
    c.hline(20, 29, 14, S0)
    c.hline(25, 29, 15, S0)

    # 2. Central mound of dark soil (3/4 top plane + lumpy front clod face)
    c.poly(
        [(12, 5), (19, 5), (23, 8), (24, 11), (22, 14), (18, 15), (13, 15), (9, 14), (7, 11), (8, 8)],
        fill=S2,
        outline=S1,
    )
    c.hline(12, 19, 5, S1)
    c.row_colors(10, 6, [S1, S3, S4, S4, S3, S3, S2, S3, S3, S2, S2, S1])
    c.row_colors(8, 7, [S1, S3, S4, S5, S4, S3, S3, S2, S2, S3, S2, S2, S2, S1, S1])
    c.hline(8, 23, 8, S2)
    c.hline(7, 24, 9, S2)
    # Visible front soil clods between the two parted leaves
    c.row_colors(10, 9, [S3, S4, S4, S3, S2, S2, S3, S3, S2, S2, S2])
    c.row_colors(9, 10, [S2, S3, S4, S5, S4, S3, S2, S3, S4, S3, S2, S2, S1])
    c.row_colors(8, 11, [S1, S2, S3, S4, S3, S2, S1, S2, S3, S3, S2, S2, S1, S2, S1])
    c.row_colors(8, 12, [S1, S1, S2, S3, S3, S2, S2, S1, S2, S3, S2, S1, S1, S1, S1])
    c.row_colors(9, 13, [S0, S1, S2, S2, S3, S2, S2, S2, S2, S1, S2, S1, S0, S0])
    c.row_colors(10, 14, [S0, S1, S1, S2, S2, S1, S2, S2, S1, S1, S0, S0])
    c.row_colors(12, 15, [S0, S0, S1, S1, S0, S1, S0, S0])

    # 3. Left broad 5-lobed scarlet maple leaf (x=1..14, y=1..13)
    c.poly(
        [(4, 1), (11, 2), (13, 4), (14, 7), (12, 10), (11, 12), (8, 11), (3, 13), (3, 10), (6, 8), (1, 5), (5, 4)],
        fill=R3,
    )
    c.row_colors(4, 1, [R0, R0])
    c.row_colors(4, 2, [R0, R5, R4, R0, None, None, R0, R0])
    c.row_colors(4, 3, [R0, R4, R4, R3, R0, R0, R4, R3, R0])
    c.row_colors(3, 4, [R0, R0, M0, R0, R4, R4, R2, R3, R3, R2, R0])
    c.row_colors(1, 5, [R0, R0, R5, R4, R4, R4, R3, R3, R3, R2, R3, R2, R2, R0])
    c.row_colors(2, 6, [R0, R4, R4, R2, R3, R4, R2, R3, R3, R2, R2, R2, W0])
    c.row_colors(3, 7, [M0, R3, R3, R3, R3, R3, R3, R2, R3, R2, R2, W2])
    c.row_colors(5, 8, [M0, R0, R4, R3, R2, R3, R3, R2, M0])
    c.row_colors(4, 9, [R0, R4, R4, R3, R2, R3, R3, R3, R2, M0])
    c.row_colors(3, 10, [R0, R5, R4, R3, R3, R3, R2, R3, R3, R1, M0])
    c.row_colors(3, 11, [R0, R3, R3, R1, M0, None, M0, R3, R1, M0])
    c.row_colors(2, 12, [R0, R3, R1, M0, None, None, None, None, M0, M0])
    c.row_colors(2, 13, [M0, M0])

    # 4. Right broad 5-lobed scarlet maple leaf (x=17..30, y=2..14)
    c.poly(
        [(20, 3), (27, 2), (26, 5), (30, 6), (28, 8), (25, 9), (28, 11), (29, 14), (24, 12), (20, 13), (18, 10), (17, 7), (18, 5)],
        fill=R3,
    )
    c.row_colors(26, 2, [R0, R0])
    c.row_colors(20, 3, [R0, R0, None, None, R0, R5, R4, M0])
    c.row_colors(19, 4, [R0, R4, R3, R0, R0, R4, R3, R3, M0])
    c.row_colors(18, 5, [R0, R3, R3, R2, R3, R4, R3, M0, R0, R0, M0])
    c.row_colors(17, 6, [R0, R2, R3, R4, R4, R3, R3, R3, R4, R4, R3, R2, R0, M0])
    c.row_colors(17, 7, [W1, R2, R2, R3, R2, R3, R3, R2, R3, R3, R2, R1, M0])
    c.row_colors(17, 8, [M0, R2, R2, R3, R3, R3, R2, R2, R2, R1, R1, M0])
    c.row_colors(18, 9, [M0, R3, R3, R3, R2, R3, R3, M0])
    c.row_colors(18, 10, [M0, R3, R4, R4, R3, R2, R3, R4, R3, M0])
    c.row_colors(19, 11, [M0, R3, R3, R2, R3, R3, R3, R2, R2, M0])
    c.row_colors(19, 12, [M0, R2, R1, M0, None, M0, R3, R2, R2, R1, M0])
    c.row_colors(20, 13, [M0, M0, None, None, None, None, M0, R2, R1, M0])
    c.row_colors(28, 14, [M0, M0])

    # 5. Short central brown stem & apical scarlet-brown bud (x=14..17, y=3..10)
    c.row_colors(15, 3, [R0, R0])
    c.row_colors(14, 4, [W0, R5, R3, W0])
    c.row_colors(14, 5, [W0, R3, R1, W0])
    c.row_colors(14, 6, [W0, W3, W2, W0])
    c.row_colors(14, 7, [W2, W3, W1, W1])
    c.row_colors(14, 8, [W0, W3, W2, W0])
    c.row_colors(14, 9, [W0, W2, W1, W0])
    c.row_colors(15, 10, [W0, W0])

    return c.img


def draw_split_reed_fan():
    c = SpriteCanvas(32, 16)

    # Wet mud colors
    D0 = col("darkwood", 0)  # #140c14 deepest mud & under-arch shadow
    D1 = col("soil", 0)      # #2a1a24 mud dark outline
    D2 = col("soil", 1)      # #44282a front wet mud face
    D3 = col("soil", 2)      # #604034 mid mud plane
    D4 = col("soil", 3)      # #7e5c44 lit upper mud swell
    D5 = col("soil", 4)      # #9c7a5a wet mud highlight speck

    # Blue-green reed upper blade colors
    T0 = col("teal", 0)      # #0c2a34 darkest blue-green outline
    T1 = col("teal", 1)      # #144a50 shaded blade / thickness / fold crease
    T2 = col("teal", 2)      # #20706c rich blue-green midtone
    T3 = col("teal", 3)      # #3c9888 lit blue-green upper surface

    # Pale glaucous underside colors (exposed at sharp elbow bend)
    P1 = col("midori", 4)    # #588868 pale underside vein striation
    P2 = col("teal", 4)      # #6cbca0 pale seafoam blue-green
    P3 = col("teal", 5)      # #a4dcc0 bright pale underside plane
    P4 = col("midori", 7)    # #d0dcb8 crisp sharp elbow fold highlight

    # 1. Wet mud bank (3/4 top surface + chunky front mud rim + under-elbow shadow)
    c.poly(
        [(3, 9), (9, 9), (15, 10), (21, 7), (27, 7), (30, 9), (30, 13), (27, 15), (18, 15), (15, 14), (3, 14), (1, 12)],
        fill=D2,
        outline=D1,
    )
    c.hline(21, 27, 7, D1)
    c.row_colors(18, 8, [D1, D3, D4, D4, D5, D4, D3, D3, D4, D3, D2, D1])
    c.row_colors(3, 9, [D1, D3, D4, D3, D2, D1])
    c.row_colors(16, 9, [D1, D3, D4, D4, D3, D3, D4, D3, D3, D4, D5, D3, D2, D2, D1])
    c.row_colors(2, 10, [D1, D3, D5, D4, D3, D2, D1, D0, D0, D0, D0, D0, D0, D1, D2, D3, D3, D3, D2, D3, D3, D2, D3, D3, D2, D2, D2, D1])
    c.row_colors(1, 11, [D1, D2, D3, D4, D3, D3, D2, D1, D0, D0, D0, D0, D0, D0, D0, D1, D2, D2, D3, D2, D2, D2, D3, D2, D2, D2, D2, D2, D1, D1])
    c.row_colors(1, 12, [D1, D2, D2, D3, D3, D2, D2, D2, D1, D1, D0, D0, D1, D1, D2, D2, D2, D2, D2, D2, D2, D3, D2, D2, D2, D1, D2, D2, D1, D0])
    c.row_colors(2, 13, [D0, D1, D2, D2, D2, D1, D2, D2, D1, D1, D1, D1, D1, D2, D2, D2, D1, D2, D2, D1, D2, D2, D1, D1, D1, D1, D1, D0])
    c.row_colors(3, 14, [D0, D0, D1, D1, D1, D0, D1, D0, None, None, None, None, D0, D1, D1, D1, D1, D1, D0, D0, D0, D0, D0, D1, D1, D0])
    c.hline(18, 26, 15, D0)

    # 2. Broad blue-green reed blade — ascending left arm from mud up to elbow (x=2..12, y=2..12)
    c.poly([(2, 11), (10, 2), (13, 5), (6, 12)], fill=T2)
    c.row_colors(9, 2, [T0, T3, T0])
    c.row_colors(8, 3, [T0, P2, T3, T1])
    c.row_colors(7, 4, [T0, T3, T3, T2, T1])
    c.row_colors(6, 5, [T0, P2, T3, T2, T2, T1])
    c.row_colors(5, 6, [T0, T3, T3, T2, T2, T1, T0])
    c.row_colors(4, 7, [T0, T3, T3, T2, T3, T1, T0])
    c.row_colors(3, 8, [T0, P2, T3, T2, T2, T1, T0])
    c.row_colors(2, 9, [T0, T3, T3, T2, T2, T1, T0])
    c.row_colors(2, 10, [T0, T3, T2, T2, T1, T0])
    c.row_colors(2, 11, [T0, T2, T2, T1, T0])
    c.row_colors(3, 12, [D0, T0, T0, D0])

    # 3. Sharp folded elbow — pale underside brightly exposed at the bend (x=10..20, y=1..8)
    c.poly([(10, 1), (15, 1), (20, 5), (19, 8), (13, 6), (10, 2)], fill=P3)
    c.row_colors(10, 1, [T0, T0, T0, T0, T0])
    c.row_colors(10, 2, [T0, P4, P4, P3, P3, T0])
    c.row_colors(11, 3, [T1, P4, P3, P3, P2, P3, T0])
    c.row_colors(12, 4, [T1, P4, P3, P1, P3, P2, P2, T0])
    c.row_colors(13, 5, [T1, P3, P3, P2, P1, P3, P2, T0])
    c.row_colors(12, 6, [T0, T0, P2, P3, P2, P2, P1, P2, T0])
    c.row_colors(14, 7, [T0, T1, P2, P2, P2, T3, T2, T0])
    c.row_colors(15, 8, [T0, T1, P2, T3, T2, T2])

    # 4. Split-reed fan resting on the mud (3 splayed pointed blue-green strips, x=17..30, y=6..14)
    # Upper split tip -> sharp tip at (29, 7)
    c.row_colors(20, 6, [T0, T0, T0, T0, T0, T0, T0])
    c.row_colors(19, 7, [T3, T3, P2, T3, T3, T2, T2, T3, T0, T0, T0])
    c.row_colors(20, 8, [T2, T2, T1, T0, T0, T0, T1, T0, D0, D0])

    # Middle split tip -> longest sharp blade tip at (30, 10)
    c.row_colors(18, 8, [P2, T3, T2])
    c.row_colors(17, 9, [T1, P2, T3, T3, T3, T0, T0, D2, D1])
    c.row_colors(18, 9, [P2, T3, T3, T3, T3, T3, T2, T0, T0])
    c.row_colors(19, 10, [T2, T2, T3, T3, T2, T3, T3, T2, T2, T1, T0, T0])
    c.row_colors(21, 11, [T0, T0, T1, T1, T0, T1, T1, T0, T0, D0])
    c.row_colors(25, 12, [D0, D0, D0, D0])

    # Front/lower split tip -> splayed downward-right to sharp point at (26, 13)
    c.row_colors(16, 9, [T0, P2, T2])
    c.row_colors(17, 10, [T0, P2, T3, T2, T0])
    c.row_colors(18, 11, [T0, T3, T3, T2, T2, T0])
    c.row_colors(19, 12, [T0, T1, T3, T2, T2, T1, T0])
    c.row_colors(21, 13, [D0, T0, T1, T2, T0, T0])
    c.row_colors(23, 14, [D0, D0, D0, D0])

    return c.img


def draw_paired_bolete():
    c = SpriteCanvas(32, 32)

    # Contact shadow & earthy base crumbs
    G0 = col("darkwood", 0)  # #140c14 contact shadow
    G1 = col("soil", 0)      # #2a1a24 soil outline
    G2 = col("soil", 1)      # #44282a dark earth crumb
    G3 = col("soil", 2)      # #604034 lit earth pebble

    # Chestnut mushroom cap ramp
    C0 = col("wood", 0)      # #1e1420 deep shadow chestnut outline
    C1 = col("floorwood", 0) # #3c1e24 warm dark chestnut outline / lip border
    C2 = col("floorwood", 1) # #5c3020 shaded chestnut slope
    C3 = col("cha", 3)       # #77423a mid-dark warm chestnut
    C4 = col("cha", 4)       # #95593f mid-light chestnut body
    C5 = col("cha", 5)       # #b47a4c sunlit top-left chestnut crown
    C6 = col("cha", 6)       # #d0a068 velvety highlight on crown & upturned lip

    # Yellow bolete spongy pore underside ramp
    Y0 = col("yellow", 0)    # #4a3020 dark golden-brown pore outline
    Y1 = col("yellow", 1)    # #7a5420 shaded pores & tube dimples
    Y2 = col("yellow", 2)    # #aa8024 mid-dark yellow pores
    Y3 = col("yellow", 3)    # #d4ac38 rich bolete yellow
    Y4 = col("yellow", 4)    # #ecd060 bright lit yellow pores
    Y5 = col("yellow", 5)    # #f8eca0 yellow pore catchlight

    # Stout cream stem ramp
    K0 = col("cream", 0)     # #5e4f5c cream stem outline
    K1 = col("cream", 1)     # #857466 deep stem overhang & right shadow
    K2 = col("cream", 2)     # #ab9a78 shaded right cream & reticulation flecks
    K3 = col("cream", 3)     # #cdbd92 mid cream
    K4 = col("cream", 4)     # #e4d6a8 lit cream body
    K5 = col("cream", 5)     # #f2e8c4 bright left-center cream column
    K6 = col("cream", 6)     # #faf3dc specular highlight on bulbous belly

    # 1. Ground contact shadow & tiny forest soil crumbs under both stems
    c.hline(5, 16, 26, G1)
    c.row_colors(4, 27, [G1, G2, G0, G0, G0, G0, G0, G0, G0, G0, G0, G1, G1, G1, G1, G1, G1, G1, G1, G1, G1, G1, G1, G1])
    c.row_colors(4, 28, [G1, G3, G2, G0, G0, G0, G0, G0, G0, G0, G1, G2, G1, G0, G0, G0, G0, G0, G0, G0, G0, G0, G2, G3, G1])
    c.row_colors(6, 29, [G0, G0, G0, G0, G0, G0, G0, G1, None, None, G1, G2, G0, G0, G0, G0, G0, G0, G0, G0, G2, G1, G0])
    c.hline(19, 26, 30, G0)

    # 2. Taller bolete — stout bulbous cream stem (x=5..15, y=14..28)
    c.poly(
        [(7, 14), (13, 14), (15, 19), (15, 25), (13, 27), (12, 28), (8, 28), (7, 27), (5, 25), (5, 19)],
        fill=K4,
        outline=K0,
    )
    c.row_colors(7, 15, [K0, K1, K1, K1, K1, K1, K0])
    c.row_colors(7, 16, [K0, K2, K2, K2, K1, K1, K0])
    c.row_colors(6, 17, [K0, K3, K4, K4, K3, K3, K2, K1, K0])
    c.row_colors(6, 18, [K0, K3, K5, K4, K4, K3, K2, K1, K0])
    c.row_colors(5, 19, [K0, K3, K5, K5, K4, K4, K3, K3, K2, K1, K0])
    c.row_colors(5, 20, [K0, K3, K5, K6, K6, K5, K4, K3, K2, K1, K0])
    c.row_colors(5, 21, [K0, K3, K5, K6, K6, K4, K4, K3, K2, K1, K0])
    c.row_colors(5, 22, [K0, K3, K5, K6, K5, K3, K4, K3, K2, K1, K0])
    c.row_colors(5, 23, [K0, K3, K5, K6, K5, K4, K4, K2, K2, K1, K0])
    c.row_colors(5, 24, [K0, K3, K4, K5, K5, K4, K3, K3, K2, K1, K0])
    c.row_colors(5, 25, [K0, K2, K4, K4, K4, K4, K3, K2, K2, K1, K0])
    c.row_colors(6, 26, [K0, K2, K3, K4, K3, K3, K2, K1, K0])
    c.row_colors(7, 27, [K0, K1, K2, K3, K2, K1, K0])
    c.hline(8, 12, 28, K0)

    # 3. Taller bolete — broad chestnut cap rolled up along its front edge + yellow spongy underside
    c.poly(
        [(8, 2), (14, 2), (18, 4), (20, 6), (21, 9), (20, 12), (17, 14), (14, 15), (7, 15), (4, 14), (2, 12), (1, 9), (2, 6), (4, 4)],
        fill=C4,
    )
    # Chestnut top dome (y=2..7)
    c.row_colors(8, 2, [C1, C1, C1, C1, C1, C1, C0])
    c.row_colors(5, 3, [C1, C1, C1, C5, C6, C6, C5, C5, C4, C4, C3, C0, C0, C0])
    c.row_colors(4, 4, [C1, C5, C6, C6, C6, C6, C5, C5, C4, C4, C4, C3, C3, C2, C0])
    c.row_colors(3, 5, [C1, C5, C6, C6, C5, C5, C5, C4, C4, C4, C4, C3, C3, C2, C2, C0])
    c.row_colors(2, 6, [C1, C4, C5, C5, C5, C4, C4, C4, C4, C3, C3, C3, C3, C2, C2, C2, C0])
    # Subtle concave crease behind the rolled-up front margin (y=7)
    c.row_colors(2, 7, [C1, C4, C4, C4, C3, C3, C2, C2, C3, C3, C2, C2, C2, C3, C3, C2, C2, C0])
    # Upturned rolled chestnut cuff arching up across front (y=8..10) + yellow pores emerging underneath!
    c.row_colors(1, 8, [C1, C4, C4, C4, C5, C6, C6, C6, C5, C5, C5, C4, C4, C4, C3, C3, C3, C2, C2, C0])
    c.row_colors(1, 9, [C1, C3, C4, C5, C5, C1, C1, C1, C1, C1, C1, C1, C1, C1, C0, C4, C3, C2, C2, C0])
    c.row_colors(1, 10, [C1, C3, C4, C1, C1, Y4, Y5, Y4, Y4, Y3, Y4, Y3, Y3, Y2, Y2, C0, C0, C3, C2, C0])
    c.row_colors(1, 11, [C1, C1, C1, Y4, Y5, Y4, Y2, Y4, Y4, Y3, Y2, Y3, Y3, Y1, Y2, Y2, Y1, C0, C0, C0])
    c.row_colors(2, 12, [Y0, Y3, Y4, Y5, Y4, Y4, Y3, Y2, Y3, Y3, Y3, Y2, Y1, Y2, Y2, Y1, Y1, Y0])
    c.row_colors(3, 13, [Y0, Y3, Y3, Y2, Y3, Y3, Y3, Y2, Y2, Y1, Y2, Y2, Y1, Y1, Y1, Y0])
    c.row_colors(4, 14, [Y0, Y0, Y2, Y2, Y3, Y2, Y2, Y2, Y1, Y2, Y1, Y1, Y0, Y0])
    c.hline(6, 15, 15, Y0)

    # 4. Shorter bolete (front-right) — stout bulbous cream stem (x=18..27, y=22..29)
    c.poly(
        [(19, 22), (26, 22), (27, 24), (27, 27), (26, 28), (25, 29), (20, 29), (19, 28), (18, 27), (18, 24)],
        fill=K4,
        outline=K0,
    )
    c.row_colors(19, 22, [K0, K1, K1, K1, K1, K1, K1, K0])
    c.row_colors(18, 23, [K0, K2, K4, K4, K3, K3, K2, K1, K1, K0])
    c.row_colors(18, 24, [K0, K3, K5, K6, K5, K4, K3, K2, K1, K0])
    c.row_colors(18, 25, [K0, K3, K5, K6, K4, K4, K3, K2, K1, K0])
    c.row_colors(18, 26, [K0, K3, K5, K5, K4, K3, K2, K2, K1, K0])
    c.row_colors(18, 27, [K0, K2, K4, K4, K3, K3, K2, K1, K1, K0])
    c.row_colors(19, 28, [K0, K2, K3, K3, K2, K2, K1, K0])
    c.hline(20, 25, 29, K0)

    # 5. Shorter bolete — plump bun-shaped chestnut cap (x=14..30, y=13..22)
    c.poly(
        [(19, 13), (25, 13), (28, 14), (30, 17), (30, 20), (28, 22), (16, 22), (14, 20), (14, 17), (16, 14)],
        fill=C4,
    )
    c.row_colors(19, 13, [C1, C1, C1, C1, C1, C1, C0])
    c.row_colors(16, 14, [C1, C1, C1, C5, C6, C5, C5, C4, C4, C3, C0, C0, C0])
    c.row_colors(15, 15, [C1, C5, C6, C6, C6, C5, C5, C4, C4, C3, C3, C2, C2, C0])
    c.row_colors(14, 16, [C1, C4, C5, C6, C6, C5, C5, C4, C4, C4, C3, C3, C2, C2, C2, C0])
    c.row_colors(14, 17, [C1, C4, C5, C5, C5, C4, C4, C4, C4, C3, C3, C3, C2, C2, C2, C0])
    c.row_colors(14, 18, [C1, C3, C4, C4, C4, C4, C4, C3, C3, C3, C3, C2, C2, C2, C2, C0])
    c.row_colors(14, 19, [C1, C3, C4, C4, C4, C3, C3, C3, C3, C2, C2, C2, C2, C2, C1, C0])
    c.row_colors(14, 20, [C1, C2, C3, C3, C3, C3, C3, C2, C2, C2, C2, C2, C1, C1, C1, C0])
    c.row_colors(15, 21, [C1, C1, C2, C2, C2, C2, C2, C2, C1, C1, C1, C1, C1, C0])
    # Subtle 1px peek of yellow pore cushion under the shorter cap's front lip
    c.row_colors(16, 22, [Y0, Y3, Y4, Y3, Y3, Y2, Y2, Y2, Y1, Y1, Y1, Y0])
    c.pxs([(17, 23), (18, 23), (27, 23)], Y0)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-paired-maple-leaf-bud", (32, 16), draw_paired_maple_leaf_bud),
        ("fa-split-reed-fan", (32, 16), draw_split_reed_fan),
        ("fa-paired-bolete", (32, 32), draw_paired_bolete),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()