#!/usr/bin/env python3
"""WAVE 1B (`jp_city` vehicle remake) — Type C Orthographic 3/4 Japanese Vehicles (Batch B2).

Generates 2 canonical Japanese city vehicle chassis in strict Type C Orthographic 3/4
top-down perspective (facing RIGHT, 100% 0-degree horizontal roof/hood/beltline/sill
edges, >=20% flat top roof plane, steep windshield, vertical right-facing front face,
crisp circular tires, dark-indigo `ink[0]` ground contact shadow, ZERO `#000000`):

  1. `pieces/jp-veh-police-jp-a.png` (80x32, 5x2 tiles)
     Iconic Japanese black-and-white "panda" Keishicho Police patrol sedan with
     glowing V-shaped red boomerang roof beacon, gold Sakurada-mon crest badge on
     front door, headlights, and 2 crisp tires.
     Callable: `draw_jp_police(variant="a")` ("a": panda patrol, "b": white/navy traffic patrol)

  2. `pieces/jp-veh-bus-jp-a.png` (128x48, 8x3 tiles)
     Iconic Tokyo Toei metropolitan non-step city bus (white + emerald-green &
     warm-orange waist stripe) with flat white top roof, 2 sculpted 3D rooftop AC
     pods & vents, wrap-around dark glass windows with warm interior glint, front
     folding door + center sliding door, orange LED destination board above
     windshield, and 2 crisp tires on horizontal axle.
     Callable: `draw_jp_bus(variant="a")` ("a": Tokyo Toei, "b": sky-blue/white metro, "c": dark-red/cream tour)

Verifies ALL 5 variants pass `pv=0, av=0, pure_black=0` against `fable-city.json`.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent

RGBA = tuple[int, int, int, int]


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


# =============================================================================
# 1. JAPANESE POLICE PATROL SEDAN (80x32, 5x2 tiles)
# =============================================================================


def _draw_sedan_shadow(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Dark-indigo grounded contact shadow (y=25..29, x=10..69) using ink[0]."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    cv.hline(13, 67, 25, asphalt[0])
    cv.hline(11, 68, 26, ink[0])
    cv.hline(10, 69, 27, ink[0])
    cv.set(10, 27, ink[1])
    cv.set(69, 27, ink[1])
    cv.hline(12, 68, 28, ink[0])
    cv.set(12, 28, kuro[1])
    cv.set(68, 28, kuro[1])
    cv.hline(15, 65, 29, ink[1])
    cv.set(15, 29, asphalt[0])
    cv.set(65, 29, asphalt[0])


def _draw_sedan_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    flare_top: RGBA,
    flare_lip: RGBA,
) -> None:
    """Crisp 9x9 circular Japanese patrol alloy wheel centered at (cx, cy=22)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    cw = R["coolwhite"]

    # Horizontal fender arch flare above wheelhouse
    cv.hline(cx - 3, cx + 3, cy - 5, flare_top)
    cv.hline(cx - 4, cx + 4, cy - 4, flare_lip)

    # Recessed dark-indigo wheel-well arch void
    for dy in range(-4, 1):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 26:
                cv.set(cx + dx, cy + dy, ink[0])

    # 9x9 circular rubber tire (touches cy+4 = 26)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 20:
                if dy == 4 or dx == 4:
                    c = ink[0]
                elif dy <= -2 and dx <= 1:
                    c = asphalt[2]  # NW lit rubber tread shoulder
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # 5x5 5-spoke silver Crown patrol alloy rim
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.set(cx + dx, cy + dy, steel[4])
    for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1), (0, 1)]:
        cv.set(cx + sx, cy + sy, cw[5])
    for sx, sy in [(1, 1), (2, 0), (0, 2), (-1, 1)]:
        cv.set(cx + sx, cy + sy, steel[5])
    cv.set(cx - 1, cy - 2, steel[2])
    cv.set(cx + 1, cy + 2, steel[2])
    cv.set(cx, cy, steel[1])


