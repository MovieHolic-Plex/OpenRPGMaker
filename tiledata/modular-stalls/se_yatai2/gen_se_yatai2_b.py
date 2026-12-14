#!/usr/bin/env python3
"""2-Layer Modular Traditional Edo Yatai / Ochaya Stall Kit — Part B Generator.

Generates 5 modular parts for `sengoku_edo` (`se-yatai2-*`):
  1. parts/se-yatai2-ov-dango.png   (16x32, transparent upper overlay)
  2. parts/se-yatai2-ov-soba.png    (16x32, transparent upper overlay)
  3. parts/se-yatai2-ov-fish.png    (16x32, transparent upper overlay)
  4. parts/se-yatai2-ov-masks.png   (16x32, transparent upper overlay)
  5. parts/se-yatai2-seat-bench.png (32x32, lower courtyard snap)

Also renders a 4x preview `preview_b_4x.png` showing all 4 overlays composited
on a mock Edo cedar counter backdrop, raw transparent overlays, and the ochaya
courtyard bench.
"""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "sengoku-edo.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/c68b3411-c74f-4228-9fc4-72252a106bff/"
    "scratch/wave2b_draw/se_yatai2"
)
PARTS_DIR = OUT_DIR / "parts"


class Canvas:
    def __init__(self, w: int, h: int, pal: LoadedPalette) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        r, g, b = self.pal.ramps[ramp][idx]
        return (r, g, b, 255)

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)


def draw_wooden_stool(cv: Canvas, x0: int, y0: int = 24) -> None:
    """Compact 6x6 hinoki wooden customer stool at (x0..x0+5, y0..y0+5)."""
    # y0+0 (y=24): top plank back edge (NW lit)
    cv.hline(x0, x0 + 5, y0, cv.c("cha", 7))
    cv.set(x0 + 5, y0, cv.c("cha", 6))
    # y0+1 (y=25): 3/4 flat seat surface with wood grain
    cv.set(x0, y0 + 1, cv.c("cha", 7))
    cv.set(x0 + 1, y0 + 1, cv.c("cha", 6))
    cv.set(x0 + 2, y0 + 1, cv.c("cha", 7))
    cv.set(x0 + 3, y0 + 1, cv.c("cha", 6))
    cv.set(x0 + 4, y0 + 1, cv.c("cha", 5))
    cv.set(x0 + 5, y0 + 1, cv.c("cha", 5))
    # y0+2 (y=26): front seat thickness lip
    cv.hline(x0, x0 + 2, y0 + 2, cv.c("cha", 4))
    cv.hline(x0 + 3, x0 + 5, y0 + 2, cv.c("cha", 3))
    # y0+3 (y=27): upper legs + under-seat shadow apron
    cv.set(x0, y0 + 3, cv.c("cha", 5))
    cv.set(x0 + 1, y0 + 3, cv.c("cha", 3))
    cv.set(x0 + 2, y0 + 3, cv.c("cha", 1))
    cv.set(x0 + 3, y0 + 3, cv.c("cha", 1))
    cv.set(x0 + 4, y0 + 3, cv.c("cha", 4))
    cv.set(x0 + 5, y0 + 3, cv.c("cha", 2))
    # y0+4 (y=28): lower legs + wooden stretcher bar
    cv.set(x0, y0 + 4, cv.c("cha", 4))
    cv.set(x0 + 1, y0 + 4, cv.c("cha", 2))
    cv.set(x0 + 2, y0 + 4, cv.c("cha", 3))
    cv.set(x0 + 3, y0 + 4, cv.c("cha", 2))
    cv.set(x0 + 4, y0 + 4, cv.c("cha", 3))
    cv.set(x0 + 5, y0 + 4, cv.c("cha", 1))
    # y0+5 (y=29): leg feet & ground contact shadow
    cv.set(x0, y0 + 5, cv.c("cha", 2))
    cv.set(x0 + 1, y0 + 5, cv.c("darkwood", 1))
    cv.set(x0 + 2, y0 + 5, cv.c("pavement", 0))
    cv.set(x0 + 3, y0 + 5, cv.c("pavement", 0))
    cv.set(x0 + 4, y0 + 5, cv.c("cha", 1))
    cv.set(x0 + 5, y0 + 5, cv.c("darkwood", 1))


