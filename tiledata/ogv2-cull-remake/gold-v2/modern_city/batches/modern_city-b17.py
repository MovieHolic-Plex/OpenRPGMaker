#!/usr/bin/env python3
"""Gold-standard 1-pass pixel art generator for micro-batch modern_city-b17.

10 bespoke 3/4 top-down sprites authored individually without shared box templates.
Locked exclusively to harness/object-gen-v2/palettes/hunter-gate.json (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b17_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name} {h}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Minimal pixel canvas with strict bounds checking and zero box templates."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.pix[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.pix[x, y] = c

    def fill(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.pix[x, y] = c

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. mc-in-r10-mart-gondola-snack (32x32) — 과자 곤돌라(노랑)
# ---------------------------------------------------------------------------
def build_mart_gondola_snack() -> None:
    c = Canvas(32, 32)
    org = R["orange"]
    aka = R["aka"]
    mpl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]
    wht = R["white"]
    grn = R["green"]
    blu = R["blue"]

    # Grounded lower-right contact shadow
    c.hline(4, 30, 30, kur[0])
    c.px(30, 29, kur[0])

    # Recessed dark kickplate & leveling feet
    c.fill(3, 28, 28, 29, kur[1])
    c.hline(4, 27, 28, kur[2])
    c.fill(4, 29, 6, 30, stl[1])
    c.fill(25, 29, 27, 30, stl[1])

    # Clear Class A 3/4 yellow/amber gondola top canopy deck (y=3..8, 6px deep!)
    c.hline(3, 28, 3, org[1])
    c.fill(3, 4, 28, 7, org[4])
    c.hline(4, 27, 4, org[5])
    c.vline(3, 4, 7, org[5])
    c.vline(28, 4, 7, org[2])
    # Subtle metal pegboard top divider line across gondola roof
    c.hline(5, 26, 5, org[3])
    # Crisp front lip of top canopy + dark eave shadow
    c.hline(2, 29, 8, org[5])
    c.px(2, 8, org[2])
    c.px(29, 8, org[2])
    c.hline(3, 28, 9, kur[0])

    # Promo snack sign & 2 small display snack boxes resting ON top deck (breaking top silhouette!)
    # Left promo sign standee (x=5..11, y=1..5)
    c.fill(5, 1, 11, 5, org[1])
    c.fill(6, 2, 10, 4, org[5])
    c.hline(6, 10, 2, wht[6])
    c.px(7, 3, mpl[4])
    c.px(9, 3, red[3])
    # Right display carton stack on top plane (x=20..26, y=2..6)
    c.fill(20, 2, 26, 6, mpl[1])
    c.fill(21, 2, 25, 4, mpl[4])
    c.hline(21, 25, 2, aka[6])
    c.fill(21, 5, 25, 5, org[5])

    # Slotted metal side uprights (x=2..3 and x=28..29)
    c.vline(2, 4, 28, kur[0])
    c.vline(3, 8, 28, stl[4])
    c.vline(28, 8, 28, stl[3])
    c.vline(29, 4, 28, kur[0])
    for py in (11, 15, 19, 23, 27):
        c.px(3, py, stl[1])
        c.px(28, py, stl[1])

    # Helper for crisp separated crinkled snack pouches (with 1px dark shelf gap between bags)
    def draw_pouch(x0: int, x1: int, y_top: int, y_bot: int, base, light, dark, accent) -> None:
        c.hline(x0, x1, y_top, light)  # Foil top crimp
        c.fill(x0, y_top + 1, x1, y_bot - 1, base)
        c.vline(x0, y_top + 1, y_bot - 1, light)
        c.vline(x1, y_top + 1, y_bot - 1, dark)
        c.hline(x0, x1, y_bot, dark)
        mx = (x0 + x1) // 2
        my = (y_top + y_bot) // 2
        c.px(mx, my, accent)
        c.px(mx + 1, my, wht[6])

    # Tier 1 (y=10..15): Golden potato chips & honey butter bags
    c.fill(4, 10, 27, 14, kur[0])
    draw_pouch(4, 7, 10, 14, org[4], org[5], org[2], mpl[4])
    draw_pouch(9, 12, 11, 14, org[5], wht[6], org[3], red[3])
    draw_pouch(14, 17, 10, 14, org[3], org[5], org[1], wht[6])
    draw_pouch(19, 22, 10, 14, aka[5], aka[7], aka[3], grn[3])
    draw_pouch(24, 27, 11, 14, mpl[4], org[5], mpl[2], org[5])
    # Yellow shelf channel 1 + white price tags
    c.hline(3, 28, 15, org[4])
    for tx in (5, 10, 15, 20, 25):
        c.px(tx, 15, wht[6])
        c.px(tx + 1, 15, org[5])

    # Tier 2 (y=16..21): Cheese puffs, corn chips & spicy crackers
    c.fill(4, 16, 27, 20, kur[0])
    draw_pouch(4, 8, 16, 20, org[3], org[5], org[1], red[4])
    draw_pouch(10, 13, 17, 20, mpl[3], mpl[5], mpl[1], org[5])
    draw_pouch(15, 18, 16, 20, org[5], wht[6], org[3], grn[3])
    draw_pouch(20, 23, 16, 20, org[4], org[5], org[2], blu[3])
    draw_pouch(25, 27, 17, 20, aka[4], aka[6], aka[2], wht[6])
    c.hline(3, 28, 21, org[4])
    for tx in (6, 11, 16, 21, 25):
        c.px(tx, 21, wht[6])
        c.px(tx + 1, 21, org[5])

    # Tier 3 (y=22..27): Big family multipack snack bags
    c.fill(4, 22, 27, 26, kur[0])
    draw_pouch(4, 8, 22, 26, org[4], org[5], org[2], mpl[3])
    draw_pouch(10, 14, 23, 26, aka[5], org[5], org[2], red[3])
    draw_pouch(16, 21, 22, 26, org[5], wht[6], org[3], blu[4])
    draw_pouch(23, 27, 22, 26, org[3], org[5], org[1], wht[6])
    c.hline(3, 28, 27, org[4])
    c.hline(4, 27, 27, org[5])
    for tx in (6, 12, 18, 24):
        c.px(tx, 27, wht[6])

    c.save("mc-in-r10-mart-gondola-snack")


# ---------------------------------------------------------------------------
# 2. mc-in-r10-mart-gondola-tea (32x32) — 차·음료 곤돌라(초록)
# ---------------------------------------------------------------------------
def build_mart_gondola_tea() -> None:
    c = Canvas(32, 32)
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    tea = R["teal"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]
    wht = R["white"]
    org = R["orange"]

    # Contact shadow
    c.hline(4, 30, 30, kur[0])
    c.px(30, 29, kur[0])

    # Dark green-slate recessed kick base
    c.fill(3, 28, 28, 29, grn[0])
    c.hline(4, 27, 28, kur[2])
    c.fill(4, 29, 6, 30, kur[1])
    c.fill(25, 29, 27, 30, kur[1])

    # Green tea section header banner jutting cleanly at top center (x=7..24, y=1..3)
    c.fill(7, 1, 24, 3, grn[0])
    c.fill(8, 1, 23, 2, grn[3])
    c.hline(8, 23, 1, grn[5])
    c.px(10, 2, grn[5])
    c.px(11, 2, wht[6])
    for hx in (14, 16, 18, 21):
        c.px(hx, 2, wht[6])

    # Clear Class A 3/4 matcha-green & wood gondola top plane (y=3..8, 6px deep!)
    c.hline(3, 28, 3, grn[0])
    c.fill(3, 4, 28, 7, mid[4])
    c.hline(4, 27, 4, mid[6])
    c.hline(7, 24, 4, mid[2])  # Signboard base shadow on top plane
    c.vline(3, 4, 7, mid[5])
    c.vline(28, 4, 7, mid[2])
    c.hline(2, 29, 8, mid[6])
    c.px(2, 8, grn[0])
    c.px(29, 8, grn[0])
    c.hline(3, 28, 9, kur[0])

    # Small display items on top deck (matcha gift box on left, 6-pack caps on right)
    c.fill(5, 3, 9, 6, cha[2])
    c.fill(5, 3, 8, 5, cha[6])
    c.px(6, 4, grn[4])
    c.px(7, 4, wht[6])
    # 6-pack green bottle caps seen from above on right
    c.fill(21, 4, 26, 6, fol[1])
    for cx in (21, 23, 25):
        c.px(cx, 4, grn[5])
        c.px(cx, 6, grn[4])

    # Dark green outer side uprights
    c.vline(2, 4, 28, grn[0])
    c.vline(3, 8, 28, mid[3])
    c.vline(28, 8, 28, mid[2])
    c.vline(29, 4, 28, grn[0])

    # Tier 1 (y=10..15): Crisp Tea Boxes (Matcha, Sencha, Barley, Oolong, Mint) with 1px gaps
    c.fill(4, 10, 27, 14, kur[0])
    tea_boxes = [
        (4, 7, mid[4], mid[6], mid[2], wht[6]),
        (9, 12, grn[3], grn[5], grn[1], wht[6]),
        (14, 17, cha[5], cha[7], cha[3], grn[4]),
        (19, 22, mid[5], mid[7], mid[3], grn[2]),
        (24, 27, tea[3], tea[5], tea[1], wht[6]),
    ]
    for x0, x1, body, hi, sh, lbl in tea_boxes:
        c.fill(x0, 10, x1, 14, body)
        c.hline(x0, x1, 10, hi)
        c.vline(x0, 10, 14, hi)
        c.vline(x1, 11, 14, sh)
        c.vline(x0 + 1, 11, 13, lbl)
        c.px(x0 + 2, 12, grn[4] if lbl == wht[6] else wht[6])

    c.hline(3, 28, 15, mid[5])
    for tx in (6, 12, 18, 24):
        c.px(tx, 15, wht[6])
        c.px(tx + 1, 15, grn[4])

    # Tier 2 (y=16..21): Sculpted 500ml Green Tea PET Bottles (distinct caps + 1px dark gaps!)
    c.fill(4, 16, 27, 20, kur[0])
    bottles_500 = [
        (4, grn[5], grn[4], grn[2], wht[6]),
        (7, wht[6], fol[5], fol[3], mid[6]),
        (10, grn[5], grn[5], grn[3], wht[6]),
        (13, grn[4], mid[5], mid[3], grn[4]),
        (16, tea[5], tea[4], tea[2], wht[6]),
        (19, org[5], cha[5], cha[3], org[5]),
        (22, grn[5], fol[4], fol[2], wht[6]),
        (25, wht[6], grn[4], grn[2], grn[5]),
    ]
    for bx, cap_c, bhi, bsh, lbl_c in bottles_500:
        c.px(bx, 16, cap_c)         # Distinct screw cap!
        c.vline(bx, 17, 20, bhi)    # Lit left cylinder edge
        c.vline(bx + 1, 17, 20, bsh)  # Shaded right cylinder edge
        c.px(bx, 19, lbl_c)         # Crisp PET label band
        c.px(bx + 1, 19, mid[4])

    c.hline(3, 28, 21, mid[5])
    for tx in (5, 11, 17, 23):
        c.px(tx, 21, wht[6])
        c.px(tx + 1, 21, grn[4])

    # Tier 3 (y=22..27): Large 1.5L Family Green Tea & Barley Tea PET Bottles (3px wide + 1px gap!)
    c.fill(4, 22, 27, 26, kur[0])
    bottles_1500 = [
        (4, grn[5], grn[5], grn[3], grn[1], wht[6]),
        (8, wht[6], fol[5], fol[3], fol[1], mid[6]),
        (12, grn[4], grn[4], grn[2], grn[1], wht[6]),
        (16, org[5], cha[6], cha[4], cha[2], org[5]),
        (20, tea[5], tea[5], tea[3], tea[1], wht[6]),
        (24, grn[5], mid[6], mid[4], mid[2], grn[3]),
    ]
    for bx, cap_c, bhi, bmid, bsh, lbl in bottles_1500:
        c.px(bx + 1, 22, cap_c)  # Centered bottle cap + neck!
        c.vline(bx, 23, 26, bhi)
        c.vline(bx + 1, 23, 26, bmid)
        c.vline(bx + 2, 23, 26, bsh)
        c.px(bx, 25, wht[6])
        c.px(bx + 1, 25, lbl)
        c.px(bx + 2, 25, grn[2])

    c.hline(3, 28, 27, mid[4])
    c.hline(4, 27, 27, mid[6])
    for tx in (7, 15, 23):
        c.px(tx, 27, wht[6])

    c.save("mc-in-r10-mart-gondola-tea")


# ---------------------------------------------------------------------------
# 3. mc-in-r10-mart-liquor-fridge (32x32) — 소주·맥주 냉장고
# ---------------------------------------------------------------------------
def build_mart_liquor_fridge() -> None:
    c = Canvas(32, 32)
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    grn = R["green"]
    fol = R["foliage"]
    org = R["orange"]
    cha = R["cha"]
    blu = R["blue"]
    nav = R["navy"]
    wht = R["white"]
    red = R["red"]

    # Grounded lower-right contact shadow + leveling feet
    c.hline(4, 30, 30, kur[0])
    c.px(30, 29, kur[0])
    c.fill(4, 29, 6, 30, kur[1])
    c.fill(25, 29, 27, 30, kur[1])

    # Top-mounted compressor housing on upper-left with dark material outline
    c.fill(5, 1, 15, 4, stl[0])
    c.fill(6, 2, 14, 3, stl[4])
    c.hline(6, 14, 1, stl[5])
    c.px(5, 1, TRANSPARENT)
    c.px(15, 1, TRANSPARENT)
    for vx in (7, 9, 11, 13):
        c.px(vx, 2, kur[0])
        c.px(vx, 3, stl[2])

    # Main Class A 3/4 refrigerator roof plane (y=3..7, 5px deep)
    c.hline(3, 28, 2, stl[1])
    c.fill(3, 3, 28, 7, stl[4])
    c.hline(16, 27, 3, stl[5])
    c.vline(3, 3, 7, stl[5])
    c.vline(28, 3, 7, stl[2])
    # Re-stamp compressor housing cleanly over left roof
    c.fill(5, 1, 15, 4, stl[1])
    c.fill(6, 1, 14, 3, stl[4])
    c.hline(6, 14, 1, stl[6])
    for vx in (7, 9, 11, 13):
        c.px(vx, 2, kur[0])
        c.px(vx, 3, stl[2])
    c.hline(5, 15, 4, stl[1])
    # Front roof overhang bezel
    c.hline(2, 29, 7, stl[6])
    c.px(2, 7, stl[1])
    c.px(29, 7, stl[1])

    # Illuminated blue/cyan LED chilled-liquor header fascia (y=8..9)
    c.vline(2, 3, 29, stl[0])
    c.vline(29, 3, 29, kur[0])
    c.fill(3, 8, 28, 9, nav[2])
    c.fill(4, 8, 27, 9, blu[3])
    c.hline(5, 26, 8, blu[5])
    c.px(6, 8, grn[5])
    c.px(6, 9, grn[4])
    c.px(8, 8, org[5])
    c.px(8, 9, org[4])
    for lx in (11, 13, 15, 18, 20, 22, 25):
        c.px(lx, 8, wht[6])
        c.px(lx, 9, gls[6])

    # Outer door frame & central mullion (twin glass doors: x=3..15, x=16..28, y=10..26)
    c.fill(3, 10, 28, 26, stl[4])
    c.vline(3, 10, 26, stl[5])
    c.vline(15, 10, 26, stl[2])
    c.vline(16, 10, 26, stl[5])
    c.vline(28, 10, 26, stl[2])
    c.hline(3, 28, 10, stl[1])
    c.hline(3, 28, 26, stl[3])

    # Chilled dark-blue glass interior panes (left: x=4..14, right: x=17..27, y=11..25)
    for px0, px1 in ((4, 14), (17, 27)):
        c.fill(px0, 11, px1, 25, gls[0])
        c.hline(px0, px1, 11, gls[3])

    # --- Shelf 1 (y=12..15): Silver & Blue Beer Cans ---
    for px0 in (4, 17):
        for cx, accent in ((px0, blu[4]), (px0 + 3, stl[5]), (px0 + 6, org[4]), (px0 + 9, blu[5])):
            c.px(cx, 12, wht[6])
            c.px(cx + 1, 12, stl[5])
            c.vline(cx, 13, 14, stl[6])
            c.vline(cx + 1, 13, 14, stl[4])
            c.px(cx, 13, accent)
        c.hline(px0, px0 + 10, 15, stl[4])

    # --- Shelf 2 (y=16..20): Iconic Green Korean Soju Bottles ---
    for px0 in (4, 17):
        for sx, cap in ((px0, red[4]), (px0 + 3, wht[6]), (px0 + 6, grn[5]), (px0 + 9, red[4])):
            c.px(sx, 16, cap)
            c.vline(sx, 17, 19, grn[4])
            c.vline(sx + 1, 17, 19, fol[2])
            c.px(sx, 18, wht[6])
            c.px(sx + 1, 18, fol[6])
        c.hline(px0, px0 + 10, 20, stl[4])

    # --- Shelf 3 (y=21..25): Amber Beer Bottles ---
    for px0 in (4, 17):
        for bx in (px0, px0 + 3, px0 + 6, px0 + 9):
            c.px(bx, 21, org[5])
            c.vline(bx, 22, 24, org[3])
            c.vline(bx + 1, 22, 24, org[1])
            c.px(bx, 23, cha[7])
            c.px(bx + 1, 23, org[4])
        c.hline(px0, px0 + 10, 25, stl[5])

    # Delicate diagonal glass sheen positioned in gaps so every bottle reads cleanly
    for gx, gy in ((6, 11), (5, 12), (9, 16), (8, 17), (19, 11), (18, 12), (22, 16), (21, 17)):
        c.px(gx, gy, gls[5])

    # Twin vertical chrome grab handles near center mullion
    c.vline(14, 15, 20, wht[6])
    c.px(14, 15, stl[4])
    c.px(14, 20, stl[4])
    c.vline(17, 15, 20, wht[6])
    c.px(17, 15, stl[4])
    c.px(17, 20, stl[4])

    # Bottom compressor intake louver grille (y=27..29)
    c.fill(3, 27, 28, 29, kur[2])
    c.hline(4, 23, 27, kur[0])
    c.hline(4, 23, 29, kur[0])
    c.px(25, 28, grn[4])
    c.px(26, 28, gls[5])
    c.px(27, 28, gls[6])

    c.save("mc-in-r10-mart-liquor-fridge")


# ---------------------------------------------------------------------------
# 4. mc-in-r10-mart-rice-pallet (32x32) — 쌀 포대 팔레트
# ---------------------------------------------------------------------------
def build_mart_rice_pallet() -> None:
    c = Canvas(32, 32)
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    flw = R["floorwood"]
    wod = R["wood"]
    ear = R["earth"]
    grn = R["green"]
    mpl = R["maple"]
    kur = R["kuro"]
    wht = R["white"]

    # Stepped floor contact shadow around wooden pallet
    c.hline(3, 30, 30, kur[0])
    c.px(30, 29, kur[0])
    c.px(30, 28, kur[0])

    # --- Wooden Warehouse Pallet (y=24..29) ---
    c.fill(2, 24, 29, 25, ear[4])
    c.hline(2, 29, 24, cha[6])
    for sx in (5, 10, 15, 20, 25):
        c.vline(sx, 24, 25, wod[2])
    c.hline(2, 29, 26, flw[4])
    c.px(2, 26, wod[0])
    c.px(29, 26, wod[0])
    for nx in (4, 15, 27):
        c.px(nx, 26, wod[1])

    # 3 timber stringer blocks + 2 dark forklift tunnels (y=27..29)
    c.fill(2, 27, 29, 29, kur[0])
    for bx0, bx1 in ((2, 6), (13, 18), (25, 29)):
        c.fill(bx0, 27, bx1, 29, ear[3])
        c.vline(bx0, 27, 29, ear[4])
        c.vline(bx1, 27, 29, wod[0])
    c.hline(7, 12, 29, wod[2])
    c.hline(19, 24, 29, wod[2])

    # Bespoke plump, pillowy oval-domed 10kg cream rice sack (NO straight box flap lines!)
    def draw_plump_sack(x0: int, y0: int, x1: int, y1: int, show_label: bool) -> None:
        w = x1 - x0
        # Dark soft sack outline & rounded pillow silhouette (indented corners + crimped seal ears)
        c.fill(x0 + 2, y0, x1 - 2, y1, cha[2])
        c.fill(x0 + 1, y0 + 1, x1 - 1, y1 - 1, cha[2])
        c.fill(x0, y0 + 2, x1, y1 - 2, cha[2])
        # Pinched heat-sealed bag ears at the 4 corners!
        c.px(x0, y0 + 1, cha[5])
        c.px(x1, y0 + 1, cha[4])
        c.px(x0, y1 - 1, cha[4])
        c.px(x1, y1 - 1, cha[3])

        # Main warm cream woven rice-bag fill
        c.fill(x0 + 2, y0 + 1, x1 - 2, y1 - 1, cha[7])
        c.fill(x0 + 1, y0 + 2, x1 - 1, y1 - 2, cha[7])

        # Soft curved dome highlight on upper-left oval (feels pillowy & stuffed with grain!)
        c.fill(x0 + 2, y0 + 1, x0 + w - 3, y0 + 4, aka[7])
        c.hline(x0 + 3, x0 + w - 4, y0 + 2, wht[5])
        c.px(x0 + 2, y0 + 3, wht[5])

        # Curved lower belly shading (gradual rounded roll, NOT a flat box edge)
        c.hline(x0 + 2, x1 - 2, y1 - 2, cha[6])
        c.px(x0 + 1, y1 - 3, cha[6])
        c.px(x1 - 1, y1 - 3, cha[5])
        c.hline(x0 + 2, x1 - 2, y1 - 1, cha[4])
        c.vline(x1 - 1, y0 + 3, y1 - 2, cha[5])

        # Crimped zig-zag stitch marks on left & right bag seals
        for sy in range(y0 + 2, y1 - 1, 2):
            c.px(x0 + 1, sy, aka[7])
            c.px(x1 - 1, sy, cha[3])

        if show_label:
            # Printed 10kg Korean rice sheaf emblem curving gently with the dome
            mx = (x0 + x1) // 2
            my = y0 + 3
            c.px(mx - 2, my + 1, grn[3])
            c.px(mx - 1, my, grn[4])
            c.px(mx - 1, my + 1, grn[2])
            c.px(mx, my + 1, org[4])
            c.px(mx + 1, my, mpl[4])      # Red harvest stamp
            c.px(mx + 1, my + 1, mpl[3])
            c.hline(mx - 2, mx + 2, my + 2, grn[3])
        else:
            # Belly side band printed on the bulging front edge of lower sacks
            c.hline(x0 + 3, x1 - 3, y1 - 3, grn[3])
            c.px((x0 + x1) // 2, y1 - 3, mpl[4])
            c.px((x0 + x1) // 2 + 1, y1 - 3, org[4])

    # --- Lower Tier (y=14..24): Two plump 10kg rice sacks bulging onto the pallet ---
    draw_plump_sack(2, 14, 15, 24, show_label=False)
    draw_plump_sack(16, 14, 29, 24, show_label=False)

    # --- Upper Tier (y=4..16): Two plump 10kg sacks nestled into the saddle of the lower tier + top cross-sack! ---
    # Having a 3rd sack nestled across the back-top (y=3..11, x=8..23) + 2 front-top sacks (y=6..16)
    # breaks the 2x2 grid completely into an unmistakable organic warehouse rice stack!
    draw_plump_sack(8, 2, 23, 11, show_label=True)
    draw_plump_sack(3, 7, 15, 16, show_label=True)
    draw_plump_sack(16, 7, 28, 16, show_label=True)

    # Crisp yellow/white "10kg" mart price placard clipped on front-right!
    c.fill(22, 18, 28, 22, cha[1])
    c.fill(23, 18, 28, 21, org[5])
    c.hline(23, 28, 18, wht[6])
    c.px(24, 19, mpl[3])
    c.px(25, 19, mpl[4])
    c.px(27, 19, kur[1])
    c.hline(24, 27, 20, wht[6])

    c.save("mc-in-r10-mart-rice-pallet")


# ---------------------------------------------------------------------------
# 5. mc-in-r10-mart-sashimi-case (32x32) — 회·초밥 낮은 냉장 매대
# ---------------------------------------------------------------------------
def build_mart_sashimi_case() -> None:
    c = Canvas(32, 32)
    stl = R["steel"]
    kur = R["kuro"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    grn = R["green"]
    ced = R["cedar"]
    blu = R["blue"]

    # Grounded lower-right contact shadow
    c.hline(3, 30, 30, kur[0])
    c.px(30, 29, kur[0])

    # Low rear glass sneeze-guard & hinoki cedar sushi bar rail (y=4..7)
    c.hline(4, 27, 4, gls[6])
    c.fill(3, 5, 28, 6, gls[3])
    c.px(3, 5, stl[2])
    c.px(28, 5, stl[2])
    c.px(6, 5, wht[6])
    c.px(16, 5, wht[6])
    c.px(25, 5, wht[6])
    c.hline(2, 29, 7, ced[5])
    c.px(2, 7, ced[1])
    c.px(29, 7, ced[1])

    # Outer dark slate walls of the low tilted open bunker (y=8..28)
    c.vline(2, 8, 28, kur[0])
    c.vline(3, 8, 20, stl[5])
    c.vline(28, 8, 20, stl[3])
    c.vline(29, 8, 28, kur[0])

    # Deep tilted 3/4 open refrigerated display well (x=4..27, y=8..19)
    # Sparkling crushed ice bed visible around and BETWEEN all 6 black trays!
    c.fill(4, 8, 27, 19, gls[6])
    for iy in range(8, 20):
        for ix in range(4, 28):
            if (ix * 3 + iy * 5) % 3 == 0:
                c.px(ix, iy, wht[6])
            elif (ix + iy) % 4 == 0:
                c.px(ix, iy, gls[5])

    # --- Row 1 Black Trays (y=9..12) with 1px ice channels between trays! ---
    # Tray 1 (x=4..10): Salmon Sashimi (orange + white fat stripes + shiso)
    c.fill(4, 9, 10, 12, kur[0])
    c.fill(5, 10, 8, 11, org[4])
    c.px(5, 10, wht[6])
    c.px(7, 10, wht[6])
    c.px(6, 11, org[5])
    c.px(9, 11, grn[4])

    # Tray 2 (x=12..19): Ruby Maguro Tuna Sashimi + wasabi
    c.fill(12, 9, 19, 12, kur[0])
    c.fill(13, 10, 17, 11, red[3])
    c.px(13, 10, red[4])
    c.px(15, 10, mpl[3])
    c.px(16, 11, red[4])
    c.px(18, 11, grn[5])

    # Tray 3 (x=21..27): White-fish Tai & Fatty Pink Toro + lemon
    c.fill(21, 9, 27, 12, kur[0])
    c.fill(22, 10, 23, 11, wht[6])
    c.px(23, 10, pnk[4])
    c.fill(24, 10, 25, 11, pnk[3])
    c.px(24, 10, pnk[5])
    c.px(26, 11, org[5])

    # (y=13 remains sparkling crushed ice channel separating Row 1 and Row 2!)

    # --- Row 2 Black Trays (y=14..18) ---
    # Tray 4 (x=4..10): Assorted Nigiri Sushi (salmon, tuna, golden tamago)
    c.fill(4, 14, 10, 18, kur[0])
    c.px(5, 15, org[4])
    c.px(5, 16, wht[6])
    c.px(7, 15, red[3])
    c.px(7, 16, wht[6])
    c.px(9, 15, org[5])
    c.px(9, 16, wht[6])
    c.px(9, 17, org[4])

    # Tray 5 (x=12..19): Maki Roll & Ikura Gunkan Set
    c.fill(12, 14, 19, 18, kur[0])
    for mx, core in ((13, red[3]), (15, grn[4]), (17, org[4])):
        c.px(mx, 15, wht[6])
        c.px(mx + 1, 15, core)
        c.px(mx, 16, core)
        c.px(mx + 1, 16, wht[6])
    c.px(18, 17, red[4])

    # Tray 6 (x=21..27): Premium Salmon & Shrimp Nigiri Pack
    c.fill(21, 14, 27, 18, kur[0])
    c.px(22, 15, org[4])
    c.px(22, 16, wht[6])
    c.px(24, 15, pnk[4])
    c.px(24, 16, wht[6])
    c.px(26, 15, red[3])
    c.px(26, 16, wht[6])
    c.px(26, 17, wht[6])

    # Front stainless bumper rail & price tag strip (y=20..21)
    c.hline(3, 28, 20, wht[6])
    c.hline(3, 28, 21, kur[2])
    for px_x, tag_c in ((5, org[5]), (13, wht[6]), (21, red[4]), (25, org[5])):
        c.px(px_x, 21, tag_c)
        c.px(px_x + 1, 21, wht[6])

    # Lower insulated refrigerated base cabinet (y=22..28) with blue seafood band & cedar slats
    c.fill(3, 22, 28, 27, cwh[4])
    c.hline(3, 28, 22, blu[3])
    c.hline(4, 27, 23, wht[6])
    for sx in range(5, 14, 2):
        c.vline(sx, 24, 27, ced[4])
    for sx in range(16, 23, 2):
        c.vline(sx, 24, 27, ced[4])
    c.fill(24, 24, 27, 26, kur[1])
    c.px(25, 25, gls[5])
    c.px(26, 25, gls[6])

    # Recessed dark kick base (y=28..29)
    c.fill(3, 28, 28, 29, kur[1])
    c.hline(4, 27, 28, kur[2])

    c.save("mc-in-r10-mart-sashimi-case")


# ---------------------------------------------------------------------------
# 6. mc-in-r10-station-coin-lockers (32x32) — 코인 로커
# ---------------------------------------------------------------------------
def build_station_coin_lockers() -> None:
    c = Canvas(32, 32)
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    kur = R["kuro"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    org = R["orange"]

    # Grounded lower-right contact shadow
    c.hline(3, 30, 30, kur[0])
    c.px(30, 29, kur[0])

    # Station transit signboard mounted on top center (y=1..3, x=7..24)
    c.fill(7, 1, 24, 3, nav[0])
    c.fill(8, 1, 23, 2, blu[2])
    c.hline(8, 23, 3, org[4])
    # Crisp white suitcase + key icon on sign
    c.fill(10, 1, 12, 2, wht[6])
    c.px(11, 1, blu[2])
    for tx in (15, 17, 19, 21):
        c.px(tx, 2, wht[6])

    # Class A 3/4 brushed stainless locker bank top plane (y=3..8, 6px deep!)
    c.hline(3, 6, 3, stl[1])
    c.hline(25, 28, 3, stl[1])
    c.fill(3, 4, 28, 7, stl[5])
    c.hline(7, 24, 4, stl[2])  # Signboard base shadow
    c.hline(4, 20, 5, cwh[5])
    c.hline(2, 29, 8, wht[6])
    c.px(2, 8, stl[1])
    c.px(29, 8, stl[1])

    # Eave shadow directly under top lip (y=9)
    c.hline(3, 28, 9, kur[0])

    # Outer dark-steel cabinet silhouette frame (y=3..29)
    c.vline(2, 4, 29, stl[0])
    c.vline(29, 4, 29, kur[0])
    c.fill(3, 10, 28, 28, stl[1])

    # Central dark-navy electronic touchscreen payment kiosk column (x=15..17, y=10..28)
    c.fill(15, 10, 17, 28, nav[1])
    c.fill(15, 12, 17, 15, gls[4])
    c.fill(15, 12, 16, 14, gls[6])
    c.px(16, 13, wht[6])
    c.px(15, 17, org[5])  # Amber card tap pad
    c.px(16, 17, org[4])
    c.px(16, 19, wht[5])  # Coin slot
    c.hline(15, 17, 22, kur[0])
    c.px(16, 23, wht[6])  # Receipt tongue

    # Clean, calm brushed-platinum locker door (uncluttered so grid & scale read sharply!)
    def draw_locker_door(x0: int, y0: int, x1: int, y1: int, tag_c) -> None:
        c.fill(x0, y0, x1, y1, cwh[4])
        c.hline(x0, x1, y0, wht[5])
        c.vline(x0, y0, y1, cwh[5])
        c.vline(x1, y0 + 1, y1, stl[3])
        c.hline(x0, x1, y1, stl[2])
        # Crisp number plate at top-left
        c.px(x0 + 1, y0 + 1, tag_c)
        c.px(x0 + 2, y0 + 1, wht[6])
        # Clean recessed dark key latch on right
        hy = (y0 + y1) // 2
        c.px(x1 - 1, hy, kur[1])
        if y1 - y0 >= 6:
            c.px(x1 - 1, hy + 1, stl[2])
            c.hline(x0 + 1, x0 + 2, y1 - 1, stl[3])

    cols = [(3, 8), (9, 14), (18, 23), (24, 28)]
    # Row 1: Upper standard lockers (y=10..15)
    for x0, x1 in cols:
        draw_locker_door(x0, 10, x1, 15, blu[4])
    # Row 2: Middle standard lockers (y=16..21)
    for x0, x1 in cols:
        draw_locker_door(x0, 16, x1, 21, blu[4])
    # Row 3: Tall lower suitcase lockers (y=22..28, clearly taller for big luggage!)
    for x0, x1 in cols:
        draw_locker_door(x0, 22, x1, 28, org[4])

    # Recessed dark steel plinth (y=29)
    c.hline(2, 29, 29, kur[1])

    c.save("mc-in-r10-station-coin-lockers")


# ---------------------------------------------------------------------------
# 7. mc-in-r10-train-ceiling-ac (32x32) — 천장 에어컨 루버
# ---------------------------------------------------------------------------
def build_train_ceiling_ac() -> None:
    c = Canvas(32, 32)
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    kur = R["kuro"]

    # Crisp dark mounting gasket outline so unit pops cleanly on light train car floors
    for by in (7, 8, 22, 23):
        c.px(1, by, stl[0])
        c.px(2, by, stl[3])
        c.px(29, by, stl[2])
        c.px(30, by, stl[0])

    # Top 3/4 molded ceiling housing crown (y=1..4) — chamfered non-boxy corners
    c.hline(5, 26, 1, stl[0])
    c.hline(4, 27, 2, wht[6])
    c.px(3, 2, stl[0])
    c.px(28, 2, stl[0])
    c.fill(3, 3, 28, 4, cwh[4])
    c.hline(4, 27, 3, cwh[5])

    # Main ceiling luminaire & HVAC chassis (x=3..28, y=5..27)
    c.vline(2, 3, 27, stl[0])
    c.vline(29, 3, 27, kur[0])
    c.fill(3, 5, 28, 27, cwh[3])
    c.vline(3, 3, 27, cwh[5])
    c.vline(28, 3, 27, stl[2])

    # --- Left & Right Twin Fluorescent Tube Fixtures (x=5..8 and x=23..26, y=5..26) ---
    for lx0, lx1 in ((5, 8), (23, 26)):
        c.fill(lx0, 5, lx1, 5, stl[2])
        c.px(lx0 + 1, 5, stl[5])
        c.fill(lx0, 26, lx1, 26, stl[1])
        c.px(lx0 + 1, 26, stl[4])
        c.vline(lx0, 6, 25, gls[6])
        c.vline(lx0 + 1, 6, 25, wht[6])
        c.vline(lx0 + 2, 6, 25, wht[6])
        c.vline(lx1, 6, 25, gls[5])
        for ry in (12, 19):
            c.hline(lx0, lx1, ry, cwh[5])
            c.px(lx0 + 1, ry, wht[6])

    # --- Center Linear AC Diffuser Louver Plenum (x=10..21, y=4..27) ---
    c.fill(10, 4, 21, 27, stl[1])
    c.hline(10, 21, 4, stl[5])
    c.hline(10, 21, 27, kur[0])

    # Twin outer cold-air slot diffusers (x=10..11 and x=20..21)
    for sx in (10, 20):
        c.vline(sx, 5, 26, kur[0])
        c.vline(sx + 1, 5, 26, stl[4])
        for vy in range(6, 26, 3):
            c.px(sx, vy, gls[5])
            c.px(sx + 1, vy, stl[6])

    # Multi-blade horizontal AC louver grille (x=12..19, y=5..26)
    c.fill(12, 5, 19, 26, stl[3])
    for ly in range(5, 26, 2):
        c.hline(12, 19, ly, kur[0])
        c.hline(12, 19, ly + 1, stl[5])
        c.px(13, ly + 1, wht[5])

    # Central circular return-air anemostat fan hub (x=12..19, y=12..19)
    c.fill(13, 12, 18, 19, kur[0])
    c.fill(12, 13, 19, 18, kur[0])
    c.fill(13, 13, 18, 18, stl[4])
    c.hline(14, 17, 13, wht[5])
    c.fill(14, 14, 17, 17, gls[2])
    c.px(14, 14, gls[6])
    c.px(17, 14, gls[4])
    c.px(14, 17, gls[4])
    c.px(17, 17, gls[3])
    c.fill(15, 15, 16, 16, stl[5])
    c.px(15, 15, wht[6])

    # Stepped lower housing bevel + contact rim (y=28..30)
    c.hline(3, 28, 28, stl[3])
    c.hline(4, 27, 29, stl[1])
    c.hline(5, 26, 30, kur[0])

    c.save("mc-in-r10-train-ceiling-ac")


# ---------------------------------------------------------------------------
# 8. mc-in-r10-train-luggage-rack (32x32) — 선반·광고 액자
# ---------------------------------------------------------------------------
def build_train_luggage_rack() -> None:
    c = Canvas(32, 32)
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    kur = R["kuro"]
    cha = R["cha"]
    nav = R["navy"]
    blu = R["blue"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    mid = R["midori"]
    gls = R["glass"]

    # --- Upper Subway Cove Wall Backing (stepped inward for non-boxy contour) ---
    c.fill(2, 5, 29, 25, cwh[3])
    c.hline(2, 29, 5, stl[1])
    c.vline(2, 5, 25, stl[1])
    c.vline(29, 5, 25, kur[0])

    # Deep shadow cast onto cove wall right under the projecting 3/4 chrome rack (y=12..14)
    c.hline(3, 28, 12, stl[1])
    c.hline(3, 28, 13, cwh[1])
    c.hline(3, 28, 14, cwh[2])

    # --- 3/4 Chrome Tubular Luggage Rack (projecting forward y=5..11) ---
    for bx in (3, 15, 27):
        c.vline(bx, 5, 12, stl[2])
        c.vline(bx + 1, 5, 12, stl[5])
        c.px(bx, 12, kur[0])

    c.hline(2, 29, 6, stl[4])
    c.hline(2, 29, 8, stl[5])
    c.hline(2, 29, 10, stl[5])
    c.hline(1, 30, 11, stl[6])
    c.px(1, 11, stl[1])
    c.px(30, 11, stl[1])

    # --- Item 1 ON Rack: Structured Leather Commuter Bag (x=5..14, y=1..10) ---
    c.hline(8, 11, 1, cha[1])
    c.px(8, 2, cha[4])
    c.px(11, 2, cha[2])
    c.fill(5, 3, 14, 6, cha[5])
    c.hline(6, 13, 2, cha[1])
    c.hline(6, 13, 3, cha[7])
    c.fill(5, 7, 14, 10, cha[3])
    c.hline(5, 14, 6, cha[6])
    c.vline(5, 3, 10, cha[2])
    c.vline(14, 3, 10, cha[0])
    c.vline(7, 4, 9, cha[1])
    c.vline(12, 4, 9, cha[1])
    c.px(7, 8, org[5])
    c.px(12, 8, org[5])
    c.fill(9, 4, 10, 5, nav[3])

    # --- Item 2 ON Rack: Folded Newspaper Bundle (x=18..26, y=3..10) ---
    c.hline(19, 26, 3, stl[2])
    c.fill(18, 4, 26, 9, wht[5])
    c.hline(19, 25, 4, wht[6])
    c.hline(18, 25, 10, cwh[1])
    c.vline(18, 4, 9, cwh[3])
    c.vline(26, 4, 9, stl[2])
    c.hline(19, 24, 5, blu[4])
    c.hline(19, 22, 7, kur[3])
    c.hline(19, 24, 8, kur[4])
    c.px(24, 7, red[3])

    # Front chrome tubular bar crosses cleanly in front of items at y=11
    c.hline(2, 29, 11, stl[6])
    for gx in (6, 13, 20, 25):
        c.px(gx, 11, wht[6])

    # --- Three Framed Transit Advertisements Below Rack (y=15..23) ---
    # Ad 1 (Left, x=3..10): Warm Amber/Orange Ad
    c.fill(3, 15, 10, 23, stl[1])
    c.fill(4, 16, 9, 22, org[5])
    c.fill(4, 19, 9, 22, org[3])
    c.fill(5, 17, 7, 19, red[3])
    c.px(6, 18, wht[6])
    c.hline(5, 8, 21, wht[6])

    # Ad 2 (Center, x=12..19): Crisp Blue/Cyan City Ad
    c.fill(12, 15, 19, 23, stl[1])
    c.fill(13, 16, 18, 22, gls[6])
    c.hline(13, 18, 16, blu[4])
    c.fill(14, 18, 17, 21, blu[3])
    c.px(15, 18, wht[6])
    c.px(16, 19, wht[6])
    c.hline(14, 17, 21, wht[6])

    # Ad 3 (Right, x=21..28): Fresh Green Tea / Park Ad
    c.fill(21, 15, 28, 23, stl[1])
    c.fill(22, 16, 27, 22, mid[6])
    c.fill(22, 19, 27, 22, grn[3])
    c.px(24, 17, grn[4])
    c.px(25, 17, grn[2])
    c.vline(26, 17, 20, wht[6])
    c.hline(23, 25, 21, wht[6])

    # --- Lower Horizontal Commuter Grab Pipe & 3 Hanging Hand Straps (y=25..30) ---
    c.hline(1, 30, 25, stl[5])
    c.hline(2, 29, 26, kur[1])
    c.px(1, 25, stl[1])
    c.px(30, 25, stl[1])
    for gx in (4, 11, 18, 27):
        c.px(gx, 25, wht[6])

    straps = [(6, wht[6], cwh[2]), (15, wht[6], cwh[2]), (24, org[5], org[2])]
    for sx, ring_hi, ring_sh in straps:
        c.px(sx + 1, 26, kur[0])
        c.px(sx + 1, 27, kur[1])
        c.hline(sx, sx + 2, 28, ring_hi)
        c.px(sx, 29, ring_hi)
        c.px(sx + 2, 29, ring_sh)
        c.hline(sx, sx + 2, 30, ring_sh)

    c.save("mc-in-r10-train-luggage-rack")


# ---------------------------------------------------------------------------
# 9. mc-in-r10-train-priority-orange-n (32x32) — 노약자석 주황(북향)
# ---------------------------------------------------------------------------
def build_train_priority_orange_n() -> None:
    c = Canvas(32, 32)
    org = R["orange"]
    mpl = R["maple"]
    aka = R["aka"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    nav = R["navy"]
    kur = R["kuro"]

    # Grounded contact shadow under cantilevered bench pedestals & side poles (open floor under bench ends!)
    c.hline(2, 4, 29, kur[0])
    c.hline(27, 29, 29, kur[0])
    c.hline(7, 25, 30, kur[0])

    # --- North-extending 3-Person Plush Orange Moquette Seat Cushions (x=5..26, y=8..14) ---
    # Projecting northward in front of the backrest, using warm vermilion-orange moquette
    # (orange + maple/aka blend) so it reads unmistakably as plush woven subway upholstery!
    buckets = [(5, 11), (12, 19), (20, 26)]
    for bx0, bx1 in buckets:
        # Rounded north knee roll where passengers' knees rest (y=8..9)
        c.hline(bx0 + 1, bx1 - 1, 8, mpl[2])
        c.hline(bx0, bx1, 9, org[5])
        c.px(bx0, 9, org[3])
        c.px(bx1, 9, org[3])
        # Plush 3/4 seat cushion top plane (y=10..13)
        c.fill(bx0, 10, bx1, 13, org[3])
        c.hline(bx0 + 1, bx1 - 1, 10, org[4])
        # Rich reddish-orange woven moquette pattern dots
        for tx in range(bx0 + 1, bx1, 2):
            c.px(tx, 11, mpl[4])
            c.px(tx, 12, org[4])
        c.hline(bx0, bx1, 13, mpl[2])

    # Bucket cushion seam dividers + chrome middle grab loops
    c.vline(11, 9, 13, mpl[1])
    c.vline(19, 9, 13, mpl[1])

    # --- 3-Person Sculpted Orange Backrest (3/4 Top Bolster y=13..17 + Upholstered Back Shell y=18..24) ---
    # Like modern_city-b09's mci-sofa-n, keeping the full backrest in signature upholstery + sculpted frame
    # makes it read 100% as a north-facing 3-seat bench rather than boxes on a counter!
    for bx0, bx1 in buckets:
        # Scalloped headrest top crown (y=13..16, 4-5px 3/4 top thickness!)
        c.hline(bx0 + 1, bx1 - 1, 13, mpl[1])
        c.hline(bx0 + 1, bx1 - 1, 14, org[5])
        c.fill(bx0, 15, bx1, 16, org[4])
        c.hline(bx0 + 1, bx1 - 1, 15, aka[6])
        # South-facing upholstered backrest shell (y=17..24)
        c.hline(bx0, bx1, 17, org[2])
        c.fill(bx0, 18, bx1, 24, mpl[4])
        c.fill(bx0 + 1, 18, bx1 - 1, 23, org[3])
        c.hline(bx0 + 1, bx1 - 1, 18, org[4])
        c.hline(bx0, bx1, 24, mpl[2])

    # Deep vertical bucket-back seams between the 3 seats
    c.vline(11, 14, 24, mpl[1])
    c.vline(12, 15, 23, org[4])
    c.vline(19, 14, 24, mpl[1])
    c.vline(20, 15, 23, org[4])

    # --- Stainless Bench Frame, Cantilevered Pedestal Legs & Under-Seat Heater (y=25..29) ---
    c.hline(4, 27, 25, stl[5])
    c.hline(4, 27, 26, stl[2])
    # Open air under x=4..7 and x=24..27; recessed dark heater box & 2 steel legs in center!
    c.fill(8, 27, 23, 28, kur[2])
    c.hline(10, 14, 27, kur[0])
    c.hline(17, 21, 27, kur[0])
    # Twin sturdy bench pedestal legs (x=7..8 and x=23..24, y=27..29)
    c.fill(7, 27, 8, 29, stl[3])
    c.vline(7, 27, 29, stl[5])
    c.fill(23, 27, 24, 29, stl[2])
    c.vline(23, 27, 29, stl[4])

    # --- Frosted Glass Wind-Baffle Side Wings + Curved Chrome Armrests (x=4..5, x=26..27) ---
    for gx0, gx1 in ((4, 5), (26, 27)):
        c.fill(gx0, 6, gx1, 17, gls[4])
        c.vline(gx0, 6, 17, gls[6])
        c.hline(gx0, gx1, 6, wht[6])
        # Chrome armrest side frame (y=18..25)
        c.vline(gx0, 18, 25, stl[5])
        c.vline(gx1, 18, 25, stl[3])

    # --- Vertical Stainless Stanchion Grab Poles at Both Ends (x=2..3 and x=28..29, y=2..28) ---
    for px0, px1 in ((2, 3), (28, 29)):
        c.vline(px0, 2, 28, stl[6])
        c.vline(px1, 2, 28, stl[1])
        c.px(px0, 2, wht[6])
        c.hline(px0, px1, 28, stl[2])
        if px0 == 2:
            c.hline(3, 5, 11, stl[5])
        else:
            c.hline(26, 28, 11, stl[4])

    # --- Priority Seat Sign Plaque #1 on Upper-Left Stanchion/Partition (x=3..10, y=2..7) ---
    c.fill(3, 2, 10, 7, nav[0])
    c.fill(4, 3, 9, 6, blu[3])
    c.hline(4, 9, 3, org[5])
    c.px(6, 4, wht[6])
    c.px(5, 5, wht[6])
    c.px(6, 5, wht[6])
    c.px(8, 5, org[4])
    c.px(6, 6, wht[5])
    c.px(7, 6, wht[6])

    # --- Priority Seat Sign Sticker #2 Centered on Middle Headrest Back (x=14..17, y=19..22) ---
    c.fill(14, 19, 17, 22, blu[2])
    c.hline(14, 17, 19, org[5])
    c.px(15, 20, wht[6])
    c.px(16, 21, wht[6])

    c.save("mc-in-r10-train-priority-orange-n")


# ---------------------------------------------------------------------------
# 10. mc-in-r10-mart-meat-showcase (48x32) — 정육 대면 쇼케이스(3칸)
# ---------------------------------------------------------------------------
def build_mart_meat_showcase() -> None:
    c = Canvas(48, 32)
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    kur = R["kuro"]
    gls = R["glass"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    org = R["orange"]
    grn = R["green"]

    # Grounded lower-right contact shadow across 48px width
    c.hline(3, 46, 30, kur[0])
    c.px(46, 29, kur[0])
    c.px(46, 28, kur[0])

    # --- Top Rear Stainless Butcher Work Deck (x=3..44, y=4..7, 4px flat top shelf + curved glass front!) ---
    c.hline(3, 44, 3, stl[1])
    c.fill(3, 4, 44, 7, stl[5])
    c.hline(4, 43, 4, wht[5])
    c.hline(3, 44, 7, stl[6])
    c.px(3, 4, stl[2])
    c.px(44, 4, stl[2])

    # Prop 1 on top left (x=6..13, y=2..6): Butcher wrapping paper stack & red Hanwoo standee card
    c.fill(6, 3, 12, 6, stl[2])
    c.fill(6, 3, 11, 5, wht[6])
    c.hline(6, 11, 5, cwh[3])
    c.fill(10, 1, 13, 5, mpl[1])
    c.fill(10, 2, 12, 4, mpl[4])
    c.hline(10, 12, 2, org[5])
    c.px(11, 3, wht[6])

    # Prop 2 on top right (x=35..42, y=1..6): Digital Butcher Weighing Scale
    c.fill(35, 1, 42, 6, stl[1])
    c.fill(36, 1, 41, 2, wht[6])   # Silver weighing platter
    c.hline(36, 41, 2, stl[5])
    c.fill(35, 3, 41, 5, wht[5])   # White scale body
    c.fill(36, 4, 39, 5, kur[0])   # Green LCD price readout
    c.px(37, 4, grn[5])
    c.px(38, 4, grn[4])
    c.px(40, 4, org[4])

    # --- 3-Bay Curved Front Glass Display Canopy (x=2..45, y=8..20, 3칸!) ---
    # Curved glass flares forward from x=3 at y=8 out to x=2 at y=9..29
    c.px(2, 8, stl[1])
    c.px(45, 8, stl[1])
    c.vline(1, 9, 29, stl[0])
    c.vline(2, 9, 20, stl[5])
    c.vline(45, 9, 20, stl[3])
    c.vline(46, 9, 28, kur[0])

    # Sleek upper curved glass bezel (y=8) + dark chilled slate interior (y=9..19)
    c.hline(3, 44, 8, gls[5])
    c.fill(3, 9, 44, 19, kur[1])

    # --- BAY 1 (Left, x=4..15): Rich Marbled Hanwoo Steaks & Ribeye ---
    # Upper row trays (y=9..13)
    c.fill(4, 9, 9, 13, kur[0])
    c.fill(5, 10, 8, 12, red[3])
    c.px(5, 10, red[4])
    c.px(6, 10, pnk[5])
    c.px(7, 11, wht[6])
    c.px(5, 12, pnk[4])
    c.px(8, 12, grn[4])

    c.fill(10, 9, 15, 13, kur[0])
    c.fill(11, 10, 14, 12, mpl[3])
    c.px(11, 10, red[4])
    c.px(12, 11, wht[6])
    c.px(13, 10, pnk[5])
    c.px(14, 12, red[4])

    # Lower row trays (y=14..18)
    c.fill(4, 14, 9, 18, kur[0])
    c.fill(5, 15, 8, 17, red[3])
    c.px(5, 15, pnk[5])
    c.px(6, 16, wht[6])
    c.px(7, 15, red[4])
    c.px(8, 17, org[5])

    c.fill(10, 14, 15, 18, kur[0])
    c.fill(11, 15, 14, 17, red[2])
    c.px(11, 15, red[4])
    c.px(12, 16, pnk[5])
    c.px(13, 15, red[4])
    c.px(14, 17, grn[4])

    # --- BAY 2 (Center, x=17..30): Streaky Pork Belly (삼겹살) & Sliced Bulgogi ---
    c.fill(17, 9, 23, 13, kur[0])
    c.hline(18, 22, 10, red[3])
    c.hline(18, 22, 11, pnk[5])
    c.hline(18, 22, 12, red[4])
    c.px(19, 11, wht[6])
    c.px(21, 11, wht[6])
    c.px(22, 10, grn[4])

    c.fill(24, 9, 30, 13, kur[0])
    c.hline(25, 29, 10, pnk[4])
    c.hline(25, 29, 11, wht[6])
    c.hline(25, 29, 12, red[3])
    c.px(28, 12, pnk[5])

    c.fill(17, 14, 23, 18, kur[0])
    c.fill(18, 15, 22, 17, mpl[3])
    for rx in (18, 20, 22):
        c.px(rx, 15, red[4])
        c.px(rx, 16, pnk[5])
    c.px(22, 17, grn[4])

    c.fill(24, 14, 30, 18, kur[0])
    c.hline(25, 29, 15, red[3])
    c.hline(25, 29, 16, pnk[5])
    c.hline(25, 29, 17, red[4])
    c.px(26, 16, wht[6])
    c.px(29, 17, org[5])

    # --- BAY 3 (Right, x=32..43): Bone-in Galbi Ribs & Prime Chuck Roasts ---
    c.fill(32, 9, 37, 13, kur[0])
    c.fill(33, 10, 36, 12, red[3])
    c.px(33, 11, wht[6])
    c.px(35, 11, wht[6])
    c.px(34, 10, red[4])
    c.px(36, 12, grn[4])

    c.fill(38, 9, 43, 13, kur[0])
    c.fill(39, 10, 42, 12, mpl[4])
    c.px(39, 10, red[5])
    c.px(40, 11, pnk[5])
    c.px(42, 12, org[5])

    c.fill(32, 14, 37, 18, kur[0])
    c.fill(33, 15, 36, 17, mpl[3])
    c.px(33, 15, red[4])
    c.px(35, 16, wht[6])
    c.px(36, 17, grn[4])

    c.fill(38, 14, 43, 18, kur[0])
    c.fill(39, 15, 42, 17, red[3])
    c.px(39, 15, pnk[5])
    c.px(41, 15, wht[6])
    c.px(40, 17, red[4])
    c.px(42, 17, org[5])

    # --- 3-Bay Curved Silver Mullions (x=16 and x=31) & Curved Glass Highlights ---
    for mx in (16, 31):
        c.px(mx, 8, wht[6])
        c.vline(mx, 9, 19, stl[6])

    # Delicate curved-glass sheen per bay (sitting cleanly along the curved upper glass & corners)
    for bx0, bx1 in ((4, 15), (17, 30), (32, 43)):
        c.px(bx0, 9, wht[6])
        c.px(bx0 + 1, 9, gls[6])
        c.px(bx0 + 2, 9, gls[5])
        c.px(bx0, 10, gls[5])
        c.px(bx1 - 1, 18, gls[5])
        c.px(bx1, 17, gls[6])

    # Front stainless bumper rail & butcher price-tag channel (y=20..21)
    c.hline(2, 45, 20, wht[6])
    c.hline(2, 45, 21, stl[2])
    for tx, tc in ((6, org[5]), (12, wht[6]), (19, red[4]), (26, org[5]), (34, wht[6]), (40, red[4])):
        c.px(tx, 21, tc)
        c.px(tx + 1, 21, wht[6])

    # --- Clean White Insulated Lower Base (흰 받침, x=2..45, y=22..29) ---
    c.fill(2, 22, 45, 27, wht[5])
    c.hline(2, 45, 22, mpl[3])      # Crisp butcher crimson trim band
    c.hline(3, 44, 23, wht[6])      # Upper-left lit white bevel
    c.vline(2, 23, 27, wht[6])
    c.vline(45, 23, 27, cwh[2])
    c.hline(2, 45, 27, cwh[3])

    # 3-Bay matching panel seams on the white base
    c.vline(16, 23, 27, cwh[2])
    c.vline(17, 23, 27, wht[6])
    c.vline(31, 23, 27, cwh[2])
    c.vline(32, 23, 27, wht[6])

    # Left bay compressor vent louvers & cyan digital thermometer (-1°C)
    c.fill(5, 24, 9, 26, cwh[2])
    c.hline(5, 9, 24, stl[3])
    c.hline(5, 9, 26, stl[3])
    c.fill(11, 24, 13, 25, kur[1])
    c.px(11, 24, gls[5])
    c.px(12, 24, gls[6])

    # Dark recessed kickplate toe-space (y=28..29)
    c.fill(2, 28, 45, 29, kur[1])
    c.hline(3, 44, 28, kur[2])

    c.save("mc-in-r10-mart-meat-showcase")


def main() -> None:
    build_mart_gondola_snack()
    build_mart_gondola_tea()
    build_mart_liquor_fridge()
    build_mart_rice_pallet()
    build_mart_sashimi_case()
    build_station_coin_lockers()
    build_train_ceiling_ac()
    build_train_luggage_rack()
    build_train_priority_orange_n()
    build_mart_meat_showcase()
    print(f"Generated 10 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
