import os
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


P = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}


class SpriteCanvas:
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

    def outline_rect(self, x0, y0, x1, y1, color):
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def poly(self, pts, fill_color):
        self.draw.polygon(pts, fill=fill_color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_librarian_satchel_tree():
    c = SpriteCanvas(32, 48)
    wood = P["wood"]
    cedar = P["cedar"]
    brick = P["brick"]
    floorwood = P["floorwood"]
    cha = P["cha"]
    cream = P["cream"]
    yellow = P["yellow"]
    red = P["red"]
    asphalt = P["asphalt"]

    # 1. Soft opaque contact shadow under freestanding cross-base
    c.rect(7, 41, 24, 46, asphalt[1])
    c.rect(5, 42, 26, 45, asphalt[1])
    c.rect(3, 43, 28, 44, asphalt[1])
    c.rect(8, 42, 23, 45, asphalt[0])
    c.rect(11, 41, 20, 45, asphalt[0])

    # 2. Back oak legs (3/4 cross-base)
    # Back-left leg
    c.rect(6, 38, 12, 41, wood[0])
    c.hline(7, 12, 39, cedar[5])
    c.px(7, 39, cedar[6])
    c.hline(7, 12, 40, wood[3])
    # Back-right leg
    c.rect(19, 38, 25, 41, wood[0])
    c.hline(19, 24, 39, wood[5])
    c.hline(19, 24, 40, wood[2])

    # 3. Central vertical oak post (3/4 square prism with visible top plane)
    c.rect(13, 2, 18, 41, wood[0])
    # Top plane of post (y=3..5)
    c.rect(14, 3, 17, 4, cedar[5])
    c.px(14, 3, cedar[6])
    c.px(15, 3, cedar[6])
    c.px(17, 4, wood[5])
    c.hline(14, 16, 5, cedar[6])
    c.px(17, 5, wood[5])
    # Front & right faces of post shaft
    c.vline(14, 6, 40, wood[5])
    c.vline(15, 6, 40, wood[4])
    c.vline(16, 6, 40, wood[3])
    c.vline(17, 6, 40, wood[2])
    c.px(14, 7, cedar[5])
    c.px(15, 9, wood[5])

    # 4. Lower oak collar hub & front legs
    c.rect(12, 36, 19, 43, wood[0])
    c.hline(13, 17, 37, cedar[5])
    c.px(18, 37, wood[4])
    c.rect(13, 38, 15, 42, wood[4])
    c.rect(16, 38, 18, 42, wood[2])
    c.vline(13, 38, 41, wood[5])

    # Front-left oak foot
    c.rect(7, 39, 12, 43, wood[0])
    c.rect(4, 40, 9, 44, wood[0])
    c.hline(8, 12, 40, cedar[5])
    c.hline(5, 9, 41, cedar[5])
    c.px(5, 41, cedar[6])
    c.hline(8, 12, 41, wood[4])
    c.hline(9, 12, 42, wood[3])
    c.hline(5, 8, 42, wood[4])
    c.hline(5, 8, 43, wood[3])

    # Front-right oak foot
    c.rect(19, 39, 24, 43, wood[0])
    c.rect(22, 40, 27, 44, wood[0])
    c.hline(19, 23, 40, wood[5])
    c.hline(22, 26, 41, wood[5])
    c.hline(19, 23, 41, wood[3])
    c.hline(19, 22, 42, wood[2])
    c.hline(23, 26, 42, wood[3])
    c.hline(23, 26, 43, wood[2])

    # 5. Blunt oak arms at upper rack
    # Left blunt arm (jutting clearly left to x=2)
    c.rect(2, 7, 13, 11, wood[0])
    c.hline(3, 13, 8, cedar[5])
    c.hline(3, 13, 9, cedar[6])
    c.hline(3, 13, 10, wood[3])
    c.px(3, 8, cedar[6])
    c.px(3, 10, wood[4])

    # Right blunt arm (jutting clearly right to x=29)
    c.rect(18, 6, 29, 10, wood[0])
    c.hline(18, 28, 7, wood[5])
    c.hline(18, 27, 8, cedar[4])
    c.px(28, 8, wood[4])
    c.hline(18, 28, 9, wood[2])
    c.px(28, 7, wood[3])

    # Forward blunt arm (central peg jutting forward in 3/4 view)
    c.rect(13, 10, 18, 15, wood[0])
    c.rect(14, 11, 17, 12, cedar[5])
    c.hline(14, 16, 12, cedar[6])
    c.rect(14, 13, 17, 14, wood[3])
    c.px(14, 13, wood[4])
    c.px(17, 14, wood[2])

    # 6. Satchel 1 (Right-mid overlap, saddle-tan leather `floorwood`)
    # Strap looping over right blunt arm
    c.rect(20, 6, 24, 9, floorwood[0])
    c.rect(21, 7, 23, 8, floorwood[5])
    c.vline(20, 9, 13, floorwood[0])
    c.vline(21, 9, 13, floorwood[4])
    c.vline(22, 9, 13, floorwood[3])
    c.vline(23, 9, 13, floorwood[0])
    c.vline(24, 10, 13, floorwood[1])
    c.vline(25, 10, 13, floorwood[0])

    # Square satchel body (x=17..30, y=13..28)
    c.rect(17, 13, 30, 28, floorwood[0])
    # 3/4 Top flap plane (y=14..17)
    c.rect(18, 14, 29, 17, floorwood[4])
    c.hline(18, 26, 14, floorwood[5])
    c.hline(18, 27, 15, floorwood[5])
    c.hline(18, 28, 17, floorwood[5])
    c.vline(29, 14, 17, floorwood[3])
    # Front flap apron (y=18..22)
    c.rect(18, 18, 27, 21, floorwood[3])
    c.hline(18, 23, 18, floorwood[4])
    c.hline(18, 27, 22, floorwood[0])
    # Lower square body & right 3D gusset
    c.rect(18, 23, 27, 27, floorwood[2])
    c.hline(18, 27, 23, floorwood[1])
    c.hline(19, 26, 26, floorwood[3])
    c.vline(27, 18, 27, floorwood[0])
    c.rect(28, 18, 29, 27, floorwood[1])
    c.vline(28, 18, 22, floorwood[2])
    # Buckle strap & brass buckle
    c.vline(22, 18, 26, floorwood[1])
    c.vline(23, 18, 26, floorwood[4])
    c.rect(22, 21, 24, 23, yellow[4])
    c.px(22, 21, yellow[5])
    c.px(23, 22, yellow[1])
    c.px(24, 23, yellow[2])

    # 7. Satchel 2 (Left overlap, russet leather `brick`)
    # Strap looping over left blunt arm
    c.rect(6, 7, 10, 10, brick[0])
    c.rect(7, 8, 9, 9, brick[6])
    c.vline(6, 10, 14, brick[0])
    c.vline(7, 10, 14, brick[5])
    c.vline(8, 10, 14, brick[4])
    c.vline(9, 10, 14, brick[0])
    c.vline(10, 11, 14, brick[1])
    c.vline(11, 11, 14, brick[0])

    # Square satchel body (x=1..15, y=14..29)
    c.rect(1, 14, 15, 29, brick[0])
    # 3/4 Top flap plane (y=15..18)
    c.rect(2, 15, 14, 18, brick[5])
    c.hline(2, 11, 15, brick[6])
    c.hline(2, 12, 16, brick[6])
    c.hline(4, 14, 18, brick[6])
    c.vline(14, 15, 18, brick[4])
    # Lit left 3D side gusset (x=2..3, y=18..28)
    c.rect(2, 18, 3, 28, brick[4])
    c.vline(2, 18, 25, brick[5])
    c.vline(4, 18, 28, brick[1])
    # Front flap apron (x=5..14, y=19..23)
    c.rect(5, 19, 14, 22, brick[4])
    c.hline(5, 9, 19, brick[5])
    c.vline(14, 19, 22, brick[3])
    c.hline(5, 14, 23, brick[0])
    # Lower square body (x=5..14, y=24..28)
    c.rect(5, 24, 14, 28, brick[3])
    c.hline(5, 14, 24, brick[1])
    c.rect(11, 26, 14, 28, brick[2])
    # Buckle strap & brass buckle
    c.vline(9, 19, 27, brick[5])
    c.vline(10, 19, 27, brick[2])
    c.rect(8, 22, 10, 24, yellow[4])
    c.px(8, 22, yellow[5])
    c.px(9, 23, yellow[1])
    c.px(10, 24, yellow[2])

    # Overlap cast shadows from central satchel onto left & right satchels
    c.vline(6, 19, 28, brick[1])
    c.vline(25, 19, 27, floorwood[1])

    # 8. Satchel 3 (Central overlapping chestnut leather `cha`, OPEN around thick cream book)
    # Strap hooked over central forward blunt oak arm (leaving blunt end face at y=13..14 visible)
    c.rect(13, 10, 18, 12, cha[0])
    c.hline(14, 17, 11, cha[6])
    # Angled strap sides down to central satchel
    for i, y in enumerate(range(12, 17)):
        lx = 13 - (i + 1) // 2
        rx = 18 + (i + 1) // 2
        c.px(lx - 1, y, cha[0])
        c.px(lx, y, cha[5])
        c.px(lx + 1, y, cha[0])
        c.px(rx - 1, y, cha[0])
        c.px(rx, y, cha[3])
        c.px(rx + 1, y, cha[0])

    # Open flipped-up leather flap behind book (x=8..23, y=15..20)
    c.rect(8, 15, 23, 20, cha[0])
    c.rect(9, 16, 22, 19, cha[5])
    c.hline(9, 18, 16, cha[6])
    c.vline(9, 16, 19, cha[6])
    c.vline(22, 16, 19, cha[4])

    # Open 3/4 satchel mouth & side gusset walls (x=7..24, y=19..25)
    c.rect(7, 19, 24, 25, cha[0])
    c.rect(8, 20, 23, 24, cha[1])
    c.vline(8, 20, 24, cha[5])
    c.vline(9, 20, 24, cha[3])
    c.vline(22, 20, 24, cha[2])
    c.vline(23, 20, 24, cha[3])

    # THICK CREAM BOOK nestled inside the open central satchel (x=10..21, y=16..24)
    c.rect(10, 16, 21, 24, cream[0])
    # 3/4 Top plane of thick cream book (y=17..20: back board, thick sheaf of pages, front board)
    c.hline(11, 20, 17, cream[6])
    c.hline(11, 20, 18, cream[5])
    c.px(13, 18, cream[3])
    c.px(16, 18, cream[3])
    c.px(19, 18, cream[3])
    c.hline(11, 20, 19, cream[4])
    c.px(12, 19, cream[6])
    c.px(15, 19, cream[6])
    c.px(18, 19, cream[6])
    c.hline(11, 19, 20, cream[6])
    c.px(20, 20, cream[4])
    # Front face of thick cream book descending into open pouch (y=21..23)
    c.rect(11, 21, 15, 23, cream[5])
    c.rect(16, 21, 20, 23, cream[4])
    c.vline(20, 21, 23, cream[3])
    c.hline(13, 18, 22, cream[2])
    # Small red/gold ribbon bookmark draped over top edge
    c.px(15, 19, red[4])
    c.px(15, 20, red[5])
    c.px(15, 21, red[3])
    c.px(15, 22, yellow[4])

    # Central satchel square front body wrapping around the cream book (x=7..24, y=23..37)
    c.rect(7, 23, 24, 37, cha[0])
    # Lit left leather side gusset (x=8, y=20..36)
    c.vline(8, 20, 36, cha[5])
    c.vline(8, 20, 28, cha[6])
    c.vline(9, 23, 36, cha[1])
    # Rolled leather front rim across the book (y=24)
    c.hline(10, 21, 24, cha[6])
    c.hline(22, 23, 24, cha[4])
    # Square front pocket face (x=10..23, y=25..36)
    c.rect(10, 25, 23, 36, cha[4])
    c.rect(10, 25, 16, 30, cha[5])
    c.rect(17, 31, 23, 36, cha[3])
    c.hline(10, 23, 36, cha[2])
    c.vline(23, 25, 36, cha[2])
    # Stitched inset border
    c.vline(11, 26, 34, cha[6])
    c.hline(11, 21, 35, cha[5])
    # Unbuckled front straps & brass hardware (showing satchel is open)
    for bx in (12, 19):
        c.rect(bx, 28, bx + 1, 29, yellow[4])
        c.px(bx, 28, yellow[5])
        c.px(bx + 1, 29, yellow[2])
        c.vline(bx, 30, 33, cha[2])
        c.vline(bx + 1, 30, 33, cha[1])
        c.px(bx, 34, yellow[4])
        c.px(bx + 1, 34, yellow[2])

    return c.img


def draw_book_shaped_drawer_cabinet():
    c = SpriteCanvas(32, 48)
    wood = P["wood"]
    darkwood = P["darkwood"]
    cedar = P["cedar"]
    cream = P["cream"]
    red = P["red"]
    yellow = P["yellow"]
    asphalt = P["asphalt"]

    # 1. Soft opaque contact shadow on ground
    c.rect(3, 43, 28, 45, asphalt[1])
    c.rect(5, 42, 26, 46, asphalt[1])
    c.rect(5, 43, 26, 45, asphalt[0])

    # 2. Carved walnut bracket feet (y=40..44)
    c.rect(3, 40, 8, 44, darkwood[0])
    c.rect(4, 41, 7, 43, darkwood[3])
    c.hline(4, 6, 41, wood[4])
    c.px(4, 42, wood[3])

    c.rect(23, 40, 28, 44, darkwood[0])
    c.rect(24, 41, 27, 43, darkwood[2])
    c.hline(24, 26, 41, darkwood[3])

    c.rect(9, 41, 22, 42, asphalt[0])

    # 3. 3/4 Top Plane = Flat Walnut Upper Book Cover (x=3..28, y=2..14)
    c.rect(3, 2, 28, 14, darkwood[0])
    c.rect(4, 3, 27, 13, wood[3])
    c.rect(4, 3, 18, 8, wood[4])
    c.hline(4, 22, 3, wood[5])
    c.vline(4, 3, 12, wood[5])
    c.vline(27, 3, 13, darkwood[3])
    # Walnut woodgrain streaks
    c.hline(6, 12, 5, wood[5])
    c.hline(17, 24, 6, darkwood[4])
    c.hline(8, 14, 9, darkwood[4])
    c.hline(19, 25, 10, wood[4])
    # Embossed book-cover frame & gilt corner tooling
    c.outline_rect(6, 4, 25, 11, darkwood[2])
    c.px(7, 5, yellow[4])
    c.px(8, 5, yellow[3])
    c.px(7, 6, yellow[3])
    c.px(24, 5, yellow[3])
    c.px(23, 5, yellow[2])
    c.px(24, 6, yellow[2])
    c.px(7, 10, yellow[4])
    c.px(8, 10, yellow[3])
    c.px(7, 9, yellow[3])
    c.px(24, 10, yellow[2])
    c.px(23, 10, yellow[2])
    c.px(24, 9, yellow[2])
    # Central inlaid walnut medallion
    c.rect(14, 7, 17, 8, wood[5])
    c.px(15, 7, yellow[3])
    c.px(16, 8, darkwood[3])
    # Book-spine hinge groove & rounded spine cuff along front of top plane
    c.hline(5, 26, 12, darkwood[1])
    c.hline(5, 26, 13, wood[5])
    c.hline(6, 17, 13, wood[6])
    c.hline(5, 26, 14, wood[4])
    c.px(4, 14, wood[5])
    c.px(27, 14, darkwood[3])

    # 4. Giant Book 1 Front (Top Walnut Tome, x=3..28, y=15..22)
    # Upper overhanging walnut board
    c.px(3, 15, darkwood[0])
    c.px(4, 15, wood[5])
    c.px(27, 15, darkwood[3])
    c.px(28, 15, darkwood[0])
    # Left & right recessed cream page-block ends
    c.vline(3, 16, 20, cream[0])
    c.vline(4, 16, 20, cream[5])
    c.px(4, 17, cream[3])
    c.px(4, 19, cream[3])
    c.vline(27, 16, 20, cream[3])
    c.px(27, 17, cream[1])
    c.px(27, 19, cream[1])
    c.vline(28, 16, 20, cream[0])
    # Lower walnut board of Book 1
    c.px(3, 21, darkwood[0])
    c.hline(4, 15, 21, wood[4])
    c.hline(16, 27, 21, wood[2])
    c.px(28, 21, darkwood[0])
    c.hline(2, 29, 22, darkwood[0])

    # Central curved walnut book-spine drawer 1 (x=5..26, y=15..21)
    c.vline(5, 15, 21, darkwood[0])
    c.vline(26, 15, 21, darkwood[0])
    c.hline(6, 25, 15, wood[5])
    c.hline(6, 25, 16, wood[4])
    c.rect(6, 17, 25, 19, wood[3])
    c.hline(6, 25, 20, darkwood[3])
    c.hline(6, 25, 21, darkwood[1])
    for rx in (9, 12, 19, 22):
        c.vline(rx, 15, 20, wood[5])
        c.px(rx, 15, wood[6])
        c.vline(rx + 1, 15, 20, darkwood[2])
    c.vline(7, 16, 19, yellow[3])
    c.px(7, 15, yellow[4])
    c.vline(24, 16, 19, yellow[2])
    c.px(24, 15, yellow[3])
    # Brass drawer knob
    c.rect(15, 17, 16, 18, yellow[4])
    c.px(15, 17, yellow[5])
    c.px(16, 18, yellow[2])
    c.hline(15, 16, 19, darkwood[1])

    # 5. Giant Book 2 Carcass Sides (x=2..29, y=22..30, slightly stepped wider folio)
    c.px(2, 22, darkwood[0])
    c.px(3, 22, wood[5])
    c.px(28, 22, darkwood[3])
    c.px(29, 22, darkwood[0])
    # Upper walnut cover board at sides
    c.px(2, 23, darkwood[0])
    c.hline(3, 5, 23, wood[4])
    c.hline(26, 28, 23, wood[2])
    c.px(29, 23, darkwood[0])
    # Recessed cream page blocks on left & right flanks
    c.vline(2, 24, 28, cream[0])
    c.vline(3, 24, 28, cream[5])
    c.vline(4, 24, 28, cream[4])
    c.px(3, 25, cream[3])
    c.px(3, 27, cream[3])
    c.vline(27, 24, 28, cream[3])
    c.vline(28, 24, 28, cream[2])
    c.px(28, 25, cream[1])
    c.px(28, 27, cream[1])
    c.vline(29, 24, 28, cream[0])
    # Lower walnut cover board at sides
    c.px(2, 29, darkwood[0])
    c.hline(3, 5, 29, wood[3])
    c.hline(26, 28, 29, darkwood[3])
    c.px(29, 29, darkwood[0])
    c.rect(5, 23, 26, 29, darkwood[0])

    # 6. Giant Book 3 Bottom Heavy Tome (x=1..30, y=30..40, drawn before overhanging red drawer)
    c.hline(1, 30, 30, darkwood[0])
    c.px(2, 30, wood[5])
    c.px(29, 30, darkwood[3])
    c.px(1, 30, darkwood[0])
    c.px(30, 30, darkwood[0])
    # Upper walnut board of Book 3
    c.px(1, 31, darkwood[0])
    c.hline(2, 15, 31, wood[4])
    c.hline(16, 29, 31, wood[2])
    c.px(30, 31, darkwood[0])
    # Left & right recessed cream page blocks of Book 3
    c.vline(1, 32, 38, cream[0])
    c.vline(2, 32, 38, cream[5])
    c.vline(3, 32, 38, cream[4])
    c.vline(4, 32, 38, cream[3])
    c.hline(2, 3, 34, cream[3])
    c.hline(2, 3, 36, cream[3])
    c.vline(27, 32, 38, cream[2])
    c.vline(28, 32, 38, cream[3])
    c.vline(29, 32, 38, cream[2])
    c.hline(28, 29, 34, cream[1])
    c.hline(28, 29, 36, cream[1])
    c.vline(30, 32, 38, cream[0])
    # Lower walnut cover board of Book 3
    c.px(1, 39, darkwood[0])
    c.hline(2, 15, 39, wood[3])
    c.hline(16, 29, 39, darkwood[3])
    c.px(30, 39, darkwood[0])
    c.hline(1, 30, 40, darkwood[0])

    # Book 3 central deep-walnut spine drawer front (x=5..26, y=31..39)
    c.vline(5, 31, 39, darkwood[0])
    c.vline(26, 31, 39, darkwood[0])
    c.rect(6, 32, 25, 38, darkwood[4])
    c.hline(6, 25, 36, wood[3])
    c.hline(6, 25, 37, darkwood[4])
    c.hline(6, 25, 38, darkwood[2])
    c.hline(6, 25, 39, darkwood[1])
    for rx in (9, 12, 19, 22):
        c.vline(rx, 32, 38, wood[4])
        c.vline(rx + 1, 32, 38, darkwood[2])
    c.vline(7, 32, 38, yellow[2])
    c.vline(24, 32, 38, yellow[1])
    c.rect(15, 36, 16, 37, yellow[4])
    c.px(15, 36, yellow[5])
    c.px(16, 37, yellow[2])

    # 7. Pulled-Forward RED SPINE Drawer & Exposed PALE WOODEN TRAY
    # Drop shadow cast by overhanging red drawer onto Book 3
    c.hline(5, 26, 35, darkwood[1])

    # Exposed Pale Wooden Tray (3/4 top interior view, x=6..25, y=23..27)
    c.vline(6, 23, 27, cedar[0])
    c.vline(25, 23, 27, cedar[0])
    # Left & right pale-wood tray side walls
    c.vline(7, 23, 27, cedar[6])
    c.px(7, 23, cedar[4])
    c.vline(24, 23, 27, cedar[5])
    c.px(24, 23, cedar[3])
    # Hollow interior depth shading & bright pale wood floor
    c.vline(8, 23, 27, cedar[3])
    c.hline(8, 23, 23, cedar[2])
    c.hline(9, 23, 24, cedar[5])
    c.rect(9, 25, 23, 27, cedar[6])
    # Pale wood grain highlights & center tray divider
    c.hline(10, 14, 26, cream[6])
    c.hline(19, 22, 25, cream[6])
    c.vline(16, 24, 27, cedar[5])
    c.px(16, 25, cream[6])
    c.vline(17, 24, 27, cedar[3])

    # Pulled-Forward Red Book Spine Front (x=5..26, y=27..34)
    c.rect(5, 27, 26, 34, red[0])
    # 3/4 Top lip of red book spine (y=28)
    c.hline(6, 21, 28, red[5])
    c.hline(22, 25, 28, red[4])
    # Rounded red leather book-spine front face (y=29..33)
    c.hline(6, 25, 29, red[4])
    c.rect(6, 30, 25, 31, red[3])
    c.hline(6, 25, 32, red[2])
    c.hline(6, 25, 33, red[1])
    # 4 Raised spine binding ribs & gold foil fillets
    for rx in (9, 12, 19, 22):
        c.px(rx, 28, red[5])
        c.vline(rx, 29, 32, red[4])
        c.px(rx, 29, red[5])
        c.px(rx, 33, red[2])
        c.vline(rx + 1, 29, 33, red[1])
    c.vline(7, 29, 32, yellow[4])
    c.px(7, 28, yellow[5])
    c.vline(24, 29, 32, yellow[3])
    c.px(24, 28, yellow[4])
    # Gilt brass drawer pull / spine plate
    c.rect(14, 30, 17, 32, yellow[2])
    c.rect(15, 30, 16, 31, yellow[4])
    c.px(15, 30, yellow[5])
    c.px(16, 31, yellow[3])

    return c.img


def draw_index_tab_folding_screen():
    c = SpriteCanvas(48, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    cream = P["cream"]
    kuro = P["kuro"]
    yellow = P["yellow"]
    red = P["red"]
    blue = P["blue"]
    green = P["green"]
    asphalt = P["asphalt"]

    def y_top_for_x(x):
        if 8 <= x <= 18:
            return 2 + (x - 8) // 2
        if 19 <= x <= 28:
            return 7 - (x - 18) // 2
        if 29 <= x <= 39:
            return 2 + (x - 29) // 2
        return 2

    # 1. Zigzag ground contact shadow beneath panels & feet
    for x in range(8, 40):
        yb = y_top_for_x(x) + 21
        c.px(x, yb + 1, asphalt[1])
        c.px(x, yb + 2, asphalt[1])

    # Deeper contact shadow pools under the 4 dark trestle feet
    c.rect(6, 23, 11, 25, asphalt[1])
    c.rect(7, 24, 10, 25, asphalt[0])

    c.rect(16, 28, 21, 30, asphalt[1])
    c.rect(17, 28, 20, 29, asphalt[0])

    c.rect(26, 23, 31, 25, asphalt[1])
    c.rect(27, 24, 30, 25, asphalt[0])

    c.rect(37, 28, 42, 30, asphalt[1])
    c.rect(38, 28, 41, 29, asphalt[0])

    # 2. Dark perpendicular trestle/skid feet (`kuro` ramp)
    # Foot 1 (back-left outer post)
    c.rect(7, 20, 10, 25, kuro[0])
    c.rect(8, 21, 9, 23, kuro[4])
    c.px(8, 22, kuro[5])
    c.hline(8, 9, 24, kuro[2])

    # Foot 3 (back-center hinge post)
    c.rect(27, 20, 30, 25, kuro[0])
    c.rect(28, 21, 29, 23, kuro[4])
    c.px(28, 22, kuro[5])
    c.hline(28, 29, 24, kuro[2])

    # 3. Three Hinged Zigzag Parchment Panels (x=8..39)
    for x in range(8, 40):
        yt = y_top_for_x(x)
        in_shaded_mid = 19 <= x <= 28

        # Top outline + 3/4 flat top wooden rail plane (yt .. yt+3)
        c.px(x, yt, wood[0])
        if not in_shaded_mid:
            c.px(x, yt + 1, cedar[5])
            c.px(x, yt + 2, cedar[6])
            c.px(x, yt + 3, wood[5])
        else:
            c.px(x, yt + 1, wood[4])
            c.px(x, yt + 2, wood[5])
            c.px(x, yt + 3, wood[3])

        # Inner upper moulding
        c.px(x, yt + 4, wood[1] if in_shaded_mid else wood[2])

        # Parchment interior column (yt+5 .. yt+17)
        for dy in range(5, 18):
            y = yt + dy
            if not in_shaded_mid:
                col = cream[6] if (dy <= 8 and (x in range(10, 14) or x in range(30, 34))) else cream[5]
                if dy >= 15:
                    col = cream[4]
            else:
                col = cream[4] if dy <= 9 else cream[3]
                if dy >= 16:
                    col = cream[2]
            c.px(x, y, col)

        # Ruled library index lines on parchment
        if x in range(11, 17) or x in range(31, 37):
            c.px(x, yt + 7, cream[2])
            c.px(x, yt + 10, cream[3])
            c.px(x, yt + 13, cream[3])
            c.px(x, yt + 16, cream[3])
        elif x in range(21, 27):
            c.px(x, yt + 7, cream[1])
            c.px(x, yt + 10, cream[2])
            c.px(x, yt + 13, cream[2])
            c.px(x, yt + 16, cream[2])

        # Lower wooden frame rail (yt+18 .. yt+20)
        if not in_shaded_mid:
            c.px(x, yt + 18, wood[5])
            c.px(x, yt + 19, wood[3])
        else:
            c.px(x, yt + 18, wood[3])
            c.px(x, yt + 19, wood[1])
        c.px(x, yt + 20, wood[0])

    # Vertical wooden stiles & fold seams
    # Left outer stile (x=8..9)
    c.vline(8, 2, 22, wood[0])
    c.vline(9, 5, 20, wood[5])
    c.px(9, 3, cedar[5])
    c.px(9, 4, cedar[6])

    # Hinge 1 front fold stiles (x=18..19, y=7..27)
    c.vline(18, 10, 25, wood[4])
    c.vline(19, 10, 25, wood[1])

    # Hinge 2 back fold stiles (x=28..29, y=2..22)
    c.vline(28, 5, 20, wood[1])
    c.vline(29, 5, 20, wood[5])

    # Right outer stile & 3D side edge (x=38..40)
    c.vline(38, 10, 25, wood[4])
    c.vline(39, 10, 25, wood[2])
    c.vline(40, 7, 27, wood[0])

    # Front dark trestle feet (Foot 2 at x=17..20, Foot 4 at x=38..41)
    c.rect(17, 25, 20, 30, kuro[0])
    c.rect(18, 26, 19, 27, kuro[3])
    c.px(18, 28, kuro[5])
    c.px(19, 28, kuro[4])
    c.px(18, 29, kuro[3])
    c.px(19, 29, kuro[2])

    c.rect(38, 25, 41, 30, kuro[0])
    c.rect(39, 26, 40, 27, kuro[3])
    c.px(39, 28, kuro[4])
    c.px(40, 28, kuro[3])
    c.px(39, 29, kuro[2])
    c.px(40, 29, kuro[1])

    # Brass hinges joining the three panels
    for hy in (12, 21):
        c.rect(18, hy, 19, hy + 1, yellow[4])
        c.px(18, hy, yellow[5])
        c.px(19, hy + 1, yellow[2])
    for hy in (7, 16):
        c.rect(28, hy, 29, hy + 1, yellow[4])
        c.px(28, hy, yellow[5])
        c.px(29, hy + 1, yellow[2])

    # 4. Large Red, Blue, and Green Index Tabs Stepping Down Both Outer Edges
    left_tabs = [
        (4, red),
        (10, blue),
        (16, green),
    ]
    for ty, ramp in left_tabs:
        c.rect(1, ty, 8, ty + 4, ramp[0])
        # 3/4 top edge thickness
        c.hline(2, 8, ty + 1, ramp[5])
        # Front face & clamp collar into parchment edge
        c.hline(2, 9, ty + 2, ramp[4])
        c.hline(2, 8, ty + 3, ramp[3])
        c.px(9, ty + 1, ramp[0])
        c.px(9, ty + 3, ramp[0])
        # Cream index label stripe & brass rivet
        c.hline(3, 6, ty + 2, cream[6])
        c.px(8, ty + 2, yellow[5])

    right_tabs = [
        (9, red),
        (15, blue),
        (21, green),
    ]
    for ty, ramp in right_tabs:
        c.rect(39, ty, 46, ty + 4, ramp[0])
        # 3/4 top edge thickness
        c.hline(39, 45, ty + 1, ramp[5])
        c.px(45, ty + 1, ramp[4])
        # Front face (slightly shaded on right) & clamp collar
        c.hline(38, 45, ty + 2, ramp[3])
        c.hline(39, 45, ty + 3, ramp[2])
        c.px(38, ty + 1, ramp[0])
        c.px(38, ty + 3, ramp[0])
        # Cream index label stripe & brass rivet
        c.hline(41, 44, ty + 2, cream[5])
        c.px(39, ty + 2, yellow[4])

    return c.img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-librarian-satchel-tree", (32, 48), draw_librarian_satchel_tree),
        ("fa-book-shaped-drawer-cabinet", (32, 48), draw_book_shaped_drawer_cabinet),
        ("fa-index-tab-folding-screen", (48, 32), draw_index_tab_folding_screen),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()