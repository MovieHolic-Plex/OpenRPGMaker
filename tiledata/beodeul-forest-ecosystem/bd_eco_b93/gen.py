#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b93 (1 sprite).

Target (32x32 px = 2x2 tiles, formClass=B, decal=False):
- bd-eco-fauna-rabbit-hollow-stump: 3/4 ancient mossy root-flared stump with a cozy
  straw-lined burrow arch at its base and clover patch.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402,F401

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b93/pieces"


def paint_grid(
    c: MaterialCanvas,
    ox: int,
    oy: int,
    rows: list[str],
    legend: dict[str, tuple[str, int]],
) -> None:
    """Stamp an explicit 2-5px cluster matrix onto MaterialCanvas ('.' = transparent)."""
    if len(rows) != c.h:
        raise ValueError(f"Expected {c.h} rows, got {len(rows)}")
    for dy, row in enumerate(rows):
        if len(row) != c.w:
            raise ValueError(f"Row {dy} width {len(row)} != {c.w}: {row!r}")
        for dx, ch in enumerate(row):
            if ch != ".":
                mat, tone = legend[ch]
                c.P(ox + dx, oy + dy, mat, tone)


def clean_single_speckles(c: MaterialCanvas) -> None:
    """Remove any accidental 1px isolated alpha pixel or 1px single-tone confetti."""
    for y in range(c.h):
        for x in range(c.w):
            if c.on(x, y) and not any(
                c.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            ):
                c.P(x, y, None)

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    for y in range(1, c.h - 1):
        for x in range(1, c.w - 1):
            cur = snap[y][x]
            if cur is None:
                continue
            orth = [
                snap[y + oy][x + ox]
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                if snap[y + oy][x + ox] is not None
            ]
            if any(n == cur for n in orth):
                continue
            if len(orth) >= 3:
                best = max(set(orth), key=orth.count)
                c.P(x, y, best[0], best[1])


def build_rabbit_hollow_stump(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-rabbit-hollow-stump (32x32): 3/4 mossy stump with straw-lined burrow arch & clover patch."""
    c = MaterialCanvas(32, 32, ramps)
    legend: dict[str, tuple[str, int]] = {
        # Stepped 2-5px ancient woodland moss tufts (oak_foliage 6-stop ramp)
        "M": ("oak_foliage", 5),  # sunlit chartreuse moss crown tuft
        "m": ("oak_foliage", 4),  # bright olive moss upper shelf
        "g": ("oak_foliage", 3),  # mid moss tuft & open sunlit sel-out
        "d": ("oak_foliage", 2),  # shaded lower moss overhang
        "k": ("oak_foliage", 1),  # deep moss under-lip shadow pocket
        "z": ("oak_foliage", 0),  # 2px grounded contact shadow & upper burrow vault shadow
        # 45-deg top-left lit cylindrical oak bark & splayed roots (oak_bark 5-stop ramp)
        "L": ("oak_bark", 4),     # bright sunlit left bark & root-arch ridge
        "B": ("oak_bark", 3),     # sunlit left bark cylinder & root flare
        "b": ("oak_bark", 2),     # mid textured oak bark plates
        "w": ("oak_bark", 1),     # shaded right bark cylinder & heartwood ring
        "x": ("oak_bark", 0),     # deep bark fissure, arch under-brow lip & dark root underside
        # 3/4 elliptical cut sapwood top plane & deep burrow hollow (red_cedar 7-stop ramp)
        "S": ("red_cedar", 6),    # sunlit cut sapwood plane
        "s": ("red_cedar", 5),    # warm mid sapwood plane
        "r": ("red_cedar", 3),    # concentric annual growth ring
        "v": ("red_cedar", 0),    # deep recessed warm-dark burrow tunnel interior
        # Sunlit sapwood front bevel & creamy-white clover blossoms (birch_cream 7-stop ramp)
        "W": ("birch_cream", 6),  # creamy-white clover flower crown (2x2 cluster)
        "c": ("birch_cream", 5),  # soft cream clover flower base (2x2 cluster)
        "p": ("birch_cream", 4),  # crisp 1px sunlit sapwood rim gleam & front bevel
        # Cozy dry golden straw lining cupping the burrow arch (ginkgo_gold 6-stop ramp)
        "Y": ("ginkgo_gold", 5),  # sunlit dry straw wisp highlight
        "y": ("ginkgo_gold", 4),  # golden woven straw upper rim
        "a": ("ginkgo_gold", 3),  # warm golden-ochre straw bedding mat
        "o": ("ginkgo_gold", 2),  # mid-amber tucked straw bundle
        "n": ("ginkgo_gold", 1),  # shaded straw underside on burrow threshold
        # Stepped foreground clover patch (lush_green 7-stop ramp)
        "C": ("lush_green", 6),   # sunlit clover trefoil leaf cluster
        "l": ("lush_green", 5),   # bright fresh clover leaf shelf
        "e": ("lush_green", 4),   # mid lush clover foliage
        "f": ("lush_green", 3),   # shaded lower clover leaf pocket
        "t": ("lush_green", 2),   # deep under-clover shadow
    }
    rows = [
        "................................",
        ".........mmMMg..................",
        ".......mmMMMMMmg................",
        "....mmMMMMmmggddkBBBBbbb........",
        "...mMMMMmmggdkkBBpppSSSSssbb....",
        "...gMMMmmgdkkBBppSSrrrrrrSssbw..",
        "....ggmmggdkBpSSrrssssssrrSssbw.",
        "..mmMMMmgddkBpSSrswwwwwwsrSssbw.",
        "..gMMMMmmgdkBpSSrrssssssrrSxxbw.",
        "...ggmmggddkBBppSSrrrrrrSSssbw..",
        "....ggddkkLLBBBpppSSSSSSpppbbw..",
        "......kkkLLLBBBBbbbbbbbbbbbwww..",
        "......LLLBBBBbbbxbbbbbbwwwwxx...",
        ".....LLLBBBBbbbxbbbbbbwwwwxx....",
        ".....LLLBBBbbbLLLBBBbbbwwwmmg...",
        "....LLLBBBbbLLLBBBBBbbbwwmMMMmg.",
        "...LLLBBBbbLLBBBxxxxxbbbwgMMmmg.",
        "...LLBBBbbLLBBxxzzzzzxxbbwggmgd.",
        "..LLLBBbxbbLLBxzzzzzvvvvxbbwgdk.",
        "..LLBBbxxbbLBxzzzzvvvvvvvxbbwkk.",
        "..LBBbllCeeLBxyyzzzzvvvvyyxbbwx.",
        ".LLBbWWllCeeBxyyaavvvvaayyxbbww.",
        ".LBbeccelleefxoyyYYYYYYyyoxbbbw.",
        ".BBefllCCWWefxnoyYYyaaaayonxbbw.",
        ".bxefCClleccfttnnyaaYYaaoonCCll.",
        ".zzttffffeeftttzznooaaonnnllCCe.",
        "..zzzttttfftttzzzznooonnzzeeffx.",
        "....zzzzzzzzzz....zzzzzz..zzzz..",
        ".....zzzzzzz.......zzzz.........",
        "................................",
        "................................",
        "................................",
    ]
    paint_grid(c, 0, 0, rows, legend)
    clean_single_speckles(c)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas = build_rabbit_hollow_stump(ramps)
    out_path = canvas.save(OUT_DIR / "bd-eco-fauna-rabbit-hollow-stump.png")
    print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
