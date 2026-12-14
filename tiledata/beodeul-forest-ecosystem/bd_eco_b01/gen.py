"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b01 (4 sprites)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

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
      - Stepped mid-tone leaf clusters (tones 2..3)
      - Darkest shades (0..1) reserved strictly for bottom-right overhangs & deep crevices
    """
    # 1. Shaded bottom-right overhang & lower belly (tones 0..1 sel-out lip + tone 2 shadow cup)
    if deep_base:
        pad(c, x + w // 4, y + h - 3, max(3, w - w // 4 - 1), 3, mat, 0, notch=12)
        pad(c, x + w - 4, y + h // 3, 4, max(3, h - h // 3 - 1), mat, 0, notch=10)
    pad(c, x + 2, y + h - 4, max(4, w - 4), 3, mat, 1, notch=12)
    pad(c, x + w - 5, y + 2, 4, max(3, h - 4), mat, 1, notch=10)

    # 2. Cool shadow-green lower-left & right-mid clusters (tone 2)
    pad(c, x + 1, y + h // 2, max(4, w - 3), max(3, h // 2 - 1), mat, 2, notch=15)
    pad(c, x + w // 2, y + 1, max(3, w // 2 - 1), max(3, h - 3), mat, 2, notch=11)

    # 3. Rich mid-forest leaf tuft blocks with serrated silhouette projections (tone 3)
    pad(c, x + 1, y + 1, max(4, w - 3), max(3, h - 4), mat, 3, notch=15)
    # Left & upper-right serrated 2-4px leaf-tip projections
    pad(c, x, y + 2 + (variant % 2), 3, max(2, h // 2 - 1), mat, 3, notch=5)
    pad(c, x + w - 3, y + 2, 2, max(2, h // 3), mat, 2, notch=2)
    if w >= 10:
        # Internal shaded leaf-pocket step so tone-3 never forms a flat rectangle
        pad(c, x + w // 2 + 1, y + h // 2, 3, 2, mat, 1, notch=0)
        pad(c, x + w // 3, y + h // 2 + 1, 3, 2, mat, 2, notch=0)

    # 4. Sunlit 45-deg top-left olive-green stepped tuft clusters (tone 4, open silhouette edge)
    tw = max(3, (w * 3) // 5)
    th = max(2, (h * 3) // 5)
    pad(c, x + 1, y, tw, max(2, th - 1), mat, 4, notch=3)
    pad(c, x, y + 1, max(3, tw - 1), max(2, th - 1), mat, 4, notch=5)
    if w >= 9:
        # Secondary stepped catchlight tuft on mid-right ridge
        pad(c, x + tw, y + 2 + (variant % 2), max(2, w - tw - 3), 2, mat, 4, notch=0)

    # 5. Bright chartreuse crown tuft tips (tone 5, contiguous 2-5px clusters, zero 1px confetti)
    if bright_crown:
        cw = max(2, min(5, w // 3 + 1))
        pad(c, x + 2, y, cw, 2, mat, 5, notch=1)
        if w >= 9 and h >= 7:
            pad(c, x + 1, y + 2, max(2, cw - 1), 2, mat, 5, notch=0)
        if w >= 12:
            pad(c, x + 2 + cw + 1, y + 1, 3, 2, mat, 5, notch=0)


def bark_stem(
    c: MaterialCanvas,
    pts: list[tuple[int, int, int]],
    *,
    lit_left: bool = True,
) -> None:
    """Draw a chunky >=3px 3/4 trunk/branch from `(x_left, y, width)` slices with bark furrow shading."""
    for idx, (x, y, w) in enumerate(pts):
        for dx in range(w):
            if dx == 0:
                t = 3 if (lit_left and idx % 4 != 3) else 2
            elif dx == w - 1:
                t = 0
            elif dx == 1 and w >= 4:
                t = 2 if (idx % 3 != 0) else 3
            else:
                t = 1 if (dx >= w // 2) else 2
            c.P(x + dx, y, "bark", t)


def draw_sapling_bushy() -> None:
    """bd-eco-tree-sapling-bushy (32x32, 2x2): Compact 3/4 bushy sapling, two distinct lobes + root-flared stem."""
    c = MaterialCanvas(32, 32, RAMPS)

    # Short sturdy root-flared stem (4-5px wide trunk flaring into 3/4 root toes)
    stem_slices = [
        (14, 18, 4),
        (14, 19, 4),
        (13, 20, 5),
        (13, 21, 5),
        (13, 22, 5),
        (13, 23, 5),
        (13, 24, 5),
        (12, 25, 6),
        (11, 26, 8),
        (10, 27, 10),
        (9, 28, 12),
    ]
    bark_stem(c, stem_slices)
    # Distinct 3/4 root toes + under-root crevices
    pad(c, 9, 27, 3, 2, "bark", 3, notch=1)   # sunlit left root ridge
    pad(c, 10, 28, 3, 2, "bark", 2, notch=0)
    pad(c, 14, 27, 3, 3, "bark", 2, notch=0)  # front center root toe
    c.P(13, 28, "bark", 0)                    # root cleft shadow
    c.P(13, 29, "bark", 0)
    c.P(17, 28, "bark", 0)
    pad(c, 18, 27, 3, 2, "bark", 1, notch=2)  # shaded right root toe
    pad(c, 19, 28, 3, 2, "bark", 0, notch=0)
    # Under-canopy cast shadow across upper stem
    pad(c, 13, 20, 5, 2, "bark", 0, notch=0)
    c.P(13, 21, "bark", 1)

    # Small mossy root-collar tufts hugging left/right base
    pad(c, 7, 27, 3, 2, "moss", 3, notch=1)
    pad(c, 8, 28, 2, 2, "moss", 4, notch=0)
    pad(c, 21, 28, 3, 2, "moss", 1, notch=2)

    # Left branchlet (3px thick) reaching into the lower-left lobe
    bark_stem(c, [(10, 18, 3), (11, 19, 3), (12, 20, 3)])

    # Back/under-crown core mass linking the two main lobes in 3D depth (5-6 sub-masses total)
    oak_lobe(c, 11, 10, 11, 10, bright_crown=False, deep_base=True, variant=1)

    # LOBE 1 (Upper-Right Main Crown Lobe — tall, full, 3 overlapping tuft sub-masses)
    oak_lobe(c, 17, 8, 12, 11, bright_crown=False, deep_base=True, variant=0)
    oak_lobe(c, 12, 3, 13, 10, bright_crown=True, deep_base=False, variant=1)
    oak_lobe(c, 16, 6, 11, 9, bright_crown=True, deep_base=True, variant=2)

    # Deep diagonal inter-lobe crevice + peek-through forked bark glimpse separating the 2 lobes
    pad(c, 13, 13, 5, 6, "foliage", 0, notch=3)
    pad(c, 14, 12, 4, 3, "foliage", 1, notch=0)
    # Peek-through 2x3 fork branch inside inter-lobe gap
    c.R(15, 15, 2, 3, "bark", 2)
    c.VL(16, 15, 3, "bark", 0)

    # LOBE 2 (Lower-Left Bushy Front Bough Lobe — compact & protruding forward-left)
    oak_lobe(c, 3, 12, 12, 10, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 6, 10, 10, 9, bright_crown=True, deep_base=False, variant=2)
    # Crisp shaded under-lip where Lobe 2 overhangs the stem
    pad(c, 6, 20, 9, 2, "foliage", 0, notch=4)
    pad(c, 5, 19, 8, 2, "foliage", 1, notch=0)

    # Grounded 2px opaque contact shadow
    c.foot_shadow(7, 29, 17, h=2, mat="foliage", t=0)
    c.save(OUT_DIR / "bd-eco-tree-sapling-bushy.png")


def draw_sapling_twin() -> None:
    """bd-eco-tree-sapling-twin (32x32, 2x2): Forked 3/4 broadleaf sapling pair over mossy turf (staggered Y-depth)."""
    c = MaterialCanvas(32, 32, RAMPS)

    # 1. Organic 3/4 Mossy Turf Mound at base (tapered natural woodland hummock, clear 3/4 top plane)
    pad(c, 6, 27, 20, 3, "moss", 1, notch=15)
    pad(c, 4, 28, 5, 2, "moss", 1, notch=5)
    pad(c, 22, 28, 5, 2, "moss", 0, notch=10)
    pad(c, 7, 25, 17, 4, "moss", 2, notch=15)
    pad(c, 8, 24, 14, 3, "moss", 3, notch=15)
    # Sunlit 3/4 top-plane moss tufts (contiguous 3-5px stepped clumps)
    pad(c, 8, 24, 5, 2, "moss", 4, notch=1)
    pad(c, 6, 26, 4, 2, "moss", 3, notch=1)
    pad(c, 11, 25, 4, 2, "moss", 4, notch=0)
    c.R(9, 24, 2, 2, "moss", 5)
    pad(c, 19, 25, 4, 2, "moss", 3, notch=2)
    pad(c, 21, 26, 4, 2, "moss", 2, notch=2)
    # Grounded front turf shadow lip
    pad(c, 8, 28, 15, 2, "moss", 0, notch=12)

    # 2. Staggered 3/4 Forked Twin Stems (back-left rooted at y=25, front-right rooted lower at y=27)
    bark_stem(c, [(12, 24, 5), (12, 25, 6), (11, 26, 7)])
    # Back-left taller stem rising up-left
    bark_stem(
        c,
        [
            (9, 14, 3),
            (9, 15, 3),
            (10, 16, 3),
            (10, 17, 3),
            (10, 18, 4),
            (11, 19, 4),
            (11, 20, 4),
            (11, 21, 4),
            (12, 22, 4),
            (12, 23, 4),
        ],
    )
    # Front-right leaning stem rising from closer/lower Y=27 out to right crown
    bark_stem(
        c,
        [
            (20, 18, 3),
            (19, 19, 3),
            (19, 20, 3),
            (18, 21, 3),
            (17, 22, 4),
            (16, 23, 4),
            (15, 24, 4),
            (15, 25, 4),
            (15, 26, 4),
            (16, 27, 4),
        ],
    )
    c.R(14, 22, 2, 3, "bark", 0)
    c.R(9, 15, 4, 2, "bark", 0)
    c.R(19, 19, 3, 2, "bark", 0)

    # 3. Back-Left Taller Sapling Crown (4 overlapping stepped tuft sub-lobes)
    oak_lobe(c, 8, 6, 11, 10, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 2, 7, 10, 9, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 5, 3, 11, 8, bright_crown=True, deep_base=False, variant=2)
    pad(c, 4, 15, 11, 2, "foliage", 0, notch=4)

    # Cast shadow pocket behind front-right crown onto back-left crown's lower-right flank
    pad(c, 13, 11, 6, 6, "foliage", 0, notch=3)

    # 4. Front-Right Lower Sapling Crown (3 overlapping tuft sub-lobes, clearly in front in 3/4 depth)
    oak_lobe(c, 19, 13, 11, 9, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 14, 12, 10, 9, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 16, 10, 11, 8, bright_crown=True, deep_base=False, variant=2)
    pad(c, 17, 20, 11, 2, "foliage", 0, notch=8)

    # Grounded 2px opaque contact shadow under mossy turf mound
    c.foot_shadow(5, 29, 22, h=2, mat="foliage", t=0)
    c.save(OUT_DIR / "bd-eco-tree-sapling-twin.png")


def draw_columnar_a() -> None:
    """bd-eco-tree-columnar-a (32x64, 2x4): Tall narrow 3/4 columnar oak with stacked chunky leaf clusters."""
    c = MaterialCanvas(32, 64, RAMPS)

    # 1. Sturdy columnar oak trunk + 3/4 root flare (y=46..60) + interior trunk column
    trunk_slices = [(14, y, 4) for y in range(16, 46)] + [
        (13, 46, 6),
        (13, 47, 6),
        (13, 48, 6),
        (13, 49, 6),
        (13, 50, 6),
        (13, 51, 6),
        (13, 52, 6),
        (12, 53, 7),
        (12, 54, 8),
        (11, 55, 9),
        (10, 56, 11),
        (9, 57, 13),
        (8, 58, 15),
        (8, 59, 15),
    ]
    bark_stem(c, trunk_slices)
    pad(c, 8, 57, 4, 3, "bark", 3, notch=1)
    pad(c, 9, 58, 4, 2, "bark", 2, notch=0)
    pad(c, 14, 55, 3, 5, "bark", 2, notch=0)
    c.VL(13, 55, 5, "bark", 0)
    c.VL(17, 54, 6, "bark", 0)
    pad(c, 19, 57, 4, 3, "bark", 0, notch=2)
    pad(c, 7, 58, 3, 2, "moss", 3, notch=1)
    c.HL(8, 58, 2, "moss", 4)
    pad(c, 13, 47, 6, 3, "bark", 0, notch=0)
    c.VL(13, 49, 2, "bark", 1)

    # 2. Nine diagonally staggered, overlapping 3D oak leaf lobes ascending in a unified columnar crown
    # Lower skirt lobes (staggered Y: right=38..49, left=35..46, front-center=39..48)
    oak_lobe(c, 15, 38, 12, 11, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 5, 36, 12, 11, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 10, 39, 11, 9, bright_crown=True, deep_base=True, variant=2)

    # Diagonal inter-lobe pocket + peek-through 3px bark bough at y=33..36
    pad(c, 12, 33, 8, 5, "foliage", 0, notch=3)
    bark_stem(c, [(14, 34, 3), (14, 35, 3), (15, 36, 3)])

    # Lower-mid staggered lobes (right shoulder y=28..38, sunlit left bulge y=24..35, center boss y=27..36)
    oak_lobe(c, 15, 27, 13, 11, bright_crown=False, deep_base=True, variant=0)
    oak_lobe(c, 4, 24, 13, 11, bright_crown=True, deep_base=True, variant=1)
    oak_lobe(c, 9, 27, 12, 9, bright_crown=True, deep_base=True, variant=2)

    # Upper-mid staggered lobes + small inner bark glimpse on right cleft (y=21..23)
    pad(c, 13, 21, 7, 4, "foliage", 0, notch=0)
    c.R(15, 22, 2, 2, "bark", 2)
    oak_lobe(c, 15, 16, 12, 11, bright_crown=False, deep_base=True, variant=2)
    oak_lobe(c, 5, 14, 12, 11, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 9, 16, 12, 9, bright_crown=True, deep_base=True, variant=1)

    # Upper shoulder & tapering columnar oak apex (y=3..16, overlapping smoothly into upper-mid)
    oak_lobe(c, 13, 8, 12, 9, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 6, 8, 11, 8, bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 8, 3, 12, 9, bright_crown=True, deep_base=False, variant=0)

    # Grounded 2px opaque contact shadow
    c.foot_shadow(7, 60, 18, h=2, mat="foliage", t=0)
    c.save(OUT_DIR / "bd-eco-tree-columnar-a.png")


def spruce_whorl(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    top_hw: int,
    bot_hw: int,
    h: int,
    *,
    fingers: int = 5,
    top_tier: bool = False,
) -> None:
    """Sculpt a true conical 3/4 spruce whorl: flares diagonally outward + scalloped drooping needle fronds."""
    # 1. Diagonal conical core sweep (widens from top_hw to bot_hw row-by-row, zero boxy vertical walls)
    for dy in range(h - 1):
        t_frac = dy / max(1.0, float(h - 2))
        hw = int(round(top_hw + (bot_hw - top_hw) * t_frac))
        for dx in range(-hw, hw + 1):
            rel = dx / max(1.0, float(hw))
            if rel < -0.35:
                tone = 4 if dy < h - 3 else 3
            elif rel < 0.15:
                tone = 3 if dy < h - 3 else 2
            elif rel < 0.62:
                tone = 2 if dy < h - 3 else 1
            else:
                tone = 1 if dy < h - 3 else 0
            c.P(cx + dx, y_top + dy, "foliage", tone)

    # 2. Overlapping downward-drooping 3/4 needle frond plumes fanning along the skirt arc
    total_w = bot_hw * 2
    x0 = cx - bot_hw
    for k in range(fingers):
        fx0 = x0 + (k * total_w) // fingers
        fx1 = x0 + ((k + 1) * total_w) // fingers
        fw = max(3, fx1 - fx0 + (1 if k < fingers - 1 else 0))
        f_mid = fx0 + fw * 0.5
        rel = (f_mid - cx) / max(1.0, float(bot_hw))
        # Center-front fronds droop 2-3px lower than outer swept wing tips (true 3/4 cone curve)
        droop = int(round((1.0 - min(1.0, abs(rel) ** 1.3)) * 3.0))
        tip_y = y_top + h - 2 + droop

        # Cast scalloped dark under-frond shadow pocket onto the tier below
        pad(c, fx0 + 1, tip_y, max(2, fw - 1), 2, "foliage", 0, notch=12)

        if rel < -0.30:
            # Sunlit left-sweeping needle plume (open tone-4/5 outer edge, zero dark outline)
            pad(c, fx0, tip_y - 4, fw, 4, "foliage", 3, notch=5)
            pad(c, fx0, tip_y - 5, max(3, fw - 1), 4, "foliage", 4, notch=1)
            pad(c, fx0 + 1, tip_y - 5, max(2, fw - 2), 2, "foliage", 5, notch=0)
            c.HL(fx0 + 1, tip_y - 1, max(2, fw - 2), "foliage", 2)
        elif rel < 0.22:
            # Center-front hanging frond finger (chunky 3-5px needle pad with bright ridge & deep cleft)
            pad(c, fx0, tip_y - 4, fw, 4, "foliage", 2, notch=12)
            pad(c, fx0, tip_y - 5, max(3, fw - 1), 4, "foliage", 3, notch=3)
            pad(c, fx0 + 1, tip_y - 6, max(2, fw - 2), 3, "foliage", 4, notch=1)
            if top_tier or k == 1:
                c.R(fx0 + 1, tip_y - 6, 2, 2, "foliage", 5)
        else:
            # Shaded right-sweeping needle plume (tones 3->2->1 + crisp tone-0 lower-right tip)
            pad(c, fx0, tip_y - 4, fw, 4, "foliage", 1, notch=10)
            pad(c, fx0, tip_y - 5, max(2, fw - 1), 3, "foliage", 2, notch=2)
            if rel < 0.65:
                pad(c, fx0, tip_y - 5, 2, 2, "foliage", 3, notch=0)

        # Deep V-notch shadow cleft separating adjacent drooping frond fingers
        if k < fingers - 1:
            c.R(fx0 + fw - 1, tip_y - 3, 1, 3, "foliage", 0)
            c.P(fx0 + fw - 2, tip_y - 2, "foliage", 1)


def draw_columnar_b() -> None:
    """bd-eco-tree-columnar-b (32x64, 2x4): Conical 3/4 tiered spruce/fir conifer in native stand greens."""
    c = MaterialCanvas(32, 64, RAMPS)

    # 1. Short sturdy conifer trunk + root flare (y=49..60) + central wood spine
    trunk_slices = [(14, y, 4) for y in range(14, 50)] + [
        (13, 50, 6),
        (13, 51, 6),
        (13, 52, 6),
        (13, 53, 6),
        (12, 54, 7),
        (12, 55, 8),
        (11, 56, 9),
        (10, 57, 11),
        (9, 58, 13),
        (9, 59, 13),
    ]
    bark_stem(c, trunk_slices)
    pad(c, 9, 57, 3, 3, "bark", 3, notch=1)
    pad(c, 14, 56, 3, 4, "bark", 2, notch=0)
    c.VL(13, 56, 4, "bark", 0)
    pad(c, 18, 57, 4, 3, "bark", 0, notch=2)
    pad(c, 13, 51, 6, 3, "bark", 0, notch=0)

    # 2. Six overlapping conical 3/4 bough whorls painted bottom -> top (flaring diagonally at every tier!)
    spruce_whorl(c, 16, 42, 8, 13, 9, fingers=5)
    c.R(16, 43, 2, 2, "bark", 1)

    spruce_whorl(c, 16, 34, 7, 12, 9, fingers=5)
    spruce_whorl(c, 16, 26, 6, 10, 9, fingers=4)
    c.R(15, 27, 2, 2, "bark", 2)

    spruce_whorl(c, 16, 19, 4, 9, 8, fingers=4)
    spruce_whorl(c, 16, 12, 3, 7, 8, fingers=3, top_tier=True)
    spruce_whorl(c, 16, 6, 2, 5, 7, fingers=3, top_tier=True)

    # 3. Chunky >=2-4px conical spire leader at apex (y=2..7, lit left tones 4..5, shaded right tones 2..1)
    pad(c, 14, 4, 4, 4, "foliage", 3, notch=3)
    c.R(15, 2, 2, 3, "foliage", 4)
    c.VL(14, 4, 3, "foliage", 5)
    c.P(15, 2, "foliage", 5)
    c.VL(17, 5, 3, "foliage", 1)

    # Grounded 2px opaque contact shadow
    c.foot_shadow(7, 60, 17, h=2, mat="foliage", t=0)
    c.save(OUT_DIR / "bd-eco-tree-columnar-b.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_sapling_bushy()
    draw_sapling_twin()
    draw_columnar_a()
    draw_columnar_b()


if __name__ == "__main__":
    main()
