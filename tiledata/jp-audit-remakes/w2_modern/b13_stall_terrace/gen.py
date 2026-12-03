#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern/b13_stall_terrace.

Generates 6 Gold-standard 3/4 top-down RPG objects for `modern-city`:
  1. mc-ogv2-prop-stall-a.png     (32x32, 2x2) - Japanese urban yatai / street food stall (crimson/white)
  2. mc-ogv2-prop-stall-c.png     (32x32, 2x2) - Modern coffee/crepe sidewalk pop-up cart (teal/cream)
  3. mc-ogv2-prop-terrace-a.png   (32x32, 2x2) - Sidewalk cafe terrace table & chairs (cream/forest-green)
  4. mc-ogv2-prop-terrace-b.png   (32x32, 2x2) - Warm autumn/bistro cafe terrace set (burgundy/terracotta)
  5. mc-ogv2-prop-terrace-c.png   (32x32, 2x2) - Sleek contemporary cantilever plaza table set (navy/white)
  6. mc-ogv2-prop-signboard-c.png (16x32, 1x2) - Modern Tokyo cafe illuminated sidewalk sign stand

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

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

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. mc-ogv2-prop-stall-a.png (32x32, 2x2)
#    Japanese urban yatai / street food stall (crimson-and-white awning,
#    hanging red chochin lanterns, wooden counter, takoyaki/yakitori griddle)
# =============================================================================
def gen_stall_a() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    red, maple, org, yel = R["red"], R["maple"], R["orange"], R["yellow"]
    cream, white, cw = R["cream"], R["white"], R["coolwhite"]
    kuro, steel, navy = R["kuro"], R["steel"], R["navy"]
    fol, straw = R["foliage"], R["straw"]

    # --- Ground contact shadow (bottom-right & under cart base) ---
    for y in range(28, 32):
        for x in range(3, 31):
            if y == 31 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and 4 <= x <= 29))
    for y in range(24, 29):
        c.shadow(29, y, inner=True)
        c.shadow(30, y, inner=False)

    # --- Wooden Yatai Cart Base & Spoked Wheel (y=21..29, x=2..28) ---
    c.hline(2, 28, 21, dw[0])  # under-counter shadow lip
    c.rect(2, 22, 28, 27, wood[2])
    c.vline(1, 16, 28, wood[0])
    c.vline(29, 16, 28, dw[0])

    # Top & bottom horizontal cedar rails on front apron
    c.hline(2, 28, 22, cedar[4])
    c.hline(18, 28, 22, cedar[3])
    c.hline(2, 28, 27, wood[1])
    c.hline(2, 28, 28, dw[1])

    # Vertical hinoki/cedar slatted paneling (x=3..27, y=23..26)
    for y in range(23, 27):
        for x in range(2, 29):
            if x in (2, 3):
                c.set(x, y, cedar[4] if x == 2 else wood[3])
            elif x in (14, 15):
                c.set(x, y, wood[3] if x == 14 else wood[1])
            elif x in (27, 28):
                c.set(x, y, wood[2] if x == 27 else wood[1])
            else:
                lit = 1 if x < 14 else 0
                if x % 2 == 0:
                    c.set(x, y, cedar[3 + lit] if y < 26 else cedar[2 + lit])
                else:
                    c.set(x, y, wood[2 + lit] if y == 23 else wood[1 + lit])

    # Sturdy left timber foot & axle block (x=3..6, y=27..29)
    c.rect(3, 27, 5, 29, wood[2])
    c.vline(3, 27, 29, cedar[3])
    c.vline(6, 28, 29, dw[1])
    c.hline(3, 5, 29, R["stone"][2])

    # Rear left wheel hint under cart (x=10..12, y=28..29)
    c.hline(10, 12, 28, kuro[1])
    c.hline(10, 12, 29, kuro[0])

    # Classic Yatai Iron-Rimmed Wooden Wheel on lower-right (center 23, 26; x=20..26, y=23..29)
    for wy in range(23, 30):
        for wx in range(20, 27):
            dx = wx - 23
            dy = wy - 26
            d2 = dx * dx + dy * dy
            if 7 <= d2 <= 11:
                c.set(wx, wy, kuro[2] if (dx + dy < 0) else kuro[0])
            elif 3 <= d2 < 7:
                # Wooden wheel felloe & spokes
                if dx == 0 or dy == 0:
                    c.set(wx, wy, cedar[5] if (dx + dy <= 0) else cedar[3])
                else:
                    c.set(wx, wy, dw[0])
            elif d2 < 3:
                c.set(wx, wy, yel[4] if (dx == 0 and dy == 0) else wood[3])

    # --- 3/4 Wooden Serving Counter + Griddle + Condiments (y=15..20, x=1..29) ---
    # Hinoki counter deck (y=16..19) & thick sunlit front bullnose (y=20)
    for y in range(16, 20):
        for x in range(2, 29):
            c.set(x, y, cedar[5] if (x + y < 34) else (cedar[4] if x < 22 else cedar[3]))
    c.hline(1, 29, 20, cedar[6])
    c.hline(17, 28, 20, cedar[5])
    c.set(1, 20, wood[2])
    c.set(29, 20, wood[1])
    c.set(2, 16, cedar[6])

    # Left: Recessed Cast-Iron Takoyaki & Yakitori Griddle (x=3..14, y=16..19)
    c.rect(3, 16, 14, 19, kuro[1])
    c.hline(3, 14, 16, steel[2])
    c.vline(3, 16, 19, steel[3])
    c.vline(9, 16, 19, kuro[2])  # divider between takoyaki & yakitori grill

    # 6 plump golden Takoyaki balls (x=4..8, y=16..19)
    for tx, ty in [(4, 17), (6, 17), (8, 17), (4, 19), (6, 19), (8, 19)]:
        c.set(tx, ty - 1, cha[3] if tx != 6 else fol[4])  # savory sauce glaze + aonori fleck
        c.set(tx, ty, org[4] if tx < 8 else yel[4])
    c.set(5, 18, org[5])
    c.set(7, 18, fol[4])

    # Glowing Yakitori charcoal trough + skewers (x=10..14, y=16..19)
    c.rect(10, 17, 13, 18, red[2])
    c.set(11, 17, org[4])
    c.set(13, 18, org[3])
    # Skewered glazed chicken pieces + bamboo picks jutting out front
    for sx in (10, 12, 14):
        if sx <= 13:
            c.set(sx, 16, cha[5])
            c.set(sx, 17, cha[6] if sx == 10 else org[4])
            c.set(sx, 18, cha[4])
            c.set(sx, 19, cedar[6])  # bamboo skewer stick

    # Center: Bamboo Serving Tray, Takoyaki Boat & Chopstick Stand (x=16..21, y=15..19)
    c.rect(16, 17, 20, 19, straw[3])
    c.hline(16, 19, 17, white[6])  # paper boat rim
    c.set(17, 18, org[4])
    c.set(18, 18, org[5])
    c.set(19, 18, red[4])  # beni-shoga ginger dot
    # Wooden chopstick cup at x=20..21
    c.rect(20, 16, 21, 18, wood[3])
    c.set(20, 15, cedar[6])
    c.set(21, 15, cream[5])

    # Right: Condiment Squeeze Bottles (x=22..26, y=14..19)
    # Red sauce bottle (x=22..23)
    c.set(22, 14, white[6])
    c.rect(22, 15, 23, 18, red[3])
    c.vline(22, 15, 17, red[4])
    c.set(23, 18, maple[1])
    # Cream kewpie mayo bottle (x=24..25)
    c.set(24, 14, red[4])
    c.rect(24, 15, 25, 18, cream[6])
    c.vline(25, 16, 18, cream[4])
    # Green nori shaker (x=26)
    c.set(26, 15, steel[5])
    c.vline(26, 16, 18, fol[3])
    c.set(26, 16, fol[4])

    # --- Under-Canopy Cavity, Timber Posts, Chochin Lanterns & Noren (y=10..15) ---
    c.rect(4, 10, 26, 15, dw[0])

    # Main corner timber uprights (x=2..3 and x=27..28, y=10..16)
    for y in range(10, 17):
        c.set(1, y, wood[0])
        c.set(2, y, cedar[4])
        c.set(3, y, wood[2])
        c.set(27, y, cedar[3])
        c.set(28, y, wood[1])
        c.set(29, y, dw[0])

    # Subtle yakitori grill steam wisp inside dark cavity (x=11..12, y=13..15)
    c.set(11, 15, cw[4])
    c.set(12, 14, cw[5])

    # Two Warm Glowing Red Chochin Paper Lanterns: left x=4..7, right x=22..25 (y=11..15)
    for lx in (4, 22):
        c.hline(lx + 1, lx + 2, 11, kuro[2])
        # Lantern body y=12..14
        c.set(lx, 12, red[2]);     c.set(lx + 1, 12, org[4]); c.set(lx + 2, 12, yel[5]); c.set(lx + 3, 12, red[2])
        c.set(lx, 13, red[3]);     c.set(lx + 1, 13, yel[5]); c.set(lx + 2, 13, maple[1]); c.set(lx + 3, 13, org[3])
        c.set(lx, 14, red[2]);     c.set(lx + 1, 14, org[4]); c.set(lx + 2, 14, org[3]); c.set(lx + 3, 14, red[1])
        c.hline(lx + 1, lx + 2, 15, kuro[1])

    # Short Indigo Yatai Noren Flaps in center (x=9..20, y=11..14)
    for nx in (9, 13, 17):
        for ny in range(11, 14):
            c.set(nx, ny, navy[3])
            c.set(nx + 1, ny, navy[2])
            c.set(nx + 2, ny, navy[1])
        # Crisp white crest dot on each noren strip
        c.set(nx + 1, 12, white[6])
        c.set(nx, 13, cream[4])

    # --- 3/4 Pitched Crimson-and-White Striped Fabric Awning Canopy (y=1..10, x=1..29) ---
    # Ridge pole (y=1, x=2..28)
    c.hline(2, 28, 1, wood[2])
    c.hline(3, 20, 1, cedar[4])
    c.set(2, 1, kuro[2])
    c.set(28, 1, kuro[1])

    # Pitched canopy surface (y=2..8): flares from x=2..28 at y=2..3 to x=1..29 at y=4..8
    for y in range(2, 9):
        x_min = 2 if y <= 3 else 1
        x_max = 28 if y <= 3 else 29
        for x in range(x_min, x_max + 1):
            stripe = (x - 1) // 4  # 0..7 across width
            is_red = (stripe % 2 == 0)
            # Side outlines (material-tinted, zero pure black)
            if x == x_min:
                c.set(x, y, maple[1] if is_red else cream[1])
                continue
            if x == x_max:
                c.set(x, y, maple[0] if is_red else cream[0])
                continue

            # Top-left lighting + front fold highlight at y=8
            lit = 1 if (x + y < 18) else (-1 if x > 22 else 0)
            if y == 2:
                col = (red[4] if lit >= 0 else red[3]) if is_red else (white[6] if lit >= 0 else cream[5])
            elif y == 8:
                # Crisp sunlit front awning knuckle crease
                col = (red[4] if lit >= 0 else red[3]) if is_red else (white[6] if lit >= 0 else cream[6])
            else:
                if is_red:
                    idx = 4 if (lit > 0 and y <= 5) else (3 if lit >= 0 else 2)
                    # Subtle woven stripe seam shading on right pixel of each 4px stripe
                    if (x - 1) % 4 == 3:
                        idx = max(1, idx - 1)
                    col = red[idx]
                else:
                    if lit > 0 and y <= 5:
                        col = white[6] if ((x - 1) % 4 != 3) else cream[5]
                    elif lit >= 0:
                        col = cream[6] if ((x - 1) % 4 < 2) else cream[5]
                    else:
                        col = cream[4] if ((x - 1) % 4 < 3) else cream[3]
            c.set(x, y, col)

    # Scalloped front valance (y=9..10, x=1..29)
    for x in range(1, 30):
        stripe = (x - 1) // 4
        is_red = (stripe % 2 == 0)
        pos_in_stripe = (x - 1) % 4
        if x == 1:
            c.set(x, 9, maple[0])
            continue
        if x == 29:
            c.set(x, 9, maple[0])
            continue
        # y=9 vertical valance band
        c.set(x, 9, (red[2] if x < 21 else maple[2]) if is_red else (cream[4] if x < 21 else cream[3]))
        # y=10 rounded scallop tab on middle pixels of each stripe
        if pos_in_stripe in (1, 2):
            c.set(x, 10, (maple[1] if x < 21 else maple[0]) if is_red else (cream[2] if x < 21 else cream[1]))
        else:
            c.set(x, 10, dw[1])

    return c.save("mc-ogv2-prop-stall-a.png")


