#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor/b07_prop-nakamise.

Generates 6 Gold-standard 3/4 top-down RPG objects for `jp-city`:
  1. jp-ogv2-prop-nakamise-back-3.png (80x96, 5x6) - Asakusa Nakamise shop stall variant 3
  2. jp-ogv2-prop-nobori-aka.png      (16x48, 1x3) - Crimson-red sidewalk nobori banner flag
  3. jp-ogv2-prop-nobori-midori.png   (16x48, 1x3) - Emerald-green sidewalk nobori banner flag
  4. jp-ogv2-prop-nobori-sora.png     (16x48, 1x3) - Sky-blue sidewalk nobori banner flag
  5. jp-ogv2-prop-planter.png         (32x16, 2x1) - Rectangular sidewalk stone/terracotta planter
  6. jp-ogv2-prop-pot.png             (16x32, 1x2) - Tall glazed ceramic potted ornamental shrub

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
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-prop-nakamise-back-3.png (80x96, 5x6)
#    Asakusa Nakamise temple-street shop stall variant 3
# =============================================================================
def gen_nakamise_back_3() -> Path:
    c = Canvas(80, 96)
    ibu, kaw, kuro = R["ibushi"], R["kawara"], R["kuro"]
    red, maple, aka = R["red"], R["maple"], R["aka"]
    wood, cedar, dw, fw, cha = R["wood"], R["cedar"], R["darkwood"], R["floorwood"], R["cha"]
    stone, pav, steel = R["stone"], R["pavement"], R["steel"]
    cream, white, cw = R["cream"], R["white"], R["coolwhite"]
    yel, org, pnk = R["yellow"], R["orange"], R["pink"]
    navy, blue, teal, grn, moss, straw = (
        R["navy"], R["blue"], R["teal"], R["green"], R["moss"], R["straw"]
    )

    # --- Ground Contact Shadow (bottom y=92..95 & right side x=76..79) ---
    for y in range(91, 95):
        for x in range(4, 79):
            if y == 94 and (x < 7 or x > 77):
                continue
            c.shadow(x, y, inner=(y <= 93 and x <= 77))
    for y in range(38, 92):
        c.shadow(77, y, inner=True)
        if y >= 42:
            c.shadow(78, y, inner=(y >= 58))
        if y >= 62:
            c.shadow(79, y, inner=False)

    # =========================================================================
    # A. UPPER 3/4 IBUSHI-GIN TILED ROOF & CRISP ORNAMENTAL RIDGE (y=2..35)
    # =========================================================================
    # Horizontal noshi-gawara layered ridge beam (munagi, x=8..70, y=4..7)
    c.hline(8, 70, 3, kuro[1])
    for x in range(8, 71):
        seg = (x - 8) % 6
        lit = 1 if x < 34 else (0 if x < 56 else -1)
        if seg == 0:
            c.set(x, 4, ibu[3])
            c.set(x, 5, ibu[2])
            c.set(x, 6, ibu[1])
        else:
            c.set(x, 4, ibu[min(7, 6 + lit)])
            c.set(x, 5, ibu[max(3, 5 + lit)])
            c.set(x, 6, ibu[max(2, 3 + lit)])
        c.set(x, 7, kuro[0])  # crisp under-ridge cast shadow

    # Twin Onigawara demon-tile ridge finials (left x=3..8, right x=70..75, y=1..7)
    for ox, is_left in [(3, True), (70, False)]:
        b = 1 if is_left else 0
        # Rounded finial silhouette
        c.hline(ox + 1, ox + 4, 1, kuro[1])
        c.set(ox, 2, kuro[1]); c.set(ox + 5, 2, kuro[0])
        c.hline(ox + 1, ox + 4, 2, ibu[5 + b])
        for ry in range(3, 7):
            c.set(ox, ry, ibu[2 + b] if ry < 5 else kuro[1])
            c.set(ox + 5, ry, kuro[0])
            for dx in range(1, 5):
                c.set(ox + dx, ry, ibu[4 + b] if dx <= 2 and ry <= 4 else ibu[2 + b])
        # Gold temple-crest stud & sculpted demon-mask relief dots
        c.set(ox + 2, 3, yel[5]); c.set(ox + 3, 3, yel[4])
        c.set(ox + 1, 5, ibu[6]); c.set(ox + 4, 5, ibu[1])
        c.hline(ox, ox + 5, 7, kuro[0])

    # Sloped 3/4 Hon-gawara / Sangawara Tile Courses (y=8..32, x=2..76)
    # 6 horizontal tile courses, 4px wide vertical roll-and-pan rhythm
    weathered_light = {(14, 12), (15, 13), (26, 16), (46, 12), (58, 20), (22, 24)}
    weathered_dark = {(18, 16), (34, 20), (50, 16), (62, 24), (42, 28)}
    for y in range(8, 33):
        course = (y - 8) // 4
        cy = (y - 8) % 4  # 0..3 within each course
        for x in range(2, 77):
            # Left & right gable keraba bargeboards
            if x == 2:
                c.set(x, y, kuro[1])
                continue
            if x == 3:
                c.set(x, y, ibu[5] if cy < 3 else ibu[3])
                continue
            if x == 75:
                c.set(x, y, ibu[2] if cy < 3 else ibu[1])
                continue
            if x == 76:
                c.set(x, y, kuro[0])
                continue

            # Top-left to bottom-right illumination bias across roof plane
            lit_bias = 1 if (x * 2 + y) < 86 else (0 if (x * 2 + y) < 155 else -1)
            tx = (x - 4) % 4  # 0: roll crest, 1: roll right slope, 2: pan flat, 3: overlap seam
            tile_col = ((x - 4) // 4, course * 4 + 12)

            if cy == 3:
                # Horizontal course step lip + under-lip shadow
                if tx == 0:
                    col = ibu[max(2, 4 + lit_bias)]
                elif tx in (1, 2):
                    col = ibu[1] if lit_bias >= 0 else kuro[1]
                else:
                    col = kuro[0]
            elif tx == 0:
                # Sunlit cylindrical marugawara roll rib
                idx = min(6, max(3, (5 if cy == 0 else 4) + lit_bias))
                col = ibu[idx]
                if cy == 0 and lit_bias >= 0 and ((x // 4 + course) % 3 == 0):
                    col = ibu[6]
            elif tx == 1:
                idx = min(5, max(2, 3 + lit_bias + (1 if cy == 0 else 0)))
                col = ibu[idx]
            elif tx == 2:
                # Concave hiragawara pan channel (subtle cool kawara slate tint)
                if tile_col in weathered_light:
                    col = ibu[5] if cy < 2 else ibu[4]
                elif tile_col in weathered_dark:
                    col = kaw[1] if cy > 0 else kaw[2]
                else:
                    col = ibu[max(1, 2 + lit_bias)] if cy > 0 else kaw[max(2, 3 + lit_bias)]
            else:
                # Crisp vertical tile shadow channel
                col = ibu[1] if (cy == 0 and lit_bias > 0) else kuro[1]
            c.set(x, y, col)

    # Delicate weathered temple-street moss tufts near lower roof courses (y=26..32)
    moss_pts = [
        (13, 28, moss[3]), (14, 29, moss[4]), (15, 29, moss[2]), (14, 30, moss[3]),
        (33, 30, moss[3]), (34, 30, moss[4]), (35, 31, moss[2]),
        (57, 27, moss[3]), (58, 28, moss[4]), (59, 28, moss[2]),
    ]
    for mx, my, mc in moss_pts:
        c.set(mx, my, mc)

    # Nokisaki overhanging eave with round manju-gawara end tiles (y=33..35, x=1..77)
    c.hline(1, 77, 33, kuro[1])
    for x in range(1, 78):
        if x in (1, 77):
            c.set(x, 34, kuro[1] if x == 1 else kuro[0])
            c.set(x, 35, kuro[0])
            continue
        tx = (x - 4) % 4
        lit = x < 48
        if tx == 0:
            c.set(x, 33, ibu[6] if lit else ibu[5])
            c.set(x, 34, ibu[5] if lit else ibu[4])
        elif tx == 1:
            c.set(x, 33, ibu[4] if lit else ibu[3])
            c.set(x, 34, ibu[3] if lit else ibu[2])
        else:
            c.set(x, 33, kuro[1])
            c.set(x, 34, ibu[1])
        c.set(x, 35, kuro[0])

    # =========================================================================
    # B. UPPER TRANSOM, VERMILION BEAMS, & KIMONO SIGNBOARD (y=36..49)
    # =========================================================================
    # Deep eave shadow & vermilion kashiranuki tie-beam (y=36..38, x=3..75)
    c.hline(3, 75, 36, maple[0])
    c.hline(3, 75, 37, red[4])
    c.hline(48, 75, 37, red[3])
    c.hline(3, 75, 38, red[2])
    c.set(3, 37, maple[1]); c.set(3, 38, maple[0])
    c.set(75, 37, maple[0]); c.set(75, 38, maple[0])

    # Warm cream shikkui plaster backdrop on upper facade (x=7..71, y=39..49)
    for y in range(39, 50):
        for x in range(7, 72):
            if y == 39:
                c.set(x, y, cream[3])
            elif x < 28:
                c.set(x, y, cream[5] if (x + y) % 5 != 0 else cream[4])
            elif x > 52:
                c.set(x, y, cream[4] if (x + y) % 4 != 0 else cream[3])
            else:
                c.set(x, y, cream[4])

    # Upper Vermilion Outer Pillars (left x=3..6, right x=72..74, y=37..49)
    for y in range(37, 50):
        c.set(3, y, maple[0])
        c.set(4, y, red[4] if y > 37 else red[5])
        c.set(5, y, red[3])
        c.set(6, y, red[1])

        c.set(72, y, red[3])
        c.set(73, y, red[2])
        c.set(74, y, maple[0])

    # Gold kazari-kanagu bracket plates on upper vermilion beam
    for gx in (4, 28, 50, 72):
        c.set(gx, 37, yel[5]); c.set(gx + 1, 37, yel[3])
        c.set(gx, 38, yel[3]); c.set(gx + 1, 38, org[2])

    # Left & Right Cedar Lattice Transom Windows (muso-mado: x=8..21 and x=58..70, y=40..47)
    for wx0, wx1 in [(8, 21), (58, 70)]:
        c.rect(wx0, wx1_y0 := 40, wx1, 47, dw[1])
        # Cedar outer window frame + sill
        c.hline(wx0, wx1, 40, wood[2])
        c.hline(wx0 - 1, wx1 + 1, 48, cedar[5] if wx0 < 30 else cedar[4])
        c.vline(wx0, 40, 47, cedar[4])
        c.vline(wx1, 40, 47, wood[1])
        # Vertical cedar koushi slats with warm amber interior glow behind
        for x in range(wx0 + 1, wx1):
            is_slat = ((x - wx0) % 2 == 1)
            for y in range(41, 48):
                if y == 44:
                    c.set(x, y, wood[3] if is_slat else wood[2])  # mid horizontal rail
                elif is_slat:
                    c.set(x, y, cedar[4] if wx0 < 30 else cedar[3])
                else:
                    c.set(x, y, org[3] if y in (42, 43, 45) else dw[1])

    # Centered Lacquered Shop Signboard: 「きもの」 (x=24..55, y=38..49)
    c.rect(24, 38, 55, 49, dw[0])
    c.hline(25, 54, 39, cha[5])
    c.vline(25, 39, 48, cha[4])
    c.hline(25, 54, 48, cha[2])
    c.vline(54, 39, 48, cha[1])
    # Corner brass studs
    for sx, sy in [(25, 39), (54, 39), (25, 48), (54, 48)]:
        c.set(sx, sy, yel[4] if sx == 25 else yel[3])
    # Deep crimson urushi signboard interior (x=26..53, y=40..47)
    for y in range(40, 48):
        for x in range(26, 54):
            sh = (x + y * 2) % 9
            c.set(x, y, red[2] if sh in (0, 1) and x < 44 else maple[2] if y < 44 else maple[1])

    # Crisp 7x7 Hiragana Calligraphy: き (x=28..34), も (x=37..42), の (x=45..51), y=40..46
    glyphs = [
        # き (ki)
        (28, 40, [
            "..#....",
            "#####..",
            "..#....",
            "#####..",
            "...#...",
            ".#.....",
            "..###..",
        ]),
        # も (mo)
        (37, 40, [
            "..#....",
            ".####..",
            "..#....",
            ".####..",
            "..#..#.",
            "..#..#.",
            "...##..",
        ]),
        # の (no)
        (45, 40, [
            "..###..",
            ".#.#.#.",
            "#..#..#",
            "#..#..#",
            "#.#...#",
            ".#...#.",
            "....#..",
        ]),
    ]
    for gx, gy, rows in glyphs:
        # 1px dark drop-shadow first
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#" and gy + dy + 1 <= 47:
                    c.set(gx + dx + 1, gy + dy + 1, maple[0])
        # Bright white calligraphy strokes
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    c.set(gx + dx, gy + dy, white[6] if dy < 5 else cream[6])

    # =========================================================================
    # C. PROJECTING LOWER HISASHI TILED AWNING (y=50..56, x=1..77)
    # =========================================================================
    c.hline(2, 76, 50, wood[1])
    for x in range(2, 76, 4):
        c.set(x, 50, red[2])
    for y in range(51, 55):
        cy = y - 51
        for x in range(1, 78):
            if x in (1, 77):
                c.set(x, y, kuro[1] if x == 1 else kuro[0])
                continue
            tx = (x - 3) % 4
            lit = 1 if x < 36 else (0 if x < 60 else -1)
            if tx == 0:
                col = ibu[min(6, 5 + lit)] if cy < 3 else ibu[max(3, 4 + lit)]
            elif tx == 1:
                col = ibu[max(2, 4 + lit)] if cy < 2 else ibu[max(2, 3 + lit)]
            elif tx == 2:
                col = kaw[max(2, 3 + lit)] if cy == 0 else ibu[max(1, 2 + lit)]
            else:
                col = kuro[1] if cy < 3 else kuro[0]
            c.set(x, y, col)
    # Hisashi eave pearls (y=55) & under-awning cast shadow (y=56)
    for x in range(1, 78):
        tx = (x - 3) % 4
        c.set(x, 55, (ibu[5] if x < 50 else ibu[4]) if tx == 0 else (ibu[2] if tx == 1 else kuro[0]))
    c.hline(3, 75, 56, dw[0])

    # =========================================================================
    # D. OPEN GROUND-FLOOR NAKAMISE SHOP STALL (3 BAYS, y=57..91)
    # =========================================================================
    # Deep recessed shop interior backdrop across all 3 bays (x=7..71, y=57..89)
    c.rect(7, 57, 71, 89, dw[0])
    # Warm interior ceiling & back wall shelves (y=58..73)
    c.rect(7, 59, 71, 73, dw[1])
    c.hline(7, 71, 63, wood[2])
    c.hline(7, 71, 68, wood[2])

    # --- BAY 1 (Left, x=7..27): Kimono on Ikō Stand & Silk Textile Bolts ---
    # Back-shelf stacked silk fabric rolls (x=19..26, y=59..72)
    shelf_bolts = [
        (20, 60, navy[4], navy[2]), (23, 60, yel[5], yel[3]),
        (20, 65, teal[4], teal[2]), (23, 65, pnk[4], pnk[2]),
        (20, 70, grn[4], grn[2]),   (23, 70, org[4], org[2]),
    ]
    for bx, by, c_hi, c_lo in shelf_bolts:
        c.rect(bx, by, bx + 2, by + 1, c_hi)
        c.hline(bx, bx + 2, by + 2, c_lo)
        c.set(bx + 1, by + 1, white[5])  # paper wrapper band

    # Lacquered Ikō kimono display stand (x=8..19, y=59..74)
    c.hline(8, 19, 60, kuro[2])
    c.set(8, 60, yel[5]); c.set(19, 60, yel[4])  # gold rod end-caps
    # Draped festive sakura-vermilion silk kimono
    # Sleeves (tamoto, x=9..11 and x=16..18, y=61..68)
    for sy in range(61, 69):
        c.set(9, sy, red[4] if sy < 66 else pnk[4])
        c.set(10, sy, red[3] if sy < 67 else red[2])
        c.set(11, sy, red[2])
        c.set(16, sy, red[3])
        c.set(17, sy, red[2] if sy < 67 else pnk[3])
        c.set(18, sy, red[1])
    # Kimono body & white juban V-collar (x=12..15, y=61..74)
    for ky in range(61, 75):
        for kx in range(12, 16):
            c.set(kx, ky, red[4] if kx <= 13 else red[3])
    # Crisp white V-collar (eri)
    c.set(12, 61, white[6]); c.set(15, 61, white[5])
    c.set(13, 62, white[6]); c.set(14, 62, white[5])
    c.set(13, 63, white[5]); c.set(14, 63, red[2])
    # Gold brocade Obi sash + obijime cord (y=66..68, x=12..15)
    c.hline(12, 15, 66, yel[5])
    c.hline(12, 15, 67, org[4])
    c.set(13, 67, white[6]); c.set(14, 67, yel[5])  # obidome clasp
    c.hline(12, 15, 68, yel[3])
    # Delicate sakura blossom motifs on lower kimono skirt & sleeves
    for fx, fy in [(10, 64), (13, 70), (15, 72), (12, 73), (17, 65)]:
        c.set(fx, fy, pnk[5])
    c.set(14, 71, yel[4])

    # Slanted 3/4 Cedar Textile Display Counter (x=7..27, y=74..80)
    c.hline(7, 27, 74, wood[3])
    c.rect(7, 75, 27, 79, cedar[4])
    # 4 neat compartments of folded chirimen & tenugui cloths
    cloth_bins = [
        (8, 11, pnk[5], pnk[3], white[6]),
        (13, 16, navy[4], navy[2], white[5]),
        (18, 21, teal[4], teal[2], yel[5]),
        (23, 26, yel[5], org[3], red[4]),
    ]
    for x0, x1, hi, lo, dot in cloth_bins:
        for y in range(75, 80):
            for x in range(x0, x1 + 1):
                c.set(x, y, hi if y <= 76 else lo)
        c.set(x0 + 1, 76, dot)
        c.set(x0 + 2, 78, dot)
    # Wooden dividers & front counter lip
    for vx in (7, 12, 17, 22, 27):
        c.vline(vx, 74, 80, cedar[5] if vx < 20 else cedar[3])
    c.hline(7, 27, 80, cedar[6])
    c.hline(7, 27, 81, dw[0])

    # Lower cedar koushi wainscot under left counter (x=7..27, y=82..89)
    for y in range(82, 90):
        for x in range(7, 28):
            if y in (82, 89):
                c.set(x, y, wood[2])
            else:
                c.set(x, y, cedar[4] if (x % 2 == 1) else wood[1])

    # --- BAY 2 (Center Open Entrance, x=30..49): Hanging Red Lantern, Noren & Warm Depth ---
    # Warm interior lantern glow & wooden shop counter in back (x=31..48, y=58..77)
    for y in range(58, 78):
        for x in range(31, 49):
            dist = abs(x - 40) + abs(y - 66)
            if y >= 72:
                # Inner wooden service counter inside the shop
                c.set(x, y, cedar[5] if y == 72 else (fw[3] if y < 75 else fw[1]))
            elif dist < 8:
                c.set(x, y, cha[4] if (x + y) % 2 == 0 else fw[3])
            elif dist < 13:
                c.set(x, y, cha[2])
            else:
                c.set(x, y, dw[1])
    # Tiny lucky招き猫 (maneki-neko) & tea jar silhouette on inner counter (x=44..46, y=69..71)
    c.set(45, 69, white[6]); c.set(46, 69, red[4])
    c.set(45, 70, white[5]); c.set(46, 70, yel[4])
    c.set(45, 71, white[4]); c.set(46, 71, white[3])

    # Cedar noren rod & flanking Indigo Noren flaps (left x=30..34, right x=45..49, y=57..64)
    c.hline(30, 49, 57, cedar[5])
    for nx0 in (30, 45):
        for y in range(58, 65):
            for dx in range(5):
                x = nx0 + dx
                if dx == 0:
                    col = navy[4] if y < 64 else navy[5]
                elif dx == 4:
                    col = navy[0]
                elif y == 64:
                    col = white[4]
                else:
                    col = navy[3] if dx <= 2 else navy[2]
                c.set(x, y, col)
        # White diamond mon crest on each noren flap
        c.set(nx0 + 2, 60, white[6])
        c.set(nx0 + 1, 61, white[5]); c.set(nx0 + 3, 61, white[5])
        c.set(nx0 + 2, 62, white[4])

    # Iconic Hanging Asakusa Red Chochin Lantern (x=36..43, y=56..68)
    c.hline(38, 41, 56, kuro[2])
    c.set(39, 56, yel[4]); c.set(40, 56, kuro[4])
    c.hline(37, 42, 57, kuro[1])
    chochin_rows = [
        (58, 37, [red[2], red[4], org[4], yel[5], org[4], red[2]]),
        (59, 36, [red[1], red[3], org[4], yel[5], yel[5], org[4], red[3], red[1]]),
        (60, 36, [red[2], org[4], yel[5], maple[0], maple[0], yel[5], org[3], red[1]]),
        (61, 36, [red[2], org[4], yel[4], yel[5], maple[0], yel[4], org[3], red[1]]),
        (62, 36, [red[2], org[4], yel[5], maple[0], maple[0], yel[4], red[3], red[1]]),
        (63, 36, [red[1], red[3], org[4], yel[5], yel[4], org[3], red[2], maple[0]]),
        (64, 37, [red[1], red[3], org[3], org[4], red[3], red[1]]),
    ]
    for ly, lx0, cols in chochin_rows:
        for dx, col in enumerate(cols):
            c.set(lx0 + dx, ly, col)
    c.hline(38, 41, 65, kuro[1])
    c.set(39, 65, yel[4])
    # Swaying gold silk tassel beneath chochin
    c.set(39, 66, yel[5]); c.set(40, 66, yel[3])
    c.set(40, 67, org[4])

    # Stepped wooden shop floor (agari-kamachi) & stone tataki entranceway (x=30..49, y=78..91)
    for y in range(78, 83):
        for x in range(30, 50):
            if y == 78:
                c.set(x, y, cedar[6] if x < 44 else cedar[5])
            elif y == 82:
                c.set(x, y, dw[1])
            else:
                c.set(x, y, fw[4] if (x % 4 != 0) else fw[3])
    for y in range(83, 92):
        for x in range(30, 50):
            if y == 83:
                c.set(x, y, pav[1])
            elif 35 <= x <= 44 and 85 <= y <= 88:
                # Dressed granite kutsu-nugi-ishi stepping stone
                c.set(x, y, stone[5] if y == 85 else (stone[4] if y < 88 else stone[2]))
            else:
                c.set(x, y, pav[3] if ((x + y) % 3 == 0 and y > 84) else pav[2])

    # --- BAY 3 (Right, x=52..71): Wagasa Paper Umbrella & Folding Fan Display ---
    # Open 3/4 Traditional Janome Wagasa Umbrella (center (58, 64), radius ~5.5px, x=53..64, y=59..70)
    cx_u, cy_u = 58.5, 64.5
    for y in range(59, 71):
        for x in range(53, 65):
            dx = x - cx_u
            dy = (y - cy_u) * 1.08
            dist = math.hypot(dx, dy)
            if dist > 5.8:
                continue
            ang = math.atan2(dy, dx)
            sector = int((ang + math.pi) / (math.pi / 4)) % 8
            lit = (dx + dy) < 0
            if dist < 1.1:
                col = straw[5] if lit else kuro[2]  # bamboo hub cap (rokuro)
            elif 2.7 <= dist <= 3.6:
                # Classic white janome concentric ring!
                col = white[6] if lit else cw[4]
            elif dist >= 5.0:
                # Crisp dark-crimson/vermilion rim outline
                col = red[2] if lit else maple[0]
            else:
                if sector in (0, 4):
                    col = red[5] if lit else red[3]
                elif sector in (1, 5):
                    col = pnk[4] if lit else pnk[2]
                elif sector in (2, 6):
                    col = red[4] if lit else red[2]
                else:
                    col = teal[4] if lit else teal[2]
            c.set(x, y, col)
    # Bamboo handle peeking diagonally below open wagasa
    c.set(59, 71, straw[4]); c.set(60, 72, straw[3])

    # Tall Bamboo Umbrella Stand with 3 Closed Rolled Wagasa (x=65..70, y=62..80)
    # Closed umbrella canopies sticking up at x=66 (emerald), x=68 (gold), x=70 (sky-blue)
    closed_umbrellas = [
        (66, 62, grn[4], grn[2]),
        (68, 63, yel[5], org[3]),
        (70, 62, blue[4], blue[2]),
    ]
    for ux, uy0, u_hi, u_lo in closed_umbrellas:
        c.set(ux, uy0, straw[5])  # bamboo tip
        for uy in range(uy0 + 1, 70):
            c.set(ux, uy, u_hi if uy < uy0 + 5 else u_lo)
            if uy == uy0 + 4:
                c.set(ux, uy, white[6])
    # Wooden lattice umbrella rack box (x=65..70, y=70..80)
    c.rect(65, 70, 70, 80, wood[2])
    c.hline(65, 70, 70, cedar[5])
    c.vline(65, 70, 80, cedar[4])
    c.vline(70, 70, 80, wood[0])
    for ry in (73, 76, 79):
        c.hline(66, 69, ry, cedar[3])

    # Front Souvenir Shelf with Painted Sensu Folding Fans (x=52..64, y=74..80)
    c.hline(52, 64, 74, wood[3])
    c.rect(52, 75, 64, 79, cedar[3])
    # Fan 1 (Gold & Crimson Sensu, x=53..57, y=75..78)
    c.hline(54, 56, 75, red[4])
    c.hline(53, 57, 76, yel[5])
    c.hline(54, 56, 77, yel[4])
    c.set(55, 78, straw[4])
    # Fan 2 (White & Mt. Fuji Indigo Sensu, x=59..63, y=75..78)
    c.hline(60, 62, 75, blue[4])
    c.hline(59, 63, 76, white[6])
    c.set(61, 76, blue[3])
    c.hline(60, 62, 77, cw[4])
    c.set(61, 78, straw[4])

    c.hline(52, 71, 80, cedar[5])
    c.hline(52, 71, 81, dw[0])

    # Lower cedar koushi wainscot under right counter (x=52..71, y=82..89)
    for y in range(82, 90):
        for x in range(52, 72):
            if y in (82, 89):
                c.set(x, y, wood[2])
            else:
                c.set(x, y, cedar[3] if (x % 2 == 1) else wood[1])

    # =========================================================================
    # E. VERMILION SHOPFRONT PILLARS, STONE FOUNDATION & DOWNSPOUT
    # =========================================================================
    # 4 Vermilion Lacquered Pillars (shu-nuri hashira) on ground floor (y=57..89):
    #   Outer left x=3..6, Inner left x=28..29, Inner right x=50..51, Outer right x=72..74
    for y in range(57, 90):
        lit_top = y > 58
        # Outer left pillar (4px)
        c.set(3, y, maple[0])
        c.set(4, y, red[5] if (lit_top and y < 74) else red[4])
        c.set(5, y, red[3])
        c.set(6, y, red[1])
        # Inner left post (2px)
        c.set(28, y, red[4] if lit_top else red[2])
        c.set(29, y, red[2] if lit_top else maple[0])
        # Inner right post (2px)
        c.set(50, y, red[4] if lit_top else red[2])
        c.set(51, y, red[1] if lit_top else maple[0])
        # Outer right pillar (3px)
        c.set(72, y, red[3] if lit_top else red[2])
        c.set(73, y, red[2] if lit_top else red[1])
        c.set(74, y, maple[0])

    # Black-and-gold base metal shoes (kutsu-kanagu) on all 4 pillars (y=87..89)
    for px0, pw in [(4, 3), (28, 2), (50, 2), (72, 2)]:
        c.hline(px0, px0 + pw - 1, 87, yel[4])
        c.hline(px0, px0 + pw - 1, 88, kuro[2])
        c.hline(px0, px0 + pw - 1, 89, kuro[0])

    # Slender metallic rainwater downspout pipe along right edge (x=75..76, y=36..90)
    for y in range(36, 91):
        if y in (41, 50, 62, 74, 85):
            # Iron pipe wall brackets
            c.set(75, y, steel[2])
            c.set(76, y, steel[0])
        else:
            c.set(75, y, steel[5] if y not in (36, 56) else steel[3])
            c.set(76, y, steel[1])

    # Dressed Granite Foundation Curb (kidan, y=90..91, left x=2..29 & right x=50..76)
    for x0, x1 in [(2, 29), (50, 76)]:
        for x in range(x0, x1 + 1):
            if x in (2, 76):
                c.set(x, 90, stone[2] if x == 2 else stone[0])
                c.set(x, 91, stone[0])
            else:
                joint = (x % 7 == 0)
                c.set(x, 90, stone[3] if joint else (stone[6] if x < 40 else stone[5]))
                c.set(x, 91, stone[1] if joint else stone[2])

    return c.save("jp-ogv2-prop-nakamise-back-3.png")


# =============================================================================
# Shared Helper: Sidewalk Nobori Flag Stand + Pole + Fluttering Fabric (16x48)
# =============================================================================
def _draw_nobori_base_and_pole(c: Canvas) -> None:
    cw, white, conc, steel, blue = (
        R["coolwhite"], R["white"], R["concrete"], R["steel"], R["blue"]
    )

    # --- Opaque Ground Contact Shadow (y=43..46, x=2..14) ---
    for y in range(44, 47):
        for x in range(2, 14):
            if y == 46 and (x < 4 or x > 12):
                continue
            c.shadow(x, y, inner=(y <= 45 and x <= 11))
    # Subtle diagonal pole/banner cast shadow to bottom-right
    for sx, sy in [(11, 43), (12, 43), (12, 44), (13, 44), (14, 45)]:
        c.shadow(sx, sy, inner=(sx <= 12))

    # --- Molded 3/4 Weighted Water-Tank Stand (chūsui-dai, x=1..10, y=39..45) ---
    # 3/4 Top plane of square molded tank (y=39..42, x=1..10)
    c.hline(2, 9, 39, conc[2])
    for y in range(40, 43):
        c.set(1, y, conc[2] if y < 42 else conc[1])
        c.set(10, y, conc[0])
        for x in range(2, 10):
            if y == 42:
                # Sunlit front-top bevel of tank
                c.set(x, y, cw[5] if x < 7 else conc[5])
            elif x in (4, 5) and y in (40, 41):
                # Central threaded collar around pole socket
                c.set(x, y, steel[4] if x == 4 else steel[2])
            else:
                c.set(x, y, cw[4] if (x + y) < 46 else conc[4])
    # Small blue water-fill cap on right side of tank top!
    c.set(8, 40, blue[4])
    c.set(8, 41, blue[2])

    # Shaded vertical front wall of tank (y=43..44, x=1..10) + base outline (y=45)
    for y in (43, 44):
        c.set(1, y, conc[1])
        c.set(10, y, conc[0])
        for x in range(2, 10):
            if y == 43:
                c.set(x, y, conc[3] if x < 6 else conc[2])
            else:
                c.set(x, y, conc[2] if x < 5 else conc[1])
    c.hline(2, 9, 45, conc[0])

    # --- White Coated L-Shaped Pole (vertical mast x=3..4, y=2..40; top arm x=3..13, y=2..3) ---
    # Vertical mast
    for y in range(3, 41):
        c.set(2, y, cw[0])  # crisp cool-tinted left outline so white pole reads on any tile
        c.set(3, y, white[6] if y < 35 else cw[5])
        c.set(4, y, cw[2] if y > 35 else cw[3])
    # Top corner finial cap (x=2..4, y=1..2)
    c.set(3, 1, cw[1]); c.set(4, 1, cw[0])
    c.set(2, 2, cw[1]); c.set(3, 2, white[6]); c.set(4, 2, cw[4])
    # Horizontal top arm (yokobō, x=5..13, y=2..3)
    c.hline(5, 13, 1, cw[0])
    for x in range(5, 14):
        c.set(x, 2, white[6] if x < 11 else cw[5])
        c.set(x, 3, cw[2])
    c.set(14, 2, cw[1]); c.set(14, 3, cw[0])  # arm end-cap


def _draw_chi_loops(c: Canvas, loop_ys: tuple[int, ...]) -> None:
    """Paint crisp white fabric attachment loops (chi / 乳) along top bar & vertical mast."""
    white, cw = R["white"], R["coolwhite"]
    # Top horizontal chi loops (y=3..4)
    for lx in (6, 9, 12):
        c.set(lx, 3, white[6])
        c.set(lx, 4, white[5])
    # Side chi loops wrapping the vertical pole (x=3..5)
    for ly in loop_ys:
        c.set(3, ly, white[6])
        c.set(4, ly, white[5])
        c.set(5, ly, cw[4])


# =============================================================================
# 2. jp-ogv2-prop-nobori-aka.png (16x48, 1x3) - Crimson-Red Nobori Banner
# =============================================================================
def gen_nobori_aka() -> Path:
    c = Canvas(16, 48)
    _draw_nobori_base_and_pole(c)
    red, maple, white, cream, yel = R["red"], R["maple"], R["white"], R["cream"], R["yellow"]

    # Fluttering crimson banner body (y=4..35, left x=5, waving right edge x=13..14)
    for y in range(4, 36):
        # Gentle S-curve wind flutter on right edge & bottom hem
        right_x = 14 if (9 <= y <= 16 or 25 <= y <= 31) else 13
        if y == 35:
            # Fluttering bottom hem outline
            for x in range(5, right_x + 1):
                if x in (10, 11):
                    continue  # slight upward flutter notch
                c.set(x, y, maple[0])
            continue

        for x in range(5, right_x + 1):
            if y == 4:
                c.set(x, y, red[1] if x < 11 else maple[0])
                continue
            if x == right_x:
                c.set(x, y, maple[0] if y > 8 else red[0])
                continue
            if y == 34 and x not in (10, 11):
                c.set(x, y, red[1])
                continue

            # Diagonal 3D wind-ripple folds across crimson cloth
            wave = (x + y * 2) % 11
            if wave in (0, 1):
                col = red[1]  # soft fabric fold trough
            elif wave in (3, 4, 5) and x < right_x - 1:
                col = red[4] if (x + y < 28) else red[3]  # sunlit fold crest
            elif wave == 6 and x <= 9 and y < 22:
                col = red[5]  # crisp top-left fabric sheen
            else:
                col = red[3] if x < 11 else red[2]
            c.set(x, y, col)

    # Crisp White Decorative Header Bar (y=6, x=6..12) & Vertical Motif Stripe (x=7..10, y=9..29)
    for x in range(6, 13):
        c.set(x, 6, white[6] if x < 10 else cream[5])

    # Bold vertical white banner cartouche with stylized Japanese calligraphy cutouts
    for y in range(9, 29):
        shift = 1 if (11 <= y <= 15 or 25 <= y <= 28) else 0
        for dx in range(3):
            x = 7 + dx + shift
            fold_shade = ((x + y * 2) % 11) in (0, 1)
            c.set(x, y, cream[4] if fold_shade else (white[6] if dx == 0 else white[5]))

    # Stylized crimson vertical brushwork strokes inside the white stripe (3 readable glyph blocks)
    glyph_cuts = [
        # Glyph 1 (y=10..14)
        (8, 10), (9, 11), (8, 12), (9, 12), (8, 14),
        # Glyph 2 (y=17..21)
        (8, 17), (7, 18), (9, 18), (8, 19), (8, 21), (9, 21),
        # Glyph 3 (y=24..27)
        (9, 24), (8, 25), (9, 26), (10, 27),
    ]
    for gx, gy in glyph_cuts:
        c.set(gx, gy, red[2] if gy < 20 else red[1])

    # Small gold/yellow corner emblem stamp at bottom-right (x=11..12, y=30..31)
    c.set(11, 30, yel[5]); c.set(12, 30, yel[4])
    c.set(11, 31, yel[4]); c.set(12, 31, yel[2])

    _draw_chi_loops(c, (6, 12, 18, 24, 30, 34))
    return c.save("jp-ogv2-prop-nobori-aka.png")


# =============================================================================
# 3. jp-ogv2-prop-nobori-midori.png (16x48, 1x3) - Emerald-Green Nobori Banner
# =============================================================================
def gen_nobori_midori() -> Path:
    c = Canvas(16, 48)
    _draw_nobori_base_and_pole(c)
    grn, fol, teal, white, cw = R["green"], R["foliage"], R["teal"], R["white"], R["coolwhite"]

    # Fluttering emerald-green banner body with distinct fold phase (y=4..35)
    for y in range(4, 36):
        right_x = 14 if (5 <= y <= 11 or 19 <= y <= 26) else 13
        if y == 35:
            for x in range(5, right_x + 1):
                if x in (8, 9):
                    continue
                c.set(x, y, grn[0])
            continue

        for x in range(5, right_x + 1):
            if y == 4:
                c.set(x, y, grn[1] if x < 11 else grn[0])
                continue
            if x == right_x:
                c.set(x, y, grn[0])
                continue
            if y == 34 and x not in (8, 9):
                c.set(x, y, grn[1])
                continue

            # Distinct shifted diagonal fabric fold phase vs aka
            wave = (x * 2 + y * 3 + 4) % 13
            if wave in (0, 1):
                col = grn[1]  # deep emerald fold valley
            elif wave in (4, 5, 6) and x < right_x - 1:
                col = grn[4] if (x + y < 30) else grn[3]
            elif wave == 7 and x <= 9 and y < 20:
                col = grn[5]  # bright sunlit emerald highlight
            elif wave == 2:
                col = teal[2]
            else:
                col = grn[3] if x < 11 else grn[2]
            c.set(x, y, col)

    # Crisp White Double-Crest Header & Vertical Graphic Stripe (x=8..10, y=9..30)
    for x in range(6, 13):
        c.set(x, 6, white[6] if x < 10 else cw[4])
    for x in range(7, 12):
        c.set(x, 32, white[5] if x < 10 else cw[3])

    # Crisp white vertical graphic stripe + light-emerald accent pin-stripe at x=6
    for y in range(9, 30):
        shift = 1 if (19 <= y <= 25) else 0
        c.set(6, y, grn[4] if y < 22 else grn[3])
        for dx in range(3):
            x = 8 + dx + shift
            if x >= 13:
                continue
            in_trough = ((x * 2 + y * 3 + 4) % 13) in (0, 1)
            c.set(x, y, cw[3] if in_trough else (white[6] if dx == 0 else white[5]))

    # Stylized emerald tea/matcha glyph cutouts inside the white vertical stripe
    for gx, gy in [
        (9, 10), (8, 11), (10, 11), (9, 12), (9, 14),
        (9, 17), (8, 18), (9, 18), (10, 20), (9, 21),
        (10, 24), (9, 25), (10, 26), (9, 28),
    ]:
        c.set(gx, gy, grn[2] if gy < 20 else fol[1])

    _draw_chi_loops(c, (6, 11, 17, 23, 29, 34))
    return c.save("jp-ogv2-prop-nobori-midori.png")


# =============================================================================
# 4. jp-ogv2-prop-nobori-sora.png (16x48, 1x3) - Sky-Blue Nobori Banner
# =============================================================================
def gen_nobori_sora() -> Path:
    c = Canvas(16, 48)
    _draw_nobori_base_and_pole(c)
    blue, glass, navy, white, cw, yel, org = (
        R["blue"], R["glass"], R["navy"], R["white"], R["coolwhite"], R["yellow"], R["orange"]
    )

    # Fluttering sky-blue banner body with crisp ripples (y=4..35)
    for y in range(4, 36):
        right_x = 14 if (13 <= y <= 20 or 28 <= y <= 33) else 13
        if y == 35:
            for x in range(5, right_x + 1):
                if x in (11, 12):
                    continue
                c.set(x, y, blue[0])
            continue

        for x in range(5, right_x + 1):
            if y == 4:
                c.set(x, y, blue[1] if x < 11 else blue[0])
                continue
            if x == right_x:
                c.set(x, y, blue[0] if y > 10 else navy[1])
                continue
            if y == 34 and x not in (11, 12):
                c.set(x, y, blue[1])
                continue

            # Crisp sky-blue wind ripples (third distinct phase)
            wave = (x + y * 3 + 7) % 12
            if wave in (0, 1):
                col = blue[2] if (x + y < 26) else blue[1]
            elif wave in (4, 5, 6) and x < right_x - 1:
                col = glass[5] if (x <= 9 and y < 18) else blue[4]
            elif wave == 7 and x <= 8 and y < 16:
                col = blue[5]
            else:
                col = blue[3] if x < 11 else blue[2]
            c.set(x, y, col)

    # Bright Yellow Graphic Crest at Top (y=6..9, x=7..11) + Bottom Yellow Wave Bar (y=31..32)
    c.hline(8, 10, 6, yel[5])
    c.set(7, 7, yel[5]); c.set(8, 7, white[6]); c.set(9, 7, yel[5]); c.set(10, 7, yel[4]); c.set(11, 7, org[4])
    c.set(7, 8, yel[4]); c.set(8, 8, yel[5]);   c.set(9, 8, org[4]); c.set(10, 8, yel[4]); c.set(11, 8, org[3])
    c.hline(8, 10, 9, org[3])

    for x in range(6, 13):
        c.set(x, 31, yel[5] if x < 10 else yel[4])
        c.set(x, 32, white[6] if x % 2 == 0 else blue[4])

    # Crisp White Vertical Graphic Stripe (x=7..9, y=11..29)
    for y in range(11, 29):
        shift = 1 if (14 <= y <= 19) else 0
        for dx in range(3):
            x = 7 + dx + shift
            in_trough = ((x + y * 3 + 7) % 12) in (0, 1)
            c.set(x, y, cw[3] if in_trough else (white[6] if dx == 0 else cw[5]))

    # Crisp cobalt/sky calligraphy cutouts inside white stripe
    for gx, gy in [
        (8, 12), (7, 13), (9, 13), (8, 14),
        (9, 16), (8, 17), (9, 17), (10, 18), (9, 19),
        (8, 22), (7, 23), (9, 23), (8, 25), (8, 27), (9, 27),
    ]:
        c.set(gx, gy, blue[2] if gy < 21 else blue[1])

    _draw_chi_loops(c, (6, 12, 18, 24, 30, 34))
    return c.save("jp-ogv2-prop-nobori-sora.png")


# =============================================================================
# 5. jp-ogv2-prop-planter.png (32x16, 2x1)
#    Rectangular stone/terracotta street planter overflowing with leaves & blossoms
# =============================================================================
def gen_planter() -> Path:
    c = Canvas(32, 16)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    brk, stone, soil = R["brick"], R["stone"], R["soil"]
    pnk, yel, org, red, white = R["pink"], R["yellow"], R["orange"], R["red"], R["white"]

    # --- Ground Contact Shadow (y=13..15, x=3..31 & right edge x=29..31) ---
    for y in range(13, 16):
        for x in range(3, 31):
            if y == 15 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 14 and x <= 29))
    for y in range(9, 14):
        c.shadow(29, y, inner=(y >= 11))
        if y >= 10:
            c.shadow(30, y, inner=False)

    # --- Rectangular 3/4 Terracotta & Dressed-Stone Planter Box (x=1..28, y=7..14) ---
    # Dark potting soil visible inside upper planter cavity (y=6..7)
    c.rect(3, 6, 26, 7, soil[1])
    for sx in range(5, 25, 4):
        c.set(sx, 7, soil[0])

    # Molded terracotta top rim lip (y=7..8, x=1..28)
    for x in range(1, 29):
        if x in (1, 28):
            c.set(x, 7, stone[2] if x == 1 else stone[0])
            c.set(x, 8, stone[3] if x == 1 else stone[0])
        elif x in (2, 14, 15, 27):
            # Dressed stone corner & center pier caps
            c.set(x, 7, stone[6] if x < 16 else stone[5])
            c.set(x, 8, stone[4] if x < 16 else stone[3])
        else:
            c.set(x, 7, brk[6] if x < 16 else brk[5])
            c.set(x, 8, brk[4] if x < 18 else brk[3])

    # Shaded front planter body (y=9..13, x=2..27) + stone plinth base (y=13..14)
    for y in range(9, 14):
        for x in range(2, 28):
            if x == 2:
                c.set(x, y, stone[2] if y < 13 else stone[1])
            elif x == 27:
                c.set(x, y, stone[0])
            elif x in (3, 14, 15, 26) and y < 13:
                # Dressed light-stone structural pilasters
                c.set(x, y, stone[4] if (x < 16 and y > 9) else stone[3] if x < 20 else stone[2])
            elif y == 9:
                # Crisp under-rim overhang shadow
                c.set(x, y, brk[1] if x < 18 else brk[0])
            elif y == 13:
                # Stone plinth base with tiny drainage weep-holes
                c.set(x, y, stone[0] if x in (8, 21) else (stone[3] if x < 15 else stone[2]))
            else:
                # Fluted warm terracotta side panels
                flute = (x % 2 == 0)
                if x < 14:
                    col = brk[4] if (y == 10 and flute) else (brk[3] if flute else brk[2])
                else:
                    col = brk[3] if (y == 10 and flute) else (brk[2] if flute else brk[1])
                c.set(x, y, col)
    c.hline(3, 27, 14, stone[0])

    # --- Overflowing Multi-Layered Leaf Clusters (y=0..9, x=0..28) ---
    # 5 distinct rounded bush mounds with top-left sunlight & deep fol[0..1] crevices
    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G3, G4, M4 = grn[3], grn[4], moss[4]
    _ = CLEAR

    foliage_rows: list[list[tuple[int, int, int, int]]] = [
        # y=0: scalloped upper crown tips
        [_, _, _, _, F2, F3, _, _, _, _, F2, F4, F2, _, _, _, _, F2, F3, _, _, _, _, F2, F3, _, _, _, _],
        # y=1: upper sunlit mounds
        [_, _, F2, F4, F6, F5, F3, F2, _, F3, F5, F6, F5, F3, _, F2, F4, F6, F5, F3, _, F2, F4, F5, F4, F2, _, _, _],
        # y=2: lush 3/4 top leaf clusters
        [_, F2, F5, F6, F6, F5, F4, F3, F4, F6, F6, F5, F4, F2, F3, F5, F6, F5, F4, F3, F2, F4, F5, F5, F4, F3, F1, _, _],
        # y=3: mid-top clusters + leaf-pocket separations
        [_, F3, F6, F5, F4, F3, F5, F5, F3, F5, M4, F4, F3, F4, F5, F6, G4, F4, F3, F4, F5, F5, F4, F3, F4, F3, F2, F1, _],
        # y=4: plump front-top sunlit brow across the 5 mounds
        [F1, F4, F5, F6, F5, F4, F6, F5, F4, F5, F6, F5, F4, F5, F6, F5, F4, F5, F4, F3, F5, F5, F4, F3, F4, F3, F2, F1, _],
        # y=5: lower-brow transition into shaded foliage pockets
        [F1, F3, F4, F5, F3, F2, F4, F4, F2, F3, F4, F3, F2, F3, F4, F4, F2, F3, F3, F1, F3, F4, F3, F2, F3, F2, F1, F0, _],
        # y=6: shaded foliage skirt resting in soil & spilling over rim
        [_, F1, F2, F3, F2, F1, F2, F3, F1, F2, F3, F2, F1, F2, F3, F2, F1, F2, F2, F0, F1, F3, F2, F1, F2, F1, F0, _, _],
    ]
    for y, row in enumerate(foliage_rows):
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    # Cascading leaf trails overflowing the terracotta rim (y=7..9)
    overflow_leaves = [
        # Left cascade (x=5..8)
        (5, 7, F3), (6, 7, F4), (7, 7, F2), (8, 7, F1),
        (5, 8, F2), (6, 8, F3), (7, 8, F1),
        (6, 9, F1),
        # Center cascade (x=12..15)
        (12, 7, F3), (13, 7, F4), (14, 7, F2),
        (12, 8, F1), (13, 8, F3), (14, 8, F1),
        (13, 9, F0),
        # Right cascade (x=20..23)
        (20, 7, F2), (21, 7, F3), (22, 7, F2), (23, 7, F1),
        (21, 8, F2), (22, 8, F1),
    ]
    for lx, ly, lcol in overflow_leaves:
        c.set(lx, ly, lcol)

    # --- Bright Seasonal Blossoms Nestled Across the Leaf Clusters ---
    # 1) Sakura-pink blossoms (left mound, x=4..6, y=2..4)
    c.set(4, 2, pnk[5]); c.set(5, 2, pnk[4]); c.set(4, 3, pnk[4]); c.set(5, 3, yel[5])
    c.set(7, 4, pnk[5]); c.set(8, 4, pnk[3])
    # 2) Golden-marigold blossoms (mid-left mound, x=10..12, y=2..4)
    c.set(10, 2, yel[5]); c.set(11, 2, org[4]); c.set(10, 3, org[4]); c.set(11, 3, yel[4])
    c.set(13, 5, yel[5]); c.set(13, 6, org[3])
    # 3) Crisp white & coral-red geraniums (mid-right mound, x=16..19, y=2..5)
    c.set(16, 2, white[6]); c.set(17, 2, pnk[5]); c.set(16, 3, pnk[4]); c.set(17, 3, yel[5])
    c.set(19, 4, red[5]);   c.set(20, 4, red[3]); c.set(19, 5, red[3])
    # 4) Pink & sunny yellow blossoms (right mound, x=23..25, y=2..5)
    c.set(23, 2, pnk[5]); c.set(24, 2, pnk[3]); c.set(23, 3, yel[5])
    c.set(25, 4, yel[5]); c.set(25, 5, org[4])

    return c.save("jp-ogv2-prop-planter.png")


# =============================================================================
# 6. jp-ogv2-prop-pot.png (16x32, 1x2)
#    Shopfront tall glazed ceramic potted ornamental shrub/ficus
# =============================================================================
def gen_pot() -> Path:
    c = Canvas(16, 32)
    fol, grn, moss = R["foliage"], R["green"], R["moss"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    soil, stone = R["soil"], R["stone"]
    blue, navy, glass, cw = R["blue"], R["navy"], R["glass"], R["coolwhite"]

    # --- Ground Contact Shadow (y=28..31, x=4..15) ---
    for x in range(4, 14):
        c.shadow(x, 29, inner=(x <= 12))
    for x in range(4, 15):
        c.shadow(x, 30, inner=(5 <= x <= 12))
    for x in range(6, 13):
        c.shadow(x, 31, inner=False)
    c.shadow(13, 28, inner=True)
    c.shadow(14, 28, inner=False)
    c.shadow(14, 29, inner=False)

    # --- Tall Glazed Cobalt-Ceramic Shopfront Pot (x=3..12, y=19..29) ---
    # 3/4 Elliptical pot mouth & dark soil + decorative river pebbles (y=19..22)
    c.hline(4, 11, 19, navy[1])
    c.set(3, 20, blue[2]); c.set(12, 20, navy[0])
    c.set(3, 21, blue[3]); c.set(12, 21, navy[0])
    # Potting soil bed inside rim
    c.rect(4, 20, 11, 21, soil[1])
    c.set(4, 20, soil[2]); c.set(5, 21, stone[5]); c.set(10, 21, stone[4])  # white pebbles!
    c.set(11, 20, soil[0]); c.set(11, 21, soil[0])

    # Rolled glazed ceramic front rim lip (y=22, x=3..12)
    rim_cols = [navy[1], blue[4], glass[6], glass[5], blue[5], blue[4], blue[3], blue[2], navy[2], navy[0]]
    for dx, col in enumerate(rim_cols):
        c.set(3 + dx, 22, col)

    # Tapered tall cobalt-glaze body (y=23..28) + stoneware foot ring (y=29)
    for y in range(23, 29):
        taper = 1 if y >= 27 else 0
        x0, x1 = 3 + taper, 12 - taper
        for x in range(x0, x1 + 1):
            if x == x0:
                col = navy[1] if y < 27 else navy[0]
            elif x == x1:
                col = navy[0]
            elif y == 23:
                # Subtle neck recess shadow beneath rolled rim
                col = blue[3] if x in (5, 6) else (blue[2] if x < 9 else navy[1])
            elif y == 24:
                # Traditional namako-glaze horizontal relief band
                col = cw[5] if x == 5 else (glass[5] if x in (4, 6, 7) else (blue[4] if x < 10 else blue[2]))
            else:
                # Vertical cylindrical ceramic glaze specular highlight at x=5..6
                if x == 5 and y <= 27:
                    col = glass[5] if y == 25 else blue[5]
                elif x in (4, 6):
                    col = blue[4] if y < 27 else blue[3]
                elif x in (7, 8):
                    col = blue[3] if y < 27 else blue[2]
                elif x == 9:
                    col = blue[2] if y < 26 else navy[2]
                else:
                    col = navy[1]
            c.set(x, y, col)

    # Unglazed stoneware base ring (y=29, x=4..11)
    c.set(4, 29, stone[1])
    for x in range(5, 11):
        c.set(x, 29, stone[3] if x < 8 else stone[2])
    c.set(11, 29, stone[0])

    # --- Braided Woody Ficus Trunk Rising from Soil (x=6..9, y=16..21) ---
    trunk_px = [
        (6, 17, cedar[4]), (7, 17, wood[3]), (9, 17, wood[2]),
        (6, 18, wood[2]),  (7, 18, cedar[5]), (8, 18, wood[3]), (9, 18, dw[1]),
        (7, 19, cedar[5]), (8, 19, wood[3]), (9, 19, wood[1]),
        (7, 20, cedar[4]), (8, 20, wood[2]), (9, 20, dw[0]),
        (7, 21, wood[3]),  (8, 21, wood[1]),
    ]
    for tx, ty, tcol in trunk_px:
        c.set(tx, ty, tcol)

    # --- Clustered Multi-Tone Ficus Canopy (5 Distinct Leaf Lobes, y=1..18, x=1..14) ---
    F0, F1, F2, F3, F4, F5, F6 = fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]
    G2, G3, G4, M4 = grn[2], grn[3], grn[4], moss[4]
    _ = CLEAR

    canopy_grid: list[list[tuple[int, int, int, int]]] = [
        # y=1: top crown leaf tips
        [_,  _,  _,  _,  _,  F2, F4, F3, F2, _,  _,  _,  _,  _,  _,  _],
        # y=2: sunlit top crown cluster
        [_,  _,  _,  _,  F2, F5, F6, F6, F4, F2, F1, _,  _,  _,  _,  _],
        # y=3: crown fullness
        [_,  _,  _,  F2, F5, F6, F6, F5, F4, F4, F2, _,  _,  _,  _,  _],
        # y=4: crown base + upper-left / upper-right lobe emergence
        [_,  _,  F2, F4, F6, F5, F4, F3, F5, F5, F3, F2, _,  _,  _,  _],
        # y=5: upper-left & upper-right distinct leaf clusters
        [_,  F2, F5, F6, F5, F3, F2, F4, F6, M4, F4, F3, F1, _,  _,  _],
        # y=6: wide lush upper canopy
        [_,  F3, F6, F6, F5, F4, F3, F5, F5, F4, F3, F4, F2, F1, _,  _],
        # y=7: deep inter-lobe pocket + sunlit mid-crown
        [F1, F4, F5, F4, F3, F5, F6, F5, F3, F2, F3, F4, F3, F1, _,  _],
        # y=8: mid-canopy multi-tone cluster highlights
        [F1, F3, F5, G4, F4, F6, F6, F4, F3, F4, F5, F3, F2, F0, _,  _],
        # y=9: separation notch before lower lobes
        [_,  F1, F3, F3, F2, F4, F5, F3, F1, F3, F4, F3, F1, F0, _,  _],
        # y=10: lower-left & lower-right sunlit lobe brows
        [_,  F2, F5, F6, F5, F3, F3, F2, F4, F5, F4, F3, F2, F1, _,  _],
        # y=11: plump lower leaf clusters
        [F1, F4, F6, F5, F4, F3, F4, F5, F5, G3, F3, F2, F2, F0, _,  _],
        # y=12: rich lower foliage wall
        [F1, F3, F5, F4, G3, F2, F4, F4, F3, F2, F3, F2, F1, F0, _,  _],
        # y=13: shaded cluster undersides
        [F1, F2, F4, F3, F2, F1, F3, F3, F2, F1, F2, F2, F1, F0, _,  _],
        # y=14: lower foliage pockets
        [_,  F1, F3, F3, F2, F1, F2, F3, F2, F1, F2, F1, F0, _,  _,  _],
        # y=15: scalloped lower leaf skirt parting over trunk
        [_,  F0, F2, F2, F1, F0, F1, F2, F1, F0, F1, F1, F0, _,  _,  _],
        # y=16: delicate hanging leaf tips flanking trunk
        [_,  _,  F0, F1, F0, _,  _,  F1, _,  _,  F0, F0, _,  _,  _,  _],
    ]
    for dy, row in enumerate(canopy_grid):
        y = 1 + dy
        for x, col in enumerate(row):
            if col is not CLEAR:
                c.set(x, y, col)

    return c.save("jp-ogv2-prop-pot.png")


def main() -> None:
    outputs = [
        gen_nakamise_back_3(),
        gen_nobori_aka(),
        gen_nobori_midori(),
        gen_nobori_sora(),
        gen_planter(),
        gen_pot(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
