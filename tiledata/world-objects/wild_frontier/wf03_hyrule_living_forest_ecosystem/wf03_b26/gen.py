#!/usr/bin/env python3
"""Generate wild_frontier forest ecosystem micro-batch wf03_b26 (4 sprites).

OPRN v5 + Derek Yu v3.1 craft mode:
- Stepped multi-lobed 3D clay clusters & 2-5px tufts (zero smooth radial blob/ellipse rings)
- Selective bottom-right sel-out (zero dark halo around sunlit top-left crowns, zero #000000)
- Distinct 3-4 ramp value steps with contiguous 3-8px clusters (zero 1px salt-and-pepper noise)
- True 3/4 top planes (30-45%) and grounded 2px foot_shadow ONLY on non-decal formClass=A props
"""
from __future__ import annotations

from pathlib import Path
import sys

REPO = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = (
    REPO
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b26/pieces"
)


def paint_spans(
    c: MaterialCanvas,
    y0: int,
    spans: list[tuple[int, int]],
    mat: str,
    tone: int,
    *,
    x_off: int = 0,
) -> None:
    """Paint stepped horizontal spans starting at (x_off, y0)."""
    for dy, (x0, x1) in enumerate(spans):
        if x1 >= x0:
            c.HL(x_off + x0, y0 + dy, x1 - x0 + 1, mat, tone)


