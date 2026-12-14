#!/usr/bin/env python3
"""WAVE 3A Canonical Type C Orthographic 3/4 Gothic Manor Vehicle Generator.

Generates 2 canonical Type C Orthographic 3/4 Victorian Gothic carriage chassis
(4 variants total, 80x32, 5x2 tiles, facing right +x, 100% 0-degree horizontal
roof/cornice/beltline/sill edges, generous sunlit/moonlit flat 3/4 top roof plane
>= 20% height, zero diagonal/isometric skew, crisp dark prussian-ink grounded
contact shadow using ink[0], ZERO #000000), locked 100% to gothic-manor.json:

  1. gm-veh-black-hearse (80x32, 5x2 tiles) — draw_black_hearse(variant="a"|"b")
     - "a": Victorian gothic obsidian-plum glass-sided funeral hearse facing right,
            ornate carved roof finials, generous flat 3/4 sunlit roof deck, glowing
            amber side coach lantern, velvet interior coffin silhouette visible
            through tall leaded glass, tall spoked carriage wheels + driver's
            elevated box seat on the right.
     - "b": Midnight undertaker's shrouded hearse with silver filigree roof trim,
            crimson velvet drapes inside glass cabin, brass lanterns.

  2. gm-veh-noble-coach (80x32, 5x2 tiles) — draw_noble_coach(variant="a"|"b")
     - "a": Aristocratic Victorian brougham / vampire baron's carriage facing right,
            deep crimson lacquer panels with gold crest on door, dark curved roof
            with generous sunlit flat 3/4 top plane & luggage rail, glowing amber
            carriage lanterns, spoked wheels.
     - "b": Dark slate-violet manor estate coach with silver-trimmed windows,
            curtained interior, strapped leather trunk on rear rack.

Saves:
  - pieces/gm-veh-black-hearse-a.png
  - pieces/gm-veh-black-hearse-b.png
  - pieces/gm-veh-noble-coach-a.png
  - pieces/gm-veh-noble-coach-b.png
  - preview_gm_b1_4x.png (4x cobblestone manor carriage-drive preview sheet)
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

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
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


def _draw_carriage_contact_shadow(
    cv: Canvas,
    cx_rear: int,
    cx_front: int,
    R: dict[str, list[RGBA]],
) -> None:
    """Crisp grounded contact shadow under carriage wheels & chassis using ink[0..2] (ZERO #000000)."""
    ink = R["ink"]
    # Continuous Carriage Undercarriage Ambient Shadow Band (y=27..29)
    cv.hline(cx_rear - 5, cx_front + 5, 27, ink[1])
    cv.hline(cx_rear - 7, cx_front + 6, 28, ink[0])
    cv.set(cx_rear - 7, 28, ink[2])
    cv.set(cx_front + 6, 28, ink[2])

    # Grounded wheel contact pools at y=29..30
    cv.hline(cx_rear - 6, cx_rear + 6, 29, ink[0])
    cv.set(cx_rear - 6, 29, ink[1])
    cv.set(cx_rear + 6, 29, ink[1])
    cv.hline(cx_rear - 4, cx_rear + 4, 30, ink[1])
    cv.set(cx_rear - 4, 30, ink[2])
    cv.set(cx_rear + 4, 30, ink[2])

    cv.hline(cx_front - 5, cx_front + 5, 29, ink[0])
    cv.set(cx_front - 5, 29, ink[1])
    cv.set(cx_front + 5, 29, ink[1])
    cv.hline(cx_front - 3, cx_front + 3, 30, ink[1])
    cv.set(cx_front - 3, 30, ink[2])
    cv.set(cx_front + 3, 30, ink[2])

    # Mid-chassis shadow tie between axles
    cv.hline(cx_rear + 7, cx_front - 6, 28, ink[1])
    cv.hline(cx_rear + 9, cx_front - 8, 29, ink[2])


def _draw_spoked_wheel_11(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    felloe_hi: RGBA,
    felloe_mid: RGBA,
    spoke_hi: RGBA,
    spoke_sh: RGBA,
    hub_hi: RGBA,
    hub_sh: RGBA,
) -> None:
    """Draw tall 11x11 (radius 5, y=cy-5..cy+5) Victorian 8-spoke rear carriage wheel."""
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]

    # Dark recessed wheel-void between spokes so all 8 radial spokes read crisp
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 18:
                cv.set(cx + dx, cy + dy, ink[0] if dy <= 0 else ink[1])

    # 8 clean slender radial wooden/lacquered spokes (cardinal + diagonal)
    for d in (1, 2, 3):
        cv.set(cx, cy - d, spoke_hi)
        cv.set(cx, cy + d, spoke_sh)
        cv.set(cx - d, cy, spoke_hi)
        cv.set(cx + d, cy, spoke_sh)
    for d in (2, 3):
        if d == 2:
            cv.set(cx - 2, cy - 2, spoke_hi)
            cv.set(cx + 2, cy - 2, spoke_hi)
            cv.set(cx - 2, cy + 2, spoke_sh)
            cv.set(cx + 2, cy + 2, spoke_sh)
        else:
            cv.set(cx - 3, cy - 3, felloe_mid)
            cv.set(cx + 3, cy - 3, felloe_mid)
            cv.set(cx - 3, cy + 3, felloe_mid)
            cv.set(cx + 3, cy + 3, felloe_mid)

    # Painted inner wooden felloe cardinal arcs + iron-shod outer tire ring (11x11 circle)
    inner_felloe = [
        (-1, -4), (0, -4), (1, -4),
        (-4, -1), (-4, 0), (-4, 1),
        (4, -1), (4, 0), (4, 1),
        (-1, 4), (0, 4), (1, 4),
    ]
    for dx, dy in inner_felloe:
        cv.set(cx + dx, cy + dy, felloe_hi if dy <= 0 else felloe_mid)

    outer_pts = [
        (-2, -5), (-1, -5), (0, -5), (1, -5), (2, -5),
        (-3, -4), (-2, -4), (2, -4), (3, -4),
        (-4, -3), (4, -3),
        (-5, -2), (5, -2),
        (-5, -1), (5, -1),
        (-5, 0), (5, 0),
        (-5, 1), (5, 1),
        (-5, 2), (5, 2),
        (-4, 3), (4, 3),
        (-3, 4), (-2, 4), (2, 4), (3, 4),
        (-2, 5), (-1, 5), (0, 5), (1, 5), (2, 5),
    ]
    for dx, dy in outer_pts:
        if dy <= -3:
            c = steel[4]  # moonlit iron tire rim top
        elif dy <= 0 and dx < 0:
            c = felloe_hi
        elif dy >= 4:
            c = kuro[1]
        else:
            c = kuro[2]
        cv.set(cx + dx, cy + dy, c)

    # Turned axle hub (gleaming center cap + collar)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        cv.set(cx + dx, cy + dy, hub_sh)
    cv.set(cx, cy, hub_hi)


