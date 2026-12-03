#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c23_interior_beds_cages.

Generates 6 classic JRPG fantasy interior 3/4 top-down sprites (`atlas_biome_interior`):
  1. ai-ogv2-double-bed-blue.png   (32x48, 2x3) - Carved warm-oak royal-blue quilted double bed
  2. ai-ogv2-double-bed-green.png  (32x48, 2x3) - Carved walnut forest-emerald quilted double bed
  3. ai-ogv2-elven-bed.png         (16x48, 1x3) - Pale silver-birch & gold leaf elven single bed
  4. ai-ogv2-beast-cage.png        (32x32, 2x2) - Heavy wrought-iron 3/4 beast cage with straw & bone
  5. ai-ogv2-dark-altar.png        (32x32, 2x2) - Gothic obsidian stone altar with crimson cloth, skull & candelabras
  6. ai-ogv2-healing-machine.png   (32x32, 2x2) - 3/4 party/monster recovery console with 6 glowing orbs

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
            self.px[x, y] = R["ink"][0] if core else R["asphalt"][0]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. ai-ogv2-double-bed-blue.png (32x48, 2x3)
# Carved warm-oak 3/4 double bed with cream pillows & sapphire/royal-blue quilt
# =============================================================================
def gen_double_bed_blue() -> Path:
    c = Canvas(32, 48)
    wood, ced, dw = R["wood"], R["cedar"], R["darkwood"]
    crm, kin, wht, cw = R["cream"], R["kinari"], R["white"], R["coolwhite"]
    blu, nav = R["blue"], R["navy"]
    yel, ink = R["yellow"], R["ink"]

    # --- Ground Contact & Under-Bed Drop Shadow (y=42..47, right edge x=29..30) ---
    for y in range(43, 47):
        for x in range(2, 31):
            if y == 46 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, core=(y <= 45 and 4 <= x <= 28))
    for y in range(11, 44):
        c.shadow(29, y, core=(y >= 18))
        if y >= 22:
            c.shadow(30, y, core=False)

    # Deep recessed shadow cavity directly beneath footboard rail (x=5..26, y=43..45)
    c.rect(5, 43, 26, 45, ink[0])
    c.hline(5, 26, 43, dw[0])

    # --- Carved Warm-Oak Headboard & Turned Corner Posts (x=2..29, y=1..13) ---
    # Stepped carved crest rail with visible 3/4 top ledge (x=5..26, y=2..5)
    c.hline(10, 21, 1, wood[0])
    c.hline(9, 22, 2, wood[0])
    c.hline(10, 21, 2, ced[6])  # sunlit crest top ledge
    c.hline(5, 26, 3, wood[0])
    c.hline(6, 25, 3, ced[5])   # sunlit main headboard top ledge
    c.hline(10, 18, 3, ced[6])
    c.hline(5, 26, 4, wood[4])  # front cornice molding
    c.hline(5, 26, 5, wood[1])  # under-ledge shadow groove

    # Headboard vertical panel body (x=5..26, y=6..12)
    c.rect(5, 6, 26, 12, wood[3])
    # Center carved oak stile (x=15..16) with warm gold/oak diamond rosette
    c.vline(15, 4, 11, ced[4])
    c.vline(16, 4, 11, wood[2])
    c.set(15, 3, yel[4]); c.set(16, 3, yel[3])
    c.set(15, 4, yel[5]); c.set(16, 4, yel[2])

    # Twin recessed fielded oak panels (left x=6..13, right x=18..25, y=6..10)
    for px0, px1 in ((6, 13), (18, 25)):
        c.hline(px0, px1, 6, wood[1])
        c.vline(px0, 6, 10, wood[1])
        c.hline(px0, px1, 10, ced[4])
        c.vline(px1, 6, 10, ced[3])
        c.rect(px0 + 1, 7, px1 - 1, 9, wood[4] if px0 == 6 else wood[3])
        c.hline(px0 + 1, px1 - 1, 7, ced[4] if px0 == 6 else wood[4])

    # Left & Right Headboard Posts with Acorn Finials (x=2..4 & x=27..29, y=1..14)
    for px, is_left in ((2, True), (27, False)):
        # Turned acorn finial (y=1..4)
        c.set(px + 1, 1, wood[0])
        c.hline(px, px + 2, 2, wood[0])
        c.set(px + 1, 2, ced[6] if is_left else ced[5])
        c.set(px, 3, wood[1] if not is_left else wood[3])
        c.set(px + 1, 3, ced[5] if is_left else ced[4])
        c.set(px + 2, 3, wood[1])
        c.hline(px, px + 2, 4, wood[1])
        c.set(px + 1, 4, wood[4])
        # Sturdy square post shaft (y=5..14)
        for y in range(5, 15):
            c.set(px, y, wood[0] if is_left else wood[2])
            c.set(px + 1, y, ced[5] if is_left else wood[4])
            c.set(px + 2, y, wood[2] if is_left else wood[0])

    # Side wooden bed-frame rails visible along upper sheet region (y=12..18)
    for y in range(12, 19):
        c.set(2, y, wood[0])
        c.set(3, y, wood[4])
        c.set(28, y, wood[2])
        c.set(29, y, wood[0])

    # --- Upper Mattress Linen Sheet & Two Plump Cream Pillows (x=4..27, y=9..18) ---
    for y in range(11, 19):
        for x in range(4, 28):
            c.set(x, y, crm[5] if x < 17 else crm[4])
    c.hline(4, 27, 11, crm[2])  # shadow tucked against headboard

    # Left Pillow (x=5..14, y=9..15) & Right Pillow (x=17..26, y=9..15)
    for px0, px1 in ((5, 14), (17, 26)):
        # Soft cast shadow of pillow onto bottom sheet (y=16) & right edge
        c.hline(px0 + 1, px1, 16, crm[2])
        c.vline(px1 + 1 if px1 < 26 else px1, 11, 15, crm[2])
        for y in range(9, 16):
            for x in range(px0, px1 + 1):
                if y in (9, 15) and x in (px0, px1):
                    continue  # rounded plump corners
                if y == 9:
                    c.set(x, y, crm[1])
                elif y == 15:
                    c.set(x, y, kin[0])
                elif x == px0:
                    c.set(x, y, crm[2] if y < 13 else crm[1])
                elif x == px1:
                    c.set(x, y, kin[0])
                elif y == 10:
                    c.set(x, y, wht[6] if x < px0 + 6 else crm[6])
                elif y == 14:
                    c.set(x, y, crm[3] if x > px0 + 4 else crm[4])
                else:
                    # Gentle sleeping dimple crease in center of each pillow
                    is_crease = (y == 12 and px0 + 3 <= x <= px1 - 3)
                    if is_crease:
                        c.set(x, y, crm[4] if x < px0 + 5 else kin[2])
                    elif y == 11 and px0 + 2 <= x <= px1 - 3:
                        c.set(x, y, wht[6] if px0 == 5 else crm[6])
                    else:
                        c.set(x, y, crm[6] if (x - px0 + y - 9) < 7 else crm[5])

    # --- Folded Cream/Ivory Top Sheet Cuff (x=3..28, y=17..20) ---
    c.hline(4, 27, 17, crm[2])  # crisp top fold edge
    for y in range(18, 21):
        c.set(2, y, cw[0])
        c.set(29, y, nav[0])
        for x in range(3, 29):
            if x == 3:
                c.set(x, y, crm[4])
            elif x == 28:
                c.set(x, y, crm[2])
            elif y == 18:
                c.set(x, y, wht[6] if x < 19 else crm[6])
            elif y == 19:
                c.set(x, y, crm[6] if x < 16 else crm[5])
            else:
                # Subtle scalloped cuff bottom highlight
                c.set(x, y, crm[4] if (x % 4 == 0) else crm[5])
    # Soft cuff overlap shadow onto blue quilt at y=21
    c.hline(3, 28, 21, blu[1])

    # --- Sapphire / Royal-Blue Quilted Blanket (x=2..29, y=21..37) ---
    for y in range(21, 37):
        # Tinted deep-indigo side outlines (zero #000000!)
        c.set(2, y, nav[0] if y > 26 else blu[1])
        c.set(29, y, nav[0])
        for x in range(3, 29):
            if y == 21:
                # Shadow right under folded cream sheet cuff
                c.set(x, y, blu[2] if x < 14 else blu[1])
                continue
            if y in (22, 23):
                # Light sky-sapphire highlight band across upper puff of blanket!
                if x == 3:
                    c.set(x, y, blu[3])
                elif x == 28:
                    c.set(x, y, blu[1])
                else:
                    c.set(x, y, blu[5] if (y == 22 and x < 20) else (blu[4] if x < 24 else blu[3]))
                continue
            if y == 33:
                # Decorative woven sky-blue & pale-gold trim band near foot of duvet
                if x in (3, 28):
                    c.set(x, y, blu[1])
                else:
                    c.set(x, y, yel[4] if (x % 4 == 1) else (blu[5] if x < 18 else blu[4]))
                continue
            if y == 34:
                c.set(x, y, nav[2] if x > 20 else blu[2])
                continue
            if y >= 35:
                # Plump rounded 3/4 tuck of duvet behind wooden footboard
                c.set(x, y, blu[2] if (y == 35 and x < 18) else blu[1])
                continue

            # Classic JRPG diamond-quilted royal-blue body (y=24..32) with soft 3D folds
            if x == 3:
                c.set(x, y, blu[3] if y < 30 else blu[2])
                continue
            if x == 28:
                c.set(x, y, blu[1] if y < 29 else nav[1])
                continue

            # Diamond quilting seams every 6px
            d_seam = ((x + y) % 6 == 0) or ((x - y) % 6 == 0)
            # Soft diagonal fabric fold ridge
            fold_ridge = (31 <= (x + y) <= 33) or (41 <= (x + y) <= 42)
            lit_zone = (x * 0.6 + (y - 22) * 0.9) < 11.5
            shd_zone = (x > 22) or (y > 30 and x > 16)

            if d_seam:
                col = blu[2] if lit_zone else blu[1]
            elif fold_ridge and not shd_zone:
                col = blu[5] if x < 12 else blu[4]
            elif lit_zone:
                col = blu[4]
            elif shd_zone:
                col = blu[2] if (x + y) % 2 == 0 else nav[2]
            else:
                col = blu[3]
            c.set(x, y, col)

        # Tiny pale-sky stitch tuft intersections on quilt
        for qx in range(6, 26, 6):
            if (qx + y) % 6 == 0 and 24 <= y <= 31:
                c.set(qx, y, blu[5] if qx < 18 else blu[4])

    # --- Tucked Warm-Oak Footboard & Corner Posts (x=2..29, y=34..45) ---
    # Footboard 3/4 top rail (x=5..26, y=36..37)
    c.hline(5, 26, 35, wood[0])  # crisp line separating tucked blue quilt from footboard top
    c.hline(5, 26, 36, ced[6])   # bright sunlit 3/4 top surface of footboard!
    c.hline(19, 26, 36, ced[5])
    c.hline(5, 26, 37, wood[4])  # front upper bevel

    # Footboard vertical fielded panel apron (x=5..26, y=38..42)
    c.rect(5, 38, 26, 42, wood[3])
    c.vline(15, 37, 42, ced[4])
    c.vline(16, 37, 42, wood[2])
    for px0, px1 in ((6, 13), (18, 25)):
        c.hline(px0, px1, 38, wood[1])
        c.vline(px0, 38, 41, wood[1])
        c.rect(px0 + 1, 39, px1 - 1, 40, wood[4] if px0 == 6 else wood[3])
        c.hline(px0, px1, 41, ced[4] if px0 == 6 else wood[4])
    c.hline(5, 26, 42, wood[1])
    c.hline(5, 26, 43, wood[0])  # bottom edge of footboard apron above floor gap

    # Left & Right Footboard Posts & Grounded Wooden Legs (x=2..4 & x=27..29, y=34..45)
    for px, is_left in ((2, True), (27, False)):
        # Turned post finial rising slightly above footboard rail (y=34..36)
        c.set(px + 1, 34, wood[0])
        c.hline(px, px + 2, 35, wood[0])
        c.set(px + 1, 35, ced[6] if is_left else ced[5])
        c.set(px, 36, wood[2] if is_left else wood[1])
        c.set(px + 1, 36, ced[5] if is_left else ced[4])
        c.set(px + 2, 36, wood[1])
        # Post leg down to floor (y=37..45)
        for y in range(37, 45):
            c.set(px, y, wood[0] if is_left else wood[1])
            c.set(px + 1, y, ced[5] if (is_left and y < 43) else wood[3])
            c.set(px + 2, y, wood[2] if is_left else wood[0])
        c.hline(px, px + 2, 45, wood[0])

    return c.save("ai-ogv2-double-bed-blue.png")