def draw_pebble_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    mat: str,
    *,
    wet_glint: bool = True,
) -> None:
    """Sculpt a chunky 3/4 faceted river pebble with ~45% top plane & shaded front."""
    top_h = max(2, h // 2)
    for dy in range(h):
        inset = 1 if (dy == 0 or dy == h - 1) and w >= 4 else 0
        rx0, rw = x + inset, max(2, w - inset * 2)
        if dy < top_h:
            c.HL(rx0, y + dy, rw, mat, 4 if dy == 0 else 5)
            c.P(rx0 + rw - 1, y + dy, mat, 3)
        elif dy == top_h:
            c.HL(rx0, y + dy, max(1, rw - 1), mat, 3)
            c.P(rx0 + rw - 1, y + dy, mat, 2)
        else:
            c.HL(rx0, y + dy, rw, mat, 2 if dy < h - 1 else 1)
            c.P(rx0 + rw - 1, y + dy, mat, 0 if dy == h - 1 else 1)
    if wet_glint and w >= 5:
        c.HL(x + 1, y + 1, 2, mat, min(c.ramp_len(mat) - 1, 6))


def draw_iris_blade(
    c: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    mat: str,
    *,
    lit_t: int,
    mid_t: int,
    shd_t: int,
) -> None:
    """Paint a chunky 2-4px wide curving 3/4 iris/reed blade [(y, x, width), ...]."""
    for idx, (py, px, bw) in enumerate(pts):
        if bw <= 2:
            c.P(px, py, mat, lit_t)
            if bw == 2:
                c.P(px + 1, py, mat, shd_t if idx > len(pts) // 2 else mid_t)
        elif bw == 3:
            c.P(px, py, mat, lit_t)
            c.P(px + 1, py, mat, mid_t)
            c.P(px + 2, py, mat, shd_t)
        else:
            c.HL(px, py, 2, mat, lit_t)
            c.P(px + 2, py, mat, mid_t)
            c.HL(px + 3, py, bw - 3, mat, shd_t)


def draw_cattail_spike(
    c: MaterialCanvas,
    x: int,
    y_top: int,
    head_h: int,
    y_base: int,
    *,
    w: int = 4,
) -> None:
    """Sculpt a 3/4 cylindrical brown cattail velvet spike + straw tip + 2px stem."""
    sx = x + (1 if w >= 4 else 0)
    c.VL(sx, y_top - 2, 2, "straw", 4)
    c.VL(sx + 1, y_top - 1, 2, "straw", 2)
    for py in range(y_top + head_h, y_base + 1):
        c.P(sx, py, "foliage", 4 if py < y_base - 2 else 3)
        c.P(sx + 1, py, "foliage", 2 if py < y_base - 1 else 1)
    c.HL(x + 1, y_top, max(2, w - 2), "cedar", 5)
    for dy in range(1, head_h):
        py = y_top + dy
        inset = 1 if (dy == head_h - 1 and w >= 4) else 0
        if w == 4 and inset == 0:
            c.P(x, py, "cedar", 5 if dy <= 2 else 4)
            c.P(x + 1, py, "wood", 5 if dy == 1 else 4)
            c.P(x + 2, py, "wood", 3 if dy < head_h - 2 else 2)
            c.P(x + 3, py, "wood", 1)
        else:
            c.P(x + inset, py, "cedar", 4 if dy < head_h - 1 else 3)
            c.P(x + inset + 1, py, "wood", 3 if dy < head_h - 1 else 2)
            if w - inset * 2 >= 3:
                c.P(x + inset + 2, py, "wood", 1)


def build_reeds_cattail_bank(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-reeds-cattail-bank (32x32, formClass=A, decal=False)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Back-row deeper cool-green iris/sweetflag blades
    for bl in (
        [(9, 5, 2), (10, 5, 2), (11, 6, 3), (12, 6, 3), (13, 7, 3), (14, 7, 3), (15, 8, 3), (16, 8, 3), (17, 9, 3), (18, 9, 3), (19, 9, 3), (20, 10, 3), (21, 10, 3), (22, 10, 3)],
        [(6, 15, 2), (7, 15, 2), (8, 15, 3), (9, 15, 3), (10, 15, 3), (11, 14, 3), (12, 14, 3), (13, 14, 3), (14, 14, 3), (15, 14, 3), (16, 14, 3), (17, 14, 3), (18, 14, 3), (19, 14, 3), (20, 14, 3), (21, 14, 3)],
        [(8, 24, 2), (9, 23, 3), (10, 23, 3), (11, 22, 3), (12, 22, 3), (13, 21, 3), (14, 21, 3), (15, 21, 3), (16, 20, 3), (17, 20, 3), (18, 20, 3), (19, 20, 3), (20, 20, 3), (21, 20, 3)],
    ):
        draw_iris_blade(c, bl, "midori", lit_t=4, mid_t=3, shd_t=1)

    # 2. Back bank stones & wet shoreline mud cushion (irregular Y-staggered lobes, NOT a straight bar)
    paint_spans(c, 21, [(10, 18), (6, 23), (4, 26), (4, 27), (5, 26), (6, 25)], "soil", 2)
    draw_pebble_34(c, 4, 21, 6, 5, "ibushi", wet_glint=True)
    draw_pebble_34(c, 22, 22, 7, 5, "stone", wet_glint=True)

    # 3. Mid-layer vibrant green sword-like iris blades (2-4px chunky)
    for bl in (
        [(13, 2, 2), (14, 3, 3), (15, 4, 3), (16, 5, 3), (17, 6, 3), (18, 7, 3), (19, 7, 4), (20, 8, 4), (21, 8, 4), (22, 9, 3), (23, 9, 3)],
        [(3, 8, 2), (4, 8, 2), (5, 8, 3), (6, 9, 3), (7, 9, 3), (8, 9, 3), (9, 9, 3), (10, 10, 3), (11, 10, 3), (12, 10, 3), (13, 10, 4), (14, 10, 4), (15, 11, 4), (16, 11, 3), (17, 11, 3), (18, 11, 3), (19, 11, 3), (20, 11, 3), (21, 11, 3), (22, 11, 3)],
        [(4, 18, 2), (5, 18, 3), (6, 17, 3), (7, 17, 3), (8, 17, 3), (9, 17, 3), (10, 17, 3), (11, 16, 4), (12, 16, 4), (13, 16, 4), (14, 16, 3), (15, 16, 3), (16, 16, 3), (17, 16, 3), (18, 16, 3), (19, 16, 3), (20, 16, 3), (21, 16, 3), (22, 16, 3)],
        [(12, 28, 2), (13, 27, 3), (14, 26, 3), (15, 25, 3), (16, 25, 3), (17, 24, 4), (18, 23, 4), (19, 23, 4), (20, 22, 3), (21, 22, 3), (22, 22, 3)],
    ):
        draw_iris_blade(c, bl, "foliage", lit_t=5, mid_t=4, shd_t=2)

    # 4. Three staggered chunky brown cattail spikes
    draw_cattail_spike(c, 11, 5, 8, 23, w=4)
    draw_cattail_spike(c, 19, 7, 8, 23, w=4)
    draw_cattail_spike(c, 24, 12, 6, 23, w=3)

    # 5. Staggered wet moss tufts & foreground sunlit shoots emerging between stones
    for mx, my, mw, mh in ((7, 21, 4, 3), (13, 20, 4, 3), (19, 22, 4, 3)):
        c.HL(mx + 1, my, mw - 1, "moss", 5)
        c.HL(mx, my + 1, mw, "moss", 4)
        c.HL(mx, my + mh - 1, mw, "foliage", 2)

    for bl in (
        [(16, 4, 2), (17, 5, 3), (18, 6, 3), (19, 7, 3), (20, 8, 3), (21, 9, 3), (22, 10, 3), (23, 10, 3)],
        [(14, 14, 2), (15, 14, 3), (16, 15, 3), (17, 15, 4), (18, 15, 4), (19, 15, 4), (20, 15, 3), (21, 15, 3), (22, 15, 3), (23, 15, 3)],
        [(16, 22, 2), (17, 21, 3), (18, 21, 3), (19, 20, 3), (20, 20, 3), (21, 19, 3), (22, 19, 3), (23, 19, 3)],
    ):
        draw_iris_blade(c, bl, "foliage", lit_t=6, mid_t=4, shd_t=2)

    # 6. Foreground overlapping 3/4 wet river pebbles (ragged organic cluster, varied Y)
    draw_pebble_34(c, 8, 22, 7, 5, "stone", wet_glint=True)
    draw_pebble_34(c, 16, 23, 7, 5, "kawara", wet_glint=True)
    draw_pebble_34(c, 3, 24, 6, 5, "kawara", wet_glint=True)
    draw_pebble_34(c, 12, 24, 6, 5, "stone", wet_glint=True)
    draw_pebble_34(c, 20, 25, 6, 4, "ibushi", wet_glint=True)
    for cx, cy in ((8, 26), (11, 27), (17, 27), (19, 28)):
        c.HL(cx, cy, 2, "kawara", 0)

    # 7. Grounded 2px opaque foot_shadow under organic stone bank
    c.foot_shadow(4, 29, 22, h=2, mat="ink", t=0)
    return c


def draw_clover_trefoil(
    c: MaterialCanvas,
    x: int,
    y: int,
    mat: str,
    *,
    hi: int,
    mid: int,
    lo: int,
    shd: int,
) -> None:
    """Sculpt a stepped 3-leaf clover cluster (~7x6 px) in 3/4 perspective."""
    c.HL(x + 1, y, 2, mat, hi)
    c.HL(x, y + 1, 3, mat, hi)
    c.HL(x + 1, y + 2, 2, mat, mid)
    c.HL(x + 4, y, 2, mat, hi)
    c.HL(x + 4, y + 1, 3, mat, mid)
    c.HL(x + 4, y + 2, 2, mat, lo)
    c.P(x + 3, y + 2, "foliage", 2)
    c.HL(x + 2, y + 3, 3, mat, hi)
    c.HL(x + 1, y + 4, 5, mat, mid)
    c.P(x + 5, y + 4, "foliage", lo)
    c.HL(x + 2, y + 5, 3, "foliage", shd)


def draw_meadow_bloom(c: MaterialCanvas, x: int, y: int, kind: str) -> None:
    """Paint a chunky 4x4 3/4 meadow blossom (cream clover pom or yellow buttercup)."""
    if kind == "cream":
        c.HL(x + 1, y, 2, "white", 6)
        c.HL(x, y + 1, 2, "cream", 6)
        c.HL(x + 2, y + 1, 2, "cream", 5)
        c.P(x + 1, y + 1, "yellow", 5)
        c.HL(x, y + 2, 2, "cream", 4)
        c.HL(x + 2, y + 2, 2, "cream", 3)
        c.HL(x + 1, y + 3, 2, "moss", 2)
    else:
        c.HL(x + 1, y, 2, "yellow", 5)
        c.P(x, y + 1, "yellow", 5)
        c.HL(x + 1, y + 1, 2, "orange", 3)
        c.P(x + 3, y + 1, "yellow", 4)
        c.HL(x + 1, y + 2, 2, "yellow", 3)
        c.HL(x + 1, y + 3, 2, "foliage", 1)


def build_flora_clover_carpet(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-flora-clover-carpet (32x32, formClass=C, decal=True, NO foot_shadow)."""
    c = MaterialCanvas(32, 32, ramps)

    bed_lobes = [
        (4, 6, [(2, 8), (1, 10), (0, 11), (0, 11), (1, 10), (2, 8)]),
        (14, 4, [(2, 8), (1, 10), (0, 11), (0, 11), (1, 9)]),
        (19, 9, [(2, 8), (0, 9), (0, 10), (0, 10), (1, 9), (2, 7)]),
        (2, 13, [(2, 9), (1, 11), (0, 12), (0, 12), (1, 11), (2, 9)]),
        (11, 12, [(1, 10), (0, 12), (0, 12), (0, 12), (1, 11), (2, 9)]),
        (17, 17, [(2, 10), (0, 11), (0, 12), (0, 11), (1, 10), (3, 8)]),
        (6, 20, [(2, 11), (0, 13), (0, 13), (1, 12), (2, 10), (4, 9)]),
    ]
    for lx, ly, spans in bed_lobes:
        paint_spans(c, ly, spans, "foliage", 2, x_off=lx)
        fx0, fx1 = spans[0]
        c.HL(lx + fx0, ly, fx1 - fx0 + 1, "foliage", 3)
        bx0, bx1 = spans[-1]
        c.HL(lx + bx0 + 1, ly + len(spans) - 1, max(2, bx1 - bx0), "foliage", 1)

    for tx, ty, mat, hi, mid, lo, shd in (
        (5, 5, "foliage", 5, 4, 3, 1),
        (15, 4, "moss", 5, 4, 3, 2),
        (21, 9, "foliage", 5, 4, 3, 1),
        (3, 13, "moss", 5, 4, 3, 2),
        (11, 10, "foliage", 6, 5, 3, 1),
        (17, 13, "foliage", 5, 4, 3, 1),
        (8, 17, "foliage", 6, 4, 3, 1),
        (20, 18, "moss", 5, 4, 3, 2),
        (11, 21, "foliage", 5, 4, 3, 1),
    ):
        draw_clover_trefoil(c, tx, ty, mat, hi=hi, mid=mid, lo=lo, shd=shd)

    for bx, by, kind in ((9, 7, "cream"), (20, 6, "yellow"), (6, 17, "yellow"), (15, 17, "cream"), (23, 15, "cream")):
        draw_meadow_bloom(c, bx, by, kind)
    return c


def draw_lilypad_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    spans: list[tuple[int, int]],
    notch: list[tuple[int, int, int]],
    *,
    mat: str = "foliage",
    bright: bool = True,
) -> None:
    """Sculpt a stepped 3/4 foreshortened lilypad with upturned rim, thickness & V-notch."""
    h = len(spans)
    top_t, mid_t, low_t = (5, 4, 3) if bright else (4, 3, 2)
    for dy, (x0, x1) in enumerate(spans):
        w, py, px0 = x1 - x0 + 1, y + dy, x + x0
        if dy == 0:
            c.HL(px0, py, max(2, w - 2), mat, top_t)
            if w > 2:
                c.HL(px0 + w - 2, py, 2, mat, mid_t)
        elif dy == h - 1:
            c.HL(px0, py, w, "green", 1)
        elif dy == h - 2:
            lw = max(2, (w * 2) // 3)
            c.HL(px0, py, lw, mat, low_t)
            c.HL(px0 + lw, py, w - lw, "green", 2)
        else:
            lit_w = max(2, w // 3)
            c.HL(px0, py, lit_w, mat, top_t if dy <= 2 else mid_t)
            c.HL(px0 + lit_w, py, max(1, w - lit_w - 1), mat, mid_t if dy < h // 2 + 1 else low_t)
            c.P(px0 + w - 1, py, "green", 2 if dy < h // 2 else 1)

    cx = x + (spans[h // 2][0] + spans[h // 2][1]) // 2
    cy = y + h // 2
    c.HL(cx - 3, cy - 1, 2, "moss", 5 if bright else 4)
    c.HL(cx + 2, cy, 2, "moss", 4)
    c.HL(cx - 2, cy + 1, 2, "moss", 4)

    for ndy, nx0, nx1 in notch:
        py = y + ndy
        for nx in range(x + nx0, x + nx1 + 1):
            c.P(nx, py, None)
        if c.on(x + nx0 - 1, py):
            c.P(x + nx0 - 1, py, "green", 2)
        if c.on(x + nx1 + 1, py):
            c.P(x + nx1 + 1, py, mat, top_t)


def draw_lotus_bloom_34(c: MaterialCanvas, x: int, y: int) -> None:
    """Sculpt a multi-layered 3/4 pink-cream lotus flower (11x8 px) with golden crown."""
    c.HL(x + 1, y + 5, 9, "pink", 3)
    c.HL(x, y + 4, 3, "pink", 4)
    c.HL(x + 8, y + 4, 3, "pink", 3)
    c.HL(x + 2, y + 6, 7, "pink", 2)
    c.HL(x + 3, y + 7, 5, "pink", 1)

    c.HL(x + 3, y, 2, "cream", 6)
    c.HL(x + 6, y, 2, "kinari", 5)
    c.HL(x + 1, y + 1, 3, "cream", 5)
    c.HL(x + 4, y + 1, 3, "pink", 5)
    c.HL(x + 7, y + 1, 3, "kinari", 4)

    c.HL(x + 1, y + 2, 2, "pink", 5)
    c.HL(x + 3, y + 2, 3, "yellow", 5)
    c.HL(x + 6, y + 2, 2, "orange", 3)
    c.HL(x + 8, y + 2, 2, "pink", 4)

    c.HL(x + 1, y + 3, 3, "pink", 5)
    c.P(x + 4, y + 3, "pink", 2)
    c.HL(x + 5, y + 3, 2, "cream", 5)
    c.P(x + 7, y + 3, "pink", 2)
    c.HL(x + 8, y + 3, 2, "pink", 4)
    c.HL(x + 3, y + 4, 2, "pink", 4)
    c.HL(x + 5, y + 4, 2, "pink", 5)
    c.P(x + 7, y + 4, "pink", 2)


def build_flora_lilypad_bloom(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-flora-lilypad-bloom (32x32, formClass=C, decal=True, NO foot_shadow)."""
    c = MaterialCanvas(32, 32, ramps)

    # 4 overlapping foreshortened 3/4 lilypads forming a cohesive floating raft
    draw_lilypad_34(
        c, 2, 5,
        [(3, 9), (1, 11), (0, 12), (0, 12), (0, 12), (1, 11), (2, 10), (4, 8)],
        [(0, 4, 5), (1, 4, 5), (2, 5, 5)],
        mat="foliage", bright=True,
    )
    draw_lilypad_34(
        c, 17, 4,
        [(2, 8), (1, 10), (0, 11), (0, 11), (0, 11), (1, 10), (3, 8)],
        [(2, 9, 11), (3, 9, 11)],
        mat="midori", bright=False,
    )
    draw_lilypad_34(
        c, 2, 13,
        [(4, 12), (2, 14), (1, 15), (0, 15), (0, 15), (0, 15), (1, 15), (2, 14), (3, 13), (5, 11)],
        [(5, 0, 3), (6, 0, 2)],
        mat="foliage", bright=True,
    )
    draw_lilypad_34(
        c, 15, 16,
        [(3, 11), (1, 13), (0, 14), (0, 14), (0, 14), (0, 14), (1, 13), (2, 12), (4, 10)],
        [(6, 10, 12), (7, 10, 12), (8, 9, 10)],
        mat="foliage", bright=False,
    )

    # Seated 3/4 pink-cream lotus blossom + companion pink bud resting directly on pads
    draw_lotus_bloom_34(c, 11, 9)
    c.HL(22, 6, 2, "cream", 5)
    c.HL(21, 7, 3, "pink", 4)
    c.P(24, 7, "pink", 3)
    c.HL(21, 8, 2, "foliage", 4)
    c.HL(23, 8, 2, "pink", 2)
    c.HL(22, 9, 2, "green", 1)
    return c


def build_sprout_oak_seedling(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-sprout-oak-seedling (16x16, formClass=C, decal=True, NO foot_shadow)."""
    c = MaterialCanvas(16, 16, ramps)

    # 1. Organic 3/4 mossy earth cradle
    c.HL(4, 12, 5, "moss", 3)
    c.HL(3, 13, 6, "moss", 4)
    c.HL(5, 13, 4, "soil", 3)
    c.HL(4, 14, 5, "foliage", 1)

    # 2. Chunky 3/4 germinating acorn on right (cupule cap + glossy nut)
    c.HL(11, 8, 3, "wood", 4)
    c.HL(10, 9, 4, "darkwood", 4)
    c.P(12, 9, "wood", 5)
    c.P(14, 9, "darkwood", 2)
    c.HL(11, 10, 4, "darkwood", 3)
    c.HL(12, 11, 3, "darkwood", 2)
    c.HL(12, 12, 2, "darkwood", 1)
    c.HL(9, 9, 2, "cedar", 5)
    c.HL(8, 10, 3, "cedar", 6)
    c.HL(8, 11, 4, "cedar", 4)
    c.P(7, 11, "cedar", 5)
    c.HL(8, 12, 4, "wood", 3)
    c.HL(8, 13, 5, "wood", 2)
    c.HL(9, 14, 4, "wood", 1)

    # 3. Continuous 2-3px chunky tender sprout stem (zero 1px diagonal pinch)
    for py, sx, sw in ((12, 6, 2), (11, 5, 3), (10, 5, 2), (9, 5, 2), (8, 5, 2), (7, 5, 2), (6, 5, 3)):
        c.HL(sx, py, sw - 1, "moss", 5 if py <= 9 else 4)
        c.P(sx + sw - 1, py, "foliage", 3 if py <= 9 else 2)

    # 4. Left-front & upper-right 3/4 lobed oak seedling leaves
    c.HL(2, 5, 3, "foliage", 6)
    c.HL(1, 6, 4, "foliage", 5)
    c.P(5, 6, "moss", 5)
    c.HL(1, 7, 5, "foliage", 4)
    c.HL(2, 7, 2, "foliage", 3)
    c.HL(2, 8, 4, "foliage", 3)
    c.HL(2, 9, 3, "foliage", 1)

    c.HL(8, 1, 3, "foliage", 6)
    c.HL(7, 2, 5, "foliage", 6)
    c.P(12, 2, "foliage", 5)
    c.HL(6, 3, 7, "foliage", 5)
    c.HL(8, 3, 3, "foliage", 4)
    c.HL(6, 4, 6, "foliage", 4)
    c.P(12, 4, "foliage", 2)
    c.HL(7, 5, 4, "foliage", 2)
    c.HL(8, 6, 3, "foliage", 1)
    return c


TARGETS = {
    "wf-w03-reeds-cattail-bank": build_reeds_cattail_bank,
    "wf-w03-flora-clover-carpet": build_flora_clover_carpet,
    "wf-w03-flora-lilypad-bloom": build_flora_lilypad_bloom,
    "wf-w03-sprout-oak-seedling": build_sprout_oak_seedling,
}


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sprite_id, builder in TARGETS.items():
        canvas = builder(ramps)
        canvas.save(OUT_DIR / f"{sprite_id}.png")


if __name__ == "__main__":
    main()