# =============================================================================
# 2. mc-ogv2-prop-stall-c.png (32x32, 2x2)
#    Modern urban coffee/crepe sidewalk pop-up cart stall (teal-and-cream
#    striped folding canopy, espresso machine, crepe griddle & pastry case,
#    wheeled dark-slate cart base)
# =============================================================================
def gen_stall_c() -> Path:
    c = Canvas(32, 32)
    teal, midori = R["teal"], R["midori"]
    cream, white, cw = R["cream"], R["white"], R["coolwhite"]
    steel, kuro, glass = R["steel"], R["kuro"], R["glass"]
    wood, cedar, org, yel, red, pnk = R["wood"], R["cedar"], R["orange"], R["yellow"], R["red"], R["pink"]

    # --- Ground contact shadow (bottom-right & under wheels) ---
    for y in range(28, 32):
        for x in range(3, 30):
            if y == 31 and (x < 5 or x > 28):
                continue
            c.shadow(x, y, inner=(y <= 30 and 4 <= x <= 28))
    for y in range(24, 29):
        c.shadow(28, y, inner=True)
        c.shadow(29, y, inner=False)

    # --- Wheeled Dark-Slate Cart Base (y=21..29, x=2..27) ---
    c.hline(2, 27, 21, kuro[0])
    c.rect(2, 22, 27, 27, kuro[2])
    c.vline(1, 16, 27, kuro[0])
    c.vline(27, 21, 27, kuro[0])

    # Brushed-steel corner trims & fluted dark-slate body panels
    for y in range(22, 27):
        for x in range(2, 27):
            if x == 2:
                c.set(x, y, steel[4] if y < 25 else steel[3])
            elif x == 26:
                c.set(x, y, steel[2] if y < 25 else steel[1])
            elif y == 22:
                c.set(x, y, kuro[3] if x < 18 else kuro[2])
            else:
                # Crisp vertical fluting in matte dark slate
                c.set(x, y, kuro[3] if (x % 2 == 0 and x < 20) else (kuro[2] if x % 2 == 0 else kuro[1]))
    c.hline(2, 26, 27, kuro[0])

    # Circular Café Emblem Medallion centered on slate front (x=12..16, y=23..26)
    for ey in range(23, 27):
        for ex in range(12, 17):
            if (ex in (12, 16)) and (ey in (23, 26)):
                continue
            if ex in (12, 16) or ey in (23, 26):
                c.set(ex, ey, cream[5] if (ex + ey < 39) else cream[3])
            else:
                c.set(ex, ey, teal[3] if ey == 24 else teal[2])
    c.set(14, 24, white[6])  # tiny cup icon inside medallion
    c.set(14, 25, cream[6])

    # Brushed-Steel Cart Push Handle on right side (x=28..30, y=18..22)
    c.hline(28, 30, 18, steel[6])
    c.set(30, 19, steel[5])
    c.vline(30, 20, 21, steel[3])
    c.hline(28, 29, 22, steel[2])

    # Front-Left Swivel Caster (x=4..7, y=27..29) & Right Café Cart Wheel (x=20..24, y=26..29)
    c.rect(4, 27, 7, 29, kuro[1])
    c.set(4, 29, CLEAR); c.set(7, 29, CLEAR)
    c.set(5, 27, steel[4]); c.set(5, 28, steel[5]); c.set(6, 28, kuro[2])
    c.hline(5, 6, 29, kuro[0])

    for wy in range(26, 30):
        for wx in range(20, 25):
            if wy in (26, 29) and wx in (20, 24):
                continue
            if wx in (20, 24) or wy == 29:
                c.set(wx, wy, kuro[0] if wx == 24 or wy == 29 else kuro[1])
            elif wx in (21, 23) and wy in (27, 28):
                c.set(wx, wy, steel[4] if wx == 21 else steel[3])
            else:
                c.set(wx, wy, steel[6] if wy == 27 else kuro[1])

    # --- Bright Display Counter + Espresso Machine + Crepe Plate + Pastry Case (y=13..20) ---
    # White-quartz 3/4 counter deck (y=16..19) & warm oak front lip (y=20)
    for y in range(16, 20):
        for x in range(2, 27):
            c.set(x, y, white[6] if (x + y < 28) else (cw[5] if x < 20 else cw[4]))
    c.hline(1, 27, 20, cedar[6])
    c.hline(15, 26, 20, cedar[5])
    c.set(1, 20, wood[2])
    c.set(27, 20, wood[1])

    # Left: Brushed-Steel Commercial Espresso Machine (x=3..9, y=13..18)
    # Stacked white porcelain espresso cups on top warmer (y=13)
    c.set(4, 13, white[6]); c.set(5, 13, cw[4])
    c.set(7, 13, white[6]); c.set(8, 13, cw[4])
    # Top steel warmer tray (y=14)
    c.hline(3, 9, 14, steel[6])
    c.set(9, 14, steel[4])
    # Machine body (y=15..18)
    c.rect(3, 15, 9, 18, steel[4])
    c.vline(3, 15, 18, steel[5])
    c.vline(9, 15, 18, steel[2])
    c.set(4, 15, red[4])   # power lamp
    c.set(8, 15, teal[4])  # ready lamp
    # Dark brew grouphead, portafilter & drip tray
    c.rect(5, 16, 7, 17, kuro[1])
    c.set(4, 17, kuro[0])  # portafilter handle jutting left
    c.hline(4, 8, 18, kuro[2])
    c.set(6, 17, white[6])  # cup under spout

    # Center: Round Cast-Iron Crepe Griddle with Golden Folded Crepe (x=11..15, y=16..19)
    c.rect(11, 16, 15, 19, kuro[1])
    c.set(11, 16, cw[5]); c.set(15, 16, cw[4])
    c.set(11, 19, cw[5]); c.set(15, 19, cw[4])
    c.set(12, 16, steel[2])
    # Golden folded crepe triangle + berry garnish
    c.set(12, 17, cream[6]); c.set(13, 17, yel[5]); c.set(14, 17, cream[5])
    c.set(12, 18, yel[4]);   c.set(13, 18, red[4]); c.set(14, 18, teal[4])

    # Right: Clear Glass Pastry Display Case (x=17..26, y=14..19)
    c.rect(17, 14, 26, 19, glass[4])
    # Thin brushed-steel case frame & 3/4 top glass panel
    c.hline(17, 26, 14, steel[5])
    c.hline(18, 25, 15, glass[6])  # 3/4 top glass sheen
    c.vline(17, 14, 19, steel[4])
    c.vline(26, 14, 19, steel[2])
    c.hline(17, 26, 19, steel[3])
    # Diagonal glass highlight + golden croissants & berry tarts inside
    c.set(19, 15, white[6]); c.set(18, 16, white[6])
    # Upper shelf croissants (y=16)
    c.set(19, 16, org[5]); c.set(20, 16, cedar[5])
    c.set(22, 16, org[4]); c.set(23, 16, yel[5]); c.set(24, 16, org[3])
    # Lower shelf berry tarts & matcha roll (y=17..18)
    c.hline(18, 25, 17, cream[4])
    c.set(18, 18, cream[6]); c.set(19, 18, red[4])
    c.set(21, 18, pnk[4]);   c.set(22, 18, white[6])
    c.set(24, 18, teal[4]);  c.set(25, 18, cream[5])

    # --- Under-Canopy Space, Folding Steel Frame & Chalkboard Menu (y=10..15) ---
    c.rect(3, 10, 26, 13, kuro[0])
    c.rect(10, 14, 16, 15, kuro[0])

    # Slim brushed-steel folding canopy struts (x=2 and x=26..27)
    for y in range(10, 16):
        c.set(1, y, steel[1])
        c.set(2, y, steel[5] if y < 14 else steel[4])
        c.set(26, y, steel[3] if y < 14 else steel[2])
        c.set(27, y, steel[0])
    # Diagonal folding knee braces at top corners
    c.set(3, 11, steel[4]); c.set(4, 10, steel[4])
    c.set(25, 11, steel[2]); c.set(24, 10, steel[2])

    # Hanging wooden-framed slate menu board (x=10..15, y=11..14)
    c.rect(10, 11, 15, 14, cedar[4])
    c.rect(11, 12, 14, 13, kuro[1])
    c.set(11, 12, teal[5]); c.set(12, 12, cream[6]); c.set(14, 12, yel[4])
    c.set(11, 13, cream[5]); c.set(13, 13, cream[4])

    # Warm cafe pendant bulb (x=20..21, y=11..12)
    c.set(20, 10, kuro[2])
    c.set(20, 11, yel[5]); c.set(21, 11, org[4])
    c.set(20, 12, org[5])

    # --- Teal-and-Cream Striped Folding Canopy (y=1..10, x=1..27) ---
    c.hline(3, 25, 1, steel[5])
    c.hline(17, 25, 1, steel[4])
    c.set(2, 1, teal[1]); c.set(26, 1, teal[0])

    for y in range(2, 9):
        x_min = 2 if y <= 3 else 1
        x_max = 26 if y <= 3 else 27
        for x in range(x_min, x_max + 1):
            stripe = (x - 1) // 4
            is_teal = (stripe % 2 == 0)
            if x == x_min:
                c.set(x, y, teal[1] if is_teal else cream[1])
                continue
            if x == x_max:
                c.set(x, y, teal[0] if is_teal else cream[0])
                continue

            lit = 1 if (x + y < 17) else (-1 if x > 20 else 0)
            if y == 2:
                col = (teal[4] if lit >= 0 else teal[3]) if is_teal else (white[6] if lit >= 0 else cream[5])
            elif y == 8:
                col = (teal[5] if lit >= 0 else teal[3]) if is_teal else (white[6] if lit >= 0 else cream[6])
            else:
                if is_teal:
                    idx = 4 if (lit > 0 and y <= 5) else (3 if lit >= 0 else 2)
                    if (x - 1) % 4 == 3:
                        idx = max(1, idx - 1)
                    col = teal[idx] if idx >= 2 or lit >= 0 else midori[1]
                else:
                    if lit > 0 and y <= 5:
                        col = white[6] if ((x - 1) % 4 != 3) else cream[5]
                    elif lit >= 0:
                        col = cream[6] if ((x - 1) % 4 < 2) else cream[5]
                    else:
                        col = cream[4] if ((x - 1) % 4 < 3) else cream[3]
            c.set(x, y, col)

    # Tailored modern pop-up valance (y=9..10, x=1..27)
    for x in range(1, 28):
        stripe = (x - 1) // 4
        is_teal = (stripe % 2 == 0)
        pos_in_stripe = (x - 1) % 4
        if x in (1, 27):
            c.set(x, 9, teal[0] if is_teal else cream[0])
            continue
        c.set(x, 9, (teal[2] if x < 20 else teal[1]) if is_teal else (cream[4] if x < 20 else cream[3]))
        if pos_in_stripe in (1, 2, 3):
            c.set(x, 10, (teal[1] if x < 20 else teal[0]) if is_teal else (cream[2] if x < 20 else cream[1]))
        else:
            c.set(x, 10, kuro[1])

    return c.save("mc-ogv2-prop-stall-c.png")