# =============================================================================
# 2. ai-ogv2-double-bed-green.png (32x48, 2x3)
# Rich walnut 3/4 double bed with forest/emerald quilted duvet & brass finials
# =============================================================================
def gen_double_bed_green() -> Path:
    c = Canvas(32, 48)
    dw, cha, wood, ced = R["darkwood"], R["cha"], R["wood"], R["cedar"]
    crm, kin, wht = R["cream"], R["kinari"], R["white"]
    grn, fol, mid = R["green"], R["foliage"], R["midori"]
    yel, ink = R["yellow"], R["ink"]

    # --- Ground Contact & Under-Bed Drop Shadow ---
    for y in range(43, 47):
        for x in range(2, 31):
            if y == 46 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, core=(y <= 45 and 4 <= x <= 28))
    for y in range(11, 44):
        c.shadow(29, y, core=(y >= 18))
        if y >= 22:
            c.shadow(30, y, core=False)

    c.rect(5, 43, 26, 45, ink[0])
    c.hline(5, 26, 43, dw[0])

    # --- Carved Rich Walnut Headboard with 3-Bay Arch & Brass Finials (x=2..29, y=1..13) ---
    # Gently arched walnut crown (y=1..5)
    c.hline(11, 20, 1, dw[0])
    c.hline(8, 23, 2, dw[0])
    c.hline(11, 20, 2, cha[6])
    c.hline(5, 26, 3, dw[0])
    c.hline(6, 25, 3, cha[5])     # sunlit walnut 3/4 top ledge
    c.hline(9, 19, 3, cha[6])
    c.hline(5, 26, 4, cha[3])     # molded walnut cornice
    c.hline(5, 26, 5, dw[1])

    # 3 Carved Walnut Panels across headboard (left 6..10, center 13..18, right 21..25)
    c.rect(5, 6, 26, 12, dw[3])
    for sx in (11, 19):
        c.vline(sx, 5, 11, cha[4])
        c.vline(sx + 1, 5, 11, dw[2])
    for px0, px1 in ((6, 10), (13, 18), (21, 25)):
        c.hline(px0, px1, 6, dw[1])
        c.vline(px0, 6, 10, dw[1])
        c.hline(px0, px1, 10, cha[4])
        c.rect(px0 + 1, 7, px1 - 1, 9, cha[3] if px0 < 20 else dw[3])
        c.hline(px0 + 1, px1 - 1, 7, cha[4] if px0 < 20 else cha[3])
    # Carved golden trefoil/fleur inlay in center walnut panel
    c.set(15, 7, yel[5]); c.set(16, 7, yel[4])
    c.set(15, 8, yel[3]); c.set(16, 8, yel[3])

    # Left & Right Walnut Posts with Stepped Brass-Tipped Finials (x=2..4 & x=27..29, y=1..14)
    for px, is_left in ((2, True), (27, False)):
        c.set(px + 1, 1, yel[5] if is_left else yel[4])  # gleaming brass finial tip
        c.hline(px, px + 2, 2, dw[0])
        c.set(px + 1, 2, yel[3])
        c.set(px, 3, dw[2] if is_left else dw[1])
        c.set(px + 1, 3, cha[6] if is_left else cha[5])
        c.set(px + 2, 3, dw[1])
        c.hline(px, px + 2, 4, dw[1])
        c.set(px + 1, 4, cha[4])
        for y in range(5, 15):
            c.set(px, y, dw[0] if is_left else dw[2])
            c.set(px + 1, y, cha[5] if is_left else cha[3])
            c.set(px + 2, y, dw[2] if is_left else dw[0])

    # Walnut side rails (y=12..18)
    for y in range(12, 19):
        c.set(2, y, dw[0])
        c.set(3, y, cha[3])
        c.set(28, y, dw[2])
        c.set(29, y, dw[0])

    # --- Warm Ivory Bottom Sheet & Plump Pillows with Sage Piping (x=4..27, y=9..18) ---
    for y in range(11, 19):
        for x in range(4, 28):
            c.set(x, y, crm[5] if x < 17 else crm[4])
    c.hline(4, 27, 11, crm[2])

    for px0, px1 in ((5, 14), (17, 26)):
        c.hline(px0 + 1, px1, 16, crm[2])
        c.vline(px1 + 1 if px1 < 26 else px1, 11, 15, crm[2])
        for y in range(9, 16):
            for x in range(px0, px1 + 1):
                if y in (9, 15) and x in (px0, px1):
                    continue
                if y == 9:
                    c.set(x, y, mid[3])  # subtle sage-piped pillow rim
                elif y == 15:
                    c.set(x, y, kin[0])
                elif x == px0:
                    c.set(x, y, mid[4] if y < 13 else crm[1])
                elif x == px1:
                    c.set(x, y, kin[0])
                elif y == 10:
                    c.set(x, y, wht[6] if x < px0 + 6 else crm[6])
                elif y == 14:
                    c.set(x, y, crm[3] if x > px0 + 4 else crm[4])
                else:
                    is_crease = (y == 12 and px0 + 3 <= x <= px1 - 3)
                    if is_crease:
                        c.set(x, y, crm[3] if x >= px0 + 5 else crm[4])
                    elif y == 11 and px0 + 2 <= x <= px1 - 3:
                        c.set(x, y, wht[6] if px0 == 5 else crm[6])
                    else:
                        c.set(x, y, crm[6] if (x - px0 + y - 9) < 7 else crm[5])

    # --- Cream Folded Sheet Cuff with Warm Gold-Stitch Trim (x=3..28, y=17..20) ---
    c.hline(4, 27, 17, crm[2])
    for y in range(18, 21):
        c.set(2, y, grn[0])
        c.set(29, y, grn[0])
        for x in range(3, 29):
            if x == 3:
                c.set(x, y, crm[4])
            elif x == 28:
                c.set(x, y, crm[2])
            elif y == 18:
                c.set(x, y, wht[6] if x < 19 else crm[6])
            elif y == 19:
                c.set(x, y, crm[5] if x >= 17 else crm[6])
            else:
                # Delicate warm-gold running stitch along folded cuff edge
                c.set(x, y, yel[3] if (x % 3 == 0) else crm[4])
    c.hline(3, 28, 21, grn[1])

    # --- Forest / Emerald-Green Quilted Duvet (x=2..29, y=21..37) ---
    for y in range(21, 37):
        # Tinted deep pine-emerald side outlines (zero #000000!)
        c.set(2, y, fol[0] if y > 26 else grn[1])
        c.set(29, y, grn[0])
        for x in range(3, 29):
            if y == 21:
                c.set(x, y, grn[2] if x < 14 else grn[1])
                continue
            if y in (22, 23):
                # Sunlit mint-emerald puff band below sheet fold
                if x == 3:
                    c.set(x, y, grn[3])
                elif x == 28:
                    c.set(x, y, grn[1])
                else:
                    c.set(x, y, grn[5] if (y == 22 and x < 18) else (grn[4] if x < 23 else grn[3]))
                continue
            if y == 33:
                # Woven gold-and-sage tapestry stripe near foot of duvet
                if x in (3, 28):
                    c.set(x, y, grn[1])
                else:
                    c.set(x, y, yel[4] if (x % 3 == 1) else (grn[5] if x < 16 else mid[5]))
                continue
            if y == 34:
                c.set(x, y, grn[2] if x < 18 else grn[1])
                continue
            if y >= 35:
                c.set(x, y, grn[2] if (y == 35 and x < 17) else grn[1])
                continue

            if x == 3:
                c.set(x, y, grn[3] if y < 30 else grn[2])
                continue
            if x == 28:
                c.set(x, y, grn[1] if y < 29 else fol[0])
                continue

            # Square/box-baffle emerald quilting + organic diagonal drape folds
            baffle_v = (x in (8, 14, 20, 25))
            baffle_h = (y in (26, 30))
            fold_ridge = (30 <= (x + y) <= 32) or (39 <= (x + y) <= 41)
            lit_zone = (x * 0.6 + (y - 22) * 0.9) < 11.2
            shd_zone = (x > 22) or (y > 30 and x > 16)

            if baffle_v or baffle_h:
                col = grn[2] if lit_zone else grn[1]
            elif fold_ridge and not shd_zone:
                col = grn[5] if x < 11 else grn[4]
            elif lit_zone:
                col = grn[4]
            elif shd_zone:
                col = grn[2] if (x + y) % 2 == 0 else fol[2]
            else:
                col = grn[3]
            c.set(x, y, col)

    # Tiny warm-gold quilt corner tufts at baffle intersections
    for qx in (8, 14, 20):
        for qy in (26, 30):
            c.set(qx, qy, yel[4] if qx < 18 else yel[3])

    # --- Walnut Footboard, Brass Finials & Grounded Legs (x=2..29, y=34..45) ---
    c.hline(5, 26, 35, dw[0])
    c.hline(5, 26, 36, cha[6])   # sunlit walnut 3/4 footboard top
    c.hline(19, 26, 36, cha[5])
    c.hline(5, 26, 37, cha[3])

    c.rect(5, 38, 26, 42, dw[3])
    for sx in (11, 19):
        c.vline(sx, 37, 42, cha[4])
        c.vline(sx + 1, 37, 42, dw[2])
    for px0, px1 in ((6, 10), (13, 18), (21, 25)):
        c.hline(px0, px1, 38, dw[1])
        c.rect(px0 + 1, 39, px1 - 1, 40, cha[3] if px0 < 20 else dw[3])
        c.hline(px0, px1, 41, cha[4] if px0 < 20 else cha[3])
    c.hline(5, 26, 42, dw[1])
    c.hline(5, 26, 43, dw[0])

    for px, is_left in ((2, True), (27, False)):
        c.set(px + 1, 34, yel[5] if is_left else yel[4])
        c.hline(px, px + 2, 35, dw[0])
        c.set(px + 1, 35, yel[3])
        c.set(px, 36, dw[2] if is_left else dw[1])
        c.set(px + 1, 36, cha[5] if is_left else cha[4])
        c.set(px + 2, 36, dw[1])
        for y in range(37, 45):
            c.set(px, y, dw[0] if is_left else dw[1])
            c.set(px + 1, y, cha[4] if (is_left and y < 43) else dw[3])
            c.set(px + 2, y, dw[2] if is_left else dw[0])
        c.hline(px, px + 2, 45, dw[0])

    return c.save("ai-ogv2-double-bed-green.png")


