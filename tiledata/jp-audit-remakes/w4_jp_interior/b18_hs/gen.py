#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 18 (b18_hs).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp_city`:
  1. jp-ogv2-in-hs-front-counter.png (48x32, 3x2) - Hospital General Reception Counter (総合受付)
  2. jp-ogv2-in-hs-nurse-counter.png (48x32, 3x2) - Hospital Ward Nurse Station Counter (ナースステーション)
  3. jp-ogv2-in-ht-genkan-step.png   (16x16, 1x1) - Ryokan Polished Keyaki Shikidai Step (式台, horizontal tile)
  4. jp-ogv2-in-ht-luggage-rack.png  (16x16, 1x1) - Hotel/Ryokan Folding Slatted Luggage Rack
  5. jp-ogv2-in-ht-bamboo-fence.png  (16x32, 1x2) - Ryokan Kenninji-gaki Bamboo Fence (建仁寺垣, horizontal tile)
  6. jp-ogv2-in-ht-guest-futon.png   (16x32, 1x2) - Ryokan Crisp White Guest Futon Bedding

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pure black pixels).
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
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


def draw_clinic_counter_base(
    c: Canvas,
    y_top: int,
    y_lip: int,
    with_reception_sign: bool = False,
    with_ward_rail: bool = False,
) -> None:
    """Shared architectural hospital counter shell (pale-teal 3-bay front + recessed gray kickplate).

    Spans x=0..46 for main body + x=47 bottom-right contact shadow, y=y_top..30 + y=31 floor shadow.
    """
    white, cw = R["white"], R["coolwhite"]
    midori, teal = R["midori"], R["teal"]
    steel, ibushi, kuro = R["steel"], R["ibushi"], R["kuro"]

    # --- Ground contact shadow (bottom y=31 and right edge x=47) ---
    for x in range(1, 48):
        c.shadow(x, 31, inner=(2 <= x <= 46))
    for y in range(y_top + 2, 31):
        c.shadow(47, y, inner=(y >= 18))

    # --- 3/4 White Corian / Sterile Stone Countertop (y=y_top..y_lip, x=0..46) ---
    for y in range(y_top, y_lip + 1):
        for x in range(0, 47):
            # Clean chamfered back corners
            if y == y_top and x in (0, 46):
                continue
            # Material-tinted cool slate outline around countertop
            if y == y_top:
                c.set(x, y, cw[0] if x < 30 else steel[2])
            elif x == 0:
                c.set(x, y, cw[1] if y < y_lip else cw[2])
            elif x == 46:
                c.set(x, y, steel[2])
            elif y == y_lip:
                # Crisp sunlit front bullnose overhang lip!
                if x < 18:
                    c.set(x, y, white[6])
                elif x < 36:
                    c.set(x, y, white[6] if (x % 4 != 0) else white[5])
                else:
                    c.set(x, y, white[5])
            elif y == y_lip - 1:
                # Subtle chamfer transition just behind front bullnose
                c.set(x, y, cw[4] if x > 32 else white[5])
            else:
                # Top-left sunlit sterile white resin surface with subtle mineral grain
                d = x + (y - y_top) * 2
                if d < 18:
                    col = white[6]
                elif d < 36:
                    col = white[6] if ((x * 3 + y) % 5 != 0) else white[5]
                elif d < 48:
                    col = white[5] if ((x + y * 2) % 4 != 0) else cw[4]
                else:
                    col = cw[4]
                c.set(x, y, col)

    # Back-top stainless edge trim highlight just inside back outline
    c.hline(2, 44, y_top + 1, white[6])
    for x in range(34, 45):
        c.set(x, y_top + 1, cw[5])

    # --- Countertop Under-Lip Cast Shadow (y = y_lip + 1) ---
    y_over = y_lip + 1
    c.hline(0, 46, y_over, midori[1])
    c.set(0, y_over, midori[0])
    c.set(46, y_over, midori[0])

    # --- Pale-Teal / Soft Sage-Mint 3-Bay Front Millwork (y = y_over + 1 .. 27) ---
    y_panel_top = y_over + 1
    y_panel_bot = 27
    # Outer vertical outlines (x=0, x=46)
    c.vline(0, y_panel_top, 30, midori[1])
    c.vline(46, y_panel_top, 30, midori[0])

    # Architectural vertical pilasters / brushed aluminum stiles:
    # Left corner stile x=1..2, Dividers x=15..16 and x=30..31, Right corner stile x=44..45
    stiles = [(1, 2), (15, 16), (30, 31), (44, 45)]
    for sx0, sx1 in stiles:
        for y in range(y_panel_top, y_panel_bot + 1):
            if y == y_panel_top:
                c.set(sx0, y, cw[5] if sx0 < 31 else cw[4])
                c.set(sx1, y, cw[3])
            else:
                c.set(sx0, y, midori[6] if sx0 < 30 else midori[5])
                c.set(sx1, y, midori[3] if sx0 < 30 else midori[2])

    # 3 Recessed Pale-Teal / Mint-Sage Laminate Bays: (3..14), (17..29), (32..43)
    bays = [(3, 14, 0), (17, 29, 1), (32, 43, 2)]
    for bx0, bx1, bi in bays:
        for y in range(y_panel_top, y_panel_bot + 1):
            for x in range(bx0, bx1 + 1):
                # Top sunlit trim bevel inside bay
                if y == y_panel_top:
                    c.set(x, y, teal[5] if (bi == 0 or (bi == 1 and x < 24)) else midori[6])
                    continue
                # Bottom shadow seam just above recessed kickplate
                if y == y_panel_bot:
                    c.set(x, y, midori[2] if bi < 2 else midori[1])
                    continue
                # Inner recessed molding frame (1px inset inside bay)
                if x == bx0:
                    c.set(x, y, midori[3])
                    continue
                if x == bx1:
                    c.set(x, y, midori[6] if bi < 2 else midori[5])
                    continue
                if y == y_panel_top + 1:
                    c.set(x, y, midori[3])
                    continue
                # Smooth diagonal brushed pale-teal laminate sheen across panel interior
                grad = (x - bx0) + (y - y_panel_top) + bi * 3
                if grad < 7:
                    col = teal[5] if ((x + y) % 3 == 0) else midori[6]
                elif grad < 13:
                    col = midori[5] if ((x * 2 + y) % 5 != 0) else teal[4]
                elif grad < 19:
                    col = midori[4]
                else:
                    col = midori[3]
                c.set(x, y, col)

    # Optional center reception plaque ("総合受付" sign with tiny green medical cross)
    if with_reception_sign:
        # Crisp framed clinic sign plaque on center bay (x=19..27, y=20..24)
        c.rect(19, 20, 27, 24, midori[2])
        c.rect(20, 21, 26, 23, white[6])
        c.hline(20, 26, 23, cw[4])
        # Tiny green medical cross on left of plaque + crisp dark kanji pixel strokes
        c.set(21, 22, teal[2])
        c.set(23, 22, steel[2])
        c.set(25, 22, steel[2])

    # Optional ward corridor gurney bumper strip on nurse station front
    if with_ward_rail:
        # Clean hospital corridor silver/white protective bumper rail across y=22..23
        for x in range(2, 45):
            if x in (15, 30):
                c.set(x, 22, steel[3])
                c.set(x, 23, steel[2])
            else:
                c.set(x, 22, cw[5] if x < 28 else cw[4])
                c.set(x, 23, steel[3] if x < 28 else steel[2])
        # Subtle green medical cross emblem centered at x=22..24, y=20..24
        c.rect(21, 20, 25, 24, white[5])
        c.set(23, 21, teal[3])
        c.hline(22, 24, 22, teal[3])
        c.set(23, 23, teal[2])

    # --- Recessed Gray Kickplate / Plinth ("회색 굽도리", y=28..30, x=1..45) ---
    for x in range(1, 46):
        is_joint = x in (15, 30)
        if is_joint:
            c.set(x, 28, steel[2])
            c.set(x, 29, steel[1])
        else:
            c.set(x, 28, ibushi[5] if x < 18 else (steel[4] if x < 34 else steel[3]))
            c.set(x, 29, steel[3] if x < 22 else steel[2])
        # Crisp dark slate/steel bottom outline (never #000000)
        c.set(x, 30, kuro[1] if x < 28 else kuro[0])


