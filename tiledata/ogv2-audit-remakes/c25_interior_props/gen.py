#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c25_interior_props.

Generates 6 classic JRPG fantasy interior 3/4 top-down sprites (`atlas_biome_interior`):
  1. ai-ogv2-chocobo.png             (16x32, 1x2) - 3/4 golden riding bird with layered feathers & beak
  2. ai-ogv2-elven-harp.png          (16x32, 1x2) - 3/4 ornate ivory-gold elven harp with emerald crown
  3. ai-ogv2-magitek-armor.png       (32x48, 2x3) - 3/4 steampunk/magitek bipedal walker with cyan mana core
  4. ai-ogv2-rocking-horse.png       (16x32, 1x2) - 3/4 nursery wooden rocking horse with dual rockers & red saddle
  5. ai-ogv2-stained-glass.png       (16x32, 1x2) - Gothic cathedral lancet stained-glass window with stone reveal
  6. ai-ogv2-tall-stained-window.png (32x32, 2x2) - Grand double-lancet rose tracery stained-glass cathedral window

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
# 1. ai-ogv2-chocobo.png (16x32, 1x2)
# Charming 3/4 front-quarter standing golden riding bird viewed slightly from above
# =============================================================================
def gen_chocobo() -> Path:
    c = Canvas(16, 32)
    yel, org, crm = R["yellow"], R["orange"], R["cream"]
    wht, nav, ink = R["white"], R["navy"], R["ink"]
    wood = R["wood"]

    # --- Soft 2-Tone Elliptical Floor Shadow (y=26..30, x=2..14) ---
    for y in range(26, 31):
        for x in range(2, 15):
            dx = (x - 8.0) / 6.2
            dy = (y - 28.2) / 2.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                c.shadow(x, y, core=(d2 <= 0.58))

    # --- Far-Right Scaled Leg (x=9..12, y=21..27 — stepped higher for 3/4 depth) ---
    # Thigh tuft transition at y=21
    c.set(9, 21, yel[2]); c.set(10, 21, org[2])
    # Scaled amber shank (y=22..25)
    c.set(9, 22, org[1]); c.set(10, 22, org[3]); c.set(11, 22, org[0])
    c.set(9, 23, org[1]); c.set(10, 23, org[4]); c.set(11, 23, org[0])
    c.set(9, 24, org[1]); c.set(10, 24, org[3]); c.set(11, 24, org[0])
    c.set(10, 25, org[3]); c.set(11, 25, org[1])
    # Splayed 3-toed talon foot grounded at y=26..27
    c.set(9, 26, org[2]); c.set(10, 26, org[4]); c.set(11, 26, org[3]); c.set(12, 26, org[2])
    c.set(13, 26, crm[5])   # outer claw tip
    c.set(10, 27, crm[5])   # inner claw tip
    c.set(12, 27, crm[6])   # forward claw tip

    # --- Fluffy Upswept Tail Plumage at Back-Left (x=1..5, y=10..19) ---
    tail_px = [
        # Uppermost sunlit plume curl
        (2, 10, yel[1]), (3, 10, yel[1]),
        (1, 11, yel[1]), (2, 11, yel[5]), (3, 11, yel[4]), (4, 11, yel[2]),
        # Middle overlapping plume
        (1, 12, yel[0]), (2, 12, yel[4]), (3, 12, yel[5]), (4, 12, yel[3]),
        (1, 13, yel[1]), (2, 13, yel[5]), (3, 13, yel[4]), (4, 13, yel[3]), (5, 13, yel[2]),
        # Lower buoyant tail ruff
        (1, 14, yel[0]), (2, 14, yel[3]), (3, 14, yel[4]), (4, 14, yel[3]), (5, 14, yel[2]),
        (2, 15, yel[0]), (3, 15, yel[2]), (4, 15, yel[3]), (5, 15, yel[2]),
        (2, 16, yel[0]), (3, 16, yel[1]), (4, 16, yel[2]),
        (3, 17, yel[0]), (4, 17, yel[1]),
    ]
    for tx, ty, tcol in tail_px:
        c.set(tx, ty, tcol)

    # --- Plump 3/4 Body: Sunlit Upper Back + Rounded Amber-Gold Breast (x=3..13, y=12..22) ---
    for y in range(12, 23):
        if y == 12:
            x0, x1 = 5, 11
        elif y == 13:
            x0, x1 = 4, 12
        elif 14 <= y <= 19:
            x0, x1 = 3, 13
        elif y == 20:
            x0, x1 = 4, 12
        elif y == 21:
            x0, x1 = 5, 11
        else:
            x0, x1 = 5, 9

        for x in range(x0, x1 + 1):
            is_edge = (x == x0 or x == x1 or (y == 22) or (y == 12 and x <= 6))
            if is_edge:
                if x == x0 and y <= 16:
                    c.set(x, y, yel[1])
                elif x == x1:
                    c.set(x, y, org[0] if y >= 17 else org[1])
                else:
                    c.set(x, y, yel[0])
                continue

            # 3/4 top dorsal plane (y=13..15, x=5..8) catches direct top-left light
            if y <= 15 and x <= 8:
                col = yel[5] if (x + y <= 20) else yel[4]
            # Fluffy 3/4 forward-right breast tuft (x=9..12, y=13..18)
            elif x >= 9 and y <= 17:
                if x == 10 and y in (14, 15):
                    col = crm[6]  # soft pale-cream chest highlight tuft!
                elif x <= 10 and y <= 16:
                    col = yel[5]
                elif x == 12:
                    col = org[3] if y <= 15 else org[2]
                else:
                    col = yel[4] if y <= 15 else yel[3]
            # Warm amber-ochre underbelly & rump roll (y=18..21)
            elif y >= 19:
                col = org[2] if x >= 9 else (yel[2] if x >= 6 else yel[1])
            else:
                col = yel[3] if x <= 9 else org[3]
            c.set(x, y, col)

    # --- Layered Folded 3/4 Wing on Near-Left Flank (x=4..9, y=14..20) ---
    # Scalloped 3-tier golden-ochre wing feathers viewed slightly from above
    wing_px = [
        # Upper wing coverts (sunlit golden top edge)
        (5, 14, yel[5]), (6, 14, yel[5]), (7, 14, yel[4]), (8, 14, yel[3]),
        (4, 15, yel[4]), (5, 15, yel[5]), (6, 15, yel[4]), (7, 15, yel[4]), (8, 15, yel[2]),
        # Feather tier seam 1
        (4, 16, yel[2]), (5, 16, org[3]), (6, 16, yel[2]), (7, 16, org[2]), (8, 16, yel[1]), (9, 16, yel[2]),
        # Secondary layered primaries
        (4, 17, yel[4]), (5, 17, yel[4]), (6, 17, yel[3]), (7, 17, yel[3]), (8, 17, org[3]), (9, 17, yel[1]),
        (4, 18, yel[2]), (5, 18, org[3]), (6, 18, yel[2]), (7, 18, org[2]), (8, 18, yel[1]),
        # Wingtip primaries tapering back-down
        (4, 19, yel[3]), (5, 19, yel[3]), (6, 19, org[3]), (7, 19, yel[1]),
        (4, 20, yel[0]), (5, 20, yel[1]), (6, 20, yel[0]), (7, 20, yel[0]),
    ]
    for wx, wy, wcol in wing_px:
        c.set(wx, wy, wcol)

    # --- Near-Left Scaled Leg & Splayed 3-Clawed Foot (x=4..8, y=22..29) ---
    # Fluffy drumstick feather cuff (y=21..22)
    c.set(5, 21, yel[3]); c.set(6, 21, yel[4]); c.set(7, 21, yel[2])
    c.set(5, 22, yel[1]); c.set(6, 22, yel[3]); c.set(7, 22, yel[1])
    # Sturdy scaled orange-amber tarsus (y=23..27)
    for ly in range(23, 28):
        c.set(5, ly, org[1])
        c.set(6, ly, org[4] if ly % 2 == 1 else org[3])
        c.set(7, ly, org[0])
    # Splayed 3-toed talon resting on floor at y=28..29
    c.set(4, 28, org[2]); c.set(5, 28, org[4]); c.set(6, 28, org[5]); c.set(7, 28, org[3]); c.set(8, 28, org[2])
    c.set(4, 29, crm[5])    # back-left toe claw
    c.set(6, 29, crm[6])    # middle forward claw
    c.set(8, 29, crm[5])    # outer-right toe claw

    # --- Plump Feathered Crest, 3/4 Head, Expressive Eye & Hooked Orange Beak (y=2..13) ---
    # Sweeping 3-plume head crest flaring back-left (x=4..10, y=2..6)
    crest_px = [
        (6, 2, yel[1]), (7, 2, yel[1]), (8, 2, yel[1]),
        (5, 3, yel[1]), (6, 3, yel[5]), (7, 3, crm[6]), (8, 3, yel[5]), (9, 3, yel[3]), (10, 3, yel[1]),
        (4, 4, yel[1]), (5, 4, yel[5]), (6, 4, yel[4]), (7, 4, yel[5]), (8, 4, yel[4]), (9, 4, yel[4]), (10, 4, yel[2]),
        (4, 5, yel[0]), (5, 5, yel[3]), (6, 5, yel[5]),
        (5, 6, yel[1]),
    ]
    for cx, cy, ccol in crest_px:
        c.set(cx, cy, ccol)

    # Rounded 3/4 head & neck column turned forward-right (x=6..12, y=5..12)
    for y in range(5, 13):
        if y == 5:
            hx0, hx1 = 6, 11
        elif 6 <= y <= 9:
            hx0, hx1 = 5, 12
        else:
            hx0, hx1 = 6, 11
        for x in range(hx0, hx1 + 1):
            if x == hx0:
                c.set(x, y, yel[1] if y <= 8 else yel[0])
            elif x == hx1 and y >= 10:
                c.set(x, y, org[1])
            elif y <= 6:
                c.set(x, y, yel[5] if x <= 9 else yel[4])
            elif y <= 9:
                c.set(x, y, yel[4] if x <= 9 else yel[3])
            else:
                # Neck tucking into chest ruff
                c.set(x, y, yel[4] if x <= 8 else (yel[3] if x == 9 else org[3]))

    # Cute ear-feather tuft on near-left cheek (x=5..6, y=8..9)
    c.set(5, 8, yel[4]); c.set(6, 8, yel[5]); c.set(5, 9, yel[2])

    # Expressive large dark JRPG bird eye at x=9..10, y=7..8 with crisp catchlight!
    c.set(9, 7, wht[6])     # lively pearl catchlight
    c.set(10, 7, nav[1])    # deep sapphire-indigo upper iris
    c.set(9, 8, ink[0])     # dark pupil (no #000000!)
    c.set(10, 8, ink[0])    # dark pupil core
    c.set(8, 8, yel[2])     # soft lower-lid contour

    # Warm Curved Orange Chocobo Beak projecting 3/4 forward-right (x=11..14, y=7..11)
    beak_px = [
        (11, 7, org[3]), (12, 7, org[2]),
        (11, 8, org[5]), (12, 8, org[4]), (13, 8, org[3]), (14, 8, org[1]),
        (11, 9, org[4]), (12, 9, org[5]), (13, 9, org[4]), (14, 9, org[2]),
        (11, 10, org[2]), (12, 10, org[3]), (13, 10, org[2]), (14, 10, org[0]),  # hooked beak tip!
        (11, 11, wood[2]), (12, 11, org[1]),                                     # lower mandible shadow
    ]
    for bx, by, bcol in beak_px:
        c.set(bx, by, bcol)

    return c.save("ai-ogv2-chocobo.png")