# =============================================================================
# 3. ai-ogv2-elven-bed.png (16x48, 1x3)
# Narrow silver-birch elven bed with gold leaf motif, white silk pillow & teal quilt
# =============================================================================
def gen_elven_bed() -> Path:
    c = Canvas(16, 48)
    crm, kin, stn = R["cream"], R["kinari"], R["stone"]
    wht, cw = R["white"], R["coolwhite"]
    tel, mid = R["teal"], R["midori"]
    yel, ink = R["yellow"], R["ink"]

    # --- Ground Contact Shadow (y=43..47, right edge x=14..15) ---
    for y in range(43, 47):
        for x in range(1, 16):
            if y == 46 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, core=(y <= 45 and 2 <= x <= 13))
    for y in range(14, 44):
        c.shadow(14, y, core=(y >= 20))
        if y >= 24:
            c.shadow(15, y, core=False)

    # Arched under-bed shadow cavity beneath curved elven footboard (x=3..11, y=43..45)
    c.rect(3, 43, 11, 45, ink[0])

    # --- Pale Silver-Birch Curving Headboard with Golden Leaf Motif (x=1..13, y=1..13) ---
    # Sweeping gothic-elven arched crest (y=1..5)
    c.hline(6, 8, 1, crm[0])
    c.hline(4, 10, 2, crm[0])
    c.hline(6, 8, 2, wht[6])      # sunlit silver-birch apex
    c.hline(3, 11, 3, crm[0])
    c.hline(4, 10, 3, crm[6])     # 3/4 arched birch top rim
    c.set(7, 3, yel[5])           # golden crown bud

    # Tall slender curving silver-birch corner posts with leaf-tip finials (x=1..2 & x=12..13)
    for px, is_left in ((1, True), (12, False)):
        c.set(px + (0 if is_left else 1), 2, yel[4])  # golden leaf-bud finial tip
        c.set(px, 3, crm[0] if is_left else crm[4])
        c.set(px + 1, 3, wht[6] if is_left else crm[0])
        for y in range(4, 15):
            c.set(px, y, crm[0] if is_left else crm[3])
            c.set(px + 1, y, crm[6] if is_left else crm[0])

    # Birch headboard inner arch panel (x=3..11, y=4..11)
    for y in range(4, 12):
        for x in range(3, 12):
            if y == 4:
                c.set(x, y, crm[4] if x < 9 else crm[3])
            elif x in (3, 11):
                c.set(x, y, crm[3] if x == 3 else crm[2])
            else:
                c.set(x, y, crm[5] if (x + y) < 14 else crm[4])

    # Inlaid Golden Elven Leaf & Vine Filigree on headboard center (x=5..9, y=5..9)
    leaf_pixels = [
        (7, 5, yel[5]),
        (6, 6, yel[5]), (7, 6, yel[4]), (8, 6, yel[4]),
        (5, 7, yel[4]), (6, 7, yel[3]), (7, 7, yel[5]), (8, 7, yel[3]), (9, 7, yel[2]),
        (6, 8, yel[3]), (7, 8, yel[4]), (8, 8, yel[2]),
        (4, 8, yel[3]), (10, 8, yel[2]),  # delicate side vine curls
        (7, 9, yel[3]),
    ]
    for lx, ly, lcol in leaf_pixels:
        c.set(lx, ly, lcol)

    # --- Crisp White Silk Pillow & Pearl Sheet (x=2..12, y=10..20) ---
    # Exposed silver-white silk sheet around pillow (y=11..18)
    for y in range(11, 19):
        c.set(1, y, crm[0])
        c.set(2, y, crm[5])
        c.set(12, y, crm[3])
        c.set(13, y, crm[0])
        for x in range(3, 12):
            c.set(x, y, cw[5] if x < 8 else cw[4])

    # Plump White Silk Pillow (x=3..11, y=10..15)
    c.hline(4, 11, 16, cw[2])  # soft pillow shadow on silk sheet
    for y in range(10, 16):
        for x in range(3, 12):
            if y in (10, 15) and x in (3, 11):
                continue
            if y == 10:
                c.set(x, y, cw[2])
            elif y == 15:
                c.set(x, y, cw[1])
            elif x == 3:
                c.set(x, y, cw[3])
            elif x == 11:
                c.set(x, y, cw[1])
            elif y == 11:
                c.set(x, y, wht[6])
            elif y == 14:
                c.set(x, y, cw[4] if x < 8 else cw[3])
            else:
                # Subtle silk sheen & center sleep dimple
                c.set(x, y, cw[4] if (y == 13 and 6 <= x <= 8) else (wht[6] if x < 8 else wht[5]))
    # Tiny golden silk corner tassels on pillow
    c.set(3, 11, yel[4]); c.set(11, 11, yel[3])

    # Turned-down white silk sheet cuff with gold embroidery border (y=17..20, x=2..12)
    c.hline(3, 11, 17, cw[2])
    for x in range(2, 13):
        c.set(x, 18, wht[6] if x < 9 else wht[5])
        c.set(x, 19, wht[5] if x < 8 else cw[4])
        # Fine gold embroidered cuff trim at y=20
        c.set(x, 20, yel[4] if (x % 2 == 0) else yel[3])
    c.set(1, 18, cw[1]); c.set(1, 19, cw[1]); c.set(1, 20, tel[0])
    c.set(13, 18, cw[0]); c.set(13, 19, cw[0]); c.set(13, 20, tel[0])

    # --- Teal / Sage-Emerald Draped Elven Quilt with Gold Leaf Embroidery (x=1..13, y=21..37) ---
    for y in range(21, 38):
        # Tinted deep teal-jade outlines (zero #000000!)
        c.set(1, y, tel[1] if y < 30 else tel[0])
        c.set(13, y, tel[0])
        for x in range(2, 13):
            if y == 21:
                c.set(x, y, tel[2] if x < 8 else tel[1])
                continue
            if y in (22, 23):
                # Luminous seafoam-teal silk puff below gold cuff
                c.set(x, y, tel[5] if (y == 22 and 3 <= x <= 8) else (tel[4] if x < 10 else tel[3]))
                continue
            if y == 34:
                # Gold-embroidered hem border near foot
                c.set(x, y, yel[4] if (x % 2 == 1 and 3 <= x <= 11) else tel[2])
                continue
            if y >= 35:
                c.set(x, y, tel[2] if (y == 35 and x < 8) else tel[1])
                continue

            if x == 2:
                c.set(x, y, tel[4] if y < 29 else tel[3])
                continue
            if x == 12:
                c.set(x, y, tel[1])
                continue

            # Flowing elven diagonal leaf-drape silk shading (teal + sage midori)
            drape = (x + y) % 5
            lit = (x <= 6 and y <= 29)
            shd = (x >= 10 or y >= 31)
            if lit:
                col = tel[5] if drape == 0 else (tel[4] if drape != 3 else mid[5])
            elif shd:
                col = tel[2] if drape in (0, 1) else tel[1]
            else:
                col = tel[3] if drape != 2 else mid[4]
            c.set(x, y, col)

    # Subtle golden leaf-scroll embroidery motif down center of teal quilt (x=6..8, y=25..32)
    quilt_gold = [
        (7, 25, yel[5]),
        (6, 26, yel[4]), (8, 26, yel[3]),
        (7, 27, yel[4]),
        (5, 28, yel[4]), (7, 28, yel[5]), (9, 28, yel[3]),
        (6, 29, yel[3]), (8, 29, yel[3]),
        (7, 30, yel[4]),
        (6, 31, yel[4]), (8, 31, yel[2]),
        (7, 32, yel[3]),
    ]
    for gx, gy, gcol in quilt_gold:
        c.set(gx, gy, gcol)

    # --- Curved Slender Silver-Birch Footboard & Cabriole Legs (x=1..13, y=35..45) ---
    # Gently arched 3/4 birch footboard rail (y=36..38)
    c.hline(3, 11, 35, crm[0])
    c.hline(5, 9, 36, wht[6])     # raised center arch highlight
    c.hline(3, 4, 36, crm[5])
    c.hline(10, 11, 36, crm[4])
    c.hline(2, 12, 37, crm[5])    # sunlit birch 3/4 footboard rail
    c.set(7, 37, yel[5])          # golden leaf clasp on footboard center
    c.set(6, 38, yel[4]); c.set(7, 38, yel[3]); c.set(8, 38, yel[3])

    # Carved silver-birch footboard panel (x=3..11, y=38..41) with arched lower apron
    for y in range(38, 42):
        for x in range(3, 12):
            if (x, y) in ((6, 38), (7, 38), (8, 38)):
                continue
            if y == 41:
                c.set(x, y, crm[2] if 5 <= x <= 9 else crm[3])
            else:
                c.set(x, y, crm[4] if x < 8 else crm[3])
    # Graceful arched cutout under footboard center (y=42)
    c.hline(3, 4, 42, crm[0]); c.hline(5, 9, 42, crm[1]); c.hline(10, 11, 42, crm[0])

    # Slender curving silver-birch footboard posts & cabriole legs (x=1..2 & x=12..13, y=35..45)
    for px, is_left in ((1, True), (12, False)):
        c.set(px + (0 if is_left else 1), 35, yel[4])
        c.set(px, 36, crm[0] if is_left else crm[3])
        c.set(px + 1, 36, crm[6] if is_left else crm[0])
        for y in range(37, 45):
            c.set(px, y, crm[0] if is_left else crm[3])
            c.set(px + 1, y, crm[5] if (is_left and y < 43) else (crm[3] if is_left else crm[0]))
        c.hline(px, px + 1, 45, crm[0])

    return c.save("ai-ogv2-elven-bed.png")