# =============================================================================
# 1. jp-ogv2-in-hs-front-counter.png (48x32, 3x2) - General Reception Counter
# =============================================================================
def gen_hs_front_counter() -> Path:
    c = Canvas(48, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, kuro, glass = R["steel"], R["kuro"], R["glass"]
    teal, midori, blue = R["teal"], R["midori"], R["blue"]
    red, pink, cream = R["red"], R["pink"], R["cream"]

    # Base counter: white Corian top y=6..16, front pale-teal millwork y=18..27, gray kickplate y=28..30
    draw_clinic_counter_base(c, y_top=6, y_lip=16, with_reception_sign=True, with_ward_rail=False)

    # --- Left Desktop Prop (x=3..11, y=8..14): Stacked Reception Forms & Clipboard ("서류 더미") ---
    # Soft cast shadow on white countertop
    c.hline(4, 12, 14, cw[2])
    c.vline(12, 10, 14, cw[2])
    # Bottom paper stack thickness (x=3..11, y=12..13)
    c.hline(3, 11, 13, cw[1])
    c.hline(3, 11, 12, cw[3])
    # Crisp white top registration form sheet (x=3..11, y=8..11)
    c.rect(3, 8, 11, 11, white[6])
    c.hline(3, 11, 8, cw[2])
    c.vline(3, 8, 12, cw[2])
    c.vline(11, 8, 12, cw[1])
    # Pale-teal clinic form header bar + tiny ruled form lines + red hanko stamp dot
    c.hline(4, 10, 9, teal[4])
    c.hline(4, 8, 10, cw[3])
    c.hline(4, 7, 11, cw[3])
    c.set(9, 11, red[3])  # tiny hanko seal stamp!

    # --- Center Transparent Acrylic Partition Shield ("가운데 작은 투명 칸막이 판", x=14..32, y=1..10) ---
    # Weighted silver stand feet on counter at x=13..15 and x=31..33, y=9..10
    c.rect(13, 9, 15, 10, steel[3])
    c.set(14, 9, steel[5])
    c.set(15, 11, cw[2])  # foot shadow
    c.rect(31, 9, 33, 10, steel[2])
    c.set(32, 9, steel[4])
    c.set(33, 11, cw[2])

    # Translucent pale-cyan acrylic pane (x=15..31, y=2..8) with central pass-through cutout (x=20..26, y=7..8)
    for y in range(2, 9):
        for x in range(15, 32):
            # Open pass-through window at bottom center (y=7..8, x=20..26) for cards/documents
            if y >= 7 and 20 <= x <= 26:
                continue
            # Pass-through inner arch bevel
            if y == 6 and 20 <= x <= 26:
                c.set(x, y, glass[4])
                continue
            if y >= 7 and x in (19, 27):
                c.set(x, y, glass[4])
                continue
            # Crisp diagonal glass specular glare bands
            diag = x + y
            if diag in (21, 22, 26):
                c.set(x, y, white[6] if diag == 21 else glass[6])
            elif y == 2:
                c.set(x, y, glass[6])
            elif y == 8:
                c.set(x, y, glass[4])
            else:
                # Subtle translucent sky-cyan tint over white counter/air
                c.set(x, y, glass[6] if y >= 6 else glass[5])

    # Brushed aluminum outer frame around acrylic shield (top bar y=1, left post x=14, right post x=32)
    c.hline(14, 32, 1, steel[4])
    c.hline(15, 26, 1, steel[5])
    c.set(14, 1, steel[3])
    c.set(32, 1, steel[2])
    for y in range(2, 10):
        c.set(14, y, steel[5] if y < 6 else steel[4])
        c.set(32, y, steel[3] if y < 6 else steel[2])
    # Subtle lower rim on left/right wings of acrylic panel at y=9
    c.hline(15, 19, 9, glass[3])
    c.hline(27, 31, 9, glass[3])

    # --- Center-Front Props: Pen Holder Cup ("펜꽂이") & Green Counter Signature Mat ---
    # 1) Ceramic/slate pen cup at x=18..21, y=10..14 with two pens sticking up at y=8..10
    c.set(19, 9, red[4])    # red ballpoint pen cap
    c.set(19, 10, white[5])
    c.set(20, 8, blue[4])   # blue ballpoint pen cap
    c.set(20, 9, blue[3])
    c.set(20, 10, steel[5])
    # Cylindrical pen cup body (x=18..21, y=11..14)
    c.hline(18, 21, 11, kuro[3])
    c.set(19, 11, kuro[5])
    for y in range(12, 15):
        c.set(18, y, kuro[4] if y < 14 else kuro[2])
        c.set(19, y, kuro[3])
        c.set(20, y, kuro[2])
        c.set(21, y, kuro[1])
    c.hline(19, 22, 15, cw[2])  # cup cast shadow

    # 2) Pale-green soft vinyl signature mat + white slip (x=23..30, y=11..14)
    c.rect(23, 11, 30, 14, teal[3])
    c.rect(24, 11, 29, 13, midori[5])
    c.hline(23, 30, 14, teal[2])
    # Tiny white sign-in slip resting on signature mat
    c.rect(25, 12, 28, 13, white[6])
    c.set(26, 12, cw[3])

    # --- Right Desktop Prop (x=35..43, y=8..14): Blue Reception Card Basket ("접수 바구니") ---
    # Soft shadow on countertop
    c.hline(36, 44, 14, cw[2])
    c.vline(44, 10, 14, cw[2])
    # 3/4 molded medical-blue reception basket (x=35..43, y=8..13)
    c.hline(35, 43, 8, blue[2])        # back rim
    c.vline(35, 8, 13, blue[3])        # sunlit left rim
    c.vline(43, 8, 13, blue[1])        # shaded right rim
    # Interior cavity of basket + patient insurance cards (診察券) inside
    c.rect(36, 9, 42, 11, blue[1])
    # Stacked white & pink/teal clinic cards sitting inside basket
    c.rect(37, 9, 41, 10, white[6])
    c.hline(37, 39, 9, pink[4])        # pink/salmon clinic card stripe
    c.set(41, 10, cream[5])
    # Front molded wall of basket with curved finger notch (y=11..13)
    c.hline(35, 43, 11, blue[5])       # bright front rim bevel
    c.set(38, 11, blue[2])             # finger cutout notch
    c.set(39, 11, blue[2])
    c.set(40, 11, blue[2])
    c.hline(35, 43, 12, blue[3])
    c.hline(35, 43, 13, blue[1])

    return c.save("jp-ogv2-in-hs-front-counter.png")


# =============================================================================
# 2. jp-ogv2-in-hs-nurse-counter.png (48x32, 3x2) - Nurse Station Counter
# =============================================================================
def gen_hs_nurse_counter() -> Path:
    c = Canvas(48, 32)
    white, cw = R["white"], R["coolwhite"]
    steel, ibushi, kuro, glass = R["steel"], R["ibushi"], R["kuro"], R["glass"]
    blue, teal, fol, org, yel, red = R["blue"], R["teal"], R["foliage"], R["orange"], R["yellow"], R["red"]

    # Base counter: white Corian top y=8..17, front pale-teal millwork y=19..27, gray kickplate y=28..30
    draw_clinic_counter_base(c, y_top=8, y_lip=17, with_reception_sign=False, with_ward_rail=True)

    # Helper to draw a sleek north-facing clinical LCD monitor (viewer sees sculpted gray back & stand)
    def draw_north_monitor(mx0: int) -> None:
        mx1 = mx0 + 11  # 12px wide (e.g. 10..21 and 26..37)
        # Cast shadow of stand base onto white countertop
        c.hline(mx0 + 2, mx1 - 1, 14, cw[2])
        # Wide metallic stand base on countertop (y=12..13, x=mx0+2..mx1-2)
        c.hline(mx0 + 3, mx1 - 3, 12, steel[5])
        c.hline(mx0 + 2, mx1 - 2, 13, steel[3])
        c.set(mx0 + 2, 13, steel[4])
        c.set(mx1 - 2, 13, steel[1])
        # Desk cable grommet & neat dark power cord behind stand
        c.set(mx0 + 7, 12, kuro[2])

        # Sturdy monitor neck pillar (x=mx0+5..mx0+6, y=9..12)
        for y in range(9, 13):
            c.set(mx0 + 5, y, steel[4])
            c.set(mx0 + 6, y, steel[2])

        # Monitor rear housing (x=mx0..mx1, y=2..9)
        for y in range(2, 10):
            for x in range(mx0, mx1 + 1):
                # Slight rounded corners at top
                if y == 2 and x in (mx0, mx1):
                    continue
                if y == 2:
                    c.set(x, y, steel[2] if x < mx0 + 8 else steel[1])
                elif y == 9:
                    c.set(x, y, kuro[1])
                elif x == mx0:
                    c.set(x, y, steel[3] if y < 6 else steel[2])
                elif x == mx1:
                    c.set(x, y, kuro[1])
                elif y == 3:
                    # Sunlit upper rear bevel
                    c.set(x, y, ibushi[6] if x < mx0 + 7 else ibushi[5])
                else:
                    # Sculpted medical-gray rear casing
                    c.set(x, y, ibushi[4] if (x + y < mx0 + 11) else steel[3])

        # Horizontal cooling vent slots along upper rear housing (y=4)
        for vx in range(mx0 + 2, mx1 - 1, 2):
            c.set(vx, 4, steel[2])

        # Central recessed VESA spine block (x=mx0+4..mx0+7, y=5..8)
        c.rect(mx0 + 4, 5, mx0 + 7, 8, steel[2])
        c.hline(mx0 + 4, mx0 + 7, 5, steel[4])
        c.vline(mx0 + 4, 5, 8, steel[4])
        c.vline(mx0 + 7, 5, 8, steel[1])
        # Subtle green standby LED indicator on bottom-right corner
        c.set(mx1 - 1, 8, teal[4])

    # --- Left Prop (x=2..8, y=10..15): Blue Ward Clipboard & Chart Stack ---
    c.hline(3, 9, 15, cw[2])
    c.rect(2, 10, 8, 14, blue[3])
    c.hline(2, 8, 10, blue[2])
    c.vline(2, 10, 14, blue[4])
    c.vline(8, 10, 14, blue[1])
    c.hline(2, 8, 14, blue[1])
    # Silver clip at top + crisp white medical chart sheet
    c.hline(4, 6, 10, steel[5])
    c.rect(3, 11, 7, 13, white[6])
    c.hline(4, 6, 12, cw[3])

    # --- Two North-Facing Clinical Monitors (x=10..21 and x=26..37) ---
    draw_north_monitor(10)
    draw_north_monitor(26)

    # --- Center Prop Between Monitors (x=21..25, y=12..16): Ward Nurse-Call Telephone ("전화") ---
    c.hline(22, 26, 16, cw[2])  # phone shadow
    # Dark-slate medical VoIP desk phone base (x=21..25, y=12..15)
    c.rect(21, 12, 25, 15, kuro[2])
    c.hline(21, 25, 12, kuro[4])
    # Handset cradled on left column (x=21..22, y=12..15)
    c.vline(21, 12, 15, kuro[5])
    c.vline(22, 12, 15, kuro[3])
    c.set(21, 15, kuro[2])
    # Mini lit LCD display + keypad + bright amber/yellow nurse-call alert lamp!
    c.hline(23, 24, 13, glass[6])
    c.set(23, 14, steel[5])
    c.set(24, 14, yel[5])   # iconic yellow call lamp matching legacy cue!
    c.set(24, 15, red[4])   # emergency red speed-dial key

    # --- Right Prop (x=38..45, y=8..15): Upright Color-Coded Medical Chart Binders ("서류철") ---
    # Metal L-bookend & cast shadow
    c.hline(39, 45, 15, cw[2])
    c.vline(45, 11, 15, steel[3])
    # 3 Upright thick A4 chart binders standing side-by-side (spines facing viewer/top-left):
    # Binder 1 (x=39..40): Warm Orange ward binder
    # Binder 2 (x=41..42): Clean Teal/Mint binder
    # Binder 3 (x=43..44): Fresh Green medical binder
    binders = [
        (39, org[5], org[4], org[2]),
        (41, teal[5], teal[3], teal[1]),
        (43, fol[6], fol[4], fol[2]),
    ]
    for bx, c_top, c_mid, c_dark in binders:
        # Top white page block visible in 3/4 view (y=8..9)
        c.set(bx, 8, c_mid)
        c.set(bx + 1, 8, white[5])
        c.set(bx, 9, c_top)
        c.set(bx + 1, 9, cw[3])
        # Vertical binder spine (y=10..14) with crisp white spine label & finger ring hole
        for y in range(10, 15):
            c.set(bx, y, c_top if y < 13 else c_mid)
            c.set(bx + 1, y, c_dark)
        # White spine index label at y=11..12
        c.set(bx, 11, white[6])
        c.set(bx, 12, white[5])
        # Tiny dark finger-pull ring dot near bottom of spine (y=13)
        c.set(bx, 13, kuro[2])

    return c.save("jp-ogv2-in-hs-nurse-counter.png")


# =============================================================================
# 3. jp-ogv2-in-ht-genkan-step.png (16x16, 1x1) - Ryokan Shikidai Step (式台)
# =============================================================================
def gen_ht_genkan_step() -> Path:
    """Horizontally seamless (x=0..15) walkable ryokan zelkova/keyaki entrance step."""
    c = Canvas(16, 16)
    wood, cedar, dw, cha, fw = R["wood"], R["cedar"], R["darkwood"], R["cha"], R["floorwood"]
    cream, pvm, asp, kuro = R["cream"], R["pavement"], R["asphalt"], R["kuro"]

    # y=0: Subtle recessed threshold join seam against upper hallway floorboards (x=0..15 seamless)
    for x in range(16):
        c.set(x, 0, wood[2] if (x % 4 != 2) else wood[1])

    # y=1..9: Wide mirror-polished thick Keyaki (Zelkova) slab top ("반들반들 닦은 두꺼운 느티나무 판 단")
    # Uses horizontally periodic grain waves (period 16) so x=15 wraps seamlessly into x=0!
    grain_map = [
        # y=1 (just below back seam: warm amber-brown keyaki)
        [4, 4, 5, 5, 5, 4, 4, 3, 3, 4, 4, 5, 5, 4, 4, 4],
        # y=2 (subtle cathedral arch grain + first short lacquer gloss streak)
        [5, 5, 6, 7, 6, 5, 4, 4, 4, 5, 5, 6, 5, 5, 4, 5],
        # y=3 (rich golden keyaki heartwood grain)
        [4, 5, 5, 5, 4, 3, 3, 4, 5, 5, 6, 7, 6, 5, 4, 4],
        # y=4 (mid plank with subtle dark zelkova grain vein)
        [4, 4, 4, 3, 3, 4, 5, 5, 5, 4, 5, 5, 4, 3, 3, 4],
        # y=5 (mid plank with short diagonal lacquer specular sheen)
        [5, 6, 7, 6, 5, 4, 4, 5, 5, 4, 4, 4, 4, 4, 5, 5],
        # y=6 (warm golden keyaki slab)
        [4, 5, 5, 4, 4, 4, 5, 6, 7, 6, 5, 4, 3, 4, 4, 4],
        # y=7 (lower-mid polished slab)
        [4, 4, 3, 3, 4, 5, 5, 5, 5, 4, 4, 3, 4, 5, 5, 4],
        # y=8 (approaching front nosing: warm luminous amber)
        [5, 5, 4, 5, 5, 6, 5, 5, 4, 4, 5, 5, 5, 6, 5, 5],
        # y=9 (upper chamfer feeding into bright front bullnose edge)
        [5, 6, 6, 5, 6, 6, 6, 5, 5, 6, 6, 5, 6, 6, 6, 5],
    ]
    for dy, row in enumerate(grain_map):
        y = 1 + dy
        for x, lv in enumerate(row):
            if lv == 7:
                # Short mirror-polished lacquer sheen ("짧은 광택")
                col = cream[5] if dy == 1 else cha[7]
            elif lv == 6:
                col = cedar[6] if ((x + y) % 2 == 0) else cha[6]
            elif lv == 5:
                col = cedar[5] if ((x + dy) % 3 != 0) else cha[5]
            elif lv == 4:
                col = cedar[4] if ((x * 3 + y) % 4 != 0) else fw[4]
            else:
                col = wood[4] if ((x + y) % 2 == 0) else cedar[3]
            c.set(x, y, col)

    # y=10: Crisp sunlit rounded front bullnose edge ("밝은 앞 모서리", seamless x=0..15)
    nosing = [6, 7, 7, 6, 6, 7, 6, 6, 7, 7, 6, 6, 7, 6, 6, 6]
    for x, nv in enumerate(nosing):
        c.set(x, 10, cha[7] if nv == 7 else cedar[6])

    # y=11..13: Deep shaded thick vertical wood riser ("짙은 챌판", seamless x=0..15)
    for x in range(16):
        # y=11: overhang shadow under bullnose nosing
        c.set(x, 11, dw[1] if (x % 5 != 0) else wood[1])
        # y=12: dark urushi-rubbed keyaki riser face with subtle grain variation
        c.set(x, 12, wood[2] if (x in (2, 3, 9, 10, 14)) else dw[2])
        # y=13: deep base crease where wood step meets stone tataki (zero #000000!)
        c.set(x, 13, dw[0])

    # y=14..15: Grounded cast shadow onto dark stone tataki floor below ("아래 타타키에 그림자")
    for x in range(16):
        # y=14: deep cast shadow on tataki stone
        c.set(x, 14, asp[0] if (x % 4 != 1) else pvm[0])
        # y=15: shadowed tataki stone floor transition with subtle wet-pebble flecks
        c.set(x, 15, pvm[1] if (x in (1, 5, 6, 11, 14)) else (kuro[2] if x in (3, 9) else asp[1]))

    return c.save("jp-ogv2-in-ht-genkan-step.png")


# =============================================================================
# 4. jp-ogv2-in-ht-luggage-rack.png (16x16, 1x1) - Folding Luggage Rack
# =============================================================================
def gen_ht_luggage_rack() -> Path:
    """3 wood slats bound by 2 woven straps on top + crossing X silver legs below."""
    c = Canvas(16, 16)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    steel, kuro, white = R["steel"], R["kuro"], R["white"]

    # --- Ground Contact Shadow under rubber feet & X-frame (y=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 15, inner=(3 <= x <= 13))
    c.shadow(5, 14, inner=False)
    c.shadow(10, 14, inner=False)

    # --- Rear X-Leg Depth Pair (darker steel behind front X-legs, y=9..13) ---
    for i in range(5):
        # Rear leg descending left-to-right & right-to-left offset by 1px up/inward
        c.set(4 + i, 9 + i, steel[2])
        c.set(11 - i, 9 + i, steel[1])

    # --- Front Crossing X-Shaped Brushed Silver Legs ("아래 X 자 은빛 다리", y=9..14) ---
    # Leg A (top-left x=3,y=9 down to bottom-right foot x=12,y=14)
    leg_a = [(3, 9), (4, 10), (5, 10), (6, 11), (7, 12), (8, 12), (9, 13), (10, 13), (11, 14)]
    # Leg B (top-right x=12,y=9 down to bottom-left foot x=4,y=14)
    leg_b = [(12, 9), (11, 10), (10, 10), (9, 11), (8, 12), (7, 12), (6, 13), (5, 13), (4, 14)]

    for lx, ly in leg_b:
        c.set(lx, ly, steel[4] if lx < 9 else steel[3])
        if ly < 14:
            c.set(lx, ly + 1, kuro[1])  # crisp dark steel underside outline
    for lx, ly in leg_a:
        # Front-most crossing tube catches crisp silver specular highlight!
        c.set(lx, ly, steel[6] if lx < 8 else steel[5])
        if ly < 14:
            c.set(lx, ly + 1, steel[1])

    # Bright stainless central pivot bolt at X-intersection (x=7..8, y=11..12)
    c.set(7, 11, white[6])
    c.set(8, 11, steel[5])
    c.set(7, 12, steel[4])
    c.set(8, 12, steel[2])

    # Non-slip dark rubber floor glides at bottom left (x=2..4, y=14) and right (x=11..13, y=14)
    c.hline(2, 4, 14, kuro[2])
    c.set(2, 14, kuro[3])
    c.hline(11, 13, 14, kuro[1])
    c.set(11, 14, kuro[2])

    # --- Top 3/4 Platform: 3 Varnished Wood Slats + Side Chrome Rails + 2 Straps (y=2..8, x=1..14) ---
    # Dark under-slat tension cavity at gap rows y=4 and y=6 so the 3 wood slats read individually!
    for gy in (4, 6):
        c.hline(2, 13, gy, dw[1])

    # 3 Distinct Horizontal Wood Slats ("나무 살 셋"):
    #   Slat 1 (back):   y=2..3
    #   Slat 2 (middle): y=5
    #   Slat 3 (front):  y=7..8 (with 1px front wood thickness at y=8)
    # Back outline above slat 1
    c.hline(2, 13, 2, wood[1])

    # Slat 1 (y=3, x=2..13)
    for x in range(2, 14):
        c.set(x, 3, cedar[5] if x < 9 else cedar[4])

    # Slat 2 (y=5, x=2..13)
    for x in range(2, 14):
        c.set(x, 5, cedar[6] if x < 8 else (cedar[5] if x < 12 else cedar[4]))

    # Slat 3 (front slat: sunlit top at y=7, shaded front thickness bevel at y=8)
    for x in range(2, 14):
        c.set(x, 7, cedar[6] if x < 10 else cedar[5])
        c.set(x, 8, wood[3] if x < 9 else wood[2])

    # Curved tubular silver side end-rails (left x=1..2, right x=13..14, y=3..8)
    for y in range(3, 9):
        # Left tubular rail (sunlit chrome)
        c.set(1, y, steel[3] if y in (3, 8) else steel[5])
        if y in (3, 4):
            c.set(2, y, steel[6])
        # Right tubular rail (shaded chrome)
        c.set(14, y, kuro[1] if y >= 6 else steel[2])
        if y in (3, 4):
            c.set(13, y, steel[4])

    # 2 Taut Woven Saddle-Brown Straps ("띠 두 줄") binding the 3 slats at x=4..5 and x=10..11 (y=2..8)
    for sx in (4, 10):
        c.set(sx, 2, dw[1])
        c.set(sx + 1, 2, dw[0])
        for y in range(3, 8):
            # Raised strap texture over slats (y=3,5,7) vs slightly dipped in gaps (y=4,6)
            is_on_slat = y in (3, 5, 7)
            if is_on_slat:
                c.set(sx, y, cha[4] if sx == 4 else cha[3])
                c.set(sx + 1, y, dw[3] if sx == 4 else dw[2])
            else:
                c.set(sx, y, dw[3])
                c.set(sx + 1, y, dw[1])
        # Front strap wrap-around loop & tiny silver rivet stud at y=8
        c.set(sx, 8, steel[5])      # bright metal strap rivet!
        c.set(sx + 1, 8, dw[1])

    return c.save("jp-ogv2-in-ht-luggage-rack.png")


# =============================================================================
# 5. jp-ogv2-in-ht-bamboo-fence.png (16x32, 1x2) - Kenninji-gaki Bamboo Fence
# =============================================================================
def gen_ht_bamboo_fence() -> Path:
    """Horizontally seamless (x=0..15) waist-high split-bamboo ryokan garden fence (建仁寺垣)."""
    c = Canvas(16, 32)
    straw, moss, cream, yel = R["straw"], R["moss"], R["cream"], R["yellow"]
    wood, dw, kuro, ink = R["wood"], R["darkwood"], R["kuro"], R["ink"]

    # --- Top Rounded Half-Culm Bamboo Cap (玉縁 tamabuchi, y=7..10, x=0..15 seamless) ---
    for x in range(16):
        is_node = x in (9, 10)
        # y=7: dark bamboo upper silhouette outline
        c.set(x, 7, wood[1] if x != 9 else wood[2])
        # y=8: sunlit curved crown of thick rounded bamboo pole
        if x == 9:
            c.set(x, 8, cream[6])   # bright bamboo node ridge!
        elif x == 10:
            c.set(x, 8, straw[3])   # node ring groove
        else:
            c.set(x, 8, cream[5] if (x % 4 != 3) else straw[5])
        # y=9: warm golden lower curve of rounded bamboo cap
        if is_node:
            c.set(x, 9, straw[4] if x == 9 else straw[2])
        else:
            c.set(x, 9, straw[4] if (x < 8 or x in (12, 13)) else straw[3])
        # y=10: crisp cast shadow beneath rounded top cap
        c.set(x, 10, wood[0] if x % 3 != 0 else straw[0])

    # --- Vertical Tightly-Packed Split-Bamboo Slats (立子 tateko, y=11..30, x=0..15 seamless) ---
    # 6 split-bamboo culms across 16px: (0..2), (3..5), (6..7), (8..10), (11..12), (13..15)
    # Every culm has convex cylindrical shading (lit left -> warm mid -> dark split seam right)
    # plus staggered natural bamboo nodes (節 fushi) at distinct heights!
    culms = [
        (0, 2, 13, 22, False),
        (3, 5, 20, 28, True),   # subtle fresh green-gold bamboo tint
        (6, 7, 12, 21, False),
        (8, 10, 19, 29, False),
        (11, 12, 13, 22, True),
        (13, 15, 21, 28, False),
    ]
    for cx0, cx1, node_y1, node_y2, greenish in culms:
        w_culm = cx1 - cx0 + 1
        for y in range(11, 31):
            # Slight moisture darkening at very bottom of fence (y=29..30)
            damp = 1 if y >= 29 else 0
            is_node = y in (node_y1, node_y2)
            for dx in range(w_culm):
                x = cx0 + dx
                if dx == w_culm - 1:
                    # Tight vertical crevice between split bamboo strips
                    c.set(x, y, straw[0] if y >= 28 else straw[1])
                elif is_node:
                    # Horizontal bamboo node ring highlight + dark crease above
                    c.set(x, y, cream[5] if dx == 0 else straw[4])
                    if y - 1 >= 11:
                        c.set(x, y - 1, straw[2])
                elif dx == 0:
                    # Sunlit left edge of convex split-bamboo strip
                    if greenish:
                        col = moss[5] if damp == 0 else moss[4]
                    else:
                        col = straw[5] if damp == 0 else straw[4]
                    c.set(x, y, col)
                else:
                    # Warm mid-culm body
                    if greenish:
                        col = straw[4] if damp == 0 else moss[3]
                    else:
                        col = straw[4] if (y < 22 and damp == 0) else straw[3]
                    c.set(x, y, col)

    # --- Two Horizontal Half-Round Bamboo Cross-Rails (押縁 oshibuchi) ---
    # Upper rail: y=15..17 (cast shadow at y=18)
    # Lower rail: y=24..26 (cast shadow at y=27)
    for ry, node_x in [(15, 6), (24, 14)]:
        for x in range(16):
            # Subtle shadow line just above horizontal pole (y = ry - 1)
            c.set(x, ry - 1, straw[1] if (x % 3 != 2) else wood[1])
            # Top lit curve of horizontal bamboo rail
            if x == node_x:
                c.set(x, ry, cream[6])
                c.set(x, ry + 1, straw[4])
            elif x == (node_x + 1) % 16:
                c.set(x, ry, straw[3])
                c.set(x, ry + 1, straw[2])
            else:
                c.set(x, ry, cream[5] if (x % 5 != 4) else straw[5])
                c.set(x, ry + 1, straw[4] if x < 11 else straw[3])
            # Bottom curve + crisp underside shadow of horizontal rail
            c.set(x, ry + 2, straw[1] if x != node_x else straw[2])
            c.set(x, ry + 3, wood[0])

    # --- Hand-Tied Black Palm-Twine Knots (黒棕櫚縄 "검은 끈으로 묶은") ---
    # Authentic Japanese cross-lashings at x=3..4 and x=11..12 on both rails (zero #000000!)
    for ry in (15, 24):
        for kx in (3, 11):
            # Top wrap hooking over rail
            c.set(kx, ry - 1, kuro[1])
            c.set(kx + 1, ry - 1, kuro[0])
            # Crossed twine lashing across face of rounded bamboo rail
            c.set(kx, ry, kuro[3])       # subtle sheen on twisted black palm cord
            c.set(kx + 1, ry, kuro[1])
            c.set(kx, ry + 1, kuro[1])
            c.set(kx + 1, ry + 1, kuro[2])
            # Tight knot collar & short hanging cord tails beneath rail
            c.set(kx, ry + 2, kuro[0])
            c.set(kx + 1, ry + 2, kuro[0])
            c.set(kx, ry + 3, ink[0])    # hanging left twine tail
            c.set(kx + 1, ry + 3, kuro[1])

    # --- Grounded Base & Continuous Floor Shadow (y=31, x=0..15 seamless) ---
    for x in range(16):
        c.set(x, 31, ink[0] if (x % 4 != 3) else ink[1])

    return c.save("jp-ogv2-in-ht-bamboo-fence.png")


# =============================================================================
# 6. jp-ogv2-in-ht-guest-futon.png (16x32, 1x2) - Ryokan Guest Futon Bedding
# =============================================================================
def gen_ht_guest_futon() -> Path:
    """Thick cream shikibuton + crisp white kakebuton (pale-indigo border & diamond dots) + white pillow."""
    c = Canvas(16, 32)
    white, cw = R["white"], R["coolwhite"]
    cream, kinari = R["cream"], R["kinari"]
    navy, blue = R["navy"], R["blue"]

    # --- Subtle Grounded Depth Shadow (walkable floor bedding: tight bottom & right shadow) ---
    for x in range(2, 15):
        c.shadow(x, 30, inner=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, inner=False)
    for y in range(4, 30):
        c.shadow(14, y, inner=(y >= 11))

    # --- Plump Thick Cream Cotton Shikibuton Under-Mattress ("두툼한 요", x=1..13, y=2..29) ---
    for y in range(2, 30):
        for x in range(1, 14):
            # Soft rounded mattress corners
            if y in (2, 29) and x in (1, 13):
                continue
            # Warm cotton-taupe material outline (never black!)
            if y == 2 or (y == 3 and x in (1, 13)):
                c.set(x, y, kinari[1] if x < 9 else kinari[0])
            elif y == 29:
                c.set(x, y, kinari[0])
            elif x == 1:
                c.set(x, y, kinari[2] if y < 10 else cw[1])
            elif x == 13:
                c.set(x, y, kinari[0] if y < 10 else cw[0])
            elif y == 28:
                # Shaded lower roll of thick cream shikibuton mattress peeking out at foot!
                c.set(x, y, cream[3] if x < 8 else kinari[2])
            elif y == 27:
                # Plump sunlit upper roll of thick under-mattress peeking below white duvet!
                c.set(x, y, cream[6] if x < 8 else cream[5])
            else:
                # Exposed head area of plush cream shikibuton (y=3..9, x=2..12)
                if x + y < 11:
                    c.set(x, y, cream[6])
                elif x > 10:
                    c.set(x, y, cream[4])
                else:
                    c.set(x, y, cream[5] if ((x + y) % 3 != 0) else kinari[5])

    # Subtle quilted cotton tuft dimples on exposed head mattress
    c.set(3, 7, kinari[2])
    c.set(11, 7, kinari[2])

    # --- Plump Crisp White Ryokan Guest Pillow ("흰 베개", x=4..10, y=2..7, centered at x=7) ---
    # Soft cast shadow of pillow onto cream mattress (y=7 & x=11)
    c.hline(5, 11, 7, cream[3])
    c.set(11, 5, cream[3])
    c.set(11, 6, cream[3])

    # Pillow outline & snowy white linen cushion body (x=4..10, y=2..6)
    c.hline(5, 9, 2, cw[1])
    # y=3: sunlit upper pillow bolster
    c.set(4, 3, cw[2])
    c.set(5, 3, white[6])
    c.set(6, 3, white[6])
    c.set(7, 3, white[6])
    c.set(8, 3, white[6])
    c.set(9, 3, white[5])
    c.set(10, 3, cw[1])
    # y=4: gentle center head-dimple crease inside plump white pillow
    c.set(4, 4, cw[2])
    c.set(5, 4, white[6])
    c.set(6, 4, cw[4])
    c.set(7, 4, cw[3])   # subtle center crease matching ryokan makura!
    c.set(8, 4, cw[4])
    c.set(9, 4, white[5])
    c.set(10, 4, cw[1])
    # y=5: lower puffed pillow roll
    c.set(4, 5, cw[1])
    c.set(5, 5, white[5])
    c.set(6, 5, white[5])
    c.set(7, 5, cw[4])
    c.set(8, 5, cw[4])
    c.set(9, 5, cw[3])
    c.set(10, 5, cw[0])
    # y=6: bottom linen seam of pillow
    c.hline(5, 9, 6, cw[1])

    # --- Turned-Back Starched White Sheet Collar (衿 eri, y=9..12, x=1..13) ---
    c.hline(2, 12, 9, cw[2])
    for y in (10, 11):
        c.set(1, y, cw[2] if y == 10 else cw[1])
        c.set(13, y, cw[0])
        for x in range(2, 13):
            if y == 10:
                c.set(x, y, white[6] if x < 10 else white[5])
            else:
                c.set(x, y, white[6] if x < 6 else (white[5] if x < 10 else cw[4]))
    # Crisp collar fold shadow onto comforter at y=12
    c.hline(2, 12, 12, cw[3])
    c.hline(3, 6, 12, cw[4])

    # --- Crisp White Ryokan Duvet Cover ("흰 홑청 이불 — 엷은 감색 마름모 점·테두리", y=13..26, x=1..13) ---
    for y in range(13, 27):
        for x in range(1, 14):
            # Outer duvet side & foot outline (soft slate-coolwhite, never black)
            if x == 1:
                c.set(x, y, cw[1] if y < 23 else cw[0])
                continue
            if x == 13:
                c.set(x, y, cw[0])
                continue
            if y == 26:
                # Shaded bottom seam of white comforter sitting atop cream shikibuton
                c.set(x, y, cw[1] if x < 8 else cw[0])
                continue

            # Pale-Indigo Decorative Frame Border ("엷은 감색 테두리": x=2, x=12, y=13, y=24)
            is_indigo_border = (x in (2, 12) and 13 <= y <= 24) or (y in (13, 24) and 2 <= x <= 12)
            if is_indigo_border:
                if x + y < 22:
                    c.set(x, y, navy[5])       # soft pale periwinkle-indigo (#8690c4)
                elif x == 12 or y == 24:
                    c.set(x, y, navy[4])       # shaded soft indigo (#5a68a8)
                else:
                    c.set(x, y, blue[5] if (x + y) % 2 == 0 else navy[5])
                continue

            # Puffy 3/4 front white piped roll of comforter at y=25
            if y == 25:
                c.set(x, y, white[5] if x < 8 else cw[4])
                continue

            # Snowy white center window / sheet field (x=3..11, y=14..23) with soft cushioned loft folds
            fold = (x + y * 2) % 8
            if x + y < 21:
                col = white[6]
            elif fold == 0 and x > 4:
                col = cw[4]                    # gentle diagonal comforter fold shadow
            elif fold == 1 and x < 10:
                col = white[6]                 # lit loft beside fold
            elif x >= 10 or y >= 22:
                col = white[5] if ((x + y) % 2 == 0) else cw[4]
            else:
                col = white[6] if ((x + y) % 3 != 0) else white[5]
            c.set(x, y, col)

    # --- Symmetric Staggered Pale-Indigo Diamond-Dot Motifs ("엷은 감색 마름모 점") ---
    # Centered on x=7 inside the snowy white field (x=3..11): crisp 2-3-2 quincunx diamond lattice!
    diamond_dots = [
        (5, 15, navy[5]), (9, 15, navy[5]),
        (4, 18, navy[5]), (7, 18, blue[4]), (10, 18, navy[4]),
        (5, 21, navy[5]), (9, 21, navy[4]),
    ]
    for dx, dy, dcol in diamond_dots:
        c.set(dx, dy, dcol)
        # Keep immediate 4-neighbors crisp snowy white/coolwhite so each indigo dot pops cleanly
        if dx - 1 >= 3:
            c.set(dx - 1, dy, white[6])
        if dy - 1 >= 14:
            c.set(dx, dy - 1, white[6])

    return c.save("jp-ogv2-in-ht-guest-futon.png")


def main() -> None:
    outputs = [
        gen_hs_front_counter(),
        gen_hs_nurse_counter(),
        gen_ht_genkan_step(),
        gen_ht_luggage_rack(),
        gen_ht_bamboo_fence(),
        gen_ht_guest_futon(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