def build_ov_dango(pal: LoadedPalette) -> Image.Image:
    """1. se-yatai2-ov-dango.png (16x32, transparent upper):
    Warm glowing paper lantern (y=3..7), tray of pink/white/green tricolor dango
    skewers + dark cast-iron matcha tetsubin teapot + ceramic cup on counter
    (y=10..17), plus compact wooden stool in front (y=24..29).
    """
    cv = Canvas(16, 32, pal)

    # --- Hanging warm glowing paper chochin lantern (x=2..6, y=3..7) ---
    # y=3: dark lacquer top rim
    cv.set(3, 3, cv.c("kuro", 2))
    cv.set(4, 3, cv.c("kuro", 3))
    cv.set(5, 3, cv.c("kuro", 1))
    # y=4: glowing warm upper shoulder
    cv.set(2, 4, cv.c("orange", 3))
    cv.set(3, 4, cv.c("yellow", 5))
    cv.set(4, 4, cv.c("orange", 5))
    cv.set(5, 4, cv.c("orange", 4))
    cv.set(6, 4, cv.c("maple", 4))
    # y=5: brightest lantern belly with red kamon mark
    cv.set(2, 5, cv.c("orange", 4))
    cv.set(3, 5, cv.c("yellow", 5))
    cv.set(4, 5, cv.c("maple", 4))
    cv.set(5, 5, cv.c("orange", 5))
    cv.set(6, 5, cv.c("orange", 3))
    # y=6: warm lower belly with horizontal bamboo rib
    cv.set(2, 6, cv.c("orange", 2))
    cv.set(3, 6, cv.c("orange", 4))
    cv.set(4, 6, cv.c("orange", 5))
    cv.set(5, 6, cv.c("orange", 4))
    cv.set(6, 6, cv.c("orange", 2))
    # y=7: dark lacquer bottom cap
    cv.set(3, 7, cv.c("kuro", 2))
    cv.set(4, 7, cv.c("kuro", 1))
    cv.set(5, 7, cv.c("kuro", 1))

    # --- Counter Left: Sanshoku (Pink/White/Green) Dango Skewers on Lacquer Tray (x=1..8, y=11..17) ---
    # Back skewer (y=11..12): three distinct 2x2 shaded round dango balls + bamboo tip
    cv.set(2, 11, cv.c("pink", 5))
    cv.set(3, 11, cv.c("pink", 4))
    cv.set(2, 12, cv.c("pink", 4))
    cv.set(3, 12, cv.c("pink", 2))

    cv.set(4, 11, cv.c("white", 6))
    cv.set(5, 11, cv.c("cream", 4))
    cv.set(4, 12, cv.c("white", 5))
    cv.set(5, 12, cv.c("cream", 2))

    cv.set(6, 11, cv.c("green", 5))
    cv.set(7, 11, cv.c("green", 4))
    cv.set(6, 12, cv.c("green", 4))
    cv.set(7, 12, cv.c("green", 2))
    cv.set(8, 12, cv.c("cha", 6))  # back bamboo skewer stick

    # 1px dark lacquer tray recess between the two parallel skewers (y=13)
    cv.set(1, 13, cv.c("maple", 3))
    cv.hline(2, 7, 13, cv.c("darkwood", 2))
    cv.set(8, 13, cv.c("maple", 2))

    # Front skewer (y=14..15): three distinct 2x2 shaded round dango balls + bamboo tip
    cv.set(1, 14, cv.c("maple", 3))
    cv.set(1, 15, cv.c("maple", 3))

    cv.set(2, 14, cv.c("pink", 5))
    cv.set(3, 14, cv.c("pink", 4))
    cv.set(2, 15, cv.c("pink", 4))
    cv.set(3, 15, cv.c("pink", 2))

    cv.set(4, 14, cv.c("white", 6))
    cv.set(5, 14, cv.c("cream", 4))
    cv.set(4, 15, cv.c("white", 5))
    cv.set(5, 15, cv.c("cream", 2))

    cv.set(6, 14, cv.c("green", 5))
    cv.set(7, 14, cv.c("green", 4))
    cv.set(6, 15, cv.c("green", 4))
    cv.set(7, 15, cv.c("green", 2))
    cv.set(8, 14, cv.c("maple", 2))
    cv.set(8, 15, cv.c("cha", 7))  # front bamboo skewer stick

    # Vermilion lacquer tray front rim (y=16) & 1px contact shadow (y=17)
    cv.hline(1, 8, 16, cv.c("maple", 2))
    cv.set(1, 16, cv.c("maple", 3))
    cv.set(8, 16, cv.c("maple", 1))
    cv.hline(2, 8, 17, cv.c("darkwood", 1))

    # --- Counter Right: Dark Cast-Iron Tetsubin Teapot (x=9..12, y=10..17) + Ceramic Cup (x=13..14, y=14..17) ---
    # Arched cast-iron handle (y=10..12)
    cv.set(10, 10, cv.c("kuro", 3))
    cv.set(11, 10, cv.c("kuro", 2))
    cv.set(9, 11, cv.c("kuro", 3))
    cv.set(12, 11, cv.c("kuro", 1))
    # Bronze lid knob & lid (y=12) + left spout (x=9, y=13)
    cv.set(10, 12, cv.c("cha", 5))
    cv.set(11, 12, cv.c("kuro", 4))
    cv.set(12, 12, cv.c("kuro", 2))
    # Hobnail cast-iron belly (y=13..15)
    cv.set(9, 13, cv.c("kuro", 5))   # spout tip + NW metallic highlight
    cv.set(10, 13, cv.c("kuro", 4))
    cv.set(11, 13, cv.c("kuro", 3))
    cv.set(12, 13, cv.c("kuro", 2))

    cv.set(9, 14, cv.c("kuro", 4))
    cv.set(10, 14, cv.c("kuro", 5))  # arare hobnail glint
    cv.set(11, 14, cv.c("kuro", 2))
    cv.set(12, 14, cv.c("kuro", 1))

    cv.set(9, 15, cv.c("kuro", 3))
    cv.set(10, 15, cv.c("kuro", 2))
    cv.set(11, 15, cv.c("kuro", 2))
    cv.set(12, 15, cv.c("kuro", 1))
    # Tetsubin base (y=16) & contact shadow (y=17)
    cv.set(10, 16, cv.c("kuro", 2))
    cv.set(11, 16, cv.c("kuro", 1))
    cv.hline(9, 12, 17, cv.c("darkwood", 1))

    # Ceramic matcha yunomi cup (x=13..14, y=14..17)
    cv.set(13, 14, cv.c("white", 6))
    cv.set(14, 14, cv.c("green", 4))  # green matcha inside rim
    cv.set(13, 15, cv.c("cream", 5))
    cv.set(14, 15, cv.c("midori", 5))
    cv.set(13, 16, cv.c("cream", 3))
    cv.set(14, 16, cv.c("midori", 3))
    cv.hline(13, 14, 17, cv.c("darkwood", 1))

    # --- Foreground Compact Wooden Stool (x=5..10, y=24..29) ---
    draw_wooden_stool(cv, 5, 24)

    return cv.im


