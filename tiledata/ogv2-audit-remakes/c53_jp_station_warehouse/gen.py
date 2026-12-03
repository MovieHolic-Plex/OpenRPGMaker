#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) generator for c53_jp_station_warehouse.

Authors the FINAL 9 jp_city Japanese train-station, apartment, warehouse &
construction-site 3/4 top-down sprites on a strict 16px grid using the locked
fable-city.json palette (pv=0), binary alpha 0/255 (av=0), material-tinted
outlines (zero #000000), and deep 4-8px 3/4 top roof/shelf planes (fixing
G2 FLAT_FRONT & G4 HARSH_OUTLINE).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

CLEAR = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden in palette {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.r = ramps
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.r[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def shadow_16x32(self) -> None:
        """Grounded 2-tone bottom-right cast shadow for 16x32 tall cabinets/machines."""
        c = self.c
        self.rect(2, 29, 14, 31, c("asphalt", 0))
        self.rect(3, 29, 13, 30, c("ink", 0))
        self.rect(13, 27, 15, 30, c("asphalt", 0))
        self.vline(14, 28, 29, c("ink", 0))
        self.px(2, 31, CLEAR)
        self.px(15, 27, CLEAR)

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out_path = OUT_DIR / filename
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(out_path, format="PNG")
        return out_path


# ---------------------------------------------------------------------------
# 1. jp-ogv2-in-st-ticket-machine.png (16x32, 1x2)
# Tokyo JR/Metro automatic fare ticket vending machine in 3/4 top-down
# ---------------------------------------------------------------------------
def build_st_ticket_machine(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded floor shadow
    cv.shadow_16x32()

    # 2. Material-tinted silhouette & 3/4 right-side return (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("steel", 2))
    cv.px(12, 2, c("steel", 1))
    cv.vline(1, 2, 28, c("steel", 1))
    cv.vline(1, 7, 9, c("green", 1))
    cv.vline(13, 3, 28, c("kuro", 0))

    # 3. Brushed-Silver / Slate 3/4 Top Roof Plane (y=2..6, 5px deep + overhang y=6)
    for y in range(2, 6):
        for x in range(2, 12):
            band = (x + y * 2) % 6
            col = c("coolwhite", 5) if band == 0 else (c("steel", 6) if band in (1, 2) else c("steel", 5))
            if x >= 10:
                col = c("steel", 4)
            cv.px(x, y, col)
    cv.hline(2, 10, 2, c("coolwhite", 5))   # sunlit NW crest
    cv.vline(2, 2, 6, c("white", 6))        # sunlit left bevel
    cv.vline(12, 3, 6, c("ibushi", 2))      # 3/4 right roof return
    # Recessed top ventilation slot (x=4..9, y=3..4)
    cv.hline(4, 9, 3, c("steel", 2))
    cv.hline(4, 9, 4, c("steel", 4))
    # Sunlit overhang brow (y=6)
    cv.hline(2, 10, 6, c("coolwhite", 5))
    cv.px(11, 6, c("steel", 4))
    cv.px(12, 6, c("steel", 2))

    # 4. Glowing Emerald/Cyan JR/Metro Fare-Map Sign Strip (y=7..9)
    cv.hline(2, 11, 7, c("green", 4))       # JR emerald sign header
    cv.hline(2, 5, 7, c("green", 5))
    cv.px(12, 7, c("green", 2))
    # Backlit fare-map diagram strip (y=8..9)
    cv.rect(2, 8, 11, 9, c("white", 6))
    cv.vline(2, 8, 9, c("teal", 5))
    cv.vline(11, 8, 9, c("teal", 4))
    # Tiny colored metro line routes across backlit map
    cv.px(4, 8, c("green", 4))
    cv.px(5, 8, c("teal", 5))
    cv.px(6, 8, c("orange", 4))
    cv.px(8, 8, c("blue", 4))
    cv.px(9, 8, c("glass", 6))
    cv.hline(4, 6, 9, c("glass", 5))
    cv.px(7, 9, c("red", 4))
    cv.hline(8, 10, 9, c("teal", 4))
    cv.vline(12, 8, 9, c("teal", 1))

    # 5. Recessed Console Bay: Angled Touchscreen + IC Suica Pad + Coin/Bill Slots (y=10..20)
    cv.vline(2, 10, 20, c("steel", 6))      # sunlit left stainless cheek
    cv.vline(11, 10, 20, c("steel", 4))     # right stainless cheek
    cv.vline(12, 10, 27, c("ibushi", 2))    # 3/4 right side return wall
    cv.px(12, 15, c("ibushi", 1))
    cv.px(12, 21, c("ibushi", 1))

    # Dark anti-glare recessed console hood (x=3..10, y=10..19)
    cv.rect(3, 10, 10, 19, c("kuro", 1))
    cv.hline(3, 10, 10, c("kuro", 0))       # upper hood shadow under sign

    # Angled Backlit Touchscreen (x=3..8, y=11..16)
    cv.rect(3, 11, 8, 15, c("glass", 5))
    cv.hline(3, 8, 11, c("white", 6))       # bright screen title bar
    cv.px(3, 11, c("green", 4))             # JR menu badge
    # Touch fare tiles on screen
    cv.px(4, 12, c("teal", 5))
    cv.px(5, 12, c("glass", 6))
    cv.px(7, 12, c("yellow", 5))
    cv.px(4, 13, c("green", 4))
    cv.px(5, 13, c("white", 6))
    cv.px(7, 13, c("orange", 4))
    cv.hline(3, 8, 14, c("glass", 4))
    cv.px(4, 14, c("white", 6))
    cv.px(6, 14, c("teal", 5))
    cv.hline(3, 8, 15, c("teal", 3))        # bottom nav bar
    # Angled lower screen bezel / slanted steel counter ledge (y=16..18)
    cv.hline(3, 8, 16, c("coolwhite", 5))
    cv.hline(3, 8, 17, c("steel", 5))
    cv.px(4, 17, c("red", 4))               # physical cancel/call button
    cv.px(6, 17, c("yellow", 5))            # pinpad / receipt button
    cv.hline(3, 8, 18, c("steel", 3))

    # Right Payment Column (x=9..10, y=11..19): Suica IC Pad + Coin + Bill Slots
    # Glowing emerald/cyan Suica IC-card reader pad (x=9..10, y=11..13)
    cv.rect(9, 11, 10, 13, c("green", 4))
    cv.px(9, 11, c("teal", 5))
    cv.px(10, 11, c("white", 6))
    cv.px(9, 12, c("green", 5))
    cv.px(10, 12, c("teal", 4))
    # Coin insertion funnel (x=9..10, y=15..16)
    cv.hline(9, 10, 15, c("coolwhite", 5))
    cv.px(9, 16, c("kuro", 0))
    cv.px(10, 16, c("steel", 4))
    # Bill insertion bezel with green guide LED (x=9..10, y=17..18)
    cv.hline(9, 10, 17, c("green", 4))
    cv.hline(9, 10, 18, c("kuro", 0))

    # 6. Emerald Waist Band + Lower Stainless Body & Ticket/Change Tray (y=20..29)
    cv.hline(2, 11, 20, c("green", 4))
    cv.hline(2, 5, 20, c("teal", 5))
    cv.px(12, 20, c("green", 2))

    cv.rect(2, 21, 11, 27, c("steel", 4))
    cv.rect(2, 21, 5, 27, c("steel", 5))
    cv.vline(2, 21, 27, c("coolwhite", 4))

    # Recessed Ticket & Coin Return Tray at Bottom (x=3..9, y=22..25)
    cv.rect(3, 22, 9, 25, c("kuro", 0))
    cv.hline(3, 9, 22, c("steel", 2))
    # Dispensed green/white magnetic rail ticket peeking in tray!
    cv.px(4, 24, c("green", 5))
    cv.px(5, 24, c("white", 6))
    cv.px(7, 24, c("steel", 4))             # coin return scoop divider
    cv.hline(3, 9, 25, c("coolwhite", 5))   # stainless bottom tray lip
    cv.px(9, 25, c("steel", 4))

    # Heavy dark-slate station kickplate (y=28..29)
    cv.hline(2, 12, 28, c("kuro", 1))
    cv.hline(1, 13, 29, c("kuro", 0))
    cv.hline(4, 9, 29, c("asphalt", 0))

    return cv.save("jp-ogv2-in-st-ticket-machine.png")


# ---------------------------------------------------------------------------
# 2. jp-ogv2-in-st-vending.png (16x32, 1x2)
# Train-station platform chilled beverage vending machine in 3/4 top-down
# ---------------------------------------------------------------------------
def build_st_vending(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded floor shadow
    cv.shadow_16x32()

    # 2. Outer white/cobalt silhouette & 3/4 right-side return (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("tile", 2))
    cv.px(12, 2, c("navy", 2))
    cv.vline(1, 2, 28, c("tile", 1))
    cv.vline(1, 8, 9, c("blue", 1))
    cv.vline(13, 3, 28, c("navy", 0))

    # 3. Sunlit White & Sky-Blue 3/4 Top Roof Slab (y=2..7, 6px deep!)
    cv.rect(2, 2, 9, 6, c("coolwhite", 5))
    cv.rect(10, 2, 11, 6, c("blue", 4))     # blue right-trim accent on roof
    cv.hline(2, 9, 2, c("white", 6))        # sunlit NW roof crest
    cv.px(10, 2, c("blue", 5))
    cv.vline(2, 2, 6, c("white", 6))        # sunlit left bevel
    cv.vline(12, 3, 6, c("blue", 2))        # 3/4 right roof slope
    # Recessed top cooling louver grille (x=4..9, y=3..5)
    cv.rect(4, 3, 9, 5, c("coolwhite", 3))
    cv.hline(4, 9, 3, c("tile", 2))
    cv.hline(4, 9, 4, c("white", 6))
    cv.hline(4, 9, 5, c("tile", 2))
    # Sunlit roof overhang brow (y=7)
    cv.hline(2, 9, 7, c("white", 6))
    cv.hline(10, 11, 7, c("blue", 5))
    cv.px(12, 7, c("blue", 2))

    # 4. Station Platform Blue & Aqua Header Strip (y=8..9)
    cv.hline(2, 11, 8, c("blue", 4))
    cv.hline(2, 11, 9, c("blue", 3))
    cv.px(2, 8, c("blue", 5))
    for lx, col in ((4, c("white", 6)), (5, c("glass", 6)), (7, c("white", 6)), (8, c("green", 5)), (9, c("white", 6))):
        cv.px(lx, 8, col)
    cv.px(6, 9, c("glass", 5))
    cv.px(12, 8, c("navy", 2))
    cv.px(12, 9, c("navy", 1))

    # 5. Clean White Chassis & Bright Backlit 3-Row Can Showcase (y=10..20)
    cv.vline(2, 10, 20, c("white", 6))
    cv.vline(12, 10, 20, c("tile", 2))
    cv.px(12, 15, c("tile", 1))

    # Bright backlit window (x=3..9, y=10..20)
    cv.rect(3, 10, 9, 20, c("glass", 4))
    cv.hline(3, 9, 10, c("white", 6))       # bright fluorescent ceiling bar
    cv.px(3, 11, c("white", 6))             # glass corner catchlight
    cv.px(3, 12, c("glass", 6))
    cv.hline(3, 9, 20, c("tile", 2))

    # Shelves with Japanese COLD (blue) & HOT (red/orange) price-strip accents!
    cv.hline(3, 9, 13, c("coolwhite", 5))
    cv.hline(4, 8, 13, c("blue", 4))        # Row 1 COLD tea strip
    cv.hline(3, 9, 16, c("coolwhite", 5))
    cv.hline(4, 6, 16, c("red", 4))         # Row 2 HOT coffee strip
    cv.hline(7, 8, 16, c("blue", 4))        # COLD coffee strip
    cv.hline(3, 9, 19, c("coolwhite", 5))
    cv.hline(4, 8, 19, c("blue", 4))        # Row 3 COLD soda strip

    # Row 1 (y=11..12): Green-tea & barley/oolong bottles/cans
    row1 = [
        (4, c("foliage", 6), c("green", 3)),
        (5, c("green", 5), c("green", 4)),
        (6, c("white", 6), c("foliage", 4)),
        (7, c("yellow", 5), c("cha", 4)),
        (8, c("midori", 6), c("green", 3)),
    ]
    # Row 2 (y=14..15): Canned coffees (gold, café au lait, black, blue mountain, espresso)
    row2 = [
        (4, c("yellow", 5), c("cha", 4)),
        (5, c("cream", 6), c("cha", 5)),
        (6, c("steel", 6), c("kuro", 2)),
        (7, c("blue", 5), c("navy", 3)),
        (8, c("red", 5), c("cha", 2)),
    ]
    # Row 3 (y=17..18): Sodas & sports drinks (sports blue, melon soda, cola, lemon, cider)
    row3 = [
        (4, c("white", 6), c("blue", 4)),
        (5, c("green", 5), c("teal", 4)),
        (6, c("red", 5), c("red", 3)),
        (7, c("yellow", 5), c("orange", 4)),
        (8, c("glass", 6), c("teal", 3)),
    ]
    for ry, cans in ((11, row1), (14, row2), (17, row3)):
        for cx, top_col, bot_col in cans:
            cv.px(cx, ry, top_col)
            cv.px(cx, ry + 1, bot_col)

    # Right Control Strip: Glowing IC-Card Tap Sensor, LED Price & Coin Slot (x=10..11, y=10..20)
    cv.rect(10, 10, 11, 20, c("navy", 0))
    cv.px(10, 11, c("orange", 5))           # LED price digits
    cv.px(11, 11, c("red", 4))
    # Glowing cyan/emerald Suica/Pasmo contactless tap pad (y=13..15)
    cv.px(10, 13, c("glass", 6))
    cv.px(11, 13, c("teal", 5))
    cv.px(10, 14, c("teal", 5))
    cv.px(11, 14, c("green", 5))
    cv.px(10, 15, c("teal", 3))
    cv.px(11, 15, c("glass", 4))
    # Coin slot & return lever (y=17..19)
    cv.px(10, 17, c("white", 6))
    cv.px(11, 17, c("steel", 4))
    cv.hline(10, 11, 19, c("steel", 3))

    # 6. Sky-Blue Waist Belt + White Lower Door & Dark Pickup Chute (y=21..29)
    cv.hline(2, 11, 21, c("blue", 4))
    cv.hline(2, 5, 21, c("blue", 5))
    cv.px(12, 21, c("navy", 2))

    cv.rect(2, 22, 11, 27, c("coolwhite", 4))
    cv.rect(2, 22, 6, 27, c("coolwhite", 5))
    cv.vline(2, 22, 27, c("white", 6))
    cv.vline(10, 22, 27, c("blue", 4))      # crisp vertical blue right stripe
    cv.vline(11, 22, 27, c("blue", 3))
    cv.vline(12, 22, 27, c("tile", 2))

    # Dark Recessed Pickup Chute (x=3..9, y=23..26)
    cv.rect(3, 23, 9, 26, c("kuro", 0))
    cv.hline(3, 9, 23, c("steel", 3))
    cv.hline(4, 8, 24, c("tile", 1))        # translucent dark flap upper bevel
    cv.px(5, 24, c("glass", 4))             # subtle internal chill reflection
    cv.hline(3, 9, 26, c("steel", 5))       # stainless tray sill
    cv.px(9, 26, c("steel", 3))

    # Eco/IC sticker pip on lower right
    cv.px(10, 24, c("green", 5))
    cv.px(10, 25, c("white", 6))

    # Base plinth & leveling feet (y=28..29)
    cv.hline(2, 12, 28, c("navy", 1))
    cv.hline(1, 13, 29, c("kuro", 0))
    cv.hline(5, 8, 29, c("asphalt", 0))

    return cv.save("jp-ogv2-in-st-vending.png")


# ---------------------------------------------------------------------------
# 3. jp-ogv2-in-wh-pallet-rack.png (48x48, 3x3)
# Heavy industrial warehouse 3-tier steel pallet storage rack in 3/4 top-down
# ---------------------------------------------------------------------------
def build_wh_pallet_rack(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(48, 48, ramps)
    c = cv.c

    # Helper: wooden pallet in 3/4 perspective (slatted deck + front stringer + dark fork pockets)
    def draw_pallet(x0: int, x1: int, y_front: int, show_top_slats: bool = False) -> None:
        if show_top_slats:
            cv.rect(x0 + 2, y_front - 3, x1 + 2, y_front - 1, c("cedar", 3))
            for sy in (y_front - 3, y_front - 1):
                cv.hline(x0 + 1, x1 + 1, sy, c("cedar", 5))
        # Front face of pallet with 3 wood blocks & 2 fork entry tunnels
        cv.hline(x0, x1, y_front - 1, c("cedar", 6))
        cv.hline(x0, x1, y_front, c("cedar", 4))
        mid = (x0 + x1) // 2
        # Left & right fork pockets
        cv.hline(x0 + 2, mid - 2, y_front, c("darkwood", 0))
        cv.hline(mid + 2, x1 - 2, y_front, c("darkwood", 0))
        # Shaded 3/4 right pallet edge
        cv.px(x1 + 1, y_front - 1, c("wood", 3))
        cv.px(x1 + 1, y_front, c("wood", 2))

    # Helper: 3/4 taped cardboard box (sunlit 3/4 top + front face + right return + kraft tape + label)
    def draw_cardboard_box(
        x0: int, y_top: int, w: int, top_d: int, front_h: int,
        ramp: str = "cedar", tape: bool = True, label: bool = True
    ) -> None:
        # 3/4 Top plane: shifts +1px right at rear
        for dy in range(top_d):
            y = y_top + dy
            sh = 1 if dy < top_d // 2 else 0
            cv.hline(x0 + sh, x0 + w - 1 + sh, y, c(ramp, 6 if dy == 0 else 5))
            cv.px(x0 + w + sh, y, c(ramp, 3))
        # Top packing tape seam across center of top flaps
        if tape:
            tx = x0 + w // 2
            cv.vline(tx, y_top, y_top + top_d - 1, c("cream", 6))
        # Front face
        yf0 = y_top + top_d
        yf1 = yf0 + front_h - 1
        cv.rect(x0, yf0, x0 + w - 1, yf1, c(ramp, 4))
        cv.hline(x0, x0 + w - 1, yf0, c(ramp, 6))      # sunlit front-top crease
        cv.vline(x0, yf0, yf1, c(ramp, 5))             # sunlit left edge
        cv.hline(x0, x0 + w - 1, yf1, c(ramp, 2))      # grounded bottom edge on pallet
        # Shaded 3/4 right side face (2px wide)
        for ry in range(yf0, yf1 + 1):
            cv.px(x0 + w, ry, c(ramp, 2))
            if ry < yf1:
                cv.px(x0 + w + 1, ry - 1, c(ramp, 1))
        if tape and front_h >= 3:
            cv.vline(x0 + w // 2, yf0, yf0 + 1, c("cream", 6))
        if label and w >= 5 and front_h >= 3:
            cv.rect(x0 + 1, yf0 + 1, x0 + 2, yf0 + 2, c("white", 6))
            cv.px(x0 + 2, yf0 + 2, c("red", 4))

    # Helper: 3/4 ribbed cobalt/cyan industrial plastic tote bin
    def draw_plastic_tote(x0: int, y_top: int, w: int, top_d: int, front_h: int, teal_variant: bool = False) -> None:
        rmp = "teal" if teal_variant else "blue"
        # Recessed/rimmed 3/4 lid plane
        for dy in range(top_d):
            y = y_top + dy
            sh = 1 if dy == 0 else 0
            cv.hline(x0 + sh, x0 + w - 1 + sh, y, c(rmp, 5 if dy in (0, top_d - 1) else 4))
            if 0 < dy < top_d - 1 and w >= 5:
                cv.hline(x0 + 1 + sh, x0 + w - 2 + sh, y, c(rmp, 3))  # recessed stacking lid
            cv.px(x0 + w + sh, y, c(rmp, 2))
        yf0 = y_top + top_d
        yf1 = yf0 + front_h - 1
        cv.rect(x0, yf0, x0 + w - 1, yf1, c(rmp, 3))
        cv.hline(x0, x0 + w - 1, yf0, c("coolwhite", 5) if not teal_variant else c("teal", 5))
        # Vertical plastic strengthening ribs + white inventory card
        for rx in range(x0 + 1, x0 + w - 1, 2):
            cv.vline(rx, yf0 + 1, yf1 - 1, c(rmp, 4))
        if w >= 5 and front_h >= 3:
            cv.hline(x0 + 2, x0 + 3, yf0 + 1, c("white", 6))
        cv.hline(x0, x0 + w - 1, yf1, c(rmp, 1))
        for ry in range(yf0, yf1 + 1):
            cv.px(x0 + w, ry, c(rmp, 2))
            if ry < yf1:
                cv.px(x0 + w + 1, ry - 1, c("navy", 1))

    # 1. Grounded Warehouse Floor Shadow (x=3..46, y=42..46 + 3/4 right truss shadow)
    cv.rect(3, 43, 45, 46, c("asphalt", 0))
    cv.rect(5, 44, 43, 45, c("ink", 0))
    cv.rect(40, 38, 46, 44, c("asphalt", 0))
    cv.rect(41, 39, 45, 43, c("ink", 0))
    cv.px(3, 46, CLEAR)
    cv.px(46, 38, CLEAR)
    cv.px(46, 46, CLEAR)

    # 2. Rear Cobalt-Blue Upright Posts & Rear Orange Crossbeams (shifted +4px right, -5px up)
    for rx in (6, 25, 44):
        cv.vline(rx, 3, 40, c("navy", 2))
        cv.vline(rx + 1, 3, 40, c("navy", 0))

    # Rear orange beams & steel wire-mesh shelf decks (6px deep 3/4 shelf planes!)
    # Front beams sit at y=13..14 (Tier 3), y=26..27 (Tier 2), y=39..40 (Tier 1)
    for y_front in (13, 26, 39):
        y_rear = y_front - 5
        cv.hline(6, 44, y_rear, c("orange", 2))
        # Steel wire-decking / crossbars across 5px shelf depth
        for dy in range(1, 5):
            sy = y_rear + dy
            sh = 4 - dy
            cv.hline(3 + sh, 40 + sh, sy, c("steel", 2) if dy % 2 == 0 else c("ibushi", 2))
            for gx in range(6 + sh, 40 + sh, 4):
                cv.px(gx, sy, c("steel", 4))

    # Diagonal Cobalt-Blue Truss Bracing on Left & Center Frames (partially glimpsed)
    for fx in (2, 21):
        for i in range(4):
            cv.px(fx + 1 + i, 7 - i, c("blue", 3))
            cv.px(fx + 1 + i, 20 - i, c("blue", 2))
            cv.px(fx + 1 + i, 33 - i, c("blue", 2))

    # -----------------------------------------------------------------------
    # 3. TIER 1 CARGO (Bottom Tier: y=29..38, resting on pallet at y=38)
    # -----------------------------------------------------------------------
    # Left Bay (x=5..19): Heavy pallet + 2 large taped master shipping cartons
    draw_pallet(5, 19, 38)
    draw_cardboard_box(5, 30, 7, top_d=4, front_h=4, ramp="cha", tape=True, label=True)
    draw_cardboard_box(13, 29, 6, top_d=4, front_h=5, ramp="cedar", tape=True, label=True)

    # Right Bay (x=24..38): Heavy pallet + shrink-wrapped crate + blue plastic tote Stack
    draw_pallet(24, 38, 38)
    # Shrink-wrapped crate on left of right bay (x=24..30, y=29..37)
    for dy in range(4):
        sh = 1 if dy < 2 else 0
        cv.hline(24 + sh, 30 + sh, 29 + dy, c("coolwhite", 5) if dy == 0 else c("glass", 6))
        cv.px(27 + sh, 29 + dy, c("white", 6))
    cv.rect(24, 33, 30, 37, c("coolwhite", 4))
    cv.hline(24, 30, 33, c("white", 6))
    cv.px(25, 34, c("cedar", 4))    # wooden crate showing through stretch film
    cv.px(26, 35, c("cedar", 4))
    cv.px(28, 35, c("glass", 5))
    cv.vline(31, 32, 37, c("tile", 3))
    # Stacked blue tote on right of right bay (x=32..38, y=30..37)
    draw_plastic_tote(32, 30, 6, top_d=4, front_h=4, teal_variant=False)

    # Tier 1 Front Orange Crossbeam (y=39..40)
    cv.hline(3, 40, 39, c("orange", 5))
    cv.hline(3, 18, 39, c("yellow", 4))     # sunlit left beam flange highlight
    cv.hline(3, 40, 40, c("orange", 3))
    for bx in (4, 20, 23, 39):
        cv.px(bx, 39, c("orange", 2))       # beam connector rivets

    # -----------------------------------------------------------------------
    # 4. TIER 2 CARGO (Middle Tier: y=16..25, resting on pallet at y=25)
    # -----------------------------------------------------------------------
    # Under-beam cast shadow from Tier 3
    cv.hline(4, 39, 15, c("kuro", 1))

    # Left Bay (x=5..19): Pallet + Blue & Teal Plastic Industrial Totes with clear 4px 3/4 lids
    draw_pallet(5, 19, 25)
    draw_plastic_tote(5, 16, 7, top_d=4, front_h=5, teal_variant=False)
    draw_plastic_tote(13, 17, 6, top_d=4, front_h=4, teal_variant=True)

    # Right Bay (x=24..38): Pallet + Heavy slatted wooden crate + taped shipping box
    draw_pallet(24, 38, 25)
    # Slatted wooden shipping crate (x=24..31, y=16..24)
    for dy in range(4):
        sh = 1 if dy < 2 else 0
        cv.hline(24 + sh, 31 + sh, 16 + dy, c("straw", 5) if dy == 0 else c("straw", 4))
        cv.px(32 + sh, 16 + dy, c("straw", 2))
    cv.rect(24, 20, 31, 24, c("straw", 3))
    cv.hline(24, 31, 20, c("straw", 5))
    cv.hline(24, 31, 24, c("straw", 1))
    # Diagonal wood brace + black/red stencil on crate front
    for i in range(4):
        cv.px(25 + i, 21 + min(2, i), c("straw", 4))
    cv.px(29, 21, c("red", 4))
    cv.px(30, 21, c("kuro", 1))
    cv.vline(32, 19, 24, c("straw", 1))
    # Taped cardboard box beside crate (x=33..38, y=17..24)
    draw_cardboard_box(33, 17, 5, top_d=4, front_h=4, ramp="cedar", tape=True, label=True)

    # Tier 2 Front Orange Crossbeam (y=26..27)
    cv.hline(3, 40, 26, c("orange", 5))
    cv.hline(3, 20, 26, c("yellow", 4))
    cv.hline(3, 40, 27, c("orange", 3))
    # Safety load-capacity yellow/white warning plate on center of beam
    cv.hline(14, 17, 26, c("white", 6))
    cv.px(15, 26, c("red", 4))
    for bx in (4, 20, 23, 39):
        cv.px(bx, 26, c("orange", 2))

    # -----------------------------------------------------------------------
    # 5. TIER 3 CARGO (Top Tier: y=1..12, unobstructed 5px deep 3/4 top planes!)
    # -----------------------------------------------------------------------
    # Left Bay (x=5..19): Pallet + Tall Glossy Shrink-Wrapped Pallet Load (y=2..11)
    draw_pallet(5, 19, 12)
    # 5px deep 3/4 shrink-wrapped top plane (y=2..6)
    for dy in range(5):
        y = 2 + dy
        sh = 2 if dy == 0 else (1 if dy <= 2 else 0)
        cv.hline(6 + sh, 17 + sh, y, c("coolwhite", 5) if dy <= 1 else c("glass", 6))
        # Carton seams faintly visible beneath glossy stretch wrap
        cv.px(11 + sh, y, c("cream", 4))
        cv.px(18 + sh, y, c("tile", 4))
    cv.hline(8, 15, 2, c("white", 6))       # sunlit top wrap highlight
    # Shrink-wrapped front face (y=7..11, x=6..17) + shaded right side (x=18..19)
    cv.rect(6, 7, 17, 11, c("coolwhite", 4))
    cv.hline(6, 17, 7, c("white", 6))       # crisp 3/4 front-top wrap ridge
    # Diagonal glossy plastic tension creases + warm kraft box tones underneath
    for cx, cy in ((7, 8), (8, 9), (9, 10), (13, 8), (14, 9), (15, 10)):
        cv.px(cx, cy, c("white", 6))
    for cx, cy in ((9, 8), (10, 8), (10, 9), (15, 8), (16, 9)):
        cv.px(cx, cy, c("cream", 4))
    # Shipping manifest pouch stuck on shrink wrap
    cv.rect(11, 9, 12, 10, c("orange", 5))
    cv.px(12, 9, c("white", 6))
    cv.vline(18, 6, 11, c("tile", 3))
    cv.vline(19, 5, 10, c("tile", 2))

    # Right Bay (x=24..38): Pallet + Stacked Taped Cardboard Boxes (5px deep 3/4 tops!)
    draw_pallet(24, 38, 12)
    draw_cardboard_box(24, 3, 7, top_d=5, front_h=4, ramp="cedar", tape=True, label=True)
    draw_cardboard_box(32, 4, 6, top_d=4, front_h=4, ramp="cha", tape=True, label=True)

    # Tier 3 Front Orange Crossbeam (y=13..14)
    cv.hline(3, 40, 13, c("orange", 5))
    cv.hline(3, 20, 13, c("yellow", 4))
    cv.hline(3, 40, 14, c("orange", 3))
    cv.hline(30, 33, 13, c("white", 6))     # rack aisle/bay location placard ("B-03")
    cv.px(31, 13, c("blue", 4))
    for bx in (4, 20, 23, 39):
        cv.px(bx, 13, c("orange", 2))

    # -----------------------------------------------------------------------
    # 6. FOREGROUND COBALT-BLUE UPRIGHT POSTS & 3D RIGHT SIDE Z-TRUSS
    # -----------------------------------------------------------------------
    for fx in (2, 21, 40):
        # Upright post from y=7..44 with punched teardrop slot perforations
        cv.vline(fx, 7, 44, c("blue", 4))
        cv.vline(fx + 1, 7, 44, c("blue", 2))
        for py in range(9, 43, 3):
            cv.px(fx, py, c("blue", 5))
            cv.px(fx + 1, py, c("navy", 0))
        # 3/4 Top diagonal cap connecting front post (fx, 7) to rear post (fx+4, 3)
        for step in range(5):
            cv.px(fx + step, 7 - step, c("blue", 5) if step < 3 else c("blue", 3))
            cv.px(fx + 1 + step, 7 - step, c("blue", 2))
        # Heavy yellow-and-steel anchor footplate + column guard at bottom (y=42..45)
        cv.rect(fx, 42, fx + 1, 44, c("yellow", 4))
        cv.px(fx, 42, c("yellow", 5))
        cv.hline(fx - 1 if fx > 2 else fx, fx + 2, 45, c("steel", 3))

    # Crisp 3D Cobalt-Blue Horizontal & Diagonal Z-Bracing across Right Side Return (x=42..44)
    for hy in (11, 24, 37):
        cv.hline(42, 44, hy, c("blue", 3))
        cv.hline(42, 44, hy + 1, c("navy", 1))
    # Diagonal struts inside right truss bays
    for base_y in (10, 23, 36):
        cv.px(42, base_y - 1, c("blue", 3))
        cv.px(43, base_y - 3, c("blue", 3))
        cv.px(44, base_y - 5, c("blue", 2))
        cv.px(42, base_y + 3, c("blue", 2))
        cv.px(43, base_y + 4, c("blue", 2))
        cv.px(44, base_y + 5, c("navy", 2))

    return cv.save("jp-ogv2-in-wh-pallet-rack.png")


# ---------------------------------------------------------------------------
# 4. jp-ogv2-in-wh-vending-dark.png (16x32, 1x2)
# Unplugged / power-off dusty warehouse beverage vending machine in 3/4 top-down
# ---------------------------------------------------------------------------
def build_wh_vending_dark(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded dusty floor shadow
    cv.shadow_16x32()

    # 2. Weathered muted-slate outer silhouette & 3/4 right return (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("ibushi", 1))
    cv.px(12, 2, c("ibushi", 1))
    cv.vline(1, 2, 28, c("ibushi", 0))
    cv.vline(13, 3, 28, c("kuro", 0))

    # 3. Dusty Muted-Slate 3/4 Top Slab (y=2..7, 6px deep!)
    cv.rect(2, 2, 11, 6, c("ibushi", 3))
    cv.hline(2, 9, 2, c("ibushi", 5))       # muted dusty ambient top-left edge
    cv.vline(2, 2, 6, c("ibushi", 4))
    # Settled warehouse dust & grime patches on top slab
    cv.hline(3, 7, 3, c("concrete", 4))
    cv.px(8, 2, c("pavement", 4))
    cv.px(10, 5, c("soil", 2))              # rust/grime speck
    cv.vline(11, 2, 6, c("ibushi", 2))
    cv.vline(12, 3, 6, c("ibushi", 1))      # 3/4 right roof slope
    # Clogged dark top vent louver (x=4..9, y=4..5)
    cv.hline(4, 9, 4, c("kuro", 1))
    cv.hline(4, 9, 5, c("ibushi", 2))
    cv.px(6, 4, c("concrete", 3))           # dust clump in louver
    # Dusty front top brow (y=7)
    cv.hline(2, 11, 7, c("ibushi", 4))
    cv.hline(3, 6, 7, c("concrete", 4))
    cv.px(10, 7, c("ibushi", 2))
    cv.px(12, 7, c("ibushi", 1))

    # 4. Dead Unlit Faded Marquee Header (y=8..9)
    cv.hline(2, 11, 8, c("pavement", 2))
    cv.hline(2, 11, 9, c("pavement", 1))
    # Peeling faded brand lettering remnants (no glow)
    cv.px(4, 8, c("concrete", 4))
    cv.px(5, 8, c("aka", 2))
    cv.px(7, 8, c("concrete", 3))
    cv.px(8, 9, c("stone", 2))
    cv.vline(12, 8, 9, c("kuro", 1))

    # 5. Dusty Slate Chassis & Darkened Unlit Glass Showcase (y=10..20)
    cv.vline(2, 10, 20, c("ibushi", 4))
    cv.px(2, 16, c("soil", 2))              # rust nick on left pillar
    cv.vline(12, 10, 27, c("ibushi", 1))
    cv.px(12, 14, c("kuro", 0))
    cv.px(12, 23, c("soil", 1))             # side rust streak

    # Darkened unlit glass interior (x=3..9, y=10..20)
    cv.rect(3, 10, 9, 20, c("kuro", 0))
    cv.hline(3, 9, 10, c("ibushi", 1))      # dead grey fluorescent tube
    cv.hline(3, 9, 20, c("kuro", 1))

    # Faint dusty diagonal surface reflection on dead glass
    cv.px(3, 11, c("ibushi", 3))
    cv.px(4, 12, c("ibushi", 2))
    cv.px(5, 13, c("ibushi", 3))

    # 3 dim unlit shelves (y=13, 16, 19)
    for sy in (13, 16, 19):
        cv.hline(3, 9, sy, c("kuro", 2))
    cv.px(5, 13, c("ibushi", 3))

    # Dim muted silhouettes of leftover cans (with empty sold-out gaps!)
    # Row 1 (y=11..12): gap at x=5, 7
    for cx, tc, bc in (
        (4, c("kawara", 2), c("kawara", 1)),
        (6, c("midori", 2), c("midori", 0)),
        (8, c("aka", 2), c("aka", 0)),
    ):
        cv.px(cx, 11, tc)
        cv.px(cx, 12, bc)

    # Row 2 (y=14..15): gap at x=6..7
    for cx, tc, bc in (
        (4, c("cha", 2), c("cha", 1)),
        (5, c("ibushi", 2), c("kuro", 1)),
        (8, c("kawara", 2), c("navy", 0)),
    ):
        cv.px(cx, 14, tc)
        cv.px(cx, 15, bc)

    # Row 3 (y=17..18): gap at x=4, 8 (one tipped/slumped can at x=6..7)
    cv.px(5, 17, c("pavement", 2))
    cv.px(5, 18, c("kuro", 1))
    cv.px(6, 18, c("aka", 1))
    cv.px(7, 18, c("ibushi", 2))

    # Dead Unlit Control Column + Taped Yellowish "Out of Order" Paper Slip (x=10..11, y=10..20)
    cv.rect(10, 10, 11, 20, c("kuro", 0))
    cv.hline(10, 11, 11, c("kuro", 1))      # blank dead LED window
    # Faded paper "故障 / Unplugged" notice taped over buttons (x=10..11, y=13..15)
    cv.rect(10, 13, 11, 15, c("straw", 4))
    cv.px(10, 13, c("cream", 5))
    cv.px(11, 14, c("soil", 2))             # faded text scribble
    # Dead coin slot (y=17..18)
    cv.px(10, 17, c("ibushi", 2))
    cv.px(11, 17, c("kuro", 1))

    # 6. Weathered Scuffed Lower Body, Rust Spots & Unplugged Cord (y=21..29)
    cv.hline(2, 11, 21, c("pavement", 2))
    cv.px(9, 21, c("soil", 2))              # rust along waist seam
    cv.px(10, 21, c("soil", 1))
    cv.px(12, 21, c("ibushi", 1))

    cv.rect(2, 22, 11, 27, c("ibushi", 2))
    cv.rect(2, 22, 5, 27, c("ibushi", 3))
    cv.vline(2, 22, 27, c("pavement", 3))
    # Forklift / boot scuff marks & rust stain near lower corner
    cv.px(3, 27, c("soil", 2))
    cv.px(4, 27, c("kuro", 1))
    cv.px(10, 25, c("kuro", 1))
    cv.px(11, 26, c("soil", 1))
    cv.px(10, 27, c("soil", 2))

    # Dark Dusty Pickup Chute (x=3..9, y=23..26)
    cv.rect(3, 23, 9, 26, c("kuro", 0))
    cv.hline(3, 9, 23, c("ibushi", 1))
    cv.hline(4, 8, 24, c("kuro", 1))
    cv.hline(3, 9, 26, c("ibushi", 3))      # dusty dull steel sill
    cv.px(6, 26, c("concrete", 3))

    # Dangling unplugged power cord & 2-prong plug resting on floor at right (x=13..14, y=26..28)
    cv.px(13, 26, c("kuro", 1))
    cv.px(14, 27, c("kuro", 1))
    cv.px(14, 28, c("ibushi", 3))           # loose unplugged prong tip

    # Base plinth (y=28..29)
    cv.hline(2, 12, 28, c("kuro", 1))
    cv.hline(1, 13, 29, c("kuro", 0))

    return cv.save("jp-ogv2-in-wh-vending-dark.png")


# ---------------------------------------------------------------------------
# 5. jp-ogv2-in-ug-locker.png (16x32, 1x2)
# Underground rail maintenance worker's weathered olive/grey steel locker
# ---------------------------------------------------------------------------
def build_ug_locker(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded floor shadow
    cv.shadow_16x32()

    # 2. Olive-drab & slate outer silhouette + 3/4 right return (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("midori", 1))
    cv.px(12, 2, c("midori", 1))
    cv.vline(1, 2, 28, c("midori", 0))
    cv.vline(13, 3, 28, c("midori", 0))

    # 3. Visible Flat 3/4 Olive-Steel Top Surface (y=2..7, 6px deep!)
    #    Holding a Folded High-Vis Yellow Safety Vest & Inspection Clipboard
    cv.rect(2, 2, 11, 6, c("midori", 3))
    cv.hline(2, 10, 2, c("midori", 5))      # sunlit NW olive-steel rim
    cv.vline(2, 2, 6, c("midori", 5))
    cv.vline(11, 2, 6, c("midori", 2))
    cv.vline(12, 3, 6, c("midori", 1))      # 3/4 right top return

    # Item A on top: Folded High-Vis Yellow Safety Vest (x=3..7, y=2..5)
    cv.rect(3, 3, 7, 5, c("yellow", 4))
    cv.hline(3, 6, 2, c("yellow", 5))       # sunlit top fold of vest
    cv.hline(3, 7, 4, c("white", 6))        # silver reflective safety tape stripe!
    cv.px(7, 4, c("coolwhite", 4))
    cv.hline(3, 7, 5, c("orange", 4))       # shaded lower fold thickness

    # Item B on top: Worker's Wooden Clipboard & Checklist (x=8..10, y=3..5)
    cv.rect(8, 3, 10, 5, c("cedar", 3))
    cv.px(9, 3, c("steel", 5))              # metal bulldog clip
    cv.rect(8, 4, 9, 5, c("white", 5))      # white inspection sheet

    # Front top cornice lip of locker (y=7)
    cv.hline(2, 11, 7, c("midori", 5))
    cv.hline(8, 11, 7, c("midori", 4))
    cv.px(12, 7, c("midori", 2))

    # 4. Tall Weathered Olive/Grey Steel Locker Door (y=8..27)
    cv.vline(2, 8, 27, c("midori", 4))      # left locker frame stile
    cv.vline(11, 8, 27, c("midori", 2))     # right locker frame stile
    cv.vline(12, 8, 27, c("midori", 1))     # 3/4 right side return wall
    cv.px(12, 16, c("soil", 1))             # subtle underground dampness patina

    # Recessed tall steel door leaf (x=3..10, y=8..26)
    cv.rect(3, 8, 10, 26, c("midori", 3))
    cv.rect(7, 15, 10, 26, c("midori", 2))  # subtle 3/4 door shading gradient
    cv.hline(3, 10, 8, c("midori", 1))      # top recessed door gap shadow
    cv.vline(3, 9, 25, c("midori", 4))      # sunlit left door edge

    # Stamped Steel Nameplate Holder & ID Tag (x=5..8, y=9..10)
    cv.rect(5, 9, 8, 10, c("steel", 3))
    cv.hline(6, 7, 9, c("white", 5))        # paper name slip

    # Upper Stamped Vent Louvers (x=4..9, y=12..14)
    for ly in (12, 14):
        cv.hline(4, 9, ly, c("midori", 0))
        cv.hline(4, 9, ly + 1, c("midori", 4))

    # Rail Safety Green-Cross Sticker on Left of Door (x=4..5, y=17..18)
    cv.rect(4, 17, 5, 18, c("white", 5))
    cv.px(4, 17, c("green", 4))
    cv.px(5, 18, c("yellow", 4))

    # Recessed Door Handle & Heavy Brass Padlock on Clasp (x=8..10, y=16..19)
    cv.vline(8, 16, 18, c("kuro", 1))       # recessed handle pocket
    cv.rect(9, 16, 10, 17, c("steel", 4))   # steel padlock staple/hasp
    cv.px(9, 17, c("steel", 6))             # steel shackle loop
    # Brass padlock hanging at (x=9..10, y=18..19)
    cv.rect(9, 18, 10, 19, c("yellow", 4))
    cv.px(9, 18, c("yellow", 5))
    cv.px(10, 19, c("orange", 3))           # shaded brass corner

    # Lower Stamped Vent Louvers (x=4..9, y=21..24)
    for ly in (21, 23):
        cv.hline(4, 9, ly, c("midori", 0))
        cv.hline(4, 9, ly + 1, c("midori", 4))

    # Subtle weathered scuffs & rust along bottom door edge (y=25..26)
    cv.px(4, 26, c("soil", 2))
    cv.px(5, 26, c("ibushi", 2))
    cv.px(9, 25, c("ibushi", 2))
    cv.hline(3, 10, 26, c("midori", 1))

    # 5. Bottom Frame & Short Industrial Steel Locker Legs (y=27..29)
    cv.hline(2, 12, 27, c("midori", 2))
    # Left & right sturdy angle-iron legs with dark floor clearance between them
    cv.rect(2, 28, 3, 29, c("kuro", 1))
    cv.px(2, 28, c("ibushi", 3))
    cv.rect(10, 28, 12, 29, c("kuro", 1))
    cv.px(10, 28, c("ibushi", 2))
    cv.hline(4, 9, 28, c("ink", 0))

    return cv.save("jp-ogv2-in-ug-locker.png")


# ---------------------------------------------------------------------------
# 6. jp-ogv2-in-mc-meter-box.png (16x32, 1x2)
# Japanese apartment corridor steel utility pipe-shaft / electric-gas meter box
# ---------------------------------------------------------------------------
def build_mc_meter_box(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded apartment corridor floor shadow
    cv.shadow_16x32()

    # 2. Pale-grey utility steel outer silhouette & 3/4 right return (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("steel", 2))
    cv.px(12, 2, c("steel", 2))
    cv.vline(1, 2, 28, c("steel", 1))
    cv.vline(13, 3, 28, c("ibushi", 0))

    # 3. Visible Narrow 3/4 Top Steel Housing Plane (y=2..6, 5px deep + drip brow y=7)
    cv.rect(2, 2, 11, 6, c("coolwhite", 4))
    cv.hline(2, 10, 2, c("white", 6))       # sunlit NW housing edge
    cv.vline(2, 2, 6, c("white", 6))
    cv.vline(11, 2, 6, c("steel", 4))
    cv.vline(12, 3, 6, c("steel", 2))       # 3/4 right housing slope
    # Twin top utility conduit riser collars / inspection seam on top deck
    cv.rect(4, 3, 5, 4, c("steel", 3))
    cv.px(4, 3, c("coolwhite", 5))
    cv.rect(8, 3, 9, 4, c("steel", 3))
    cv.px(8, 3, c("coolwhite", 5))
    cv.hline(3, 10, 5, c("coolwhite", 3))
    # Projecting rain-drip steel cornice (y=7)
    cv.hline(2, 10, 7, c("white", 6))
    cv.px(11, 7, c("coolwhite", 4))
    cv.px(12, 7, c("steel", 3))

    # 4. Twin Pale-Grey Metal Access Doors (y=8..26, x=2..11) + 3/4 Right Wall (x=12)
    cv.vline(2, 8, 27, c("coolwhite", 5))   # sunlit left cabinet frame
    cv.vline(11, 8, 27, c("steel", 4))      # right cabinet frame
    cv.vline(12, 8, 27, c("steel", 2))      # 3/4 right side return wall
    cv.px(12, 14, c("steel", 1))
    cv.px(12, 22, c("steel", 1))

    # Left Door (x=3..6, y=8..26) & Right Door (x=7..10, y=8..26)
    cv.rect(3, 8, 6, 26, c("coolwhite", 4))
    cv.rect(7, 8, 10, 26, c("coolwhite", 3))
    cv.hline(3, 10, 8, c("steel", 2))       # recessed top door reveal
    cv.hline(3, 10, 26, c("steel", 2))      # bottom door seam
    # Crisp vertical center split between twin doors!
    cv.vline(6, 8, 26, c("steel", 2))       # center split shadow
    cv.vline(7, 9, 25, c("white", 5))       # sunlit leading edge of right door
    # Door hinge knuckles on outer stiles (x=2 & x=11 at y=11, 23)
    for hy in (11, 23):
        cv.px(2, hy, c("steel", 3))
        cv.px(11, hy, c("steel", 2))

    # Recessed Glass Meter Dial Window on Upper Left Door (x=3..5, y=10..13)
    cv.rect(3, 10, 5, 13, c("steel", 1))    # dark rubber/metal window gasket
    cv.rect(4, 11, 5, 12, c("glass", 1))    # dark recessed meter glass
    cv.px(4, 11, c("white", 6))             # tiny digital/wheel kWh digits
    cv.px(5, 11, c("glass", 5))             # glass glint
    cv.px(5, 12, c("red", 4))               # red spinning meter indicator pip!

    # Warning Sticker & Unit Utility Plate on Upper Right Door (x=8..10, y=10..14)
    # Yellow/red gas & electric caution sticker (x=8..9, y=10..11)
    cv.px(8, 10, c("yellow", 5))
    cv.px(9, 10, c("orange", 4))
    cv.px(8, 11, c("red", 4))
    cv.px(9, 11, c("yellow", 4))
    # Blue/white apartment "MB / 201" utility badge (x=8..10, y=13)
    cv.px(8, 13, c("blue", 4))
    cv.px(9, 13, c("white", 6))
    cv.px(10, 13, c("blue", 3))

    # Twin Flush Stainless Key/Thumb Latches (x=5 & x=8, y=17..18)
    cv.px(5, 17, c("steel", 1))
    cv.px(5, 18, c("white", 6))
    cv.px(8, 17, c("steel", 1))
    cv.px(8, 18, c("white", 6))

    # Lower Gas-Safety Ventilation Louvers on Both Doors (y=21..24)
    for ly in (21, 23):
        cv.hline(3, 5, ly, c("steel", 2))
        cv.hline(3, 5, ly + 1, c("white", 5))
        cv.hline(8, 10, ly, c("steel", 2))
        cv.hline(8, 10, ly + 1, c("coolwhite", 4))

    # 5. Concrete Corridor Curb Plinth (y=27..29)
    cv.hline(2, 12, 27, c("steel", 3))
    cv.hline(2, 12, 28, c("concrete", 3))
    cv.hline(2, 6, 28, c("concrete", 4))
    cv.hline(1, 13, 29, c("pavement", 1))

    return cv.save("jp-ogv2-in-mc-meter-box.png")


# ---------------------------------------------------------------------------
# 7. jp-ogv2-in-mc-delivery-box.png (32x48, 2x3)
# Modern Japanese apartment lobby parcel-delivery locker bank (宅配ボックス)
# ---------------------------------------------------------------------------
def build_mc_delivery_box(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 48, ramps)
    c = cv.c

    # 1. Grounded Lobby Cast Shadow (x=2..30, y=44..47 + right side spill)
    cv.rect(2, 44, 30, 47, c("asphalt", 0))
    cv.rect(4, 45, 28, 46, c("ink", 0))
    cv.rect(27, 40, 31, 45, c("asphalt", 0))
    cv.vline(29, 41, 44, c("ink", 0))
    cv.px(2, 47, CLEAR)
    cv.px(31, 40, CLEAR)
    cv.px(30, 47, CLEAR)

    # 2. Outer Charcoal & Brushed-Silver Silhouette (Front x=2..26, 3/4 Right Wall x=27..29)
    cv.hline(4, 27, 2, c("kuro", 2))
    cv.px(3, 3, c("kuro", 2))
    cv.px(28, 3, c("kuro", 1))
    cv.vline(1, 5, 44, c("kuro", 1))
    cv.vline(29, 4, 44, c("kuro", 0))

    # 3. Sunlit Cool-Silver & Charcoal 3/4 Top Roof Plane (y=3..9, 7px deep!)
    for y in range(3, 9):
        sh = 1 if y <= 4 else 0
        x0 = 2 + sh
        x1 = 27 + sh
        for x in range(x0, x1 + 1):
            # Charcoal outer border + sunlit brushed aluminum roof deck
            if y == 3 or x in (x0, x1):
                col = c("kuro", 3) if x < 20 else c("kuro", 2)
            else:
                band = (x + y * 2) % 7
                col = c("white", 6) if band == 0 else (c("coolwhite", 5) if band in (1, 2) else c("coolwhite", 4))
                if x >= 22:
                    col = c("steel", 5) if band < 3 else c("steel", 4)
            cv.px(x, y, col)
    # 3-column modular expansion seams on roof plane (x=10, 18)
    cv.vline(10, 4, 8, c("steel", 3))
    cv.vline(18, 4, 8, c("steel", 3))
    # Wireless LTE status module on center-rear of roof (x=13..15, y=4..5)
    cv.rect(13, 4, 15, 5, c("kuro", 2))
    cv.px(14, 4, c("teal", 5))

    # Sunlit Front Cornice & Downlight Strip (y=9)
    cv.hline(2, 26, 9, c("white", 6))
    cv.hline(11, 17, 9, c("glass", 6))      # subtle cyan glow above keypad column
    cv.hline(21, 26, 9, c("coolwhite", 5))
    cv.hline(27, 28, 9, c("steel", 3))

    # 4. Dark Charcoal Takuhai-Box Fascia Header (y=10..11, x=2..26)
    cv.rect(2, 10, 26, 11, c("kuro", 1))
    # Iconic parcel-box green/cyan emblem + clean white lettering pips
    cv.rect(4, 10, 5, 11, c("teal", 4))
    cv.px(4, 10, c("green", 5))
    for lx in (7, 8, 10, 12, 13, 15):
        cv.px(lx, 10, c("white", 6))
    cv.hline(20, 24, 10, c("coolwhite", 4))
    cv.rect(27, 10, 28, 11, c("kuro", 2))

    # 5. Shaded 3/4 Right-Side Return Wall (x=27..28, y=12..43)
    for y in range(12, 44):
        cv.px(27, y, c("ibushi", 2))
        cv.px(28, y, c("kuro", 1))
    for sy in (21, 30):
        cv.hline(27, 28, sy, c("kuro", 0))   # modular side horizontal seams

    # Frame stiles between the 3 columns (x=2, x=10, x=18, x=26)
    cv.vline(2, 12, 42, c("kuro", 2))
    cv.vline(10, 12, 42, c("kuro", 2))
    cv.vline(18, 12, 42, c("kuro", 2))
    cv.vline(26, 12, 42, c("kuro", 2))

    # Helper to draw a sleek numbered steel parcel compartment door
    def draw_locker_door(
        x0: int, x1: int, y0: int, y1: int,
        occupied: bool, peep_window: bool = False, tall_handle: bool = False
    ) -> None:
        # Door panel fill with subtle left-to-right 3/4 metallic gradient
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                col = c("coolwhite", 4) if x < (x0 + x1) // 2 else c("steel", 5)
                if x >= 22:
                    col = c("steel", 4)
                cv.px(x, y, col)
        cv.hline(x0, x1, y0, c("white", 6) if x0 < 18 else c("coolwhite", 5))  # top bevel
        cv.hline(x0, x1, y1, c("steel", 2))                                    # bottom seam
        cv.vline(x0, y0, y1, c("coolwhite", 5))                                # left bevel
        # Number plate pip in top-left of door
        cv.px(x0 + 1, y0 + 1, c("steel", 2))
        cv.px(x0 + 2, y0 + 1, c("white", 6))
        # Electronic lock status LED (orange = parcel inside, green = empty)
        led_x = x1 - 1 if x0 < 18 else x0 + 1
        led_y = (y0 + y1) // 2
        cv.px(led_x, led_y, c("orange", 5) if occupied else c("green", 4))
        cv.px(led_x, led_y + 1, c("kuro", 1))  # flush magnetic latch recess
        # Optional narrow smoked-glass parcel inspection slit
        if peep_window and (y1 - y0) >= 6:
            px_w = (x0 + x1) // 2 + 1
            cv.vline(px_w, y0 + 2, y1 - 2, c("kuro", 1))
            if occupied:
                cv.px(px_w, y1 - 2, c("cedar", 5))  # kraft parcel visible inside!
        if tall_handle:
            hx = x0 + 1
            cv.vline(hx, y0 + 3, y0 + 6, c("kuro", 1))
            cv.vline(hx + 1, y0 + 3, y0 + 6, c("white", 6))

    # --- LEFT COLUMN (x=3..9): 4 Small & Medium Numbered Doors ---
    draw_locker_door(3, 9, 12, 18, occupied=False, peep_window=False)
    draw_locker_door(3, 9, 19, 25, occupied=True, peep_window=True)
    draw_locker_door(3, 9, 26, 33, occupied=False, peep_window=True)
    draw_locker_door(3, 9, 34, 42, occupied=True, peep_window=True)

    # --- CENTER COLUMN (x=11..17): Glowing Cyan Touch-Keypad Console + Lower Medium Door ---
    cv.rect(11, 12, 17, 30, c("kuro", 1))
    cv.hline(11, 17, 12, c("kuro", 3))
    # Recessed Glowing Cyan LCD Touch-Keypad (x=12..16, y=14..20)
    cv.rect(12, 14, 16, 20, c("glass", 5))
    cv.hline(12, 16, 14, c("white", 6))     # bright screen header
    # Glowing cyan UI buttons & numeric keypad grid on touchscreen
    cv.px(12, 15, c("teal", 5))
    cv.px(14, 15, c("glass", 6))
    cv.px(16, 15, c("teal", 5))
    for ky in (17, 19):
        for kx in (12, 14, 16):
            cv.px(kx, ky, c("white", 6))
    cv.hline(12, 16, 20, c("teal", 4))
    # IC-Card Resident Key Reader (x=12..13, y=22..23) + Barcode Scanner / Receipt Slot (x=15..16)
    cv.rect(12, 22, 13, 23, c("teal", 4))
    cv.px(12, 22, c("green", 5))            # contactless IC glow
    cv.px(15, 22, c("red", 4))              # optical barcode reader laser pip
    cv.hline(15, 16, 24, c("white", 6))     # thermal delivery slip slot
    # Physical stainless wake/assist buttons (y=27..28)
    cv.hline(12, 16, 27, c("steel", 4))
    cv.px(13, 27, c("coolwhite", 5))
    cv.px(15, 27, c("green", 4))
    cv.hline(11, 17, 30, c("kuro", 0))

    # Lower Center Medium Parcel Compartment (x=11..17, y=31..42)
    draw_locker_door(11, 17, 31, 42, occupied=False, peep_window=True)

    # --- RIGHT COLUMN (x=19..25): 2 Medium Doors + 1 Tall Heavy-Parcel Door ---
    draw_locker_door(19, 25, 12, 20, occupied=True, peep_window=True)
    draw_locker_door(19, 25, 21, 29, occupied=False, peep_window=True)
    draw_locker_door(19, 25, 30, 42, occupied=True, peep_window=True, tall_handle=True)

    # 6. Heavy Charcoal Base Plinth & Stainless Trim (y=43..45)
    cv.hline(2, 26, 43, c("steel", 3))
    cv.rect(2, 44, 28, 45, c("kuro", 1))
    cv.hline(2, 28, 45, c("kuro", 0))

    return cv.save("jp-ogv2-in-mc-delivery-box.png")


# ---------------------------------------------------------------------------
# 8. jp-ogv2-in-cs-generator.png (32x32, 2x2)
# Construction-site portable yellow-and-charcoal diesel/gasoline power generator
# ---------------------------------------------------------------------------
def build_cs_generator(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # 1. Grounded Construction-Site Cast Shadow (x=3..29, y=26..30)
    cv.rect(3, 26, 29, 30, c("asphalt", 0))
    cv.rect(5, 27, 27, 29, c("ink", 0))
    cv.rect(25, 23, 30, 28, c("asphalt", 0))
    cv.vline(28, 24, 27, c("ink", 0))
    cv.px(3, 30, CLEAR)
    cv.px(30, 23, CLEAR)
    cv.px(29, 30, CLEAR)

    # 2. Rear Roll-Cage Bars (drawn behind fuel tank for true 3D cage layering)
    # Rear horizontal bar (x=6..26, y=3..4) & Rear-right vertical post (x=26..27, y=4..24)
    cv.hline(6, 26, 3, c("steel", 4))
    cv.hline(6, 26, 4, c("kuro", 1))
    cv.vline(26, 4, 24, c("steel", 3))
    cv.vline(27, 4, 24, c("kuro", 0))

    # Fold-down left transport handle stub (x=1..3, y=15..17)
    cv.hline(1, 3, 15, c("yellow", 4))
    cv.hline(1, 3, 16, c("kuro", 1))
    cv.px(1, 15, c("yellow", 5))

    # 3. Visible Ribbed Yellow Fuel-Tank Top Surface (x=6..24, y=5..10, 6px deep!) + Red Filler Cap
    for y in range(5, 11):
        sh = 1 if y <= 6 else 0
        for x in range(5 + sh, 19 + sh):
            # Longitudinal stamped ribs across yellow top fuel tank
            if y in (5, 7, 9):
                col = c("yellow", 5) if x < 14 else c("yellow", 4)
            else:
                col = c("yellow", 4) if x < 14 else c("orange", 4)
            cv.px(x, y, col)

    # Prominent Red Knurled Fuel Filler Cap on Top-Left of Tank (x=9..12, y=4..7)
    cv.rect(9, 5, 12, 7, c("kuro", 1))      # black rubber collar
    cv.rect(9, 4, 12, 6, c("red", 3))
    cv.hline(10, 11, 4, c("red", 5))        # sunlit red cap highlight
    cv.hline(9, 12, 5, c("red", 4))
    # Tiny fuel-level sight glass gauge on tank top (x=15..16, y=7)
    cv.px(15, 7, c("white", 6))
    cv.px(16, 7, c("orange", 4))

    # Top-Right Charcoal Exhaust Muffler & Chrome Spark-Arrestor Spout (x=19..25, y=5..10)
    cv.rect(19, 5, 25, 10, c("kuro", 2))
    cv.hline(19, 24, 5, c("steel", 4))
    cv.hline(20, 23, 6, c("steel", 5))      # cylindrical muffler highlight
    for mx in (20, 22, 24):
        cv.px(mx, 8, c("kuro", 0))          # perforated heat-shield holes
    cv.px(25, 5, c("coolwhite", 5))         # exhaust tailpipe tip
    cv.px(25, 6, c("steel", 3))

    # 4. Shaded 3/4 Right-Side Cooling Louver Side Panel (x=23..26, y=10..23)
    cv.rect(23, 10, 25, 23, c("kuro", 2))
    cv.hline(23, 25, 11, c("yellow", 3))    # yellow upper tank skirt on 3/4 side
    cv.hline(23, 25, 12, c("orange", 3))
    # Stamped cooling louver vents on shaded 3/4 side panel
    for ly in (14, 16, 18, 20, 22):
        cv.hline(24, 25, ly, c("kuro", 0))
        cv.px(24, ly - 1, c("steel", 3))

    # 5. Front Engine Block (Left) & Outlet Socket Panel (Right) (x=5..21, y=12..24)
    # Yellow upper cowling skirt under front roll bar (y=12..13)
    cv.hline(5, 21, 12, c("yellow", 4))
    cv.hline(5, 12, 12, c("yellow", 5))
    cv.hline(5, 12, 13, c("orange", 4))

    # --- LEFT FRONT: Shaded Charcoal Engine Block & Recoil Pull-Starter (x=5..12, y=14..24) ---
    cv.rect(5, 14, 12, 24, c("kuro", 2))
    cv.vline(5, 14, 23, c("yellow", 4))     # yellow left housing cheek
    # Circular ventilated recoil starter housing (x=6..11, y=15..21)
    cv.rect(7, 15, 10, 21, c("kuro", 1))
    cv.rect(6, 16, 11, 20, c("kuro", 1))
    cv.hline(7, 10, 15, c("steel", 3))
    cv.px(8, 18, c("steel", 5))             # silver starter center hub
    cv.px(9, 18, c("steel", 4))
    for vx, vy in ((7, 17), (10, 17), (7, 19), (10, 19)):
        cv.px(vx, vy, c("kuro", 0))         # radial intake slots
    # Red T-grip recoil pull handle at top-right of starter (x=11..12, y=15)
    cv.px(11, 15, c("red", 5))
    cv.px(12, 15, c("red", 3))
    # Yellow oil dipstick cap at bottom-left of crankcase (x=6, y=23)
    cv.px(6, 23, c("yellow", 5))
    cv.px(7, 23, c("orange", 4))

    # --- RIGHT FRONT: Breaker, Voltmeter & Front Outlet Sockets (x=13..21, y=13..24) ---
    cv.rect(13, 13, 21, 24, c("kuro", 1))
    cv.vline(13, 13, 24, c("kuro", 0))
    # Analog voltmeter gauge (x=14..16, y=14..15)
    cv.rect(14, 14, 16, 15, c("white", 6))
    cv.px(15, 14, c("green", 4))
    cv.px(16, 15, c("red", 4))
    # Red engine rocker switch & green AC pilot LED (x=18..20, y=14..15)
    cv.px(18, 14, c("red", 5))
    cv.px(18, 15, c("red", 3))
    cv.px(20, 14, c("green", 5))
    cv.px(20, 15, c("steel", 4))

    # Twin Weatherproof AC Outlet Sockets (x=14..16 and x=18..20, y=17..20)
    for ox in (14, 18):
        cv.hline(ox, ox + 2, 17, c("blue", 4))      # blue flip-cap top
        cv.rect(ox, 18, ox + 2, 20, c("steel", 3))  # metal socket bezel
        cv.px(ox + 1, 19, c("kuro", 0))             # dark prong receptacle
        cv.px(ox + 1, 18, c("coolwhite", 5))
    # Brass ground lug & circuit breaker pip (y=22)
    cv.px(15, 22, c("yellow", 5))
    cv.px(19, 22, c("steel", 5))

    # Yellow/black hazard stripe along bottom chassis rail (x=6..21, y=24)
    for x in range(6, 22):
        cv.px(x, 24, c("yellow", 4) if (x // 2) % 2 == 0 else c("kuro", 0))

    # 6. Foreground Tubular Steel Roll-Cage Frame (drawn over body for authentic depth!)
    # Slanted top-left & top-right cage bars connecting rear y=4 to front y=10
    for step, y in enumerate(range(4, 10)):
        lx = 5 - (step // 2)
        rx = 25 - (step // 2)
        cv.px(lx, y, c("steel", 5))
        cv.px(lx + 1, y, c("kuro", 1))
        cv.px(rx, y, c("steel", 4))
        cv.px(rx + 1, y, c("kuro", 1))

    # Front horizontal top roll-bar (x=3..23, y=10..11)
    cv.hline(3, 22, 10, c("coolwhite", 5))
    cv.px(3, 10, c("steel", 4))
    cv.hline(3, 23, 11, c("kuro", 2))

    # Front-left vertical cage post (x=3..4, y=11..25)
    cv.vline(3, 11, 25, c("steel", 5))
    cv.vline(4, 11, 25, c("kuro", 1))

    # Front-right vertical cage post (x=22..23, y=11..25)
    cv.vline(22, 11, 25, c("steel", 4))
    cv.vline(23, 11, 25, c("kuro", 0))

    # Bottom skid bar (x=3..26, y=25)
    cv.hline(3, 22, 25, c("steel", 3))
    cv.hline(23, 26, 24, c("steel", 2))

    # 7. Front Rubber Vibration Foot + Rear/Right Pair of Small Solid-Rubber Wheels
    # Front-left rubber anti-vibration foot (x=4..7, y=26..28)
    cv.rect(4, 26, 7, 28, c("kuro", 0))
    cv.hline(5, 6, 26, c("asphalt", 3))
    cv.px(5, 27, c("kuro", 2))

    # Rear-right wheel peeking at 3/4 back corner (x=25..28, y=23..26)
    cv.rect(25, 23, 28, 26, c("kuro", 0))
    cv.px(26, 24, c("asphalt", 3))
    cv.px(26, 25, c("yellow", 4))           # yellow wheel hub

    # Foreground front-right wheel (x=19..23, y=25..29)
    cv.rect(20, 25, 22, 29, c("kuro", 0))
    cv.rect(19, 26, 23, 28, c("kuro", 0))
    cv.hline(20, 22, 25, c("asphalt", 4))   # rubber tire tread highlight
    cv.rect(20, 26, 21, 27, c("yellow", 4)) # bright yellow wheel rim
    cv.px(21, 27, c("steel", 5))            # axle bolt

    return cv.save("jp-ogv2-in-cs-generator.png")


# ---------------------------------------------------------------------------
# 9. jp-ogv2-in-cs-item-helmet-shelf.png (16x32, 1x2)
# Construction site office wooden/steel hard-hat rack in 3/4 top-down
# ---------------------------------------------------------------------------
def build_cs_helmet_shelf(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded floor shadow
    cv.shadow_16x32()

    # 2. Steel & cedar rack outer silhouette + 3/4 right return (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("steel", 2))
    cv.px(12, 2, c("steel", 1))
    cv.vline(1, 2, 28, c("steel", 1))
    cv.vline(13, 3, 28, c("darkwood", 0))

    # 3. Visible 3/4 Top Wooden/Steel Shelf Plane (y=2..6, 5px deep + lip y=7)
    #    Holding Rolled Cyan/White Architectural Blueprints!
    cv.rect(2, 2, 11, 6, c("cedar", 5))
    cv.hline(2, 10, 2, c("cedar", 6))       # sunlit NW plywood edge
    cv.vline(2, 2, 6, c("steel", 5))        # left angle-iron corner post top
    cv.vline(11, 2, 6, c("steel", 3))       # right angle-iron corner post top
    cv.vline(12, 3, 6, c("cedar", 3))       # 3/4 right shelf thickness

    # Two Rolled Blueprints resting across top shelf (x=4..10, y=2..5)
    cv.hline(4, 9, 2, c("white", 6))        # rear blueprint tube highlight
    cv.hline(4, 9, 3, c("glass", 6))
    cv.px(10, 3, c("blue", 3))              # dark rolled paper spiral end
    cv.hline(4, 9, 4, c("white", 6))        # front blueprint tube highlight
    cv.hline(4, 9, 5, c("glass", 5))
    cv.px(10, 5, c("blue", 2))              # rolled end
    cv.vline(7, 2, 5, c("red", 4))          # red elastic band holding rolls!

    # Sunlit front top shelf edge (y=7) + Japanese "安全第一" Green-Cross Safety Fascia (y=8)
    cv.hline(2, 11, 7, c("cedar", 6))
    cv.px(2, 7, c("steel", 5))
    cv.px(11, 7, c("steel", 4))
    cv.px(12, 7, c("cedar", 3))

    cv.hline(2, 11, 8, c("white", 6))
    cv.px(3, 8, c("green", 4))
    cv.px(4, 8, c("green", 5))
    cv.hline(6, 9, 8, c("green", 4))        # green safety motto bar
    cv.px(12, 8, c("steel", 2))

    # 4. Steel Frame Uprights & 3/4 Side Panel (y=9..27)
    cv.vline(2, 9, 27, c("steel", 5))       # sunlit front-left steel angle post
    cv.vline(11, 9, 27, c("steel", 3))      # front-right steel angle post
    cv.vline(12, 9, 27, c("cedar", 2))      # 3/4 right wooden side wall
    for sy in (14, 20, 27):
        cv.px(12, sy, c("steel", 2))        # steel shelf bracket bolts on side

    # Helper for 4x4 hard-hat dome with brim & green safety cross/stripe
    def draw_helmet(x0: int, y0: int, yellow_hat: bool) -> None:
        if yellow_hat:
            # Crown (2px wide at y0, 4px wide at y0+1..y0+2, 4px brim at y0+3)
            cv.hline(x0 + 1, x0 + 2, y0, c("yellow", 5))
            cv.rect(x0, y0 + 1, x0 + 3, y0 + 2, c("yellow", 4))
            cv.px(x0, y0 + 1, c("yellow", 5))           # sunlit dome catchlight
            cv.px(x0 + 2, y0 + 1, c("green", 4))        # green safety cross stripe!
            cv.px(x0 + 2, y0 + 2, c("green", 4))
            cv.hline(x0, x0 + 3, y0 + 3, c("orange", 4))  # visor brim
        else:
            cv.hline(x0 + 1, x0 + 2, y0, c("white", 6))
            cv.rect(x0, y0 + 1, x0 + 3, y0 + 2, c("coolwhite", 5))
            cv.px(x0, y0 + 1, c("white", 6))
            cv.px(x0 + 2, y0 + 1, c("green", 4))        # green safety cross stripe!
            cv.px(x0 + 2, y0 + 2, c("green", 4))
            cv.hline(x0, x0 + 3, y0 + 3, c("coolwhite", 3))

    # --- CUBBY 1 (Upper Open Shelf: y=9..14) ---
    cv.rect(3, 9, 10, 13, c("darkwood", 1))
    cv.hline(3, 10, 9, c("darkwood", 0))    # inner top shadow
    # White supervisor helmet (left, x=3..6) + Yellow worker helmet (right, x=7..10)
    draw_helmet(3, 10, yellow_hat=False)
    draw_helmet(7, 10, yellow_hat=True)
    # Cedar shelf board 1 (y=14)
    cv.hline(3, 10, 14, c("cedar", 5))
    cv.hline(3, 6, 14, c("cedar", 6))

    # --- CUBBY 2 (Middle Open Shelf: y=15..20) ---
    cv.rect(3, 15, 10, 19, c("darkwood", 1))
    cv.hline(3, 10, 15, c("darkwood", 0))
    # Yellow worker helmet (left, x=3..6) + Inspection Clipboard & Binder (right, x=7..10)
    draw_helmet(3, 16, yellow_hat=True)
    # Clipboard leaning in right cubby (x=7..8, y=16..19) + Green safety binder (x=9..10)
    cv.rect(7, 16, 8, 19, c("cedar", 4))
    cv.px(7, 16, c("steel", 5))             # silver clip
    cv.rect(7, 17, 8, 18, c("white", 6))    # white sheet
    cv.vline(9, 16, 19, c("green", 4))      # safety manual spine
    cv.vline(10, 16, 19, c("teal", 3))
    cv.px(9, 17, c("white", 6))
    # Cedar shelf board 2 (y=20)
    cv.hline(3, 10, 20, c("cedar", 5))
    cv.hline(3, 6, 20, c("cedar", 6))

    # --- CUBBY 3 (Lower Open Shelf: y=21..27) ---
    cv.rect(3, 21, 10, 26, c("darkwood", 1))
    cv.hline(3, 10, 21, c("darkwood", 0))
    # White helmet (left, x=3..6, y=23..26) + Upright Rolled Blueprints (right, x=7..10, y=22..26)
    draw_helmet(3, 23, yellow_hat=False)
    # Two upright rolled blueprints tucked into lower-right cubby slot
    cv.vline(8, 22, 26, c("white", 6))
    cv.vline(7, 23, 26, c("glass", 5))
    cv.vline(9, 22, 26, c("glass", 6))
    cv.vline(10, 23, 26, c("blue", 4))
    cv.hline(8, 9, 24, c("red", 4))         # red binder band
    # Bottom cedar shelf board (y=27)
    cv.hline(3, 10, 27, c("cedar", 4))
    cv.hline(3, 6, 27, c("cedar", 5))

    # 5. Steel Angle-Iron Base Rail & Corner Legs (y=28..29)
    cv.hline(2, 12, 28, c("steel", 2))
    cv.rect(2, 28, 3, 29, c("kuro", 1))
    cv.px(2, 28, c("steel", 4))
    cv.rect(10, 28, 12, 29, c("kuro", 1))
    cv.px(10, 28, c("steel", 3))
    cv.hline(4, 9, 29, c("asphalt", 0))

    return cv.save("jp-ogv2-in-cs-item-helmet-shelf.png")


def main() -> None:
    ramps = load_ramps(PALETTE_PATH)
    builders = [
        build_st_ticket_machine,
        build_st_vending,
        build_wh_pallet_rack,
        build_wh_vending_dark,
        build_ug_locker,
        build_mc_meter_box,
        build_mc_delivery_box,
        build_cs_generator,
        build_cs_helmet_shelf,
    ]
    for fn in builders:
        out = fn(ramps)
        print(f"Wrote {out}")


if __name__ == "__main__":
    main()
