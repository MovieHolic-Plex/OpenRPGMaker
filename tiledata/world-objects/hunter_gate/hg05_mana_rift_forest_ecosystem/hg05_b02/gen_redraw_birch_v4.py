#!/usr/bin/env python3
"""hg-w05-tree-mana-birch v4 (32x64): hg05_b04 8.6/10 sculpted 3x3-tuft canopy + staggered 3/4 twin birch trunks."""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(ROOT / "tiledata/world-objects/hunter_gate/hg05_mana_rift_forest_ecosystem/hg05_b04"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402
from gen import draw_crystal_prism, draw_thick_limb, sculpt_foliage_lobes  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_PNG = Path(__file__).resolve().parent / "pieces" / "hg-w05-tree-mana-birch.png"


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    c = MaterialCanvas(32, 64, ramps)

    # 3/4 mossy stone slab base with clear bright top plane + shaded front face
    c.ell(16, 56, 11.5, 3.8, lambda x, y, dx, dy, d: (
        tex_cluster(x, y, "stone", 5 if (dx + dy) < -0.1 else 4, s=17, scale=3, amt=0.25)
    ))
    c.R(6, 57, 20, 3, "stone", 2)
    c.HL(7, 56, 18, "stone", 5)
    c.HL(6, 59, 20, "stone", 0)
    # 3/4 moss pads on stone top plane
    c.ell(10, 55, 3.5, 1.8, lambda x, y, dx, dy, d: ("moss", 4 if dy < 0 else 2))
    c.ell(22, 55, 3.8, 1.8, lambda x, y, dx, dy, d: ("moss", 4 if dy < 0 else 2))

    # Crisp faceted 3/4 cyan mana crystal prisms (angular top/side facets, zero rounded blobs!)
    draw_crystal_prism(c, 9, 55, 5, 46, 2.1, "glass", hi_mat="coolwhite", socket_mat="navy")
    draw_crystal_prism(c, 23, 55, 28, 45, 2.2, "glass", hi_mat="coolwhite", socket_mat="navy")
    draw_crystal_prism(c, 16, 54, 18, 48, 1.6, "teal", hi_mat="glass", socket_mat="navy")

    # Recessed back-right silver birch trunk (terminates at y=53 for 3/4 Y-depth stagger)
    draw_thick_limb(
        c,
        [(20.0, 53.0, 2.6), (20.5, 44.0, 2.4), (21.5, 35.0, 2.2), (22.0, 26.0, 2.0)],
        "coolwhite", "coolwhite", t_hi=4, t_mid=3, t_lo=1, furrow_seed=9, max_y=54,
    )
    # Forward-left silver birch trunk (projects down to y=57 with root flare)
    draw_thick_limb(
        c,
        [(11.5, 57.0, 3.0), (12.0, 48.0, 2.6), (11.0, 38.0, 2.5), (10.5, 27.0, 2.3)],
        "white", "coolwhite", t_hi=6, t_mid=4, t_lo=2, furrow_seed=3, max_y=58,
    )
    # Crisp horizontal dark-navy birch bark lenticel dashes + glowing root rune marks
    for lx, ly, lw in ((10, 34, 3), (12, 39, 3), (10, 44, 3), (12, 49, 3), (20, 33, 3), (19, 38, 3), (20, 43, 3), (20, 48, 2)):
        c.HL(lx, ly, lw, "navy", 1)
    c.P(11, 53, "glass", 6)
    c.P(11, 54, "teal", 4)
    c.P(20, 50, "glass", 6)

    # Overlapping unified 3D clay birch canopy (scalloped 3x3 macro-tufts + inter-lobe overhangs + sel-out)
    birch_stops = [
        ("foliage", 0),
        ("teal", 1),
        ("foliage", 2),
        ("teal", 3),
        ("foliage", 5),
        ("teal", 5),
    ]
    lobes = [
        # Back-lower & side masses first, sunlit upper-front crest last
        (16.0, 24.0, 12.0, 6.5, -1),
        (22.5, 20.0, 8.0, 6.5, -1),
        (9.5, 19.5, 8.2, 6.5, 0),
        (20.0, 13.0, 8.2, 6.2, 0),
        (11.5, 12.0, 8.5, 6.2, 1),
        (15.5, 8.0, 7.8, 5.5, 1),
    ]
    sculpt_foliage_lobes(c, lobes, birch_stops, seed=41)

    c.foot_shadow(5, 60, 22)
    c.save(OUT_PNG)
    print(f"Saved {OUT_PNG}")


if __name__ == "__main__":
    main()
