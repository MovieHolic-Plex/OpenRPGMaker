#!/usr/bin/env python3
"""
Batch c06_b09 — 요리·상차림·주류 테이블 비네트 10종
Modern Objects 2,000 (object-gen-v2, Carbon Medium 1-Pass)
Palette: 100% locked to fable-city.json (pv=0, av=0, #000000 0px)
"""

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
PALETTE_PATH = REPO / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette():
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps = {}
    allowed = set()
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            cols.append(rgb)
            allowed.add(rgb[:3])
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
T = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), T)
        self.px = self.img.load()

    def set(self, x: int, y: int, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return T

    def hline(self, x1: int, x2: int, y: int, c):
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c):
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c):
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, outline, fill=None):
        if fill is not None:
            self.rect(x1 + 1, y1 + 1, x2 - 1, y2 - 1, fill)
        self.hline(x1, x2, y1, outline)
        self.hline(x1, x2, y2, outline)
        self.vline(x1, y1, y2, outline)
        self.vline(x2, y1, y2, outline)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c):
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.01)
                dy = (y - cy) / max(ry, 0.01)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def pts(self, coords, c):
        for x, y in coords:
            self.set(x, y, c)

    def save(self, out_path: Path):
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"Invalid alpha {a} at ({x},{y}) in {out_path.name}"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y}) in {out_path.name}"
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation {(r,g,b)} at ({x},{y}) in {out_path.name}"
        self.img.save(out_path)