# =============================================================================
# 2. ai-ogv2-elven-harp.png (16x32, 1x2)
# Graceful 3/4 angled ornate elven concert harp with emerald leaf crown & strings
# =============================================================================
def gen_elven_harp() -> Path:
    c = Canvas(16, 32)
    crm, straw, yel = R["cream"], R["straw"], R["yellow"]
    ced, wood = R["cedar"], R["wood"]
    grn, tel = R["green"], R["teal"]
    wht, cw, ink = R["white"], R["coolwhite"], R["ink"]

    # --- Soft 3/4 Diagonal Floor Shadow (y=26..30, x=1..15) ---
    for y in range(26, 31):
        for x in range(1, 15):
            # Angled from front-left pillar foot (x=3, y=29) to back-right soundbox foot (x=12, y=27)
            center_y = 29.0 - (x - 3) * 0.18
            if abs(y - center_y) <= 1.5 and 2 <= x <= 14:
                c.shadow(x, y, core=(abs(y - center_y) <= 0.85 and 3 <= x <= 13))

    # --- 3/4 Sculpted Pedestal Base (x=2..14, y=25..29) ---
    # Stepped diagonally: front-left pillar foot sits forward (y=27..29), soundbox heel sits back-right (y=25..27)
    # Back-right pedestal block under soundbox (x=8..14, y=25..27)
    c.hline(9, 13, 25, crm[5])     # 3/4 top bevel of rear pedestal
    c.set(8, 25, yel[4]); c.set(14, 25, wood[1])
    c.hline(8, 13, 26, yel[3])     # gilded side molding
    c.set(14, 26, wood[0])
    c.hline(8, 13, 27, wood[1])

    # Front-left sculpted ivory-and-gold pedestal base (x=2..10, y=26..29)
    c.hline(3, 9, 26, wht[6])      # bright sunlit 3/4 top deck of pedestal!
    c.set(2, 26, crm[1]); c.set(10, 26, crm[4])
    c.hline(2, 10, 27, crm[5])     # beveled ivory molding
    c.set(2, 27, wood[1]); c.set(9, 27, yel[3]); c.set(10, 27, wood[1])
    c.hline(2, 9, 28, yel[3])      # carved pale-gold base apron
    c.set(2, 28, wood[0]); c.set(9, 28, wood[0])
    # Gleaming brass harp tuning pedals peeking out at front base
    c.set(5, 28, yel[5]); c.set(7, 28, yel[5])
    c.hline(3, 8, 29, wood[0])

    # --- Shimmering Fine Vertical Strings (drawn inside frame x=5..10, y=6..25) ---
    # Airy transparent 1px spacing between strings so floor tiles show through naturally!
    string_defs = [
        (5, 6, 25, wht[6], cw[4]),      # bright silver treble/long string
        (7, 7, 25, yel[5], straw[4]),   # golden harmonic F-string
        (9, 8, 24, cw[5], crm[4]),      # pearl-ivory string with subtle sheen
    ]
    for sx, sy0, sy1, hi_col, base_col in string_defs:
        for sy in range(sy0, sy1 + 1):
            # Diagonal sunlit shimmer band across strings
            shimmer = (11 <= (sx + sy) <= 14) or (21 <= (sx + sy) <= 23)
            c.set(sx, sy, hi_col if shimmer else base_col)
    # One more short upper string near soundbox throat at x=10, y=9..16
    for sy in range(9, 17):
        c.set(10, sy, yel[5] if sy in (10, 11) else straw[3])

    # --- Tapered 3/4 Volumetric Soundbox on Right (x=8..14, y=7..25) ---
    # Soundbox widens toward base AND shows TWO distinct 3/4 planes:
    #   Left plane = sunlit ivory-spruce soundboard facing strings;
    #   Right plane = carved golden-cedar side body depth!
    for y in range(7, 26):
        # Taper inner string-edge from x=11 (top y=7) down to x=8 (bottom y=25)
        lx = 11 - (y - 7) // 6
        rx = 13 if y < 14 else 14
        for x in range(lx, rx + 1):
            if x == rx:
                c.set(x, y, wood[1] if y < 18 else wood[0])  # tinted dark walnut outer edge
            elif x == lx:
                # Sunlit ivory soundboard edge where strings anchor
                is_soundhole = (y in (12, 17, 22))
                c.set(x, y, wood[2] if is_soundhole else crm[6])
            elif x == lx + 1:
                # Soundboard 3/4 face
                c.set(x, y, wht[6] if y < 13 else crm[5])
            else:
                # Volumetric 3/4 right side-rib in warm gold & cedar wood!
                c.set(x, y, yel[3] if (y % 4 == 0) else (ced[4] if y < 18 else ced[3]))

    # --- Curved Carved Pale-Gold & Ivory Forepillar on Front-Left (x=1..5, y=4..26) ---
    for y in range(4, 27):
        # Subtle graceful outward S-bow on the elven pillar (bowing left at y=9..18)
        px = 1 if (9 <= y <= 18) else 2
        c.set(px, y, crm[0] if y < 16 else wood[1])                 # soft tinted left outline
        # Fluted pale-gold & ivory column highlight
        if y in (8, 14, 20):
            # Carved golden vine-ring bands wrapping pillar
            c.set(px + 1, y, yel[5])
            c.set(px + 2, y, yel[3])
        else:
            c.set(px + 1, y, wht[6] if y < 13 else crm[6])          # sunlit ivory front ridge
            c.set(px + 2, y, yel[4] if (y % 2 == 0) else crm[4])    # warm pale-gold 3/4 side face
        c.set(px + 3, y, straw[1] if y < 18 else wood[2])           # inner shadow facing strings

    # Small sylvan leaf scroll carved at base of pillar (x=3..5, y=24..25)
    c.set(3, 24, grn[4]); c.set(4, 24, yel[5]); c.set(4, 25, grn[3]); c.set(5, 25, yel[4])

    # --- Sweeping S-Curved Harmonic Neck & Carved Emerald/Leaf Elven Crown (y=1..8, x=1..13) ---
    # Graceful harmonic arch sweeping from high crown (x=2..6, y=1..4) down to soundbox shoulder (x=11..13, y=6..8)
    neck_px = [
        # Crown scroll apex & golden leaf finial (y=1..3)
        (3, 1, straw[0]), (4, 1, straw[0]), (5, 1, straw[0]),
        (2, 2, straw[0]), (3, 2, wht[6]), (4, 2, yel[5]), (5, 2, grn[5]), (6, 2, grn[2]),
        (1, 3, straw[0]), (2, 3, yel[5]), (3, 3, grn[5]), (4, 3, grn[4]), (5, 3, tel[4]), (6, 3, yel[4]), (7, 3, straw[0]),
        # Emerald leaf & jewel set into crown scroll + sweeping 3/4 neck top edge (y=4..7)
        (2, 4, grn[2]), (3, 4, grn[4]), (4, 4, yel[5]), (5, 4, crm[6]), (6, 4, wht[6]), (7, 4, yel[5]), (8, 4, straw[0]),
        (5, 5, straw[1]), (6, 5, yel[4]), (7, 5, crm[6]), (8, 5, wht[6]), (9, 5, yel[5]), (10, 5, yel[4]), (11, 5, straw[0]),
        (7, 6, straw[1]), (8, 6, yel[3]), (9, 6, yel[4]), (10, 6, crm[6]), (11, 6, yel[5]), (12, 6, yel[3]), (13, 6, wood[1]),
        (9, 7, straw[1]), (10, 7, yel[3]), (11, 7, yel[4]), (12, 7, crm[5]),
    ]
    for nx, ny, ncol in neck_px:
        c.set(nx, ny, ncol)

    return c.save("ai-ogv2-elven-harp.png")