def build_ov_soba(pal: LoadedPalette) -> Image.Image:
    """2. se-yatai2-ov-soba.png (16x32, transparent upper):
    Wooden vertical calligraphy menu sign (y=3..7), steaming dark broth pot +
    stacked bamboo zaru soba noodle trays + bowl on counter (y=10..17), plus a
    wooden stool (y=24..29).
    """
    cv = Canvas(16, 32, pal)

    # --- Hanging Wooden Vertical Calligraphy Menu Signs (x=2..5 & x=7..9, y=3..7) ---
    # Primary vertical hinoki menu board (x=2..5, y=3..7)
    cv.set(2, 3, cv.c("cha", 3))
    cv.set(3, 3, cv.c("cha", 6))
    cv.set(4, 3, cv.c("cha", 5))
    cv.set(5, 3, cv.c("cha", 3))
    for y in range(4, 8):
        cv.set(2, y, cv.c("cha", 6))
        cv.set(5, y, cv.c("cha", 4))
    # Sumi calligraphy strokes on pale wood core (x=3..4, y=4..7)
    cv.set(3, 4, cv.c("yellow", 5))
    cv.set(4, 4, cv.c("ink", 1))
    cv.set(3, 5, cv.c("ink", 2))
    cv.set(4, 5, cv.c("yellow", 4))
    cv.set(3, 6, cv.c("yellow", 4))
    cv.set(4, 6, cv.c("ink", 1))
    cv.set(3, 7, cv.c("cha", 4))
    cv.set(4, 7, cv.c("cha", 3))

    # Secondary narrow menu plaque (x=7..9, y=3..7)
    cv.set(7, 3, cv.c("cha", 4))
    cv.set(8, 3, cv.c("cha", 6))
    cv.set(9, 3, cv.c("cha", 3))
    cv.set(7, 4, cv.c("yellow", 5))
    cv.set(8, 4, cv.c("ink", 1))
    cv.set(9, 4, cv.c("cha", 5))
    cv.set(7, 5, cv.c("yellow", 4))
    cv.set(8, 5, cv.c("yellow", 5))
    cv.set(9, 5, cv.c("cha", 4))
    cv.set(7, 6, cv.c("yellow", 4))
    cv.set(8, 6, cv.c("ink", 2))
    cv.set(9, 6, cv.c("cha", 4))
    cv.hline(7, 9, 7, cv.c("cha", 3))

    # --- Counter Left: Steaming Dark Iron Hagama Broth Pot (x=1..6, y=10..17) ---
    # Wisps of rising white steam (y=10..11)
    cv.set(3, 10, cv.c("white", 5))
    cv.set(5, 10, cv.c("cream", 4))
    cv.set(2, 11, cv.c("cream", 4))
    cv.set(4, 11, cv.c("white", 6))
    # Pot rim & simmering golden dashi broth (y=12)
    cv.set(2, 12, cv.c("kuro", 4))
    cv.set(3, 12, cv.c("orange", 4))
    cv.set(4, 12, cv.c("cha", 6))
    cv.set(5, 12, cv.c("cha", 4))
    cv.set(6, 12, cv.c("kuro", 2))
    # Upper dark iron cauldron wall (y=13)
    cv.set(2, 13, cv.c("kuro", 4))
    cv.set(3, 13, cv.c("kuro", 3))
    cv.set(4, 13, cv.c("kuro", 2))
    cv.set(5, 13, cv.c("kuro", 2))
    cv.set(6, 13, cv.c("kuro", 1))
    # Classic wooden/iron hagama tsuba flange collar (x=1..6, y=14)
    cv.set(1, 14, cv.c("cha", 6))
    cv.set(2, 14, cv.c("cha", 5))
    cv.set(3, 14, cv.c("cha", 5))
    cv.set(4, 14, cv.c("cha", 4))
    cv.set(5, 14, cv.c("cha", 3))
    cv.set(6, 14, cv.c("cha", 2))
    # Lower cauldron belly & dark stove base (x=2..6, y=15..16)
    cv.set(2, 15, cv.c("kuro", 3))
    cv.set(3, 15, cv.c("kuro", 2))
    cv.set(4, 15, cv.c("kuro", 2))
    cv.set(5, 15, cv.c("kuro", 1))
    cv.set(6, 15, cv.c("kuro", 1))
    cv.set(2, 16, cv.c("kuro", 2))
    cv.set(3, 16, cv.c("orange", 3))  # subtle charcoal ember glow in kamado vent
    cv.set(4, 16, cv.c("kuro", 1))
    cv.set(5, 16, cv.c("kuro", 1))
    cv.set(6, 16, cv.c("kuro", 1))
    cv.hline(2, 6, 17, cv.c("darkwood", 1))

    # --- Counter Center: Stacked Vermilion/Bamboo Zaru Soba Seiro Trays (x=7..10, y=11..17) ---
    # Top tray top surface showing buckwheat soba noodles & bamboo mat (y=11..12)
    cv.set(7, 11, cv.c("maple", 4))
    cv.set(8, 11, cv.c("kinari", 4))  # pale buckwheat soba noodles
    cv.set(9, 11, cv.c("yellow", 3))  # bamboo zaru weave
    cv.set(10, 11, cv.c("maple", 3))

    cv.set(7, 12, cv.c("maple", 4))
    cv.set(8, 12, cv.c("kinari", 3))  # soba noodles
    cv.set(9, 12, cv.c("green", 3))   # chopped nori / negi garnish
    cv.set(10, 12, cv.c("maple", 2))
    # Tray 1 vermilion wall (y=13)
    cv.set(7, 13, cv.c("maple", 4))
    cv.set(8, 13, cv.c("maple", 3))
    cv.set(9, 13, cv.c("maple", 3))
    cv.set(10, 13, cv.c("darkwood", 2))
    # Tray 2 seam & vermilion wall (y=14..15)
    cv.set(7, 14, cv.c("darkwood", 2))
    cv.set(8, 14, cv.c("yellow", 3))  # peek of bamboo mat rim
    cv.set(9, 14, cv.c("cha", 4))
    cv.set(10, 14, cv.c("darkwood", 1))

    cv.set(7, 15, cv.c("maple", 4))
    cv.set(8, 15, cv.c("maple", 3))
    cv.set(9, 15, cv.c("maple", 2))
    cv.set(10, 15, cv.c("darkwood", 2))
    # Tray 3 base (y=16) & contact shadow (y=17)
    cv.set(7, 16, cv.c("maple", 3))
    cv.set(8, 16, cv.c("maple", 2))
    cv.set(9, 16, cv.c("maple", 1))
    cv.set(10, 16, cv.c("darkwood", 1))
    cv.hline(7, 10, 17, cv.c("darkwood", 1))

    # --- Counter Right: Ceramic Donburi Soba Bowl + Chopsticks (x=11..14, y=13..17) ---
    # Chopsticks & noodles/scallion in bowl top (y=13)
    cv.set(11, 13, cv.c("cha", 7))
    cv.set(12, 13, cv.c("kinari", 4))
    cv.set(13, 13, cv.c("green", 4))
    cv.set(14, 13, cv.c("cha", 6))
    # Blue-and-white porcelain rim (y=14)
    cv.set(11, 14, cv.c("white", 6))
    cv.set(12, 14, cv.c("blue", 4))
    cv.set(13, 14, cv.c("white", 5))
    cv.set(14, 14, cv.c("blue", 3))
    # Rounded bowl body (y=15) & ceramic foot (y=16)
    cv.set(11, 15, cv.c("cream", 5))
    cv.set(12, 15, cv.c("white", 5))
    cv.set(13, 15, cv.c("cream", 4))
    cv.set(14, 15, cv.c("cream", 3))
    cv.set(12, 16, cv.c("cream", 3))
    cv.set(13, 16, cv.c("cream", 2))
    cv.hline(11, 14, 17, cv.c("darkwood", 1))

    # --- Foreground Wooden Stool (x=3..8, y=24..29) ---
    draw_wooden_stool(cv, 3, 24)

    return cv.im


