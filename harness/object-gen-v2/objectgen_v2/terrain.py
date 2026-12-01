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


def synthesize_basin_47(
    master_64: Image.Image,
    rim: BasinRimSpec,
    *,
    frame_idx: int = 0,
    seed: int = 0,
    foam_Animated: bool = True,
    style: str = "ashlar",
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

    nat_n = (0, 0, 1, 1, 2, 1, 0, 0, 1, 2, 2, 1, 1, 0, 0, 0)
    nat_s = (0, 0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 0, 1, 0, 0, 0)
    nat_w = (0, 0, 1, 1, 0, 0, 1, 1, 2, 1, 0, 1, 1, 0, 0, 0)
    nat_e = (0, 0, 0, 1, 1, 1, 0, 0, 1, 2, 1, 0, 1, 0, 0, 0)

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

        buf: list[Color] = []
        for y in range(16):
            for x in range(16):
                col: Color = b00_px[x, y]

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
                else:
                    # Subtle animated shoreline shimmer ONLY below North wall (zero S/E/W comb-teeth!)
                    near_n_foam = (not has_n) and y == n_lim + 1 and (not in_w_curb) and (not in_e_curb)
                    near_s_shade = (not is_nat) and (not has_s) and y == s_lim - 1 and (not in_w_curb) and (not in_e_curb)
                    if near_n_foam and foam_Animated:
                        phase = (x + frame_idx * 2 + seed) % 8
                        if phase in (1, 2, 3):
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


def render_dual_context_qa_card(
    item_id: str,
    title: str,
    frames_cells: list[tuple[dict[int, Image.Image], list[Image.Image]]],
    grass_16: Image.Image,
    stone_16: Image.Image,
    *,
    scale: int = 3,
) -> Image.Image:
    """Render a high-visibility QA card showing BOTH grass and stone contexts (+ f0/f2/f4/f6 strip if animated)."""
    c0, b0 = frames_cells[0]
    on_grass = render_composite_test_patch(c0, b0, grass_16)
    on_stone = render_composite_test_patch(c0, b0, stone_16)

    up_w = on_grass.width * scale
    up_h = on_grass.height * scale
    g_up = on_grass.resize((up_w, up_h), Image.Resampling.NEAREST)
    s_up = on_stone.resize((up_w, up_h), Image.Resampling.NEAREST)

    is_anim = len(frames_cells) > 1
    strip_h = (2 * TILE_SIZE * scale + 8) if is_anim else 0
    card_w = up_w * 2 + 24
    card_h = 26 + up_h + strip_h + 10

    card = Image.new("RGBA", (card_w, card_h), (24, 28, 36, 255))
    draw = ImageDraw.Draw(card)
    draw.text((8, 6), f"{item_id}  ({title})  [L: grass | R: stone]", fill=(235, 240, 250, 255))
    card.paste(g_up, (8, 26))
    card.paste(s_up, (16 + up_w, 26))

    if is_anim:
        sample_indices = [0, len(frames_cells) // 4, len(frames_cells) // 2, (3 * len(frames_cells)) // 4]
        sx = 8
        sy = 30 + up_h
        for fi in sample_indices:
            cf, bf = frames_cells[fi % len(frames_cells)]
            # Show straight top shore (E+S+W+SE+SW, N=0) above interior (bf[0..3]) so VQA sees animated shore + body!
            top_shore_mask = canon_mask(DIRS["E"] | DIRS["S"] | DIRS["W"] | DIRS["SE"] | DIRS["SW"])
            mini = Image.new("RGBA", (4 * TILE_SIZE, 2 * TILE_SIZE))
            for mx in range(4):
                mini.paste(cf[top_shore_mask], (mx * TILE_SIZE, 0))
                mini.paste(bf[mx], (mx * TILE_SIZE, TILE_SIZE))
            m_up = mini.resize((4 * TILE_SIZE * scale, 2 * TILE_SIZE * scale), Image.Resampling.NEAREST)
            card.paste(m_up, (sx, sy))
            draw.text((sx + 3, sy + 2), f"f{fi}", fill=(255, 245, 180, 255))
            sx += m_up.width + 10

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
        masters_to_check = selected_by_tid[tid] if selected_masters is not None else all_ms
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