# =============================================================================
# 3. ai-ogv2-magitek-armor.png (32x48, 2x3)
# Iconic 16-bit JRPG 3/4 top-down steampunk/magitek bipedal walker armor
# =============================================================================
def gen_magitek_armor() -> Path:
    c = Canvas(32, 48)
    kaw, kuro, steel = R["kawara"], R["kuro"], R["steel"]
    yel, org = R["yellow"], R["orange"]
    tel, gls, grn = R["teal"], R["glass"], R["green"]
    wood, wht, ink = R["wood"], R["white"], R["ink"]

    # --- Broad Grounded 2-Tone Floor Shadow under Walker & Clawed Feet (y=39..46, x=2..30) ---
    for y in range(39, 47):
        for x in range(2, 30):
            # Left foot ellipse (center 8, 43), right foot ellipse (center 23.5, 42), plus central hull shadow
            dl = ((x - 8.0) / 5.8) ** 2 + ((y - 43.2) / 2.8) ** 2
            dr = ((x - 23.5) / 5.8) ** 2 + ((y - 42.2) / 2.8) ** 2
            dc = ((x - 15.5) / 8.5) ** 2 + ((y - 42.0) / 2.6) ** 2
            d_min = min(dl, dr, dc)
            if d_min <= 1.0:
                c.shadow(x, y, core=(d_min <= 0.62))

    # =========================================================================
    # LAYER 1: DORSAL BRASS STEAM STACKS & REAR ENGINE COWL (y=2..9, x=9..22)
    # =========================================================================
    # Rear slate-steel boiler cowl visible behind canopy in 3/4 view
    c.hline(11, 20, 4, kuro[0])
    c.rect(11, 5, 20, 8, kaw[3])
    c.hline(12, 19, 5, kaw[5])

    # Twin Dorsal Brass Exhaust Stacks with foreshortened 3/4 oval openings (left x=9..12, right x=19..22)
    for sx, is_left in ((9, True), (19, False)):
        c.hline(sx + 1, sx + 2, 2, org[1])
        # 3/4 oval exhaust rim & dark flue bore at y=3
        c.set(sx, 3, org[2]); c.set(sx + 1, 3, ink[0]); c.set(sx + 2, 3, ink[0]); c.set(sx + 3, 3, org[1])
        c.set(sx, 4, yel[5] if is_left else yel[4])
        c.set(sx + 1, 4, yel[4]); c.set(sx + 2, 4, org[3]); c.set(sx + 3, 4, org[0])
        for sy in range(5, 9):
            c.set(sx, sy, kuro[1])
            c.set(sx + 1, sy, yel[4] if is_left else org[4])
            c.set(sx + 2, sy, org[2])
            c.set(sx + 3, sy, kuro[0])

    # =========================================================================
    # LAYER 2: HEAVY ARTICULATED MECHANICAL LEGS & 3-CLAWED FEET (y=27..44)
    # Staggered 1px vertically (left foot y=44, right foot y=43) for natural 3/4 stance
    # =========================================================================
    # Central Pelvis / Hip Gyro Block (x=11..20, y=26..32)
    c.rect(11, 26, 20, 31, kuro[2])
    c.hline(11, 20, 26, ink[0])     # deep under-hull shadow
    c.vline(11, 26, 31, kuro[0]); c.vline(20, 26, 31, kuro[0])
    # Brass hydraulic hip pistons & armored groin plate
    c.vline(12, 27, 30, yel[4]); c.vline(19, 27, 30, org[3])
    c.rect(14, 27, 17, 31, kaw[3])
    c.hline(14, 17, 27, kaw[5])
    c.hline(14, 17, 29, yel[4])     # brass chevron stripe
    c.hline(13, 18, 32, kuro[0])

    for lx0, y_shift, is_left in ((4, 1, True), (19, 0, False)):
        # Upper Armored Thigh (x=lx0+1..lx0+7, y=28+s..33+s)
        ty0 = 28 + y_shift
        for y in range(ty0, ty0 + 6):
            c.set(lx0 + 1, y, kuro[0])
            c.set(lx0 + 2, y, kaw[5] if is_left else kaw[4])
            c.set(lx0 + 3, y, kaw[4] if is_left else kaw[3])
            c.set(lx0 + 4, y, kaw[3] if is_left else kuro[3])
            c.set(lx0 + 5, y, kuro[2])
            c.set(lx0 + 6, y, kuro[0])

        # Heavy Brass & Steel Knee Servo Joint (y=33+s..35+s)
        ky = 33 + y_shift
        c.hline(lx0 + 1, lx0 + 6, ky, kuro[0])
        c.set(lx0 + 2, ky, yel[5] if is_left else yel[4])
        c.set(lx0 + 3, ky, yel[4]); c.set(lx0 + 4, ky, org[3]); c.set(lx0 + 5, ky, org[1])
        c.set(lx0 + 1, ky + 1, kuro[1])
        c.set(lx0 + 2, ky + 1, steel[6] if is_left else steel[5])  # gleaming knee bolt
        c.set(lx0 + 3, ky + 1, yel[3]); c.set(lx0 + 4, ky + 1, org[2]); c.set(lx0 + 5, ky + 1, kuro[1])
        c.set(lx0 + 6, ky + 1, kuro[0])

        # Flared Armored Shin Greave with Brass Trim (y=35+s..39+s)
        sy0 = 35 + y_shift
        for y in range(sy0, sy0 + 5):
            c.set(lx0, y, kuro[0])
            c.set(lx0 + 1, y, steel[5] if (is_left and y == sy0) else kaw[5] if is_left else kaw[4])
            c.set(lx0 + 2, y, kaw[4])
            c.set(lx0 + 3, y, yel[4] if y == sy0 + 1 else kaw[3])  # vertical brass shin ridge
            c.set(lx0 + 4, y, kuro[3])
            c.set(lx0 + 5, y, kuro[2])
            c.set(lx0 + 6, y, kuro[1])
            c.set(lx0 + 7, y, kuro[0])

        # Wide Splayed 3-Clawed Mechanical Foot Viewed in 3/4 Top-Down (y=40+s..43+s)
        fy = 40 + y_shift
        # 3/4 armored ankle bridge
        c.hline(lx0 - 1, lx0 + 8, fy, kuro[0])
        c.hline(lx0, lx0 + 7, fy, kaw[5] if is_left else kaw[4])
        c.set(lx0 + 3, fy, yel[4]); c.set(lx0 + 4, fy, org[3])     # brass ankle clamp
        # Three distinct splayed mechanical claws (inner, center-forward, outer)
        for cy_off in (1, 2):
            yy = fy + cy_off
            # Outer-left claw
            c.set(lx0 - 1, yy, kuro[0])
            c.set(lx0, yy, steel[5] if cy_off == 1 else steel[4])
            c.set(lx0 + 1, yy, kuro[2])
            # Center heavy claw (projects 1px further forward!)
            c.set(lx0 + 2, yy, kuro[0])
            c.set(lx0 + 3, yy, steel[6] if (is_left and cy_off == 1) else steel[5])
            c.set(lx0 + 4, yy, steel[4] if cy_off == 1 else kaw[3])
            c.set(lx0 + 5, yy, kuro[1])
            # Outer-right claw
            c.set(lx0 + 6, yy, steel[4] if cy_off == 1 else kuro[3])
            c.set(lx0 + 7, yy, kuro[2])
            c.set(lx0 + 8, yy, kuro[0])
        # Grounded claw tips
        c.hline(lx0 - 1, lx0 + 1, fy + 3, kuro[0])
        c.hline(lx0 + 2, lx0 + 5, fy + 3, steel[3])
        c.set(lx0 + 2, fy + 3, kuro[0]); c.set(lx0 + 5, fy + 3, kuro[0])
        if fy + 4 < 48:
            c.hline(lx0 + 2, lx0 + 5, fy + 4, kuro[0])
        c.hline(lx0 + 6, lx0 + 8, fy + 3, kuro[0])

    # =========================================================================
    # LAYER 3: UPPER 3/4 ARMORED CANOPY, PILOT HATCH & FRONT MANA CORE HULL
    # =========================================================================
    # Broad Rounded 3/4 Upper Carapace / Canopy Dome (x=8..23, y=6..15)
    for y in range(6, 16):
        inset = 2 if y == 6 else (1 if y in (7, 8) else 0)
        x0, x1 = 8 + inset, 23 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 6:
                c.set(x, y, kuro[0])
            elif y == 14:
                # Gleaming riveted brass brow band framing the upper canopy!
                c.set(x, y, yel[5] if x in (10, 13, 18, 21) else (yel[4] if x < 17 else org[3]))
            elif y == 15:
                c.set(x, y, org[1] if x < 17 else kuro[0])
            else:
                # Curved slate-blue steel 3/4 top carapace lit from top-left
                if x + y <= 20:
                    c.set(x, y, kaw[6] if (x <= 11 and y <= 9) else kaw[5])
                elif x >= 20:
                    c.set(x, y, kaw[3] if y <= 11 else kuro[3])
                else:
                    c.set(x, y, kaw[4])

    # Recessed 3/4 Cockpit Hatch & Pilot Console seen from above (x=11..20, y=7..12)
    c.rect(11, 7, 20, 12, ink[0])
    c.hline(11, 20, 7, org[2])       # rear brass hatch coaming
    c.vline(11, 8, 11, org[2])       # left brass coaming
    c.vline(20, 8, 11, yel[4])       # right inner brass lip catching light
    c.hline(12, 19, 12, yel[5])      # sunlit front cockpit windscreen/coaming lip!
    # Leather pilot headrest & glowing magitek HUD gauges inside cockpit well
    c.rect(14, 8, 17, 10, wood[3])
    c.hline(14, 17, 8, wood[5])      # top of pilot seat headrest
    c.set(12, 10, kuro[2]); c.set(19, 10, kuro[2])
    c.set(13, 11, grn[5])            # glowing emerald HUD pip
    c.set(15, 11, gls[6]); c.set(16, 11, tel[4])  # cyan mana horizon bar
    c.set(18, 11, yel[5])            # amber pressure pip

    # --- Brass-Trimmed Slate-Steel Front Hull & Glowing Mana Core Lens (x=8..23, y=16..27) ---
    for y in range(16, 28):
        taper = 1 if y >= 25 else 0
        x0, x1 = 8 + taper, 23 - taper
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 27:
                c.set(x, y, kuro[0])
            elif x == x0 + 1:
                c.set(x, y, yel[4] if y in (17, 21, 24) else kaw[5])  # left armored hull cheek + brass rivets
            elif x == x1 - 1:
                c.set(x, y, org[3] if y in (17, 21, 24) else kuro[2])
            elif y >= 25:
                # Lower armored chin grille with dark vent louvers
                c.set(x, y, ink[0] if (x % 2 == 1 and y == 25) else kuro[3])
            else:
                c.set(x, y, kaw[4] if x < 16 else kaw[3])

    # Octagonal Riveted Brass Bezel around Chest Mana Core (x=11..20, y=16..24)
    for y in range(16, 25):
        for x in range(11, 21):
            if y in (16, 24) and x in (11, 20):
                continue
            if y == 16:
                c.set(x, y, yel[5] if x < 17 else yel[4])
            elif y == 24:
                c.set(x, y, org[2] if x < 17 else org[1])
            elif x == 11:
                c.set(x, y, yel[4])
            elif x == 20:
                c.set(x, y, org[2])

    # Luminous Teal/Cyan Magitek Mana Core Lens (x=12..19, y=17..23)
    for y in range(17, 24):
        for x in range(12, 20):
            dx = x - 15.5
            dy = y - 20.0
            r2 = dx * dx + (dy * 1.15) ** 2
            if r2 > 13.5:
                c.set(x, y, gls[0])          # dark armored lens socket corner
            elif (x, y) in ((14, 18), (15, 18), (14, 19)):
                c.set(x, y, wht[6])          # brilliant pearl lens specular gleam!
            elif r2 <= 3.2:
                c.set(x, y, gls[6] if x <= 15 else tel[5])
            elif r2 <= 7.2:
                c.set(x, y, tel[4] if (x + y) % 2 == 0 else gls[5])
            elif r2 <= 10.8:
                c.set(x, y, tel[2] if y >= 21 else gls[3])
            else:
                c.set(x, y, tel[1])

    # =========================================================================
    # LAYER 4: DOMED 3/4 SHOULDER PAULDRONS & TWIN SIDE CANNONS/ARMS
    # =========================================================================
    # Domed Heavy Shoulder Pauldrons Viewed from Above (left x=2..8, right x=23..29, y=9..19)
    for px0, is_left in ((2, True), (23, False)):
        for y in range(9, 20):
            row_in = 2 if y == 9 else (1 if y in (10, 19) else 0)
            sx0 = px0 + row_in
            sx1 = px0 + 6 - row_in
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1) or y == 9:
                    c.set(x, y, kuro[0])
                elif y == 18:
                    # Curved brass pauldron skirt rim + rivets
                    c.set(x, y, yel[5] if (x % 2 == 0 and is_left) else (yel[4] if is_left else org[3]))
                elif y == 19:
                    c.set(x, y, org[1] if is_left else kuro[0])
                else:
                    # Rounded 3/4 upper dome shading
                    rel_x = x - px0
                    if is_left and rel_x in (1, 2) and y <= 13:
                        c.set(x, y, steel[6] if (rel_x == 2 and y == 11) else kaw[6])
                    elif (is_left and rel_x <= 4 and y <= 15) or (not is_left and rel_x <= 2 and y <= 13):
                        c.set(x, y, kaw[5] if is_left else kaw[4])
                    elif rel_x >= 5:
                        c.set(x, y, kuro[2])
                    else:
                        c.set(x, y, kaw[4] if is_left else kaw[3])

    # Left Arm: Heavy Riveted Magitek Beam Cannon with Glowing Cyan Muzzle (x=1..7, y=19..31)
    for y in range(19, 29):
        c.set(1, y, kuro[0])
        if y in (21, 25):
            # Brass cooling rings around cannon barrel
            c.set(2, y, yel[5]); c.set(3, y, yel[4]); c.set(4, y, org[3]); c.set(5, y, org[2]); c.set(6, y, kuro[0])
        else:
            c.set(2, y, steel[5])   # cylindrical sunlit left highlight
            c.set(3, y, kaw[5] if y < 24 else kaw[4])
            c.set(4, y, kaw[3])
            c.set(5, y, kuro[2])
            c.set(6, y, kuro[0])
    # Foreshortened 3/4 Magitek Cannon Muzzle Ring & Cyan Plasma Glow (y=28..31, x=1..6)
    c.hline(1, 6, 28, yel[4]); c.set(1, 28, kuro[0]); c.set(6, 28, kuro[0])
    c.set(1, 29, kuro[0]); c.set(2, 29, tel[4]); c.set(3, 29, gls[6]); c.set(4, 29, tel[3]); c.set(5, 29, ink[0]); c.set(6, 29, kuro[0])
    c.set(1, 30, kuro[0]); c.set(2, 30, tel[2]); c.set(3, 30, tel[4]); c.set(4, 30, ink[0]); c.set(5, 30, yel[3]); c.set(6, 30, kuro[0])
    c.hline(2, 5, 31, kuro[0])

    # Right Arm: Riveted Vulcan / Heavy Claw Manipulator Pod (x=24..30, y=19..31)
    for y in range(19, 28):
        c.set(25, y, kuro[0])
        if y in (21, 25):
            c.set(26, y, yel[4]); c.set(27, y, org[3]); c.set(28, y, org[2]); c.set(29, y, org[1]); c.set(30, y, kuro[0])
        else:
            c.set(26, y, kaw[4])
            c.set(27, y, kaw[3])
            c.set(28, y, kuro[3])
            c.set(29, y, kuro[1])
            c.set(30, y, kuro[0])
    # Twin Articulated Steel Pincer Claws at bottom of right arm (y=28..31)
    c.hline(25, 30, 28, steel[4]); c.set(25, 28, kuro[0]); c.set(30, 28, kuro[0])
    c.set(25, 29, kuro[0]); c.set(26, 29, steel[5]); c.set(27, 29, ink[0]); c.set(28, 29, ink[0]); c.set(29, 29, steel[3]); c.set(30, 29, kuro[0])
    c.set(25, 30, kuro[0]); c.set(26, 30, steel[4]); c.set(29, 30, kuro[3]); c.set(30, 30, kuro[0])
    c.set(26, 31, kuro[0]); c.set(29, 31, kuro[0])

    return c.save("ai-ogv2-magitek-armor.png")


