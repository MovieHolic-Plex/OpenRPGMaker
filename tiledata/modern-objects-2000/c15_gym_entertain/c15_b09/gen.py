#!/usr/bin/env python3
"""Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000 — Batch c15_b09.

10 sporting-goods, ski/outdoor, bowling/golf pro-shop, gym & bike-shop props locked strictly
to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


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


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.p(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0, x1 = int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1))
        y0, y1 = int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.1, rx)
                ny = (y - cy) / max(0.1, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.p(x, y, c)

    def ring(
        self, cx: float, cy: float, r_in: float, r_out: float, c: tuple[int, int, int, int]
    ) -> None:
        x0, x1 = int(math.floor(cx - r_out - 1)), int(math.ceil(cx + r_out + 1))
        y0, y1 = int(math.floor(cy - r_out - 1)), int(math.ceil(cy + r_out + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = math.hypot(x - cx, y - cy)
                if r_in <= d <= r_out:
                    self.p(x, y, c)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c15-bike-shop-stand (3x2 = 48x32, Form-Class C)
#    Blue Park-Tool style bicycle shop repair clamp holding a sleek red road bike
#    aloft beside a pegboard of wrenches
# ---------------------------------------------------------------------------
def draw_bike_shop_stand() -> Path:
    cv = Canvas(3, 2)

    # Ground contact shadows under repair stand tripod & tool pegboard stand
    cv.ellipse_fill(16, 28, 12, 2.2, C("tarmac", 0))
    cv.rect(34, 28, 46, 30, C("tarmac", 0))

    # --- Park-Tool style blue repair stand (Class C pipe depth offset) ---
    # Rear stabilizer leg (higher & darker for 3/4 depth)
    cv.line(16, 23, 23, 25, C("kuro", 1))
    cv.line(16, 24, 23, 26, C("blue", 1))
    # Front-left & front-right splayed base legs (lower & brighter)
    cv.line(15, 24, 6, 29, C("kuro", 0))
    cv.line(15, 23, 6, 28, C("blue", 2))
    cv.line(15, 22, 7, 27, C("blue", 4))
    cv.p(6, 29, C("kuro", 1))  # rubber foot cap

    cv.line(16, 24, 26, 29, C("kuro", 0))
    cv.line(16, 23, 26, 28, C("blue", 2))
    cv.line(16, 22, 25, 27, C("blue", 3))
    cv.p(26, 29, C("kuro", 1))  # rubber foot cap

    # Central vertical telescoping post (x=14..16, y=3..24)
    cv.vline(14, 11, 24, C("blue", 1))
    cv.vline(15, 11, 24, C("blue", 4))
    cv.vline(16, 11, 24, C("blue", 2))
    # Black locking collar & chrome upper extension tube
    cv.rect(14, 10, 16, 11, C("kuro", 1))
    cv.vline(14, 3, 9, C("steel", 2))
    cv.vline(15, 3, 9, C("steel", 5))
    cv.vline(16, 3, 9, C("steel", 3))

    # Small Park-Tool work tray on post (y=20..22) with lube bottle & rag
    cv.rect(11, 20, 19, 21, C("blue", 3))
    cv.hline(11, 19, 22, C("kuro", 1))
    cv.rect(12, 18, 13, 20, C("orange", 4))  # chain lube bottle
    cv.p(12, 17, C("white", 5))
    cv.rect(17, 19, 19, 20, C("white", 4))   # shop rag

    # Top horizontal clamp arm & micro-adjust jaw (y=3..7)
    cv.rect(13, 3, 20, 4, C("blue", 3))
    cv.hline(13, 20, 2, C("blue", 5))
    cv.p(12, 3, C("kuro", 1))  # rotary crank handle
    cv.p(11, 2, C("kuro", 2))

    # --- Sleek Red Road Bike held aloft (wheels off floor, y=5..24) ---
    # Rear wheel (center 8, 17, r=6) & Front wheel (center 27, 17, r=6)
    for wx in (8, 27):
        # Spokes
        cv.line(wx - 4, 17, wx + 4, 17, C("steel", 3))
        cv.line(wx, 13, wx, 21, C("steel", 3))
        cv.line(wx - 3, 14, wx + 3, 20, C("steel", 2))
        cv.line(wx - 3, 20, wx + 3, 14, C("steel", 2))
        # Alloy rim & dark tire
        cv.ring(wx, 17, 4.2, 5.1, C("steel", 5))
        cv.ring(wx, 17, 5.1, 6.2, C("kuro", 0))
        cv.ring(wx, 17, 5.0, 5.6, C("kuro", 2))
        # Hub
        cv.rect(wx - 1, 16, wx + 1, 18, C("steel", 4))
        cv.p(wx, 17, C("steel", 6))

    # Rear cassette gold/silver ring
    cv.p(9, 16, C("yellow", 3))
    cv.p(9, 18, C("steel", 5))

    # Chainstay & drive chain (rear hub 8,17 to bottom bracket 17,18)
    cv.line(9, 18, 17, 19, C("steel", 2))
    cv.line(9, 16, 17, 17, C("steel", 3))
    cv.line(8, 17, 17, 18, C("red", 2))
    cv.line(8, 16, 17, 17, C("red", 3))

    # Diamond carbon road frame (crimson red ramp)
    # Seatstays (rear hub 8,17 -> seat cluster 12,10)
    cv.line(8, 16, 12, 10, C("red", 2))
    cv.line(9, 16, 13, 10, C("red", 4))
    # Seat tube (bottom bracket 17,18 -> seat cluster 12,9)
    cv.line(17, 18, 12, 9, C("red", 2))
    cv.line(16, 18, 11, 9, C("red", 4))
    # Down tube (bottom bracket 17,18 -> head tube 24,10)
    cv.line(17, 18, 24, 10, C("red", 1))
    cv.line(17, 17, 24, 9, C("red", 4))
    cv.p(20, 14, C("white", 6))  # crisp white brand lettering accent
    cv.p(21, 13, C("white", 5))
    # Top tube (seat cluster 12,9 -> head tube 24,9)
    cv.hline(12, 24, 9, C("red", 4))
    cv.hline(12, 24, 8, C("red", 5))
    cv.hline(13, 23, 10, C("red", 1))
    # Front aero fork (head tube 24,9 -> front hub 27,17)
    cv.line(24, 9, 27, 17, C("red", 2))
    cv.line(25, 9, 28, 17, C("red", 4))
    # Head tube
    cv.vline(24, 7, 10, C("red", 3))
    cv.vline(25, 7, 10, C("red", 5))

    # Clamp jaw gripping top tube at x=17..19, y=5..9
    cv.rect(17, 5, 19, 9, C("kuro", 1))
    cv.vline(18, 5, 8, C("blue", 4))

    # Carbon seatpost & sleek racing saddle
    cv.line(12, 8, 11, 6, C("kuro", 2))
    cv.hline(9, 13, 6, C("kuro", 1))
    cv.hline(10, 13, 5, C("kuro", 3))

    # Stem & aero drop handlebars (x=25..30, y=5..10)
    cv.hline(25, 28, 6, C("kuro", 2))
    cv.p(29, 6, C("kuro", 3))
    cv.p(30, 7, C("kuro", 1))
    cv.p(30, 8, C("kuro", 1))
    cv.p(29, 9, C("kuro", 1))
    cv.p(28, 9, C("red", 3))   # red bar-tape tip
    cv.p(30, 6, C("steel", 5)) # STI brake hood lever
    cv.p(31, 7, C("steel", 4))

    # Crankset & chainring at (17, 18) + water bottle in frame triangle
    cv.ring(17, 18, 0.0, 2.2, C("kuro", 1))
    cv.p(17, 18, C("steel", 5))
    cv.p(16, 17, C("steel", 4))
    cv.p(18, 20, C("kuro", 0))  # pedal down
    # Water bottle inside frame
    cv.line(18, 14, 19, 13, C("white", 6))
    cv.p(20, 12, C("blue", 4))

    # --- Right side: Shop Wrench Pegboard & Tool Cart (x=34..45, y=3..29) ---
    # 3/4 top cap of tool board frame (3px slim Class C/B frame cap)
    cv.rect(34, 3, 45, 4, C("steel", 4))
    cv.hline(34, 45, 2, C("kuro", 1))
    cv.hline(34, 45, 5, C("steel", 6))
    # Dark perforated pegboard panel (y=6..21)
    cv.box(34, 6, 45, 21, C("kuro", 2), C("kuro", 0))
    for py in range(8, 21, 3):
        for px in range(36, 45, 2):
            cv.p(px, py, C("kuro", 1))

    # Hanging chrome combination wrenches (graduated sizes, left half)
    for i, length in enumerate((9, 8, 7, 5)):
        wx = 36 + i * 2
        cv.vline(wx, 8, 8 + length, C("steel", 5))
        cv.p(wx, 7, C("steel", 6))  # open jaw head
        cv.p(wx, 8 + length, C("steel", 3))

    # Blue Park-Tool T-handle hex wrenches on lower right pegboard
    cv.hline(39, 41, 16, C("blue", 4))
    cv.vline(40, 17, 20, C("steel", 5))
    cv.hline(42, 44, 15, C("blue", 4))
    cv.vline(43, 16, 20, C("steel", 5))
    # Yellow tire lever / chain tool
    cv.vline(36, 18, 20, C("yellow", 4))

    # Lower 3/4 red mechanic tool drawer base (y=21..29)
    cv.rect(33, 21, 45, 22, C("red", 4))   # protruding 2px drawer unit top lip
    cv.hline(33, 45, 23, C("red", 5))
    cv.box(33, 24, 45, 28, C("red", 2), C("red", 0))
    cv.hline(35, 43, 25, C("steel", 5))    # drawer pull handle
    cv.hline(35, 43, 27, C("steel", 4))    # second drawer pull
    cv.p(34, 29, C("kuro", 1))             # left caster
    cv.p(44, 29, C("kuro", 1))             # right caster

    return cv.save("mo2k-c15-bike-shop-stand")


# ---------------------------------------------------------------------------
# 2. mo2k-c15-skateboard-wall (3x3 = 48x48, Form-Class A)
#    Trendy skate-shop raw-wood wall rack showcasing 6 graphic colorful
#    skateboard decks, neon wheels, and helmets
# ---------------------------------------------------------------------------
def draw_skateboard_wall() -> Path:
    cv = Canvas(3, 3)

    # Right & bottom opaque ground contact shadow
    cv.rect(4, 45, 46, 46, C("tarmac", 0))
    cv.rect(45, 8, 46, 46, C("tarmac", 0))

    # Class A deep 3/4 raw-wood roof/top plane (y=2..8, 7px deep!)
    cv.box(2, 2, 44, 8, C("cedar", 4), C("wood", 0))
    cv.rect(3, 3, 43, 7, C("cedar", 4))
    cv.hline(3, 43, 3, C("cedar", 5))
    # Wood grain streaks on top plane
    for gx, gy in ((7, 5), (18, 4), (29, 6), (36, 4)):
        cv.hline(gx, gx + 5, gy, C("cedar", 3))
    # 1px crisp front edge + 2px under-eave shadow
    cv.hline(3, 43, 8, C("cedar", 6))
    cv.hline(2, 44, 9, C("wood", 1))
    cv.hline(2, 44, 10, C("wood", 0))

    # Industrial black-steel vertical side uprights (x=2..3, x=43..44)
    cv.rect(2, 9, 3, 44, C("kuro", 1))
    cv.vline(2, 3, 44, C("kuro", 0))
    cv.vline(3, 11, 43, C("kuro", 3))
    cv.rect(43, 9, 44, 44, C("kuro", 1))
    cv.vline(44, 3, 44, C("kuro", 0))

    # Raw plywood slatwall backdrop (x=4..42, y=11..30)
    cv.rect(4, 11, 42, 30, C("cedar", 3))
    for sy in range(13, 30, 4):
        cv.hline(4, 42, sy, C("wood", 2))
        cv.hline(4, 42, sy + 1, C("cedar", 4))
    # Track mini-spotlights under eave
    for lx in (9, 23, 37):
        cv.rect(lx - 1, 10, lx + 1, 11, C("kuro", 1))
        cv.p(lx, 11, C("yellow", 5))

    # 6 Graphic Colorful Popsicle Skateboard Decks (y=12..29, width=5px each)
    decks = [
        # (x0, base_ramp, accent1, accent2, motif)
        (5, "red", "yellow", "orange", "flame"),
        (11, "teal", "white", "kuro", "check"),
        (17, "pink", "navy", "yellow", "sun"),
        (23, "foliage", "kuro", "white", "bolt"),
        (29, "orange", "kuro", "white", "tiger"),
        (35, "blue", "white", "red", "stripe"),
    ]
    for dx, br, a1, a2, motif in decks:
        # Deck drop shadow on slatwall
        cv.vline(dx + 5, 13, 29, C("wood", 1))
        # Rounded popsicle outline & fill (5px wide: dx..dx+4, y=12..29)
        cv.hline(dx + 1, dx + 3, 12, C(br, 1))
        cv.hline(dx + 1, dx + 3, 29, C(br, 0))
        cv.rect(dx, 13, dx + 4, 28, C(br, 3))
        cv.vline(dx, 14, 27, C(br, 4))      # left lit bevel
        cv.vline(dx + 4, 14, 27, C(br, 1))  # right shaded bevel
        cv.hline(dx + 1, dx + 3, 13, C(br, 5))
        # Truck bolt holes (4 dots pattern)
        cv.p(dx + 2, 15, C("kuro", 1))
        cv.p(dx + 2, 26, C("kuro", 1))

        # Unique street-art deck graphic in center (y=17..24)
        if motif == "flame":
            cv.rect(dx + 1, 19, dx + 3, 24, C(a2, 4))
            cv.rect(dx + 1, 21, dx + 3, 24, C(a1, 4))
            cv.p(dx + 2, 18, C(a1, 5))
            cv.p(dx + 2, 22, C("white", 6))
        elif motif == "check":
            for cy in range(17, 24):
                for cx in range(dx + 1, dx + 4):
                    cv.p(cx, cy, C("white", 6) if (cx + cy) % 2 == 0 else C("kuro", 1))
        elif motif == "sun":
            cv.rect(dx + 1, 21, dx + 3, 24, C(a1, 2))
            cv.rect(dx + 1, 18, dx + 3, 20, C(a2, 4))
            cv.hline(dx + 1, dx + 3, 21, C("pink", 5))
        elif motif == "bolt":
            cv.p(dx + 3, 17, C(a2, 6))
            cv.hline(dx + 1, dx + 3, 19, C("yellow", 5))
            cv.hline(dx + 1, dx + 2, 20, C("yellow", 4))
            cv.p(dx + 2, 22, C(a1, 0))
            cv.p(dx + 1, 23, C("yellow", 5))
        elif motif == "tiger":
            for sy in (17, 19, 21, 23):
                cv.hline(dx + 1, dx + 3, sy, C("kuro", 1))
            cv.p(dx + 2, 20, C("white", 6))
        elif motif == "stripe":
            cv.rect(dx + 1, 19, dx + 3, 22, C("white", 6))
            cv.hline(dx + 1, dx + 3, 20, C("red", 3))
            cv.p(dx + 2, 18, C("yellow", 4))

    # Extra hanging grip-tape & sticker strip on far right slatwall (x=41)
    cv.vline(41, 14, 27, C("kuro", 1))
    cv.p(41, 16, C("yellow", 4))
    cv.p(41, 20, C("pink", 4))

    # --- Protruding Lower 3/4 Counter & Gear Cubbies (y=31..44) ---
    # 4px deep counter top shelf (y=31..34)
    cv.rect(3, 31, 43, 34, C("cedar", 4))
    cv.hline(3, 43, 31, C("wood", 1))
    cv.hline(3, 43, 34, C("cedar", 6))  # bright front lip
    cv.hline(3, 43, 35, C("wood", 1))   # under-lip shadow

    # Dark cubby interior (x=4..42, y=36..42) divided into 3 bays
    cv.rect(4, 36, 42, 42, C("darkwood", 1))
    cv.rect(17, 36, 18, 42, C("cedar", 3))
    cv.rect(30, 36, 31, 42, C("cedar", 3))

    # Left cubby (x=5..16): 2 Rounded Skate Helmets (matte black & bright crimson)
    # Helmet 1 (x=5..10, y=37..41)
    cv.rect(6, 37, 9, 41, C("red", 3))
    cv.rect(5, 38, 10, 41, C("red", 3))
    cv.hline(6, 8, 37, C("red", 5))
    cv.p(7, 39, C("kuro", 0))  # vent slot
    cv.hline(5, 10, 41, C("kuro", 1))
    # Helmet 2 (x=11..16, y=37..41)
    cv.rect(12, 37, 15, 41, C("teal", 3))
    cv.rect(11, 38, 16, 41, C("teal", 4))
    cv.hline(12, 14, 37, C("teal", 5))
    cv.p(13, 39, C("kuro", 0))
    cv.hline(11, 16, 41, C("kuro", 1))

    # Center cubby (x=19..29): Neon Urethane Skateboard Wheel Packs & Chrome Trucks
    for wx, wr in ((20, "foliage"), (24, "pink"), (27, "yellow")):
        cv.rect(wx, 38, wx + 2, 40, C(wr, 4))
        cv.p(wx, 38, C(wr, 5))
        cv.p(wx + 1, 39, C("white", 6))  # wheel bearing core
    # Silver skate trucks above/beside wheels
    cv.hline(20, 23, 41, C("steel", 5))
    cv.hline(25, 28, 41, C("steel", 5))

    # Right cubby (x=32..41): Matte-black helmet + stack of colorful skate stickers/bearings
    cv.rect(33, 37, 36, 41, C("kuro", 3))
    cv.rect(32, 38, 37, 41, C("kuro", 2))
    cv.p(34, 38, C("kuro", 5))
    cv.p(35, 39, C("foliage", 5))  # neon sticker on black helmet
    # Stacked bearing boxes
    cv.rect(39, 38, 41, 39, C("orange", 4))
    cv.rect(39, 40, 41, 41, C("blue", 4))

    # Solid wooden plinth kickbase (y=43..44)
    cv.rect(2, 43, 44, 44, C("wood", 2))
    cv.hline(2, 44, 44, C("wood", 0))

    return cv.save("mo2k-c15-skateboard-wall")


# ---------------------------------------------------------------------------
# 3. mo2k-c15-jersey-display-r (3x3 = 48x48, Form-Class A)
#    Athletic retail display wall hanging vibrant red & blue team soccer jerseys
#    above cleat pedestals and soccer balls
# ---------------------------------------------------------------------------
def draw_jersey_display() -> Path:
    cv = Canvas(3, 3)

    # Contact shadow
    cv.rect(4, 45, 46, 46, C("tarmac", 0))
    cv.rect(45, 8, 46, 46, C("tarmac", 0))

    # Class A deep 3/4 retail fixture top canopy (y=2..8, 7px deep!)
    cv.box(2, 2, 44, 8, C("kuro", 3), C("kuro", 0))
    cv.rect(3, 3, 43, 7, C("kuro", 3))
    cv.hline(3, 43, 3, C("kuro", 4))
    # Inset brushed-aluminum roof panel detail
    cv.rect(6, 4, 40, 6, C("steel", 2))
    cv.hline(6, 40, 4, C("steel", 3))
    # 1px gleaming aluminum front edge + 2px dark eave shadow
    cv.hline(2, 44, 8, C("steel", 5))
    cv.hline(2, 44, 9, C("kuro", 1))
    cv.hline(2, 44, 10, C("kuro", 0))

    # Outer dark-steel side pillars
    cv.rect(2, 9, 3, 44, C("kuro", 1))
    cv.vline(2, 2, 44, C("kuro", 0))
    cv.rect(43, 9, 44, 44, C("kuro", 1))
    cv.vline(44, 2, 44, C("kuro", 0))

    # Bright retail perforated white slatwall backdrop (x=4..42, y=11..29)
    cv.rect(4, 11, 42, 29, C("coolwhite", 4))
    cv.hline(4, 42, 11, C("coolwhite", 5))  # LED top wash
    for py in range(13, 29, 3):
        cv.hline(4, 42, py, C("coolwhite", 3))

    def draw_soccer_jersey(cx: int, ramp: str, trim: str, num: str) -> None:
        # Chrome hanger hook & crossbar
        cv.p(cx, 11, C("steel", 3))
        cv.hline(cx - 2, cx + 2, 12, C("steel", 4))
        # Drop shadow on wall
        cv.rect(cx - 5, 14, cx + 6, 27, C("coolwhite", 2))
        # Sleeves (y=13..18, x=cx-8..cx+8)
        cv.rect(cx - 8, 14, cx - 5, 18, C(ramp, 3))
        cv.rect(cx + 5, 14, cx + 8, 18, C(ramp, 2))
        cv.hline(cx - 7, cx - 5, 13, C(ramp, 4))
        cv.hline(cx + 5, cx + 7, 13, C(ramp, 3))
        # Sleeve cuff stripes
        cv.hline(cx - 8, cx - 6, 18, C(trim, 5))
        cv.hline(cx + 6, cx + 8, 18, C(trim, 5))
        # Torso (x=cx-5..cx+5, y=13..27)
        cv.box(cx - 5, 13, cx + 5, 27, C(ramp, 3), C(ramp, 0))
        cv.rect(cx - 4, 14, cx + 4, 26, C(ramp, 3))
        # Subtle tonal vertical jacquard stripes + left highlight
        cv.vline(cx - 4, 14, 26, C(ramp, 4))
        cv.vline(cx - 1, 15, 26, C(ramp, 2))
        cv.vline(cx + 2, 15, 26, C(ramp, 2))
        # Crisp V-neck collar
        cv.hline(cx - 2, cx + 2, 13, C(trim, 5))
        cv.p(cx - 1, 14, C(trim, 5))
        cv.p(cx + 1, 14, C(trim, 5))
        cv.p(cx, 15, C(trim, 5))
        cv.p(cx, 13, C("kuro", 1))  # inner neck opening
        # Gold team crest on right chest (viewer's right of center: cx+3, 16)
        cv.p(cx + 3, 16, C("yellow", 4))
        cv.p(cx + 3, 17, C("yellow", 5))
        # Bold jersey number in crisp white
        if num == "10":
            cv.vline(cx - 2, 18, 23, C("white", 6))
            cv.rect(cx, 18, cx + 2, 23, C("white", 6))
            cv.vline(cx + 1, 19, 22, C(ramp, 3))
        elif num == "7":
            cv.hline(cx - 2, cx + 2, 18, C("white", 6))
            cv.p(cx + 2, 19, C("white", 6))
            cv.p(cx + 1, 20, C("white", 6))
            cv.p(cx + 1, 21, C("white", 6))
            cv.p(cx, 22, C("white", 6))
            cv.p(cx, 23, C("white", 6))

    # Left: Crimson Home Kit #10; Right: Royal-Blue Away Kit #7
    draw_soccer_jersey(14, "red", "white", "10")
    draw_soccer_jersey(32, "blue", "yellow", "7")

    # --- Protruding 3/4 Emerald Pitch-Turf Cleat Shelf (y=30..35) ---
    cv.rect(3, 30, 43, 33, C("lawn", 3))
    cv.hline(3, 43, 30, C("lawn", 1))
    cv.hline(3, 43, 33, C("lawn", 5))  # bright turf front edge
    # Crisp white pitch touchline markings on the 3/4 turf shelf
    cv.hline(5, 41, 32, C("white", 5))
    cv.vline(23, 30, 33, C("white", 5))
    # Aluminum front trim of shelf (y=34..35)
    cv.hline(3, 43, 34, C("steel", 5))
    cv.hline(3, 43, 35, C("kuro", 1))

    # 3 Pairs/Display Cleats perched on acrylic risers atop the turf shelf (y=29..33)
    cleats = [
        (7, "orange", "white"),   # Volt-orange striker boot
        (20, "teal", "white"),    # Electric cyan-teal striker boot (high contrast vs white wall)
        (33, "foliage", "kuro"),  # Neon lime speed boot
    ]
    for sx, cr, sr in cleats:
        cv.vline(sx + 2, 31, 32, C("glass", 5))  # acrylic riser stem
        # Sleek low-cut soccer cleat profile (5px wide)
        cv.hline(sx, sx + 4, 30, C(cr, 4))
        cv.hline(sx + 1, sx + 5, 31, C(cr, 3))
        cv.p(sx, 29, C("kuro", 1))           # dark padded ankle collar
        cv.p(sx + 1, 29, C(cr, 3))
        cv.p(sx + 2, 30, C(sr, 5))           # side swoosh/stripe
        cv.p(sx + 1, 32, C("white", 6))      # stud sole
        cv.p(sx + 4, 32, C("white", 6))      # front stud

    # --- Lower Open Ball Storage Cubby (y=36..44) ---
    cv.rect(4, 36, 42, 42, C("kuro", 1))
    # 4 Regulation Soccer Balls (5x5 spheres with pentagon panels)
    balls = [
        (7, "white", "kuro"),
        (16, "white", "blue"),
        (25, "yellow", "red"),    # golden tournament match ball
        (34, "white", "kuro"),
    ]
    for bx, br, pr in balls:
        cv.rect(bx + 1, 37, bx + 3, 41, C(br, 5))
        cv.rect(bx, 38, bx + 4, 40, C(br, 5))
        cv.p(bx + 1, 37, C(br, 6))  # top-left highlight
        cv.p(bx + 3, 41, C(br, 3))  # bottom-right shade
        cv.p(bx + 4, 40, C(br, 3))
        # Classic pentagon spots
        cv.p(bx + 2, 39, C(pr, 1))
        cv.p(bx, 38, C(pr, 1))
        cv.p(bx + 4, 38, C(pr, 1))
        cv.p(bx + 1, 41, C(pr, 1))

    # Solid charcoal plinth base (y=43..44)
    cv.rect(2, 43, 44, 44, C("kuro", 2))
    cv.hline(2, 44, 44, C("kuro", 0))

    return cv.save("mo2k-c15-jersey-display-r")


# ---------------------------------------------------------------------------
# 4. mo2k-c15-golf-club-rack (3x3 = 48x48, Form-Class A)
#    Upscale green-and-walnut golf pro-shop display lined with gleaming drivers,
#    putters, and leather tour golf bags
# ---------------------------------------------------------------------------
def draw_golf_club_rack() -> Path:
    cv = Canvas(3, 3)

    # Contact shadow
    cv.rect(4, 45, 46, 46, C("tarmac", 0))
    cv.rect(45, 8, 46, 46, C("tarmac", 0))

    # Class A deep 3/4 walnut crown top (y=2..8, 7px deep!)
    cv.box(2, 2, 44, 8, C("wood", 4), C("darkwood", 0))
    cv.rect(3, 3, 43, 7, C("wood", 4))
    cv.hline(3, 43, 3, C("wood", 5))
    for gx, gy in ((8, 5), (21, 6), (33, 4)):
        cv.hline(gx, gx + 6, gy, C("wood", 3))
    # 1px warm gold-walnut front edge + 2px deep eave shadow
    cv.hline(3, 43, 8, C("cedar", 5))
    cv.hline(2, 44, 9, C("darkwood", 1))
    cv.hline(2, 44, 10, C("darkwood", 0))

    # Walnut side pilasters & center divider
    cv.rect(2, 9, 3, 44, C("wood", 2))
    cv.vline(2, 2, 44, C("darkwood", 0))
    cv.vline(3, 11, 42, C("wood", 4))
    cv.rect(43, 9, 44, 44, C("wood", 2))
    cv.vline(44, 2, 44, C("darkwood", 0))
    cv.rect(27, 11, 28, 39, C("wood", 3))

    # Heritage emerald-green baize back panel (left club bay & right bag bay)
    cv.rect(4, 11, 26, 35, C("green", 1))
    cv.rect(5, 12, 25, 34, C("green", 2))
    cv.rect(29, 11, 42, 35, C("green", 1))
    cv.rect(30, 12, 41, 34, C("green", 2))

    # Brass crest plaque at top of club bay
    cv.rect(12, 12, 19, 13, C("yellow", 3))
    cv.hline(13, 18, 12, C("yellow", 5))

    # --- Left Bay (x=5..26): 7 Gleaming Drivers, Fairway Woods, Irons & Gold Putter ---
    # Walnut slotted club support rail across middle (y=25..26)
    cv.rect(4, 25, 26, 26, C("wood", 4))
    cv.hline(4, 26, 25, C("cedar", 5))

    clubs = [
        # (x, kind, shaft_ramp)
        (6, "driver_blk", "kuro"),
        (9, "driver_blu", "blue"),
        (12, "wood_red", "steel"),
        (15, "iron", "steel"),
        (18, "iron", "steel"),
        (21, "iron", "steel"),
        (24, "putter_gold", "steel"),
    ]
    for cx, kind, sr in clubs:
        # Shaft down to turf deck (y=18..35)
        cv.vline(cx, 18, 35, C(sr, 4 if sr != "kuro" else 2))
        cv.vline(cx, 31, 35, C("kuro", 1))  # rubber grip at bottom
        # Clubheads displayed proudly at top (y=15..18)
        if kind == "driver_blk":
            cv.rect(cx - 1, 15, cx + 1, 17, C("kuro", 2))
            cv.p(cx, 15, C("steel", 6))
            cv.p(cx + 1, 16, C("red", 4))
        elif kind == "driver_blu":
            cv.rect(cx - 1, 15, cx + 1, 17, C("blue", 3))
            cv.p(cx, 15, C("white", 6))
        elif kind == "wood_red":
            cv.rect(cx - 1, 16, cx + 1, 17, C("maple", 3))
            cv.p(cx, 16, C("steel", 6))
        elif kind == "iron":
            cv.rect(cx, 16, cx + 1, 18, C("steel", 5))
            cv.p(cx + 1, 16, C("white", 6))
        elif kind == "putter_gold":
            cv.hline(cx - 1, cx + 1, 16, C("yellow", 4))
            cv.p(cx, 15, C("yellow", 5))

    # Protruding 3/4 Putting-Green Turf Base Shelf in left bay (y=35..38)
    cv.rect(4, 35, 26, 38, C("green", 3))
    cv.hline(4, 26, 38, C("foliage", 5))
    # Neat golf balls & brass cup hole on putting shelf
    cv.p(8, 37, C("white", 6))
    cv.p(10, 37, C("white", 6))
    cv.p(22, 37, C("yellow", 5))  # yellow range/tour ball

    # --- Right Bay (x=29..42): Two Luxury Leather Tour Staff Golf Bags ---
    # Bag 1 (x=30..35, y=18..38): Emerald & Cream Quilted Tour Bag
    # Club headcovers sticking out of top cuff (y=14..18)
    cv.rect(31, 14, 32, 17, C("red", 3))     # driver knit headcover with pom
    cv.p(31, 13, C("white", 6))
    cv.rect(33, 15, 34, 17, C("white", 5))   # wood headcover
    cv.p(35, 16, C("steel", 6))              # iron blade gleam
    # 3/4 elliptical top cuff of tour bag (y=18..20)
    cv.rect(30, 18, 35, 20, C("cream", 5))
    cv.hline(31, 34, 19, C("kuro", 1))       # dark padded divider mouth
    # Cylindrical leather bag body (y=21..38)
    cv.box(30, 21, 35, 38, C("green", 2), C("green", 0))
    cv.rect(31, 22, 34, 37, C("cream", 5))   # cream tour side panel
    cv.vline(31, 22, 37, C("cream", 6))
    cv.rect(31, 27, 34, 29, C("green", 3))   # green brand belly band
    cv.p(32, 28, C("yellow", 4))             # brass buckle

    # Bag 2 (x=36..41, y=19..38): Cognac Leather & Navy Tour Bag
    cv.rect(37, 15, 38, 18, C("navy", 3))
    cv.p(38, 14, C("yellow", 4))
    cv.p(40, 16, C("steel", 6))
    cv.rect(36, 19, 41, 21, C("floorwood", 4))
    cv.hline(37, 40, 20, C("kuro", 1))
    cv.box(36, 22, 41, 38, C("floorwood", 3), C("wood", 0))
    cv.vline(37, 22, 37, C("floorwood", 4))
    cv.rect(37, 29, 40, 35, C("navy", 2))    # navy zippered ball pocket
    cv.vline(38, 30, 34, C("yellow", 4))     # brass zipper

    # --- Walnut Plinth Drawer Base across full cabinet (y=39..44) ---
    cv.hline(3, 43, 39, C("cedar", 5))
    cv.box(2, 40, 44, 44, C("wood", 3), C("darkwood", 0))
    cv.box(5, 41, 22, 43, C("wood", 2), C("wood", 1))
    cv.hline(12, 15, 42, C("yellow", 4))  # left brass drawer pull
    cv.box(25, 41, 41, 43, C("wood", 2), C("wood", 1))
    cv.hline(32, 35, 42, C("yellow", 4))  # right brass drawer pull

    return cv.save("mo2k-c15-golf-club-rack")


# ---------------------------------------------------------------------------
# 5. mo2k-c15-helmet-glove-shf (3x3 = 48x48, Form-Class A)
#    Outdoor gear shop timber display loaded with colorful hiking backpacks,
#    trekking poles, and rugged boots
# ---------------------------------------------------------------------------
def draw_outdoor_gear_shelf() -> Path:
    cv = Canvas(3, 3)

    # Contact shadow
    cv.rect(4, 45, 46, 46, C("tarmac", 0))
    cv.rect(45, 8, 46, 46, C("tarmac", 0))

    # Class A deep 3/4 heavy timber roof/top slab (y=2..8, 7px deep!)
    cv.box(2, 2, 44, 8, C("cedar", 4), C("wood", 0))
    cv.rect(3, 3, 43, 7, C("cedar", 4))
    cv.hline(3, 43, 3, C("cedar", 5))
    cv.hline(3, 43, 5, C("cedar", 3))  # plank seam
    cv.hline(3, 43, 8, C("cedar", 6))  # 1px front lip
    cv.hline(2, 44, 9, C("wood", 1))   # 2px under-eave shadow
    cv.hline(2, 44, 10, C("wood", 0))

    # Heavy timber uprights (x=2..3, x=33..34, x=43..44)
    for ux in (2, 33, 43):
        cv.rect(ux, 9, ux + 1, 44, C("wood", 3))
        cv.vline(ux, 9, 44, C("wood", 4))
    cv.vline(2, 2, 44, C("wood", 0))
    cv.vline(44, 2, 44, C("wood", 0))

    # Warm dark timber plank backdrop (x=4..32, x=35..42, y=11..42)
    cv.rect(4, 11, 32, 42, C("darkwood", 2))
    cv.rect(35, 11, 42, 42, C("darkwood", 2))
    for vx in range(8, 32, 5):
        cv.vline(vx, 11, 42, C("darkwood", 1))

    # --- Upper Bay (x=5..32, y=12..26): 3 Stuffed Expedition Hiking Backpacks ---
    packs = [
        (5, "red", "orange", "yellow"),      # Crimson-orange 50L alpine pack + yellow foam roll
        (14, "foliage", "cream", "cedar"),   # Forest-pine 65L trek pack + tan bedroll
        (23, "blue", "teal", "steel"),       # Cobalt-teal summit pack + silver carabiner
    ]
    for px, br, lr, roll in packs:
        # Top sleeping-pad roll or brain lid (y=12..15)
        cv.rect(px + 1, 12, px + 6, 14, C(lr, 4))
        cv.hline(px + 1, px + 6, 12, C(lr, 5))
        # Main stuffed pack body (px..px+7, y=15..24)
        cv.box(px, 15, px + 7, 24, C(br, 3), C(br, 0))
        cv.rect(px + 1, 16, px + 6, 23, C(br, 3))
        cv.vline(px + 1, 15, 23, C(br, 4))  # lit left volume
        # Side mesh pockets
        cv.vline(px, 18, 23, C("kuro", 2))
        cv.vline(px + 7, 18, 23, C("kuro", 1))
        # Front compression straps & buckles
        cv.vline(px + 2, 15, 23, C("kuro", 1))
        cv.vline(px + 5, 15, 23, C("kuro", 1))
        cv.p(px + 2, 18, C("steel", 5))
        cv.p(px + 5, 18, C("steel", 5))
        # Rolled foam sleeping mat strapped underneath (y=24..26)
        cv.rect(px + 1, 24, px + 6, 25, C(roll, 4))
        cv.p(px + 1, 24, C(roll, 5))

    # --- Mid 3/4 Timber Shelf (y=27..29: 2px visible shelf top + 1px front lip) ---
    cv.rect(4, 27, 32, 28, C("cedar", 4))
    cv.hline(4, 32, 29, C("cedar", 6))
    cv.hline(4, 32, 30, C("darkwood", 0))

    # --- Mid Bay (y=31..36): 3 Pairs of Rugged Gore-Tex Hiking Boots ---
    boots = [
        (5, "floorwood", "red"),   # Tan nubuck boot with red laces
        (14, "soil", "yellow"),    # Brown leather boot with yellow laces
        (23, "moss", "orange"),    # Olive trek boot with orange laces
    ]
    for bx, ur, lr in boots:
        for off in (0, 4):
            x = bx + off
            # Ankle cuff & upper
            cv.rect(x, 31, x + 1, 34, C(ur, 3))
            cv.rect(x, 33, x + 3, 34, C(ur, 4))
            cv.p(x + 1, 32, C(lr, 4))          # bright outdoor boot laces
            cv.hline(x, x + 3, 35, C("kuro", 1))  # rugged dark Vibram lug sole

    # Second shelf bar (y=36..37)
    cv.hline(4, 32, 36, C("cedar", 5))
    cv.hline(4, 32, 37, C("darkwood", 0))

    # --- Bottom Shelf (y=38..42): Climbing Helmets, Coiled Rope & Thermal Gloves ---
    # Bright orange coiled dynamic climbing rope (x=6..12)
    cv.box(6, 38, 12, 42, C("orange", 4), C("orange", 1))
    cv.hline(7, 11, 39, C("orange", 5))
    cv.rect(8, 40, 10, 41, C("darkwood", 2))
    # Yellow & white mountaineering helmets (x=15..23)
    cv.rect(15, 38, 19, 41, C("yellow", 4))
    cv.hline(16, 18, 38, C("yellow", 5))
    cv.p(17, 39, C("white", 6))  # headlamp clip
    # insulated winter ski/mountaineering gloves (x=22..30)
    cv.rect(22, 38, 25, 42, C("kuro", 2))
    cv.hline(22, 25, 38, C("teal", 4))
    cv.rect(27, 38, 30, 42, C("kuro", 2))
    cv.hline(27, 30, 38, C("red", 4))

    # --- Right Narrow Bay (x=35..42, y=12..42): Ski/Alpine Helmet & Trekking Poles ---
    # Domed alpine ski helmet with orange snow goggles (y=12..16)
    cv.hline(37, 40, 12, C("teal", 5))
    cv.rect(36, 13, 41, 15, C("teal", 4))
    cv.rect(37, 14, 40, 15, C("orange", 4))  # reflective orange ski goggles
    cv.p(38, 14, C("yellow", 5))             # goggle lens glint
    cv.hline(35, 42, 16, C("cedar", 5))      # small helmet shelf

    # Wooden pole organizer rail at y=22 and base bin at y=39..42
    cv.hline(35, 42, 22, C("cedar", 5))
    for px, pr in ((36, "red"), (38, "steel"), (40, "foliage"), (41, "blue")):
        # Cork/foam grip at y=18..21
        cv.vline(px, 18, 20, C("cedar", 5))
        cv.p(px, 17, C("kuro", 2))  # wrist strap
        # Telescoping pole shaft down to y=41
        cv.vline(px, 23, 40, C(pr, 4 if pr != "steel" else 5))
        cv.p(px, 31, C("kuro", 1))  # flick-lock clamp
        cv.p(px, 39, C("kuro", 1))  # snow basket

    # Heavy timber plinth base (y=43..44)
    cv.rect(2, 43, 44, 44, C("wood", 2))
    cv.hline(2, 44, 44, C("wood", 0))

    return cv.save("mo2k-c15-helmet-glove-shf")


# ---------------------------------------------------------------------------
# 6. mo2k-c15-bowling-pro-ball (2x3 = 32x48, Form-Class A)
#    Illuminated black pro-shop display rack showcasing swirled marble-gloss
#    custom bowling balls and wrist guards
# ---------------------------------------------------------------------------
def draw_bowling_pro_ball() -> Path:
    cv = Canvas(2, 3)

    # Contact shadow
    cv.rect(4, 45, 30, 46, C("tarmac", 0))
    cv.rect(29, 8, 30, 46, C("tarmac", 0))

    # Class A deep 3/4 matte-black showcase top (y=2..8, 7px deep!)
    cv.box(2, 2, 28, 8, C("kuro", 3), C("kuro", 0))
    cv.rect(3, 3, 27, 7, C("kuro", 3))
    cv.hline(3, 27, 3, C("kuro", 4))
    # Brushed steel front bezel + 2px recessed eave shadow
    cv.hline(2, 28, 8, C("steel", 5))
    cv.hline(2, 28, 9, C("kuro", 1))
    cv.hline(2, 28, 10, C("kuro", 0))

    # Side pillars & glowing LED pro-shop header strip
    cv.rect(2, 9, 3, 44, C("kuro", 1))
    cv.vline(2, 2, 44, C("kuro", 0))
    cv.rect(27, 9, 28, 44, C("kuro", 1))
    cv.vline(28, 2, 44, C("kuro", 0))

    # Illuminated deep-navy showcase backwall (x=4..26, y=11..34)
    cv.rect(4, 11, 26, 34, C("navy", 0))
    cv.hline(4, 26, 11, C("glass", 6))  # bright cyan-white LED light bar
    for sx in (8, 15, 22):
        cv.vline(sx, 12, 33, C("navy", 1))

    def draw_marble_ball(bx: int, by: int, r1: str, r2: str) -> None:
        # 6x6 custom reactive-resin swirled bowling ball
        cv.rect(bx + 1, by, bx + 4, by + 5, C(r1, 3))
        cv.rect(bx, by + 1, bx + 5, by + 4, C(r1, 3))
        # Shaded lower-right crescent
        cv.hline(bx + 2, bx + 4, by + 5, C(r1, 1))
        cv.vline(bx + 5, by + 2, by + 4, C(r1, 1))
        # Marble-gloss reactive swirl ribbon in r2
        cv.p(bx + 1, by + 2, C(r2, 4))
        cv.p(bx + 2, by + 2, C(r2, 5))
        cv.p(bx + 3, by + 3, C(r2, 4))
        cv.p(bx + 2, by + 4, C(r2, 3))
        cv.p(bx + 4, by + 1, C(r2, 4))
        # Pinpoint specular gloss & 3 drilled finger holes
        cv.p(bx + 1, by + 1, C("white", 6))
        cv.p(bx + 3, by + 1, C("ink", 0))
        cv.p(bx + 4, by + 2, C("ink", 0))
        cv.p(bx + 3, by + 3, C("ink", 0))

    # Tier 1 (y=12..17) + LED ball cup rail (y=18..19)
    draw_marble_ball(5, 12, "red", "yellow")
    draw_marble_ball(12, 12, "blue", "glass")
    draw_marble_ball(19, 12, "green", "foliage")
    cv.hline(4, 26, 18, C("steel", 4))
    cv.hline(4, 26, 19, C("glass", 4))

    # Tier 2 (y=20..25) + LED ball cup rail (y=26..27)
    draw_marble_ball(5, 20, "pink", "navy")
    draw_marble_ball(12, 20, "orange", "red")
    draw_marble_ball(19, 20, "teal", "white")
    cv.hline(4, 26, 26, C("steel", 4))
    cv.hline(4, 26, 27, C("glass", 4))

    # Tier 3 (y=28..33)
    draw_marble_ball(5, 28, "yellow", "orange")
    draw_marble_ball(12, 28, "navy", "steel")
    draw_marble_ball(19, 28, "maple", "pink")

    # Protruding 2px shelf divider (y=34..35)
    cv.hline(3, 27, 34, C("steel", 5))
    cv.hline(3, 27, 35, C("kuro", 1))

    # Lower Accessory Showcase (y=36..42): Pro Robotic Wrist Guards & Rosin Bags
    cv.rect(4, 36, 26, 42, C("kuro", 1))
    cv.hline(4, 26, 36, C("glass", 5))
    # Red metallic pro wrist brace (x=6..10)
    cv.rect(6, 38, 10, 41, C("kuro", 3))
    cv.vline(7, 38, 41, C("red", 4))
    cv.p(8, 39, C("steel", 6))
    # Blue metallic pro wrist brace (x=13..17)
    cv.rect(13, 38, 17, 41, C("kuro", 3))
    cv.vline(14, 38, 41, C("blue", 4))
    cv.p(15, 39, C("steel", 6))
    # Microfiber yellow ball shammy & white rosin grip bag (x=20..25)
    cv.rect(20, 38, 22, 41, C("yellow", 4))
    cv.rect(23, 39, 25, 41, C("white", 5))

    # Matte-black cabinet plinth (y=43..44)
    cv.rect(2, 43, 28, 44, C("kuro", 2))
    cv.hline(2, 28, 44, C("kuro", 0))

    return cv.save("mo2k-c15-bowling-pro-ball")


# ---------------------------------------------------------------------------
# 7. mo2k-c15-protein-bar-gym (2x3 = 32x48, Form-Class A)
#    Matte-black and lime-green gym protein-shake & energy-bar refrigerated
#    vending machine with glowing shaker cup display
# ---------------------------------------------------------------------------
def draw_protein_vending() -> Path:
    cv = Canvas(2, 3)

    # Contact shadow
    cv.rect(4, 45, 30, 46, C("tarmac", 0))
    cv.rect(29, 8, 30, 46, C("tarmac", 0))

    # Class A deep 3/4 vending roof box (y=2..8, 7px deep!)
    cv.box(2, 2, 28, 8, C("kuro", 3), C("kuro", 0))
    cv.rect(3, 3, 27, 7, C("kuro", 3))
    cv.hline(3, 27, 3, C("kuro", 4))
    # Top refrigeration exhaust grille louvers
    for gx in range(6, 16, 3):
        cv.hline(gx, gx + 1, 5, C("kuro", 1))
        cv.hline(gx, gx + 1, 6, C("kuro", 2))
    # 1px electric lime-green front roof trim + 2px under-eave shadow
    cv.hline(2, 28, 8, C("foliage", 6))
    cv.hline(2, 28, 9, C("foliage", 3))
    cv.hline(2, 28, 10, C("kuro", 0))

    # Matte-black body frame (x=2..28, y=11..44) with lime vertical side accent
    cv.box(2, 11, 28, 44, C("kuro", 2), C("kuro", 0))
    cv.vline(3, 11, 43, C("foliage", 5))
    cv.vline(27, 11, 43, C("foliage", 4))

    # Glowing Header Marquee (x=5..25, y=11..14)
    cv.rect(5, 11, 25, 14, C("kuro", 1))
    # Lime-green lightning bolt + crisp white "PRO" pixel motif
    cv.p(7, 11, C("foliage", 6))
    cv.p(6, 12, C("foliage", 6))
    cv.p(7, 12, C("foliage", 5))
    cv.p(6, 13, C("foliage", 6))
    for px in (10, 14, 18):
        cv.rect(px, 12, px + 2, 13, C("white", 6))
    cv.hline(22, 24, 12, C("foliage", 5))

    # --- Left Refrigerated Glass Product Window (x=5..19, y=15..34) ---
    cv.box(5, 15, 19, 34, C("glass", 1), C("kuro", 0))
    cv.hline(6, 18, 16, C("coolwhite", 5))  # bright interior top LED

    # Shelf 1 (y=17..21): Protein RTD Shake Bottles (chocolate, berry, vanilla, matcha)
    bottles = [
        (6, "cedar"),
        (9, "pink"),
        (12, "cream"),
        (15, "foliage"),
    ]
    for bx, br in bottles:
        cv.hline(bx, bx + 1, 17, C("kuro", 1))  # flip cap
        cv.rect(bx, 18, bx + 2, 21, C(br, 4))
        cv.vline(bx, 18, 21, C(br, 5))
        cv.hline(bx, bx + 2, 19, C("white", 6))  # protein label band
    cv.hline(6, 18, 22, C("steel", 4))

    # Shelf 2 (y=23..27): BCAA & Pre-Workout Energy Cans
    for bx, br in ((6, "blue"), (9, "orange"), (12, "foliage"), (15, "red")):
        cv.rect(bx, 24, bx + 2, 27, C(br, 4))
        cv.hline(bx, bx + 2, 23, C("steel", 5))
        cv.p(bx + 1, 25, C("white", 6))
    cv.hline(6, 18, 28, C("steel", 4))

    # Shelf 3 (y=29..33): Protein & Energy Bar Boxes on spiral coils
    for bx, br in ((6, "yellow"), (10, "wood"), (14, "teal")):
        cv.rect(bx, 30, bx + 3, 32, C(br, 4))
        cv.hline(bx, bx + 3, 30, C(br, 5))
        cv.p(bx + 1, 33, C("steel", 5))  # vending coil ring

    # Crisp diagonal glass reflection highlight
    cv.line(7, 17, 10, 20, C("glass", 6))
    cv.line(15, 29, 17, 31, C("glass", 5))

    # --- Right Payment & Glowing Shaker-Cup Showcase Column (x=21..26, y=15..34) ---
    # Cyan touchscreen panel (y=16..20)
    cv.box(21, 16, 25, 20, C("glass", 4), C("kuro", 0))
    cv.rect(22, 17, 24, 19, C("glass", 6))
    # Yellow tap-to-pay NFC pad (y=22..23)
    cv.rect(22, 22, 24, 23, C("yellow", 4))
    # Illuminated Shaker-Cup Showcase Niche (y=25..34)
    cv.box(21, 25, 25, 34, C("glass", 2), C("kuro", 0))
    cv.hline(22, 24, 26, C("foliage", 6))  # lime shaker dome lid
    cv.rect(22, 27, 24, 32, C("kuro", 2))  # shaker cup body
    cv.vline(22, 27, 32, C("kuro", 4))
    cv.hline(22, 24, 29, C("foliage", 5))  # lime measurement band

    # --- Lower Pickup Delivery Flap & Base Grille (y=36..44) ---
    cv.hline(4, 26, 35, C("foliage", 5))
    cv.box(5, 37, 19, 41, C("kuro", 0), C("kuro", 1))
    cv.hline(6, 18, 38, C("steel", 4))     # push-flap handle bar
    cv.rect(6, 39, 18, 40, C("kuro", 1))
    # Compressor vent louvers at bottom right & leveling feet
    cv.hline(21, 25, 38, C("kuro", 0))
    cv.hline(21, 25, 40, C("kuro", 0))
    cv.hline(3, 27, 43, C("foliage", 4))
    cv.p(4, 44, C("steel", 3))
    cv.p(26, 44, C("steel", 3))

    return cv.save("mo2k-c15-protein-bar-gym")


# ---------------------------------------------------------------------------
# 8. mo2k-c15-arcade-prize-shf (3x2 = 48x32, Form-Class A)
#    Bright glass arcade redemption counter bursting with plushies, game
#    consoles, headphones, and rolled prize tickets
# ---------------------------------------------------------------------------
def draw_arcade_prize_counter() -> Path:
    cv = Canvas(3, 2)

    # Contact shadow
    cv.rect(4, 30, 46, 31, C("tarmac", 0))
    cv.rect(45, 9, 46, 31, C("tarmac", 0))

    # Class A deep 3/4 bright arcade counter top (y=4..10, 7px deep!)
    cv.box(2, 4, 44, 10, C("coolwhite", 5), C("navy", 1))
    cv.rect(3, 5, 43, 9, C("coolwhite", 5))
    # Neon cyan & pink arcade inlay border on top plane
    cv.hline(3, 43, 5, C("teal", 4))
    cv.hline(3, 43, 9, C("pink", 4))
    # 1px gleaming white front counter nose + 1px under-counter shadow
    cv.hline(2, 44, 10, C("white", 6))
    cv.hline(2, 44, 11, C("navy", 0))

    # --- Props perched on back half of 3/4 counter deck (y=1..7, leaving y=8..10 open!) ---
    # 1) Rolled & cascading golden-orange arcade prize tickets + ticket scanner (x=5..19)
    cv.ellipse_fill(8, 4.5, 3.0, 2.0, C("orange", 4))
    cv.ellipse_fill(8, 4.0, 2.0, 1.3, C("yellow", 4))
    cv.p(8, 4, C("orange", 2))  # hollow ticket roll core
    # Ribbon of tickets spilling slightly forward
    cv.rect(10, 6, 13, 7, C("yellow", 4))
    cv.p(11, 6, C("orange", 3))
    # Compact red/black barcode ticket-counter box (x=14..19, y=2..6)
    cv.box(14, 2, 19, 6, C("kuro", 2), C("kuro", 0))
    cv.rect(15, 3, 18, 4, C("teal", 5))   # digital ticket count LCD
    cv.hline(15, 18, 5, C("red", 4))

    # 2) Boxed Handheld Switch-style Game Console on stand (x=23..31, y=1..6)
    cv.box(23, 1, 31, 6, C("white", 6), C("navy", 2))
    cv.rect(24, 2, 25, 5, C("blue", 4))   # left blue joy-con graphic
    cv.rect(26, 2, 28, 5, C("kuro", 1))   # console screen graphic
    cv.rect(29, 2, 30, 5, C("red", 4))    # right red joy-con graphic

    # 3) Wireless RGB Gaming Headphones on display stand (x=35..41, y=1..6)
    cv.vline(38, 2, 6, C("steel", 3))
    cv.hline(37, 39, 6, C("kuro", 2))
    cv.hline(36, 40, 1, C("kuro", 2))     # headband arch
    cv.p(35, 2, C("kuro", 2))
    cv.p(41, 2, C("kuro", 2))
    cv.rect(35, 3, 36, 5, C("kuro", 1))   # left earcup
    cv.p(35, 4, C("teal", 5))             # cyan RGB ring
    cv.rect(40, 3, 41, 5, C("kuro", 1))   # right earcup
    cv.p(41, 4, C("pink", 4))             # pink RGB ring

    # --- Illuminated Glass Showcase Front (x=2..44, y=12..29) ---
    cv.box(2, 12, 44, 29, C("navy", 1), C("navy", 0))
    # Neon magenta/cyan vertical frame pillars
    cv.vline(3, 12, 28, C("teal", 4))
    cv.vline(43, 12, 28, C("pink", 4))

    # Bright lit glass interior (x=4..42, y=12..27)
    cv.rect(4, 12, 42, 27, C("glass", 2))
    cv.hline(4, 42, 12, C("coolwhite", 5))  # top showcase LED strip

    # Upper Glass Shelf (y=13..19): 4 Adorable Arcade Plushies + Point Tags!
    plushies = [
        (6, "pink", "white"),      # Pink bunny/bear plush
        (15, "yellow", "orange"),  # Sunny duck/pikachu-like plush
        (24, "foliage", "teal"),   # Lime dino/slime plush
        (33, "blue", "white"),     # Sky-blue cat plush
    ]
    for px, pr, ar in plushies:
        # Ears
        cv.p(px + 1, 13, C(pr, 4))
        cv.p(px + 5, 13, C(pr, 4))
        # Plump plush head & body (px+1..px+5, y=14..19)
        cv.rect(px + 1, 14, px + 5, 19, C(pr, 4))
        cv.vline(px + 1, 14, 18, C(pr, 5))
        cv.p(px + 2, 15, C("ink", 0))   # cute left eye
        cv.p(px + 4, 15, C("ink", 0))   # cute right eye
        cv.p(px + 3, 16, C(ar, 5))      # snout/tummy patch
        cv.rect(px + 2, 17, px + 4, 18, C(ar, 5))
        # Tiny white point-value tag ("500pt")
        cv.rect(px + 6, 17, px + 7, 18, C("white", 6))

    # Middle glass shelf line (y=20)
    cv.hline(4, 42, 20, C("glass", 5))

    # Lower Glass Shelf (y=21..27): Next-Gen Console Boxes, Retro Mini-Cab & Candy Jar
    # White next-gen tower console box (x=6..13)
    cv.box(6, 21, 13, 26, C("white", 5), C("blue", 3))
    cv.rect(8, 22, 10, 25, C("kuro", 1))
    # Bright orange/red board-game / drone prize box (x=16..24)
    cv.box(16, 21, 24, 26, C("orange", 4), C("red", 2))
    cv.rect(18, 22, 22, 24, C("yellow", 5))
    # Cyan & pink candy/gumball jars + golden ticket bundle (x=27..41)
    cv.rect(27, 22, 31, 26, C("pink", 4))
    cv.hline(27, 31, 21, C("steel", 5))
    cv.p(28, 23, C("yellow", 5))
    cv.p(30, 24, C("teal", 5))
    cv.box(34, 21, 40, 26, C("teal", 4), C("navy", 2))
    cv.rect(35, 22, 39, 25, C("white", 6))

    # Diagonal glass specular sheen
    cv.line(11, 14, 14, 17, C("white", 6))
    cv.line(31, 22, 33, 24, C("glass", 6))

    # Neon kickplate & dark base (y=28..29)
    cv.hline(3, 22, 28, C("teal", 5))
    cv.hline(23, 43, 28, C("pink", 4))
    cv.hline(2, 44, 29, C("navy", 0))

    return cv.save("mo2k-c15-arcade-prize-shf")


# ---------------------------------------------------------------------------
# 9. mo2k-c15-gym-mirror-wall (3x3 = 48x48, Form-Class B)
#    Crisp floor-to-ceiling fitness studio wall mirror framed by dark steel trim
#    and motivational stripe accent + dumbbell-zone rubber mat base
# ---------------------------------------------------------------------------
def draw_gym_mirror_wall() -> Path:
    cv = Canvas(3, 3)

    # Ground contact shadow around rubber mat & steel frame
    cv.rect(3, 46, 46, 46, C("tarmac", 0))
    cv.rect(45, 36, 46, 46, C("tarmac", 0))

    # --- Form-Class B Slim 2px Dark-Steel Top Mirror Frame Bezel (y=2..3) ---
    # (Strictly 2px slim bezel for flat wall mirror — NO fake 6px box roof!)
    cv.hline(2, 44, 2, C("steel", 3))
    cv.hline(2, 44, 3, C("kuro", 1))
    # Slim overhead studio linear LED fixture accents mounted on top bezel
    for lx in (8, 21, 34):
        cv.hline(lx, lx + 4, 2, C("coolwhite", 5))

    # Outer dark-steel frame & two vertical mirror mullions (x=2, 16, 30, 44)
    cv.box(2, 3, 44, 35, C("glass", 5), C("kuro", 0))
    cv.vline(3, 4, 34, C("kuro", 2))
    cv.vline(43, 4, 34, C("kuro", 2))

    # Three crisp floor-to-ceiling mirror panes: (4..15), (17..29), (31..42), y=4..34
    panes = [(4, 15), (17, 29), (31, 42)]
    for x0, x1 in panes:
        # Subtle vertical depth gradient in mirror glass
        cv.rect(x0, 4, x1, 12, C("coolwhite", 4))
        cv.rect(x0, 13, x1, 25, C("glass", 5))
        cv.rect(x0, 26, x1, 34, C("coolwhite", 3))
        # Reflected studio ceiling light strip near top
        cv.hline(x0 + 2, x1 - 2, 6, C("white", 6))
        # Reflected distant gym wall wainscoting / equipment horizon line
        cv.hline(x0, x1, 25, C("coolwhite", 2))

    # Diagonal crisp mirror glass specular reflection bands across panes
    for start_x, start_y in ((5, 18), (8, 22), (19, 14), (22, 19), (33, 16)):
        cv.line(start_x, start_y, start_x + 5, start_y - 5, C("white", 6))
        cv.line(start_x + 1, start_y, start_x + 6, start_y - 5, C("coolwhite", 5))

    # Bold Fitness-Studio Motivational Stripe Decal across mirror lower-mid (y=28..30)
    cv.hline(4, 42, 28, C("foliage", 5))
    cv.hline(4, 42, 29, C("kuro", 2))
    # Sporty lime/white speed chevrons on center pane decal
    for cx in (20, 23, 26):
        cv.p(cx, 28, C("white", 6))
        cv.p(cx - 1, 29, C("foliage", 6))
    cv.hline(4, 42, 30, C("yellow", 4))

    # Vertical slim steel mirror seams (x=16, x=30) + mounting clips
    for mx in (16, 30):
        cv.vline(mx, 4, 34, C("kuro", 1))
        cv.p(mx, 5, C("steel", 5))
        cv.p(mx, 33, C("steel", 5))

    # Brushed-steel studio baseboard rail at bottom of mirror (y=34..35)
    cv.hline(2, 44, 34, C("steel", 4))
    cv.hline(2, 44, 35, C("kuro", 0))

    # --- Protruding 3/4 Free-Weight Zone Heavy Rubber Floor Mat (y=36..45, 10px deep!) ---
    cv.box(2, 36, 44, 45, C("tarmac", 1), C("kuro", 0))
    cv.rect(3, 36, 43, 43, C("tarmac", 2))
    # Interlocking gym rubber tile seams & subtle EPDM rubber flecks (low contrast)
    cv.vline(16, 36, 43, C("tarmac", 1))
    cv.vline(30, 36, 43, C("tarmac", 1))
    for fx, fy in ((6, 38), (11, 41), (20, 39), (25, 42), (34, 38), (9, 42), (22, 37)):
        cv.p(fx, fy, C("tarmac", 3))
    # Safety yellow/lime dumbbell-zone boundary line & beveled front rubber ramp (y=43..45)
    cv.hline(4, 42, 43, C("foliage", 4))
    cv.hline(3, 43, 44, C("kuro", 2))
    cv.hline(2, 44, 45, C("kuro", 0))

    # Pair of Heavy Hex Dumbbells & Kettlebell resting on right side of rubber mat (x=32..42, y=37..42)
    for dx, dy in ((32, 38), (37, 39)):
        cv.rect(dx, dy, dx + 1, dy + 2, C("kuro", 1))      # left hex head
        cv.p(dx, dy, C("kuro", 4))
        cv.p(dx + 2, dy + 1, C("steel", 5))                # chrome knurled handle
        cv.rect(dx + 3, dy, dx + 4, dy + 2, C("kuro", 1))  # right hex head
        cv.p(dx + 3, dy, C("kuro", 4))
    # Compact teal kettlebell on left corner of mat (x=6..9, y=37..41)
    cv.hline(7, 8, 37, C("kuro", 3))
    cv.p(6, 38, C("kuro", 2))
    cv.p(9, 38, C("kuro", 2))
    cv.rect(6, 39, 9, 41, C("teal", 3))
    cv.p(7, 39, C("teal", 5))

    return cv.save("mo2k-c15-gym-mirror-wall")


# ---------------------------------------------------------------------------
# 10. mo2k-c15-trophy-belt-case (2x3 = 32x48, Form-Class A)
#     Spotlighted gym hall-of-fame glass cabinet displaying a gleaming gold
#     championship boxing belt and signed gloves
# ---------------------------------------------------------------------------
def draw_trophy_belt_case() -> Path:
    cv = Canvas(2, 3)

    # Contact shadow
    cv.rect(4, 45, 30, 46, C("tarmac", 0))
    cv.rect(29, 8, 30, 46, C("tarmac", 0))

    # Class A deep 3/4 dark-walnut & brass Hall-of-Fame crown top (y=2..8, 7px deep!)
    cv.box(2, 2, 28, 8, C("wood", 3), C("darkwood", 0))
    cv.rect(3, 3, 27, 7, C("wood", 3))
    cv.hline(3, 27, 3, C("wood", 4))
    cv.rect(6, 4, 24, 6, C("wood", 2))
    # 1px gleaming brass-gold crown lip + 2px under-eave shadow
    cv.hline(2, 28, 8, C("yellow", 4))
    cv.hline(2, 28, 9, C("darkwood", 1))
    cv.hline(2, 28, 10, C("darkwood", 0))

    # Walnut & brass side pillars (x=2..3, x=27..28)
    cv.rect(2, 9, 3, 44, C("wood", 2))
    cv.vline(2, 2, 44, C("darkwood", 0))
    cv.rect(27, 9, 28, 44, C("wood", 2))
    cv.vline(28, 2, 44, C("darkwood", 0))

    # --- Illuminated Velvet & Glass Display Chamber (x=4..26, y=11..35) ---
    cv.rect(4, 11, 26, 35, C("maple", 0))
    cv.rect(5, 12, 25, 34, C("maple", 1))
    # Twin overhead warm museum spotlights washing the belt
    cv.hline(8, 10, 11, C("yellow", 5))
    cv.hline(20, 22, 11, C("yellow", 5))
    cv.hline(7, 11, 12, C("maple", 2))
    cv.hline(19, 23, 12, C("maple", 2))

    # --- Upper Shelf (y=13..23): Gleaming Gold Championship Boxing Belt ---
    # Curved black genuine-leather championship belt strap
    cv.rect(5, 16, 25, 20, C("kuro", 0))
    cv.rect(5, 17, 25, 19, C("kuro", 1))
    # Gold snap studs on far ends
    cv.p(5, 17, C("yellow", 4))
    cv.p(5, 19, C("yellow", 4))
    cv.p(25, 17, C("yellow", 4))
    cv.p(25, 19, C("yellow", 4))
    # Twin gold side plates (x=7..9, x=21..23)
    for sx in (7, 21):
        cv.rect(sx, 16, sx + 2, 20, C("yellow", 3))
        cv.p(sx + 1, 17, C("yellow", 5))
        cv.p(sx + 1, 18, C("red", 3))
    # Massive Ornate Oval Gold Center Championship Plate (x=11..19, y=14..22)
    cv.rect(12, 14, 18, 22, C("yellow", 3))
    cv.rect(11, 15, 19, 21, C("yellow", 4))
    cv.hline(13, 17, 13, C("yellow", 5))  # crown crest top
    cv.p(15, 13, C("white", 6))
    # Filigree inner ring, ruby center jewel & sapphire globe motif
    cv.box(12, 15, 18, 21, C("yellow", 4), C("yellow", 2))
    cv.rect(13, 16, 17, 20, C("yellow", 5))
    cv.p(13, 16, C("white", 6))  # dazzling gold highlight
    cv.p(15, 18, C("red", 3))    # center ruby gem
    cv.p(14, 18, C("blue", 4))   # globe left
    cv.p(16, 18, C("blue", 4))   # globe right
    cv.p(15, 16, C("red", 4))    # crown ruby

    # Tempered glass shelf divider (y=24)
    cv.hline(4, 26, 24, C("glass", 5))

    # --- Lower Shelf (y=25..35): Autographed Red Pro Boxing Gloves & Gold Trophy ---
    # Left (x=6..15, y=27..34): Crossed/paired glossy crimson boxing gloves with signed white cuffs
    # Glove 1 (x=6..10)
    cv.rect(6, 27, 10, 31, C("red", 3))
    cv.hline(7, 9, 27, C("red", 5))   # knuckle shine
    cv.p(10, 29, C("red", 2))         # thumb
    cv.rect(7, 32, 9, 34, C("white", 5))  # white wrist cuff
    cv.p(8, 33, C("ink", 1))          # black sharpie autograph squiggle!
    # Glove 2 (x=11..15)
    cv.rect(11, 27, 15, 31, C("red", 3))
    cv.hline(12, 14, 27, C("red", 5))
    cv.p(11, 29, C("red", 2))
    cv.rect(12, 32, 14, 34, C("white", 5))
    cv.p(13, 33, C("ink", 1))         # autograph!

    # Right (x=18..24, y=26..34): Gleaming Gold Championship Cup Trophy
    cv.hline(19, 23, 26, C("yellow", 5))
    cv.rect(19, 27, 23, 30, C("yellow", 4))
    cv.p(20, 27, C("white", 6))       # cup rim gleam
    cv.p(18, 28, C("yellow", 3))      # left handle
    cv.p(24, 28, C("yellow", 3))      # right handle
    cv.vline(21, 31, 32, C("yellow", 3))
    cv.rect(19, 33, 23, 34, C("kuro", 1))  # black marble plinth
    cv.p(21, 33, C("yellow", 4))           # mini gold plate

    # Glass cabinet front door seam, brass keyhole & diagonal glass sheen
    cv.vline(15, 11, 35, C("glass", 4))
    cv.p(16, 25, C("yellow", 4))
    cv.line(6, 14, 9, 17, C("glass", 6))
    cv.line(21, 20, 24, 23, C("glass", 6))

    # --- Lower Walnut Pedestal Cabinet & Gold Hall-of-Fame Plaque (y=36..44) ---
    cv.hline(3, 27, 36, C("yellow", 4))
    cv.box(2, 37, 28, 44, C("wood", 2), C("darkwood", 0))
    cv.box(5, 38, 14, 42, C("wood", 3), C("wood", 1))
    cv.box(16, 38, 25, 42, C("wood", 3), C("wood", 1))
    # Engraved brass Hall-of-Fame nameplate centered above/on doors
    cv.rect(11, 39, 19, 41, C("yellow", 4))
    cv.hline(12, 18, 40, C("yellow", 2))

    return cv.save("mo2k-c15-trophy-belt-case")


def build_preview_4x(paths: list[Path]) -> Path:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    items = {it["id"]: it for it in catalog["batches"]["c15_b09"]["items"]}

    cols = 5
    rows = 2
    cell_w = 236
    cell_h = 252
    header_h = 36
    canvas = Image.new(
        "RGBA",
        (cols * cell_w + 16, header_h + rows * cell_h + 12),
        (24, 27, 36, 255),
    )
    draw = ImageDraw.Draw(canvas)
    draw.text(
        (14, 10),
        "Modern Objects 2000 - c15_b09 (Sporting Goods / Outdoor / Pro-Shop / Bike / Gym) @ 4x",
        fill=(235, 240, 248, 255),
    )

    for idx, sp in enumerate(paths):
        c = idx % cols
        r = idx // cols
        x0 = 8 + c * cell_w
        y0 = header_h + r * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(38, 43, 56, 255),
            outline=(68, 76, 96, 255),
        )
        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        meta = items.get(sp.stem, {})
        fc = meta.get("formClass", "?")
        draw.text(
            (x0 + 10, y0 + 10),
            f"{idx + 1}. {sp.stem}",
            fill=(235, 240, 250, 255),
        )
        draw.text(
            (x0 + 10, y0 + 24),
            f"{w}x{h}px ({w // 16}x{h // 16}T) · Class {fc}",
            fill=(160, 178, 205, 255),
        )

        # Checkerboard stage so binary alpha & silhouettes read clearly
        stage_w, stage_h = 204, 200
        sx0 = x0 + (cell_w - stage_w) // 2
        sy0 = y0 + 42
        for ty in range(0, stage_h, 8):
            for tx in range(0, stage_w, 8):
                shade = (48, 54, 68, 255) if ((tx // 8 + ty // 8) % 2 == 0) else (42, 47, 60, 255)
                draw.rectangle(
                    [sx0 + tx, sy0 + ty, min(sx0 + stage_w, sx0 + tx + 7), min(sy0 + stage_h, sy0 + ty + 7)],
                    fill=shade,
                )

        scaled = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + (stage_w - scaled.width) // 2
        py = sy0 + (stage_h - scaled.height) // 2
        canvas.alpha_composite(scaled, (px, py))

    canvas.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        draw_bike_shop_stand,
        draw_skateboard_wall,
        draw_jersey_display,
        draw_golf_club_rack,
        draw_outdoor_gear_shelf,
        draw_bowling_pro_ball,
        draw_protein_vending,
        draw_arcade_prize_counter,
        draw_gym_mirror_wall,
        draw_trophy_belt_case,
    ]
    written = [fn() for fn in generators]
    preview = build_preview_4x(written)
    print(f"Generated {len(written)} pieces in {PIECES_DIR} and {preview}")


if __name__ == "__main__":
    main()
