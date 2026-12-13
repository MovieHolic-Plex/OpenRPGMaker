#!/usr/bin/env python3
"""Strict 1-Pass Type C Orthographic 3/4 Vehicle Chassis Generator (Wave A).

Generates 2 vehicles in true Type C orthographic 3/4 top-down perspective
(facing right, 100% 0-degree horizontal roof/hood/trunk/beltline/sill edges,
generous sunlit 3/4 top planes, zero diagonal isometric skew):
  1. after/mc-veh-car2-c.png   (80x32, 5x2 tiles) - Sleek sporty fastback/hatchback
  2. after/mc-veh-police-a.png (80x32, 5x2 tiles) - Korean Police Patrol Sedan

Exports callable functions:
  - draw_car2(paint=None, variant="c") -> Image.Image
  - draw_police(variant="a") -> Image.Image

Verifies pv==0, av==0, pure_black==0 against fable-city.json via objectgen_v2.palette.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Mapping

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/c68b3411-c74f-4228-9fc4-72252a106bff/"
    "scratch/pilot_type_c/after"
)

RGBA = tuple[int, int, int, int]
PAINT_KEYS = ("outline", "deep", "dark", "mid", "light", "bright", "spec")


def load_ramps(path: Path = PALETTE_PATH) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


_RAMPS: dict[str, list[RGBA]] | None = None


def _get_ramps() -> dict[str, list[RGBA]]:
    global _RAMPS
    if _RAMPS is None:
        _RAMPS = load_ramps(PALETTE_PATH)
    return _RAMPS


def _to_rgba(val: Any) -> RGBA:
    if isinstance(val, str):
        s = val.strip()
        if s.startswith("#") and len(s) == 7:
            return (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
        raise ValueError(f"Unsupported hex color string: {val!r}")
    if isinstance(val, (tuple, list)):
        if len(val) == 4:
            return (int(val[0]), int(val[1]), int(val[2]), int(val[3]))
        if len(val) == 3:
            return (int(val[0]), int(val[1]), int(val[2]), 255)
    raise ValueError(f"Unsupported paint color format: {val!r}")


def default_car2_paints(R: dict[str, list[RGBA]] | None = None) -> dict[str, dict[str, RGBA]]:
    """Return 7 locked fable-city.json paint ramp presets for car2."""
    R = R or _get_ramps()
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    red = R["red"]
    blue = R["blue"]
    kuro = R["kuro"]
    yellow = R["yellow"]
    teal = R["teal"]
    return {
        "silver": {
            "outline": kawara[1],
            "deep": kawara[2],
            "dark": kawara[3],
            "mid": kawara[4],
            "light": kawara[5],
            "bright": cw[4],
            "spec": cw[5],
        },
        "white": {
            "outline": kawara[1],
            "deep": cw[1],
            "dark": cw[2],
            "mid": cw[3],
            "light": cw[4],
            "bright": white[5],
            "spec": white[6],
        },
        "black": {
            "outline": kuro[0],
            "deep": kuro[1],
            "dark": kuro[2],
            "mid": kuro[3],
            "light": kuro[4],
            "bright": kuro[5],
            "spec": kuro[6],
        },
        "red": {
            "outline": red[0],
            "deep": red[1],
            "dark": red[2],
            "mid": red[3],
            "light": red[4],
            "bright": red[5],
            "spec": white[5],
        },
        "blue": {
            "outline": blue[0],
            "deep": blue[1],
            "dark": blue[2],
            "mid": blue[3],
            "light": blue[4],
            "bright": blue[5],
            "spec": cw[5],
        },
        "yellow": {
            "outline": yellow[0],
            "deep": yellow[1],
            "dark": yellow[2],
            "mid": yellow[3],
            "light": yellow[4],
            "bright": yellow[5],
            "spec": white[6],
        },
        "teal": {
            "outline": teal[0],
            "deep": teal[1],
            "dark": teal[2],
            "mid": teal[3],
            "light": teal[4],
            "bright": teal[5],
            "spec": cw[5],
        },
    }


def _resolve_paint(paint: Mapping[str, Any] | str | None, R: dict[str, list[RGBA]]) -> dict[str, RGBA]:
    presets = default_car2_paints(R)
    base = dict(presets["silver"])
    if paint is None:
        return base
    if isinstance(paint, str):
        if paint in presets:
            return dict(presets[paint])
        raise ValueError(f"Unknown paint preset {paint!r}; expected dict or one of {tuple(presets)}")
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


def _draw_grounded_shadow(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Solid opaque grounded contact shadow (y=25..29, x=10..69) matching Pilot W1 sedan."""
    kuro = R["kuro"]
    navy = R["navy"]
    cv.hline(13, 67, 25, kuro[0])
    cv.hline(11, 68, 26, kuro[0])
    cv.hline(10, 69, 27, kuro[0])
    cv.set(10, 27, navy[0])
    cv.set(69, 27, navy[0])
    cv.hline(12, 68, 28, kuro[0])
    cv.set(12, 28, kuro[1])
    cv.set(68, 28, kuro[1])
    cv.hline(15, 65, 29, kuro[0])
    cv.set(15, 29, navy[0])
    cv.set(16, 29, kuro[1])
    cv.set(64, 29, kuro[1])
    cv.set(65, 29, navy[0])


