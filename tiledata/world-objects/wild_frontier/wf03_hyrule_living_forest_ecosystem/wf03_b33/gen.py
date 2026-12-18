#!/usr/bin/env python3
"""Generator for wild_frontier micro-batch wf03_b33 (Derek Yu v3.1 + OPRN v5)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")
from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2/palettes/fable-city.json"
)
OUT_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9"
    "/tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b33/pieces"
)


def paint_rows(c: MaterialCanvas, x0: int, y0: int, rows: list[str], legend: dict[str, tuple[str, int]]) -> None:
    """Stamp explicit pixel-art cluster maps onto MaterialCanvas."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            mat, tone = legend[ch]
            c.P(x0 + dx, y0 + dy, mat, tone)


def paint_pine_whorl(
    c: MaterialCanvas,
    cx: int,
    y_top: int,
    half_w: int,
    h: int,
    *,
    lit_top: int = 5,
    seed: int = 0,
) -> None:
    """Sculpt a flared 3/4 conical pine bough whorl with stepped 2-4px drooping needle tufts."""
    for dy in range(h):
        t_prog = dy / max(1.0, float(h - 1))
        # Conical flare outward toward bough tips, then scalloped 2-3px needle tuft hem at bottom
        span = max(2, int(round(2 + (half_w - 2) * min(1.0, t_prog * 1.28))))
        for dx in range(-span, span + 1):
            px = cx + dx
            py = y_top + dy
            # Scalloped bottom hem in 3px tuft clusters (zero 1px noise)
            tuft_idx = (dx + span + seed) // 3
            hem_drop = 1 if (tuft_idx % 2 == 0 and abs(dx) < span - 1) else 0
            if dy == h - 1 and hem_drop == 0 and abs(dx) % 4 >= 2:
                continue

            rel_x = dx / max(1.0, float(span))
            # Quantized 2x2 needle tuft cluster plane lit from 45-deg top-left
            qx = (px + seed) // 2
            qy = py // 2
            cluster_step = ((qx * 3 + qy * 5 + seed) % 3) - 1
            val = (-rel_x * 0.58) + ((0.45 - t_prog) * 0.65) + cluster_step * 0.14

            if dy >= h - 2 and (rel_x > 0.15 or tuft_idx % 2 == 1):
                tone = 0 if rel_x > 0.35 else 1
            elif val > 0.42:
                tone = min(6, lit_top)
            elif val > 0.14:
                tone = max(2, lit_top - 1)
            elif val > -0.18:
                tone = max(2, lit_top - 2)
            elif val > -0.46:
                tone = 1
            else:
                tone = 0
            c.P(px, py, "foliage", tone)


