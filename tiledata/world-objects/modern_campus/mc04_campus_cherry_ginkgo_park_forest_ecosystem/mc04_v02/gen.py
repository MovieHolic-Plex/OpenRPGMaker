#!/usr/bin/env python3
"""mc04_v02 generator: 4 palette-locked 3/4 non-mirrored sibling variants for MC04 (b03..b04).

Items (fable-city.json):
  1. mc-w04-rock-campus-motto-stone-v2   (48x48, 3x3, formClass B, base: mc04_b03)
  2. mc-w04-rock-campus-motto-stone-v3   (48x48, 3x3, formClass B, base: mc04_b03)
  3. mc-w04-flora-sakura-petal-carpet-v2 (32x32, 2x2, formClass C, decal=True, base: mc04_b04)
  4. mc-w04-flora-sakura-petal-carpet-v3 (32x32, 2x2, formClass C, decal=True, base: mc04_b04)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/modern_campus/mc04_campus_cherry_ginkgo_park_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── Shared Craft Primitives ──────────────────────────────────────────────────


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chamfered pixel cluster (never 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def paint_spans(
    c: MaterialCanvas,
    x_off: int,
    y_off: int,
    spans: list[tuple[int, int]],
    mat: str,
    base_t: int,
    *,
    seed: int = 11,
) -> None:
    """Fill organic horizontal spans with 2x2 cluster variation."""
    n = c.ramp_len(mat)
    for dy, (x0, x1) in enumerate(spans):
        for px in range(x_off + x0, x_off + x1 + 1):
            py = y_off + dy
            _, ct = tex_cluster(px, py, mat, base_t, s=seed, scale=2, amt=0.44)
            c.P(px, py, mat, max(0, min(n - 1, ct)))


def rock_boulder_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str = "stone",
    *,
    tt: int = 5,
    ft: int = 3,
    seed: int = 11,
) -> None:
    """Sculpt a faceted 3/4 granite boulder with a clear 38-45% horizontal top plane & sunlit bevel."""
    n = c.ramp_len(mat)
    hi = min(n - 1, tt + 1)
    sh = max(1, ft - 1)
    dp = max(0, ft - 2)

    for dy in range(top_h):
        ins = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - ins * 2)
        for dx in range(rw):
            px, py = x + ins + dx, y + dy
            _, ct = tex_cluster(px, py, mat, tt, s=seed + 13, scale=2, amt=0.44)
            if dx > rw * 0.72:
                ct = max(2, ct - 1)
            elif dx < rw * 0.36 and dy <= top_h // 2:
                ct = min(hi, ct + (1 if ((dx // 2 + dy) % 2 == 0) else 0))
            c.P(px, py, mat, ct)

    b_ins = 1 if w >= 5 else 0
    for dx in range(max(2, w - b_ins * 2 - 1)):
        c.P(x + b_ins + dx, y + top_h - 1, mat, hi if dx < (w * 2) // 3 else tt)

    for dy in range(front_h):
        ins_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        ins_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - ins_l - ins_r)
        for dx in range(rw):
            px, py = x + ins_l + dx, y + top_h + dy
            frac = dx / max(1.0, float(rw - 1))
            base = ft if frac < 0.58 else sh if frac < 0.82 else dp
            if dy == 0:
                base = max(dp, base - 1)
            elif dy == front_h - 1:
                base = max(0, base - 1)
            _, ct = tex_cluster(px, py, mat, base, s=seed + 29, scale=2, amt=0.40)
            c.P(px, py, mat, max(0, min(n - 2, ct)))


def moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 5) -> None:
    """Paint a stepped 3/4 velvet moss cushion with top-left highlight and hanging fringe."""
    for dy in range(h):
        ins = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(ins, max(ins + 2, w - ins)):
            px, py = x + dx, y + dy
            lit = dx < w * 0.55 and dy <= h // 2
            base = 4 if lit else (3 if dy < h - 1 else 2)
            _, ct = tex_cluster(px, py, "moss", base, s=seed + 7, scale=2, amt=0.42)
            if dx < max(2, w // 3) and dy == 0:
                ct = 5
            c.P(px, py, "moss", max(1, min(5, ct)))
    for ox in range(1, max(2, w - 2), 3):
        c.HL(x + ox, y + h, 2, "foliage", 1 if ox > w // 2 else 2)


def soft_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 7) -> None:
    """Grounded 2px contact shadow modulated in 4px ink 0/1 clusters."""
    for dy in range(h):
        ins = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(ins, max(ins, w - ins)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                fade = dx < ins + 2 or dx >= w - ins - 2
                tone = 1 if (fade or ((dx + seed + dy * 2) // 4) % 2 == 1) else 0
                c.P(px, py, "ink", tone)


def selout_rock(c: MaterialCanvas) -> None:
    """Selective 45-deg top-left outlining keeping top-left bright and grounding bottom-right."""
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink":
                continue
            mat, tone = cur
            up = y == 0 or snap[y - 1][x] is None
            dn = y == c.h - 1 or snap[y + 1][x] is None
            rt = x == c.w - 1 or snap[y][x + 1] is None
            if dn and not up:
                c.P(x, y, mat, min(tone, 1))
            elif rt and not up and y > c.h // 2:
                c.P(x, y, mat, min(tone, 1))
            elif up and x < c.w * 0.60 and mat in ("moss", "foliage", "concrete", "stone"):
                c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, 3)))


def break_large_uniform_runs(c: MaterialCanvas, max_run_area: int = 7) -> None:
    """Step 2x2 micro-clusters inside uniform regions so fl stays <= 0.04."""
    for y in range(0, c.h - 1, 2):
        for x in range(0, c.w - 1, 2):
            g0 = c.get(x, y)
            if g0 is None:
                continue
            mat, t = g0
            same = sum(
                1
                for dy in range(-1, 3)
                for dx in range(-1, 4)
                if c.get(x + dx, y + dy) == g0
            )
            if same >= max_run_area:
                n = c.ramp_len(mat)
                nt = t + 1 if (t < n - 2 and ((x // 2 + y // 2) % 2 == 0)) else max(0, t - 1)
                if nt == t and t + 1 < n:
                    nt = t + 1
                c.P(x, y, mat, nt)
                if c.get(x + 1, y) == g0:
                    c.P(x + 1, y, mat, nt)


# ── 1. mc-w04-rock-campus-motto-stone-v2 (48x48) ─────────────────────────────


def build_motto_stone_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Two-tier asymmetric stepped granite plateau monument (tall left stele + right terrace)."""
    c = MaterialCanvas(48, 48, ramps)

    # Manicured lawn grass & moss border spanning all 3 bottom cells (y=32..42, x=3..45)
    for dy, (x0, x1) in enumerate(
        [(8, 40), (5, 43), (4, 44), (3, 45), (3, 45), (4, 44), (5, 43), (7, 41), (10, 38)]
    ):
        py = 34 + dy
        for px in range(x0, x1 + 1):
            m = "lawn" if ((px // 3 + dy) % 2 == 0) else "foliage"
            _, ct = tex_cluster(px, py, m, 4 if (px < 20 and dy < 4) else 3, s=19, scale=2, amt=0.45)
            c.P(px, py, m, max(1, min(c.ramp_len(m) - 1, ct)))

    # Top-right & top-left arboretum foliage tufts ensuring cells (0,0), (1,0), (2,0) are richly occupied
    moss_cushion(c, 33, 10, 10, 5, seed=13)
    pad(c, 37, 12, 6, 4, "foliage", 4)

    # Lower-right broad 3/4 granite terrace shelf boulder (x=24..44, y=14..38 -> 8px top plane!)
    rock_boulder_34(c, 24, 14, 20, 8, 16, "stone", tt=5, ft=3, seed=29)
    # Tall upper-left flat-topped grey granite motto monolith (x=6..27, y=5..38 -> 10px top plane!)
    rock_boulder_34(c, 6, 5, 21, 10, 23, "concrete", tt=5, ft=3, seed=47)
    for cx, cy, cw, ch in ((6, 5, 3, 2), (24, 5, 3, 2), (41, 14, 3, 2)):
        c.R(cx, cy, cw, ch, None)
    # Front-left stabilizing garden cobble
    rock_boulder_34(c, 3, 27, 9, 4, 8, "ibushi", tt=4, ft=2, seed=59)

    # Sunlit top-left horizontal granite bevel catchlights
    c.HL(9, 13, 14, "white", 5)
    c.HL(27, 20, 12, "concrete", 6)

    # Organic smoothed granite face with vertical calligraphic motto brush-strokes (NOT a square grate!)
    for py in range(18, 33):
        ins = 2 if py in (18, 32) else (1 if py in (19, 31) else 0)
        for px in range(11 + ins, 23 - ins):
            _, ct = tex_cluster(px, py, "concrete", 4, s=71, scale=2, amt=0.35)
            c.P(px, py, "concrete", ct)

    # Vertical calligraphic strokes + vermilion seal
    c.HL(14, 20, 5, "pavement", 1)
    c.VL(16, 20, 4, "pavement", 1)
    c.HL(13, 23, 6, "pavement", 1)
    c.P(17, 21, "white", 5)
    c.HL(14, 26, 4, "pavement", 1)
    c.VL(15, 26, 5, "pavement", 1)
    c.HL(13, 29, 5, "pavement", 1)
    c.P(16, 27, "white", 5)
    c.R(19, 29, 2, 2, "red", 4)

    # Velvet moss blankets & fallen golden ginkgo leaf accent on right terrace
    moss_cushion(c, 7, 5, 10, 5, seed=83)
    moss_cushion(c, 26, 14, 10, 4, seed=89)
    moss_cushion(c, 21, 35, 11, 4, seed=97)
    pad(c, 34, 18, 5, 3, "yellow", 5)  # cheerful golden ginkgo drift on terrace shelf!
    c.HL(35, 19, 3, "orange", 4)

    selout_rock(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 4, 43, 40, h=2, seed=13)
    return c


# ── 2. mc-w04-rock-campus-motto-stone-v3 (48x48) ─────────────────────────────


def build_motto_stone_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Tri-boulder Zen campus rock arrangement (sentinel left rock + wide horizontal right slab)."""
    c = MaterialCanvas(48, 48, ramps)

    # Manicured campus lawn apron across bottom cells (y=32..42, x=2..45)
    for dy, (x0, x1) in enumerate(
        [(7, 41), (4, 43), (3, 44), (2, 45), (2, 45), (3, 44), (4, 43), (6, 41), (9, 39)]
    ):
        py = 34 + dy
        for px in range(x0, x1 + 1):
            m = "foliage" if ((px // 2 + dy) % 3 == 0) else "lawn"
            _, ct = tex_cluster(px, py, m, 4 if (px < 24 and dy < 4) else 3, s=23, scale=2, amt=0.45)
            c.P(px, py, m, max(1, min(c.ramp_len(m) - 1, ct)))

    # Back-left tall mossy sentinel stone occupying (0,0) & (0,1)
    rock_boulder_34(c, 4, 6, 14, 7, 22, "ibushi", tt=5, ft=3, seed=31)
    # Upper-center/right mossy crown boulder occupying (1,0) & (2,0)
    rock_boulder_34(c, 21, 7, 21, 6, 10, "stone", tt=5, ft=3, seed=37)

    # Broad reclining horizontal 3/4 motto slab boulder spanning center-to-right (x=13..44, y=11..38 -> 11px top!)
    rock_boulder_34(c, 13, 11, 31, 11, 16, "concrete", tt=5, ft=3, seed=53)
    # Front-left low river plinth boulder
    rock_boulder_34(c, 3, 25, 12, 5, 9, "stone", tt=5, ft=3, seed=61)

    c.HL(16, 20, 23, "white", 5)  # crisp 3/4 horizontal slab front bevel

    # Wide horizontal bronze-framed / incised granite motto plaque (x=17..39, y=23..33)
    for py in range(23, 34):
        for px in range(17, 40):
            _, ct = tex_cluster(px, py, "pavement", 3, s=79, scale=2, amt=0.36)
            c.P(px, py, "pavement", ct)
    c.HL(17, 23, 23, "kuro", 1)
    c.HL(18, 33, 21, "concrete", 5)

    # Four horizontal motto glyph clusters across the wide slab + seal
    for gx in (19, 24, 29, 34):
        c.R(gx, 25, 3, 2, "white", 5)
        c.R(gx + 1, 27, 2, 4, "concrete", 5)
        c.P(gx, 26, "kuro", 1)
    c.R(37, 29, 2, 3, "red", 4)

    # Moss cushions & spring pink/white azalea blossoms tucked at left & right shoulders
    moss_cushion(c, 5, 5, 10, 5, seed=89)
    moss_cushion(c, 24, 7, 13, 5, seed=97)
    moss_cushion(c, 14, 35, 10, 4, seed=103)
    pad(c, 6, 33, 6, 3, "pink", 4)
    c.HL(7, 33, 3, "white", 6)

    selout_rock(c)
    break_large_uniform_runs(c)
    soft_foot_shadow(c, 4, 43, 40, h=2, seed=29)
    return c


# ── 3. mc-w04-flora-sakura-petal-carpet-v2 (32x32, decal=True) ───────────────


def _petal_ribbon(c: MaterialCanvas, x: int, y: int, spans: list[tuple[int, int]], seed: int = 31) -> None:
    """Paint a wind-swept irregular 3/4 sakura petal drift ribbon (pink 2..5 + white 5..6 flakes)."""
    h = len(spans)
    for dy, (x0, x1) in enumerate(spans):
        for dx in range(x0, x1 + 1):
            px, py = x + dx, y + dy
            if dy == 0 and (dx + seed) % 3 != 0:
                mat, t = ("white" if (dx + seed) % 2 == 0 else "pink"), (6 if (dx + seed) % 2 == 0 else 5)
            elif dy == h - 1 and dx > (x0 + x1) // 2:
                mat, t = "pink", 2
            else:
                base = 5 if dy <= h // 2 else 4
                _, ct = tex_cluster(px, py, "pink", base, s=seed, scale=2, amt=0.48)
                mat, t = ("white", 6) if (ct >= 5 and (px + py + seed) % 5 == 0) else ("pink", max(2, min(5, ct)))
            c.P(px, py, mat, t)


def build_sakura_carpet_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2, decal=True): Swirling crescent wind-eddy ring of cherry petals around a grassy hollow."""
    c = MaterialCanvas(32, 32, ramps)

    lawn_arcs = [
        (4, 3, [(3, 12), (0, 14), (0, 15), (1, 13), (4, 11)]),
        (16, 5, [(2, 10), (0, 12), (1, 12), (2, 10)]),
        (18, 11, [(2, 9), (0, 10), (0, 11), (1, 10), (2, 9), (3, 8)]),
        (11, 20, [(3, 14), (0, 16), (0, 15), (2, 14), (4, 11)]),
        (3, 17, [(2, 8), (0, 10), (0, 10), (2, 9)]),
    ]
    for lx, ly, spans in lawn_arcs:
        paint_spans(c, lx, ly, spans, "lawn", 3, seed=29)
        bx0, bx1 = spans[-1]
        c.HL(lx + bx0 + 1, ly + len(spans) - 1, max(2, bx1 - bx0 - 1), "foliage", 1)
        tx0, tx1 = spans[0]
        c.HL(lx + tx0, ly, max(2, (tx1 - tx0) // 2 + 1), "moss", 4)

    # Swirling clockwise wind-eddy crescent of flowing petal ribbons + fluttering flakes
    _petal_ribbon(c, 5, 4, [(2, 10), (0, 13), (2, 15), (7, 16)], seed=31)
    _petal_ribbon(c, 19, 11, [(1, 7), (0, 8), (1, 9), (2, 8), (1, 7)], seed=41)
    _petal_ribbon(c, 11, 21, [(4, 13), (0, 14), (1, 12), (3, 9)], seed=43)
    _petal_ribbon(c, 4, 18, [(1, 6), (0, 8), (2, 7)], seed=47)

    for fx, fy, fw in ((10, 12, 4), (15, 16, 3), (6, 12, 3)):
        c.R(fx, fy, fw, 2, "pink", 4)
        c.HL(fx, fy, 2, "white", 6)

    break_large_uniform_runs(c)
    return c


# ── 4. mc-w04-flora-sakura-petal-carpet-v3 (32x32, decal=True) ───────────────


def build_sakura_carpet_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3, decal=True): Twin diagonal breeze-ribbons (NE->SW main drift + NW/SE blossom tufts)."""
    c = MaterialCanvas(32, 32, ramps)

    lawn_ribbons = [
        (16, 3, [(3, 11), (0, 12), (0, 12), (1, 10), (3, 8)]),
        (10, 9, [(3, 12), (0, 14), (0, 13), (1, 11), (3, 9)]),
        (4, 15, [(3, 12), (0, 13), (0, 12), (1, 10), (2, 8)]),
        (2, 21, [(2, 9), (0, 11), (0, 10), (2, 8)]),
        (3, 4, [(1, 7), (0, 8), (1, 7)]),
        (18, 20, [(2, 9), (0, 10), (0, 10), (2, 8)]),
    ]
    for lx, ly, spans in lawn_ribbons:
        paint_spans(c, lx, ly, spans, "foliage", 3, seed=53)
        bx0, bx1 = spans[-1]
        c.HL(lx + bx0 + 1, ly + len(spans) - 1, max(2, bx1 - bx0 - 1), "foliage", 1)
        tx0, tx1 = spans[0]
        c.HL(lx + tx0, ly, max(2, (tx1 - tx0) // 2 + 1), "lawn", 5)

    # Sweeping NE -> SW wind-blown cherry petal stream + scattered flakes in NW & SE
    _petal_ribbon(c, 16, 4, [(4, 10), (1, 11), (0, 9), (0, 6)], seed=59)
    _petal_ribbon(c, 10, 10, [(4, 11), (1, 12), (0, 10), (0, 7)], seed=61)
    _petal_ribbon(c, 4, 16, [(4, 10), (1, 11), (0, 9), (0, 7)], seed=67)
    _petal_ribbon(c, 3, 22, [(2, 8), (0, 9), (1, 7)], seed=71)

    _petal_ribbon(c, 4, 5, [(1, 6), (0, 6)], seed=73)
    _petal_ribbon(c, 19, 21, [(2, 8), (0, 8), (1, 6)], seed=79)
    c.R(23, 14, 3, 2, "pink", 4)
    c.HL(23, 14, 2, "white", 6)

    break_large_uniform_runs(c)
    return c


BUILDERS = {
    "mc-w04-rock-campus-motto-stone-v2": build_motto_stone_v2,
    "mc-w04-rock-campus-motto-stone-v3": build_motto_stone_v3,
    "mc-w04-flora-sakura-petal-carpet-v2": build_sakura_carpet_v2,
    "mc-w04-flora-sakura-petal-carpet-v3": build_sakura_carpet_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str) -> Image.Image:
    """Clear any 16x16 cell where basePng has alpha.max() == 0 and verify non-mirrored distinctness."""
    base_arr = np.array(base_img.convert("RGBA"), dtype=np.uint8)
    var_arr = np.array(var_img.convert("RGBA"), dtype=np.uint8)
    assert var_arr.shape == base_arr.shape, f"{item_id}: shape mismatch {var_arr.shape} != {base_arr.shape}"
    h, w, _ = base_arr.shape
    for ry in range(h // 16):
        for rx in range(w // 16):
            y0, y1 = ry * 16, (ry + 1) * 16
            x0, x1 = rx * 16, (rx + 1) * 16
            if base_arr[y0:y1, x0:x1, 3].max() == 0:
                var_arr[y0:y1, x0:x1, :] = 0
            else:
                assert var_arr[y0:y1, x0:x1, 3].max() > 0, f"{item_id}: lost occupied 16x16 cell ({rx},{ry})"

    assert not np.array_equal(var_arr, base_arr), f"{item_id} identical to basePng!"
    assert not np.array_equal(var_arr, np.fliplr(base_arr)), f"{item_id} is horizontally mirrored basePng!"
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["mc04_v02"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        is_decal = bool(item.get("decal"))
        base_img = Image.open(CAT_DIR / item["basePng"]).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        if is_decal:
            for y in range(canvas.h):
                for x in range(canvas.w):
                    g = canvas.get(x, y)
                    assert g is None or g[0] != "ink", f"Decal {item_id} must have zero ink/foot_shadow!"
        masked_img = apply_base_cell_mask(canvas.to_image(), base_img, item_id)
        out_path = OUT_DIR / f"{item_id}.png"
        masked_img.save(out_path)
        generated[item_id] = np.array(masked_img, dtype=np.uint8)
        by_variant_of.setdefault(item["variantOf"], []).append(item_id)

        rep = verify_sprite(out_path, allowed, forbid_pure_black=True, check_craft=True)
        trans_ratio = 1.0 - (rep.opaque_pixels / (rep.width * rep.height))
        assert rep.ok, f"{item_id} failed verify: {rep.errors}"
        assert rep.dark_outline_ratio == 0.0, f"{item_id} dk={rep.dark_outline_ratio}"
        assert rep.flat_rect_ratio <= 0.05, f"{item_id} fl={rep.flat_rect_ratio:.3f} > 0.05"
        assert rep.unique_colors >= 9, f"{item_id} colors={rep.unique_colors} < 9"
        assert rep.oklab_dl_span >= 42.0, f"{item_id} dL={rep.oklab_dl_span:.1f} < 42"
        if is_decal:
            assert trans_ratio >= 0.35, f"Decal {item_id} transparent={trans_ratio:.2%} < 35%"
        print(
            f"[OK] {item_id:38s} {rep.width:2d}x{rep.height:<2d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} "
            f"dk={rep.dark_outline_ratio:.2f} fl={rep.flat_rect_ratio:.2f} "
            f"trans={trans_ratio:4.0%}"
        )

    for base_id, sibs in by_variant_of.items():
        assert len(sibs) == 2, f"Expected 2 siblings for {base_id}, got {sibs}"
        a, b = generated[sibs[0]], generated[sibs[1]]
        assert not np.array_equal(a, b), f"{sibs[0]} == {sibs[1]}"
        assert not np.array_equal(a, np.fliplr(b)), f"{sibs[0]} is mirrored {sibs[1]}"


if __name__ == "__main__":
    main()