def build_ov_fish(pal: LoadedPalette) -> Image.Image:
    """3. se-yatai2-ov-fish.png (16x32, transparent upper):
    Small hanging wooden price plaque (y=3..6), wide wooden round tub displaying
    pink-red sea bream (tai) fish & pale daikon/greens on counter (y=10..17),
    plus a woven bamboo basket on ground (y=24..30).
    """
    cv = Canvas(16, 32, pal)

    # --- Small Hanging Wooden Price Plaque (x=9..13, y=3..6) ---
    cv.set(10, 3, cv.c("cha", 3))
    cv.set(12, 3, cv.c("cha", 3))
    cv.hline(9, 13, 4, cv.c("yellow", 5))
    cv.set(9, 4, cv.c("cha", 6))
    cv.set(10, 4, cv.c("ink", 1))
    cv.set(12, 4, cv.c("ink", 2))
    cv.hline(9, 13, 5, cv.c("yellow", 4))
    cv.set(10, 5, cv.c("ink", 2))
    cv.set(12, 5, cv.c("ink", 1))
    cv.set(13, 5, cv.c("cha", 5))
    cv.hline(9, 13, 6, cv.c("cha", 4))
    cv.set(13, 6, cv.c("cha", 3))

    # --- Wide Round Coopered Cedar Oke Tub with Pink-Red Sea Bream (Tai) & Pale Daikon/Greens (x=2..14, y=10..17) ---
    # Back cedar rim of round tub (y=11, x=4..11)
    cv.hline(4, 11, 11, cv.c("cha", 6))

    # Fresh green daikon leaves & pale white daikon radish on left side of tub (x=2..6, y=11..14)
    cv.set(2, 12, cv.c("green", 4))
    cv.set(3, 11, cv.c("green", 5))
    cv.set(3, 12, cv.c("green", 4))
    cv.set(4, 12, cv.c("green", 3))
    cv.set(3, 13, cv.c("green", 3))
    cv.set(4, 13, cv.c("white", 6))  # pale daikon body
    cv.set(5, 13, cv.c("white", 5))
    cv.set(6, 13, cv.c("cream", 4))
    cv.set(4, 14, cv.c("white", 5))
    cv.set(5, 14, cv.c("cream", 4))

    # Plump Pink-Red Sea Bream (Madai / Tai) arched prominently across tub (x=6..14, y=10..14)
    # Spiny dorsal fin crest (y=10, x=8..10)
    cv.set(8, 10, cv.c("red", 4))
    cv.set(9, 10, cv.c("pink", 4))
    cv.set(10, 10, cv.c("red", 3))
    # Upper crimson-pink back & forked tail fin (y=11..13)
    cv.set(7, 11, cv.c("red", 4))
    cv.set(8, 11, cv.c("pink", 5))
    cv.set(9, 11, cv.c("red", 4))
    cv.set(10, 11, cv.c("red", 3))
    cv.set(13, 11, cv.c("red", 4))   # upper fork of tail fin

    # Fish head (left, x=6..7), gleaming eye, silvery-pink scales, tail stalk (y=12..13)
    cv.set(6, 12, cv.c("red", 4))
    cv.set(7, 12, cv.c("kuro", 1))   # crisp fish eye
    cv.set(8, 12, cv.c("pink", 5))   # gleaming pink-silver flank
    cv.set(9, 12, cv.c("pink", 4))
    cv.set(10, 12, cv.c("red", 4))
    cv.set(11, 12, cv.c("pink", 4))
    cv.set(12, 12, cv.c("red", 3))   # tail peduncle
    cv.set(13, 12, cv.c("pink", 4))
    cv.set(14, 12, cv.c("red", 3))   # tail fin tip

    cv.set(6, 13, cv.c("pink", 5))   # fish snout/jaw
    cv.set(7, 13, cv.c("red", 3))    # gill curve
    cv.set(8, 13, cv.c("white", 6))  # silvery-pink belly
    cv.set(9, 13, cv.c("pink", 5))
    cv.set(10, 13, cv.c("pink", 4))
    cv.set(11, 13, cv.c("red", 3))
    cv.set(13, 13, cv.c("red", 3))   # lower fork of tail fin

    # Crushed ice / pale belly shimmer along inner rim (y=14)
    cv.set(6, 14, cv.c("white", 6))
    cv.set(7, 14, cv.c("pink", 5))
    cv.set(8, 14, cv.c("white", 5))
    cv.set(9, 14, cv.c("cream", 4))

    # Front curved coopered cedar stave wall of round oke tub (x=2..13, y=14..16)
    cv.set(2, 13, cv.c("cha", 6))
    cv.set(12, 13, cv.c("cha", 5))
    cv.set(2, 14, cv.c("cha", 7))
    cv.set(3, 14, cv.c("cha", 6))
    cv.set(10, 14, cv.c("cha", 6))
    cv.set(11, 14, cv.c("cha", 5))
    cv.set(12, 14, cv.c("cha", 4))

    # y=15: vertical cedar staves + braided bamboo/copper hoop
    tub_y15 = [
        (2, ("cha", 5)),
        (3, ("aka", 5)),
        (4, ("cha", 6)),
        (5, ("aka", 5)),
        (6, ("cha", 6)),
        (7, ("aka", 4)),
        (8, ("cha", 5)),
        (9, ("aka", 4)),
        (10, ("cha", 4)),
        (11, ("aka", 3)),
        (12, ("cha", 3)),
    ]
    for x, (r, i) in tub_y15:
        cv.set(x, 15, cv.c(r, i))

    # y=16: curved lower tub staves
    tub_y16 = [
        (3, ("cha", 5)),
        (4, ("cha", 5)),
        (5, ("cha", 6)),
        (6, ("cha", 5)),
        (7, ("cha", 4)),
        (8, ("cha", 4)),
        (9, ("cha", 3)),
        (10, ("cha", 3)),
        (11, ("cha", 2)),
    ]
    for x, (r, i) in tub_y16:
        cv.set(x, 16, cv.c(r, i))

    # 1px contact shadow at y=17
    cv.hline(3, 11, 17, cv.c("darkwood", 1))

    # --- Foreground Woven Bamboo Basket on Ground (x=4..11, y=24..30) ---
    # y=24: back rim of round woven basket
    cv.hline(5, 10, 24, cv.c("yellow", 4))
    cv.set(6, 24, cv.c("yellow", 5))
    cv.set(7, 24, cv.c("yellow", 5))
    # y=25: basket opening interior (with green bamboo leaf & straw peek)
    cv.set(4, 25, cv.c("yellow", 5))
    cv.set(5, 25, cv.c("cha", 2))
    cv.set(6, 25, cv.c("green", 3))
    cv.set(7, 25, cv.c("green", 4))
    cv.set(8, 25, cv.c("cha", 2))
    cv.set(9, 25, cv.c("cha", 1))
    cv.set(10, 25, cv.c("cha", 2))
    cv.set(11, 25, cv.c("cha", 5))
    # y=26: thick braided bamboo front rim
    rim26 = [("yellow", 5), ("cha", 7), ("yellow", 5), ("cha", 6), ("yellow", 4), ("cha", 6), ("cha", 5), ("cha", 4)]
    for idx, (r, i) in enumerate(rim26):
        cv.set(4 + idx, 26, cv.c(r, i))
    # y=27..29: alternating checkered bamboo weave body
    for y in (27, 28):
        for x in range(4, 12):
            even = ((x + y) % 2 == 0)
            if x <= 6:
                col = cv.c("yellow", 4) if even else cv.c("cha", 5)
            elif x <= 9:
                col = cv.c("cha", 6) if even else cv.c("cha", 4)
            else:
                col = cv.c("cha", 4) if even else cv.c("cha", 2)
            cv.set(x, y, col)
    for x in range(5, 11):
        even = ((x + 29) % 2 == 0)
        col = cv.c("cha", 5) if (even and x <= 7) else (cv.c("cha", 3) if even else cv.c("cha", 2))
        cv.set(x, 29, col)
    # y=30: ground contact shadow
    cv.hline(5, 10, 30, cv.c("darkwood", 1))
    cv.set(5, 30, cv.c("pavement", 0))
    cv.set(10, 30, cv.c("pavement", 0))

    return cv.im


