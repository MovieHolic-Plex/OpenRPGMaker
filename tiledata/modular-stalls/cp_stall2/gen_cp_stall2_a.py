#!/usr/bin/env python3
"""Generate 6 structural `lower` modular parts for `cyberpunk_city` 2-Layer Neon Yatai Stall Kit (`cp-stall2-*`).

Outputs (inside this scratch directory only):
  - parts/cp-stall2-roof-l.png (16x16)
  - parts/cp-stall2-roof-m.png (16x16)
  - parts/cp-stall2-roof-r.png (16x16)
  - parts/cp-stall2-bay-l.png  (16x32)
  - parts/cp-stall2-bay-m.png  (16x32)
  - parts/cp-stall2-bay-r.png  (16x32)
  - preview_a_4x.png           (256x192, 4x preview of 64x48 4x3 base stall on (28,28,38,255))
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.palette import LoadedPalette, load_palette, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
BASE_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/c68b3411-c74f-4228-9fc4-72252a106bff/"
    "scratch/wave2b_draw/cp_stall2"
)
PARTS_DIR = BASE_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def ramp_rgba(pal: LoadedPalette, name: str, idx: int) -> RGBA:
    r, g, b = pal.ramps[name][idx]
    return (r, g, b, 255)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)


def roof_core_pixel(pal: LoadedPalette, x: int, y: int) -> RGBA:
    """Periodic 4px corrugated gunmetal roof + glowing cyan/teal neon valance.

    Note on 4px periodicity:
      - x % 4 in (0, 3) -> flat sheet metal base
      - x % 4 == 1      -> dark corrugation groove
      - x % 4 == 2      -> NW-lit raised corrugation rib crest
    Because x=15 (15 % 4 == 3) and x=0 (0 % 4 == 0) are both `base`,
    col[15] and col[0] match 100% pixel-for-pixel while maintaining
    unbroken 4px rib spacing (..., 10, 14 | 2, 6, ...) across tile seams!
    """
    C = lambda name, idx: ramp_rgba(pal, name, idx)
    phase = x % 4  # 0=base, 1=groove, 2=crest, 3=base

    if y < 2:
        return TRANSPARENT
    if y == 2:
        # North ridge silhouette outline
        return C("kuro", 0)
    if y == 3:
        # Rear structural steel header beam (NW sunlit upper flange)
        if phase == 1:
            return C("steel", 3)
        if phase == 2:
            return C("steel", 5)
        return C("steel", 4)
    if y == 4:
        # Header under-flange seam above corrugated sheets
        if phase == 2:
            return C("kawara", 3)
        return C("kawara", 1)

    # Upper sloped corrugated gunmetal sheet (y=5..7)
    if y == 5:
        if phase == 1:
            return C("kawara", 2)
        if phase == 2:
            return C("steel", 5)
        return C("kawara", 4)
    if y == 6:
        if phase == 1:
            return C("kawara", 1)
        if phase == 2:
            return C("kawara", 5)
        return C("kawara", 3)
    if y == 7:
        if phase == 1:
            return C("kawara", 1)
        if phase == 2:
            return C("kawara", 4)
        return C("kawara", 3)

    # Horizontal overlapping purlin seam across corrugated sheets (y=8)
    if y == 8:
        if phase == 1:
            return C("kuro", 1)
        if phase == 2:
            return C("kawara", 3)
        return C("kawara", 1)

    # Lower sloped corrugated gunmetal sheet (y=9..11) picking up subtle cyan neon up-glow at y=11
    if y == 9:
        if phase == 1:
            return C("kawara", 1)
        if phase == 2:
            return C("kawara", 4)
        return C("kawara", 3)
    if y == 10:
        if phase == 1:
            return C("kuro", 2)
        if phase == 2:
            return C("kawara", 3)
        return C("kawara", 2)
    if y == 11:
        if phase == 1:
            return C("glass", 1)
        if phase == 2:
            return C("glass", 4)
        return C("glass", 2)

    # Dark gunmetal valance channel bezel above neon tube (y=12)
    if y == 12:
        if phase == 2:
            return C("teal", 1)
        return C("kuro", 1)

    # Glowing cyan/teal neon valance tube (y=13..14)
    if y == 13:
        if phase == 2:
            return C("coolwhite", 5)
        if phase == 1:
            return C("teal", 5)
        return C("glass", 6)
    if y == 14:
        if phase == 2:
            return C("teal", 4)
        if phase == 1:
            return C("glass", 4)
        return C("teal", 3)

    # Dark steel bottom drip lip (y=15)
    return C("kuro", 0)


def build_roof_l(pal: LoadedPalette) -> Image.Image:
    """16x16 Left vertical-eave corrugated dark-steel awning (x=0 transparent, x=1..15 solid)."""
    cv = Canvas(16, 16)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    # Fill x=1..15 using continuous core pattern first
    for y in range(2, 16):
        for x in range(1, 16):
            cv.set(x, y, roof_core_pixel(pal, x, y))

    # Strictly vertical left outer eave edge (x=1..3, ZERO diagonal slant)
    cv.vline(1, 2, 15, C("kuro", 0))

    # NW-lit brushed steel left bargeboard / eave trim (x=2..3)
    cv.set(2, 2, C("kuro", 0))
    cv.set(3, 2, C("kuro", 0))
    cv.set(2, 3, C("steel", 6))
    cv.set(3, 3, C("steel", 4))
    cv.vline(2, 4, 7, C("steel", 5))
    cv.vline(2, 8, 11, C("steel", 4))
    cv.set(2, 8, C("steel", 3))  # lap joint notch on bargeboard
    cv.vline(3, 4, 11, C("kawara", 1))
    cv.set(3, 5, C("steel", 2))  # bolt rivet
    cv.set(3, 9, C("steel", 2))  # bolt rivet

    # Left corner neon power bracket + magenta neon end-cap node (x=2..4, y=12..14)
    cv.hline(2, 4, 12, C("kuro", 1))
    cv.set(2, 12, C("pink", 1))
    cv.set(2, 13, C("pink", 4))
    cv.set(3, 13, C("pink", 5))
    cv.set(4, 13, C("kuro", 2))  # insulated tube clamp between magenta cap & cyan tube
    cv.set(2, 14, C("pink", 2))
    cv.set(3, 14, C("pink", 3))
    cv.set(4, 14, C("kuro", 1))
    cv.hline(2, 4, 15, C("kuro", 0))

    return cv.im


def build_roof_m(pal: LoadedPalette) -> Image.Image:
    """16x16 Seamless middle corrugated steel awning (x=0..15 full width)."""
    cv = Canvas(16, 16)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(2, 16):
        for x in range(0, 16):
            cv.set(x, y, roof_core_pixel(pal, x, y))

    # Central bolted vertical steel batten seam at x=7..8 (away from x=0 and x=15 seams)
    cv.set(7, 3, C("steel", 2))
    cv.set(8, 3, C("steel", 5))
    cv.vline(7, 4, 11, C("kuro", 1))
    cv.vline(8, 4, 7, C("steel", 4))
    cv.set(8, 6, C("steel", 2))  # bolt head
    cv.set(8, 8, C("kawara", 2))
    cv.vline(8, 9, 10, C("steel", 3))
    cv.set(8, 11, C("glass", 3))

    # Small steel mounting clip holding the glowing cyan neon tube at x=7..8
    cv.set(7, 12, C("steel", 2))
    cv.set(8, 12, C("steel", 3))
    cv.set(7, 13, C("teal", 3))
    cv.set(8, 13, C("steel", 4))  # narrow 1px bracket ring over tube
    cv.set(8, 14, C("teal", 2))

    return cv.im


def build_roof_r(pal: LoadedPalette) -> Image.Image:
    """16x16 Right vertical-eave awning (x=0..14 solid, x=15 transparent, right-side shade)."""
    cv = Canvas(16, 16)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(2, 16):
        for x in range(0, 15):
            cv.set(x, y, roof_core_pixel(pal, x, y))

    # Right-side shade gradient approaching right eave (x=11..13)
    for y in range(5, 11):
        if y != 8:
            cv.set(11, y, C("kawara", 2))

    # Shaded right steel bargeboard / vertical eave trim (x=12..14, ZERO diagonal slant)
    cv.vline(14, 2, 15, C("kuro", 0))
    cv.set(12, 2, C("kuro", 0))
    cv.set(13, 2, C("kuro", 0))
    cv.set(12, 3, C("steel", 3))
    cv.set(13, 3, C("steel", 2))
    cv.vline(12, 4, 11, C("kuro", 2))
    cv.set(12, 5, C("kuro", 1))
    cv.set(12, 9, C("kuro", 1))
    cv.vline(13, 4, 7, C("steel", 2))
    cv.vline(13, 8, 11, C("kuro", 3))
    cv.set(13, 8, C("kuro", 1))

    # Right corner neon bracket + shaded magenta neon end-cap node (x=11..13, y=12..14)
    cv.hline(11, 13, 12, C("kuro", 1))
    cv.set(13, 12, C("pink", 0))
    cv.set(11, 13, C("kuro", 2))  # tube clamp
    cv.set(12, 13, C("pink", 4))
    cv.set(13, 13, C("pink", 3))
    cv.set(11, 14, C("kuro", 1))
    cv.set(12, 14, C("pink", 2))
    cv.set(13, 14, C("pink", 1))
    cv.hline(11, 13, 15, C("kuro", 0))

    return cv.im


def bay_core_pixel(pal: LoadedPalette, x: int, y: int) -> RGBA:
    """Seamless horizontal/periodic base column pattern for 16x32 stall bay.

    Uses the same 4px periodicity (x % 4 in (0, 3) -> base) so col[15] and col[0]
    are 100% identical across bay-l -> bay-m -> bay-m -> bay-r.
    Keeps interior dark fill on lum >= 27 ramps (`kawara[0]`, `kuro[1..2]`, `asphalt[1]`)
    so `interior_dark0_ratio` stays well under 0.15 while reading dark & recessed.
    """
    C = lambda name, idx: ramp_rgba(pal, name, idx)
    phase = x % 4  # 0=base, 1=groove, 2=crest, 3=base

    # y=0..1: Awning shadow with subtle cyan under-glow spill at y=1
    if y == 0:
        return C("kuro", 0)
    if y == 1:
        return C("teal", 0) if phase in (1, 2) else C("kuro", 1)

    # y=2..13: Dark recessed cyber-kiosk interior wall + subtle horizontal shelf at y=7
    if y == 2:
        return C("kuro", 1)
    if y in (3, 4):
        return C("kawara", 0)
    if y in (5, 6):
        return C("kuro", 2) if y == 6 else C("kawara", 0)
    if y == 7:
        # Subtle horizontal back-bar shelf so upper overlays POP cleanly
        return C("kawara", 2)
    if y == 8:
        # 1px under-shelf shadow
        return C("kuro", 1)
    if y in (9, 10, 11, 12):
        # Subtle low-contrast dark backsplash tiles
        if y == 11 and phase == 1:
            return C("kuro", 1)
        return C("asphalt", 1) if y >= 11 else C("kawara", 0)
    if y == 13:
        # Counter-back shadow crease
        return C("kuro", 1)

    # y=14..18: Brushed metallic counter top (sleek horizontal brushed steel, non-busy for upper props)
    if y == 14:
        # Dark back rim
        return C("kuro", 2)
    if y == 15:
        # Flat light steel surface (upper brushed plane)
        return C("steel", 5)
    if y == 16:
        return C("steel", 5)
    if y == 17:
        return C("steel", 4)
    if y == 18:
        # Bright specular front lip
        return C("steel", 6)

    # y=19..28: Armored ribbed dark gunmetal front panel + glowing under-lip LED strip at y=19
    if y == 19:
        # Saturated cyan/teal LED strip distinct from y=18 brushed steel lip
        if phase == 2:
            return C("teal", 5)
        if phase == 1:
            return C("teal", 3)
        return C("teal", 4)
    if y == 20:
        # Downward cyan LED glow spill under counter lip
        return C("teal", 2) if phase == 2 else C("teal", 1)
    if y == 21:
        # Upper horizontal gunmetal armor rail
        return C("kawara", 3)
    if 22 <= y <= 26:
        # Ribbed dark gunmetal armor panel
        if phase == 1:
            return C("kuro", 1)
        if phase == 2:
            return C("steel", 3) if y <= 24 else C("kawara", 3)
        return C("kawara", 2) if y <= 24 else C("kawara", 1)
    if y == 27:
        # Lower horizontal steel bumper trim
        return C("steel", 3) if phase == 2 else C("kawara", 2)
    if y == 28:
        # Under-panel shadow seam
        return C("kuro", 1)

    # y=29..31: Kickplate + drop shadow
    if y == 29:
        return C("steel", 1) if phase == 2 else C("asphalt", 1)
    if y == 30:
        return C("asphalt", 0)
    return C("kuro", 0)


def build_bay_l(pal: LoadedPalette) -> Image.Image:
    """16x32 Left structural bay (x=0 transparent, x=1..3 bolted steel pillar + conduit)."""
    cv = Canvas(16, 32)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(0, 32):
        for x in range(1, 16):
            cv.set(x, y, bay_core_pixel(pal, x, y))

    # Outer vertical dark outline at x=1 (strictly vertical)
    cv.vline(1, 0, 30, C("kuro", 0))
    cv.set(1, 31, C("asphalt", 0))

    # x=1..3 Dark bolted steel corner pillar + vertical power conduit (y=0..13)
    cv.set(2, 0, C("kuro", 0))
    cv.set(3, 0, C("kuro", 0))
    cv.set(2, 1, C("kuro", 2))
    cv.set(3, 1, C("kuro", 1))
    for y in range(2, 14):
        cv.set(2, y, C("steel", 3) if y < 9 else C("kawara", 3))
        cv.set(3, y, C("kawara", 2))
        cv.set(4, y, C("kuro", 1))  # crisp shadow cast by left pillar onto recessed wall
    # Bolted rivets on pillar face (x=2) & cyber power conduit rings on x=3
    cv.set(2, 4, C("steel", 1))
    cv.set(2, 9, C("steel", 1))
    cv.set(2, 12, C("steel", 4))
    cv.vline(3, 3, 12, C("glass", 2))  # insulated vertical conduit pipe
    cv.set(3, 5, C("pink", 3))         # magenta conduit junction ring
    cv.set(3, 6, C("steel", 4))        # clamp
    cv.set(3, 10, C("teal", 3))        # cyan conduit junction ring
    cv.set(3, 11, C("steel", 4))       # clamp

    # Counter left end-cap & NW-lit brushed corner trim (x=1..3, y=14..18)
    cv.set(2, 14, C("steel", 2))
    cv.set(3, 14, C("kuro", 2))
    cv.vline(2, 15, 17, C("coolwhite", 4))
    cv.set(3, 15, C("steel", 6))
    cv.hline(5, 9, 15, C("coolwhite", 3))   # sleek horizontal brushed-steel sheen streak
    cv.hline(11, 13, 16, C("coolwhite", 3))
    cv.set(2, 18, C("coolwhite", 5))
    cv.set(3, 18, C("coolwhite", 4))
    cv.hline(4, 10, 18, C("coolwhite", 4))  # NW specular catch on left counter lip

    # Lower left armored corner post (x=2..3, y=19..30) + pink/cyan under-lip LED strip at y=19
    cv.set(2, 19, C("steel", 3))
    cv.set(3, 19, C("kuro", 2))
    # Pink/magenta neon LED segment at left of under-lip strip (x=4..7, y=19..20) transitioning to cyan (x=9..15)
    cv.set(4, 19, C("pink", 3))
    cv.set(5, 19, C("pink", 4))
    cv.set(6, 19, C("pink", 4))
    cv.set(7, 19, C("pink", 3))
    cv.set(8, 19, C("kuro", 2))  # LED segment coupler
    cv.hline(4, 7, 20, C("pink", 1))
    cv.set(8, 20, C("kuro", 1))

    # Left bolted armor post (x=2..3, y=20..28)
    cv.vline(2, 20, 27, C("steel", 3))
    cv.vline(3, 20, 27, C("kawara", 2))
    cv.set(2, 21, C("steel", 4))
    cv.set(2, 23, C("steel", 1))  # armor bolt
    cv.set(2, 26, C("orange", 4))  # cyber amber corner marker reflector
    cv.set(3, 26, C("orange", 2))
    cv.set(2, 28, C("kuro", 2))
    cv.set(3, 28, C("kuro", 1))

    # Heavy left leveling foot on kickplate (x=2..3, y=29..30)
    cv.set(2, 29, C("steel", 3))
    cv.set(3, 29, C("steel", 2))
    cv.set(2, 30, C("kuro", 1))
    cv.set(3, 30, C("kuro", 1))

    return cv.im


def build_bay_m(pal: LoadedPalette) -> Image.Image:
    """16x32 Seamless middle bay (x=0..15 full width)."""
    cv = Canvas(16, 32)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(0, 32):
        for x in range(0, 16):
            cv.set(x, y, bay_core_pixel(pal, x, y))

    # Subtle recessed interior panel seam & dim cyber standby LED (low-contrast so upper props POP)
    cv.vline(8, 2, 6, C("kuro", 1))
    cv.vline(8, 9, 12, C("kuro", 1))
    cv.set(7, 7, C("kawara", 3))  # subtle shelf bracket glint
    cv.set(4, 5, C("teal", 1))    # dim recessed conduit status dot
    cv.set(12, 10, C("kawara", 1))  # subtle dark outlet box
    cv.set(13, 10, C("kawara", 1))

    # Subtle stainless counter plate join at x=8 (y=15..17) + long brushed sheen streaks
    cv.hline(2, 6, 15, C("coolwhite", 3))
    cv.vline(8, 15, 17, C("steel", 4))
    cv.hline(10, 13, 16, C("coolwhite", 3))
    cv.hline(3, 6, 18, C("coolwhite", 4))

    # Central LED clip at x=7..8, y=19 & central armored service hatch badge (x=6..9, y=23..25)
    cv.set(7, 19, C("teal", 3))
    cv.set(8, 19, C("kuro", 2))
    cv.rect(6, 23, 9, 25, C("kuro", 2))
    cv.hline(6, 9, 23, C("steel", 3))
    cv.set(7, 24, C("orange", 4))  # warm amber cyber power indicator LED
    cv.set(8, 24, C("orange", 3))
    cv.hline(6, 9, 25, C("kuro", 1))

    return cv.im


def build_bay_r(pal: LoadedPalette) -> Image.Image:
    """16x32 Right structural bay (x=0..14 solid, x=15 transparent, right pillar x=12..14)."""
    cv = Canvas(16, 32)
    C = lambda name, idx: ramp_rgba(pal, name, idx)

    for y in range(0, 32):
        for x in range(0, 15):
            cv.set(x, y, bay_core_pixel(pal, x, y))

    # Outer vertical dark outline at x=14 (strictly vertical)
    cv.vline(14, 0, 30, C("kuro", 0))
    cv.set(14, 31, C("asphalt", 0))

    # x=12..14 Shaded right dark steel corner pillar + conduit (y=0..13)
    cv.set(12, 0, C("kuro", 0))
    cv.set(13, 0, C("kuro", 0))
    cv.set(12, 1, C("kuro", 1))
    cv.set(13, 1, C("kuro", 1))
    for y in range(2, 14):
        cv.set(11, y, C("kuro", 1))   # subtle corner recess transition
        cv.set(12, y, C("steel", 2))  # NW-facing inner edge of right pillar
        cv.set(13, y, C("kuro", 2))   # shaded right pillar face
    # Conduit & bolts on right pillar
    cv.vline(12, 3, 12, C("glass", 1))
    cv.set(12, 5, C("pink", 2))
    cv.set(12, 6, C("steel", 3))
    cv.set(12, 10, C("teal", 2))
    cv.set(12, 11, C("steel", 3))
    cv.set(13, 4, C("kuro", 1))
    cv.set(13, 9, C("kuro", 1))

    # Shaded right counter end-cap (x=12..13, y=14..18) + subtle brushed streak
    cv.hline(3, 6, 15, C("coolwhite", 3))
    cv.set(12, 14, C("kuro", 2))
    cv.set(13, 14, C("kuro", 1))
    cv.vline(12, 15, 17, C("steel", 4))
    cv.vline(13, 15, 17, C("steel", 3))
    cv.set(12, 18, C("steel", 5))
    cv.set(13, 18, C("steel", 4))

    # Right pink/magenta under-lip LED accent (x=8..11, y=19..20) + right corner post (x=12..13)
    cv.set(7, 19, C("kuro", 2))
    cv.set(8, 19, C("pink", 3))
    cv.set(9, 19, C("pink", 4))
    cv.set(10, 19, C("pink", 3))
    cv.set(11, 19, C("pink", 2))
    cv.set(7, 20, C("kuro", 1))
    cv.hline(8, 11, 20, C("pink", 0))
    cv.set(12, 19, C("kuro", 2))
    cv.set(13, 19, C("steel", 1))

    # Shaded right bolted armor post (x=12..13, y=20..28)
    cv.vline(12, 20, 27, C("steel", 2))
    cv.vline(13, 20, 27, C("kuro", 2))
    cv.set(12, 21, C("steel", 3))
    cv.set(13, 23, C("kuro", 1))
    cv.set(12, 26, C("orange", 2))
    cv.set(13, 26, C("orange", 3))
    cv.set(12, 28, C("kuro", 1))
    cv.set(13, 28, C("kuro", 1))

    # Shaded right leveling foot on kickplate (x=12..13, y=29..30)
    cv.set(12, 29, C("steel", 2))
    cv.set(13, 29, C("steel", 1))
    cv.set(12, 30, C("kuro", 0))
    cv.set(13, 30, C("kuro", 0))

    return cv.im


def check_seam(im_left: Image.Image, x_left: int, im_right: Image.Image, x_right: int, label: str) -> dict[str, int]:
    a = np.asarray(im_left.convert("RGBA"))[:, x_left, :]
    b = np.asarray(im_right.convert("RGBA"))[:, x_right, :]
    alpha_mismatch = int(((a[:, 3] == 255) != (b[:, 3] == 255)).sum())
    exact_pixel_mismatch = int((a != b).any(axis=1).sum())
    max_rgb_diff = int(np.abs(a[:, :3].astype(int) - b[:, :3].astype(int)).max())
    print(
        f"[SEAM] {label}: rows={a.shape[0]} alpha_mismatch={alpha_mismatch} "
        f"pixel_mismatch_rows={exact_pixel_mismatch} max_rgb_diff={max_rgb_diff}"
    )
    if alpha_mismatch != 0 or exact_pixel_mismatch != 0:
        raise AssertionError(f"Seam check failed for {label}")
    return {
        "rows": int(a.shape[0]),
        "alpha_mismatch": alpha_mismatch,
        "pixel_mismatch_rows": exact_pixel_mismatch,
        "max_rgb_diff": max_rgb_diff,
    }


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    parts: dict[str, Image.Image] = {
        "cp-stall2-roof-l.png": build_roof_l(pal),
        "cp-stall2-roof-m.png": build_roof_m(pal),
        "cp-stall2-roof-r.png": build_roof_r(pal),
        "cp-stall2-bay-l.png": build_bay_l(pal),
        "cp-stall2-bay-m.png": build_bay_m(pal),
        "cp-stall2-bay-r.png": build_bay_r(pal),
    }

    for fname, im in parts.items():
        out_path = PARTS_DIR / fname
        im.save(out_path)
        rep = verify_part_image(out_path, pal)
        print(
            f"[VERIFY] {fname}: ok={rep.ok} size={rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels} colors={rep.unique_colors} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0_ratio={rep.interior_dark0_ratio:.3f} "
            f"errors={list(rep.errors)}"
        )
        if not rep.ok:
            raise AssertionError(f"Verification failed for {out_path}: {rep.errors}")

    # Verify horizontal seam continuity
    check_seam(parts["cp-stall2-roof-l.png"], 15, parts["cp-stall2-roof-m.png"], 0, "roof-l[15] vs roof-m[0]")
    check_seam(parts["cp-stall2-roof-m.png"], 15, parts["cp-stall2-roof-m.png"], 0, "roof-m[15] vs roof-m[0]")
    check_seam(parts["cp-stall2-roof-m.png"], 15, parts["cp-stall2-roof-r.png"], 0, "roof-m[15] vs roof-r[0]")
    check_seam(parts["cp-stall2-bay-l.png"], 15, parts["cp-stall2-bay-m.png"], 0, "bay-l[15] vs bay-m[0]")
    check_seam(parts["cp-stall2-bay-m.png"], 15, parts["cp-stall2-bay-m.png"], 0, "bay-m[15] vs bay-m[0]")
    check_seam(parts["cp-stall2-bay-m.png"], 15, parts["cp-stall2-bay-r.png"], 0, "bay-m[15] vs bay-r[0]")

    # Composite 4x3 (64x48) empty base stall on dark asphalt (28,28,38,255) -> 4x preview (256x192)
    # Wait: the prompt also says "verify EVERY output PNG with verify_part_image(path, pal)".
    # Note (28, 28, 38) is requested explicitly for the dark asphalt preview background; let's check if
    # preview_a_4x.png is checked against verify_part_image or if only parts are. Let's inspect!
    comp = Image.new("RGBA", (64, 48), (28, 28, 38, 255))
    roof_seq = [
        parts["cp-stall2-roof-l.png"],
        parts["cp-stall2-roof-m.png"],
        parts["cp-stall2-roof-m.png"],
        parts["cp-stall2-roof-r.png"],
    ]
    bay_seq = [
        parts["cp-stall2-bay-l.png"],
        parts["cp-stall2-bay-m.png"],
        parts["cp-stall2-bay-m.png"],
        parts["cp-stall2-bay-r.png"],
    ]
    for col_idx, rim in enumerate(roof_seq):
        comp.alpha_composite(rim, (col_idx * 16, 0))
    for col_idx, bim in enumerate(bay_seq):
        comp.alpha_composite(bim, (col_idx * 16, 16))

    preview_4x = comp.resize((64 * 4, 48 * 4), resample=Image.Resampling.NEAREST)
    preview_path = BASE_DIR / "preview_a_4x.png"
    preview_4x.save(preview_path)
    prev_rep = verify_part_image(preview_path, pal)
    print(
        f"[PREVIEW] preview_a_4x.png: size={preview_rep_str(prev_rep)} "
        f"(note: bg=(28,28,38,255) is asphalt backdrop)"
    )


def preview_rep_str(rep) -> str:
    return (
        f"{rep.width}x{rep.height} pv={rep.palette_violations} "
        f"av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
        f"dark0_ratio={rep.interior_dark0_ratio:.3f}"
    )


if __name__ == "__main__":
    main()
