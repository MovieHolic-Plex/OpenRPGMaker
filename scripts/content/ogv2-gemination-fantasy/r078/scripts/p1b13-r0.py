import math
import os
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0, x1, y, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x, y0, y1, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

    def poly(self, pts, col):
        self.draw.polygon(pts, fill=col)


def is_mask_edge(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_sea_chest_concertina():
    c = Canvas(48, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    maple = PAL["maple"]
    cwhite = PAL["coolwhite"]
    steel = PAL["steel"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # Soft opaque ground contact shadow
    c.rect(4, 28, 44, 29, asphalt[0])
    c.hline(6, 43, 30, ink[0])
    c.put(3, 28, asphalt[1])
    c.put(45, 28, asphalt[1])
    c.put(45, 29, asphalt[0])

    # Side iron cleats & rope beckets (handles)
    c.put(2, 20, steel[0])
    c.put(2, 21, steel[3])
    c.put(1, 21, steel[0])
    c.vline(1, 22, 24, straw[0])
    c.put(2, 25, straw[0])
    c.put(2, 22, straw[3])
    c.put(2, 23, straw[2])
    c.put(2, 24, straw[1])

    c.put(45, 20, steel[0])
    c.put(45, 21, steel[2])
    c.put(46, 21, steel[0])
    c.vline(46, 22, 24, straw[0])
    c.put(45, 25, straw[0])
    c.put(45, 22, straw[2])
    c.put(45, 23, straw[1])
    c.put(45, 24, straw[1])

    # Sea chest outer silhouette (x=3..44, y=8..28)
    c.rect(3, 8, 44, 28, wood[0])

    # Sea chest top plane (shallow open rim + fitted interior tray: y=8..18)
    c.hline(4, 25, 9, cedar[5])
    c.hline(26, 43, 9, cedar[4])
    c.hline(4, 15, 9, cedar[6])
    c.vline(4, 9, 18, cedar[5])
    c.vline(5, 10, 17, wood[5])
    c.vline(42, 10, 17, wood[2])
    c.vline(43, 9, 18, wood[4])

    # Fitted velvet-lined interior compartments (x=6..41, y=10..17)
    c.rect(6, 10, 41, 17, maple[1])
    c.hline(6, 41, 10, maple[0])
    c.vline(6, 10, 17, maple[0])
    # Lit floor patches in visible left/right velvet pockets
    c.rect(7, 13, 11, 16, maple[2])
    c.put(8, 15, maple[3])
    c.rect(37, 13, 40, 16, maple[2])
    # Fitted wooden tray partitions cradling the instrument
    c.vline(11, 10, 17, wood[2])
    c.vline(12, 10, 17, wood[4])
    c.hline(6, 11, 13, wood[3])
    c.hline(6, 11, 14, wood[1])
    c.vline(35, 10, 17, wood[3])
    c.vline(36, 10, 17, wood[1])
    c.hline(36, 41, 13, wood[3])
    c.hline(36, 41, 14, wood[1])

    # Front rim top surface (y=18) & front overhang lip (y=19)
    c.hline(6, 41, 17, wood[0])
    c.hline(4, 34, 18, cedar[5])
    c.hline(35, 43, 18, cedar[4])
    c.hline(4, 32, 19, wood[5])
    c.hline(33, 43, 19, wood[4])

    # Sea chest front face (y=20..27)
    c.hline(4, 43, 20, wood[1])
    c.rect(4, 21, 43, 23, wood[4])
    c.rect(5, 21, 18, 22, wood[5])
    c.rect(36, 21, 43, 23, wood[3])
    c.hline(4, 43, 24, wood[1])  # plank seam
    c.rect(4, 25, 43, 26, wood[3])
    c.hline(5, 28, 25, wood[4])
    c.rect(37, 25, 43, 26, wood[2])
    c.hline(4, 43, 27, wood[1])
    c.vline(43, 20, 27, wood[1])

    # Subtle oak/teak grain streaks on front planks
    for gx, gy in ((8, 22), (9, 22), (14, 23), (15, 23), (30, 22), (31, 22), (11, 26), (12, 26), (33, 26)):
        c.put(gx, gy, wood[2])
    for gx, gy in ((7, 21), (8, 21), (16, 25), (17, 25)):
        c.put(gx, gy, wood[6])

    # Brass corner brackets on chest
    # Top-left & top-right corner bindings
    c.rect(3, 8, 6, 10, yellow[0])
    c.put(4, 9, yellow[5])
    c.put(5, 9, yellow[4])
    c.put(4, 10, yellow[4])

    c.rect(41, 8, 44, 10, yellow[0])
    c.put(42, 9, yellow[4])
    c.put(43, 9, yellow[3])
    c.put(43, 10, yellow[3])

    # Front rim & bottom brass corners
    for bx, is_left in ((3, True), (41, False)):
        hi = yellow[5] if is_left else yellow[3]
        mid = yellow[3] if is_left else yellow[2]
        lo = yellow[2] if is_left else yellow[1]
        c.rect(bx, 18, bx + 3, 21, yellow[0])
        c.hline(bx + 1, bx + 2, 18, hi)
        c.hline(bx + 1, bx + 2, 19, mid)
        c.put(bx + (1 if is_left else 2), 20, lo)

        c.rect(bx, 25, bx + 3, 28, yellow[0])
        c.put(bx + (1 if is_left else 2), 26, hi)
        c.hline(bx + 1, bx + 2, 27, mid)

    # Center brass lock escutcheon
    c.rect(21, 19, 26, 25, yellow[0])
    c.rect(22, 19, 25, 24, yellow[3])
    c.put(22, 19, yellow[5])
    c.put(23, 19, yellow[4])
    c.vline(22, 20, 23, yellow[4])
    c.vline(25, 20, 24, yellow[2])
    c.put(23, 21, wood[0])
    c.put(24, 21, wood[0])
    c.put(23, 22, wood[0])
    c.put(23, 23, yellow[1])

    # Cast shadow of open concertina across chest rim & tray
    c.hline(8, 40, 18, wood[2])
    c.hline(9, 39, 19, wood[1])
    c.hline(11, 37, 20, wood[0])

    # --- BLUE CONCERTINA (x=6..41, y=4..18) ---
    # 1. Wide cream bellows forming a 5-pleat zigzag (x=14..33, 5 pleats * 4px)
    for pleat in range(5):
        bx = 14 + pleat * 4
        # Column offsets inside each 4px zigzag pleat:
        # dx=0: inner valley crease (top=6, mid=10, bot=16)
        # dx=1: left-facing lit facet (top=5, mid=11, bot=17)
        # dx=2: outer crest ridge     (top=4, mid=11, bot=18)
        # dx=3: right-facing shaded   (top=5, mid=11, bot=17)
        specs = [
            (0, 6, 10, 16, cream[2], cream[1], blue[1]),
            (1, 5, 11, 17, cream[5], cream[4], blue[3]),
            (2, 4, 11, 18, cream[6], cream[5], blue[4]),
            (3, 5, 11, 17, cream[3], cream[2], blue[2]),
        ]
        for dx, ty, my, by, top_col, front_col, gusset_col in specs:
            x = bx + dx
            c.put(x, ty, cream[0])
            for y in range(ty + 1, my):
                c.put(x, y, top_col)
            # Highlight boost near peak on lit left slope
            if dx == 1:
                c.put(x, ty + 1, cream[6])
            # Blue leather bellows diamond corner trim along the 3/4 horizon ridge
            c.put(x, my, gusset_col)
            if dx == 2:
                c.put(x, my + 1, blue[3])
                f_start = my + 2
            else:
                f_start = my + 1
            for y in range(f_start, by):
                c.put(x, y, front_col)
            c.put(x, by, cream[0])

    # 2. Left hexagonal end: dark wooden endplate + blue concertina body + inner darkwood frame (x=6..13)
    # Outer dark wooden hexagonal endplate (x=6..9, y=5..17)
    c.vline(6, 8, 15, dwood[0])
    c.put(7, 6, dwood[0])
    c.put(7, 7, dwood[0])
    c.put(8, 5, dwood[0])
    c.put(9, 5, dwood[0])
    c.put(7, 16, dwood[0])
    c.put(8, 17, dwood[0])
    c.put(9, 17, dwood[0])
    # Leather hand strap on far left
    c.vline(6, 9, 14, cedar[0])
    c.vline(7, 9, 14, cedar[4])
    c.put(7, 9, cedar[5])
    c.put(7, 14, cedar[2])
    # Darkwood beveled endplate face & top
    c.put(8, 6, dwood[5])
    c.put(9, 6, dwood[5])
    c.put(8, 7, dwood[4])
    c.put(9, 7, dwood[4])
    c.vline(8, 8, 15, dwood[4])
    c.vline(9, 8, 15, dwood[3])
    c.put(8, 16, dwood[2])
    c.put(9, 16, dwood[1])
    # Silver melody buttons on left endplate
    for by in (9, 11, 13, 15):
        c.put(8, by, cwhite[5])

    # Blue concertina hexagonal body barrel (x=10..12, y=5..18)
    c.hline(10, 12, 5, blue[0])
    c.hline(10, 12, 6, blue[5])
    c.hline(10, 12, 7, blue[4])
    c.rect(10, 8, 12, 10, blue[4])
    c.put(10, 8, blue[5])
    c.rect(10, 11, 12, 13, blue[3])
    c.rect(10, 14, 12, 15, blue[2])
    c.hline(10, 12, 16, blue[1])
    c.hline(10, 12, 17, blue[0])
    # Fretwork highlight dots on blue casing
    c.put(11, 9, blue[5])
    c.put(11, 12, blue[4])

    # Inner dark wooden bellows-end frame (x=13, y=5..17)
    c.put(13, 5, dwood[0])
    c.vline(13, 6, 8, dwood[5])
    c.vline(13, 9, 13, dwood[3])
    c.vline(13, 14, 16, dwood[2])
    c.put(13, 17, dwood[0])

    # 3. Right hexagonal end: inner darkwood frame + blue concertina body + dark wooden endplate (x=34..41)
    # Inner dark wooden bellows-end frame (x=34, y=5..17)
    c.put(34, 5, dwood[0])
    c.vline(34, 6, 8, dwood[4])
    c.vline(34, 9, 13, dwood[3])
    c.vline(34, 14, 16, dwood[1])
    c.put(34, 17, dwood[0])

    # Blue concertina hexagonal body barrel (x=35..37, y=5..17)
    c.hline(35, 37, 5, blue[0])
    c.hline(35, 37, 6, blue[5])
    c.hline(35, 37, 7, blue[4])
    c.rect(35, 8, 37, 10, blue[3])
    c.put(35, 8, blue[4])
    c.rect(35, 11, 37, 13, blue[2])
    c.rect(35, 14, 37, 16, blue[1])
    c.hline(35, 37, 17, blue[0])
    c.put(36, 9, blue[4])
    c.put(36, 12, blue[3])

    # Outer dark wooden hexagonal endplate (x=38..41, y=5..17)
    c.put(38, 5, dwood[0])
    c.put(39, 5, dwood[0])
    c.put(40, 6, dwood[0])
    c.put(40, 7, dwood[0])
    c.vline(41, 8, 15, dwood[0])
    c.put(40, 16, dwood[0])
    c.put(39, 17, dwood[0])
    c.put(38, 17, dwood[0])

    c.put(38, 6, dwood[4])
    c.put(39, 6, dwood[4])
    c.put(38, 7, dwood[3])
    c.put(39, 7, dwood[3])
    c.vline(38, 8, 15, dwood[3])
    c.vline(39, 8, 15, dwood[2])
    c.vline(40, 8, 15, dwood[1])
    c.put(38, 16, dwood[1])
    c.put(39, 16, dwood[1])
    for by in (9, 11, 13, 15):
        c.put(39, by, cwhite[3])
    c.vline(40, 10, 14, cedar[2])

    return c.img


def draw_kelp_sheet_press():
    c = Canvas(32, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    straw = PAL["straw"]
    stone = PAL["stone"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # Ground contact shadow under boards & spilling kelp sheets
    c.rect(7, 28, 28, 29, asphalt[0])
    c.hline(9, 27, 30, ink[0])
    c.put(29, 28, asphalt[1])
    c.rect(2, 26, 7, 28, asphalt[0])
    c.hline(3, 6, 28, ink[0])

    # Bottom oak board cleats/battens (y=27..29)
    for cx0 in (10, 22):
        c.rect(cx0, 27, cx0 + 3, 29, wood[0])
        c.put(cx0 + 1, 28, wood[3])
        c.put(cx0 + 2, 28, wood[2])

    # Bottom oak board (x=7..28, y=22..27)
    c.rect(7, 22, 28, 27, wood[0])
    c.hline(8, 27, 23, cedar[5])
    c.hline(8, 24, 24, cedar[4])
    c.hline(25, 27, 24, cedar[3])
    c.hline(8, 23, 25, wood[4])
    c.hline(24, 27, 25, wood[2])
    c.hline(8, 27, 26, wood[2])
    c.hline(23, 27, 26, wood[1])
    c.put(12, 25, wood[3])
    c.put(13, 25, wood[3])
    c.put(19, 24, wood[5])
    c.put(20, 24, wood[5])

    # Compressed broad olive seaweed stack visible along front & right gap (x=7..28, y=19..23)
    c.rect(7, 20, 28, 22, moss[0])
    c.hline(8, 27, 20, foliage[0])
    c.hline(8, 26, 21, moss[2])
    c.hline(8, 26, 22, moss[3])
    # Layered olive sheet edges & slight front ruffles peeking out of the press seam
    for rx, col in ((10, moss[4]), (11, moss[3]), (15, moss[4]), (16, moss[4]), (17, moss[2]), (21, moss[3]), (22, moss[4]), (25, moss[2])):
        c.put(rx, 21, col)
    for rx, col in ((9, moss[4]), (12, moss[2]), (13, moss[1]), (16, moss[5]), (18, moss[2]), (22, moss[3]), (23, moss[2])):
        c.put(rx, 22, col)
    # Small front ruffle bump at x=15..18, y=23
    c.hline(14, 18, 23, moss[0])
    c.put(15, 22, moss[4])
    c.put(16, 22, moss[5])

    # --- BROAD RUFFLED OLIVE SEAWEED SHEETS SPILLING FROM LEFT SIDE (x=1..10, y=11..27) ---
    # Sheet A: Upper-back olive frond fanning up-left (x=2..9, y=11..17)
    sheet_a = set()
    a_spans = {
        11: (4, 7),
        12: (2, 8),
        13: (2, 9),
        14: (3, 9),
        15: (2, 9),
        16: (3, 9),
        17: (4, 9),
    }
    for y, (x0, x1) in a_spans.items():
        for x in range(x0, x1 + 1):
            sheet_a.add((x, y))
    for x, y in sheet_a:
        if is_mask_edge(sheet_a, x, y) and x < 9:
            c.put(x, y, moss[0])
        else:
            wave = (x + y) % 3
            if y <= 13 and wave == 0:
                c.put(x, y, moss[5])
            elif wave == 0:
                c.put(x, y, moss[4])
            elif wave == 1:
                c.put(x, y, moss[3])
            else:
                c.put(x, y, moss[2])

    # Sheet C: Lower draping ruffled olive sheet spilling over bottom board corner (x=2..9, y=20..27)
    sheet_c = set()
    c_spans = {
        20: (4, 9),
        21: (3, 9),
        22: (2, 9),
        23: (2, 9),
        24: (2, 8),
        25: (2, 8),
        26: (3, 7),
        27: (3, 5),
    }
    for y, (x0, x1) in c_spans.items():
        for x in range(x0, x1 + 1):
            sheet_c.add((x, y))
    sheet_c.add((6, 27))
    sheet_c.add((7, 27))
    for x, y in sheet_c:
        if is_mask_edge(sheet_c, x, y) and not (x >= 8 and 20 <= y <= 22):
            c.put(x, y, moss[0])
        else:
            # Vertical pleated ruffle ridges
            if x in (3, 6):
                c.put(x, y, moss[4] if y < 25 else moss[3])
            elif x == 4:
                c.put(x, y, moss[2] if y < 24 else moss[1])
            elif x == 5:
                c.put(x, y, moss[3])
            else:
                c.put(x, y, moss[2])
    c.put(3, 23, moss[5])
    c.put(6, 23, moss[4])

    # Sheet B: Broad main olive kelp sheet emerging prominently in center-left with S-wave ruffles (x=1..9, y=14..23)
    sheet_b = set()
    b_spans = {
        14: (5, 9),
        15: (2, 9),
        16: (1, 9),
        17: (1, 9),
        18: (2, 9),
        19: (1, 9),
        20: (1, 9),
        21: (2, 8),
        22: (3, 7),
    }
    for y, (x0, x1) in b_spans.items():
        for x in range(x0, x1 + 1):
            sheet_b.add((x, y))
    for x, y in sheet_b:
        if is_mask_edge(sheet_b, x, y) and x < 8:
            c.put(x, y, moss[0])
        else:
            # Undulating diagonal ruffle crests and troughs
            phase = (x - y) % 4
            if x >= 7:
                c.put(x, y, moss[1] if y >= 19 else moss[2])
            elif phase == 0:
                c.put(x, y, moss[5] if y <= 18 else moss[4])
            elif phase == 1:
                c.put(x, y, moss[4])
            elif phase == 2:
                c.put(x, y, moss[3])
            else:
                c.put(x, y, moss[1])
    # Glossy olive midrib highlight on broad main blade
    c.put(3, 16, moss[5])
    c.put(4, 17, straw[4])
    c.put(5, 17, moss[5])
    c.put(2, 19, moss[5])
    c.put(3, 20, moss[4])

    # --- TOP OAK BOARD (x=7..28, y=9..20) drawn over the right portion of kelp sheets ---
    c.rect(7, 9, 28, 20, wood[0])
    # 3/4 Top plane of oak board (x=8..27, y=10..16)
    c.rect(8, 10, 27, 16, cedar[4])
    c.hline(8, 21, 10, cedar[6])
    c.hline(22, 26, 10, cedar[5])
    c.vline(8, 10, 16, cedar[5])
    c.rect(9, 11, 15, 14, cedar[5])
    c.vline(27, 10, 16, cedar[3])

    # Oak woodgrain streaks & corner pegs on top plane
    for gx, gy, col in (
        (10, 12, cedar[3]), (11, 12, cedar[3]), (12, 12, cedar[3]),
        (22, 12, cedar[3]), (23, 12, cedar[3]), (24, 12, cedar[3]),
        (9, 15, cedar[3]), (10, 15, cedar[3]), (19, 15, cedar[3]), (20, 15, cedar[3]),
        (24, 14, wood[4]), (25, 14, wood[4]),
    ):
        c.put(gx, gy, col)
    # Corner oak guide dowels
    c.put(9, 13, wood[3])
    c.put(26, 13, wood[2])

    # Top board front bevel & front thickness (y=17..19)
    c.hline(8, 23, 17, cedar[5])
    c.hline(24, 27, 17, cedar[4])
    c.hline(8, 13, 17, cedar[6])
    c.hline(8, 24, 18, wood[4])
    c.hline(25, 27, 18, wood[3])
    c.hline(8, 23, 19, wood[2])
    c.hline(24, 27, 19, wood[1])
    c.put(14, 18, wood[3])
    c.put(15, 18, wood[3])
    c.put(20, 18, wood[5])

    # Contact shadow of heavy beach-stone weight on top oak board
    c.rect(12, 12, 24, 14, wood[2])
    c.rect(14, 13, 23, 14, wood[1])
    c.hline(15, 22, 15, cedar[2])
    c.put(24, 13, cedar[2])

    # --- BEACH-STONE WEIGHT (x=11..23, y=2..13) ---
    cobble = set()
    cx, cy = 17.0, 7.5
    rx, ry = 6.2, 5.6
    for y in range(2, 14):
        for x in range(11, 24):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Slightly flatter resting base, smooth rounded river/beach stone dome
            asym = 0.06 * dx - 0.05 * dy
            if dx * dx + dy * dy + asym <= 1.0:
                cobble.add((x, y))

    for x, y in cobble:
        if is_mask_edge(cobble, x, y):
            c.put(x, y, stone[0])
        else:
            # Directional top-left lighting across smooth ellipsoid
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            light = -0.62 * nx - 0.72 * ny
            if light > 0.48:
                col = stone[6]
            elif light > 0.18:
                col = stone[5]
            elif light > -0.14:
                col = stone[4]
            elif light > -0.44:
                col = stone[3]
            elif light > -0.68:
                col = stone[2]
            else:
                col = stone[1]
            c.put(x, y, col)

    # Signature water-worn coastal quartz mineral band wrapping the beach stone
    vein = [(12, 8), (13, 8), (14, 8), (15, 7), (16, 7), (17, 7), (18, 6), (19, 6), (20, 6), (21, 5), (22, 5)]
    for vx, vy in vein:
        if (vx, vy) in cobble and not is_mask_edge(cobble, vx, vy):
            c.put(vx, vy, stone[6] if vx <= 17 else stone[5])
    # Extra top-left specular pebble sheen
    c.put(14, 4, stone[6])
    c.put(15, 4, stone[6])
    c.put(14, 5, stone[6])

    return c.img


def draw_corkscrew_shell_statue():
    c = Canvas(32, 32)
    pave = PAL["pavement"]
    conc = PAL["concrete"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    fwood = PAL["floorwood"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # Ground contact shadow around square granite plinth
    c.rect(5, 28, 27, 29, asphalt[0])
    c.hline(7, 25, 30, ink[0])
    c.put(4, 28, asphalt[0])
    c.put(28, 28, asphalt[1])

    # --- SQUARE GRANITE PLINTH (x=5..26, y=16..28) ---
    # Main block outline (x=6..25, y=16..26) + stepped foot (x=5..26, y=26..28)
    c.rect(6, 16, 25, 26, pave[0])
    c.rect(5, 26, 26, 28, pave[0])

    # 3/4 Top plane of square granite plinth (x=7..24, y=17..20)
    c.rect(7, 17, 24, 20, conc[4])
    c.hline(7, 18, 17, conc[5])
    c.vline(7, 17, 20, conc[5])
    # Granite speckles on top face
    for gx, gy, col in (
        (8, 18, conc[6]), (11, 17, conc[6]), (21, 18, pave[3]),
        (23, 19, pave[3]), (9, 20, pave[4]), (22, 17, conc[5]),
    ):
        c.put(gx, gy, col)

    # Cast shadow of bronze shell statue across top plane of plinth
    c.rect(10, 18, 22, 20, pave[2])
    c.rect(12, 18, 20, 19, pave[1])

    # Front top bevel ridge of plinth (y=21)
    c.hline(7, 20, 21, conc[5])
    c.hline(21, 24, 21, conc[4])
    c.hline(8, 12, 21, conc[6])

    # Plinth front vertical face (x=7..24, y=22..25)
    c.rect(7, 22, 24, 25, pave[3])
    c.vline(7, 22, 25, conc[4])
    c.vline(23, 22, 25, pave[2])
    c.vline(24, 22, 25, pave[1])

    # Chiseled recessed tablet on front of granite plinth (x=9..22, y=22..25)
    c.hline(9, 22, 22, pave[1])
    c.vline(9, 22, 24, pave[1])
    c.rect(10, 23, 21, 24, pave[2])
    c.put(12, 23, pave[3])
    c.put(15, 24, conc[3])
    c.put(18, 23, pave[1])
    c.put(20, 24, pave[3])
    c.hline(9, 22, 25, conc[4])

    # Stepped granite base molding (x=5..26, y=26..28)
    c.hline(6, 20, 26, conc[4])
    c.hline(21, 25, 26, pave[3])
    c.put(6, 26, conc[5])
    c.hline(6, 19, 27, pave[2])
    c.hline(20, 25, 27, pave[1])

    # Bronze pedestal cradle pins mounting the tilted shell to the plinth
    # Left pin
    c.hline(11, 14, 19, cha[0])
    c.put(12, 19, cha[3])
    c.put(13, 19, cha[2])
    c.vline(11, 16, 18, cha[0])
    c.vline(12, 16, 18, cha[5])
    c.vline(13, 16, 18, cha[2])
    c.vline(14, 16, 18, cha[0])
    # Right pin
    c.hline(17, 20, 18, cha[0])
    c.put(18, 18, cha[3])
    c.put(19, 18, cha[2])
    c.vline(17, 13, 17, cha[0])
    c.vline(18, 13, 17, cha[5])
    c.vline(19, 13, 17, cha[2])
    c.vline(20, 13, 17, cha[0])

    # --- BRONZE SPIRAL-SHELL STATUE TILTING ACROSS THE PLINTH ---
    # Axis tilts from lower-left flared golden lip (7, 14) up-right to pointed crown (29, 3)
    angle = math.atan2(-11.0, 22.0)  # ~ -26.565 deg
    ca = math.cos(angle)
    sa = math.sin(angle)

    # Build whorls from pointed crown (right/upper) down-left to main body whorl
    # Each entry: (cx, cy, r_along_axis, r_perp_axis, gold_blend)
    whorls = [
        (25.2, 4.9, 2.3, 2.1, 0.0),
        (22.8, 6.1, 2.6, 2.8, 0.0),
        (19.8, 7.6, 2.9, 3.6, 0.0),
        (16.3, 9.3, 3.3, 4.5, 0.1),
        (12.2, 11.4, 3.9, 5.5, 0.25),
    ]

    shell_pixels = {}

    # 1. Sharp pointed crown spire at upper-right (x=25..29, y=2..6)
    spire_pts = {
        (29, 3): "out",
        (28, 2): "out", (28, 3): "hi", (28, 4): "out",
        (27, 2): "out", (27, 3): "spec", (27, 4): "mid", (27, 5): "out",
        (26, 2): "out", (26, 3): "hi", (26, 4): "mid", (26, 5): "sh", (26, 6): "out",
    }
    for (sx, sy), role in spire_pts.items():
        if role == "out":
            shell_pixels[(sx, sy)] = cha[0]
        elif role == "spec":
            shell_pixels[(sx, sy)] = cha[7]
        elif role == "hi":
            shell_pixels[(sx, sy)] = cha[6]
        elif role == "mid":
            shell_pixels[(sx, sy)] = cha[4]
        else:
            shell_pixels[(sx, sy)] = cha[2]

    # 2. Overlapping corkscrew bronze whorls with deep helical suture grooves
    all_whorl_masks = []
    for cx, cy, ra, rp, gblend in whorls:
        wmask = set()
        for y in range(1, 22):
            for x in range(2, 30):
                dx = x - cx
                dy = y - cy
                # Rotate into tilted shell frame; add slight corkscrew skew
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                u_skew = u + 0.22 * v
                if (u_skew / ra) ** 2 + (v / rp) ** 2 <= 1.0:
                    wmask.add((x, y))
        all_whorl_masks.append((wmask, cx, cy, ra, rp, gblend))

    union_shell = set(spire_pts.keys())
    for wmask, *_ in all_whorl_masks:
        union_shell |= wmask

    # Flared golden lip outer mask at lower-left (x=2..12, y=7..19)
    lip_mask = set()
    lip_spans = {
        7: (5, 8),
        8: (3, 10),
        9: (2, 11),
        10: (2, 11),
        11: (2, 11),
        12: (2, 11),
        13: (2, 11),
        14: (3, 11),
        15: (3, 11),
        16: (4, 10),
        17: (4, 9),
        18: (5, 8),
        19: (5, 7),
    }
    for y, (x0, x1) in lip_spans.items():
        for x in range(x0, x1 + 1):
            lip_mask.add((x, y))
    union_shell |= lip_mask

    # Paint corkscrew whorls back-to-front (from apex toward lip)
    for idx, (wmask, cx, cy, ra, rp, gblend) in enumerate(all_whorl_masks):
        for x, y in wmask:
            if is_mask_edge(union_shell, x, y):
                shell_pixels[(x, y)] = cha[0]
                continue

            dx = x - cx
            dy = y - cy
            u = (dx * ca + dy * sa) / ra
            v = (-dx * sa + dy * ca) / rp

            # Right-side boundary of each whorl forms the deep spiral suture crease
            is_suture = False
            if idx > 0 and (x + 1, y) not in wmask and (x + 1, y) in union_shell:
                is_suture = True
            elif idx > 0 and (x, y - 1) not in wmask and (x + 1, y - 1) in union_shell and u > 0.35:
                is_suture = True

            if is_suture:
                shell_pixels[(x, y)] = cha[1] if v < 0.1 else cha[0]
                continue

            # 3D cylindrical + spherical normal lit from top-left, plus helical flute ridge
            light = -0.45 * u - 0.78 * v
            ridge = 0.16 * math.cos((u * 2.6 - v * 0.9) * math.pi)
            val = light + ridge

            if gblend > 0.15 and u < -0.15:
                # Smooth golden-bronze transition approaching the flared lip
                if val > 0.52:
                    col = yellow[4]
                elif val > 0.22:
                    col = cha[6]
                elif val > -0.10:
                    col = fwood[4]
                elif val > -0.40:
                    col = cha[3]
                else:
                    col = cha[1]
            else:
                if val > 0.56:
                    col = cha[7]
                elif val > 0.32:
                    col = cha[6]
                elif val > 0.08:
                    col = cha[5]
                elif val > -0.18:
                    col = cha[4]
                elif val > -0.44:
                    col = cha[3]
                elif val > -0.66:
                    col = cha[2]
                else:
                    col = cha[1]
            shell_pixels[(x, y)] = col

    # 3. Paint the flared golden lip & dark recessed aperture at the lower-left end
    for x, y in lip_mask:
        if is_mask_edge(union_shell, x, y):
            shell_pixels[(x, y)] = yellow[0] if x <= 9 else cha[0]
            continue
        # Right edge of flared lip curls up over the main bronze body whorl
        if x >= 10 and (x + 1, y) not in lip_mask:
            shell_pixels[(x, y)] = yellow[3] if y <= 13 else yellow[2]
            continue

        # Flared golden trumpet rim lighting (bright top-left wing, rich gold lower siphonal notch)
        lx = (x - 6.5) / 4.5
        ly = (y - 13.0) / 6.0
        glight = -0.55 * lx - 0.75 * ly
        if glight > 0.45:
            shell_pixels[(x, y)] = yellow[5]
        elif glight > 0.12:
            shell_pixels[(x, y)] = yellow[4]
        elif glight > -0.22:
            shell_pixels[(x, y)] = yellow[3]
        elif glight > -0.52:
            shell_pixels[(x, y)] = yellow[2]
        else:
            shell_pixels[(x, y)] = yellow[1]

    # Recessed dark-bronze shell mouth (aperture) & inner golden columella twist
    aperture = {
        10: (5, 8),
        11: (5, 9),
        12: (4, 9),
        13: (4, 9),
        14: (5, 9),
        15: (5, 8),
        16: (6, 7),
    }
    for ay, (ax0, ax1) in aperture.items():
        for ax in range(ax0, ax1 + 1):
            if ax == ax0 or ay == 10:
                shell_pixels[(ax, ay)] = cha[0]
            elif ax <= ax0 + 1:
                shell_pixels[(ax, ay)] = cha[1]
            else:
                shell_pixels[(ax, ay)] = cha[2]

    # Inner spiral columella fold gleaming inside the aperture throat + flared lip rim highlights
    for gx, gy, col in (
        (8, 11, cha[4]), (8, 12, yellow[2]), (9, 12, yellow[3]),
        (8, 13, yellow[3]), (9, 13, yellow[4]), (8, 14, cha[5]),
        (7, 15, cha[3]),
        # Crisp bright golden rim along left/upper flared lip
        (5, 8, yellow[5]), (6, 8, yellow[5]), (4, 9, yellow[5]),
        (3, 10, yellow[5]), (3, 11, yellow[5]), (3, 12, yellow[4]),
        (3, 13, yellow[4]), (4, 14, yellow[4]), (4, 15, yellow[3]),
        (5, 17, yellow[3]), (6, 18, yellow[2]),
    ):
        shell_pixels[(gx, gy)] = col

    # Flush shell statue pixels onto canvas
    for (x, y), col in shell_pixels.items():
        c.put(x, y, col)

    return c.img


def validate_sprite(img, expected_size, sprite_id):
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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sea-chest-concertina", (48, 32), draw_sea_chest_concertina()),
        ("fa-kelp-sheet-press", (32, 32), draw_kelp_sheet_press()),
        ("fa-corkscrew-shell-statue", (32, 32), draw_corkscrew_shell_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()