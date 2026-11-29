#!/usr/bin/env python3
"""1-Pass Carbon Medium generator for Fallen Star (beodeul_city P2) woodland flora.

Produces 6 16x16 1x RGBA PNG sprites into ../pieces/ locked to fable-city.json:
  1. fs-p2-bd-deep-forest-path-wild-b.png
  2. fs-p2-bd-deep-forest-path-wild-c.png
  3. fs-p2-bd-wheat-roman-road-wild-a.png
  4. fs-p2-bd-wheat-roman-road-wild-b.png
  5. fs-p2-bd-deep-forest-path-fern-a.png
  6. fs-p2-bd-deep-forest-path-fern-b.png
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-21e49eb0-3f143b003b1db009")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/ogv2-fallen-p2/pieces"


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def load_palette(path: Path) -> tuple[dict[str, list[str]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[str]] = data["ramps"]
    allowed: set[tuple[int, int, int]] = set()
    for colors in ramps.values():
        for c in colors:
            allowed.add(hex_to_rgb(c))
    return ramps, allowed


def build_tokens(ramps: dict[str, list[str]]) -> dict[str, tuple[int, int, int, int]]:
    def rgba(ramp: str, idx: int) -> tuple[int, int, int, int]:
        r, g, b = hex_to_rgb(ramps[ramp][idx])
        return (r, g, b, 255)

    return {
        "..": (0, 0, 0, 0),
        # Foliage ramp (rich forest greens + deep woodland shadow)
        "f0": rgba("foliage", 0),
        "f1": rgba("foliage", 1),
        "f2": rgba("foliage", 2),
        "f3": rgba("foliage", 3),
        "f4": rgba("foliage", 4),
        "f5": rgba("foliage", 5),
        "f6": rgba("foliage", 6),
        # Moss ramp (warm sunlit meadow & olive-herb tones)
        "m0": rgba("moss", 0),
        "m1": rgba("moss", 1),
        "m2": rgba("moss", 2),
        "m3": rgba("moss", 3),
        "m4": rgba("moss", 4),
        "m5": rgba("moss", 5),
        # Midori ramp (cool fern & fiddlehead blue-greens)
        "d0": rgba("midori", 0),
        "d1": rgba("midori", 1),
        "d2": rgba("midori", 2),
        "d3": rgba("midori", 3),
        "d4": rgba("midori", 4),
        "d5": rgba("midori", 5),
        # Emerald clover leaf accents
        "g2": rgba("green", 2),
        "g3": rgba("green", 3),
        "g4": rgba("green", 4),
        # Crimson & coral wildflower petals
        "r1": rgba("red", 1),
        "r2": rgba("red", 2),
        "r3": rgba("red", 3),
        "r4": rgba("red", 4),
        "r5": rgba("red", 5),
        # Warm cream & crisp white blossoms
        "c3": rgba("cream", 3),
        "c4": rgba("cream", 4),
        "c5": rgba("cream", 5),
        "c6": rgba("cream", 6),
        "w3": rgba("white", 3),
        "w5": rgba("white", 5),
        "w6": rgba("white", 6),
        # Lavender & bluebell blossoms
        "n2": rgba("navy", 2),
        "n3": rgba("navy", 3),
        "n4": rgba("navy", 4),
        "n5": rgba("navy", 5),
        "b4": rgba("blue", 4),
        "b5": rgba("blue", 5),
        # Golden-yellow & amber flower petals/centers
        "y2": rgba("yellow", 2),
        "y3": rgba("yellow", 3),
        "y4": rgba("yellow", 4),
        "y5": rgba("yellow", 5),
        "o3": rgba("orange", 3),
        "o4": rgba("orange", 4),
        # Pale blush clover blossom tints
        "p4": rgba("pink", 4),
        "p5": rgba("pink", 5),
    }


SPRITES: dict[str, list[str]] = {
    # 1. Forest wildflower cluster B — lush arching grass blades with 4 crimson/coral & cream blooms
    "fs-p2-bd-deep-forest-path-wild-b.png": [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. f6 .. .. .. .. .. f5 .. .. .. .. .. ..",
        ".. .. .. f5 r5 r4 .. .. f5 f4 c6 c5 .. .. .. ..",
        ".. .. f6 f4 r4 y4 r3 f4 f3 c5 o3 c4 f5 .. .. ..",
        ".. f5 f4 f3 r3 r2 f3 f5 f4 f2 c4 c3 f4 f4 .. ..",
        ".. .. f3 f2 f3 f4 f6 f5 f3 f2 f3 f4 f3 .. .. ..",
        ".. f6 f5 r5 r4 f4 f5 f4 f3 g3 f4 f5 f3 f5 .. ..",
        "f5 f4 r4 y5 r3 f3 f4 f3 f2 f3 r5 r4 f2 f4 f3 ..",
        ".. f3 r3 r2 f2 f3 f4 f5 f3 r4 c6 r3 f2 f2 .. ..",
        ".. .. f2 f1 f3 f5 f4 f3 f2 r3 r2 f3 f1 .. .. ..",
        ".. f4 f3 f2 f4 f3 f2 f3 f4 f2 f1 f2 f1 .. .. ..",
        ".. .. f2 f1 f3 f2 f1 f2 f3 f1 f0 f1 .. .. .. ..",
        ".. .. .. f0 f1 f2 f1 f0 f1 f0 f0 .. .. .. .. ..",
        ".. .. .. .. f0 f0 f0 .. f0 .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ],
    # 2. Forest wildflower cluster C — lavender/bluebell & white star-blossoms on curved leafy stems
    "fs-p2-bd-deep-forest-path-wild-c.png": [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. f6 f5 .. .. .. f6 f5 .. .. .. .. ..",
        ".. .. .. f5 f4 .. .. .. f5 f4 f3 f4 .. .. .. ..",
        ".. .. b5 n5 f3 f5 .. f4 f4 .. .. b5 n5 .. .. ..",
        ".. b5 b4 n4 n3 f4 f3 f3 .. .. .. b4 n4 n3 .. ..",
        ".. .. n3 n2 f3 w6 f4 f2 f4 f5 .. n3 n2 .. .. ..",
        ".. f5 f4 f3 w6 y4 w5 f3 d3 w6 f4 f3 f4 f5 .. ..",
        ".. .. f3 f2 f3 w3 f4 f4 w6 y4 w5 f3 f4 f3 .. ..",
        ".. f6 f4 d3 f2 f3 f5 f3 f2 w3 f2 d3 f2 .. .. ..",
        "f5 f4 d2 f2 b5 n5 f4 d2 f3 f4 f5 f2 f1 f3 .. ..",
        ".. f3 f1 f2 n4 n3 f2 f1 d2 f3 f2 f1 f2 f1 .. ..",
        ".. .. f2 d1 f2 f3 f4 f2 f1 d1 f2 f1 f0 .. .. ..",
        ".. .. .. f0 f1 f2 f1 d0 f0 f1 f0 f0 .. .. .. ..",
        ".. .. .. .. .. f0 f0 f0 f0 .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ],
    # 3. Meadow wildflowers A — cheerful golden-yellow & cream meadow daisies in warm sunlit grass tuft
    "fs-p2-bd-wheat-roman-road-wild-a.png": [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. m5 .. .. .. .. m5 f6 .. .. .. .. .. ..",
        ".. .. .. m4 c6 w6 .. m4 f5 .. y5 y4 .. .. .. ..",
        ".. .. f6 m3 w6 o4 c5 f4 m3 y5 o3 y4 m4 .. .. ..",
        ".. m5 f5 f4 c5 c4 f3 m4 f4 y4 y3 f3 m5 f5 .. ..",
        ".. .. f4 m3 f3 f4 m5 f5 m3 f3 f2 m3 f4 .. .. ..",
        ".. m5 m4 y5 y4 f4 m4 f4 f3 m4 c6 w6 f3 m4 .. ..",
        "m4 f4 y5 o3 y4 m3 f3 m3 f2 c6 o4 c5 m2 f3 .. ..",
        ".. f3 m2 y3 y2 f2 m4 y5 y4 f3 c5 c4 m2 m1 .. ..",
        ".. .. m2 f2 m3 f4 m3 y4 y3 m3 f2 f1 m1 .. .. ..",
        ".. m4 m3 f2 m3 f3 m2 f2 m2 m3 f2 m1 f0 .. .. ..",
        ".. .. m2 f1 m2 f2 f1 m1 f2 m1 f1 f0 .. .. .. ..",
        ".. .. .. m0 f1 m1 f0 m0 f1 m0 f0 .. .. .. .. ..",
        ".. .. .. .. .. m0 f0 m0 m0 .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ],
    # 4. Meadow clover & herb clump B — rounded low clover cushion with pale blossoms & distinct trefoil clusters
    "fs-p2-bd-wheat-roman-road-wild-b.png": [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. w6 c6 .. m5 f6 .. .. .. .. .. ..",
        ".. .. .. f6 f5 p5 c5 m4 f5 g4 f5 .. .. .. .. ..",
        ".. .. f5 g4 f4 f2 m3 f4 f2 g3 w6 p5 f5 .. .. ..",
        ".. f6 f5 f3 f1 f5 f6 m3 f1 f4 c6 p4 g4 f5 .. ..",
        ".. f4 g3 w6 c6 f4 g4 f4 m4 f5 f2 f3 g3 f3 .. ..",
        "f5 f4 f2 p5 c4 f2 f3 f1 m3 g4 f4 m4 f3 f1 f2 ..",
        "f3 g2 f1 f3 f4 f5 g4 f3 f2 f3 g3 m3 f2 d1 f1 ..",
        ".. f2 d1 g3 f4 g3 f3 f1 m2 f2 f1 m2 f1 f0 .. ..",
        ".. .. f1 f2 g2 f2 d1 f2 m3 m2 f0 f1 f0 .. .. ..",
        ".. .. .. f0 f1 f1 f0 f1 m1 f0 f0 .. .. .. .. ..",
        ".. .. .. .. f0 f0 .. f0 f0 .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ],
    # 5. Woodland fern A — radial arching serrated fern fronds fanning from a shadowed center crown
    "fs-p2-bd-deep-forest-path-fern-a.png": [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. f6 .. .. .. .. .. .. .. .. .. m5 .. .. ..",
        ".. .. f5 f6 m4 .. .. .. .. .. m4 f6 f5 .. .. ..",
        ".. .. .. f3 f5 f4 .. .. .. f4 f5 d3 .. .. .. ..",
        ".. .. .. .. f2 f4 f3 .. f3 d4 d2 .. .. .. .. ..",
        ".. f6 f5 .. .. f2 f3 .. d3 d2 .. .. f5 m4 .. ..",
        "f6 f5 f4 m4 f3 .. f1 d1 d1 .. d3 f4 f5 d4 f4 d3",
        ".. f3 f2 f4 f3 f2 f1 d0 f0 d1 d2 d3 d2 d1 f0 ..",
        ".. .. .. .. .. f2 f1 f0 d0 d1 d2 .. .. .. .. ..",
        ".. .. .. f5 f4 f3 f1 f3 f2 d1 d3 f4 d3 .. .. ..",
        ".. .. f5 f4 f2 f0 f4 f5 d3 .. f0 d2 f4 d2 .. ..",
        ".. f6 f4 f2 f0 .. f2 f4 d2 f0 .. f0 d2 d3 d1 ..",
        ".. f3 f1 f0 .. .. f1 f3 f0 .. .. .. f0 d1 f0 ..",
        ".. .. .. .. .. .. f0 f2 f0 .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. f0 .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ],
    # 6. Woodland fern B — wider asymmetrical forest fern rosette with curled fiddlehead shoot & shaded base
    "fs-p2-bd-deep-forest-path-fern-b.png": [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. m5 f6 .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. f6 d1 f5 m4 .. .. .. m5 f6 .. ..",
        ".. f6 m4 .. .. f5 m4 d4 d2 .. m4 f6 f5 d3 .. ..",
        ".. f4 f5 f4 .. f4 d2 .. .. f4 f5 d4 d2 .. .. ..",
        ".. .. f2 f4 f3 f3 f2 .. f3 d3 d2 f1 .. .. .. ..",
        "f6 f5 .. f2 f3 f1 d0 d1 d2 d1 .. f5 f6 m4 d4 ..",
        "f4 f5 f4 f3 f2 d0 f0 d0 d1 f3 f4 f5 d4 d3 d2 d1",
        ".. f2 f3 f1 d1 f1 d0 f1 d2 d3 d2 d1 f1 d1 f0 ..",
        ".. .. f5 f4 f3 f2 f3 f4 d1 f0 d2 f4 d3 d1 .. ..",
        ".. f6 f5 f3 f2 f0 f4 f5 d3 f1 f0 d2 d3 d2 f0 ..",
        "f5 f4 f2 f1 f0 f1 f3 f4 d2 f0 .. f0 d1 d2 f0 ..",
        ".. f1 f0 f0 .. f0 f2 d2 f0 f0 .. .. f0 f0 .. ..",
        ".. .. .. .. .. .. f0 d0 f0 .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ],
}


def render_sprite(rows: list[str], tokens: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    if len(rows) != 16:
        raise ValueError(f"Expected 16 rows, got {len(rows)}")
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        cols = row.split()
        if len(cols) != 16:
            raise ValueError(f"Row {y} expected 16 cols, got {len(cols)}: {row!r}")
        for x, tok in enumerate(cols):
            if tok not in tokens:
                raise KeyError(f"Unknown token {tok!r} at ({x}, {y})")
            px[x, y] = tokens[tok]
    return img


def verify_png(path: Path, allowed_rgb: set[tuple[int, int, int]]) -> dict[str, object]:
    with Image.open(path) as im:
        size = im.size
        mode = im.mode
        rgba = im.convert("RGBA")
        w, h = rgba.size
        px = rgba.load()

        palette_violations = 0
        alpha_violations = 0
        pure_black = 0
        opaque_pixels = 0
        floating_1px = 0

        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a not in (0, 255):
                    alpha_violations += 1
                if a > 0:
                    opaque_pixels += 1
                    if (r, g, b) == (0, 0, 0):
                        pure_black += 1
                    if (r, g, b) not in allowed_rgb:
                        palette_violations += 1
                    has_neighbor = False
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                            has_neighbor = True
                            break
                    if not has_neighbor:
                        floating_1px += 1

    return {
        "name": path.name,
        "size": size,
        "mode": mode,
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
        "floating_1px": floating_1px,
    }


def main() -> None:
    ramps, allowed_rgb = load_palette(PALETTE_PATH)
    tokens = build_tokens(ramps)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    all_ok = True
    for filename, rows in SPRITES.items():
        img = render_sprite(rows, tokens)
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        stats = verify_png(out_path, allowed_rgb)
        print(
            f"{stats['name']}: size={stats['size']} mode={stats['mode']} "
            f"opaque={stats['opaque_pixels']} pv={stats['palette_violations']} "
            f"av={stats['alpha_violations']} black={stats['pure_black']} "
            f"floating_1px={stats['floating_1px']}"
        )
        if (
            stats["size"] != (16, 16)
            or stats["mode"] != "RGBA"
            or stats["palette_violations"] != 0
            or stats["alpha_violations"] != 0
            or stats["pure_black"] != 0
            or stats["floating_1px"] != 0
        ):
            all_ok = False

    if not all_ok:
        raise SystemExit("Verification failed!")
    print("ALL 6 WOODLAND FLORA SPRITES PASSED (pv=0, av=0, pure_black=0, floating_1px=0).")


if __name__ == "__main__":
    main()