def _draw_spoked_wheel_9(
    cv: Canvas,
    cx: int,
    cy: int,
    R: dict[str, list[RGBA]],
    *,
    felloe_hi: RGBA,
    felloe_mid: RGBA,
    spoke_hi: RGBA,
    spoke_sh: RGBA,
    hub_hi: RGBA,
    hub_sh: RGBA,
) -> None:
    """Draw slender 9x9 (radius 4, y=cy-4..cy+4) Victorian front turning carriage wheel."""
    ink = R["ink"]
    kuro = R["kuro"]
    steel = R["steel"]

    # Open dark wheel interior so spokes & gaps read cleanly (no heavy inner disc)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if dx * dx + dy * dy <= 11:
                cv.set(cx + dx, cy + dy, ink[0] if dy <= 0 else ink[1])

    # Crisp 8-spoke radial pattern inside 9x9 rim
    for d in (1, 2, 3):
        if d <= 3:
            cv.set(cx, cy - d, spoke_hi if d < 3 else felloe_hi)
            cv.set(cx, cy + d, spoke_sh if d < 3 else felloe_mid)
            cv.set(cx - d, cy, spoke_hi if d < 3 else felloe_hi)
            cv.set(cx + d, cy, spoke_sh if d < 3 else felloe_mid)
    cv.set(cx - 2, cy - 2, spoke_hi)
    cv.set(cx + 2, cy - 2, spoke_hi)
    cv.set(cx - 2, cy + 2, spoke_sh)
    cv.set(cx + 2, cy + 2, spoke_sh)

    # Slender 1px outer iron + painted felloe rim (9x9 circle)
    outer_pts = [
        (-2, -4), (-1, -4), (0, -4), (1, -4), (2, -4),
        (-3, -3), (-2, -3), (2, -3), (3, -3),
        (-4, -2), (4, -2),
        (-4, -1), (4, -1),
        (-4, 0), (4, 0),
        (-4, 1), (4, 1),
        (-4, 2), (4, 2),
        (-3, 3), (-2, 3), (2, 3), (3, 3),
        (-2, 4), (-1, 4), (0, 4), (1, 4), (2, 4),
    ]
    for dx, dy in outer_pts:
        if abs(dx) == 2 and abs(dy) == 3:
            c = felloe_hi if dy < 0 else felloe_mid
        elif dy <= -3:
            c = steel[4]
        elif dy <= 0 and dx < 0:
            c = felloe_hi
        elif dy >= 3:
            c = kuro[1]
        else:
            c = kuro[2]
        cv.set(cx + dx, cy + dy, c)

    cv.set(cx - 1, cy, hub_sh)
    cv.set(cx + 1, cy, hub_sh)
    cv.set(cx, cy - 1, hub_sh)
    cv.set(cx, cy + 1, hub_sh)
    cv.set(cx, cy, hub_hi)


def _draw_curved_dash_and_shafts_right(
    cv: Canvas,
    R: dict[str, list[RGBA]],
    *,
    dash_top: RGBA,
    dash_face: RGBA,
    dash_out: RGBA,
    foot_top: RGBA,
    foot_side: RGBA,
    shaft_hi: RGBA,
    shaft_sh: RGBA,
    metal_tip: RGBA,
) -> None:
    """Draw graceful Victorian curved splash-board apron + 3/4 footboard + twin horizontal horse shafts."""
    kuro = R["kuro"]
    steel = R["steel"]

    # Flat 3/4 toe-board / footboard plane (x=62..66, y=15..17)
    cv.hline(62, 65, 15, foot_top)
    cv.hline(62, 66, 16, foot_side)
    cv.hline(62, 66, 17, dash_out)

    # Graceful curved Victorian leather/iron dashboard apron rising on right (x=65..67, y=12..18)
    cv.hline(64, 65, 12, dash_top)
    cv.set(65, 13, dash_face)
    cv.set(66, 13, dash_top)
    cv.set(66, 14, dash_face)
    cv.set(67, 14, dash_out)
    cv.vline(66, 15, 18, dash_face)
    cv.vline(67, 15, 19, dash_out)

    # Parallel 3/4 horizontal horse-hitch shafts & singletree bar extending right (+x, x=67..76)
    # Far (north) shaft at y=19 (recessed in 3/4 perspective)
    cv.hline(67, 74, 19, shaft_sh)
    cv.set(75, 19, metal_tip)
    # Wrought-iron singletree / whiffletree crossbar at x=69, y=19..22
    cv.vline(69, 19, 22, steel[3])
    cv.set(69, 19, metal_tip)
    cv.set(69, 22, metal_tip)
    # Near (south) shaft at y=21..22 (strictly 0-deg horizontal)
    cv.hline(67, 75, 21, shaft_hi)
    cv.hline(67, 74, 22, kuro[2])
    cv.set(76, 21, metal_tip)
    cv.set(75, 22, metal_tip)


