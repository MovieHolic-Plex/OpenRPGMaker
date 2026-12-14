#!/usr/bin/env python3
"""Beodeul Great Forest variant micro-batch bd_eco_b107 generator (6 sprites = 3 species x v2/v3).

Targets:
  - bd-eco-rock-root-boulder-v2.png (48x48 = 3x3, variantOf bd-eco-rock-root-boulder, formClass=A)
  - bd-eco-rock-root-boulder-v3.png (48x48 = 3x3, variantOf bd-eco-rock-root-boulder, formClass=A)
  - bd-eco-rock-fern-cluster-v2.png (32x32 = 2x2, variantOf bd-eco-rock-fern-cluster, formClass=B)
  - bd-eco-rock-fern-cluster-v3.png (32x32 = 2x2, variantOf bd-eco-rock-fern-cluster, formClass=B)
  - bd-eco-rock-lichen-slab-v2.png  (32x32 = 2x2, variantOf bd-eco-rock-lichen-slab, formClass=B)
  - bd-eco-rock-lichen-slab-v3.png  (32x32 = 2x2, variantOf bd-eco-rock-lichen-slab, formClass=B)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

from PIL import Image

REPO = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_DIR = REPO / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_DIR / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"

STONE_TONES = (0, 2, 3, 4, 5)  # slate_stone indices matching canonical Beodeul slate ramp


def st(level: int) -> int:
    """Map logical 0..4 Beodeul stone brightness to slate_stone ramp indices (0, 2, 3, 4, 5)."""
    return STONE_TONES[max(0, min(4, level))]


def sculpt_boulder(
    mc: MaterialCanvas,
    top_rows: Sequence[tuple[int, int, int]],
    front_rows: Sequence[tuple[int, int, int]],
    *,
    split_x: int,
    seed: int = 1,
    top_bright: int = 4,
) -> None:
    """Faceted 3/4 angular-organic Beodeul slate volume with 35-45% top plane, bright bevel & sel-out."""
    n_top = len(top_rows)
    for idx, (y, x0, x1) in enumerate(top_rows):
        w = x1 - x0 + 1
        for x in range(x0, x1 + 1):
            dx = x - x0
            if idx == 0:
                lvl = max(2, top_bright - 1) if x <= split_x else 2
            elif idx == n_top - 1:
                lvl = top_bright if x <= split_x + 2 else max(2, top_bright - 1)
            elif x <= split_x and dx < (w * 3) // 5:
                _, raw = tex_cluster(x, y, "slate_stone", top_bright, s=seed, scale=3, amt=0.28)
                lvl = max(top_bright - 1, min(4, raw))
            elif x <= split_x + 3:
                lvl = max(2, top_bright - 1)
            else:
                lvl = 2 if dx < w - 2 else 1
            mc.P(x, y, "slate_stone", st(lvl))

    n_front = len(front_rows)
    for idx, (y, x0, x1) in enumerate(front_rows):
        for x in range(x0, x1 + 1):
            if idx == 0:
                lvl = 2 if x < x0 + 2 else (1 if x <= split_x + 1 else 0)
            elif idx == n_front - 1:
                lvl = 1 if x < split_x - 2 else 0
            elif x <= x0 + 2:
                lvl = 3 if idx < n_front // 2 else 2
            elif x <= split_x:
                _, raw = tex_cluster(x, y, "slate_stone", 2, s=seed + 5, scale=3, amt=0.30)
                lvl = max(1, min(3, raw))
            elif x < x1 - 2:
                _, raw = tex_cluster(x, y, "slate_stone", 1, s=seed + 9, scale=3, amt=0.26)
                lvl = max(0, min(2, raw))
            else:
                lvl = 0
            mc.P(x, y, "slate_stone", st(lvl))


def moss_lobe(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, cast: bool = True) -> None:
    """Crisp stepped Keyaki-style 3/4 moss tuft sub-lobe (zero radial blob rings, top-left lit)."""
    for dy in range(h):
        in_l = 1 if (dy in (0, h - 1) and w >= 5) else 0
        in_r = 1 if (dy == 0 and w >= 4) or (dy == h - 1 and w >= 5) else 0
        for dx in range(in_l, w - in_r):
            if dx + dy <= (w + h) // 4:
                t = 5
            elif dx < (w * 3) // 5 and dy < h - 2:
                t = 4
            elif dx < w - 2 and dy < h - 1:
                t = 3
            elif dx == w - 1 - in_r and dy >= h - 2:
                t = 1
            else:
                t = 2 if dy < h - 1 else 1
            mc.P(x + dx, y + dy, "oak_foliage", t)
    if w >= 5 and h >= 4:
        mc.R(x + 1, y, 2, 2, "oak_foliage", 5)
        mc.R(x, y + 1, 2, 2, "oak_foliage", 5)
        mc.R(x + 2, y + 1, 2, 2, "oak_foliage", 4)
    if cast:
        for dx in range(1, w):
            cur = mc.get(x + dx, y + h)
            if cur is not None and cur[0] == "slate_stone":
                mc.P(x + dx, y + h, "slate_stone", st(0 if dx >= w // 2 else 1))
            elif cur is not None and cur[0] == "oak_bark":
                mc.P(x + dx, y + h, "oak_bark", 0)
            elif cur is not None and cur[0] == "oak_foliage" and cur[1] >= 3:
                mc.P(x + dx, y + h, "oak_foliage", 1)


def moss_cluster(
    mc: MaterialCanvas,
    lobes: Sequence[tuple[int, int, int, int]],
    *,
    sprigs: Sequence[tuple[int, int]] = (),
    drips: Sequence[tuple[int, int, int]] = (),
) -> None:
    """Overlapping stepped 3D moss blanket with jagged upper-left sprigs & overhanging rock-lip tendrils."""
    for lx, ly, lw, lh in lobes:
        moss_lobe(mc, lx, ly, lw, lh, cast=True)
    for lx, ly, lw, lh in lobes[1:]:
        mc.R(lx + 1, ly + 1, max(2, lw - 3), max(2, lh - 2), "oak_foliage", 4)
        mc.R(lx + 1, ly, max(2, lw // 2), 2, "oak_foliage", 5)
    for sx, sy in sprigs:
        mc.R(sx, sy, 2, 2, "oak_foliage", 5)
        mc.P(sx + 1, sy + 1, "oak_foliage", 4)
    for dx, dy, dh in drips:
        for i in range(dh):
            mc.P(dx, dy + i, "oak_foliage", 3 if i == 0 else 2)
            mc.P(dx + 1, dy + i, "oak_foliage", 2 if i < dh - 1 else 1)
        cur = mc.get(dx + 1, dy + dh)
        if cur is not None and cur[0] == "slate_stone":
            mc.P(dx + 1, dy + dh, "slate_stone", st(0))


def paint_root_claw(
    mc: MaterialCanvas,
    rows: Sequence[tuple[int, int, int]],
    *,
    cast_right: bool = True,
) -> None:
    """Contiguous 3-5px 3/4 gnarly oak root gripping stone (45-deg top-left lit + 1px cast shadow)."""
    n = len(rows)
    for idx, (rx, ry, rw) in enumerate(rows):
        if cast_right:
            cur = mc.get(rx + rw, ry)
            if cur is not None and cur[0] == "slate_stone":
                mc.P(rx + rw, ry, "slate_stone", st(0 if cur[1] <= 3 else 1))
        for dx in range(rw):
            if dx == 0:
                t = 3 if idx < n - 2 else 2
            elif dx == 1 and rw >= 4:
                t = 3 if idx < n // 2 else 2
            elif dx < rw - 1:
                t = 2 if dx <= rw // 2 else 1
            else:
                t = 0
            mc.P(rx + dx, ry, "oak_bark", t)
        if idx == n - 1:
            for dx in range(1, rw):
                mc.P(rx + dx, ry, "oak_bark", 0)


def paint_toadstool(mc: MaterialCanvas, x: int, y: int, *, wide: bool = True) -> None:
    """Warm amber-orange woodland mushroom tucked inside a shaded root-boulder pocket (fungi_berry 2, 4, 5)."""
    cw = 4 if wide else 3
    mc.R(x, y, cw, 1, "fungi_berry", 4)
    mc.P(x, y, "fungi_berry", 5)
    mc.R(x, y + 1, cw, 1, "fungi_berry", 2)
    mc.P(x, y + 1, "fungi_berry", 4)
    mc.R(x + 1, y + 2, 2 if wide else 1, 2, "fungi_berry", 5)
    if wide:
        mc.P(x + 2, y + 3, "oak_bark", 1)


def hug_foot_shadow(mc: MaterialCanvas, x0: int, x1: int, y_min: int, *, mat: str = "oak_foliage", t: int = 0) -> None:
    """Grounded 1-2px contact shadow strictly hugging the bottom opaque silhouette."""
    drops: list[tuple[int, int]] = []
    for x in range(max(1, x0), min(mc.w - 1, x1)):
        bot = -1
        for y in range(y_min, mc.h - 2):
            if mc.on(x, y):
                bot = y
        if bot >= y_min:
            drops.append((x, bot))
    for x, bot in drops:
        if bot + 1 < mc.h and not mc.on(x, bot + 1):
            mc.P(x, bot + 1, mat, t)
        if bot + 2 < mc.h and not mc.on(x, bot + 2) and x0 + 3 <= x < x1 - 3:
            mc.P(x, bot + 2, mat, t)


def polish_canvas(mc: MaterialCanvas, y_max: int) -> None:
    """Close accidental 1px pinholes and remove isolated 1px single-tone confetti."""
    for _ in range(2):
        holes: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, y_max)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                valid = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid_g = [g for g in valid if g is not None]
                if len(valid_g) >= 3:
                    best = max(set(valid_g), key=valid_g.count)
                    holes.append((x, y, best[0], best[1]))
        for x, y, mat, t in holes:
            mc.P(x, y, mat, t)
    for _ in range(2):
        specks: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None or cur[0] == "fungi_berry":
                    continue
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid_g = [g for g in nbs if g is not None]
                if len(valid_g) >= 3 and all(g != cur for g in valid_g):
                    best = max(set(valid_g), key=valid_g.count)
                    specks.append((x, y, best[0], best[1]))
        for x, y, mat, t in specks:
            mc.P(x, y, mat, t)


def apply_base_cell_mask(img: Image.Image, base_png_rel: str) -> Image.Image:
    """Enforce fitsWhereBaseFits: clear any 16x16 cell where basePng is 100% transparent, and verify occupancy."""
    base = Image.open(ECO_DIR / base_png_rel).convert("RGBA")
    if img.size != base.size:
        raise ValueError(f"Size mismatch: got {img.size}, base {base.size} ({base_png_rel})")
    out = img.convert("RGBA")
    w, h = out.size
    base_alpha = base.getchannel("A")
    out_px = out.load()
    for ry in range(h // 16):
        for rx in range(w // 16):
            box = (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)
            _, bmax = base_alpha.crop(box).getextrema()
            if bmax == 0:
                for py in range(box[1], box[3]):
                    for px in range(box[0], box[2]):
                        out_px[px, py] = (0, 0, 0, 0)
            else:
                _, omax = out.getchannel("A").crop(box).getextrema()
                if omax == 0:
                    raise AssertionError(f"Variant left occupied base cell ({rx},{ry}) empty for {base_png_rel}")
    return out


# ==============================================================================
# 1. bd-eco-rock-root-boulder-v2 & v3 (48x48 = 3x3 tiles, formClass=A)
# ==============================================================================
def build_rock_root_boulder_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Broad sunlit upper-left 3/4 slate dome + upper-right moss/root saddle & diagonal root claws."""
    mc = MaterialCanvas(48, 48, ramps)

    # 1. Massive 3/4 faceted boulder (y=9..22 = 14px ~41% beveled top surface, y=23..42 = 20px fissured body)
    top_rows = [
        (9, 13, 33),
        (10, 10, 37),
        (11, 8, 39),
        (12, 7, 40),
        (13, 6, 41),
        (14, 6, 42),
        (15, 6, 42),
        (16, 6, 42),
        (17, 6, 42),
        (18, 6, 41),
        (19, 7, 41),
        (20, 7, 40),
        (21, 8, 39),
        (22, 9, 38),
    ]
    front_rows = [
        (23, 6, 42),
        (24, 6, 42),
        (25, 6, 42),
        (26, 6, 42),
        (27, 6, 42),
        (28, 6, 42),
        (29, 6, 42),
        (30, 5, 42),
        (31, 5, 42),
        (32, 5, 41),
        (33, 5, 41),
        (34, 6, 41),
        (35, 6, 41),
        (36, 6, 41),
        (37, 6, 40),
        (38, 7, 40),
        (39, 7, 39),
        (40, 8, 39),
        (41, 9, 38),
        (42, 11, 36),
    ]
    sculpt_boulder(mc, top_rows, front_rows, split_x=26, seed=19, top_bright=4)

    # Prominent sunlit upper-left 3/4 cream-slate & sage-slate table facets (distinct from base's right dome!)
    mc.R(10, 11, 13, 5, "slate_stone", st(4))
    mc.R(8, 15, 16, 5, "slate_stone", st(4))
    mc.R(9, 20, 15, 2, "slate_stone", st(4))
    mc.R(23, 12, 7, 7, "slate_stone", st(3))
    # Chiseled vertical slate facets, rock fracture seams & shaded root-hollow pocket at lower-left-center
    mc.R(7, 24, 5, 11, "slate_stone", st(3))
    mc.R(11, 25, 4, 8, "slate_stone", st(2))
    mc.R(15, 29, 10, 13, "slate_stone", st(0))
    mc.R(20, 25, 2, 8, "slate_stone", st(3))  # chiseled sunlit cleft arris inside shadow
    mc.R(26, 25, 7, 12, "slate_stone", st(2))
    mc.R(30, 27, 2, 7, "slate_stone", st(0))   # vertical granite fracture fissure
    mc.R(32, 28, 2, 6, "slate_stone", st(3))   # catchlight edge beside fissure
    mc.R(28, 34, 6, 1, "slate_stone", st(0))   # horizontal bedding crack
    mc.R(29, 35, 5, 1, "slate_stone", st(3))
    mc.R(34, 25, 6, 13, "slate_stone", st(1))

    # 2. Gnarled oak root saddle perched on upper-center-right shoulder (x=21..37, y=13..19)
    mc.R(22, 13, 13, 4, "oak_bark", 2)
    mc.R(21, 14, 9, 3, "oak_bark", 3)

    # Claw 1: Long diagonal root sweeping from upper-center across left rock shoulder down to bottom-left
    paint_root_claw(
        mc,
        [
            (19, 16, 4), (17, 17, 4), (15, 18, 4), (14, 19, 4), (12, 20, 4), (11, 21, 4),
            (10, 22, 4), (9, 23, 4), (9, 24, 4), (8, 25, 4), (8, 26, 4), (7, 27, 4),
            (7, 28, 4), (6, 29, 4), (6, 30, 4), (6, 31, 4), (5, 32, 4), (5, 33, 4),
            (5, 34, 4), (5, 35, 4), (5, 36, 4), (4, 37, 4), (4, 38, 4), (4, 39, 4),
            (4, 40, 4), (4, 41, 4), (4, 42, 4), (4, 43, 3),
        ],
    )
    # Claw 2: Central-left knotted root framing the left side of the toadstool hollow + lower fork
    paint_root_claw(
        mc,
        [
            (22, 17, 5), (21, 18, 5), (20, 19, 5), (19, 20, 5), (18, 21, 4), (17, 22, 4),
            (17, 23, 4), (16, 24, 4), (16, 25, 4), (15, 26, 4), (15, 27, 4), (14, 28, 4),
            (14, 29, 4), (14, 30, 4), (13, 31, 4), (13, 32, 4), (13, 33, 4), (13, 34, 4),
            (13, 35, 5), (12, 36, 5), (12, 37, 5), (12, 38, 4), (11, 39, 4), (11, 40, 4),
            (11, 41, 4), (11, 42, 4), (11, 43, 4), (12, 44, 3),
        ],
    )
    # Claw 3: Central-right heavy vertical-curving root anchoring right of the hollow
    paint_root_claw(
        mc,
        [
            (27, 17, 5), (27, 18, 5), (28, 19, 4), (28, 20, 4), (28, 21, 4), (27, 22, 4),
            (27, 23, 4), (26, 24, 4), (26, 25, 4), (25, 26, 4), (25, 27, 4), (25, 28, 4),
            (24, 29, 4), (24, 30, 4), (24, 31, 4), (24, 32, 4), (25, 33, 4), (25, 34, 4),
            (25, 35, 4), (25, 36, 4), (26, 37, 4), (26, 38, 4), (26, 39, 4), (26, 40, 4),
            (26, 41, 4), (27, 42, 4), (27, 43, 4), (27, 44, 3),
        ],
    )
    # Claw 4: Far-right gripping flank root wrapping the right boulder edge
    paint_root_claw(
        mc,
        [
            (33, 16, 4), (35, 17, 4), (36, 18, 4), (37, 19, 4), (38, 20, 4), (38, 21, 4),
            (39, 22, 4), (39, 23, 4), (40, 24, 3), (40, 25, 3), (40, 26, 3), (40, 27, 3),
            (40, 28, 3), (39, 29, 4), (39, 30, 4), (38, 31, 4), (38, 32, 4), (38, 33, 4),
            (37, 34, 4), (37, 35, 4), (37, 36, 4), (37, 37, 3), (37, 38, 3),
        ],
        cast_right=False,
    )

    # 3. Thick jagged 3/4 moss mantle crowning upper-center-right (reaches cell (2,0) & (1,0)) + base moss tufts
    moss_cluster(
        mc,
        [
            (31, 9, 9, 7),
            (24, 7, 11, 7),
            (19, 9, 9, 6),
        ],
        sprigs=[(25, 5), (29, 6), (21, 7), (35, 8)],
        drips=[(23, 14, 3), (32, 15, 3)],
    )
    moss_cluster(mc, [(6, 39, 6, 4), (31, 39, 8, 4)], sprigs=[(7, 38)])

    # 4. Sheltered warm amber woodland toadstool tucked inside the shaded root pocket (x=18..22, y=39..43)
    paint_toadstool(mc, 18, 40, wide=True)

    polish_canvas(mc, 44)
    hug_foot_shadow(mc, 4, 42, 36, mat="oak_foliage", t=0)
    return mc


