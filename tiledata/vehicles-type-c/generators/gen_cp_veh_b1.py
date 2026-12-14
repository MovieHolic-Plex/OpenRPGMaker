#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Cyberpunk City Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 cyberpunk city vehicle chassis
(facing right, 100% 0-degree horizontal roof/hood/armor-deck/beltline/sill edges,
generous flat top roof planes >= 20% height, zero diagonal/isometric skew,
crisp dark-indigo ground contact shadow using ink[0], ZERO #000000):

  1. pieces/cp-veh-cyber-taxi-a.png (80x32, 5x2 tiles)
     Sleek retro-futuristic wedge-profile cyberpunk cab facing right.
     Callable: draw_cyber_taxi(variant="a")
       - "a": yellow/gunmetal neon cab with cyan holo-taxi roof bar & cyan under-glow
       - "b": dark-steel/cyan neon coupe with glowing aero transponder & cyan lightbar
       - "c": crimson/magenta street racer with neon pink holo bar & magenta under-glow

  2. pieces/cp-veh-corp-apc-a.png (96x48, 6x3 tiles)
     Heavy 6-wheel corporate security armored APC facing right.
     Callable: draw_corp_apc(variant="a")
       - "a": dark-navy/cyan corporate security APC with roof turret/sensor pod & dual red/cyan strobes
       - "b": charcoal/amber tactical SWAT van/APC with optical turret pod & dual red/amber strobes

Also saves 4x nearest-neighbor previews:
  - cp-veh-cyber-taxi-a_4x.png
  - cp-veh-corp-apc-a_4x.png
  - preview_cp_b1_4x.png (all 5 variants on dark wet cyberpunk neon asphalt)

Verifies every PNG & variant against fable-city.json via objectgen_v2.palette.verify_sprite
(pv=0, av=0, pure_black=0).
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


def _draw_indigo_contact_shadow(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    R: dict[str, list[RGBA]],
    *,
    extra_row: bool = False,
    underglow_mid: RGBA | None = None,
    underglow_dim: RGBA | None = None,
    ug_x0: int = 0,
    ug_x1: int = -1,
) -> None:
    """Crisp dark-indigo grounded contact shadow using ink[0] (#1a1226) + ink[1] tips."""
    ink = R["ink"]
    cv.hline(x0 + 3, x1 - 3, y_top, ink[0])
    cv.hline(x0 + 1, x1 - 1, y_top + 1, ink[0])
    cv.hline(x0, x1, y_top + 2, ink[0])
    cv.set(x0, y_top + 2, ink[1])
    cv.set(x1, y_top + 2, ink[1])
    cv.hline(x0 + 2, x1 - 2, y_top + 3, ink[0])
    cv.set(x0 + 2, y_top + 3, ink[1])
    cv.set(x1 - 2, y_top + 3, ink[1])
    if extra_row:
        cv.hline(x0 + 6, x1 - 6, y_top + 4, ink[0])
        cv.set(x0 + 6, y_top + 4, ink[1])
        cv.set(x1 - 6, y_top + 4, ink[1])
    # Subtle wet-asphalt under-glow bounce along center shadow core while keeping ink[0] anchor
    if underglow_mid is not None and ug_x1 >= ug_x0:
        cv.hline(ug_x0, ug_x1, y_top, underglow_mid)
        if underglow_dim is not None:
            cv.hline(ug_x0 + 2, ug_x1 - 2, y_top + 1, underglow_dim)


def _draw_cyber_aero_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    flare_top: RGBA,
    flare_lip: RGBA,
    hub_glow: RGBA,
) -> None:
    """Crisp 9x9 dark rubber tire + angular wheel-arch flare + sleek dark-hubbed cyber turbine rim."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]

    # Angular trapezoidal cyberpunk fender arch flare (strictly 0-deg horizontal top!)
    cv.hline(cx - 4, cx + 4, cy - 6, flare_top)
    cv.hline(cx - 5, cx + 5, cy - 5, flare_lip)
    cv.set(cx - 5, cy - 4, flare_lip)
    cv.set(cx + 5, cy - 4, flare_lip)

    # Recessed dark wheelhouse void above tire
    for dy in range(-4, 2):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 26:
                cv.set(cx + dx, cy + dy, ink[0])

    # 9x9 circular low-profile cyber tire (touches cy + 4 = 26)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 20:
                if dy == 4 or dx == 4:
                    c = kuro[0]
                elif dy <= -2 and dx <= 1:
                    c = asphalt[3]  # crisp NW rubber shoulder sheen
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # Sleek 5x5 dark-hubbed aero-disc / carbon-gunmetal turbine wheel
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.set(cx + dx, cy + dy, kuro[2])
    # Gunmetal outer machined aero-ring glints (NW brighter, SE darker)
    for sx, sy in [(-1, -2), (0, -2), (-2, -1), (-2, 0), (1, -1)]:
        cv.set(cx + sx, cy + sy, steel[4])
    for sx, sy in [(2, 0), (1, 1), (0, 2), (-1, 1)]:
        cv.set(cx + sx, cy + sy, steel[2])
    # Dark carbon recessed center cap + 1px neon cyber center locknut accent
    cv.set(cx - 1, cy, kuro[1])
    cv.set(cx + 1, cy, kuro[1])
    cv.set(cx, cy - 1, steel[3])
    cv.set(cx, cy + 1, kuro[1])
    cv.set(cx, cy, hub_glow)


def _draw_apc_armored_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    arch_hi: RGBA,
    arch_mid: RGBA,
    arch_dark: RGBA,
    hub_accent: RGBA,
) -> None:
    """Heavy 13x13 off-road run-flat armored APC tire + bolted octagonal CTIS armored hub."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]

    # Heavy trapezoidal armored fender eyebrow (strictly 0-deg horizontal crown at cy - 8)
    cv.hline(cx - 5, cx + 5, cy - 8, arch_hi)
    cv.hline(cx - 6, cx + 6, cy - 7, arch_mid)
    cv.set(cx - 7, cy - 6, arch_mid)
    cv.set(cx + 7, cy - 6, arch_mid)
    cv.vline(cx - 7, cy - 5, cy - 1, arch_dark)
    cv.vline(cx + 7, cy - 5, cy - 1, arch_dark)

    # Deep dark armored wheelwell recess
    for dy in range(-6, 3):
        for dx in range(-6, 7):
            if dx * dx + dy * dy <= 42:
                cv.set(cx + dx, cy + dy, ink[0])

    # Massive 13x13 chunky treaded run-flat armored tire (dx,dy in -6..6, touches cy + 6 = 40)
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            r2 = dx * dx + dy * dy
            if r2 <= 38:
                is_outer = r2 >= 26
                if dy >= 5 or dx >= 5:
                    c = kuro[0]
                elif is_outer and ((dx + dy) % 2 == 0) and dy <= 2:
                    # Alternating chunky armored tread lugs around upper/side perimeter
                    c = asphalt[3] if (dy <= -3 and dx <= 2) else asphalt[2]
                elif dy <= -3 and dx <= 1:
                    c = asphalt[2]
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # Heavy 7x7 bolted dark-gunmetal armored CTIS wheel hub (dx,dy in -3..3)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 11:
                cv.set(cx + dx, cy + dy, steel[2])
    # Sunlit NW beveled beadlock ring & lug bolts
    for sx, sy in [(-1, -3), (0, -3), (1, -3), (-3, -1), (-3, 0), (-2, -2)]:
        cv.set(cx + sx, cy + sy, steel[4])
    for sx, sy in [(3, 0), (3, 1), (0, 3), (1, 3), (2, 2), (-2, 2)]:
        cv.set(cx + sx, cy + sy, kuro[2])
    # Inner armored planetary gear hub cap + CTIS status pip
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, kuro[2])
    cv.set(cx - 1, cy - 1, steel[5])
    cv.set(cx + 1, cy + 1, kuro[1])
    cv.set(cx, cy, hub_accent)