def _draw_alloy_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    flare_top: RGBA,
    flare_lip: RGBA,
    sport_rim: bool = False,
) -> None:
    """Crisp 9x9 circular alloy wheel centered at (cx, cy=22), touching ground at y=26."""
    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]

    # Sculpted horizontal fender arch flare right above dark wheelhouse
    cv.hline(cx - 3, cx + 3, cy - 6, flare_top)
    cv.hline(cx - 3, cx + 3, cy - 5, flare_lip)

    # Recessed 1px dark wheel arch void
    for dy in range(-4, 1):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 26:
                cv.set(cx + dx, cy + dy, kuro[0])

    # 9x9 circular rubber tire (dx,dy in -4..4, r^2 <= 20 -> touches cy+4 = 26)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 20:
                if dy == 4 or dx == 4:
                    c = kuro[0]
                elif dy <= -2 and dx <= 1:
                    c = kuro[2]  # upper tire rubber sheen
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # 5x5 multi-spoke silver alloy rim
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.set(cx + dx, cy + dy, steel[3] if sport_rim else steel[4])

    if sport_rim:
        # Twin-spoke Y-pattern alloy highlights for sporty fastback
        for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1), (1, 1), (-1, 1)]:
            cv.set(cx + sx, cy + sy, cw[5])
        for sx, sy in [(2, 0), (0, 2), (-1, -2), (1, -2)]:
            cv.set(cx + sx, cy + sy, steel[5])
        cv.set(cx, cy - 1, steel[2])
        cv.set(cx + 1, cy, steel[2])
        cv.set(cx - 1, cy + 2, steel[1])
        cv.set(cx, cy, kuro[1])
    else:
        # Classic 5-spoke patrol alloy rim matching Pilot W1 sedan
        for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1), (0, 1)]:
            cv.set(cx + sx, cy + sy, cw[5])
        for sx, sy in [(1, 1), (2, 0), (0, 2), (-1, 1)]:
            cv.set(cx + sx, cy + sy, steel[5])
        cv.set(cx - 1, cy - 2, steel[2])
        cv.set(cx + 1, cy + 2, steel[2])
        cv.set(cx, cy, steel[1])


