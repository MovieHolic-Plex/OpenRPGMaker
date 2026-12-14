"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b09 (1 sprite)."""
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
    """Draw a chunky 2-8px stepped pixel tuft/slab pad with optional corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 3:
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
    """Sculpt one 3D clay broadleaf lobe from stepped 2-6px keyaki leaf tufts (45-deg top-left lit, sel-out)."""
    # 1. Tapered shaded bottom-right overhang & lower belly (tones 0..1 sel-out lip, never wrapping sunlit top-left)
    if deep_base:
        pad(c, x + w // 4 + 1, y + h - 3, max(3, w - w // 4 - 3), 3, mat, 0, notch=15)
        pad(c, x + w - 4, y + h // 3 + 1, 4, max(3, h - h // 3 - 3), mat, 0, notch=15)
    pad(c, x + 3, y + h - 4, max(4, w - 6), 3, mat, 1, notch=15)
    pad(c, x + w - 5, y + 3, 4, max(3, h - 6), mat, 1, notch=15)

    # 2. Cool forest shadow clusters on lower-left & right-mid (tone 2)
    pad(c, x + 2, y + h // 2, max(4, w - 5), max(3, h // 2 - 1), mat, 2, notch=15)
    pad(c, x + w // 2, y + 2, max(3, w // 2 - 2), max(3, h - 5), mat, 2, notch=15)

    # 3. Rich mid-tone leaf tuft blocks + serrated leaf-tip projections (tone 3, rounded organic steps)
    pad(c, x + 2, y + 2, max(4, w - 5), max(3, h - 5), mat, 3, notch=15)
    pad(c, x, y + 3 + (variant % 2), 4, max(3, h // 2 - 2), mat, 3, notch=15)
    pad(c, x + w - 3, y + 3 + ((variant + 1) % 2), 3, max(3, h // 3), mat, 2, notch=10)
    if w >= 12:
        # Organic upper & lower keyaki tuft protrusions so silhouette never reads as a straight box edge
        pad(c, x + w // 3, y, max(4, w // 3), 3, mat, 3, notch=3)
        pad(c, x + w // 3 - 1, y + h - 2, max(4, w // 3), 2, mat, 0 if deep_base else 1, notch=12)
        # Internal stepped leaf-clump shadow pockets
        pad(c, x + w // 2 + 1, y + h // 2, 4, 2, mat, 1, notch=0)
        pad(c, x + w // 3 - 1, y + h // 2 + 1, 4, 2, mat, 2, notch=0)
    if w >= 16 and h >= 12:
        pad(c, x + 3, y + h // 2 + 1, 4, 2, mat, 2, notch=0)
        pad(c, x + w // 2 - 2, y + h - 5, 5, 2, mat, 1, notch=0)
        pad(c, x + w - 6, y + h // 2 - 1, 3, 3, mat, 1, notch=0)

    # 4. Sunlit 45-deg top-left olive-green stepped tuft clusters (tone 4, open sunlit crown edge)
    tw = max(4, (w * 3) // 5 - 1)
    th = max(3, (h * 3) // 5 - 1)
    pad(c, x + 2, y + 1, tw, max(2, th - 1), mat, 4, notch=15)
    pad(c, x + 1, y + 2, max(3, tw - 2), max(2, th - 1), mat, 4, notch=15)
    pad(c, x + 3 + (variant % 2), y, max(3, tw // 2 + 1), 3, mat, 4, notch=3)
    if w >= 11:
        pad(c, x + tw + 1, y + 2 + (variant % 2), max(3, w - tw - 5), 3, mat, 4, notch=3)

    # 5. Bright chartreuse crown highlight tufts (tone 5, contiguous 2-5px clusters)
    if bright_crown:
        cw = max(3, min(5, w // 3))
        pad(c, x + 3 + (variant % 2), y, cw, 2, mat, 5, notch=3)
        pad(c, x + 2, y + 1, max(2, cw - 1), 2, mat, 5, notch=1)
        if w >= 11 and h >= 8:
            pad(c, x + 2, y + 3, 3, 2, mat, 5, notch=0)
        if w >= 14:
            pad(c, x + 4 + cw + 2, y + 2 + (variant % 2), 3, 2, mat, 5, notch=0)


def bark_stem(c: MaterialCanvas, slices: list[tuple[int, int, int]], *, lit_left: bool = True) -> None:
    """Draw a chunky >=3px 3/4 trunk, limb, or root from `(x_left, y, width)` horizontal slices."""
    for idx, (x, y, w) in enumerate(slices):
        for dx in range(w):
            if dx == 0:
                t = 3 if (lit_left and idx % 5 != 4) else 2
            elif dx == w - 1:
                t = 0
            elif dx == 1 and w >= 4:
                t = 3 if (lit_left and idx % 3 == 0 and w >= 6) else 2
            elif dx >= w - 2 and w >= 5:
                t = 0 if (idx % 4 == 2) else 1
            else:
                t = 1 if (dx >= (w + 1) // 2) else 2
            c.P(x + dx, y, "bark", t)


def draw_mossy_rock_anchor(c: MaterialCanvas) -> None:
    """Sculpt the chunky 3/4 mossy slate boulder anchor at the inner NE bend (x=27..59, y=34..56).

    Features a ~42% sunlit 3/4 top plane (stone tones 3..4) + crisp front rim bevel + faceted front/right
    slate walls (tones 0..2), draped with lush 3/4 moss pads.
    """
    # Base dark slate silhouette & shaded right/bottom cliff planes (stone 0..1)
    pad(c, 30, 42, 28, 14, "stone", 0, notch=15)
    pad(c, 29, 40, 28, 14, "stone", 1, notch=15)
    pad(c, 50, 38, 9, 16, "stone", 0, notch=10)
    pad(c, 48, 37, 9, 15, "stone", 1, notch=2)

    # Front-left & mid vertical slate facets (stone 2 with tone-1 stepped clefts)
    pad(c, 29, 42, 20, 13, "stone", 2, notch=13)
    pad(c, 31, 44, 9, 10, "stone", 2, notch=4)
    pad(c, 41, 44, 9, 10, "stone", 1, notch=0)
    # Stepped vertical geological fracture cleft (2px wide, deep tone 0)
    pad(c, 41, 43, 2, 11, "stone", 0, notch=0)
    pad(c, 43, 44, 4, 9, "stone", 1, notch=0)

    # Secondary lower-left stepped rock toe jutting into clearing corner (clear 3/4 top + front!)
    pad(c, 26, 48, 10, 7, "stone", 1, notch=15)
    pad(c, 26, 46, 9, 4, "stone", 3, notch=3)
    pad(c, 27, 48, 7, 2, "stone", 4, notch=0)  # bright 3/4 bevel on lower ledge
    pad(c, 27, 50, 8, 4, "stone", 2, notch=4)
    pad(c, 34, 49, 2, 5, "stone", 0, notch=0)

    # Main Boulder 3/4 Top Plane (~42% height: y=34..43, sunlit slate tones 3..4)
    pad(c, 32, 34, 23, 9, "stone", 3, notch=15)
    pad(c, 30, 36, 22, 8, "stone", 3, notch=15)
    # Sunlit top-left slab terraces & crisp 2px front-top bevel (stone tone 4: #d9d2be)
    pad(c, 33, 34, 15, 4, "stone", 4, notch=3)
    pad(c, 31, 37, 16, 4, "stone", 4, notch=1)
    pad(c, 31, 41, 18, 2, "stone", 4, notch=0)  # bright 3/4 front bevel lip
    pad(c, 48, 36, 6, 5, "stone", 3, notch=2)
    pad(c, 49, 40, 6, 2, "stone", 2, notch=0)
    # Overhang lip shadow directly under the 3/4 top bevel
    pad(c, 31, 43, 18, 1, "stone", 1, notch=0)
    pad(c, 49, 42, 6, 2, "stone", 0, notch=0)

    # Lush 3/4 Moss Mantle capping the upper-left boulder shoulder (moss tones 2..5)
    pad(c, 30, 34, 12, 6, "moss", 2, notch=15)
    pad(c, 31, 33, 10, 5, "moss", 3, notch=15)
    pad(c, 32, 33, 7, 3, "moss", 4, notch=3)
    pad(c, 33, 33, 4, 2, "moss", 5, notch=1)
    # Trailing moss fingers hanging 2-3px over the front slate bevel
    pad(c, 33, 39, 4, 3, "moss", 3, notch=4)
    pad(c, 34, 39, 3, 2, "moss", 4, notch=0)


def draw_mushroom_cluster(c: MaterialCanvas, x: int, y: int) -> None:
    """Draw a chunky 3/4 woodland mushroom pair (2-4px stalks + 3/4 caps, zero 1px confetti)."""
    pad(c, x + 2, y + 2, 2, 3, "fungi", 3, notch=0)
    c.VL(x + 3, y + 2, 3, "fungi", 2)
    pad(c, x, y, 6, 3, "fungi", 1, notch=3)
    pad(c, x + 1, y, 4, 2, "fungi", 2, notch=1)
    pad(c, x + 1, y, 2, 2, "fungi", 3, notch=0)
    c.HL(x + 1, y + 2, 4, "fungi", 0)
    pad(c, x + 6, y + 4, 2, 2, "fungi", 3, notch=0)
    pad(c, x + 5, y + 2, 4, 2, "fungi", 1, notch=2)
    pad(c, x + 5, y + 2, 2, 2, "fungi", 2, notch=0)


def draw_grove_corner_ne() -> None:
    """bd-eco-grove-corner-ne (80x80, 5x5): L-shaped 3/4 NE corner tree cluster with mossy rock anchor."""
    c = MaterialCanvas(80, 80, RAMPS)

    # ── 1. NORTH-ARM WEST WING OAK (back-left anchor of the L's top bar, ground y~42) ──
    # Mossy forest turf hummock under NW trunk (leaves SW clearing y=46..79, x=0..38 completely open!)
    pad(c, 8, 39, 24, 4, "moss", 1, notch=15)
    pad(c, 9, 37, 21, 4, "moss", 2, notch=15)
    pad(c, 10, 36, 16, 3, "moss", 3, notch=3)
    pad(c, 11, 36, 7, 2, "moss", 4, notch=1)
    # Sturdy gnarled NW trunk + 3/4 root toes (5-9px wide)
    bark_stem(
        c,
        [
            (15, 25, 5), (15, 26, 5), (15, 27, 6), (15, 28, 6),
            (15, 29, 6), (15, 30, 6), (14, 31, 7), (14, 32, 7),
            (14, 33, 7), (13, 34, 8), (13, 35, 9), (12, 36, 11),
            (11, 37, 13), (10, 38, 15), (9, 39, 16),
        ],
    )
    pad(c, 9, 38, 4, 2, "bark", 3, notch=1)
    pad(c, 10, 39, 4, 2, "bark", 2, notch=0)
    pad(c, 14, 38, 2, 3, "bark", 0, notch=0)
    pad(c, 19, 38, 2, 3, "bark", 0, notch=0)
    pad(c, 15, 27, 6, 3, "bark", 0, notch=0)

    # Low understory shrub bridging NW oak to the mossy rock anchor (x=21..33, y=32..42)
    oak_lobe(c, 21, 32, 13, 10, mat="moss", bright_crown=True, deep_base=True, variant=1)

    # ── 2. NE APEX PATRIARCH OAK TRUNK + MOSSY SLATE ROCK ANCHOR (x=26..61, y=21..57) ──
    # Sculpt the Mossy Slate Rock Anchor first, then seat the patriarch trunk & gripping roots cleanly onto it!
    draw_mossy_rock_anchor(c)

    # Massive NE corner trunk rising atop/behind the boulder's back-right terrace (zero transparent gap!)
    bark_stem(
        c,
        [
            (43, 20, 8), (43, 21, 8), (43, 22, 8), (42, 23, 9),
            (42, 24, 9), (42, 25, 10), (42, 26, 10), (41, 27, 11),
            (41, 28, 12), (40, 29, 13), (40, 30, 13), (39, 31, 14),
            (39, 32, 15), (38, 33, 16), (38, 34, 16), (39, 35, 15), (40, 36, 13),
        ],
    )
    pad(c, 42, 25, 10, 3, "bark", 0, notch=0)  # under-canopy trunk shadow

    # Two thick 4-5px gnarled oak roots gripping across the boulder's 3/4 top plane & down its front cliff!
    bark_stem(
        c,
        [
            (39, 34, 4), (38, 35, 4), (38, 36, 4), (37, 37, 4),
            (37, 38, 4), (37, 39, 4), (37, 40, 4), (38, 41, 4),
            (38, 42, 4), (37, 43, 4), (37, 44, 4), (36, 45, 4),
            (36, 46, 4), (36, 47, 4), (35, 48, 4), (35, 49, 5),
            (34, 50, 5), (34, 51, 5), (33, 52, 6), (33, 53, 6), (32, 54, 7),
        ],
    )
    bark_stem(
        c,
        [
            (47, 35, 4), (47, 36, 4), (48, 37, 4), (48, 38, 4),
            (49, 39, 4), (49, 40, 4), (49, 41, 4), (50, 42, 4),
            (50, 43, 4), (50, 44, 4), (51, 45, 4), (51, 46, 4),
            (51, 47, 5), (52, 48, 5), (52, 49, 5),
        ],
    )
    # Warm forest mushrooms tucked in the shaded root-cleft at the boulder's front base
    draw_mushroom_cluster(c, 40, 50)

    # ── 3. UPPER CANOPY MASSES (NW Wing Crown + NE Apex Patriarch Crown, 10 stepped 3D lobes) ──
    oak_lobe(c, 21, 9, 19, 15, bright_crown=False, deep_base=True, variant=0)
    oak_lobe(c, 48, 10, 21, 16, bright_crown=False, deep_base=True, variant=1)

    # NW Wing Oak Crown (4 overlapping keyaki lobes framing top-left x=3..33, y=7..31)
    oak_lobe(c, 15, 14, 18, 14, bright_crown=False, deep_base=True, variant=2)
    oak_lobe(c, 3, 13, 16, 15, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 7, 7, 17, 13, bright_crown=True, deep_base=False, variant=1)
    oak_lobe(c, 16, 11, 15, 13, bright_crown=True, deep_base=True, variant=2)

    # Diagonal shadow pocket separating NW oak crown from taller NE patriarch crown
    pad(c, 27, 13, 6, 11, "foliage", 0, notch=15)
    pad(c, 26, 10, 5, 7, "foliage", 1, notch=3)

    # NE Apex Patriarch Crown (5 grand overlapping lobes towering at x=28..73, y=2..30)
    oak_lobe(c, 53, 14, 20, 15, bright_crown=False, deep_base=True, variant=0)
    oak_lobe(c, 29, 7, 19, 15, bright_crown=True, deep_base=True, variant=1)
    oak_lobe(c, 38, 2, 21, 14, bright_crown=True, deep_base=False, variant=0)
    oak_lobe(c, 50, 6, 20, 14, bright_crown=True, deep_base=True, variant=2)
    oak_lobe(c, 35, 13, 21, 15, bright_crown=True, deep_base=True, variant=1)

    # Peek-through 3px forked limb inside NE patriarch lower inter-lobe pocket
    pad(c, 45, 19, 7, 5, "foliage", 0, notch=3)
    c.R(47, 20, 3, 4, "bark", 2)
    c.VL(49, 20, 4, "bark", 0)

    # ── 4. EAST-ARM SOUTH-EAST FRONT OAK & GROUNDED UNDERSTORY (x=44..78, y=28..76) ──
    # Grounded mossy turf bed along the SE base (y=66..75)
    pad(c, 45, 68, 29, 6, "moss", 1, notch=15)
    pad(c, 47, 66, 25, 5, "moss", 2, notch=15)
    pad(c, 49, 65, 16, 3, "moss", 3, notch=3)

    # Grounded understory bush + violet woodland blooms seated directly on the SE turf (x=45..58, y=60..71)
    oak_lobe(c, 45, 60, 13, 10, mat="moss", bright_crown=True, deep_base=True, variant=0)
    pad(c, 48, 63, 3, 2, "bloom", 2, notch=0)
    pad(c, 49, 62, 2, 2, "bloom", 3, notch=0)
    pad(c, 52, 64, 3, 2, "bloom", 1, notch=0)
    pad(c, 52, 63, 2, 2, "bloom", 2, notch=0)

    # Companion mossy corner stone nestled in front-left of SE turf (x=43..54, y=66..74)
    pad(c, 44, 68, 11, 6, "stone", 0, notch=15)
    pad(c, 43, 67, 11, 6, "stone", 2, notch=13)
    pad(c, 44, 65, 9, 4, "stone", 3, notch=3)
    pad(c, 45, 65, 6, 2, "stone", 4, notch=1)
    pad(c, 45, 68, 7, 1, "stone", 4, notch=0)  # 1px 3/4 stone front bevel
    pad(c, 45, 69, 7, 1, "stone", 1, notch=0)

    # Sturdy SE front oak trunk + flared 3/4 roots (x=54..71, y=52..72)
    bark_stem(
        c,
        [
            (60, 52, 6), (60, 53, 6), (60, 54, 6), (60, 55, 6),
            (59, 56, 7), (59, 57, 7), (59, 58, 7), (59, 59, 7),
            (59, 60, 8), (58, 61, 9), (58, 62, 9), (57, 63, 11),
            (56, 64, 13), (55, 65, 15), (54, 66, 16), (54, 67, 17),
        ],
    )
    pad(c, 54, 66, 4, 3, "bark", 3, notch=1)
    pad(c, 59, 65, 3, 4, "bark", 2, notch=0)
    pad(c, 58, 66, 2, 3, "bark", 0, notch=0)
    pad(c, 63, 66, 2, 3, "bark", 0, notch=0)
    pad(c, 60, 54, 6, 3, "bark", 0, notch=0)

    # SE Front Oak Canopy (5 overlapping keyaki tuft lobes spanning x=47..78, y=28..57)
    pad(c, 53, 27, 18, 6, "foliage", 0, notch=15)
    oak_lobe(c, 58, 35, 20, 18, bright_crown=False, deep_base=True, variant=1)
    oak_lobe(c, 48, 33, 17, 15, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 53, 28, 20, 14, bright_crown=True, deep_base=False, variant=2)
    oak_lobe(c, 61, 33, 17, 15, bright_crown=True, deep_base=True, variant=0)
    oak_lobe(c, 51, 40, 19, 15, bright_crown=True, deep_base=True, variant=1)

    # Lush fern/shrub tuft flanking far-right SE trunk base (x=67..77, y=61..71)
    oak_lobe(c, 67, 61, 11, 10, mat="foliage", bright_crown=True, deep_base=True, variant=2)

    # ── 5. GROUNDED 2px OPAQUE CONTACT SHADOWS (along L-shaped base, SW clearing stays clean) ──
    c.foot_shadow(7, 42, 24, h=2, mat="foliage", t=0)
    c.foot_shadow(26, 54, 31, h=2, mat="stone", t=0)
    c.foot_shadow(43, 73, 33, h=2, mat="foliage", t=0)

    c.save(OUT_DIR / "bd-eco-grove-corner-ne.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_grove_corner_ne()
    print(f"Generated 1 sprite in {OUT_DIR}")


if __name__ == "__main__":
    main()
