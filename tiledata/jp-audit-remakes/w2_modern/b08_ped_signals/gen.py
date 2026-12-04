#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 2 Batch 8 (`b08_ped_signals`).

Generates 6 Gold-standard 3/4 top-down Japanese pedestrian crosswalk signals (`16x48`, `1x3`):
  1. mc-ogv2-prop-ped-signal-g-a.png - Style A (Tokyo galvanized-steel urban pole, GREEN walk)
  2. mc-ogv2-prop-ped-signal-g-b.png - Style B (Historic Tokyo warm dark-bronze pole, GREEN walk)
  3. mc-ogv2-prop-ped-signal-g-c.png - Style C (Modern Tokyo sleek dark-charcoal flat-LED, GREEN walk)
  4. mc-ogv2-prop-ped-signal-r-a.png - Style A paired RED stop state (exact pole/housing alignment)
  5. mc-ogv2-prop-ped-signal-r-b.png - Style B paired RED stop state (exact pole/housing alignment)
  6. mc-ogv2-prop-ped-signal-r-c.png - Style C paired RED stop state (exact pole/housing alignment)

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
# Shared Japanese Pedestrian LED Lens Renderers (7x7 recess at x=4..10)
# =============================================================================
def paint_red_lens(c: Canvas, x0: int, y0: int, active: bool) -> None:
    """Paint 7x7 upper RED pedestrian compartment (`x0..x0+6`, `y0..y0+6`)."""
    red, org, maple, kuro, ink = R["red"], R["orange"], R["maple"], R["kuro"], R["ink"]

    if not active:
        # Unlit smoked LED matrix lens: deep dark recess with subtle glass glint
        c.rect(x0, y0, x0 + 6, y0 + 6, kuro[0])
        c.hline(x0, x0 + 6, y0, ink[0])  # under-visor shadow
        c.vline(x0, y0, y0 + 6, ink[0])
        c.hline(x0 + 1, x0 + 6, y0 + 6, kuro[1])
        c.vline(x0 + 6, y0 + 1, y0 + 6, kuro[1])
        # Subtle smoked-lens diagonal glint & faint unlit diode grid hint
        c.set(x0 + 1, y0 + 1, kuro[2])
        c.set(x0 + 2, y0 + 1, kuro[1])
        c.set(x0 + 1, y0 + 2, kuro[1])
        c.set(x0 + 3, y0 + 2, maple[0])
        c.set(x0 + 3, y0 + 3, maple[0])
        return

    # Active glowing CRIMSON standing pedestrian ("止まれ")
    c.rect(x0, y0, x0 + 6, y0 + 6, maple[0])
    # Ambient ruby LED bloom around figure
    for dx, dy in [
        (2, 0), (4, 0), (1, 1), (5, 1), (0, 2), (6, 2),
        (2, 3), (4, 3), (1, 5), (5, 5),
    ]:
        c.set(x0 + dx, y0 + dy, red[0])

    # Standing figure pixels (dx, dy, color) - symmetric upright posture, arms at sides
    standing_px = [
        # Head (dy=0..1, centered at dx=3)
        (2, 0, red[2]), (3, 0, red[5]), (4, 0, red[2]),
        (2, 1, red[4]), (3, 1, org[5]), (4, 1, red[4]),
        # Broad shoulders & upper chest (dy=2)
        (1, 2, red[3]), (2, 2, red[5]), (3, 2, org[5]), (4, 2, red[5]), (5, 2, red[3]),
        # Arms straight down beside torso with dark separation gaps at dx=2,4 (dy=3)
        (1, 3, red[4]), (2, 3, red[0]), (3, 3, red[5]), (4, 3, red[0]), (5, 3, red[4]),
        # Hands & hips (dy=4)
        (1, 4, red[2]), (2, 4, red[4]), (3, 4, red[4]), (4, 4, red[4]), (5, 4, red[2]),
        # Straight vertical legs standing together (dy=5..6)
        (2, 5, red[5]), (3, 5, red[1]), (4, 5, red[4]),
        (2, 6, red[4]), (3, 6, maple[1]), (4, 6, red[3]),
    ]
    for dx, dy, col in standing_px:
        c.set(x0 + dx, y0 + dy, col)


