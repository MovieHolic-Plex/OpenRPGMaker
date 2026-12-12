import os
import sys
from PIL import Image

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


class Canvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.pix = self.img.load()

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in palette"
                )


def draw_beard_braiding_chair():
    c = Canvas(32, 32)
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    maple = RAMP["maple"]
    yellow = RAMP["yellow"]
    steel = RAMP["steel"]
    straw = RAMP["straw"]
    cream = RAMP["cream"]
    pave = RAMP["pavement"]

    # 1. Opaque soft contact shadow on ground (3/4 footprint under legs & footrest)
    c.hline(8, 24, 26, pave[1])
    c.rect(3, 27, 29, 29, pave[1])
    c.hline(4, 22, 30, pave[1])
    c.hline(23, 28, 29, pave[1])
    # Deeper contact shadow cores under legs and footrest
    c.rect(3, 28, 7, 29, pave[0])
    c.rect(9, 26, 12, 27, pave[0])
    c.rect(17, 28, 22, 29, pave[0])
    c.rect(21, 26, 24, 27, pave[0])
    c.rect(24, 27, 29, 28, pave[0])

    # 2. Far-side wooden legs & far armrest (3/4 background depth)
    # Rear-far leg
    c.rect(9, 21, 11, 26, wood[0])
    c.vline(10, 21, 25, wood[2])
    # Front-far leg
    c.rect(21, 19, 23, 26, wood[0])
    c.vline(22, 19, 25, wood[2])

    # Far wooden armrest (showing top surface from 3/4 above)
    c.rect(10, 9, 21, 12, wood[0])
    c.rect(19, 10, 22, 14, wood[0])
    c.hline(11, 20, 10, wood[6])
    c.hline(11, 20, 11, wood[5])
    c.px(21, 11, wood[4])
    c.px(20, 12, wood[4])
    c.px(21, 12, wood[2])
    c.px(20, 13, wood[3])
    c.px(21, 13, wood[1])

    # 3. Angled wooden backrest frame & tall barber headrest (facing front-right)
    c.rect(8, 6, 11, 16, wood[0])
    c.rect(5, 7, 9, 18, wood[0])
    c.rect(3, 8, 6, 20, wood[0])
    # Top plane of wooden backrest frame
    c.hline(8, 10, 7, wood[6])
    c.hline(5, 8, 8, wood[6])
    c.hline(4, 5, 9, wood[6])
    c.px(10, 8, wood[4])

    # Steel support rods connecting backrest up to tall barber headrest
    c.px(5, 6, steel[0])
    c.px(6, 6, steel[4])
    c.px(6, 7, steel[3])
    c.px(7, 6, steel[0])
    c.px(7, 5, steel[0])
    c.px(8, 5, steel[4])
    c.px(8, 6, steel[2])
    c.px(9, 5, steel[0])
    c.px(9, 6, steel[0])

    # Tall padded red leather headrest (showing top plane + angled front cushion)
    c.px(4, 2, wood[0])
    c.px(4, 3, wood[5])
    c.px(4, 4, wood[4])
    c.px(4, 5, wood[0])
    c.hline(5, 9, 1, maple[0])
    c.vline(10, 2, 4, maple[0])
    c.hline(5, 9, 5, maple[0])
    # Headrest top plane
    c.px(5, 2, maple[5])
    c.px(6, 2, maple[5])
    c.px(7, 2, maple[4])
    c.px(8, 2, maple[4])
    c.px(9, 2, maple[3])
    # Headrest cushion face
    c.px(5, 3, maple[4])
    c.px(6, 3, maple[4])
    c.px(7, 3, maple[3])
    c.px(8, 3, maple[3])
    c.px(9, 3, maple[2])
    c.px(5, 4, maple[3])
    c.px(6, 4, maple[2])
    c.px(7, 4, maple[2])
    c.px(8, 4, maple[2])
    c.px(9, 4, maple[1])

    # Tufted red/oxblood leather backrest cushion
    c.vline(5, 9, 17, maple[0])
    c.vline(10, 8, 14, maple[0])
    c.px(8, 8, maple[4])
    c.px(9, 8, maple[3])
    c.px(6, 9, maple[5])
    c.px(7, 9, maple[4])
    c.px(8, 9, maple[4])
    c.px(9, 9, maple[3])
    c.px(6, 10, maple[5])
    c.px(7, 10, maple[4])
    c.px(8, 10, maple[3])
    c.px(9, 10, maple[3])
    c.px(6, 11, maple[4])
    c.px(7, 11, maple[1])  # Tufted button indent
    c.px(8, 11, maple[3])
    c.px(9, 11, maple[2])
    c.px(6, 12, maple[4])
    c.px(7, 12, maple[4])
    c.px(8, 12, maple[3])
    c.px(9, 12, maple[2])
    c.px(6, 13, maple[4])
    c.px(7, 13, maple[3])
    c.px(8, 13, maple[3])
    c.px(9, 13, maple[2])
    c.px(6, 14, maple[3])
    c.px(7, 14, maple[1])  # Tufted button indent
    c.px(8, 14, maple[2])
    c.px(9, 14, maple[2])
    for y in (15, 16):
        c.px(6, y, maple[3])
        c.px(7, y, maple[2])
        c.px(8, y, maple[2])
        c.px(9, y, maple[1])

    # 4. Plush red leather seat cushion (broad 3/4 top plane) & wooden apron
    c.hline(10, 20, 12, maple[0])
    c.vline(21, 13, 19, maple[0])
    c.hline(10, 16, 13, maple[4])
    c.hline(17, 20, 13, maple[3])
    c.px(9, 14, maple[2])
    c.hline(10, 15, 14, maple[5])
    c.hline(16, 19, 14, maple[4])
    c.px(20, 14, maple[3])
    c.px(8, 15, maple[2])
    c.hline(9, 16, 15, maple[4])
    c.hline(17, 19, 15, maple[3])
    c.px(20, 15, maple[2])
    c.px(7, 16, maple[2])
    c.hline(8, 19, 16, maple[3])
    c.px(20, 16, maple[2])
    c.hline(7, 18, 17, maple[3])
    c.hline(19, 20, 17, maple[2])
    c.hline(6, 17, 18, maple[2])
    c.hline(18, 20, 18, maple[1])
    c.hline(6, 19, 19, maple[1])
    c.px(20, 19, maple[0])
    c.hline(6, 19, 20, maple[0])

    # Wooden seat apron with brass upholstery tacks
    c.hline(5, 21, 20, wood[0])
    c.hline(5, 17, 21, wood[3])
    c.hline(18, 20, 21, wood[2])
    c.px(21, 21, wood[0])
    for rx in (7, 10, 13):
        c.px(rx, 21, yellow[4])
    c.hline(5, 21, 22, wood[0])

    # 5. Broad brass beard-rest projecting across front with deep U-shaped notch
    # Pivot hinge on far armrest
    c.rect(19, 10, 21, 11, yellow[0])
    c.px(20, 10, yellow[5])
    c.px(20, 11, yellow[4])
    # Upper arm of brass U-rest
    c.hline(18, 25, 11, yellow[0])
    c.px(18, 12, yellow[0])
    c.hline(19, 23, 12, yellow[5])
    c.px(24, 12, yellow[4])
    c.px(25, 12, yellow[3])
    c.px(26, 12, yellow[0])
    c.hline(18, 22, 13, yellow[0])
    # Front bridge around the open U-notch (seat red leather remains visible in x=18..21, y=14..15)
    c.px(22, 13, yellow[0])
    c.px(23, 13, yellow[5])
    c.px(24, 13, yellow[4])
    c.px(25, 13, yellow[3])
    c.px(26, 13, yellow[0])

    c.px(22, 14, yellow[0])
    c.px(23, 14, yellow[4])
    c.px(24, 14, yellow[4])
    c.px(25, 14, yellow[2])
    c.px(26, 14, yellow[0])

    c.px(22, 15, yellow[0])
    c.px(23, 15, yellow[4])
    c.px(24, 15, yellow[3])
    c.px(25, 15, yellow[2])
    c.px(26, 15, yellow[0])

    # Lower arm of brass U-rest
    c.hline(18, 22, 16, yellow[0])
    c.px(23, 16, yellow[4])
    c.px(24, 16, yellow[3])
    c.px(25, 16, yellow[2])
    c.px(26, 16, yellow[0])

    c.px(18, 17, yellow[0])
    c.hline(19, 23, 17, yellow[3])
    c.px(24, 17, yellow[2])
    c.px(25, 17, yellow[1])
    c.px(26, 17, yellow[0])
    c.hline(18, 25, 18, yellow[0])

    # 6. Barber footrest extending to lower-right
    c.px(22, 21, steel[3])
    c.px(23, 21, steel[0])
    c.px(23, 22, steel[3])
    c.px(24, 22, steel[0])
    c.px(24, 23, steel[3])
    c.px(21, 22, steel[4])
    c.px(21, 23, steel[0])
    c.px(22, 23, steel[4])
    c.px(22, 24, steel[0])
    c.px(23, 24, steel[4])

    c.hline(24, 29, 23, steel[0])
    c.px(23, 24, steel[0])
    c.hline(24, 28, 24, steel[5])
    c.px(29, 24, steel[4])
    c.px(30, 24, steel[0])

    c.px(23, 25, steel[0])
    c.px(24, 25, steel[4])
    c.px(25, 25, steel[2])
    c.px(26, 25, steel[4])
    c.px(27, 25, steel[2])
    c.px(28, 25, steel[4])
    c.px(29, 25, steel[3])
    c.px(30, 25, steel[0])

    c.px(23, 26, steel[0])
    c.hline(24, 28, 26, steel[2])
    c.px(29, 26, steel[1])
    c.px(30, 26, steel[0])
    c.hline(24, 29, 27, steel[0])

    # 7. Near sturdy wooden posts, legs, stretcher bar & near armrest
    # Rear-near post and leg
    c.vline(3, 8, 28, wood[0])
    c.vline(4, 9, 27, wood[5])
    c.vline(5, 18, 27, wood[3])
    c.vline(6, 20, 28, wood[0])
    c.hline(3, 6, 28, wood[0])

    # Front-near leg
    c.vline(18, 17, 29, wood[0])
    c.vline(19, 17, 28, wood[4])
    c.vline(20, 17, 28, wood[2])
    c.vline(21, 17, 29, wood[0])
    c.hline(18, 21, 29, wood[0])

    # Lower wooden stretcher rail
    c.hline(6, 18, 24, wood[0])
    c.hline(6, 17, 25, wood[4])
    c.hline(6, 18, 26, wood[0])

    # Near wooden armrest (broad top plane visible)
    c.hline(4, 19, 14, wood[0])
    c.px(3, 15, wood[0])
    c.hline(4, 14, 15, wood[6])
    c.hline(15, 19, 15, wood[5])
    c.px(20, 15, wood[0])

    c.px(3, 16, wood[0])
    c.hline(4, 13, 16, wood[5])
    c.hline(14, 19, 16, wood[4])
    c.px(20, 16, wood[0])
    c.hline(3, 20, 17, wood[0])

    # 8. Small side shelf with combs attached to near armrest
    c.hline(3, 13, 17, cedar[0])
    c.px(3, 18, cedar[0])
    c.hline(4, 12, 18, cedar[5])
    c.px(13, 18, cedar[0])

    c.px(3, 19, cedar[0])
    c.hline(4, 12, 19, cedar[4])
    c.px(13, 19, cedar[0])

    c.px(3, 20, cedar[0])
    c.hline(4, 12, 20, cedar[2])
    c.px(13, 20, cedar[0])
    c.hline(3, 13, 21, cedar[0])

    # Ivory comb on left of shelf (spine + 3 distinct teeth)
    c.hline(4, 8, 17, cream[0])
    c.hline(4, 8, 18, cream[6])
    c.px(4, 19, cream[5])
    c.px(5, 19, cedar[1])
    c.px(6, 19, cream[5])
    c.px(7, 19, cedar[1])
    c.px(8, 19, cream[5])

    # Brass comb on right of shelf (spine + 2 distinct teeth)
    c.hline(10, 12, 17, yellow[0])
    c.hline(10, 12, 18, yellow[5])
    c.px(10, 19, yellow[4])
    c.px(11, 19, cedar[1])
    c.px(12, 19, yellow[4])

    # 9. Braid of rope hanging off the near armrest
    c.hline(14, 17, 14, straw[0])
    c.px(14, 15, straw[0])
    c.px(15, 15, straw[5])
    c.px(16, 15, straw[4])
    c.px(17, 15, straw[0])

    c.px(14, 16, straw[0])
    c.px(15, 16, straw[4])
    c.px(16, 16, straw[3])
    c.px(17, 16, straw[0])

    c.vline(14, 17, 23, straw[0])
    c.vline(17, 17, 23, straw[0])
    plait = [
        (straw[5], straw[2]),
        (straw[3], straw[5]),
        (straw[5], straw[2]),
        (straw[2], straw[4]),
        (straw[5], straw[2]),
        (straw[3], straw[5]),
        (straw[4], straw[2]),
    ]
    for idx, (c_left, c_right) in enumerate(plait):
        yy = 17 + idx
        c.px(15, yy, c_left)
        c.px(16, yy, c_right)

    # Brass binding ring and tassel tip
    c.px(14, 24, yellow[0])
    c.px(15, 24, yellow[5])
    c.px(16, 24, yellow[3])
    c.px(17, 24, yellow[0])

    c.px(14, 25, straw[0])
    c.px(15, 25, straw[5])
    c.px(16, 25, straw[3])
    c.px(17, 25, straw[0])

    c.px(14, 26, straw[0])
    c.px(15, 26, straw[4])
    c.px(16, 26, straw[2])
    c.px(17, 26, straw[0])
    c.hline(14, 17, 27, straw[0])

    return c.img


