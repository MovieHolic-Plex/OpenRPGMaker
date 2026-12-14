#!/usr/bin/env python3
"""si05_v02 generator: 4 palette-locked 3/4 non-mirrored sibling variants for SI05 (b03..b04).

Items:
  1. si-w05-rock-aether-marble-crag-v2   (48x48, 3x3, formClass B, base: si05_b03)
  2. si-w05-rock-aether-marble-crag-v3   (48x48, 3x3, formClass B, base: si05_b03)
  3. si-w05-flora-golden-leaf-carpet-v2  (32x32, 2x2, formClass C, decal=True, base: si05_b04)
  4. si-w05-flora-golden-leaf-carpet-v3  (32x32, 2x2, formClass C, decal=True, base: si05_b04)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/sky-island.json"
CAT_DIR = REPO_ROOT / "tiledata/world-objects/sky_island/si05_golden_aether_cloud_forest_ecosystem"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-5px chunky pixel cluster (never 1px salt-and-pepper)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def grounded_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2) -> None:
    """Paint an opaque 2px grounded contact shadow on NON-decal solid items only."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                edge_dist = min(dx - inset, (w - inset - 1) - dx)
                tone = 1 if (dy == h - 1 and (px // 3) % 2 == 1) or edge_dist < 2 or ((px // 4 + dy) % 3 == 0) else 0
                c.P(px, py, "ink", tone)


def sculpt_marble_mass(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    top_mat: str = "white",
    front_mat: str = "coolwhite",
    shd_mat: str = "stone",
    tt: int = 5,
    ft: int = 3,
    seed: int = 1,
) -> None:
    """Sculpt a stepped 3/4 sky-marble boulder block with clear horizontal top plane & bevel."""
    nt = c.ramp_len(top_mat)
    nf = c.ramp_len(front_mat)
    ns = c.ramp_len(shd_mat)
    hi = min(nt - 1, tt + 1)

    for dy in range(top_h):
        inset = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        rw = max(2, w - inset * 2)
        c.F(
            x + inset,
            y + dy,
            rw,
            1,
            lambda wx, wy, lx, ly: tex_cluster(wx, wy, top_mat, tt, s=seed + 13, scale=2, amt=0.38),
        )
    if w >= 5 and top_h >= 2:
        stamp_pad(c, x + 1, y + 1, max(2, (w * 2) // 5), max(2, top_h // 2), top_mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), top_mat, hi)

    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        rw = max(2, w - inset_l - inset_r)
        use_shd = dy >= front_h - 2
        m = shd_mat if use_shd else front_mat
        bt = max(1, min((ns if use_shd else nf) - 2, ft - (1 if dy >= front_h // 2 else 0)))
        c.F(
            x + inset_l,
            y + top_h + dy,
            rw,
            1,
            lambda wx, wy, lx, ly, mm=m, b=bt: tex_cluster(wx, wy, mm, b, s=seed + 31, scale=2, amt=0.38),
        )

    if front_h >= 2:
        c.HL(x + 1, y + top_h, max(2, w - 2), shd_mat, max(1, min(ns - 2, ft)))
        rw = max(2, w // 4)
        for dy in range(1, max(2, front_h - 1)):
            for dx in range(rw):
                px = x + w - rw - 1 + dx
                py = y + top_h + dy
                c.P(px, py, shd_mat, 1 if (dx + dy) % 3 == 0 else 2)


def paint_golden_moss(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, gold: bool = True, seed: int = 7) -> None:
    """Paint a stepped 3/4 emerald-and-golden sky-moss pad overhanging marble edges."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and ((dx == 0 and dy == 0) or (dx == w - 1 and dy == h - 1)):
                continue
            bx, by = (x + dx) // 2, (y + dy) // 2
            r = h32(bx, by, seed) % 5
            if gold and dy < max(2, (h + 1) // 2) and dx < (w * 3) // 4 and r in (0, 1, 2):
                c.P(x + dx, y + dy, "yellow" if r != 2 else "orange", 4 if dy == 0 else 3)
            else:
                c.P(x + dx, y + dy, "moss" if r % 2 == 0 else "foliage", 4 if dy == 0 else (3 if dy < h - 1 else 2))
    c.HL(x + 1, y + h, max(2, w - 2), "foliage", 1)


def paint_aether_prism(
    c: MaterialCanvas,
    cx: int,
    base_y: int,
    w: int,
    h: int,
    *,
    tilt: int = 0,
    seed: int = 19,
) -> None:
    """Sculpt a 3/4 hexagonal glowing cyan-azure crystal prism with top facet & inner core glow."""
    top_y = base_y - h
    cap_h = max(3, min(4, h // 3 + 1))
    cap_cx = cx + tilt
    for dy in range(cap_h):
        span = max(1, (w // 2) - (1 if dy in (0, cap_h - 1) and w >= 5 else 0))
        for dx in range(-span, span + 1):
            mat = "teal" if dx <= 0 else "blue"
            tone = 5 if (dx <= 0 and dy <= 1) else 4
            c.P(cap_cx + dx, top_y + dy, mat, tone)
    c.P(cap_cx - 1, top_y + 1, "white", 6)
    c.P(cap_cx, top_y + 1, "teal", 5)

    body_h = max(2, h - cap_h + 1)
    for dy in range(body_h):
        u = dy / max(1, body_h - 1)
        row_cx = int(round(cap_cx * (1.0 - u) + cx * u))
        half = w // 2
        for dx in range(-half, -half + w):
            px = row_cx + dx
            py = top_y + cap_h + dy - 1
            frac = (dx + half) / max(1, w - 1)
            j = h32(px // 2, py // 2, seed) % 3
            if frac < 0.34:
                c.P(px, py, "teal", 5 if dy < body_h // 2 and j != 0 else 4)
            elif frac < 0.68:
                c.P(px, py, "blue" if j == 0 else "teal", 4 if dy < body_h - 2 else 3)
            else:
                c.P(px, py, "blue", 2 if dy < body_h - 2 else 1)

    for dx in range(-w // 2 - 1, w // 2 + 2):
        gx, gy = cx + dx, base_y
        if c.on(gx, gy):
            c.P(gx, gy, "glass" if dx > 0 else "teal", 3 if dx > 0 else 4)


def paint_organic_lobe(
    c: MaterialCanvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    fn,
) -> None:
    """Paint an elliptical/scalloped 3/4 ground drift lobe (no boxy rectangle corners)."""
    for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            wobble = ((h32(x // 2, y // 2, int(cx * 7 + cy * 13)) % 5) - 2) * 0.08
            if dx * dx + dy * dy <= 1.0 + wobble:
                res = fn(x, y, dx, dy)
                if res is not None:
                    c.P(x, y, res[0], res[1])


def _leaf_shader(seed: int, tone_bias: int = 0):
    def _fn(x: int, y: int, dx: float, dy: float) -> tuple[str, int]:
        r = h32(x // 2, y // 2, seed) % 6
        if dy > 0.58:
            return ("cha" if r % 2 == 0 else "orange", max(1, 2 + tone_bias))
        if dy < -0.38 and dx < 0.45:
            return ("yellow", min(5, 5 + tone_bias))
        if r in (0, 1):
            return ("yellow", max(3, min(5, 4 + tone_bias)))
        if r in (2, 3):
            return ("orange", max(2, min(5, 4 + tone_bias)))
        return ("cha", max(2, min(6, 5 + tone_bias)))

    return _fn


def break_large_flat_runs(c: MaterialCanvas) -> None:
    """Break any uniform single-tone blocks with subtle +/-1 step 2px grain so fl <= 0.04."""
    for y in range(0, c.h, 2):
        for x in range(0, c.w, 2):
            g = c.get(x, y)
            if g is None or g[0] == "ink":
                continue
            mat, t = g
            same = 0
            for dy in range(-1, 3):
                for dx in range(-1, 3):
                    if c.get(x + dx, y + dy) == g:
                        same += 1
            if same >= 7:
                n = c.ramp_len(mat)
                nt = t - 1 if t >= n - 1 else (t + 1 if t <= 1 else (t + 1 if (x // 2 + y // 2) % 2 == 0 else t - 1))
                c.P(x, y, mat, max(0, min(n - 1, nt)))
                if c.get(x + 1, y) == g:
                    c.P(x + 1, y, mat, max(0, min(n - 1, nt)))


def cleanup_and_selout(c: MaterialCanvas, *, is_decal: bool = False) -> None:
    """Apply cluster cleanup and Derek Yu v3.1 top-left sunlit selective outline."""
    break_large_flat_runs(c)
    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    cx_mid, cy_mid = c.w * 0.50, c.h * 0.52
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] == "ink":
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if is_decal:
                if dn_e:
                    c.P(x, y, mat, max(1, min(tone, 1)))
                elif rt_e and not up_e and mat != "yellow":
                    c.P(x, y, mat, max(1, min(tone, tone - 1)))
                continue

            if mat in ("yellow", "orange", "teal") and (up_e or lf_e):
                continue
            if dn_e or (rt_e and not up_e and y >= cy_mid - 2):
                floor_t = 0 if y >= c.h - 5 else 1
                if mat in ("white", "coolwhite", "cream"):
                    c.P(x, y, "stone", floor_t + 1)
                else:
                    c.P(x, y, mat, min(tone, floor_t))
            elif rt_e and not up_e:
                if mat in ("white", "coolwhite"):
                    c.P(x, y, "coolwhite", min(tone, 2))
                else:
                    c.P(x, y, mat, min(tone, max(1, tone - 1)))


# ── Variant Builders ──────────────────────────────────────────────────────────


def build_rock_aether_marble_crag_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2, 48x48): Split canyon marble mesa (tall upper-right table + stepped left shelf + central prism fan)."""
    c = MaterialCanvas(48, 48, ramps)

    # Tall broad flat-topped upper-right marble mesa (8px horizontal 3/4 top plane!)
    sculpt_marble_mass(c, 20, 5, 24, 8, 15, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=201)
    # Upper-left stepped stone shoulder (occupying cell 0,0)
    sculpt_marble_mass(c, 3, 9, 16, 6, 11, top_mat="cream", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=207)

    # Lower-left forward marble ledge + lower-right terrace block (staggered Y-depth)
    sculpt_marble_mass(c, 4, 21, 21, 8, 14, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=213)
    sculpt_marble_mass(c, 26, 23, 19, 7, 12, top_mat="coolwhite", front_mat="stone", shd_mat="pavement", tt=4, ft=2, seed=219)

    # Glowing azure-cyan canyon fissure running diagonally between left shelf & right mesa
    c.R(19, 17, 5, 16, "blue", 2)
    c.R(20, 19, 3, 13, "teal", 4)
    stamp_pad(c, 26, 13, 6, 2, "yellow", 4)
    stamp_pad(c, 9, 29, 6, 2, "yellow", 4)

    # Radiating diagonal fan of 3 glowing cyan-blue aether prisms from the central canyon cleft + right crystal spur
    paint_aether_prism(c, 21, 21, 7, 14, tilt=-2, seed=223)   # Central tall prism leaning left (y=7..21)
    paint_aether_prism(c, 13, 17, 5, 11, tilt=-2, seed=227)   # Upper-left prism (y=6..17)
    paint_aether_prism(c, 25, 31, 6, 11, tilt=2, seed=233)    # Mid-cleft forward prism (y=20..31)
    paint_aether_prism(c, 37, 27, 5, 9, tilt=2, seed=239)     # Right terrace prism (y=18..27)

    # Velvet golden & emerald sky-moss pads
    paint_golden_moss(c, 24, 5, 11, 4, gold=True, seed=241)
    paint_golden_moss(c, 6, 21, 10, 4, gold=True, seed=247)
    paint_golden_moss(c, 30, 31, 9, 3, gold=False, seed=251)

    cleanup_and_selout(c, is_decal=False)
    grounded_shadow(c, 5, 43, 20, h=2)
    grounded_shadow(c, 26, 42, 18, h=2)
    return c


def build_rock_aether_marble_crag_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3, 48x48): Three-tier terraced marble altar crag with twin outer crystal spires."""
    c = MaterialCanvas(48, 48, ramps)

    # Wide central-back flat marble crown slab (8px horizontal 3/4 top deck)
    sculpt_marble_mass(c, 11, 5, 27, 8, 12, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=301)
    # Left-upper & right-upper flanking shoulders (ensuring cells 0,0 and 2,0 are richly sculpted)
    sculpt_marble_mass(c, 3, 12, 13, 6, 11, top_mat="cream", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=307)
    sculpt_marble_mass(c, 33, 11, 12, 6, 11, top_mat="coolwhite", front_mat="stone", shd_mat="pavement", tt=4, ft=2, seed=313)

    # Broad stepped mid-front marble apron & lower-left forward spur
    sculpt_marble_mass(c, 14, 18, 22, 7, 13, top_mat="white", front_mat="coolwhite", shd_mat="stone", tt=5, ft=3, seed=319)
    sculpt_marble_mass(c, 4, 27, 19, 7, 10, top_mat="white", front_mat="cream", shd_mat="stone", tt=5, ft=3, seed=325)
    sculpt_marble_mass(c, 25, 26, 19, 6, 12, top_mat="coolwhite", front_mat="stone", shd_mat="pavement", tt=4, ft=2, seed=331)

    # Glowing azure seam & golden trim veins
    c.R(15, 25, 16, 2, "blue", 3)
    c.R(21, 26, 6, 8, "teal", 4)
    stamp_pad(c, 17, 12, 8, 2, "yellow", 4)
    stamp_pad(c, 7, 34, 6, 2, "yellow", 4)

    # Twin outer crystal spires + central lower prism cluster
    paint_aether_prism(c, 9, 18, 6, 13, tilt=-1, seed=337)    # Tall upper-left spire (y=5..18)
    paint_aether_prism(c, 38, 19, 6, 12, tilt=2, seed=343)    # Tall upper-right spire (y=7..19)
    paint_aether_prism(c, 23, 30, 7, 11, tilt=0, seed=349)    # Central terrace prism (y=19..30)
    paint_aether_prism(c, 33, 34, 5, 9, tilt=1, seed=353)     # Front-right crystal spur (y=25..34)

    # Velvet golden & emerald sky-moss pads
    paint_golden_moss(c, 18, 5, 11, 4, gold=True, seed=359)
    paint_golden_moss(c, 5, 27, 9, 3, gold=True, seed=367)
    paint_golden_moss(c, 27, 37, 10, 3, gold=False, seed=373)

    cleanup_and_selout(c, is_decal=False)
    grounded_shadow(c, 5, 44, 18, h=2)
    grounded_shadow(c, 24, 44, 19, h=2)
    return c


def build_flora_golden_leaf_carpet_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2, 32x32 decal): Wind-eddy crescent ring drift around an open grassy hollow."""
    c = MaterialCanvas(32, 32, ramps)

    stamp_pad(c, 5, 11, 5, 3, "moss", 3)
    stamp_pad(c, 14, 24, 6, 3, "foliage", 2)
    stamp_pad(c, 21, 8, 5, 3, "moss", 3)

    # Organic C-shaped golden leaf ring curving along left + bottom + detached upper-right eddy swirl
    lobes = [
        (9.5, 7.0, 5.2, 3.2, 211, 0),
        (7.5, 12.5, 4.8, 3.8, 217, 0),
        (8.0, 18.5, 4.8, 3.6, 223, 0),
        (13.0, 23.5, 5.8, 3.5, 229, 0),
        (20.5, 23.5, 5.4, 3.3, 233, -1),
        (24.5, 19.0, 3.8, 2.8, 239, -1),
        (23.0, 7.5, 4.8, 3.2, 241, 0),
    ]
    for cx, cy, rx, ry, sd, tb in lobes:
        paint_organic_lobe(c, cx, cy, rx, ry, _leaf_shader(sd, tb))

    c.R(8, 5, 3, 2, "yellow", 5)
    c.R(6, 16, 3, 2, "yellow", 5)
    c.R(11, 22, 4, 2, "yellow", 5)
    c.R(21, 6, 3, 2, "yellow", 5)
    c.R(19, 25, 3, 2, "cha", 1)
    c.R(6, 13, 3, 2, "wood", 1)

    cleanup_and_selout(c, is_decal=True)
    return c


def build_flora_golden_leaf_carpet_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3, 32x32 decal): Twin parallel diagonal windrows of golden-amber celestial leaves."""
    c = MaterialCanvas(32, 32, ramps)

    stamp_pad(c, 13, 5, 5, 3, "foliage", 2)
    stamp_pad(c, 5, 22, 5, 3, "moss", 3)
    stamp_pad(c, 22, 20, 5, 3, "foliage", 2)

    lobes = [
        (8.0, 6.5, 5.0, 3.1, 311, 0),
        (15.0, 8.8, 5.4, 3.2, 317, 0),
        (22.5, 10.8, 5.0, 3.1, 323, -1),
        (24.5, 5.2, 3.2, 2.2, 329, 0),
        (8.5, 19.5, 5.0, 3.1, 337, 0),
        (15.5, 22.2, 5.6, 3.4, 343, 0),
        (23.0, 24.5, 5.0, 3.2, 349, -1),
    ]
    for cx, cy, rx, ry, sd, tb in lobes:
        paint_organic_lobe(c, cx, cy, rx, ry, _leaf_shader(sd, tb))

    c.R(6, 5, 3, 2, "yellow", 5)
    c.R(14, 7, 3, 2, "yellow", 5)
    c.R(7, 18, 3, 2, "yellow", 5)
    c.R(14, 21, 4, 2, "yellow", 5)
    c.R(22, 11, 3, 2, "cha", 1)
    c.R(23, 25, 3, 2, "wood", 1)

    cleanup_and_selout(c, is_decal=True)
    return c


BUILDERS = {
    "si-w05-rock-aether-marble-crag-v2": build_rock_aether_marble_crag_v2,
    "si-w05-rock-aether-marble-crag-v3": build_rock_aether_marble_crag_v3,
    "si-w05-flora-golden-leaf-carpet-v2": build_flora_golden_leaf_carpet_v2,
    "si-w05-flora-golden-leaf-carpet-v3": build_flora_golden_leaf_carpet_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str) -> Image.Image:
    """Clear any 16x16 cell where basePng has alpha.max() == 0 and verify non-mirror distinctness."""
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
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["si05_v02"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        is_decal = bool(item.get("decal"))
        base_png_path = CAT_DIR / item["basePng"]
        base_img = Image.open(base_png_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        if is_decal:
            has_ink = any(canvas.get(x, y) and canvas.get(x, y)[0] == "ink" for y in range(canvas.h) for x in range(canvas.w))
            assert not has_ink, f"Decal variant {item_id} must have zero foot_shadow / ink!"

        masked_img = apply_base_cell_mask(canvas.to_image(), base_img, item_id)
        arr = np.array(masked_img, dtype=np.uint8)
        trans_ratio = 1.0 - float((arr[:, :, 3] > 0).sum()) / float(arr.shape[0] * arr.shape[1])
        if is_decal:
            assert trans_ratio >= 0.35, f"Decal variant {item_id} transparent={trans_ratio:.2%} < 35%!"

        out_path = OUT_DIR / f"{item_id}.png"
        masked_img.save(out_path)
        generated[item_id] = arr
        by_variant_of.setdefault(item["variantOf"], []).append(item_id)
        print(f"Generated {out_path.name} ({masked_img.width}x{masked_img.height}, transparent={trans_ratio:.1%})")

    for base_id, sibs in by_variant_of.items():
        assert len(sibs) == 2, f"Expected 2 siblings for {base_id}, got {sibs}"
        a, b = generated[sibs[0]], generated[sibs[1]]
        assert not np.array_equal(a, b), f"{sibs[0]} == {sibs[1]}"
        assert not np.array_equal(a, np.fliplr(b)), f"{sibs[0]} is mirrored {sibs[1]}"


if __name__ == "__main__":
    main()