def paint_green_lens(c: Canvas, x0: int, y0: int, active: bool) -> None:
    """Paint 7x7 lower GREEN pedestrian compartment (`x0..x0+6`, `y0..y0+6`)."""
    grn, teal, cw, kuro, ink = R["green"], R["teal"], R["coolwhite"], R["kuro"], R["ink"]

    if not active:
        # Unlit smoked LED matrix lens: deep dark recess
        c.rect(x0, y0, x0 + 6, y0 + 6, kuro[0])
        c.hline(x0, x0 + 6, y0, ink[0])
        c.vline(x0, y0, y0 + 6, ink[0])
        c.hline(x0 + 1, x0 + 6, y0 + 6, kuro[1])
        c.vline(x0 + 6, y0 + 1, y0 + 6, kuro[1])
        # Subtle glass reflection + faint dark-emerald unlit matrix hint
        c.set(x0 + 1, y0 + 1, kuro[2])
        c.set(x0 + 2, y0 + 1, kuro[1])
        c.set(x0 + 1, y0 + 2, kuro[1])
        c.set(x0 + 3, y0 + 2, grn[0])
        c.set(x0 + 3, y0 + 3, teal[0])
        return

    # Active glowing EMERALD-GREEN ("青信号") briskly striding pedestrian facing left
    c.rect(x0, y0, x0 + 6, y0 + 6, grn[0])
    c.set(x0, y0, teal[0])
    c.set(x0 + 6, y0, teal[0])
    # Soft emerald inner bloom around figure
    for dx, dy in [
        (1, 0), (4, 0), (1, 1), (5, 2), (1, 4), (5, 4), (3, 5), (2, 6), (4, 6),
    ]:
        c.set(x0 + dx, y0 + dy, teal[1])

    walking_px = [
        # Head slightly forward-left in walking stride (dy=0..1)
        (2, 0, grn[4]), (3, 0, teal[5]),
        (2, 1, teal[5]), (3, 1, cw[5]), (4, 1, grn[3]),
        # Shoulders & swinging upper arms (dy=2)
        (1, 2, grn[4]), (2, 2, grn[5]), (3, 2, teal[5]), (4, 2, grn[4]),
        # Wide arm swing (front hand dx=0, torso dx=2..3, rear hand dx=5) (dy=3)
        (0, 3, grn[5]), (1, 3, teal[3]), (2, 3, teal[4]), (3, 3, grn[5]), (4, 3, teal[1]), (5, 3, grn[4]),
        # Hip stride split (dy=4)
        (2, 4, teal[5]), (3, 4, grn[4]), (4, 4, grn[4]),
        # Wide striding shins in inverted-V (dy=5)
        (1, 5, grn[5]), (2, 5, grn[3]), (4, 5, grn[4]), (5, 5, teal[4]),
        # Front stepping foot & rear push-off foot (dy=6)
        (0, 6, grn[4]), (1, 6, teal[5]), (5, 6, grn[4]), (6, 6, grn[3]),
    ]
    for dx, dy, col in walking_px:
        c.set(x0 + dx, y0 + dy, col)


def paint_ground_shadow(c: Canvas) -> None:
    """Grounded bottom-right 3/4 contact + cast pole shadow inside foot tile."""
    # Inner dark contact shadow right around base flange & bottom-right cast
    for x in range(5, 13):
        c.shadow(x, 45, inner=(x <= 11))
    for x in range(6, 14):
        c.shadow(x, 46, inner=(x <= 10))
    c.shadow(12, 43, inner=False)
    c.shadow(12, 44, inner=True)
    c.shadow(13, 44, inner=False)
    c.shadow(13, 45, inner=False)
    c.shadow(14, 45, inner=False)


