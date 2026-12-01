#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G27) — Murim-Wuxia Grand Jianghu Buildings A.

Handcrafted 3/4 Wuxia architectural pixel-art generator strictly locked to
`palettes/murim-wuxia.json` (`pv=0`, `av=0`, `pure_black=0`), featuring:
  - Material-specific `[0]` ramp contours (`kawara[0]`, `red[0]`, `wood[0]`,
    `stone[0]`, `pink[0]`, `teal[0]`, `ibushi[0]`, `darkwood[0]`) — ZERO crude
    black boxes and ZERO fake `333` squiggles on plaques.
  - Authentic bitmap Hanja calligraphy strokes (`龍門`, `鏢`, `客棧`, `酒`,
    `紅樓`, `鬼市`, `當`) with gilded bevels and lacquered cloud-stud frames.
  - Sweeping 3/4 upturned Chinese flying-eave (`飛簷歇山`) tiled roofs (36-44%
    visual roof height) with staggered barrel-tile (`筒瓦`) ribs, round eave
    end-caps (`瓦當`), sculpted ridge finials (`鴟吻`), dougong corbel brackets
    (`斗栱`) casting crisp 2px eave shadows, warm interior storytelling windows,
    and centered south entrances (`dx = (w - 2) // 2`).

Generates ONLY these 4 signature Jianghu buildings:
  1. mu-w12-escort-bureau.png      (8x7 = 128x112px) — 용문표국 본채 대문
  2. mu-w12-grand-inn-2f.png       (8x8 = 128x128px) — 용문객잔 이층 대주루
  3. mu-w12-courtesan-pavilion.png (7x7 = 112x112px) — 취홍루 강남 화방 기루
  4. mu-w12-black-market-den.png   (6x6 =  96x96px)  — 귀시 암시장 비밀 전당포
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_STAGE_DIR = ROOT / "tiledata" / "murim-wuxia" / "ogv2-w12" / "_stage_g27"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with ramp-aware Wuxia architectural helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def darken(self, x: int, y: int, steps: int = 1, floor_idx: int = 1) -> None:
        cur = self.get(x, y)
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(min(idx, floor_idx), idx - steps)))

    def lighten(self, x: int, y: int, steps: int = 1) -> None:
        cur = self.get(x, y)
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, idx + steps))

    def ground_shadow_band(
        self, x0: int, x1: int, y_base: int, depth: int = 3
    ) -> None:
        """Opaque 2-tone ground contact shadow cast to SE (zero semi-alpha)."""
        for dy in range(depth):
            y = y_base + dy
            col = C("pavement", 0 if dy == 0 else 1)
            lx = x0 + (1 if dy == 0 else 3)
            rx = x1 + (2 if dy < depth - 1 else 1)
            for x in range(lx, rx + 1):
                self.p_under(x, y, col)

    def bitmap_glyph(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        fg: Color,
        bevel: Color | None = None,
        shadow: Color | None = None,
    ) -> None:
        """Render crisp bitmap calligraphy with optional 1px drop-shadow & highlight."""
        if shadow is not None:
            for ry, row in enumerate(rows):
                for rx, ch in enumerate(row):
                    if ch != ".":
                        self.p(ox + rx + 1, oy + ry + 1, shadow)
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "1":
                    self.p(ox + rx, oy + ry, fg)
                elif ch == "2" and bevel is not None:
                    self.p(ox + rx, oy + ry, bevel)
                elif ch == "2":
                    self.p(ox + rx, oy + ry, fg)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        img.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path)


# ==============================================================================
# Language-Universal Carved Wuxia Pictogram Emblems (Multilingual Mode 1)
# ==============================================================================
def draw_emblem_plaque_frame(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    frame_ramp: str = "red",
    trim_ramp: str = "orange",
    bg_ramp: str = "kuro",
) -> None:
    """Sculpt a carved Jianghu signboard (`匾額`) frame with gilded corner bosses."""
    cv.rect(x0, y0, x1, y1, C(frame_ramp, 0))
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, C(frame_ramp, 3))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C(trim_ramp, 4))
    cv.hline(x0 + 1, x1 - 1, y1 - 1, C("cha", 4) if trim_ramp == "orange" else C(trim_ramp, 2))
    cv.vline(x0 + 1, y0 + 1, y1 - 1, C(trim_ramp, 4))
    cv.vline(x1 - 1, y0 + 1, y1 - 1, C("cha", 4) if trim_ramp == "orange" else C(trim_ramp, 2))

    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            cv.p(x, y, C(bg_ramp, 0 if (x + y) % 5 != 0 else 1))

    for sx in (x0 + 1, x1 - 1):
        for sy in (y0 + 1, y1 - 1):
            cv.p(sx, sy, C(trim_ramp, 5))