def draw_black_hearse(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Victorian Gothic glass-sided funeral hearse facing right (+x).

    Variants:
      - 'a': Obsidian-plum glass-sided funeral hearse, ornate carved roof finials,
             generous flat 3/4 sunlit roof deck, glowing amber side coach lantern,
             velvet interior coffin silhouette visible through tall leaded glass,
             tall spoked carriage wheels + driver's elevated box seat on the right.
      - 'b': Midnight undertaker's shrouded hearse with silver filigree roof trim,
             crimson velvet drapes inside glass cabin, brass lanterns.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported black_hearse variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    wood = R["wood"]
    darkwood = R["darkwood"]
    rooftile = R["rooftile"]
    brick = R["brick"]
    red = R["red"]
    maple = R["maple"]
    orange = R["orange"]
    cha = R["cha"]

    if variant == "a":
        # Deep Obsidian-Plum gothic funeral hearse (obsidian slate + dark plum lacquer)
        out_n = rooftile[1]         # deep obsidian-violet sel-out (#3a3949)
        out_side = darkwood[2]      # dark obsidian-plum ebony (#2e2029)
        roof_eave_hi = rooftile[5]  # sunlit plum-slate cornice eave (#a8afbb)
        roof_top_hi = rooftile[4]   # sunlit flat 3/4 obsidian-plum roof crown (#898d9b)
        roof_top_mid = rooftile[3]  # main 3/4 sunlit roof deck (#646775)
        roof_top_low = rooftile[2]  # (#4c4d5c)
        roof_coffer = darkwood[2]   # carved obsidian-plum coffer (#2e2029)
        roof_rib = brick[3]         # rich plum-burgundy carved rib (#803851)
        pillar_hi = wood[4]         # carved plum-walnut colonnette highlight (#6e595e)
        pillar_mid = rooftile[1]    # (#3a3949)
        pillar_sh = darkwood[1]     # (#1f151e)
        sill_hi = brick[3]          # obsidian-plum carved molding (#803851)
        sill_mid = darkwood[3]      # (#3e2d35)
        sill_sh = darkwood[1]       # (#1f151e)
        finial_hi = cha[6]          # antique bronze-gold finial tip (#d0a068)
        finial_mid = brick[3]
        finial_base = rooftile[1]
        wheel_felloe_hi = brick[3]
        wheel_felloe_mid = darkwood[3]
        wheel_spoke_hi = wood[4]
        wheel_spoke_sh = darkwood[3]
        hub_hi = orange[4]
        hub_sh = cha[4]
        seat_top = brick[4]
        seat_mid = maple[1]
        metal_acc = cha[6]
    else:
        # Midnight undertaker's shrouded hearse with gleaming silver filigree roof trim
        out_n = kuro[3]             # midnight slate sel-out (#3d4451)
        out_side = kuro[2]          # (#2a313d)
        roof_eave_hi = cw[4]        # bright antique silver filigree cornice (#dae2ef)
        roof_top_hi = kuro[6]       # moonlit midnight roof sheen (#929aa7)
        roof_top_mid = kuro[4]      # flat 3/4 midnight roof deck (#545c68)
        roof_top_low = kuro[3]      # (#3d4451)
        roof_coffer = kawara[1]     # deep midnight coffer (#242f44)
        roof_rib = steel[6]         # gleaming silver filigree ribs (#c9d2dd)
        pillar_hi = steel[5]
        pillar_mid = kuro[3]
        pillar_sh = kuro[1]
        sill_hi = steel[5]
        sill_mid = kuro[2]
        sill_sh = kuro[1]
        finial_hi = cw[5]           # silver spire finial tip
        finial_mid = steel[5]
        finial_base = kuro[2]
        wheel_felloe_hi = steel[4]
        wheel_felloe_mid = kuro[3]
        wheel_spoke_hi = steel[5]
        wheel_spoke_sh = kuro[3]
        hub_hi = cha[7]             # polished brass hubcap
        hub_sh = cha[5]
        seat_top = red[3]
        seat_mid = maple[1]
        metal_acc = cha[6]          # brass hardware & lanterns

    # 1. Grounded Prussian-Ink Contact Shadow beneath wheels & chassis (y=27..30)
    _draw_carriage_contact_shadow(cv, 19, 60, R)

    # 2. Generous Flat Horizontal 3/4 Sunlit Roof Deck (x=9..51, y=4..10 -> 7px = 27% height!)
    # Strictly 0-degree horizontal north roof cornice (y=4)
    cv.hline(10, 50, 4, out_n)
    cv.set(9, 5, out_n)
    cv.set(51, 5, out_n)

    # Sunlit flat 3/4 roof deck planes (y=5..9)
    cv.hline(10, 50, 5, roof_top_hi)
    cv.hline(9, 51, 6, roof_top_mid)
    cv.hline(9, 51, 7, roof_top_mid)
    cv.hline(9, 51, 8, roof_top_low)
    cv.hline(9, 51, 9, out_side)
    # Strictly 0-degree horizontal bright south roof cornice eave (y=10)
    cv.hline(9, 51, 10, roof_eave_hi)

    # 3 Carved Recessed Gothic Roof Coffers on the 3/4 top deck (proving flat top surface!)
    for cx0, cx1 in ((13, 21), (26, 34), (39, 47)):
        cv.rect(cx0, 6, cx1, 8, roof_coffer)
        cv.hline(cx0, cx1, 6, roof_top_low)
        cv.hline(cx0 + 1, cx1 - 1, 7, roof_rib)
    if variant == "b":
        # Intricate silver filigree scrollwork cresting along north & south roof perimeter
        for sx in range(11, 50, 3):
            cv.set(sx, 5, cw[5])
            cv.set(sx + 1, 9, steel[5])

    # Ornate Carved Gothic Roof Urn/Spire Finials at the 4 structural pillars (x=11, 24, 37, 49)
    for fx in (11, 24, 37, 49):
        # Far (north-edge) finial spire at y=2..3
        cv.set(fx, 2, finial_hi)
        cv.set(fx, 3, finial_mid)
        cv.set(fx - 1, 3, finial_base)
        cv.set(fx + 1, 3, finial_base)
        # Near (south-edge) finial perched on y=8..10 cornice in 3/4 perspective!
        cv.set(fx, 8, finial_hi)
        cv.set(fx, 9, finial_mid)
        cv.set(fx, 10, roof_eave_hi)

    # 3. Rear Funeral Door Post & Step Bumper on Left (x=6..9, y=6..23)
    cv.vline(8, 6, 21, out_side)
    cv.vline(9, 11, 21, pillar_mid)
    cv.set(8, 13, metal_acc)        # upper rear door hinge
    cv.set(8, 19, metal_acc)        # lower rear door hinge
    # Rear undertaker's bumper step (x=5..8, y=22..23)
    cv.hline(5, 8, 22, sill_hi)
    cv.hline(6, 8, 23, sill_sh)

    # 4. Tall Leaded Glass Funeral Cabin (x=10..50, y=11..20)
    # Strictly 0-degree horizontal carved gothic frieze under roof eave (y=11)
    cv.hline(10, 50, 11, pillar_sh)
    if variant == "b":
        for sx in range(12, 49, 2):
            cv.set(sx, 11, steel[5])
    else:
        for sx in range(12, 49, 3):
            cv.set(sx, 11, brick[3])

    # Fill 3 tall leaded-glass viewing bays (x=12..22, 25..35, 38..48, y=12..19)
    bays = ((12, 22), (25, 35), (38, 48))
    for bx0, bx1 in bays:
        cv.rect(bx0, 12, bx1, 19, glass[1])
        # Gothic arched spandrel corners at top of each glass bay (y=12)
        cv.set(bx0, 12, pillar_mid)
        cv.set(bx1, 12, pillar_mid)
        cv.hline(bx0 + 1, bx1 - 1, 12, glass[2])
        # Moonlit leaded-glass reflections
        cv.set(bx0 + 2, 13, glass[5])
        cv.set(bx0 + 1, 14, glass[4])
        cv.set(bx0 + 3, 14, glass[3])
        cv.set(bx1 - 2, 13, glass[3])

    if variant == "a":
        # Velvet-draped hexagonal coffin silhouette clearly visible across the 3 glass bays (y=15..19)
        for bx0, bx1 in bays:
            cx0 = max(bx0 + 1, 14)
            cx1 = min(bx1 - 1, 45)
            if cx0 <= cx1:
                # 3/4 coffin lid top plane (y=15..16) + side plum-crimson velvet pall (y=17..19)
                cv.hline(cx0, cx1, 15, red[4])
                cv.hline(cx0, cx1, 16, maple[4])
                cv.hline(cx0, cx1, 17, maple[2])
                cv.hline(cx0, cx1, 18, maple[1])
                cv.hline(cx0, cx1, 19, darkwood[1])
        # Golden crucifix / ceremonial plaque & brass bier handles on coffin inside glass
        cv.hline(28, 32, 16, orange[4])
        cv.vline(30, 15, 17, orange[5])
        for hx in (17, 29, 41):
            cv.set(hx, 18, cha[6])
        # Leaded mullion glints over glass
        for bx0, _ in bays:
            cv.set(bx0 + 5, 13, glass[5])
            cv.set(bx0 + 6, 14, glass[4])
    else:
        # Variant 'b': Rich crimson velvet drapes/swags inside glass cabin + dark silver-trimmed coffin
        for bx0, bx1 in bays:
            mid = (bx0 + bx1) // 2
            cv.hline(bx0 + 1, bx1 - 1, 12, red[4])
            cv.hline(bx0 + 1, mid - 1, 13, red[3])
            cv.hline(mid + 1, bx1 - 1, 13, red[3])
            cv.set(mid, 13, maple[2])
            cv.hline(bx0 + 1, bx0 + 3, 14, red[2])
            cv.hline(bx1 - 3, bx1 - 1, 14, red[2])
            cv.hline(bx0 + 1, bx0 + 2, 15, maple[2])
            cv.hline(bx1 - 2, bx1 - 1, 15, maple[2])
            cv.set(bx0 + 1, 16, red[4])     # crimson tassel
            cv.set(bx1 - 1, 16, red[4])
            cv.set(bx0 + 2, 16, cw[4])      # silver tie-back cord
            cv.set(bx1 - 2, 16, cw[4])
            # Shrouded midnight catafalque & silver-trimmed coffin visible between crimson drapes (y=16..19)
            cv.hline(bx0 + 2, bx1 - 2, 16, steel[5])
            cv.hline(bx0 + 2, bx1 - 2, 17, kuro[4])
            cv.hline(bx0 + 1, bx1 - 1, 18, kuro[2])
            cv.hline(bx0 + 1, bx1 - 1, 19, kuro[1])
        cv.hline(29, 31, 17, cw[5])         # silver emblem on coffin lid

    # 4 Carved Vertical Corinthian/Gothic Colonnettes separating the bays (x=10..11, 23..24, 36..37, 49..50)
    for px in (10, 23, 36, 49):
        cv.vline(px, 11, 20, pillar_hi)
        cv.vline(px + 1, 11, 20, pillar_mid)
        cv.set(px, 12, roof_eave_hi)        # carved capital
        cv.set(px, 19, roof_eave_hi)        # carved plinth

    # 5. Strictly 0-Degree Horizontal Lower Sill, Carved Gothic Skirt & Undercarriage (x=9..51, y=20..24)
    cv.hline(9, 51, 20, sill_hi)            # 0-deg horizontal belt/sill deck highlight
    cv.hline(9, 51, 21, sill_mid)
    cv.hline(10, 50, 22, sill_sh)
    cv.hline(26, 48, 21, roof_rib)
    for mx in range(27, 48, 4):
        cv.set(mx, 22, sill_mid)
    # Forged iron elliptic leaf-spring & chassis perch under cabin (y=23..24)
    cv.hline(13, 25, 23, steel[2])
    cv.hline(27, 48, 23, kuro[1])
    cv.hline(29, 46, 24, steel[3])

    # 6. Driver's Elevated Box Seat & Cut-Under Swan-Neck Boot on Right (x=51..66)
    cv.vline(54, 7, 11, out_n)              # low padded backrest
    cv.vline(55, 8, 11, seat_top)
    cv.hline(55, 62, 9, seat_top)           # 3/4 sunlit seat cushion top plane
    cv.hline(55, 62, 10, seat_mid)
    cv.hline(56, 61, 8, metal_acc)          # ornate iron/brass armrest rail
    cv.rect(52, 12, 62, 16, sill_mid)
    cv.hline(54, 62, 11, sill_hi)
    cv.rect(54, 13, 61, 15, roof_coffer)    # recessed panel on side of driver's boot
    cv.hline(52, 57, 17, sill_sh)
    # Forged front C-spring & axle kingpin strut under cut-under arch (x=55..65, y=18..20)
    cv.hline(55, 65, 18, steel[3])
    cv.vline(60, 18, 19, steel[2])

    # 7. Glowing Coach Lanterns!
    if variant == "a":
        # Prominent glowing amber side coach lantern mounted at x=51..54, y=9..16
        cv.set(52, 9, cha[5])
        cv.hline(52, 53, 10, cha[6])
        cv.rect(51, 11, 54, 13, orange[4])
        cv.set(52, 12, white[6])
        cv.set(53, 12, orange[5])
        cv.hline(52, 53, 14, cha[5])
        cv.vline(52, 15, 16, cha[4])
        cv.set(50, 12, orange[3])
        cv.set(50, 13, cha[4])
    else:
        # Variant 'b': Polished gleaming brass lanterns (front box lantern + rear pillar sconce)
        cv.set(52, 9, cha[7])
        cv.hline(51, 54, 10, cha[6])
        cv.rect(51, 11, 54, 13, orange[5])
        cv.set(52, 12, white[6])
        cv.set(51, 11, cha[7])
        cv.set(54, 11, cha[6])
        cv.hline(51, 54, 14, cha[7])
        cv.vline(52, 15, 16, cha[5])
        # Rear brass undertaker's sconce lantern at x=7..8, y=10..13
        cv.set(8, 10, cha[7])
        cv.rect(7, 11, 8, 12, orange[5])
        cv.set(7, 11, white[6])
        cv.set(8, 13, cha[6])

    # 8. Curved Splash-Board Apron & Horizontal Draft-Horse Shafts on Right (+x)
    _draw_curved_dash_and_shafts_right(
        cv,
        R,
        dash_top=out_n,
        dash_face=sill_hi,
        dash_out=out_side,
        foot_top=roof_top_mid,
        foot_side=sill_mid,
        shaft_hi=pillar_hi,
        shaft_sh=out_side,
        metal_tip=metal_acc,
    )

    # 9. Tall Spoked Victorian Carriage Wheels (Rear 11x11 at cx=19,cy=23; Front 9x9 at cx=60,cy=24 -> both touch y=28!)
    _draw_spoked_wheel_11(
        cv,
        19,
        23,
        R,
        felloe_hi=wheel_felloe_hi,
        felloe_mid=wheel_felloe_mid,
        spoke_hi=wheel_spoke_hi,
        spoke_sh=wheel_spoke_sh,
        hub_hi=hub_hi,
        hub_sh=hub_sh,
    )
    _draw_spoked_wheel_9(
        cv,
        60,
        24,
        R,
        felloe_hi=wheel_felloe_hi,
        felloe_mid=wheel_felloe_mid,
        spoke_hi=wheel_spoke_hi,
        spoke_sh=wheel_spoke_sh,
        hub_hi=hub_hi,
        hub_sh=hub_sh,
    )

    return cv.im


def draw_noble_coach(variant: str = "a") -> Image.Image:
    """Draw 80x32 (5x2 tiles) Aristocratic Victorian Brougham / Baron's Coach facing right (+x).

    Variants:
      - 'a': Aristocratic Victorian brougham / vampire baron's carriage facing right,
             deep crimson lacquer panels with gold crest on door, dark curved roof
             with generous sunlit flat 3/4 top plane & luggage rail, glowing amber
             carriage lanterns, spoked wheels.
      - 'b': Dark slate-violet manor estate coach with silver-trimmed windows,
             curtained interior, strapped leather trunk on rear rack.
    """
    if variant not in ("a", "b"):
        raise ValueError(f"Unsupported noble_coach variant {variant!r}; expected 'a' or 'b'")

    R = _get_ramps()
    cv = Canvas(80, 32)

    kuro = R["kuro"]
    steel = R["steel"]
    kawara = R["kawara"]
    cw = R["coolwhite"]
    white = R["white"]
    glass = R["glass"]
    wood = R["wood"]
    rooftile = R["rooftile"]
    navy = R["navy"]
    tile = R["tile"]
    red = R["red"]
    maple = R["maple"]
    pink = R["pink"]
    orange = R["orange"]
    cha = R["cha"]

    if variant == "a":
        # Vampire Baron's Deep Crimson Lacquer Brougham + Gilded Gold Crest & Trim
        roof_out = kuro[2]          # dark leather roof sel-out (#2a313d)
        roof_eave = kuro[6]         # moonlit roof leather drip molding (#929aa7)
        roof_hi = kuro[5]           # sunlit/moonlit 3/4 top crown (#6f7784)
        roof_mid = kuro[4]          # main flat 3/4 roof plane (#545c68)
        roof_low = kuro[3]          # (#3d4451)
        roof_seam = kuro[2]         # stitched coach-leather seam (#2a313d)
        rail_hi = cha[7]            # gilded brass luggage rail (#e8c890)
        rail_mid = cha[5]           # (#b47a4c)
        upper_qtr_hi = kuro[3]      # upper blind leather quarter
        upper_qtr_mid = kuro[2]
        upper_qtr_sh = kuro[1]
        win_trim = cha[6]           # gilded gold window molding
        belt_gold = cha[7]          # bright gold waist molding
        panel_hi = red[3]           # blood-crimson upper lacquer roll (#b1436b)
        panel_mid = red[2]          # rich royal crimson lacquer (#8b2753)
        panel_low = maple[2]        # deep claret lower belly (#6f1743)
        panel_out = maple[1]        # dark crimson sel-out (#4c1032)
        hammer_hi = red[3]          # crimson velvet coachman's hammercloth
        hammer_mid = maple[2]
        hammer_trim = cha[6]        # gold fringe on hammercloth
        wheel_felloe_hi = red[3]
        wheel_felloe_mid = maple[2]
        wheel_spoke_hi = cha[6]
        wheel_spoke_sh = red[2]
        hub_hi = orange[5]
        hub_sh = cha[5]
        metal_acc = cha[6]
    else:
        # Dark Slate-Violet Manor Estate Coach + Antique Silver Trim & Strapped Trunk
        roof_out = kawara[2]        # slate-indigo sel-out (#394559)
        roof_eave = cw[4]           # gleaming silver roof cornice (#dae2ef)
        roof_hi = rooftile[5]       # sunlit slate-violet 3/4 roof crown (#a8afbb)
        roof_mid = rooftile[4]      # main flat 3/4 roof plane (#898d9b)
        roof_low = rooftile[3]      # (#646775)
        roof_seam = rooftile[2]     # (#4c4d5c)
        rail_hi = cw[5]             # antique silver roof luggage rail (#eaf2fc)
        rail_mid = steel[4]
        upper_qtr_hi = rooftile[2]
        upper_qtr_mid = rooftile[1]
        upper_qtr_sh = rooftile[0]
        win_trim = cw[4]            # silver-trimmed windows
        belt_gold = cw[5]           # silver waist molding
        panel_hi = navy[4]          # sunlit slate-violet lacquer roll (#5a68a8)
        panel_mid = navy[3]         # deep slate-violet estate body (#3a468c)
        panel_low = navy[2]         # (#262e6c)
        panel_out = navy[1]         # midnight indigo sel-out (#181c4c)
        hammer_hi = navy[4]         # slate-violet pleated hammercloth
        hammer_mid = navy[2]
        hammer_trim = cw[4]         # silver fringe
        wheel_felloe_hi = navy[4]
        wheel_felloe_mid = tile[2]
        wheel_spoke_hi = steel[5]
        wheel_spoke_sh = navy[2]
        hub_hi = cw[5]
        hub_sh = steel[4]
        metal_acc = cw[4]

    # 1. Grounded Prussian-Ink Contact Shadow (y=27..30)
    _draw_carriage_contact_shadow(cv, 19, 61, R)

    # 2. Rear Rack / Strapped Leather Trunk on Left (x=5..15)
    if variant == "b":
        # Strapped saddle-leather steamer trunk resting on rear wrought-iron rack (x=5..14, y=13..21)
        cv.hline(6, 14, 13, wood[2])
        cv.hline(6, 14, 14, cha[6])         # sunlit 3/4 top lid of leather trunk
        cv.hline(5, 14, 15, cha[5])
        cv.rect(5, 16, 14, 20, cha[4])
        cv.hline(5, 14, 16, cha[5])
        cv.hline(5, 14, 20, cha[2])
        cv.vline(5, 15, 20, wood[2])
        cv.vline(14, 14, 20, wood[2])
        # Twin vertical leather straps + gleaming silver buckles at x=8 and x=12
        for sx in (8, 12):
            cv.vline(sx, 14, 20, wood[1])
            cv.set(sx, 17, cw[5])
        cv.hline(5, 15, 21, steel[5])
        cv.hline(7, 15, 22, steel[2])
    else:
        # Variant 'a': Graceful Victorian wrought-iron C-spring scroll, folded rack & ruby tail lamp
        cv.hline(8, 14, 20, steel[4])
        cv.hline(9, 15, 21, kuro[2])
        cv.set(10, 18, cha[6])
        cv.set(11, 19, cha[5])
        cv.set(12, 19, steel[3])
        cv.set(13, 14, red[5])
        cv.set(14, 14, orange[4])
        cv.set(14, 15, cha[5])

    # 3. Dark Curved Roof with Generous Sunlit Flat 3/4 Top Plane & Open 3D Luggage Rail (x=16..51, y=3..10)
    # Generous 7px-tall Flat Horizontal 3/4 Roof Deck (y=4..10 -> 27% of vehicle height!)
    cv.hline(18, 49, 4, roof_out)           # 0-deg horizontal north roof edge
    cv.set(17, 5, roof_out)
    cv.set(50, 5, roof_out)
    cv.hline(18, 49, 5, roof_hi)
    cv.hline(16, 51, 6, roof_hi)
    cv.hline(16, 51, 7, roof_mid)
    cv.hline(18, 49, 7, roof_seam)          # horizontal coach-leather stitched seam
    cv.hline(16, 51, 8, roof_mid)
    cv.hline(16, 51, 9, roof_low)
    # Strictly 0-degree horizontal south roof drip-molding eave (y=10)
    cv.hline(16, 51, 10, roof_eave)

    # Open 3D Wrought-Iron / Gilded Luggage Gallery Rail perched on the Rear-Center 3/4 Roof Deck (x=19..38)
    # North rail bar at y=3 with open stanchion gaps at y=4, plus matching 3/4 south rail bar on roof at y=8!
    for rx in range(19, 39):
        if (rx - 19) % 2 == 0 or rx in (19, 38):
            cv.set(rx, 3, rail_hi)
        else:
            cv.set(rx, 3, rail_mid)
    for post_x in (19, 25, 32, 38):
        cv.set(post_x, 4, rail_mid)         # north stanchion post
        cv.set(post_x, 9, rail_mid)         # south stanchion post on 3/4 roof!
    cv.hline(19, 38, 8, rail_hi)            # near (south) horizontal luggage rail bar across 3/4 roof
    cv.vline(19, 4, 8, rail_mid)            # left transverse rail end
    cv.vline(38, 4, 8, rail_mid)            # right transverse rail end

    # 4. Aristocratic Enclosed Brougham Upper Cabin (x=15..51, y=11..16)
    # Blind padded rear quarter (x=15..26) with iconic Victorian S-scroll Landau Iron!
    cv.rect(15, 11, 26, 16, upper_qtr_mid)
    cv.vline(15, 12, 16, roof_out)
    cv.hline(16, 26, 11, upper_qtr_sh)
    cv.hline(16, 26, 15, upper_qtr_hi)
    cv.set(18, 12, metal_acc)
    cv.set(19, 12, rail_hi)
    cv.set(20, 13, rail_hi)
    cv.set(21, 14, rail_hi)
    cv.set(22, 15, rail_hi)
    cv.set(23, 15, metal_acc)

    # Central Noble Door Window (x=28..38, y=12..16) & Front Coupe Window (x=41..49, y=12..16)
    cv.rect(27, 11, 51, 16, upper_qtr_mid)
    for wx0, wx1 in ((28, 38), (41, 49)):
        cv.rect(wx0 - 1, 11, wx1 + 1, 16, win_trim)
        cv.rect(wx0, 12, wx1, 15, glass[1])
        if variant == "a":
            cv.hline(wx0, wx1, 12, glass[2])
            cv.set(wx0 + 1, 13, glass[5])
            cv.set(wx0 + 2, 13, glass[4])
            cv.set(wx0 + 1, 14, glass[4])
            cv.hline(wx0 + 1, wx0 + 4, 15, red[2])
            cv.set(wx0 + 2, 14, red[3])
        else:
            # Variant 'b': Curtained interior! Gathered pleated silk curtains on left & right of each window
            mid = (wx0 + wx1) // 2
            cv.hline(wx0, wx1, 12, rooftile[5])
            cv.hline(wx0, mid - 1, 13, rooftile[4])
            cv.hline(mid + 1, wx1, 13, rooftile[4])
            cv.hline(wx0, wx0 + 2, 14, pink[4])
            cv.hline(wx1 - 2, wx1, 14, pink[4])
            cv.set(wx0 + 1, 15, cw[5])
            cv.set(wx1 - 1, 15, cw[5])
            cv.set(mid, 14, glass[4])

    cv.vline(27, 11, 16, upper_qtr_hi)
    cv.vline(39, 11, 16, upper_qtr_hi)
    cv.vline(40, 11, 16, upper_qtr_sh)
    cv.vline(51, 11, 16, roof_out)

    # 5. Strictly 0-Degree Horizontal Waist Beltline & Lacquered Lower Brougham Belly (x=15..51, y=17..23)
    cv.hline(15, 51, 17, belt_gold)
    cv.rect(16, 18, 50, 22, panel_mid)
    cv.hline(16, 50, 18, panel_hi)
    cv.hline(17, 49, 21, panel_low)
    cv.hline(19, 47, 22, panel_low)
    cv.hline(20, 47, 23, panel_out)
    cv.set(17, 21, panel_out)
    cv.set(18, 22, panel_out)
    cv.set(19, 22, panel_out)
    cv.set(48, 22, panel_out)
    cv.set(49, 22, panel_out)
    cv.set(50, 21, panel_out)

    # Central Noble Door Shutlines (x=27 & x=39, y=18..22) + Folding Entry Step (x=32..35, y=24..25)
    cv.vline(27, 18, 22, panel_out)
    cv.vline(39, 18, 22, panel_out)
    cv.set(37, 18, rail_hi)
    cv.vline(32, 24, 25, steel[3])
    cv.vline(35, 24, 25, steel[3])
    cv.hline(32, 35, 25, steel[5])

    if variant == "a":
        # Gilded Gold Vampire Baron's Crest / Coat-of-Arms centered on crimson door (x=31..35, y=19..21)
        cv.hline(32, 34, 19, cha[7])
        cv.set(31, 20, cha[6])
        cv.set(35, 20, cha[6])
        cv.set(32, 20, orange[5])
        cv.set(33, 20, red[4])
        cv.set(34, 20, orange[5])
        cv.hline(32, 34, 21, orange[4])
        cv.hline(19, 25, 20, cha[5])
        cv.hline(41, 48, 20, cha[5])
    else:
        # Silver Estate Monogram Crest & Pinstripe on dark slate-violet door
        cv.hline(32, 34, 19, cw[5])
        cv.set(31, 20, steel[5])
        cv.set(35, 20, steel[5])
        cv.hline(32, 34, 20, cw[4])
        cv.set(33, 21, cw[5])
        cv.hline(19, 25, 20, steel[4])
        cv.hline(41, 48, 20, steel[4])

    # 6. Glowing Carriage Lantern, Draped Coachman's Hammercloth Box & Swan-Neck Perch on Right (x=51..66)
    cv.vline(54, 7, 10, roof_out)
    cv.hline(55, 62, 9, hammer_hi)
    cv.hline(55, 62, 10, hammer_mid)
    cv.rect(54, 11, 62, 15, hammer_mid)
    cv.hline(55, 61, 11, hammer_hi)
    cv.hline(55, 61, 12, hammer_hi)
    for fx in range(54, 63, 2):
        cv.set(fx, 15, hammer_trim)
        cv.set(min(62, fx + 1), 16, hammer_trim)

    # Cut-under iron swan-neck arch & front elliptic spring (x=52..65, y=17..19)
    cv.hline(52, 55, 17, steel[3])
    cv.hline(55, 65, 18, steel[4])
    cv.vline(61, 18, 19, steel[2])

    # Tall Carriage Lantern mounted beside front pillar (x=51..54, y=8..16)
    if variant == "a":
        cv.set(52, 8, cha[7])
        cv.hline(51, 54, 9, cha[6])
        cv.rect(51, 10, 54, 13, orange[4])
        cv.rect(52, 11, 53, 12, white[6])
        cv.set(53, 11, orange[5])
        cv.hline(51, 54, 14, cha[6])
        cv.vline(52, 15, 16, cha[5])
        cv.set(50, 11, orange[4])
        cv.set(50, 12, orange[3])
    else:
        cv.set(52, 8, cw[5])
        cv.hline(51, 54, 9, steel[6])
        cv.rect(51, 10, 54, 13, orange[4])
        cv.set(52, 11, white[6])
        cv.set(53, 12, orange[5])
        cv.hline(51, 54, 14, cw[4])
        cv.vline(52, 15, 16, steel[4])

    # 7. Curved Splash-Board Apron & Horizontal Draft-Horse Shafts on Right (+x)
    _draw_curved_dash_and_shafts_right(
        cv,
        R,
        dash_top=roof_out,
        dash_face=belt_gold,
        dash_out=roof_out,
        foot_top=roof_mid,
        foot_side=kuro[2],
        shaft_hi=panel_hi,
        shaft_sh=panel_out,
        metal_tip=rail_hi,
    )

    # 8. Spoked Victorian Brougham Wheels (Rear 11x11 at cx=19,cy=23; Front 9x9 at cx=61,cy=24 -> both touch y=28!)
    _draw_spoked_wheel_11(
        cv,
        19,
        23,
        R,
        felloe_hi=wheel_felloe_hi,
        felloe_mid=wheel_felloe_mid,
        spoke_hi=wheel_spoke_hi,
        spoke_sh=wheel_spoke_sh,
        hub_hi=hub_hi,
        hub_sh=hub_sh,
    )
    _draw_spoked_wheel_9(
        cv,
        61,
        24,
        R,
        felloe_hi=wheel_felloe_hi,
        felloe_mid=wheel_felloe_mid,
        spoke_hi=wheel_spoke_hi,
        spoke_sh=wheel_spoke_sh,
        hub_hi=hub_hi,
        hub_sh=hub_sh,
    )

    return cv.im


def build_gothic_drive_preview_1x() -> Image.Image:
    """Arrange all 4 Gothic Manor carriage variants on a 100% locked moonlit cobblestone manor drive."""
    R = _get_ramps()
    pavement = R["pavement"]
    stone = R["stone"]
    flagstone = R["flagstone"]
    asphalt = R["asphalt"]
    tarmac = R["tarmac"]
    steel = R["steel"]
    kuro = R["kuro"]

    # 2x2 grid of 80x32 carriages on 208x96 (13x6 tiles -> 832x384 at 4x) moonlit manor court
    w, h = 208, 96
    cv = Canvas(w, h)

    # North wrought-iron & cut-stone manor terrace curb (y=0..10)
    cv.rect(0, 0, w - 1, 7, stone[2])
    for x in range(0, w, 16):
        cv.vline(x, 0, 7, stone[1])
        cv.hline(x + 1, min(w - 1, x + 14), 1, stone[3])
    cv.hline(0, w - 1, 0, kuro[2])
    for x in range(4, w, 8):
        cv.vline(x, 0, 2, steel[2])
    cv.hline(0, w - 1, 8, pavement[4])      # moonlit granite curb edge
    cv.hline(0, w - 1, 9, pavement[1])      # vertical curb drop
    cv.hline(0, w - 1, 10, asphalt[0])      # deep gutter shadow

    # Moonlit Victorian cobblestone carriage drive (y=11..91)
    for y in range(11, 92):
        row_base = tarmac[1] if (y % 3 != 0) else asphalt[2]
        cv.hline(0, w - 1, y, row_base)
        offset = 4 if ((y // 3) % 2 == 1) else 0
        if y % 3 == 0:
            for x in range(offset, w, 8):
                cv.set(x, y, asphalt[0])
        else:
            for x in range(offset, w, 8):
                cv.set(x, y, asphalt[1])
                if x + 2 < w and y % 3 == 1:
                    cv.set(x + 2, y, flagstone[2])

    # Central stone drainage sett divider between Hearse lane and Noble Coach lane (y=50..52)
    cv.hline(0, w - 1, 50, pavement[1])
    cv.hline(0, w - 1, 51, stone[3])
    for x in range(0, w, 12):
        cv.set(x, 51, pavement[1])
    cv.hline(0, w - 1, 52, asphalt[0])

    # South granite curb (y=92..95)
    cv.hline(0, w - 1, 92, pavement[4])
    cv.rect(0, 93, w - 1, 95, stone[2])

    court = cv.im
    # Top row (y=14): Black Hearse variants a & b
    court.alpha_composite(draw_black_hearse("a"), (16, 14))
    court.alpha_composite(draw_black_hearse("b"), (112, 14))

    # Bottom row (y=55): Noble Coach variants a & b
    court.alpha_composite(draw_noble_coach("a"), (16, 55))
    court.alpha_composite(draw_noble_coach("b"), (112, 55))

    return court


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

    variants = [
        ("pieces/gm-veh-black-hearse-a.png", draw_black_hearse("a")),
        ("pieces/gm-veh-black-hearse-b.png", draw_black_hearse("b")),
        ("pieces/gm-veh-noble-coach-a.png", draw_noble_coach("a")),
        ("pieces/gm-veh-noble-coach-b.png", draw_noble_coach("b")),
    ]

    print("=== Gothic Manor Canonical 1x Pieces Verification ===")
    for rel_name, img in variants:
        assert img.size == (80, 32), f"Expected (80, 32) for {rel_name}, got {img.size}"
        out_path = out_dir / rel_name
        img.save(out_path)
        rep = verify_sprite(
            out_path,
            allowed_rgb,
            forbid_pure_black=True,
            urban_class="truck-side",
            check_craft=True,
        )
        print(_format_report(rel_name, rep))
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            raise SystemExit(f"Verification failed for {rel_name}: {rep.errors}")

    preview_1x = build_gothic_drive_preview_1x()
    preview_4x_path = out_dir / "preview_gm_b1_4x.png"
    preview_1x.resize(
        (preview_1x.width * 4, preview_1x.height * 4),
        Image.Resampling.NEAREST,
    ).save(preview_4x_path)

    print("\n=== 4x Preview Sheet Verification ===")
    rep4 = verify_sprite(preview_4x_path, allowed_rgb, forbid_pure_black=True)
    print(_format_report("preview_gm_b1_4x.png", rep4))
    if not rep4.ok or rep4.palette_violations or rep4.alpha_violations or rep4.pure_black_pixels:
        raise SystemExit(f"Verification failed for preview_gm_b1_4x.png: {rep4.errors}")


if __name__ == "__main__":
    main()
