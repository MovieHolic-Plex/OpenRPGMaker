#!/usr/bin/env python3
"""WAVE 3A (`wasteland_ruins` vehicle remake) — Canonical Type C Orthographic 3/4 Wasteland Vehicles.

Generates 2 canonical Type C Orthographic 3/4 Post-Apocalyptic Wasteland vehicle chassis
(facing RIGHT, 100% 0-degree horizontal roof/rollcage/hood/tank/beltline/sill edges,
clearly visible flat top roof/deck planes >= 20% height, steep armored windshields,
vertical right-facing front faces with spiked bullbars/plows, chunky knobby/treaded
tires on horizontal axles, crisp dark ground contact shadow using ink[0], ZERO #000000):

  1. `pieces/wl-veh-armored-buggy-a.png` (80x32, 5x2 tiles)
     Mad-Max style scrap armored interceptor buggy facing right.
     Callable: `draw_wl_buggy(variant="a")`
       - "a": rusted scrap interceptor buggy with roof rack, strapped spare tire & red jerrycans
       - "b": olive-steel sand raider buggy with desert camo bedroll & roof spotlights

  2. `pieces/wl-veh-fuel-tanker-a.png` (112x48, 7x3 tiles)
     Heavy armored wasteland war-rig fuel tanker truck facing right.
     Callable: `draw_wl_tanker(variant="a")`
       - "a": rusted steel armored war-rig fuel tanker with riveted corrugated cylindrical tank,
              top catwalk/hatches, twin vertical exhaust stacks & spiked steel front ram plow
       - "b": scrap cargo war-truck with armored stake flatbed & lashed wasteland supply crates

Also saves 4x nearest-neighbor previews:
  - `wl-veh-armored-buggy-a_4x.png`
  - `wl-veh-fuel-tanker-a_4x.png`
  - `preview_wl_b1_4x.png` (all 4 variants arranged on a cracked dusty wasteland road)

Verifies EVERY PNG & variant against `wasteland-ruins.json` via
`objectgen_v2.palette.verify_sprite` (`pv=0, av=0, pure_black=0`).
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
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
# SHARED WHEELS & GROUND SHADOW HELPERS
# =============================================================================


def _draw_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    rows: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Crisp dark bunker-indigo ground contact shadow using ink[0] (#101722) + ink[1] tips."""
    ink = R["ink"]
    kuro = R["kuro"]
    for i in range(rows):
        y = y_top + i
        if i == 0:
            inset = 4
        elif i == 1:
            inset = 1
        elif i == rows - 2:
            inset = 2
        elif i == rows - 1:
            inset = 5
        else:
            inset = 0
        lx = x0 + inset
        rx = x1 - inset
        if lx <= rx:
            base = ink[1] if (i == rows - 1 and rows >= 5) else ink[0]
            cv.hline(lx, rx, y, base)
            cv.set(lx, y, ink[1] if base == ink[0] else kuro[2])
            cv.set(rx, y, ink[1] if base == ink[0] else kuro[2])


def _draw_knobby_buggy_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    arch_top: RGBA,
    arch_bolt: RGBA,
    arch_lip: RGBA,
    hub_accent: RGBA,
) -> None:
    """Chunky 11x11 knobby off-road wasteland tire + heavy bolted beadlock steel rim (cy=22)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]

    # High-clearance welded flat-top trapezoid fender flare above dark wheelhouse
    cv.hline(cx - 4, cx + 4, cy - 6, arch_top)
    cv.hline(cx - 5, cx + 5, cy - 5, arch_lip)
    for bx in (cx - 3, cx, cx + 3):
        cv.set(bx, cy - 6, arch_bolt)

    # Deep recessed dark wheel-well void (r^2 <= 36 above axle)
    for dy in range(-4, 2):
        for dx in range(-6, 7):
            if dx * dx + dy * dy <= 36:
                cv.set(cx + dx, cy + dy, ink[0])

    # 11x11 chunky knobby off-road rubber tire (touches cy+5 = 27)
    tire_half = {
        -5: 2,
        -4: 4,
        -3: 4,
        -2: 5,
        -1: 5,
        0: 5,
        1: 5,
        2: 5,
        3: 4,
        4: 4,
        5: 2,
    }
    for dy, hw in tire_half.items():
        for dx in range(-hw, hw + 1):
            is_outer = abs(dx) == hw or abs(dy) == 5 or (abs(dy) == 4 and abs(dx) >= 3)
            if is_outer:
                # Alternating knobby tread lugs along perimeter!
                is_lug = ((dx + dy) & 1) == 0
                if dy <= -2 and dx <= 1:
                    c = asphalt[3] if is_lug else kuro[1]
                elif dy >= 3 or dx >= 4:
                    c = ink[0] if is_lug else kuro[1]
                else:
                    c = kuro[0] if is_lug else kuro[2]
            else:
                if dy <= -2 and dx <= 1:
                    c = asphalt[2]  # NW lit chunky rubber shoulder
                elif dy >= 2 or dx >= 3:
                    c = kuro[0]
                else:
                    c = kuro[1]
            cv.set(cx + dx, cy + dy, c)

    # 5x5 heavy bolted gunmetal beadlock wheel disc + rusty/steel center knockout hub
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.set(cx + dx, cy + dy, steel[2])
    for sx, sy in [(-1, -2), (1, -2), (-2, -1), (-2, 1), (0, -1), (-1, 0)]:
        cv.set(cx + sx, cy + sy, steel[5])
    for sx, sy in [(2, -1), (2, 1), (-1, 2), (1, 2), (1, 1)]:
        cv.set(cx + sx, cy + sy, steel[1])
    cv.set(cx + 1, cy, steel[4])
    cv.set(cx, cy + 1, steel[3])
    cv.set(cx, cy, hub_accent)  # protruding center axle spike/nut


def _draw_heavy_warrig_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    is_steer: bool = False,
    draw_individual_arch: bool = False,
    arch_top: RGBA | None = None,
    arch_lip: RGBA | None = None,
) -> None:
    """Heavy 13x13 armored war-rig treaded truck tire + 8-lug spiked steel rim (cy=38)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    cha = R["cha"]
    white = R["white"]

    if draw_individual_arch and arch_top is not None and arch_lip is not None:
        cv.hline(cx - 5, cx + 5, cy - 8, arch_top)
        cv.hline(cx - 6, cx + 6, cy - 7, arch_lip)
        for bx in (cx - 4, cx - 1, cx + 2, cx + 5):
            cv.set(bx, cy - 8, steel[5])

    # Recessed dark wheelhouse void above axle
    arch_half = {-7: 4, -6: 5, -5: 6, -4: 7, -3: 7, -2: 7, -1: 7, 0: 7, 1: 7}
    for dy, hw in arch_half.items():
        cv.hline(cx - hw, cx + hw, cy + dy, ink[0])

    # 13x13 heavy tractor-tread war-rig tire (spans cy-6..cy+6 = 32..44)
    tire_half = {
        -6: 3,
        -5: 4,
        -4: 5,
        -3: 6,
        -2: 6,
        -1: 6,
        0: 6,
        1: 6,
        2: 6,
        3: 6,
        4: 5,
        5: 4,
        6: 3,
    }
    for dy, hw in tire_half.items():
        for dx in range(-hw, hw + 1):
            is_outer = (
                abs(dx) == hw
                or abs(dy) == 6
                or (abs(dy) == 5 and abs(dx) >= 4)
                or (abs(dy) == 4 and abs(dx) >= 5)
            )
            if is_outer:
                lug = ((dx + dy) & 1) == 0
                if dy <= -3 and dx <= 2:
                    c = asphalt[3] if lug else kuro[1]
                elif dy >= 4 or dx >= 4:
                    c = ink[0] if lug else kuro[1]
                else:
                    c = kuro[0] if lug else asphalt[2]
            else:
                # Deep sidewall tread ribs
                if dy <= -3 and dx <= 2:
                    c = asphalt[3] if (dx % 2 == 0) else asphalt[2]
                elif dy >= 3 or dx >= 3:
                    c = kuro[0] if ((dx + dy) % 2 == 0) else kuro[1]
                else:
                    c = kuro[1] if (dy != -2) else asphalt[2]
            cv.set(cx + dx, cy + dy, c)

    # Heavy 7x7 bolted steel war-rig wheel hub with lug ring & conical center spike
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 10:
                c = steel[3] if (dx + dy <= 0) else steel[2]
                cv.set(cx + dx, cy + dy, c)

    # 8-bolt lug ring around rim
    for lx, ly in [(-2, -1), (-1, -2), (1, -2), (2, -1)]:
        cv.set(cx + lx, cy + ly, steel[6])
    for lx, ly in [(-2, 1), (-1, 2), (1, 2), (2, 1)]:
        cv.set(cx + lx, cy + ly, steel[4])

    # Deep dish shadow ring + rusty center hub + sharp steel center spike!
    for dx, dy in [(-1, 0), (0, -1), (-1, -1)]:
        cv.set(cx + dx, cy + dy, steel[1] if not is_steer else cha[4])
    for dx, dy in [(1, 0), (0, 1), (1, 1)]:
        cv.set(cx + dx, cy + dy, kuro[1])
    cv.set(cx, cy, white[6] if is_steer else steel[6])
    if is_steer:
        # Protruding steer-axle war-spike glint
        cv.set(cx + 1, cy, steel[5])


