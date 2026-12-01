#!/usr/bin/env python3
"""Worker W02 — 10 Tile-Modular Building Roof Sheets + 6 Monumental Roof Caps for `beodeul-ogv2-v7`.

Outputs 16 pieces into `tiledata/beodeul-ogv2-v7/modular/`:
  Roofs (`6x3` tiles = `96x48`px, 1f):
    - bd-v7-roof-thatch-straw
    - bd-v7-roof-terracotta-tile
    - bd-v7-roof-slate-bluegrey
    - bd-v7-roof-snow-heavy
    - bd-v7-roof-cobalt-academy
    - bd-v7-roof-verdigris-atelier
    - bd-v7-roof-gothic-obsidian
    - bd-v7-roof-golden-gilded
    - bd-v7-roof-mossy-ruin-slab
    - bd-v7-roof-glass-vault
  Caps (`bd-v7-cap-*`):
    - bd-v7-cap-dome-lapis        (4x3 = 64x48px, 1f)
    - bd-v7-cap-dome-marble       (4x3 = 64x48px, 1f)
    - bd-v7-cap-spire-gothic      (2x4 = 32x64px, 1f)
    - bd-v7-cap-turret-slate      (2x3 = 32x48px, 1f)
    - bd-v7-cap-turret-terracotta (2x3 = 32x48px, 1f)
    - bd-v7-cap-belfry-arch       (2x3 = 32x48px, 8f)
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import math
import sys
from pathlib import Path

WORKERS_DIR = Path(__file__).resolve().parent
if str(WORKERS_DIR) not in sys.path:
    sys.path.insert(0, str(WORKERS_DIR))

from ogv2_craft_v7 import (  # noqa: E402
    Canvas,
    Color,
    ROOT,
    TRANSPARENT,
    hash2d,
    rc,
    save_v7_piece,
)

CONTRACT_PATH = WORKERS_DIR.parent / "modular_contract.json"


# ==============================================================================
# Part 1: 10 Tile-Modular Building Roof Sheets (`96x48`px = `6x3` tiles)
# ==============================================================================


@dataclass(frozen=True)
class RoofSpec:
    roof_id: str
    seed: int
    mode: str  # rect | scallop | barrel | thatch | standing | pointed | gold | slab | snow | glass
    # 8-step slope ramp: [0]=contour, [1]=deep, [2]=dark, [3]=mid_dark, [4]=mid, [5]=light, [6]=hi, [7]=spec
    slope: tuple[Color, Color, Color, Color, Color, Color, Color, Color]
    # 5-step secondary variation ramp: [0]=dark, [1]=mid_dark, [2]=mid, [3]=light, [4]=hi
    alt: tuple[Color, Color, Color, Color, Color]
    # 6-step ridge/verge/eave trim: [0]=contour, [1]=deep, [2]=dark, [3]=mid, [4]=light, [5]=hi
    trim: tuple[Color, Color, Color, Color, Color, Color]
    # 6-step gable bargeboard/tie-beam frame: [0]=contour, [1]=deep, [2]=dark, [3]=mid, [4]=light, [5]=hi
    barge: tuple[Color, Color, Color, Color, Color, Color]
    # 6-step gable tympanum infill: [0]=contour, [1]=cast_shadow, [2]=mortar, [3]=base, [4]=light, [5]=hi
    wall: tuple[Color, Color, Color, Color, Color, Color]
    gable_kind: str  # timber | stone | cream_arch | lancet | sanctuary |atelier | ruin | glass


def build_roof_specs() -> dict[str, RoofSpec]:
    specs = [
        RoofSpec(
            roof_id="thatch-straw",
            seed=101,
            mode="thatch",
            slope=(
                rc("darkwood", 0),
                rc("wood", 1),
                rc("straw", 0),
                rc("straw", 1),
                rc("straw", 2),
                rc("straw", 3),
                rc("straw", 4),
                rc("straw", 5),
            ),
            alt=(
                rc("cedar", 1),
                rc("cedar", 2),
                rc("cedar", 3),
                rc("cedar", 4),
                rc("straw", 5),
            ),
            trim=(
                rc("darkwood", 0),
                rc("wood", 1),
                rc("straw", 1),
                rc("straw", 2),
                rc("straw", 4),
                rc("straw", 5),
            ),
            barge=(
                rc("darkwood", 0),
                rc("darkwood", 2),
                rc("wood", 2),
                rc("wood", 3),
                rc("wood", 5),
                rc("cedar", 5),
            ),
            wall=(
                rc("darkwood", 1),
                rc("cream", 1),
                rc("cream", 2),
                rc("cream", 3),
                rc("cream", 4),
                rc("cream", 5),
            ),
            gable_kind="timber",
        ),
        RoofSpec(
            roof_id="terracotta-tile",
            seed=202,
            mode="barrel",
            slope=(
                rc("brick", 0),
                rc("brick", 1),
                rc("aka", 2),
                rc("brick", 3),
                rc("rooftile", 3),
                rc("brick", 5),
                rc("rooftile", 4),
                rc("rooftile", 5),
            ),
            alt=(
                rc("aka", 2),
                rc("aka", 3),
                rc("aka", 4),
                rc("aka", 5),
                rc("aka", 6),
            ),
            trim=(
                rc("brick", 0),
                rc("brick", 2),
                rc("aka", 3),
                rc("rooftile", 3),
                rc("rooftile", 5),
                rc("aka", 7),
            ),
            barge=(
                rc("stone", 0),
                rc("stone", 2),
                rc("cream", 2),
                rc("cream", 3),
                rc("cream", 5),
                rc("cream", 6),
            ),
            wall=(
                rc("stone", 1),
                rc("cream", 1),
                rc("cream", 2),
                rc("cream", 4),
                rc("cream", 5),
                rc("cream", 6),
            ),
            gable_kind="cream_arch",
        ),
        RoofSpec(
            roof_id="slate-bluegrey",
            seed=303,
            mode="rect",
            slope=(
                rc("kuro", 0),
                rc("kawara", 1),
                rc("kawara", 2),
                rc("kawara", 3),
                rc("kawara", 4),
                rc("kawara", 5),
                rc("kawara", 6),
                rc("kawara", 7),
            ),
            alt=(
                rc("tile", 1),
                rc("tile", 2),
                rc("tile", 3),
                rc("tile", 4),
                rc("tile", 5),
            ),
            trim=(
                rc("kuro", 0),
                rc("stone", 1),
                rc("stone", 2),
                rc("stone", 3),
                rc("stone", 5),
                rc("stone", 6),
            ),
            barge=(
                rc("kuro", 0),
                rc("stone", 1),
                rc("stone", 2),
                rc("stone", 3),
                rc("stone", 5),
                rc("stone", 6),
            ),
            wall=(
                rc("stone", 0),
                rc("stone", 1),
                rc("stone", 2),
                rc("stone", 3),
                rc("stone", 4),
                rc("stone", 5),
            ),
            gable_kind="stone",
        ),
        RoofSpec(
            roof_id="snow-heavy",
            seed=404,
            mode="snow",
            slope=(
                rc("darkwood", 0),
                rc("cedar", 1),
                rc("cedar", 2),
                rc("coolwhite", 2),
                rc("coolwhite", 3),
                rc("coolwhite", 4),
                rc("coolwhite", 5),
                rc("white", 6),
            ),
            alt=(
                rc("tile", 2),
                rc("coolwhite", 2),
                rc("coolwhite", 4),
                rc("white", 5),
                rc("white", 6),
            ),
            trim=(
                rc("darkwood", 0),
                rc("coolwhite", 1),
                rc("coolwhite", 2),
                rc("coolwhite", 4),
                rc("white", 5),
                rc("white", 6),
            ),
            barge=(
                rc("darkwood", 0),
                rc("darkwood", 2),
                rc("wood", 2),
                rc("wood", 3),
                rc("wood", 5),
                rc("white", 6),
            ),
            wall=(
                rc("darkwood", 1),
                rc("cream", 1),
                rc("cream", 2),
                rc("cream", 3),
                rc("cream", 4),
                rc("cream", 5),
            ),
            gable_kind="timber",
        ),
        RoofSpec(
            roof_id="cobalt-academy",
            seed=505,
            mode="scallop",
            slope=(
                rc("navy", 0),
                rc("navy", 1),
                rc("blue", 1),
                rc("blue", 2),
                rc("blue", 3),
                rc("blue", 4),
                rc("blue", 5),
                rc("glass", 6),
            ),
            alt=(
                rc("navy", 2),
                rc("navy", 3),
                rc("tile", 3),
                rc("blue", 4),
                rc("blue", 5),
            ),
            trim=(
                rc("navy", 0),
                rc("yellow", 1),
                rc("yellow", 2),
                rc("yellow", 3),
                rc("yellow", 4),
                rc("yellow", 5),
            ),
            barge=(
                rc("stone", 0),
                rc("stone", 2),
                rc("cream", 3),
                rc("yellow", 3),
                rc("yellow", 4),
                rc("yellow", 5),
            ),
            wall=(
                rc("stone", 1),
                rc("cream", 2),
                rc("cream", 3),
                rc("cream", 4),
                rc("cream", 5),
                rc("cream", 6),
            ),
            gable_kind="cream_arch",
        ),
        RoofSpec(
            roof_id="verdigris-atelier",
            seed=606,
            mode="standing",
            slope=(
                rc("midori", 0),
                rc("teal", 0),
                rc("teal", 1),
                rc("midori", 3),
                rc("teal", 2),
                rc("teal", 3),
                rc("teal", 4),
                rc("teal", 5),
            ),
            alt=(
                rc("midori", 1),
                rc("midori", 2),
                rc("midori", 4),
                rc("midori", 5),
                rc("midori", 6),
            ),
            trim=(
                rc("darkwood", 0),
                rc("wood", 2),
                rc("cedar", 2),
                rc("cedar", 3),
                rc("cedar", 5),
                rc("yellow", 4),
            ),
            barge=(
                rc("darkwood", 0),
                rc("wood", 1),
                rc("cedar", 2),
                rc("cedar", 3),
                rc("cedar", 5),
                rc("yellow", 4),
            ),
            wall=(
                rc("midori", 0),
                rc("midori", 1),
                rc("cream", 2),
                rc("cream", 3),
                rc("cream", 4),
                rc("cream", 5),
            ),
            gable_kind="atelier",
        ),
        RoofSpec(
            roof_id="gothic-obsidian",
            seed=707,
            mode="pointed",
            slope=(
                rc("kuro", 0),
                rc("ink", 0),
                rc("ink", 1),
                rc("ink", 2),
                rc("pavement", 1),
                rc("pavement", 2),
                rc("pavement", 3),
                rc("pavement", 4),
            ),
            alt=(
                rc("kuro", 1),
                rc("kuro", 2),
                rc("pink", 1),
                rc("pavement", 2),
                rc("stone", 3),
            ),
            trim=(
                rc("kuro", 0),
                rc("ink", 1),
                rc("pavement", 1),
                rc("pavement", 2),
                rc("pavement", 4),
                rc("pavement", 5),
            ),
            barge=(
                rc("kuro", 0),
                rc("pavement", 0),
                rc("pavement", 1),
                rc("pavement", 2),
                rc("pavement", 4),
                rc("pavement", 5),
            ),
            wall=(
                rc("ink", 0),
                rc("pavement", 0),
                rc("pavement", 1),
                rc("pavement", 2),
                rc("pavement", 3),
                rc("pavement", 4),
            ),
            gable_kind="lancet",
        ),
        RoofSpec(
            roof_id="golden-gilded",
            seed=808,
            mode="gold",
            slope=(
                rc("wood", 0),
                rc("yellow", 0),
                rc("yellow", 1),
                rc("orange", 2),
                rc("yellow", 2),
                rc("yellow", 3),
                rc("yellow", 4),
                rc("yellow", 5),
            ),
            alt=(
                rc("orange", 1),
                rc("rooftile", 4),
                rc("orange", 4),
                rc("rooftile", 5),
                rc("cream", 6),
            ),
            trim=(
                rc("wood", 0),
                rc("yellow", 1),
                rc("yellow", 2),
                rc("yellow", 3),
                rc("yellow", 5),
                rc("cream", 6),
            ),
            barge=(
                rc("stone", 0),
                rc("cream", 2),
                rc("yellow", 2),
                rc("yellow", 3),
                rc("yellow", 5),
                rc("white", 6),
            ),
            wall=(
                rc("stone", 1),
                rc("white", 2),
                rc("white", 3),
                rc("white", 4),
                rc("white", 5),
                rc("white", 6),
            ),
            gable_kind="sanctuary",
        ),
        RoofSpec(
            roof_id="mossy-ruin-slab",
            seed=909,
            mode="slab",
            slope=(
                rc("flagstone", 0),
                rc("flagstone", 1),
                rc("flagstone", 2),
                rc("stone", 2),
                rc("flagstone", 3),
                rc("flagstone", 4),
                rc("stone", 5),
                rc("flagstone", 5),
            ),
            alt=(
                rc("moss", 1),
                rc("moss", 2),
                rc("moss", 3),
                rc("moss", 4),
                rc("foliage", 5),
            ),
            trim=(
                rc("flagstone", 0),
                rc("flagstone", 1),
                rc("flagstone", 2),
                rc("flagstone", 3),
                rc("flagstone", 4),
                rc("flagstone", 5),
            ),
            barge=(
                rc("flagstone", 0),
                rc("flagstone", 1),
                rc("flagstone", 2),
                rc("flagstone", 3),
                rc("flagstone", 4),
                rc("flagstone", 5),
            ),
            wall=(
                rc("flagstone", 0),
                rc("flagstone", 1),
                rc("flagstone", 2),
                rc("flagstone", 3),
                rc("flagstone", 4),
                rc("stone", 5),
            ),
            gable_kind="ruin",
        ),
        RoofSpec(
            roof_id="glass-vault",
            seed=1010,
            mode="glass",
            slope=(
                rc("kuro", 0),
                rc("glass", 1),
                rc("glass", 2),
                rc("teal", 2),
                rc("glass", 3),
                rc("teal", 4),
                rc("glass", 5),
                rc("glass", 6),
            ),
            alt=(
                rc("teal", 1),
                rc("teal", 2),
                rc("teal", 3),
                rc("teal", 4),
                rc("coolwhite", 5),
            ),
            trim=(
                rc("kuro", 0),
                rc("kuro", 1),
                rc("darkwood", 3),
                rc("cedar", 3),
                rc("cedar", 5),
                rc("yellow", 4),
            ),
            barge=(
                rc("kuro", 0),
                rc("kuro", 2),
                rc("cedar", 2),
                rc("cedar", 4),
                rc("yellow", 4),
                rc("coolwhite", 5),
            ),
            wall=(
                rc("kuro", 0),
                rc("glass", 1),
                rc("glass", 2),
                rc("teal", 3),
                rc("glass", 5),
                rc("coolwhite", 5),
            ),
            gable_kind="glass",
        ),
    ]
    return {s.roof_id: s for s in specs}


def slope_pixel(x: int, y: int, sp: RoofSpec, bias: int = 0) -> Color:
    """16x16-periodic 3/4 top-left-lit roof slope pixel across all 10 architectural materials."""
    ux = x % 16
    uy = y % 16
    s = sp.slope
    a = sp.alt

    def pick(idx: int, use_alt: bool = False) -> Color:
        k = max(1, min(7, idx + bias))
        if use_alt and 2 <= k <= 6:
            return a[k - 2]
        return s[k]

    if sp.mode == "thatch":
        # Two 8px thick bundled straw thatch tiers per 16px height
        tier = uy // 8
        ly = uy % 8
        stagger = 4 if tier == 1 else 0
        reed_x = (ux + stagger) % 16
        bundle = reed_x // 2
        h = hash2d(bundle, tier, sp.seed)
        rh = hash2d(ux, uy, sp.seed + 31)
        jagged = h % 2
        if ly == 7:
            return s[1] if (reed_x % 3 == 0) else (s[2] if jagged else pick(5))
        if ly == 6 and jagged == 1 and (reed_x % 2 == 0):
            return s[2]
        if reed_x % 4 == 0 and ly >= 2:
            return pick(3 + (rh % 2), use_alt=(h % 3 == 0))
        if ly <= 1:
            return pick(6 if (rh % 3 != 0) else 5, use_alt=(h % 4 == 0))
        if ly <= 4:
            return pick(5 + (1 if (rh % 4 == 0) else 0) - (1 if (rh % 5 == 0) else 0), use_alt=(h % 3 == 0))
        return pick(4 if (rh % 2 == 0) else 5, use_alt=(h % 4 == 0))

    if sp.mode == "barrel":
        # 4px-wide convex Mediterranean terracotta pantiles (4 barrel ribs per 16px) x 4px overlap steps
        rib = ux // 4
        lx = ux % 4
        course = uy // 4
        ly = uy % 4
        h = hash2d(rib, course, sp.seed)
        use_alt = (h % 3) == 0
        t_shift = ((h >> 2) % 3) - 1
        if lx == 0:
            # Deep concave pan channel between convex barrel tiles
            return s[1] if ly == 3 else pick(2 + (1 if ly == 1 else 0), use_alt)
        if ly == 3:
            # Curved barrel-mouth shadow step
            if lx in (1, 2):
                return s[1] if (h % 4 == 0) else s[2]
            return s[0]
        if lx == 1:
            # Sunlit left-top crest of convex clay barrel
            return pick(7 if ly == 1 else 6, use_alt=False) if t_shift >= 0 else pick(6, use_alt)
        if lx == 2:
            return pick(5 + (1 if ly == 0 else 0) + t_shift, use_alt)
        # lx == 3: shaded right roll of barrel tile
        return pick(3 + (1 if ly == 0 else 0), use_alt)

    if sp.mode == "standing":
        # Verdigris copper standing-seam batten panels (8px wide bays) + staggered cross-locks
        bay = ux // 8
        lx = ux % 8
        lock_y = 3 if bay == 0 else 11
        h = hash2d(bay, uy // 8, sp.seed)
        gh = hash2d(ux, uy, sp.seed + 19)
        if lx == 0:
            # Raised sunlit standing batten rib
            if uy % 4 == 1:
                return sp.trim[5]  # bronze rivet glint
            return s[7] if uy % 2 == 0 else s[6]
        if lx == 1:
            # Cast shadow immediately right of batten rib
            return s[1]
        if uy == lock_y:
            return s[6] if lx in (2, 3, 4) else s[5]
        if uy == (lock_y + 1) % 16:
            return s[1] if lx > 2 else s[2]
        # Copper sheet patina modulation
        patina = (gh % 7 == 0)
        if lx in (2, 3):
            return pick(6 if (gh % 5 == 0) else 5, use_alt=patina)
        if lx in (4, 5):
            return pick(4 + (1 if patina else 0), use_alt=(gh % 3 == 0))
        return pick(3 if lx == 7 else 4, use_alt=(gh % 4 == 0))

    if sp.mode == "pointed":
        # Steep Gothic pointed diamond/lancet obsidian scales (4px courses, 8px wide pointed scales)
        course = uy // 4
        ly = uy % 4
        stag = 4 if (course % 2 == 1) else 0
        su = (ux + stag) % 8
        si = (ux + stag) // 8
        h = hash2d(si, course, sp.seed)
        use_alt = (h % 4) == 0
        # Pointed V-tip geometry inside 8x4 diamond cell (center at su=3..4)
        dist_c = min(abs(su - 3), abs(su - 4))
        if (ly == 3 and dist_c <= 1) or (ly == 2 and dist_c in (2, 3)):
            return s[0] if dist_c == 0 else s[1]
        if su == 0 and ly <= 1:
            return s[1]
        if su in (2, 3) and ly in (0, 1):
            return pick(7 if (ly == 1 and su == 2 and h % 3 != 0) else 6, use_alt)
        if su <= 4:
            return pick(5 if ly <= 1 else 4, use_alt)
        return pick(3 if su == 7 else 4, use_alt)

    if sp.mode == "gold":
        # Overlapping gilded sanctuary scales with diagonal metallic sheen ribbon across 16x16
        course = uy // 4
        ly = uy % 4
        shift = 8 if (course % 2 == 1) else 0
        u = (ux + shift) % 16
        si, lx, sw = (0, u, 5) if u < 5 else ((1, u - 5, 6) if u < 11 else (2, u - 11, 5))
        sheen = (ux + uy) % 16
        in_sheen = sheen in (4, 5, 6)
        in_dark_band = sheen in (12, 13)
        if ly == 3:
            if lx in (0, sw - 1):
                return s[2]
            return s[1] if not in_sheen else s[3]
        if lx == 0:
            return s[2]
        if in_sheen and ly in (1, 2):
            return sp.trim[5] if sheen == 5 else s[7]
        if in_dark_band:
            return pick(4 if lx <= 2 else 3, use_alt=True)
        if lx == 1 and ly == 1:
            return s[7]
        return pick(6 if lx <= 2 else (5 if lx < sw - 1 else 4), use_alt=((si + course) % 3 == 0))

    if sp.mode == "slab":
        # Heavy megalithic 8px-tall stone slabs + organic 16x16-periodic creeping moss cushions
        course = uy // 8
        ly = uy % 8
        stag = 8 if course == 1 else 0
        u = (ux + stag) % 16
        slab_id = u // 8
        lx = u % 8
        h = hash2d(slab_id, course, sp.seed)
        ph = hash2d(ux, uy, sp.seed + 53)
        # Periodic moss clusters centered at (4, 6) and (12, 14) on the 16x16 torus
        for mx, my, mr in ((4, 7, 3), (12, 15, 3), (11, 4, 2)):
            dx = min(abs(ux - mx), 16 - abs(ux - mx))
            dy = min(abs(uy - my), 16 - abs(uy - my))
            if dx * dx + dy * dy <= mr * mr:
                top_lit = ((uy - my) % 16 > 12) or (dx <= 1 and dy <= 1)
                if dx + dy >= mr + 1:
                    return a[0]
                return a[4 if (top_lit and ph % 2 == 0) else (3 if top_lit else (2 if ph % 3 != 0 else 1))]
        if ly == 7:
            return s[0] if (lx in (0, 7) or ph % 5 == 0) else s[1]
        if lx == 0:
            return s[1] if ly > 0 else s[2]
        if ly == 0:
            return pick(6 if (lx <= 4 and ph % 4 != 0) else 5)
        # Hairline weathered stone crack on one slab
        if slab_id == 0 and course == 0 and lx == 5 and ly in (3, 4, 5):
            return s[2]
        base_k = 5 if lx <= 3 else (4 if lx <= 5 else 3)
        if (ph & 7) == 0:
            base_k += 1
        elif (ph & 7) == 1:
            base_k -= 1
        return pick(base_k + ((h % 2) - 0))

    if sp.mode == "snow":
        # Heavy alpine snow blanket over dark cedar shingles (periodic 16x16 drifts + tiny peeking shingle lip)
        # Small sheltered dark-cedar peek pocket at (ux in 9..12, uy == 7) and (ux in 1..4, uy == 15)
        if (uy == 7 and 9 <= ux <= 12) or (uy == 15 and 1 <= ux <= 4):
            return s[1] if (ux % 2 == 0) else s[2]
        if (uy == 6 and 9 <= ux <= 12) or (uy == 14 and 1 <= ux <= 4):
            return s[3]  # icy blue-grey snow lip overhang above peeking shingle
        wave = int(round(1.6 * math.sin(ux * math.pi / 8.0)))
        wy = (uy + wave) % 8
        ph = hash2d(ux, uy, sp.seed + 71)
        if wy in (0, 1):
            return s[7] if (wy == 0 or ph % 3 != 0) else a[3]
        if wy in (2, 3, 4):
            return a[3] if ((ux + uy) % 3 != 0) else s[6]
        if wy == 5:
            return s[6] if (ph % 2 == 0) else s[5]
        if wy == 6:
            return s[5]
        return s[4]

    if sp.mode == "glass":
        # 8px-wide bronze/iron conservatory ribs + 8px-tall purlins + sweeping cyan-white skylight sheen
        bx = ux % 8
        is_purlin = uy in (0, 8)
        under_purlin = uy in (1, 9)
        if bx == 0:
            return sp.trim[5] if is_purlin else sp.trim[4]
        if bx == 7:
            return sp.trim[2] if is_purlin else sp.trim[0]
        if is_purlin:
            return sp.trim[5] if bx in (2, 3) else (sp.trim[4] if bx in (1, 4) else sp.trim[2])
        if under_purlin or bx == 1:
            return s[2] if bias >= 0 else s[1]
        sweep = (ux + uy) % 16
        if sweep in (4, 5):
            return a[4] if sweep == 4 else s[7]
        if sweep in (3, 6):
            return s[6]
        if sweep in (11, 12):
            return a[3]
        return pick(5 if ((ux + uy) % 4 != 0) else 4, use_alt=((ux + uy) % 5 == 0))

    # Default `rect` (slate-bluegrey) and `scallop` (cobalt-academy)
    course = uy // 4
    ly = uy % 4
    shift = 8 if (course % 2 == 1) else 0
    u = (ux + shift) % 16
    si, lx, sw = (0, u, 5) if u < 5 else ((1, u - 5, 6) if u < 11 else (2, u - 11, 5))
    h = hash2d(si, course, sp.seed)
    use_alt = (h % 4) == 0
    t_shift = ((h >> 3) % 3) - 1
    gh = hash2d(u, uy, sp.seed + 77) % 7

    if sp.mode == "scallop":
        if ly == 3:
            if lx in (0, sw - 1):
                return s[1]
            return s[0] if lx in (1, sw - 2) else s[1]
        if lx == 0:
            return s[1] if ly <= 1 else s[2]
        if lx == sw - 1 and ly == 2:
            return pick(3 + t_shift, use_alt)
        if ly == 0:
            return pick(4 + t_shift, use_alt)
        if ly == 1:
            if lx in (1, 2):
                return pick(7 if (lx == 1 and h % 3 != 0) else 6, use_alt=False)
            return pick((5 if lx < sw - 1 else 4) + t_shift, use_alt)
        if lx == 1:
            return pick(6 + t_shift, use_alt)
        return pick((5 if gh == 0 else 4) + t_shift, use_alt)

    # `rect` chamfered slate
    if ly == 3:
        if lx == 0:
            return s[0]
        return s[1] if lx < sw - 1 else s[2]
    if lx == 0:
        return s[1] if ly == 0 else s[2]
    if ly == 0:
        return pick((4 if lx <= 1 else 3) + t_shift, use_alt)
    if ly == 1:
        if lx == 1:
            return pick((7 if h % 3 != 0 else 6), use_alt=False)
        return pick((5 if lx < sw - 1 else 4) + t_shift, use_alt)
    if lx == 1:
        return pick(5 + t_shift, use_alt)
    return pick((4 if lx < sw - 1 else 3) + t_shift, use_alt)


def wing_slope_pixel(lx_local: int, y: int, sp: RoofSpec, is_right_slope: bool) -> Color:
    """Side-pitched N-S wing slope pixel (left half lit `idx 5..6`, right half shaded `idx 2..3`)."""
    s = sp.slope
    a = sp.alt
    uy = y % 16
    py = uy // 4
    ly = uy % 4
    stag = 2 if (py % 2 == 1) else 0

    if sp.mode == "snow":
        if not is_right_slope:
            if (uy % 8 == 7) and lx_local in (2, 3):
                return s[2]
            return s[7] if lx_local >= 3 or ly <= 1 else s[6]
        if (uy % 8 == 3) and lx_local in (2, 3):
            return s[1]
        return s[4] if (ly <= 1 and lx_local <= 2) else s[3]

    if sp.mode == "glass":
        is_purlin = (uy % 8) == 0
        if is_purlin:
            return sp.trim[4] if not is_right_slope else sp.trim[2]
        if not is_right_slope:
            return a[4] if ((lx_local + uy) % 7 in (2, 3)) else (s[6] if lx_local >= 2 else s[5])
        return s[3] if ((lx_local + uy) % 6 == 0) else s[2]

    if sp.mode == "thatch":
        h = hash2d(lx_local, uy // 2, sp.seed + (83 if is_right_slope else 29))
        if uy % 8 == 7:
            return s[2] if not is_right_slope else s[1]
        if not is_right_slope:
            return s[7] if (h % 3 == 0) else (s[6] if (h % 2 == 0) else s[5])
        return s[4] if (h % 4 == 0) else (s[3] if (h % 2 == 0) else s[2])

    col_band = (lx_local + stag) // 3
    h = hash2d(col_band, py, sp.seed + (97 if is_right_slope else 41))
    use_alt = (h % 4) == 0

    def pick_w(k: int) -> Color:
        kk = max(1, min(7, k))
        if use_alt and 2 <= kk <= 6:
            return a[kk - 2]
        return s[kk]

    if ly == 3:
        return s[1] if is_right_slope else s[2]
    if ((lx_local + stag) % 4 == 0) and ly in (1, 2):
        return pick_w(2 if is_right_slope else 4)
    if not is_right_slope:
        return pick_w(6 if ly == 1 else 5)
    return pick_w(3 if ly in (0, 1) else 2)


def draw_main_ridge(cv: Canvas, sp: RoofSpec) -> None:
    """Row 0 (`y=0..15`) across `x=0..47`:
    `y=0..3` strictly transparent sky; `y=4..7` ridge cap with 2px left/right taper on col 0 / col 2.
    """
    t = sp.trim
    s = sp.slope
    for x in range(0, 48):
        # Clean 2px taper on col 0 left (`x=0..1`) and col 2 right (`x=46..47`) at top of ridge
        if x in (0, 47):
            y_top = 6
        elif x in (1, 46):
            y_top = 5
        else:
            y_top = 4

        seg = x % 8
        joint = (seg == 0)
        if sp.mode == "thatch":
            # Woven straw ridge bolster + crossed oak X-pins at seg in (2, 3, 4)
            for y in range(y_top, 8):
                if y == y_top:
                    cv.px(x, y, t[0])
                elif y == 5:
                    cv.px(x, y, sp.barge[5] if seg in (2, 4) else t[5])
                elif y == 6:
                    cv.px(x, y, sp.barge[4] if seg == 3 else t[4])
                else:
                    cv.px(x, y, sp.barge[1] if seg in (2, 4) else t[2])
            # Scalloped straw ridge apron at y=8
            if 2 <= x <= 45 and (x % 3 != 0):
                cv.px(x, 8, t[4] if (x % 2 == 0) else t[2])
        elif sp.mode == "barrel":
            # Half-round terracotta imbrex ridge tiles every 4px
            m4 = x % 4
            for y in range(y_top, 8):
                if y == y_top:
                    cv.px(x, y, t[0])
                elif y == 5:
                    cv.px(x, y, rc("cream", 5) if m4 == 0 else (t[5] if m4 in (1, 2) else t[4]))
                elif y == 6:
                    cv.px(x, y, rc("cream", 3) if m4 == 0 else (t[4] if m4 == 1 else t[3]))
                else:
                    cv.px(x, y, t[1] if m4 == 0 else s[1])
        elif sp.mode == "snow":
            # Plump snow ridge drift spanning y=4..10 (tapered at ends)
            drift_bot = 9 + ((x * 3) % 2) if 3 <= x <= 44 else 7
            for y in range(y_top, drift_bot + 1):
                if y == y_top:
                    cv.px(x, y, rc("coolwhite", 2))
                elif y <= y_top + 2:
                    cv.px(x, y, rc("white", 6) if (y == y_top + 1 or seg < 5) else rc("white", 5))
                elif y < drift_bot - 1:
                    cv.px(x, y, rc("white", 5) if ((x + y) % 3 != 0) else rc("coolwhite", 5))
                elif y == drift_bot - 1:
                    cv.px(x, y, rc("coolwhite", 3))
                else:
                    cv.px(x, y, rc("tile", 3))
        elif sp.mode in ("pointed", "scallop", "gold", "glass"):
            # Crested metallic/iron/gold ridge inside y=4..7
            crest = seg in (2, 3, 6)
            for y in range(y_top, 8):
                if y == 4 and not crest and 3 <= x <= 44:
                    # Subtle 1px filigree notch along y=4 so ridge reads as ornate cresting!
                    cv.px(x, y, TRANSPARENT)
                elif y == y_top or (y == 5 and not crest and 3 <= x <= 44):
                    cv.px(x, y, t[0] if sp.mode == "pointed" else t[2])
                elif y == 5:
                    cv.px(x, y, t[5])
                elif y == 6:
                    cv.px(x, y, t[3] if joint else t[4])
                else:
                    cv.px(x, y, s[0] if joint else t[1])
        elif sp.mode == "slab":
            # Heavy mossy megalithic ridge blocks
            m8 = x % 8
            for y in range(y_top, 8):
                if y == y_top:
                    cv.px(x, y, t[0])
                elif y == 5:
                    cv.px(x, y, sp.alt[3] if m8 in (5, 6) else (t[3] if m8 == 0 else t[5]))
                elif y == 6:
                    cv.px(x, y, sp.alt[2] if m8 == 6 else (t[2] if m8 == 0 else t[4]))
                else:
                    cv.px(x, y, t[0] if m8 == 0 else t[1])
        else:
            # Classic cut stone/bronze ridge coping (`slate-bluegrey`, `verdigris-atelier`)
            for y in range(y_top, 8):
                if y == y_top:
                    cv.px(x, y, t[0])
                elif y == 5:
                    cv.px(x, y, t[3] if joint else (t[5] if seg in (1, 2, 3, 4) else t[4]))
                elif y == 6:
                    cv.px(x, y, t[2] if joint else t[3])
                else:
                    cv.px(x, y, s[0] if joint else t[1])


def draw_verges_and_eave(cv: Canvas, sp: RoofSpec) -> None:
    """Draws left/right verges (`col 0` `x=0..3`, `col 2` `x=44..47`, `y=6..43`)
    and 100% opaque south eave overhang (`y=43..47` across `x=0..47`).
    """
    t = sp.trim
    s = sp.slope

    # 1. Left verge (`x=0..3`, lit from top-left) & Right verge (`x=44..47`, shaded)
    for y in range(6, 44):
        joint = (y % 8 == 0)
        if sp.mode == "thatch":
            jag = (y % 4 == 3)
            cv.px(0, y, t[0])
            cv.px(1, y, t[4] if jag else t[5])
            cv.px(2, y, t[3] if jag else t[4])
            cv.px(3, y, t[2])
            cv.px(44, y, t[3])
            cv.px(45, y, t[2] if jag else t[3])
            cv.px(46, y, t[1])
            cv.px(47, y, t[0])
        elif sp.mode == "snow":
            cv.px(0, y, rc("coolwhite", 1))
            cv.px(1, y, rc("white", 6))
            cv.px(2, y, rc("white", 5) if not joint else rc("coolwhite", 4))
            cv.px(3, y, rc("coolwhite", 4))
            cv.px(44, y, rc("coolwhite", 4))
            cv.px(45, y, rc("coolwhite", 3))
            cv.px(46, y, rc("coolwhite", 2))
            cv.px(47, y, sp.barge[0])
        else:
            cv.px(0, y, t[0])
            cv.px(1, y, t[3] if joint else t[5])
            cv.px(2, y, t[2] if joint else t[4])
            cv.px(3, y, t[1] if joint else t[2])
            cv.px(44, y, t[3] if joint else t[4])
            cv.px(45, y, t[2] if joint else t[3])
            cv.px(46, y, t[1])
            cv.px(47, y, t[0])

    # 2. South eave overhang (`y=43..47` across `x=0..47`, 100% opaque!)
    write_eave_strip(cv, 0, 47, 43, sp, left_end=True, right_end=True)


def write_eave_strip(
    cv: Canvas,
    x0: int,
    x1: int,
    y_eave: int,
    sp: RoofSpec,
    *,
    left_end: bool = False,
    right_end: bool = False,
) -> None:
    """5px eave strip spanning `y_eave .. y_eave+4` (for row 2: `y=43..47`)."""
    t = sp.trim
    s = sp.slope
    for x in range(x0, x1 + 1):
        ux = x % 16
        if sp.mode == "thatch":
            # Thick cut-straw bundle overhang + deep cottage eave shadow
            step = (ux % 4 == 0)
            cv.px(x, y_eave, s[2] if step else t[5])
            cv.px(x, y_eave + 1, t[4] if not step else t[3])
            cv.px(x, y_eave + 2, t[3] if (ux % 2 == 0) else t[2])
            cv.px(x, y_eave + 3, sp.barge[1])
            cv.px(x, y_eave + 4, sp.barge[0])
        elif sp.mode == "barrel":
            # Half-round barrel pantile arches over dark hollow openings + cream fascia
            m4 = ux % 4
            cv.px(x, y_eave, t[5] if m4 in (1, 2) else s[2])
            cv.px(x, y_eave + 1, t[4] if m4 in (1, 2) else s[0])
            cv.px(x, y_eave + 2, s[0] if m4 in (1, 2) else rc("cream", 4))
            cv.px(x, y_eave + 3, rc("cream", 2))
            cv.px(x, y_eave + 4, sp.barge[0])
        elif sp.mode == "snow":
            # Overhanging winter snow cornice + miniature icicle glints over dark timber fascia
            icicle = ux in (3, 7, 12)
            cv.px(x, y_eave, rc("white", 6) if (ux % 4 != 0) else rc("white", 5))
            cv.px(x, y_eave + 1, rc("coolwhite", 5) if not icicle else rc("white", 6))
            cv.px(x, y_eave + 2, rc("white", 6) if icicle else rc("coolwhite", 3))
            cv.px(x, y_eave + 3, rc("glass", 5) if icicle else sp.barge[1])
            cv.px(x, y_eave + 4, sp.barge[0])
        elif sp.mode == "slab":
            # Heavy mossy stone slab lip
            moss_drip = ux in (4, 5, 12)
            cv.px(x, y_eave, sp.alt[3] if moss_drip else s[1])
            cv.px(x, y_eave + 1, sp.alt[2] if moss_drip else t[5])
            cv.px(x, y_eave + 2, sp.alt[1] if (ux == 4) else t[3])
            cv.px(x, y_eave + 3, t[1])
            cv.px(x, y_eave + 4, t[0])
        else:
            dentil = (ux % 8) in (1, 2, 5, 6)
            cv.px(x, y_eave, s[0] if (ux % 4 == 0) else s[1])
            cv.px(x, y_eave + 1, t[5] if (ux % 8 != 0) else t[4])
            cv.px(x, y_eave + 2, t[4] if dentil else t[3])
            cv.px(x, y_eave + 3, t[1])
            cv.px(x, y_eave + 4, t[0])

    if left_end:
        for dy in range(5):
            cv.px(x0, y_eave + dy, t[0] if sp.mode != "snow" else sp.barge[0])
    if right_end:
        for dy in range(5):
            cv.px(x1, y_eave + dy, t[0] if sp.mode != "snow" else sp.barge[0])


def draw_front_gable(cv: Canvas, sp: RoofSpec) -> None:
    """Cols `3..5`, Rows `0..1` (`x=48..95, y=0..31` — `48x32`px South-Facing Front Gable Peak):
    - Row 0 (`y=0..15`): Transparent outside the gable peak + receding 3/4 N-S dormer-gable hood,
      so stamping onto `upper[eaveY-1]` sits cleanly over `row 1` without any fake horizontal ridge line!
    - Row 1 (`y=16..31`): 100% opaque! Outer wings (`x=48..50`, `x=93..95`) carry matching slope +
      5px eave strip (`y=27..31`), while `x=50..93` forms the full A-frame bargeboards, triangular
      tympanum infill, attic window/medallion, and tie-beam cornice at `y=28..31`!
    """
    b = sp.barge
    w = sp.wall
    t = sp.trim
    s = sp.slope

    # 1. Fill Row 1 (`y=16..31, x=48..95`) 100% opaque base with matching roof slope + south eave strip (`y=27..31`)
    for y in range(16, 27):
        for x in range(48, 96):
            # Offset y+16 so shingle alignment matches row 2 (`y=32..42`) seamlessly!
            cv.px(x, y, slope_pixel(x, y + 16, sp))
    write_eave_strip(cv, 48, 95, 27, sp, left_end=False, right_end=False)

    # 2. Receding 3/4 N-S Gable Roof Hood behind the A-frame bargeboards (`requireGableFront` vertical ridge!)
    # Parallel 4px hood band above the bargeboards (`y_barge - 4 .. y_barge - 1`) + central N-S ridge (`x=70..73`).
    for x in range(51, 93):
        is_left = x <= 71
        d = (71 - x) if is_left else (x - 72)
        y_barge = 4 + (d * 22 + 10) // 21
        y_hood_top = max(2, y_barge - 4)
        for y in range(y_hood_top, min(27, y_barge)):
            if x in (70, 71):
                cv.px(x, y, t[5] if x == 70 else t[4])
            elif x in (72, 73):
                cv.px(x, y, t[3] if x == 72 else t[1])
            elif y == y_hood_top:
                # Soft valley transition into main roof slope (no harsh black double-outline!)
                cv.px(x, y, rc("coolwhite", 3) if sp.mode == "snow" else (s[2] if is_left else s[1]))
            elif is_left:
                cv.px(x, y, wing_slope_pixel(x - 50, y, sp, is_right_slope=False))
            else:
                cv.px(x, y, wing_slope_pixel(x - 74, y, sp, is_right_slope=True))

    # 3. Triangular South-Facing A-Frame Bargeboards & Pediment Infill (`x=50..93`)
    # Apex at `x=71..72, y=4`; outer eave feet at `x=50` and `x=93`, `y=26`.
    for x in range(50, 94):
        is_left = x <= 71
        d = (71 - x) if is_left else (x - 72)  # 0..21
        y_barge = 4 + (d * 22 + 10) // 21  # 4 at apex -> 26 at outer feet

        # Dark upper-outer silhouette contour on bargeboard
        if y_barge - 1 >= 3:
            cv.px(x, y_barge - 1, b[0])
        if sp.mode == "snow" and d >= 2 and y_barge - 2 >= 2:
            cv.px(x, y_barge - 2, rc("white", 6) if is_left else rc("coolwhite", 5))
            cv.px(x, y_barge - 1, rc("coolwhite", 4) if is_left else rc("coolwhite", 3))

        # 3px thick sculpted bargeboard rafter: left slope brightly lit (`b[5]`), right slope shaded (`b[3]`)!
        cv.px(x, y_barge, b[5] if is_left else b[3])
        if y_barge + 1 <= 28:
            cv.px(x, y_barge + 1, b[4] if is_left else b[2])
        if y_barge + 2 <= 28:
            cv.px(x, y_barge + 2, b[1] if (d % 4 != 0) else b[0])

        # Triangular gable tympanum infill underneath (`y = y_barge + 3 .. 27`)
        y_in0 = y_barge + 3
        for y in range(y_in0, 28):
            if y == y_in0:
                # Deep under-bargeboard cast shadow
                cv.px(x, y, w[0])
                continue
            if y == y_in0 + 1:
                cv.px(x, y, w[1])
                continue

            gh = hash2d(x, y, sp.seed + 555)
            if sp.gable_kind == "glass":
                # Radial iron conservatory fanlight panes
                dx_c = x - 71.5
                dy_c = y - 27.0
                ang = math.atan2(-dy_c, dx_c)  # 0..pi
                spoke = any(abs(ang - k * math.pi / 6.0) < 0.085 for k in range(1, 6))
                ring = int(round(math.hypot(dx_c, dy_c))) in (8, 15)
                if spoke or ring:
                    cv.px(x, y, b[4] if is_left else b[2])
                else:
                    swp = (x + y) % 11
                    cv.px(x, y, w[5] if swp in (2, 3) else (w[4] if is_left else w[3]))
            elif sp.gable_kind in ("stone", "lancet", "ruin"):
                mortar = (y % 4 == 0) or ((x + (3 if (y // 4) % 2 else 0)) % 6 == 0)
                if sp.gable_kind == "ruin" and ((x + y * 2) % 13 in (0, 1)) and is_left:
                    cv.px(x, y, sp.alt[3] if (gh % 2 == 0) else sp.alt[1])
                elif mortar:
                    cv.px(x, y, w[2])
                else:
                    cv.px(x, y, w[5] if (is_left and gh % 4 == 0) else (w[4] if is_left else w[3]))
            elif sp.gable_kind == "sanctuary":
                # Fluted white marble pediment relief with gold beading
                flute = (x % 4 == 0)
                cv.px(x, y, rc("yellow", 4) if (y == 26 and x % 2 == 0) else (w[3] if flute else (w[5] if is_left else w[4])))
            else:
                # Half-timber plaster (`timber`, `cream_arch`, `atelier`)
                cv.px(x, y, w[5] if (is_left and gh % 4 == 0) else (w[4] if (gh % 5 != 0) else w[3]))

    # 4. Half-timber struts for `timber` / `atelier` gables
    if sp.gable_kind in ("timber", "atelier"):
        for x in range(54, 90):
            is_left = x <= 71
            d = (71 - x) if is_left else (x - 72)
            y_in = 4 + (d * 22 + 10) // 21 + 4
            if x in (62, 63, 80, 81):
                for y in range(max(y_in, 15), 28):
                    cv.px(x, y, b[4] if x in (62, 80) else b[2])
            if x in (71, 72):
                for y in range(max(y_in, 8), 15):
                    cv.px(x, y, b[4] if x == 71 else b[2])

    # 5. Central Attic Feature (`x=68..75, y=15..25`)
    if sp.gable_kind == "sanctuary":
        # Radiant golden sunburst medallion
        cv.disc(71.5, 20.5, 4.2, rc("yellow", 3))
        cv.disc(71.5, 20.5, 3.0, rc("yellow", 5))
        cv.px(71, 20, rc("white", 6))
        cv.px(72, 20, rc("cream", 6))
    elif sp.gable_kind != "glass":
        # Arched / lancet attic louver or glazed oculus (`x=68..75, y=15..24`)
        for y in range(15, 25):
            hw_w = 2 if y == 15 else (3 if y == 16 else 4)
            xl_w, xr_w = 72 - hw_w, 71 + hw_w
            for x in range(xl_w, xr_w + 1):
                if y == 24:
                    cv.px(x, y, b[5] if x <= 71 else b[3])
                elif x in (xl_w, xr_w) or y == 15:
                    cv.px(x, y, b[4] if x <= 71 else b[1])
                else:
                    if sp.gable_kind in ("timber", "ruin"):
                        cv.px(x, y, b[0] if (y % 2 == 0) else b[2])
                    else:
                        cv.px(x, y, rc("kuro", 0) if (x in (71, 72) and y == 20) else (rc("glass", 5) if x <= 71 else rc("glass", 2)))

    # 6. Horizontal Tie-Beam Cornice along `y=28..31` across `x=50..93`
    for x in range(50, 94):
        peg = (x % 6 == 2)
        cv.px(x, 28, rc("white", 6) if sp.mode == "snow" else (b[5] if x <= 78 else b[4]))
        cv.px(x, 29, b[4] if peg else b[3])
        cv.px(x, 30, b[1])
        cv.px(x, 31, b[0])
    cv.px(50, 28, b[0])
    cv.px(93, 28, b[0])

    # 7. Central Vertical Apex Finial (`x=70..73, y=0..5`)
    cv.px(71, 0, b[0])
    cv.px(72, 0, b[0])
    cv.px(71, 1, t[5])
    cv.px(72, 1, t[4])
    cv.px(70, 2, b[0])
    cv.px(71, 2, t[5])
    cv.px(72, 2, t[3])
    cv.px(73, 2, b[0])
    cv.px(71, 3, b[5])
    cv.px(72, 3, b[3])
    cv.px(71, 4, b[5])
    cv.px(72, 4, b[3])


def draw_wing_valley_row(cv: Canvas, sp: RoofSpec) -> None:
    """Cols `3..5`, Row `2` (`x=48..95, y=32..47` — `3x1` 100% Opaque South-Wing Valley Join & N-S Ridge!):
    - `col 3` (`x=48..63, y=32..47`): Left diagonal valley seam (`main E-W slope` meeting `left wing slope`).
    - `col 4` (`x=64..79, y=32..47`): N-S central wing ridge (`x=70..73`: left `70..71` bright, right `72..73` shaded).
    - `col 5` (`x=80..95, y=32..47`): Right diagonal valley seam (`main E-W slope` meeting `right wing slope`).
    """
    t = sp.trim
    s = sp.slope

    # --- Col 4 (`x=64..79, y=32..47`): North-South Central Wing Ridge (100% opaque, 16px periodic) ---
    for y in range(32, 48):
        ly = y - 32
        joint = (ly % 8 == 0)
        for x in range(64, 70):
            cv.px(x, y, wing_slope_pixel(x - 64, y, sp, is_right_slope=False))
        cv.px(69, y, s[2] if (ly % 4 != 3) else s[1])

        if sp.mode == "snow":
            cv.px(70, y, rc("white", 6))
            cv.px(71, y, rc("white", 6) if not joint else rc("white", 5))
            cv.px(72, y, rc("coolwhite", 4))
            cv.px(73, y, rc("coolwhite", 2))
        else:
            cv.px(70, y, t[4] if joint else t[5])
            cv.px(71, y, t[3] if joint else (t[5] if (ly % 8 in (1, 2, 3)) else t[4]))
            cv.px(72, y, t[2] if joint else t[3])
            cv.px(73, y, s[0] if joint else t[1])

        for x in range(74, 80):
            cv.px(x, y, wing_slope_pixel(x - 74, y, sp, is_right_slope=True))
        cv.px(74, y, s[1] if (ly % 4 == 3) else s[2])

    # Pre-build a temporary 16x16 main-eave reference column so upper-outer valley triangles match row 2 eave!
    ref = Canvas(16, 16)
    for y in range(0, 11):
        for x in range(16):
            ref.px(x, y, slope_pixel(x, y + 32, sp))
    write_eave_strip(ref, 0, 15, 11, sp, left_end=False, right_end=False)

    # --- Col 3 (`x=48..63, y=32..47`): Left Diagonal Valley Seam (100% opaque) ---
    for y in range(32, 48):
        ly = y - 32
        for lx in range(16):
            x = 48 + lx
            diag = (lx + ly) - 15  # <0: main E-W roof (upper-left); 0: valley channel; >0: wing left slope
            if diag < -1:
                cv.px(x, y, ref.get(lx, ly))
            elif diag == -1:
                cv.px(x, y, rc("white", 6) if sp.mode == "snow" else (t[4] if ly % 4 != 0 else t[3]))
            elif diag == 0:
                cv.px(x, y, rc("coolwhite", 2) if sp.mode == "snow" else s[0])
            elif diag == 1:
                cv.px(x, y, rc("white", 5) if sp.mode == "snow" else (t[5] if ly % 4 != 3 else t[3]))
            else:
                # Miter bottom-left corner (`lx=0..3, ly>=13`) into `col 0, row 1` left verge!
                if lx == 0 and ly >= 13:
                    cv.px(x, y, t[0] if sp.mode != "snow" else rc("coolwhite", 1))
                elif lx in (1, 2, 3) and ly >= 14:
                    if sp.mode == "snow":
                        cv.px(x, y, rc("white", 6) if lx == 1 else rc("coolwhite", 4))
                    else:
                        cv.px(x, y, t[5] if lx == 1 else (t[4] if lx == 2 else t[2]))
                else:
                    cv.px(x, y, wing_slope_pixel(lx, y, sp, is_right_slope=False))

    # --- Col 5 (`x=80..95, y=32..47`): Right Diagonal Valley Seam (100% opaque) ---
    for y in range(32, 48):
        ly = y - 32
        for lx in range(16):
            x = 80 + lx
            diag = lx - ly  # >0: main E-W roof (upper-right); 0: valley channel; <0: wing right slope
            if diag > 1:
                cv.px(x, y, ref.get(lx, ly))
            elif diag == 1:
                cv.px(x, y, rc("white", 5) if sp.mode == "snow" else (t[5] if ly % 4 != 0 else t[3]))
            elif diag == 0:
                cv.px(x, y, rc("coolwhite", 2) if sp.mode == "snow" else s[0])
            elif diag == -1:
                cv.px(x, y, rc("coolwhite", 3) if sp.mode == "snow" else t[1])
            else:
                # Miter bottom-right corner (`lx=12..15, ly>=13`) into `col 2, row 1` right verge!
                if lx == 15 and ly >= 13:
                    cv.px(x, y, t[0] if sp.mode != "snow" else sp.barge[0])
                elif lx in (12, 13, 14) and ly >= 14:
                    if sp.mode == "snow":
                        cv.px(x, y, rc("coolwhite", 4) if lx == 12 else rc("coolwhite", 2))
                    else:
                        cv.px(x, y, t[4] if lx == 12 else (t[3] if lx == 13 else t[1]))
                else:
                    cv.px(x, y, wing_slope_pixel(lx + 6, y, sp, is_right_slope=True))


def generate_modular_roof(sp: RoofSpec) -> Canvas:
    cv = Canvas(96, 48)
    # 1. Main East-West Roof Box (`cols 0..2, rows 0..2` = `x=0..47, y=0..47`)
    for y in range(8, 43):
        for x in range(0, 48):
            cv.px(x, y, slope_pixel(x, y, sp))
    draw_main_ridge(cv, sp)
    draw_verges_and_eave(cv, sp)

    # 2. South-Facing Front Gable Peak (`cols 3..5, rows 0..1` = `x=48..95, y=0..31`)
    draw_front_gable(cv, sp)

    # 3. South-Wing Valley Join & N-S Ridge (`cols 3..5, row 2` = `x=48..95, y=32..47`)
    draw_wing_valley_row(cv, sp)
    return cv


def verify_roof_layout_contract(roof_id: str, cv: Canvas) -> None:
    """Strict geometric self-check of the `6x3` (`96x48`px) modular roof contract."""
    assert (cv.w, cv.h) == (96, 48), f"{roof_id}: bad size"
    # 1. y=0..3 on cols 0..2 must be transparent sky above ridge cap
    for y in range(0, 4):
        for x in range(0, 48):
            assert cv.get(x, y)[3] == 0, f"{roof_id}: non-transparent sky at ({x},{y})"
    # 2. Left/right 2px taper at ridge top (`x=0..1, y=4` and `x=46..47, y=4`)
    assert cv.get(0, 4)[3] == 0 and cv.get(1, 4)[3] == 0, f"{roof_id}: missing col 0 left 2px taper"
    assert cv.get(46, 4)[3] == 0 and cv.get(47, 4)[3] == 0, f"{roof_id}: missing col 2 right 2px taper"
    # 3. Cols 0..2, Rows 1..2 (`x=0..47, y=16..47`) must be 100% opaque
    for y in range(16, 48):
        for x in range(0, 48):
            assert cv.get(x, y)[3] == 255, f"{roof_id}: hole in main slope/eave at ({x},{y})"
    # 4. Cols 3..5, Row 1 (`x=48..95, y=16..31`) and Row 2 (`x=48..95, y=32..47`) must be 100% opaque
    for y in range(16, 48):
        for x in range(48, 96):
            assert cv.get(x, y)[3] == 255, f"{roof_id}: hole in gable-base/valley at ({x},{y})"


# ==============================================================================
# Part 2: 6 Monumental Roof Caps (`bd-v7-cap-*`)
# ==============================================================================


def gen_cap_dome_lapis() -> Canvas:
    """`bd-v7-cap-dome-lapis` (`4x3` = `64x48`px, `1f`):
    Grand ribbed lapis-lazuli & gold-ribbed dome with lantern finial.
    """
    cv = Canvas(64, 48)
    cx = 31.5

    # 1. Golden Cupola Lantern & Finial Spire (`y=0..11`)
    cv.px(31, 0, rc("white", 6))
    cv.px(32, 0, rc("yellow", 5))
    cv.vline(31, 1, 3, rc("yellow", 5))
    cv.vline(32, 1, 3, rc("orange", 4))
    # Finial orb at y=2
    cv.hline(30, 33, 2, rc("yellow", 5))
    cv.px(33, 2, rc("orange", 3))
    # Mini cupola dome (`y=4..6, x=26..37`)
    for y in range(4, 7):
        hw = 3 + (y - 4) * 2
        xl, xr = 32 - hw, 31 + hw
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                cv.px(x, y, rc("wood", 0))
            elif x < 31:
                cv.px(x, y, rc("cream", 6) if (x == xl + 1 and y == 5) else rc("yellow", 5))
            elif x <= 33:
                cv.px(x, y, rc("yellow", 4))
            else:
                cv.px(x, y, rc("orange", 3) if x < xr - 1 else rc("yellow", 1))
    # Open gilded lantern arcade (`y=7..10, x=26..37`)
    for y in range(7, 11):
        for x in range(26, 38):
            if x in (26, 37):
                cv.px(x, y, rc("wood", 0))
            elif x in (27, 30, 33, 36):
                cv.px(x, y, rc("yellow", 5) if x <= 30 else rc("yellow", 3))
            else:
                cv.px(x, y, rc("glass", 6) if (x < 32 and y <= 8) else rc("blue", 4))
    # Gilded lantern collar ring (`y=11, x=24..39`)
    for x in range(24, 40):
        cv.px(x, 11, rc("wood", 0) if x in (24, 39) else (rc("yellow", 5) if x < 32 else rc("orange", 3)))

    # 2. Grand Ribbed Lapis-Lazuli Hemisphere (`y=12..36`, widening to `x=4..59`)
    rib_angles = (-0.92, -0.62, -0.31, 0.0, 0.31, 0.62, 0.92)
    for y in range(12, 37):
        t = (y - 12) / 24.0  # 0 at collar -> 1 at equator
        # Full spherical-arch profile with rich shoulder volume
        rx = 7.5 + 20.5 * math.sin(t * math.pi * 0.52)
        xl = max(3, int(round(cx - rx)))
        xr = min(60, int(round(cx + rx)))

        rib_xs: list[float] = [cx + rx * math.sin(a) for a in rib_angles]

        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, rx)  # -1..+1
            if x in (xl, xr):
                cv.px(x, y, rc("navy", 0))
                continue

            # Check proximity to any of the 7 curved golden meridian ribs
            min_rib_d = min(abs(x - rx_pos) for rx_pos in rib_xs)
            is_collar_band = y in (12, 24, 36)
            if min_rib_d <= 0.72 or is_collar_band:
                if nx < -0.25:
                    c_rib = rc("cream", 6) if (min_rib_d <= 0.35 and y < 24) else rc("yellow", 5)
                elif nx < 0.25:
                    c_rib = rc("yellow", 4) if y < 28 else rc("yellow", 3)
                elif nx < 0.65:
                    c_rib = rc("orange", 3)
                else:
                    c_rib = rc("yellow", 1)
                cv.px(x, y, c_rib)
                continue

            # Celestial top-left sunlit lapis glaze + star studs
            light = -nx * 0.78 + (0.45 - t * 0.55)
            h = hash2d(x, y, 1201)
            # Subtle golden star pinpoint in upper-mid gores
            if y in (18, 29) and min_rib_d > 2.4 and (x % 7 == 2) and abs(nx) < 0.65:
                cv.px(x, y, rc("yellow", 5) if nx < 0 else rc("yellow", 3))
                continue
            if light > 0.62:
                c = rc("glass", 6) if (light > 0.78 and y < 21) else rc("blue", 5)
            elif light > 0.32:
                c = rc("blue", 4) if (y % 4 != 0 or h % 3 != 0) else rc("blue", 5)
            elif light > 0.02:
                c = rc("blue", 3) if (h % 4 != 0) else rc("blue", 2)
            elif light > -0.32:
                c = rc("blue", 2) if (y % 4 != 3) else rc("navy", 2)
            elif light > -0.60:
                c = rc("navy", 2) if (h % 3 != 0) else rc("navy", 1)
            else:
                c = rc("navy", 1)
            cv.px(x, y, c)

    # 3. Cream-Marble & Gold Tambour Drum with Clerestory Windows (`y=37..47`)
    for y in range(37, 48):
        # Curved 3/4 elliptical base silhouette (`y=46..47` steps in cleanly at far left/right!)
        inset = 2 if y == 47 else (1 if y == 46 else 0)
        xl = (3 if y in (37, 38, 45) else 4) + inset
        xr = (60 if y in (37, 38, 45) else 59) - inset
        for x in range(xl, xr + 1):
            nx = (x - cx) / 28.0
            if x in (xl, xr) or (y == 47) or (y == 46 and x in (xl + 1, xr - 1)):
                cv.px(x, y, rc("stone", 0))
                continue
            if y == 37:
                cv.px(x, y, rc("yellow", 5) if nx < -0.1 else (rc("yellow", 4) if nx < 0.35 else rc("orange", 3)))
                continue
            if y == 38:
                cv.px(x, y, rc("cream", 6) if nx < 0 else (rc("cream", 4) if nx < 0.4 else rc("cream", 2)))
                continue
            if y == 39:
                cv.px(x, y, rc("stone", 2) if nx < 0.2 else rc("stone", 1))
                continue
            if y == 45:
                cv.px(x, y, rc("yellow", 5) if nx < 0 else (rc("yellow", 3) if nx < 0.4 else rc("yellow", 1)))
                continue
            if y == 46:
                cv.px(x, y, rc("cream", 5) if nx < 0 else (rc("cream", 3) if nx < 0.4 else rc("stone", 2)))
                continue

            # Drum wall (`y=40..44`) with rhythmic arched lapis clerestory windows + gold pilasters
            bx = (x - 6) % 8
            in_win = (10 <= x <= 53) and bx in (2, 3, 4) and (y >= 41 or bx == 3)
            if in_win:
                cv.px(x, y, rc("glass", 5) if (bx == 2 and nx < 0.2) else rc("navy", 1))
            elif (10 <= x <= 54) and bx == 0:
                cv.px(x, y, rc("yellow", 4) if nx < 0.1 else rc("yellow", 2))
            else:
                cv.px(x, y, rc("cream", 5) if nx < -0.15 else (rc("cream", 4) if nx < 0.30 else rc("cream", 2)))

    return cv


def gen_cap_dome_marble() -> Canvas:
    """`bd-v7-cap-dome-marble` (`4x3` = `64x48`px, `1f`):
    White marble & silver astronomical observatory slit dome with brass refractor lens.
    """
    cv = Canvas(64, 48)
    cx = 31.5

    # 1. Silver & Brass Armillary Sphere Zenith Finial (`y=1..8`)
    cv.px(31, 1, rc("white", 6))
    cv.px(32, 1, rc("steel", 5))
    cv.ring_ellipse(31.5, 4.5, 3.2, 2.6, 1.1, rc("yellow", 4))
    cv.px(29, 4, rc("yellow", 5))
    cv.px(31, 4, rc("white", 6))
    cv.px(32, 4, rc("steel", 5))
    cv.vline(31, 6, 8, rc("steel", 6))
    cv.vline(32, 6, 8, rc("steel", 3))
    cv.hline(27, 36, 8, rc("steel", 4))

    # 2. Hemispherical White-Marble & Brushed-Silver Observatory Dome with Open Shutter Slit (`y=9..36`)
    for y in range(9, 37):
        t = (y - 9) / 27.0
        rx = 5.5 + 22.5 * math.sin(t * math.pi * 0.51)
        xl = max(3, int(round(cx - rx)))
        xr = min(60, int(round(cx + rx)))

        # Curved observation shutter slot arcing down the front-right hemisphere (`nx` around +0.18..+0.44)
        slit_c = cx + rx * 0.28
        slit_hw = 1.6 + 1.8 * math.sin(t * math.pi * 0.75)
        sl_l = int(round(slit_c - slit_hw))
        sl_r = int(round(slit_c + slit_hw))

        seam_l1 = int(round(cx - rx * 0.55))
        seam_l2 = int(round(cx - rx * 0.14))
        seam_r1 = int(round(cx + rx * 0.72))

        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, rx)
            if x in (xl, xr):
                cv.px(x, y, rc("coolwhite", 0))
                continue

            # Raised silver-steel shutter rails flanking the observatory slit
            if y >= 11 and x in (sl_l - 1, sl_r + 1):
                cv.px(x, y, rc("white", 6) if x == sl_l - 1 else rc("steel", 4))
                continue
            if y >= 11 and x in (sl_l, sl_r):
                cv.px(x, y, rc("steel", 2) if x == sl_l else rc("steel", 1))
                continue
            if y >= 11 and sl_l < x < sl_r:
                # Deep observatory interior + gleaming brass telescope tube & objective lens (`y=18..25`)
                if 18 <= y <= 25 and abs(x - slit_c) <= 2.2:
                    if y in (18, 25) or abs(x - slit_c) >= 1.4:
                        cv.px(x, y, rc("yellow", 4) if x <= slit_c else rc("orange", 3))
                    else:
                        cv.px(x, y, rc("white", 6) if (x <= slit_c and y <= 21) else rc("glass", 5))
                else:
                    cv.px(x, y, rc("glass", 0) if (x + y) % 5 != 0 else rc("navy", 2))
                continue

            # Segmented marble/silver meridian & latitude panel seams
            is_seam = (x in (seam_l1, seam_l2, seam_r1)) or (y in (17, 27))
            if is_seam:
                cv.px(x, y, rc("coolwhite", 3) if nx < 0.1 else rc("coolwhite", 1))
                continue

            light = -nx * 0.76 + (0.48 - t * 0.52)
            if light > 0.56:
                c = rc("white", 6)
            elif light > 0.26:
                c = rc("white", 5) if ((x + y) % 5 != 0) else rc("coolwhite", 5)
            elif light > -0.05:
                c = rc("white", 4) if (y % 3 != 0) else rc("coolwhite", 4)
            elif light > -0.36:
                c = rc("coolwhite", 3)
            elif light > -0.64:
                c = rc("coolwhite", 2)
            else:
                c = rc("coolwhite", 1)
            cv.px(x, y, c)

    # 3. Rotating Silver Track Ring + Sanctuary White-Marble Drum (`y=37..47`)
    for y in range(37, 48):
        inset = 2 if y == 47 else (1 if y == 46 else 0)
        xl = (3 if y in (37, 38, 45) else 4) + inset
        xr = (60 if y in (37, 38, 45) else 59) - inset
        for x in range(xl, xr + 1):
            nx = (x - cx) / 28.0
            if x in (xl, xr) or y == 47 or (y == 46 and x in (xl + 1, xr - 1)):
                cv.px(x, y, rc("coolwhite", 0))
                continue
            if y == 37:
                roller = (x % 4 == 0)
                cv.px(x, y, rc("yellow", 4) if roller else (rc("steel", 6) if nx < 0.1 else rc("steel", 4)))
                continue
            if y == 38:
                cv.px(x, y, rc("steel", 2) if (x % 4 == 0) else rc("steel", 5 if nx < 0 else 3))
                continue
            if y == 39:
                cv.px(x, y, rc("coolwhite", 1))
                continue
            if y in (45, 46):
                cv.px(x, y, rc("white", 6 if y == 45 else 4) if nx < 0.15 else rc("coolwhite", 3 if y == 45 else 2))
                continue

            # Marble drum (`y=40..44`) with brass astrolabe portholes & fluted pilasters
            bx = (x - 7) % 10
            if 10 <= x <= 53 and bx in (4, 5, 6) and y in (41, 42, 43):
                if bx == 5 and y == 42:
                    cv.px(x, y, rc("glass", 5))
                else:
                    cv.px(x, y, rc("yellow", 4) if nx < 0.2 else rc("yellow", 2))
            elif bx == 0:
                cv.px(x, y, rc("coolwhite", 3) if nx < 0.1 else rc("coolwhite", 1))
            else:
                cv.px(x, y, rc("white", 6) if nx < -0.2 else (rc("white", 5) if nx < 0.25 else rc("coolwhite", 3)))

    return cv


def gen_cap_spire_gothic() -> Canvas:
    """`bd-v7-cap-spire-gothic` (`2x4` = `32x64`px, `1f`):
    Soaring dark-slate Gothic pinnacle spire with crockets & wrought-iron finial.
    """
    cv = Canvas(32, 64)

    # 1. Wrought-Iron Gothic Cross-Fleur Finial (`y=0..8`)
    cv.px(15, 0, rc("white", 6))
    cv.px(16, 0, rc("steel", 5))
    cv.vline(15, 1, 8, rc("steel", 5))
    cv.vline(16, 1, 8, rc("kuro", 2))
    # Cross-arms at y=3..4
    cv.hline(13, 18, 3, rc("steel", 6))
    cv.px(18, 3, rc("kuro", 2))
    cv.px(13, 4, rc("kuro", 0))
    cv.px(18, 4, rc("kuro", 0))
    # Iron finial orb at y=6..7
    cv.hline(14, 17, 6, rc("steel", 5))
    cv.hline(14, 17, 7, rc("kuro", 1))
    cv.hline(14, 17, 8, rc("stone", 5))

    # 2. Needle-Steep 3-Facet Octagonal Dark-Slate Spire with Carved Crockets (`y=9..45`)
    crocket_ys = {14, 19, 24, 29, 34, 39, 43}
    for y in range(9, 46):
        hw = 1 + ((y - 9) * 12) // 36  # 1 at y=9 -> 13 at y=45 (`x=3..28`)
        xl = 16 - hw
        xr = 15 + hw
        span = max(1, xr - xl)
        f1 = xl + max(1, span // 3)
        f2 = xr - max(1, span // 3)
        seam = (y % 4 == 3)

        # Projecting Gothic stone crockets along both outer hip ribs!
        if y in crocket_ys:
            cv.px(max(0, xl - 2), y - 1, rc("kuro", 0))
            cv.px(max(0, xl - 1), y - 1, rc("stone", 6))
            cv.px(max(0, xl - 1), y, rc("stone", 4))
            cv.px(min(31, xr + 2), y - 1, rc("kuro", 0))
            cv.px(min(31, xr + 1), y - 1, rc("stone", 3))
            cv.px(min(31, xr + 1), y, rc("kuro", 1))

        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 45:
                cv.px(x, y, rc("kuro", 0))
            elif x == xl + 1 and y > 12:
                cv.px(x, y, rc("pavement", 5))
            elif x == xr - 1 and y > 12:
                cv.px(x, y, rc("pavement", 2))
            elif y > 15 and x == f1:
                cv.px(x, y, rc("pavement", 4))
            elif y > 15 and x == f2:
                cv.px(x, y, rc("kuro", 2))
            else:
                if x < f1:
                    k = 4 if seam else (6 if ((x + y) % 3 != 0) else 5)
                    cv.px(x, y, rc("kawara", k))
                elif x <= f2:
                    k = 2 if seam else (4 if ((x + y) % 4 != 0) else 3)
                    cv.px(x, y, rc("pavement", k))
                else:
                    k = 0 if seam else (2 if ((x + y) % 3 == 0) else 1)
                    cv.px(x, y, rc("ink", min(2, k)))

    # Slender Gothic lucarne gablet vent on front spire face (`x=13..18, y=32..43`)
    for y in range(32, 44):
        hw_l = 1 if y <= 33 else (2 if y <= 35 else 3)
        for x in range(16 - hw_l, 15 + hw_l + 1):
            if x in (16 - hw_l, 15 + hw_l) or y == 32:
                cv.px(x, y, rc("stone", 5) if x <= 15 else rc("stone", 2))
            elif y >= 42:
                cv.px(x, y, rc("stone", 4 if x <= 15 else 2))
            else:
                cv.px(x, y, rc("glass", 4) if (x == 15 and y % 2 == 1) else rc("kuro", 0))

    # 3. Octagonal Gothic Stone Pinnacle Lantern & Plinth (`y=46..63, x=2..29`)
    # Corner pinnacle finials flanking the spire base (`x=3..5` and `x=26..28`, `y=42..47`)
    for px0, lit in ((3, True), (26, False)):
        cv.px(px0 + 1, 42, rc("kuro", 0))
        cv.px(px0 + 1, 43, rc("stone", 6 if lit else 4))
        for yy in range(44, 48):
            cv.px(px0, yy, rc("kuro", 0))
            cv.px(px0 + 1, yy, rc("stone", 5 if lit else 3))
            cv.px(px0 + 2, yy, rc("stone", 2 if lit else 1))

    for y in range(46, 64):
        xl = 2 if y in (46, 47, 60, 61, 62) else 3
        xr = 29 if y in (46, 47, 60, 61, 62) else 28
        if y == 63:
            xl, xr = 3, 28
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 63:
                cv.px(x, y, rc("kuro", 0))
                continue
            facet_base = 5 if x < 10 else (4 if x <= 21 else 2)
            if y in (46, 60):
                cv.px(x, y, rc("pavement", min(6, facet_base + 1)))
                continue
            if y in (47, 61, 62):
                cv.px(x, y, rc("pavement", max(1, facet_base - 1)))
                continue
            if x in (10, 21):
                cv.px(x, y, rc("stone", 5 if x == 10 else 2))
                continue
            # Twin pointed Gothic lancet windows on front face (`x=12..14` and `x=17..19`, `y=50..58`)
            in_l_win = (12 <= x <= 14) and (50 <= y <= 58) and not (y == 50 and x != 13)
            in_r_win = (17 <= x <= 19) and (50 <= y <= 58) and not (y == 50 and x != 18)
            if in_l_win or in_r_win:
                if y == 58:
                    cv.px(x, y, rc("stone", 5))
                else:
                    cv.px(x, y, rc("glass", 4) if (x in (13, 18) and y % 2 == 1) else rc("kuro", 0))
                continue
            mortar = (y % 4 == 0) or ((x + (2 if (y // 4) % 2 else 0)) % 5 == 0)
            cv.px(x, y, rc("pavement", max(0, facet_base - 2) if mortar else facet_base))

    return cv


def gen_cap_turret_slate() -> Canvas:
    """`bd-v7-cap-turret-slate` (`2x3` = `32x48`px, `1f`):
    Conical blue-grey slate corner castle/atelier turret roof + corbelled stone drum.
    """
    cv = Canvas(32, 48)

    # 1. Brass Weathervane & Orb Finial (`y=0..5`)
    cv.px(15, 0, rc("yellow", 5))
    cv.px(16, 0, rc("orange", 4))
    cv.hline(13, 19, 1, rc("yellow", 5))
    cv.px(18, 1, rc("orange", 3))
    cv.px(19, 1, rc("orange", 2))
    cv.vline(15, 2, 5, rc("yellow", 5))
    cv.vline(16, 2, 5, rc("orange", 3))
    cv.hline(14, 17, 4, rc("yellow", 5))
    cv.px(17, 4, rc("orange", 3))

    # 2. Faceted Bell-Cast Blue-Grey Slate Cone (`y=6..33`, flaring to `x=1..30`)
    for y in range(6, 34):
        t = (y - 6) / 27.0
        # Slight bell-cast witch/castle flare near the eave (`t > 0.78`)
        hw = int(round(1.5 + 11.5 * t + (2.0 * ((t - 0.72) / 0.28) ** 2 if t > 0.72 else 0.0)))
        hw = min(15, max(1, hw))
        xl, xr = 16 - hw, 15 + hw
        span = max(1, xr - xl)
        f1 = xl + span // 3
        f2 = xr - span // 3
        seam = (y % 4 == 3)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 33:
                cv.px(x, y, rc("kuro", 0))
            elif y == 32:
                cv.px(x, y, rc("stone", 6 if x < 16 else (4 if x <= 22 else 2)))
            elif x == xl + 1 and y < 31:
                cv.px(x, y, rc("kawara", 7))
            elif x == xr - 1 and y < 31:
                cv.px(x, y, rc("kawara", 2))
            elif y > 10 and x in (f1, f2):
                cv.px(x, y, rc("kawara", 6 if x == f1 else 3))
            else:
                base = 6 if x < f1 else (4 if x <= f2 else 2)
                if seam and y > 9:
                    base = max(1, base - 2)
                elif ((x + (y // 4) * 2) % 4 == 0) and y > 10:
                    base = max(1, base - 1)
                cv.px(x, y, rc("kawara", base))

    # Petite gabled turret dormer window (`x=13..18, y=19..28`)
    for y in range(19, 29):
        hw_d = 1 if y == 19 else (2 if y == 20 else 3)
        for x in range(16 - hw_d, 15 + hw_d + 1):
            if y == 28:
                cv.px(x, y, rc("stone", 5 if x <= 15 else 3))
            elif x in (16 - hw_d, 15 + hw_d) or y <= 20:
                cv.px(x, y, rc("stone", 6 if x <= 15 else 2))
            else:
                cv.px(x, y, rc("yellow", 5) if (x == 15 and y in (23, 24)) else (rc("orange", 4) if y >= 22 else rc("darkwood", 1)))

    # 3. Machicolated Stone Turret Drum & Moulded Base Ring (`y=34..47, x=3..28`)
    for y in range(34, 48):
        inset = 1 if y == 47 else 0
        xl = (2 if y in (34, 45) else 3) + inset
        xr = (29 if y in (34, 45) else 28) - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 47:
                cv.px(x, y, rc("stone", 0))
                continue
            base = 5 if x < 11 else (4 if x <= 20 else 2)
            if y == 34:
                cv.px(x, y, rc("stone", 1))
                continue
            if y in (35, 36):
                corbel = ((x // 2) % 2 == 0)
                cv.px(x, y, rc("stone", min(6, base + 1) if corbel else max(1, base - 2)))
                continue
            if y in (45, 46):
                cv.px(x, y, rc("stone", min(6, base + 1) if y == 45 else max(1, base - 1)))
                continue
            # Narrow castle slit window at center (`x=14..17, y=38..43`)
            if 14 <= x <= 17 and 38 <= y <= 43:
                if x in (14, 17) or y == 38:
                    cv.px(x, y, rc("stone", 2))
                elif y == 43:
                    cv.px(x, y, rc("stone", 5))
                else:
                    cv.px(x, y, rc("glass", 4) if x == 15 else rc("kuro", 0))
                continue
            mortar = (y % 4 == 0) or ((x + (y // 4) * 3) % 6 == 0)
            cv.px(x, y, rc("stone", max(1, base - 2) if mortar else base))

    return cv


def gen_cap_turret_terracotta() -> Canvas:
    """`bd-v7-cap-turret-terracotta` (`2x3` = `32x48`px, `1f`):
    Conical warm terracotta barrel-tile tower roof + cream limestone belvedere drum.
    """
    cv = Canvas(32, 48)
    cx = 15.5

    # 1. Burnished Copper-Gold Sunburst & Orb Finial (`y=0..5`)
    cv.px(15, 0, rc("cream", 6))
    cv.px(16, 0, rc("yellow", 5))
    cv.hline(14, 17, 1, rc("yellow", 5))
    cv.px(17, 1, rc("orange", 3))
    cv.vline(15, 2, 5, rc("yellow", 5))
    cv.vline(16, 2, 5, rc("orange", 3))
    cv.hline(13, 18, 4, rc("rooftile", 5))
    cv.px(18, 4, rc("brick", 3))

    # 2. Conical Terracotta Barrel-Pantile Roof with Radiating Ribs & Scalloped Eave (`y=6..33`)
    rib_dirs = (-0.88, -0.58, -0.29, 0.0, 0.29, 0.58, 0.88)
    for y in range(6, 34):
        t = (y - 6) / 27.0
        hw = min(15, max(2, int(round(2.0 + 13.0 * t))))
        xl, xr = 16 - hw, 15 + hw
        rib_xs = [cx + hw * d for d in rib_dirs]
        course_step = (y % 4 == 3)
        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, hw)
            if x in (xl, xr):
                cv.px(x, y, rc("brick", 0))
                continue
            if y == 33:
                # Scalloped semicircular barrel-tile eave mouths!
                arch = (x % 3 != 0)
                cv.px(x, y, rc("brick", 0) if arch else rc("cream", 4))
                continue
            if y == 32:
                arch = (x % 3 != 0)
                cv.px(x, y, (rc("rooftile", 5) if nx < 0.2 else rc("brick", 4)) if arch else rc("brick", 1))
                continue

            min_d = min(abs(x - rx_p) for rx_p in rib_xs)
            if min_d <= 0.55 and y > 8:
                # Raised sunlit barrel pantile ridge
                c = rc("rooftile", 6) if nx < -0.25 else (rc("rooftile", 5) if nx < 0.25 else rc("brick", 5))
                if course_step:
                    c = rc("brick", 3 if nx < 0.2 else 1)
                cv.px(x, y, c)
            else:
                if nx < -0.30:
                    c = rc("rooftile", 4 if not course_step else 3)
                elif nx < 0.20:
                    c = rc("brick", 5 if not course_step else 3)
                elif nx < 0.60:
                    c = rc("aka", 3 if not course_step else 2)
                else:
                    c = rc("brick", 2 if not course_step else 1)
                cv.px(x, y, c)

    # 3. Cream Limestone & Terracotta Belvedere Twin-Arch Drum (`y=34..47, x=3..28`)
    for y in range(34, 48):
        inset = 1 if y == 47 else 0
        xl = (2 if y in (34, 45) else 3) + inset
        xr = (29 if y in (34, 45) else 28) - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 47:
                cv.px(x, y, rc("stone", 0))
                continue
            nx = (x - cx) / 13.0
            if y == 34:
                cv.px(x, y, rc("cream", 6 if nx < 0.1 else 4))
                continue
            if y == 35:
                dentil = (x % 2 == 0)
                cv.px(x, y, rc("brick", 4 if dentil else 2))
                continue
            if y in (45, 46):
                cv.px(x, y, rc("cream", (6 if nx < 0.15 else 4) if y == 45 else (4 if nx < 0.15 else 2)))
                continue

            # Twin Mediterranean belvedere arches (`x=10..14` and `x=17..21`, `y=37..43`, colonnette `15..16`)
            in_l = (11 <= x <= 14) and (37 <= y <= 43) and not (y == 37 and x in (11, 14))
            in_r = (17 <= x <= 20) and (37 <= y <= 43) and not (y == 37 and x in (17, 20))
            if in_l or in_r:
                if y == 43:
                    cv.px(x, y, rc("cream", 6 if x < 16 else 4))
                else:
                    cv.px(x, y, rc("glass", 4) if (x in (12, 18) and y <= 40) else rc("brick", 0))
                continue
            if y == 37 and x in (11, 14, 17, 20):
                cv.px(x, y, rc("brick", 4))
                continue
            if x in (15, 16) and 38 <= y <= 43:
                cv.px(x, y, rc("cream", 6 if x == 15 else 3))
                continue

            mortar = (y % 4 == 0)
            base_c = 5 if nx < -0.2 else (4 if nx < 0.35 else 2)
            cv.px(x, y, rc("cream", max(1, base_c - 1) if mortar else base_c))

    return cv


def _build_belfry_static_base() -> Canvas:
    """Stationary stone belfry arch (`32x48`px) cloned via `base.clone()` across all 8 bell frames."""
    base = Canvas(32, 48)

    # 1. Wrought-Iron Cross/Weathercock Finial (`y=0..4`)
    base.px(15, 0, rc("white", 6))
    base.px(16, 0, rc("steel", 5))
    base.hline(14, 17, 1, rc("steel", 5))
    base.px(17, 1, rc("kuro", 2))
    base.vline(15, 2, 4, rc("steel", 4))
    base.vline(16, 2, 4, rc("kuro", 1))

    # 2. Steep Stone-and-Slate Mini-Gable Belfry Hood (`y=4..16, x=2..29`)
    for x in range(2, 30):
        is_left = x <= 15
        d = (15 - x) if is_left else (x - 16)  # 0..13
        y_top = 4 + (d * 10 + 6) // 13  # 4 at apex -> 14 at outer eaves
        if y_top - 1 >= 3:
            base.px(x, y_top - 1, rc("kuro", 0))
        base.px(x, y_top, rc("stone", 6 if is_left else 4))
        base.px(x, y_top + 1, rc("stone", 5 if is_left else 3))
        base.px(x, y_top + 2, rc("stone", 2 if is_left else 1))
        for y in range(y_top + 3, 17):
            # Open arched intrados cutout inside `x=9..22` below the stone arch curve!
            arch_rise = int(round(3.5 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 7.2) ** 2))))
            y_arch = 17 - arch_rise
            if 9 <= x <= 22 and y >= y_arch:
                if y == y_arch:
                    base.px(x, y, rc("stone", 2 if is_left else 1))
                continue
            base.px(x, y, rc("stone", 4 if is_left else 3))

    # 3. Left (`x=3..8`) and Right (`x=23..28`) Coursed Ashlar Belfry Piers (`y=15..41`)
    for px0, px1, lit_pier in ((3, 8, True), (23, 28, False)):
        for y in range(15, 42):
            for x in range(px0, px1 + 1):
                if x in (px0, px1):
                    base.px(x, y, rc("stone", 0))
                    continue
                if y in (15, 16):
                    # Moulded stone pier capital
                    base.px(x, y, rc("stone", (6 if x <= px0 + 3 else 4) if y == 15 else (3 if lit_pier else 2)))
                    continue
                if y in (39, 40):
                    base.px(x, y, rc("stone", 5 if x <= px0 + 3 else 3))
                    continue
                # 3/4 front face (`px0+1 .. px0+3`) + 1px shaded right reveal (`px1-1`)
                if x == px1 - 1:
                    base.px(x, y, rc("stone", 2 if lit_pier else 1))
                else:
                    mortar = (y % 4 == 0) or (y % 8 == 2 and x == px0 + 2)
                    b_idx = 5 if (lit_pier and x == px0 + 1) else (4 if lit_pier else 3)
                    base.px(x, y, rc("stone", max(1, b_idx - 2) if mortar else b_idx))

    # Stationary wrought-iron bell axle bar spanning the open arch (`x=8..23, y=17`)
    for x in range(8, 24):
        base.px(x, 17, rc("steel", 4 if x < 16 else 2))
        if x in (8, 23):
            base.px(x, 16, rc("kuro", 1))
            base.px(x, 18, rc("kuro", 1))

    # 4. Solid Rooftop Stone Plinth & Lead Straddle Flashing (`y=41..47, x=1..30`)
    for y in range(41, 48):
        xl = 1 if y >= 45 else 2
        xr = 30 if y >= 45 else 29
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 47:
                base.px(x, y, rc("kuro", 0))
            elif y == 41:
                base.px(x, y, rc("stone", 6 if x < 18 else 4))
            elif y in (42, 43, 44):
                mortar = (y == 43 and x % 6 == 0)
                base.px(x, y, rc("stone", 2 if mortar else (4 if x < 18 else 2)))
            else:
                # Weathered lead roof-straddle apron (`y=45..46`)
                base.px(x, y, rc("ibushi", (5 if y == 45 else 4) if x < 18 else (3 if y == 45 else 2)))

    return base


def _draw_swinging_bell_on_frame(cv: Canvas, frame_idx: int, n_frames: int = 8) -> None:
    """Draws the swinging cast-bronze bell, timber yoke & clapper for frame `frame_idx` (`0..7`)."""
    phase = (2.0 * math.pi * frame_idx) / n_frames
    # Smooth pendulum angle (~ +/- 19 degrees around pivot `(15.5, 17.5)`)
    theta = 0.34 * math.sin(phase)
    angular_vel = math.cos(phase)  # sign distinguishes f=1,2,3 (swinging left) from f=5,6,7 (swinging right)!

    px_piv, py_piv = 15.5, 17.5
    sin_t, cos_t = math.sin(theta), math.cos(theta)

    # 1. Counterweight timber/iron headstock above pivot (`sy = -3 .. 1`)
    for sy in range(-3, 2):
        for sx in range(-3, 4):
            wx = int(round(px_piv + sx * cos_t - sy * sin_t))
            wy = int(round(py_piv + sx * sin_t + sy * cos_t))
            if 9 <= wx <= 22 and 14 <= wy <= 19:
                cv.px(wx, wy, rc("wood", 5 if sx < 0 else 3) if sy < 0 else rc("steel", 5 if sx <= 0 else 2))

    # 2. Flared Cast-Bronze Bell Profile (`u in [-5.8..+5.8], v in [0..12.2]` in local bell coordinates)
    steps_v = 27
    for iv in range(0, steps_v + 1):
        v = iv * 0.45  # 0.0 .. 12.15px below pivot
        t_bell = v / 12.15  # 0 at crown -> 1 at flared lip
        half_w = 1.9 + 2.0 * (t_bell ** 0.7) + (1.6 * ((t_bell - 0.68) / 0.32) ** 2 if t_bell > 0.68 else 0.0)
        steps_u = int(math.ceil(half_w * 2.4)) + 2
        for iu in range(-steps_u, steps_u + 1):
            u = iu * 0.45
            if abs(u) > half_w:
                continue
            wx = int(round(px_piv - v * sin_t + u * cos_t))
            wy = int(round(py_piv + v * cos_t + u * sin_t))
            if not (9 <= wx <= 22 and 17 <= wy <= 39):
                continue

            nu = u / max(0.8, half_w)  # -1 (left sunlit rim) .. +1 (right shaded rim)
            if abs(u) > half_w - 0.55 or t_bell < 0.09:
                col = rc("wood", 0)
            elif t_bell > 0.91:
                col = rc("darkwood", 0) if abs(nu) < 0.65 else rc("yellow", 3 if nu < 0 else 1)
            elif 0.78 <= t_bell <= 0.91:
                col = rc("cream", 6) if -0.65 < nu < -0.20 else (rc("yellow", 5) if nu < 0.25 else rc("orange", 3))
            elif 0.42 <= t_bell <= 0.50:
                col = rc("yellow", 5) if nu < 0.0 else rc("orange", 3)
            else:
                if nu < -0.35:
                    col = rc("yellow", 5)
                elif nu < -0.05:
                    col = rc("cream", 6) if t_bell < 0.65 else rc("yellow", 5)
                elif nu < 0.35:
                    col = rc("yellow", 4)
                elif nu < 0.70:
                    col = rc("orange", 3)
                else:
                    col = rc("yellow", 1)
            cv.px(wx, wy, col)

    # 3. Swinging Bronze Clapper Ball inside bell mouth (`theta_clap` stays cleanly clear of piers!)
    theta_clap = theta * 1.06 + 0.07 * angular_vel
    clap_r = 12.3
    cx_clap = max(11, min(20, int(round(px_piv - clap_r * math.sin(theta_clap)))))
    cy_clap = int(round(py_piv + clap_r * math.cos(theta_clap)))
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if abs(dx) + abs(dy) <= 1 and 9 <= cx_clap + dx <= 22 and 20 <= cy_clap + dy <= 39:
                if dx == 0 and dy == 0:
                    cv.px(cx_clap, cy_clap, rc("cream", 6))
                else:
                    cv.px(cx_clap + dx, cy_clap + dy, rc("yellow", 5) if dx <= 0 else rc("orange", 3))

    # Subtle bronze chime glint at peak left (`f=2`) and peak right (`f=6`) strikes!
    if frame_idx == 2:
        cv.px(10, 28, rc("white", 6))
        cv.px(9, 27, rc("yellow", 5))
    elif frame_idx == 6:
        cv.px(21, 28, rc("white", 6))
        cv.px(22, 27, rc("yellow", 5))


def gen_cap_belfry_arch() -> list[Canvas]:
    """`bd-v7-cap-belfry-arch` (`2x3` = `32x48`px, `8f`):
    Stationary stone belfry arch cloned via `base.clone()`, swinging bronze bell & clapper.
    """
    base = _build_belfry_static_base()
    frames: list[Canvas] = []
    for f in range(8):
        cv = base.clone()
        _draw_swinging_bell_on_frame(cv, f, 8)
        frames.append(cv)
    return frames


# ==============================================================================
# Entrypoint — Build & Verify All 16 Pieces Against `modular_contract.json`
# ==============================================================================


def main() -> None:
    contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
    roof_entries = contract["roofs"]
    cap_entries = contract["caps"]

    specs_by_id = build_roof_specs()
    saved_count = 0

    # 1. Build & verify all 10 `bd-v7-roof-*` sheets (`6x3` = `96x48`px)
    for entry in roof_entries:
        rid = entry["id"]
        w, h = int(entry["w"]), int(entry["h"])
        assert (w, h) == (6, 3), f"Unexpected roof dims for {rid}: {w}x{h}"
        sp = specs_by_id[rid]
        cv = generate_modular_roof(sp)
        verify_roof_layout_contract(rid, cv)
        save_v7_piece(f"bd-v7-roof-{rid}", [cv], w, h, bucket="modular")
        saved_count += 1

    # 2. Build & verify all 6 `bd-v7-cap-*` pieces
    cap_builders = {
        "cap-dome-lapis": lambda: [gen_cap_dome_lapis()],
        "cap-dome-marble": lambda: [gen_cap_dome_marble()],
        "cap-spire-gothic": lambda: [gen_cap_spire_gothic()],
        "cap-turret-slate": lambda: [gen_cap_turret_slate()],
        "cap-turret-terracotta": lambda: [gen_cap_turret_terracotta()],
        "cap-belfry-arch": gen_cap_belfry_arch,
    }
    for entry in cap_entries:
        cid = entry["id"]
        w, h, n_f = int(entry["w"]), int(entry["h"]), int(entry["frames"])
        frames = cap_builders[cid]()
        assert len(frames) == n_f, f"{cid}: expected {n_f} frames, got {len(frames)}"
        save_v7_piece(f"bd-v7-{cid}", frames, w, h, bucket="modular")
        saved_count += 1

    print(f"[w02-done] Verified and saved {saved_count}/16 modular roofs & caps into {ROOT / 'tiledata/beodeul-ogv2-v7/modular'}")


if __name__ == "__main__":
    main()