def draw_escort_dragon_dart_plaque(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Gilded Coiled Dragon & Escort Dart-Flag Emblem inside darkwood/lacquer plaque (x=46..81, y=61..76)."""
    draw_emblem_plaque_frame(cv, x0, y0, x1, y1, frame_ramp="red", trim_ramp="orange", bg_ramp="kuro")
    # Inner field: x=48..79 (32px), y=63..74 (12px)
    # Left-center (x=49..65, y=63..74): Gilded Coiled Dragon (`盤龍`) + Flaming Crimson Pearl
    dragon_rows = [
        "..hGGg...hh......",  # y=63: swept horns & dorsal crest
        ".hGGGGg.hGGMR....",  # y=64: horned dragon head + jaws facing flaming pearl
        "hGGd.dGghGGRYR...",  # y=65: fierce dragon brow & glowing crimson-gold pearl
        "hGGgggGG..dMR....",  # y=66: whiskered jaw & pearl aura
        ".dGGGGd...hGGg...",  # y=67: muscular S-neck & foreclaw reaching up
        "..hGGGghhGGGGGg..",  # y=68: coiled scaled torso
        ".hGGGGGGGGd.dGGg.",  # y=69: sunlit golden scales
        "hGGd..dGGd...hGG.",  # y=70: coiled belly arch
        "hGGg...hGg..hGGd.",  # y=71: lower coil & hind claw
        ".dGGGGGGGghGGGg..",  # y=72: sweeping tail coil
        "..ddgggggGGGGd...",  # y=73: gilded tail fin
    ]
    legend = {
        "Y": C("orange", 5),
        "h": C("orange", 5),
        "G": C("orange", 4),
        "g": C("cha", 6),
        "d": C("cha", 3),
        "R": C("red", 4),
        "M": C("red", 2),
    }
    for ry, row in enumerate(dragon_rows):
        for rx, ch in enumerate(row):
            if ch in legend:
                cv.p(x0 + 3 + rx, y0 + 2 + ry, legend[ch])

    # Right (x=67..78, y=63..74): Gleaming Escort Spear-Dart & Notched Crimson-Gold Escort Flag (`鏢旗`)
    dart_flag_rows = [
        "..W........",  # y=63: gleaming steel spear-dart point
        ".WSs.......",  # y=64: diamond dart blade
        "..YRRRRyy..",  # y=65: gold collar + notched escort pennant top
        "..cRRRRRRy.",  # y=66: crimson silk flag
        "..cRRYYRR..",  # y=67: gold escort crest bar + swallowtail notch
        "..cRRRRRRy.",  # y=68: crimson silk flag
        "..cRRRRyy..",  # y=69: serrated lower pennant border
        "..c.rr.....",  # y=70: red silk tassel + cedar shaft
        "..c........",  # y=71: shaft
        ".WcS.......",  # y=72: crossed secondary throwing dart glint!
        "..c.s......",  # y=73: dart butt
    ]
    df_legend = {
        "W": C("white", 6),
        "S": C("steel", 5),
        "s": C("steel", 3),
        "Y": C("orange", 5),
        "y": C("orange", 4),
        "R": C("red", 4),
        "r": C("red", 2),
        "c": C("cha", 6),
    }
    for ry, row in enumerate(dart_flag_rows):
        for rx, ch in enumerate(row):
            if ch in df_legend:
                cv.p(x0 + 21 + rx, y0 + 2 + ry, df_legend[ch])


def draw_escort_banner_dragon_crest(cv: Canvas, ox: int, oy: int) -> None:
    """11x11 Gilded Dragon Crest inside the navy-and-gold flagpole medallion."""
    crest_rows = [
        "..hGGg.hR..",
        ".hGGGGhRYR.",
        "hGGd.GGhR..",
        "hGGg..dGg..",
        ".dGGGGGGg..",
        "..hGGGGGGg.",
        ".hGGd..hGG.",
        "hGGg...hGG.",
        "hGGg..hGGd.",
        ".dGGGGGGd..",
        "..ddggdd...",
    ]
    legend = {
        "Y": C("orange", 5),
        "h": C("orange", 5),
        "G": C("orange", 4),
        "g": C("cha", 6),
        "d": C("cha", 3),
        "R": C("red", 4),
    }
    for ry, row in enumerate(crest_rows):
        for rx, ch in enumerate(row):
            if ch in legend:
                cv.p(ox + rx, oy + ry, legend[ch])


def draw_inn_gourd_bowl_plaque(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Golden Wine Gourd & Steaming Banquet Bowl Plaque Emblem (x=45..82, y=74..89)."""
    draw_emblem_plaque_frame(cv, x0, y0, x1, y1, frame_ramp="red", trim_ramp="orange", bg_ramp="kuro")
    # Left (x=49..60, y=76..87): Plump Tilted Golden Double-Bulb Wine Gourd (`金酒葫蘆`) with Red Ribbon
    gourd_rows = [
        "....rr.....",  # y=76: crimson stopper
        "...hGGg....",  # y=77: upper gourd bulb
        "..hWGGGg...",  # y=78: specular glint on upper bulb
        "...hGGd....",  # y=79: upper taper
        "..rRRRRrr..",  # y=80: tied scarlet silk waist ribbon + fluttering bow
        "..hGGGGg.r.",  # y=81: lower plump gourd shoulder + ribbon tail
        ".hWGGGGGg..",  # y=82: sunlit golden belly
        ".hGGGGGGd..",  # y=83: warm bronze-gold belly
        ".gGGGGGGd..",  # y=84: lower belly
        "..gGGGGd...",  # y=85: rounded base
        "...dddd....",  # y=86: gourd foot shadow
    ]
    g_legend = {
        "W": C("white", 6),
        "h": C("orange", 5),
        "G": C("orange", 4),
        "g": C("cha", 6),
        "d": C("cha", 3),
        "R": C("red", 4),
        "r": C("red", 3),
    }
    for ry, row in enumerate(gourd_rows):
        for rx, ch in enumerate(row):
            if ch in g_legend:
                cv.p(x0 + 4 + rx, y0 + 2 + ry, g_legend[ch])

    # Right (x=62..77, y=76..87): Steaming Celadon Wine/Noodle Bowl + Golden Chopsticks
    bowl_rows = [
        "...s...S......",  # y=76: curling aromatic steam wisps
        "..S...s..cc...",  # y=77: steam + angled golden chopsticks
        "...s..S.cc....",  # y=78: steam + chopsticks
        ".WWWWWWWWWWWW.",  # y=79: sunlit porcelain/celadon bowl lip
        ".tTTTTTTTTTTd.",  # y=80: celadon upper band
        ".tTTYYYYYYTTd.",  # y=81: golden key-fret band across bowl
        "..tTTTTTTTTd..",  # y=82: rounded celadon belly
        "...tTTTTTTd...",  # y=83: lower bowl taper
        "....tTTTTd....",  # y=84: bowl base
        "....yYYYYg....",  # y=85: gilded porcelain foot ring
        ".....dddd.....",  # y=86: shadow
    ]
    b_legend = {
        "S": C("white", 6),
        "s": C("coolwhite", 4),
        "c": C("cha", 7),
        "W": C("white", 6),
        "T": C("teal", 4),
        "t": C("teal", 5),
        "d": C("teal", 2),
        "Y": C("orange", 4),
        "y": C("orange", 5),
        "g": C("cha", 5),
    }
    for ry, row in enumerate(bowl_rows):
        for rx, ch in enumerate(row):
            if ch in b_legend:
                cv.p(x0 + 18 + rx, y0 + 2 + ry, b_legend[ch])


def draw_inn_pennant_gourd_motif(cv: Canvas, ox: int, oy: int) -> None:
    """9x13 Crimson-and-Gold Double-Gourd Motif on the swaying cream silk wine pennant."""
    rows = [
        "...rrr...",
        "..bYYYb..",
        "..bWYGbb.",
        "...bYb...",
        ".rrRRRrr.",
        "..bYYYbr.",
        ".bWYYYYb.",
        ".bYYYYGb.",
        ".bYYYGGb.",
        "..bGGGb..",
        "...bbb...",
    ]
    legend = {
        "W": C("white", 6),
        "Y": C("orange", 5),
        "G": C("cha", 6),
        "b": C("brick", 1),
        "R": C("red", 4),
        "r": C("red", 3),
    }
    for ry, row in enumerate(rows):
        for rx, ch in enumerate(row):
            if ch in legend:
                cv.p(ox + rx, oy + ry, legend[ch])


def draw_courtesan_peony_pipa_plaque(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Crimson Peony-Lotus Blossom & Pipa Lute Plaque Emblem (x=37..74, y=64..79)."""
    draw_emblem_plaque_frame(cv, x0, y0, x1, y1, frame_ramp="aka", trim_ramp="orange", bg_ramp="kuro")
    # Left (x=40..54, y=66..77): Lush Multi-Petaled Crimson & Blush Peony-Lotus Blossom (`牡丹蓮花`)
    peony_rows = [
        "....pPPp..pPp..",  # y=66: upper peony crown petals
        "..pPPWWPppPWPp.",  # y=67: blush-white sunlit inner petals
        ".pPPRRRRPPRRRPp",  # y=68: rich crimson outer petals
        ".pPRRYYYRPRRRp.",  # y=69: golden stamen heart (`花蕊`)
        "..pPRYYYRPRRp..",  # y=70: golden heart & layered petals
        ".fFPRRRRRRRPFf.",  # y=71: lush lower crimson lotus-peony bowl + jade leaves
        "fFFf.pPRRPp.fFF",  # y=72: spreading jade-emerald calyx leaves
        ".ff...pPPp...ff",  # y=73: lower petal tip & leaf tips
    ]
    p_legend = {
        "W": C("white", 6),
        "P": C("pink", 5),
        "p": C("pink", 3),
        "R": C("red", 4),
        "Y": C("orange", 5),
        "F": C("teal", 5),
        "f": C("foliage", 4),
    }
    for ry, row in enumerate(peony_rows):
        for rx, ch in enumerate(row):
            if ch in p_legend:
                cv.p(x0 + 3 + rx, y0 + 3 + ry, p_legend[ch])

    # Right (x=56..71, y=66..77): Angled Carved Rosewood & Ivory Pipa Lute (`琵琶`) + Silk Ribbon
    pipa_rows = [
        "...........yYY.",  # y=66: scrolled golden pipa pegbox (`琴頭`)
        "..........yGGr.",  # y=67: tuning pegs + fluttering red silk ribbon
        ".........yGG..r",  # y=68: fretted pipa neck (`琴頸`) + ribbon
        ".....aaayGG....",  # y=69: upper rosewood lute shoulder
        "...aaCCCGGa....",  # y=70: pear-shaped ivory/paulownia soundboard
        "..aCCsYssCa....",  # y=71: golden strings & bridge (`覆手`) across belly
        "..aCCssYsCa....",  # y=72: sunlit soundboard & strings
        "...aaCCCCa.....",  # y=73: rounded lower lute bout
        "....aaaaa......",  # y=74: rosewood base contour
    ]
    l_legend = {
        "Y": C("orange", 5),
        "y": C("orange", 4),
        "G": C("cha", 6),
        "a": C("aka", 3),
        "C": C("cha", 7),
        "s": C("darkwood", 2),
        "r": C("pink", 4),
    }
    for ry, row in enumerate(pipa_rows):
        for rx, ch in enumerate(row):
            if ch in l_legend:
                cv.p(x0 + 19 + rx, y0 + 2 + ry, l_legend[ch])


def draw_black_market_mask_coin_plaque(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Shadow Mask & Square-Hole Bronze Coin Emblem (x=31..64, y=36..50)."""
    draw_emblem_plaque_frame(cv, x0, y0, x1, y1, frame_ramp="darkwood", trim_ramp="cha", bg_ramp="kuro")
    # Left (x=34..46, y=38..48): Horned Ghost-Market Shadow Mask (`鬼面`) with Jade-Fire Eyes
    mask_rows = [
        "h.........h",  # y=38: curved demon horn tips
        "Hh..mmm..hH",  # y=39: swept horns + bone brow
        ".HMMMMMMMm.",  # y=40: sculpted pale shadow-mask forehead
        ".mMTTmTTMm.",  # y=41: glowing jade-fire eyes (`鬼火眼`)!
        ".mMJTmTJMm.",  # y=42: bright emerald pupils
        "..mMMMMMm..",  # y=43: sharp cheekbones
        "..mWMWMWm..",  # y=44: bared ivory fangs!
        "...mmmmm...",  # y=45: pointed chin
    ]
    m_legend = {
        "H": C("cha", 6),
        "h": C("cha", 4),
        "M": C("ibushi", 6),
        "m": C("ibushi", 3),
        "T": C("teal", 5),
        "J": C("foliage", 6),
        "W": C("white", 6),
    }
    for ry, row in enumerate(mask_rows):
        for rx, ch in enumerate(row):
            if ch in m_legend:
                cv.p(x0 + 4 + rx, y0 + 3 + ry, m_legend[ch])

    # Right (x=49..60, y=38..48): Square-Hole Antique Bronze Coin (`方孔銅錢`) + Verdigris & Cord
    coin_rows = [
        "...hGGGh...",  # y=38: round bronze top rim
        "..hGGtGGg..",  # y=39: bronze rim + verdigris speck
        ".hGyyyyyGg.",  # y=40: raised square inner bezel top
        ".GYy...yGd.",  # y=41: 3x3 square hole (`方孔`)!
        "rGYy...yGdr",  # y=42: square hole + red silk cord
        ".GYy...yGd.",  # y=43: square hole
        ".gGyyyyyGd.",  # y=44: raised square inner bezel bottom
        "..gGGtGGd..",  # y=45: lower bronze field
        "...ggggd...",  # y=46: lower bronze rim
    ]
    c_legend = {
        "Y": C("orange", 5),
        "y": C("orange", 4),
        "h": C("cha", 7),
        "G": C("cha", 5),
        "g": C("cha", 4),
        "d": C("cha", 2),
        "t": C("teal", 4),
        "r": C("red", 3),
    }
    for ry, row in enumerate(coin_rows):
        for rx, ch in enumerate(row):
            if ch in c_legend:
                cv.p(x0 + 18 + rx, y0 + 2 + ry, c_legend[ch])


# ==============================================================================
# Shared Wuxia Architectural Sculpting Primitives
# ==============================================================================
def draw_flying_eave_roof(
    cv: Canvas,
    *,
    rx0: int,
    rx1: int,
    ry0: int,
    ry1: int,
    flare_px: int,
    wing_upturn: int = 3,
    tile_ramp: str = "kawara",
    hip_ramp: str | None = None,
    finial_ramp: str = "yellow",
    drip_bead_ramp: str | None = None,
    draw_ridge: bool = True,
    moss_patches: list[tuple[int, int]] | None = None,
    seed: int = 101,
) -> dict[int, int]:
    """Sculpt a 3/4 Chinese Xieshan/Wudian flying-eave (`飛簷`) barrel-tile roof.

    Returns `{x: eave_bottom_y}` across the full flared width so callers can
    tuck dougong corbel brackets and 2px eave shadows seamlessly underneath.
    """
    h_span = max(1, ry1 - ry0)
    hr = hip_ramp or tile_ramp
    bead_r = drip_bead_ramp or tile_ramp
    max_t = len(R[tile_ramp]) - 1

    # Precompute curved eave bottom profile (cat-back sweep + upturned corners)
    full_x0 = rx0 - flare_px
    full_x1 = rx1 + flare_px
    cx = 0.5 * (rx0 + rx1)
    half_full = max(1.0, 0.5 * (full_x1 - full_x0))

    eave_y_map: dict[int, int] = {}
    for x in range(full_x0, full_x1 + 1):
        norm_dx = abs(x - cx) / half_full
        if norm_dx > 0.72 and wing_upturn > 0:
            u = (norm_dx - 0.72) / 0.28
            lift = int(round(wing_upturn * (u ** 1.7)))
        else:
            lift = 0
        eave_y_map[x] = ry1 - lift

    # Sculpt slope row by row with staggered barrel-tile ribs & course overlaps
    for y in range(ry0, ry1 + 2):
        t = min(1.0, max(0.0, (y - ry0) / h_span))
        cur_flare = int(round(flare_px * (0.62 * t + 0.38 * (t ** 1.9))))
        lx = rx0 - cur_flare
        rx = rx1 + cur_flare

        course_idx = (y - ry0) // 4
        course_sub = (y - ry0) % 4

        for x in range(lx, rx + 1):
            ey = eave_y_map.get(x, ry1)
            if y > ey:
                continue

            # Outer silhouette contour uses material ramp[0]
            if x == lx or x == rx:
                cv.p(x, y, C(hr, 0))
                continue

            # Diagonal hip ridges (`垂脊`) sweeping from ridge ends to flying tips
            on_left_hip = lx + 1 <= x <= lx + 2
            on_right_hip = rx - 2 <= x <= rx - 1
            if on_left_hip or on_right_hip:
                if on_left_hip:
                    hip_i = 5 if x == lx + 1 else 3
                else:
                    hip_i = 4 if x == rx - 2 else 2
                if (y - ry0) % 3 == 0:
                    hip_i += 1
                cv.p(x, y, C(hr, min(len(R[hr]) - 1, hip_i)))
                continue

            # Bottom drip edge (`瓦當` eave tiles + dark under-lip)
            if y == ey:
                rib_mod = (x - int(cx)) % 4
                if rib_mod in (1, 2):
                    cv.p(x, y, C(tile_ramp, 0))
                else:
                    cv.p(x, y, C(hr, 0))
                continue
            if y == ey - 1:
                rib_mod = (x - int(cx)) % 4
                if rib_mod == 1:
                    cv.p(x, y, C(bead_r, min(len(R[bead_r]) - 1, 6 if bead_r == tile_ramp else 4)))
                elif rib_mod == 2:
                    cv.p(x, y, C(bead_r, min(len(R[bead_r]) - 1, 5 if bead_r == tile_ramp else 3)))
                else:
                    cv.p(x, y, C(tile_ramp, 1))
                continue

            # Barrel-tile (`筒瓦`) vertical ribs every 4px + concave pan-tile (`板瓦`) troughs
            rib_mod = (x + (course_idx % 2 == 0) * 0) % 4
            n = _hnoise(x // 4, course_idx, seed)
            # NW sunlight bias: slightly brighter on upper-left slope, deeper toward SE
            sun_bias = 1 if (x < cx - 6 and t < 0.58) else (0 if x < cx + 18 else -1)
            weathered = 1 if n > 232 else (-1 if n < 24 else 0)

            if rib_mod == 1:
                # Sunlit left crown of barrel tile
                idx = 5 + sun_bias + weathered
                if course_sub == 3:
                    idx = max(2, idx - 2)  # Horizontal course overlap lip shadow
            elif rib_mod == 2:
                # Mid-right slope of barrel tile
                idx = 4 + sun_bias + weathered
                if course_sub == 0:
                    idx = min(max_t - 1, idx + 1)
                elif course_sub == 3:
                    idx = max(1, idx - 2)
            elif rib_mod == 3:
                # Deep shadow trough between barrel ribs
                idx = 1 + max(0, sun_bias)
                if course_sub == 3:
                    idx = 0
            else:
                # Concave pan-tile valley (`板瓦`)
                idx = 2 + sun_bias + (1 if course_sub == 1 else 0)
                if course_sub == 3:
                    idx = max(1, idx - 1)

            cv.p(x, y, C(tile_ramp, max(0, min(max_t - 1, idx))))

    # Imperial corner eave beastlets (`走獸`) perched along flying wing tips
    for side in (-1, 1):
        tip_x = full_x0 + 1 if side < 0 else full_x1 - 1
        tip_y = eave_y_map[tip_x]
        for b_idx in range(3):
            bx = tip_x - side * (2 + b_idx * 3)
            by = tip_y - 2 - (2 - b_idx) // 2
            cv.p(bx, by - 1, C(finial_ramp, 5 if b_idx == 0 else 4))
            cv.p(bx, by, C(finial_ramp, 2))

    # Optional moss tufts nestled along damp tile courses
    if moss_patches:
        for mx, my in moss_patches:
            for dx, dy, mi in (
                (0, 0, 3), (1, 0, 4), (2, 0, 2),
                (-1, 1, 2), (0, 1, 4), (1, 1, 3), (3, 1, 1),
            ):
                if cv.get(mx + dx, my + dy)[3] == 255:
                    cv.p(mx + dx, my + dy, C("moss", mi))

    # Main horizontal ridge (`正脊`) + sculpted `鴟吻` dragon/phoenix finials
    if draw_ridge:
        cv.hline(rx0, rx1, ry0 - 2, C(tile_ramp, 0))
        for x in range(rx0 + 1, rx1):
            seg = (x - rx0) % 5
            cv.p(x, ry0 - 1, C(tile_ramp, 6 if seg in (1, 2) else 4))
            cv.p(x, ry0, C(tile_ramp, 3 if seg != 0 else 1))
            cv.p(x, ry0 + 1, C(tile_ramp, 1))

        # Left & right `鴟吻` (dragon-tail ridge finials)
        for side, fx in ((-1, rx0), (1, rx1)):
            # Outer dark contour + curled golden/glazed tail
            cv.p(fx, ry0, C(finial_ramp, 0))
            cv.p(fx, ry0 - 1, C(finial_ramp, 2))
            cv.p(fx, ry0 - 2, C(finial_ramp, 4))
            cv.p(fx, ry0 - 3, C(finial_ramp, 5))
            cv.p(fx - side, ry0 - 4, C(finial_ramp, 5))
            cv.p(fx - side * 2, ry0 - 4, C(finial_ramp, 3))
            cv.p(fx - side, ry0 - 3, C(finial_ramp, 4))
            cv.p(fx - side, ry0 - 2, C(finial_ramp, 3))
            cv.p(fx - side * 2, ry0 - 2, C(finial_ramp, 2))
            cv.p(fx - side, ry0 - 1, C(finial_ramp, 1))

    return eave_y_map


def draw_front_baosha_gable(
    cv: Canvas,
    cx: int,
    apex_y: int,
    base_y: int,
    half_w: int,
    trim_ramp: str = "yellow",
    roof_ramp: str = "kawara",
    fill_ramp: str = "cedar",
) -> None:
    """Sculpt an ornate central `抱廈` / `歇山` decorative front gable (`博風板` + `懸魚`)."""
    h = max(1, base_y - apex_y)
    for y in range(apex_y, base_y + 1):
        t = (y - apex_y) / h
        hw = int(round(half_w * t))
        lx, rx = cx - hw, cx + hw
        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.p(x, y, C(roof_ramp, 0))
            elif x in (lx + 1, rx - 1):
                cv.p(x, y, C(trim_ramp, 4 if x < cx else 3))
            elif x in (lx + 2, rx - 2):
                cv.p(x, y, C(roof_ramp, 5 if x < cx else 3))
            else:
                # Recessed carved lattice/louvered wood tympanum (`山花板`)
                if (y - apex_y) % 2 == 0:
                    cv.p(x, y, C(fill_ramp, 4 if x <= cx else 3))
                else:
                    cv.p(x, y, C(fill_ramp, 2 if x <= cx else 1))

    # Gilded apex finial & hanging cloud-fish pendant (`懸魚`)
    cv.p(cx, apex_y - 1, C("yellow", 5))
    cv.p(cx, apex_y, C("yellow", 4))
    if h >= 8:
        cv.p(cx, apex_y + 3, C("yellow", 5))
        cv.p(cx - 1, apex_y + 4, C("yellow", 4))
        cv.p(cx, apex_y + 4, C("red", 4))
        cv.p(cx + 1, apex_y + 4, C("yellow", 3))
        cv.p(cx, apex_y + 5, C("yellow", 4))
    cv.hline(cx - half_w + 1, cx + half_w - 1, base_y, C(roof_ramp, 0))


def draw_dougong_frieze(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    bracket_ramp: str = "red",
    beam_ramp: str = "teal",
    spacing: int = 8,
) -> None:
    """Paint traditional `額枋` polychrome beam & `斗栱` corbel brackets + 2px shadow."""
    # Deep eave shadow directly under roof drip tiles
    cv.hline(x0, x1, y0, C("darkwood", 0))
    # Polychrome painted architrave (`青綠彩畫額枋`)
    for x in range(x0 + 1, x1):
        pat = (x - x0) % spacing
        if pat in (0, 1, 2):
            # Stepped `斗栱` corbel cluster
            cv.p(x, y0, C(bracket_ramp, 2 if pat != 1 else 4))
            cv.p(x, y0 + 1, C(bracket_ramp, 3 if pat == 1 else 1))
            cv.p(x, y0 + 2, C("yellow", 4) if pat == 1 else C(bracket_ramp, 0))
        else:
            cv.p(x, y0 + 1, C(beam_ramp, 3 if pat in (4, 5) else 1))
            cv.p(x, y0 + 2, C(beam_ramp, 0))


def draw_palace_lantern(
    cv: Canvas,
    cx: int,
    top_y: int,
    body_ramp: str = "red",
    core_ramp: str = "yellow",
    cap_ramp: str = "darkwood",
    tassel_ramp: str = "red",
) -> None:
    """Sculpt a glowing 7x11 silk Wuxia lantern with brass caps, ribs & tassel."""
    # Hanging iron/cord hook + top lacquered cap
    cv.p(cx, top_y, C(cap_ramp, 1))
    cv.hline(cx - 1, cx + 1, top_y + 1, C("yellow", 3))
    cv.hline(cx - 2, cx + 2, top_y + 2, C(cap_ramp, 0))
    # Plump glowing silk globe (y = top_y+3 .. top_y+7)
    rows = [
        (2, [1, 3, 5, 3, 1]),
        (3, [0, 2, 4, 5, 4, 2, 0]),
        (3, [0, 3, 5, 5, 5, 2, 0]),
        (3, [0, 2, 4, 5, 3, 1, 0]),
        (2, [1, 2, 4, 2, 1]),
    ]
    for ry, (hw, tones) in enumerate(rows):
        y = top_y + 3 + ry
        for i, tone in enumerate(tones):
            x = cx - hw + i
            if tone == 0:
                cv.p(x, y, C(body_ramp, 0))
            elif tone == 5:
                cv.p(x, y, C(core_ramp, 5 if (ry == 2 and x == cx) else 4))
            elif tone == 4:
                cv.p(x, y, C("orange", 4) if body_ramp == "red" else C(core_ramp, 3))
            else:
                cv.p(x, y, C(body_ramp, tone))
    # Bottom gilded rim + swinging silk tassel
    cv.hline(cx - 2, cx + 2, top_y + 8, C(cap_ramp, 0))
    cv.p(cx, top_y + 8, C("yellow", 4))
    cv.p(cx, top_y + 9, C(tassel_ramp, 4))
    cv.p(cx, top_y + 10, C(tassel_ramp, 3))
    cv.p(cx, top_y + 11, C(tassel_ramp, 2))


def draw_lacquer_plaque(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    glyphs: list[list[str]],
    *,
    frame_ramp: str = "red",
    trim_ramp: str = "yellow",
    bg_ramp: str = "kuro",
    fg_col: Color | None = None,
    bevel_col: Color | None = None,
    spacing: int = 2,
) -> None:
    """Sculpt a carved Jianghu signboard (`匾額`) with gold corner bosses & Hanja."""
    # Outer material contour & gilded bevel frame
    cv.rect(x0, y0, x1, y1, C(frame_ramp, 0))
    cv.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, C(frame_ramp, 3))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C(trim_ramp, 4))
    cv.hline(x0 + 1, x1 - 1, y1 - 1, C(trim_ramp, 2))
    cv.vline(x0 + 1, y0 + 1, y1 - 1, C(trim_ramp, 3))
    cv.vline(x1 - 1, y0 + 1, y1 - 1, C(trim_ramp, 2))

    # Deep lacquered recessed tablet board
    for y in range(y0 + 2, y1 - 1):
        for x in range(x0 + 2, x1 - 1):
            cv.p(x, y, C(bg_ramp, 0 if (x + y) % 5 != 0 else 1))

    # Corner brass cloud studs
    for sx in (x0 + 1, x1 - 1):
        for sy in (y0 + 1, y1 - 1):
            cv.p(sx, sy, C(trim_ramp, 5))

    # Center calligraphy glyphs inside plaque
    total_gw = sum(len(g[0]) for g in glyphs) + spacing * max(0, len(glyphs) - 1)
    gh = len(glyphs[0])
    gx = x0 + ((x1 - x0 + 1) - total_gw) // 2
    gy = y0 + ((y1 - y0 + 1) - gh) // 2

    fg = fg_col or C("yellow", 4)
    bev = bevel_col or C("yellow", 5)
    shd = C("yellow", 1) if trim_ramp == "yellow" else C(frame_ramp, 0)
    for g in glyphs:
        cv.bitmap_glyph(gx, gy, g, fg=fg, bevel=bev, shadow=shd)
        gx += len(g[0]) + spacing


def draw_ashlar_plinth(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    ramp: str = "stone",
    alt_ramp: str = "flagstone",
    seed: int = 77,
) -> None:
    """Sculpt coursed cut-granite foundation masonry (`須彌座`/`條石台基`)."""
    # Top coping slab
    cv.hline(x0, x1, y0, C(ramp, 0))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C(ramp, 6))
    cv.hline(x0 + 1, x1 - 1, y0 + 2, C(ramp, 4))

    course_h = 3
    cy = y0 + 3
    row_i = 0
    cx = (x0 + x1) // 2
    while cy <= y1 - 1:
        cy_end = min(y1 - 1, cy + course_h - 1)
        x = x0 + 1
        stagger = (row_i % 2) * 5
        first_w = 5 + stagger
        block_idx = 0
        while x <= x1 - 1:
            bw = first_w if block_idx == 0 else (8 + (_hnoise(x, cy, seed) % 4))
            bx1 = min(x1 - 1, x + bw - 1)
            use_alt = (_hnoise(x, cy, seed + 19) % 4 == 0)
            br = alt_ramp if use_alt else ramp
            max_i = len(R[br]) - 1
            shade = 0 if x < cx + 10 else -1
            for sy in range(cy, cy_end + 1):
                for sx in range(x, bx1 + 1):
                    if sy == cy_end or sx == bx1:
                        col = C(ramp, max(1, 2 + shade))
                    elif sy == cy:
                        col = C(br, max(2, min(max_i, 5 + shade)))
                    elif sx == x:
                        col = C(br, max(2, min(max_i, 4 + shade)))
                    else:
                        v = 4 if _hnoise(sx, sy, seed + 3) < 150 else 3
                        col = C(br, max(1, min(max_i, v + shade)))
                    cv.p(sx, sy, col)
            x = bx1 + 1
            block_idx += 1
        cy = cy_end + 1
        row_i += 1

    # Material-specific [0] outer plinth borders
    cv.vline(x0, y0, y1, C(ramp, 0))
    cv.vline(x1, y0, y1, C(ramp, 0))
    cv.hline(x0, x1, y1, C(ramp, 0))


