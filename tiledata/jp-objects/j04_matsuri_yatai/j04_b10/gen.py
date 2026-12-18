#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Summer Festival Objects — J04 (j04_matsuri_yatai), Final Batch j04_b10
(마츠리 바닥·길가 스토리텔링 마이크로 소품 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
Perspective: Form-Class Physical-Depth 3/4 top-down orthographic (Class C micro-vignettes; zero baked-in people).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j04-dropped-mask-fan", 2, 1, "C"),
    ("jp-j04-goldfish-bag-set", 2, 1, "C"),
    ("jp-j04-takoyaki-drinks", 2, 1, "C"),
    ("jp-j04-sparkler-ash-spot", 2, 1, "C"),
    ("jp-j04-festival-confetti", 2, 1, "C"),
    ("jp-j04-candy-apple-drop", 2, 1, "C"),
    ("jp-j04-geta-pair-step", 2, 1, "C"),
    ("jp-j04-folding-lantern-sm", 2, 1, "C"),
    ("jp-j04-mosquito-coil-can", 2, 1, "C"),
    ("jp-j04-festival-cat-snack", 2, 1, "C"),
]


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px[x, y] = CLEAR
            else:
                assert c[:3] in ALLOWED_RGB, f"Illegal color {c}"
                self.px[x, y] = (c[0], c[1], c[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0
                ny = (y - cy) / ry if ry > 0 else 0
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-j04-dropped-mask-fan (32x16, 2x1, Class C)
# Evocative post-festival street detail: dropped painted white fox mask
# lying beside a colorful summer paper uchiwa fan
# ---------------------------------------------------------------------------
def gen_dropped_mask_fan() -> None:
    cv = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    yl = P["yellow"]
    pk = P["pink"]
    nv = P["navy"]
    cd = P["cedar"]
    wd = P["wood"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadows (bottom-right offset)
    cv.ellipse_fill(9.5, 11.2, 5.4, 3.3, ap[0])
    cv.ellipse_fill(22.5, 9.8, 5.6, 3.6, ap[0])
    cv.line(26, 12, 30, 14, ap[0])

    # -----------------------------------------------------------------------
    # Left: Dropped Painted White Kitsune (Fox) Mask (狐のお面, x=1..14, y=2..14)
    # -----------------------------------------------------------------------
    # Trailing elastic red-and-gold head cord looped out to the left (x=1..4, y=8..12)
    cv.set(2, 8, rd[3])
    cv.set(1, 9, rd[4])
    cv.set(1, 10, yl[4])
    cv.set(2, 11, rd[3])
    cv.set(3, 11, ap[0])

    # Molded mask lower 3/4 rim thickness (y=9..13)
    cv.ellipse_fill(9.0, 9.5, 5.0, 3.5, cw[1])
    cv.rect(7, 11, 11, 13, cw[1])
    cv.hline(8, 10, 14, ap[0])

    # Pointed sculpted fox ears at upper-left (x=4..6, y=2..5) & upper-right (x=11..13, y=2..5)
    # Left ear
    cv.set(4, 2, cw[2])
    cv.hline(4, 5, 3, wh[6])
    cv.hline(4, 6, 4, wh[6])
    cv.set(5, 4, rd[4])  # crimson inner-ear triangle
    cv.set(5, 5, rd[3])
    cv.vline(3, 3, 5, cw[1])
    # Right ear
    cv.set(13, 2, cw[2])
    cv.hline(12, 13, 3, wh[5])
    cv.hline(11, 13, 4, wh[5])
    cv.set(12, 4, rd[4])  # crimson inner-ear triangle
    cv.set(12, 5, rd[3])
    cv.vline(14, 3, 5, cw[1])

    # Smooth white porcelain-like 3/4 upper mask shell (x=4..13, y=5..12)
    cv.ellipse_fill(8.8, 8.2, 4.6, 3.2, wh[5])
    cv.ellipse_fill(8.5, 7.8, 4.0, 2.6, wh[6])  # top-left lit brow & bridge
    # Narrowed fox muzzle tapering forward-down (x=7..10, y=10..12)
    cv.rect(7, 10, 10, 12, wh[5])
    cv.hline(8, 9, 10, wh[6])
    cv.hline(7, 10, 13, cw[2])  # 1px 3/4 muzzle thickness bevel

    # Traditional vermilion kitsune markings: forehead flame, sweeping eye corners & whiskers
    cv.set(8, 5, rd[4])
    cv.set(9, 6, rd[3])
    # Left & right narrow curved fox eyes + crimson eyeliner sweep
    cv.set(6, 7, rd[4])
    cv.set(6, 8, kr[1])
    cv.set(7, 8, kr[0])
    cv.set(11, 7, rd[4])
    cv.set(11, 8, kr[1])
    cv.set(10, 8, kr[0])
    # Red cheek whisker strokes
    cv.set(5, 9, rd[4])
    cv.set(6, 10, rd[3])
    cv.set(12, 9, rd[4])
    cv.set(11, 10, rd[3])
    # Dark sculpted fox nose tip at muzzle front (x=8..9, y=11..12)
    cv.hline(8, 9, 11, kr[0])
    cv.set(9, 12, rd[3])  # red painted upper-lip accent

    # -----------------------------------------------------------------------
    # Right: Colorful Summer Paper Uchiwa Fan (夏祭りの団扇, x=17..30, y=4..13)
    # -----------------------------------------------------------------------
    # 1px 3/4 lower paper fan rim thickness (cw[2] / nv[0])
    cv.ellipse_fill(22.0, 8.8, 5.2, 3.6, nv[0])
    # Rounded horizontal-oval uchiwa paddle face (x=17..27, y=4..11)
    cv.ellipse_fill(22.0, 8.0, 5.1, 3.5, nv[2])
    cv.ellipse_fill(21.8, 7.6, 4.5, 2.9, nv[3])
    # White paper trim & refreshing summer wave crest along bottom-left of fan
    cv.hline(19, 23, 10, wh[6])
    cv.hline(18, 24, 11, cw[4])
    cv.set(20, 9, wh[6])
    cv.set(22, 9, P["teal"][4])
    # Bursting golden-yellow & pink hanabi firework motif on the deep indigo fan face!
    cv.set(21, 6, wh[6])
    cv.set(20, 6, yl[5])
    cv.set(22, 6, yl[5])
    cv.set(21, 5, yl[5])
    cv.set(21, 7, yl[4])
    cv.set(19, 7, pk[4])
    cv.set(23, 5, pk[5])
    cv.set(24, 7, rd[4])
    cv.set(19, 5, rd[4])

    # Bamboo rib spine hub (x=25..26, y=9..10) & flat bamboo handle extending bottom-right
    cv.rect(25, 9, 26, 10, cd[5])
    cv.set(25, 9, cd[6])
    cv.line(26, 10, 30, 12, cd[6])
    cv.line(26, 11, 30, 13, wd[3])
    cv.set(30, 13, wd[1])

    cv.save("jp-j04-dropped-mask-fan")


# ---------------------------------------------------------------------------
# 2. jp-j04-goldfish-bag-set (32x16, 2x1, Class C)
# Adorable Japanese festival keepsake vignette: tied clear water bag holding
# tiny orange goldfish resting beside a striped pink water-balloon yoyo
# ---------------------------------------------------------------------------
def gen_goldfish_bag_set() -> None:
    cv = Canvas(32, 16)
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    og = P["orange"]
    rd = P["red"]
    yl = P["yellow"]
    pk = P["pink"]
    tl = P["teal"]
    bl = P["blue"]
    cr = P["cream"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadows
    cv.ellipse_fill(9.2, 13.5, 5.8, 1.8, ap[0])
    cv.ellipse_fill(23.5, 13.5, 4.6, 1.7, ap[0])

    # -----------------------------------------------------------------------
    # Left: Tied Clear Water Bag holding Tiny Orange Goldfish (金魚袋, x=3..15, y=1..14)
    # -----------------------------------------------------------------------
    # Flared clear plastic ruffle ears above tie (x=7..11, y=1..2)
    cv.set(7, 1, cw[4])
    cv.hline(8, 10, 1, wh[6])
    cv.set(11, 1, cw[3])
    cv.hline(7, 11, 2, gl[6])
    cv.set(9, 2, wh[6])

    # Festive red twist-tie knot & yellow plastic carrying cord loop (y=2..5)
    cv.hline(8, 10, 3, rd[4])
    cv.set(8, 3, rd[5])
    # Yellow carrying loop draping to upper-right of neck (x=11..14, y=2..5)
    cv.hline(11, 13, 2, yl[5])
    cv.set(14, 3, yl[4])
    cv.set(14, 4, yl[3])
    cv.hline(11, 13, 4, yl[4])

    # Plump 3/4 transparent polyethylene bag silhouette (x=3..14, y=4..13)
    cv.ellipse_fill(8.8, 9.4, 5.6, 4.3, gl[2])
    cv.ellipse_fill(8.8, 9.2, 4.8, 3.7, gl[4])
    # Upper air pocket & 3/4 elliptical water meniscus ring at y=5..7
    cv.hline(6, 11, 4, cw[4])
    cv.hline(5, 12, 5, gl[6])
    cv.ellipse_fill(8.8, 6.4, 4.2, 1.2, gl[5])
    cv.hline(6, 11, 6, gl[6])
    cv.set(7, 6, wh[6])  # bright surface ripple

    # Crystal-clear water lower sheen & crisp bag corner pleats
    cv.hline(5, 12, 12, gl[5])
    cv.set(3, 12, cw[3])  # heat-sealed bottom-left bag corner ear
    cv.set(14, 12, gl[2]) # heat-sealed bottom-right bag corner ear
    # Wet glossy curved specular highlight along upper-left bag wall (x=4..5, y=6..10)
    cv.vline(4, 7, 9, wh[6])
    cv.set(5, 6, wh[6])
    cv.set(4, 10, gl[6])

    # Tiny lively vermilion-orange Ryukin goldfish swimming inside! (x=6..11, y=8..11)
    cv.rect(7, 9, 9, 10, og[4])
    cv.hline(7, 8, 9, rd[4])     # rich crimson-orange dorsal back
    cv.set(8, 10, og[5])         # golden belly gleam
    cv.set(6, 9, kr[0])          # tiny dark goldfish eye facing left
    # Fluttering translucent white-and-orange fantail fin (x=10..11, y=8..11)
    cv.set(10, 9, og[5])
    cv.set(10, 10, wh[6])
    cv.set(11, 8, wh[6])
    cv.set(11, 11, og[4])
    # Second tiny red demekin/baby goldfish near upper-right water (x=10..12, y=7..8)
    cv.set(11, 7, rd[4])
    cv.set(12, 7, og[5])
    cv.set(10, 8, rd[3])

    # -----------------------------------------------------------------------
    # Right: Striped Pink Mizu-Yoyo Water Balloon (水ヨーヨー, x=19..30, y=5..13)
    # -----------------------------------------------------------------------
    # Spherical 9x9 glossy pink water balloon (x=19..27, y=5..13)
    cv.ellipse_fill(23.0, 9.2, 4.3, 4.1, pk[1])
    cv.ellipse_fill(22.8, 9.0, 3.8, 3.6, pk[3])
    cv.ellipse_fill(22.2, 8.2, 2.8, 2.6, pk[4])

    # Signature swirling multi-color Japanese festival yoyo stripes (yellow, cyan-teal, white)
    cv.line(20, 7, 25, 10, yl[5])
    cv.line(19, 9, 24, 12, tl[4])
    cv.set(21, 11, wh[6])
    cv.set(22, 11, wh[6])
    cv.set(25, 8, bl[4])
    cv.set(26, 9, bl[3])

    # Wet glossy top-left specular shine & top tied rubber nozzle knot
    cv.rect(20, 6, 21, 7, wh[6])
    cv.set(22, 6, pk[5])
    cv.set(24, 4, pk[3])  # tiny tied balloon nozzle nipple
    cv.set(24, 5, yl[4])  # yellow plastic clip ring

    # Elastic rubber string & finger loop resting on pavement to the right (x=25..30, y=5..13)
    cv.set(25, 5, cr[5])
    cv.set(26, 6, cr[5])
    cv.vline(28, 8, 10, cr[4])
    # Finger loop lying flat in 3/4 on ground (x=27..30, y=11..13)
    cv.hline(28, 29, 11, cr[6])
    cv.set(27, 12, cr[5])
    cv.set(30, 12, cr[4])
    cv.hline(28, 29, 13, yl[4])

    cv.save("jp-j04-goldfish-bag-set")


# ---------------------------------------------------------------------------
# 3. jp-j04-takoyaki-drinks (32x16, 2x1, Class C)
# Festive snack cluster on pavement/bench: wooden boat tray of sauced
# takoyaki, rainbow shaved-ice cup, and sparkling glass ramune bottle
# ---------------------------------------------------------------------------
def gen_takoyaki_drinks() -> None:
    cv = Canvas(32, 16)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    og = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    fl = P["foliage"]
    rd = P["red"]
    pk = P["pink"]
    gr = P["green"]
    tl = P["teal"]
    bl = P["blue"]
    gl = P["glass"]
    ap = P["asphalt"]

    # Crisp ground contact shadows for all 3 snack items
    cv.ellipse_fill(8.2, 13.5, 6.4, 1.8, ap[0])
    cv.ellipse_fill(19.5, 13.5, 3.6, 1.6, ap[0])
    cv.ellipse_fill(27.5, 13.5, 2.8, 1.5, ap[0])

    # -----------------------------------------------------------------------
    # Left: Shaved-Pine Boat Tray (舟皿) of 6 Sauced Takoyaki Balls (x=1..14, y=5..13)
    # -----------------------------------------------------------------------
    # Pointed wooden boat tray rim & 3/4 curved hull side (y=7..13)
    cv.hline(3, 12, 8, cd[5])
    cv.hline(2, 13, 9, cd[6])
    cv.set(1, 10, cd[5])   # pointed bow tip left
    cv.set(14, 10, cd[4])  # pointed stern tip right
    cv.hline(2, 13, 11, cd[5])
    # 2px front wooden boat wall thickness (y=12..13)
    cv.hline(2, 13, 12, wd[4])
    cv.hline(3, 12, 13, wd[2])

    # 6 plump golden takoyaki balls in 2x3 arrangement (x=3..12, y=6..10)
    ball_centers = [(4, 7), (7, 7), (10, 7), (5, 9), (8, 9), (11, 9)]
    for bx, by in ball_centers:
        # Golden-brown crispy batter lower hemisphere
        cv.rect(bx, by, bx + 1, by + 1, og[4])
        cv.set(bx, by + 1, yl[4])
        # Glossy dark savory takoyaki sauce cap
        cv.hline(bx, bx + 1, by, dw[2])
        cv.set(bx + 1, by, dw[1])

    # Signature creamy white mayo zig-zag drizzle, green aonori & ruby beni-shoga ginger!
    for mx, my in ((4, 7), (7, 8), (8, 9), (10, 7), (11, 9)):
        cv.set(mx, my, cr[6])
    cv.set(5, 9, wh[6])
    cv.set(6, 7, fl[4])   # aonori flake
    cv.set(9, 9, fl[5])   # aonori flake
    cv.set(7, 7, rd[4])   # tiny red pickled ginger topper
    # Wooden toothpick sticking jauntily out of right-most takoyaki (x=12..13, y=5..7)
    cv.set(13, 5, cr[6])
    cv.set(12, 6, cd[5])

    # -----------------------------------------------------------------------
    # Center: Rainbow Shaved-Ice Cup (レインボーかき氷, x=15..23, y=3..13)
    # -----------------------------------------------------------------------
    # Red spoon-straw poking out upper-right of ice dome (x=22..23, y=3..5)
    cv.set(23, 3, rd[4])
    cv.set(22, 4, rd[5])

    # Fluffy mounded shaved-ice dome (x=16..22, y=4..8) striped in rainbow syrups!
    # Crown: strawberry pink-red + sparkling ice crystal highlight
    cv.hline(18, 20, 4, pk[4])
    cv.set(18, 4, wh[6])
    cv.hline(17, 21, 5, rd[4])
    cv.set(17, 5, pk[5])
    # Mid band: sunny lemon yellow
    cv.hline(16, 22, 6, yl[5])
    cv.set(16, 6, wh[6])
    # Lower dome band: emerald melon green & Blue-Hawaii cyan
    cv.hline(16, 20, 7, gr[4])
    cv.hline(19, 22, 7, tl[4])
    cv.set(17, 7, gr[5])

    # Flared scalloped white flower-rim plastic cup (x=15..23, y=8..13)
    cv.hline(15, 23, 8, wh[6])
    cv.hline(16, 22, 9, cw[4])
    # Tapered cup base with classic blue/red penguin-wave festival print (x=17..21, y=10..13)
    cv.rect(17, 10, 21, 13, cw[5])
    cv.vline(17, 10, 12, wh[6])
    cv.vline(21, 10, 12, cw[3])
    cv.hline(18, 20, 11, bl[4])  # blue wave band on cup
    cv.set(19, 10, rd[4])        # tiny red festival sun/crest dot
    cv.hline(18, 20, 13, cw[2])

    # -----------------------------------------------------------------------
    # Right: Sparkling Glass Ramune Bottle (ラムネ瓶, x=25..29, y=2..13)
    # -----------------------------------------------------------------------
    # Sky-blue plastic drinking cap collar at top (x=26..28, y=2..3)
    cv.hline(26, 28, 2, bl[5])
    cv.hline(26, 28, 3, bl[4])
    # Upper codd-neck glass chamber holding the gleaming glass marble (y=4..6)
    cv.hline(26, 28, 4, gl[5])
    cv.set(27, 5, wh[6])   # iconic trapped Ramune marble gleam!
    cv.set(26, 5, gl[4])
    cv.set(28, 5, gl[2])
    # Pinched codd-neck waist indent at y=6
    cv.set(26, 6, gl[5])
    cv.set(27, 6, gl[4])
    cv.set(28, 6, gl[2])
    # Sparkling turquoise glass bottle cylinder (x=25..29, y=7..13)
    for by in range(7, 13):
        cv.set(25, by, gl[3])
        cv.set(26, by, gl[6])  # bright vertical glass reflection
        cv.set(27, by, gl[4])
        cv.set(28, by, gl[3])
        cv.set(29, by, gl[1])
    # Festive white-and-red paper Ramune label wrapped around middle (y=9..10)
    cv.rect(26, 9, 28, 10, wh[6])
    cv.set(27, 9, rd[4])
    cv.set(28, 10, bl[4])
    # Rounded thick glass bottle base (y=13)
    cv.hline(26, 28, 13, gl[2])
    cv.set(26, 13, gl[5])

    cv.save("jp-j04-takoyaki-drinks")


# ---------------------------------------------------------------------------
# 4. jp-j04-sparkler-ash-spot (32x16, 2x1, Class C)
# Nostalgic summer-night aftermath: charred wire sparkler stems, spent
# fireworks ash ring, and a tiny empty sparkler box
# ---------------------------------------------------------------------------
def gen_sparkler_ash_spot() -> None:
    cv = Canvas(32, 16)
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    pk = P["pink"]
    wh = P["white"]
    ib = P["ibushi"]
    st = P["steel"]
    sn = P["stone"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadows under empty sparkler packet & ash ring
    cv.rect(3, 13, 12, 14, ap[0])
    cv.ellipse_fill(21.0, 9.5, 6.2, 3.8, ap[0])

    # -----------------------------------------------------------------------
    # Left: Tiny Empty Printed Sparkler Box / Packet (手持ち花火箱, x=2..12, y=5..13)
    # 3/4 flat rectangular box: 6px top face (y=5..10) + 1px front edge + 1px box thickness
    # -----------------------------------------------------------------------
    cv.box(2, 5, 11, 12, nv[0], nv[2])
    cv.rect(3, 6, 10, 10, nv[3])
    cv.hline(3, 10, 5, nv[4])  # top-left lit cardboard edge
    # Festive summer hanabi starburst artwork printed on box lid
    cv.set(6, 8, wh[6])
    cv.set(5, 7, yl[5])
    cv.set(7, 7, yl[5])
    cv.set(5, 9, pk[4])
    cv.set(7, 9, og[4])
    cv.set(6, 6, yl[4])
    # Red-and-white title banner strip along left end of packet (x=3..4, y=6..10)
    cv.vline(3, 6, 10, rd[4])
    cv.vline(4, 7, 9, wh[6])
    # 3/4 front cardboard thickness (y=11..12) + dark open empty mouth on right end (x=11)
    cv.hline(3, 10, 11, yl[4])
    cv.hline(2, 11, 12, nv[1])
    cv.vline(11, 6, 11, kr[0])  # open dark empty sleeve mouth
    cv.set(12, 8, nv[2])        # opened paper flap tab sticking out
    cv.set(12, 9, rd[3])

    # -----------------------------------------------------------------------
    # Center-Right: Spent Fireworks Ash Ring & Scorch Spot (x=15..27, y=5..13)
    # -----------------------------------------------------------------------
    # Powdery pale gray outer ash ring + dark scorched charcoal center
    cv.ellipse_fill(21.0, 9.2, 5.8, 3.4, ib[4])
    cv.ellipse_fill(21.0, 9.0, 4.9, 2.8, ib[6])
    cv.ellipse_fill(21.0, 9.2, 3.6, 2.0, kr[2])
    cv.ellipse_fill(21.0, 9.2, 2.3, 1.2, kr[0])
    # Organic flaky white-ash speckles & warm spent cinders around the ring
    for ax, ay, col in (
        (16, 8, ib[7]),
        (18, 6, ib[7]),
        (24, 7, ib[6]),
        (26, 9, ib[5]),
        (23, 11, ib[7]),
        (17, 11, sn[4]),
        (20, 9, og[3]),  # tiny warm fading ember speck in center soot
    ):
        cv.set(ax, ay, col)

    # -----------------------------------------------------------------------
    # Three Crossed Charred Wire Sparkler Stems (燃え尽きた手持ち花火)
    # -----------------------------------------------------------------------
    # Stem 1 (upper-left to center: silver wire handle -> gnarled charred coating + last ember)
    cv.line(13, 3, 17, 5, st[5])
    cv.set(13, 3, st[6])
    cv.line(18, 6, 22, 8, kr[1])
    cv.set(19, 6, ib[5])
    cv.set(21, 8, ib[6])
    cv.set(23, 8, og[4])  # nostalgic last glowing orange-gold sparkler ember!
    cv.set(23, 7, yl[5])

    # Stem 2 (lower-right to center-left: twisted pink/red paper handle -> curled burnt tip)
    cv.line(25, 12, 29, 13, rd[4])
    cv.set(27, 12, pk[5])
    cv.set(29, 13, yl[4])
    cv.line(18, 10, 24, 11, kr[1])
    cv.set(17, 11, ib[6])  # curled fragile white ash tip
    cv.set(19, 10, ib[4])

    # Stem 3 (upper-right wire stem resting diagonally across rim)
    cv.line(26, 4, 30, 3, st[5])
    cv.line(22, 6, 25, 5, kr[1])
    cv.set(22, 6, ib[5])

    cv.save("jp-j04-sparkler-ash-spot")


# ---------------------------------------------------------------------------
# 5. jp-j04-festival-confetti (32x16, 2x1, Class C)
# Subtle late-night matsuri street scatter: colorful fallen paper confetti,
# bamboo yakitori skewers, and a crushed paper cup
# ---------------------------------------------------------------------------
def gen_festival_confetti() -> None:
    cv = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    bl = P["blue"]
    pk = P["pink"]
    yl = P["yellow"]
    tl = P["teal"]
    og = P["orange"]
    cd = P["cedar"]
    sw = P["straw"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # -----------------------------------------------------------------------
    # Left: Crushed Disposable Festival Paper Cup lying on its side (x=3..12, y=4..12)
    # -----------------------------------------------------------------------
    cv.rect(4, 11, 12, 12, ap[0])  # crisp contact shadow under cup
    # Cup body lying horizontally-tilted (open mouth on left x=3..6, crumpled base on right x=11..12)
    cv.rect(5, 5, 11, 10, wh[5])
    cv.hline(6, 11, 5, wh[6])      # top lit paper ridge
    cv.hline(5, 11, 10, cw[2])     # lower shaded curve
    # Crushed inward dent crease across mid-cup (x=7..9, y=7..8)
    cv.hline(7, 9, 7, cw[3])
    cv.set(8, 8, cw[2])
    # Festive red & blue matsuri stripe print around cup body
    cv.vline(7, 5, 10, rd[4])
    cv.set(7, 7, rd[2])            # darkened inside the dent crease!
    cv.vline(9, 5, 10, bl[4])
    cv.set(9, 7, bl[2])
    # Flattened 3/4 elliptical open cup rim & dark interior cavity on left (x=3..5, y=6..10)
    cv.vline(3, 6, 10, cw[4])
    cv.vline(4, 5, 11, wh[6])
    cv.vline(5, 6, 10, kr[2])      # shaded cup mouth interior
    cv.set(5, 8, kr[1])
    # Crumpled bottom rim on right (x=12, y=6..9)
    cv.vline(12, 6, 9, cw[3])

    # -----------------------------------------------------------------------
    # Center-Right: Small Corner of Waxed Food Napkin & Crossed Bamboo Yakitori Skewers
    # -----------------------------------------------------------------------
    # Small folded red-checkered wax food paper sheet underneath skewers (x=15..20, y=10..13)
    cv.rect(15, 13, 20, 13, ap[0])
    cv.rect(15, 10, 19, 12, cr[5])
    cv.hline(15, 18, 10, cr[6])
    cv.set(16, 11, rd[4])
    cv.set(18, 12, rd[4])

    # Contact shadows 1px beneath both bamboo yakitori skewers
    cv.line(15, 10, 27, 6, ap[0])
    cv.line(17, 9, 29, 13, ap[0])

    # Bamboo Skewer 1 (pointing down-left: paddle handle at x=25..27, y=4..5 -> tip at x=15, y=9)
    cv.line(15, 9, 25, 5, sw[5])
    # Flat bamboo paddle grip (`鉄砲串`) with red festival grade tip
    cv.rect(25, 4, 27, 5, cd[6])
    cv.set(27, 4, rd[4])
    # Savory caramelized tare-sauce glaze smudges along middle of skewer!
    cv.set(18, 8, wd[2])
    cv.set(20, 7, dw[2])
    cv.set(22, 6, wd[3])

    # Bamboo Skewer 2 (crossing diagonally: tip at x=17, y=8 -> paddle handle at x=27..29, y=11..12)
    cv.line(17, 8, 27, 11, cd[5])
    cv.rect(27, 11, 29, 12, cd[6])
    cv.set(29, 12, rd[4])
    cv.set(21, 9, dw[2])
    cv.set(23, 10, wd[2])

    # -----------------------------------------------------------------------
    # Crisp 2-3px Colorful Fallen Paper Confetti & Ribbon Curls (紙吹雪)
    # Each piece has 2px colored paper face + 1px dark ground edge so it never looks like noise
    # -----------------------------------------------------------------------
    confetti_pieces = [
        (1, 3, pk[5], pk[3]),
        (10, 2, yl[5], yl[3]),
        (14, 4, tl[5], tl[3]),
        (20, 3, rd[4], rd[2]),
        (29, 6, pk[5], pk[3]),
        (2, 13, tl[5], tl[3]),
        (11, 13, yl[5], og[3]),
        (23, 13, bl[5], bl[3]),
    ]
    for cx, cy, c_hi, c_lo in confetti_pieces:
        cv.set(cx, cy, c_hi)
        cv.set(cx + 1, cy, c_lo)
        cv.set(cx + 1, cy + 1, ap[1])

    # One tiny curled festival paper streamer ribbon at top-center (x=15..17, y=6..7 -> let's place at x=22..24, y=2..4)
    cv.set(22, 3, og[5])
    cv.set(23, 2, yl[5])
    cv.set(24, 3, og[4])
    cv.set(23, 4, ap[1])

    cv.save("jp-j04-festival-confetti")


# ---------------------------------------------------------------------------
# 6. jp-j04-candy-apple-drop (32x16, 2x1, Class C)
# Cute miniature festival treat vignette: glossy crimson candy apple and
# colorful sprinkled chocolate banana resting on a paper napkin
# ---------------------------------------------------------------------------
def gen_candy_apple_drop() -> None:
    cv = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    rd = P["red"]
    mp = P["maple"]
    yl = P["yellow"]
    tl = P["teal"]
    og = P["orange"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    ap = P["asphalt"]

    # -----------------------------------------------------------------------
    # Underneath: Crisp Folded Festival Paper Napkin (x=4..26, y=8..14)
    # Compact 3/4 diamond-angled wax paper napkin so both treats pop above it!
    # -----------------------------------------------------------------------
    cv.rect(5, 14, 26, 14, ap[0])
    cv.vline(27, 9, 13, ap[0])

    # Main 3/4 paper napkin sheet (x=4..26, y=8..13) with soft coolwhite outline bevel
    cv.box(4, 8, 26, 13, cw[3], wh[6])
    cv.hline(5, 25, 8, wh[5])
    cv.hline(4, 26, 13, cw[2])  # crisp 1px front paper edge
    # Cute pink festival dot-lace trim along front napkin border
    for nx in range(6, 25, 3):
        cv.set(nx, 12, pk[4])
    # Contact shadows cast onto the white paper napkin by apple & banana
    cv.hline(6, 12, 12, cw[2])
    cv.hline(16, 24, 11, cw[2])

    # -----------------------------------------------------------------------
    # Left: Glossy Crimson Ringo-Ame Candy Apple (りんご飴, x=5..13, y=1..12)
    # -----------------------------------------------------------------------
    # Hardened translucent ruby-red spun-sugar puddle flange resting on napkin (x=5..12, y=10..11)
    cv.hline(5, 12, 11, mp[2])
    cv.hline(6, 11, 11, rd[3])
    cv.set(5, 11, rd[4])  # glossy sugar flange highlight

    # Plump round apple coated in mirror-glossy crimson candy glaze (x=5..12, y=4..10)
    # Deep maple-crimson outer contour so it pops sharply against the white napkin!
    cv.ellipse_fill(8.5, 7.4, 3.6, 3.3, mp[1])
    cv.ellipse_fill(8.3, 7.2, 3.0, 2.7, rd[2])
    cv.ellipse_fill(8.0, 6.8, 2.2, 2.0, rd[3])
    # Dimpled apple crown around the stick entry (x=8..9, y=4..5)
    cv.set(8, 4, mp[0])
    cv.set(9, 5, mp[1])
    # Unmistakable curved mirror-white & pink candy-glass window reflection!
    cv.set(7, 5, wh[6])
    cv.set(6, 6, wh[6])
    cv.set(6, 7, pk[5])
    cv.set(7, 8, rd[4])

    # Wooden bamboo skewer stick rising cleanly from apple crown (x=8..9, y=1..4)
    cv.vline(8, 1, 4, cr[6])
    cv.vline(9, 1, 4, cd[5])

    # -----------------------------------------------------------------------
    # Right: Colorful Sprinkled Chocolate Banana on a Stick (チョコバナナ, x=15..30, y=6..11)
    # -----------------------------------------------------------------------
    # Flat wooden stick protruding to the right (x=26..30, y=9..10)
    cv.hline(26, 30, 9, cd[6])
    cv.hline(26, 30, 10, wd[3])
    cv.hline(27, 30, 11, ap[0])

    # Gently curved plump 3/4 chocolate-coated banana body (x=15..25, y=6..10)
    cv.rect(16, 7, 25, 10, dw[1])
    cv.hline(17, 24, 6, dw[2])
    cv.rect(15, 8, 16, 9, dw[2])   # tapered banana tip on left
    # Warm glossy milk-chocolate highlight ridge along upper banana curve
    cv.hline(17, 23, 7, wd[3])
    cv.set(16, 8, wd[3])

    # Joyful multi-color sugar sprinkles & cute pink sugar blossom topper!
    cv.set(17, 7, pk[5])
    cv.set(19, 6, yl[5])
    cv.set(20, 8, tl[5])
    cv.set(22, 7, wh[6])
    cv.set(24, 8, og[5])
    cv.set(18, 9, yl[5])
    cv.set(21, 9, pk[5])
    cv.set(23, 9, tl[4])
    cv.set(21, 7, pk[5])

    cv.save("jp-j04-candy-apple-drop")


# ---------------------------------------------------------------------------
# 7. jp-j04-geta-pair-step (32x16, 2x1, Class C)
# Poetic summer evening micro-prop: neat pair of wooden Japanese geta
# sandals with crimson patterned straps resting cleanly
# ---------------------------------------------------------------------------
def gen_geta_pair_step() -> None:
    cv = Canvas(32, 16)
    cd = P["cedar"]
    fw = P["floorwood"]
    wd = P["wood"]
    dw = P["darkwood"]
    rd = P["red"]
    wh = P["white"]
    yl = P["yellow"]
    ap = P["asphalt"]

    def draw_geta(gx: int, gy: int) -> None:
        """
        Sculpts one 11x11 3/4 side-angled wooden geta sandal at (gx..gx+10, gy..gy+10):
        - Oriented horizontally-angled in 3/4 perspective so BOTH classic wooden
          teeth/cleats (二枚歯) underneath the paulownia deck AND the crimson
          patterned V-strap (赤い和柄の鼻緒) on top read unmistakably at 1x!
        """
        # Ground contact shadow underneath both wooden teeth (ha)
        cv.hline(gx + 1, gx + 10, gy + 9, ap[0])
        cv.hline(gx + 2, gx + 4, gy + 10, ap[0])
        cv.hline(gx + 7, gx + 9, gy + 10, ap[0])

        # Two distinct wooden cleats/teeth (二枚歯) under platform with open arch gap between them!
        # Left/Front wooden tooth (gx+2..gx+3, gy+7..gy+9)
        cv.rect(gx + 2, gy + 7, gx + 3, gy + 9, wd[3])
        cv.vline(gx + 3, gy + 7, gy + 9, dw[2])
        # Dark hollow gap under center arch (gx+4..gx+6, gy+7..gy+8)
        cv.hline(gx + 4, gx + 6, gy + 7, dw[1])
        # Right/Rear wooden tooth (gx+7..gx+8, gy+7..gy+9)
        cv.rect(gx + 7, gy + 7, gx + 8, gy + 9, wd[3])
        cv.vline(gx + 8, gy + 7, gy + 9, dw[2])

        # Rounded rectangular 3/4 kiri-wood top deck (gx..gx+10, gy..gy+7)
        cv.rect(gx + 1, gy, gx + 9, gy + 6, wd[2])
        cv.rect(gx, gy + 1, gx + 10, gy + 5, wd[2])
        cv.rect(gx + 1, gy + 1, gx + 9, gy + 5, cd[5])  # 5px tall warm paulownia wood top face
        # Horizontal paulownia wood grain & bright 1px front bevel
        cv.hline(gx + 2, gx + 8, gy + 1, cd[6])
        cv.hline(gx + 1, gx + 9, gy + 3, fw[4])
        cv.hline(gx + 1, gx + 9, gy + 5, cd[6])         # 1px crisp front deck bevel!
        cv.hline(gx + 1, gx + 9, gy + 6, wd[3])         # 1px platform side thickness

        # Crimson Patterned Hanao V-Straps (赤い和柄の鼻緒, toe facing left!)
        # Front center maetsubo toe knot at (gx+2, gy+3)
        cv.set(gx + 2, gy + 3, yl[5])
        cv.set(gx + 3, gy + 3, rd[4])
        # Upper crimson strap arching back-right from (gx+3, gy+2) to (gx+7, gy+1)
        cv.line(gx + 3, gy + 2, gx + 7, gy + 1, rd[3])
        cv.set(gx + 5, gy + 1, wh[6])  # white komon pattern dot
        cv.set(gx + 6, gy + 2, rd[4])
        # Lower/front crimson strap arching forward-right from (gx+3, gy+4) to (gx+7, gy+5)
        cv.line(gx + 3, gy + 4, gx + 7, gy + 5, rd[4])
        cv.set(gx + 5, gy + 5, wh[6])  # white komon pattern dot
        cv.set(gx + 6, gy + 4, yl[5])  # gold blossom dot
        cv.set(gx + 7, gy + 5, rd[2])

    # Neat pair side-by-side in 3/4 offset: upper-left sandal at (3, 2), lower-right sandal at (17, 3)
    draw_geta(3, 2)
    draw_geta(17, 3)

    cv.save("jp-j04-geta-pair-step")


# ---------------------------------------------------------------------------
# 8. jp-j04-folding-lantern-sm (32x16, 2x1, Class C)
# Two compact hand-held Japanese festival chochin paper lanterns on curved
# wire handles glowing soft warm yellow
# ---------------------------------------------------------------------------
def gen_folding_lantern_sm() -> None:
    cv = Canvas(32, 16)
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    cr = P["cream"]
    wh = P["white"]
    kr = P["kuro"]
    st = P["steel"]
    cd = P["cedar"]
    wd = P["wood"]
    ap = P["asphalt"]

    # Ground contact shadows + warm subtle lantern-light rim on ground
    cv.ellipse_fill(8.5, 13.6, 4.8, 1.6, ap[0])
    cv.ellipse_fill(22.5, 13.6, 4.6, 1.6, ap[0])

    # -----------------------------------------------------------------------
    # Left: Compact Ovoid Warm-Yellow & Vermilion Hand-Held Chochin (x=1..13, y=1..14)
    # -----------------------------------------------------------------------
    # Slender bamboo hand-stick resting diagonally on left + curved steel wire hook (y=1..7)
    cv.line(1, 6, 6, 1, cd[5])
    cv.set(1, 7, wd[2])
    cv.set(2, 6, cd[6])
    # Curved wire bail connecting stick tip (6, 1) to lantern top ring (8, 4)
    cv.hline(6, 8, 1, st[6])
    cv.set(9, 2, st[5])
    cv.set(8, 3, st[4])

    # Plump pleated chochin paper body (x=4..12, y=4..13)
    cv.ellipse_fill(8.0, 9.0, 4.4, 4.2, og[3])
    cv.ellipse_fill(8.0, 9.0, 3.8, 3.6, yl[4])
    # Festive vermilion-red top & bottom shoulder bands (夏祭り提灯)
    cv.hline(5, 11, 6, rd[4])
    cv.hline(5, 11, 12, rd[3])
    # Radiant soft warm-yellow & cream-white glowing candle core + accordion pleat ribs
    cv.rect(6, 7, 10, 11, yl[5])
    cv.rect(7, 8, 9, 10, cr[6])
    cv.set(8, 9, wh[6])  # brightest warm center glow
    # Delicate horizontal pleat shading & red Matsuri crest mark
    cv.hline(5, 11, 9, og[4])
    cv.rect(7, 8, 9, 10, yl[5])
    cv.set(8, 8, wh[6])
    cv.set(6, 8, rd[4])  # tiny painted red mon/kanji stroke on left cheek
    cv.set(6, 10, rd[3])

    # 3/4 Elliptical Black Lacquered Top & Bottom Collars (火袋の枠, y=4..5 & y=13)
    cv.hline(6, 10, 4, kr[2])
    cv.hline(5, 11, 5, kr[0])
    cv.hline(7, 9, 4, yl[5])   # warm inner glow visible through top opening!
    cv.hline(6, 10, 13, kr[0])

    # -----------------------------------------------------------------------
    # Right: Compact Cylindrical Collapsible Odawara Chochin (小田原提灯, x=18..30, y=2..14)
    # -----------------------------------------------------------------------
    # Curved wire handle arching over top to bamboo carrying rod resting on right (x=21..30)
    cv.hline(21, 25, 2, st[6])
    cv.set(20, 3, st[5])
    cv.set(22, 4, st[4])
    cv.line(25, 2, 30, 9, cd[5])
    cv.line(26, 4, 30, 10, wd[3])

    # Cylindrical accordion-folded warm yellow-gold lantern body (x=18..26, y=5..13)
    cv.rect(19, 6, 25, 12, yl[4])
    cv.vline(18, 7, 11, og[3])
    cv.vline(26, 7, 11, og[2])
    # Accordion horizontal fold ribs & warm glowing core
    for py in (7, 9, 11):
        cv.hline(19, 25, py, yl[5])
    for py in (8, 10):
        cv.hline(19, 25, py, og[4])
    cv.rect(21, 8, 23, 10, cr[6])
    cv.set(22, 9, wh[6])
    # Cute pink sakura/hanabi emblem painted on front
    cv.set(20, 9, pk[4])
    cv.set(24, 9, pk[4])

    # 3/4 Elliptical Black Lacquered Top & Bottom Rings (y=5..6 & y=13)
    cv.hline(20, 24, 5, kr[2])
    cv.hline(19, 25, 6, kr[0])
    cv.hline(21, 23, 5, yl[5])  # glowing top aperture
    cv.hline(19, 25, 13, kr[0])

    cv.save("jp-j04-folding-lantern-sm")


# ---------------------------------------------------------------------------
# 9. jp-j04-mosquito-coil-can (32x16, 2x1, Class C)
# Authentic Japanese summer stall floor detail: green spiral mosquito coil
# smoking in a round tin holder beside a round paper fan
# ---------------------------------------------------------------------------
def gen_mosquito_coil_can() -> None:
    cv = Canvas(32, 16)
    st = P["steel"]
    rd = P["red"]
    ib = P["ibushi"]
    fl = P["foliage"]
    md = P["midori"]
    og = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    cd = P["cedar"]
    wd = P["wood"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadows
    cv.ellipse_fill(9.5, 13.4, 6.0, 1.8, ap[0])
    cv.ellipse_fill(23.5, 10.2, 5.2, 3.4, ap[0])
    cv.line(27, 12, 30, 14, ap[0])

    # -----------------------------------------------------------------------
    # Left: Round Stamped-Tin Katori-Senko Holder & Smoking Green Coil (x=3..15, y=1..14)
    # -----------------------------------------------------------------------
    # Arched thin steel carrying bail wire resting behind upper rim (x=5..13, y=5)
    cv.hline(6, 12, 5, st[5])
    cv.set(5, 6, st[4])
    cv.set(13, 6, st[4])

    # 3/4 Cylindrical stamped-tin holder wall (y=10..13) with red enamel band & vent punches
    cv.ellipse_fill(9.0, 11.2, 6.0, 2.5, rd[2])
    cv.hline(4, 14, 12, rd[3])
    cv.hline(5, 13, 13, st[2])
    # Tiny dark vent holes punched along the front tin side
    for vx in (5, 8, 11, 13):
        cv.set(vx, 12, kr[1])

    # 5px-deep 3/4 Elliptical Tin Top Rim & Heat-Proof Ash Mat Bed (x=3..15, y=6..11)
    cv.ellipse_fill(9.0, 8.8, 6.0, 2.7, st[5])
    cv.ellipse_fill(9.0, 8.6, 5.6, 2.4, rd[4])   # classic retro red-rimmed tin edge
    cv.hline(6, 12, 6, st[6])                     # bright metallic rim highlight
    cv.ellipse_fill(9.0, 8.9, 4.9, 2.1, kr[1])   # deep recessed dark ash-wool bed for spiral contrast!

    # Authentic Green Spiral Mosquito Coil (緑の渦巻き蚊取り線香) with crisp dark gap between rings!
    # Outer green spiral loop (x=5..13, y=7..10)
    cv.hline(6, 12, 7, fl[5])
    cv.hline(6, 11, 10, fl[4])
    cv.vline(5, 8, 9, fl[5])
    cv.vline(13, 8, 9, fl[3])
    # Dark recessed gap at y=8..9 around inner core (x=6..12 left dark except inner coil!)
    cv.hline(8, 10, 8, md[5])    # inner green spiral turn
    cv.set(7, 9, fl[4])          # spiral bridge connecting inner turn to outer loop
    cv.set(9, 9, yl[5])          # brass center stand pin

    # Glowing red-orange burning coil tip at (x=12, y=10) + delicate curling smoke wisp!
    cv.set(12, 10, yl[5])
    cv.set(13, 10, og[4])
    # Crisp 1px binary-alpha pixel smoke curl drifting gently upward (x=11..13, y=1..6)
    cv.set(12, 6, cw[4])
    cv.set(13, 5, cw[5])
    cv.set(12, 4, wh[6])
    cv.set(11, 3, cw[5])
    cv.set(12, 2, cw[4])
    cv.set(13, 1, cw[3])

    # -----------------------------------------------------------------------
    # Right: Classic Round Summer Paper Fan (朝顔模様の丸団扇, x=18..30, y=5..13)
    # -----------------------------------------------------------------------
    # 1px 3/4 lower fan rim thickness & smooth rounded contour
    cv.ellipse_fill(23.0, 9.3, 5.1, 3.3, cw[2])
    # Crisp white paper round paddle face (x=18..28, y=5..11)
    cv.ellipse_fill(23.0, 8.5, 4.9, 3.1, wh[6])
    cv.hline(20, 26, 6, wh[6])
    cv.hline(19, 27, 7, wh[6])

    # Refreshing Japanese summer morning-glory (朝顔) & indigo wave painting on fan
    cv.hline(19, 25, 10, bl[4])
    cv.hline(20, 26, 9, tl[4])
    cv.set(21, 7, pk[4])   # pink morning-glory blossom
    cv.set(22, 7, wh[6])   # white blossom center
    cv.set(21, 8, pk[3])
    cv.set(24, 7, bl[4])   # second blue morning-glory blossom
    cv.set(23, 8, fl[4])   # green leaf accent

    # Slender bamboo fan spine & handle extending bottom-right (x=26..30, y=10..13)
    cv.rect(25, 9, 26, 10, cd[5])
    cv.line(26, 10, 30, 12, cd[6])
    cv.line(26, 11, 30, 13, wd[3])

    cv.save("jp-j04-mosquito-coil-can")


# ---------------------------------------------------------------------------
# 10. jp-j04-festival-cat-snack (32x16, 2x1, Class C)
# Charming Japanese festival alley vignette: curious tabby street cat sitting
# eagerly beside a fallen paper tray under lantern light
# ---------------------------------------------------------------------------
def gen_festival_cat_snack() -> None:
    cv = Canvas(32, 16)
    og = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    rd = P["red"]
    wd = P["wood"]
    dw = P["darkwood"]
    cd = P["cedar"]
    fl = P["foliage"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadows + soft warm golden lantern light pool on alley stones
    cv.ellipse_fill(8.5, 13.5, 5.2, 1.7, ap[0])
    cv.ellipse_fill(16.0, 13.4, 2.2, 1.2, ap[0])
    cv.ellipse_fill(23.5, 12.8, 5.8, 2.2, ap[0])

    # -----------------------------------------------------------------------
    # Left: Curious Ginger-Tabby Street Cat (茶トラの野良猫) sitting eagerly in 3/4 view
    # Facing right toward the spilled festival snack! (x=2..14, y=1..14)
    # -----------------------------------------------------------------------
    # Lively curled striped tail wrapping behind/left of haunches (x=2..5, y=8..13)
    cv.set(2, 9, cr[6])    # cute cream-white tail tip!
    cv.set(2, 10, og[4])
    cv.set(3, 11, og[2])   # tabby tail ring
    cv.set(3, 12, og[4])
    cv.hline(4, 5, 12, og[3])

    # Seated plump cat torso & haunches (x=5..12, y=7..13)
    cv.rect(5, 8, 11, 13, og[3])
    cv.rect(6, 7, 11, 12, og[4])
    # Darker ginger-brown tabby tiger stripes along back & haunch (x=5..7)
    cv.hline(5, 7, 8, og[2])
    cv.hline(5, 7, 10, wd[3])
    cv.hline(5, 6, 12, og[2])
    # Warm golden lantern-light rim highlight kissing upper back
    cv.hline(7, 9, 7, og[5])
    # Snowy white chest bib & neat seated front paws (x=9..12, y=9..13)
    cv.rect(10, 9, 12, 12, wh[6])
    cv.hline(9, 12, 13, wh[6])
    cv.set(10, 13, cw[3])  # paw separation line

    # Tiny red collar / neck ribbon with golden bell (x=8..12, y=8)
    cv.hline(8, 11, 8, rd[4])
    cv.set(12, 8, yl[5])   # gleaming tiny brass bell under chin!

    # Expressive 3/4 Cat Head tilted eagerly toward the snack (x=7..13, y=1..7)
    # Perky pointed ears: left/rear ear (x=7..8, y=1..2) & right/front ear (x=11..12, y=1..2)
    cv.set(7, 1, og[3])
    cv.set(8, 1, yl[5])    # warm lantern rim light on ear tip!
    cv.set(7, 2, og[4])
    cv.set(8, 2, pk[4])    # pink inner ear
    cv.set(11, 1, yl[5])   # warm lantern rim light on front ear tip!
    cv.set(12, 1, og[3])
    cv.set(11, 2, pk[4])   # pink inner ear
    cv.set(12, 2, og[4])

    # Cute rounded 3/4 feline head & cheeks (x=7..13, y=3..7)
    cv.rect(7, 3, 12, 7, og[4])
    cv.hline(8, 11, 3, og[5])   # lantern-lit crown of head
    cv.set(9, 3, og[2])         # tabby forehead M-stripe
    cv.set(7, 4, og[2])
    cv.vline(13, 4, 6, og[4])   # rounded right cheek contour

    # Snowy white muzzle & cute pink nose facing right (x=10..13, y=6..7)
    cv.rect(10, 6, 13, 7, wh[6])
    cv.set(13, 6, pk[4])        # tiny pink nose tip!
    # Gleaming curious dark eyes looking eagerly down-right at the rolled-out snack!
    cv.set(10, 5, kr[0])
    cv.set(10, 4, wh[6])        # bright lantern catchlight
    cv.set(12, 5, kr[0])

    # -----------------------------------------------------------------------
    # Center: One Plump Golden Sauced Takoyaki Rolled Out Right Before Cat's Paws!
    # (x=15..17, y=11..13) — instant 1x storytelling bridge!
    # -----------------------------------------------------------------------
    cv.rect(15, 11, 17, 13, og[4])
    cv.hline(15, 17, 11, dw[2])  # glossy savory brown sauce top
    cv.set(16, 11, cr[6])        # tiny mayo dot under lantern light
    cv.set(15, 12, yl[5])        # warm golden batter highlight

    # -----------------------------------------------------------------------
    # Right: Tipped/Fallen Crimped Paper Festival Tray under Lantern Light (x=18..29, y=6..13)
    # Tilted slightly toward the alley cat, holding remaining festival snacks & skewer
    # -----------------------------------------------------------------------
    # Pleated white-and-red paper tray laid in 3/4 perspective (x=18..29, y=6..13)
    cv.rect(19, 6, 28, 12, wh[5])
    cv.hline(20, 28, 6, yl[5])   # warm golden lantern light catching upper paper rim!
    cv.hline(19, 28, 7, wh[6])
    # Red festival wave/stripe trim along paper tray walls
    cv.hline(19, 28, 12, rd[4])
    cv.hline(18, 27, 13, cw[3])  # 1px tray base lip
    cv.vline(29, 7, 11, cw[3])
    cv.vline(18, 8, 12, cw[4])   # tilted-down left lip where snack rolled out!
    # Tray interior recessed shadow & sauce smudge
    cv.rect(20, 8, 27, 11, cw[3])
    cv.set(19, 10, dw[3])        # sauce trail leading toward the rolled-out ball!

    # Two remaining golden takoyaki / grilled snack balls + bamboo pick inside tray
    for bx, by in ((21, 8), (24, 9)):
        cv.rect(bx, by, bx + 2, by + 2, og[4])
        cv.hline(bx, bx + 2, by, dw[2])
        cv.set(bx + 1, by, yl[5])    # warm lantern highlight on glazed sauce/mayo
        cv.set(bx + 2, by + 1, fl[4])  # green aonori speck
    # Tiny bamboo toothpick lying diagonally across right side of tray (x=25..29, y=7..9)
    cv.line(26, 9, 29, 7, cd[6])

    cv.save("jp-j04-festival-cat-snack")


# ---------------------------------------------------------------------------
# 4x QA Contact Sheet Builder
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 240
    cell_h = 196
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J04 (j04_matsuri_yatai) / Final Batch j04_b10 - Matsuri Street Storytelling Micro-Props 10x 4x QA Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 18 + (108 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 62, 76, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 96, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 96, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 146, 164, 255))

        # 1x corner thumbnail in bottom-right of card
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - max(sprite.height, 24) - 12 + (max(sprite.height, 24) - sprite.height) // 2
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 114, 128, 255))

        short_label = name.replace("jp-j04-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_dropped_mask_fan()
    gen_goldfish_bag_set()
    gen_takoyaki_drinks()
    gen_sparkler_ash_spot()
    gen_festival_confetti()
    gen_candy_apple_drop()
    gen_geta_pair_step()
    gen_folding_lantern_sm()
    gen_mosquito_coil_can()
    gen_festival_cat_snack()
    build_preview_4x()
    print(f"Generated {len(ITEMS)} sprites in {PIECES_DIR} and 4x QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