# =============================================================================
# 4. ai-ogv2-beast-cage.png (32x32, 2x2)
# True 3/4 wrought-iron & heavy timber beast cage with straw, bone, bowl & padlock
# =============================================================================
def gen_beast_cage() -> Path:
    c = Canvas(32, 32)
    kuro, steel, ibu = R["kuro"], R["steel"], R["ibushi"]
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    straw, crm, wht = R["straw"], R["cream"], R["white"]
    gls, yel, ink = R["glass"], R["yellow"], R["ink"]

    # --- Ground Contact Shadow (y=27..31, x=2..30) ---
    for y in range(28, 31):
        for x in range(2, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, core=(y <= 29 and 3 <= x <= 28))
    for y in range(14, 29):
        c.shadow(29, y, core=(y >= 20))
        if y >= 22:
            c.shadow(30, y, core=False)

    # =========================================================================
    # LAYER 1: 3/4 INTERIOR BACK WALL, DARK FLOORBOARDS, STRAW, BONE & BOWL
    # Drawn first so roof cross-bars & front vertical iron bars pass cleanly over!
    # =========================================================================
    # Deep interior back-wall shadow & rear bars (x=4..27, y=4..16)
    c.rect(4, 4, 27, 16, ink[0])
    # Faint rear vertical bars visible in deep interior shadow (x=8, 13, 18, 23)
    for rx in (8, 13, 18, 23):
        c.vline(rx, 4, 16, kuro[2])
        c.vline(rx + 1, 4, 16, kuro[1])

    # 3/4 Dark Timber Cage Floorboards receding from front (y=26) to back (y=15)
    for y in range(15, 27):
        for x in range(4, 28):
            plank_seam_h = (y in (18, 22))
            plank_seam_v = ((x + (3 if y >= 18 else 0)) % 7 == 0)
            if y == 15:
                col = dw[0]
            elif plank_seam_h or plank_seam_v:
                col = dw[1]
            else:
                col = dw[3] if (x < 18 and y > 18) else dw[2]
            c.set(x, y, col)

    # Golden Straw Bedding mounded in back-left & center of floor (x=5..18, y=16..25)
    straw_patch = [
        (6, 17, straw[2]), (7, 17, straw[3]), (8, 17, straw[2]), (9, 17, straw[4]), (10, 17, straw[2]), (11, 17, straw[3]),
        (5, 18, straw[2]), (6, 18, straw[4]), (7, 18, straw[3]), (8, 18, straw[5]), (9, 18, straw[3]), (10, 18, straw[4]), (11, 18, straw[2]), (12, 18, straw[3]), (13, 18, straw[1]),
        (5, 19, straw[3]), (6, 19, straw[5]), (7, 19, straw[2]), (8, 19, straw[4]), (9, 19, straw[5]), (10, 19, straw[2]), (11, 19, straw[4]), (12, 19, straw[2]), (13, 19, straw[3]), (14, 19, straw[2]),
        (5, 20, straw[2]), (6, 20, straw[3]), (7, 20, straw[4]), (8, 20, straw[2]), (9, 20, straw[3]), (10, 20, straw[5]), (11, 20, straw[3]), (12, 20, straw[4]), (13, 20, straw[2]), (14, 20, straw[3]), (15, 20, straw[1]),
        (6, 21, straw[1]), (7, 21, straw[3]), (8, 21, straw[4]), (9, 21, straw[2]), (10, 21, straw[3]), (11, 21, straw[2]), (12, 21, straw[3]), (13, 21, straw[1]),
        (7, 22, straw[2]), (8, 22, straw[3]), (9, 22, straw[1]), (10, 22, straw[2]),
        # A few stray golden hay stalks near front-left
        (6, 23, straw[3]), (7, 24, straw[2]), (11, 23, straw[2]),
    ]
    for sx, sy, scol in straw_patch:
        c.set(sx, sy, scol)

    # Gnawed White Beast Bone on cage floor (x=12..18, y=22..24)
    bone_px = [
        (12, 22, wht[6]), (12, 23, crm[4]),
        (13, 22, crm[5]), (13, 23, wht[6]), (14, 23, crm[5]), (15, 23, crm[5]), (16, 23, wht[6]),
        (17, 22, wht[6]), (17, 24, crm[3]), (18, 23, crm[4]),
        (13, 24, dw[0]),  (14, 24, dw[0]),  (15, 24, dw[0]),  (16, 24, dw[0]),  # bone floor shadow
    ]
    for bx, by, bcol in bone_px:
        c.set(bx, by, bcol)

    # Heavy Iron/Wooden Water Bowl on right floor (x=20..25, y=19..23)
    for y in range(19, 24):
        for x in range(20, 26):
            if y in (19, 23) and x in (20, 25):
                continue
            if y == 19 or y == 23 or x in (20, 25):
                c.set(x, y, wood[3] if y == 19 else dw[1])
            elif y == 22:
                c.set(x, y, wood[2])  # 3/4 front rim of bowl
            else:
                # Glinting water inside bowl
                c.set(x, y, wht[6] if (x == 22 and y == 20) else (gls[5] if x < 23 else gls[3]))

    # =========================================================================
    # LAYER 2: RECEDING 3/4 TOP ROOF FRAME & IRON CROSS-BARS (x=2..28, y=2..11)
    # =========================================================================
    # Rear roof header beam (x=3..27, y=2..3)
    c.hline(3, 27, 2, kuro[0])
    c.hline(4, 26, 3, steel[4])
    c.hline(18, 26, 3, kuro[4])

    # Receding left & right 3/4 roof side beams (x=2..4 & x=26..28, y=3..10)
    for y in range(3, 11):
        # Left roof rail (sunlit top-left)
        c.set(2, y, kuro[0])
        c.set(3, y, steel[5] if y < 8 else steel[4])
        c.set(4, y, kuro[3])
        # Right roof rail
        c.set(26, y, kuro[2])
        c.set(27, y, steel[3] if y < 7 else kuro[4])
        c.set(28, y, kuro[0])

    # Roof iron cross-bars receding front-to-back (y=4..9) + transverse tie bar at y=6
    c.hline(5, 25, 6, kuro[3])
    c.hline(5, 16, 6, steel[3])
    for rx in (7, 11, 15, 19, 23):
        for y in range(4, 10):
            c.set(rx, y, steel[4] if rx < 19 else steel[3])
            c.set(rx + 1, y, kuro[1])

    # Heavy Front-Top Wrought-Iron Cornice Beam (x=2..28, y=10..11)
    c.hline(2, 28, 10, kuro[0])
    c.hline(3, 27, 10, steel[6])   # bright sunlit 3/4 top edge of front header!
    c.hline(19, 27, 10, steel[4])
    c.hline(2, 28, 11, kuro[2])
    c.set(2, 11, kuro[0]); c.set(28, 11, kuro[0])
    # Gleaming corner & bar-head rivets along front header beam
    for rvx in (3, 7, 11, 15, 19, 23, 27):
        c.set(rvx, 11, steel[5])

    # =========================================================================
    # LAYER 3: HEAVY FRONT CORNER POSTS, FLOOR SILL, VERTICAL BARS & PADLOCK
    # =========================================================================
    # Heavy Timber & Iron-Strapped Corner Posts (left x=2..4, right x=26..28, y=12..28)
    for px, is_left in ((2, True), (26, False)):
        for y in range(12, 29):
            c.set(px, y, kuro[0] if is_left else kuro[2])
            # Dark-oak post core with riveted iron straps at y=15, 21, 26
            if y in (15, 21, 26):
                c.set(px + 1, y, steel[5] if is_left else steel[3])
            else:
                c.set(px + 1, y, wood[4] if is_left else wood[2])
            c.set(px + 2, y, kuro[2] if is_left else kuro[0])

    # Raised 3/4 Timber & Iron Bottom Sill + Corner Feet (x=2..28, y=26..29)
    c.hline(4, 26, 26, ced[4])     # sunlit 3/4 top step of front timber sill
    c.hline(17, 26, 26, wood[3])
    c.hline(2, 28, 27, kuro[3])    # heavy riveted iron base band
    for rvx in (4, 8, 12, 16, 20, 24, 26):
        c.set(rvx, 27, steel[5])
    c.hline(2, 28, 28, kuro[0])
    # Sturdy iron corner feet (y=29)
    c.hline(2, 5, 29, kuro[0]); c.set(3, 28, steel[4])
    c.hline(25, 28, 29, kuro[0]); c.set(26, 28, kuro[3])

    # Front Gate Horizontal Iron Cross-Bar (x=5..25, y=18..19)
    c.hline(5, 25, 18, steel[4])
    c.hline(17, 25, 18, kuro[4])
    c.hline(5, 25, 19, kuro[1])

    # Thick Vertical Wrought-Iron Front Bars (x=7, 11, 15, 19, 23, y=12..26)
    for bx in (7, 11, 15, 19, 23):
        for y in range(12, 27):
            # Left pixel catches top-left metallic sheen; right pixel is dark charcoal iron (zero #000000!)
            if y in (13, 14) and bx <= 19:
                left_c = steel[6]  # crisp metallic specular glint!
            elif y < 20:
                left_c = steel[4] if bx <= 19 else steel[3]
            else:
                left_c = kuro[4] if bx <= 15 else kuro[3]
            right_c = kuro[0] if y > 16 else kuro[1]
            c.set(bx, y, left_c)
            c.set(bx + 1, y, right_c)
        # Cast bar shadow notch on bottom sill
        c.set(bx + 1, 26, dw[1])

    # Heavy Iron Gate Lock-Plate & Brass/Iron Padlock on Front Gate (x=17..21, y=17..23)
    c.rect(17, 17, 20, 20, kuro[2])
    c.hline(17, 20, 17, steel[4])
    c.set(17, 18, steel[5])  # bolt rivet
    # Curved steel padlock shackle (x=18..20, y=19..20)
    c.set(18, 19, steel[5]); c.set(20, 19, steel[3])
    # Heavy brass padlock body (x=18..20, y=20..22)
    c.rect(18, 20, 20, 22, yel[3])
    c.set(18, 20, yel[5])    # bright brass glint
    c.set(18, 21, yel[4])
    c.set(19, 21, kuro[0])   # dark keyhole!
    c.set(20, 22, yel[1])
    c.hline(18, 20, 23, kuro[0])

    return c.save("ai-ogv2-beast-cage.png")