def draw_cyber_taxi(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) sleek retro-futuristic wedge cyberpunk cab facing right.

    Variants:
      - 'a': Yellow/gunmetal neon cab with glowing cyan holo-taxi roof bar & cyan under-glow
      - 'b': Dark-steel/cyan neon coupe with glowing cyan aero roof pod & ice-cyan lightbar
      - 'c': Crimson/magenta street racer with neon pink holo roof fin & magenta under-glow
    """
    if variant not in ("a", "b", "c"):
        raise ValueError(f"Unsupported cyber_taxi variant {variant!r}; expected 'a', 'b', or 'c'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    cream = R["cream"]
    glass = R["glass"]
    teal = R["teal"]
    blue = R["blue"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    maple = R["maple"]
    pink = R["pink"]
    cha = R["cha"]

    # Livery & neon palette per variant (100% locked fable-city.json)
    if variant == "a":
        # Canonical Amber-Yellow & Gunmetal Cyberpunk Neon Cab + Cyan Holo-Bar & Cyan Under-Glow
        out_n = cha[2]            # warm dark amber-brown sel-out (#5a2e33)
        out_gun = kawara[1]       # dark gunmetal sel-out (#2a2c4a)
        top_spec = cream[6]       # sunlit roof/hood eave specular (#faf3dc)
        top_bright = yellow[5]    # bright sunlit yellow roof/hood crown (#f8eca0)
        top_mid = yellow[4]       # main vibrant yellow top plane (#ecd060)
        top_shade = orange[4]     # rich amber-yellow warm falloff (#e8a448)
        top_seam = yellow[2]      # recessed panel seam (#aa8024)
        side_up = yellow[4]       # bright upper wedge shoulder
        side_mid = orange[4]      # vibrant amber-yellow mid door
        side_low = orange[3]      # lower amber bevel above gunmetal skirt
        shut_col = yellow[1]      # crisp dark amber door shutline
        gun_hi = steel[4]         # angular gunmetal trim highlight
        gun_mid = kawara[3]       # gunmetal body cladding (#51597c)
        gun_dark = kawara[2]      # gunmetal shadow (#3b4263)
        holo_core = white[6]      # blazing holo-taxi core
        holo_hi = glass[6]        # glowing pale-cyan holo bar (#c4e0e4)
        holo_mid = teal[5]        # neon cyan holo glow (#a4dcc0)
        holo_edge = teal[3]       # deep cyan holo bezel (#3c9888)
        ug_bright = glass[6]      # glowing cyan under-glow center
        ug_mid = teal[4]          # cyan under-glow strip (#6cbca0)
        ug_bounce = teal[1]       # subtle wet-asphalt cyan bounce
        ug_dim = teal[0]
        head_core = cream[6]      # neon-yellow LED front lightbar core
        head_glow = yellow[5]     # neon-yellow LED outer bar
        head_accent = orange[5]   # warm amber corner LED
        hub_glow = teal[4]
    elif variant == "b":
        # Dark-Steel / Gunmetal Cyber Coupe + Electric Cyan Neon Trim & Cyan Lightbar
        out_n = kawara[2]         # gunmetal-blue sel-out (#3b4263)
        out_gun = kawara[1]
        top_spec = cw[5]          # cool metallic eave specular (#eef2f2)
        top_bright = kawara[6]    # sunlit brushed titanium-steel crown (#adb3ba)
        top_mid = kawara[5]       # main dark-steel top plane (#8a94a8)
        top_shade = kawara[4]     # steel falloff (#6a7592)
        top_seam = kawara[2]      # panel groove
        side_up = kawara[5]
        side_mid = steel[3]
        side_low = kawara[2]
        shut_col = kuro[1]
        gun_hi = steel[5]
        gun_mid = kuro[3]
        gun_dark = kuro[2]
        holo_core = white[6]
        holo_hi = glass[6]
        holo_mid = blue[5]
        holo_edge = blue[3]
        ug_bright = glass[6]
        ug_mid = teal[4]
        ug_bounce = teal[1]
        ug_dim = blue[0]
        head_core = white[6]
        head_glow = glass[6]
        head_accent = teal[4]
        hub_glow = glass[6]
    else:
        # Crimson / Magenta Street Racer + Hot Pink Holo-Bar & Magenta Under-Glow
        out_n = maple[2]          # deep crimson sel-out (#701c2c)
        out_gun = kuro[2]
        top_spec = pink[5]        # hot pastel-pink metallic specular (#f4c8cc)
        top_bright = red[5]       # sunlit crimson-coral crown (#ee9a6a)
        top_mid = red[4]          # vibrant crimson top plane (#d86a44)
        top_shade = red[3]        # deep red falloff (#b84434)
        top_seam = maple[2]       # panel seam
        side_up = red[4]
        side_mid = red[3]
        side_low = maple[3]
        shut_col = maple[1]
        gun_hi = steel[4]
        gun_mid = kuro[3]
        gun_dark = kuro[2]
        holo_core = white[6]
        holo_hi = pink[5]
        holo_mid = pink[4]
        holo_edge = pink[2]
        ug_bright = pink[5]
        ug_mid = pink[3]
        ug_bounce = pink[0]
        ug_dim = maple[0]
        head_core = white[6]
        head_glow = pink[5]
        head_accent = yellow[5]
        hub_glow = pink[4]

    # 1. Crisp dark-indigo ground contact shadow (y=25..29, x=6..74, ink[0] primary + subtle neon bounce)
    _draw_indigo_contact_shadow(
        cv,
        6,
        74,
        25,
        R,
        extra_row=True,
        underglow_mid=ug_bounce,
        underglow_dim=ug_dim,
        ug_x0=28,
        ug_x1=51,
    )

    # 2. Clearly Visible Flat Horizontal 3/4 Roof Plane (y=4..10, x=24..49 -> 7px = 30.4% height!)
    cv.hline(25, 48, 4, out_n)               # 100% 0-deg horizontal north roof outline
    cv.set(24, 5, out_n)
    cv.set(49, 5, out_n)
    cv.hline(25, 48, 5, top_spec)            # bright sunlit north roof bevel
    cv.hline(24, 49, 6, top_bright)
    cv.hline(24, 49, 7, top_mid)
    # Recessed gunmetal roof tech-seam / sensor rail at y=8
    cv.hline(24, 49, 8, top_seam)
    cv.hline(27, 32, 8, gun_mid)
    cv.hline(24, 49, 9, top_shade)
    cv.hline(24, 49, 10, top_spec)           # 100% 0-deg horizontal south roof eave highlight!

    # Glowing Holo-Taxi Roof Bar / Cyber Transponder perched on flat 3/4 roof (x=33..45, y=2..7)
    if variant == "a":
        # Sleek gunmetal pedestal + translucent glowing cyan HOLO-TAXI sign bar
        cv.hline(35, 43, 2, holo_edge)       # 0-deg horizontal holo-bar top aura
        cv.set(34, 3, holo_edge)
        cv.set(44, 3, holo_edge)
        cv.hline(35, 43, 3, holo_hi)         # glowing cyan holo top bar
        cv.set(37, 3, holo_core)             # crisp pixel holo "TAXI" glyph pulses
        cv.set(39, 3, holo_core)
        cv.set(41, 3, holo_core)
        cv.set(34, 4, holo_edge)
        cv.set(44, 4, holo_edge)
        cv.hline(35, 43, 4, holo_mid)
        cv.set(36, 4, holo_core)
        cv.set(39, 4, holo_hi)
        cv.set(42, 4, holo_core)
        # Angular gunmetal roof mounting plinth inside flat roof plane (y=5..6)
        cv.hline(33, 45, 5, kuro[2])
        cv.set(34, 5, steel[4])
        cv.set(44, 5, steel[4])
        cv.hline(34, 44, 6, kuro[1])
        cv.hline(34, 44, 7, top_seam)        # 1px contact shadow on sunlit roof
    elif variant == "b":
        # Low-profile coupe aero sensor fin & glowing cyan telemetry strip (x=35..44, y=3..6)
        cv.hline(36, 43, 3, holo_edge)
        cv.hline(36, 43, 4, holo_hi)
        cv.set(38, 4, holo_core)
        cv.set(41, 4, holo_core)
        cv.hline(35, 44, 5, kuro[2])
        cv.set(35, 5, steel[5])
        cv.hline(35, 44, 6, top_seam)
    else:
        # Street-racer dual-fin roof scoop + glowing neon magenta-pink telemetry bar (x=34..44, y=3..6)
        cv.hline(35, 43, 3, holo_edge)
        cv.hline(35, 43, 4, holo_hi)
        cv.hline(38, 40, 4, holo_core)
        cv.hline(34, 44, 5, kuro[2])
        cv.set(34, 5, red[5])
        cv.set(44, 5, steel[4])
        cv.hline(35, 43, 6, top_seam)

    # 3. Rear Fastback Slatted Louver Vents (x=14..23, y=5..14) & Flat Rear Spoiler Deck (x=6..15, y=10..15)
    # Gunmetal fastback spine with 4 horizontal dark-slatted engine/battery cooling louvers!
    for lx in range(15, 24):
        y_n = max(5, 10 - (lx - 14) // 2)
        cv.set(lx, y_n, out_gun)
        for ly in range(y_n + 1, 15):
            # Alternating horizontal louver slat & dark cooling vent slot
            if ly in (7, 9, 11, 13):
                cv.set(lx, ly, kuro[1])      # recessed louver vent slot
            elif ly in (6, 8, 10, 12):
                cv.set(lx, ly, steel[4] if lx >= 18 else steel[3])  # sunlit gunmetal louver blade
            else:
                cv.set(lx, ly, gun_mid)

    # Flat horizontal 3/4 rear Kamm-tail deck & raised cyber rear spoiler lip (x=6..15, y=10..15)
    cv.hline(7, 14, 10, out_gun)             # 100% 0-deg horizontal rear spoiler north edge
    cv.set(6, 11, out_gun)
    cv.hline(7, 14, 11, gun_hi)              # sunlit gunmetal rear spoiler blade
    cv.hline(7, 10, 12, kuro[2])             # spoiler underside shadow
    cv.hline(11, 15, 12, top_bright)         # flat rear deck top
    cv.set(6, 12, out_gun)
    cv.set(6, 13, out_gun)
    cv.hline(7, 15, 13, top_mid)
    cv.hline(8, 14, 13, gun_mid)             # recessed rear trunk heat-vent panel
    cv.set(6, 14, out_gun)
    cv.hline(7, 15, 14, top_shade)
    cv.set(6, 15, out_n)
    cv.hline(7, 15, 15, top_spec)            # 100% 0-deg horizontal rear deck south crest

    # 4. Steeply Raked Dark Glass Canopy (x=50..56, y=5..14) + Angular Wedge Front Hood (x=55..73, y=10..15)
    # Steep 3/4 front windshield (x=50..56)
    for wx in range(50, 57):
        y_top = 5 + (wx - 50) * 5 // 6
        cv.set(wx, y_top, out_gun)
        y_bot = min(14, 10 + (wx - 49))
        if y_top + 1 <= y_bot:
            cv.vline(wx, y_top + 1, y_bot, glass[0] if wx >= 54 else glass[1])

    # Razor-sharp diagonal cyan neon/sky reflections across steeply raked dark windshield
    for wx, wy in [(50, 7), (51, 8), (52, 9), (53, 10), (54, 11)]:
        cv.set(wx, wy, glass[6])
        if wy + 1 <= 13:
            cv.set(wx, wy + 1, glass[3])
    cv.vline(56, 11, 14, kuro[1])            # recessed aero wiper cowl at windshield base
    cv.set(54, 13, holo_hi)                  # glowing cyber HUD dash indicator inside lower windshield!

    # Flat Horizontal Wedge 3/4 Front Hood Plane (x=56..73, y=10..15) — 100% 0-degree horizontal!
    cv.hline(57, 69, 10, out_n)              # strictly 0-deg horizontal north hood outline
    cv.set(70, 11, out_n)
    cv.hline(57, 69, 11, top_spec)           # sunlit north hood bevel
    cv.set(71, 12, out_n)
    cv.hline(57, 70, 12, top_bright)
    cv.hline(59, 67, 12, top_spec)           # sunlit NW hood crown
    cv.set(72, 13, out_n)
    cv.hline(57, 71, 13, top_mid)
    # Recessed gunmetal NACA hood intake vent & cyber panel seam (strictly horizontal!)
    cv.hline(60, 67, 13, gun_dark)
    cv.hline(61, 64, 13, kuro[1])
    cv.set(65, 13, gun_hi)
    cv.set(73, 14, out_n)
    cv.hline(56, 72, 14, top_shade)
    cv.set(73, 15, out_n)
    cv.hline(55, 72, 15, top_spec)           # 100% 0-deg horizontal south hood-fender crest!

    # 5. Angular Dark-Tinted Side Canopy Glass (x=21..54, y=11..14)
    for wy in range(11, 15):
        xl = 24 - (wy - 11)
        xr = 49 + (wy - 11)
        g_col = glass[0] if wy <= 12 else (glass[1] if wy == 13 else glass[2])
        cv.hline(xl, xr, wy, g_col)

    # Re-assert crisp C-pillar buttress (left) & steep A-pillar (right)
    for step in range(5):
        cx_p = 24 - step
        cy_p = 10 + step
        cv.set(cx_p, cy_p, gun_hi if variant == "a" else top_spec)
        if step < 4:
            cv.set(cx_p - 1, cy_p, gun_mid)
        ax_p = 49 + step
        ay_p = 10 + step
        cv.set(ax_p, ay_p, top_spec)
        if step < 4:
            cv.set(ax_p + 1, ay_p + 1, top_spec)
            cv.set(ax_p, ay_p + 1, top_shade)
    cv.set(54, 15, top_spec)
    # Restore glowing HUD indicator pixel at windshield corner
    cv.set(54, 13, holo_hi)

    # Upper dark window weatherstrip, raked B-pillar & quarter glass divider
    cv.hline(25, 48, 11, kuro[1])
    cv.vline(27, 11, 14, kuro[1])            # rear quarter-window strut
    cv.set(38, 11, kuro[1])                  # sleek forward-raked cyber B-pillar
    cv.set(38, 12, steel[3])
    cv.set(37, 13, kuro[1])
    cv.set(37, 14, steel[3])

    # Crisp 45-degree cyan neon/sky reflections on dark side canopy glass
    for d in range(3):
        cv.set(30 + d, 14 - d, glass[5])
        cv.set(31 + d, 14 - d, glass[3])
    for d in range(4):
        cv.set(42 + d, 14 - d, glass[6] if d in (1, 2) else glass[5])
        cv.set(43 + d, 14 - d, glass[3])

    # Sleek door-mounted cyber rear-view camera winglet (x=50..51, y=13..14)
    cv.set(50, 13, gun_hi)
    cv.set(51, 13, kuro[1])
    cv.set(51, 14, holo_mid)                 # tiny side repeater LED on camera pod

    # Strictly 0-degree horizontal gunmetal/chrome beltline trim along cabin (y=15, x=16..54)
    cv.hline(16, 22, 15, gun_hi)
    cv.hline(23, 54, 15, top_spec if variant != "a" else steel[5])

    # 6. Angular Gunmetal & Vibrant Body Side, Tech Livery & Cyan Under-Glow Strip (y=16..23)
    cv.hline(8, 72, 16, side_up)             # bright sunlit upper wedge crease
    cv.hline(8, 72, 17, side_mid)
    cv.hline(8, 72, 18, side_mid)

    # Variant-specific cyberpunk waist tech-stripe along y=18 (100% 0-degree horizontal!)
    if variant == "a":
        # Angular gunmetal side accent band + iconic yellow/dark cyber-cab checker blocks!
        cv.hline(13, 67, 18, gun_dark)
        for cx_chk in range(30, 49, 2):
            cv.set(cx_chk, 18, yellow[5])
            cv.set(cx_chk + 1, 18, kuro[1])
        # Subtle cyan data pips flanking checker band
        cv.set(28, 18, holo_hi)
        cv.set(50, 18, holo_hi)
    elif variant == "b":
        # Continuous electric-cyan neon waist trim across dark-steel coupe
        cv.hline(14, 67, 18, teal[4])
        cv.hline(29, 50, 18, glass[6])
    else:
        # Glowing hot-pink / white street-racer speed stripe
        cv.hline(13, 67, 18, pink[4])
        cv.hline(29, 50, 18, pink[5])
        cv.set(32, 18, white[6])
        cv.set(46, 18, white[6])

    cv.hline(8, 72, 19, side_low)
    # Sculpted angular gunmetal lower body cladding & aero side intake vents (y=20..21)
    cv.hline(8, 72, 20, gun_mid)
    cv.hline(28, 51, 20, gun_hi)             # sculpted gunmetal rocker step between wheels
    cv.hline(8, 72, 21, gun_dark)

    # Recessed vertical aero brake-cooling ducts behind front wheel (x=51..52) & ahead of rear wheel (x=28..29)
    cv.vline(28, 19, 21, kuro[1])
    cv.vline(51, 19, 21, kuro[1])

    # Glowing 0-degree horizontal cyber under-glow accent strip along lower rocker skirt (y=22)!
    cv.hline(8, 72, 22, kuro[1])
    cv.hline(27, 52, 22, ug_mid)             # continuous glowing neon under-glow tube between wheels
    cv.hline(32, 47, 22, ug_bright)          # high-intensity neon core
    cv.hline(10, 13, 22, ug_mid)             # rear diffuser under-glow accent
    cv.hline(66, 70, 22, ug_mid)             # front splitter under-glow accent

    # Strictly 0-degree horizontal bottom chassis sill (y=23)
    cv.hline(9, 73, 23, out_gun)
    cv.hline(27, 52, 23, kuro[1])

    # Crisp door shutlines & flush cyber door handles
    for dx_s in (27, 38, 52):
        cv.vline(dx_s, 16, 17, shut_col)
        cv.vline(dx_s, 19, 20, shut_col)
    # Sleek 2px flush metallic cyber door handles (rear passenger x=29..30, driver x=40..41)
    cv.hline(29, 30, 16, cw[4])
    cv.hline(29, 30, 17, kuro[1])
    cv.hline(40, 41, 16, cw[4])
    cv.hline(40, 41, 17, kuro[1])

    # 7. Left-Edge Recessed Cyber LED Tail-Bar & Rear Diffuser Bumper (x=6..12, y=16..23)
    cv.vline(6, 16, 18, maple[1])
    cv.hline(7, 10, 16, red[5])              # blazing crimson LED tail-bar top
    cv.set(8, 16, white[6])                  # reverse/brake hot spot
    cv.hline(7, 10, 17, red[4])              # crimson LED tail-bar bottom
    cv.hline(7, 10, 18, kuro[1])             # recessed dark tail bezel
    # Angular protruding gunmetal rear diffuser & twin square exhaust tips (x=6..12, y=19..23)
    cv.hline(6, 12, 19, gun_hi)
    cv.rect(6, 20, 12, 21, kuro[2])
    cv.hline(7, 12, 22, kuro[1])
    cv.set(8, 21, steel[5])                  # twin square cyber exhaust tips
    cv.set(10, 21, steel[5])
    cv.hline(7, 12, 23, out_gun)

    # 8. Right-Edge Vertical Shark-Nose Front Fascia: Neon-Yellow LED Lightbar & Splitter (x=68..74, y=16..23)
    # Full-width wrap-around neon LED front lightbar (y=16..17, x=69..73, framed cleanly at x=74)
    cv.set(74, 16, out_n)
    cv.hline(69, 73, 16, head_glow)
    cv.hline(71, 73, 16, head_core)          # blazing LED lightbar core on right front face
    cv.set(68, 16, head_accent)              # wrap-around corner marker LED
    cv.hline(69, 73, 17, head_accent if variant == "a" else head_glow)
    cv.hline(71, 73, 17, head_core)
    cv.set(74, 17, out_n)

    # Dark recessed cyber intake grille & vertical cooling vanes (x=70..74, y=18..20)
    cv.rect(70, 18, 73, 20, kuro[1])
    cv.set(71, 19, steel[3])
    cv.set(73, 19, steel[4])
    cv.vline(74, 18, 20, kuro[2])

    # Protruding angular gunmetal front aero chin splitter (x=68..74, y=21..23)
    cv.hline(68, 74, 21, gun_hi)
    cv.set(74, 21, cw[5])                    # razor-sharp leading splitter edge glint
    cv.hline(68, 74, 22, kuro[2])
    cv.set(70, 22, ug_bright)                # front under-glow emitter LED
    cv.hline(68, 74, 23, out_gun)

    # 9. Two Sleek 9x9 Dark-Hubbed Cyber Tires on Horizontal Axle (cx=20 & cx=59, cy=22 -> ground y=26)
    _draw_cyber_aero_wheel(cv, 20, 22, R, flare_top=side_up, flare_lip=gun_dark, hub_glow=hub_glow)
    _draw_cyber_aero_wheel(cv, 59, 22, R, flare_top=side_up, flare_lip=gun_dark, hub_glow=hub_glow)

    return cv.im


def draw_corp_apc(variant: str = "a") -> Image.Image:
    """Draw 96x48 (6x3 tiles) heavy 6-wheel corporate security armored APC facing right.

    Variants:
      - 'a': Dark-navy/gunmetal corporate security APC with circular roof hatch, dual red/cyan
             tactical strobe bar, compact roof turret/sensor pod, glowing cyan vision slits & white/cyan stripe
      - 'b': Charcoal/amber tactical SWAT armored APC with circular roof hatch, dual red/amber
             tactical strobe bar, optical radar turret pod, glowing amber vision slits & gold/white SWAT stripe
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported corp_apc variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(96, 48)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    ibushi = R["ibushi"]
    navy = R["navy"]
    blue = R["blue"]
    teal = R["teal"]
    glass = R["glass"]
    cw = R["coolwhite"]
    white = R["white"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]

    if variant == "a":
        # Canonical Dark-Navy / Gunmetal Corporate Security APC + Cyan Slits & White/Cyan Corp Stripe
        out_n = navy[2]           # deep armored navy sel-out (#262e6c, L > 16)
        out_low = kawara[1]       # lower hull dark gunmetal sel-out (#2a2c4a)
        deck_spec = kawara[6]     # sunlit horizontal armor deck bevel (#adb3ba)
        deck_hi = navy[5]         # sunlit navy-slate top armor plate (#8690c4)
        deck_mid = navy[4]        # main flat top armor deck (#5a68a8)
        deck_low = kawara[4]      # gunmetal-navy top plate falloff (#6a7592)
        deck_seam = navy[2]       # bolted armor deck groove (#262e6c)
        rivet_hi = cw[4]          # sunlit armor rivet pip
        upper_hi = kawara[5]      # upper sloped armor shoulder highlight
        upper_mid = navy[3]       # beveled dark-navy upper armor (#3a468c)
        upper_low = navy[2]       # upper armor shadow above chine
        chine_hi = cw[4]          # crisp 0-deg horizontal hull chine ridge highlight
        hull_mid = kawara[3]      # main vertical gunmetal-navy hull plate (#51597c)
        hull_low = kawara[2]      # lower armored skirt (#3b4263)
        hull_shut = navy[1]       # deep recessed blast-door & plate seam (#181c4c)
        stripe_main = white[6]    # crisp corporate white security band
        stripe_sub = cw[3]        # shaded white across panel bevels
        stripe_neon = glass[6]    # glowing cyan corporate pinstripe highlight
        stripe_neon2 = teal[4]    # cyan corporate sub-stripe
        slit_core = glass[6]      # glowing cyan armored vision slit core
        slit_glow = teal[4]       # cyan vision slit aura
        slit_dim = teal[2]        # recessed cyan corner
        strobe_r = glass[6]       # right tactical strobe = blazing cyan
        strobe_r2 = teal[4]
        optic_glow = glass[6]     # turret sensor lens cyan glow
        optic_ring = teal[3]
        hub_pip = teal[4]
    else:
        # Charcoal-Slate / Amber Tactical SWAT Van-APC + Amber Slits & Gold/White Hazard Stripe
        out_n = ibushi[2]         # tactical charcoal sel-out (#464558)
        out_low = kuro[2]         # lower dark slate sel-out (#2f2e42)
        deck_spec = ibushi[6]     # sunlit matte-slate armor deck bevel (#bdbcb6)
        deck_hi = ibushi[5]       # sunlit charcoal top armor (#9c9ca0)
        deck_mid = ibushi[4]      # main flat top armor deck (#7c7d88)
        deck_low = ibushi[3]      # slate falloff (#5f5f70)
        deck_seam = ibushi[1]     # armor plate seam (#302e42)
        rivet_hi = ibushi[6]
        upper_hi = kuro[6]
        upper_mid = ibushi[3]     # beveled charcoal upper armor
        upper_low = ibushi[2]
        chine_hi = steel[5]
        hull_mid = kuro[4]        # dark tactical charcoal vertical hull (#575a6c)
        hull_low = kuro[3]        # lower V-hull skirt (#414257)
        hull_shut = kuro[1]
        stripe_main = yellow[5]   # high-vis SWAT tactical gold-amber band
        stripe_sub = orange[4]
        stripe_neon = white[6]    # crisp white tactical reflector pinstripe
        stripe_neon2 = yellow[4]
        slit_core = yellow[5]     # glowing amber armored vision slit core
        slit_glow = orange[5]     # warm amber vision slit aura
        slit_dim = orange[3]
        strobe_r = yellow[5]      # right tactical strobe = blazing amber
        strobe_r2 = orange[4]
        optic_glow = yellow[5]    # turret thermal optic amber glow
        optic_ring = orange[3]
        hub_pip = orange[4]

    # 1. Crisp dark-indigo ground contact shadow (y=39..43, x=6..90, ink[0] primary, ZERO #000000)
    _draw_indigo_contact_shadow(cv, 6, 90, 39, R, extra_row=True)

    # 2. Clearly Visible Flat Riveted Armor Top Deck (y=5..15, x=10..73 -> 11px = 30.6% height!)
    cv.hline(12, 71, 5, out_n)               # 100% 0-deg horizontal north armor deck edge
    cv.set(11, 6, out_n)
    cv.set(72, 6, out_n)
    cv.hline(12, 71, 6, deck_spec)           # bright sunlit north armor bevel

    # Fill flat horizontal 3/4 armor deck surface (y=7..14) with subtle top-to-south tonal roll
    for dy_row in range(7, 15):
        if dy_row <= 8:
            rc = deck_hi
        elif dy_row <= 11:
            rc = deck_mid
        elif dy_row <= 13:
            rc = deck_low
        else:
            rc = deck_seam
        cv.hline(11, 72, dy_row, rc)

    # Strictly 0-deg horizontal bright south armor deck eave ridge (y=15)
    cv.hline(10, 73, 15, deck_spec)
    cv.set(10, 14, out_n)
    cv.set(73, 14, out_n)

    # Transverse bolted armor plate seams across flat top deck + metallic rivet rows
    for sx in (26, 43, 62):
        cv.vline(sx, 6, 14, deck_seam)
        cv.vline(sx + 1, 7, 13, deck_hi)
    for rx in range(14, 71, 4):
        if rx not in (26, 43, 62):
            cv.set(rx, 7, rivet_hi)
            cv.set(rx, 13, rivet_hi)

    # Recessed rooftop armored HVAC / exhaust louver grate at rear-left of top deck (x=14..23, y=8..12)
    cv.rect(14, 8, 23, 12, deck_seam)
    cv.hline(14, 23, 8, kuro[1])
    for gx in range(15, 23, 2):
        cv.vline(gx, 9, 11, kuro[1])
        cv.vline(gx + 1, 9, 11, steel[4])
    cv.hline(14, 23, 12, deck_hi)

    # 2a. Circular Armored Troop Roof Hatch on flat top deck (x=29..40, y=7..13)
    for hy in range(7, 14):
        for hx in range(29, 41):
            dx_h = (hx - 34.5) / 5.2
            dy_h = (hy - 10.0) / 3.0
            d2 = dx_h * dx_h + dy_h * dy_h
            if d2 <= 1.05:
                if d2 >= 0.68:
                    # Raised circular steel hatch coaming ring
                    cv.set(hx, hy, steel[5] if (hy <= 9 and hx <= 37) else kuro[2])
                else:
                    # Flat armored hatch cover disc
                    cv.set(hx, hy, steel[4] if hy <= 9 else steel[3])
    # Heavy hatch hinge blocks (left) & T-bar dog latch in center
    cv.rect(28, 9, 29, 11, kuro[2])
    cv.set(28, 9, steel[4])
    cv.hline(33, 36, 10, cw[5])              # center locking bar highlight
    cv.set(34, 11, kuro[1])

    # 2b. Compact Remote Roof Turret / Electro-Optical Sensor Pod (x=45..60, y=1..11)
    # Clean 3px deck separation (x=61..63) before forward tactical strobe bar!
    # Rotating armored turret base ring sitting inside flat top deck (x=46..55, y=8..11)
    cv.hline(47, 54, 11, kuro[1])            # 1px contact shadow on top deck
    cv.hline(46, 55, 10, kuro[2])
    cv.hline(46, 55, 9, steel[3])
    cv.hline(47, 54, 8, steel[4])
    # Angular low-profile sensor/turret pod housing above deck (x=47..56, y=2..7)
    cv.hline(48, 54, 2, out_low)             # 0-deg horizontal pod roof outline
    cv.hline(48, 55, 3, deck_spec)           # sunlit pod top plate
    cv.hline(47, 56, 4, steel[4])
    cv.hline(47, 56, 5, steel[3])
    cv.hline(47, 56, 6, kuro[3])
    cv.hline(47, 55, 7, kuro[2])
    # Glowing electro-optical targeting lens on right turret face (x=55..56, y=4..5)
    cv.rect(55, 4, 56, 5, optic_ring)
    cv.set(56, 4, white[6])
    cv.set(55, 4, optic_glow)
    cv.set(56, 5, optic_glow)
    # Compact twin non-lethal deterrence / sensor barrels pointing strictly 0-deg right (x=57..60, y=4..6)
    cv.hline(57, 60, 4, steel[4])
    cv.hline(57, 59, 5, kuro[1])
    cv.hline(57, 60, 6, steel[2])
    cv.set(60, 4, cw[5])
    # Short whip comms antenna at rear of turret pod (x=46, y=1..4)
    cv.vline(46, 1, 3, steel[4])
    cv.set(46, 1, cw[5])

    # 2c. Dual Red / Cyan (or Amber) Tactical Strobe Lightbar at forward roof brow (x=64..71, y=3..7)
    cv.hline(65, 70, 3, kuro[2])             # 0-deg horizontal strobe bar bezel
    # North/left crimson-red tactical strobe module (x=64..67, y=4..5)
    cv.set(64, 4, red[2])
    cv.hline(65, 67, 4, red[5])
    cv.set(66, 4, white[6])                  # blazing red strobe core
    cv.hline(65, 67, 5, red[3])
    # Center dark divider strut (x=68)
    cv.vline(68, 4, 6, kuro[1])
    # South/right cyan (or amber) tactical strobe module (x=69..71, y=4..5)
    cv.hline(69, 71, 4, strobe_r)
    cv.set(70, 4, white[6])                  # blazing cyan/amber strobe core
    cv.hline(69, 71, 5, strobe_r2)
    cv.set(72, 4, kuro[2])
    # Strobe mounting plinth & contact shadow on flat armor deck (y=6..7)
    cv.hline(64, 71, 6, kuro[1])
    cv.hline(64, 71, 7, deck_seam)

    # 3. Steep Armored Ballistic Front Windshield (x=73..80, y=6..20) & Armored Nose Deck (x=79..89, y=15..21)
    # Armored sun-visor brow at top of windshield (x=73..75, y=6..7)
    cv.hline(73, 74, 6, out_n)
    cv.hline(73, 75, 7, deck_spec)
    # Steeply raked 3/4 ballistic front glass panes (x=74..80)
    for wx in range(74, 81):
        wy0 = 7 + (wx - 74) * 8 // 7
        wy1 = min(20, 15 + (wx - 73))
        cv.set(wx, wy0, out_n)
        if wy0 + 1 <= wy1:
            cv.vline(wx, wy0 + 1, wy1, glass[0] if wx >= 78 else glass[1])

    # Center armored ballistic windshield divider mullion + crisp cyan sky reflections
    for mx, my in [(76, 11), (77, 13), (78, 15), (79, 17)]:
        cv.set(mx, my, steel[3])
        cv.set(mx, my + 1, kuro[2])
    for rx_g, ry_g in [(74, 9), (75, 11), (76, 14), (77, 16), (78, 17)]:
        cv.set(rx_g, ry_g, glass[6])
        cv.set(rx_g, ry_g + 1, glass[3])
    # Heavy armored wiper cowl at windshield base (x=79..80, y=16..20)
    cv.vline(80, 16, 20, kuro[1])

    # Short Flat Horizontal 3/4 Armored Engine Nose Deck (x=80..89, y=15..21) — 100% 0-degree horizontal!
    cv.hline(81, 86, 15, out_n)              # strictly 0-deg horizontal north hood armor edge
    cv.set(87, 16, out_n)
    cv.hline(81, 86, 16, deck_spec)          # sunlit north hood bevel
    cv.set(88, 17, out_n)
    cv.hline(81, 87, 17, deck_hi)
    cv.set(88, 18, out_n)
    cv.hline(80, 87, 18, deck_mid)
    # Recessed dark-steel armored blast-louvers on engine hood top (x=82..86, y=18..19)
    cv.hline(82, 86, 18, kuro[1])
    cv.hline(82, 86, 19, steel[3])
    cv.set(88, 19, out_n)
    cv.set(89, 20, out_n)
    cv.hline(80, 88, 20, deck_low)
    cv.set(89, 21, out_n)
    cv.hline(79, 88, 21, chine_hi)           # 100% 0-deg horizontal south hood-fender armor ridge!

    # 4. Beveled Armored Upper Tumblehome Side Plates & Glowing Armored Vision Slits (y=16..22, x=8..79)
    # Rear sloped armored buttress on left (x=8..10)
    cv.set(9, 15, out_n)
    for uy in range(16, 22):
        xl = 9 if uy <= 17 else 8
        xr = 73 + (uy - 15)
        c_up = upper_hi if uy == 16 else (upper_mid if uy <= 19 else upper_low)
        cv.hline(xl, xr, uy, c_up)
        cv.set(xl - 1 if xl > 8 else 7, uy, out_n)

    # Re-assert thick armored A-pillar sloping cleanly from south roof eave (73,15) to belt chine (79,21)
    for step in range(7):
        ax = 73 + step
        ay = 15 + step
        cv.set(ax, ay, deck_spec)
        if step < 6:
            cv.set(ax - 1, ay, upper_mid)

    # Armored Cab Side Ballistic Viewport (x=65..75, y=17..20) with protective steel slat frame
    for wy in range(17, 21):
        xr_w = 72 + (wy - 17)
        cv.hline(65, xr_w, wy, kuro[1] if wy == 17 else glass[1])
    cv.vline(65, 17, 20, kuro[1])
    cv.vline(69, 17, 20, steel[3])           # vertical ballistic blast mullion
    # Glowing HUD / cyan tint reflection across armored cab window
    cv.set(67, 18, glass[6])
    cv.set(68, 19, glass[4])
    cv.set(71, 18, slit_core)
    cv.set(72, 19, slit_glow)
    # Heavy armored side mirror & spotlight pod at front cab pillar (x=74..75, y=18..21)
    cv.rect(74, 18, 75, 21, kuro[2])
    cv.vline(74, 18, 20, steel[4])
    cv.set(75, 19, slit_core)                # side alley tactical LED spot

    # Narrow Glowing Armored Vision Slits / Firing Ports along Troop Hull (y=18..19)
    # 3 hull slits (x=15..21, x=29..35, x=41..47) + 1 door slit (x=53..58)
    for sx0, sx1 in [(15, 21), (29, 35), (41, 47), (53, 58)]:
        # Heavy recessed gunmetal-black armored visor bezel (y=17..20)
        cv.hline(sx0 - 1, sx1 + 1, 17, steel[4])
        cv.hline(sx0 - 1, sx1 + 1, 20, kuro[1])
        cv.vline(sx0 - 1, 18, 19, kuro[1])
        cv.vline(sx1 + 1, 18, 19, kuro[1])
        # Narrow glowing cyan (or amber) ballistic vision slit!
        cv.hline(sx0, sx1, 18, slit_core)
        cv.set(sx0, 18, slit_glow)
        cv.set(sx1, 18, slit_glow)
        cv.hline(sx0, sx1, 19, slit_glow)
        cv.set(sx0, 19, slit_dim)
        cv.set(sx1, 19, slit_dim)
        cv.set((sx0 + sx1) // 2, 18, white[6])  # bright interior telemetry glint

    # Strictly 0-degree horizontal main hull armor chine ridge (y=22, x=8..88)
    cv.hline(8, 88, 22, chine_hi)

    # 5. Main Vertical Armored Hull Side, White/Cyan Corp Stripe & Troop Blast Door (y=23..35)
    for hy in range(23, 36):
        if hy <= 27:
            hc = hull_mid
        elif hy <= 31:
            hc = hull_low
        elif hy <= 34:
            hc = out_low
        else:
            hc = kuro[1]                     # 100% 0-deg horizontal bottom armored chassis sill (y=35)
        cv.hline(8, 88, hy, hc)

    # Signature 0-degree horizontal Corporate Security Livery Band (y=24..26, x=11..85)
    cv.hline(11, 85, 24, stripe_main)
    cv.hline(11, 85, 25, stripe_sub)
    cv.hline(11, 85, 26, stripe_neon)        # razor-sharp glowing cyan (or white reflector) pinstripe!
    # Angled tactical chevron breaks near front fender (x=78..84) for dynamic corporate aesthetic
    for cx_ch in (79, 82, 85):
        cv.set(cx_ch, 24, hull_shut)
        cv.set(cx_ch - 1, 25, hull_shut)
        cv.set(cx_ch - 2, 26, stripe_neon2)
    # Crisp pixel corporate security emblem badge on forward hull (x=66..70, y=24..26)
    cv.rect(66, 23, 70, 27, hull_shut)
    cv.rect(67, 24, 69, 26, stripe_main)
    cv.set(68, 25, strobe_r2)

    # Vertical bolted armor plate seams & external riot-gear stowage boxes
    for px_s in (26, 38, 63, 76):
        cv.vline(px_s, 16, 21, hull_shut)
        cv.vline(px_s, 23, 33, hull_shut)
        cv.vline(px_s + 1, 23, 31, upper_hi if px_s == 63 else steel[4])

    # Recessed Heavy Armored Side Troop Blast Door between axle 2 and axle 3 (x=50..61, y=17..35)
    cv.vline(50, 17, 34, hull_shut)
    cv.vline(61, 17, 34, hull_shut)
    cv.hline(50, 61, 16, steel[4])
    cv.hline(51, 60, 33, kuro[1])
    # Heavy combat blast-door locking dog handle + glowing keypad indicator (x=58..59, y=24..26)
    cv.rect(58, 24, 59, 26, kuro[1])
    cv.set(58, 25, yellow[5])                # heavy yellow locking lever
    cv.set(59, 24, slit_core)                # glowing access-pad LED
    # Heavy serrated steel hydraulic boarding step under troop door (x=50..61, y=34..36)
    cv.rect(50, 34, 61, 36, kuro[2])
    cv.hline(50, 61, 34, steel[5])
    for sx_st in range(51, 61, 2):
        cv.set(sx_st, 35, steel[3])

    # External armored equipment locker between rear tandem arches (x=29..32, y=28..33)
    cv.rect(29, 28, 32, 33, kuro[2])
    cv.hline(29, 32, 28, steel[4])
    cv.hline(30, 31, 30, cw[4])

    # 6. Left-Edge Heavy Rear Hydraulic Ramp Buttress, Armored Taillights & Step Bumper (x=6..11, y=16..35)
    cv.vline(7, 16, 34, out_low)
    cv.vline(8, 16, 30, steel[4])            # heavy rear ramp frame post
    # Recessed armored LED brake / convoy lamps (x=7..10, y=23..26)
    cv.rect(7, 23, 10, 26, kuro[1])
    cv.hline(8, 9, 23, orange[5])            # upper amber turn LED
    cv.hline(8, 9, 24, red[5])               # blazing crimson brake LED
    cv.hline(8, 9, 25, red[4])
    cv.hline(8, 9, 26, slit_core)            # cyber convoy marker pip
    # Protruding rear armored step bumper & tow pintle (x=6..11, y=31..35)
    cv.hline(6, 11, 31, steel[4])
    cv.rect(6, 32, 11, 34, kuro[2])
    cv.hline(6, 11, 35, kuro[1])
    cv.set(6, 33, steel[5])

    # 7. Right-Edge Vertical Armored Nose, Twin LED Headlights & Heavy Tubular Bullbar (x=85..91, y=21..36)
    # Recessed dark armored radiator louver grille (x=86..89, y=22..30)
    cv.rect(86, 22, 89, 30, kuro[1])
    for gy in (23, 25, 27, 29):
        cv.hline(87, 88, gy, steel[3])

    # Twin High-Intensity Rectangular LED Projector Headlights (x=85..88, y=23..27)
    # Upper LED headlight pod (y=23..24)
    cv.rect(85, 23, 87, 24, glass[6])
    cv.set(86, 23, white[6])
    cv.set(87, 23, white[6])
    # Lower twin LED headlight pod (y=26..27)
    cv.rect(85, 26, 87, 27, glass[6])
    cv.set(86, 26, white[6])
    cv.set(87, 26, white[6])
    # Tactical amber fog/corner marker lamp (y=29)
    cv.hline(85, 87, 29, orange[5])

    # Heavy Tubular Steel Ramming Bullbar & Armored Lower Skid Bumper (x=86..91, y=21..36)
    # Vertical bullbar push-uprights & horizontal protective cross-bars
    cv.set(89, 21, out_low)                  # dark sel-out cap on upper bullbar mount
    cv.vline(89, 22, 35, steel[4])           # sunlit inner bullbar upright
    cv.set(90, 22, out_low)
    cv.vline(90, 23, 35, kuro[3])            # main outer ramming bar
    cv.set(90, 23, cw[5])                    # bright metallic upper corner glint
    cv.vline(91, 24, 34, kuro[2])            # front-most bullbar nose face
    cv.hline(88, 91, 25, steel[4])           # mid bullbar crossbar between twin LED pods
    cv.set(91, 25, kuro[2])
    cv.hline(88, 91, 28, steel[3])           # lower bullbar crossbar
    cv.set(91, 28, kuro[2])
    # Heavy beveled steel bash-plate & lower ramming bumper (x=84..91, y=31..36)
    cv.hline(84, 90, 31, steel[5])           # 0-deg horizontal bumper top shelf
    cv.rect(84, 32, 91, 34, kuro[2])
    cv.hline(85, 90, 33, steel[3])           # bolted bash-plate rib
    cv.hline(84, 90, 35, kuro[1])
    cv.hline(85, 89, 36, out_low)
    # High-vis red/orange heavy recovery tow shackle on front bumper nose (x=90..91, y=33..34)
    cv.set(90, 33, red[5])
    cv.set(91, 34, orange[5])

    # 8. Three Heavy 13x13 Armored 6x6 Tires on Horizontal Axle (cx=20, 41, 73; cy=34 -> ground y=40)
    for wheel_cx in (20, 41, 73):
        _draw_apc_armored_wheel(
            cv,
            wheel_cx,
            34,
            R,
            arch_hi=chine_hi,
            arch_mid=hull_mid,
            arch_dark=kuro[1],
            hub_accent=hub_pip,
        )

    return cv.im


def build_cyberpunk_asphalt_preview_1x() -> Image.Image:
    """Compose all 5 variants (cyber_taxi a/b/c + corp_apc a/b) on dark wet cyberpunk neon asphalt (1x)."""
    R = _get_ramps()
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    tarmac = R["tarmac"]
    steel = R["steel"]
    kawara = R["kawara"]
    navy = R["navy"]
    teal = R["teal"]
    glass = R["glass"]
    pink = R["pink"]
    maple = R["maple"]
    yellow = R["yellow"]
    orange = R["orange"]

    # 16px tile-aligned 1x street canvas: 288x128 (18x8 tiles -> 1152x512 at 4x)
    w, h = 288, 128
    cv = Canvas(w, h)

    # Top cyberpunk industrial metal sidewalk, drainage grate & neon curb strip (y=0..13)
    cv.rect(0, 0, w - 1, 8, kuro[2])
    for x in range(0, w, 16):
        cv.vline(x, 0, 8, kuro[1])
        cv.vline(x + 1, 0, 8, kuro[3])
    # Embedded neon-lit sidewalk tech conduits & hazard plates
    for x in range(8, w - 16, 48):
        cv.hline(x, x + 14, 3, teal[3] if (x // 48) % 2 == 0 else pink[3])
        cv.hline(x + 2, x + 12, 4, glass[5] if (x // 48) % 2 == 0 else pink[4])
    cv.hline(0, w - 1, 9, steel[4])          # metallic steel curb lip
    cv.hline(0, w - 1, 10, kuro[1])          # vertical curb drop
    # Wet rain gutter with reflected cyan/magenta neon sheen (y=11..12)
    cv.hline(0, w - 1, 11, ink[0])
    for x in range(0, w):
        if (x // 24) % 3 == 0:
            cv.set(x, 12, teal[1] if x % 2 == 0 else glass[2])
        elif (x // 24) % 3 == 1:
            cv.set(x, 12, maple[1] if x % 2 == 0 else pink[1])
        else:
            cv.set(x, 12, navy[1])

    # Dark wet night cyberpunk asphalt roadway (y=13..120) — contrast-tuned so ink[0] shadows pop
    for y in range(13, 121):
        base = asphalt[1] if (y % 5 != 0) else asphalt[2]
        cv.hline(0, w - 1, y, base)
        # Subtle dark wet-aggregate texture
        for x in range((y * 9) % 13, w, 15):
            cv.set(x, y, asphalt[0] if (x + y) % 2 == 0 else tarmac[2])

    # Wet neon puddle reflections shimmering horizontally across dark asphalt
    puddles = [
        (18, 52, 22, teal[0], teal[1], glass[2]),
        (96, 146, 54, maple[0], pink[1], pink[2]),
        (186, 256, 51, navy[0], navy[1], glass[1]),
        (30, 118, 112, teal[0], teal[1], teal[2]),
        (164, 252, 114, maple[0], pink[0], pink[1]),
    ]
    for px0, px1, py, c_outer, c_mid, c_core in puddles:
        cv.hline(px0 + 4, px1 - 4, py - 1, c_outer)
        cv.hline(px0, px1, py, c_mid)
        cv.hline(px0 + 8, px1 - 8, py, c_core)
        cv.hline(px0 + 3, px1 - 3, py + 1, c_outer)

    # Cyberpunk glowing cyan outer guide lines (y=15 & y=118)
    cv.hline(0, w - 1, 15, kawara[2])
    for x in range(4, w - 4, 8):
        cv.hline(x, x + 3, 15, teal[2])
        cv.hline(x, x + 3, 118, teal[2])

    # Center dashed cyber amber/cyan smart-road lane divider (y=58..59)
    for x in range(10, w - 14, 32):
        cv.hline(x, x + 16, 58, yellow[3])
        cv.hline(x, x + 16, 59, orange[2])
        cv.set(x + 8, 58, yellow[5])

    # Bottom industrial steel curb (y=121..127)
    cv.hline(0, w - 1, 121, steel[3])
    cv.rect(0, 122, w - 1, 127, kuro[1])
    for x in range(0, w, 16):
        cv.vline(x, 122, 127, ink[0])
        cv.hline(x + 3, x + 11, 124, kawara[2])

    road = cv.im
    # Top lane (y=20): Cyber Taxi variants a, b, c (each 80x32)
    for idx, var in enumerate(("a", "b", "c")):
        sp = draw_cyber_taxi(variant=var)
        road.alpha_composite(sp, (10 + idx * 92, 20))

    # Bottom lane (y=66): Corporate APC variants a, b (each 96x48)
    for idx, var in enumerate(("a", "b")):
        sp = draw_corp_apc(variant=var)
        road.alpha_composite(sp, (28 + idx * 136, 66))

    return road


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

    # 1. Save & verify canonical primary sprites + 4x previews
    taxi_a = draw_cyber_taxi("a")
    apc_a = draw_corp_apc("a")

    taxi_1x_path = pieces_dir / "cp-veh-cyber-taxi-a.png"
    apc_1x_path = pieces_dir / "cp-veh-corp-apc-a.png"
    taxi_4x_path = out_dir / "cp-veh-cyber-taxi-a_4x.png"
    apc_4x_path = out_dir / "cp-veh-corp-apc-a_4x.png"
    preview_4x_path = out_dir / "preview_cp_b1_4x.png"

    assert taxi_a.size == (80, 32), f"Expected (80, 32), got {taxi_a.size}"
    assert apc_a.size == (96, 48), f"Expected (96, 48), got {apc_a.size}"

    taxi_a.save(taxi_1x_path)
    apc_a.save(apc_1x_path)
    taxi_a.resize((80 * 4, 32 * 4), Image.Resampling.NEAREST).save(taxi_4x_path)
    apc_a.resize((96 * 4, 48 * 4), Image.Resampling.NEAREST).save(apc_4x_path)

    preview_1x = build_cyberpunk_asphalt_preview_1x()
    preview_1x.resize((preview_1x.width * 4, preview_1x.height * 4), Image.Resampling.NEAREST).save(
        preview_4x_path
    )

    print("=== Primary Canonical Pieces ===")
    for label, path, uclass in [
        ("pieces/cp-veh-cyber-taxi-a.png", taxi_1x_path, "truck-side"),
        ("pieces/cp-veh-corp-apc-a.png", apc_1x_path, None),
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

    # 2. Verify ALL 5 variants (cyber_taxi a/b/c + corp_apc a/b) via verify_sprite
    print("\n=== All 5 Variants Verification ===")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for v in ("a", "b", "c"):
            tp = tmp_dir / f"cp-veh-cyber-taxi-{v}.png"
            draw_cyber_taxi(v).save(tp)
            trep = verify_sprite(
                tp,
                allowed_rgb,
                forbid_pure_black=True,
                urban_class="truck-side",
                check_craft=True,
            )
            print(_format_report(f"cyber_taxi(variant={v!r})", trep))
            if not trep.ok or trep.palette_violations or trep.alpha_violations or trep.pure_black_pixels:
                raise SystemExit(f"Verification failed for cyber_taxi({v}): {trep.errors}")

        for v in ("a", "b"):
            ap = tmp_dir / f"cp-veh-corp-apc-{v}.png"
            draw_corp_apc(v).save(ap)
            arep = verify_sprite(
                ap,
                allowed_rgb,
                forbid_pure_black=True,
                check_craft=True,
            )
            print(_format_report(f"corp_apc(variant={v!r})", arep))
            if not arep.ok or arep.palette_violations or arep.alpha_violations or arep.pure_black_pixels:
                raise SystemExit(f"Verification failed for corp_apc({v}): {arep.errors}")

    # 3. Verify 4x preview images also pass pv=0, av=0, pure_black=0
    print("\n=== 4x Previews Verification ===")
    for label, p4 in [
        ("cp-veh-cyber-taxi-a_4x.png", taxi_4x_path),
        ("cp-veh-corp-apc-a_4x.png", apc_4x_path),
        ("preview_cp_b1_4x.png", preview_4x_path),
    ]:
        rep4 = verify_sprite(p4, allowed_rgb, forbid_pure_black=True)
        print(_format_report(label, rep4))
        if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep4.errors}")


if __name__ == "__main__":
    main()
