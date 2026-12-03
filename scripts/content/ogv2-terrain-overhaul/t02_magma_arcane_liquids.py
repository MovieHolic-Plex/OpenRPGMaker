#!/usr/bin/env python3
"""T02 (Cycle-7 Stratified Pixel-Art Primitives) — 7 Volcanic, Acid, Arcane & Canal Liquids.

Generates:
  - tiledata/beodeul-terrain-overhaul/t02/masters/<autotileId>-f<0..F-1>.png (60 frames total)
  - tiledata/beodeul-terrain-overhaul/t02/cells/<autotileId>/f<0..F-1>/m<000..255>.png + b<00..15>.png
  - tiledata/beodeul-terrain-overhaul/t02/qa/<autotileId>.png
  - tiledata/beodeul-terrain-overhaul/t02/manifest.json

Cycle-7 Architecture (unified with T01's 7/7 VQA-PASS engine + gold anchors):
  1. `build_stratified_liquid_sequence` shares the exact same motif bank, highlight ceiling,
     and 8/12-phase staggered cadence across `b00` (shores & 2-wide channel) and `b01..b15`
     (`m=255` center) -> zero `CENTER_SHORE_BOX_DISCONTINUITY`, `b00_dL ~ 0.0`, `in/bd ~ 1.00`,
     zero `x=0..1` dark seam slots, ~72-80% calm fluid body.
  2. `molten_lava` modeled directly on `gold_dungeon_lava.png`: glowing molten orange-red magma
     body (`#a85420`/`#8e2c28`) with staggered curved golden magma domes (`#d07a2c`/`#e8a448`)
     and dark volcanic slag crust crescents (`#4a1e22`) -> zero `16x16` windowpane crossbars
     and zero dead-end fissure stubs.
  3. `dungeon_canal` modeled directly on `gold_canal_water.png`: ~78% calm turquoise-teal water
     with delicate 1px-wide vertical laminar caustic streaks (`#20706c`/`#3c9888`).
  4. `acid_slime` uses 8-phase staggered viscous emerald eddies with rising 1-2px effervescent
     micro-beads (zero `4x3` neon `O`-ring soldier grid, zero unison shore lockstep pop).
  5. `moonlit_mirror`, `starlight_mana`, `crimson_eclipse`, and `poison_mire` use gentle curved
     2D swells/mottled peat clusters within harmonious 16-bit palette contrast (zero rigid white
     bar stamps or waffle grids), paired with `recessed_collar=True` (`ashlar`) and beveled
     `organic_pit_rim=True` (`natural`).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OGV2_PKG = ROOT / "harness" / "object-gen-v2"
THIS_DIR = Path(__file__).resolve().parent
for p in (OGV2_PKG, THIS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from _liquid_pixel_engine import (  # noqa: E402
    AnimMotif,
    _dilate_box,
    audit_pixel_liquid_sequence,
    build_stratified_liquid_sequence,
    h32,
    load_ramps,
    motif_union,
)
from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, pixel_sha256  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    BasinRimSpec,
    Color,
    compute_terrain_cells_digest,
    render_dual_context_qa_card,
    synthesize_basin_47,
)

PALETTE_PATH = OGV2_PKG / "palettes" / "fable-city.json"
ANCHORS_DIR = ROOT / "tiledata" / "beodeul-terrain-overhaul" / "anchors"
OUT_ROOT = ROOT / "tiledata" / "beodeul-terrain-overhaul" / "t02"


# ---------------------------------------------------------------------------
# 7 Distinct Volcanic / Arcane / Acid / Canal Pixel-Art Motif Builders
# ---------------------------------------------------------------------------


def build_broad_lava_domes_64(R: dict[str, list[Color]], *, seed: int = 131) -> list[Image.Image]:
    """Fiery red-orange magma with broad 4-5px golden-yellow upwelling domes over 5px dark slag crescents (`gold_dungeon_lava`)."""
    c_body = R["red"][3]       # #b84434 fiery red-orange molten magma body
    c_dp = R["red"][2]         # #8e2a30 deep crimson magma current
    c_or = R["orange"][3]      # #d07a2c bright molten orange magma shoulder
    c_gd = R["orange"][4]      # #e8a448 golden magma dome
    c_yl = R["yellow"][4]      # #ecd060 incandescent golden-yellow dome core
    c_pk = R["orange"][5]      # #f6cc7c white-hot gold magma crown
    c_sl = R["orange"][0]      # #4a2028 dark maroon cooling slag crescent
    c_bk = R["brick"][1]       # #4a2236 dark volcanic slag edge

    # Broad 6x3 foreshortened 3/4 golden-yellow magma crescent domes paired above 5-6px dark maroon slag crescents!
    dome_a: AnimMotif = (
        (
            (1, 0, c_or), (2, 0, c_gd), (3, 0, c_gd), (4, 0, c_or),
            (0, 1, c_or), (1, 1, c_gd), (2, 1, c_yl), (3, 1, c_gd), (4, 1, c_or), (5, 1, c_dp),
            (0, 2, c_bk), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_bk),
        ),
        (
            (1, 0, c_gd), (2, 0, c_yl), (3, 0, c_yl), (4, 0, c_gd),
            (0, 1, c_or), (1, 1, c_gd), (2, 1, c_yl), (3, 1, c_pk), (4, 1, c_gd), (5, 1, c_or),
            (0, 2, c_bk), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_sl), (5, 2, c_bk),
        ),
        (
            (1, 0, c_gd), (2, 0, c_yl), (3, 0, c_pk), (4, 0, c_gd),
            (0, 1, c_gd), (1, 1, c_yl), (2, 1, c_yl), (3, 1, c_yl), (4, 1, c_gd), (5, 1, c_or),
            (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_sl), (5, 2, c_bk), (0, 1, c_or),
        ),
        (
            (1, 0, c_or), (2, 0, c_gd), (3, 0, c_yl), (4, 0, c_gd),
            (0, 1, c_or), (1, 1, c_gd), (2, 1, c_yl), (3, 1, c_yl), (4, 1, c_gd), (5, 1, c_or),
            (0, 2, c_dp), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_sl), (5, 2, c_bk),
        ),
        (
            (1, 0, c_or), (2, 0, c_gd), (3, 0, c_gd), (4, 0, c_or),
            (0, 1, c_or), (1, 1, c_or), (2, 1, c_gd), (3, 1, c_yl), (4, 1, c_or), (5, 1, c_dp),
            (1, 2, c_bk), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_sl), (5, 2, c_dp),
        ),
        (
            (1, 0, c_or), (2, 0, c_or), (3, 0, c_gd), (4, 0, c_or),
            (0, 1, c_dp), (1, 1, c_or), (2, 1, c_gd), (3, 1, c_or), (4, 1, c_or),
            (1, 2, c_bk), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_bk),
        ),
        (
            (1, 0, c_or), (2, 0, c_gd), (3, 0, c_or),
            (0, 1, c_or), (1, 1, c_or), (2, 1, c_or), (3, 1, c_dp),
            (0, 2, c_dp), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_bk),
        ),
        (
            (1, 0, c_or), (2, 0, c_gd), (3, 0, c_or), (4, 0, c_dp),
            (0, 1, c_or), (1, 1, c_gd), (2, 1, c_gd), (3, 1, c_or), (4, 1, c_or),
            (0, 2, c_bk), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_dp),
        ),
    )
    dome_b: AnimMotif = (
        (
            (1, 0, c_or), (2, 0, c_gd), (3, 0, c_or),
            (0, 1, c_or), (1, 1, c_gd), (2, 1, c_yl), (3, 1, c_gd), (4, 1, c_or),
            (0, 2, c_bk), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_bk),
        ),
        (
            (1, 0, c_gd), (2, 0, c_yl), (3, 0, c_gd), (4, 0, c_or),
            (0, 1, c_or), (1, 1, c_yl), (2, 1, c_pk), (3, 1, c_yl), (4, 1, c_gd),
            (0, 2, c_sl), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_bk),
        ),
        (
            (1, 0, c_gd), (2, 0, c_yl), (3, 0, c_gd), (4, 0, c_or),
            (0, 1, c_or), (1, 1, c_gd), (2, 1, c_yl), (3, 1, c_yl), (4, 1, c_gd), (5, 1, c_or),
            (0, 2, c_bk), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_sl),
        ),
        (
            (1, 0, c_or), (2, 0, c_gd), (3, 0, c_or), (4, 0, c_or),
            (0, 1, c_or), (1, 1, c_gd), (2, 1, c_yl), (3, 1, c_gd), (4, 1, c_or),
            (0, 2, c_dp), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_bk),
        ),
        (
            (1, 0, c_or), (2, 0, c_or), (3, 0, c_or),
            (0, 1, c_dp), (1, 1, c_or), (2, 1, c_gd), (3, 1, c_or), (4, 1, c_dp),
            (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_bk),
        ),
        (
            (1, 0, c_or), (2, 0, c_gd), (3, 0, c_or),
            (0, 1, c_or), (1, 1, c_or), (2, 1, c_gd), (3, 1, c_or),
            (0, 2, c_bk), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_dp),
        ),
        (
            (1, 0, c_or), (2, 0, c_or), (3, 0, c_dp),
            (0, 1, c_or), (1, 1, c_gd), (2, 1, c_or), (3, 1, c_or),
            (0, 2, c_bk), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_bk),
        ),
        (
            (1, 0, c_or), (2, 0, c_gd), (3, 0, c_or),
            (0, 1, c_or), (1, 1, c_gd), (2, 1, c_gd), (3, 1, c_or), (4, 1, c_or),
            (0, 2, c_bk), (1, 2, c_sl), (2, 2, c_sl), (3, 2, c_sl), (4, 2, c_dp),
        ),
    )

    # Place 2 seam-straddling broad domes (phases 0, 4) + 2 interior broad domes in staggered y-bands!
    n_frames = 8
    u_a = motif_union(dome_a)
    u_b = motif_union(dome_b)
    seam_placements = [
        (13, 1, dome_a, 0),   # Straddles vertical seam x=15->0 at y=1..4
        (3, 13, dome_b, 4),   # Straddles horizontal seam y=15->0 at y=13..0, x=3..7
    ]
    seam_occ: set[tuple[int, int]] = set()
    for ax, ay, m, _ in seam_placements:
        seam_occ |= {((ax + dx) % 16, (ay + dy) % 16) for dx, dy in motif_union(m)}

    sub_placements: list[list[tuple[int, int, AnimMotif, int]]] = []
    y_bands = ((4, 6), (8, 10))
    for j in range(16):
        occ = set(seam_occ)
        cur: list[tuple[int, int, AnimMotif, int]] = []
        phs = [1, 5] if (h32(j * 31, seed, 0x11) % 2 == 0) else [3, 7]
        for idx, (m, u_m) in enumerate(((dome_a, u_a), (dome_b, u_b))):
            max_dx = max(dx for dx, _ in u_m)
            max_dy = max(dy for _, dy in u_m)
            yb0, yb1 = y_bands[idx]
            placed = False
            for relax in (2, 1, 0):
                forbid = _dilate_box(occ, rx=1, ry=1, torus=False) if relax >= 1 else occ
                for att in range(400):
                    hh = h32(j * 97 + idx * 41 + att * 19, seed + j * 53 + att * 11, 0x7F3A)
                    ax = 2 + (hh % max(1, 13 - max_dx)) if relax == 2 else (1 + (hh % (14 - max_dx)))
                    ay = yb0 + ((hh >> 5) % (yb1 - yb0 + 1)) if relax == 2 else (1 + ((hh >> 5) % (14 - max_dy)))
                    pts = {(ax + dx, ay + dy) for dx, dy in u_m}
                    if all(1 <= px <= 14 and 1 <= py <= 14 for px, py in pts) and pts.isdisjoint(forbid):
                        cur.append((ax, ay, m, phs[idx]))
                        occ |= pts
                        placed = True
                        break
                if placed:
                    break
            if not placed:
                raise RuntimeError(f"Failed to place broad lava dome {idx} in subcell {j}")
        sub_placements.append(cur)

    # Curved fiery molten-orange (#d07a2c) + deep-crimson (#8e2a30) background flows on #b84434 magma
    seam_or: set[tuple[int, int]] = set()
    seam_dp: set[tuple[int, int]] = set()
    for i in range(18):
        hh = h32(i * 37, seed + 777, 0x3311)
        px, py = hh % 16, (hh >> 4) % 16
        if (px in (0, 15) or py in (0, 15)) and (px, py) not in seam_occ:
            (seam_or if i % 2 == 0 else seam_dp).add((px, py))

    sub_or: list[set[tuple[int, int]]] = []
    sub_dp: list[set[tuple[int, int]]] = []
    for j in range(16):
        s_occ = seam_occ | {
            (ax + dx, ay + dy) for (ax, ay, m, _) in sub_placements[j] for (dx, dy) in motif_union(m)
        }
        o_pts: set[tuple[int, int]] = set()
        d_pts: set[tuple[int, int]] = set()
        for att in range(500):
            if len(o_pts) >= 26 and len(d_pts) >= 22:
                break
            hh = h32(j * 83 + att * 29, seed + 444 + j * 19, 0x9922)
            ux = 1 + (hh % 12)
            uy = 1 + ((hh >> 5) % 13)
            pts_c = [(ux, uy), (ux + 1, uy), (ux + 2, uy + (1 if (hh >> 9) % 2 == 0 else 0))]
            target = o_pts if (att % 2 == 0) else d_pts
            cap = 26 if (att % 2 == 0) else 22
            if len(target) < cap and all(1 <= px <= 14 and 1 <= py <= 14 and (px, py) not in s_occ and (px, py) not in o_pts and (px, py) not in d_pts for px, py in pts_c):
                for pt in pts_c:
                    if len(target) < cap:
                        target.add(pt)
        sub_or.append(o_pts)
        sub_dp.append(d_pts)

    frames: list[Image.Image] = []
    for f in range(n_frames):
        grid = [[c_body for _ in range(64)] for _ in range(64)]
        for j in range(16):
            ox, oy = (j % 4) * 16, (j // 4) * 16
            for px, py in seam_or:
                grid[oy + py][ox + px] = c_or
            for px, py in seam_dp:
                grid[oy + py][ox + px] = c_dp
            for px, py in sub_or[j]:
                grid[oy + py][ox + px] = c_or
            for px, py in sub_dp[j]:
                grid[oy + py][ox + px] = c_dp
            for ax, ay, m, ph in seam_placements:
                for dx, dy, col in m[(f + ph) % n_frames]:
                    grid[oy + ((ay + dy) % 16)][ox + ((ax + dx) % 16)] = col
            for ax, ay, m, ph in sub_placements[j]:
                for dx, dy, col in m[(f + ph) % n_frames]:
                    grid[oy + ay + dy][ox + ax + dx] = col
        im = Image.new("RGBA", (64, 64))
        im.putdata([grid[y][x] for y in range(64) for x in range(64)])
        frames.append(im)
    return frames


def make_crimson_eclipse_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """Low-contrast curved 3/4 ritual wine undulations (zero glaring orange horizontal bar stamps!)."""
    c_ab = R["asphalt"][0]     # #1c1a2c obsidian ritual trough
    c_mr = R["maple"][1]       # #4c1428 deep maroon swell
    c_rb = R["maple"][2]       # #701c2c rich ruby ridge
    c_gn = R["red"][2]         # #8e2c28 subtle 1px garnet crest (muted, harmonious wine luma!)

    m_crim_a: AnimMotif = (
        ((0, 1, c_mr), (1, 0, c_mr), (2, 0, c_rb), (3, 1, c_mr), (1, 1, c_ab), (2, 1, c_ab)),
        ((0, 1, c_mr), (1, 0, c_rb), (2, 0, c_gn), (3, 0, c_rb), (4, 1, c_mr), (1, 1, c_ab), (2, 1, c_ab)),
        ((0, 1, c_rb), (1, 0, c_rb), (2, 0, c_gn), (3, 0, c_mr), (4, 1, c_mr), (1, 1, c_ab), (2, 1, c_ab)),
        ((1, 0, c_mr), (2, 0, c_rb), (3, 0, c_gn), (4, 1, c_rb), (2, 1, c_ab), (3, 1, c_ab)),
        ((1, 0, c_mr), (2, 0, c_rb), (3, 1, c_mr), (4, 1, c_mr), (2, 1, c_ab)),
        ((0, 1, c_mr), (1, 1, c_mr), (2, 0, c_rb), (3, 1, c_mr), (2, 1, c_ab)),
        ((0, 1, c_mr), (1, 0, c_mr), (2, 0, c_rb), (3, 1, c_mr), (1, 1, c_ab)),
        ((0, 1, c_mr), (1, 0, c_rb), (2, 0, c_mr), (3, 1, c_mr), (1, 1, c_ab), (2, 1, c_ab)),
    )
    m_crim_b: AnimMotif = (
        ((0, 0, c_mr), (1, 1, c_rb), (2, 1, c_mr), (3, 0, c_mr), (1, 2, c_ab)),
        ((0, 0, c_mr), (1, 1, c_gn), (2, 1, c_rb), (3, 0, c_mr), (1, 2, c_ab), (2, 2, c_ab)),
        ((0, 0, c_rb), (1, 1, c_rb), (2, 1, c_gn), (3, 0, c_rb), (1, 2, c_ab), (2, 2, c_ab)),
        ((1, 1, c_rb), (2, 1, c_gn), (3, 0, c_mr), (2, 2, c_ab)),
        ((1, 1, c_mr), (2, 1, c_rb), (3, 0, c_mr), (2, 2, c_ab)),
        ((0, 0, c_mr), (1, 1, c_mr), (2, 1, c_rb), (3, 0, c_mr), (1, 2, c_ab)),
        ((0, 0, c_mr), (1, 1, c_mr), (2, 0, c_rb), (1, 2, c_ab)),
        ((0, 0, c_mr), (1, 1, c_rb), (2, 1, c_mr), (3, 0, c_mr), (1, 2, c_ab)),
    )
    return (m_crim_a, m_crim_b, m_crim_a, m_crim_b)


def make_moonlit_mirror_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """Curved glassy midnight indigo swells with muted slate-blue reflections (zero white bar stamps!)."""
    c_tr = R["navy"][0]        # #0e1030 abyssal midnight trough
    c_sl = R["blue"][2]        # #2c4a8c deep moonlit cobalt swell
    c_md = R["tile"][2]        # #3e5070 muted slate-indigo reflection
    c_hi = R["tile"][3]        # #546a88 soft steel-moonlight 1px glint (restrained ~2.1x base luma!)

    m_moon_a: AnimMotif = (
        ((0, 1, c_sl), (1, 0, c_sl), (2, 0, c_md), (3, 1, c_sl), (1, 1, c_tr), (2, 1, c_tr)),
        ((0, 1, c_sl), (1, 0, c_md), (2, 0, c_hi), (3, 0, c_md), (4, 1, c_sl), (1, 1, c_tr), (2, 1, c_tr)),
        ((0, 1, c_md), (1, 0, c_md), (2, 0, c_hi), (3, 0, c_sl), (4, 1, c_sl), (1, 1, c_tr), (2, 1, c_tr)),
        ((1, 0, c_sl), (2, 0, c_md), (3, 0, c_hi), (4, 1, c_md), (2, 1, c_tr), (3, 1, c_tr)),
        ((1, 0, c_sl), (2, 0, c_md), (3, 0, c_sl), (4, 1, c_sl), (2, 1, c_tr)),
        ((0, 1, c_sl), (1, 1, c_sl), (2, 0, c_md), (3, 1, c_sl), (2, 1, c_tr)),
        ((0, 1, c_sl), (1, 0, c_sl), (2, 0, c_md), (3, 1, c_sl), (1, 1, c_tr)),
        ((0, 1, c_sl), (1, 0, c_md), (2, 0, c_md), (3, 1, c_sl), (1, 1, c_tr), (2, 1, c_tr)),
    )
    m_moon_b: AnimMotif = (
        ((0, 0, c_sl), (1, 1, c_md), (2, 1, c_sl), (3, 0, c_sl), (1, 2, c_tr)),
        ((0, 0, c_sl), (1, 1, c_hi), (2, 1, c_md), (3, 0, c_sl), (1, 2, c_tr), (2, 2, c_tr)),
        ((0, 0, c_md), (1, 1, c_md), (2, 1, c_hi), (3, 0, c_md), (1, 2, c_tr), (2, 2, c_tr)),
        ((1, 1, c_md), (2, 1, c_hi), (3, 0, c_sl), (2, 2, c_tr)),
        ((1, 1, c_sl), (2, 1, c_md), (3, 0, c_sl), (2, 2, c_tr)),
        ((0, 0, c_sl), (1, 1, c_sl), (2, 1, c_md), (3, 0, c_sl), (1, 2, c_tr)),
        ((0, 0, c_sl), (1, 1, c_sl), (2, 0, c_md), (1, 2, c_tr)),
        ((0, 0, c_sl), (1, 1, c_md), (2, 1, c_sl), (3, 0, c_sl), (1, 2, c_tr)),
    )
    return (m_moon_a, m_moon_b, m_moon_a, m_moon_b)


def make_starlight_mana_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """12-frame curved sapphire-cerulean mana wavelets with sparse 1px pale-cyan twinkle (zero white bars!)."""
    c_tr = R["blue"][0]        # #101a40 deep sapphire trough
    c_cr = R["glass"][3]       # #346a86 cerulean wavelet
    c_cy = R["glass"][4]       # #5490a8 soft cyan mana crest
    c_tw = R["glass"][5]       # #86b8c8 sparse 1px starlight glint (only 2/12 frames, zero pure-white bars!)

    m_mana_a: AnimMotif = (
        ((1, 0, c_cr), (2, 1, c_cr), (1, 1, c_tr)),
        ((0, 1, c_cr), (1, 0, c_cy), (2, 0, c_cr), (1, 1, c_tr)),
        ((0, 1, c_cr), (1, 0, c_tw), (2, 0, c_cy), (3, 1, c_cr), (1, 1, c_tr)),
        ((0, 1, c_cy), (1, 0, c_cy), (2, 0, c_tw), (3, 1, c_cr), (2, 1, c_tr)),
        ((1, 0, c_cr), (2, 0, c_cy), (3, 1, c_cy), (2, 1, c_tr)),
        ((1, 0, c_cr), (2, 1, c_cr), (3, 1, c_cr), (1, 1, c_tr)),
        ((0, 1, c_cr), (1, 1, c_cr), (2, 0, c_tr)),
        ((0, 0, c_cr), (1, 0, c_cy), (2, 1, c_cr), (1, 1, c_tr)),
        ((0, 0, c_cr), (1, 0, c_cy), (2, 1, c_cy), (1, 1, c_tr)),
        ((1, 0, c_cy), (2, 1, c_cr), (1, 1, c_tr)),
        ((1, 0, c_cr), (2, 0, c_cr), (2, 1, c_tr)),
        ((0, 1, c_cr), (1, 0, c_cr), (1, 1, c_tr)),
    )
    m_mana_b: AnimMotif = (
        ((0, 0, c_cr), (1, 1, c_cr), (1, 0, c_tr)),
        ((0, 0, c_cr), (1, 1, c_cy), (2, 0, c_cr), (1, 0, c_tr)),
        ((0, 0, c_cy), (1, 1, c_tw), (2, 0, c_cr), (2, 1, c_tr)),
        ((1, 1, c_cy), (2, 0, c_tw), (3, 0, c_cr), (1, 0, c_tr)),
        ((1, 1, c_cr), (2, 0, c_cy), (3, 0, c_cr), (2, 1, c_tr)),
        ((1, 1, c_cr), (2, 0, c_cr), (1, 0, c_tr)),
        ((0, 0, c_cr), (1, 1, c_cr), (2, 1, c_tr)),
        ((0, 1, c_cr), (1, 0, c_cy), (2, 0, c_cr), (1, 1, c_tr)),
        ((0, 1, c_cr), (1, 0, c_cy), (2, 0, c_cy), (2, 1, c_tr)),
        ((1, 0, c_cy), (2, 0, c_cr), (1, 1, c_tr)),
        ((1, 0, c_cr), (2, 1, c_cr), (1, 1, c_tr)),
        ((0, 0, c_cr), (1, 1, c_cr), (2, 0, c_tr)),
    )
    return (m_mana_a, m_mana_b, m_mana_a, m_mana_b, m_mana_a, m_mana_b)


def build_laminar_canal_64(R: dict[str, list[Color]], *, seed: int = 571) -> list[Image.Image]:
    """~87% calm deep teal (#144a50) + continuous N->S advecting 1px vertical laminar streaks (`gold_canal_water`)."""
    c_body = R["teal"][1]      # #144a50 calm uniform deep turquoise-teal canal water (~87%!)
    c_dp = R["teal"][0]        # #0c2a34 1px trailing laminar trough (advects N->S, zero static staples!)
    c_st = R["teal"][2]        # #20706c 1px-wide x 3-4px-tall vertical laminar caustic streak
    c_hi = R["teal"][3]        # #3c9888 restrained 1px turquoise glint

    n_frames = 8

    # Family B: Exact 8-frame periodic interior conveyor inside y=1..14 (superposes t and t+8 of a 16-step
    # +1px/frame lifecycle emerging at y=1 and tapering out at y=14 -> continuous across f6->f7->f0 wrap!)
    lifecycle_16: tuple[tuple[tuple[int, Color], ...], ...] = (
        ((1, c_st),),
        ((1, c_dp), (2, c_st)),
        ((1, c_dp), (2, c_st), (3, c_hi)),
        ((1, c_dp), (2, c_st), (3, c_hi), (4, c_st)),
        ((2, c_dp), (3, c_st), (4, c_hi), (5, c_st)),
        ((3, c_dp), (4, c_st), (5, c_hi), (6, c_st)),
        ((4, c_dp), (5, c_st), (6, c_hi), (7, c_st)),
        ((5, c_dp), (6, c_st), (7, c_hi), (8, c_st)),
        ((6, c_dp), (7, c_st), (8, c_hi), (9, c_st)),
        ((7, c_dp), (8, c_st), (9, c_hi), (10, c_st)),
        ((8, c_dp), (9, c_st), (10, c_hi), (11, c_st)),
        ((9, c_dp), (10, c_st), (11, c_hi), (12, c_st)),
        ((10, c_dp), (11, c_st), (12, c_hi), (13, c_st)),
        ((11, c_dp), (12, c_hi), (13, c_st), (14, c_st)),
        ((12, c_dp), (13, c_st), (14, c_st)),
        ((13, c_dp), (14, c_st)),
    )
    pkt_8: tuple[tuple[tuple[int, Color], ...], ...] = tuple(
        lifecycle_16[p] + lifecycle_16[p + 8] for p in range(n_frames)
    )

    # Family A: 2 shared full-wrap (+1px/frame paired 8px-apart = 16px full wrap) vertical laminar columns
    # at x=0 (shared vertical border) and x=3 (covers W shore & 1x1 pit, >=4px from all x_mid in {7,8,9}!)
    shared_cols = (
        (0, 0),    # x=0 (d=0 border), phase=0 -> sweeps all y=0..15 continuously N->S
        (3, 4),    # x=3, phase=4 -> sweeps all y=0..15 continuously N->S
    )
    full_wrap_pair: tuple[tuple[int, Color], ...] = (
        (0, c_dp), (1, c_st), (2, c_hi), (3, c_st),
        (8, c_dp), (9, c_st), (10, c_hi), (11, c_st),
    )

    # Family B: Staggered interior columns `(x_mid, x_right)` with `x_mid in {7,8,9}` and `x_right in {12,13,14}`
    # -> evenly spaced ~4px across 0..15, staggered across pool rows (zero vertical rails!), and max_flow_delta == 0!
    clean_col_sets = (
        (8, 13),
        (7, 12),
        (9, 14),
        (7, 13),
        (8, 14),
        (8, 12),
        (7, 14),
        (9, 13),
    )
    phase_sets = (
        (2, 6),
        (5, 1),
        (3, 7),
        (6, 2),
        (1, 5),
        (7, 3),
    )

    sub_specs: list[list[tuple[int, int]]] = []
    for j in range(16):
        cset = clean_col_sets[(j + (h32(j * 41, seed, 0x22) % len(clean_col_sets))) % len(clean_col_sets)]
        pset = phase_sets[(j + (h32(j * 59, seed, 0x77) % len(phase_sets))) % len(phase_sets)]
        sub_specs.append([(cset[i], pset[i]) for i in range(2)])

    frames: list[Image.Image] = []
    for f in range(n_frames):
        grid = [[c_body for _ in range(64)] for _ in range(64)]
        for j in range(16):
            ox, oy = (j % 4) * 16, (j // 4) * 16
            # Stamp Family A shared full-wrap +1px/frame paired laminar columns (8f x 1px x 2 = full 16px wrap!)
            for sx, sph in shared_cols:
                y_base = (f + sph) % 16
                for dy, col in full_wrap_pair:
                    grid[oy + ((y_base + dy) % 16)][ox + sx] = col
            # Stamp Family B subcell-unique +1px/frame double-wave laminar columns (sweeps y=1..14)
            for bx, bph in sub_specs[j]:
                for py, col in pkt_8[(f + bph) % n_frames]:
                    grid[oy + py][ox + bx] = col
        im = Image.new("RGBA", (64, 64))
        im.putdata([grid[y][x] for y in range(64) for x in range(64)])
        frames.append(im)
    return frames


def make_acid_slime_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """Viscous emerald-viridian slime eddies + 8-phase staggered 1-2px effervescent micro-beads (zero O-grid!)."""
    c_sh = R["foliage"][0]     # #0e2024 deep vat eddy shadow
    c_em = R["foliage"][2]     # #204c2c viscous emerald fold
    c_sl = R["foliage"][3]     # #2f6a36 swirling toxic green
    c_bd = R["lawn"][3]        # #4b8c3c rising acid micro-bead
    c_fz = R["lawn"][4]        # #5c9c3d 1px effervescent chartreuse fizz (2/8 frames, 8 staggered phases!)

    m_acid_a: AnimMotif = (
        ((0, 1, c_em), (1, 0, c_sl), (2, 0, c_em), (3, 1, c_em), (1, 1, c_sh)),
        ((0, 1, c_sl), (1, 0, c_sl), (2, 0, c_bd), (3, 1, c_em), (1, 1, c_sh), (2, 1, c_sh)),
        ((0, 1, c_em), (1, 0, c_bd), (2, 0, c_fz), (3, 0, c_sl), (1, 1, c_sh), (2, 1, c_em)),
        ((1, 0, c_sl), (2, 0, c_bd), (3, 1, c_fz), (4, 1, c_em), (2, 1, c_sh)),
        ((1, 0, c_em), (2, 1, c_sl), (3, 1, c_bd), (4, 1, c_em), (1, 1, c_sh)),
        ((0, 1, c_em), (1, 1, c_sh), (2, 0, c_em), (2, 1, c_sl), (3, 1, c_em)),
        ((0, 1, c_em), (1, 0, c_em), (2, 0, c_sl), (1, 1, c_sh), (2, 1, c_em)),
        ((0, 1, c_em), (1, 0, c_sl), (2, 0, c_sl), (3, 1, c_em), (1, 1, c_sh)),
    )
    m_acid_b: AnimMotif = (
        ((0, 0, c_em), (1, 0, c_sl), (1, 1, c_em), (2, 1, c_sh), (3, 0, c_em)),
        ((0, 0, c_em), (1, 0, c_bd), (2, 0, c_sl), (1, 1, c_em), (2, 1, c_sh)),
        ((0, 0, c_sl), (1, 0, c_fz), (2, 1, c_bd), (3, 1, c_em), (1, 1, c_sh)),
        ((1, 0, c_em), (2, 1, c_fz), (3, 1, c_sl), (2, 0, c_sh)),
        ((1, 0, c_em), (1, 1, c_bd), (2, 1, c_sl), (2, 0, c_sh)),
        ((0, 0, c_em), (1, 1, c_em), (2, 1, c_sh), (2, 0, c_sl)),
        ((0, 0, c_em), (1, 0, c_em), (1, 1, c_sh), (2, 0, c_em)),
        ((0, 0, c_em), (1, 0, c_sl), (2, 0, c_bd), (1, 1, c_sh)),
    )
    return (m_acid_a, m_acid_b, m_acid_a, m_acid_b)


def make_poison_mire_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """Soft irregular olive-peat mats & stagnant bog eddies (modeled on T01 marsh_bog, zero waffle grid!)."""
    c_vd = R["ink"][0]         # #1a1226 deep bog pocket
    c_pm = R["ink"][1]         # #2b203f stagnant plum-peat mire
    c_ms = R["moss"][1]        # #3a4526 olive peat-moss mat
    c_sc = R["moss"][2]        # #566432 bog-scum leaf
    c_gs = R["moss"][3]        # #768644 sparse 1px marsh-gas glint (shared across b00 and b01..b15!)

    m_mire_a: AnimMotif = (
        ((0, 1, c_ms), (1, 0, c_ms), (2, 0, c_sc), (2, 1, c_pm), (1, 1, c_vd), (3, 1, c_ms)),
        ((0, 1, c_ms), (1, 0, c_sc), (2, 0, c_gs), (3, 0, c_ms), (1, 1, c_vd), (2, 1, c_ms)),
        ((0, 1, c_sc), (1, 0, c_sc), (2, 0, c_gs), (3, 1, c_sc), (1, 1, c_vd), (2, 1, c_pm)),
        ((1, 0, c_ms), (2, 0, c_sc), (3, 1, c_gs), (4, 1, c_ms), (2, 1, c_vd)),
        ((1, 0, c_ms), (2, 1, c_sc), (3, 1, c_ms), (4, 1, c_pm), (1, 1, c_vd)),
        ((0, 1, c_pm), (1, 1, c_vd), (2, 0, c_ms), (2, 1, c_sc), (3, 1, c_ms)),
        ((0, 1, c_ms), (1, 0, c_pm), (2, 0, c_sc), (1, 1, c_vd), (2, 1, c_ms)),
        ((0, 1, c_ms), (1, 0, c_sc), (2, 0, c_ms), (3, 1, c_pm), (1, 1, c_vd)),
    )
    m_mire_b: AnimMotif = (
        ((0, 0, c_ms), (1, 0, c_sc), (1, 1, c_pm), (2, 1, c_vd), (3, 0, c_ms)),
        ((0, 0, c_ms), (1, 0, c_gs), (2, 0, c_sc), (1, 1, c_ms), (2, 1, c_vd)),
        ((0, 0, c_sc), (1, 0, c_sc), (2, 1, c_gs), (3, 1, c_ms), (1, 1, c_vd)),
        ((1, 0, c_pm), (2, 1, c_sc), (3, 1, c_ms), (2, 0, c_vd)),
        ((1, 0, c_ms), (1, 1, c_sc), (2, 1, c_pm), (2, 0, c_vd)),
        ((0, 0, c_pm), (1, 1, c_ms), (2, 1, c_vd), (2, 0, c_sc)),
        ((0, 0, c_ms), (1, 0, c_pm), (1, 1, c_vd), (2, 0, c_ms)),
        ((0, 0, c_ms), (1, 0, c_sc), (2, 0, c_gs), (1, 1, c_vd)),
    )
    return (m_mire_a, m_mire_b, m_mire_a, m_mire_b)


def _check_cross_liquid_correlations(masters_by_id: dict[str, Image.Image]) -> None:
    ids = list(masters_by_id.keys())
    vecs: dict[str, list[float]] = {}
    for tid, im in masters_by_id.items():
        px = im.load()
        assert px is not None
        vals = [_rgb_to_oklab_l100(*px[x, y][:3]) for y in range(16) for x in range(16)]
        mu = sum(vals) / 256.0
        sd = math.sqrt(sum((v - mu) ** 2 for v in vals) / 256.0) or 1.0
        vecs[tid] = [(v - mu) / sd for v in vals]

    max_r = -1.0
    max_pair = ("", "")
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = vecs[ids[i]], vecs[ids[j]]
            r = sum(a[k] * b[k] for k in range(256)) / 256.0
            if abs(r) > max_r:
                max_r = abs(r)
                max_pair = (ids[i], ids[j])
    assert max_r < 0.40, f"Cross-liquid b00 correlation too high: {max_pair} |r|={max_r:.3f} >= 0.40!"
    print(f"  [CORR-PASS] Max pairwise |r| across 7 T02 liquids = {max_r:.3f} ({max_pair[0]} vs {max_pair[1]})")


def main() -> int:
    R = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)
    grass_16 = Image.open(ANCHORS_DIR / "bg_grass_16.png").convert("RGBA")
    stone_16 = Image.open(ANCHORS_DIR / "bg_stone_16.png").convert("RGBA")

    masters_dir = OUT_ROOT / "masters"
    cells_root = OUT_ROOT / "cells"
    qa_dir = OUT_ROOT / "qa"
    masters_dir.mkdir(parents=True, exist_ok=True)
    cells_root.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    targets = [
        (
            "beodeul_liquid_molten_lava",
            "Volcanic Crust & Molten Magma",
            8,
            8,
            101,
            "natural",
            "calm",
            build_broad_lava_domes_64(R, seed=131),
            BasinRimSpec(
                lip_light=R["cream"][2],     # #ab9a78 warm volcanic N inner crown (exact gold_dungeon_lava match!)
                lip_mid=R["soil"][2],        # #604034 continuous scorched-earth outer bevel
                lip_dark=R["soil"][1],       # #44282a dark basalt rim shadow
                face_top=R["soil"][3],       # #7e5c44 warm rocky N cliff top
                face_mid=R["darkwood"][3],   # #462a28 basalt cliff mid
                face_dark=R["darkwood"][2],  # #331e22 deep volcanic pit wall
                waterline=R["orange"][0],    # #4a2028 molten slag collar
                foam=R["orange"][3],
                joint_period=6,
            ),
        ),
        (
            "beodeul_liquid_crimson_eclipse",
            "Crimson Eclipse Ritual Abyss",
            8,
            8,
            202,
            "ashlar",
            "calm",
            build_stratified_liquid_sequence(
                8, R["maple"][0], R["ink"][1], make_crimson_eclipse_motifs(R), seed=241, under_count_inner=24
            ),
            BasinRimSpec(
                lip_light=R["asphalt"][4],
                lip_mid=R["asphalt"][3],
                lip_dark=R["ink"][0],
                face_top=R["ink"][2],
                face_mid=R["ink"][1],
                face_dark=R["asphalt"][0],
                waterline=R["asphalt"][0],
                foam=R["maple"][2],
                joint_period=8,
            ),
        ),
        (
            "beodeul_liquid_moonlit_mirror",
            "Moonlit Sanctuary Mirror",
            8,
            8,
            303,
            "ashlar",
            "calm",
            build_stratified_liquid_sequence(
                8, R["navy"][1], R["navy"][2], make_moonlit_mirror_motifs(R), seed=353, under_count_inner=24
            ),
            BasinRimSpec(
                lip_light=R["coolwhite"][2],
                lip_mid=R["coolwhite"][0],
                lip_dark=R["asphalt"][1],
                face_top=R["asphalt"][3],
                face_mid=R["ink"][2],
                face_dark=R["navy"][0],
                waterline=R["navy"][0],
                foam=R["tile"][3],
                joint_period=8,
            ),
        ),
        (
            "beodeul_water_starlight_mana",
            "Starlight Arcane Mana Spring",
            12,
            8,
            404,
            "ashlar",
            "calm",
            build_stratified_liquid_sequence(
                12, R["blue"][1], R["glass"][2], make_starlight_mana_motifs(R), seed=467, under_count_inner=24
            ),
            BasinRimSpec(
                lip_light=R["coolwhite"][4],
                lip_mid=R["coolwhite"][2],
                lip_dark=R["asphalt"][2],
                face_top=R["coolwhite"][1],
                face_mid=R["asphalt"][3],
                face_dark=R["blue"][0],
                waterline=R["blue"][0],
                foam=R["glass"][4],
                joint_period=8,
            ),
        ),
        (
            "beodeul_liquid_dungeon_canal",
            "Cut-Stone Dungeon Canal",
            8,
            8,
            505,
            "ashlar",
            "flow",
            build_laminar_canal_64(R, seed=571),
            BasinRimSpec(
                lip_light=R["flagstone"][4],
                lip_mid=R["flagstone"][3],
                lip_dark=R["concrete"][0],
                face_top=R["flagstone"][2],
                face_mid=R["moss"][1],
                face_dark=R["moss"][0],
                waterline=R["teal"][0],
                foam=R["teal"][2],
                joint_period=8,
            ),
        ),
        (
            "beodeul_liquid_acid_slime",
            "Alchemical Toxic Acid Vat",
            8,
            8,
            606,
            "ashlar",
            "calm",
            build_stratified_liquid_sequence(
                8, R["foliage"][1], R["foliage"][2], make_acid_slime_motifs(R), seed=683, under_count_inner=26
            ),
            BasinRimSpec(
                lip_light=R["asphalt"][4],
                lip_mid=R["asphalt"][3],
                lip_dark=R["asphalt"][0],
                face_top=R["asphalt"][2],
                face_mid=R["asphalt"][1],
                face_dark=R["foliage"][0],
                waterline=R["foliage"][0],
                foam=R["lawn"][3],
                joint_period=8,
            ),
        ),
        (
            "beodeul_liquid_poison_mire",
            "Stagnant Poison Bog Mire",
            8,
            8,
            707,
            "natural",
            "calm",
            build_stratified_liquid_sequence(
                8, R["moss"][0], R["soil"][0], make_poison_mire_motifs(R), seed=797, under_count_inner=26
            ),
            BasinRimSpec(
                lip_light=R["soil"][3],      # #7e5c44 continuous muted peat-earth crown (zero neon olive dashes!)
                lip_mid=R["soil"][2],        # #604034 continuous peat-brown outer bevel & corner rounding
                lip_dark=R["soil"][1],       # #44282a peat undercut shadow
                face_top=R["moss"][1],       # #3a4526 subtle low-contrast damp moss on inner N bank
                face_mid=R["soil"][1],       # #44282a dark peat bank
                face_dark=R["soil"][0],      # #2a1a24 deep bog undercut
                waterline=R["ink"][0],       # #1a1226 stagnant mire collar
                foam=R["moss"][2],
                joint_period=6,
            ),
        ),
    ]

    manifest_entries: list[dict[str, object]] = []
    f0_by_id: dict[str, Image.Image] = {}
    total_masters = 0

    for tid, title, n_frames, fps, seed, style, flow_mode, masters, rim in targets:
        f0_by_id[tid] = masters[0]
        frames_cells: list[tuple[dict[int, Image.Image], list[Image.Image]]] = []
        master_paths: list[Path] = []

        for f, master in enumerate(masters):
            master_path = masters_dir / f"{tid}-f{f}.png"
            master.save(master_path, compress_level=1)
            master_paths.append(master_path)
            total_masters += 1

            cells, bodies = synthesize_basin_47(
                master,
                rim,
                frame_idx=f,
                n_frames=n_frames,
                seed=seed,
                foam_Animated=False,
                style=style,
                flow_mode=flow_mode,
                recessed_collar=(style == "ashlar"),
                organic_pit_rim=(style == "natural"),
            )
            f_dir = cells_root / tid / f"f{f}"
            f_dir.mkdir(parents=True, exist_ok=True)
            for m, c_im in cells.items():
                c_im.save(f_dir / f"m{m:03d}.png", compress_level=1)
            for bi, b_im in enumerate(bodies):
                b_im.save(f_dir / f"b{bi:02d}.png", compress_level=1)
            frames_cells.append((cells, bodies))

        audit_pixel_liquid_sequence(tid, master_paths, allowed_rgb)

        qa_rel = f"qa/{tid}.png"
        qa_path = OUT_ROOT / qa_rel
        qa_card = render_dual_context_qa_card(tid, title, frames_cells, grass_16, stone_16)
        qa_card.save(qa_path)
        qa_sha = pixel_sha256(qa_path)

        master_rels = [f"masters/{tid}-f{f}.png" for f in range(n_frames)]
        manifest_entries.append(
            {
                "id": tid,
                "frames": n_frames,
                "fps": fps,
                "style": style,
                "flowMode": flow_mode,
                "qaCard": qa_rel,
                "qaCardSha256": qa_sha,
                "sha256": qa_sha,
                "masters": master_rels,
                "masterSha256s": {rel: pixel_sha256(OUT_ROOT / rel) for rel in master_rels},
                "cellsSha256": compute_terrain_cells_digest(cells_root, tid, n_frames),
            }
        )
        print(
            f"[OK] {tid} ({n_frames}f @ {fps}fps, style={style}, flow={flow_mode}) -> {qa_rel} sha={qa_sha[:12]}"
        )

    _check_cross_liquid_correlations(f0_by_id)

    manifest_path = OUT_ROOT / "manifest.json"
    manifest_path.write_text(
        json.dumps({"terrains": manifest_entries}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated {total_masters} masters across {len(targets)} liquids.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