# =============================================================================
# 5. ai-ogv2-dark-altar.png (32x32, 2x2)
# Gothic obsidian/slate 3/4 altar with crimson/gold cloth, brass candelabras & skull
# =============================================================================
def gen_dark_altar() -> Path:
    c = Canvas(32, 32)
    kuro, pav, kaw, ink = R["kuro"], R["pavement"], R["kawara"], R["ink"]
    red, mapl, pnk = R["red"], R["maple"], R["pink"]
    yel, org = R["yellow"], R["orange"]
    crm, stn, wht = R["cream"], R["stone"], R["white"]

    # --- Ground Contact Shadow (y=28..31, x=1..30) ---
    for y in range(28, 31):
        for x in range(1, 31):
            if y == 30 and (x < 3 or x > 29):
                continue
            c.shadow(x, y, core=(y <= 29 and 2 <= x <= 28))
    for y in range(18, 29):
        c.shadow(29, y, core=(y >= 24))
        if y >= 25:
            c.shadow(30, y, core=False)

    # --- Stepped Obsidian Stone Plinth Base (x=1..29, y=25..29) ---
    c.hline(2, 28, 25, kuro[0])
    c.hline(2, 28, 26, kaw[4])     # 3/4 sunlit top ledge of stone step
    c.hline(18, 28, 26, pav[2])
    c.vline(1, 26, 28, kuro[0])
    c.vline(29, 26, 28, kuro[0])
    for x in range(2, 29):
        mortar = (x % 6 == 0)
        c.set(x, 27, kuro[1] if mortar else (pav[2] if x < 16 else pav[1]))
        c.set(x, 28, kuro[0] if mortar else kuro[1])
    c.hline(1, 29, 29, ink[0])

    # --- Carved Front Obsidian Stone Face & Rune Frieze (x=3..27, y=16..25) ---
    c.rect(3, 16, 27, 25, kuro[2])
    c.hline(3, 27, 16, ink[0])     # crisp deep overhang shadow under top slab!
    c.vline(3, 16, 25, kuro[0])
    c.vline(27, 16, 25, kuro[0])

    # Chamfered gothic corner stone pilasters (left x=4..5, right x=25..26, y=17..24)
    c.vline(4, 17, 24, kaw[4])
    c.vline(5, 17, 24, kuro[3])
    c.vline(25, 17, 24, kuro[3])
    c.vline(26, 17, 24, kuro[1])

    # Recessed stone rune frieze flanking the central crimson banner (x=6..10 & x=20..24, y=18..23)
    for rx0, rx1 in ((6, 10), (20, 24)):
        c.rect(rx0, 18, rx1, 23, kuro[1])
        c.hline(rx0, rx1, 18, ink[0])
        c.hline(rx0, rx1, 23, kaw[3])
        # Subtle chiseled gothic runes with faint arcane violet-amber relief
        mx = (rx0 + rx1) // 2
        c.set(mx, 19, kaw[5] if rx0 == 6 else kaw[4])
        c.set(mx - 1, 20, kaw[4]); c.set(mx + 1, 20, pnk[2])
        c.set(mx, 21, kaw[5] if rx0 == 6 else kaw[4])
        c.set(mx - 1, 22, pnk[1]); c.set(mx + 1, 22, kaw[3])

    # --- Broad 3/4 Top Obsidian Stone Slab / Mensa (x=2..28, y=6..15) ---
    c.hline(3, 27, 6, kuro[0])
    for y in range(7, 14):
        c.set(2, y, kuro[0])
        c.set(28, y, kuro[0])
        for x in range(3, 28):
            # Subtle stone slab joint lines + warm candlelight pools around (6,10) & (24,10)
            is_joint = (x in (9, 21) and y < 13) or (y == 10 and x in (4, 5, 25, 26))
            d_left_lamp = abs(x - 6) + abs(y - 10)
            d_right_lamp = abs(x - 24) + abs(y - 10)
            if is_joint:
                col = kuro[2]
            elif d_left_lamp <= 3 or d_right_lamp <= 3:
                col = pav[4] if (d_left_lamp <= 2 or d_right_lamp <= 2) else kaw[4]
            elif x + y < 20:
                col = kaw[4]
            elif x > 21 and y > 10:
                col = kuro[3]
            else:
                col = pav[3] if ((x + y) % 3 != 0) else kaw[3]
            c.set(x, y, col)

    # Thick overhanging front cornice of 3/4 stone slab (y=14..15, x=2..28)
    c.hline(2, 28, 14, kaw[5])     # crisp sunlit front-top slab lip!
    c.hline(19, 28, 14, kaw[4])
    c.set(2, 14, kuro[0]); c.set(28, 14, kuro[0])
    c.hline(2, 28, 15, kuro[2])    # chiseled front thickness of slab
    for cx in (5, 9, 21, 25):
        c.set(cx, 15, kaw[3])
    c.set(2, 15, kuro[0]); c.set(28, 15, kuro[0])

    # --- Crimson / Burgundy Ritual Runner Cloth with Gold Trim (x=11..19, y=6..26) ---
    # 1) Top section draped flat across the 3/4 obsidian slab (y=6..13, x=11..19)
    for y in range(6, 14):
        c.set(11, y, yel[3] if y > 6 else mapl[1])  # left gold brocade trim
        c.set(19, y, yel[2] if y > 6 else mapl[0])  # right gold brocade trim
        for x in range(12, 19):
            if y == 6:
                c.set(x, y, mapl[1])
            else:
                c.set(x, y, red[3] if (x < 16 and y > 9) else mapl[3])

    # 2) Crisp fold over the front stone slab lip (y=14..15, x=11..19)
    c.hline(12, 18, 14, red[4])    # bright crimson highlight on 90-degree cloth bend!
    c.set(11, 14, yel[5]); c.set(19, 14, yel[4])
    c.hline(12, 18, 15, red[2])
    c.set(11, 15, yel[3]); c.set(19, 15, yel[2])

    # 3) Pointed Gothic Front Banner Hanging Down Slab Face (y=16..26)
    c.vline(20, 16, 23, ink[0])    # drop shadow of cloth onto stone right side
    for y in range(16, 26):
        # Taper from x=11..19 (y=16..21) to V-point at x=15 (y=25)
        taper = max(0, y - 21)
        lx = 11 + taper
        rx = 19 - taper
        for x in range(lx, rx + 1):
            if x == lx:
                c.set(x, y, yel[4] if y < 23 else yel[3])
            elif x == rx:
                c.set(x, y, yel[3] if y < 23 else yel[2])
            elif y == 16:
                c.set(x, y, mapl[1])  # slight under-lip crease
            else:
                c.set(x, y, red[2] if x < 16 else mapl[2])

    # Subtle golden ritual crescent/sigil woven into center of front runner (x=14..16, y=18..21)
    c.set(15, 18, yel[4])
    c.set(14, 19, yel[5]); c.set(16, 19, yel[3])
    c.set(14, 20, yel[3]); c.set(15, 20, red[3]); c.set(16, 20, yel[2])
    c.set(15, 21, yel[4])
    # Golden silk tassel at bottom tip of V-banner (x=15, y=26)
    c.set(15, 26, yel[5])
    c.set(15, 27, yel[2])

    # --- Centerpieces on 3/4 Slab: Weathered Skull & Ornate Golden Chalice ---
    # 1) Weathered Ivory Skull on left-center of cloth (x=12..15, y=5..10)
    c.hline(12, 16, 11, mapl[0])   # dark contact shadow on crimson cloth
    # Rounded 3D cranium (y=5..7)
    c.hline(13, 14, 5, wht[6])
    c.set(12, 6, crm[5]); c.set(13, 6, wht[6]); c.set(14, 6, crm[6]); c.set(15, 6, crm[3])
    c.set(12, 7, crm[4]); c.set(13, 7, crm[5]); c.set(14, 7, crm[4]); c.set(15, 7, stn[3])
    # Dark eye sockets & brow bridge (y=8)
    c.set(12, 8, ink[0])           # left eye socket
    c.set(13, 8, crm[4])           # nasal bridge
    c.set(14, 8, ink[0])           # right eye socket
    c.set(15, 8, stn[2])           # shaded temple
    # Cheekbones, nasal hollow & weathered teeth jaw (y=9..10)
    c.set(12, 9, crm[5]); c.set(13, 9, stn[1]); c.set(14, 9, crm[3]); c.set(15, 9, stn[1])
    c.set(13, 10, crm[5]); c.set(14, 10, crm[3])

    # 2) Small Ornate Golden Ritual Chalice beside skull (x=16..18, y=7..11)
    c.set(16, 7, yel[5]); c.set(17, 7, red[2]); c.set(18, 7, yel[3])  # crimson wine in 3/4 gold cup!
    c.set(16, 8, yel[4]); c.set(17, 8, yel[5]); c.set(18, 8, yel[2])
    c.set(17, 9, yel[3])                                              # slender stem
    c.hline(16, 18, 10, yel[4]); c.set(18, 10, yel[2])                # flared foot
    c.hline(16, 18, 11, mapl[0])

    # --- Flanking Twin Brass Candelabras with Warm Glowing Flames (left cx=6, right cx=24) ---
    for cx in (6, 24):
        # Stepped brass base on stone slab (y=10..11)
        c.hline(cx - 1, cx + 2, 11, kuro[0])
        c.hline(cx - 1, cx + 1, 10, yel[4])
        c.set(cx - 1, 10, yel[5]); c.set(cx + 1, 10, yel[2])
        # Central brass stem & U-shaped twin arms (y=7..9)
        c.set(cx, 9, yel[4])
        c.set(cx, 8, yel[5])
        c.hline(cx - 2, cx + 2, 7, yel[3])
        c.set(cx - 2, 7, yel[5]); c.set(cx, 7, yel[4])
        # Twin cream wax candle stubs (cx-2 and cx+2, y=5..6)
        for tx in (cx - 2, cx + 2):
            c.set(tx, 6, crm[4])
            c.set(tx, 5, crm[6])
            # Glowing warm flame (y=2..4) with bright white-yellow core & amber halo!
            c.set(tx, 4, wht[6])
            c.set(tx, 3, yel[5])
            c.set(tx, 2, org[4])
            c.set(tx - 1 if tx < cx else tx + 1, 3, org[3])

    return c.save("ai-ogv2-dark-altar.png")


