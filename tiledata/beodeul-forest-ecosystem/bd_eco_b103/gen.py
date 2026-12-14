#!/usr/bin/env python3
"""Beodeul Great Forest variant micro-batch bd_eco_b103 generator (OPRN v5 + Derek Yu v3.1).

Generates 6 sibling individual variant sprites (-v2 & -v3):
  - bd-eco-tree-cypress-pair-v2, bd-eco-tree-cypress-pair-v3  (32x64, 2x4)
  - bd-eco-bush-shrub-clump-v2,  bd-eco-bush-shrub-clump-v3   (32x32, 2x2)
  - bd-eco-bush-holly-dense-v2,  bd-eco-bush-holly-dense-v3   (32x32, 2x2)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_ROOT / "bd_eco_b103/pieces"


def rmax(mc: MaterialCanvas, mat: str) -> int:
    return mc.ramp_len(mat) - 1


def pad(mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Draw a chunky 2-7px stepped pixel pad with optional notched corners (zero smooth circles)."""
    tone = max(0, min(rmax(mc, mat), t))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            mc.P(x + dx, y + dy, mat, tone)


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel leaf/moss cluster (zero 1px confetti)."""
    tone = max(0, min(rmax(mc, mat), t))
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, tone)


def diamond_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, tone: int, *, mat: str = "oak_foliage") -> None:
    """Crisp diamond-stepped 4-8px Keyaki leaf tuft cluster."""
    w, h = max(3, w), max(3, h)
    x0, y0 = cx - w // 2, cy - h // 2
    pad(mc, x0, y0 + 1, w, max(2, h - 2), mat, tone, notch=15)
    pad(mc, x0 + 1, y0, max(2, w - 2), h, mat, tone, notch=15)


def carve_crevice(mc: MaterialCanvas, x: int, y: int, w: int, h: int, tone: int = 1) -> None:
    """Paint an inter-lobe shadow crease only onto existing foliage pixels."""
    for dy in range(h):
        for dx in range(w):
            cur = mc.get(x + dx, y + dy)
            if cur is not None and cur[0] in ("oak_foliage", "moss_olive", "lush_green"):
                mc.P(x + dx, y + dy, cur[0], min(cur[1], tone))


def draw_cyl_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str,
    tones: tuple[int, int, int, int],
    groove_seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk/root with bark plates."""
    t_lit, t_mid, t_shd, t_drk = tones
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.6), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.62)), int(math.ceil(cy + rad * 0.62))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.85, rad)
                    ny = (py - cy) / max(0.75, rad * 0.68)
                    if nx * nx + ny * ny > 1.06:
                        continue
                    rel = (px - ix0) / span
                    plate = (((py + groove_seed) // 4) + (px // 2)) % 3
                    if rel < 0.27:
                        t = t_lit
                    elif rel < 0.58:
                        t = t_lit if (plate == 0 and rel < 0.43) else t_mid
                    elif rel < 0.82:
                        t = t_mid if (plate == 1 and rel < 0.68) else t_shd
                    else:
                        t = t_drk
                    mc.P(px, py, mat, t)


def draw_cypress_spire(
    mc: MaterialCanvas,
    cx: int,
    y_top: int,
    y_bot: int,
    max_rx: int,
    *,
    tone_shift: int = 0,
    seed: int = 0,
    sway_px: float = 0.0,
    cast_crevice_right: bool = False,
    cast_crevice_left: bool = False,
) -> None:
    """Sculpt a flame-tapered Mediterranean cypress spire from overlapping V-cupped 3/4 needle-tuft clusters."""
    span_y = max(12, y_bot - y_top)
    if cast_crevice_right or cast_crevice_left:
        for py in range(y_top + 3, y_bot + 1):
            v = (py - y_top) / float(span_y)
            cx_cur = cx + int(round(sway_px * (1.0 - v)))
            rx = max(2, int(round(max_rx * math.sin(min(0.95, 0.14 + 0.80 * (v ** 0.78)) * math.pi))))
            rng = range(cx_cur + rx - 1, cx_cur + rx + 3) if cast_crevice_right else range(cx_cur - rx - 2, cx_cur - rx + 2)
            for px in rng:
                if mc.on(px, py):
                    g = mc.get(px, py)
                    if g and g[0] == "pine_teal":
                        mc.P(px, py, "pine_teal", max(0, min(2, g[1] - 2)))

    num_tiers = max(6, span_y // 4)
    for tier in range(num_tiers - 1, -1, -1):
        v = (tier + 0.45) / num_tiers
        ty = y_top + int(round(v * (span_y - 3)))
        cx_cur = cx + int(round(sway_px * (1.0 - v)))
        env = math.sin(min(0.94, 0.12 + 0.80 * (v ** 0.76)) * math.pi)
        rx = max(2, int(round(max_rx * env)))
        out_l = 1 if ((tier + seed) % 2 == 0 and 2 <= tier <= num_tiers - 3) else 0
        out_r = 1 if ((tier + seed) % 2 == 1 and 2 <= tier <= num_tiers - 3) else 0
        th = 6 if span_y >= 28 else 5
        for dy in range(th):
            py = ty - 2 + dy
            if not (1 <= py < mc.h - 2):
                continue
            pinch = 2 if dy == 0 else (1 if dy in (1, th - 1) else 0)
            x0 = max(1, cx_cur - rx - out_l + pinch)
            x1 = min(mc.w - 2, cx_cur + rx + out_r - pinch)
            if x0 > x1:
                continue
            w_row = max(1, x1 - x0)
            for px in range(x0, x1 + 1):
                rel_x = (px - x0) / float(w_row)
                v_cup = abs(px - cx_cur) * 0.35
                plume = (((px + seed) // 2 + tier) % 3 - 1) * 0.16
                row_local = (dy - v_cup * 0.45) / float(th - 1)
                score = (0.60 - rel_x) * 1.35 + (0.46 - row_local) * 0.70 + plume
                t = (
                    6 if score > 0.58
                    else 5 if score > 0.26
                    else 4 if score > -0.04
                    else 3 if score > -0.34
                    else 2 if score > -0.62
                    else 1
                )
                t = max(0, min(6, t + tone_shift))
                if dy == th - 1 and tier < num_tiers - 1 and abs(px - cx_cur) != 1:
                    t = min(t, 2 if rel_x < 0.42 else 1)
                if px == x1 and rel_x > 0.72 and v > 0.20:
                    t = 0 if (v > 0.52 or dy >= th - 2) else min(t, 1)
                elif px == x0 and dy <= 3:
                    t = max(t, max(3, 5 + tone_shift))
                mc.P(px, py, "pine_teal", t)

    apex_cx = cx + int(round(sway_px))
    mc.R(apex_cx - 1, y_top, 2, 3, "pine_teal", max(4, min(6, 6 + tone_shift)))
    mc.R(apex_cx - 1, y_top + 2, 3, 2, "pine_teal", max(3, min(6, 5 + tone_shift)))


def shrub_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    bright_top: bool = True,
    shaded: bool = False,
    seed: int = 0,
) -> None:
    """Sculpt one lush stepped 3/4 Keyaki-style woodland shrub foliage lobe (oak_foliage 0..5, sel-out top-left)."""
    tw = max(4, int(round(rx * 0.82)))
    th = max(3, int(round(ry * 0.80)))

    # 1. Shaded bottom-right overhang & deep under-skirt shelf (tones 0..1)
    diamond_tuft(mc, cx + rx // 2, cy + ry - 1, tw, th, 0)
    diamond_tuft(mc, cx + rx - 1, cy + ry // 3, tw - 1, th, 0 if shaded else 1)
    diamond_tuft(mc, cx - rx // 3, cy + ry - 1, tw, th - 1, 1)

    # 2. Stepped mid-green leaf clusters (tones 2..3)
    diamond_tuft(mc, cx - rx + 2, cy + ry // 3, tw, th, 1 if shaded else 2)
    diamond_tuft(mc, cx + rx // 3, cy, tw, th, 2 if shaded else 3)
    diamond_tuft(mc, cx, cy, tw + 1, th, 2 if shaded else 3)
    diamond_tuft(mc, cx - rx + 2, cy - ry // 4, tw, th - 1, 2 if shaded else 3)

    # 3. Sunlit 45-deg top-left olive & chartreuse leaf tufts (tones 4..5 opening directly to sky)
    if not shaded:
        diamond_tuft(mc, cx - rx // 2, cy - ry // 2, tw, th - 1, 4)
        pad(mc, cx - 2 + (seed % 2), cy - ry, max(3, tw - 1), 3, "oak_foliage", 4, notch=10)
        if bright_top:
            pad(mc, cx - rx // 2 - 2, cy - ry + 1, 4, 2, "oak_foliage", 5, notch=0)
            mc.R(cx - rx // 2 - 1, cy - ry, 3, 2, "oak_foliage", 5)
            mc.R(cx - 1, cy - ry + 1, 3, 2, "oak_foliage", 5)
    else:
        pad(mc, cx - rx // 2, cy - ry + 1, max(3, tw - 1), 2, "oak_foliage", 3, notch=2)

    carve_crevice(mc, cx + 1, cy + 1, 3, 2, 0 if shaded else 1)


def holly_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    gloss_crown: bool = False,
    shaded: bool = False,
) -> None:
    """Sculpt one dense, serrated dark-leaf holly lobe (oak_foliage 0..4 dominant, glossy 5 catchlight)."""
    tw = max(4, int(round(rx * 0.82)))
    th = max(3, int(round(ry * 0.80)))

    diamond_tuft(mc, cx + rx // 2, cy + ry - 1, tw, th, 0)
    diamond_tuft(mc, cx + rx - 1, cy + ry // 3, tw - 1, th, 0)
    diamond_tuft(mc, cx - rx // 3, cy + ry - 1, tw, th - 1, 1)
    diamond_tuft(mc, cx + rx - 1, cy - ry // 4, tw - 1, th - 1, 1)

    t_lo = 1 if shaded else 2
    t_hi = 2 if shaded else 3
    diamond_tuft(mc, cx - rx + 2, cy + ry // 3, tw, th, t_lo)
    diamond_tuft(mc, cx + rx // 3, cy + ry // 4, tw, th, t_lo)
    diamond_tuft(mc, cx, cy + 1, tw + 1, th, t_lo)

    diamond_tuft(mc, cx - rx + 2, cy - ry // 4, tw, th, t_hi)
    diamond_tuft(mc, cx, cy - 1, tw + 1, th, t_hi)
    diamond_tuft(mc, cx + rx // 3, cy - ry // 2, tw - 1, th - 1, t_hi)

    # Serrated prickly 2x2 holly leaf points (zero 1px dots)
    mc.R(cx - rx, cy - 1, 2, 2, "oak_foliage", t_hi)
    mc.R(cx + rx - 1, cy + 1, 2, 2, "oak_foliage", 0 if shaded else 1)

    if not shaded:
        pad(mc, cx - rx // 2 - 2, cy - ry, tw - 1, max(3, th - 1), "oak_foliage", 4, notch=10)
        pad(mc, cx - rx + 1, cy - ry // 2 - 1, max(3, tw - 2), 3, "oak_foliage", 4, notch=8)
        if gloss_crown:
            mc.R(cx - rx // 2 - 1, cy - ry, 3, 2, "oak_foliage", 5)
            mc.R(cx - rx // 2 - 2, cy - ry + 1, 2, 2, "oak_foliage", 5)

    carve_crevice(mc, cx + 1, cy + 1, 3, 2, 0 if shaded else 1)


def paint_holly_berries(mc: MaterialCanvas, x: int, y: int, *, wide: bool = True) -> None:
    """Chunky 3x2 / 4x3 crimson holly berry cluster (fungi_berry 1, 2, 4 matching basePng ramp)."""
    carve_crevice(mc, x, y + 1, 4 if wide else 3, 2, 0)
    mc.R(x, y, 2, 2, "fungi_berry", 2)
    mc.P(x, y, "fungi_berry", 4)
    mc.P(x + 1, y, "fungi_berry", 2)
    mc.R(x + 1, y + 1, 2, 2, "fungi_berry", 1)
    if wide:
        mc.R(x + 2, y, 2, 2, "fungi_berry", 1)
        mc.P(x + 2, y, "fungi_berry", 2)


def fill_pinholes_and_speckles(mc: MaterialCanvas, y_limit: int, *, preserve_mat: str | None = None) -> None:
    """Close accidental interior transparent pinholes and remove 1px single-tone confetti."""
    for _ in range(3):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, y_limit)):
            for x in range(1, mc.w - 1):
                if not mc.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None or (preserve_mat is not None and cur[0] == preserve_mat):
                    continue
                nbs = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if cur not in nbs and len(nbs) >= 3:
                    best = max(set(nbs), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def save_with_base_cell_mask(mc: MaterialCanvas, base_rel: str, out_path: Path) -> None:
    """Enforce `fitsWhereBaseFits` 16x16 cell-mask rule against basePng before saving."""
    base_im = Image.open(ECO_ROOT / base_rel).convert("RGBA")
    if (mc.w, mc.h) != base_im.size:
        raise ValueError(f"Size mismatch vs {base_rel}: got {mc.w}x{mc.h}, expected {base_im.size}")

    cw, ch = mc.w // 16, mc.h // 16
    base_occ: list[list[bool]] = []
    for ry in range(ch):
        row_occ: list[bool] = []
        for rx in range(cw):
            cell_a = base_im.crop((rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)).getchannel("A")
            _, max_a = cell_a.getextrema()
            if max_a == 0:
                mc.R(rx * 16, ry * 16, 16, 16, None)
                row_occ.append(False)
            else:
                row_occ.append(True)
        base_occ.append(row_occ)

    mc.save(out_path)

    out_im = Image.open(out_path).convert("RGBA")
    for ry in range(ch):
        for rx in range(cw):
            cell_a = out_im.crop((rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)).getchannel("A")
            _, max_a = cell_a.getextrema()
            if not base_occ[ry][rx] and max_a != 0:
                raise RuntimeError(f"{out_path.name}: cell ({rx},{ry}) must be empty to match {base_rel}")
            if base_occ[ry][rx] and max_a == 0:
                raise RuntimeError(f"{out_path.name}: cell ({rx},{ry}) became empty but is occupied in {base_rel}")


# ═══════════════════════════════════════════════════════════════════════════
# 1. bd-eco-tree-cypress-pair (-v2 & -v3, 32x64, 2x4 cells)
# ═══════════════════════════════════════════════════════════════════════════


def build_cypress_pair_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: reversed height pairing (tall dominant LEFT spire + shorter right companion + left marble curb)."""
    mc = MaterialCanvas(32, 64, ramps)

    # 1. Back-right shorter companion spire (apex at y=10 in cell (1,0), slight outward wind sway)
    draw_cyl_limb(mc, [(21, 56, 2.5), (21, 47, 2.1)], mat="red_cedar", tones=(3, 2, 1, 0), groove_seed=3)
    draw_cyl_limb(mc, [(19, 55, 1.8), (16, 57, 1.4)], mat="red_cedar", tones=(3, 2, 1, 0), groove_seed=1)
    draw_cyl_limb(mc, [(22, 55, 1.8), (26, 57, 1.4)], mat="red_cedar", tones=(2, 1, 1, 0), groove_seed=5)
    draw_cypress_spire(mc, 21, 10, 48, 6, tone_shift=-1, seed=5, sway_px=1.0)

    # 2. Foreground-left tall dominant Roman-port spire (y=3..51, overlapping inner flank of right spire)
    draw_cyl_limb(mc, [(11, 59, 2.8), (11, 49, 2.3)], mat="red_cedar", tones=(4, 3, 2, 0), groove_seed=2)
    draw_cyl_limb(mc, [(9, 58, 2.0), (5, 60, 1.4)], mat="red_cedar", tones=(4, 3, 1, 0), groove_seed=4)
    draw_cyl_limb(mc, [(13, 58, 1.9), (17, 60, 1.4)], mat="red_cedar", tones=(3, 2, 1, 0), groove_seed=6)
    draw_cypress_spire(mc, 11, 3, 51, 6, tone_shift=0, seed=2, sway_px=-0.8, cast_crevice_right=True)

    # Weathered 3/4 Roman port limestone border block shifted to foreground-LEFT root + mossy tufts
    mc.R(3, 56, 6, 2, "roman_marble", 5)
    mc.R(3, 58, 6, 2, "roman_marble", 2)
    mc.P(8, 58, "roman_marble", 1)

    paint_tuft(mc, 7, 56, 4, 2, "moss_olive", 4, shape=0)
    paint_tuft(mc, 16, 58, 5, 2, "moss_olive", 3, shape=1)
    paint_tuft(mc, 24, 56, 5, 2, "moss_olive", 3, shape=2)

    fill_pinholes_and_speckles(mc, 59)
    mc.foot_shadow(17, 57, 11, h=2, mat="pine_teal", t=0)
    mc.foot_shadow(3, 60, 15, h=2, mat="pine_teal", t=0)
    return mc


def build_cypress_pair_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: tight 3-stem coastal cypress family (tall center-left elder + mid right spire + young left shoot)."""
    mc = MaterialCanvas(32, 64, ramps)

    # 1. Back center-left elder spire (y=3..47)
    draw_cyl_limb(mc, [(14, 55, 2.6), (13, 46, 2.2)], mat="red_cedar", tones=(4, 3, 2, 0), groove_seed=1)
    draw_cyl_limb(mc, [(12, 54, 1.8), (9, 56, 1.4)], mat="red_cedar", tones=(3, 2, 1, 0), groove_seed=2)
    draw_cypress_spire(mc, 13, 3, 47, 6, tone_shift=0, seed=4, sway_px=-0.5)

    # 2. Foreground-right mid-tall partner spire (y=8..51, casts crevice shadow onto elder's right edge)
    draw_cyl_limb(mc, [(22, 58, 2.6), (22, 49, 2.2)], mat="red_cedar", tones=(3, 2, 1, 0), groove_seed=3)
    draw_cyl_limb(mc, [(20, 57, 1.8), (17, 59, 1.4)], mat="red_cedar", tones=(3, 2, 1, 0), groove_seed=4)
    draw_cyl_limb(mc, [(23, 57, 1.8), (27, 59, 1.4)], mat="red_cedar", tones=(2, 1, 1, 0), groove_seed=5)
    draw_cypress_spire(mc, 22, 8, 51, 6, tone_shift=-1, seed=9, sway_px=0.6, cast_crevice_left=True)

    # Stepped Roman limestone plinth block nestled between the twin trunks
    mc.R(13, 55, 7, 2, "roman_marble", 5)
    mc.R(13, 57, 7, 2, "roman_marble", 2)
    mc.R(18, 57, 2, 2, "roman_marble", 1)

    # 3. Young compact foreground-left cypress sapling shoot (y=25..52)
    draw_cyl_limb(mc, [(7, 59, 2.1), (7, 51, 1.7)], mat="red_cedar", tones=(4, 3, 2, 0), groove_seed=2)
    draw_cyl_limb(mc, [(6, 58, 1.6), (3, 60, 1.3)], mat="red_cedar", tones=(4, 3, 1, 0), groove_seed=1)
    draw_cypress_spire(mc, 7, 25, 52, 4, tone_shift=0, seed=11, cast_crevice_right=True)

    paint_tuft(mc, 14, 55, 5, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 25, 58, 4, 2, "moss_olive", 3, shape=2)
    paint_tuft(mc, 10, 59, 4, 2, "moss_olive", 4, shape=0)

    fill_pinholes_and_speckles(mc, 59)
    mc.foot_shadow(15, 59, 13, h=2, mat="pine_teal", t=0)
    mc.foot_shadow(3, 60, 13, h=2, mat="pine_teal", t=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 2. bd-eco-bush-shrub-clump (-v2 & -v3, 32x32, 2x2 cells)
# ═══════════════════════════════════════════════════════════════════════════


def build_bush_shrub_clump_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: left-cresting asymmetric 3/4 forest shrub (opposite lean to basePng's right-cresting dome)."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Back-right shaded foliage mass & upper-left jagged sunlit crown lobe (left crest y=5..17)
    shrub_lobe(mc, 20, 14, 6, 5, bright_top=False, shaded=True, seed=1)
    shrub_lobe(mc, 12, 12, 7, 6, bright_top=True, shaded=False, seed=2)
    # Jagged stepped 2-3px leaf-tip serrations along upper-left sunlit crown (no flat horizontal top bar)
    mc.R(10, 5, 3, 2, "oak_foliage", 5)
    mc.R(8, 7, 3, 2, "oak_foliage", 5)
    mc.R(13, 6, 3, 2, "oak_foliage", 4)

    # Diagonal shadow pocket separating upper-left crown from lower-right broad lobe
    carve_crevice(mc, 14, 12, 5, 4, 0)
    carve_crevice(mc, 12, 15, 4, 3, 0)

    # 2. Mid-left lush projecting lobe & low ground-hugging left skirt (y=13..27)
    shrub_lobe(mc, 8, 20, 6, 6, bright_top=True, shaded=False, seed=4)
    mc.R(2, 19, 3, 2, "oak_foliage", 5)
    mc.R(3, 21, 3, 2, "oak_foliage", 4)
    carve_crevice(mc, 12, 19, 4, 6, 0)

    # 3. Broad foreground-right overlapping leafy mound hugging the ground (y=14..28)
    shrub_lobe(mc, 23, 19, 6, 5, bright_top=False, shaded=True, seed=3)
    shrub_lobe(mc, 19, 21, 7, 6, bright_top=True, shaded=False, seed=5)
    mc.R(16, 15, 3, 2, "oak_foliage", 5)
    mc.R(7, 25, 7, 2, "oak_foliage", 1)
    mc.R(15, 26, 10, 2, "oak_foliage", 0)

    fill_pinholes_and_speckles(mc, 27)

    # Subtle dark woody branch peeks inside deep t=0 crevices & low rootlet nibs at skirt edge
    mc.R(14, 14, 2, 2, "oak_bark", 0)
    mc.P(14, 14, "oak_bark", 1)
    mc.R(12, 21, 2, 2, "oak_bark", 0)
    mc.P(12, 21, "oak_bark", 1)
    mc.R(9, 27, 2, 2, "oak_bark", 0)
    mc.R(20, 27, 2, 2, "oak_bark", 0)

    mc.foot_shadow(6, 27, 20, h=2, mat="oak_foliage", t=0)
    return mc


def build_bush_shrub_clump_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: compact twin-crowned multi-lobe forest shrub with diagonal leaf clefts & lush ground apron."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Twin upper crowns (back-left & back-right) separated by a crisp open diagonal V-saddle
    shrub_lobe(mc, 21, 13, 6, 5, bright_top=True, shaded=False, seed=3)
    shrub_lobe(mc, 10, 12, 6, 5, bright_top=True, shaded=False, seed=1)
    mc.R(8, 6, 3, 2, "oak_foliage", 5)
    mc.R(19, 7, 3, 2, "oak_foliage", 5)
    carve_crevice(mc, 14, 10, 4, 6, 0)
    mc.R(15, 6, 2, 4, None)

    # 2. Side flanking tufts & deep diagonal crevices (zero flat horizontal bars!)
    shrub_lobe(mc, 24, 20, 6, 5, bright_top=False, shaded=True, seed=2)
    shrub_lobe(mc, 7, 20, 6, 5, bright_top=True, shaded=False, seed=4)
    mc.R(2, 18, 3, 2, "oak_foliage", 5)
    carve_crevice(mc, 10, 17, 4, 4, 0)
    carve_crevice(mc, 18, 17, 4, 4, 0)

    # 3. Lush central-foreground projecting tuft cluster hugging the forest floor
    shrub_lobe(mc, 15, 21, 7, 6, bright_top=True, shaded=False, seed=5)
    shrub_lobe(mc, 21, 22, 5, 5, bright_top=False, shaded=False, seed=6)
    mc.R(12, 16, 3, 2, "oak_foliage", 5)
    mc.R(6, 25, 8, 2, "oak_foliage", 1)
    mc.R(14, 26, 11, 2, "oak_foliage", 0)

    fill_pinholes_and_speckles(mc, 27)

    # Subtle dark bark twig glimpses nestled inside deep t=0 crevices & low root nibs
    mc.R(15, 13, 2, 2, "oak_bark", 0)
    mc.P(15, 13, "oak_bark", 1)
    mc.R(20, 19, 2, 2, "oak_bark", 0)
    mc.P(20, 19, "oak_bark", 1)
    mc.R(8, 27, 2, 2, "oak_bark", 0)
    mc.R(15, 27, 2, 2, "oak_bark", 0)

    mc.foot_shadow(6, 27, 21, h=2, mat="oak_foliage", t=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 3. bd-eco-bush-holly-dense (-v2 & -v3, 32x32, 2x2 cells)
# ═══════════════════════════════════════════════════════════════════════════


def build_bush_holly_dense_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: right-cresting spiky dark-leaf holly bush with fresh diagonal red berry clusters."""
    mc = MaterialCanvas(32, 32, ramps)

    # Dark woody stems beneath evergreen skirt
    mc.R(10, 25, 3, 3, "oak_bark", 1)
    mc.VL(10, 25, 3, "oak_bark", 2)
    mc.VL(12, 25, 3, "oak_bark", 0)
    mc.R(19, 25, 3, 3, "oak_bark", 0)
    mc.VL(19, 25, 3, "oak_bark", 1)

    # 7 overlapping dark-leaf holly lobes with upper peak shifted RIGHT (opposite to v1's left peak)
    holly_lobe(mc, 11, 12, 6, 5, gloss_crown=True)
    holly_lobe(mc, 19, 9, 6, 5, gloss_crown=True)
    holly_lobe(mc, 24, 16, 6, 5, shaded=True)
    holly_lobe(mc, 7, 17, 5, 5, gloss_crown=True)
    carve_crevice(mc, 12, 13, 8, 3, 0)
    holly_lobe(mc, 15, 15, 6, 5, gloss_crown=True)
    carve_crevice(mc, 7, 20, 17, 2, 0)
    holly_lobe(mc, 21, 22, 6, 5, shaded=True)
    holly_lobe(mc, 11, 22, 6, 5, gloss_crown=False)

    # Crisp spiky 2x2 holly leaf serrations around outer silhouette & snug lower skirt
    mc.R(17, 4, 3, 2, "oak_foliage", 4)
    mc.R(22, 5, 2, 2, "oak_foliage", 3)
    mc.R(3, 15, 2, 2, "oak_foliage", 4)
    mc.R(27, 18, 2, 2, "oak_foliage", 0)
    mc.R(7, 26, 8, 2, "oak_foliage", 1)
    mc.R(15, 26, 10, 2, "oak_foliage", 0)

    # Eliminate any accidental interior transparent pinholes before placing berries
    fill_pinholes_and_speckles(mc, 27)

    # 5 chunky red holly berry clusters in redistributed diagonal pockets
    paint_holly_berries(mc, 17, 10, wide=True)
    paint_holly_berries(mc, 9, 13, wide=False)
    paint_holly_berries(mc, 14, 16, wide=True)
    paint_holly_berries(mc, 21, 18, wide=False)
    paint_holly_berries(mc, 9, 21, wide=True)

    mc.foot_shadow(5, 27, 22, h=2, mat="oak_foliage", t=0)
    return mc


def build_bush_holly_dense_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: compact twin-mound gnarled forest holly bush with rich berry pockets & low spiky apron."""
    mc = MaterialCanvas(32, 32, ramps)

    # Gnarled forked woody stems beneath dense evergreen skirt
    mc.R(9, 25, 3, 3, "oak_bark", 1)
    mc.VL(9, 25, 3, "oak_bark", 2)
    mc.R(15, 25, 3, 3, "oak_bark", 1)
    mc.VL(17, 25, 3, "oak_bark", 0)
    mc.R(21, 25, 3, 3, "oak_bark", 0)

    # Twin upper holly mounds separated by a crisp center V-saddle + wide prickly lower skirt
    holly_lobe(mc, 21, 11, 6, 5, shaded=False, gloss_crown=True)
    holly_lobe(mc, 10, 10, 6, 5, gloss_crown=True)
    carve_crevice(mc, 14, 9, 4, 5, 0)
    mc.R(15, 5, 2, 3, None)

    holly_lobe(mc, 24, 18, 6, 5, shaded=True)
    holly_lobe(mc, 7, 18, 5, 5, gloss_crown=True)
    carve_crevice(mc, 10, 16, 4, 3, 0)
    carve_crevice(mc, 18, 16, 4, 3, 0)
    holly_lobe(mc, 16, 17, 6, 5, gloss_crown=True)
    holly_lobe(mc, 20, 22, 6, 5, shaded=False)
    holly_lobe(mc, 10, 22, 6, 5, gloss_crown=False)

    # Prickly 2x2 outer leaf spikes & lower evergreen skirt
    mc.R(7, 5, 3, 2, "oak_foliage", 4)
    mc.R(21, 6, 3, 2, "oak_foliage", 3)
    mc.R(2, 17, 2, 2, "oak_foliage", 4)
    mc.R(27, 20, 2, 2, "oak_foliage", 0)
    mc.R(6, 26, 9, 2, "oak_foliage", 1)
    mc.R(15, 26, 10, 2, "oak_foliage", 0)

    fill_pinholes_and_speckles(mc, 27)

    # 6 chunky crimson berry clusters distributed across twin crowns & lower skirt
    paint_holly_berries(mc, 8, 10, wide=True)
    paint_holly_berries(mc, 20, 11, wide=False)
    paint_holly_berries(mc, 6, 18, wide=False)
    paint_holly_berries(mc, 14, 17, wide=True)
    paint_holly_berries(mc, 22, 19, wide=True)
    paint_holly_berries(mc, 11, 22, wide=False)

    mc.foot_shadow(5, 27, 22, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-tree-cypress-pair-v2", "bd_eco_b41/pieces/bd-eco-tree-cypress-pair.png", build_cypress_pair_v2),
        ("bd-eco-tree-cypress-pair-v3", "bd_eco_b41/pieces/bd-eco-tree-cypress-pair.png", build_cypress_pair_v3),
        ("bd-eco-bush-shrub-clump-v2", "bd_eco_b00_harvested/pieces/bd-eco-bush-shrub-clump.png", build_bush_shrub_clump_v2),
        ("bd-eco-bush-shrub-clump-v3", "bd_eco_b00_harvested/pieces/bd-eco-bush-shrub-clump.png", build_bush_shrub_clump_v3),
        ("bd-eco-bush-holly-dense-v2", "bd_eco_b28/pieces/bd-eco-bush-holly-dense.png", build_bush_holly_dense_v2),
        ("bd-eco-bush-holly-dense-v3", "bd_eco_b28/pieces/bd-eco-bush-holly-dense.png", build_bush_holly_dense_v3),
    ]
    for sprite_id, base_rel, builder in targets:
        out_path = OUT_DIR / f"{sprite_id}.png"
        mc = builder(ramps)
        save_with_base_cell_mask(mc, base_rel, out_path)
        print(f"Wrote {out_path} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