def draw_kitsune_mask(cv: Canvas, cx: int, y_top: int) -> None:
    """5px-wide white & red painted Edo kitsune fox mask centered at cx, spanning y_top..y_top+5."""
    # dy=0: pointed fox ears at cx-2 and cx+2 with crimson inner ear tips
    cv.set(cx - 2, y_top, cv.c("red", 4))
    cv.set(cx, y_top, cv.c("cha", 4))      # hanging cord knot
    cv.set(cx + 2, y_top, cv.c("red", 3))
    # dy=1: broad white forehead + red ear inner strokes & forehead flame mark
    cv.set(cx - 2, y_top + 1, cv.c("white", 6))
    cv.set(cx - 1, y_top + 1, cv.c("white", 6))
    cv.set(cx, y_top + 1, cv.c("red", 4))
    cv.set(cx + 1, y_top + 1, cv.c("white", 5))
    cv.set(cx + 2, y_top + 1, cv.c("cream", 4))
    # dy=2: slanted dark slit fox eyes with red eye-corners
    cv.set(cx - 2, y_top + 2, cv.c("red", 4))
    cv.set(cx - 1, y_top + 2, cv.c("kuro", 1))
    cv.set(cx, y_top + 2, cv.c("white", 6))
    cv.set(cx + 1, y_top + 2, cv.c("kuro", 1))
    cv.set(cx + 2, y_top + 2, cv.c("red", 3))
    # dy=3: tapered cheekbones with red whisker stripes
    cv.set(cx - 1, y_top + 3, cv.c("red", 4))
    cv.set(cx, y_top + 3, cv.c("white", 6))
    cv.set(cx + 1, y_top + 3, cv.c("red", 3))
    # dy=4: narrow white fox snout
    cv.set(cx - 1, y_top + 4, cv.c("white", 5))
    cv.set(cx, y_top + 4, cv.c("white", 6))
    cv.set(cx + 1, y_top + 4, cv.c("cream", 3))
    # dy=5: pointed dark/red fox nose tip
    cv.set(cx, y_top + 5, cv.c("kuro", 1))


