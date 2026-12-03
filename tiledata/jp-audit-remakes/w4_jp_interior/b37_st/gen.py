#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior / b37_st.

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-st-long-seat.png     (48x32, 3x2) - Commuter train 7-person navy long seat (north wall)
  2. jp-ogv2-in-st-priority-seat.png (48x32, 3x2) - Commuter train 7-person orange priority seat (north wall)
  3. jp-ogv2-in-sx-class-plate.png   (16x32, 1x2) - Projecting white classroom plate on steel arm (no text)
  4. jp-ogv2-in-sx-hydrant-box.png   (16x32, 1x2) - Red steel corridor hydrant box with domed beacon lamp (no text)
  5. jp-ogv2-in-sx-pa-speaker.png    (16x32, 1x2) - High wall-mounted wooden classroom PA speaker with cream cloth grille
  6. jp-ogv2-in-toilet-handwash.png  (16x16, 1x1) - Compact wall-hung porcelain handwash basin with chrome faucet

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
        """Paint ground/wall contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1 & 2. Commuter Train 7-Person Long Seat & Priority Seat (48x32, 3x2)
#        - North-wall backed, south-facing, 7 bucket cushions (x=3..43)
#        - Bright 3/4 horizontal seat pan, stainless sleeve partitions (x=0..2, 44..46)
#        - Recessed under-seat heater grilles (y=24..29)
# =============================================================================
def _draw_commuter_long_seat(filename: str, priority: bool = False) -> Path:
    c = Canvas(48, 32)
    steel, kuro, cw, white = R["steel"], R["kuro"], R["coolwhite"], R["white"]

    if not priority:
        # Royal navy/indigo commuter moquette ("남색 천") with bright sunlit seat pan
        uph_seam_deep = R["navy"][0]
        uph_seam_mid = R["navy"][1]
        uph_back_dark = R["navy"][1]
        uph_back_mid = R["navy"][2]
        uph_back_lit = R["navy"][3]
        uph_back_hi = R["blue"][3]
        uph_back_fleck = R["navy"][4]
        # Bright horizontal seat pan ("앉는 판 윗면이 밝다")
        uph_top_tuck = R["navy"][2]
        uph_top_shd = R["navy"][3]
        uph_top_mid = R["navy"][4]
        uph_top_lit = R["blue"][4]
        uph_top_hi = R["navy"][5]
        uph_top_spec = R["blue"][5]
        uph_nose_dark = R["navy"][1]
    else:
        # Warm tangerine/amber priority-seat moquette ("좌석 천만 주황")
        uph_seam_deep = R["brick"][1]
        uph_seam_mid = R["orange"][0]
        uph_back_dark = R["orange"][1]
        uph_back_mid = R["orange"][2]
        uph_back_lit = R["orange"][3]
        uph_back_hi = R["rooftile"][4]
        uph_back_fleck = R["orange"][4]
        # Bright horizontal seat pan ("앉는 판 윗면이 밝다")
        uph_top_tuck = R["orange"][2]
        uph_top_shd = R["orange"][3]
        uph_top_mid = R["orange"][4]
        uph_top_lit = R["rooftile"][5]
        uph_top_hi = R["orange"][5]
        uph_top_spec = R["yellow"][5]
        uph_nose_dark = R["orange"][1]

    # --- 1) Grounded floor contact shadow (bottom y=30..31 & right x=47) ---
    for x in range(1, 48):
        c.shadow(x, 30, inner=(2 <= x <= 46))
    for x in range(2, 47):
        c.shadow(x, 31, inner=False)
    for y in range(15, 30):
        c.shadow(47, y, inner=(17 <= y <= 28))

    # --- 2) North-wall brushed aluminum window-sill & mounting rail (y=2..3, x=2..44) ---
    c.hline(2, 44, 2, steel[1])
    for x in range(2, 45):
        if x < 18:
            col = steel[6] if (x % 6 == 4) else steel[5]
        elif x < 34:
            col = steel[5] if (x % 6 == 4) else steel[4]
        else:
            col = steel[4] if (x % 6 == 4) else steel[3]
        c.set(x, 3, col)

    # --- 3) 7 Ergonomic Bucket Cushions (x=3..43: seven 5px bays + six 1px seams) ---
    seams = {8, 14, 20, 26, 32, 38}

    # 3a) 3/4 Top Thickness of Padded Backrest (y=4..5, x=3..43)
    for x in range(3, 44):
        if x in seams:
            c.set(x, 4, uph_seam_mid)
            c.set(x, 5, uph_back_dark)
            continue
        dx = (x - 3) % 6  # 0..4 within each 5px seat bay
        lit_zone = x < 28
        if dx in (0, 4):
            c.set(x, 4, uph_back_mid)
            c.set(x, 5, uph_back_lit if lit_zone else uph_back_mid)
        else:
            c.set(x, 4, uph_back_lit if lit_zone else uph_back_mid)
            c.set(x, 5, uph_top_mid if (lit_zone and dx in (1, 2)) else uph_back_fleck)

    # 3b) Contoured Vertical/Sloped Backrest Face (y=6..13, x=3..43)
    for y in range(6, 14):
        for x in range(3, 44):
            if x in seams:
                c.set(x, y, uph_seam_deep if y >= 10 else uph_seam_mid)
                continue
            dx = (x - 3) % 6  # 0..4 within 5px bay
            global_lit = 1 if x < 18 else (0 if x < 34 else -1)

            if y == 13:
                # Deep rear tuck crease where backrest meets horizontal seat pan
                c.set(x, y, uph_seam_deep if dx in (0, 4) else uph_seam_mid)
            elif y == 9:
                # Subtle horizontal shoulder/lumbar stitch groove across each bucket back
                c.set(x, y, uph_back_dark if dx in (0, 4) else uph_back_mid)
            elif y in (6, 7, 8):
                # Upper headrest pad with woven commuter moquette micro-pattern
                if dx == 0:
                    col = uph_back_lit if global_lit >= 0 else uph_back_mid
                elif dx == 4:
                    col = uph_back_dark
                elif y == 7 and dx in (1, 3) and ((x + y) % 2 == 0):
                    col = uph_back_fleck if global_lit >= 0 else uph_back_lit
                else:
                    col = uph_back_hi if (global_lit > 0 and dx in (1, 2) and y == 6) else (
                        uph_back_lit if global_lit >= 0 else uph_back_mid
                    )
                c.set(x, y, col)
            else:
                # y=10..12: sculpted lumbar cushion bolster
                if dx == 0:
                    col = uph_back_mid if y == 12 else uph_back_lit
                elif dx == 4:
                    col = uph_seam_mid if y == 12 else uph_back_dark
                elif y == 10 and dx in (1, 2):
                    col = uph_back_fleck if global_lit >= 0 else uph_back_lit
                elif y == 12:
                    col = uph_back_dark if global_lit < 0 else uph_back_mid
                else:
                    col = uph_back_lit if global_lit >= 0 else uph_back_mid
                c.set(x, y, col)

    # 3c) Bright 3/4 Horizontal Seat Cushion Top Plane ("앉는 판 윗면이 밝다", y=14..21, x=3..43)
    for y in range(14, 22):
        for x in range(3, 44):
            if x in seams:
                # Sculpted seat-pan channel seam (brighter on horizontal plane than vertical seam, still crisp!)
                if y == 14:
                    c.set(x, y, uph_seam_mid)
                elif y in (20, 21):
                    c.set(x, y, uph_back_mid)
                else:
                    c.set(x, y, uph_top_tuck if x < 30 else uph_back_mid)
                continue

            dx = (x - 3) % 6  # 0..4 within 5px bucket cushion
            global_lit = 1 if x < 20 else (0 if x < 35 else -1)

            if y == 14:
                # Transition out of rear tuck crease onto sunlit horizontal seat pan
                c.set(x, y, uph_top_shd if dx in (1, 2, 3) else uph_top_tuck)
            elif y in (15, 16, 17, 18, 19):
                # Plush sunlit horizontal seat pan with raised side thigh-bolsters & woven texture
                if dx == 0:
                    # Left thigh bolster catches top-left light
                    col = uph_top_hi if (y in (16, 17, 18) and global_lit >= 0) else uph_top_mid
                elif dx == 4:
                    # Right thigh bolster inner slope
                    col = uph_top_shd if global_lit < 0 else uph_top_mid
                else:
                    # Contoured seat center (dx=1,2,3) — bright, readable plush upholstery
                    weave = ((x + y) % 3 == 0)
                    if y in (16, 17) and dx == 1 and global_lit >= 0:
                        col = uph_top_hi
                    elif y == 18 and dx == 2:
                        # Subtle ergonomic seat dimple
                        col = uph_top_shd if global_lit < 0 else uph_top_mid
                    elif weave and global_lit >= 0:
                        col = uph_top_hi
                    else:
                        col = uph_top_lit if global_lit >= 0 else uph_top_mid
                c.set(x, y, col)
            elif y == 20:
                # Brightest sunlit front knee-roll crown across all 7 cushions!
                if dx in (1, 2) and global_lit >= 0:
                    col = uph_top_spec if (dx == 1 and global_lit > 0) else uph_top_hi
                elif dx == 4:
                    col = uph_top_mid
                else:
                    col = uph_top_hi if global_lit >= 0 else uph_top_lit
                c.set(x, y, col)
            else:
                # y=21: upper front curve of bullnose cushion roll
                c.set(x, y, uph_top_mid if dx != 4 else uph_top_shd)

    # Subtle 1px ambient shadow cast by left sleeve partition onto leftmost cushion edge (x=3)
    for y in range(6, 21):
        if y < 13:
            c.set(3, y, uph_back_dark)
        elif y >= 15:
            c.set(3, y, uph_top_shd)

    # 3d) Front Cushion Bullnose Overhang & Stainless Seat-Frame Apron (y=22..23, x=3..43)
    for x in range(3, 44):
        if x in seams:
            c.set(x, 22, uph_seam_deep)
        else:
            dx = (x - 3) % 6
            c.set(x, 22, uph_nose_dark if dx in (0, 4) else uph_back_mid)
        # Brushed stainless steel front trim rail under cushions (y=23)
        if x < 18:
            scol = steel[6] if (x % 6 == 5) else steel[5]
        elif x < 34:
            scol = steel[5] if (x % 6 == 5) else steel[4]
        else:
            scol = steel[4] if (x % 6 == 5) else steel[3]
        c.set(x, 23, scol)

    # --- 4) Recessed Under-Seat Kickplate & Commuter Heater Grilles (y=24..29, x=3..43) ---
    # Deep recessed overhang shadow at y=24
    c.hline(3, 43, 24, kuro[0])
    # Dark enameled steel kickplate body y=25..29
    for y in range(25, 30):
        for x in range(3, 44):
            if y == 29:
                c.set(x, y, kuro[1] if (x % 6 != 0) else steel[2])
            else:
                c.set(x, y, steel[2] if (y == 25 and x < 30) else kuro[2])

    # 3 Louvered Under-Seat Heater Grilles ("앞에 난방 그릴": x=5..15, x=18..28, x=31..41, y=25..28)
    for gx0, gx1 in [(5, 15), (18, 28), (31, 41)]:
        # Metallic heater frame bevel
        c.hline(gx0, gx1, 25, steel[4] if gx0 < 30 else steel[3])
        c.hline(gx0, gx1, 28, kuro[1])
        c.vline(gx0, 25, 28, steel[3])
        c.vline(gx1, 25, 28, steel[1])
        # Alternating vertical slotted louver vents inside grille (y=26..27)
        for gx in range(gx0 + 1, gx1):
            if (gx - gx0) % 2 == 1:
                # Deep louver slot
                c.set(gx, 26, kuro[0])
                c.set(gx, 27, R["cha"][1] if (gx - gx0 == 5) else kuro[0])
            else:
                # Brushed aluminum louver fin
                c.set(gx, 26, steel[4] if gx < 28 else steel[3])
                c.set(gx, 27, steel[3] if gx < 28 else steel[2])

    # --- 5) Both-End Brushed Stainless Steel Sleeve Partitions ("양 끝 스테인리스 소매 칸막이") ---
    # Left Sleeve Partition (x=0..2, y=2..29) with curved tubular handrail & recessed modesty panel
    c.set(1, 2, steel[3]); c.set(2, 2, steel[5])
    for y in range(3, 30):
        if y <= 11:
            # Upper flank beside backrest (x=0..2, slightly tapered top at y=3)
            c.set(0, y, steel[1] if y > 3 else CLEAR)
            c.set(1, y, white[6] if y in (4, 5) else steel[6] if y < 9 else steel[5])
            c.set(2, y, steel[4] if (y % 2 == 0) else cw[3])
        elif y in (12, 13):
            # Forward-sweeping elbow of curved stainless tubular grab rail
            c.set(0, y, steel[2])
            c.set(1, y, white[6])
            c.set(2, y, steel[6])
        elif y <= 22:
            # 3/4 Top & Side of Lower Armrest/Modesty Partition flanking bright seat pan
            c.set(0, y, steel[2] if y < 19 else steel[1])
            c.set(1, y, white[6] if y in (14, 15, 20) else steel[6])
            c.set(2, y, steel[5] if y < 19 else steel[4])
        elif y == 23:
            # Front knee-corner stainless pipe bend
            c.set(0, y, steel[1])
            c.set(1, y, steel[5])
            c.set(2, y, steel[4])
        else:
            # Lower stainless leg & floor bracket (y=24..29)
            c.set(0, y, kuro[1])
            c.set(1, y, steel[4] if y < 28 else steel[3])
            c.set(2, y, steel[2] if y < 29 else kuro[1])

    # Right Sleeve Partition (x=44..46, y=2..29) — 3/4 view shows sunlit inner-top rim at x=44..45!
    c.set(44, 2, steel[4]); c.set(45, 2, steel[2])
    for y in range(3, 30):
        if y <= 11:
            # Upper flank beside backrest
            c.set(44, y, steel[3] if (y % 2 == 0) else cw[2])
            c.set(45, y, steel[5] if y < 8 else steel[4])
            c.set(46, y, steel[1] if y > 3 else CLEAR)
        elif y in (12, 13):
            # Forward-sweeping stainless pipe elbow catching top-left light
            c.set(44, y, steel[6])
            c.set(45, y, steel[5])
            c.set(46, y, steel[1])
        elif y <= 22:
            # 3/4 Top rim of right stainless sleeve partition
            c.set(44, y, white[6] if y in (14, 15) else steel[5])
            c.set(45, y, steel[4] if y < 20 else steel[3])
            c.set(46, y, steel[1] if y < 20 else steel[0])
        elif y == 23:
            c.set(44, y, steel[4])
            c.set(45, y, steel[3])
            c.set(46, y, steel[0])
        else:
            # Lower leg & floor bracket (y=24..29)
            c.set(44, y, steel[2] if y < 29 else kuro[1])
            c.set(45, y, steel[3] if y < 28 else steel[2])
            c.set(46, y, kuro[0])

    return c.save(filename)


def gen_st_long_seat() -> Path:
    return _draw_commuter_long_seat("jp-ogv2-in-st-long-seat.png", priority=False)


def gen_st_priority_seat() -> Path:
    return _draw_commuter_long_seat("jp-ogv2-in-st-priority-seat.png", priority=True)


# =============================================================================
# 3. jp-ogv2-in-sx-class-plate.png (16x32, 1x2)
#    Projecting White Classroom Plate on Steel Bracket Arm (Above Door, No Text)
# =============================================================================
def gen_sx_class_plate() -> Path:
    c = Canvas(16, 32)
    steel, kuro, white, cw = R["steel"], R["kuro"], R["white"], R["coolwhite"]

    # --- 1) Wall-Mounted Steel Bracket Flange & Projecting Arm ("쇠 팔", y=2..8) ---
    # Wall shadow behind steel flange & projecting sign (shifted bottom-right)
    for y in range(3, 6):
        c.shadow(11, y, inner=False)
    for y in range(10, 22):
        c.shadow(14, y, inner=(11 <= y <= 20))
    for x in range(3, 15):
        c.shadow(x, 22, inner=(3 <= x <= 13))
    for x in range(4, 14):
        c.shadow(x, 23, inner=False)

    # Steel wall baseplate bolted above the classroom door (x=5..10, y=2..5)
    c.hline(5, 10, 2, steel[2])
    c.hline(6, 9, 2, steel[4])
    for y in range(3, 6):
        for x in range(5, 11):
            if x == 5:
                c.set(x, y, steel[4] if y == 3 else steel[3])
            elif x == 10:
                c.set(x, y, steel[1])
            elif y == 5:
                c.set(x, y, steel[2])
            else:
                c.set(x, y, steel[5] if (x + y < 10) else steel[4])
    # Two crisp mounting bolt heads on the wall flange
    c.set(6, 4, white[6]); c.set(9, 4, steel[2])

    # Projecting steel arm ("튀어나온 쇠 팔", x=7..8, y=5..8) + clamp saddle on plate top
    c.set(6, 6, steel[2]); c.set(9, 6, kuro[1])
    for y in range(5, 9):
        c.set(7, y, white[6] if y in (6, 7) else steel[5])
        c.set(8, y, steel[3] if y < 8 else steel[2])
        if y in (6, 7):
            c.shadow(9, y, inner=True)

    # --- 2) 3/4 Top Thickness of Projecting Sign Plate ("판 윗면(두께)", y=8..11, x=2..13) ---
    # Rear-top silver frame edge (y=8)
    c.hline(2, 13, 8, cw[1])
    c.set(2, 8, steel[2]); c.set(13, 8, steel[1])
    # Steel bracket saddle gripping center-top of sign box (x=5..10, y=8..9)
    c.hline(5, 10, 8, steel[4])
    c.set(6, 8, steel[6]); c.set(9, 8, steel[2])

    # Obliquely visible bright top thickness of the white plate (y=9..10, x=2..13)
    for y in (9, 10):
        c.set(2, y, steel[4] if y == 9 else cw[3])
        c.set(13, y, steel[2])
        for x in range(3, 13):
            if y == 9 and 6 <= x <= 9:
                # Steel bracket collar clamp on top plane
                c.set(x, y, steel[5] if x <= 7 else steel[3])
            elif y == 9 and x == 10:
                c.set(x, y, cw[3])  # subtle cast shadow of clamp collar
            else:
                c.set(x, y, white[6] if x < 9 else (white[5] if x < 11 else cw[4]))

    # Front-top silver bezel edge separating top face from vertical front face (y=11, x=2..13)
    for x in range(2, 14):
        if x == 2:
            c.set(x, 11, cw[3])
        elif x == 13:
            c.set(x, 11, steel[2])
        else:
            c.set(x, 11, cw[4] if x < 9 else cw[3])

    # --- 3) Vertical Front Face with Thin Grey Rim & Zero Text ("가는 회색 테뿐 글자 없음", y=12..20) ---
    for y in range(12, 21):
        for x in range(2, 14):
            # Outer thin metallic-grey frame
            if x == 2:
                c.set(x, y, cw[2] if y < 18 else cw[1])
            elif x == 13:
                c.set(x, y, steel[2] if y < 16 else steel[1])
            elif y == 20:
                c.set(x, y, steel[2] if x < 8 else steel[1])
            else:
                # Clean glossy white acrylic front face (x=3..12, y=12..19)
                # Subtle diagonal acrylic gloss sheen (top-left lit, zero text!)
                d = x + y
                if d <= 18 or (21 <= d <= 22):
                    col = white[6]
                elif d <= 26:
                    col = white[5]
                else:
                    col = cw[4] if d <= 29 else white[4]
                c.set(x, y, col)

    # Delicate thin light-grey inner border rule ("가는 회색 테", x=4..11, y=14..18 — no letters inside!)
    c.hline(4, 11, 14, cw[3])
    c.hline(4, 11, 18, white[2])
    c.vline(4, 14, 18, cw[3])
    c.vline(11, 14, 18, white[2])
    c.set(4, 14, cw[4])

    # --- 4) Shaded Underside Rim of Projecting Plate (y=21, x=2..13) ---
    c.hline(2, 13, 21, steel[1])
    c.set(2, 21, steel[2]); c.set(13, 21, kuro[1])

    return c.save("jp-ogv2-in-sx-class-plate.png")


# =============================================================================
# 4. jp-ogv2-in-sx-hydrant-box.png (16x32, 1x2)
#    Red Steel Corridor Indoor Hydrant Box + Top Round Red Beacon Lamp (No Text)
# =============================================================================
def gen_sx_hydrant_box() -> Path:
    c = Canvas(16, 32)
    red, maple, aka, org = R["red"], R["maple"], R["aka"], R["orange"]
    steel, kuro, white = R["steel"], R["kuro"], R["white"]

    # --- 1) Wall/Corridor Cast Shadow ("아래 그늘", y=29..30 & right x=14) ---
    for y in range(8, 29):
        c.shadow(14, y, inner=(9 <= y <= 27))
    for x in range(3, 15):
        c.shadow(x, 29, inner=(3 <= x <= 13))
    for x in range(4, 14):
        c.shadow(x, 30, inner=False)

    # --- 2) Round Domed Red Indicator Lamp on Top ("함 위 둥근 빨간 표시등", x=5..10, y=2..6) ---
    # Crown of round ruby beacon lens (y=2..4)
    c.set(6, 2, red[2]); c.set(7, 2, red[4]); c.set(8, 2, red[3]); c.set(9, 2, maple[2])
    c.set(5, 3, red[2]); c.set(6, 3, white[6]); c.set(7, 3, org[5]); c.set(8, 3, red[4]); c.set(9, 3, red[3]); c.set(10, 3, maple[1])
    c.set(5, 4, maple[2]); c.set(6, 4, red[4]); c.set(7, 4, red[5]); c.set(8, 4, red[3]); c.set(9, 4, red[2]); c.set(10, 4, maple[1])
    # Brushed chrome/steel lamp mounting collar sitting on top of cabinet (y=5..6, x=6..9)
    c.set(6, 5, steel[5]); c.set(7, 5, steel[6]); c.set(8, 5, steel[4]); c.set(9, 5, steel[2])
    c.set(6, 6, steel[4]); c.set(7, 6, steel[5]); c.set(8, 6, steel[3]); c.set(9, 6, steel[1])

    # --- 3) 3/4 Top Plane of Thick Red Steel Cabinet ("두께가 보이는 철제 함 · 윗면 밝은 테", y=6..11, x=2..13) ---
    for y in range(6, 12):
        for x in range(2, 14):
            # Keep the lamp collar intact at y=6, x=6..9
            if y == 6 and 6 <= x <= 9:
                continue
            if y == 6 and x in (2, 13):
                continue  # slight 1px rear bevel corner
            if y == 6:
                c.set(x, y, red[1] if x < 10 else maple[1])
            elif x == 2:
                c.set(x, y, red[3] if y >= 9 else red[2])
            elif x == 13:
                c.set(x, y, maple[1] if y < 10 else maple[0])
            elif y == 11:
                # Crisp bright front-top enameled rim ("윗면 밝은 테")!
                c.set(x, y, red[5] if x < 8 else (aka[5] if x < 11 else red[4]))
            else:
                # Sunlit 3/4 top depth of red steel cabinet (y=7..10)
                if y == 7 and x in (9, 10):
                    col = red[2]  # cast shadow of beacon collar onto top steel deck
                elif x + y < 16:
                    col = red[4] if y < 10 else red[5]
                elif x > 10:
                    col = red[3] if y == 10 else red[2]
                else:
                    col = red[4]
                c.set(x, y, col)
    # Extra specular glint at front-left steel corner of top rim
    c.set(3, 11, aka[6])
    c.set(4, 11, red[5])

    # --- 4) Front Enameled Steel Cabinet, Inset Door Frame & Chrome Handle (y=12..28, x=2..13) ---
    for y in range(12, 29):
        for x in range(2, 14):
            if y == 28:
                # Dark shaded underside thickness of steel cabinet ("아래 그늘")
                c.set(x, y, maple[0] if x > 2 else red[0])
                continue
            if x == 2:
                c.set(x, y, red[2] if y < 22 else maple[2])
            elif x == 13:
                c.set(x, y, maple[0])
            elif y == 12:
                # Upper cabinet faceplate flange below bright top rim
                c.set(x, y, red[3] if x < 10 else red[2])
            elif y == 27:
                # Lower cabinet faceplate flange
                c.set(x, y, red[2] if x < 9 else maple[2])
            elif x == 3:
                # Left outer faceplate stile (catches light)
                c.set(x, y, red[3] if y < 22 else red[2])
            elif x == 12:
                # Right outer faceplate stile
                c.set(x, y, red[1] if y < 20 else maple[1])
            elif y == 13:
                # Recessed front door top seam ("앞문 테두리")
                c.set(x, y, maple[1] if x < 11 else maple[0])
            elif y == 26:
                # Recessed front door bottom seam + subtle lower lip highlight at y=27
                c.set(x, y, maple[0])
            elif x == 4:
                # Left door hinge seam
                c.set(x, y, maple[1])
            elif x == 11:
                # Right door latch seam
                c.set(x, y, maple[0])
            else:
                # Glossy crimson baked-enamel front door panel (x=5..10, y=14..25) — NO TEXT!
                d = x + y
                if y == 14 and x < 9:
                    col = red[4]  # sunlit door top bevel
                elif 21 <= d <= 23 and x <= 8:
                    col = red[4]  # subtle diagonal baked-enamel gloss band
                elif d <= 27:
                    col = red[3]
                elif d <= 31:
                    col = red[2]
                else:
                    col = maple[3]
                c.set(x, y, col)

    # Two brushed-steel hinge knuckles on left door seam (x=4, y=15..16 & y=23..24)
    c.set(4, 15, steel[5]); c.set(4, 16, steel[3])
    c.set(4, 23, steel[4]); c.set(4, 24, steel[2])

    # Recessed Brushed Chrome Flush Pull Handle ("손잡이", x=9..10, y=17..22)
    c.set(9, 17, steel[4]); c.set(10, 17, steel[2])
    for hy in range(18, 22):
        c.set(9, hy, white[6] if hy == 18 else steel[6] if hy == 19 else steel[5])
        c.set(10, hy, kuro[1] if hy in (19, 20) else steel[2])  # recessed finger pocket!
    c.set(9, 22, steel[3]); c.set(10, 22, maple[1])

    return c.save("jp-ogv2-in-sx-hydrant-box.png")


# =============================================================================
# 5. jp-ogv2-in-sx-pa-speaker.png (16x32, 1x2)
#    High Wall-Mounted Wooden Classroom PA Speaker with Coarse Cream Grille
# =============================================================================
def gen_sx_pa_speaker() -> Path:
    c = Canvas(16, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    cream, kinari, straw = R["cream"], R["kinari"], R["straw"]
    steel = R["steel"]

    # --- 1) High-Wall Drop Shadow ("아래 면 그늘", y=21..22 & right x=14) ---
    # Leaves y=23..31 transparent so it mounts high on the classroom front wall!
    for y in range(5, 21):
        c.shadow(14, y, inner=(6 <= y <= 19))
    for x in range(3, 15):
        c.shadow(x, 21, inner=(3 <= x <= 13))
    for x in range(4, 14):
        c.shadow(x, 22, inner=False)

    # --- 2) 3/4 Top Plane of Wooden Speaker Cabinet ("위에서 두께 보이는 윗면", y=3..8, x=2..13) ---
    # Rear wall-contact edge + tiny steel wall-mount tabs at x=4, 11
    c.hline(2, 13, 3, wood[2])
    c.set(2, 3, wood[1]); c.set(13, 3, wood[0])
    c.set(4, 3, steel[4]); c.set(11, 3, steel[3])

    # Sunlit varnished wood top board (y=4..7, x=2..13) with wood grain & mitered joints
    for y in range(4, 8):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, wood[3] if y >= 6 else wood[2])
            elif x == 13:
                c.set(x, y, wood[1] if y < 6 else wood[0])
            elif x in (3, 12) and (y - 3 == (x - 2 if x == 3 else 13 - x)):
                # Subtle mitered corner join on wooden cabinet top
                c.set(x, y, cedar[3] if x == 3 else wood[3])
            else:
                # Warm horizontal cedar/walnut grain (top-left sunlit)
                if y == 7 and x < 10:
                    col = cedar[6] if (x % 3 != 0) else cedar[5]
                elif y == 6:
                    col = cedar[5] if (x < 9 and x % 4 != 1) else cedar[4]
                elif y == 5:
                    col = cedar[5] if x < 7 else (cedar[4] if x < 11 else wood[4])
                else:
                    col = cedar[4] if x < 8 else wood[4]
                c.set(x, y, col)

    # Crisp sunlit front-top wooden bevel lip (y=8, x=2..13)
    for x in range(2, 14):
        if x == 2:
            c.set(x, 8, cedar[4])
        elif x == 13:
            c.set(x, 8, wood[2])
        else:
            c.set(x, 8, cha[7] if x < 7 else (cedar[6] if x < 11 else cedar[5]))

    # --- 3) Wooden Front Frame & Coarse Cream Cloth Grille ("성긴 크림색 천 그릴", y=9..19, x=2..13) ---
    for y in range(9, 20):
        for x in range(2, 14):
            # Left wooden frame stile (x=2..3)
            if x == 2:
                c.set(x, y, wood[2] if y < 15 else wood[1])
                continue
            if x == 3:
                c.set(x, y, cedar[4] if (y % 3 != 0 and y < 18) else wood[4])
                continue
            # Right wooden frame stile (x=12..13)
            if x == 12:
                c.set(x, y, wood[3] if y < 16 else wood[2])
                continue
            if x == 13:
                c.set(x, y, wood[0] if y < 17 else dw[1])
                continue
            # Upper wooden frame rail (y=9)
            if y == 9:
                c.set(x, y, wood[3] if x < 9 else wood[2])
                continue
            # Lower wooden frame rail (y=18..19)
            if y == 18:
                c.set(x, y, cedar[4] if x < 9 else wood[4])
                continue
            if y == 19:
                c.set(x, y, wood[2] if x < 9 else wood[1])
                continue

            # Inside recessed acoustic baffle (x=4..11, y=10..17):
            # Coarse retro cream cloth weave + subtle circular speaker cone silhouette behind mesh!
            dx = x - 7.5
            dy = y - 13.8
            in_cone = (dx * dx + dy * dy) <= 6.2
            in_dustcap = (dx * dx + dy * dy) <= 1.2
            is_warp = ((x + y) % 2 == 0)

            if y == 10 or x == 4:
                # Crisp recessed shadow cast by wooden frame onto cloth baffle!
                if y == 10 and x == 4:
                    col = straw[1]
                elif y == 10:
                    col = cream[2] if is_warp else straw[1]
                else:
                    col = cream[3] if is_warp else cream[2]
            elif in_dustcap:
                # Center speaker dust-cap faintly darkening the coarse mesh pores
                col = cream[4] if is_warp else straw[1]
            elif in_cone:
                # Round paper woofer cone faintly visible through coarse cream weave
                col = cream[5] if is_warp else straw[2]
            else:
                # Bright sunlit outer cream acoustic basket-weave cloth
                if x + y < 20:
                    col = cream[6] if is_warp else cream[3]
                else:
                    col = cream[5] if is_warp else kinari[2]
            c.set(x, y, col)

    # Tiny brushed-silver emblem pin on bottom wooden frame rail (x=7..8, y=18 — zero text!)
    c.set(7, 18, steel[6])
    c.set(8, 18, steel[4])

    # --- 4) Dark Shaded Wooden Underside ("아래 면 그늘", y=20, x=2..13) ---
    c.hline(2, 13, 20, dw[1])
    c.set(2, 20, wood[0]); c.set(13, 20, dw[0])

    return c.save("jp-ogv2-in-sx-pa-speaker.png")


# =============================================================================
# 6. jp-ogv2-in-toilet-handwash.png (16x16, 1x1)
#    Compact Wall-Hung Glazed Porcelain Handwash Basin with Chrome Faucet
# =============================================================================
def gen_toilet_handwash() -> Path:
    c = Canvas(16, 16)
    white, cw = R["white"], R["coolwhite"]
    steel, kuro = R["steel"], R["kuro"]
    glass, tile = R["glass"], R["tile"]

    # --- 1) Wall Cast Shadow beneath & right of compact wall-hung basin ---
    for y in range(6, 13):
        c.shadow(14, y, inner=(7 <= y <= 11))
    for x in range(4, 13):
        c.shadow(x, 14, inner=(5 <= x <= 11))
    for x in range(5, 12):
        c.shadow(x, 15, inner=False)
    c.shadow(3, 12, inner=False)
    c.shadow(13, 12, inner=True)

    # --- 2) Compact Chrome Wall/Deck Water Faucet ("수전 포함", x=5..10, y=1..5) ---
    # Classic Japanese school/restroom T-bar chrome tap & curved spout (matching legacy silhouette)
    c.set(6, 1, steel[3]); c.set(7, 1, white[6]); c.set(8, 1, steel[5]); c.set(9, 1, steel[2])
    # Cross handle bar (y=2, x=5..10)
    c.set(5, 2, steel[5]); c.set(6, 2, white[6]); c.set(7, 2, steel[6])
    c.set(8, 2, steel[4]); c.set(9, 2, steel[5]); c.set(10, 2, steel[2])
    # Vertical chrome stem & forward-curved spout nozzle (y=3..5)
    c.set(7, 3, white[6]); c.set(8, 3, steel[4]); c.set(9, 3, steel[1])
    c.set(6, 4, steel[3]); c.set(7, 4, steel[6]); c.set(8, 4, steel[5]); c.set(9, 4, steel[2])

    # --- 3) 3/4 Porcelain Basin Top Rim, Backsplash & Recessed Concave Bowl (y=5..10, x=2..13) ---
    # Rear porcelain backsplash ledge bolted against bathroom wall (y=5, x=3..12)
    c.hline(3, 12, 5, cw[2])
    c.hline(4, 11, 5, white[6])
    # Chrome faucet escutcheon collar mounted on rear porcelain ledge (x=6..9, y=5)
    c.set(6, 5, steel[4]); c.set(7, 5, steel[5]); c.set(8, 5, steel[3]); c.set(9, 5, cw[2])
    # Tiny spout tip overhanging basin bowl at (7, 6)
    # Outer porcelain top deck & rounded D-shaped rim (y=6..10, x=2..13)
    for y in range(6, 11):
        for x in range(2, 14):
            if y == 6 and x in (2, 13):
                c.set(x, y, cw[1] if x == 2 else cw[0])
                continue
            if y == 10 and x in (2, 13):
                c.set(x, y, cw[1] if x == 2 else cw[0])
                continue
            # Outer side contours of glazed porcelain rim
            if x == 2:
                c.set(x, y, cw[3] if y < 9 else cw[2])
            elif x == 13:
                c.set(x, y, cw[0])
            elif y == 6:
                # Sunlit rear porcelain deck
                c.set(x, y, white[6] if x < 10 else white[5])
            elif y == 10:
                # Bright sunlit front porcelain rim lip!
                c.set(x, y, white[6] if x < 10 else cw[5])
            elif x in (3, 12):
                # Left & right thick glazed porcelain rim walls
                c.set(x, y, white[6] if x == 3 else white[5])
            else:
                # Recessed concave glazed basin bowl (x=4..11, y=7..9)!
                if y == 7:
                    # Inner back wall of bowl shaded under overhang + cool ceramic reflection
                    col = cw[2] if x in (4, 11) else (tile[5] if x in (6, 7, 8) else cw[3])
                elif y == 8:
                    # Concave basin floor with cool aqua-white glaze sheen
                    if x in (4, 11):
                        col = cw[3]
                    elif x in (5, 6):
                        col = glass[6]  # crisp wet porcelain reflection!
                    elif x in (7, 8):
                        col = tile[6]
                    else:
                        col = cw[4]
                else:
                    # y=9: lower bowl curve + chrome drain strainer at center (x=7..8)
                    if x == 7:
                        col = steel[2]  # chrome drain hole!
                    elif x == 8:
                        col = steel[4]  # drain rim glint
                    elif x in (4, 11):
                        col = cw[4]
                    else:
                        col = cw[5] if x < 7 else cw[4]
                c.set(x, y, col)

    # Faucet nozzle tip & crisp water-drop glint at (7, 6)
    c.set(7, 6, white[6])
    c.set(8, 6, steel[4])

    # --- 4) Sculpted Porcelain Front Apron & Chrome Under-Trap (y=11..13) ---
    # y=11: Curved front porcelain apron (x=2..13)
    c.set(2, 11, cw[1]); c.set(13, 11, cw[0])
    for x in range(3, 13):
        c.set(x, 11, white[5] if x < 8 else (cw[4] if x < 11 else cw[2]))

    # y=12: Tapered lower porcelain belly (x=3..12)
    c.set(3, 12, cw[1]); c.set(12, 12, cw[0])
    for x in range(4, 12):
        c.set(x, 12, cw[3] if x < 8 else cw[2])

    # y=13: Porcelain under-bowl collar + compact chrome wall P-trap pipe (x=5..10)
    c.set(5, 13, cw[0]); c.set(6, 13, cw[1])
    c.set(7, 13, steel[5])   # gleaming chrome trap pipe!
    c.set(8, 13, steel[3])
    c.set(9, 13, cw[1]); c.set(10, 13, kuro[1])

    return c.save("jp-ogv2-in-toilet-handwash.png")


def main() -> None:
    outputs = [
        gen_st_long_seat(),
        gen_st_priority_seat(),
        gen_sx_class_plate(),
        gen_sx_hydrant_box(),
        gen_sx_pa_speaker(),
        gen_toilet_handwash(),
    ]
    for p in outputs:
        print(f"Generated: {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