# =============================================================================
# Helper for radial octagonal 3/4 café umbrellas (Variants A & B)
# =============================================================================
def draw_octagonal_umbrella(
    c: Canvas,
    ramp_even: list[tuple[int, int, int, int]],
    ramp_odd: list[tuple[int, int, int, int]],
    edge_even: tuple[int, int, int, int],
    edge_odd: tuple[int, int, int, int],
    finial_cols: tuple[tuple[int, int, int, int], tuple[int, int, int, int]],
    trim_dot: tuple[int, int, int, int] | None = None,
) -> None:
    """Paint a crisp 8-gore 3/4 octagonal café umbrella spanning x=3..28, y=1..13."""
    cx, cy = 15.5, 7.0
    ax, ay = 15.5, 4.6  # foreshortened 3/4 apex toward upper-back

    # Keep mask for canopy pixels
    mask: set[tuple[int, int]] = set()
    gore_map: dict[tuple[int, int], int] = {}
    for y in range(2, 13):
        for x in range(3, 29):
            nx = abs(x - cx) / 12.6
            ny = (y - cy) / (5.2 if y >= cy else 4.9)
            any_ = abs(ny)
            # Crisp octagonal norm
            oct_d = max(nx, any_, (nx + any_) * 0.74)
            if oct_d <= 1.0:
                mask.add((x, y))
                ang = math.atan2((y - ay) * 2.1, x - ax)
                sector = int(((ang + math.pi) / (2.0 * math.pi) * 8.0 + 0.5)) % 8
                gore_map[(x, y)] = sector

    # Facet light bias per sector (0=W, 1=NW, 2=N, 3=NE, 4=E, 5=SE, 6=S, 7=SW)
    sector_lit = {
        1: 2,  # NW - brightest direct sun
        2: 1,  # N
        0: 1,  # W
        7: 1,  # SW (front-left)
        3: 0,  # NE
        6: 0,  # S (front-center)
        5: -1, # SE (front-right)
        4: -1, # E (right shade)
    }

    for (x, y) in mask:
        sec = gore_map[(x, y)]
        is_even = (sec % 2 == 0)
        ramp = ramp_even if is_even else ramp_odd

        # Check perimeter for material-tinted outline
        is_top_or_side_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
        )
        is_bot_edge = (x, y + 1) not in mask

        if is_top_or_side_edge and not is_bot_edge:
            if x < cx and y < cy + 2:
                c.set(x, y, ramp[2] if len(ramp) > 2 else edge_even)
            else:
                c.set(x, y, edge_even if is_even else edge_odd)
            continue

        lit = sector_lit[sec]
        # Extra apex highlight near top-left of crown
        dist_apex = math.hypot((x - ax) * 0.6, y - ay)
        if dist_apex < 2.6 and x <= 16:
            lit = min(2, lit + 1)

        # Subtle rib crease where adjacent pixel belongs to another sector
        rib_seam = (
            ((x - 1, y) in gore_map and gore_map[(x - 1, y)] != sec and x > cx)
            or ((x + 1, y) in gore_map and gore_map[(x + 1, y)] != sec and x <= cx)
        )

        max_i = len(ramp) - 1
        base_i = max_i - 2  # mid-bright index
        idx = max(1, min(max_i, base_i + lit - (1 if rib_seam else 0)))
        if is_bot_edge:
            # Bright sunlit front knuckle crease before valance drop
            idx = max(2, min(max_i, base_i + (1 if x < 18 else 0)))
        c.set(x, y, ramp[idx])

    # Hanging front valance flaps along bottom rim of canopy (1..2px drop)
    for x in range(4, 28):
        # Find lowest canopy y in this column
        ys = [y for y in range(6, 13) if (x, y) in mask]
        if not ys:
            continue
        y_bot = max(ys)
        sec = gore_map[(x, y_bot)]
        is_even = (sec % 2 == 0)
        ramp = ramp_even if is_even else ramp_odd
        # 1st valance pixel row
        v_col = ramp[2] if x < 19 else ramp[1]
        if trim_dot is not None and x % 3 == 1:
            c.set(x, y_bot, trim_dot)
        c.set(x, y_bot + 1, v_col)
        # Scalloped bottom edge row
        if (x % 3) != 0 and 5 <= x <= 26:
            c.set(x, y_bot + 2, edge_even if is_even else edge_odd)
        else:
            # Underside shadow dot where transparent
            if c.get(x, y_bot + 2)[3] == 0:
                c.set(x, y_bot + 2, R["darkwood"][0])

    # Apex hub & finial cap
    c.set(15, 4, finial_cols[0]); c.set(16, 4, finial_cols[1])
    c.set(15, 3, finial_cols[0]); c.set(16, 3, finial_cols[1])
    c.set(15, 2, finial_cols[0])