# ---------------------------------------------------------------------------
# 1. mo2k-c06-dish-ramen-set (16x16, 1x1)
#    돈코츠 라멘 & 교자 한상 — Black tray holding steaming chashu ramen bowl
#    with soft-boiled egg beside crisp gyoza dumplings
# ---------------------------------------------------------------------------
def draw_ramen_set():
    c = Canvas(16, 16)
    kuro = P["kuro"]
    red = P["red"]
    cream = P["cream"]
    orange = P["orange"]
    yellow = P["yellow"]
    cha = P["cha"]
    white = P["white"]
    foliage = P["foliage"]
    wood = P["wood"]

    # Ground/table shadow under tray (bottom-right)
    c.hline(2, 15, 15, kuro[0])
    c.vline(15, 5, 15, kuro[0])

    # Black lacquer tray: 3/4 rectangular top (x=1..14, y=3..12) + front lip (y=13..14)
    c.rect(1, 3, 14, 12, kuro[2])
    c.hline(2, 13, 3, kuro[3])  # top-back rim highlight
    c.vline(1, 4, 12, kuro[1])
    c.vline(14, 4, 12, kuro[0])
    # Tray inner recessed surface
    c.rect(2, 4, 13, 11, kuro[1])
    # Tray front edge & vertical face (3/4 thickness)
    c.hline(1, 14, 12, red[1])      # dark vermilion lacquer inner trim
    c.hline(1, 14, 13, kuro[2])     # front lip bevel
    c.hline(1, 14, 14, kuro[0])     # front base edge
    c.set(1, 3, T)
    c.set(14, 3, T)

    # Chopsticks resting along front edge of tray (x=3..12, y=12..13)
    c.set(2, 12, red[3])  # chopstick rest (hashioki)
    c.hline(3, 12, 12, cream[5])
    c.hline(3, 11, 13, cedar_c := P["cedar"][4])

    # Ramen Bowl (left side: center ~ x=5.5, y=6.5, rx=4, ry=3 + rounded bowl front y=9..11)
    # Bowl lower body (3/4 front curve, red/black ceramic donburi)
    c.rect(2, 7, 9, 10, red[1])
    c.hline(3, 8, 11, kuro[0])
    c.pts([(2, 10), (9, 10)], kuro[0])
    c.hline(3, 8, 9, red[2])
    c.pts([(3, 10), (4, 10)], red[2])
    c.pts([(7, 10), (8, 10)], red[0])

    # Bowl elliptical rim & creamy tonkotsu broth top
    c.rect(2, 4, 9, 8, red[3])
    c.pts([(2, 4), (9, 4), (2, 8), (9, 8)], kuro[0])
    c.hline(3, 8, 3, red[4])  # back rim highlight
    c.hline(3, 8, 8, red[2])  # front rim lip
    # Milky tonkotsu soup surface (x=3..8, y=4..7)
    c.rect(3, 4, 8, 7, cream[4])
    c.hline(4, 7, 5, yellow[4])  # golden noodle strands

    # Toppings inside ramen bowl:
    # 1) Chashu pork slice (left-top: x=3..5, y=4..6)
    c.pts([(3, 5), (4, 4), (4, 5), (3, 6)], cha[5])
    c.set(4, 6, cha[3])  # seared chashu rim
    c.set(3, 4, cream[6])  # pork fat highlight
    # 2) Ajitama soft-boiled egg half (right-top: x=6..8, y=4..5)
    c.pts([(6, 4), (7, 4), (6, 5), (8, 5)], white[6])
    c.set(7, 5, orange[3])  # jammy orange yolk!
    # 3) Green negi scallions + nori sheet standing at back-left
    c.pts([(2, 2), (3, 2), (2, 3), (3, 3)], foliage[0])  # crisp nori square
    c.set(2, 2, foliage[1])
    c.pts([(5, 6), (6, 6), (5, 7)], foliage[5])  # chopped green onion
    c.set(7, 7, white[6])  # narutomaki swirl white
    c.set(8, 6, P["pink"][3])  # naruto pink center

    # Steam wisps rising above ramen (y=0..2)
    c.pts([(4, 1), (5, 0), (7, 1), (6, 2)], white[5])

    # Gyoza rectangular plate (right side: x=10..13, y=5..10)
    c.rect(10, 5, 13, 10, white[3])
    c.hline(10, 13, 5, white[5])
    c.hline(10, 13, 10, white[1])
    # 3 crispy pan-seared gyoza dumplings lined diagonally
    c.pts([(11, 6), (12, 6)], orange[4])  # seared golden bottom 1
    c.set(10, 6, cream[6])
    c.pts([(11, 8), (12, 8)], orange[3])  # seared golden bottom 2
    c.set(10, 8, cream[5])
    c.pts([(11, 9), (12, 9)], cream[6])   # pleated wrapper
    # Tiny soy dipping dish at top-right (x=11..13, y=3..4)
    c.rect(11, 3, 13, 4, white[5])
    c.set(12, 4, wood[1])  # dark soy/chili dip

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c06-dish-sushi-boat (32x16, 2x1)
#    특선 모둠 초밥 나무배 — Wooden sushi geta boat loaded with vibrant tuna,
#    salmon, shrimp nigiri, and wasabi
# ---------------------------------------------------------------------------
def draw_sushi_boat():
    c = Canvas(32, 16)
    cedar = P["cedar"]
    wood = P["wood"]
    darkwood = P["darkwood"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    white = P["white"]
    foliage = P["foliage"]
    pink = P["pink"]
    kuro = P["kuro"]

    # Ground contact shadow under curved boat hull & geta feet
    c.hline(4, 28, 14, darkwood[0])
    c.hline(7, 25, 15, darkwood[0])

    # Curved Hinoki Wooden Boat Hull (x=1..30, y=3..14)
    # Prow (left pointed bow x=1..5) and Stern (right raised tail x=26..30)
    # Back gunwale (top edge of boat deck in 3/4 view)
    c.hline(7, 25, 4, cedar[5])
    c.hline(5, 7, 5, cedar[5])
    c.hline(25, 27, 5, cedar[4])
    c.pts([(3, 6), (4, 5), (2, 6), (1, 5)], cedar[6])  # upturned bow tip
    c.pts([(1, 6), (2, 7), (3, 7)], cedar[4])
    c.pts([(28, 4), (29, 3), (30, 3)], cedar[5])       # raised stern ornament
    c.pts([(28, 5), (29, 4), (30, 4), (29, 5)], cedar[3])

    # Boat wide flat wooden deck (3/4 top surface: y=5..10, x=4..27)
    for y in range(5, 11):
        xL = 4 if y < 9 else 5
        xR = 27 if y < 9 else 26
        c.hline(xL, xR, y, cedar[4] if y % 2 == 0 else cedar[5])

    # Boat outline at back & tips
    c.hline(7, 25, 3, wood[1])
    c.pts([(5, 4), (6, 4), (4, 4), (2, 5), (1, 4)], wood[1])
    c.pts([(26, 4), (27, 4), (28, 3), (29, 2), (30, 2)], wood[1])
    c.pts([(31, 3), (31, 4), (30, 5)], darkwood[0])

    # Boat 3/4 Front Hull Side Plank (curved wooden front wall y=10..13)
    c.hline(5, 26, 10, cedar[6])   # crisp front deck gunwale highlight
    c.hline(3, 4, 8, cedar[5])
    c.hline(4, 5, 9, cedar[6])
    c.hline(26, 28, 9, cedar[4])
    # Hull side planking
    c.hline(5, 26, 11, cedar[3])
    c.hline(6, 25, 12, wood[4])
    c.hline(7, 24, 13, wood[2])
    # Bow & stern hull taper
    c.pts([(2, 7), (3, 9), (4, 10), (5, 12)], wood[3])
    c.pts([(1, 7), (2, 8), (3, 10), (4, 11), (5, 13), (6, 13)], darkwood[0])
    c.pts([(27, 10), (28, 8), (29, 6), (26, 12), (27, 11)], wood[2])
    c.pts([(25, 13), (26, 13), (27, 12), (28, 10), (29, 8), (30, 6)], darkwood[0])
    # Wooden support feet / stand ribs under hull
    c.rect(9, 13, 11, 14, wood[1])
    c.rect(20, 13, 22, 14, wood[1])

    # Green笹 (Sasa bamboo leaf) liner on the wooden deck
    c.rect(6, 6, 24, 9, foliage[3])
    c.hline(7, 23, 6, foliage[4])
    c.pts([(6, 9), (14, 9), (24, 9)], foliage[2])

    # Vibrant Sushi Assortment on the Sasa leaf!
    # 1) Maguro (Crimson Tuna Nigiri x2: x=7..9, y=5..8)
    # Rice base peeking below
    c.hline(7, 9, 8, white[5])
    c.hline(7, 9, 6, red[3])
    c.hline(7, 9, 7, red[2])
    c.set(8, 6, red[4])  # glossy tuna sheen

    # 2) Salmon Nigiri (Vibrant Orange with white fat stripes: x=11..13, y=5..8)
    c.hline(11, 13, 8, white[5])
    c.rect(11, 6, 13, 7, orange[3])
    c.pts([(11, 6), (13, 7)], orange[5])  # salmon marbling stripe!
    c.set(12, 6, orange[4])

    # 3) Ebi (Shrimp Nigiri with red/white tail: x=15..17, y=5..8)
    c.hline(15, 17, 8, white[5])
    c.pts([(15, 6), (16, 6), (17, 7)], orange[4])
    c.pts([(15, 7), (16, 7)], white[6])
    c.set(17, 6, red[3])  # shrimp tail tip

    # 4) Tamago (Golden Egg Nigiri with nori belt: x=19..21, y=5..8)
    c.hline(19, 21, 8, white[5])
    c.rect(19, 6, 21, 7, yellow[4])
    c.set(19, 6, yellow[5])
    c.vline(20, 6, 8, kuro[0])  # crisp nori obi band!

    # 5) Ikura Gunkan (Nori battleship roll topped with glowing salmon roe: x=22..24, y=5..8)
    c.rect(22, 6, 24, 8, kuro[1])
    c.pts([(22, 5), (23, 5), (24, 5), (23, 6)], orange[3])
    c.set(22, 5, orange[5])  # gleaming roe jewel

    # Front garnish: Wasabi mound (x=5..6, y=8..9) & Gari pink pickled ginger (x=25..26, y=7..9)
    c.pts([(5, 8), (6, 8), (5, 9)], foliage[5])
    c.set(5, 8, foliage[6])  # bright wasabi peak
    c.pts([(25, 7), (26, 8), (25, 8), (26, 9)], pink[4])
    c.set(25, 7, pink[5])    # pale pink ginger petal

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c06-dish-steak-wine (16x16, 1x1)
#    스테이크 & 레드와인 디너 — Sizzling dark skillet ribeye steak with herb
#    butter, mashed potatoes, and glass of crimson wine
# ---------------------------------------------------------------------------
def draw_steak_wine():
    c = Canvas(16, 16)
    wood = P["wood"]
    cedar = P["cedar"]
    kuro = P["kuro"]
    cha = P["cha"]
    red = P["red"]
    maple = P["maple"]
    yellow = P["yellow"]
    cream = P["cream"]
    foliage = P["foliage"]
    white = P["white"]
    glass = P["glass"]

    # Ground shadow for wooden trivet & wine glass base
    c.hline(2, 12, 15, wood[0])
    c.hline(12, 15, 13, kuro[0])

    # Wooden skillet underliner board (x=1..11, y=6..14)
    c.rect(1, 7, 11, 13, cedar[3])
    c.hline(2, 10, 14, wood[2])  # board 3/4 front thickness
    c.pts([(1, 13), (11, 13)], wood[1])

    # Cast-Iron Skillet (round 3/4 skillet: cx=6, cy=9.8, rx=4.8, ry=3.3) + handle left (x=0..1, y=9..10)
    c.pts([(0, 9), (1, 9)], kuro[4])
    c.pts([(0, 10), (1, 10)], kuro[0])
    c.ellipse(6.0, 10.6, 4.9, 3.2, kuro[0])  # skillet bottom & front wall
    c.ellipse(6.0, 9.8, 4.9, 3.2, kuro[3])   # raised cast-iron rim
    c.ellipse(6.0, 9.8, 4.0, 2.5, kuro[1])   # dark seasoned cooking floor
    # Pouring spouts at top/bottom of cast-iron pan
    c.set(6, 6, kuro[4])

    # Thick Ribeye Steak inside skillet (x=3..8, y=7..10)
    c.rect(3, 8, 7, 10, cha[4])        # seared mahogany-brown ribeye top
    c.hline(3, 7, 11, maple[2])        # juicy steak front cut thickness!
    c.pts([(3, 7), (4, 7), (5, 7), (6, 7)], cha[5])  # top-left seared crust highlight
    c.pts([(4, 8), (6, 8), (5, 9), (7, 9)], cha[2])  # diagonal char grill marks!
    # Melting golden herb butter pat on center of steak!
    c.pts([(5, 8), (5, 9)], yellow[5])
    c.set(6, 9, yellow[4])
    c.set(4, 9, foliage[5])  # fresh rosemary/parsley sprig

    # Creamy Mashed Potatoes & Blistered Cherry Tomato side inside skillet (x=8..9, y=7..10)
    c.pts([(8, 7), (9, 8), (8, 8)], cream[5])
    c.set(8, 7, cream[6])
    c.set(8, 10, red[3])     # blistered cherry tomato
    c.set(9, 9, foliage[5])  # green asparagus/herb tip

    # Tall Stemmed Crimson Red Wine Glass (top-right: x=11..15, y=1..12)
    # Foot / base ellipse at y=11..12 (x=12..15)
    c.hline(12, 15, 12, glass[4])
    c.pts([(13, 11), (14, 11)], glass[5])
    # Slim glass stem (x=13, y=8..10)
    c.vline(13, 8, 10, glass[5])
    c.vline(14, 9, 10, kuro[2])
    # Wine goblet bowl (x=11..15, y=1..7)
    c.hline(12, 14, 1, white[5])  # crisp top glass rim
    c.vline(11, 2, 5, glass[5])   # left glass highlight
    c.vline(15, 2, 5, glass[2])   # right glass edge
    c.rect(12, 2, 14, 3, glass[4])  # upper empty crystal bowl
    c.set(12, 2, white[6])          # specular glass reflection!
    # Rich Crimson Bordeaux Wine inside bowl (y=4..7)
    c.hline(12, 14, 4, red[3])      # wine meniscus surface
    c.rect(12, 5, 14, 6, maple[2])  # deep ruby body
    c.set(12, 5, red[2])            # ruby highlight
    c.hline(12, 14, 7, maple[0])    # lower bowl curve

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c06-dish-kbbq-platter (32x16, 2x1)
#    삼겹살·소주·쌈 한상 — Sizzling pork belly platter beside emerald soju
#    bottle, shot glasses, and fresh green ssam leaves
# ---------------------------------------------------------------------------
def draw_kbbq_platter():
    c = Canvas(32, 16)
    kuro = P["kuro"]
    steel = P["steel"]
    pink = P["pink"]
    red = P["red"]
    orange = P["orange"]
    cream = P["cream"]
    white = P["white"]
    green = P["green"]
    foliage = P["foliage"]
    wood = P["wood"]
    cedar = P["cedar"]

    # Ground shadows across 32x16 vignette
    c.hline(2, 16, 15, kuro[0])   # under cast-iron grill pan
    c.hline(18, 24, 15, wood[0])  # under ssam basket
    c.hline(26, 30, 14, green[0]) # under soju & shot glasses

    # 1) Round Korean Cast-Iron BBQ Grill Pan (x=1..16, y=3..14)
    # Side handles
    c.pts([(0, 8), (0, 9)], kuro[2])
    c.pts([(17, 8), (17, 9)], kuro[1])
    # Grill pan 3/4 rim & base thickness
    c.ellipse(8.5, 9.6, 7.5, 5.0, kuro[0])
    c.ellipse(8.5, 8.8, 7.5, 4.8, kuro[3])  # crisp raised metallic rim
    c.ellipse(8.5, 8.8, 6.5, 3.9, kuro[1])  # dark cast-iron cooking dome
    # Subtle grill ribs
    for gx in (4, 7, 10, 13):
        c.vline(gx, 6, 11, kuro[2])

    # Sizzling Samgyeopsal (3-layer pork belly strips!) on the grill
    # Strip 1 (back-left, golden-brown seared + creamy fat + pink meat layers: x=4..10, y=6..7)
    c.hline(4, 10, 6, pink[3])
    c.hline(4, 10, 7, cream[5])
    c.pts([(5, 6), (7, 6), (9, 6)], orange[3])  # golden sear marks!
    c.pts([(4, 7), (8, 7)], orange[4])
    # Strip 2 (front-center, rich caramelized samgyeopsal: x=4..11, y=9..10)
    c.hline(4, 11, 9, orange[4])
    c.hline(4, 11, 10, pink[3])
    c.pts([(5, 9), (8, 9), (10, 9)], cream[6])  # sizzling white fat band
    c.pts([(6, 10), (9, 10)], red[3])
    # Grilled kimchi & garlic cloves on the right of grill pan (x=12..14, y=7..10)
    c.pts([(12, 7), (13, 7), (12, 8), (13, 8), (12, 9)], red[3])   # roasted red kimchi mound
    c.pts([(13, 9), (14, 8)], orange[3])
    c.pts([(3, 8), (3, 9), (6, 11)], cream[6])                     # whole roasted garlic cloves

    # 2) Small Wooden/Ceramic Ssamjang & Garlic Tray sitting cleanly on table (x=17..23, y=5..8)
    c.hline(18, 23, 9, wood[0])
    c.box(17, 5, 23, 8, white[2], white[5])
    c.pts([(18, 6), (19, 6), (18, 7), (19, 7)], red[2])  # rich ssamjang paste compartment
    c.set(18, 6, orange[3])
    c.vline(20, 5, 8, white[3])                          # divider
    c.pts([(21, 6), (22, 6), (21, 7)], cream[5])         # sliced garlic & sesame oil
    c.set(22, 7, foliage[5])                             # sliced green chili

    # 3) Woven Ssam Basket bursting with fresh green Lettuce & Perilla Leaves (x=17..24, y=10..14)
    c.rect(17, 11, 24, 14, cedar[3])
    c.hline(18, 23, 14, wood[2])
    c.pts([(17, 13), (24, 13)], wood[1])
    # Crisp overlapping green sangchu (lettuce) & kkaennip (perilla) leaves
    c.ellipse(20.5, 11.0, 3.8, 2.3, foliage[3])
    c.pts([(18, 10), (19, 10), (20, 9), (21, 10), (22, 10), (19, 11), (21, 11)], foliage[5])
    c.pts([(18, 11), (20, 10), (22, 11)], foliage[6])  # bright crisp leaf veins!
    c.pts([(22, 12), (23, 11), (20, 12)], foliage[4])
    c.set(23, 10, red[3])  # red tip of sangchu leaf / chili!

    # 4) Iconic Korean Emerald Green Soju Bottle (x=26..29, y=1..13)
    # Silver/white screw cap (y=1..2)
    c.hline(27, 28, 1, white[6])
    c.hline(27, 28, 2, steel[4])
    # Slim bottle neck (y=3..5)
    c.rect(27, 3, 28, 5, green[3])
    c.set(27, 4, green[4])
    # Sloped bottle shoulders (y=6)
    c.hline(26, 29, 6, green[3])
    c.set(26, 6, green[4])
    # Cylindrical emerald bottle body (x=26..29, y=7..13)
    c.rect(26, 7, 29, 13, green[2])
    c.vline(26, 7, 12, green[4])   # left glass specular highlight
    c.vline(29, 7, 13, green[0])   # right shadow edge
    c.hline(26, 29, 13, green[1])  # bottle base curve
    # Crisp white Korean soju label in middle (y=9..11, x=26..28)
    c.rect(26, 9, 28, 11, white[6])
    c.set(27, 10, red[3])          # tiny red brand emblem on label!
    c.set(28, 10, green[3])

    # 5) Two Clear Soju Shot Glasses in front-left/right of bottle (x=24..25, y=12..14 & x=29..31, y=11..14)
    # Shot glass 1 (x=29..31, y=10..13)
    c.rect(29, 10, 31, 13, P["glass"][5])
    c.hline(29, 31, 10, white[6])
    c.vline(31, 11, 13, P["glass"][3])
    c.set(30, 12, white[5])
    # Shot glass 2 (x=24..26, y=12..14)
    c.rect(24, 12, 26, 14, P["glass"][5])
    c.hline(24, 26, 12, white[6])
    c.vline(26, 13, 14, P["glass"][2])

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c06-dish-pizza-whole (16x16, 1x1)
#    화덕 페퍼로니 피자 한판 — Round wooden pizza peel holding hot melted
#    cheese and pepperoni pizza with fresh basil leaves
# ---------------------------------------------------------------------------
def draw_pizza_whole():
    c = Canvas(16, 16)
    cedar = P["cedar"]
    wood = P["wood"]
    orange = P["orange"]
    yellow = P["yellow"]
    cream = P["cream"]
    red = P["red"]
    maple = P["maple"]
    foliage = P["foliage"]
    cha = P["cha"]

    # Ground shadow under wooden peel & handle
    c.hline(4, 12, 14, wood[0])
    c.pts([(2, 13), (3, 13), (13, 13), (14, 15), (15, 15)], wood[0])

    # Wooden Pizza Peel Handle sticking out bottom-right (x=12..15, y=11..14)
    c.pts([(12, 12), (13, 12), (13, 13), (14, 13), (14, 14), (15, 14)], cedar[3])
    c.pts([(13, 11), (14, 12), (15, 13)], cedar[5])

    # Round Wooden Peel Board (3/4 ellipse: cx=7.5, cy=8.2, rx=6.5, ry=5.2)
    c.ellipse(7.5, 8.8, 6.6, 4.9, wood[2])   # wooden peel front 1px thickness
    c.ellipse(7.5, 7.8, 6.6, 4.9, cedar[4])  # warm wooden peel top

    # Wood-Fired Pizza Crust (coricione outer ring with leopard char spots: cx=7.5, cy=7.4, rx=5.8, ry=4.4)
    c.ellipse(7.5, 7.6, 5.8, 4.3, orange[3])
    c.ellipse(7.5, 7.3, 5.6, 4.1, orange[4])
    # Blistered wood-fired char spots on crust rim
    c.pts([(3, 5), (11, 4), (2, 8), (12, 9), (6, 11)], cha[2])
    c.pts([(4, 4), (8, 3), (5, 11), (10, 10)], orange[5])

    # Tomato sauce rim & bubbling melted golden-cream mozzarella interior
    c.ellipse(7.5, 7.3, 4.6, 3.2, red[2])     # rich San Marzano tomato rim
    c.ellipse(7.5, 7.3, 4.2, 2.9, yellow[4])  # melted golden cheese
    c.pts([(5, 6), (7, 5), (9, 6), (6, 8), (8, 9), (10, 7)], cream[6])  # fresh melted mozzarella pools!
    # Subtle slice cut lines
    c.vline(7, 4, 10, orange[3])
    c.hline(3, 11, 7, orange[3])

    # Crispy cupped Pepperoni Rounds!
    peps = [(5, 5), (9, 5), (4, 7), (10, 8), (6, 9), (8, 7)]
    for px, py in peps:
        c.set(px, py, red[2])
        c.set(px + 1 if px < 9 else px - 1, py, maple[3])

    # Fresh emerald Basil Leaves at center!
    c.pts([(7, 6), (6, 7), (8, 6)], foliage[5])
    c.set(7, 7, foliage[3])

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c06-dish-burger-meal (16x16, 1x1)
#    수제버거·감튀·콜라 세트 — Red diner basket holding towering cheeseburger,
#    golden fries, and striped soda cup
# ---------------------------------------------------------------------------
def draw_burger_meal():
    c = Canvas(16, 16)
    red = P["red"]
    maple = P["maple"]
    white = P["white"]
    orange = P["orange"]
    yellow = P["yellow"]
    cream = P["cream"]
    cha = P["cha"]
    foliage = P["foliage"]
    kuro = P["kuro"]

    # Ground shadow under red basket & soda cup
    c.hline(2, 13, 15, kuro[0])
    c.hline(12, 15, 11, kuro[0])

    # 1) Striped Diner Soda Cup with Lid & Straw (back-right: x=10..15, y=0..10)
    # Bent red/white straw at top (y=0..2)
    c.pts([(13, 0), (14, 0)], red[3])
    c.vline(12, 1, 2, white[6])
    # White dome/flat lid (x=10..14, y=3..4)
    c.hline(11, 13, 2, white[5])
    c.hline(10, 14, 3, white[6])
    c.hline(10, 14, 4, white[3])
    # Cup body with crisp vertical red-and-white diner stripes (x=11..14, y=5..10)
    for y in range(5, 11):
        c.set(11, y, red[3])
        c.set(12, y, white[6])
        c.set(13, y, red[2])
        c.set(14, y, white[3])
    c.hline(11, 14, 10, maple[1])

    # 2) Red Plastic Diner Basket with Checkered Wax Paper Liner (x=1..13, y=8..14)
    c.rect(1, 9, 13, 14, red[2])
    c.hline(1, 13, 9, red[4])     # basket rim highlight
    c.hline(2, 12, 14, maple[1])  # basket base shadow
    c.pts([(1, 14), (13, 14)], T)
    # Basket front lattice slots
    for bx in (3, 5, 7, 9, 11):
        c.vline(bx, 11, 13, maple[0])
    # Red-and-white checkered wax paper peeking over rim
    for wx in range(2, 13):
        c.set(wx, 9, white[6] if wx % 2 == 0 else red[3])
    c.pts([(1, 8), (2, 8), (12, 8), (13, 8)], white[5])

    # 3) Golden French Fries pile on right side of basket (x=8..12, y=5..9)
    fries = [
        (8, 6, yellow[5]), (9, 5, yellow[4]), (10, 5, yellow[5]), (11, 6, orange[4]),
        (8, 7, yellow[4]), (9, 6, yellow[5]), (10, 7, orange[4]), (11, 7, yellow[5]), (12, 7, yellow[3]),
        (9, 8, orange[4]), (10, 8, yellow[5]), (11, 8, yellow[4]), (12, 8, orange[3]),
    ]
    for fx, fy, fc in fries:
        c.set(fx, fy, fc)
    # Dab of red ketchup on fries corner
    c.pts([(11, 9), (12, 9)], red[3])

    # 4) Towering Artisanal Cheeseburger on left side of basket (x=2..8, y=3..10)
    # Bottom bun (y=10)
    c.hline(2, 8, 10, orange[3])
    # Thick charred beef patty (y=8..9)
    c.hline(2, 8, 9, cha[2])
    c.hline(2, 8, 8, cha[3])
    # Melted cheddar cheese triangle dripping over patty!
    c.pts([(3, 8), (4, 8), (5, 9), (6, 8), (7, 8)], yellow[4])
    c.set(5, 8, yellow[5])
    # Red tomato slice & crisp ruffled green lettuce (y=7)
    c.pts([(2, 7), (4, 7), (6, 7), (8, 7)], foliage[5])
    c.pts([(3, 7), (5, 7), (7, 7)], red[3])
    # Domed Brioche Sesame Top Bun (x=2..8, y=3..6)
    c.hline(4, 6, 3, orange[4])
    c.hline(3, 7, 4, orange[4])
    c.hline(2, 8, 5, orange[3])
    c.hline(2, 8, 6, orange[2])
    c.pts([(3, 4), (4, 3)], orange[5])       # warm glossy bun highlight
    c.pts([(4, 4), (6, 4), (5, 5), (7, 5)], cream[6])  # tiny sesame seeds!

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c06-dish-chimaek-set (32x16, 2x1)
#    치킨 & 생맥주 치맥 세트 — Golden crispy fried chicken platter paired with
#    two frothy amber draft beer mugs and pickled radish
# ---------------------------------------------------------------------------
def draw_chimaek_set():
    c = Canvas(32, 16)
    wood = P["wood"]
    cedar = P["cedar"]
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    cream = P["cream"]
    white = P["white"]
    glass = P["glass"]
    kuro = P["kuro"]
    foliage = P["foliage"]

    # Ground shadows
    c.hline(2, 17, 15, wood[0])
    c.hline(18, 22, 15, kuro[0])
    c.hline(23, 30, 14, kuro[0])

    # 1) Oval Wooden Fried Chicken Platter (x=1..17, y=4..14)
    c.ellipse(9.0, 10.2, 8.2, 4.3, wood[2])   # front thickness
    c.ellipse(9.0, 9.2, 8.2, 4.3, cedar[3])   # wooden rim
    c.ellipse(9.0, 9.2, 6.8, 3.4, cream[5])   # white parchment paper liner
    c.pts([(3, 9), (15, 9), (4, 11), (14, 11)], cream[6])

    # Mountain of Crispy Golden Korean Fried Chicken (half crispy golden + half yangnyeom glazed!)
    # Crispy golden drumsticks & wings (left/center: x=3..11, y=4..11)
    c.ellipse(6.5, 8.2, 3.8, 2.8, orange[3])
    c.ellipse(8.5, 6.8, 3.2, 2.4, orange[4])
    # Craggy crispy batter clusters & highlights
    c.pts([(4, 7), (5, 6), (7, 5), (8, 6), (6, 8), (9, 7)], yellow[4])
    c.pts([(5, 7), (7, 6), (8, 5)], yellow[5])  # crispy golden peaks!
    c.pts([(4, 9), (6, 10), (8, 9), (9, 10)], orange[2])  # deep fried crevices
    # Drumstick bone tips sticking out left
    c.pts([(2, 7), (3, 7), (2, 9), (3, 9)], cream[6])

    # Sweet-spicy glossy red Yangnyeom Chicken pieces on right side of platter (x=10..15, y=6..11)
    c.ellipse(12.2, 8.4, 2.8, 2.3, red[2])
    c.pts([(11, 7), (12, 7), (13, 8), (11, 9), (14, 8)], red[3])
    c.pts([(12, 6), (13, 7)], orange[4])        # spicy glaze shine
    c.pts([(11, 8), (13, 9)], cream[6])         # sprinkled sesame/peanuts!
    c.pts([(8, 10), (10, 6)], foliage[5])       # parsley garnish

    # 2) Crisp White Pickled Radish Cubes Bowl (Chikin-mu! center-front: x=17..22, y=10..14)
    c.rect(17, 11, 22, 14, white[3])
    c.hline(18, 21, 14, white[1])
    c.rect(17, 10, 22, 12, white[5])
    # Tiny white radish cubes inside bowl
    c.pts([(18, 10), (20, 10), (19, 11), (21, 11)], white[6])
    c.pts([(19, 10), (18, 11), (20, 11)], glass[6])

    # 3) Two Frothy Amber Draft Beer Mugs (Chimaek! back-left mug x=21..26, y=1..11; front-right mug x=25..31, y=3..13)
    def draw_beer_mug(mx: int, my: int, handle_right: bool = True):
        # Mug glass width 5px (mx..mx+4), height 10px (my..my+9)
        # Handle on side
        hx = mx + 5 if handle_right else mx - 1
        c.vline(hx, my + 3, my + 7, glass[5])
        c.pts([(hx, my + 3), (hx, my + 7)], white[4])
        # Fluffy overflowing white beer foam head (my..my+2)
        c.hline(mx + 1, mx + 3, my, white[6])
        c.rect(mx, my + 1, mx + 4, my + 2, white[6])
        c.pts([(mx + 3, my + 2), (mx + 4, my + 2)], cream[5])
        c.set(mx + 1, my + 3, white[6])  # foam drip!
        # Sparkling golden-amber lager body (my+3..my+8)
        c.rect(mx, my + 3, mx + 4, my + 8, yellow[3])
        c.vline(mx, my + 3, my + 8, glass[5])       # thick glass left wall
        c.vline(mx + 1, my + 3, my + 7, yellow[5])  # bright golden beer highlight + bubbles
        c.vline(mx + 3, my + 4, my + 8, orange[3])  # rich amber depth
        c.vline(mx + 4, my + 3, my + 8, glass[3])   # right glass edge
        c.set(mx + 2, my + 5, yellow[5])            # rising carbonation bubble
        c.set(mx + 2, my + 7, yellow[4])
        # Thick heavy glass mug bottom (my+9)
        c.hline(mx, mx + 4, my + 9, glass[4])
        c.set(mx + 1, my + 9, white[6])

    draw_beer_mug(20, 1, handle_right=False)
    draw_beer_mug(25, 3, handle_right=True)

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c06-dish-jjigae-kr (16x16, 1x1)
#    뚝배기 김치찌개 백반 한상 — Bubbling black earthen ttukbaegi red stew
#    beside silver rice bowl and three tiny banchan dishes
# ---------------------------------------------------------------------------
def draw_jjigae_kr():
    c = Canvas(16, 16)
    wood = P["wood"]
    cedar = P["cedar"]
    kuro = P["kuro"]
    steel = P["steel"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    cream = P["cream"]
    white = P["white"]
    foliage = P["foliage"]

    # Ground shadow under wooden定食 tray
    c.hline(2, 15, 15, wood[0])
    c.vline(15, 4, 15, wood[0])

    # Warm wooden Korean baekban tray (x=1..14, y=2..14)
    c.rect(1, 2, 14, 13, cedar[3])
    c.hline(1, 14, 2, cedar[5])    # back rim
    c.rect(2, 3, 13, 12, cedar[2]) # inner tray floor
    c.hline(1, 14, 13, cedar[4])   # front lip highlight
    c.hline(1, 14, 14, wood[2])    # front vertical thickness

    # Three Tiny Banchan Dishes along top row (y=3..5):
    # 1) Spinach namul (green: x=2..4, y=3..5)
    c.rect(2, 3, 4, 5, white[5])
    c.pts([(3, 4), (2, 4)], foliage[4])
    # 2) Kkakdugi cubed radish kimchi (red: x=6..8, y=3..5)
    c.rect(6, 3, 8, 5, white[5])
    c.pts([(7, 4), (8, 4)], red[3])
    # 3) Gyeran-mari rolled egg omelette (yellow: x=10..12, y=3..5)
    c.rect(10, 3, 12, 5, white[5])
    c.pts([(11, 4), (12, 4)], yellow[4])

    # Black Earthenware Ttukbaegi Pot on black trivet coaster (front-left: x=2..8, y=6..12)
    c.hline(2, 8, 12, kuro[0])     # black melamine underliner coaster
    c.rect(2, 8, 8, 11, kuro[2])   # rounded dark glazed clay pot belly
    c.vline(2, 8, 11, kuro[3])     # left clay pot highlight
    c.vline(8, 8, 11, kuro[0])     # right clay pot shadow
    c.hline(2, 8, 6, kuro[4])      # thick glazed clay back rim!
    c.hline(2, 8, 9, kuro[3])      # thick glazed clay front rim lip!
    # Bubbling fiery crimson Kimchi Jjigae stew surface (x=3..7, y=7..8)
    c.rect(3, 7, 7, 8, red[2])
    c.pts([(3, 7), (6, 7), (7, 8)], red[3])
    c.pts([(4, 7), (5, 7)], cream[6])    # soft white tofu block!
    c.set(6, 8, orange[4])               # bubbling spicy broth highlight
    c.set(4, 8, foliage[5])              # sliced green onion
    # Tiny steam wisps rising cleanly above stew
    c.pts([(4, 4), (6, 5)], white[6])

    # Stainless Steel Korean Gonggi-bap Rice Bowl (front-right: x=10..13, y=7..11)
    c.rect(10, 8, 13, 11, steel[4])
    c.vline(10, 8, 10, steel[6])   # gleaming metallic highlight
    c.vline(13, 8, 11, steel[2])   # metallic shadow
    c.hline(10, 13, 11, steel[1])
    # Fluffy white steamed rice dome on top (y=7..8)
    c.hline(10, 13, 8, white[5])
    c.hline(11, 12, 7, white[6])

    # Silver Spoon & Chopsticks at right/bottom (y=12)
    c.hline(9, 13, 12, steel[5])
    c.set(9, 12, steel[6])         # spoon head

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c06-dish-pasta-salad (16x16, 1x1)
#    크림파스타 & 샐러드 플레이트 — Wide white ceramic bowl of creamy truffle
#    pasta beside fresh tomato caprese and breadsticks
# ---------------------------------------------------------------------------
def draw_pasta_salad():
    c = Canvas(16, 16)
    white = P["white"]
    coolwhite = P["coolwhite"]
    cream = P["cream"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    foliage = P["foliage"]
    kuro = P["kuro"]
    steel = P["steel"]
    tile = P["tile"]

    # Ground shadow & crisp slate-blue Italian table placemat (x=1..14, y=4..14)
    c.hline(2, 15, 15, kuro[0])
    c.rect(1, 4, 14, 14, tile[2])
    c.hline(1, 14, 4, tile[4])
    c.hline(1, 14, 14, tile[0])

    # 1) Wide White Ceramic Pasta Bowl (left-front: center x=5.5, y=9.0, rx=4.5, ry=3.8)
    c.ellipse(5.5, 9.8, 4.5, 3.4, coolwhite[1])  # ceramic bowl front depth
    c.ellipse(5.5, 8.8, 4.5, 3.5, white[5])      # wide white ceramic rim
    c.pts([(3, 6), (4, 6), (5, 5), (6, 5)], white[6])  # rim highlight
    # Creamy Truffle Pasta Nest inside bowl (cx=5.5, cy=8.8, rx=3.1, ry=2.3)
    c.ellipse(5.5, 8.8, 3.1, 2.3, cream[4])
    # Twirled fettuccine / spaghetti ribbons
    c.pts([(4, 8), (5, 7), (6, 8), (7, 8), (5, 9)], cream[6])
    c.pts([(4, 9), (6, 9), (7, 9)], yellow[4])
    # Black truffle shavings & fresh basil leaf crown!
    c.pts([(4, 7), (7, 7), (5, 10)], kuro[1])    # black truffle flecks
    c.pts([(5, 8), (6, 7)], foliage[5])          # fresh basil garnish

    # 2) Tomato & Mozzarella Caprese Salad Plate (top-right: x=9..14, y=2..8)
    c.ellipse(11.5, 5.5, 3.0, 2.5, coolwhite[2])
    c.ellipse(11.5, 5.0, 3.0, 2.4, white[6])
    # Alternating red tomato, white mozzarella, green basil leaves!
    c.pts([(10, 4), (12, 5), (11, 6)], red[3])       # ripe red tomato slices
    c.pts([(11, 4), (13, 5)], white[6])              # fresh white mozzarella
    c.pts([(10, 5), (12, 4), (12, 6)], foliage[5])   # sweet green basil

    # 3) Two Golden Grissini Breadsticks diagonally across bottom-right (x=10..14, y=10..13)
    c.pts([(10, 12), (11, 11), (12, 10), (13, 9)], orange[4])
    c.pts([(11, 13), (12, 12), (13, 11), (14, 10)], yellow[4])
    # Silver Fork on left edge
    c.vline(2, 12, 13, steel[5])

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c06-dish-cocktail-fl (16x16, 1x1)
#     시그니처 칵테일 3종 트레이 — Sleek black bar tray holding ruby Negroni,
#     emerald Mojito, and amber Old Fashioned with citrus garnish
# ---------------------------------------------------------------------------
def draw_cocktail_flight():
    c = Canvas(16, 16)
    kuro = P["kuro"]
    glass = P["glass"]
    white = P["white"]
    red = P["red"]
    maple = P["maple"]
    green = P["green"]
    foliage = P["foliage"]
    orange = P["orange"]
    yellow = P["yellow"]

    # Ground shadow under sleek black flight paddle tray
    c.hline(1, 15, 15, kuro[0])

    # Sleek Matte-Black Bar Tray with Brass/Gold Rim Accent (x=0..15, y=9..14)
    c.rect(0, 9, 15, 12, kuro[2])
    c.hline(1, 14, 9, kuro[4])     # back edge highlight
    c.rect(1, 10, 14, 12, kuro[1]) # recessed tray surface
    c.hline(0, 15, 13, yellow[2])  # warm brass front molding accent!
    c.hline(0, 15, 14, kuro[0])    # base lip
    c.pts([(0, 9), (15, 9)], T)

    # Glass 1 (Left: x=1..5, y=5..12) — Ruby Negroni in crystal rocks glass with orange peel!
    c.hline(1, 4, 5, white[5])     # glass rim
    c.rect(1, 6, 4, 11, red[2])    # glowing ruby Campari/Negroni
    c.vline(1, 6, 11, glass[5])    # crystal left wall
    c.set(2, 7, white[6])          # big clear square ice cube highlight
    c.set(3, 8, red[3])
    c.vline(4, 6, 11, maple[1])    # deep ruby right edge
    c.hline(1, 4, 12, glass[4])    # heavy crystal sham base
    c.pts([(4, 4), (5, 5)], orange[4])  # orange twist garnish on rim!

    # Glass 2 (Center-Tall: x=6..9, y=2..11) — Emerald Mojito in highball glass with mint & lime!
    c.set(8, 1, kuro[2])           # slim black sipper straw
    c.pts([(6, 2), (7, 2)], foliage[5])  # fresh mint sprig crown!
    c.set(6, 3, foliage[6])        # lime wheel on rim
    c.hline(6, 9, 3, white[6])     # highball rim
    c.rect(6, 4, 9, 10, green[3])  # sparkling emerald-lime mojito
    c.vline(6, 4, 10, glass[6])    # frosty condensation highlight
    c.pts([(7, 5), (8, 7), (7, 9)], green[5])  # crushed ice & soda fizz!
    c.pts([(8, 6), (8, 8)], foliage[3])        # muddled mint leaves inside
    c.vline(9, 4, 10, green[1])
    c.hline(6, 9, 11, glass[4])    # crystal base

    # Glass 3 (Right: x=11..14, y=5..12) — Amber Old Fashioned with cherry & lemon twist!
    c.hline(11, 14, 5, white[5])   # rocks glass rim
    c.rect(11, 6, 14, 11, orange[3])  # rich bourbon amber
    c.vline(11, 6, 11, glass[5])
    c.pts([(12, 7), (12, 8)], yellow[5])  # golden whiskey glow through ice
    c.pts([(13, 9), (13, 10)], orange[2])
    c.vline(14, 6, 11, orange[1])
    c.hline(11, 14, 12, glass[4])  # thick crystal base
    c.set(13, 5, red[2])           # dark Luxardo maraschino cherry
    c.set(14, 4, yellow[5])        # bright lemon peel twist!

    return c


ITEMS = [
    ("mo2k-c06-dish-ramen-set", draw_ramen_set),
    ("mo2k-c06-dish-sushi-boat", draw_sushi_boat),
    ("mo2k-c06-dish-steak-wine", draw_steak_wine),
    ("mo2k-c06-dish-kbbq-platter", draw_kbbq_platter),
    ("mo2k-c06-dish-pizza-whole", draw_pizza_whole),
    ("mo2k-c06-dish-burger-meal", draw_burger_meal),
    ("mo2k-c06-dish-chimaek-set", draw_chimaek_set),
    ("mo2k-c06-dish-jjigae-kr", draw_jjigae_kr),
    ("mo2k-c06-dish-pasta-salad", draw_pasta_salad),
    ("mo2k-c06-dish-cocktail-fl", draw_cocktail_flight),
]


def render_preview_4x(outputs):
    scale = 4
    cols = 5
    cell_w = 36 * scale
    cell_h = 24 * scale
    pad = 16
    rows = (len(outputs) + cols - 1) // cols
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (44, 42, 56, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, img) in enumerate(outputs):
        r = idx // cols
        col = idx % cols
        ox = pad + col * cell_w
        oy = pad + r * cell_h

        # Checkerboard tile backdrop for each sprite box
        up = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        bx = ox + (cell_w - up.width) // 2
        by = oy + (cell_h - 18 - up.height) // 2

        for ty in range(0, up.height, 8):
            for tx in range(0, up.width, 8):
                chk = (64, 62, 78, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (54, 52, 66, 255)
                draw.rectangle([bx + tx, by + ty, bx + tx + 7, by + ty + 7], fill=chk)

        sheet.alpha_composite(up, (bx, by))
        draw.rectangle([bx - 1, by - 1, bx + up.width, by + up.height], outline=(112, 106, 128, 255))
        short_label = item_id.replace("mo2k-c06-dish-", "")
        draw.text((ox + 8, oy + cell_h - 16), f"{short_label} ({img.width}x{img.height})", fill=(230, 226, 208, 255))

    sheet.save(PREVIEW_PATH)


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    outputs = []
    for item_id, fn in ITEMS:
        canvas = fn()
        out_file = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_file)
        outputs.append((item_id, canvas.img))
        print(f"Wrote {out_file.name} ({canvas.w}x{canvas.h})")
    render_preview_4x(outputs)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
