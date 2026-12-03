#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w2_modern / b05_construction_2.

Generates 6 Gold-standard 3/4 top-down RPG construction props for `modern-city`:
  1. mc-ogv2-prop-hoarding-a.png (32x32, 2x2) - Off-white corrugated steel hoarding panel
  2. mc-ogv2-prop-hoarding-b.png (32x32, 2x2) - Polycarbonate sight-window hoarding + scaffolding
  3. mc-ogv2-prop-hoarding-c.png (32x32, 2x2) - Blue-slate urban site wall + architectural notice
  4. mc-ogv2-prop-sand-a.png     (32x16, 2x1) - Stacked tied sandbags & sculpted granular sand mound
  5. mc-ogv2-prop-sand-b.png     (32x16, 2x1) - 2-tier woven burlap/ochre sandbag barrier wall
  6. mc-ogv2-prop-sand-c.png     (32x16, 2x1) - Gravel & sandbags under folded blue-slate tarp + bricks

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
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
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. mc-ogv2-prop-hoarding-a.png (32x32, 2x2)
#    Japanese steel site hoarding wall panel (clean corrugated off-white steel
#    panels with 3/4 top coping hood/rail, yellow-dark hazard stripe kickplate,
#    small green safety cross sign & galvanized steel bracing)
# =============================================================================
def gen_hoarding_a() -> Path:
    c = Canvas(32, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, kuro, conc = R["steel"], R["kuro"], R["concrete"]
    yel, org, grn, fol = R["yellow"], R["orange"], R["green"], R["foliage"]

    # --- Ground contact shadow (bottom-right & beneath steel base channel) ---
    for y in range(28, 32):
        for x in range(2, 31):
            if y == 31 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(11, 29):
        c.shadow(30, y, inner=(y >= 21))

    # --- Rear Steel Pipe Bracing & Stanchion Tops Visible in 3/4 Above/Behind (y=2..5) ---
    # Rear horizontal ledger pipe (tankan) behind the hoarding cap at y=3..4
    c.hline(3, 27, 3, steel[2])
    c.hline(3, 27, 4, steel[4])
    # Three rear vertical H-post / pipe stanchion tops + clamp couplers (x=4..5, 15..16, 25..26)
    for px in (4, 15, 25):
        c.hline(px, px + 1, 2, steel[2])
        c.set(px, 3, steel[5])
        c.set(px + 1, 3, steel[3])
        # Brass/orange scaffolding clamp coupler hint
        c.set(px, 4, yel[3] if px < 20 else org[3])
        c.set(px + 1, 4, steel[2])
    # Diagonal rear bracing struts peeking at top-right (x=28..29, y=5..10)
    c.set(28, 4, steel[3])
    c.set(29, 5, steel[2])

    # --- 3/4 Top Plane: Slanted Protective Steel Coping Hood / Cap Rail (y=5..10, x=1..29) ---
    # ~30% visible 3/4 top plane (y=2..10 out of y=2..29) giving solid architectural volume
    c.hline(2, 28, 5, steel[1])  # back top outline
    for y in range(6, 10):
        for x in range(1, 30):
            if x == 1:
                c.set(x, y, steel[2] if y < 9 else steel[3])
                continue
            if x == 29:
                c.set(x, y, steel[0])
                continue
            # Modular coping hood ribs every 9px (at x=10, 19)
            if x in (10, 19):
                c.set(x, y, steel[3] if y < 8 else steel[4])
                continue
            if x in (11, 20):
                c.set(x, y, white[6] if y < 9 else cw[5])
                continue
            # Top-left sunlit off-white / galvanized steel slope
            lit = (x + y) < 22
            shd = x > 22
            if y == 6:
                col = cw[5] if lit else (cw[4] if not shd else cw[3])
            elif y == 7:
                col = white[6] if lit else (white[5] if not shd else cw[4])
            elif y == 8:
                col = white[5] if lit else (cw[4] if not shd else cw[3])
            else:
                col = cw[4] if lit else (cw[3] if not shd else cw[2])
            c.set(x, y, col)

    # Rivet / bolt dots along coping hood back & front
    for bx in (4, 9, 13, 18, 22, 26):
        c.set(bx, 6, steel[3])
    # Crisp bright front-top steel coping rail lip at y=10
    c.hline(1, 29, 10, white[6])
    c.hline(18, 28, 10, cw[5])
    c.set(1, 10, steel[4])
    c.set(29, 10, steel[1])

    # --- Front Vertical Corrugated Off-White Steel Hoarding Face (y=11..22, x=1..29) ---
    # Under-coping overhang cast shadow at y=11
    c.hline(1, 29, 11, cw[0])
    c.set(1, 11, steel[1])
    c.set(29, 11, steel[0])

    # Outer & intermediate vertical galvanized steel framing stiles (x=1..2, 10, 19, 28..29)
    for y in range(12, 27):
        c.set(1, y, steel[2] if y < 22 else steel[1])
        c.set(2, y, steel[5] if y < 20 else steel[4])
        c.set(28, y, steel[3] if y < 20 else steel[2])
        c.set(29, y, steel[0])

    # 3 Modular Corrugated Off-White Steel Bays: (3..9), (11..18), (20..27) across y=12..22
    for y in range(12, 23):
        # Vertical panel seam stiles at x=10 and x=19
        c.set(10, y, steel[2] if y % 4 != 1 else steel[4])
        c.set(19, y, steel[2] if y % 4 != 1 else steel[4])
        for x in range(3, 28):
            if x in (10, 19):
                continue
            # Crisp 3px corrugated vertical rib flute pattern: [lit crest, flat face, recessed groove]
            rib = (x - 3) % 3
            bay_shade = 0 if x < 10 else (1 if x < 19 else 2)
            if y == 12:
                # Soft secondary top shade just below overhang
                col = cw[3] if rib == 0 else (cw[2] if rib == 1 else cw[1])
            elif y == 22:
                # Bottom panel channel transition above kickplate
                col = cw[2] if rib != 2 else cw[1]
            else:
                if rib == 0:
                    col = white[6] if (bay_shade == 0 and y < 19) else (white[5] if bay_shade < 2 else cw[4])
                elif rib == 1:
                    col = white[4] if bay_shade == 0 else (cw[4] if bay_shade == 1 else cw[3])
                else:
                    col = cw[2] if bay_shade < 2 else cw[1]
            c.set(x, y, col)

    # Horizontal mid-panel structural stiffening bead / steel cross-strap at y=17 (bays 2 & 3)
    for x in range(11, 28):
        if x == 19:
            continue
        c.set(x, 17, cw[5] if x < 21 else cw[4])
        c.set(x, 18, cw[1] if (x % 3 == 2) else cw[2])

    # --- Small Green Safety Cross Sign ("安全第一" Emblem) on Left Bay (x=4..9, y=13..19) ---
    # Drop shadow on right & bottom (x=10 already stile, bottom y=20)
    c.hline(5, 9, 20, cw[1])
    # Crisp white enamel sign plate (x=4..9, y=13..19 -> 6x7px, centered cross at x=6..7, y=15..17)
    # Wait: make cross symmetric 5x5 inside a 7x7 plate at x=3..9, y=13..19!
    c.rect(3, 13, 9, 19, white[6])
    c.hline(3, 9, 13, grn[2])   # thin green safety border top
    c.hline(3, 9, 19, cw[2])    # bottom sign edge
    c.vline(3, 13, 19, cw[3])
    c.vline(9, 13, 19, cw[2])
    # Iconic Japanese Green Safety Cross (3x3 arms centered at (6, 16))
    c.hline(5, 7, 16, grn[3])
    c.vline(6, 15, 17, grn[3])
    c.set(6, 15, grn[4])        # sunlit top arm of green cross
    c.set(5, 16, grn[4])        # sunlit left arm
    c.set(6, 16, fol[5])        # bright center heart

    # Compact steel contractor badge / serial plate on right bay (x=22..26, y=14..16)
    c.rect(22, 14, 26, 16, steel[4])
    c.hline(23, 25, 15, yel[4])
    c.set(22, 16, steel[1])
    c.set(26, 16, steel[1])

    # --- Yellow-Dark Hazard Stripe Kickplate (y=23..26, x=2..28) ---
    c.hline(2, 28, 22, steel[1])  # crisp steel divider rail above kickplate
    for y in range(23, 27):
        for x in range(2, 29):
            if x in (2, 28):
                c.set(x, y, steel[2] if x == 2 else steel[1])
                continue
            # Crisp 45-degree diagonal tiger hazard stripes (3px yellow / 3px dark kuro)
            stripe = (x + y) % 6
            if stripe < 3:
                if y == 23 and x < 20:
                    col = yel[5] if stripe == 0 else yel[4]
                elif x > 22 or y == 26:
                    col = yel[3]
                else:
                    col = yel[4]
            else:
                col = kuro[2] if (y == 23 and stripe == 3) else kuro[1]
            c.set(x, y, col)
    c.hline(1, 29, 27, kuro[0])  # heavy bottom steel sill outline

    # --- Galvanized Steel Foot Brackets, Diagonal Brace Shoes & Concrete Pads (y=27..30) ---
    # Left & right heavy footing assemblies (x=3..8 and x=22..27) + center support shoe (x=14..16)
    for fx0, fx1 in [(3, 8), (22, 27)]:
        # Concrete pad base (y=29..30)
        c.hline(fx0, fx1, 28, conc[5] if fx0 < 15 else conc[4])
        c.hline(fx0, fx1, 29, conc[3] if fx0 < 15 else conc[2])
        c.hline(fx0, fx1, 30, conc[0])
        c.set(fx0, 29, conc[1])
        c.set(fx1, 29, conc[0])
        # Galvanized steel gusset & diagonal brace plate bolted to sill (y=26..28)
        c.set(fx0 + 1, 26, steel[5])
        c.set(fx0 + 2, 26, steel[4])
        c.set(fx0 + 1, 27, steel[5])
        c.set(fx0 + 2, 27, steel[3])
        c.set(fx0 + 3, 27, steel[4])
        c.set(fx0 + 2, 28, steel[4])
        c.set(fx0 + 3, 28, steel[2])

    # Center steel clamp foot (x=14..16, y=27..29)
    c.hline(14, 16, 27, steel[4])
    c.hline(14, 16, 28, conc[3])
    c.hline(14, 16, 29, conc[0])

    return c.save("mc-ogv2-prop-hoarding-a.png")


# =============================================================================
# 2. mc-ogv2-prop-hoarding-b.png (32x32, 2x2)
#    Construction hoarding panel with transparent polycarbonate sight-window
#    band in middle showing steel scaffolding silhouette behind, safety stripe
#    bottom & precast concrete ballast blocks
# =============================================================================
def gen_hoarding_b() -> Path:
    c = Canvas(32, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, kuro, conc = R["steel"], R["kuro"], R["concrete"]
    glass, yel, org = R["glass"], R["yellow"], R["orange"]

    # --- Ground contact shadow (bottom-right & around concrete ballast blocks) ---
    for y in range(28, 32):
        for x in range(2, 31):
            if y == 31 and (x < 3 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(11, 29):
        c.shadow(30, y, inner=(y >= 22))

    # --- Rear Steel Scaffolding Top Standards Peeking Behind Coping Cap (y=2..4) ---
    # Two vertical scaffolding pipes (x=7..8 and x=22..23) + horizontal ledger bar at y=3
    c.hline(5, 26, 3, steel[2])
    for spx in (7, 22):
        c.set(spx, 2, steel[4])
        c.set(spx + 1, 2, steel[2])
        c.set(spx, 3, org[4])       # orange safety end-cap / clamp on scaffolding pipe!
        c.set(spx + 1, 3, steel[3])
        c.set(spx, 4, steel[4])
        c.set(spx + 1, 4, steel[2])

    # --- 3/4 Top Plane: Galvanized Steel Ribbed Hoarding Canopy / Cap (y=4..10, x=1..29) ---
    c.hline(2, 28, 4, steel[1])
    for y in range(5, 10):
        for x in range(1, 30):
            if x == 1:
                c.set(x, y, steel[2] if y < 8 else steel[3])
                continue
            if x == 29:
                c.set(x, y, steel[0])
                continue
            # Raised galvanized standing seams at x=8, 15, 22
            if x in (8, 15, 22):
                c.set(x, y, steel[6] if x < 20 else steel[5])
                continue
            if x in (9, 16, 23):
                c.set(x, y, steel[2])
                continue
            lit = (x + y) < 21
            shd = x > 21
            if y in (5, 6):
                col = steel[5] if lit else (steel[4] if not shd else steel[3])
            elif y in (7, 8):
                col = cw[4] if lit else (steel[5] if not shd else steel[4])
            else:
                col = steel[4] if not shd else steel[3]
            c.set(x, y, col)

    # Crisp sunlit front steel coping lip at y=10
    c.hline(1, 29, 10, steel[6])
    c.hline(19, 28, 10, steel[5])
    c.set(1, 10, steel[3])
    c.set(29, 10, steel[1])

    # --- Upper Solid Off-White Steel Header Band (y=11..13, x=1..29) ---
    c.hline(1, 29, 11, steel[1])  # under-lip overhang shadow
    for y in (12, 13):
        c.set(1, y, steel[2])
        c.set(2, y, steel[4])
        c.set(28, y, steel[3])
        c.set(29, y, steel[0])
        for x in range(3, 28):
            if x == 15:
                c.set(x, y, steel[3])
            else:
                c.set(x, y, white[5] if (y == 12 and x < 18) else cw[3])

    # --- Middle Transparent Polycarbonate Sight-Window Band (y=14..21, x=1..29) ---
    # Outer vertical steel stiles
    for y in range(14, 22):
        c.set(1, y, steel[2])
        c.set(2, y, steel[4] if y < 19 else steel[3])
        c.set(28, y, steel[2])
        c.set(29, y, steel[0])

    # Dark rubber gasket frame around two wide sight-windows: Left (3..14), Right (16..27)
    c.hline(3, 27, 14, kuro[1])
    c.hline(3, 27, 21, kuro[2])
    c.vline(15, 14, 21, steel[3])  # center steel mullion
    c.set(15, 14, steel[2])
    c.set(15, 21, steel[2])

    # Fill deep site interior visible behind tinted clear polycarbonate (y=15..20)
    for pane_x0, pane_x1 in [(3, 14), (16, 27)]:
        for y in range(15, 21):
            for x in range(pane_x0, pane_x1 + 1):
                if x in (pane_x0, pane_x1):
                    c.set(x, y, glass[1])
                elif y == 15:
                    c.set(x, y, glass[1])  # recessed upper interior shadow
                elif y >= 19:
                    c.set(x, y, glass[2] if (x + y) % 2 == 0 else glass[1])
                else:
                    c.set(x, y, glass[2] if x < 18 else glass[1])

    # --- Steel Scaffolding Silhouette Behind Polycarbonate Window (y=15..20) ---
    # Vertical steel standards behind left & right panes (x=7, x=12, x=19, x=23)
    for sx in (7, 12, 19, 23):
        c.vline(sx, 15, 20, steel[3] if sx < 15 else steel[2])
    # Horizontal scaffolding ledger bar + wooden catwalk plank at y=18
    for x in range(4, 14):
        c.set(x, 18, steel[3])
    for x in range(17, 27):
        c.set(x, 18, steel[2])
    # Crisp diagonal X-braces (sujikai) behind both polycarbonate windows!
    # Left pane X-brace across x=5..10, y=15..20
    for i in range(6):
        c.set(5 + i, 15 + i, glass[4] if i < 3 else steel[3])
        c.set(10 - i, 15 + i, steel[2])
    # Right pane X-brace across x=18..23, y=15..20
    for i in range(6):
        c.set(18 + i, 15 + i, steel[3] if i < 3 else steel[2])
        c.set(23 - i, 15 + i, glass[3])
    # Tiny orange scaffolding safety couplers behind the glass for unmistakable construction read
    c.set(7, 18, org[3])
    c.set(19, 18, org[2])

    # Crisp diagonal specular polycarbonate surface streaks on top of the silhouette!
    # Left window specular streaks
    for dx, dy, col in [
        (4, 19, glass[5]), (5, 18, glass[6]), (6, 17, white[6]), (7, 16, glass[6]), (8, 15, glass[5]),
        (9, 20, glass[4]), (10, 19, glass[5]), (11, 18, glass[4]),
    ]:
        c.set(dx, dy, col)
    # Right window specular streaks
    for dx, dy, col in [
        (17, 19, glass[4]), (18, 18, glass[6]), (19, 17, cw[5]), (20, 16, glass[5]), (21, 15, glass[4]),
        (23, 20, glass[4]), (24, 19, glass[5]), (25, 18, glass[4]),
    ]:
        c.set(dx, dy, col)

    # Polycarbonate bolt washers along top/bottom window retaining strips
    for bx in (5, 12, 18, 25):
        c.set(bx, 14, steel[5])
        c.set(bx, 21, steel[4])

    # --- Lower Yellow-Dark Caution Stripe Skirt (y=22..25, x=1..29) ---
    for y in range(22, 26):
        c.set(1, y, steel[1])
        c.set(29, y, steel[0])
        for x in range(2, 29):
            if x in (2, 28):
                c.set(x, y, steel[3] if x == 2 else steel[1])
                continue
            stripe = (x + y) % 6
            if stripe < 3:
                col = yel[5] if (y == 22 and x < 18 and stripe == 0) else (yel[4] if y < 25 else yel[3])
            else:
                col = kuro[2] if y == 22 else kuro[1]
            c.set(x, y, col)
    c.hline(1, 29, 26, kuro[0])

    # --- Heavy Precast 3/4 Concrete Ballast Blocks at Front Corners (y=25..30) ---
    # Left block (x=2..10, y=25..30), Right block (x=20..28, y=25..30)
    for bx0, bx1 in [(2, 10), (20, 28)]:
        lit_blk = bx0 < 15
        # Cast shadow of ballast block onto stripe skirt behind/right
        if bx1 + 1 <= 28:
            c.set(bx1 + 1, 25, kuro[0])
        # 3/4 Top Face of precast concrete block (y=25..26)
        c.hline(bx0 + 1, bx1 - 1, 24, conc[2])
        for x in range(bx0, bx1 + 1):
            if x in (bx0, bx1):
                c.set(x, 25, conc[2] if x == bx0 else conc[1])
                c.set(x, 26, conc[3] if x == bx0 else conc[1])
            else:
                c.set(x, 25, conc[6] if (lit_blk and x < bx0 + 6) else conc[5])
                c.set(x, 26, conc[5] if lit_blk else conc[4])
        # Steel post socket collar & iron lifting ring on top of block
        mid_x = (bx0 + bx1) // 2
        c.set(mid_x - 1, 24, steel[4])
        c.set(mid_x, 24, steel[5])
        c.set(mid_x, 25, steel[2])
        # Shaded Front Vertical Face of concrete block (y=27..29)
        for y in range(27, 30):
            for x in range(bx0, bx1 + 1):
                if x == bx0:
                    c.set(x, y, conc[2])
                elif x == bx1:
                    c.set(x, y, conc[0])
                elif y == 27:
                    c.set(x, y, conc[4] if x < mid_x + 1 else conc[3])
                elif y == 28:
                    # Subtle pitted aggregate fleck
                    c.set(x, y, conc[2] if (x + y) % 4 == 0 else conc[3])
                else:
                    c.set(x, y, conc[1] if x > mid_x else conc[2])
        c.hline(bx0, bx1, 30, conc[0])

    # Recessed dark gap under center span between the two concrete blocks (x=11..19, y=27..28)
    c.hline(11, 19, 27, R["ink"][0])

    return c.save("mc-ogv2-prop-hoarding-b.png")


# =============================================================================
# 3. mc-ogv2-prop-hoarding-c.png (32x32, 2x2)
#    Blue-slate urban construction site wall panel with posted architectural
#    notice placard, bolted panel seams, steel top rail & grounded shadow
# =============================================================================
def gen_hoarding_c() -> Path:
    c = Canvas(32, 32)
    tile, navy, kaw = R["tile"], R["navy"], R["kawara"]
    steel, kuro, conc = R["steel"], R["kuro"], R["concrete"]
    white, cw = R["white"], R["coolwhite"]
    blue, glass, org, yel, red, grn = R["blue"], R["glass"], R["orange"], R["yellow"], R["red"], R["green"]

    # --- Ground contact shadow (bottom-right & base anchor line) ---
    for y in range(28, 32):
        for x in range(2, 31):
            if y == 31 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 29))
    for y in range(10, 29):
        c.shadow(30, y, inner=(y >= 20))

    # --- 3/4 Top Plane: Acoustic Box-Wall Deck & Heavy Steel Top Rail (y=3..10, x=1..29) ---
    # Rear steel retaining rim at y=4, plus red/amber solar warning lamp on top-left post (y=2..5)
    c.hline(2, 28, 4, tile[0])
    for y in range(5, 10):
        for x in range(1, 30):
            if x == 1:
                c.set(x, y, tile[2] if y < 9 else steel[4])
                continue
            if x == 29:
                c.set(x, y, tile[0])
                continue
            # Bolted modular acoustic box-panel seams on top deck at x=10 and x=20
            if x in (10, 20):
                c.set(x, y, tile[2] if y < 9 else steel[3])
                continue
            if x in (11, 21):
                c.set(x, y, tile[6] if y < 8 else steel[5])
                continue
            lit = (x + y) < 21
            shd = x > 21
            if y == 5:
                col = steel[5] if lit else steel[4]
            elif y in (6, 7):
                col = tile[6] if lit else (tile[5] if not shd else tile[4])
            elif y == 8:
                col = tile[5] if lit else (tile[4] if not shd else tile[3])
            else:
                # Heavy brushed steel front channel rail top
                col = steel[6] if lit else (steel[5] if not shd else steel[4])
            c.set(x, y, col)

    # Crisp sunlit steel top coping rail front lip at y=10
    c.hline(1, 29, 10, cw[5])
    c.hline(17, 28, 10, steel[5])
    c.set(1, 10, steel[4])
    c.set(29, 10, steel[1])
    # Top rail splice bolts
    for bx in (9, 12, 19, 22):
        c.set(bx, 9, steel[3])

    # Solar Red/Orange Construction Warning Lamp on Top-Left Corner (x=3..5, y=2..5)
    c.set(4, 2, red[3])
    c.set(3, 3, red[4]); c.set(4, 3, org[5]); c.set(5, 3, red[2])
    c.set(3, 4, red[3]); c.set(4, 4, red[4]); c.set(5, 4, red[1])
    c.hline(3, 5, 5, steel[2])  # steel lamp collar base

    # --- Front Vertical Blue-Slate Bolted Acoustic Panels (y=11..26, x=1..29) ---
    # Overhang cast shadow under top steel rail at y=11
    c.hline(1, 29, 11, tile[0])

    # 3 Modular Blue-Slate Panels: Bay 1 (2..9), Bay 2 (11..19), Bay 3 (21..28)
    for y in range(12, 27):
        c.set(1, y, tile[1] if y < 22 else tile[0])
        c.set(29, y, tile[0])
        # Bolted vertical seam channels at x=10 and x=20
        c.set(10, y, tile[0])
        c.set(20, y, tile[0])
        for x in range(2, 29):
            if x in (10, 20):
                continue
            is_bay_left = x in (2, 11, 21)
            is_bay_right = x in (9, 19, 28)
            if is_bay_left:
                col = tile[5] if (x < 15 and y < 21) else tile[4]
            elif is_bay_right:
                col = tile[1]
            elif y == 26:
                col = tile[1]
            else:
                # Subtle horizontal acoustic louver / ribbed slate texture
                rib = y % 3
                if x < 10:
                    col = tile[4] if rib == 0 else (tile[3] if rib == 1 else kaw[3])
                elif x < 20:
                    col = tile[4] if (rib == 0 and y < 18) else (tile[3] if rib != 2 else tile[2])
                else:
                    col = tile[3] if rib == 0 else (tile[2] if rib == 1 else kaw[2])
            c.set(x, y, col)

    # Crisp silver steel hex bolts flanking all vertical panel seams (y=13, 18, 24)
    for by in (13, 18, 24):
        for bx in (2, 9, 11, 19, 21, 28):
            c.set(bx, by, steel[6] if bx in (2, 11, 21) else steel[4])

    # --- Posted Architectural Notice Placard ("建築計画のお知らせ", x=4..18, y=13..23) ---
    # 1px drop shadow onto blue-slate wall (right x=19, bottom y=24)
    c.hline(5, 19, 24, tile[0])
    c.vline(19, 14, 24, tile[0])

    # Dark aluminum placard frame (x=4..18, y=13..23) + crisp white board interior (x=5..17, y=14..22)
    c.rect(4, 13, 18, 23, steel[1])
    c.hline(4, 18, 13, steel[4])  # sunlit top aluminum frame bevel
    c.vline(4, 13, 23, steel[3])
    c.rect(5, 14, 17, 22, white[6])
    # Shaded lower-right corner of white board
    for y in range(19, 23):
        for x in range(13, 18):
            c.set(x, y, cw[4] if x + y > 36 else white[5])

    # Header bar at y=14..15: official navy/blue title banner with white dot glyphs
    c.hline(5, 17, 14, blue[3])
    c.set(6, 14, white[6]); c.set(8, 14, white[5]); c.set(10, 14, white[6]); c.set(12, 14, cw[4]); c.set(15, 14, yel[4])
    c.hline(5, 17, 15, cw[3])

    # Left half of placard (x=6..10, y=16..21): miniature architectural tower elevation diagram!
    c.rect(6, 16, 10, 21, glass[5])    # sky backdrop in render box
    c.rect(7, 17, 9, 21, cw[4])        # mini high-rise building mass
    c.vline(7, 17, 21, white[6])       # sunlit left edge of mini building
    c.set(8, 18, glass[3]); c.set(8, 20, glass[3])  # mini windows
    c.set(6, 20, grn[4]); c.set(6, 21, grn[2])      # tiny street tree beside building
    c.set(10, 21, grn[3])

    # Right half of placard (x=12..16, y=16..21): statutory permit data table lines
    c.hline(12, 16, 16, org[4])        # orange sub-header bar
    c.hline(12, 16, 18, steel[3])      # row 1 text
    c.set(14, 18, cw[4])
    c.hline(12, 15, 20, steel[2])      # row 2 text
    c.hline(12, 16, 21, cw[2])         # row 3 schedule grid

    # --- Secondary Compact Safety / Hardhat Notice Poster on Right Bay (x=22..26, y=15..21) ---
    c.hline(23, 27, 22, tile[0])
    c.rect(22, 15, 26, 21, white[5])
    c.hline(22, 26, 15, yel[4])        # yellow caution header
    # Tiny green/yellow safety emblem + text line
    c.set(24, 17, grn[3]); c.set(23, 18, grn[4]); c.set(24, 18, yel[4]); c.set(25, 18, grn[2])
    c.hline(23, 25, 20, steel[2])

    # --- Heavy Galvanized Base Sill Channel & Bolted Anchor Shoes (y=27..30) ---
    c.hline(1, 29, 27, steel[4])
    c.hline(18, 29, 27, steel[3])
    c.hline(1, 29, 28, kuro[1])
    # Three bolted steel anchor feet on concrete curb pads (x=3..6, x=14..16, x=24..27)
    for ax0, ax1 in [(3, 6), (14, 16), (24, 27)]:
        c.hline(ax0, ax1, 28, steel[4] if ax0 < 18 else steel[3])
        c.hline(ax0, ax1, 29, conc[3] if ax0 < 18 else conc[2])
        c.hline(ax0, ax1, 30, conc[0])
        c.set(ax0 + 1, 27, steel[6] if ax0 < 18 else steel[5])

    return c.save("mc-ogv2-prop-hoarding-c.png")


# =============================================================================
# Helper for sculpted 3D woven sandbags (used in sand-a, sand-b, sand-c)
# =============================================================================
def draw_sandbag(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    tone: str = "beige",
    neck_side: str | None = "left",
    twine_col: tuple[int, int, int, int] | None = None,
) -> None:
    """Sculpt a plump 3/4 woven sandbag with top plane, front belly, seam fold & tied neck."""
    cream, straw, cedar, wood, soil = R["cream"], R["straw"], R["cedar"], R["wood"], R["soil"]
    fw = R["floorwood"]

    if tone == "beige":
        # Bright woven polypropylene/canvas construction sandbag
        c_hi, c_top, c_mid, c_shd, c_drk, c_out = (
            cream[6], cream[5], cream[4], straw[3], straw[1], wood[1]
        )
        weave_alt = straw[4]
    else:
        # Warm burlap / ochre-tan jute sandbag
        c_hi, c_top, c_mid, c_shd, c_drk, c_out = (
            cream[5], cedar[6], cedar[5], straw[2], wood[2], wood[0]
        )
        weave_alt = fw[5]

    x1 = x0 + w - 1
    y1 = y0 + h - 1
    top_split = y0 + max(2, h // 2)

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Rounded pillow corners
            if (y in (y0, y1)) and (x in (x0, x1)):
                continue
            # Material-tinted outline
            if y == y0:
                c.set(x, y, straw[2] if x < (x0 + x1) // 2 else c_drk)
            elif y == y1:
                c.set(x, y, c_out)
            elif x == x0:
                c.set(x, y, straw[2] if y < top_split else c_drk)
            elif x == x1:
                c.set(x, y, c_out)
            elif y < top_split:
                # 3/4 Sunlit Top Cushion Plane of Sandbag
                if x < x0 + (w * 2) // 3 and y == y0 + 1:
                    col = c_hi
                else:
                    col = c_top if ((x + y) % 3 != 0) else weave_alt
                c.set(x, y, col)
            elif y == top_split:
                # Plump 3/4 equator seam / fold ridge
                if x < x0 + w // 2:
                    col = c_top
                elif (x + y) % 2 == 0:
                    col = c_mid
                else:
                    col = weave_alt
                c.set(x, y, col)
            else:
                # Shaded vertical front belly of sandbag
                col = c_mid if (x < x0 + w // 2 and y < y1 - 1) else (c_shd if x < x1 - 1 else c_drk)
                c.set(x, y, col)

    # Diagonal tension crease near bag middle
    cx = x0 + w // 2
    if y0 + 2 <= y1 - 1:
        c.set(cx, y0 + 2, c_shd)
        if cx + 1 < x1:
            c.set(cx + 1, min(y1 - 1, y0 + 3), c_drk)

    # Cinched tied drawstring neck + ruffled bag ear
    tw = twine_col if twine_col is not None else R["orange"][3]
    my = y0 + h // 2
    if neck_side == "left" and x0 >= 1:
        c.set(x0, my - 1, tw)
        c.set(x0, my, tw)
        c.set(x0 - 1, my - 1, c_top)
        c.set(x0 - 1, my, c_shd)
    elif neck_side == "right" and x1 + 1 < c.w:
        c.set(x1, my - 1, tw)
        c.set(x1, my, tw)
        c.set(x1 + 1, my - 1, c_mid)
        c.set(x1 + 1, my, soil[1])


# =============================================================================
# 4. mc-ogv2-prop-sand-a.png (32x16, 2x1)
#    Detailed construction sandbags & sculpted sand mound (stacked tied
#    woven-beige sandbags piled neatly beside a textured granular sand heap
#    with sunlit ridge & dark crevices — NOT a flat 4-color triangle!)
# =============================================================================
def gen_sand_a() -> Path:
    c = Canvas(32, 16)
    cream, straw, cedar = R["cream"], R["straw"], R["cedar"]
    wood, soil, earth, stone = R["wood"], R["soil"], R["earth"], R["stone"]
    org, red = R["orange"], R["red"]

    # --- Ground Contact Shadow (y=13..15, x=2..30) ---
    for y in range(13, 16):
        for x in range(2, 31):
            if y == 15 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 14 and x <= 29))
    for y in range(10, 14):
        c.shadow(29, y, inner=True)
        if y >= 11:
            c.shadow(30, y, inner=False)

    # --- Right & Center: Sculpted Multi-Faceted Granular Sand Mound (x=10..29, y=2..14) ---
    # Asymmetric 2-lobed construction sand heap: main shovel crest at x=19..21 (y=2),
    # secondary right shoulder at x=24..26 (y=5), wind/shovel ridge S-curving down to x=15, y=12.
    # Define upper silhouette y_top(x) for x=10..29:
    top_profile = {
        10: 9, 11: 8, 12: 7, 13: 6, 14: 5, 15: 4, 16: 4, 17: 3,
        18: 2, 19: 2, 20: 2, 21: 3, 22: 3, 23: 4, 24: 5, 25: 5,
        26: 6, 27: 8, 28: 10, 29: 12,
    }
    # Winding S-curve crest dividing sunlit top-left slope from shaded right/front slip-face
    ridge_x_by_y = {
        2: 19, 3: 20, 4: 20, 5: 19, 6: 19, 7: 18, 8: 18, 9: 17, 10: 17, 11: 16, 12: 16, 13: 15
    }

    for x, yt in top_profile.items():
        yb = 13 if x < 28 else 12
        for y in range(yt, yb + 1):
            rx = ridge_x_by_y.get(y, 18)
            # Material-tinted warm earthy outline
            if y == yt:
                if x <= rx:
                    c.set(x, y, straw[3] if y <= 4 else straw[2])
                else:
                    c.set(x, y, cedar[3] if y <= 5 else wood[2])
                continue
            if y == yb:
                c.set(x, y, wood[1] if x > 18 else soil[1])
                continue
            if x == 29:
                c.set(x, y, wood[1])
                continue

            # Sharp sunlit crest highlight along the sculpted ridge!
            if x == rx or (x == rx - 1 and y <= 6):
                c.set(x, y, cream[6] if y <= 7 else cream[5])
                continue

            if x < rx:
                # 3/4 Sunlit Top-Left Slope (granular fine sand dither clusters, 2-3px pebbles)
                g = (x * 3 + y * 5) % 7
                if y <= yt + 2:
                    col = cream[6] if g in (0, 1, 2) else cream[5]
                elif y <= 9:
                    col = cream[5] if g not in (3, 6) else (straw[4] if g == 3 else cedar[6])
                else:
                    col = cream[4] if g < 4 else straw[3]
                c.set(x, y, col)
            else:
                # Shaded Right & Front Slip-Face with slump ripples & dark grain crevices
                dist = x - rx
                g = (x * 5 + y * 3) % 8
                if dist <= 2 and y <= 7:
                    col = cedar[6] if g < 3 else cedar[5]
                elif y >= 11 or x >= 26:
                    col = wood[2] if g in (0, 4) else (soil[2] if g < 5 else cedar[3])
                else:
                    col = cedar[4] if g in (1, 2, 5) else (straw[3] if g in (0, 3) else earth[2])
                c.set(x, y, col)

    # Hand-sculpted granular slump crevices, coarse pebbles & sunlit sand ripples on the heap
    sand_details = [
        # Secondary right shoulder highlight & crevice pocket (around x=23..26, y=5..9)
        (23, 5, cedar[5]), (24, 6, cream[5]), (25, 6, cedar[5]),
        (22, 6, wood[3]),  (22, 7, soil[2]),  # slump notch between main peak & shoulder!
        # Granular pebble flecks & micro-ledges on slip-face
        (20, 8, cedar[6]), (21, 8, wood[2]),
        (23, 9, cedar[5]), (24, 9, wood[2]), (25, 10, soil[1]),
        (19, 11, cedar[5]), (20, 11, soil[2]), (22, 11, stone[4]), (23, 12, wood[1]),
        # Sunlit sand grains & shadow dimples on left slope
        (15, 6, cream[6]), (16, 7, straw[3]), (17, 9, cream[6]), (16, 10, cedar[4]),
    ]
    for sx, sy, scol in sand_details:
        c.set(sx, sy, scol)

    # Cast shadow of the sandbag stack onto the sand mound at x=12..15, y=6..13
    for sy in range(7, 13):
        c.set(14, sy, soil[2] if sy < 10 else wood[1])
        if sy >= 9:
            c.set(15, sy, cedar[3])

    # --- Left Side: Neatly Stacked Tied Woven-Beige Sandbags (x=1..14, y=4..13) ---
    # Bottom-left sandbag (x=1..8, y=9..13, 8x5) with red/orange twine neck on left
    draw_sandbag(c, 1, 9, 8, 5, tone="beige", neck_side="left", twine_col=red[3])
    # Bottom-right sandbag tucked beside/into sand heap (x=8..15, y=9..13, 8x5)
    draw_sandbag(c, 8, 9, 7, 5, tone="burlap", neck_side="right", twine_col=org[3])
    # Dark vertical cleft between the two bottom bags at x=8
    c.vline(8, 10, 13, wood[1])

    # Cast shadow of upper sandbag across the two lower bags at y=9
    c.hline(3, 12, 9, straw[1])
    c.set(8, 9, wood[0])

    # Upper-tier plump sandbag resting angled on top (x=3..12, y=4..9, 10x6)
    draw_sandbag(c, 3, 4, 9, 5, tone="beige", neck_side="left", twine_col=org[4])

    # Scattered loose sand grains & small spilled clumps along front base (y=13..14)
    loose_grains = [
        (4, 14, cream[4]), (6, 14, straw[3]), (11, 14, cedar[4]),
        (16, 14, cream[5]), (17, 14, cedar[4]), (18, 14, soil[2]),
        (21, 14, straw[3]), (24, 14, cedar[3]), (27, 13, cedar[4]), (28, 13, soil[2]),
    ]
    for gx, gy, gcol in loose_grains:
        c.set(gx, gy, gcol)

    return c.save("mc-ogv2-prop-sand-a.png")


# =============================================================================
# 5. mc-ogv2-prop-sand-b.png (32x16, 2x1)
#    Stacked woven burlap/poly sandbag wall (2 tiers of plump tied sandbags
#    with seam folds, warm ochre shading & scattered loose grains)
# =============================================================================
def gen_sand_b() -> Path:
    c = Canvas(32, 16)
    cream, straw, cedar = R["cream"], R["straw"], R["cedar"]
    wood, soil, dw = R["wood"], R["soil"], R["darkwood"]
    org, red = R["orange"], R["red"]

    # --- Ground Contact Shadow (y=13..15, x=2..30) ---
    for y in range(13, 16):
        for x in range(2, 31):
            if y == 15 and (x < 3 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 14 and x <= 29))
    for y in range(8, 14):
        c.shadow(29, y, inner=True)
        if y >= 10:
            c.shadow(30, y, inner=False)

    # Dark interior backing so staggered joints have rich deep crevices (zero holes)
    c.rect(3, 5, 27, 12, dw[1])

    # --- Lower Tier: 4 Plump Staggered Woven Sandbags (y=8..13, x=1..29) ---
    # Bag L1 (x=1..8), Bag L2 (x=8..15), Bag L3 (x=15..22), Bag L4 (x=22..29)
    draw_sandbag(c, 1, 8, 8, 6, tone="burlap", neck_side="left", twine_col=org[3])
    draw_sandbag(c, 8, 8, 8, 6, tone="beige", neck_side=None)
    draw_sandbag(c, 15, 8, 8, 6, tone="burlap", neck_side=None)
    draw_sandbag(c, 22, 8, 7, 6, tone="beige", neck_side="right", twine_col=red[3])

    # Deep vertical inter-bag compression clefts & stitched seam details on lower tier
    for cx in (8, 15, 22):
        c.vline(cx, 9, 13, wood[0])
        c.set(cx - 1, 11, wood[2])
        c.set(cx + 1, 10, cream[5] if cx < 20 else cedar[5])

    # Receding 3/4 shaded right-end cheek on Bag L4 (x=27..28, y=9..13)
    for y in range(9, 13):
        c.set(27, y, straw[2] if y < 11 else wood[2])
        c.set(28, y, wood[0])

    # Continuous overhang cast shadow of Tier 2 pressing into Tier 1 at y=8
    for x in range(3, 27):
        c.set(x, 8, wood[0] if x in (8, 15, 22) else wood[1])

    # --- Upper Tier: 3 Broad 3/4 Top-Plane Plump Sandbags (y=2..8, x=2..27) ---
    # ~42% visible top surface across y=2..5!
    # Bag U1 (x=2..10), Bag U2 (x=10..19), Bag U3 (x=19..27)
    draw_sandbag(c, 2, 2, 9, 6, tone="beige", neck_side="left", twine_col=red[3])
    draw_sandbag(c, 10, 2, 9, 6, tone="burlap", neck_side=None)
    draw_sandbag(c, 19, 2, 8, 6, tone="beige", neck_side="right", twine_col=org[4])

    # Reinforce upper inter-bag creases & cinched tie knots (at x=10 and x=19)
    for ux in (10, 19):
        c.vline(ux, 3, 7, wood[1])
        c.set(ux, 2, CLEAR)  # crisp V-notch scallop along top silhouette between bags!
        c.set(ux - 1, 2, straw[2])
        c.set(ux + 1, 2, straw[2])
    # Extra tied bag neck detail at center junction (x=10..11, y=4..5)
    c.set(10, 4, org[3])
    c.set(10, 5, red[2])
    c.set(9, 4, cream[5])

    # Rich woven burlap cross-stitch texture & warm ochre shading across upper bags
    burlap_stitches = [
        (5, 4, straw[4]), (7, 3, cream[6]), (6, 6, cedar[4]),
        (13, 3, cream[5]), (15, 4, straw[3]), (14, 6, wood[3]), (16, 5, cedar[6]),
        (21, 3, cream[6]), (23, 4, straw[4]), (24, 6, straw[2]), (25, 5, straw[3]),
    ]
    for bx, by, bcol in burlap_stitches:
        c.set(bx, by, bcol)

    # --- Scattered Loose Ochre Sand Grains Along Front Foot of Wall (y=13..14) ---
    for gx, gy, gcol in [
        (3, 14, cedar[5]), (5, 14, straw[3]), (9, 14, cream[5]), (10, 14, soil[2]),
        (14, 14, cedar[4]), (17, 14, straw[4]), (20, 14, cream[4]), (24, 14, cedar[3]),
        (26, 14, soil[2]),
    ]:
        c.set(gx, gy, gcol)

    return c.save("mc-ogv2-prop-sand-b.png")


# =============================================================================
# 6. mc-ogv2-prop-sand-c.png (32x16, 2x1)
#    Gravel & sandbags construction supply pile covered partially by a folded
#    blue-slate tarp weighted by bricks/sandbags, rich granular texture & shadow
# =============================================================================
def gen_sand_c() -> Path:
    c = Canvas(32, 16)
    blue, tile, navy = R["blue"], R["tile"], R["navy"]
    stone, conc, pave, kuro, steel = R["stone"], R["concrete"], R["pavement"], R["kuro"], R["steel"]
    brick, red, org = R["brick"], R["red"], R["orange"]
    cream, straw, wood = R["cream"], R["straw"], R["wood"]

    # --- Ground Contact Shadow (y=13..15, x=2..30) ---
    for y in range(13, 16):
        for x in range(2, 31):
            if y == 15 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 14 and x <= 29))
    for y in range(9, 14):
        c.shadow(29, y, inner=True)
        if y >= 10:
            c.shadow(30, y, inner=False)

    # --- Right Half: Exposed Coarse Crushed Gravel Heap ("砕石", x=15..29, y=4..13) ---
    gravel_top = {
        15: 5, 16: 4, 17: 4, 18: 4, 19: 3, 20: 3, 21: 3,
        22: 4, 23: 4, 24: 5, 25: 6, 26: 7, 27: 8, 28: 10, 29: 12,
    }
    for x, yt in gravel_top.items():
        yb = 13 if x < 28 else 12
        for y in range(yt, yb + 1):
            if y == yt:
                c.set(x, y, pave[2] if x < 23 else pave[1])
                continue
            if y == yb or x == 29:
                c.set(x, y, pave[0])
                continue
            # Multi-faceted angular crushed stone chips (2px clusters, top-left lit)
            chip = ((x // 2) * 5 + y * 3 + (x % 2)) % 7
            lit_zone = (x <= 22 and y <= 7)
            mid_zone = (x <= 25 and y <= 10)
            if lit_zone:
                col = conc[6] if chip in (0, 1) else (stone[5] if chip in (2, 3) else pave[4])
            elif mid_zone:
                col = conc[4] if chip in (0, 2) else (pave[3] if chip in (1, 4) else stone[2])
            else:
                col = pave[2] if chip in (0, 3) else (pave[1] if chip in (1, 5) else kuro[2])
            c.set(x, y, col)

    # Hand-placed angular gravel chip highlights & dark interstices so it reads unmistakably gravelly!
    gravel_chips = [
        (19, 4, conc[6]), (20, 4, white_chip := R["coolwhite"][4]), (21, 5, pave[2]),
        (22, 5, conc[5]), (23, 6, pave[1]), (20, 6, conc[5]), (21, 7, kuro[2]),
        (24, 7, conc[5]), (25, 8, pave[1]), (22, 8, stone[5]), (23, 9, pave[1]),
        (26, 9, conc[4]), (24, 10, conc[4]), (25, 11, pave[0]), (27, 11, stone[3]),
    ]
    for gx, gy, gcol in gravel_chips:
        c.set(gx, gy, gcol)

    # Cast shadow of the folded blue tarp edge onto the gravel mound (diagonal x=16..19, y=4..10)
    for sy in range(4, 11):
        sx = 16 + (sy - 4) // 2
        c.set(sx, sy, pave[0])
        if sx + 1 <= 27:
            c.set(sx + 1, sy, pave[1])

    # --- Left & Center: Folded Blue-Slate Construction Tarp Draped Over Supply Pile (x=2..18, y=2..13) ---
    tarp_top = {
        2: 9, 3: 6, 4: 4, 5: 3, 6: 2, 7: 2, 8: 2, 9: 2,
        10: 2, 11: 3, 12: 3, 13: 3, 14: 4, 15: 4, 16: 5, 17: 7, 18: 9,
    }
    for x, yt in tarp_top.items():
        # Diagonal right-side fold edge tapers back above the tucked sandbag
        yb = 12 if x <= 14 else (11 if x == 15 else 10)
        for y in range(yt, yb + 1):
            if y == yt:
                c.set(x, y, navy[2] if x < 12 else tile[1])
                continue
            if x == 2:
                c.set(x, y, navy[1])
                continue
            if y == yb:
                c.set(x, y, navy[0])
                continue

            # 3/4 Top Draped Plane (y <= 6) vs Front Draped Skirt with Diagonal Tension Folds (y >= 7)
            fold = (x + y * 2) % 6
            if y <= 6:
                if x <= 11 and y <= 4:
                    col = blue[5] if fold in (0, 1) else (tile[5] if fold == 2 else blue[4])
                else:
                    col = tile[5] if fold == 0 else (blue[4] if fold < 4 else tile[3])
            else:
                if fold == 0:
                    col = navy[1]  # deep tarp crease trough
                elif fold in (1, 2) and x < 13:
                    col = blue[4] if y < 10 else tile[4]  # lit tarp fold ridge
                elif x > 13 or y >= 11:
                    col = tile[2] if fold % 2 == 0 else navy[2]
                else:
                    col = blue[3] if fold == 3 else tile[3]
            c.set(x, y, col)

    # Turned-back pale slate underside flap along the right diagonal fold (x=12..17, y=4..9)
    flap_pixels = [
        (13, 4, tile[6]), (14, 5, tile[6]), (15, 5, tile[5]),
        (14, 6, tile[5]), (15, 6, tile[6]), (16, 6, tile[4]),
        (15, 7, tile[4]), (16, 7, tile[5]), (17, 8, tile[4]),
        (16, 8, tile[2]), (17, 9, tile[3]),
        # Dark fold seam line separating top blue sheet from turned-back flap
        (12, 4, navy[2]), (13, 5, navy[2]), (14, 7, navy[1]), (15, 8, navy[1]),
    ]
    for fx, fy, fcol in flap_pixels:
        c.set(fx, fy, fcol)

    # Reinforced bottom tarp hem + silver aluminum grommet eyelets (y=11..12, x=4..13)
    c.hline(3, 13, 11, blue[3])
    for eyelet_x in (5, 9, 13):
        c.set(eyelet_x, 11, steel[6])
        c.set(eyelet_x + 1, 11, navy[0])

    # --- Tucked Plump Sandbag Weighting the Center-Right Tarp Corner (x=13..21, y=9..13) ---
    draw_sandbag(c, 13, 9, 8, 5, tone="beige", neck_side="right", twine_col=org[3])

    # --- Terracotta / Red Construction Bricks Weighting the Tarp Top & Left Skirt ---
    # 1) Pair of bricks sitting on top-left plateau of the blue tarp (x=6..10, y=3..6)
    # Cast shadow of bricks onto tarp
    c.hline(7, 11, 6, navy[1])
    c.set(11, 5, navy[1])
    # Brick 1 (back-left x=6..9, y=3..4) & Brick 2 (front-angled x=7..10, y=4..5)
    c.hline(6, 9, 3, brick[6])     # sunlit 3/4 brick top
    c.set(6, 3, brick[5]); c.set(9, 3, brick[4])
    c.hline(6, 9, 4, brick[3])     # brick 1 front face
    c.hline(7, 10, 4, red[4])      # brick 2 sunlit top bevel
    c.set(10, 4, brick[4])
    c.hline(7, 10, 5, brick[2])    # brick 2 shaded front face
    c.set(7, 5, brick[3]); c.set(10, 5, brick[1])

    # 2) Heavy brick pair pinning the bottom-left tarp skirt (x=2..6, y=11..13)
    c.hline(2, 6, 11, brick[5])    # sunlit brick top face
    c.set(2, 11, brick[3]); c.set(6, 11, brick[4])
    c.hline(2, 6, 12, brick[3])    # brick front face
    c.set(4, 12, brick[1])         # mortar/joint split between two bricks!
    c.set(6, 12, brick[1])
    c.hline(2, 6, 13, brick[0])    # dark brick bottom outline

    # --- Scattered Gravel Chips & Sand Flecks Along Base (y=13..14) ---
    for sx, sy, scol in [
        (8, 13, conc[4]), (10, 14, straw[3]), (16, 14, cream[4]),
        (22, 14, conc[5]), (23, 14, pave[2]), (25, 14, stone[4]), (27, 13, conc[4]),
    ]:
        c.set(sx, sy, scol)

    return c.save("mc-ogv2-prop-sand-c.png")


def main() -> None:
    outputs = [
        gen_hoarding_a(),
        gen_hoarding_b(),
        gen_hoarding_c(),
        gen_sand_a(),
        gen_sand_b(),
        gen_sand_c(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