def draw_stone_stairs(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    steps: int = 3,
    step_h: int = 3,
    ramp: str = "stone",
) -> None:
    """Sculpt 3D stone approach stairs (`踏道`) flanked by cheek-wall curbs (`垂帶石`)."""
    total_h = steps * step_h
    y1 = y0 + total_h - 1
    # Sloped side cheek-blocks (`垂帶`)
    for y in range(y0, y1 + 1):
        for lx in (x0, x0 + 1, x0 + 2):
            cv.p(lx, y, C(ramp, 0 if lx == x0 else (6 if lx == x0 + 1 else 4)))
        for rx in (x1 - 2, x1 - 1, x1):
            cv.p(rx, y, C(ramp, 0 if rx == x1 else (5 if rx == x1 - 2 else 3)))
    cv.hline(x0, x1, y1, C(ramp, 0))

    # Individual sunlit treads & shadowed risers
    for s in range(steps):
        sy = y0 + s * step_h
        cv.hline(x0 + 3, x1 - 3, sy, C(ramp, 6 if s == 0 else 5))
        if step_h >= 2:
            cv.hline(x0 + 3, x1 - 3, sy + 1, C(ramp, 4))
        if step_h >= 3:
            cv.hline(x0 + 3, x1 - 3, sy + 2, C(ramp, 1 if s < steps - 1 else 0))
        # Subtle slab joints
        for jx in range(x0 + 9, x1 - 5, 8):
            cv.p(jx, sy, C(ramp, 4))


def draw_lacquer_pillar(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    ramp: str = "red",
    with_stone_base: bool = True,
) -> None:
    """Sculpt a cylindrical vermilion/wood Wuxia pillar + carved stone drum base (`柱礎`)."""
    by1 = y1 - 3 if with_stone_base else y1
    w = x1 - x0 + 1
    for y in range(y0, by1 + 1):
        eave_shade = -1 if y < y0 + 3 else 0
        for dx in range(w):
            x = x0 + dx
            if dx == 0 or dx == w - 1:
                col = C(ramp, 0)
            elif dx == 1:
                col = C(ramp, max(1, 4 + eave_shade))
            elif dx == 2 and w >= 5:
                col = C(ramp, max(1, 3 + eave_shade))
            else:
                col = C(ramp, max(1, 2 + eave_shade))
            cv.p(x, y, col)

    if with_stone_base:
        # Carved `柱礎` drum stone plinth
        cv.hline(x0 - 1, x1 + 1, y1 - 2, C("stone", 0))
        cv.hline(x0, x1, y1 - 2, C("stone", 5))
        cv.hline(x0 - 1, x1 + 1, y1 - 1, C("stone", 4))
        cv.p(x0 - 1, y1 - 1, C("stone", 0))
        cv.p(x1 + 1, y1 - 1, C("stone", 0))
        cv.hline(x0 - 1, x1 + 1, y1, C("stone", 0))


# ==============================================================================
# 1. mu-w12-escort-bureau.png (8x7 = 128x112px) — 용문표국 본채 대문
# ==============================================================================
def _draw_guardian_stone_lion(
    cv: Canvas, cx: int, base_y: int, facing_right: bool
) -> None:
    """Sculpt a 3D seated Chinese stone guardian lion (`石獅子`) on lotus pedestal.

    Total footprint ~11x20px (`y = base_y-19 .. base_y`): curly mane, open jaw,
    scarlet neck ribbon with brass bell, paw on brocade sphere/cub, and carved
    sumeru lotus pedestal (`須彌蓮座`).
    """
    d = 1 if facing_right else -1
    # 1. Carved lotus pedestal (`y = base_y-6 .. base_y`)
    cv.rect(cx - 5, base_y - 6, cx + 5, base_y, C("stone", 0))
    cv.hline(cx - 4, cx + 4, base_y - 6, C("stone", 6))
    cv.hline(cx - 4, cx + 4, base_y - 5, C("stone", 4))
    cv.hline(cx - 3, cx + 3, base_y - 4, C("stone", 2))
    # Recessed waist with carved relief dot
    cv.hline(cx - 4, cx + 4, base_y - 3, C("stone", 5))
    cv.p(cx, base_y - 3, C("stone", 6))
    cv.hline(cx - 4, cx + 4, base_y - 2, C("stone", 3))
    cv.hline(cx - 4, cx + 4, base_y - 1, C("stone", 4))

    # 2. Seated muscular lion torso & haunches (`y = base_y-13 .. base_y-7`)
    for dy, lx, rx, tones in [
        (-7, -4, 4, [0, 4, 5, 4, 3, 4, 5, 3, 0]),
        (-8, -4, 4, [0, 5, 5, 4, 2, 4, 4, 3, 0]),
        (-9, -4, 4, [0, 5, 6, 4, 3, 4, 3, 2, 0]),
        (-10, -4, 4, [0, 4, 5, 5, 4, 4, 3, 2, 0]),
        (-11, -3, 3, [0, 5, 5, 4, 4, 3, 0]),
        (-12, -4, 4, [0, 3, 5, 6, 5, 4, 3, 2, 0]),
    ]:
        y = base_y + dy
        for i, t in enumerate(tones):
            idx = i if facing_right else (len(tones) - 1 - i)
            cv.p(cx + lx + idx, y, C("stone", t))

    # Scarlet silk collar ribbon + golden bell (`紅綢銅鈴`, `y = base_y-12`)
    cv.hline(cx - 2, cx + 2, base_y - 12, C("red", 3))
    cv.p(cx + d, base_y - 12, C("yellow", 5))
    cv.p(cx - d * 2, base_y - 11, C("red", 4))

    # Raised front paw resting on carved brocade ball / cub (`x = cx + d*2`)
    bx = cx + d * 2
    cv.p(bx, base_y - 8, C("stone", 6))
    cv.p(bx + d, base_y - 8, C("stone", 4))
    cv.p(bx, base_y - 7, C("yellow", 3) if facing_right else C("stone", 5))

    # 3. Curly-maned lion head, glaring brow & roaring mouth (`y = base_y-19 .. base_y-13`)
    head_rows = [
        (-19, -2, 2, [0, 5, 6, 4, 0]),
        (-18, -3, 3, [0, 5, 6, 5, 6, 4, 0]),
        (-17, -4, 4, [0, 4, 6, 2, 5, 2, 5, 3, 0]),  # Glaring stone eyes
        (-16, -4, 4, [0, 5, 4, 6, 6, 5, 4, 3, 0]),  # Broad snub nose
        (-15, -4, 4, [0, 4, 5, 1, 5, 1, 4, 2, 0]),  # Open roaring jaw + pearl!
        (-14, -3, 3, [0, 4, 5, 4, 4, 3, 0]),
        (-13, -3, 3, [0, 3, 5, 4, 3, 2, 0]),
    ]
    for dy, lx, rx, tones in head_rows:
        y = base_y + dy
        for i, t in enumerate(tones):
            idx = i if facing_right else (len(tones) - 1 - i)
            cv.p(cx + lx + idx, y, C("stone", t))
    # Rolling stone pearl inside lion's mouth
    cv.p(cx + d, base_y - 15, C("stone", 6))


