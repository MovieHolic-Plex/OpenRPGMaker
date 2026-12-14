#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Modern Campus Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 modern campus vehicle chassis
(4 variants total, facing right +x, 100% 0-degree horizontal roof/hood/beltline/sill
edges, generous sunlit flat top roof planes >= 20-24% height, zero diagonal/isometric
skew, crisp dark-indigo ground contact shadow using ink[0], ZERO #000000):

  1. mc-veh-campus-bus (112x48, 7x3 tiles) — draw_campus_bus(variant="a"|"b")
     - pieces/mc-veh-campus-bus-a.png:
         University electric shuttle bus facing right — crisp cream-white body with
         royal navy & gold collegiate waist stripe, spacious sunlit flat 3/4 roof deck
         with twin rooftop AC pods & escape hatches (>= 24% height), panoramic tinted
         passenger windows, LED route sign above windshield, folding front door,
         crisp rubber tires.
     - pieces/mc-veh-campus-bus-b.png:
         Crimson-and-cream campus festival / sports team bus with rooftop luggage rack
         & AC unit, warm amber LED destination board, mid-ship & front double doors.

  2. mc-veh-patrol-cart (64x32, 4x2 tiles) — draw_patrol_cart(variant="a"|"b")
     - pieces/mc-veh-patrol-cart-a.png:
         Open-sided campus security electric utility golf-cart facing right — sunlit
         flat white canopy roof with blue/amber mini lightbar, open cab showing
         steering wheel & bench seats, navy security side panel, compact rear cargo
         bed, rubber tires.
     - pieces/mc-veh-patrol-cart-b.png:
         Campus groundskeeping/maintenance electric utility cart — forest-green body,
         cream canopy roof, wooden flatbed loaded with backpack leaf-blower/tool crate
         & safety-orange traffic cones.

Also saves 4x nearest-neighbor preview sheet:
  - preview_mc_b1_4x.png (all 4 variants arranged on campus roadway & brick walkway)

Verifies every PNG against fable-city.json via objectgen_v2.palette.verify_sprite
(pv=0, av=0, blk=0, check_craft=True).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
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

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.clear(x, y)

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


def _draw_indigo_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    rows: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Crisp dark-indigo grounded contact shadow using ink[0] (#1a1226) + ink[1] tips."""
    ink = R["ink"]
    if rows == 4:
        cv.hline(x0 + 3, x1 - 3, y_top, ink[0])
        cv.hline(x0 + 1, x1 - 1, y_top + 1, ink[0])
        cv.hline(x0, x1, y_top + 2, ink[0])
        cv.set(x0, y_top + 2, ink[1])
        cv.set(x1, y_top + 2, ink[1])
        cv.hline(x0 + 2, x1 - 2, y_top + 3, ink[0])
        cv.set(x0 + 2, y_top + 3, ink[1])
        cv.set(x1 - 2, y_top + 3, ink[1])
    else:
        cv.hline(x0 + 4, x1 - 4, y_top, ink[0])
        cv.hline(x0 + 2, x1 - 2, y_top + 1, ink[0])
        cv.hline(x0, x1, y_top + 2, ink[0])
        cv.set(x0, y_top + 2, ink[1])
        cv.set(x1, y_top + 2, ink[1])
        cv.hline(x0 + 1, x1 - 1, y_top + 3, ink[0])
        cv.set(x0 + 1, y_top + 3, ink[1])
        cv.set(x1 - 1, y_top + 3, ink[1])
        cv.hline(x0 + 4, x1 - 4, y_top + 4, ink[0])
        cv.set(x0 + 4, y_top + 4, ink[1])
        cv.set(x1 - 4, y_top + 4, ink[1])


def _draw_bus_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    arch_top: RGBA,
    arch_lip: RGBA,
    is_rear_dual: bool = False,
) -> None:
    """Crisp 11x11 heavy-duty transit bus rubber tire + ventilated steel/alloy wheel."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    cw = R["coolwhite"]
    white = R["white"]

    # Strictly 0-degree horizontal sculpted wheel-arch lip above wheelhouse
    cv.hline(cx - 5, cx + 5, cy - 7, arch_top)
    cv.hline(cx - 6, cx + 6, cy - 6, arch_lip)
    cv.set(cx - 6, cy - 5, arch_lip)
    cv.set(cx + 6, cy - 5, arch_lip)

    # Recessed dark wheelhouse void above tire
    for dy in range(-5, 2):
        for dx in range(-6, 7):
            if dx * dx + dy * dy <= 38:
                cv.set(cx + dx, cy + dy, ink[0])

    # 11x11 circular heavy transit rubber tire (dx,dy in -5..5, r^2 <= 29 -> touches cy+5 = 43)
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            r2 = dx * dx + dy * dy
            if r2 <= 29:
                if dy >= 4 or dx >= 4 or r2 >= 25:
                    c = kuro[0]
                elif dy <= -3 and dx <= 2:
                    c = asphalt[3] if (dx + dy) % 2 == 0 else asphalt[2]
                elif dy <= -1 and dx <= -2:
                    c = asphalt[2]
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # 7x7 ventilated heavy transit steel/alloy disc rim
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 10:
                cv.set(cx + dx, cy + dy, steel[4] if (dx + dy) <= 0 else steel[3])

    # Bright lug-nut ring & ventilation hand-holes
    for sx, sy in [(-2, -1), (-1, -2), (0, -2), (1, -2), (-2, 0), (-2, 1)]:
        cv.set(cx + sx, cy + sy, cw[5])
    for sx, sy in [(2, 0), (2, 1), (1, 2), (0, 2), (-1, 2), (2, -1)]:
        cv.set(cx + sx, cy + sy, steel[5])
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        cv.set(cx + sx, cy + sy, steel[1])

    # Center planetary axle hub (deeper dish on rear dual axle)
    if is_rear_dual:
        cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, kuro[2])
        cv.set(cx, cy, steel[5])
        cv.set(cx - 1, cy - 1, white[5])
    else:
        cv.hline(cx - 1, cx + 1, cy, steel[5])
        cv.vline(cx, cy - 1, cy + 1, steel[5])
        cv.set(cx, cy, kuro[2])
        cv.set(cx, cy - 1, white[6])


def _draw_cart_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    arch_top: RGBA,
    arch_lip: RGBA,
) -> None:
    """Crisp 9x9 utility golf-cart balloon turf rubber tire + 4-lug alloy hub."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    cw = R["coolwhite"]

    # Horizontal sculpted fender lip directly above wheelhouse
    cv.hline(cx - 3, cx + 3, cy - 5, arch_top)
    cv.hline(cx - 4, cx + 4, cy - 4, arch_lip)

    # Recessed dark wheelhouse void
    for dy in range(-3, 1):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 22:
                cv.set(cx + dx, cy + dy, ink[0])

    # 9x9 circular balloon turf tire (dx,dy in -4..4, r^2 <= 18 -> touches cy+4 = 27)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 18:
                if dy == 4 or dx == 4:
                    c = kuro[0]
                elif dy <= -2 and dx <= 1:
                    c = asphalt[2]
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # 5x5 bright silver 4-spoke utility cart rim
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.set(cx + dx, cy + dy, steel[4])
    for sx, sy in [(-1, -1), (0, -2), (-2, 0), (1, -1)]:
        cv.set(cx + sx, cy + sy, cw[5])
    for sx, sy in [(-1, -2), (1, -2), (-2, 1), (1, 2)]:
        cv.set(cx + sx, cy + sy, steel[2])
    cv.set(cx, cy, kuro[2])


def _draw_tinted_bus_window(
    cv: Canvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    R: dict[str, list[RGBA]],
    *,
    seat_tint: RGBA,
    headrest_c: RGBA,
) -> None:
    """Panoramic dark-tinted transit bus glass with sky reflections & interior seats."""
    glass = R["glass"]
    kuro = R["kuro"]
    cw = R["coolwhite"]

    # Top dark rubber gasket & lower sill shadow
    cv.hline(x0, x1, y0, kuro[1])
    cv.hline(x0, x1, y1, kuro[2])

    # Tinted panoramic glass fill broken into horizontal sky-gradient bands
    for y in range(y0 + 1, y1):
        dy = y - (y0 + 1)
        if dy <= 1:
            base = glass[1]
        elif dy <= 3:
            base = glass[2]
        elif dy <= 5:
            base = glass[1]
        else:
            base = glass[0]
        cv.hline(x0, x1, y, base)

    # Interior silhouettes of 2 high-back transit passenger seats behind glass
    for sx in (x0 + 2, x0 + (x1 - x0) // 2 + 1):
        if sx + 3 <= x1 - 1:
            cv.rect(sx, y1 - 3, sx + 2, y1 - 1, seat_tint)
            cv.hline(sx, sx + 1, y1 - 4, headrest_c)

    # Upper hopper-vent horizontal bar & crisp diagonal-free specular sky sheen clusters
    cv.hline(x0 + 1, x1 - 1, y0 + 2, glass[3])
    for rx in range(x0 + 2, x1 - 3, 6):
        cv.hline(rx, min(x1 - 2, rx + 2), y0 + 1, glass[5])
        cv.set(rx, y0 + 3, glass[4])
    if x1 - x0 >= 8:
        cv.hline(x0 + 2, x0 + 4, y0 + 1, cw[5])
        cv.hline(x1 - 4, x1 - 2, y0 + 4, glass[4])


def draw_campus_bus(variant: str = "a") -> Image.Image:
    """Draw 112x48 (7x3 tiles) Type C orthographic 3/4 modern campus shuttle bus facing right.

    Variants:
      - 'a': University electric shuttle bus — cream-white body, royal navy & gold
             collegiate waist stripe, twin rooftop EV/AC pods & hatches, LED route sign,
             folding front door.
      - 'b': Crimson-and-cream campus festival / sports team bus — varsity crimson & warm
             cream livery, rooftop team luggage rack & AC unit, warm amber LED destination
             board, mid-ship & front double doors.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported campus bus variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(112, 48)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    navy = R["navy"]
    blue = R["blue"]
    teal = R["teal"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    maple = R["maple"]
    brick = R["brick"]
    cedar = R["cedar"]
    straw = R["straw"]

    # 1. Crisp dark-indigo ground contact shadow (y=41..45, x=5..107, ink[0] primary)
    _draw_indigo_contact_shadow(cv, 5, 107, 41, 5, R)

    # 2. Spacious Sunlit Flat 3/4 Roof Deck (y=5..16 -> 12px tall = 25.0% of 48px canvas,
    #    29.3% of 41px vehicle height; strictly 0-deg horizontal north & south edges!)
    if variant == "a":
        roof_sel = kawara[3]
        roof_hi = white[6]
        roof_bright = cream[6]
        roof_mid = white[5]
        roof_rib = cw[4]
        roof_seam = cw[2]
        cant_rail = cream[6]
        gutter_c = kawara[2]
    else:
        roof_sel = cream[2]
        roof_hi = cream[6]
        roof_bright = white[6]
        roof_mid = cream[5]
        roof_rib = cream[4]
        roof_seam = cream[3]
        cant_rail = cream[6]
        gutter_c = maple[2]

    # Strictly 0-degree horizontal roof north sel-out edge (y=5)
    cv.hline(8, 103, 5, roof_sel)
    cv.hline(6, 7, 6, roof_sel)
    cv.hline(104, 105, 6, roof_sel)

    # Flat sunlit 3/4 roof deck fill (y=6..15) with anti-slip longitudinal ribs & panel seams
    for ry in range(6, 16):
        x_left = 7 if ry == 6 else (6 if ry in (7, 15) else 5)
        x_right = 104 if ry == 6 else (105 if ry in (7, 15) else 106)
        if ry in (6, 7):
            rc = roof_hi
        elif ry in (8, 11, 13):
            rc = roof_rib
        elif ry == 15:
            rc = cant_rail
        else:
            rc = roof_mid
        cv.hline(x_left, x_right, ry, rc)

    # Break longitudinal ribs & add sunlit clusters so roof reads crisp and non-monolithic
    for sx in (14, 32, 50, 68, 86):
        cv.hline(sx, sx + 8, 7, roof_bright)
        cv.hline(sx + 3, sx + 10, 10, roof_hi)
        cv.hline(sx + 1, sx + 7, 14, roof_bright)
    # Transverse roof sheet-metal expansion seams
    for tx in (20, 41, 60, 82, 96):
        cv.vline(tx, 6, 14, roof_seam)
        cv.set(tx + 1, 6, roof_hi)

    # Left/right perimeter sel-out on roof corners
    cv.vline(5, 8, 14, roof_sel)
    cv.vline(106, 8, 14, roof_sel)
    # Strictly 0-degree horizontal south roof cant-rail gutter moulding (y=16)
    cv.hline(5, 106, 16, gutter_c)
    cv.hline(7, 104, 15, cant_rail)

    # 2b. Rooftop Pods, Luggage Rack & Escape Hatches (y=3..14)
    if variant == "a":
        # Rear streamlined EV HVAC pod (x=17..37, y=3..12)
        cv.hline(19, 35, 3, kawara[3])
        cv.hline(18, 36, 4, white[6])
        cv.rect(17, 5, 37, 9, white[5])
        cv.hline(18, 36, 5, white[6])
        # Twin circular dark condenser fan grilles on pod top
        for fx in (20, 29):
            cv.rect(fx, 6, fx + 5, 8, kuro[2])
            cv.hline(fx + 1, fx + 4, 7, kuro[0])
            cv.set(fx + 2, 7, steel[3])
            cv.set(fx + 3, 6, steel[4])
        # Pod south vertical cheek + dark roof cast shadow
        cv.hline(17, 37, 10, cw[3])
        cv.hline(18, 36, 11, navy[3])  # electric shuttle navy pod trim
        cv.hline(18, 37, 12, cw[1])
        cv.vline(17, 5, 10, kawara[3])
        cv.vline(37, 5, 10, kawara[3])

        # Front EV Battery & Climate Pod (x=61..84, y=3..12)
        cv.hline(63, 82, 3, kawara[3])
        cv.hline(62, 83, 4, white[6])
        cv.rect(61, 5, 84, 9, white[5])
        cv.hline(62, 83, 5, white[6])
        # Louvered battery cooling vents + teal EV status bar
        for vx in range(64, 77, 3):
            cv.vline(vx, 6, 8, steel[2])
            cv.vline(vx + 1, 6, 8, cw[4])
        cv.rect(78, 6, 82, 8, teal[3])
        cv.hline(79, 81, 7, teal[5])
        cv.hline(61, 84, 10, cw[3])
        cv.hline(62, 83, 11, navy[3])
        cv.hline(62, 84, 12, cw[1])
        cv.vline(61, 5, 10, kawara[3])
        cv.vline(84, 5, 10, kawara[3])

        # Twin square rooftop emergency escape hatches (x=44..52 and x=89..96, y=8..13)
        for hx0, hx1 in ((44, 52), (89, 96)):
            cv.rect(hx0, 8, hx1, 12, cw[3])
            cv.hline(hx0 + 1, hx1 - 1, 8, white[6])
            cv.rect(hx0 + 1, 9, hx1 - 1, 11, white[5])
            cv.hline(hx0 + 3, hx1 - 3, 10, red[3])  # emergency latch handle
            cv.hline(hx0 + 1, hx1, 13, cw[1])
    else:
        # Variant 'b': Extended Rooftop Team Luggage / Festival Gear Rack (x=15..55, y=3..13)
        # Tubular brushed-steel perimeter rail + slatted rack floor
        cv.hline(16, 54, 3, steel[2])
        cv.hline(15, 55, 4, steel[5])
        cv.rect(16, 5, 54, 11, cream[4])
        for rx in range(18, 53, 4):
            cv.vline(rx, 5, 11, steel[3])

        # Strapped athletic equipment duffel bags & festival cases inside roof rack:
        # 1) Crimson & gold team gear trunk (x=18..28, y=4..10)
        cv.hline(19, 27, 4, maple[1])
        cv.rect(18, 5, 28, 8, red[3])
        cv.hline(19, 27, 5, red[4])
        cv.hline(18, 28, 9, maple[2])
        cv.vline(21, 5, 9, yellow[4])
        cv.vline(25, 5, 9, yellow[4])

        # 2) Royal navy duffel bag (x=30..40, y=5..10)
        cv.hline(31, 39, 5, navy[1])
        cv.rect(30, 6, 40, 8, navy[4])
        cv.hline(31, 39, 6, navy[5])
        cv.hline(30, 40, 9, navy[2])
        cv.vline(35, 6, 9, white[5])

        # 3) Warm tan canvas/instrument case (x=42..52, y=4..10)
        cv.hline(43, 51, 4, cedar[2])
        cv.rect(42, 5, 52, 8, cedar[5])
        cv.hline(43, 51, 5, cedar[6])
        cv.hline(42, 52, 9, cedar[3])
        cv.vline(45, 5, 9, straw[5])
        cv.vline(49, 5, 9, straw[5])

        # South tubular chrome rail of roof rack + roof shadow
        cv.hline(15, 55, 11, cw[5])
        cv.hline(15, 55, 12, steel[2])
        cv.hline(16, 55, 13, cream[2])
        for px in (16, 29, 41, 54):
            cv.vline(px, 4, 12, steel[4])

        # Forward Heavy-Duty Coach Rooftop AC Unit (x=62..86, y=3..12)
        cv.hline(64, 84, 3, cream[2])
        cv.hline(63, 85, 4, cream[6])
        cv.rect(62, 5, 86, 9, cream[5])
        cv.hline(63, 85, 5, white[6])
        for fx in (65, 75):
            cv.rect(fx, 6, fx + 6, 8, kuro[2])
            cv.hline(fx + 1, fx + 5, 7, kuro[0])
            cv.set(fx + 3, 7, steel[4])
        cv.hline(62, 86, 10, maple[3])
        cv.hline(63, 85, 11, red[3])
        cv.hline(63, 86, 12, cream[2])
        cv.vline(62, 5, 10, cream[2])
        cv.vline(86, 5, 10, cream[2])

        # Front square roof hatch (x=90..97, y=8..13)
        cv.rect(90, 8, 97, 12, cream[3])
        cv.hline(91, 96, 8, white[6])
        cv.rect(91, 9, 96, 11, cream[5])
        cv.hline(92, 95, 10, red[3])
        cv.hline(91, 97, 13, cream[2])

    # 3. Bus Side Body Shell, Upper Header, Greenhouse & Livery (y=17..40, x=5..107)
    if variant == "a":
        # Upper header fascia above windows (y=17..18)
        cv.hline(6, 106, 17, white[6])
        cv.hline(6, 106, 18, cream[5])
        # Blacked-out panoramic greenhouse band background (y=19..28)
        cv.rect(6, 19, 106, 28, kuro[1])

        # Rear wrap-around window (x=6..9, y=20..27) + high-mount LED brake lamp
        cv.hline(6, 7, 18, red[4])
        cv.rect(6, 20, 9, 27, glass[1])
        cv.vline(7, 21, 25, glass[4])

        # 4 spacious panoramic tinted passenger windows (x=12..74, y=19..28)
        for wx0, wx1 in ((12, 25), (28, 42), (45, 59), (62, 74)):
            _draw_tinted_bus_window(
                cv, wx0, wx1, 19, 28, R, seat_tint=navy[2], headrest_c=navy[4]
            )
            # Slim anodized window pillar highlight next to each bay
            cv.vline(wx1 + 1, 19, 28, kuro[2])

        # Side electronic LED route board above driver/ boarding zone (x=76..86, y=18..20)
        cv.rect(76, 18, 86, 20, ink[0])
        for lx in (77, 79, 80, 82, 84, 85):
            cv.set(lx, 19, teal[5] if lx < 81 else yellow[5])
        # Driver's sliding cab side window (x=76..86, y=21..28)
        _draw_tinted_bus_window(
            cv, 76, 86, 21, 28, R, seat_tint=kuro[3], headrest_c=steel[4]
        )
        cv.vline(81, 22, 27, kuro[2])  # driver sliding pane divider

        # Front Overhead LED Route Sign above 3/4 Wrap-around Windshield (x=97..106, y=17..19)
        cv.rect(97, 17, 106, 19, ink[0])
        cv.hline(98, 100, 18, teal[5])    # crisp route number badge
        cv.hline(102, 105, 18, yellow[5])  # scrolling destination pixels

        # Wrap-around 3/4 Front Windshield (x=99..107, y=20..28) framed by body-color A-pillar
        cv.vline(97, 17, 36, white[6])
        cv.vline(98, 17, 28, cream[4])
        for wy in range(20, 29):
            c_w = glass[2] if wy <= 23 else (glass[1] if wy <= 26 else glass[0])
            cv.hline(99, 106, wy, c_w)
        cv.vline(104, 21, 26, glass[5])
        cv.vline(105, 21, 25, cw[5])
        cv.hline(100, 103, 21, glass[4])
        # Steering wheel & dash silhouette inside windshield
        cv.hline(101, 103, 26, kuro[2])
        cv.set(100, 25, steel[4])

        # Lower Body Cream-White Panels + Royal Navy & Gold Collegiate Waist Stripe (y=29..40)
        cv.hline(5, 107, 29, white[6])     # crisp 0-deg horizontal beltline trim
        cv.hline(5, 107, 30, yellow[4])    # upper collegiate gold pinstripe
        cv.hline(5, 107, 31, navy[3])      # royal navy waist stripe top
        cv.hline(5, 107, 32, navy[2])      # royal navy waist stripe base
        cv.hline(5, 107, 33, yellow[3])    # lower collegiate gold pinstripe

        # University crest / shield emblem & gold breaks along navy waist band
        cv.rect(47, 30, 51, 33, navy[1])
        cv.rect(48, 31, 50, 32, yellow[5])
        cv.set(49, 31, white[6])
        for bx in (18, 34, 64, 78):
            cv.hline(bx, bx + 3, 31, navy[4])

        # Lower cream-white body side panels (y=34..38) + royal navy rocker skirt (y=39..40)
        cv.hline(5, 107, 34, white[6])
        cv.hline(5, 107, 35, cream[6])
        cv.hline(5, 107, 36, cream[5])
        cv.hline(5, 107, 37, white[5])
        cv.hline(5, 107, 38, cream[4])
        cv.hline(5, 107, 39, navy[2])
        cv.hline(6, 106, 40, navy[1])

        # Vertical EV battery compartment seams, cooling louvers & green/teal EV badge
        for px in (16, 36, 45, 56, 68):
            cv.vline(px, 34, 38, cream[3])
            cv.vline(px + 1, 34, 37, white[6])
        # Battery cooling intake louvers at rear-left (x=10..14, y=35..37)
        for ly in (35, 37):
            cv.hline(10, 14, ly, kawara[3])
        # Clean EV teal shuttle badge (x=59..63, y=35..36)
        cv.rect(59, 35, 63, 36, teal[3])
        cv.hline(60, 62, 35, teal[5])

        # Folding Bi-Fold Glazed Front Passenger Door (x=88..96, y=19..39)
        cv.rect(88, 19, 96, 39, kuro[2])
        cv.vline(88, 19, 39, kawara[2])
        cv.vline(96, 19, 39, kawara[2])
        cv.vline(92, 19, 39, ink[0])  # center rubber folding hinge seal
        # Twin tall glass leaves (left leaf x=89..91, right leaf x=93..95)
        for lx0, lx1 in ((89, 91), (93, 95)):
            cv.rect(lx0, 20, lx1, 35, glass[1])
            cv.vline(lx0, 21, 28, glass[4])
            cv.set(lx0 + 1, 21, cw[5])
            # Yellow interior boarding grab-handrail visible through lower door glass
            cv.hline(lx0, lx1, 31, yellow[4])
            cv.rect(lx0, 32, lx1, 35, glass[0])
            # Brushed kick-plate & yellow step-well edge at bottom of door
            cv.rect(lx0, 36, lx1, 37, steel[4])
            cv.hline(lx0, lx1, 38, yellow[4])

    else:
        # Variant 'b': Crimson-and-Cream Campus Festival / Sports Team Bus
        # Upper warm cream fascia header (y=17..18)
        cv.hline(6, 106, 17, cream[6])
        cv.hline(6, 106, 18, cream[5])
        cv.rect(6, 19, 106, 28, kuro[1])

        # Rear corner window + upper brake lamp
        cv.hline(6, 7, 18, red[4])
        cv.rect(6, 20, 9, 27, glass[1])
        cv.vline(7, 21, 25, glass[4])

        # Passenger windows flanking mid-ship double doors (x=12..47 and x=65..75)
        for wx0, wx1 in ((12, 28), (31, 47), (65, 75)):
            _draw_tinted_bus_window(
                cv, wx0, wx1, 19, 28, R, seat_tint=maple[3], headrest_c=cream[5]
            )
            cv.vline(wx1 + 1, 19, 28, kuro[2])
        # Festive gold/crimson pennant bunting accents visible along upper window interiors
        for gx in (15, 21, 34, 41, 68):
            cv.hline(gx, gx + 2, 20, yellow[4])
            cv.set(gx + 1, 21, orange[4])

        # Side Warm Amber LED Destination Board (x=77..86, y=18..20) + Driver Window (y=21..28)
        cv.rect(77, 18, 86, 20, ink[0])
        for lx in (78, 79, 81, 82, 84, 85):
            cv.set(lx, 19, orange[4] if lx % 2 == 0 else yellow[5])
        _draw_tinted_bus_window(
            cv, 77, 86, 21, 28, R, seat_tint=kuro[3], headrest_c=cream[5]
        )
        cv.vline(81, 22, 27, kuro[2])

        # Front Overhead Warm Amber LED Destination Board above Windshield (x=97..106, y=17..19)
        cv.rect(97, 17, 106, 19, ink[0])
        cv.hline(98, 100, 18, orange[4])
        cv.hline(101, 105, 18, yellow[5])
        cv.set(103, 18, orange[4])

        # Wrap-around 3/4 Front Windshield (x=99..106, y=20..28) framed by cream A-pillar
        cv.vline(97, 17, 36, cream[6])
        cv.vline(98, 17, 28, cream[4])
        for wy in range(20, 29):
            c_w = glass[2] if wy <= 23 else (glass[1] if wy <= 26 else glass[0])
            cv.hline(99, 106, wy, c_w)
        cv.vline(104, 21, 26, glass[5])
        cv.vline(105, 21, 25, cw[5])
        cv.hline(101, 103, 26, kuro[2])
        cv.set(100, 25, steel[4])

        # Crimson-and-Cream Varsity Body Livery (y=29..40)
        cv.hline(5, 107, 29, cream[6])     # crisp 0-deg horizontal warm cream beltline
        cv.hline(5, 107, 30, yellow[4])    # varsity gold accent stripe
        cv.hline(5, 107, 31, red[3])       # rich crimson upper body
        cv.hline(5, 107, 32, red[2])
        cv.hline(5, 107, 33, maple[3])
        cv.hline(5, 107, 34, cream[6])     # crisp cream athletics speed-stripe
        cv.hline(5, 107, 35, cream[5])
        cv.hline(5, 107, 36, red[3])       # lower crimson body panel
        cv.hline(5, 107, 37, maple[3])
        cv.hline(5, 107, 38, maple[2])
        cv.hline(5, 107, 39, maple[1])     # deep maroon rocker sill
        cv.hline(6, 106, 40, brick[1])

        # Under-floor luggage bay doors & chrome latches + gold team crest (x=35..47)
        for px in (15, 34, 48, 66, 73):
            cv.vline(px, 31, 38, maple[1])
            cv.vline(px + 1, 31, 37, red[4])
        # Team varsity shield crest on panel (x=39..43, y=32..36)
        cv.rect(39, 32, 43, 36, yellow[4])
        cv.rect(40, 33, 42, 35, cream[6])
        cv.set(41, 34, red[3])

        # DOUBLE DOORS: (1) Wide Mid-Ship Double Boarding Doors (x=50..63, y=19..39)
        #               (2) Front Double-Leaf Boarding Doors (x=88..96, y=19..39)
        for dx0, dx1 in ((50, 63), (88, 96)):
            dmid = (dx0 + dx1) // 2
            cv.rect(dx0, 19, dx1, 39, maple[1])
            cv.vline(dx0, 19, 39, ink[0])
            cv.vline(dx1, 19, 39, ink[0])
            cv.vline(dmid, 19, 39, ink[0])  # crisp center double-door split seal
            if (dx1 - dx0) % 2 == 1:
                cv.vline(dmid + 1, 19, 39, kuro[1])
                leaves = ((dx0 + 1, dmid - 1), (dmid + 2, dx1 - 1))
            else:
                leaves = ((dx0 + 1, dmid - 1), (dmid + 1, dx1 - 1))
            for lx0, lx1 in leaves:
                cv.rect(lx0, 20, lx1, 33, glass[1])
                cv.vline(lx0, 21, 28, glass[4])
                cv.set(lx0 + 1, 21, cw[5])
                cv.hline(lx0, lx1, 30, yellow[4])  # interior grab bar
                cv.rect(lx0, 31, lx1, 33, glass[0])
                # Cream & crimson lower door panels + safety yellow step tread
                cv.hline(lx0, lx1, 34, cream[6])
                cv.rect(lx0, 35, lx1, 37, red[3])
                cv.hline(lx0, lx1, 38, yellow[4])

    # 4. Shared Exterior Transit Details: Bumpers, LED Headlights, Taillights, Mirror & Side Markers
    # Side amber LED clearance markers along lower body
    for mx in (13, 46, 74, 99):
        cv.set(mx, 37, orange[4])

    # Rear vertical taillight cluster (x=5..6, y=30..36) + rear wrap bumper (x=4..8, y=37..40)
    cv.vline(5, 18, 36, kuro[2])
    cv.rect(5, 30, 6, 32, red[4])      # brake LED
    cv.hline(5, 6, 33, orange[4])      # amber turn
    cv.hline(5, 6, 34, white[6])       # reverse lamp
    cv.rect(5, 35, 6, 36, red[3])      # lower reflector
    cv.rect(4, 37, 8, 39, kuro[1])
    cv.hline(4, 8, 37, cw[4])          # bright chrome/brushed-steel upper bumper trim
    cv.hline(4, 8, 38, steel[3])
    cv.hline(5, 8, 40, ink[0])

    # Front nose headlamp cluster (x=105..107, y=31..36) + front bumper (x=103..108, y=37..40)
    cv.vline(107, 19, 36, kuro[2])
    cv.rect(105, 32, 107, 34, white[6])
    cv.set(105, 32, glass[6])
    cv.set(106, 34, cw[5])
    cv.hline(105, 107, 35, orange[4])  # front amber turn signal
    cv.hline(101, 104, 35, kuro[2])    # subtle front lower sensor/intake trim
    cv.rect(103, 37, 108, 39, kuro[1])
    cv.hline(103, 108, 37, cw[4])      # bright chrome/brushed-steel front bumper cap
    cv.hline(103, 108, 38, steel[3])
    cv.hline(103, 107, 40, ink[0])

    # Protruding right transit side-view mirror arm (x=107..109, y=20..25)
    cv.hline(107, 109, 20, kuro[2])
    cv.rect(108, 21, 109, 24, kuro[1])
    cv.vline(109, 21, 24, steel[4])
    cv.set(108, 25, kuro[2])

    # 5. Dual Transit Bus Axles & Crisp 11x11 Circular Rubber Tires (cy=38 -> bottom y=43)
    arch_top_c = navy[3] if variant == "a" else cream[5]
    arch_lip_c = steel[4] if variant == "a" else maple[1]
    _draw_bus_wheel(cv, 25, 38, R, arch_top=arch_top_c, arch_lip=arch_lip_c, is_rear_dual=True)
    _draw_bus_wheel(cv, 81, 38, R, arch_top=arch_top_c, arch_lip=arch_lip_c, is_rear_dual=False)

    return cv.im


def draw_patrol_cart(variant: str = "a") -> Image.Image:
    """Draw 64x32 (4x2 tiles) Type C orthographic 3/4 campus electric utility cart facing right.

    Variants:
      - 'a': Open-sided campus security electric patrol golf-cart — sunlit flat white
             canopy roof with blue/amber mini lightbar, open cab showing steering wheel
             & bench seats, navy security side panel, compact rear cargo bed.
      - 'b': Campus groundskeeping/maintenance electric utility cart — forest-green body,
             warm cream canopy roof, wooden flatbed loaded with backpack leaf-blower/tool
             crate & safety-orange traffic cones.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported patrol cart variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(64, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    navy = R["navy"]
    blue = R["blue"]
    green = R["green"]
    foliage = R["foliage"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    cedar = R["cedar"]
    floorwood = R["floorwood"]
    wood = R["wood"]

    # 1. Crisp dark-indigo grounded contact shadow (y=25..28, x=6..57, ink[0] primary)
    _draw_indigo_contact_shadow(cv, 6, 57, 25, 4, R)

    # 2. Sunlit Flat 3/4 Canopy Roof (y=4..10 -> 7px tall = 21.9% of 32px canvas,
    #    26.9% of 26px vehicle height; strictly 0-deg horizontal north & south edges!)
    if variant == "a":
        # Crisp white molded fiberglass security canopy (x=19..49, y=4..10)
        cv.hline(20, 48, 4, kawara[3])       # 0-deg horizontal north sel-out
        cv.hline(19, 49, 5, white[6])        # sunlit north top plane
        cv.hline(19, 49, 6, white[5])
        cv.hline(19, 49, 7, cw[4])           # molded longitudinal drainage rib
        cv.hline(19, 49, 8, white[6])
        cv.hline(19, 49, 9, cw[3])           # south canopy bevel
        cv.hline(19, 49, 10, navy[3])        # crisp royal-navy security valance trim
        for sx in (24, 33, 41):
            cv.hline(sx, sx + 4, 6, white[6])
            cv.vline(sx, 5, 8, cw[3])

        # Blue / Amber Mini Security Lightbar mounted on canopy roof (x=30..38, y=2..5)
        cv.hline(31, 37, 2, kuro[2])
        # Left cobalt-blue LED strobe dome (x=30..33, y=3..4)
        cv.rect(30, 3, 33, 4, blue[4])
        cv.set(31, 3, glass[6])
        cv.set(32, 3, blue[5])
        # Center silver divider (x=34)
        cv.vline(34, 3, 4, white[6])
        # Right high-vis amber LED strobe dome (x=35..38, y=3..4)
        cv.rect(35, 3, 38, 4, orange[4])
        cv.set(36, 3, yellow[5])
        cv.set(37, 3, yellow[4])
        # Dark rubber mounting plinth + shadow on roof (y=5)
        cv.hline(30, 38, 5, kuro[2])
    else:
        # Warm cream canvas/fiberglass groundskeeping canopy (x=19..49, y=4..10)
        cv.hline(20, 48, 4, cream[2])        # 0-deg horizontal north sel-out
        cv.hline(19, 49, 5, cream[6])        # sunlit cream top deck
        cv.hline(19, 49, 6, cream[5])
        cv.hline(19, 49, 7, cream[4])        # canvas rib crease
        cv.hline(19, 49, 8, cream[6])
        cv.hline(19, 49, 9, cream[3])        # south valance lip
        cv.hline(19, 49, 10, foliage[2])     # forest-green canopy valance stripe
        # Transverse canvas frame ribs + sunlit highlights
        for rx in (25, 32, 39, 45):
            cv.vline(rx, 5, 8, cream[3])
            cv.hline(rx + 1, min(48, rx + 3), 6, white[6])

    # 3. Open-Sided Cabin: Canopy Struts, Clear Windshield, Bench Seats & Steering Wheel (y=11..18)
    # Note: open doorway (x=27..42, y=11..14) remains genuinely transparent (0,0,0,0)!
    # Rear upright tubular canopy support strut (x=20..21, y=11..17) + far-side depth strut (x=23)
    cv.vline(20, 11, 17, kuro[2])
    cv.vline(21, 11, 17, steel[3])
    cv.vline(23, 11, 13, kuro[3])  # far-side rear post for 3/4 parallax

    # Front upright windshield frame & clear acrylic golf-cart windshield (x=46..49, y=11..16)
    cv.vline(46, 11, 15, kuro[3])  # far-side front post
    cv.vline(47, 11, 16, glass[4])
    cv.vline(48, 11, 16, glass[6])
    cv.set(48, 13, glass[3])
    cv.set(48, 15, cw[5])
    cv.vline(49, 11, 16, kuro[2])  # crisp front windshield frame rail

    # Bench Seats (x=22..32, y=13..18)
    if variant == "a":
        back_hi, back_mid, back_sh = cw[4], cw[2], navy[1]
        cush_hi, cush_sh = cw[3], navy[2]
    else:
        back_hi, back_mid, back_sh = cedar[6], cedar[4], wood[2]
        cush_hi, cush_sh = cedar[5], cedar[3]

    # Seat backrest cushion (x=22..26, y=13..17)
    cv.hline(23, 26, 13, back_sh)
    cv.rect(22, 14, 26, 16, back_mid)
    cv.hline(23, 25, 14, back_hi)
    # Horizontal bench bottom cushion (x=24..32, y=16..18) + hip tubular armrest
    cv.hline(24, 32, 16, cush_hi)
    cv.hline(24, 32, 17, cush_sh)
    cv.hline(24, 29, 15, steel[3])  # tubular hip restraint bar
    cv.vline(24, 15, 17, kuro[1])

    # Steering Wheel, Steering Column & Dash Pod (x=39..46, y=13..18)
    # Steering wheel rim (x=39..42, y=13..15) with bright top rim highlight for open-cab clarity
    cv.hline(39, 41, 13, steel[4])
    cv.set(39, 14, kuro[1])
    cv.set(40, 14, steel[5])        # steering wheel center hub
    cv.set(42, 14, kuro[1])
    cv.hline(40, 42, 15, kuro[1])
    # Angled column shaft down to dash/floor (x=42..44, y=16..18)
    cv.set(42, 16, steel[4])
    cv.set(43, 17, steel[2])
    cv.set(43, 18, kuro[1])
    # Instrument dashboard console (x=44..47, y=15..18)
    cv.rect(44, 15, 47, 18, kuro[1])
    cv.hline(44, 46, 15, steel[3])
    cv.set(45, 16, green[4])  # glowing battery charge indicator
    cv.set(46, 16, cw[5])     # key switch

    # Low Walk-Through Ribbed Rubber Floorboard (x=32..44, y=19..23)
    cv.hline(32, 44, 19, kuro[3])
    cv.rect(32, 20, 44, 22, kuro[1])
    for fx in (34, 37, 40, 43):
        cv.set(fx, 20, kuro[2])

    # 4. Variant Body Cowlings, Front Hood & Rear Cargo Bed / Wooden Flatbed
    if variant == "a":
        # Variant 'a': Royal Navy & White Campus Security Livery
        # Strictly 0-degree horizontal sunlit 3/4 front hood plane (x=48..56, y=16..18)
        cv.hline(48, 56, 16, kawara[3])
        cv.hline(48, 57, 17, white[6])
        cv.hline(48, 57, 18, white[5])
        cv.hline(50, 55, 18, yellow[4])  # gold security hood accent

        # Seat-base side cowling (x=20..32, y=18..23) & front fender cowling (x=44..57, y=19..23)
        cv.rect(20, 18, 32, 23, navy[2])
        cv.hline(20, 32, 18, white[6])
        cv.hline(20, 32, 19, yellow[4])  # gold security stripe + star badge
        cv.set(26, 20, yellow[5])
        cv.set(27, 20, white[6])
        cv.hline(21, 31, 21, navy[3])
        cv.hline(20, 45, 23, navy[1])    # continuous lower chassis sill

        cv.rect(44, 19, 57, 23, navy[2])
        cv.hline(45, 56, 19, yellow[4])
        cv.hline(45, 56, 20, navy[3])
        cv.hline(45, 57, 23, navy[1])

        # Compact Rear Utility Cargo Bed (x=6..19, y=14..22)
        # Strictly 0-deg horizontal north cargo rail & sunlit 3/4 bed interior (y=14..16)
        cv.hline(7, 19, 14, kawara[2])
        cv.hline(7, 19, 15, white[5])
        cv.hline(7, 19, 16, cw[3])
        # Emergency patrol first-aid / equipment responder box sitting in cargo bed (x=9..15, y=12..16)
        cv.hline(10, 14, 12, kawara[3])
        cv.rect(9, 13, 15, 15, white[6])
        cv.hline(11, 13, 14, red[4])     # crisp red emergency cross symbol
        cv.vline(12, 13, 15, red[4])
        cv.hline(9, 15, 16, cw[2])

        # Exterior south panel of compact security cargo box (x=6..19, y=17..22)
        cv.hline(6, 19, 17, white[6])
        cv.hline(6, 19, 18, yellow[4])
        cv.rect(6, 19, 19, 21, navy[3])
        cv.hline(6, 19, 21, navy[2])
        cv.hline(6, 19, 22, navy[1])
        for rx in (9, 13, 17):
            cv.vline(rx, 19, 21, navy[1])
        # Rear LED taillight & dark rubber rear bumper
        cv.set(6, 19, red[4])
        cv.set(6, 20, orange[4])
        cv.rect(5, 21, 7, 23, kuro[1])
        cv.set(5, 21, steel[3])

    else:
        # Variant 'b': Forest-Green Groundskeeping Cart + Loaded Wooden Flatbed
        # Strictly 0-deg horizontal sunlit 3/4 front hood plane (x=48..56, y=16..18)
        cv.hline(48, 56, 16, foliage[1])
        cv.hline(48, 57, 17, foliage[5])
        cv.hline(50, 55, 17, green[4])
        cv.hline(48, 57, 18, foliage[4])

        # Forest-green seat-base cowling (x=20..32, y=18..23) & front cowling (x=44..57, y=19..23)
        cv.rect(20, 18, 32, 23, foliage[2])
        cv.hline(20, 32, 18, cream[5])   # warm cream utility pinstripe
        cv.hline(20, 32, 19, foliage[3])
        cv.hline(21, 31, 20, green[2])
        cv.hline(20, 45, 23, foliage[1])

        cv.rect(44, 19, 57, 23, foliage[2])
        cv.hline(45, 56, 19, cream[5])
        cv.hline(45, 56, 20, foliage[3])
        cv.hline(45, 57, 23, foliage[1])

        # Wooden Stake-Side Flatbed (x=5..19, y=15..22)
        # Sunlit 3/4 timber deck floor (y=15..17) + horizontal plank side rail (y=18..21)
        cv.hline(6, 19, 15, wood[2])
        cv.hline(6, 19, 16, cedar[6])
        cv.hline(6, 19, 17, cedar[5])
        cv.hline(6, 19, 18, floorwood[5])
        cv.hline(6, 19, 19, wood[3])     # plank gap groove
        cv.hline(6, 19, 20, floorwood[4])
        cv.hline(6, 19, 21, wood[2])
        cv.hline(6, 19, 22, kuro[2])     # steel under-bed frame rail
        # Vertical timber stake posts along flatbed side
        for px in (6, 12, 18):
            cv.vline(px, 16, 21, cedar[3])
            cv.set(px, 16, cream[5])

        # Cargo on Wooden Flatbed:
        # (1) Pair of high-vis safety-orange traffic cones at rear (x=6..10, y=10..16)
        # Foreground traffic cone (x=6..9, y=10..16)
        cv.set(7, 10, orange[4])
        cv.hline(7, 8, 11, orange[5])
        cv.hline(7, 8, 12, white[6])     # crisp white reflective collar band
        cv.hline(6, 9, 13, orange[4])
        cv.hline(6, 9, 14, white[5])     # lower reflective band
        cv.hline(6, 9, 15, orange[3])
        cv.hline(5, 10, 16, kuro[0])     # square black rubber cone base
        # Second staggered cone tucked beside it (x=9..11, y=11..15)
        cv.set(10, 11, orange[5])
        cv.set(10, 12, orange[4])
        cv.hline(9, 10, 13, white[6])
        cv.hline(9, 10, 14, orange[3])
        cv.hline(9, 10, 15, orange[2])

        # (2) Dark-Wood/Steel Tool Crate + Backpack Leaf-Blower (x=12..19, y=10..16)
        cv.vline(11, 13, 16, wood[1])    # crisp separation shadow between cones & crate
        cv.hline(12, 19, 13, steel[5])   # steel tool-box rim
        cv.rect(12, 14, 19, 16, wood[3])
        cv.hline(13, 18, 15, cedar[4])
        cv.set(15, 14, yellow[4])        # brass crate latch
        # Compact yellow/orange leaf-blower motor unit perched on crate (x=14..18, y=10..12)
        cv.hline(15, 18, 10, yellow[5])
        cv.rect(14, 11, 18, 12, orange[4])
        cv.set(16, 11, kuro[0])          # recoil starter hub
        cv.vline(19, 11, 13, kuro[1])    # blower frame handle
        # Black blower air-nozzle tube extending horizontally left (x=11..13, y=12)
        cv.hline(11, 13, 12, kuro[0])
        cv.set(11, 12, steel[3])

        # Rear taillight & bumper step
        cv.set(5, 20, red[4])
        cv.rect(5, 21, 6, 22, kuro[1])

    # Shared Front Headlamp, Amber Reflector & Rubber Front Bumper (x=55..58, y=18..23)
    cv.rect(56, 18, 57, 19, white[6])
    cv.set(56, 18, glass[6])
    cv.set(55, 20, orange[4])
    cv.rect(56, 21, 58, 23, kuro[1])
    cv.hline(56, 58, 21, kuro[3])

    # 5. Compact Utility Golf-Cart Rubber Tires (cy=23 -> bottom y=27)
    arch_top_c = white[5] if variant == "a" else cream[5]
    arch_lip_c = navy[3] if variant == "a" else foliage[3]
    _draw_cart_wheel(cv, 14, 23, R, arch_top=arch_top_c, arch_lip=arch_lip_c)
    _draw_cart_wheel(cv, 49, 23, R, arch_top=arch_top_c, arch_lip=arch_lip_c)

    return cv.im


def build_campus_preview_1x() -> Image.Image:
    """Compose a 16px-aligned 1x campus roadway + brick walkway preview sheet (272x128)."""
    R = _get_ramps()
    pavement = R["pavement"]
    concrete = R["concrete"]
    brick = R["brick"]
    tarmac = R["tarmac"]
    asphalt = R["asphalt"]
    lane = R["lane"]
    white = R["white"]
    lawn = R["lawn"]

    # 272x128 (17x8 tiles -> 1088x512 at 4x)
    w, h = 272, 128
    cv = Canvas(w, h)

    # Top campus lawn verge & red-brick collegiate promenade (y=0..13)
    cv.rect(0, 0, w - 1, 3, lawn[2])
    for x in range(2, w - 2, 7):
        cv.set(x, 1, lawn[4])
        cv.set(x + 3, 2, lawn[1])
    cv.rect(0, 4, w - 1, 10, brick[4])
    for y in range(4, 11, 2):
        cv.hline(0, w - 1, y, brick[3])
        off = 4 if (y // 2) % 2 else 0
        for x in range(off, w, 8):
            cv.set(x, y + 1 if y + 1 <= 10 else y, brick[2])
    cv.hline(0, w - 1, 11, concrete[5])  # granite curb top
    cv.hline(0, w - 1, 12, pavement[2])  # curb drop
    cv.hline(0, w - 1, 13, asphalt[1])   # gutter shadow

    # Two-lane campus shuttle asphalt avenue (y=14..121)
    for y in range(14, 122):
        base = tarmac[2] if (y % 4 != 0) else tarmac[3]
        cv.hline(0, w - 1, y, base)
        for x in range((y * 7) % 11, w, 13):
            cv.set(x, y, tarmac[1] if (x + y) % 2 == 0 else tarmac[4])

    # Crisp white avenue edge lines
    cv.hline(0, w - 1, 16, lane[5])
    cv.hline(0, w - 1, 119, lane[5])

    # Dashed white center lane divider between upper Bus lane and lower Patrol-Cart lane (y=75..76)
    for x in range(10, w - 10, 28):
        cv.rect(x, 75, min(w - 8, x + 15), 76, white[5])
        cv.hline(x, min(w - 8, x + 15), 76, lane[4])

    # Bottom concrete sidewalk curb (y=122..127)
    cv.hline(0, w - 1, 122, concrete[5])
    cv.rect(0, 123, w - 1, 127, pavement[4])
    for x in range(0, w, 16):
        cv.vline(x, 123, 127, pavement[3])

    sheet = cv.im
    # Upper shuttle lane: Campus Bus A & B (each 112x48)
    bus_a = draw_campus_bus("a")
    bus_b = draw_campus_bus("b")
    sheet.alpha_composite(bus_a, (14, 21))
    sheet.alpha_composite(bus_b, (146, 21))

    # Lower campus utility lane: Patrol Cart A & B (each 64x32)
    cart_a = draw_patrol_cart("a")
    cart_b = draw_patrol_cart("b")
    sheet.alpha_composite(cart_a, (38, 83))
    sheet.alpha_composite(cart_b, (170, 83))

    return sheet


def _format_report(label: str, rep: SpriteReport) -> str:
    return (
        f"{label}: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
        f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
        f"blk={rep.pure_black_pixels} dark_outline={rep.dark_outline_ratio:.2f} "
        f"flat_rect={rep.flat_rect_ratio:.2f} oklab_dl={rep.oklab_dl_span:.2f} "
        f"adj_dl={rep.adj_oklab_dl:.2f} sha256={rep.pixel_sha256} ok={rep.ok}"
    )


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)

    variants = [
        ("mc-veh-campus-bus-a.png", draw_campus_bus("a"), (112, 48), "bus-side"),
        ("mc-veh-campus-bus-b.png", draw_campus_bus("b"), (112, 48), "bus-side"),
        ("mc-veh-patrol-cart-a.png", draw_patrol_cart("a"), (64, 32), "car-side"),
        ("mc-veh-patrol-cart-b.png", draw_patrol_cart("b"), (64, 32), "car-side"),
    ]

    print("=== 4 Canonical Modern Campus Vehicle Pieces ===")
    for filename, im, expected_size, uclass in variants:
        assert im.size == expected_size, f"{filename}: expected {expected_size}, got {im.size}"
        out_path = pieces_dir / filename
        im.save(out_path)
        rep = verify_sprite(
            out_path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=uclass,
            check_craft=True,
        )
        print(_format_report(f"pieces/{filename}", rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {filename}: {rep.errors}")

    preview_1x = build_campus_preview_1x()
    preview_4x_path = out_dir / "preview_mc_b1_4x.png"
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4), Image.Resampling.NEAREST
    ).save(preview_4x_path)

    print("\n=== 4x Preview Sheet Verification ===")
    rep4 = verify_sprite(preview_4x_path, allowed_rgb, forbid_pure_black=True)
    print(_format_report("preview_mc_b1_4x.png", rep4))
    if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
        raise SystemExit(f"Verification failed for preview_mc_b1_4x.png: {rep4.errors}")


if __name__ == "__main__":
    main()