# =============================================================================
# 3. mc-ogv2-prop-terrace-a.png (32x32, 2x2)
#    Sidewalk cafe terrace table with parasol & two chairs (cream-and-forest-green
#    octagonal café umbrella, round marble bistro table with coffee cups,
#    2 curved Parisian metal cafe chairs & grounded shadow)
# =============================================================================
def gen_terrace_a() -> Path:
    c = Canvas(32, 32)
    fol, grn, midori = R["foliage"], R["green"], R["midori"]
    cream, white, cw = R["cream"], R["white"], R["coolwhite"]
    steel, kuro, wood, yel = R["steel"], R["kuro"], R["wood"], R["yellow"]

    # --- Ground contact shadow pool (bottom-right offset under chairs & table) ---
    for y in range(27, 31):
        for x in range(3, 31):
            if y == 30 and (x < 10 or x > 22):
                continue
            if y == 27 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 29 and 4 <= x <= 29))

    # --- Weighted Cast-Iron Parasol Base & Center Pole (x=12..19, y=13..29) ---
    c.hline(13, 18, 27, steel[3])
    c.hline(12, 19, 28, kuro[2])
    c.set(12, 28, steel[3]); c.set(19, 28, kuro[0])
    c.hline(12, 19, 29, kuro[0])
    for y in range(13, 28):
        c.set(15, y, steel[3] if y < 18 else kuro[2])
        c.set(16, y, kuro[1] if y < 18 else kuro[0])

    # --- Left Curved Parisian Metal Bistro Chair (x=2..9, y=16..28, facing right) ---
    # Curved wrought-iron backrest on outer-left (x=2..5, y=16..21)
    c.set(3, 16, midori[4]); c.set(4, 16, midori[3])
    c.set(2, 17, midori[3]); c.set(5, 17, midori[1])
    c.set(2, 18, midori[4]); c.set(3, 18, midori[3]); c.set(4, 18, midori[2]); c.set(5, 18, midori[1])
    c.set(2, 19, midori[2]); c.set(5, 19, midori[0])
    c.set(2, 20, midori[3]); c.set(3, 20, midori[2]); c.set(4, 20, midori[2]); c.set(5, 20, midori[0])
    c.set(2, 21, midori[1])
    # Round woven Parisian seat in 3/4 (x=3..9, y=21..23)
    for sx in range(3, 10):
        c.set(sx, 21, cream[6] if sx % 2 == 1 else grn[3])
        c.set(sx, 22, grn[2] if sx % 2 == 1 else cream[4])
        c.set(sx, 23, midori[1] if sx < 8 else midori[0])
    c.set(3, 21, midori[2]); c.set(9, 21, midori[1])
    # Slender metal legs & stretcher ring (y=24..28)
    c.vline(3, 24, 28, steel[3]); c.set(3, 28, kuro[1])
    c.vline(5, 24, 27, kuro[1])
    c.vline(8, 24, 28, steel[2]); c.set(8, 28, kuro[1])
    c.hline(4, 7, 25, kuro[2])

    # --- Right Curved Parisian Metal Bistro Chair (x=22..29, y=16..28, facing left) ---
    c.set(27, 16, midori[3]); c.set(28, 16, midori[2])
    c.set(26, 17, midori[2]); c.set(29, 17, midori[0])
    c.set(26, 18, midori[3]); c.set(27, 18, midori[2]); c.set(28, 18, midori[1]); c.set(29, 18, midori[0])
    c.set(26, 19, midori[1]); c.set(29, 19, midori[0])
    c.set(26, 20, midori[2]); c.set(27, 20, midori[1]); c.set(28, 20, midori[1]); c.set(29, 20, midori[0])
    c.set(29, 21, midori[0])
    # Round woven Parisian seat (x=22..28, y=21..23)
    for sx in range(22, 29):
        c.set(sx, 21, cream[5] if sx % 2 == 0 else grn[3])
        c.set(sx, 22, grn[2] if sx % 2 == 0 else cream[3])
        c.set(sx, 23, midori[1] if sx < 26 else midori[0])
    c.set(22, 21, midori[2]); c.set(28, 21, midori[0])
    # Slender metal legs & stretcher
    c.vline(23, 24, 28, steel[3]); c.set(23, 28, kuro[1])
    c.vline(26, 24, 27, kuro[0])
    c.vline(28, 24, 28, kuro[1]); c.set(28, 28, kuro[0])
    c.hline(24, 27, 25, kuro[1])

    # --- Round Café Marble Bistro Table with Brass Rim & Two Coffee Cups (x=9..22, y=17..22) ---
    for ty in range(17, 23):
        for tx in range(9, 23):
            dx = (tx - 15.5) / 6.8
            dy = (ty - 19.2) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                if ty == 21:
                    c.set(tx, ty, yel[3] if tx < 16 else wood[3])  # warm brass rim
                elif ty >= 20 and d > 0.72:
                    c.set(tx, ty, yel[4] if tx < 15 else wood[3])
                elif d > 0.78 and ty <= 18:
                    c.set(tx, ty, cw[3] if tx < 16 else cw[2])
                else:
                    c.set(tx, ty, white[6] if (tx + ty < 33) else (cream[6] if tx < 17 else cw[4]))
            elif ty == 22 and abs(tx - 15.5) <= 5.2:
                c.set(tx, ty, wood[1])  # underside table shadow rim

    # Re-poke umbrella pole socket cleanly into center of tabletop (x=15..16, y=15..19)
    c.set(15, 17, steel[3]); c.set(16, 17, kuro[1])
    c.set(15, 18, steel[2]); c.set(16, 18, kuro[1])
    c.set(15, 19, cw[3]);    c.set(16, 19, cw[2])

    # Two porcelain coffee cups on saucers (left x=11..12, right x=19..20)
    c.set(11, 18, white[6]); c.set(12, 18, wood[2]); c.set(11, 19, cw[4]); c.set(12, 19, white[5])
    c.set(19, 18, wood[2]);  c.set(20, 18, white[6]); c.set(19, 19, white[5]); c.set(20, 19, cw[3])

    # --- Octagonal Cream-and-Forest-Green Café Umbrella (x=3..28, y=2..14) ---
    green_gore = [fol[1], fol[2], grn[2], grn[3], fol[5]]
    cream_gore = [cream[2], cream[3], cream[4], cream[6], white[6]]
    draw_octagonal_umbrella(
        c,
        ramp_even=green_gore,
        ramp_odd=cream_gore,
        edge_even=fol[0],
        edge_odd=cream[0],
        finial_cols=(yel[4], wood[3]),
    )

    return c.save("mc-ogv2-prop-terrace-a.png")


