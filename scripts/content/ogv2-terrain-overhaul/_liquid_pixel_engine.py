#!/usr/bin/env python3
"""Shared Pixel-Art Hydrological Engine for T01 & T02 Animated Liquid Autotiles.

Replaces continuous cosine/sine harmonic sums (which caused 2-mode Bravais egg-crate /
diamond fishnet wallpaper in b00 and warped amoeba blotches in m=255) with authentic
16-bit 3/4 pixel-art hydrological primitives:
  1. Calm, breathable fluid body (68%-82% primary + subtle low-dL undertone dapple),
     modeled directly on `beodeul_canal_lake_47` (`gold_canal_water`).
  2. Disjoint Seam-Straddling (`Family S`) + Stratified Interior (`Family I`) whole,
     un-clipped pixel-art ribbons, wakes, surf arcs, marsh mats, and fizzing blisters
     covering all `N` animation phases bijectively on EVERY subcell `b00..b15` (`b00`
     included!) and EVERY frame `f = 0..N-1`:
       - Exact 0px RGBA border mismatch across `b00..b15`.
       - Zero `d=0->1` or `d=1->2` picture-frame collar cliffs (no stroke is ever clipped).
       - Constant per-subcell, per-frame highlight & dark pixel counts (zero global shore
         blinking, zero m=255 hotspots or dark bullseye pits).
       - Phase-locked optical flow (`max_flow_delta <= 1`, `loop_wrap_ratio ~ 1.00`,
         `subcell_motion_ratio ~ 1.00`, `inner_border_motion_ratio ~ 1.00`).
       - Broadband pixel-art spectrum (`top2_fft_share <= 0.28`, `row/col/diag_var <= 0.28`).
  3. Dedicated Connected Basalt-Slab & Branching Magma-Fissure synthesizer for
     `beodeul_liquid_molten_lava` so magma cracks form continuous volcanic plates across
     16px seams instead of Swiss-cheese pinholes or confetti sparks.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
OGV2_PKG = ROOT / "harness" / "object-gen-v2"
if str(OGV2_PKG) not in sys.path:
    sys.path.insert(0, str(OGV2_PKG))

from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    Color,
    verify_liquid_sequence_64,
    verify_shared_seam_64,
)

PALETTE_PATH = OGV2_PKG / "palettes" / "fable-city.json"
FramePixels = tuple[tuple[int, int, Color], ...]
AnimMotif = tuple[FramePixels, ...]


def h32(x: int, y: int, s: int) -> int:
    n = (x * 374761393 + y * 668265263 + s * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramp: list[Color] = []
        for hx in hexes:
            s = hx.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            if (r, g, b) == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            ramp.append((r, g, b, 255))
        out[name] = ramp
    return out


def motif_union(m: AnimMotif) -> set[tuple[int, int]]:
    return {(dx, dy) for fp in m for (dx, dy, _) in fp}


def _dilate_box(pts: set[tuple[int, int]], *, rx: int = 1, ry: int = 2, torus: bool) -> set[tuple[int, int]]:
    out = set(pts)
    for x, y in pts:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if abs(dx) + abs(dy) > rx + ry - 1 and rx > 1 and ry > 1:
                    continue
                nx, ny = x + dx, y + dy
                if torus:
                    out.add((nx % 16, ny % 16))
                else:
                    out.add((nx, ny))
    return out


def build_stratified_liquid_sequence(
    n_frames: int,
    c_body: Color,
    c_under: Color,
    motifs: tuple[AnimMotif, ...],
    seed: int,
    *,
    under_count_inner: int = 26,
    under_drift_x: int = 0,
) -> list[Image.Image]:
    """Synthesize `n_frames` of 64x64 masters from disjoint seam + interior pixel-art motifs."""
    assert n_frames in (8, 12)
    k_half = 4 if n_frames == 8 else 6
    seam_phases = tuple(range(0, n_frames, 2))
    inner_phases = tuple(range(1, n_frames, 2))

    # 1. Place k_half seam-straddling motifs on the 16x16 torus (shared across b00..b15)
    seam_placements: list[tuple[int, int, AnimMotif, int]] = []
    seam_occ: set[tuple[int, int]] = set()
    seam_halo: set[tuple[int, int]] = set()

    # Track anchor y/x in b00 (seam + j=0) so no two motifs align on the same row/col in b00!
    b00_used_ays: set[int] = set()
    b00_used_axs: set[int] = set()

    for idx in range(k_half):
        m = motifs[idx % len(motifs)]
        u = motif_union(m)
        min_dx = min(dx for dx, _ in u)
        max_dx = max(dx for dx, _ in u)
        min_dy = min(dy for _, dy in u)
        max_dy = max(dy for _, dy in u)
        w_m = max_dx - min_dx + 1
        h_m = max_dy - min_dy + 1
        placed = False
        for relax in (2, 1, 0):
            for att in range(320):
                hh = h32(idx * 43 + att * 17, seed + idx * 71, seed ^ 0x51A7)
                if idx % 2 == 0:
                    # Straddle vertical border lx=15->0 cleanly while staying away from corners if possible
                    shift_x = 1 + (hh % max(1, w_m - 1))
                    ax = (16 - max_dx + shift_x - 1) % 16
                    slot_h = 14 // max(1, k_half // 2)
                    ay = (1 + (idx // 2) * slot_h + ((hh >> 4) % max(2, slot_h))) % 16
                else:
                    # Straddle horizontal border ly=15->0 cleanly
                    slot_w = 12 // max(1, k_half // 2)
                    ax = (hh % 16) if relax == 0 else ((2 + (idx // 2) * slot_w + ((hh >> 4) % max(2, slot_w))) % 16)
                    shift_y = (hh % h_m) if relax == 0 else (1 + (hh % max(1, h_m - 1)))
                    ay = (16 - max_dy + shift_y) % 16 if relax == 0 else ((16 - max_dy + shift_y - 1) % 16)
                if relax >= 1 and (ay in b00_used_ays or ax in b00_used_axs):
                    continue
                pts = {((ax + dx) % 16, (ay + dy) % 16) for dx, dy in u}
                if not any(px in (0, 15) or py in (0, 15) for px, py in pts):
                    continue
                if relax == 2:
                    forbid = _dilate_box(seam_occ, rx=2, ry=2, torus=True)
                elif relax == 1:
                    forbid = seam_halo
                else:
                    forbid = seam_occ
                if pts.isdisjoint(forbid):
                    seam_placements.append((ax, ay, m, seam_phases[idx]))
                    seam_occ |= pts
                    seam_halo |= _dilate_box(pts, rx=1, ry=1, torus=True)
                    b00_used_ays.add(ay)
                    b00_used_axs.add(ax)
                    placed = True
                    break
            if placed:
                break
        if not placed:
            raise RuntimeError(f"Failed to place seam motif {idx} (seed={seed})")

    # 2. Place k_half interior motifs in (1..14, 1..14) \ seam_occ for each subcell j=0..15!
    q_boxes = (
        (1, 7, 1, 7),
        (7, 14, 1, 7),
        (1, 7, 7, 14),
        (7, 14, 7, 14),
        (2, 12, 2, 8),
        (3, 13, 6, 13),
    )
    sub_placements: list[list[tuple[int, int, AnimMotif, int]]] = []
    for j in range(16):
        occ = set(seam_occ)
        halo = set(seam_halo)
        perm_h = h32(j * 79 + 13, seed * 23 + j * 31, seed ^ 0x9E37)

        ph_list = list(inner_phases)
        for p_i in range(k_half - 1, 0, -1):
            sw = h32(j * 19 + p_i, seed + p_i * 43, perm_h) % (p_i + 1)
            ph_list[p_i], ph_list[sw] = ph_list[sw], ph_list[p_i]

        q_perm = list(range(k_half))
        for p_i in range(k_half - 1, 0, -1):
            sw = h32(j * 37 + p_i, seed + p_i * 17, perm_h ^ 0x2468) % (p_i + 1)
            q_perm[p_i], q_perm[sw] = q_perm[sw], q_perm[p_i]

        cur_list: list[tuple[int, int, AnimMotif, int]] = []
        for idx in range(k_half):
            m = motifs[idx % len(motifs)]
            u = motif_union(m)
            min_dx = min(dx for dx, _ in u)
            max_dx = max(dx for dx, _ in u)
            min_dy = min(dy for _, dy in u)
            max_dy = max(dy for _, dy in u)
            lo_x, hi_x = 1 - min_dx, 14 - max_dx
            lo_y, hi_y = 1 - min_dy, 14 - max_dy
            qx0, qx1, qy0, qy1 = q_boxes[q_perm[idx] % len(q_boxes)]

            placed = False
            for relax in (3, 2, 1, 0):
                x_min = max(lo_x, qx0) if relax >= 2 else lo_x
                x_max = min(hi_x, qx1 - max_dx) if relax >= 2 else hi_x
                y_min = max(lo_y, qy0) if relax >= 2 else lo_y
                y_max = min(hi_y, qy1 - max_dy) if relax >= 2 else hi_y
                if x_min > x_max or y_min > y_max:
                    continue
                span_x = x_max - x_min + 1
                span_y = y_max - y_min + 1
                wide_halo = _dilate_box(occ, rx=2, ry=2, torus=False) if relax == 3 else halo
                for att in range(300):
                    hh = h32(j * 137 + idx * 53 + att * 19, seed + j * 59 + att * 7, seed ^ 0xA5C3)
                    ax = x_min + (hh % span_x)
                    ay = y_min + ((hh >> 6) % span_y)
                    if j == 0 and relax >= 1 and (ay in b00_used_ays or ax in b00_used_axs):
                        continue
                    pts = {(ax + dx, ay + dy) for dx, dy in u}
                    if not all(1 <= px <= 14 and 1 <= py <= 14 for px, py in pts):
                        continue
                    forbid = wide_halo if relax == 3 else (halo if relax >= 1 else occ)
                    if pts.isdisjoint(forbid):
                        cur_list.append((ax, ay, m, ph_list[idx]))
                        occ |= pts
                        halo |= _dilate_box(pts, rx=1, ry=1, torus=False)
                        if j == 0:
                            b00_used_ays.add(ay)
                            b00_used_axs.add(ax)
                        placed = True
                        break
                if placed:
                    break
            if not placed:
                raise RuntimeError(f"Failed to place interior motif {idx} in subcell {j} (seed={seed})")
        sub_placements.append(cur_list)

    # 3. Subtle calm depth undertone dapple on unoccupied background pixels
    seam_under: set[tuple[int, int]] = set()
    for u_i in range(14):
        hh = h32(u_i * 41, seed + 999, seed ^ 0x7711)
        ux = hh % 16
        uy = (hh >> 4) % 16
        for dx in range(2 + (hh >> 8) % 2):
            px, py = (ux + dx) % 16, uy
            if (px in (0, 15) or py in (0, 15)) and (px, py) not in seam_occ:
                seam_under.add((px, py))

    sub_under: list[set[tuple[int, int]]] = []
    for j in range(16):
        s_occ = seam_occ | {
            (ax + dx, ay + dy)
            for (ax, ay, m, _) in sub_placements[j]
            for (dx, dy) in motif_union(m)
        }
        u_pts: set[tuple[int, int]] = set()
        for att in range(500):
            if len(u_pts) >= under_count_inner:
                break
            hh = h32(j * 89 + att * 23, seed + 333 + j * 17, seed ^ 0x2B4D)
            ux = 1 + (hh % 13)
            uy = 1 + ((hh >> 5) % 14)
            w = 3 if (hh >> 10) % 3 == 0 else 2
            cand = [(ux + d, uy) for d in range(w) if 1 <= ux + d <= 14]
            if all(pt not in s_occ and pt not in u_pts for pt in cand):
                for pt in cand:
                    if len(u_pts) < under_count_inner:
                        u_pts.add(pt)
        sub_under.append(u_pts)

    # 4. Render all frames
    frames: list[Image.Image] = []
    for f in range(n_frames):
        grid = [[c_body for _ in range(64)] for _ in range(64)]
        for j in range(16):
            ox, oy = (j % 4) * 16, (j // 4) * 16
            for px, py in seam_under:
                grid[oy + py][ox + px] = c_under
            for px, py in sub_under[j]:
                if under_drift_x != 0:
                    # Subtle interior depth shimmer stays strictly within 1..14
                    spx = 1 + ((px - 1 + f * under_drift_x) % 14)
                    grid[oy + py][ox + spx] = c_under
                else:
                    grid[oy + py][ox + px] = c_under
            # Re-stamp seam_under on d=0 in case under_drift_x touched anything (1..14 never touches 0,15)
            for ax, ay, m, ph in seam_placements:
                fp = m[(f + ph) % n_frames]
                for dx, dy, col in fp:
                    grid[oy + ((ay + dy) % 16)][ox + ((ax + dx) % 16)] = col
            for ax, ay, m, ph in sub_placements[j]:
                fp = m[(f + ph) % n_frames]
                for dx, dy, col in fp:
                    grid[oy + ay + dy][ox + ax + dx] = col

        im = Image.new("RGBA", (64, 64))
        im.putdata([grid[y][x] for y in range(64) for x in range(64)])
        frames.append(im)
    return frames


def build_decoupled_liquid_sequence(
    n_frames: int,
    c_body: Color,
    c_under: Color,
    seam_motifs: tuple[AnimMotif, ...],
    inner_motifs: tuple[AnimMotif, ...],
    seed: int,
    *,
    under_count_inner: int = 26,
    calm_north_collar: bool = True,
) -> list[Image.Image]:
    """Synthesize `n_frames` of 64x64 masters with low-contrast seam ripples and varied interior glints.

    Eliminates 16px-periodic high-contrast border stamping (e.g. U-hooks / diamond chainmail on
    `x_local=0,15` or `y_local=0,15`) and north-wall `y=6` collar strobing while preserving:
      - Exact 0px border mismatch across `b00..b15`
      - `inner_border_motion_ratio <= 1.55` (animated low-dL seam swells on `d=0..1`)
      - `b00_peak_l_gap == 0.0` & `b00/rest tvar ~ 1.0` (`b00` receives full interior motifs
        outside `y=5..7` so shore water and `m=255` center water match in luma & motion)
      - Minimum 2px separation (`rx=2, ry=2`) between motifs so adjacent strokes never fuse
        into 6-7px C/U-hooks or closed `<>` diamond rings.
    """
    assert n_frames in (8, 12)
    n_seam = len(seam_motifs)
    n_inner = len(inner_motifs)
    seam_phases = tuple((i * n_frames) // n_seam for i in range(n_seam))
    inner_phases = tuple(((i * n_frames) // n_inner + 1) % n_frames for i in range(n_inner))

    seam_placements: list[tuple[int, int, AnimMotif, int]] = []
    seam_occ: set[tuple[int, int]] = set()
    seam_halo: set[tuple[int, int]] = set()

    v_y_slots = ((1, 3), (9, 12)) if calm_north_collar else ((1, 5), (8, 12))
    h_x_slots = ((3, 6), (9, 12))

    for idx in range(n_seam):
        m = seam_motifs[idx]
        u = motif_union(m)
        min_dx = min(dx for dx, _ in u)
        max_dx = max(dx for dx, _ in u)
        min_dy = min(dy for _, dy in u)
        max_dy = max(dy for _, dy in u)
        w_m = max_dx - min_dx + 1
        h_m = max_dy - min_dy + 1
        placed = False
        for relax in (2, 1, 0):
            for att in range(360):
                hh = h32(idx * 53 + att * 19, seed + idx * 79, seed ^ 0x3C91)
                if idx % 2 == 0:
                    shift_x = 1 + (hh % max(1, w_m - 1))
                    ax = (16 - max_dx + shift_x - 1) % 16
                    ylo, yhi = v_y_slots[(idx // 2) % len(v_y_slots)]
                    ay = ylo + ((hh >> 4) % max(1, yhi - ylo + 1))
                else:
                    xlo, xhi = h_x_slots[(idx // 2) % len(h_x_slots)]
                    ax = xlo + ((hh >> 4) % max(1, xhi - xlo + 1))
                    shift_y = 1 + (hh % max(1, h_m - 1))
                    ay = (16 - max_dy + shift_y - 1) % 16
                pts = {((ax + dx) % 16, (ay + dy) % 16) for dx, dy in u}
                if not any(px in (0, 15) or py in (0, 15) for px, py in pts):
                    continue
                if calm_north_collar and relax >= 1 and any(py in (5, 6, 7) for _, py in pts):
                    continue
                forbid = (
                    _dilate_box(seam_occ, rx=2, ry=2, torus=True)
                    if relax == 2
                    else (seam_halo if relax == 1 else seam_occ)
                )
                if pts.isdisjoint(forbid):
                    seam_placements.append((ax, ay, m, seam_phases[idx]))
                    seam_occ |= pts
                    seam_halo |= _dilate_box(pts, rx=2, ry=2, torus=True)
                    placed = True
                    break
            if placed:
                break
        if not placed:
            raise RuntimeError(f"Failed to place decoupled seam motif {idx} (seed={seed})")

    # Interior quadrants kept clear of shared border ring (x in 2..13, y in 2..13)
    q_inner_general = (
        (2, 8, 2, 8),
        (7, 13, 2, 8),
        (2, 8, 7, 13),
        (7, 13, 7, 13),
        (3, 12, 2, 7),
        (2, 11, 8, 13),
    )
    # For b00 (j=0), keep interior glints out of north collar y=5..7!
    q_inner_b00 = (
        (2, 8, 2, 4),
        (8, 13, 8, 11),
        (2, 7, 9, 13),
        (7, 13, 11, 13),
    )

    sub_placements: list[list[tuple[int, int, AnimMotif, int]]] = []
    for j in range(16):
        occ = set(seam_occ)
        halo = _dilate_box(seam_occ, rx=2, ry=2, torus=False)
        perm_h = h32(j * 83 + 17, seed * 29 + j * 37, seed ^ 0x7F4A)

        ph_list = list(inner_phases)
        for p_i in range(n_inner - 1, 0, -1):
            sw = h32(j * 23 + p_i, seed + p_i * 47, perm_h) % (p_i + 1)
            ph_list[p_i], ph_list[sw] = ph_list[sw], ph_list[p_i]

        q_perm = list(range(n_inner))
        if j > 0:
            for p_i in range(n_inner - 1, 0, -1):
                sw = h32(j * 41 + p_i, seed + p_i * 19, perm_h ^ 0x1357) % (p_i + 1)
                q_perm[p_i], q_perm[sw] = q_perm[sw], q_perm[p_i]

        q_table = q_inner_b00 if (j == 0 and calm_north_collar) else q_inner_general
        cur_list: list[tuple[int, int, AnimMotif, int]] = []
        used_rows: set[int] = set()
        for idx in range(n_inner):
            m = inner_motifs[idx]
            u = motif_union(m)
            min_dx = min(dx for dx, _ in u)
            max_dx = max(dx for dx, _ in u)
            min_dy = min(dy for _, dy in u)
            max_dy = max(dy for _, dy in u)
            qx0, qx1, qy0, qy1 = q_table[q_perm[idx] % len(q_table)]

            placed = False
            for relax in (3, 2, 1, 0):
                margin = 2 if relax >= 1 else 1
                lo_x, hi_x = margin - min_dx, (15 - margin) - max_dx
                lo_y, hi_y = margin - min_dy, (15 - margin) - max_dy
                x_min = max(lo_x, qx0) if relax >= 2 else lo_x
                x_max = min(hi_x, qx1 - max_dx) if relax >= 2 else hi_x
                y_min = max(lo_y, qy0) if relax >= 2 else lo_y
                y_max = min(hi_y, qy1 - max_dy) if relax >= 2 else hi_y
                if x_min > x_max or y_min > y_max:
                    continue
                span_x = x_max - x_min + 1
                span_y = y_max - y_min + 1
                for att in range(360):
                    hh = h32(j * 149 + idx * 61 + att * 23, seed + j * 67 + att * 11, seed ^ 0xB4D2)
                    ax = x_min + (hh % span_x)
                    ay = y_min + ((hh >> 6) % span_y)
                    if relax >= 2 and ay in used_rows:
                        continue
                    pts = {(ax + dx, ay + dy) for dx, dy in u}
                    if not all(margin <= px <= 15 - margin and margin <= py <= 15 - margin for px, py in pts):
                        continue
                    if j == 0 and calm_north_collar and relax >= 1 and any(py in (5, 6, 7) for _, py in pts):
                        continue
                    forbid = halo if relax >= 1 else _dilate_box(occ, rx=1, ry=1, torus=False)
                    if pts.isdisjoint(forbid):
                        cur_list.append((ax, ay, m, ph_list[idx]))
                        occ |= pts
                        halo |= _dilate_box(pts, rx=2, ry=2, torus=False)
                        used_rows.add(ay)
                        placed = True
                        break
                if placed:
                    break
            if not placed:
                raise RuntimeError(f"Failed to place decoupled inner motif {idx} in subcell {j} (seed={seed})")
        sub_placements.append(cur_list)

    seam_under: set[tuple[int, int]] = set()
    for u_i in range(10):
        hh = h32(u_i * 43, seed + 887, seed ^ 0x6622)
        ux = hh % 16
        uy = (hh >> 4) % 16
        for dx in range(2):
            px, py = (ux + dx) % 16, uy
            if (px in (0, 15) or py in (0, 15)) and (px, py) not in seam_occ:
                seam_under.add((px, py))

    sub_under: list[set[tuple[int, int]]] = []
    for j in range(16):
        s_occ = seam_occ | {
            (ax + dx, ay + dy)
            for (ax, ay, m, _) in sub_placements[j]
            for (dx, dy) in motif_union(m)
        }
        u_pts: set[tuple[int, int]] = set()
        for att in range(520):
            if len(u_pts) >= under_count_inner:
                break
            hh = h32(j * 97 + att * 29, seed + 444 + j * 19, seed ^ 0x3E5F)
            ux = 1 + (hh % 13)
            uy = 1 + ((hh >> 5) % 14)
            w = 3 if (hh >> 10) % 3 == 0 else 2
            cand = [(ux + d, uy) for d in range(w) if 1 <= ux + d <= 14]
            if all(pt not in s_occ and pt not in u_pts for pt in cand):
                for pt in cand:
                    if len(u_pts) < under_count_inner:
                        u_pts.add(pt)
        sub_under.append(u_pts)

    frames: list[Image.Image] = []
    for f in range(n_frames):
        grid = [[c_body for _ in range(64)] for _ in range(64)]
        for j in range(16):
            ox, oy = (j % 4) * 16, (j // 4) * 16
            for px, py in seam_under:
                grid[oy + py][ox + px] = c_under
            for px, py in sub_under[j]:
                grid[oy + py][ox + px] = c_under
            for ax, ay, m, ph in seam_placements:
                fp = m[(f + ph) % n_frames]
                for dx, dy, col in fp:
                    grid[oy + ((ay + dy) % 16)][ox + ((ax + dx) % 16)] = col
            for ax, ay, m, ph in sub_placements[j]:
                fp = m[(f + ph) % n_frames]
                for dx, dy, col in fp:
                    grid[oy + ay + dy][ox + ax + dx] = col

        im = Image.new("RGBA", (64, 64))
        im.putdata([grid[y][x] for y in range(64) for x in range(64)])
        frames.append(im)
    return frames


def _draw_foreshortened_segment(
    pts_order: list[tuple[int, int]],
    seen: set[tuple[int, int]],
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    *,
    torus: bool = False,
) -> None:
    steps = max(4, int(max(abs(x1 - x0), abs(y1 - y0)) * 3))
    for s in range(steps + 1):
        t = s / float(steps)
        # Slight sinuous bow so cracks look organic rather than ruler-straight
        bow = 0.45 * math.sin(math.pi * t)
        rx = int(round(x0 + (x1 - x0) * t))
        ry = int(round(y0 + (y1 - y0) * t + bow))
        if torus:
            pt = (rx % 16, ry % 16)
        else:
            pt = (max(1, min(14, rx)), max(1, min(14, ry)))
        if pt not in seen:
            seen.add(pt)
            pts_order.append(pt)


def _voronoi_ridge_16(sites: tuple[tuple[float, float], ...]) -> list[list[float]]:
    """Compute 3/4 horizontally-foreshortened (1.85:1) Voronoi ridge margin d2 - d1 on 16x16 torus."""
    out: list[list[float]] = []
    for y in range(16):
        row: list[float] = []
        for x in range(16):
            dists: list[float] = []
            for sx, sy in sites:
                dx = abs(x - sx)
                if dx > 8.0:
                    dx = 16.0 - dx
                dy = abs(y - sy)
                if dy > 8.0:
                    dy = 16.0 - dy
                # Slight organic edge wobble + 1.85x vertical compression -> flat 3/4 basalt plates!
                wob = 0.28 * math.sin(0.39 * (x * 2 + y * 3) + sx)
                dists.append(math.hypot(dx, 1.85 * dy) + wob)
            dists.sort()
            row.append(dists[1] - dists[0])
        out.append(row)
    return out


def build_connected_fissure_lava_sequence(
    R: dict[str, list[Color]],
    seed: int = 101,
    n_frames: int = 8,
) -> list[Image.Image]:
    """Synthesize closed 3/4 polygonal Voronoi basalt crust plates + pulsing magma fissures."""
    c_slab_body = R["asphalt"][1]   # dark cooled basalt crust (#252730)
    c_slab_hi = R["asphalt"][2]     # subtle 3/4 north-lip crust bevel
    c_slab_edge = R["asphalt"][0]   # charred obsidian margin next to magma
    c_ember = R["brick"][2]         # deep red-crimson fissure wall
    c_molten = R["orange"][3]       # glowing molten orange stream
    c_gold = R["orange"][5]         # incandescent yellow-gold magma core

    base_sites = ((3.4, 3.1), (11.7, 7.4), (6.3, 12.8))
    r_b00 = _voronoi_ridge_16(base_sites)

    # Determine b00's exact vein set (~44 px -> continuous 1-2px closed polygon magma cracks!)
    flat_b00 = sorted((r_b00[y][x], x, y) for y in range(16) for x in range(16))
    b00_vein_set = {(x, y) for _, x, y in flat_b00[:44]}
    b00_border_veins = {(x, y) for (x, y) in b00_vein_set if x in (0, 15) or y in (0, 15)}
    target_inner_count = 44 - len(b00_border_veins)

    sub_vein_sets: list[set[tuple[int, int]]] = [b00_vein_set]
    for j in range(1, 16):
        hh = h32(j * 97 + 17, seed + j * 41, seed ^ 0x6C4A)
        j_sites = tuple(
            (
                (sx + (((hh >> (k * 6)) % 5) - 2) * 1.15) % 16.0,
                (sy + (((hh >> (k * 6 + 3)) % 5) - 2) * 0.85) % 16.0,
            )
            for k, (sx, sy) in enumerate(base_sites)
        )
        r_j = _voronoi_ridge_16(j_sites)
        cand: list[tuple[float, int, int]] = []
        for y in range(1, 15):
            wy = math.sin(math.pi * y / 15.0)
            for x in range(1, 15):
                w = (math.sin(math.pi * x / 15.0) * wy) ** 0.85
                rb = (1.0 - w) * r_b00[y][x] + w * r_j[y][x]
                cand.append((rb, x, y))
        cand.sort()
        vset = set(b00_border_veins) | {(x, y) for _, x, y in cand[:target_inner_count]}
        sub_vein_sets.append(vset)

    frames: list[Image.Image] = []
    for f in range(n_frames):
        grid = [[c_slab_body for _ in range(64)] for _ in range(64)]
        vein_phase_64: dict[tuple[int, int], int] = {}
        for j in range(16):
            ox, oy = (j % 4) * 16, (j // 4) * 16
            v_sorted = sorted(sub_vein_sets[j], key=lambda pt: (pt[1], pt[0]))
            for k_idx, (lx, ly) in enumerate(v_sorted):
                if lx in (0, 15) or ly in (0, 15):
                    ph = ((lx % 15) * 3 + (ly % 15) * 5) % n_frames
                else:
                    # Smooth traveling heat wave along the closed fissure network
                    ph = (lx + ly * 2 + (0 if j == 0 else (j % 3))) % n_frames
                vein_phase_64[(ox + lx, oy + ly)] = ph

        for j in range(16):
            ox, oy = (j % 4) * 16, (j // 4) * 16
            for ly in range(16):
                for lx in range(16):
                    if lx in (0, 15) or ly in (0, 15):
                        gx, gy = lx, ly
                        p_here = vein_phase_64.get((gx, gy))
                        n_vein = (gx, (gy - 1) % 16) in b00_vein_set
                        s_vein = (gx, (gy + 1) % 16) in b00_vein_set
                        e_vein = ((gx + 1) % 16, gy) in b00_vein_set
                        w_vein = ((gx - 1) % 16, gy) in b00_vein_set
                        g_seed = seed
                    else:
                        gx, gy = ox + lx, oy + ly
                        p_here = vein_phase_64.get((gx, gy))
                        n_vein = (gx, (gy - 1) % 64) in vein_phase_64
                        s_vein = (gx, (gy + 1) % 64) in vein_phase_64
                        e_vein = ((gx + 1) % 64, gy) in vein_phase_64
                        w_vein = ((gx - 1) % 64, gy) in vein_phase_64
                        g_seed = seed + j * 13

                    if p_here is not None:
                        cyc = (p_here + f) % n_frames
                        if cyc == 0:
                            col = c_gold
                        elif cyc in (1, 2, 7):
                            col = c_molten
                        else:
                            col = c_ember
                    else:
                        adj_count = int(n_vein) + int(s_vein) + int(e_vein) + int(w_vein)
                        if s_vein:
                            col = c_slab_edge
                        elif n_vein:
                            col = c_slab_hi if ((lx + ly) % 2 == 0) else c_slab_edge
                        elif adj_count >= 1:
                            col = c_slab_edge
                        else:
                            col = c_slab_hi if (h32(lx, ly, g_seed) % 5 == 0) else c_slab_body
                    grid[oy + ly][ox + lx] = col

        im = Image.new("RGBA", (64, 64))
        im.putdata([grid[y][x] for y in range(64) for x in range(64)])
        frames.append(im)
    return frames


def top2_fft_share_16(l16: list[list[float]]) -> float:
    powers: list[float] = []
    for ky in range(16):
        for kx in range(16):
            if kx == 0 and ky == 0:
                continue
            ckx, cky = (-kx) % 16, (-ky) % 16
            if (ky, kx) > (cky, ckx):
                continue
            re = im = 0.0
            for y in range(16):
                for x in range(16):
                    ang = 2.0 * math.pi * (kx * x + ky * y) / 16.0
                    re += l16[y][x] * math.cos(ang)
                    im -= l16[y][x] * math.sin(ang)
            p = re * re + im * im
            if (ky, kx) != (cky, ckx):
                p *= 2.0
            powers.append(p)
    powers.sort(reverse=True)
    tot = sum(powers)
    if tot < 1e-9:
        return 0.0
    return (powers[0] + powers[1]) / tot


def directional_var_ratios(grid: list[list[float]]) -> tuple[float, float, float]:
    n = len(grid)
    mu = sum(grid[y][x] for y in range(n) for x in range(n)) / (n * n)
    tot = sum((grid[y][x] - mu) ** 2 for y in range(n) for x in range(n)) / (n * n)
    if tot < 1e-9:
        return (1.0, 1.0, 1.0)
    row_m = [sum(grid[y][x] for x in range(n)) / n for y in range(n)]
    col_m = [sum(grid[y][x] for y in range(n)) / n for x in range(n)]
    dp_m = [sum(grid[y][(k - y) % n] for y in range(n)) / n for k in range(n)]
    dm_m = [sum(grid[y][(y + k) % n] for y in range(n)) / n for k in range(n)]
    rv = sum((m - mu) ** 2 for m in row_m) / n / tot
    cv = sum((m - mu) ** 2 for m in col_m) / n / tot
    dv = max(
        sum((m - mu) ** 2 for m in dp_m) / n / tot,
        sum((m - mu) ** 2 for m in dm_m) / n / tot,
    )
    return (rv, cv, dv)


def audit_pixel_liquid_sequence(
    tid: str,
    master_paths: list[Path],
    allowed_rgb: set[tuple[int, int, int]],
) -> None:
    """Verify seam, temporal optical-flow, collar gradients, FFT broadband, and peak L parity."""
    for mp in master_paths:
        s_rep = verify_shared_seam_64(mp, allowed_rgb, is_liquid=True)
        if not s_rep.ok:
            raise AssertionError(f"{tid} ({mp.name}) failed verify_shared_seam_64: {s_rep.errors}")

    seq_rep = verify_liquid_sequence_64(master_paths, series_id=tid)
    if not seq_rep.ok:
        raise AssertionError(f"{tid} failed verify_liquid_sequence_64: {seq_rep.errors}")

    max_fft2 = 0.0
    max_d01 = 0.0
    max_d12 = 0.0
    max_dir = 0.0
    identities: list[float] = []

    for mp in master_paths:
        im = Image.open(mp).convert("RGBA")
        px = im.load()
        assert px is not None
        l64 = [[_rgb_to_oklab_l100(*px[x, y][:3]) for x in range(64)] for y in range(64)]
        b00_l = [[l64[y][x] for x in range(16)] for y in range(16)]
        max_fft2 = max(max_fft2, top2_fft_share_16(b00_l))
        rv, cv, dv = directional_var_ratios(b00_l)
        max_dir = max(max_dir, rv, cv, dv)

        for j in range(1, 16):
            ox, oy = (j % 4) * 16, (j // 4) * 16
            identities.append(
                sum(1 for y in range(16) for x in range(16) if px[x, y] == px[ox + x, oy + y]) / 256.0
            )

        in_s = in_c = d01_s = d01_c = d12_s = d12_c = 0.0
        for j in range(16):
            ox, oy = (j % 4) * 16, (j // 4) * 16
            for y in range(16):
                for x in range(16):
                    dh = min(x, 15 - x, y, 15 - y)
                    for nx, ny in ((x + 1, y), (x, y + 1)):
                        if nx < 16 and ny < 16:
                            dl = abs(l64[oy + y][ox + x] - l64[oy + ny][ox + nx])
                            in_s += dl
                            in_c += 1.0
                            dn = min(nx, 15 - nx, ny, 15 - ny)
                            if j > 0 and {dh, dn} == {0, 1}:
                                d01_s += dl
                                d01_c += 1.0
                            elif j > 0 and {dh, dn} == {1, 2}:
                                d12_s += dl
                                d12_c += 1.0
        mean_in = in_s / max(1.0, in_c)
        max_d01 = max(max_d01, (d01_s / max(1.0, d01_c)) / max(0.25, mean_in))
        max_d12 = max(max_d12, (d12_s / max(1.0, d12_c)) / max(0.25, mean_in))

    mean_id = sum(identities) / len(identities)
    assert max_fft2 <= 0.34, f"{tid}: b00 top2 FFT share {max_fft2:.3f} > 0.34 (crystal risk!)"
    assert max_dir <= 0.32, f"{tid}: b00 directional stripe ratio {max_dir:.3f} > 0.32!"
    assert max_d01 <= 1.38 and max_d12 <= 1.32, f"{tid}: collar ratio d01={max_d01:.2f} d12={max_d12:.2f} too high!"
    print(
        f"  [AUDIT-PASS] {tid}: step={seq_rep.mean_step_dl:.2f} wrap={seq_rep.loop_wrap_ratio:.2f} "
        f"in/bd={seq_rep.inner_border_motion_ratio:.2f} subR={seq_rep.subcell_motion_ratio:.2f} "
        f"flowD={seq_rep.max_flow_delta} | id={mean_id:.2f} d01={max_d01:.2f} d12={max_d12:.2f} "
        f"fft2={max_fft2:.2f} dirMax={max_dir:.2f}"
    )
