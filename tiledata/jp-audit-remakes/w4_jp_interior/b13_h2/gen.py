#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 13 (b13_h2).

Generates 6 Gold-standard 3/4 top-down RPG objects for `jp-city` interiors
(old Showa home `jp-in-h2` & abandoned hospital `jp-in-hp`):
  1. jp-ogv2-in-h2-shoji-door.png   (16x16, 1x1) - Half-open shoji lattice door & 2-groove wooden threshold
  2. jp-ogv2-in-h2-laundry-pole.png (32x16, 2x1) - Dual-base bamboo laundry pole with fluttering towel & shirt
  3. jp-ogv2-in-h2-old-sink.png     (32x16, 2x1) - Retro Showa tiled stainless sink & 1-burner gas range
  4. jp-ogv2-in-hp-chair-fallen.png (16x16, 1x1) - Backward-toppled waiting chair (faded blue vinyl + 4 raised legs)
  5. jp-ogv2-in-hp-glass.png        (16x16, 1x1) - Angular pale-blue broken glass shards with specular glints
  6. jp-ogv2-in-hp-item-medkit.png  (16x16, 1x1) - Dusty white 3/4 first-aid box with green band & twin latches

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
# 1. jp-ogv2-in-h2-shoji-door.png (16x16, 1x1)
#    장지문 문턱 — 장지문 열린 틈의 나무 문턱(가모이/시키이). 홈 두 줄 + 반쯤 열린 격자 창호지 문.
# =============================================================================
def gen_shoji_door() -> Path:
    c = Canvas(16, 16)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    cream, white = R["cream"], R["white"]
    kuro = R["kuro"]

    # Ground contact shadow along bottom sill edge (y=15)
    for x in range(1, 16):
        c.shadow(x, 15, inner=(2 <= x <= 14))

    # --- Side Wooden Partition Jambs (hashira: left x=0..1, right x=14..15, y=1..14) ---
    # Back/top outline of jambs & lintel (y=0)
    c.hline(0, 15, 0, wood[1])
    c.set(0, 0, wood[2])
    c.set(15, 0, wood[0])

    # Left jamb post (x=0..1, y=1..14)
    c.set(0, 1, cedar[6]); c.set(1, 1, cedar[5])
    c.set(0, 2, cedar[5]); c.set(1, 2, cedar[4])
    for y in range(3, 15):
        c.set(0, y, wood[2] if y < 12 else wood[1])
        c.set(1, y, cedar[4] if y < 10 else cedar[3])
    c.set(0, 14, wood[0]); c.set(1, 14, wood[1])

    # Right jamb post (x=14..15, y=1..14)
    c.set(14, 1, cedar[5]); c.set(15, 1, cedar[3])
    c.set(14, 2, cedar[4]); c.set(15, 2, wood[3])
    for y in range(3, 15):
        c.set(14, y, cedar[3] if y < 9 else wood[3])
        c.set(15, y, wood[0])
    c.set(14, 14, wood[1])

    # --- Overhead 3/4 Wooden Lintel (kamoi / 가모이, x=2..13, y=1..3) ---
    for x in range(2, 14):
        c.set(x, 1, cedar[6] if x < 9 else cedar[5])
        c.set(x, 2, cedar[5] if x < 10 else cedar[4])
        c.set(x, 3, wood[2] if x < 10 else wood[1])  # shaded underside edge of kamoi

    # --- Exposed 3/4 Two-Groove Wooden Threshold Sill (shikii / 홈 두 줄, x=2..13, y=10..14) ---
    for x in range(2, 14):
        lit = x < 11
        c.set(x, 10, cedar[5] if lit else cedar[4])  # rear sill ridge
        c.set(x, 11, dw[0] if x > 9 else dw[1])      # Groove 1 (홈 1: rear sliding track)
        c.set(x, 12, cedar[6] if lit else cedar[4])  # crisp center wooden divider ridge
        c.set(x, 13, dw[1] if lit else dw[0])        # Groove 2 (홈 2: front sliding track)
        c.set(x, 14, wood[3] if x < 9 else wood[1])  # front vertical riser step of sill

    # Subtle open-floor interior depth behind the open doorway gap (x=10..13, y=4..9)
    # Left transparent so actual room floor tile shows cleanly through the open gap!

    # --- Half-Open Crisp Kumiko Shoji Sliding Door (x=2..9, y=3..11, seated in Groove 1) ---
    # Door outer cedar frame (left stile x=2, right stile x=8, 3/4 shaded right thickness x=9)
    c.hline(2, 8, 3, cedar[4])
    c.set(9, 3, wood[1])
    for y in range(4, 12):
        c.set(2, y, cedar[5] if y < 9 else cedar[4])  # lit left stile
        c.set(8, y, cedar[4] if y < 9 else cedar[3])  # right stile
        c.set(9, y, wood[1] if y < 10 else wood[0])   # 3/4 door-edge thickness

    # Cast diagonal shadow of the half-open shoji panel onto the open two-groove sill (x=10)
    c.set(10, 10, wood[3])
    c.set(10, 11, dw[0])
    c.set(10, 12, cedar[3])

    # Translucent sunlit warm washi paper panes (x=3..7, y=4..8)
    for y in range(4, 9):
        for x in range(3, 8):
            if (x + y) <= 9:
                col = white[6]
            elif (x + y) <= 12:
                col = cream[6]
            else:
                col = cream[5]
            c.set(x, y, col)

    # Fine 1px cedar kumiko lattice muntins (vertical x=5, horizontal y=6)
    c.vline(5, 4, 8, cedar[4])
    c.hline(3, 7, 6, cedar[4])
    c.set(5, 6, cedar[5])  # crisp half-lap kumiko joint highlight

    # Recessed dark metal finger pull (hikite) on right pane (x=7, y=7..8)
    c.set(7, 7, kuro[2])
    c.set(7, 8, kuro[1])

    # Lower cedar wooden kickplate (koshita, x=3..7, y=9..11) seated inside Groove 1 (y=11)
    c.hline(3, 7, 9, cedar[5])
    for x in range(3, 8):
        c.set(x, 10, cedar[3] if x % 2 == 0 else wood[4])
        c.set(x, 11, wood[2])

    return c.save("jp-ogv2-in-h2-shoji-door.png")


