#!/usr/bin/env python3
"""T01 (Cycle-4 Pixel-Art Hydrological Primitives) — 7 Natural Waters & Coastal Streams.

Generates:
  - tiledata/beodeul-terrain-overhaul/t01/masters/<autotileId>-f<0..F-1>.png (60 frames total)
  - tiledata/beodeul-terrain-overhaul/t01/cells/<autotileId>/f<0..F-1>/m<000..255>.png + b<00..15>.png
  - tiledata/beodeul-terrain-overhaul/t01/qa/<autotileId>.png
  - tiledata/beodeul-terrain-overhaul/t01/manifest.json

Cycle-4 Architecture:
  - Calm, open 16-bit water surfaces (72%-86% primary + subtle low-dL depth undertone),
    modeled on `beodeul_canal_lake_47` (`gold_canal_water`).
  - Disjoint Seam-Straddling (`Family S`) + Stratified Interior (`Family I`) un-clipped pixel-art
    brook current ribbons, deep-sea crescent swells, jade pond reflections, mottled peat/duckweed
    clusters, lacy coastal surf arcs, mountain rapid V-wake riffles, and delicate hot-spring
    mineral wisps (~8%-11% warm cream/pearl over ~86% milky aquamarine).
  - Exact 0px border mismatch, zero `d=0->1` / `d=1->2` collar cliffs, constant per-subcell
    per-frame highlight counts, `flowD <= 1`, `top2_fft_share <= 0.30`, `dirMax <= 0.25`.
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
    audit_pixel_liquid_sequence,
    build_stratified_liquid_sequence,
    load_ramps,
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
OUT_ROOT = ROOT / "tiledata" / "beodeul-terrain-overhaul" / "t01"


# ---------------------------------------------------------------------------
# 7 Distinct Natural Water Pixel-Art Motif Builders
# ---------------------------------------------------------------------------


def make_clear_brook_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """2D sinuous brook current wavelets (smooth wave-packet swell +1px/step, zero 5->0 snap!)."""
    c_tr = R["teal"][1]        # brook pebble-shadow trough
    c_md = R["glass"][3]       # clear cyan-teal wavelet body
    c_hi = R["glass"][5]       # sunlit turquoise crest
    c_sp = R["glass"][6]       # crisp 1px brook sparkle

    m_brook_a: AnimMotif = (
        ((0, 0, c_md), (1, 0, c_md), (1, 1, c_tr)),
        ((0, 0, c_md), (1, 0, c_hi), (2, 1, c_md), (1, 1, c_tr)),
        ((1, 0, c_hi), (2, 0, c_sp), (3, 1, c_md), (2, 1, c_tr)),
        ((1, 0, c_md), (2, 0, c_hi), (3, 1, c_sp), (4, 1, c_md), (2, 1, c_tr)),
        ((2, 0, c_md), (3, 1, c_hi), (4, 1, c_hi), (3, 0, c_tr)),
        ((3, 1, c_md), (4, 1, c_md), (3, 0, c_tr)),
        ((2, 1, c_md), (3, 1, c_tr)),
        ((1, 0, c_md), (2, 1, c_tr)),
    )
    m_brook_b: AnimMotif = (
        ((0, 1, c_md), (1, 0, c_md), (1, 1, c_tr)),
        ((0, 1, c_md), (1, 0, c_hi), (2, 0, c_md), (1, 1, c_tr)),
        ((1, 0, c_hi), (2, 0, c_sp), (3, 1, c_md), (2, 1, c_tr)),
        ((1, 0, c_md), (2, 0, c_hi), (3, 0, c_sp), (4, 1, c_md), (2, 1, c_tr)),
        ((2, 0, c_md), (3, 0, c_hi), (4, 1, c_hi), (3, 1, c_tr)),
        ((3, 0, c_md), (4, 1, c_md), (3, 1, c_tr)),
        ((2, 0, c_md), (3, 1, c_tr)),
        ((1, 0, c_md), (1, 1, c_tr)),
    )
    return (m_brook_a, m_brook_b, m_brook_a, m_brook_b)


def make_deep_sea_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """Curved 3/4 ocean crescent swells & troughs (zero 45-degree barber-pole stripes!)."""
    c_tr = R["navy"][0]        # deep ocean trough
    c_md = R["blue"][2]        # sapphire swell slope
    c_hi = R["blue"][3]        # ocean ridge
    c_cr = R["tile"][4]        # slate-blue whitecap glint

    m_swell_a: AnimMotif = (
        ((0, 1, c_md), (1, 0, c_md), (2, 0, c_hi), (3, 0, c_md), (4, 1, c_md), (1, 1, c_tr), (2, 1, c_tr), (3, 1, c_tr)),
        ((0, 1, c_md), (1, 0, c_hi), (2, 0, c_cr), (3, 0, c_hi), (4, 1, c_md), (1, 1, c_tr), (2, 1, c_tr), (3, 1, c_tr)),
        ((0, 1, c_hi), (1, 0, c_hi), (2, 0, c_cr), (3, 0, c_cr), (4, 1, c_hi), (1, 1, c_tr), (2, 1, c_tr), (3, 1, c_tr)),
        ((1, 0, c_md), (2, 0, c_hi), (3, 0, c_cr), (4, 1, c_hi), (5, 1, c_md), (2, 1, c_tr), (3, 1, c_tr)),
        ((1, 0, c_md), (2, 0, c_hi), (3, 0, c_hi), (4, 1, c_md), (2, 1, c_tr), (3, 1, c_tr)),
        ((0, 1, c_md), (1, 1, c_md), (2, 0, c_hi), (3, 0, c_md), (2, 1, c_tr), (3, 1, c_tr)),
        ((0, 1, c_md), (1, 0, c_md), (2, 0, c_hi), (3, 1, c_md), (1, 1, c_tr), (2, 1, c_tr)),
        ((0, 1, c_md), (1, 0, c_hi), (2, 0, c_hi), (3, 0, c_md), (4, 1, c_md), (2, 1, c_tr)),
    )
    m_swell_b: AnimMotif = (
        ((0, 0, c_md), (1, 1, c_hi), (2, 1, c_md), (3, 0, c_md), (1, 2, c_tr), (2, 2, c_tr)),
        ((0, 0, c_md), (1, 1, c_hi), (2, 1, c_cr), (3, 0, c_hi), (1, 2, c_tr), (2, 2, c_tr)),
        ((0, 0, c_hi), (1, 1, c_cr), (2, 1, c_hi), (3, 0, c_hi), (4, 0, c_md), (1, 2, c_tr), (2, 2, c_tr)),
        ((1, 1, c_hi), (2, 1, c_cr), (3, 0, c_hi), (4, 0, c_md), (2, 2, c_tr)),
        ((1, 1, c_md), (2, 1, c_hi), (3, 0, c_md), (2, 2, c_tr)),
        ((0, 0, c_md), (1, 1, c_md), (2, 1, c_hi), (3, 0, c_md), (1, 2, c_tr)),
        ((0, 0, c_md), (1, 1, c_md), (2, 1, c_md), (3, 0, c_hi), (2, 2, c_tr)),
        ((0, 0, c_md), (1, 1, c_hi), (2, 1, c_hi), (3, 0, c_md), (1, 2, c_tr)),
    )
    return (m_swell_a, m_swell_b, m_swell_a, m_swell_b)


def make_jade_pond_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """Gentle 2D curved oval/crescent jade sanctuary reflections (symmetric calm sway -> flowD=0!)."""
    c_dp = R["green"][0]       # deep jade shadow
    c_md = R["teal"][2]        # soft celadon-jade ripple
    c_hi = R["teal"][3]        # bright jade reflection
    c_mn = R["teal"][4]        # mint shimmer highlight (present on all 8 frames!)

    m_jade_a: AnimMotif = (
        ((0, 1, c_md), (1, 0, c_md), (2, 0, c_hi), (3, 1, c_md), (1, 1, c_dp), (2, 1, c_dp)),
        ((0, 1, c_md), (1, 0, c_hi), (2, 0, c_mn), (3, 0, c_hi), (4, 1, c_md), (1, 1, c_dp), (2, 1, c_dp)),
        ((0, 1, c_hi), (1, 0, c_hi), (2, 0, c_mn), (3, 0, c_hi), (4, 1, c_hi), (1, 1, c_dp), (2, 1, c_dp)),
        ((0, 1, c_md), (1, 0, c_hi), (2, 0, c_hi), (3, 0, c_mn), (4, 1, c_md), (2, 1, c_dp), (3, 1, c_dp)),
        ((1, 0, c_md), (2, 0, c_hi), (3, 0, c_md), (4, 1, c_md), (2, 1, c_dp)),
        ((0, 1, c_md), (1, 1, c_md), (2, 0, c_hi), (3, 1, c_md), (2, 1, c_dp)),
        ((0, 1, c_md), (1, 0, c_md), (2, 0, c_hi), (3, 1, c_md), (1, 1, c_dp)),
        ((0, 1, c_md), (1, 0, c_hi), (2, 0, c_hi), (3, 1, c_md), (1, 1, c_dp), (2, 1, c_dp)),
    )
    m_jade_b: AnimMotif = (
        ((0, 0, c_md), (1, 1, c_hi), (2, 1, c_md), (3, 0, c_md), (1, 2, c_dp), (2, 2, c_dp)),
        ((0, 0, c_md), (1, 1, c_hi), (2, 1, c_mn), (3, 0, c_hi), (1, 2, c_dp), (2, 2, c_dp)),
        ((0, 0, c_hi), (1, 1, c_mn), (2, 1, c_hi), (3, 0, c_hi), (4, 0, c_md), (1, 2, c_dp), (2, 2, c_dp)),
        ((1, 1, c_hi), (2, 1, c_mn), (3, 0, c_hi), (4, 0, c_md), (2, 2, c_dp)),
        ((1, 1, c_md), (2, 1, c_hi), (3, 0, c_md), (2, 2, c_dp)),
        ((0, 0, c_md), (1, 1, c_md), (2, 1, c_hi), (3, 0, c_md), (1, 2, c_dp)),
        ((0, 0, c_md), (1, 1, c_md), (2, 1, c_md), (3, 0, c_hi), (2, 2, c_dp)),
        ((0, 0, c_md), (1, 1, c_hi), (2, 1, c_hi), (3, 0, c_md), (1, 2, c_dp)),
    )
    return (m_jade_a, m_jade_b, m_jade_a, m_jade_b)


def make_marsh_bog_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """2D irregular mottled duckweed clusters & murky peat eddies (steady chartreuse tone!)."""
    c_pt = R["darkwood"][2]    # dark peat eddy
    c_ms = R["moss"][2]        # olive marsh moss
    c_dw = R["lawn"][2]        # duckweed cluster leaf
    c_ch = R["moss"][4]        # pale chartreuse gas/duckweed highlight

    m_duck_a: AnimMotif = (
        ((0, 1, c_ms), (1, 0, c_ms), (2, 0, c_dw), (2, 1, c_ms), (1, 1, c_pt), (3, 1, c_ms)),
        ((0, 1, c_ms), (1, 0, c_dw), (2, 0, c_ch), (3, 0, c_ms), (1, 1, c_pt), (2, 1, c_ms)),
        ((0, 1, c_dw), (1, 0, c_dw), (2, 0, c_ch), (3, 1, c_dw), (1, 1, c_pt), (2, 1, c_pt)),
        ((1, 0, c_ms), (2, 0, c_dw), (3, 1, c_ch), (4, 1, c_ms), (2, 1, c_pt)),
        ((1, 0, c_ms), (2, 1, c_dw), (3, 1, c_ms), (4, 1, c_ms), (1, 1, c_pt)),
        ((0, 1, c_ms), (1, 1, c_pt), (2, 0, c_ms), (2, 1, c_dw), (3, 1, c_ms)),
        ((0, 1, c_ms), (1, 0, c_ms), (2, 0, c_dw), (1, 1, c_pt), (2, 1, c_ms)),
        ((0, 1, c_ms), (1, 0, c_dw), (2, 0, c_ms), (3, 1, c_ms), (1, 1, c_pt)),
    )
    m_duck_b: AnimMotif = (
        ((0, 0, c_ms), (1, 0, c_dw), (1, 1, c_ms), (2, 1, c_pt), (3, 0, c_ms)),
        ((0, 0, c_ms), (1, 0, c_ch), (2, 0, c_dw), (1, 1, c_ms), (2, 1, c_pt)),
        ((0, 0, c_dw), (1, 0, c_dw), (2, 1, c_ch), (3, 1, c_ms), (1, 1, c_pt)),
        ((1, 0, c_ms), (2, 1, c_dw), (3, 1, c_ms), (2, 0, c_pt)),
        ((1, 0, c_ms), (1, 1, c_dw), (2, 1, c_ms), (2, 0, c_pt)),
        ((0, 0, c_ms), (1, 1, c_ms), (2, 1, c_pt), (2, 0, c_dw)),
        ((0, 0, c_ms), (1, 0, c_ms), (1, 1, c_pt), (2, 0, c_ms)),
        ((0, 0, c_ms), (1, 0, c_dw), (2, 0, c_ch), (1, 1, c_pt)),
    )
    return (m_duck_a, m_duck_b, m_duck_a, m_duck_b)


def make_surf_foam_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """Scalloped curved lacy turquoise coastal surf ribbons (zero straight barber-pole!)."""
    c_tr = R["teal"][1]        # reef trough shadow
    c_aq = R["glass"][5]       # bright coastal aquamarine swell
    c_ic = R["glass"][6]       # pale seafoam lace
    c_wh = R["white"][4]       # crisp white surf crest (steady across all 8 frames!)

    m_surf_a: AnimMotif = (
        ((0, 1, c_aq), (1, 0, c_aq), (2, 0, c_ic), (3, 1, c_aq), (1, 1, c_tr), (2, 1, c_tr)),
        ((0, 1, c_aq), (1, 0, c_ic), (2, 0, c_wh), (3, 0, c_ic), (4, 1, c_aq), (1, 1, c_tr), (2, 1, c_tr)),
        ((0, 1, c_ic), (1, 0, c_wh), (2, 0, c_ic), (3, 0, c_wh), (4, 1, c_ic), (1, 1, c_tr), (2, 1, c_tr), (3, 1, c_tr)),
        ((1, 0, c_aq), (2, 0, c_ic), (3, 0, c_wh), (4, 1, c_ic), (5, 1, c_aq), (2, 1, c_tr), (3, 1, c_tr)),
        ((1, 0, c_aq), (2, 0, c_ic), (3, 1, c_ic), (4, 1, c_aq), (2, 1, c_tr)),
        ((0, 2, c_aq), (1, 1, c_ic), (2, 1, c_aq), (3, 1, c_aq), (2, 2, c_tr)),
        ((0, 1, c_aq), (1, 1, c_aq), (2, 0, c_ic), (3, 1, c_aq), (1, 2, c_tr)),
        ((0, 1, c_aq), (1, 0, c_ic), (2, 0, c_ic), (3, 1, c_aq), (2, 1, c_tr)),
    )
    m_surf_b: AnimMotif = (
        ((0, 0, c_aq), (1, 1, c_ic), (2, 1, c_aq), (3, 0, c_aq), (1, 2, c_tr)),
        ((0, 0, c_aq), (1, 1, c_wh), (2, 1, c_ic), (3, 0, c_ic), (1, 2, c_tr), (2, 2, c_tr)),
        ((0, 0, c_ic), (1, 1, c_ic), (2, 1, c_wh), (3, 0, c_ic), (4, 0, c_aq), (1, 2, c_tr), (2, 2, c_tr)),
        ((1, 1, c_ic), (2, 1, c_wh), (3, 0, c_ic), (4, 0, c_aq), (2, 2, c_tr)),
        ((1, 1, c_aq), (2, 1, c_ic), (3, 0, c_aq), (2, 2, c_tr)),
        ((0, 0, c_aq), (1, 1, c_aq), (2, 1, c_ic), (3, 0, c_aq), (1, 2, c_tr)),
        ((0, 0, c_aq), (1, 1, c_aq), (2, 1, c_aq), (3, 0, c_ic), (2, 2, c_tr)),
        ((0, 0, c_aq), (1, 1, c_ic), (2, 1, c_ic), (3, 0, c_aq), (1, 2, c_tr)),
    )
    return (m_surf_a, m_surf_b, m_surf_a, m_surf_b)


def make_mountain_rapid_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """2D V-wake riffles & broken whitewater streaks (fade at downstream tip -> flowD <= 1!)."""
    c_ed = R["navy"][1]        # submerged granite eddy shadow
    c_cy = R["glass"][4]       # rapid turquoise wake
    c_fm = R["glass"][6]       # aerated cyan-white spray
    c_wh = R["white"][4]       # whitewater crest

    m_wake_a: AnimMotif = (
        ((0, 1, c_cy), (1, 0, c_cy), (1, 2, c_cy), (1, 1, c_ed)),
        ((0, 1, c_fm), (1, 1, c_wh), (2, 0, c_fm), (2, 2, c_cy), (2, 1, c_ed)),
        ((1, 1, c_fm), (2, 1, c_wh), (3, 0, c_fm), (3, 2, c_fm), (3, 1, c_ed)),
        ((1, 1, c_cy), (2, 1, c_fm), (3, 1, c_wh), (4, 0, c_fm), (3, 2, c_ed)),
        ((2, 1, c_cy), (3, 1, c_fm), (3, 0, c_cy), (3, 2, c_cy), (2, 0, c_ed)),
        ((1, 1, c_cy), (2, 1, c_cy), (3, 0, c_cy), (2, 2, c_ed)),
        ((1, 1, c_cy), (2, 0, c_cy), (2, 2, c_cy), (1, 2, c_ed)),
        ((0, 1, c_cy), (1, 1, c_cy), (2, 0, c_cy), (1, 2, c_ed)),
    )
    m_wake_b: AnimMotif = (
        ((0, 0, c_cy), (1, 1, c_cy), (2, 0, c_cy), (1, 2, c_ed)),
        ((0, 0, c_fm), (1, 1, c_wh), (2, 0, c_fm), (2, 2, c_cy), (2, 1, c_ed)),
        ((1, 1, c_fm), (2, 1, c_wh), (3, 0, c_fm), (3, 2, c_cy), (3, 1, c_ed)),
        ((1, 1, c_cy), (2, 1, c_fm), (3, 1, c_wh), (3, 0, c_fm), (2, 2, c_ed)),
        ((2, 1, c_cy), (3, 1, c_fm), (3, 0, c_cy), (2, 2, c_ed)),
        ((1, 1, c_cy), (2, 1, c_cy), (3, 0, c_cy), (2, 2, c_ed)),
        ((1, 1, c_cy), (2, 0, c_cy), (1, 2, c_ed)),
        ((0, 0, c_cy), (1, 1, c_cy), (1, 2, c_ed)),
    )
    return (m_wake_a, m_wake_b, m_wake_a, m_wake_b)


def make_hot_spring_motifs(R: dict[str, list[Color]]) -> tuple[AnimMotif, ...]:
    """12-frame milky-aquamarine hot spring with delicate ~9% warm cream/pearl upwelling wisps!"""
    c_aq = R["glass"][4]       # deeper aquamarine upwelling core
    c_mk = R["glass"][6]       # milky pale-cyan veil
    c_cr = R["cream"][4]       # delicate sulfur-mineral cream wisp
    c_pr = R["cream"][5]       # bright pearl highlight (steady on all 12 frames!)

    # Thin curved upwelling mineral wisps (~2-3 cream pixels per active wisp -> ~9% total cream share!)
    m_wisp_a: AnimMotif = (
        ((1, 0, c_mk), (2, 1, c_mk), (1, 1, c_aq)),
        ((0, 1, c_mk), (1, 0, c_cr), (2, 0, c_mk), (1, 1, c_aq)),
        ((0, 1, c_mk), (1, 0, c_pr), (2, 0, c_cr), (3, 1, c_mk), (1, 1, c_aq)),
        ((0, 1, c_cr), (1, 0, c_cr), (2, 0, c_pr), (3, 1, c_mk), (2, 1, c_aq)),
        ((1, 0, c_mk), (2, 0, c_cr), (3, 1, c_cr), (2, 1, c_aq)),
        ((1, 0, c_mk), (2, 1, c_mk), (3, 1, c_mk), (1, 1, c_aq)),
        ((0, 1, c_mk), (1, 1, c_mk), (2, 0, c_aq)),
        ((0, 0, c_mk), (1, 0, c_cr), (2, 1, c_mk), (1, 1, c_aq)),
        ((0, 0, c_mk), (1, 0, c_pr), (2, 1, c_cr), (1, 1, c_aq)),
        ((1, 0, c_cr), (2, 1, c_mk), (1, 1, c_aq)),
        ((1, 0, c_mk), (2, 0, c_mk), (2, 1, c_aq)),
        ((0, 1, c_mk), (1, 0, c_mk), (1, 1, c_aq)),
    )
    m_wisp_b: AnimMotif = (
        ((0, 0, c_mk), (1, 1, c_mk), (1, 0, c_aq)),
        ((0, 0, c_mk), (1, 1, c_cr), (2, 0, c_mk), (1, 0, c_aq)),
        ((0, 0, c_cr), (1, 1, c_pr), (2, 0, c_mk), (2, 1, c_aq)),
        ((1, 1, c_cr), (2, 0, c_pr), (3, 0, c_mk), (1, 0, c_aq)),
        ((1, 1, c_mk), (2, 0, c_cr), (3, 0, c_mk), (2, 1, c_aq)),
        ((1, 1, c_mk), (2, 0, c_mk), (1, 0, c_aq)),
        ((0, 0, c_mk), (1, 1, c_mk), (2, 1, c_aq)),
        ((0, 1, c_mk), (1, 0, c_cr), (2, 0, c_mk), (1, 1, c_aq)),
        ((0, 1, c_mk), (1, 0, c_pr), (2, 0, c_cr), (2, 1, c_aq)),
        ((1, 0, c_cr), (2, 0, c_mk), (1, 1, c_aq)),
        ((1, 0, c_mk), (2, 1, c_mk), (1, 1, c_aq)),
        ((0, 0, c_mk), (1, 1, c_mk), (2, 0, c_aq)),
    )
    return (m_wisp_a, m_wisp_b, m_wisp_a, m_wisp_b, m_wisp_a, m_wisp_b)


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
    print(f"  [CORR-PASS] Max pairwise |r| across 7 T01 waters = {max_r:.3f} ({max_pair[0]} vs {max_pair[1]})")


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
            "beodeul_water_clear_brook",
            "Clear Cyan-Teal Brook",
            8,
            8,
            101,
            "natural",
            "flow",
            build_stratified_liquid_sequence(
                8, R["teal"][2], R["glass"][2], make_clear_brook_motifs(R), seed=113, under_count_inner=26
            ),
            BasinRimSpec(
                lip_light=R["earth"][4],
                lip_mid=R["earth"][3],
                lip_dark=R["earth"][0],
                face_top=R["earth"][2],
                face_mid=R["earth"][1],
                face_dark=R["earth"][0],
                waterline=R["glass"][3],
                foam=R["glass"][5],
                joint_period=6,
            ),
        ),
        (
            "beodeul_water_deep_sea",
            "Deep Sapphire-Navy Ocean",
            8,
            8,
            202,
            "natural",
            "calm",
            build_stratified_liquid_sequence(
                8, R["navy"][1], R["blue"][1], make_deep_sea_motifs(R), seed=227, under_count_inner=28
            ),
            BasinRimSpec(
                lip_light=R["tarmac"][4],
                lip_mid=R["tarmac"][3],
                lip_dark=R["asphalt"][1],
                face_top=R["tarmac"][2],
                face_mid=R["tarmac"][1],
                face_dark=R["asphalt"][1],
                waterline=R["navy"][1],
                foam=R["blue"][3],
                joint_period=8,
            ),
        ),
        (
            "beodeul_water_jade_pond",
            "Tranquil Jade Sanctuary Pond",
            8,
            8,
            303,
            "ashlar",
            "calm",
            build_stratified_liquid_sequence(
                8, R["teal"][1], R["green"][1], make_jade_pond_motifs(R), seed=349, under_count_inner=26
            ),
            BasinRimSpec(
                lip_light=R["flagstone"][4],
                lip_mid=R["flagstone"][3],
                lip_dark=R["concrete"][0],
                face_top=R["flagstone"][2],
                face_mid=R["moss"][1],
                face_dark=R["moss"][0],
                waterline=R["green"][0],
                foam=R["teal"][3],
                joint_period=8,
            ),
        ),
        (
            "beodeul_water_marsh_bog",
            "Murky Olive-Peat Marsh Bog",
            8,
            8,
            404,
            "natural",
            "calm",
            build_stratified_liquid_sequence(
                8, R["moss"][1], R["moss"][0], make_marsh_bog_motifs(R), seed=463, under_count_inner=30
            ),
            BasinRimSpec(
                lip_light=R["soil"][3],
                lip_mid=R["darkwood"][5],
                lip_dark=R["darkwood"][2],
                face_top=R["soil"][2],
                face_mid=R["soil"][2],
                face_dark=R["darkwood"][3],
                waterline=R["moss"][1],
                foam=R["moss"][2],
                joint_period=5,
            ),
        ),
        (
            "beodeul_water_surf_foam",
            "Coastal Turquoise Surf & Reef",
            8,
            8,
            505,
            "natural",
            "calm",
            build_stratified_liquid_sequence(
                8, R["teal"][2], R["teal"][3], make_surf_foam_motifs(R), seed=587, under_count_inner=28
            ),
            BasinRimSpec(
                lip_light=R["cream"][3],
                lip_mid=R["cream"][2],
                lip_dark=R["earth"][2],
                face_top=R["earth"][5],
                face_mid=R["earth"][4],
                face_dark=R["cream"][1],
                waterline=R["teal"][3],
                foam=R["white"][4],
                joint_period=7,
            ),
        ),
        (
            "beodeul_water_mountain_rapid",
            "Rushing Mountain Granite Rapid",
            8,
            8,
            606,
            "natural",
            "flow",
            build_stratified_liquid_sequence(
                8, R["tile"][2], R["glass"][3], make_mountain_rapid_motifs(R), seed=691, under_count_inner=28
            ),
            BasinRimSpec(
                lip_light=R["steel"][4],
                lip_mid=R["kuro"][5],
                lip_dark=R["steel"][2],
                face_top=R["steel"][3],
                face_mid=R["steel"][3],
                face_dark=R["steel"][2],
                waterline=R["tile"][3],
                foam=R["glass"][6],
                joint_period=6,
            ),
        ),
        (
            "beodeul_water_hot_spring",
            "Milky Aquamarine Hot Spring",
            12,
            8,
            707,
            "natural",
            "calm",
            build_stratified_liquid_sequence(
                12, R["glass"][5], R["tile"][4], make_hot_spring_motifs(R), seed=809, under_count_inner=26
            ),
            BasinRimSpec(
                lip_light=R["flagstone"][5],
                lip_mid=R["flagstone"][4],
                lip_dark=R["flagstone"][2],
                face_top=R["flagstone"][4],
                face_mid=R["flagstone"][3],
                face_dark=R["flagstone"][2],
                waterline=R["tile"][4],
                foam=R["glass"][6],
                joint_period=8,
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
                foam_Animated=True,
                style=style,
                flow_mode=flow_mode,
            )
            f_dir = cells_root / tid / f"f{f}"
            f_dir.mkdir(parents=True, exist_ok=True)
            for m, c_im in cells.items():
                c_im.save(f_dir / f"m{m:03d}.png", compress_level=1)
            for bi, b_im in enumerate(bodies):
                b_im.save(f_dir / f"b{bi:02d}.png", compress_level=1)
            frames_cells.append((cells, bodies))

        if tid == "beodeul_water_hot_spring":
            cream_set = {R["cream"][3], R["cream"][4], R["cream"][5], R["cream"][6]}
            for f, m_im in enumerate(masters):
                px = m_im.load()
                assert px is not None
                c_share = sum(1 for y in range(64) for x in range(64) if px[x, y] in cream_set) / 4096.0
                assert 0.03 <= c_share <= 0.14, f"{tid} f{f}: cream share {c_share:.1%} outside [3%, 14%]!"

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