def build_ov_masks(pal: LoadedPalette) -> Image.Image:
    """4. se-yatai2-ov-masks.png (16x32, transparent upper):
    Glowing red festival chochin lantern + 2 white/red painted kitsune fox masks
    hanging on rack (y=2..10), wooden display box of folded fans & ornaments on
    counter (y=12..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Hanging Bamboo Rack Bar under Eave (x=2..14, y=2) ---
    cv.hline(2, 14, 2, cv.c("cha", 5))
    cv.set(2, 2, cv.c("cha", 6))
    cv.set(14, 2, cv.c("cha", 3))

    # --- Glowing Red Festival Chochin Lantern (x=1..4, y=3..9) ---
    cv.set(2, 3, cv.c("kuro", 2))
    cv.set(3, 3, cv.c("kuro", 1))

    cv.set(1, 4, cv.c("red", 3))
    cv.set(2, 4, cv.c("red", 5))
    cv.set(3, 4, cv.c("orange", 5))
    cv.set(4, 4, cv.c("red", 3))

    cv.set(1, 5, cv.c("red", 4))
    cv.set(2, 5, cv.c("white", 6))   # crisp white matsuri kanji stroke
    cv.set(3, 5, cv.c("orange", 5))  # warm inner candle glow
    cv.set(4, 5, cv.c("red", 2))

    cv.set(1, 6, cv.c("red", 3))
    cv.set(2, 6, cv.c("orange", 5))
    cv.set(3, 6, cv.c("red", 4))
    cv.set(4, 6, cv.c("red", 2))

    cv.set(1, 7, cv.c("red", 2))
    cv.set(2, 7, cv.c("red", 4))
    cv.set(3, 7, cv.c("red", 3))
    cv.set(4, 7, cv.c("red", 1))

    cv.set(2, 8, cv.c("kuro", 2))
    cv.set(3, 8, cv.c("kuro", 1))
    cv.set(2, 9, cv.c("orange", 4))  # golden festival tassel

    # --- 2 White/Red Painted Kitsune Fox Masks on Rack (y=3..9) ---
    # Mask 1 at cx=7 (x=5..9, y=3..8)
    draw_kitsune_mask(cv, 7, 3)
    # Mask 2 staggered 1px lower at cx=12 (x=10..14, y=4..9), cord at (12, 3)
    cv.set(12, 3, cv.c("cha", 4))
    draw_kitsune_mask(cv, 12, 4)

    # --- Counter: Wooden Display Box of Folded Fans (Sensu) & Festival Ornaments (x=2..14, y=12..17) ---
    # Open half-round painted folding fan standing in left compartment (x=3..7, y=12..14)
    cv.set(4, 12, cv.c("red", 4))
    cv.set(5, 12, cv.c("yellow", 5))
    cv.set(6, 12, cv.c("red", 4))

    cv.set(3, 13, cv.c("red", 4))
    cv.set(4, 13, cv.c("white", 6))
    cv.set(5, 13, cv.c("orange", 5))
    cv.set(6, 13, cv.c("white", 5))
    cv.set(7, 13, cv.c("red", 3))

    cv.set(2, 14, cv.c("cha", 6))    # box left rim
    cv.set(3, 14, cv.c("yellow", 4))
    cv.set(4, 14, cv.c("cha", 6))    # bamboo fan ribs converging to pivot
    cv.set(5, 14, cv.c("cha", 7))
    cv.set(6, 14, cv.c("cha", 5))
    cv.set(7, 14, cv.c("blue", 4))   # folded indigo fan beside it
    cv.set(8, 14, cv.c("cha", 4))    # center wooden divider

    # Right compartment (x=9..14, y=13..14): folded fans & colorful kanzashi/temari ornaments
    cv.set(9, 13, cv.c("blue", 5))
    cv.set(10, 13, cv.c("yellow", 5))
    cv.set(11, 13, cv.c("pink", 5))
    cv.set(12, 13, cv.c("teal", 5))
    cv.set(13, 13, cv.c("cha", 5))

    cv.set(9, 14, cv.c("blue", 3))
    cv.set(10, 14, cv.c("orange", 4))
    cv.set(11, 14, cv.c("red", 4))
    cv.set(12, 14, cv.c("teal", 3))
    cv.set(13, 14, cv.c("yellow", 4))
    cv.set(14, 14, cv.c("cha", 4))   # box right rim

    # Cedar display box front wall (x=2..14, y=15..16)
    cv.hline(2, 14, 15, cv.c("cha", 6))
    cv.set(8, 15, cv.c("cha", 5))
    cv.set(14, 15, cv.c("cha", 4))

    cv.hline(2, 14, 16, cv.c("cha", 4))
    cv.set(2, 16, cv.c("cha", 5))
    cv.set(13, 16, cv.c("cha", 3))
    cv.set(14, 16, cv.c("cha", 2))

    # 1px contact shadow at y=17
    cv.hline(2, 14, 17, cv.c("darkwood", 1))

    return cv.im


def build_seat_bench(pal: LoadedPalette) -> Image.Image:
    """5. se-yatai2-seat-bench.png (32x32, lower courtyard snap):
    3/4 orthographic traditional Japanese ochaya red-cloth draped wooden bench
    (shogi, vibrant red cloth with timber legs) behind a low dark-lacquer tea
    tray/table holding green matcha bowls & dango plate (x=3..28, y=6..28),
    with soft dark ground shadow (NO #000000).
    """
    cv = Canvas(32, 32, pal)

    # =========================================================================
    # 1. Ground shadow footprint under bench & low tea table (NO #000000)
    # =========================================================================
    cv.rect(4, 17, 27, 19, cv.c("pavement", 0))
    cv.hline(3, 28, 18, cv.c("asphalt", 1))
    cv.rect(7, 26, 24, 28, cv.c("pavement", 0))
    cv.hline(6, 25, 27, cv.c("asphalt", 1))

    # =========================================================================
    # 2. Ochaya Shogi / Endai Bench Draped in Vibrant Scarlet Mousen Cloth
    #    Spans x=3..28, y=6..18
    # =========================================================================
    # Exposed warm cedar end-rails on left (x=3..4) and right (x=27..28), y=6..12
    for y in range(6, 13):
        cv.set(3, y, cv.c("cha", 6) if y == 6 else cv.c("cha", 5))
        cv.set(4, y, cv.c("cha", 7) if y == 6 else cv.c("cha", 6))
        cv.set(27, y, cv.c("cha", 6) if y == 6 else cv.c("cha", 4))
        cv.set(28, y, cv.c("cha", 4) if y == 6 else cv.c("cha", 3))
    # Front thickness of exposed cedar end-rails (y=13)
    cv.set(3, 13, cv.c("cha", 3))
    cv.set(4, 13, cv.c("cha", 4))
    cv.set(27, 13, cv.c("cha", 3))
    cv.set(28, 13, cv.c("cha", 2))

    # Vibrant red felt (mousen) bench top surface (x=5..26, y=6..12)
    # y=6: NW sunlit top-back edge
    cv.hline(5, 26, 6, cv.c("red", 4))
    cv.set(5, 6, cv.c("red", 5))
    cv.set(26, 6, cv.c("red", 3))
    # y=7..11: broad 3/4 horizontal crimson cloth seat plane
    for y in range(7, 12):
        for x in range(5, 27):
            # Subtle woven wool sheen gradient (top-left brighter)
            if x <= 10 and y <= 8:
                col = cv.c("red", 4) if (x + y) % 4 == 0 else cv.c("red", 3)
            elif x >= 22 and y >= 10:
                col = cv.c("red", 2) if (x + y) % 3 == 0 else cv.c("red", 3)
            else:
                col = cv.c("red", 3)
            cv.set(x, y, col)

    # Pair of small woven straw/indigo tea cushions (enza / zabuton) resting on the red bench
    # Left cushion (x=7..11, y=7..10)
    cv.rect(7, 7, 11, 10, cv.c("yellow", 3))
    cv.hline(7, 10, 7, cv.c("yellow", 4))
    cv.set(8, 8, cv.c("yellow", 4))
    cv.set(9, 8, cv.c("navy", 3))    # indigo center stitch
    cv.hline(7, 11, 10, cv.c("cha", 4))
    # Right cushion (x=20..24, y=7..10)
    cv.rect(20, 7, 24, 10, cv.c("yellow", 3))
    cv.hline(20, 23, 7, cv.c("yellow", 4))
    cv.set(21, 8, cv.c("yellow", 4))
    cv.set(22, 8, cv.c("navy", 3))   # indigo center stitch
    cv.hline(20, 24, 10, cv.c("cha", 4))

    # y=12: crisp front fold highlight of draped red cloth
    cv.hline(5, 26, 12, cv.c("red", 4))
    cv.set(25, 12, cv.c("red", 3))
    cv.set(26, 12, cv.c("red", 3))

    # y=13..15: vertical hanging front skirt of red mousen cloth with subtle vertical pleats
    for x in range(5, 27):
        pleat = (x in (9, 14, 18, 22))
        cv.set(x, 13, cv.c("red", 2) if not pleat else cv.c("red", 1))
        cv.set(x, 14, cv.c("red", 2) if (not pleat and x < 23) else cv.c("red", 1))
        cv.set(x, 15, cv.c("maple", 1) if pleat else cv.c("red", 1))
    # Subtle golden corner tassel knots on the draped red cloth skirt
    cv.set(6, 15, cv.c("orange", 4))
    cv.set(25, 15, cv.c("orange", 3))

    # Timber bench legs & horizontal stretcher bars (y=14..18)
    # Left timber leg assembly (x=4..6, y=14..18)
    for y in range(14, 19):
        cv.set(4, y, cv.c("cha", 4) if y < 18 else cv.c("cha", 2))
        if y >= 16:
            cv.set(5, y, cv.c("cha", 3) if y < 18 else cv.c("darkwood", 1))
            cv.set(6, y, cv.c("cha", 2))
    # Center recessed support leg (x=15..16, y=16..18)
    for y in range(16, 19):
        cv.set(15, y, cv.c("cha", 3) if y < 18 else cv.c("darkwood", 1))
        cv.set(16, y, cv.c("cha", 2))
    # Right timber leg assembly (x=25..27, y=14..18)
    for y in range(14, 19):
        cv.set(27, y, cv.c("cha", 2) if y < 18 else cv.c("darkwood", 1))
        if y >= 16:
            cv.set(25, y, cv.c("cha", 3))
            cv.set(26, y, cv.c("cha", 2) if y < 18 else cv.c("darkwood", 1))
    # Under-bench wooden stretcher rail at y=16
    cv.hline(7, 14, 16, cv.c("cha", 2))
    cv.hline(17, 24, 16, cv.c("cha", 2))

    # =========================================================================
    # 3. Foreground Low Dark-Lacquer Tea Table / Tray (x=6..25, y=18..27)
    #    Holding 2 green matcha bowls & tricolor dango plate
    # =========================================================================
    # Table top plane (x=6..25, y=18..23): glossy dark urushi lacquer with vermilion inner rim
    cv.hline(6, 25, 18, cv.c("wood", 4))      # NW lit top bevel
    cv.set(6, 18, cv.c("wood", 5))
    cv.set(25, 18, cv.c("wood", 3))
    for y in range(19, 23):
        cv.set(6, y, cv.c("wood", 4))
        cv.set(7, y, cv.c("maple", 2))        # subtle vermilion lacquer inner border
        for x in range(8, 24):
            # Polished dark lacquer surface (uses wood[1..2] / darkwood[2], avoiding dark0 wallpaper)
            cv.set(x, y, cv.c("wood", 2) if (x + y) % 5 == 0 else cv.c("darkwood", 2))
        cv.set(24, y, cv.c("maple", 1))
        cv.set(25, y, cv.c("darkwood", 2))
    # Front tabletop bevel lip (y=23) & skirt apron (y=24)
    cv.hline(6, 25, 23, cv.c("wood", 3))
    cv.set(6, 23, cv.c("wood", 4))
    cv.set(25, 23, cv.c("darkwood", 2))

    cv.hline(6, 25, 24, cv.c("darkwood", 2))
    cv.hline(8, 23, 24, cv.c("maple", 2))     # vermilion front apron stripe

    # Low curved lacquer legs on left (x=7..9) & right (x=22..24), y=25..27
    for y in (25, 26):
        cv.set(7, y, cv.c("wood", 3))
        cv.set(8, y, cv.c("darkwood", 2))
        cv.set(9, y, cv.c("darkwood", 1))

        cv.set(22, y, cv.c("wood", 2))
        cv.set(23, y, cv.c("darkwood", 2))
        cv.set(24, y, cv.c("darkwood", 1))
    cv.hline(7, 9, 27, cv.c("darkwood", 1))
    cv.hline(22, 24, 27, cv.c("darkwood", 1))

    # --- Tea Service on Table: Left Green Matcha Bowl (x=8..11, y=18..21) ---
    cv.set(9, 18, cv.c("kuro", 4))
    cv.set(10, 18, cv.c("kuro", 3))
    cv.set(8, 19, cv.c("kuro", 4))
    cv.set(9, 19, cv.c("green", 5))   # frothy jade matcha highlight
    cv.set(10, 19, cv.c("green", 4))  # green matcha
    cv.set(11, 19, cv.c("kuro", 2))
    cv.set(8, 20, cv.c("kuro", 3))
    cv.set(9, 20, cv.c("green", 4))
    cv.set(10, 20, cv.c("green", 3))
    cv.set(11, 20, cv.c("kuro", 2))
    cv.set(9, 21, cv.c("kuro", 2))
    cv.set(10, 21, cv.c("darkwood", 1))

    # --- Center Ceramic Plate with Tricolor Dango Skewers (x=13..18, y=18..22) ---
    cv.hline(13, 18, 18, cv.c("cream", 5))
    cv.rect(13, 19, 18, 21, cv.c("cream", 4))
    cv.set(13, 19, cv.c("white", 6))
    cv.hline(13, 18, 22, cv.c("cream", 2))
    # Two separated mini tricolor dango skewers on the ceramic plate (y=19 & y=21)
    cv.set(14, 19, cv.c("pink", 5))
    cv.set(15, 19, cv.c("white", 6))
    cv.set(16, 19, cv.c("green", 5))
    cv.set(17, 19, cv.c("cha", 6))

    cv.set(14, 21, cv.c("pink", 4))
    cv.set(15, 21, cv.c("white", 5))
    cv.set(16, 21, cv.c("green", 4))
    cv.set(17, 21, cv.c("cha", 6))

    # --- Right Green Matcha Bowl (x=20..23, y=19..22) ---
    cv.set(21, 19, cv.c("cream", 5))
    cv.set(22, 19, cv.c("cream", 4))
    cv.set(20, 20, cv.c("cream", 5))
    cv.set(21, 20, cv.c("green", 5))  # frothy matcha
    cv.set(22, 20, cv.c("green", 4))
    cv.set(23, 20, cv.c("cream", 3))
    cv.set(20, 21, cv.c("cream", 4))
    cv.set(21, 21, cv.c("green", 4))
    cv.set(22, 21, cv.c("green", 3))
    cv.set(23, 21, cv.c("cream", 2))
    cv.set(21, 22, cv.c("cream", 3))
    cv.set(22, 22, cv.c("darkwood", 1))

    return cv.im


def make_mock_cedar_bay(pal: LoadedPalette) -> Image.Image:
    """16x32 mock Edo cedar/hinoki stall bay backdrop to test overlay alignment."""
    cv = Canvas(16, 32, pal)
    # y=0..1: dark ibushi kawara roof eave edge
    cv.hline(0, 15, 0, cv.c("ibushi", 3))
    cv.hline(0, 15, 1, cv.c("ibushi", 1))
    # y=2: cedar eave beam
    cv.hline(0, 15, 2, cv.c("cha", 3))
    # y=3..13: shadowed stall interior + left/right hinoki posts at x=0, 15
    cv.rect(0, 3, 15, 13, cv.c("darkwood", 1))
    cv.vline(0, 2, 24, cv.c("cha", 4))
    cv.vline(15, 2, 24, cv.c("cha", 3))
    # y=14..17: flat hinoki counter top surface
    cv.hline(0, 15, 14, cv.c("cha", 5))
    cv.rect(0, 15, 15, 17, cv.c("cha", 6))
    # y=18: bright sunlit front counter lip (must stay visible!)
    cv.hline(0, 15, 18, cv.c("yellow", 4))
    # y=19..24: vertical cedar plank counter skirt
    for y in range(19, 25):
        for x in range(0, 16):
            cv.set(x, y, cv.c("cha", 2) if x % 4 == 0 else cv.c("cha", 3))
    cv.hline(0, 15, 24, cv.c("darkwood", 1))
    # y=25..31: Edo stone/packed-earth street ground
    for y in range(25, 32):
        for x in range(0, 16):
            cv.set(x, y, cv.c("pavement", 3) if (x + y) % 7 == 0 else cv.c("pavement", 2))
    return cv.im


def render_preview_4x(
    pal: LoadedPalette,
    overlays: list[tuple[str, Image.Image]],
    bench: Image.Image,
    out_path: Path,
) -> None:
    """Render 4x nearest-neighbor preview showing:
      - Top Left: 4-bay mock Edo cedar stall counter with all 4 overlays composited
      - Top Right: `se-yatai2-seat-bench` on courtyard pavement beside the stall
      - Bottom: Isolated raw transparent sprites on subtle checker grid showing alpha bounds
    """
    scene_w, scene_h = 116, 80
    bg = Image.new("RGBA", (scene_w, scene_h), (*pal.ramps["pavement"][2], 255))
    draw = ImageDraw.Draw(bg)

    # Subtle courtyard stone grid texture on top half
    c_stone_a = (*pal.ramps["pavement"][2], 255)
    c_stone_b = (*pal.ramps["pavement"][3], 255)
    for y in range(0, 42):
        for x in range(0, scene_w):
            if (x % 8 == 0) or (y % 8 == 0):
                bg.putpixel((x, y), (*pal.ramps["pavement"][1], 255))
            elif (x + y) % 11 == 0:
                bg.putpixel((x, y), c_stone_b)
            else:
                bg.putpixel((x, y), c_stone_a)

    # Paste 4-bay mock cedar counter + overlays at (4, 4) -> x=4..67, y=4..35
    bay_bg = make_mock_cedar_bay(pal)
    for idx, (_, ov_im) in enumerate(overlays):
        bx = 4 + idx * 16
        bg.alpha_composite(bay_bg, (bx, 4))
        bg.alpha_composite(ov_im, (bx, 4))

    # Paste se-yatai2-seat-bench on courtyard ground at (76, 5)
    bg.alpha_composite(bench, (76, 5))

    # Divider line at y=42
    draw.line([(0, 42), (scene_w - 1, 42)], fill=(*pal.ramps["kuro"][2], 255))

    # Bottom strip (y=43..79): raw transparent inspection on 2-tone checker
    chk_a = (*pal.ramps["stone"][2], 255)
    chk_b = (*pal.ramps["stone"][3], 255)
    for y in range(43, scene_h):
        for x in range(0, scene_w):
            bg.putpixel((x, y), chk_a if ((x // 2 + y // 2) % 2 == 0) else chk_b)

    for idx, (_, ov_im) in enumerate(overlays):
        bx = 4 + idx * 18
        bg.alpha_composite(ov_im, (bx, 45))
    bg.alpha_composite(bench, (78, 45))

    preview_4x = bg.resize((scene_w * 4, scene_h * 4), resample=Image.Resampling.NEAREST)
    preview_4x.save(out_path)


def check_overlay_alignment(name: str, im: Image.Image) -> None:
    """Assert strict bay-m coordinate rules on 16x32 transparent upper overlays."""
    assert im.size == (16, 32), f"{name}: expected 16x32, got {im.size}"
    px = im.load()
    # 1. y=0..1 must be 100% transparent
    for y in (0, 1):
        for x in range(16):
            assert px[x, y][3] == 0, f"{name}: pixel ({x},{y}) must be empty (y=0..1 rule)"
    # 2. x=0 and x=15 must be 100% transparent (x=1..14 safe zone)
    for y in range(32):
        assert px[0, y][3] == 0, f"{name}: x=0 at y={y} outside x=1..14 safe zone"
        assert px[15, y][3] == 0, f"{name}: x=15 at y={y} outside x=1..14 safe zone"
    # 3. y=18..22 must be 100% transparent so bright front counter lip (y=18) stays visible
    for y in range(18, 23):
        for x in range(16):
            assert px[x, y][3] == 0, f"{name}: pixel ({x},{y}) occludes counter front lip/skirt"


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    overlays: list[tuple[str, Image.Image]] = [
        ("se-yatai2-ov-dango.png", build_ov_dango(pal)),
        ("se-yatai2-ov-soba.png", build_ov_soba(pal)),
        ("se-yatai2-ov-fish.png", build_ov_fish(pal)),
        ("se-yatai2-ov-masks.png", build_ov_masks(pal)),
    ]
    bench_im = build_seat_bench(pal)

    all_parts: list[tuple[str, Image.Image]] = [*overlays, ("se-yatai2-seat-bench.png", bench_im)]

    for fname, im in overlays:
        check_overlay_alignment(fname, im)

    print(f"Palette loaded: {pal.name} ({len(pal.allowed_rgb)} unique locked colors)")
    all_ok = True
    for fname, im in all_parts:
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rep = verify_part_image(out_p, pal)
        sha = pixel_sha256(im)[:16]
        print(
            f"  {fname:26s} | size={rep.width:2d}x{rep.height:2d} | ok={str(rep.ok):5s} | "
            f"opaque={rep.opaque_pixels:3d} | cols={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} "
            f"dark0={rep.interior_dark0_ratio:.3f} | sha256={sha}"
        )
        if not rep.ok:
            print(f"    ERRORS: {rep.errors}")
            all_ok = False

    preview_path = OUT_DIR / "preview_b_4x.png"
    render_preview_4x(pal, overlays, bench_im, preview_path)
    print(f"Rendered 4x preview: {preview_path}")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