def draw_jp_police(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2) Japanese Police Patrol Sedan in Type C Ortho 3/4 facing right.

    Variants:
      - 'a': Classic Japanese black-and-white "panda" Keishicho patrol sedan
             with V-shaped red boomerang roof beacon & gold front-door crest.
      - 'b': White/navy Japanese traffic interceptor patrol sedan with V-shaped
             red boomerang roof beacon, cyan-white reflective stripe & gold crest.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported jp_police variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    navy = R["navy"]
    blue = R["blue"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    red = R["red"]
    pink = R["pink"]
    orange = R["orange"]
    yellow = R["yellow"]

    # 1. Dark-indigo grounded contact shadow (y=25..29)
    _draw_sedan_shadow(cv, R)

    # 2. Clearly Visible Flat White Horizontal 3/4 Roof Top (y=5..10, x=23..50)
    # Rear roof diversity radio whip/fin antenna (x=25..26, y=4..5)
    cv.set(25, 4, steel[3])
    cv.set(25, 5, kuro[2])
    cv.set(26, 5, steel[2])

    # Strictly 0-degree horizontal north roof outline (y=5)
    cv.hline(24, 49, 5, kawara[1])
    cv.set(23, 6, kawara[1])
    cv.set(50, 6, kawara[1])

    # Sunlit flat white horizontal roof sheet metal (y=6..10 -> 6px tall)
    cv.hline(24, 49, 6, white[6])
    cv.hline(23, 50, 7, white[5])
    cv.hline(23, 50, 8, cw[5])
    cv.hline(24, 49, 9, cw[3])   # longitudinal roof drip channel
    cv.set(23, 9, cw[4])
    cv.set(50, 9, cw[4])
    cv.hline(23, 50, 10, white[6])  # strictly 0-degree horizontal south roof eave

    # Iconic Japanese V-Shaped Red Boomerang Roof Beacon (PATLITE Aero Boomerang)
    # Mounted on compact white riser box centered on flat white roof (x=33..41, y=3..9),
    # pointing RIGHT ('>' V-chevron across the 3/4 roof width)
    # 1px soft contact shadow on white roof
    cv.hline(34, 39, 9, cw[2])
    cv.set(33, 8, kuro[2])
    cv.set(40, 8, cw[2])

    # Compact white aerodynamic riser base under the V-bar (x=34..38, y=5..8)
    cv.rect(34, 6, 38, 8, cw[4])
    cv.hline(34, 37, 6, white[5])
    # Silver central siren speaker tucked inside the V-concavity
    cv.set(35, 6, steel[5])
    cv.set(36, 6, kuro[2])
    cv.set(37, 6, steel[4])

    # Top dark crimson bezel along V-boomerang north silhouette
    cv.hline(33, 35, 3, red[0])
    cv.hline(36, 38, 4, red[0])
    cv.set(39, 5, red[1])

    # North V-wing sweeping forward-right (x=33..39, y=4..5)
    cv.set(33, 4, red[2])
    cv.set(34, 4, red[5])
    cv.set(35, 4, white[6])  # north wing bright strobe hotspot
    cv.set(33, 5, red[1])
    cv.set(34, 5, red[3])
    cv.set(35, 5, red[4])
    cv.set(36, 5, red[5])
    cv.set(37, 5, pink[5])
    cv.set(38, 5, red[4])

    # Forward V-Apex pointing right (x=38..41, y=6) — enclosed strobe core inside red V-tip
    cv.set(38, 6, red[5])
    cv.set(39, 6, white[6])  # forward apex strobe hotspot enclosed by red lens
    cv.set(40, 6, red[4])
    cv.set(41, 6, red[2])

    # South V-wing sweeping back-left (x=33..40, y=7..8)
    cv.set(40, 7, red[2])
    cv.set(39, 7, red[3])
    cv.set(38, 7, red[4])
    cv.set(37, 7, red[5])
    cv.set(36, 7, pink[5])
    cv.set(35, 7, red[4])
    cv.set(34, 7, red[3])
    cv.set(33, 7, red[1])
    cv.set(33, 8, red[2])
    cv.set(34, 8, red[4])
    cv.set(35, 8, pink[5])   # south wing bright rose-red strobe hotspot
    cv.set(36, 8, red[4])
    cv.set(37, 8, red[2])

    # 3. Rear 3/4 Backlight Glass (x=18..22, y=6..11) + Horizontal White Trunk Deck (x=10..20, y=10..15)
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

    # Sunlit white horizontal 3/4 trunk deck (x=10..20, y=10..15)
    cv.hline(13, 18, 10, kawara[1])  # strictly 0-degree horizontal trunk north edge
    cv.hline(11, 12, 11, kawara[1])
    cv.hline(13, 19, 11, white[6])
    cv.set(10, 12, kawara[1])
    cv.hline(11, 19, 12, white[5])
    cv.hline(13, 18, 12, cw[3])  # trunk lid shutline
    cv.set(10, 13, kawara[1])
    cv.hline(11, 19, 13, white[5])
    cv.set(10, 14, kawara[1])
    cv.hline(11, 19, 14, cw[4])
    cv.set(10, 15, kawara[1])
    cv.hline(11, 20, 15, white[6])  # strictly horizontal south trunk lip

    # 4. Steep Front 3/4 Windshield (x=51..55, y=6..14) + Horizontal White Hood Top (x=55..68, y=10..15)
    ws_north = [(51, 6), (52, 7), (53, 8), (54, 9), (55, 10)]
    for wx, wy in ws_north:
        cv.set(wx, wy, kawara[1])
    for wx in range(51, 56):
        y_top = 6 + (wx - 51) + 1
        y_bot = min(14, 10 + (wx - 50))
        if y_top <= y_bot:
            cv.vline(wx, y_top, y_bot, glass[1])

    # Diagonal sky reflection across steep 3/4 front windshield
    for wx, wy in [(51, 8), (52, 9), (53, 10), (54, 11)]:
        cv.set(wx, wy, glass[6])
        if wy + 1 <= 13:
            cv.set(wx, wy + 1, glass[4])

    # Dark wiper cowl at base of windshield (x=54..55)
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
    cv.hline(55, 65, 10, kawara[1])  # strictly 0-degree horizontal north hood outline
    cv.hline(56, 65, 11, white[6])
    cv.set(66, 11, kawara[1])
    cv.set(67, 11, kawara[1])
    cv.hline(56, 67, 12, white[5])
    cv.hline(57, 64, 12, white[6])  # sunlit NW Crown hood highlight
    cv.set(68, 12, kawara[1])
    cv.hline(56, 68, 13, white[5])
    cv.hline(58, 66, 13, cw[4])     # subtle horizontal Crown hood character crease
    cv.set(69, 13, kawara[1])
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

    # Crisp diagonal sky glints + warm interior dash hint
    for d in range(4):
        cv.set(28 + d, 14 - d, glass[5])
        cv.set(29 + d, 14 - d, glass[3])
    for d in range(4):
        cv.set(42 + d, 14 - d, glass[6] if d in (1, 2) else glass[5])
        cv.set(43 + d, 14 - d, glass[4])
    cv.set(49, 14, cw[3])  # subtle interior patrol radio/dash glint

    # Strictly horizontal window beltline trim (y=15, x=20..54)
    cv.hline(20, 54, 15, cw[4])

    # 6. Japanese Patrol Side Livery (y=16..22, x=10..69)
    if variant == "a":
        # Classic Japanese Black-and-White "Panda" Patrol Sedan:
        # Upper doors & upper fenders = crisp bright white (y=16..17)
        cv.hline(11, 68, 16, white[6])
        cv.hline(11, 20, 16, white[5])
        cv.hline(11, 68, 17, white[5])
        cv.hline(54, 65, 17, cw[4])

        # Lower fenders, lower doors & hood-skirt = dark charcoal/black-navy kuro/steel (y=18..22)
        cv.hline(11, 68, 18, kuro[3])   # sharp 0-degree panda two-tone split catchlight
        cv.hline(27, 51, 18, steel[2])  # subtle sheen along black door shoulder
        cv.hline(11, 68, 19, kuro[2])
        cv.hline(11, 68, 20, kuro[1])
        cv.hline(11, 68, 21, kuro[1])
        cv.hline(27, 51, 21, steel[1])  # lower rocker panel crease
        cv.hline(12, 68, 22, ink[0])    # strictly 0-degree horizontal bottom sill

        # Crisp white '警視庁' / 'POLICE' micro-lettering motif on black lower door (x=29..35, y=20)
        for lx in (29, 31, 33, 35):
            cv.set(lx, 20, cw[5])

        flare_top, flare_lip = steel[3], kuro[2]
        shut_upper, shut_lower = cw[2], kuro[0]
        rear_outline, front_lower_outline = kuro[0], kuro[0]
    else:
        # Variant 'b': White / Navy Japanese High-Speed Traffic Patrol
        cv.hline(11, 68, 16, white[6])
        cv.hline(11, 68, 17, cw[4])
        # High-visibility cyan/white reflective traffic interceptor stripe at y=18
        cv.hline(14, 65, 18, blue[4])
        for rx in range(16, 63, 4):
            cv.set(rx, 18, white[6])
            cv.set(rx + 1, 18, glass[5])
        # Deep metropolitan navy lower fenders, doors & hood-skirt (y=19..22)
        cv.hline(11, 68, 19, blue[3])
        cv.hline(11, 68, 20, navy[3])
        cv.hline(11, 68, 21, navy[2])
        cv.hline(12, 68, 22, navy[0])

        for lx in (29, 31, 33, 35):
            cv.set(lx, 20, white[5])

        flare_top, flare_lip = blue[4], navy[2]
        shut_upper, shut_lower = cw[2], navy[1]
        rear_outline, front_lower_outline = navy[0], navy[0]

    # Vertical door shutlines (x=25, 37, 52)
    for sx in (25, 37, 52):
        cv.vline(sx, 16, 17, shut_upper)
        cv.vline(sx, 19, 21, shut_lower)

    # Pull door handles on rear & front doors
    cv.hline(27, 29, 16, white[6])
    cv.hline(27, 29, 17, cw[2])
    cv.hline(39, 41, 16, white[6])
    cv.hline(39, 41, 17, cw[2])

    # Iconic Gold Japanese Police Sakurada-mon (旭日章) Crest Badge on front door (x=43..45, y=18..20)
    cv.set(44, 18, yellow[5])
    cv.set(43, 19, yellow[5])
    cv.set(44, 19, orange[4])  # gleaming warm-gold sunburst core
    cv.set(45, 19, yellow[5])
    cv.set(44, 20, yellow[3])

    # White patrol side mirror at front corner of driver window (x=50..52, y=14..16)
    cv.hline(50, 52, 14, white[6])
    cv.hline(50, 51, 15, cw[3])
    cv.set(52, 15, kuro[1])
    cv.set(51, 16, kuro[2])

    # Left Rear Face: Crown wrap-around red/white/amber taillight & dark rear bumper (x=10..13)
    cv.vline(10, 16, 21, rear_outline)
    cv.hline(10, 13, 16, red[4])
    cv.set(11, 16, red[5])
    cv.set(10, 17, red[3])
    cv.set(11, 17, white[6])    # crisp clear reverse-lamp bar
    cv.set(12, 17, orange[4])   # amber rear turn signal
    cv.set(13, 17, red[3])
    if variant == "a":
        cv.hline(11, 13, 18, kuro[3])
        cv.hline(11, 13, 19, kuro[2])
        cv.hline(11, 13, 20, kuro[1])
    else:
        cv.hline(11, 13, 18, blue[3])
        cv.hline(11, 13, 19, navy[3])
        cv.hline(11, 13, 20, navy[2])
    cv.set(11, 20, red[3])      # rear bumper reflector
    cv.hline(11, 13, 21, kuro[1])
    cv.set(12, 22, steel[5])    # chrome tailpipe tip

    # Vertical Right Front Face: crisp headlamps, Crown grille badge & panda/navy lower bumper (x=65..69)
    cv.vline(69, 16, 17, kawara[1])
    cv.vline(69, 18, 21, front_lower_outline)
    cv.set(65, 16, orange[4])   # amber front corner marker
    cv.hline(66, 68, 16, white[6])
    cv.set(66, 17, glass[4])
    cv.hline(67, 68, 17, glass[6])  # bright projector LED headlights
    # Dark radiator grille edge with gold police emblem pinpoint + lower front skirt/bumper
    if variant == "a":
        cv.rect(66, 18, 69, 21, kuro[1])
        cv.hline(66, 68, 18, kuro[3])
        cv.set(69, 18, yellow[4])   # front grille gold police crest pinpoint
        cv.set(68, 20, red[4])      # red front grille patrol flasher
        cv.set(67, 20, cw[5])       # fog lamp glint
    else:
        cv.rect(66, 18, 69, 21, navy[2])
        cv.hline(66, 68, 18, blue[4])
        cv.set(69, 18, yellow[4])
        cv.set(68, 20, glass[6])    # blue/cyan traffic interceptor strobe
        cv.set(67, 20, blue[5])
    cv.hline(65, 69, 22, ink[0])

    # 7. Two Crisp 9x9 Circular Patrol Tires on Horizontal Axle (cx=21 & cx=57, cy=22)
    for cx in (21, 57):
        _draw_sedan_wheel(
            cv,
            cx,
            22,
            R,
            flare_top=flare_top,
            flare_lip=flare_lip,
        )

    return cv.im


# =============================================================================
# 2. JAPANESE METROPOLITAN / TOUR BUS (128x48, 8x3 tiles)
# =============================================================================


def _draw_bus_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    is_front: bool = False,
) -> None:
    """Draw a crisp 11x11 commercial bus tire & steel/alloy hub centered at (cx, cy=38)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    white = R["white"]

    # Dark-indigo wheel-well arch cutout (y=32..39 for cy=38)
    arch_half = {-6: 3, -5: 4, -4: 5, -3: 6, -2: 6, -1: 6, 0: 6, 1: 6}
    for dy, hw in arch_half.items():
        cv.hline(cx - hw, cx + hw, cy + dy, ink[0])

    # Crisp 11x11 circular rubber tire (spans cy-5..cy+5 = 33..43)
    tire_half = {
        -5: 2,
        -4: 3,
        -3: 4,
        -2: 5,
        -1: 5,
        0: 5,
        1: 5,
        2: 5,
        3: 4,
        4: 3,
        5: 2,
    }
    for dy, hw in tire_half.items():
        for dx in range(-hw, hw + 1):
            is_edge = abs(dx) == hw or abs(dy) == 5 or (abs(dy) == 4 and abs(dx) == 3)
            if is_edge:
                c = asphalt[1] if (dy <= -2 and dx <= 1) else ink[0]
            else:
                if dy <= -2 and dx <= 1:
                    c = asphalt[2]  # NW lit tire tread shoulder
                elif dy >= 2 or dx >= 3:
                    c = kuro[1]
                else:
                    c = asphalt[1]
            cv.set(cx + dx, cy + dy, c)

    # Crisp 5x5 rounded metallic Japanese transit hub (front lug-ring vs rear dual-wheel dish)
    rim_pixels: dict[tuple[int, int], RGBA] = {
        (-1, -2): steel[6],
        (0, -2): steel[5],
        (1, -2): steel[4],
        (-2, -1): steel[6],
        (-1, -1): steel[3] if is_front else steel[2],
        (0, -1): steel[5],
        (1, -1): steel[2],
        (2, -1): steel[4],
        (-2, 0): steel[5],
        (-1, 0): steel[4],
        (0, 0): white[6] if is_front else steel[1],
        (1, 0): steel[3],
        (2, 0): steel[3],
        (-2, 1): steel[4],
        (-1, 1): steel[2],
        (0, 1): steel[3],
        (1, 1): steel[1],
        (2, 1): steel[2],
        (-1, 2): steel[3],
        (0, 2): steel[3],
        (1, 2): steel[2],
    }
    for (dx, dy), c in rim_pixels.items():
        cv.set(cx + dx, cy + dy, c)


def draw_jp_bus(variant: str = "a") -> Image.Image:
    """Draw 128x48 (8x3) Japanese City / Tour Bus in Type C Ortho 3/4 facing right.

    Variants:
      - 'a': Tokyo Toei Metropolitan City Bus (white upper + emerald-green lower &
             warm-orange waist stripe, 2 rooftop AC pods & vents, front folding door +
             center sliding door, orange LED destination board above windshield).
      - 'b': Sky-Blue / White Metropolitan Transit Bus (white upper + sky-blue/cobalt
             horizontal livery, front folding door + center sliding door, roof AC pods).
      - 'c': Dark-Red / Cream Japanese Sightseeing Tour Bus (warm cream upper +
             deep crimson/burgundy lower & gold pinstripe, panoramic warm-glint coach
             windows, underfloor luggage bays, front coach door, roof AC pods).
    """
    if variant not in ("a", "b", "c"):
        raise ValueError(f"Unsupported jp_bus variant {variant!r}; expected 'a', 'b', or 'c'")

    R = _get_ramps()
    cv = Canvas(128, 48)

    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    kinari = R["kinari"]
    glass = R["glass"]
    green = R["green"]
    teal = R["teal"]
    orange = R["orange"]
    yellow = R["yellow"]
    blue = R["blue"]
    navy = R["navy"]
    red = R["red"]
    maple = R["maple"]
    cha = R["cha"]

    is_tour = variant == "c"

    # 1. Dark-Indigo Grounded Contact Shadow (y=41..46, x=7..123, ink[0] core)
    cv.hline(10, 120, 41, asphalt[0])
    cv.hline(8, 122, 42, ink[0])
    cv.hline(7, 123, 43, ink[0])
    cv.hline(7, 123, 44, ink[0])
    cv.hline(9, 122, 45, ink[1])
    cv.set(9, 45, asphalt[0])
    cv.set(122, 45, asphalt[0])
    cv.hline(13, 119, 46, asphalt[1])

    # 2. Clearly Visible Flat Horizontal 3/4 Top Roof Deck (y=6..17 -> 12px = 34% of body height!)
    roof_spans: dict[int, tuple[int, int]] = {
        6: (10, 117),
        7: (9, 118),
        8: (8, 118),
        9: (8, 119),
        10: (8, 119),
        11: (8, 119),
        12: (8, 119),
        13: (7, 119),
        14: (7, 120),
        15: (7, 120),
        16: (7, 120),
        17: (7, 120),
    }

    if not is_tour:
        r_out_n, r_out_s = cw[0], (green[1] if variant == "a" else navy[1])
        r_hi, r_main, r_rib, r_sh = white[6], white[5], cw[4], cw[2]
        cap_color = green[3] if variant == "a" else blue[4]
    else:
        r_out_n, r_out_s = cream[0], maple[1]
        r_hi, r_main, r_rib, r_sh = cream[6], cream[5], cream[4], cream[2]
        cap_color = maple[3]

    for y, (x0, x1) in roof_spans.items():
        if y == 6:
            cv.hline(x0, x1, y, r_out_n)
        elif y == 7:
            cv.hline(x0, x1, y, r_hi)
        elif y in (8, 9, 11, 12, 14):
            cv.hline(x0, x1, y, r_main)
        elif y in (10, 13, 15):
            cv.hline(x0, x1, y, r_rib)
        elif y == 16:
            # Sunlit horizontal south roof crown ridge
            cv.hline(x0, x1, y, r_hi)
        elif y == 17:
            # Strictly 0-degree horizontal upper roof brow with front/rear livery caps
            cv.hline(x0, x1, y, r_rib)
            cv.hline(x0 + 1, x0 + 6, y, cap_color)
            cv.hline(x1 - 9, x1 - 1, y, cap_color)

        cv.set(x0, y, r_out_n if y <= 15 else r_out_s)
        cv.set(x1, y, r_out_n if y <= 15 else r_out_s)

    # Break up long roof lines cleanly with transverse structural roof seam markers
    for sx_seam in (22, 48, 68, 96, 112):
        cv.vline(sx_seam, 8, 15, r_rib)

    # 2 Sculpted 3D Rooftop Denso/Thermo-King AC Units (x=24..43 and x=72..92, y=7..14)
    ac_hi = white[6] if not is_tour else cream[6]
    ac_top = cw[5] if not is_tour else cream[5]
    ac_mid = cw[3] if not is_tour else cream[3]
    ac_bot = cw[1] if not is_tour else cream[1]
    for px0, px1 in ((24, 43), (72, 92)):
        # 1px SE cast shadow on flat top roof
        cv.hline(px0 + 1, px1 + 1, 15, r_sh)
        cv.vline(px1 + 1, 8, 15, r_sh)
        # Bevelled 3D AC pod shell
        cv.rect(px0, 7, px1, 14, ac_top)
        cv.hline(px0, px1, 7, ac_bot)
        cv.hline(px0 + 1, px1 - 1, 8, ac_hi)
        cv.hline(px0, px1, 13, ac_mid)
        cv.hline(px0, px1, 14, ac_bot)  # 2px south vertical side of AC pod
        cv.vline(px0, 8, 13, ac_hi)
        cv.vline(px1, 8, 13, r_sh)
        # 3 top-visible dark condenser fan grilles inside each AC pod
        for fi in range(3):
            fx = px0 + 2 + fi * 6
            cv.rect(fx, 9, fx + 3, 12, kuro[1])
            cv.hline(fx, fx + 3, 10, steel[2])
            cv.set(fx, 9, steel[4])
            cv.set(fx + 3, 12, ink[1])

    # 2 Rooftop Ventilator / Escape Hatch Vents (rear mushroom fan x=13..18, center hatch x=53..59)
    # Rear exhaust ventilator dome (x=13..18, y=9..13)
    cv.hline(14, 19, 14, r_sh)
    cv.vline(19, 10, 14, r_sh)
    cv.rect(13, 9, 18, 13, ac_mid)
    cv.hline(14, 17, 9, ac_hi)
    cv.hline(14, 17, 10, ac_top)
    cv.hline(14, 17, 12, steel[2])
    # Center square ventilation / escape hatch (x=53..59, y=9..13)
    cv.hline(54, 60, 14, r_sh)
    cv.vline(60, 10, 14, r_sh)
    cv.rect(53, 9, 59, 13, ac_bot)
    cv.rect(54, 10, 58, 12, ac_hi)
    cv.hline(55, 57, 11, ac_mid)

    # 3. Strictly 0-Degree Horizontal Header & Cant-Rail (y=18..19)
    if variant == "a":
        # Tokyo Toei: crisp bright white upper header with emerald-green front sweep
        cv.hline(7, 120, 18, white[6])
        cv.hline(108, 119, 18, green[4])
        cv.set(7, 18, green[0])
        cv.set(120, 18, green[0])
        cv.hline(7, 120, 19, white[5])
        cv.hline(110, 119, 19, green[3])
        cv.set(7, 19, green[0])
    elif variant == "b":
        # Sky-Blue Metro: crisp white upper header with sky-blue front cap
        cv.hline(7, 120, 18, white[6])
        cv.hline(108, 119, 18, blue[4])
        cv.set(7, 18, navy[0])
        cv.set(120, 18, navy[0])
        cv.hline(7, 120, 19, cw[5])
        cv.hline(110, 119, 19, blue[3])
        cv.set(7, 19, navy[0])
    else:
        # Dark-Red/Cream Tour: warm cream upper header with burgundy front cap
        cv.hline(7, 120, 18, cream[6])
        cv.hline(108, 119, 18, red[3])
        cv.set(7, 18, maple[0])
        cv.set(120, 18, maple[0])
        cv.hline(7, 120, 19, cream[5])
        cv.hline(110, 119, 19, maple[3])
        cv.set(7, 19, maple[0])

    # 4. Continuous Horizontal Wrap-Around Dark Glass Window Band Frame (y=20..28, x=7..120)
    cv.rect(7, 20, 120, 28, kuro[1])
    cv.hline(8, 116, 20, kuro[0])

    # Lower Body Side Livery (y=29..39, x=7..121) — 100% 0-degree horizontal!
    if variant == "a":
        # Tokyo Toei Bus: crisp bright white upper waist (y=29..30) + warm-orange stripe (y=31..32)
        # + 1px white divider (y=33) + rich emerald-green lower skirt (y=34..38) + sill (y=39)
        cv.hline(7, 120, 29, white[6])
        cv.hline(7, 120, 30, white[5])
        cv.hline(7, 120, 31, orange[4])
        cv.hline(14, 102, 31, orange[5])  # sunlit orange waist highlight
        cv.hline(7, 120, 32, orange[3])
        cv.hline(7, 120, 33, white[6])    # signature Toei white separator line
        cv.hline(7, 120, 34, green[4])
        cv.hline(7, 120, 35, green[3])
        cv.hline(7, 120, 36, teal[2])
        cv.hline(7, 120, 37, green[2])
        cv.hline(7, 120, 38, green[1])
        cv.hline(8, 120, 39, green[0])
        panel_seam_c = green[1]
        rear_out_c = green[0]
    elif variant == "b":
        # Sky-Blue / White Metropolitan Bus
        cv.hline(7, 120, 29, white[6])
        cv.hline(7, 120, 30, cw[5])
        cv.hline(7, 120, 31, glass[5])    # bright sky-blue upper waist accent
        cv.hline(7, 120, 32, blue[5])
        cv.hline(7, 120, 33, white[6])    # crisp white pinstripe
        cv.hline(7, 120, 34, blue[4])
        cv.hline(7, 120, 35, blue[3])
        cv.hline(7, 120, 36, blue[2])
        cv.hline(7, 120, 37, blue[2])
        cv.hline(7, 120, 38, navy[2])
        cv.hline(8, 120, 39, navy[0])
        panel_seam_c = navy[1]
        rear_out_c = navy[0]
    else:
        # Dark-Red / Cream Sightseeing Tour Bus
        cv.hline(7, 120, 29, cream[6])
        cv.hline(7, 120, 30, cream[5])
        cv.hline(7, 120, 31, yellow[4])   # classic gold tour waist pinstripe
        cv.hline(20, 98, 31, yellow[5])
        cv.hline(7, 120, 32, red[4])
        cv.hline(7, 120, 33, red[3])
        cv.hline(7, 120, 34, maple[3])
        cv.hline(7, 120, 35, maple[3])
        cv.hline(7, 120, 36, maple[2])
        cv.hline(7, 120, 37, maple[1])
        cv.hline(7, 120, 38, maple[1])
        cv.hline(8, 120, 39, maple[0])
        panel_seam_c = maple[0]
        rear_out_c = maple[0]

    # Helper: wrap-around dark glass with sky sheen + warm interior ceiling/handrail/seat glint
    def paint_bus_glass(
        gx0: int,
        gy0: int,
        gx1: int,
        gy1: int,
        *,
        hopper: bool = True,
        curtains: bool = False,
    ) -> None:
        for gy in range(gy0, gy1 + 1):
            for gx in range(gx0, gx1 + 1):
                c = glass[0] if (gy >= gy0 + 4 or gy == gy0) else glass[1]
                # Warm lit interior seatback silhouettes along lower window edge
                if gy >= gy1 - 1 and ((gx - gx0) % 4 in (1, 2)):
                    c = cha[4] if not curtains else red[2]
                # Warm golden interior ceiling lamp / strap glint inside cabin
                if gy == gy0 + 1 and ((gx - gx0) % 6 in (2, 3)):
                    c = cream[5] if not curtains else yellow[4]
                elif gy in (gy0 + 4, gy0 + 5) and ((gx - gx0) % 7 == 4):
                    c = orange[3]  # warm interior grab-strap / reading glint
                # Crisp diagonal pale-cyan exterior sky reflection streak
                d = (gx - gx0) + (gy - gy0)
                if d in (3, 4):
                    c = glass[4]
                elif d == 5:
                    c = glass[5]
                cv.set(gx, gy, c)
        # Specular sky pinpoint near top-left of pane
        cv.set(gx0 + 2, gy0, glass[6])
        if curtains:
            # Pleated warm cream/burgundy tour coach window curtains at side edges
            for cy_c in range(gy0 + 1, gy1):
                cv.set(gx0, cy_c, kinari[3] if cy_c != gy0 + 4 else yellow[4])
                cv.set(gx1, cy_c, kinari[2] if cy_c != gy0 + 4 else yellow[4])
        elif hopper and (gy1 - gy0) >= 6:
            # Horizontal upper sliding transom window bar on Japanese city bus
            cv.hline(gx0, gx1, gy0 + 2, kuro[2])

    if not is_tour:
        # City/Metropolitan Bus ('a' & 'b'):
        # 5 wrap-around dark passenger window bays + Center Sliding Door + Front Folding Door
        passenger_bays = [
            (10, 24),   # Bay 1 (rear high engine-deck window)
            (26, 39),   # Bay 2
            (41, 54),   # Bay 3 (ahead of center sliding door)
            (70, 84),   # Bay 4
            (86, 101),  # Bay 5 (forward passenger bay with side orange LED sign)
        ]
        for bx0, bx1 in passenger_bays:
            paint_bus_glass(bx0, 21, bx1, 28, hopper=True, curtains=False)
            cv.vline(bx0 - 1, 34, 38, panel_seam_c)

        # Side Electronic Orange LED Route Board inside Bay 5 upper-right (x=92..100, y=21..23)
        cv.rect(92, 21, 100, 23, kuro[0])
        for lx in (93, 95, 96, 98, 99):
            cv.set(lx, 22, orange[5] if lx < 96 else yellow[4])

        # Center Sliding Door (中扉, x=56..68, y=20..38) + Exterior Upper Sliding Track Rail
        cv.hline(45, 69, 19, steel[3])  # exterior sliding door guide rail above window
        cv.hline(56, 68, 19, steel[5])
        cv.rect(56, 20, 68, 38, kuro[1])
        cv.vline(55, 20, 38, kuro[0])
        cv.vline(69, 20, 38, kuro[0])
        paint_bus_glass(57, 21, 61, 35, hopper=False)
        paint_bus_glass(63, 21, 67, 35, hopper=False)
        cv.vline(62, 20, 38, kuro[0])   # center rubber door seal
        # Warm orange/yellow interior ADA grab bars visible through sliding door glass
        cv.vline(58, 27, 34, orange[4])
        cv.vline(66, 27, 34, orange[4])
        cv.hline(57, 61, 36, kuro[2])
        cv.hline(63, 67, 36, kuro[2])
        cv.hline(57, 67, 38, yellow[4])  # non-step yellow safety boarding sill

        # Japanese Non-Step Bus blue/white accessibility decal beside center door (x=71..72, y=29..30)
        cv.rect(71, 29, 72, 30, blue[4])
        cv.set(71, 29, white[6])
        if variant == "a":
            # Green Toei ginkgo emblem accent on white front-mid panel (x=100..101, y=29..30)
            cv.set(100, 29, green[4])
            cv.set(101, 29, green[3])
            cv.set(100, 30, teal[3])
    else:
        # Tour Bus ('c'): Continuous panoramic dark glass bays with warm curtains + underfloor luggage bays
        tour_bays = [
            (10, 24),
            (26, 40),
            (42, 56),
            (58, 72),
            (74, 88),
            (90, 101),
        ]
        for bx0, bx1 in tour_bays:
            paint_bus_glass(bx0, 21, bx1, 28, hopper=False, curtains=True)
        # Underfloor charter luggage compartment bay doors (x=42..84, y=33..38)
        for lx0 in (42, 56, 70):
            cv.vline(lx0, 33, 38, maple[0])
            cv.hline(lx0 + 5, lx0 + 8, 34, steel[5])  # chrome luggage latch handle
        cv.vline(84, 33, 38, maple[0])

    # Front Folding Door (前扉, x=104..112, y=20..38) — 2-leaf bi-fold boarding door
    cv.rect(104, 20, 112, 38, kuro[1])
    cv.vline(103, 20, 38, kuro[0])
    cv.vline(113, 20, 38, kuro[0])
    paint_bus_glass(105, 21, 107, 35, hopper=False)
    paint_bus_glass(109, 21, 111, 35, hopper=False)
    cv.vline(108, 20, 38, kuro[0])      # central bi-fold hinge seal
    cv.vline(106, 28, 33, orange[4])    # warm interior boarding handrail glint
    cv.hline(105, 107, 36, kuro[2])
    cv.hline(109, 111, 36, kuro[2])
    cv.hline(105, 111, 38, yellow[4] if not is_tour else cream[4])

    # 5. Orange LED Destination Board Above Steep Front Windshield + Vertical Right Front Face
    # Narrow front quarter pillar & driver side peep glass (x=114..116, y=21..28)
    paint_bus_glass(114, 22, 116, 28, hopper=False)

    # Prominent Orange LED Destination Board ABOVE Windshield (x=115..120, y=18..20)
    cv.rect(115, 18, 120, 20, kuro[0])
    cv.set(116, 19, orange[5])
    cv.set(117, 19, yellow[5])  # glowing route number LED
    cv.set(118, 19, orange[4])
    cv.set(119, 19, yellow[4])  # glowing destination kanji LEDs
    cv.set(116, 20, orange[2])
    cv.set(118, 20, orange[2])

    # Steep Wrap-Around Front 3/4 Windshield (x=117..121, y=21..29)
    cv.vline(117, 21, 29, kuro[1])      # steep front A-pillar
    cv.vline(118, 21, 28, glass[2])
    cv.vline(119, 21, 28, glass[4])
    cv.vline(120, 21, 28, glass[5])
    cv.set(119, 22, glass[6])           # bright sky highlight on steep windshield
    cv.set(120, 23, glass[6])
    cv.set(118, 27, cream[4])           # warm dashboard glow inside windshield
    cv.vline(121, 23, 28, glass[3])     # vertical right glass wrap edge
    cv.hline(117, 121, 29, kuro[1])     # horizontal front wiper cowl
    cv.set(119, 29, steel[3])           # wiper arm glint

    # Strictly Vertical Right-Facing Front Face (x=118..121, y=30..40 — ZERO isometric skew!)
    if variant == "a":
        cv.rect(118, 30, 120, 30, white[6])
        cv.rect(118, 31, 120, 32, orange[4])
        cv.rect(118, 33, 120, 37, green[3])
        cv.set(120, 32, yellow[5])      # front Toei crest badge pinpoint
        cv.vline(121, 30, 37, green[0])
    elif variant == "b":
        cv.rect(118, 30, 120, 30, white[6])
        cv.rect(118, 31, 120, 32, blue[5])
        cv.rect(118, 33, 120, 37, blue[3])
        cv.set(120, 32, white[6])
        cv.vline(121, 30, 37, navy[0])
    else:
        cv.rect(118, 30, 120, 30, cream[6])
        cv.rect(118, 31, 120, 31, yellow[4])
        cv.rect(118, 32, 120, 37, red[3])
        cv.set(120, 32, yellow[5])
        cv.vline(121, 30, 37, maple[0])

    # Crisp dual LED front headlamps + amber turn signal + horizontal front bumper
    cv.rect(119, 34, 120, 35, white[6])
    cv.set(121, 34, glass[6])
    cv.set(121, 35, white[6])
    cv.set(119, 36, orange[4])
    cv.set(120, 36, orange[5])
    cv.rect(118, 38, 121, 40, kuro[1])
    cv.hline(118, 121, 38, steel[3])
    cv.hline(118, 121, 40, ink[0])

    # Iconic protruding Japanese transit front mirror arm (x=121..123, y=19..24)
    cv.hline(121, 123, 19, kuro[1])
    cv.vline(123, 20, 24, kuro[1])
    cv.set(123, 21, steel[4])

    # 6. Rear Left Profile, Engine Cooling Louvers & Vertical Taillight Cluster (x=6..21)
    cv.vline(7, 20, 38, rear_out_c)
    cv.vline(8, 21, 28, glass[1])       # wrap-around rear window edge
    cv.vline(9, 21, 28, kuro[1])
    cv.set(8, 19, red[4])               # upper rear high-mount brake lamp
    # Rear taillight cluster (x=7..8, y=31..36)
    cv.rect(7, 31, 8, 32, red[4])
    cv.set(7, 31, red[5])
    cv.rect(7, 33, 8, 34, orange[4])
    cv.set(7, 35, white[6])
    cv.set(8, 35, cw[4])
    cv.rect(7, 36, 8, 36, red[3])
    # Rear bumper
    cv.rect(6, 38, 9, 39, kuro[1])
    cv.hline(6, 9, 38, steel[3])

    # Rear Engine Louver Grille (x=12..20, y=34..37)
    louver_bg = green[2] if variant == "a" else (blue[2] if variant == "b" else maple[2])
    cv.rect(12, 34, 20, 37, louver_bg)
    for ly in (34, 36):
        cv.hline(13, 19, ly, rear_out_c)
    cv.vline(16, 34, 37, louver_bg)

    # Amber side marker reflectors along lower skirt
    for mx in (22, 46, 78, 115):
        cv.set(mx, 35, orange[4])

    # 7. Two Crisp 11x11 Commercial Tires on Strictly Horizontal Axle (cy=38 -> ground y=43)
    _draw_bus_wheel(cv, 31, 38, R, is_front=False)
    _draw_bus_wheel(cv, 94, 38, R, is_front=True)

    return cv.im


# =============================================================================
# 3. PREVIEW SHEET & STRICT PALETTE VERIFICATION
# =============================================================================


def _render_4x(im: Image.Image) -> Image.Image:
    return im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)


def build_preview_sheet_4x(
    variants: list[tuple[str, Image.Image]],
    R: dict[str, list[RGBA]],
) -> Image.Image:
    """Compose all 5 variants at 1x on dark asphalt (`asphalt`/`lane` palette colors), then scale 4x."""
    asphalt = R["asphalt"]
    tarmac = R["tarmac"]
    lane = R["lane"]
    cw = R["coolwhite"]

    # 1x layout: width 304px, height 124px -> 4x = 1216x496
    pw, ph = 304, 124
    sheet = Canvas(pw, ph)

    # Textured dark asphalt road background (100% locked fable-city palette)
    for y in range(ph):
        base = asphalt[1] if (y % 16 != 0) else tarmac[0]
        sheet.hline(0, pw - 1, y, base)
        for x in range(pw):
            if (x * 7 + y * 13) % 29 == 0:
                sheet.set(x, y, asphalt[2])
            elif (x * 11 + y * 5) % 37 == 0:
                sheet.set(x, y, asphalt[0])

    # Subtle dashed white/grey road lane markings between rows
    for dash_x in range(12, pw - 12, 18):
        sheet.hline(dash_x, min(dash_x + 9, pw - 13), 48, lane[3])
        sheet.hline(dash_x, min(dash_x + 9, pw - 13), 114, lane[2])

    # Top row: Police variants ('a' & 'b')
    # Bottom row: Bus variants ('a', 'b' & 'c' arranged cleanly across 2 lanes)
    # Wait: 3 buses of width 128 -> place Police A & Police B on row 1, Bus A & Bus B on row 2, Bus C centered or 2-col grid!
    # Even cleaner 1x layout (width 288, height 168 -> 4x = 1152x672):
    pw, ph = 288, 168
    sheet = Canvas(pw, ph)
    for y in range(ph):
        base = asphalt[1] if (y % 24 != 0) else asphalt[0]
        sheet.hline(0, pw - 1, y, base)
        for x in range(pw):
            if (x * 7 + y * 13) % 29 == 0:
                sheet.set(x, y, tarmac[1])
            elif (x * 11 + y * 5) % 41 == 0:
                sheet.set(x, y, asphalt[0])

    # Crisp road lane divider lines
    for ly in (46, 106, 162):
        for dash_x in range(10, pw - 10, 20):
            sheet.hline(dash_x, min(dash_x + 10, pw - 11), ly, lane[4])

    placements = [
        # Row 1 (y=10): Police A (left), Police B (right)
        (variants[0][1], 32, 10, R["red"][4]),
        (variants[1][1], 168, 10, R["blue"][4]),
        # Row 2 (y=54): Bus A (Tokyo Toei, left), Bus B (Sky-Blue Metro, right)
        (variants[2][1], 10, 54, R["green"][4]),
        (variants[3][1], 150, 54, R["blue"][5]),
        # Row 3 (y=112): Bus C (Dark-Red/Cream Tour, centered)
        (variants[4][1], 80, 112, R["red"][3]),
    ]

    for sprite, ox, oy, badge_c in placements:
        # Small color indicator Pip above-left of each vehicle
        sheet.rect(ox + 2, oy + 2, ox + 5, oy + 3, badge_c)
        sheet.set(ox + 2, oy + 2, cw[5])
        sheet.im.alpha_composite(sprite, (ox, oy))

    return _render_4x(sheet.im)


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    tmp_verify_dir = out_dir / ".tmp_verify_b2"
    pieces_dir.mkdir(parents=True, exist_ok=True)
    tmp_verify_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)
    R = _get_ramps()

    all_variants: list[tuple[str, Image.Image, tuple[int, int], bool]] = [
        ("jp-veh-police-jp-a", draw_jp_police("a"), (80, 32), True),
        ("jp-veh-police-jp-b", draw_jp_police("b"), (80, 32), False),
        ("jp-veh-bus-jp-a", draw_jp_bus("a"), (128, 48), True),
        ("jp-veh-bus-jp-b", draw_jp_bus("b"), (128, 48), False),
        ("jp-veh-bus-jp-c", draw_jp_bus("c"), (128, 48), False),
    ]

    reports: list[tuple[str, SpriteReport, Path]] = []
    try:
        for stem, im, expected_size, save_canonical in all_variants:
            assert im.size == expected_size, f"{stem}: expected {expected_size}, got {im.size}"
            target_1x = (pieces_dir / f"{stem}.png") if save_canonical else (tmp_verify_dir / f"{stem}.png")
            im.save(target_1x)

            if save_canonical:
                out_4x = out_dir / f"{stem}_4x.png"
                _render_4x(im).save(out_4x)

            rep = verify_sprite(
                target_1x,
                allowed_rgb,
                forbid_pure_black=True,
                check_craft=True,
            )
            reports.append((stem, rep, target_1x))
            print(
                f"[{stem}] size={rep.width}x{rep.height} ({rep.width // 16}x{rep.height // 16} tiles) | "
                f"ok={rep.ok} | pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pure_black={rep.pure_black_pixels} | opaque={rep.opaque_pixels} "
                f"colors={rep.unique_colors} | dL_span={rep.oklab_dl_span:.2f} "
                f"adj_dL={rep.adj_oklab_dl:.2f} | dark_outline={rep.dark_outline_ratio:.2f} "
                f"flat_rect={rep.flat_rect_ratio:.2f} | sha256={rep.pixel_sha256}"
            )
            if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
                raise SystemExit(f"Verification FAILED for {stem}: {rep.errors}")

        # Save combined 5-variant dark asphalt preview sheet (4x) and verify its palette too
        preview_4x_path = out_dir / "preview_jp_b2_4x.png"
        preview_4x = build_preview_sheet_4x([(s, im) for s, im, _, _ in all_variants], R)
        preview_4x.save(preview_4x_path)
        prev_rep = verify_sprite(preview_4x_path, allowed_rgb, forbid_pure_black=True)
        print(
            f"[preview_jp_b2_4x] size={prev_rep.width}x{prev_rep.height} | "
            f"pv={prev_rep.palette_violations} av={prev_rep.alpha_violations} "
            f"pure_black={prev_rep.pure_black_pixels} | ok={prev_rep.ok}"
        )
        if not prev_rep.ok:
            raise SystemExit(f"Preview sheet palette check failed: {prev_rep.errors}")
    finally:
        shutil.rmtree(tmp_verify_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
