#!/usr/bin/env python3
"""Generate 6 medieval-fantasy RPG interior 16x16 seat & chair sprites (Wave 2).

Strict 1-pass generator aligned to fable-city.json palette and 3/4 top-down oak/walnut
and burgundy/wine upholstery rules. Includes built-in verification for size, palette
lock, binary alpha, and zero pure-black pixels.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-21e49eb0-3f143b003b1db009")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/atlas-biome-interior/ogv2-fallen-p0/pieces"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, tuple[int, int, int, int]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[str]] = data["ramps"]

    allowed_rgb: set[tuple[int, int, int]] = set()
    for cols in ramps.values():
        for c in cols:
            r, g, b, _ = hex_to_rgba(c)
            allowed_rgb.add((r, g, b))

    tokens: dict[str, tuple[int, int, int, int]] = {".": (0, 0, 0, 0)}
    prefix_map = {
        "w": "wood",
        "c": "cedar",
        "dw": "darkwood",
        "br": "brick",
        "ak": "aka",
    }
    for short, ramp_name in prefix_map.items():
        for idx, hx in enumerate(ramps[ramp_name]):
            tokens[f"{short}{idx}"] = hex_to_rgba(hx)

    return tokens, allowed_rgb


SPRITES: dict[str, list[str]] = {
    # 1. Round tavern/home oak wooden stool (elliptical 3/4 seat, apron, 4 splayed legs + rungs)
    "fs-p0-stool.png": [
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
        ".  .  .  .  .  w1 w1 w1 w1 w1 w0 .  .  .  .  .",
        ".  .  .  .  w1 c5 c6 c5 w6 w6 w5 w0 .  .  .  .",
        ".  .  .  w1 c5 w6 w5 w4 w5 w5 w4 w4 w0 .  .  .",
        ".  .  .  w1 w6 w5 w5 w5 w4 w3 w4 w4 w0 .  .  .",
        ".  .  .  w0 w4 w6 c5 w6 w5 w5 w4 w3 dw0 .  .  .",
        ".  .  .  dw0 w2 w3 w4 w4 w3 w3 w2 w1 dw0 .  .  .",
        ".  .  .  .  dw0 w1 w2 w2 w2 w2 w1 dw0 .  .  .  .",
        ".  .  .  .  w1 w5 dw2 .  .  dw1 w4 dw0 .  .  .  .",
        ".  .  .  w1 w5 w2 dw2 dw1 dw1 dw2 w2 w4 dw0 .  .  .",
        ".  .  .  w1 w5 w3 w4 w4 w3 w3 w2 w4 dw0 .  .  .",
        ".  .  .  w1 w4 .  dw0 .  .  dw0 .  w3 dw0 .  .  .",
        ".  .  .  w0 w4 .  .  .  .  .  .  w3 dw0 .  .  .",
        ".  .  .  dw0 w2 .  .  .  .  .  .  w1 dw0 .  .  .",
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
    ],
    # 2. Wooden dining chair facing NORTH (protruding 3/4 seat at North, carved rail backrest, 4 legs + crossbar)
    "fs-p0-chair-n.png": [
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
        ".  .  .  .  w1 w1 w1 w1 w1 w1 w1 w0 .  .  .  .",
        ".  .  .  w1 c5 c5 w6 w6 w5 w5 w4 w4 w0 .  .  .",
        ".  .  .  w1 c6 w5 w5 w4 w5 w4 w3 w5 dw0 .  .  .",
        ".  .  .  w1 c5 c5 w6 w6 w5 w5 w5 w4 dw0 .  .  .",
        ".  .  .  w1 w5 w3 w4 w3 w3 w4 w3 w3 dw0 .  .  .",
        ".  .  .  w1 w4 w2 w1 w2 w2 w1 w2 w3 dw0 .  .  .",
        ".  .  .  w1 w5 w3 w5 w4 w4 w4 w2 w4 dw0 .  .  .",
        ".  .  .  w1 w5 w2 w4 w3 w3 w3 w2 w3 dw0 .  .  .",
        ".  .  .  w1 w5 w4 w5 w5 w4 w4 w3 w3 dw0 .  .  .",
        ".  .  .  dw0 w3 w2 w2 w2 w2 w2 w1 w2 dw0 .  .  .",
        ".  .  .  w1 w5 w3 dw2 dw2 dw2 dw1 w2 w4 dw0 .  .  .",
        ".  .  .  w1 w5 .  dw0 .  .  dw0 .  w4 dw0 .  .  .",
        ".  .  .  w0 w4 .  .  .  .  .  .  w3 dw0 .  .  .",
        ".  .  .  dw0 w2 .  .  .  .  .  .  w1 dw0 .  .  .",
    ],
    # 3. Wooden dining chair facing SOUTH (tall slat backrest + carved top rail, 3/4 oak seat, apron, 4 legs + crossbar)
    "fs-p0-chair-s.png": [
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
        ".  .  .  w1 c5 .  w1 w1 w1 w1 .  w5 dw0 .  .  .",
        ".  .  .  w1 c5 c6 c5 w6 w6 w5 w5 w4 dw0 .  .  .",
        ".  .  .  w1 w5 w3 w4 w3 w3 w4 w3 w3 dw0 .  .  .",
        ".  .  .  w1 w5 .  w4 .  .  w3 .  w4 dw0 .  .  .",
        ".  .  .  w1 w5 .  w4 .  .  w3 .  w4 dw0 .  .  .",
        ".  .  .  w1 w4 w3 w4 w4 w3 w3 w2 w3 dw0 .  .  .",
        ".  .  .  w1 w5 w3 w4 w4 w4 w3 w3 w2 dw0 .  .  .",
        ".  .  .  w1 c5 c5 w6 w5 w5 w5 w4 w4 dw0 .  .  .",
        ".  .  .  w1 c5 w6 w5 w4 w5 w5 w4 w4 dw0 .  .  .",
        ".  .  .  w0 w6 c5 c5 w6 w6 w5 w5 w3 dw0 .  .  .",
        ".  .  .  dw0 w2 w3 w3 w3 w3 w2 w2 w1 dw0 .  .  .",
        ".  .  .  w1 w5 w3 dw2 dw2 dw2 dw1 w2 w4 dw0 .  .  .",
        ".  .  .  w1 w5 .  dw0 .  .  dw0 .  w4 dw0 .  .  .",
        ".  .  .  w0 w4 .  .  .  .  .  .  w3 dw0 .  .  .",
        ".  .  .  dw0 w2 .  .  .  .  .  .  w1 dw0 .  .  .",
    ],
    # 4. Wooden dining chair facing WEST (backrest on RIGHT with 3/4 depth & vertical slat, full 3/4 seat plane, 4 legs)
    "fs-p0-chair-w.png": [
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
        ".  .  .  .  .  .  .  .  w1 c5 .  .  .  .  .  .",
        ".  .  .  .  .  .  .  .  w1 w5 c5 w6 w0 .  .  .",
        ".  .  .  .  .  .  .  .  w1 w4 w5 c5 c6 dw0 .  .",
        ".  .  .  .  .  .  .  .  w1 w4 w2 w3 w5 dw0 .  .",
        ".  .  .  .  .  .  .  .  w1 w4 .  w4 w5 dw0 .  .",
        ".  .  .  w1 w1 w1 w1 w1 w2 w4 .  w4 w5 dw0 .  .",
        ".  .  w1 c6 c5 c5 w6 w6 w5 w4 w3 w4 w5 dw0 .  .",
        ".  .  w1 c5 w6 w5 w4 w5 w5 w4 w3 w2 w5 dw0 .  .",
        ".  .  w1 w6 w5 w5 w5 w4 w4 w4 w3 dw1 w4 dw0 .  .",
        ".  .  w0 w5 c5 w6 w6 w5 w5 w4 w3 dw1 w4 dw0 .  .",
        ".  .  dw0 w2 w3 w3 w3 w3 w2 w2 w2 dw1 w4 dw0 .  .",
        ".  .  w1 w5 w2 dw2 dw2 dw2 dw2 dw1 w2 w2 w4 dw0 .  .",
        ".  .  w1 w5 .  dw0 .  .  .  dw0 .  .  w4 dw0 .  .",
        ".  .  w0 w4 .  .  .  .  .  .  .  .  w3 dw0 .  .",
        ".  .  dw0 w2 .  .  .  .  .  .  .  .  w1 dw0 .  .",
    ],
    # 5. Wooden dining chair facing EAST (mirror geometry of chair-w on LEFT backrest, top-left lighting preserved)
    "fs-p0-chair-e.png": [
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
        ".  .  .  .  .  .  w1 c5 .  .  .  .  .  .  .  .",
        ".  .  .  w1 c5 w6 w5 dw0 .  .  .  .  .  .  .  .",
        ".  .  w1 c6 c5 w5 w4 dw0 .  .  .  .  .  .  .  .",
        ".  .  w1 w5 w3 w2 w4 dw0 .  .  .  .  .  .  .  .",
        ".  .  w1 w5 w4 .  w4 dw0 .  .  .  .  .  .  .  .",
        ".  .  w1 w5 w4 .  w4 w2 w1 w1 w1 w1 w0 .  .  .",
        ".  .  w1 w5 w4 w3 c5 c5 w6 w6 w5 w5 w4 dw0 .  .",
        ".  .  w1 w5 w2 w4 c5 w6 w5 w4 w5 w4 w4 dw0 .  .",
        ".  .  w1 w5 dw1 w4 w5 w5 w5 w4 w4 w4 w3 dw0 .  .",
        ".  .  w1 w4 dw1 w5 c5 w6 w6 w5 w5 w4 w3 dw0 .  .",
        ".  .  dw0 w4 dw1 w3 w3 w3 w3 w2 w2 w2 w1 dw0 .  .",
        ".  .  w1 w5 w2 w2 dw2 dw2 dw2 dw2 dw1 w2 w4 dw0 .  .",
        ".  .  w1 w5 .  .  dw0 .  .  .  dw0 .  w4 dw0 .  .",
        ".  .  w0 w4 .  .  .  .  .  .  .  .  w3 dw0 .  .",
        ".  .  dw0 w2 .  .  .  .  .  .  .  .  w1 dw0 .  .",
    ],
    # 6. Plush medieval noble/inn armchair facing SOUTH (deep burgundy/claret tufted velvet + sculpted walnut armrests)
    "fs-p0-armchair.png": [
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
        ".  .  .  dw1 dw5 dw1 w5 dw5 dw5 dw4 dw1 dw4 dw0 .  .  .",
        ".  .  .  dw1 dw5 br4 br5 ak3 br3 ak3 ak2 dw3 dw0 .  .  .",
        ".  .  .  dw1 dw4 br4 ak3 ak1 ak3 ak1 ak2 dw2 dw0 .  .  .",
        ".  .  dw1 dw5 ak1 ak3 br3 br4 ak2 br3 ak1 ak0 dw4 dw0 .  .",
        ".  dw1 w5 dw5 dw2 ak2 ak1 ak2 ak1 ak2 ak1 dw1 dw5 dw4 dw0 .",
        ".  dw1 w5 dw4 dw1 ak1 ak2 ak2 ak2 ak1 ak0 dw1 dw5 dw3 dw0 .",
        ".  dw1 w6 dw5 dw1 br4 br5 ak4 br3 ak3 ak2 dw1 w5 dw4 dw0 .",
        ".  dw1 w6 w5 dw1 br4 ak3 ak1 br3 ak1 ak2 dw1 dw5 dw4 dw0 .",
        ".  dw0 dw4 dw5 dw1 ak3 br3 ak3 ak2 ak2 ak1 dw1 dw3 dw4 dw0 .",
        ".  dw0 dw3 dw2 dw1 br4 ak4 br3 br3 ak2 ak1 dw1 dw3 dw2 dw0 .",
        ".  dw0 dw4 dw3 dw1 ak2 ak2 ak2 ak1 ak1 ak0 dw1 dw3 dw2 dw0 .",
        ".  .  dw0 dw4 dw5 dw4 dw3 dw4 dw4 dw3 dw3 dw3 dw2 dw0 .  .",
        ".  .  dw0 dw5 dw3 dw2 dw1 .  .  dw1 dw2 dw4 dw3 dw0 .  .",
        ".  .  dw0 dw5 dw1 .  dw0 .  .  dw0 .  dw1 dw4 dw0 .  .",
        ".  .  dw0 dw3 dw0 .  .  .  .  .  .  dw0 dw2 dw0 .  .",
    ],
}


def verify_png(path: Path, allowed_rgb: set[tuple[int, int, int]]) -> dict[str, object]:
    im = Image.open(path)
    if im.mode != "RGBA":
        raise AssertionError(f"{path.name}: expected RGBA mode, got {im.mode}")
    w, h = im.size
    if (w, h) != (16, 16):
        raise AssertionError(f"{path.name}: expected (16, 16), got {(w, h)}")

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for y in range(h):
        for x in range(w):
            r, g, b, a = im.getpixel((x, y))
            if a not in (0, 255):
                alpha_violations += 1
            if a > 0:
                opaque_pixels += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in allowed_rgb:
                    palette_violations += 1

    assert palette_violations == 0, f"{path.name}: palette_violations={palette_violations}"
    assert alpha_violations == 0, f"{path.name}: alpha_violations={alpha_violations}"
    assert pure_black == 0, f"{path.name}: pure_black={pure_black}"

    return {
        "file": path.name,
        "size": f"{w}x{h}",
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tokens, allowed_rgb = load_palette()

    results = []
    for filename, rows in SPRITES.items():
        if len(rows) != 16:
            raise ValueError(f"{filename}: expected 16 rows, got {len(rows)}")
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        for y, row_str in enumerate(rows):
            cols = row_str.split()
            if len(cols) != 16:
                raise ValueError(f"{filename} row {y}: expected 16 cols, got {len(cols)}")
            for x, tok in enumerate(cols):
                if tok not in tokens:
                    raise KeyError(f"{filename} ({x},{y}): unknown token {tok!r}")
                im.putpixel((x, y), tokens[tok])

        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        results.append(verify_png(out_path, allowed_rgb))

    print("GENERATED & VERIFIED 6/6 SPRITES:")
    for res in results:
        print(
            f"  - {res['file']}: size={res['size']}, opaque={res['opaque_pixels']}, "
            f"pv={res['palette_violations']}, av={res['alpha_violations']}, "
            f"pure_black={res['pure_black']}"
        )


if __name__ == "__main__":
    main()
