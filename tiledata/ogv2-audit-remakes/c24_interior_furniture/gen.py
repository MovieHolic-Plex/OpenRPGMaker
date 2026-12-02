#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c24_interior_furniture.

Generates 6 classic JRPG fantasy interior 3/4 top-down sprites (`atlas_biome_interior`):
  1. ai-ogv2-counter-1x1.png       (16x32, 1x2) - Polished oak tavern/shop counter section
  2. ai-ogv2-counter-2x1.png       (32x32, 2x2) - 2-tile shop/inn oak counter w/ ledger, inkwell & bell
  3. ai-ogv2-gilded-wardrobe.png   (32x32, 2x2) - Ornate noble palace ivory & gold filigree wardrobe
  4. ai-ogv2-guild-lockers.png     (32x32, 2x2) - Adventurer's guild 3x2 timber/iron lockers w/ scroll & satchel
  5. ai-ogv2-fish-tank.png         (32x32, 2x2) - Lush 3/4 aquarium cabinet w/ top ripples, plants, coral & fish
  6. ai-ogv2-covered-furniture.png (32x32, 2x2) - Abandoned-manor dust-sheet-draped 3/4 sofa w/ peeking legs

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`),
binary alpha 0 or 255 (`av=0`), and material-tinted outlines (zero `#000000` pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