# =============================================================================
# 6. ai-ogv2-healing-machine.png (32x32, 2x2)
# Crisp 3/4 RPG monster/party recovery console with 6 glowing cyan/emerald orbs
# =============================================================================
def gen_healing_machine() -> Path:
    c = Canvas(32, 32)
    wht, cw = R["white"], R["coolwhite"]
    steel, tile, kuro = R["steel"], R["tile"], R["kuro"]
    tel, gls, grn = R["teal"], R["glass"], R["green"]
    red, yel, ink = R["red"], R["yellow"], R["ink"]

    # --- Ground Contact Shadow (y=28..31, x=2..30) ---
    for y in range(28, 31):
        for x in range(2, 31):
            if y == 30 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, core=(y <= 29 and 3 <= x <= 28))
    for y in range(16, 29):
        c.shadow(29, y, core=(y >= 22))
        if y >= 24:
            c.shadow(30, y, core=False)

    # --- Grounded Dark-Steel Base Pedestal (x=3..28, y=26..29) ---
    c.rect(3, 26, 28, 28, steel[2])
    c.hline(3, 28, 26, steel[1])   # recessed kick-plate shadow under console overhang
    c.vline(3, 26, 28, steel[0])
    c.vline(28, 26, 28, steel[0])
    c.hline(3, 28, 29, steel[0])
    # Corner rubber/steel leveling pads
    c.hline(4, 7, 28, steel[3]); c.hline(24, 27, 28, steel[1])

    # --- Raised Curved Silver-Cream Back Rim / Medical Header (x=3..28, y=2..6) ---
    c.hline(5, 26, 2, tile[0])
    c.hline(4, 27, 3, tile[0])
    c.hline(5, 26, 3, wht[6])      # sunlit curved top crown
    c.hline(3, 28, 4, tile[0])
    c.hline(4, 27, 4, cw[5])
    c.hline(3, 28, 5, cw[4])
    c.set(3, 5, tile[0]); c.set(28, 5, tile[0])
    # Luminous cyan-emerald recovery header strip & central medical cross/beacon (x=11..20, y=4..5)
    c.hline(11, 20, 4, tel[2])
    c.hline(12, 19, 4, tel[5])
    c.set(15, 4, wht[6]); c.set(16, 4, wht[6])
    c.hline(11, 20, 5, tel[3])

    # --- Sloped 3/4 Top Metallic Deck & Recessed 6-Orb Cradle (x=2..29, y=6..16) ---
    for y in range(6, 16):
        c.set(2, y, tile[0])
        c.set(29, y, tile[0])
        for x in range(3, 29):
            if y == 15:
                # Bright rounded front-top bevel of 3/4 console deck!
                c.set(x, y, wht[6] if x < 21 else cw[5])
            elif x in (3, 4):
                c.set(x, y, wht[6] if x == 3 and y < 13 else cw[5])
            elif x in (27, 28):
                c.set(x, y, cw[3] if x == 27 else cw[2])
            else:
                c.set(x, y, cw[5] if (x + y) < 24 else cw[4])

    # Subtle red/coral medical accent stripe on left/right curved bolsters at y=15
    c.hline(3, 4, 14, red[3]); c.hline(27, 28, 14, red[2])

    # Recessed Dark Metallic Cradle Tray (x=5..26, y=6..14) seen clearly in 3/4 view!
    c.rect(5, 6, 26, 14, gls[0])   # deep dark-navy cradle well (#0e1630)
    c.hline(5, 26, 6, tile[1])     # top inner bevel shadow
    c.vline(5, 6, 14, tile[1])     # left inner bevel
    c.vline(26, 6, 14, tile[2])    # right inner bevel catching light
    c.hline(6, 25, 14, steel[4])   # sunlit front inner lip of recessed cradle!
    # Subtle glowing cyan energy bus lines connecting the 6 sockets inside cradle
    c.hline(8, 23, 8, tel[1])
    c.hline(8, 23, 12, tel[1])
    for sx in (9, 15, 22):
        c.vline(sx, 8, 12, tel[2])

    # 6 Glowing Cyan / Emerald Recovery Orbs / Capsules in a 3x2 3/4 Grid!
    # Columns: x=7..10, x=14..17, x=21..24; Rows: y=7..9 (back row) & y=11..13 (front row)
    orb_cols = (7, 14, 21)
    orb_rows = (7, 11)
    for ry_idx, oy in enumerate(orb_rows):
        for cx_idx, ox in enumerate(orb_cols):
            # Alternate subtle cyan-emerald & aqua-mint harmonic glow
            is_emerald = ((cx_idx + ry_idx) % 2 == 1)
            # Top row of 4x3 capsule/orb
            c.set(ox, oy, tel[2])
            c.set(ox + 1, oy, wht[6])                              # crisp pearl specular glint!
            c.set(ox + 2, oy, grn[5] if is_emerald else tel[5])
            c.set(ox + 3, oy, tel[2])
            # Plump glowing middle row
            c.set(ox, oy + 1, grn[4] if is_emerald else tel[4])
            c.set(ox + 1, oy + 1, grn[5] if is_emerald else gls[6])
            c.set(ox + 2, oy + 1, tel[4] if is_emerald else gls[5])
            c.set(ox + 3, oy + 1, tel[2] if is_emerald else gls[3])
            # Seated lower socket rim
            c.set(ox, oy + 2, tel[1])
            c.set(ox + 1, oy + 2, tel[3] if is_emerald else gls[4])
            c.set(ox + 2, oy + 2, tel[2])
            c.set(ox + 3, oy + 2, gls[1])

    # --- Angled Front Control Face, Waveform Screen, LEDs & Louvers (x=2..29, y=16..26) ---
    c.hline(2, 29, 16, cw[1])      # crisp horizontal seam below 3/4 top deck bevel
    c.set(2, 16, tile[0]); c.set(29, 16, tile[0])

    for y in range(17, 26):
        c.set(2, y, tile[0])
        c.set(29, y, tile[0])
        for x in range(3, 29):
            if x == 3:
                c.set(x, y, wht[5] if y < 22 else cw[4])  # left rounded bolster highlight
            elif x == 28:
                c.set(x, y, cw[1])                        # right shaded bolster
            elif y == 25:
                c.set(x, y, cw[1])
            else:
                c.set(x, y, cw[3] if x < 18 else cw[2])

    # Vertical panel seam dividing screen bay (left) and keypad bay (right) at x=17
    c.vline(17, 17, 25, cw[1])

    # 1) Neatly Shaded Vitality Status Screen on front-left (x=5..15, y=18..23)
    c.rect(5, 18, 15, 23, tile[0])     # sunken dark bezel
    c.hline(5, 15, 23, cw[4])          # sunlit lower bezel lip
    c.rect(6, 19, 14, 22, tel[0])      # dark diagnostic CRT glass
    c.hline(6, 14, 19, gls[1])
    # Glowing emerald/cyan ECG recovery pulse line across screen!
    ecg_points = [
        (6, 21, tel[3]), (7, 21, tel[4]), (8, 20, grn[5]), (9, 19, wht[6]),
        (10, 22, tel[4]), (11, 20, grn[5]), (12, 21, tel[4]), (13, 21, tel[3]), (14, 21, tel[2]),
    ]
    for ex, ey, ecol in ecg_points:
        c.set(ex, ey, ecol)

    # 2) Indicator LEDs & Tactile Control Buttons on front-right (x=19..26, y=18..22)
    # 3 crisp status LEDs in dark bezels: Green Ready (19), Cyan Sync (22), Amber Power (25)
    for lx, lcol in ((19, grn[5]), (22, gls[6]), (25, yel[5])):
        c.set(lx, 18, lcol)
        c.set(lx + 1, 18, tile[1])
    # Neat row of sculpted cream/silver control keys (y=20..21)
    for bx in (19, 22, 25):
        c.set(bx, 20, wht[6]); c.set(bx + 1, 20, cw[4])
        c.set(bx, 21, cw[1]);  c.set(bx + 1, 21, tile[1])

    # 3) Lower Ventilation Louvers (left x=6..14 & right x=19..26, y=24..25)
    for vx in range(6, 15, 2):
        c.set(vx, 24, tile[1]); c.set(vx, 25, cw[4])
    for vx in range(19, 26, 2):
        c.set(vx, 24, tile[1]); c.set(vx, 25, cw[3])

    return c.save("ai-ogv2-healing-machine.png")


def main() -> None:
    generators = [
        gen_double_bed_blue,
        gen_double_bed_green,
        gen_elven_bed,
        gen_beast_cage,
        gen_dark_altar,
        gen_healing_machine,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)} ({Image.open(out).size})")


if __name__ == "__main__":
    main()
