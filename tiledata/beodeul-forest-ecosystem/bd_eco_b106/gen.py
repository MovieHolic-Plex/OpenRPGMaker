#!/usr/bin/env python3
"""Beodeul Great Forest variant micro-batch bd_eco_b106 generator (6 sprites = 3 species x v2/v3).

Targets (all 48x32 px = 3x2 tiles):
  - bd-eco-fern-royal-tall-v2.png  (variantOf bd-eco-fern-royal-tall, formClass=A)
  - bd-eco-fern-royal-tall-v3.png  (variantOf bd-eco-fern-royal-tall, formClass=A)
  - bd-eco-bramble-berry-v2.png    (variantOf bd-eco-bramble-berry, formClass=A)
  - bd-eco-bramble-berry-v3.png    (variantOf bd-eco-bramble-berry, formClass=A)
  - bd-eco-rock-mossy-ledge-v2.png (variantOf bd-eco-rock-mossy-ledge, formClass=B)
  - bd-eco-rock-mossy-ledge-v3.png (variantOf bd-eco-rock-mossy-ledge, formClass=B)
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

STONE_TONES = (0, 2, 3, 4, 5)  # slate_stone indices matching base Beodeul slate ramp


def st(level: int) -> int:
    """Map logical 0..4 Beodeul stone brightness to slate_stone ramp indices (0, 2, 3, 4, 5)."""
    return STONE_TONES[max(0, min(4, level))]


def paint_pad(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    mat: str,
    t: int,
    *,
    notch: int = 15,
    seed: int = 0,
    cluster: bool = False,
) -> None:
    """Stepped 2-6px chunky pixel shelf with notched corners (zero radial blob domes)."""
    hi = mc.ramp_len(mat) - 1
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            px, py = x + dx, y + dy
            tone = max(1, min(hi, tex_cluster(px, py, mat, t, s=seed + 13, scale=3, amt=0.24)[1])) if cluster else t
            mc.P(px, py, mat, tone)


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, tone: int, *, shape: int = 0) -> None:
    """Crisp diamond-stepped 3-7px Keyaki leaf-tuft cluster with organic leaf notches."""
    w, h = max(3, w), max(2, h)
    x0, y0 = cx - w // 2, cy - h // 2
    if h >= 3:
        paint_pad(mc, x0, y0 + 1, w, max(2, h - 2), mat, tone, notch=15)
        paint_pad(mc, x0 + 1, y0, max(2, w - 2), h, mat, tone, notch=5 if shape % 2 == 0 else 10)
    else:
        paint_pad(mc, x0, y0, w, h, mat, tone, notch=0)


def darken_pocket(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, drop: int = 2, floor: int = 0) -> None:
    """Carve an inter-lobe 3/4 occlusion crease onto existing opaque foliage pixels."""
    for dy in range(h):
        for dx in range(w):
            cur = mc.get(x + dx, y + dy)
            if cur is not None:
                mc.P(x + dx, y + dy, cur[0], max(floor, cur[1] - drop))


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


def polish_canvas(mc: MaterialCanvas, y_max: int, *, keep_holes: Sequence[tuple[int, int, int, int]] = ()) -> None:
    """Close accidental 1px interior pinholes and remove isolated 1px single-tone confetti."""

    def in_kept_hole(px: int, py: int) -> bool:
        return any(hx <= px < hx + hw and hy <= py < hy + hh for hx, hy, hw, hh in keep_holes)

    for _ in range(2):
        holes: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, y_max)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y) or in_kept_hole(x, y):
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
                if cur is None:
                    continue
                # Preserve intentional 2-3px berry/blossom highlight pips
                if cur[0] in ("fungi_berry", "wisteria_violet"):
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
# 1. bd-eco-fern-royal-tall-v2 & v3 (48x32, formClass=A)
# ==============================================================================
def stamp_frond(
    mc: MaterialCanvas,
    blocks: Sequence[tuple[int, int, int, int]],
    hi: tuple[str, int],
    mid: tuple[str, int],
    lo: tuple[str, int],
) -> None:
    """Sculpt a cohesive 3/4 pinnate fern blade from overlapping 3-5px stepped pinnae blocks (45-deg top-left lit)."""
    for bx, by, bw, bh in blocks:
        for dy in range(bh):
            for dx in range(bw):
                px, py = bx + dx, by + dy
                mat, t = (
                    hi
                    if ((dy == 0 and dx < bw - 1) or (dx == 0 and dy < bh - 1))
                    else (lo if ((dy == bh - 1 and dx > 0) or (dx == bw - 1 and dy > 0)) else mid)
                )
                mc.P(px, py, mat, t)


def draw_royal_rosette(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    *,
    size: str = "lg",
    cool: bool = False,
    lean: int = 0,
) -> None:
    """Sculpt a 3/4 woodland shield-fern (관중) funnel crown with asymmetric lean (-1 left, +1 right) & croziers."""
    hi = ("lush_green", 5 if cool else 6)
    up = ("lush_green", 4 if cool else 5)
    mid = ("oak_foliage", 3) if cool else ("lush_green", 4)
    lo = ("pine_teal", 1) if cool else ("oak_foliage", 1)
    sh_r = ("pine_teal", 1) if cool else ("oak_foliage", 0)

    if size == "lg":
        paint_tuft(mc, cx, cy + 1, 14, 8, "oak_foliage", 1 if not cool else 0, shape=cx)
        paint_tuft(mc, cx - 3, cy + 3, 10, 6, "oak_foliage", 1, shape=cy)
        paint_tuft(mc, cx + 3, cy + 3, 10, 6, "pine_teal", 1, shape=cx + 1)

        # Back-arching upper 3/4 fronds
        stamp_frond(
            mc,
            [
                (cx - 5, cy - 4, 4, 3),
                (cx - 8 + lean, cy - 7, 5, 3),
                (cx - 11 + lean, cy - 9, 4, 3),
                (cx - 13 + lean, cy - 10, 3, 2),
            ],
            hi,
            up,
            lo,
        )
        stamp_frond(
            mc,
            [(cx - 2, cy - 5, 4, 3), (cx - 2 + lean, cy - 8, 5, 3), (cx - 1 + lean, cy - 10, 4, 2)],
            hi,
            up,
            mid,
        )
        stamp_frond(
            mc,
            [
                (cx + 2, cy - 4, 4, 3),
                (cx + 5 + lean, cy - 7, 4, 3),
                (cx + 8 + lean, cy - 9, 4, 3),
                (cx + 10 + lean, cy - 10, 3, 2),
            ],
            up,
            ("oak_foliage", 3),
            ("pine_teal", 1),
        )
        # Wide lateral winged fronds
        stamp_frond(
            mc,
            [
                (cx - 6, cy - 2, 5, 3),
                (cx - 10, cy - 3, 5, 4),
                (cx - 13, cy - 2 - max(0, -lean), 4, 3),
                (cx - 15, cy - 1, 3, 2),
            ],
            hi,
            up,
            ("oak_foliage", 2),
        )
        stamp_frond(
            mc,
            [
                (cx + 3, cy - 2, 5, 3),
                (cx + 7, cy - 3, 5, 4),
                (cx + 11, cy - 2 - max(0, lean), 4, 3),
                (cx + 14, cy - 1, 3, 2),
            ],
            ("lush_green", 4),
            ("oak_foliage", 3),
            ("pine_teal", 1),
        )
        # Funnel heart + bright unfurling crozier fiddleheads
        mc.R(cx - 3, cy - 2, 7, 5, "oak_foliage", 0)
        mc.R(cx - 2, cy, 4, 2, "oak_bark", 1)
        mc.R(cx - 1, cy - 3, 3, 2, "lush_green", 6)
        mc.R(cx + 1, cy - 2, 2, 2, "lush_green", 4)
        # Foreground cascading fronds
        stamp_frond(
            mc,
            [(cx - 5, cy + 1, 5, 3), (cx - 8, cy + 2, 5, 3), (cx - 11, cy + 4, 4, 3), (cx - 13, cy + 6, 3, 2)],
            hi,
            up,
            lo,
        )
        stamp_frond(
            mc,
            [(cx + 2, cy + 1, 5, 3), (cx + 6, cy + 2, 5, 3), (cx + 9, cy + 4, 4, 3), (cx + 11, cy + 6, 3, 2)],
            ("lush_green", 4),
            ("oak_foliage", 2),
            sh_r,
        )
        stamp_frond(
            mc,
            [(cx - 2, cy + 2, 5, 3), (cx - 2 + lean, cy + 5, 5, 3), (cx - 1 + lean, cy + 7, 4, 2)],
            up,
            ("lush_green", 3),
            lo,
        )
    else:
        w_core = 11 if size == "md" else 9
        paint_tuft(mc, cx, cy + 1, w_core, 7 if size == "md" else 6, "oak_foliage", 1 if not cool else 0, shape=cx)
        paint_tuft(mc, cx - 2, cy + 3, 8, 5, "oak_foliage", 1, shape=cy)
        paint_tuft(mc, cx + 2, cy + 3, 8, 5, "pine_teal", 1, shape=cx + 1)

        reach = 8 if size == "md" else 6
        stamp_frond(
            mc,
            [(cx - 4, cy - 4, 4, 3), (cx - 6, cy - 6, 4, 3), (cx - reach, cy - 7, 3, 2)],
            hi,
            mid,
            lo,
        )
        stamp_frond(mc, [(cx - 1, cy - 5, 4, 3), (cx - 1 + lean, cy - 8, 3, 3)], hi, up, mid)
        stamp_frond(
            mc,
            [(cx + 2, cy - 4, 4, 3), (cx + 4, cy - 6, 4, 3), (cx + reach - 1, cy - 7, 3, 2)],
            ("lush_green", 4),
            ("oak_foliage", 2),
            ("pine_teal", 1),
        )
        stamp_frond(
            mc,
            [(cx - 5, cy - 2, 4, 3), (cx - 8, cy - 2, 4, 3), (cx - reach - 2, cy - 1, 3, 2)],
            hi,
            mid,
            lo,
        )
        stamp_frond(
            mc,
            [(cx + 2, cy - 2, 4, 3), (cx + 5, cy - 2, 4, 3), (cx + reach, cy - 1, 3, 2)],
            ("lush_green", 4),
            ("oak_foliage", 2),
            ("pine_teal", 0),
        )
        mc.R(cx - 2, cy - 1, 5, 4, "oak_foliage", 0)
        mc.R(cx - 1, cy, 3, 2, "oak_bark", 1)
        mc.R(cx - 1, cy - 2, 2, 2, "lush_green", 5 if cool else 6)
        stamp_frond(
            mc,
            [(cx - 5, cy + 1, 4, 3), (cx - 7, cy + 3, 4, 3), (cx - reach - 1, cy + 5, 3, 2)],
            hi,
            mid,
            lo,
        )
        stamp_frond(mc, [(cx - 1, cy + 2, 4, 3), (cx - 1 + lean, cy + 5, 4, 2)], up, ("lush_green", 3), sh_r)
        stamp_frond(
            mc,
            [(cx + 2, cy + 1, 4, 3), (cx + 4, cy + 3, 4, 3), (cx + reach - 2, cy + 5, 3, 2)],
            ("lush_green", 4),
            ("oak_foliage", 2),
            sh_r,
        )


def build_fern_royal_tall_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Asymmetric left-crested twin-arch royal shield-fern thicket with central foreground offset."""
    mc = MaterialCanvas(48, 32, ramps)

    # Understory dark green core bridging left dominant crown, right crown, and foreground center rosette
    paint_tuft(mc, 22, 19, 18, 9, "oak_foliage", 1, shape=1)
    paint_tuft(mc, 27, 21, 15, 7, "pine_teal", 1, shape=0)

    # 1. Upper-right medium cool emerald-teal crown (cx=35, cy=13 -> reaches x=45, y=5 in cell (2,0))
    draw_royal_rosette(mc, 35, 13, size="md", cool=True, lean=1)
    darken_pocket(mc, 22, 12, 10, 9, drop=2, floor=0)

    # 2. Dominant tall upper-left emerald funnel crown (cx=16, cy=12 -> peak at y=2..4 in cells (0,0)-(1,0))
    draw_royal_rosette(mc, 16, 12, size="lg", cool=False, lean=-1)
    darken_pocket(mc, 14, 16, 20, 7, drop=2, floor=0)

    # 3. Foreground center-right compact sunlit crown (cx=28, cy=20, staggered forward)
    draw_royal_rosette(mc, 28, 20, size="sm", cool=False, lean=1)

    # 4. Foreground-left mossy rhizome clod + low cascading frond & twin curled croziers
    stamp_frond(
        mc,
        [(9, 20, 5, 3), (6, 22, 5, 3), (4, 24, 4, 2)],
        ("lush_green", 6),
        ("lush_green", 4),
        ("oak_foliage", 1),
    )
    paint_tuft(mc, 14, 24, 8, 4, "moss_olive", 3, shape=0)
    mc.R(11, 23, 4, 2, "moss_olive", 4)
    mc.R(16, 24, 4, 2, "oak_bark", 1)
    mc.R(16, 23, 2, 1, "oak_bark", 2)

    polish_canvas(mc, 27)
    hug_foot_shadow(mc, 3, 45, 20, mat="oak_foliage", t=0)
    return mc


