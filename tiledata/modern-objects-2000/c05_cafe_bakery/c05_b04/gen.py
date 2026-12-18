#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for Modern Objects 2,000 — c05_b04.

Batch c05_b04: 카페 카운터·픽업바·POS·키오스크 10종
All pixels strictly locked to harness/object-gen-v2/palettes/fable-city.json,
binary alpha (0 or 255), 0 pure-black pixels, Form-Class A/B 3/4 orthographic view.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
PREVIEW_4X_PATH = Path(__file__).resolve().parent / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = c

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def save(self, item_id: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / f"{item_id}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c05-counter-pos-oak (3x2 = 48x32, Class B)
#    Warm slatted-oak cafe front order counter with slim tablet POS terminal,
#    card reader, tip jar, and pastry jar
# ---------------------------------------------------------------------------
def draw_counter_pos_oak() -> Path:
    c = Canvas(3, 2)
    # Ground cast shadow (top-left light -> right & bottom shadow)
    c.hline(3, 46, 31, R["pavement"][0])
    c.vline(47, 11, 30, R["pavement"][0])
    c.p(46, 31, R["ink"][1])

    # Main counter silhouette (x=1..46, y=8..30) — strict vertical sides
    # 7px deep oak countertop: y=8..14
    c.hline(2, 45, 8, R["wood"][1])  # back rim outline
    c.rect(2, 9, 45, 13, R["cedar"][5])  # warm oak top plane
    # Subtle oak plank grain on top plane
    c.hline(2, 45, 9, R["cedar"][6])
    c.hline(5, 18, 11, R["cedar"][4])
    c.hline(26, 42, 12, R["cedar"][4])
    c.hline(12, 30, 10, R["cream"][4])
    # Front lip highlight (y=14)
    c.hline(2, 45, 14, R["cedar"][6])
    c.hline(3, 24, 14, R["cream"][5])

    # Left & right vertical countertop end caps
    c.vline(1, 9, 15, R["wood"][1])
    c.vline(46, 9, 15, R["wood"][0])

    # Eave shadow beneath overhanging counter lip (y=15..16)
    c.hline(2, 45, 15, R["darkwood"][1])
    c.hline(2, 45, 16, R["wood"][2])

    # Vertical front slatted-oak fascia (x=2..45, y=17..28)
    c.vline(2, 16, 29, R["wood"][1])
    c.vline(45, 16, 29, R["darkwood"][1])
    # Side framing stiles
    c.rect(3, 17, 4, 28, R["cedar"][4])
    c.vline(3, 17, 27, R["cedar"][5])
    c.rect(43, 17, 44, 28, R["wood"][4])

    # Recessed slatted oak vertical ribs (x=5..42, y=17..28)
    c.hline(5, 42, 17, R["wood"][2])
    for x in range(5, 43):
        phase = (x - 5) % 3
        if phase == 0:
            # Sunlit left edge of slat
            c.vline(x, 18, 25, R["cedar"][5])
            c.vline(x, 26, 27, R["cedar"][4])
        elif phase == 1:
            # Mid body of slat
            c.vline(x, 18, 24, R["cedar"][4])
            c.vline(x, 25, 27, R["wood"][4])
        else:
            # Deep vertical groove between slats
            c.vline(x, 18, 27, R["darkwood"][2])
    # Lower horizontal oak rail & recessed black kickplate
    c.hline(3, 44, 28, R["wood"][3])
    c.rect(2, 29, 45, 30, R["kuro"][1])
    c.hline(3, 44, 29, R["kuro"][0])

    # --- Upper Countertop Props (Class B slim POS + cafe items) ---

    # 1) Wooden QR / Wi-Fi mini stand (x=4..8, y=6..12)
    c.rect(4, 10, 8, 12, R["wood"][3])
    c.hline(4, 8, 10, R["cedar"][5])
    c.rect(5, 6, 7, 9, R["white"][6])
    c.vline(4, 6, 9, R["coolwhite"][3])
    c.vline(8, 6, 9, R["coolwhite"][2])
    c.hline(5, 7, 5, R["coolwhite"][4])
    c.p(5, 7, R["kuro"][2])
    c.p(7, 7, R["kuro"][2])
    c.p(6, 8, R["kuro"][2])
    c.p(5, 9, R["teal"][3])

    # 2) Customer IC/NFC card reader (x=10..14, y=7..12)
    c.hline(11, 15, 12, R["cedar"][3])  # small contact shadow
    c.box(10, 7, 14, 12, R["kuro"][0], R["kuro"][2])
    c.rect(11, 8, 13, 9, R["teal"][4])  # glowing tap screen
    c.p(11, 8, R["teal"][5])
    c.p(11, 10, R["green"][4])
    c.p(12, 10, R["yellow"][4])
    c.p(13, 10, R["red"][3])
    c.hline(11, 13, 11, R["kuro"][0])  # card slot

    # 3) Slim Tablet POS Terminal on sleek stand (x=17..27, y=2..12) — Class B 1px slim bezel!
    # Stand base on counter
    c.rect(20, 11, 24, 12, R["steel"][3])
    c.hline(20, 24, 11, R["steel"][5])
    c.vline(22, 9, 11, R["steel"][2])
    c.p(25, 12, R["cedar"][3])
    # Slim tablet frame (x=17..27, y=2..9) — 1px dark bezel, NO 5px boxy CRT top!
    c.box(17, 2, 27, 9, R["kuro"][1], R["coolwhite"][5])
    c.hline(18, 26, 2, R["kuro"][3])  # thin 1px top bezel highlight
    # POS Order UI inside screen (x=18..26, y=3..8)
    c.hline(18, 26, 3, R["navy"][2])  # POS top status bar
    # Menu item tiles on left (x=18..23, y=4..8)
    c.rect(18, 4, 19, 5, R["orange"][4])
    c.rect(20, 4, 21, 5, R["green"][4])
    c.rect(22, 4, 23, 5, R["blue"][4])
    c.rect(18, 6, 19, 7, R["pink"][4])
    c.rect(20, 6, 21, 7, R["cedar"][4])
    c.rect(22, 6, 23, 7, R["yellow"][4])
    # Receipt column & charge button on right (x=24..26, y=4..8)
    c.rect(24, 4, 26, 6, R["white"][6])
    c.hline(24, 25, 5, R["coolwhite"][2])
    c.rect(24, 7, 26, 8, R["teal"][3])

    # 4) Clear Glass Tip Jar with bills & coins (x=30..34, y=5..12)
    c.hline(31, 35, 12, R["cedar"][3])
    c.hline(31, 33, 5, R["wood"][2])  # cork/rim top
    c.box(30, 6, 34, 11, R["glass"][3], R["glass"][5])
    c.vline(31, 7, 10, R["glass"][6])  # glass highlight
    c.p(32, 9, R["green"][3])  # folded bill
    c.p(32, 8, R["green"][4])
    c.p(33, 10, R["yellow"][4])  # coin
    c.p(31, 10, R["orange"][4])

    # 5) Glass Apothecary Cookie / Pastry Cloche Jar (x=37..43, y=3..12)
    c.hline(38, 44, 12, R["cedar"][3])
    # Wooden cloche base
    c.hline(37, 43, 11, R["wood"][2])
    c.hline(37, 43, 10, R["cedar"][4])
    # Glass dome (x=37..43, y=4..9) + knob (x=40, y=3)
    c.p(40, 3, R["glass"][4])
    c.hline(38, 42, 4, R["glass"][3])
    c.vline(37, 5, 9, R["glass"][3])
    c.vline(43, 5, 9, R["glass"][2])
    c.rect(38, 5, 42, 9, R["glass"][5])
    # Cookies stacked inside
    c.rect(38, 8, 40, 9, R["orange"][4])
    c.rect(40, 7, 42, 9, R["floorwood"][4])
    c.rect(39, 6, 41, 7, R["cedar"][5])
    c.p(39, 8, R["darkwood"][2])  # chocolate chips
    c.p(41, 8, R["darkwood"][2])
    c.p(40, 6, R["darkwood"][2])
    # Specular glass shine
    c.vline(38, 5, 7, R["white"][6])
    c.p(39, 5, R["glass"][6])

    return c.save("mo2k-c05-counter-pos-oak")


# ---------------------------------------------------------------------------
# 2. mo2k-c05-counter-pickup (3x2 = 48x32, Class A)
#    Clean terrazzo-top cafe pickup bar with two iced lattes,
#    hot takeaway cups on wooden coaster, and bell
# ---------------------------------------------------------------------------
def draw_counter_pickup() -> Path:
    c = Canvas(3, 2)
    # Cast shadow
    c.hline(3, 46, 31, R["pavement"][0])
    c.vline(47, 11, 30, R["pavement"][0])
    c.p(46, 31, R["ink"][1])

    # 8px deep Terrazzo Countertop (x=1..46, y=8..15)
    c.hline(2, 45, 8, R["stone"][2])
    c.rect(2, 9, 45, 14, R["cream"][5])
    c.hline(2, 45, 9, R["white"][6])
    # Terrazzo mineral speckles across flat top plane
    specks = [
        (4, 10, R["rooftile"][4]), (9, 13, R["teal"][3]), (14, 10, R["stone"][3]),
        (21, 13, R["cedar"][4]), (23, 10, R["rooftile"][3]), (29, 13, R["midori"][4]),
        (35, 10, R["orange"][3]), (37, 12, R["stone"][3]), (44, 11, R["teal"][3]),
        (43, 13, R["rooftile"][4]), (19, 11, R["stone"][4]), (33, 14, R["cedar"][4]),
    ]
    for sx, sy, sc in specks:
        c.p(sx, sy, sc)
    # Front terrazzo bullnose edge (y=15)
    c.hline(2, 45, 15, R["white"][6])
    c.hline(26, 45, 15, R["cream"][6])
    c.vline(1, 9, 16, R["stone"][1])
    c.vline(46, 9, 16, R["stone"][0])

    # Eave shadow beneath terrazzo overhang (y=16..17)
    c.hline(2, 45, 16, R["midori"][0])
    c.hline(2, 45, 17, R["midori"][1])

    # Front Fascia: Trendy Sage-Green Vertical Kitkat Tiles + Oak Trim (y=18..28)
    c.vline(2, 16, 29, R["wood"][1])
    c.vline(45, 16, 29, R["darkwood"][1])
    # Oak border frame
    c.rect(3, 18, 4, 28, R["cedar"][4])
    c.rect(43, 18, 44, 28, R["wood"][4])
    c.hline(3, 44, 28, R["cedar"][3])

    # Vertical sage ceramic tiles (x=5..42, y=18..27)
    for x in range(5, 43):
        if (x - 5) % 3 == 2:
            c.vline(x, 18, 27, R["midori"][1])  # grout joint
        elif (x - 5) % 3 == 0:
            c.vline(x, 18, 23, R["midori"][4])
            c.vline(x, 24, 27, R["midori"][3])
        else:
            c.vline(x, 18, 24, R["midori"][3])
            c.vline(x, 25, 27, R["midori"][2])
    # Subtle horizontal tile course seam at y=23
    for x in range(5, 43):
        if (x - 5) % 3 != 2:
            c.p(x, 23, R["midori"][2])

    # "PICK UP" wooden/brass sign plaque on front fascia (x=19..28, y=20..24)
    c.box(19, 20, 28, 24, R["wood"][1], R["darkwood"][2])
    for lx in (21, 23, 25, 26):
        c.vline(lx, 21, 23, R["cream"][5])
    c.p(22, 21, R["yellow"][4])

    # Recessed kickplate (y=29..30)
    c.rect(2, 29, 45, 30, R["kuro"][1])
    c.hline(3, 44, 29, R["kuro"][0])

    # --- Props on Terrazzo Pickup Bar ---

    # 1) Oak pickup mat holding Two Layered Iced Lattes (x=5..19, y=10..13)
    c.box(5, 10, 19, 13, R["wood"][2], R["cedar"][4])
    c.hline(6, 18, 11, R["cedar"][5])

    def draw_iced_latte(cx: int) -> None:
        # Green straw rising at angle/vertical
        c.p(cx + 1, 1, R["green"][4])
        c.p(cx + 1, 2, R["green"][3])
        # Clear dome lid (y=3..5)
        c.hline(cx - 1, cx + 2, 3, R["glass"][4])
        c.rect(cx - 2, 4, cx + 2, 5, R["glass"][6])
        c.vline(cx - 2, 4, 5, R["glass"][3])
        c.vline(cx + 2, 4, 5, R["glass"][3])
        c.hline(cx - 2, cx + 2, 5, R["white"][6])  # lid snap rim
        # Espresso top layer (y=6..8) + milk bottom layer (y=9..11)
        c.vline(cx - 2, 6, 11, R["wood"][2])
        c.vline(cx + 2, 6, 11, R["glass"][3])
        c.rect(cx - 1, 6, cx + 1, 7, R["floorwood"][2])  # rich espresso
        c.p(cx - 1, 6, R["white"][5])  # ice cube shine
        c.p(cx, 8, R["cedar"][4])  # marbling swirl
        c.p(cx + 1, 8, R["cream"][5])
        c.p(cx - 1, 8, R["floorwood"][3])
        c.rect(cx - 1, 9, cx + 1, 11, R["cream"][6])  # cold milk
        c.p(cx + 1, 10, R["cream"][4])
        c.hline(cx - 1, cx + 1, 12, R["glass"][3])

    draw_iced_latte(8)
    draw_iced_latte(15)

    # 2) Two Hot Takeaway Cups with Kraft Sleeves on wooden coasters (x=23..35)
    def draw_hot_cup(cx: int, cup_col: tuple[int, int, int, int]) -> None:
        # Round oak coaster on terrazzo
        c.hline(cx - 2, cx + 2, 12, R["wood"][3])
        c.hline(cx - 2, cx + 2, 11, R["cedar"][5])
        # White sipping lid (y=4..5, 5px wide rim)
        c.hline(cx - 2, cx + 2, 4, R["white"][6])
        c.hline(cx - 2, cx + 2, 5, R["coolwhite"][3])
        c.p(cx - 1, 4, R["kuro"][2])  # sip hole
        # Clean tapered cup body (x=cx-2..cx+2 at y=6..9, cx-1..cx+1 at y=10..11)
        c.hline(cx - 1, cx + 1, 6, cup_col)
        c.p(cx - 2, 6, R["coolwhite"][3])
        c.p(cx + 2, 6, R["stone"][3])
        # Kraft corrugated sleeve (y=7..9)
        c.rect(cx - 2, 7, cx + 2, 9, R["cedar"][4])
        c.vline(cx - 2, 7, 9, R["wood"][3])
        c.vline(cx - 1, 7, 9, R["cedar"][5])
        c.vline(cx + 2, 7, 9, R["wood"][2])
        # Cup lower wall (y=10..11)
        c.hline(cx - 1, cx + 1, 10, cup_col)
        c.p(cx + 1, 10, R["coolwhite"][3])
        c.hline(cx - 1, cx + 1, 11, R["stone"][3])

    draw_hot_cup(25, R["white"][5])
    draw_hot_cup(32, R["pink"][4])

    # 3) Classic Chrome Service Call Bell (x=39..43, y=7..12)
    c.p(41, 7, R["yellow"][4])  # top ringer button
    c.hline(40, 42, 8, R["steel"][5])
    c.hline(39, 43, 9, R["steel"][5])
    c.hline(39, 43, 10, R["steel"][4])
    c.p(40, 8, R["white"][6])  # specular dome highlight
    c.p(40, 9, R["white"][6])
    c.p(43, 10, R["steel"][2])
    c.hline(39, 43, 11, R["kuro"][2])  # black bell base
    c.hline(40, 44, 12, R["stone"][3])  # shadow on terrazzo

    return c.save("mo2k-c05-counter-pickup")


# ---------------------------------------------------------------------------
# 3. mo2k-c05-counter-corner-cf (2x2 = 32x32, Class A)
#    Corner espresso-bar counter joining front tile fascia with brushed steel
#    worktop and knock-box (Strict 3/4 L-shape, NO diagonal iso walls!)
# ---------------------------------------------------------------------------
def draw_counter_corner_cf() -> Path:
    c = Canvas(2, 2)
    # Cast shadow on floor (L-footprint)
    c.hline(3, 30, 31, R["pavement"][0])
    c.vline(31, 10, 30, R["pavement"][0])
    c.vline(19, 1, 8, R["pavement"][0])
    c.p(30, 31, R["ink"][1])

    # L-shape Top Geometry (Strict 3/4 Orthographic — vertical & horizontal edges only):
    # Back-left vertical return wing: x=1..18, y=0..9
    # Front horizontal main wing:     x=1..30, y=8..16 (8px deep 3/4 countertop)
    c.hline(1, 18, 0, R["wood"][1])
    c.vline(1, 0, 16, R["wood"][1])
    c.vline(18, 0, 8, R["steel"][1])
    c.hline(18, 30, 8, R["steel"][1])
    c.vline(30, 8, 16, R["wood"][0])

    # Seamless L-shaped Brushed Stainless Barista Worktop (inner side of L)
    c.rect(6, 1, 17, 13, R["steel"][4])
    c.rect(6, 9, 29, 13, R["steel"][4])
    # Brushed steel sheen & inner rim highlights across L-surface
    c.hline(6, 17, 1, R["steel"][5])
    c.hline(18, 29, 9, R["steel"][5])
    c.hline(7, 16, 7, R["steel"][5])
    c.hline(14, 28, 11, R["steel"][5])
    c.hline(19, 27, 12, R["steel"][6])
    c.vline(17, 2, 8, R["steel"][3])

    # Continuous L-shaped Raised Oak Customer Ledge wrapping outer left & front!
    c.rect(2, 1, 5, 15, R["cedar"][5])
    c.vline(2, 1, 15, R["cedar"][6])
    c.vline(5, 1, 13, R["wood"][3])
    c.vline(6, 2, 13, R["steel"][2])  # crisp step-down shadow from oak ledge onto steel
    c.rect(2, 14, 29, 15, R["cedar"][5])
    c.hline(2, 29, 15, R["cedar"][6])
    c.hline(6, 29, 13, R["steel"][3])

    # Compact Recessed Stainless Knock-Box Pit set flush in back-left steel wing (x=8..14, y=2..6)
    c.box(8, 2, 14, 6, R["steel"][2], R["darkwood"][1])
    c.p(10, 3, R["wood"][2])  # spent espresso puck grounds
    c.p(12, 5, R["floorwood"][1])
    c.hline(9, 13, 4, R["kuro"][3])  # rubber knock bar across pit
    c.p(10, 4, R["steel"][5])

    # Barista Portafilter resting flat on steel deck below knock-box (x=8..15, y=8..9)
    c.rect(8, 8, 10, 9, R["steel"][5])
    c.p(9, 8, R["wood"][2])  # basket
    c.hline(11, 15, 8, R["darkwood"][2])  # walnut portafilter handle
    c.hline(11, 14, 9, R["steel"][2])

    # Folded Teal Microfiber Barista Cloth (x=9..13, y=11..12)
    c.rect(9, 11, 13, 12, R["teal"][3])
    c.hline(9, 12, 11, R["teal"][4])

    # Black Silicone Tamp Mat + Espresso Tamper + Milk Pitcher on right arm
    c.rect(17, 10, 22, 12, R["kuro"][2])
    c.hline(18, 20, 11, R["steel"][5])
    c.vline(19, 8, 10, R["darkwood"][3])
    c.hline(18, 20, 8, R["cedar"][5])

    # Brushed Steel Steaming Pitcher (x=24..27, y=7..12)
    c.box(24, 8, 27, 12, R["steel"][2], R["steel"][5])
    c.vline(25, 8, 11, R["white"][6])
    c.hline(24, 26, 7, R["kuro"][1])
    c.p(25, 7, R["white"][6])
    c.vline(28, 9, 10, R["steel"][3])

    # Front Fascia under horizontal wing (x=1..30, y=16..30) — matches pickup bar!
    c.hline(2, 29, 16, R["darkwood"][1])  # eave shadow
    c.hline(2, 29, 17, R["midori"][1])
    c.vline(1, 16, 29, R["wood"][1])
    c.vline(30, 16, 29, R["darkwood"][1])

    # Oak corner pillar (x=2..5) & right stile (x=28..29)
    c.rect(2, 17, 5, 28, R["cedar"][4])
    c.vline(2, 17, 28, R["cedar"][5])
    c.vline(5, 17, 28, R["wood"][3])
    c.rect(28, 17, 29, 28, R["wood"][4])
    c.hline(2, 29, 28, R["cedar"][3])

    # Vertical sage-green ceramic kitkat tiles (x=6..27, y=18..27)
    for x in range(6, 28):
        if (x - 6) % 3 == 2:
            c.vline(x, 18, 27, R["midori"][1])
        elif (x - 6) % 3 == 0:
            c.vline(x, 18, 23, R["midori"][4])
            c.vline(x, 24, 27, R["midori"][3])
        else:
            c.vline(x, 18, 24, R["midori"][3])
            c.vline(x, 25, 27, R["midori"][2])
        if (x - 6) % 3 != 2:
            c.p(x, 23, R["midori"][2])

    # Recessed toe-kick (y=29..30)
    c.rect(2, 29, 29, 30, R["kuro"][1])
    c.hline(3, 28, 29, R["kuro"][0])

    return c.save("mo2k-c05-counter-corner-cf")


# ---------------------------------------------------------------------------
# 4. mo2k-c05-condiment-station (2x2 = 32x32, Class A)
#    Cafe self-service wood console with chilled water pitcher, paper cups,
#    straw/lid towers, napkins, and trash chute
# ---------------------------------------------------------------------------
def draw_condiment_station() -> Path:
    c = Canvas(2, 2)
    # Cast shadow
    c.hline(3, 29, 31, R["pavement"][0])
    c.vline(30, 9, 30, R["pavement"][0])
    c.p(29, 31, R["ink"][1])

    # Raised wooden backsplash rail (x=2..29, y=5..6)
    c.hline(2, 29, 5, R["wood"][1])
    c.hline(3, 28, 6, R["cedar"][5])
    c.vline(2, 5, 29, R["wood"][1])
    c.vline(29, 5, 29, R["darkwood"][1])

    # 7px deep wipe-clean cream/oak countertop (y=7..13) + 1px front lip (y=14)
    c.rect(3, 7, 28, 13, R["cream"][5])
    c.hline(3, 28, 7, R["cream"][3])
    c.hline(3, 28, 13, R["white"][6])
    c.hline(2, 29, 14, R["cedar"][5])  # oak front bullnose trim

    # Circular stainless trash drop hole on front-right of countertop (x=22..27, y=9..12)
    c.rect(22, 9, 27, 12, R["steel"][4])
    c.hline(23, 26, 9, R["steel"][5])
    c.rect(23, 10, 26, 11, R["kuro"][0])  # dark chute opening
    c.hline(23, 26, 12, R["steel"][5])

    # Eave shadow (y=15)
    c.hline(3, 28, 15, R["darkwood"][1])

    # Front oak cabinet body (x=3..28, y=16..28) — two doors
    c.rect(3, 16, 28, 28, R["cedar"][4])
    c.vline(3, 16, 28, R["cedar"][5])
    c.vline(15, 16, 28, R["wood"][2])  # center door split
    c.vline(16, 16, 28, R["cedar"][5])
    c.hline(3, 28, 28, R["wood"][3])

    # Left storage cabinet door panel (x=5..13, y=18..26)
    c.box(5, 18, 13, 26, R["wood"][3], R["cedar"][3])
    c.vline(12, 20, 22, R["yellow"][4])  # brass handle

    # Right waste cabinet door with stainless swing flap & recycle badge (x=18..26, y=17..26)
    c.box(18, 17, 26, 22, R["steel"][2], R["steel"][4])
    c.hline(19, 25, 18, R["steel"][6])
    c.rect(21, 19, 23, 20, R["green"][3])  # green eco badge
    c.p(22, 19, R["white"][6])
    c.box(18, 23, 26, 27, R["wood"][3], R["cedar"][3])

    # Kickplate (y=29..30)
    c.rect(2, 29, 29, 30, R["kuro"][1])

    # --- Self-Service Props on Countertop ---

    # 1) Chilled Glass Lemon-Water Pitcher (x=4..9, y=2..12)
    c.hline(5, 8, 2, R["steel"][5])  # steel pitcher lid
    c.p(4, 3, R["steel"][4])  # pour spout
    c.box(5, 3, 8, 11, R["glass"][3], R["glass"][5])
    c.vline(5, 4, 10, R["glass"][6])
    # Chilled water level + bright lemon slice floating inside
    c.rect(6, 5, 7, 10, R["glass"][4])
    c.p(6, 6, R["white"][6])  # ice cube
    c.p(6, 8, R["yellow"][5])  # lemon slice
    c.p(7, 8, R["yellow"][4])
    c.p(7, 9, R["orange"][4])
    # Handle on right (x=9, y=4..8)
    c.vline(9, 4, 8, R["glass"][3])
    c.p(8, 12, R["cream"][3])

    # 2) Inverted White Paper Water-Cup Stack (x=11..13, y=5..12)
    c.box(11, 5, 13, 11, R["coolwhite"][2], R["white"][6])
    c.hline(11, 13, 5, R["white"][5])
    c.hline(11, 13, 7, R["coolwhite"][3])
    c.hline(11, 13, 9, R["coolwhite"][3])
    c.hline(11, 13, 11, R["coolwhite"][2])

    # 3) Straw & Stirrer Organizer Tower (x=15..19, y=1..11)
    # Straws sticking out at top (y=1..4)
    c.vline(16, 1, 4, R["green"][4])
    c.vline(17, 2, 4, R["white"][6])
    c.p(17, 3, R["orange"][4])
    c.vline(18, 1, 4, R["cedar"][5])  # wooden stir sticks
    # Matte-black holder box (y=5..11)
    c.box(15, 5, 19, 11, R["kuro"][0], R["kuro"][2])
    c.hline(16, 18, 5, R["kuro"][4])  # 3/4 rim
    c.hline(16, 18, 8, R["white"][5])  # label band

    # 4) Napkin Dispenser (x=21..26, y=3..8, behind trash chute)
    c.box(21, 4, 26, 8, R["steel"][2], R["steel"][5])
    c.rect(22, 3, 25, 5, R["cream"][6])  # folded kraft/cream napkins sticking up
    c.hline(22, 25, 3, R["cedar"][6])

    return c.save("mo2k-c05-condiment-station")


# ---------------------------------------------------------------------------
# 5. mo2k-c05-kiosk-order-cafe (1x3 = 16x48, Class B)
#    Sleek white-and-oak freestanding touch-screen cafe order kiosk displaying
#    colorful drink menu and card slot
# ---------------------------------------------------------------------------
def draw_kiosk_order_cafe() -> Path:
    c = Canvas(1, 3)
    # Floor drop shadow
    c.hline(2, 14, 47, R["pavement"][0])
    c.vline(15, 43, 46, R["pavement"][0])
    c.vline(14, 6, 42, R["pavement"][1])

    # Class B Slim Top Cap (x=2..13, y=2..4) — 2px top thickness, NOT a bulky 6px hood!
    c.hline(3, 12, 2, R["steel"][2])
    c.hline(2, 13, 3, R["white"][6])
    c.hline(2, 13, 4, R["coolwhite"][4])

    # Upper White & Oak Display Enclosure (x=2..13, y=4..25)
    c.vline(2, 3, 26, R["steel"][2])
    c.vline(13, 3, 26, R["steel"][1])
    # Warm oak side accent strips visible along bezel
    c.vline(3, 5, 24, R["white"][5])
    c.vline(12, 5, 24, R["coolwhite"][3])

    # Large Vertical Touchscreen (x=3..12, y=5..24) — 1px dark screen bezel
    c.box(3, 5, 12, 24, R["kuro"][1], R["white"][6])

    # Screen Header Banner (x=4..11, y=6..8) — specialty cafe dark green + logo
    c.rect(4, 6, 11, 8, R["midori"][2])
    c.hline(5, 8, 7, R["cream"][6])
    c.p(10, 7, R["orange"][4])  # tiny cup emblem

    # Category Tabs (y=9)
    c.rect(4, 9, 6, 9, R["orange"][4])
    c.rect(7, 9, 9, 9, R["coolwhite"][3])
    c.rect(10, 9, 11, 9, R["coolwhite"][3])

    # 2x3 Grid of Colorful Drink & Bakery Menu Cards (x=4..11, y=10..20)
    # Row 1 (y=11..13): Iced Latte & Strawberry Latte
    c.rect(5, 11, 6, 12, R["cedar"][4])
    c.p(5, 11, R["cream"][6])
    c.hline(5, 6, 13, R["coolwhite"][2])

    c.rect(9, 11, 10, 12, R["pink"][4])
    c.p(9, 11, R["white"][6])
    c.hline(9, 10, 13, R["coolwhite"][2])

    # Row 2 (y=15..17): Matcha Latte & Orange Ade
    c.rect(5, 15, 6, 16, R["green"][4])
    c.p(5, 15, R["green"][5])
    c.hline(5, 6, 17, R["coolwhite"][2])

    c.rect(9, 15, 10, 16, R["orange"][4])
    c.p(9, 15, R["yellow"][5])
    c.hline(9, 10, 17, R["coolwhite"][2])

    # Row 3 (y=18..20): Americano & Croissant
    c.rect(5, 18, 6, 19, R["wood"][2])
    c.hline(5, 6, 20, R["coolwhite"][2])

    c.rect(9, 18, 10, 19, R["yellow"][4])
    c.hline(9, 10, 20, R["coolwhite"][2])

    # Bottom Checkout / Order Bar (x=4..11, y=21..23)
    c.hline(4, 11, 21, R["coolwhite"][4])
    c.rect(4, 22, 6, 23, R["coolwhite"][3])
    c.rect(7, 22, 11, 23, R["teal"][3])  # vibrant PAY button
    c.hline(8, 10, 22, R["white"][6])

    # Payment & Receipt Shelf Module (x=2..13, y=25..31) — 2px 3/4 protruding oak ledge!
    c.hline(2, 13, 25, R["cedar"][6])
    c.hline(2, 13, 26, R["cedar"][4])
    c.rect(2, 27, 13, 31, R["coolwhite"][4])
    c.vline(2, 25, 31, R["wood"][2])
    c.vline(13, 25, 31, R["steel"][1])
    # Receipt printer slot on left (x=4..7, y=28..30) with white receipt tongue
    c.hline(4, 7, 28, R["kuro"][0])
    c.rect(5, 29, 6, 30, R["white"][6])
    # Card reader & glowing NFC tap pad on right (x=9..11, y=27..30)
    c.rect(9, 27, 11, 30, R["kuro"][2])
    c.hline(9, 11, 28, R["blue"][4])  # NFC tap light
    c.hline(9, 11, 30, R["kuro"][0])  # IC card slot
    c.p(10, 27, R["green"][4])

    # Lower Slatted-Oak & White Pedestal Column (x=3..12, y=32..41)
    c.hline(3, 12, 32, R["wood"][2])  # shadow under payment module
    c.vline(3, 32, 41, R["steel"][2])
    c.vline(12, 32, 41, R["steel"][1])
    c.vline(4, 33, 41, R["white"][5])
    c.vline(11, 33, 41, R["coolwhite"][3])
    # Warm vertical oak slats in center (x=5..10, y=33..41)
    for x in range(5, 11):
        col = R["cedar"][5] if x % 2 == 1 else R["cedar"][3]
        c.vline(x, 33, 41, col)

    # Heavy 3/4 Floor Base Plate (x=1..14, y=42..46) — 3px visible 3/4 top surface!
    c.hline(2, 13, 42, R["steel"][3])
    c.rect(2, 43, 13, 44, R["coolwhite"][4])
    c.hline(2, 13, 43, R["white"][5])
    c.hline(2, 13, 45, R["steel"][3])  # front edge thickness
    c.hline(1, 14, 46, R["steel"][1])  # bottom rim
    c.vline(1, 43, 46, R["steel"][2])
    c.vline(14, 43, 46, R["steel"][1])

    return c.save("mo2k-c05-kiosk-order-cafe")


# ---------------------------------------------------------------------------
# 6. mo2k-c05-tray-return-cab (2x2 = 32x32, Class A)
#    Cafe self-return cabinet with top tray stack, ice-dump sink hole,
#    and dual cup/trash chute doors
# ---------------------------------------------------------------------------
def draw_tray_return_cab() -> Path:
    c = Canvas(2, 2)
    # Cast shadow
    c.hline(3, 29, 31, R["pavement"][0])
    c.vline(30, 8, 30, R["pavement"][0])
    c.p(29, 31, R["ink"][1])

    # Back & side guard rail around top (x=2..29, y=4..6)
    c.hline(2, 29, 4, R["wood"][1])
    c.hline(3, 28, 5, R["cedar"][5])
    c.vline(2, 4, 29, R["wood"][1])
    c.vline(29, 4, 29, R["darkwood"][1])

    # 8px deep Brushed-Steel & Oak Top Deck (y=6..13) + 1px front lip (y=14)
    c.rect(3, 6, 28, 13, R["steel"][5])
    c.hline(3, 28, 6, R["steel"][3])
    c.hline(3, 28, 13, R["steel"][6])
    c.hline(2, 29, 14, R["cedar"][6])  # oak bullnose front edge

    # 1) Stack of Returned Wooden Cafe Trays on left of top deck (x=4..15, y=3..12)
    # Stacked tray rims (3 trays stacked vertically)
    c.rect(4, 9, 15, 12, R["wood"][3])
    c.hline(4, 15, 10, R["cedar"][4])
    c.hline(4, 15, 12, R["wood"][1])
    # Top tray in 3/4 view (x=4..15, y=3..9): visible rim + recessed inner bed!
    c.box(4, 3, 15, 9, R["wood"][2], R["cedar"][4])
    c.hline(5, 14, 4, R["wood"][3])  # inner back shadow of tray rim
    c.rect(5, 5, 14, 8, R["cedar"][5])  # inner flat bed of top tray
    c.hline(4, 15, 9, R["cedar"][6])  # sunlit front rim of top tray
    # Small crumpled white paper napkin left on top tray for lived-in storytelling!
    c.rect(10, 6, 12, 7, R["white"][6])
    c.p(12, 7, R["coolwhite"][3])

    # 2) Stainless Ice / Liquid Dump Sink Basin on right of top deck (x=18..27, y=7..12)
    c.box(18, 7, 27, 12, R["steel"][3], R["steel"][1])
    c.hline(19, 26, 8, R["kuro"][1])  # inner sink wall shadow
    c.rect(19, 9, 26, 11, R["steel"][2])  # perforated strainer plate
    c.p(22, 10, R["kuro"][0])  # central drain hole
    c.p(23, 10, R["kuro"][0])
    # Tiny melting ice cubes in dump sink
    c.p(20, 9, R["glass"][6])
    c.p(25, 10, R["white"][6])
    c.p(21, 11, R["glass"][5])

    # Eave shadow beneath countertop (y=15)
    c.hline(3, 28, 15, R["darkwood"][1])

    # Front Oak Cabinet Body (x=3..28, y=16..28)
    c.rect(3, 16, 28, 28, R["cedar"][4])
    c.vline(3, 16, 28, R["cedar"][5])
    c.vline(15, 16, 28, R["wood"][2])
    c.vline(16, 16, 28, R["cedar"][5])
    c.hline(3, 28, 28, R["wood"][3])

    # Left Upper: Dual Circular Cup-Return Chutes (x=5..14, y=17..22)
    c.box(4, 17, 14, 22, R["steel"][2], R["steel"][4])
    # Two round cup drop holes
    c.rect(6, 18, 8, 20, R["kuro"][0])
    c.hline(6, 8, 21, R["steel"][6])
    c.rect(10, 18, 12, 20, R["kuro"][0])
    c.hline(10, 12, 21, R["steel"][6])

    # Right Upper: Swinging Stainless Trash Flap Door (x=17..27, y=17..22)
    c.box(17, 17, 27, 22, R["steel"][2], R["steel"][5])
    c.hline(18, 26, 18, R["white"][6])
    c.rect(20, 19, 24, 20, R["midori"][3])  # green waste label

    # Lower Collection Bin Doors (y=23..27)
    c.box(4, 23, 14, 27, R["wood"][3], R["cedar"][3])
    c.box(17, 23, 27, 27, R["wood"][3], R["cedar"][3])
    c.hline(11, 13, 25, R["kuro"][2])
    c.hline(18, 20, 25, R["kuro"][2])

    # Kickplate (y=29..30)
    c.rect(2, 29, 29, 30, R["kuro"][1])

    return c.save("mo2k-c05-tray-return-cab")


# ---------------------------------------------------------------------------
# 7. mo2k-c05-cup-dispenser-bar (2x1 = 32x16, Class A)
#    Matte-black countertop organizer holding 4 neat vertical stacks of
#    iced cups, kraft sleeves, and dome lids
# ---------------------------------------------------------------------------
def draw_cup_dispenser_bar() -> Path:
    c = Canvas(2, 1)
    # Countertop drop shadow
    c.hline(3, 29, 15, R["pavement"][0])
    c.vline(30, 8, 14, R["pavement"][0])

    # Matte-Black 4-Bay Organizer Box (x=2..29, y=6..14)
    # 4px visible 3/4 top deck: y=6..9 + 1px front lip: y=10 + 4px front wall: y=11..14
    c.hline(2, 29, 6, R["kuro"][0])
    c.rect(3, 7, 28, 9, R["kuro"][2])  # top deck wells
    c.hline(2, 29, 10, R["kuro"][4])  # sunlit 3/4 front edge of organizer
    # Dividers between the 4 wells on top deck
    for dx in (9, 15, 16, 22):
        c.vline(dx, 6, 10, R["kuro"][3])
    # Front face of matte-black box (y=11..14)
    c.rect(2, 11, 29, 14, R["kuro"][1])
    c.vline(2, 6, 14, R["kuro"][0])
    c.vline(29, 6, 14, R["kuro"][0])
    c.hline(2, 29, 14, R["kuro"][0])
    # Small neat silver/cream category badges on front wall
    for lx in (5, 11, 18, 24):
        c.hline(lx, lx + 2, 12, R["coolwhite"][4])

    # --- 4 Cylindrical Vertical Stacks with Crisp 3/4 Elliptical Caps ---

    # Stack 1 (x=4..8, y=1..9): Clear Iced PET Cups
    c.hline(5, 7, 1, R["glass"][4])
    c.hline(4, 8, 2, R["glass"][6])  # 3px 3/4 ellipse cap (y=1..3)
    c.hline(5, 7, 2, R["glass"][3])  # hollow inner cup opening
    c.hline(4, 8, 3, R["white"][6])
    for sy in range(4, 10):
        col = R["glass"][6] if sy % 2 == 1 else R["glass"][4]
        c.hline(4, 8, sy, col)
        c.p(4, sy, R["glass"][3])
        c.p(8, sy, R["glass"][2])

    # Stack 2 (x=10..14, y=1..9): White Hot Paper Cups (inverted stack)
    c.hline(11, 13, 1, R["coolwhite"][3])
    c.hline(10, 14, 2, R["white"][6])  # 3/4 round base cap
    c.hline(10, 14, 3, R["white"][5])
    c.hline(11, 13, 2, R["coolwhite"][4])
    for sy in range(4, 10):
        col = R["white"][6] if sy % 2 == 1 else R["coolwhite"][3]
        c.hline(10, 14, sy, col)
        c.p(14, sy, R["coolwhite"][2])

    # Stack 3 (x=17..21, y=2..9): Kraft Cardboard Sleeves
    c.hline(18, 20, 2, R["wood"][2])
    c.hline(17, 21, 3, R["cedar"][6])
    c.hline(18, 20, 3, R["darkwood"][1])  # hollow sleeve center
    c.hline(17, 21, 4, R["cedar"][5])
    for sy in range(5, 10):
        col = R["cedar"][5] if sy % 2 == 0 else R["wood"][4]
        c.hline(17, 21, sy, col)
        c.p(17, sy, R["cedar"][6])
        c.p(21, sy, R["wood"][2])

    # Stack 4 (x=23..27, y=1..9): Glossy Clear Dome Lids
    c.hline(24, 26, 1, R["white"][6])  # dome sipper top
    c.hline(23, 27, 2, R["glass"][6])
    c.hline(23, 27, 3, R["coolwhite"][5])
    for sy in range(4, 10):
        col = R["white"][6] if sy % 2 == 0 else R["glass"][4]
        c.hline(23, 27, sy, col)
        c.p(23, sy, R["glass"][5])
        c.p(27, sy, R["coolwhite"][2])

    return c.save("mo2k-c05-cup-dispenser-bar")


# ---------------------------------------------------------------------------
# 8. mo2k-c05-menu-board-wood (3x2 = 48x32, Class B slim)
#    Warm oak wall-mounted cafe letterboard menu with crisp cream menu lines
#    and coffee icons (Class B slim — 2px top frame + bottom mini ledge)
# ---------------------------------------------------------------------------
def draw_menu_board_wood() -> Path:
    c = Canvas(3, 2)
    # Wall cast shadow (right & bottom)
    c.hline(4, 46, 29, R["pavement"][1])
    c.vline(46, 5, 29, R["pavement"][1])

    # 3 Brass/Iron Wall Hanging Brackets at top (y=1..3)
    for bx in (9, 23, 38):
        c.rect(bx, 1, bx + 1, 3, R["kuro"][2])
        c.p(bx, 2, R["yellow"][4])  # brass screw head

    # Class B Slim 2px 3/4 Top Frame Thickness (x=2..45, y=3..4)
    c.hline(2, 45, 3, R["wood"][1])
    c.hline(2, 45, 4, R["cedar"][6])

    # Outer Warm Oak Frame (x=2..45, y=4..27)
    c.vline(2, 4, 28, R["wood"][1])
    c.vline(3, 5, 27, R["cedar"][5])
    c.vline(44, 5, 27, R["wood"][4])
    c.vline(45, 4, 28, R["darkwood"][1])

    # Recessed Dark Walnut Slatted Letterboard Interior (x=4..43, y=5..26)
    c.hline(4, 43, 5, R["darkwood"][1])  # inner top frame recess shadow
    for y in range(6, 27):
        # Horizontal magnetic letterboard grooves
        col = R["darkwood"][3] if y % 2 == 0 else R["darkwood"][2]
        c.hline(4, 43, y, col)

    # Subtle vertical oak column dividers (x=17, x=30)
    c.vline(17, 6, 26, R["wood"][3])
    c.vline(30, 6, 26, R["wood"][3])

    # --- Column 1 (x=5..15): ESPRESSO & HOT COFFEE ---
    # Mini steaming coffee cup icon (x=6..8, y=7..10)
    c.p(7, 7, R["orange"][4])
    c.rect(6, 8, 8, 9, R["cream"][6])
    c.p(9, 8, R["cream"][4])
    c.hline(6, 8, 10, R["cedar"][5])
    # Category title bar (x=10..15, y=8..9)
    c.hline(10, 15, 8, R["yellow"][4])
    c.hline(10, 13, 9, R["cedar"][5])
    # 4 crisp cream menu rows + price dots
    for ry, length in ((12, 6), (15, 7), (18, 5), (21, 6), (24, 5)):
        c.hline(5, 5 + length - 1, ry, R["cream"][6])
        c.hline(14, 15, ry, R["yellow"][5])

    # --- Column 2 (x=19..28): ICED LATTE & SIGNATURE ---
    # Mini layered iced drink icon (x=19..21, y=7..10)
    c.p(20, 7, R["green"][4])  # straw
    c.rect(19, 8, 21, 8, R["floorwood"][3])
    c.rect(19, 9, 21, 10, R["cream"][6])
    c.hline(23, 28, 8, R["yellow"][4])
    c.hline(23, 26, 9, R["cedar"][5])
    for ry, length in ((12, 6), (15, 5), (18, 7), (21, 5), (24, 6)):
        c.hline(19, 19 + length - 1, ry, R["cream"][6])
        c.hline(27, 28, ry, R["yellow"][5])
    # Tiny red "BEST" tag on row 15
    c.p(25, 15, R["red"][4])

    # --- Column 3 (x=32..42): BAKERY & SEASONAL ---
    # Mini golden croissant / cake icon (x=32..35, y=8..10)
    c.hline(33, 34, 8, R["orange"][5])
    c.hline(32, 35, 9, R["orange"][4])
    c.p(32, 10, R["floorwood"][3])
    c.p(35, 10, R["floorwood"][3])
    c.hline(37, 42, 8, R["yellow"][4])
    c.hline(37, 40, 9, R["cedar"][5])
    for ry, length in ((12, 6), (15, 6), (18, 5)):
        c.hline(32, 32 + length - 1, ry, R["cream"][6])
        c.hline(41, 42, ry, R["yellow"][5])
    # Featured seasonal promo card pinned at bottom-right (x=32..42, y=21..25)
    c.rect(32, 21, 42, 25, R["cream"][5])
    c.hline(32, 42, 21, R["red"][3])
    c.rect(33, 23, 35, 24, R["pink"][4])  # berry dessert icon
    c.hline(37, 41, 23, R["wood"][2])
    c.hline(37, 40, 24, R["rooftile"][4])

    # Bottom Protruding 2px Oak Ledge (x=2..45, y=27..28)
    c.hline(3, 44, 27, R["cedar"][6])
    c.hline(2, 45, 28, R["wood"][2])

    return c.save("mo2k-c05-menu-board-wood")


# ---------------------------------------------------------------------------
# 9. mo2k-c05-menu-chalkboard (2x2 = 32x32, Class B slim)
#    Dark green framed chalkboard wall menu with cute chalk coffee cup sketch
#    and seasonal latte specials
# ---------------------------------------------------------------------------
def draw_menu_chalkboard() -> Path:
    c = Canvas(2, 2)
    # Wall cast shadow
    c.hline(4, 30, 30, R["pavement"][1])
    c.vline(30, 5, 30, R["pavement"][1])

    # Brass mounting rings at top (y=1..2)
    for bx in (7, 24):
        c.rect(bx, 1, bx + 1, 2, R["kuro"][2])
        c.p(bx, 1, R["yellow"][4])

    # Class B Slim 2px Top Wood Frame Ledge (x=2..29, y=3..4)
    c.hline(2, 29, 3, R["wood"][1])
    c.hline(2, 29, 4, R["cedar"][5])

    # Outer Walnut Frame (x=2..29, y=4..28)
    c.vline(2, 3, 29, R["wood"][1])
    c.vline(3, 5, 27, R["wood"][4])
    c.vline(28, 5, 27, R["wood"][3])
    c.vline(29, 3, 29, R["darkwood"][1])

    # Matte Dark-Green Slate Chalkboard Surface (x=4..27, y=5..26)
    c.rect(4, 5, 27, 26, R["midori"][1])
    c.hline(4, 27, 5, R["foliage"][0])  # inner frame recess shadow
    c.vline(4, 5, 26, R["foliage"][0])
    # Subtle chalk-dust texture clusters
    for cx, cy in ((8, 9), (20, 8), (15, 23), (24, 21), (7, 24)):
        c.p(cx, cy, R["midori"][2])

    # Top Decorative Chalk Banner: "* SPECIAL *" (y=7..9)
    c.p(6, 8, R["green"][5])
    c.p(7, 7, R["green"][5])
    c.hline(9, 22, 7, R["yellow"][5])
    c.hline(11, 20, 8, R["cream"][6])
    c.p(24, 7, R["green"][5])
    c.p(25, 8, R["green"][5])
    c.hline(6, 25, 10, R["midori"][3])  # chalk divider rule

    # Left Half: Cute Hand-Drawn Chalk Steaming Latte Cup Sketch (x=6..14, y=12..24)
    # Curling chalk steam wisps (y=12..15)
    c.p(8, 13, R["coolwhite"][4])
    c.p(9, 12, R["white"][6])
    c.p(9, 14, R["coolwhite"][5])
    c.p(11, 13, R["white"][6])
    c.p(12, 12, R["coolwhite"][4])
    c.p(11, 15, R["coolwhite"][4])
    # Chalk mug bowl (x=6..12, y=16..22) + handle (x=13..14, y=18..20)
    c.hline(6, 12, 16, R["white"][6])
    c.hline(7, 11, 17, R["cedar"][5])  # latte crema ellipse inside cup
    c.rect(6, 18, 12, 21, R["white"][6])
    c.rect(7, 18, 11, 20, R["coolwhite"][5])
    c.p(9, 19, R["pink"][4])  # cute pink chalk heart on mug!
    c.hline(7, 11, 22, R["white"][6])
    # Handle
    c.p(13, 18, R["white"][6])
    c.p(14, 19, R["white"][6])
    c.p(13, 20, R["white"][6])
    # Chalk saucer underneath (x=5..13, y=23..24)
    c.hline(5, 13, 23, R["coolwhite"][4])
    c.hline(7, 11, 24, R["midori"][3])

    # Right Half: Colorful Seasonal Latte Menu Specials (x=16..26, y=12..24)
    # 1. Berry Latte (pink)
    c.p(16, 13, R["pink"][4])
    c.hline(18, 22, 13, R["pink"][5])
    c.hline(24, 26, 13, R["white"][6])
    # 2. Jeju Matcha (green)
    c.p(16, 16, R["green"][5])
    c.hline(18, 22, 16, R["green"][5])
    c.hline(24, 26, 16, R["white"][6])
    # 3. Honey Oat Latte (amber/yellow)
    c.p(16, 19, R["orange"][4])
    c.hline(18, 22, 19, R["yellow"][5])
    c.hline(24, 26, 19, R["white"][6])
    # 4. Vanilla Scone + little chalk star
    c.p(16, 22, R["yellow"][5])
    c.hline(18, 21, 22, R["cream"][6])
    c.hline(24, 26, 22, R["white"][6])
    c.p(25, 24, R["yellow"][5])

    # Protruding 2px Bottom Chalk Ledge with Colored Chalk Sticks! (y=27..29)
    c.hline(2, 29, 27, R["cedar"][5])
    c.hline(8, 10, 27, R["white"][6])  # white chalk stick
    c.hline(14, 15, 27, R["pink"][4])  # pink chalk stick
    c.hline(20, 22, 27, R["yellow"][5])  # yellow chalk stick
    c.hline(2, 29, 28, R["wood"][3])
    c.hline(2, 29, 29, R["darkwood"][1])

    return c.save("mo2k-c05-menu-chalkboard")


# ---------------------------------------------------------------------------
# 10. mo2k-c05-bell-pager-rack (1x1 = 16x16, Class A)
#     Compact matte-black cafe counter charger holding a neat stack of
#     glowing red-rimmed customer buzzers
# ---------------------------------------------------------------------------
def draw_bell_pager_rack() -> Path:
    c = Canvas(1, 1)
    # Countertop drop shadow
    c.hline(3, 14, 15, R["pavement"][0])
    c.vline(14, 9, 14, R["pavement"][0])

    # Class A Matte-Black Charging Dock Base (x=2..13, y=7..14)
    # 4px visible 3/4 top deck (y=7..10) + 1px front lip (y=11) + 3px front wall (y=12..14)
    c.hline(2, 7, 7, R["kuro"][0])
    c.rect(3, 8, 7, 10, R["kuro"][3])  # left transmitter keypad top plane
    # Digital red LED channel display + white keypad dots on left deck
    c.rect(3, 8, 6, 8, R["kuro"][0])
    c.p(4, 8, R["red"][4])
    c.p(5, 8, R["orange"][4])
    c.p(3, 9, R["coolwhite"][4])
    c.p(5, 9, R["coolwhite"][4])
    c.p(3, 10, R["coolwhite"][4])
    c.p(5, 10, R["teal"][4])  # CALL key

    # Front edge & vertical body of charger dock
    c.hline(2, 13, 11, R["kuro"][4])
    c.rect(2, 12, 13, 14, R["kuro"][2])
    c.vline(2, 7, 14, R["kuro"][0])
    c.vline(13, 8, 14, R["kuro"][0])
    c.hline(2, 13, 14, R["kuro"][0])
    c.p(4, 13, R["green"][4])  # charging power indicator LED
    c.hline(9, 11, 13, R["kuro"][4])

    # Neat Cylindrical Stack of 4 Glowing Red-Rimmed Coaster Buzzers (x=7..13, y=1..11)
    # 4px 3/4 elliptical top face of top buzzer puck (x=7..13, y=1..4)!
    c.hline(8, 12, 1, R["red"][2])  # back rim outline
    c.hline(7, 13, 2, R["red"][4])  # glowing crimson bumper ring
    c.hline(7, 13, 3, R["red"][4])
    c.hline(8, 12, 4, R["red"][5])  # front glowing LED rim of top puck
    # Glossy dark face + crisp white number callout badge in center of top puck (x=8..12, y=2..3)
    c.rect(8, 2, 12, 3, R["kuro"][1])
    c.rect(9, 2, 11, 3, R["white"][6])  # circular white cafe number sticker
    c.p(10, 3, R["red"][3])  # number digit

    # 3 More Stacked Buzzer Pucks below (y=5..10): alternating dark puck body & glowing red LED rims!
    for py, led_hi in ((5, R["orange"][5]), (7, R["red"][5]), (9, R["orange"][5])):
        # Dark puck side band
        c.hline(7, 13, py, R["kuro"][1])
        c.p(8, py, R["kuro"][3])
        # Glowing red-rimmed puck bumper + bright LED pips
        c.hline(7, 13, py + 1, R["red"][3])
        c.hline(8, 12, py + 1, R["red"][4])
        c.p(9, py + 1, led_hi)
        c.p(11, py + 1, led_hi)
        c.p(7, py + 1, R["red"][1])
        c.p(13, py + 1, R["red"][1])

    return c.save("mo2k-c05-bell-pager-rack")


def render_preview_4x(paths: list[Path]) -> Path:
    """Render a clean 4x visual inspection sheet with dark & light checker backdrops."""
    scale = 4
    pad = 16
    cols = 4
    cell_w = 48 * scale + 24
    cell_h = 48 * scale + 28
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (44, 46, 58, 255))

    for idx, p in enumerate(paths):
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        gx = idx % cols
        gy = idx // cols
        ox = pad + gx * cell_w + (cell_w - up.width) // 2
        oy = pad + gy * cell_h + (cell_h - up.height) // 2
        # Subtle tile grid backdrop (16px * 4 = 64px)
        bg = Image.new("RGBA", (up.width, up.height), (62, 65, 80, 255))
        bpx = bg.load()
        for y in range(up.height):
            for x in range(up.width):
                if ((x // 64) + (y // 64)) % 2 == 1:
                    bpx[x, y] = (72, 75, 92, 255)
        sheet.alpha_composite(bg, (ox, oy))
        sheet.alpha_composite(up, (ox, oy))

    sheet.save(PREVIEW_4X_PATH)
    return PREVIEW_4X_PATH


def main() -> None:
    paths = [
        draw_counter_pos_oak(),
        draw_counter_pickup(),
        draw_counter_corner_cf(),
        draw_condiment_station(),
        draw_kiosk_order_cafe(),
        draw_tray_return_cab(),
        draw_cup_dispenser_bar(),
        draw_menu_board_wood(),
        draw_menu_chalkboard(),
        draw_bell_pager_rack(),
    ]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {OUT_DIR}")
    print(f"Rendered 4x preview -> {preview}")


if __name__ == "__main__":
    main()