# =============================================================================
# 4. ai-ogv2-rocking-horse.png (16x32, 1x2)
# Cute 3/4 nursery wooden rocking horse with BOTH rockers, saddle top & wood depth
# =============================================================================
def gen_rocking_horse() -> Path:
    c = Canvas(16, 32)
    ced, wood, fw = R["cedar"], R["wood"], R["floorwood"]
    crm, wht = R["cream"], R["white"]
    red, yel, org = R["red"], R["yellow"], R["orange"]
    ink = R["ink"]

    # --- Soft 2-Tone Floor Shadow beneath Dual Rockers (y=25..30, x=1..15) ---
    for y in range(25, 31):
        for x in range(1, 15):
            dx = (x - 8.0) / 6.8
            dy = (y - 27.8) / 2.6
            if dx * dx + dy * dy <= 1.0:
                c.shadow(x, y, core=(dx * dx + dy * dy <= 0.58))

    # --- 1) Far-Right Curved Wooden Rocker (stepped higher at y=22..25 for 3/4 read!) ---
    far_rocker = [
        (4, 22, wood[2]), (5, 23, ced[4]),
        (6, 24, ced[4]), (7, 24, wood[4]),
        (8, 25, wood[4]), (9, 25, wood[4]), (10, 25, wood[4]), (11, 25, ced[4]),
        (12, 24, ced[4]), (13, 24, ced[5]),
        (14, 23, ced[5]), (15, 22, wood[2]),
    ]
    for rx, ry, rcol in far_rocker:
        c.set(rx, ry, rcol)
        c.set(rx, ry + 1, wood[1])

    # Wooden cross-stretchers linking far rocker to near rocker in 3/4 perspective!
    # Rear stretcher (x=3..6, y=24..27) & Front footrest stretcher (x=10..13, y=25..28)
    c.set(4, 25, fw[4]); c.set(5, 24, fw[3]); c.set(3, 26, fw[4])
    c.set(11, 27, fw[4]); c.set(12, 26, fw[5]); c.set(13, 25, fw[3])

    # Far-side wooden legs (back-right & front-right legs reaching far rocker)
    c.set(6, 19, wood[3]); c.set(6, 20, wood[3]); c.set(6, 21, wood[2]); c.set(6, 22, wood[2]); c.set(6, 23, wood[1])
    c.set(11, 19, wood[3]); c.set(12, 20, wood[3]); c.set(12, 21, wood[2]); c.set(13, 22, wood[2]); c.set(13, 23, wood[1])

    # --- 2) Volumetric 3/4 Painted Chestnut & Cream Wooden Horse Body (x=3..12, y=13..20) ---
    # Fluffy carved flaxen-gold tail arching off back-left rump (x=1..4, y=12..19)
    tail_px = [
        (2, 12, wood[1]), (3, 12, yel[4]),
        (1, 13, wood[1]), (2, 13, yel[5]), (3, 13, crm[6]),
        (1, 14, wood[1]), (2, 14, yel[4]), (3, 14, org[4]),
        (1, 15, wood[0]), (2, 15, org[3]), (3, 15, wood[3]),
        (1, 16, wood[0]), (2, 16, yel[3]),
        (2, 17, wood[1]),
    ]
    for tx, ty, tcol in tail_px:
        c.set(tx, ty, tcol)

    # Barrel wooden torso angled 3/4 forward-right (showing rump top, saddle top & rounded chest!)
    for y in range(13, 20):
        x0 = 4 if y in (13, 19) else 3
        x1 = 11 if y == 13 else (12 if y <= 18 else 10)
        for x in range(x0, x1 + 1):
            if x == x0 or (y == 19 and x not in (4, 5, 9, 10)):
                c.set(x, y, wood[1] if y < 18 else wood[0])
            elif x == x1:
                c.set(x, y, wood[1])
            elif y <= 15:
                # 3/4 upper rump & chest plane catching warm top-left light
                c.set(x, y, crm[6] if (x == 4 and y == 14) else (ced[6] if x <= 8 else ced[5]))
            elif y <= 17:
                # Painted nursery dapple spots on warm chestnut-cedar flank
                is_dapple = (x, y) in ((4, 16), (5, 17))
                c.set(x, y, crm[5] if is_dapple else (ced[5] if x <= 7 else ced[4]))
            else:
                c.set(x, y, wood[4] if x <= 7 else wood[3])

    # --- 3) Tiny Red Stitched Saddle with Visible 3/4 Seat Top (x=5..9, y=13..18) ---
    # Saddle 3/4 top seat, raised pommel (x=9, y=13) & cantle (x=5, y=13)
    c.set(5, 13, red[4]); c.set(6, 13, red[3]); c.set(7, 13, red[3]); c.set(8, 13, red[4]); c.set(9, 13, red[5])
    c.set(5, 14, red[5]); c.set(6, 14, red[4]); c.set(7, 14, red[4]); c.set(8, 14, red[5]); c.set(9, 14, red[3])
    # Hanging near-side saddle skirt with cream/gold stitch border (y=15..17, x=6..8)
    c.set(6, 15, red[3]); c.set(7, 15, red[3]); c.set(8, 15, red[2])
    c.set(6, 16, crm[6]); c.set(7, 16, red[2]); c.set(8, 16, yel[4])  # stitch dots!
    c.set(7, 17, wood[1])                                              # cinch strap
    c.set(7, 18, yel[5])                                               # tiny brass stirrup!

    # --- 4) Carved Horse Neck, Head, Both Ears & Tufted Mane (x=6..14, y=5..14) ---
    # Two pricked wooden ears showing 3/4 head rotation!
    c.set(8, 5, wood[1]); c.set(9, 5, ced[6])    # near-left ear
    c.set(11, 5, wood[1]); c.set(11, 6, ced[5])  # far-right ear

    # Tufted golden-amber mane cascading down back-left of neck (x=6..9, y=6..12)
    mane_px = [
        (7, 6, yel[4]), (8, 6, yel[5]),
        (6, 7, wood[2]), (7, 7, yel[5]), (8, 7, org[4]),
        (6, 8, wood[1]), (7, 8, yel[4]), (8, 8, yel[5]),
        (6, 9, wood[2]), (7, 9, org[4]), (8, 9, yel[4]),
        (6, 10, wood[1]), (7, 10, yel[5]),
        (6, 11, org[3]), (7, 11, yel[4]),
        (7, 12, org[3]),
    ]
    for mx, my, mcol in mane_px:
        c.set(mx, my, mcol)

    # Sculpted 3/4 Horse Head & Neck turned forward-right (x=8..14, y=6..13)
    head_px = [
        (9, 6, ced[6]), (10, 6, ced[5]),
        (9, 7, ced[6]), (10, 7, ced[5]), (11, 7, wht[6]), (12, 7, wood[2]),
        (9, 8, ced[5]), (10, 8, ink[0]), (11, 8, ced[5]), (12, 8, wht[6]), (13, 8, wood[2]),  # (10,8) expressive button eye + white nose blaze!
        (8, 9, crm[6]), (9, 9, ced[5]), (10, 9, red[3]), (11, 9, ced[5]), (12, 9, crm[6]), (13, 9, ced[4]), (14, 9, wood[1]),  # (8,9) wooden hand-grip peg + red bridle!
        (8, 10, yel[4]), (9, 10, ced[5]), (10, 10, ced[4]), (11, 10, red[3]), (12, 10, yel[5]), (13, 10, crm[5]), (14, 10, wood[1]),  # (12,10) brass bridle bit + soft muzzle!
        (8, 11, ced[5]), (9, 11, ced[5]), (10, 11, ced[4]), (11, 11, wood[3]), (12, 11, wood[1]), (13, 11, wood[1]),
        (8, 12, ced[5]), (9, 12, ced[4]), (10, 12, ced[4]), (11, 12, wood[2]),
        (8, 13, ced[5]), (9, 13, ced[5]), (10, 13, ced[4]), (11, 13, wood[2]),
    ]
    for hx, hy, hcol in head_px:
        c.set(hx, hy, hcol)

    # --- 5) Near-Left Splayed Wooden Legs & Front Curved Wooden Rocker (y=19..29) ---
    # Rear-left splayed leg (x=3..5, y=19..26)
    c.set(4, 19, ced[5]); c.set(5, 19, wood[3])
    c.set(4, 20, ced[5]); c.set(5, 20, wood[2])
    c.set(3, 21, wood[1]); c.set(4, 21, ced[4])
    c.set(3, 22, wood[1]); c.set(4, 22, ced[5])
    c.set(3, 23, ced[5]); c.set(4, 23, wood[3])
    c.set(3, 24, ced[4]); c.set(3, 25, ced[5])

    # Front-left splayed leg (x=9..11, y=19..27)
    c.set(9, 19, ced[5]); c.set(10, 19, wood[3])
    c.set(9, 20, ced[5]); c.set(10, 20, wood[3])
    c.set(9, 21, wood[2]); c.set(10, 21, ced[5])
    c.set(10, 22, ced[5]); c.set(11, 22, wood[2])
    c.set(10, 23, ced[4]); c.set(11, 23, wood[2])
    c.set(10, 24, ced[5]); c.set(10, 25, ced[4]); c.set(10, 26, ced[5])

    # Near/Front-Left Curved Wooden Rocker (x=1..13, y=24..29 — 3px below far rocker!)
    near_rocker = [
        (1, 24, wood[1]), (1, 25, ced[5]),
        (2, 26, ced[6]), (3, 27, ced[6]),
        (4, 27, ced[5]), (5, 28, ced[6]), (6, 28, fw[5]), (7, 28, fw[5]), (8, 28, ced[6]), (9, 28, ced[5]),
        (10, 27, ced[6]), (11, 27, ced[5]),
        (12, 26, ced[6]), (13, 25, ced[5]), (13, 24, wood[2]),
    ]
    for rx, ry, rcol in near_rocker:
        c.set(rx, ry, rcol)
        c.set(rx, ry + 1, wood[0] if 4 <= rx <= 10 else wood[1])

    return c.save("ai-ogv2-rocking-horse.png")


