#!/usr/bin/env python3
"""Strict 1-Pass Type C Orthographic 3/4 Vertical Sedan Chassis Generator (W/D: Front & Back).

Generates:
  - after/mc-veh-car-front-a.png (48x48, 3x3 tiles, South-facing front)
  - after/mc-veh-car-front-a_4x.png (192x192)
  - after/mc-veh-car-back-a.png (48x48, 3x3 tiles, North-facing rear)
  - after/mc-veh-car-back-a_4x.png (192x192)

Exports clean callable functions:
  - draw_car_front(paint=None, variant="a") -> Image.Image
  - draw_car_back(paint=None, variant="a") -> Image.Image

Verifies pv==0, av==0, pure_black==0 against fable-city.json via objectgen_v2.palette.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Mapping

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/c68b3411-c74f-4228-9fc4-72252a106bff/"
    "scratch/pilot_type_c/after"
)

ColorRGBA = tuple[int, int, int, int]
PAINT_KEYS = ("outline", "deep", "dark", "mid", "light", "bright", "spec")


def load_ramps(path: Path = PALETTE_PATH) -> dict[str, list[ColorRGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[ColorRGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


RAMPS = load_ramps(PALETTE_PATH)

# Default cool-silver / slate paint ramp matching approved horizontal mc-veh-sedan-a.png
DEFAULT_SILVER_PAINT: dict[str, ColorRGBA] = {
    "outline": RAMPS["kawara"][0],    # #1b1a33 crisp outer chassis contour
    "deep": RAMPS["kawara"][2],       # #3b4263 recessed seams, sunroof bezel, lower valence
    "dark": RAMPS["kawara"][4],       # #6a7592 shaded vertical fascia / east cheek
    "mid": RAMPS["kawara"][5],        # #8a94a8 main vertical front/rear bumper & pillars
    "light": RAMPS["coolwhite"][3],   # #c4cad6 top-plane east falloff & sculpted creases
    "bright": RAMPS["coolwhite"][4],  # #dde2e8 sunlit horizontal roof, hood & trunk plane
    "spec": RAMPS["coolwhite"][5],    # #eef2f2 NW crown & crisp horizontal south eave lips
}

# Built-in 7-color fable-city presets when caller passes variant="a".."g" with paint=None
VARIANT_PAINT_PRESETS: dict[str, dict[str, ColorRGBA]] = {
    "a": DEFAULT_SILVER_PAINT,
    "b": {  # Pearl white
        "outline": RAMPS["kawara"][0],
        "deep": RAMPS["white"][0],
        "dark": RAMPS["white"][1],
        "mid": RAMPS["white"][2],
        "light": RAMPS["white"][4],
        "bright": RAMPS["white"][5],
        "spec": RAMPS["white"][6],
    },
    "c": {  # Obsidian / charcoal black
        "outline": RAMPS["kuro"][0],
        "deep": RAMPS["kuro"][1],
        "dark": RAMPS["kuro"][2],
        "mid": RAMPS["kuro"][3],
        "light": RAMPS["kuro"][4],
        "bright": RAMPS["kuro"][5],
        "spec": RAMPS["kuro"][6],
    },
    "d": {  # Cobalt blue
        "outline": RAMPS["blue"][0],
        "deep": RAMPS["blue"][1],
        "dark": RAMPS["blue"][2],
        "mid": RAMPS["blue"][3],
        "light": RAMPS["blue"][4],
        "bright": RAMPS["blue"][5],
        "spec": RAMPS["coolwhite"][5],
    },
    "e": {  # Crimson red
        "outline": RAMPS["red"][0],
        "deep": RAMPS["red"][1],
        "dark": RAMPS["red"][2],
        "mid": RAMPS["red"][3],
        "light": RAMPS["red"][4],
        "bright": RAMPS["red"][5],
        "spec": RAMPS["aka"][7],
    },
    "f": {  # Korean taxi amber-orange
        "outline": RAMPS["orange"][0],
        "deep": RAMPS["orange"][1],
        "dark": RAMPS["orange"][2],
        "mid": RAMPS["orange"][3],
        "light": RAMPS["orange"][4],
        "bright": RAMPS["orange"][5],
        "spec": RAMPS["yellow"][5],
    },
    "g": {  # Sage / urban green
        "outline": RAMPS["midori"][0],
        "deep": RAMPS["midori"][2],
        "dark": RAMPS["midori"][3],
        "mid": RAMPS["midori"][4],
        "light": RAMPS["midori"][5],
        "bright": RAMPS["midori"][6],
        "spec": RAMPS["midori"][7],
    },
}


def _to_rgba(val: Any) -> ColorRGBA:
    if isinstance(val, str):
        s = val.strip()
        if len(s) == 7 and s.startswith("#"):
            return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
        raise ValueError(f"Invalid hex color {val!r}")
    if isinstance(val, (tuple, list)):
        if len(val) == 4:
            return (int(val[0]), int(val[1]), int(val[2]), int(val[3]))
        if len(val) == 3:
            return (int(val[0]), int(val[1]), int(val[2]), 255)
    raise ValueError(f"Unsupported color specification {val!r}")


def resolve_paint(
    paint: Mapping[str, Any] | None = None,
    variant: str = "a",
) -> dict[str, ColorRGBA]:
    vkey = (variant or "a").strip().lower()
    base = dict(VARIANT_PAINT_PRESETS.get(vkey, DEFAULT_SILVER_PAINT))
    if paint is not None:
        for k in PAINT_KEYS:
            if k in paint and paint[k] is not None:
                base[k] = _to_rgba(paint[k])
    return base


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: ColorRGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: ColorRGBA) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: ColorRGBA) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: ColorRGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)


def _draw_grounded_shadow(cv: Canvas) -> None:
    """Opaque contact shadow (y=36..46) directly below tires & slightly SE."""
    kuro = RAMPS["kuro"]
    navy = RAMPS["navy"]

    # Subtle 1-2px SE cast shadow hugging lower east flank (zero pinholes!)
    cv.vline(38, 36, 43, kuro[0])
    cv.set(37, 40, kuro[0])
    cv.vline(39, 41, 44, kuro[0])
    cv.set(39, 41, navy[0])

    # Main under-bumper & tire contact shadow footprint (y=41..46)
    cv.hline(11, 38, 41, kuro[0])
    cv.hline(10, 39, 42, kuro[0])
    cv.set(10, 42, navy[0])
    cv.hline(10, 39, 43, kuro[0])
    cv.hline(10, 39, 44, kuro[0])
    cv.set(10, 44, navy[0])
    cv.set(39, 44, navy[0])

    cv.hline(11, 38, 45, kuro[0])
    cv.set(11, 45, navy[0])
    cv.set(12, 45, kuro[1])
    cv.set(37, 45, kuro[1])
    cv.set(38, 45, navy[0])

    cv.hline(14, 36, 46, kuro[0])
    cv.set(14, 46, navy[0])
    cv.set(36, 46, navy[0])


def _draw_bottom_tires(cv: Canvas) -> None:
    """Twin tucked bottom tire treads at y=41..43 (left x=11..15, right x=32..36)."""
    kuro = RAMPS["kuro"]
    for tx in (11, 32):
        cv.rect(tx, 41, tx + 4, 43, kuro[0])
        cv.rect(tx + 1, 41, tx + 3, 42, kuro[1])
        # Subtle vertical tire tread highlight groove
        cv.vline(tx + 2, 41, 42, kuro[2])


def _draw_sunroof(cv: Canvas, p: dict[str, ColorRGBA], y0: int, y1: int) -> None:
    """Recessed dark-tinted sunroof inside horizontal roof top (x=16..31)."""
    glass = RAMPS["glass"]
    cv.hline(16, 31, y0, p["deep"])
    cv.hline(16, 31, y1, p["mid"])
    cv.vline(16, y0 + 1, y1 - 1, p["dark"])
    cv.vline(31, y0 + 1, y1 - 1, p["dark"])

    cv.rect(17, y0 + 1, 30, y1 - 1, glass[1])
    cv.hline(17, 30, y0 + 1, glass[0])  # recessed shadow under north rim

    # Crisp diagonal pale-cyan sky reflection across sunroof glass
    span = (y1 - 1) - (y0 + 1)
    for d in range(span + 1):
        gy = (y1 - 1) - d
        cv.set(19 + d, gy, glass[5])
        cv.set(20 + d, gy, glass[3])
        if 24 + d <= 29:
            cv.set(24 + d, gy, glass[2])


def draw_car_front(
    paint: Mapping[str, Any] | None = None,
    variant: str = "a",
) -> Image.Image:
    """48x48 (3x3) South-facing compact urban sedan in Type C Orthographic 3/4 view."""
    p = resolve_paint(paint, variant)
    cv = Canvas(48, 48)

    kuro = RAMPS["kuro"]
    steel = RAMPS["steel"]
    cw = RAMPS["coolwhite"]
    white = RAMPS["white"]
    glass = RAMPS["glass"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]

    # 1. Grounded contact shadow (y=36..46)
    _draw_grounded_shadow(cv)

    # 2. North contour & rear window sliver (y=5..7)
    cv.hline(14, 33, 5, p["outline"])
    cv.set(13, 6, p["outline"])
    cv.set(34, 6, p["outline"])
    # Rear C-pillar corners + dark rear backlight glass sliver
    cv.hline(14, 15, 6, p["mid"])
    cv.hline(16, 31, 6, glass[0])
    cv.hline(18, 22, 6, glass[2])  # subtle rear glass sky edge
    cv.hline(32, 33, 6, p["dark"])

    cv.set(12, 7, p["outline"])
    cv.set(35, 7, p["outline"])
    cv.set(13, 7, p["mid"])
    cv.hline(14, 29, 7, p["bright"])
    cv.hline(30, 33, 7, p["light"])
    cv.set(34, 7, p["dark"])

    # Tiny rear sharkfin antenna nub at north roof centerline (x=23..24, y=4..5)
    cv.set(24, 4, p["outline"])
    cv.set(23, 5, p["outline"])
    cv.set(24, 5, p["deep"])

    # 3. Sunlit horizontal roof crown with recessed dark sunroof (y=8..18)
    # Cabin waist tapers cleanly (x=11..36 = 26px at y=9..20) before flaring to x=10..37 (28px)
    cv.set(12, 8, p["outline"])
    cv.set(35, 8, p["outline"])
    cv.set(13, 8, p["light"])
    cv.hline(14, 29, 8, p["spec"])
    cv.hline(30, 33, 8, p["bright"])
    cv.set(34, 8, p["mid"])

    for y in range(9, 19):
        cv.set(11, y, p["outline"])
        cv.set(36, y, p["outline"])
        # 1px door shoulder / beltline peeking outside roof drip-rail (authentic tumblehome)
        cv.set(12, y, p["light"] if y < 16 else p["mid"])
        cv.set(35, y, p["dark"])
        # Roof drip-rail channel
        cv.set(13, y, p["mid"] if y in (9, 17) else p["light"])
        cv.set(34, y, p["dark"] if y == 17 else p["mid"])
        # Horizontal sunlit roof sheet metal (x=14..33)
        cv.hline(14, 29, y, p["bright"])
        cv.hline(30, 33, y, p["light"])

    # NW sunlit specular sheen on roof plane
    cv.hline(14, 23, 9, p["spec"])
    cv.hline(14, 18, 10, p["spec"])
    # Transverse roof header seam at y=17 + crisp bright south roof eave at y=18
    cv.hline(14, 29, 17, p["light"])
    cv.hline(30, 33, 17, p["mid"])
    cv.hline(13, 30, 18, p["spec"])
    cv.hline(31, 34, 18, p["bright"])

    # Recessed dark-tinted sunroof (x=16..31, y=10..15)
    _draw_sunroof(cv, p, 10, 15)

    # 4. Sloped dark-tinted front windshield + A-pillars + protruding side mirrors (y=19..25)
    for y in range(19, 26):
        x_out_l = 11 if y <= 20 else 10
        x_out_r = 36 if y <= 20 else 37
        cv.set(x_out_l, y, p["outline"])
        cv.set(x_out_r, y, p["outline"])

        # Fender shoulder outside A-pillar
        if y >= 21:
            cv.set(11, y, p["bright"] if y >= 23 else p["light"])
            cv.set(36, y, p["dark"])

        # Sloped A-pillars widening toward hood corners
        ap_l = 13 if y <= 21 else 12
        ap_r = 34 if y <= 21 else 35
        cv.set(ap_l, y, p["spec"] if y <= 23 else p["bright"])
        if ap_l > 12:
            cv.set(12, y, p["mid"])
        cv.set(ap_r, y, p["light"] if y <= 22 else p["mid"])
        if ap_r < 35:
            cv.set(35, y, p["dark"])

        # Dark-tinted front windshield glass fill
        g_col = glass[0] if y in (19, 24) else (glass[2] if y <= 21 else glass[1])
        cv.hline(ap_l + 1, ap_r - 1, y, g_col)

    # Interior rear-view mirror at top center of windshield (x=23..24, y=19..20)
    cv.hline(23, 24, 19, kuro[1])
    cv.hline(23, 24, 20, steel[2])

    # Subtle LHD driver steering-wheel rim silhouette on right half of lower cabin (x=27..30, y=23)
    cv.hline(27, 30, 23, kuro[2])
    cv.hline(27, 30, 24, kuro[1])

    # Signature twin 45-degree pale-cyan sky reflection bands across front windshield
    for d in range(5):
        wy = 24 - d
        # Primary wide left-center reflection band
        cv.set(15 + d, wy, glass[6] if d in (1, 2, 3) else glass[5])
        cv.set(16 + d, wy, glass[5] if d in (1, 2) else glass[4])
        cv.set(17 + d, wy, glass[3])
        # Secondary narrower right-center reflection streak
        cv.set(22 + d, wy, glass[5] if d in (1, 2, 3) else glass[4])
        cv.set(23 + d, wy, glass[3])

    # Dark wiper cowl & twin wiper blades at base of windshield (y=25)
    cv.hline(13, 34, 25, kuro[1])
    cv.hline(15, 21, 25, kuro[0])
    cv.set(18, 24, kuro[1])
    cv.hline(25, 31, 25, kuro[0])
    cv.set(28, 24, kuro[1])

    # Protruding 2px side-view mirrors at x=8..9 and x=38..39 (y=22..24)
    cv.hline(8, 9, 22, p["outline"])
    cv.set(8, 23, p["outline"])
    cv.set(9, 23, p["spec"])
    cv.set(10, 23, p["mid"])  # left mirror stalk into A-pillar base
    cv.set(8, 24, p["outline"])
    cv.set(9, 24, kuro[1])

    cv.hline(38, 39, 22, p["outline"])
    cv.set(37, 23, p["dark"])  # right mirror stalk
    cv.set(38, 23, p["mid"])
    cv.set(39, 23, p["outline"])
    cv.set(38, 24, kuro[1])
    cv.set(39, 24, p["outline"])

    # 5. Bright sunlit horizontal hood with sculpted aerodynamic crease lines (y=26..32, x=10..37)
    for y in range(26, 33):
        cv.set(10, y, p["outline"])
        cv.set(37, y, p["outline"])
        cv.set(11, y, p["spec"] if y >= 28 else p["bright"])
        cv.hline(12, 30, y, p["bright"])
        cv.hline(31, 35, y, p["light"])
        cv.set(36, y, p["mid"])

    # Broad NW sunlit hood crown highlight patch
    cv.rect(12, 27, 23, 29, p["spec"])
    cv.hline(13, 25, 30, p["spec"])

    # Converging sculpted hood character creases (left & right power-dome lines)
    for dy, lx, rx in ((27, 15, 32), (28, 15, 32), (29, 16, 31), (30, 16, 31), (31, 17, 30)):
        cv.set(lx, dy, p["light"])
        cv.set(rx, dy, p["mid"])

    # Crisp horizontal south hood leading-edge highlight (y=32) separating top plane from front face
    cv.set(11, 32, p["light"])
    cv.hline(12, 30, 32, p["spec"])
    cv.hline(31, 35, 32, p["bright"])
    cv.set(36, 32, p["mid"])
    # Subtle hood nose emblem above grille
    cv.hline(23, 24, 31, cw[5])

    # 6. Shaded vertical south-facing front fascia (y=33..40, x=10..37)
    for y in range(33, 40):
        cv.set(10, y, p["outline"])
        cv.set(37, y, p["outline"])
        # Vertical plane shaded clearly darker than sunlit hood top!
        cv.hline(11, 28, y, p["mid"] if y <= 37 else p["dark"])
        cv.hline(29, 36, y, p["dark"] if y <= 37 else p["deep"])

    # Twin wrap-around projector headlamps + amber turn corners (y=33..35)
    # Left headlamp (x=11..16)
    cv.set(11, 33, orange[4])
    cv.set(11, 34, orange[3])
    cv.hline(12, 15, 33, white[6])
    cv.set(16, 33, kuro[2])
    cv.hline(12, 14, 34, white[6])
    cv.set(15, 34, glass[6])
    cv.set(16, 34, glass[4])
    cv.hline(11, 15, 35, glass[5])
    cv.set(16, 35, p["deep"])

    # Right headlamp (x=31..36)
    cv.set(36, 33, orange[4])
    cv.set(36, 34, orange[3])
    cv.set(31, 33, kuro[2])
    cv.set(32, 33, glass[6])
    cv.hline(33, 35, 33, white[6])
    cv.set(31, 34, glass[4])
    cv.set(32, 34, glass[6])
    cv.hline(33, 35, 34, white[6])
    cv.set(31, 35, p["deep"])
    cv.hline(32, 36, 35, glass[5])

    # Wide horizontal dark radiator grille (x=17..30, y=33..36)
    cv.hline(17, 26, 33, p["dark"])
    cv.hline(27, 30, 33, p["deep"])
    cv.hline(17, 30, 34, kuro[1])
    cv.hline(17, 30, 35, kuro[1])
    cv.hline(18, 29, 35, steel[3])  # crisp horizontal gunmetal/chrome grille slat
    cv.hline(17, 30, 36, kuro[0])
    cv.set(17, 36, p["deep"])
    cv.set(30, 36, p["deep"])
    # Central chrome grille badge (x=23..24, y=33..34)
    cv.hline(23, 24, 33, cw[5])
    cv.hline(23, 24, 34, steel[5])

    # Sculpted bumper upper light-catching shelf flanking grille (y=36)
    cv.hline(11, 16, 36, p["light"])
    cv.hline(31, 36, 36, p["mid"])

    # White Korean front license plate bar (x=19..28, y=37..38)
    cv.hline(19, 28, 37, white[6])
    cv.hline(19, 28, 38, cw[4])
    for dx in (21, 23, 25, 27):
        cv.set(dx, 38, steel[2])  # crisp license number glyph dots

    # Lower side fog-lamp pockets (x=12..15 & x=32..35, y=38..39)
    cv.rect(12, 38, 15, 39, kuro[1])
    cv.set(13, 38, yellow[5])
    cv.set(14, 38, yellow[4])
    cv.rect(32, 38, 35, 39, kuro[0])
    cv.set(33, 38, yellow[4])
    cv.set(34, 38, yellow[5])

    # Dark lower air dam & chin valence (y=39..40)
    cv.hline(17, 30, 39, kuro[0])
    cv.set(11, 40, p["outline"])
    cv.hline(12, 16, 40, p["deep"])
    cv.hline(17, 30, 40, steel[2])  # lower chin splitter trim
    cv.hline(31, 35, 40, p["deep"])
    cv.set(36, 40, p["outline"])

    # 7. Twin front tire bottoms (y=41..43)
    _draw_bottom_tires(cv)

    return cv.im


def draw_car_back(
    paint: Mapping[str, Any] | None = None,
    variant: str = "a",
) -> Image.Image:
    """48x48 (3x3) North-facing rear compact urban sedan in Type C Orthographic 3/4 view."""
    p = resolve_paint(paint, variant)
    cv = Canvas(48, 48)

    kuro = RAMPS["kuro"]
    steel = RAMPS["steel"]
    cw = RAMPS["coolwhite"]
    white = RAMPS["white"]
    glass = RAMPS["glass"]
    red = RAMPS["red"]
    orange = RAMPS["orange"]

    # 1. Grounded contact shadow (y=36..46)
    _draw_grounded_shadow(cv)

    # 2. Far-north front hood hint & front windshield upper edge (y=5..7)
    cv.hline(14, 33, 5, p["outline"])
    cv.set(13, 6, p["outline"])
    cv.set(34, 6, p["outline"])
    # Sunlit front hood nose sliver visible beyond the cabin
    cv.hline(14, 28, 6, p["bright"])
    cv.hline(29, 33, 6, p["light"])

    cv.set(12, 7, p["outline"])
    cv.set(35, 7, p["outline"])
    cv.set(13, 7, p["mid"])
    # Foreshortened front windshield top edge sliver
    cv.hline(14, 33, 7, glass[1])
    cv.hline(16, 22, 7, glass[3])
    cv.set(34, 7, p["dark"])

    # 3. Sunlit horizontal roof with sunroof & rear sharkfin antenna (y=8..18)
    cv.set(12, 8, p["outline"])
    cv.set(35, 8, p["outline"])
    cv.set(13, 8, p["light"])
    cv.hline(14, 29, 8, p["spec"])
    cv.hline(30, 33, 8, p["bright"])
    cv.set(34, 8, p["mid"])

    for y in range(9, 19):
        cv.set(11, y, p["outline"])
        cv.set(36, y, p["outline"])
        # 1px side door shoulder outside roof drip-rail
        cv.set(12, y, p["light"] if y < 16 else p["mid"])
        cv.set(35, y, p["dark"])
        # Roof drip-rail channel
        cv.set(13, y, p["mid"] if y == 17 else p["light"])
        cv.set(34, y, p["dark"] if y == 17 else p["mid"])
        # Sunlit horizontal roof top plane
        cv.hline(14, 29, y, p["bright"])
        cv.hline(30, 33, y, p["light"])

    cv.hline(14, 23, 9, p["spec"])
    cv.hline(14, 29, 17, p["light"])
    cv.hline(30, 33, 17, p["mid"])
    # Crisp bright south roof header eave above rear backlight (y=18)
    cv.hline(13, 30, 18, p["spec"])
    cv.hline(31, 34, 18, p["bright"])

    # Recessed dark-tinted sunroof over front-mid cabin (x=16..31, y=9..14)
    _draw_sunroof(cv, p, 9, 14)

    # Prominent rear sharkfin antenna centered ahead of rear glass (x=23..25, y=15..17)
    cv.set(23, 15, p["spec"])
    cv.set(24, 15, p["dark"])
    cv.set(23, 16, p["bright"])
    cv.set(24, 16, p["deep"])
    cv.set(23, 17, p["mid"])
    cv.set(24, 17, p["outline"])
    cv.set(25, 17, p["mid"])  # tiny SE cast shadow of sharkfin on roof

    # Protruding 2px side-view mirrors at front-door A-pillar zone (x=8..10 & x=37..39, y=10..12)
    # Facing north -> rear-facing mirror glass glints toward south camera, anchored by sturdy gusset!
    cv.hline(8, 10, 10, p["outline"])
    cv.set(8, 11, p["outline"])
    cv.set(9, 11, glass[5])  # reflective mirror face
    cv.set(10, 11, p["mid"])
    cv.hline(8, 9, 12, p["outline"])
    cv.set(10, 12, kuro[1])

    cv.hline(37, 39, 10, p["outline"])
    cv.set(37, 11, p["dark"])
    cv.set(38, 11, glass[4])  # reflective mirror face
    cv.set(39, 11, p["outline"])
    cv.set(37, 12, kuro[1])
    cv.hline(38, 39, 12, p["outline"])

    # 4. Sloped dark-tinted rear backlight glass + red 3rd brake-light strip + C-pillars (y=19..25)
    for y in range(19, 26):
        x_out_l = 11 if y <= 20 else 10
        x_out_r = 36 if y <= 20 else 37
        cv.set(x_out_l, y, p["outline"])
        cv.set(x_out_r, y, p["outline"])

        if y >= 21:
            cv.set(11, y, p["bright"] if y >= 23 else p["light"])
            cv.set(36, y, p["dark"])

        # Broader sedan C-pillars flanking rear glass
        cp_l = 13 if y <= 22 else 12
        cp_r = 34 if y <= 22 else 35
        cv.set(cp_l, y, p["spec"] if y <= 23 else p["bright"])
        if cp_l == 13 and y >= 21:
            cv.set(12, y, p["light"])
        elif cp_l == 13:
            cv.set(12, y, p["mid"])
        cv.set(cp_r, y, p["light"] if y <= 22 else p["mid"])
        if cp_r == 34:
            cv.set(35, y, p["dark"])

        # Dark-tinted rear glass with subtle horizontal defroster banding
        g_col = glass[0] if y in (19, 25) else (glass[2] if y in (20, 22) else glass[1])
        cv.hline(cp_l + 1, cp_r - 1, y, g_col)

    # High-mounted red third brake-light center strip (CHMSL) at top of rear glass (x=21..26, y=19)
    cv.set(21, 19, red[2])
    cv.hline(22, 25, 19, red[4])
    cv.hline(23, 24, 19, red[5])
    cv.set(26, 19, red[2])

    # Crisp diagonal pale-cyan sky reflections across rear glass
    for d in range(5):
        wy = 24 - d
        cv.set(15 + d, wy, glass[6] if d in (1, 2) else glass[5])
        cv.set(16 + d, wy, glass[4])
        cv.set(24 + d, wy, glass[5] if d in (1, 2) else glass[3])

    # Lower rear glass rubber seal / parcel shelf line (y=25)
    cv.hline(13, 34, 25, kuro[1])

    # 5. Bright sunlit horizontal trunk lid deck with subtle integrated spoiler lip (y=26..32)
    for y in range(26, 33):
        cv.set(10, y, p["outline"])
        cv.set(37, y, p["outline"])
        cv.set(11, y, p["spec"] if y >= 28 else p["bright"])
        cv.hline(12, 30, y, p["bright"])
        cv.hline(31, 35, y, p["light"])
        cv.set(36, y, p["mid"])

    # Sunlit NW trunk crown sheen
    cv.rect(12, 26, 23, 29, p["spec"])

    # Crisp trunk-lid vertical panel shutlines inside rear quarter fenders (x=14 & x=33, y=26..31)
    cv.vline(14, 26, 31, p["light"])
    cv.vline(33, 26, 31, p["mid"])

    # Subtle concave crease at y=31 + crisp upturned ducktail spoiler lip highlight at y=32
    cv.hline(14, 30, 31, p["light"])
    cv.hline(31, 34, 31, p["mid"])
    cv.set(11, 32, p["light"])
    cv.hline(12, 30, 32, p["spec"])
    cv.hline(31, 35, 32, p["bright"])
    cv.set(36, 32, p["mid"])

    # 6. Shaded vertical south-facing rear fascia (y=33..40, x=10..37)
    for y in range(33, 40):
        cv.set(10, y, p["outline"])
        cv.set(37, y, p["outline"])
        cv.hline(11, 28, y, p["mid"] if y <= 37 else p["dark"])
        cv.hline(29, 36, y, p["dark"] if y <= 37 else p["deep"])

    # Bold crimson-red & amber wrap-around LED taillights (y=33..35)
    # Left taillight cluster (x=11..18, y=33..35)
    cv.set(11, 33, red[2])
    cv.hline(12, 15, 33, red[4])
    cv.hline(16, 18, 33, red[3])
    cv.hline(11, 12, 34, orange[4])  # outer amber turn indicator
    cv.hline(13, 15, 34, red[5])     # glowing ruby brake core
    cv.hline(16, 18, 34, white[6])   # crisp inner white reverse lamp bar
    cv.hline(11, 17, 35, red[2])
    cv.set(18, 35, red[1])

    # Right taillight cluster (x=29..36, y=33..35)
    cv.hline(29, 31, 33, red[3])
    cv.hline(32, 35, 33, red[4])
    cv.set(36, 33, red[2])
    cv.hline(29, 31, 34, cw[4])      # inner white reverse lamp bar (slightly shaded east)
    cv.hline(32, 34, 34, red[4])     # glowing ruby brake core
    cv.set(35, 34, orange[4])        # outer amber turn indicator
    cv.set(36, 34, orange[3])
    cv.set(29, 35, red[1])
    cv.hline(30, 36, 35, red[2])

    # Center tailgate panel, emblem & recessed white Korean license plate (x=19..28, y=33..36)
    cv.hline(19, 28, 33, p["dark"])
    cv.hline(23, 24, 33, cw[5])      # central chrome trunk badge
    cv.hline(19, 28, 34, p["deep"])  # recessed tailgate plate overhang shadow
    cv.hline(19, 28, 35, white[6])
    cv.hline(19, 28, 36, cw[4])
    for dx in (21, 23, 25, 27):
        cv.set(dx, 36, steel[2])     # license number glyph dots

    # Sculpted rear bumper upper light-catching shelf flanking plate recess (y=36)
    cv.hline(11, 18, 36, p["light"])
    cv.hline(29, 36, 36, p["mid"])

    # Full-width sculpted rear bumper face (y=37..38)
    cv.hline(11, 28, 37, p["mid"])
    cv.hline(29, 36, 37, p["dark"])
    cv.hline(11, 26, 38, p["mid"])
    cv.hline(27, 36, 38, p["dark"])

    # Slim red rear bumper corner reflectors + dark lower sport diffuser (y=39..40)
    cv.hline(12, 14, 39, red[3])
    cv.hline(33, 35, 39, red[2])
    cv.hline(16, 31, 39, kuro[1])

    cv.set(11, 40, p["outline"])
    cv.hline(12, 15, 40, p["deep"])
    cv.hline(16, 31, 40, kuro[0])
    for fx in (19, 23, 27):
        cv.set(fx, 40, steel[1])     # subtle diffuser fins
    # Tiny twin/oval chrome exhaust tip tucked in right diffuser cutout (x=29..31, y=40)
    cv.set(29, 40, cw[5])
    cv.set(30, 40, kuro[1])
    cv.set(31, 40, steel[4])
    cv.hline(32, 35, 40, p["deep"])
    cv.set(36, 40, p["outline"])

    # 7. Twin rear tire bottoms (y=41..43)
    _draw_bottom_tires(cv)

    return cv.im


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    outputs = [
        ("mc-veh-car-front-a", draw_car_front(paint=None, variant="a")),
        ("mc-veh-car-back-a", draw_car_back(paint=None, variant="a")),
    ]

    all_ok = True
    for stem, im in outputs:
        out_1x = OUT_DIR / f"{stem}.png"
        out_4x = OUT_DIR / f"{stem}_4x.png"
        im.save(out_1x)
        im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST).save(out_4x)

        rep = verify_sprite(
            out_1x,
            allowed_rgb,
            forbid_pure_black=True,
        )
        alpha_bbox = im.getchannel("A").getbbox()
        print(
            f"{stem}.png: size={rep.width}x{rep.height} bbox={alpha_bbox} "
            f"opaque={rep.opaque_pixels} colors={rep.unique_colors} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} "
            f"dl_span={rep.oklab_dl_span:.2f} adj_dl={rep.adj_oklab_dl:.2f} "
            f"sha256={rep.pixel_sha256} ok={rep.ok}"
        )
        if not rep.ok:
            print(f"  ERRORS: {rep.errors}", file=sys.stderr)
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
