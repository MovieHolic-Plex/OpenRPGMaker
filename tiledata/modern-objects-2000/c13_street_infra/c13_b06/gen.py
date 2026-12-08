#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c13_b06 (상가 간판·입간판·네온·전광판 10종)
Blank-slate 1-Pass pixel-art generator locked strictly to fable-city.json.

Form-Class 3/4 Orthographic Physical Depth:
- Class B: slim wall/projecting/totem signage cabinets with crisp 2-4px 3/4 top planes,
  beveled front bezels, vertical outer edges (zero trapezoid / zero isometric side-face),
  and luminous downtown Seoul/East-Asian night-street LED/neon faces.
- Class C: cylindrical air-tube sign (5px elliptical cap), wooden A-frame chalkboard
  (front/back leg 3/4 depth offset), glass-sheathed spiraled barber pole, wrought-iron
  bracket round drum sign, lantern-draped market entrance arch, and swooper feather flag.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"


def _load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for ramp, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        pal[ramp] = cols
    return pal


PAL = _load_palette()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    cols = PAL[ramp]
    if idx < 0:
        idx = 0
    elif idx >= len(cols):
        idx = len(cols) - 1
    return cols[idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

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
            self.hline(x0, x1, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        mapping: dict[str, tuple[int, int, int, int]],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in mapping:
                    self.set(x0 + dx, y0 + dy, mapping[ch])


# ---------------------------------------------------------------------------
# 1. mo2k-c13-sign-air-dancer (1x3 -> 16x48, Class C)
#    상가 입구 에어간판(풍선 입간판): glowing yellow/red inflatable column + 영업중
# ---------------------------------------------------------------------------
def gen_sign_air_dancer() -> Image.Image:
    cv = Canvas(16, 48)

    # Bottom-right opaque ground contact shadow
    cv.hline(4, 13, 46, C("pavement", 0))
    cv.hline(2, 14, 45, C("pavement", 0))
    cv.hline(2, 14, 44, C("asphalt", 0))
    cv.hline(12, 14, 43, C("pavement", 0))

    # Squat cylindrical black blower fan base (x=2..13, y=38..45)
    # Rubber feet
    cv.hline(3, 4, 45, C("kuro", 0))
    cv.hline(11, 12, 45, C("kuro", 0))
    # Blower body cylinder shading
    blower_cols = [
        C("kuro", 0),   # x=2
        C("kuro", 2),   # x=3
        C("kuro", 3),   # x=4
        C("kuro", 4),   # x=5 (top-left lit highlight)
        C("kuro", 3),   # x=6
        C("kuro", 2),   # x=7
        C("kuro", 2),   # x=8
        C("kuro", 1),   # x=9
        C("kuro", 1),   # x=10
        C("kuro", 0),   # x=11
        C("kuro", 0),   # x=12
    ]
    for y in range(39, 45):
        for dx, col in enumerate(blower_cols):
            cv.set(2 + dx, y, col)
    cv.hline(3, 11, 44, C("kuro", 0))

    # 3/4 elliptical upper blower rim collar (y=37..39)
    cv.hline(3, 11, 38, C("kuro", 3))
    cv.hline(4, 8, 38, C("kuro", 5))
    cv.hline(3, 11, 39, C("kuro", 1))
    cv.set(2, 39, C("kuro", 0))
    cv.set(12, 39, C("kuro", 0))

    # Air intake grille slots & red illuminated rocker switch on blower front
    for gx in (5, 7, 9):
        cv.vline(gx, 41, 43, C("kuro", 0))
        cv.set(gx, 40, C("steel", 3))
    cv.set(3, 41, C("red", 4))
    cv.set(3, 42, C("red", 2))

    # Inflatable glowing nylon column (x=3..11, y=2..37)
    # Lower red cinch band (y=35..37)
    red_cyl = [
        C("red", 1),    # x=3
        C("red", 3),    # x=4
        C("red", 4),    # x=5
        C("red", 5),    # x=6 (internal lamp glow!)
        C("red", 4),    # x=7
        C("red", 3),    # x=8
        C("red", 2),    # x=9
        C("red", 1),    # x=10
        C("red", 0),    # x=11
    ]
    for y in range(35, 38):
        for dx, col in enumerate(red_cyl):
            cv.set(3 + dx, y, col)
    cv.hline(4, 10, 37, C("maple", 1))

    # Main glowing yellow backlit air column (y=9..34, x=3..11)
    yel_cyl = [
        C("orange", 2),   # x=3 warm nylon contour
        C("yellow", 4),   # x=4
        C("yellow", 5),   # x=5
        C("cream", 6),    # x=6 hot internal LED core
        C("yellow", 5),   # x=7
        C("yellow", 5),   # x=8
        C("yellow", 4),   # x=9
        C("yellow", 3),   # x=10
        C("orange", 1),   # x=11 shaded right edge
    ]
    for y in range(9, 35):
        for dx, col in enumerate(yel_cyl):
            cv.set(3 + dx, y, col)
        # Subtle inflated horizontal fabric tension dimples
        if y in (17, 25):
            cv.set(3, y, C("orange", 1))
            cv.set(4, y, C("yellow", 3))
            cv.set(10, y, C("orange", 2))

    # Upper red collar band (y=7..8) + 5px 3/4 Elliptical Inflated Top Cap (y=2..6)
    for y in (7, 8):
        for dx, col in enumerate(red_cyl):
            cv.set(3 + dx, y, col)
    # 5px tall 3/4 elliptical cap (y=2..6) — view34-guide OK column ellipse cap 5!
    cv.hline(5, 9, 2, C("red", 2))
    cv.hline(4, 10, 3, C("red", 4))
    cv.hline(5, 8, 3, C("red", 5))
    cv.hline(3, 11, 4, C("red", 4))
    cv.hline(5, 8, 4, C("orange", 5))  # Warm internal bulb glow through top dome
    cv.set(6, 4, C("yellow", 5))
    cv.hline(3, 11, 5, C("red", 4))
    cv.hline(5, 9, 5, C("red", 5))
    cv.set(11, 5, C("red", 2))
    cv.hline(4, 10, 6, C("red", 3))
    cv.hline(5, 8, 6, C("orange", 4))
    # Soft top-edge contour accents
    cv.set(4, 2, C("red", 1))
    cv.set(10, 2, C("red", 1))
    cv.set(3, 3, C("red", 2))
    cv.set(11, 3, C("red", 1))
    cv.set(3, 6, C("red", 1))
    cv.set(11, 6, C("red", 0))

    # Bold Korean vertical storefront typography: "영" / "업" / "중" (x=4..10)
    glyph_map = {
        "R": C("red", 1),
        "r": C("red", 2),
        "W": C("white", 6),
    }
    # 영 (y=10..16, 6w x 7h at x=4..9): hollow ㅇ + distinct ㅕ ticks + rounded bottom ㅇ
    cv.bitmap(
        4,
        10,
        [
            ".R..RR",
            "R.R..R",
            ".R..RR",
            "......",
            ".RRRR.",
            ".R..R.",
            ".RRRR.",
        ],
        glyph_map,
    )

    # 업 (y=18..24, 6w x 7h at x=4..9): hollow ㅇ + distinct ㅓ + horned ㅂ
    cv.bitmap(
        4,
        18,
        [
            ".R...R",
            "R.R.RR",
            ".R...R",
            ".R..R.",
            ".RRRR.",
            ".R..R.",
            ".RRRR.",
        ],
        glyph_map,
    )

    # 중 (y=26..33, 7w x 8h at x=4..10): crisp ㅈ + ㅜ + rounded ㅇ
    cv.bitmap(
        4,
        26,
        [
            ".RRRRR.",
            "..R.R..",
            ".R...R.",
            "RRRRRRR",
            "...R...",
            "..RRR..",
            ".R...R.",
            "..RRR..",
        ],
        glyph_map,
    )

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c13-sign-neon-open (2x2 -> 32x32, Class B)
#    번화가 벽면 네온사인 보드(OPEN·BAR): slim 3/4 acrylic box + magenta/cyan OPEN
# ---------------------------------------------------------------------------
def gen_sign_neon_open() -> Image.Image:
    cv = Canvas(32, 32)

    # Wall/drop shadow cast bottom-right behind standoff mounts
    cv.rect(4, 28, 30, 29, C("pavement", 0))
    cv.vline(30, 7, 29, C("pavement", 0))
    cv.vline(29, 6, 28, C("kuro", 0))

    # Top wall-mount brackets / standoff pins (x=6..7, x=24..25, y=2..3)
    for bx in (6, 24):
        cv.rect(bx, 2, bx + 1, 3, C("steel", 3))
        cv.set(bx, 2, C("steel", 5))

    # Class B Slim Wall Sign Cabinet (x=2..28, y=4..27)
    # 2px visible 3/4 top bezel plane (y=4..5) catching neon spill
    cv.hline(3, 27, 4, C("kuro", 3))
    cv.hline(6, 24, 4, C("teal", 2))   # Subtle cyan top neon reflection
    cv.hline(2, 28, 5, C("steel", 4))
    cv.hline(7, 23, 5, C("glass", 4))  # Crisp top-front specular bevel

    # Dark tinted acrylic front face (x=2..28, y=6..27)
    cv.rect(2, 6, 28, 27, C("kuro", 0))
    cv.box(2, 6, 28, 27, C("kuro", 2))
    cv.vline(2, 6, 27, C("kuro", 3))   # Left lit bezel edge
    cv.hline(2, 28, 27, C("kuro", 1))

    # Small transformer box & cord stub on lower-right edge (x=29, y=21..25)
    cv.rect(28, 21, 29, 25, C("kuro", 2))
    cv.set(28, 21, C("steel", 4))

    # Ambient neon glow aura across the dark acrylic backplate
    cv.rect(3, 7, 27, 26, C("navy", 0))
    # Outer cyan neon tube halo
    cv.box(4, 7, 26, 25, C("teal", 2))
    # Bright cyan bent-glass neon border frame (with realistic dark clip breaks)
    cv.hline(6, 24, 8, C("glass", 6))
    cv.hline(6, 24, 24, C("glass", 6))
    cv.vline(4, 10, 22, C("glass", 6))
    cv.vline(26, 10, 22, C("glass", 6))
    # Rounded neon tube corners
    for cx, cy in ((5, 9), (25, 9), (5, 23), (25, 23)):
        cv.set(cx, cy, C("glass", 5))
    # Dark rubber tube-standoff clips interrupting the cyan border
    for clx, cly in ((15, 8), (15, 24), (4, 16), (26, 16)):
        cv.set(clx, cly, C("kuro", 2))

    # Upper mini header (y=10..13): glowing martini cocktail glass + "BAR" + yellow star
    # Cocktail glass on left (x=6..10, y=10..13)
    cv.hline(6, 10, 10, C("pink", 5))
    cv.hline(7, 9, 11, C("pink", 4))
    cv.set(8, 12, C("glass", 5))
    cv.hline(7, 9, 13, C("glass", 5))
    cv.set(9, 9, C("yellow", 5))  # Lemon/olive garnish spark

    # "BAR" mini neon script (x=13..24, y=10..13) in warm golden-amber neon
    bar_map = {
        "Y": C("yellow", 5),
        "o": C("orange", 3),
    }
    cv.bitmap(
        13,
        10,
        [
            "YYo.oYo.YYo",
            "Y.Y.Y.Y.Y.Y",
            "YYo.YYY.YYo",
            "YYo.Y.Y.Y.Y",
        ],
        bar_map,
    )

    # Centerpiece Magenta-Pink "OPEN" Neon Tubing (x=6..25, y=15..22)
    # First paint soft magenta glow aura behind OPEN
    cv.rect(5, 14, 25, 23, C("pink", 0))
    open_map = {
        "P": C("pink", 5),     # Hot white-pink neon tube core
        "p": C("pink", 4),     # Rounded tube bend
        "g": C("pink", 2),     # Outer magenta gas glow
        "r": C("red", 3),      # Warm red-magenta bleed
    }
    # 4 crisp 4x7 neon letters: O (6..9), P (11..14), E (16..19), N (21..24) -> total 19px (x=6..24)
    cv.bitmap(
        6,
        15,
        [
            "gPPg.PPPg.PPPP.PggP",
            "PggP.PggP.Pggg.PPgP",
            "PggP.PggP.Pggg.PPgP",
            "PggP.PPPg.PPPg.PgpP",
            "PggP.Pggg.Pggg.PgPP",
            "PggP.Pggg.Pggg.PgPP",
            "gPPg.Pggg.PPPP.PggP",
        ],
        open_map,
    )
    # Hottest white-core highlights along top-left bends of each neon letter
    for hx, hy in ((7, 15), (6, 17), (11, 15), (11, 18), (16, 15), (16, 18), (21, 15), (24, 19)):
        cv.set(hx, hy, C("white", 6))

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c13-sign-vertical-jp (1x3 -> 16x48, Class B)
#    번화가 돌출 세로 조명간판(2단): crimson/amber 포차 + electric teal 노래
# ---------------------------------------------------------------------------
def gen_sign_vertical_jp() -> Image.Image:
    cv = Canvas(16, 48)

    # Left wall mounting rail (x=1, y=4..44) & 3 projecting steel bracket arms
    cv.vline(1, 4, 44, C("kuro", 2))
    cv.vline(1, 5, 43, C("steel", 2))
    for by in (7, 23, 40):
        cv.rect(1, by, 3, by + 1, C("kuro", 1))
        cv.hline(1, 3, by, C("steel", 3))
        cv.set(1, by, C("steel", 5))  # Bolt head

    # Drop shadow beneath lower cabinet
    cv.hline(5, 14, 46, C("pavement", 0))

    # --- TIER 1: Upper Projecting Lightbox (x=3..14, y=2..24) ---
    # Class B 3px visible 3/4 brushed-aluminum top cap (y=2..4)
    cv.hline(4, 13, 2, C("steel", 3))
    cv.rect(3, 3, 14, 4, C("steel", 4))
    cv.hline(4, 11, 3, C("steel", 5))
    cv.hline(3, 14, 4, C("steel", 6))  # Crisp front top edge
    cv.set(3, 2, C("steel", 1))
    cv.set(14, 2, C("steel", 1))
    cv.set(14, 4, C("steel", 3))

    # Upper cabinet outer frame (x=3..14, y=5..24)
    cv.rect(3, 5, 14, 24, C("kuro", 1))
    cv.vline(3, 5, 24, C("steel", 2))
    cv.vline(14, 5, 24, C("kuro", 0))
    cv.hline(3, 14, 24, C("kuro", 0))

    # Crimson glowing header badge inside upper lightbox (x=4..13, y=6..9)
    cv.rect(4, 6, 13, 9, C("red", 3))
    cv.hline(5, 12, 6, C("red", 4))
    # Tiny glowing golden star/crest in header
    cv.hline(7, 10, 7, C("yellow", 5))
    cv.hline(8, 9, 8, C("cream", 6))

    # Warm amber-cream glowing main face (x=4..13, y=10..23)
    cv.rect(4, 10, 13, 23, C("orange", 4))
    cv.rect(5, 10, 12, 22, C("yellow", 4))
    cv.rect(6, 11, 11, 21, C("cream", 6))
    cv.hline(4, 13, 10, C("orange", 2))  # Mullion divider bar

    # Bold crimson-navy Korean Hangul: "포" (y=11..15) / "차" (y=17..21)
    pocha_map = {"D": C("red", 0), "R": C("red", 2)}
    cv.bitmap(
        6,
        11,
        [
            "DDDDDD",
            ".D..D.",
            ".DDDD.",
            "..DD..",
            "DDDDDD",
        ],
        pocha_map,
    )
    # 차 (x=5..12, y=17..21): left ㅊ (5..8) + right ㅏ (11..12)
    cv.bitmap(
        5,
        17,
        [
            ".DD...D.",
            "DDDD..D.",
            ".DD...DD",
            "D..D..D.",
            "D..D..D.",
        ],
        pocha_map,
    )
    # Vertical side accent pin-stripes inside lightbox
    cv.vline(4, 11, 22, C("red", 3))
    cv.vline(13, 11, 22, C("red", 2))

    # Connecting conduit between Tier 1 & Tier 2
    cv.vline(8, 25, 26, C("steel", 2))
    cv.vline(9, 25, 26, C("kuro", 1))

    # --- TIER 2: Lower Projecting Lightbox (x=3..14, y=26..45) ---
    # Class B 2px 3/4 top cap (y=26..27)
    cv.hline(3, 14, 26, C("steel", 4))
    cv.hline(4, 11, 26, C("steel", 5))
    cv.hline(3, 14, 27, C("steel", 6))
    cv.set(14, 27, C("steel", 3))

    # Lower cabinet frame (x=3..14, y=28..45)
    cv.rect(3, 28, 14, 45, C("kuro", 1))
    cv.vline(3, 28, 45, C("steel", 2))
    cv.vline(14, 28, 45, C("kuro", 0))
    cv.hline(3, 14, 45, C("kuro", 0))

    # Electric glowing teal & cyan acrylic face (x=4..13, y=29..44)
    cv.rect(4, 29, 13, 44, C("teal", 2))
    cv.rect(5, 30, 12, 43, C("teal", 4))
    cv.rect(5, 30, 12, 42, C("teal", 5))
    # Amber neon corner accents
    for cx, cy in ((4, 29), (13, 29), (4, 44), (13, 44)):
        cv.set(cx, cy, C("yellow", 4))

    # Crisp deep-navy vertical text: "노" (y=30..34) / "래" (y=37..41)
    norae_map = {"N": C("navy", 0), "W": C("cream", 6)}
    cv.bitmap(
        6,
        30,
        [
            "N....",
            "N....",
            "NNNNN",
            "..N..",
            "NNNNN",
        ],
        norae_map,
    )
    # Clean 7x5 "래" centered at x=5..11, y=37..41: ㄹ (5..7) + gap (8) + ㅐ (9..11)
    cv.bitmap(
        5,
        37,
        [
            "NNN.N.N",
            "..N.N.N",
            "NNN.NNN",
            "N...N.N",
            "NNN.N.N",
        ],
        norae_map,
    )

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c13-sign-aframe-cafe (1x2 -> 16x32, Class C)
#    인도 원목 칠판 A형 입간판: 3/4 A-frame front/back leg depth offset + coffee art
# ---------------------------------------------------------------------------
def gen_sign_aframe_cafe() -> Image.Image:
    cv = Canvas(16, 32)

    # Sidewalk contact shadow connecting front legs & offset rear legs
    cv.hline(3, 14, 29, C("pavement", 0))
    cv.hline(4, 15, 28, C("pavement", 0))
    cv.hline(9, 15, 27, C("pavement", 0))

    # Rear A-frame slanted wooden support leg & rear panel edge (shifted UP & RIGHT for 3/4 depth!)
    cv.vline(13, 5, 26, C("wood", 2))
    cv.vline(14, 7, 27, C("wood", 1))
    cv.set(14, 27, C("wood", 0))
    # Rear left leg peeking slightly behind front-left leg at y=25..26
    cv.vline(4, 25, 27, C("wood", 1))
    # Brass spreader hinge chain linking front & back frame on right side (x=12..13, y=20..21)
    cv.set(12, 21, C("yellow", 3))
    cv.set(13, 20, C("yellow", 4))

    # Top 3px 3/4 wooden ridge cap & brass hinges (x=2..13, y=3..5)
    cv.hline(3, 12, 3, C("cedar", 5))
    cv.hline(2, 13, 4, C("cedar", 6))
    cv.set(4, 4, C("yellow", 4))   # Left brass top hinge
    cv.set(10, 4, C("yellow", 4))  # Right brass top hinge
    cv.hline(2, 12, 5, C("cedar", 3))
    cv.set(13, 4, C("wood", 2))
    cv.set(13, 5, C("wood", 1))

    # Front wooden frame & legs (x=2..12, y=6..29)
    # Front left leg (x=2..3, y=6..29) & front right leg (x=11..12, y=6..29)
    cv.rect(2, 6, 3, 29, C("cedar", 4))
    cv.vline(2, 6, 29, C("cedar", 5))  # Sunlit left wood bevel
    cv.hline(2, 3, 29, C("wood", 1))
    cv.rect(11, 6, 12, 29, C("cedar", 3))
    cv.vline(12, 6, 29, C("wood", 2))
    cv.hline(11, 12, 29, C("wood", 1))

    # Upper & lower wooden cross-rails of front chalkboard frame
    cv.hline(4, 10, 6, C("cedar", 4))
    cv.hline(3, 11, 24, C("cedar", 5))  # Chalk tray lip (protruding 1px bright top)
    cv.hline(4, 10, 25, C("wood", 2))   # Underside shadow of chalk tray

    # Slate blackboard surface (x=4..10, y=7..23 -> 7w x 17h)
    cv.rect(4, 7, 10, 23, C("midori", 0))
    cv.vline(4, 7, 23, C("kuro", 0))    # Inner recessed frame shadow
    cv.hline(4, 10, 7, C("kuro", 0))

    # Chalk header banner (y=8..9): pastel coral-pink & yellow bunting dots
    cv.set(5, 8, C("yellow", 4))
    cv.set(7, 8, C("pink", 4))
    cv.set(9, 8, C("teal", 4))

    # Hand-drawn chalk steaming coffee cup icon (x=5..10, y=10..16)
    # Steam wisps
    cv.set(6, 10, C("coolwhite", 4))
    cv.set(8, 10, C("coolwhite", 4))
    cv.set(7, 11, C("coolwhite", 3))
    # Chalk coffee cup bowl + handle + saucer
    cv.hline(5, 8, 12, C("cream", 6))
    cv.hline(5, 8, 13, C("cream", 5))
    cv.set(9, 13, C("cream", 4))  # Cup ear handle
    cv.set(9, 14, C("cream", 4))
    cv.hline(5, 8, 14, C("cream", 5))
    cv.hline(6, 7, 15, C("cream", 4))
    cv.hline(5, 9, 16, C("white", 5))  # Saucer line

    # Chalk daily special menu lines & prices (y=18..22)
    cv.hline(5, 8, 18, C("yellow", 5))  # "CAFE" chalk title
    cv.hline(5, 7, 20, C("white", 5))
    cv.set(9, 20, C("pink", 4))
    cv.hline(5, 7, 22, C("white", 4))
    cv.set(9, 22, C("yellow", 4))

    # Tiny white & pink chalk sticks resting on tray at y=23
    cv.hline(5, 6, 23, C("white", 6))
    cv.set(9, 23, C("pink", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c13-sign-led-totem (2x4 -> 32x64, Class B)
#    도심 광장 대형 디지털 사이니지 탑: sleek matte-black DOOH monolith + vibrant poster
# ---------------------------------------------------------------------------
def gen_sign_led_totem() -> Image.Image:
    cv = Canvas(32, 64)

    # Bottom-right plaza contact shadow
    cv.rect(5, 59, 29, 61, C("pavement", 0))
    cv.hline(7, 28, 62, C("pavement", 0))
    cv.rect(26, 55, 29, 59, C("pavement", 0))

    # Heavy 3/4 Plaza Plinth Base (x=4..27, y=52..60)
    # 4px visible 3/4 top deck around totem column (y=52..55)
    cv.rect(5, 52, 26, 53, C("steel", 3))
    cv.rect(4, 54, 27, 55, C("steel", 4))
    cv.hline(4, 22, 54, C("steel", 5))
    cv.hline(4, 27, 55, C("steel", 5))   # Crisp front plinth bevel
    cv.set(27, 55, C("steel", 2))
    # Plinth vertical front apron (y=56..60)
    cv.rect(4, 56, 27, 60, C("kuro", 1))
    cv.hline(4, 27, 56, C("kuro", 0))    # 1px overhang shadow under plinth lip
    cv.vline(4, 54, 60, C("kuro", 2))
    cv.vline(27, 54, 60, C("kuro", 0))
    cv.hline(4, 27, 60, C("kuro", 0))
    # Recessed glowing cyan architectural courtesy LED strip in plinth (y=58)
    cv.hline(7, 24, 58, C("glass", 5))
    cv.hline(9, 22, 58, C("glass", 6))
    cv.hline(7, 24, 59, C("teal", 2))

    # Main Sleek Matte-Black DOOH Totem Housing (x=6..25, y=3..53)
    # Strictly vertical left/right outer edges x=6 & x=25 (zero trapezoid / zero isometric side)
    # Class B 4px visible 3/4 Top Cap (y=3..6)
    cv.hline(7, 24, 3, C("kuro", 3))
    cv.rect(6, 4, 25, 5, C("kuro", 4))
    cv.hline(7, 20, 4, C("kuro", 5))
    cv.hline(6, 25, 6, C("steel", 4))    # Anodized front top edge highlight
    cv.hline(7, 19, 6, C("steel", 5))
    # Top ambient light sensor / 5G puck at center of top plane
    cv.hline(15, 16, 4, C("kuro", 1))
    cv.set(15, 3, C("steel", 5))

    # Matte-black front monolith chassis (x=6..25, y=7..53)
    cv.rect(6, 7, 25, 53, C("kuro", 1))
    cv.vline(6, 7, 53, C("kuro", 3))     # Left lit anodized chamfer
    cv.vline(7, 7, 53, C("kuro", 2))
    cv.vline(25, 7, 53, C("kuro", 0))    # Right shaded chamfer
    cv.hline(6, 25, 7, C("kuro", 0))     # Subtle eave line under top cap
    cv.hline(6, 25, 53, C("kuro", 0))

    # Top bezel smart camera eye & speaker micro-slots (y=8..9)
    cv.set(15, 8, C("glass", 4))
    cv.set(16, 8, C("kuro", 0))
    for sx in (10, 12, 19, 21):
        cv.set(sx, 8, C("kuro", 0))

    # Vibrant 4K Glowing DOOH Poster Screen (x=8..23, y=10..46 -> 16w x 37h)
    # Slim inner silver bezel
    cv.box(8, 10, 23, 46, C("kuro", 3))
    # Poster gradient background (x=9..22, y=11..45: 14w x 35h)
    for y in range(11, 46):
        if y < 18:
            bg = C("navy", 1) if y < 15 else C("navy", 2)
        elif y < 25:
            bg = C("navy", 3) if y < 21 else C("pink", 2)
        elif y < 33:
            bg = C("pink", 3) if y < 29 else C("orange", 3)
        elif y < 39:
            bg = C("teal", 2)
        else:
            bg = C("navy", 1)
        cv.hline(9, 22, y, bg)

    # Cyber-grid perspective horizon lines in lower teal zone (y=33..38)
    cv.hline(9, 22, 33, C("glass", 6))
    cv.hline(9, 22, 36, C("teal", 4))
    for gx in (10, 13, 16, 19, 21):
        cv.vline(gx, 34, 38, C("teal", 3))

    # Glowing Golden Sun / Neon Halo Disk on poster (center x=15..16, y=21..28)
    for y in range(19, 29):
        for x in range(11, 21):
            dx = x - 15.5
            dy = y - 23.5
            d = math.hypot(dx, dy)
            if d <= 4.3:
                if y in (23, 25, 27):
                    # Stylish synthwave horizontal scan cuts
                    cv.set(x, y, C("pink", 3) if y == 27 else C("orange", 4))
                elif d <= 2.6:
                    cv.set(x, y, C("cream", 6))
                else:
                    cv.set(x, y, C("yellow", 5))

    # Stylish Dark Silhouette Urban Model / Headphones Bust in foreground (x=12..19, y=24..38)
    # Headphone arch
    cv.hline(13, 18, 23, C("glass", 6))
    cv.vline(12, 24, 27, C("teal", 5))
    cv.vline(19, 24, 27, C("pink", 4))
    # Head & streetwear jacket shoulders silhouette
    cv.rect(14, 24, 17, 28, C("navy", 0))
    cv.set(14, 25, C("glass", 5))        # Rim light on temple/visor
    cv.hline(14, 17, 26, C("pink", 5))   # Glowing neon visor sunglasses!
    cv.rect(12, 29, 19, 38, C("navy", 0))
    cv.vline(12, 30, 38, C("glass", 5))  # Cyan neon rim light along left jacket shoulder
    cv.vline(19, 30, 38, C("pink", 4))   # Magenta neon rim light along right shoulder
    cv.vline(15, 30, 37, C("yellow", 4)) # Hoodie zipper highlight

    # Top Campaign Badge ("NEW" crimson pill + white headline, y=12..16)
    cv.rect(10, 12, 16, 14, C("red", 3))
    cv.hline(11, 15, 13, C("white", 6))
    cv.hline(18, 21, 13, C("glass", 6))
    cv.hline(10, 20, 16, C("white", 5))

    # Lower Screen Promo Footer Banner (x=9..22, y=39..45): crisp white/yellow typography + arrow
    cv.rect(9, 39, 22, 45, C("navy", 0))
    cv.hline(10, 17, 40, C("yellow", 5))
    cv.hline(10, 15, 42, C("white", 6))
    cv.hline(10, 18, 44, C("teal", 4))
    # Bright CTA play/arrow button at bottom-right of screen (x=19..21, y=41..43)
    cv.rect(19, 41, 21, 43, C("pink", 4))
    cv.set(20, 42, C("white", 6))

    # Subtle diagonal glass reflection glint on upper-left of DOOH screen
    for i in range(5):
        cv.set(9 + i, 15 - i if 15 - i >= 11 else 11, C("glass", 5))

    # Lower interactive kiosk touch bar & mini QR badge on matte bezel (y=48..51)
    cv.hline(9, 15, 49, C("kuro", 3))
    cv.set(10, 50, C("teal", 4))  # NFC tap wave dot
    cv.set(12, 50, C("steel", 4))
    # Mini crisp 3x3 QR code plaque (x=19..21, y=48..50)
    cv.rect(19, 48, 21, 50, C("white", 5))
    cv.set(20, 49, C("kuro", 0))
    cv.set(21, 48, C("kuro", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c13-sign-barber-pole (1x2 -> 16x32, Class C)
#    이용원·바버숍 회전 삼색 사인볼: chrome dome + glass cylinder + red/white/blue helix
# ---------------------------------------------------------------------------
def gen_sign_barber_pole() -> Image.Image:
    cv = Canvas(16, 32)

    # Wall mounting backplate & twin iron bracket arms on left (x=1..4)
    cv.vline(1, 6, 26, C("kuro", 1))
    cv.vline(2, 7, 25, C("steel", 2))
    for by in (8, 23):
        cv.hline(2, 5, by, C("steel", 3))
        cv.hline(2, 5, by + 1, C("kuro", 1))
        cv.set(1, by, C("steel", 5))

    # Soft wall/drop shadow below lower acorn finial
    cv.hline(7, 11, 30, C("pavement", 0))

    # Top Chrome Finial & 3/4 Dome Cap (center x=8, span x=4..12, y=2..9)
    # Finial ball (x=7..9, y=2..3)
    cv.hline(7, 9, 2, C("steel", 5))
    cv.set(7, 2, C("white", 6))
    cv.hline(7, 9, 3, C("steel", 3))
    # Rounded chrome dome (y=4..6)
    cv.hline(6, 10, 4, C("steel", 5))
    cv.set(6, 4, C("white", 6))
    cv.hline(5, 11, 5, C("steel", 4))
    cv.hline(5, 7, 5, C("white", 6))
    cv.set(11, 5, C("steel", 2))
    cv.hline(5, 11, 6, C("steel", 3))
    cv.set(6, 6, C("steel", 6))
    cv.set(11, 6, C("steel", 1))
    # 3/4 Elliptical Chrome Collar Ring (y=7..8, x=4..12)
    cv.hline(4, 12, 7, C("steel", 5))
    cv.hline(5, 8, 7, C("white", 6))
    cv.set(12, 7, C("steel", 2))
    cv.hline(4, 12, 8, C("steel", 2))
    cv.hline(5, 9, 8, C("steel", 4))
    cv.set(4, 8, C("kuro", 1))
    cv.set(12, 8, C("kuro", 0))

    # Glowing Spiraled Red-White-Blue Glass Cylinder (x=5..11, y=9..23)
    for y in range(9, 24):
        for x in range(5, 12):
            # Diagonal barber helix phase (period = 9: 0..2 red, 3..5 white, 6..8 blue)
            phase = (x + y) % 9
            # Cylindrical horizontal shading index across x=5..11
            # x=5: left glass edge, x=6: outer glass specular column, x=7..8: bright lit core,
            # x=9: mid tone, x=10: curved right shadow, x=11: dark glass contour
            if x == 5:
                if phase < 3:
                    col = C("red", 2)
                elif phase < 6:
                    col = C("coolwhite", 3)
                else:
                    col = C("blue", 2)
            elif x == 11:
                if phase < 3:
                    col = C("red", 0)
                elif phase < 6:
                    col = C("coolwhite", 1)
                else:
                    col = C("navy", 1)
            elif x == 6:
                # Continuous glossy outer glass tube highlight!
                if phase < 3:
                    col = C("red", 5)
                elif phase < 6:
                    col = C("white", 6)
                else:
                    col = C("glass", 6)
            elif x in (7, 8):
                if phase < 3:
                    col = C("red", 4) if x == 7 else C("red", 3)
                elif phase < 6:
                    col = C("white", 6) if x == 7 else C("white", 5)
                else:
                    col = C("blue", 4) if x == 7 else C("blue", 3)
            elif x == 9:
                if phase < 3:
                    col = C("red", 2)
                elif phase < 6:
                    col = C("coolwhite", 4)
                else:
                    col = C("blue", 2)
            else:  # x == 10
                if phase < 3:
                    col = C("red", 1)
                elif phase < 6:
                    col = C("coolwhite", 2)
                else:
                    col = C("blue", 1)
            cv.set(x, y, col)

    # Top shadow cast just inside glass cylinder under upper chrome ring (y=9)
    cv.hline(6, 10, 9, C("coolwhite", 2))

    # Bottom Chrome Collar & Bowl Endcap (x=4..12, y=24..29)
    cv.hline(4, 12, 24, C("steel", 5))
    cv.hline(5, 8, 24, C("white", 6))
    cv.set(12, 24, C("steel", 2))
    cv.hline(4, 12, 25, C("steel", 3))
    cv.set(12, 25, C("kuro", 1))
    cv.hline(5, 11, 26, C("steel", 4))
    cv.set(6, 26, C("steel", 6))
    cv.set(11, 26, C("steel", 1))
    cv.hline(6, 10, 27, C("steel", 2))
    # Bottom acorn finial
    cv.hline(7, 9, 28, C("steel", 4))
    cv.set(8, 29, C("kuro", 2))

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c13-sign-retro-round (2x2 -> 32x32, Class C)
#    골목 감성 원형 돌출 간판: black wrought-iron scroll bracket + 3/4 backlit cream disc
# ---------------------------------------------------------------------------
def gen_sign_retro_round() -> Image.Image:
    cv = Canvas(32, 32)

    # Subtle ground/wall shadow cue at bottom
    cv.hline(12, 24, 30, C("pavement", 0))

    # Vertical wrought-iron wall mounting plate on left (x=2..4, y=3..27)
    cv.rect(2, 3, 3, 27, C("kuro", 1))
    cv.vline(2, 3, 27, C("kuro", 3))
    cv.vline(4, 4, 26, C("kuro", 0))
    # Bolt heads on mounting flange
    for by in (4, 15, 26):
        cv.set(3, by, C("steel", 4))

    # Horizontal wrought-iron top arm (x=4..27, y=5..6) + spear/scroll tip (x=27..29)
    cv.hline(4, 27, 5, C("kuro", 4))
    cv.hline(4, 27, 6, C("kuro", 1))
    # Decorative curled finial tip on right end (x=27..29, y=3..7)
    cv.set(27, 4, C("kuro", 3))
    cv.set(28, 3, C("kuro", 4))
    cv.set(29, 4, C("kuro", 2))
    cv.set(29, 5, C("kuro", 3))
    cv.set(28, 6, C("kuro", 1))
    cv.set(27, 7, C("kuro", 2))

    # Graceful wrought-iron diagonal brace & S-scroll curl under top arm (x=4..11, y=7..14)
    for i in range(6):
        cv.set(4 + i, 12 - i, C("kuro", 2))
        cv.set(4 + i, 13 - i, C("kuro", 0))
    # Decorative C-curl inside bracket triangle
    for sx, sy in ((5, 8), (6, 8), (6, 9), (8, 10), (9, 10), (9, 9)):
        cv.set(sx, sy, C("kuro", 3))

    # Twin iron hanging rings/chains at x=13 and x=21 (y=7..9)
    for hx in (13, 21):
        cv.vline(hx, 7, 9, C("steel", 3))
        cv.vline(hx + 1, 7, 9, C("kuro", 1))

    # 3/4 Circular Drum Lightbox (center=(17, 19), radius=9.2)
    # Give authentic 3/4 drum thickness by offsetting a dark steel back/top drum cylinder 1-2px up-right!
    cx, cy = 17.0, 19.5
    # Back/top 3/4 metal drum thickness band (centered slightly up at cy - 1.3)
    for y in range(8, 29):
        for x in range(7, 28):
            d_top = math.hypot(x - (cx + 0.4), y - (cy - 1.3))
            if d_top <= 9.3:
                # Top-left of drum cylinder catches overhead light; bottom-right goes dark
                if y < 14 and x < 21:
                    cv.set(x, y, C("kuro", 4))
                elif y < 17:
                    cv.set(x, y, C("kuro", 2))
                else:
                    cv.set(x, y, C("kuro", 0))

    # Front Circular Sign Face & Navy Rim (centered at (17.0, 19.5), radius=9.2)
    for y in range(10, 30):
        for x in range(7, 27):
            d = math.hypot(x - cx, y - cy)
            if d <= 9.2:
                if d >= 7.8:
                    # Deep navy-iron front bezel ring
                    if x + y < 34:
                        cv.set(x, y, C("navy", 2))
                    else:
                        cv.set(x, y, C("navy", 0))
                elif d >= 6.8:
                    # Warm cream outer glow vignette / pinstripe
                    cv.set(x, y, C("cream", 4))
                elif d <= 4.5:
                    # Brightest warm backlit center
                    cv.set(x, y, C("cream", 6))
                else:
                    cv.set(x, y, C("cream", 5))

    # Minimalist Boutique Icon & Pixel Lettering inside Cream Disc (center x=17, y=19)
    # Top emblem (y=14..18): charming deep-navy crescent moon & steaming cup / star mark
    logo_map = {
        "N": C("navy", 1),
        "n": C("navy", 2),
        "G": C("yellow", 3),
    }
    # Boutique coffee cup + golden star accent (x=14..20, y=14..18)
    cv.bitmap(
        14,
        14,
        [
            "..G.G..",
            ".NNNN..",
            ".NNNNn.",
            "..NN...",
            ".NNNN..",
        ],
        logo_map,
    )

    # Crisp minimalist "CAFE" pixel typography across center-lower disc (x=11..23, y=20..24)
    # C (11..13), A (15..17), F (19..20), E (22..23) -> 13px wide (x=11..23)
    cv.bitmap(
        11,
        20,
        [
            "NNN.nNn.NN.NN",
            "N...N.N.N..N.",
            "N...NNN.NN.NN",
            "N...N.N.N..N.",
            "NNN.N.N.N..NN",
        ],
        logo_map,
    )
    # Subtle brass side rivets on navy bezel
    cv.set(9, 19, C("yellow", 4))
    cv.set(25, 19, C("yellow", 3))

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c13-sign-billboard-m (4x2 -> 64x32, Class B)
#    상가 가로형 LED 전광판 사인: wide 3/4 hooded LED matrix cabinet + 특가세일 24H
# ---------------------------------------------------------------------------
def gen_sign_billboard_m() -> Image.Image:
    cv = Canvas(64, 32)

    # Wall/eave drop shadow underneath wide cabinet (shifted bottom-right)
    cv.rect(4, 28, 62, 29, C("pavement", 0))
    cv.vline(62, 9, 29, C("pavement", 0))

    # Rear steel mounting brackets along top & bottom wall flange
    for bx in (8, 24, 39, 55):
        cv.rect(bx, 3, bx + 1, 4, C("steel", 3))
        cv.set(bx, 3, C("steel", 5))
        cv.hline(bx, bx + 1, 28, C("kuro", 2))

    # Class B Wide Commercial LED Fascia Cabinet (x=2..61, y=5..27)
    # Strictly vertical outer edges x=2 and x=61 (zero trapezoid / zero side face!)
    # 4px visible 3/4 Top Weatherproof Cabinet Roof & Rain Hood (y=5..8)
    cv.hline(3, 60, 5, C("kuro", 3))
    cv.rect(2, 6, 61, 7, C("kuro", 4))
    cv.hline(3, 46, 6, C("steel", 3))
    # Sheet-metal expansion seam ribs across 3/4 top plane
    for rx in (16, 31, 46):
        cv.vline(rx, 5, 7, C("kuro", 2))
        cv.vline(rx + 1, 5, 7, C("steel", 4))
    # Crisp 1px front visor edge highlight at y=8 + 1px under-visor shadow at y=9
    cv.hline(2, 61, 8, C("steel", 5))
    cv.hline(48, 61, 8, C("steel", 4))
    cv.hline(2, 61, 9, C("kuro", 0))

    # Cabinet front frame (x=2..61, y=10..27)
    cv.rect(2, 10, 61, 27, C("kuro", 1))
    cv.vline(2, 6, 27, C("kuro", 3))     # Lit left cabinet edge
    cv.vline(3, 10, 26, C("kuro", 2))
    cv.vline(61, 6, 27, C("kuro", 0))    # Shaded right cabinet edge
    cv.hline(2, 61, 27, C("kuro", 0))
    cv.hline(3, 60, 26, C("kuro", 2))

    # Power conduit junction box on right side (x=60..61, y=22..25)
    cv.set(60, 24, C("steel", 3))

    # Pitch-Dark SMD LED Dot-Matrix Field (x=4..59, y=10..25 -> 56w x 16h)
    for y in range(10, 26):
        for x in range(4, 60):
            # Subtle alternating SMD LED pitch matrix texture
            cv.set(x, y, C("kuro", 0) if (x + y) % 2 == 0 else C("navy", 0))

    # Top & bottom scrolling LED marquee chaser border lights (y=10 and y=25)
    chaser_cols = [C("yellow", 5), C("orange", 4), C("red", 4), C("kuro", 1)]
    for x in range(5, 59):
        c_top = chaser_cols[x % 4]
        c_bot = chaser_cols[(x + 2) % 4]
        cv.set(x, 10, c_top)
        cv.set(x, 25, c_bot)

    # LEFT ZONE (x=5..15, y=12..23): Flashing Crimson & Gold "HOT >>" Arrow Badge
    cv.box(5, 12, 15, 23, C("red", 3))
    cv.rect(6, 13, 14, 22, C("red", 1))
    # Glowing double chevron arrows ">>" in bright yellow/white LEDs (x=7..13, y=14..21)
    arrow_map = {
        "W": C("cream", 6),
        "Y": C("yellow", 5),
        "O": C("orange", 4),
    }
    cv.bitmap(
        7,
        14,
        [
            "YO..YO.",
            ".YW..YW",
            "..YW..Y",
            "..YW..Y",
            ".YW..YW",
            "YO..YO.",
        ],
        arrow_map,
    )
    # Corner hot-pink/red LED sparks
    for cx, cy in ((5, 12), (15, 12), (5, 23), (15, 23)):
        cv.set(cx, cy, C("red", 5))

    # CENTER ZONE (x=17..44, y=13..22): Bold 10px-tall Hangul LED Matrix "특가세일"
    # 4 crisp Hangul glyphs: 특 (17..22), 가 (24..29), 세 (31..37, 7w!), 일 (39..44)
    led_glyph_map = {
        "H": C("cream", 6),    # Top row hot LED highlight
        "Y": C("yellow", 5),   # Bright amber-yellow LED
        "y": C("yellow", 4),   # Mid gold LED
        "o": C("orange", 3),   # Warm LED matrix shadow drop
    }

    # 1) 특 (x=17..22, y=13..22): ㅌ (13..17) + ㅡ (19) + ㄱ (21..22)
    cv.bitmap(
        17,
        13,
        [
            "HHHHHH",
            "Y.....",
            "YYYYY.",
            "Y.....",
            "yyyyyy",
            "......",
            "YYYYYY",
            "......",
            "yyyyyy",
            "....yy",
        ],
        led_glyph_map,
    )
    # 2) 가 (x=24..29, y=13..22): ㄱ (left 24..26) + ㅏ (right 28..29)
    cv.bitmap(
        24,
        13,
        [
            "HHH.H.",
            "..Y.Y.",
            "..Y.Y.",
            "..Y.YY",
            ".y..Y.",
            ".y..y.",
            "y...y.",
            "y...y.",
            "....y.",
            "....y.",
        ],
        led_glyph_map,
    )
    # 3) 세 (x=31..37, y=13..22, 7w): ㅅ (31..33) + ㅓ tick (34, y=15) + ㅔ twin bars (35 & 37)
    cv.bitmap(
        31,
        13,
        [
            ".H..H.H",
            ".Y..Y.Y",
            ".Y.YY.Y",
            "Y.Y.Y.Y",
            "Y.Y.Y.Y",
            "y.y.y.y",
            "....y.y",
            "....y.y",
            "....y.y",
            "....y.y",
        ],
        led_glyph_map,
    )

    # 4) 일 (x=39..44, y=13..22): ㅇ (top left 39..41) + ㅣ (top right 44) + ㄹ (bottom 39..44)
    cv.bitmap(
        39,
        13,
        [
            ".HH..H",
            "Y..Y.Y",
            "Y..Y.Y",
            ".YY..Y",
            ".....y",
            "YYYYYY",
            ".....y",
            "yyyyyy",
            "y.....",
            "yyyyyy",
        ],
        led_glyph_map,
    )

    # RIGHT ZONE (x=46..58, y=12..23): Glowing Emerald-Mint "24H" / "OPEN" LED Box
    cv.box(46, 12, 58, 23, C("green", 4))
    cv.rect(47, 13, 57, 22, C("green", 0))
    em_map = {
        "G": C("green", 5),
        "g": C("teal", 4),
    }
    # Crisp "24H" (x=48..56, y=15..20: 2=48..50, 4=51..53, H=55..56 -> let's use 3+3+3 with 1px gaps across x=47..57!)
    # 2 (47..49), 4 (51..53), H (55..57) -> exact 11px (x=47..57)!
    cv.bitmap(
        47,
        15,
        [
            "GGG.G.G.G.G",
            "..G.G.G.G.G",
            "GGG.GGG.GGG",
            "G.....G.G.G",
            "GGG...G.G.G",
        ],
        em_map,
    )
    cv.hline(48, 56, 21, C("teal", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c13-sign-alley-arch (4x3 -> 64x48, Class C)
#    전통시장·먹자골목 입구 아치 사인: festive steel arch + 먹자골목 marquee + lanterns
# ---------------------------------------------------------------------------
def gen_sign_alley_arch() -> Image.Image:
    cv = Canvas(64, 48)

    # Ground contact shadows under left (x=3..11) and right (x=52..60) pillar plinths
    # Center alleyway (x=15..50, y=25..47) stays completely open for players to walk through!
    cv.rect(4, 44, 14, 46, C("pavement", 0))
    cv.hline(5, 13, 47, C("pavement", 0))
    cv.rect(53, 44, 62, 46, C("pavement", 0))
    cv.hline(54, 61, 47, C("pavement", 0))

    # Left & Right Carved Stone/Concrete Column Plinths (y=38..45) with 3px 3/4 top collar (y=38..40)
    for px0 in (3, 52):
        # 3/4 top stone collar (y=38..40)
        cv.hline(px0 + 1, px0 + 7, 38, C("stone", 4))
        cv.rect(px0, 39, px0 + 8, 40, C("stone", 5))
        cv.hline(px0, px0 + 5, 39, C("stone", 6))
        cv.set(px0 + 8, 40, C("stone", 3))
        # Front vertical stone block (y=41..45)
        cv.rect(px0, 41, px0 + 8, 45, C("stone", 3))
        cv.hline(px0, px0 + 8, 41, C("stone", 1))  # 1px under-collar shadow
        cv.vline(px0, 39, 45, C("stone", 4))
        cv.vline(px0 + 8, 39, 45, C("stone", 1))
        cv.hline(px0, px0 + 8, 45, C("stone", 0))
        # Recessed decorative panel on plinth front
        cv.box(px0 + 2, 42, px0 + 6, 44, C("stone", 2))

    # Twin Crimson-and-Charcoal Steel Archway Truss Pillars (left x=4..10, right x=53..59, y=14..38)
    for px0 in (4, 53):
        # Outer twin vertical steel pipes (px0..px0+1 and px0+5..px0+6)
        for pipe_x in (px0, px0 + 5):
            cv.vline(pipe_x, 14, 38, C("aka", 5))       # Sunlit crimson pipe edge
            cv.vline(pipe_x + 1, 14, 38, C("red", 2))   # Shaded crimson pipe right
        # Dark steel inner lattice web & horizontal cross-ties
        for y in range(15, 39):
            cv.hline(px0 + 2, px0 + 4, y, C("kuro", 0) if y % 4 == 0 else C("kuro", 2))
            if y % 4 == 1:
                cv.set(px0 + 2, y, C("steel", 3))
            elif y % 4 == 2:
                cv.set(px0 + 3, y, C("steel", 3))
            elif y % 4 == 3:
                cv.set(px0 + 4, y, C("steel", 3))
        # Brass collar bands at y=19 and y=33
        for ry in (19, 33):
            cv.hline(px0, px0 + 6, ry, C("yellow", 4))
            cv.set(px0 + 6, ry, C("orange", 2))

    # Warm Golden Pillar Sconce Lanterns mounted on inner faces of pillars (y=26..30)
    # Left pillar inner sconce (x=11..12), Right pillar inner sconce (x=51..52)
    for sx, bracket_x in ((11, 10), (51, 53)):
        cv.set(bracket_x, 28, C("kuro", 2))
        cv.hline(sx, sx + 1, 26, C("kuro", 3))
        cv.rect(sx, 27, sx + 1, 29, C("yellow", 5))
        cv.set(sx, 28, C("cream", 6))
        cv.hline(sx, sx + 1, 30, C("orange", 3))

    # Curved Steel Arch Spandrel Braces under the main crossbeam (y=17..24)
    # Left curved spandrel (x=11..18, y=17..24) & Right curved spandrel (x=45..52, y=17..24)
    for dx in range(8):
        y_end = 24 - int(dx * 0.9)
        cv.vline(11 + dx, 17, y_end, C("kuro", 2))
        cv.set(11 + dx, y_end, C("yellow", 4))
        cv.vline(52 - dx, 17, y_end, C("kuro", 2))
        cv.set(52 - dx, y_end, C("yellow", 4))

    # Upper Festive Roofed Arch Header & 3/4 Tile/Steel Crest (x=2..61, y=2..17)
    # Stepped traditional-modern roof canopy with visible 4-5px 3/4 kawara roof slope!
    # Center higher gable tier (x=11..52, y=2..6) + side wing eaves (x=2..11 and x=52..61, y=5..9)
    # Side wing 3/4 roof planes
    cv.rect(3, 5, 11, 7, C("kawara", 3))
    cv.rect(52, 5, 60, 7, C("kawara", 2))
    cv.hline(2, 11, 8, C("kawara", 5))
    cv.hline(52, 61, 8, C("kawara", 4))
    cv.hline(2, 11, 9, C("kuro", 0))
    cv.hline(52, 61, 9, C("kuro", 0))
    # Upturned decorative eave tips + golden finials at x=2 and x=61
    cv.set(2, 7, C("yellow", 4))
    cv.set(61, 7, C("yellow", 3))

    # Main central 3/4 kawara roof crown (x=10..53, y=2..6, 5px visible 3/4 top roof!)
    cv.hline(12, 51, 2, C("kawara", 5))     # Top ridge beam
    cv.hline(11, 52, 3, C("kawara", 3))
    cv.hline(11, 52, 4, C("kawara", 4))
    cv.hline(10, 53, 5, C("kawara", 3))
    # Vertical kawara tile ribs across 3/4 roof slope (y=3..5)
    for tx in range(13, 51, 3):
        cv.vline(tx, 3, 5, C("kawara", 2))
        cv.set(tx + 1, 4, C("kawara", 5))
    cv.hline(10, 53, 6, C("yellow", 4))     # Golden eave trim molding
    cv.hline(10, 53, 7, C("kuro", 0))       # 1px eave shadow onto signboard
    # Golden roof ridge ornaments at ends & center
    for fx in (11, 31, 32, 52):
        cv.set(fx, 1, C("yellow", 5))
        cv.set(fx, 2, C("orange", 4))

    # Flanking Red Truss Header Boxes (x=4..11 and x=52..59, y=10..16)
    for hx0 in (4, 52):
        cv.rect(hx0, 10, hx0 + 7, 16, C("red", 2))
        cv.box(hx0, 10, hx0 + 7, 16, C("aka", 1))
        # Golden traditional lattice emblem in side header
        cv.box(hx0 + 2, 11, hx0 + 5, 15, C("yellow", 4))
        cv.rect(hx0 + 3, 12, hx0 + 4, 14, C("orange", 4))

    # Central Illuminated Market Marquee Signboard (x=11..52, y=7..18 -> 42w x 12h)
    cv.rect(11, 7, 52, 18, C("red", 3))
    cv.box(11, 7, 52, 18, C("red", 1))
    # Warm marquee bulb dots around top & bottom crimson frame
    for bx in range(13, 51, 3):
        cv.set(bx, 7, C("yellow", 5))
        cv.set(bx, 18, C("yellow", 5))
    # Deep night-navy/burgundy glowing inner signboard field (x=13..50, y=8..17 -> 38w x 10h)
    cv.rect(13, 8, 50, 17, C("navy", 0))
    cv.hline(13, 50, 8, C("aka", 1))

    # Bold, unmistakable Korean Hangul Market Title: "먹자골목" (x=15..48, y=9..16)
    # 4 syllables x 7w x 8h with 2px gaps: 먹 (15..21), 자 (24..30), 골 (33..39), 목 (42..48) -> 15..48!
    arch_text_map = {
        "W": C("cream", 6),
        "Y": C("yellow", 5),
        "s": C("orange", 2),   # 1px warm drop shadow
    }
    # 1) 먹 (x=15..21, y=9..16): ㅁ (15..17, 9..12) + ㅓ (19..20, 9..13) + ㄱ (16..20, 14..16)
    cv.bitmap(
        15,
        9,
        [
            "WWW..W.",
            "W.W.WW.",
            "W.W..W.",
            "WWW..Ws",
            ".......",
            ".YYYYY.",
            ".....Ys",
            ".....Ys",
        ],
        arch_text_map,
    )
    # 2) 자 (x=24..30, y=9..16): ㅈ (24..28, 10..15) + ㅏ (29..30, 9..16)
    cv.bitmap(
        24,
        9,
        [
            ".....W.",
            "WWWW.W.",
            "..W..W.",
            ".W.W.WW",
            ".W.W.Ws",
            "Y...YY.",
            ".....Ys",
            ".....Ys",
        ],
        arch_text_map,
    )
    # 3) 골 (x=33..39, y=9..16): ㄱ (34..38, 9..10) + ㅗ (33..39, 11..12) + ㄹ (34..38, 13..16)
    cv.bitmap(
        33,
        9,
        [
            ".WWWWW.",
            ".....W.",
            "...W...",
            "WWWWWWW",
            ".YYYYY.",
            ".....Y.",
            ".YYYYY.",
            ".Y...YY",
        ],
        arch_text_map,
    )
    # Refine bottom of ㄹ in 골 (y=13..16: 4 rows -> top bar 13, right+mid bar 14, left+bot 15..16)
    cv.rect(33, 13, 39, 16, C("navy", 0))
    cv.bitmap(
        33,
        13,
        [
            ".YYYYY.",
            "...YYY.",
            ".YYY...",
            ".YYYYYs",
        ],
        arch_text_map,
    )
    # Better 5-row ㄹ starting at y=12 (put ㄱ at 9..10, ㅗ bar at 11 with tick at 10!):
    cv.rect(33, 9, 39, 16, C("navy", 0))
    cv.bitmap(
        33,
        9,
        [
            ".WWWWW.",
            "...W.W.",
            "WWWWWWW",
            ".YYYYY.",
            ".....Y.",
            ".YYYYY.",
            ".Y.....",
            ".YYYYYs",
        ],
        arch_text_map,
    )

    # 4) 목 (x=42..48, y=9..16): ㅁ (43..47, 9..11) + ㅗ (42..48, 12..13) + ㄱ (43..47, 14..16)
    cv.bitmap(
        42,
        9,
        [
            ".WWWWW.",
            ".W...W.",
            ".WWWWW.",
            "...W...",
            "WWWWWWW",
            ".YYYYY.",
            ".....Ys",
            ".....Ys",
        ],
        arch_text_map,
    )

    # Festive Draped Paper Lantern Garland hanging beneath central signboard (x=13..50, y=19..25)
    # Graceful catenary wire sagging from y=19 at ends to y=21 at center
    for x in range(12, 52):
        sag = int(round(2.0 * math.sin((x - 12) / 39.0 * math.pi)))
        wy = 19 + sag
        cv.set(x, wy, C("kuro", 2))

    # 7 glowing 3x4 paper lanterns along the garland (alternating crimson, gold, teal, pink)
    lantern_specs = [
        (15, 20, "red"),
        (20, 21, "yellow"),
        (25, 21, "teal"),
        (31, 21, "red"),
        (37, 21, "pink"),
        (42, 21, "yellow"),
        (47, 20, "teal"),
    ]
    for lx, ly, ramp in lantern_specs:
        cv.hline(lx, lx + 2, ly - 1, C("kuro", 2))         # Top lantern cap
        cv.rect(lx, ly, lx + 2, ly + 2, C(ramp, 4))        # Glowing silk lantern body
        cv.set(lx + 1, ly + 1, C(ramp, 5))                 # Hot internal bulb core
        cv.vline(lx + 2, ly, ly + 2, C(ramp, 3))           # Right curved shade
        cv.hline(lx, lx + 2, ly + 3, C("kuro", 1))         # Bottom cap
        cv.set(lx + 1, ly + 4, C("yellow", 4))             # Golden tassel!

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c13-sign-flag-feather (1x3 -> 16x48, Class C)
#     거리 상점 페더 깃발 배너(스우퍼): curved orange/white feather flag + weighted base
# ---------------------------------------------------------------------------
def gen_sign_flag_feather() -> Image.Image:
    cv = Canvas(16, 48)

    # Sidewalk contact shadow shifted bottom-right
    cv.hline(4, 14, 46, C("pavement", 0))
    cv.hline(3, 14, 45, C("pavement", 0))
    cv.hline(3, 14, 44, C("asphalt", 0))

    # Crossed Steel Base Feet & Heavy Matte-Black Water-Weight Bag (x=2..13, y=39..45)
    # Crossed steel feet tips peeking out
    cv.hline(2, 3, 45, C("steel", 3))
    cv.hline(12, 13, 45, C("steel", 2))
    cv.set(2, 41, C("steel", 4))
    cv.set(13, 41, C("steel", 2))

    # Water-weight donut bag with 3px visible 3/4 top surface (x=3..12, y=39..44)
    cv.hline(4, 11, 39, C("kuro", 4))
    cv.hline(3, 12, 40, C("kuro", 4))
    cv.hline(4, 8, 40, C("kuro", 5))     # Top-left lit vinyl sheen
    cv.hline(3, 12, 41, C("kuro", 3))
    cv.set(10, 40, C("yellow", 4))       # Yellow water-fill cap plug!
    # Vertical front side of water bag (y=42..44)
    cv.rect(3, 42, 12, 44, C("kuro", 2))
    cv.hline(4, 9, 42, C("kuro", 1))
    cv.vline(12, 41, 44, C("kuro", 0))
    cv.hline(3, 12, 44, C("kuro", 0))

    # Rotating steel bearing spindle on base at x=4..5, y=37..40
    cv.rect(4, 37, 5, 40, C("steel", 4))
    cv.vline(4, 37, 40, C("steel", 5))
    cv.vline(5, 37, 40, C("steel", 2))

    # Flexible Carbon-Fiber Curved Swooper Pole Sleeve
    # Vertical lower mast x=4 (y=34..37), sleeve spine x=3..4 (y=6..34), curved feather arch (y=2..6)
    cv.vline(4, 34, 36, C("kuro", 2))
    cv.vline(3, 7, 34, C("kuro", 3))
    cv.vline(4, 7, 34, C("kuro", 1))
    # Top arched fiberglass whip (y=2..6, curving from x=3 up to x=7..10 and tip x=12, y=5)
    pole_arch = [
        (4, 6), (4, 5), (5, 4), (6, 3), (7, 2), (8, 2), (9, 2), (10, 3), (11, 4), (12, 5)
    ]
    for px, py in pole_arch:
        cv.set(px, py, C("kuro", 2))
        if py > 2:
            cv.set(px, py - 1, C("kuro", 4))
    cv.hline(7, 9, 2, C("kuro", 3))

    # Swooper Feather Flag Fabric Blade (y=3..35)
    # Define right flutter edge x_right(y) for an authentic taut teardrop/feather swooper silhouette!
    for y in range(3, 36):
        if y == 3:
            x0, x1 = 6, 10
        elif y == 4:
            x0, x1 = 5, 11
        elif y in (5, 6):
            x0, x1 = 5, 12
        elif y <= 24:
            # Gentle wind-flutter ripple along right edge (12..13)
            x0 = 5
            x1 = 13 if (y in range(8, 15) or y in range(19, 24)) else 12
        elif y <= 27:
            x0, x1 = 5, 12
        elif y <= 30:
            x0, x1 = 5, 11
        elif y <= 32:
            x0, x1 = 5, 10
        elif y == 33:
            x0, x1 = 5, 8
        elif y == 34:
            x0, x1 = 5, 7
        else:  # y == 35
            x0, x1 = 5, 5

        for x in range(x0, x1 + 1):
            # Diagonal color-block graphic:
            # Top vibrant orange zone: y + (x - 5)*0.35 < 13.5
            # Crisp white center diagonal sash: 13.5 <= diag <= 26.5
            # Bottom vivid crimson-orange tail: diag > 26.5
            diag = y + (x - 5) * 0.35
            # Cloth ripple wave shading across x
            wave = 1 if (x in (6, 7, 8) or (x == 9 and y % 5 < 3)) else (0 if x < 11 else -1)

            if diag < 11.2:
                # Top vibrant orange crown
                idx = min(5, max(2, 4 + wave))
                col = C("orange", idx)
                if x == x1:
                    col = C("orange", 2)
            elif diag < 12.2:
                # Crisp crimson accent pinstripe
                col = C("red", 3 if wave >= 0 else 2)
            elif diag <= 26.8:
                # Crisp white middle banner sash
                idx = min(6, max(4, 5 + wave))
                col = C("white", idx)
                if x == x1:
                    col = C("coolwhite", 3)
            elif diag <= 27.9:
                # Lower crimson accent pinstripe
                col = C("red", 3 if wave >= 0 else 2)
            else:
                # Lower vivid orange tail
                idx = min(5, max(2, 3 + wave))
                col = C("orange", idx)
                if x == x1:
                    col = C("orange", 1)
            cv.set(x, y, col)

    # Bungee tension tie cord from bottom flag grommet (x=5, y=35) to mast hook (x=4, y=36)
    cv.set(5, 35, C("steel", 5))
    cv.set(4, 36, C("kuro", 1))

    # Upper Orange Zone Emblem: crisp glowing white starburst/spark icon (x=7..10, y=5..8)
    cv.hline(7, 10, 6, C("white", 6))
    cv.hline(8, 9, 5, C("yellow", 5))
    cv.hline(8, 9, 7, C("white", 6))
    cv.set(8, 8, C("yellow", 5))

    # White Center Sash Vertical Korean Promo Typography: "할" (y=12..19) / "인" (y=21..25)
    flag_text_map = {
        "R": C("red", 2),
        "N": C("navy", 1),
    }
    # 할 (x=6..11, y=12..19): ㅎ (6..8, 12..14) + ㅏ (10..11, 12..14) + 5-row ㄹ (7..10, 15..19)
    cv.bitmap(
        6,
        12,
        [
            ".R..R.",
            "RRR.RR",
            ".R..R.",
            ".RRRR.",
            "....R.",
            ".RRRR.",
            ".R....",
            ".RRRR.",
        ],
        flag_text_map,
    )

    # 인 (x=6..11, y=21..25): ㅇ (6..8, 21..23) + ㅣ (10, 21..23) + ㄴ (7..10, 24..25)
    cv.bitmap(
        6,
        21,
        [
            "NNN.N.",
            "N.N.N.",
            "NNN.N.",
            ".N....",
            ".NNNN.",
        ],
        flag_text_map,
    )

    return cv.im


GENERATORS = [
    ("mo2k-c13-sign-air-dancer", (16, 48), "C", "상가 입구 에어간판", gen_sign_air_dancer),
    ("mo2k-c13-sign-neon-open", (32, 32), "B", "벽면 네온사인(OPEN)", gen_sign_neon_open),
    ("mo2k-c13-sign-vertical-jp", (16, 48), "B", "돌출 세로 조명간판", gen_sign_vertical_jp),
    ("mo2k-c13-sign-aframe-cafe", (16, 32), "C", "원목 칠판 A형 입간판", gen_sign_aframe_cafe),
    ("mo2k-c13-sign-led-totem", (32, 64), "B", "디지털 사이니지 탑", gen_sign_led_totem),
    ("mo2k-c13-sign-barber-pole", (16, 32), "C", "바버숍 회전 사인볼", gen_sign_barber_pole),
    ("mo2k-c13-sign-retro-round", (32, 32), "C", "골목 원형 돌출 간판", gen_sign_retro_round),
    ("mo2k-c13-sign-billboard-m", (64, 32), "B", "가로형 LED 전광판", gen_sign_billboard_m),
    ("mo2k-c13-sign-alley-arch", (64, 48), "C", "먹자골목 입구 아치", gen_sign_alley_arch),
    ("mo2k-c13-sign-flag-feather", (16, 48), "C", "페더 깃발 배너", gen_sign_flag_feather),
]


def build_preview_4x(
    rendered: list[tuple[str, tuple[int, int], str, str, Image.Image]],
) -> None:
    """Render a 5x2 4x nearest-neighbor QA contact sheet with 16px tile grid & 1x thumbnails."""
    scale = 4
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 330
    pad = 20
    header_h = 48

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c13_b06 (Storefront Signs, Neon, DOOH Totem, LED Matrix & Alley Arch) [4x QA | fable-city locked]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, (ew, eh), fcls, _label_ko, im) in enumerate(rendered):
        c = idx % cols
        r = idx // cols
        cx0 = pad + c * cell_w
        cy0 = header_h + pad + r * cell_h

        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(50, 48, 64, 255),
            outline=(88, 86, 106, 255),
            width=1,
        )

        sw, sh = ew * scale, eh * scale
        sx0 = cx0 + (cell_w - sw) // 2
        sy0 = cy0 + 36 + (264 - sh) // 2

        for ty in range(0, sh, 16):
            for tx in range(0, sw, 16):
                chk = ((tx // 16) + (ty // 16)) % 2 == 0
                bg = (72, 70, 86, 255) if chk else (62, 60, 76, 255)
                draw.rectangle(
                    [sx0 + tx, sy0 + ty, min(sx0 + sw - 1, sx0 + tx + 15), min(sy0 + sh - 1, sy0 + ty + 15)],
                    fill=bg,
                )
        for gx in range(0, sw + 1, 16 * scale):
            draw.line([sx0 + gx, sy0, sx0 + gx, sy0 + sh], fill=(104, 102, 120, 255), width=1)
        for gy in range(0, sh + 1, 16 * scale):
            draw.line([sx0, sy0 + gy, sx0 + sw, sy0 + gy], fill=(104, 102, 120, 255), width=1)

        up = im.resize((sw, sh), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx0, sy0))

        # 1x thumbnail in top-right of card
        sheet.alpha_composite(im, (cx0 + cell_w - ew - 14, cy0 + 12))

        short_id = sid.replace("mo2k-c13-", "")
        draw.text((cx0 + 12, cy0 + 10), f"{idx + 1}. {short_id}", fill=(250, 243, 220, 255), font=font)
        draw.text(
            (cx0 + 12, cy0 + 24),
            f"{ew // 16}x{eh // 16} ({ew}x{eh}px) Class {fcls}",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    expected = {
        it["id"]: (it["w"] * 16, it["h"] * 16, it["formClass"])
        for it in cat["batches"]["c13_b06"]["items"]
    }

    allowed_rgb = {(col[0], col[1], col[2]) for cols in PAL.values() for col in cols}

    rendered: list[tuple[str, tuple[int, int], str, str, Image.Image]] = []
    for sid, dims, fcls, label_ko, fn in GENERATORS:
        exp_w, exp_h, exp_cls = expected[sid]
        assert (exp_w, exp_h) == dims, f"Dimension mismatch for {sid}: {dims} vs {(exp_w, exp_h)}"
        assert exp_cls == fcls, f"FormClass mismatch for {sid}: {fcls} vs {exp_cls}"
        im = fn()
        assert im.size == dims, f"Image size mismatch for {sid}: {im.size} vs {dims}"

        px = im.load()
        opaque = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                assert a in (0, 255), f"Alpha violation at {sid} ({x},{y}): a={a}"
                if a == 255:
                    opaque += 1
                    assert (r, g, b) != (0, 0, 0), f"Pure black at {sid} ({x},{y})"
                    assert (r, g, b) in allowed_rgb, f"Palette violation at {sid} ({x},{y}): {(r, g, b)}"

        out_path = PIECES_DIR / f"{sid}.png"
        im.save(out_path)
        rendered.append((sid, dims, fcls, label_ko, im))
        print(f"[c13_b06] wrote {out_path.name} ({dims[0]}x{dims[1]}, Class {fcls}, opaque={opaque}px)")

    build_preview_4x(rendered)
    print(f"[c13_b06] wrote 4x QA contact sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