# =============================================================================
# 5. ai-ogv2-stained-glass.png (16x32, 1x2)
# Gothic cathedral lancet stained-glass window with stone arch, reveal & sill
# =============================================================================
def gen_stained_glass() -> Path:
    c = Canvas(16, 32)
    stn, con, pav = R["stone"], R["concrete"], R["pavement"]
    blu, nav, gls = R["blue"], R["navy"], R["glass"]
    red, mapl = R["red"], R["maple"]
    yel, org, grn, tel = R["yellow"], R["orange"], R["green"], R["teal"]
    kuro, wht, crm, ink = R["kuro"], R["white"], R["cream"], R["ink"]

    # --- Pointed Gothic Carved Stone Arch Surround (x=1..14, y=1..26) ---
    for y in range(1, 27):
        if y == 1:
            ox0, ox1 = 7, 8
        elif y == 2:
            ox0, ox1 = 5, 10
        elif y == 3:
            ox0, ox1 = 4, 11
        elif y in (4, 5):
            ox0, ox1 = 3, 12
        elif y in (6, 7):
            ox0, ox1 = 2, 13
        else:
            ox0, ox1 = 1, 14

        for x in range(ox0, ox1 + 1):
            if x == ox0 or (y <= 3 and x in (ox0, ox1)):
                c.set(x, y, pav[0] if x == ox1 else stn[1])
            elif x == ox1:
                c.set(x, y, pav[0])
            else:
                mortar = (y in (8, 13, 18, 23))
                if mortar:
                    c.set(x, y, pav[2] if x < 9 else pav[1])
                elif x <= 4 and y < 22:
                    c.set(x, y, con[6] if (x == 2 and y < 14) else stn[5])
                elif x >= 11:
                    c.set(x, y, stn[3] if x == 12 else stn[2])
                else:
                    c.set(x, y, stn[4])

    # --- Recessed 3/4 Inner Window Reveal + Lancet Jewel Mosaic Glass (y=4..25) ---
    for y in range(4, 26):
        if y == 4:
            gx0, gx1 = 7, 8
        elif y == 5:
            gx0, gx1 = 6, 9
        elif y in (6, 7):
            gx0, gx1 = 5, 10
        else:
            gx0, gx1 = 4, 11

        # 3/4 Recessed Stone Jamb Reveal: left inner reveal in shadow, right inner reveal sunlit!
        c.set(gx0 - 1, y, pav[1])
        c.set(gx1 + 1, y, con[5] if y >= 8 else stn[4])

        # Outer dark slate/indigo iron window frame border (NOT #000000!)
        for x in range(gx0, gx1 + 1):
            c.set(x, y, nav[0])

    # Rich Jewel-Toned Lancet Stained Glass & Dark Lead Cames (x=4..11, y=5..25)
    # 1) Upper Pointed Lancet Apex & Golden Halo Rosette (y=5..11)
    lancet_top = [
        # Sapphire pointed apex
        (7, 5, blu[4]), (8, 5, blu[3]),
        (6, 6, blu[5]), (7, 6, wht[6]), (8, 6, blu[4]), (9, 6, blu[2]),
        # Dark slate lead ring framing top halo rosette
        (5, 7, blu[3]), (6, 7, nav[0]), (7, 7, yel[5]), (8, 7, yel[4]), (9, 7, nav[0]), (10, 7, blu[2]),
        (5, 8, nav[0]), (6, 8, yel[5]), (7, 8, wht[6]), (8, 8, yel[5]), (9, 8, org[4]), (10, 8, nav[0]),
        (5, 9, nav[0]), (6, 9, yel[4]), (7, 9, yel[5]), (8, 9, org[4]), (9, 9, org[3]), (10, 9, nav[0]),
        (5, 10, tel[4]), (6, 10, nav[0]), (7, 10, org[3]), (8, 10, org[2]), (9, 10, nav[0]), (10, 10, tel[2]),
        # Arched lead cross-bar at y=11
        (4, 11, kuro[1]), (5, 11, nav[0]), (6, 11, tel[5]), (7, 11, nav[0]), (8, 11, nav[0]), (9, 11, tel[3]), (10, 11, nav[0]), (11, 11, kuro[1]),
    ]
    for lx, ly, lcol in lancet_top:
        c.set(lx, ly, lcol)

    # 2) Central Gothic Diamond & Ruby-Emerald-Cobalt Medallion (y=12..19, x=4..11)
    # Drawn with authentic diagonal & vertical slate-indigo lead cames (zero #000000!)
    medallion_rows = [
        # y=12..19 (8 columns: x=4..11)
        [blu[4], blu[5], nav[0], red[4], red[3], nav[0], blu[3], blu[2]],  # y=12 (upper cobalt + ruby)
        [blu[5], nav[0], red[5], wht[6], red[4], red[2], nav[0], blu[3]],  # y=13 (sunlit gleam on ruby!)
        [nav[0], red[4], red[5], yel[5], yel[4], red[3], red[2], nav[0]],  # y=14 (amber-gold heart center)
        [grn[4], nav[0], red[4], org[4], red[3], red[2], nav[0], grn[3]],  # y=15 (emerald side quarries)
        [grn[5], grn[4], nav[0], red[3], mapl[3], nav[0], grn[3], grn[2]], # y=16
        [nav[0], grn[4], tel[5], nav[0], nav[0], tel[3], grn[2], nav[0]],  # y=17 (lead X-came nexus)
        [blu[4], nav[0], gls[6], tel[4], tel[3], gls[4], nav[0], blu[2]],  # y=18 (sunlit aqua gleam!)
        [kuro[1], nav[0], nav[0], tel[3], tel[2], nav[0], nav[0], kuro[1]],# y=19 (horizontal saddle bar)
    ]
    for dy, row in enumerate(medallion_rows):
        y = 12 + dy
        for dx, col in enumerate(row):
            c.set(4 + dx, y, col)

    # 3) Lower Gothic Jewel Base Panes (y=20..25, x=4..11)
    lower_rows = [
        [blu[4], blu[5], nav[0], yel[5], org[4], nav[0], blu[3], blu[2]],  # y=20
        [blu[3], blu[4], nav[0], yel[4], org[3], nav[0], blu[3], blu[1]],  # y=21
        [nav[0], blu[3], nav[0], org[4], org[2], nav[0], blu[2], nav[0]],  # y=22
        [grn[4], nav[0], red[4], nav[0], nav[0], red[3], nav[0], grn[2]],  # y=23
        [grn[3], grn[4], red[3], red[4], red[2], mapl[2], grn[3], grn[1]], # y=24
        [kuro[1], nav[0], nav[0], nav[0], nav[0], nav[0], nav[0], kuro[1]],# y=25 (bottom lead sill channel)
    ]
    for dy, row in enumerate(lower_rows):
        y = 20 + dy
        for dx, col in enumerate(row):
            c.set(4 + dx, y, col)

    # --- Projecting Beveled 3/4 Stone Sill Ledge & Corbel Shadow (x=0..15, y=26..30) ---
    # 3/4 sunlit top face of stone window sill with faint jewel-light reflection!
    c.hline(0, 15, 26, pav[0])
    c.hline(1, 14, 26, con[6])
    c.set(5, 26, gls[6]); c.set(7, 26, crm[6]); c.set(8, 26, crm[5]); c.set(10, 26, stn[6])  # tinted light spill!
    # Front beveled sill molding (y=27..28)
    c.hline(0, 15, 27, stn[4])
    c.set(0, 27, pav[0]); c.set(15, 27, pav[0])
    c.hline(1, 8, 27, stn[5])
    c.hline(1, 14, 28, pav[1])
    # Carved stone corbel brackets & wall drop shadow under sill (y=29..30)
    c.hline(2, 13, 29, ink[0])
    c.set(2, 29, stn[3]); c.set(3, 29, pav[2])   # left stone corbel
    c.set(12, 29, stn[2]); c.set(13, 29, pav[1]) # right stone corbel
    c.hline(3, 12, 30, R["asphalt"][0])

    return c.save("ai-ogv2-stained-glass.png")