# =============================================================================
# Style A: Tokyo Standard Galvanized-Steel Urban Pedestrian Signal
# =============================================================================
def build_style_a(is_green: bool) -> Path:
    c = Canvas(16, 48)
    steel, cw, kuro = R["steel"], R["coolwhite"], R["kuro"]
    yel, org, white = R["yellow"], R["orange"], R["white"]
    red, teal = R["red"], R["teal"]

    # --- 1. Top Galvanized Pole Cap Finial (y=1..3, x=6..9) ---
    c.set(7, 1, cw[4]); c.set(8, 1, steel[5])
    c.set(6, 2, steel[3]); c.set(7, 2, cw[5]); c.set(8, 2, steel[5]); c.set(9, 2, steel[1])
    c.set(6, 3, steel[2]); c.set(7, 3, steel[5]); c.set(8, 3, steel[3]); c.set(9, 3, steel[0])

    # --- 2. 3/4 Top Roof Deck of Signal Housing (y=4..6, x=2..13) ---
    # Back bevel y=4 (rounded back corners)
    c.hline(3, 12, 4, steel[2])
    c.hline(4, 9, 4, steel[4])
    c.set(7, 4, steel[5])  # top mounting lug
    # Broad 3/4 horizontal roof top y=5
    c.set(2, 5, steel[2])
    for x in range(3, 8):
        c.set(x, 5, cw[4] if x < 6 else steel[6])
    for x in range(8, 12):
        c.set(x, 5, steel[5] if x < 10 else steel[4])
    c.set(12, 5, steel[2]); c.set(13, 5, steel[0])
    # Crisp sunlit front-top roof bevel y=6
    c.set(2, 6, steel[3])
    for x in range(3, 11):
        c.set(x, 6, cw[5] if x < 8 else steel[6])
    c.set(11, 6, steel[4]); c.set(12, 6, steel[2]); c.set(13, 6, steel[0])

    # --- 3. Signal Housing Body, Side Depth & Dual Sun-Visor Hoods (y=7..25) ---
    for y in range(7, 25):
        # Left outline (x=2) & sunlit left bezel (x=3)
        c.set(2, y, steel[1] if y < 18 else steel[0])
        c.set(3, y, steel[6] if y < 15 else steel[5])
        # Right front bezel (x=11), 3/4 right side wall (x=12), right dark edge (x=13)
        c.set(11, y, steel[4] if y < 16 else steel[3])
        c.set(12, y, steel[2] if (y % 5 != 0) else steel[3])  # side housing seam/rivet
        c.set(13, y, steel[0])

    # Side mounting bracket ears on 3/4 right wall (y=8..9 and y=20..21)
    c.set(12, 8, steel[4]); c.set(13, 8, steel[1])
    c.set(12, 21, steel[4]); c.set(13, 21, steel[1])

    # Upper sun-visor hood (y=7) jutting forward over RED lens
    c.set(3, 7, steel[5])
    for x in range(4, 11):
        c.set(x, 7, cw[5] if x < 8 else steel[6])
    c.set(4, 7, steel[5]); c.set(10, 7, steel[4])

    # Upper RED lens (x=4..10, y=8..14)
    paint_red_lens(c, 4, 8, active=(not is_green))
    if not is_green:
        # Subtle warm crimson light bounce on upper visor lip & lower sill
        c.set(6, 7, red[4]); c.set(7, 7, red[5]); c.set(8, 7, red[4])

    # Middle divider & Lower 3/4 sun-visor hood (y=15..16)
    c.hline(3, 11, 15, steel[3])
    for x in range(4, 11):
        c.set(x, 15, steel[5] if x < 8 else steel[4])
    if not is_green:
        c.set(6, 15, red[3]); c.set(7, 15, red[4]); c.set(8, 15, red[3])
    # Lower visor curved top/lip at y=16
    c.set(3, 16, steel[4])
    for x in range(4, 11):
        c.set(x, 16, cw[4] if x < 8 else steel[5])
    c.set(4, 16, steel[4]); c.set(10, 16, steel[3])
    if is_green:
        c.set(6, 16, teal[4]); c.set(7, 16, teal[5]); c.set(8, 16, teal[4])

    # Lower GREEN lens (x=4..10, y=17..23)
    paint_green_lens(c, 4, 17, active=is_green)

    # Lower housing chin bezel (y=24) + ID nameplate + underside shadow (y=25)
    c.hline(3, 11, 24, steel[4])
    c.set(3, 24, steel[5]); c.set(11, 24, steel[3])
    # Tiny metallic spec plate at center of chin bezel
    c.set(6, 24, cw[5]); c.set(7, 24, cw[4]); c.set(8, 24, steel[5])
    if is_green:
        c.set(6, 24, teal[4]); c.set(7, 24, teal[5])
    c.hline(3, 12, 25, steel[0])

    # --- 4. Lower Bracket, Conduit Elbow & Cylindrical Galvanized Pole (y=26..42) ---
    # Cylindrical pole shaft (x=6..9)
    for y in range(26, 43):
        c.set(6, y, steel[2] if y > 27 else steel[1])
        c.set(7, y, cw[3] if (y % 4 != 0) else steel[6])  # sunlit cylinder highlight
        c.set(8, y, steel[4])
        c.set(9, y, steel[0])

    # Neck mounting collar & side electrical conduit elbow (y=26..28)
    c.hline(5, 10, 26, steel[3])
    c.set(5, 26, steel[2]); c.set(6, 26, steel[5]); c.set(9, 26, steel[1]); c.set(10, 26, steel[0])
    c.set(10, 27, steel[3]); c.set(11, 26, steel[2]); c.set(11, 27, steel[0])  # conduit pipe elbow
    c.set(10, 28, steel[1])

    # --- 5. Japanese Yellow Pedestrian Push-Button Box (`押ボタン箱`, y=31..36, x=5..10) ---
    # 3/4 top bevel of push-button box (y=31)
    c.set(5, 31, org[2]); c.set(6, 31, yel[5]); c.set(7, 31, yel[5])
    c.set(8, 31, yel[4]); c.set(9, 31, org[3]); c.set(10, 31, org[0])
    # Box body y=32..36
    for y in range(32, 37):
        c.set(5, y, org[1])
        c.set(9, y, org[2] if y < 35 else org[1])  # 3/4 right side thickness
        c.set(10, y, kuro[0])
    # Instruction plate ("おしボタン") y=32..33
    c.set(6, 32, white[6]); c.set(7, 32, white[6]); c.set(8, 32, cw[4])
    c.set(6, 33, yel[4]);   c.set(7, 33, white[5]); c.set(8, 33, yel[3])
    # Tactile button recess y=34..35
    c.set(6, 34, yel[4]);   c.set(7, 34, red[3]);   c.set(8, 34, yel[3])
    c.set(6, 35, yel[3]);   c.set(7, 35, kuro[1]);  c.set(8, 35, org[3])
    # Lower yellow casing rim y=36
    c.set(6, 36, org[3]);   c.set(7, 36, org[3]);   c.set(8, 36, org[2])
    # Cast shadow of button box onto pole y=37
    c.set(6, 37, steel[1]); c.set(7, 37, steel[2]); c.set(8, 37, steel[1]); c.set(9, 37, kuro[0])

    # --- 6. Bolted Octagonal Galvanized Base Flange & Ground Shadow (y=42..46) ---
    # Base weld collar y=42 (x=5..10)
    c.set(5, 42, steel[2]); c.set(6, 42, steel[6]); c.set(7, 42, cw[4])
    c.set(8, 42, steel[4]); c.set(9, 42, steel[2]); c.set(10, 42, steel[0])
    # 3/4 Top surface of anchor plate y=43 (x=4..11) with 4 corner anchor bolts
    c.set(4, 43, steel[2]); c.set(5, 43, cw[5])  # front-left bolt glint
    c.set(6, 43, steel[5]); c.set(7, 43, steel[6]); c.set(8, 43, steel[4]); c.set(9, 43, steel[3])
    c.set(10, 43, steel[5])  # front-right bolt glint
    c.set(11, 43, steel[1])
    # Vertical front plate thickness y=44 (x=4..11)
    c.set(4, 44, steel[0]); c.set(5, 44, steel[3]); c.set(6, 44, steel[4]); c.set(7, 44, steel[3])
    c.set(8, 44, steel[2]); c.set(9, 44, steel[1]); c.set(10, 44, steel[1]); c.set(11, 44, steel[0])
    # Ground contact bottom rim y=45 (x=5..10)
    c.hline(5, 10, 45, steel[0])

    paint_ground_shadow(c)
    suffix = "g-a" if is_green else "r-a"
    return c.save(f"mc-ogv2-prop-ped-signal-{suffix}.png")


