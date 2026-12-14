#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b34 (2 sprites).

Targets (32x32 px = 2x2 tiles, formClass=B, decal=False):
- bd-eco-fauna-nest-stump: 3/4 mossy stump cradling a twig bird nest with pale eggs.
- bd-eco-fauna-acorn-hollow: 3/4 mossy stone and root nook heaped with amber acorns.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402,F401

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b34/pieces"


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


def build_nest_stump(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-nest-stump (32x32): 3/4 mossy stump cradling a twig bird nest with pale eggs."""
    c = MaterialCanvas(32, 32, ramps)
    legend: dict[str, tuple[str, int]] = {
        "M": ("moss", 5),   # sunlit chartreuse moss crown tuft
        "m": ("moss", 4),   # bright olive moss upper plane
        "g": ("moss", 3),   # mid woodland moss / open sunlit sel-out
        "d": ("moss", 2),   # cool shaded moss drape
        "k": ("moss", 1),   # deep moss under-lip crease
        "z": ("moss", 0),   # 2px opaque grounded foot_shadow
        "B": ("bark", 3),   # sunlit left bark ridge & sunlit woven twig bundle
        "b": ("bark", 2),   # mid oak bark & woven nest twig
        "w": ("bark", 1),   # shaded right bark & lower-right twig weave
        "x": ("bark", 0),   # deep bark fissure, concave nest bowl shadow & base sel-out
        "C": ("fungi", 3),  # pale eggshell specular crown & sunlit cut sapwood gleam
        "A": ("fungi", 2),  # sunlit dry-straw twig highlight, cut sapwood rim & shelf cap
        "r": ("fungi", 1),  # warm russet heartwood ring & shelf mushroom underside
        "q": ("fungi", 0),  # deep shelf mushroom pore crease
        "E": ("stone", 4),  # pale warm-limestone eggshell lit body
        "e": ("stone", 3),  # soft celadon-grey eggshell shaded curve
    }
    rows = [
        "................................",
        "................................",
        "................................",
        ".......mmMMMmg..................",
        ".....mmMMMMMMmmgg...............",
        "....gMMMMmmgggddBBbAAbb.........",
        "....gMMmmggddkBBAAbbbbwww.......",
        "...mMMMMmgddkbBAAbxxxxxxwwbw....",
        "...gMMMMmmgkbBAxxCCExxxCCEwbw...",
        "...gMMMmmggdbAAxxCEEEexCEEEewb..",
        "...ggmmggddkbBAAxxeeeCCExxeeewb.",
        "....gdddkkBBbbBBbxxxCEEEexxwwrw.",
        ".....BBbkkBBBbbBBAAxxeeeexbAArr.",
        ".....BBBbbBBAArrBBAAbbbbwwAArrx.",
        ".....BBBBbbAArrbbwwwxxxxwwrrwwx.",
        ".....BBBBbbbbbbbbwwxxxxxxwwwwxx.",
        ".....BBBBbbbxxbbbbwwxbbwwwwxxx..",
        ".....BBBBbbbxxbbbbwwxbbwwwwxxx..",
        ".....BBBBbbbxxbbbbwwxbbCCAAwxx..",
        ".....BBBBbbbxxbbbbwwxbbrAArrqx..",
        ".....BBBBbbbxxbbbbwwxbbwrrqqxx..",
        "....BBBBbbbbxbbbbbwwxbbwwwwwxx..",
        "...BBBBbbbxxbbBBBbbwwxxbwwwwwxx.",
        "..BBBBbbbxxbbBBBBbbwwxxbbmggwwx.",
        "..BBbbmmggxxbBBBbbwwxxbbmmggdwx.",
        "..bbwmMMmmgxxbBBbbwwxxbbgmmggdx.",
        "..bwxggmmggdxxbBbbwwxxxbbggddkx.",
        "..zzxxggddkkxxbbbbwwxxxxzzddkkz.",
        "...zzzzzzzzzxxbbwwxxzzzzzzzzzz..",
        "............zzzzzzzz............",
        "................................",
        "................................",
    ]
    paint_grid(c, 0, 0, rows, legend)
    clean_single_speckles(c)
    return c


def build_acorn_hollow(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-acorn-hollow (32x32): 3/4 mossy stone and root nook heaped with amber acorns."""
    c = MaterialCanvas(32, 32, ramps)
    legend: dict[str, tuple[str, int]] = {
        "M": ("moss", 5),   # sunlit chartreuse moss tuft highlight
        "m": ("moss", 4),   # bright olive moss upper plane
        "g": ("moss", 3),   # mid woodland moss / open sunlit sel-out
        "d": ("moss", 2),   # cool shaded moss overhang
        "k": ("moss", 1),   # deep moss under-lip crease
        "z": ("moss", 0),   # 2px opaque grounded foot_shadow
        "S": ("stone", 4),  # sunlit 3/4 boulder top plane
        "s": ("stone", 3),  # cool lit upper slate bevel & 3/4 threshold sill
        "a": ("stone", 2),  # mid slate rock front facet
        "u": ("stone", 1),  # shaded right slate boulder face
        "v": ("stone", 0),  # deep slate overhang lip & stone fracture
        "B": ("bark", 3),   # sunlit arching root ridge
        "b": ("bark", 2),   # mid root bark & sunlit acorn cupule cap
        "w": ("bark", 1),   # shaded root bark & dark woody acorn cap
        "x": ("bark", 0),   # deep hollow cache vault & shaded root underside
        "C": ("fungi", 3),  # glossy cream-gold catchlight on foreground acorns
        "A": ("fungi", 2),  # golden-amber sunlit acorn nut body
        "r": ("fungi", 1),  # warm russet-amber acorn mid-belly
        "q": ("fungi", 0),  # deep chestnut acorn base / inter-nut shadow
    }
    rows = [
        "................................",
        "................................",
        "................................",
        "........mmMMMMmg................",
        "......mmMMMMMMMmmggssSSSSs......",
        ".....gMMMMMmmgggddSSSSSSSSss....",
        ".....gMMMmmggdddkkSSSSSSSSsssa..",
        "....ggmmggddkkBBBBbsSSSSSssssaa.",
        "....BBbddddkBBBBBBBbbssssaaaaau.",
        "...BBBBbbbbBBBbbBBBBbwvvvaaaauu.",
        "...BBBbbbbbBBbbxxbBBbwwvvvaaauu.",
        "...BBbbwxxbbbxxxxxbBbbwwvvaauuv.",
        "...BBbwwxxxbbxxxxxxbBbbwwvaauuv.",
        "..BBBbwxxxxxxxxxxxxxbBbbwwauuuv.",
        "..BBbbwxxxxbbwwxxbbwwxbbwwauuuv.",
        "..BBbbwxxxCCAAwxCCAAwxxbwwauuuv.",
        "..BBbbwxxxAAArrxAAArrxxbwxaauuv.",
        "..BBbbwxxbbwwqqxxrrqqxxxxxaauuv.",
        "..BBbbwxbbbbwwxxbbbbwwxxxxauuuv.",
        "..BBbbwxCCAAArxxCCAAArxxxssauuv.",
        "..BBBbwxxAAArrqxxAAArrqxsssaauv.",
        "..BBbbwxxrrrqqbbwrrrqqxxssaaauv.",
        ".BBBbbgmggxxxCCAAArxxxxsssaauuv.",
        ".BBbbmMMMmgxxCAAArrqxxssssaaauv.",
        ".BBbwmMMmmgxxxrrrqqxxaaaauumggv.",
        ".bbwxggmmggddsssssaaaaauummggdk.",
        ".bwxzggddkkkkaaaaauuuuuvvgmmgdk.",
        ".zzxzzzzzzzzvvvvvvvvvvvvzzggdkz.",
        "..zzzzzzzzzzzzzzzzzzzzzzzzzzzz..",
        ".....zzzzzzzzzzzzzzzzzzzzzz.....",
        "................................",
        "................................",
    ]
    paint_grid(c, 0, 0, rows, legend)
    clean_single_speckles(c)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    targets = {
        "bd-eco-fauna-nest-stump": build_nest_stump,
        "bd-eco-fauna-acorn-hollow": build_acorn_hollow,
    }
    for piece_id, builder in targets.items():
        out_path = OUT_DIR / f"{piece_id}.png"
        canvas = builder(ramps)
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
