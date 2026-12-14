#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Hunter-Gate Vehicle Generator (Batch B1).

Generates 2 canonical Type C Orthographic 3/4 Modern-Fantasy Hunter Gate Guild vehicle
chassis (facing RIGHT, 100% 0-degree horizontal roof/hood/cargo-deck/beltline/sill edges,
clearly visible flat top roof planes >= 20% height, zero diagonal/isometric skew,
steep windshield, vertical right-facing front face, crisp rounded tires on horizontal axle,
dark ground contact shadow using ink[0], ZERO #000000):

  1. pieces/hg-veh-guild-supercar-a.png (80x32, 5x2 tiles)
     Sleek low-slung modern S-Rank Hunter Guild luxury supercar facing right.
     Callable: draw_hg_supercar(variant="a")
       - "a": sleek obsidian/cyan-mana S-Rank Guild supercar
       - "b": crimson/gold Guild Master coupe

  2. pieces/hg-veh-raid-truck-a.png (96x48, 6x3 tiles)
     Heavy Hunter Association dungeon-raid equipment truck facing right.
     Callable: draw_hg_raid_truck(variant="a")
       - "a": Hunter Association navy/white armored raid equipment box truck with
              glowing mana-crystal cargo window, tactical roof rack & mana-sensor pod,
              blue/amber roof lightbar & heavy front bullbar
       - "b": white/teal Mana-Ambulance medical response van with glowing cryo-mana
              viewport, Mana-Cross emblem, roof stabilizer pod & medical lightbar

Also saves 4x nearest-neighbor previews:
  - hg-veh-guild-supercar-a_4x.png
  - hg-veh-raid-truck-a_4x.png
  - preview_hg_b1_4x.png (all 4 variants arranged on modern Seoul asphalt)

Verifies every PNG & variant against hunter-gate.json via objectgen_v2.palette.verify_sprite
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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
# 1. S-RANK HUNTER GUILD SUPERCAR (80x32, 5x2 tiles)
# =============================================================================


def _draw_supercar_shadow(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Crisp dark ground contact shadow (y=25..29, x=7..73) using ink[0] (#0e1724)."""
    ink = R["ink"]
    asphalt = R["asphalt"]
    kuro = R["kuro"]

    cv.hline(11, 69, 25, asphalt[0])
    cv.hline(8, 72, 26, ink[0])
    cv.hline(7, 73, 27, ink[0])
    cv.set(7, 27, ink[1])
    cv.set(73, 27, ink[1])
    cv.hline(9, 71, 28, ink[0])
    cv.set(9, 28, kuro[1])
    cv.set(71, 28, kuro[1])
    cv.hline(14, 66, 29, ink[1])
    cv.set(14, 29, asphalt[0])
    cv.set(66, 29, asphalt[0])


def _draw_supercar_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    variant: str,
    flare_top: RGBA,
    flare_lip: RGBA,
) -> None:
    """Crisp 9x9 low-profile sport radial tire + forged 5-spoke alloy rim & brake caliper."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    white = R["white"]
    glass = R["glass"]
    blue = R["blue"]
    orange = R["orange"]
    cha = R["cha"]
    red = R["red"]

    # Sculpted 0-degree horizontal fender arch flare above recessed wheelwell
    cv.hline(cx - 3, cx + 3, cy - 6, flare_top)
    cv.hline(cx - 4, cx + 4, cy - 5, flare_lip)

    # Recessed dark wheelhouse arch void
    for dy in range(-4, 1):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 26:
                cv.set(cx + dx, cy + dy, ink[0])

    # 9x9 circular low-profile sport tire (touches cy + 4 = 26)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 20:
                if dy == 4 or dx == 4:
                    c = ink[0]
                elif dy <= -2 and dx <= 1:
                    c = asphalt[2]  # NW lit tire shoulder sheen
                else:
                    c = kuro[1]
                cv.set(cx + dx, cy + dy, c)

    # Forged 5-spoke supercar alloy wheel (5x5 diamond/circle)
    if variant == "a":
        # Brushed platinum-titanium Y-spoke rim + glowing cyan mana ceramic caliper
        spoke_hi = white[6]
        spoke_mid = steel[5]
        rim_well = kuro[2]
        caliper = glass[5]
        hub_cap = blue[4]
    else:
        # Royal champagne-gold forged Y-spoke rim + crimson ceramic brake caliper
        spoke_hi = orange[5]
        spoke_mid = cha[6]
        rim_well = cha[2]
        caliper = red[4]
        hub_cap = orange[4]

    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 3:
                cv.set(cx + dx, cy + dy, rim_well)

    # 5 crisp forged spokes + rim lip highlights
    for sx, sy in [(0, -2), (-2, 0), (-1, -1), (1, -1), (0, 2)]:
        cv.set(cx + sx, cy + sy, spoke_hi)
    for sx, sy in [(2, 0), (1, 1), (-1, 2), (2, -1), (-2, 1)]:
        cv.set(cx + sx, cy + sy, spoke_mid)
    # Visible ceramic brake caliper tucked inside rim left quadrant
    cv.set(cx - 1, cy + 1, caliper)
    cv.set(cx, cy, hub_cap)


def draw_hg_supercar(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Type C Ortho 3/4 S-Rank Hunter Guild luxury supercar facing right.

    Variants:
      - 'a': Sleek obsidian / metallic charcoal-navy S-Rank Guild supercar with glowing
             cyan/blue mana-trim accent strip, glass engine-bay louver & subtle rear spoiler.
      - 'b': Metallic crimson / royal-gold Guild Master exotic coupe with gleaming gold
             mana-trim accent strip, warm mana reactor louver & subtle rear spoiler.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported hg_supercar variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    ibushi = R["ibushi"]
    navy = R["navy"]
    blue = R["blue"]
    glass = R["glass"]
    white = R["white"]
    cw = R["coolwhite"]
    red = R["red"]
    maple = R["maple"]
    orange = R["orange"]
    cha = R["cha"]

    if variant == "a":
        # Sleek Obsidian / Metallic Charcoal-Navy + Glowing Cyan/Sapphire Mana Trim
        out_n = navy[1]          # deep sapphire-tinted sel-out contour (#181c4c)
        out_low = kuro[1]        # lower carbon sill contour (#1a212b)
        top_spec = ibushi[6]     # sunlit metallic charcoal-platinum eave highlight (#b4bdc7)
        top_bright = kuro[5]     # sunlit NW obsidian-metallic crown (#6f7883)
        top_mid = kuro[3]        # main horizontal carbon-obsidian roof/hood (#3d4550)
        top_shade = kuro[2]      # south/east top falloff (#2a313c)
        top_seam = navy[2]       # sapphire-infused panel crease (#262e6c)
        side_up = kuro[4]        # sculpted upper door/fender shoulder (#545c67)
        side_mid = kuro[2]       # deep obsidian door flank (#2a313c)
        side_low = navy[1]       # midnight-navy lower aero flank (#181c4c)
        shut_col = kuro[1]       # door/fender shutline (#1a212b)
        mana_core = glass[6]     # brilliant cyan-mana glow (#c4e0e4)
        mana_mid = glass[5]      # cyan-ice mana mid (#86b8c8)
        mana_halo = blue[4]      # sapphire mana halo (#4470b0)
        mana_deep = blue[2]      # deep mana recess (#2c4c90)
        spoiler_top = kuro[4]
        spoiler_edge = glass[6]
        drl_col = glass[6]
        flare_top = steel[4]
        flare_lip = navy[2]
    else:
        # Metallic Crimson / Ruby Lacquer Guild Master Coupe + Gleaming Royal Gold Trim
        out_n = maple[1]         # deep ruby-burgundy sel-out contour (#4c1428)
        out_low = maple[0]       # deep crimson lower contour (#2c1024)
        top_spec = red[5]        # sunlit ruby lacquer specular eave (#e49b99)
        top_bright = red[3]      # bright crimson crown (#b3445c)
        top_mid = maple[4]       # rich crimson horizontal roof/hood (#b44c3c)
        top_shade = maple[3]     # deep ruby top falloff (#942c30)
        top_seam = maple[2]      # dark crimson panel crease (#701c2c)
        side_up = red[3]         # sculpted upper crimson shoulder (#b3445c)
        side_mid = maple[3]      # rich crimson door body (#942c30)
        side_low = maple[2]      # lower burgundy flank (#701c2c)
        shut_col = maple[1]      # crisp ruby shutline (#4c1428)
        mana_core = orange[5]    # gleaming champagne-gold mana trim (#f6cc7c)
        mana_mid = orange[4]     # royal gold accent (#e8a448)
        mana_halo = cha[5]       # burnished bronze-gold halo (#b47a4c)
        mana_deep = cha[3]       # deep bronze recess (#77423a)
        spoiler_top = maple[3]
        spoiler_edge = orange[5]
        drl_col = orange[5]
        flare_top = red[4]
        flare_lip = orange[4]

    # 1. Crisp dark ground contact shadow (ink[0] primary, NO #000000)
    _draw_supercar_shadow(cv, R)

    # 2. Clearly Visible Flat Horizontal 3/4 Cabin Roof Plane (y=5..11, x=26..47 -> 7px tall!)
    # Strictly 0-degree horizontal north roof contour (y=5)
    cv.hline(27, 45, 5, out_n)
    cv.set(26, 6, out_n)
    cv.set(46, 6, out_n)

    # Sunlit flat 3/4 roof deck (y=6..10) with sculpted aerodynamic center spine
    cv.hline(27, 45, 6, top_spec)
    cv.hline(26, 46, 7, top_bright)
    cv.hline(29, 43, 7, top_seam)            # longitudinal center aero channel
    cv.hline(32, 39, 7, mana_mid)            # subtle glowing mana roof-spine inlay!
    cv.hline(26, 46, 8, top_mid)
    cv.hline(28, 44, 8, top_bright)
    cv.hline(26, 46, 9, top_mid)
    cv.hline(26, 46, 10, top_shade)
    cv.hline(28, 45, 10, top_seam)           # horizontal drip/canopy seam
    # Strictly 0-degree horizontal bright south roof eave (y=11)
    cv.hline(26, 47, 11, top_spec)
    cv.hline(30, 44, 11, mana_core if variant == "b" else top_spec)

    # 3. Mid-Engine Deck, Glass Engine-Bay Louver & Subtle Rear Aero Spoiler (x=7..25, y=6..14)
    # 3a. Horizontal mid-engine fastback deck & flying buttresses (x=11..25, y=6..14)
    cv.hline(21, 25, 6, out_n)
    cv.hline(12, 20, 7, out_n)               # strictly 0-deg horizontal north rear-deck edge
    cv.hline(12, 25, 8, top_bright)          # sunlit north flying buttress rail
    cv.hline(12, 25, 9, top_mid)
    cv.hline(12, 25, 10, top_shade)
    cv.hline(12, 25, 11, top_mid)
    cv.hline(11, 25, 12, top_bright)         # sunlit south flying buttress shoulder
    cv.hline(11, 24, 13, top_shade)
    cv.hline(10, 23, 14, top_spec)           # strictly 0-deg horizontal rear deck belt crest

    # 3b. Smoked Glass Engine-Bay Louver Window (x=14..24, y=8..11) with Glowing Mana Core
    cv.rect(14, 8, 24, 11, kuro[1])          # carbon engine-bay bezel
    cv.rect(15, 8, 23, 10, glass[0])         # smoked engine-bay glass
    # Glowing V-mana powerplant bars visible underneath the louvers
    cv.hline(16, 22, 9, mana_core)
    cv.hline(17, 21, 10, mana_halo)
    # 3 crisp carbon louver slats crossing the glass engine cover
    for lx in (16, 19, 22):
        cv.vline(lx, 8, 10, kuro[2])
        cv.set(lx, 8, steel[4])              # louver slat top edge glint

    # 3c. Subtle Low-Slung Horizontal Rear Aero Spoiler (x=7..12, y=8..14) — zero internal holes!
    cv.hline(8, 12, 8, out_n)                # 0-deg horizontal north spoiler edge
    cv.set(7, 9, out_n)
    cv.hline(8, 12, 9, spoiler_top)          # flat 3/4 carbon/body aero wing plane
    cv.set(7, 10, out_n)
    cv.hline(8, 12, 10, top_spec)            # sunlit south trailing edge of wing
    cv.hline(8, 11, 10, spoiler_edge)        # mana/gold accent along trailing wing lip
    # Recessed dark aero channel under active rear wing + solid endplates (x=8..11, y=11..14)
    cv.rect(8, 11, 11, 13, ink[0])           # dark under-wing aero tunnel (opaque, no holes!)
    cv.vline(8, 11, 13, kuro[2])             # left carbon wing endplate
    cv.vline(11, 11, 13, kuro[2])            # inner wing pylon
    cv.hline(8, 10, 14, out_n)

    # 4. Wrap-Around Dark Glass Canopy: Steep Fastback Windshield (x=47..54) + Side Glass (x=25..51)
    # 4a. Steep exotic fastback front windshield raking smoothly into low hood (x=47..54, y=6..14)
    ws_cols = {
        47: (6, 11),
        48: (6, 12),
        49: (7, 12),
        50: (7, 13),
        51: (8, 13),
        52: (9, 14),
        53: (9, 14),
        54: (10, 14),
    }
    for wx, (wy0, wy1) in ws_cols.items():
        cv.set(wx, wy0, out_n)
        if wy0 + 1 <= wy1:
            cv.vline(wx, wy0 + 1, wy1, glass[1] if wx <= 51 else glass[2])

    # Crisp diagonal sky reflection across steep front windshield + sleek aero wiper
    for wx, wy in [(48, 8), (49, 9), (50, 10), (51, 11), (52, 12)]:
        cv.set(wx, wy, glass[6])
        if wy + 1 <= 13:
            cv.set(wx, wy + 1, glass[4])
    cv.vline(54, 11, 14, kuro[1])            # recessed aero wiper cowl at hood base

    # 4b. Wrap-around teardrop dark glass side cockpit window (x=25..51, y=12..14)
    side_win_spans = {
        12: (26, 48),
        13: (25, 50),
        14: (27, 51),
    }
    for wy, (wx0, wx1) in side_win_spans.items():
        g_col = glass[0] if wy == 12 else (glass[1] if wy == 13 else glass[2])
        cv.hline(wx0, wx1, wy, g_col)

    # Sleek raked wrap-around A-pillar (`(47,11) -> (49,12) -> (51,13) -> (53,14)`) + B-pillar
    for ax, ay in [(47, 11), (48, 12), (49, 12), (50, 13), (51, 13), (52, 14), (53, 14)]:
        cv.set(ax, ay, top_spec if ax in (47, 49, 51, 53) else kuro[2])
    cv.vline(34, 12, 14, kuro[1])            # stealth B-pillar divider
    # Alcantara/leather bucket seat headrest glint inside cabin
    cv.set(32, 13, steel[4] if variant == "a" else red[4])
    cv.set(32, 14, kuro[2])
    # 45-degree sky reflection across side door window
    for d in range(3):
        cv.set(39 + d, 14 - d, glass[6] if d == 1 else glass[5])
        cv.set(40 + d, 14 - d, glass[3])

    # Sleek sculpted C-pillar buttress transition on left of side glass (x=24..26, y=12..14)
    cv.set(25, 12, top_spec)
    cv.set(24, 13, top_spec)
    cv.set(25, 14, top_bright)
    cv.set(26, 14, top_mid)

    # Aerodynamic wing mirror mounted on front door shoulder (x=47..48, y=14..15)
    cv.set(47, 14, top_spec)
    cv.set(48, 14, mana_core)
    cv.set(47, 15, kuro[1])

    # 5. Low-Slung Flat Horizontal 3/4 Front Hood (x=54..71, y=10..15) — 0-degree horizontal!
    cv.hline(55, 67, 10, out_n)              # strictly 0-deg horizontal north hood outline
    cv.set(68, 11, out_n)
    cv.hline(55, 67, 11, top_spec)
    cv.hline(69, 70, 12, out_n)
    cv.hline(55, 68, 12, top_bright)
    cv.set(71, 13, out_n)
    cv.hline(55, 70, 13, top_mid)
    cv.set(71, 14, out_n)
    cv.hline(54, 70, 14, top_shade)

    # Sculpted carbon aero hood extractor vent (x=57..62, y=12..13) + Guild nose emblem
    cv.hline(57, 62, 12, kuro[1])
    cv.hline(58, 61, 13, mana_deep)
    cv.set(59, 13, mana_mid)
    cv.set(68, 13, mana_core)                # S-Rank Guild hood crest badge!
    cv.set(69, 13, white[6])

    # Strictly 0-degree horizontal continuous beltline & front fender crest (y=15, x=10..71)
    cv.hline(10, 24, 15, top_spec)
    cv.hline(25, 51, 15, steel[5] if variant == "a" else mana_mid)
    cv.hline(52, 71, 15, top_spec)

    # 6. Sculpted Supercar Flank, Mid-Engine Intake, Glowing Mana-Trim Strip & Splitter (y=16..22)
    cv.hline(9, 71, 16, side_up)
    cv.hline(9, 71, 17, side_mid)
    cv.hline(9, 71, 18, side_mid)
    cv.hline(9, 71, 19, side_low)
    cv.hline(9, 71, 20, side_low)
    cv.hline(9, 72, 21, kuro[2])             # carbon-fiber ground-effect aero skirt
    cv.hline(8, 73, 22, out_low)             # strictly 0-deg horizontal bottom aero sill

    # Glowing 0-degree horizontal Cyan/Gold Mana-Trim Accent Strip (y=18) + Aero Skirt Edge (y=21)
    cv.hline(12, 67, 18, mana_core)
    cv.hline(13, 26, 17, mana_halo)
    cv.hline(35, 52, 17, mana_halo)
    cv.hline(36, 51, 19, mana_deep)
    # Glowing lower ground-effect side-skirt blade between axles (x=27..52, y=21)
    cv.hline(27, 52, 21, mana_mid)
    cv.hline(31, 48, 21, mana_core)

    # Deep sculpted mid-engine side air-intake scoop behind scissor door (x=28..33, y=16..20)
    cv.vline(28, 16, 20, mana_mid)           # illuminated intake leading lip
    cv.rect(29, 16, 32, 20, ink[0])          # deep aerodynamic intake duct void
    cv.vline(32, 17, 19, kuro[1])
    cv.set(30, 18, mana_halo)                # internal mana intercooler core glow
    cv.vline(33, 16, 20, shut_col)

    # Dihedral scissor-door front shutline (x=51) & flush pop-out door handle (x=36..38, y=16)
    cv.vline(51, 16, 20, shut_col)
    cv.hline(36, 38, 16, white[6] if variant == "a" else mana_core)

    # 7. Sharp LED Headlights & Aggressive Right-Facing Front Splitter Face (x=68..73, y=15..22)
    cv.set(72, 15, out_n)
    # Angular blade LED DRL + laser projector beam (x=68..72, y=16..17)
    cv.hline(68, 71, 16, white[6])
    cv.set(72, 16, drl_col)
    cv.hline(69, 72, 17, drl_col)
    cv.set(70, 17, white[6])
    # Dark carbon front air-curtain intake grille (x=69..72, y=18..20)
    cv.rect(69, 18, 72, 20, kuro[1])
    cv.hline(70, 72, 19, ink[0])
    cv.set(71, 19, mana_mid)                 # front intake mana radiator glint
    # Protruding horizontal carbon front aero splitter lip (x=67..73, y=21..22)
    cv.hline(67, 73, 21, steel[4] if variant == "a" else mana_mid)
    cv.set(73, 21, mana_core)
    cv.hline(67, 73, 22, kuro[1])

    # 8. Rear LED Tailbar, Twin Mana-Thruster Exhausts & Rear Carbon Diffuser (x=7..12, y=15..22)
    cv.vline(8, 15, 18, out_n)
    cv.hline(8, 11, 15, red[5])              # razor-thin crimson LED taillight blade
    cv.hline(8, 11, 16, red[3])
    cv.set(9, 16, red[5])
    cv.rect(8, 17, 11, 18, kuro[1])          # rear honeycomb extractor mesh
    # Protruding rear carbon diffuser + twin glowing mana exhaust ports (x=7..12, y=19..22)
    cv.rect(7, 19, 12, 21, kuro[2])
    cv.set(8, 20, mana_core)                 # glowing exhaust/thruster tip
    cv.set(9, 20, steel[5])
    cv.hline(7, 12, 22, kuro[1])
    cv.vline(11, 20, 22, steel[3])           # vertical rear diffuser fin

    # 9. Two Crisp 9x9 Alloy-Rim Sport Tires on Horizontal Axle (cx=21 & cx=58, cy=22 -> ground y=26)
    _draw_supercar_wheel(
        cv, 21, 22, R, variant=variant, flare_top=flare_top, flare_lip=flare_lip
    )
    _draw_supercar_wheel(
        cv, 58, 22, R, variant=variant, flare_top=flare_top, flare_lip=flare_lip
    )

    return cv.im


# =============================================================================
# 2. HUNTER ASSOCIATION ARMORED RAID TRUCK / MANA-AMBULANCE (96x48, 6x3 tiles)
# =============================================================================


def _draw_raid_truck_shadow(cv: Canvas, R: dict[str, list[RGBA]]) -> None:
    """Crisp dark ground contact shadow (y=41..45, x=3..93) using ink[0] (#0e1724)."""
    ink = R["ink"]
    asphalt = R["asphalt"]
    kuro = R["kuro"]

    cv.hline(7, 90, 41, asphalt[0])
    cv.hline(4, 92, 42, ink[0])
    cv.hline(3, 93, 43, ink[0])
    cv.set(3, 43, ink[1])
    cv.set(93, 43, ink[1])
    cv.hline(5, 92, 44, ink[0])
    cv.set(5, 44, kuro[1])
    cv.set(92, 44, kuro[1])
    cv.hline(9, 89, 45, ink[1])
    cv.set(9, 45, asphalt[0])
    cv.set(89, 45, asphalt[0])


def _draw_heavy_truck_wheel(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    arch_color: RGBA,
    arch_hi: RGBA,
    hub_accent: RGBA,
    is_front: bool = False,
) -> None:
    """Crisp 11x11 chunky armored tactical radial tire + trapezoidal fender flare (cy=38)."""
    ink = R["ink"]
    kuro = R["kuro"]
    asphalt = R["asphalt"]
    steel = R["steel"]
    white = R["white"]

    # Trapezoidal bolted armored wheel-arch flare (strictly 0-deg horizontal top shelf!)
    cv.hline(cx - 5, cx + 5, cy - 8, arch_hi)
    cv.hline(cx - 6, cx + 6, cy - 7, arch_color)
    cv.hline(cx - 7, cx + 7, cy - 6, arch_color)
    cv.set(cx - 7, cy - 5, arch_color)
    cv.set(cx + 7, cy - 5, arch_color)

    # Dark-indigo recessed wheelhouse void (y=32..39 for cy=38)
    arch_half = {-6: 5, -5: 6, -4: 6, -3: 6, -2: 6, -1: 6, 0: 6, 1: 6}
    for dy, hw in arch_half.items():
        cv.hline(cx - hw, cx + hw, cy + dy, ink[0])

    # Chunky 11x11 off-road/tactical radial tire (spans cy-5..cy+5 = 33..43)
    tire_half = {
        -5: 3,
        -4: 4,
        -3: 5,
        -2: 5,
        -1: 5,
        0: 5,
        1: 5,
        2: 5,
        3: 5,
        4: 4,
        5: 3,
    }
    for dy, hw in tire_half.items():
        for dx in range(-hw, hw + 1):
            is_outer = abs(dx) == hw or abs(dy) == 5 or (abs(dy) == 4 and abs(dx) == 4)
            if is_outer:
                # Alternating lugged tread notches on upper-left shoulder
                if dy <= -2 and dx <= 1 and (dx + dy) % 2 == 0:
                    c = asphalt[2]
                else:
                    c = ink[0]
            else:
                if dy <= -2 and dx <= 1:
                    c = asphalt[2]
                elif dy >= 2 or dx >= 3:
                    c = kuro[1]
                else:
                    c = asphalt[1]
            cv.set(cx + dx, cy + dy, c)

    # Heavy 6-lug armored tactical steel wheel hub (5x5 rounded)
    rim_pixels: dict[tuple[int, int], RGBA] = {
        (-1, -2): steel[6],
        (0, -2): steel[5],
        (1, -2): steel[4],
        (-2, -1): steel[6],
        (-1, -1): steel[3],
        (0, -1): white[6] if is_front else steel[5],
        (1, -1): steel[2],
        (2, -1): steel[4],
        (-2, 0): steel[5],
        (-1, 0): steel[4],
        (0, 0): hub_accent,
        (1, 0): steel[3],
        (2, 0): steel[3],
        (-2, 1): steel[4],
        (-1, 1): steel[2],
        (0, 1): steel[4],
        (1, 1): kuro[2],
        (2, 1): steel[2],
        (-1, 2): steel[3],
        (0, 2): steel[3],
        (1, 2): steel[2],
    }
    for (dx, dy), c in rim_pixels.items():
        cv.set(cx + dx, cy + dy, c)


def draw_hg_raid_truck(variant: str = "a") -> Image.Image:
    """Draw 96x48 (6x3 tiles) Type C Ortho 3/4 Hunter Association Raid Truck facing right.

    Variants:
      - 'a': Hunter Association navy/white armored dungeon-raid equipment box truck
             with flat silver-navy box roof (y=4..13), tactical equipment rack &
             glowing blue mana-sensor pod, bold white/cyan Guild emblem stripe,
             glowing mana-crystal cargo window, modern flat-nose cab (x=64..92) with
             blue/amber emergency lightbar, panoramic blue-tinted windshield & heavy bullbar.
      - 'b': White/teal Mana-Ambulance medical response van with flat white/platinum
             box roof, Mana-Cross roof & side emblems, cryo-mana medical viewport,
             rooftop mana-stabilizer unit, teal/red emergency lightbar & bullbar.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported hg_raid_truck variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(96, 48)

    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    tile = R["tile"]
    navy = R["navy"]
    blue = R["blue"]
    glass = R["glass"]
    teal = R["teal"]
    white = R["white"]
    cw = R["coolwhite"]
    red = R["red"]
    orange = R["orange"]

    # 1. Crisp dark ground contact shadow (y=41..45, x=3..93, ink[0] primary)
    _draw_raid_truck_shadow(cv, R)

    # =========================================================================
    # 2. RECTANGULAR ARMORED BOX CARGO BODY (x=4..62, roof y=4..13, wall y=14..37)
    # =========================================================================

    # 2a. Clearly Visible Flat Horizontal 3/4 Top Roof Deck (x=4..62, y=4..13 -> 10px tall!)
    if variant == "a":
        r_out = navy[1]
        r_crown = steel[6]
        r_main = kawara[5]       # silver-navy armored roof plating (#8a94a8)
        r_alt = steel[4]         # brushed titanium-steel roof plate (#808b96)
        r_seam = kawara[3]       # structural transverse seam (#51597c)
        r_brow = navy[3]         # upper cant-rail trim (#3a468c)
    else:
        r_out = cw[0]
        r_crown = white[6]
        r_main = white[5]
        r_alt = cw[4]
        r_seam = cw[2]
        r_brow = teal[3]

    # Strictly 0-degree horizontal north roof contour (y=4)
    cv.hline(5, 61, 4, r_out)
    for ry in range(5, 14):
        if ry == 5:
            fill = r_crown
        elif ry in (6, 8, 10):
            fill = r_main
        elif ry in (7, 9, 11):
            fill = r_alt
        elif ry == 12:
            fill = r_crown       # sunlit 0-deg horizontal south roof crown!
        else:
            fill = r_brow        # strictly 0-deg horizontal upper cant-rail brow (y=13)
        cv.hline(5, 61, ry, fill)
        cv.set(4, ry, r_out)
        cv.set(62, ry, r_out)

    # Transverse structural roof panel seams across flat roof deck
    for sx in (15, 27, 39, 51):
        cv.vline(sx, 6, 11, r_seam)

    # 2b. Rooftop Tactical Rack & Glowing Mana-Sensor Pod (variant 'a') vs Cryo-Mana Unit ('b')
    if variant == "a":
        # Heavy-duty dark-steel tactical equipment rack (x=8..36, y=5..11)
        cv.hline(9, 35, 5, kuro[2])          # north rack rail
        cv.hline(9, 35, 11, kuro[1])         # south rack rail
        cv.vline(8, 5, 11, kuro[2])
        cv.vline(36, 5, 11, kuro[2])
        # Bright steel corner tie-down brackets
        for bx in (8, 17, 26, 36):
            cv.set(bx, 5, steel[6])
            cv.set(bx, 11, steel[5])
        # Two armored raid supply cases lashed inside the roof rack (x=10..21 & x=23..34, y=6..10)
        cv.rect(10, 6, 21, 10, navy[2])
        cv.hline(11, 20, 6, navy[4])
        cv.hline(11, 20, 7, tile[4])
        cv.vline(15, 6, 10, orange[4])       # high-vis amber tie-down strap
        cv.rect(23, 6, 34, 10, steel[2])
        cv.hline(24, 33, 6, steel[5])
        cv.hline(24, 33, 7, steel[4])
        cv.vline(28, 6, 10, orange[4])

        # Sculpted 3D Glowing Blue Mana-Sensor Pod / Radar Dome (x=41..56, y=2..10)
        cv.hline(44, 53, 2, navy[1])         # 0-deg horizontal pod top bezel
        cv.hline(43, 54, 3, steel[6])        # sunlit titanium dome crown
        cv.hline(42, 55, 4, steel[5])
        cv.hline(41, 56, 5, steel[3])
        cv.hline(41, 56, 6, navy[2])
        cv.hline(41, 56, 7, navy[2])
        cv.hline(42, 55, 8, kuro[1])
        cv.hline(43, 54, 9, r_seam)          # 1px pod contact shadow on roof
        # Glowing sapphire/cyan mana-sensor crystal array in center of pod (x=45..52, y=4..7)
        cv.rect(45, 4, 52, 7, blue[2])
        cv.hline(46, 51, 5, glass[6])        # brilliant cyan mana core
        cv.hline(46, 51, 6, glass[5])
        cv.set(48, 4, glass[6])
        cv.set(49, 4, blue[5])
        # Twin sensor whip antenna tips on right of pod
        cv.vline(55, 1, 3, steel[5])
        cv.set(55, 1, glass[6])
    else:
        # Variant 'b': Air-recognition Mana-Cross marker on rear roof (x=13..21, y=6..10)
        cv.rect(16, 6, 18, 10, teal[3])
        cv.rect(14, 7, 20, 9, teal[3])
        cv.hline(15, 19, 8, teal[5])
        cv.set(17, 8, glass[6])

        # Sleek 3D Rooftop Cryo-Mana Medical Stabilizer HVAC Pod (x=37..55, y=3..10)
        cv.hline(39, 53, 3, cw[1])
        cv.hline(38, 54, 4, white[6])
        cv.hline(37, 55, 5, white[5])
        cv.hline(37, 55, 6, cw[3])
        cv.hline(37, 55, 7, cw[2])
        cv.hline(38, 54, 8, cw[1])
        cv.hline(39, 53, 9, r_seam)
        # Glowing emerald-teal cryo-mana intake core on pod
        cv.rect(42, 5, 50, 7, teal[2])
        cv.hline(43, 49, 5, glass[6])
        cv.hline(43, 49, 6, teal[4])

        # Rear box corner teal/white emergency warning beacons (x=6..9, y=3..5)
        cv.hline(6, 9, 3, teal[4])
        cv.hline(6, 9, 4, glass[6])
        cv.hline(6, 9, 5, kuro[2])

    # 2c. Rectangular Armored Box Side Wall (x=4..62, y=14..37) — 100% 0-degree horizontal!
    if variant == "a":
        # Hunter Association Tactical Navy / Brushed Steel Armored Box
        cv.hline(4, 62, 14, steel[5])        # gleaming brushed-steel upper cant rail
        for by in range(15, 24):
            row_c = navy[3] if by in (15, 16) else (navy[2] if by <= 20 else tile[1])
            cv.hline(5, 61, by, row_c)
        # Vertical structural armor ribs
        for rx in (12, 28, 50):
            cv.vline(rx, 15, 23, tile[3])
            cv.vline(rx + 1, 15, 23, navy[1])

        # Bold 0-degree horizontal White/Cyan Guild Livery Stripe (y=24..28, x=5..61)
        cv.hline(5, 61, 24, glass[6])        # glowing cyan upper mana trim
        cv.hline(5, 61, 25, white[6])        # crisp Association white upper band
        cv.hline(5, 61, 26, white[5])        # Association white lower band
        cv.hline(5, 61, 27, blue[4])         # sapphire-blue mana underline
        cv.hline(5, 61, 28, navy[1])         # crisp shadow groove under stripe

        # Lower armored equipment lockers & heavy skirt plating (y=29..37)
        for by in range(29, 37):
            low_c = steel[2] if by <= 31 else (kuro[2] if by <= 34 else kuro[1])
            cv.hline(5, 61, by, low_c)
        cv.hline(4, 62, 37, ink[1])          # strictly 0-deg horizontal bottom box sill

        # Twin recessed armored gear lockers (x=31..45 & x=48..59, y=29..35)
        for lx0, lx1 in [(31, 45), (48, 59)]:
            cv.rect(lx0, 29, lx1, 35, steel[1])
            cv.hline(lx0 + 1, lx1 - 1, 30, steel[3])
            cv.hline(lx0 + 1, lx1 - 1, 31, steel[2])
            cv.hline(lx0 + 1, lx1 - 1, 32, steel[2])
            cv.hline(lx0 + 1, lx1 - 1, 33, kuro[2])
            cv.hline(lx0 + 1, lx1 - 1, 34, kuro[1])
            # Chrome D-ring locker latch
            mid_x = (lx0 + lx1) // 2
            cv.hline(mid_x - 1, mid_x + 1, 33, steel[6])
            cv.set(mid_x, 32, glass[5])      # electronic mana-lock indicator LED

        # Iconic Hunter Association Winged-Shield Guild Emblem on Left Side (x=14..25, y=16..25)
        # Winged platinum outer chevrons
        cv.hline(14, 16, 18, white[6])
        cv.hline(23, 25, 18, white[6])
        cv.hline(15, 17, 20, cw[4])
        cv.hline(22, 24, 20, cw[4])
        # Central hexagonal shield crest (x=17..22, y=16..24)
        cv.rect(17, 17, 22, 22, navy[1])
        cv.hline(18, 21, 16, white[6])
        cv.vline(17, 17, 21, white[6])
        cv.vline(22, 17, 21, cw[4])
        cv.hline(18, 21, 23, white[6])
        cv.hline(19, 20, 24, orange[5])      # gold S-rank shield tip
        # Glowing cyan mana star core inside shield
        cv.rect(19, 18, 20, 21, glass[6])
        cv.hline(18, 21, 19, glass[5])
        cv.set(19, 19, white[6])

        # Glowing Mana-Crystal Armored Cargo Window (x=31..48, y=16..23)
        cv.rect(31, 16, 48, 23, steel[2])    # bolted titanium window frame
        cv.hline(32, 47, 16, steel[5])       # sunlit top bezel
        cv.hline(32, 47, 23, kuro[1])        # lower bezel shadow
        cv.rect(33, 17, 46, 22, glass[0])    # dark armored containment glass
        # 3 faceted glowing blue/cyan mana crystals stored inside the armored vault!
        # Crystal 1 (left, x=35..37)
        cv.vline(36, 18, 21, glass[6])
        cv.vline(35, 19, 21, glass[5])
        cv.vline(37, 19, 21, blue[4])
        # Crystal 2 (tall center cluster, x=39..42)
        cv.vline(40, 17, 21, white[6])
        cv.vline(41, 18, 21, glass[6])
        cv.vline(39, 19, 21, glass[5])
        cv.vline(42, 19, 21, blue[5])
        # Crystal 3 (right, x=44..45)
        cv.vline(44, 18, 21, glass[6])
        cv.vline(45, 19, 21, blue[4])
        # Vertical armored containment bars over viewport
        for bx in (38, 43):
            cv.vline(bx, 17, 22, steel[3])

        # Brushed-steel armored corner posts & amber clearance LEDs (x=4..5 & x=61..62)
        cv.vline(4, 14, 36, navy[1])
        cv.vline(5, 15, 36, steel[4])
        cv.vline(61, 15, 36, steel[4])
        cv.vline(62, 14, 36, kuro[1])
        cv.set(5, 15, red[5])                # top-rear red clearance marker
        cv.set(61, 15, orange[5])            # top-front amber clearance marker
        for hx in (8, 34, 56):
            cv.set(hx, 36, orange[4])        # lower side amber reflector dots
        # Rear hydraulic tailgate bumper & brake lamp cluster at x=4..6, y=31..36
        cv.vline(4, 31, 33, red[5])
        cv.vline(5, 31, 33, red[3])
        cv.set(5, 34, orange[5])

    else:
        # Variant 'b': Clean High-Tech White / Mana-Teal Medical Response Van Box
        cv.hline(4, 62, 14, white[6])        # crisp white upper cant rail
        for by in range(15, 24):
            row_c = white[6] if by == 15 else (white[5] if by <= 20 else cw[4])
            cv.hline(5, 61, by, row_c)
        for rx in (25, 45):
            cv.vline(rx, 15, 23, cw[2])

        # Bold 0-degree horizontal Medical Mana-Teal Response Band (y=24..28, x=5..61)
        cv.hline(5, 61, 24, teal[5])         # bright mint-mana top highlight
        cv.hline(5, 61, 25, teal[4])         # vibrant medical teal upper band
        cv.hline(5, 61, 26, teal[3])         # rich medical teal lower band
        cv.hline(5, 61, 27, teal[2])         # deep teal bottom edge
        cv.hline(5, 61, 28, cw[2])
        # Crisp white mana-pulse / ECG heartbeat highlight wave inside teal band (x=27..44)
        cv.hline(27, 32, 25, white[6])
        cv.set(33, 24, white[6])
        cv.set(34, 26, white[6])
        cv.set(35, 24, glass[6])
        cv.hline(36, 44, 25, white[6])

        # Lower clean clinical cool-white skirt & stainless oxygen/gear bay (y=29..37)
        for by in range(29, 37):
            low_c = cw[4] if by <= 31 else (cw[3] if by <= 34 else cw[1])
            cv.hline(5, 61, by, low_c)
        cv.hline(4, 62, 37, teal[1])         # strictly 0-deg horizontal bottom sill

        # Stainless medical oxygen & trauma-kit compartment (x=30..44, y=29..35)
        cv.rect(30, 29, 44, 35, cw[1])
        cv.rect(31, 30, 43, 34, steel[5])
        cv.hline(32, 42, 30, white[6])
        cv.hline(36, 38, 32, teal[3])

        # Iconic Symmetrical Mana-Cross Medical Emblem on Left Wall (x=13..21, y=15..23)
        cv.rect(15, 15, 19, 23, white[6])
        cv.rect(13, 17, 21, 21, white[6])
        cv.rect(16, 16, 18, 22, teal[3])
        cv.rect(14, 18, 20, 20, teal[3])
        cv.hline(15, 19, 19, teal[5])
        cv.set(17, 19, glass[6])             # glowing mana-crystal center of cross

        # Glowing Cryo-Mana Stabilization Viewport Window (x=28..43, y=16..23)
        cv.rect(28, 16, 43, 23, cw[1])
        cv.hline(29, 42, 16, white[6])
        cv.rect(29, 17, 42, 22, glass[1])
        # Frosted medical privacy band + glowing teal mana infusion tubes inside
        cv.hline(30, 41, 20, glass[5])
        cv.hline(30, 41, 21, teal[5])
        for mx in (32, 36, 40):
            cv.vline(mx, 18, 21, glass[6])
            cv.set(mx + 1, 18, teal[4])

        # Flush Side Medical Crew Access Door (x=47..58, y=16..35)
        cv.vline(47, 16, 35, cw[1])
        cv.vline(58, 16, 35, cw[1])
        cv.hline(47, 58, 16, cw[2])
        cv.hline(47, 58, 35, kuro[2])
        # Medical door upper window (x=49..56, y=18..22) + chrome handle
        cv.rect(49, 18, 56, 22, glass[1])
        cv.set(51, 19, glass[6])
        cv.set(52, 18, glass[5])
        cv.hline(49, 50, 27, white[6])       # door pull handle

        # Corner posts & medical clearance lights
        cv.vline(4, 14, 36, cw[0])
        cv.vline(62, 14, 36, cw[0])
        cv.set(5, 15, red[5])
        cv.set(61, 15, teal[5])
        cv.vline(4, 31, 33, red[5])
        cv.set(5, 34, orange[5])

    # =========================================================================
    # 3. CHASSIS COUPLING GAP (x=63) & MODERN FLAT-NOSE CAB ON RIGHT (x=64..93)
    # =========================================================================

    # Armored inter-unit shadow gap & glowing mana power conduit (x=63, y=14..37)
    cv.vline(63, 14, 37, kuro[0])
    cv.vline(63, 25, 27, glass[4] if variant == "a" else teal[4])
    cv.hline(62, 64, 36, kuro[1])

    # 3a. Flat Horizontal 3/4 Cab Roof Plane (x=64..85, y=7..14 -> 8px tall!)
    cab_r_out = navy[1] if variant == "a" else cw[0]
    cab_r_brow = navy[3] if variant == "a" else teal[3]
    cv.hline(65, 84, 7, cab_r_out)           # strictly 0-deg horizontal north cab roof outline
    cv.set(85, 8, cab_r_out)
    cv.hline(65, 84, 8, white[6])            # sunlit NW cab roof crown
    cv.hline(65, 85, 9, white[5])
    cv.hline(65, 85, 10, cw[4])              # longitudinal stamped cab roof rib
    cv.hline(65, 85, 11, white[5])
    cv.hline(65, 85, 12, cw[3])
    cv.hline(65, 85, 13, white[6])           # strictly 0-deg horizontal south cab roof crown
    cv.hline(65, 85, 14, cab_r_brow)         # strictly 0-deg horizontal cab brow eave
    cv.vline(64, 8, 14, cab_r_out)           # clean left cab-back contour

    # 3b. Emergency Roof Lightbar Mounted ON TOP of Flat Cab Roof (x=72..82, y=4..8)
    cv.hline(73, 81, 4, kuro[1])             # 0-deg horizontal lightbar top bezel
    cv.set(72, 5, kuro[1])
    cv.set(82, 5, kuro[1])
    if variant == "a":
        # Split Sapphire-Blue (left) + White Center Strobe + Bright Amber (right) Raid Lightbar!
        cv.hline(73, 76, 5, glass[6])
        cv.hline(73, 76, 6, blue[4])
        cv.set(74, 6, blue[5])
        cv.vline(77, 5, 6, white[6])         # center speaker / white takedown LED
        cv.hline(78, 81, 5, orange[5])
        cv.hline(78, 81, 6, orange[4])
    else:
        # Split Mana-Teal (left) + White Center + Medical Crimson-Red (right) Ambulance Lightbar!
        cv.hline(73, 76, 5, glass[6])
        cv.hline(73, 76, 6, teal[4])
        cv.vline(77, 5, 6, white[6])
        cv.hline(78, 81, 5, red[5])
        cv.hline(78, 81, 6, red[3])
    cv.hline(73, 81, 7, kuro[2])             # mounting feet onto flat cab roof
    cv.hline(73, 81, 8, cw[2])               # 1px shadow cast onto cab roof

    # 3c. Cab Side Door Window (x=67..83, y=15..22) & Panoramic Blue-Tinted Windshield (x=85..89)
    cab_upper = navy[3] if variant == "a" else white[5]
    cab_post = navy[2] if variant == "a" else cw[3]
    cv.vline(64, 15, 37, cab_r_out)
    cv.rect(65, 15, 67, 22, cab_upper)       # thick armored B-pillar cab rear wall

    # Side cab door glass (x=68..84, y=15..22)
    cv.hline(68, 83, 15, kuro[1])
    for wy in range(16, 23):
        wx_max = 83 + ((wy - 15) // 3)
        g_col = glass[0] if wy <= 17 else (glass[1] if wy <= 20 else glass[2])
        cv.hline(68, wx_max, wy, g_col)
    cv.vline(68, 16, 22, kuro[1])

    # Crisp 45-degree pale-cyan sky reflection on cab side door glass
    for d in range(5):
        cv.set(72 + d, 21 - d, glass[6] if d in (1, 2, 3) else glass[5])
        cv.set(73 + d, 21 - d, glass[4])

    # Steep Panoramic Blue-Tinted 3/4 Front Windshield (x=85..89, y=8..22) — ZERO isometric skew!
    ws_top_map = {85: 8, 86: 10, 87: 12, 88: 14, 89: 16}
    for wx, wy0 in ws_top_map.items():
        cv.set(wx, wy0, cab_r_out)
        if wy0 > 8:
            cv.set(wx, wy0 - 1, cab_r_out)
        cv.vline(wx, wy0 + 1, 22, glass[2] if wx in (86, 87) else glass[1])

    # Bright panoramic blue-cyan sky sheen across front windshield + dark wiper blade
    cv.vline(85, 10, 15, glass[6])
    cv.vline(86, 12, 17, glass[5])
    cv.vline(87, 14, 19, glass[4])
    cv.vline(88, 16, 20, glass[3])
    cv.vline(89, 18, 22, kuro[1])            # front windshield wiper & cowl

    # Continuous steep reinforced A-pillar separating side window & front windshield
    a_pillar_pts = [
        (84, 14),
        (84, 15),
        (84, 16),
        (85, 17),
        (85, 18),
        (85, 19),
        (86, 20),
        (86, 21),
        (86, 22),
        (87, 23),
    ]
    a_hi = white[6]
    a_mid = steel[4] if variant == "a" else cw[3]
    for ax, ay in a_pillar_pts:
        cv.set(ax, ay, a_hi)
        cv.set(ax - 1, ay, a_mid)

    # Heavy external West-Coast vertical truck side mirror (x=81..82, y=17..21)
    cv.rect(81, 17, 82, 21, kuro[1])
    cv.vline(81, 17, 20, steel[6])           # bright mirror housing edge
    cv.set(83, 17, kuro[2])                  # upper mirror bracket arm
    cv.set(83, 21, kuro[2])                  # lower mirror bracket arm

    # 3d. Strictly 0-Degree Horizontal Cab Beltline, Door Livery & Vertical Front Face (y=23..37)
    cv.hline(87, 90, 22, cab_r_out)
    cv.hline(65, 90, 23, white[6] if variant == "b" else steel[5])  # 0-deg horizontal beltline!

    if variant == "a":
        # Tactical navy cab body + continuous white/cyan Guild stripe across cab door
        cv.hline(65, 90, 24, glass[6])
        cv.hline(65, 89, 25, white[6])
        cv.hline(65, 89, 26, white[5])
        cv.hline(65, 89, 27, blue[4])
        for cy_row in range(28, 37):
            c_fill = navy[3] if cy_row <= 30 else (navy[2] if cy_row <= 33 else kuro[2])
            cv.hline(65, 89, cy_row, c_fill)
        cv.hline(64, 90, 37, ink[1])         # strictly 0-deg horizontal cab bottom sill
        door_seam = navy[1]
    else:
        # Clean medical white cab body + continuous mana-teal stripe across cab door
        cv.hline(65, 90, 24, teal[5])
        cv.hline(65, 89, 25, teal[4])
        cv.hline(65, 89, 26, teal[3])
        cv.hline(65, 89, 27, teal[2])
        for cy_row in range(28, 37):
            c_fill = white[5] if cy_row <= 30 else (cw[4] if cy_row <= 33 else cw[2])
            cv.hline(65, 89, cy_row, c_fill)
        cv.hline(64, 90, 37, teal[1])
        door_seam = cw[2]

    # Cab door shutlines, pull handle, side turn repeater & 2-rung diamond-plate entry step
    cv.vline(67, 24, 34, door_seam)
    cv.vline(84, 24, 31, door_seam)
    cv.hline(69, 71, 28, white[6])           # chrome cab door handle
    cv.hline(69, 71, 29, kuro[1])
    cv.set(85, 29, orange[5])                # front fender amber repeater LED

    # Recessed 2-rung diamond-plate boarding step behind front wheel (x=66..69, y=33..36)
    cv.rect(66, 33, 69, 36, kuro[1])
    cv.hline(66, 69, 34, steel[5])
    cv.hline(66, 69, 36, steel[6])

    # Vertical Right-Facing Flat Front Face: Quad LED Headlamps & Armored Grille (x=88..91)
    cv.rect(88, 27, 90, 29, white[6])        # bright quad-LED projector housing
    cv.hline(89, 90, 28, glass[6])           # cyan-white LED beam core
    cv.hline(88, 90, 30, orange[5])          # amber front turn bar
    cv.rect(90, 24, 91, 26, kuro[1])         # upper radiator intake grille
    cv.set(90, 25, steel[4])

    # 3e. Rugged Heavy Tubular Steel Front Bullbar / Dungeon Ram-Guard (x=90..93, y=25..38)
    # Upper brush-guard hoop protecting headlamps (x=91..92, y=25..30)
    cv.hline(91, 92, 25, steel[5])
    cv.vline(92, 26, 30, steel[5])
    cv.vline(91, 26, 30, kuro[2])
    # Heavy protruding horizontal ram crossbeam & auxiliary mana-fog lamp (x=89..93, y=31..34)
    cv.hline(89, 93, 31, steel[6])           # sunlit top edge of heavy bullbar bumper
    cv.rect(89, 32, 93, 34, steel[2])
    cv.vline(93, 32, 35, steel[4])           # vertical front ram face
    cv.set(92, 32, glass[6] if variant == "a" else teal[5])  # bullbar mana-fog lamp!
    cv.set(92, 33, blue[4] if variant == "a" else teal[3])
    # Angled armored lower skid-plate under bullbar (x=89..92, y=35..38)
    cv.hline(89, 92, 35, kuro[2])
    cv.hline(89, 92, 36, steel[3])
    cv.hline(89, 91, 37, kuro[1])
    cv.hline(89, 90, 38, ink[1])

    # =========================================================================
    # 4. TWO CHUNKY 11x11 TIRES ON HORIZONTAL AXLE (cx=21 & cx=77, cy=38 -> y=43)
    # =========================================================================
    arch_c = steel[3] if variant == "a" else cw[2]
    arch_h = steel[5] if variant == "a" else white[6]
    hub_c = glass[5] if variant == "a" else teal[4]

    _draw_heavy_truck_wheel(
        cv, 21, 38, R, arch_color=arch_c, arch_hi=arch_h, hub_accent=hub_c, is_front=False
    )
    _draw_heavy_truck_wheel(
        cv, 77, 38, R, arch_color=arch_c, arch_hi=arch_h, hub_accent=hub_c, is_front=True
    )

    return cv.im


# =============================================================================
# 3. MODERN SEOUL HUNTER-GATE ASPHALT PREVIEW COMPOSER (1x -> 4x)
# =============================================================================


def build_seoul_asphalt_preview_1x() -> Image.Image:
    """Compose all 4 variants (supercar a/b + raid_truck a/b) on modern Seoul asphalt (1x)."""
    R = _get_ramps()
    asphalt = R["asphalt"]
    tarmac = R["tarmac"]
    pavement = R["pavement"]
    concrete = R["concrete"]
    lane = R["lane"]
    white = R["white"]
    blue = R["blue"]
    glass = R["glass"]

    # 16px tile-aligned 1x road canvas: 240x112 (15x7 tiles -> 960x448 at 4x)
    w, h = 240, 112
    cv = Canvas(w, h)

    # Top modern Seoul granite sidewalk & curb (y=0..11)
    cv.rect(0, 0, w - 1, 7, concrete[4])
    for x in range(0, w, 16):
        cv.vline(x, 0, 7, concrete[3])
    cv.hline(0, w - 1, 4, concrete[5])
    # Subtle Hunter-Gate blue mana drainage/conduit strip along curb
    for x in range(8, w - 8, 32):
        cv.hline(x, x + 9, 2, blue[4])
        cv.hline(x + 2, x + 7, 2, glass[5])
    cv.hline(0, w - 1, 8, pavement[6])       # bright granite curb lip
    cv.hline(0, w - 1, 9, pavement[2])       # curb drop face
    cv.hline(0, w - 1, 10, asphalt[0])       # gutter shadow

    # Textured two-lane Seoul metropolitan asphalt roadway (y=11..107)
    for y in range(11, 108):
        base = tarmac[1] if (y % 5 != 0) else tarmac[2]
        cv.hline(0, w - 1, y, base)
        for x in range((y * 7) % 13, w, 15):
            cv.set(x, y, asphalt[1] if (x + y) % 2 == 0 else tarmac[3])

    # Crisp Seoul outer lane lines (y=13 white shoulder, y=105 blue bus/raid-priority line)
    cv.hline(0, w - 1, 13, lane[5])
    cv.hline(0, w - 1, 105, blue[4])

    # Dashed white center lane divider between top Supercar lane and bottom Raid-Truck lane (y=50..51)
    for x in range(10, w - 10, 30):
        cv.rect(x, 50, min(w - 8, x + 15), 51, white[5])
        cv.hline(x, min(w - 8, x + 15), 51, lane[4])

    # Bottom granite curb edge (y=108..111)
    cv.hline(0, w - 1, 108, pavement[6])
    cv.rect(0, 109, w - 1, 111, pavement[3])

    road = cv.im
    # Top lane (y=16): S-Rank Guild Supercar variants 'a' & 'b' (each 80x32)
    road.alpha_composite(draw_hg_supercar("a"), (24, 16))
    road.alpha_composite(draw_hg_supercar("b"), (136, 16))

    # Bottom lane (y=55): Hunter Association Raid Truck 'a' & Mana-Ambulance 'b' (each 96x48)
    road.alpha_composite(draw_hg_raid_truck("a"), (16, 55))
    road.alpha_composite(draw_hg_raid_truck("b"), (128, 55))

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
    supercar_a = draw_hg_supercar("a")
    raid_truck_a = draw_hg_raid_truck("a")

    supercar_1x_path = pieces_dir / "hg-veh-guild-supercar-a.png"
    truck_1x_path = pieces_dir / "hg-veh-raid-truck-a.png"
    supercar_4x_path = out_dir / "hg-veh-guild-supercar-a_4x.png"
    truck_4x_path = out_dir / "hg-veh-raid-truck-a_4x.png"
    preview_4x_path = out_dir / "preview_hg_b1_4x.png"

    assert supercar_a.size == (80, 32), f"Expected (80, 32), got {supercar_a.size}"
    assert raid_truck_a.size == (96, 48), f"Expected (96, 48), got {raid_truck_a.size}"

    supercar_a.save(supercar_1x_path)
    raid_truck_a.save(truck_1x_path)
    supercar_a.resize((80 * 4, 32 * 4), Image.Resampling.NEAREST).save(supercar_4x_path)
    raid_truck_a.resize((96 * 4, 48 * 4), Image.Resampling.NEAREST).save(truck_4x_path)

    preview_1x = build_seoul_asphalt_preview_1x()
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4), Image.Resampling.NEAREST
    ).save(preview_4x_path)

    print("=== Primary Canonical Pieces ===")
    for label, path in [
        ("pieces/hg-veh-guild-supercar-a.png", supercar_1x_path),
        ("pieces/hg-veh-raid-truck-a.png", truck_1x_path),
    ]:
        rep = verify_sprite(
            path,
            allowed_rgb,
            forbid_pure_black=True,
            check_craft=True,
        )
        print(_format_report(label, rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep.errors}")

    # 2. Verify ALL 4 variants (supercar a/b + raid_truck a/b) via verify_sprite
    print("\n=== All 4 Variants Verification (a/b) ===")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for v in ("a", "b"):
            sp_path = tmp_dir / f"hg-veh-guild-supercar-{v}.png"
            draw_hg_supercar(v).save(sp_path)
            srep = verify_sprite(
                sp_path,
                allowed_rgb,
                forbid_pure_black=True,
                check_craft=True,
            )
            print(_format_report(f"draw_hg_supercar(variant={v!r})", srep))
            if not srep.ok or srep.palette_violations or srep.alpha_violations or srep.pure_black_pixels:
                raise SystemExit(f"Verification failed for supercar({v}): {srep.errors}")

        for v in ("a", "b"):
            tr_path = tmp_dir / f"hg-veh-raid-truck-{v}.png"
            draw_hg_raid_truck(v).save(tr_path)
            trep = verify_sprite(
                tr_path,
                allowed_rgb,
                forbid_pure_black=True,
                check_craft=True,
            )
            print(_format_report(f"draw_hg_raid_truck(variant={v!r})", trep))
            if not trep.ok or trep.palette_violations or trep.alpha_violations or trep.pure_black_pixels:
                raise SystemExit(f"Verification failed for raid_truck({v}): {trep.errors}")

    # 3. Verify 4x preview images also have zero palette/alpha/pure_black violations
    print("\n=== 4x Previews Verification ===")
    for label, p4 in [
        ("hg-veh-guild-supercar-a_4x.png", supercar_4x_path),
        ("hg-veh-raid-truck-a_4x.png", truck_4x_path),
        ("preview_hg_b1_4x.png", preview_4x_path),
    ]:
        rep4 = verify_sprite(p4, allowed_rgb, forbid_pure_black=True)
        print(_format_report(label, rep4))
        if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
            raise SystemExit(f"Verification failed for {label}: {rep4.errors}")


if __name__ == "__main__":
    main()