def build_rock_root_boulder_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Stepped twin-shoulder megalith with central straddling root collar, 5 root toes & side sub-boulder."""
    mc = MaterialCanvas(48, 48, ramps)

    # 1. Main stepped 3/4 boulder (broad 40% beveled top y=10..22 exposed on BOTH upper-left & upper-right wings!)
    top_rows = [
        (10, 10, 37),
        (11, 8, 39),
        (12, 7, 40),
        (13, 6, 41),
        (14, 6, 41),
        (15, 6, 41),
        (16, 6, 41),
        (17, 6, 41),
        (18, 7, 40),
        (19, 7, 40),
        (20, 8, 39),
        (21, 8, 38),
        (22, 9, 37),
    ]
    front_rows = [
        (23, 6, 41),
        (24, 6, 41),
        (25, 6, 41),
        (26, 6, 41),
        (27, 6, 40),
        (28, 6, 40),
        (29, 6, 40),
        (30, 6, 39),
        (31, 6, 39),
        (32, 6, 38),
        (33, 7, 38),
        (34, 7, 37),
        (35, 7, 37),
        (36, 7, 36),
        (37, 8, 36),
        (38, 8, 35),
        (39, 9, 35),
        (40, 9, 34),
        (41, 10, 33),
        (42, 12, 31),
    ]
    sculpt_boulder(mc, top_rows, front_rows, split_x=24, seed=29, top_bright=4)

    # Sunlit left wing top plane + sage-lit right wing top plane
    mc.R(8, 12, 10, 8, "slate_stone", st(4))
    mc.R(9, 20, 9, 2, "slate_stone", st(4))
    mc.R(30, 12, 9, 6, "slate_stone", st(3))
    mc.R(29, 13, 6, 5, "slate_stone", st(4))
    # Deep central root-hollow cavern at bottom center-right (x=21..30, y=31..42)
    mc.R(21, 31, 9, 11, "slate_stone", st(0))
    mc.R(12, 26, 7, 10, "slate_stone", st(2))

    # Wedged foreground-right sub-boulder step (x=30..43, y=28..43; crisp 3/4 top shelf y=28..33)
    sculpt_boulder(
        mc,
        [(28, 32, 41), (29, 31, 42), (30, 30, 43), (31, 30, 43), (32, 31, 42), (33, 31, 41)],
        [(34, 30, 43), (35, 30, 43), (36, 30, 43), (37, 31, 42), (38, 31, 42), (39, 31, 42), (40, 32, 41), (41, 33, 40), (42, 34, 39)],
        split_x=36,
        seed=47,
        top_bright=4,
    )
    mc.R(32, 30, 6, 3, "slate_stone", st(4))

    # 2. Heavy central straddling oak-root trunk collar (x=17..30, y=11..18) forking into 4 gnarled gripping roots
    mc.R(18, 12, 12, 5, "oak_bark", 2)
    mc.R(17, 12, 7, 4, "oak_bark", 3)

    # Root 1: Left shoulder arch -> mid-left shelf -> ground
    paint_root_claw(
        mc,
        [
            (16, 15, 4), (14, 16, 4), (12, 17, 4), (11, 18, 4), (10, 19, 4), (9, 20, 4),
            (8, 21, 4), (8, 22, 4), (7, 23, 4), (7, 24, 4), (7, 25, 4), (7, 26, 4),
            (6, 27, 4), (6, 28, 4), (6, 29, 4), (6, 30, 4), (6, 31, 4), (6, 32, 4),
            (5, 33, 4), (5, 34, 4), (5, 35, 4), (5, 36, 4), (5, 37, 4), (5, 38, 4),
            (5, 39, 4), (5, 40, 4), (5, 41, 4), (6, 42, 3),
        ],
    )
    # Root 2: Inner-left forked root twisting down to center-left foot
    paint_root_claw(
        mc,
        [
            (19, 16, 5), (19, 17, 5), (18, 18, 5), (18, 19, 4), (17, 20, 4), (17, 21, 4),
            (17, 22, 4), (17, 23, 4), (18, 24, 4), (18, 25, 4), (18, 26, 4), (18, 27, 4),
            (17, 28, 4), (17, 29, 4), (16, 30, 4), (16, 31, 4), (16, 32, 4), (15, 33, 4),
            (15, 34, 4), (15, 35, 4), (15, 36, 5), (16, 37, 5), (16, 38, 4), (16, 39, 4),
            (16, 40, 4), (17, 41, 4), (17, 42, 4), (17, 43, 4), (17, 44, 3),
        ],
    )
    # Root 3: Inner-right forked branch emerging from root-knot (x=19,y=35 -> x=21,y=44) + right pillar root
    paint_root_claw(
        mc,
        [
            (19, 35, 3), (19, 36, 4), (20, 37, 4), (20, 38, 4), (20, 39, 4),
            (21, 40, 4), (21, 41, 4), (21, 42, 4), (21, 43, 4), (22, 44, 3),
        ],
    )
    paint_root_claw(
        mc,
        [
            (25, 16, 5), (26, 17, 5), (26, 18, 4), (27, 19, 4), (27, 20, 4), (28, 21, 4),
            (28, 22, 4), (28, 23, 4), (28, 24, 4), (29, 25, 4), (29, 26, 4), (29, 27, 4),
            (29, 28, 4), (29, 29, 4), (29, 30, 4), (28, 31, 4), (28, 32, 4), (28, 33, 4),
            (28, 34, 4), (29, 35, 4), (29, 36, 4), (29, 37, 4), (30, 38, 4), (30, 39, 4),
            (30, 40, 4), (30, 41, 4), (30, 42, 4), (31, 43, 3),
        ],
    )
    # Root 4: Right-wing root stepping over onto the foreground-right sub-boulder
    paint_root_claw(
        mc,
        [
            (29, 15, 4), (31, 16, 4), (33, 17, 4), (34, 18, 4), (35, 19, 4), (36, 20, 4),
            (36, 21, 4), (37, 22, 4), (37, 23, 4), (37, 24, 4), (37, 25, 4), (38, 26, 4),
            (38, 27, 4), (38, 28, 4), (39, 29, 4), (39, 30, 3), (40, 31, 3), (40, 32, 3),
            (40, 33, 3), (40, 34, 3), (40, 35, 3), (40, 36, 3), (39, 37, 3),
        ],
        cast_right=False,
    )

    # 3. Compact jagged central moss crown + mid-left ledge moss + sub-boulder base moss
    moss_cluster(
        mc,
        [
            (22, 7, 10, 6),
            (15, 7, 10, 6),
            (18, 5, 9, 5),
        ],
        sprigs=[(19, 4), (24, 5), (15, 6)],
        drips=[(18, 12, 3), (26, 12, 2)],
    )
    moss_cluster(mc, [(8, 26, 6, 4), (34, 39, 7, 4)], sprigs=[(9, 25)])

    # 4. Pair of amber woodland toadstools nestled inside the dark right-center root pocket
    paint_toadstool(mc, 25, 39, wide=True)
    paint_toadstool(mc, 22, 41, wide=False)

    polish_canvas(mc, 44)
    hug_foot_shadow(mc, 5, 42, 36, mat="oak_foliage", t=0)
    return mc


# ==============================================================================
# 2. bd-eco-rock-fern-cluster-v2 & v3 (32x32 = 2x2 tiles, formClass=B)
# ==============================================================================
def fern_blade(mc: MaterialCanvas, rows: Sequence[tuple[int, int, int, int, int]]) -> None:
    """Contiguous arching 3-7px 3/4 fern frond row-by-row: (y, x, w, t_lit, t_shade) in oak_foliage."""
    for y, x, w, t_hi, t_lo in rows:
        half = max(1, (w + 1) // 2)
        mc.R(x, y, half, 1, "oak_foliage", t_hi)
        if w > half:
            mc.R(x + half, y, w - half, 1, "oak_foliage", t_lo)


def build_rock_fern_cluster_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Back-left larger 3/4 mossy boulder + front-right boulder + right-arching cleft fern plume."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Back-left larger 3/4 mossy slate boulder (higher Y-depth: y=4..22, x=2..19; 42% top plane y=4..11)
    sculpt_boulder(
        mc,
        [
            (4, 5, 15),
            (5, 3, 17),
            (6, 2, 18),
            (7, 2, 19),
            (8, 2, 19),
            (9, 2, 19),
            (10, 3, 18),
            (11, 4, 17),
        ],
        [
            (12, 2, 19),
            (13, 2, 19),
            (14, 2, 19),
            (15, 2, 19),
            (16, 2, 19),
            (17, 2, 18),
            (18, 3, 18),
            (19, 3, 18),
            (20, 4, 17),
            (21, 5, 16),
            (22, 6, 15),
        ],
        split_x=11,
        seed=43,
        top_bright=4,
    )
    mc.R(4, 6, 8, 4, "slate_stone", st(4))
    mc.R(4, 11, 9, 1, "slate_stone", st(4))
    moss_cluster(mc, [(5, 3, 6, 5), (3, 5, 6, 4)])

    # Damp shaded inter-boulder cleft pocket
    mc.R(14, 12, 6, 6, "oak_foliage", 0)
    mc.R(15, 10, 5, 3, "oak_foliage", 1)

    # 2. Five contiguous arching 3-5px fern fronds fanning up-right and lower-left out of the cleft
    # Frond 1: Tall central-right crown frond arching up to y=2..12 (x=16..23)
    fern_blade(
        mc,
        [
            (2, 19, 3, 5, 4),
            (3, 18, 5, 5, 4),
            (4, 17, 6, 5, 4),
            (5, 17, 6, 5, 3),
            (6, 16, 6, 4, 3),
            (7, 16, 5, 4, 3),
            (8, 16, 5, 4, 2),
            (9, 15, 5, 3, 2),
            (10, 15, 4, 3, 2),
            (11, 15, 4, 2, 1),
        ],
    )
    # Frond 2: Upper-right wide arching frond (y=6..14, x=19..29 -> fills cell (1,0) cleanly)
    fern_blade(
        mc,
        [
            (6, 24, 4, 5, 4),
            (7, 22, 7, 5, 4),
            (8, 21, 8, 5, 3),
            (9, 20, 8, 4, 3),
            (10, 19, 7, 4, 2),
            (11, 18, 6, 3, 2),
            (12, 17, 5, 3, 2),
            (13, 17, 4, 2, 1),
        ],
    )
    # Frond 3: Mid-right low frond cascading behind foreground boulder top
    fern_blade(
        mc,
        [
            (11, 24, 5, 5, 3),
            (12, 23, 7, 4, 3),
            (13, 21, 8, 4, 2),
            (14, 19, 7, 3, 1),
        ],
    )
    # Frond 4: Left-draping frond sweeping across back boulder front face + cast shadow
    mc.R(6, 15, 8, 2, "slate_stone", st(0))
    fern_blade(
        mc,
        [
            (10, 9, 4, 5, 4),
            (11, 7, 7, 5, 4),
            (12, 6, 9, 5, 3),
            (13, 7, 9, 4, 2),
            (14, 10, 7, 3, 2),
        ],
    )

    # 3. Foreground-right 3/4 mossy boulder (lower Y-depth: y=15..28, x=13..30; 42% top bevel y=15..20)
    sculpt_boulder(
        mc,
        [(15, 16, 26), (16, 14, 28), (17, 13, 29), (18, 13, 29), (19, 14, 29), (20, 14, 28)],
        [
            (21, 13, 29),
            (22, 13, 29),
            (23, 13, 30),
            (24, 13, 30),
            (25, 14, 29),
            (26, 14, 29),
            (27, 15, 28),
            (28, 17, 26),
        ],
        split_x=22,
        seed=57,
        top_bright=4,
    )
    mc.R(15, 16, 8, 3, "slate_stone", st(4))
    mc.R(15, 20, 9, 1, "slate_stone", st(4))
    moss_cluster(mc, [(22, 14, 6, 4), (24, 16, 5, 4)])

    # Frond 5: Foreground lower-left frond cascading forward out of the inter-boulder gap
    mc.R(6, 21, 7, 2, "slate_stone", st(0))
    fern_blade(
        mc,
        [
            (17, 11, 4, 4, 2),
            (18, 9, 6, 5, 3),
            (19, 6, 7, 5, 3),
            (20, 5, 7, 5, 3),
            (21, 4, 6, 4, 2),
            (22, 3, 5, 4, 2),
            (23, 3, 3, 3, 2),
        ],
    )

    polish_canvas(mc, 28)
    hug_foot_shadow(mc, 3, 29, 20, mat="oak_foliage", t=0)
    return mc


def build_rock_fern_cluster_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Nested 3-stone forest pocket (back-right, mid-left, low-front slab) with upright fountain ferns."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Back-right angular 3/4 slate stone (y=7..21, x=16..29; beveled top y=7..12)
    sculpt_boulder(
        mc,
        [(7, 18, 27), (8, 17, 28), (9, 16, 29), (10, 16, 29), (11, 16, 29), (12, 17, 28)],
        [(13, 16, 29), (14, 16, 29), (15, 16, 29), (16, 16, 29), (17, 17, 28), (18, 17, 28), (19, 18, 27), (20, 19, 26)],
        split_x=23,
        seed=31,
        top_bright=4,
    )
    mc.R(18, 8, 6, 4, "slate_stone", st(4))

    # 2. Mid-left flat-topped 3/4 mossy boulder (y=10..24, x=2..15; beveled top y=10..15)
    sculpt_boulder(
        mc,
        [(10, 4, 13), (11, 3, 14), (12, 2, 15), (13, 2, 15), (14, 2, 15), (15, 3, 14)],
        [(16, 2, 15), (17, 2, 15), (18, 2, 15), (19, 2, 15), (20, 3, 15), (21, 3, 14), (22, 4, 14), (23, 5, 13)],
        split_x=9,
        seed=49,
        top_bright=4,
    )
    mc.R(4, 11, 6, 4, "slate_stone", st(4))
    moss_cluster(mc, [(3, 9, 6, 4)])

    # Shaded natural V-cleft between the 3 nested stones (no boxy dark square!)
    mc.R(13, 12, 5, 4, "oak_foliage", 1)
    mc.R(14, 14, 3, 3, "oak_foliage", 0)

    # 3. Fountain rosette of 5 arching fern blades rising from central stone pocket (cx=15, cy=14)
    # Tallest upper-left-center blade (y=2..14)
    fern_blade(
        mc,
        [
            (2, 10, 4, 5, 4),
            (3, 9, 6, 5, 4),
            (4, 10, 6, 5, 3),
            (5, 11, 5, 5, 3),
            (6, 11, 6, 4, 3),
            (7, 12, 5, 4, 2),
            (8, 12, 5, 4, 2),
            (9, 12, 5, 3, 2),
            (10, 13, 4, 3, 2),
            (11, 13, 4, 3, 1),
            (12, 13, 4, 2, 1),
            (13, 14, 3, 2, 1),
        ],
    )
    # Tall upper-right blade (y=3..13)
    fern_blade(
        mc,
        [
            (3, 19, 4, 5, 4),
            (4, 18, 6, 5, 3),
            (5, 17, 6, 4, 3),
            (6, 17, 5, 4, 3),
            (7, 16, 5, 4, 2),
            (8, 16, 4, 3, 2),
            (9, 15, 4, 3, 2),
            (10, 15, 4, 2, 1),
            (11, 15, 3, 2, 1),
        ],
    )
    # Left lateral blade arching above left boulder
    fern_blade(
        mc,
        [
            (6, 4, 5, 5, 4),
            (7, 3, 7, 5, 3),
            (8, 5, 7, 4, 3),
            (9, 8, 6, 4, 2),
            (10, 10, 4, 3, 1),
        ],
    )
    # Right lateral blade sweeping over right boulder shoulder
    mc.R(19, 14, 8, 1, "slate_stone", st(0))
    fern_blade(
        mc,
        [
            (10, 23, 5, 5, 3),
            (11, 20, 9, 4, 3),
            (12, 18, 10, 4, 2),
            (13, 17, 7, 3, 1),
        ],
    )

    # 4. Low foreground central-right wedged slate slab (y=18..28, x=11..27; 45% beveled top y=18..22)
    sculpt_boulder(
        mc,
        [(18, 14, 25), (19, 12, 26), (20, 11, 27), (21, 11, 27), (22, 12, 26)],
        [(23, 11, 27), (24, 11, 27), (25, 12, 26), (26, 13, 25), (27, 15, 24)],
        split_x=20,
        seed=63,
        top_bright=4,
    )
    mc.R(13, 19, 8, 3, "slate_stone", st(4))
    mc.R(13, 22, 9, 1, "slate_stone", st(4))
    moss_cluster(mc, [(21, 17, 6, 4)])

    # Foreground cascading left-center frond emerging through front cleft
    fern_blade(
        mc,
        [
            (16, 11, 5, 4, 3),
            (17, 9, 6, 5, 3),
            (18, 7, 6, 5, 3),
            (19, 6, 6, 4, 2),
            (20, 5, 5, 4, 2),
            (21, 5, 4, 3, 2),
        ],
    )

    polish_canvas(mc, 28)
    hug_foot_shadow(mc, 3, 28, 20, mat="oak_foliage", t=0)
    return mc


# ==============================================================================
# 3. bd-eco-rock-lichen-slab-v2 & v3 (32x32 = 2x2 tiles, formClass=B)
# ==============================================================================
def lichen_patch(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, sage_core: bool = True) -> None:
    """Organic stepped 3-6px pale sage & chartreuse crustose lichen colony (#b4c8b0 / #d9d2be / #94b353 / #587937)."""
    mc.R(x, y + 1, w, max(2, h - 1), "slate_stone", st(3))
    mc.R(x + 1, y, max(2, w - 2), h, "slate_stone", st(3))
    mc.R(x + 1, y, max(2, w - 2), 1, "slate_stone", st(4))
    if sage_core and w >= 4 and h >= 3:
        mc.R(x + 1, y + 1, max(2, w - 3), 2, "oak_foliage", 5)
        mc.R(x + w - 2, y + h - 2, 2, 2, "oak_foliage", 4)
    else:
        mc.R(x + w - 2, y + 1, 2, 2, "oak_foliage", 4)


def build_rock_lichen_slab_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Split diagonal slate flagstones with right-high cap stratum & left foreground terrace."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Low wide foreground sedimentary base plinth (y=17..27, x=2..29)
    sculpt_boulder(
        mc,
        [(17, 5, 27), (18, 3, 29), (19, 2, 30), (20, 2, 30), (21, 2, 29), (22, 3, 28)],
        [(23, 2, 30), (24, 2, 29), (25, 3, 28), (26, 5, 27), (27, 7, 24)],
        split_x=16,
        seed=73,
        top_bright=2,
    )
    mc.R(3, 22, 12, 1, "slate_stone", st(3))
    mc.R(16, 25, 10, 1, "slate_stone", st(0))

    # 2. Left-back angled 3/4 flagstone plate (y=9..19, x=2..18; broad flat top y=9..16, riser y=17..19)
    sculpt_boulder(
        mc,
        [(9, 5, 16), (10, 3, 17), (11, 2, 18), (12, 2, 18), (13, 2, 18), (14, 2, 17), (15, 3, 17), (16, 4, 16)],
        [(17, 2, 18), (18, 3, 17), (19, 4, 16)],
        split_x=11,
        seed=81,
        top_bright=2,
    )
    mc.R(4, 16, 11, 1, "slate_stone", st(4))  # crisp sunlit front bevel rim
    mc.R(4, 20, 12, 1, "slate_stone", st(0))  # overhang shadow onto lower plinth

    # 3. Right-front overlapping table slab (y=11..23, x=13..30; broad flat top y=11..19, riser y=20..23)
    sculpt_boulder(
        mc,
        [
            (11, 16, 27),
            (12, 14, 29),
            (13, 13, 30),
            (14, 13, 30),
            (15, 13, 30),
            (16, 13, 30),
            (17, 14, 29),
            (18, 14, 28),
            (19, 15, 27),
        ],
        [(20, 13, 30), (21, 14, 29), (22, 15, 28), (23, 16, 26)],
        split_x=22,
        seed=89,
        top_bright=2,
    )
    mc.R(12, 14, 2, 7, "slate_stone", st(0))  # diagonal fracture seam shadow between flagstones
    mc.R(15, 19, 10, 1, "slate_stone", st(4))
    mc.R(15, 24, 11, 1, "slate_stone", st(0))

    # 4. Upper-right overlapping cap stratum plate (y=6..12, x=15..27; distinct right-high silhouette!)
    sculpt_boulder(
        mc,
        [(6, 17, 25), (7, 15, 27), (8, 15, 27), (9, 15, 27), (10, 16, 26)],
        [(11, 15, 27), (12, 16, 26)],
        split_x=21,
        seed=97,
        top_bright=2,
    )
    mc.R(16, 10, 8, 1, "slate_stone", st(4))
    mc.R(16, 13, 9, 1, "slate_stone", st(0))

    # 5. Stepped 3-6px pale sage & chartreuse lichen colonies + damp fracture moss tufts
    lichen_patch(mc, 17, 7, 5, 3, sage_core=True)
    lichen_patch(mc, 5, 11, 6, 3, sage_core=True)
    lichen_patch(mc, 21, 14, 6, 3, sage_core=True)
    lichen_patch(mc, 14, 15, 5, 3, sage_core=False)
    lichen_patch(mc, 5, 20, 6, 3, sage_core=True)
    lichen_patch(mc, 18, 21, 5, 3, sage_core=False)

    moss_cluster(mc, [(10, 8, 5, 3)])
    moss_cluster(mc, [(3, 22, 5, 4)])

    polish_canvas(mc, 27)
    hug_foot_shadow(mc, 4, 28, 23, mat="oak_foliage", t=0)
    return mc


def build_rock_lichen_slab_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Three-tier cascading shale terrace steps descending back-left to front-center."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Foreground wide base apron slab (y=16..27, x=2..28; flat top y=16..22, stratified riser y=23..27)
    sculpt_boulder(
        mc,
        [(16, 5, 25), (17, 3, 27), (18, 2, 28), (19, 2, 28), (20, 2, 28), (21, 3, 27), (22, 4, 26)],
        [(23, 2, 28), (24, 2, 28), (25, 3, 27), (26, 4, 26), (27, 6, 24)],
        split_x=15,
        seed=67,
        top_bright=2,
    )
    mc.R(4, 22, 13, 1, "slate_stone", st(4))
    mc.R(17, 22, 8, 1, "slate_stone", st(3))
    mc.R(5, 25, 10, 1, "slate_stone", st(1))
    mc.R(15, 25, 10, 1, "slate_stone", st(0))

    # 2. Middle cantilevered right-center slate table (y=10..20, x=8..30; flat top y=10..17, riser y=18..20)
    sculpt_boulder(
        mc,
        [
            (10, 11, 27),
            (11, 9, 29),
            (12, 8, 30),
            (13, 8, 30),
            (14, 8, 30),
            (15, 9, 29),
            (16, 10, 28),
            (17, 11, 27),
        ],
        [(18, 8, 30), (19, 9, 29), (20, 11, 27)],
        split_x=19,
        seed=79,
        top_bright=2,
    )
    mc.R(10, 17, 12, 1, "slate_stone", st(4))
    mc.R(22, 17, 5, 1, "slate_stone", st(3))
    mc.R(10, 21, 16, 1, "slate_stone", st(0))  # crisp step overhang shadow

    # 3. Upper-center-left cap shale plate (y=6..14, x=4..21; flat top y=6..11, riser y=12..14)
    sculpt_boulder(
        mc,
        [(6, 7, 18), (7, 5, 20), (8, 4, 21), (9, 4, 21), (10, 5, 20), (11, 6, 19)],
        [(12, 4, 21), (13, 5, 20), (14, 6, 18)],
        split_x=13,
        seed=91,
        top_bright=2,
    )
    mc.R(6, 11, 10, 1, "slate_stone", st(4))
    mc.R(6, 15, 12, 1, "slate_stone", st(0))

    # 4. Pale sage & mossy-chartreuse crustose lichen patches across all 3 cascading terraces
    lichen_patch(mc, 7, 7, 6, 3, sage_core=True)
    lichen_patch(mc, 14, 8, 5, 3, sage_core=False)
    lichen_patch(mc, 20, 12, 6, 3, sage_core=True)
    lichen_patch(mc, 11, 14, 5, 3, sage_core=True)
    lichen_patch(mc, 3, 18, 6, 3, sage_core=True)
    lichen_patch(mc, 15, 19, 5, 3, sage_core=False)

    # Damp step-corner moss tufts
    moss_cluster(mc, [(23, 9, 5, 3)])
    moss_cluster(mc, [(23, 20, 6, 4)])

    polish_canvas(mc, 27)
    hug_foot_shadow(mc, 4, 27, 23, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-rock-root-boulder-v2.png", build_rock_root_boulder_v2, "bd_eco_b00_harvested/pieces/bd-eco-rock-root-boulder.png"),
        ("bd-eco-rock-root-boulder-v3.png", build_rock_root_boulder_v3, "bd_eco_b00_harvested/pieces/bd-eco-rock-root-boulder.png"),
        ("bd-eco-rock-fern-cluster-v2.png", build_rock_fern_cluster_v2, "bd_eco_b25/pieces/bd-eco-rock-fern-cluster.png"),
        ("bd-eco-rock-fern-cluster-v3.png", build_rock_fern_cluster_v3, "bd_eco_b25/pieces/bd-eco-rock-fern-cluster.png"),
        ("bd-eco-rock-lichen-slab-v2.png", build_rock_lichen_slab_v2, "bd_eco_b25/pieces/bd-eco-rock-lichen-slab.png"),
        ("bd-eco-rock-lichen-slab-v3.png", build_rock_lichen_slab_v3, "bd_eco_b25/pieces/bd-eco-rock-lichen-slab.png"),
    ]
    for filename, builder, base_rel in targets:
        canvas = builder(ramps)
        masked = apply_base_cell_mask(canvas.to_image(), base_rel)
        out_path = OUT_DIR / filename
        masked.save(out_path, format="PNG")
        print(f"Wrote {out_path} ({masked.width}x{masked.height})")


if __name__ == "__main__":
    main()
