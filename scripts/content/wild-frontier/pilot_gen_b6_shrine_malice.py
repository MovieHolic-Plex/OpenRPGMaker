#!/usr/bin/env python3
"""BoTW 2D Open-World Pilot — Batch 6: Malice Goop, Shrine Interior Floor & Hero Props.

Genuine `object-gen-v2` Carbon 4 Medium pixel craft locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255):
  1. `malice-pool` (`64x64` shared-seam liquid master + 47-blob `synthesize_basin_47`
     organic corrupted plum/basalt pit rim, 0 green pixels, `std <= 14.0, grad <= 8.5`
     across all `b00..b15` & `v_0..v_4`).
  2. `shrine-floor` (`64x64` shared-seam stone floor master + 47-blob `synthesize_curb_47`
     beveled Sheikah slate rim, `verify_shared_seam_64(..., is_liquid=False)`,
     `std <= 11.0, grad <= 6.5` across all `b00..b15` & `v_0..v_4`).
  3. 6 Transparent Hero Interactive Props (`props/`):
     - `malice-eye.png` (32x32)
     - `iron-magnesis-crate.png` (32x32)
     - `sheikah-chest-closed.png` (16x16)
     - `sheikah-chest-open.png` (16x16)
     - `luminous-ore.png` (16x16)
     - `rare-ore.png` (16x16)
  4. Visual QA sheets:
     - `_qa_malice_3x.png`
     - `_qa_shrine_floor_3x.png`
     - `_qa_props_4x.png`
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import _rgb_to_oklab_l100, load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    BasinRimSpec,
    Color,
    CurbRimSpec,
    canon_mask,
    synthesize_basin_47,
    synthesize_curb_47,
    verify_shared_seam_64,
)
from objectgen_v2.terrain_packs import (  # noqa: E402
    make_outer_tex,
    render_terrain_qa_sheet,
    tile_contrast_metrics,
    verify_terrain_pack_dir,
)

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/botw_pilot/b6_shrine_malice"
)

T = 16
CLEAR: Color = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        out[name] = cols
    return out


def h2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def array_contrast_metrics(arr: np.ndarray) -> tuple[float, float, float]:
    rgba = arr.astype(np.float32)
    luma = 0.299 * rgba[:, :, 0] + 0.587 * rgba[:, :, 1] + 0.114 * rgba[:, :, 2]
    opaque = rgba[:, :, 3] >= 128
    if not np.any(opaque):
        return 0.0, 0.0, 0.0
    vals = luma[opaque]
    std = float(np.std(vals))
    rng = float(np.max(vals) - np.min(vals))
    gx_mask = opaque[:, 1:] & opaque[:, :-1]
    gy_mask = opaque[1:, :] & opaque[:-1, :]
    gx = np.abs(luma[:, 1:] - luma[:, :-1])[gx_mask]
    gy = np.abs(luma[1:, :] - luma[:-1, :])[gy_mask]
    denom = gx.size + gy.size
    grad = float((gx.sum() + gy.sum()) / denom) if denom > 0 else 0.0
    return std, rng, grad


def tile_mean_oklab_l_arr(arr: np.ndarray) -> float:
    tot = 0.0
    h, w, _ = arr.shape
    for y in range(h):
        for x in range(w):
            r, g, b, _ = arr[y, x]
            tot += _rgb_to_oklab_l100(int(r), int(g), int(b))
    return tot / (w * h)


def assemble_master_64(subcells: list[np.ndarray]) -> Image.Image:
    """Assemble 16 16x16 subcells into a 64x64 master enforcing exact border ring parity."""
    assert len(subcells) == 16
    b00 = subcells[0]
    master = np.zeros((64, 64, 4), dtype=np.uint8)
    for j in range(16):
        cell = subcells[j].copy()
        if j > 0:
            cell[0, :] = b00[0, :]
            cell[15, :] = b00[15, :]
            cell[:, 0] = b00[:, 0]
            cell[:, 15] = b00[:, 15]
        tx, ty = j % 4, j // 4
        master[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16] = cell
    return Image.fromarray(master, "RGBA")


def assert_zero_green_pixels(folder: Path, master_path: Path, R: dict[str, list[Color]]) -> None:
    """Strictly forbid green/foliage/lawn/moss/midori pixels on non-vegetated Malice assets."""
    green_rgbs = {
        c[:3]
        for rname in ("lawn", "green", "foliage", "moss", "midori")
        for c in R[rname]
    }
    paths = [master_path, *sorted(folder.glob("*.png"))]
    for p in paths:
        im = Image.open(p).convert("RGBA")
        raw = im.tobytes()
        for i in range(0, len(raw), 4):
            if raw[i + 3] == 0:
                continue
            rgb = (raw[i], raw[i + 1], raw[i + 2])
            if rgb in green_rgbs:
                raise AssertionError(f"{p.name} contains forbidden green pixel {rgb}!")


# ===========================================================================
# 1. MALICE-POOL — Calamity Ganon Malice Goop (64x64 Shared-Seam Liquid)
# ===========================================================================

def _dist_seg(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> float:
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0.0:
        return math.hypot(px - ax, py - ay)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - bx, py - by)
    t = c1 / c2
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy))


def _dist_polyline(px: float, py: float, pts: list[tuple[float, float]]) -> float:
    best = 999.0
    for i in range(len(pts) - 1):
        d = _dist_seg(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
        if d < best:
            best = d
    return best


def build_malice_pool_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam Calamity Ganon Malice Goop master.

    - Deep dark-plum/kuro swirling ooze (`kuro[0]`, `ink[0]`, `cha[0]`, `aka[0]`)
    - Eerie pulsing crimson-magenta veins (`red[0..2]`, `aka[1..2]`, `pink[0..2]`)
    - Torus-continuous seam entry points across all 4 edges of `b00` (`x in {0,1,14,15}`,
      `y in {0,1,14,15}`), with 16 distinct meandering/branching organic vein networks inside
      `2..13 x 2..13` so tiled pools have ZERO 16px stamp grid and matched luminance/density!
    """
    c_abyss = R["kuro"][0]     # #14121f (Y=20, L=19.1) abyssal ooze trough
    c_ooze0 = R["ink"][0]      # #1a1226 (Y=23, L=20.3) dark corrupted plum
    c_ooze1 = R["cha"][0]      # #24142a (Y=27, L=22.4) main plum sludge body
    c_ooze2 = R["aka"][0]      # #2b1430 (Y=30, L=23.8) swirling plum swell
    c_bed = R["red"][0]        # #3a1030 (Y=32, L=25.6) dark claret vein bed
    c_sh_m = R["pink"][0]      # #3c1c38 (Y=41, L=28.3) magenta-plum vein shoulder
    c_sh_r = R["aka"][1]       # #4a1c34 (Y=44, L=30.4) crimson-plum vein shoulder
    c_vein_r = R["red"][1]     # #641a30 (Y=51, L=34.6) crimson malice vein
    c_vein_p = R["pink"][1]    # #6a3050 (Y=69, L=39.8) glowing magenta vein
    c_pulse_r = R["red"][2]    # #8e2a30 (Y=73, L=44.0) vivid crimson pulse
    c_pulse_p = R["pink"][2]   # #984c6a (Y=102, L=51.9) hot magenta vein node

    tau = 2.0 * math.pi / 16.0

    # Shared border crossings:
    # Horizontal seam enters left at (0.0, 9.0) -> (1.6, 9.0) and exits right at (14.4, 9.0) -> (16.0, 9.0)
    # Vertical seam enters top at (7.0, 0.0) -> (7.0, 1.6) and exits bottom at (7.0, 14.4) -> (7.0, 16.0)
    # In b00 (used by 1-tile corridors), a smooth undulating horizontal vein y=8..10 flows continuously
    # left-to-right (zero "\ \ \ \" corridor chops!) with asymmetric offset Y-tributaries to top/bottom
    # (zero "+" crosshair!), while b01..b15 connect the 4 seam anchors via 15 diverse organic webs!
    configs: list[tuple[list[list[tuple[float, float]]], list[tuple[int, int]]]] = [
        # b00: continuous sinuous horizontal vein (y=8.2..9.8) + offset north/south tributaries (no '+' cross!)
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (4.8, 8.1), (8.6, 9.8), (12.2, 8.4), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (5.4, 4.8), (4.8, 8.1)],
                [(9.6, 9.6), (8.2, 12.4), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(10, 9), (5, 6), (8, 12)],
        ),
        # b01: wide sweeping S-arch north-to-east + west-to-south counter-tendril
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (9.8, 4.6), (12.4, 7.6), (14.4, 9.0), (16.5, 9.0)],
                [(-0.5, 9.0), (1.6, 9.0), (4.4, 10.8), (6.4, 12.8), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(10, 5), (4, 11), (12, 8)],
        ),
        # b02: west-to-north crescent + south-to-east sweep + inner capillary
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (4.2, 6.4), (6.4, 3.6), (7.0, 1.6), (7.0, -0.5)],
                [(7.0, 16.5), (7.0, 14.4), (9.6, 11.8), (12.4, 9.8), (14.4, 9.0), (16.5, 9.0)],
                [(5.2, 5.4), (9.4, 8.4)],
            ],
            [(4, 6), (10, 11), (8, 7)],
        ),
        # b03: organic malice eddy ring with 4 radiating roots
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (9.6, 4.8), (10.4, 8.2), (8.2, 11.4), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (5.0, 7.2), (9.6, 4.8)],
                [(10.4, 8.2), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(10, 6), (5, 7), (9, 11)],
        ),
        # b04: low undulating river vein + high forked nerve
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (5.6, 11.2), (10.4, 10.6), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (8.8, 5.4), (11.6, 6.8)],
                [(5.6, 11.2), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(6, 11), (9, 5), (11, 10)],
        ),
        # b05: sinuous vertical spine shifted west + east capillary branch
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (4.8, 5.4), (5.2, 10.2), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (4.8, 8.4)],
                [(5.2, 7.2), (10.2, 8.2), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(5, 6), (10, 8), (6, 12)],
        ),
        # b06: high north-bowing horizontal wave + twin south drips
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (5.2, 5.8), (10.2, 6.2), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (6.2, 5.8)],
                [(9.4, 6.4), (7.6, 11.2), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(6, 6), (11, 7), (8, 11)],
        ),
        # b07: diagonal Z-fold tendril
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (10.6, 4.8), (5.4, 9.8), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (5.4, 9.8)],
                [(10.6, 4.8), (12.4, 7.6), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(10, 5), (6, 10), (12, 8)],
        ),
        # b08: disconnected twin bends + floating inner pulse wisp
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (5.2, 5.2), (1.6, 9.0), (-0.5, 9.0)],
                [(16.5, 9.0), (14.4, 9.0), (10.8, 10.6), (7.0, 14.4), (7.0, 16.5)],
                [(7.6, 6.8), (10.4, 8.2)],
            ],
            [(5, 5), (11, 11), (9, 7)],
        ),
        # b09: broad eastern meander loop
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (11.2, 4.2), (12.2, 8.6), (9.2, 11.8), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (5.8, 8.4)],
                [(12.2, 8.6), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(11, 4), (12, 9), (4, 9)],
        ),
        # b10: Y-forked west-to-east surge
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (6.4, 8.2), (10.8, 6.2), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (8.2, 4.6), (10.8, 6.2)],
                [(6.4, 8.2), (6.8, 11.8), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(6, 8), (11, 6), (7, 12)],
        ),
        # b11: hooked claw tendril
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (5.6, 5.6), (9.4, 8.8), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (4.6, 10.6)],
                [(9.4, 8.8), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(6, 6), (9, 9), (4, 10)],
        ),
        # b12: twin organic arches
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (9.6, 5.2), (14.4, 9.0), (16.5, 9.0)],
                [(-0.5, 9.0), (1.6, 9.0), (5.4, 11.0), (7.0, 14.4), (7.0, 16.5)],
                [(5.4, 6.4), (8.4, 9.4)],
            ],
            [(10, 5), (5, 11), (7, 8)],
        ),
        # b13: deep southern trough + northern spur
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (5.2, 11.8), (9.8, 11.4), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (6.8, 5.6)],
                [(8.0, 11.6), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(5, 12), (10, 11), (7, 5)],
        ),
        # b14: S-meander vertical + lateral offshoots
        (
            [
                [(7.0, -0.5), (7.0, 1.6), (9.8, 5.4), (5.8, 10.4), (7.0, 14.4), (7.0, 16.5)],
                [(-0.5, 9.0), (1.6, 9.0), (5.8, 10.4)],
                [(9.8, 5.4), (12.6, 7.8), (14.4, 9.0), (16.5, 9.0)],
            ],
            [(10, 5), (6, 10), (12, 8)],
        ),
        # b15: braided horizontal double-filament
        (
            [
                [(-0.5, 9.0), (1.6, 9.0), (6.2, 7.2), (10.8, 9.8), (14.4, 9.0), (16.5, 9.0)],
                [(7.0, -0.5), (7.0, 1.6), (6.2, 7.2)],
                [(8.6, 8.6), (7.0, 14.4), (7.0, 16.5)],
            ],
            [(6, 7), (11, 10), (8, 11)],
        ),
    ]

    def paint_subcell(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        paths, pulses = configs[j]
        phase_j = j * 0.65
        for y in range(T):
            for x in range(T):
                # Periodic background ooze swirl (locked on outer 2px border so seams match 100%)
                is_border_band = x in (0, 1, 14, 15) or y in (0, 1, 14, 15)
                ph = 0.0 if is_border_band else phase_j
                swirl = (
                    math.sin(tau * (x + y) + 0.5)
                    + 0.75 * math.cos(tau * (x - y * 1.0) + ph * 0.4)
                    + 0.45 * math.sin(tau * (2 * x + y) - 0.8)
                )
                d_min = min(_dist_polyline(float(x), float(y), pts) for pts in paths)
                n_jit = (h2(x, y, 71 + (0 if is_border_band else j * 13)) % 100) / 100.0

                if d_min <= 0.45:
                    # Crisp 1px glowing crimson-magenta vein core
                    col = c_vein_p if ((x + y + j) % 2 == 0) else c_vein_r
                elif d_min <= 1.08:
                    # Smoldering crimson/magenta vein shoulder
                    col = c_vein_r if n_jit < 0.22 else (c_sh_r if ((x + y) % 2 == 0) else c_sh_m)
                elif d_min <= 1.85:
                    # Soft dark claret-plum transition halo (keeps mean_grad ultra-smooth!)
                    col = c_sh_m if n_jit < 0.18 else (c_bed if n_jit < 0.72 else c_ooze2)
                else:
                    # Deep dark-plum/kuro swirling ooze body
                    if swirl < -1.10:
                        col = c_abyss
                    elif swirl < -0.22:
                        col = c_ooze0
                    elif swirl < 0.65:
                        col = c_ooze1
                    else:
                        col = c_ooze2
                arr[y, x] = col

        # Add cushioned pulsing magenta-crimson hotspots strictly inside 3..12 x 3..12
        for idx_p, (px, py) in enumerate(pulses):
            if 3 <= px <= 12 and 3 <= py <= 12:
                arr[py, px] = c_pulse_p if (idx_p == 0) else (c_pulse_r if idx_p == 1 else c_vein_p)
                # Ensure 1-step glowing cushion around hotspot so grad stays gentle
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = px + dx, py + dy
                    if tuple(arr[ny, nx]) in (c_abyss, c_ooze0, c_ooze1, c_ooze2, c_bed):
                        arr[ny, nx] = c_vein_r if (idx_p > 0) else c_vein_p

        return arr

    b00 = paint_subcell(0)
    subcells = [b00]
    for j in range(1, 16):
        cj = paint_subcell(j)
        # Lock outer 2px collar to b00 so cross-tile transitions have zero cliff or seam
        cj[0:2, :] = b00[0:2, :]
        cj[14:16, :] = b00[14:16, :]
        cj[:, 0:2] = b00[:, 0:2]
        cj[:, 14:16] = b00[:, 14:16]
        subcells.append(cj)

    return assemble_master_64(subcells)


# ===========================================================================
# 2. SHRINE-FLOOR — Sheikah Shrine Interior Stone Floor (64x64 Shared-Seam)
# ===========================================================================

def build_shrine_floor_master(R: dict[str, list[Color]]) -> Image.Image:
    """Build 64x64 shared-seam Sheikah Shrine Interior Stone Floor master.

    - Honed dark slate-charcoal flagstones (`tarmac[1..3]`, `kuro[2..3]`, `ibushi[2]`, `steel[2]`)
    - Continuous subtle ancient geometric carved seams crossing tile boundaries at `x/y in {4, 12}`
      (avoiding crude 16x16 box outlines on `x=0, y=0`!)
    - Whisper-soft glowing cyan rune micro-accents (`teal[1..2]`, `glass[2..3]`) in recessed corners
    - Strictly satisfies `verify_shared_seam_64(..., is_liquid=False)` (`oklab_dl_span <= 20.0`,
      `adj_oklab_dl <= 3.2`) and `std <= 11.0, grad <= 6.5` across ALL `b00..b15`!
    """
    c_pocket = R["kuro"][2]      # #2f2e42 (L=31.1, Y=49) deep carved corner intersection pocket
    c_recess = R["tile"][1]      # #2c3858 (L=34.6, Y=56) cool blue-slate rune socket
    c_seam = R["tarmac"][1]      # #3a3848 (L=34.9, Y=58) sleek honed geometric stone groove
    c_slate_a = R["tarmac"][2]   # #434151 (L=38.4, Y=67) honed dark slate slab A
    c_slate_b = R["kuro"][3]     # #414257 (L=38.7, Y=68) honed cool charcoal-slate slab B
    c_slate_c = R["ibushi"][2]   # #464558 (L=39.9, Y=71) subtle honed chamfer bevel
    c_bevel = R["ibushi"][2]     # #464558 (L=39.9, Y=71) sleek upper-left slab chamfer
    c_hi = R["steel"][2]         # #484a58 (L=41.3, Y=75) subtle honed sheen
    c_shadow = R["tarmac"][2]    # #434151 (L=38.4, Y=67) flush honed approach

    # Cyan rune micro-accent ramp (max L = 50.0 -> 50.0 - 31.1 = 18.9 <= 20.0 Oklab dL span!)
    c_rune_dim = R["teal"][1]    # #144a50 (L=37.7, Y=59) recessed teal rune channel
    c_rune_cushion = R["glass"][2]  # #224868 (L=39.0, Y=64)
    c_rune_mid = R["teal"][2]    # #20706c (L=49.7, Y=88) glowing cyan-teal rune dot
    c_rune_glow = R["glass"][3]  # #346a86 (L=50.0, Y=93) soft Sheikah cyan corner spark

    def build_base_slab(j: int) -> np.ndarray:
        arr = np.zeros((T, T, 4), dtype=np.uint8)
        # Sleek honed slate surface (calm low-noise stone planes)
        for y in range(T):
            for x in range(T):
                in_center = (4 < x < 12) and (4 < y < 12)
                hv = h2(x, y, 301 + j * 17)
                if in_center:
                    col = c_slate_b if hv < 190 else c_slate_a
                else:
                    col = c_slate_a if hv < 190 else c_slate_b
                arr[y, x] = col

        # Continuous multi-tile Sheikah ashlar & circuit seam lines crossing borders at 4 and 12!
        # Every inner joint terminates cleanly on a perpendicular seam (zero dangling 1px stubs!).
        mode = j % 4
        for k in range(T):
            arr[4, k] = c_seam
            arr[12, k] = c_seam
            if 0 < k < 15:
                arr[5, k] = c_bevel
                arr[13, k] = c_bevel

        if mode == 0:
            # Running-bond ashlar + central Sheikah tablet (vertical seams at x=4 on top/bottom, x=12 full)
            for k in range(T):
                if k <= 4 or k >= 12:
                    arr[k, 4] = c_seam
                    if 0 < k < 15:
                        arr[k, 5] = c_bevel
                arr[k, 12] = c_seam
                if 0 < k < 15:
                    arr[k, 13] = c_bevel
            # Delicate carved Sheikah stepped circuit motif inside center slab (x=6..10, y=7..9)
            for xk in range(6, 11):
                arr[8, xk] = c_seam
                arr[9, xk] = c_bevel
            arr[7, 6] = c_seam
            arr[9, 10] = c_seam
        elif mode == 1:
            # Alternating running-bond ashlar (x=4 full vertical seam, x=12 on outer bands 0..4 & 12..15)
            for k in range(T):
                arr[k, 4] = c_seam
                if 0 < k < 15:
                    arr[k, 5] = c_bevel
                if k <= 4 or k >= 12:
                    arr[k, 12] = c_seam
                    if 0 < k < 15:
                        arr[k, 13] = c_bevel
            # Subtle ancient Sheikah corner bracket engraving inside slab
            for d in range(3):
                arr[6, 7 + d] = c_seam
                arr[6 + d, 7] = c_seam
                arr[10, 8 + d] = c_seam
                arr[8 + d, 10] = c_seam
        elif mode == 2:
            # Square sanctuary slab (x=4 and x=12 full) with recessed inner corner notches
            for k in range(T):
                arr[k, 4] = c_seam
                arr[k, 12] = c_seam
                if 0 < k < 15:
                    arr[k, 5] = c_bevel
                    arr[k, 13] = c_bevel
            for cx, cy in ((5, 5), (11, 5), (5, 11), (11, 11)):
                arr[cy, cx] = c_recess
        else:
            # Interlocking twin-course Sheikah bridge stone with center vertical divider at x=8
            for k in range(T):
                if k <= 4 or k >= 12:
                    arr[k, 4] = c_seam
                    arr[k, 12] = c_seam
                    if 0 < k < 15:
                        arr[k, 5] = c_bevel
                        arr[k, 13] = c_bevel
            for yk in range(4, 13):
                arr[yk, 8] = c_seam
                if 4 < yk < 12:
                    arr[yk, 9] = c_bevel

        # Corner intersections
        for ix in (4, 12):
            for iy in (4, 12):
                arr[iy, ix] = c_pocket

        # Whisper-soft glowing cyan rune micro-accents in recessed corners!
        # Keep b00 ultra-sleek (1 subtle L-shaped cyan corner accent at (11, 11) so 1-tile corridors
        # have delicate single-corner Sheikah rune pips without twin-dot diagonal clutter), and vary
        # single/paired recessed corner runes across b01..b15 so halls sparkle organically!
        corner_sets: tuple[tuple[tuple[int, int, int, int], ...], ...] = (
            ((11, 11, -1, -1),),
            ((5, 5, 1, 1),),
            ((11, 5, -1, 1),),
            ((5, 11, 1, -1), (13, 13, 1, 1)),
            ((3, 11, -1, -1),),
            ((11, 11, -1, -1), (5, 3, 1, -1)),
            ((13, 5, 1, 1),),
            ((5, 5, 1, 1), (11, 11, -1, -1)),
        )
        cset = corner_sets[j % len(corner_sets)]
        for idx_r, (rx, ry, sx, sy) in enumerate(cset):
            if 2 <= rx <= 13 and 2 <= ry <= 13:
                arr[ry, rx] = c_rune_mid if (j == 0 or idx_r > 0) else c_rune_glow
                if 2 <= rx + sx <= 13:
                    arr[ry, rx + sx] = c_rune_dim
                if 2 <= ry + sy <= 13:
                    arr[ry + sy, rx] = c_rune_cushion
                if 2 <= rx - sx <= 13 and tuple(arr[ry, rx - sx]) in (c_seam, c_pocket):
                    arr[ry, rx - sx] = c_recess

        # Ensure every single subcell j=0..15 is byte-distinct via 1px honed stone micro-sheen
        ux = 6 + (j % 5)
        uy = 6 + ((j * 3) % 5)
        if tuple(arr[uy, ux]) in (c_slate_a, c_slate_b):
            arr[uy, ux] = c_hi

        return arr

    b00 = build_base_slab(0)
    subcells = [b00]
    for j in range(1, 16):
        cj = build_base_slab(j)
        cj[0:2, :] = b00[0:2, :]
        cj[14:16, :] = b00[14:16, :]
        cj[:, 0:2] = b00[:, 0:2]
        cj[:, 14:16] = b00[:, 14:16]
        subcells.append(cj)

    return assemble_master_64(subcells)


# ===========================================================================
# 3. SIX TRANSPARENT HERO INTERACTIVE PROPS
# ===========================================================================

def _new_canvas(w: int, h: int) -> np.ndarray:
    return np.zeros((h, w, 4), dtype=np.uint8)


def _px(arr: np.ndarray, x: int, y: int, col: Color) -> None:
    h, w, _ = arr.shape
    if 0 <= x < w and 0 <= y < h:
        arr[y, x] = col


def _rect(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
    """Inclusive rectangle fill [x0..x1] x [y0..y1]."""
    h, w, _ = arr.shape
    for y in range(max(0, y0), min(h - 1, y1) + 1):
        for x in range(max(0, x0), min(w - 1, x1) + 1):
            arr[y, x] = col


def build_prop_malice_eye(R: dict[str, list[Color]]) -> Image.Image:
    """32x32 Ominous pulsing golden-yellow Malice Eyeball cradled in gnarled dark purple-magenta tendrils."""
    arr = _new_canvas(32, 32)
    c_out = R["kuro"][0]       # #14121f dark abyssal outline/shadow
    c_plum0 = R["ink"][0]      # #1a1226 deep corrupted purple
    c_plum1 = R["cha"][0]      # #24142a dark plum flesh
    c_plum2 = R["aka"][0]      # #2b1430 mid plum flesh
    c_mag0 = R["pink"][0]      # #3c1c38 bruised magenta
    c_red1 = R["red"][1]       # #641a30 crimson malice sinew
    c_mag1 = R["pink"][1]      # #6a3050 glowing magenta ridge
    c_mag2 = R["pink"][2]      # #984c6a wet magenta tendril highlight
    c_mag3 = R["pink"][3]      # #c47088 slick organic malice specular

    # Eyeball golden-amber ramp
    c_sock = R["maple"][1]     # #4c1428 bloodshot inner lid crease
    c_amb0 = R["orange"][1]    # #783420 deep amber sclera shadow
    c_amb1 = R["orange"][2]    # #a85420 rich orange-amber sclera rim
    c_amb2 = R["orange"][3]    # #d07a2c warm glowing orange iris outer
    c_yel3 = R["yellow"][3]    # #d4ac38 golden sclera mid
    c_yel4 = R["yellow"][4]    # #ecd060 bright pulsing yellow sclera
    c_yel5 = R["yellow"][5]    # #f8eca0 blazing pale gold highlight
    c_spec = R["cream"][6]     # #faf3dc wet corneal glint

    cx, cy = 15.5, 15.5

    # 1. Sprawling organic gnarled Malice tendril arms & fleshy base mass (asymmetric 8-arm root star)
    tendril_arms = [
        [(15, 16), (10, 12), (6, 8), (3, 5), (2, 3)],
        [(16, 16), (21, 11), (25, 8), (28, 5), (29, 4)],
        [(15, 17), (9, 17), (5, 18), (2, 20)],
        [(17, 17), (22, 17), (26, 19), (29, 21)],
        [(14, 18), (10, 22), (7, 26), (4, 28)],
        [(17, 18), (20, 23), (24, 27), (27, 28)],
        [(15, 14), (13, 8), (11, 4), (10, 2)],
        [(17, 14), (19, 8), (21, 4), (23, 2)],
        [(15, 19), (15, 25), (14, 29)],
        [(16, 19), (18, 25), (19, 29)],
    ]

    for y in range(32):
        for x in range(32):
            # Elliptical fleshy malice mound + organic wobble
            dx = (x - cx) / 11.2
            dy = (y - (cy + 1.0)) / 9.4
            ang = math.atan2(y - cy, x - cx)
            wob = 0.14 * math.sin(ang * 5.0 + 0.6) + 0.10 * math.cos(ang * 3.0 - 0.8)
            r_body = math.hypot(dx, dy) + wob

            d_arm = min(_dist_polyline(float(x), float(y), arm) for arm in tendril_arms)
            # Tapered arm thickness based on distance from center
            dist_c = math.hypot(x - cx, y - cy)
            arm_rad = max(0.85, 2.7 - dist_c * 0.11)

            in_mass = (r_body <= 1.02) or (d_arm <= arm_rad)
            if not in_mass:
                # Grounded dark contact shadow under lower roots
                if y >= 20 and ((r_body <= 1.12 and dy > 0.2) or (d_arm <= arm_rad + 0.85 and y > 17)):
                    arr[y, x] = c_out
                continue

            # Edge detection for crisp dark outline
            is_edge = (r_body > 0.90 and d_arm > arm_rad - 0.75)
            if is_edge:
                arr[y, x] = c_out if y >= 14 else c_plum0
            else:
                # Gnarled organic vein ridges radiating along arms & eyelids
                ridge = math.sin((x * 0.55 - y * 0.45)) + 0.7 * math.cos((x * 0.35 + y * 0.65))
                if d_arm <= 0.75 and dist_c > 7.5:
                    arr[y, x] = c_mag1 if y < 18 else c_red1
                elif ridge > 0.85 and y < 24:
                    arr[y, x] = c_mag2 if (ridge > 1.25 and y < 18) else c_mag1
                elif ridge > 0.25:
                    arr[y, x] = c_red1 if ((x + y) % 2 == 0) else c_mag0
                elif ridge > -0.45:
                    arr[y, x] = c_plum2
                else:
                    arr[y, x] = c_plum1 if y < 21 else c_plum0

    # 2. Secondary pulsing malice nodules/pustules on tendrils
    for nx, ny, bright in ((7, 10, True), (24, 10, False), (8, 24, False), (23, 24, True), (12, 6, False), (20, 6, True)):
        _rect(arr, nx - 1, ny - 1, nx + 1, ny + 1, c_red1)
        _px(arr, nx, ny, c_mag2 if bright else c_mag1)
        if bright:
            _px(arr, nx - 1, ny - 1, c_mag3)

    # 3. Thick Gnarled Magenta Eyelid Ridge framing the almond-shaped Malice Eyeball
    for y in range(8, 24):
        for x in range(6, 26):
            # Almond eye aperture: |y - 15.5| <= 5.4 * (1 - ((x - 15.5)/8.2)^2)
            nx = (x - 15.5) / 8.0
            if abs(nx) > 1.12:
                continue
            lid_h = 5.3 * max(0.0, 1.0 - nx * nx * 0.88)
            dy = abs(y - 15.5)
            if lid_h < dy <= lid_h + 1.85:
                # Raised fleshy magenta-crimson eyelid lip
                if y < 15.5:
                    arr[y, x] = c_mag2 if dy <= lid_h + 0.9 else c_mag1
                else:
                    arr[y, x] = c_red1 if dy <= lid_h + 0.9 else c_plum0
            elif dy <= lid_h:
                # Inside the glowing golden-amber Malice Eyeball!
                edge_dist = lid_h - dy
                r_eye = math.hypot((x - 15.5) / 6.8, (y - 15.5) / 4.8)
                if edge_dist < 0.65 or r_eye > 0.98:
                    col = c_sock
                elif r_eye > 0.84:
                    col = c_amb0 if y > 16 else c_amb1
                elif r_eye > 0.66:
                    col = c_amb2 if y > 16 else c_yel3
                elif r_eye > 0.38:
                    col = c_yel4
                else:
                    col = c_yel5
                arr[y, x] = col

    # 4. Vertical Cat-Like Dark Slit Pupil (x=15..16, y=11..20) + fiery crimson-orange iris halo
    for y in range(11, 21):
        # Fiery inner iris rim around slit
        for x in (13, 14, 17, 18):
            if 12 <= y <= 19:
                arr[y, x] = c_amb2 if x in (14, 17) else c_yel3
        if y in (11, 20):
            _px(arr, 15, y, c_sock)
            _px(arr, 16, y, c_amb0)
        else:
            _px(arr, 15, y, c_out)
            _px(arr, 16, y, c_out if 13 <= y <= 18 else c_sock)
            _px(arr, 14, y, c_red1 if 14 <= y <= 17 else c_amb1)
            _px(arr, 17, y, c_red1 if 14 <= y <= 17 else c_amb1)

    # Crisp wet corneal specular glints (upper-left of pupil + secondary pinpoint)
    _px(arr, 13, 12, c_spec)
    _px(arr, 14, 12, c_spec)
    _px(arr, 13, 13, c_yel5)
    _px(arr, 18, 17, c_yel5)
    # Wet malice highlight on upper eyelid
    _px(arr, 12, 9, c_mag3)
    _px(arr, 13, 9, c_mag3)

    return Image.fromarray(arr, "RGBA")


def build_prop_iron_magnesis_crate(R: dict[str, list[Color]]) -> Image.Image:
    """32x32 Heavy 3/4 Magnesis Iron Puzzle Cube — beveled dark steel frame, recessed X-braced panels & rivets."""
    arr = _new_canvas(32, 32)
    c_shd = R["kuro"][0]       # #14121f grounded base contact shadow
    c_st0 = R["steel"][0]      # #1c1c2c deepest iron shadow / outline
    c_st1 = R["steel"][1]      # #30303f dark cast-iron recess
    c_kr2 = R["kuro"][2]       # #2f2e42 cool dark steel panel shadow
    c_kr3 = R["kuro"][3]       # #414257 dark blue-steel panel body
    c_st2 = R["steel"][2]      # #484a58 mid cast-iron frame
    c_st3 = R["steel"][3]      # #646874 lit brushed iron frame
    c_st4 = R["steel"][4]      # #848a92 metallic top bevel highlight
    c_st5 = R["steel"][5]      # #a8aeb0 crisp steel ridge specular
    c_st6 = R["steel"][6]      # #cdd2d0 pinpoint corner rivet glint
    # Subtle ancient bronze/amber magnetic rune inlay pip on center hub
    c_hub_dark = R["kawara"][1]  # #2a2c4a
    c_hub_hi = R["kawara"][4]    # #6a7592

    # Ground shadow apron (x=3..28, y=28..30)
    _rect(arr, 5, 30, 26, 30, c_shd)
    _rect(arr, 3, 29, 28, 29, c_shd)
    _rect(arr, 3, 28, 28, 28, c_st0)

    # Outer 3/4 Cube Silhouette:
    # Top face: y=2..12, x=4..27 (chamfered 1px at y=2 and y=3 corners for heavy forged block silhouette)
    # Front face: y=13..28, x=4..27 (with 1px heavy side cheek bolsters at x=3 and x=28 on y=5..27)
    _rect(arr, 3, 5, 28, 27, c_st0)
    _rect(arr, 4, 3, 27, 28, c_st0)
    _rect(arr, 5, 2, 26, 2, c_st1)

    # --- TOP 3/4 FACE (y=3..12, x=4..27) ---
    _rect(arr, 4, 3, 27, 12, c_st3)
    # Outer top-left bevel highlight on top frame
    _rect(arr, 5, 3, 26, 3, c_st4)
    _rect(arr, 4, 4, 4, 11, c_st4)
    _rect(arr, 27, 4, 27, 11, c_st2)
    # Recessed top inner panel (x=7..24, y=5..10)
    _rect(arr, 7, 5, 24, 10, c_kr3)
    _rect(arr, 7, 5, 24, 5, c_st1)   # north inner recess drop shadow
    _rect(arr, 7, 5, 7, 10, c_st1)   # west inner recess drop shadow
    _rect(arr, 8, 10, 24, 10, c_st3) # south inner catchlight

    # Top face diagonal X-brace ribs inside x=8..23, y=5..10
    for i in range(16):
        x_l = 8 + i
        x_r = 23 - i
        y_t = 5 + (i * 5) // 15
        _px(arr, x_l, y_t, c_st4 if i < 8 else c_st3)
        _px(arr, x_r, y_t, c_st3)
        if y_t + 1 <= 10:
            _px(arr, x_l, y_t + 1, c_st2)
            _px(arr, x_r, y_t + 1, c_st2)
    # Top center forged iron boss (x=14..17, y=7..8)
    _rect(arr, 14, 7, 17, 8, c_st3)
    _px(arr, 14, 7, c_st5)
    _px(arr, 15, 7, c_st4)

    # Top corner rivets
    for rx, ry in ((5, 4), (26, 4), (5, 11), (26, 11)):
        _px(arr, rx, ry, c_st5)
        _px(arr, rx + (1 if rx < 16 else -1), ry, c_st2)

    # --- FRONT HORIZONTAL KNUCKLE / BEVEL RIDGE (y=12..14) ---
    _rect(arr, 4, 12, 27, 12, c_st5)
    _rect(arr, 6, 12, 18, 12, c_st6)  # bright metallic specular along front-top edge!
    _rect(arr, 4, 13, 27, 13, c_st4)
    _rect(arr, 4, 14, 27, 14, c_st1)  # crisp under-bevel shadow

    # --- FRONT ELEVATION FACE (y=15..27, x=4..27) ---
    # Heavy outer vertical & bottom iron frame posts (3px wide pillars: x=4..6 and x=25..27, bottom y=25..27)
    _rect(arr, 4, 15, 6, 27, c_st3)
    _rect(arr, 4, 15, 4, 27, c_st4)   # left outer vertical catchlight
    _rect(arr, 25, 15, 27, 27, c_st2)
    _rect(arr, 27, 15, 27, 27, c_st1) # right outer vertical shadow
    _rect(arr, 4, 25, 27, 27, c_st2)
    _rect(arr, 5, 25, 26, 25, c_st3)  # bottom rail top catchlight
    _rect(arr, 4, 27, 27, 27, c_st1)  # bottom rail base shadow

    # Side bolster lugs (ridged Magnesis grip teeth on left/right cheeks x=3 and x=28)
    for gy in (8, 9, 16, 17, 22, 23):
        _px(arr, 3, gy, c_st3)
        _px(arr, 28, gy, c_st1)

    # Deep recessed front iron panel (x=7..24, y=15..24)
    _rect(arr, 7, 15, 24, 24, c_kr2)
    _rect(arr, 8, 16, 24, 24, c_st1)
    # Subtle vertical corrugated ribs inside recessed background
    for gx in (10, 13, 18, 21):
        _rect(arr, gx, 16, gx, 23, c_kr2)

    # Inner shadow under top rail & left post
    _rect(arr, 7, 15, 24, 15, c_st0)
    _rect(arr, 7, 15, 7, 24, c_st0)

    # Bold 3D X-Brace across front recessed panel (x=8..23, y=16..23)
    for i in range(16):
        xl = 8 + i
        xr = 23 - i
        yt = 16 + (i * 7) // 15
        # Shadow pixel underneath diagonal bar
        if yt + 1 <= 24:
            _px(arr, xl, yt + 1, c_st0)
            _px(arr, xr, yt + 1, c_st0)
    for i in range(16):
        xl = 8 + i
        xr = 23 - i
        yt = 16 + (i * 7) // 15
        _px(arr, xl, yt, c_st4 if i < 9 else c_st3)
        _px(arr, xr, yt, c_st3 if i < 10 else c_st2)
        if yt - 1 >= 16 and i in (2, 3, 4, 11, 12):
            _px(arr, xl, yt - 1, c_st2)

    # Central Forged Magnesis Lock Plate on front X-intersection (x=13..18, y=18..21)
    _rect(arr, 13, 18, 18, 22, c_st0)
    _rect(arr, 13, 18, 18, 21, c_st3)
    _rect(arr, 13, 18, 18, 18, c_st5)
    _rect(arr, 14, 19, 17, 20, c_hub_dark)
    _px(arr, 15, 19, c_hub_hi)
    _px(arr, 16, 19, c_st4)

    # Crisp Front Corner Rivets with pinpoint specular + drop shadow
    for rx, ry in ((5, 15), (26, 15), (5, 26), (26, 26)):
        _px(arr, rx, ry, c_st6 if rx < 16 else c_st4)
        _px(arr, rx, ry + 1, c_st1)

    return Image.fromarray(arr, "RGBA")


def build_prop_sheikah_chest_closed(R: dict[str, list[Color]]) -> Image.Image:
    """16x16 Ornate dark-stone & bronze-gold Sheikah Treasure Chest (closed) with glowing cyan emblem."""
    arr = _new_canvas(16, 16)
    c_shd = R["kuro"][0]       # #14121f contact shadow / outline
    c_st0 = R["kuro"][1]       # #201e30 dark stone shadow
    c_st1 = R["kuro"][2]       # #2f2e42 carved dark slate body
    c_st2 = R["tarmac"][2]     # #434151 honed dark slate mid
    c_st3 = R["steel"][2]      # #484a58 lit slate lid bevel
    c_st4 = R["steel"][3]      # #646874 slate lid crown sheen

    # Antique bronze-gold trim
    c_br0 = R["yellow"][0]     # #4a3020 dark bronze shadow
    c_br1 = R["yellow"][1]     # #7a5420 antique bronze
    c_br2 = R["yellow"][2]     # #aa8024 warm gold strap
    c_br3 = R["yellow"][3]     # #d4ac38 bright gold bevel
    c_br4 = R["yellow"][4]     # #ecd060 gold specular glint

    # Glowing Sheikah cyan emblem
    c_cy0 = R["teal"][1]       # #144a50 cyan aura recess
    c_cy1 = R["teal"][3]       # #3c9888 glowing cyan ring
    c_cy2 = R["glass"][6]      # #c4e0e4 brilliant cyan Sheikah eye core

    # Ground contact shadow (y=15, x=2..13)
    _rect(arr, 2, 15, 13, 15, c_shd)

    # Outer silhouette (vaulted lid y=3..8 + chest base y=9..14, x=1..14)
    _rect(arr, 2, 3, 13, 3, c_shd)
    _rect(arr, 1, 4, 14, 14, c_shd)

    # Vaulted 3/4 Dark-Stone Lid (y=4..8, x=2..13)
    _rect(arr, 3, 4, 12, 4, c_st3)
    _rect(arr, 4, 4, 9, 4, c_st4)     # top-left crown catchlight
    _rect(arr, 2, 5, 13, 6, c_st2)
    _rect(arr, 2, 7, 13, 7, c_st1)

    # Ornate Bronze-Gold Lid Straps (x=3, x=12, plus decorative center arch x=7..8)
    for sx, hi in ((3, True), (12, False)):
        _px(arr, sx, 4, c_br3 if hi else c_br2)
        _px(arr, sx, 5, c_br4 if hi else c_br3)
        _px(arr, sx, 6, c_br2)
        _px(arr, sx, 7, c_br1)
    # Bronze lid rim band at y=8
    _rect(arr, 2, 8, 13, 8, c_br2)
    _rect(arr, 3, 8, 10, 8, c_br3)
    _px(arr, 2, 8, c_br1)
    _px(arr, 13, 8, c_br0)

    # Lower Chest Body (y=9..13, x=2..13)
    _rect(arr, 2, 9, 13, 13, c_st1)
    _rect(arr, 2, 9, 13, 9, c_st0)    # lid overhang shadow
    _rect(arr, 4, 10, 11, 12, c_st2)  # recessed front stone panel
    _rect(arr, 4, 13, 11, 13, c_st0)

    # Bronze corner brackets & vertical straps on lower body (x=2..3 and x=12..13)
    for y in range(9, 14):
        _px(arr, 2, y, c_br2 if y >= 10 else c_br1)
        _px(arr, 3, y, c_br3 if y in (10, 11) else c_br1)
        _px(arr, 12, y, c_br2 if y in (10, 11) else c_br1)
        _px(arr, 13, y, c_br0)
    # Bottom bronze plinth feet
    _px(arr, 2, 14, c_br1)
    _px(arr, 3, 14, c_br2)
    _px(arr, 12, 14, c_br1)
    _px(arr, 13, 14, c_br0)

    # Glowing Cyan Sheikah Front Clasp Emblem (x=6..9, y=8..12)
    _rect(arr, 6, 8, 9, 12, c_br1)
    _rect(arr, 6, 9, 9, 11, c_cy0)
    _px(arr, 6, 10, c_cy1)
    _px(arr, 9, 10, c_cy1)
    _px(arr, 7, 9, c_cy1)
    _px(arr, 8, 9, c_cy1)
    _px(arr, 7, 11, c_cy1)
    _px(arr, 8, 11, c_cy1)
    # Brilliant cyan rune core!
    _px(arr, 7, 10, c_cy2)
    _px(arr, 8, 10, c_cy2)
    # Top clasp gold crest above emblem
    _px(arr, 7, 7, c_br3)
    _px(arr, 8, 7, c_br2)

    return Image.fromarray(arr, "RGBA")


def build_prop_sheikah_chest_open(R: dict[str, list[Color]]) -> Image.Image:
    """16x16 Hinged-open Sheikah Treasure Chest revealing warm golden interior glint (pixel-aligned base)."""
    arr = _new_canvas(16, 16)
    c_shd = R["kuro"][0]       # #14121f contact shadow / outline
    c_st0 = R["kuro"][1]       # #201e30 dark interior / shadow
    c_st1 = R["kuro"][2]       # #2f2e42 carved dark slate body
    c_st2 = R["tarmac"][2]     # #434151 honed dark slate mid
    c_st3 = R["steel"][2]      # #484a58 slate lid back edge

    c_br0 = R["yellow"][0]     # #4a3020 dark bronze shadow
    c_br1 = R["yellow"][1]     # #7a5420 antique bronze
    c_br2 = R["yellow"][2]     # #aa8024 warm gold strap
    c_br3 = R["yellow"][3]     # #d4ac38 bright gold bevel

    # Warm golden treasure interior glint
    c_gl0 = R["orange"][2]     # #a85420 deep amber interior glow
    c_gl1 = R["orange"][3]     # #d07a2c warm orange-gold glow
    c_gl2 = R["yellow"][4]     # #ecd060 bright gold treasure shine
    c_gl3 = R["cream"][6]      # #faf3dc brilliant treasure sparkle!

    # Dimmed cyan Sheikah rune on opened lower front panel
    c_cy0 = R["teal"][1]       # #144a50
    c_cy1 = R["teal"][3]       # #3c9888
    c_cy2 = R["teal"][5]       # #a4dcc0

    # Ground contact shadow (exact same footprint y=15, x=2..13!)
    _rect(arr, 2, 15, 13, 15, c_shd)

    # Thrown-back Open Hinged Lid at top (y=1..6, x=1..14)
    _rect(arr, 2, 1, 13, 1, c_shd)
    _rect(arr, 1, 2, 14, 14, c_shd)

    # Raised lid exterior crest (y=2..3) & underside rim (y=4..5)
    _rect(arr, 2, 2, 13, 2, c_st3)
    _px(arr, 3, 2, c_br3)
    _px(arr, 12, 2, c_br2)
    _rect(arr, 2, 3, 13, 3, c_br2)    # upturned front bronze rim of open lid!
    _px(arr, 7, 3, c_br3)
    _px(arr, 8, 3, c_br3)
    # Concave dark underside of open lid (y=4..5) catching warm golden bounce light
    _rect(arr, 2, 4, 13, 5, c_st0)
    _rect(arr, 4, 4, 11, 4, c_br0)
    _px(arr, 3, 4, c_br1)
    _px(arr, 12, 4, c_br1)

    # Open Chest Cavity & Warm Glowing Treasure Glint (y=6..8, x=2..13)
    _rect(arr, 2, 6, 13, 8, c_st0)
    _rect(arr, 3, 6, 12, 8, c_gl0)
    _rect(arr, 4, 6, 11, 8, c_gl1)
    _rect(arr, 5, 7, 10, 8, c_gl2)
    # Brilliant treasure sparkles inside open cavity
    _px(arr, 6, 7, c_gl3)
    _px(arr, 7, 7, c_gl3)
    _px(arr, 9, 6, c_gl2)
    _px(arr, 10, 7, c_gl3)
    # Side bronze rim walls of open cavity
    for y in (6, 7, 8):
        _px(arr, 2, y, c_br2)
        _px(arr, 13, y, c_br1)

    # Front lip of lower chest box at y=9 (bronze rim framing the glowing interior)
    _rect(arr, 2, 9, 13, 9, c_br2)
    _rect(arr, 4, 9, 11, 9, c_br3)

    # Lower Chest Body (exact pixel alignment with closed chest: y=10..14, x=2..13)
    _rect(arr, 2, 10, 13, 13, c_st1)
    _rect(arr, 4, 10, 11, 12, c_st2)
    _rect(arr, 4, 13, 11, 13, c_st0)

    for y in range(10, 14):
        _px(arr, 2, y, c_br2)
        _px(arr, 3, y, c_br3 if y in (10, 11) else c_br1)
        _px(arr, 12, y, c_br2 if y in (10, 11) else c_br1)
        _px(arr, 13, y, c_br0)
    _px(arr, 2, 14, c_br1)
    _px(arr, 3, 14, c_br2)
    _px(arr, 12, 14, c_br1)
    _px(arr, 13, 14, c_br0)

    # Unlatched Lower Half of Cyan Sheikah Clasp (x=6..9, y=10..12)
    _rect(arr, 6, 10, 9, 12, c_cy0)
    _px(arr, 7, 11, c_cy2)
    _px(arr, 8, 11, c_cy1)
    _px(arr, 6, 11, c_cy1)
    _px(arr, 9, 11, c_cy1)

    return Image.fromarray(arr, "RGBA")


def build_prop_luminous_ore(R: dict[str, list[Color]]) -> Image.Image:
    """16x16 Jagged dark volcanic mineral outcrop veined with glowing cyan-teal Luminous Stone crystals."""
    arr = _new_canvas(16, 16)
    c_out = R["kuro"][0]       # #14121f outline & grounded base shadow
    c_rk0 = R["kuro"][1]       # #201e30 deep volcanic basalt shadow
    c_rk1 = R["kuro"][2]       # #2f2e42 dark volcanic rock facet
    c_rk2 = R["kuro"][3]       # #414257 mid volcanic slate facet
    c_rk3 = R["steel"][2]      # #484a58 lit craggy rock ridge
    c_rk4 = R["steel"][3]      # #646874 sharp mineral edge highlight

    # Glowing cyan-teal Luminous Stone crystal ramp
    c_lu0 = R["teal"][0]       # #0c2a34 deep teal vein socket
    c_lu1 = R["teal"][1]       # #144a50 dark teal glow halo
    c_lu2 = R["teal"][2]       # #20706c mid luminous teal
    c_lu3 = R["teal"][3]       # #3c9888 vibrant cyan-teal crystal
    c_lu4 = R["teal"][4]       # #6cbca0 bright phosphorescent aqua
    c_lu5 = R["teal"][5]       # #a4dcc0 luminous cyan apex
    c_lu6 = R["glass"][6]      # #c4e0e4 ice-cyan crystal glint

    # Hand-crafted craggy multi-peak volcanic rock + crystal shard silhouette (16x16 ASCII map)
    # '.'=clear, '#'=outline/shadow, '0..4'=basalt facets, 'a..g'=luminous cyan-teal crystal veins/shards
    rows = [
        "......#.........",
        ".....#g#........",
        "....#fe3#..#....",
        "...#3ed2#.#f#...",
        "...#4dc1##ef1#..",
        "..#32cb12de20#..",
        "..#421c21cd10#..",
        ".#3421bc1b2100#.",
        ".#321abdc210ef#.",
        ".#21cde2101de0#.",
        ".#20dc1012bc10#.",
        "#210b10121a000#.",
        "#1001012100000#.",
        ".#10001000000##.",
        ".#############..",
        "..###########...",
    ]
    cmap: dict[str, Color] = {
        ".": CLEAR,
        "#": c_out,
        "0": c_rk0,
        "1": c_rk1,
        "2": c_rk2,
        "3": c_rk3,
        "4": c_rk4,
        "a": c_lu0,
        "b": c_lu1,
        "c": c_lu2,
        "d": c_lu3,
        "e": c_lu4,
        "f": c_lu5,
        "g": c_lu6,
    }
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            arr[y, x] = cmap[ch]
    return Image.fromarray(arr, "RGBA")


def build_prop_rare_ore(R: dict[str, list[Color]]) -> Image.Image:
    """16x16 Jagged dark volcanic mineral outcrop studded with gleaming amber-gold Rare Ore crystal veins."""
    arr = _new_canvas(16, 16)
    c_out = R["kuro"][0]       # #14121f outline & base shadow
    c_rk0 = R["ink"][0]        # #1a1226 deep iron-basalt shadow
    c_rk1 = R["cha"][1]        # #3d1f30 warm dark volcanic ironstone
    c_rk2 = R["stone"][1]      # #4a3a52 mid dark craggy rock
    c_rk3 = R["pavement"][2]   # #5a546c lit volcanic ridge
    c_rk4 = R["pavement"][3]   # #767084 sharp rock brow highlight

    # Gleaming amber-gold Rare Ore crystal ramp
    c_au0 = R["yellow"][0]     # #4a3020 deep bronze vein crevice
    c_au1 = R["orange"][2]     # #a85420 rich burnt-amber crystal base
    c_au2 = R["yellow"][2]     # #aa8024 antique metallic gold
    c_au3 = R["orange"][3]     # #d07a2c warm glowing amber facet
    c_au4 = R["yellow"][3]     # #d4ac38 gleaming gold crystal body
    c_au5 = R["yellow"][4]     # #ecd060 bright gold facet highlight
    c_au6 = R["cream"][6]      # #faf3dc brilliant diamond-gold glint!

    # Distinct twin-horn / broad angular volcanic cluster bursting with golden crystal prisms
    rows = [
        ".........#......",
        "...#....#g#.....",
        "..#f#..#fe2#....",
        "..#ed##3ed1#....",
        ".#3dc23dc20#....",
        ".#42cb2cb10##...",
        ".#321dcd101f#...",
        "#3421ce210ed0#..",
        "#231bdec1dc10#..",
        "#210dc2abcb000#.",
        ".#10c101210100#.",
        ".#10121010de10#.",
        ".#10010001c100#.",
        "..#0000000000#..",
        "..############..",
        "...##########...",
    ]
    cmap: dict[str, Color] = {
        ".": CLEAR,
        "#": c_out,
        "0": c_rk0,
        "1": c_rk1,
        "2": c_rk2,
        "3": c_rk3,
        "4": c_rk4,
        "a": c_au0,
        "b": c_au1,
        "c": c_au2,
        "d": c_au3,
        "e": c_au4,
        "f": c_au5,
        "g": c_au6,
    }
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            arr[y, x] = cmap[ch]
    return Image.fromarray(arr, "RGBA")


# ===========================================================================
# 4. QA SHEET RENDERERS (3x Autotile Sheets + 4x Hero Props Showcase Sheet)
# ===========================================================================

def _load_rpg_actor(charset_png: Path) -> Image.Image:
    sheet = Image.open(charset_png).convert("RGBA")
    # Front-facing standing RPG hero frame (24x32)
    return sheet.crop((24, 64, 48, 96))


def render_surface_qa_3x(
    slug: str,
    title: str,
    folder: Path,
    master_64: Image.Image,
    out_png: Path,
    metrics_line: str,
) -> Path:
    """Render a 3x live autotile QA map + 3x 64x64 shared-seam master inspection panel."""
    tmp_map = out_png.parent / f".tmp_{slug}_map3x.png"
    render_terrain_qa_sheet(
        folder,
        tmp_map,
        topology="47-blob",
        charset_png=CHARSET_PATH if CHARSET_PATH.is_file() else None,
        scale=3,
    )
    map_im = Image.open(tmp_map).convert("RGBA")
    tmp_map.unlink(missing_ok=True)

    m_up = master_64.resize((64 * 3, 64 * 3), Image.Resampling.NEAREST)
    m0_up = Image.open(folder / "m_000.png").convert("RGBA").resize((16 * 3, 16 * 3), Image.Resampling.NEAREST)
    m255_up = Image.open(folder / "m_255.png").convert("RGBA").resize((16 * 3, 16 * 3), Image.Resampling.NEAREST)
    outer_up = Image.open(folder / "outer.png").convert("RGBA").resize((16 * 3, 16 * 3), Image.Resampling.NEAREST)

    side_w = 224
    head_h = 44
    W = map_im.width + side_w + 24
    H = max(map_im.height, 300) + head_h + 12

    card = Image.new("RGBA", (W, H), (22, 24, 34, 255))
    draw = ImageDraw.Draw(card)
    draw.text((10, 6), f"BoTW Pilot B6 - {slug} ({title}) [3x Live 47-Blob QA]", fill=(238, 242, 252, 255))
    draw.text((10, 23), metrics_line, fill=(168, 214, 235, 255))

    card.paste(map_im, (10, head_h))

    sx = map_im.width + 20
    draw.text((sx, head_h), "64x64 Shared-Seam Master (3x):", fill=(215, 222, 238, 255))
    card.paste(m_up, (sx, head_h + 16))
    draw.rectangle([sx - 1, head_h + 15, sx + 192, head_h + 16 + 192], outline=(78, 86, 110, 255))

    ty = head_h + 218
    for idx, (lbl, tile_im) in enumerate((("m_000", m0_up), ("m_255", m255_up), ("outer", outer_up))):
        tx = sx + idx * 66
        draw.text((tx, ty), lbl, fill=(195, 205, 224, 255))
        card.paste(tile_im, (tx, ty + 14))
        draw.rectangle([tx - 1, ty + 13, tx + 48, ty + 14 + 48], outline=(78, 86, 110, 255))

    card.save(out_png)
    return out_png


def render_props_qa_4x(
    props: list[tuple[str, Path]],
    shrine_dir: Path,
    malice_dir: Path,
    out_png: Path,
) -> Path:
    """Render 4x QA sheet showing all 6 props on neutral backdrop + live in-scene scale comparison with 24x32 RPG hero."""
    scale = 4
    actor = _load_rpg_actor(CHARSET_PATH)

    # Top section: 6 crisp neutral inspection cards (3 columns x 2 rows) + 1 RPG Actor scale card
    cols = 4
    cell_w, cell_h = 196, 176
    top_h = 42 + 2 * cell_h

    # Bottom section: Live 18x5 tile (288x80 -> 1152x320 at 4x? Keep compact 15x5 = 240x80 -> 960x320 at 4x!)
    # Let's build a 14x4 shrine-and-malice diorama strip at 4x (14*16*4 = 896px wide, 4*16*4 = 256px tall)
    dio_tw, dio_th = 14, 4
    dio_1x = Image.new("RGBA", (dio_tw * T, dio_th * T))

    sh_v0 = Image.open(shrine_dir / "v_0.png").convert("RGBA")
    sh_v1 = Image.open(shrine_dir / "v_1.png").convert("RGBA")
    sh_v2 = Image.open(shrine_dir / "v_2.png").convert("RGBA")
    sh_v3 = Image.open(shrine_dir / "v_3.png").convert("RGBA")
    sh_vars = (sh_v0, sh_v1, sh_v2, sh_v3)
    for ty in range(dio_th):
        for tx in range(dio_tw):
            dio_1x.paste(sh_vars[(tx + ty * 2) % 4], (tx * T, ty * T))

    # Overlay a small 3x2 malice pool patch on the left (x=0..2, y=1..2) using malice blobs
    mal_blobs = {m: Image.open(malice_dir / f"m_{m:03d}.png").convert("RGBA") for m in CANON_47}
    mal_grid = {(0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2)}
    for (mx, my) in mal_grid:
        m = 0
        if (mx, my - 1) in mal_grid: m |= 1
        if (mx + 1, my) in mal_grid: m |= 2
        if (mx, my + 1) in mal_grid: m |= 4
        if (mx - 1, my) in mal_grid: m |= 8
        if (mx + 1, my - 1) in mal_grid: m |= 16
        if (mx + 1, my + 1) in mal_grid: m |= 32
        if (mx - 1, my + 1) in mal_grid: m |= 64
        if (mx - 1, my - 1) in mal_grid: m |= 128
        dio_1x.paste(mal_blobs[canon_mask(m)], (mx * T, my * T))

    prop_imgs = {name: Image.open(p).convert("RGBA") for name, p in props}
    # Place props + 24x32 RPG character across the shrine floor & malice diorama
    dio_1x.alpha_composite(prop_imgs["malice-eye"], (1 * T, 1 * T))
    dio_1x.alpha_composite(actor, (4 * T - 4, 1 * T))
    dio_1x.alpha_composite(prop_imgs["iron-magnesis-crate"], (6 * T, 1 * T))
    dio_1x.alpha_composite(prop_imgs["sheikah-chest-closed"], (9 * T, 2 * T))
    dio_1x.alpha_composite(prop_imgs["sheikah-chest-open"], (10 * T + 4, 2 * T))
    dio_1x.alpha_composite(prop_imgs["luminous-ore"], (12 * T, 1 * T))
    dio_1x.alpha_composite(prop_imgs["rare-ore"], (12 * T + 6, 2 * T + 4))

    dio_4x = dio_1x.resize((dio_1x.width * scale, dio_1x.height * scale), Image.Resampling.NEAREST)

    W = max(cols * cell_w + 16, dio_4x.width + 24)
    H = top_h + dio_4x.height + 44
    sheet = Image.new("RGBA", (W, H), (26, 29, 38, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (12, 10),
        "BoTW Pilot B6 - 6 Hero Interactive Props + 24x32 RPG Character Scale QA (4x Nearest)",
        fill=(238, 242, 252, 255),
    )

    items_for_grid: list[tuple[str, Image.Image]] = [
        *((name, prop_imgs[name]) for name, _ in props),
        ("rpg-actor (24x32 ref)", actor),
    ]
    for idx, (name, im) in enumerate(items_for_grid):
        c, r = idx % cols, idx // cols
        x0 = 8 + c * cell_w
        y0 = 36 + r * cell_h
        # Neutral mid-slate backdrop box + subtle two-tone checker so binary alpha edges read cleanly
        bx0, by0, bx1, by1 = x0 + 6, y0 + 22, x0 + cell_w - 6, y0 + cell_h - 8
        draw.rectangle([bx0, by0, bx1, by1], fill=(58, 63, 76, 255), outline=(88, 96, 116, 255))
        for cy_i in range(by0 + 2, by1 - 1, 16):
            for cx_i in range(bx0 + 2, bx1 - 1, 16):
                if ((cx_i // 16) + (cy_i // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx_i, cy_i, min(bx1 - 2, cx_i + 15), min(by1 - 2, cy_i + 15)],
                        fill=(66, 72, 86, 255),
                    )
        draw.text((x0 + 8, y0 + 5), f"{name} ({im.width}x{im.height})", fill=(226, 232, 245, 255))
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        px = bx0 + ((bx1 - bx0) - up.width) // 2
        py = by0 + ((by1 - by0) - up.height) // 2
        sheet.alpha_composite(up, (px, py))

    dy0 = top_h + 8
    draw.text(
        (12, dy0),
        "4x In-Scene Shrine & Malice Diorama (Figure-Ground & 3/4 Scale Check vs 24x32 Character):",
        fill=(185, 218, 240, 255),
    )
    sheet.paste(dio_4x, (12, dy0 + 20))
    draw.rectangle(
        [11, dy0 + 19, 12 + dio_4x.width, dy0 + 20 + dio_4x.height],
        outline=(88, 96, 116, 255),
    )

    sheet.save(out_png)
    return out_png


# ===========================================================================
# MAIN PIPELINE & STRICT VERIFICATION GATE
# ===========================================================================

def bake_and_verify_surface(
    *,
    slug: str,
    title: str,
    master_64: Image.Image,
    is_liquid: bool,
    max_std: float,
    max_grad: float,
    outer_kind: str,
    v_indices: tuple[int, int, int, int, int],
    rim_basin: BasinRimSpec | None = None,
    rim_curb: CurbRimSpec | None = None,
    qa_out_name: str,
    allowed_rgb: set[tuple[int, int, int]],
    R: dict[str, list[Color]],
) -> dict[str, object]:
    rdir = OUT_DIR / slug
    rdir.mkdir(parents=True, exist_ok=True)
    for old in rdir.glob("*.png"):
        old.unlink()

    master_path = OUT_DIR / f"{slug}_master64.png"
    master_64.save(master_path)

    # 1. Verify 64x64 shared-seam master
    seam_rep = verify_shared_seam_64(master_path, allowed_rgb, is_liquid=is_liquid)
    if not seam_rep.ok:
        raise AssertionError(f"{slug}_master64 failed verify_shared_seam_64: {seam_rep.errors}")
    if seam_rep.distinct_subcells != 16:
        raise AssertionError(f"{slug}_master64 expected 16 distinct subcells, got {seam_rep.distinct_subcells}")

    # 2. Verify std & grad across ALL 16 subcells b00..b15
    m_arr = np.asarray(master_64)
    b_stds: list[float] = []
    b_grads: list[float] = []
    b_lumas: list[float] = []
    for j in range(16):
        tx, ty = j % 4, j // 4
        sub = m_arr[ty * 16 : (ty + 1) * 16, tx * 16 : (tx + 1) * 16]
        s_std, _s_rng, s_grad = array_contrast_metrics(sub)
        if s_std > max_std or s_grad > max_grad:
            raise AssertionError(
                f"{slug} subcell b{j:02d} exceeded contrast budget: "
                f"std={s_std:.2f} (max {max_std}), grad={s_grad:.2f} (max {max_grad})"
            )
        b_stds.append(s_std)
        b_grads.append(s_grad)
        b_lumas.append(tile_mean_oklab_l_arr(sub))

    max_b_dl = max(abs(bl - b_lumas[0]) for bl in b_lumas[1:])
    if max_b_dl > 1.5:
        raise AssertionError(f"{slug} b01..b15 Oklab L drifted from b00 by {max_b_dl:.2f} > 1.5")

    # 3. Synthesize 47 canonical blob masks
    if is_liquid:
        assert rim_basin is not None
        cells, bodies = synthesize_basin_47(
            master_64,
            rim=rim_basin,
            frame_idx=0,
            n_frames=8,
            seed=606,
            foam_Animated=False,
            style="natural",
            flow_mode="calm",
            recessed_collar=False,
            organic_pit_rim=True,
        )
    else:
        assert rim_curb is not None
        cells, bodies = synthesize_curb_47(master_64, rim=rim_curb, seed=612)

    for m in CANON_47:
        cells[m].save(rdir / f"m_{m:03d}.png")

    for vi, sub_idx in enumerate(v_indices):
        bodies[sub_idx].save(rdir / f"v_{vi}.png")

    out_arr = make_outer_tex(outer_kind)
    Image.fromarray(out_arr, "RGBA").save(rdir / "outer.png")

    # 4. Verify all 53 tiles with verify_terrain_pack_dir + verify_sprite(forbid_pure_black=True)
    pack_kind = "water" if is_liquid else "biome"
    ok, pack_metrics, errs = verify_terrain_pack_dir(rdir, kind=pack_kind, palette_path=PALETTE_PATH)
    if not ok:
        raise AssertionError(f"{slug} failed verify_terrain_pack_dir: {errs}")
    assert pack_metrics["tiles"] == 53

    # Zero green check on malice-pool (and shrine-floor too — zero meadow grass halo!)
    assert_zero_green_pixels(rdir, master_path, R)

    b_max_std = max(b_stds)
    b_max_grad = max(b_grads)
    metrics_str = (
        f"pv=0 av=0 #000=0 | distinct={seam_rep.distinct_subcells}/16 seam={seam_rep.subcell_seam_ratio:.2f} "
        f"b00_dL={seam_rep.b00_body_l_diff:.2f} dL_span={seam_rep.oklab_dl_span:.1f} adj_dL={seam_rep.adj_oklab_dl:.2f} | "
        f"b00..15 max(std={b_max_std:.2f}<={max_std}, grad={b_max_grad:.2f}<={max_grad})"
    )
    qa_path = render_surface_qa_3x(slug, title, rdir, master_64, OUT_DIR / qa_out_name, metrics_str)

    print(f"[SURFACE PASS] {slug:13s} | {metrics_str} | qa={qa_path.name}")
    return {
        "slug": slug,
        "master": str(master_path),
        "qa": str(qa_path),
        "distinct": seam_rep.distinct_subcells,
        "seam_ratio": round(seam_rep.subcell_seam_ratio, 3),
        "b00_l_diff": round(seam_rep.b00_body_l_diff, 3),
        "oklab_dl_span": round(seam_rep.oklab_dl_span, 2),
        "adj_oklab_dl": round(seam_rep.adj_oklab_dl, 2),
        "b_max_std": round(b_max_std, 2),
        "b_max_grad": round(b_max_grad, 2),
        "b00_std": round(b_stds[0], 2),
        "b00_grad": round(b_grads[0], 2),
    }


def main() -> int:
    R = load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    props_dir = OUT_DIR / "props"
    props_dir.mkdir(parents=True, exist_ok=True)

    # 1. Malice Pool
    malice_master = build_malice_pool_master(R)
    malice_rim = BasinRimSpec(
        lip_light=R["stone"][1],     # #4a3a52 corrupted plum-basalt north crown
        lip_mid=R["ink"][1],         # #2b203f dark plum-basalt outer bevel
        lip_dark=R["ink"][0],        # #1a1226 deep plum-basalt shadow
        face_top=R["rooftile"][1],   # #562945 bruised magenta-plum upper pit cliff
        face_mid=R["brick"][0],      # #2e1830 dark corrupted plum lower pit cliff
        face_dark=R["kuro"][0],      # #14121f abyssal basalt pit base
        waterline=R["maple"][0],     # #2c1024 submerged claret-malice collar
        foam=R["pink"][1],           # #6a3050 malice shimmer
        joint_period=8,
    )
    bake_and_verify_surface(
        slug="malice-pool",
        title="Calamity Ganon Malice Goop",
        master_64=malice_master,
        is_liquid=True,
        max_std=14.0,
        max_grad=8.5,
        outer_kind="volcanic_ash",
        v_indices=(0, 1, 5, 10, 14),
        rim_basin=malice_rim,
        qa_out_name="_qa_malice_3x.png",
        allowed_rgb=allowed_rgb,
        R=R,
    )

    # 2. Shrine Floor
    shrine_master = build_shrine_floor_master(R)
    shrine_rim = CurbRimSpec(
        lip_light=R["steel"][3],     # #646874 honed slate top chamfer
        lip_mid=R["kawara"][2],      # #3b4263 cool Sheikah blue-slate bevel
        lip_dark=R["kuro"][1],       # #201e30 deep shrine abyssal edge
        inner_shade=R["glass"][2],   # #224868 subtle cyan-slate joint tick
    )
    bake_and_verify_surface(
        slug="shrine-floor",
        title="Sheikah Shrine Interior Stone Floor",
        master_64=shrine_master,
        is_liquid=False,
        max_std=11.0,
        max_grad=6.5,
        outer_kind="volcanic_ash",
        v_indices=(0, 1, 2, 3, 7),
        rim_curb=shrine_rim,
        qa_out_name="_qa_shrine_floor_3x.png",
        allowed_rgb=allowed_rgb,
        R=R,
    )

    # 3. Six Transparent Hero Interactive Props
    prop_builders = [
        ("malice-eye", (32, 32), build_prop_malice_eye),
        ("iron-magnesis-crate", (32, 32), build_prop_iron_magnesis_crate),
        ("sheikah-chest-closed", (16, 16), build_prop_sheikah_chest_closed),
        ("sheikah-chest-open", (16, 16), build_prop_sheikah_chest_open),
        ("luminous-ore", (16, 16), build_prop_luminous_ore),
        ("rare-ore", (16, 16), build_prop_rare_ore),
    ]
    saved_props: list[tuple[str, Path]] = []
    for name, expected_sz, fn in prop_builders:
        im = fn(R)
        out_p = props_dir / f"{name}.png"
        im.save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"Prop {name} failed verify_sprite: {rep.errors}")
        if (rep.width, rep.height) != expected_sz:
            raise AssertionError(f"Prop {name} size {(rep.width, rep.height)} != {expected_sz}")
        if rep.opaque_pixels == rep.width * rep.height:
            raise AssertionError(f"Prop {name} must have transparent background (got 100% opaque)")
        saved_props.append((name, out_p))
        print(
            f"[PROP PASS]    {name:20s} | {rep.width}x{rep.height} opaque={rep.opaque_pixels:3d} "
            f"cols={rep.unique_colors:2d} pv={rep.palette_violations} av={rep.alpha_violations} "
            f"#000={rep.pure_black_pixels} dL={rep.oklab_dl_span:.1f}"
        )

    qa_props = render_props_qa_4x(
        saved_props,
        OUT_DIR / "shrine-floor",
        OUT_DIR / "malice-pool",
        OUT_DIR / "_qa_props_4x.png",
    )
    print(f"[QA SHEET]     {qa_props}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