# =============================================================================
# 2. jp-ogv2-in-h2-laundry-pole.png (32x16, 2x1)
#    빨래 장대 — 두 받침 위에 장대. 바람에 흔들리는 수건·셔츠 빨래가 걸렸다.
# =============================================================================
def gen_laundry_pole() -> Path:
    c = Canvas(32, 16)
    conc, steel, kuro = R["concrete"], R["steel"], R["kuro"]
    straw, moss, wood = R["straw"], R["moss"], R["wood"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    blue, navy = R["blue"], R["navy"]
    pink, red, yel = R["pink"], R["red"], R["yellow"]

    # --- Ground contact shadows under concrete blocks + cast shadow of fluttering clothes ---
    for x in range(2, 8):
        c.shadow(x, 14, inner=(x <= 6))
        c.shadow(x, 15, inner=(3 <= x <= 6))
    for x in range(26, 32):
        c.shadow(x, 14, inner=(x <= 30))
        c.shadow(x, 15, inner=(27 <= x <= 30))
    # Soft broken ground shadow beneath hanging towel, shirt & hand-cloth (y=15)
    for x in (8, 9, 10, 14, 15, 16, 17, 18, 19, 23, 24, 25):
        c.shadow(x, 15, inner=False)

    # --- Twin 3/4 Cast-Concrete Weight Bases (monohoshi-dai: left x=1..6, right x=25..30) ---
    for bx in (1, 25):
        # 3/4 Trapezoidal concrete top plane (y=11..12)
        c.hline(bx + 1, bx + 4, 11, conc[6])
        c.set(bx, 11, conc[3]); c.set(bx + 5, 11, conc[2])
        c.hline(bx, bx + 5, 12, conc[5])
        c.set(bx, 12, conc[4]); c.set(bx + 5, 12, conc[2])
        # Shaded front vertical concrete face (y=13..14)
        for dx in range(6):
            c.set(bx + dx, 13, conc[3] if dx < 3 else conc[2])
            c.set(bx + dx, 14, conc[1] if dx < 4 else conc[0])
        # Subtle outdoor moss speck at weathered concrete base corner
        c.set(bx + 1, 13, moss[2])

    # --- Twin Galvanized Steel Uprights & 3/4 Y-Cradle Arms (left x=3..4, right x=27..28) ---
    for ux in (3, 27):
        for y in range(2, 12):
            c.set(ux, y, steel[5] if y < 9 else steel[4])
            c.set(ux + 1, y, steel[2] if ux == 3 else steel[1])
        # 3/4 Angled top cross-arm holding rear (y=2) & front (y=4) poles
        c.set(ux - 1, 1, steel[4]); c.set(ux, 1, steel[5]); c.set(ux + 1, 1, steel[2])
        c.set(ux + 1, 3, steel[4]); c.set(ux + 2, 3, steel[1])

    # --- Rear Bamboo/Clad Pole (y=2, x=1..30) for 3/4 rack depth ---
    for x in range(1, 31):
        if x in (1, 30):
            c.set(x, 2, wood[2])
        elif x % 6 == 0:
            c.set(x, 2, straw[2])  # bamboo node ring
        else:
            c.set(x, 2, straw[4] if x < 20 else straw[3])

    # --- Main Front Seasoned Bamboo Laundry Pole (monohoshi-zao: y=3..4, x=0..30) ---
    c.set(0, 3, wood[3]); c.set(0, 4, wood[1])
    c.set(30, 3, wood[2]); c.set(30, 4, wood[0])
    for x in range(1, 30):
        is_node = (x % 6 == 3)
        c.set(x, 3, straw[3] if is_node else (straw[5] if x < 18 else straw[4]))
        c.set(x, 4, moss[2] if is_node else (straw[2] if x < 22 else straw[1]))

    # Re-stamp front upright post caps gripping the front pole cleanly
    for ux in (3, 27):
        c.set(ux, 3, steel[6]); c.set(ux + 1, 3, steel[3])
        c.set(ux, 4, steel[3]); c.set(ux + 1, 4, steel[1])

    # --- Hung Item 1: Crisp White Cotton Bath Towel (x=6..11, y=2..12), fluttering right ---
    # Back towel flap peeking behind front sheet (x=10..11, y=5..10)
    for y in range(5, 11):
        c.set(10 + (1 if y >= 8 else 0), y, cw[1])
    # Draped top fold over front pole (x=6..9, y=3..4) + red clothespin
    c.hline(6, 9, 3, white[6])
    c.set(9, 3, cw[4])
    c.hline(6, 9, 4, cw[4])
    c.set(7, 2, red[4]); c.set(7, 3, red[3])  # red plastic clothespin!

    # Fluttering front towel body (sways 1px right toward bottom y=8..12)
    for y in range(5, 13):
        sx = 6 if y < 8 else 7
        if y == 12:
            # Soft rippled bottom hem + outline
            c.set(sx, y, cw[1])
            c.set(sx + 1, y, white[5])
            c.set(sx + 2, y, cw[3])
            c.set(sx + 3, y, cw[0])
            continue
        for dx in range(4):
            x = sx + dx
            if y == 10:
                # Classic Japanese blue woven tenugui stripe near hem
                col = blue[4] if dx < 2 else (blue[3] if dx == 2 else blue[2])
            elif dx == 0:
                col = white[6] if y < 11 else white[5]
            elif dx == 1:
                col = white[5] if y % 2 == 1 else cw[4]
            elif dx == 2:
                col = cw[4] if y < 9 else cw[3]
            else:
                col = cw[2] if y < 9 else cw[1]
            c.set(x, y, col)

    # --- Hung Item 2: Sky-Blue Collared Shirt on Wire Hanger (x=12..21, y=2..13) ---
    # Wire hanger hook over rear/front pole (x=16, y=1..3) & shoulder wires
    c.set(16, 1, steel[5])
    c.set(16, 2, steel[6])
    c.set(15, 3, steel[4]); c.set(16, 3, steel[5]); c.set(17, 3, steel[3])

    # Crisp pale-white shirt collar & dark neck opening (x=14..18, y=4..5)
    c.set(14, 4, cw[4]); c.set(15, 4, white[6]); c.set(16, 4, navy[1]); c.set(17, 4, white[5]); c.set(18, 4, cw[3])
    c.set(15, 5, white[6]); c.set(16, 5, cw[4]); c.set(17, 5, white[5])

    # Short sleeves: sunlit left sleeve (x=12..13, y=5..8) & shaded fluttering right sleeve (x=19..21, y=5..8)
    c.set(13, 5, blue[5]); c.set(12, 6, blue[5]); c.set(13, 6, blue[4])
    c.set(12, 7, blue[4]); c.set(13, 7, blue[3]); c.set(12, 8, navy[2]); c.set(13, 8, navy[1])

    c.set(19, 5, blue[4]); c.set(19, 6, blue[3]); c.set(20, 6, blue[4])
    c.set(19, 7, blue[2]); c.set(20, 7, blue[3]); c.set(21, 7, navy[1])
    c.set(20, 8, navy[2]); c.set(21, 8, navy[0])

    # Shirt torso with diagonal wind-billow folds (shifts 1px right at y=10..13)
    for y in range(6, 13):
        tx = 14 if y < 10 else 15
        for dx in range(5):
            x = tx + dx
            if dx == 0:
                col = blue[5] if y < 11 else blue[4]
            elif dx == 4:
                col = navy[1] if y >= 9 else blue[1]
            elif dx == 2 and y in (7, 9, 11):
                col = cw[5]  # neat front button placket dots!
            else:
                # Diagonal sunlit fold ridge vs soft fabric valley
                wave = (dx + y) % 3
                if wave == 0:
                    col = blue[5] if dx <= 2 else blue[4]
                elif wave == 1:
                    col = blue[4] if dx <= 2 else blue[3]
                else:
                    col = blue[3] if dx == 1 else blue[2]
            # Keep collar pixels intact at y=5
            c.set(x, y, col)

    # Billowing bottom shirt hem (y=12..13)
    c.set(15, 12, navy[2]); c.set(16, 12, blue[4]); c.set(17, 12, blue[3]); c.set(18, 12, blue[2]); c.set(19, 12, navy[1])
    c.set(16, 13, navy[1]); c.set(17, 13, navy[1]); c.set(18, 13, navy[0]); c.set(19, 13, navy[0])

    # --- Hung Item 3: Coral-Pink Striped Hand Towel (x=22..26, y=1..11) ---
    # Yellow clothespin on rear/front pole (x=23, y=1..2)
    c.set(23, 1, yel[5]); c.set(23, 2, yel[4])
    for y in range(3, 12):
        px0 = 22 if y < 8 else 23
        if y == 11:
            c.set(px0, y, pink[1]); c.set(px0 + 1, y, pink[3]); c.set(px0 + 2, y, pink[0])
            continue
        for dx in range(3):
            x = px0 + dx
            if y == 9:
                col = cream[6] if dx == 0 else (cream[5] if dx == 1 else cream[3])
            elif dx == 0:
                col = pink[5] if y < 8 else pink[4]
            elif dx == 1:
                col = pink[4] if y % 2 == 0 else pink[3]
            else:
                col = pink[2] if y < 7 else pink[1]
            c.set(x, y, col)

    return c.save("jp-ogv2-in-h2-laundry-pole.png")


# =============================================================================
# 3. jp-ogv2-in-h2-old-sink.png (32x16, 2x1)
#    낡은 싱크와 1구 레인지 — 스테인리스 작은 싱크, 타일 턱, 1구 가스 레인지가 붙은 낡은 주방대.
# =============================================================================
def gen_old_sink() -> Path:
    c = Canvas(32, 16)
    steel, kuro = R["steel"], R["kuro"]
    tile, teal, glass = R["tile"], R["teal"], R["glass"]
    cream, kinari, cw = R["cream"], R["kinari"], R["coolwhite"]
    wood, cha, stone = R["wood"], R["cha"], R["stone"]
    red, org, yel, grn, blue = R["red"], R["orange"], R["yellow"], R["green"], R["blue"]

    # --- Ground contact shadow (bottom y=15 & right side x=30) ---
    for x in range(2, 31):
        c.shadow(x, 15, inner=(3 <= x <= 29))
    for y in range(4, 15):
        c.shadow(30, y, inner=(y >= 8))

    # --- Retro Showa Glazed Ceramic Tile Backsplash Curb (x=1..29, y=1..2) ---
    c.hline(1, 29, 0, tile[1])  # material-tinted dark ceramic top outline
    for x in range(1, 30):
        if x in (1, 29):
            c.set(x, 1, tile[2] if x == 1 else tile[1])
            c.set(x, 2, tile[3] if x == 1 else tile[1])
        elif x % 3 == 0:
            # Subtle aged mortar grout joint
            c.set(x, 1, tile[3])
            c.set(x, 2, tile[2])
        else:
            # Glazed retro blue-celadon Showa tiles with top-left sheen
            c.set(x, 1, tile[6] if x < 16 else tile[5])
            c.set(x, 2, teal[4] if (x // 3) % 2 == 0 else tile[4])

    # --- Left Section (x=1..17, y=3..8): Brushed Stainless Sink & Ribbed Drainboard ---
    for y in range(3, 9):
        for x in range(1, 18):
            if x == 1:
                c.set(x, y, steel[3] if y < 8 else steel[4])
            elif y == 8:
                # Crisp sunlit front stainless steel bullnose overhang!
                c.set(x, y, steel[6] if x < 12 else steel[5])
            else:
                c.set(x, y, steel[5] if (x + y) < 13 else steel[4])

    # Deep Recessed 3/4 Stainless Sink Basin (x=3..12, y=3..7)
    for x in range(3, 13):
        c.set(x, 3, steel[1])  # dark inner north rim shadow
        c.set(x, 4, steel[2] if x not in (8, 9) else steel[3])  # 3/4 north vertical basin wall
    for y in range(4, 8):
        c.set(3, y, steel[3])   # west basin wall
        c.set(12, y, steel[1])  # shaded east basin wall
    # Brushed basin floor (x=4..11, y=5..7)
    for y in range(5, 8):
        for x in range(4, 12):
            if (x + y) in (10, 11):
                c.set(x, y, steel[5])  # diagonal metallic sheen
            elif x >= 10 or y == 7:
                c.set(x, y, steel[3])
            else:
                c.set(x, y, steel[4])
    # Dark circular drain strainer & glint of water droplet
    c.set(7, 5, kuro[2]); c.set(8, 5, kuro[1]); c.set(8, 6, steel[2])
    c.set(9, 4, glass[6])  # tiny water drip highlight under faucet spout
    c.set(6, 7, teal[3])   # faint aged water patina in basin corner

    # Corrugated drainboard grooves (x=13..17, y=4..6) + yellow/green dish sponge
    for gy in (4, 6):
        c.hline(13, 16, gy, steel[3])
    c.set(14, 4, yel[5]); c.set(15, 4, yel[4])  # sponge top
    c.set(14, 5, grn[3]); c.set(15, 5, grn[2])  # scrubbing base

    # Chrome Wall/Deck Swivel Faucet (x=6..10, y=0..3)
    c.set(6, 2, blue[4])   # cold tap knob
    c.set(10, 2, red[4])   # hot tap knob
    c.set(8, 0, steel[4])
    c.set(8, 1, steel[6]); c.set(9, 1, steel[5])
    c.set(8, 2, steel[4]); c.set(9, 2, steel[6])
    c.set(9, 3, steel[5])  # spout tip over basin

    # --- Right Section (x=18..29, y=3..8): Retro Tiled Stove Well + 1-Burner Gas Range ---
    # Dropped tiled heatproof platform (konro-dai) around the gas stove
    c.vline(18, 3, 8, steel[2])  # step-down divider edge from sink drainboard
    for y in range(3, 9):
        for x in range(19, 30):
            if x == 29:
                c.set(x, y, tile[1])
            elif (x + y) % 2 == 0:
                c.set(x, y, tile[5] if x < 24 else tile[4])
            else:
                c.set(x, y, tile[4] if x < 24 else tile[3])
    # Subtle scorch/grease age near back tile corner
    c.set(28, 3, kinari[2])

    # 1-Burner Tabletop Showa Gas Range (x=20..28, y=3..8)
    # Enameled off-white stove top deck (y=3..6, x=20..28)
    for y in range(3, 7):
        for x in range(20, 29):
            if x == 20:
                c.set(x, y, cw[4])
            elif x == 28 or y == 3:
                c.set(x, y, steel[2])
            else:
                c.set(x, y, cw[5] if x < 24 else cw[4])

    # Recessed dark burner well & 4-prong cast-iron trivet (gotoku, center x=24, y=4..5)
    c.rect(22, 4, 26, 6, kuro[1])
    c.set(24, 5, org[4])   # brass central gas burner cap
    c.set(23, 5, yel[3])
    # 4 crisp radial iron trivet prongs
    c.set(22, 4, steel[4]); c.set(26, 4, steel[3])
    c.set(22, 6, steel[4]); c.set(26, 6, kuro[3])
    c.set(24, 3, kuro[2])

    # Gas stove front control face (x=20..28, y=7..8)
    c.hline(20, 28, 7, cw[3])
    c.hline(20, 28, 8, steel[2])
    c.set(21, 7, kuro[1]); c.set(22, 7, kuro[2])  # flame check slot
    c.set(26, 7, red[4]);  c.set(27, 7, org[4])   # orange-red rotary ignition dial!

    # --- Weathered Lower Showa Cabinet Front & Plinth (x=1..29, y=9..14) ---
    c.hline(1, 29, 9, wood[1])  # crisp overhang shadow under stainless lip & stove deck
    c.vline(1, 9, 14, wood[2])
    c.vline(29, 9, 14, stone[0])

    # Cabinet doors: Left door (x=2..9), Mid door (x=10..17), Right lower drawer/panel (x=18..28)
    for y in range(10, 14):
        for x in range(2, 29):
            if x in (9, 17):
                c.set(x, y, wood[1])  # door vertical seams
                continue
            if y == 13:
                # Aged water-stained / chipped bottom cabinet edge
                c.set(x, y, kinari[1] if (x % 5 == 0) else cream[1])
            elif x < 17:
                c.set(x, y, cream[4] if (y == 10 and x not in (8, 16)) else (cream[3] if x < 11 else cream[2]))
            else:
                c.set(x, y, cream[3] if y == 10 else (cream[2] if x < 24 else cream[1]))

    # Subtle weathered rust/peel fleck near sink cabinet hinge
    c.set(3, 12, wood[3]); c.set(16, 12, kinari[1])

    # Brushed metal cabinet handles
    c.vline(7, 10, 11, steel[6])
    c.vline(11, 10, 11, steel[6])
    c.hline(22, 25, 11, steel[5])  # right under-stove drawer pull

    # Dark recessed toe-kick plinth (y=14, x=1..29)
    c.hline(1, 29, 14, kuro[0])
    for x in (3, 12, 21):
        c.set(x, 14, kuro[1])

    return c.save("jp-ogv2-in-h2-old-sink.png")


# =============================================================================
# 4. jp-ogv2-in-hp-chair-fallen.png (16x16, 1x1)
#    넘어진 대기 의자 — 뒤로 넘어진 한 사람 대기 의자 (바랜 파란 비닐 좌판 + 위로 들린 쇠 다리 넷).
# =============================================================================
def gen_hp_chair_fallen() -> Path:
    c = Canvas(16, 16)
    steel, kuro = R["steel"], R["kuro"]
    tile, blue, navy = R["tile"], R["blue"], R["navy"]
    cream, straw = R["cream"], R["straw"]

    # --- Ground contact shadow under fallen backrest & upright seat base ---
    for x in range(3, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for y in range(7, 14):
        c.shadow(13, y, inner=(y >= 10))
        if y >= 10:
            c.shadow(14, y, inner=False)
    for x in range(5, 13):
        c.shadow(x, 8, inner=True)

    # --- Backrest Lying Flat on Hospital Floor Behind (x=4..11, y=4..8) ---
    # Tubular steel backrest loop resting on floor
    c.hline(4, 11, 4, steel[3])
    c.vline(4, 4, 7, steel[4])
    c.vline(11, 4, 7, steel[2])
    # Shaded faded-blue hospital vinyl backrest pad on floor (x=5..10, y=5..7)
    for y in range(5, 8):
        for x in range(5, 11):
            c.set(x, y, tile[3] if (x + y) < 13 else tile[2])

    # --- 4 Tubular Steel Chair Legs Raised Upward in 3/4 Perspective ---
    # Rear/outer pair rising from upper seat corners (x=3 and x=12, y=1..8)
    c.set(3, 1, kuro[1])   # dark rubber foot cap
    c.vline(3, 2, 7, steel[6])
    c.vline(4, 2, 3, steel[2])

    c.set(12, 1, kuro[1])  # dark rubber foot cap
    c.vline(12, 2, 7, steel[4])
    c.set(12, 2, steel[5])

    # Horizontal steel under-seat cross stretcher bar (y=6, x=4..11)
    c.hline(4, 11, 6, steel[2])

    # Front/inner pair offset in 3/4 perspective (x=6 and x=9, y=2..8)
    c.set(6, 2, kuro[1])   # dark rubber foot cap
    c.vline(6, 3, 7, steel[5])
    c.set(6, 3, steel[6])

    c.set(9, 2, kuro[1])   # dark rubber foot cap
    c.vline(9, 3, 7, steel[4])
    c.set(9, 3, steel[5])

    # --- Upturned Faded-Blue Vinyl Seat Cushion Standing Forward (x=2..12, y=8..13) ---
    # Rounded top-left / top-right cushion corners & 3/4 sunlit cushion thickness bevel (y=8..9)
    c.hline(3, 11, 8, tile[6])
    c.set(3, 8, blue[5]); c.set(4, 8, tile[6]); c.set(11, 8, tile[4])
    c.set(2, 9, tile[2]); c.set(12, 9, tile[1])
    for x in range(3, 12):
        c.set(x, 9, blue[4] if x < 8 else tile[4])

    # Forward-facing faded hospital-blue vinyl seat face (y=10..12, x=2..12)
    for y in range(10, 13):
        for x in range(2, 13):
            if x == 2:
                c.set(x, y, tile[2])
            elif x == 12:
                c.set(x, y, navy[0])
            elif y == 12:
                c.set(x, y, tile[2] if x < 8 else tile[1])
            else:
                c.set(x, y, tile[4] if (x < 6 and y == 10) else (tile[3] if x < 9 else tile[2]))

    # Weathered torn vinyl patch exposing aged yellow foam (x=4..6, y=10..11)
    c.set(4, 10, cream[4]); c.set(5, 10, straw[4])
    c.set(5, 11, cream[3]); c.set(6, 11, straw[3])

    # Tubular steel bottom seat frame resting on floor (y=13, x=2..12)
    c.hline(2, 12, 13, kuro[1])
    for x in range(3, 9):
        c.set(x, 13, steel[2] if x < 6 else kuro[2])

    return c.save("jp-ogv2-in-hp-chair-fallen.png")


# =============================================================================
# 5. jp-ogv2-in-hp-glass.png (16x16, 1x1)
#    유리 조각 — 바닥에 흩어진 날카로운 옅은 푸른 유리 조각과 반짝임 (밟고 지나감).
# =============================================================================
def gen_hp_glass() -> Path:
    c = Canvas(16, 16)
    glass, tile = R["glass"], R["tile"]
    white, cw, ink = R["white"], R["coolwhite"], R["ink"]

    # Shard 1: Upper-left angular dagger shard (x=2..6, y=3..6)
    s1 = [
        (3, 3, cw[5]),    (4, 3, glass[6]),
        (2, 4, glass[6]), (3, 4, white[6]), (4, 4, glass[5]), (5, 4, glass[4]), (6, 4, glass[2]),
                          (3, 5, glass[5]), (4, 5, glass[4]), (5, 5, tile[1]),
                                            (4, 6, glass[2]),
    ]

    # Shard 2: Upper-right / center-right large jagged triangular shard (x=8..13, y=4..8)
    s2 = [
                          (9, 4, glass[6]),
        (8, 5, cw[5]),    (9, 5, white[6]), (10, 5, glass[5]), (11, 5, glass[4]),
        (8, 6, glass[5]), (9, 6, glass[5]), (10, 6, glass[4]), (11, 6, tile[4]), (12, 6, glass[2]),
                          (9, 7, glass[4]), (10, 7, tile[4]),  (11, 7, glass[2]), (12, 7, ink[1]),
                                            (10, 8, glass[2]), (11, 8, ink[1]),
    ]

    # Shard 3: Lower-left sharp acute splinter (x=3..6, y=9..13)
    s3 = [
                                            (5, 9, glass[6]),
                          (4, 10, white[6]),(5, 10, glass[5]), (6, 10, glass[2]),
        (3, 11, glass[6]),(4, 11, glass[5]),(5, 11, glass[4]), (6, 11, tile[1]),
                          (4, 12, glass[4]),(5, 12, glass[2]),
                          (4, 13, tile[1]),
    ]

    # Shard 4: Lower-right triangular wedge shard (x=9..13, y=10..13)
    s4 = [
                          (10, 10, cw[5]),   (11, 10, glass[5]),
        (9, 11, glass[6]),(10, 11, white[6]),(11, 11, glass[4]), (12, 11, glass[2]),
                          (10, 12, glass[5]),(11, 12, tile[4]),  (12, 12, tile[1]), (13, 12, ink[1]),
                                             (11, 13, glass[2]),
    ]

    # Shard 5: Center diagonal razor sliver (x=6..8, y=7..8)
    s5 = [
        (6, 7, glass[6]), (7, 7, glass[4]),
                          (7, 8, glass[5]), (8, 8, glass[2]),
    ]

    # Crisp micro-crystal glint chips (2-3px faceted chips, zero blob loops)
    chips = [
        # Top-mid chip
        (7, 2, cw[5]), (8, 2, glass[4]), (8, 3, glass[2]),
        # Mid-left chip
        (2, 7, glass[6]), (3, 7, glass[4]), (3, 8, glass[2]),
        # Bottom-mid glint chip
        (7, 12, white[6]), (8, 12, glass[5]), (8, 13, tile[1]),
    ]

    for px_list in (s1, s2, s3, s4, s5, chips):
        for x, y, col in px_list:
            c.set(x, y, col)

    return c.save("jp-ogv2-in-hp-glass.png")


# =============================================================================
# 6. jp-ogv2-in-hp-item-medkit.png (16x16, 1x1)
#    구급함 — 흰 구급함, 위 손잡이, 초록 띠(십자 표지 대신), 걸쇠 둘, 살짝 앉은 먼지.
# =============================================================================
def gen_hp_medkit() -> Path:
    c = Canvas(16, 16)
    white, cw = R["white"], R["coolwhite"]
    steel = R["steel"]
    grn = R["green"]
    cream, stone = R["cream"], R["stone"]

    # --- Ground contact shadow (bottom y=14 & right x=14) ---
    for x in range(3, 15):
        c.shadow(x, 14, inner=(x <= 13))
    for y in range(7, 14):
        c.shadow(14, y, inner=(y >= 10))

    # --- 3/4 Hinged Lid Top Plane (x=2..13, y=4..8) ---
    # Rounded back corners at (2,4) & (13,4) left clear
    c.hline(3, 12, 4, cw[1])
    for y in range(5, 9):
        c.set(2, y, cw[2] if y < 8 else cw[3])    # sunlit left lid edge
        c.set(13, y, cw[0] if y >= 7 else cw[1])  # shaded right lid edge

    # Sunlit off-white lid interior (x=3..12, y=5..7) with subtle settled dust on right-back
    for y in range(5, 8):
        for x in range(3, 13):
            if (x, y) in ((10, 5), (11, 5)):
                col = cream[3]  # subtle settled dust patch
            elif (x, y) in ((12, 5), (11, 6)):
                col = stone[5]  # dusty muted grey-beige speck
            elif (x + y) <= 10:
                col = white[6]
            elif (x + y) <= 14:
                col = white[5]
            else:
                col = cw[4]
            c.set(x, y, col)

    # Crisp sunlit front-top lid bevel lip (y=8, x=3..12)
    for x in range(3, 13):
        c.set(x, 8, white[6] if x < 9 else white[5])

    # --- Molded Top Carry Handle Mounted on Lid Center (x=6..9, y=2..5) ---
    # Dark recess/shadow on lid directly beneath grip bar
    c.set(7, 5, cw[1]); c.set(8, 5, cw[1])
    c.set(6, 5, steel[3]); c.set(9, 5, steel[2])  # handle post mounts
    c.set(6, 4, cw[3]);    c.set(9, 4, cw[2])     # handle uprights
    c.set(7, 4, cw[1]);    c.set(8, 4, cw[1])     # under-handle gap shadow
    # Top grip bar (y=3, x=6..9) with crisp highlight
    c.set(6, 3, white[6]); c.set(7, 3, white[6]); c.set(8, 3, cw[5]); c.set(9, 3, cw[3])
    c.hline(6, 9, 2, cw[1])  # subtle material-tinted top outline of handle

    # --- Lid Split Seam (y=9) & Shaded Front Vertical Body (y=10..13, x=2..13) ---
    c.hline(2, 13, 9, steel[2])
    c.set(2, 9, cw[1]); c.set(13, 9, steel[1])

    for y in range(10, 13):
        c.set(2, y, cw[1])
        c.set(13, y, steel[1])

    # Upper front white wall strip (y=10, x=3..12)
    for x in range(3, 13):
        c.set(x, 10, cw[4] if x < 8 else (cw[3] if x < 11 else cw[2]))

    # Signature Horizontal Green Medical Stripe (초록 띠 — NO cross symbol!, y=11..12, x=3..12)
    for x in range(3, 13):
        if x in (4, 5):
            c.set(x, 11, grn[5])  # crisp sunlit gloss along green stripe
        elif x < 8:
            c.set(x, 11, grn[4])
        elif x < 11:
            c.set(x, 11, grn[3])
        else:
            c.set(x, 11, grn[2])

        if x < 7:
            c.set(x, 12, grn[3])
        elif x < 11:
            c.set(x, 12, grn[2])
        else:
            c.set(x, 12, grn[1])

    # Two Gleaming Silver Metal Toggle Latches (걸쇠 둘: x=4..5 and x=10..11, y=8..10)
    for lx in (4, 10):
        c.set(lx, 8, steel[6]);     c.set(lx + 1, 8, steel[5])
        c.set(lx, 9, steel[5]);     c.set(lx + 1, 9, steel[4])
        c.set(lx, 10, steel[3]);    c.set(lx + 1, 10, steel[2])

    # Bottom enameled case rim (y=13, x=2..13) — material-tinted dark steel/coolwhite, zero #000000
    c.hline(3, 12, 13, cw[0])
    c.set(2, 13, steel[1]); c.set(13, 13, steel[0])

    return c.save("jp-ogv2-in-hp-item-medkit.png")


def main() -> None:
    paths = [
        gen_shoji_door(),
        gen_laundry_pole(),
        gen_old_sink(),
        gen_hp_chair_fallen(),
        gen_hp_glass(),
        gen_hp_medkit(),
    ]
    for p in paths:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
