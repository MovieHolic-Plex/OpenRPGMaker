#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J14 Konbini, Vending & Life Infrastructure — Batch j14_b07
(드럭스토어·100엔샵·수퍼·동네 생활매장 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ground_shadow(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_if_empty(x, y, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ==============================================================================
# 1. jp-j14-drugstore-shelf (4x3 = 64x48, Class A)
#    Vibrant yellow-and-red promotional Japanese drugstore display shelving
#    crammed with medicine boxes, masks, skincare and loud sale price tags.
# ==============================================================================
def gen_drugstore_shelf() -> None:
    c = Canvas(64, 48)
    yw, og, rd, mp = P["yellow"], P["orange"], P["red"], P["maple"]
    wh, cw, st, ku = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    bl, nv, gl, tl = P["blue"], P["navy"], P["glass"], P["teal"]
    pk, gr, fo, cr = P["pink"], P["green"], P["foliage"], P["cream"]
    asph = P["asphalt"]

    # Ground contact shadow (bottom-right)
    c.ground_shadow(4, 45, 61, 46, asph[1])
    c.ground_shadow(60, 7, 61, 45, asph[1])

    # Strictly vertical rectangular gondola silhouette (x=2..59, y=2..44)
    c.fill_rect(2, 2, 59, 44, mp[0])

    # --- Class A 3/4 Gondola Canopy Top Plane (y=3..8: 6px deep flat top + y=9 edge + y=10 eave) ---
    c.fill_rect(3, 3, 58, 8, yw[4])
    c.hline(3, 58, 3, yw[3])
    c.vline(3, 3, 8, yw[5])
    c.vline(58, 3, 8, yw[2])
    # Gondola top structural stiffening ribs & small overstock promo cartons on top back
    c.hline(6, 55, 6, yw[3])
    c.hline(6, 55, 7, yw[5])
    for bx, col1, col2 in ((9, rd[3], rd[4]), (26, wh[5], bl[4]), (43, pk[3], pk[4])):
        c.fill_rect(bx, 3, bx + 8, 5, col1)
        c.hline(bx, bx + 8, 3, col2)
        c.vline(bx + 8, 3, 5, mp[1])
    c.hline(3, 58, 9, yw[5])         # bright front 3/4 canopy lip
    c.hline(4, 18, 9, wh[6])         # top-left warm highlight
    c.hline(3, 58, 10, rd[1])        # crisp canopy eave shadow

    # --- Loud Japanese Drugstore Yellow & Red Promo Fascia (y=11..15) ---
    c.fill_rect(3, 11, 58, 15, rd[3])
    c.hline(3, 58, 11, rd[4])
    c.vline(3, 11, 43, yw[5])
    c.vline(58, 11, 43, mp[2])

    # Left bold Yellow "くすり / 薬" Emblem Box (x=5..16, y=11..15)
    c.fill_rect(5, 11, 16, 15, yw[4])
    c.hline(5, 16, 11, yw[5])
    # Red medical cross + kanji pixel strokes
    c.hline(7, 9, 13, rd[3])
    c.vline(8, 12, 14, rd[3])
    c.vline(12, 12, 14, ku[0])
    c.hline(11, 14, 12, ku[0])
    c.hline(12, 14, 14, ku[0])

    # Center-Right Loud White & Yellow "大特売 SALE!" Pixel Lettering (x=19..56, y=12..14)
    for sx in (19, 23, 27, 31):
        c.fill_rect(sx, 12, sx + 2, 14, wh[6])
        c.set(sx + 1, 13, rd[3])
    # Yellow burst price callout on right fascia (x=37..56, y=11..15)
    c.fill_rect(37, 11, 56, 15, yw[5])
    c.stroke_rect(37, 11, 56, 15, rd[4])
    for px in (39, 43, 47, 51, 54):
        c.vline(px, 12, 14, rd[3])
        c.set(px + 1, 12, rd[2])

    # --- Backboard & 3 Gondola Columns (x=4..20 Medicine | x=22..39 Masks | x=41..57 Skincare) ---
    c.fill_rect(4, 16, 57, 41, cw[4])
    c.vline(21, 16, 41, st[3])
    c.vline(40, 16, 41, st[3])

    # Shelf horizontal bars at y=23..24, y=32..33, y=41..42
    for sy in (23, 32, 41):
        c.hline(4, 57, sy, yw[4])
        c.hline(4, 57, sy + 1, rd[3])

    # ================= TIER 1 (y=16..22) =================
    # Bay 1 (x=5..20): OTC Cold, Pain & Vitamin Medicine Boxes
    med_t1 = [
        (5, 3, bl[4], wh[6], bl[5]),    # Bufferin blue painkiller box
        (9, 3, wh[6], rd[3], yw[4]),    # Pabron red/gold cold box
        (13, 3, gr[4], wh[6], yw[5]),   # Herbal stomach medicine box
        (17, 3, og[4], yw[5], rd[3]),   # Vitamin C pack
    ]
    for mx, mw, c_main, c_band, c_top in med_t1:
        c.fill_rect(mx, 17, mx + mw - 1, 22, c_main)
        c.hline(mx, mx + mw - 1, 17, c_top)
        c.hline(mx, mx + mw - 1, 19, c_band)

    # Bay 2 (x=22..39): Stacked Japanese Surgical Mask Boxes ("マスク")
    mask_t1 = [
        (23, 5, wh[6], bl[4]),          # White 60-pack pleated mask box
        (29, 5, pk[5], pk[3]),          # Pastel pink small-size mask box
        (35, 4, cw[5], tl[4]),          # Mint cooling mask box
    ]
    for mx, mw, box_c, acc_c in mask_t1:
        c.fill_rect(mx, 17, mx + mw - 1, 22, box_c)
        c.hline(mx, mx + mw - 1, 17, wh[6])
        c.fill_rect(mx + 1, 19, mx + mw - 2, 20, acc_c)
        c.set(mx + mw - 1, 18, cw[3])

    # Bay 3 (x=41..57): Tall Skincare Lotion & Cleansing Pump Bottles
    skin_t1 = [
        (42, bl[4], wh[6]),             # Hada-Labo blue hyaluronic bottle
        (45, pk[4], wh[6]),             # Pink collagen lotion pump
        (48, wh[6], tl[4]),             # Medicated white toner
        (51, yw[4], og[4]),             # Gold UV sunscreen bottle
        (54, gl[5], bl[5]),             # Micellar water pump
    ]
    for sx, b_col, cap_col in skin_t1:
        c.set(sx + 1, 16, cap_col)      # pump nozzle!
        c.fill_rect(sx, 17, sx + 1, 22, b_col)
        c.set(sx, 19, wh[6])

    # ================= TIER 2 (y=25..31) =================
    # Bay 1: Eye drops, plasters &サロンパス pain patches
    med_t2 = [
        (5, 3, tl[4], wh[6]),
        (9, 4, wh[6], bl[3]),           # Salonpas patch box
        (14, 3, rd[4], yw[5]),          # Eye-drop mini blister
        (18, 2, yw[4], ku[1]),          # Energy tonic mini box
    ]
    for mx, mw, c1, c2 in med_t2:
        c.fill_rect(mx, 26, mx + mw - 1, 31, c1)
        c.hline(mx, mx + mw - 1, 28, c2)
        c.hline(mx, mx + mw - 1, 26, wh[6])

    # Bay 2: 3D Masks & Fever Cooling Gel Sheet Boxes ("冷えピタ")
    c.fill_rect(23, 26, 28, 31, bl[5])
    c.hline(23, 28, 26, wh[6])
    c.hline(24, 27, 28, bl[3])
    c.fill_rect(30, 26, 34, 31, wh[6])
    c.hline(31, 33, 28, pk[4])
    c.fill_rect(36, 26, 39, 31, gl[6])
    c.hline(36, 39, 28, bl[4])

    # Bay 3: Cosmetics Creams, Facial Foam Tubes & Sheet Mask Packs
    for sx, col1, col2 in ((42, pk[3], wh[6]), (46, tl[5], tl[3]), (50, cr[5], og[4]), (54, nv[4], yw[5])):
        c.fill_rect(sx, 26, sx + 2, 31, col1)
        c.hline(sx, sx + 2, 27, col2)
        c.set(sx + 1, 30, wh[6])

    # ================= TIER 3 (y=34..40) =================
    # Bay 1: Brown glass Stamina / Vitamin Drink 10-pack Cartons!
    c.fill_rect(5, 35, 12, 40, og[3])
    c.hline(5, 12, 35, yw[5])
    c.fill_rect(6, 37, 11, 39, rd[3])
    c.set(8, 38, yw[5])
    c.fill_rect(14, 35, 19, 40, bl[3])
    c.hline(14, 19, 36, yw[4])

    # Bay 2: Bulk Family Mask Packs & Wet Tissue Value Packs
    c.fill_rect(23, 35, 30, 40, wh[6])
    c.stroke_rect(23, 35, 30, 40, cw[3])
    c.fill_rect(25, 37, 28, 38, rd[4])
    c.fill_rect(32, 35, 38, 40, tl[5])
    c.hline(33, 37, 37, wh[6])

    # Bay 3: Shampoo & Conditioner Refill Pouches / Haircare Bottles
    for sx, col1, col2 in ((42, pk[4], wh[6]), (47, yw[4], og[3]), (52, bl[4], gl[6])):
        c.set(sx + 1, 34, wh[6])
        c.fill_rect(sx, 35, sx + 3, 40, col1)
        c.fill_rect(sx + 1, 37, sx + 2, 38, col2)

    # --- Signature Protruding Japanese Drugstore Yellow/Red POP Sale Tags! ---
    pop_coords = [
        (7, 23, yw[5], rd[3]),
        (16, 23, rd[4], yw[5]),
        (27, 23, yw[5], rd[3]),
        (44, 23, yw[5], rd[4]),
        (53, 23, rd[4], wh[6]),
        (11, 32, yw[5], rd[3]),
        (24, 32, rd[4], yw[5]),
        (35, 32, yw[5], rd[3]),
        (48, 32, yw[5], rd[4]),
    ]
    for px, py, bg_c, dot_c in pop_coords:
        c.fill_rect(px, py, px + 3, py + 2, bg_c)
        c.set(px + 1, py + 1, dot_c)
        c.set(px + 2, py + 1, dot_c)

    # Base red-and-yellow kickplate & corner gondola feet (y=42..44)
    c.fill_rect(3, 42, 58, 43, rd[2])
    c.hline(4, 57, 42, yw[4])
    for fx in (4, 20, 40, 56):
        c.fill_rect(fx, 44, fx + 2, 44, ku[2])
    c.ground_shadow(7, 44, 55, 44, asph[1])

    c.save("jp-j14-drugstore-shelf")


# ==============================================================================
# 2. jp-j14-drugstore-basket (3x2 = 48x32, Class B)
#    Overflowing wire sidewalk bargain bin outside a Japanese drugstore piled
#    with tissue packs, detergent refills and red discount banners.
# ==============================================================================
def gen_drugstore_basket() -> None:
    c = Canvas(48, 32)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    rd, mp, yw, og = P["red"], P["maple"], P["yellow"], P["orange"]
    pk, bl, tl, gr = P["pink"], P["blue"], P["teal"], P["green"]
    asph = P["asphalt"]

    # Sidewalk contact shadow
    c.ground_shadow(5, 28, 44, 30, asph[1])

    # --- Rear Chrome Wire Rim & Slim Clip-On Promo POP Sign (Class B thin placard) ---
    c.hline(5, 41, 6, st[3])
    c.vline(4, 7, 25, st[3])
    c.vline(42, 7, 25, st[2])

    # Clip-on tall yellow-and-red bargain placard rising on rear-center pole (x=19..28, y=1..6)
    c.vline(23, 5, 8, st[4])
    c.stroke_rect(18, 1, 29, 5, rd[3])
    c.fill_rect(19, 2, 28, 4, yw[5])
    c.set(20, 3, rd[3])
    c.set(22, 3, rd[3])
    c.fill_rect(24, 2, 27, 4, rd[4])
    c.set(25, 3, wh[6])

    # --- Deep 3/4 Open Wire Bin Interior Crammed with Tissue Packs & Detergent Refills (y=5..15) ---
    c.fill_rect(5, 7, 41, 15, ku[2])

    # Left Heap (x=6..22, y=5..14): Iconic Japanese 5-Box Pastel Tissue Bundles!
    # Bundle 1 (back-left): stacked pink, sky-blue, yellow, mint, white tissue boxes
    tissue_rows_1 = [
        (6, 5, pk[4], pk[5]),
        (6, 7, bl[4], bl[5]),
        (6, 9, yw[4], yw[5]),
        (6, 11, tl[4], tl[5]),
    ]
    for tx, ty, side_c, top_c in tissue_rows_1:
        c.fill_rect(tx, ty, tx + 7, ty + 1, side_c)
        c.hline(tx + 1, tx + 6, ty, top_c)
        c.set(tx + 3, ty, wh[6])         # white tissue slot oval!
        c.set(tx + 4, ty, wh[6])
    # Clear carry-film strap binding the 5-pack bundle
    c.vline(10, 5, 12, wh[6])

    # Bundle 2 (mid-left, angled slightly forward x=14..21, y=7..14): Toilet paper / cube tissue pack
    c.fill_rect(14, 7, 21, 10, wh[6])
    c.hline(14, 21, 7, cw[4])
    c.hline(15, 20, 9, pk[4])            # floral pink label band
    c.fill_rect(14, 11, 21, 14, bl[5])
    c.hline(15, 20, 12, wh[6])

    # Right Heap (x=23..40, y=5..14): Bulky Detergent & Softener Spouted Refill Pouches!
    pouches = [
        (23, 6, 5, bl[4], wh[6], yw[5]),   # Blue Attack/Ariel laundry detergent refill
        (29, 5, 5, gr[4], wh[6], yw[4]),   # Green antibacterial detergent pouch
        (35, 7, 5, pk[4], wh[6], pk[5]),   # Floral pink fabric-softener refill
        (26, 10, 6, tl[4], wh[6], bl[5]),  # Front mint dish-soap jumbo refill
        (33, 10, 7, og[4], yw[5], wh[6]),  # Citrus bath-cleaner refill pack
    ]
    for px, py, pw, body_c, cap_c, lbl_c in pouches:
        c.set(px + 1, py - 1, cap_c)       # diagonal screw spout nozzle!
        c.fill_rect(px, py, px + pw - 1, py + 4, body_c)
        c.hline(px + 1, px + pw - 2, py + 2, lbl_c)
        c.set(px + 2, py + 1, wh[6])

    # --- Front 3/4 Chrome Wire Rim & Sidewalk Wire Basket Grille (y=15..24) ---
    c.hline(4, 42, 15, wh[6])              # gleaming chrome front top rim
    c.hline(4, 42, 16, st[3])              # rim underside shadow

    # Glimpses of colorful packs behind the front wire mesh (x=5..41, y=17..23)
    c.fill_rect(5, 17, 15, 23, pk[3])
    c.fill_rect(16, 17, 26, 23, wh[5])
    c.fill_rect(27, 17, 34, 23, bl[3])
    c.fill_rect(35, 17, 41, 23, gr[3])
    # Chrome vertical & horizontal wire mesh bars
    for wx in range(6, 42, 3):
        c.vline(wx, 17, 23, st[5])
    c.hline(5, 41, 20, st[4])
    c.hline(4, 42, 24, st[4])              # lower basket floor frame

    # --- Loud Crimson & Yellow Drugstore Discount Apron Banner ("目玉 / 特価 ¥198", x=9..37, y=17..23) ---
    c.fill_rect(9, 17, 37, 23, rd[3])
    c.stroke_rect(9, 17, 37, 23, yw[5])
    # Left yellow "特売" badge (x=11..18, y=18..22)
    c.fill_rect(11, 18, 18, 22, yw[4])
    c.set(12, 19, rd[2])
    c.set(13, 21, rd[2])
    c.set(16, 19, rd[2])
    c.set(16, 21, rd[2])
    # Right bold white price characters ("198") on red field (x=21..35, y=18..22)
    c.vline(22, 18, 22, wh[6])             # '1'
    c.stroke_rect(25, 18, 27, 20, wh[6])   # '9'
    c.vline(27, 18, 22, wh[6])
    c.stroke_rect(30, 18, 32, 22, wh[6])   # '8'
    c.hline(30, 32, 20, wh[6])
    c.set(34, 21, yw[5])                   # '円' dot

    # --- Lower Tubular Wagon Stand & 4 Rolling Caster Wheels (y=25..29) ---
    c.vline(6, 25, 27, st[4])
    c.vline(40, 25, 27, st[3])
    c.hline(6, 40, 26, st[3])
    # Rear wheels (slightly higher & darker for 3/4 depth)
    c.fill_rect(9, 26, 10, 27, ku[1])
    c.fill_rect(36, 26, 37, 27, ku[1])
    # Front caster wheels
    for wx in (5, 39):
        c.fill_rect(wx, 27, wx + 2, 29, ku[1])
        c.set(wx + 1, 27, st[5])

    c.save("jp-j14-drugstore-basket")


# ==============================================================================
# 3. jp-j14-100yen-shop-rk (4x3 = 64x48, Class A)
#    Cheerful pink-and-white Japanese 100-yen shop pegboard and shelf unit
#    packed with colorful stationery, ceramic bowls and kitchen gadgets.
# ==============================================================================
def gen_100yen_shop_rk() -> None:
    c = Canvas(64, 48)
    pk, wh, cw, st, ku = P["pink"], P["white"], P["coolwhite"], P["steel"], P["kuro"]
    yw, og, rd, bl, tl, gr = P["yellow"], P["orange"], P["red"], P["blue"], P["teal"], P["green"]
    cr, nv = P["cream"], P["navy"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(4, 45, 61, 46, asph[1])
    c.ground_shadow(60, 7, 61, 45, asph[1])

    # Strictly vertical rectangular display gondola (x=2..59, y=2..44)
    c.fill_rect(2, 2, 59, 44, pk[0])

    # --- Class A 3/4 Clean White & Pastel-Pink Gondola Roof Slab (y=3..8: 6px top + y=9 edge + y=10 eave) ---
    c.fill_rect(3, 3, 58, 8, wh[5])
    c.hline(3, 58, 3, pk[4])               # cheerful pink rear trim rail
    c.vline(3, 3, 8, wh[6])
    c.vline(58, 3, 8, cw[3])
    # Cute pastel plastic organizer baskets resting neatly along top back (3/4 top rim visible)
    for bx, bcol, rimcol in ((8, pk[4], pk[5]), (25, tl[4], tl[5]), (42, yw[4], yw[5])):
        c.fill_rect(bx, 4, bx + 10, 7, bcol)
        c.hline(bx, bx + 10, 4, rimcol)
        c.hline(bx + 1, bx + 9, 5, wh[6])
    c.hline(3, 58, 9, wh[6])               # crisp front 3/4 top edge bevel
    c.hline(3, 58, 10, pk[2])              # warm rose eave shadow

    # --- Cheerful Magenta-Pink & White "¥100 SHOP" Header Fascia (y=11..15) ---
    c.fill_rect(3, 11, 58, 15, pk[3])
    c.hline(3, 58, 11, pk[4])
    c.vline(3, 11, 43, wh[6])
    c.vline(58, 11, 43, cw[3])

    # Crisp White Pill Badge on Left Spelling Pixel "100" (x=6..21, y=11..15)
    c.fill_rect(6, 11, 21, 15, wh[6])
    # '1' (x=8, y=12..14)
    c.vline(8, 12, 14, pk[2])
    # '0' (x=11..13, y=12..14)
    c.stroke_rect(11, 12, 13, 14, pk[2])
    # '0' (x=15..17, y=12..14)
    c.stroke_rect(15, 12, 17, 14, pk[2])
    c.set(19, 13, yw[4])                   # '円' accent dot

    # Cheerful pastel category icons & white lettering across right fascia (x=25..55)
    for ix, ic in ((26, yw[5]), (30, tl[5]), (34, wh[6]), (39, wh[6]), (44, yw[5]), (49, tl[5]), (53, wh[6])):
        c.fill_rect(ix, 12, ix + 2, 14, ic)
        if ic == wh[6]:
            c.set(ix + 1, 13, pk[3])

    # --- Interior White Pegboard Wall (y=16..28) & 2 Lower Dish/Zakka Shelves (y=29..42) ---
    c.fill_rect(4, 16, 57, 42, cw[5])
    c.hline(4, 57, 16, cw[3])              # subtle eave recess shadow under header fascia
    # Subtle pegboard dot matrix on upper wall (y=17..27)
    for py in range(17, 28, 2):
        for px in range(5, 57, 3):
            c.set(px, py, cw[3])

    # Vertical white/pink bay dividers at x=21 and x=40
    c.vline(21, 16, 42, pk[4])
    c.vline(40, 16, 42, pk[4])

    # ================= UPPER PEGBOARD ZONE (y=16..27) =================
    # Bay 1 (x=5..20): Colorful Stationery Blister Packs (Scissors, Gel Pens, Sticky Notes, Washi Tape)
    # Pink & sky-blue craft scissors on peg hook (x=6..9)
    c.set(7, 16, st[4])
    c.fill_rect(6, 17, 9, 22, cw[5])
    c.fill_rect(6, 18, 7, 19, pk[3])       # scissor finger loops
    c.fill_rect(8, 18, 9, 19, pk[3])
    c.vline(7, 20, 22, st[5])              # blades
    # Rainbow 5-color gel pen blister pack (x=11..15)
    c.set(13, 16, st[4])
    c.fill_rect(11, 17, 15, 23, wh[5])
    for gx, gcol in enumerate((rd[4], og[4], yw[4], gr[4], bl[4])):
        c.vline(11 + gx, 18, 22, gcol)
    # Pastel sticky notes & colorful masking-tape ring pack (x=17..20)
    c.fill_rect(17, 17, 19, 20, yw[5])
    c.hline(17, 19, 19, pk[4])
    c.fill_rect(17, 22, 19, 25, tl[5])
    c.set(18, 23, wh[6])
    # Mini notebooks at bottom of stationery bay (x=6..14, y=24..27)
    c.fill_rect(6, 24, 9, 27, bl[4])
    c.hline(6, 9, 25, wh[6])
    c.fill_rect(11, 24, 14, 27, pk[4])
    c.hline(11, 14, 25, wh[6])

    # Bay 2 (x=22..39): Hanging Kitchen Gadgets (Silicone Spatulas, Ladles, Mini Strainers)
    gadgets = [
        (23, pk[4], pk[5], 21, 23),        # Pink silicone spatula
        (26, tl[4], tl[5], 21, 23),        # Mint silicone turner
        (29, yw[4], yw[5], 21, 22),        # Yellow egg whisk
        (32, st[4], st[6], 21, 23),        # Stainless soup ladle
    ]
    for gx, hcol, head_c, hy1, hy2 in gadgets:
        c.set(gx, 16, st[3])               # peg hook
        c.vline(gx, 17, 20, hcol)          # handle
        c.fill_rect(gx - 1, hy1, gx + 1, hy2, head_c)
    # Cute hanging pastel pink & mint mini colander strainers on right of Bay 2 (x=35..38)
    c.set(37, 16, st[3])
    c.fill_rect(35, 17, 38, 20, pk[4])
    c.fill_rect(36, 18, 37, 19, pk[5])
    c.fill_rect(35, 22, 38, 25, tl[4])
    c.fill_rect(36, 23, 37, 24, tl[5])

    # Bay 3 (x=41..57): Cute Zakka — 3-Pack Kitchen Sponges, Mini Dustpan Set, Bento Picks
    # Colorful 3-layer sponge value pack (x=42..46, y=17..23)
    c.fill_rect(42, 17, 46, 18, yw[5])
    c.fill_rect(42, 19, 46, 20, pk[4])
    c.fill_rect(42, 21, 46, 22, tl[5])
    # Mini pastel blue dustpan & brush set (x=48..52, y=17..23)
    c.set(50, 16, st[3])
    c.fill_rect(48, 18, 52, 22, bl[5])
    c.fill_rect(49, 19, 51, 21, wh[6])
    # Cute polka-dot drawstring pouch & wooden spoons (x=54..57, y=17..25)
    c.fill_rect(54, 17, 56, 22, pk[5])
    c.set(55, 19, rd[4])
    c.fill_rect(43, 24, 55, 27, cr[5])
    c.hline(44, 54, 25, og[4])

    # Pink shelf lip 1 (y=28..29)
    c.hline(4, 57, 28, wh[5])
    c.hline(4, 57, 29, pk[4])

    # ================= MIDDLE SHELF (y=30..35): Authentic Japanese Ceramic Bowls! =================
    # Nested stacks of ceramic chawan & kobachi bowls with visible 3/4 elliptical rims!
    bowl_stacks = [
        (6, 5, bl[3], wh[6], bl[5]),       # Classic blue-and-white Sometsuke rice bowls
        (13, 6, wh[5], bl[4], wh[6]),      # Indigo wave noodle bowls
        (23, 5, pk[4], pk[5], wh[6]),      # Sakura pastel ceramic bowls
        (29, 5, tl[4], tl[5], cr[6]),      # Celadon green matcha/soup bowls
        (35, 4, cr[4], cr[6], og[3]),      # Warm cream pottery cups
        (42, 6, nv[3], nv[5], wh[6]),      # Deep navy glaze donburi stack
        (50, 6, yw[4], yw[5], wh[6]),      # Sunny yellow kids' tableware stack
    ]
    for bx, bw, body_c, rim_c, in_c in bowl_stacks:
        c.fill_rect(bx, 32, bx + bw - 1, 35, body_c)
        c.hline(bx + 1, bx + bw - 2, 33, rim_c)   # nested stack stripe
        c.hline(bx, bx + bw - 1, 31, rim_c)       # top bowl outer lip
        c.hline(bx + 1, bx + bw - 2, 30, in_c)    # 3/4 elliptical inner bowl mouth

    # Pink shelf lip 2 (y=36..37)
    c.hline(4, 57, 36, wh[5])
    c.hline(4, 57, 37, pk[4])

    # ================= LOWER SHELF (y=38..42): Pastel Plastic Storage Baskets =================
    baskets = [
        (5, 7, pk[4], pk[5]),
        (13, 7, wh[5], cw[4]),
        (23, 8, tl[5], wh[6]),
        (32, 7, yw[5], yw[4]),
        (42, 7, bl[5], wh[6]),
        (50, 7, pk[5], pk[4]),
    ]
    for bx, bw, c1, c2 in baskets:
        c.fill_rect(bx, 39, bx + bw - 1, 42, c1)
        c.hline(bx, bx + bw - 1, 38, c2)
        c.hline(bx + 2, bx + bw - 3, 40, wh[6])   # cut-out carry handle hole

    # Clean pink & white base plinth + feet (y=43..44)
    c.hline(3, 58, 43, pk[3])
    for fx in (4, 20, 40, 56):
        c.fill_rect(fx, 44, fx + 2, 44, cw[2])
    c.ground_shadow(7, 44, 55, 44, asph[1])

    c.save("jp-j14-100yen-shop-rk")


# ==============================================================================
# 4. jp-j14-super-produce-b (4x2 = 64x32, Class B)
#    Bright Japanese neighborhood supermarket angled wooden produce stand
#    brimming with apples, mikan oranges, daikon radish and green cabbages.
# ==============================================================================
def gen_super_produce_b() -> None:
    c = Canvas(64, 32)
    wd, cd, fw = P["wood"], P["cedar"], P["floorwood"]
    rd, mp, og, yw = P["red"], P["maple"], P["orange"], P["yellow"]
    gr, fo, wh, cw, cr, ku = P["green"], P["foliage"], P["white"], P["coolwhite"], P["cream"], P["kuro"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(4, 29, 61, 30, asph[1])
    c.ground_shadow(60, 8, 61, 29, asph[1])

    # --- Slim Rear Wooden POP Price Rail (Class B 2px thin backboard rail, x=3..59, y=2..4) ---
    c.fill_rect(3, 2, 59, 4, wd[2])
    c.hline(4, 58, 2, cd[5])
    # 4 Authentic Japanese Supermarket White-and-Red Price Cards ("りんご / みかん / 大根 / キャベツ")
    for px in (7, 21, 35, 49):
        c.fill_rect(px, 1, px + 7, 4, wh[6])
        c.hline(px, px + 7, 1, rd[3])      # red top price header stripe
        c.set(px + 2, 3, ku[1])
        c.set(px + 4, 3, rd[4])
        c.set(px + 5, 3, rd[4])

    # --- Deep 3/4 Angled Cedar Wood Produce Display Bed (x=2..59, y=5..19) ---
    # Strictly vertical left & right solid timber side cheeks
    c.fill_rect(2, 5, 59, 28, wd[0])
    c.fill_rect(3, 5, 4, 19, cd[5])
    c.fill_rect(57, 5, 58, 19, cd[3])
    c.hline(3, 58, 5, cd[6])

    # Green plastic grass liner mat inside the 4 wooden crate compartments (y=6..17)
    c.fill_rect(5, 6, 56, 17, fo[2])
    for dx in (18, 31, 44):
        c.vline(dx, 6, 18, cd[4])          # wooden bin dividers

    # ---- BIN 1 (x=5..17, y=6..17): Plump Glossy Crimson Fuji Apples (りんご)! ----
    apple_positions = [
        (6, 6), (10, 6), (14, 6),
        (5, 10), (9, 10), (13, 10),
        (7, 14), (11, 14), (14, 14),
    ]
    for ax, ay in apple_positions:
        c.fill_rect(ax, ay, ax + 2, ay + 2, rd[3])
        c.set(ax, ay, rd[4])
        c.set(ax, ay + 1, rd[4])
        c.set(ax + 1, ay, wh[6])           # crisp glossy apple shine!
        c.set(ax + 2, ay + 2, mp[2])       # shaded bottom curve
        c.set(ax + 1, ay - 1, wd[2])       # tiny stem dimple

    # ---- BIN 2 (x=19..30, y=6..17): Bright Japanese Mikan Oranges (みかん)! ----
    mikan_positions = [
        (19, 6), (23, 6), (27, 6),
        (20, 10), (24, 10), (27, 10),
        (19, 14), (23, 14), (27, 14),
    ]
    for ox, oy in mikan_positions:
        c.fill_rect(ox, oy, ox + 2, oy + 2, og[4])
        c.set(ox, oy, yw[5])               # sunny citrus top-left highlight
        c.set(ox + 2, oy + 2, og[2])       # warm shaded underside
        c.set(ox + 1, oy, gr[4])           # tiny green calyx dot!

    # ---- BIN 3 (x=32..43, y=6..17): Crisp White Daikon Radishes with Leafy Green Tops (大根)! ----
    # 4 long plump white daikon roots angled neatly from leafy top-right to white tip bottom-left
    daikon_rows = [7, 10, 13, 15]
    for dy in daikon_rows:
        # Leafy green radish crown on upper/right end (x=40..43)
        c.fill_rect(40, dy - 1, 43, dy, fo[4])
        c.set(41, dy - 1, gr[5])
        # Smooth white daikon root cylinder (x=33..39)
        c.hline(33, 39, dy, wh[6])
        c.hline(33, 39, dy + 1, cw[4])
        c.set(39, dy, gr[5])               # pale green neck gradient near leaves!

    # ---- BIN 4 (x=45..56, y=6..17): Fresh Round Layered Spring Green Cabbages (キャベツ)! ----
    cabbage_positions = [
        (45, 6), (51, 6),
        (46, 12), (52, 12),
    ]
    for cx, cy in cabbage_positions:
        c.fill_rect(cx, cy, cx + 4, cy + 4, gr[4])
        c.hline(cx + 1, cx + 3, cy, fo[6])         # bright crisp outer leaf crest
        c.vline(cx, cy + 1, cy + 3, gr[5])
        c.vline(cx + 4, cy + 1, cy + 3, fo[3])     # shaded right curve
        c.hline(cx + 1, cx + 3, cy + 4, fo[2])
        c.set(cx + 2, cy + 2, cr[6])               # pale cabbage leaf vein curl!
        c.set(cx + 1, cy + 2, fo[6])

    # --- Front 3/4 Cedar Retaining Lip & Slatted Wooden Stand Base (y=18..28) ---
    c.hline(3, 58, 18, cd[6])              # bright planed cedar front retaining rail
    c.hline(3, 58, 19, fw[3])              # warm timber lip bevel
    c.hline(3, 58, 20, wd[1])              # crisp overhang shadow

    # Lower slatted wooden skirt & under-table plastic harvest crates (y=21..27)
    c.fill_rect(3, 21, 58, 27, cd[4])
    c.vline(3, 21, 27, cd[5])
    c.vline(58, 21, 27, wd[2])
    c.vline(30, 21, 27, wd[3])             # center timber post

    # Left under-shelf bay (x=6..28, y=22..26): Stacked green & yellow plastic farm crates
    c.fill_rect(6, 22, 28, 26, wd[1])
    c.fill_rect(8, 23, 17, 26, gr[3])
    c.hline(8, 17, 23, gr[4])
    c.fill_rect(19, 23, 27, 26, yw[3])
    c.hline(19, 27, 23, yw[4])

    # Right under-shelf bay (x=33..55, y=22..26): Brown cardboard mikan cartons ("みかん")
    c.fill_rect(33, 22, 55, 26, wd[1])
    c.fill_rect(35, 22, 44, 26, cd[5])
    c.hline(36, 43, 24, og[4])
    c.fill_rect(46, 22, 54, 26, cd[4])
    c.hline(47, 53, 24, rd[3])

    # Sturdy timber feet & base shadow (y=28)
    for fx in (3, 29, 56):
        c.fill_rect(fx, 28, fx + 2, 28, wd[2])
    c.ground_shadow(6, 28, 55, 28, asph[1])

    c.save("jp-j14-super-produce-b")


# ==============================================================================
# 5. jp-j14-super-bento-dsc (4x2 = 64x32, Class B)
#    Evening supermarket chilled island counter displaying sushi trays and
#    karaage bento packs marked with bright yellow half-price discount stickers.
# ==============================================================================
def gen_super_bento_dsc() -> None:
    c = Canvas(64, 32)
    ku, st, cw, wh = P["kuro"], P["steel"], P["coolwhite"], P["white"]
    gl, nv, bl = P["glass"], P["navy"], P["blue"]
    rd, mp, og, yw = P["red"], P["maple"], P["orange"], P["yellow"]
    gr, cr, pk = P["green"], P["cream"], P["pink"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(4, 29, 61, 30, asph[1])
    c.ground_shadow(60, 7, 61, 29, asph[1])

    # Outer open-top refrigerated island showcase (x=2..59, y=3..28)
    c.fill_rect(2, 3, 59, 28, ku[0])

    # --- Deep 3/4 Open Chilled Island Top Plane (y=4..18: rear air grille + chilled well + glass rim) ---
    # Brushed stainless rear air-curtain rail (y=4..5)
    c.hline(3, 58, 4, st[6])
    c.hline(3, 58, 5, st[4])
    c.vline(3, 4, 18, st[5])
    c.vline(58, 4, 18, st[3])

    # Illuminated chilled stainless/frost deck inside well (x=4..57, y=6..17)
    c.fill_rect(4, 6, 57, 17, cw[4])
    c.hline(4, 57, 6, gl[6])               # cool LED air-curtain glow strip
    c.vline(31, 6, 17, st[3])              # center section divider (Sushi left | Karaage Bento right)

    # ---- LEFT WELL (x=5..30, y=7..16): 4 Nigiri Sushi & Sashimi Trays with Yellow 半額 Stickers! ----
    sushi_trays = [
        (5, 7), (18, 7),
        (5, 12), (18, 12),
    ]
    for tx, ty in sushi_trays:
        # Black/red lacquer sushi tray (12x4 px)
        c.fill_rect(tx, ty, tx + 11, ty + 3, ku[1])
        # Row of colorful nigiri pieces inside tray: Maguro red, Salmon orange, Tamago yellow, Ika white, Baran green
        c.fill_rect(tx + 1, ty + 1, tx + 2, ty + 2, rd[4])     # Maguro tuna
        c.fill_rect(tx + 3, ty + 1, tx + 4, ty + 2, og[4])     # Salmon
        c.set(tx + 4, ty + 1, wh[6])                           # salmon marbling
        c.set(tx + 5, ty + 1, gr[4])                           # green baran leaf divider
        c.fill_rect(tx + 6, ty + 1, tx + 7, ty + 2, yw[5])     # Tamago egg
        c.fill_rect(tx + 8, ty + 1, tx + 9, ty + 2, wh[6])     # Shrimp / Squid
        c.set(tx + 8, ty + 1, pk[4])
        # *** Iconic Bright Yellow & Red Circular/Square "半額" (50% OFF) Discount Sticker! ***
        c.fill_rect(tx + 8, ty + 2, tx + 10, ty + 3, yw[5])
        c.set(tx + 9, ty + 2, rd[3])

    # ---- RIGHT WELL (x=32..57, y=7..16): 4 Karaage & Hinomaru Bento Boxes with Yellow 半額 Stickers! ----
    bento_trays = [
        (33, 7), (45, 7),
        (33, 12), (45, 12),
    ]
    for bx, by in bento_trays:
        # Dark bento tray with crimson compartment rim (11x4 px)
        c.fill_rect(bx, by, bx + 10, by + 3, ku[1])
        # Left compartment: Golden fried karaage chicken nuggets + green broccoli!
        c.fill_rect(bx + 1, by + 1, bx + 4, by + 2, og[3])
        c.set(bx + 1, by + 1, og[5])
        c.set(bx + 3, by + 2, og[4])
        c.set(bx + 4, by + 1, gr[4])                           # broccoli floret
        # Right compartment: Fluffy white steamed rice + red umeboshi plum dot!
        c.fill_rect(bx + 5, by + 1, bx + 9, by + 2, wh[6])
        c.set(bx + 7, by + 1, rd[3])                           # hinomaru umeboshi!
        # *** Bright Yellow & Red "半額" Half-Price Sticker on Clear Lid Corner! ***
        c.fill_rect(bx + 7, by + 2, bx + 9, by + 3, yw[5])
        c.set(bx + 8, by + 2, rd[4])

    # --- Front Glass Sneeze Guard Lip & Stainless Bumper Edge (y=18..20) ---
    c.hline(3, 58, 18, gl[6])              # crisp low glass rim highlight
    c.hline(3, 58, 19, st[6])              # brushed steel cart-bumper rail
    c.hline(3, 58, 20, ku[1])              # eave shadow below bumper

    # --- Evening Supermarket Chilled Case Front Apron + "半額セール" Promo Banner (y=21..27) ---
    c.fill_rect(3, 21, 58, 26, ku[2])
    c.vline(3, 21, 26, ku[3])
    c.vline(58, 21, 26, ku[1])
    # Subtle chilled blue LED accent trim on left & right panels
    c.hline(5, 15, 22, bl[4])
    c.hline(46, 56, 22, bl[4])
    # Digital temperature gauge on far left ("04°C")
    c.fill_rect(6, 24, 10, 25, ku[0])
    c.set(7, 24, gl[6])
    c.set(9, 24, gl[6])

    # Loud Evening Yellow-and-Red Magnetic Promo Sign ("夕市 半額 50%OFF", x=18..43, y=21..26)
    c.fill_rect(18, 21, 43, 26, yw[4])
    c.hline(18, 43, 21, yw[5])
    c.fill_rect(19, 22, 28, 25, rd[3])
    # Crisp white "50%" / "半額" pixel strokes inside red box
    c.hline(20, 22, 22, wh[6])
    c.hline(20, 22, 24, wh[6])
    c.vline(21, 22, 25, wh[6])
    c.stroke_rect(24, 22, 27, 25, wh[6])
    # Bold red price exclamation marks on yellow side (x=30..41)
    for sx in (30, 33, 36, 39):
        c.vline(sx, 22, 24, rd[3])
        c.set(sx + 1, 23, rd[2])
    c.vline(41, 22, 25, rd[4])

    # Recessed dark compressor kickplate (y=27..28)
    c.fill_rect(3, 27, 58, 28, ku[0])
    for vx in range(8, 55, 6):
        c.hline(vx, vx + 2, 27, ku[2])

    c.save("jp-j14-super-bento-dsc")


# ==============================================================================
# 6. jp-j14-super-register (4x2 = 64x32, Class B)
#    Unmanned Japanese supermarket checkout lane with scanner terminal,
#    red shopping baskets and plastic-bag roll stand. NO people.
# ==============================================================================
def gen_super_register() -> None:
    c = Canvas(64, 32)
    cw, wh, st, ku = P["coolwhite"], P["white"], P["steel"], P["kuro"]
    rd, mp, yw, og = P["red"], P["maple"], P["yellow"], P["orange"]
    gr, fo, bl, gl, tl = P["green"], P["foliage"], P["blue"], P["glass"], P["teal"]
    cr, cd, wd = P["cream"], P["cedar"], P["wood"]
    asph = P["asphalt"]

    # Ground contact shadows for main checkout lane (left) & poly-bag sacker table (right)
    c.ground_shadow(4, 29, 46, 30, asph[1])
    c.ground_shadow(45, 11, 46, 29, asph[1])
    c.ground_shadow(49, 29, 62, 30, asph[1])
    c.ground_shadow(61, 12, 62, 29, asph[1])

    # ==========================================================================
    # PART A: Unmanned Main Supermarket Checkout Counter (x=2..44, y=3..28)
    # ==========================================================================
    c.fill_rect(2, 8, 44, 28, ku[1])

    # --- Deep 3/4 Checkout Counter Top Plane (x=3..43, y=9..16: 8px deep flat deck) ---
    c.fill_rect(3, 9, 43, 16, st[5])
    c.hline(3, 43, 9, st[4])
    c.vline(3, 9, 16, wh[6])
    c.vline(43, 9, 16, st[3])

    # Left Incoming Conveyor Belt Deck (x=5..18, y=10..15)
    c.fill_rect(5, 10, 18, 15, ku[1])
    c.hline(5, 18, 10, ku[2])
    c.vline(17, 11, 14, yw[4])             # yellow belt sensor stripe

    # Empty Red Japanese Supermarket Basket Resting on Entry End (x=5..13, y=6..12)
    c.fill_rect(5, 7, 13, 12, rd[3])
    c.hline(5, 13, 6, rd[5])               # top 3/4 basket rim
    c.hline(6, 12, 7, mp[1])               # hollow interior of empty basket
    c.hline(6, 12, 8, rd[2])
    c.hline(5, 13, 9, rd[4])               # front basket rim
    for lx in (6, 8, 10, 12):
        c.set(lx, 11, mp[1])               # plastic mesh holes
    c.hline(8, 10, 6, ku[2])               # folded black carry handles

    # Center Recessed Flatbed Laser Scanner & Slim Dual-Screen POS Terminal (x=20..32)
    # Flatbed glass barcode scanner flush in stainless counter (x=20..26, y=11..15)
    c.stroke_rect(20, 11, 26, 15, st[3])
    c.fill_rect(21, 12, 25, 14, gl[4])
    c.hline(22, 24, 13, rd[4])             # red barcode laser line!

    # Upright POS Register Terminal rising behind scanner (Class B slim top bezel, x=21..31, y=2..10)
    c.fill_rect(21, 3, 31, 10, ku[1])
    c.hline(21, 31, 2, cw[5])              # slim 1-2px monitor top edge
    # Left screen: Customer-facing glowing cyan/green price display (x=22..26, y=4..8)
    c.fill_rect(22, 4, 26, 8, gl[2])
    c.hline(23, 25, 5, tl[5])              # glowing green "¥0" ready digits
    c.hline(23, 25, 7, gl[6])
    # Right unit: White receipt printer with crisp paper tab + card swipe slot (x=28..30, y=4..9)
    c.fill_rect(28, 5, 30, 9, cw[4])
    c.hline(28, 30, 4, wh[6])              # white receipt tip peeking out!

    # Right Outgoing Stainless Slide Area & Semi-Self IC Card Pad (x=33..42, y=10..15)
    c.fill_rect(34, 10, 38, 14, ku[2])
    c.fill_rect(35, 11, 37, 13, bl[4])     # blue IC contactless card pad
    c.set(36, 12, gl[6])
    c.vline(40, 10, 15, st[4])             # stainless tray ridge

    # --- Front Vertical Checkout Cabinet Facade (x=3..43, y=17..28) ---
    c.hline(3, 43, 17, wh[6])              # crisp stainless front edge highlight
    c.hline(3, 43, 18, st[3])              # eave shadow

    # Clean cream-white front body with fresh supermarket-green lane band
    c.fill_rect(3, 19, 43, 26, cw[5])
    c.vline(3, 19, 26, wh[6])
    c.vline(43, 19, 26, cw[3])
    c.fill_rect(3, 20, 32, 23, gr[3])
    c.hline(3, 32, 20, gr[4])

    # Yellow Lane Number "2" Badge on Left Front (x=6..10, y=20..24)
    c.fill_rect(6, 20, 10, 24, yw[5])
    c.hline(7, 9, 21, ku[0])
    c.set(8, 22, ku[0])
    c.hline(7, 9, 23, ku[0])

    # Built-in Front Cubby Holding Nested Empty Red Shopping Baskets (x=34..42, y=19..26)
    c.fill_rect(34, 19, 42, 26, ku[1])
    for by in (20, 22, 24):
        c.hline(35, 41, by, rd[4])
        c.hline(35, 41, by + 1, mp[2])

    # Dark rubber bumper base kickplate (y=27..28)
    c.fill_rect(3, 27, 43, 28, ku[1])

    # ==========================================================================
    # PART B: Japanese Supermarket Self-Bagging Sacker Table & Poly-Bag Roll Stand
    #         (サッカー台 + ポリ袋ロールスタンド, x=47..60, y=3..28)
    # ==========================================================================
    # Lower pale-wood bagging table (x=47..60, y=10..28)
    c.fill_rect(47, 10, 60, 28, wd[1])
    # 3/4 Tabletop (y=11..16: 6px warm cream/birch top + y=17 front edge)
    c.fill_rect(48, 11, 59, 16, cr[5])
    c.hline(48, 59, 11, cr[4])
    c.vline(48, 11, 16, cr[6])
    c.hline(48, 59, 17, cr[6])             # crisp front edge
    c.hline(48, 59, 18, cd[3])             # eave shadow

    # Tall Chrome T-Bar Stand Holding Twin Translucent White Plastic Bag Rolls! (y=3..12)
    c.vline(53, 4, 13, st[4])              # central chrome mast
    c.hline(49, 57, 4, st[6])              # top T-bar spindle
    # Left & right white poly-bag rolls hanging down (x=49..51 & x=55..57, y=5..9)
    c.fill_rect(49, 5, 51, 9, wh[6])
    c.vline(51, 5, 9, cw[4])
    c.fill_rect(55, 5, 57, 9, wh[6])
    c.vline(57, 5, 9, cw[4])
    # Tiny green bag-sealing tape dispenser on tabletop right (x=56..58, y=13..15)
    c.fill_rect(56, 13, 58, 15, gr[4])
    c.set(57, 13, yw[5])

    # Bagging table front body with open waste-paper / basket slot (y=19..28)
    c.fill_rect(48, 19, 59, 27, cd[5])
    c.fill_rect(50, 21, 57, 26, wd[2])
    c.fill_rect(51, 23, 56, 26, cw[4])     # inner recycling bin box
    c.hline(48, 59, 28, wd[1])

    c.save("jp-j14-super-register")


# ==============================================================================
# 7. jp-j14-super-cart-row (3x2 = 48x32, Class B)
#    Nested row of gleaming chrome Japanese supermarket shopping carts parked
#    beside a cute yellow kid-sized mini cart.
# ==============================================================================
def gen_super_cart_row() -> None:
    c = Canvas(48, 32)
    st, cw, wh, ku = P["steel"], P["coolwhite"], P["white"], P["kuro"]
    rd, mp, yw, og = P["red"], P["maple"], P["yellow"], P["orange"]
    bl, gl, pk = P["blue"], P["glass"], P["pink"]
    asph = P["asphalt"]

    # Ground contact shadows for nested cart train (left) & yellow kid cart (right)
    c.ground_shadow(4, 27, 32, 29, asph[1])
    c.ground_shadow(34, 27, 46, 29, asph[1])

    # ==========================================================================
    # PART A: Nested Row of 4 Gleaming Chrome Japanese Shopping Carts (x=2..31, y=5..28)
    #         Telescoped left-to-right in crisp 3/4 view!
    # ==========================================================================
    # 4 nested red push-handles & nested chrome wire basket bodies at x=3, 8, 13, 18
    # Continuous nested wire basket body across x=4..18, y=8..20 before drawing handles
    c.fill_rect(4, 8, 18, 20, ku[2])
    for wx in range(5, 19, 2):
        c.vline(wx, 8, 20, st[4])
    c.hline(4, 18, 16, st[4])
    c.hline(4, 18, 20, st[5])

    handle_xs = [3, 8, 13, 18]
    for idx, hx in enumerate(handle_xs):
        # Vertical red/chrome handle uprights + 3/4 red handle bar across y=5..11
        c.vline(hx, 6, 22, st[4])
        c.vline(hx, 6, 14, rd[3] if idx % 2 == 0 else rd[4])
        c.vline(hx + 1, 5, 11, rd[4])
        c.set(hx + 1, 5, rd[5])            # bright red push-bar highlight
        c.set(hx + 1, 8, wh[6])            # white coin-lock / store badge on handle center
        # Nested 3/4 top basket side rims stepping into one another
        c.hline(hx + 2, hx + 4, 7, wh[6])  # gleaming upper rim
        c.hline(hx + 2, hx + 4, 13, st[6]) # front-facing nested basket top rim

        # Lower tubular leg base & rear/front wheels for each nested cart!
        c.hline(hx, hx + 4, 23, st[3])
        # Rear wheel (higher y=24..25, darker)
        c.fill_rect(hx + 1, 24, hx + 2, 25, ku[2])
        # Front wheel (lower y=26..28, brighter hub)
        c.fill_rect(hx + 1, 26, hx + 2, 28, ku[1])
        c.set(hx + 1, 26, st[5])

    # Lead (Front-Rightmost) Full Chrome Wire Basket (x=19..30, y=7..21)
    # 3/4 Rectangular Open Wire Basket Top Mouth (x=19..30, y=7..13: 7px 3/4 top opening!)
    c.stroke_rect(19, 7, 30, 13, st[5])
    c.hline(19, 30, 7, wh[6])              # rear top chrome rail highlight
    c.fill_rect(20, 8, 29, 12, ku[3])      # hollow open interior seen from 3/4 above
    # Inner bottom wire grid visible through open basket mouth
    for gx in (21, 24, 27):
        c.vline(gx, 8, 12, st[3])
    c.hline(20, 29, 10, st[3])
    # Red fold-down child-seat flap inside rear of lead cart (x=20..21, y=8..12)
    c.vline(20, 8, 12, rd[4])
    # Crisp gleaming front top rim of lead basket (y=13) + red plastic corner bumpers!
    c.hline(19, 30, 13, wh[6])
    c.set(19, 13, rd[4])
    c.set(30, 13, rd[4])

    # Front Wire Mesh Face of Lead Basket (x=19..30, y=14..20)
    c.fill_rect(19, 14, 30, 20, ku[2])
    for wx in (19, 21, 23, 25, 27, 29, 30):
        c.vline(wx, 14, 20, st[5] if wx in (19, 25, 30) else st[4])
    c.hline(19, 30, 17, st[4])
    c.hline(19, 30, 20, st[5])             # basket floor rim
    c.set(30, 20, rd[4])                   # lower nose red bumper guard

    # Lead Cart Lower Chrome Chassis & Nose Caster Wheels (x=20..30, y=21..28)
    c.vline(20, 21, 25, st[4])
    c.vline(29, 21, 25, st[5])
    c.hline(20, 30, 24, st[5])
    # Rear nose wheel (y=24..25) & Front nose wheel (y=26..28)
    c.fill_rect(28, 23, 29, 24, ku[2])
    c.fill_rect(28, 26, 30, 28, ku[1])
    c.set(29, 26, st[6])

    # ==========================================================================
    # PART B: Cute Yellow Kid-Sized Mini Cart / Kyarakuru Cart (x=33..45, y=2..28)
    # ==========================================================================
    # Tall safety visibility pole + cheerful red/pink triangle pennant flag at top! (y=2..11)
    c.vline(35, 2, 12, st[5])
    c.fill_rect(36, 2, 40, 4, rd[4])
    c.hline(36, 39, 3, yw[5])
    c.set(40, 3, rd[3])

    # Kid-height red push handle on left/rear of mini cart (x=33..35, y=10..15)
    c.vline(33, 10, 15, rd[4])
    c.set(34, 10, rd[5])
    c.hline(33, 35, 14, st[4])

    # Cute Bright-Yellow Mini Basket & Toy-Car Lower Body (x=35..45, y=11..25)
    # 3/4 Open Mini Yellow Basket Top (x=35..43, y=11..15: 5px 3/4 opening)
    c.fill_rect(35, 11, 43, 15, yw[4])
    c.hline(35, 43, 11, yw[5])
    c.fill_rect(36, 12, 42, 14, og[2])     # open mini basket interior
    c.hline(35, 43, 15, yw[5])             # crisp front basket lip
    c.set(36, 15, wh[6])

    # Molded Yellow & Orange Mini-Coupe Cart Body below basket (x=35..45, y=16..24)
    c.fill_rect(35, 16, 44, 23, yw[4])
    c.fill_rect(43, 18, 45, 23, yw[4])     # cute rounded front toy-car nose!
    c.hline(35, 43, 16, og[4])             # cheerful orange waist stripe
    c.vline(35, 16, 23, yw[5])
    # Cute blue steering wheel peek & cheerful white/blue headlight eyes on front nose!
    c.set(38, 13, bl[4])
    c.fill_rect(37, 18, 40, 21, wh[6])     # cute white side emblem star/circle
    c.set(38, 19, pk[4])
    c.set(45, 19, wh[6])                   # mini headlight!
    c.set(45, 22, og[4])                   # mini bumper!
    c.hline(35, 45, 24, og[3])             # lower chassis skirt

    # 4 Chunky Mini Caster Wheels (y=25..28)
    c.fill_rect(36, 25, 37, 26, ku[2])     # rear-back wheel
    c.fill_rect(42, 25, 43, 26, ku[2])     # front-back wheel
    c.fill_rect(36, 26, 38, 28, ku[1])     # left front wheel
    c.set(37, 27, yw[5])
    c.fill_rect(42, 26, 44, 28, ku[1])     # right front wheel
    c.set(43, 27, yw[5])

    c.save("jp-j14-super-cart-row")


# ==============================================================================
# 8. jp-j14-clinic-recept (4x2 = 64x32, Class B)
#    Unmanned calm pale-mint Japanese neighborhood clinic reception desk with
#    sliding glass window, patient basket and sanitizer pump. NO people.
# ==============================================================================
def gen_clinic_recept() -> None:
    c = Canvas(64, 32)
    tl, gr, fo, gl = P["teal"], P["green"], P["foliage"], P["glass"]
    wh, cw, cr, st, ku = P["white"], P["coolwhite"], P["cream"], P["steel"], P["kuro"]
    gl, bl, nv, pk, yw = P["glass"], P["blue"], P["navy"], P["pink"], P["yellow"]
    cd, wd = P["cedar"], P["wood"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(4, 29, 61, 30, asph[1])
    c.ground_shadow(60, 14, 61, 29, asph[1])

    # --- Lower Clinic Reception Counter Base Silhouette (x=3..59, y=11..28) ---
    c.fill_rect(3, 11, 59, 28, tl[1])

    # --- Deep 3/4 Countertop Slab (x=4..58, y=12..17: 6px clean ivory-cream laminate top) ---
    c.fill_rect(4, 12, 58, 17, cr[6])
    c.hline(4, 58, 12, cr[4])
    c.vline(4, 12, 17, wh[6])
    c.vline(58, 12, 17, cr[4])
    c.hline(4, 58, 18, wh[6])              # crisp front counter bevel highlight
    c.hline(4, 58, 19, tl[2])              # gentle counter overhang shadow

    # --- Upper Sliding Frosted-Glass Reception Window (Class B slim 2px frame, x=14..48, y=2..13) ---
    # White aluminum window frame (strictly vertical sides, slim 2px top header — NOT a thick roof!)
    c.fill_rect(14, 2, 48, 13, cw[3])
    c.hline(14, 48, 2, wh[6])
    c.hline(14, 48, 3, cw[5])
    c.vline(14, 2, 13, wh[6])
    c.vline(48, 2, 13, cw[2])

    # Twin Overlapping Sliding Frosted-Glass Panes (x=16..31 & x=31..46, y=4..12)
    # Unmanned calm backlit clinic interior glow behind frosted glass (ZERO people!)
    c.fill_rect(16, 4, 30, 12, gl[6])
    c.fill_rect(32, 4, 46, 12, cw[5])
    c.vline(31, 4, 12, st[5])              # center sliding aluminum overlap mullion
    # Subtle diagonal glass sheen + frosted privacy stripe across middle
    c.hline(16, 30, 8, wh[6])
    c.hline(32, 46, 8, gl[6])
    c.set(18, 5, wh[6])
    c.set(19, 4, wh[6])

    # Calm Mint/Blue "受付" (Reception) Plaque Mounted at Top Center (x=27..35, y=3..5)
    c.fill_rect(27, 3, 35, 5, tl[3])
    c.hline(27, 35, 3, tl[4])
    c.set(29, 4, wh[6])
    c.set(30, 4, wh[6])
    c.set(32, 4, wh[6])
    c.set(33, 4, wh[6])

    # Open Pass-Through Document & Speaking Arch Slot at Bottom Center of Glass (x=26..36, y=10..13)
    c.fill_rect(26, 10, 36, 12, ku[3])
    c.hline(26, 36, 9, wh[6])              # rounded/beveled slot frame
    c.hline(26, 36, 13, cr[5])             # counter surface continuing into pass-through

    # --- Authentic Japanese Clinic Countertop Micro-Props (on 3/4 top y=7..16) ---
    # 1. Left: Alcohol Hand Sanitizer Pump Bottle (手指消毒ポンプ, x=7..10, y=7..15)
    c.hline(8, 10, 7, wh[6])               # pump head & spout pointing right!
    c.vline(8, 8, 9, cw[4])                # pump neck
    c.fill_rect(7, 10, 10, 15, wh[6])      # clean translucent/white bottle body
    c.vline(10, 10, 15, cw[4])
    c.fill_rect(7, 12, 9, 13, bl[4])       # clean blue medical sanitizer label

    # 2. Center-Left: Blue Plastic Patient Card & Insurance Tray ("診察券入れ", x=18..25, y=13..16)
    c.fill_rect(18, 13, 25, 16, bl[4])
    c.hline(18, 25, 13, bl[5])
    c.fill_rect(19, 14, 24, 15, bl[3])     # tray recess
    c.fill_rect(20, 14, 22, 15, wh[6])     # crisp white clinic ID card resting inside!

    # 3. Center-Right: Pastel-Pink Pen Stand & Small Clipboard (x=39..44, y=11..16)
    c.fill_rect(39, 14, 43, 16, cd[5])     # mini wooden sign-in clipboard
    c.fill_rect(40, 14, 42, 15, wh[6])
    c.fill_rect(45, 12, 46, 15, pk[4])     # pastel pen cup
    c.set(45, 11, bl[4])                   # ballpoint pen tip

    # 4. Far-Right: Compact MyNumber / Queue Ticket Reader & Tiny Calming Plant (x=50..56, y=8..15)
    c.fill_rect(50, 10, 53, 15, cw[5])
    c.fill_rect(51, 11, 52, 12, gl[5])     # glowing blue card-reader screen
    # Tiny white ceramic pot with fresh green leaf sprig (x=55..57, y=9..15)
    c.fill_rect(55, 9, 57, 11, gr[4])
    c.set(56, 9, fo[6])
    c.fill_rect(55, 12, 57, 15, wh[6])

    # --- Calm Pale-Mint Front Counter Paneling with Medical Cross Emblem (y=20..28) ---
    c.fill_rect(4, 20, 58, 26, tl[5])
    c.vline(4, 20, 26, wh[6])
    c.vline(58, 20, 26, tl[3])
    # Clean vertical decorative panel seams
    c.vline(19, 20, 26, tl[4])
    c.vline(43, 20, 26, tl[4])
    c.hline(5, 57, 20, wh[5])

    # Reassuring White & Emerald Clinic Cross Badge on Left Front Panel (x=8..14, y=21..25)
    c.fill_rect(8, 21, 14, 25, wh[6])
    c.hline(10, 12, 23, tl[3])
    c.vline(11, 22, 24, tl[3])

    # Warm natural wood recessed baseboard kickplate (y=27..28)
    c.hline(4, 58, 27, cd[4])
    c.hline(4, 58, 28, wd[2])

    c.save("jp-j14-clinic-recept")


# ==============================================================================
# 9. jp-j14-dental-wait-sf (3x2 = 48x32, Class B)
#    Tidy Japanese clinic waiting-room pastel vinyl bench beside a small wood
#    shelf holding health pamphlets and kids' picture books. NO people.
# ==============================================================================
def gen_dental_wait_sf() -> None:
    c = Canvas(48, 32)
    tl, gr, fo, gl = P["teal"], P["green"], P["foliage"], P["glass"]
    wh, cw, cr, st, ku = P["white"], P["coolwhite"], P["cream"], P["steel"], P["kuro"]
    cd, wd, fw = P["cedar"], P["wood"], P["floorwood"]
    pk, yw, og, bl, rd = P["pink"], P["yellow"], P["orange"], P["blue"], P["red"]
    asph = P["asphalt"]

    # Ground contact shadows for bench (left) & wood book/pamphlet rack (right)
    c.ground_shadow(4, 28, 32, 30, asph[1])
    c.ground_shadow(34, 28, 46, 30, asph[1])

    # ==========================================================================
    # PART A: Unmanned Pastel-Mint Vinyl 3-Seater Clinic Waiting Bench (x=2..31, y=7..28)
    # ==========================================================================
    # Backrest Cushion with 3/4 Top Thickness Bolster (x=3..30, y=7..15)
    c.fill_rect(3, 7, 30, 15, tl[2])
    # 3/4 Top bolster plane (y=8..10: 3px soft rounded vinyl top)
    c.hline(4, 29, 8, tl[5])
    c.hline(4, 29, 9, wh[6])               # clean vinyl top-left sheen
    c.hline(4, 29, 10, tl[4])
    # Front padded backrest face divided into 3 tidy cushions (y=11..14)
    c.fill_rect(4, 11, 29, 14, tl[4])
    c.vline(4, 8, 14, tl[5])
    c.vline(29, 8, 14, tl[3])
    c.vline(12, 8, 14, tl[3])              # cushion seam 1
    c.vline(21, 8, 14, tl[3])              # cushion seam 2
    c.hline(4, 29, 14, tl[3])              # lumbar crease shadow

    # --- Deep 3/4 Padded Vinyl Seat Plane (x=2..31, y=15..20: 6px flat seat + y=21 front roll) ---
    c.fill_rect(2, 15, 31, 23, tl[1])
    c.fill_rect(3, 15, 30, 20, tl[5])
    c.hline(3, 30, 15, tl[4])
    c.vline(3, 15, 20, wh[6])
    c.vline(30, 15, 20, tl[3])
    # 3-seat stitched cushion dividers on 3/4 seat surface
    c.vline(12, 15, 20, tl[4])
    c.vline(21, 15, 20, tl[4])
    # Crisp front rounded vinyl seat edge (y=21) + front apron skirt (y=22..23)
    c.hline(3, 30, 21, wh[6])
    c.hline(3, 30, 22, tl[4])
    c.hline(3, 30, 23, tl[2])

    # Clean Brushed-Steel / Natural Wood Clinic Bench Legs (y=24..28, rear/front 3/4 depth)
    # Rear legs (slightly inward & darker, y=24..26)
    c.fill_rect(6, 24, 7, 26, st[3])
    c.fill_rect(26, 24, 27, 26, st[3])
    # Front legs with white floor glides (y=24..28)
    for lx in (4, 16, 28):
        c.fill_rect(lx, 24, lx + 1, 27, st[5])
        c.set(lx, 24, wh[6])
        c.hline(lx, lx + 1, 28, cw[4])

    # ==========================================================================
    # PART B: Small Warm-Wood Magazine, Health Pamphlet & Kids' Picture-Book Shelf
    #         (x=33..45, y=4..28)
    # ==========================================================================
    c.fill_rect(33, 4, 45, 28, wd[1])

    # --- 3/4 Wooden Shelf Top Plane (x=34..44, y=5..8: 4px top + y=9 edge) ---
    c.fill_rect(34, 5, 44, 8, cd[5])
    c.hline(34, 44, 5, cd[4])
    c.vline(34, 5, 27, cd[6])
    c.vline(44, 5, 27, cd[3])
    c.hline(34, 44, 9, cd[6])              # crisp wooden top lip
    c.hline(34, 44, 10, wd[2])             # eave shadow

    # Cute Dental Clinic White Tooth Model / Tissue Box Sitting on Top of Wood Rack! (x=36..42, y=2..7)
    # Left: Cute white molar tooth mascot model (歯の模型, x=36..38, y=3..6)
    c.fill_rect(36, 3, 38, 5, wh[6])
    c.set(36, 6, wh[6])                    # left tooth root
    c.set(38, 6, wh[6])                    # right tooth root
    c.set(37, 4, gl[6])                    # healthy tooth sparkle
    # Right: Tiny potted air-plant / green leaf cup (x=40..42, y=3..6)
    c.fill_rect(40, 3, 42, 4, gr[4])
    c.set(41, 3, fo[6])
    c.fill_rect(40, 5, 42, 6, pk[5])

    # --- Tier 1 Display Pocket (y=11..17): Health & Dental Care Pamphlets! ---
    c.fill_rect(35, 11, 43, 16, wd[2])
    # 3 crisp face-out medical/dental leaflets (white/blue, mint/white, cream/pink)
    c.fill_rect(35, 11, 37, 15, wh[6])
    c.hline(35, 37, 12, bl[4])
    c.fill_rect(38, 11, 40, 15, tl[5])
    c.set(39, 12, wh[6])
    c.fill_rect(41, 11, 43, 15, cr[6])
    c.hline(41, 43, 12, pk[4])
    # Wooden front retaining bar across Tier 1 (y=16..17)
    c.hline(35, 43, 16, cd[6])
    c.hline(35, 43, 17, cd[4])

    # --- Tier 2 Display Pocket (y=18..25): Colorful Japanese Kids' Picture Books (絵本)! ---
    c.fill_rect(35, 18, 43, 24, wd[2])
    # Sunny yellow picture book (left), Strawberry red/pink picture book (mid), Sky-blue book (right)
    c.fill_rect(35, 18, 37, 23, yw[5])
    c.set(36, 20, og[4])                   # cute bear/sun spot on cover
    c.fill_rect(38, 19, 40, 23, rd[4])
    c.set(39, 20, wh[6])                   # cute white character dot
    c.fill_rect(41, 18, 43, 23, bl[5])
    c.set(42, 20, yw[5])
    # Wooden front retaining bar across Tier 2 (y=24..25)
    c.hline(35, 43, 24, cd[6])
    c.hline(35, 43, 25, cd[4])

    # Base wooden plinth & feet (y=26..28)
    c.hline(34, 44, 26, wd[3])
    c.fill_rect(34, 27, 35, 28, cd[4])
    c.fill_rect(43, 27, 44, 28, cd[3])

    c.save("jp-j14-dental-wait-sf")


# ==============================================================================
# 10. jp-j14-pharmacy-bag-rk (3x3 = 48x48, Class A)
#     Clean white Japanese dispensing pharmacy shelf packed with neatly labeled
#     medicine bottles, ointment jars and white prescription paper bags.
# ==============================================================================
def gen_pharmacy_bag_rk() -> None:
    c = Canvas(48, 48)
    wh, cw, st, ku = P["white"], P["coolwhite"], P["steel"], P["kuro"]
    tl, gr, bl, nv, gl = P["teal"], P["green"], P["blue"], P["navy"], P["glass"]
    pk, rd, yw, og, ch, cr = P["pink"], P["red"], P["yellow"], P["orange"], P["cha"], P["cream"]
    asph = P["asphalt"]

    # Ground contact shadow
    c.ground_shadow(5, 45, 45, 46, asph[1])
    c.ground_shadow(44, 7, 45, 45, asph[1])

    # Strictly vertical clinical white dispensing cabinet silhouette (x=3..43, y=2..44)
    c.fill_rect(3, 2, 43, 44, cw[0])

    # --- Class A 3/4 Clean Clinical White Cabinet Roof Slab (y=3..8: 6px top + y=9 edge + y=10 eave) ---
    c.fill_rect(4, 3, 42, 8, cw[4])
    c.hline(4, 42, 3, cw[3])
    c.vline(4, 3, 8, wh[6])
    c.vline(42, 3, 8, cw[2])
    # Neatly stacked white pharmacy bottle supply cartons resting on top back (3/4 top visible)
    c.fill_rect(8, 4, 18, 7, wh[6])
    c.hline(8, 18, 4, cw[5])
    c.hline(9, 17, 6, tl[4])
    c.fill_rect(26, 4, 37, 7, wh[5])
    c.hline(27, 36, 6, bl[4])
    c.hline(4, 42, 9, wh[6])               # crisp clinical white front top edge
    c.hline(4, 42, 10, cw[2])              # crisp eave shadow

    # --- Clean Emerald/Teal & White "調剤 / 処方せん" Header Band (y=11..13) ---
    c.fill_rect(4, 11, 42, 13, tl[4])
    c.hline(4, 42, 11, tl[5])
    c.vline(4, 11, 43, wh[6])
    c.vline(42, 11, 43, cw[3])
    # Green pharmacy cross badge on left + crisp white index labels
    c.fill_rect(6, 11, 10, 13, wh[6])
    c.set(8, 12, gr[3])
    for lx in (14, 18, 22, 29, 34, 38):
        c.hline(lx, lx + 1, 12, wh[6])

    # --- Interior Clinical White Shelving & Center Divider (x=5..41, y=14..41) ---
    c.fill_rect(5, 14, 41, 41, cw[4])
    c.vline(23, 14, 41, cw[2])             # center cabinet divider
    c.vline(24, 14, 41, wh[6])

    # Horizontal shelf ledges at y=20, y=27, y=34 + subtle under-shelf shadow
    for sy in (20, 27, 34):
        c.hline(5, 41, sy, wh[6])
        c.hline(5, 41, sy + 1, cw[2])

    # ================= TIER 1 (y=14..19): Amber Reagent/Syrup Bottles & Tablet Jars =================
    # Left Bay (x=6..22): 4 Amber brown glass medicine bottles with crisp white labels & caps!
    for bx in (6, 10, 14, 18):
        c.hline(bx, bx + 2, 14, wh[6])             # white screw cap
        c.fill_rect(bx, 15, bx + 2, 19, ch[3])     # dark amber UV-shield glass
        c.vline(bx, 15, 19, ch[5])                 # warm glass highlight
        c.fill_rect(bx, 16, bx + 1, 18, wh[6])     # neat white dosage label
    # Right Bay (x=25..40): Clinical white & pastel-capped bulk tablet bottles
    tablet_caps = [(25, bl[4]), (29, pk[4]), (33, tl[4]), (37, og[4])]
    for bx, cap_c in tablet_caps:
        c.hline(bx, bx + 2, 14, cap_c)
        c.fill_rect(bx, 15, bx + 2, 19, wh[6])
        c.vline(bx + 2, 15, 19, cw[4])
        c.set(bx + 1, 17, cap_c)

    # ================= TIER 2 (y=22..26): Color-Indexed Pill Drawers & Round Ointment Jars =================
    # Left Bay (x=6..22): 3x2 Pharmacist pull-out tablet drawers with color-coded index strips
    drawer_cols = [bl[4], tl[4], pk[4]]
    for idx, dx in enumerate((6, 12, 17)):
        w = 4 if idx < 2 else 5
        # Upper mini drawer (y=22..23) + lower mini drawer (y=24..26)
        c.fill_rect(dx, 22, dx + w - 1, 23, wh[6])
        c.hline(dx, dx + w - 1, 22, drawer_cols[idx])
        c.fill_rect(dx, 25, dx + w - 1, 26, wh[6])
        c.hline(dx, dx + w - 1, 24, yw[4] if idx == 1 else drawer_cols[idx])

    # Right Bay (x=25..40): Iconic Japanese Round Ointment Tubs (軟膏ツボ — pastel screw lids!)
    ointment_jars = [
        (25, 22, bl[4]), (29, 22, pk[4]), (33, 22, tl[4]), (37, 22, og[4]),
        (25, 24, bl[5]), (29, 24, pk[5]), (33, 24, yw[4]), (37, 24, gr[4]),
    ]
    for jx, jy, lid_c in ointment_jars:
        c.hline(jx, jx + 2, jy, lid_c)             # pastel screw cap
        c.hline(jx, jx + 2, jy + 1, wh[6])         # white polypropylene jar

    # ================= TIER 3 (y=29..33): Numbered Kampo Herbal Boxes & Blister Packs =================
    # Left Bay (x=6..22): Tsumura-style numbered Kampo extract boxes (ivory box + color number band!)
    kampo_bands = [(6, tl[4]), (10, og[4]), (14, bl[4]), (18, pk[4])]
    for kx, kcol in kampo_bands:
        c.fill_rect(kx, 29, kx + 2, 33, cr[6])
        c.hline(kx, kx + 2, 29, kcol)              # Tsumura-style top color number bar!
        c.set(kx + 1, 31, ku[2])

    # Right Bay (x=25..40): Neatly stacked ethical blister-pack medicine cartons
    blister_boxes = [(25, bl[5], bl[3]), (30, wh[6], rd[4]), (35, wh[6], gr[4])]
    for bx, body_c, band_c in blister_boxes:
        c.fill_rect(bx, 29, bx + 4, 33, body_c)
        c.hline(bx, bx + 4, 30, band_c)
        c.vline(bx + 4, 29, 33, cw[3])

    # ================= TIER 4 (y=36..41): Iconic White Prescription Paper Bags (薬袋 Yakutai)! =================
    # Left Bay (x=6..22): Upright organizer slots holding crisp white paper prescription bags!
    # Bag Slot 1 (x=6..11): Blue-header "内服薬" (Internal Medicine) paper envelopes
    c.fill_rect(6, 36, 11, 41, wh[6])
    c.vline(11, 36, 41, cw[4])
    c.hline(7, 10, 37, bl[4])                      # classic blue "お薬" header print!
    c.hline(7, 9, 39, cw[3])                       # patient name lines
    # Bag Slot 2 (x=13..18): Red-header "外用薬 / 頓服" (External / As-needed) paper envelopes
    c.fill_rect(13, 36, 18, 41, wh[6])
    c.vline(18, 36, 41, cw[4])
    c.hline(14, 17, 37, rd[4])                     # classic red warning/external print!
    c.hline(14, 16, 39, cw[3])
    # Slot 3 (x=19..22): Pastel Medication Notebooks (お薬手帳)
    c.fill_rect(19, 37, 20, 41, pk[4])
    c.fill_rect(21, 37, 22, 41, yw[5])

    # Right Bay (x=25..40): Prepared Patient Prescription Trays with Bagged Medicine Packs
    # Tray 1 (x=25..32) & Tray 2 (x=33..40)
    for tx, tcol, hdr_c in ((25, tl[5], bl[4]), (33, bl[5], rd[4])):
        c.fill_rect(tx, 39, tx + 6, 41, tcol)      # pastel dispensing tray
        c.fill_rect(tx + 1, 36, tx + 5, 39, wh[6]) # upright white prescription paper bag inside tray!
        c.hline(tx + 2, tx + 4, 37, hdr_c)         # blue or red "薬" stamp on paper bag

    # Clean hospital-white base plinth & feet (y=42..44)
    c.fill_rect(4, 42, 42, 43, cw[3])
    c.hline(4, 42, 42, wh[5])
    c.fill_rect(5, 44, 8, 44, cw[2])
    c.fill_rect(38, 44, 41, 44, cw[2])
    c.ground_shadow(9, 44, 37, 44, asph[1])

    c.save("jp-j14-pharmacy-bag-rk")


# ==============================================================================
# QA 4x Preview Sheet Builder
# ==============================================================================
ITEMS = [
    ("jp-j14-drugstore-shelf", 4, 3, "A"),
    ("jp-j14-drugstore-basket", 3, 2, "B"),
    ("jp-j14-100yen-shop-rk", 4, 3, "A"),
    ("jp-j14-super-produce-b", 4, 2, "B"),
    ("jp-j14-super-bento-dsc", 4, 2, "B"),
    ("jp-j14-super-register", 4, 2, "B"),
    ("jp-j14-super-cart-row", 3, 2, "B"),
    ("jp-j14-clinic-recept", 4, 2, "B"),
    ("jp-j14-dental-wait-sf", 3, 2, "B"),
    ("jp-j14-pharmacy-bag-rk", 3, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J14 Konbini, Vending & Infra - Batch j14_b07 Drugstore, 100-Yen, Super & Clinic (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (280 - up.height) // 2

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
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j14-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_drugstore_shelf()
    gen_drugstore_basket()
    gen_100yen_shop_rk()
    gen_super_produce_b()
    gen_super_bento_dsc()
    gen_super_register()
    gen_super_cart_row()
    gen_clinic_recept()
    gen_dental_wait_sf()
    gen_pharmacy_bag_rk()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