def build_escort_bureau() -> Canvas:
    """1. mu-w12-escort-bureau.png (8x7 = 128x112px): Dragon-Gate Armed Escort Bureau.

    Note: Preserves empty sky in unpinned upper-left corner tiles `(0,0),(1,0),
    (0,1),(1,1)` (`x<32, y<32`) and `(0,2)` (`x<16, y<48`) per `pins-append.json`.
    """
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. Opaque 2-Tone Ground Contact Shadow (`y = 108..110`)
    # ------------------------------------------------------------------
    cv.ground_shadow_band(4, 123, 108, depth=3)

    # ------------------------------------------------------------------
    # B. Upper Watchtower Pavilion (2F Sentry Loft, `x = 34..94`, `y = 2..41`)
    # ------------------------------------------------------------------
    # Dark interior loft backdrop behind lattice windows & bronze alarm gong
    cv.rect(39, 25, 88, 40, C("darkwood", 0))
    cv.rect(41, 26, 86, 39, C("darkwood", 1))

    # 2F Vermilion structural pillars
    for px0 in (38, 57, 68, 86):
        draw_lacquer_pillar(cv, px0, px0 + 3, 25, 39, ramp="red", with_stone_base=False)

    # 2F Warm-lit sentry lattice windows (`x = 43..55` & `x = 73..85`, `y = 27..36`)
    for wx0, wx1, has_sentry in ((43, 55, True), (73, 85, False)):
        cv.rect(wx0, 27, wx1, 36, C("wood", 0))
        for y in range(28, 36):
            for x in range(wx0 + 1, wx1):
                glow = 5 if y < 31 else (4 if y < 34 else 3)
                cv.p(x, y, C("yellow", glow) if glow >= 4 else C("orange", 4))
        if has_sentry:
            # Silhouette of vigilant escort bowman on watch
            cv.rect(wx0 + 5, 30, wx0 + 7, 31, C("darkwood", 1))
            cv.rect(wx0 + 4, 32, wx0 + 8, 35, C("darkwood", 2))
            cv.line(wx0 + 9, 29, wx0 + 9, 35, C("wood", 1))  # Spear shaft
        else:
            # Silhouette of upright halberd rack inside right watch window
            for sx in (wx0 + 3, wx0 + 6, wx0 + 9):
                cv.vline(sx, 29, 35, C("wood", 2))
                cv.p(sx, 29, C("steel", 5))
        # Fine cedar lattice mullions
        for gx in range(wx0 + 4, wx1, 4):
            cv.vline(gx, 28, 35, C("wood", 2))
        cv.hline(wx0 + 1, wx1 - 1, 31, C("wood", 2))
        cv.hline(wx0 + 1, wx1 - 1, 34, C("wood", 2))

    # Central 2F Golden Alarm Gong (`警世銅鑼`, `x = 61..67`, `y = 28..35`)
    cv.hline(61, 67, 27, C("wood", 3))
    for gy in range(29, 35):
        for gx in range(62, 67):
            dist = math.hypot(gx - 64.0, gy - 31.5)
            if dist <= 2.6:
                cv.p(gx, gy, C("yellow", 5 if dist < 1.2 else (4 if gx <= 64 else 3)))
    cv.p(64, 28, C("red", 3))

    # 2F Carved Wooden & Vermilion Balustrade (`尋杖欄杆`, `x = 36..91`, `y = 35..41`)
    cv.hline(36, 91, 35, C("red", 0))
    cv.hline(36, 91, 36, C("red", 4))
    for x in range(37, 91):
        if (x - 37) % 4 == 0:
            cv.vline(x, 36, 40, C("red", 3))
            cv.p(x, 35, C("yellow", 4))
        elif (x - 37) % 2 == 1:
            cv.p(x, 37, C("cedar", 4))
            cv.p(x, 38, C("cedar", 2))
            cv.p(x, 39, C("cedar", 4))
        else:
            cv.vline(x, 37, 39, C("darkwood", 0))
    cv.hline(36, 91, 40, C("wood", 2))
    cv.hline(36, 91, 41, C("wood", 0))

    # 2F Sweeping `kawara` Flying-Eave Roof (`x_ridge = 41..86`, `flare = 7` -> `34..93 >= 32`!)
    draw_flying_eave_roof(
        cv,
        rx0=41,
        rx1=86,
        ry0=6,
        ry1=25,
        flare_px=7,
        wing_upturn=3,
        tile_ramp="kawara",
        hip_ramp="kawara",
        finial_ramp="yellow",
        seed=201,
    )
    # Central golden flaming-pearl finial (`火珠寶頂`) atop 2F watchtower ridge (`y = 1..5`)
    cv.p(64, 1, C("yellow", 5))
    cv.hline(63, 65, 2, C("yellow", 5))
    cv.hline(63, 65, 3, C("yellow", 4))
    cv.p(62, 3, C("yellow", 2))
    cv.p(66, 3, C("yellow", 2))
    cv.hline(63, 65, 4, C("red", 3))
    draw_dougong_frieze(cv, 38, 89, 25, bracket_ramp="red", beam_ramp="teal", spacing=6)

    # ------------------------------------------------------------------
    # C. Fortified Courtyard Wing Walls & Main Gatehouse Structure (`y = 50..107`)
    # ------------------------------------------------------------------
    # Left (`x = 5..36`) & Right (`x = 91..119`) whitewashed stucco fortress wings
    for wx0, wx1 in ((5, 36), (91, 119)):
        for y in range(59, 88):
            eave_sh = -2 if y < 62 else (-1 if y == 62 else 0)
            for x in range(wx0 + 1, wx1):
                n = _hnoise(x, y, 303)
                base_i = 5 if x < 64 else 4
                if (x * 3 + y * 5) % 19 == 0 and n < 100:
                    base_i -= 1
                elif n > 230 and y > 63:
                    base_i += 1
                idx = max(1, min(6, base_i + eave_sh))
                ramp = "white" if n % 4 != 0 else "cream"
                cv.p(x, y, C(ramp, min(len(R[ramp]) - 1, idx)))
        # Material-colored outer edges (`white[0]` / `stone[0]`)
        cv.vline(wx0, 59, 87, C("white", 0))
        cv.vline(wx1, 59, 87, C("white", 0))

        # Battered granite dado wall base (`y = 88..100`)
        draw_ashlar_plinth(cv, wx0, wx1, 88, 100, ramp="stone", alt_ramp="pavement", seed=311)

    # Ornate Circular Martial Lattice Windows (`盤龍漏窗`) on left & right wings
    for wcx, wcy in ((20, 73), (99, 73)):
        for y in range(wcy - 6, wcy + 7):
            for x in range(wcx - 6, wcx + 7):
                dist = math.hypot(x - wcx, y - wcy)
                if 5.0 <= dist <= 6.3:
                    # Carved darkwood & brick-tile circular surround
                    cv.p(x, y, C("brick", 0 if dist > 5.7 else (4 if y < wcy else 2)))
                elif dist < 5.0:
                    # Warm interior courtyard lantern glow + lattice crossbars
                    if abs(x - wcx) == 0 or abs(y - wcy) == 0:
                        cv.p(x, y, C("red", 2))
                    elif abs(abs(x - wcx) - 3) == 0 and abs(y - wcy) <= 4:
                        cv.p(x, y, C("wood", 3))
                    elif abs(abs(y - wcy) - 3) == 0 and abs(x - wcx) <= 4:
                        cv.p(x, y, C("wood", 3))
                    else:
                        cv.p(x, y, C("yellow", 4 if dist < 2.8 else 3))

    # Wing-Wall Tiled Copings (`廊牆瓦頂`, `y = 50..59`: strictly `y >= 48` on left!)
    draw_flying_eave_roof(
        cv,
        rx0=6,
        rx1=34,
        ry0=51,
        ry1=58,
        flare_px=3,
        wing_upturn=2,
        tile_ramp="kawara",
        draw_ridge=False,
        seed=317,
    )
    cv.hline(5, 35, 50, C("kawara", 5))
    cv.hline(5, 35, 49, C("kawara", 0))

    draw_flying_eave_roof(
        cv,
        rx0=93,
        rx1=119,
        ry0=51,
        ry1=58,
        flare_px=3,
        wing_upturn=2,
        tile_ramp="kawara",
        draw_ridge=False,
        seed=319,
    )
    cv.hline(92, 120, 50, C("kawara", 4))
    cv.hline(92, 120, 49, C("kawara", 0))

    # ------------------------------------------------------------------
    # D. Central Grand Gatehouse Facade (`x = 34..93`, `y = 61..101`)
    # ------------------------------------------------------------------
    # Deep recessed gatehouse timber hall & lintel beams
    cv.rect(35, 61, 92, 100, C("darkwood", 0))
    cv.rect(36, 62, 91, 99, C("darkwood", 1))

    # Four massive vermilion gate pillars (`四柱大門`, outer + inner jamb pillars)
    draw_lacquer_pillar(cv, 34, 38, 62, 100, ramp="red", with_stone_base=True)
    draw_lacquer_pillar(cv, 43, 47, 62, 100, ramp="red", with_stone_base=True)
    draw_lacquer_pillar(cv, 80, 84, 62, 100, ramp="red", with_stone_base=True)
    draw_lacquer_pillar(cv, 89, 93, 62, 100, ramp="red", with_stone_base=True)

    # Glowing Palace Lanterns nestled between outer and inner gate pillars
    draw_palace_lantern(cv, 40, 65, body_ramp="red", core_ramp="yellow")
    draw_palace_lantern(cv, 87, 65, body_ramp="red", core_ramp="yellow")

    # Centered Crimson Brass-Studded Double Fortress Doors (`dx = 3..4`, `x = 48..79`, `y = 77..100`)
    cv.rect(48, 76, 79, 100, C("red", 0))
    # Carved wooden lintel beam (`門簪` hexagonal dowels above door)
    cv.hline(48, 79, 76, C("wood", 2))
    for dowel_x in (53, 61, 66, 74):
        cv.rect(dowel_x, 75, dowel_x + 1, 76, C("yellow", 4))

    # Left leaf (`x = 49..63`) & Right leaf (`x = 64..78`)
    for leaf_x0, leaf_x1, is_left in ((49, 63, True), (64, 78, False)):
        for y in range(77, 100):
            for x in range(leaf_x0, leaf_x1 + 1):
                if x in (leaf_x0, leaf_x1) or y in (77, 99):
                    col = C("red", 1)
                elif x == leaf_x0 + 1:
                    col = C("red", 4 if is_left else 3)
                else:
                    plank = (x - leaf_x0) % 4
                    col = C("red", 3 if (is_left and y < 92) else 2)
                    if plank == 0:
                        col = C("aka", 2)
                cv.p(x, y, col)

        # 4 rows x 4 columns of gleaming golden brass door studs (`門釘`)
        for sy in (80, 84, 93, 97):
            for sx in range(leaf_x0 + 2, leaf_x1 - 1, 3):
                cv.p(sx, sy, C("yellow", 5 if sy < 90 else 4))
                cv.p(sx, sy + 1, C("red", 0))

        # Sculpted golden beast-head ring knockers (`鋪首銜環`) near center seam
        kx = leaf_x1 - 3 if is_left else leaf_x0 + 3
        ky = 88
        cv.rect(kx - 1, ky - 1, kx + 1, ky + 1, C("yellow", 4))
        cv.p(kx, ky - 1, C("yellow", 5))
        # Hanging brass ring
        cv.p(kx - 1, ky + 2, C("yellow", 4))
        cv.p(kx + 1, ky + 2, C("yellow", 3))
        cv.hline(kx - 1, kx + 1, ky + 3, C("yellow", 5))

    # Center seam & heavy granite threshold sill (`門檻`)
    cv.vline(63, 77, 100, C("darkwood", 0))
    cv.vline(64, 77, 100, C("red", 0))
    cv.hline(48, 79, 99, C("stone", 5))
    cv.hline(48, 79, 100, C("stone", 2))

    # ------------------------------------------------------------------
    # E. Main Sweeping 1F Gatehouse Roof (`x_ridge = 29..98`, `flare = 8` -> `21..106`)
    # ------------------------------------------------------------------
    # Note: At `y = 41..47`, `lx >= 21 >= 16`, so `(0,2)` remains 100% transparent!
    draw_flying_eave_roof(
        cv,
        rx0=29,
        rx1=98,
        ry0=42,
        ry1=60,
        flare_px=8,
        wing_upturn=3,
        tile_ramp="kawara",
        hip_ramp="kawara",
        finial_ramp="yellow",
        moss_patches=[(36, 52), (88, 54)],
        seed=257,
    )
    # Central `抱廈` gilded dragon gable above `龍門` plaque
    draw_front_baosha_gable(
        cv, cx=64, apex_y=47, base_y=60, half_w=12, trim_ramp="yellow", roof_ramp="kawara"
    )
    draw_dougong_frieze(cv, 33, 94, 60, bracket_ramp="red", beam_ramp="teal", spacing=7)

    # Grand Carved Coiled Dragon & Escort Dart-Flag Plaque (`x = 46..81`, `y = 61..76`)
    draw_escort_dragon_dart_plaque(cv, 46, 61, 81, 76)

    # ------------------------------------------------------------------
    # F. Courtyard Props: Eighteen-Weapons Rack (`x=7..25`) & Escort Chests (`x=91..102`)
    # ------------------------------------------------------------------
    # Left: Hardwood martial weapons rack (`兵器架`, `x = 8..25`, `y = 82..100`)
    cv.vline(9, 87, 100, C("wood", 0))
    cv.vline(10, 87, 100, C("wood", 4))
    cv.vline(23, 87, 100, C("wood", 3))
    cv.vline(24, 87, 100, C("wood", 0))
    cv.hline(8, 25, 90, C("wood", 4))
    cv.hline(8, 25, 91, C("wood", 1))
    cv.hline(8, 25, 97, C("wood", 3))
    # Upright spears, halberd & broadsword with red horsehair tassels
    for wx, blade_kind in ((12, "spear"), (15, "halberd"), (18, "dao"), (21, "spear")):
        cv.vline(wx, 85, 99, C("cedar", 4))
        cv.p(wx, 85, C("red", 4))  # Red tassel below blade
        cv.p(wx + 1, 86, C("red", 3))
        if blade_kind == "spear":
            cv.vline(wx, 81, 84, C("steel", 6))
            cv.p(wx, 80, C("steel", 5))
        elif blade_kind == "halberd":
            cv.vline(wx, 80, 84, C("steel", 6))
            cv.p(wx - 1, 81, C("steel", 5))
            cv.p(wx - 1, 82, C("steel", 4))
            cv.p(wx + 1, 82, C("steel", 5))
        else:
            cv.vline(wx, 81, 84, C("steel", 5))
            cv.vline(wx + 1, 81, 83, C("steel", 6))

    # Right: Iron-bound Dragon Escort Strongboxes (`鏢箱`, `x = 91..102`, `y = 90..100`)
    cv.rect(91, 91, 102, 100, C("darkwood", 0))
    cv.rect(92, 92, 101, 99, C("wood", 3))
    cv.hline(92, 101, 92, C("wood", 5))
    cv.hline(92, 101, 95, C("steel", 1))
    for strap_x in (93, 100):
        cv.vline(strap_x, 92, 99, C("steel", 3))
    # Brass padlock & crossed white/red `封` paper escort seal
    cv.rect(96, 95, 97, 96, C("yellow", 5))
    cv.line(94, 93, 99, 98, C("white", 5))
    cv.p(95, 94, C("red", 4))
    cv.p(98, 97, C("red", 4))

    # ------------------------------------------------------------------
    # G. Full-Width Raised Stone Terrace, Centered Steps & Twin Stone Lions
    # ------------------------------------------------------------------
    draw_ashlar_plinth(cv, 4, 121, 101, 108, ramp="stone", alt_ramp="flagstone", seed=349)
    draw_stone_stairs(cv, 46, 81, 100, steps=3, step_h=3, ramp="stone")

    # Twin sculpted stone guardian lions (`石獅子`) flanking the grand gateway!
    _draw_guardian_stone_lion(cv, cx=42, base_y=107, facing_right=True)
    _draw_guardian_stone_lion(cv, cx=85, base_y=107, facing_right=False)

    # ------------------------------------------------------------------
    # H. Tall Flagpole Flying Notched Golden-Red `鏢` Dragon Banner (`x=103..126`)
    # ------------------------------------------------------------------
    # Carved granite flagpole clamp pedestal (`旗杆夾石`, `x = 104..111`, `y = 92..106`)
    cv.rect(104, 93, 111, 106, C("stone", 0))
    cv.rect(105, 94, 110, 105, C("stone", 5))
    cv.vline(109, 94, 105, C("stone", 3))
    cv.vline(110, 94, 105, C("stone", 2))
    cv.hline(105, 110, 97, C("stone", 2))

    # Tall iron-banded cedar mast (`x = 106..108`, `y = 4..94`)
    for y in range(4, 95):
        cv.p(106, y, C("wood", 0))
        cv.p(107, y, C("cedar", 5 if y % 12 != 0 else 2))
        cv.p(108, y, C("wood", 2))
        if y % 14 == 10:
            cv.hline(106, 108, y, C("steel", 4))

    # Bronze spearhead finial & crimson horsehair plume (`y = 1..6`)
    cv.p(107, 1, C("steel", 6))
    cv.vline(107, 2, 3, C("steel", 5))
    cv.p(106, 3, C("steel", 3))
    cv.p(108, 3, C("steel", 4))
    cv.hline(106, 108, 4, C("yellow", 5))
    cv.hline(105, 109, 5, C("red", 4))
    cv.p(105, 6, C("red", 3))
    cv.p(109, 6, C("red", 2))

    # Horizontal lacquered banner yardarm (`x = 104..126`, `y = 7..8`)
    cv.hline(104, 126, 7, C("yellow", 4))
    cv.hline(104, 126, 8, C("wood", 1))
    cv.p(126, 7, C("yellow", 5))

    # Fluttering notched crimson-and-gold Dragon Escort Banner (`鏢旗`, `x = 109..126`, `y = 9..43`)
    for y in range(9, 44):
        dy = y - 9
        # Flame-serrated right border teeth (5 dramatic swallowtail/dragon teeth)
        tooth_phase = dy % 7
        rx = 126 - (tooth_phase // 2 if tooth_phase < 5 else (6 - tooth_phase))
        wave = int(round(math.sin(dy * 0.35) * 0.8))
        for x in range(109, rx + 1):
            is_top_bot = y in (9, 10, 42, 43)
            is_tooth_edge = x >= rx - 1
            if is_top_bot or is_tooth_edge or x == 109:
                col = C("yellow", 5 if (x + y) % 3 != 0 else 3)
            else:
                # Diagonal silk ripple folds across crimson banner cloth
                fold = (x + y + wave) % 6
                col = C("red", 4 if fold in (0, 1) else (3 if fold in (2, 3) else 2))
            cv.p(x, y, col)

    # Dark navy/gold circular dragon-pearl medallion (`x = 111..123`, `y = 18..32`) + `鏢`
    mcx, mcy = 117.0, 25.0
    for y in range(17, 34):
        for x in range(110, 125):
            dist = math.hypot(x - mcx, y - mcy)
            if 6.4 <= dist <= 7.5:
                cv.p(x, y, C("yellow", 4 if x < mcx else 3))
            elif dist < 6.4:
                cv.p(x, y, C("navy", 0 if dist > 4.5 else 1))

    draw_escort_banner_dragon_crest(cv, 112, 20)

    return cv


# ==============================================================================
# 2. mu-w12-grand-inn-2f.png (8x8 = 128x128px) — 용문객잔 이층 대주루
# ==============================================================================
def _draw_shaoxing_wine_jar(
    cv: Canvas, cx: int, bottom_y: int, radius: int = 5, has_seal: bool = True
) -> None:
    """Sculpt a plump glazed Shaoxing wine jar (`紹興酒罈`) with crimson cloth lid."""
    h = radius * 2 + 2
    top_y = bottom_y - h + 1
    # Plump ceramic belly (`cha` + `wood` warm brown glaze with specular highlight)
    for y in range(top_y + 3, bottom_y + 1):
        t = (y - (top_y + 3)) / max(1, h - 4)
        bulge = math.sin(math.pi * min(1.0, max(0.05, 0.15 + 0.8 * t)))
        hw = max(2, int(round(radius * bulge)))
        for x in range(cx - hw, cx + hw + 1):
            if x in (cx - hw, cx + hw) or y == bottom_y:
                col = C("wood", 0)
            elif y == top_y + 3 + (h - 4) // 2:
                # Braided straw carrying rope around mid-belly
                col = C("straw", 4 if x <= cx else 2)
            elif x == cx - hw + 1 and y < bottom_y - 2:
                col = C("cha", 6)
            elif x < cx:
                col = C("cha", 4)
            elif x == cx + hw - 1:
                col = C("wood", 1)
            else:
                col = C("cha", 3 if y < bottom_y - 2 else 2)
            cv.p(x, y, col)

    # Tied scarlet cloth cover (`紅布封口`, `y = top_y .. top_y+3`)
    cv.hline(cx - 2, cx + 2, top_y, C("red", 4))
    cv.hline(cx - 3, cx + 3, top_y + 1, C("red", 3))
    cv.p(cx - 1, top_y, C("red", 5))
    cv.hline(cx - 3, cx + 3, top_y + 2, C("yellow", 4))  # Hemp tie cord
    # Frilled red cloth skirt corners
    cv.p(cx - 4, top_y + 3, C("red", 3))
    cv.p(cx - 2, top_y + 3, C("red", 4))
    cv.p(cx + 1, top_y + 3, C("red", 3))
    cv.p(cx + 3, top_y + 3, C("red", 2))

    # Tilted red-and-cream diamond `酒` paper label pasted on front belly
    if has_seal:
        sy = top_y + 5 + max(0, radius - 5)
        cv.p(cx, sy - 1, C("red", 4))
        cv.hline(cx - 1, cx + 1, sy, C("cream", 6))
        cv.p(cx, sy, C("red", 2))
        cv.p(cx, sy + 1, C("red", 3))


def build_grand_inn_2f() -> Canvas:
    """2. mu-w12-grand-inn-2f.png (8x8 = 128x128px): Two-Story Jianghu Grand Tavern Inn.

    Note: Preserves empty sky in unpinned upper-right cell `(7,0)` (`x>=112, y<16`)
    per `pins-append.json`.
    """
    cv = Canvas(128, 128)

    # ------------------------------------------------------------------
    # A. Opaque 2-Tone Ground Contact Shadow (`y = 124..126`)
    # ------------------------------------------------------------------
    cv.ground_shadow_band(5, 122, 124, depth=3)

    # ------------------------------------------------------------------
    # B. 2F Banquet Gallery, Warm Candlelit Interiors & Carved Balcony (`y = 43..74`)
    # ------------------------------------------------------------------
    cv.rect(10, 44, 114, 74, C("darkwood", 0))
    # Warm timber wall panels between pillars
    for y in range(46, 68):
        for x in range(12, 113):
            cv.p(x, y, C("cream", 4 if x < 76 else 3))

    # 4 Main 2F Lacquered Cedar/Vermilion Structural Pillars
    for px0 in (9, 42, 81, 111):
        draw_lacquer_pillar(cv, px0, px0 + 3, 45, 72, ramp="red", with_stone_base=False)

    # 3 Wide 2F Open Banquet Bays (`x=15..40`, `x=47..79`, `x=86..109`, `y=48..66`)
    bays_2f = [
        (15, 40, "duel_toast"),
        (47, 79, "grand_feast"),
        (86, 109, "window_scholar"),
    ]
    for bx0, bx1, scene in bays_2f:
        cv.rect(bx0, 48, bx1, 66, C("wood", 0))
        # Warm amber/gold interior candlelit glow gradient
        for y in range(49, 66):
            for x in range(bx0 + 1, bx1):
                if y < 53:
                    col = C("orange", 4 if (x + y) % 5 != 0 else 5)
                elif y < 60:
                    col = C("yellow", 5 if abs(x - (bx0 + bx1) // 2) < 6 else 4)
                else:
                    col = C("orange", 3)
                cv.p(x, y, col)

        # Folding carved lattice shutters pushed to left & right sides (`4px` each)
        for sx0, sx1 in ((bx0 + 1, bx0 + 5), (bx1 - 5, bx1 - 1)):
            for y in range(49, 66):
                for x in range(sx0, sx1 + 1):
                    if (x - sx0) % 2 == 0 or (y - 49) % 3 == 0:
                        cv.p(x, y, C("wood", 2))
                    else:
                        cv.p(x, y, C("yellow", 4))

        # Interior banquet storytelling in the open center opening!
        mcx = (bx0 + bx1) // 2
        if scene == "grand_feast":
            # Hanging calligraphy scroll on rear wall + hanging mini red lantern
            cv.rect(mcx - 2, 51, mcx + 2, 57, C("cream", 6))
            cv.hline(mcx - 3, mcx + 3, 50, C("wood", 2))
            cv.vline(mcx, 52, 55, C("darkwood", 2))
            # Low Jianghu banquet table + turquoise celadon wine pot & cups
            cv.rect(mcx - 7, 61, mcx + 7, 63, C("wood", 2))
            cv.hline(mcx - 7, mcx + 7, 61, C("cedar", 5))
            cv.rect(mcx - 1, 58, mcx + 1, 60, C("teal", 4))
            cv.p(mcx, 57, C("teal", 5))
            cv.p(mcx - 4, 60, C("white", 6))
            cv.p(mcx + 4, 60, C("white", 6))
            # Two Jianghu swordsmen silhouettes raising wine bowls across table
            cv.rect(mcx - 10, 56, mcx - 8, 57, C("darkwood", 1))
            cv.rect(mcx - 11, 58, mcx - 8, 64, C("navy", 1))
            cv.rect(mcx + 8, 56, mcx + 10, 57, C("darkwood", 1))
            cv.rect(mcx + 8, 58, mcx + 11, 64, C("red", 1))
        elif scene == "duel_toast":
            cv.rect(mcx - 5, 61, mcx + 5, 63, C("wood", 2))
            cv.hline(mcx - 5, mcx + 5, 61, C("cedar", 4))
            cv.rect(mcx - 1, 59, mcx, 60, C("teal", 4))
            # Straw-hatted wanderer silhouette (`斗笠俠客`)
            cv.hline(mcx - 6, mcx - 2, 56, C("wood", 1))
            cv.p(mcx - 4, 55, C("wood", 2))
            cv.rect(mcx - 5, 57, mcx - 3, 63, C("darkwood", 2))
        else:
            cv.rect(mcx - 4, 61, mcx + 4, 63, C("wood", 2))
            cv.hline(mcx - 4, mcx + 4, 61, C("cedar", 4))
            cv.p(mcx - 1, 60, C("teal", 5))
            cv.rect(mcx + 2, 56, mcx + 4, 57, C("darkwood", 1))
            cv.rect(mcx + 1, 58, mcx + 5, 63, C("teal", 1))

    # Ornate 2F Carved Wooden Balustrade Balcony (`雕花欄杆`, `x = 7..116`, `y = 65..74`)
    cv.hline(7, 116, 65, C("wood", 0))
    cv.hline(7, 116, 66, C("cedar", 5))
    for x in range(8, 116):
        mod = (x - 8) % 6
        if mod == 0:
            # Carved newel post with brass finial cap
            cv.vline(x, 65, 72, C("wood", 3))
            cv.p(x, 64, C("yellow", 4))
        elif mod in (2, 3, 4):
            # Openwork `卍`-fret cedar railing panel
            cv.p(x, 67, C("cedar", 3))
            cv.p(x, 68, C("darkwood", 0) if mod == 3 else C("cedar", 4))
            cv.p(x, 69, C("cedar", 4 if mod == 3 else 2))
            cv.p(x, 70, C("darkwood", 0) if mod == 3 else C("cedar", 3))
            cv.p(x, 71, C("wood", 2))
        else:
            cv.vline(x, 67, 71, C("darkwood", 0))
    # Projecting balcony floor slab & carved joist ends (`挑樑`)
    cv.hline(7, 116, 72, C("wood", 4))
    cv.hline(7, 116, 73, C("wood", 1))
    for jx in range(10, 115, 6):
        cv.rect(jx, 73, jx + 1, 74, C("cedar", 4))
    cv.hline(7, 116, 74, C("wood", 0))

    # 4 Glowing Red Silk Lanterns hung from 2F eaves (`y = 46..57`)
    for lx in (12, 44, 83, 111):
        draw_palace_lantern(cv, lx, 46, body_ramp="red", core_ramp="yellow")

    # ------------------------------------------------------------------
    # C. Grand Upper Sweeping `kawara` Roof (`y = 3..43`) + Kitchen Chimney
    # ------------------------------------------------------------------
    # Brick/stone kitchen chimney on left roof slope (`x = 18..27`, `y = 2..16`)
    cv.rect(19, 4, 26, 16, C("stone", 0))
    cv.rect(20, 5, 25, 15, C("stone", 4))
    cv.vline(20, 5, 15, C("stone", 5))
    cv.vline(25, 5, 15, C("stone", 2))
    cv.hline(18, 27, 3, C("stone", 0))
    cv.hline(19, 26, 4, C("stone", 5))
    # Warm cooking smoke wisps drifting NW/NE (`y = 0..2`, opaque light tones!)
    for sx, sy, si in ((23, 2, 4), (24, 1, 5), (26, 1, 4), (27, 0, 5), (28, 0, 6)):
        cv.p(sx, sy, C("white", si))

    # Note: `rx1 = 104`, `flare_px = 14`. At `y < 16` (`t < 0.31`), `rx <= 107 < 112`,
    # keeping `(7,0)` (`x>=112, y<16`) strictly transparent!
    draw_flying_eave_roof(
        cv,
        rx0=14,
        rx1=104,
        ry0=6,
        ry1=42,
        flare_px=14,
        wing_upturn=4,
        tile_ramp="kawara",
        hip_ramp="kawara",
        finial_ramp="yellow",
        moss_patches=[(29, 24), (84, 30), (42, 35)],
        seed=401,
    )
    draw_front_baosha_gable(
        cv, cx=63, apex_y=26, base_y=42, half_w=14, trim_ramp="yellow", roof_ramp="kawara"
    )
    draw_dougong_frieze(cv, 9, 114, 43, bracket_ramp="red", beam_ramp="teal", spacing=7)

    # ------------------------------------------------------------------
    # D. Fluttering `酒` Silk Wine Pennant on Right Eave (`x = 110..126`, `y = 42..84`)
    # ------------------------------------------------------------------
    cv.hline(109, 126, 42, C("cedar", 5))
    cv.hline(109, 126, 43, C("wood", 1))
    cv.p(126, 41, C("yellow", 5))
    cv.p(126, 42, C("yellow", 4))

    # Swaying cream-and-indigo silk `酒旗` (`x = 113..125`, `y = 44..70`)
    for y in range(44, 71):
        dy = y - 44
        sway = 1 if 9 <= dy <= 19 else 0
        lx, rx = 113 + sway, 125 + sway
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (44, 45, 69, 70):
                cv.p(x, y, C("navy", 1 if x == rx or y == 70 else 3))
            elif x in (lx + 1, rx - 1) or y in (46, 68):
                cv.p(x, y, C("yellow", 3))
            else:
                fold = (x + y) % 7
                cv.p(x, y, C("cream", 6 if fold < 3 else (5 if fold < 6 else 4)))

    draw_inn_pennant_gourd_motif(cv, 116, 51)
    # Crimson silk fringe tassels along bottom of wine banner (`y = 71..74`)
    for tx in range(114, 126, 2):
        cv.vline(tx, 71, 73 + (tx % 2), C("red", 3 if tx < 121 else 2))

    # ------------------------------------------------------------------
    # E. 1F Bustling Tavern Facade: Open Kitchen, Centered Door & Wine Jars (`y = 87..117`)
    # ------------------------------------------------------------------
    cv.rect(9, 87, 115, 116, C("darkwood", 0))

    # Right 1F Limewash Wall behind Lattice Window & Wine Jars (`x = 83..113`, `y = 88..116`)
    for y in range(88, 116):
        for x in range(83, 114):
            cv.p(x, y, C("cream", 4 if y > 91 else 2))
    draw_ashlar_plinth(cv, 83, 113, 108, 116, ramp="stone", alt_ramp="pavement", seed=419)

    # 4 Heavy 1F Vermilion Tavern Pillars
    for px0 in (8, 43, 80, 112):
        draw_lacquer_pillar(cv, px0, px0 + 3, 88, 116, ramp="red", with_stone_base=True)

    # Left 1F Bay (`x = 12..42`, `y = 89..116`): Open Street-Side Steamer Kitchen & Roast Ducks!
    cv.rect(12, 89, 42, 115, C("darkwood", 1))
    cv.hline(13, 41, 92, C("cedar", 4))  # Hanging brass/bamboo meat hook bar
    # Three glossy hanging roast ducks (`掛爐燒鴨`)
    for dx in (16, 22, 28):
        cv.p(dx, 93, C("steel", 5))
        cv.rect(dx - 1, 94, dx + 1, 97, C("orange", 4))
        cv.p(dx - 1, 95, C("orange", 5))
        cv.p(dx + 1, 96, C("red", 3))
        cv.p(dx, 98, C("orange", 3))
    # Stacked round bamboo dim-sum steamers (`竹籠屜`, `x = 24..31`, `y = 95..103`)
    for tier_y in (95, 98, 101):
        cv.rect(24, tier_y, 31, tier_y + 2, C("straw", 0))
        cv.hline(25, 30, tier_y, C("straw", 5))
        cv.hline(25, 30, tier_y + 1, C("straw", 3))
    cv.p(27, 93, C("white", 6))  # Rising steam puff
    cv.p(29, 92, C("white", 5))

    # Brick steamer stove (`磚灶`, `x = 13..29`, `y = 104..115`) with glowing firebox!
    cv.rect(13, 104, 30, 115, C("brick", 0))
    cv.hline(13, 30, 104, C("stone", 5))
    for by in range(105, 115):
        for bx in range(14, 30):
            if (by - 105) % 3 == 2 or (bx + (by // 3) * 3) % 5 == 0:
                cv.p(bx, by, C("brick", 1))
            else:
                cv.p(bx, by, C("brick", 4 if bx < 22 else 3))
    # Glowing fire mouth (`灶口`, `x = 18..23`, `y = 110..115`)
    cv.rect(18, 110, 23, 115, C("darkwood", 0))
    cv.rect(19, 111, 22, 114, C("orange", 4))
    cv.rect(20, 112, 21, 114, C("yellow", 5))

    # Wooden serving counter (`x = 30..42`, `y = 105..115`) with celadon bowls
    cv.rect(30, 105, 42, 115, C("wood", 2))
    cv.hline(30, 42, 105, C("cedar", 5))
    cv.rect(32, 103, 34, 104, C("teal", 4))
    cv.rect(37, 103, 39, 104, C("white", 6))

    # Centered 1F Open Tavern Entrance (`dx = 3..4`, `x = 48..79`, `y = 90..116`)
    cv.rect(47, 89, 80, 116, C("darkwood", 0))
    # Warm `floorwood` interior floor receding inward (`y = 109..116`)
    for y in range(109, 116):
        for x in range(51, 77):
            cv.p(x, y, C("floorwood", 4 if (x + y) % 4 != 0 else 3))
    # Innkeeper's wooden counter (`掌櫃櫃檯`), brass abacus & glowing interior lantern
    cv.rect(55, 103, 72, 111, C("wood", 3))
    cv.hline(54, 73, 103, C("cedar", 5))
    cv.rect(58, 101, 61, 102, C("yellow", 4))  # Brass abacus (`算盤`)
    cv.rect(66, 99, 68, 102, C("teal", 4))    # Porcelain wine pot
    draw_palace_lantern(cv, 63, 91, body_ramp="red", core_ramp="yellow")

    # Open folded wooden lattice doors on left (`x=48..52`) & right (`x=75..79`)
    for fx0, fx1 in ((48, 52), (75, 79)):
        cv.rect(fx0, 94, fx1, 115, C("wood", 1))
        for y in range(95, 114, 3):
            cv.hline(fx0 + 1, fx1 - 1, y, C("yellow", 4))
            cv.hline(fx0 + 1, fx1 - 1, y + 1, C("cedar", 4))

    # Crimson & Gold Brocade Valance (`紅綢門幌`, `x = 48..79`, `y = 90..94`)
    for x in range(48, 80):
        cv.p(x, 90, C("yellow", 4))
        cv.p(x, 91, C("red", 4 if x % 3 != 0 else 2))
        cv.p(x, 92, C("red", 3 if x % 3 != 0 else 1))
        if x % 4 != 0:
            cv.p(x, 93, C("red", 4))
            cv.p(x, 94, C("yellow", 5))

    # Right 1F Warm Lattice Window (`x = 86..109`, `y = 91..104`) + Stacked Shaoxing Wine Jars!
    cv.rect(86, 91, 109, 104, C("wood", 0))
    for y in range(92, 104):
        for x in range(87, 109):
            if (x - 87) % 4 == 0 or (y - 92) % 3 == 0:
                cv.p(x, y, C("wood", 2))
            else:
                cv.p(x, y, C("yellow", 5 if y < 98 else 4))
    cv.hline(85, 110, 104, C("wood", 4))
    cv.hline(85, 110, 105, C("wood", 0))

    # Pyramid of 5 Plump Shaoxing Wine Jars (`紹興女兒紅`) with red cloth seals!
    _draw_shaoxing_wine_jar(cv, cx=91, bottom_y=109, radius=5, has_seal=True)
    _draw_shaoxing_wine_jar(cv, cx=102, bottom_y=109, radius=5, has_seal=True)
    _draw_shaoxing_wine_jar(cv, cx=87, bottom_y=116, radius=5, has_seal=True)
    _draw_shaoxing_wine_jar(cv, cx=97, bottom_y=116, radius=5, has_seal=True)
    _draw_shaoxing_wine_jar(cv, cx=107, bottom_y=116, radius=4, has_seal=True)

    # ------------------------------------------------------------------
    # F. Sweeping 1F Pent Roof (`腰簷`, `y = 75..88`) & Grand `客棧` Plaque
    # ------------------------------------------------------------------
    draw_flying_eave_roof(
        cv,
        rx0=7,
        rx1=116,
        ry0=75,
        ry1=87,
        flare_px=5,
        wing_upturn=3,
        tile_ramp="kawara",
        hip_ramp="kawara",
        finial_ramp="yellow",
        draw_ridge=False,
        seed=443,
    )
    cv.hline(6, 117, 74, C("wood", 0))

    # Grand Carved Golden Wine Gourd & Steaming Bowl Signboard (`x = 45..82`, `y = 74..89`)
    draw_inn_gourd_bowl_plaque(cv, 45, 74, 82, 89)

    # ------------------------------------------------------------------
    # G. Full-Width Raised Stone Terrace & Centered Approach Stairs (`y = 117..125`)
    # ------------------------------------------------------------------
    draw_ashlar_plinth(cv, 5, 119, 117, 124, ramp="stone", alt_ramp="flagstone", seed=461)
    draw_stone_stairs(cv, 46, 81, 116, steps=3, step_h=3, ramp="stone")

    return cv


# ==============================================================================
# 3. mu-w12-courtesan-pavilion.png (7x7 = 112x112px) — 취홍루 강남 화방 기루
# ==============================================================================
def _draw_phoenix_finial(
    cv: Canvas, fx: int, ry0: int, side: int
) -> None:
    """Sculpt an upturned golden Phoenix Ridge Finial (`金鳳鴟吻`) with crimson crest."""
    # `side = -1` for left ridge end, `+1` for right ridge end
    cv.p(fx, ry0, C("red", 0))
    cv.p(fx, ry0 - 1, C("yellow", 3))
    cv.p(fx, ry0 - 2, C("yellow", 5))
    cv.p(fx + side, ry0 - 3, C("yellow", 5))
    cv.p(fx + side * 2, ry0 - 4, C("yellow", 4))
    cv.p(fx + side * 2, ry0 - 5, C("yellow", 5))  # Sweeping tail plume tip
    cv.p(fx + side, ry0 - 4, C("red", 4))          # Crimson phoenix crest feather
    cv.p(fx, ry0 - 3, C("yellow", 4))
    cv.p(fx - side, ry0 - 2, C("yellow", 4))
    cv.p(fx - side * 2, ry0 - 2, C("yellow", 3))
    cv.p(fx - side, ry0 - 1, C("red", 3))


def _draw_sheer_silk_curtain_pair(
    cv: Canvas, x0: int, x1: int, y0: int, y1: int, curtain_w: int = 5
) -> None:
    """Drape parted sheer pink & magenta silk curtains (`粉紅紗幔`) with gold tiebacks."""
    tie_y = y0 + (y1 - y0) * 3 // 5
    # Top pleated pink/crimson silk valance (`繡花帳`)
    for x in range(x0, x1 + 1):
        sw = (x - x0) % 4
        cv.p(x, y0, C("pink", 2 if sw == 0 else 4))
        cv.p(x, y0 + 1, C("pink", 5 if sw in (1, 2) else 3))
        if sw in (1, 2):
            cv.p(x, y0 + 2, C("red", 3))

    # Left & right gathered sheer silk panels tapering toward golden tie-cord
    for is_left in (True, False):
        for y in range(y0 + 2, y1 + 1):
            # Pinch inward at `tie_y`, flare gently above and below
            pinch = 2 if abs(y - tie_y) <= 1 else (1 if abs(y - tie_y) <= 3 else 0)
            w = max(2, curtain_w - pinch)
            for dx in range(w):
                x = (x0 + dx) if is_left else (x1 - dx)
                if y == tie_y:
                    cv.p(x, y, C("yellow", 5 if dx == 1 else 3))
                elif dx == w - 1:
                    cv.p(x, y, C("pink", 1))
                elif dx % 2 == 0:
                    cv.p(x, y, C("pink", 4 if y < tie_y else 3))
                else:
                    cv.p(x, y, C("pink", 5 if y < tie_y - 2 else 2))


def _draw_porcelain_blossom_planter(
    cv: Canvas, cx: int, bottom_y: int
) -> None:
    """Sculpt a blue-and-white Jiangnan porcelain pot overflowing with peach blossoms."""
    # Cobalt-and-white glazed porcelain basin (`青花瓷盆`, `y = bottom_y-5 .. bottom_y`)
    cv.rect(cx - 5, bottom_y - 5, cx + 5, bottom_y, C("blue", 0))
    cv.hline(cx - 6, cx + 6, bottom_y - 5, C("white", 6))
    cv.p(cx - 6, bottom_y - 5, C("blue", 1))
    cv.p(cx + 6, bottom_y - 5, C("blue", 1))
    for y in range(bottom_y - 4, bottom_y):
        for x in range(cx - 4, cx + 5):
            if y == bottom_y - 3 and (x + y) % 2 == 0:
                col = C("blue", 3 if x <= cx else 2)  # Cobalt scroll band
            elif x < cx - 1:
                col = C("white", 6)
            elif x <= cx + 2:
                col = C("coolwhite", 4)
            else:
                col = C("blue", 3)
            cv.p(x, y, col)

    # Multi-lobed foliage bush + pink/white peach blossoms (`桃花叢`, `y = bottom_y-14 .. bottom_y-6`)
    for y in range(bottom_y - 14, bottom_y - 5):
        for x in range(cx - 7, cx + 8):
            d1 = math.hypot(x - (cx - 2.5), y - (bottom_y - 9.5))
            d2 = math.hypot(x - (cx + 2.5), y - (bottom_y - 9.0))
            d3 = math.hypot(x - cx, y - (bottom_y - 11.5))
            d = min(d1, d2, d3)
            if d <= 4.3:
                if d > 3.5:
                    cv.p(x, y, C("foliage", 0 if y > bottom_y - 8 else 1))
                elif y < bottom_y - 11 and x <= cx:
                    cv.p(x, y, C("foliage", 5))
                elif x < cx + 2 and y < bottom_y - 8:
                    cv.p(x, y, C("foliage", 4))
                else:
                    cv.p(x, y, C("foliage", 2))

    # Crisp 3-pixel peach blossom clusters (`pink[3..5]` + `white[6]` centers)
    blossoms = [
        (cx - 4, bottom_y - 11),
        (cx - 1, bottom_y - 13),
        (cx + 3, bottom_y - 11),
        (cx - 3, bottom_y - 8),
        (cx + 1, bottom_y - 9),
        (cx + 5, bottom_y - 8),
    ]
    for bx, by in blossoms:
        cv.p(bx, by, C("pink", 5))
        cv.p(bx - 1, by, C("pink", 4))
        cv.p(bx, by - 1, C("white", 6))
        cv.p(bx + 1, by, C("pink", 3))


def build_courtesan_pavilion() -> Canvas:
    """3. mu-w12-courtesan-pavilion.png (7x7 = 112x112px): Jiangnan Pleasure & Music Pavilion."""
    cv = Canvas(112, 112)

    # ------------------------------------------------------------------
    # A. Opaque 2-Tone Ground Contact Shadow (`y = 108..110`)
    # ------------------------------------------------------------------
    cv.ground_shadow_band(6, 105, 108, depth=3)

    # ------------------------------------------------------------------
    # B. 2F Carved Rosewood Music Gallery & Sheer Pink Silk Curtains (`y = 40..64`)
    # ------------------------------------------------------------------
    cv.rect(10, 40, 101, 64, C("darkwood", 0))
    # Soft blush-ivory silk-paper wall panels between rosewood pillars
    for y in range(42, 60):
        for x in range(12, 100):
            cv.p(x, y, C("kinari", 5 if x < 64 else 4))

    # 4 Carved Rosewood Pillars (`紫檀雕柱`)
    for px0 in (10, 36, 72, 98):
        draw_lacquer_pillar(cv, px0, px0 + 3, 41, 62, ramp="aka", with_stone_base=False)

    # Central 2F Moon-Gate Music Chamber (`月洞琴室`, `x = 40..71`, `y = 43..58`)
    cv.rect(40, 43, 71, 58, C("aka", 1))
    # Warm golden candlelit chamber backdrop inside circular moon arch
    mcx, mcy = 55.5, 51.0
    for y in range(43, 59):
        for x in range(41, 71):
            dist = math.hypot((x - mcx) * 0.82, y - mcy)
            if dist <= 9.8:
                glow = 5 if dist < 5.5 else 4
                cv.p(x, y, C("yellow", glow) if y < 55 else C("orange", 4))
            elif dist <= 11.2:
                cv.p(x, y, C("aka", 0 if dist > 10.5 else 3))
            else:
                # Carved rosewood spandrel corners with pink blossom inlay
                cv.p(x, y, C("pink", 3) if (x + y) % 4 == 0 else C("aka", 2))

    # Silhouette of courtesan musician playing a tilted Pipa (`琵琶佳人`) + Guzheng table!
    # Low zither/incense table (`x = 49..62`, `y = 55..57`)
    cv.hline(49, 62, 55, C("wood", 3))
    cv.hline(50, 61, 56, C("darkwood", 2))
    # Courtesan silhouette with hairpins (`步搖`) & diagonal pipa lute neck
    cv.rect(54, 48, 56, 49, C("darkwood", 1))
    cv.p(53, 48, C("yellow", 5))  # Golden hairpin glint
    cv.rect(53, 50, 57, 56, C("pink", 1))
    cv.rect(55, 51, 57, 54, C("red", 3))  # Pear-shaped pipa body held across lap
    cv.line(57, 51, 60, 48, C("wood", 2)) # Tilted pipa pegbox neck!

    # Billowing sheer pink & magenta silk curtains framing the central moon window
    _draw_sheer_silk_curtain_pair(cv, 41, 70, 43, 57, curtain_w=5)

    # Flanking Left (`x = 15..34`) & Right (`x = 77..96`) Rosewood Lattice Windows
    for wx0, wx1 in ((15, 34), (77, 96)):
        cv.rect(wx0, 44, wx1, 58, C("aka", 0))
        for y in range(45, 58):
            for x in range(wx0 + 1, wx1):
                if (x - wx0) % 4 == 0 or (y - 45) % 3 == 0:
                    cv.p(x, y, C("aka", 2))
                else:
                    cv.p(x, y, C("yellow", 5 if y < 51 else 4))
        _draw_sheer_silk_curtain_pair(cv, wx0 + 1, wx1 - 1, 44, 57, curtain_w=4)

    # Ornate 2F Rosewood & Glazed-Jade `美人靠` Balustrade (`x = 9..102`, `y = 57..64`)
    cv.hline(9, 102, 57, C("aka", 0))
    cv.hline(9, 102, 58, C("aka", 5))
    for x in range(10, 102):
        mod = (x - 10) % 6
        if mod == 0:
            cv.vline(x, 58, 63, C("aka", 3))
            cv.p(x, 57, C("yellow", 5))
        elif mod == 3:
            # Pink lotus medallion suspended in jade lattice
            cv.p(x, 59, C("teal", 4))
            cv.p(x, 60, C("pink", 4))
            cv.p(x, 61, C("pink", 5))
            cv.p(x, 62, C("teal", 3))
        elif mod in (2, 4):
            cv.p(x, 59, C("teal", 4))
            cv.p(x, 60, C("pink", 3))
            cv.p(x, 61, C("teal", 3))
            cv.p(x, 62, C("aka", 3))
        else:
            cv.vline(x, 59, 62, C("darkwood", 0))
    cv.hline(9, 102, 63, C("aka", 4))
    cv.hline(9, 102, 64, C("aka", 0))

    # 4 Glowing Pink Floral Lotus Lanterns (`蓮花宮燈`, `y = 41..52`)
    for lx in (8, 38, 73, 103):
        draw_palace_lantern(
            cv, lx, 41, body_ramp="pink", core_ramp="yellow", cap_ramp="aka", tassel_ramp="red"
        )

    # ------------------------------------------------------------------
    # C. Glazed Jade-and-Crimson Upturned Roof (`y = 1..40`) + Phoenix Finials
    # ------------------------------------------------------------------
    draw_flying_eave_roof(
        cv,
        rx0=14,
        rx1=97,
        ry0=7,
        ry1=39,
        flare_px=10,
        wing_upturn=4,
        tile_ramp="teal",
        hip_ramp="red",
        finial_ramp="yellow",
        drip_bead_ramp="yellow",
        draw_ridge=False,
        seed=503,
    )
    # Glazed crimson-and-gold main ridge (`正脊`, `x = 14..97`, `y = 5..8`)
    cv.hline(14, 97, 5, C("red", 0))
    for x in range(15, 97):
        cv.p(x, 6, C("yellow", 5 if (x % 4) in (1, 2) else 3))
        cv.p(x, 7, C("red", 4 if (x % 2) == 0 else 3))
        cv.p(x, 8, C("teal", 1))
    # Twin Golden Phoenix Finials (`金鳳鴟吻`) & Central Lotus-Pearl Spire (`寶頂`)
    _draw_phoenix_finial(cv, fx=14, ry0=7, side=-1)
    _draw_phoenix_finial(cv, fx=97, ry0=7, side=1)
    cv.p(55, 1, C("yellow", 5))
    cv.hline(54, 56, 2, C("yellow", 5))
    cv.hline(53, 57, 3, C("pink", 4))
    cv.hline(54, 56, 4, C("yellow", 4))
    cv.hline(53, 57, 5, C("red", 3))

    # Ornate Crimson-and-Gold `抱廈` Gable (`cx = 55`, `y = 24..39`)
    draw_front_baosha_gable(
        cv,
        cx=55,
        apex_y=24,
        base_y=39,
        half_w=13,
        trim_ramp="yellow",
        roof_ramp="red",
        fill_ramp="aka",
    )
    draw_dougong_frieze(cv, 10, 101, 39, bracket_ramp="red", beam_ramp="pink", spacing=6)

    # ------------------------------------------------------------------
    # D. 1F Jiangnan Facade, Centered Silk Entrance (`dx=2..3`) & Blossom Planters
    # ------------------------------------------------------------------
    cv.rect(10, 76, 101, 101, C("darkwood", 0))
    # Flanking whitewashed Jiangnan garden walls (`x = 12..35` & `x = 76..99`, `y = 77..101`)
    for wx0, wx1 in ((12, 35), (76, 99)):
        for y in range(77, 94):
            sh = -1 if y < 80 else 0
            for x in range(wx0, wx1 + 1):
                n = _hnoise(x, y, 521)
                idx = max(2, min(6, (5 if x < 56 else 4) + sh))
                cv.p(x, y, C("white" if n % 3 != 0 else "kinari", min(5, idx)))
        draw_ashlar_plinth(cv, wx0, wx1, 94, 101, ramp="stone", alt_ramp="pavement", seed=523)

    # Octagonal Carved Begonia Blossom Windows (`海棠花窗`) on 1F flanking walls
    for wcx, wcy in ((23, 85), (88, 85)):
        for y in range(wcy - 6, wcy + 7):
            for x in range(wcx - 6, wcx + 7):
                md = abs(x - wcx) + abs(y - wcy)
                bx = max(abs(x - wcx), abs(y - wcy))
                if bx <= 6 and md <= 9:
                    if bx == 6 or md == 9:
                        cv.p(x, y, C("aka", 0))
                    elif bx == 5 or md == 8:
                        cv.p(x, y, C("aka", 4 if y < wcy else 2))
                    elif x == wcx or y == wcy:
                        cv.p(x, y, C("aka", 3))
                    else:
                        cv.p(x, y, C("yellow", 5 if md < 5 else 4))

    # 4 Carved 1F Rosewood & Vermilion Pillars (`x = 9..12, 35..38, 73..76, 99..102`)
    for px0 in (9, 35, 73, 99):
        draw_lacquer_pillar(cv, px0, px0 + 3, 77, 101, ramp="red", with_stone_base=True)

    # Centered Grand Silk-Curtained Entrance (`dx = 2..3`, `x = 38..73`, `y = 79..101`)
    # Covers both `dx=2` (`32..47`) and `dx=3` (`48..63`) while symmetrically centered!
    cv.rect(39, 79, 72, 101, C("darkwood", 0))
    # Warm golden foyer & crimson silk carpet runner inside open threshold
    for y in range(81, 101):
        for x in range(44, 68):
            if y >= 94 and 50 <= x <= 61:
                cv.p(x, y, C("red", 3 if y < 98 else 4))  # Crimson carpet
            elif y >= 94:
                cv.p(x, y, C("floorwood", 4))
            else:
                cv.p(x, y, C("yellow", 5 if abs(x - 55) < 6 and y < 90 else 4))

    # Painted floral screen & glowing pink lantern visible inside foyer
    cv.rect(51, 85, 60, 93, C("pink", 4))
    cv.rect(52, 86, 59, 92, C("cream", 6))
    cv.p(55, 88, C("pink", 3))
    cv.p(56, 89, C("foliage", 4))
    cv.hline(48, 63, 82, C("yellow", 5))  # Pearl bead curtain glint (`珠簾`)
    for bx in range(49, 63, 3):
        cv.vline(bx, 83, 86, C("yellow", 5))

    # Open carved rosewood lattice door leaves (`x = 39..43` & `x = 68..72`) + sheer pink drapes
    for lx0, lx1 in ((39, 43), (68, 72)):
        cv.rect(lx0, 80, lx1, 100, C("aka", 2))
        for ly in range(82, 99, 3):
            cv.hline(lx0 + 1, lx1 - 1, ly, C("pink", 4))
    _draw_sheer_silk_curtain_pair(cv, 42, 69, 80, 100, curtain_w=6)

    # ------------------------------------------------------------------
    # E. 1F Glazed Jade-and-Crimson Pent Eaves (`y = 65..76`) & `紅樓` Plaque
    # ------------------------------------------------------------------
    draw_flying_eave_roof(
        cv,
        rx0=9,
        rx1=102,
        ry0=65,
        ry1=76,
        flare_px=5,
        wing_upturn=3,
        tile_ramp="teal",
        hip_ramp="red",
        finial_ramp="yellow",
        drip_bead_ramp="yellow",
        draw_ridge=False,
        seed=547,
    )
    # Ornate Gilded Crimson Peony-Lotus & Pipa Lute Signboard (`x = 37..74`, `y = 64..79`)
    draw_courtesan_peony_pipa_plaque(cv, 37, 64, 74, 79)
    # Carved pink peony buds adorning left & right corners of `紅樓` plaque
    for px in (36, 75):
        cv.p(px, 70, C("pink", 4))
        cv.p(px, 71, C("pink", 5))
        cv.p(px, 72, C("foliage", 4))

    # ------------------------------------------------------------------
    # F. Raised Stone Terrace, Wide Centered Marble Steps & Blossom Planters
    # ------------------------------------------------------------------
    draw_ashlar_plinth(cv, 6, 105, 101, 108, ramp="stone", alt_ramp="coolwhite", seed=563)
    draw_stone_stairs(cv, 34, 77, 100, steps=3, step_h=3, ramp="stone")

    # Twin overflowing porcelain peach-blossom planters (`x = 18` & `x = 93`, `y = 90..104`)
    _draw_porcelain_blossom_planter(cv, cx=18, bottom_y=104)
    _draw_porcelain_blossom_planter(cv, cx=93, bottom_y=104)

    return cv


# ==============================================================================
# 4. mu-w12-black-market-den.png (6x6 = 96x96px) — 귀시 암시장 비밀 전당포
# ==============================================================================
def _draw_ghost_lantern(cv: Canvas, cx: int, top_y: int) -> None:
    """Sculpt a wrought-iron skeletal Ghost Lantern (`鬼火燈籠`) burning eerie jade fire."""
    # Rusted iron chain + horned bat/skull iron cap
    cv.p(cx, top_y, C("steel", 1))
    cv.hline(cx - 2, cx + 2, top_y + 1, C("steel", 0))
    cv.p(cx - 3, top_y, C("steel", 2))
    cv.p(cx + 3, top_y, C("steel", 2))
    cv.hline(cx - 1, cx + 1, top_y + 2, C("ibushi", 4))

    # Hexagonal bone-and-iron cage (`y = top_y+3 .. top_y+8`) filled with emerald ghost flame
    for dy in range(6):
        y = top_y + 3 + dy
        hw = 2 if dy in (0, 5) else 3
        for x in range(cx - hw, cx + hw + 1):
            if x in (cx - hw, cx + hw):
                cv.p(x, y, C("steel", 0))
            elif x == cx and dy in (1, 2, 3):
                cv.p(x, y, C("foliage", 6) if dy == 2 else C("teal", 5))
            elif abs(x - cx) == 1 and dy in (1, 2, 3, 4):
                cv.p(x, y, C("teal", 4 if dy < 4 else 3))
            else:
                cv.p(x, y, C("green", 2))

    # Iron spike base + tattered dark-teal charm strip
    cv.hline(cx - 2, cx + 2, top_y + 9, C("steel", 0))
    cv.p(cx, top_y + 10, C("teal", 3))
    cv.p(cx, top_y + 11, C("teal", 1))


def _draw_bronze_pawn_coin_sign(cv: Canvas, x0: int, y0: int) -> None:
    """Sculpt a hanging black-market pawnshop sign (`銅錢當字幌`, `19x27px`)."""
    x1 = x0 + 18
    y1 = y0 + 26
    mcx = x0 + 9
    mcy = y0 + 13

    # Dark indigo tattered cloth backing with tarnished bronze trim (`y = y0 .. y1`)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                cv.p(x, y, C("navy", 0))
            elif y in (y0 + 1, y1 - 1):
                cv.p(x, y, C("cha", 4 if (x + y) % 3 != 0 else 2))
            else:
                cv.p(x, y, C("navy", 1 if (x + y) % 5 != 0 else 2))

    # Sculpted round antique square-hole bronze coin (`方孔古銅錢`, `r = 8.2`) with verdigris patina
    for y in range(mcy - 8, mcy + 9):
        for x in range(mcx - 8, mcx + 9):
            dist = math.hypot(x - mcx, y - mcy)
            if 6.5 <= dist <= 8.3:
                if dist > 7.6:
                    cv.p(x, y, C("darkwood", 0))
                elif (x + y * 2) % 7 == 0:
                    cv.p(x, y, C("teal", 4))  # Verdigris oxidation spot!
                else:
                    cv.p(x, y, C("orange", 4) if (x <= mcx and y <= mcy) else C("cha", 5))
            elif dist < 6.5:
                cv.p(x, y, C("cha", 3 if (x < mcx and y < mcy) else 2))

    # Raised inner square bezel (`x=mcx-3..mcx+3, y=mcy-3..mcy+3`) & 5x5 dark square hole (`方孔`)
    cv.rect(mcx - 3, mcy - 3, mcx + 3, mcy + 3, C("orange", 4))
    cv.hline(mcx - 3, mcx + 3, mcy - 3, C("orange", 5))
    cv.vline(mcx - 3, mcy - 3, mcy + 3, C("orange", 5))
    cv.hline(mcx - 3, mcx + 3, mcy + 3, C("cha", 4))
    cv.vline(mcx + 3, mcy - 3, mcy + 3, C("cha", 4))
    cv.rect(mcx - 2, mcy - 2, mcx + 2, mcy + 2, C("navy", 0))
    # Four archaic cardinal bronze studs around the square hole
    cv.p(mcx, mcy - 5, C("orange", 5))
    cv.p(mcx, mcy + 5, C("cha", 6))
    cv.p(mcx - 5, mcy, C("orange", 5))
    cv.p(mcx + 5, mcy, C("teal", 4))

    # Tattered crimson & verdigris-teal tassels dangling below (`y = y1+1 .. y1+4`)
    for tx in range(x0 + 2, x1 - 1, 3):
        t_len = 3 + (tx % 2)
        ramp = "red" if (tx % 2 == 0) else "teal"
        cv.vline(tx, y1 + 1, y1 + t_len, C(ramp, 2))


def build_black_market_den() -> Canvas:
    """4. mu-w12-black-market-den.png (6x6 = 96x96px): Ghost-Market Secret Pawnshop Den.

    Strictly centered south entrance at `dx = (6 - 2) // 2 = 2..3` (`x = 32..63`)!
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. Opaque 2-Tone Ground Contact Shadow (`y = 92..94`)
    # ------------------------------------------------------------------
    cv.ground_shadow_band(4, 90, 92, depth=3)

    # ------------------------------------------------------------------
    # B. Weathered Dark-Stone & Charred-Timber Facade (`x = 6..88`, `y = 37..86`)
    # ------------------------------------------------------------------
    # Coursed soot-darkened slate & granite masonry blocks (`pavement` + `asphalt` + `stone`)
    cv.rect(6, 37, 88, 86, C("asphalt", 0))
    for cy in range(40, 86, 4):
        stagger = ((cy // 4) % 2) * 4
        x = 7
        blk = 0
        while x <= 87:
            bw = (5 + stagger) if blk == 0 else (7 + (_hnoise(x, cy, 607) % 4))
            bx1 = min(87, x + bw - 1)
            use_stone = (_hnoise(x, cy, 613) % 3 == 0)
            rname = "stone" if use_stone else "pavement"
            eave_sh = -1 if cy < 44 else 0
            for sy in range(cy, min(86, cy + 4)):
                for sx in range(x, bx1 + 1):
                    if sy == cy + 3 or sx == bx1:
                        col = C("asphalt", 0)
                    elif sy == cy:
                        col = C(rname, max(1, 3 + eave_sh))
                    else:
                        v = 2 if _hnoise(sx, sy, 619) < 160 else 1
                        col = C(rname, max(1, v + eave_sh))
                    cv.p(sx, sy, col)
            x = bx1 + 1
            blk += 1

    # Creeping damp moss patches in lower wall crevices
    for mx, my in ((10, 84), (11, 83), (28, 84), (65, 84), (82, 83), (83, 84)):
        cv.p(mx, my, C("moss", 2))
        cv.p(mx + 1, my, C("moss", 3))

    # Heavy Charred-Timber Structural Posts & Crossbeams (`焦木樑柱`)
    for px0 in (6, 31, 62, 85):
        draw_lacquer_pillar(cv, px0, px0 + 3, 38, 86, ramp="darkwood", with_stone_base=True)
    cv.hline(9, 85, 48, C("darkwood", 3))
    cv.hline(9, 85, 49, C("darkwood", 0))

    # ------------------------------------------------------------------
    # C. Left Bay (`x = 10..30`, `y = 51..85`): Iron-Barred Pawn Window & Strongbox
    # ------------------------------------------------------------------
    # Deep pitch-dark pawn vault behind forged iron bars (`x = 10..29`, `y = 51..72`)
    cv.rect(10, 51, 29, 72, C("kuro", 0))
    for y in range(52, 72):
        for x in range(11, 29):
            if 56 <= y <= 69 and 13 <= x <= 26:
                cv.p(x, y, C("kuro", 1))

    # Pawned Jianghu treasures glinting behind the iron bars!
    # 1) Glowing green imperial jade seal & scroll (`玉璽竹簡`, `x = 13..16`, `y = 60..66`)
    cv.rect(13, 61, 15, 65, C("teal", 3))
    cv.p(14, 60, C("teal", 5))
    cv.p(14, 62, C("teal", 4))
    # 2) Upright black-scabbarded cursed dao with red tassel (`x = 19..20`, `y = 55..69`)
    cv.vline(19, 55, 69, C("steel", 4))
    cv.hline(18, 20, 58, C("yellow", 4))
    cv.p(18, 56, C("red", 4))
    # 3) Gleaming golden sycee ingot (`金元寶`, `x = 23..26`, `y = 67..69`)
    cv.hline(23, 26, 68, C("yellow", 5))
    cv.hline(24, 25, 67, C("yellow", 4))
    cv.hline(23, 26, 69, C("yellow", 3))

    # Heavy Forged-Iron Vertical Bars (`鐵柵欄`, every 3px) + Riveted Crossbar
    cv.hline(10, 29, 61, C("steel", 2))
    for bx in range(12, 29, 3):
        cv.vline(bx, 52, 71, C("steel", 4 if bx < 21 else 3))
        cv.vline(bx + 1, 52, 71, C("steel", 0))
        cv.p(bx, 61, C("steel", 6))  # Iron rivet glint!

    # Weathered Granite Pawn Counter Ledge (`當鋪石檯`, `x = 9..30`, `y = 72..75`)
    cv.hline(9, 30, 72, C("stone", 0))
    cv.hline(9, 30, 73, C("stone", 5))
    cv.hline(9, 30, 74, C("stone", 3))
    cv.hline(9, 30, 75, C("stone", 0))

    # Chained Contraband Chest tucked beneath pawn window (`x = 11..24`, `y = 77..85`)
    cv.rect(11, 77, 24, 85, C("darkwood", 0))
    cv.rect(12, 78, 23, 84, C("darkwood", 3))
    cv.vline(14, 78, 84, C("steel", 3))
    cv.vline(21, 78, 84, C("steel", 2))
    cv.rect(17, 80, 18, 81, C("teal", 4))  # Jade-warded lock

    # ------------------------------------------------------------------
    # D. Centered Shadowed Mysterious Door (`dx = 2..3`, `x = 34..61`, `y = 50..85`)
    # ------------------------------------------------------------------
    # Heavy carved stone lintel & jamb surround (`x = 34..61`, `y = 50..85`)
    cv.rect(34, 50, 61, 85, C("stone", 0))
    cv.hline(35, 60, 51, C("stone", 4))
    cv.vline(35, 51, 85, C("stone", 3))
    cv.vline(60, 51, 85, C("stone", 2))

    # Recessed Iron-Bound Charred Oak Double Doors (`x = 36..59`, `y = 52..85`)
    for lx0, lx1, is_left in ((36, 47, True), (48, 59, False)):
        for y in range(52, 85):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1) or y in (52, 84):
                    col = C("darkwood", 0)
                elif y in (56, 70, 81):
                    # Horizontal forged-iron reinforcement straps with rivets
                    col = C("steel", 4 if (x - lx0) % 3 == 1 else 1)
                else:
                    plank = (x - lx0) % 3
                    col = C("darkwood", 3 if (is_left and plank == 1 and y < 74) else 2)
                    if plank == 0:
                        col = C("darkwood", 1)
                cv.p(x, y, col)

    # Center seam between secret double doors
    cv.vline(47, 52, 85, C("kuro", 0))
    cv.vline(48, 52, 85, C("darkwood", 0))

    # Sliding Iron Peephole Grille (`窺視鐵窗`, `x = 42..53`, `y = 59..64`) + Eerie Eyes!
    cv.rect(42, 59, 53, 64, C("steel", 0))
    cv.hline(42, 53, 59, C("steel", 4))
    cv.hline(42, 53, 64, C("steel", 2))
    cv.rect(43, 60, 52, 63, C("kuro", 0))
    # Two glowing emerald eyes peering out from inside the black-market den!
    cv.p(45, 61, C("teal", 5))
    cv.p(46, 61, C("teal", 3))
    cv.p(49, 61, C("teal", 5))
    cv.p(50, 61, C("teal", 3))

    # Tarnished bronze beast-ring knockers (`x = 44` & `x = 51`, `y = 73..76`)
    for kx in (44, 51):
        cv.rect(kx - 1, 73, kx + 1, 74, C("cha", 5))
        cv.p(kx, 73, C("yellow", 4))
        cv.hline(kx - 1, kx + 1, 75, C("yellow", 3))

    # Crooked yellow-and-cinnabar paper talisman (`鎮魂符`) pasted on upper door!
    for step in range(5):
        cv.p(39 + step, 53 + step, C("yellow", 4))
        cv.p(40 + step, 53 + step, C("red" if step % 2 == 1 else "yellow", 3 if step % 2 == 1 else 5))

    # Twin Eerie Green-Flame Ghost Lanterns flanking the centered doorway (`x=32, 63`)
    _draw_ghost_lantern(cv, cx=31, top_y=49)
    _draw_ghost_lantern(cv, cx=64, top_y=49)
    # Cast eerie jade-green bounce highlights onto nearby stone jambs!
    for gy in range(52, 58):
        cv.p(35, gy, C("teal", 2 if gy % 2 == 0 else 3))
        cv.p(60, gy, C("teal", 2))

    # ------------------------------------------------------------------
    # E. Right Bay (`x = 65..94`): Barred Vent, Poison Urn & Bronze `當` Coin Sign
    # ------------------------------------------------------------------
    # Narrow iron-barred alchemy slit (`x = 67..78`, `y = 54..63`)
    cv.rect(67, 54, 78, 63, C("kuro", 0))
    for vx in range(69, 78, 3):
        cv.vline(vx, 55, 62, C("steel", 3))
    cv.p(71, 60, C("teal", 4))
    cv.p(74, 59, C("teal", 3))

    # Squat black-clay contraband/elixir urn sealed with crimson talisman cloth (`x=67..77, y=74..85`)
    for y in range(76, 86):
        hw = 4 if y in (76, 85) else 5
        for x in range(72 - hw, 72 + hw + 1):
            if x in (72 - hw, 72 + hw) or y == 85:
                cv.p(x, y, C("kuro", 0))
            elif x == 72 - hw + 1:
                cv.p(x, y, C("ibushi", 4))
            else:
                cv.p(x, y, C("ibushi", 2 if x <= 72 else 1))
    cv.hline(69, 75, 74, C("red", 3))
    cv.hline(68, 76, 75, C("red", 2))
    cv.vline(72, 75, 79, C("yellow", 4))  # Hanging yellow paper seal

    # Forged-Iron Bracket (`x = 68..94`, `y = 42..44`) + Hanging Bronze `當` Coin Sign!
    cv.hline(68, 94, 42, C("steel", 4))
    cv.hline(68, 94, 43, C("steel", 0))
    cv.p(94, 41, C("steel", 5))
    cv.vline(79, 44, 45, C("steel", 2))
    cv.vline(89, 44, 45, C("steel", 2))
    _draw_bronze_pawn_coin_sign(cv, x0=75, y0=46)

    # ------------------------------------------------------------------
    # F. Dark Mossy `ibushi` Flying-Eave Roof (`y = 2..37`) & `鬼市` Plaque
    # ------------------------------------------------------------------
    # Soot-blackened stone alchemy flue (`x = 15..22`, `y = 3..13`) + green ghost vapor
    cv.rect(15, 4, 22, 13, C("ibushi", 0))
    cv.rect(16, 5, 21, 12, C("ibushi", 3))
    cv.hline(14, 23, 3, C("ibushi", 0))
    cv.hline(15, 22, 4, C("ibushi", 4))
    for gx, gy, gi in ((18, 2, 3), (19, 1, 4), (21, 0, 5)):
        cv.p(gx, gy, C("teal", gi))

    draw_flying_eave_roof(
        cv,
        rx0=11,
        rx1=84,
        ry0=7,
        ry1=36,
        flare_px=9,
        wing_upturn=3,
        tile_ramp="ibushi",
        hip_ramp="kawara",
        finial_ramp="ibushi",
        drip_bead_ramp="ibushi",
        moss_patches=[(20, 18), (34, 26), (59, 15), (72, 28), (47, 31)],
        seed=631,
    )
    # Eerie jade-glinting gargoyle eyes on both horned roof finials
    cv.p(11, 5, C("teal", 4))
    cv.p(84, 5, C("teal", 4))
    draw_dougong_frieze(cv, 7, 87, 36, bracket_ramp="darkwood", beam_ramp="teal", spacing=6)

    # Tarnished Bronze & Charred-Wood Shadow Mask + Square-Hole Coin Plaque (`x = 31..64`, `y = 36..50`)
    draw_black_market_mask_coin_plaque(cv, 31, 36, 64, 50)

    # ------------------------------------------------------------------
    # G. Weathered Stone Foundation & Centered Steps (`dx = 2..3`, `x = 32..63`)
    # ------------------------------------------------------------------
    draw_ashlar_plinth(cv, 5, 89, 86, 93, ramp="pavement", alt_ramp="stone", seed=653)
    draw_stone_stairs(cv, 32, 63, 85, steps=3, step_h=3, ramp="stone")

    return cv


# ==============================================================================
# CLI Entrypoint & Built-In Strict Palette / Alpha / Pin-Bounds Verification
# ==============================================================================
BUILDERS = [
    ("mu-w12-escort-bureau.png", build_escort_bureau, (128, 112)),
    ("mu-w12-grand-inn-2f.png", build_grand_inn_2f, (128, 128)),
    ("mu-w12-courtesan-pavilion.png", build_courtesan_pavilion, (112, 112)),
    ("mu-w12-black-market-den.png", build_black_market_den, (96, 96)),
]

UNPINNED_EMPTY_CELLS: dict[str, list[tuple[int, int]]] = {
    "mu-w12-escort-bureau.png": [(0, 0), (1, 0), (0, 1), (1, 1), (0, 2)],
    "mu-w12-grand-inn-2f.png": [(7, 0)],
}


def _check_unpinned_cells(filename: str, cv: Canvas) -> None:
    for tx, ty in UNPINNED_EMPTY_CELLS.get(filename, []):
        for y in range(ty * 16, (ty + 1) * 16):
            for x in range(tx * 16, (tx + 1) * 16):
                assert cv.get(x, y)[3] == 0, (
                    f"{filename}: non-transparent pixel at ({x},{y}) inside unpinned cell ({tx},{ty})"
                )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Output directory for generated 1x PNGs",
    )
    args = ap.parse_args()

    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    all_ok = True
    for filename, builder, expected_size in BUILDERS:
        cv = builder()
        assert (cv.w, cv.h) == expected_size, f"{filename}: {(cv.w, cv.h)} != {expected_size}"
        _check_unpinned_cells(filename, cv)
        out_path = out_dir / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"[{status}] {filename:32s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:3d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
