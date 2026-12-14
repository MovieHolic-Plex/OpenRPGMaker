"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b12 (1 sprite)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Draw a chunky 2-6px stepped pixel tuft pad with optional corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if (notch & 1) and dx == 0 and dy == 0:
                    continue
                if (notch & 2) and dx == w - 1 and dy == 0:
                    continue
                if (notch & 4) and dx == 0 and dy == h - 1:
                    continue
                if (notch & 8) and dx == w - 1 and dy == h - 1:
                    continue
            c.P(x + dx, y + dy, mat, t)


def oak_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mat: str = "foliage",
    bright_crown: bool = True,
    deep_base: bool = True,
    variant: int = 0,
) -> None:
    """Sculpt one 3D clay broadleaf lobe from overlapping stepped 2-5px keyaki leaf tufts.

    Lit from 45-deg top-left with strict selective outlining:
      - Open sunlit top-left edges (tones 4..5, zero dark border ring)
      - Stepped mid-tone leaf clusters (tones 2..3) with tex_cluster variation
      - Darkest shades (0..1) reserved strictly for bottom-right overhangs & deep crevices
    """
    if deep_base:
        pad(c, x + w // 4, y + h - 3, max(3, w - w // 4 - 1), 2, mat, 0, notch=12)
        pad(c, x + w // 3, y + h - 1, max(3, w // 2 - 1), 1, mat, 0, notch=0)
        pad(c, x + w - 4, y + h // 3, 4, max(3, h - h // 3 - 2), mat, 0, notch=10)
    pad(c, x + 2, y + h - 4, max(4, w - 4), 3, mat, 1, notch=12)
    pad(c, x + w - 5, y + 2, 4, max(3, h - 4), mat, 1, notch=10)

    # Cool shadow-green lower-left & right-mid clusters (tone 2)
    pad(c, x + 1, y + h // 2, max(4, w - 3), max(3, h // 2 - 1), mat, 2, notch=15)
    pad(c, x + w // 2, y + 1, max(3, w // 2 - 1), max(3, h - 3), mat, 2, notch=11)

    # Rich mid-forest leaf tuft blocks with 3px cluster variation & serrated projections (tone 3)
    mw, mh = max(4, w - 3), max(3, h - 4)
    for dy in range(mh):
        for dx in range(mw):
            if (dx in (0, mw - 1)) and (dy in (0, mh - 1)):
                continue
            _, tt = tex_cluster(x + 1 + dx, y + 1 + dy, mat, 3, s=17 + variant * 7, scale=3, amt=0.26)
            c.P(x + 1 + dx, y + 1 + dy, mat, max(2, min(4, tt)))

    pad(c, x, y + 2 + (variant % 2), 3, max(2, h // 2 - 1), mat, 3, notch=5)
    pad(c, x + w - 3, y + 2, 2, max(2, h // 3), mat, 2, notch=2)
    if w >= 10:
        pad(c, x + w // 2 + 1, y + h // 2, 3, 2, mat, 1, notch=0)
        pad(c, x + w // 3, y + h // 2 + 1, 3, 2, mat, 2, notch=0)

    # Sunlit 45-deg top-left olive-green stepped tuft clusters (tone 4, open silhouette edge)
    tw = max(3, (w * 3) // 5)
    th = max(2, (h * 3) // 5)
    pad(c, x + 1, y, tw, max(2, th - 1), mat, 4, notch=3)
    pad(c, x, y + 1, max(3, tw - 1), max(2, th - 1), mat, 4, notch=5)
    if w >= 9:
        pad(c, x + tw, y + 2 + (variant % 2), max(2, w - tw - 3), 2, mat, 4, notch=0)

    # Bright chartreuse crown tuft tips (tone 5, contiguous 2-5px clusters)
    if bright_crown:
        cw = max(2, min(5, w // 3 + 1))
        pad(c, x + 2, y, cw, 2, mat, 5, notch=1)
        if w >= 9 and h >= 7:
            pad(c, x + 1, y + 2, max(2, cw - 1), 2, mat, 5, notch=0)
        if w >= 13:
            pad(c, x + 2 + cw + 1, y + 1, 3, 2, mat, 5, notch=0)


def bark_stem(c: MaterialCanvas, pts: list[tuple[int, int, int]], *, lit_left: bool = True) -> None:
    """Draw a chunky >=3px 3/4 trunk/branch from `(x_left, y, width)` slices with bark furrow shading."""
    for idx, (x, y, w) in enumerate(pts):
        for dx in range(w):
            if dx == 0:
                t = 3 if (lit_left and idx % 5 != 4) else 2
            elif dx == w - 1:
                t = 0
            elif dx == 1 and w >= 4:
                t = 2 if (idx % 3 != 0) else 3
            else:
                t = 1 if (dx >= w // 2) else 2
            c.P(x + dx, y, "bark", t)


def draw_mossy_boulder(c: MaterialCanvas, x: int, y: int) -> None:
    """Sculpt a 12x9 3/4 mossy forest-edge slate boulder (~45% bright top plane + shaded front/right face)."""
    # Shaded lower-right & front vertical faces (y+4 .. y+8)
    pad(c, x + 1, y + 4, 11, 5, "stone", 1, notch=12)
    pad(c, x + 7, y + 3, 5, 6, "stone", 0, notch=10)
    pad(c, x + 2, y + 7, 9, 2, "stone", 0, notch=12)
    pad(c, x + 1, y + 4, 6, 3, "stone", 2, notch=4)
    # 3/4 sunlit top plane (y .. y+3, 4px out of 9px total height = 44% top plane)
    pad(c, x + 1, y, 9, 4, "stone", 3, notch=3)
    pad(c, x + 2, y, 6, 3, "stone", 4, notch=1)
    # 1px bright front bevel along lip of top plane + 1px dark under-lip crease
    c.HL(x + 2, y + 3, 6, "stone", 4)
    c.HL(x + 2, y + 4, 6, "stone", 1)
    # Chunky mossy cap tuft draping over top-left shoulder of the boulder
    pad(c, x, y + 1, 5, 3, "moss", 3, notch=5)
    pad(c, x + 1, y, 4, 2, "moss", 4, notch=1)
    pad(c, x + 1, y + 1, 2, 2, "moss", 5, notch=0)
    pad(c, x + 2, y + 3, 3, 2, "moss", 2, notch=0)


def draw_fern_rosette(c: MaterialCanvas, cx: int, cy: int, *, flip: bool = False) -> None:
    """Draw a chunky 3/4 5-frond forest fern rosette (2-3px thick stepped blades, zero 1px wires)."""
    s = -1 if flip else 1

    # Back-upper fronds (4-connected chunky 3px blades arching up-left and up-right)
    for step, (ox, oy, w, h, t) in enumerate([
        (-2 * s, -5, 3, 3, 3),
        (-4 * s, -6, 3, 3, 4),
        (-6 * s, -7, 3, 2, 5 if not flip else 4),
        (2 * s, -5, 3, 3, 2),
        (4 * s, -6, 3, 3, 3),
        (6 * s, -7, 3, 2, 4 if flip else 3),
    ]):
        bx = cx + ox - (w - 1 if ox < 0 else 0)
        pad(c, bx, cy + oy, w, h, "foliage", t, notch=0)
        if step in (1, 4):
            c.HL(bx, cy + oy + h, w, "foliage", 1)

    # Dark shaded central rosette heart
    pad(c, cx - 3, cy - 3, 7, 5, "foliage", 0, notch=15)
    pad(c, cx - 2, cy - 3, 5, 4, "foliage", 1, notch=0)

    # Sweeping left outer frond (sunlit 4..5 upper blade + 1..2 underside)
    pad(c, cx - 6, cy - 3, 4, 3, "foliage", 4, notch=1)
    pad(c, cx - 8, cy - 2, 4, 3, "foliage", 5, notch=5)
    pad(c, cx - 9, cy - 1, 3, 2, "foliage", 4, notch=0)
    c.HL(cx - 8, cy + 1, 5, "foliage", 1)

    # Sweeping right outer frond (mid-green 3..4 top + shaded 0..1 underside overhang)
    pad(c, cx + 3, cy - 3, 4, 3, "foliage", 3, notch=2)
    pad(c, cx + 5, cy - 2, 4, 3, "foliage", 3, notch=10)
    pad(c, cx + 6, cy - 1, 3, 2, "foliage", 2, notch=0)
    pad(c, cx + 4, cy, 4, 2, "foliage", 0, notch=8)

    # Front-left & front-right drooping 3/4 fronds (staggered Y-depth)
    pad(c, cx - 5, cy, 4, 3, "foliage", 4, notch=4)
    pad(c, cx - 6, cy + 1, 3, 2, "foliage", 5, notch=0)
    c.HL(cx - 5, cy + 3, 4, "foliage", 1)

    pad(c, cx + 1, cy + 1, 4, 3, "foliage", 2, notch=8)
    pad(c, cx + 2, cy + 2, 3, 2, "foliage", 1, notch=0)
    c.HL(cx + 1, cy, 3, "foliage", 3)

    # Unfurling central fiddlehead shoot (2x3px chunky highlight)
    pad(c, cx - 1, cy - 4, 2, 3, "foliage", 5, notch=0)
    c.P(cx + 1, cy - 3, "foliage", 4)


def draw_grove_sapling_skirt() -> None:
    """bd-eco-grove-sapling-skirt (64x48, 4x3): Graduated 3/4 ecotone cluster of medium sapling, low shrubs, and ferns."""
    c = MaterialCanvas(64, 48, RAMPS)

    # ── 1. Back-Left Medium Oak Sapling Trunk & Forked Boughs (y=19..39) ──
    main_trunk = [
        (21, 21, 4),
        (21, 22, 4),
        (21, 23, 5),
        (21, 24, 5),
        (21, 25, 5),
        (21, 26, 5),
        (21, 27, 5),
        (20, 28, 6),
        (20, 29, 6),
        (20, 30, 6),
        (20, 31, 6),
        (20, 32, 6),
        (19, 33, 7),
        (19, 34, 8),
        (18, 35, 9),
        (17, 36, 11),
        (16, 37, 13),
        (15, 38, 14),
    ]
    bark_stem(c, main_trunk)
    # Forked 3px upper-left & upper-right branches
    bark_stem(c, [(16, 20, 3), (17, 21, 3), (18, 22, 3), (19, 23, 3)])
    bark_stem(c, [(27, 21, 3), (26, 22, 3), (25, 23, 3), (25, 24, 3)], lit_left=False)
    # 3/4 splayed root toes & deep bark crevices
    pad(c, 15, 36, 3, 3, "bark", 3, notch=1)
    pad(c, 21, 36, 3, 4, "bark", 2, notch=0)
    pad(c, 26, 36, 3, 3, "bark", 1, notch=2)
    c.VL(20, 36, 3, "bark", 0)
    c.VL(24, 35, 4, "bark", 0)
    # Cast shadow directly under the sapling canopy overhang
    pad(c, 21, 23, 5, 3, "bark", 0, notch=0)
    c.P(21, 25, "bark", 1)

    # ── 2. Medium Sapling Multi-Lobed Canopy (4 stepped 3D clay lobes, y=3..26) ──
    oak_lobe(c, 23, 8, 14, 11, bright_crown=True, deep_base=True, variant=1)   # back-right upper lobe
    oak_lobe(c, 7, 13, 15, 12, bright_crown=True, deep_base=True, variant=2)   # left spreading bough
    oak_lobe(c, 22, 15, 15, 11, bright_crown=False, deep_base=True, variant=0)  # front-right lower bough
    # Inter-lobe shadow pocket before painting apex crown
    pad(c, 18, 14, 10, 3, "foliage", 0, notch=12)
    pad(c, 21, 16, 4, 5, "foliage", 1, notch=0)
    oak_lobe(c, 13, 3, 16, 13, bright_crown=True, deep_base=False, variant=3)  # sunlit top-left apex crown
    # Crisp shaded underside crease on apex overlap (bottom-right only, keeping top-left open!)
    pad(c, 19, 14, 9, 2, "foliage", 1, notch=0)
    pad(c, 25, 12, 3, 3, "foliage", 1, notch=0)

    # ── 3. Mid-Right Graduated Young Woody Shrub-Sapling (y=14..40) ──
    # Twin V-angled 3-4px woody stems
    bark_stem(c, [(43, 28, 3), (44, 29, 3), (44, 30, 3), (45, 31, 3), (45, 32, 4), (45, 33, 4), (44, 34, 5), (44, 35, 6)])
    bark_stem(c, [(50, 28, 3), (49, 29, 3), (49, 30, 3), (48, 31, 3), (48, 32, 3), (48, 33, 3)], lit_left=False)
    pad(c, 45, 29, 6, 2, "bark", 0, notch=0)  # under-canopy stem shadow

    oak_lobe(c, 46, 19, 13, 11, bright_crown=True, deep_base=True, variant=1)  # right mid lobe
    oak_lobe(c, 36, 20, 12, 11, bright_crown=True, deep_base=True, variant=2)  # left bridging lobe
    # Deep inter-tree ecotone separation crease between main sapling (x<=36) and secondary sapling
    pad(c, 35, 20, 3, 6, "foliage", 0, notch=5)
    oak_lobe(c, 40, 14, 14, 10, bright_crown=True, deep_base=False, variant=0)  # sunlit secondary crown
    pad(c, 45, 22, 7, 2, "foliage", 1, notch=0)

    # ── 4. Mid-Left Mossy 3/4 Slate Boulder & Root-Collar Moss (x=8..20, y=31..40) ──
    draw_mossy_boulder(c, 8, 31)
    pad(c, 19, 37, 4, 3, "moss", 3, notch=1)
    pad(c, 20, 37, 2, 2, "moss", 4, notch=0)

    # ── 5. Front-Center Low Ecotone Broadleaf & Bellflower Shrub (x=24..44, y=28..43) ──
    oak_lobe(c, 32, 30, 12, 12, mat="moss", bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 24, 28, 13, 14, mat="foliage", bright_crown=True, deep_base=True, variant=1)
    # Contiguous 2x2 / 3x2 forest bellflower bloom clusters on sunlit upper-left shrub cushions
    pad(c, 27, 30, 3, 2, "bloom", 2, notch=0)
    c.P(27, 30, "bloom", 3)
    c.P(29, 31, "bloom", 1)
    pad(c, 32, 33, 2, 2, "bloom", 2, notch=0)
    c.P(32, 33, "bloom", 3)
    pad(c, 38, 32, 2, 2, "bloom", 1, notch=0)
    c.P(38, 32, "bloom", 2)

    # ── 6. Tucked Forest Ecotone Mushroom Pair (x=41..46, y=38..43) ──
    # Chunky 2x3 cream stalk + 5x3 3/4 warm ochre cap top plane
    pad(c, 42, 40, 3, 3, "fungi", 3, notch=0)
    c.VL(44, 40, 3, "fungi", 2)
    pad(c, 40, 38, 6, 3, "fungi", 1, notch=3)
    pad(c, 41, 38, 4, 2, "fungi", 2, notch=1)
    pad(c, 41, 38, 2, 2, "fungi", 3, notch=0)

    # ── 7. Front-Left & Front-Right 3/4 Forest Fern Skirt Rosettes (y=32..45) ──
    draw_fern_rosette(c, 11, 41, flip=False)
    draw_fern_rosette(c, 53, 41, flip=True)

    # ── 8. Grounded 2px Opaque Contact Shadow Across Entire Ecotone Footprint ──
    c.foot_shadow(4, 43, 15, h=2, mat="foliage", t=0)   # front-left fern & boulder skirt
    c.foot_shadow(16, 39, 12, h=2, mat="bark", t=0)     # main sapling root flare
    c.foot_shadow(25, 42, 18, h=2, mat="foliage", t=0)  # front-center low shrub
    c.foot_shadow(41, 43, 6, h=2, mat="bark", t=0)      # tucked mushroom pair
    c.foot_shadow(45, 43, 16, h=2, mat="foliage", t=0)  # front-right fern skirt

    out_path = OUT_DIR / "bd-eco-grove-sapling-skirt.png"
    c.save(out_path)
    print(f"Generated {out_path}")


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_grove_sapling_skirt()