def build_fern_royal_tall_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Multi-tiered right-crested 4-rosette woodland fern cascade with exposed root-collar saddle."""
    mc = MaterialCanvas(48, 32, ramps)

    # Cohesive understory fern shadow mass
    paint_tuft(mc, 24, 19, 20, 9, "oak_foliage", 1, shape=0)
    paint_tuft(mc, 20, 21, 14, 7, "pine_teal", 1, shape=1)

    # 1. Mid-left back fern rosette (cx=12, cy=13 -> fills cell (0,0) with lush top-left lit blades)
    draw_royal_rosette(mc, 12, 13, size="md", cool=False, lean=-1)
    darken_pocket(mc, 16, 12, 10, 9, drop=2, floor=0)

    # 2. Dominant tallest back-right-center giant funnel crown (cx=30, cy=11 -> peaks at y=1..3, reaches x=45)
    draw_royal_rosette(mc, 30, 11, size="lg", cool=False, lean=1)
    darken_pocket(mc, 10, 16, 28, 7, drop=2, floor=0)

    # 3. Foreground-right compact cool-shaded offset rosette (cx=36, cy=20)
    draw_royal_rosette(mc, 36, 20, size="sm", cool=True, lean=1)
    darken_pocket(mc, 23, 18, 8, 7, drop=2, floor=0)

    # 4. Foreground-left-center compact bright offset rosette (cx=17, cy=20)
    draw_royal_rosette(mc, 17, 20, size="sm", cool=False, lean=-1)

    # 5. Scaly oak-bark rhizome & mossy nurse-clod tucked in lower-right-center gap + central crozier shoot
    mc.R(23, 15, 2, 3, "lush_green", 5)
    mc.R(22, 14, 2, 2, "lush_green", 6)
    paint_tuft(mc, 27, 25, 7, 3, "moss_olive", 3, shape=1)
    mc.R(25, 24, 4, 1, "moss_olive", 4)
    mc.R(22, 24, 4, 2, "oak_bark", 1)
    mc.R(22, 24, 2, 1, "oak_bark", 2)

    polish_canvas(mc, 27)
    hug_foot_shadow(mc, 2, 45, 20, mat="oak_foliage", t=0)
    return mc


# ==============================================================================
# 2. bd-eco-bramble-berry-v2 & v3 (48x32, formClass=A)
# ==============================================================================
def sculpt_bramble_mound(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    shaded: bool = False,
    seed: int = 0,
) -> None:
    """Sculpt a 3/4 jagged thorny bramble foliage mound using oak_foliage (0..5) stepped tufts."""
    tw, th = max(4, int(round(rx * 0.86))), max(3, int(round(ry * 0.82)))
    paint_tuft(mc, cx + rx // 2, cy + ry - 1, tw, th, "oak_foliage", 0, shape=seed + 1)
    paint_tuft(mc, cx + rx - 1, cy + ry // 3, tw - 1, th, "oak_foliage", 1 if not shaded else 0, shape=seed + 2)
    paint_tuft(mc, cx - rx // 3, cy + ry - 1, tw, th - 1, "oak_foliage", 1, shape=seed + 3)

    t_lo = 2 if shaded else 3
    t_hi = 3 if shaded else 4
    paint_tuft(mc, cx - rx + 2, cy + ry // 3, tw, th, "oak_foliage", t_lo, shape=seed + 4)
    paint_tuft(mc, cx + rx // 3, cy, tw, th, "oak_foliage", t_lo - 1, shape=seed + 5)
    paint_pad(mc, cx - tw // 2, cy - th // 2, tw + 1, th, "oak_foliage", t_lo, notch=15, seed=seed, cluster=True)
    paint_tuft(mc, cx - rx + 2, cy - ry // 4, tw, th - 1, "oak_foliage", t_hi, shape=seed + 6)
    if not shaded:
        paint_pad(mc, cx - rx // 2 - 1, cy - ry + 1, max(4, tw - 1), 3, "oak_foliage", 5, notch=5)
        mc.R(cx - rx // 2, cy - ry, 3, 2, "oak_foliage", 5)
    else:
        paint_pad(mc, cx - rx // 2, cy - ry + 1, max(3, tw - 2), 2, "oak_foliage", 4, notch=0)
    darken_pocket(mc, cx + 1, cy + 1, 3, 2, drop=1, floor=0 if shaded else 1)


def paint_thorny_cane(
    mc: MaterialCanvas,
    pts: Sequence[tuple[int, int]],
    *,
    thick: int = 2,
    thorns: Sequence[tuple[int, int]] = (),
) -> None:
    """Paint an arching 3D thorny woody bramble cane (oak_bark 1..3, top-left lit) with 1-2px prickles."""
    for idx, (x, y) in enumerate(pts):
        mc.P(x, y, "oak_bark", 3 if idx < len(pts) * 2 // 3 else 2)
        if thick >= 2:
            mc.P(x, y + 1, "oak_bark", 1)
            mc.P(x + 1, y, "oak_bark", 2)
            mc.P(x + 1, y + 1, "oak_bark", 1)
    for tx, ty in thorns:
        mc.P(tx, ty, "oak_bark", 3)
        if not mc.on(tx, ty + 1):
            mc.P(tx, ty + 1, "oak_bark", 2)


def paint_red_berry(mc: MaterialCanvas, x: int, y: int) -> None:
    """Ripe 3x3 woodland red raspberry cluster (#8c2a24 drupelets + #dc9f5c top-left sun pip)."""
    darken_pocket(mc, x - 1, y, 4, 3, drop=1, floor=0)
    mc.R(x, y, 2, 3, "fungi_berry", 1)
    mc.R(x + 1, y + 1, 2, 2, "fungi_berry", 1)
    mc.P(x, y, "fungi_berry", 4)


def paint_dark_berry(mc: MaterialCanvas, x: int, y: int) -> None:
    """Ripe 4x2 / 3x3 violet-indigo blackberry cluster (#524cb1 + #7a92c0 top-left catchlight)."""
    darken_pocket(mc, x - 1, y, 5, 3, drop=1, floor=0)
    mc.R(x, y, 3, 2, "wisteria_violet", 3)
    mc.P(x + 3, y + 1, "wisteria_violet", 3)
    mc.R(x, y, 2, 1, "wisteria_violet", 5)


def paint_bramble_blossom(mc: MaterialCanvas, x: int, y: int) -> None:
    """Crisp 3x3 4-petal cream bramble flower (#fff0c0 petals + #dc9f5c golden stamen core)."""
    mc.P(x + 1, y, "fungi_berry", 5)
    mc.P(x, y + 1, "fungi_berry", 5)
    mc.P(x + 2, y + 1, "fungi_berry", 5)
    mc.P(x + 1, y + 2, "fungi_berry", 5)
    mc.P(x + 1, y + 1, "fungi_berry", 4)


def build_bramble_berry_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Left-surging high-arched bramble hedge stepping down to a trailing right berry apron."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Short gnarled woody root-cane toes peeking only 2-3px beneath the overhanging bramble skirt (zero peg-legs!)
    for pts in (
        [(11, 24), (12, 25), (12, 26), (13, 27)],
        [(20, 25), (20, 26), (20, 27)],
        [(31, 24), (30, 25), (30, 26), (29, 27)],
    ):
        paint_thorny_cane(mc, pts, thick=2)

    # 2. High overarching thorny canes behind/over upper shoulders (left-dominant arch + right runner)
    paint_thorny_cane(
        mc,
        [(5, 9), (7, 7), (9, 5), (11, 4), (13, 4), (15, 5), (17, 6), (19, 8)],
        thorns=[(8, 4), (12, 3), (16, 4)],
    )
    paint_thorny_cane(
        mc,
        [(29, 8), (32, 7), (34, 6), (37, 6), (39, 7), (41, 8), (43, 10)],
        thorns=[(35, 5), (40, 6)],
    )

    # 3. Staggered 3/4 bramble leaf mounds (tall upper-left crown cx=15,cy=11 -> sprawling right apron cx=35,cy=16)
    sculpt_bramble_mound(mc, 27, 12, 7, 5, shaded=True, seed=4)
    sculpt_bramble_mound(mc, 15, 11, 8, 6, shaded=False, seed=11)
    sculpt_bramble_mound(mc, 38, 15, 6, 5, shaded=True, seed=17)
    sculpt_bramble_mound(mc, 8, 17, 6, 5, shaded=False, seed=23)
    darken_pocket(mc, 19, 13, 9, 4, drop=2, floor=0)

    sculpt_bramble_mound(mc, 23, 17, 7, 5, shaded=False, seed=29)
    sculpt_bramble_mound(mc, 35, 20, 7, 5, shaded=False, seed=35)
    sculpt_bramble_mound(mc, 11, 21, 7, 5, shaded=False, seed=41)
    paint_tuft(mc, 23, 23, 8, 4, "oak_foliage", 2, shape=1)
    darken_pocket(mc, 15, 20, 6, 4, drop=2, floor=0)

    # Organic scalloped daylight notches under the thorny cane arches
    kept_holes = [(15, 22, 3, 3), (29, 22, 3, 3)]
    for hx, hy, hw, hh in kept_holes:
        mc.R(hx, hy, hw, hh, None)
    mc.P(16, 23, "oak_bark", 2)
    mc.P(30, 23, "oak_bark", 2)

    # 4. Lateral trailing thorny runner canes on far-left & far-right flanks
    paint_thorny_cane(
        mc,
        [(4, 14), (3, 16), (2, 18), (2, 20)],
        thorns=[(2, 13), (1, 18)],
    )
    paint_thorny_cane(
        mc,
        [(42, 14), (44, 16), (44, 18), (45, 20), (45, 22)],
        thorns=[(44, 13), (46, 18)],
    )

    # 5. Redistributed ripe red raspberries, dark violet blackberries, and 4-petal cream blossoms
    for bx, by in ((11, 13), (21, 11), (31, 13), (8, 22), (25, 22)):
        paint_red_berry(mc, bx, by)
    for vx, vy in ((17, 9), (13, 18), (26, 17), (37, 19)):
        paint_dark_berry(mc, vx, vy)
    for fx, fy in ((9, 8), (23, 8), (6, 18), (33, 16), (40, 21)):
        paint_bramble_blossom(mc, fx, fy)

    polish_canvas(mc, 26, keep_holes=kept_holes)
    hug_foot_shadow(mc, 3, 45, 22, mat="oak_foliage", t=0)
    return mc


def build_bramble_berry_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Twin-hummock saddle bramble thicket with tall right crown & crossing central thorny canes."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Short angled woody basal cane forks peeking 2-3px beneath overhanging foliage skirt
    for pts in (
        [(10, 24), (9, 25), (9, 26)],
        [(21, 24), (22, 25), (22, 26), (23, 27)],
        [(35, 24), (36, 25), (37, 26)],
    ):
        paint_thorny_cane(mc, pts, thick=2)

    # 2. Crossing vaulting thorny canes over central saddle + high right crown arch
    paint_thorny_cane(
        mc,
        [(16, 10), (18, 8), (21, 6), (24, 6), (27, 7), (29, 9)],
        thorns=[(20, 5), (25, 5)],
    )
    paint_thorny_cane(
        mc,
        [(28, 7), (31, 5), (34, 4), (37, 4), (40, 6), (42, 8)],
        thorns=[(33, 3), (38, 3), (42, 6)],
    )
    paint_thorny_cane(
        mc,
        [(5, 9), (7, 7), (10, 6), (13, 7)],
        thorns=[(6, 6), (11, 5)],
    )

    # 3. Twin-crown 3/4 foliage mounds (left mound cx=12,cy=13; taller right mound cx=34,cy=11; low center apron cx=24,cy=19)
    sculpt_bramble_mound(mc, 34, 11, 8, 6, shaded=False, seed=7)
    sculpt_bramble_mound(mc, 12, 13, 7, 5, shaded=False, seed=13)
    sculpt_bramble_mound(mc, 40, 17, 6, 5, shaded=True, seed=19)
    sculpt_bramble_mound(mc, 7, 18, 6, 5, shaded=False, seed=25)
    darken_pocket(mc, 18, 12, 11, 5, drop=2, floor=0)

    sculpt_bramble_mound(mc, 24, 18, 8, 5, shaded=False, seed=31)
    sculpt_bramble_mound(mc, 13, 21, 7, 4, shaded=False, seed=37)
    sculpt_bramble_mound(mc, 34, 21, 8, 4, shaded=True, seed=43)
    paint_tuft(mc, 25, 23, 8, 4, "oak_foliage", 1, shape=0)

    # Airy under-cane daylight pockets
    kept_holes = [(17, 22, 3, 3), (31, 22, 3, 3)]
    for hx, hy, hw, hh in kept_holes:
        mc.R(hx, hy, hw, hh, None)
    mc.P(18, 23, "oak_bark", 2)
    mc.P(32, 23, "oak_bark", 1)

    # Hooked outer thorny bramble runners
    paint_thorny_cane(mc, [(3, 13), (2, 15), (2, 18), (1, 20)], thorns=[(2, 12), (1, 17)])
    paint_thorny_cane(mc, [(43, 12), (44, 15), (45, 18), (45, 21)], thorns=[(45, 13), (46, 19)])

    # 4. Distinct berry & blossom constellation concentrated along central apron & twin shoulders
    for bx, by in ((8, 14), (20, 16), (28, 14), (13, 22), (35, 18)):
        paint_red_berry(mc, bx, by)
    for vx, vy in ((13, 10), (31, 9), (24, 21), (39, 15), (7, 21)):
        paint_dark_berry(mc, vx, vy)
    for fx, fy in ((10, 9), (35, 8), (16, 17), (27, 19), (41, 20)):
        paint_bramble_blossom(mc, fx, fy)

    polish_canvas(mc, 26, keep_holes=kept_holes)
    hug_foot_shadow(mc, 3, 45, 22, mat="oak_foliage", t=0)
    return mc


# ==============================================================================
# 3. bd-eco-rock-mossy-ledge-v2 & v3 (48x32, formClass=B)
# ==============================================================================
def sculpt_slate_block(
    mc: MaterialCanvas,
    top_rows: Sequence[tuple[int, int, int]],
    front_rows: Sequence[tuple[int, int, int]],
    *,
    split_x: int,
    seed: int = 1,
    top_bright: int = 4,
) -> None:
    """Faceted 3/4 angular-organic Beodeul slate block with 35-45% beveled top plane (45-deg top-left sun)."""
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
                _, raw = tex_cluster(x, y, "slate_stone", 1, s=seed + 9, scale=3, amt=0.25)
                lvl = max(0, min(2, raw))
            else:
                lvl = 0
            mc.P(x, y, "slate_stone", st(lvl))


def paint_moss_lobe(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, cast: bool = True) -> None:
    """Crisp stepped Keyaki 3/4 moss cushion lobe (oak_foliage 1..5, top-left lit + stone overhang shadow)."""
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
            elif cur is not None and cur[0] == "oak_foliage" and cur[1] >= 3:
                mc.P(x + dx, y + h, "oak_foliage", 1)


def paint_moss_cluster(
    mc: MaterialCanvas,
    lobes: Sequence[tuple[int, int, int, int]],
    *,
    sprigs: Sequence[tuple[int, int]] = (),
    drips: Sequence[tuple[int, int, int]] = (),
) -> None:
    """Overlapping asymmetric 3D moss blanket with jagged upper-left sprigs & draping rock-lip tendrils."""
    for lx, ly, lw, lh in lobes:
        paint_moss_lobe(mc, lx, ly, lw, lh, cast=True)
    # Blend adjacent moss pillows into a single organic blanket (no uniform separate round buns!)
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


def paint_cleft_sedge_fan(mc: MaterialCanvas, cx: int, base_y: int, *, wide: bool = True) -> None:
    """Sculpt a lush 5-blade 3/4 cleft fern/sedge fan sprouting brightly against a dark rocky crevice."""
    mc.R(cx - 4, base_y - 4, 9, 4, "oak_foliage", 0)
    mc.R(cx - 3, base_y - 3, 7, 3, "oak_foliage", 2)
    # Tall central blade (11px tall, bright top-left edge)
    for dy, (dx, w, hi, lo) in enumerate(
        [
            (0, 2, 5, 4),
            (-1, 2, 5, 4),
            (-1, 3, 5, 4),
            (-1, 3, 5, 3),
            (-1, 3, 5, 3),
            (-1, 3, 4, 3),
            (-1, 3, 4, 3),
            (-1, 2, 4, 2),
            (-1, 2, 3, 2),
        ]
    ):
        y = base_y - 11 + dy
        mc.R(cx + dx, y, max(1, (w + 1) // 2), 1, "oak_foliage", hi)
        if w > 1:
            mc.R(cx + dx + (w + 1) // 2, y, w - (w + 1) // 2, 1, "oak_foliage", lo)
    # Upper-left & lower-left fanning blades
    for idx, (ox, oy) in enumerate([(-7, -9), (-6, -8), (-5, -7), (-4, -5), (-3, -4), (-2, -2), (-2, -1)]):
        mc.R(cx + ox, base_y + oy, 2, 1, "oak_foliage", 5 if idx < 5 else 4)
        mc.P(cx + ox + 2, base_y + oy, "oak_foliage", 3)
        if wide and idx >= 1:
            mc.R(cx + ox - 1, base_y + oy + 3, 2, 1, "oak_foliage", 5 if idx < 4 else 4)
            mc.P(cx + ox + 1, base_y + oy + 3, "oak_foliage", 3)
    # Upper-right & lower-right fanning blades
    for idx, (ox, oy) in enumerate([(5, -8), (4, -7), (3, -6), (2, -4), (2, -3), (1, -2), (1, -1)]):
        mc.P(cx + ox, base_y + oy, "oak_foliage", 5 if idx < 4 else 4)
        mc.R(cx + ox + 1, base_y + oy, 2, 1, "oak_foliage", 4 if idx < 3 else 2)
        if wide and idx >= 1:
            mc.P(cx + ox + 2, base_y + oy + 3, "oak_foliage", 5 if idx < 3 else 4)
            mc.R(cx + ox + 3, base_y + oy + 3, 2, 1, "oak_foliage", 3 if idx < 3 else 2)


def build_rock_mossy_ledge_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Right-high stepped 3/4 mossy slate escarpment stepping down left, cleft fern on right-center."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Mid-left stepped slate terrace (x=5..23, y=9..25; occupies cell (0,0) solidly with 3/4 top bevel y=9..15)
    sculpt_slate_block(
        mc,
        [(9, 8, 21), (10, 6, 22), (11, 5, 23), (12, 5, 23), (13, 5, 23), (14, 6, 22), (15, 6, 22)],
        [(16, 5, 23), (17, 5, 23), (18, 5, 23), (19, 6, 22), (20, 6, 22), (21, 6, 22), (22, 7, 21), (23, 8, 20)],
        split_x=15,
        seed=17,
        top_bright=4,
    )
    mc.R(6, 11, 8, 4, "slate_stone", st(4))  # cream-slate sunlit left table plane
    mc.R(6, 15, 10, 1, "slate_stone", st(4))

    # 2. Dominant higher upper-right 3/4 slate escarpment ledge (x=19..43, y=6..26; 40% top plane y=6..14)
    sculpt_slate_block(
        mc,
        [
            (6, 23, 38),
            (7, 21, 41),
            (8, 20, 42),
            (9, 19, 43),
            (10, 19, 43),
            (11, 19, 43),
            (12, 20, 42),
            (13, 20, 41),
            (14, 21, 40),
        ],
        [
            (15, 19, 43),
            (16, 19, 43),
            (17, 19, 43),
            (18, 19, 42),
            (19, 20, 42),
            (20, 20, 42),
            (21, 20, 41),
            (22, 20, 41),
            (23, 21, 40),
            (24, 21, 39),
            (25, 22, 38),
            (26, 23, 36),
        ],
        split_x=31,
        seed=31,
        top_bright=4,
    )
    # Crisp 3/4 exposed cream & sage-slate top facets + horizontal strata cleft on escarpment face
    mc.R(21, 10, 9, 4, "slate_stone", st(4))
    mc.R(30, 11, 7, 3, "slate_stone", st(3))
    mc.R(18, 15, 2, 9, "slate_stone", st(0))  # vertical step shadow seam onto left terrace
    mc.R(23, 19, 11, 2, "slate_stone", st(0))
    mc.R(23, 21, 9, 1, "slate_stone", st(3))

    # 3. Foreground-left low stepped slate plinth slab (x=2..17, y=19..27) + foreground-right anchor stone (x=35..46, y=19..28)
    sculpt_slate_block(
        mc,
        [(19, 4, 15), (20, 3, 16), (21, 2, 17), (22, 2, 17), (23, 3, 16)],
        [(24, 2, 17), (25, 3, 17), (26, 3, 16), (27, 4, 15)],
        split_x=10,
        seed=43,
        top_bright=4,
    )
    mc.R(4, 20, 7, 3, "slate_stone", st(4))

    sculpt_slate_block(
        mc,
        [(19, 37, 44), (20, 36, 45), (21, 35, 46), (22, 35, 46), (23, 36, 45)],
        [(24, 35, 46), (25, 36, 46), (26, 36, 45), (27, 37, 44)],
        split_x=40,
        seed=59,
        top_bright=3,
    )
    mc.R(36, 21, 5, 2, "slate_stone", st(4))

    # 4. Asymmetric draping 3D moss blanket over upper-right crest & left terrace shoulder
    paint_moss_cluster(
        mc,
        [(33, 6, 8, 5), (27, 4, 9, 6), (21, 5, 8, 5)],
        sprigs=[(25, 3), (30, 3), (21, 4)],
        drips=[(25, 10, 3), (33, 10, 2)],
    )
    paint_moss_cluster(
        mc,
        [(8, 8, 7, 4), (13, 9, 6, 4)],
        sprigs=[(9, 7)],
        drips=[(12, 12, 2)],
    )

    # 5. Cleft sedge/fern fan sprouting from the center-right lower rock crevice (cx=26, base_y=27)
    paint_cleft_sedge_fan(mc, 26, 27, wide=True)

    polish_canvas(mc, 28)
    hug_foot_shadow(mc, 3, 45, 23, mat="oak_foliage", t=0)
    return mc


def build_rock_mossy_ledge_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Twin-buttress split slate outcrop with wide recessed central 3/4 table terrace."""
    mc = MaterialCanvas(48, 32, ramps)

    # 1. Upper-left blocky 3/4 slate buttress (x=4..21, y=6..25; crisp 40% top bevel y=6..13)
    sculpt_slate_block(
        mc,
        [(6, 7, 19), (7, 5, 20), (8, 4, 21), (9, 4, 21), (10, 4, 21), (11, 5, 20), (12, 5, 20), (13, 6, 19)],
        [(14, 4, 21), (15, 4, 21), (16, 4, 21), (17, 4, 20), (18, 5, 20), (19, 5, 20), (20, 5, 19), (21, 6, 18), (22, 6, 17)],
        split_x=13,
        seed=23,
        top_bright=4,
    )
    mc.R(6, 9, 8, 4, "slate_stone", st(4))
    mc.R(6, 13, 9, 1, "slate_stone", st(4))

    # 2. Upper-right angled 3/4 slate buttress (x=27..45, y=8..25; occupies cell (2,0) cleanly, top plane y=8..14)
    sculpt_slate_block(
        mc,
        [(8, 30, 42), (9, 28, 44), (10, 27, 45), (11, 27, 45), (12, 27, 45), (13, 28, 44), (14, 28, 43)],
        [(15, 27, 45), (16, 27, 45), (17, 27, 45), (18, 28, 45), (19, 28, 44), (20, 29, 44), (21, 29, 43), (22, 30, 42), (23, 31, 41)],
        split_x=36,
        seed=37,
        top_bright=4,
    )
    mc.R(28, 10, 8, 4, "slate_stone", st(4))
    mc.R(36, 11, 6, 3, "slate_stone", st(3))

    # Shaded cleft chasm between twin buttresses behind central table
    mc.R(19, 11, 9, 5, "slate_stone", st(0))

    # 3. Wide foreground central stepped 3/4 slate table slab (x=13..35, y=14..27; broad flat top y=14..20)
    sculpt_slate_block(
        mc,
        [(14, 16, 32), (15, 14, 34), (16, 13, 35), (17, 13, 35), (18, 13, 35), (19, 14, 34), (20, 15, 33)],
        [(21, 13, 35), (22, 13, 35), (23, 14, 35), (24, 14, 34), (25, 15, 33), (26, 16, 32), (27, 18, 30)],
        split_x=25,
        seed=51,
        top_bright=4,
    )
    mc.R(15, 16, 10, 4, "slate_stone", st(4))
    mc.R(25, 17, 7, 3, "slate_stone", st(3))
    mc.R(15, 20, 11, 1, "slate_stone", st(4))
    mc.R(17, 24, 13, 1, "slate_stone", st(0))

    # Low flanking step stones at far bottom-left (x=2..11, y=20..27) and far bottom-right (x=37..46, y=21..28)
    sculpt_slate_block(
        mc,
        [(20, 4, 11), (21, 3, 12), (22, 2, 12), (23, 3, 11)],
        [(24, 2, 12), (25, 3, 11), (26, 3, 11), (27, 4, 10)],
        split_x=7,
        seed=63,
        top_bright=3,
    )
    mc.R(4, 21, 5, 2, "slate_stone", st(4))

    sculpt_slate_block(
        mc,
        [(21, 38, 44), (22, 37, 45), (23, 37, 46), (24, 38, 45)],
        [(25, 37, 46), (26, 37, 45), (27, 38, 44)],
        split_x=41,
        seed=71,
        top_bright=3,
    )

    # 4. Draping 3D moss blanket on upper-left crest, central saddle bridge, and right ledge seam
    paint_moss_cluster(
        mc,
        [(11, 5, 8, 5), (6, 4, 8, 5)],
        sprigs=[(7, 3), (12, 4)],
        drips=[(10, 9, 3), (15, 9, 2)],
    )
    paint_moss_cluster(
        mc,
        [(32, 7, 9, 5), (28, 8, 6, 4)],
        sprigs=[(33, 6)],
        drips=[(35, 11, 2)],
    )

    # 5. Prominent cleft sedge/fern fan rising from left-center rock cleft + smaller right-corner tuft
    paint_cleft_sedge_fan(mc, 13, 27, wide=True)
    paint_moss_cluster(mc, [(34, 21, 6, 4)], sprigs=[(35, 20)])

    polish_canvas(mc, 28)
    hug_foot_shadow(mc, 3, 45, 23, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-fern-royal-tall-v2.png", build_fern_royal_tall_v2, "bd_eco_b81/pieces/bd-eco-fern-royal-tall.png"),
        ("bd-eco-fern-royal-tall-v3.png", build_fern_royal_tall_v3, "bd_eco_b81/pieces/bd-eco-fern-royal-tall.png"),
        ("bd-eco-bramble-berry-v2.png", build_bramble_berry_v2, "bd_eco_b00_harvested/pieces/bd-eco-bramble-berry.png"),
        ("bd-eco-bramble-berry-v3.png", build_bramble_berry_v3, "bd_eco_b00_harvested/pieces/bd-eco-bramble-berry.png"),
        ("bd-eco-rock-mossy-ledge-v2.png", build_rock_mossy_ledge_v2, "bd_eco_b00_harvested/pieces/bd-eco-rock-mossy-ledge.png"),
        ("bd-eco-rock-mossy-ledge-v3.png", build_rock_mossy_ledge_v3, "bd_eco_b00_harvested/pieces/bd-eco-rock-mossy-ledge.png"),
    ]
    for filename, builder, base_rel in targets:
        canvas = builder(ramps)
        masked = apply_base_cell_mask(canvas.to_image(), base_rel)
        out_path = OUT_DIR / filename
        masked.save(out_path, format="PNG")
        print(f"Wrote {out_path} ({masked.width}x{masked.height})")


if __name__ == "__main__":
    main()
