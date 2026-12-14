#!/usr/bin/env python3
"""wf03_b04 generator — wild_frontier Hyrule Living Forest Ecosystem.

Target (1 sprite):
  - wf-w03-tree-akkala-amber (48x64 px = 3x4 tiles, 추낙 황금 은행나무, formClass=A, decal=False)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/fable-city.json"
)
PIECES_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b04/pieces"
)


def paint_spans(c: MaterialCanvas, y0: int, rows: list[tuple[int, int, str, int]]) -> None:
    """Paint explicit horizontal pixel spans `(x, w, mat, tone)` row by row starting at `y0`."""
    for dy, (x, w, mat, tone) in enumerate(rows):
        c.HL(x, y0 + dy, w, mat, tone)


def draw_ginkgo_cluster(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    crown: tuple[str, int],
    hi: tuple[str, int],
    mid: tuple[str, int],
    low: tuple[str, int],
    crevice: tuple[str, int] | None = None,
    sunlit_edge: bool = True,
    split_x: int | None = None,
) -> None:
    """Sculpt a stepped multi-fan 3/4 ginkgo foliage cluster (chunky 2-5px leaf fans, zero radial rings).

    Uses warm golden sel-out on sunlit top-left edges (never dark rings!) and breaks wide shelves
    with stepped fan clefts so clusters read as leafy ginkgo fans rather than flat horizontal bars.
    """
    w = max(5, w)
    h = max(4, h)
    sp = split_x if split_x is not None else (w // 2)

    # Row 0: twin/stepped ginkgo fan crests (organic notched crown silhouette)
    left_crest_w = max(2, sp - 1)
    right_crest_w = max(2, w - sp - 2)
    edge_top = hi if sunlit_edge else mid
    c.HL(x + 1, y, left_crest_w, edge_top[0], edge_top[1])
    if right_crest_w >= 2 and x + sp + 1 + right_crest_w <= x + w - 1:
        c.HL(x + sp + 1, y, right_crest_w, mid[0], mid[1])

    # Row 1: bright 45-deg top-left ginkgo fan highlight + warm mid fan on right
    c.P(x, y + 1, edge_top[0], edge_top[1])
    hi_w = max(2, sp)
    c.HL(x + 1, y + 1, hi_w, crown[0], crown[1])
    rem1 = max(1, w - 1 - hi_w)
    if rem1 >= 3:
        c.HL(x + 1 + hi_w, y + 1, rem1 - 1, hi[0] if sunlit_edge else mid[0], hi[1] if sunlit_edge else mid[1])
        c.P(x + w - 1, y + 1, low[0], low[1])
    else:
        c.HL(x + 1 + hi_w, y + 1, rem1, mid[0], mid[1])

    # Middle rows: stepped fan lobes with an internal leaf-fan cleft step (breaks straight bars)
    for r in range(2, h - 1):
        lit_w = max(2, sp - (r - 1))
        shd_w = max(2, w // 4 + (1 if r == h - 2 else 0))
        mid_w = max(1, w - lit_w - shd_w)
        left_col = crown if (r == 2 and sunlit_edge) else hi
        c.HL(x, y + r, lit_w, left_col[0], left_col[1])
        c.HL(x + lit_w, y + r, mid_w, mid[0], mid[1])
        # Subtle 2px stepped fan notch inside cluster to separate overlapping fan leaves
        if w >= 9 and r == 2:
            c.HL(x + sp - 1, y + r, 2, mid[0], mid[1])
        elif w >= 9 and r == h - 2:
            c.HL(x + sp, y + r, 2, low[0], low[1])
        c.HL(x + lit_w + mid_w, y + r, shd_w, low[0], low[1])

    # Bottom row: overhang lip & bottom-right deep inter-lobe pocket
    bx = x + 1
    bw = max(3, w - 2)
    lip_left = max(2, bw // 3)
    c.HL(bx, y + h - 1, lip_left, mid[0], mid[1] if sunlit_edge else low[1])
    rem_b = bw - lip_left
    if crevice is not None and rem_b >= 3:
        m_shd = max(1, rem_b // 2)
        c.HL(bx + lip_left, y + h - 1, m_shd, low[0], low[1])
        c.HL(bx + lip_left + m_shd, y + h - 1, rem_b - m_shd, crevice[0], crevice[1])
    elif crevice is not None:
        c.HL(bx + lip_left, y + h - 1, rem_b, crevice[0], crevice[1])
    else:
        c.HL(bx + lip_left, y + h - 1, rem_b, low[0], low[1])


def draw_trunk_and_roots(c: MaterialCanvas) -> None:
    """Sculpt gnarled 3/4 ginkgo trunk, visible upper boughs, and 4 chunky buttress roots."""
    # Upper-left ascending primary bough (3-4px thick, lit top-left cedar/wood, dark underside)
    for idx, (bx, bw, t) in enumerate(
        ((13, 4, 3), (14, 5, 4), (15, 5, 3), (16, 5, 3), (17, 5, 2), (18, 5, 2), (19, 4, 1))
    ):
        py = 29 + idx
        c.HL(bx, py, 2, "cedar", min(4, t + 1))
        c.HL(bx + 2, py, max(1, bw - 3), "wood", t)
        c.P(bx + bw - 1, py, "wood", 0)

    # Upper-right reaching bough (visible inside dark right canopy pocket, 3-4px thick)
    for bx, bw, py in ((31, 5, 30), (29, 6, 31), (28, 6, 32), (26, 6, 33), (25, 5, 34), (24, 5, 35), (24, 4, 36)):
        c.HL(bx, py, 2, "wood", 4)
        c.HL(bx + 2, py, max(1, bw - 3), "wood", 2)
        c.HL(bx + bw - 2, py, 2, "wood", 0)

    # Main trunk column (y=36..52, x=19..27 -> 8-9px wide)
    for y in range(36, 53):
        under_canopy = y <= 41
        widen = 1 if y >= 49 else 0
        tx = 19 - widen
        if under_canopy:
            c.HL(tx, y, 2, "wood", 2 if y >= 40 else 1)
            c.HL(tx + 2, y, 4, "wood", 1)
            c.HL(tx + 6, y, 3, "wood", 0)
        else:
            c.HL(tx, y, 2, "cedar", 4 if y < 48 else 3)
            c.HL(tx + 2, y, 2, "wood", 5 if (43 <= y <= 47) else 4)
            fissure_t = 2 if (44 <= y <= 49) else 3
            c.HL(tx + 4, y, 2, "wood", fissure_t)
            c.HL(tx + 6, y, 2, "wood", 2)
            c.HL(tx + 8, y, 1 + widen, "wood", 1 if y < 46 else 0)

    # Chunky 2x4 bark ridge & crevice plates
    c.R(20, 44, 2, 4, "cedar", 5)
    c.R(23, 46, 2, 5, "wood", 1)
    c.R(26, 43, 2, 7, "wood", 0)

    # 1) Far-left spreading root (x=11..19, y=52..56, 3-4px thick with lit 3/4 top ridge)
    paint_spans(
        c,
        52,
        [
            (16, 4, "cedar", 4),
            (14, 5, "cedar", 4),
            (12, 6, "wood", 4),
            (11, 6, "wood", 3),
            (11, 5, "wood", 1),
        ],
    )
    c.HL(13, 53, 3, "cedar", 5)
    c.HL(15, 55, 3, "wood", 1)

    # 2) Far-right spreading root (x=27..36, y=52..56, 3-4px thick, shaded right flank)
    paint_spans(
        c,
        52,
        [
            (27, 4, "wood", 3),
            (28, 5, "wood", 3),
            (29, 6, "wood", 2),
            (30, 6, "wood", 1),
            (31, 5, "wood", 0),
        ],
    )
    c.HL(28, 52, 3, "wood", 4)

    # Deep root-bay hollow between front roots (x=21..25, y=52..58)
    c.R(21, 52, 5, 6, "wood", 0)
    c.R(22, 54, 3, 4, "ink", 0)

    # 3) Front-left advancing buttress root (x=16..22, y=51..58, 4px thick)
    for dy, rx in enumerate((19, 19, 18, 18, 17, 17, 16, 16)):
        py = 51 + dy
        c.HL(rx, py, 2, "cedar", 4 if dy < 5 else 3)
        c.HL(rx + 2, py, 2, "wood", 3 if dy < 6 else 2)
        c.P(rx + 4, py, "wood", 1)

    # 4) Front-right buttress root (x=24..30, y=51..58, 4px thick)
    for dy, rx in enumerate((24, 24, 25, 25, 25, 26, 26, 26)):
        py = 51 + dy
        c.HL(rx, py, 2, "wood", 4 if dy < 4 else 3)
        c.HL(rx + 2, py, 2, "wood", 2 if dy < 5 else 1)
        c.P(rx + 4, py, "wood", 0)


def draw_fallen_gold_carpet(c: MaterialCanvas, *, back_pass: bool) -> None:
    """Sculpt a continuous, stepped 3/4 fallen golden-leaf carpet wrapping the root flare."""
    if back_pass:
        # Grounded shadow bed + rear leaf carpet arc behind the spreading roots (y=52..57)
        c.R(8, 55, 32, 5, "ink", 0)
        c.HL(9, 53, 8, "yellow", 3)
        c.HL(7, 54, 10, "orange", 3)
        c.HL(6, 55, 11, "orange", 2)
        c.HL(31, 53, 8, "orange", 3)
        c.HL(31, 54, 10, "orange", 2)
        c.HL(31, 55, 11, "orange", 1)
        return

    # Forest-floor moss cushions tucked at root shoulders (chunky 3x2 clusters)
    c.HL(13, 54, 3, "moss", 3)
    c.HL(13, 55, 3, "moss", 2)
    c.HL(29, 54, 3, "moss", 2)
    c.HL(29, 55, 3, "moss", 1)

    # Foreground continuous stepped golden leaf carpet with root tips poking through!
    # Left sunlit leaf drift (x=5..17, y=55..59)
    paint_spans(
        c,
        55,
        [
            (7, 6, "yellow", 4),
            (5, 11, "yellow", 4),
            (5, 12, "yellow", 3),
            (6, 12, "orange", 3),
            (8, 10, "orange", 2),
        ],
    )
    c.HL(7, 56, 5, "yellow", 5)
    c.HL(13, 57, 4, "orange", 3)
    c.HL(15, 58, 4, "orange", 1)

    # Bridge drift across front root bay (x=17..29, y=57..60) — roots at x=16..18 and x=26..28 stay visible above y=57
    paint_spans(
        c,
        57,
        [
            (19, 7, "yellow", 4),
            (17, 11, "orange", 4),
            (16, 13, "orange", 3),
            (18, 10, "orange", 1),
        ],
    )
    c.HL(20, 58, 4, "yellow", 4)
    c.HL(24, 59, 4, "orange", 2)

    # Right warm amber-gold leaf drift (x=28..42, y=55..59)
    paint_spans(
        c,
        55,
        [
            (33, 6, "orange", 4),
            (30, 11, "orange", 4),
            (28, 13, "orange", 3),
            (28, 13, "orange", 2),
            (29, 11, "orange", 1),
        ],
    )
    c.HL(31, 56, 5, "yellow", 4)
    c.HL(36, 57, 5, "orange", 2)
    c.HL(37, 58, 4, "orange", 1)

    # Two chunky 3x2 outlying leaf fan clusters (zero 1px confetti)
    c.HL(3, 57, 3, "yellow", 4)
    c.HL(3, 58, 3, "orange", 2)
    c.HL(42, 57, 3, "orange", 3)
    c.HL(42, 58, 3, "orange", 1)

    # Opaque 2px grounded contact shadow along bottom contour of carpet & root flare
    c.foot_shadow(6, 60, 12, h=2, mat="ink", t=0)
    c.foot_shadow(17, 61, 11, h=2, mat="ink", t=0)
    c.foot_shadow(29, 60, 11, h=2, mat="ink", t=0)
    c.foot_shadow(3, 59, 3, h=1, mat="ink", t=0)
    c.foot_shadow(42, 59, 3, h=1, mat="ink", t=0)


def generate_akkala_amber_tree(ramps: PaletteRamps) -> MaterialCanvas:
    """Build `wf-w03-tree-akkala-amber` (48x64 px) — Akkala golden-amber ginkgo tree."""
    c = MaterialCanvas(48, 64, ramps)

    # ── 1. Rear Grounded Base & Fallen Gold Leaf Carpet ──
    draw_fallen_gold_carpet(c, back_pass=True)

    # ── 2. Deep Interior Canopy Core & Back Foliage Lobes (y=11..38) ──
    c.F(
        11,
        13,
        26,
        22,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, "orange", 1 if (lx + ly < 18) else 0, s=17, scale=4, amt=0.35),
    )
    # Carve out lower under-bough pockets so gnarled trunk & right bough fork read clearly
    c.R(31, 33, 7, 4, None)
    c.R(11, 33, 5, 4, None)

    # Lobe 1: Back-Left Lower Golden-Amber Wing (x=3..17, y=23..36)
    draw_ginkgo_cluster(
        c, 4, 23, 12, 5,
        crown=("yellow", 4), hi=("yellow", 3), mid=("orange", 3), low=("orange", 2), crevice=("orange", 0),
        sunlit_edge=True, split_x=6,
    )
    draw_ginkgo_cluster(
        c, 3, 27, 13, 5,
        crown=("yellow", 3), hi=("orange", 4), mid=("orange", 3), low=("orange", 1), crevice=("orange", 0),
        sunlit_edge=False, split_x=6,
    )
    draw_ginkgo_cluster(
        c, 6, 31, 11, 5,
        crown=("orange", 4), hi=("orange", 3), mid=("orange", 2), low=("orange", 1), crevice=("orange", 0),
        sunlit_edge=False, split_x=5,
    )

    # Lobe 2: Back-Right Lower Deep-Amber Wing (x=29..45, y=24..38)
    draw_ginkgo_cluster(
        c, 30, 24, 14, 5,
        crown=("orange", 4), hi=("orange", 4), mid=("orange", 2), low=("orange", 1), crevice=("orange", 0),
        sunlit_edge=False, split_x=7,
    )
    draw_ginkgo_cluster(
        c, 32, 28, 13, 5,
        crown=("orange", 4), hi=("orange", 3), mid=("orange", 2), low=("orange", 0), crevice=("wood", 0),
        sunlit_edge=False, split_x=6,
    )
    draw_ginkgo_cluster(
        c, 29, 32, 13, 5,
        crown=("orange", 3), hi=("orange", 2), mid=("orange", 1), low=("orange", 0), crevice=("wood", 0),
        sunlit_edge=False, split_x=6,
    )

    # ── 3. Trunk, Visible Bough Forks & Flared Buttress Roots ──
    draw_trunk_and_roots(c)

    # ── 4. Mid & Foreground Multi-Lobed Stepped Ginkgo Canopy (Lobes 3..8) ──
    # Lobe 3: Lower-Center Golden Apron Lobe overhanging upper trunk (x=12..29, y=27..38)
    draw_ginkgo_cluster(
        c, 12, 27, 11, 5,
        crown=("yellow", 4), hi=("yellow", 3), mid=("orange", 4), low=("orange", 2), crevice=("orange", 0),
        sunlit_edge=True, split_x=5,
    )
    draw_ginkgo_cluster(
        c, 19, 29, 10, 5,
        crown=("orange", 4), hi=("orange", 3), mid=("orange", 2), low=("orange", 1), crevice=("orange", 0),
        sunlit_edge=False, split_x=5,
    )
    draw_ginkgo_cluster(
        c, 14, 32, 13, 5,
        crown=("yellow", 3), hi=("orange", 3), mid=("orange", 2), low=("orange", 1), crevice=("orange", 0),
        sunlit_edge=False, split_x=6,
    )
    c.HL(16, 37, 5, "orange", 1)
    c.HL(21, 37, 5, "orange", 0)

    # Lobe 4: Mid-Left Radiant Sunlit Gold Billow (x=4..21, y=14..26)
    draw_ginkgo_cluster(
        c, 6, 14, 12, 5,
        crown=("yellow", 5), hi=("yellow", 4), mid=("yellow", 3), low=("orange", 3), crevice=("orange", 1),
        sunlit_edge=True, split_x=6,
    )
    draw_ginkgo_cluster(
        c, 4, 18, 14, 5,
        crown=("yellow", 5), hi=("yellow", 4), mid=("yellow", 3), low=("orange", 2), crevice=("orange", 1),
        sunlit_edge=True, split_x=7,
    )
    draw_ginkgo_cluster(
        c, 7, 22, 13, 4,
        crown=("yellow", 4), hi=("yellow", 3), mid=("orange", 3), low=("orange", 2), crevice=("orange", 0),
        sunlit_edge=False, split_x=6,
    )

    # Lobe 5: Mid-Right Warm Honey-Amber Billow (x=27..44, y=15..27)
    draw_ginkgo_cluster(
        c, 28, 15, 13, 5,
        crown=("yellow", 4), hi=("orange", 4), mid=("orange", 3), low=("orange", 2), crevice=("orange", 0),
        sunlit_edge=True, split_x=6,
    )
    draw_ginkgo_cluster(
        c, 30, 19, 14, 5,
        crown=("orange", 5), hi=("orange", 4), mid=("orange", 3), low=("orange", 1), crevice=("orange", 0),
        sunlit_edge=False, split_x=7,
    )
    draw_ginkgo_cluster(
        c, 27, 23, 14, 4,
        crown=("orange", 4), hi=("orange", 3), mid=("orange", 2), low=("orange", 1), crevice=("orange", 0),
        sunlit_edge=False, split_x=7,
    )

    # Lobe 6: Center-Heart Golden Fan Mass (x=15..32, y=16..28)
    draw_ginkgo_cluster(
        c, 16, 16, 12, 5,
        crown=("yellow", 5), hi=("yellow", 4), mid=("yellow", 3), low=("orange", 3), crevice=("orange", 1),
        sunlit_edge=True, split_x=6,
    )
    draw_ginkgo_cluster(
        c, 21, 19, 11, 5,
        crown=("yellow", 4), hi=("orange", 4), mid=("orange", 3), low=("orange", 2), crevice=("orange", 0),
        sunlit_edge=True, split_x=5,
    )
    draw_ginkgo_cluster(
        c, 17, 23, 12, 5,
        crown=("yellow", 4), hi=("yellow", 3), mid=("orange", 3), low=("orange", 2), crevice=("orange", 0),
        sunlit_edge=False, split_x=6,
    )

    # Lobe 7: Upper-Right Ascending Ginkgo Crest (x=23..38, y=7..16)
    draw_ginkgo_cluster(
        c, 24, 7, 11, 5,
        crown=("yellow", 5), hi=("yellow", 4), mid=("yellow", 3), low=("orange", 3), crevice=("orange", 1),
        sunlit_edge=True, split_x=5,
    )
    draw_ginkgo_cluster(
        c, 26, 11, 12, 5,
        crown=("yellow", 4), hi=("orange", 4), mid=("orange", 3), low=("orange", 2), crevice=("orange", 0),
        sunlit_edge=True, split_x=6,
    )

    # Lobe 8: Apex Sunlit Golden Ginkgo Crown Plume (x=10..27, y=3..15)
    draw_ginkgo_cluster(
        c, 14, 3, 11, 5,
        crown=("yellow", 5), hi=("yellow", 4), mid=("yellow", 3), low=("orange", 3), crevice=("orange", 2),
        sunlit_edge=True, split_x=5,
    )
    draw_ginkgo_cluster(
        c, 11, 7, 14, 5,
        crown=("yellow", 5), hi=("yellow", 4), mid=("yellow", 3), low=("yellow", 2), crevice=("orange", 1),
        sunlit_edge=True, split_x=7,
    )
    draw_ginkgo_cluster(
        c, 13, 11, 13, 5,
        crown=("yellow", 4), hi=("yellow", 3), mid=("orange", 4), low=("orange", 2), crevice=("orange", 0),
        sunlit_edge=True, split_x=6,
    )

    # Warm golden outer fan-tip sel-out & deep inter-lobe crevices (chunky 3-5px clusters, zero dark crown wrap)
    c.HL(16, 2, 5, "yellow", 4)
    c.HL(17, 3, 4, "yellow", 5)
    c.R(9, 10, 3, 2, "yellow", 4)
    c.R(5, 16, 3, 2, "yellow", 4)
    c.R(21, 15, 4, 2, "orange", 1)
    c.R(14, 26, 5, 2, "orange", 0)
    c.R(27, 27, 5, 2, "orange", 0)
    c.R(33, 22, 4, 2, "orange", 1)
    c.R(36, 34, 4, 2, "orange", 0)

    # ── 5. Foreground Fallen Gold Leaf Carpet & Root-Shoulder Moss ──
    draw_fallen_gold_carpet(c, back_pass=False)

    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "wf-w03-tree-akkala-amber": generate_akkala_amber_tree,
    }
    for sprite_id, builder in targets.items():
        out_path = PIECES_DIR / f"{sprite_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path}")


if __name__ == "__main__":
    main()
