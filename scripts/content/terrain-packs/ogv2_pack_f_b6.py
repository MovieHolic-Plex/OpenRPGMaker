#!/usr/bin/env python3
"""1-Pass object-gen-v2 Carbon Medium remake for Pack F Batch 6:
6 Wet-Neon Cyber Night Streetscape Props locked 100% to fable-city.json.

Targets:
  1. neon-sign-cyan     (16x48, 1x3)
  2. neon-sign-magenta  (16x48, 1x3)
  3. neon-sign-amber    (16x48, 1x3)
  4. steam-vent         (16x16, 1x1)
  5. neon-vending       (32x32, 2x2)
  6. neon-lantern-stand (32x32, 2x2)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
OUT_ROOT = (
    REPO_ROOT
    / "tiledata"
    / "modern-city"
    / "global2000"
    / "terrain_packs"
    / "pack_f_props"
)
QA_SHEET_PATH = OUT_ROOT / "_qa_b6_4x.png"


def _load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class PixelCanvas:
    """Strict binary-alpha, locked-palette pixel canvas."""

    def __init__(
        self, width: int, height: int, ramps: dict[str, list[tuple[int, int, int, int]]]
    ) -> None:
        self.w = width
        self.h = height
        self.ramps = ramps
        self.im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px_access = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.ramps[ramp]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {ramp}[{idx}] out of range (0..{len(arr)-1})")
        return arr[idx]

    def set(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = self.c(ramp, idx)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = (0, 0, 0, 0)

    def hspan(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, ramp, idx)

    def vspan(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, ramp, idx)

    def paint_rows(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        legend: dict[str, tuple[str, int] | None],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                spec = legend[ch]
                if spec is None:
                    self.clear(x0 + dx, y0 + dy)
                else:
                    self.set(x0 + dx, y0 + dy, spec[0], spec[1])


# ---------------------------------------------------------------------------
# 1. neon-sign-cyan (16x48, 1x3)
# Sleek dark-steel vertical cyber sign pylon — 3/4 beveled housing with top
# rain hood, glowing cyan (teal/glass) neon tube frame & pixel glyphs,
# side brackets, vertical steel power conduit & bolted sidewalk plinth.
# ---------------------------------------------------------------------------
def build_neon_sign_cyan(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(16, 48, ramps)

    # Top telemetry nub & LED beacon (y=0..1)
    cv.set(5, 0, "orange", 4)
    cv.set(6, 0, "yellow", 5)
    cv.set(5, 1, "steel", 4)
    cv.set(6, 1, "steel", 2)
    cv.set(10, 1, "steel", 3)

    # 3/4 Top Rain Hood & Beveled Cap (y=2..5, x=3..13)
    # Visible 3/4 top roof plane (y=2..3) with chamfered corners
    cv.paint_rows(
        2,
        2,
        [
            ".kSSSSssbk..",
            "kCWSSSSssbK.",
            "ktttTTTTg2bK",
            ".k12344321bK",
        ],
        {
            "k": ("kuro", 0),
            "K": ("steel", 0),
            "C": ("coolwhite", 4),
            "W": ("steel", 6),
            "S": ("steel", 5),
            "s": ("steel", 4),
            "b": ("steel", 2),
            "t": ("teal", 3),
            "T": ("glass", 5),
            "g": ("teal", 2),
            "1": ("kuro", 1),
            "2": ("teal", 1),
            "3": ("teal", 2),
            "4": ("teal", 3),
        },
    )

    # Main 3/4 sign cabinet body (y=6..36):
    # x=3: left dark steel bezel; x=4..10: recessed dark glass & cyan neon;
    # x=11: right front bezel; x=12..13: 3/4 right side cheek; x=14: steel conduit pipe
    for y in range(6, 36):
        # Left bezel shaded top-to-bottom + neon spill
        cv.set(3, y, "steel", 3 if y < 14 else (2 if y < 28 else 1))
        # Right front bezel
        cv.set(11, y, "kuro", 2 if (y % 5 != 0) else 3)
        # 3/4 side cheek depth (x=12..13)
        cv.set(12, y, "steel", 2 if y < 18 else 1)
        cv.set(13, y, "kuro", 1 if y < 24 else 0)
        # Conduit pipe along right side (x=14, y=7..38)
        if y >= 7:
            cv.set(14, y, "ibushi", 4 if (y % 4 == 1) else 2)

        # Interior dark cyber glass field (x=4..10) with diagonal reflection bands
        for x in range(4, 11):
            diag = (x + y) % 11
            if diag in (0, 1):
                cv.set(x, y, "glass", 2)
            elif diag == 2:
                cv.set(x, y, "tile", 2)
            elif (x + y) % 7 == 0:
                cv.set(x, y, "teal", 0)
            else:
                cv.set(x, y, "glass", 0 if y > 22 else 1)

    # Left stabilizer mounting brackets & side conduit clamps (breaks straight edges)
    for by in (9, 18, 27, 34):
        cv.set(2, by, "steel", 4)
        cv.set(2, by + 1, "steel", 1)
        cv.set(1, by, "kuro", 2)
        cv.set(13, by, "steel", 4)
        cv.set(14, by, "steel", 5)
        cv.set(15, by, "kuro", 1)

    # Glowing Cyan Neon Tube Frame (x=4..10, y=6..35) with notched cyber corners
    # Outer halo on bezel
    for y in range(7, 35):
        cv.set(3, y, "teal", 1 if y % 3 else 2)
        cv.set(11, y, "glass", 2 if y % 4 == 0 else 1)
        # Vertical neon tubes at x=4 and x=10
        cv.set(4, y, "teal", 5 if y % 6 != 0 else 4)
        cv.set(10, y, "glass", 5 if y % 5 != 0 else 4)
    # Hot tube corners & horizontal end-bars
    cv.hspan(5, 9, 6, "teal", 4)
    cv.hspan(5, 9, 7, "glass", 6)
    cv.set(5, 7, "white", 6)
    cv.set(9, 7, "coolwhite", 5)
    cv.hspan(5, 9, 34, "teal", 5)
    cv.hspan(5, 9, 35, "teal", 2)
    cv.set(5, 34, "glass", 6)
    cv.set(9, 34, "glass", 6)
    # Tube electrode standoffs
    for sy in (14, 23, 31):
        cv.set(4, sy, "steel", 2)
        cv.set(10, sy, "steel", 2)

    # Diagonal bright specular glass reflections across dark interior
    for k in range(5):
        cv.set(5 + k, 12 - (k // 2), "glass", 3)
        cv.set(5 + k, 22 - (k // 2), "tile", 3)

    # 3 Crisp Luminous Cyber Katakana / Kanji Glyphs + Micro Accent Badges (x=5..9)
    # Glyph 1 (y=9..13): Cyber 'サ' / circuit mark
    cv.paint_rows(
        5,
        9,
        [
            "hTWTg",
            "tCWCT",
            ".hTg.",
            ".tWT.",
            "hTCgh",
        ],
        {
            "W": ("white", 6),
            "C": ("coolwhite", 5),
            "T": ("glass", 6),
            "t": ("teal", 5),
            "g": ("teal", 3),
            "h": ("teal", 2),
        },
    )
    # Micro pink/amber cyber sub-pixel divider (y=15)
    cv.set(6, 15, "pink", 4)
    cv.set(7, 15, "pink", 5)
    cv.set(8, 15, "teal", 3)

    # Glyph 2 (y=17..22): Cyber 'ネ' / angular glyph
    cv.paint_rows(
        5,
        17,
        [
            ".gWT.",
            "tCWCh",
            ".tWTg",
            "gTghT",
            ".gWT.",
            ".hCg.",
        ],
        {
            "W": ("white", 6),
            "C": ("glass", 6),
            "T": ("teal", 5),
            "t": ("teal", 4),
            "g": ("teal", 2),
            "h": ("glass", 2),
        },
    )

    # Glyph 3 (y=24..29): Stylized 'ン' + directional cyber chevron (y=31..32)
    cv.paint_rows(
        5,
        24,
        [
            "TWgh.",
            "gth.T",
            ".h.tW",
            ".gtCT",
            "tCWTg",
        ],
        {
            "W": ("white", 6),
            "C": ("coolwhite", 5),
            "T": ("teal", 5),
            "t": ("teal", 4),
            "g": ("teal", 2),
            "h": ("glass", 3),
        },
    )
    # Warm amber sub-indicator bar at bottom of fascia (y=31..32)
    cv.set(6, 31, "yellow", 5)
    cv.set(7, 31, "orange", 4)
    cv.set(8, 31, "yellow", 4)
    cv.set(6, 32, "orange", 2)
    cv.set(7, 32, "teal", 4)
    cv.set(8, 32, "teal", 5)

    # Lower cabinet lip, neck collar & transformer box (y=36..40)
    cv.paint_rows(
        3,
        36,
        [
            "kSSSSSSSSbkK",
            ".k1sSSsb1kK.",
            "..ksSYysbkJ.",
            "..k1sSSb1kJ.",
            "..ks1bb1sk..",
        ],
        {
            "k": ("kuro", 0),
            "K": ("kuro", 1),
            "1": ("steel", 1),
            "b": ("steel", 2),
            "s": ("steel", 3),
            "S": ("steel", 4),
            "Y": ("yellow", 4),
            "y": ("orange", 3),
            "J": ("ibushi", 3),
        },
    )

    # 3/4 Bolted Concrete & Steel Sidewalk Plinth + Wet Cyan Cast Shadow (y=41..47)
    cv.paint_rows(
        2,
        41,
        [
            ".kgtCCCCCspK..",
            "kBWpPPPPPpWBK.",
            "kcp2333332pckd",
            "k1bBBBBBBBb1dd",
            ".kkkkkkkkkkkdd",
            "..ddddwqdddddd",
            "....dddwqdddd.",
        ],
        {
            "k": ("kuro", 0),
            "K": ("pavement", 0),
            "g": ("teal", 3),
            "t": ("glass", 4),
            "C": ("concrete", 4),
            "s": ("concrete", 3),
            "p": ("pavement", 3),
            "P": ("pavement", 4),
            "W": ("steel", 6),  # bright anchor bolts
            "B": ("steel", 2),
            "c": ("pavement", 2),
            "2": ("concrete", 2),
            "3": ("teal", 2),   # cyan spill on plinth front
            "1": ("pavement", 1),
            "b": ("kuro", 2),
            "d": ("asphalt", 0),
            "w": ("teal", 1),   # wet neon street reflection
            "q": ("glass", 2),
        },
    )
    return cv.im


# ---------------------------------------------------------------------------
# 2. neon-sign-magenta (16x48, 1x3)
# Cyberpunk vertical rose/crimson (pink/red) neon street sign — structural
# left steel mast, cantilevered mounting arms, projecting 3/4 sign blade with
# vibrant double-tube glowing magenta/red border & kanji/katakana glyph bars.
# ---------------------------------------------------------------------------
def build_neon_sign_magenta(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(16, 48, ramps)

    # Structural Left Mast Top Finial (x=1..4, y=1..4) & Cantilever Blade 3/4 Cap (x=5..14, y=3..6)
    cv.paint_rows(
        1,
        1,
        [
            ".sSk...........",
            "kWSbk...ksssk..",
            "ksSbk..kCWWssK.",
            "ksSbkkCWSSSSsbK",
            "ksSSWWWWpppp2bK",
            "ksSb1rRRRRRR2bK",
        ],
        {
            "k": ("kuro", 0),
            "K": ("steel", 0),
            "W": ("steel", 6),
            "C": ("coolwhite", 4),
            "S": ("steel", 4),
            "s": ("steel", 3),
            "b": ("steel", 2),
            "1": ("kuro", 2),
            "2": ("maple", 2),
            "p": ("pink", 3),
            "r": ("red", 3),
            "R": ("red", 4),
        },
    )

    # Vertical Structural Mast on Left (x=1..3, y=7..41) + Cantilever Mounting Arms
    for y in range(7, 41):
        cv.set(1, y, "kuro", 1 if y % 4 else 2)
        cv.set(2, y, "steel", 4 if y < 22 else 3)
        cv.set(3, y, "kuro", 2 if (y in (8, 9, 20, 21, 33, 34)) else 0)
        # Magenta edge reflection on steel mast
        if 8 <= y <= 34 and y % 3 == 0:
            cv.set(2, y, "pink", 2)

    # Horizontal truss mounting arms at y=8..9, y=21, y=33..34
    for ay in (8, 21, 33):
        cv.set(3, ay, "steel", 4)
        cv.set(4, ay, "steel", 5)
        if ay != 21:
            cv.set(3, ay + 1, "steel", 2)
            cv.set(4, ay + 1, "kuro", 2)

    # Projecting 3/4 Neon Blade Body (x=5..14, y=7..35)
    # x=5..12: sign face; x=13: 3/4 side cheek; x=14: dark back edge with cooling fins
    for y in range(7, 36):
        # Notched cyber cutout at mid-right (y=19..20)
        if y in (19, 20):
            cv.set(12, y, "red", 3)
            cv.set(13, y, "kuro", 1)
            continue
        cv.set(13, y, "ibushi", 2 if y < 20 else 1)
        cv.set(14, y, "kuro", 0 if y % 2 else 1)

        # Interior dark ruby-indigo enamel & diagonal reflection (x=6..11)
        for x in range(6, 12):
            d = (x - y) % 9
            if d == 0:
                cv.set(x, y, "pink", 1)
            elif d == 1:
                cv.set(x, y, "maple", 1)
            elif (x + y) % 5 == 0:
                cv.set(x, y, "ink", 1)
            else:
                cv.set(x, y, "ink", 0 if y > 20 else 1)

    # Vibrant Double-Tube Magenta / Crimson Neon Border (x=5..12, y=7..35)
    for y in range(7, 35):
        # Outer crimson-magenta tube (x=5, x=12) + crisp dark ruby glass margin at x=6, x=11
        cv.set(5, y, "pink" if y % 3 else "red", 4)
        if y not in (19, 20):
            cv.set(12, y, "red" if y % 3 else "pink", 4 if y % 3 else 3)
        if 8 <= y <= 33 and y not in (19, 20):
            cv.set(6, y, "maple", 1 if y % 4 else 2)
            cv.set(11, y, "ink", 0 if y % 3 else 1)

    # Top & bottom double-tube curves
    cv.hspan(6, 11, 7, "pink", 5)
    cv.set(6, 7, "white", 6)
    cv.set(11, 7, "pink", 4)
    cv.hspan(6, 11, 34, "pink", 4)
    cv.hspan(5, 12, 35, "red", 3)
    cv.set(6, 34, "pink", 5)
    cv.set(11, 34, "white", 6)

    # Stylized Luminous Kanji / Katakana Glyph Bars inside (x=7..10)
    # Glyph 1 (y=9..14): Crisp cyber '夜' / katakana mark with dark glass negative space
    cv.paint_rows(
        7,
        9,
        [
            ".PW.",
            "pWWp",
            ".rP.",
            "pP.p",
            ".rWp",
            "pr.h",
        ],
        {
            "W": ("white", 6),
            "P": ("pink", 5),
            "p": ("pink", 4),
            "r": ("red", 4),
            "h": ("maple", 3),
        },
    )

    # Electric cyan contrast divider bar (y=16) for rich cyber night pop
    cv.set(7, 16, "glass", 6)
    cv.set(8, 16, "teal", 5)
    cv.set(9, 16, "glass", 5)
    cv.set(10, 16, "blue", 4)

    # Glyph 2 (y=18..23): Crisp angular katakana 'カ'
    cv.paint_rows(
        7,
        18,
        [
            ".Pr.",
            "pWWP",
            ".P.p",
            ".p.P",
            "pr.W",
            "h..p",
        ],
        {
            "W": ("white", 6),
            "P": ("pink", 5),
            "p": ("pink", 4),
            "r": ("red", 4),
            "h": ("maple", 3),
        },
    )

    # Glyph 3 (y=25..30): Crisp katakana 'ネ' / neon bar
    cv.paint_rows(
        7,
        25,
        [
            ".Wp.",
            "pWPr",
            ".PW.",
            "pP.p",
            ".W.h",
            ".Pr.",
        ],
        {
            "W": ("white", 6),
            "P": ("pink", 5),
            "p": ("pink", 4),
            "r": ("red", 4),
            "h": ("pink", 2),
        },
    )
    # Contrasting warm gold & cyan micro status dots at y=32
    cv.set(7, 32, "yellow", 5)
    cv.set(8, 32, "orange", 4)
    cv.set(10, 32, "glass", 5)

    # Under-blade drip lip, transformer pod & coiled power conduit (y=36..40)
    cv.paint_rows(
        1,
        36,
        [
            "ksSbkmmRRRRmk.",
            "ksSbkk1sSSb1k.",
            "ksSSsbsSYYbk..",
            "ksSb1ks1bbk...",
            "ksSbbk..kk....",
        ],
        {
            "k": ("kuro", 0),
            "s": ("steel", 3),
            "S": ("steel", 4),
            "b": ("steel", 2),
            "1": ("kuro", 2),
            "m": ("maple", 1),
            "R": ("maple", 2),
            "Y": ("pink", 4),
        },
    )

    # Heavy 3/4 Bolted Sidewalk Plinth under Mast + Wet Magenta Cast Shadow (y=41..47)
    cv.paint_rows(
        0,
        41,
        [
            ".ksCCCCCCpk.....",
            "kBWpPPPPpWBk....",
            "kcp2mMMm2pckdd..",
            "k1bBBBBBBb1kdddd",
            ".kkkkkkkkkkdrpdd",
            "..ddddddddddrpd.",
            "....dddddddddd..",
        ],
        {
            "k": ("kuro", 0),
            "s": ("stone", 4),
            "C": ("concrete", 4),
            "p": ("pavement", 3),
            "P": ("pavement", 4),
            "W": ("steel", 6),
            "B": ("steel", 2),
            "c": ("pavement", 2),
            "2": ("stone", 3),
            "m": ("pink", 2),   # rosy neon spill on concrete plinth
            "M": ("pink", 3),
            "1": ("pavement", 1),
            "b": ("kuro", 2),
            "d": ("ink", 0),
            "r": ("maple", 1),  # wet crimson puddle reflection
        },
    )
    return cv.im


# ---------------------------------------------------------------------------
# 3. neon-sign-amber (16x48, 1x3)
# Warm late-night izakaya/alley amber (yellow/orange) backlit vertical street
# sign — pitched 3/4 rain rooflet, slatted metal side louvers leaking warm
# light, glowing amber signboard fascia with dark stylized character strokes
# & red hanko seal, timber-and-iron stand & weighted stone plinth.
# ---------------------------------------------------------------------------
def build_neon_sign_amber(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(16, 48, ramps)

    # Top Pitched 3/4 Rain Rooflet / Copper-Trimmed Izakaya Hood (y=1..6, x=1..14)
    cv.paint_rows(
        1,
        1,
        [
            "...ksssssk....",
            "..kISSiSSibk..",
            ".kCWISiSSiIbk.",
            "kCSiISiSSiIibK",
            "krrrrRRRRRrrbk",
            ".koooOOOOOobkK",
        ],
        {
            "k": ("kuro", 0),
            "K": ("wood", 0),
            "s": ("ibushi", 4),
            "S": ("ibushi", 5),
            "I": ("ibushi", 3),
            "i": ("kuro", 2),     # ribbed roof seams
            "C": ("ibushi", 6),
            "W": ("coolwhite", 4),
            "b": ("kuro", 1),
            "r": ("rooftile", 4), # warm copper rain lip
            "R": ("orange", 4),
            "o": ("orange", 2),   # warm amber under-eave glow
            "O": ("yellow", 4),
        },
    )

    # Sign Cabinet with Dark Wood/Iron Frame (x=2, x=11) + Slatted Side Louvers (x=12..13)
    # + Glowing Backlit Amber Acrylic Fascia (x=3..10, y=7..33)
    for y in range(7, 34):
        # Left dark cedar/iron frame post
        cv.set(2, y, "wood", 2 if y < 20 else 1)
        # Right front mullion
        cv.set(11, y, "darkwood", 2 if y % 4 else 3)
        # 3/4 Right Side Cheek with Slatted Metal Louvers (x=12..13) & edge (x=14)
        if y % 2 == 0:
            # Louver fin top (cool metal catching skylight)
            cv.set(12, y, "steel", 3 if y < 20 else 2)
            cv.set(13, y, "ibushi", 2)
        else:
            # Louver slot leaking warm amber backlight!
            cv.set(12, y, "orange", 3 if y < 24 else 2)
            cv.set(13, y, "yellow", 1)
        cv.set(14, y, "kuro", 0)

        # Warm Backlit Acrylic Signboard Gradient (x=3..10)
        for x in range(3, 11):
            # Distance from center-top warm bulb core (x=6.5, y=15)
            edge = x in (3, 10) or y in (7, 33)
            if edge:
                # Warm burnt-amber acrylic bevel around frame
                cv.set(x, y, "orange", 3 if (x == 3 or y == 7) else 2)
            elif (x + y) == 13 or (x + y) == 14:
                # Subtle top-left diagonal acrylic sheen
                cv.set(x, y, "cream", 6)
            elif y % 6 == 0:
                # Subtle horizontal diffuser rib inside acrylic box
                cv.set(x, y, "yellow", 3)
            elif 5 <= x <= 8 and 9 <= y <= 25:
                cv.set(x, y, "yellow", 5 if (x + y) % 3 != 0 else 4)
            elif 4 <= x <= 9 and 8 <= y <= 30:
                cv.set(x, y, "yellow", 4 if y < 22 else 3)
            else:
                cv.set(x, y, "orange", 4 if x < 8 else 5)

    # Top & bottom inner brass trim bars on fascia
    cv.hspan(4, 9, 7, "orange", 5)
    cv.set(4, 7, "cream", 6)
    cv.hspan(4, 9, 33, "orange", 2)

    # Crisp Dark Stylized Calligraphy Strokes + Vermilion Hanko Stamp (x=4..9)
    # Character 1 (y=9..14): Stylized '酒' / izakaya brush glyph
    cv.paint_rows(
        4,
        9,
        [
            "d.DDD.",
            ".h.d.h",
            "d.wDDw",
            ".hDdD.",
            "d.DDD.",
            ".h...h",
        ],
        {
            "D": ("darkwood", 0),
            "d": ("wood", 1),
            "w": ("orange", 3),   # warm anti-aliased backlight bleed
            "h": ("yellow", 5),
        },
    )

    # Character 2 (y=16..21): Stylized '夜' / '灯' brush strokes
    cv.paint_rows(
        4,
        16,
        [
            "..DD..",
            "dDDDDd",
            ".wD.Dw",
            ".D.dD.",
            "dD..Dd",
            "w..ddw",
        ],
        {
            "D": ("darkwood", 0),
            "d": ("darkwood", 2),
            "w": ("orange", 3),
        },
    )

    # Character 3 (y=23..28): Stylized '処' / alley noodle mark
    cv.paint_rows(
        4,
        23,
        [
            "dDD.d.",
            ".D.D.d",
            ".DD.D.",
            "dD.D.w",
            "D..dDD",
        ],
        {
            "D": ("darkwood", 0),
            "d": ("wood", 1),
            "w": ("orange", 3),
        },
    )

    # Vermilion Hanko Artist Seal Stamp at bottom-right of signboard (x=7..9, y=29..31)
    cv.paint_rows(
        7,
        29,
        [
            "rRr",
            "RWR",
            "rRr",
        ],
        {
            "r": ("red", 3),
            "R": ("red", 2),
            "W": ("orange", 5),
        },
    )
    # Tiny cyber LED queue tag on bottom-left corner of frame (x=4..5, y=30..31)
    cv.set(4, 30, "teal", 4)
    cv.set(5, 30, "glass", 6)
    cv.set(4, 31, "teal", 2)

    # Bottom Wooden Sill, Iron Cross-Struts & Weighted Stone/Bolted Base (y=34..47)
    cv.paint_rows(
        2,
        34,
        [
            "kCCCCCCCCCCbk",
            ".kwWWooWWwbk.",
            "..kwWbbWwk...",
            "..kwWsSwbk...",
            "..kwWssWwk...",
            ".kbsSbbSsbk..",
            ".kWCCCCCCWbk.",
        ],
        {
            "k": ("kuro", 0),
            "C": ("cedar", 4),
            "w": ("wood", 2),
            "W": ("wood", 4),
            "o": ("orange", 3),
            "b": ("darkwood", 1),
            "s": ("steel", 3),
            "S": ("steel", 4),
        },
    )

    # Weighted Traditional Stone & Bolted Iron Curb Base + Warm Wet Cast Shadow (y=41..47)
    cv.paint_rows(
        1,
        41,
        [
            ".ksoSSSSSSosk..",
            "kBWtTTTTTTtWBk.",
            "ks21oOOOOo12skd",
            "k1bBBBBBBBBb1dd",
            ".kkkkkkkkkkkkdd",
            "..dddddyodddddd",
            "....ddddyodddd.",
        ],
        {
            "k": ("kuro", 0),
            "s": ("stone", 3),
            "S": ("stone", 5),
            "o": ("orange", 3),   # warm amber glow on top of stone base
            "B": ("steel", 2),
            "W": ("steel", 5),    # corner bolts
            "t": ("stone", 4),
            "T": ("stone", 4),
            "2": ("stone", 2),
            "1": ("stone", 1),
            "O": ("yellow", 2),
            "b": ("kuro", 1),
            "d": ("asphalt", 0),
            "y": ("yellow", 1),   # warm wet golden reflection
        },
    )
    return cv.im


# ---------------------------------------------------------------------------
# 4. steam-vent (16x16, 1x1)
# Sunken cast-iron subway sidewalk ventilation grate — beveled granite/steel
# curb frame, crisp dark recessed grate bars with subterranean service glow,
# & curling pale wispy steam puffs rising softly above the grate.
# ---------------------------------------------------------------------------
def build_steam_vent(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(16, 16, ramps)

    # 1) Sunken Beveled Granite & Steel Curb Frame (y=6..15, x=0..15)
    # Drawn first so curling steam wisps overlap naturally in front!
    cv.paint_rows(
        0,
        6,
        [
            ".pCCCCCCCCCCCsp.",
            "pCWkkkkkkkkkkbSp",
            "pCkmB1B1B1B1Bkbp",
            "pskmksktkskokkb1",
            "pskmB2B3B2B2Bksp",
            "pckmksktkokskkb1",
            "pckmB1B2B2B1Bkbp",
            "pWBssssssssssWBd",
            ".p111111111111dd",
            "..dddddddddddddd",
        ],
        {
            "p": ("pavement", 1),
            "C": ("concrete", 4),
            "W": ("steel", 6),     # top-left bright bevel & corner bolts
            "S": ("concrete", 3),
            "s": ("steel", 3),
            "c": ("concrete", 2),
            "b": ("pavement", 2),
            "1": ("pavement", 0),
            "k": ("kuro", 0),      # deep subway shaft void
            "m": ("steel", 1),     # sunken inner west/north curb drop wall
            "B": ("kuro", 2),      # cast-iron vertical grate bars
            "2": ("steel", 2),     # wet iron bar midtones
            "3": ("glass", 4),     # wet specular glint on grate bar
            "t": ("teal", 2),      # faint subterranean cyber tunnel cyan glint
            "o": ("orange", 2),    # faint subterranean warm maintenance glint
            "d": ("asphalt", 0),   # grounded opaque curb shadow
        },
    )
    # Fine specular bevel touches on iron grate & granite curb
    cv.set(2, 6, "concrete", 5)
    cv.set(3, 6, "concrete", 5)
    cv.set(5, 8, "steel", 4)
    cv.set(9, 10, "steel", 5)
    cv.set(11, 12, "glass", 3)

    # 2) Curling Pale Wispy Steam Puffs (y=0..10) — airy detached C-curls, binary alpha 255,
    # shaded from pure misty white/coolwhite tops to soft blue-slate undersides (no dark outline!)
    steam_pixels: list[tuple[int, int, str, int]] = [
        # Upper detached wisps (y=0..2)
        (5, 0, "white", 6),
        (6, 0, "coolwhite", 4),
        (10, 0, "coolwhite", 5),
        (4, 1, "white", 5),
        (5, 1, "coolwhite", 3),
        (9, 1, "white", 6),
        (10, 1, "coolwhite", 3),
        (11, 1, "tile", 5),
        (4, 2, "coolwhite", 4),
        (5, 2, "coolwhite", 2),
        (8, 2, "white", 5),
        (9, 2, "coolwhite", 4),
        # Mid curling puffs (y=3..6) — left plume & right plume
        (5, 3, "white", 6),
        (6, 3, "coolwhite", 4),
        (8, 3, "coolwhite", 2),
        (9, 3, "tile", 4),
        (12, 3, "coolwhite", 5),
        (4, 4, "white", 6),
        (5, 4, "coolwhite", 5),
        (6, 4, "coolwhite", 2),
        (10, 4, "white", 6),
        (11, 4, "coolwhite", 4),
        (12, 4, "tile", 5),
        (3, 5, "coolwhite", 4),
        (4, 5, "coolwhite", 3),
        (7, 5, "white", 5),
        (8, 5, "coolwhite", 4),
        (10, 5, "coolwhite", 3),
        (11, 5, "coolwhite", 1),
        (4, 6, "tile", 5),
        (6, 6, "white", 6),
        (7, 6, "coolwhite", 4),
        (8, 6, "coolwhite", 2),
        (10, 6, "tile", 4),
        # Lower rising vapor emerging directly from grate slots (y=7..10)
        (5, 7, "coolwhite", 4),
        (6, 7, "coolwhite", 3),
        (7, 7, "tile", 4),
        (9, 7, "coolwhite", 5),
        (10, 7, "coolwhite", 2),
        (5, 8, "coolwhite", 2),
        (6, 8, "tile", 4),
        (9, 8, "coolwhite", 3),
        (10, 8, "tile", 3),
        (6, 9, "glass", 5),
        (8, 9, "coolwhite", 2),
        (7, 10, "tile", 4),
    ]
    for sx, sy, sr, si in steam_pixels:
        cv.set(sx, sy, sr, si)

    return cv.im


# ---------------------------------------------------------------------------
# 5. neon-vending (32x32, 2x2)
# Glowing night Japanese/Korean cyber beverage vending machine matching
# mc-c-campus-bus-shelter.png & jp-bldg-c-tabako.png craft density —
# 3/4 beveled top depth plane, illuminated glass window with diagonal
# reflection over 3 rows of tiny colorful drink cans & price strips,
# glowing selection buttons, coin slot, dark pickup chute, side neon accent
# strip & wet cast shadow.
# ---------------------------------------------------------------------------
def build_neon_vending(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(32, 32, ramps)

    # 1) Grounded Opaque Cast Shadow with Wet Neon Reflections (y=27..31, x=4..30)
    for y in range(27, 32):
        for x in range(4, 31):
            if y == 27 and x < 26:
                continue
            if y == 31 and (x < 6 or x > 28):
                continue
            if x == 30 and y in (27, 31):
                continue
            cv.set(x, y, "asphalt", 0 if (x + y) % 3 else 1)
    # Wet magenta & cyan reflection flecks in puddle shadow on right & front
    for wx, wy, wr, wi in [
        (27, 28, "pink", 2),
        (28, 28, "pink", 1),
        (27, 29, "maple", 2),
        (26, 30, "pink", 2),
        (10, 30, "teal", 2),
        (11, 30, "glass", 3),
        (14, 30, "teal", 1),
        (20, 30, "pink", 1),
    ]:
        cv.set(wx, wy, wr, wi)

    # 2) 3/4 Top Beveled Roof Slab (y=1..6, x=3..27) — ~20% visible top plane!
    # Outer soft dark steel/navy outline
    cv.hspan(5, 25, 1, "kuro", 1)
    cv.set(4, 2, "kuro", 1)
    cv.set(26, 2, "kuro", 1)
    for y in range(2, 6):
        cv.set(3 if y >= 3 else 4, y, "steel", 3 if y == 3 else 1)
        cv.set(27 if y >= 3 else 26, y, "kuro", 0)
        for x in range(5 if y == 2 else 4, 26 if y == 2 else 27):
            if y == 2:
                cv.set(x, y, "coolwhite", 3 if x < 16 else 2)
            elif y == 3:
                cv.set(x, y, "steel", 5 if x < 18 else 4)
            elif y == 4:
                cv.set(x, y, "steel", 4 if x < 20 else 3)
            else:
                # Front top bevel lip catching skylight + side corner
                cv.set(x, y, "coolwhite", 4 if x < 22 else 2)
    # Recessed rooftop service hatch & telemetry antenna module on 3/4 roof plane
    cv.hspan(7, 15, 3, "steel", 3)
    cv.hspan(7, 15, 4, "ibushi", 3)
    cv.hspan(18, 22, 3, "kuro", 2)
    cv.set(19, 2, "steel", 5)
    cv.set(21, 3, "teal", 4)  # tiny roof telemetry LED

    # 3) Main Front Cabinet (x=3..22, y=6..29) + Chamfered Neon Edge (x=23) + 3/4 Right Side Wall (x=24..27)
    for y in range(6, 30):
        # Left outer contour (material-toned dark steel/navy, ZERO pure black)
        cv.set(3, y, "navy", 0 if y > 18 else 1)
        # Front body clean cool-white / silver-blue cyber enamel frame (x=4..22)
        for x in range(4, 23):
            if x == 4:
                cv.set(x, y, "coolwhite", 4 if y < 20 else 3)
            elif x == 22:
                cv.set(x, y, "coolwhite", 2 if y < 20 else 1)
            else:
                cv.set(x, y, "coolwhite", 3 if y < 22 else 2)

        # Vertical Glowing Neon Accent Strip on 3/4 Front-Right Corner (x=23)
        if 6 <= y <= 28:
            if y < 17:
                cv.set(23, y, "teal", 5 if y % 4 != 0 else 4)
            else:
                cv.set(23, y, "pink", 5 if y % 4 != 0 else 4)
        else:
            cv.set(23, y, "kuro", 1)

        # 3/4 Right Depth Side Panel (x=24..27, receding slightly at bottom y=28..29)
        if y <= 28:
            # Neon halo spill onto x=24!
            cv.set(24, y, "teal" if y < 17 else "pink", 2)
            cv.set(25, y, "tile", 2 if y < 16 else 1)
            cv.set(26, y, "navy", 1 if y < 18 else 0)
            if y <= 27:
                cv.set(27, y, "kuro", 0)

    # Side cooling louver vents & power decal on 3/4 right panel (x=25..26)
    for vy in (10, 12, 21, 23, 25):
        cv.set(25, vy, "kuro", 1)
        cv.set(26, vy, "kuro", 0)
    cv.set(25, 15, "yellow", 4)  # side voltage sticker
    cv.set(25, 16, "orange", 3)

    # 4) Top Illuminated Cyber Header Banner (x=5..21, y=6..8)
    for x in range(5, 22):
        cv.set(x, 6, "navy", 2)
        cv.set(x, 7, "teal" if x < 16 else "pink", 4)
        cv.set(x, 8, "navy", 1)
    # Crisp glowing header pixel logo ("CYBER DRINK" / katakana feel + warm badge)
    for lx in (6, 7, 9, 11, 12, 14):
        cv.set(lx, 7, "white", 6)
    cv.set(8, 7, "glass", 6)
    cv.set(13, 7, "glass", 6)
    # Hot/Cold badge on right of header
    cv.set(17, 7, "yellow", 5)
    cv.set(18, 7, "orange", 4)
    cv.set(19, 7, "pink", 5)
    cv.set(20, 7, "white", 6)

    # 5) Illuminated Glass Display Window (x=5..17, y=9..21)
    # Dark inner frame bezel
    for x in range(5, 18):
        cv.set(x, 9, "steel", 1)
        cv.set(x, 21, "steel", 2)
    for y in range(9, 22):
        cv.set(5, y, "steel", 1)
        cv.set(17, y, "steel", 1)

    # Brightly backlit interior chamber (x=6..16, y=10..20) — deep cool night backdrop behind cans
    for y in range(10, 21):
        for x in range(6, 17):
            cv.set(x, y, "glass", 2 if y in (11, 15, 19) else 3)

    # 3 Shelves of Tiny Colorful Drink Cans (5 cans per shelf, 2px each + 1px gap or rich cluster)
    # Shelf 1 (y=10..11: cans, y=12: cold blue price & LED button strip)
    shelf1_cans = [
        (6, "red", 4, "white", 6),      # Cola red w/ white stripe
        (8, "blue", 4, "coolwhite", 5), # Sport blue
        (10, "green", 4, "yellow", 5),  # Melon soda
        (12, "yellow", 4, "orange", 4), # Lemon spark
        (14, "pink", 4, "white", 6),    # Peach cyber fizz
        (16, "teal", 4, "glass", 6),    # Slim tonic
    ]
    for cx, cr1, ci1, cr2, ci2 in shelf1_cans:
        cv.set(cx, 10, cr1, ci1)
        cv.set(cx, 11, cr2, ci2)
        if cx + 1 <= 16 and cx != 16:
            cv.set(cx + 1, 10, "glass", 1)
            cv.set(cx + 1, 11, "navy", 1)
    # Shelf 1 price rail (y=12)
    for x in range(6, 17):
        cv.set(x, 12, "blue" if x % 2 == 0 else "teal", 3 if x % 2 == 0 else 5)

    # Shelf 2 (y=14..15: cans, y=16: cold cyan price rail)
    shelf2_cans = [
        (6, "teal", 4, "white", 6),
        (8, "orange", 4, "yellow", 5),
        (10, "cream", 5, "wood", 3),    # Milk tea
        (12, "navy", 4, "teal", 5),     # Cyber energy
        (14, "foliage", 5, "white", 5), # Green tea
        (16, "blue", 5, "white", 6),
    ]
    for cx, cr1, ci1, cr2, ci2 in shelf2_cans:
        cv.set(cx, 13, "glass", 5)      # top aluminum rim glint!
        cv.set(cx, 14, cr1, ci1)
        cv.set(cx, 15, cr2, ci2)
        if cx + 1 <= 16 and cx != 16:
            cv.set(cx + 1, 13, "glass", 2)
            cv.set(cx + 1, 14, "glass", 1)
            cv.set(cx + 1, 15, "navy", 1)
    for x in range(6, 17):
        cv.set(x, 16, "blue" if x % 2 else "coolwhite", 2 if x % 2 else 5)

    # Shelf 3 (y=18..19: hot canned coffees, y=20: warm red 'HOT' price rail!)
    shelf3_cans = [
        (6, "yellow", 4, "wood", 2),    # Gold boss coffee
        (8, "cedar", 4, "cream", 5),    # Cafe au lait
        (10, "red", 4, "yellow", 5),    # Hot cocoa / red roast
        (12, "kuro", 3, "yellow", 4),   # Black espresso
        (14, "orange", 4, "white", 6),  # Hot yuzu/ginger
        (16, "cream", 6, "red", 3),     # Hothojicha/shiruko
    ]
    for cx, cr1, ci1, cr2, ci2 in shelf3_cans:
        cv.set(cx, 17, "glass", 4)
        cv.set(cx, 18, cr1, ci1)
        cv.set(cx, 19, cr2, ci2)
        if cx + 1 <= 16 and cx != 16:
            cv.set(cx + 1, 17, "glass", 2)
            cv.set(cx + 1, 18, "navy", 1)
            cv.set(cx + 1, 19, "navy", 0)
    for x in range(6, 17):
        cv.set(x, 20, "red" if x % 2 == 0 else "orange", 3 if x % 2 == 0 else 5)

    # Crisp 1px Diagonal Glass Reflection Streak + secondary glint (preserves every can silhouette!)
    for rx, ry, rr, ri in [
        (15, 10, "white", 6),
        (14, 11, "glass", 6),
        (13, 12, "white", 6),
        (12, 13, "white", 6),
        (11, 14, "glass", 6),
        (10, 15, "coolwhite", 5),
        (9, 16, "white", 6),
        (8, 17, "glass", 6),
        (7, 18, "glass", 6),
        (16, 12, "glass", 6),
        (15, 13, "glass", 5),
        (14, 14, "glass", 5),
    ]:
        cv.set(rx, ry, rr, ri)

    # 6) Right Payment & Selection Control Column (x=18..21, y=9..21)
    for y in range(9, 22):
        for x in range(18, 22):
            cv.set(x, y, "steel", 2 if x == 21 else 3)
    # Digital LED readout (x=19..20, y=10..11)
    cv.set(19, 10, "kuro", 0)
    cv.set(20, 10, "green", 5)
    cv.set(19, 11, "teal", 5)
    cv.set(20, 11, "kuro", 0)
    # Glowing IC Card / NFC cyber tap pad (x=19..20, y=13..14)
    cv.set(19, 13, "pink", 4)
    cv.set(20, 13, "pink", 5)
    cv.set(19, 14, "navy", 2)
    cv.set(20, 14, "glass", 6)
    # Bill slot & coin slot + coin return lever (y=16..20)
    cv.set(19, 16, "kuro", 0)
    cv.set(20, 16, "green", 4)
    cv.set(19, 18, "steel", 6)
    cv.set(20, 18, "orange", 4)
    cv.set(19, 20, "kuro", 1)
    cv.set(20, 20, "steel", 1)

    # 7) Lower Front Panel, Glowing Accent Band & Dark Anti-Theft Pickup Chute (y=22..29)
    # Cyber graphic stripe across waist (y=22)
    for x in range(5, 22):
        cv.set(x, 22, "teal" if x < 15 else "pink", 3 if x % 3 else 4)

    # Recessed Dark Pickup Chute (x=6..16, y=24..27) + Coin Return Cup (x=19..20, y=24..25)
    for x in range(6, 17):
        cv.set(x, 23, "steel", 4)         # top metallic chute hood
        cv.set(x, 24, "kuro", 1)          # flap hinge shadow
        cv.set(x, 25, "navy", 0 if x not in (8, 9) else 2)
        cv.set(x, 26, "kuro", 0)
        cv.set(x, 27, "steel", 4)         # bottom chrome sill catching neon
    # Subtle internal cyan LED glow & glass flap reflection inside pickup chute
    cv.set(7, 25, "teal", 2)
    cv.set(8, 25, "glass", 3)
    cv.set(14, 26, "glass", 2)
    # Coin return pocket
    cv.set(19, 24, "steel", 1)
    cv.set(20, 24, "kuro", 0)
    cv.set(19, 25, "steel", 4)
    cv.set(20, 25, "steel", 3)

    # Bottom steel kickplate, compressor vent & rubber leveling feet (y=28..29)
    for x in range(4, 23):
        cv.set(x, 28, "steel", 2 if x % 2 else 1)
        cv.set(x, 29, "kuro", 0)
    # Bright neon reflection on lower plinth edge & feet gaps
    cv.hspan(7, 19, 29, "navy", 0)
    cv.set(5, 30, "kuro", 0)
    cv.set(6, 30, "steel", 1)
    cv.set(21, 30, "kuro", 0)
    cv.set(22, 30, "steel", 1)

    return cv.im


# ---------------------------------------------------------------------------
# 6. neon-lantern-stand (32x32, 2x2)
# Cozy late-night cyberpunk ramen yatai food cart — sloped ribbed roof awning
# with 3/4 overhang, crimson split noren fabric curtains, 3 glowing round warm
# chochin paper lanterns with top/bottom caps, wooden serving counter with
# steaming ramen bowls & condiments, wooden cart wheels/stools below,
# opaque cast shadow.
# ---------------------------------------------------------------------------
def build_neon_lantern_stand(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(32, 32, ramps)

    # 1) Grounded Opaque Cast Shadow on Wet Night Asphalt (y=27..31, x=2..30)
    for y in range(27, 32):
        for x in range(2, 31):
            if y == 27 and x < 24:
                continue
            if y == 31 and (x < 4 or x > 28):
                continue
            if (x in (2, 30)) and y in (27, 31):
                continue
            cv.set(x, y, "asphalt", 0 if (x + y) % 2 == 0 else 1)
    # Warm lantern amber & cool cyber cyan reflection flecks on wet ground
    for wx, wy, wr, wi in [
        (5, 30, "orange", 1),
        (6, 30, "yellow", 1),
        (13, 30, "orange", 2),
        (14, 30, "yellow", 2),
        (23, 30, "orange", 1),
        (27, 29, "teal", 1),
        (28, 29, "glass", 2),
    ]:
        cv.set(wx, wy, wr, wi)

    # 2) Sloped Ribbed 3/4 Yatai Roof Awning with Overhang + Cyber Neon Ridge Sign (y=1..9, x=1..29)
    # Timber ridge beam (y=2, x=3..26) + slim glowing cyan neon rooftop sign crest (y=1..2, x=9..18)
    cv.hspan(4, 25, 2, "wood", 3)
    cv.hspan(5, 24, 1, "wood", 1)
    # Cyber neon rooftop mini-crest (blends cyberpunk night streetscape with cozy ramen yatai!)
    for nx in range(9, 19):
        cv.set(nx, 1, "teal", 5 if nx % 2 else 4)
        cv.set(nx, 2, "teal", 2)
    cv.set(10, 1, "white", 6)
    cv.set(13, 1, "glass", 6)
    cv.set(16, 1, "white", 6)
    cv.set(8, 1, "kuro", 1)
    cv.set(19, 1, "kuro", 1)

    # Sloped ribbed dark slate/tarpaulin 3/4 roof plane (y=3..8, x=1..28)
    for y in range(3, 9):
        x_left = 3 if y == 3 else (2 if y <= 5 else 1)
        x_right = 26 if y == 3 else (27 if y <= 5 else 28)
        cv.set(x_left, y, "kuro", 1)
        cv.set(x_right, y, "kuro", 0)
        # 3/4 right gable slope depth (x=x_right-2 .. x_right-1)
        for x in range(x_left + 1, x_right):
            if x >= x_right - 2:
                cv.set(x, y, "kawara", 1 if x == x_right - 1 else 2)
                continue
            # Ribbed rafters every 3px with rain-wet specular highlights toward top-left
            rib = (x - 2) % 3
            if rib == 0:
                # Raised rafter rib
                tone = 5 if (y <= 5 and x < 16) else (4 if y <= 7 else 3)
                cv.set(x, y, "kawara", tone)
            elif rib == 1:
                tone = 3 if y <= 5 else 2
                cv.set(x, y, "tile", tone)
            else:
                cv.set(x, y, "kawara", 1 if y >= 6 else 2)
    # Front wooden fascia eave pole (y=9, x=1..28) warmed from below by lanterns
    for x in range(1, 28):
        cv.set(x, 9, "cedar", 4 if x in (3, 4, 13, 14, 22, 23) else 2)
    cv.set(1, 9, "wood", 1)
    cv.set(28, 9, "wood", 0)

    # 3) Stall Structural Timber Posts, 3/4 Right Side Wall & Warm Interior Kitchen (y=10..20)
    for y in range(10, 21):
        # Left timber post (x=3)
        cv.set(3, y, "wood", 3 if y < 16 else 2)
        # Front-right corner post (x=24)
        cv.set(24, y, "wood", 3)
        # 3/4 Right wooden side wall / slatted shutter (x=25..27)
        cv.set(25, y, "wood", 2 if y % 2 == 0 else 1)
        cv.set(26, y, "darkwood", 2 if y % 2 == 0 else 1)
        cv.set(27, y, "darkwood", 0)

        # Warm glowing interior behind counter (x=4..23, y=10..18)
        if y <= 18:
            for x in range(4, 24):
                if y <= 14:
                    cv.set(x, y, "darkwood", 2)
                else:
                    cv.set(x, y, "darkwood", 1 if (x + y) % 4 else 2)

    # Interior details (y=15..18): Simmering Stainless Broth Pot, Steam, Cyber Menu Tablet & Shelves
    # Simmering broth pot (x=6..10, y=16..18)
    for px in range(6, 11):
        cv.set(px, 16, "steel", 5 if px in (7, 8) else 3)
        cv.set(px, 17, "steel", 4 if px < 9 else 2)
        cv.set(px, 18, "ibushi", 2)
    # Rising broth steam inside stall
    cv.set(7, 15, "white", 5)
    cv.set(9, 15, "cream", 5)
    cv.set(8, 14, "white", 6)
    # Cyber Neon Menu / QR Ordering Screen inside right back wall (x=18..21, y=15..17)
    for mx in range(18, 22):
        for my in range(15, 18):
            cv.set(mx, my, "navy", 1)
    cv.set(19, 15, "teal", 5)
    cv.set(20, 15, "glass", 6)
    cv.set(19, 16, "pink", 4)
    cv.set(20, 16, "yellow", 4)
    # Stacked ceramic bowls on warm back shelf (x=13..16, y=16..17)
    cv.set(13, 16, "cream", 5)
    cv.set(14, 16, "red", 3)
    cv.set(13, 17, "cream", 4)
    cv.set(14, 17, "red", 2)
    cv.set(16, 17, "orange", 3)

    # 4) Crimson Split Noren Fabric Curtains (y=10..14, x=5..22 — 4 hanging flaps with slits)
    noren_flaps = [(5, 8), (10, 12), (15, 17), (19, 22)]
    for fx0, fx1 in noren_flaps:
        for y in range(10, 15):
            for x in range(fx0, fx1 + 1):
                if y == 10:
                    cv.set(x, y, "maple", 2)
                elif y == 14:
                    # Bottom hem catching warm counter/lantern glow
                    cv.set(x, y, "red", 4 if x in (fx0, fx1) else 3)
                else:
                    cv.set(x, y, "red" if (x + y) % 2 == 0 else "maple", 3 if x < fx1 else 2)
        # Crisp dyed cream/white noren crest strokes on each flap
        mid = (fx0 + fx1) // 2
        cv.set(mid, 11, "cream", 6)
        cv.set(mid, 12, "cream", 5)
        if fx1 - fx0 >= 2:
            cv.set(fx0 + 1, 12, "white", 5)
            cv.set(mid, 13, "kinari", 4)
    # Warm interior golden glow peeking through vertical slits between noren flaps
    for slit_x in (9, 13, 14, 18):
        for y in range(10, 15):
            cv.set(slit_x, y, "orange" if y < 13 else "yellow", 3 if y < 13 else 4)

    # 5) 3 Glowing Round Warm Chochin Paper Lanterns (hanging under eaves at x=1..4, 11..14, 21..24)
    lantern_xs = [1, 11, 21]
    for lx in lantern_xs:
        # Top lacquered cap (y=10)
        cv.set(lx + 1, 10, "kuro", 0)
        cv.set(lx + 2, 10, "kuro", 1)
        # Plump round glowing lantern body (4px wide x 5px tall, y=11..15)
        cv.paint_rows(
            lx,
            11,
            [
                ".oYo.",
                "oYWWo",
                "rYWro",
                "oOYOo",
                ".ror.",
            ],
            {
                "W": ("white", 6),
                "Y": ("yellow", 5),
                "O": ("yellow", 4),
                "o": ("orange", 4),
                "r": ("red", 3),    # traditional red rib / calligraphy stroke on lantern
            },
        )
        # Bottom lacquered cap & golden tassel (y=16..17)
        cv.set(lx + 1, 16, "kuro", 0)
        cv.set(lx + 2, 16, "kuro", 1)
        cv.set(lx + 1, 17, "yellow", 4)

    # 6) 3/4 Hinoki Wooden Serving Counter with Steaming Ramen Bowls & Condiments (y=18..21)
    # Counter 3/4 top plank surface (y=19..20, x=2..25) + front edge bevel (y=21)
    for x in range(2, 26):
        cv.set(x, 19, "cedar", 5 if x % 5 != 0 else 4)
        cv.set(x, 20, "cedar", 6 if x in (4, 5, 12, 13, 21, 22) else 5)
        cv.set(x, 21, "wood", 3 if x % 4 else 2)
    cv.set(2, 19, "wood", 2)
    cv.set(2, 20, "wood", 3)

    # Ramen Bowl 1 on left-center counter (x=5..7, y=18..19) + toppings + delicate steam wisp
    cv.set(5, 18, "white", 6)
    cv.set(6, 18, "yellow", 4)   # golden broth
    cv.set(7, 18, "pink", 4)     # naruto swirl!
    cv.set(5, 19, "red", 3)      # red ceramic bowl body
    cv.set(6, 19, "red", 4)
    cv.set(7, 19, "red", 2)
    cv.set(6, 17, "cream", 6)    # rising steam wisp

    # Ramen Bowl 2 on center-right counter (x=14..16, y=18..19)
    cv.set(14, 18, "green", 4)   # scallion topping
    cv.set(15, 18, "yellow", 5)  # broth & egg
    cv.set(16, 18, "white", 6)
    cv.set(14, 19, "navy", 3)     # indigo ceramic donburi bowl
    cv.set(15, 19, "blue", 4)
    cv.set(16, 19, "navy", 2)
    cv.set(15, 16, "white", 6)   # steam wisp
    cv.set(16, 17, "cream", 5)

    # Condiment bottles (chili oil, soy sauce) & chopstick box (x=10..11, x=19..21)
    cv.set(10, 18, "red", 4)     # red cap rayu jar
    cv.set(10, 19, "orange", 3)
    cv.set(11, 18, "darkwood", 2)
    cv.set(11, 19, "glass", 5)
    cv.set(19, 17, "straw", 5)   # bamboo chopsticks sticking out!
    cv.set(20, 17, "cream", 5)
    cv.set(19, 18, "wood", 2)    # chopstick box
    cv.set(20, 18, "wood", 1)

    # 7) Lower Wooden Cart Body, Push-Handles, Spoked Wheel & 2 Street Stools (y=22..30)
    # Cart wooden tongue-and-groove apron (x=3..24, y=22..26) + subtle cyber under-counter neon trim
    for x in range(4, 24):
        cv.set(x, 22, "teal" if x % 3 != 0 else "glass", 3 if x % 3 != 0 else 5)  # cyber LED under-counter strip!
    for y in range(23, 27):
        cv.set(3, y, "darkwood", 0)
        cv.set(24, y, "darkwood", 1)
        for x in range(4, 24):
            plank = (x % 3 == 0)
            cv.set(x, y, "darkwood" if plank else "wood", 2 if plank else (3 if y < 25 else 2))
        # Right 3/4 cart lower side wall (x=25..27)
        cv.set(25, y, "wood", 2)
        cv.set(26, y, "darkwood", 2)
        cv.set(27, y, "darkwood", 0)

    # Wooden Cart Push-Handles extending out right (x=27..30, y=20..23)
    cv.hspan(27, 30, 20, "cedar", 5)
    cv.hspan(27, 30, 21, "wood", 2)
    cv.set(30, 20, "orange", 4)  # brass end-cap
    cv.hspan(28, 29, 23, "wood", 3)

    # Left wooden cart leg & iron wheel chock (x=4..5, y=27..29)
    cv.vspan(4, 27, 29, "wood", 2)
    cv.vspan(5, 27, 29, "darkwood", 1)

    # 2 Cozy Wooden Customer Stools in front of cart (Stool 1: x=7..10, Stool 2: x=13..16, y=24..29)
    for sx in (7, 13):
        # 3/4 warm wood seat cushion/plank top (y=24..25)
        cv.set(sx, 24, "cedar", 4)
        cv.set(sx + 1, 24, "cedar", 6)
        cv.set(sx + 2, 24, "cedar", 5)
        cv.set(sx + 3, 24, "cedar", 3)
        cv.hspan(sx, sx + 3, 25, "wood", 3)
        # Stool legs & stretcher rung (y=26..29)
        cv.vspan(sx, 26, 29, "wood", 2)
        cv.vspan(sx + 3, 26, 29, "darkwood", 1)
        cv.hspan(sx + 1, sx + 2, 27, "wood", 2)

    # Spoked Iron-Rimmed Wooden Yatai Cart Wheel on right-front (x=19..25, y=24..30, 7x7 round wheel!)
    cv.paint_rows(
        19,
        24,
        [
            "..sSSs.",
            ".swWwwS",
            "swWKWwS",
            "sWKHWWs",
            "swWKWws",
            ".swwws.",
            "..kkk..",
        ],
        {
            "s": ("steel", 2),    # iron wheel rim
            "S": ("steel", 4),    # top-lit iron tire glint
            "w": ("wood", 3),     # wheel felloe
            "W": ("cedar", 5),    # sunlit wooden spokes
            "K": ("darkwood", 1), # spoke shadow gaps
            "H": ("steel", 6),    # central iron axle hub
            "k": ("kuro", 0),     # bottom tire shadow contact
        },
    )

    return cv.im


def build_qa_sheet_4x(
    items: list[tuple[str, Path]], out_path: Path, scale: int = 4
) -> None:
    """Save a crisp 4x nearest-neighbor QA contact sheet on a dark checkerboard."""
    cols = 3
    rows = 2
    cell_w, cell_h = 200, 244
    canvas = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 26, 36, 255))
    draw = ImageDraw.Draw(canvas)

    for idx, (slug, png_path) in enumerate(items):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = r * cell_h
        box_x0, box_y0 = x0 + 8, y0 + 24
        box_x1, box_y1 = x0 + cell_w - 8, y0 + cell_h - 8

        # Subtle checkerboard backdrop inside cell to verify binary alpha edges clearly
        tile = 8
        for cy in range(box_y0, box_y1, tile):
            for cx in range(box_x0, box_x1, tile):
                even = ((cx // tile) + (cy // tile)) % 2 == 0
                fill = (36, 40, 54, 255) if even else (44, 49, 66, 255)
                draw.rectangle(
                    [cx, cy, min(cx + tile - 1, box_x1), min(cy + tile - 1, box_y1)],
                    fill=fill,
                )
        draw.rectangle([box_x0, box_y0, box_x1, box_y1], outline=(76, 86, 110, 255))

        sp = Image.open(png_path).convert("RGBA")
        w, h = sp.size
        draw.text(
            (x0 + 10, y0 + 6),
            f"{idx + 1}. {slug} ({w}x{h})",
            fill=(232, 238, 248, 255),
        )
        up = sp.resize((w * scale, h * scale), Image.NEAREST)
        px = box_x0 + ((box_x1 - box_x0) - up.width) // 2
        py = box_y0 + ((box_y1 - box_y0) - up.height) // 2
        canvas.alpha_composite(up, (px, py))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def main() -> int:
    ramps = _load_ramps(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)

    builders = [
        ("neon-sign-cyan", build_neon_sign_cyan),
        ("neon-sign-magenta", build_neon_sign_magenta),
        ("neon-sign-amber", build_neon_sign_amber),
        ("steam-vent", build_steam_vent),
        ("neon-vending", build_neon_vending),
        ("neon-lantern-stand", build_neon_lantern_stand),
    ]

    saved_items: list[tuple[str, Path]] = []
    all_ok = True

    print("=== Pack F Batch 6 (Wet-Neon Cyber Night Streetscape) Verify Summary ===")
    for slug, fn in builders:
        im = fn(ramps)
        out_png = OUT_ROOT / slug / f"{slug}.png"
        out_png.parent.mkdir(parents=True, exist_ok=True)
        im.save(out_png)
        saved_items.append((slug, out_png))

        rep = verify_sprite(out_png, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if not rep.ok:
            all_ok = False
        print(
            f"  [{status}] {slug:20s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:3d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256[:12]}"
        )

    build_qa_sheet_4x(saved_items, QA_SHEET_PATH, scale=4)
    print(f"QA 4x contact sheet -> {QA_SHEET_PATH}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
