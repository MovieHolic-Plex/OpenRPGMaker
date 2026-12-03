"""Shared-seam 47-blob terrain & animated liquid toolkit + adversarial VQA gate for object-gen-v2.

Eliminates the three classic procedural autotile failures:
  1. `FRAME_SEAM`: Never downsamples 64x64 into 16x16 for border cells (`m != 255`).
     Instead, `master_64` consists of sixteen 16x16 sub-cells (`b00..b15`) sharing
     16px-periodic seam pixels along cell borders (`x in {0,15}`, `y in {0,15}`).
     Border cells (`m != 255`) sample `b00` at 1:1 scale so 1-2 tile rivers/roads
     and 20x20 lakes/plazas have zero scale/luminance discontinuity.
  2. `WRONG_HALO`: Liquids (`edge_mode="basin"`) and stone/paved/earth/snow slabs
     (`edge_mode="curb"`) use `inset=0` self-contained 3/4 walls/lips with zero
     baked meadow-grass pixels, rendering cleanly on grass, stone, dirt, or dungeon floors.
  3. `UNREVIEWED_TILES`: Generates 4x dual-background (grass + stone) composite QA
     sheets + animated GIFs and enforces SHA-bound `gemini-4-carbon (medium)`
     adversarial VQA receipts (`verify-terrain --require-vqa`).
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from .palette import TILE_SIZE, _rgb_to_oklab_l100, load_palette, pixel_sha256, verify_sprite

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]

DIRS: dict[str, int] = {
    "N": 1,
    "E": 2,
    "S": 4,
    "W": 8,
    "NE": 16,
    "SE": 32,
    "SW": 64,
    "NW": 128,
}


def canon_mask(m: int) -> int:
    """Collapse an 8-neighbor bitmask (0..255) to one of the 47 canonical blob masks."""
    n, e, s, w = m & 1, m & 2, m & 4, m & 8
    out = m & 15
    if n and e:
        out |= m & 16
    if s and e:
        out |= m & 32
    if s and w:
        out |= m & 64
    if n and w:
        out |= m & 128
    return out


CANON_47: tuple[int, ...] = tuple(sorted({canon_mask(m) for m in range(256)}))
if len(CANON_47) != 47:
    raise RuntimeError(f"Expected 47 canonical masks, got {len(CANON_47)}")


def _h32(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


@dataclass(frozen=True)
class TerrainSeamReport:
    path: Path
    ok: bool
    oklab_dl_span: float
    adj_oklab_dl: float
    subcell_seam_ratio: float
    b00_body_l_diff: float
    b00_body_grad_ratio: float
    distinct_subcells: int
    pixel_sha256: str
    errors: tuple[str, ...]


def verify_shared_seam_64(
    path: str | Path,
    allowed_rgb: set[RGB] | None = None,
    *,
    is_liquid: bool = False,
    max_oklab_dl: float = 20.0,
    max_adj_dl: float = 3.2,
    max_seam_ratio: float = 1.35,
    max_b00_l_diff: float = 2.6,
    min_distinct_subcells: int = 4,
) -> TerrainSeamReport:
    """Verify a 64x64 4x4 shared-seam terrain/liquid master sheet."""
    p = Path(path)
    base = verify_sprite(
        p,
        allowed_rgb,
        forbid_pure_black=True,
        max_oklab_dl=None if is_liquid else max_oklab_dl,
        max_adj_dl=None if is_liquid else max_adj_dl,
    )
    errors = list(base.errors)
    im = Image.open(p).convert("RGBA")
    if im.size != (64, 64):
        errors.append(f"expected 64x64 master piece, got {im.width}x{im.height}")
        return TerrainSeamReport(
            path=p,
            ok=False,
            oklab_dl_span=base.oklab_dl_span,
            adj_oklab_dl=base.adj_oklab_dl,
            subcell_seam_ratio=99.0,
            b00_body_l_diff=99.0,
            b00_body_grad_ratio=0.0,
            distinct_subcells=0,
            pixel_sha256=base.pixel_sha256,
            errors=tuple(errors),
        )
    if base.opaque_pixels != 4096:
        errors.append(f"terrain/liquid master must be 100% opaque (4096 px), got {base.opaque_pixels}")

    px = im.load()
    assert px is not None
    l_map = [[_rgb_to_oklab_l100(*px[x, y][:3]) for x in range(64)] for y in range(64)]

    subcells = [
        im.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    distinct = len({c.tobytes() for c in subcells})
    if distinct < min_distinct_subcells:
        errors.append(f"distinct_subcells={distinct} < {min_distinct_subcells} (monotonous 16px tile repeat)")

    # Sub-cell L grids
    sub_l = [
        [[l_map[ty * 16 + ly][tx * 16 + lx] for lx in range(16)] for ly in range(16)]
        for ty in range(4)
        for tx in range(4)
    ]

    # Internal adjacent gradient inside sub-cells
    inner_sum = 0.0
    inner_cnt = 0
    for s in sub_l:
        for y in range(16):
            for x in range(16):
                if x + 1 < 16:
                    inner_sum += abs(s[y][x] - s[y][x + 1])
                    inner_cnt += 1
                if y + 1 < 16:
                    inner_sum += abs(s[y][x] - s[y + 1][x])
                    inner_cnt += 1
    inner_grad = max(0.35, inner_sum / max(1, inner_cnt))

    # Cross-boundary seam consistency:
    # 0) Exact shared-seam RGBA border ring check: every sub-cell `b01..b15` MUST match `b00`
    #    at identical border coordinates (`x in {0, 15}` or `y in {0, 15}`).
    border_coords = [(x, y) for y in range(16) for x in range(16) if x in (0, 15) or y in (0, 15)]
    border_pixel_mismatches = 0
    for j in range(1, 16):
        sx, sy = (j % 4) * 16, (j // 4) * 16
        for bx, by in border_coords:
            if px[bx, by] != px[sx + bx, sy + by]:
                border_pixel_mismatches += 1
    if border_pixel_mismatches > 0:
        errors.append(
            f"shared_seam_border_mismatch={border_pixel_mismatches}px "
            "(every subcell b01..b15 must match b00 RGBA on all border pixels)"
        )

    # 1) `border_mismatch`: how much sub-cell borders (`x in {0,15}`, `y in {0,15}`) diverge from `b00`!
    #    If `b00..b15` share their 16px-periodic seam ring, `border_mismatch` is 0.0; if an unaligned
    #    64x64 Perlin blob was sliced into 4x4, `border_mismatch` spikes!
    border_diff_sum = 0.0
    border_diff_cnt = 0
    s0 = sub_l[0]
    for j in range(1, 16):
        sj = sub_l[j]
        for k in range(16):
            border_diff_sum += abs(s0[k][0] - sj[k][0]) + abs(s0[k][15] - sj[k][15])
            border_diff_sum += abs(s0[0][k] - sj[0][k]) + abs(s0[15][k] - sj[15][k])
            border_diff_cnt += 4
    border_mismatch = border_diff_sum / max(1, border_diff_cnt)

    # 2) `seam_ratio`: compare cross-cell wrap gradient against max internal row/col course gradient
    max_row_col_grad = inner_grad
    for y in range(15):
        rg = sum(abs(s0[y][x] - s0[y + 1][x]) for x in range(16)) / 16.0
        if rg > max_row_col_grad:
            max_row_col_grad = rg
    for x in range(15):
        cg = sum(abs(s0[y][x] - s0[y][x + 1]) for y in range(16)) / 16.0
        if cg > max_row_col_grad:
            max_row_col_grad = cg

    seam_sum = 0.0
    seam_cnt = 0
    for j in range(16):
        sj = sub_l[j]
        for k in range(16):
            seam_sum += abs(s0[k][15] - sj[k][0]) + abs(sj[k][15] - s0[k][0])
            seam_sum += abs(s0[15][k] - sj[0][k]) + abs(sj[15][k] - s0[0][k])
            seam_cnt += 4
    seam_grad = seam_sum / max(1, seam_cnt)
    seam_ratio = (seam_grad / max(0.35, max_row_col_grad)) + (border_mismatch / max(1.0, inner_grad * 1.5))
    if seam_ratio > max_seam_ratio:
        errors.append(
            f"subcell_seam_ratio={seam_ratio:.2f} (border_mismatch={border_mismatch:.2f}) exceeds {max_seam_ratio:.2f} "
            "(b00 border will leave a visible picture-frame seam next to interior b00..b15)"
        )

    # Scale/luminance parity between b00 and full 64x64 body
    b00_mean_l = sum(sub_l[0][y][x] for y in range(16) for x in range(16)) / 256.0
    all_mean_l = sum(l_map[y][x] for y in range(64) for x in range(64)) / 4096.0
    b00_l_diff = abs(b00_mean_l - all_mean_l)
    if b00_l_diff > max_b00_l_diff:
        errors.append(f"b00_body_l_diff={b00_l_diff:.2f} exceeds {max_b00_l_diff:.2f}")

    b00_g_sum = 0.0
    b00_g_cnt = 0
    for y in range(16):
        for x in range(16):
            if x + 1 < 16:
                b00_g_sum += abs(sub_l[0][y][x] - sub_l[0][y][x + 1])
                b00_g_cnt += 1
            if y + 1 < 16:
                b00_g_sum += abs(sub_l[0][y][x] - sub_l[0][y + 1][x])
                b00_g_cnt += 1
    b00_grad = b00_g_sum / max(1, b00_g_cnt)
    grad_ratio = b00_grad / max(0.25, inner_grad)
    if not (0.62 <= grad_ratio <= 1.48):
        errors.append(f"b00_body_grad_ratio={grad_ratio:.2f} outside [0.62, 1.48] (scale mismatch)")

    return TerrainSeamReport(
        path=p,
        ok=not errors,
        oklab_dl_span=base.oklab_dl_span,
        adj_oklab_dl=base.adj_oklab_dl,
        subcell_seam_ratio=seam_ratio,
        b00_body_l_diff=b00_l_diff,
        b00_body_grad_ratio=grad_ratio,
        distinct_subcells=distinct,
        pixel_sha256=base.pixel_sha256,
        errors=tuple(errors),
    )


@dataclass(frozen=True)
class LiquidSequenceReport:
    series_id: str
    frames: int
    ok: bool
    mean_step_dl: float
    loop_wrap_ratio: float
    inner_border_motion_ratio: float
    subcell_motion_ratio: float
    max_subcell_motion_ratio: float
    max_flow_delta: int
    errors: tuple[str, ...]


_FRAME_STEM_RE = re.compile(r"^(?P<base>.+)-f(?P<idx>\d+)$")


def group_liquid_sequences(paths: list[Path] | tuple[Path, ...]) -> dict[str, list[Path]]:
    """Group `<id>-f<N>.png` master paths into numerically ordered frame sequences (`len >= 2`)."""
    buckets: dict[str, list[tuple[int, Path]]] = {}
    for p in paths:
        m = _FRAME_STEM_RE.match(p.stem)
        if m is None:
            continue
        buckets.setdefault(m.group("base"), []).append((int(m.group("idx")), p))
    out: dict[str, list[Path]] = {}
    for base_id, indexed in sorted(buckets.items()):
        if len(indexed) < 2:
            continue
        indexed.sort(key=lambda pair: pair[0])
        out[base_id] = [pair[1] for pair in indexed]
    return out


def collect_liquid_sequence_inputs(
    paths: list[Path] | tuple[Path, ...],
    *,
    manifest_path: str | Path | None = None,
    force_liquid: bool = False,
    target_dir: Path | None = None,
) -> tuple[dict[str, list[Path]], list[tuple[str, str]]]:
    """Validate completeness of manifest-backed and numbered `-f<N>` liquid sequences before temporal gating.

    - Manifest-backed liquids: validates the complete declared frame list (`frames` and all declared masters)
      whenever any frame is selected or the manifest's masters directory is targeted.
    - Numbered `<id>-f<N>.png` inputs without a manifest (under `force_liquid`): rejects singleton groups and
      frame-index gaps/non-zero starts while leaving unnumbered static masters eligible for spatial-only checks.
    """
    resolved_paths = [Path(p).resolve() for p in paths]
    selected_set = set(resolved_paths)
    resolved_dir = target_dir.resolve() if target_dir is not None else None

    sequences: dict[str, list[Path]] = {}
    seq_errors: list[tuple[str, str]] = []
    covered: set[Path] = set()

    if manifest_path:
        mp = Path(manifest_path)
        if not mp.is_file():
            seq_errors.append(("manifest", f"missing terrain manifest: {mp}"))
        else:
            doc = json.loads(mp.read_text(encoding="utf-8"))
            entries = doc.get("terrains") or doc.get("items") or []
            seen_tids: set[str] = set()
            for item in entries:
                if not isinstance(item, dict) or "id" not in item:
                    continue
                tid = str(item["id"])
                if tid in seen_tids:
                    seq_errors.append((tid, "duplicate manifest terrain entry id"))
                    continue
                seen_tids.add(tid)
                declared_frames = max(1, int(item.get("frames", 1)))
                declared_pairs = resolve_manifest_masters(mp, item)
                declared_paths = [p.resolve() for _rel, p in declared_pairs]
                is_liq = bool(item.get("liquid")) or declared_frames > 1
                in_scope = any(dp in selected_set for dp in declared_paths) or (
                    resolved_dir is not None
                    and is_liq
                    and bool(declared_paths)
                    and any(dp.parent == resolved_dir for dp in declared_paths)
                )
                if not in_scope:
                    continue
                if not is_liq:
                    continue
                has_numbered_stem = any(_FRAME_STEM_RE.match(dp.stem) is not None for dp in declared_paths)
                if declared_frames == 1 and len(declared_paths) == 1 and not has_numbered_stem:
                    # Explicit single-frame unnumbered static liquid entry: spatial-only
                    continue
                covered.update(declared_paths)
                expected_n = max(2, declared_frames, len(declared_paths))
                if len(declared_paths) < expected_n:
                    seq_errors.append(
                        (
                            tid,
                            f"incomplete manifest liquid sequence: declares {expected_n} frames but lists {len(declared_paths)} master(s)",
                        )
                    )
                    continue
                if len(set(declared_paths)) != len(declared_paths):
                    seq_errors.append((tid, "manifest liquid sequence contains duplicate master paths"))
                    continue
                missing = [
                    rel
                    for rel, dp in zip((r for r, _ in declared_pairs), declared_paths)
                    if (dp not in selected_set) or (not dp.is_file())
                ]
                if missing:
                    present_n = len(declared_paths) - len(missing)
                    seq_errors.append(
                        (
                            tid,
                            f"incomplete manifest liquid sequence ({present_n}/{len(declared_paths)} declared frames supplied; missing {', '.join(missing)})",
                        )
                    )
                    continue
                sequences[tid] = declared_paths

    if force_liquid:
        buckets: dict[str, list[tuple[int, Path]]] = {}
        for p in resolved_paths:
            if p in covered:
                continue
            m = _FRAME_STEM_RE.match(p.stem)
            if m is None:
                # Keep unnumbered static masters eligible for spatial-only verification
                continue
            buckets.setdefault(m.group("base"), []).append((int(m.group("idx")), p))
        for base_id, indexed in sorted(buckets.items()):
            indexed.sort(key=lambda pair: pair[0])
            indices = [pair[0] for pair in indexed]
            if len(indexed) < 2:
                seq_errors.append(
                    (
                        base_id,
                        f"incomplete numbered liquid sequence: singleton frame ({indexed[0][1].name}); expected >= 2 contiguous frames f0..fN-1",
                    )
                )
                continue
            expected_indices = list(range(len(indexed)))
            if indices != expected_indices:
                seq_errors.append(
                    (
                        base_id,
                        f"incomplete numbered liquid sequence: frame indices {indices} must be contiguous {expected_indices}",
                    )
                )
                continue
            seq_key = base_id
            if seq_key in sequences:
                suffix = 1
                while f"{base_id}#forced-{suffix}" in sequences:
                    suffix += 1
                seq_key = f"{base_id}#forced-{suffix}"
            sequences[seq_key] = [pair[1] for pair in indexed]

    return sequences, seq_errors


def verify_liquid_sequence_64(
    frame_paths: list[Path] | tuple[Path, ...],
    *,
    series_id: str | None = None,
    max_step_dl: float = 9.5,
    min_wrap_ratio: float = 0.65,
    max_wrap_ratio: float = 1.32,
    max_inner_border_ratio: float = 1.55,
    min_subcell_ratio: float = 0.75,
    max_subcell_ratio: float = 1.35,
    max_single_subcell_ratio: float = 1.50,
    max_flow_delta: int = 1,
) -> LiquidSequenceReport:
    """Verify temporal loop closure and shore-vs-center (`b00` vs `b01..b15`) motion/flow parity."""
    fps_list = [Path(p) for p in frame_paths]
    nf = len(fps_list)
    sid = series_id or (fps_list[0].stem.rsplit("-f", 1)[0] if fps_list else "unknown")
    errors: list[str] = []
    if nf < 2:
        return LiquidSequenceReport(
            series_id=sid,
            frames=nf,
            ok=False,
            mean_step_dl=0.0,
            loop_wrap_ratio=0.0,
            inner_border_motion_ratio=0.0,
            subcell_motion_ratio=0.0,
            max_subcell_motion_ratio=0.0,
            max_flow_delta=99,
            errors=("liquid sequence requires at least 2 frames",),
        )

    l_cache: dict[RGB, float] = {}
    frames_l: list[list[list[float]]] = []
    for fp in fps_list:
        im = Image.open(fp).convert("RGBA")
        if im.size != (64, 64):
            errors.append(f"{fp.name}: expected 64x64 frame, got {im.width}x{im.height}")
            return LiquidSequenceReport(sid, nf, False, 0.0, 0.0, 0.0, 0.0, 0.0, 99, tuple(errors))
        px = im.load()
        assert px is not None
        grid: list[list[float]] = []
        for y in range(64):
            row: list[float] = []
            for x in range(64):
                rgb = px[x, y][:3]
                lv = l_cache.get(rgb)
                if lv is None:
                    lv = _rgb_to_oklab_l100(*rgb)
                    l_cache[rgb] = lv
                row.append(lv)
            grid.append(row)
        frames_l.append(grid)

    # 1. Per-transition global step & loop-closure continuity (f{N-1} -> f0)
    step_dls: list[float] = []
    sub_step_sums = [0.0] * 16
    border_ring_sum = 0.0
    border_ring_cnt = 0
    inner_core_sum = 0.0
    inner_core_cnt = 0

    for f in range(nf):
        g0 = frames_l[f]
        g1 = frames_l[(f + 1) % nf]
        tot = 0.0
        for ty in range(4):
            for tx in range(4):
                s_idx = ty * 4 + tx
                ox, oy = tx * 16, ty * 16
                s_sum = 0.0
                for ly in range(16):
                    r0 = g0[oy + ly]
                    r1 = g1[oy + ly]
                    in_y_core = 3 <= ly <= 12
                    in_y_ring = ly in (0, 1, 14, 15)
                    for lx in range(16):
                        d = abs(r1[ox + lx] - r0[ox + lx])
                        s_sum += d
                        if in_y_ring or lx in (0, 1, 14, 15):
                            border_ring_sum += d
                            border_ring_cnt += 1
                        elif s_idx > 0 and in_y_core and (3 <= lx <= 12):
                            inner_core_sum += d
                            inner_core_cnt += 1
                sub_step_sums[s_idx] += s_sum / 256.0
                tot += s_sum
        step_dls.append(tot / 4096.0)

    mean_mid_step = sum(step_dls[:-1]) / max(1, nf - 1)
    wrap_step = step_dls[-1]
    if mean_mid_step < 0.15:
        errors.append(f"mean_step_dl={mean_mid_step:.2f} < 0.15 (static/frozen animation frames)")
    if mean_mid_step > max_step_dl:
        errors.append(f"mean_step_dl={mean_mid_step:.2f} > {max_step_dl:.2f} (strobing high-flicker liquid)")
    wrap_ratio = wrap_step / max(0.05, mean_mid_step)
    if not (min_wrap_ratio <= wrap_ratio <= max_wrap_ratio):
        errors.append(
            f"loop_wrap_ratio={wrap_ratio:.2f} outside [{min_wrap_ratio:.2f}, {max_wrap_ratio:.2f}] "
            f"(mid={mean_mid_step:.2f}, wrap_f{nf-1}->f0={wrap_step:.2f}: non-periodic drift/modulo snap)"
        )

    # 2. Subcell border-ring vs interior-core motion parity (prevents 12x12 center-tile cutout box)
    border_motion = border_ring_sum / max(1, border_ring_cnt)
    inner_motion = inner_core_sum / max(1, inner_core_cnt)
    inner_border_ratio = inner_motion / max(0.15, border_motion)
    if inner_border_ratio > max_inner_border_ratio:
        errors.append(
            f"inner_border_motion_ratio={inner_border_ratio:.2f} > {max_inner_border_ratio:.2f} "
            f"(inner={inner_motion:.2f} vs seam_ring={border_motion:.2f}: center m=255 tiles detach as active boxes)"
        )

    # 3. Shore (`b00`) vs interior pool (`b01..b15`) temporal energy parity
    b00_motion = sub_step_sums[0] / nf
    b_rest = [sub_step_sums[j] / nf for j in range(1, 16)]
    mean_rest = sum(b_rest) / 15.0
    max_rest = max(b_rest)
    sub_ratio = mean_rest / max(0.15, b00_motion)
    max_sub_ratio = max_rest / max(0.15, b00_motion)
    if not (min_subcell_ratio <= sub_ratio <= max_subcell_ratio):
        errors.append(
            f"subcell_motion_ratio={sub_ratio:.2f} outside [{min_subcell_ratio:.2f}, {max_subcell_ratio:.2f}] "
            f"(b00={b00_motion:.2f}, b01..b15={mean_rest:.2f})"
        )
    if max_sub_ratio > max_single_subcell_ratio:
        errors.append(
            f"max_subcell_motion_ratio={max_sub_ratio:.2f} > {max_single_subcell_ratio:.2f} "
            "(hotspot subcell pops against calm shore water)"
        )

    # 4. Horizontal optical-flow shift consistency between `b00` and `b01..b15` over identical local pixels
    def _estimate_subcell_dx(g0: list[list[float]], g1: list[list[float]], ox: int, oy: int) -> int:
        best_dx = 0
        best_err = 1e9
        for dx in range(-3, 4):
            err = (
                sum(
                    abs(g0[oy + ly][ox + ((lx - dx) % 16)] - g1[oy + ly][ox + lx])
                    for ly in range(2, 14)
                    for lx in range(16)
                )
                / 192.0
            )
            err += 0.02 * abs(dx)
            if err < best_err:
                best_err = err
                best_dx = dx
        return best_dx

    worst_delta = 0
    opposite_jerks = 0
    for f in range(nf):
        g0 = frames_l[f]
        g1 = frames_l[(f + 1) % nf]
        best_b00_dx = _estimate_subcell_dx(g0, g1, 0, 0)

        for j in range(1, 16):
            ox, oy = (j % 4) * 16, (j // 4) * 16
            best_j_dx = _estimate_subcell_dx(g0, g1, ox, oy)
            delta = abs(best_j_dx - best_b00_dx)
            if delta > worst_delta:
                worst_delta = delta
            if best_b00_dx * best_j_dx < 0:
                opposite_jerks += 1

    if worst_delta > max_flow_delta or opposite_jerks > 0:
        errors.append(
            f"optical_flow_desync: max_flow_delta={worst_delta}px (limit {max_flow_delta}px), "
            f"opposite_sign_subcells={opposite_jerks} (center m=255 drifts against shore b00)"
        )

    # 5. Inner collar cliff (`d=1->2`) & per-frame `b00` vs `b01..b15` peak-highlight parity
    max_collar_cliff = 0.0
    max_peak_l_gap = 0.0
    for f in range(nf):
        gf = frames_l[f]
        b00_max_l = max(gf[ly][lx] for ly in range(16) for lx in range(16))
        rest_max_l = max(gf[y][x] for y in range(64) for x in range(64) if not (x < 16 and y < 16))
        if rest_max_l - b00_max_l > max_peak_l_gap:
            max_peak_l_gap = rest_max_l - b00_max_l

        in_s, in_c = 0.0, 0
        cl_s, cl_c = 0.0, 0
        for j in range(1, 16):
            ox, oy = (j % 4) * 16, (j // 4) * 16
            for y in range(2, 14):
                for x in range(2, 13):
                    in_s += abs(gf[oy + y][ox + x] - gf[oy + y][ox + x + 1])
                    in_c += 1
            for y in range(2, 13):
                for x in range(2, 14):
                    in_s += abs(gf[oy + y][ox + x] - gf[oy + y + 1][ox + x])
                    in_c += 1
            for k in range(2, 14):
                cl_s += abs(gf[oy + k][ox + 1] - gf[oy + k][ox + 2]) + abs(gf[oy + k][ox + 14] - gf[oy + k][ox + 13])
                cl_s += abs(gf[oy + 1][ox + k] - gf[oy + 2][ox + k]) + abs(gf[oy + 14][ox + k] - gf[oy + 13][ox + k])
                cl_c += 4
        cr = (cl_s / max(1, cl_c)) / max(0.35, in_s / max(1, in_c))
        if cr > max_collar_cliff:
            max_collar_cliff = cr

    if max_collar_cliff > 1.65:
        errors.append(
            f"collar_cliff_ratio={max_collar_cliff:.2f} > 1.65 "
            "(hard 2px b00 collar pasted onto unaligned 12x12 patch stamps visible inner boxes)"
        )
    if max_peak_l_gap > 14.0:
        errors.append(
            f"b00_peak_l_gap={max_peak_l_gap:.2f} > 14.0 "
            "(b01..b15 highlights missing from b00 on one or more frames, causing center cutout blink)"
        )

    return LiquidSequenceReport(
        series_id=sid,
        frames=nf,
        ok=not errors,
        mean_step_dl=mean_mid_step,
        loop_wrap_ratio=wrap_ratio,
        inner_border_motion_ratio=inner_border_ratio,
        subcell_motion_ratio=sub_ratio,
        max_subcell_motion_ratio=max_sub_ratio,
        max_flow_delta=worst_delta,
        errors=tuple(errors),
    )


@dataclass(frozen=True)
class BasinRimSpec:
    """3/4 recessed stone/rock/basalt/marble basin colors (inset=0, zero grass halo)."""

    lip_light: Color
    lip_mid: Color
    lip_dark: Color
    face_top: Color
    face_mid: Color
    face_dark: Color
    waterline: Color
    foam: Color
    joint_period: int = 8


@dataclass(frozen=True)
class CurbRimSpec:
    """Flush 3/4 stone/earth/snow/metal bevel curb colors (inset=0, zero grass halo)."""

    lip_light: Color
    lip_mid: Color
    lip_dark: Color
    inner_shade: Color | None = None


def _blend_to_palette(col: Color, target: Color, alpha: float, pal: tuple[Color, ...]) -> Color:
    if alpha <= 0.0:
        return col
    c_l = _rgb_to_oklab_l100(col[0], col[1], col[2])
    r = col[0] * (1.0 - alpha) + target[0] * alpha
    g = col[1] * (1.0 - alpha) + target[1] * alpha
    b = col[2] * (1.0 - alpha) + target[2] * alpha
    best = col
    best_d = 1e18
    for pc in pal:
        p_l = _rgb_to_oklab_l100(pc[0], pc[1], pc[2])
        if p_l > c_l + 0.5:
            continue
        d = (pc[0] - r) ** 2 + (pc[1] - g) ** 2 + (pc[2] - b) ** 2
        if d < best_d:
            best_d = d
            best = pc
    return best


def synthesize_basin_47(
    master_64: Image.Image,
    rim: BasinRimSpec,
    *,
    frame_idx: int = 0,
    n_frames: int = 8,
    seed: int = 0,
    foam_Animated: bool = True,
    style: str = "ashlar",
    flow_mode: str = "calm",
    recessed_collar: bool = False,
    organic_pit_rim: bool = False,
) -> tuple[dict[int, Image.Image], list[Image.Image]]:
    """Synthesize 47 canonical cells + 16 body sub-cells for a recessed 3/4 liquid basin.

    `style="ashlar"`: Dressed stone canal / sanctuary / vat masonry wall (`inset=0`, zero comb-teeth).
    `style="natural"`: Scalloped organic 3/4 boulder / cobble / peat / sandstone / basalt bank (`inset=0`, zero grass halo).
    """
    im64 = master_64.convert("RGBA")
    bodies_16 = [
        im64.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    b00 = bodies_16[0]
    b00_px = b00.load()
    assert b00_px is not None

    raw_rgba = im64.tobytes()
    pal_set = {
        (raw_rgba[i], raw_rgba[i + 1], raw_rgba[i + 2], raw_rgba[i + 3])
        for i in range(0, len(raw_rgba), 4)
    } | {
        rim.waterline,
        rim.face_dark,
        rim.face_mid,
        rim.lip_dark,
    }
    basin_pal: tuple[Color, ...] = tuple(sorted(pal_set))

    nat_n = (0, 0, 1, 1, 2, 1, 0, 0, 1, 2, 2, 1, 1, 0, 0, 0)
    nat_s = (0, 0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 0, 1, 0, 0, 0)
    nat_w = (0, 0, 1, 1, 0, 0, 1, 1, 2, 1, 0, 1, 1, 0, 0, 0)
    nat_e = (0, 0, 0, 1, 1, 1, 0, 0, 1, 2, 1, 0, 1, 0, 0, 0)

    # Periodic (mod 16) organic shoreline offsets for `organic_pit_rim` so adjacent tiles join with 0px step
    tau16 = 2.0 * math.pi / 16.0
    org_yn = tuple(
        5.15 + 0.65 * math.sin(tau16 * x + seed * 0.7) + 0.40 * math.cos(2.0 * tau16 * x + seed * 1.3)
        for x in range(16)
    )
    org_ys = tuple(
        12.75 - 0.50 * math.sin(tau16 * x + seed * 1.1 + 1.2) - 0.30 * math.cos(2.0 * tau16 * x + seed * 0.5)
        for x in range(16)
    )
    org_xw = tuple(
        2.75 + 0.55 * math.sin(tau16 * y + seed * 0.9 + 0.6) + 0.35 * math.cos(2.0 * tau16 * y + seed * 1.7)
        for y in range(16)
    )
    org_xe = tuple(
        12.25 - 0.55 * math.sin(tau16 * y + seed * 1.3 + 2.1) - 0.35 * math.cos(2.0 * tau16 * y + seed * 0.8)
        for y in range(16)
    )

    cells: dict[int, Image.Image] = {}
    jp = max(4, rim.joint_period)
    is_nat = style == "natural"

    for m in CANON_47:
        if m == 255:
            cells[m] = b00.copy()
            continue
        has_n = bool(m & DIRS["N"])
        has_e = bool(m & DIRS["E"])
        has_s = bool(m & DIRS["S"])
        has_w = bool(m & DIRS["W"])
        has_ne = bool(m & DIRS["NE"])
        has_se = bool(m & DIRS["SE"])
        has_sw = bool(m & DIRS["SW"])
        has_nw = bool(m & DIRS["NW"])

        if is_nat and organic_pit_rim:
            buf_org: list[Color] = []
            for y in range(16):
                for x in range(16):
                    col = b00_px[x, y]
                    # Continuous un-notched outer boundary (`d >= 0` inside bank, `< 0` in liquid),
                    # with organic wobble ONLY on the inner liquid shoreline (`gold_dungeon_lava.png` model).
                    wob_n = 0.45 * math.sin(tau16 * x + seed * 0.7)
                    wob_s = 0.35 * math.sin(tau16 * x + seed * 1.1 + 1.2)
                    wob_w = 0.35 * math.sin(tau16 * y + seed * 0.9 + 0.6)
                    wob_e = 0.35 * math.sin(tau16 * y + seed * 1.3 + 2.1)

                    # Smooth outer-distance `u` (`u = 0` at outer tile edge, `u = 1` at inner liquid shoreline)
                    u_list: list[float] = []
                    is_n_bank = False
                    if not has_n:
                        un = y / (4.8 + wob_n * (1.0 if y >= 3 else 0.0))
                        u_list.append(un)
                        if un <= 1.05:
                            is_n_bank = True
                    if not has_s:
                        u_list.append((15.0 - y) / (2.5 + wob_s * (1.0 if y <= 13 else 0.0)))
                    if not has_w:
                        u_list.append(x / (2.8 + wob_w * (1.0 if x >= 2 else 0.0)))
                    if not has_e:
                        u_list.append((15.0 - x) / (2.8 + wob_e * (1.0 if x <= 13 else 0.0)))

                    # Smooth curved outer-corner rounding (`gold_dungeon_lava.png`: 3-4px bevel + curved crown)
                    in_outer_corner_apron = False
                    if (not has_n) and (not has_w) and x < 6 and y < 7:
                        rc = math.hypot((5.8 - x) / 5.8, (6.2 - y) / 6.2)
                        u_c = 1.0 - rc
                        u_list = [u_c]
                        is_n_bank = (y <= x + 1) and (u_c >= 0.16)
                        if x + y <= 3:
                            in_outer_corner_apron = True
                    elif (not has_n) and (not has_e) and x > 9 and y < 7:
                        rc = math.hypot((x - 9.2) / 5.8, (6.2 - y) / 6.2)
                        u_c = 1.0 - rc
                        u_list = [u_c]
                        is_n_bank = (y <= (15 - x) + 1) and (u_c >= 0.16)
                        if (15 - x) + y <= 3:
                            in_outer_corner_apron = True
                    elif (not has_s) and (not has_w) and x < 5 and y > 10:
                        rc = math.hypot((4.8 - x) / 4.8, (y - 10.2) / 4.8)
                        u_list = [1.0 - rc]
                        is_n_bank = False
                        if x + (15 - y) <= 2:
                            in_outer_corner_apron = True
                    elif (not has_s) and (not has_e) and x > 10 and y > 10:
                        rc = math.hypot((x - 10.2) / 4.8, (y - 10.2) / 4.8)
                        u_list = [1.0 - rc]
                        is_n_bank = False
                        if (15 - x) + (15 - y) <= 2:
                            in_outer_corner_apron = True

                    # Rounded inner corner piers (zero 90-degree square blocks!)
                    if has_n and has_w and (not has_nw):
                        u_p = math.hypot(x / 3.4, y / 5.0)
                        if u_p < 1.35:
                            u_list.append(u_p)
                    if has_n and has_e and (not has_ne):
                        u_p = math.hypot((15 - x) / 3.4, y / 5.0)
                        if u_p < 1.35:
                            u_list.append(u_p)
                    if has_s and has_w and (not has_sw):
                        u_p = math.hypot(x / 3.2, (15 - y) / 2.8)
                        if u_p < 1.35:
                            u_list.append(u_p)
                    if has_s and has_e and (not has_se):
                        u_p = math.hypot((15 - x) / 3.2, (15 - y) / 2.8)
                        if u_p < 1.35:
                            u_list.append(u_p)

                    u_min = min(u_list) if u_list else 9.0
                    mottle = _h32(x, y, seed + 19) % 7

                    if u_min <= 1.0:
                        if in_outer_corner_apron or u_min <= 0.16:
                            # Continuous outer 1px earth/basalt bevel + rounded outer corners (zero zipper notches!)
                            col = rim.face_mid if mottle == 0 else rim.lip_mid
                        elif u_min <= 0.38:
                            # Continuous inner rim crown on N (gold_dungeon_lava ly=1 aa947a) & dark rim shadow on W/E/S
                            if is_n_bank:
                                col = rim.lip_light
                            else:
                                col = rim.lip_dark
                        elif is_n_bank:
                            # Continuous 3/4 north cliff face (gold_dungeon_lava ly=2..3 face_top, ly=4 face_dark)
                            if u_min <= 0.76:
                                col = rim.face_mid if mottle == 0 else rim.face_top
                            else:
                                col = rim.face_dark
                        else:
                            col = rim.face_mid if u_min <= 0.68 else rim.face_dark
                    else:
                        # 1-2px submerged dark pit-wall collar inside the liquid
                        if u_min <= 1.22:
                            col = _blend_to_palette(col, rim.waterline, 0.72, basin_pal)
                        elif u_min <= 1.42:
                            col = _blend_to_palette(col, rim.waterline, 0.36, basin_pal)

                    buf_org.append(col)

            cell = Image.new("RGBA", (16, 16))
            cell.putdata(buf_org)
            cells[m] = cell
            continue

        buf: list[Color] = []
        for y in range(16):
            for x in range(16):
                col = b00_px[x, y]

                bn = nat_n[(x + seed) % 16] if (is_nat and 2 <= x <= 13) else 0
                bs = nat_s[(x + seed * 3) % 16] if (is_nat and 2 <= x <= 13) else 0
                bw = nat_w[(y + seed) % 16] if (is_nat and 2 <= y <= 13) else 0
                be = nat_e[(y + seed * 3) % 16] if (is_nat and 2 <= y <= 13) else 0

                n_lim = (4 + bn) if is_nat else 5
                s_lim = (13 - bs) if is_nat else 14
                w_lim = (2 + bw) if is_nat else 1
                e_lim = (13 - be) if is_nat else 14

                corner_fill = False
                if is_nat:
                    if (not has_n) and (not has_w) and (x + y <= 7):
                        corner_fill = True
                    elif (not has_n) and (not has_e) and ((15 - x) + y <= 7):
                        corner_fill = True
                    elif (not has_s) and (not has_w) and (x + (15 - y) <= 5):
                        corner_fill = True
                    elif (not has_s) and (not has_e) and ((15 - x) + (15 - y) <= 5):
                        corner_fill = True

                in_n_wall = (not has_n) and y <= n_lim
                in_s_lip = (not has_s) and y >= s_lim
                in_w_curb = (not has_w) and x <= w_lim
                in_e_curb = (not has_e) and x >= e_lim

                pier_y = 4 if is_nat else 5
                in_nw_pier = has_n and has_w and (not has_nw) and x <= (2 if is_nat else 1) and y <= pier_y and (not is_nat or x + y <= 5)
                in_ne_pier = has_n and has_e and (not has_ne) and x >= (13 if is_nat else 14) and y <= pier_y and (not is_nat or (15 - x) + y <= 5)
                in_sw_pier = (
                    has_s and has_w and (not has_sw) and (x <= 2 and y >= 13 and (x + (15 - y) <= 4) if is_nat else (x <= 1 and y >= 14))
                )
                in_se_pier = (
                    has_s and has_e and (not has_se) and (x >= 13 and y >= 13 and ((15 - x) + (15 - y) <= 4) if is_nat else (x >= 14 and y >= 14))
                )

                j1 = 3 + (seed % 3)
                j2 = j1 + 6 + ((seed >> 1) % 2)
                cleft_s = x in (j1 + 1, (j2 + 2) % 14 + 1)
                cleft_n = (x == j1 + (1 if y >= 2 else 0)) or (x == j2 - (1 if y >= 2 else 0))
                cleft_y = y in (4 + (seed % 2), 11 + (seed % 2))

                if in_s_lip:
                    if is_nat:
                        if y == 15:
                            col = rim.face_mid if cleft_s else rim.lip_mid
                        elif y == s_lim:
                            col = rim.lip_mid if cleft_s else rim.lip_light
                        else:
                            col = rim.face_mid if cleft_s else rim.lip_mid
                    else:
                        col = rim.lip_mid if y == 15 else (rim.lip_mid if (x % jp == 0) else rim.lip_light)
                elif in_w_curb and not (in_n_wall and y == 0):
                    if is_nat:
                        if x == 0:
                            col = rim.face_mid if cleft_y else rim.lip_mid
                        elif x == w_lim and w_lim >= 2:
                            col = rim.waterline if y >= 4 else rim.face_dark
                        else:
                            col = rim.face_mid
                    else:
                        if x == 0:
                            col = rim.lip_mid if ((y + seed) % jp == 0) else rim.lip_light
                        else:
                            col = rim.face_dark if y <= 5 else rim.face_mid
                elif in_e_curb and not (in_n_wall and y == 0):
                    if is_nat:
                        if x == 15:
                            col = rim.face_mid if cleft_y else rim.lip_mid
                        elif x == e_lim and e_lim <= 12:
                            col = rim.waterline if y >= 4 else rim.face_mid
                        else:
                            col = rim.lip_mid if cleft_y else rim.lip_light
                    else:
                        if x == 14:
                            col = rim.lip_mid if ((y + seed) % jp == 0) else rim.lip_light
                        else:
                            col = rim.lip_mid
                elif in_n_wall or corner_fill:
                    if is_nat:
                        near_cleft = abs(x - j1) == 1 or abs(x - j2) == 1
                        if y == 0:
                            col = rim.lip_mid if (cleft_n or near_cleft) else rim.lip_light
                        elif y >= n_lim and not corner_fill:
                            col = rim.waterline
                        elif y == 1:
                            col = rim.face_mid if cleft_n else rim.face_top
                        elif y == 2:
                            col = rim.face_dark if cleft_n else rim.face_mid
                        else:
                            col = rim.face_dark
                    else:
                        # 6px two-course staggered recessed ashlar wall (matching gold_canal_water.png)
                        j_top = (x + 4) % jp == 0
                        j_bot = x % jp == 0
                        if y == 0:
                            col = rim.lip_mid if j_bot else rim.lip_light
                        elif y == 1:
                            col = rim.face_dark if j_top else rim.face_top
                        elif y == 2:
                            col = rim.face_dark if j_top else rim.face_mid
                        elif y == 3:
                            col = rim.face_dark
                        elif y == 4:
                            col = rim.face_dark if j_bot else rim.face_mid
                        else:
                            col = rim.waterline
                elif in_nw_pier or in_ne_pier:
                    outer_x = (x == 0) if in_nw_pier else (x == 15)
                    if y == 0:
                        col = rim.lip_mid if outer_x else rim.lip_light
                    elif y in (1, 2):
                        col = rim.face_mid if outer_x else rim.face_top
                    elif y in (3, 4):
                        col = rim.face_dark if y == 3 else rim.face_mid
                    else:
                        col = rim.waterline
                elif in_sw_pier or in_se_pier:
                    col = rim.lip_mid if y == 15 else rim.lip_light
                elif recessed_collar and not is_nat:
                    # Smooth 2-3px sunken 3/4 wall-shadow collar on N/W/E/S (zero isolated y=6 strobe!)
                    dn = (y - n_lim) if not has_n else 99
                    ds = (s_lim - y) if not has_s else 99
                    dw = (x - w_lim) if not has_w else 99
                    de = (e_lim - x) if not has_e else 99
                    d_pier = 99
                    if has_n and has_w and (not has_nw):
                        d_pier = min(d_pier, max(x - 1, y - 5))
                    if has_n and has_e and (not has_ne):
                        d_pier = min(d_pier, max(14 - x, y - 5))
                    if has_s and has_w and (not has_sw):
                        d_pier = min(d_pier, max(x - 1, 14 - y))
                    if has_s and has_e and (not has_se):
                        d_pier = min(d_pier, max(14 - x, 14 - y))
                    d_wall = min(dn, ds, dw, de, d_pier)
                    if d_wall == 1:
                        col = _blend_to_palette(col, rim.waterline, 0.78, basin_pal)
                    elif d_wall == 2:
                        col = _blend_to_palette(col, rim.waterline, 0.44, basin_pal)
                    elif dn == 3:
                        col = _blend_to_palette(col, rim.waterline, 0.22, basin_pal)
                else:
                    # Subtle animated shoreline shimmer ONLY below North wall (zero S/E/W comb-teeth!)
                    near_n_foam = (not has_n) and y == n_lim + 1 and (not in_w_curb) and (not in_e_curb)
                    near_s_shade = (not is_nat) and (not has_s) and y == s_lim - 1 and (not in_w_curb) and (not in_e_curb)
                    if near_n_foam and foam_Animated:
                        if flow_mode == "flow":
                            # Co-move RIGHT (+2px/frame) in exact lockstep with laminar stream current
                            phase = (x - frame_idx * 2 + seed) % 8
                            if phase in (1, 2):
                                col = rim.foam
                        else:
                            # Closed 1px-step half-pixel caterpillar lap (exact 1px transition at every frame & f{N-1}->f0 wrap)
                            nf_safe = max(2, n_frames)
                            if nf_safe == 2:
                                h_seq = [4, 5]
                            elif nf_safe == 3:
                                h_seq = [4, 5, 4]
                            else:
                                half = nf_safe // 2
                                a = half // 2
                                b = half - a
                                up = list(range(4, 4 + a)) + [4 + a] + list(range(4 + a - 1, 4, -1))
                                dn = list(range(4, 4 - b, -1)) + [4 - b] + list(range(4 - b + 1, 4))
                                h_seq = up + dn
                                while len(h_seq) < nf_safe:
                                    h_seq.append(4)
                            h_pos = h_seq[frame_idx % nf_safe]
                            foam_base = (h_pos // 2) % 8
                            foam_slots = (foam_base,) if (h_pos % 2 == 0) else (foam_base, (foam_base + 1) % 8)
                            if ((x + seed) % 8) in foam_slots:
                                col = rim.foam
                    elif near_s_shade:
                        col = rim.waterline if (_h32(x, y, seed + 31) % 3 == 0) else col

                buf.append(col)

        cell = Image.new("RGBA", (16, 16))
        cell.putdata(buf)
        cells[m] = cell

    return cells, bodies_16


def synthesize_natural_ground_47(
    master_64: Image.Image,
    rim: CurbRimSpec,
    *,
    seed: int = 0,
) -> tuple[dict[int, Image.Image], list[Image.Image]]:
    """Synthesize 47 canonical cells for loose outdoor earth/sand/snow/gravel/ash grounds (`inset=0`).

    Uses a soft, undulating 1-3px sloped natural material bank/drift edge with rounded corners
    and zero 8px rivet ticks or green grass pixels.
    """
    im64 = master_64.convert("RGBA")
    bodies_16 = [
        im64.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    b00 = bodies_16[0]
    b00_px = b00.load()
    assert b00_px is not None

    wob_a = (1, 1, 2, 2, 3, 2, 1, 1, 2, 3, 2, 2, 1, 1, 1, 1)
    wob_b = (1, 1, 1, 2, 2, 1, 2, 3, 2, 1, 1, 2, 2, 1, 1, 1)

    cells: dict[int, Image.Image] = {}
    for m in CANON_47:
        if m == 255:
            cells[m] = b00.copy()
            continue
        has_n = bool(m & DIRS["N"])
        has_e = bool(m & DIRS["E"])
        has_s = bool(m & DIRS["S"])
        has_w = bool(m & DIRS["W"])
        has_ne = bool(m & DIRS["NE"])
        has_se = bool(m & DIRS["SE"])
        has_sw = bool(m & DIRS["SW"])
        has_nw = bool(m & DIRS["NW"])

        buf: list[Color] = []
        for y in range(16):
            for x in range(16):
                col: Color = b00_px[x, y]
                wn = wob_a[(x + seed) % 16] if not has_n else 0
                ws = wob_b[(x + seed * 3) % 16] if not has_s else 0
                ww = wob_b[(y + seed) % 16] if not has_w else 0
                we = wob_a[(y + seed * 3) % 16] if not has_e else 0

                dn = y - wn if not has_n else 99
                ds = (15 - y) - ws if not has_s else 99
                dw = x - ww if not has_w else 99
                de = (15 - x) - we if not has_e else 99

                if (not has_n) and (not has_w) and (x + y < 5):
                    dn = min(dn, (x + y) - 4)
                if (not has_n) and (not has_e) and ((15 - x) + y < 5):
                    dn = min(dn, ((15 - x) + y) - 4)
                if (not has_s) and (not has_w) and (x + (15 - y) < 5):
                    ds = min(ds, (x + (15 - y)) - 4)
                if (not has_s) and (not has_e) and ((15 - x) + (15 - y) < 5):
                    ds = min(ds, ((15 - x) + (15 - y)) - 4)

                min_d = min(dn, ds, dw, de)
                if min_d <= -2:
                    col = rim.lip_dark
                elif min_d == -1:
                    if dn == min_d or dw == min_d:
                        col = rim.lip_light if (_h32(x, y, seed + 7) % 4 != 0) else rim.lip_mid
                    else:
                        col = rim.lip_mid if (_h32(x, y, seed + 9) % 3 != 0) else rim.lip_dark
                elif min_d == 0 and (_h32(x, y, seed + 13) % 2 == 0):
                    col = rim.lip_light if (dn == 0 or dw == 0) else rim.lip_mid
                else:
                    if has_n and has_w and (not has_nw) and (x + y < 3):
                        col = rim.lip_dark if (x == 0 and y == 0) else rim.lip_mid
                    elif has_n and has_e and (not has_ne) and ((15 - x) + y < 3):
                        col = rim.lip_dark if (x == 15 and y == 0) else rim.lip_mid
                    elif has_s and has_w and (not has_sw) and (x + (15 - y) < 3):
                        col = rim.lip_dark if (x == 0 and y == 15) else rim.lip_mid
                    elif has_s and has_e and (not has_se) and ((15 - x) + (15 - y) < 3):
                        col = rim.lip_dark if (x == 15 and y == 15) else rim.lip_mid

                buf.append(col)

        cell = Image.new("RGBA", (16, 16))
        cell.putdata(buf)
        cells[m] = cell

    return cells, bodies_16


def synthesize_curb_47(
    master_64: Image.Image,
    rim: CurbRimSpec,
    *,
    seed: int = 0,
) -> tuple[dict[int, Image.Image], list[Image.Image]]:
    """Synthesize 47 canonical cells + 16 body sub-cells for a flush 3/4 stone/earth/snow slab."""
    im64 = master_64.convert("RGBA")
    bodies_16 = [
        im64.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    b00 = bodies_16[0]
    b00_px = b00.load()
    assert b00_px is not None

    cells: dict[int, Image.Image] = {}
    for m in CANON_47:
        if m == 255:
            cells[m] = b00.copy()
            continue
        has_n = bool(m & DIRS["N"])
        has_e = bool(m & DIRS["E"])
        has_s = bool(m & DIRS["S"])
        has_w = bool(m & DIRS["W"])
        has_ne = bool(m & DIRS["NE"])
        has_se = bool(m & DIRS["SE"])
        has_sw = bool(m & DIRS["SW"])
        has_nw = bool(m & DIRS["NW"])

        buf: list[Color] = []
        for y in range(16):
            for x in range(16):
                col: Color = b00_px[x, y]
                joint_h = (x + seed) % 8 == 0
                joint_v = (y + seed) % 8 == 0

                if (not has_n) and y == 0:
                    col = rim.lip_dark if joint_h else rim.lip_mid
                elif (not has_n) and y == 1 and not ((not has_w and x == 0) or (not has_e and x == 15)):
                    col = rim.lip_mid if joint_h else rim.lip_light
                elif (not has_s) and y == 15:
                    col = rim.lip_dark
                elif (not has_s) and y == 14 and not ((not has_w and x == 0) or (not has_e and x == 15)):
                    col = rim.inner_shade if (rim.inner_shade and joint_h) else rim.lip_mid
                elif (not has_w) and x == 0:
                    col = rim.lip_dark if joint_v else rim.lip_mid
                elif (not has_w) and x == 1:
                    col = rim.lip_mid if joint_v else rim.lip_light
                elif (not has_e) and x == 15:
                    col = rim.lip_dark
                elif (not has_e) and x == 14:
                    col = rim.lip_mid
                elif has_n and has_w and (not has_nw) and x <= 1 and y <= 1:
                    col = rim.lip_dark if (x == 0 and y == 0) else rim.lip_light
                elif has_n and has_e and (not has_ne) and x >= 14 and y <= 1:
                    col = rim.lip_dark if (x == 15 and y == 0) else rim.lip_mid
                elif has_s and has_w and (not has_sw) and x <= 1 and y >= 14:
                    col = rim.lip_dark if y == 15 else rim.lip_mid
                elif has_s and has_e and (not has_se) and x >= 14 and y >= 14:
                    col = rim.lip_dark
                buf.append(col)

        cell = Image.new("RGBA", (16, 16))
        cell.putdata(buf)
        cells[m] = cell

    return cells, bodies_16


def synthesize_turf_47(
    master_64: Image.Image,
    grass_16: Image.Image,
    *,
    tuft_shade: Color | None = None,
    seed: int = 0,
) -> tuple[dict[int, Image.Image], list[Image.Image]]:
    """Synthesize 47 canonical cells + 16 body sub-cells for natural vegetation turf on meadow grass.

    Uses 1:1 unscaled `b00` for interior (`FRAME_SEAM = 0`) and deep 3-6px organic grass-tuft lobes
    with rounded corners and scattered 2x2 clump islands (zero dark-green box outline!).
    """
    im64 = master_64.convert("RGBA")
    g16 = grass_16.convert("RGBA")
    if g16.size != (16, 16):
        g16 = g16.crop((0, 0, 16, 16))
    bodies_16 = [
        im64.crop((tx * 16, ty * 16, (tx + 1) * 16, (ty + 1) * 16))
        for ty in range(4)
        for tx in range(4)
    ]
    b00 = bodies_16[0]
    b00_px = b00.load()
    g_px = g16.load()
    assert b00_px is not None and g_px is not None

    # Deep asymmetric edge-safe tuft profiles (2px at ends 0..1, 14..15 so seams align; 2..5px lobes inside!)
    lobe_a = (2, 2, 3, 4, 5, 4, 3, 2, 3, 4, 5, 3, 2, 3, 2, 2)
    lobe_b = (2, 2, 4, 5, 3, 2, 3, 4, 5, 4, 2, 3, 4, 2, 2, 2)
    _ = tuft_shade  # intentionally omitted: dark outlines create artificial dashed boxes on grass

    cells: dict[int, Image.Image] = {}
    for m in CANON_47:
        if m == 255:
            cells[m] = b00.copy()
            continue
        has_n = bool(m & DIRS["N"])
        has_e = bool(m & DIRS["E"])
        has_s = bool(m & DIRS["S"])
        has_w = bool(m & DIRS["W"])
        has_ne = bool(m & DIRS["NE"])
        has_se = bool(m & DIRS["SE"])
        has_sw = bool(m & DIRS["SW"])
        has_nw = bool(m & DIRS["NW"])

        buf: list[Color] = []
        for y in range(16):
            for x in range(16):
                pn = lobe_a[(x + seed) % 16] if (seed & 1) == 0 else lobe_b[(x + seed) % 16]
                ps = lobe_b[(x + seed * 3) % 16] if (seed & 1) == 0 else lobe_a[(x + seed * 3) % 16]
                pw = lobe_a[(y + seed) % 16] if (seed & 2) == 0 else lobe_b[(y + seed) % 16]
                pe = lobe_b[(y + seed * 3) % 16] if (seed & 2) == 0 else lobe_a[(y + seed * 3) % 16]
                if x in (0, 1, 14, 15):
                    pn, ps = 2, 2
                if y in (0, 1, 14, 15):
                    pw, pe = 2, 2

                dn = float(y - pn) if not has_n else 99.0
                ds = float((15 - y) - ps) if not has_s else 99.0
                dw = float(x - pw) if not has_w else 99.0
                de = float((15 - x) - pe) if not has_e else 99.0

                # Smooth rounded convex corners (radius ~6.5px)
                if (not has_n) and (not has_w):
                    dn = min(dn, (x + y) - 6.5)
                if (not has_n) and (not has_e):
                    dn = min(dn, ((15 - x) + y) - 6.5)
                if (not has_s) and (not has_w):
                    ds = min(ds, (x + (15 - y)) - 6.5)
                if (not has_s) and (not has_e):
                    ds = min(ds, ((15 - x) + (15 - y)) - 6.5)

                min_d = min(dn, ds, dw, de)
                # 2x2 clump feathering across [-1.0 .. +2.0] so grass tufts interlock naturally
                clump_h = _h32(x // 2, y // 2, seed + 23) % 4
                out_turf = min_d < 0.0 or (min_d < 1.2 and clump_h in (0, 1)) or (min_d < 2.2 and clump_h == 0)

                # Rounded concave inner corners
                if has_n and has_w and (not has_nw) and (x + y < 5):
                    out_turf = True
                elif has_n and has_e and (not has_ne) and ((15 - x) + y < 5):
                    out_turf = True
                elif has_s and has_w and (not has_sw) and (x + (15 - y) < 5):
                    out_turf = True
                elif has_s and has_e and (not has_se) and ((15 - x) + (15 - y) < 5):
                    out_turf = True

                buf.append(g_px[x, y] if out_turf else b00_px[x, y])

        cell = Image.new("RGBA", (16, 16))
        cell.putdata(buf)
        cells[m] = cell

    return cells, bodies_16


def render_composite_test_patch(
    cells: dict[int, Image.Image],
    bodies_16: list[Image.Image],
    bg_16: Image.Image,
) -> Image.Image:
    """Render an 11x6 composite test scene: 5x4 pool/plaza + 2-wide river/road + L-bend + 1x1 island."""
    w, h = 11, 6
    grid = [[False] * w for _ in range(h)]
    # 5x4 main pool/plaza at x=1..5, y=1..4
    for y in range(1, 5):
        for x in range(1, 6):
            grid[y][x] = True
    # 2-wide vertical channel + L-jog at x=7..8 (rows 0..3) turning into x=7..10 (rows 3..4)
    for y in range(0, 5):
        for x in (7, 8):
            grid[y][x] = True
    for y in (3, 4):
        for x in (9, 10):
            grid[y][x] = True
    # Single-cell accent at (10, 0) to test m=0 isolated cell (zero cardinal/diagonal neighbors)
    grid[0][10] = True

    im = Image.new("RGBA", (w * TILE_SIZE, h * TILE_SIZE))
    for y in range(h):
        for x in range(w):
            im.paste(bg_16, (x * TILE_SIZE, y * TILE_SIZE))
            if not grid[y][x]:
                continue
            m = 0
            for name, (dx, dy) in (
                ("N", (0, -1)),
                ("E", (1, 0)),
                ("S", (0, 1)),
                ("W", (-1, 0)),
                ("NE", (1, -1)),
                ("SE", (1, 1)),
                ("SW", (-1, 1)),
                ("NW", (-1, -1)),
            ):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h):
                    if ny < 0 and x in (7, 8):
                        m |= DIRS[name]
                    elif nx >= w and y in (3, 4):
                        m |= DIRS[name]
                elif grid[ny][nx]:
                    m |= DIRS[name]
            cm = canon_mask(m)
            if cm == 255:
                tile = bodies_16[(y % 4) * 4 + (x % 4)]
            else:
                tile = cells[cm]
            im.alpha_composite(tile, (x * TILE_SIZE, y * TILE_SIZE))
    return im


def _render_mini_basin_4x3(
    cells: dict[int, Image.Image],
    bodies_16: list[Image.Image],
    bg_16: Image.Image,
) -> Image.Image:
    """Render a 4x3 liquid basin (10 shore cells surrounding 2 interior `m=255` cells `b10, b11`)."""
    im = Image.new("RGBA", (4 * TILE_SIZE, 3 * TILE_SIZE))
    for py in range(3):
        for px_i in range(4):
            im.paste(bg_16, (px_i * TILE_SIZE, py * TILE_SIZE))
            m = 0
            if py > 0:
                m |= DIRS["N"]
            if px_i < 3:
                m |= DIRS["E"]
            if py < 2:
                m |= DIRS["S"]
            if px_i > 0:
                m |= DIRS["W"]
            if py > 0 and px_i < 3:
                m |= DIRS["NE"]
            if py < 2 and px_i < 3:
                m |= DIRS["SE"]
            if py < 2 and px_i > 0:
                m |= DIRS["SW"]
            if py > 0 and px_i > 0:
                m |= DIRS["NW"]
            cm = canon_mask(m)
            # Match map coordinates (x=1..4, y=1..3) so center cells are b10=(2,2) and b11=(3,2)
            tile = bodies_16[((py + 1) % 4) * 4 + ((px_i + 1) % 4)] if cm == 255 else cells[cm]
            im.alpha_composite(tile, (px_i * TILE_SIZE, py * TILE_SIZE))
    return im


def render_dual_context_qa_card(
    item_id: str,
    title: str,
    frames_cells: list[tuple[dict[int, Image.Image], list[Image.Image]]],
    grass_16: Image.Image,
    stone_16: Image.Image,
    *,
    scale: int = 3,
) -> Image.Image:
    """Render a dual-context QA card + 8-panel consecutive 4x3 basin animation strip for VQA."""
    c0, b0 = frames_cells[0]
    on_grass = render_composite_test_patch(c0, b0, grass_16)
    on_stone = render_composite_test_patch(c0, b0, stone_16)

    up_w = on_grass.width * scale
    up_h = on_grass.height * scale
    g_up = on_grass.resize((up_w, up_h), Image.Resampling.NEAREST)
    s_up = on_stone.resize((up_w, up_h), Image.Resampling.NEAREST)

    is_anim = len(frames_cells) > 1
    mini_scale = 2
    strip_gap = 16
    strip_h = (3 * TILE_SIZE * mini_scale + 24) if is_anim else 0
    sample_indices: list[int] = []
    if is_anim:
        nf = len(frames_cells)
        if nf <= 8:
            sample_indices = list(range(nf))
        else:
            # Consecutive opening steps (0,1,2,3) + 3 strictly distinct interior frames (< nf-1) + final wrap frame (nf-1)
            mids = [4 + ((nf - 4) * k - 1) // 4 for k in (1, 2, 3)]
            sample_indices = [0, 1, 2, 3, *mids, nf - 1]
    mini_w = 4 * TILE_SIZE * mini_scale
    strip_req_w = (
        16 + len(sample_indices) * mini_w + max(0, len(sample_indices) - 1) * strip_gap
        if is_anim
        else 0
    )
    card_w = max(up_w * 2 + 24, strip_req_w)
    card_h = 26 + up_h + strip_h + 10

    card = Image.new("RGBA", (card_w, card_h), (24, 28, 36, 255))
    draw = ImageDraw.Draw(card)
    draw.text((8, 6), f"{item_id}  ({title})  [L: grass | R: stone]", fill=(235, 240, 250, 255))
    card.paste(g_up, (8, 26))
    card.paste(s_up, (16 + up_w, 26))

    if is_anim:
        draw.text(
            (8, 28 + up_h),
            "4x3 Basin Temporal Strip (check 2 center m=255 tiles vs 10 shore tiles & wrap):",
            fill=(200, 215, 235, 255),
        )
        sx = 8
        sy = 44 + up_h
        for fi in sample_indices:
            cf, bf = frames_cells[fi]
            mini = _render_mini_basin_4x3(cf, bf, stone_16)
            m_up = mini.resize((mini.width * mini_scale, mini.height * mini_scale), Image.Resampling.NEAREST)
            card.paste(m_up, (sx, sy))
            draw.text((sx + 3, sy + 2), f"f{fi}", fill=(255, 245, 180, 255))
            sx += m_up.width + strip_gap

    return card


def compute_terrain_cells_digest(cells_root: str | Path, tid: str, frames: int = 1) -> str:
    """Compute a canonical SHA-256 digest binding every baked 16x16 cell (47 masks + 16 bodies x frames)."""
    root = Path(cells_root)
    is_liq = frames > 1
    h = hashlib.sha256()
    for f in range(frames):
        sub = root / tid / f"f{f}" if is_liq else root / tid
        for m in CANON_47:
            cp = sub / f"m{m:03d}.png"
            if not cp.is_file():
                raise FileNotFoundError(f"missing terrain cell: {cp}")
            h.update(f"f{f}/m{m:03d}:{pixel_sha256(cp)}\n".encode("ascii"))
        for b_idx in range(16):
            bp = sub / f"b{b_idx:02d}.png"
            if not bp.is_file():
                raise FileNotFoundError(f"missing terrain body cell: {bp}")
            h.update(f"f{f}/b{b_idx:02d}:{pixel_sha256(bp)}\n".encode("ascii"))
    return h.hexdigest()


def resolve_manifest_masters(manifest_path: str | Path, item: dict[str, Any]) -> list[tuple[str, Path]]:
    """Resolve `(rel_key, resolved_path)` pairs for every 64x64 master belonging to a manifest entry."""
    base = Path(manifest_path).resolve().parent
    tid = str(item.get("id", ""))
    frames = max(1, int(item.get("frames", 1)))
    mshas = item.get("masterSha256s")
    if isinstance(mshas, dict) and mshas:
        return [(str(rel), (base / str(rel)).resolve()) for rel in mshas.keys()]
    masters_list = item.get("masters")
    if isinstance(masters_list, list) and masters_list:
        return [(str(rel), (base / str(rel)).resolve()) for rel in masters_list]
    single = item.get("master")
    if isinstance(single, str) and single.strip():
        return [(single, (base / single).resolve())]
    if frames > 1:
        return [(f"masters/{tid}-f{f}.png", (base / "masters" / f"{tid}-f{f}.png").resolve()) for f in range(frames)]
    cand_sub = (base / "masters" / f"{tid}.png").resolve()
    cand_flat = (base / f"{tid}.png").resolve()
    if cand_flat.is_file() and not cand_sub.is_file():
        return [(f"{tid}.png", cand_flat)]
    return [(f"masters/{tid}.png", cand_sub)]


def manifest_liquid_map(manifest_path: str | Path) -> dict[Path, bool]:
    """Return a map from resolved master PNG path -> validated per-item liquid flag from a terrain manifest."""
    mp = Path(manifest_path)
    if not mp.is_file():
        return {}
    doc = json.loads(mp.read_text(encoding="utf-8"))
    entries = doc.get("terrains") or doc.get("items") or []
    out: dict[Path, bool] = {}
    for item in entries:
        if not isinstance(item, dict) or "id" not in item:
            continue
        is_liq = bool(item.get("liquid")) or int(item.get("frames", 1)) > 1
        for _rel, p in resolve_manifest_masters(mp, item):
            out[p] = is_liq
    return out


def _is_carbon_medium_vqa(vqa: dict[str, Any]) -> bool:
    """Require exact Gemini 4 Carbon model ID with medium thought_level."""
    raw_model = vqa.get("model")
    if not isinstance(raw_model, str):
        return False
    norm = " ".join(raw_model.strip().lower().split())
    thought = vqa.get("thought_level", vqa.get("thinkingLevel"))
    if norm == "gemini-4-carbon (thought_level: medium)":
        if thought is not None and (not isinstance(thought, str) or thought.strip().lower() != "medium"):
            return False
        return True
    if norm == "gemini-4-carbon":
        return isinstance(thought, str) and thought.strip().lower() == "medium"
    return False


def verify_vqa_receipts(
    manifest_path: str | Path,
    vqa_report_path: str | Path,
    *,
    min_score: float = 8.0,
    selected_masters: list[Path] | tuple[Path, ...] | None = None,
    require_master_digests: bool = False,
    require_cells_digest: bool = False,
    cells_root: str | Path | None = None,
) -> tuple[bool, list[str]]:
    """Verify SHA-bound Carbon 4 Medium adversarial VQA verdicts for terrain/liquid masters and baked cells."""
    if isinstance(min_score, bool) or not isinstance(min_score, (int, float)) or not math.isfinite(float(min_score)):
        return False, [f"min_score must be a finite number, got {min_score!r}"]
    min_score_f = float(min_score)

    mp = Path(manifest_path)
    vp = Path(vqa_report_path)
    if not mp.is_file():
        return False, [f"missing terrain manifest: {mp}"]
    if not vp.is_file():
        return False, [f"missing adversarial VQA report: {vp}"]

    manifest = json.loads(mp.read_text(encoding="utf-8"))
    vqa = json.loads(vp.read_text(encoding="utf-8"))

    if not _is_carbon_medium_vqa(vqa):
        return False, [
            f"adversarial VQA model must be exact gemini-4-carbon (thought_level: medium), got {vqa.get('model')!r}"
        ]

    verdicts: dict[str, dict[str, Any]] = {
        str(entry["id"]): entry for entry in vqa.get("items", []) if isinstance(entry, dict) and "id" in entry
    }
    errors: list[str] = []
    entries = [e for e in (manifest.get("terrains") or manifest.get("items") or []) if isinstance(e, dict) and "id" in e]
    if not entries:
        return False, [f"no terrain entries in {mp}"]

    entry_by_id: dict[str, dict[str, Any]] = {}
    entry_masters: dict[str, list[tuple[str, Path]]] = {}
    master_owner: dict[Path, tuple[str, str]] = {}
    for item in entries:
        tid = str(item["id"])
        entry_by_id[tid] = item
        ms = resolve_manifest_masters(mp, item)
        entry_masters[tid] = ms
        for rel_key, mpath in ms:
            master_owner[mpath] = (tid, rel_key)

    selected_by_tid: dict[str, list[tuple[str, Path]]] = {}
    if selected_masters is not None:
        for sp in selected_masters:
            rp = Path(sp).resolve()
            owner = master_owner.get(rp)
            if owner is None:
                errors.append(f"{Path(sp).name}: selected master is not covered by manifest {mp.name}")
                continue
            tid, rel_key = owner
            selected_by_tid.setdefault(tid, []).append((rel_key, rp))
        target_ids = list(selected_by_tid.keys())
    else:
        target_ids = [str(item["id"]) for item in entries]

    for tid in target_ids:
        item = entry_by_id[tid]
        qa_card_rel = item.get("qaCard")
        if not isinstance(qa_card_rel, str) or not qa_card_rel.strip():
            errors.append(f"{tid}: manifest entry missing required qaCard")
            continue
        card_p = (mp.parent / qa_card_rel).resolve()
        if not card_p.is_file():
            errors.append(f"{tid}: missing qaCard {card_p}")
            continue
        expected_sha = pixel_sha256(card_p)
        declared_card_sha = item.get("qaCardSha256")
        if declared_card_sha is not None and str(declared_card_sha) != expected_sha:
            errors.append(
                f"{tid}: manifest qaCardSha256 mismatch (manifest={str(declared_card_sha)[:12]} != current={expected_sha[:12]})"
            )

        rec = verdicts.get(tid)
        if rec is None:
            errors.append(f"{tid}: missing from adversarial VQA report")
            continue
        if str(rec.get("verdict", "")).upper() != "PASS":
            errors.append(f"{tid}: VQA verdict={rec.get('verdict')!r} ({rec.get('reason', 'no reason')})")
            continue

        raw_score = rec.get("score")
        if raw_score is None or isinstance(raw_score, bool):
            errors.append(f"{tid}: malformed VQA score={raw_score!r}")
            continue
        try:
            score = float(raw_score)
        except (TypeError, ValueError):
            errors.append(f"{tid}: malformed VQA score={raw_score!r}")
            continue
        if not math.isfinite(score):
            errors.append(f"{tid}: non-finite VQA score={raw_score!r}")
            continue
        if score < min_score_f:
            errors.append(f"{tid}: VQA score={score:.1f} < {min_score_f:.1f}")

        rec_sha = str(rec.get("sha256", ""))
        if not rec_sha or rec_sha != expected_sha:
            errors.append(
                f"{tid}: VQA sha256 mismatch (receipt={rec_sha[:12]} != current={expected_sha[:12]})"
            )

        # Verify master digests for selected masters (or all masters when require_master_digests is set)
        rec_mshas = rec.get("masterSha256s") if isinstance(rec.get("masterSha256s"), dict) else {}
        item_mshas = item.get("masterSha256s") if isinstance(item.get("masterSha256s"), dict) else {}
        all_ms = entry_masters[tid]
        masters_to_check = all_ms if (selected_masters is None or len(all_ms) > 1) else selected_by_tid[tid]
        must_bind_master = (selected_masters is not None) or require_master_digests or bool(rec_mshas or item_mshas or rec.get("masterSha256") or item.get("masterSha256"))
        if must_bind_master:
            for rel_key, mpath in masters_to_check:
                rec_b = rec_mshas.get(rel_key) or rec_mshas.get(mpath.name) or (rec.get("masterSha256") if len(all_ms) == 1 else None)
                if require_master_digests and not rec_b:
                    errors.append(f"{tid}: receipt lacks master digest for {rel_key}")
                    continue
                item_b = item_mshas.get(rel_key) or item_mshas.get(mpath.name) or (item.get("masterSha256") if len(all_ms) == 1 else None)
                if rec_b and item_b and str(rec_b) != str(item_b):
                    errors.append(f"{tid}: master digest mismatch between manifest and receipt for {rel_key}")
                    continue
                bound_msha = str(rec_b or item_b or "")
                if not bound_msha:
                    errors.append(f"{tid}: missing bound master digest for {rel_key}")
                    continue
                if not mpath.is_file():
                    errors.append(f"{tid}: missing master PNG {mpath}")
                    continue
                live_msha = pixel_sha256(mpath)
                if live_msha != bound_msha:
                    errors.append(
                        f"{tid}: master {rel_key} sha256 mismatch (bound={bound_msha[:12]} != current={live_msha[:12]})"
                    )

        # Verify per-cell rollup digest when required or when cellsSha256 is bound and cells_root is present
        croot = Path(cells_root) if cells_root is not None else (mp.parent / "cells")
        rec_csha = str(rec.get("cellsSha256") or "")
        item_csha = str(item.get("cellsSha256") or "")
        if require_cells_digest or (rec_csha and (croot / tid).is_dir()):
            if not rec_csha:
                errors.append(f"{tid}: missing receipt-bound cellsSha256")
                continue
            if item_csha and item_csha != rec_csha:
                errors.append(f"{tid}: manifest/receipt cellsSha256 mismatch")
                continue
            try:
                live_csha = compute_terrain_cells_digest(croot, tid, max(1, int(item.get("frames", 1))))
                if live_csha != rec_csha:
                    errors.append(
                        f"{tid}: baked cellsSha256 mismatch (receipt={rec_csha[:12]} != current={live_csha[:12]})"
                    )
            except FileNotFoundError as exc:
                errors.append(f"{tid}: {exc}")

    return (len(errors) == 0), errors