# =============================================================================
# Style B: Historic District Warm Dark-Bronze Tokyo Street Pole (Ginza/Nihonbashi)
# =============================================================================
def build_style_b(is_green: bool) -> Path:
    c = Canvas(16, 48)
    dw, wood, cedar, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    straw, yel, cream = R["straw"], R["yellow"], R["cream"]
    red, teal = R["red"], R["teal"]

    # --- 1. Ornamental Cast-Bronze Finial & Stepped Crown (y=1..3, x=5..10) ---
    c.set(7, 1, yel[4]); c.set(8, 1, cha[4])  # antique brass finial tip
    c.set(6, 2, cha[3]); c.set(7, 2, cedar[5]); c.set(8, 2, cha[4]); c.set(9, 2, dw[1])
    c.set(5, 3, wood[2]); c.set(6, 3, cha[5]); c.set(7, 3, straw[4])
    c.set(8, 3, cha[4]); c.set(9, 3, wood[2]); c.set(10, 3, dw[0])

    # --- 2. 3/4 Heritage Molded Cornice Roof Deck (y=4..6, x=2..13) ---
    c.hline(2, 12, 4, wood[2])
    c.hline(3, 10, 4, cha[4])
    c.set(2, 4, wood[1]); c.set(12, 4, dw[1]); c.set(13, 4, dw[0])
    # Sunlit warm cast-bronze roof deck y=5
    c.set(2, 5, wood[2])
    for x in range(3, 8):
        c.set(x, 5, cedar[5] if x < 6 else cha[5])
    for x in range(8, 12):
        c.set(x, 5, cha[4] if x < 10 else wood[4])
    c.set(12, 5, wood[2]); c.set(13, 5, dw[0])
    # Molded brass-bronze front cornice lip y=6 (flared 1px decorative eave feel)
    c.set(2, 6, cha[3])
    for x in range(3, 11):
        c.set(x, 6, straw[4] if x in (3, 10) else (cha[6] if x < 8 else cha[5]))
    c.set(11, 6, cha[3]); c.set(12, 6, wood[2]); c.set(13, 6, dw[0])

    # --- 3. Bronze Signal Housing, Brass Corner Rivets & Visors (y=7..25) ---
    for y in range(7, 25):
        c.set(2, y, dw[1] if y < 18 else dw[0])
        c.set(3, y, cha[5] if y < 15 else cha[4])
        c.set(11, y, wood[4] if y < 16 else wood[3])
        c.set(12, y, wood[2] if (y % 4 != 0) else dw[2])  # 3/4 bronze side wall
        c.set(13, y, dw[0])

    # Subtle antique brass corner rivets on front frame
    c.set(3, 8, straw[4]); c.set(11, 8, straw[3])
    c.set(3, 23, straw[3]); c.set(11, 23, straw[2])
    # Ornamental scroll bracket lugs on 3/4 right side wall
    c.set(12, 8, cha[4]); c.set(13, 8, wood[1])
    c.set(12, 22, cha[3]); c.set(13, 22, wood[1])

    # Upper bronze sun-visor hood (y=7)
    c.set(3, 7, cha[4])
    for x in range(4, 11):
        c.set(x, 7, cedar[5] if x < 8 else cha[5])
    c.set(4, 7, cha[4]); c.set(10, 7, wood[4])

    # Upper RED lens (x=4..10, y=8..14)
    paint_red_lens(c, 4, 8, active=(not is_green))
    if not is_green:
        c.set(6, 7, red[4]); c.set(7, 7, red[5]); c.set(8, 7, red[4])

    # Middle bronze molding & Lower 3/4 sun-visor hood (y=15..16)
    c.hline(3, 11, 15, wood[3])
    for x in range(4, 11):
        c.set(x, 15, cha[4] if x < 8 else wood[4])
    if not is_green:
        c.set(6, 15, red[3]); c.set(7, 15, red[4]); c.set(8, 15, red[3])
    c.set(3, 16, cha[4])
    for x in range(4, 11):
        c.set(x, 16, cedar[5] if x < 8 else cha[4])
    c.set(4, 16, cha[4]); c.set(10, 16, wood[3])
    if is_green:
        c.set(6, 16, teal[4]); c.set(7, 16, teal[5]); c.set(8, 16, teal[4])

    # Lower GREEN lens (x=4..10, y=17..23)
    paint_green_lens(c, 4, 17, active=is_green)

    # Lower bronze frame sill + brass heritage plaque (y=24) + underside shadow (y=25)
    c.hline(3, 11, 24, wood[4])
    c.set(3, 24, cha[4]); c.set(11, 24, wood[2])
    c.set(6, 24, straw[4]); c.set(7, 24, yel[4]); c.set(8, 24, straw[3])  # brass plaque
    if is_green:
        c.set(6, 24, teal[4]); c.set(7, 24, teal[5])
    c.hline(3, 12, 25, dw[0])

    # --- 4. Warm Dark-Bronze Pole + Subtle Decorative Collar Rings (y=26..40) ---
    for y in range(26, 41):
        c.set(6, y, wood[1])
        c.set(7, y, cha[5] if (y % 5 != 0) else cedar[5])  # warm bronze cylinder highlight
        c.set(8, y, wood[3])
        c.set(9, y, dw[0])

    # Upper decorative cast-bronze collar (`飾りリング`, y=26..28, x=5..10)
    c.set(5, 26, wood[1]); c.set(6, 26, cha[4]); c.set(7, 26, cha[5])
    c.set(8, 26, wood[3]); c.set(9, 26, dw[2]);  c.set(10, 26, dw[0])
    # Protruding brass-rimmed torus ring at y=27
    c.set(5, 27, cha[3]);  c.set(6, 27, straw[4]); c.set(7, 27, yel[4])
    c.set(8, 27, cha[4]);  c.set(9, 27, wood[2]);  c.set(10, 27, dw[0])
    c.hline(6, 9, 28, dw[1])
    c.set(7, 28, wood[3])

    # --- 5. Heritage Bronze-Framed Cream Push-Button Plaque (y=31..36, x=5..10) ---
    # 3/4 top bronze hood of button box (y=31)
    c.set(5, 31, wood[2]); c.set(6, 31, cha[5]); c.set(7, 31, straw[4])
    c.set(8, 31, cha[4]);  c.set(9, 31, wood[2]); c.set(10, 31, dw[0])
    for y in range(32, 37):
        c.set(5, y, wood[1])
        c.set(9, y, dw[2])  # 3/4 right bronze side
        c.set(10, y, dw[0])
    # Warm ivory/cream heritage instruction face + brass button bezel
    c.set(6, 32, cream[6]); c.set(7, 32, cream[5]); c.set(8, 32, cream[4])
    c.set(6, 33, cha[4]);   c.set(7, 33, cream[5]); c.set(8, 33, wood[3])
    c.set(6, 34, straw[3]); c.set(7, 34, red[3]);   c.set(8, 34, wood[3])
    c.set(6, 35, wood[3]);  c.set(7, 35, dw[1]);    c.set(8, 35, wood[2])
    c.set(6, 36, cha[3]);   c.set(7, 36, wood[3]);  c.set(8, 36, wood[2])
    c.set(6, 37, dw[1]);    c.set(7, 37, wood[2]);  c.set(8, 37, dw[1]); c.set(9, 37, dw[0])

    # --- 6. Decorative Fluted Cast-Bronze Bell Base (y=39..45, x=4..11) ---
    # Lower decorative collar torus ring y=39 (x=5..10)
    c.set(5, 39, wood[2]); c.set(6, 39, straw[4]); c.set(7, 39, cha[6])
    c.set(8, 39, cha[4]);  c.set(9, 39, wood[2]);  c.set(10, 39, dw[0])
    # Fluted bronze bell neck y=40..42 (x=5..10)
    c.set(5, 40, dw[2]);   c.set(6, 40, cha[4]);   c.set(7, 40, wood[4])
    c.set(8, 40, wood[2]); c.set(9, 40, dw[2]);    c.set(10, 40, dw[0])
    for y in (41, 42):
        c.set(5, y, wood[2]); c.set(6, y, cha[5] if y == 41 else cha[4])
        c.set(7, y, dw[2])    # vertical flute groove
        c.set(8, y, cha[4] if y == 41 else wood[3])
        c.set(9, y, dw[2]);   c.set(10, y, dw[0])
    # Stepped wide octagonal bronze plinth y=43..44 (x=4..11)
    c.set(4, 43, wood[2]); c.set(5, 43, straw[3]); c.set(6, 43, cha[5]); c.set(7, 43, cedar[5])
    c.set(8, 43, cha[4]);  c.set(9, 43, wood[3]);  c.set(10, 43, straw[2]); c.set(11, 43, dw[1])
    c.set(4, 44, dw[0]);   c.set(5, 44, wood[2]);  c.set(6, 44, wood[3]); c.set(7, 44, wood[2])
    c.set(8, 44, dw[2]);   c.set(9, 44, dw[1]);    c.set(10, 44, dw[1]);  c.set(11, 44, dw[0])
    c.hline(5, 10, 45, dw[0])

    paint_ground_shadow(c)
    suffix = "g-b" if is_green else "r-b"
    return c.save(f"mc-ogv2-prop-ped-signal-{suffix}.png")


