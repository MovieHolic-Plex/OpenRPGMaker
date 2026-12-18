#!/usr/bin/env python3
"""beodeul_city forest ecosystem micro-batch bd_eco_b27 (4 sprites).

OPRN v5 + Derek Yu v3.1 craft mode:
- Stepped 2-5px multi-lobed 3D volumes & true 30-45% 3/4 top planes
- 45-deg top-left lighting with open sunlit sel-out (zero #000000, zero dark halos)
- Zero smooth radial blob() rings, zero 1px hash salt-and-pepper noise
- Preserves any pre-existing non-target PNGs in pieces/
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b27/pieces"


def paint_grid(c: MaterialCanvas, ox: int, oy: int, rows: list[str], legend: dict[str, tuple[str, int]]) -> None:
    """Stamp an explicit pixel-cluster matrix onto MaterialCanvas ('.' = transparent)."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in legend:
                mat, tone = legend[ch]
                c.P(ox + dx, oy + dy, mat, tone)


def gen_rock_moss_knob(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-rock-moss-knob (16x16, formClass=B, decal=False): 3/4 chunky moss-capped stone."""
    c = MaterialCanvas(16, 16, ramps)
    legend = {
        "M": ("moss", 5),   # sunlit top-left moss tuft highlight
        "m": ("moss", 4),   # bright moss upper plane
        "g": ("moss", 3),   # mid moss body / sunlit sel-out edge
        "d": ("moss", 2),   # shaded overhanging moss drape
        "k": ("moss", 1),   # deep moss under-lip / crevice
        "z": ("moss", 0),   # grounded 2px foot shadow
        "S": ("stone", 4),  # sunlit 3/4 stone top-plane shelf
        "s": ("stone", 3),  # cool lit upper stone bevel
        "a": ("stone", 2),  # mid slate front plane
        "b": ("stone", 1),  # shaded right slate face
        "x": ("stone", 0),  # deep slate underhang / stepped fracture
    }
    # Asymmetric multi-lobed 3/4 boulder:
    # - Broad 3/4 top plane (y=2..8): two overlapping stepped moss pillows + exposed sunlit stone ledge
    # - Stepped front overhang lip + angled 3/4 slate planes + diagonal stepped crevice
    # - Grounded 2px opaque foot_shadow at y=13..14
    rows = [
        "................",
        "................",
        "....mMMmg.......",
        "..mMMMMmmggg....",
        "..MMMmmggmmgd...",
        "..gMMggddmmgdk..",
        "..SSsmddkkddkss.",
        ".sSSSskkaaaassb.",
        ".ssaaakaaaaabbb.",
        ".saaaaaxaaabbbx.",
        "..aaabbxxbbbbxx.",
        "..aabbbxxbbbxxx.",
        "...abbbxxxbbxxx.",
        "...zzzzzzzzzzzz.",
        "....zzzzzzzzzz..",
        "................",
    ]
    paint_grid(c, 0, 0, rows, legend)
    return c


def gen_rock_pebble_sm(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-rock-pebble-sm (16x16, formClass=C, decal=True): Walkable 3/4 small mossy stone."""
    c = MaterialCanvas(16, 16, ramps)
    legend = {
        "S": ("stone", 4),  # sunlit 3/4 flat top plane
        "s": ("stone", 3),  # top plane bevel / open sel-out rim
        "a": ("stone", 2),  # low front-left stone bevel
        "b": ("stone", 1),  # shaded right stone face
        "x": ("stone", 0),  # subtle 1-2px lower-right contact shadow
        "M": ("moss", 5),   # sunlit moss tuft top
        "m": ("moss", 4),   # bright moss pad
        "g": ("moss", 3),   # mid moss cluster
        "d": ("moss", 2),   # shaded moss tuck
        "k": ("moss", 1),   # subtle moss contact tuck
    }
    # Low walkable 3/4 mossy flat-topped stone + tucked foreground chip, subtle 1-2px contact shadow only
    rows = [
        "................",
        "................",
        "................",
        "................",
        "................",
        ".....mMMss......",
        "....mMMSSSSs....",
        "...gggSSSSssb...",
        "...sSddaaaabbb..",
        "...ssaabbbbbxx..",
        "....abbxxxxx....",
        ".....kxx........",
        "................",
        "................",
        "................",
        "................",
    ]
    paint_grid(c, 0, 0, rows, legend)
    return c


def _stamp_frond(
    c: MaterialCanvas,
    pts: list[tuple[int, int, int, int]],
    mat: str,
    t_hi: int,
    t_mid: int,
    t_lo: int,
) -> None:
    """Sculpt a cohesive chunky 2-5px tapering 3/4 pinnate fern blade from overlapping leaflet blocks."""
    for bx, by, bw, bh in pts:
        for dy in range(bh):
            for dx in range(bw):
                px, py = bx + dx, by + dy
                if (dy == 0 and dx < bw - 1) or (dx == 0 and dy < bh - 1):
                    tone = t_hi
                elif (dy == bh - 1 and dx > 0) or (dx == bw - 1 and dy > 0):
                    tone = t_lo
                else:
                    tone = t_mid
                c.P(px, py, mat, tone)


def _draw_rosette(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    *,
    scale: str = "lg",
    bright_bias: int = 0,
) -> None:
    """Sculpt one 3/4 ostrich-fern funnel rosette (cohesive overlapping 3-5px pinnate fronds + vase heart)."""
    hi = min(5, 5 + bright_bias)
    up = max(3, min(5, 4 + bright_bias))
    mid = max(2, min(4, 3 + bright_bias))
    lo = max(1, min(3, 2 + bright_bias))

    if scale == "lg":
        c.foot_shadow(cx - 9, cy + 6, 19, h=2, mat="foliage", t=0)
        # Back-arching 3/4 fronds (tightly overlapping steps so midribs stay continuous)
        _stamp_frond(
            c,
            [(cx - 4, cy - 4, 4, 3), (cx - 6, cy - 6, 4, 3), (cx - 8, cy - 8, 4, 3), (cx - 10, cy - 9, 3, 2)],
            "foliage", up, mid, lo,
        )
        _stamp_frond(
            c,
            [(cx - 1, cy - 5, 4, 3), (cx - 2, cy - 8, 4, 4), (cx - 1, cy - 10, 3, 3)],
            "foliage", hi, up, mid,
        )
        _stamp_frond(
            c,
            [(cx + 2, cy - 4, 4, 3), (cx + 4, cy - 6, 4, 3), (cx + 6, cy - 8, 4, 3), (cx + 8, cy - 9, 3, 2)],
            "foliage", up, mid, 1,
        )
        # Broad lateral sweeping fronds (thick 3-4px feathered blades)
        _stamp_frond(
            c,
            [(cx - 6, cy - 2, 5, 3), (cx - 9, cy - 3, 5, 4), (cx - 12, cy - 3, 4, 3), (cx - 14, cy - 2, 3, 2)],
            "foliage", hi, up, mid,
        )
        _stamp_frond(
            c,
            [(cx + 2, cy - 2, 5, 3), (cx + 6, cy - 3, 5, 4), (cx + 9, cy - 3, 4, 3), (cx + 12, cy - 1, 3, 2)],
            "foliage", up, mid, 1,
        )
        # Deep 3/4 vase heart (woody scaly rhizome + deep shadow cup + bright emerging inner crozier)
        c.R(cx - 3, cy - 2, 7, 5, "foliage", 0)
        c.R(cx - 2, cy - 1, 5, 4, "foliage", 1)
        c.R(cx - 2, cy + 1, 4, 2, "bark", 1)
        c.R(cx - 1, cy, 2, 2, "bark", 2)
        c.R(cx - 1, cy - 2, 2, 2, "foliage", 4)
        c.P(cx - 1, cy - 2, "foliage", 5)
        # Foreground cascading 3/4 fronds showing broad sunlit upper planes
        _stamp_frond(
            c,
            [(cx - 5, cy + 1, 4, 3), (cx - 8, cy + 2, 5, 3), (cx - 10, cy + 4, 4, 3), (cx - 12, cy + 5, 3, 2)],
            "foliage", hi, up, lo,
        )
        _stamp_frond(
            c,
            [(cx + 2, cy + 1, 4, 3), (cx + 5, cy + 2, 5, 3), (cx + 7, cy + 4, 4, 3), (cx + 9, cy + 5, 3, 2)],
            "foliage", up, mid, 1,
        )
        _stamp_frond(
            c,
            [(cx - 2, cy + 2, 5, 3), (cx - 3, cy + 4, 5, 3), (cx - 2, cy + 6, 4, 2)],
            "foliage", hi, up, lo,
        )
    else:
        c.foot_shadow(cx - 7, cy + 5, 15, h=2, mat="foliage", t=0)
        # Back fronds
        _stamp_frond(
            c,
            [(cx - 4, cy - 4, 4, 3), (cx - 6, cy - 6, 4, 3), (cx - 8, cy - 7, 3, 2)],
            "foliage", hi, up, mid,
        )
        _stamp_frond(
            c,
            [(cx - 1, cy - 5, 3, 3), (cx - 1, cy - 7, 3, 3)],
            "foliage", hi, up, mid,
        )
        _stamp_frond(
            c,
            [(cx + 2, cy - 4, 4, 3), (cx + 4, cy - 6, 4, 3), (cx + 6, cy - 7, 3, 2)],
            "foliage", up, mid, 1,
        )
        # Lateral sweeping fronds
        _stamp_frond(
            c,
            [(cx - 5, cy - 2, 4, 3), (cx - 8, cy - 2, 4, 3), (cx - 10, cy - 1, 3, 2)],
            "foliage", hi, up, lo,
        )
        _stamp_frond(
            c,
            [(cx + 2, cy - 2, 4, 3), (cx + 5, cy - 2, 4, 3), (cx + 7, cy - 1, 3, 2)],
            "foliage", up, mid, 1,
        )
        # 3/4 vase heart + emerging inner coil
        c.R(cx - 2, cy - 1, 5, 4, "foliage", 0)
        c.R(cx - 1, cy, 3, 2, "bark", 1)
        c.P(cx - 1, cy, "bark", 2)
        c.R(cx - 1, cy - 2, 2, 2, "foliage", 5)
        c.P(cx, cy - 1, "foliage", 4)
        # Foreground cascading fronds
        _stamp_frond(
            c,
            [(cx - 4, cy + 1, 4, 3), (cx - 6, cy + 2, 4, 3), (cx - 8, cy + 4, 3, 2)],
            "foliage", hi, up, lo,
        )
        _stamp_frond(
            c,
            [(cx + 1, cy + 1, 4, 3), (cx + 4, cy + 2, 4, 3), (cx + 6, cy + 4, 3, 2)],
            "foliage", up, mid, 1,
        )
        _stamp_frond(
            c,
            [(cx - 2, cy + 2, 4, 3), (cx - 2, cy + 4, 4, 2)],
            "foliage", hi, up, lo,
        )


def gen_fern_ostrich_wide(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fern-ostrich-wide (48x32, formClass=A, decal=False): 3 staggered 3/4 fern rosettes."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Back-center tallest rosette (cy=13, highest in 3/4 Y-depth)
    _draw_rosette(c, 23, 13, scale="lg", bright_bias=0)

    # Deep inter-rosette occlusion shadow where foreground rosettes overlap the back canopy
    for y in range(15, 22):
        for x in range(10, 38):
            g = c.get(x, y)
            if g is not None and g[0] == "foliage":
                c.P(x, y, "foliage", max(0, g[1] - 2))

    # 2. Mid-right rosette (staggered lower-right at cy=19)
    _draw_rosette(c, 35, 19, scale="md", bright_bias=-1)

    # Crevice separation between foreground-left and mid-right rosettes
    for y in range(17, 25):
        for x in range(18, 25):
            g = c.get(x, y)
            if g is not None and g[0] == "foliage":
                c.P(x, y, "foliage", max(0, g[1] - 1))

    # 3. Foreground-left sunlit rosette (staggered lowest in Y at cy=21)
    _draw_rosette(c, 13, 21, scale="md", bright_bias=0)

    # Mossy rhizome clod & grounded 2px foot shadow tying the 3 rosettes to the forest floor
    c.R(22, 23, 4, 2, "moss", 3)
    c.R(22, 22, 3, 2, "moss", 4)
    c.R(24, 24, 3, 2, "bark", 1)
    c.foot_shadow(5, 27, 17, h=2, mat="foliage", t=0)
    c.foot_shadow(21, 25, 8, h=2, mat="foliage", t=0)
    c.foot_shadow(28, 25, 15, h=2, mat="foliage", t=0)
    return c


def gen_fern_fiddle_clump(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fern-fiddle-clump (16x16, formClass=B, decal=False): Compact 3/4 curled fern shoots."""
    c = MaterialCanvas(16, 16, ramps)
    legend = {
        "F": ("foliage", 5),  # sunlit lime fiddlehead coil crest
        "f": ("foliage", 4),  # bright fiddlehead outer spiral / lit 2px stalk side
        "g": ("foliage", 3),  # mid green coil & shaded 2px stalk side
        "d": ("foliage", 2),  # shaded lower coil / basal bract
        "k": ("foliage", 1),  # deep spiral eye & inter-shoot crevice
        "z": ("foliage", 0),  # grounded 2px foot shadow
        "b": ("bark", 2),     # warm fuzzy brown crozier scale
        "w": ("bark", 1),     # shaded brown rhizome crown
    }
    # 3 staggered chunky 2-4px coiled fiddlehead croziers rising from a mossy scaly basal clump
    rows = [
        "................",
        "......fFFg......",
        ".....fFFkfg.....",
        ".....fggddg.....",
        "..fFFg..fg......",
        ".fFFkfg.fgfFFg..",
        ".fggddg.fgfFkd..",
        "...fg...fgfgdd..",
        "...fgb..bgfgd...",
        "..ggfwbkgdkgg...",
        "..gfggbwbbggdd..",
        "...gddkwwkddkk..",
        "...zzzzzzzzzzz..",
        "....zzzzzzzzz...",
        "................",
        "................",
    ]
    paint_grid(c, 0, 0, rows, legend)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    targets = {
        "bd-eco-rock-moss-knob.png": gen_rock_moss_knob,
        "bd-eco-rock-pebble-sm.png": gen_rock_pebble_sm,
        "bd-eco-fern-ostrich-wide.png": gen_fern_ostrich_wide,
        "bd-eco-fern-fiddle-clump.png": gen_fern_fiddle_clump,
    }
    for filename, builder in targets.items():
        out_path = OUT_DIR / filename
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