# =============================================================================
# 1. ARMORED WASTELAND INTERCEPTOR BUGGY (80x32, 5x2 tiles)
# =============================================================================


def draw_wl_buggy(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Mad-Max style scrap armored interceptor buggy facing right.

    Variants:
      - 'a': Rusted scrap orange-brown & gunmetal interceptor buggy with welded roof rack,
             strapped knobby spare tire, bright red jerrycan, V8 supercharger & spiked bullbar.
      - 'b': Olive-steel sand raider buggy with weathered military olive-drab armor plates,
             bleached desert sand-camo roof bedroll, twin roof spotlights & spiked bullbar.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported wl_buggy variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    white = R["white"]
    cw = R["coolwhite"]
    glass = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    midori = R["midori"]
    moss = R["moss"]
    soil = R["soil"]

    if variant == "a":
        # Rusted Scrap Interceptor Buggy (oxidized rust-orange cha/aka + welded gunmetal patches)
        out_n = cha[1]          # warm dark oxide contour (#3d1f30, L>15)
        out_sill = cha[0]       # deep rust undercarriage sill
        roof_hi = cha[6]        # sunlit oxidized roof steel (#d0a068)
        roof_mid = cha[5]       # mid rusted roof sheet (#b47a4c)
        roof_low = cha[4]       # shaded roof plate (#95593f)
        roof_seam = cha[2]      # welded roof plate seam
        hood_hi = cha[7]        # bright sunlit hood brow (#e8c890)
        hood_mid = cha[5]       # rusted hood center
        hood_low = aka[4]       # oxide red-brown hood flank
        body_up = cha[5]        # upper door shoulder
        body_mid = aka[4]       # mid rusted body plate (#ac5640)
        body_low = cha[3]       # lower body rust shadow (#77423a)
        body_shut = cha[1]      # vertical panel seam
        patch_hi = steel[5]     # riveted raw gunmetal armor patch top
        patch_mid = steel[3]    # gunmetal armor patch face
        patch_low = steel[2]    # gunmetal armor patch shadow
        cage_hi = steel[5]      # tubular rollcage highlight
        cage_mid = steel[3]     # rollcage mid
        hub_col = cha[5]        # rusted knockout wheel hub
    else:
        # Olive-Steel Sand Raider Buggy (weathered military olive midori/moss + desert khaki accents)
        out_n = midori[1]       # dark olive-steel contour (#1c3638, L>15)
        out_sill = midori[0]    # deep olive undercarriage sill
        roof_hi = midori[6]     # sunlit faded olive roof (#a8c49a)
        roof_mid = midori[5]    # mid olive roof (#7ea67e)
        roof_low = midori[4]    # shaded olive plate (#588868)
        roof_seam = midori[2]   # welded roof seam
        hood_hi = midori[6]     # sunlit olive hood brow
        hood_mid = midori[4]    # mid olive hood
        hood_low = moss[3]      # desaturated bunker-olive flank
        body_up = midori[5]     # upper door armor
        body_mid = midori[3]    # mid olive-drab door plate (#3d6a5a)
        body_low = midori[2]    # lower olive shadow (#2a4e48)
        body_shut = midori[1]   # panel shutline
        patch_hi = yellow[4]    # bleached desert sand-khaki armor patch highlight
        patch_mid = yellow[3]   # desert sand raider plate
        patch_low = yellow[2]   # desert khaki shadow
        cage_hi = ibushi[6]     # brushed steel rollcage highlight
        cage_mid = ibushi[3]    # rollcage mid
        hub_col = yellow[4]     # desert khaki hub nut

    # 1. Crisp dark ground contact shadow (y=25..29, x=6..75, ink[0] core, ZERO #000000)
    _draw_contact_shadow(cv, 6, 75, 25, 5, R)

    # 2. Rear Scrap Rollcage Deck, Exposed Fuel Cell & Upswept Exhaust Tailpipes (x=6..23, y=9..15)
    # Rear twin upswept scavenger tailpipes behind left rear corner (x=5..7, y=12..19)
    cv.vline(5, 13, 18, kuro[2])
    cv.set(5, 12, kuro[1])          # soot-blackened pipe mouth
    cv.vline(6, 12, 18, steel[4])
    cv.set(6, 11, steel[5])
    cv.vline(7, 14, 19, steel[2])

    # Strictly 0-degree horizontal rear deck / fuel-cell cage top (x=8..22, y=10..15)
    cv.hline(9, 21, 10, out_n)      # 0-deg horizontal north rear deck bar
    cv.set(8, 11, out_n)
    cv.hline(9, 21, 11, cage_hi)    # sunlit tubular rear cage rail
    cv.hline(8, 21, 12, steel[2])
    cv.hline(8, 21, 13, steel[3])
    cv.hline(8, 21, 14, body_low)
    cv.hline(8, 21, 15, roof_hi)    # 0-deg horizontal south rear deck crest

    # Strapped cylindrical reserve steel fuel keg nestled inside rear cage (x=11..19, y=9..14)
    cv.hline(12, 18, 9, steel[1])
    cv.hline(11, 19, 10, steel[5] if variant == "a" else yellow[4])
    cv.hline(11, 19, 11, steel[6] if variant == "a" else yellow[5])
    cv.hline(11, 19, 12, steel[4] if variant == "a" else yellow[3])
    cv.hline(11, 19, 13, steel[2] if variant == "a" else yellow[2])
    # Two vertical hold-down straps & red fuel filler cap on rear keg
    cv.vline(13, 10, 13, cha[2])
    cv.vline(17, 10, 13, cha[2])
    cv.set(15, 10, red[4])
    # Sloped rear rollcage C-buttress struts descending from roof (x=20..22, y=5..14)
    for step in range(5):
        cv.set(22 - (step // 2), 6 + step, cage_hi)
        cv.set(23 - (step // 2), 6 + step, cage_mid)

    # 3. Clearly Visible Flat Welded-Steel Roof Plane (y=4..10, x=23..48 -> 7px tall = 30% height!)
    # Strictly 0-degree horizontal north welded roof / rollcage edge (y=4)
    cv.hline(24, 47, 4, out_n)
    cv.set(23, 5, out_n)
    cv.set(48, 5, out_n)

    # Sunlit flat welded-steel 3/4 roof deck (y=5..9)
    cv.hline(24, 47, 5, roof_hi)
    cv.hline(23, 48, 6, roof_mid)
    cv.hline(23, 48, 7, roof_mid)
    cv.hline(23, 48, 8, roof_low)
    cv.hline(23, 48, 9, roof_seam)  # horizontal longitudinal weld channel

    # Welded gunmetal patch & rivets directly on flat roof sheet (proves non-flat hand-crafted roof!)
    cv.rect(34, 5, 41, 8, patch_mid)
    cv.hline(34, 41, 5, patch_hi)
    for rx in (25, 33, 35, 40, 46):
        cv.set(rx, 6, steel[6] if variant == "a" else white[5])
        cv.set(rx, 8, out_n)

    # Strictly 0-degree horizontal bright south roof / rollcage eave bar (y=10)
    cv.hline(23, 48, 10, cage_hi)
    for rx in (25, 31, 37, 43, 47):
        cv.set(rx, 10, white[5])

    # 3b. Roof-Rack Wasteland Survival Gear on Top of Flat Roof (y=2..8)
    if variant == "a":
        # Low-profile welded steel roof-rack rail posts
        cv.hline(25, 46, 3, steel[2])
        # Left roof cargo: Strapped Spare Knobby Tire lying flat in 3/4 view (x=25..34, y=2..8)
        cv.hline(27, 32, 2, kuro[1])        # 0-deg horizontal north tire crown
        cv.hline(26, 33, 3, asphalt[3])     # NW sunlit rubber tread ring
        cv.hline(25, 34, 4, kuro[2])
        cv.hline(25, 34, 5, kuro[1])
        cv.hline(26, 33, 6, kuro[0])
        cv.hline(27, 32, 7, ink[1])         # south tire shadow on roof
        # Steel wheel rim recessed inside flat spare tire (x=28..31, y=4..5)
        cv.hline(28, 31, 4, steel[5])
        cv.hline(28, 31, 5, steel[3])
        cv.set(29, 4, kuro[1])
        # Tan leather tie-down strap cinching spare tire front-to-back (x=30, y=2..7)
        cv.vline(30, 2, 7, yellow[4])
        cv.set(30, 7, cha[3])

        # Right roof cargo: Bright Red Steel Fuel Jerrycan (x=37..43, y=2..7) + Khaki Ammo Tin (x=44..46)
        cv.hline(38, 42, 2, red[1])         # 0-deg horizontal jerrycan triple-handle top
        cv.set(37, 3, steel[5])             # silver pouring spout cap on left corner
        cv.hline(38, 42, 3, red[4])         # sunlit red jerrycan 3/4 top plane
        cv.hline(37, 43, 4, red[3])         # upper red jerrycan wall
        cv.hline(37, 43, 5, red[3])         # mid red jerrycan wall with stamped X-rib
        cv.set(38, 4, red[5])
        cv.set(42, 4, red[5])
        cv.set(40, 5, red[5])               # classic stamped X cross-indent highlight
        cv.set(38, 6, red[4])
        cv.set(42, 6, red[4])
        cv.hline(37, 43, 6, red[2])
        cv.set(39, 6, red[3])
        cv.set(41, 6, red[3])
        cv.hline(37, 43, 7, red[0])
        # Small khaki steel ammo tin beside jerrycan (x=44..46, y=3..7) + vertical steel tie strap
        cv.rect(44, 3, 46, 6, yellow[3])
        cv.hline(44, 46, 3, yellow[5])
        cv.vline(46, 3, 6, yellow[1])
        cv.hline(44, 46, 7, cha[1])
        cv.vline(40, 2, 7, steel[4])        # vertical steel hold-down strap across jerrycan
    else:
        # Variant 'b': Rolled Desert Sand-Camo Tarp Bedroll (x=26..39, y=2..7) + Dual Roof Spotlights (x=43..48)
        cv.hline(27, 38, 2, yellow[1])      # 0-deg horizontal bedroll north edge
        cv.hline(26, 39, 3, yellow[5])      # sunlit bleached canvas top
        cv.hline(26, 39, 4, yellow[4])
        cv.hline(26, 39, 5, yellow[3])
        cv.hline(26, 39, 6, yellow[2])
        cv.hline(27, 38, 7, midori[2])
        # Two dark leather cinch straps around canvas bedroll
        for sx in (29, 36):
            cv.vline(sx, 2, 6, cha[2])
            cv.set(sx, 4, steel[5])         # strap buckle glint
        # Twin roof-bar desert halogen spotlights aiming right (x=44..48, y=2..6)
        cv.vline(44, 3, 6, steel[2])
        cv.rect(45, 2, 47, 5, steel[3])
        cv.hline(45, 47, 2, steel[5])
        cv.vline(48, 2, 5, white[6])        # gleaming right-facing spotlight lenses!
        cv.set(48, 3, yellow[5])
        cv.set(48, 5, glass[5])

    # 4. Steep Barred Armored Front Windshield Slit (x=49..53, y=5..14) + Armored Side Slit (x=24..51, y=11..14)
    # Steep front 3/4 windshield plane (x=49..53) — ZERO isometric skew!
    ws_north = [(49, 5), (50, 6), (51, 7), (52, 8), (53, 9)]
    for wx, wy in ws_north:
        cv.set(wx, wy, out_n)
        y_bot = min(14, 10 + (wx - 48))
        if wy + 1 <= y_bot:
            cv.vline(wx, wy + 1, y_bot, glass[1])

    # Horizontal welded steel visor louvers + cyan glass slit glints on front windshield!
    for wx, wy in [(49, 7), (50, 8), (51, 9), (52, 10)]:
        cv.set(wx, wy, steel[5])            # upper steel armor louver slat
        cv.set(wx, wy + 1, glass[6])        # bright glass slit behind louver
        if wy + 2 <= 13:
            cv.set(wx, wy + 2, steel[3])    # second steel louver slat
    cv.vline(53, 10, 13, kuro[1])           # armored cowl base

    # Side Cabin Armored Window Slit & Riveted Rear Quarter Plate (x=23..51, y=11..14)
    for wy in range(11, 15):
        xl = 23 - (wy - 11) // 2
        xr = 48 + (wy - 11)
        cv.hline(xl, xr, wy, kuro[1])

    # Left rear quarter window replaced by riveted steel armor plate (x=23..31, y=11..14)
    cv.rect(23, 11, 31, 14, patch_mid)
    cv.hline(23, 31, 11, patch_hi)
    cv.hline(23, 31, 14, patch_low)
    for rx in (24, 27, 30):
        cv.set(rx, 12, steel[6] if variant == "a" else white[5])
    # Narrow horizontal gun-port slit punched into rear quarter plate
    cv.hline(25, 29, 13, kuro[0])

    # Driver side barred armored combat window slit (x=33..49, y=11..14)
    cv.vline(32, 11, 14, cage_mid)          # heavy B-pillar rollbar post
    cv.rect(33, 12, 48, 14, glass[1])
    cv.hline(33, 47, 11, steel[3])          # top window armor brow
    # Pale sky glint inside narrow slit
    cv.set(37, 13, glass[5])
    cv.set(38, 12, glass[6])
    cv.set(43, 13, glass[5])
    cv.set(44, 12, glass[4])
    # Welded vertical prison-bars across driver window slit!
    for bx in (35, 39, 43, 47):
        cv.vline(bx, 11, 14, steel[4])
        cv.set(bx, 12, steel[5])

    # Continuous steep armored A-pillar sloping from south roof eave (48,10) to (52,14)
    for step in range(5):
        ax = 48 + step
        ay = 10 + step
        cv.set(ax, ay, cage_hi)
        if step < 4:
            cv.set(ax, ay + 1, steel[3])

    # 5. Long Flat 3/4 Armored Front Hood (x=53..70, y=10..15) + Exposed V8 Supercharger Blower!
    cv.hline(54, 68, 10, out_n)             # strictly 0-deg horizontal north hood outline
    cv.set(69, 11, out_n)
    cv.hline(54, 68, 11, hood_hi)
    cv.set(70, 12, out_n)
    cv.hline(54, 69, 12, hood_mid)
    cv.hline(54, 69, 13, hood_mid)
    cv.hline(55, 68, 13, roof_seam)         # horizontal center hood seam
    cv.hline(54, 69, 14, hood_low)
    cv.set(70, 13, out_n)
    cv.set(70, 14, out_n)

    # Welded armor patch on front hood nose (x=63..68, y=11..14)
    cv.rect(63, 11, 68, 13, patch_mid)
    cv.hline(63, 68, 11, patch_hi)

    # Iconic Mad-Max Exposed V8 Chrome Supercharger Blower & Red Butterfly Scoop (x=56..62, y=7..13)!
    cv.hline(57, 61, 7, steel[1])           # 0-deg horizontal blower scoop top outline
    cv.hline(57, 61, 8, white[6])           # gleaming chrome scoop top plane
    cv.hline(56, 61, 9, steel[5])
    cv.hline(56, 61, 10, steel[4])          # ribbed blower case
    cv.hline(56, 61, 11, steel[3])
    cv.hline(56, 61, 12, kuro[1])           # dark hole cut into hood around blower base
    # 3 glowing crimson-red air-intake butterfly valves on right-facing scoop mouth (x=62, y=8..10)!
    cv.set(62, 8, red[5])
    cv.set(62, 9, red[4])
    cv.set(62, 10, red[3])
    cv.vline(56, 8, 11, steel[2])

    # Strictly 0-degree horizontal beltline & south hood-fender crest (y=15, x=21..70)
    cv.hline(21, 52, 15, steel[5])          # bolted steel window sill bar
    cv.hline(53, 70, 15, hood_hi)           # 0-deg horizontal south hood crest

    # 6. Patched/Rusted Side Body Armor Plates, Side Exhaust Pipes & Spiked Front Bullbar (y=16..23)
    cv.hline(8, 70, 16, body_up)
    cv.hline(8, 70, 17, body_mid)
    cv.hline(8, 70, 18, body_mid)
    cv.hline(8, 70, 19, body_low)
    cv.hline(8, 69, 20, body_low)
    cv.hline(9, 69, 21, out_n)
    cv.hline(10, 69, 22, out_sill)          # strictly 0-degree horizontal bottom chassis sill!

    # Welded scrap door & quarter armor patches + hazard stencil markings (breaks up flat surfaces)
    # Door bolted steel armor plate (x=34..46, y=16..19)
    cv.rect(34, 16, 46, 19, patch_mid)
    cv.hline(34, 46, 16, patch_hi)
    cv.hline(34, 46, 19, patch_low)
    for rx in (35, 40, 45):
        cv.set(rx, 17, white[5] if variant == "a" else steel[6])
    # Raiders war-stripe / faded hazard chevron accent on door patch (x=37..43, y=17..18)
    if variant == "a":
        cv.hline(37, 39, 18, yellow[4])
        cv.hline(41, 43, 18, red[4])
    else:
        cv.hline(26, 51, 18, yellow[4])
        cv.hline(36, 44, 18, white[5])

    # Vertical panel shutlines & heavy exterior lever latch
    for sx in (26, 33, 49):
        cv.vline(sx, 16, 20, body_shut)
    cv.hline(36, 38, 16, white[5])

    # Horizontal Side-Exit Scavenger Exhaust Header Pipe along Lower Rocker Sill (x=27..50, y=20..22)!
    cv.hline(27, 50, 20, kuro[1])           # recessed shadow behind side-pipe
    cv.hline(26, 50, 21, steel[5])          # gleaming horizontal steel side-pipe!
    cv.hline(26, 49, 22, steel[2])          # pipe underside
    # Heat-blued/rusted header collector bands & side-exit slash tip at left (x=26..27)
    for hx in (31, 37, 43, 48):
        cv.set(hx, 21, cha[4])
    cv.set(26, 21, kuro[0])                 # open soot-black exhaust tip ahead of rear tire!

    # Left Rear Armored Bumper & Caged Red Taillight (x=6..11, y=16..22)
    cv.vline(7, 16, 19, steel[2])
    cv.hline(8, 9, 16, red[5])              # caged red brake lamp
    cv.hline(8, 9, 17, orange[4])
    cv.rect(6, 19, 11, 21, steel[2])
    cv.hline(6, 11, 19, steel[4])
    cv.set(5, 20, steel[5])                 # rear tow hook

    # 7. Vertical Right-Facing Front Face & Brutal Spiked Steel Bullbar / Ram Guard (x=69..77, y=13..23)
    # Caged glowing wasteland headlamps on vertical right nose (x=70..71, y=16..18)
    cv.set(70, 16, white[6])
    cv.set(71, 16, yellow[5])
    cv.set(70, 17, glass[5])
    cv.set(71, 17, white[6])
    cv.hline(69, 71, 18, kuro[1])           # dark recessed radiator mesh

    # Heavy Welded Vertical Bullbar Uprights (x=72..74, y=13..23)
    cv.vline(72, 14, 22, kuro[1])
    cv.vline(73, 13, 23, steel[4])
    cv.vline(74, 14, 23, steel[5])
    cv.set(73, 13, steel[6])                # top bullbar hoop highlight
    cv.hline(70, 74, 20, steel[3])          # heavy lower bumper beam
    cv.hline(70, 74, 22, steel[2])
    # Red/yellow hazard war-paint band on bullbar upright
    cv.set(73, 17, red[4] if variant == "a" else yellow[4])
    cv.set(73, 20, yellow[4])

    # 3 Sharp Horizontal Right-Pointing Steel Ram Spikes (y=15, 18, 21 at x=75..77)!
    for sy in (15, 18, 21):
        cv.set(75, sy, steel[6])
        cv.set(76, sy, white[5])
        cv.set(77, sy, steel[3])            # crisp dark-tipped razor point visible on white & dark!
        cv.set(75, sy + 1, steel[2])
        cv.set(76, sy + 1, steel[1])

    # 8. Two Chunky 11x11 Knobby Off-Road Tires on Horizontal Axle (cx=19 & cx=59, cy=22 -> ground y=27)
    _draw_knobby_buggy_wheel(
        cv,
        19,
        22,
        R,
        arch_top=patch_hi,
        arch_bolt=white[5],
        arch_lip=body_shut,
        hub_accent=hub_col,
    )
    _draw_knobby_buggy_wheel(
        cv,
        59,
        22,
        R,
        arch_top=hood_hi,
        arch_bolt=white[5],
        arch_lip=body_shut,
        hub_accent=hub_col,
    )

    return cv.im


# =============================================================================
# 2. HEAVY ARMORED WASTELAND WAR-RIG FUEL TANKER / CARGO TRUCK (112x48, 7x3 tiles)
# =============================================================================


def _draw_warrig_cylindrical_tank(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Draw rusted corrugated cylindrical fuel tank on left (x=4..68, y=6..31) in Type C 3/4 view."""
    kuro = R["kuro"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    white = R["white"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]

    # Strictly 0-degree horizontal top tangent outline (y=8, x=7..66) & bottom cradle seam (y=30)
    cv.hline(7, 66, 8, cha[1])
    cv.hline(6, 66, 30, cha[0])

    # Cylindrical horizontal shading bands across x=6..66, y=9..29:
    # Clearly visible 3/4 curved upper deck (y=9..17) + vertical/curved south side (y=18..29)
    row_tones: dict[int, RGBA] = {
        9: cha[4],       # far north rolling shoulder
        10: cha[5],      # upper north curve
        11: cha[6],      # sunlit 3/4 upper cylindrical surface
        12: cha[7],      # bright NW specular ridge along top of drum!
        13: orange[4],   # warm sun-bleached rust highlight band
        14: cha[6],      # broad sunlit 3/4 upper drum plane
        15: cha[5],      # 3/4 upper-to-side transition
        16: aka[4],      # corrugated rust rib groove
        17: cha[5],      # south shoulder rib highlight
        18: cha[4],      # upper vertical tank wall
        19: aka[4],      # oxidized terracotta-rust tank wall
        20: cha[3],      # corrugated horizontal flute shadow
        21: aka[4],      # corrugated horizontal flute crest
        22: cha[3],
        23: aka[3],      # lower-mid rust wall
        24: cha[2],      # corrugated shadow groove
        25: aka[3],
        26: cha[2],      # deep cylinder underside turn
        27: cha[1],      # cylinder core shadow
        28: cha[2],      # subtle dusty road bounce light along lower curve!
        29: cha[1],
    }
    for ty, col in row_tones.items():
        x_left = 7 if ty in (9, 29) else (6 if ty in (10, 28) else 5)
        cv.hline(x_left, 66, ty, col)

    # Rounded left rear domed tank bulkhead end-cap (x=4..6, y=9..29)
    cv.vline(4, 12, 26, cha[1])
    cv.vline(5, 10, 28, cha[2])
    cv.vline(5, 12, 16, cha[5])             # sunlit dome curve on rear cap

    # Right front tank bulkhead seam against cab exhaust gap (x=67, y=9..29)
    cv.vline(67, 10, 28, steel[1])
    cv.set(66, 9, steel[1])
    cv.set(66, 29, steel[1])

    # Weathered raw gunmetal welded repair plates riveted onto rusted tank drum!
    # Patch 1 (upper left, x=16..24, y=13..18)
    cv.rect(16, 13, 24, 18, steel[4])
    cv.hline(16, 24, 13, steel[6])
    cv.hline(16, 24, 18, steel[2])
    for rx in (17, 20, 23):
        cv.set(rx, 14, white[5])
        cv.set(rx, 17, steel[1])

    # Patch 2 (mid-right side wall, x=43..51, y=18..24) with rust drips below
    cv.rect(43, 18, 51, 24, ibushi[3])
    cv.hline(43, 51, 18, ibushi[5])
    cv.hline(43, 51, 24, ibushi[1])
    for rx in (44, 47, 50):
        cv.set(rx, 19, ibushi[6])
    cv.vline(45, 25, 28, aka[2])            # dark rust streak dripping down from patch
    cv.vline(49, 25, 27, cha[2])

    # Faded Red/Cream Wasteland "FLAMMABLE" Hazard Diamond Placard on tank side (x=31..35, y=19..23)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 2:
                c = red[4] if dy <= 0 else yellow[4]
                if abs(dx) + abs(dy) == 2:
                    c = red[2] if dy <= 0 else cha[2]
                cv.set(33 + dx, 21 + dy, c)
    cv.set(33, 20, red[5])

    # 5 Heavy Riveted Steel Cylindrical Reinforcement Hoop Bands (x=13, 26, 39, 52, 63)
    # Slight 1px leftward bow at top & bottom sells the 3D cylindrical drum cross-section!
    for bx in (13, 26, 39, 52, 63):
        for ty in range(8, 31):
            curve_dx = -1 if ty in (8, 9, 29, 30) else 0
            px_x = bx + curve_dx
            if ty == 8:
                bcol = steel[2]
            elif ty <= 11:
                bcol = steel[5]
            elif ty <= 14:
                bcol = white[5]             # gleaming sunlit band crown!
            elif ty <= 19:
                bcol = steel[4]
            elif ty <= 24:
                bcol = steel[3]
            elif ty <= 27:
                bcol = steel[2]
            else:
                bcol = steel[1]
            cv.set(px_x, ty, bcol)
            cv.set(px_x + 1, ty, steel[1] if ty >= 18 else steel[2])
            # Raised steel rivets every 4px along each hoop band
            if ty in (11, 15, 19, 23, 27):
                cv.set(px_x, ty, white[6] if ty <= 16 else steel[5])

    # Top Steel Catwalk Grating & Dual Bolted Manhole Fill Hatches along 3/4 Tank Spine (y=6..11)!
    # Horizontal steel catwalk deck running x=10..62, y=7..10
    cv.hline(10, 62, 7, steel[2])           # 0-deg horizontal north catwalk safety rail
    cv.hline(10, 62, 8, steel[5])           # sunlit perforated steel catwalk plank
    for gx in range(11, 62, 2):
        cv.set(gx, 8, steel[3])             # perforated catwalk grate slots
    cv.hline(10, 62, 9, steel[4])           # south catwalk lip
    cv.hline(10, 62, 10, cha[2])            # crisp contact shadow cast onto sunlit upper tank!

    # Two raised circular armored manhole / fuel-fill hatches on top catwalk (x=19..24 & x=45..50, y=5..9)
    for hx in (19, 45):
        cv.hline(hx + 1, hx + 4, 5, steel[1])
        cv.hline(hx, hx + 5, 6, white[5])   # sunlit flat top hatch lid
        cv.hline(hx, hx + 5, 7, steel[4])
        cv.hline(hx, hx + 5, 8, steel[2])
        cv.set(hx + 2, 6, red[4])           # red pressure-relief valve wheel on hatch!
        cv.set(hx + 3, 6, red[5])

    # Rear Vertical Steel Access Ladder up left end of fuel tank (x=6..9, y=9..31)
    cv.vline(6, 9, 31, steel[3])
    cv.vline(9, 9, 31, steel[5])
    for ry in range(11, 30, 3):
        cv.hline(7, 8, ry, steel[4])
        cv.hline(7, 8, ry + 1, kuro[1])


def _draw_warrig_cargo_bed(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Variant 'b': Heavy armored stake flatbed on left (x=4..67) loaded with lashed supply crates."""
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    cha = R["cha"]
    red = R["red"]
    yellow = R["yellow"]
    midori = R["midori"]
    cedar = R["cedar"]
    wood = R["wood"]
    floorwood = R["floorwood"]

    # 1. Background North Stake-Bed Rail (0-deg horizontal at y=16..18, x=6..66)
    cv.hline(6, 66, 16, steel[1])
    cv.hline(6, 66, 17, steel[4])
    cv.hline(6, 66, 18, wood[3])

    # 2. Multi-Height Lashed Wasteland Cargo Load Sitting on 3/4 Flatbed (y=7..23, x=7..65)
    # Cargo A (left, x=8..21, y=10..23): Dual rusted/olive steel fuel drums standing upright in 3/4!
    for dx0, ramp in [(8, red), (15, midori)]:
        cv.hline(dx0 + 1, dx0 + 5, 10, ramp[1])     # 0-deg horizontal drum top rim
        cv.hline(dx0, dx0 + 6, 11, ramp[5])         # sunlit 3/4 circular drum lid!
        cv.hline(dx0, dx0 + 6, 12, ramp[4])
        cv.set(dx0 + 2, 11, steel[6])               # bung cap glint
        cv.hline(dx0, dx0 + 6, 13, ramp[5])         # south drum rim lip
        for dy in range(14, 23):
            c = ramp[3] if dy not in (16, 19) else steel[4]  # steel rolling hoops on drum
            cv.hline(dx0, dx0 + 6, dy, c)
            cv.set(dx0, dy, ramp[1])
            cv.set(dx0 + 6, dy, ramp[2])

    # Cargo B (center, x=22..44, y=7..23): Large Heavy Wooden Military Munitions Crate with 3/4 Top!
    cv.hline(23, 43, 7, wood[1])                    # 0-deg horizontal north crate edge
    cv.vline(22, 8, 22, wood[1])
    cv.hline(23, 43, 8, cedar[6])                   # sunlit 3/4 flat top wood planks!
    cv.hline(23, 43, 9, floorwood[5])
    cv.hline(23, 43, 10, cedar[4])                  # longitudinal plank seam across top
    cv.hline(23, 43, 11, floorwood[5])
    cv.hline(23, 43, 12, cedar[6])                  # 0-deg horizontal south crate top eave!
    # Vertical south crate wall with corner iron brackets & diagonal brace slats (y=13..22)
    cv.rect(23, 13, 43, 22, floorwood[3])
    cv.hline(23, 43, 13, wood[2])
    cv.hline(23, 43, 21, floorwood[4])
    cv.vline(23, 13, 22, floorwood[4])
    cv.vline(33, 13, 22, wood[2])                   # center vertical batten
    cv.vline(43, 13, 22, wood[2])
    # Diagonal wood slat braces & yellow hazard stencil on crate face
    for s in range(7):
        cv.set(25 + s, 14 + s, floorwood[4])
        cv.set(35 + s, 20 - s, floorwood[4])
    cv.hline(27, 30, 16, yellow[5])                 # stenciled military markings
    # Bolted steel corner reinforcements on crate
    for cx0 in (23, 42):
        cv.rect(cx0, 8, cx0 + 1, 9, steel[4])
        cv.rect(cx0, 13, cx0 + 1, 14, steel[4])

    # Cargo C (right against cab guard, x=45..65, y=8..23): Bleached Canvas Tarp Bundle over Steel Boxes!
    cv.hline(46, 64, 8, yellow[1])                  # 0-deg horizontal tarp ridge
    cv.hline(45, 65, 9, yellow[5])                  # sunlit 3/4 flat top canvas tarp plane
    cv.hline(45, 65, 10, yellow[4])
    cv.hline(45, 65, 11, yellow[3])                 # tarp fold crease
    cv.hline(45, 65, 12, yellow[5])                 # 0-deg horizontal south tarp shoulder
    cv.rect(45, 13, 65, 19, yellow[3])
    cv.hline(45, 65, 16, yellow[2])
    cv.hline(45, 65, 19, yellow[1])
    # Lower gunmetal steel ammo lockers peeking under canvas skirt (y=20..22)
    cv.rect(45, 20, 65, 22, steel[3])
    cv.hline(45, 65, 20, steel[5])

    # Taut tie-down ropes & steel chains lashing all crates down to flatbed hooks!
    for rx in (11, 18, 28, 38, 50, 60):
        top_y = 11 if rx < 22 else (8 if rx < 44 else 9)
        cv.vline(rx, top_y, 23, cha[5] if rx % 4 == 0 else steel[5])
        cv.set(rx, top_y, yellow[5])

    # 3. Heavy Armored Dropside Stake Flatbed Sidewall (x=5..67, y=23..30) — 100% 0-degree horizontal!
    cv.hline(5, 67, 23, steel[6])                   # bright sunlit south bed-rail top beam
    cv.hline(5, 67, 24, midori[4])
    cv.hline(5, 67, 25, midori[3])
    cv.hline(5, 67, 26, steel[2])                   # horizontal stamped dropside rib groove
    cv.hline(5, 67, 27, midori[3])
    cv.hline(5, 67, 28, cha[3])                     # lower rust weathering band
    cv.hline(5, 67, 29, steel[4])
    cv.hline(5, 67, 30, kuro[1])                    # strictly 0-deg horizontal bed bottom sill
    cv.vline(5, 23, 30, steel[2])
    cv.vline(67, 16, 30, steel[2])                  # heavy cab-guard bulkhead frame
    # Vertical riveted steel stake posts along dropside wall + upward armor spikes!
    for px in range(7, 67, 9):
        cv.vline(px, 22, 30, steel[4])
        cv.vline(px + 1, 23, 30, steel[1])
        cv.set(px, 21, white[5])                    # short defensive rail spike tip!


def draw_wl_tanker(variant: str = "a") -> Image.Image:
    """Draw 112x48 (7x3 tiles) heavy armored wasteland war-rig fuel tanker / cargo truck facing right.

    Variants:
      - 'a': Heavy rusted corrugated steel cylindrical fuel tanker war-rig (tank x=4..68
             with curved 3/4 top highlights, riveted steel hoop bands, top catwalk & hatches)
             + armored cab (x=70..104, flat steel roof y=6..15), slatted windshield,
             twin vertical exhaust stacks, spiked steel ram plow & 3 heavy treaded tires.
      - 'b': Heavy scrap cargo war-truck sharing the armored war-rig cab, twin exhaust stacks,
             spiked front ram plow & 3 heavy treaded tires, carrying lashed military crates,
             fuel drums & tarp cargo on an armored stake flatbed (x=4..68).
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported wl_tanker variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(112, 48)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    white = R["white"]
    glass = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]
    midori = R["midori"]

    if variant == "a":
        cab_out = cha[1]
        cab_roof_hi = steel[6]
        cab_roof_mid = steel[4]
        cab_roof_low = steel[3]
        cab_patch_hi = cha[6]
        cab_patch_mid = cha[4]
        cab_body_hi = cha[5]
        cab_body_mid = aka[3]
        cab_body_low = cha[2]
        hood_hi = cha[6]
        hood_mid = cha[4]
        hood_low = aka[3]
    else:
        cab_out = midori[1]
        cab_roof_hi = midori[6]
        cab_roof_mid = midori[4]
        cab_roof_low = midori[3]
        cab_patch_hi = steel[5]
        cab_patch_mid = steel[3]
        cab_body_hi = midori[5]
        cab_body_mid = midori[3]
        cab_body_low = midori[2]
        hood_hi = ibushi[6]
        hood_mid = ibushi[4]
        hood_low = ibushi[3]

    # 1. Crisp dark bunker-indigo ground contact shadow (y=41..46, x=4..109, ink[0], ZERO #000000)
    _draw_contact_shadow(cv, 4, 109, 41, 6, R)

    # 2. Left Rear Tank / Cargo Superstructure (x=4..68)
    if variant == "a":
        _draw_warrig_cylindrical_tank(cv, R)
    else:
        _draw_warrig_cargo_bed(cv, R)

    # 3. Heavy Ladder-Frame Subchassis, Tandem Diamond-Plate Fender & Saddle Fuel/Tool Locker (y=31..37)
    # Continuous horizontal heavy I-beam steel chassis rail (x=5..102, y=31..36)
    cv.hline(5, 102, 31, kuro[2])
    cv.hline(5, 102, 32, steel[2])
    cv.hline(5, 102, 33, steel[1])
    cv.hline(6, 102, 34, kuro[1])
    cv.hline(6, 102, 35, steel[2])
    cv.hline(6, 102, 36, kuro[1])                   # strictly 0-deg horizontal bottom chassis sill!

    # Rear heavy underride bumper, caged red taillights & mudflap (x=4..10, y=32..39)
    cv.rect(4, 32, 8, 37, steel[2])
    cv.hline(4, 8, 32, steel[4])
    cv.set(4, 33, red[5])                           # glowing crimson brake lamp
    cv.set(5, 33, red[4])
    cv.set(4, 34, orange[4])                        # amber turn lamp
    cv.rect(9, 35, 10, 40, kuro[1])                 # heavy rear rubber mudflap

    # Shared Tandem Rear Wheel Diamond-Plate Armor Fender (x=11..43, y=30..33) over cx=19 & cx=35
    cv.hline(12, 42, 30, steel[6])                  # 0-deg horizontal tandem fender top plate!
    cv.hline(11, 43, 31, steel[4])
    for dx_p in range(13, 42, 3):
        cv.set(dx_p, 31, white[5])                  # diamond-plate tread glints
    cv.hline(11, 43, 32, kuro[1])

    # Mid-ship Under-Slung Armored Diesel Saddle Drum & Spiked Tool Locker (x=45..67, y=32..37)
    cv.rect(45, 32, 56, 37, steel[3])               # ribbed cylindrical diesel saddle tank
    cv.hline(45, 56, 32, steel[5])
    cv.hline(45, 56, 33, steel[6])
    cv.hline(45, 56, 36, steel[2])
    cv.hline(45, 56, 37, kuro[1])
    cv.vline(48, 32, 37, kuro[2])                   # saddle tank mounting straps
    cv.vline(53, 32, 37, kuro[2])
    # Armored tool locker box with hazard stripe (x=58..67, y=32..37)
    cv.rect(58, 32, 67, 37, cha[3] if variant == "a" else midori[2])
    cv.hline(58, 67, 32, steel[5])
    cv.hline(60, 65, 34, yellow[4])
    cv.set(62, 34, kuro[1])
    cv.set(64, 34, kuro[1])
    cv.hline(58, 67, 37, kuro[1])

    # 4. Twin Vertical Perforated Exhaust Stacks Behind Cab (x=67..70, y=2..36)!
    # Seal lower tank-to-stack chassis mount (x=67..68, y=26..31) so zero transparent pinhole exists
    cv.rect(67, 26, 68, 31, kuro[1])
    # Far-side north exhaust stack peeking higher for 3/4 depth (x=67..68, y=2..14)
    cv.set(67, 2, steel[3])
    cv.set(68, 2, kuro[1])                          # curved turnout tip facing back-left
    cv.vline(68, 3, 14, steel[3])
    # Near-side south heavy perforated heat-shield exhaust stack (x=69..70, y=3..36)
    cv.set(68, 3, kuro[0])                          # soot-dark flared turnout mouth
    cv.set(69, 3, steel[5])
    cv.vline(69, 4, 36, steel[5])
    cv.vline(70, 4, 36, steel[2])
    # Perforated heat-shield muffler cage (y=10..27)
    cv.vline(68, 10, 27, steel[3])
    for my in range(11, 27, 2):
        cv.set(69, my, kuro[1])                     # heat-shield cooling holes
        cv.set(68, my, steel[5])

    # 5. Heavily Armored War-Rig Cab on Right (x=71..104) with Flat Steel Roof (y=6..15)!
    # 5a. Flat Welded-Steel Cab Roof (y=6..15, x=71..89 -> 10px tall = 25.6% height!)
    cv.hline(72, 88, 6, cab_out)                    # strictly 0-deg horizontal north cab roof edge
    cv.set(71, 7, cab_out)
    cv.set(89, 7, cab_out)
    cv.hline(72, 88, 7, cab_roof_hi)                # bright sunlit NW roof bevel
    cv.hline(71, 89, 8, cab_roof_mid)
    cv.hline(71, 89, 9, cab_roof_mid)
    cv.hline(71, 89, 10, cab_roof_low)
    cv.hline(71, 89, 11, cab_roof_mid)
    cv.hline(71, 89, 12, cab_roof_low)
    cv.hline(71, 89, 13, cab_roof_low)
    cv.hline(71, 89, 14, steel[2])                  # horizontal rain-gutter weld seam
    cv.hline(71, 89, 15, white[5])                  # strictly 0-deg horizontal bright south roof eave!

    # Rusted/steel welded roof hatch & dual chrome air-horn trumpets on flat roof (y=7..13)
    # Bolted circular roof gunner/escape hatch (x=74..80, y=8..12)
    cv.rect(74, 8, 80, 12, cab_patch_mid)
    cv.hline(74, 80, 8, cab_patch_hi)
    cv.hline(74, 80, 12, cab_out)
    cv.hline(76, 78, 10, steel[2])
    for rx in (73, 81, 87):
        cv.set(rx, 7, white[6])
        cv.set(rx, 13, steel[5])
    # Dual horizontal chrome air-horn trumpets mounted on right roof brow (x=83..89, y=7..9)
    cv.hline(83, 88, 7, white[6])
    cv.set(89, 7, kuro[1])                          # horn bell mouth facing right
    cv.hline(83, 88, 9, steel[5])
    cv.set(89, 9, kuro[1])

    # 3 Amber roof clearance marker lights above front brow (x=88..90, y=6..13)
    cv.set(89, 6, orange[5])
    cv.set(90, 10, orange[5])
    cv.set(90, 14, orange[5])

    # 5b. Steep Armored Slatted Front Windshield (x=90..94, y=7..21) — ZERO isometric skew!
    for step, wx in enumerate(range(90, 95)):
        wy_top = 7 + step
        wy_bot = min(21, 16 + step)
        cv.set(wx, wy_top, cab_out)
        if wy_top + 1 <= wy_bot:
            cv.vline(wx, wy_top + 1, wy_bot, glass[1])

    # Heavy horizontal steel armor louver slats + bright cyan-blue visor glass glints!
    for wx in range(90, 94):
        base_y = 8 + (wx - 90)
        cv.set(wx, base_y, steel[5])                # top armored steel louver
        cv.set(wx, base_y + 1, glass[6])            # bright sky reflection in slit
        cv.set(wx, base_y + 2, steel[4])            # mid armored louver
        cv.set(wx, base_y + 3, glass[4])            # lower slit
        cv.set(wx, base_y + 4, steel[3])            # lower armored louver
    cv.vline(94, 12, 20, kuro[1])                   # heavy armored windshield base cowl

    # 5c. Armored Cab Side Door Slit Window (x=72..92, y=16..21)
    cv.vline(71, 16, 35, cab_out)
    for wy in range(16, 22):
        xr = 89 + (wy - 16) // 2
        cv.hline(72, xr, wy, steel[3])
    # Bolted steel window shutter plate with narrow horizontal armored viewing slot (y=18..19)
    cv.rect(74, 17, 88, 20, steel[2])
    cv.hline(74, 88, 17, steel[5])
    cv.hline(75, 87, 18, glass[1])
    cv.hline(75, 87, 19, glass[2])
    # Sky glint & vertical welded bars across cab side slit
    cv.set(78, 18, glass[6])
    cv.set(84, 18, glass[5])
    for bx in (77, 80, 83, 86):
        cv.vline(bx, 17, 20, steel[4])

    # Continuous steep armored A-pillar & west mirror bracket (x=89..93, y=15..22)
    for step in range(7):
        ax = 89 + (step * 4) // 6
        ay = 15 + step
        cv.set(ax, ay, white[5])
        cv.set(ax + 1, ay, steel[3])
    # Tall West-Coast steel side mirror on A-pillar (x=88..89, y=17..21)
    cv.vline(88, 17, 21, white[6])
    cv.vline(89, 17, 21, kuro[1])

    # 5d. Long Flat 3/4 Armored War-Rig Engine Hood (x=93..104, y=15..23) — 0-degree horizontal!
    cv.hline(94, 103, 15, cab_out)                  # strictly 0-deg horizontal north hood outline
    cv.set(104, 16, cab_out)
    cv.hline(94, 103, 16, hood_hi)                  # sunlit 3/4 flat hood top plane!
    cv.hline(94, 104, 17, hood_mid)
    cv.hline(94, 104, 18, hood_mid)
    cv.hline(95, 102, 18, steel[2])                 # longitudinal center hood hinge seam
    cv.hline(94, 104, 19, hood_mid)
    cv.hline(94, 104, 20, hood_low)
    cv.hline(94, 104, 21, hood_low)
    cv.hline(93, 104, 22, steel[5])                 # strictly 0-deg horizontal south hood crest!

    # Welded steel supercharger intake scoop & horn skull/spike ornament on flat hood top!
    cv.rect(96, 13, 100, 17, steel[3])
    cv.hline(96, 100, 13, steel[6])
    cv.vline(101, 14, 16, red[4])                   # red air-intake mouth facing right
    cv.set(102, 14, steel[2])
    cv.set(103, 14, white[6])                       # gleaming steel hood-ornament spear on nose brow!
    cv.set(104, 14, steel[4])

    # 5e. Heavily Armored Cab Door, Louvered Engine Side & Front Fender (x=72..104, y=22..36)
    cv.hline(72, 92, 22, steel[5])                  # strictly 0-deg horizontal cab beltline
    for cy_row in range(23, 36):
        c = cab_body_hi if cy_row <= 25 else (cab_body_mid if cy_row <= 31 else cab_body_low)
        cv.hline(72, 103, cy_row, c)

    # Riveted scrap armor plate bolted onto cab door (x=74..84, y=24..32) + war-rig emblem!
    cv.rect(74, 24, 84, 32, cab_patch_mid)
    cv.hline(74, 84, 24, cab_patch_hi)
    cv.hline(74, 84, 32, cab_out)
    cv.vline(73, 22, 34, cab_out)                   # rear door shutline
    cv.vline(85, 22, 31, cab_out)                   # front door shutline
    cv.hline(75, 77, 25, white[5])                  # heavy door pull handle
    # Stenciled wasteland hazard skull/chevron insignia on cab door (x=78..81, y=27..29)
    cv.hline(78, 81, 27, white[5])
    cv.hline(79, 80, 28, kuro[1])
    cv.hline(79, 80, 29, yellow[5])

    # Diamond-plate cab step running board ahead of rear gap (x=73..80, y=35..37)
    cv.rect(73, 35, 80, 37, steel[3])
    cv.hline(73, 80, 35, steel[6])
    cv.hline(73, 80, 37, kuro[1])

    # Vertical cooling louvers along armored engine hood side (x=94..101, y=24..29)
    for lx in (95, 97, 99, 101):
        cv.vline(lx, 24, 29, cab_out)
        cv.vline(lx + 1, 24, 29, steel[4])

    # Vertical Right-Facing Armored Radiator Grille & Caged Headlamps (x=103..105, y=17..33)
    cv.vline(104, 17, 23, steel[4])
    cv.vline(105, 17, 24, steel[2])                 # upright armored radiator bull-nose
    for gy in (18, 20, 22):
        cv.set(104, gy, kuro[1])                    # radiator grille slots
    # Caged glowing halogen headlamp pod on right fender nose (x=103..105, y=24..26)
    cv.rect(103, 24, 105, 26, yellow[5])
    cv.set(104, 24, white[6])
    cv.set(105, 25, white[6])
    cv.hline(103, 105, 25, steel[2])                # protective horizontal stone-guard bar!

    # 6. Massive Spiked Steel War-Rig Ram Plow / Cowcatcher on Nose (x=102..110, y=23..40)!
    # Wedge-shaped bolted heavy steel plow body (wider at bottom: x=102..106 at top -> x=102..108 at bottom)
    for py in range(24, 41):
        extra = (py - 24) // 5                      # 0..3px forward wedge flare!
        rx = 105 + min(3, extra)
        cv.hline(102, rx, py, steel[3] if py <= 32 else steel[2])
        cv.set(102, py, kuro[1])                    # heavy mounting seam against nose
        cv.set(rx, py, steel[5])                    # bright angled steel plow leading edge!

    # Strictly 0-degree horizontal top & bottom welded plow plates + diagonal gusset ribs
    cv.hline(102, 105, 24, steel[6])
    cv.hline(102, 108, 40, kuro[1])
    cv.hline(103, 108, 39, steel[4])
    # Rust & yellow/red hazard chevron stripes painted across ram plow!
    for py, hcol in [(27, yellow[4]), (28, kuro[1]), (31, red[4]), (32, yellow[4]), (35, kuro[1]), (36, cha[4])]:
        cv.hline(103, 105 + min(3, (py - 24) // 5) - 1, py, hcol)

    # 4 Brutal Horizontal Forward-Jutting Steel Ram Spikes along Plow Leading Edge (y=26, 30, 34, 38)!
    for idx, sy in enumerate((26, 30, 34, 38)):
        sx0 = 106 + min(2, idx)
        tip_x = min(110, sx0 + 2)
        cv.hline(sx0, tip_x, sy, white[5])
        cv.set(sx0, sy, steel[6])
        cv.set(tip_x, sy, steel[3])                 # crisp dark-edged steel spike point!
        cv.hline(sx0, tip_x - 1, sy + 1, steel[1])

    # 7. Three Heavy 13x13 Treaded War-Rig Tires on Horizontal Axle (cx=19, cx=35, cx=88, cy=38 -> y=44)
    _draw_heavy_warrig_wheel(cv, 19, 38, R, is_steer=False, draw_individual_arch=False)
    _draw_heavy_warrig_wheel(cv, 35, 38, R, is_steer=False, draw_individual_arch=False)
    _draw_heavy_warrig_wheel(
        cv,
        88,
        38,
        R,
        is_steer=True,
        draw_individual_arch=True,
        arch_top=steel[5],
        arch_lip=cab_out,
    )

    return cv.im


# =============================================================================
# 4X PREVIEW COMPOSITOR ON DUSTY CRACKED WASTELAND ROAD
# =============================================================================


def build_wasteland_preview_1x() -> Image.Image:
    """Compose all 4 variants (buggy a/b + tanker a/b) on a dusty cracked wasteland highway (1x)."""
    R = _get_ramps()
    tarmac = R["tarmac"]
    asphalt = R["asphalt"]
    soil = R["soil"]
    earth = R["earth"]
    cha = R["cha"]
    yellow = R["yellow"]
    stone = R["stone"]

    # 16px tile-aligned 1x road canvas: 256x112 (16x7 tiles -> 1024x448 at 4x)
    w, h = 256, 112
    cv = Canvas(w, h)

    # Top dry wasteland dirt shoulder & rubble verge (y=0..11)
    for y in range(0, 10):
        base = soil[3] if (y % 3 != 0) else earth[2]
        cv.hline(0, w - 1, y, base)
        for x in range(w):
            hval = ((x * 73 + y * 151) ^ (x * 19)) & 31
            if hval == 0:
                cv.set(x, y, soil[4])
            elif hval == 1:
                cv.set(x, y, soil[2])
    # Crumbled concrete highway curb edge (y=10..11)
    cv.hline(0, w - 1, 10, stone[4])
    cv.hline(0, w - 1, 11, asphalt[1])
    for x in range(9, w - 9, 23):
        cv.hline(x, min(w - 2, x + 4), 10, soil[3])  # drifted sand breaking over curb

    # Cracked, sun-baked post-apocalyptic asphalt highway (y=12..101)
    for y in range(12, 102):
        base = tarmac[2] if (y % 6 != 0) else tarmac[3]
        cv.hline(0, w - 1, y, base)
        # Organic non-periodic asphalt grit & blown desert dust speckles
        for x in range(w):
            hval = ((x * 131 + y * 97 + (x ^ y) * 17) >> 2) & 63
            if hval == 0:
                cv.set(x, y, tarmac[1])
            elif hval == 1:
                cv.set(x, y, tarmac[3])
            elif hval == 2:
                cv.set(x, y, soil[2])

    # Subtle asphalt cracks in open road areas away from vehicle silhouettes
    crack_seeds = [(6, 30), (118, 28), (236, 26), (124, 46), (244, 78)]
    for cx0, cy0 in crack_seeds:
        for s in range(7):
            cv.set(cx0 + s, cy0 + ((s * 3) % 3) - 1, asphalt[1])

    # Faded, sand-eroded yellow dashed center highway divider (y=50..51)
    for x in range(12, w - 12, 32):
        for dx in range(16):
            if (x + dx) % 5 != 0:  # eroded flaking paint!
                cv.set(x + dx, 50, yellow[3])
                cv.set(x + dx, 51, yellow[2])

    # Bottom cracked curb & dry wasteland sand shoulder (y=102..111)
    cv.hline(0, w - 1, 102, stone[3])
    for y in range(103, h):
        cv.hline(0, w - 1, y, soil[2] if y % 2 == 0 else soil[3])
        for x in range(w):
            hval = ((x * 59 + y * 113) ^ (y * 23)) & 31
            if hval == 0:
                cv.set(x, y, cha[4])
            elif hval == 1:
                cv.set(x, y, earth[3])

    road = cv.im
    # Top lane (y=15): Armored Buggy variants 'a' and 'b' (each 80x32)
    road.alpha_composite(draw_wl_buggy("a"), (28, 15))
    road.alpha_composite(draw_wl_buggy("b"), (148, 15))

    # Bottom lane (y=53): Heavy War-Rig Tanker / Cargo Truck variants 'a' and 'b' (each 112x48)
    road.alpha_composite(draw_wl_tanker("a"), (12, 53))
    road.alpha_composite(draw_wl_tanker("b"), (132, 53))

    return road


# =============================================================================
# CLI ENTRYPOINT & STRICT PALETTE / CRAFT VERIFICATION
# =============================================================================


def _format_report(label: str, rep: SpriteReport) -> str:
    return (
        f"{label}: size={rep.width}x{rep.height} opaque={rep.opaque_pixels} "
        f"colors={rep.unique_colors} pv={rep.palette_violations} av={rep.alpha_violations} "
        f"pure_black={rep.pure_black_pixels} dark_outline={rep.dark_outline_ratio:.2f} "
        f"flat_rect={rep.flat_rect_ratio:.2f} oklab_dl={rep.oklab_dl_span:.2f} "
        f"adj_dl={rep.adj_oklab_dl:.2f} sha256={rep.pixel_sha256} ok={rep.ok}"
    )


def main() -> None:
    out_dir = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else DEFAULT_OUT_DIR
    pieces_dir = out_dir / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)

    # 1. Save canonical primary pieces + 4x previews
    buggy_a = draw_wl_buggy("a")
    tanker_a = draw_wl_tanker("a")

    assert buggy_a.size == (80, 32), f"Expected (80, 32), got {buggy_a.size}"
    assert tanker_a.size == (112, 48), f"Expected (112, 48), got {tanker_a.size}"

    buggy_1x_path = pieces_dir / "wl-veh-armored-buggy-a.png"
    tanker_1x_path = pieces_dir / "wl-veh-fuel-tanker-a.png"
    buggy_4x_path = out_dir / "wl-veh-armored-buggy-a_4x.png"
    tanker_4x_path = out_dir / "wl-veh-fuel-tanker-a_4x.png"
    preview_4x_path = out_dir / "preview_wl_b1_4x.png"

    buggy_a.save(buggy_1x_path)
    tanker_a.save(tanker_1x_path)
    buggy_a.resize((80 * 4, 32 * 4), Image.Resampling.NEAREST).save(buggy_4x_path)
    tanker_a.resize((112 * 4, 48 * 4), Image.Resampling.NEAREST).save(tanker_4x_path)

    preview_1x = build_wasteland_preview_1x()
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4), Image.Resampling.NEAREST
    ).save(preview_4x_path)

    print("=== Primary Canonical Pieces ===")
    for label, path, uclass in [
        ("pieces/wl-veh-armored-buggy-a.png", buggy_1x_path, "truck-side"),
        ("pieces/wl-veh-fuel-tanker-a.png", tanker_1x_path, "bus-side"),
    ]:
        rep = verify_sprite(
            path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class=uclass,
            check_craft=True,
        )
        print(_format_report(label, rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep.errors}")

    # 2. Verify ALL 4 variants (buggy a/b + tanker a/b) via verify_sprite
    print("\n=== All 4 Variants Verification (a/b) ===")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for v in ("a", "b"):
            bp = tmp_dir / f"wl-veh-armored-buggy-{v}.png"
            draw_wl_buggy(v).save(bp)
            brep = verify_sprite(
                bp,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class="truck-side",
                check_craft=True,
            )
            print(_format_report(f"draw_wl_buggy(variant={v!r})", brep))
            if not brep.ok or brep.palette_violations or brep.alpha_violations or brep.pure_black_pixels:
                raise SystemExit(f"Verification failed for draw_wl_buggy({v}): {brep.errors}")

        for v in ("a", "b"):
            tp = tmp_dir / f"wl-veh-fuel-tanker-{v}.png"
            draw_wl_tanker(v).save(tp)
            trep = verify_sprite(
                tp,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class="bus-side",
                check_craft=True,
            )
            print(_format_report(f"draw_wl_tanker(variant={v!r})", trep))
            if not trep.ok or trep.palette_violations or trep.alpha_violations or trep.pure_black_pixels:
                raise SystemExit(f"Verification failed for draw_wl_tanker({v}): {trep.errors}")

    # 3. Verify 4x preview PNGs also pass pv=0, av=0, pure_black=0
    print("\n=== 4x Previews Verification ===")
    for label, p4 in [
        ("wl-veh-armored-buggy-a_4x.png", buggy_4x_path),
        ("wl-veh-fuel-tanker-a_4x.png", tanker_4x_path),
        ("preview_wl_b1_4x.png", preview_4x_path),
    ]:
        rep4 = verify_sprite(p4, allowed_rgb, forbid_pure_black=True)
        print(_format_report(label, rep4))
        if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep4.errors}")


if __name__ == "__main__":
    main()