# =============================================================================
# 4. mc-ogv2-prop-terrace-b.png (32x32, 2x2)
#    Warm autumn/bistro cafe terrace table & chairs (warm burgundy/terracotta
#    canvas umbrella, round wooden table with pastry plate & 2 rattan chairs)
# =============================================================================
def gen_terrace_b() -> Path:
    c = Canvas(32, 32)
    maple, red, brk, aka = R["maple"], R["red"], R["brick"], R["aka"]
    wood, cedar, fw, dw = R["wood"], R["cedar"], R["floorwood"], R["darkwood"]
    straw, cream, white, cw = R["straw"], R["cream"], R["white"], R["coolwhite"]
    org, yel = R["orange"], R["yellow"]

    # --- Ground contact shadow pool ---
    for y in range(27, 31):
        for x in range(3, 31):
            if y == 30 and (x < 10 or x > 22):
                continue
            if y == 27 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 29 and 4 <= x <= 29))

    # --- Turned Warm Wooden Pedestal & Cross-Foot Base (x=12..19, y=13..29) ---
    c.hline(13, 18, 27, cedar[3])
    c.hline(12, 19, 28, wood[3])
    c.set(12, 28, cedar[4]); c.set(19, 28, wood[1])
    c.hline(12, 19, 29, dw[1])
    for y in range(13, 28):
        c.set(15, y, cedar[4] if y < 18 else wood[3])
        c.set(16, y, wood[2] if y < 18 else wood[1])

    # --- Left Warm Rattan / Woven Wicker Tub Chair (x=2..9, y=16..28) ---
    for ry in range(16, 23):
        for rx in range(2, 7):
            if ry == 16 and rx in (2, 6):
                continue
            if ry >= 20 and rx == 6:
                continue
            if rx == 2 or (ry == 16):
                c.set(rx, ry, cedar[4] if ry < 19 else wood[2])
            elif rx == 6 or (rx == 5 and ry >= 20):
                c.set(rx, ry, wood[2])
            else:
                # Diagonal honey rattan basketweave
                c.set(rx, ry, straw[4] if ((rx + ry) % 2 == 0) else cedar[4])
    c.vline(1, 17, 22, wood[1])  # outer warm dark-wood silhouette
    # Plush cream linen cushion + rattan seat apron (x=3..9, y=21..23)
    c.hline(3, 8, 21, cream[6])
    c.hline(3, 9, 22, cream[5])
    c.set(9, 22, cream[3])
    for sx in range(2, 10):
        c.set(sx, 23, straw[3] if sx % 2 == 0 else wood[3])
    c.set(9, 23, wood[1])
    # Tapered wooden legs & rattan cross-brace (y=24..28)
    c.vline(3, 24, 28, cedar[4]); c.set(3, 28, wood[1])
    c.vline(5, 24, 27, wood[2])
    c.vline(8, 24, 28, cedar[3]); c.set(8, 28, wood[1])
    c.hline(4, 7, 25, straw[2])

    # --- Right Warm Rattan / Woven Wicker Tub Chair (x=22..29, y=16..28) ---
    for ry in range(16, 23):
        for rx in range(25, 30):
            if ry == 16 and rx in (25, 29):
                continue
            if ry >= 20 and rx == 25:
                continue
            if rx == 29:
                c.set(rx, ry, wood[1])
            elif ry == 16 or rx == 25:
                c.set(rx, ry, cedar[3])
            else:
                c.set(rx, ry, straw[3] if ((rx + ry) % 2 == 0) else cedar[3])
    c.vline(30, 17, 22, wood[0])
    # Plush cream seat cushion + rattan apron (x=22..28, y=21..23)
    c.hline(23, 28, 21, cream[5])
    c.hline(22, 28, 22, cream[4])
    c.set(22, 22, cream[5])
    for sx in range(22, 30):
        c.set(sx, 23, straw[2] if sx % 2 == 0 else wood[2])
    c.set(29, 23, wood[0])
    # Tapered wooden legs & cross-brace
    c.vline(23, 24, 28, cedar[3]); c.set(23, 28, wood[1])
    c.vline(26, 24, 27, wood[1])
    c.vline(28, 24, 28, wood[2]); c.set(28, 28, wood[0])
    c.hline(24, 27, 25, wood[2])

    # --- Round Teak/Cedar Bistro Table with Pastry Plate & Mug (x=9..22, y=17..22) ---
    for ty in range(17, 23):
        for tx in range(9, 23):
            dx = (tx - 15.5) / 6.8
            dy = (ty - 19.2) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                if ty == 21 or (ty == 20 and d > 0.72):
                    c.set(tx, ty, wood[3] if tx < 16 else wood[2])
                elif d > 0.78 and ty <= 18:
                    c.set(tx, ty, wood[3] if tx < 16 else wood[2])
                else:
                    # Warm horizontal wood plank grain
                    grain = (ty % 2 == 0)
                    if tx + ty < 33:
                        c.set(tx, ty, cedar[5] if grain else fw[4])
                    else:
                        c.set(tx, ty, cedar[4] if grain else fw[3])
            elif ty == 22 and abs(tx - 15.5) <= 5.2:
                c.set(tx, ty, dw[1])

    # Umbrella pole socket in center of wooden table
    c.set(15, 17, cedar[4]); c.set(16, 17, wood[2])
    c.set(15, 18, wood[3]);  c.set(16, 18, wood[1])

    # White ceramic pastry plate + golden flaky croissant (x=11..14, y=18..20)
    c.rect(11, 18, 13, 19, white[6])
    c.set(14, 19, cw[4])
    c.set(12, 18, org[5]); c.set(13, 18, yel[4])  # croissant + glaze
    c.set(11, 19, red[4])  # berry garnish
    # Terracotta coffee mug on right (x=19..20, y=18..19)
    c.set(19, 18, wood[1]); c.set(20, 18, cream[5])
    c.set(19, 19, brk[5]);  c.set(20, 19, brk[3])

    # --- Warm Burgundy & Terracotta Octagonal Canvas Umbrella (x=3..28, y=2..14) ---
    burgundy_gore = [maple[1], maple[2], maple[3], red[3], red[4]]
    terracotta_gore = [brk[3], brk[4], aka[5], aka[6], aka[7]]
    draw_octagonal_umbrella(
        c,
        ramp_even=burgundy_gore,
        ramp_odd=terracotta_gore,
        edge_even=maple[0],
        edge_odd=brk[1],
        finial_cols=(cedar[5], wood[2]),
        trim_dot=yel[4],
    )

    return c.save("mc-ogv2-prop-terrace-b.png")


