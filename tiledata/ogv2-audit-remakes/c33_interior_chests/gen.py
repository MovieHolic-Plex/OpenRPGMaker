#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c33_interior_chests.

Generates 9 classic JRPG 3/4 top-down interior chests, tables & seating sprites (`atlas_biome_interior`):
  1. ai-ogv2-treasure-chest.png      (16x16, 1x1) - Domed oak & brass treasure chest
  2. ai-ogv2-treasure-chest-open.png (16x16, 1x1) - Open oak & brass chest w/ gold coins & gem glint
  3. ai-ogv2-mimic.png               (16x16, 1x1) - Ferocious gaping chest mimic w/ fangs, tongue & glowing eyes
  4. ai-ogv2-roundtable.png          (16x16, 1x1) - Circular tavern oak table w/ central pedestal & 3 splayed feet
  5. ai-ogv2-school-desk.png         (16x32, 1x2) - Academy maple student desk w/ notebook, quill, book cubby & chair
  6. ai-ogv2-theater-seat.png        (16x16, 1x1) - Plush tufted crimson velvet opera armchair w/ walnut & gold trim
  7. ai-ogv2-pew.png                 (32x32, 2x2) - Cathedral dark oak church pew w/ carved finials & crimson runner
  8. ai-ogv2-hammock.png             (32x32, 2x2) - Slung woven cream hammock between twin timber posts w/ striped pillow
  9. ai-ogv2-ship-bunk.png           (16x48, 1x3) - Nautical 3-tier sailor's wooden bunk bed w/ striped blankets & ladder

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`),
binary alpha 0 or 255 (`av=0`), and material-tinted outlines (zero `#000000` pixels).
"""
from __future__ import annotations

import json
import os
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
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. ai-ogv2-treasure-chest.png (16x16, 1x1)
# Iconic 16-bit JRPG 3/4 top-down domed oak & brass treasure chest
# =============================================================================
def gen_treasure_chest() -> Path:
    c = Canvas(16, 16)
    dw, wood, ced, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    yel, org, wht = R["yellow"], R["orange"], R["white"]

    # --- Domed Slatted Oak Lid in 3/4 Top-Down (x=1..14, y=2..8) ---
    # Rounded upper dome crown (y=2..3)
    c.hline(3, 12, 2, dw[0])  # warm dark umber top contour (zero #000000)

    c.set(2, 3, dw[0]); c.set(13, 3, dw[0])
    c.set(3, 3, yel[5])                    # left brass strap crown highlight
    c.hline(4, 8, 3, ced[6])               # sunlit upper-left oak dome crown
    c.hline(9, 11, 3, ced[5])
    c.set(12, 3, yel[4])                   # right brass strap crown

    # Curved barrel lid surface (y=4..7) with slatted wood seams & twin brass bands
    for y in range(4, 8):
        c.set(1, y, dw[0])
        c.set(14, y, dw[0])

        # Left gleaming brass corner strap (x=2..3)
        if y == 4:
            c.set(2, y, wht[6]); c.set(3, y, yel[5])  # crisp upper-left specular glint
        elif y == 5:
            c.set(2, y, yel[5]); c.set(3, y, yel[4])
        elif y == 6:
            c.set(2, y, yel[4]); c.set(3, y, yel[3])
        else:
            c.set(2, y, yel[3]); c.set(3, y, org[3])

        # Center curved oak slats (x=4..11)
        for x in range(4, 12):
            if y == 4:
                col = ced[6] if x in (5, 6, 7) else (ced[5] if x < 10 else wood[6])
            elif y == 5:
                # Subtle horizontal oak slat groove across dome
                col = wood[4] if x < 9 else wood[3]
            elif y == 6:
                col = ced[5] if x < 8 else (wood[6] if x < 10 else fw[4])
            else:
                col = wood[5] if x < 8 else wood[4]
            c.set(x, y, col)

        # Right burnished brass corner strap (x=12..13)
        if y == 4:
            c.set(12, y, yel[5]); c.set(13, y, yel[3])
        elif y in (5, 6):
            c.set(12, y, yel[4]); c.set(13, y, yel[2])
        else:
            c.set(12, y, yel[3]); c.set(13, y, yel[1])

    # Brass-trimmed overhanging lid rim (y=8) & lid closure seam (y=9)
    c.set(1, 8, dw[0]); c.set(14, 8, dw[0])
    c.set(2, 8, yel[5]); c.set(3, 8, yel[4])
    c.hline(4, 9, 8, ced[5])
    c.hline(10, 11, 8, wood[5])
    c.set(12, 8, yel[3]); c.set(13, 8, yel[2])

    c.hline(1, 14, 9, dw[0])  # deep shadow seam beneath domed lid

    # --- Lower Oak Chest Body & Twin Brass Corner Bands (x=1..14, y=10..13) ---
    for y in range(10, 13):
        c.set(1, y, dw[0]); c.set(14, y, dw[0])
        # Left brass strap + rivet
        c.set(2, y, yel[4] if y < 12 else yel[3])
        c.set(3, y, yel[5] if y == 11 else yel[3])
        # Front oak planks (with horizontal plank seam at y=11)
        for x in range(4, 12):
            if y == 10:
                col = wood[4] if x < 9 else wood[3]
            elif y == 11:
                col = dw[2] if x % 2 == 1 else wood[3]
            else:
                col = wood[5] if x < 8 else wood[3]
            c.set(x, y, col)
        # Right brass strap + rivet
        c.set(12, y, yel[4] if y == 11 else yel[2])
        c.set(13, y, yel[2] if y < 12 else yel[1])

    # Ornate Front Gold Lock Clasp Escutcheon (x=6..9, y=7..11)
    c.hline(6, 9, 7, dw[1])                # subtle umber contour above lock plate
    c.set(6, 8, yel[5]); c.set(7, 8, wht[6]); c.set(8, 8, yel[5]); c.set(9, 8, yel[3])
    c.set(6, 9, yel[4]); c.set(7, 9, dw[0]);  c.set(8, 9, dw[0]);  c.set(9, 9, yel[3])  # keyhole top
    c.set(6, 10, yel[4]); c.set(7, 10, dw[0]); c.set(8, 10, yel[4]); c.set(9, 10, yel[2])
    c.set(7, 11, yel[3]); c.set(8, 11, yel[2])                                          # shield tip

    # Warm dark umber bottom edge & sturdy corner bracket feet (y=13)
    c.hline(1, 14, 13, dw[0])
    c.set(2, 13, yel[2]); c.set(13, 13, yel[1])

    # --- Soft 2-Tone Contact Shadow (y=14..15 + right cast x=15) ---
    for x in range(2, 15):
        c.shadow(x, 14, core=(3 <= x <= 13))
    for x in range(4, 13):
        c.shadow(x, 15, core=False)
    for y in range(10, 14):
        c.shadow(15, y, core=(y >= 12))

    return c.save("ai-ogv2-treasure-chest.png")


# =============================================================================
# 2. ai-ogv2-treasure-chest-open.png (16x16, 1x1)
# Matching open chest w/ hinged lid swung back, shadowed interior, coins & gem
# =============================================================================
def gen_treasure_chest_open() -> Path:
    c = Canvas(16, 16)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    yel, org, wht = R["yellow"], R["orange"], R["white"]
    red, teal, ink = R["red"], R["teal"], R["ink"]

    # --- Hinged Lid Swung Back at Rear (x=1..14, y=1..5) ---
    c.hline(3, 12, 1, dw[0])
    c.set(2, 2, dw[0]); c.set(13, 2, dw[0])
    c.set(3, 2, yel[5])                    # top-left brass strap arch
    c.hline(4, 8, 2, ced[5])               # top edge of swung-back oak lid
    c.hline(9, 11, 2, wood[5])
    c.set(12, 2, yel[4])

    # Visible recessed underside of open lid (y=3..5)
    for y in range(3, 6):
        c.set(1, y, dw[0]); c.set(14, y, dw[0])
        c.set(2, y, yel[4] if y == 3 else yel[3])   # left brass rim
        c.set(13, y, yel[3] if y == 3 else yel[2])  # right brass rim
        for x in range(3, 13):
            if y == 3:
                col = yel[4] if x in (3, 12) else dw[1]
            elif y == 4:
                col = dw[2] if x not in (3, 12) else yel[2]
            else:
                col = dw[0]  # deep hinge crease
            c.set(x, y, col)

    # Raised brass upper latch hasp hanging from open lid center (x=7..8, y=2..4)
    c.set(7, 2, wht[6]); c.set(8, 2, yel[5])
    c.set(7, 3, yel[4]); c.set(8, 3, yel[3])

    # --- Open Chest Mouth: Shadowed Interior + Gleaming Gold Coins & Gems (y=5..8) ---
    for y in range(5, 9):
        c.set(1, y, dw[0]); c.set(14, y, dw[0])
        # Beveled oak & brass side walls of open lower box
        c.set(2, y, yel[5] if y == 8 else ced[5])
        c.set(13, y, yel[3] if y == 8 else wood[4])
        for x in range(3, 13):
            c.set(x, y, ink[0] if y <= 6 else dw[0])

    # Heaped gleaming gold coins, ruby & emerald glinting inside shadowed cavity!
    coin_pixels = (
        # Upper coin pile mound & white-hot specular sparkles
        (6, 5, yel[4]), (7, 5, yel[5]), (9, 5, yel[3]),
        (4, 6, yel[4]), (5, 6, wht[6]), (6, 6, yel[5]), (7, 6, org[4]),
        (8, 6, red[4]), (9, 6, red[5]),                # vivid crimson ruby facet!
        (10, 6, yel[5]), (11, 6, yel[3]),
        # Lower coin heap spilling to front rim (y=7..8)
        (3, 7, org[3]), (4, 7, yel[5]), (5, 7, yel[4]), (6, 7, org[4]),
        (7, 7, yel[5]), (8, 7, wht[6]),                # bright diamond/gold sparkle
        (9, 7, yel[4]), (10, 7, teal[4]), (11, 7, teal[5]), (12, 7, org[3]),  # emerald glint
        (4, 8, org[4]), (5, 8, yel[5]), (6, 8, yel[4]), (7, 8, yel[5]),
        (8, 8, org[4]), (9, 8, yel[5]), (10, 8, yel[4]), (11, 8, org[3]),
    )
    for cx, cy, ccol in coin_pixels:
        c.set(cx, cy, ccol)

    # --- Front Beveled Rim, Ornate Lock Plate & Oak Chest Base (y=9..13) ---
    c.set(1, 9, dw[0]); c.set(14, 9, dw[0])
    c.set(2, 9, yel[5]); c.set(3, 9, yel[4])
    c.hline(4, 9, 9, ced[6])               # sunlit front lip of lower box
    c.hline(10, 11, 9, ced[4])
    c.set(12, 9, yel[4]); c.set(13, 9, yel[2])

    for y in range(10, 13):
        c.set(1, y, dw[0]); c.set(14, y, dw[0])
        c.set(2, y, yel[4] if y < 12 else yel[3])
        c.set(3, y, yel[5] if y == 11 else yel[3])
        for x in range(4, 12):
            if y == 10:
                col = wood[5] if x < 9 else wood[4]
            elif y == 11:
                col = dw[2] if x % 2 == 0 else wood[3]
            else:
                col = wood[4] if x < 8 else wood[3]
            c.set(x, y, col)
        c.set(12, y, yel[4] if y == 11 else yel[2])
        c.set(13, y, yel[2] if y < 12 else yel[1])

    # Lower half of brass lock escutcheon on chest front (x=6..9, y=9..12)
    c.set(6, 9, yel[5]); c.set(7, 9, yel[4]); c.set(8, 9, yel[4]); c.set(9, 9, yel[3])
    c.set(6, 10, yel[4]); c.set(7, 10, dw[0]); c.set(8, 10, dw[0]); c.set(9, 10, yel[3])
    c.set(6, 11, yel[3]); c.set(7, 11, dw[0]); c.set(8, 11, yel[4]); c.set(9, 11, yel[2])
    c.set(7, 12, yel[3]); c.set(8, 12, yel[2])

    c.hline(1, 14, 13, dw[0])
    c.set(2, 13, yel[2]); c.set(13, 13, yel[1])

    # --- Soft 2-Tone Contact Shadow (y=14..15 + right cast x=15) ---
    for x in range(2, 15):
        c.shadow(x, 14, core=(3 <= x <= 13))
    for x in range(4, 13):
        c.shadow(x, 15, core=False)
    for y in range(9, 14):
        c.shadow(15, y, core=(y >= 12))

    return c.save("ai-ogv2-treasure-chest-open.png")


# =============================================================================
# 3. ai-ogv2-mimic.png (16x16, 1x1)
# Ferocious sprung chest mimic w/ ivory fangs, glowing amber eyes & crimson tongue
# =============================================================================
def gen_mimic() -> Path:
    c = Canvas(16, 16)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    yel, org, wht, crm = R["yellow"], R["orange"], R["white"], R["cream"]
    red, pnk, ink = R["red"], R["pink"], R["ink"]

    # --- Gaping Hinged Upper Jaw / Domed Lid Reared Back (x=1..14, y=0..5) ---
    c.hline(4, 11, 0, dw[0])
    c.hline(2, 13, 1, dw[0])
    c.set(3, 1, yel[5]); c.hline(4, 8, 1, ced[6]); c.hline(9, 11, 1, ced[5]); c.set(12, 1, yel[4])

    for y in (2, 3):
        c.set(1, y, dw[0]); c.set(14, y, dw[0])
        c.set(2, y, wht[6] if y == 2 else yel[5])
        c.set(3, y, yel[5] if y == 2 else yel[4])
        for x in range(4, 12):
            c.set(x, y, ced[5] if (y == 2 and x < 9) else wood[5])
        c.set(12, y, yel[4] if y == 2 else yel[3])
        c.set(13, y, yel[3] if y == 2 else yel[2])

    # Upper jaw brass/oak rim & fleshy crimson gum line (y=4)
    c.set(1, 4, dw[0]); c.set(14, 4, dw[0])
    c.set(2, 4, yel[4]); c.set(13, 4, yel[2])
    c.hline(3, 12, 4, red[2])
    c.set(7, 3, yel[5]); c.set(8, 3, yel[4])  # upper brass hasp

    # --- Abyssal Shadowed Maw (y=5..9, x=2..13) ---
    for y in range(5, 10):
        c.set(1, y, dw[0]); c.set(14, y, dw[0])
        c.set(2, y, red[1] if y < 8 else yel[4])
        c.set(13, y, red[0] if y < 8 else yel[2])
        for x in range(3, 13):
            c.set(x, y, ink[0] if 5 <= y <= 8 else red[0])

    # Razor-sharp ivory fangs hanging from upper rim (y=4..6)
    # 4 prominent upper fangs at x=3, x=6, x=9, x=12
    for fx, tip_y in ((3, 6), (6, 6), (9, 6), (12, 6)):
        c.set(fx, 4, crm[5])
        c.set(fx, 5, wht[6] if fx < 10 else crm[6])
        c.set(fx, tip_y, crm[4])

    # Twin eerie glowing amber/yellow eyes peering from inside the dark maw!
    # Left eye (x=4..5, y=6..7) & Right eye (x=10..11, y=6..7)
    c.set(4, 6, org[4]); c.set(5, 6, yel[5])
    c.set(4, 7, yel[5]); c.set(5, 7, wht[6])  # piercing hot yellow-white glare!

    c.set(10, 6, yel[5]); c.set(11, 6, org[4])
    c.set(10, 7, wht[6]); c.set(11, 7, yel[5])

    # --- Lower Chest Box & Upward-Pointing Ivory Fangs (y=9..13) ---
    for y in range(10, 13):
        c.set(1, y, dw[0]); c.set(14, y, dw[0])
        c.set(2, y, yel[4] if y < 12 else yel[3])
        c.set(3, y, yel[5] if y == 11 else yel[3])
        for x in range(4, 12):
            c.set(x, y, wood[5] if (y == 10 and x < 9) else (wood[3] if y == 11 else wood[4]))
        c.set(12, y, yel[4] if y == 11 else yel[2])
        c.set(13, y, yel[2] if y < 12 else yel[1])

    # Lower jaw rim & sharp upward ivory fangs at x=4, x=11 (flanking tongue!)
    c.set(3, 9, ced[5]); c.set(12, 9, wood[4])
    c.set(4, 9, crm[5]); c.set(4, 8, wht[6])     # sharp lower-left fang
    c.set(5, 9, crm[4])
    c.set(11, 9, crm[5]); c.set(11, 8, crm[6])   # sharp lower-right fang
    c.set(10, 9, red[2])

    c.hline(1, 14, 13, dw[0])
    c.set(2, 13, yel[2]); c.set(13, 13, yel[1])

    # --- Vivid Crimson Lolling Tongue Spilling Out Over Front Clasp (x=6..10, y=8..14) ---
    # Dark crimson-plum contour around protruding tongue so it pops off oak & brass
    c.set(5, 10, red[0]); c.set(5, 11, red[0]); c.set(6, 12, red[0]); c.set(6, 13, red[0])
    c.set(10, 10, red[0]); c.set(11, 11, red[0]); c.set(11, 12, red[0]); c.set(10, 13, red[0])
    c.hline(7, 9, 14, red[0])

    # Wet glossy crimson & pink tongue body with center groove & curling tip
    tongue_px = (
        (6, 8, red[2]), (7, 8, red[3]), (8, 8, red[2]), (9, 8, red[3]),
        (6, 9, red[3]), (7, 9, red[4]), (8, 9, red[2]), (9, 9, red[3]),
        (6, 10, red[4]), (7, 10, pnk[4]), (8, 10, red[2]), (9, 10, red[4]),
        (6, 11, red[3]), (7, 11, pnk[5]), (8, 11, red[3]), (9, 11, red[4]), (10, 11, red[3]),
        (7, 12, red[4]), (8, 12, pnk[4]), (9, 12, red[4]), (10, 12, red[2]),
        (7, 13, red[3]), (8, 13, red[4]), (9, 13, red[3]),
    )
    for tx, ty, tcol in tongue_px:
        c.set(tx, ty, tcol)

    # --- Soft 2-Tone Contact Shadow (y=14..15 + right cast x=15) ---
    for x in range(2, 15):
        c.shadow(x, 14, core=(3 <= x <= 13))
    for x in range(4, 13):
        c.shadow(x, 15, core=False)
    for y in range(10, 14):
        c.shadow(15, y, core=(y >= 12))

    return c.save("ai-ogv2-mimic.png")


# =============================================================================
# 4. ai-ogv2-roundtable.png (16x16, 1x1)
# Crisp 3/4 top-down circular tavern oak table w/ central pedestal & 3 splayed feet
# =============================================================================
def gen_roundtable() -> Path:
    c = Canvas(16, 16)
    dw, wood, ced, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]

    # --- Ground Shadow & 3 Splayed Pedestal Feet Drawn First / Beneath Top ---
    # Central turned oak pedestal column (x=6..9, y=10..13)
    c.rect(6, 10, 9, 13, wood[3])
    c.vline(6, 10, 13, dw[0])
    c.vline(9, 10, 13, dw[0])
    c.vline(7, 10, 12, ced[4])   # sunlit left side of turned column
    c.set(7, 11, wood[5])
    c.vline(8, 10, 12, wood[3])  # shaded right side of column
    c.hline(7, 8, 10, dw[1])     # deep under-tabletop shadow collar

    # Left splayed foot (x=3..6, y=12..14)
    c.set(4, 12, dw[0]); c.set(5, 12, ced[4])
    c.set(3, 13, dw[0]); c.set(4, 13, ced[5]); c.set(5, 13, wood[4]); c.set(6, 13, dw[0])
    c.hline(3, 5, 14, dw[0])

    # Right splayed foot (x=9..12, y=12..14)
    c.set(10, 12, wood[4]); c.set(11, 12, dw[0])
    c.set(9, 13, dw[0]); c.set(10, 13, wood[4]); c.set(11, 13, wood[3]); c.set(12, 13, dw[0])
    c.hline(10, 12, 14, dw[0])

    # Front-center splayed foot (x=6..9, y=13..15)
    c.set(6, 14, dw[0]); c.set(7, 14, ced[5]); c.set(8, 14, wood[4]); c.set(9, 14, dw[0])
    c.hline(7, 8, 15, dw[0])

    # --- Foreshortened 3/4 Oval Plank Tabletop (x=1..14, y=1..9) + Beveled Lip (y=8..10) ---
    # Exact pixel-clean oval spans (x0, x1) per row y=1..9:
    oval_spans = {
        1: (5, 10),
        2: (3, 12),
        3: (2, 13),
        4: (1, 14),
        5: (1, 14),
        6: (1, 14),
        7: (2, 13),
        8: (3, 12),
        9: (5, 10),
    }

    # Paint 2px beveled vertical oak tabletop rim/apron underneath the front half (y=6..11)
    for y in (5, 6, 7, 8, 9):
        x0, x1 = oval_spans[y]
        for dy in (1, 2):
            ry = y + dy
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or dy == 2:
                    c.set(x, ry, dw[0])
                else:
                    c.set(x, ry, wood[4] if x < 8 else wood[2])

    # Paint crisp 3/4 top surface planks & beveled edge highlight on top
    for y, (x0, x1) in oval_spans.items():
        for x in range(x0, x1 + 1):
            is_outline = (
                y == 1
                or x in (x0, x1)
                or (y == 2 and x in (3, 4, 11, 12))
                or (y == 3 and x in (2, 13))
            )
            if is_outline:
                c.set(x, y, dw[0])
                continue

            # Front sunlit bullnose rim along bottom curve of tabletop!
            is_front_bevel = (
                (y == 9 and 5 <= x <= 10)
                or (y == 8 and x in (3, 4, 11, 12))
                or (y == 7 and x in (2, 13))
            )
            if is_front_bevel:
                c.set(x, y, ced[6] if x < 9 else ced[5])
                continue

            # Horizontal oak plank seams at y=4 and y=6
            if y in (4, 6):
                col = wood[4] if x < 9 else wood[3]
            elif (x, y) in ((5, 3), (6, 3), (4, 5), (5, 5), (7, 7)):
                col = ced[6]  # sunlit upper-left varnish sheen
            elif (x, y) == (10, 5):
                col = fw[3]   # subtle warm oak grain knot
            else:
                col = ced[5] if (x + y < 13) else (wood[6] if x < 10 else ced[4])
            c.set(x, y, col)

    # Restore clean dark umber outer edge at bottom of tabletop lip (y=8..11)
    c.set(1, 7, dw[0]); c.set(14, 7, dw[0])
    c.set(2, 9, dw[0]); c.set(13, 9, dw[0])
    c.hline(3, 4, 10, dw[0]); c.hline(11, 12, 10, dw[0])
    c.hline(5, 10, 11, dw[0])

    # --- Soft Circular Floor Shadow Under Table & Splayed Feet (y=12..15) ---
    for y in range(12, 16):
        for x in range(3, 14):
            if y == 12 and (x < 5 or x > 11):
                continue
            if y == 15 and (x < 5 or x > 11):
                continue
            c.shadow(x, y, core=(y <= 14 and 5 <= x <= 10))

    return c.save("ai-ogv2-roundtable.png")


# =============================================================================
# 5. ai-ogv2-school-desk.png (16x32, 1x2)
# Academy 3/4 wooden student desk + matching chair, notebook, quill & book cubby
# =============================================================================
def gen_school_desk() -> Path:
    c = Canvas(16, 32)
    dw, wood, ced, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    kuro, steel = R["kuro"], R["steel"]
    crm, wht, ink = R["cream"], R["white"], R["ink"]
    red, blu, nav, grn, yel = R["red"], R["blue"], R["navy"], R["green"], R["yellow"]

    # --- 1) Matching Academy Chair Tucked Behind Desk (x=3..12, y=2..8) ---
    # Curved warm maple chair backrest rail (y=2..5)
    c.hline(4, 11, 2, dw[0])
    c.set(3, 3, dw[0]); c.set(12, 3, dw[0])
    c.hline(4, 9, 3, ced[6])          # sunlit maple backrest top bevel
    c.hline(10, 11, 3, ced[5])

    for y in (4, 5):
        c.set(3, y, dw[0]); c.set(12, y, dw[0])
        for x in range(4, 12):
            c.set(x, y, ced[5] if (y == 4 and x < 9) else fw[4])
    c.hline(4, 11, 6, dw[0])

    # Slim dark-steel chair backrest uprights & peeking chair seat cushion (y=6..8)
    c.set(4, 6, kuro[1]); c.set(4, 7, steel[3])
    c.set(11, 6, kuro[1]); c.set(11, 7, kuro[2])
    c.hline(5, 10, 7, wood[3])        # peeking tucked maple chair seat

    # --- 2) Sloped/Flat Warm Maple Tabletop in 3/4 View (x=1..14, y=8..17 = 10px) ---
    c.hline(2, 13, 8, dw[0])
    for y in range(9, 17):
        c.set(1, y, dw[0])
        c.set(14, y, dw[0])
        for x in range(2, 14):
            if y == 9:
                # Top maple lip + sunken pencil groove (x=4..11)
                col = wood[3] if 4 <= x <= 11 else ced[6]
            elif y == 16:
                # Bright sunlit front bullnose bevel of maple desk!
                col = ced[6] if x < 10 else ced[5]
            else:
                col = ced[5] if (x + y < 21) else (ced[4] if x < 11 else fw[4])
            c.set(x, y, col)

    # Front overhanging maple desk edge thickness (y=17)
    c.set(1, 17, dw[0]); c.set(14, 17, dw[0])
    c.hline(2, 9, 17, fw[4])
    c.hline(10, 13, 17, wood[4])

    # Open Academy Notebook on Tabletop (x=3..10, y=10..15)
    c.hline(4, 10, 15, wood[3])       # notebook contact shadow on maple
    c.rect(3, 10, 10, 14, nav[2])     # navy notebook cover border
    c.rect(4, 10, 6, 13, wht[6])      # sunlit left page
    c.rect(8, 10, 9, 13, crm[6])      # shaded right page
    c.vline(7, 10, 13, crm[2])        # center notebook binding crease
    c.hline(4, 5, 11, ink[2])         # tiny academy notes
    c.hline(4, 5, 13, ink[2])
    c.set(8, 11, red[3])              # red grading mark / diagram header
    c.set(8, 13, ink[2])

    # Brass-ferrule Pencil / Feather Quill on Right of Tabletop (x=11..12, y=10..14)
    c.set(12, 10, wht[6])             # feather tip / eraser
    c.set(12, 11, crm[6])
    c.set(12, 12, yel[5])             # golden pencil shaft / brass quill barrel
    c.set(11, 13, yel[4])
    c.set(11, 14, ink[1])             # graphite / ink nib tip

    # --- 3) Open Under-Desk Book Cubby Shelf w/ Stacked Books (x=2..13, y=18..22) ---
    c.hline(2, 13, 18, dw[0])         # crisp shadow under tabletop overhang
    c.rect(3, 19, 12, 21, ink[0])     # deep shadowed cubby interior

    # Colorful stacked textbooks & rolled scroll peeking inside cubby (y=19..21):
    # Crimson spell/history tome on left (x=4..6)
    c.hline(4, 6, 19, red[3])
    c.hline(4, 6, 20, crm[6])         # white page fore-edge!
    c.hline(4, 6, 21, red[2])
    # Cobalt & emerald stacked notebooks in middle-right (x=7..11)
    c.hline(7, 9, 20, blu[4])
    c.hline(7, 9, 21, crm[5])
    c.set(10, 20, grn[4]); c.set(11, 20, yel[4])
    c.set(10, 21, grn[3]); c.set(11, 21, crm[5])

    # Cubby bottom wooden/steel shelf rail (y=22)
    c.hline(3, 9, 22, ced[4])
    c.hline(10, 12, 22, wood[4])
    c.hline(3, 12, 23, dw[0])

    # --- 4) Slim Tubular Steel & Oak Desk Legs + Peeking Chair Legs (y=18..29) ---
    # Peeking rear/under-desk chair legs in recessed shadow (x=5, x=10, y=24..26)
    c.vline(5, 24, 26, dw[2]); c.set(5, 27, kuro[0])
    c.vline(10, 24, 26, dw[2]); c.set(10, 27, kuro[0])

    # Left desk leg assembly (x=2..3, y=18..29)
    for y in range(18, 29):
        c.set(2, y, kuro[0])
        c.set(3, y, steel[4] if y < 24 else steel[3])
    c.set(3, 28, yel[4])              # brass foot glide
    c.hline(2, 3, 29, kuro[0])

    # Right desk leg assembly (x=12..13, y=18..29)
    for y in range(18, 29):
        c.set(12, y, steel[3] if y < 24 else kuro[3])
        c.set(13, y, kuro[0])
    c.set(12, 28, yel[3])             # brass foot glide
    c.hline(12, 13, 29, kuro[0])

    # --- 5) Grounded Contact Shadow (y=27..30 + right cast x=14) ---
    for y in range(27, 31):
        for x in range(2, 15):
            if y == 27 and (x < 4 or x > 11):
                continue
            if y == 30 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, core=(y <= 29 and 3 <= x <= 13))
    for y in range(24, 29):
        c.shadow(14, y, core=(y >= 27))

    return c.save("ai-ogv2-school-desk.png")


# =============================================================================
# 6. ai-ogv2-theater-seat.png (16x16, 1x1)
# Plush 3/4 top-down crimson velvet opera armchair w/ walnut armrests & gold tacks
# =============================================================================
def gen_theater_seat() -> Path:
    c = Canvas(16, 16)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    red, aka, mpl = R["red"], R["aka"], R["maple"]
    yel, kuro, ink = R["yellow"], R["kuro"], R["ink"]

    # --- Curved Upright Walnut Crest & Tufted Crimson Velvet Backrest (x=2..13, y=1..8) ---
    c.hline(5, 10, 1, dw[0])
    c.hline(3, 4, 2, dw[0]); c.hline(11, 12, 2, dw[0])
    # Carved walnut crown rail with tiny gold medallion (y=2)
    c.hline(5, 10, 2, ced[4])
    c.set(7, 2, yel[5]); c.set(8, 2, yel[4])

    for y in range(3, 8):
        c.set(2, y, dw[0])
        c.set(13, y, dw[0])
        # Walnut backrest side frame stiles (x=3, x=12)
        c.set(3, y, wood[5] if y < 6 else wood[4])
        c.set(12, y, wood[3])
        # Plush diamond-tufted crimson velvet backrest (x=4..11)
        for x in range(4, 12):
            if y == 3:
                col = red[4] if x < 9 else red[3]
            elif (x, y) in ((6, 5), (9, 5)):
                col = mpl[1]          # deep button-tuft dimple!
            elif (x, y) in ((5, 4), (6, 4), (8, 4)):
                col = aka[5]          # plush velvet puff highlight
            elif y == 7:
                col = red[1]          # deep tuck crease where backrest meets seat
            else:
                col = red[3] if x < 9 else red[2]
            c.set(x, y, col)

    # --- Carved Walnut 3/4 Armrests (x=1..3 & x=12..14, y=6..12) w/ Gold Trim Tacks ---
    c.hline(1, 3, 6, dw[0]); c.hline(12, 14, 6, dw[0])
    for y in range(7, 13):
        c.set(1, y, dw[0]); c.set(14, y, dw[0])
        # Left carved walnut armrest (3/4 top surface y=7..9, front scroll y=10..12)
        if y <= 9:
            c.set(2, y, ced[5]); c.set(3, y, wood[5])
        elif y == 10:
            c.set(2, y, yel[5]); c.set(3, y, wood[4])  # gleaming gold tack on scroll!
        else:
            c.set(2, y, wood[4]); c.set(3, y, dw[2])

        # Right carved walnut armrest
        if y <= 9:
            c.set(12, y, wood[5]); c.set(13, y, wood[4])
        elif y == 10:
            c.set(12, y, wood[3]); c.set(13, y, yel[4])  # gold tack on right scroll!
        else:
            c.set(12, y, dw[2]); c.set(13, y, wood[2])

    # --- Plush Curved Crimson Velvet 3/4 Seat Cushion (x=4..11, y=8..12) ---
    for y in range(8, 12):
        for x in range(4, 12):
            if y == 8:
                col = red[3] if x < 9 else red[2]
            elif y == 9:
                col = aka[5] if x in (5, 6, 7) else (red[4] if x < 10 else red[3])
            elif y == 10:
                # Rounded plush front velvet bullnose!
                col = red[4] if x < 9 else red[3]
            else:
                col = red[2] if x < 9 else red[1]
            c.set(x, y, col)

    # Carved walnut & gold-tacked scalloped front apron (x=4..11, y=12)
    for x in range(4, 12):
        c.set(x, 12, yel[4] if x in (5, 8, 10) else wood[3])

    # --- Cast-Iron / Walnut Stanchion Feet & Recessed Under-Seat Shadow (y=13..14) ---
    c.hline(4, 11, 13, ink[0])        # dark recessed under-seat shadow
    c.rect(2, 13, 3, 13, wood[3]); c.set(1, 13, dw[0]); c.set(4, 13, dw[0])
    c.hline(1, 4, 14, dw[0])

    c.rect(12, 13, 13, 13, wood[2]); c.set(11, 13, dw[0]); c.set(14, 13, dw[0])
    c.hline(11, 14, 14, dw[0])

    # --- Grounded Floor Shadow (y=14..15 + right cast x=15) ---
    for x in range(2, 15):
        c.shadow(x, 14, core=(4 <= x <= 12))
    for x in range(3, 14):
        c.shadow(x, 15, core=False)
    for y in range(11, 14):
        c.shadow(15, y, core=(y >= 12))

    return c.save("ai-ogv2-theater-seat.png")


# =============================================================================
# 7. ai-ogv2-pew.png (32x32, 2x2)
# Cathedral 3/4 top-down dark oak church pew w/ carved finials & crimson runner
# =============================================================================
def gen_pew() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    red, aka, mpl = R["red"], R["aka"], R["maple"]
    yel, ink = R["yellow"], R["ink"]

    # --- 1) Wide Dark-Oak Backrest Rail & Fielded Gothic Panels (x=4..27, y=6..15) ---
    # 3/4 Molded Oak Crest Rail (y=6..8)
    c.hline(4, 27, 6, dw[0])
    c.hline(4, 19, 7, ced[5])         # sunlit top bevel of dark-oak backrest
    c.hline(20, 27, 7, wood[6])
    c.hline(4, 18, 8, wood[5])        # front bullnose of crest rail
    c.hline(19, 27, 8, wood[4])
    c.hline(4, 27, 9, dw[0])          # deep overhang shadow under crest rail

    # Vertical gothic wainscoting: 4 recessed dark-oak panels across x=4..27, y=10..15
    c.rect(4, 10, 27, 15, wood[3])
    for px0, px1 in ((5, 9), (11, 15), (16, 20), (22, 26)):
        c.hline(px0, px1, 10, dw[1])  # gothic arch / recessed top shadow
        c.vline(px0, 10, 14, dw[2])
        c.vline(px1, 10, 14, wood[4])
        c.hline(px0, px1, 14, wood[4])
        c.rect(px0 + 1, 11, px1 - 1, 13, dw[3])
        # Subtle gothic pointed arch highlight at top center of each panel
        mx = (px0 + px1) // 2
        c.set(mx, 11, wood[4])

    # Vertical stiles between panels (x=10, x=15..16, x=21)
    for sx in (4, 10, 15, 21, 27):
        c.vline(sx, 10, 15, wood[4] if sx < 20 else wood[3])
    c.hline(4, 27, 15, dw[1])         # deep crease where backrest meets seat

    # --- 2) Cushioned Crimson/Burgundy Seat Runner Viewed from Above (x=4..27, y=16..22) ---
    # Rear oak seat border (y=16)
    c.hline(4, 27, 16, dw[2])

    # Plush burgundy/crimson velvet seat cushion runner (x=5..26, y=17..20)
    for y in range(17, 21):
        c.set(4, y, wood[4])          # oak seat edge left
        c.set(27, y, wood[3])         # oak seat edge right
        for x in range(5, 27):
            # Gold-threaded ecclesiastical braid trim at left & right runner ends!
            if x in (5, 26):
                col = yel[4] if (x == 5 and y < 20) else yel[3]
            elif y == 17:
                col = red[2] if x < 18 else red[1]
            elif (x in (9, 14, 18, 23)) and y == 18:
                col = mpl[1]          # tufted crimson velvet button dimple!
            elif (x in (8, 13, 17, 22)) and y == 18:
                col = aka[5]          # plush sunlit puff beside button
            elif y == 19:
                col = red[4] if x < 19 else red[3]  # sunlit velvet crown
            else:
                col = red[3] if x < 17 else red[2]
            c.set(x, y, col)

    # Polished overhanging dark-oak front seat bullnose (y=21..22)
    c.hline(4, 18, 21, ced[5])
    c.hline(19, 27, 21, wood[6])
    c.hline(4, 17, 22, wood[4])
    c.hline(18, 27, 22, wood[3])
    c.hline(4, 27, 23, dw[0])         # crisp shadow directly beneath seat overhang

    # --- 3) Carved Under-Seat Apron, Center Trestle Leg & Shadow Cavity (y=24..28) ---
    c.hline(5, 26, 24, dw[2])
    # Deep cathedral floor shadow cavity beneath pew bench (x=5..26, y=25..28)
    c.rect(5, 25, 26, 28, ink[0])

    # Sturdy central dark-oak support trestle leg (x=14..17, y=24..28)
    c.vline(14, 24, 28, dw[0])
    c.vline(15, 24, 27, wood[4])
    c.vline(16, 24, 27, dw[3])
    c.vline(17, 24, 28, dw[0])
    c.hline(14, 17, 28, dw[0])

    # --- 4) Sturdy Carved Oak End Stanchions w/ Gothic Finials (x=1..4 & x=27..30) ---
    # Left end panel & carved gothic trefoil finial (x=1..4, y=4..29)
    c.hline(2, 3, 4, dw[0])
    c.set(1, 5, dw[0]); c.set(2, 5, ced[6]); c.set(3, 5, wood[5]); c.set(4, 5, dw[0])
    c.set(2, 6, wood[5]); c.set(3, 6, wood[4])
    for y in range(7, 14):
        c.set(1, y, dw[0])
        c.set(2, y, ced[5] if y < 10 else wood[5])
        c.set(3, y, wood[4])
        c.set(4, y, dw[0])

    # Left 3/4 scrolled armrest top & gothic side standard (x=1..4, y=14..29)
    for y in range(14, 29):
        c.set(1, y, dw[0])
        c.set(4, y, dw[0])
        if y == 14:
            c.set(2, y, ced[6]); c.set(3, y, ced[5])     # sunlit armrest top scroll
        elif 15 <= y <= 19:
            c.set(2, y, ced[5]); c.set(3, y, wood[5])    # 3/4 armrest top plane
        elif y == 20:
            c.set(2, y, yel[5]); c.set(3, y, ced[5])     # subtle brass corner stud
        elif 21 <= y <= 26:
            c.set(2, y, wood[4]); c.set(3, y, dw[3])     # carved vertical stanchion
        else:
            c.set(2, y, ced[4]); c.set(3, y, wood[4])    # stepped oak plinth foot
    c.hline(1, 4, 29, dw[0])

    # Right end panel & carved gothic trefoil finial (x=27..30, y=4..29)
    c.hline(28, 29, 4, dw[0])
    c.set(27, 5, dw[0]); c.set(28, 5, ced[5]); c.set(29, 5, wood[4]); c.set(30, 5, dw[0])
    c.set(28, 6, wood[4]); c.set(29, 6, wood[3])
    for y in range(7, 14):
        c.set(27, y, dw[0])
        c.set(28, y, wood[5] if y < 10 else wood[4])
        c.set(29, y, wood[3])
        c.set(30, y, dw[0])

    # Right 3/4 scrolled armrest top & gothic side standard (x=27..30, y=14..29)
    for y in range(14, 29):
        c.set(27, y, dw[0])
        c.set(30, y, dw[0])
        if y == 14:
            c.set(28, y, ced[5]); c.set(29, y, wood[5])
        elif 15 <= y <= 19:
            c.set(28, y, wood[6]); c.set(29, y, wood[4])
        elif y == 20:
            c.set(28, y, wood[5]); c.set(29, y, yel[4])
        elif 21 <= y <= 26:
            c.set(28, y, dw[3]); c.set(29, y, dw[2])
        else:
            c.set(28, y, wood[4]); c.set(29, y, wood[3])
    c.hline(27, 30, 29, dw[0])

    # --- 5) Grounded Cathedral Floor Shadow (y=28..30 + right cast x=31) ---
    for y in range(28, 31):
        for x in range(2, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, core=(y <= 29 and 3 <= x <= 29))
    for y in range(20, 30):
        c.shadow(31, y, core=(y >= 25))

    return c.save("ai-ogv2-pew.png")


# =============================================================================
# 8. ai-ogv2-hammock.png (32x32, 2x2)
# Ship-cabin / lodge 3/4 slung canvas hammock between twin timber posts + pillow
# =============================================================================
def gen_hammock() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced, soil = R["darkwood"], R["wood"], R["cedar"], R["soil"]
    crm, kin, wht, cw = R["cream"], R["kinari"], R["white"], R["coolwhite"]
    straw, blu, nav, red = R["straw"], R["blue"], R["navy"], R["red"]
    kuro, steel, yel = R["kuro"], R["steel"], R["yellow"]

    # --- 1) Cast Floor Shadow Underneath Suspended Hammock First (y=24..29) ---
    # Separated below the hanging hammock belly (y=21) so the sling clearly floats!
    for x in range(2, 31):
        if x <= 6 or x >= 25:
            # Post base contact shadows
            c.shadow(x, 26, core=(2 <= x <= 5 or 26 <= x <= 29))
            c.shadow(x, 27, core=False)
        else:
            # Curved catenary shadow cast onto cabin floorboards beneath sling
            sag = (4 - abs(x - 15.5) / 3.0)
            sy0 = int(round(25 + (1 if sag < 2.0 else 0)))
            sy1 = int(round(27 + (1 if sag > 2.2 else 0)))
            for sy in range(sy0, sy1 + 1):
                c.shadow(x, sy, core=(sy < sy1 and 9 <= x <= 22))

    # --- 2) Twin Sturdy Timber Posts w/ 3/4 End-Grain Tops (x=1..5 & x=26..30, y=4..26) ---
    for px0 in (1, 26):
        is_left = (px0 == 1)
        # 3/4 Square Timber Post Top Cap (y=4..6) showing warm concentric end-grain!
        c.hline(px0, px0 + 4, 4, dw[0])
        for y in (5, 6):
            c.set(px0, y, dw[0]); c.set(px0 + 4, y, dw[0])
            c.set(px0 + 1, y, ced[6] if is_left else ced[5])
            c.set(px0 + 2, y, wood[5] if y == 5 else ced[5])
            c.set(px0 + 3, y, ced[5] if is_left else wood[5])
        c.hline(px0, px0 + 4, 7, dw[1])

        # Vertical timber post column (y=8..25)
        for y in range(8, 26):
            c.set(px0, y, dw[0]); c.set(px0 + 4, y, dw[0])
            c.set(px0 + 1, y, ced[4] if is_left else wood[5])
            c.set(px0 + 2, y, wood[4])
            c.set(px0 + 3, y, wood[3] if is_left else wood[2])

        # Iron & brass floor mounting collar at post base (y=24..26)
        c.set(px0 + 1, 24, steel[4]); c.set(px0 + 2, 24, kuro[3]); c.set(px0 + 3, 24, kuro[2])
        c.set(px0 + 2, 25, yel[4])    # brass bolt head
        c.hline(px0, px0 + 4, 26, dw[0])

        # Heavy twisted hemp rope lashing wrapped around upper post (y=9..11)
        for ry in (9, 10, 11):
            c.set(px0, ry, soil[0]); c.set(px0 + 4, ry, soil[0])
            c.set(px0 + 1, ry, straw[5] if ry == 9 else straw[4])
            c.set(px0 + 2, ry, straw[3] if ry == 10 else straw[4])
            c.set(px0 + 3, ry, straw[2])

    # --- 3) Taut Hemp Suspension Ropes & Wooden Spreader Bars (x=5..9 & x=22..26) ---
    # Iron hitch rings on inner post faces
    c.set(5, 10, steel[5]); c.set(26, 10, steel[4])

    # Left fanning hemp cords (x=5..8, y=10..15) + hardwood spreader bar (x=8, y=9..16)
    for rx, ry, rcol in (
        (5, 11, straw[4]), (6, 10, straw[5]), (6, 12, straw[4]), (6, 13, straw[3]),
        (7, 10, straw[5]), (7, 12, straw[4]), (7, 14, straw[3]), (7, 15, straw[2]),
    ):
        c.set(rx, ry, rcol)
    c.vline(8, 9, 16, dw[0])
    c.vline(9, 10, 16, ced[5])

    # Right fanning hemp cords (x=23..26, y=10..15) + hardwood spreader bar (x=22..23)
    for rx, ry, rcol in (
        (26, 11, straw[3]), (25, 10, straw[4]), (25, 12, straw[3]), (25, 13, straw[2]),
        (24, 10, straw[4]), (24, 12, straw[3]), (24, 14, straw[2]), (24, 15, straw[1]),
    ):
        c.set(rx, ry, rcol)
    c.vline(22, 10, 16, wood[5])
    c.vline(23, 9, 16, dw[0])

    # --- 4) Curved Cream Woven Canvas Hammock Sling w/ Sagging Folds (x=9..22, y=10..21) ---
    # Catenary top & bottom curves across x=9..22
    top_curve = {
        9: 10, 10: 10, 11: 11, 12: 11, 13: 12, 14: 12, 15: 12,
        16: 12, 17: 12, 18: 12, 19: 11, 20: 11, 21: 10, 22: 10,
    }
    bot_curve = {
        9: 17, 10: 18, 11: 19, 12: 20, 13: 20, 14: 21, 15: 21,
        16: 21, 17: 21, 18: 20, 19: 20, 20: 19, 21: 18, 22: 17,
    }

    for x in range(9, 23):
        yt = top_curve[x]
        yb = bot_curve[x]
        for y in range(yt, yb + 1):
            if y == yt:
                # Warm taupe-umber rear rim contour
                col = crm[0] if 11 <= x <= 20 else dw[0]
            elif y == yb:
                # Warm dark umber bottom belly contour + tiny rope fringe knots
                col = straw[3] if (x in (12, 14, 17, 19)) else soil[0]
            elif y == yt + 1:
                # Sunlit far canvas edge + crimson woven nautical selvage stripe
                col = red[3] if (y == yt + 1 and x % 2 == 0 and 11 <= x <= 20) else wht[6]
            elif y == yb - 1:
                # Shaded rounded canvas under-belly below front rolled lip
                col = crm[2] if x < 17 else crm[1]
            elif y == yb - 2:
                # Bright sunlit front rolled canvas lip curving across 3/4 view!
                col = wht[6] if x < 17 else crm[6]
            else:
                # Concave woven cream interior with curved longitudinal sag folds!
                fold_row = y - yt
                if fold_row == 3:
                    col = crm[3] if x < 18 else kin[2]   # central catenary sag crease!
                elif fold_row == 5:
                    col = kin[3]                         # secondary woven fold shadow
                else:
                    col = crm[6] if (x + y < 31) else crm[5]
            c.set(x, y, col)

    # --- 5) Plump Nautical Striped Pillow at Left Head of Hammock (x=10..14, y=10..15) ---
    c.hline(10, 13, 10, crm[0])       # warm pillow top contour
    c.set(9, 11, crm[0]); c.set(14, 11, crm[1])
    c.set(9, 14, crm[0]); c.set(14, 14, crm[2])
    c.hline(10, 13, 15, crm[2])       # soft cast crease onto hammock cloth

    for py in range(11, 15):
        for px in range(10, 14):
            if px in (11, 13):
                # Crisp cobalt/navy nautical pillow stripes!
                col = blu[4] if py < 13 else nav[3]
            else:
                col = wht[6] if py < 13 else crm[6]
            c.set(px, py, col)

    return c.save("ai-ogv2-hammock.png")


# =============================================================================
# 9. ai-ogv2-ship-bunk.png (16x48, 1x3)
# Nautical 3/4 top-down 3-tier sailor's wooden bunk bed w/ striped blankets & ladder
# =============================================================================
def gen_ship_bunk() -> Path:
    c = Canvas(16, 48)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    crm, wht, cw = R["cream"], R["white"], R["coolwhite"]
    blu, nav = R["blue"], R["navy"]
    yel, ink = R["yellow"], R["ink"]

    def paint_sailor_bedding(y0: int, y1: int, sunlit: bool) -> None:
        """Paint 3/4 horizontal mattress, plump pillow & navy/cream striped sailor blanket."""
        for y in range(y0, y1 + 1):
            for x in range(3, 13):
                # Left plump cream sailor pillow (x=3..6)
                if 3 <= x <= 6 and y0 + 1 <= y <= y1 - 1:
                    if x == 5:
                        # Nautical navy stripe across pillow
                        col = blu[3] if sunlit else nav[3]
                    elif y == y0 + 1 and x < 6:
                        col = wht[6] if sunlit else crm[6]
                    elif y == y1 - 1 or x == 6:
                        col = crm[4] if sunlit else crm[3]
                    else:
                        col = crm[6] if sunlit else crm[5]
                # Crisp white folded sheet turn-down (x=7)
                elif x == 7:
                    col = (wht[6] if y < y1 else cw[3]) if sunlit else (cw[4] if y < y1 else cw[2])
                # Navy & cream striped sailor wool blanket (x=8..12)
                else:
                    is_stripe = (x in (9, 11))
                    if y == y0 and not sunlit:
                        # Deep alcove shadow cast from bunk tier above!
                        col = nav[0] if not is_stripe else cw[1]
                    elif is_stripe:
                        col = (crm[6] if y < y1 else crm[4]) if sunlit else (crm[5] if y > y0 + 1 else crm[3])
                    else:
                        if sunlit:
                            col = blu[3] if (y in (y0 + 1, y0 + 2) and x < 11) else (nav[3] if y < y1 else nav[2])
                        else:
                            col = nav[3] if y >= y1 - 1 else (nav[2] if y > y0 + 1 else nav[1])
                c.set(x, y, col)

    # --- Outer Heavy Ship-Timber Corner Posts (x=1..2 Left & x=13..14 Right, y=2..44) ---
    for y in range(2, 45):
        c.set(1, y, dw[0]); c.set(14, y, dw[0])
        c.set(2, y, ced[5] if y < 14 else wood[5])
        c.set(13, y, wood[4] if y < 14 else wood[3])

    # --- TIER 3 (Top Bunk, y=1..15): Full 3/4 Top-Down Canopy Rim & Visible Bedding! ---
    # Rear wooden headboard & brass ship corner brackets (y=1..3)
    c.hline(2, 13, 1, dw[0])
    c.set(2, 2, yel[5]); c.set(3, 2, yel[4])          # rear-left brass bracket
    c.hline(4, 11, 2, ced[6])                         # sunlit rear rail top bevel
    c.set(12, 2, yel[4]); c.set(13, 2, yel[3])        # rear-right brass bracket
    c.hline(3, 12, 3, wood[4])                        # inner face of rear headboard

    # Full 8px-deep 3/4 top bunk bedding surface (y=4..11) — cures flat-front defect!
    paint_sailor_bedding(4, 11, sunlit=True)

    # Front 3/4 post end-grain caps (y=11) + overhanging wooden safety rail (y=12..14)
    c.set(2, 11, yel[5]); c.set(13, 11, yel[4])       # front post brass corner caps
    c.hline(3, 10, 12, ced[6])                        # sunlit top lip of upper bunk rail
    c.hline(11, 12, 12, ced[5])
    c.hline(2, 13, 13, wood[5])
    c.set(4, 13, yel[4])                              # brass bolt rivet
    c.hline(2, 13, 14, wood[3])
    c.hline(2, 13, 15, dw[0])                         # deep overhang shadow under Tier 3

    # --- TIER 2 (Middle Bunk, y=16..28): Recessed Alcove Depth + Striped Bedding ---
    c.hline(3, 12, 16, ink[0])                        # deep alcove shadow under Tier 3
    c.hline(3, 12, 17, dw[0])
    paint_sailor_bedding(18, 24, sunlit=False)        # 7px-deep recessed middle bunk!

    # Middle bunk heavy timber side rail (y=25..27)
    c.hline(2, 10, 25, ced[5])                        # sunlit rail top lip
    c.hline(11, 13, 25, wood[5])
    c.hline(2, 13, 26, wood[4])
    c.set(2, 26, yel[4]); c.set(4, 26, yel[3])        # brass ship fittings
    c.hline(2, 13, 27, wood[3])
    c.hline(2, 13, 28, dw[0])                         # deep overhang shadow under Tier 2

    # --- TIER 1 (Lower Bunk, y=29..44): Recessed Alcove + Under-Bunk Locker Drawer ---
    c.hline(3, 12, 29, ink[0])
    c.hline(3, 12, 30, dw[0])
    paint_sailor_bedding(31, 37, sunlit=False)        # 7px-deep recessed lower bunk!

    # Lower bunk timber rail & stowed sea-locker drawer base (y=38..42)
    c.hline(2, 10, 38, ced[5])
    c.hline(11, 13, 38, wood[5])
    c.rect(3, 39, 9, 41, dw[3])                       # recessed under-bunk locker drawer
    c.hline(3, 9, 39, dw[1])
    c.hline(3, 9, 41, wood[4])
    c.set(5, 40, yel[5]); c.set(6, 40, yel[4])        # gleaming brass drawer pull!
    c.hline(2, 13, 42, dw[0])

    # Recessed cabin floor shadow gap (x=4..11, y=43..44) & sturdy corner post feet
    c.rect(4, 43, 11, 44, ink[0])
    c.rect(1, 43, 3, 44, dw[0]); c.set(2, 43, wood[4])
    c.rect(12, 43, 14, 44, dw[0]); c.set(13, 43, wood[3])

    # --- Side Wooden Bunk Ladder Mounted on Front-Right (x=9..12, y=12..42) ---
    # Crisp vertical cedar ladder stiles (x=9 and x=12) + dark umber contour edges
    for y in range(12, 43):
        c.set(9, y, ced[6] if y < 26 else ced[5])     # sunlit left ladder rail
        c.set(12, y, wood[6] if y < 26 else ced[4])   # right ladder rail
        # Subtle dark separation edge on outer/inner rail pixels where not on rungs
        if y not in (12, 13, 25, 26, 38):
            c.set(8, y, dw[0] if c.get(8, y) != CLEAR else dw[0])

    # Brass hook clasps securing ladder top to Tier 3 rail (y=12)
    c.set(9, 12, yel[5]); c.set(12, 12, yel[4])

    # 7 horizontal wooden ladder rungs (y=16, 20, 24, 28, 32, 36, 40)
    for ry in (16, 20, 24, 28, 32, 36, 40):
        c.hline(10, 11, ry, ced[6])                   # sunlit top face of wooden rung
        c.hline(10, 11, ry + 1, dw[1])                # crisp rung underside shadow

    c.set(9, 43, dw[0]); c.set(12, 43, dw[0])         # ladder feet grounded at y=43

    # --- Grounded Floor Contact Shadow (y=44..46 + right cast x=14..15) ---
    for y in range(44, 47):
        for x in range(2, 15):
            if y == 46 and (x < 3 or x > 13):
                continue
            c.shadow(x, y, core=(y <= 45 and 3 <= x <= 13))
    for y in range(34, 46):
        c.shadow(15, y, core=(y >= 40))

    return c.save("ai-ogv2-ship-bunk.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    generators = [
        gen_treasure_chest,
        gen_treasure_chest_open,
        gen_mimic,
        gen_roundtable,
        gen_school_desk,
        gen_theater_seat,
        gen_pew,
        gen_hammock,
        gen_ship_bunk,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)} ({Image.open(out).size})")


if __name__ == "__main__":
    main()
