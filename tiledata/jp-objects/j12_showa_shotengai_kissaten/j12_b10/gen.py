#!/usr/bin/env python3
"""
J12 Showa Shotengai, Dagashiya, Kissaten & Nostalgic Neighborhood
(j12_showa_shotengai_kissaten) — Final Batch j12_b10
쇼와 상점가·다가시·킷사텐 마이크로소품 10종 (1-Pass Blank-Slate Carbon Medium Authoring)

Strict Rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Zero pure black #000000 (0px)
- Zero baked-in people
- Strict 3/4 top-down RPG perspective (Form-Class C micro-vignettes, 32x16px)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as _f:
    _RAW = json.load(_f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in _RAW.items()
}

ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, color)

    def box(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.hline(x1, x2, y1, color)
        self.hline(x1, x2, y2, color)
        self.vline(x1, y1, y2, color)
        self.vline(x2, y1, y2, color)

    def line(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.set(x, y, color)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx if rx > 0 else 0.0
                dy = (y - cy) / ry if ry > 0 else 0.0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette RGB {(r, g, b)} at ({x},{y})"
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-j12-cream-soda-napo (32x16, 2x1, C)
# Tall glowing emerald-green kissaten melon cream soda topped with vanilla ice cream
# and red cherry beside a plate of orange Napolitan spaghetti.
# ---------------------------------------------------------------------------
def gen_cream_soda_napo() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w5, w6 = P["white"][5], P["white"][6]
    cw2, cw3, cw4, cw5 = P["coolwhite"][2:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    gl4, gl5, gl6 = P["glass"][4:7]
    gr2, gr3, gr4, gr5 = P["green"][2:6]
    fl5, fl6 = P["foliage"][5], P["foliage"][6]
    rd3, rd4, rd5 = P["red"][3:6]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    o3, o4, o5 = P["orange"][3:6]
    y5 = P["yellow"][5]
    st3, st4, st5, st6 = P["steel"][3:7]

    # Contact shadows (melon cream soda pedestal + oval Napolitan plate + fork napkin)
    c.ellipse(6.2, 13.4, 3.6, 1.5, sh)
    c.ellipse(19.8, 10.6, 7.6, 3.8, sh)
    c.rect(28, 6, 30, 14, sh)

    # --- 1. Left: Tall Glowing Emerald Kissaten Melon Cream Soda (x=2..10, y=1..13) ---
    # Red-and-white striped retro straw poking out top-right (x=8..9, y=1..3)
    c.set(9, 1, rd5)
    c.set(8, 2, w6)
    c.set(8, 3, rd4)

    # Plump scoop of vanilla ice cream crowning the rim (x=4..8, y=2..5)
    c.hline(5, 7, 2, cr6)
    c.rect(4, 3, 8, 4, cr6)
    c.set(4, 3, w6)
    c.set(5, 2, w6)
    c.set(8, 4, cr4)
    c.hline(4, 8, 5, cr5)

    # Glossy crimson maraschino cherry perched on the vanilla scoop (x=5..6, y=1..2)
    c.rect(5, 1, 6, 2, rd5)
    c.set(5, 1, pk5)
    c.set(6, 2, rd3)

    # Flared scalloped kissaten soda glass rim (x=3..9, y=5)
    c.set(3, 5, w6)
    c.set(9, 5, gl5)

    # Glowing emerald-green carbonated melon soda body (x=3..9, y=6..10; tapered x=4..8, y=11)
    c.rect(3, 6, 9, 8, gr4)
    c.rect(4, 9, 8, 11, gr3)
    # Left glass highlight & bright glowing backlit melon-soda core
    c.vline(3, 6, 8, gl6)
    c.vline(4, 6, 10, gr5)
    c.set(5, 6, w6)               # ice cube / fizzy foam refraction at meniscus
    c.set(6, 7, fl6)              # bright neon-emerald soda glow
    c.set(5, 8, gr5)
    c.set(6, 9, w6)               # rising carbonation bubble glint!
    c.set(5, 10, fl6)
    # Shaded right glass contour
    c.vline(9, 6, 8, gr2)
    c.vline(8, 9, 11, gr2)

    # Fluted crystal stem (x=5..7, y=12) & round glass pedestal foot (x=4..8, y=13)
    c.hline(5, 7, 12, gl5)
    c.set(5, 12, w6)
    c.hline(4, 8, 13, gl6)
    c.set(4, 13, w6)
    c.set(8, 13, gl4)

    # --- 2. Center-Right: Classic Oval Plate of Orange Kissaten Napolitan Spaghetti (x=12..26, y=5..13) ---
    # 3/4 oval silver/porcelain rimmed kissaten pasta dish
    c.ellipse(19.2, 9.5, 7.2, 3.8, cw2)
    c.ellipse(19.2, 8.9, 7.2, 3.5, w6)
    c.ellipse(19.2, 9.0, 5.8, 2.6, cw4)
    # Top-left bright porcelain rim glint
    c.hline(15, 22, 5, w6)
    c.set(13, 7, w6)

    # Mound of rich tomato-ketchup orange Napolitan spaghetti noodles (x=14..24, y=6..11)
    c.ellipse(19.2, 8.6, 5.2, 2.5, rd4)
    c.ellipse(19.0, 8.3, 4.6, 2.2, o4)
    # Swirled glossy orange spaghetti highlights
    c.hline(16, 21, 7, o5)
    c.hline(15, 19, 8, o5)
    c.set(17, 6, y5)              # warm buttery ketchup sheen + parmesan dust
    c.set(20, 8, y5)
    c.hline(17, 22, 10, rd3)      # shaded underside of noodle mound
    # Iconic Kissaten Napolitan toppings: green bell pepper strips & sliced pink/red wiener sausage!
    c.set(16, 8, gr5)             # crisp green piman (bell pepper) ring 1
    c.set(17, 9, fl5)
    c.set(21, 7, gr5)             # green bell pepper strip 2
    c.set(18, 7, pk4)             # Diagonal-cut red wiener sausage slice 1
    c.set(19, 7, rd5)
    c.set(22, 9, rd5)             # Wiener slice 2
    c.set(19, 9, w6)              # sprinkle of grated cheese / onion

    # --- 3. Far-Right: Folded White Paper Napkin & Silver Kissaten Fork (x=28..30, y=4..13) ---
    c.rect(28, 8, 30, 13, cw5)
    c.vline(28, 8, 13, w6)
    # Gleaming silver fork tines & handle poking cleanly above napkin!
    c.vline(28, 4, 5, st6)        # left tine
    c.vline(30, 4, 5, st5)        # right tine
    c.hline(28, 30, 6, w6)        # fork head bridge
    c.vline(29, 7, 12, st6)       # polished silver fork shaft resting on napkin
    c.set(29, 7, w6)
    c.set(29, 12, st4)

    c.save("jp-j12-cream-soda-napo")


# ---------------------------------------------------------------------------
# 2. jp-j12-pudding-a-la-mode (32x16, 2x1, C)
# Silver pedestal dish of caramel custard pudding a la mode with fruit
# beside a classic porcelain kissaten coffee cup.
# ---------------------------------------------------------------------------
def gen_pudding_a_la_mode() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w5, w6 = P["white"][5], P["white"][6]
    cw3, cw4, cw5 = P["coolwhite"][3:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    st2, st3, st4, st5, st6 = P["steel"][2:7]
    y3, y4, y5 = P["yellow"][3:6]
    o3, o4, o5 = P["orange"][3:6]
    dw1, dw2, dw3 = P["darkwood"][1:4]
    wd4, wd5 = P["wood"][4], P["wood"][5]
    rd4, rd5 = P["red"][4], P["red"][5]
    pk5 = P["pink"][5]
    gr4, gr5 = P["green"][4], P["green"][5]
    fl5, fl6 = P["foliage"][5], P["foliage"][6]

    # Contact shadows (silver boat pedestal + porcelain coffee saucer)
    c.ellipse(10.0, 13.4, 5.2, 1.5, sh)
    c.ellipse(25.0, 12.2, 5.2, 2.5, sh)

    # --- 1. Left: Silver Boat Pedestal Dish of Pudding a la Mode (x=2..18, y=2..13) ---
    # Wide boat-shaped polished stainless coupe rim & curved bowl (x=2..18, y=7..10)
    c.hline(2, 18, 7, st6)
    c.set(2, 7, w6)
    c.set(3, 7, w6)
    c.hline(3, 17, 8, st5)
    c.hline(4, 16, 9, st3)
    c.set(5, 9, w6)               # bright silver reflection streak along bowl
    c.set(6, 9, st6)
    c.hline(6, 14, 10, st4)
    # Fluted silver pedestal stem (x=9..11, y=11..12) & oval silver foot (x=6..14, y=13)
    c.rect(9, 11, 11, 12, st5)
    c.vline(9, 11, 12, w6)
    c.vline(11, 11, 12, st3)
    c.hline(6, 14, 13, st6)
    c.set(7, 13, w6)
    c.set(8, 13, w6)
    c.set(14, 13, st3)

    # Fruit & Whipped Cream Garnishes Flanking the Central Pudding (y=5..7):
    # Left wing (x=3..7): Banana slice, red apple/strawberry wedge, green kiwi & cream puff
    c.rect(3, 5, 4, 6, cr6)       # diagonal pale-cream banana slice
    c.set(3, 5, w6)
    c.rect(5, 5, 6, 6, rd5)       # ruby strawberry / red apple rabbit-ear wedge
    c.set(6, 6, rd4)
    c.set(7, 6, w6)               # white whipped cream rosette left
    c.set(4, 7, fl6)              # emerald kiwi slice peek
    # Right wing (x=13..17): Cream rosette, mandarin mikan orange segment, emerald melon & cherry/berry
    c.set(13, 6, w6)              # white whipped cream rosette right
    c.rect(14, 5, 15, 6, o5)      # bright orange mikan tangerine segment
    c.set(15, 6, o4)
    c.rect(16, 5, 17, 6, gr5)     # green melon / kiwi wedge
    c.set(16, 5, fl6)

    # Centerpiece: Classic Golden Custard Pudding with Dark Caramel Cap (x=8..12, y=2..7)
    # Whipped cream tuft & bright crimson cherry on very top (x=9..11, y=2..3)
    c.set(10, 2, rd5)             # red cherry crown
    c.set(9, 2, pk5)
    c.hline(9, 11, 3, w6)         # piped whipped cream dollop
    # Rich dark-amber caramel glaze cap (x=8..12, y=4)
    c.hline(8, 12, 4, dw2)
    c.set(9, 4, wd5)              # glossy caramel specular sheen
    c.set(11, 4, dw1)
    # Tapered golden egg-custard pudding body (x=8..12, y=5..7)
    c.rect(8, 5, 12, 7, y5)
    c.vline(8, 5, 7, cr6)         # creamy custard left highlight
    c.vline(12, 5, 7, o4)         # warm golden-amber right custard shade
    c.set(10, 5, dw3)             # cute drip of caramel sauce running down front!

    # --- 2. Right: Classic Porcelain Kissaten Coffee Cup & Saucer (x=20..30, y=4..13) ---
    # Round bone-china saucer with vintage brown-gold pinstripe rim (x=20..29, y=9..13)
    c.ellipse(24.5, 11.2, 4.8, 2.1, cw3)
    c.ellipse(24.5, 10.7, 4.6, 1.9, w6)
    c.hline(22, 27, 12, cr4)      # warm vintage gold-rimmed saucer edge
    # Tiny silver coffee spoon resting along front of saucer (x=21..26, y=12)
    c.hline(21, 24, 12, st6)
    c.set(21, 12, w6)

    # Porcelain cup ear handle on right (x=28..29, y=6..9) with crisp hollow opening
    c.hline(28, 29, 6, w6)
    c.vline(29, 6, 9, cw4)
    c.hline(28, 29, 9, cw3)
    c.set(28, 7, sh)              # clean dark gap inside cup handle!

    # Classic cylindrical porcelain kissaten cup with rich dark siphon coffee (x=21..27, y=4..10)
    c.rect(21, 5, 27, 9, w6)
    c.vline(27, 5, 9, cw4)        # shaded right porcelain curve
    c.hline(22, 26, 10, cw4)      # tapered cup base sitting in saucer well
    c.hline(21, 27, 7, wd5)       # nostalgic kissaten amber-gold decorative band around cup!
    c.set(21, 7, y4)
    # Top oval cup rim & steaming dark-roast black coffee surface (x=21..27, y=4..6)
    c.hline(22, 26, 4, w6)
    c.hline(21, 27, 5, cr5)
    c.rect(22, 5, 26, 6, dw1)     # deep dark-roasted kissaten coffee
    c.set(23, 5, wd5)             # warm golden coffee crema reflection!
    c.set(22, 5, w6)

    c.save("jp-j12-pudding-a-la-mode")


# ---------------------------------------------------------------------------
# 3. jp-j12-dagashi-snacks-pk (32x16, 2x1, C)
# Colorful wrapped dagashi corn-puff snacks, tiny candy pack and iconic
# blue-glass marble-neck ramune soda bottle.
# ---------------------------------------------------------------------------
def gen_dagashi_snacks_pk() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w5, w6 = P["white"][5], P["white"][6]
    cw3, cw4 = P["coolwhite"][3], P["coolwhite"][4]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    y3, y4, y5 = P["yellow"][3:6]
    o4, o5 = P["orange"][4], P["orange"][5]
    rd3, rd4, rd5 = P["red"][3:6]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    bl3, bl4, bl5 = P["blue"][3:6]
    nv2 = P["navy"][2]
    tl3, tl4, tl5 = P["teal"][3:6]
    gl4, gl5, gl6 = P["glass"][4:7]
    fl5, fl6 = P["foliage"][5], P["foliage"][6]

    # Contact shadows (2 cylindrical corn-puff snacks + mini gum box + Ramune bottle)
    c.rect(3, 5, 14, 9, sh)
    c.rect(4, 10, 15, 14, sh)
    c.rect(17, 7, 23, 14, sh)
    c.ellipse(27.2, 13.3, 3.2, 1.4, sh)

    # --- 1. Left: Two Colorful Wrapped Dagashi Corn-Puff Snacks (Umaibo style, x=2..14, y=3..13) ---
    # Upper Corn-Puff Tube (Sunny Yellow Cheese/Potage Wrapper, x=2..13, y=3..7)
    # Serrated crimped wrapper ends on x=2 and x=13
    for cy in (3, 5, 7):
        c.set(2, cy, y5)
        c.set(13, cy, y3)
    c.set(2, 4, o4)
    c.set(2, 6, o4)
    c.set(13, 4, o4)
    c.set(13, 6, o4)
    # Puffy cylindrical yellow snack wrapper body (x=3..12, y=3..7)
    c.rect(3, 3, 12, 7, y4)
    c.hline(3, 12, 3, y5)         # glossy cellophane top highlight
    c.set(4, 3, w6)
    c.hline(3, 12, 7, o4)         # cylindrical bottom shadow
    # Bold red logo band & cute white mascot oval in center
    c.rect(5, 4, 7, 6, w6)
    c.set(6, 5, o5)
    c.hline(8, 11, 4, rd5)
    c.hline(8, 10, 6, bl4)

    # Lower Corn-Puff Tube (Vibrant Crimson & White Mentai/Takoyaki Wrapper, x=3..14, y=9..13)
    for cy in (9, 11, 13):
        c.set(3, cy, rd5)
        c.set(14, cy, rd3)
    c.set(3, 10, rd3)
    c.set(3, 12, rd3)
    c.set(14, 10, w5)
    c.set(14, 12, w5)
    c.rect(4, 9, 13, 13, rd4)
    c.hline(4, 13, 9, rd5)
    c.set(5, 9, w6)
    c.hline(4, 13, 13, rd3)
    # White center banner with yellow & blue fun dagashi lettering
    c.rect(6, 10, 11, 12, w6)
    c.set(7, 11, y5)
    c.set(8, 11, rd5)
    c.set(10, 11, bl4)

    # --- 2. Center: Tiny 10-Yen Square Fruit Bubble-Gum / Candy Pack (x=16..22, y=6..13) ---
    # Iconic miniature square Marukawa strawberry/orange gum box!
    c.rect(16, 6, 22, 13, cw3)
    c.rect(16, 6, 21, 12, w6)
    c.hline(16, 21, 6, pk5)       # cheerful pink top flap stripe
    # Cute plump red strawberry & green leaf icon in center of mini box (x=18..20, y=8..10)
    c.hline(18, 19, 8, fl5)       # green berry calyx leaf
    c.rect(18, 9, 20, 10, rd5)    # bright red berry motif
    c.set(18, 9, pk4)
    c.set(17, 11, y5)             # tiny yellow 10-yen corner badge

    # --- 3. Right: Iconic Blue-Glass Codd-Neck Ramune Soda Bottle (x=25..29, y=1..13) ---
    # Sky-blue plastic push-mouth collar at apex (x=26..28, y=1..2)
    c.hline(26, 28, 1, bl5)
    c.set(26, 1, w6)
    c.hline(26, 28, 2, bl4)

    # Signature pinched Codd-neck chamber holding the captive glass marble! (x=25..29, y=3..5)
    c.rect(25, 3, 29, 4, gl5)
    c.set(25, 3, gl6)
    c.set(29, 3, tl3)
    c.set(27, 4, w6)              # gleaming trapped glass marble visible inside neck!
    c.set(26, 4, bl5)
    # Pinched glass waist indents at y=5 (narrowed to x=26..28 so Codd silhouette is unmistakable!)
    c.hline(26, 28, 5, tl4)
    c.set(26, 5, gl6)

    # Lower sparkling aqua-glass Ramune bottle cylinder & festival label (x=25..29, y=6..13)
    c.rect(25, 6, 29, 12, gl5)
    c.vline(25, 6, 12, gl6)       # left wet aqua-glass specular wall
    c.set(25, 6, w6)
    c.vline(29, 6, 12, tl3)       # right deep teal-glass refraction
    # Classic white & crimson-sun retro paper label wrapped around waist (y=8..10)
    c.rect(25, 8, 29, 10, w6)
    c.vline(29, 8, 10, cw4)
    c.set(27, 9, rd5)             # iconic red emblem dot on Ramune label
    c.set(26, 10, bl4)            # blue wave underline
    c.set(28, 10, bl4)
    # Thick sparkling aqua-blue glass bottle bottom (x=25..29, y=12..13)
    c.hline(25, 29, 12, tl4)
    c.set(26, 12, gl6)
    c.hline(26, 28, 13, gl5)

    c.save("jp-j12-dagashi-snacks-pk")


# ---------------------------------------------------------------------------
# 4. jp-j12-kendama-menko-set (32x16, 2x1, C)
# Red-ball wooden Japanese kendama toy, stack of bright round paper menko cards
# and sparkling glass marbles.
# ---------------------------------------------------------------------------
def gen_kendama_menko_set() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1 = P["kuro"][1]
    w5, w6 = P["white"][5], P["white"][6]
    cw4, cw5 = P["coolwhite"][4], P["coolwhite"][5]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    cd3, cd4, cd5, cd6 = P["cedar"][3:7]
    wd3, wd4, wd5 = P["wood"][3:6]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    o4, o5 = P["orange"][4], P["orange"][5]
    bl3, bl4, bl5 = P["blue"][3:6]
    nv2 = P["navy"][2]
    tl3, tl4, tl5 = P["teal"][3:6]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    gr5 = P["green"][5]

    # Contact shadows (wooden kendama + red tama ball + stacked round menko + 3 marbles)
    c.rect(3, 6, 10, 9, sh)
    c.rect(5, 12, 8, 15, sh)
    c.ellipse(11.5, 12.2, 3.0, 2.2, sh)
    c.ellipse(18.5, 6.2, 3.8, 3.4, sh)
    c.ellipse(20.5, 11.2, 3.8, 3.4, sh)
    c.ellipse(27.0, 7.0, 2.4, 2.0, sh)
    c.ellipse(28.8, 11.0, 2.4, 2.0, sh)
    c.ellipse(25.8, 13.0, 2.4, 1.8, sh)

    # --- 1. Left: Traditional Wooden Kendama with Red Ball & String (x=2..13, y=2..14) ---
    # Turned wooden central shaft & pointed top spike (kensaki, x=5..7, y=2..13)
    c.set(6, 2, cd6)              # narrow wooden spike tip at top!
    c.set(6, 3, cd5)
    c.rect(5, 4, 7, 13, cd5)
    c.vline(5, 4, 13, cd6)        # top-left lit beechwood highlight
    c.vline(7, 4, 13, wd4)        # right turned-wood shadow
    c.hline(5, 7, 10, wd5)        # turned grip ring collar (`soroban-dama` ridge)
    c.hline(5, 7, 13, cd6)        # bottom flared base cup (`chuzara`) rim
    c.hline(5, 7, 14, wd3)

    # Horizontal wooden crosspiece (`sarado`) with concave left Ozara & right Kozara cups (x=2..10, y=5..8)
    # Left Big Cup (x=2..4, y=5..8)
    c.rect(2, 5, 4, 8, cd5)
    c.vline(2, 5, 8, cd6)         # concave cup rim highlight
    c.vline(3, 6, 7, wd4)         # recessed cup hollow
    c.hline(2, 4, 5, cd6)
    c.hline(2, 4, 8, wd4)
    # Right Small Cup (x=8..10, y=5..8)
    c.rect(8, 5, 10, 8, cd5)
    c.hline(8, 10, 5, cd6)
    c.vline(10, 5, 8, wd3)
    c.vline(9, 6, 7, cd4)

    # Thin white tether string linking shaft to red ball (x=8..9, y=8..9)
    c.set(8, 9, cw5)
    c.set(9, 9, w6)

    # Glossy Crimson-Red Wooden Kendama Ball (`tama`, x=9..13, y=9..13)
    c.ellipse(11.0, 11.0, 2.3, 2.3, rd4)
    c.set(10, 9, rd5)
    c.set(9, 10, rd5)
    c.set(10, 10, w6)             # bright lacquered red ball specular glint!
    c.set(12, 11, kr1)            # dark bevelled spike hole in ball!
    c.set(12, 12, rd2)
    c.set(11, 13, rd2)

    # --- 2. Center: Overlapping Stack of Bright Round Paper Menko Cards (x=15..23, y=2..13) ---
    # Upper/Back Round 6x6 Menko Card (Cobalt-blue border + golden samurai/star graphic, x=15..20, y=2..7)
    c.ellipse(17.5, 4.5, 2.9, 2.9, bl4)
    c.set(16, 2, bl5)
    c.set(15, 3, bl5)
    c.rect(16, 3, 19, 6, cr6)     # printed inner artwork circle
    c.set(16, 3, bl5)
    c.set(19, 3, bl4)
    c.set(16, 6, bl4)
    c.set(19, 6, bl3)
    c.set(17, 4, rd5)             # red helmet/sun crest
    c.set(18, 4, y5)
    c.set(17, 5, nv2)

    # Lower/Front Thick Stacked Round 6x6 Menko Card (Crimson border + yellow hero burst, x=17..22, y=7..13)
    c.ellipse(19.5, 10.5, 2.9, 2.8, cd4)  # thick layered cardboard bottom stack edge!
    c.ellipse(19.5, 9.5, 2.9, 2.9, rd5)
    c.set(18, 7, pk5 if False else w6)
    c.rect(18, 8, 21, 11, y5)     # vibrant yellow background burst
    c.set(18, 8, rd5)
    c.set(21, 8, rd4)
    c.set(18, 11, rd4)
    c.set(21, 11, rd3)
    c.set(19, 9, nv2)             # bold Showa hero silhouette / kanji stroke
    c.set(20, 9, rd5)
    c.set(20, 10, bl4)

    # --- 3. Right: Trio of Sparkling Round Cat's-Eye Glass Marbles / Biidama (x=24..30, y=3..13) ---
    def draw_marble(mx: int, my: int, rim_hi, body_col, swirl_col, shade_col) -> None:
        # True rounded 4x4 sphere silhouette (2-4-4-2 pixel circle!)
        c.hline(mx + 1, mx + 2, my, rim_hi)
        c.rect(mx, my + 1, mx + 3, my + 2, body_col)
        c.hline(mx + 1, mx + 2, my + 3, shade_col)
        c.set(mx, my + 1, rim_hi)
        c.set(mx + 1, my + 1, w6)         # crisp top-left glass specular glint!
        c.set(mx + 2, my + 2, swirl_col)  # internal cat's-eye color ribbon
        c.set(mx + 3, my + 2, shade_col)

    draw_marble(25, 3, gl6, tl4, gr5, tl3)   # Top: Aqua-emerald glass marble
    draw_marble(27, 7, bl5, bl4, y5, bl3)    # Mid-Right: Cobalt-gold glass marble
    draw_marble(24, 10, gl6, rd4, o5, rd2)   # Bottom: Ruby-amber glass marble

    c.save("jp-j12-kendama-menko-set")


# ---------------------------------------------------------------------------
# 5. jp-j12-croquette-bag-shw (32x16, 2x1, C)
# Warm butcher-shop paper bag holding a golden crispy croquette beside a bakery
# yakisoba-pan bun with red ginger.
# ---------------------------------------------------------------------------
def gen_croquette_bag_shw() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w5, w6 = P["white"][5], P["white"][6]
    cw3, cw4, cw5 = P["coolwhite"][3:6]
    cr3, cr4, cr5, cr6 = P["cream"][3:7]
    kn3, kn4, kn5 = P["kinari"][3:6]
    cd4, cd5, cd6 = P["cedar"][4:7]
    wd2, wd3, wd4, wd5 = P["wood"][2:6]
    dw2, dw3 = P["darkwood"][2], P["darkwood"][3]
    o3, o4, o5 = P["orange"][3:6]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    rd4, rd5 = P["red"][4], P["red"][5]
    pk5 = P["pink"][5]
    gr5 = P["green"][5]
    fl5 = P["foliage"][5]

    # Contact shadows (butcher croquette paper bag + bakery yakisoba-pan on wax sheet)
    c.rect(4, 8, 14, 14, sh)
    c.rect(17, 7, 31, 14, sh)

    # --- 1. Left: Warm Shotengai Butcher-Shop Paper Bag with Peeking Golden Croquette (x=3..13, y=2..13) ---
    # Oval golden-fried panko-crusted Korokke peeking enticingly out the top! (x=4..12, y=2..7)
    c.hline(6, 10, 2, y5)
    c.rect(5, 3, 11, 6, o4)
    c.rect(4, 4, 12, 6, o4)
    # Crunchy panko breadcrumb highlights & toasted golden speckles
    c.set(5, 3, y5)
    c.set(7, 3, o5)
    c.set(9, 3, y4)
    c.set(4, 4, o5)
    c.set(6, 4, y5)
    c.set(8, 4, o3)               # crispy panko crumb dimple
    c.set(10, 4, o5)
    c.set(5, 5, o5)
    c.set(9, 5, cd5)
    c.vline(12, 4, 6, o3)

    # Crisp white-cream greaseproof butcher paper bag wrapping lower half (x=3..13, y=6..13)
    # Serrated zigzag torn paper bag top lip at y=6!
    for px in range(3, 14):
        if px % 2 == 1:
            c.set(px, 6, w6)
        else:
            c.set(px, 7, cr6)
    c.rect(3, 7, 13, 13, cr6)
    c.vline(3, 7, 13, w6)         # crisp top-left paper crease highlight
    c.vline(13, 7, 13, cr4)       # shaded right bag fold
    c.hline(3, 13, 13, cr4)       # folded bottom seam
    # Subtle warm oil-translucent tint near middle + red vintage Shotengai butcher logo stamp!
    c.rect(5, 7, 11, 8, kn5)
    c.hline(6, 10, 10, rd5)       # classic crimson butcher shop emblem / 'コロッケ' stamp
    c.set(7, 9, rd5)
    c.set(9, 9, rd5)
    c.hline(7, 9, 11, rd4)

    # --- 2. Right: Bakery Yakisoba-Pan Hotdog Roll Stuffed with Noodles & Red Ginger (x=16..30, y=5..13) ---
    # White crinkly bakery wax-paper liner corners peeking beneath bun (x=16..30, y=7..13)
    c.rect(16, 8, 30, 13, cw4)
    c.rect(16, 7, 29, 12, w6)

    # Fluffy golden-baked split oblong Koppepan bread roll (x=17..29, y=5..12)
    # Upper split bun half (x=18..28, y=5..6)
    c.hline(19, 27, 5, o5)
    c.set(20, 5, y5)              # glossy egg-wash bakery crust sheen!
    c.set(21, 5, y5)
    c.hline(18, 28, 6, cd6)
    c.set(17, 7, o5)              # rounded left bread nose
    c.set(29, 7, cd5)             # rounded right bread tail

    # Generous savory sauce-yakisoba noodle filling trench across center (x=18..28, y=7..9)
    c.rect(18, 7, 28, 9, dw3)
    # Wavy glossy worcestershire-glazed yakisoba noodle strands
    c.set(19, 7, wd5)
    c.set(20, 8, cd5)
    c.set(21, 7, wd4)
    c.set(25, 7, cd5)
    c.set(26, 8, wd5)
    c.set(27, 9, wd4)
    c.set(19, 9, wd5)
    # Iconic green Aonori seaweed flecks & bright crimson Beni-Shoga pickled red ginger tuft in center!
    c.set(20, 7, fl5)             # green aonori fleck L
    c.set(26, 7, gr5)             # green aonori fleck R
    c.rect(22, 7, 24, 8, rd5)     # vivid red pickled ginger (beni-shoga) crown!
    c.set(23, 7, pk5)

    # Lower split bun half (x=18..28, y=10..12)
    c.hline(17, 29, 10, cd6)
    c.set(18, 10, y5)             # soft white inner bread crumb peek
    c.hline(18, 28, 11, o4)
    c.hline(19, 27, 12, wd4)

    c.save("jp-j12-croquette-bag-shw")


# ---------------------------------------------------------------------------
# 6. jp-j12-cassette-walkman (32x16, 2x1, C)
# Silver-and-blue retro 1980s portable cassette player, foam headphones and
# two colorful labeled cassette tapes.
# ---------------------------------------------------------------------------
def gen_cassette_walkman() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3, kr4 = P["kuro"][1:5]
    st3, st4, st5, st6 = P["steel"][3:7]
    w5, w6 = P["white"][5], P["white"][6]
    cw3, cw4, cw5 = P["coolwhite"][3:6]
    bl3, bl4, bl5 = P["blue"][3:6]
    nv1, nv2, nv3 = P["navy"][1:4]
    o4, o5 = P["orange"][4], P["orange"][5]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    rd4, rd5 = P["red"][4], P["red"][5]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    tl4, tl5 = P["teal"][4], P["teal"][5]
    gl5, gl6 = P["glass"][5], P["glass"][6]

    # Contact shadows (Walkman player + orange-foam headphones + 2 stacked cassette tapes)
    c.rect(3, 4, 12, 14, sh)
    c.ellipse(16.5, 10.6, 4.2, 2.6, sh)
    c.rect(23, 3, 31, 8, sh)
    c.rect(23, 10, 31, 15, sh)

    # --- 1. Left: Iconic 1980s Silver-and-Blue Portable Cassette Player (x=2..11, y=2..13) ---
    # Tactile mechanical transport keys & signature orange 'Hotline' button along top edge (y=2)
    c.set(4, 2, o5)               # famous orange talk/hotline button!
    c.hline(6, 9, 2, st6)         # silver Play / Rew / FF mechanical keys
    c.set(6, 2, w6)

    # Brushed-silver left control bezel + anodized cobalt-blue cassette door (x=2..11, y=3..13)
    c.rect(2, 3, 11, 13, nv1)
    # Brushed aluminum left spine (x=2..3, y=3..12)
    c.rect(2, 3, 3, 12, st5)
    c.vline(2, 3, 12, w6)         # crisp silver left bevel glint
    c.set(3, 4, rd5)              # tiny glowing red BATT/REC indicator LED!
    # Metallic cobalt-blue cassette lid (x=4..11, y=3..12)
    c.rect(4, 3, 11, 12, bl4)
    c.hline(4, 10, 3, bl5)        # top anodized blue sheen
    c.vline(11, 3, 12, nv2)       # shaded right edge
    # Clear acrylic window in blue door showing spinning cassette reels inside (x=5..9, y=5..9)
    c.rect(5, 5, 9, 9, kr1)
    c.vline(5, 5, 9, gl6)         # glass window reflection
    c.set(6, 7, w6)               # left white tape reel hub
    c.set(8, 7, w6)               # right white tape reel hub
    c.set(7, 7, rd5)              # tape window red leader accent
    # Crisp silver graphic accent / logo bar below window (y=11)
    c.hline(5, 9, 11, st6)

    # --- 2. Center: Lightweight Retro Headphones with Bright Orange Foam Earpads (x=13..20, y=2..13) ---
    # Thin spring-steel headband arch at top (x=13..20, y=2..7) with wide 2px hollow center!
    c.hline(15, 18, 2, w6)
    c.set(14, 3, st6)
    c.set(19, 3, st5)
    c.vline(13, 4, 7, st6)
    c.vline(20, 4, 7, st4)
    # Signature 1980s bright-orange foam ear cushions! (x=13..15 and x=18..20, y=8..10)
    c.rect(13, 8, 15, 10, o5)
    c.set(13, 9, st6)             # silver outer yoke clip L
    c.set(15, 10, o4)
    c.rect(18, 8, 20, 10, o5)
    c.set(20, 9, st5)             # silver outer yoke clip R
    c.set(18, 10, o4)
    # Thin black headphone cord plugged into player headphone jack (x=11..19, y=11..12)
    c.set(11, 11, st6)            # silver 3.5mm mini-plug at player side
    c.hline(12, 18, 12, kr3)
    c.set(14, 11, kr3)
    c.set(19, 11, kr3)

    # --- 3. Right: Two Colorful Labeled Compact Cassette Tapes (x=22..30, y=2..14) ---
    # Top Cassette A: Classic Cream/White Shell with Sunset Red-Orange-Yellow Striped Label (x=22..30, y=2..7)
    c.rect(22, 2, 30, 7, cw3)
    c.rect(22, 2, 29, 6, w6)
    c.hline(23, 28, 3, rd5)       # retro sunset red top label stripe
    c.hline(23, 28, 4, o5)        # retro orange mid stripe
    c.hline(23, 28, 5, y5)        # retro yellow lower stripe
    c.set(24, 4, kr1)             # left spindle hole
    c.set(27, 4, kr1)             # right spindle hole
    c.hline(25, 26, 4, kr2)       # center tape sight window
    c.hline(24, 27, 6, cw4)       # trapezoid bottom magnetic-head ridge

    # Bottom Cassette B: Charcoal Shell with Neon Teal & Pink City-Pop Chrome Label (x=22..30, y=9..14)
    c.rect(22, 9, 30, 14, kr1)
    c.rect(22, 9, 29, 13, kr3)
    c.hline(23, 28, 10, tl5)      # vibrant turquoise-mint label header
    c.hline(23, 28, 11, w6)       # white handwritten title band
    c.set(25, 11, pk5)            # hot-pink Type-II CrO2 accent
    c.set(24, 11, kr1)            # left spindle hole
    c.set(27, 11, kr1)            # right spindle hole
    c.hline(24, 27, 13, kr4)      # bottom head shield ridge

    c.save("jp-j12-cassette-walkman")


# ---------------------------------------------------------------------------
# 7. jp-j12-milk-bottles-box (32x16, 2x1, C)
# Pair of nostalgic Showa glass dairy bottles: white milk and brown coffee milk
# with tiny paper pull-caps.
# ---------------------------------------------------------------------------
def gen_milk_bottles_box() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w5, w6 = P["white"][5], P["white"][6]
    cw3, cw4, cw5 = P["coolwhite"][3:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    gl4, gl5, gl6 = P["glass"][4:7]
    bl4, bl5 = P["blue"][4], P["blue"][5]
    rd4, rd5 = P["red"][4], P["red"][5]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    o4, o5 = P["orange"][4], P["orange"][5]
    cd3, cd4, cd5, cd6 = P["cedar"][3:7]
    wd3, wd4, wd5 = P["wood"][3:6]

    # Contact shadows (2 chubby 180ml Showa glass dairy bottles + 2 popped paper pull-caps)
    c.ellipse(7.5, 13.3, 4.2, 1.5, sh)
    c.ellipse(16.5, 13.3, 4.2, 1.5, sh)
    c.ellipse(25.0, 9.2, 2.8, 1.8, sh)
    c.ellipse(27.5, 12.8, 2.8, 1.8, sh)

    # --- 1. Left: Chubby 180ml Showa Glass White Milk Bottle ('牛乳', x=4..10, y=1..13) ---
    # Round red-and-cream cardboard pull-cap seated in glass mouth + tiny white pull-ear! (y=1..2)
    c.hline(5, 9, 1, cr6)
    c.set(6, 1, bl4)              # blue printed dairy ring on paper cap
    c.set(8, 1, bl4)
    c.set(10, 1, w6)              # tiny 1px cellophane/paper pull-tab ear sticking out right!
    # Thick rolled clear-glass bottle mouth rim (x=5..9, y=2..3)
    c.hline(5, 9, 2, gl6)
    c.set(5, 2, w6)
    # Tapered glass bottle neck (x=5..9, y=3..5) showing clear glass headspace above milk
    c.rect(5, 3, 9, 4, gl5)
    c.set(5, 3, w6)
    c.set(9, 4, gl4)
    c.hline(5, 9, 5, w6)          # fresh white whole-milk meniscus line!
    # Plump cylindrical glass dairy bottle body filled with white milk (x=4..10, y=6..13)
    c.rect(4, 6, 10, 12, w6)
    c.vline(4, 6, 12, gl6)        # thick outer glass left refraction rim
    c.vline(5, 6, 12, w6)         # bright white specular streak
    c.vline(9, 6, 12, cw5)
    c.vline(10, 6, 12, cw4)       # shaded right curved glass wall
    # Classic printed cobalt-blue & red Showa dairy bottle crest on front (x=6..8, y=8..10)
    c.hline(6, 8, 8, bl4)
    c.set(7, 9, rd5)              # iconic dairy emblem dot
    c.hline(6, 8, 10, bl4)
    # Heavy rounded glass base (x=5..9, y=13)
    c.hline(5, 9, 13, gl6)
    c.set(5, 13, w6)
    c.set(9, 13, cw4)

    # --- 2. Center: Chubby 180ml Showa Glass Brown Coffee-Milk Bottle ('コーヒー牛乳', x=13..19, y=1..13) ---
    # Golden-orange cardboard pull-cap seated in top mouth + tiny pull-tab ear (y=1..2)
    c.hline(14, 18, 1, y5)
    c.set(15, 1, o5)
    c.set(17, 1, o5)
    c.set(19, 1, cr6)             # tiny paper pull-tab ear!
    # Thick rolled clear-glass bottle lip & neck (x=14..18, y=2..4)
    c.hline(14, 18, 2, gl6)
    c.set(14, 2, w6)
    c.rect(14, 3, 18, 4, gl5)
    c.set(14, 3, w6)
    c.set(18, 4, gl4)
    c.hline(14, 18, 5, cd6)       # creamy café-au-lait meniscus!
    # Plump cylindrical glass body filled with nostalgic sweet brown coffee milk (x=13..19, y=6..12)
    c.rect(13, 6, 19, 12, cd5)
    c.vline(13, 6, 12, gl6)       # outer clear-glass left wall catchlight
    c.vline(14, 6, 11, cd6)       # warm caramel-milk highlight
    c.vline(18, 6, 12, cd4)
    c.vline(19, 6, 12, wd4)       # deep roasted coffee-milk right shade
    # Crisp white & crimson vintage 'コーヒー' label print on glass front (x=15..17, y=8..10)
    c.hline(15, 17, 8, w6)
    c.set(16, 9, rd5)
    c.hline(15, 17, 10, w6)
    # Heavy glass bottle heel (x=14..18, y=13)
    c.hline(14, 18, 13, gl6)
    c.set(14, 13, w6)
    c.set(18, 13, gl4)

    # --- 3. Right: Two Popped Round Paper Pull-Caps & Tiny Cap-Opener Pick (x=22..30, y=3..13) ---
    # Nostalgic Showa red-knob metal needle milk-cap pick ('フタ開け') at top-right (x=23..29, y=3..4)
    c.rect(23, 3, 25, 4, rd5)     # cute red plastic thumb handle
    c.set(23, 3, pk5)
    c.hline(26, 29, 4, P["steel"][6])  # gleaming steel needle tip!
    c.set(27, 4, w6)

    # Upper Cap: Round Blue-printed whole-milk cardboard disk cap with tiny pull-ear (x=22..26, y=6..9)
    c.hline(23, 25, 6, w6)
    c.rect(22, 7, 26, 8, cr6)
    c.hline(23, 25, 9, cr4)
    c.set(21, 7, w6)              # little paper pull-ear tab on left!
    c.hline(23, 25, 7, bl5)       # printed blue dairy ring
    c.set(24, 8, bl4)

    # Lower Cap: Round Crimson-printed coffee-milk disk cap with pull-ear (x=25..29, y=10..13)
    c.hline(26, 28, 10, w6)
    c.rect(25, 11, 29, 12, cr6)
    c.hline(26, 28, 13, cr4)
    c.set(30, 11, w6)             # little paper pull-ear tab on right!
    c.hline(26, 28, 11, rd5)      # printed crimson-orange cap ring
    c.set(27, 12, o5)

    c.save("jp-j12-milk-bottles-box")


# ---------------------------------------------------------------------------
# 8. jp-j12-mosquito-coil-pig (32x16, 2x1, C)
# Iconic white ceramic pig-shaped katori-senko mosquito coil holder puffing tiny smoke
# beside a red watermelon slice and round uchiwa fan.
# ---------------------------------------------------------------------------
def gen_mosquito_coil_pig() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1 = P["kuro"][1]
    w4, w5, w6 = P["white"][4:7]
    cw3, cw4, cw5 = P["coolwhite"][3:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    st4, st5, st6 = P["steel"][4:7]
    dw1 = P["darkwood"][1]
    gr2, gr3, gr4, gr5 = P["green"][2:6]
    fl5, fl6 = P["foliage"][5], P["foliage"][6]
    rd3, rd4, rd5 = P["red"][3:6]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    o5 = P["orange"][5]
    bl4, bl5 = P["blue"][4], P["blue"][5]
    cd4, cd5, cd6 = P["cedar"][4:7]

    # Contact shadows (ceramic pig holder + red watermelon wedge + round uchiwa fan)
    c.ellipse(7.0, 13.0, 4.8, 1.8, sh)
    c.ellipse(17.0, 13.2, 4.5, 1.6, sh)
    c.ellipse(26.2, 8.2, 4.2, 3.8, sh)
    c.rect(25, 11, 28, 15, sh)

    # --- 1. Left: Iconic White Ceramic Pig Mosquito-Coil Holder ('蚊遣り豚', x=1..11, y=2..13) ---
    # Delicate fragrant wisps of smoke puffing upward from snout (x=1..3, y=2..5)
    c.set(2, 2, cw5)
    c.set(1, 3, w6)
    c.set(2, 4, gl6)

    # Twisted wire carry-arch loop atop pig's back (x=6..9, y=3..4)
    c.hline(7, 8, 3, st6)
    c.set(6, 4, st5)
    c.set(9, 4, st4)

    # Plump glazed white porcelain pig body & upturned ears (x=2..11, y=4..13)
    c.set(4, 4, w6)               # left ceramic pig ear
    c.set(5, 4, pk4)
    c.set(9, 5, w6)               # tiny curled ceramic pig tail at back!
    c.ellipse(6.8, 9.0, 4.6, 3.6, w5)
    c.ellipse(6.6, 8.5, 4.3, 3.2, w6)
    # Shaded porcelain belly & stubby ceramic feet (y=12..13)
    c.hline(4, 10, 12, cw3)
    c.rect(4, 12, 5, 13, cw4)     # front stubby ceramic foot
    c.rect(9, 12, 10, 13, cw3)    # rear stubby ceramic foot
    c.set(6, 6, kr1)              # cute painted dark-ink ceramic pig eye!

    # Wide round hollow snout opening on left-front revealing burning green spiral coil! (x=2..5, y=7..11)
    c.rect(2, 7, 5, 11, cw4)
    c.hline(3, 4, 7, w6)          # glazed snout upper rim
    c.rect(3, 8, 5, 10, dw1)      # dark fireproof hollow interior
    c.set(4, 9, gr4)              # green katori-senko mosquito coil spiral inside!
    c.set(5, 9, fl5)
    c.set(3, 9, o5)               # tiny glowing orange-red burning coil tip!
    c.set(3, 10, rd5)

    # --- 2. Center: Crisp Summer Red Watermelon Crescent Slice ('スイカ', x=13..21, y=6..13) ---
    # Curved dark-green & light-green striped outer watermelon rind at bottom (x=13..21, y=11..13)
    c.hline(14, 20, 13, gr2)
    c.set(15, 13, fl5)            # dark/light green watermelon rind stripes!
    c.set(17, 13, fl5)
    c.set(19, 13, fl5)
    c.set(13, 11, gr3)
    c.set(13, 12, fl5)
    c.set(21, 11, gr2)
    c.set(21, 12, gr4)
    # Crisp pale white-green inner rind arc (x=14..20, y=11..12)
    c.hline(14, 20, 12, fl6)
    c.set(14, 11, w6)
    c.set(20, 11, fl6)

    # Juicy vibrant crimson-red triangular watermelon flesh rising to crisp apex (x=14..20, y=6..11)
    c.set(17, 6, rd5)             # pointed top apex of watermelon wedge!
    c.hline(16, 18, 7, rd5)
    c.set(16, 7, pk5)             # fresh juicy top-left glint
    c.hline(15, 19, 8, rd5)
    c.rect(14, 9, 20, 11, rd5)
    c.vline(20, 9, 10, rd4)       # shaded right wedge face
    # Three crisp dark watermelon seeds contrasting against red flesh!
    c.set(17, 8, kr1)
    c.set(15, 10, kr1)
    c.set(18, 10, kr1)

    # --- 3. Right: Traditional Round Summer Uchiwa Paper Fan ('うちわ', x=22..30, y=2..14) ---
    # Smooth round 8x8 bamboo-ribbed washi fan head (half-integer center eliminates 1px cardinal spikes!)
    c.ellipse(26.5, 5.5, 3.8, 3.8, cr5)
    c.ellipse(26.5, 5.4, 3.4, 3.4, w6)
    # Classic Showa summer artwork on fan: cool blue water ripples + bright red kingyo goldfish!
    c.hline(24, 29, 7, gl5)       # summer blue wave stripe 1
    c.hline(25, 28, 8, bl4)       # deeper blue wave stripe 2
    c.rect(25, 4, 27, 5, rd5)     # vibrant red goldfish motif in center of fan!
    c.set(28, 5, o5)              # fluttering goldfish tail
    c.set(24, 5, pk4)
    # Fan bamboo rib throat & slender flat bamboo handle below (x=25..27, y=9..14)
    c.hline(25, 28, 9, cd6)
    c.vline(26, 10, 14, cd6)
    c.vline(27, 10, 14, cd4)

    c.save("jp-j12-mosquito-coil-pig")


# ---------------------------------------------------------------------------
# 9. jp-j12-shogi-tea-newspaper (32x16, 2x1, C)
# Folded Showa daily newspaper, round reading glasses, green yunomi teacup
# and wooden soroban abacus.
# ---------------------------------------------------------------------------
def gen_shogi_tea_newspaper() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3 = P["kuro"][1:4]
    w5, w6 = P["white"][5], P["white"][6]
    cw2, cw3, cw4, cw5 = P["coolwhite"][2:6]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    st3, st4, st5 = P["steel"][3:6]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    dw1, dw2, dw3 = P["darkwood"][1:4]
    wd4, wd5, wd6 = P["wood"][4:7]
    cd4, cd5, cd6 = P["cedar"][4:7]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    o4 = P["orange"][4]
    bl4 = P["blue"][4]
    nv2 = P["navy"][2]
    gr3, gr4, gr5 = P["green"][3:6]
    fl5 = P["foliage"][5]
    md3, md4, md5, md6 = P["midori"][3:7]

    # Contact shadows (folded newspaper + round spectacles + yunomi teacup + soroban abacus)
    c.rect(3, 3, 13, 10, sh)
    c.rect(4, 11, 12, 15, sh)
    c.ellipse(17.0, 12.6, 3.8, 1.8, sh)
    c.rect(23, 4, 31, 14, sh)

    # --- 1. Upper-Left: Folded Showa Morning Daily Newspaper ('新聞', x=2..12, y=2..9) ---
    c.rect(2, 2, 12, 9, cw2)      # 3/4 stacked newsprint thickness
    c.rect(2, 2, 11, 8, cw5)
    c.hline(2, 11, 2, w6)         # crisp top fold edge
    c.vline(2, 2, 8, w6)          # left fold spine
    # Traditional vertical Japanese newspaper masthead box on right column (x=10, y=3..7)
    c.vline(10, 3, 7, bl4)
    c.set(10, 3, nv2)
    # Monochrome front-page photo & vertical ink text columns (x=4..8, y=3..7)
    c.rect(4, 3, 6, 5, st4)       # grayscale news photo
    c.set(4, 3, st5)
    c.vline(8, 3, 7, kr2)         # vertical Japanese headline column
    c.hline(4, 7, 7, st4)

    # --- 2. Lower-Left: Round Showa Reading Glasses ('丸メガネ', x=3..11, y=9..14) ---
    # Folded tortoiseshell/brass temple arms tucking back at y=9..10
    c.hline(4, 10, 9, wd5)
    # Left round lens frame (x=3..6, y=10..13) + Right round lens frame (x=8..11, y=10..13)
    c.box(3, 10, 6, 13, dw2)
    c.set(3, 10, y4)              # warm brass/tortoiseshell rim highlight
    c.rect(4, 11, 5, 12, gl6)     # clear glass lens interior L!
    c.set(4, 11, w6)              # crisp specular lens glint L
    c.set(7, 11, y4)              # nose bridge arch connecting the two round rims!
    c.box(8, 10, 11, 13, dw2)
    c.set(8, 10, y4)
    c.rect(9, 11, 10, 12, gl6)    # clear glass lens interior R!
    c.set(9, 11, w6)              # crisp specular lens glint R

    # --- 3. Center: Celadon-Green Ceramic Yunomi Teacup with Hot Green Tea (x=14..19, y=3..13) ---
    # Tiny wisp of warm tea steam rising above cup (x=16, y=3)
    c.set(16, 3, w6)
    # Dark lacquered wooden chataku tea coaster beneath cup (x=13..20, y=12..13)
    c.hline(13, 20, 12, wd5)
    c.hline(14, 19, 13, dw2)
    # Cylindrical handleless Japanese green ceramic yunomi body (x=14..19, y=5..12)
    c.rect(14, 6, 19, 11, md4)
    c.vline(14, 6, 11, md6)       # glazed celadon left highlight
    c.vline(15, 7, 11, md5)
    c.vline(19, 6, 11, md3)       # shaded right ceramic curve
    c.hline(15, 18, 12, md3)
    # Open oval porcelain rim & vivid emerald sencha green tea inside (x=14..19, y=5..6)
    c.hline(15, 18, 5, cr6)
    c.set(14, 5, w6)
    c.set(19, 5, cw4)
    c.hline(15, 18, 6, gr5)       # glowing hot green sencha tea surface!
    c.set(15, 6, fl5)

    # --- 4. Right: Shopkeeper's Wooden Soroban Japanese Abacus ('そろばん', x=22..30, y=3..13) ---
    # Dark mahogany outer frame with top-left wood bevel highlight (x=22..30, y=3..13)
    c.rect(22, 3, 30, 13, dw1)
    c.box(22, 3, 30, 13, dw2)
    c.hline(22, 29, 3, wd5)
    c.vline(22, 3, 12, wd5)

    # White/cream horizontal reckoning beam ('hari') dividing upper 1-bead & lower 4-bead decks (y=6)
    c.hline(23, 29, 6, w6)

    # Vertical bamboo rods & golden-boxwood diamond beads across columns x=23..29!
    for col_x in range(23, 30):
        if col_x % 2 == 1:
            # 4 active abacus columns at x=23, 25, 27, 29
            # Upper heaven bead at y=4 (with y=5 dark rod gap above white reckoning bar so deck split is super crisp!)
            c.set(col_x, 4, y5)
            c.set(col_x, 5, cd4 if col_x == 27 else dw1)
            # Lower earth beads (y=7..12, leaving a dark 1px gap showing slid counting state!)
            gap_y = {23: 9, 25: 10, 27: 8, 29: 11}[col_x]
            for by in range(7, 13):
                if by != gap_y:
                    c.set(col_x, by, y5 if (by % 2 == 1) else cd6)
        else:
            # Thin dark spacing shadow between bead columns (x=24, 26, 28)
            c.vline(col_x, 4, 5, dw2)
            c.vline(col_x, 7, 12, dw2)

    c.save("jp-j12-shogi-tea-newspaper")


# ---------------------------------------------------------------------------
# 10. jp-j12-watering-can-trwl (32x16, 2x1, C)
# Bright green Japanese plastic garden watering can beside a hand trowel
# and blooming red potted flower.
# ---------------------------------------------------------------------------
def gen_watering_can_trwl() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1 = P["kuro"][1]
    w5, w6 = P["white"][5], P["white"][6]
    cw3, cw4 = P["coolwhite"][3], P["coolwhite"][4]
    st3, st4, st5, st6 = P["steel"][3:7]
    gr1, gr2, gr3, gr4, gr5 = P["green"][1:6]
    fl4, fl5, fl6 = P["foliage"][4:7]
    cd4, cd5, cd6 = P["cedar"][4:7]
    wd4 = P["wood"][4]
    y5 = P["yellow"][5]
    rd3, rd4, rd5 = P["red"][3:6]
    pk5 = P["pink"][5]
    bk3, bk4, bk5, bk6 = P["brick"][3:7]
    o4, o5 = P["orange"][4], P["orange"][5]
    sl1, sl2 = P["soil"][1], P["soil"][2]

    # Contact shadows (green watering can + garden hand trowel + terracotta flower pot)
    c.ellipse(8.2, 13.2, 4.8, 1.6, sh)
    c.ellipse(17.5, 13.0, 2.6, 1.6, sh)
    c.ellipse(26.0, 13.3, 4.2, 1.6, sh)

    # --- 1. Left: Bright Green Japanese Plastic Garden Watering Can ('じょうろ', x=1..13, y=2..13) ---
    # Flared white plastic oval sprinkler rose head ('hasukuchi') on far-left spout tip (x=1..2, y=3..5)
    c.vline(1, 3, 5, w6)
    c.vline(2, 4, 5, cw4)
    c.set(1, 5, cw3)

    # Angled green watering spout rising from lower front of tank up-left to nozzle (x=3..5, y=5..10)
    c.set(3, 5, fl6)
    c.rect(3, 6, 4, 7, gr5)
    c.rect(4, 8, 5, 10, gr4)
    c.set(4, 8, fl6)

    # Molded arched green top-and-rear carry handle loop (x=6..13, y=2..10) — crisp hollow opening!
    c.hline(7, 11, 2, fl6)
    c.set(6, 3, fl6)
    c.set(6, 4, gr5)
    c.set(12, 3, gr5)
    c.vline(13, 4, 9, gr4)
    c.set(12, 10, gr3)

    # Plump bright-green molded plastic cylindrical water tank (x=5..11, y=5..13)
    c.rect(5, 5, 11, 12, gr4)
    c.hline(6, 10, 5, fl6)        # top-lit tank deck
    c.rect(7, 5, 9, 5, gr1)       # dark top water-fill opening!
    c.vline(5, 6, 12, gr5)        # bright left plastic sheen
    c.set(6, 7, fl6)
    c.vline(11, 6, 12, gr3)       # shaded right tank wall
    c.hline(6, 10, 13, gr3)       # rounded bottom base
    c.set(6, 13, gr4)

    # --- 2. Center: Wooden-Handled Steel Garden Hand Trowel ('移植ごて', x=15..19, y=3..13) ---
    # Turned natural beechwood handle at top with hanging hole & brass collar (x=16..18, y=3..8)
    c.hline(16, 18, 3, cd6)
    c.rect(16, 4, 18, 7, cd5)
    c.vline(16, 4, 7, cd6)
    c.vline(18, 4, 7, wd4)
    c.set(17, 4, kr1)             # tiny handle lanyard hole
    c.hline(16, 18, 8, y5)        # gleaming brass ferrule ring!
    # Curved concave stainless-steel trowel scoop blade pointing down (x=15..19, y=9..13)
    c.rect(15, 9, 19, 11, st5)
    c.vline(15, 9, 11, w6)        # sharp top-left metallic blade edge glint
    c.vline(16, 9, 11, st6)
    c.vline(17, 9, 11, st3)       # concave scoop center shadow!
    c.vline(19, 9, 11, st4)
    c.hline(16, 18, 12, st5)      # tapered lower trowel point
    c.set(16, 12, w6)
    c.set(17, 13, st6)            # crisp pointed tip at y=13

    # --- 3. Right: Blooming Red Potted Geranium / Alley Flower ('鉢植え', x=22..30, y=2..13) ---
    # Warm terracotta clay flowerpot with rolled rim (x=22..30, y=9..13)
    c.hline(22, 30, 9, bk6)       # wide rolled terracotta pot rim
    c.set(22, 9, o5)              # sunny terracotta rim highlight
    c.hline(23, 29, 9, sl1)       # dark potting soil visible inside rim
    c.hline(22, 30, 10, bk5)
    c.rect(23, 11, 29, 12, bk5)
    c.vline(23, 11, 12, bk6)      # left clay highlight
    c.vline(29, 11, 12, bk3)      # right clay shadow
    c.hline(24, 28, 13, bk4)

    # Lush green leaves spilling above terracotta pot rim (x=22..30, y=5..8)
    c.rect(23, 6, 29, 8, gr4)
    c.set(22, 7, fl6)             # bright leaf tip L
    c.set(23, 6, fl5)
    c.set(26, 7, fl6)             # bright center leaf
    c.set(30, 7, gr3)             # leaf tip R
    c.set(28, 8, gr2)

    # Three cheerful blooming crimson-red flower clusters with golden-yellow centers (x=23..29, y=2..6)
    # Top-center main bloom (x=25..27, y=2..4)
    c.rect(25, 2, 27, 4, rd5)
    c.set(25, 2, pk5)
    c.set(26, 3, y5)              # bright yellow stamen center!
    # Left bloom (x=23..25, y=4..6)
    c.rect(23, 4, 25, 5, rd5)
    c.set(23, 4, pk5)
    c.set(24, 5, y5)
    # Right bloom (x=27..29, y=4..6)
    c.rect(27, 4, 29, 6, rd4)
    c.set(28, 4, rd5)
    c.set(28, 5, y5)

    c.save("jp-j12-watering-can-trwl")


ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j12-cream-soda-napo", 2, 1, "C"),
    ("jp-j12-pudding-a-la-mode", 2, 1, "C"),
    ("jp-j12-dagashi-snacks-pk", 2, 1, "C"),
    ("jp-j12-kendama-menko-set", 2, 1, "C"),
    ("jp-j12-croquette-bag-shw", 2, 1, "C"),
    ("jp-j12-cassette-walkman", 2, 1, "C"),
    ("jp-j12-milk-bottles-box", 2, 1, "C"),
    ("jp-j12-mosquito-coil-pig", 2, 1, "C"),
    ("jp-j12-shogi-tea-newspaper", 2, 1, "C"),
    ("jp-j12-watering-can-trwl", 2, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 264
    cell_h = 200
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J12 Showa Shotengai, Dagashiya & Kissaten - Final Batch j12_b10 (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 14 + (116 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 14
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j12-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_cream_soda_napo()
    gen_pudding_a_la_mode()
    gen_dagashi_snacks_pk()
    gen_kendama_menko_set()
    gen_croquette_bag_shw()
    gen_cassette_walkman()
    gen_milk_bottles_box()
    gen_mosquito_coil_pig()
    gen_shogi_tea_newspaper()
    gen_watering_can_trwl()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