# =============================================================================
# 5. mc-ogv2-prop-terrace-c.png (32x32, 2x2)
#    Sleek contemporary urban plaza table set (cool navy-and-white square
#    cantilever patio umbrella over brushed-steel round table & 2 minimalist
#    café chairs)
# =============================================================================
def gen_terrace_c() -> Path:
    c = Canvas(32, 32)
    navy, blue = R["navy"], R["blue"]
    white, cw, steel, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    glass, teal = R["glass"], R["teal"]

    # --- Ground contact shadow pool (under chairs, steel table & right cantilever base) ---
    for y in range(26, 31):
        for x in range(2, 31):
            if y == 26 and x < 23:
                continue
            if y == 30 and (x < 9 or x > 21):
                continue
            if y == 27 and x < 3:
                continue
            c.shadow(x, y, inner=(y <= 29 and 3 <= x <= 29))

    # --- Offset Cantilever Counterweight Base & Rear-Right Steel Mast (x=23..29, y=4..27) ---
    # Heavy dark-granite square counterweight slab (x=23..29, y=25..27)
    c.rect(23, 25, 29, 26, kuro[3])
    c.hline(23, 28, 25, kuro[4])
    c.vline(29, 25, 27, kuro[0])
    c.hline(23, 29, 27, kuro[1])
    # Sleek vertical anodized steel cantilever column (x=27..28, y=4..25)
    for y in range(4, 26):
        c.set(27, y, steel[4] if y < 14 else steel[3])
        c.set(28, y, kuro[2] if y < 14 else kuro[1])
    c.vline(29, 5, 24, kuro[0])

    # --- Left Minimalist Molded-Shell Café Chair (x=1..7, y=17..28, chrome sled base) ---
    # Molded navy curved L-shell (backrest x=1..3, y=17..22; seat x=2..7, y=22..23)
    c.set(2, 17, navy[4]); c.set(3, 17, navy[3])
    for cy_i in range(18, 23):
        c.set(1, cy_i, navy[1])
        c.set(2, cy_i, navy[4] if cy_i < 21 else navy[3])
        c.set(3, cy_i, navy[2])
    c.hline(2, 7, 22, cw[5])     # sleek white seat pad
    c.set(2, 22, navy[3]); c.set(7, 22, cw[3])
    c.hline(2, 7, 23, navy[2])   # molded shell seat underside
    c.set(7, 23, navy[1])
    # Brushed-chrome sled/cantilever tubular legs (y=24..28)
    c.vline(2, 24, 28, steel[5])
    c.vline(7, 24, 28, steel[4])
    c.hline(2, 7, 28, steel[3])
    c.set(2, 28, steel[5]); c.set(7, 28, steel[2])

    # --- Right Minimalist Molded-Shell Café Chair (x=20..26, y=17..28) ---
    c.set(24, 17, navy[3]); c.set(25, 17, navy[2])
    for cy_i in range(18, 23):
        c.set(24, cy_i, navy[2])
        c.set(25, cy_i, navy[3] if cy_i < 20 else navy[2])
        c.set(26, cy_i, navy[0])
    c.hline(20, 25, 22, cw[4])
    c.set(20, 22, cw[5]); c.set(25, 22, navy[2])
    c.hline(20, 25, 23, navy[1])
    # Brushed-chrome sled legs
    c.vline(20, 24, 28, steel[4])
    c.vline(25, 24, 28, steel[3])
    c.hline(20, 25, 28, steel[2])

    # --- Brushed-Steel Round Plaza Pedestal Table (x=8..20, y=17..28, NO center pole!) ---
    # Round stainless disc base (x=11..17, y=27..28) & chrome central column (x=13..15, y=22..27)
    c.hline(12, 16, 27, steel[5])
    c.hline(11, 17, 28, steel[3])
    c.set(11, 28, steel[4]); c.set(17, 28, steel[1])
    for y in range(22, 27):
        c.set(13, y, steel[5])
        c.set(14, y, steel[3])
        c.set(15, y, steel[1])

    # Open brushed-steel elliptical tabletop (x=8..20, y=17..21)
    for ty in range(17, 23):
        for tx in range(8, 21):
            dx = (tx - 14.0) / 6.4
            dy = (ty - 19.0) / 2.5
            d = dx * dx + dy * dy
            if d <= 1.0:
                if ty == 21:
                    c.set(tx, ty, steel[2] if tx < 15 else steel[1])
                elif d > 0.76 and ty <= 18:
                    c.set(tx, ty, steel[3] if tx < 15 else steel[2])
                else:
                    # Crisp diagonal brushed-steel specular sheen
                    diag = tx + ty * 2
                    if 46 <= diag <= 48:
                        c.set(tx, ty, white[6])
                    elif diag < 46:
                        c.set(tx, ty, steel[6])
                    elif diag <= 52:
                        c.set(tx, ty, steel[5])
                    else:
                        c.set(tx, ty, steel[4])
            elif ty == 22 and abs(tx - 14.0) <= 4.8:
                c.set(tx, ty, kuro[1])

    # Two sleek iced-latte glass tumblers + minimalist napkin stand on open steel table
    c.set(11, 18, white[6]); c.set(11, 19, glass[4]); c.set(12, 18, teal[4]); c.set(12, 19, glass[5])
    c.set(16, 18, white[6]); c.set(16, 19, glass[3]); c.set(17, 18, glass[5]); c.set(17, 19, glass[4])
    c.set(14, 17, navy[3]);  c.set(14, 18, cw[5])

    # --- Square Cool Navy-and-White Hipped Cantilever Canopy (x=2..26, y=2..13) ---
    # 3/4 foreshortened square trapezoid: top edge y=3 (x=4..24), bottom edge y=11 (x=2..26)
    # Apex at (14, 5) dividing canopy into 4 crisp hipped slopes (N, W, S, E)
    ax, ay = 14.0, 5.2
    for y in range(3, 12):
        t = (y - 3) / 8.0
        x_left = int(round(4 - 2 * t))
        x_right = int(round(24 + 2 * t))
        for x in range(x_left, x_right + 1):
            # Bold contemporary 4px alternating navy & crisp cool-white stripes
            stripe = (x - 2) // 4
            is_navy = (stripe % 2 == 0)

            if x == x_left:
                c.set(x, y, navy[1] if is_navy else cw[1])
                continue
            if x == x_right:
                c.set(x, y, navy[0] if is_navy else cw[0])
                continue
            if y == 3:
                c.set(x, y, navy[2] if is_navy else cw[3])
                continue

            # Determine which of the 4 pyramid slopes (W, N, S, E) this pixel lies on
            dx = (x - ax) / 11.0
            dy = (y - ay) / (6.0 if y >= ay else 2.5)
            if abs(dx) > abs(dy):
                slope_lit = 1 if dx < 0 else -1  # West sunlit, East shaded
            else:
                slope_lit = 1 if dy < 0 else 0   # North sunlit, South midtone

            # Crisp diagonal hip ridge line highlight/seam
            on_hip = abs(abs(dx) - abs(dy)) < 0.13
            if y == 11:
                # Crisp front eave crease
                col = (navy[4] if x < 18 else navy[3]) if is_navy else (white[6] if x < 18 else cw[5])
            elif is_navy:
                if on_hip and dx < 0:
                    col = blue[4]
                elif slope_lit > 0:
                    col = navy[4] if (x + y < 22) else navy[3]
                elif slope_lit == 0:
                    col = navy[3] if ((x - 2) % 4 < 3) else navy[2]
                else:
                    col = navy[2] if y < 8 else navy[1]
            else:
                if on_hip and dx < 0:
                    col = white[6]
                elif slope_lit > 0:
                    col = white[6] if (x + y < 24) else cw[5]
                elif slope_lit == 0:
                    col = cw[5] if ((x - 2) % 4 < 3) else cw[4]
                else:
                    col = cw[3] if y < 8 else cw[2]
            c.set(x, y, col)

    # Straight architectural box valance (y=12..13, x=2..26) - crisp minimalist hem
    for x in range(2, 27):
        stripe = (x - 2) // 4
        is_navy = (stripe % 2 == 0)
        if x in (2, 26):
            c.set(x, 12, navy[0] if is_navy else cw[0])
            continue
        c.set(x, 12, (navy[2] if x < 18 else navy[1]) if is_navy else (cw[4] if x < 18 else cw[2]))
        c.set(x, 13, navy[0] if is_navy else cw[1])

    # --- Overhead Brushed-Steel Cantilever Boom Arm (suspending canopy from rear-right mast!) ---
    # Rises from mast top (27..28, 4) -> (24, 1..2) -> horizontal boom to apex (14, 2..4)
    c.hline(15, 25, 1, steel[6])
    c.hline(14, 26, 2, steel[4])
    c.set(26, 2, steel[5]); c.set(27, 3, steel[5]); c.set(26, 3, steel[3]); c.set(28, 3, kuro[2])
    # Apex suspension hub clamping center of square canopy at (13..15, 3..5)
    c.set(14, 3, steel[5]); c.set(15, 3, steel[2])
    c.rect(13, 4, 15, 5, steel[4])
    c.set(13, 4, white[6]); c.set(15, 5, kuro[2])
    # Diagonal strut under right boom arm (x=25..27, y=5..7)
    c.set(26, 5, steel[3]); c.set(25, 4, steel[2])

    return c.save("mc-ogv2-prop-terrace-c.png")