# =============================================================================
# Style C: Modern Tokyo Sleek Dark-Charcoal / Slate Flat-LED Housing Signal
# =============================================================================
def build_style_c(is_green: bool) -> Path:
    c = Canvas(16, 48)
    kuro, ibushi, asp = R["kuro"], R["ibushi"], R["asphalt"]
    tile, glass, cw = R["tile"], R["glass"], R["coolwhite"]
    red, teal = R["red"], R["teal"]

    # --- 1. Flush Modern Architectural Mast Cap (y=2..3, x=6..9) ---
    c.set(6, 2, tile[3]); c.set(7, 2, tile[5]); c.set(8, 2, ibushi[4]); c.set(9, 2, kuro[1])
    c.set(5, 3, kuro[2]); c.set(6, 3, ibushi[4]); c.set(7, 3, kuro[4])
    c.set(8, 3, kuro[2]); c.set(9, 3, kuro[1]); c.set(10, 3, kuro[0])

    # --- 2. Sleek Low-Profile 3/4 Anodized Slate Top Deck (y=4..6, x=2..12) ---
    # Notice Style C's crisp angular flat-housing silhouette (`x=2..12`, ultra-clean 薄型 spine!)
    c.hline(2, 12, 4, kuro[2])
    c.hline(3, 10, 4, tile[3])
    c.set(12, 4, kuro[0])
    # Cool slate-charcoal 3/4 top surface y=5
    c.set(2, 5, kuro[2])
    for x in range(3, 8):
        c.set(x, 5, tile[5] if x < 6 else ibushi[5])
    for x in range(8, 11):
        c.set(x, 5, kuro[5] if x < 10 else kuro[4])
    c.set(11, 5, kuro[3]); c.set(12, 5, kuro[0])
    # Razor-crisp chamfered front-top slate highlight y=6
    c.set(2, 6, tile[3])
    for x in range(3, 11):
        c.set(x, 6, tile[6] if x < 7 else ibushi[5])
    c.set(11, 6, kuro[4]); c.set(12, 6, kuro[0])

    # --- 3. Modern Matte Dark-Charcoal Flat LED Housing (y=7..25, x=2..12) ---
    for y in range(7, 25):
        c.set(2, y, kuro[1] if y < 17 else kuro[0])
        c.set(3, y, kuro[4] if y < 15 else kuro[3])
        c.set(11, y, kuro[2] if y < 16 else kuro[1])
        # Slim flat-panel 3/4 right edge (`x=12`) + rear mounting fins (`x=13` at brackets)
        c.set(12, y, kuro[0] if (y % 6 != 0) else kuro[1])

    # Sleek modern rear-mast clamp fins at y=8..9 and y=20..21
    c.set(12, 8, tile[3]); c.set(13, 8, kuro[0])
    c.set(12, 9, kuro[2]); c.set(13, 9, kuro[0])
    c.set(12, 20, tile[2]); c.set(13, 20, kuro[0])
    c.set(12, 21, kuro[2]); c.set(13, 21, kuro[0])

    # Razor-slim modern flat visor eyebrow over RED lens (y=7)
    c.set(3, 7, tile[3])
    for x in range(4, 11):
        c.set(x, 7, tile[5] if x < 8 else kuro[5])

    # Upper RED lens (x=4..10, y=8..14)
    paint_red_lens(c, 4, 8, active=(not is_green))
    if not is_green:
        c.set(6, 7, red[4]); c.set(7, 7, red[5]); c.set(8, 7, red[4])

    # Crisp flat architectural divider & lower visor eyebrow (y=15..16)
    c.hline(3, 11, 15, asp[1])
    for x in range(4, 11):
        c.set(x, 15, kuro[3] if x < 8 else kuro[2])
    if not is_green:
        c.set(6, 15, red[3]); c.set(7, 15, red[4]); c.set(8, 15, red[3])
    c.set(3, 16, tile[3])
    for x in range(4, 11):
        c.set(x, 16, tile[5] if x < 8 else kuro[4])
    if is_green:
        c.set(6, 16, teal[4]); c.set(7, 16, teal[5]); c.set(8, 16, teal[4])

    # Lower GREEN lens (x=4..10, y=17..23)
    paint_green_lens(c, 4, 17, active=is_green)

    # Modern flat bottom bezel + laser-etched silver badge (y=24) + bottom edge (y=25)
    c.hline(3, 11, 24, kuro[3])
    c.set(3, 24, tile[3]); c.set(11, 24, kuro[1])
    c.set(6, 24, cw[4]); c.set(7, 24, tile[5]); c.set(8, 24, kuro[4])
    if is_green:
        c.set(6, 24, teal[4]); c.set(7, 24, teal[5])
    c.hline(2, 12, 25, kuro[0])

    # --- 4. Chamfered Dark-Slate Modern Pole Shaft (y=26..42, x=6..9) ---
    for y in range(26, 43):
        is_seam = y in (28, 39)
        c.set(6, y, kuro[1] if is_seam else tile[2])
        c.set(7, y, kuro[3] if is_seam else ibushi[4])  # crisp flat chamfer sheen
        c.set(8, y, kuro[1] if is_seam else kuro[2])
        c.set(9, y, kuro[0])

    # Sleek neck gusset under flat housing (y=26..27)
    c.set(5, 26, kuro[2]); c.set(6, 26, tile[3]); c.set(7, 26, ibushi[4])
    c.set(8, 26, kuro[2]); c.set(9, 26, kuro[1]); c.set(10, 26, kuro[0])

    # --- 5. Modern Touch/Acoustic Pedestrian Sensor Unit (y=31..36, x=5..10) ---
    # 3/4 slate-blue anodized top cap (y=31)
    c.set(5, 31, tile[2]); c.set(6, 31, tile[5]); c.set(7, 31, cw[4])
    c.set(8, 31, tile[4]); c.set(9, 31, kuro[2]); c.set(10, 31, kuro[0])
    for y in range(32, 37):
        c.set(5, y, kuro[1])
        c.set(9, y, asp[1])   # 3/4 shaded slate side
        c.set(10, y, kuro[0])
    # Cool-white & slate touch panel with glowing cyan locator ring
    c.set(6, 32, cw[5]);   c.set(7, 32, cw[4]);    c.set(8, 32, tile[4])
    c.set(6, 33, tile[3]); c.set(7, 33, glass[6]); c.set(8, 33, tile[3])  # cyan LED sensor
    c.set(6, 34, tile[2]); c.set(7, 34, glass[4]); c.set(8, 34, kuro[3])
    c.set(6, 35, kuro[3]); c.set(7, 35, cw[3]);    c.set(8, 35, kuro[2])  # acoustic speaker grill
    c.set(6, 36, kuro[2]); c.set(7, 36, kuro[2]);  c.set(8, 36, kuro[1])
    c.set(6, 37, kuro[0]); c.set(7, 37, kuro[1]);  c.set(8, 37, kuro[0]); c.set(9, 37, kuro[0])

    # --- 6. Flush Architectural Dark-Slate Base Plate & Stainless Bolts (y=42..45) ---
    c.set(5, 42, kuro[2]); c.set(6, 42, tile[4]); c.set(7, 42, ibushi[5])
    c.set(8, 42, kuro[3]); c.set(9, 42, kuro[1]); c.set(10, 42, kuro[0])
    # Wide rectangular/beveled base plate top y=43 (x=4..11)
    c.set(4, 43, kuro[2]); c.set(5, 43, cw[4])  # stainless bolt
    c.set(6, 43, tile[4]); c.set(7, 43, ibushi[4]); c.set(8, 43, kuro[3]); c.set(9, 43, kuro[2])
    c.set(10, 43, cw[3])  # stainless bolt
    c.set(11, 43, kuro[0])
    # Flush dark-charcoal skirt y=44 (x=4..11)
    c.set(4, 44, kuro[0]); c.set(5, 44, kuro[2]); c.set(6, 44, kuro[3]); c.set(7, 44, kuro[2])
    c.set(8, 44, asp[1]);  c.set(9, 44, kuro[1]); c.set(10, 44, kuro[1]); c.set(11, 44, kuro[0])
    c.hline(4, 11, 45, kuro[0])

    paint_ground_shadow(c)
    suffix = "g-c" if is_green else "r-c"
    return c.save(f"mc-ogv2-prop-ped-signal-{suffix}.png")


def main() -> None:
    outputs = [
        build_style_a(is_green=True),
        build_style_b(is_green=True),
        build_style_c(is_green=True),
        build_style_a(is_green=False),
        build_style_b(is_green=False),
        build_style_c(is_green=False),
    ]
    for p in outputs:
        print(f"Generated: {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
