#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 sibling-variant generator for Beodeul Great Forest bd_eco_b96 (6 sprites).

Authors genuinely distinct -v2 and -v3 individual variants for:
  - bd-eco-tree-alder-roots (-v2, -v3) [48x64, 3x4]
  - bd-eco-tree-olive-gnarled (-v2, -v3) [48x48, 3x3]
  - bd-eco-tree-apple-wild (-v2, -v3) [48x48, 3x3]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_ROOT / "bd_eco_b96/pieces"


def pad(mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-6px stepped pixel tuft pad with corner notches (zero smooth rings)."""
    tone = max(0, min(mc.ramp_len(mat) - 1, t))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            mc.P(x + dx, y + dy, mat, tone)


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp centered 2-7px stepped pixel leaf/moss cluster."""
    tone = max(0, min(mc.ramp_len(mat) - 1, t))
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            elif w >= 3 and h == 2 and dy == 0 and dx == w - 1 and shape % 2 == 1:
                continue
            mc.P(x0 + dx, y0 + dy, mat, tone)


def draw_limb(
    mc: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    tones: tuple[int, int, int, int] | None = None,
    lit_bias: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical trunk, gnarled bough, or splayed stilt root."""
    n = mc.ramp_len(mat)
    hi_max = n - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.6))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.64)), int(math.ceil(cy + rad * 0.64))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(0.85, rad)) ** 2 + ((py - cy) / max(0.75, rad * 0.68)) ** 2 > 1.06:
                        continue
                    rel = (px - ix0) / span
                    plate = (((py + seed) // 3) + (px // 2)) % 3
                    if tones is not None:
                        t_lit, t_mid, t_shd, t_drk = tones
                        if rel < 0.27:
                            tone = t_lit
                        elif rel < 0.58:
                            tone = t_lit if (plate == 0 and rel < 0.43) else t_mid
                        elif rel < 0.82:
                            tone = t_mid if (plate == 1 and rel < 0.68) else t_shd
                        else:
                            tone = t_drk
                    else:
                        if rel < 0.27:
                            tone = (hi_max - 1 if n >= 7 else hi_max) + lit_bias
                            if rel < 0.14 and n >= 7 and lit_bias >= 0:
                                tone = hi_max
                        elif rel < 0.58:
                            mid = (hi_max - 2 if plate == 0 and rel < 0.43 else hi_max - 3) if n >= 6 else (3 if plate == 0 and rel < 0.44 else 2)
                            tone = mid + lit_bias
                        elif rel < 0.82:
                            tone = (max(1, hi_max - 4) if n >= 6 else 1) + min(0, lit_bias)
                        else:
                            tone = 0
                    mc.P(px, py, mat, max(0, min(hi_max, tone)))


def sculpt_keyaki_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
    crevice_top: bool = True,
    accent_mat: str | None = None,
    accent_tone: int | None = None,
) -> None:
    """Sculpt a jagged stepped 3/4 Keyaki foliage lobe from overlapped 2-5px leaf-tuft shelves."""
    top_idx = mc.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(3, ry - 1)),
        (rx - 1, 1 - (seed % 2), 5, max(3, ry - 1)),
        (-2 + (seed % 3), -ry + 1, max(4, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(4, rx - 1), 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        w_b, h_b = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - w_b // 2, cy + oy - h_b // 2
        for dy in range(h_b):
            for dx in range(w_b):
                if (dy in (0, h_b - 1)) and (dx in (0, w_b - 1)):
                    continue
                if w_b >= 7 and (dy in (0, h_b - 1)) and (dx in (1, w_b - 2)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 1:
                    pts.add((px, py))
    if not pts:
        return

    if crevice_top:
        for px, py in pts:
            if (px, py - 1) not in pts and mc.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
                g = mc.get(px, py - 1)
                if g and g[0] in (mat, accent_mat, "oak_foliage", "lush_green", "moss_olive", "pine_teal"):
                    mc.P(px, py - 1, g[0], max(1, g[1] - 1))

    for px, py in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.56 * nx - 0.80 * ny + shelf
        t = (
            (top_idx if sun_crown else top_idx - 1)
            if score > 0.52
            else top_idx - 1
            if score > 0.16
            else max(1, top_idx - 2)
            if score > -0.22
            else max(1, top_idx - 3)
            if score > -0.58
            else 1
        )
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.24)
        tone = max(1, min(top_idx, ct))
        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts
        if lower_skirt and is_bot and ny > 0.28:
            tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.44 and ny > 0.02:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.38:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.24) else 2)
        elif (is_top or is_lf) and nx <= 0.24 and ny <= 0.24:
            # Zero dark outline on sunlit top-left crowns!
            tone = max(tone, max(2, top_idx - 1) if sun_crown else max(1, top_idx - 2))
        mc.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 5, 3, min(top_idx, top_idx + tone_shift), True),
        (0, -ry // 2 - 1, 5, 3, min(top_idx, top_idx + tone_shift), False),
        (-rx // 2 - 1, -1, 5, 3, max(2, min(top_idx, top_idx - 1 + tone_shift)), True),
        (1, -2, 5, 3, max(2, min(top_idx, top_idx - 1 + tone_shift)), False),
        (-2, 2, 5, 3, max(1, min(top_idx - 1, top_idx - 2 + tone_shift)), False),
        (rx // 2 - 2, 1, 4, 3, max(1, min(top_idx - 1, top_idx - 3 + tone_shift)), False),
    ]
    for idx, (ox, oy, tw, th, tt, use_acc) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            use_m = accent_mat if (accent_mat and use_acc and sun_crown) else mat
            t_val = (accent_tone - (1 if idx >= 2 else 0)) if (use_m == accent_mat and accent_tone is not None) else tt
            pad(mc, cx + ox, cy + oy, tw, th, use_m, max(1, min(mc.ramp_len(use_m) - 1, t_val)), notch=(1 + (idx % 3)))
            if 2 <= tt <= top_idx - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(mc, cx + ox + 1, cy + oy + 3, 3, 2, mat, max(1, tt - 2), notch=0)


def sculpt_stone_34(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, *, mat: str = "slate_stone", moss: bool = True, seed: int = 0) -> None:
    """Sculpt a 3/4 damp waterside or coastal stone with ~42% sunlit top slab + shaded front face."""
    x0, y0 = cx - w // 2, cy - h // 2
    top_h = max(2, int(round(h * 0.42)))
    hi = mc.ramp_len(mat) - 1
    for dy in range(h):
        for dx in range(w):
            if (dy == 0 or dy == h - 1) and (dx == 0 or dx == w - 1):
                continue
            if dy == 0 and dx == w - 2 and w >= 6:
                continue
            if dy < top_h:
                tone = hi if (dx < w * 0.55 and dy <= 1) else (hi - 1 if dx < w * 0.80 else hi - 2)
            elif dy == top_h:
                tone = max(2, hi - 2) if dx < w * 0.45 else max(1, hi - 3)
            else:
                tone = max(1, hi - 3) if dx < w * 0.35 else (1 if dx < w * 0.78 and dy < h - 1 else 0)
            mc.P(x0 + dx, y0 + dy, mat, tone)
    if moss and w >= 6:
        paint_tuft(mc, cx - 1, y0 + 1, max(4, w - 3), 2, "moss_olive", 4, shape=seed)
        paint_tuft(mc, cx - 2, y0 + 1, max(3, w - 5), 2, "moss_olive", 5, shape=seed + 1)


def draw_apple(mc: MaterialCanvas, x: int, y: int, *, shaded: bool = False) -> None:
    """Paint a plump 4x3 crimson apple cluster (cohesive >=2px tone blocks, zero 1px noise)."""
    hi, mid, shd = (4, 3, 1) if shaded else (5, 4, 2)
    mc.R(x + 1, y, 2, 1, "maple_crimson", hi)
    mc.R(x, y + 1, 2, 1, "maple_crimson", hi)
    mc.R(x + 2, y + 1, 2, 1, "maple_crimson", mid)
    mc.R(x, y + 2, 2, 1, "maple_crimson", mid)
    mc.R(x + 2, y + 2, 2, 1, "maple_crimson", shd)


def polish_canvas(mc: MaterialCanvas, *, y_pinhole_max: int) -> None:
    """Close accidental 1px interior pinholes and absorb isolated 1px speckles."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, y_pinhole_max)):
            for x in range(1, mc.w - 1):
                if not mc.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 4:
                        b = max(set(valid), key=valid.count)
                        fills.append((x, y, b[0], b[1]))
        for x, y, m, t in fills:
            mc.P(x, y, m, t)
    for _ in range(2):
        upd: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs4 = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if not nbs4:
                    upd.append((x, y, "", -1))
                    continue
                nbs8 = [g for ox in (-1, 0, 1) for oy in (-1, 0, 1) if (ox or oy) and (g := mc.get(x + ox, y + oy)) is not None]
                if len(nbs4) >= 3 and all(g != cur for g in nbs8):
                    b = max(set(nbs4), key=nbs4.count)
                    upd.append((x, y, b[0], b[1]))
        for x, y, m, t in upd:
            mc.P(x, y, None if t < 0 else m, max(0, t))


def save_variant_with_cell_mask(mc: MaterialCanvas, base_rel: str, out_path: Path) -> None:
    """Enforce `fitsWhereBaseFits` 16x16 cell mask against `basePng` and verify exact cell parity."""
    base_im = Image.open(ECO_ROOT / base_rel).convert("RGBA")
    if (mc.w, mc.h) != base_im.size:
        raise ValueError(f"Dimension mismatch for {out_path.name}: {(mc.w, mc.h)} != {base_im.size}")
    cw, ch = mc.w // 16, mc.h // 16
    base_alpha = base_im.getchannel("A")
    for ry in range(ch):
        for rx in range(cw):
            cell_box = (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)
            base_has_px = base_alpha.crop(cell_box).getextrema()[1] > 0
            if not base_has_px:
                mc.R(rx * 16, ry * 16, 16, 16, None, 0)
            else:
                var_has_px = any(
                    mc.on(px, py)
                    for py in range(ry * 16, (ry + 1) * 16)
                    for px in range(rx * 16, (rx + 1) * 16)
                )
                if not var_has_px:
                    raise RuntimeError(f"{out_path.name} left occupied base cell ({rx},{ry}) empty!")
    mc.save(out_path)


# ═══════════════════════════════════════════════════════════════════════════
# 1. bd-eco-tree-alder-roots (-v2, -v3) — 48x64 (3x4)
# ═══════════════════════════════════════════════════════════════════════════


def build_alder_roots_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Asymmetric waterside alder leaning right from a low stilt hub over shifted mossy stream stones."""
    mc = MaterialCanvas(48, 64, ramps)

    # Shifted shallow stream pool & asymmetric damp mossy boulders beneath stilt arch
    for py in range(53, 61):
        for px in range(9, 40):
            if ((px - 25.0) / 14.8) ** 2 + ((py - 57.0) / 3.9) ** 2 <= 1.0:
                mc.P(px, py, "spring_water", 1 if py < 56 else (3 if px < 24 else 2))
    mc.HL(13, 58, 5, "spring_water", 5)
    mc.HL(22, 59, 5, "spring_water", 6)
    mc.HL(30, 58, 4, "spring_water", 5)

    sculpt_stone_34(mc, 29, 51, 10, 6, moss=True, seed=4)
    sculpt_stone_34(mc, 16, 53, 12, 7, moss=True, seed=9)
    sculpt_stone_34(mc, 34, 55, 10, 6, moss=True, seed=12)
    sculpt_stone_34(mc, 23, 57, 8, 4, moss=False, seed=15)

    # Back-right foliage shelf & background stilt roots
    sculpt_keyaki_lobe(mc, 34, 17, 10, 7, mat="oak_foliage", seed=17, tone_shift=-1, sun_crown=False, lower_skirt=True)
    draw_limb(mc, [(21, 41, 2.3), (27, 46, 1.9), (29, 53, 1.5)], mat="oak_bark", lit_bias=-1, seed=3)
    draw_limb(mc, [(23, 40, 2.5), (33, 44, 2.0), (39, 52, 1.7), (41, 58, 1.4)], mat="oak_bark", lit_bias=-1, seed=7)
    draw_limb(mc, [(19, 41, 2.2), (14, 46, 1.8), (12, 53, 1.5)], mat="oak_bark", lit_bias=-1, seed=11)

    # Asymmetric right-leaning alder trunk rising from left-shifted stilt hub + foreground spider-arch roots
    draw_limb(mc, [(20, 42, 4.1), (22, 34, 3.6), (25, 25, 3.1)], mat="oak_bark", seed=5)
    draw_limb(mc, [(21, 33, 2.6), (14, 26, 2.1), (10, 21, 1.7)], mat="oak_bark", seed=13)
    draw_limb(mc, [(24, 29, 2.5), (32, 24, 2.0), (37, 22, 1.6)], mat="oak_bark", lit_bias=-1, seed=19)
    draw_limb(mc, [(24, 26, 2.3), (19, 17, 1.8)], mat="oak_bark", seed=21)

    draw_limb(mc, [(18, 41, 2.8), (11, 45, 2.3), (8, 52, 1.9), (7, 59, 1.5)], mat="oak_bark", seed=23)
    draw_limb(mc, [(20, 42, 2.6), (19, 50, 2.1), (18, 57, 1.8), (18, 60, 1.5)], mat="oak_bark", seed=27)
    draw_limb(mc, [(23, 41, 2.6), (30, 48, 2.1), (32, 56, 1.8), (33, 60, 1.5)], mat="oak_bark", lit_bias=-1, seed=29)

    mc.R(19, 43, 4, 2, "oak_bark", 0)
    paint_tuft(mc, 19, 39, 5, 2, "moss_olive", 4, shape=2)
    paint_tuft(mc, 21, 38, 4, 2, "moss_olive", 5, shape=1)

    # Distinct left-peaked + cascading right waterside terrace crown
    sculpt_keyaki_lobe(mc, 36, 24, 9, 6, mat="oak_foliage", seed=31, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 11, 22, 8, 6, mat="oak_foliage", seed=37, sun_crown=True, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 24, 22, 10, 7, mat="oak_foliage", seed=41, sun_crown=True, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 31, 14, 10, 6, mat="oak_foliage", seed=47, sun_crown=True)
    sculpt_keyaki_lobe(mc, 12, 15, 9, 6, mat="oak_foliage", seed=53, sun_crown=True, accent_mat="lush_green", accent_tone=5)
    sculpt_keyaki_lobe(mc, 19, 10, 11, 6, mat="oak_foliage", seed=59, sun_crown=True, accent_mat="lush_green", accent_tone=6)

    for tx, ty, tw, th, tt in ((15, 6, 5, 3, 6), (21, 7, 5, 2, 5), (8, 12, 5, 3, 6), (15, 13, 5, 3, 5), (27, 11, 5, 2, 5)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", tt, shape=tx + ty)

    polish_canvas(mc, y_pinhole_max=36)
    mc.foot_shadow(6, 60, 36, h=2, mat="oak_foliage", t=0)
    return mc


def build_alder_roots_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Twin-stemmed multi-tiered gnarled waterside alder clasping a large right-center boulder."""
    mc = MaterialCanvas(48, 64, ramps)

    # Shallow stream margin & right-dominant mossy boulder cluster
    for py in range(53, 61):
        for px in range(8, 39):
            if ((px - 23.0) / 14.5) ** 2 + ((py - 57.0) / 4.0) ** 2 <= 1.0:
                mc.P(px, py, "spring_water", 1 if py < 56 else (3 if px < 23 else 2))
    mc.HL(12, 58, 4, "spring_water", 6)
    mc.HL(19, 59, 5, "spring_water", 5)
    mc.HL(29, 59, 4, "spring_water", 5)

    sculpt_stone_34(mc, 27, 51, 12, 7, moss=True, seed=6)
    sculpt_stone_34(mc, 14, 55, 10, 6, moss=True, seed=10)
    sculpt_stone_34(mc, 35, 56, 9, 5, moss=True, seed=14)

    # Back foliage & rear stilt legs
    sculpt_keyaki_lobe(mc, 23, 18, 9, 6, mat="oak_foliage", seed=19, tone_shift=-1, sun_crown=False, lower_skirt=True)
    draw_limb(mc, [(22, 41, 2.2), (17, 47, 1.8), (15, 53, 1.4)], mat="oak_bark", lit_bias=-1, seed=4)
    draw_limb(mc, [(27, 41, 2.4), (34, 46, 2.0), (39, 53, 1.6), (40, 58, 1.4)], mat="oak_bark", lit_bias=-1, seed=8)

    # Low bifurcated collar splitting immediately into TWO ascending trunks (left sunlit stem + taller right stem)
    draw_limb(mc, [(24, 42, 4.3), (24, 38, 3.9)], mat="oak_bark", seed=6)
    draw_limb(mc, [(22, 39, 3.0), (18, 31, 2.6), (14, 24, 2.2)], mat="oak_bark", seed=12)
    draw_limb(mc, [(26, 39, 3.1), (28, 30, 2.7), (29, 20, 2.3)], mat="oak_bark", lit_bias=-1, seed=16)
    draw_limb(mc, [(28, 29, 2.2), (35, 24, 1.8)], mat="oak_bark", lit_bias=-1, seed=18)

    # Tangled 4-leg foreground stilt basket over the right-center boulder
    draw_limb(mc, [(21, 41, 2.7), (13, 45, 2.2), (9, 52, 1.8), (8, 59, 1.5)], mat="oak_bark", seed=20)
    draw_limb(mc, [(23, 42, 2.5), (20, 49, 2.1), (20, 56, 1.8), (19, 60, 1.5)], mat="oak_bark", seed=22)
    draw_limb(mc, [(25, 42, 2.5), (28, 49, 2.0), (28, 57, 1.7), (29, 60, 1.5)], mat="oak_bark", lit_bias=-1, seed=24)
    draw_limb(mc, [(27, 41, 2.5), (33, 48, 2.0), (36, 55, 1.7), (37, 60, 1.4)], mat="oak_bark", lit_bias=-1, seed=26)

    paint_tuft(mc, 24, 40, 6, 3, "moss_olive", 4, shape=3)
    paint_tuft(mc, 23, 39, 4, 2, "moss_olive", 5, shape=0)

    # Multi-tiered twin-crown silhouette (high right-center peak + lower sunlit left terrace)
    sculpt_keyaki_lobe(mc, 36, 23, 9, 6, mat="oak_foliage", seed=33, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 12, 24, 9, 6, mat="oak_foliage", seed=39, sun_crown=True, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 13, 17, 9, 6, mat="oak_foliage", seed=43, sun_crown=True, accent_mat="lush_green", accent_tone=6)
    sculpt_keyaki_lobe(mc, 33, 15, 9, 6, mat="oak_foliage", seed=51, sun_crown=True)
    sculpt_keyaki_lobe(mc, 23, 21, 9, 6, mat="oak_foliage", seed=57, sun_crown=True, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 27, 10, 11, 6, mat="oak_foliage", seed=63, sun_crown=True, accent_mat="lush_green", accent_tone=6)

    for tx, ty, tw, th, tt in ((23, 6, 5, 3, 6), (29, 7, 5, 2, 5), (9, 13, 5, 3, 6), (15, 14, 5, 2, 5), (19, 18, 5, 2, 5)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", tt, shape=tx + 2)

    polish_canvas(mc, y_pinhole_max=35)
    mc.foot_shadow(7, 60, 34, h=2, mat="oak_foliage", t=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 2. bd-eco-tree-olive-gnarled (-v2, -v3) — 48x48 (3x3)
# ═══════════════════════════════════════════════════════════════════════════


def build_olive_gnarled_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Wind-swept coastal olive sweeping S-rightward with split plateau canopy & limestone stone."""
    mc = MaterialCanvas(48, 48, ramps)
    sculpt_keyaki_lobe(mc, 24, 17, 8, 5, mat="moss_olive", seed=11, tone_shift=-1, crevice_top=False, sun_crown=False, lower_skirt=True)

    # Weathered coastal Roman limestone block nestled beside right root flare
    sculpt_stone_34(mc, 34, 41, 8, 5, mat="roman_marble", moss=True, seed=3)

    # Wind-bent S-curving pale olivewood trunk sweeping from left-center base up-right
    draw_limb(mc, [(24, 40, 2.5), (31, 43, 1.9), (38, 44, 1.4)], mat="birch_cream", tones=(2, 1, 1, 0), seed=5)
    draw_limb(mc, [(19, 42, 4.4), (22, 35, 3.9), (26, 28, 3.5)], mat="birch_cream", tones=(4, 3, 2, 0), seed=7)
    draw_limb(mc, [(23, 42, 3.8), (26, 35, 3.4), (28, 28, 3.0)], mat="birch_cream", tones=(3, 2, 1, 0), seed=9)
    for step in range(8):
        mc.R(21 + (step // 2), 32 + step, 2, 2, "birch_cream", 0 if step % 2 == 0 else 1)

    draw_limb(mc, [(17, 39, 3.1), (12, 43, 2.3), (8, 44, 1.6)], mat="birch_cream", tones=(4, 3, 2, 1), seed=11)
    draw_limb(mc, [(21, 41, 2.7), (24, 44, 2.0), (26, 45, 1.5)], mat="birch_cream", tones=(3, 2, 1, 0), seed=13)
    draw_limb(mc, [(21, 31, 2.8), (14, 25, 2.3), (9, 21, 1.8)], mat="birch_cream", tones=(4, 3, 2, 1), seed=15)
    draw_limb(mc, [(26, 27, 2.8), (27, 18, 2.3), (28, 13, 1.8)], mat="birch_cream", tones=(4, 3, 1, 0), seed=17)
    draw_limb(mc, [(28, 28, 2.7), (35, 23, 2.2), (39, 19, 1.8)], mat="birch_cream", tones=(3, 2, 1, 0), seed=19)

    paint_tuft(mc, 13, 42, 5, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 28, 43, 4, 2, "moss_olive", 3, shape=2)

    # Bifurcated flat-topped Mediterranean canopy: lower left sunlit cloud + taller right-center plateau
    sculpt_keyaki_lobe(mc, 11, 20, 8, 5, mat="moss_olive", seed=29, sun_crown=True, lower_skirt=True, accent_mat="pine_teal", accent_tone=6)
    sculpt_keyaki_lobe(mc, 15, 16, 8, 5, mat="moss_olive", seed=37, sun_crown=True, accent_mat="pine_teal", accent_tone=6)
    sculpt_keyaki_lobe(mc, 38, 20, 8, 5, mat="moss_olive", seed=43, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 34, 14, 9, 5, mat="moss_olive", seed=51, sun_crown=True, accent_mat="pine_teal", accent_tone=6)
    sculpt_keyaki_lobe(mc, 26, 10, 11, 5, mat="moss_olive", seed=59, sun_crown=True, accent_mat="pine_teal", accent_tone=6)

    for tx, ty, mat_t, tt in ((21, 7, "pine_teal", 6), (28, 7, "moss_olive", 5), (10, 13, "pine_teal", 6), (33, 11, "moss_olive", 5)):
        paint_tuft(mc, tx, ty, 5, 2, mat_t, tt, shape=tx)

    for ox, oy in ((9, 21), (16, 19), (25, 14), (33, 17), (39, 21)):
        mc.R(ox, oy, 2, 2, "terracotta", 0)
        mc.P(ox, oy, "terracotta", 1)

    polish_canvas(mc, y_pinhole_max=43)
    mc.foot_shadow(8, 44, 31, h=2, mat="moss_olive", t=0)
    mc.foot_shadow(15, 45, 17, h=2, mat="moss_olive", t=0)
    return mc


def build_olive_gnarled_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Squat broad-boled 3-bough ancient veteran olive with compact 3-tier silver-sage cloud pads."""
    mc = MaterialCanvas(48, 48, ramps)
    sculpt_keyaki_lobe(mc, 27, 17, 9, 5, mat="moss_olive", seed=13, tone_shift=-1, crevice_top=False, sun_crown=False, lower_skirt=True)

    # Extra-thick squat gnarled dual-cord bole splitting low into 3 spreading boughs
    draw_limb(mc, [(28, 39, 2.7), (34, 42, 2.1), (39, 43, 1.5)], mat="birch_cream", tones=(2, 1, 1, 0), seed=3)
    draw_limb(mc, [(26, 42, 4.5), (25, 35, 4.1), (26, 30, 3.6)], mat="birch_cream", tones=(3, 2, 1, 0), seed=8)
    draw_limb(mc, [(20, 42, 4.6), (20, 35, 4.1), (19, 30, 3.6)], mat="birch_cream", tones=(4, 3, 2, 0), seed=4)
    # Deep twisted bark clefts along squat veteran bole
    for step in range(8):
        mc.R(23 - (step // 3), 33 + step, 2, 2, "birch_cream", 0 if step % 2 == 0 else 1)

    draw_limb(mc, [(18, 39, 3.2), (12, 43, 2.4), (8, 44, 1.6)], mat="birch_cream", tones=(4, 3, 2, 1), seed=2)
    draw_limb(mc, [(23, 41, 2.9), (22, 44, 2.1), (20, 45, 1.5)], mat="birch_cream", tones=(4, 3, 2, 0), seed=6)
    draw_limb(mc, [(19, 30, 2.9), (12, 25, 2.4), (8, 21, 1.8)], mat="birch_cream", tones=(4, 3, 2, 1), seed=10)
    draw_limb(mc, [(22, 29, 2.8), (19, 20, 2.3), (17, 13, 1.8)], mat="birch_cream", tones=(4, 3, 1, 0), seed=12)
    draw_limb(mc, [(26, 30, 2.8), (33, 24, 2.3), (39, 20, 1.8)], mat="birch_cream", tones=(3, 2, 1, 0), seed=14)

    paint_tuft(mc, 14, 42, 6, 2, "moss_olive", 4, shape=0)
    paint_tuft(mc, 13, 41, 4, 2, "moss_olive", 5, shape=1)
    paint_tuft(mc, 32, 42, 5, 2, "moss_olive", 2, shape=2)

    # Compact 3-tier bonsai-like cloud crown (high upper-left peak + mid-right shelf + wide lower pads)
    sculpt_keyaki_lobe(mc, 38, 21, 8, 5, mat="moss_olive", seed=23, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 10, 21, 8, 5, mat="moss_olive", seed=31, sun_crown=True, lower_skirt=True, accent_mat="pine_teal", accent_tone=6)
    sculpt_keyaki_lobe(mc, 24, 21, 9, 5, mat="moss_olive", seed=39, sun_crown=True, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 33, 13, 9, 5, mat="moss_olive", seed=47, sun_crown=True, accent_mat="pine_teal", accent_tone=6)
    sculpt_keyaki_lobe(mc, 18, 9, 10, 5, mat="moss_olive", seed=61, sun_crown=True, accent_mat="pine_teal", accent_tone=6)

    for tx, ty, mat_t, tt in ((14, 6, "pine_teal", 6), (20, 6, "moss_olive", 5), (30, 10, "pine_teal", 6), (7, 18, "moss_olive", 5)):
        paint_tuft(mc, tx, ty, 5, 2, mat_t, tt, shape=tx + 1)

    for ox, oy in ((10, 23), (21, 22), (16, 13), (31, 15), (37, 22)):
        mc.R(ox, oy, 2, 2, "terracotta", 0)
        mc.P(ox, oy, "terracotta", 1)

    polish_canvas(mc, y_pinhole_max=43)
    mc.foot_shadow(8, 44, 32, h=2, mat="moss_olive", t=0)
    mc.foot_shadow(15, 45, 18, h=2, mat="moss_olive", t=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 3. bd-eco-tree-apple-wild (-v2, -v3) — 48x48 (3x3)
# ═══════════════════════════════════════════════════════════════════════════


def build_apple_wild_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Crooked orchard-wild apple leaning left with heavy fruit-laden lower-left bough & 3 fallen apples."""
    mc = MaterialCanvas(48, 48, ramps)
    sculpt_keyaki_lobe(mc, 24, 18, 11, 7, mat="lush_green", seed=11, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # Crooked trunk rooted slightly right-of-center leaning left before forking asymmetrically
    draw_limb(mc, [(27, 40, 2.3), (33, 43, 1.8), (37, 44, 1.4)], mat="oak_bark", lit_bias=-1, seed=4)
    draw_limb(mc, [(26, 43, 3.8), (24, 36, 3.3), (22, 29, 2.9)], mat="oak_bark", seed=8)
    draw_limb(mc, [(23, 40, 2.6), (17, 43, 2.0), (12, 44, 1.4)], mat="oak_bark", seed=12)
    draw_limb(mc, [(21, 31, 2.5), (14, 26, 2.0), (9, 23, 1.6)], mat="oak_bark", seed=14)
    draw_limb(mc, [(24, 29, 2.3), (32, 23, 1.9), (37, 19, 1.5)], mat="oak_bark", lit_bias=-1, seed=16)

    pad(mc, 8, 41, 8, 3, "lush_green", 3, notch=3)
    pad(mc, 9, 40, 5, 2, "lush_green", 5, notch=1)
    pad(mc, 17, 42, 6, 3, "oak_foliage", 3, notch=2)
    pad(mc, 29, 42, 9, 3, "oak_foliage", 2, notch=3)
    pad(mc, 32, 41, 6, 2, "lush_green", 4, notch=2)

    # Asymmetric crown: drooping fruit-heavy left lobe + higher right-center summit
    sculpt_keyaki_lobe(mc, 36, 19, 9, 6, mat="lush_green", seed=21, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 11, 23, 9, 7, mat="lush_green", seed=27, sun_crown=True, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 24, 23, 10, 6, mat="lush_green", seed=33, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 16, 13, 10, 7, mat="lush_green", seed=39, sun_crown=True)
    sculpt_keyaki_lobe(mc, 33, 13, 9, 6, mat="lush_green", seed=45, sun_crown=True)
    sculpt_keyaki_lobe(mc, 26, 8, 10, 6, mat="lush_green", seed=53, sun_crown=True)

    mc.R(18, 26, 2, 2, "oak_bark", 2)
    mc.R(28, 25, 2, 2, "oak_bark", 1)
    polish_canvas(mc, y_pinhole_max=40)

    apples = (
        (23, 6, False), (13, 11, False), (30, 11, False),
        (7, 20, False), (18, 17, False), (36, 17, True),
        (13, 26, True), (24, 23, True), (32, 21, True),
    )
    for ax, ay, sh in apples:
        mc.R(ax + 1, ay - 1, 2, 1, "lush_green", 2 if sh else 3)
        draw_apple(mc, ax, ay, shaded=sh)

    draw_apple(mc, 9, 41, shaded=False)
    draw_apple(mc, 18, 42, shaded=False)
    draw_apple(mc, 33, 42, shaded=True)
    mc.foot_shadow(8, 44, 31, h=2, mat="oak_foliage", t=0)
    return mc


def build_apple_wild_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Low-forked twin-crown wild orchard apple with open-center V-boughs & shifted fruit clusters."""
    mc = MaterialCanvas(48, 48, ramps)
    sculpt_keyaki_lobe(mc, 24, 19, 10, 6, mat="oak_foliage", seed=9, tone_shift=0, sun_crown=False, lower_skirt=True)

    # Squat sturdy trunk dividing low into wide open-center twin orchard limbs
    draw_limb(mc, [(24, 40, 2.3), (31, 43, 1.8), (36, 44, 1.4)], mat="oak_bark", lit_bias=-1, seed=5)
    draw_limb(mc, [(22, 43, 3.9), (23, 36, 3.5)], mat="oak_bark", seed=7)
    draw_limb(mc, [(20, 40, 2.6), (15, 43, 2.0), (10, 44, 1.4)], mat="oak_bark", seed=11)
    draw_limb(mc, [(21, 35, 2.7), (15, 28, 2.2), (11, 21, 1.7)], mat="oak_bark", seed=13)
    draw_limb(mc, [(24, 35, 2.6), (31, 28, 2.1), (36, 21, 1.7)], mat="oak_bark", lit_bias=-1, seed=17)
    draw_limb(mc, [(23, 34, 2.2), (24, 24, 1.8)], mat="oak_bark", seed=19)

    pad(mc, 10, 42, 7, 3, "oak_foliage", 3, notch=3)
    pad(mc, 13, 41, 6, 2, "lush_green", 5, notch=1)
    pad(mc, 27, 42, 7, 3, "oak_foliage", 2, notch=2)
    pad(mc, 31, 41, 7, 3, "lush_green", 3, notch=3)
    pad(mc, 33, 40, 5, 2, "lush_green", 5, notch=2)

    # Twin-peaked multi-tiered orchard crown
    sculpt_keyaki_lobe(mc, 36, 22, 9, 6, mat="lush_green", seed=25, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 12, 22, 9, 6, mat="lush_green", seed=31, sun_crown=True, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 24, 24, 9, 5, mat="lush_green", seed=35, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_keyaki_lobe(mc, 31, 11, 9, 6, mat="lush_green", seed=43, sun_crown=True)
    sculpt_keyaki_lobe(mc, 16, 10, 10, 6, mat="lush_green", seed=49, sun_crown=True)
    sculpt_keyaki_lobe(mc, 24, 14, 9, 6, mat="lush_green", seed=57, sun_crown=True)

    polish_canvas(mc, y_pinhole_max=40)

    apples = (
        (13, 8, False), (29, 9, False), (21, 13, False),
        (8, 19, False), (35, 16, False), (16, 22, True),
        (26, 22, True), (37, 23, True),
    )
    for ax, ay, sh in apples:
        mc.R(ax + 1, ay - 1, 2, 1, "lush_green", 2 if sh else 3)
        draw_apple(mc, ax, ay, shaded=sh)

    draw_apple(mc, 14, 41, shaded=False)
    draw_apple(mc, 34, 41, shaded=True)
    mc.foot_shadow(9, 44, 29, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-tree-alder-roots-v2", "bd_eco_b40/pieces/bd-eco-tree-alder-roots.png", build_alder_roots_v2),
        ("bd-eco-tree-alder-roots-v3", "bd_eco_b40/pieces/bd-eco-tree-alder-roots.png", build_alder_roots_v3),
        ("bd-eco-tree-olive-gnarled-v2", "bd_eco_b41/pieces/bd-eco-tree-olive-gnarled.png", build_olive_gnarled_v2),
        ("bd-eco-tree-olive-gnarled-v3", "bd_eco_b41/pieces/bd-eco-tree-olive-gnarled.png", build_olive_gnarled_v3),
        ("bd-eco-tree-apple-wild-v2", "bd_eco_b39/pieces/bd-eco-tree-apple-wild.png", build_apple_wild_v2),
        ("bd-eco-tree-apple-wild-v3", "bd_eco_b39/pieces/bd-eco-tree-apple-wild.png", build_apple_wild_v3),
    ]
    for sprite_id, base_rel, builder in targets:
        out_path = OUT_DIR / f"{sprite_id}.png"
        mc = builder(ramps)
        save_variant_with_cell_mask(mc, base_rel, out_path)
        print(f"Wrote {out_path} ({mc.w}x{mc.h})")


if __name__ == "__main__":
    main()
