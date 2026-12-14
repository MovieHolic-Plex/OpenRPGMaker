#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 variant generator for Beodeul Great Forest bd_eco_b111 (6 sprites).

Generates genuinely distinct sibling variants (-v2 & -v3) into pieces/:
  - bd-eco-fungi-parasol-tall-v2.png   (32x32, 2x2, formClass=A, decal=False)
  - bd-eco-fungi-parasol-tall-v3.png   (32x32, 2x2, formClass=A, decal=False)
  - bd-eco-flora-lily-valley-v2.png    (32x32, 2x2, formClass=C, decal=True)
  - bd-eco-flora-lily-valley-v3.png    (32x32, 2x2, formClass=C, decal=True)
  - bd-eco-flora-bellflower-v2.png     (32x32, 2x2, formClass=C, decal=True)
  - bd-eco-flora-bellflower-v3.png     (32x32, 2x2, formClass=C, decal=True)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

ECO_ROOT = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_ROOT / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_ROOT / "bd_eco_b111/pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def save_with_base_cell_mask(mc: MaterialCanvas, out_path: Path, base_rel: str) -> Path:
    """Enforce kitLook.ts fitsWhereBaseFits 16x16 cell mask against basePng before saving."""
    base_img = Image.open(ECO_ROOT / base_rel).convert("RGBA")
    img = mc.to_image()
    if img.size != base_img.size:
        raise ValueError(f"Size mismatch for {out_path.name}: got {img.size}, expected {base_img.size}")

    px = img.load()
    cols, rows = img.width // 16, img.height // 16
    for ry in range(rows):
        for rx in range(cols):
            box = (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)
            base_alpha_max = base_img.crop(box).getchannel("A").getextrema()[1]
            if base_alpha_max == 0:
                for y in range(ry * 16, (ry + 1) * 16):
                    for x in range(rx * 16, (rx + 1) * 16):
                        px[x, y] = (0, 0, 0, 0)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return out_path


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 15) -> None:
    """Chunky 2-8px stepped pixel pad with optional notched corners (zero smooth radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, t)


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel cluster (zero 1px speckles, zero smooth circles)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def contact_lr(c: MaterialCanvas, x: int, y: int, w: int, h: int = 1, *, mat: str = "oak_foliage", t: int = 0) -> None:
    """Subtle 1px lower-right leaf-tuck contact shadow on transparent pixels for walkable decal=True patches."""
    for dy in range(h):
        for dx in range(w):
            if not c.on(x + dx, y + dy):
                c.P(x + dx, y + dy, mat, t)


def carve_crevice(
    c: MaterialCanvas, x: int, y: int, w: int, h: int, tone: int = 1, mats: Sequence[str] | None = None
) -> None:
    """Darken an inter-lobe crease strictly on existing material pixels."""
    for dy in range(h):
        for dx in range(w):
            cur = c.get(x + dx, y + dy)
            if cur is not None and (mats is None or cur[0] in mats):
                c.P(x + dx, y + dy, cur[0], min(cur[1], tone))


def seal_pinholes(c: MaterialCanvas, fill_mat: str, fill_t: int) -> None:
    """Eliminate accidental 1px enclosed interior transparent pinholes while keeping outer notches crisp."""
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            if not c.on(x, y):
                nbrs = sum(1 for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if c.on(x + ox, y + oy))
                if nbrs >= 3:
                    c.P(x, y, fill_mat, fill_t)


# ═══════════════════════════════════════════════════════════════════════════
# 1. bd-eco-fungi-parasol-tall (-v2 & -v3)
#    Base ref: bd_eco_b87/pieces/bd-eco-fungi-parasol-tall.png (32x32, 2x2)
# ═══════════════════════════════════════════════════════════════════════════


def draw_moss_bed(mc: MaterialCanvas, tufts: Sequence[tuple[int, int, int, int, str, int]], shadow_y: int) -> None:
    """Build a jagged stepped 3/4 forest-floor moss & humus bed with grounded contact shadow."""
    for idx, (cx, cy, w, h, mat, tone) in enumerate(tufts):
        paint_tuft(mc, cx, cy, w, h, mat, tone, shape=idx)
    xs = [x for x in range(mc.w) if any(mc.on(x, y) for y in range(max(0, shadow_y - 3), min(mc.h, shadow_y + 1)))]
    if xs:
        x0, x1 = min(xs), max(xs)
        for px in range(x0 + 1, x1):
            if not mc.on(px, shadow_y):
                mc.P(px, shadow_y, "oak_foliage", 0)
            elif shadow_y + 1 < mc.h and not mc.on(px, shadow_y + 1) and (px - x0) % 5 != 0:
                mc.P(px, shadow_y + 1, "oak_foliage", 0)


def draw_parasol_mushroom(
    mc: MaterialCanvas,
    stem_x: int,
    base_y: int,
    cap_cx: int,
    cap_cy: int,
    rx: int,
    ry: int,
    ring_y: int,
    curve_dx: float,
) -> None:
    """Sculpt a tall slender-stemmed 3/4 parasol mushroom with double ring & stepped scaly umbo cap."""
    top_y = cap_cy + 1
    span_y = max(1, base_y - top_y)
    shaft_w = 3 if rx >= 8 else 2
    ring_ix0 = stem_x - shaft_w // 2
    for py in range(top_y, base_y + 1):
        v = (py - top_y) / float(span_y)
        cx_s = stem_x + curve_dx * math.sin(v * math.pi)
        cur_w = shaft_w + (1 if v > 0.86 else 0)
        ix0 = int(round(cx_s - (cur_w - 1) * 0.5))
        if py == ring_y:
            ring_ix0 = ix0
        band = ((py // 2) % 3 == 1) and (0.40 < v < 0.85)
        for dx in range(cur_w):
            rel = dx / max(1.0, float(cur_w - 1))
            if py <= top_y + 2 or py == ring_y + 1:
                mc.P(ix0 + dx, py, "birch_cream", 1 if rel >= 0.45 else 2)
            elif band and rel >= 0.35:
                mc.P(ix0 + dx, py, "red_cedar", 5 if rel < 0.65 else 4)
            else:
                mc.P(ix0 + dx, py, "birch_cream", 5 if rel < 0.35 else (4 if rel < 0.75 else 2))

    ring_w = shaft_w + 2
    for dx in range(ring_w):
        rel = dx / max(1.0, float(ring_w - 1))
        mc.P(ring_ix0 - 1 + dx, ring_y - 1, "birch_cream", 6 if rel < 0.4 else (4 if rel < 0.78 else 2))
        mc.P(ring_ix0 - 1 + dx, ring_y, "birch_cream", 4 if rel < 0.4 else (3 if rel < 0.78 else 1))

    # Stepped beveled 3/4 parasol canopy (stacked notched horizontal tiers — zero smooth circle domes)
    cap_pts: set[tuple[int, int]] = set()
    for dy in range(-ry, ry + 1):
        ay = abs(dy) / max(1.0, float(ry))
        step_in = 0 if ay <= 0.38 else (2 if ay <= 0.76 else max(3, rx // 2))
        if dy > 0 and ay <= 0.76:
            step_in = max(0, step_in - 1)
        for dx in range(-rx + step_in, rx - step_in + 1):
            if dy == ry and ((dx + cap_cx) // 3) % 2 == 1 and abs(dx) > rx // 2:
                continue
            px, py = cap_cx + dx, cap_cy + dy
            if 0 <= px < mc.w and 0 <= py < mc.h:
                cap_pts.add((px, py))
    # Subtle 4px central umbo crown bump
    for dx in range(-2, 3):
        if 0 <= cap_cx + dx < mc.w and 0 <= cap_cy - ry - 1 < mc.h:
            cap_pts.add((cap_cx + dx, cap_cy - ry - 1))

    for px, py in cap_pts:
        dx, dy = px - cap_cx, py - cap_cy
        nx, ny = dx / max(1.0, float(rx)), dy / max(1.0, float(ry))
        is_bot, is_rt = (px, py + 1) not in cap_pts, (px + 1, py) not in cap_pts
        if is_bot and dy >= 1:
            mc.P(px, py, "birch_cream", 2 if (dx < 0 and px % 2 == 0) else 1)
        elif py == cap_cy + ry - 1 and abs(nx) < 0.72 and dy >= 2:
            mc.P(px, py, "birch_cream", 3 if dx < 0 else 2)
        else:
            lit = -0.55 * nx - 0.65 * ny
            t = (
                2
                if (is_rt and nx > 0.55 and ny > -0.1)
                else (6 if lit > 0.35 else (5 if lit > -0.08 else (4 if lit > -0.45 else 3)))
            )
            mc.P(px, py, "birch_cream", t)

    umbo_y = cap_cy - max(1, ry // 2)
    for dy in range(-1, 2):
        for dx in range(-3, 4):
            if abs(dx) + abs(dy) <= 3 and (cap_cx + dx, umbo_y + dy) in cap_pts:
                sun = dx <= -1 and dy <= 0
                mc.P(
                    cap_cx + dx,
                    umbo_y + dy,
                    "red_cedar" if sun else "oak_bark",
                    4 if sun else (1 if (dx >= 2 or dy >= 1) else 2),
                )

    for ox, oy, sw, sh, smat, st in (
        (-rx + 3, 0, 2, 2, "red_cedar", 4),
        (-rx // 2, -ry // 2 + 1, 2, 2, "red_cedar", 3),
        (rx // 2 - 1, -ry // 2 + 1, 2, 2, "oak_bark", 2),
        (-rx // 2 - 1, 2, 3, 2, "red_cedar", 3),
        (0, 2, 3, 2, "oak_bark", 2),
        (rx // 2, 1, 2, 2, "oak_bark", 1),
    ):
        for sdy in range(sh):
            for sdx in range(sw):
                qx, qy = cap_cx + ox + sdx, cap_cy + oy + sdy
                if (qx, qy) in cap_pts and (qx, qy + 1) in cap_pts:
                    mc.P(qx, qy, smat, st)


def draw_parasol_drumstick_bud(mc: MaterialCanvas, cx: int, base_y: int) -> None:
    """Sculpt a compact young unopened 'drumstick' parasol bud sprouting from foreground moss."""
    for py in range(base_y - 5, base_y + 1):
        mc.P(cx - 1, py, "birch_cream", 5 if py < base_y else 4)
        mc.P(cx, py, "birch_cream", 2 if py < base_y else 1)
    # Chunky 5x5 stepped ovoid brown-and-cream bud head
    pad(mc, cx - 2, base_y - 9, 5, 5, "birch_cream", 5, notch=15)
    mc.R(cx - 1, base_y - 9, 3, 2, "red_cedar", 4)
    mc.R(cx, base_y - 8, 2, 2, "oak_bark", 2)
    mc.R(cx + 1, base_y - 6, 2, 2, "birch_cream", 2)
    mc.R(cx - 1, base_y - 5, 3, 1, "birch_cream", 1)


def build_parasol_tall_v2() -> MaterialCanvas:
    """Variant B: Tall right-center hero parasol + mid-left companion + foreground young drumstick bud."""
    mc = MaterialCanvas(32, 32, RAMPS)
    draw_moss_bed(
        mc,
        [
            (9, 24, 9, 4, "moss_olive", 3),
            (5, 25, 6, 4, "moss_olive", 4),
            (17, 25, 11, 4, "moss_olive", 2),
            (25, 26, 8, 4, "moss_olive", 3),
            (9, 27, 9, 4, "oak_foliage", 2),
            (16, 28, 11, 4, "oak_foliage", 1),
            (23, 28, 9, 4, "oak_foliage", 1),
            (6, 24, 5, 3, "moss_olive", 5),
            (13, 27, 8, 3, "oak_foliage", 0),
            (21, 28, 7, 3, "oak_foliage", 0),
        ],
        shadow_y=30,
    )
    draw_parasol_mushroom(mc, stem_x=20, base_y=27, cap_cx=20, cap_cy=7, rx=9, ry=4, ring_y=14, curve_dx=0.8)
    draw_parasol_mushroom(mc, stem_x=9, base_y=26, cap_cx=9, cap_cy=14, rx=6, ry=3, ring_y=20, curve_dx=-0.5)
    draw_parasol_drumstick_bud(mc, cx=15, base_y=28)
    paint_tuft(mc, 7, 27, 4, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 14, 29, 4, 2, "oak_foliage", 2, shape=2)
    paint_tuft(mc, 24, 28, 4, 2, "moss_olive", 3, shape=0)
    return mc


def build_parasol_tall_v3() -> MaterialCanvas:
    """Variant C: Staggered 3-tier parasol canopy stand (central high umbrella + left & right lower siblings)."""
    mc = MaterialCanvas(32, 32, RAMPS)
    draw_moss_bed(
        mc,
        [
            (10, 24, 9, 4, "moss_olive", 3),
            (16, 24, 10, 4, "moss_olive", 2),
            (23, 25, 9, 4, "moss_olive", 3),
            (6, 26, 7, 4, "moss_olive", 4),
            (9, 27, 9, 4, "oak_foliage", 2),
            (16, 28, 12, 4, "oak_foliage", 1),
            (24, 28, 8, 4, "oak_foliage", 1),
            (5, 25, 4, 3, "moss_olive", 5),
            (15, 27, 9, 3, "oak_foliage", 0),
        ],
        shadow_y=30,
    )
    draw_parasol_mushroom(mc, stem_x=15, base_y=25, cap_cx=15, cap_cy=7, rx=9, ry=4, ring_y=14, curve_dx=-0.3)
    draw_parasol_mushroom(mc, stem_x=7, base_y=28, cap_cx=7, cap_cy=16, rx=5, ry=3, ring_y=22, curve_dx=-0.3)
    draw_parasol_mushroom(mc, stem_x=23, base_y=28, cap_cx=23, cap_cy=14, rx=7, ry=3, ring_y=21, curve_dx=0.5)
    paint_tuft(mc, 11, 28, 4, 2, "moss_olive", 3, shape=2)
    paint_tuft(mc, 19, 28, 4, 2, "oak_foliage", 2, shape=1)
    paint_tuft(mc, 26, 28, 4, 2, "moss_olive", 3, shape=0)
    return mc


# ═══════════════════════════════════════════════════════════════════════════
# 2. bd-eco-flora-lily-valley (-v2 & -v3) — walkable decal=True (NO box shadow!)
#    Base ref: bd_eco_b82/pieces/bd-eco-flora-lily-valley.png (32x32, 2x2)
# ═══════════════════════════════════════════════════════════════════════════


def broad_dark_leaf(
    c: MaterialCanvas,
    pts: Sequence[tuple[int, int]],
    *,
    max_w: int = 4,
    lit_left: bool = True,
    bright_rib: bool = False,
) -> None:
    """Sculpt a broad, glossy dark-green elliptic-lanceolate Convallaria leaf blade in 3/4."""
    total = max(1, len(pts) - 1)
    for idx, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for k in range(steps + 1):
            prog = (idx + k / steps) / total
            px = round(x0 + (x1 - x0) * k / steps)
            py = round(y0 + (y1 - y0) * k / steps)
            bw = max_w if 0.18 <= prog <= 0.72 else max(2, max_w - 1)
            if prog > 0.88:
                bw = 2
            if lit_left:
                c.HL(px, py, bw, "lush_green", 4 if (bright_rib and 0.22 <= prog <= 0.65) else 3)
                c.HL(px, py + 1, bw, "oak_foliage", 3 if bright_rib else 2)
                if bw >= 3:
                    c.P(px + bw - 1, py + 1, "pine_teal", 1)
                    c.HL(px + 1, py + 2, bw - 1, "oak_foliage", 1)
            else:
                c.HL(px, py, bw, "oak_foliage", 3)
                c.HL(px, py + 1, bw, "pine_teal", 2)
                if bw >= 3:
                    c.P(px, py, "lush_green", 3)
                    c.HL(px + 1, py + 2, bw - 1, "oak_foliage", 1)


def white_bell_bloom(c: MaterialCanvas, x: int, y: int, *, large: bool = True) -> None:
    """Chunky 3x3 / 3x2 pendulous white Convallaria bell cup (sunlit top-left, cool pearl skirt)."""
    if large:
        c.R(x, y, 2, 2, "birch_cream", 6)
        c.P(x + 2, y, "roman_marble", 6)
        c.R(x + 1, y + 1, 2, 1, "roman_marble", 5)
        c.P(x, y + 2, "roman_marble", 6)
        c.R(x + 1, y + 2, 2, 1, "slate_stone", 4)
    else:
        c.R(x, y, 2, 1, "birch_cream", 6)
        c.P(x, y + 1, "roman_marble", 6)
        c.R(x + 1, y + 1, 2, 1, "slate_stone", 4)


def lily_valley_rosette(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    *,
    arch_dx: int = 1,
    hero: bool = True,
) -> None:
    """One 3/4 broad-leaf Convallaria rosette + arching stem of separated hanging white bells."""
    pad(c, cx - 5, cy - 5, 11, 8, "oak_foliage", 1, notch=15)
    w_leaf = 5 if hero else 4
    broad_dark_leaf(c, [(cx - 1, cy), (cx - 4, cy - 3), (cx - 7, cy - 6)], max_w=w_leaf, lit_left=True, bright_rib=hero)
    broad_dark_leaf(c, [(cx + 1, cy), (cx + 4, cy - 3), (cx + 6, cy - 5)], max_w=4, lit_left=False)
    broad_dark_leaf(c, [(cx - 2, cy + 1), (cx - 5, cy + 1), (cx - 7, cy + 2)], max_w=3, lit_left=True)
    if hero:
        broad_dark_leaf(c, [(cx + 1, cy + 1), (cx + 4, cy + 2), (cx + 6, cy + 3)], max_w=3, lit_left=False)
    c.R(cx - 1, cy, 3, 2, "oak_foliage", 0)
    contact_lr(c, cx - 3, cy + 3, 9, 1, mat="oak_foliage", t=0)

    s0 = (cx, cy - 1)
    s1 = (cx + arch_dx, cy - 5)
    s2 = (cx + arch_dx * 4, cy - 8)
    s3 = (cx + arch_dx * 7, cy - 8)
    for (x0, y0), (x1, y1) in ((s0, s1), (s1, s2), (s2, s3)):
        c.line(x0, y0, x1, y1, "lush_green", 5)
        c.line(x0, y0 + 1, x1, y1 + 1, "oak_foliage", 2)

    b_offs = (
        ((1, -4, True), (4, -6, True), (7, -7, False))
        if arch_dx > 0
        else ((-3, -4, True), (-6, -6, True), (-9, -7, False))
    )
    for ox, oy, lg in b_offs:
        bx, by = cx + ox, cy + oy
        c.P(bx + 1, by - 1, "lush_green", 4)
        white_bell_bloom(c, bx, by, large=lg)


def build_lily_valley_v2() -> MaterialCanvas:
    """Variant B: Diagonal woodland drift with staggered X-offsets & inward/left-sweeping bell racemes."""
    c = MaterialCanvas(32, 32, RAMPS)
    for mx, my, mw, mh, mat, t in (
        (13, 8, 12, 7, "oak_foliage", 1),
        (4, 12, 12, 7, "pine_teal", 1),
        (15, 18, 12, 8, "oak_foliage", 1),
        (3, 21, 12, 7, "pine_teal", 1),
    ):
        pad(c, mx, my, mw, mh, mat, t, notch=15)

    lily_valley_rosette(c, 20, 11, arch_dx=-1, hero=True)
    lily_valley_rosette(c, 10, 15, arch_dx=1, hero=False)
    carve_crevice(c, 15, 11, 3, 6, 1, mats=("lush_green", "pine_teal", "oak_foliage"))
    lily_valley_rosette(c, 23, 22, arch_dx=-1, hero=True)
    carve_crevice(c, 13, 20, 3, 6, 0, mats=("lush_green", "pine_teal", "oak_foliage"))
    lily_valley_rosette(c, 8, 25, arch_dx=1, hero=False)
    seal_pinholes(c, "oak_foliage", 1)
    return c


def build_lily_valley_v3() -> MaterialCanvas:
    """Variant C: Outward-fountain 5-rosette woodland clearing ring (flat decal=True, zero box shadow)."""
    c = MaterialCanvas(32, 32, RAMPS)
    for mx, my, mw, mh, mat, t in (
        (9, 8, 13, 7, "oak_foliage", 1),
        (3, 14, 12, 7, "pine_teal", 1),
        (16, 14, 12, 7, "oak_foliage", 1),
        (5, 21, 11, 7, "oak_foliage", 1),
        (15, 21, 12, 7, "pine_teal", 1),
    ):
        pad(c, mx, my, mw, mh, mat, t, notch=15)

    lily_valley_rosette(c, 14, 11, arch_dx=1, hero=True)
    lily_valley_rosette(c, 11, 17, arch_dx=-1, hero=False)
    lily_valley_rosette(c, 21, 17, arch_dx=1, hero=False)
    carve_crevice(c, 14, 15, 4, 5, 0, mats=("lush_green", "pine_teal", "oak_foliage"))
    lily_valley_rosette(c, 9, 25, arch_dx=1, hero=True)
    lily_valley_rosette(c, 22, 25, arch_dx=-1, hero=False)
    seal_pinholes(c, "oak_foliage", 1)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 3. bd-eco-flora-bellflower (-v2 & -v3) — walkable decal=True (NO box shadow!)
#    Base ref: bd_eco_b28/pieces/bd-eco-flora-bellflower.png (32x32, 2x2)
# ═══════════════════════════════════════════════════════════════════════════


def paint_bell_rosette(c: MaterialCanvas, cx: int, cy: int, *, large: bool = True) -> None:
    """Walkable 3/4 basal deep-green bellflower leaf rosette (sel-out top-left, 1-2px LR leaf tuck)."""
    r = 5 if large else 4
    c.R(cx + 1, cy + 2, r, 2, "oak_foliage", 0)
    c.R(cx - 2, cy + 3, 3, 1, "oak_foliage", 0)

    pad(c, cx - r, cy - 2, r, 3, "oak_foliage", 3, notch=5)
    c.R(cx - r + 1, cy - 2, max(2, r - 2), 2, "oak_foliage", 4)
    pad(c, cx + 1, cy - 2, r - 1, 3, "oak_foliage", 2, notch=10)
    c.R(cx + 1, cy - 2, 2, 2, "oak_foliage", 3)
    pad(c, cx - r + 1, cy + 1, r, 3, "oak_foliage", 2, notch=4)
    c.R(cx - r + 2, cy + 1, 2, 2, "oak_foliage", 3)
    pad(c, cx, cy + 1, r, 3, "oak_foliage", 1, notch=8)
    c.R(cx, cy + 1, 2, 2, "oak_foliage", 2)
    c.R(cx - 1, cy - 1, 3, 2, "oak_foliage", 1)


def paint_nodding_bell(
    c: MaterialCanvas,
    sx: int,
    sy: int,
    bx: int,
    by: int,
    *,
    large: bool = True,
) -> None:
    """Arching 2px green flower stalk + nodding 3/4 violet-blue bellflower cup."""
    apex_y = by - 1
    for py in range(apex_y, sy + 1):
        c.P(sx, py, "oak_foliage", 4 if py < sy - 1 else 3)
        c.P(sx + 1, py, "oak_foliage", 2 if py < sy - 1 else 1)
    x_lo, x_hi = min(sx, bx), max(sx, bx)
    c.R(x_lo, apex_y, x_hi - x_lo + 2, 2, "oak_foliage", 3)
    c.HL(x_lo, apex_y, x_hi - x_lo + 1, "oak_foliage", 4)

    c.R(bx, by, 2, 2, "oak_foliage", 3)
    c.P(bx + 1, by + 1, "oak_foliage", 1)

    if large:
        c.R(bx, by + 1, 3, 2, "wisteria_violet", 5)      # Lit periwinkle upper dome (#7a92c0)
        c.R(bx, by + 1, 2, 1, "spring_water", 5)         # Crisp 2px sky-blue top-left catchlight (#80b0dc)
        c.R(bx + 1, by + 2, 3, 2, "wisteria_violet", 3)  # Rich woodland violet-indigo bell body (#524cb1)
        c.R(bx - 1, by + 3, 2, 2, "wisteria_violet", 3)  # Flared lower-left bell petal lobe
        c.R(bx + 2, by + 3, 2, 2, "wisteria_violet", 3)  # Flared lower-right bell petal lobe
        c.R(bx, by + 3, 2, 1, "wisteria_violet", 5)      # Mid-bell ridge highlight
        c.R(bx, by + 4, 2, 1, "fungi_berry", 5)          # 2px cream inner bell throat (#fff0c0)
        c.P(bx + 2, by + 4, "spring_water", 1)           # Subtle deep bell-mouth interior shadow (#1c4a44)
    else:
        c.R(bx, by + 1, 2, 2, "wisteria_violet", 5)
        c.R(bx + 1, by + 1, 2, 2, "wisteria_violet", 3)
        c.R(bx, by + 2, 3, 2, "wisteria_violet", 3)
        c.R(bx, by + 3, 2, 1, "fungi_berry", 5)


def build_bellflower_v2() -> MaterialCanvas:
    """Variant B: Asymmetric crescent drift sweeping from upper-right bouquet to lower-left clump."""
    c = MaterialCanvas(32, 32, RAMPS)
    paint_bell_rosette(c, 21, 10, large=True)
    paint_bell_rosette(c, 13, 12, large=False)
    paint_bell_rosette(c, 8, 18, large=True)
    paint_bell_rosette(c, 23, 21, large=False)
    paint_bell_rosette(c, 13, 24, large=True)

    c.R(17, 8, 2, 2, "oak_foliage", 5)
    c.R(9, 10, 2, 2, "oak_foliage", 5)
    c.R(4, 16, 2, 2, "oak_foliage", 4)
    c.R(9, 22, 2, 2, "oak_foliage", 4)

    paint_nodding_bell(c, 21, 9, 18, 3, large=True)      # Upper-right hero bell nodding left
    paint_nodding_bell(c, 22, 9, 25, 4, large=False)     # Upper-right side bud nodding right
    paint_nodding_bell(c, 13, 11, 10, 5, large=True)     # Upper-left-center nodding bell
    paint_nodding_bell(c, 8, 17, 5, 11, large=True)      # Mid-left outward nodding bell
    paint_nodding_bell(c, 9, 17, 12, 13, large=False)    # Mid-center nodding bud
    paint_nodding_bell(c, 23, 20, 25, 14, large=True)    # Lower-right nodding bell
    paint_nodding_bell(c, 13, 23, 10, 18, large=True)    # Foreground-left hero bell
    paint_nodding_bell(c, 14, 23, 17, 18, large=False)   # Foreground-center secondary bud
    return c


def build_bellflower_v3() -> MaterialCanvas:
    """Variant C: Twin-bouquet woodland meadow patch separated by a diagonal grass breather."""
    c = MaterialCanvas(32, 32, RAMPS)
    # Upper-left bouquet (3 compact overlapping rosettes)
    paint_bell_rosette(c, 9, 10, large=True)
    paint_bell_rosette(c, 16, 13, large=True)
    paint_bell_rosette(c, 8, 19, large=False)
    # Lower-right bouquet (3 overlapping rosettes cradling the bells cleanly)
    paint_bell_rosette(c, 24, 12, large=False)
    paint_bell_rosette(c, 22, 20, large=True)
    paint_bell_rosette(c, 14, 25, large=True)

    c.R(5, 8, 2, 2, "oak_foliage", 5)
    c.R(12, 11, 2, 2, "oak_foliage", 4)
    c.R(18, 18, 2, 2, "oak_foliage", 5)
    c.R(10, 23, 2, 2, "oak_foliage", 4)

    paint_nodding_bell(c, 9, 9, 6, 3, large=True)        # Upper-left tall nodding bell
    paint_nodding_bell(c, 16, 12, 13, 6, large=True)     # Upper-center nodding bell
    paint_nodding_bell(c, 24, 11, 25, 6, large=False)    # Upper-right compact bud
    paint_nodding_bell(c, 8, 18, 5, 13, large=True)      # Mid-left nodding bell
    paint_nodding_bell(c, 22, 19, 19, 14, large=True)    # Center-right tall hero bell
    paint_nodding_bell(c, 23, 19, 25, 15, large=True)    # Far-right nodding bell
    paint_nodding_bell(c, 14, 24, 11, 18, large=True)    # Foreground-center nodding bell
    paint_nodding_bell(c, 15, 24, 17, 20, large=False)   # Foreground small bud
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("bd-eco-fungi-parasol-tall-v2.png", build_parasol_tall_v2(), "bd_eco_b87/pieces/bd-eco-fungi-parasol-tall.png"),
        ("bd-eco-fungi-parasol-tall-v3.png", build_parasol_tall_v3(), "bd_eco_b87/pieces/bd-eco-fungi-parasol-tall.png"),
        ("bd-eco-flora-lily-valley-v2.png", build_lily_valley_v2(), "bd_eco_b82/pieces/bd-eco-flora-lily-valley.png"),
        ("bd-eco-flora-lily-valley-v3.png", build_lily_valley_v3(), "bd_eco_b82/pieces/bd-eco-flora-lily-valley.png"),
        ("bd-eco-flora-bellflower-v2.png", build_bellflower_v2(), "bd_eco_b28/pieces/bd-eco-flora-bellflower.png"),
        ("bd-eco-flora-bellflower-v3.png", build_bellflower_v3(), "bd_eco_b28/pieces/bd-eco-flora-bellflower.png"),
    ]
    for fname, canvas, base_rel in targets:
        p = save_with_base_cell_mask(canvas, OUT_DIR / fname, base_rel)
        print(f"Wrote {p}")


if __name__ == "__main__":
    main()
