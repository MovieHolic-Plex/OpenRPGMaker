#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 craft generator for Beodeul Great Forest variant batch bd_eco_b104 (6 sprites).

Generates genuinely distinct sibling individual variants (-v2 & -v3) for:
  1. bd-eco-bush-azalea-pink    (base: bd_eco_b79/pieces/bd-eco-bush-azalea-pink.png)
  2. bd-eco-bush-hydrangea-blue (base: bd_eco_b80/pieces/bd-eco-bush-hydrangea-blue.png)
  3. bd-eco-bush-camellia-red   (base: bd_eco_b80/pieces/bd-eco-bush-camellia-red.png)

Craft invariants:
  - 45-deg top-left sunlight preserved on every variant (ZERO horizontal mirroring!)
  - Multi-lobe jagged stepped 2-5px leaf-tuft silhouettes + chunky 3-5px blossom clusters
  - ZERO smooth blob()/fillEllipse domes, ZERO #000000, ZERO semi-transparent alpha, ZERO 1px noise
  - Strict fitsWhereBaseFits 16x16 cell-mask enforcement against each basePng via PIL.Image
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_ROOT / "bd_eco_b104/pieces"


def enforce_base_cell_mask(img: Image.Image, base_png_path: Path) -> Image.Image:
    """Clear any 16x16 cell where basePng has alpha.max() == 0 so fitsWhereBaseFits passes 100%."""
    with Image.open(base_png_path) as base_raw:
        base = base_raw.convert("RGBA")
    if img.size != base.size:
        raise ValueError(f"Variant size {img.size} != basePng size {base.size} ({base_png_path})")
    out = img.convert("RGBA")
    bw, bh = base.size
    b_px = base.load()
    o_px = out.load()
    for ry in range(bh // 16):
        for rx in range(bw // 16):
            cell_has_opaque = False
            for dy in range(16):
                for dx in range(16):
                    if b_px[rx * 16 + dx, ry * 16 + dy][3] > 0:
                        cell_has_opaque = True
                        break
                if cell_has_opaque:
                    break
            if not cell_has_opaque:
                for dy in range(16):
                    for dx in range(16):
                        o_px[rx * 16 + dx, ry * 16 + dy] = (0, 0, 0, 0)
    return out


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a crisp 2-6px stepped leaf/petal tuft shelf with corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 2:
                if (notch & 1) and dx == 0 and dy == 0:
                    continue
                if (notch & 2) and dx == w - 1 and dy == 0:
                    continue
                if h >= 3 and (notch & 4) and dx == 0 and dy == h - 1:
                    continue
                if h >= 3 and (notch & 8) and dx == w - 1 and dy == h - 1:
                    continue
            c.P(x + dx, y + dy, mat, t)


def paint_tuft(
    mc: MaterialCanvas, x0: int, y0: int, w: int, h: int,
    mat: str, hi: int, mid: int, lo: int, *, nip: int = 0,
) -> None:
    """Paint a corner-nipped 2-6px stepped 3D tuft (sunlit top-left, shaded bottom-right)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 3:
                if (dy == 0 and dx == w - 1) or (dy == h - 1 and dx in (0, w - 1)):
                    continue
                if dy == 0 and dx == 0 and nip % 2 == 1:
                    continue
            elif w >= 4 and h == 2 and dy == 1 and dx == w - 1:
                continue
            t = hi if ((dy == 0 and dx < w - 1) or (dx == 0 and dy < h - 1)) else (
                lo if (dy == h - 1 or (dx == w - 1 and dy > 0)) else mid
            )
            mc.P(x0 + dx, y0 + dy, mat, t)


def sculpt_foliage_mound(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    tone_shift: int = 0,
    max_cap: int | None = None,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt a jagged stepped 3/4 woodland shrub lobe from overlapping 2-5px leaf-tuft shelves."""
    hi = (c.ramp_len(mat) - 1) if max_cap is None else min(c.ramp_len(mat) - 1, max_cap)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 2),
        (-1, 0, rx * 2 - 4, ry * 2),
        (-rx // 2, -ry // 2 + 1, max(4, rx), max(3, ry)),
        (rx // 2 - 1, -ry // 2 + 1, max(4, rx - 1), max(3, ry)),
        (-rx // 2 + 1, ry // 2 - 1, max(4, rx), max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, (seed % 2) - 1, 4, max(3, ry - 1)),
        (rx - 1, 1 - (seed % 2), 4, max(3, ry - 1)),
        (-2 + (seed % 3), -ry + 1, max(4, rx - 1), 3),
        (1 - (seed % 2), ry - 1, max(4, rx - 1), 3),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        wb, hb = max(3, bw), max(3, bh)
        bx, by = cx + ox + jx - wb // 2, cy + oy - hb // 2
        for dy in range(hb):
            for dx in range(wb):
                if (dy in (0, hb - 1)) and (dx in (0, wb - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 2:
                    pts.add((px, py))

    for px, py in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 2) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("oak_foliage", "lush_green", "pine_teal", "moss_olive", "cherry_pink"):
                c.P(px, py - 1, g[0], max(0, g[1] - 1))

    for px, py in pts:
        qx, qy = (px // 2) * 2 + 1, (py // 2) * 2 + 1
        nx = (qx - cx) / max(1.0, float(rx))
        ny = (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.18
        score = -0.58 * nx - 0.80 * ny + shelf
        if score > 0.50:
            base = hi if sun_crown else max(1, hi - 1)
        elif score > 0.14:
            base = max(1, hi - 1)
        elif score > -0.24:
            base = max(1, hi - 2)
        elif score > -0.60:
            base = max(1, hi - 3)
        else:
            base = max(0, hi - 4)
        _, ct = tex_cluster(px, py, mat, base + tone_shift, s=seed + 17, scale=2, amt=0.25)
        tone = max(1, min(hi, ct))

        is_bot = (px, py + 1) not in pts
        is_rt = (px + 1, py) not in pts
        is_top = (px, py - 1) not in pts
        is_lf = (px - 1, py) not in pts
        if (is_top or is_lf) and nx <= 0.30 and ny <= 0.24:
            tone = max(tone, max(2, hi - 1) if sun_crown else max(1, hi - 2))
        elif lower_skirt and is_bot and ny > 0.25:
            tone = 0 if ny > 0.52 else min(tone, 1)
        elif is_rt and nx > 0.45 and ny > 0.0:
            tone = 0 if (lower_skirt and ny > 0.30) else min(tone, 1)
        elif is_bot and ny > 0.40:
            tone = min(tone, 1 if (((px + seed) // 3) % 2 == 0 or nx > 0.20) else 2)
        c.P(px, py, mat, tone)

    tufts = [
        (-rx // 2, -ry // 2, 4, 2, min(hi, hi + tone_shift) if sun_crown else max(2, hi - 1 + tone_shift)),
        (0, -ry // 2, 4, 2, max(2, hi - 1 + tone_shift)),
        (-rx // 2 - 1, 0, 4, 2, max(2, hi - 1 + tone_shift)),
        (1, -1, 4, 2, max(1, hi - 2 + tone_shift)),
        (rx // 2 - 2, 1, 4, 2, max(1, hi - 3 + tone_shift)),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 1, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))


def polish_canvas(c: MaterialCanvas, pinhole_max_y: int) -> None:
    """Close accidental 1px interior pinholes and absorb isolated 1px single-tone confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(c.h - 1, pinhole_max_y)):
            for x in range(1, c.w - 1):
                if not c.on(x, y):
                    valid = [
                        g
                        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                        if (g := c.get(x + ox, y + oy)) is not None
                    ]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                ortho = [
                    g
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if (g := c.get(x + ox, y + oy)) is not None
                ]
                if not ortho:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [
                    g
                    for ox in (-1, 0, 1)
                    for oy in (-1, 0, 1)
                    if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None
                ]
                if not any(g == cur for g in nbs) and len(ortho) >= 3:
                    best = max(set(ortho), key=ortho.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


# ═════════════════════════════════════════════════════════════════════════════
# 1. Pink Mountain Azalea Variants (-v2 & -v3)
# ═════════════════════════════════════════════════════════════════════════════
def paint_azalea_drift(mc: MaterialCanvas, x0: int, y0: int, w: int, h: int, lvl: int, nip: int = 0) -> None:
    """Paint an organic stepped multi-petal pink azalea blossom drift (top-left lit)."""
    hi, mid, lo, deep = (5, 4, 3, 2) if lvl >= 2 else ((4, 3, 2, 1) if lvl == 1 else (3, 2, 1, 0))
    paint_tuft(mc, x0, y0, w, h, "cherry_pink", hi, mid, lo, nip=nip)
    if w >= 5:
        paint_tuft(mc, x0 + 1, y0 - 1, w - 2, max(2, h - 1), "cherry_pink", hi, mid, lo, nip=nip + 1)
        mc.HL(x0 + 1, y0 + h - 1, w - 2, "cherry_pink", deep)


def build_azalea_pink_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Opposite upper-right crown peak (cx=18, cy=8) + low cascading left apron & mossy stone collar."""
    mc = MaterialCanvas(32, 32, ramps)

    # Grounded shadow + off-center left woody Y-fork & right mossy forest stone
    mc.HL(4, 28, 23, "oak_foliage", 0)
    mc.HL(6, 29, 19, "oak_foliage", 0)
    mc.HL(9, 30, 12, "oak_foliage", 0)
    for dy, (lx, w) in enumerate([(10, 4), (11, 4), (11, 5), (10, 6), (9, 7)]):
        y = 24 + dy
        mc.P(lx, y, "oak_bark", 3)
        mc.HL(lx + 1, y, max(1, w - 2), "oak_bark", 2 if dy < 3 else 1)
        mc.P(lx + w - 1, y, "oak_bark", 0)
    # Mossy cushion left + dark shaded under-skirt bridge + mossy root collar right
    mc.R(14, 25, 6, 3, "oak_foliage", 0)
    mc.R(7, 25, 4, 3, "oak_foliage", 1)
    paint_tuft(mc, 4, 26, 5, 3, "moss_olive", 4, 3, 1, nip=1)
    paint_tuft(mc, 19, 25, 6, 4, "moss_olive", 4, 2, 1, nip=0)

    # Opposite silhouette asymmetry: high upper-right spire lobe, sweeping low front-left bough
    sculpt_foliage_mound(mc, 19, 9, 7, 5, mat="lush_green", seed=17, max_cap=5, sun_crown=True)
    sculpt_foliage_mound(mc, 11, 12, 6, 5, mat="lush_green", seed=29, max_cap=6, sun_crown=True)
    sculpt_foliage_mound(mc, 24, 15, 6, 5, mat="lush_green", seed=41, tone_shift=-1, max_cap=4, sun_crown=False)
    sculpt_foliage_mound(mc, 7, 18, 6, 6, mat="lush_green", seed=53, max_cap=6, sun_crown=True, lower_skirt=True)
    sculpt_foliage_mound(mc, 16, 17, 7, 6, mat="lush_green", seed=67, max_cap=5, sun_crown=True)
    sculpt_foliage_mound(mc, 22, 22, 6, 5, mat="lush_green", seed=79, tone_shift=-1, max_cap=4, sun_crown=False, lower_skirt=True)
    sculpt_foliage_mound(mc, 12, 22, 6, 5, mat="lush_green", seed=91, max_cap=5, sun_crown=True, lower_skirt=True)

    # Redistributed stepped cherry_pink azalea blossom drifts (top-left sunlit!)
    for x0, y0, w, h, lvl, nip in [
        (14, 5, 7, 4, 2, 0),   # high upper-right sunlit crown blossom drift
        (7, 9, 6, 4, 2, 1),    # mid-upper left shoulder drift
        (21, 10, 6, 3, 1, 0),  # upper-right flank cluster
        (2, 15, 6, 4, 2, 0),   # sweeping low-left sunlit cascade
        (11, 14, 7, 4, 2, 1),  # center-left hero shelf
        (19, 15, 6, 4, 1, 0),  # mid-right rose shelf
        (6, 21, 6, 3, 1, 1),   # lower-left skirt bloom
        (14, 20, 6, 3, 1, 0),  # lower-center overhang bloom
        (21, 20, 5, 4, 0, 1),  # deep-shaded lower-right plum-pink cluster
    ]:
        paint_azalea_drift(mc, x0, y0, w, h, lvl, nip=nip)

    for lx, ly, hi, mid, lo in [
        (12, 8, 6, 5, 3), (7, 13, 6, 5, 3), (17, 12, 5, 4, 2),
        (10, 18, 5, 4, 2), (18, 22, 3, 2, 1),
    ]:
        paint_tuft(mc, lx, ly, 4, 2, "lush_green", hi, mid, lo, nip=lx % 2)
    mc.HL(5, 28, 2, "cherry_pink", 4)
    mc.HL(17, 28, 3, "cherry_pink", 3)

    polish_canvas(mc, pinhole_max_y=27)
    return mc


def build_azalea_pink_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Gnarled twin-stemmed multi-tiered mountain azalea with high center spire & wide twin skirts."""
    mc = MaterialCanvas(32, 32, ramps)

    mc.HL(4, 28, 24, "oak_foliage", 0)
    mc.HL(7, 29, 18, "oak_foliage", 0)
    mc.HL(10, 30, 12, "oak_foliage", 0)

    # Twin splayed gnarled woody stems separated by a mossy hollow
    for dy, (lx, rx_stem) in enumerate([(10, 18), (10, 19), (9, 19), (9, 20)]):
        y = 25 + dy
        mc.HL(lx, y, 3, "oak_bark", 3 if dy < 2 else 2)
        mc.P(lx + 2, y, "oak_bark", 0)
        mc.HL(rx_stem, y, 3, "oak_bark", 2 if dy < 2 else 1)
        mc.P(rx_stem + 2, y, "oak_bark", 0)
    paint_tuft(mc, 13, 26, 5, 3, "moss_olive", 4, 3, 1, nip=0)
    paint_tuft(mc, 4, 26, 5, 3, "moss_olive", 4, 2, 1, nip=1)

    # Distinct 3-tier pagoda/mountain-cushion lobe geometry (central spire + wide mid wings + low double apron)
    sculpt_foliage_mound(mc, 15, 8, 6, 5, mat="lush_green", seed=13, max_cap=6, sun_crown=True)
    sculpt_foliage_mound(mc, 8, 14, 6, 5, mat="lush_green", seed=25, max_cap=6, sun_crown=True)
    sculpt_foliage_mound(mc, 23, 14, 6, 5, mat="lush_green", seed=39, tone_shift=-1, max_cap=4, sun_crown=False)
    sculpt_foliage_mound(mc, 15, 15, 7, 5, mat="lush_green", seed=51, max_cap=5, sun_crown=True)
    sculpt_foliage_mound(mc, 7, 21, 6, 5, mat="lush_green", seed=63, max_cap=5, sun_crown=True, lower_skirt=True)
    sculpt_foliage_mound(mc, 24, 21, 6, 5, mat="lush_green", seed=77, tone_shift=-1, max_cap=4, sun_crown=False, lower_skirt=True)
    sculpt_foliage_mound(mc, 16, 22, 6, 5, mat="lush_green", seed=85, max_cap=4, sun_crown=True, lower_skirt=True)

    # Tiered blossom bands with distinct rhythm from base & v2
    for x0, y0, w, h, lvl, nip in [
        (11, 4, 7, 4, 2, 1),   # central crown peak bloom cap
        (4, 11, 6, 4, 2, 0),   # upper-left wing drift
        (14, 11, 6, 3, 2, 0),  # upper-center tier shelf
        (21, 11, 6, 4, 1, 1),  # upper-right wing cluster
        (8, 17, 7, 4, 2, 1),   # mid-left wide blossom shelf
        (17, 16, 6, 4, 1, 0),  # mid-right rose cluster
        (3, 21, 5, 3, 1, 0),   # far-left low skirt bloom
        (13, 22, 6, 3, 1, 1),  # center-front low bloom bridge
        (22, 21, 6, 4, 0, 0),  # far-right shaded low skirt cluster
    ]:
        paint_azalea_drift(mc, x0, y0, w, h, lvl, nip=nip)

    for lx, ly, hi, mid, lo in [
        (9, 8, 6, 5, 3), (18, 8, 5, 4, 2), (11, 14, 6, 4, 3),
        (6, 16, 5, 4, 2), (20, 19, 4, 3, 1),
    ]:
        paint_tuft(mc, lx, ly, 4, 2, "lush_green", hi, mid, lo, nip=(lx + ly) % 2)
    mc.HL(14, 28, 3, "cherry_pink", 4)
    mc.HL(23, 28, 2, "cherry_pink", 3)

    polish_canvas(mc, pinhole_max_y=27)
    return mc


# ═════════════════════════════════════════════════════════════════════════════
# 2. Blue Woodland Hydrangea Variants (-v2 & -v3)
# ═════════════════════════════════════════════════════════════════════════════
def paint_hydrangea_head(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    w: int,
    h: int,
    *,
    blue_bias: bool = True,
    sun: bool = True,
) -> None:
    """Sculpt a 3/4 domed wild hydrangea flower head from stepped 2-4px blue & violet floret tufts."""
    x0, y0 = cx - w // 2, cy - h // 2
    pad(c, x0 + 1, y0 + h - 1, max(3, w - 1), 2, "lush_green", 0 if cy > 16 else 1, notch=12)
    pad(c, x0 + 1, y0 + 1, w - 1, h - 1, "wisteria_violet", 1 if not sun else 2, notch=15)
    pad(c, x0, y0 + 1, w - 1, max(2, h - 2), "wisteria_violet", 3 if not sun else 4, notch=3)
    if blue_bias:
        pad(c, x0 + 1, y0, max(3, w - 2), max(2, h - 2), "spring_water", 4 if sun else 3, notch=3)
        if sun:
            c.R(x0 + 1, y0, max(2, w // 2), 2, "spring_water", 5)
            c.R(x0 + 1, y0, 2, 1, "spring_water", 6)
            c.R(x0 + w // 2, y0 + 1, 2, 2, "wisteria_violet", 5)
        else:
            c.R(x0 + 1, y0, 2, 2, "spring_water", 4)
            c.R(x0 + 3, y0 + 1, 2, 2, "wisteria_violet", 4)
    else:
        pad(c, x0 + 1, y0, max(3, w - 2), max(2, h - 2), "wisteria_violet", 5 if sun else 3, notch=3)
        if sun:
            c.R(x0 + 1, y0, max(2, w // 2), 2, "wisteria_violet", 6)
            c.R(x0, y0 + 1, 2, 2, "spring_water", 5)
        else:
            c.R(x0 + 1, y0 + 1, 2, 2, "wisteria_violet", 4)
    c.R(x0 + w - 3, y0 + h - 2, 2, 1, "wisteria_violet", 1)


def build_hydrangea_blue_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Asymmetrical right-crowned hydrangea shrub cascading down a wide sunlit left leaf apron."""
    c = MaterialCanvas(32, 32, ramps)

    # Opposite crown balance vs base: tall upper-right lobe + sweeping low-left broad-leaf cascade
    sculpt_foliage_mound(c, 19, 11, 7, 5, mat="lush_green", seed=17, max_cap=5, sun_crown=True)
    sculpt_foliage_mound(c, 10, 15, 7, 6, mat="lush_green", seed=23, max_cap=5, sun_crown=True)
    sculpt_foliage_mound(c, 23, 17, 7, 6, mat="lush_green", seed=31, tone_shift=-1, max_cap=4, sun_crown=False)
    sculpt_foliage_mound(c, 8, 22, 7, 6, mat="lush_green", seed=41, max_cap=5, sun_crown=True, lower_skirt=True)
    sculpt_foliage_mound(c, 22, 22, 7, 6, mat="lush_green", seed=53, tone_shift=-1, max_cap=4, sun_crown=False, lower_skirt=True)
    sculpt_foliage_mound(c, 15, 22, 8, 6, mat="lush_green", seed=61, max_cap=4, sun_crown=True, lower_skirt=True)

    # Serrated broad hydrangea leaf fans & shifted left-of-center woody stem peek
    pad(c, 2, 17, 5, 3, "lush_green", 5, notch=5)
    pad(c, 4, 25, 6, 3, "lush_green", 2, notch=5)
    pad(c, 13, 25, 7, 3, "lush_green", 2, notch=12)
    pad(c, 20, 25, 7, 3, "lush_green", 1, notch=10)
    c.R(11, 26, 2, 2, "oak_bark", 2)
    c.R(13, 26, 1, 2, "oak_bark", 0)

    # Seven redistributed round hydrangea flower heads in diagonal sweeping S-curve
    paint_hydrangea_head(c, 18, 8, 8, 5, blue_bias=True, sun=True)     # tall upper-right sunlit sky-blue crown panicle
    paint_hydrangea_head(c, 10, 11, 7, 5, blue_bias=False, sun=True)   # upper-left periwinkle-violet panicle
    paint_hydrangea_head(c, 24, 13, 6, 5, blue_bias=False, sun=False)  # upper-far-right shaded violet panicle
    paint_hydrangea_head(c, 7, 18, 7, 5, blue_bias=True, sun=True)     # sweeping lower-left sky-blue panicle
    paint_hydrangea_head(c, 15, 16, 7, 5, blue_bias=True, sun=True)    # central 3/4 hero sky-blue panicle
    paint_hydrangea_head(c, 23, 20, 6, 5, blue_bias=False, sun=False)  # lower-right deep violet panicle
    paint_hydrangea_head(c, 15, 23, 6, 4, blue_bias=False, sun=True)   # front-bottom nestled periwinkle panicle

    polish_canvas(c, pinhole_max_y=27)
    c.foot_shadow(4, 28, 23, h=2, mat="lush_green", t=0)
    c.foot_shadow(7, 29, 17, h=2, mat="lush_green", t=0)
    return c


def build_hydrangea_blue_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Compact multi-tiered woodland hydrangea with prominent central peak & twin side wings."""
    c = MaterialCanvas(32, 32, ramps)

    sculpt_foliage_mound(c, 15, 10, 7, 5, mat="lush_green", seed=11, max_cap=5, sun_crown=True)
    sculpt_foliage_mound(c, 8, 16, 6, 6, mat="lush_green", seed=21, max_cap=5, sun_crown=True)
    sculpt_foliage_mound(c, 23, 15, 6, 6, mat="lush_green", seed=33, tone_shift=-1, max_cap=4, sun_crown=False)
    sculpt_foliage_mound(c, 10, 22, 8, 6, mat="lush_green", seed=45, max_cap=5, sun_crown=True, lower_skirt=True)
    sculpt_foliage_mound(c, 21, 22, 8, 6, mat="lush_green", seed=57, tone_shift=-1, max_cap=4, sun_crown=False, lower_skirt=True)

    # Crisp sunlit serrated leaf shelves framing central & side flower heads + twin woody canes
    pad(c, 8, 9, 4, 2, "lush_green", 5, notch=1)
    pad(c, 3, 20, 5, 3, "lush_green", 4, notch=5)
    pad(c, 5, 25, 6, 3, "lush_green", 2, notch=5)
    pad(c, 18, 25, 8, 3, "lush_green", 1, notch=10)
    c.R(12, 26, 2, 2, "oak_bark", 2)
    c.R(14, 26, 1, 2, "oak_bark", 0)
    c.R(18, 26, 2, 2, "oak_bark", 1)

    # Six large, chunky tiered panicles (central spire + wide mid wings + twin foreground clusters)
    paint_hydrangea_head(c, 15, 8, 8, 5, blue_bias=True, sun=True)     # bold central crown sky-blue dome
    paint_hydrangea_head(c, 7, 14, 7, 5, blue_bias=True, sun=True)     # left wing vivid blue panicle
    paint_hydrangea_head(c, 23, 13, 7, 5, blue_bias=False, sun=True)   # right wing periwinkle-violet panicle
    paint_hydrangea_head(c, 15, 15, 6, 4, blue_bias=False, sun=True)   # mid-heart violet cluster
    paint_hydrangea_head(c, 10, 21, 7, 5, blue_bias=True, sun=True)    # lower-left foreground blue panicle
    paint_hydrangea_head(c, 20, 21, 7, 5, blue_bias=False, sun=False)  # lower-right shaded wisteria panicle

    polish_canvas(c, pinhole_max_y=27)
    c.foot_shadow(5, 28, 22, h=2, mat="lush_green", t=0)
    c.foot_shadow(8, 29, 16, h=2, mat="lush_green", t=0)
    return c


# ═════════════════════════════════════════════════════════════════════════════
# 3. Red Camellia Evergreen Bush Variants (-v2 & -v3)
# ═════════════════════════════════════════════════════════════════════════════
def paint_camellia_rosette(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    open_stamen: bool = True,
    sun: bool = True,
) -> None:
    """Sculpt a bold crimson 3/4 camellia flower rosette with layered petals & golden stamen core."""
    pad(c, x + 1, y + h - 1, max(2, w - 1), 2, "oak_foliage", 0, notch=12)
    pad(c, x + 1, y + 1, max(3, w - 1), max(3, h - 1), "maple_crimson", 1 if not sun else 2, notch=10)
    pad(c, x, y, max(3, w - 1), max(3, h - 1), "maple_crimson", 3 if sun else 2, notch=3)
    pad(c, x, y, max(2, w - 2), max(2, h - 2), "maple_crimson", 4 if sun else 3, notch=1)
    if sun:
        c.R(x + 1, y, 2, 1, "maple_crimson", 5)
        c.P(x, y + 1, "maple_crimson", 5)
    if open_stamen and w >= 5 and h >= 4:
        c.R(x + 2, y + 2, 2, 1, "ginkgo_gold", 5 if sun else 4)
        c.R(x + 2, y + 3, 2, 1, "maple_crimson", 2)


def build_camellia_red_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Asymmetric right-peaking glossy evergreen camellia bush with sweeping low-left bough."""
    c = MaterialCanvas(32, 32, ramps)

    # High upper-right evergreen crown + broad low-left spreading glossy bough
    sculpt_foliage_mound(c, 19, 9, 7, 5, mat="lush_green", seed=11, max_cap=4, sun_crown=True)
    sculpt_foliage_mound(c, 11, 13, 7, 6, mat="lush_green", seed=19, max_cap=4, sun_crown=True)
    sculpt_foliage_mound(c, 23, 15, 7, 6, mat="oak_foliage", seed=29, tone_shift=-1, max_cap=3, sun_crown=False)
    sculpt_foliage_mound(c, 7, 20, 6, 6, mat="lush_green", seed=37, max_cap=4, sun_crown=True, lower_skirt=True)
    sculpt_foliage_mound(c, 22, 22, 7, 6, mat="oak_foliage", seed=47, tone_shift=-1, max_cap=3, sun_crown=False, lower_skirt=True)
    sculpt_foliage_mound(c, 15, 22, 8, 6, mat="oak_foliage", seed=59, max_cap=4, sun_crown=True, lower_skirt=True)

    pad(c, 4, 25, 8, 3, "oak_foliage", 1, notch=5)
    pad(c, 18, 25, 8, 3, "oak_foliage", 0, notch=10)
    c.R(11, 26, 2, 2, "red_cedar", 3)
    c.R(13, 26, 2, 2, "red_cedar", 1)

    # Crisp glossy evergreen specular highlights on sunlit upper-left leaf plates
    for gx, gy, gw, gh in ((14, 5, 4, 2), (7, 9, 4, 2), (3, 16, 3, 2), (13, 19, 3, 2)):
        pad(c, gx, gy, gw, gh, "lush_green", 5, notch=1)

    # Seven redistributed bold crimson camellia blooms + fallen crimson petal pair on ground skirt
    paint_camellia_rosette(c, 16, 6, 6, 5, open_stamen=True, sun=True)    # high upper-right sunlit hero crown bloom
    paint_camellia_rosette(c, 8, 11, 5, 4, open_stamen=False, sun=True)   # upper-left half-open crimson bud
    paint_camellia_rosette(c, 22, 12, 5, 4, open_stamen=False, sun=False) # upper-far-right shaded bloom
    paint_camellia_rosette(c, 4, 18, 6, 5, open_stamen=True, sun=True)    # low-left sunlit sweeping rosette
    paint_camellia_rosette(c, 14, 14, 6, 5, open_stamen=True, sun=True)   # center-front open rosette
    paint_camellia_rosette(c, 21, 19, 5, 4, open_stamen=False, sun=False) # lower-right deep crimson bloom
    paint_camellia_rosette(c, 12, 21, 5, 4, open_stamen=True, sun=True)   # lower-center nestled open bloom
    c.R(6, 27, 2, 1, "maple_crimson", 4)

    polish_canvas(c, pinhole_max_y=27)
    c.foot_shadow(4, 28, 23, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(7, 29, 17, h=2, mat="oak_foliage", t=0)
    return c


def build_camellia_red_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Gnarled twin-crown dark evergreen camellia shrub with saddle notch & twin woody roots."""
    c = MaterialCanvas(32, 32, ramps)

    # Distinct twin-domed silhouette (sunlit upper-left crown + shaded upper-right dome with center saddle)
    sculpt_foliage_mound(c, 10, 10, 6, 5, mat="lush_green", seed=9, max_cap=4, sun_crown=True)
    sculpt_foliage_mound(c, 21, 11, 6, 5, mat="oak_foliage", seed=17, tone_shift=-1, max_cap=3, sun_crown=False)
    sculpt_foliage_mound(c, 7, 17, 6, 6, mat="lush_green", seed=27, max_cap=4, sun_crown=True)
    sculpt_foliage_mound(c, 24, 17, 6, 6, mat="oak_foliage", seed=35, tone_shift=-1, max_cap=3, sun_crown=False)
    sculpt_foliage_mound(c, 15, 17, 7, 6, mat="lush_green", seed=43, tone_shift=-1, max_cap=4, sun_crown=True)
    sculpt_foliage_mound(c, 10, 22, 7, 6, mat="oak_foliage", seed=51, max_cap=4, sun_crown=True, lower_skirt=True)
    sculpt_foliage_mound(c, 21, 22, 7, 6, mat="oak_foliage", seed=63, tone_shift=-1, max_cap=3, sun_crown=False, lower_skirt=True)

    pad(c, 5, 25, 8, 3, "oak_foliage", 1, notch=5)
    c.R(12, 25, 8, 3, "oak_foliage", 0)
    pad(c, 18, 25, 8, 3, "oak_foliage", 0, notch=10)
    c.R(11, 26, 2, 2, "red_cedar", 3)
    c.R(13, 26, 1, 2, "red_cedar", 1)
    c.R(18, 26, 2, 2, "red_cedar", 2)
    c.R(20, 26, 1, 2, "red_cedar", 0)

    for gx, gy, gw, gh in ((6, 6, 3, 2), (17, 7, 3, 2), (3, 13, 3, 2), (11, 19, 3, 2)):
        pad(c, gx, gy, gw, gh, "lush_green", 5, notch=1)

    # Six chunky crimson rosettes arranged across the twin domes & lower apron
    paint_camellia_rosette(c, 8, 7, 6, 5, open_stamen=True, sun=True)     # left dome open hero bloom
    paint_camellia_rosette(c, 19, 8, 5, 4, open_stamen=True, sun=True)    # right dome sunlit bloom
    paint_camellia_rosette(c, 13, 13, 6, 5, open_stamen=True, sun=True)   # central saddle open rosette
    paint_camellia_rosette(c, 4, 16, 5, 4, open_stamen=False, sun=True)   # far-left mid crimson bud
    paint_camellia_rosette(c, 22, 16, 6, 5, open_stamen=True, sun=False)  # right-flank shaded open bloom
    paint_camellia_rosette(c, 14, 21, 6, 4, open_stamen=False, sun=True)  # lower-front crimson cluster

    polish_canvas(c, pinhole_max_y=27)
    c.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(8, 29, 16, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-bush-azalea-pink-v2", build_azalea_pink_v2, "bd_eco_b79/pieces/bd-eco-bush-azalea-pink.png"),
        ("bd-eco-bush-azalea-pink-v3", build_azalea_pink_v3, "bd_eco_b79/pieces/bd-eco-bush-azalea-pink.png"),
        ("bd-eco-bush-hydrangea-blue-v2", build_hydrangea_blue_v2, "bd_eco_b80/pieces/bd-eco-bush-hydrangea-blue.png"),
        ("bd-eco-bush-hydrangea-blue-v3", build_hydrangea_blue_v3, "bd_eco_b80/pieces/bd-eco-bush-hydrangea-blue.png"),
        ("bd-eco-bush-camellia-red-v2", build_camellia_red_v2, "bd_eco_b80/pieces/bd-eco-bush-camellia-red.png"),
        ("bd-eco-bush-camellia-red-v3", build_camellia_red_v3, "bd_eco_b80/pieces/bd-eco-bush-camellia-red.png"),
    ]
    for sprite_id, builder, base_rel in targets:
        canvas = builder(ramps)
        masked = enforce_base_cell_mask(canvas.to_image(), ECO_ROOT / base_rel)
        out_path = OUT_DIR / f"{sprite_id}.png"
        masked.save(out_path)
        print(f"Wrote {out_path} ({masked.width}x{masked.height})")


if __name__ == "__main__":
    main()