# =============================================================================
# 6. ai-ogv2-tall-stained-window.png (32x32, 2x2)
# Grand double-width gothic stained-glass rose/tracery cathedral window
# =============================================================================
def gen_tall_stained_window() -> Path:
    c = Canvas(32, 32)
    stn, con, pav = R["stone"], R["concrete"], R["pavement"]
    blu, nav, gls = R["blue"], R["navy"], R["glass"]
    red, mapl, pnk = R["red"], R["maple"], R["pink"]
    yel, org, grn, tel = R["yellow"], R["orange"], R["green"], R["teal"]
    kuro, wht, crm, ink = R["kuro"], R["white"], R["cream"], R["ink"]

    # --- 1) Grand Pointed Gothic Carved Stone Outer Archway (x=1..30, y=1..26) ---
    arch_bounds = {
        1: (14, 17),
        2: (11, 20),
        3: (9, 22),
        4: (7, 24),
        5: (6, 25),
        6: (5, 26),
        7: (4, 27),
        8: (3, 28),
        9: (2, 29),
        10: (2, 29),
    }
    glass_bounds = {
        4: (13, 18),
        5: (11, 20),
        6: (9, 22),
        7: (8, 23),
        8: (7, 24),
        9: (6, 25),
        10: (6, 25),
        11: (5, 26),
        12: (5, 26),
    }

    for y in range(1, 27):
        ox0, ox1 = arch_bounds.get(y, (1, 30))
        for x in range(ox0, ox1 + 1):
            if x == ox0:
                c.set(x, y, stn[1] if y < 16 else pav[0])
            elif x == ox1 or y == 1:
                c.set(x, y, pav[0])
            else:
                mortar = (y in (11, 16, 21)) or (y < 10 and (x + y) % 6 == 0)
                if mortar:
                    c.set(x, y, pav[2] if x < 16 else pav[1])
                elif x <= 4:
                    c.set(x, y, con[6] if (x == 2 and y < 18) else stn[5])
                elif x >= 27:
                    c.set(x, y, stn[3] if x == 28 else stn[2])
                else:
                    c.set(x, y, con[5] if x < 16 else stn[4])

    # Carved Gothic Column Capitals on Left (x=1..4) & Right (x=27..30) Jambs at y=12..13
    c.hline(2, 4, 12, con[6]); c.hline(2, 4, 13, pav[2])
    c.hline(27, 29, 12, stn[5]); c.hline(27, 29, 13, pav[1])

    # --- 2) Recessed 3/4 Window Reveal & Gothic Tracery Skeleton (y=4..25) ---
    for y in range(4, 26):
        gx0, gx1 = glass_bounds.get(y, (5, 26))
        # Left inner stone reveal in deep shadow; right inner stone reveal sunlit!
        c.set(gx0 - 1, y, pav[1])
        c.set(gx1 + 1, y, con[5] if y >= 10 else stn[5])
        # Fill base dark slate lead bed (zero #000000!)
        for x in range(gx0, gx1 + 1):
            c.set(x, y, nav[0])

    # Spandrel Sapphire & Amber Gothic Trefoils flanking the Rose Window (y=8..14)
    for y in range(8, 15):
        gx0, gx1 = glass_bounds.get(y, (5, 26))
        for x in range(gx0 + 1, gx1):
            # Outside the rose stone ring, paint deep sapphire spandrel glass with gold cusps
            dx = x - 15.5
            dy = y - 9.5
            r2 = dx * dx + dy * dy
            if r2 > 34.0:
                if (x in (7, 24) and y in (11, 12)):
                    c.set(x, y, yel[4] if x == 7 else org[3])
                else:
                    c.set(x, y, blu[3] if x < 16 else blu[2])

    # --- 3) Upper Circular Rose Window Tracery & Celestial Sun/Star Motif (center 15.5, 9.5) ---
    for y in range(4, 16):
        for x in range(9, 23):
            dx = x - 15.5
            dy = y - 9.5
            r2 = dx * dx + dy * dy
            if r2 > 36.5:
                continue
            elif r2 >= 24.5:
                # Carved circular stone rose tracery ring!
                c.set(x, y, con[5] if (dx + dy < 0) else (stn[4] if dx < 2 else pav[2]))
            elif r2 >= 18.0:
                # Dark slate outer lead ring inside stone rose
                c.set(x, y, nav[0])
            elif r2 <= 2.6:
                # Radiant white-gold celestial sun core (x=14..17, y=8..11)
                c.set(x, y, wht[6] if (dx + dy <= 0) else yel[5])
            elif r2 <= 6.5:
                # Inner golden-amber starburst corona
                is_cardinal = (abs(dx) < 0.6 or abs(dy) < 0.6)
                c.set(x, y, yel[5] if is_cardinal else org[4])
            else:
                # 8 Jewel Petals separated by radial slate lead spokes!
                on_hv_spoke = (abs(dx) < 0.55 and abs(dy) > 2.6) or (abs(dy) < 0.55 and abs(dx) > 2.6)
                on_diag_spoke = (abs(abs(dx) - abs(dy)) < 0.55 and r2 > 8.0)
                if on_hv_spoke:
                    c.set(x, y, kuro[1])
                elif on_diag_spoke:
                    # Golden diagonal star rays shooting between petals!
                    c.set(x, y, yel[4] if dy < 0 else org[3])
                elif abs(dx) > abs(dy):
                    # Horizontal-ish petals: Ruby-Crimson jewel glass
                    c.set(x, y, red[4] if dx < 0 else red[3])
                else:
                    # Vertical-ish petals: Luminous Teal & Celestial Sapphire jewel glass
                    c.set(x, y, gls[5] if dy < 0 else tel[4])

    # --- 4) Central Carved Stone Mullion (x=15..16, y=15..25) & Twin Sub-Lancet Arch Heads ---
    for y in range(15, 26):
        c.set(15, y, con[5] if y < 22 else stn[4])  # sunlit left edge of central stone mullion
        c.set(16, y, pav[2])                        # shaded right edge of central stone mullion
    # Stone Y-tracery cusps crowning the twin sub-lancets (y=14..16)
    for lx0 in (5, 17):
        # Sub-lancet width = 10px (left: 5..14, right: 17..26)
        c.set(lx0, 14, stn[4]); c.set(lx0 + 1, 14, pav[2])
        c.set(lx0 + 8, 14, stn[3]); c.set(lx0 + 9, 14, pav[2])
        c.set(lx0, 15, pav[2]); c.set(lx0 + 9, 15, pav[2])

    # --- 5) Twin Pointed Sub-Lancet Stained Glass Mosaics (left x=5..14, right x=17..26, y=15..25) ---
    # 10x11 rich jewel mosaic pattern with sapphire border, diamond leadwork, crimson/amber/teal star center
    def paint_sub_lancet(x0: int, is_left_bay: bool) -> None:
        s_hi = blu[5] if is_left_bay else blu[4]
        s_md = blu[4] if is_left_bay else blu[3]
        s_lo = blu[2] if is_left_bay else blu[1]
        r_hi = red[5] if is_left_bay else red[4]
        r_md = red[3] if is_left_bay else mapl[3]
        t_hi = gls[6] if is_left_bay else tel[5]
        t_md = tel[4] if is_left_bay else tel[3]

        rows = [
            # 10 cols (dx = 0..9), y=15..25
            [nav[0], nav[0], s_hi,   s_md,   yel[5], yel[4], s_md,   s_lo,   nav[0], nav[0]],  # y=15 pointed lancet arch top
            [nav[0], s_hi,   nav[0], t_hi,   nav[0], nav[0], t_md,   nav[0], s_md,   nav[0]],  # y=16 upper trefoil lights
            [nav[0], s_md,   t_hi,   t_md,   yel[5], org[4], t_md,   gls[4], s_lo,   nav[0]],  # y=17
            [kuro[1],nav[0], nav[0], yel[5], r_hi,   r_md,   org[3], nav[0], nav[0], kuro[1]], # y=18 horizontal lead tie + upper star
            [nav[0], s_hi,   yel[5], r_hi,   wht[6], yel[5], r_md,   org[3], s_md,   nav[0]],  # y=19 radiant celestial star center!
            [nav[0], s_md,   org[4], r_md,   yel[5], org[4], r_md,   org[2], s_lo,   nav[0]],  # y=20
            [nav[0], nav[0], s_hi,   org[4], r_md,   mapl[2],org[2], s_md,   nav[0], nav[0]],  # y=21 lower diamond point
            [kuro[1],grn[4], nav[0], s_md,   nav[0], nav[0], s_lo,   nav[0], grn[3], kuro[1]], # y=22 emerald side quarries + tie bar
            [nav[0], grn[5], grn[4], nav[0], yel[5], org[4], nav[0], grn[3], grn[2], nav[0]],  # y=23 amber jewel lozenge
            [nav[0], s_md,   grn[3], yel[4], org[4], org[3], org[2], grn[2], s_lo,   nav[0]],  # y=24
            [kuro[1],nav[0], nav[0], nav[0], nav[0], nav[0], nav[0], nav[0], nav[0], kuro[1]], # y=25 bottom lead channel
        ]
        for ry, row in enumerate(rows):
            yy = 15 + ry
            for rx, col in enumerate(row):
                # Skip top arch corners at y=15 where stone cusp sits
                if ry == 0 and rx in (0, 9):
                    continue
                c.set(x0 + rx, yy, col)

    paint_sub_lancet(5, is_left_bay=True)
    paint_sub_lancet(17, is_left_bay=False)

    # Diagonal Sunbeam Specular Gleam across Left Rose & Left Sub-Lancet!
    c.set(11, 7, wht[6]); c.set(12, 8, wht[6])
    c.set(7, 16, wht[6]); c.set(8, 17, wht[6])
    c.set(19, 16, gls[6])

    # --- 6) Broad Beveled 3/4 Stone Sill Ledge & 3 Carved Corbels (x=0..31, y=26..30) ---
    c.hline(0, 31, 26, pav[0])
    c.hline(1, 30, 26, con[6])
    # Subtle jewel-toned cathedral light reflections pooled across the sunlit stone sill!
    for sx, scol in ((7, gls[6]), (9, pnk[5]), (10, crm[6]), (19, gls[5]), (21, crm[5]), (22, pnk[4])):
        c.set(sx, 26, scol)
    c.hline(17, 30, 26, stn[6])
    c.set(20, 26, crm[5]); c.set(22, 26, gls[5])

    # Molded front face of stone sill (y=27..28)
    c.hline(0, 31, 27, stn[4])
    c.hline(1, 16, 27, stn[5])
    c.set(0, 27, pav[0]); c.set(31, 27, pav[0])
    c.hline(1, 30, 28, pav[1])
    c.set(1, 28, pav[0]); c.set(30, 28, pav[0])

    # 3 Carved Stone Corbel Brackets (left x=2..4, center x=15..16, right x=27..29) + Wall Under-Shadow
    c.hline(2, 29, 29, ink[0])
    for bx0, bx1, bcol in ((2, 4, stn[3]), (15, 16, stn[3]), (27, 29, stn[2])):
        c.hline(bx0, bx1, 29, bcol)
        c.hline(bx0, bx1, 30, pav[1])
    for x in range(3, 29):
        c.shadow(x, 30, core=False)

    return c.save("ai-ogv2-tall-stained-window.png")


def main() -> None:
    # Ensure pieces directory is clean before writing the 6 canonical PNGs
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for stale in OUT_DIR.glob("*.png"):
        stale.unlink()

    generators = [
        gen_chocobo,
        gen_elven_harp,
        gen_magitek_armor,
        gen_rocking_horse,
        gen_stained_glass,
        gen_tall_stained_window,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)} ({Image.open(out).size})")


if __name__ == "__main__":
    main()