CLEAR = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}: {s}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Bounds-checked RGBA canvas using exclusively fable-city palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, core: bool = True) -> None:
        """Paint opaque 2-tone ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if core else R["pavement"][0]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. ai-ogv2-counter-1x1.png (16x32, 1x2)
# Classic JRPG tavern/shop polished oak counter section in true 3/4 top-down
# =============================================================================
def gen_counter_1x1() -> Path:
    c = Canvas(16, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]

    # --- Wide Polished Oak Top Slab in 3/4 View (x=1..14, y=5..15 = 11px / ~42% body H) ---
    c.hline(2, 13, 5, dw[0])  # dark umber rear outline (zero #000000)
    for y in range(6, 14):
        c.set(1, y, dw[0])
        c.set(14, y, dw[0])
        for x in range(2, 14):
            is_seam = (y in (9, 12))
            sheen = x + y * 2
            if y == 6:
                col = ced[6] if x < 10 else ced[5]  # sunlit north bevel
            elif is_seam:
                col = wood[4] if x < 9 else wood[3]
            elif (x, y) in ((10, 8), (5, 11)):
                col = wood[5]  # warm oak grain knot
            elif sheen in (21, 22, 23):
                col = ced[6]   # diagonal polished varnish gleam
            else:
                plank = 0 if y < 9 else (1 if y < 12 else 2)
                if plank == 0:
                    col = ced[5] if x < 10 else ced[4]
                elif plank == 1:
                    col = ced[5] if x < 7 else wood[6]
                else:
                    col = ced[4] if x < 9 else wood[6]
            c.set(x, y, col)

    # Beveled overhanging front bullnose lip (y=14..15)
    c.set(1, 14, dw[0]); c.set(14, 14, dw[0])
    c.hline(2, 9, 14, ced[6])
    c.hline(10, 13, 14, ced[5])

    c.set(1, 15, dw[0]); c.set(14, 15, dw[0])
    c.hline(2, 8, 15, wood[5])
    c.hline(9, 13, 15, wood[4])

    # --- Recessed Paneled Oak Front Facade & Base Plinth (x=2..13, y=16..28) ---
    c.rect(2, 16, 13, 25, wood[3])
    c.hline(2, 13, 16, dw[0])   # deep cast shadow directly under counter lip
    c.hline(3, 12, 17, dw[2])   # upper frieze shadow
    c.vline(2, 16, 26, dw[0])   # dark umber left outline
    c.vline(13, 16, 26, dw[0])  # dark umber right outline

    # Sunlit left stile & shaded right stile + small carved corbel blocks at y=17
    c.vline(3, 17, 25, wood[5])
    c.set(3, 17, ced[4])
    c.vline(12, 17, 25, wood[3])
    c.set(12, 17, wood[4])

    # Sunken molded oak panel frame (x=4..11, y=18..25)
    c.hline(4, 11, 18, dw[2])
    c.vline(4, 18, 25, dw[2])
    c.hline(4, 11, 25, ced[4])
    c.vline(11, 18, 25, wood[5])

    # Raised inner fielded oak panel (x=5..10, y=19..24)
    c.rect(5, 19, 10, 24, wood[4])
    c.hline(5, 10, 19, ced[4])
    c.vline(5, 19, 24, wood[5])
    c.vline(10, 20, 24, wood[3])
    c.hline(6, 10, 24, wood[3])
    # Subtle carved oak diamond medallion in center
    c.set(7, 21, ced[5]); c.set(8, 21, wood[4])
    c.set(7, 22, wood[4]); c.set(8, 22, dw[2])

    # Stepped sturdy oak base plinth (x=1..14, y=26..28)
    c.set(1, 26, dw[0]); c.set(14, 26, dw[0])
    c.hline(2, 8, 26, ced[4])
    c.hline(9, 13, 26, wood[5])

    c.set(1, 27, dw[0]); c.set(14, 27, dw[0])
    c.hline(2, 8, 27, wood[3])
    c.hline(9, 13, 27, wood[2])

    c.hline(1, 14, 28, dw[0])

    # --- Subtle Floor Contact Shadow (bottom y=29..30 + right cast x=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 30, core=False)
    for y in range(22, 29):
        c.shadow(14, y, core=(y >= 25))
        if y >= 26:
            c.shadow(15, y, core=False)

    return c.save("ai-ogv2-counter-1x1.png")


# =============================================================================
# 2. ai-ogv2-counter-2x1.png (32x32, 2x2)
# Matching 2-tile-wide JRPG shop/inn oak counter with ledger, inkwell & bell
# =============================================================================
def gen_counter_2x1() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    crm, wht, yel = R["cream"], R["white"], R["yellow"]
    red, nav, ink = R["red"], R["navy"], R["ink"]

    # --- Broad Gleaming Oak Tabletop Surface (x=1..30, y=5..15 = 11px / ~42% body H) ---
    c.hline(2, 29, 5, dw[0])
    for y in range(6, 14):
        c.set(1, y, dw[0])
        c.set(30, y, dw[0])
        for x in range(2, 30):
            is_seam = (y in (9, 12))
            sheen = x + y * 2
            if y == 6:
                col = ced[6] if x < 21 else ced[5]
            elif is_seam:
                col = wood[4] if x < 20 else wood[3]
            elif (x, y) in ((4, 8), (21, 12), (28, 7)):
                col = wood[5]  # natural oak wood grain knots
            elif sheen in (20, 21, 22, 38, 39):
                col = ced[6]   # diagonal polished varnish gleam
            else:
                plank = 0 if y < 9 else (1 if y < 12 else 2)
                if plank == 0:
                    col = ced[5] if x < 20 else ced[4]
                elif plank == 1:
                    col = ced[5] if x < 14 else wood[6]
                else:
                    col = ced[4] if x < 18 else wood[6]
            c.set(x, y, col)

    # Beveled overhanging front bullnose lip (y=14..15)
    c.set(1, 14, dw[0]); c.set(30, 14, dw[0])
    c.hline(2, 19, 14, ced[6])
    c.hline(20, 29, 14, ced[5])

    c.set(1, 15, dw[0]); c.set(30, 15, dw[0])
    c.hline(2, 17, 15, wood[5])
    c.hline(18, 29, 15, wood[4])

    # --- Twin Carved Recessed Wood Panels & Sturdy Base Trim (x=2..29, y=16..28) ---
    c.rect(2, 16, 29, 25, wood[3])
    c.hline(2, 29, 16, dw[0])
    c.hline(3, 28, 17, dw[2])
    c.vline(2, 16, 26, dw[0])
    c.vline(29, 16, 26, dw[0])

    # Three vertical oak pilasters (left x=3..4, center x=15..16, right x=27..28)
    for px, hi, lo in ((3, wood[5], wood[4]), (15, wood[5], wood[3]), (27, wood[4], wood[2])):
        c.vline(px, 17, 25, hi)
        c.vline(px + 1, 17, 25, lo)
        c.set(px, 17, ced[4])  # carved corbel cap under counter lip

    # Twin sunken molded oak panels: Left (x=5..14) & Right (x=17..26), y=18..25
    for px0, px1 in ((5, 14), (17, 26)):
        c.hline(px0, px1, 18, dw[2])
        c.vline(px0, 18, 25, dw[2])
        c.hline(px0, px1, 25, ced[4])
        c.vline(px1, 18, 25, wood[5])

        # Raised inner fielded panel
        c.rect(px0 + 1, 19, px1 - 1, 24, wood[4])
        c.hline(px0 + 1, px1 - 1, 19, ced[4])
        c.vline(px0 + 1, 19, 24, wood[5])
        c.vline(px1 - 1, 20, 24, wood[3])
        c.hline(px0 + 2, px1 - 1, 24, wood[3])

        # Carved center diamond medallion
        mx = (px0 + px1) // 2
        c.set(mx, 21, ced[5]); c.set(mx + 1, 21, wood[4])
        c.set(mx, 22, wood[4]); c.set(mx + 1, 22, dw[2])

    # Stepped sturdy oak base plinth (x=1..30, y=26..28)
    c.set(1, 26, dw[0]); c.set(30, 26, dw[0])
    c.hline(2, 18, 26, ced[4])
    c.hline(19, 29, 26, wood[5])

    c.set(1, 27, dw[0]); c.set(30, 27, dw[0])
    c.hline(2, 18, 27, wood[3])
    c.hline(19, 29, 27, wood[2])

    c.hline(1, 30, 28, dw[0])

    # --- Countertop Props: Open Shop Ledger, Inkwell + Quill, Brass Service Bell ---
    # 1) Open leather-bound ledger (x=5..15, y=6..12) with 3/4 page curve
    c.hline(6, 16, 12, wood[2])       # crisp contact shadow on oak
    c.vline(16, 7, 12, wood[3])
    c.rect(5, 6, 15, 11, red[1])      # burgundy leather cover binding
    c.set(10, 6, dw[1])               # 3/4 center spine dip at top
    c.rect(6, 7, 9, 10, crm[6])       # sunlit left parchment page (4px)
    c.rect(11, 7, 14, 10, crm[5])     # shaded right parchment page (4px)
    c.vline(10, 7, 10, crm[2])        # center spine crease
    c.hline(7, 8, 8, ink[2])          # neat ink ledger entries
    c.hline(7, 8, 10, ink[2])
    c.hline(12, 13, 8, ink[2])
    c.set(12, 10, ink[2])
    c.vline(10, 11, 13, red[3])       # crimson ribbon bookmark overhanging front lip
    c.set(10, 13, red[4])

    # 2) Dark-sapphire glass inkwell & angled white feather quill (x=17..21, y=4..10)
    c.hline(17, 19, 11, wood[2])      # inkwell contact shadow
    c.rect(17, 8, 18, 10, nav[1])     # glass ink bottle
    c.set(17, 9, nav[4])              # sapphire glint
    c.set(17, 8, yel[5]); c.set(18, 8, yel[3])  # brass inkwell collar
    # Feather quill rising diagonally to (21, 4) with warm taupe edge
    c.set(18, 7, crm[3])
    c.set(19, 7, crm[6]); c.set(19, 6, wht[6])
    c.set(20, 6, crm[5]); c.set(20, 5, wht[6]); c.set(20, 4, crm[1])
    c.set(21, 5, crm[2]); c.set(21, 4, wht[6])

    # 3) Tiny polished brass service bell on right (x=23..27, y=7..11)
    # Dark bronze/umber contour ring so gleaming brass pops off golden oak!
    c.set(25, 7, dw[1])               # striker button outline
    c.set(24, 8, dw[1]); c.set(26, 8, dw[1])
    c.set(23, 9, dw[1]); c.set(27, 9, dw[1])
    c.set(23, 10, dw[1]); c.set(27, 10, dw[1])
    c.hline(23, 27, 11, dw[0])        # dark bell base plinth
    c.set(28, 11, wood[2])            # cast shadow right
    # Gleaming brass dome & top striker pin
    c.set(25, 8, yel[5])              # brass striker pin
    c.set(24, 9, wht[6]); c.set(25, 9, yel[5]); c.set(26, 9, yel[3])
    c.set(24, 10, yel[4]); c.set(25, 10, yel[4]); c.set(26, 10, yel[2])

    # --- Floor Contact Shadow (y=29..30 + right cast x=30..31) ---
    for x in range(2, 31):
        c.shadow(x, 29, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 30, core=False)
    for y in range(22, 29):
        c.shadow(30, y, core=(y >= 25))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("ai-ogv2-counter-2x1.png")


# =============================================================================
# 3. ai-ogv2-gilded-wardrobe.png (32x32, 2x2)
# Ornate noble palace ivory/cream wood wardrobe with carved cornice & gold filigree
# =============================================================================
def gen_gilded_wardrobe() -> Path:
    c = Canvas(32, 32)
    soil, crm, kin, wht = R["soil"], R["cream"], R["kinari"], R["white"]
    yel, org = R["yellow"], R["orange"]

    umb_dk = soil[0]   # #2a1a24 warm dark umber outline (zero #000000)
    umb_md = soil[1]   # #44282a warm sepia shadow
    sepia = crm[0]     # #5e4f5c muted taupe-sepia groove

    # --- Visible Carved Cornice Roof Top in 3/4 View (x=2..29, y=1..10 = 10px / ~33% H) ---
    # Rear brass finials & carved royal crest along back/center (y=1..2)
    c.hline(12, 19, 1, umb_dk)
    c.hline(14, 17, 1, yel[4])
    c.hline(4, 27, 2, umb_dk)
    c.set(4, 2, yel[5]); c.set(27, 2, yel[3])  # corner brass finials
    c.hline(11, 20, 2, yel[3])
    c.hline(13, 18, 2, yel[5])

    # 3/4 Coffered Warm-Ivory Roof Top Deck with Brass Trim (x=3..28, y=3..7)
    for y in range(3, 8):
        c.set(3, y, umb_dk)
        c.set(28, y, umb_dk)
        for x in range(4, 28):
            if y == 3:
                # Rear brass rim bar
                col = yel[4] if x < 18 else yel[3]
            elif x == 4:
                col = yel[5] if y < 6 else yel[4]  # sunlit left brass border
            elif x == 27:
                col = yel[2]                       # shaded right brass border
            elif x in (15, 16):
                # Central 3/4 roof rib dividing twin recessed ivory coffers
                col = yel[4] if x == 15 else yel[2]
            elif y == 4 or x in (5, 17):
                # Recessed coffer inner shadow bevel so 3/4 top depth reads unmistakably!
                col = crm[2]
            elif y == 7:
                col = wht[6] if x < 17 else crm[6]  # sunlit inner catch-light before cornice
            else:
                col = crm[5] if (x + y < 22) else crm[4]
            c.set(x, y, col)

    # Overhanging Carved Cornice Molding with Raised Central Gold Medallion (x=2..29, y=8..10)
    c.set(2, 8, umb_dk); c.set(29, 8, umb_dk)
    c.hline(3, 17, 8, yel[5])
    c.hline(18, 28, 8, yel[3])
    # Raised royal gold crest jewel on front cornice center (x=13..18, y=7..9)
    c.hline(13, 18, 7, yel[2])
    c.hline(14, 17, 7, yel[5])
    c.set(15, 8, wht[6]); c.set(16, 8, yel[5])

    c.set(2, 9, umb_dk); c.set(29, 9, umb_dk)
    for x in range(3, 29):
        # Dentil molding alternating ivory & burnished gold
        c.set(x, 9, crm[6] if (x % 2 == 1) else (yel[2] if x < 18 else yel[1]))
    c.set(15, 9, yel[4]); c.set(16, 9, yel[3])

    c.hline(2, 29, 10, umb_dk)
    c.hline(4, 27, 10, umb_md)  # warm sepia overhang shadow cast onto doors

    # --- Double-Door Ivory Front Panels with Gold Filigree Trim (x=3..28, y=11..25) ---
    c.rect(3, 11, 28, 25, crm[5])
    c.vline(3, 11, 26, umb_dk)
    c.vline(28, 11, 26, umb_dk)

    # Fluted ivory side pilasters (x=4..5 and x=26..27) with burnished brass capitals & bases
    for y in range(11, 26):
        c.set(4, y, wht[6] if y < 19 else crm[6])
        c.set(5, y, crm[3])
        c.set(26, y, crm[4])
        c.set(27, y, crm[2])
    c.set(4, 11, yel[5]); c.set(5, 11, yel[3])
    c.set(26, 11, yel[3]); c.set(27, 11, yel[2])
    c.set(4, 25, yel[4]); c.set(5, 25, yel[2])
    c.set(26, 25, yel[3]); c.set(27, 25, yel[1])

    # Center double-door meeting seam (x=15..16)
    c.vline(15, 11, 25, sepia)
    c.vline(16, 11, 25, wht[6])

    # Left door panel (x=7..13, y=12..24) & Right door panel (x=18..24, y=12..24)
    for px0, px1 in ((7, 13), (18, 24)):
        is_left = (px0 == 7)
        # Sunken molded panel frame
        for py in range(12, 25):
            for px in range(px0, px1 + 1):
                if py == 12 or px == px0:
                    c.set(px, py, crm[2])
                elif py == 24 or px == px1:
                    c.set(px, py, wht[6] if (is_left and py < 20) else crm[6])
                else:
                    c.set(px, py, crm[5] if (px + py < px0 + 19) else kin[3])

        # High-contrast antique-gold + bright-gold filigree scrolls & central motif!
        cx = (px0 + px1) // 2  # 10 and 21
        # Top corner gold filigree flourishes
        c.set(px0 + 1, 13, yel[4]); c.set(px0 + 2, 13, yel[2]); c.set(px0 + 1, 14, yel[2])
        c.set(px1 - 1, 13, yel[3]); c.set(px1 - 2, 13, yel[2]); c.set(px1 - 1, 14, yel[2])
        # Central gilded fleur/diamond medallion (y=14..17)
        c.set(cx, 14, yel[3])
        c.set(cx - 1, 15, yel[4]); c.set(cx, 15, yel[5]); c.set(cx + 1, 15, yel[2])
        c.set(cx, 16, yel[3])
        c.set(cx, 17, yel[2])
        # Delicate vertical filigree stem & lower diamond (y=20..21)
        c.set(cx, 20, yel[4] if is_left else yel[3])
        c.set(cx, 21, yel[2])
        # Bottom corner gold filigree flourishes
        c.set(px0 + 1, 22, yel[3]); c.set(px0 + 1, 23, yel[4]); c.set(px0 + 2, 23, yel[2])
        c.set(px1 - 1, 22, yel[2]); c.set(px1 - 1, 23, org[3]); c.set(px1 - 2, 23, yel[2])

    # Delicate sculpted brass door handles flanking center seam (x=14 & x=17, y=17..19)
    c.set(14, 17, yel[5]); c.set(14, 18, yel[3]); c.set(14, 19, yel[1])
    c.set(17, 17, yel[4]); c.set(17, 18, yel[3]); c.set(17, 19, yel[1])

    # --- Curved Cabriole Plinth Feet & Scalloped Apron (x=2..29, y=26..30) ---
    c.set(3, 26, umb_dk); c.set(28, 26, umb_dk)
    c.hline(4, 16, 26, yel[4])
    c.hline(17, 27, 26, yel[3])

    # Scalloped ivory apron with central gilded shell clasp (y=27)
    c.set(3, 27, umb_dk); c.set(28, 27, umb_dk)
    c.hline(4, 13, 27, crm[5])
    c.hline(14, 17, 27, yel[3])
    c.set(15, 27, yel[5]); c.set(16, 27, yel[4])
    c.hline(18, 27, 27, crm[4])

    # Under-apron recessed shadow cavity (x=7..24, y=28..29)
    c.rect(7, 28, 24, 29, R["ink"][0])
    c.hline(8, 23, 28, umb_dk)
    c.hline(14, 17, 28, umb_md)  # central scalloped drop finial

    # Left curved cabriole foot (x=2..7, y=28..30)
    c.set(3, 28, umb_dk); c.set(4, 28, wht[6]); c.set(5, 28, crm[5]); c.set(6, 28, crm[3]); c.set(7, 28, umb_dk)
    c.set(2, 29, umb_dk); c.set(3, 29, yel[5]); c.set(4, 29, crm[4]); c.set(5, 29, crm[2]); c.set(6, 29, umb_dk)
    c.hline(2, 5, 30, umb_dk)

    # Right curved cabriole foot (x=24..29, y=28..30)
    c.set(24, 28, umb_dk); c.set(25, 28, crm[4]); c.set(26, 28, crm[3]); c.set(27, 28, crm[2]); c.set(28, 28, umb_dk)
    c.set(25, 29, umb_dk); c.set(26, 29, crm[3]); c.set(27, 29, crm[2]); c.set(28, 29, yel[3]); c.set(29, 29, umb_dk)
    c.hline(26, 29, 30, umb_dk)

    # --- Soft Floor Shadow (y=29..31 + right side x=29..30) ---
    for y in range(29, 32):
        for x in range(3, 30):
            if y == 31 and (x < 5 or x > 28):
                continue
            c.shadow(x, y, core=(y <= 30 and 4 <= x <= 27))
    for y in range(18, 30):
        c.shadow(29, y, core=(y >= 24))
        if y >= 25:
            c.shadow(30, y, core=False)

    return c.save("ai-ogv2-gilded-wardrobe.png")


# =============================================================================
# 4. ai-ogv2-guild-lockers.png (32x32, 2x2)
# Adventurer's guild timber & wrought-iron 3x2 locker bank w/ scroll & satchel
# =============================================================================
def gen_guild_lockers() -> Path:
    c = Canvas(32, 32)
    kuro, steel = R["kuro"], R["steel"]
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    aka, red, yel = R["aka"], R["red"], R["yellow"]
    crm, wht, ink = R["cream"], R["white"], R["ink"]

    # --- Clear Visible 3/4 Top Ledge / Roof Depth (x=2..28, y=4..10) ---
    c.hline(3, 27, 4, dw[0])
    for y in range(5, 10):
        c.set(2, y, kuro[0])
        c.set(28, y, kuro[0])
        for x in range(3, 28):
            # Brushed wrought-iron corner straps on 3/4 top ledge
            if x in (3, 4, 26, 27) and y in (5, 9):
                col = steel[5] if (x in (3, 26) and y == 5) else kuro[3]
            elif y == 5:
                col = ced[6] if x < 18 else ced[5]
            elif y == 7:
                col = wood[3]  # horizontal timber plank seam on top roof
            elif y == 9:
                col = ced[6] if x < 17 else ced[5]  # sunlit front ledge bevel
            else:
                col = ced[5] if x < 16 else wood[6]
            c.set(x, y, col)
    c.hline(2, 28, 10, dw[0])  # crisp overhang shadow under 3/4 top ledge

    # Prop 1 on Top Ledge: Rolled Quest Scroll with Wax Seal (x=5..13, y=3..7)
    c.hline(6, 14, 7, wood[2])        # contact shadow on oak ledge
    c.hline(6, 13, 3, crm[1])         # warm contour top
    c.hline(6, 13, 4, wht[6])         # sunlit parchment cylinder
    c.hline(6, 13, 5, crm[5])
    c.hline(6, 13, 6, crm[3])         # shaded underside
    c.set(14, 4, crm[1]); c.set(14, 5, crm[2]); c.set(14, 6, dw[1])
    # Rolled spiral end on left (x=5, y=4..6)
    c.set(5, 4, crm[3]); c.set(5, 5, ink[1]); c.set(5, 6, crm[2])
    # Crimson ribbon band & wax seal (x=9..10)
    c.set(9, 4, red[4]); c.set(9, 5, red[3]); c.set(9, 6, red[2]); c.set(10, 6, red[3])

    # Prop 2 on Top Ledge: Russet Leather Adventurer's Satchel (x=17..24, y=2..7)
    c.hline(19, 22, 2, dw[1])         # leather carry handle
    c.hline(18, 25, 7, wood[2])       # contact shadow
    c.rect(17, 3, 24, 6, aka[3])      # rich russet-mahogany leather body
    c.hline(18, 23, 3, aka[5])        # sunlit rounded top flap
    c.hline(17, 24, 4, aka[4])
    c.vline(17, 4, 6, dw[0])
    c.vline(24, 4, 6, dw[0])
    c.hline(18, 23, 6, aka[2])
    c.set(20, 5, yel[5]); c.set(21, 5, yel[3])  # gleaming brass satchel buckle

    # --- 3x2 Recessed Timber & Iron-Bound Locker Doors (x=2..28, y=11..27) ---
    c.rect(2, 11, 28, 27, dw[2])
    c.vline(2, 11, 28, kuro[0])
    c.vline(28, 11, 28, kuro[0])
    c.hline(3, 27, 11, dw[0])

    # Brushed wrought-iron outer uprights (x=3 and x=27) with steel rivets
    for y in range(11, 28):
        c.set(3, y, kuro[4] if y < 20 else kuro[3])
        c.set(27, y, kuro[2])
        if y in (12, 18, 20, 26):
            c.set(3, y, steel[5])
            c.set(27, y, steel[4])

    # Vertical timber/iron stiles (x=11, x=19) & middle iron rail (y=19)
    c.vline(11, 11, 26, wood[2])
    c.vline(19, 11, 26, wood[2])
    c.hline(4, 26, 19, kuro[3])
    for rx in (11, 19):
        c.set(rx, 19, steel[5])

    # Six 7x7px recessed cubby/locker doors: cols x=4, 12, 20; rows y=12, 20
    for dy0 in (12, 20):
        for dx0 in (4, 12, 20):
            # Recessed shadow groove on top & left
            c.hline(dx0, dx0 + 6, dy0, dw[0])
            c.vline(dx0, dy0, dy0 + 6, dw[0])
            # Catch-light bevel on bottom & right
            c.hline(dx0 + 1, dx0 + 6, dy0 + 6, wood[5])
            c.vline(dx0 + 6, dy0 + 1, dy0 + 6, wood[5])

            # Warm timber door face (5x5 inner area: dx0+1..dx0+5, dy0+1..dy0+5)
            for py in range(dy0 + 1, dy0 + 6):
                for px in range(dx0 + 1, dx0 + 6):
                    if px == dx0 + 3:
                        c.set(px, py, wood[3])
                    elif px < dx0 + 3 and py < dy0 + 4:
                        c.set(px, py, ced[4])
                    else:
                        c.set(px, py, wood[4])

            # Two wrought-iron strap hinges on left edge (dy0+1 & dy0+5)
            c.set(dx0, dy0 + 1, steel[4]); c.set(dx0 + 1, dy0 + 1, kuro[2])
            c.set(dx0, dy0 + 5, steel[4]); c.set(dx0 + 1, dy0 + 5, kuro[2])

            # Brass nameplate near top of cubby door (dx0+2..dx0+4, dy0+1)
            c.set(dx0 + 2, dy0 + 1, yel[5])
            c.set(dx0 + 3, dy0 + 1, yel[4])
            c.set(dx0 + 4, dy0 + 1, yel[3])
            c.hline(dx0 + 2, dx0 + 4, dy0 + 2, dw[1])

            # Brushed iron keyhole latch plate on right (dx0+5, dy0+3..dy0+4)
            c.set(dx0 + 5, dy0 + 3, steel[5])
            c.set(dx0 + 5, dy0 + 4, kuro[0])

            # Lower louver vent slot (dx0+2..dx0+3, dy0+5)
            c.hline(dx0 + 2, dx0 + 3, dy0 + 5, dw[1])

    # Small gleaming brass padlock on center-upper cubby (x=17, y=16..17)
    c.set(17, 16, yel[5])
    c.set(17, 17, yel[3])

    # Heavy iron-bound base rail & sturdy corner feet (y=27..30)
    c.hline(3, 27, 27, kuro[3])
    for rx in (5, 11, 19, 25):
        c.set(rx, 27, steel[5])
    c.hline(2, 28, 28, kuro[0])

    # Recessed shadow gap under locker bank (x=7..23, y=29)
    c.hline(7, 23, 29, ink[0])

    c.rect(2, 28, 6, 29, kuro[2])
    c.set(3, 28, steel[4])
    c.hline(2, 6, 30, kuro[0])

    c.rect(24, 28, 28, 29, kuro[1])
    c.set(25, 28, kuro[3])
    c.hline(24, 28, 30, kuro[0])

    # --- Grounded Shadow (y=29..31 + right cast x=29..30) ---
    for y in range(29, 32):
        for x in range(3, 30):
            if y == 31 and (x < 5 or x > 28):
                continue
            c.shadow(x, y, core=(y <= 30 and 4 <= x <= 27))
    for y in range(15, 30):
        c.shadow(29, y, core=(y >= 21))
        if y >= 23:
            c.shadow(30, y, core=False)

    return c.save("ai-ogv2-guild-lockers.png")


# =============================================================================
# 5. ai-ogv2-fish-tank.png (32x32, 2x2)
# Lush 3/4 top-down aquarium cabinet w/ top water ripples, plants, coral & fish
# =============================================================================
def gen_fish_tank() -> Path:
    c = Canvas(32, 32)
    dw, wood, cha = R["darkwood"], R["wood"], R["cha"]
    yel, gls, teal, blu = R["yellow"], R["glass"], R["teal"], R["blue"]
    fol, grn = R["foliage"], R["green"]
    crm, straw, stone = R["cream"], R["straw"], R["stone"]
    pnk, red, org, wht = R["pink"], R["red"], R["orange"], R["white"]

    # --- Visible 3/4 Top Water Surface & Beveled Walnut/Brass Rim (x=2..29, y=2..9) ---
    c.hline(3, 28, 2, dw[0])
    c.set(2, 3, dw[0]); c.set(29, 3, dw[0])
    c.set(3, 3, yel[4]); c.set(28, 3, yel[3])  # rear brass corner clasps
    c.hline(4, 27, 3, cha[5])                  # sunlit rear walnut rim

    # Open 3/4 top water surface inside beveled rim (x=4..27, y=4..7)
    for y in range(4, 8):
        c.set(2, y, dw[0])
        c.set(3, y, cha[5] if y < 7 else yel[5])
        c.set(28, y, cha[3] if y < 7 else yel[3])
        c.set(29, y, dw[0])
        for x in range(4, 28):
            if y == 4:
                # Inner rear rim wall & top water meniscus highlight
                col = gls[5] if x in (6, 7, 15, 16) else teal[2]
            elif y == 5:
                col = teal[4] if x < 19 else teal[3]
            elif y == 6:
                col = teal[5] if 7 <= x <= 21 else teal[4]
            else:
                col = gls[5] if x < 18 else teal[4]
            c.set(x, y, col)

    # Elliptical aqua/white ripples & glass reflections across 3/4 top water surface
    for rx, ry, rcol in (
        (9, 5, gls[6]), (10, 5, wht[6]), (11, 5, wht[6]), (12, 5, gls[6]),
        (8, 6, gls[6]), (13, 6, gls[6]),
        (19, 6, gls[6]), (20, 6, wht[6]), (21, 6, gls[6]),
        (15, 7, wht[6]), (16, 7, gls[6]),
        (7, 6, fol[6]),  # bright green waterweed tip reaching top water surface
    ):
        c.set(rx, ry, rcol)

    # Beveled front walnut & brass rim lip (y=8..9)
    c.set(2, 8, dw[0]); c.set(29, 8, dw[0])
    c.hline(3, 4, 8, yel[5])         # front-left brass corner clasp
    c.hline(5, 18, 8, cha[6])        # sunlit walnut front bevel
    c.hline(19, 26, 8, cha[5])
    c.hline(27, 28, 8, yel[4])       # front-right brass corner clasp
    c.hline(2, 29, 9, dw[0])

    # --- Clear Front Glass Tank: Layered Water, Sand, Plants, Coral & 3 Fish (y=10..20) ---
    for y in range(10, 21):
        c.set(3, y, dw[0])
        c.set(4, y, gls[5] if y < 16 else gls[3])  # thick glass side refraction edge
        c.set(27, y, gls[2])
        c.set(28, y, dw[0])

    # Layered turquoise-marine water (x=5..26, y=10..17)
    for y in range(10, 18):
        for x in range(5, 27):
            if y == 10:
                # Shimmering underside meniscus of top water surface
                col = wht[6] if x in (7, 14, 22) else (gls[6] if x % 2 == 0 else teal[5])
            elif y == 11:
                col = teal[4] if x < 17 else gls[4]
            elif y in (12, 13):
                col = teal[3] if x < 16 else gls[3]
            elif y in (14, 15):
                col = gls[3] if (x + y) % 4 != 0 else teal[2]
            else:
                col = teal[2] if x < 14 else gls[2]
            c.set(x, y, col)

    # Warm golden sandy bottom substrate (x=5..26, y=18..20)
    for x in range(5, 27):
        top_sand = crm[6] if x < 14 else crm[5]
        c.set(x, 18, top_sand if x not in (17, 18, 22) else teal[2])
        c.set(x, 19, crm[5] if x < 15 else straw[4])
        c.set(x, 20, straw[4] if x < 16 else crm[3])
    # Smooth river pebbles on sand
    c.set(10, 19, stone[3]); c.set(15, 20, stone[2]); c.set(25, 19, stone[3])

    # Underwater slate cave rock (x=17..21, y=16..19)
    c.rect(17, 17, 21, 19, stone[2])
    c.hline(18, 20, 16, stone[4])
    c.set(17, 17, stone[3])
    c.set(19, 18, stone[0]); c.set(19, 19, stone[0])  # dark cave hollow

    # Branching coral-pink & ruby reef coral (x=20..23, y=13..17)
    for cx, cy, ccol in (
        (20, 14, pnk[5]), (22, 13, pnk[5]), (23, 14, pnk[4]),
        (20, 15, pnk[4]), (21, 15, red[4]), (22, 14, pnk[4]), (22, 15, red[3]),
        (21, 16, pnk[3]), (22, 16, red[2]), (21, 17, pnk[2]),
    ):
        c.set(cx, cy, ccol)

    # Left lush green aquatic plants / Vallisneria fronds (x=6..9, y=11..18)
    for px, py, pcol in (
        (7, 11, fol[6]), (6, 12, fol[5]), (8, 12, grn[4]),
        (6, 13, grn[4]), (7, 13, fol[4]), (8, 13, grn[3]),
        (6, 14, grn[3]), (7, 14, fol[5]), (9, 14, fol[5]),
        (6, 15, fol[3]), (7, 15, grn[4]), (8, 15, grn[3]), (9, 15, grn[4]),
        (6, 16, fol[3]), (7, 16, grn[3]), (8, 16, fol[2]), (9, 16, grn[3]),
        (7, 17, fol[2]), (8, 17, grn[2]), (9, 17, fol[2]),
        (7, 18, fol[2]), (8, 18, fol[1]),
    ):
        c.set(px, py, pcol)

    # Right slender green stem plant (x=24..25, y=12..18)
    for py in range(12, 19):
        c.set(25, py, fol[5] if py < 14 else (grn[4] if py < 17 else fol[2]))
        if py in (13, 15, 17):
            c.set(24, py, grn[4] if py < 16 else grn[2])

    # Tiny rising air bubbles
    c.set(19, 15, gls[6]); c.set(18, 13, wht[6]); c.set(19, 11, gls[6])

    # 3 Colorful Tiny Fish:
    # Fish 1: Bright tangerine-orange & white clownfish swimming right (x=10..13, y=12..13)
    c.set(10, 12, org[4])            # tail fin
    c.set(11, 12, org[5])
    c.set(12, 12, wht[6])            # crisp white clownfish band
    c.set(13, 12, org[4])            # nose
    c.set(11, 13, org[3]); c.set(12, 13, org[4])

    # Fish 2: Golden-lemon tang swimming left (x=14..17, y=14..15)
    c.set(14, 14, yel[5])            # bright yellow head
    c.set(15, 14, yel[5])
    c.set(16, 14, yel[4])
    c.set(17, 14, org[4])            # warm amber tail fin
    c.set(15, 15, yel[3])

    # Fish 3: Ruby-crimson & neon-blue tetra near lower center (x=11..13, y=16)
    c.set(11, 16, red[4])
    c.set(12, 16, pnk[5])
    c.set(13, 16, blu[5])

    # Crisp diagonal front-glass reflection glints at top-left
    for gx, gy, gcol in (
        (5, 11, wht[6]), (6, 10, wht[6]),
        (5, 13, gls[6]), (6, 12, gls[6]),
    ):
        c.set(gx, gy, gcol)

    # --- Dark Walnut Wooden Cabinet Stand with Doors (x=2..29, y=21..30) ---
    c.set(2, 21, dw[0]); c.set(29, 21, dw[0])
    c.hline(3, 18, 21, cha[5])       # overhanging walnut deck molding
    c.hline(19, 28, 21, cha[4])
    c.hline(2, 29, 22, dw[0])        # crisp overhang shadow

    c.rect(3, 23, 28, 27, dw[2])
    c.vline(3, 23, 29, dw[0])
    c.vline(28, 23, 29, dw[0])
    c.vline(4, 23, 27, cha[4])
    c.vline(15, 23, 27, dw[0])       # center cabinet door seam
    c.vline(16, 23, 27, cha[3])
    c.vline(27, 23, 27, dw[3])

    # Twin recessed walnut cabinet doors (x=5..14 & x=17..26, y=23..27)
    for dx0, dx1 in ((5, 14), (17, 26)):
        c.hline(dx0, dx1, 23, dw[1])
        c.vline(dx0, 23, 27, dw[1])
        c.hline(dx0, dx1, 27, cha[4])
        c.vline(dx1, 23, 27, wood[3])
        c.rect(dx0 + 1, 24, dx1 - 1, 26, dw[3])
        c.hline(dx0 + 1, dx1 - 1, 24, wood[3])

    # Gleaming brass cabinet knobs
    c.set(13, 25, yel[5])
    c.set(18, 25, yel[4])

    c.hline(3, 28, 28, dw[0])
    c.hline(8, 23, 29, R["ink"][0])  # recessed floor gap between walnut feet

    # Sturdy walnut corner bracket feet (x=3..7 & x=24..28, y=28..30)
    c.rect(3, 28, 7, 29, dw[3])
    c.set(4, 28, cha[4])
    c.vline(3, 28, 29, dw[0]); c.vline(7, 28, 29, dw[0])
    c.hline(3, 7, 30, dw[0])

    c.rect(24, 28, 28, 29, dw[2])
    c.vline(24, 28, 29, dw[0]); c.vline(28, 28, 29, dw[0])
    c.hline(24, 28, 30, dw[0])

    # --- Floor Shadow (y=29..31 + right cast x=29..30) ---
    for y in range(29, 32):
        for x in range(3, 30):
            if y == 31 and (x < 5 or x > 28):
                continue
            c.shadow(x, y, core=(y <= 30 and 4 <= x <= 27))
    for y in range(16, 30):
        c.shadow(29, y, core=(y >= 22))
        if y >= 24:
            c.shadow(30, y, core=False)

    return c.save("ai-ogv2-fish-tank.png")


# =============================================================================
# 6. ai-ogv2-covered-furniture.png (32x32, 2x2)
# Abandoned-manor dust-sheet-draped 3/4 sofa/cabinet w/ sculpted folds & legs
# =============================================================================
def gen_covered_furniture() -> Path:
    c = Canvas(32, 32)
    kuro, ink = R["kuro"], R["ink"]
    dw, wood, cha = R["darkwood"], R["wood"], R["cha"]
    stone, crm, kin = R["stone"], R["cream"], R["kinari"]
    wht, cw = R["white"], R["coolwhite"]

    out_dk = stone[0]   # #2b203f warm dark plum-umber outline (zero #000000)
    out_md = crm[0]     # #5e4f5c muted taupe-sepia cloth contour

    # Deep recessed shadow cavity beneath the raised arches of the dust sheet (y=25..28)
    c.rect(5, 25, 25, 28, ink[0])

    # --- Peeking Dark Turned Walnut Legs at Bottom Edge (y=25..29) ---
    # Left turned walnut front leg peeking beneath arched cloth skirt (x=6..9, y=25..29)
    c.vline(6, 25, 29, dw[0])
    c.set(7, 25, wood[3]); c.set(8, 25, dw[3])
    c.set(7, 26, cha[5]);  c.set(8, 26, wood[3])
    c.set(7, 27, cha[6]);  c.set(8, 27, wood[4])
    c.set(7, 28, wood[4]); c.set(8, 28, dw[2])
    c.vline(9, 25, 29, dw[0])
    c.hline(6, 9, 29, dw[0])

    # Right turned walnut front leg peeking beneath arched cloth skirt (x=21..24, y=25..29)
    c.vline(21, 25, 29, dw[0])
    c.set(22, 25, wood[2]); c.set(23, 25, dw[2])
    c.set(22, 26, wood[4]); c.set(23, 26, wood[2])
    c.set(22, 27, cha[4]);  c.set(23, 27, dw[3])
    c.set(22, 28, wood[3]); c.set(23, 28, dw[2])
    c.vline(24, 25, 29, dw[0])
    c.hline(21, 24, 29, dw[0])

    # --- 3/4 Blocky Backrest, Armrests & Horizontal Seat Silhouette (y=2..15) ---
    # 1) High 3/4 Backrest Top Thickness (x=5..26, y=2..5)
    c.hline(11, 20, 2, out_md)
    c.hline(6, 10, 3, out_md)
    c.hline(11, 20, 3, wht[6])       # sunlit arched backrest crest under cloth
    c.hline(21, 25, 3, out_md)

    for y in (4, 5):
        c.set(5, y, out_md if y == 4 else out_dk)
        c.set(26, y, out_dk)
        for x in range(6, 26):
            if y == 4:
                col = wht[6] if x < 18 else crm[6]
            else:
                # Front-top horizontal ridge of 3/4 backrest!
                col = wht[6] if x < 16 else (crm[5] if x in (10, 21) else crm[6])
            c.set(x, y, col)

    # 2) Shaded Vertical Front Drop of Backrest (x=5..26, y=6..10) + Tuck Crease
    for y in range(6, 11):
        c.set(5, y, out_dk)
        c.set(26, y, out_dk)
        for x in range(6, 26):
            # Diagonal cloth tension folds pulling from backrest corners toward seat
            if (x - y == 1) or (x + y == 30):
                col = crm[5]         # warm sunlit fold ridge
            elif (x - y == 2) or (x + y == 29):
                col = cw[1]          # cool-slate fold crease
            elif y == 10:
                # Deep horizontal tuck shadow where backrest meets horizontal seat!
                col = cw[1] if x < 18 else wht[0]
            elif y == 6:
                col = crm[4] if x < 17 else kin[3]
            else:
                col = kin[3] if x < 15 else cw[2]
            c.set(x, y, col)

    # 3) Flanking 3/4 Blocky Armrests (left x=3..8, right x=23..28, y=8..15)
    #    + Broad Bright 3/4 Horizontal Seat/Cabinet Deck (x=9..22, y=11..15)
    c.hline(4, 7, 8, out_md)
    c.hline(24, 27, 8, out_dk)

    for y in range(9, 16):
        c.set(3, y, out_dk)
        c.set(28, y, out_dk)

        # Left 3/4 blocky armrest top (y=9..14) & front ridge
        for x in range(4, 9):
            if y == 9:
                col = wht[6] if x < 8 else out_md
            elif y == 14:
                col = wht[6]         # crisp sunlit front ridge of left armrest
            elif y == 15:
                col = crm[4]
            elif x == 8:
                col = cw[1] if y < 14 else kin[2]  # inner armrest vertical drop shadow!
            else:
                col = wht[6] if x == 4 else crm[6]
            c.set(x, y, col)

        # Right 3/4 blocky armrest top (y=9..14) & inner catch-light
        for x in range(23, 28):
            if y == 9:
                col = out_md if x == 23 else crm[5]
            elif y == 14:
                col = crm[5]         # front ridge of right armrest
            elif y == 15:
                col = kin[2]
            elif x == 23:
                col = wht[6] if y > 10 else cw[2]  # sunlit inner face of right armrest!
            else:
                col = crm[5] if x < 26 else kin[3]
            c.set(x, y, col)

        # Center horizontal 3/4 seat deck plane (x=9..22, y=11..15)
        if y >= 11:
            for x in range(9, 23):
                if y == 15:
                    # Bright sunlit front edge ridge of horizontal 3/4 seat deck!
                    col = wht[6] if x < 18 else crm[6]
                elif x == 9:
                    col = cw[2]      # cast shadow from left armrest onto seat
                elif y in (12, 13) and 12 <= x <= 19:
                    # Subtle sunken linen sag in center of horizontal seat
                    col = kin[4] if x < 16 else cw[3]
                else:
                    col = crm[6] if x < 16 else crm[5]
                c.set(x, y, col)

    # --- Sculpted Vertical & Catenary Drapery Folds on Front Skirt (y=16..27) ---
    hem_y = {
        2: 27, 3: 27, 4: 27, 5: 26,
        6: 24, 7: 24, 8: 24, 9: 25,          # arched hem revealing left walnut leg
        10: 26, 11: 26,
        12: 25, 13: 25,
        14: 26, 15: 27, 16: 27, 17: 27, 18: 26,  # heavy center catenary swag
        19: 25, 20: 25,
        21: 24, 22: 24, 23: 24, 24: 25,      # arched hem revealing right walnut leg
        25: 26, 26: 27, 27: 27, 28: 27, 29: 27,
    }

    for x in range(2, 30):
        hy = hem_y[x]
        y_start = 24 if x in (2, 29) else 16
        for y in range(y_start, hy + 1):
            if y == hy or x in (2, 29) or (x in (3, 28) and y < 24):
                c.set(x, y, out_dk)
                continue

            # Subtle woven dusty-beige salvage stripe 1px above cloth hem
            if y == hy - 1:
                c.set(x, y, crm[2] if x < 18 else cw[1])
                continue

            # Sculpted vertical pleats & catenary swag with warm-beige / cool-slate bands
            if x in (4, 5):
                col = wht[6] if (x == 4 and y < 21) else (crm[5] if x == 4 else crm[4])
            elif x == 6:
                col = kin[2]
            elif x == 7:
                col = cw[1]                  # deep cool-slate fold valley 1
            elif x in (8, 9):
                col = crm[4] if x == 9 else cw[3]
            elif x == 10:
                col = crm[5] if y < 21 else kin[3]
            elif x == 11:
                col = kin[3]
            elif x == 12:
                col = crm[2]
            elif x == 13:
                col = cw[1] if y > 17 else cw[2]  # deep cool-slate fold valley 2
            elif 14 <= x <= 18:
                # Central draped catenary swag fold
                swag = abs(x - 16) + (y - 16) // 3
                if y == 16:
                    col = kin[3]
                elif swag in (2, 3):
                    col = crm[6] if x <= 16 else crm[5]
                elif swag > 3:
                    col = kin[2]
                else:
                    col = kin[3] if x <= 16 else cw[3]
            elif x == 19:
                col = cw[2]
            elif x == 20:
                col = wht[0] if y > 18 else cw[1]  # deep cool-slate fold valley 3
            elif x in (21, 22):
                col = crm[4] if x == 21 else kin[3]
            elif x in (23, 24):
                col = kin[2] if x == 23 else cw[2]
            elif x in (25, 26):
                col = cw[2] if x == 25 else cw[1]
            else:
                col = wht[1]                 # shaded right pooled linen corner
            c.set(x, y, col)

    # Pooled trailing linen ears at bottom-left (x=3, y=25..26) & bottom-right (x=28, y=25..26)
    c.set(3, 25, crm[5]); c.set(3, 26, crm[2])
    c.set(28, 25, cw[2]); c.set(28, 26, cw[1])

    # --- Grounded Floor Shadow (y=28..31 + right cast x=29..30) ---
    for y in range(28, 32):
        for x in range(2, 31):
            if y == 31 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, core=(y <= 30 and 3 <= x <= 28))
    for y in range(18, 29):
        c.shadow(29, y, core=(y >= 23))
        if y >= 25:
            c.shadow(30, y, core=False)

    return c.save("ai-ogv2-covered-furniture.png")


def main() -> None:
    generators = [
        gen_counter_1x1,
        gen_counter_2x1,
        gen_gilded_wardrobe,
        gen_guild_lockers,
        gen_fish_tank,
        gen_covered_furniture,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)} ({Image.open(out).size})")


if __name__ == "__main__":
    main()
