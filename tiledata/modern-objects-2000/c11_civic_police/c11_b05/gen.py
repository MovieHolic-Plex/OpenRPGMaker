#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Batch c11_b05 — 은행 창구·ATM·대형 금고실 10종 (fable-city.json 100% locked).

Strict Form-Class A/B/C 3/4 orthographic perspective:
- Zero isometric side walls, zero 1-point perspective trapezoids.
- Colored material outlines from dark ramp indices (zero #000000).
- Binary alpha only (0 or 255).
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent
PIECES_DIR = OUT_DIR / "pieces"
PREVIEW_PATH = OUT_DIR / "preview_4x.png"


def load_palette():
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal = {}
    allowed = set()
    for ramp_name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            h = h.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black found in {ramp_name}"
            cols.append(rgb)
            allowed.add(rgb)
        pal[ramp_name] = cols
    return pal, allowed


PAL, ALLOWED = load_palette()


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col):
        if 0 <= x < self.w and 0 <= y < self.h and col is not None:
            self.px[x, y] = col

    def get(self, x: int, y: int):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col):
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col):
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col):
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ground_shadow(self, x0: int, x1: int, y0: int, y1: int):
        sh_dark = PAL["asphalt"][0]
        sh_soft = PAL["pavement"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y == y1):
                    continue
                col = sh_dark if y == y0 else sh_soft
                if self.get(x, y)[3] == 0:
                    self.set(x, y, col)


def c(ramp: str, idx: int):
    return PAL[ramp][idx]