def build_antler_rub(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fauna-antler-rub (32x48): 3/4 young pine with pale rubbed bark patch & shed antler in moss."""
    c = MaterialCanvas(32, 48, ramps)

    # 1. Mossy forest-floor mound around roots (stepped 3/4 cushion, y=39..45, x=4..27)
    moss_rows = [
        ".......MMMMmmmmmm.......",
        "....MMHHMMMMmmmmsss.....",
        "..MMHHHHMMMMMmmmmssss...",
        ".MMHHHMMMMmmmmmmsssssS..",
        "..mMMMMmmmmmmssssssSSS..",
        "...mmmmsssssssssSSSS....",
    ]
    moss_legend = {
        "H": ("moss", 5),
        "M": ("moss", 4),
        "m": ("moss", 3),
        "s": ("moss", 2),
        "S": ("moss", 1),
    }
    paint_rows(c, 4, 39, moss_rows, moss_legend)

    # 2. Sturdy 3/4 young pine trunk (y=24..43) + flared roots + pale rubbed bark patch (뿔자국)
    trunk_rows = [
        "....ssddDD....",  # y=24 deep under-bough cast shadow collar
        "....ssddDD....",  # y=25
        "....LMMsdd....",  # y=26 intact upper pine bark
        "....LLMsdd....",  # y=27
        "....cCCsdd....",  # y=28 upper frayed torn bark lip
        "...LcRRsdd....",  # y=29 exposed inner cambium bevel
        "...LcHPpdd....",  # y=30 bright pale rubbed sapwood patch begins
        "...LcHHpsd....",  # y=31 sunlit raw sapwood (3/4 left-front face)
        "...LcHgpsd....",  # y=32 vertical antler tine gouge inside rubbed patch
        "...LcHPpdd....",  # y=33
        "...LcPgpdd....",  # y=34 second antler scrape furrow
        "...LcPPpsd....",  # y=35
        "...LcRRpdd....",  # y=36 lower peeled bark strip curl
        "...LLcCsdd....",  # y=37 frayed bark base
        "...LLMMssdd...",  # y=38 intact lower trunk bark
        "...LMMMssdd...",  # y=39 trunk flare
        "..LLLMMssddd..",  # y=40
        ".LLMMMsssdddd.",  # y=41 flared 3/4 surface roots
        ".LMM..ss..ddD.",  # y=42 root toes gripping moss
        "..ss......dd..",  # y=43 root tips
    ]
    trunk_legend = {
        "L": ("wood", 5),
        "M": ("wood", 4),
        "s": ("wood", 2),
        "d": ("wood", 1),
        "D": ("wood", 0),
        "c": ("cedar", 4),
        "C": ("cedar", 3),
        "R": ("cedar", 5),
        "H": ("cream", 6),
        "P": ("cream", 5),
        "p": ("cream", 3),
        "g": ("cedar", 4),
    }
    paint_rows(c, 11, 24, trunk_rows, trunk_legend)

    # 3. Tiered conical 3/4 young pine whorls (7 overlapping multi-lobed bough masses, bottom-up!)
    # Tier 4 (lowest widest sweeping boughs: left lobe, right lobe, center-front drooping lobe)
    paint_pine_whorl(c, 11, 18, 9, 8, lit_top=5, seed=1)
    paint_pine_whorl(c, 21, 19, 9, 8, lit_top=4, seed=4)
    paint_pine_whorl(c, 16, 20, 7, 7, lit_top=5, seed=2)
    # Deep inter-whorl shadow overhang under Tier 3
    c.R(8, 18, 16, 2, "foliage", 0)
    c.R(6, 19, 6, 2, "foliage", 1)

    # Tier 3 (mid pine boughs — clearly narrower than Tier 4 for notched pine silhouette!)
    paint_pine_whorl(c, 12, 12, 7, 7, lit_top=6, seed=3)
    paint_pine_whorl(c, 20, 13, 7, 7, lit_top=4, seed=6)
    paint_pine_whorl(c, 16, 14, 6, 6, lit_top=5, seed=5)
    # Deep inter-whorl shadow overhang under Tier 2
    c.R(10, 12, 12, 2, "foliage", 0)

    # Tier 2 (upper-mid pine whorl)
    paint_pine_whorl(c, 15, 7, 6, 6, lit_top=6, seed=7)
    paint_pine_whorl(c, 18, 8, 5, 5, lit_top=4, seed=8)
    c.R(12, 7, 7, 2, "foliage", 1)

    # Tier 1 (top conical pine spire & leader shoot, x=12..20, y=1..8 — zero dark top outline!)
    spire_rows = [
        "....HH...",  # y=1 sunlit leader tip
        "...HHMs..",  # y=2
        "..HHHMMs.",  # y=3
        "..HHMMssd",  # y=4
        ".HHHMMMss",  # y=5
        "HHHHMMssd",  # y=6
        ".MMssssdd",  # y=7 spire underside crevice
    ]
    paint_rows(
        c,
        12,
        1,
        spire_rows,
        {
            "H": ("foliage", 6),
            "M": ("foliage", 5),
            "s": ("foliage", 3),
            "d": ("foliage", 1),
        },
    )

    # Crisp 2-3px sunlit forward needle tuft accents + wing tips so every pine tier pops in 3D
    pine_tufts = [
        # Left sweeping pine bough tips (stepped outward tier by tier)
        (8, 9, 3, 2, 6),
        (5, 15, 3, 2, 5),
        (2, 22, 3, 2, 5),
        (3, 24, 3, 2, 3),
        # Forward sunlit center-left needle clusters
        (11, 14, 3, 2, 6),
        (13, 15, 3, 2, 5),
        (9, 20, 4, 2, 5),
        (13, 21, 3, 2, 5),
        # Right shaded pine bough wing tips
        (23, 16, 3, 2, 3),
        (27, 23, 3, 2, 2),
        (26, 25, 3, 2, 1),
    ]
    for px, py, pw, ph, pt in pine_tufts:
        c.R(px, py, pw, ph, "foliage", pt)

    # 4. Shed 3/4 deer antler resting organically in front-left moss (x=3..16, y=37..44)
    # Curved bone beam sweeping up-left + 3 distinct upward tines + burr ring near trunk
    antler_rows = [
        ".HH...HH......",  # y=37 outer fork & G2 tine sunlit tips (no dark outline!)
        ".HMs..HMs..HH.",  # y=38 brow tine tip on right + chunky 2-3px mid/outer tines
        "HHMMs..MMs.HMs",  # y=39 outer fork branch + curved tines
        ".HMMMs.MMMssMs",  # y=40 tines join sweeping curved main beam
        "..sHHHHHHHHHbB",  # y=41 sunlit 3/4 top surface of main antler beam + pedicel burr (bB)
        "...ssMMMMMMMbS",  # y=42 shaded lower wall of main beam + burr shadow
        "....dddddddds.",  # y=43 tucked contact crevice in moss under beam
    ]
    antler_legend = {
        "H": ("cream", 6),
        "M": ("cream", 4),
        "s": ("cream", 2),
        "b": ("cedar", 5),
        "B": ("cream", 5),
        "S": ("wood", 2),
        "d": ("moss", 0),
    }
    paint_rows(c, 3, 37, antler_rows, antler_legend)

    # 5. Grounded 2px opaque contact shadow underneath mossy base (zero #000000)
    c.foot_shadow(5, 45, 22, h=2, mat="ink", t=0)
    c.foot_shadow(11, 44, 13, h=2, mat="ink", t=0)
    return c


def build_acorn_cache(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fauna-acorn-cache (16x16): Small 3/4 mossy stone hollow piled with plump brown acorns."""
    c = MaterialCanvas(16, 16, ramps)

    # Squat, chunky 3/4 mossy boulder (x=1..14, y=2..13) + 2px grounded foot_shadow (y=13..15):
    # - Staggered Y-depth hollow: high back rim (y=2..3) with recessed inner stone wall (w, y=3..5),
    #   low front stone lip (y=9..10) cradling 3 distinct dark-capped plump golden-brown acorns!
    # - Sunlit top-left moss cushion & rock rim have NO dark outline (sel-out).
    rows = [
        "................",  # y=0
        "................",  # y=1
        "...MMHHmSSSS....",  # y=2 sunlit top-left moss cap + high back 3/4 stone rim
        "..MHHHmwcccLLs..",  # y=3 inner hollow back wall (w) + top acorn dark cupule cap (c)
        ".MHHmmwcCaaCCss.",  # y=4 top acorn glossy nut (a) + two flanking acorn caps (c/C)
        ".MMmmccaAnaAAds.",  # y=5 three distinct plump acorns piled in hollow (a=lit, A=mid, n=shd)
        ".mmLLcaAAccAAds.",  # y=6 front overlapping acorn cap (cc) + left acorn body (aAA)
        ".LLllnAAnaAAnsd.",  # y=7 front-center plump acorn nut (aAA) nestled deep in basin
        ".LLlssnnnAAnsdd.",  # y=8 dark pocket inside basin behind lower front stone lip
        ".LLlMMMMLLLLsdd.",  # y=9 bright 1px bevelled front 3/4 stone lip + moss tuft on left
        "..ssmmmLLLsssdd.",  # y=10 chunky stone front wall (left-center lit, right shaded)
        "..ccAssllsssdDD.",  # y=11 stray cached acorn at front-left base (cap cc + nut A)
        "..cAAndddddDDD..",  # y=12 stray acorn nut + grounded dark stone base contour
        "...nnkkkkkkkkk..",  # y=13 acorn base + 2px opaque contact shadow row 1
        "....kkkkkkkkkk..",  # y=14 2px opaque contact shadow row 2
        "................",  # y=15
    ]
    legend = {
        # Mossy top-left shoulder (moss 3..5)
        "H": ("moss", 5),
        "M": ("moss", 4),
        "m": ("moss", 3),
        # 3/4 stone boulder & hollow cavity (stone 0..6)
        "S": ("stone", 6),
        "L": ("stone", 5),
        "l": ("stone", 4),
        "s": ("stone", 2),
        "w": ("stone", 1),
        "d": ("stone", 1),
        "D": ("stone", 0),
        # Plump brown acorns: dark textured cupule caps + warm golden-brown nuts
        "c": ("darkwood", 2),
        "C": ("wood", 3),
        "a": ("floorwood", 5),
        "A": ("floorwood", 4),
        "n": ("floorwood", 2),
        # Grounded contact shadow (ink 0 = #1a1226)
        "k": ("ink", 0),
    }
    paint_rows(c, 0, 0, rows, legend)

    # Fix legend share: stamp warm nut highlights ('floorwood', 5) explicitly onto the 3 hollow acorns + 1 base acorn
    for px, py in ((8, 4), (9, 4), (7, 5), (7, 6), (10, 7), (4, 11)):
        c.P(px, py, "floorwood", 5)
    for px, py in ((11, 5), (8, 6), (11, 6), (9, 7), (10, 8), (3, 12)):
        c.P(px, py, "floorwood", 4)

    # Subtle 2px stone cluster grain on front rock face
    for y in (9, 10):
        for x in range(8, 12):
            mat, tone = tex_cluster(x, y, "stone", 4 if y == 9 else 3, s=19, scale=2, amt=0.35)
            c.P(x, y, mat, tone)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    targets = {
        "wf-w03-fauna-antler-rub.png": build_antler_rub,
        "wf-w03-fauna-acorn-cache.png": build_acorn_cache,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
