#!/usr/bin/env python3
"""OGv2 Phase 4 Worker P4-09 — Japanese Residential Road Markings & Side-Ditch Gutters (Pure 1-Pass).

Generates 6 authentic Japanese sidewalk-free residential road decals & gutter strips strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (binary alpha 0/255, zero #000000, zero English letters):
  1. jp-ogv2-road-rosokutai-h.png   (48x16, 3x1) — 路側帯＋側溝蓋 (horizontal, seamlessly tileable x=0..47)
  2. jp-ogv2-road-rosokutai-v.png   (16x48, 1x3) — 路側帯＋側溝蓋 (vertical, seamlessly tileable y=0..47)
  3. jp-ogv2-sokkou-grate-strip.png (32x16, 2x1) — 側溝コンクリート蓋＋グレーチング蓋 pair
  4. jp-ogv2-road-30-orange.png     (32x48, 2x3) — 縦長オレンジ 30 speed limit + white approach dashes
  5. jp-ogv2-road-tomare-tate.png   (32x48, 2x3) — 停止線 + vertical hiragana とまれ road marking
  6. jp-ogv2-manhole-sakura.png     (16x16, 1x1) — デザインマンホール 桜 (cast-iron sakura + teal inlay)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "jp-city" / "ogv2-phase4-jp" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def g(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path, "PNG")


def make_rosokutai_h() -> Canvas:
    """1. jp-ogv2-road-rosokutai-h.png (48x16, 3x1, horizontally tileable x=0..47)."""
    cv = Canvas(48, 16)
    # 4 precast concrete ditch-lid slabs of 12px width (x=0..11, 12..23, 24..35, 36..47), y=0..6
    for slab in range(4):
        sx = slab * 12
        tone_shift = -1 if slab == 2 else 0
        for dx in range(12):
            x = sx + dx
            # Back curb mortar edge (y=0) & front step lip (y=6)
            cv.p(x, 0, C("concrete", 1))
            cv.p(x, 6, C("concrete", 0))
            if dx == 11:
                # Crisp dark joint seam at right edge of slab (meets dx=0 lit bevel seamlessly across x=47->0)
                cv.p(x, 0, C("ink", 1))
                for y in range(1, 6):
                    cv.p(x, y, C("concrete", 0))
                continue
            if dx == 0:
                # Sunlit left bevel of slab next to joint seam
                cv.p(x, 1, C("concrete", 6))
                for y in range(2, 5):
                    cv.p(x, y, C("concrete", 6 if y == 2 else 5))
                cv.p(x, 5, C("concrete", 3))
                continue

            # Top sunlit bevel (y=1) & front bevel (y=5)
            cv.p(x, 1, C("concrete", 6 if dx < 9 else 5))
            cv.p(x, 5, C("concrete", 3 if dx < 10 else 2))

            # Precast concrete face (y=2..4) with subtle aggregate speckle
            for y in range(2, 5):
                n = _hnoise(x, y, 409)
                idx = 5 + tone_shift
                if n < 38:
                    idx -= 1
                elif n > 224:
                    idx = min(6, idx + 1)
                cv.p(x, y, C("concrete", idx))

        # Twin oval finger-holes (手掛け穴) per concrete lid
        for hx in (sx + 2, sx + 8):
            cv.p(hx, 2, C("concrete", 2))
            cv.p(hx + 1, 2, C("concrete", 3))
            cv.p(hx, 3, C("ink", 0))
            cv.p(hx + 1, 3, C("concrete", 1))
            cv.p(hx, 4, C("concrete", 6))

    # y=7..8 stays TRANSPARENT so grey Japanese road asphalt shows cleanly between lid and paint line
    # y=9..10: Crisp solid white painted 路側帯 line (seamlessly continuous x=0..47)
    for x in range(48):
        n = _hnoise(x, 9, 411)
        cv.p(x, 9, C("white", 5 if n < 36 else 6))
        cv.p(x, 10, C("white", 3 if (n & 15) == 0 else 4))
    # y=11..15 stays TRANSPARENT
    return cv


def make_rosokutai_v() -> Canvas:
    """2. jp-ogv2-road-rosokutai-v.png (16x48, 1x3, vertically tileable y=0..47)."""
    cv = Canvas(16, 48)
    # 4 precast concrete ditch-lid slabs of 12px height (y=0..11, 12..23, 24..35, 36..47), x=0..6
    for slab in range(4):
        sy = slab * 12
        tone_shift = -1 if slab == 1 else 0
        for dy in range(12):
            y = sy + dy
            cv.p(0, y, C("concrete", 1))
            cv.p(6, y, C("concrete", 0))
            if dy == 11:
                # Horizontal dark joint seam at bottom of slab (tiles seamlessly y=47 -> y=0)
                cv.p(0, y, C("ink", 1))
                for x in range(1, 6):
                    cv.p(x, y, C("concrete", 0))
                continue
            if dy == 0:
                # Sunlit top lip below joint seam
                for x in range(1, 5):
                    cv.p(x, y, C("concrete", 6))
                cv.p(5, y, C("concrete", 4))
                continue

            cv.p(1, y, C("concrete", 6 if dy < 10 else 5))
            cv.p(5, y, C("concrete", 3 if dy < 10 else 2))
            for x in range(2, 5):
                n = _hnoise(x, y, 419)
                idx = 5 + tone_shift
                if n < 38:
                    idx -= 1
                elif n > 224:
                    idx = min(6, idx + 1)
                cv.p(x, y, C("concrete", idx))

        # Twin vertical oval lifting holes (手掛け穴) per concrete lid
        for hy in (sy + 2, sy + 8):
            cv.p(2, hy, C("concrete", 2))
            cv.p(3, hy, C("ink", 0))
            cv.p(3, hy + 1, C("concrete", 1))
            cv.p(4, hy, C("concrete", 6))

    # x=7..8 stays TRANSPARENT
    # x=9..10: Crisp vertical solid white 路側帯 line (seamlessly continuous y=0..47)
    for y in range(48):
        n = _hnoise(9, y, 421)
        cv.p(9, y, C("white", 5 if n < 36 else 6))
        cv.p(10, y, C("white", 3 if (n & 15) == 0 else 4))
    # x=11..15 stays TRANSPARENT
    return cv


def make_sokkou_grate_strip() -> Canvas:
    """3. jp-ogv2-sokkou-grate-strip.png (32x16, 2x1): Concrete 側溝 lid + galvanized steel グレーチング蓋."""
    cv = Canvas(32, 16)
    # Concrete U-ditch outer side-cheeks (側溝縁塊) at y=2..3 and y=12..13 across x=0..31
    for x in range(32):
        cv.p(x, 2, C("concrete", 5 if (x % 16) not in (0, 15) else 3))
        cv.p(x, 3, C("concrete", 1))
        cv.p(x, 12, C("concrete", 4 if (x % 16) not in (0, 15) else 2))
        cv.p(x, 13, C("concrete", 0))

    # Left half (x=0..15, y=4..11): Precast concrete 側溝蓋 slab
    for y in range(4, 12):
        for x in range(16):
            if x == 15:
                cv.p(x, y, C("ink", 0))  # Joint gap between concrete lid and steel grate
            elif x == 0:
                cv.p(x, y, C("concrete", 6 if y < 10 else 3))
            elif y == 4:
                cv.p(x, y, C("concrete", 6))
            elif y == 10:
                cv.p(x, y, C("concrete", 3))
            elif y == 11:
                cv.p(x, y, C("concrete", 0))
            else:
                n = _hnoise(x, y, 431)
                idx = 4 if n < 45 else (6 if n > 225 else 5)
                cv.p(x, y, C("concrete", idx))

    # Oval finger-holes on the concrete slab (x=3..4 and x=11..12, y=7..8)
    for hx in (3, 11):
        cv.hline(hx, hx + 1, 6, C("concrete", 2))
        cv.p(hx, 7, C("ink", 0))
        cv.p(hx + 1, 7, C("ink", 0))
        cv.p(hx, 8, C("concrete", 1))
        cv.p(hx + 1, 8, C("concrete", 2))
        cv.hline(hx, hx + 1, 9, C("concrete", 6))

    # Right half (x=16..31, y=4..11): Galvanized steel drainage grate (グレーチング蓋)
    # Outer metallic bearing frame
    cv.hline(16, 31, 4, C("steel", 6))
    cv.hline(16, 31, 11, C("steel", 1))
    cv.vline(16, 4, 11, C("steel", 5))
    cv.vline(31, 4, 11, C("steel", 2))
    cv.p(16, 11, C("steel", 1))
    cv.p(31, 4, C("steel", 4))

    # Interior (x=17..30, y=5..10): 7 dark drainage slots + 7 vertical steel bearing bars + 2 twisted crossbars
    for y in range(5, 11):
        is_crossbar = y in (6, 9)
        for x in range(17, 31):
            is_bar = (x % 2) == 0
            if is_bar and is_crossbar:
                cv.p(x, y, C("steel", 6))  # Bright metallic weld intersection
            elif is_bar:
                cv.p(x, y, C("steel", 5 if y < 9 else 4))
            elif is_crossbar:
                cv.p(x, y, C("steel", 3))  # Recessed metallic crossbar spanning dark slot
            else:
                cv.p(x, y, C("kuro", 0 if y in (5, 7) else 1))  # Deep dark drainage slot
    return cv


DIGIT_3_32: list[str] = [
    "..####..",
    ".######.",
    "########",
    "########",
    "########",
    "###..###",
    "##....##",
    "##....##",
    "......##",
    "......##",
    "......##",
    "......##",
    ".....###",
    "..#####.",
    "..#####.",
    "..#####.",
    "..######",
    ".....###",
    "......##",
    "......##",
    "......##",
    "......##",
    "......##",
    "......##",
    "##....##",
    "##....##",
    "###..###",
    "########",
    "########",
    "########",
    ".######.",
    "..####..",
]

DIGIT_0_32: list[str] = [
    "..####..",
    ".######.",
    "########",
    "########",
    "########",
    "###..###",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "##....##",
    "###..###",
    "########",
    "########",
    "########",
    ".######.",
    "..####..",
]


def _stamp_orange_glyph(cv: Canvas, x0: int, y0: int, rows: list[str]) -> None:
    h = len(rows)
    w = len(rows[0])
    for dy in range(h):
        for dx in range(w):
            if rows[dy][dx] != "#":
                continue
            above_empty = dy == 0 or rows[dy - 1][dx] != "#"
            below_empty = dy == h - 1 or rows[dy + 1][dx] != "#"
            x, y = x0 + dx, y0 + dy
            n = _hnoise(x, y, 443)
            if above_empty and not below_empty:
                c = C("orange", 5)  # Bright sunlit glass-bead highlight on top edge
            elif below_empty and not above_empty:
                c = C("orange", 2)  # Crisp thermoplastic paint thickness on bottom edge
            else:
                c = C("orange", 3 if n < 70 else 4)  # Vivid orange road paint body
            cv.p(x, y, c)


def make_road_30_orange() -> Canvas:
    """4. jp-ogv2-road-30-orange.png (32x48, 2x3): Tall foreshortened vivid-orange 30 + white approach ticks."""
    cv = Canvas(32, 48)
    # Symmetrical white dashed approach ticks on left (x=2..3) and right (x=28..29) flanks
    for dash_y0 in (3, 12, 21, 30, 39):
        for dy in range(6):
            y = dash_y0 + dy
            for x in (2, 3, 28, 29):
                if dy == 0:
                    cv.p(x, y, C("white", 6))
                elif dy == 5:
                    cv.p(x, y, C("white", 3))
                else:
                    n = _hnoise(x, y, 449)
                    cv.p(x, y, C("white", 5 if n < 48 else 6))

    # 32px-tall vertically elongated vivid-orange '30' numerals centered at y=8..39
    _stamp_orange_glyph(cv, 7, 8, DIGIT_3_32)
    _stamp_orange_glyph(cv, 17, 8, DIGIT_0_32)
    return cv


KANA_TOMARE: list[list[str]] = [
    # と (14x10)
    [
        "...##.........",
        "....##....##..",
        "....##..####..",
        ".....#####....",
        "...#####......",
        "..###.........",
        ".###..........",
        "..###.........",
        "...#########..",
        ".....#######..",
    ],
    # ま (14x10)
    [
        "......##......",
        ".###########..",
        "......##......",
        "..##########..",
        "......##......",
        "......##......",
        "...######.....",
        "..##...#####..",
        "..##...##..##.",
        "...######.....",
    ],
    # れ (14x10)
    [
        "...##.........",
        "...##...###...",
        ".#####.##.##..",
        "...#####..##..",
        "..####....##..",
        ".##.##...##...",
        "...##....##...",
        "...##....##...",
        "...##....###.#",
        "...##.....####",
    ],
]


def _stamp_white_glyph(cv: Canvas, x0: int, y0: int, rows: list[str]) -> None:
    h = len(rows)
    w = len(rows[0])
    for dy in range(h):
        for dx in range(w):
            if rows[dy][dx] != "#":
                continue
            above_on = dy > 0 and rows[dy - 1][dx] == "#"
            below_empty = dy == h - 1 or rows[dy + 1][dx] != "#"
            x, y = x0 + dx, y0 + dy
            n = _hnoise(x, y, 457)
            if below_empty and above_on:
                c = C("white", 3)  # Crisp thermoplastic thickness lip
            else:
                c = C("white", 5 if n < 45 else 6)
            cv.p(x, y, c)


def make_road_tomare_tate() -> Canvas:
    """5. jp-ogv2-road-tomare-tate.png (32x48, 2x3): Thick white stop bar (y=4..7) + vertical hiragana とまれ."""
    cv = Canvas(32, 48)
    # Thick white horizontal stop bar (停止線, y=4..7, x=2..29)
    for y in range(4, 8):
        for x in range(2, 30):
            if y == 4:
                cv.p(x, y, C("white", 6))
            elif y == 7:
                cv.p(x, y, C("white", 3))
            else:
                n = _hnoise(x, y, 461)
                cv.p(x, y, C("white", 5 if n < 40 else 6))

    # Vertical hiragana とまれ centered at x=9..22, y=11..44
    _stamp_white_glyph(cv, 9, 11, KANA_TOMARE[0])  # と (y=11..20)
    _stamp_white_glyph(cv, 9, 23, KANA_TOMARE[1])  # ま (y=23..32)
    _stamp_white_glyph(cv, 9, 35, KANA_TOMARE[2])  # れ (y=35..44)
    return cv


SAKURA_MANHOLE_16: list[str] = [
    "................",
    ".....RRRRRR.....",
    "...RRiiiiiiRR...",
    "..RiiTTTTTTiiR..",
    "..RiTTTPPTTTiR..",
    ".RiTPPTPPTPPTiR.",
    ".RiTPPTppTPPTiR.",
    ".KKiTppYYppTiKK.",
    ".KKiTTTYYTTTiKK.",
    ".RiTTppTTppTTiR.",
    ".RiTTPPTTPPTTiR.",
    "..RiTPPTTPPTiR..",
    "..RiiTTTTTTiiR..",
    "...RRiiiiiiRR...",
    ".....RRRRRR.....",
    "................",
]


def make_manhole_sakura() -> Canvas:
    """6. jp-ogv2-manhole-sakura.png (16x16, 1x1): Cast-iron sakura manhole cover (r=6.5px centered)."""
    grid = SAKURA_MANHOLE_16
    cv = Canvas(16, 16)
    for y in range(16):
        for x in range(16):
            ch = grid[y][x]
            if ch == ".":
                continue
            if ch == "R":
                # Outer cast-iron bezel shaded from NW light to SE shadow
                lit = (x + y) <= 13
                mid = (x + y) <= 17
                cv.p(x, y, C("steel", 3) if lit else (C("kuro", 2) if mid else C("kuro", 0)))
            elif ch == "K":
                # West/East cast-iron lifting keyhole notches (鍵穴)
                if x in (1, 14):
                    cv.p(x, y, C("kuro", 0))
                else:
                    cv.p(x, y, C("steel", 4 if y == 7 else 2))
            elif ch == "i":
                # Inner cast-iron cloisonne ring
                cv.p(x, y, C("kuro", 1 if (x + y) > 14 else 2))
            elif ch == "T":
                # Municipal teal enamel inlay with subtle radial sheen
                dist2 = (x - 7.5) ** 2 + (y - 7.5) ** 2
                if dist2 > 14.5:
                    cv.p(x, y, C("teal", 2))
                elif (x + y) % 3 == 0:
                    cv.p(x, y, C("teal", 4))
                else:
                    cv.p(x, y, C("teal", 3))
            elif ch == "P":
                # Delicate pink/cream outer sakura blossom lobes
                is_tip = (y == 4) or (y in (5, 11) and x in (4, 11, 5, 10))
                cv.p(x, y, C("cream", 6) if (y == 4 and x == 7) else (C("pink", 5) if is_tip else C("pink", 4)))
            elif ch == "p":
                # Deeper sakura rose inner throat
                cv.p(x, y, C("pink", 3))
            elif ch == "Y":
                # Warm golden-cream stamen heart (2x2)
                if (x, y) == (7, 7):
                    cv.p(x, y, C("cream", 6))
                elif (x, y) == (8, 8):
                    cv.p(x, y, C("orange", 4))
                else:
                    cv.p(x, y, C("yellow", 4))
    return cv


def main() -> int:
    allowed = load_palette(PALETTE_PATH)
    jobs = [
        ("jp-ogv2-road-rosokutai-h.png", (48, 16), make_rosokutai_h),
        ("jp-ogv2-road-rosokutai-v.png", (16, 48), make_rosokutai_v),
        ("jp-ogv2-sokkou-grate-strip.png", (32, 16), make_sokkou_grate_strip),
        ("jp-ogv2-road-30-orange.png", (32, 48), make_road_30_orange),
        ("jp-ogv2-road-tomare-tate.png", (32, 48), make_road_tomare_tate),
        ("jp-ogv2-manhole-sakura.png", (16, 16), make_manhole_sakura),
    ]

    all_ok = True
    for filename, expected_size, builder in jobs:
        out_path = OUT_DIR / filename
        cv = builder()
        assert (cv.w, cv.h) == expected_size, f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:32s} | {rep.width:2d}x{rep.height:2d} | opaque={rep.opaque_pixels:4d} "
            f"| colors={rep.unique_colors:2d} | pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} | sha256={rep.pixel_sha256} | {status}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