# =============================================================================
# 6. mc-ogv2-prop-signboard-c.png (16x32, 1x2)
#    Modern Tokyo cafe/shop illuminated sidewalk sign stand (slim brushed-steel
#    frame with glowing cyan-and-white acrylic panel, tiny cup/arrow motif &
#    weighted steel base)
# =============================================================================
def gen_signboard_c() -> Path:
    c = Canvas(16, 32)
    steel, kuro = R["steel"], R["kuro"]
    teal, glass, navy = R["teal"], R["glass"], R["navy"]
    white, cw, org = R["white"], R["coolwhite"], R["orange"]

    # --- Ground Contact Shadow (bottom-right of weighted base, y=27..30, x=2..15) ---
    for y in range(27, 31):
        for x in range(3, 15):
            if y == 30 and (x < 4 or x > 13):
                continue
            c.shadow(x, y, inner=(y <= 29 and x <= 13))
    c.shadow(14, 26, inner=False)

    # --- Weighted 3/4 Brushed-Steel Base Slab (x=1..13, y=24..29) ---
    # 3/4 Top deck of heavy steel base (y=24..27, x=2..13)
    for y in range(24, 28):
        for x in range(2, 14):
            if y == 24 and x in (2, 13):
                continue
            if x == 2 or y == 24:
                c.set(x, y, steel[3] if x < 9 else steel[2])
            elif x == 13:
                c.set(x, y, steel[0])
            elif y == 27:
                c.set(x, y, steel[6] if x < 9 else steel[5])  # crisp front top bevel!
            else:
                c.set(x, y, steel[5] if (x + y < 33) else steel[4])

    # 4 corner anchor bolts on base top deck
    for bx, by in [(3, 25), (11, 25), (3, 26), (11, 26)]:
        c.set(bx, by, kuro[2])

    # Base vertical front & right edge thickness (y=28..29, x=2..13)
    c.hline(2, 13, 28, steel[2])
    c.hline(2, 7, 28, steel[3])
    c.set(13, 28, kuro[0])
    c.hline(2, 13, 29, kuro[1])
    # Dark rubber stabilizer pads at corners
    c.set(2, 29, kuro[0]); c.set(3, 29, kuro[0])
    c.set(11, 29, kuro[0]); c.set(12, 29, kuro[0]); c.set(13, 29, CLEAR)

    # --- Twin Brushed-Steel Uprights Connecting Cabinet to Base (y=22..25) ---
    # Left upright (x=3..4) & Right 3/4 upright (x=9..11)
    for y in range(22, 26):
        c.set(3, y, steel[5])
        c.set(4, y, steel[3])
        c.set(9, y, steel[4])
        c.set(10, y, steel[2])
        c.set(11, y, steel[0])
    # Armored power cable detail at center rear (x=7, y=23..25)
    c.vline(7, 23, 25, kuro[1])

    # --- 3/4 Brushed-Steel Illuminated Lightbox Cabinet (x=2..13, y=3..22) ---
    # 3/4 Beveled Top Hood (y=3..6, x=2..13) - clear 4px horizontal top plane!
    c.hline(3, 11, 3, steel[2])
    c.set(11, 3, steel[1])
    # Sunlit top surface rows y=4..5
    for x in range(2, 13):
        if x == 2:
            c.set(x, 4, steel[3]); c.set(x, 5, steel[4])
        elif x == 12:
            c.set(x, 4, steel[1]); c.set(x, 5, steel[0])
        else:
            c.set(x, 4, white[6] if x < 7 else (steel[6] if x < 10 else steel[4]))
            c.set(x, 5, steel[6] if x < 8 else (steel[5] if x < 11 else steel[3]))
    # Front-top hood lip y=6 + receding right corner x=11..13
    for x in range(2, 14):
        if x == 2:
            c.set(x, 6, steel[2])
        elif x <= 9:
            c.set(x, 6, white[6] if x < 6 else steel[5])
        elif x == 10:
            c.set(x, 6, steel[4])
        elif x in (11, 12):
            c.set(x, 6, steel[2])
        else:
            c.set(x, 6, steel[0])

    # Cabinet Vertical Body: front frame (x=2..10, y=7..21) + 3/4 right side wall (x=11..13, y=7..21)
    for y in range(7, 22):
        c.set(2, y, steel[2] if y < 15 else steel[1])   # left outer steel edge
        c.set(3, y, steel[5] if y < 14 else steel[4])   # left brushed bezel
        c.set(10, y, steel[4] if y < 14 else steel[3])  # right front bezel
        # 2px receding 3/4 right side depth wall + 1px dark steel edge
        c.set(11, y, steel[3] if y < 11 else steel[2])
        c.set(12, y, steel[2] if y < 11 else steel[1])
        c.set(13, y, steel[0])
    # Side cabinet service latches on 3/4 side wall
    c.set(11, 10, kuro[1]); c.set(11, 18, kuro[1])

    # Bottom steel cabinet bezel (y=21..22)
    c.hline(3, 10, 21, steel[4])
    c.hline(2, 12, 22, kuro[1])
    c.set(13, 22, CLEAR)

    # --- Glowing Cyan-and-White Acrylic Lightbox Panel (x=4..9, y=7..20, 6x14px) ---
    # 1) Vibrant Cyan Illuminated Header Band (y=7..9, x=4..9)
    for y in range(7, 10):
        for x in range(4, 10):
            if y == 7:
                c.set(x, y, teal[5] if x < 8 else teal[4])
            elif y == 9:
                c.set(x, y, teal[3] if x < 8 else teal[2])
            else:
                c.set(x, y, teal[4])
    # Crisp luminous white micro-lettering in header
    c.set(5, 8, white[6]); c.set(7, 8, white[6]); c.set(8, 8, glass[6])

    # 2) Backlit White & Ice-Cyan Acrylic Body (y=10..20, x=4..9)
    for y in range(10, 21):
        for x in range(4, 10):
            # Subtle cyan edge glow on inner perimeter + bright white backlit core
            if x in (4, 9) or y == 20:
                c.set(x, y, glass[6] if (x + y < 22) else cw[5])
            else:
                c.set(x, y, white[6] if (x + y < 21) else cw[5])

    # 3) Tiny Café Cup Motif (y=11..16, x=5..8)
    c.set(6, 11, teal[4])   # rising cyan steam dot
    c.set(7, 11, glass[5])
    # Cup bowl (x=5..7, y=12..14) + handle (x=8, y=13)
    c.set(5, 12, teal[3]); c.set(6, 12, teal[2]); c.set(7, 12, teal[2])
    c.set(5, 13, teal[2]); c.set(6, 13, navy[2]); c.set(7, 13, navy[2]); c.set(8, 13, teal[3])
    c.set(5, 14, glass[4]); c.set(6, 14, teal[2]); c.set(7, 14, teal[1])
    # Saucer line (y=15, x=5..8)
    c.set(5, 15, glass[5]); c.set(6, 15, teal[3]); c.set(7, 15, teal[3]); c.set(8, 15, glass[4])

    # 4) Directional Shop Arrow Motif (y=17..19, x=5..8)
    # Warm-amber & cyan high-contrast arrow pointing right ->
    c.set(7, 17, teal[3])
    c.set(5, 18, org[4]); c.set(6, 18, teal[2]); c.set(7, 18, navy[2]); c.set(8, 18, teal[2])
    c.set(7, 19, teal[3])

    return c.save("mc-ogv2-prop-signboard-c.png")


def main() -> None:
    builders = [
        gen_stall_a,
        gen_stall_c,
        gen_terrace_a,
        gen_terrace_b,
        gen_terrace_c,
        gen_signboard_c,
    ]
    for fn in builders:
        p = fn()
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
