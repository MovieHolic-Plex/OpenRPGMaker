#!/usr/bin/env python3
"""Worker P2-05: Korean Road Surface Markings & Crosswalk Floor Signals (Carbon Medium 1-pass).

Generates 6 putDecal road surface overlays on transparent backgrounds into
tiledata/modern-city/ogv2-phase2-kr-complete/pieces/ locked strictly to fable-city.json.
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
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete" / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y][3]
        return 0

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def stencil_glyph(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        main_c: tuple[int, int, int, int],
        hi_c: tuple[int, int, int, int],
        wear_c: tuple[int, int, int, int],
        shadow_c: tuple[int, int, int, int] | None = None,
    ) -> None:
        """Render thermoplastic road-paint stencil with subtle road-grain stipple & drop bevel."""
        if shadow_c is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.set(ox + dx, oy + dy + 1, shadow_c)
                        self.set(ox + dx + 1, oy + dy + 1, shadow_c)
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "#":
                    x, y = ox + dx, oy + dy
                    hval = (x * 7 + y * 13) % 11
                    if dy == 0 or hval in (0, 3):
                        c = hi_c
                    elif hval == 7:
                        c = wear_c
                    else:
                        c = main_c
                    self.set(x, y, c)


# ---------------------------------------------------------------------------
# Crisp Pixel Stencil Glyphs (Korean Hangul & Numerals `30` — ZERO English!)
# ---------------------------------------------------------------------------
NUM_6X10: dict[str, list[str]] = {
    "3": [
        ".####.",
        "##..##",
        "....##",
        "...##.",
        ".####.",
        "...###",
        "....##",
        "##..##",
        "##..##",
        ".####.",
    ],
    "0": [
        ".####.",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        "##..##",
        ".####.",
    ],
}

NUM_5X8: dict[str, list[str]] = {
    "3": [
        ".###.",
        "#...#",
        "....#",
        "..##.",
        "....#",
        "....#",
        "#...#",
        ".###.",
    ],
    "0": [
        ".###.",
        "##.##",
        "##..#",
        "#...#",
        "#...#",
        "#..##",
        "##.##",
        ".###.",
    ],
}

HANGUL_SCHOOL: dict[str, list[str]] = {
    # 8x9 crisp road stencil
    "보": [
        "##....##",
        "##....##",
        "########",
        "##....##",
        "########",
        "........",
        "...##...",
        "...##...",
        "########",
    ],
    "호": [
        "...##...",
        "########",
        "........",
        ".######.",
        "##....##",
        ".######.",
        "........",
        "...##...",
        "########",
    ],
}

HANGUL_BUS: dict[str, list[str]] = {
    # 10x8 bold boulevard stencil
    "버": [
        "##..##..##",
        "##..##..##",
        "######..##",
        "##..######",
        "##..##..##",
        "######..##",
        "........##",
        "........##",
    ],
    "스": [
        "....##....",
        "...####...",
        "..##..##..",
        ".##....##.",
        "##......##",
        "..........",
        "##########",
        "##########",
    ],
}

HANGUL_FIRE: dict[str, list[str]] = {
    # 8x8, 10x8, 10x8 keep-clear stencil
    "소": [
        "...##...",
        "..####..",
        ".##..##.",
        "##....##",
        "........",
        "...##...",
        "...##...",
        "########",
    ],
    "방": [
        "#...#.##..",
        "#####.####",
        "#...#.##..",
        "#####.##..",
        "..........",
        "..#####...",
        ".##...##..",
        "..#####...",
    ],
    "차": [
        "..#...##..",
        "#####.##..",
        "..#...####",
        ".#.#..##..",
        "#...#.##..",
        "#...#.##..",
        "......##..",
        "......##..",
    ],
}


# ---------------------------------------------------------------------------
# 1. mc-prop-kr-speed-bump.png (32x32, 2x2 tiles) — 과속방지턱
# ---------------------------------------------------------------------------
def build_speed_bump() -> Image.Image:
    """Korean yellow-and-white diagonal chevron speed bump spanning x=6..25, y=1..30."""
    c = Canvas(32, 32)
    asp = R["asphalt"]
    kr = R["kuro"]
    st = R["steel"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]

    # Outer dark-rubber molding & bevel frame strictly within x=6..25, y=1..30
    # Left/right margins x=0..5 and x=26..31 remain 100% transparent.
    c.hline(8, 23, 1, asp[2])       # rounded top rubber cap highlight
    c.hline(7, 24, 2, asp[1])       # top rubber collar
    c.hline(7, 24, 29, asp[0])      # bottom rubber collar
    c.hline(8, 23, 30, kr[0])       # bottom ground contact shadow

    for y in range(3, 29):
        c.set(6, y, asp[0])         # left dark rubber edge
        c.set(7, y, asp[2])         # left rubber ramp bevel
        c.set(24, y, asp[1])        # right rubber ramp slope
        c.set(25, y, kr[0])         # right contact shadow bevel

    # Corner chamfers at y=2 and y=29
    c.set(6, 3, asp[1])
    c.set(25, 3, asp[0])
    c.set(6, 28, asp[0])
    c.set(25, 28, kr[0])

    # Cylindrical 3D hump with alternating amber-yellow & crisp off-white angled chevron ribs
    # Across x=8..23, y=3..28: chevron pointing right `>` in top lane & angled rib flow
    for y in range(3, 29):
        for x in range(8, 24):
            # Angled diagonal-chevron rib coordinate (4px yellow + 4px white bands)
            # Subtle chevron bend centered across crown x=15..16
            rib_pos = y + ((x - 8) // 2)
            band = rib_pos % 8
            is_yellow = band < 4
            rib_edge = (band == 0) or (band == 4)

            # Cylindrical hump lighting profile across x=8..23
            if x <= 9:
                zone = 0  # left approach ramp
            elif x <= 12:
                zone = 1  # mid-left sunlit slope
            elif x <= 17:
                zone = 2  # top crown ridge
            elif x <= 20:
                zone = 1  # mid-right slope
            else:
                zone = 0  # right trailing slope

            stipple = (x * 5 + y * 9) % 13 == 0

            if is_yellow:
                if rib_edge:
                    col = og[2] if zone == 0 else yl[2]
                elif zone == 2:
                    col = yl[5] if (x in (14, 15) and not stipple) else yl[4]
                elif zone == 1:
                    col = yl[3] if stipple else yl[4]
                else:
                    col = og[3] if x >= 21 else yl[2]
            else:
                if rib_edge:
                    col = wh[2] if zone == 0 else wh[3]
                elif zone == 2:
                    col = wh[6] if (x in (14, 15) and not stipple) else wh[5]
                elif zone == 1:
                    col = wh[3] if stipple else wh[4]
                else:
                    col = wh[2] if x >= 21 else wh[3]

            c.set(x, y, col)

    # Modular rubber block joint seam between upper & lower tile (y=15..16)
    for x in range(7, 25):
        c.set(x, 15, asp[1] if x % 2 == 0 else asp[2])

    # Recessed dark-grey rubber anchor bolt sockets & metallic washers along x=9..10 and x=21..22
    for by in (5, 10, 14, 18, 23, 27):
        # Left bolt socket
        c.set(9, by, asp[0])
        c.set(10, by, st[4])
        # Right bolt socket
        c.set(21, by, st[3])
        c.set(22, by, asp[0])

    # Subtle anti-slip micro-tread ticks along crown ridge (x=15)
    for ty in range(4, 28, 4):
        if ty != 16:
            cur = c.px[15, ty]
            c.set(15, ty, yl[3] if cur in (yl[4], yl[5]) else wh[4])

    return c.im


# ---------------------------------------------------------------------------
# 2. mc-prop-kr-road-slow.png (32x32, 2x2 tiles) — 노면 서행 30 표시
# ---------------------------------------------------------------------------
def build_road_slow() -> Image.Image:
    """Korean side-road painted warning diamond + speed limit 30 on transparent background."""
    c = Canvas(32, 32)
    asp = R["asphalt"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]

    # Symmetrical Manhattan warning diamond centered at (15.5, 15.5)
    # Note: |x - 15.5| + |y - 15.5| is always an exact integer d in 1..31
    for y in range(32):
        for x in range(32):
            d = int(abs(x - 15.5) + abs(y - 15.5))
            grain = (x * 11 + y * 7) % 13

            if d == 16:
                # Subtle dark-slate thermoplastic edge bevel (skip a few weathered pixels)
                if grain != 0:
                    shade = asp[2] if (x + y < 31) else asp[0]
                    c.set(x, y, shade)
            elif d in (14, 15):
                # Crisp white thermoplastic outer warning diamond
                if grain == 2:
                    col = wh[3]
                elif grain == 5:
                    col = wh[4]
                elif d == 14 and (x + y < 31):
                    col = wh[6]
                else:
                    col = wh[5]
                c.set(x, y, col)
            elif d == 13:
                # Crisp amber-yellow inner thermoplastic diamond trim
                if grain == 3:
                    col = og[3]
                elif x + y < 31:
                    col = yl[5]
                else:
                    col = yl[4]
                c.set(x, y, col)
            elif d == 12:
                # Inner edge subtle road-slate definition
                if grain % 3 != 0:
                    c.set(x, y, asp[1])

    # Bold central `30` speed-limit numerals (each 6x10, d <= 10 inside open transparent center!)
    c.stencil_glyph(9, 11, NUM_6X10["3"], yl[4], yl[5], yl[3], shadow_c=asp[0])
    c.stencil_glyph(17, 11, NUM_6X10["0"], yl[4], yl[5], yl[3], shadow_c=asp[0])

    return c.im


# ---------------------------------------------------------------------------
# 3. mc-prop-kr-road-school.png (48x32, 3x2 tiles) — 어린이보호구역 노면표시
# ---------------------------------------------------------------------------
def build_road_school() -> Image.Image:
    """Korean school-zone red anti-skid asphalt patch (x=2..45, y=2..29) + 30 roundel + 보호."""
    c = Canvas(48, 32)
    asp = R["asphalt"]
    br = R["brick"]
    rd = R["red"]
    ak = R["aka"]
    yl = R["yellow"]
    wh = R["white"]

    # Terracotta / brick-red anti-skid resin patch strictly within x=2..45, y=2..29
    # Outer 1px weathered asphalt-to-resin bevel border
    c.hline(3, 44, 2, asp[1])
    c.hline(3, 44, 29, asp[0])
    c.vline(2, 3, 28, asp[1])
    c.vline(45, 3, 28, asp[0])

    # Textured terracotta anti-skid bauxite safety coating across x=3..44, y=3..28
    for y in range(3, 29):
        wheel_track = y in (8, 9, 22, 23)
        for x in range(3, 45):
            h = (x * 13 + y * 19 + (x ^ y)) % 23
            if wheel_track:
                if h in (0, 7, 14):
                    col = br[2]
                elif h in (3, 11):
                    col = rd[2]
                else:
                    col = br[3]
            else:
                if h == 0:
                    col = br[5]   # sunlit aggregate grit speck
                elif h in (4, 9, 15):
                    col = ak[4]   # warm terracotta grain
                elif h in (2, 12, 19):
                    col = br[3]   # deep oxide grain
                elif h == 17:
                    col = rd[3]   # rich red resin binder
                else:
                    col = br[4]   # primary terracotta safety coating
            c.set(x, y, col)

    # White dashed thermoplastic edge lines framing top (y=3..4) and bottom (y=27..28)
    # 5 crisp dashes across x=4..43: 6px dash + 3px terracotta gap
    for x in range(4, 44):
        if (x - 4) % 9 < 6:
            wear = (x * 7) % 11 == 0
            c.set(x, 3, wh[4] if wear else wh[6])
            c.set(x, 4, wh[3] if wear else wh[5])
            c.set(x, 27, wh[4] if wear else wh[6])
            c.set(x, 28, wh[3] if wear else wh[5])
            # Subtle dark-oxide edge under dashes
            c.set(x, 5, br[2])
            c.set(x, 26, br[2])

    # Transverse entry/exit white edge ticks at x=3 and x=44
    for y in (7, 8, 12, 13, 18, 19, 23, 24):
        c.set(3, y, wh[4])
        c.set(44, y, wh[4])

    # Yellow/White `30` Speed Roundel centered at (15.5, 15.5) (x=7..24, y=7..24)
    for y in range(6, 26):
        for x in range(6, 26):
            dx = x - 15.5
            dy = y - 15.5
            r_sq = dx * dx + dy * dy
            grain = (x * 9 + y * 5) % 11
            if 75.0 < r_sq <= 90.0:
                c.set(x, y, br[1])
            elif 50.0 < r_sq <= 75.0:
                if grain == 0:
                    c.set(x, y, yl[3])
                elif dx + dy < 0:
                    c.set(x, y, yl[5])
                else:
                    c.set(x, y, yl[4])
            elif r_sq <= 50.0:
                # Deep crimson-terracotta roundel core so white `30` pops with high contrast
                c.set(x, y, br[2] if grain % 4 == 0 else rd[2])

    # Crisp white `30` numerals inside roundel (x=10..14 and x=17..21, y=12..19)
    c.stencil_glyph(10, 12, NUM_5X8["3"], wh[5], wh[6], wh[4], shadow_c=br[1])
    c.stencil_glyph(17, 12, NUM_5X8["0"], wh[5], wh[6], wh[4], shadow_c=br[1])

    # Crisp Hangul `보호` road stencil strokes on right half (x=26..42, y=11..19)
    c.stencil_glyph(26, 11, HANGUL_SCHOOL["보"], wh[5], wh[6], wh[4], shadow_c=br[1])
    c.stencil_glyph(35, 11, HANGUL_SCHOOL["호"], wh[5], wh[6], wh[4], shadow_c=br[1])

    return c.im


# ---------------------------------------------------------------------------
# 4. mc-prop-kr-bus-bay.png (48x16, 3x1 tiles) — 버스정차구역 노면표시
# ---------------------------------------------------------------------------
def build_bus_bay() -> Image.Image:
    """Korean boulevard red-and-white painted bus stop zone on transparent background."""
    c = Canvas(48, 16)
    asp = R["asphalt"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]

    # Bracketed red/amber thermoplastic corner box lines (x=2..10 left, x=37..45 right, y=1..14)
    # Left corner bracket
    c.rect(2, 1, 3, 14, rd[3])
    c.vline(2, 1, 13, rd[4])        # sunlit outer red edge
    c.vline(4, 2, 13, yl[4])        # inner amber-yellow line
    c.hline(2, 10, 1, rd[4])        # top outer red arm
    c.hline(4, 10, 2, yl[4])        # top inner amber arm
    c.hline(4, 10, 13, yl[4])       # bottom inner amber arm
    c.hline(2, 10, 14, rd[3])       # bottom outer red arm
    c.vline(1, 2, 14, asp[1])       # subtle left road-slate edge
    c.hline(2, 10, 15, asp[0])      # subtle bottom drop bevel

    # Right corner bracket
    c.rect(44, 1, 45, 14, rd[3])
    c.vline(44, 2, 13, rd[4])
    c.vline(43, 2, 13, yl[4])       # inner amber-yellow line
    c.hline(37, 45, 1, rd[4])       # top outer red arm
    c.hline(37, 43, 2, yl[4])       # top inner amber arm
    c.hline(37, 43, 13, yl[4])      # bottom inner amber arm
    c.hline(37, 45, 14, rd[3])      # bottom outer red arm
    c.vline(46, 2, 14, asp[0])      # subtle right contact shadow
    c.hline(37, 45, 15, asp[0])     # subtle bottom drop bevel

    # Weathered road-grain stipple on brackets
    for bx, by in ((3, 5), (3, 10), (4, 7), (44, 6), (45, 11), (43, 8)):
        c.set(bx, by, og[3] if bx in (4, 43) else rd[2])

    # Top & bottom dashed bay guide segments between brackets (leaving transparent asphalt gaps)
    for sx0, sx1, is_red in ((14, 18, False), (22, 25, True), (29, 33, False)):
        top_c = rd[4] if is_red else wh[6]
        bot_c = yl[4] if is_red else wh[4]
        for x in range(sx0, sx1 + 1):
            c.set(x, 1, top_c)
            c.set(x, 2, bot_c)
            c.set(x, 13, top_c)
            c.set(x, 14, bot_c)
            c.set(x, 15, asp[0])

    # Crisp white Hangul `버스` road stencil centered at x=13..34, y=4..11
    c.stencil_glyph(13, 4, HANGUL_BUS["버"], wh[5], wh[6], wh[3], shadow_c=asp[0])
    c.stencil_glyph(25, 4, HANGUL_BUS["스"], wh[5], wh[6], wh[3], shadow_c=asp[0])

    return c.im


# ---------------------------------------------------------------------------
# 5. mc-prop-kr-fire-lane.png (48x16, 3x1 tiles) — 소방차전용 노면표시
# ---------------------------------------------------------------------------
def build_fire_lane() -> Image.Image:
    """Korean alley fire-engine keep-clear road marking with crimson/yellow double box & 소방차."""
    c = Canvas(48, 16)
    asp = R["asphalt"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    wh = R["white"]

    # Subtle outer dark-slate contact shadow around double box (x=1..46, y=1..14)
    c.hline(2, 46, 15, asp[0])
    c.vline(47, 2, 14, asp[0])
    c.hline(2, 45, 0, asp[2])
    c.vline(0, 2, 13, asp[2])

    # Outer border (x=1..46, y=1..14): Crimson thermoplastic paint
    for x in range(1, 47):
        stip = (x * 7) % 11 == 0
        c.set(x, 1, rd[2] if stip else rd[4])
        c.set(x, 14, rd[2] if stip else rd[3])
    for y in range(1, 15):
        stip = (y * 5) % 7 == 0
        c.set(1, y, rd[2] if stip else rd[4])
        c.set(46, y, rd[2] if stip else rd[3])

    # Chamfered outer corners
    for cx, cy in ((1, 1), (46, 1), (1, 14), (46, 14)):
        c.set(cx, cy, asp[1])

    # Inner border (x=2..45, y=2..13): Bright amber-yellow thermoplastic paint
    for x in range(2, 46):
        stip = (x * 11 + 3) % 13 == 0
        c.set(x, 2, og[3] if stip else yl[5])
        c.set(x, 13, yl[3] if stip else yl[4])
    for y in range(2, 14):
        stip = (y * 7 + 1) % 9 == 0
        c.set(2, y, yl[3] if stip else yl[5])
        c.set(45, y, og[3] if stip else yl[4])

    # Keep-clear diagonal corner ticks inside far corners (x=3..5 and x=42..44)
    for d in range(3):
        c.set(3 + d, 5 - d, rd[3])
        c.set(3 + d, 10 + d, rd[3])
        c.set(44 - d, 5 - d, rd[3])
        c.set(44 - d, 10 + d, rd[3])

    # Crisp Hangul `소방차` pixel stencil centered at x=8..39, y=4..11 on transparent interior
    c.stencil_glyph(8, 4, HANGUL_FIRE["소"], wh[5], wh[6], wh[4], shadow_c=asp[0])
    c.stencil_glyph(18, 4, HANGUL_FIRE["방"], wh[5], wh[6], wh[4], shadow_c=asp[0])
    c.stencil_glyph(30, 4, HANGUL_FIRE["차"], wh[5], wh[6], wh[4], shadow_c=asp[0])

    return c.im


# ---------------------------------------------------------------------------
# 6. mc-prop-kr-floor-signal.png (32x16, 2x1 tiles) — 바닥형 보행신호등
# ---------------------------------------------------------------------------
def build_floor_signal() -> Image.Image:
    """Modern Korean crosswalk curb embedded LED floor signal strip (x=2..29, y=5..11) + tactile studs."""
    c = Canvas(32, 16)
    asp = R["asphalt"]
    kr = R["kuro"]
    st = R["steel"]
    tl = R["teal"]
    gr = R["green"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    og = R["orange"]

    # Flanking yellow tactile warning studs above (y=2..3) & below (y=13..14) the housing bar
    # Transparent background preserved around & between studs so sidewalk tile shows through!
    stud_xs = (3, 7, 11, 15, 19, 23, 27)
    for sx in stud_xs:
        # Upper row tactile blister stud (2x2 + subtle right/bottom edge)
        c.set(sx, 2, yl[5])
        c.set(sx + 1, 2, yl[4])
        c.set(sx, 3, yl[3])
        c.set(sx + 1, 3, og[3])
        # Lower row tactile blister stud (2x2)
        c.set(sx, 13, yl[5])
        c.set(sx + 1, 13, yl[4])
        c.set(sx, 14, yl[3])
        c.set(sx + 1, 14, og[3])

    # Sleek metallic housing bar strictly at x=2..29, y=5..11
    c.rect(2, 5, 29, 11, st[2])
    # Rounded/chamfered stainless steel corners
    c.set(2, 5, st[1])
    c.set(29, 5, st[1])
    c.set(2, 11, kr[0])
    c.set(29, 11, kr[0])

    # Sunlit brushed-aluminum top bezel (y=5) & heavy embedded bottom shadow lip (y=11)
    c.hline(3, 28, 5, st[5])
    for gx in (6, 7, 14, 15, 22, 23):
        c.set(gx, 5, st[6])         # metallic specular sheen
    c.hline(3, 28, 10, st[3])       # lower bezel lip
    c.hline(3, 28, 11, kr[0])       # recessed curb slot shadow

    # Left & right brushed steel end-caps (x=2..3 and x=28..29) with hex-bolt dots
    c.vline(2, 6, 10, st[3])
    c.vline(3, 6, 10, st[4])
    c.set(3, 8, st[1])              # left recessed hex screw
    c.vline(28, 6, 10, st[4])
    c.vline(29, 6, 10, st[1])
    c.set(28, 8, st[1])             # right recessed hex screw

    # Dark polycarbonate diffuser channel (x=4..27, y=6..9)
    c.rect(4, 6, 27, 9, tl[0])
    c.hline(4, 27, 6, tl[1])

    # 8 glowing emerald/cyan SMD LED pixel modules inset across x=5..27, y=7..9
    led_xs = (5, 8, 11, 14, 17, 20, 23, 26)
    for idx, lx in enumerate(led_xs):
        # Subtle cyan-emerald inner bezel glow above/below each module
        c.set(lx, 6, tl[2])
        c.set(lx + 1, 6, gr[2])
        c.set(lx, 10, st[4])

        # Upper LED halo row (y=7)
        c.set(lx, 7, tl[4])
        c.set(lx + 1, 7, gr[4])

        # Bright luminous LED core row (y=8)
        c.set(lx, 8, cw[5] if idx % 2 == 0 else tl[5])
        c.set(lx + 1, 8, gr[5] if idx % 2 == 0 else tl[5])

        # Lower LED halo row (y=9)
        c.set(lx, 9, gr[3])
        c.set(lx + 1, 9, tl[3])

        # Optical lens louver divider to next LED cell
        if lx + 2 <= 25:
            c.set(lx + 2, 7, tl[2])
            c.set(lx + 2, 8, gr[3])
            c.set(lx + 2, 9, tl[1])

    # Subtle curb-joint dark slate line directly under housing bar ends
    c.set(2, 12, asp[1])
    c.set(29, 12, asp[1])

    return c.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    specs = [
        ("mc-prop-kr-speed-bump.png", (32, 32), build_speed_bump),
        ("mc-prop-kr-road-slow.png", (32, 32), build_road_slow),
        ("mc-prop-kr-road-school.png", (48, 32), build_road_school),
        ("mc-prop-kr-bus-bay.png", (48, 16), build_bus_bay),
        ("mc-prop-kr-fire-lane.png", (48, 16), build_fire_lane),
        ("mc-prop-kr-floor-signal.png", (32, 16), build_floor_signal),
    ]

    passed = 0
    for filename, expected_size, builder in specs:
        im = builder()
        if im.size != expected_size:
            raise AssertionError(f"{filename}: size {im.size} != expected {expected_size}")
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")

        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"[{status}] {filename:28s} {rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            raise SystemExit(1)
        passed += 1

    print(f"\nVerified {passed}/{len(specs)} sprites strictly against fable-city.json.")


if __name__ == "__main__":
    main()
