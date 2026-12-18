#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000
Batch c07_b03: 계산대·POS·무인키오스크·카트 10종 (Retail Checkout, POS, Kiosk & Carts)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Perspective: Strict 3/4 top-down orthographic (Form-Class A / B / C physical depth)
Alpha: Binary (0 or 255 only), zero #000000 pixels.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAW_PAL = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
P: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in RAW_PAL.items()
}
ALLOWED_RGB = {c[:3] for cols in P.values() for c in cols}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never be in allowed set"


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c is None:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                assert c[:3] in ALLOWED_RGB and c[3] == 255, f"Illegal color {c}"
                self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int] | None) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ground_shadow(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None = None) -> None:
        sc = c or P["pavement"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.get(x, y)[3] == 0:
                    self.set(x, y, sc)


# ---------------------------------------------------------------------------
# 1. mo2k-c07-cvs-checkout-cnt (4x2 = 64x32, Class B)
#    Clean convenience-store checkout counter with slim dual POS monitor,
#    barcode scanner, plastic bags, and glowing counter mat
# ---------------------------------------------------------------------------
def build_cvs_checkout_cnt() -> Image.Image:
    cv = Canvas(64, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    gr = P["green"]
    og = P["orange"]
    bl = P["blue"]
    gl = P["glass"]
    tl = P["teal"]
    rd = P["red"]
    yl = P["yellow"]
    cd = P["cedar"]

    # Ground contact shadow (bottom + right)
    cv.hline(3, 62, 30, P["pavement"][0])
    cv.vline(62, 13, 29, P["pavement"][0])
    cv.set(61, 30, P["pavement"][0])

    # Main solid counter block: x=2..61, y=11..29 (strictly vertical outer walls!)
    # 3/4 Top Deck: y=11..17 (7px deep horizontal slab)
    cv.rect(2, 11, 61, 17, wh[5])
    cv.hline(3, 60, 12, wh[6])  # warm top-left lit plane
    cv.hline(3, 45, 13, wh[6])
    cv.hline(3, 60, 16, cw[4])  # subtle depth falloff toward lip
    cv.hline(3, 60, 17, wh[6])  # crisp 1px front lip highlight!
    # Colored outer top border
    cv.hline(2, 61, 11, st[2])
    cv.vline(2, 11, 29, st[1])
    cv.vline(61, 11, 29, ku[1])
    cv.set(2, 11, None)
    cv.set(61, 11, None)

    # Eave shadow directly under front counter lip (y=18)
    cv.hline(3, 60, 18, cw[1])
    cv.hline(3, 60, 19, cw[3])

    # Front Cabinet Fascia (y=19..29)
    cv.rect(3, 19, 60, 27, wh[4])
    # Left & right vertical cabinet trim + panel seams
    for sx in (21, 43):
        cv.vline(sx, 19, 27, cw[2])
        cv.vline(sx + 1, 20, 27, wh[5])
    cv.vline(3, 19, 27, wh[5])
    cv.vline(60, 19, 27, cw[2])

    # Classic Konbini tri-color horizontal brand ribbon across front fascia (y=20..22)
    cv.hline(4, 60, 20, og[3])
    cv.hline(4, 38, 20, og[4])
    cv.hline(4, 60, 21, wh[6])
    cv.hline(4, 60, 22, gr[3])
    cv.hline(4, 38, 22, gr[4])

    # Left front panel detail: impulse candy/hot-pack display niche (x=5..19, y=24..27)
    cv.rect(5, 24, 19, 27, ku[2])
    cv.hline(5, 19, 23, cw[2])
    # Tiny colorful gum/mint packs inside recessed front shelf
    cv.rect(6, 24, 8, 26, rd[4])
    cv.rect(10, 24, 12, 26, yl[4])
    cv.rect(14, 24, 16, 26, bl[4])
    cv.rect(17, 25, 18, 26, gr[4])
    cv.hline(6, 18, 27, st[4])  # shelf rail

    # Center front panel: clean konbini 24H emblem plaque (x=27..37, y=24..26)
    cv.rect(28, 24, 36, 26, gr[2])
    cv.rect(29, 24, 31, 25, og[4])
    cv.hline(33, 35, 25, wh[6])

    # Right front panel: trash / receipt bin flap & bag hook detail (x=46..58, y=24..27)
    cv.rect(47, 24, 57, 26, cw[3])
    cv.hline(48, 56, 24, cw[1])
    cv.hline(50, 54, 25, st[2])

    # Recessed dark kickplate along base (y=28..29)
    cv.hline(2, 61, 28, ku[2])
    cv.hline(2, 61, 29, ku[1])
    cv.hline(4, 25, 28, ku[3])

    # --- Countertop Items & Class B Slim Upper Components ---

    # 1) Left: Glowing NFC/Pay counter mat (x=6..18, y=12..16)
    cv.rect(6, 12, 18, 16, bl[2])
    cv.rect(7, 13, 17, 15, gl[5])
    cv.hline(7, 15, 13, gl[6])  # bright glowing top edge
    # Pay card / coin tray details on glowing mat
    cv.rect(8, 14, 11, 15, tl[4])
    cv.set(9, 14, wh[6])
    cv.rect(13, 13, 16, 15, bl[4])
    cv.hline(14, 15, 14, yl[4])  # contactless wave icon

    # Small warm wood/acrylic tobacco/promo card stand on far left corner (x=3..5, y=8..13)
    cv.rect(3, 8, 5, 13, cd[2])
    cv.rect(4, 9, 5, 12, yl[4])
    cv.set(4, 9, rd[3])

    # 2) Barcode scanner on stand (x=20..24, y=7..15)
    cv.rect(21, 13, 24, 15, ku[2])  # weighted base on deck
    cv.hline(21, 23, 13, st[4])
    cv.vline(22, 9, 12, st[4])      # chrome gooseneck stem
    cv.vline(23, 10, 12, ku[2])
    cv.rect(19, 7, 23, 9, ku[3])    # sleek dual-tone scanner head facing left/down
    cv.hline(19, 22, 7, cw[5])      # bright white/silver top cap so it pops on dark bg!
    cv.set(19, 8, rd[4])            # red laser emitter window
    cv.set(18, 10, rd[4])           # laser beam glint
    cv.set(18, 12, rd[3])           # laser dot on counter

    # 3) Class B Slim Dual POS Monitor (x=26..44, y=2..15)
    #    Strictly 1-2px slim flat-panel monitors, NEVER a chunky 5px CRT block!
    # Mounting pedestal on counter top
    cv.rect(32, 13, 38, 15, st[2])
    cv.hline(33, 37, 13, st[5])
    cv.rect(34, 10, 36, 13, st[4])

    # Clerk-facing rear flat monitor (slightly higher/left: x=26..36, y=2..10)
    # Silver-charcoal metallic back housing so silhouette reads crisply on dark & light floors
    cv.rect(26, 2, 36, 10, ku[1])
    cv.hline(26, 36, 2, st[5])      # 1px slim silver top bezel edge!
    cv.rect(27, 3, 35, 9, st[3])    # sleek brushed-metal rear housing
    cv.hline(27, 35, 3, st[4])
    cv.vline(27, 3, 9, st[4])
    cv.rect(29, 5, 33, 8, ku[2])    # VESA mount hub

    # Customer-facing front slim POS display (x=33..44, y=4..12)
    cv.hline(33, 44, 4, st[5])      # 1px slim silver top rim
    cv.rect(33, 5, 44, 12, ku[1])   # 1px dark bezel
    cv.rect(34, 6, 43, 11, gl[6])   # bright customer LCD screen
    cv.hline(34, 43, 6, bl[3])      # blue POS header bar
    cv.hline(35, 39, 8, gl[4])      # item line 1
    cv.hline(35, 38, 9, gl[4])      # item line 2
    cv.rect(40, 8, 42, 10, ku[2])   # QR payment square
    cv.set(41, 9, wh[6])
    cv.hline(35, 39, 10, gr[4])     # total price green highlight

    # Compact thermal receipt printer beside POS (x=45..50, y=9..15)
    cv.rect(45, 10, 50, 15, ku[1])
    cv.rect(46, 10, 49, 12, ku[3])  # 3px small top surface
    cv.hline(46, 49, 10, ku[4])
    cv.rect(46, 8, 48, 10, wh[6])  # crisp white paper receipt sticking up!
    cv.set(47, 9, cw[3])
    cv.set(49, 13, gr[4])  # green ready LED

    # 4) Right: Plastic shopping bags on chrome wire stand (x=52..59, y=5..15)
    cv.hline(52, 59, 15, st[2])  # stand base wire
    cv.vline(52, 6, 15, st[3])
    cv.vline(59, 6, 15, st[2])
    cv.hline(52, 59, 6, st[5])  # top hanging bar
    # Crisp white T-shirt plastic bags hanging neatly
    cv.rect(53, 7, 58, 14, wh[5])
    cv.vline(53, 7, 14, wh[6])
    cv.vline(58, 8, 14, cw[3])
    cv.set(55, 7, cw[2])  # T-shirt bag handle notch!
    cv.set(56, 7, cw[2])
    cv.set(55, 8, cw[3])
    cv.set(56, 8, cw[3])
    # Tiny green eco leaf / logo print on bag
    cv.hline(55, 56, 11, gr[4])
    cv.set(55, 10, og[4])

    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c07-mart-checkout-belt (4x2 = 64x32, Class B)
#    Supermarket checkout lane with black rubber conveyor belt, groceries,
#    slim POS touchscreen, and stainless bagging bay
# ---------------------------------------------------------------------------
def build_mart_checkout_belt() -> Image.Image:
    cv = Canvas(64, 32)
    st = P["steel"]
    ku = P["kuro"]
    ap = P["asphalt"]
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]
    gl = P["glass"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    gr = P["green"]
    fo = P["foliage"]
    cd = P["cedar"]

    # Ground shadow
    cv.hline(3, 62, 30, P["pavement"][0])
    cv.vline(62, 13, 29, P["pavement"][0])

    # Outer main checkout lane body: x=2..61, y=11..29 (strictly rectangular 3/4 box)
    cv.rect(2, 11, 61, 29, st[1])
    cv.set(2, 11, None)
    cv.set(61, 11, None)

    # --- 3/4 Top Deck (y=11..18, 8px deep!) ---
    # Brushed stainless steel outer rails
    cv.hline(3, 60, 11, st[5])
    cv.hline(3, 60, 18, st[6])  # bright 1px front stainless edge
    cv.vline(2, 12, 28, ku[1])
    cv.vline(3, 12, 18, st[5])

    # Zone A: Black rubber conveyor belt (x=4..33, y=12..17)
    cv.rect(4, 12, 33, 17, ap[1])
    cv.hline(4, 33, 12, ap[0])  # inner shadow under back steel rail
    cv.hline(4, 33, 13, ap[2])  # rubber belt sheen
    # Subtle conveyor belt seam ticks + nose roller
    for bx in (8, 15, 22, 29):
        cv.vline(bx, 13, 16, ap[2])
    cv.vline(4, 12, 17, ap[3])  # left belt roller highlight
    cv.vline(33, 12, 17, yl[3])  # yellow optical belt stop strip
    cv.set(33, 12, ku[1])
    cv.set(33, 17, ku[1])

    # Groceries riding on conveyor belt!
    # 1) Yellow "NEXT CUSTOMER" divider bar (x=6, y=12..17)
    cv.vline(6, 12, 16, yl[4])
    cv.set(6, 17, yl[2])

    # 2) Red apples & orange cluster (x=9..13, y=13..16)
    cv.rect(9, 13, 11, 15, rd[3])
    cv.set(9, 13, rd[5])
    cv.set(11, 15, rd[1])
    cv.rect(11, 14, 13, 16, og[4])
    cv.set(11, 14, og[5])

    # 3) Blue & white gable-top milk carton (x=15..18, y=9..15)
    cv.rect(15, 10, 18, 15, wh[5])
    cv.hline(15, 18, 9, wh[6])  # gable ridge
    cv.rect(15, 12, 18, 14, bl[3])
    cv.vline(15, 10, 15, wh[6])
    cv.vline(18, 10, 15, bl[1])
    cv.hline(15, 18, 16, ap[0])  # contact shadow on belt

    # 4) Fresh green broccoli / lettuce bundle (x=20..24, y=12..16)
    cv.rect(20, 12, 23, 15, fo[3])
    cv.set(20, 12, fo[5])
    cv.set(21, 12, fo[6])
    cv.set(22, 13, fo[5])
    cv.rect(23, 14, 24, 15, fo[6])  # pale broccoli stem

    # 5) Red & yellow cereal box standing upright (x=26..30, y=8..15)
    cv.rect(26, 8, 30, 15, rd[2])
    cv.rect(26, 8, 29, 10, yl[4])  # 3/4 top flap of cereal box!
    cv.hline(26, 29, 8, yl[5])
    cv.rect(26, 11, 29, 15, rd[3])
    cv.rect(27, 12, 28, 13, yl[4])  # cereal bowl graphic
    cv.vline(30, 9, 15, rd[0])

    # Zone B: Stainless scanner bed (x=34..45, y=12..17)
    cv.rect(34, 12, 45, 17, st[4])
    cv.rect(36, 13, 43, 16, st[2])  # scanner bezel
    cv.rect(37, 13, 42, 15, gl[4])  # bi-optic scanner glass window
    cv.hline(38, 41, 14, gl[6])
    cv.set(39, 15, rd[4])  # red laser scan glint

    # Zone C: Recessed stainless steel bagging bay (x=46..60, y=12..17)
    cv.vline(46, 12, 17, st[2])  # drop step wall
    cv.rect(47, 12, 59, 17, st[3])
    cv.hline(47, 59, 12, st[2])  # inner back shadow of recessed bin
    cv.hline(47, 58, 16, st[4])
    cv.hline(47, 58, 17, st[5])
    cv.vline(60, 12, 18, st[4])
    # Packed brown kraft grocery bag sitting in bagging bay (x=51..57, y=7..16)
    cv.rect(51, 9, 57, 16, cd[3])
    cv.rect(51, 9, 55, 16, cd[4])
    cv.vline(51, 9, 16, cd[5])
    cv.hline(52, 56, 9, cd[1])  # open bag mouth
    # Baguette & greens peeking out of packed bag!
    cv.rect(52, 6, 54, 9, og[4])
    cv.set(52, 6, og[5])
    cv.rect(55, 7, 57, 9, gr[4])
    cv.set(55, 7, fo[6])

    # --- Class B Slim Upper POS Touchscreen & Card Reader (x=34..47, y=2..12) ---
    # Slim monitor pole
    cv.rect(38, 10, 40, 12, st[2])
    # Slim flat touchscreen facing clerk/side-angled (1px slim top edge, NO chunky 5px roof!)
    cv.hline(34, 43, 2, st[5])  # 1px metallic slim top rim
    cv.rect(34, 3, 43, 10, ku[1])  # 1px dark screen bezel
    cv.rect(35, 4, 42, 9, gl[6])  # bright POS LCD
    cv.hline(35, 42, 4, bl[3])  # top UI bar
    cv.hline(36, 39, 6, gl[3])
    cv.hline(36, 39, 7, gl[3])
    cv.rect(40, 6, 41, 8, gr[4])  # green total button
    # Angled customer credit-card PIN pad on swivel arm (x=44..48, y=7..11)
    cv.rect(44, 7, 48, 11, ku[2])
    cv.rect(45, 8, 47, 9, gl[5])
    cv.set(45, 10, gr[4])
    cv.set(47, 10, rd[4])
    # White receipt printer on left of POS (x=31..33, y=8..11)
    cv.rect(31, 9, 33, 11, ku[2])
    cv.rect(31, 7, 32, 8, wh[6])  # paper slip

    # --- Front Cabinet Fascia (y=19..29) ---
    cv.hline(3, 60, 19, st[2])  # eave shadow under stainless lip
    cv.rect(3, 20, 60, 27, cw[4])
    cv.hline(3, 60, 20, bl[3])  # royal blue mart accent trim
    cv.hline(3, 45, 21, bl[4])
    cv.hline(46, 60, 21, bl[2])

    # Bold illuminated lane number badge "2" / "02" on left front (x=5..13, y=21..26)
    cv.rect(5, 21, 13, 26, bl[1])
    cv.rect(6, 22, 12, 25, bl[3])
    # Crisp pixel "2" in bright yellow/white
    cv.hline(8, 10, 22, wh[6])
    cv.set(10, 23, wh[6])
    cv.hline(8, 10, 24, wh[6])
    cv.set(8, 25, wh[6])
    cv.hline(8, 10, 25, wh[6])

    # Vertical stainless panel dividers & rubber cart bumper rail
    for sx in (34, 46):
        cv.vline(sx, 20, 27, cw[2])
        cv.vline(sx + 1, 22, 27, cw[5])
    # Cart-bumper guard rail across mid-lower front (y=26..27)
    cv.hline(15, 59, 26, st[5])
    cv.hline(15, 59, 27, ku[2])
    # Dark recessed kickplate (y=28..29)
    cv.hline(2, 61, 28, ku[2])
    cv.hline(2, 61, 29, ku[1])

    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c07-self-checkout-ksk (2x3 = 32x48, Class B)
#    Modern blue-and-white self-checkout kiosk with slim scanner screen,
#    weighing bag area, and glowing green lane beacon
# ---------------------------------------------------------------------------
def build_self_checkout_ksk() -> Image.Image:
    cv = Canvas(32, 48)
    bl = P["blue"]
    nv = P["navy"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    gl = P["glass"]
    gr = P["green"]
    tl = P["teal"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]

    # Ground contact shadow
    cv.hline(3, 30, 46, P["pavement"][0])
    cv.vline(30, 30, 45, P["pavement"][0])

    # 1) Glowing Green Lane Beacon Pole (x=7..11, y=1..14)
    cv.vline(8, 6, 14, st[5])
    cv.vline(9, 6, 14, st[3])
    # Glowing green status lantern on top (x=7..10, y=1..5)
    cv.rect(7, 1, 10, 5, gr[3])
    cv.hline(8, 9, 1, gr[5])  # rounded top cap
    cv.rect(8, 2, 9, 4, gr[5])
    cv.set(8, 2, wh[6])  # bright LED core highlight
    cv.hline(7, 10, 5, st[2])  # collar
    # Small blue lane flag "1" attached to pole (x=10..14, y=7..10)
    cv.rect(10, 7, 14, 10, bl[3])
    cv.frame(10, 7, 14, 10, bl[1])
    cv.vline(12, 8, 9, wh[6])

    # 2) Upper Slim Scanner Touchscreen Head (x=3..18, y=12..24, Class B!)
    #    1-2px slim blue/silver top cap — NO chunky 5px CRT roof!
    cv.hline(4, 17, 12, bl[4])  # 1px slim rounded top rim
    cv.hline(3, 18, 13, bl[3])  # 1px front bevel of slim screen housing
    cv.rect(3, 14, 18, 24, bl[1])
    cv.vline(3, 14, 24, bl[3])
    cv.vline(18, 14, 24, nv[1])
    # Inner dark bezel + bright interactive UI screen (x=4..17, y=14..23)
    cv.rect(4, 14, 17, 23, ku[1])
    cv.rect(5, 15, 16, 22, wh[6])
    cv.hline(5, 16, 15, bl[3])  # UI header bar
    cv.hline(6, 11, 17, cw[2])  # scanned item 1
    cv.hline(6, 10, 18, cw[2])  # scanned item 2
    cv.hline(6, 11, 19, cw[2])  # scanned item 3
    cv.rect(13, 17, 15, 19, gl[5])  # item thumbnail
    cv.rect(12, 20, 15, 21, gr[4])  # bright green PAY button!
    cv.hline(6, 10, 21, yl[4])  # total highlight

    # 3) Main Kiosk Lower Pedestal + 3/4 Scanner Deck (x=2..18, y=24..45)
    #    5px deep 3/4 scanner shelf (y=24..28) protruding forward cleanly!
    cv.rect(2, 24, 18, 28, st[5])
    cv.hline(2, 18, 24, st[3])
    cv.vline(2, 24, 45, bl[1])
    cv.vline(18, 24, 45, nv[1])
    # Bi-optic flatbed glass barcode scanner in deck (x=5..15, y=25..27)
    cv.rect(5, 25, 15, 27, st[2])
    cv.rect(6, 25, 14, 26, gl[4])
    cv.hline(7, 12, 25, gl[6])
    cv.set(10, 26, rd[4])  # red laser dot
    cv.hline(3, 17, 28, wh[6])  # crisp 1px front deck bevel
    cv.hline(3, 17, 29, cw[2])  # 1px under-lip eave shadow

    # Kiosk front body (x=3..17, y=30..43) — sleek blue & white design
    cv.rect(3, 30, 17, 43, cw[5])
    cv.vline(3, 30, 43, bl[3])  # blue left side trim stripe
    cv.vline(4, 30, 43, bl[4])
    cv.vline(17, 30, 43, cw[3])

    # Vertical barcode window + Card reader + Receipt printer + Cash/Coin slots
    # Front vertical scanner glass & status bar (x=6..11, y=30..33)
    cv.rect(6, 30, 11, 33, ku[1])
    cv.rect(7, 31, 10, 32, gl[4])
    cv.hline(7, 10, 30, gr[4])  # green scan-ready bar

    # Contactless NFC / Card terminal on right of kiosk chest (x=13..16, y=30..35)
    cv.rect(13, 30, 16, 35, ku[2])
    cv.rect(14, 31, 15, 32, tl[4])  # glowing tap screen
    cv.set(14, 34, yl[4])

    # Receipt printer slot with white paper receipt peeking out (x=6..10, y=35..38)
    cv.hline(6, 10, 35, ku[1])
    cv.rect(7, 36, 9, 38, wh[6])
    cv.set(8, 37, cw[3])

    # Lower cabinet access door seam & bill acceptor (y=39..43)
    cv.hline(5, 16, 39, cw[3])
    cv.rect(12, 40, 15, 42, cw[3])
    cv.set(13, 41, st[2])

    # 4) Attached Right-Side Weighing Bagging Scale Area (x=18..29, y=20..45)
    # Chrome bag-holder frame rising behind scale deck (x=19..28, y=20..28)
    cv.vline(20, 21, 28, st[4])
    cv.vline(27, 21, 28, st[3])
    cv.hline(20, 27, 20, st[5])  # top bag rack bar
    # Hanging white shopping bags + groceries inside!
    cv.rect(21, 21, 26, 28, wh[5])
    cv.vline(21, 21, 28, wh[6])
    cv.vline(26, 22, 28, cw[3])
    cv.set(23, 21, cw[2])  # bag handle notch
    cv.set(24, 21, cw[2])
    # Groceries peeking out of bag on scale (red box & orange/greens)
    cv.rect(22, 19, 24, 21, og[4])
    cv.set(22, 19, yl[4])
    cv.rect(25, 20, 26, 21, gr[4])

    # 6px deep 3/4 Stainless Weighing Scale Platform (x=18..29, y=28..33)
    cv.rect(18, 28, 29, 33, st[4])
    cv.hline(19, 28, 28, st[2])
    cv.hline(19, 28, 29, st[5])
    cv.hline(19, 28, 33, st[6])  # crisp front scale edge
    cv.vline(29, 28, 45, nv[1])

    # Lower scale base cabinet (x=19..28, y=34..43)
    cv.hline(19, 28, 34, cw[2])  # eave shadow under scale plate
    cv.rect(19, 35, 28, 43, bl[2])
    cv.rect(19, 35, 26, 42, bl[3])
    cv.hline(20, 26, 36, bl[4])  # crisp blue panel highlight
    # White shopping-bag icon on blue bagging base
    cv.rect(22, 38, 25, 41, wh[5])
    cv.hline(23, 24, 37, wh[5])

    # Continuous dark steel plinth across entire unit bottom (x=2..29, y=44..45)
    cv.hline(2, 29, 44, ku[2])
    cv.hline(2, 29, 45, ku[1])

    return cv.img


# ---------------------------------------------------------------------------
# Shared helper for Class C 3/4 Chrome Wire Shopping Cart (East-facing 3/4)
# ---------------------------------------------------------------------------
def draw_cart_chassis_and_back(
    cv: Canvas,
    ox: int,
    oy: int,
    *,
    with_groceries: bool = False,
) -> None:
    """
    Draws an authentic 3/4 orthographic East-facing chrome wire supermarket cart
    at origin (ox, oy), occupying ~26px wide x 25px tall.
    Strictly horizontal top rim + vertical front/rear wire ribs + genuine alpha=0
    see-through mesh openings + depth-offset 4 swivel wheels!
    """
    st = P["steel"]
    ku = P["kuro"]
    rd = P["red"]

    # Ground contact shadow under wheels & lower rack
    cv.ground_shadow(ox + 4, oy + 24, ox + 24, oy + 25, P["pavement"][0])

    # Back-row swivel wheels (higher & darker for 3/4 depth! y+19..21)
    for wx in (ox + 7, ox + 20):
        cv.vline(wx, oy + 18, oy + 19, st[2])  # back caster fork
        cv.rect(wx - 1, oy + 20, wx + 1, oy + 21, ku[1])
        cv.set(wx, oy + 20, ku[3])

    # Lower tubular chrome chassis & bottom parcel tray wire (y+17..19)
    cv.vline(ox + 5, oy + 14, oy + 19, st[3])  # rear leg tube
    cv.vline(ox + 6, oy + 15, oy + 19, st[2])
    cv.hline(ox + 5, ox + 22, oy + 18, st[3])  # lower chassis rail
    cv.hline(ox + 6, ox + 21, oy + 19, st[2])
    # Angled rear-to-front support strut
    cv.set(ox + 18, oy + 17, st[3])
    cv.set(ox + 19, oy + 17, st[4])

    # Front-row swivel wheels (lower & brighter for 3/4 depth! y+21..24)
    for wx in (ox + 5, ox + 19):
        cv.vline(wx, oy + 19, oy + 20, st[5])  # bright chrome caster fork
        cv.rect(wx - 1, oy + 21, wx + 1, oy + 23, ku[1])
        cv.set(wx - 1, oy + 21, ku[3])
        cv.set(wx, oy + 22, st[5])  # bright axle hub dot

    # Back wall of 3/4 open wire basket (y+1..6): far upper rim & interior far mesh
    cv.hline(ox + 4, ox + 23, oy + 1, st[4])  # far top rim wire
    cv.hline(ox + 5, ox + 22, oy + 2, st[2])  # inner upper shadow wire
    # Far-side vertical wire ribs visible inside open 3/4 basket mouth (with alpha=0 air gaps!)
    if not with_groceries:
        for rx in range(ox + 9, ox + 23, 3):
            cv.vline(rx, oy + 2, oy + 5, st[2])
        cv.hline(ox + 8, ox + 22, oy + 4, st[1])

    # Folding Red Plastic Child Seat inside rear of 3/4 basket opening (ox+5..9, oy+2..6)
    cv.rect(ox + 5, oy + 2, ox + 8, oy + 5, rd[3])
    cv.hline(ox + 5, ox + 8, oy + 2, rd[4])
    cv.vline(ox + 8, oy + 2, oy + 5, rd[1])

    # Red Plastic Push Handlebar on left rear (ox+0..3, oy+1..6)
    # 3/4 depth crossbar + side chrome arms!
    cv.hline(ox + 1, ox + 4, oy + 1, st[4])  # far chrome handle arm
    cv.hline(ox + 1, ox + 4, oy + 5, st[5])  # near chrome handle arm
    cv.rect(ox + 0, oy + 1, ox + 1, oy + 5, rd[3])  # red ergonomic crossbar
    cv.vline(ox + 0, oy + 1, oy + 4, rd[5])  # bright top-left highlight on red handle
    cv.set(ox + 1, oy + 5, rd[1])


def draw_cart_front_wire_mesh(cv: Canvas, ox: int, oy: int) -> None:
    """
    Draws the near/front chrome wire basket face & front top rim OVER any contents,
    with authentic tapered supermarket nose profile and crisp 1-2px see-through mesh openings!
    """
    st = P["steel"]
    rd = P["red"]

    # Left rear upright (vertical) & Right nose upright (crisp 1px lower taper for authentic cart profile!)
    cv.vline(ox + 4, oy + 1, oy + 14, st[4])
    cv.vline(ox + 23, oy + 2, oy + 10, st[4])
    cv.vline(ox + 24, oy + 3, oy + 9, st[2])
    cv.vline(ox + 22, oy + 11, oy + 13, st[4])
    cv.vline(ox + 23, oy + 10, oy + 12, st[2])

    # Tapered basket bottom wire (y+14 rear -> y+13 nose)
    cv.hline(ox + 4, ox + 16, oy + 14, st[4])
    cv.hline(ox + 16, ox + 22, oy + 13, st[4])
    cv.hline(ox + 5, ox + 16, oy + 15, st[1])  # underside wire shadow

    # Intermediate horizontal basket wires (y+9 and y+11)
    cv.hline(ox + 5, ox + 23, oy + 9, st[4])
    cv.hline(ox + 5, ox + 22, oy + 11, st[3])

    # Vertical chrome wire ribs along front face (leaving genuine 2px openings between ribs!)
    for rx in (ox + 7, ox + 10, ox + 13, ox + 16, ox + 19, ox + 21):
        ymax = oy + 13 if rx < ox + 16 else oy + 12
        cv.vline(rx, oy + 7, ymax, st[4])
        cv.set(rx, oy + 9, st[5])  # bright weld glint

    # Crisp 3/4 Near Top Rim of wire basket (oy+6, 6px below far rim oy+1!)
    cv.hline(ox + 4, ox + 23, oy + 6, st[6])  # gleaming 1px chrome specular top rim!
    cv.hline(ox + 4, ox + 23, oy + 7, st[3])  # lower bevel of thick rim tube

    # Iconic Red Plastic Corner Bumpers (rear corner + front nose corners!)
    cv.rect(ox + 23, oy + 1, ox + 24, oy + 2, rd[3])  # far nose bumper
    cv.rect(ox + 23, oy + 5, ox + 24, oy + 7, rd[4])  # near nose bumper
    cv.set(ox + 23, oy + 5, rd[5])
    cv.set(ox + 22, oy + 13, rd[3])  # lower nose bumper protector


# ---------------------------------------------------------------------------
# 4. mo2k-c07-shopping-cart-emp (2x2 = 32x32, Class C)
#    Chrome wire supermarket shopping cart with red plastic handle,
#    folding child seat, and 4 swivel wheels
# ---------------------------------------------------------------------------
def build_shopping_cart_emp() -> Image.Image:
    cv = Canvas(32, 32)
    draw_cart_chassis_and_back(cv, 3, 5, with_groceries=False)
    draw_cart_front_wire_mesh(cv, 3, 5)
    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c07-shopping-cart-full (2x2 = 32x32, Class C)
#    Chrome shopping cart overflowing with fresh broccoli, baguette,
#    milk carton, cereal box, and apples
# ---------------------------------------------------------------------------
def build_shopping_cart_full() -> Image.Image:
    cv = Canvas(32, 32)
    ox, oy = 3, 5
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    bl = P["blue"]
    fo = P["foliage"]
    gr = P["green"]
    cd = P["cedar"]
    cr = P["cream"]

    draw_cart_chassis_and_back(cv, ox, oy, with_groceries=True)

    # Bonus lower-rack item: 6-pack bottled water wrapped in blue film (x=10..19, y=20..23)
    cv.rect(ox + 7, oy + 15, ox + 16, oy + 17, bl[4])
    cv.hline(ox + 7, ox + 16, oy + 15, wh[5])
    cv.vline(ox + 9, oy + 15, oy + 17, bl[2])
    cv.vline(ox + 13, oy + 15, oy + 17, bl[2])

    # Interior base groceries visible THROUGH the wire basket openings (oy+6..13)
    # Apples & oranges on left-bottom of basket
    cv.rect(ox + 5, oy + 7, ox + 11, oy + 13, rd[3])
    cv.set(ox + 6, oy + 8, rd[5])
    cv.set(ox + 9, oy + 10, rd[4])
    cv.rect(ox + 11, oy + 9, ox + 15, oy + 13, og[4])
    cv.set(ox + 12, oy + 10, yl[4])
    # Milk & veggie base on right-bottom of basket
    cv.rect(ox + 15, oy + 7, ox + 19, oy + 13, bl[3])
    cv.rect(ox + 19, oy + 7, ox + 22, oy + 12, fo[3])

    # Overflowing Groceries mounded above the basket rim (y=1..12)!
    # 1) Crusty Golden Baguette in kraft bag angled left-up (x=ox+6..11, y=1..10)
    cv.rect(ox + 6, oy - 1, ox + 10, oy + 5, cd[4])  # kraft bag sleeve
    cv.rect(ox + 6, oy - 4, ox + 9, oy + 0, og[4])   # golden baguette loaf
    cv.vline(ox + 6, oy - 4, oy - 1, cr[5])          # bright baked crust highlight
    cv.set(ox + 7, oy - 4, cr[6])
    cv.set(ox + 8, oy - 3, og[2])                    # diagonal score slash 1
    cv.set(ox + 7, oy - 1, og[2])                    # diagonal score slash 2

    # 2) Bright Yellow & Red Cereal Box in center (x=ox+10..15, y=2..11)
    cv.rect(ox + 10, oy - 3, ox + 15, oy + 5, yl[4])
    cv.hline(ox + 10, ox + 14, oy - 3, yl[5])        # 3/4 top flap of box
    cv.hline(ox + 10, ox + 14, oy - 2, rd[3])        # red brand banner
    cv.vline(ox + 15, oy - 2, oy + 5, yl[1])         # shaded side edge
    cv.rect(ox + 11, oy + 0, ox + 13, oy + 2, rd[4]) # cereal graphic

    # 3) Blue & White Gable-Top Milk Carton (x=ox+15..19, y=3..11)
    cv.rect(ox + 15, oy - 2, ox + 19, oy + 5, wh[5])
    cv.hline(ox + 16, ox + 18, oy - 3, wh[6])        # gable roof peak
    cv.vline(ox + 15, oy - 2, oy + 5, wh[6])
    cv.rect(ox + 16, oy + 0, ox + 18, oy + 3, bl[4])
    cv.vline(ox + 19, oy - 2, oy + 5, bl[2])

    # 4) Lush Fresh Green Broccoli Crown at front nose (x=ox+19..23, y=4..11)
    cv.rect(ox + 19, oy - 1, ox + 23, oy + 5, fo[3])
    cv.rect(ox + 19, oy - 1, ox + 21, oy + 2, fo[5])
    cv.set(ox + 20, oy - 1, fo[6])
    cv.set(ox + 22, oy + 0, gr[4])
    cv.set(ox + 23, oy + 2, fo[1])

    # 5) Glossy Red Apples perched right behind near rim (x=ox+8..13, oy+3..6)
    cv.rect(ox + 8, oy + 3, ox + 10, oy + 5, rd[3])
    cv.set(ox + 8, oy + 3, rd[5])
    cv.set(ox + 9, oy + 2, fo[4])  # tiny green leaf!

    # Overlay the gleaming front chrome basket wires & rim over the groceries!
    draw_cart_front_wire_mesh(cv, ox, oy)

    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c07-cart-corral-stack (3x2 = 48x32, Class C)
#    Nested row of three stacked chrome-and-red supermarket shopping carts
#    parked neatly together
# ---------------------------------------------------------------------------
def build_cart_corral_stack() -> Image.Image:
    cv = Canvas(48, 32)
    st = P["steel"]
    ku = P["kuro"]
    rd = P["red"]

    # Three carts telescoped at x offsets: 3, 11, 19 (total span x=3..43, y=5..30)
    offsets = (3, 11, 19)
    oy = 5

    # Continuous ground shadow band under the nested 3-cart train
    cv.ground_shadow(6, oy + 24, 44, oy + 25, P["pavement"][0])

    # 1) Back-row wheels for all 3 nested carts (rear casters + lead front caster)
    back_wheel_xs = [3 + 7, 11 + 7, 19 + 7, 19 + 20]
    for wx in back_wheel_xs:
        cv.vline(wx, oy + 18, oy + 19, st[2])
        cv.rect(wx - 1, oy + 20, wx + 1, oy + 21, ku[1])
        cv.set(wx, oy + 20, ku[3])

    # 2) Telescoped lower tubular chrome chassis rails
    for ox in offsets:
        cv.vline(ox + 5, oy + 14, oy + 19, st[3])
    cv.hline(8, 41, oy + 18, st[3])
    cv.hline(9, 40, oy + 19, st[2])

    # 3) Front-row swivel wheels (3 rear casters + lead front caster)
    front_wheel_xs = [3 + 5, 11 + 5, 19 + 5, 19 + 19]
    for wx in front_wheel_xs:
        cv.vline(wx, oy + 19, oy + 20, st[5])
        cv.rect(wx - 1, oy + 21, wx + 1, oy + 23, ku[1])
        cv.set(wx - 1, oy + 21, ku[3])
        cv.set(wx, oy + 22, st[5])

    # 4) Back rims, nested child seats, and 3 staggered Red Push Handles!
    for idx, ox in enumerate(offsets):
        # Far top rim segment
        end_x = ox + 23 if idx == 2 else ox + 12
        cv.hline(ox + 4, end_x, oy + 1, st[4])
        cv.hline(ox + 5, end_x, oy + 2, st[2])

        # Red folding child seat nested inside each cart
        cv.rect(ox + 5, oy + 2, ox + 8, oy + 5, rd[3])
        cv.hline(ox + 5, ox + 8, oy + 2, rd[4])
        cv.vline(ox + 8, oy + 2, oy + 5, rd[1])

        # Chrome handle arms + bright red push handlebar!
        cv.hline(ox + 1, ox + 4, oy + 1, st[4])
        cv.hline(ox + 1, ox + 4, oy + 5, st[5])
        cv.rect(ox + 0, oy + 1, ox + 1, oy + 5, rd[3])
        cv.vline(ox + 0, oy + 1, oy + 4, rd[5])
        cv.set(ox + 1, oy + 5, rd[1])

    # Far-wall vertical wires inside the lead (3rd) open basket (x=28..41)
    for rx in range(28, 42, 3):
        cv.vline(rx, oy + 2, oy + 5, st[2])
    cv.hline(27, 41, oy + 4, st[1])

    # 5) Front wire baskets (nested overlapping rear sections + see-through lead basket!)
    for idx, ox in enumerate(offsets):
        # Crisp bright vertical collar + dark separation shadow so 1-2-3 nested carts pop!
        if idx > 0:
            cv.vline(ox + 3, oy + 6, oy + 14, st[1])
        cv.vline(ox + 4, oy + 1, oy + 14, st[6] if idx > 0 else st[4])
        if idx < 2:
            # Nested overlap segment (8px wide before next cart's rear frame)
            cv.hline(ox + 4, ox + 12, oy + 14, st[4])
            cv.hline(ox + 5, ox + 12, oy + 15, st[1])
            cv.hline(ox + 5, ox + 12, oy + 9, st[4])
            cv.hline(ox + 5, ox + 12, oy + 11, st[3])
            for rx in (ox + 7, ox + 10):
                cv.vline(rx, oy + 7, oy + 13, st[3])
            cv.hline(ox + 4, ox + 12, oy + 6, st[6])
            cv.hline(ox + 4, ox + 12, oy + 7, st[3])
            # Red rear collar bumper at each nested cart junction!
            cv.rect(ox + 4, oy + 5, ox + 4, oy + 7, rd[4])
        else:
            # Lead cart full basket & red nose bumpers
            draw_cart_front_wire_mesh(cv, ox, oy)
            cv.rect(ox + 4, oy + 5, ox + 4, oy + 7, rd[4])

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c07-basket-stack-ent (1x2 = 16x32, Class A)
#    Rolling metal stand holding a tall neat stack of bright green plastic
#    supermarket hand baskets
# ---------------------------------------------------------------------------
def build_basket_stack_ent() -> Image.Image:
    cv = Canvas(16, 32)
    gr = P["green"]
    fo = P["foliage"]
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    yl = P["yellow"]

    # Ground contact shadow
    cv.hline(3, 14, 30, P["pavement"][0])
    cv.set(14, 29, P["pavement"][0])

    # Strictly vertical outer walls x=2..13 (Class A, zero trapezoid!)
    # 1) Top Basket 3/4 Rectangular Rim & Open Interior Well (x=2..13, y=3..9 -> 7px deep!)
    cv.rect(2, 3, 13, 9, gr[4])
    cv.frame(2, 3, 13, 9, gr[1])
    cv.hline(3, 12, 3, gr[5])  # top-back lit edge
    cv.vline(2, 4, 8, gr[3])
    cv.vline(13, 4, 8, gr[0])
    # Hollow recessed basket interior (x=4..11, y=4..7)
    cv.rect(4, 4, 11, 7, gr[1])
    cv.hline(4, 11, 4, gr[0])  # inner back wall shadow
    cv.rect(5, 5, 10, 7, gr[2])  # inner plastic floor/walls
    # Two folded bail handles resting neatly inside left/right of top opening!
    cv.hline(4, 11, 5, ku[2])
    cv.hline(6, 9, 5, wh[5])  # white ergonomic grip sleeve 1
    cv.hline(4, 11, 7, ku[2])
    cv.hline(6, 9, 7, wh[5])  # white ergonomic grip sleeve 2
    # Crisp 1px front rim highlight (y=8..9)
    cv.hline(3, 12, 8, gr[5])
    cv.hline(3, 12, 9, gr[3])

    # 2) Tall Neat Nested Stack of 6 Green Hand Baskets (x=2..13, y=10..24)
    #    Rhythmic 2px nested plastic rims + eave shadows!
    for idx, ry in enumerate((10, 12, 14, 16, 18, 20)):
        cv.hline(2, 13, ry, gr[1])       # shadow under upper rim
        cv.hline(3, 11, ry, gr[2])
        cv.hline(2, 13, ry + 1, gr[4])   # bright protruding basket collar
        cv.hline(3, 10, ry + 1, gr[5] if idx % 2 == 0 else fo[5])
        cv.set(2, ry + 1, gr[2])
        cv.set(13, ry + 1, gr[0])

    # Bottom-most basket skirt body sitting in stand (x=3..12, y=22..25)
    cv.rect(3, 22, 12, 25, gr[3])
    cv.vline(3, 22, 25, gr[4])
    cv.vline(12, 22, 25, gr[1])
    # Ventilated mesh slots + tiny white/yellow store logo sticker on bottom basket
    cv.rect(6, 22, 9, 23, wh[5])
    cv.set(7, 22, yl[4])
    for vx in (4, 6, 9, 11):
        cv.set(vx, 24, gr[1])

    # 3) Rolling Tubular Chrome Stand Base & 4 Caster Wheels (x=2..13, y=25..29)
    cv.vline(2, 21, 27, st[4])   # left chrome guide upright
    cv.vline(13, 21, 27, st[2])  # right chrome guide upright
    cv.hline(2, 13, 26, st[5])   # front horizontal chrome frame bar
    cv.hline(2, 13, 27, st[2])
    # 4 tiny swivel wheels with chrome caster forks (back wheels y=27..28, front wheels y=28..29)
    cv.set(3, 27, st[5])
    cv.rect(3, 28, 4, 29, ku[1])
    cv.set(3, 28, ku[3])
    cv.set(12, 27, st[4])
    cv.rect(11, 28, 12, 29, ku[1])
    cv.set(11, 28, ku[3])
    cv.set(5, 28, ku[2])
    cv.set(10, 28, ku[2])

    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c07-security-gate-eas (2x3 = 32x48, Class C)
#    Pair of sleek silver-and-acrylic EAS retail anti-theft sensor pedestals
#    flanking a store exit
# ---------------------------------------------------------------------------
def build_security_gate_eas() -> Image.Image:
    cv = Canvas(32, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]

    def draw_pedestal(x0: int) -> None:
        # Pedestal width = 8px (x0..x0+7), height y=4..45, plinth x0-1..x0+8 at y=41..45
        # Ground contact shadow
        cv.ground_shadow(x0, 46, x0 + 9, 46, P["pavement"][0])
        cv.ground_shadow(x0 + 9, 42, x0 + 9, 45, P["pavement"][0])

        # 1) Top 3/4 Sensor Cap (y=4..7, 4px slender rounded aluminum cap + glowing LED!)
        cv.hline(x0 + 1, x0 + 6, 4, st[5])
        cv.rect(x0, 5, x0 + 7, 7, st[4])
        cv.hline(x0 + 1, x0 + 5, 5, wh[6])  # crisp top specular
        cv.vline(x0, 5, 7, st[3])
        cv.vline(x0 + 7, 5, 7, st[1])
        # Glowing green/teal standby status LED bar at y=6..7
        cv.hline(x0 + 2, x0 + 5, 6, gr[5])
        cv.set(x0 + 3, 6, wh[6])
        cv.hline(x0 + 1, x0 + 6, 7, st[2])

        # 2) Tall Brushed Aluminum Frame Uprights (y=8..40)
        # Left upright (2px wide: bright outer + inner bevel)
        cv.vline(x0, 8, 40, st[2])
        cv.vline(x0 + 1, 8, 40, st[5])
        # Right upright (2px wide: shaded metallic + dark outer contour)
        cv.vline(x0 + 6, 8, 40, st[3])
        cv.vline(x0 + 7, 8, 40, st[1])

        # Horizontal silver crossbars dividing the clear acrylic panel into 3 sleek bays
        for cy in (8, 18, 29, 39):
            cv.hline(x0 + 1, x0 + 6, cy, st[5])
            cv.hline(x0 + 1, x0 + 6, cy + 1, st[2])

        # 3) Sleek Clear Acrylic + Internal RF Antenna Loop Bays!
        #    Uses crisp glass[5..6] acrylic edge reflections + genuine alpha=0 open
        #    slots so floor tiles show right through the clear acrylic pedestals!
        bays = ((10, 17), (20, 28), (31, 38))
        for b_idx, (by0, by1) in enumerate(bays):
            # Frosted/polished acrylic inner edge highlight along frame
            cv.vline(x0 + 2, by0, by1, gl[5])
            cv.vline(x0 + 5, by0, by1, gl[3])
            # Diagonal glass glint at top-left of each acrylic pane
            cv.set(x0 + 2, by0, gl[6])
            cv.set(x0 + 3, by0, gl[6])
            cv.set(x0 + 2, by0 + 1, wh[6])
            # Center badge in middle bay (b_idx == 1): crisp teal/silver EAS emblem plaque
            if b_idx == 1:
                cv.rect(x0 + 2, by0 + 2, x0 + 5, by0 + 6, cw[5])
                cv.hline(x0 + 3, x0 + 4, by0 + 3, tl[4])
                cv.hline(x0 + 3, x0 + 4, by0 + 5, st[3])
            else:
                # Internal silver S-coil wire down center with alpha=0 transparent window around it!
                cv.hline(x0 + 3, x0 + 4, by0 + 1, st[4])
                cv.hline(x0 + 3, x0 + 4, by1 - 1, st[3])
                # x0+3..x0+4 in middle rows remain alpha=0 transparent clear acrylic!

        # 4) Heavy Bolted Stainless Base Plinth (x0-1..x0+8, y=41..45)
        cv.rect(x0 - 1, 41, x0 + 8, 45, st[3])
        cv.hline(x0, x0 + 7, 41, st[5])      # 3/4 top plate of floor mount
        cv.hline(x0, x0 + 6, 42, st[6])      # front bevel of base plate
        cv.hline(x0 - 1, x0 + 8, 43, ku[2])
        cv.hline(x0 - 1, x0 + 8, 44, ku[2])
        cv.hline(x0 - 1, x0 + 8, 45, ku[1])
        cv.vline(x0 - 1, 42, 45, st[2])
        cv.vline(x0 + 8, 42, 45, ku[0])
        # Anchor bolts
        cv.set(x0, 42, st[2])
        cv.set(x0 + 7, 42, st[2])

    # Left pedestal (x=2..9) and Right pedestal (x=22..29) flanking 12px open exit lane!
    draw_pedestal(2)
    draw_pedestal(22)

    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c07-packing-table-mart (3x2 = 48x32, Class A)
#    Supermarket self-bagging table stocked with folded cardboard boxes,
#    green packing-tape dispensers, and twine
# ---------------------------------------------------------------------------
def build_packing_table_mart() -> Image.Image:
    cv = Canvas(48, 32)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    gr = P["green"]
    cd = P["cedar"]
    ch = P["cha"]
    wd = P["wood"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    cr = P["cream"]

    # Ground shadow
    cv.hline(3, 46, 30, P["pavement"][0])
    cv.vline(46, 10, 29, P["pavement"][0])

    # Strictly vertical Class A outer silhouette: x=2..45, y=8..29 (zero trapezoid!)
    # 1) 3/4 Tabletop (x=2..45, y=8..15 -> 8px deep rectangular slab!)
    cv.rect(2, 8, 45, 15, cw[5])
    cv.hline(3, 44, 9, wh[6])
    cv.hline(3, 32, 10, wh[6])
    cv.hline(3, 44, 14, cw[4])
    cv.hline(3, 44, 15, wh[6])  # crisp 1px front tabletop edge!
    # Colored outer contour of tabletop
    cv.hline(2, 45, 8, st[2])
    cv.vline(2, 8, 29, st[1])
    cv.vline(45, 8, 29, ku[1])
    cv.set(2, 8, None)
    cv.set(45, 8, None)

    # Eave shadow + Supermarket green utility header strip (y=16..18)
    cv.hline(3, 44, 16, ku[2])   # crisp eave shadow under table lip!
    cv.hline(3, 44, 17, gr[3])   # supermarket green sign fascia
    cv.hline(3, 30, 17, gr[4])
    cv.hline(3, 44, 18, gr[2])
    # Tiny white instruction plaques ("BOX" / "TAPE") on green fascia
    cv.hline(7, 11, 17, wh[6])
    cv.hline(26, 30, 17, wh[6])

    # 2) Front Lower Storage Cubbies packed with Folded Cardboard Cartons (y=19..29)
    cv.rect(3, 19, 44, 28, cw[4])
    cv.vline(3, 19, 28, cw[5])
    cv.vline(23, 19, 28, cw[4])  # center divider pillar
    cv.vline(24, 19, 28, cw[2])
    cv.vline(44, 19, 28, cw[2])

    # Left open box-bin cubby (x=5..22, y=19..27)
    cv.rect(5, 19, 22, 27, ku[1])
    # Neat vertical & slightly leaned stacks of folded brown corrugated cardboard inside!
    box_cols = [cd[4], cd[2], ch[5], wd[3], cd[5], cd[2], ch[4], cd[4], wd[2], cd[5], ch[5], cd[3]]
    for i, bx in enumerate(range(6, 22)):
        c = box_cols[i % len(box_cols)]
        top_y = 20 if i % 3 != 1 else 21
        cv.vline(bx, top_y, 27, c)
    # Red/green fruit-carton print bands on a couple folded boxes
    cv.vline(9, 22, 24, rd[3])
    cv.vline(16, 21, 23, gr[4])
    cv.hline(5, 22, 27, st[4])  # lower retainer rail

    # Right cubby: extra cardboard flat stack + plastic strap waste bin (x=25..42, y=19..27)
    cv.rect(25, 19, 35, 27, ku[1])
    # Horizontal stacked flat cartons in middle cubby
    for hy, hc in ((21, cd[5]), (22, cd[2]), (23, ch[5]), (24, wd[3]), (25, cd[4]), (26, cd[2])):
        cv.hline(26, 34, hy, hc)
    # Built-in waste chute / bin on far right (x=37..42, y=20..27)
    cv.rect(37, 20, 42, 27, cw[3])
    cv.rect(38, 21, 41, 23, ku[1])  # dark trash drop hole
    cv.hline(38, 41, 25, gr[3])     # green recycle badge

    # Dark steel plinth base (y=28..29)
    cv.hline(2, 45, 28, ku[2])
    cv.hline(2, 45, 29, ku[1])

    # --- Rich Tabletop Props (y=2..14) ---

    # A) Left: Stack of flat-folded cardboard boxes lying on table (x=4..14, y=6..13)
    cv.rect(4, 9, 13, 13, cd[2])   # stack thickness front edge
    cv.hline(4, 13, 11, wd[2])     # corrugated layer seam
    cv.rect(4, 6, 13, 10, cd[4])   # 3/4 top surface of flat cardboard stack (5px deep!)
    cv.hline(4, 13, 6, cd[5])
    cv.vline(8, 6, 10, cd[3])      # box fold crease
    cv.rect(5, 7, 7, 8, rd[3])     # apple-box red label print
    cv.hline(14, 14, 8, cw[3])     # cast shadow on tabletop

    # B) Center-Left: Partially assembled open 3/4 cardboard box ready for packing (x=15..23, y=3..13)
    cv.rect(15, 7, 23, 13, ch[5])  # front face of box
    cv.vline(15, 7, 13, ch[6])
    cv.vline(23, 7, 13, ch[3])
    cv.rect(16, 4, 22, 7, wd[2])   # dark hollow 3/4 box interior!
    cv.hline(16, 22, 4, ch[6])     # back open flap
    cv.hline(15, 23, 7, cr[5])     # front open flap lip
    cv.rect(17, 9, 20, 11, gr[3])  # green farm-produce print on box front

    # C) Center-Right: Two bright green heavy desktop packing-tape dispensers (x=25..35, y=6..14)
    # Dispenser 1 (x=25..29, y=6..13)
    cv.rect(25, 9, 29, 13, gr[3])
    cv.hline(25, 28, 9, gr[5])
    cv.rect(25, 6, 27, 9, cr[5])   # tan/cream adhesive tape roll wheel!
    cv.set(26, 7, gr[2])           # tape roll core
    cv.set(28, 8, cr[6])           # stretched tape bridge from wheel to cutter!
    cv.set(29, 9, st[6])           # serrated metal tape cutter nose
    # Dispenser 2 (x=31..35, y=7..14)
    cv.rect(31, 10, 35, 14, gr[2])
    cv.hline(31, 34, 10, gr[4])
    cv.rect(31, 7, 33, 10, cr[4])  # tape wheel
    cv.set(32, 8, gr[1])
    cv.set(34, 9, cr[5])           # stretched tape bridge!
    cv.set(35, 10, st[6])          # serrated metal cutter nose
    # Tethered yellow safety scissors / cutter lying at y=13..14 (x=27..30)
    cv.hline(27, 29, 14, yl[4])
    cv.set(30, 14, st[4])

    # D) Right: Two cylindrical spools of packing twine (white & blue, 4px ellipse caps! x=37..44, y=5..13)
    # White twine spool (x=37..40, y=5..12)
    cv.rect(37, 6, 40, 12, cw[4])
    cv.vline(37, 6, 12, wh[6])
    cv.vline(40, 6, 12, cw[2])
    cv.hline(37, 40, 5, wh[6])     # top 3/4 ellipse cap (y=5..7)
    cv.hline(37, 40, 6, wh[5])
    cv.hline(38, 39, 6, ku[2])     # hollow spool core hole!
    # Blue twine spool beside/slightly forward (x=41..44, y=7..13)
    cv.rect(41, 8, 44, 13, bl[4])
    cv.vline(41, 8, 13, bl[5])
    cv.vline(44, 8, 13, bl[2])
    cv.hline(41, 44, 7, bl[5])     # top 3/4 ellipse cap
    cv.hline(42, 43, 8, ku[2])     # spool core hole

    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c07-customer-srv-desk (3x2 = 48x32, Class B)
#     Clean retail customer-service & refund counter with slim computer
#     monitor, return bin, and overhead sign
# ---------------------------------------------------------------------------
def build_customer_srv_desk() -> Image.Image:
    cv = Canvas(48, 32)
    bl = P["blue"]
    nv = P["navy"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    ku = P["kuro"]
    cd = P["cedar"]
    gl = P["glass"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]

    # Ground contact shadow
    cv.hline(3, 46, 30, P["pavement"][0])
    cv.vline(46, 15, 29, P["pavement"][0])

    # 1) Class B Overhead Customer-Service Sign Arch (x=4..43, y=1..13)
    #    Physically slim hanging signboard (1px metallic top edge, NO 5px brick roof!)
    # Two brushed-steel vertical support posts anchored to back corners of desk
    for px in (5, 41):
        cv.vline(px, 7, 14, st[5])
        cv.vline(px + 1, 7, 14, st[2])

    # Overhead Signboard (x=4..43, y=0..7 -> 7px tall face with 1px slim aluminum top edge!)
    cv.hline(5, 42, 0, st[5])      # 1px slim aluminum top trim!
    cv.rect(4, 1, 43, 7, bl[2])
    cv.frame(4, 1, 43, 7, nv[1])
    cv.hline(5, 42, 1, bl[3])      # crisp top-lit blue fascia
    # Glowing yellow/white 'i' information emblem badge on left of sign (x=6..11, y=2..6)
    cv.rect(6, 2, 11, 6, yl[4])
    cv.hline(6, 10, 2, yl[5])
    cv.set(8, 2, nv[1])            # crisp 'i' dot
    cv.set(9, 2, nv[1])
    cv.vline(9, 4, 5, nv[1])       # crisp 'i' stem
    cv.vline(8, 4, 5, nv[1])
    # True 5px-tall readable pixel lettering "SERVICE" across sign (x=14..40, y=2..6)!
    glyph_cols = [
        (14, [0b111, 0b100, 0b111, 0b001, 0b111]),  # S
        (18, [0b111, 0b100, 0b110, 0b100, 0b111]),  # E
        (22, [0b110, 0b101, 0b110, 0b101, 0b101]),  # R
        (26, [0b101, 0b101, 0b101, 0b101, 0b010]),  # V
        (30, [0b111, 0b010, 0b010, 0b010, 0b111]),  # I
        (34, [0b111, 0b100, 0b100, 0b100, 0b111]),  # C
        (38, [0b111, 0b100, 0b110, 0b100, 0b111]),  # E
    ]
    for gx, rows in glyph_cols:
        for ry, bits in enumerate(rows):
            for bx in range(3):
                if (bits >> (2 - bx)) & 1:
                    cv.set(gx + bx, 2 + ry, wh[6])

    # 2) Lower Solid Customer-Service Counter (x=2..45, y=13..29 -> strictly vertical walls!)
    # 3/4 Countertop (y=13..18 -> 6px deep warm oak & white service deck!)
    cv.rect(2, 13, 45, 18, wh[5])
    cv.hline(3, 44, 14, wh[6])
    # Warm cedar/oak front customer writing ledge along y=17..18!
    cv.hline(3, 44, 17, cd[5])
    cv.hline(3, 44, 18, cd[6])     # crisp 1px front wood bevel
    cv.hline(2, 45, 13, st[2])
    cv.vline(2, 13, 29, cd[1])
    cv.vline(45, 13, 29, ku[1])
    cv.set(2, 13, None)
    cv.set(45, 13, None)

    # Eave shadow under oak counter lip (y=19)
    cv.hline(3, 44, 19, cd[2])

    # Front Architectural Counter Fascia (y=20..29)
    # Warm cedar side pilasters (x=3..6 and x=41..44) framing crisp white + blue center bay!
    cv.rect(3, 20, 6, 27, cd[4])
    cv.vline(3, 20, 27, cd[5])
    cv.vline(6, 20, 27, cd[2])

    cv.rect(41, 20, 44, 27, cd[3])
    cv.vline(41, 20, 27, cd[4])
    cv.vline(44, 20, 27, cd[1])

    # White recessed center front panel (x=7..40, y=20..27)
    cv.rect(7, 20, 40, 27, cw[5])
    cv.hline(7, 40, 20, cw[3])
    # Blue customer-service medallion band in center (x=15..32, y=22..25)
    cv.rect(15, 22, 32, 25, bl[3])
    cv.hline(15, 32, 22, bl[4])
    cv.hline(15, 32, 25, bl[1])
    cv.rect(22, 23, 25, 24, yl[4])  # gold/yellow service emblem
    cv.hline(17, 20, 23, wh[6])
    cv.hline(27, 30, 23, wh[6])

    # Recessed dark toe-kick (y=28..29)
    cv.hline(2, 45, 28, ku[2])
    cv.hline(2, 45, 29, ku[1])

    # --- Countertop Props (y=8..17) ---

    # A) Left: Refund / Exchange Form Clipboard & Pen Holder + Call Bell (x=8..16, y=13..17)
    cv.rect(8, 14, 12, 16, wh[6])  # white refund form sheet
    cv.hline(9, 11, 14, bl[3])     # form header
    cv.set(9, 15, cw[3])
    cv.set(13, 13, bl[3])          # upright pen in holder
    cv.set(13, 14, ku[2])
    # Tiny gleaming brass service call bell (x=15..16, y=14..15)
    cv.hline(15, 16, 14, yl[5])
    cv.hline(15, 16, 15, ku[2])

    # B) Center: Class B Slim Desktop Computer Monitor (x=18..28, y=9..16)
    #    1px slim top bezel, sleek silver-charcoal back facing customer, 1px air gap below sign!
    cv.rect(22, 15, 25, 16, st[3])  # flat stand base on counter
    cv.rect(23, 14, 24, 15, st[5])  # neck
    cv.hline(18, 28, 9, st[5])      # 1px slim top edge!
    cv.rect(18, 10, 28, 14, ku[1])  # crisp dark monitor contour
    cv.rect(19, 10, 27, 13, st[3])  # sleek brushed-metal monitor back
    cv.hline(19, 27, 10, st[4])
    cv.rect(22, 11, 24, 12, ku[2])  # VESA mount hub
    # Subtle blue screen glow peeking along side edge / keyboard reflection
    cv.hline(20, 26, 16, gl[5])

    # C) Right: Blue Return / Exchange Tote Bin holding returned parcels (x=31..40, y=10..16)
    cv.rect(31, 12, 40, 16, bl[3])
    cv.hline(31, 40, 16, bl[1])
    cv.vline(31, 12, 16, bl[4])
    cv.vline(40, 12, 16, nv[1])
    # 3/4 open bin rim (y=11..13) stuffed with a returned brown parcel & red box!
    cv.rect(31, 11, 40, 13, bl[4])
    cv.rect(32, 11, 39, 12, nv[1])  # bin interior
    cv.rect(32, 9, 35, 12, cd[4])   # returned cardboard parcel
    cv.hline(32, 35, 9, cd[5])
    cv.rect(36, 10, 38, 12, rd[4])  # returned red product box
    cv.set(37, 10, wh[6])           # return tag sticker
    cv.hline(31, 40, 13, bl[5])     # front rim of return bin

    return cv.img


ITEMS = [
    ("mo2k-c07-cvs-checkout-cnt", "4x2 (64x32) Class B", "CVS Checkout Counter", build_cvs_checkout_cnt),
    ("mo2k-c07-mart-checkout-belt", "4x2 (64x32) Class B", "Mart Conveyor Lane", build_mart_checkout_belt),
    ("mo2k-c07-self-checkout-ksk", "2x3 (32x48) Class B", "Self-Checkout Kiosk", build_self_checkout_ksk),
    ("mo2k-c07-shopping-cart-emp", "2x2 (32x32) Class C", "Shopping Cart (Empty)", build_shopping_cart_emp),
    ("mo2k-c07-shopping-cart-full", "2x2 (32x32) Class C", "Shopping Cart (Full)", build_shopping_cart_full),
    ("mo2k-c07-cart-corral-stack", "3x2 (48x32) Class C", "Nested Cart Stack (3)", build_cart_corral_stack),
    ("mo2k-c07-basket-stack-ent", "1x2 (16x32) Class A", "Green Basket Stack", build_basket_stack_ent),
    ("mo2k-c07-security-gate-eas", "2x3 (32x48) Class C", "EAS Security Gates", build_security_gate_eas),
    ("mo2k-c07-packing-table-mart", "3x2 (48x32) Class A", "Self-Packing Table", build_packing_table_mart),
    ("mo2k-c07-customer-srv-desk", "3x2 (48x32) Class B", "Customer Service Desk", build_customer_srv_desk),
]


def build_preview_sheet(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    cols = 2
    rows = (len(rendered) + cols - 1) // cols
    card_w, card_h = 340, 250
    pad = 16
    header_h = 46
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "Modern Objects 2000 - c07_b03 (Checkout, POS, Kiosk & Carts 10) | 4x + 1x QA Sheet (fable-city locked)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, meta, title, im) in enumerate(rendered):
        r = idx // cols
        c = idx % cols
        cx = pad + c * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        dr.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(42, 40, 56, 255), outline=(92, 100, 128, 255))
        dr.text((cx + 10, cy + 8), f"{idx + 1}. {item_id}", fill=(252, 250, 244, 255), font=font)
        dr.text((cx + 10, cy + 24), f"{title}  [{meta}]", fill=(164, 172, 190, 255), font=font)

        # Checkerboard floor stage for 4x sprite so alpha=0 wire mesh / acrylic cutouts are clearly visible!
        up = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        sx = cx + (card_w - up.width) // 2 - 20
        sy = cy + 48 + (card_h - 58 - up.height) // 2

        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                shade = (68, 66, 82, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (58, 56, 72, 255)
                dr.rectangle([sx + tx, sy + ty, sx + tx + 15, sy + ty + 15], fill=shade)
        dr.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(112, 106, 128, 255))
        sheet.alpha_composite(up, (sx, sy))

        # 1x preview box on right of card
        ox1 = cx + card_w - 56
        oy1 = cy + 60
        dr.text((ox1, oy1 - 14), "1x", fill=(164, 172, 190, 255), font=font)
        dr.rectangle([ox1 - 4, oy1 - 4, ox1 + im.width + 4, oy1 + im.height + 4], fill=(62, 60, 76, 255))
        sheet.alpha_composite(im, (ox1, oy1))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for item_id, meta, title, fn in ITEMS:
        im = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        rendered.append((item_id, meta, title, im))
        print(f"Wrote {out_path.relative_to(ROOT)} ({im.width}x{im.height})")

    build_preview_sheet(rendered)
    print(f"Wrote {PREVIEW_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