def draw_car2(
    paint: Mapping[str, Any] | str | None = None,
    variant: str = "c",
) -> Image.Image:
    """Draw 80x32 (5x2) sleek sporty hatchback/fastback coupe in Type C Ortho 3/4 facing right."""
    R = _get_ramps()
    P = _resolve_paint(paint, R)
    cv = Canvas(80, 32)

    kuro = R["kuro"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    red = R["red"]
    orange = R["orange"]

    # 1. Grounded opaque contact shadow (y=25..29)
    _draw_grounded_shadow(cv, R)

    # 2. Streamlined 3/4 Roof Top (y=5..10, x=20..46) + Left Spoiler Lip & Roof Rail
    # Strictly horizontal north roof outline (y=5)
    spoiler_x0 = 20 if variant != "a" else 22
    cv.hline(spoiler_x0, 45, 5, P["outline"])
    cv.set(46, 6, P["outline"])

    # Sunlit horizontal roof sheet metal (y=6..9)
    cv.hline(23, 45, 6, P["spec"])
    cv.hline(23, 46, 7, P["bright"])
    cv.hline(23, 46, 8, P["bright"])
    cv.hline(23, 46, 9, P["light"])
    # Subtle longitudinal roof rail / aero drip channel at y=9
    cv.hline(24, 44, 9, P["mid"])
    # Strictly horizontal bright south roof eave (y=10)
    cv.hline(22, 46, 10, P["spec"])

    # Integrated left rear roof spoiler lip (x=19..22, y=5..10)
    if variant != "a":
        cv.set(19, 6, P["outline"])
        cv.hline(20, 21, 6, P["spec"])
        cv.hline(20, 21, 7, P["bright"])
        cv.hline(20, 21, 8, P["light"])
        cv.hline(20, 21, 9, P["light"])
        cv.hline(20, 21, 10, P["spec"])
        # Crisp 1px vertical spoiler-to-roof shutline seam
        cv.vline(22, 6, 9, P["mid"])
    else:
        cv.set(21, 6, P["outline"])
        cv.vline(22, 6, 9, P["bright"])

    # Optional panoramic dark glass roof insert for variant="b", or sleek sporty sharkfin on "c"
    if variant == "b":
        cv.rect(30, 7, 41, 8, glass[1])
        cv.hline(30, 41, 7, glass[0])
        cv.set(34, 8, glass[5])
        cv.set(35, 7, glass[5])
        cv.set(36, 7, glass[3])
    else:
        # Low-profile aero sharkfin at rear roof without breaking y=5 outline
        cv.set(25, 4, P["outline"])
        cv.set(24, 5, P["outline"])
        cv.set(25, 5, P["outline"])

    # 3. Sleek Sloping Fastback/Hatchback Rear Glass (x=13..24, y=6..14) + Short Fastback Tail
    # Athletic fastback profile slope on left (0 isometric skew)
    hatch_north = [(19, 6), (18, 7), (17, 7), (16, 8), (15, 9), (14, 10), (13, 11)]
    for gx, gy in hatch_north:
        cv.set(gx, gy, P["outline"])
        cv.vline(gx, gy + 1, 13, glass[1])

    # Fill 3/4 top-visible rear hatch glass plane between north slope and fastback C-pillar
    north_y = {13: 11, 14: 10, 15: 9, 16: 8, 17: 7, 18: 7, 19: 6, 20: 6, 21: 7, 22: 8}
    for gx in range(14, 23):
        y_top = north_y[gx] + 1
        y_bot = min(13, 10 + max(0, 22 - gx))
        if y_top <= y_bot:
            cv.vline(gx, y_top, y_bot, glass[1])
    cv.hline(15, 18, 12, glass[2])
    cv.set(19, 7, glass[0])
    cv.set(18, 8, glass[0])

    # Pale-cyan sky reflection across sloping 3/4 rear hatchback glass
    for gx, gy in [(19, 8), (18, 9), (17, 10), (16, 11)]:
        cv.set(gx, gy, glass[5])
        cv.set(gx + 1, gy, glass[3])
    cv.set(18, 9, glass[6])

    # Sculpted fastback C-pillar separating rear hatch glass from side window (x=19..24, y=10..14)
    for step in range(5):
        px_x = 23 - step
        py = 10 + step
        cv.set(px_x, py, P["spec"])
        cv.set(px_x + 1, py, P["bright"] if step < 3 else P["light"])

    # Short muscular fastback tail lip (x=10..18, y=12..15)
    cv.hline(11, 12, 12, P["outline"])
    cv.hline(13, 15, 12, P["bright"])
    cv.set(10, 13, P["outline"])
    cv.hline(11, 17, 13, P["bright"])
    cv.set(10, 14, P["outline"])
    cv.hline(11, 18, 14, P["light"])
    cv.set(10, 15, P["outline"])
    cv.hline(11, 19, 15, P["spec"])  # horizontal south tail deck highlight

    # 4. Raked Front 3/4 Windshield (x=47..53, y=6..14) + Sunlit Hood Top (x=53..68, y=10..15)
    ws_north = [(47, 6), (48, 7), (49, 8), (50, 9), (51, 10), (52, 10)]
    for wx, wy in ws_north:
        cv.set(wx, wy, P["outline"])
    for wx in range(47, 53):
        y_top = min(10, 6 + (wx - 47)) + 1
        y_bot = min(14, 10 + (wx - 46))
        if y_top <= y_bot:
            cv.vline(wx, y_top, y_bot, glass[1])

    # Diagonal pale-cyan sky reflection on 3/4 front windshield
    for wx, wy in [(48, 8), (49, 9), (50, 10), (51, 11)]:
        cv.set(wx, wy, glass[6])
        if wy + 1 <= 13:
            cv.set(wx, wy + 1, glass[4])

    # Dark wiper cowl at base of windshield (x=52..53)
    cv.vline(53, 11, 14, kuro[1])
    cv.vline(52, 12, 14, kuro[1])

    # Sleek raked A-pillar from roof eave (46,10) down-right to beltline (51,15)
    for step in range(6):
        ax = 46 + step
        ay = 10 + step
        cv.set(ax, ay, P["spec"])
        if step < 5:
            cv.set(ax, ay + 1, P["light"])

    # Generous Sunlit Horizontal 3/4 Hood Top Plane (x=53..68, y=10..15)
    cv.hline(53, 64, 10, P["outline"])  # strictly 0-degree horizontal north hood edge
    cv.hline(54, 64, 11, P["spec"])
    cv.set(65, 11, P["outline"])
    cv.set(66, 11, P["outline"])
    cv.hline(54, 66, 12, P["bright"])
    cv.hline(55, 63, 12, P["spec"])  # sunlit NW hood crown highlight
    cv.set(67, 12, P["outline"])
    cv.hline(54, 67, 13, P["bright"])
    cv.hline(56, 65, 13, P["light"])  # sculpted horizontal power-dome crease
    cv.set(68, 13, P["outline"])
    cv.hline(53, 68, 14, P["light"])
    cv.set(69, 14, P["outline"])
    # Strictly horizontal south hood-fender crest highlight (y=15)
    cv.hline(52, 68, 15, P["spec"])
    cv.set(69, 15, P["outline"])

    # 5. Lower Sporty Greenhouse Side Windows (y=11..14, x=21..49)
    for wy in range(11, 15):
        x_left = 24 - (wy - 11)
        x_right = 45 + (wy - 11)
        base_g = glass[0] if wy <= 12 else (glass[1] if wy == 13 else glass[2])
        cv.hline(x_left, x_right, wy, base_g)

    # Top dark rubber window channel under roof eave (y=11)
    cv.hline(24, 45, 11, kuro[1])
    # Fastback quarter-window bar (x=25) & sporty B-pillar (x=35..36)
    cv.vline(25, 11, 14, kuro[1])
    cv.vline(35, 11, 14, kuro[1])
    cv.vline(36, 11, 14, steel[1])

    # Crisp 45-degree pale-cyan sky glints across side glass
    for d in range(4):
        cv.set(27 + d, 14 - d, glass[5])
        cv.set(28 + d, 14 - d, glass[3])
    for d in range(4):
        cv.set(39 + d, 14 - d, glass[6] if d in (1, 2) else glass[5])
        cv.set(40 + d, 14 - d, glass[4])
    cv.set(43, 14, glass[3])

    # Crisp horizontal lower window beltline molding (y=15, x=20..51)
    cv.hline(20, 51, 15, cw[3])

    # 6. Sculpted Low-Slung Vertical Side Doors & Fenders (y=16..22, x=10..69)
    cv.hline(11, 68, 16, P["light"])  # upper shoulder catchlight below beltline
    cv.hline(11, 68, 17, P["mid"])
    cv.hline(11, 68, 18, P["mid"])
    cv.hline(11, 68, 19, P["dark"])
    cv.hline(27, 51, 19, P["light"])  # sculpted lower door aero light-catcher crease
    cv.hline(11, 68, 20, P["dark"])
    cv.hline(11, 68, 21, P["deep"])
    cv.hline(27, 51, 21, kuro[2])  # sporty dark carbon rocker side-skirt trim
    # Strictly horizontal dark chassis bottom sill (y=22)
    cv.hline(12, 68, 22, P["outline"])
    cv.hline(27, 51, 22, kuro[1])

    # Vertical door shutlines
    cv.vline(25, 16, 20, P["deep"])
    cv.vline(35, 16, 20, P["deep"])
    cv.vline(51, 16, 20, P["deep"])

    # Flush aero door handles (rear & front doors)
    cv.hline(27, 28, 17, P["spec"])
    cv.hline(27, 28, 18, P["deep"])
    cv.hline(38, 40, 17, P["spec"])
    cv.hline(38, 40, 18, P["deep"])

    # Sculpted aero side mirror at front corner of driver window (x=47..49, y=14..16)
    cv.hline(47, 49, 14, P["spec"])
    cv.hline(47, 48, 15, P["mid"])
    cv.set(49, 15, kuro[1])
    cv.set(48, 16, kuro[1])

    # Left edge: slim wrap-around sport LED taillight & rear diffuser (x=10..13, y=15..22)
    cv.vline(10, 16, 21, P["outline"])
    cv.set(10, 15, red[2])
    cv.set(10, 16, red[2])
    cv.hline(11, 13, 15, red[4])
    cv.set(11, 16, red[5])
    cv.hline(12, 13, 16, red[3])
    cv.hline(11, 12, 17, orange[4])  # amber LED turn strip
    cv.set(13, 17, red[2])
    # Sculpted rear bumper & dark diffuser with chrome exhaust tip
    cv.hline(11, 14, 18, P["light"])
    cv.hline(11, 13, 19, P["mid"])
    cv.hline(11, 13, 20, P["dark"])
    cv.set(11, 20, red[3])
    cv.hline(11, 13, 21, kuro[1])
    cv.set(11, 22, kuro[0])
    cv.set(12, 22, steel[5])  # sport chrome exhaust tip
    cv.set(13, 22, kuro[0])

    # Right edge: sharp LED projector headlamp & front splitter bumper (x=65..69, 0 skew)
    cv.vline(69, 16, 21, P["outline"])
    cv.set(65, 16, orange[4])  # amber corner marker
    cv.hline(66, 68, 16, white[6])
    cv.set(66, 17, glass[4])
    cv.hline(67, 68, 17, glass[6])
    cv.hline(66, 68, 18, P["light"])
    # Deep dark sport air-dam intake + bright DRL pinpoint + chin splitter
    cv.set(66, 19, P["mid"])
    cv.set(66, 20, P["dark"])
    cv.set(66, 21, P["deep"])
    cv.rect(67, 19, 69, 21, kuro[1])
    cv.set(68, 20, cw[5])  # crisp LED DRL pinpoint
    cv.hline(65, 68, 22, kuro[1])
    cv.set(69, 22, kuro[0])

    # 7. Crisp 9x9 Circular Sport Alloy Wheels (centers x=21 & x=57, cy=22 -> ground y=26)
    for cx in (21, 57):
        _draw_alloy_wheel(
            cv,
            cx,
            22,
            R,
            flare_top=P["light"],
            flare_lip=P["deep"],
            sport_rim=True,
        )

    return cv.im


def draw_police(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2) Korean Police Patrol Sedan in Type C Ortho 3/4 facing right.

    Variants:
      - 'a': Standard Korean National Police livery (white upper + bold navy lower + gold crest)
      - 'b': Highway Patrol livery (deep navy doors + crisp white reflective stripe + gold crest)
      - 'c': Traffic Patrol livery (white upper + yellow caution stripe + navy lower + amber advisor)
    """
    if variant not in ("a", "b", "c"):
        raise ValueError(f"Unsupported police variant {variant!r}; expected 'a', 'b', or 'c'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    kuro = R["kuro"]
    navy = R["navy"]
    blue = R["blue"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]

    # 1. Grounded opaque contact shadow (y=25..29)
    _draw_grounded_shadow(cv, R)

    # 2. Crisp White Sunlit 3/4 Roof (y=5..10, x=23..50) + Rooftop Red/Blue LED Lightbar
    # Small rear roof radio antenna fin (x=26, y=4..5)
    cv.set(26, 4, kuro[1])
    cv.set(25, 5, kuro[1])
    cv.set(26, 5, kuro[2])

    # Strictly horizontal north roof outline (y=5)
    cv.hline(24, 49, 5, kawara[1])
    cv.set(23, 6, kawara[1])
    cv.set(50, 6, kawara[1])

    # Sunlit white horizontal roof top sheet metal (y=6..10)
    cv.hline(24, 49, 6, white[6])
    cv.hline(23, 50, 7, white[5])
    cv.hline(23, 50, 8, cw[4])
    cv.hline(23, 50, 9, cw[3])  # longitudinal roof drip-molding seam
    cv.hline(23, 50, 10, white[6])  # strictly horizontal bright south roof eave

    # Unmistakable Korean Police Red & Blue LED Lightbar centered ON TOP of 3/4 roof (x=33..41, y=3..8)
    cv.hline(34, 40, 3, navy[0])  # crisp top bezel edge protruding slightly above north roof line
    # Left pod = Crimson Red LED (x=33..36, y=4..7)
    cv.set(33, 4, red[1])
    cv.set(34, 4, red[4])
    cv.set(35, 4, red[5])
    cv.set(36, 4, white[6])  # bright red-pod strobe hotspot
    cv.set(33, 5, red[1])
    cv.set(34, 5, red[3])
    cv.set(35, 5, red[4])
    cv.set(36, 5, red[5])
    cv.set(33, 6, red[0])
    cv.set(34, 6, red[2])
    cv.set(35, 6, red[3])
    cv.set(36, 6, red[4])
    cv.set(34, 7, red[2])
    cv.set(35, 7, red[3])
    cv.set(36, 7, red[2])

    # Center bridge / siren speaker & strobe pod (x=37, y=4..7)
    if variant == "c":
        cv.set(37, 4, yellow[5])
        cv.set(37, 5, orange[4])
    else:
        cv.set(37, 4, white[6])
        cv.set(37, 5, cw[4])
    cv.set(37, 6, steel[4])
    cv.set(37, 7, kuro[2])

    # Right pod = Cobalt Blue LED (x=38..41, y=4..7)
    cv.set(38, 4, glass[6])  # bright blue-pod strobe hotspot
    cv.set(39, 4, blue[5])
    cv.set(40, 4, blue[4])
    cv.set(41, 4, blue[1])
    cv.set(38, 5, blue[5])
    cv.set(39, 5, blue[4])
    cv.set(40, 5, blue[3])
    cv.set(41, 5, blue[1])
    cv.set(38, 6, blue[4])
    cv.set(39, 6, blue[3])
    cv.set(40, 6, blue[2])
    cv.set(41, 6, blue[0])
    cv.set(38, 7, blue[2])
    cv.set(39, 7, blue[3])
    cv.set(40, 7, blue[2])

    # Black lightbar mounting brackets & 1px roof contact shadow sitting on white 3/4 roof (y=7..8)
    cv.set(33, 7, kuro[1])
    cv.set(41, 7, kuro[1])
    cv.hline(34, 40, 8, cw[2])  # soft contact shadow cast onto white roof plane
    cv.set(34, 8, kuro[1])
    cv.set(37, 8, kuro[1])
    cv.set(40, 8, kuro[1])

    # 3. Rear 3/4 Backlight Glass (x=18..22, y=6..11) + Sunlit White Trunk Deck (x=11..21, y=10..15)
    rear_glass_top = [(22, 6), (21, 7), (20, 8), (19, 9), (18, 10)]
    for gx, gy in rear_glass_top:
        cv.set(gx, gy, kawara[1])
        if gy + 1 <= 11:
            cv.vline(gx, gy + 1, 11, glass[1])
    cv.vline(22, 7, 10, glass[2])
    cv.set(21, 8, glass[5])
    cv.set(20, 9, glass[5])
    cv.set(20, 10, glass[3])

    # Crisp white C-pillar separating rear backlight from side window
    for step, px_x in enumerate(range(23, 18, -1)):
        py = 10 + step
        cv.set(px_x, py, white[6])
        cv.set(px_x + 1, py, cw[3])

    # Sunlit white horizontal 3/4 trunk deck (x=11..20, y=10..15)
    cv.hline(13, 18, 10, kawara[1])  # strictly horizontal trunk north outline
    cv.set(11, 11, kawara[1])
    cv.set(12, 11, kawara[1])
    cv.hline(13, 19, 11, white[6])
    cv.set(10, 12, kawara[1])
    cv.hline(11, 19, 12, white[5])
    cv.hline(13, 18, 12, cw[3])  # subtle trunk lid panel seam
    cv.set(10, 13, kawara[1])
    cv.hline(11, 19, 13, white[5])
    cv.set(10, 14, kawara[1])
    cv.hline(11, 19, 14, cw[4])
    # Strictly horizontal south trunk deck highlight lip (y=15)
    cv.set(10, 15, kawara[1])
    cv.hline(11, 20, 15, white[6])

    # 4. Front 3/4 Windshield (x=51..55, y=6..14) + Sunlit White Hood Top (x=53..68, y=10..15)
    ws_north = [(51, 6), (52, 7), (53, 8), (54, 9), (55, 10)]
    for wx, wy in ws_north:
        cv.set(wx, wy, kawara[1])
    for wx in range(51, 56):
        y_top = 6 + (wx - 51) + 1
        y_bot = min(14, 10 + (wx - 50))
        if y_top <= y_bot:
            cv.vline(wx, y_top, y_bot, glass[1])

    # Diagonal sky reflection across 3/4 front windshield
    for wx, wy in [(51, 8), (52, 9), (53, 10), (54, 11)]:
        cv.set(wx, wy, glass[6])
        if wy + 1 <= 13:
            cv.set(wx, wy + 1, glass[4])

    # Dark wiper cowl at base of windshield (x=55)
    cv.vline(55, 11, 14, kuro[1])
    cv.set(54, 13, kuro[1])
    cv.set(54, 14, kuro[1])

    # Crisp white A-pillar sloping down-right from roof eave (50,10) to beltline (55,15)
    for step in range(6):
        ax = 50 + step
        ay = 10 + step
        cv.set(ax, ay, white[6])
        if step < 5:
            cv.set(ax, ay + 1, cw[3])

    # Sunlit White Horizontal 3/4 Hood Top Plane (x=55..68, y=10..15)
    cv.hline(55, 64, 10, kawara[1])  # strictly horizontal north hood outline
    cv.hline(56, 64, 11, white[6])
    cv.set(65, 11, kawara[1])
    cv.set(66, 11, kawara[1])
    cv.hline(56, 66, 12, white[5])
    cv.hline(57, 63, 12, white[6])  # sunlit NW hood crown
    cv.set(67, 12, kawara[1])
    cv.hline(56, 67, 13, white[5])
    cv.hline(58, 65, 13, cw[4])  # subtle horizontal hood crease
    cv.set(68, 13, kawara[1])
    cv.hline(56, 68, 14, cw[4])
    cv.set(69, 14, kawara[1])
    # Strictly horizontal white south hood-fender crest highlight (y=15)
    cv.hline(55, 68, 15, white[6])
    cv.set(69, 15, kawara[1])

    # 5. Dark-Tinted Side Windows (y=11..14, x=20..53)
    for wy in range(11, 15):
        x_left = 23 - (wy - 11)
        x_right = 50 + (wy - 11)
        base_g = glass[0] if wy <= 12 else (glass[1] if wy == 13 else glass[2])
        cv.hline(x_left, x_right, wy, base_g)

    # Top dark rubber window channel under roof eave (y=11)
    cv.hline(23, 50, 11, kuro[1])
    # Quarter-window bar (x=25) & B-pillar (x=37..38)
    cv.vline(25, 11, 14, kuro[1])
    cv.vline(37, 11, 14, kuro[1])
    cv.vline(38, 11, 14, steel[1])

    # Crisp 45-degree pale-cyan sky glints on rear & front patrol windows
    for d in range(4):
        cv.set(28 + d, 14 - d, glass[5])
        cv.set(29 + d, 14 - d, glass[3])
    for d in range(4):
        cv.set(42 + d, 14 - d, glass[6] if d in (1, 2) else glass[5])
        cv.set(43 + d, 14 - d, glass[4])
    cv.set(46, 14, glass[3])

    # Horizontal window beltline trim (y=15, x=20..54)
    cv.hline(20, 54, 15, cw[4])

    # 6. Classic Korean Patrol Livery on Vertical Side Wall (y=16..22, x=10..69)
    if variant == "a":
        # Standard Patrol: shaded white upper doors + sky-blue/gold accent stripe + bold navy lower band
        cv.hline(11, 68, 16, cw[4])
        cv.hline(21, 53, 16, white[5])  # crisp white upper doors
        cv.hline(11, 68, 17, cw[3])
        # Clean horizontal Korean patrol accent stripe (y=18: cobalt-sky stripe with yellow-gold dash)
        cv.hline(14, 65, 18, blue[4])
        cv.hline(27, 35, 18, yellow[4])
        cv.hline(46, 52, 18, yellow[4])
        # Bold navy-blue lower door & fender band (y=19..21)
        cv.hline(11, 68, 19, blue[3])
        cv.hline(11, 68, 20, blue[2])
        cv.hline(11, 68, 21, navy[2])
        cv.hline(12, 68, 22, navy[0])
        flare_top, flare_lip = white[5], cw[2]
        shut_upper, shut_lower = cw[1], navy[1]
        handle_bar, handle_rec = white[6], cw[1]
    elif variant == "b":
        # Highway Patrol: dark-navy upper & lower doors + crisp white horizontal stripe
        cv.hline(11, 68, 16, navy[3])
        cv.hline(11, 68, 17, navy[2])
        cv.hline(14, 65, 18, white[6])  # crisp reflective white highway stripe
        cv.hline(11, 68, 19, blue[3])
        cv.hline(11, 68, 20, navy[2])
        cv.hline(11, 68, 21, navy[1])
        cv.hline(12, 68, 22, navy[0])
        flare_top, flare_lip = blue[3], navy[1]
        shut_upper, shut_lower = navy[1], navy[0]
        handle_bar, handle_rec = cw[5], navy[1]
    else:
        # Traffic Patrol ('c'): white upper + high-vis golden-yellow caution stripe + navy lower
        cv.hline(11, 68, 16, white[5])
        cv.hline(11, 68, 17, cw[3])
        cv.hline(14, 65, 18, yellow[4])
        for cx_chev in range(18, 64, 4):
            cv.set(cx_chev, 18, yellow[5])
            cv.set(cx_chev + 2, 18, orange[3])
        cv.hline(11, 68, 19, blue[3])
        cv.hline(11, 68, 20, blue[2])
        cv.hline(11, 68, 21, navy[2])
        cv.hline(12, 68, 22, navy[0])
        flare_top, flare_lip = white[5], cw[2]
        shut_upper, shut_lower = cw[1], navy[1]
        handle_bar, handle_rec = white[6], cw[1]

    # Vertical door shutlines (split cleanly across upper/lower livery tones)
    for sx in (25, 37, 52):
        cv.vline(sx, 16, 17, shut_upper)
        cv.vline(sx, 19, 21, shut_lower)

    # Pull door handles on rear & front doors (bright pull bar + recessed pocket below)
    cv.hline(27, 29, 16, handle_bar)
    cv.hline(27, 29, 17, handle_rec)
    cv.hline(39, 41, 16, handle_bar)
    cv.hline(39, 41, 17, handle_rec)

    # Golden-yellow Korean Police Chamsuri crest badge on front door (x=42..44, y=18..20)
    cv.hline(42, 44, 18, yellow[5])
    cv.set(42, 19, yellow[4])
    cv.set(43, 19, orange[4])  # warm gold eagle core
    cv.set(44, 19, yellow[4])
    cv.set(43, 20, yellow[3])

    # Patrol side mirror at front corner of driver window (x=50..52, y=14..16)
    cv.hline(50, 52, 14, white[6])
    cv.hline(50, 51, 15, cw[3])
    cv.set(52, 15, kuro[1])
    cv.set(51, 16, kuro[1])

    # Left edge: amber/red patrol taillight & sculpted rear bumper (x=10..13, y=15..22)
    cv.vline(10, 16, 21, navy[0])
    cv.set(10, 16, red[2])
    cv.set(10, 17, red[2])
    cv.hline(11, 13, 16, red[4])
    cv.set(11, 17, red[5])
    cv.hline(12, 13, 17, red[3])
    cv.hline(11, 12, 18, orange[4])  # amber turn indicator
    cv.set(13, 18, red[2])
    # Navy lower rear bumper & reflector
    cv.hline(11, 13, 19, blue[3])
    cv.hline(11, 13, 20, navy[2])
    cv.set(11, 20, red[3])
    cv.hline(11, 13, 21, kuro[1])
    cv.set(12, 22, steel[5])

    # Right edge: crisp projector headlamp & dark reinforced patrol front bumper (x=65..69, 0 skew)
    cv.vline(69, 16, 21, navy[0])
    cv.set(65, 16, orange[4])  # amber corner marker
    cv.hline(66, 68, 16, white[6])
    cv.set(66, 17, glass[4])
    cv.hline(67, 68, 17, glass[6])
    cv.hline(66, 68, 18, cw[4] if variant != "b" else navy[3])
    # Dark reinforced lower front bumper & grille intake with patrol strobe/fog pinpoint
    cv.rect(66, 19, 69, 21, kuro[1])
    cv.hline(66, 68, 19, kuro[2])
    cv.set(68, 20, yellow[5])  # crisp fog/patrol pinpoint
    cv.hline(65, 69, 22, kuro[0])

    # 7. Crisp 9x9 Circular Alloy Wheels (centers x=21 & x=57, cy=22 -> ground y=26)
    for cx in (21, 57):
        _draw_alloy_wheel(
            cv,
            cx,
            22,
            R,
            flare_top=flare_top,
            flare_lip=flare_lip,
            sport_rim=False,
        )

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-veh-car2-c", draw_car2(paint=None, variant="c"), (80, 32)),
        ("mc-veh-police-a", draw_police(variant="a"), (80, 32)),
    ]

    for stem, img, expected_size in specs:
        assert img.size == expected_size, f"{stem}: expected {expected_size}, got {img.size}"
        out_1x = OUT_DIR / f"{stem}.png"
        out_4x = OUT_DIR / f"{stem}_4x.png"
        img.save(out_1x)
        img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST).save(out_4x)

        rep = verify_sprite(out_1x, allowed_rgb, forbid_pure_black=True)
        print(
            f"{stem}.png: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} oklab_dl={rep.oklab_dl_span:.2f} "
            f"adj_dl={rep.adj_oklab_dl:.2f} sha256={rep.pixel_sha256} ok={rep.ok}"
        )
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {stem}: {rep.errors}")

    # Smoke-test all 7 car2 paint presets & all 3 police variants in-memory for zero violations
    def _assert_clean(im: Image.Image, label: str) -> None:
        raw = im.tobytes()
        for i in range(0, len(raw), 4):
            r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
            if a != 0:
                assert a == 255 and (r, g, b) in allowed_rgb and (r, g, b) != (0, 0, 0), (
                    f"{label} pixel violation: {(r, g, b, a)}"
                )

    R = _get_ramps()
    for pname, pdict in default_car2_paints(R).items():
        test_im = draw_car2(paint=pdict, variant="c")
        assert test_im.size == (80, 32), f"car2 preset {pname} bad size"
        _assert_clean(test_im, f"car2 preset {pname}")
    for pvar in ("a", "b", "c"):
        test_im = draw_police(variant=pvar)
        assert test_im.size == (80, 32), f"police variant {pvar} bad size"
        _assert_clean(test_im, f"police variant {pvar}")
    print("All 7 car2 paint presets and 3 police variants passed strict palette/alpha/black checks.")


if __name__ == "__main__":
    main()