# ---------------------------------------------------------------------------
# 1. mo2k-c11-bank-teller-cnt (4x3 = 64x48, Class B)
# Refined marble-and-walnut bank teller counter with tall clear security glass
# screen, speak-through vents, and cash trays
# ---------------------------------------------------------------------------
def gen_bank_teller_cnt() -> Image.Image:
    cv = Canvas(64, 48)
    cv.ground_shadow(2, 62, 45, 47)

    # --- Slim Security Glass Screen Upper Assembly (y=2..21, Class B thin header) ---
    # Top slim brushed-steel & walnut header bar (2px bezel, not bulky roof)
    cv.hline(3, 60, 2, c("steel", 1))
    cv.hline(3, 60, 3, c("steel", 5))
    cv.hline(4, 30, 3, c("steel", 6))
    cv.hline(3, 60, 4, c("navy", 1))

    # Outer & center slim mullions (strictly vertical)
    for mx in (2, 3, 31, 32, 60, 61):
        cv.vline(mx, 3, 21, c("steel", 1) if mx in (2, 61) else c("steel", 4))
    cv.vline(3, 4, 21, c("steel", 5))
    cv.vline(31, 4, 21, c("steel", 5))
    cv.vline(32, 4, 21, c("steel", 2))
    cv.vline(60, 4, 21, c("steel", 3))

    # Two clear bullet-resistant security glass bays: x=4..30 and x=33..59, y=5..20
    bays = [(4, 30, 1), (33, 59, 2)]
    for bx0, bx1, bay_num in bays:
        # Base translucent-feel glass tones with subtle top-to-bottom shift
        for y in range(5, 21):
            tone = c("glass", 5) if y < 10 else (c("glass", 4) if y < 16 else c("glass", 3))
            cv.hline(bx0, bx1, y, tone)

        # Interior edge bevel highlight on glass
        cv.hline(bx0, bx1, 5, c("coolwhite", 4))
        cv.vline(bx0, 5, 20, c("glass", 6))
        cv.vline(bx1, 5, 20, c("glass", 2))

        # Subtle silhouette of teller monitor back & desk lamp seen behind security glass
        mx0 = bx0 + 18
        cv.rect(mx0, 13, mx0 + 6, 18, c("glass", 2))
        cv.hline(mx0, mx0 + 6, 13, c("steel", 3))
        cv.vline(mx0 + 3, 18, 20, c("glass", 1))

        # Diagonal specular glass glints placed cleanly away from center speak-through grille
        for d in range(5):
            cv.set(bx0 + 2 + d, 11 + d, c("glass", 6))
            cv.set(bx0 + 3 + d, 11 + d, c("white", 6))
            cv.set(bx1 - 7 + d, 6 + d, c("glass", 6))
        for d in range(3):
            cv.set(bx1 - 5 + d, 6 + d, c("white", 6))

        # Navy & gold teller window number badge at top-left of bay
        cv.rect(bx0 + 2, 6, bx0 + 8, 9, c("navy", 1))
        cv.box_outline(bx0 + 2, 6, bx0 + 8, 9, c("navy", 3))
        if bay_num == 1:
            cv.vline(bx0 + 5, 7, 8, c("yellow", 5))
            cv.set(bx0 + 4, 7, c("yellow", 4))
        else:
            cv.hline(bx0 + 4, bx0 + 6, 7, c("yellow", 5))
            cv.hline(bx0 + 4, bx0 + 6, 8, c("yellow", 4))

        # Circular stainless speak-through vent grille centered at (cx, cy=11)
        cx = (bx0 + bx1) // 2
        cy = 11
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                dist2 = dx * dx + dy * dy
                if dist2 <= 10:
                    if dist2 >= 6:
                        ring_col = c("steel", 6) if (dx + dy) <= 0 else c("steel", 3)
                        cv.set(cx + dx, cy + dy, ring_col)
                    else:
                        hole = ((dx + dy) % 2 == 0)
                        cv.set(cx + dx, cy + dy, c("glass", 1) if hole else c("steel", 5))

        # Arched pass-through cutout opening at bottom of glass (y=17..20)
        px0, px1 = cx - 5, cx + 5
        cv.hline(px0 + 1, px1 - 1, 17, c("steel", 5))
        cv.vline(px0, 18, 20, c("steel", 4))
        cv.vline(px1, 18, 20, c("steel", 2))
        cv.rect(px0 + 1, 18, px1 - 1, 20, c("glass", 1))
        cv.hline(px0 + 1, px1 - 1, 18, c("glass", 0))

    # --- Deep 3/4 Marble Counter Top Deck (y=21..27, 7px deep!) ---
    # Strictly vertical left/right outer edges x=1..62
    cv.vline(1, 21, 45, c("darkwood", 1))
    cv.vline(62, 21, 45, c("darkwood", 0))

    # Marble slab top fill
    cv.hline(2, 61, 21, c("white", 3))
    for y in range(22, 27):
        base = c("cream", 6) if y <= 23 else (c("white", 5) if y <= 25 else c("cream", 5))
        cv.hline(2, 61, y, base)

    # Subtle realistic marble veining across top deck
    veins = [
        (6, 22), (7, 23), (8, 23), (9, 24),
        (25, 23), (26, 24), (27, 25),
        (35, 23), (36, 24), (37, 25),
        (55, 23), (56, 24), (57, 25),
    ]
    for vx, vy in veins:
        cv.set(vx, vy, c("white", 3))
        cv.set(vx + 1, vy, c("cream", 4))

    # Glass bottom sill resting along y=21 on the marble deck
    cv.hline(2, 61, 21, c("steel", 3))

    # Recessed brushed-stainless cash trays under each pass-through + banknotes/PIN pad
    for bx0, bx1, bay_num in bays:
        cx = (bx0 + bx1) // 2
        tx0, tx1 = cx - 4, cx + 4
        cv.rect(tx0, 22, tx1, 25, c("steel", 3))
        cv.hline(tx0, tx1, 22, c("steel", 2))
        cv.hline(tx0 + 1, tx1 - 1, 25, c("steel", 5))
        cv.rect(tx0 + 1, 23, tx1 - 1, 24, c("steel", 4))
        # Crisp green bills / deposit slip inside tray
        if bay_num == 1:
            cv.rect(tx0 + 2, 23, tx0 + 5, 24, c("green", 4))
            cv.set(tx0 + 3, 23, c("white", 6))
        else:
            cv.rect(tx0 + 2, 23, tx0 + 6, 24, c("white", 6))
            cv.set(tx0 + 4, 23, c("blue", 3))

        # Sleek angled customer PIN pad right of tray
        cv.rect(tx1 + 3, 22, tx1 + 6, 24, c("steel", 2))
        cv.set(tx1 + 4, 22, c("glass", 5))
        cv.set(tx1 + 5, 23, c("green", 4))
        # Tiny brass pen stand on left of tray
        cv.set(tx0 - 4, 24, c("yellow", 4))
        cv.set(tx0 - 4, 23, c("navy", 2))

    # Crisp 1px front marble lip highlight (y=27) + 2px under-counter eave shadow (y=28..29)
    cv.hline(2, 61, 27, c("white", 6))
    cv.set(2, 27, c("cream", 5))
    cv.set(61, 27, c("white", 3))
    cv.hline(2, 61, 28, c("darkwood", 0))
    cv.hline(2, 61, 29, c("darkwood", 2))

    # --- Rich Walnut & Brass Front Elevation (y=30..45) ---
    cv.rect(2, 30, 61, 42, c("wood", 3))
    # Top brass trim molding below counter eave
    cv.hline(2, 61, 30, c("yellow", 3))
    cv.hline(3, 30, 30, c("yellow", 4))
    cv.hline(2, 61, 31, c("darkwood", 2))

    # Left highlight & right shadow pilaster shading
    cv.vline(2, 31, 42, c("wood", 5))
    cv.vline(3, 31, 42, c("wood", 4))
    cv.vline(60, 31, 42, c("darkwood", 3))
    cv.vline(61, 31, 42, c("darkwood", 1))
    # Center pilaster divider
    cv.vline(31, 31, 42, c("wood", 4))
    cv.vline(32, 31, 42, c("darkwood", 2))

    # 4 Architectural coffered walnut panels
    panel_xs = [(5, 16), (18, 29), (34, 45), (47, 58)]
    for px0, px1 in panel_xs:
        cv.box_outline(px0, 33, px1, 40, c("darkwood", 1))
        cv.hline(px0 + 1, px1 - 1, 40, c("wood", 5))
        cv.vline(px1, 34, 40, c("wood", 4))
        cv.rect(px0 + 1, 34, px1 - 1, 39, c("wood", 2))
        # Subtle warm wood grain & brass center medallion line
        cv.hline(px0 + 2, px1 - 2, 35, c("wood", 3))
        cv.hline(px0 + 3, px1 - 3, 37, c("wood", 4))
        mcx = (px0 + px1) // 2
        cv.hline(mcx - 1, mcx + 1, 36, c("yellow", 4))

    # Lower brass accent rail & dark granite kickplate plinth (y=42..45)
    cv.hline(2, 61, 42, c("yellow", 2))
    cv.hline(3, 30, 42, c("yellow", 3))
    cv.hline(2, 61, 43, c("kuro", 2))
    cv.hline(2, 61, 44, c("kuro", 1))
    cv.hline(1, 62, 45, c("kuro", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c11-atm-machine-single (2x3 = 32x48, Class A)
# Classic royal-blue and silver bank ATM kiosk with glowing cyan touch screen,
# metal keypad, card slot, and cash dispenser
# ---------------------------------------------------------------------------
def gen_atm_machine_single() -> Image.Image:
    cv = Canvas(32, 48)
    cv.ground_shadow(3, 29, 45, 47)

    # Outer cabinet x=3..28 (strictly vertical Class A silhouette!)
    cv.vline(3, 2, 45, c("navy", 0))
    cv.vline(28, 2, 45, c("navy", 0))
    cv.hline(4, 27, 2, c("navy", 1))

    # --- Top Deck (y=3..8, 6px deep flat rectangular top!) ---
    for y in range(3, 8):
        col = c("blue", 4) if y <= 4 else c("blue", 3)
        cv.hline(4, 27, y, col)
    # Brushed-silver recessed top maintenance hatch
    cv.rect(7, 4, 24, 6, c("steel", 4))
    cv.hline(7, 24, 4, c("steel", 5))
    cv.vline(7, 4, 6, c("steel", 5))
    # Top-left highlight + crisp 1px front lip (y=8) + 1px eave shadow (y=9)
    cv.hline(4, 27, 3, c("blue", 5))
    cv.vline(4, 3, 8, c("blue", 5))
    cv.vline(27, 3, 8, c("blue", 2))
    cv.hline(4, 27, 8, c("blue", 5))
    cv.set(27, 8, c("blue", 3))
    cv.hline(4, 27, 9, c("navy", 0))

    # --- Illuminated Royal-Blue ATM Header Sign (y=10..15) ---
    cv.rect(4, 10, 27, 15, c("blue", 2))
    cv.vline(4, 10, 15, c("blue", 4))
    cv.vline(27, 10, 15, c("navy", 1))
    cv.rect(6, 11, 25, 14, c("navy", 1))
    # Glowing cyan/white "ATM" pixel letters (y=11..14)
    # 'A' at x=9..11
    cv.vline(9, 12, 14, c("white", 6))
    cv.vline(11, 12, 14, c("white", 6))
    cv.set(10, 11, c("white", 6))
    cv.set(10, 13, c("glass", 6))
    # 'T' at x=14..16
    cv.hline(14, 16, 11, c("white", 6))
    cv.vline(15, 12, 14, c("white", 6))
    # 'M' at x=19..23
    cv.vline(19, 11, 14, c("white", 6))
    cv.vline(23, 11, 14, c("white", 6))
    cv.set(20, 12, c("glass", 6))
    cv.set(21, 13, c("white", 6))
    cv.set(22, 12, c("glass", 6))
    # Tiny glowing teal accent dot left of ATM
    cv.rect(7, 12, 7, 13, c("teal", 5))

    # Security overhead trim & pinhole camera (y=16)
    cv.hline(4, 27, 16, c("steel", 2))
    cv.set(15, 16, c("kuro", 0))
    cv.set(16, 16, c("glass", 5))

    # --- Recessed Silver Console Alcove (y=17..31) ---
    # Royal-blue side cheeks framing the silver console
    for y in range(17, 44):
        cv.set(4, y, c("blue", 4))
        cv.set(5, y, c("blue", 3))
        cv.set(26, y, c("blue", 2))
        cv.set(27, y, c("navy", 1))

    cv.rect(6, 17, 25, 26, c("steel", 3))
    cv.hline(6, 25, 17, c("steel", 1))

    # Glowing Cyan Touchscreen (x=7..18, y=18..25)
    cv.box_outline(7, 18, 18, 25, c("kuro", 1))
    cv.rect(8, 19, 17, 24, c("glass", 4))
    cv.hline(8, 17, 19, c("blue", 3))
    # Screen UI buttons & highlight
    cv.set(9, 21, c("white", 6))
    cv.set(10, 21, c("glass", 6))
    cv.set(9, 23, c("white", 6))
    cv.set(10, 23, c("glass", 6))
    cv.set(15, 21, c("yellow", 5))
    cv.set(16, 21, c("yellow", 4))
    cv.set(15, 23, c("teal", 5))
    cv.set(16, 23, c("teal", 5))
    cv.set(12, 20, c("glass", 6))
    cv.set(13, 21, c("white", 6))

    # Right Interface Module (x=20..24, y=18..25): Receipt slot + Glowing green card slot
    # Receipt printer slot with white receipt edge
    cv.hline(20, 24, 19, c("kuro", 0))
    cv.hline(21, 23, 20, c("white", 6))
    # Glowing green smart-card reader bezel
    cv.rect(20, 22, 24, 24, c("green", 3))
    cv.hline(21, 23, 23, c("kuro", 0))
    cv.set(20, 22, c("green", 5))
    cv.set(24, 22, c("green", 5))
    # NFC tap pad
    cv.rect(21, 25, 23, 25, c("blue", 4))

    # --- 3/4 Metal Keypad Shelf (y=27..31, 4px deck + 1px front lip) ---
    cv.hline(6, 25, 27, c("steel", 4))
    cv.rect(6, 28, 25, 30, c("steel", 5))
    # Metallic 3x3 PIN pad grid (x=9..15, y=28..30)
    for ky in (28, 29, 30):
        for kx in (9, 11, 13):
            cv.set(kx, ky, c("steel", 2))
    # Red/Yellow/Green function keys at x=16
    cv.set(16, 28, c("red", 4))
    cv.set(16, 29, c("yellow", 4))
    cv.set(16, 30, c("green", 4))
    # Palm rest & front edge highlight (y=31) + under-shelf shadow (y=32)
    cv.hline(6, 25, 31, c("steel", 6))
    cv.hline(6, 25, 32, c("steel", 1))

    # --- Lower Reinforced Safe & Cash Dispenser (y=33..45) ---
    cv.rect(6, 33, 25, 43, c("steel", 4))
    cv.vline(6, 33, 43, c("steel", 5))
    cv.vline(25, 33, 43, c("steel", 2))

    # Cash dispenser shutter (x=8..23, y=34..37)
    cv.box_outline(8, 34, 23, 37, c("steel", 1))
    cv.rect(9, 35, 22, 36, c("kuro", 1))
    cv.hline(10, 21, 35, c("kuro", 0))
    # Subtle green banknote stack hint & status LED inside dispenser
    cv.hline(12, 18, 36, c("green", 4))
    cv.set(10, 34, c("teal", 5))

    # Deposit envelope / check slot & vault lock cylinder below (y=39..42)
    cv.hline(9, 19, 39, c("steel", 2))
    cv.hline(9, 19, 40, c("steel", 5))
    cv.set(22, 40, c("steel", 1))
    cv.set(22, 41, c("steel", 5))

    # Dark steel plinth base (y=44..45)
    cv.hline(4, 27, 44, c("kuro", 2))
    cv.hline(3, 28, 45, c("kuro", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c11-atm-booth-twin (3x3 = 48x48, Class A)
# Illuminated dual-bay bank ATM wall alcove framed with privacy dividers
# and glowing 'ATM' header bar
# ---------------------------------------------------------------------------
def gen_atm_booth_twin() -> Image.Image:
    cv = Canvas(48, 48)
    cv.ground_shadow(2, 46, 45, 47)

    # Outer alcove shell x=1..46, strictly vertical Class A walls
    cv.vline(1, 2, 45, c("navy", 0))
    cv.vline(46, 2, 45, c("navy", 0))
    cv.hline(2, 45, 1, c("steel", 2))

    # --- Top Deck (y=2..7, 6px deep brushed aluminum roof deck!) ---
    for y in range(2, 7):
        col = c("coolwhite", 4) if y <= 3 else c("steel", 5)
        cv.hline(2, 45, y, col)
    # Architectural panel seams & roof vent strip on top deck
    cv.vline(15, 2, 6, c("steel", 4))
    cv.vline(32, 2, 6, c("steel", 4))
    cv.hline(6, 41, 4, c("steel", 4))
    cv.hline(2, 45, 2, c("coolwhite", 5))
    cv.vline(2, 2, 7, c("coolwhite", 5))
    cv.vline(45, 2, 7, c("steel", 3))
    # Crisp 1px front roof lip (y=7) + 1px deep eave shadow (y=8)
    cv.hline(2, 45, 7, c("white", 6))
    cv.set(45, 7, c("steel", 4))
    cv.hline(2, 45, 8, c("navy", 0))

    # --- Glowing 'ATM' Lightbox Header Fascia (y=9..15) ---
    cv.rect(2, 9, 45, 15, c("navy", 1))
    cv.box_outline(3, 9, 44, 15, c("blue", 3))
    cv.hline(4, 43, 10, c("blue", 2))
    cv.hline(4, 43, 14, c("teal", 4))

    # Golden bank crest emblem at left of header (x=6..10, y=11..13)
    cv.rect(6, 11, 10, 13, c("yellow", 4))
    cv.set(6, 11, c("yellow", 5))
    cv.set(8, 12, c("navy", 1))

    # Crisp glowing white "ATM" centered at x=16..28, y=10..13
    # A (16..18)
    cv.vline(16, 11, 13, c("white", 6))
    cv.vline(18, 11, 13, c("white", 6))
    cv.set(17, 10, c("white", 6))
    cv.set(17, 12, c("white", 6))
    # T (20..22)
    cv.hline(20, 22, 10, c("white", 6))
    cv.vline(21, 11, 13, c("white", 6))
    # M (24..28)
    cv.vline(24, 10, 13, c("white", 6))
    cv.vline(28, 10, 13, c("white", 6))
    cv.set(25, 11, c("white", 6))
    cv.set(26, 12, c("white", 6))
    cv.set(27, 11, c("white", 6))

    # "24" pill badge on right of header (x=34..41, y=11..13)
    cv.rect(34, 11, 41, 13, c("teal", 3))
    cv.set(35, 11, c("white", 6))
    cv.set(36, 12, c("white", 6))
    cv.set(35, 13, c("white", 6))
    cv.set(39, 11, c("white", 6))
    cv.set(39, 12, c("white", 6))
    cv.set(40, 12, c("white", 6))
    cv.set(40, 13, c("white", 6))

    # --- Privacy Partition Fins (Left x=2..3, Center x=23..24, Right x=44..45) ---
    for px0, px1 in [(2, 3), (23, 24), (44, 45)]:
        cv.vline(px0, 16, 44, c("steel", 5))
        cv.vline(px1, 16, 44, c("navy", 2))
        # Frosted cyan glass upper privacy strip on divider edge
        cv.vline(px0, 18, 28, c("glass", 5))
        cv.vline(px1, 18, 28, c("glass", 3))

    # --- Twin Recessed ATM Bays: Bay 1 (x=4..22), Bay 2 (x=25..43) ---
    for bx0, bx1 in [(4, 22), (25, 43)]:
        # Warm LED downlight bar under header
        cv.hline(bx0, bx1, 16, c("navy", 0))
        cv.hline(bx0 + 3, bx1 - 3, 16, c("yellow", 5))
        cv.hline(bx0, bx1, 17, c("steel", 3))

        # Recessed bay side trim
        cv.vline(bx0, 17, 43, c("blue", 3))
        cv.vline(bx1, 17, 43, c("navy", 1))

        # Silver machine console upper panel (y=18..26)
        cv.rect(bx0 + 1, 18, bx1 - 1, 26, c("steel", 4))

        # Glowing cyan touchscreen (x=bx0+2..bx0+11, y=19..25)
        sx0, sx1 = bx0 + 2, bx0 + 11
        cv.box_outline(sx0, 19, sx1, 25, c("kuro", 1))
        cv.rect(sx0 + 1, 20, sx1 - 1, 24, c("glass", 4))
        cv.hline(sx0 + 1, sx1 - 1, 20, c("blue", 4))
        cv.set(sx0 + 2, 22, c("white", 6))
        cv.set(sx0 + 3, 22, c("glass", 6))
        cv.set(sx0 + 2, 23, c("teal", 5))
        cv.set(sx1 - 2, 22, c("yellow", 5))
        cv.set(sx1 - 2, 23, c("white", 6))

        # Card slot & receipt slot on right of screen (x=bx0+13..bx1-2)
        rx0, rx1 = bx0 + 13, bx1 - 2
        cv.hline(rx0, rx1, 20, c("kuro", 0))
        cv.hline(rx0 + 1, rx1 - 1, 21, c("white", 6))
        cv.rect(rx0, 23, rx1, 25, c("green", 3))
        cv.hline(rx0 + 1, rx1 - 1, 24, c("kuro", 0))
        cv.set(rx0, 23, c("green", 5))

        # 3/4 Keypad Shelf (y=27..30)
        cv.hline(bx0 + 1, bx1 - 1, 27, c("steel", 5))
        cv.rect(bx0 + 1, 28, bx1 - 1, 29, c("steel", 5))
        for kx in (bx0 + 4, bx0 + 6, bx0 + 8):
            cv.set(kx, 28, c("steel", 2))
            cv.set(kx, 29, c("steel", 2))
        cv.set(bx0 + 10, 28, c("red", 4))
        cv.set(bx0 + 10, 29, c("green", 4))
        cv.hline(bx0 + 1, bx1 - 1, 30, c("steel", 6))
        cv.hline(bx0 + 1, bx1 - 1, 31, c("steel", 1))

        # Lower Vault Front & Cash Dispenser (y=32..43)
        cv.rect(bx0 + 1, 32, bx1 - 1, 43, c("steel", 3))
        cv.vline(bx0 + 1, 32, 43, c("steel", 5))
        # Cash slot
        cv.box_outline(bx0 + 3, 33, bx1 - 3, 36, c("steel", 1))
        cv.rect(bx0 + 4, 34, bx1 - 4, 35, c("kuro", 0))
        cv.hline(bx0 + 6, bx1 - 6, 35, c("green", 4))
        # Lower receipt waste slot & brushed sheen
        cv.rect(bx0 + 4, 39, bx0 + 9, 41, c("steel", 2))
        cv.hline(bx0 + 5, bx0 + 8, 40, c("kuro", 1))
        cv.vline(bx1 - 4, 38, 42, c("steel", 4))

    # Continuous dark steel plinth base (y=44..45)
    cv.hline(2, 45, 44, c("kuro", 2))
    cv.hline(1, 46, 45, c("kuro", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c11-bank-vault-door (3x3 = 48x48, Class A)
# Massive brushed-steel bank vault circular door framed in reinforced steel
# with gleaming brass spoked lock wheel & bolts
# ---------------------------------------------------------------------------
def gen_bank_vault_door() -> Image.Image:
    cv = Canvas(48, 48)
    cv.ground_shadow(2, 46, 45, 47)

    # Massive reinforced steel vault portal frame x=2..45 (strictly vertical Class A!)
    cv.vline(2, 2, 45, c("kuro", 0))
    cv.vline(45, 2, 45, c("kuro", 0))
    cv.hline(3, 44, 2, c("steel", 2))

    # --- Top Deck of Armored Vault Portal (y=3..8, 6px deep!) ---
    for y in range(3, 8):
        col = c("steel", 5) if y <= 4 else c("steel", 4)
        cv.hline(3, 44, y, col)
    # Rivets & plate joints on top deck
    for rx in (6, 14, 24, 33, 41):
        cv.set(rx, 5, c("steel", 2))
        cv.set(rx, 4, c("steel", 6))
    cv.hline(3, 44, 3, c("steel", 6))
    cv.vline(3, 3, 8, c("steel", 6))
    cv.vline(44, 3, 8, c("steel", 2))
    # 1px crisp front edge (y=8) + 2px deep eave shadow (y=9..10)
    cv.hline(3, 44, 8, c("steel", 6))
    cv.set(44, 8, c("steel", 3))
    cv.hline(3, 44, 9, c("kuro", 0))
    cv.hline(3, 44, 10, c("steel", 1))

    # --- Reinforced Steel Portal Wall (y=11..43) ---
    cv.rect(3, 11, 44, 43, c("steel", 2))
    cv.vline(3, 11, 43, c("steel", 4))
    cv.vline(4, 11, 43, c("steel", 3))
    cv.vline(44, 11, 43, c("steel", 1))

    # Corner structural bolts on portal frame
    for bx, by in [(5, 12), (5, 27), (5, 41), (37, 12), (37, 41)]:
        cv.set(bx, by, c("steel", 5))
        cv.set(bx + 1, by, c("steel", 1))

    # --- Circular Vault Door Assembly centered at (cx=21, cy=27, R_outer=14.6) ---
    cx, cy = 21, 27
    for y in range(11, 43):
        for x in range(5, 39):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if 14.1 <= d <= 15.1:
                # Crisp 1px recessed circular doorway shadow gap
                cv.set(x, y, c("kuro", 0))
            elif 11.8 <= d < 14.1:
                # Thick machined steel outer bezel ring (lit top-left, shaded bottom-right)
                if dx + dy < -6:
                    col = c("steel", 6)
                elif dx + dy < 3:
                    col = c("steel", 5)
                elif dx + dy < 10:
                    col = c("steel", 3)
                else:
                    col = c("steel", 1)
                cv.set(x, y, col)
            elif 10.7 <= d < 11.8:
                # Inner step groove
                cv.set(x, y, c("steel", 1) if (dx + dy) < 0 else c("steel", 4))
            elif d < 10.7:
                # Brushed steel circular door face with diagonal metallic sheen
                diag = dx + dy
                if -5 <= diag <= -2:
                    col = c("steel", 6)
                elif -8 <= diag <= 3:
                    col = c("steel", 5)
                elif diag <= 8:
                    col = c("steel", 4)
                else:
                    col = c("steel", 3)
                cv.set(x, y, col)

    # 8 Heavy Chrome Radial Locking Bolts bridging door rim into portal jamb!
    bolt_angles = [0, 45, 90, 135, 180, 225, 270, 315]
    for deg in bolt_angles:
        rad = math.radians(deg)
        for r in (12, 13, 14, 15):
            bx = int(round(cx + r * math.cos(rad)))
            by = int(round(cy + r * math.sin(rad)))
            cv.set(bx, by, c("steel", 6))
            if deg in (0, 180):
                cv.set(bx, by - 1, c("steel", 5))
                cv.set(bx, by + 1, c("steel", 2))
            elif deg in (90, 270):
                cv.set(bx - 1, by, c("steel", 5))
                cv.set(bx + 1, by, c("steel", 2))

    # Horizontal armored bolt-carrier yoke bar across circular door face
    cv.rect(cx - 10, cy - 2, cx + 10, cy + 2, c("steel", 2))
    cv.hline(cx - 10, cx + 10, cy - 2, c("steel", 5))
    cv.hline(cx - 10, cx + 10, cy + 2, c("kuro", 1))

    # Twin Brass Time-Lock Combination Dials above yoke (cx-5 and cx+5, cy-6)
    for dcx in (cx - 5, cx + 5):
        cv.rect(dcx - 1, cy - 7, dcx + 1, cy - 5, c("yellow", 3))
        cv.set(dcx - 1, cy - 7, c("yellow", 5))
        cv.set(dcx, cy - 6, c("white", 6))

    # Gleaming Brass Spoked Helm Lock Wheel centered at (cx=21, cy=27, r=6)
    # Drop shadow first (offset +1, +1)
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d = math.hypot(dx, dy)
            if 4.3 <= d <= 5.8:
                cv.set(cx + dx + 1, cy + dy + 1, c("kuro", 1))
    # Brass spokes (vertical, horizontal, diagonals)
    for i in range(-5, 6):
        cv.set(cx + i, cy, c("yellow", 4))
        cv.set(cx, cy + i, c("yellow", 4))
    for i in range(-4, 5):
        cv.set(cx + i, cy + i, c("yellow", 5))
        cv.set(cx + i, cy - i, c("yellow", 3))
    # Brass wheel outer rim
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d = math.hypot(dx, dy)
            if 4.4 <= d <= 5.7:
                col = c("yellow", 5) if (dx + dy) <= -1 else (c("yellow", 4) if (dx + dy) <= 4 else c("orange", 2))
                cv.set(cx + dx, cy + dy, col)
    # Central gleaming brass hub cap
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, c("yellow", 4))
    cv.set(cx - 1, cy - 1, c("white", 6))
    cv.set(cx, cy, c("yellow", 5))

    # Massive Right-Side Cylindrical Crane Hinges (x=38..43, upper y=13..22 & lower y=30..39)
    for hy0, hy1 in [(13, 22), (30, 39)]:
        # Hinge strap connecting to circular door
        cv.rect(33, hy0 + 3, 38, hy0 + 6, c("steel", 3))
        cv.hline(33, 38, hy0 + 3, c("steel", 5))
        cv.hline(33, 38, hy0 + 6, c("kuro", 1))
        # Vertical cylindrical hinge barrel (x=39..43)
        for y in range(hy0, hy1 + 1):
            cv.set(39, y, c("steel", 2))
            cv.set(40, y, c("steel", 6))
            cv.set(41, y, c("steel", 5))
            cv.set(42, y, c("steel", 3))
            cv.set(43, y, c("steel", 1))
        # Brass bearing collars at top/bottom/middle of hinge barrel
        for by in (hy0, hy0 + 4, hy1):
            cv.hline(39, 43, by, c("yellow", 4))
            cv.set(40, by, c("yellow", 5))
            cv.set(43, by, c("yellow", 2))

    # Heavy Armored Steel Threshold Sill at Base (y=43..45)
    cv.hline(3, 44, 43, c("steel", 5))
    cv.hline(10, 32, 43, c("steel", 6))
    cv.hline(3, 44, 44, c("steel", 2))
    cv.hline(2, 45, 45, c("kuro", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c11-deposit-box-wall (3x3 = 48x48, Class A)
# Grid of gleaming brushed-steel bank safe-deposit boxes with dual keyholes
# and one pulled-out metal strongbox
# ---------------------------------------------------------------------------
def gen_deposit_box_wall() -> Image.Image:
    cv = Canvas(48, 48)
    cv.ground_shadow(2, 46, 45, 47)

    # Outer stainless cabinet bank x=2..45 (strictly vertical Class A!)
    cv.vline(2, 2, 45, c("kuro", 0))
    cv.vline(45, 2, 45, c("kuro", 0))
    cv.hline(3, 44, 2, c("steel", 2))

    # --- Top Deck (y=3..8, 6px deep brushed steel cabinet top!) ---
    for y in range(3, 8):
        col = c("steel", 5) if y <= 5 else c("steel", 4)
        cv.hline(3, 44, y, col)
    cv.hline(3, 44, 3, c("coolwhite", 4))
    cv.vline(3, 3, 8, c("coolwhite", 4))
    cv.vline(44, 3, 8, c("steel", 2))
    # Subtle top structural seam lines matching 4 column bays
    for sx in (13, 23, 33):
        cv.vline(sx, 3, 7, c("steel", 3))
    # 1px crisp front edge (y=8) + 1px under-lip eave shadow (y=9)
    cv.hline(3, 44, 8, c("steel", 6))
    cv.set(44, 8, c("steel", 3))
    cv.hline(3, 44, 9, c("kuro", 1))

    # Inner dark steel frame surround (y=10..43)
    cv.rect(3, 10, 44, 43, c("steel", 1))
    cv.vline(3, 10, 43, c("steel", 3))

    # Helper to draw one brushed-steel safe-deposit door
    def draw_door(x0: int, y0: int, x1: int, y1: int, large: bool = False):
        cv.rect(x0, y0, x1, y1, c("steel", 4))
        cv.hline(x0, x1, y0, c("steel", 6))
        cv.vline(x0, y0, y1, c("steel", 5))
        cv.hline(x0, x1, y1, c("steel", 2))
        cv.vline(x1, y0, y1, c("steel", 2))
        # Diagonal metallic sheen pixel
        cv.set(x0 + 2, y0 + 1, c("coolwhite", 5))
        cv.set(x0 + 3, y0 + 2, c("steel", 5))
        # Brass number plate at top-left
        cv.hline(x0 + 1, x0 + 2, y0 + 1, c("yellow", 4))
        # Dual keyholes (guard key + renter key) on right side
        ky = (y0 + y1) // 2
        cv.set(x1 - 3, ky, c("kuro", 0))
        cv.set(x1 - 1, ky, c("kuro", 0))
        if large:
            # Polished pull handle on large lower corporate doors
            cv.hline(x0 + 5, x0 + 8, ky, c("steel", 6))
            cv.hline(x0 + 5, x0 + 8, ky + 1, c("steel", 2))

    cols = [(4, 13), (14, 23), (24, 33), (34, 43)]

    # Upper 3 rows of compact deposit boxes (y=11..14, 16..19, 21..24)
    for ry0 in (11, 16, 21):
        for cx0, cx1 in cols:
            draw_door(cx0, ry0, cx1, ry0 + 3)

    # Middle row of medium deposit boxes (y=26..32, height 7px)
    # Col 2 (x=24..33) is OPEN with a pulled-out metal strongbox!
    for idx, (cx0, cx1) in enumerate(cols):
        if idx != 2:
            draw_door(cx0, 26, cx1, 32)
        else:
            # Open dark recessed vault slot
            cv.rect(cx0, 26, cx1, 32, c("kuro", 0))
            cv.hline(cx0, cx1, 26, c("kuro", 1))
            # Open stainless door swung slightly to right edge (1-2px vertical edge)
            cv.vline(cx1, 26, 32, c("steel", 6))
            cv.vline(cx1 + 1, 27, 33, c("steel", 3))

    # Bottom row of 2 wide corporate bullion deposit doors (y=34..42)
    draw_door(4, 34, 23, 42, large=True)
    draw_door(24, 34, 43, 42, large=True)

    # --- Pulled-Out 3/4 Matte-Navy/Gunmetal Strongbox in Col 2 (x=24..32, y=27..35) ---
    # Drop shadow cast onto lower locker door below the protruding strongbox
    cv.rect(24, 35, 33, 36, c("kuro", 1))
    # Strongbox 3/4 visible top lid sliding out of open cubby (y=27..30, 4px deep!)
    cv.box_outline(24, 27, 32, 34, c("kuro", 0))
    cv.rect(25, 27, 31, 29, c("navy", 3))
    cv.hline(25, 31, 27, c("navy", 4))
    # Brass top carry handle & front top bevel highlight
    cv.hline(27, 29, 28, c("yellow", 5))
    cv.hline(25, 31, 30, c("navy", 5))
    # Strongbox front face (y=31..33) with gleaming brass latch
    cv.rect(25, 31, 31, 33, c("navy", 2))
    cv.rect(27, 31, 29, 32, c("yellow", 4))
    cv.set(28, 31, c("yellow", 5))

    # Dark steel base plinth (y=44..45)
    cv.hline(3, 44, 44, c("kuro", 2))
    cv.hline(2, 45, 45, c("kuro", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c11-bank-queue-kiosk (2x3 = 32x48, Class B)
# Sleek navy-and-white bank lobby ticket dispenser kiosk printing numbered
# white slips beside a red LED counter display
# ---------------------------------------------------------------------------
def gen_bank_queue_kiosk() -> Image.Image:
    cv = Canvas(32, 48)
    cv.ground_shadow(2, 30, 45, 47)

    # --- Right Unit: Slim Pole-Mounted Red LED Queue Display (x=17..30, Class B!) ---
    # Weighted steel stanchion base (x=19..28, y=42..45)
    cv.hline(20, 27, 42, c("steel", 5))
    cv.hline(19, 28, 43, c("steel", 4))
    cv.hline(19, 28, 44, c("steel", 2))
    cv.hline(18, 29, 45, c("kuro", 0))
    # Cylindrical chrome pole (x=22..24, y=22..42)
    for y in range(22, 43):
        cv.set(22, y, c("steel", 2))
        cv.set(23, y, c("steel", 6))
        cv.set(24, y, c("steel", 3))

    # Slim LED Display Board (x=16..30, y=3..21 — Class B 2px slim top bezel!)
    cv.hline(17, 29, 3, c("steel", 5))
    cv.hline(16, 30, 4, c("navy", 2))
    cv.box_outline(16, 4, 30, 21, c("navy", 0))
    cv.rect(17, 5, 29, 20, c("kuro", 0))
    # Royal-blue header bar inside LED screen
    cv.hline(17, 29, 5, c("blue", 3))
    cv.hline(17, 29, 6, c("blue", 2))
    cv.set(18, 5, c("white", 6))
    cv.set(20, 5, c("white", 6))
    cv.set(26, 5, c("yellow", 4))
    cv.set(28, 5, c("yellow", 4))

    # Row 1 glowing red/amber queue number ("108" -> Counter "1")
    # Ticket "08" on left in glowing red/orange, arrow, bay "1" in green
    # '0' at x=18..20, y=8..12
    cv.box_outline(18, 8, 20, 12, c("red", 4))
    cv.set(18, 8, c("orange", 5))
    # '8' at x=22..24, y=8..12
    cv.box_outline(22, 8, 24, 12, c("red", 4))
    cv.set(23, 10, c("orange", 5))
    cv.set(22, 8, c("orange", 5))
    # Bay '1' at x=27..28, y=8..12 in glowing green
    cv.vline(28, 8, 12, c("green", 5))
    cv.set(27, 9, c("green", 4))

    # Divider line
    cv.hline(17, 29, 13, c("navy", 1))

    # Row 2 queue number ("09" -> Bay "2") in dimmer red/amber
    cv.box_outline(18, 15, 20, 19, c("red", 3))
    cv.box_outline(22, 15, 24, 17, c("red", 3))
    cv.vline(24, 15, 19, c("red", 4))
    # Bay '2' at x=26..28
    cv.hline(26, 28, 15, c("yellow", 4))
    cv.hline(26, 28, 17, c("yellow", 5))
    cv.hline(26, 28, 19, c("yellow", 4))
    cv.set(28, 16, c("yellow", 4))
    cv.set(26, 18, c("yellow", 4))

    # --- Left Unit: Sleek White & Navy Ticket Dispenser Kiosk (x=2..16, y=12..45) ---
    # Strictly vertical sides x=2..16
    cv.vline(2, 12, 45, c("navy", 0))
    cv.vline(16, 12, 45, c("navy", 0))
    cv.hline(3, 15, 11, c("coolwhite", 2))

    # 5px 3/4 Top Deck (y=12..16)
    for y in range(12, 16):
        col = c("coolwhite", 5) if y <= 13 else c("coolwhite", 4)
        cv.hline(3, 15, y, col)
    cv.hline(5, 13, 13, c("blue", 3))
    cv.hline(3, 15, 16, c("white", 6))
    cv.set(15, 16, c("coolwhite", 3))
    cv.hline(3, 15, 17, c("coolwhite", 1))

    # Kiosk Upper Face with Glowing Touch Display (y=18..28)
    cv.rect(3, 18, 15, 43, c("coolwhite", 4))
    cv.vline(3, 18, 43, c("white", 6))
    cv.vline(15, 18, 43, c("coolwhite", 2))
    # Royal-navy vertical accent stripe along right cheek
    cv.vline(14, 18, 43, c("blue", 2))

    # Touchscreen bezel (x=4..13, y=18..26)
    cv.box_outline(4, 18, 13, 26, c("navy", 1))
    cv.rect(5, 19, 12, 25, c("glass", 5))
    cv.hline(5, 12, 19, c("blue", 3))
    # 3 Touch service buttons (Deposit blue, FX teal, VIP gold)
    cv.hline(6, 11, 21, c("blue", 4))
    cv.hline(6, 11, 23, c("teal", 4))
    cv.hline(6, 11, 24, c("yellow", 4))
    cv.set(6, 21, c("white", 6))

    # Thermal Ticket Printer Mouth & Dispensed White Paper Slip (y=28..34)
    cv.rect(5, 28, 12, 30, c("navy", 0))
    cv.hline(5, 12, 28, c("steel", 2))
    cv.set(12, 29, c("green", 5))
    # Crisp white numbered paper slip hanging out (x=7..10, y=29..34)
    cv.rect(7, 29, 10, 34, c("white", 6))
    cv.vline(11, 30, 34, c("coolwhite", 2))
    cv.hline(7, 10, 35, c("coolwhite", 2))
    # Tiny printed number lines on ticket
    cv.hline(8, 9, 31, c("navy", 2))
    cv.set(8, 33, c("blue", 3))
    cv.set(9, 33, c("navy", 2))

    # Lower navy emblem plate & plinth (y=37..45)
    cv.rect(5, 38, 12, 41, c("navy", 2))
    cv.hline(6, 11, 39, c("blue", 4))
    cv.hline(3, 15, 44, c("navy", 1))
    cv.hline(2, 16, 45, c("kuro", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c11-bank-slip-desk (2x2 = 32x32, Class A)
# Standing wood-and-glass bank lobby writing desk stocked with deposit slips,
# chained ballpoint pens, and waste slot
# ---------------------------------------------------------------------------
def gen_bank_slip_desk() -> Image.Image:
    cv = Canvas(32, 32)
    cv.ground_shadow(2, 30, 29, 31)

    # Outer desk walls x=2..29 (strictly vertical Class A!)
    cv.vline(2, 2, 29, c("darkwood", 0))
    cv.vline(29, 2, 29, c("darkwood", 0))
    cv.hline(3, 28, 1, c("darkwood", 1))

    # --- Raised Back Form-Holder Caddy Rack (y=2..7) ---
    cv.rect(3, 2, 28, 7, c("wood", 3))
    cv.hline(3, 28, 2, c("wood", 5))
    cv.hline(3, 28, 3, c("wood", 4))
    cv.hline(3, 28, 7, c("darkwood", 1))

    # 4 Neatly color-coded stacks of bank deposit/withdrawal/transfer forms!
    # Slot 1 (x=5..9): White & Blue Deposit Slips
    cv.rect(5, 3, 9, 6, c("white", 6))
    cv.hline(5, 9, 3, c("blue", 3))
    cv.vline(10, 3, 6, c("darkwood", 2))
    # Slot 2 (x=11..15): Soft Pink Withdrawal Slips
    cv.rect(11, 3, 15, 6, c("pink", 5))
    cv.hline(11, 15, 3, c("red", 3))
    cv.vline(16, 3, 6, c("darkwood", 2))
    # Slot 3 (x=17..21): Cream Remittance Slips
    cv.rect(17, 3, 21, 6, c("cream", 6))
    cv.hline(17, 21, 3, c("yellow", 3))
    cv.vline(22, 3, 6, c("darkwood", 2))
    # Slot 4 (x=23..27): Mint/Teal FX Slips
    cv.rect(23, 3, 27, 6, c("teal", 5))
    cv.hline(23, 27, 3, c("teal", 3))

    # --- Deep 3/4 Glass-Topped Walnut Writing Deck (y=8..14, 7px deep!) ---
    # Walnut side & front wood framing around recessed glass top
    cv.rect(3, 8, 28, 14, c("wood", 4))
    cv.vline(3, 8, 14, c("wood", 6))
    cv.vline(28, 8, 14, c("wood", 2))
    # Tempered glass writing surface inset (x=5..26, y=8..13)
    for y in range(8, 14):
        col = c("glass", 5) if y <= 10 else c("glass", 4)
        cv.hline(5, 26, y, col)
    # Specular sheen across glass top
    cv.hline(5, 20, 8, c("glass", 6))
    cv.set(7, 9, c("white", 6))
    cv.set(8, 10, c("glass", 6))
    cv.set(9, 11, c("white", 6))

    # Paper slip currently on desk + two chained ballpoint pens + brass waste slot
    # Active slip (x=11..17, y=9..12)
    cv.rect(11, 9, 17, 12, c("white", 6))
    cv.hline(11, 17, 9, c("blue", 4))
    cv.hline(12, 15, 11, c("coolwhite", 2))

    # Left chained pen (x=6..9)
    cv.set(6, 12, c("steel", 5))  # holder base
    cv.set(7, 11, c("navy", 1))   # pen body
    cv.set(8, 10, c("navy", 2))
    cv.set(8, 12, c("steel", 4))  # bead chain
    cv.set(9, 12, c("steel", 3))

    # Right chained pen (x=19..20)
    cv.set(19, 12, c("steel", 5))
    cv.set(19, 10, c("navy", 2))
    cv.set(19, 11, c("navy", 1))
    cv.set(20, 12, c("steel", 4))

    # Brass-rimmed waste-paper drop slot at right of top deck (x=22..26, y=10..12)
    cv.box_outline(22, 10, 26, 12, c("yellow", 4))
    cv.hline(23, 25, 11, c("kuro", 0))

    # Crisp 1px front walnut-and-glass lip (y=14) + 2px under-top eave shadow (y=15..16)
    cv.hline(3, 28, 14, c("wood", 6))
    cv.hline(5, 25, 14, c("cream", 5))
    cv.hline(3, 28, 15, c("darkwood", 0))
    cv.hline(3, 28, 16, c("darkwood", 2))

    # --- Walnut Front Cabinet & Waste Access Door (y=17..29) ---
    cv.rect(3, 17, 28, 27, c("wood", 3))
    cv.vline(3, 17, 27, c("wood", 5))
    cv.vline(28, 17, 27, c("darkwood", 2))

    # Left paneled wood face with brass emblem bar (x=5..18, y=18..26)
    cv.box_outline(5, 18, 18, 26, c("darkwood", 1))
    cv.rect(6, 19, 17, 25, c("wood", 2))
    cv.hline(6, 17, 26, c("wood", 4))
    cv.hline(9, 14, 21, c("yellow", 4))
    cv.hline(10, 13, 22, c("yellow", 3))

    # Right waste-bin cabinet door with swing flap & trash badge (x=20..26, y=18..26)
    cv.box_outline(20, 18, 26, 26, c("darkwood", 1))
    cv.rect(21, 19, 25, 25, c("wood", 2))
    # Waste flap slot & brass handle
    cv.rect(22, 19, 24, 20, c("darkwood", 0))
    cv.set(21, 23, c("yellow", 5))
    cv.rect(23, 22, 24, 24, c("teal", 4))

    # Dark plinth base (y=28..29)
    cv.hline(3, 28, 28, c("darkwood", 1))
    cv.hline(2, 29, 29, c("darkwood", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c11-cash-counter-tbl (2x2 = 32x32, Class A)
# Back-office bank cash-handling cart holding an electric bill-counting
# machine, banded stacks of crisp banknotes, and coin rolls
# ---------------------------------------------------------------------------
def gen_cash_counter_tbl() -> Image.Image:
    cv = Canvas(32, 32)
    cv.ground_shadow(2, 30, 29, 31)

    # --- Deep 3/4 Steel-Laminate Work Cart Top Deck (x=2..29, y=8..14, 7px deep!) ---
    cv.vline(2, 8, 27, c("steel", 1))
    cv.vline(29, 8, 27, c("kuro", 0))
    cv.hline(3, 28, 7, c("steel", 2))

    for y in range(8, 14):
        col = c("coolwhite", 4) if y <= 10 else c("coolwhite", 3)
        cv.hline(3, 28, y, col)
    cv.vline(3, 8, 14, c("white", 6))
    cv.vline(28, 8, 14, c("steel", 3))
    # Crisp 1px front lip (y=14) + 1px eave shadow (y=15)
    cv.hline(3, 28, 14, c("white", 6))
    cv.set(28, 14, c("coolwhite", 3))
    cv.hline(3, 28, 15, c("kuro", 1))

    # --- Props on Top Deck: Electric Bill-Counting Machine (x=4..14, y=2..12) ---
    # Machine shadow on deck
    cv.hline(5, 15, 13, c("coolwhite", 2))
    # Dark rear hopper guide plate + crisp green bill stack feeding in at top (y=2..5)
    cv.hline(6, 12, 2, c("kuro", 2))
    cv.rect(6, 3, 12, 5, c("green", 4))
    cv.hline(6, 12, 3, c("green", 5))
    cv.vline(9, 3, 5, c("white", 6))  # currency paper strap
    # Machine 3/4 body housing (x=4..14, y=4..12)
    cv.vline(4, 4, 12, c("kuro", 1))
    cv.vline(14, 4, 12, c("kuro", 1))
    cv.hline(4, 14, 12, c("kuro", 1))
    # 3/4 top shoulders flanking the hopper (y=4..6)
    cv.rect(5, 4, 5, 6, c("white", 6))
    cv.rect(13, 4, 13, 6, c("coolwhite", 4))
    cv.hline(5, 13, 6, c("white", 6))
    # Front control fascia & glowing red/amber LED count readout (y=7..11)
    cv.rect(5, 7, 13, 11, c("coolwhite", 3))
    cv.vline(5, 7, 11, c("coolwhite", 4))
    cv.rect(6, 7, 10, 8, c("kuro", 0))
    cv.set(7, 7, c("red", 5))
    cv.set(8, 7, c("orange", 5))
    cv.set(9, 7, c("red", 4))
    cv.set(12, 7, c("green", 5))  # ready LED
    cv.set(12, 8, c("blue", 4))   # mode button
    # Lower output stacker mouth with counted green bills!
    cv.rect(6, 9, 12, 11, c("kuro", 0))
    cv.hline(7, 11, 10, c("green", 5))
    cv.hline(7, 11, 11, c("green", 3))

    # --- Props on Right of Top Deck: Banded Stacks of Banknotes & Coin Rolls (x=16..27) ---
    def bill_bundle(bx: int, by: int):
        # 5x4 crisp 3/4 banknote brick with white currency band
        cv.rect(bx, by, bx + 4, by + 1, c("green", 5))
        cv.rect(bx, by + 2, bx + 4, by + 3, c("green", 3))
        cv.vline(bx + 2, by, by + 3, c("white", 6))
        cv.set(bx + 2, by + 2, c("coolwhite", 3))

    bill_bundle(16, 6)
    bill_bundle(22, 6)
    bill_bundle(17, 9)

    # Neat cylindrical brass & copper coin rolls at front-right (x=23..27, y=10..12)
    cv.hline(23, 26, 10, c("yellow", 5))
    cv.hline(23, 26, 11, c("yellow", 3))
    cv.set(27, 10, c("yellow", 4))
    cv.hline(23, 26, 12, c("orange", 4))
    cv.set(27, 12, c("orange", 2))

    # --- Heavy-Duty Brushed-Steel Cart Lower Body (y=16..27) ---
    # Lockable top cash drawer (y=16..19)
    cv.rect(3, 16, 28, 19, c("steel", 4))
    cv.vline(3, 16, 27, c("steel", 5))
    cv.vline(28, 16, 27, c("steel", 2))
    cv.hline(4, 27, 16, c("steel", 5))
    cv.hline(12, 19, 17, c("steel", 2))
    cv.hline(12, 19, 18, c("steel", 6))
    cv.set(24, 17, c("kuro", 0))  # drawer key lock
    cv.hline(3, 28, 19, c("steel", 2))

    # Open lower storage shelf cavity (x=5..26, y=20..25)
    cv.vline(4, 20, 26, c("steel", 4))
    cv.vline(27, 20, 26, c("steel", 3))
    cv.rect(5, 20, 26, 25, c("kuro", 1))
    cv.hline(5, 26, 20, c("kuro", 0))
    # Extra sealed grey coin box & cash brick stored on lower shelf
    cv.rect(7, 22, 14, 25, c("steel", 3))
    cv.hline(7, 14, 22, c("steel", 5))
    cv.set(10, 23, c("yellow", 4))
    bill_bundle(17, 22)
    bill_bundle(22, 22)

    # Bottom cart rail (y=26..27)
    cv.hline(3, 28, 26, c("steel", 5))
    cv.hline(2, 29, 27, c("steel", 2))

    # 4 Sturdy Locking Caster Wheels (y=28..29)
    for wx in (4, 25):
        cv.rect(wx, 28, wx + 2, 29, c("kuro", 1))
        cv.set(wx + 1, 28, c("steel", 5))
        cv.set(wx, 29, c("kuro", 0))

    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c11-forex-rate-board (3x2 = 48x32, Class B)
# Crisp dark-navy LED currency exchange rate board glowing amber/green rates
# for USD, EUR, JPY, and GBP
# ---------------------------------------------------------------------------
def gen_forex_rate_board() -> Image.Image:
    cv = Canvas(48, 32)
    # Subtle wall-mount drop shadow along bottom & right
    cv.hline(3, 46, 30, c("pavement", 0))
    cv.vline(46, 3, 30, c("pavement", 0))

    # --- Class B Slim Brushed-Aluminum Bezel (x=2..45, y=1..29 — 2px slim top edge!) ---
    cv.box_outline(2, 1, 45, 29, c("kuro", 1))
    # Slim 2px top metallic bezel (y=1..2)
    cv.hline(3, 44, 1, c("steel", 6))
    cv.hline(3, 44, 2, c("steel", 4))
    # Vertical side bezels & bottom bezel
    cv.vline(3, 2, 28, c("steel", 5))
    cv.vline(44, 2, 28, c("steel", 3))
    cv.hline(3, 44, 28, c("steel", 3))

    # --- Royal-Blue Bank Header Bar (x=4..43, y=3..7) ---
    cv.rect(4, 3, 43, 7, c("blue", 2))
    cv.hline(4, 43, 3, c("blue", 3))
    cv.hline(4, 43, 7, c("navy", 1))

    # Gold coin/globe emblem on left (x=5..7, y=4..6)
    cv.rect(5, 4, 7, 6, c("yellow", 4))
    cv.set(5, 4, c("yellow", 5))
    cv.set(6, 5, c("blue", 3))

    # Crisp header text: "FX" (x=10..15), green "BUY" badge (x=21..29), amber "SELL" badge (x=32..41)
    cv.vline(10, 4, 6, c("white", 6))
    cv.set(11, 4, c("white", 6))
    cv.set(11, 5, c("glass", 6))
    cv.set(13, 4, c("white", 6))
    cv.set(15, 4, c("white", 6))
    cv.set(14, 5, c("white", 6))
    cv.set(13, 6, c("white", 6))
    cv.set(15, 6, c("white", 6))

    cv.rect(21, 4, 29, 6, c("navy", 1))
    cv.hline(22, 28, 5, c("green", 5))
    cv.set(25, 5, c("navy", 1))

    cv.rect(32, 4, 41, 6, c("navy", 1))
    cv.hline(33, 40, 5, c("orange", 5))
    cv.set(36, 5, c("navy", 1))

    # --- Dark-Navy LED Matrix Screen (x=4..43, y=8..27) ---
    cv.rect(4, 8, 43, 27, c("navy", 0))
    for gy in (13, 18, 23):
        cv.hline(5, 42, gy, c("navy", 1))
    cv.vline(20, 8, 27, c("navy", 1))
    cv.vline(31, 8, 27, c("navy", 1))

    # Razor-sharp 4px-tall (3x4 / 2x4) LED glyphs so USD/EUR/JPY/GBP & rates read at 1x!
    GLYPHS4 = {
        "U": ["#.#", "#.#", "#.#", "###"],
        "S": [".##", "#..", ".#.", "##."],
        "D": ["##.", "#.#", "#.#", "##."],
        "E": ["###", "##.", "#..", "###"],
        "R": ["##.", "#.#", "##.", "#.#"],
        "J": ["..#", "..#", "#.#", ".#."],
        "P": ["##.", "#.#", "##.", "#.."],
        "Y": ["#.#", ".#.", ".#.", ".#."],
        "G": [".##", "#..", "#.#", ".##"],
        "B": ["##.", "##.", "#.#", "##."],
        "1": ["#", "#", "#", "#"],
        "2": ["##", ".#", "#.", "##"],
        "3": ["##", ".#", ".#", "##"],
        "4": ["#.", "#.", "##", ".#"],
        "5": ["##", "#.", ".#", "##"],
        "7": ["##", ".#", ".#", ".#"],
        "8": ["##", "##", "#.", "##"],
        "9": ["##", "##", ".#", "##"],
        "0": ["##", "#.", "#.", "##"],
    }

    def led_glyph4(x: int, y: int, pat: list[str], col_hi, col_lo):
        for dy, row in enumerate(pat):
            for dx, ch in enumerate(row):
                if ch == "#":
                    cv.set(x + dx, y + dy, col_hi if dy <= 1 else col_lo)

    def draw_code4(x: int, y: int, text: str):
        cx = x
        for ch in text:
            g = GLYPHS4[ch]
            led_glyph4(cx, y, g, c("yellow", 5), c("yellow", 4))
            cx += len(g[0]) + 1

    def draw_rate4(x: int, y: int, digits: str, hi, lo):
        cx = x
        for ch in digits:
            g = GLYPHS4[ch]
            led_glyph4(cx, y, g, hi, lo)
            cx += len(g[0]) + 1

    # Row 1 (y=9..12): USD — US flag + USD + 1385 (green) + 1412 (amber)
    cv.rect(5, 9, 7, 11, c("red", 4))
    cv.hline(5, 7, 10, c("white", 6))
    cv.set(5, 9, c("blue", 4))
    draw_code4(9, 9, "USD")
    draw_rate4(21, 9, "138", c("green", 5), c("green", 4))
    draw_rate4(32, 9, "141", c("orange", 5), c("orange", 4))
    cv.set(42, 9, c("green", 5))
    cv.hline(41, 42, 10, c("green", 4))

    # Row 2 (y=14..17): EUR — EU blue/gold flag + EUR + 1492 + 1518
    cv.rect(5, 14, 7, 16, c("blue", 3))
    cv.set(6, 15, c("yellow", 5))
    draw_code4(9, 14, "EUR")
    draw_rate4(21, 14, "149", c("green", 5), c("green", 4))
    draw_rate4(32, 14, "152", c("orange", 5), c("orange", 4))
    cv.set(42, 14, c("green", 5))
    cv.hline(41, 42, 15, c("green", 4))

    # Row 3 (y=19..22): JPY — Japan white/red-dot flag + JPY + 908 + 932
    cv.rect(5, 19, 7, 21, c("white", 6))
    cv.set(6, 20, c("red", 4))
    draw_code4(9, 19, "JPY")
    draw_rate4(21, 19, "908", c("green", 5), c("green", 4))
    draw_rate4(32, 19, "932", c("orange", 5), c("orange", 4))
    cv.hline(41, 42, 20, c("red", 4))
    cv.set(42, 21, c("red", 5))

    # Row 4 (y=24..27): GBP — UK flag + GBP + 1754 + 1780
    cv.rect(5, 24, 7, 26, c("blue", 3))
    cv.hline(5, 7, 25, c("red", 4))
    cv.vline(6, 24, 26, c("white", 6))
    cv.set(6, 25, c("red", 5))
    draw_code4(9, 24, "GBP")
    draw_rate4(21, 24, "175", c("green", 5), c("green", 4))
    draw_rate4(32, 24, "178", c("orange", 5), c("orange", 4))
    cv.set(42, 24, c("green", 5))
    cv.hline(41, 42, 25, c("green", 4))

    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c11-gold-bullion-cart (2x2 = 32x32, Class C)
# Heavy-duty steel vault trolley neatly stacked with gleaming gold bullion
# bars and sealed navy armored cash bags
# ---------------------------------------------------------------------------
def gen_gold_bullion_cart() -> Image.Image:
    cv = Canvas(32, 32)
    # Class C open-frame ground projection shadow underneath cart & wheels
    cv.ground_shadow(4, 29, 27, 30)

    # --- Depth-Offset Rear Caster Wheels (darker, higher y=24..27 for 3/4 Class C depth!) ---
    for rwx in (8, 23):
        cv.rect(rwx, 24, rwx + 2, 27, c("kuro", 0))
        cv.set(rwx + 1, 24, c("steel", 3))
        cv.set(rwx + 1, 26, c("kuro", 2))

    # --- Tubular Steel Push-Handle Arch on Left (Class C front & rear depth-offset bars!) ---
    # Rear handle upright (offset right+up: x=6..7, y=4..21, darker steel)
    cv.vline(6, 4, 21, c("steel", 3))
    cv.vline(7, 4, 21, c("steel", 1))
    # Top connecting handlebar crossbar (x=3..7, y=4..5)
    cv.hline(3, 6, 4, c("steel", 6))
    cv.hline(3, 7, 5, c("steel", 4))
    # Middle horizontal safety brace across handle
    cv.hline(4, 6, 12, c("steel", 4))
    cv.hline(4, 6, 13, c("steel", 2))
    # Front handle upright (x=3..4, y=5..22, brighter steel)
    cv.vline(2, 5, 22, c("steel", 1))
    cv.vline(3, 5, 22, c("steel", 6))
    cv.vline(4, 5, 22, c("steel", 4))

    # --- Cargo Left/Center: Gleaming Stacked 3D Gold Bullion Ingots (x=6..19, y=9..21) ---
    def gold_bar(gx: int, gy: int):
        # 6x4 gleaming 3/4 gold ingot bar (2px bright top face + 2px warm front face)
        cv.box_outline(gx, gy, gx + 5, gy + 3, c("yellow", 1))
        # Top 3/4 plane
        cv.hline(gx + 1, gx + 4, gy, c("yellow", 5))
        cv.set(gx + 1, gy, c("cream", 6))  # bright gold specular glint!
        cv.hline(gx + 1, gx + 4, gy + 1, c("yellow", 4))
        # Front bevel face
        cv.hline(gx + 1, gx + 4, gy + 2, c("orange", 4))
        cv.set(gx + 1, gy + 2, c("yellow", 4))
        cv.hline(gx + 1, gx + 4, gy + 3, c("yellow", 1))

    # Back/lower tier of gold bars (y=17..20)
    gold_bar(6, 17)
    gold_bar(11, 17)
    gold_bar(15, 17)
    # Middle tier of gold bars (y=13..16)
    gold_bar(7, 13)
    gold_bar(11, 13)
    gold_bar(15, 13)
    # Top tier of gold bars (y=9..12) + extra sparkle
    gold_bar(8, 9)
    gold_bar(13, 9)
    cv.set(9, 8, c("white", 6))  # tiny crisp 1px starlight glint on top bar

    # --- Cargo Right: Two Plump Sealed Navy Armored-Transport Cash Bags (x=19..28, y=7..21) ---
    # Back navy cash bag (x=18..24, y=7..17)
    cv.rect(19, 9, 24, 16, c("navy", 2))
    cv.vline(19, 10, 15, c("blue", 3))
    cv.hline(20, 22, 7, c("navy", 3))   # gathered bag ears
    cv.hline(20, 23, 8, c("red", 4))    # crimson security cord
    cv.set(23, 8, c("yellow", 4))       # lead seal tag

    # Front plump navy cash bag (x=21..28, y=10..20)
    cv.box_outline(21, 12, 28, 20, c("navy", 0))
    cv.rect(22, 12, 27, 19, c("navy", 2))
    # Rounded bag top shoulders & highlight
    cv.set(21, 12, (0, 0, 0, 0))
    cv.set(28, 12, (0, 0, 0, 0))
    cv.vline(21, 13, 19, c("navy", 0))
    cv.vline(28, 13, 19, c("navy", 0))
    cv.rect(22, 13, 24, 17, c("blue", 3))
    cv.set(23, 13, c("blue", 4))
    # Gathered bag neck & red/gold security seal (y=9..11)
    cv.hline(23, 26, 9, c("blue", 3))
    cv.hline(22, 27, 10, c("navy", 2))
    cv.hline(23, 26, 11, c("red", 4))
    cv.set(26, 11, c("yellow", 5))
    # Crisp white currency emblem printed on bag belly (x=24..25, y=15..17)
    cv.rect(24, 15, 25, 17, c("white", 5))
    cv.set(24, 16, c("blue", 3))

    # --- Thin 3/4 Steel Flatbed Trolley Platform (x=3..29, y=21..24, Class C!) ---
    cv.hline(4, 28, 21, c("steel", 5))
    cv.hline(3, 29, 22, c("steel", 6))
    # Dark rubber bumper trim & steel chassis lip (y=23..24)
    cv.hline(3, 29, 23, c("kuro", 2))
    cv.hline(3, 29, 24, c("kuro", 0))
    cv.set(3, 23, c("yellow", 4))   # safety corner bumper
    cv.set(29, 23, c("yellow", 3))

    # --- Front Heavy Swivel Caster Wheels (lower & brighter y=25..29) ---
    for fwx in (5, 25):
        # Bright steel caster fork
        cv.hline(fwx, fwx + 2, 25, c("steel", 5))
        cv.set(fwx + 1, 26, c("steel", 6))
        # Dark heavy wheel
        cv.rect(fwx, 26, fwx + 2, 29, c("kuro", 1))
        cv.set(fwx + 1, 26, c("steel", 5))
        cv.set(fwx + 1, 27, c("kuro", 3))
        cv.hline(fwx, fwx + 2, 29, c("kuro", 0))

    return cv.img


SPRITES = [
    ("mo2k-c11-bank-teller-cnt", "Class B | 4x3", gen_bank_teller_cnt),
    ("mo2k-c11-atm-machine-single", "Class A | 2x3", gen_atm_machine_single),
    ("mo2k-c11-atm-booth-twin", "Class A | 3x3", gen_atm_booth_twin),
    ("mo2k-c11-bank-vault-door", "Class A | 3x3", gen_bank_vault_door),
    ("mo2k-c11-deposit-box-wall", "Class A | 3x3", gen_deposit_box_wall),
    ("mo2k-c11-bank-queue-kiosk", "Class B | 2x3", gen_bank_queue_kiosk),
    ("mo2k-c11-bank-slip-desk", "Class A | 2x2", gen_bank_slip_desk),
    ("mo2k-c11-cash-counter-tbl", "Class A | 2x2", gen_cash_counter_tbl),
    ("mo2k-c11-forex-rate-board", "Class B | 3x2", gen_forex_rate_board),
    ("mo2k-c11-gold-bullion-cart", "Class C | 2x2", gen_gold_bullion_cart),
]


def verify_pixels(name: str, img: Image.Image):
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            rgba = px[x, y]
            a = rgba[3]
            assert a in (0, 255), f"{name}: alpha violation {a} at ({x},{y})"
            if a == 255:
                assert rgba[:3] != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                assert rgba in ALLOWED, f"{name}: palette violation {rgba} at ({x},{y})"


def build_preview(rendered: list[tuple[str, str, Image.Image]]):
    scale = 4
    cols = 5
    rows = 2
    cell_w = 290
    cell_h = 260
    pad = 20
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = 64 + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 20),
        "Modern Objects 2000 - c11_b05 (Bank Teller, ATM & Vault 10 Sprites) | 4x QA Sheet (fable-city locked)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, meta, img) in enumerate(rendered):
        col_i = idx % cols
        row_i = idx // cols
        cx0 = pad + col_i * cell_w
        cy0 = 56 + row_i * cell_h

        # Card background with checkerboard tile grid at 4x (64px = 16px*4)
        draw.rectangle([cx0 + 6, cy0 + 6, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(48, 46, 64, 255), outline=(84, 76, 104, 255))

        up = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        stage_x = cx0 + (cell_w - up.width) // 2
        stage_y = cy0 + 24 + (196 - up.height) // 2

        # Subtle checkerboard behind sprite bounds to inspect silhouette & alpha cleanly
        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                chk = (58, 56, 74, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (50, 48, 66, 255)
                draw.rectangle(
                    [stage_x + tx, stage_y + ty, min(stage_x + tx + 15, stage_x + up.width - 1), min(stage_y + ty + 15, stage_y + up.height - 1)],
                    fill=chk,
                )

        sheet.alpha_composite(up, (stage_x, stage_y))

        label_short = sid.replace("mo2k-c11-", "")
        draw.text((cx0 + 14, cy0 + cell_h - 36), f"{idx + 1}. {label_short}", fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 14, cy0 + cell_h - 22), f"{meta} ({img.width}x{img.height}px)", fill=(164, 220, 192, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = []
    for sid, meta, fn in SPRITES:
        img = fn()
        verify_pixels(sid, img)
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, meta, img))
        print(f"OK {sid}.png ({img.width}x{img.height})")
    build_preview(rendered)
    print(f"Saved preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