def draw_chess_clock():
    c = Canvas(32, 16)
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    darkwood = RAMP["darkwood"]
    steel = RAMP["steel"]
    yellow = RAMP["yellow"]
    cream = RAMP["cream"]
    pave = RAMP["pavement"]

    # 1. Soft opaque contact shadows under clock and chess pieces
    c.hline(2, 19, 13, pave[1])
    c.hline(3, 19, 14, pave[1])
    c.hline(4, 18, 14, pave[0])

    c.rect(20, 10, 30, 12, pave[1])
    c.hline(21, 29, 13, pave[1])
    c.hline(21, 27, 14, pave[1])
    c.hline(22, 26, 15, pave[1])
    c.rect(22, 13, 26, 14, pave[0])
    c.rect(25, 11, 29, 12, pave[0])

    # 2. Wooden chess clock housing seen at 3/4 top-down angle (x=1..19, y=0..13)
    # Left 3D wooden side panel (gives strong rectangular box volume)
    c.vline(1, 3, 11, wood[0])
    c.px(2, 2, wood[0])
    c.vline(2, 3, 10, wood[5])
    c.px(2, 11, steel[2])
    c.px(2, 12, steel[0])
    c.px(3, 3, wood[6])
    c.px(3, 4, cedar[5])
    c.vline(3, 5, 11, wood[6])
    c.px(3, 12, steel[3])
    c.px(3, 13, steel[0])

    # Top plane of wooden clock (~33% of clock body height)
    c.hline(2, 17, 2, wood[0])
    c.px(18, 3, wood[0])
    c.px(19, 4, wood[0])

    c.hline(3, 11, 3, wood[5])
    c.hline(12, 17, 3, wood[4])
    c.hline(4, 11, 4, wood[6])
    c.hline(12, 18, 4, wood[5])

    # Front top bevel ridge with brass corner accents
    c.px(4, 5, yellow[4])
    c.hline(5, 11, 5, cedar[5])
    c.hline(12, 17, 5, wood[6])
    c.px(18, 5, yellow[3])
    c.px(19, 5, wood[0])

    # Two brass push-buttons on top (asymmetric: left pressed down, right popped up)
    # Left button (pressed low)
    c.px(6, 2, yellow[0])
    c.px(7, 2, yellow[5])
    c.px(8, 2, yellow[4])
    c.px(9, 2, yellow[0])
    c.px(6, 3, steel[0])
    c.px(7, 3, yellow[3])
    c.px(8, 3, yellow[2])
    c.px(9, 3, steel[0])

    # Right button (popped high)
    c.hline(13, 16, 0, yellow[0])
    c.px(13, 1, yellow[0])
    c.px(14, 1, yellow[5])
    c.px(15, 1, yellow[4])
    c.px(16, 1, yellow[0])
    c.px(13, 2, yellow[0])
    c.px(14, 2, yellow[3])
    c.px(15, 2, yellow[2])
    c.px(16, 2, yellow[0])
    c.px(13, 3, steel[0])
    c.px(14, 3, steel[3])
    c.px(15, 3, steel[1])
    c.px(16, 3, steel[0])

    # Slanted wooden front panel with dark iron base & brass corner feet
    c.rect(4, 6, 11, 11, wood[3])
    c.rect(12, 6, 18, 11, wood[2])
    c.vline(18, 6, 11, wood[1])
    c.vline(19, 6, 12, wood[0])

    # Central vertical wooden divider bar & brass plaque between the two dials
    c.vline(10, 6, 11, wood[4])
    c.vline(11, 6, 11, wood[1])
    c.px(10, 8, yellow[4])
    c.px(10, 9, yellow[3])

    # Dark iron base trim and brass feet
    c.hline(4, 11, 12, steel[2])
    c.hline(12, 18, 12, steel[1])
    c.hline(4, 19, 13, steel[0])
    c.px(4, 12, yellow[4])
    c.px(5, 12, yellow[3])
    c.px(4, 13, yellow[0])
    c.px(5, 13, yellow[0])
    c.px(17, 12, yellow[3])
    c.px(18, 12, yellow[2])
    c.px(17, 13, yellow[0])
    c.px(18, 13, yellow[0])

    # Helper to draw a small round 5x5 brass-bezeled ivory dial
    def draw_dial(x0, y0):
        c.rect(x0, y0, x0 + 4, y0 + 4, cream[5])
        # Top-left highlight and bottom-right shade on ivory face
        c.px(x0 + 1, y0, cream[6])
        c.px(x0 + 2, y0, cream[6])
        c.px(x0, y0 + 1, cream[6])
        c.px(x0 + 1, y0 + 1, cream[6])
        c.px(x0 + 4, y0 + 2, cream[4])
        c.px(x0 + 4, y0 + 3, cream[4])
        c.px(x0 + 2, y0 + 4, cream[4])
        c.px(x0 + 3, y0 + 4, cream[4])
        # Round brass bezel corners
        c.px(x0, y0, yellow[4])
        c.px(x0 + 4, y0, yellow[2])
        c.px(x0, y0 + 4, yellow[2])
        c.px(x0 + 4, y0 + 4, yellow[0])
        # Recessed shadow under bezel
        c.hline(x0 + 1, x0 + 3, y0 + 5, wood[1])

    # Left dial (x=5..9, y=6..10) with L-shaped hands at 12:15
    draw_dial(5, 6)
    c.px(5, 8, cream[2])
    c.px(7, 10, cream[2])
    c.px(7, 6, steel[0])
    c.px(7, 7, steel[0])
    c.px(7, 8, steel[0])
    c.px(8, 8, steel[1])
    c.px(9, 8, steel[0])

    # Right dial (x=12..16, y=6..10) with angled hands at 10:30
    draw_dial(12, 6)
    c.px(14, 6, cream[2])
    c.px(16, 8, cream[2])
    c.px(12, 7, steel[0])
    c.px(13, 7, steel[1])
    c.px(14, 8, steel[0])
    c.px(14, 9, steel[0])
    c.px(14, 10, steel[0])

    # 3. Three chess pieces beside the clock (x=20..30)
    # Piece A: Ivory Rook in back-left (x=20..24, y=2..10)
    c.px(20, 2, cream[0])
    c.px(21, 2, cream[0])
    c.px(23, 2, cream[0])
    c.px(24, 2, cream[0])

    c.px(20, 3, cream[0])
    c.px(21, 3, cream[6])
    c.px(22, 3, cream[0])
    c.px(23, 3, cream[4])
    c.px(24, 3, cream[0])

    c.px(20, 4, cream[0])
    c.px(21, 4, cream[6])
    c.px(22, 4, cream[5])
    c.px(23, 4, cream[3])
    c.px(24, 4, cream[0])

    for yy in (5, 6, 7):
        c.px(21, yy, cream[0])
        c.px(22, yy, cream[5])
        c.px(23, yy, cream[0])

    c.px(20, 8, cream[0])
    c.px(21, 8, cream[6])
    c.px(22, 8, cream[5])
    c.px(23, 8, cream[3])
    c.px(24, 8, cream[0])

    c.px(20, 9, cream[0])
    c.px(21, 9, cream[4])
    c.px(22, 9, cream[3])
    c.px(23, 9, cream[2])
    c.px(24, 9, cream[0])
    c.hline(21, 23, 10, cream[0])

    # Piece B: Tall Ivory King in mid-right (x=25..30, y=1..11)
    c.hline(27, 28, 1, cream[0])
    c.px(26, 2, cream[0])
    c.px(27, 2, cream[6])
    c.px(28, 2, cream[5])
    c.px(29, 2, cream[0])

    c.px(25, 3, cream[0])
    c.px(26, 3, cream[6])
    c.px(27, 3, cream[5])
    c.px(28, 3, cream[4])
    c.px(29, 3, cream[3])
    c.px(30, 3, cream[0])

    c.px(25, 4, cream[0])
    c.px(26, 4, cream[5])
    c.px(27, 4, cream[4])
    c.px(28, 4, cream[3])
    c.px(29, 4, cream[2])
    c.px(30, 4, cream[0])

    c.px(26, 5, cream[0])
    c.px(27, 5, cream[6])
    c.px(28, 5, cream[4])
    c.px(29, 5, cream[0])

    for yy in (6, 7, 8):
        c.px(26, yy, cream[0])
        c.px(27, yy, cream[5])
        c.px(28, yy, cream[3])
        c.px(29, yy, cream[0])

    c.px(25, 9, cream[0])
    c.px(26, 9, cream[6])
    c.px(27, 9, cream[5])
    c.px(28, 9, cream[4])
    c.px(29, 9, cream[2])
    c.px(30, 9, cream[0])

    c.px(25, 10, cream[0])
    c.px(26, 10, cream[5])
    c.px(27, 10, cream[4])
    c.px(28, 10, cream[3])
    c.px(29, 10, cream[1])
    c.px(30, 10, cream[0])
    c.hline(26, 29, 11, cream[0])

    # Piece C: Darkwood Pawn in foreground-center (x=22..26, y=7..14)
    c.hline(23, 25, 7, darkwood[0])
    c.px(22, 8, darkwood[0])
    c.px(23, 8, darkwood[5])
    c.px(24, 8, darkwood[4])
    c.px(25, 8, darkwood[2])
    c.px(26, 8, darkwood[0])

    c.px(22, 9, darkwood[0])
    c.px(23, 9, darkwood[4])
    c.px(24, 9, darkwood[3])
    c.px(25, 9, darkwood[1])
    c.px(26, 9, darkwood[0])

    c.px(23, 10, darkwood[0])
    c.px(24, 10, darkwood[4])
    c.px(25, 10, darkwood[0])

    c.px(22, 11, darkwood[0])
    c.px(23, 11, darkwood[5])
    c.px(24, 11, darkwood[4])
    c.px(25, 11, darkwood[2])
    c.px(26, 11, darkwood[0])

    c.px(22, 12, darkwood[0])
    c.px(23, 12, darkwood[4])
    c.px(24, 12, darkwood[3])
    c.px(25, 12, darkwood[1])
    c.px(26, 12, darkwood[0])

    c.px(22, 13, darkwood[0])
    c.px(23, 13, darkwood[2])
    c.px(24, 13, darkwood[1])
    c.px(25, 13, darkwood[1])
    c.px(26, 13, darkwood[0])
    c.hline(23, 25, 14, darkwood[0])

    return c.img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-beard-braiding-chair", (32, 32), draw_beard_braiding_chair()),
        ("fa-dwarven-chess-clock", (32, 16), draw_chess_clock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()