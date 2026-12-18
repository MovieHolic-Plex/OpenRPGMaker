#!/usr/bin/env python3
"""Blank-slate fresh 3/4 redraw for wf-w03-ruin-goddess-wayside (32x32 px = 2x2 tiles).

Sculpts an iconic 3/4 miniature stone Goddess wayside statue shrine locked 100%
to fable-city.json:
- Rounded sunlit hooded robed figure (y=04..22) with serene recessed cowl face,
  soft organic moss cap on right shoulder, clasped prayer hands with diagonal
  sleeve folds, and tapered A-line draped gown pleats (zero blocky rectangles).
- Two sweeping, clearly separated 3/4 carved stone angel wings (y=06..19,
  deep 3px->2px transparent V-notches flanking the hood, sunlit left wing top
  bevel + 3 stepped carved feather tiers, shaded right wing).
- Wide beveled 3/4 mossy stone pedestal / offering ledge (y=20..28) showing a
  deep sunlit top plane, bright 1px front bevel, overhanging cornice under-lip,
  carved front masonry panels, 2 crisp round red offering apples on the
  front-left ledge, and a 2px grounded contact shadow (y=29..30).
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent
    / "pieces"
    / "wf-w03-ruin-goddess-wayside.png"
)

# 100% locked hex colors from harness/object-gen-v2/palettes/fable-city.json
PALETTE: dict[str, tuple[int, int, int, int]] = {
    "..": (0, 0, 0, 0),
    # Carved ruin limestone (concrete + pavement ramps)
    "S6": (0xE6, 0xE2, 0xD0, 255),  # #e6e2d0 concrete[6] sunlit top bevel
    "S5": (0xCD, 0xC8, 0xBA, 255),  # #cdc8ba concrete[5] sunlit stone plane
    "S4": (0xB0, 0xAA, 0xA6, 255),  # #b0aaa6 concrete[4] light-mid stone
    "S3": (0x90, 0x8A, 0x94, 255),  # #908a94 concrete[3] mid stone
    "S2": (0x70, 0x6A, 0x80, 255),  # #706a80 concrete[2] shaded stone / top-left sel-out
    "S1": (0x54, 0x4C, 0x68, 255),  # #544c68 concrete[1] deep carved crease
    "S0": (0x3A, 0x34, 0x52, 255),  # #3a3452 concrete[0] dark shaded stone sel-out
    # 2px grounded contact shadow (ink + pavement ramps)
    "K0": (0x1A, 0x12, 0x26, 255),  # #1a1226 ink[0] inner contact shadow
    "K1": (0x2A, 0x26, 0x40, 255),  # #2a2640 pavement[0] outer contact shadow
    # Forest moss (moss ramp)
    "M4": (0x98, 0xA8, 0x5E, 255),  # #98a85e moss[4] sunlit moss highlight
    "M3": (0x76, 0x86, 0x44, 255),  # #768644 moss[3] mid-light moss
    "M2": (0x56, 0x64, 0x32, 255),  # #566432 moss[2] shaded moss
    "M1": (0x3A, 0x45, 0x26, 255),  # #3a4526 moss[1] deep moss tuck
    # Crisp red offering apples (red + foliage ramps)
    "R5": (0xEE, 0x9A, 0x6A, 255),  # #ee9a6a red[5] specular warm highlight
    "R4": (0xD8, 0x6A, 0x44, 255),  # #d86a44 red[4] sunlit red-orange
    "R3": (0xB8, 0x44, 0x34, 255),  # #b84434 red[3] rich crimson apple
    "R2": (0x8E, 0x2A, 0x30, 255),  # #8e2a30 red[2] shaded deep red
    "R1": (0x64, 0x1A, 0x30, 255),  # #641a30 red[1] dark apple base crease
    "G5": (0x73, 0xB8, 0x3E, 255),  # #73b83e foliage[5] crisp apple leaf highlight
    "G3": (0x2F, 0x6A, 0x36, 255),  # #2f6a36 foliage[3] crisp apple leaf shade
}

# 32x32 pixel grid (y=00..31, x=00..31)
ROWS: list[str] = [
    # 00..03: top breathing margin
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    # 04: rounded hood crown (sunlit top-left dome)
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. S2 S6 S6 S4 .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    # 05: arched hood dome brow
    ".. .. .. .. .. .. .. .. .. .. .. .. .. S2 S6 S6 S5 S4 S2 .. .. .. .. .. .. .. .. .. .. .. .. ..",
    # 06: sweeping wing peaks (left sunlit bevel, right glancing bevel) + 3px V-notches + 3/4 hood cowl
    ".. .. .. .. .. S2 S6 S6 S5 .. .. .. S2 S6 S5 S5 S1 S1 S3 S1 .. .. .. S2 S5 S5 S3 .. .. .. .. ..",
    # 07: upper wing arches + 2px V-notches + sunlit left veil & serene downcast stone face under cowl
    ".. .. .. .. S2 S6 S6 S5 S5 S2 .. .. S2 S6 S5 S4 S4 S1 S2 S0 .. .. S2 S5 S4 S4 S3 S1 .. .. .. ..",
    # 08: wide wing arches + 2px V-notches + graceful neck/collar tuck
    ".. .. .. S2 S6 S5 S5 S4 S4 S3 S2 .. .. S2 S5 S4 S3 S2 S1 .. .. S2 S4 S4 S3 S3 S2 S2 S1 .. .. ..",
    # 09: shoulders meet wing roots; soft organic moss cap drapes over right shoulder (x=17..20)
    ".. .. .. S2 S6 S5 S4 S4 S3 S2 S1 S2 S6 S5 S4 S4 S3 M4 M4 M3 S1 S2 S4 S3 S3 S2 S2 S1 S0 .. .. ..",
    # 10: carved feather grooves + sunlit left sleeve + moss cap body on right shoulder
    ".. .. .. S2 S5 S5 S4 S2 S4 S3 S1 S2 S6 S5 S5 S4 M4 M3 M3 M2 S1 S2 S3 S3 S1 S3 S2 S1 S0 .. .. ..",
    # 11: outer primary feather curve + clasped prayer hands at chest + soft moss cap lower fringe
    ".. .. .. S1 S5 S4 S2 S5 S4 S3 S1 S2 S5 S4 S6 S6 S4 M3 M2 M1 S0 S1 S3 S2 S1 S3 S2 S1 S0 .. .. ..",
    # 12: stepped 3-tier carved feathers + draped sleeves curving up into clasped prayer hands
    ".. .. .. .. S1 S4 S2 S5 S4 S2 S3 S1 S5 S3 S6 S5 S3 S2 S2 S1 S0 S2 S3 S1 S3 S2 S1 S0 .. .. .. ..",
    # 13: second feather step + diagonal sleeve fold & subtle V-shadow beneath clasped hands
    ".. .. .. .. S0 S1 S5 S4 S2 S4 S3 S1 S4 S2 S3 S1 S1 S3 S2 S1 S0 S1 S2 S1 S3 S2 S1 S0 .. .. .. ..",
    # 14: middle primary feather tips + slender waist beginning A-line robe flare
    ".. .. .. .. .. S1 S4 S3 S2 S4 S3 S1 S2 S6 S5 S4 S3 S3 S2 S1 S0 S2 S3 S1 S2 S1 S0 .. .. .. .. ..",
    # 15: middle feather tips close; slender waist begins A-line skirt flare (x=12..19)
    ".. .. .. .. .. .. S0 S1 S4 S3 S2 S1 S6 S6 S5 S4 S2 S3 S2 S1 S0 S2 S2 S1 S0 .. .. .. .. .. .. ..",
    # 16: lower inner feather tier; gown widens smoothly from waist into bell skirt
    ".. .. .. .. .. .. .. .. S1 S3 S1 S2 S6 S6 S5 S4 S2 S3 S2 S1 S0 S0 S2 S1 S0 .. .. .. .. .. .. ..",
    # 17: delicate inner wing tips flanking lower gown drapery
    ".. .. .. .. .. .. .. .. .. S0 S1 S2 S6 S5 S5 S4 S2 S3 S2 S1 S0 S0 S2 S1 .. .. .. .. .. .. .. ..",
    # 18: clean air gap above front-left offering apples; gown widens gracefully toward base
    ".. .. .. .. .. .. .. .. .. .. .. S2 S6 S5 S5 S4 S2 S3 S2 S1 S0 S0 S1 .. .. .. .. .. .. .. .. ..",
    # 19: Apple 1 2px green leaf stem above shelf; shaded right wing tip reaches y=19
    ".. .. .. .. .. G5 G3 .. .. .. .. S2 S5 S5 S4 S3 S2 S3 S2 S1 S0 S0 .. .. .. .. .. .. .. .. .. ..",
    # 20: pedestal sunlit top back rim (x=4..27) + Apple 1 plump upper body + Apple 2 2px leaf + moss
    ".. .. .. .. R5 R4 R2 S4 S4 G5 G3 S4 S5 S5 S4 S3 S2 S2 S1 S1 S0 S2 S4 S4 M3 M4 M3 M2 .. .. .. ..",
    # 21: wide sunlit 3/4 top plane (x=3..28) + Apple 1 base + sunlit gap + Apple 2 upper + moss
    ".. .. .. S2 R4 R3 R1 S5 R5 R4 R2 S5 S5 S5 S4 S3 S2 S2 S1 S1 S0 S1 S4 S5 M4 M4 M3 M2 S1 .. .. ..",
    # 22: front sunlit top plane wrapping around curved robe hem + Apple 2 base + moss spill
    ".. .. .. S2 S5 S4 S4 S5 R4 R3 R1 S5 S4 S5 S4 S3 S2 S2 S1 S0 S4 S5 S5 S4 M4 M3 M3 M2 S1 .. .. ..",
    # 23: crisp 1px bright sunlit front bevel across offering ledge (x=3..28)
    ".. .. .. S2 S6 S6 S6 S6 S5 S5 S6 S6 S6 S6 S5 S6 S6 S5 S5 S4 S5 S5 M4 M4 M3 M3 M2 S3 S1 .. .. ..",
    # 24: 1px overhanging cornice under-lip shadow (x=3..28)
    ".. .. .. S1 S2 S2 S1 S1 S2 S2 S1 S2 S2 S2 S1 S1 S2 S1 S1 S1 S2 S2 M3 M2 M2 M1 S1 S1 S0 .. .. ..",
    # 25: inset carved stone plinth upper face (x=4..27) with two sunken panels & central pilaster
    ".. .. .. .. S2 S5 S2 S2 S3 S3 S2 S2 S3 S3 S2 S5 S3 S2 S2 S3 S2 M2 M3 M2 M1 S2 S1 S0 .. .. .. ..",
    # 26: carved stone plinth mid face (x=4..27) with ashlar blocks & hanging moss tip
    ".. .. .. .. S2 S5 S3 S4 S4 S4 S3 S4 S4 S3 S2 S5 S3 S2 S3 S3 S2 S2 M2 M1 S1 S2 S1 S0 .. .. .. ..",
    # 27: carved stone plinth lower panel sill + base moss tufts (x=4..27)
    ".. .. .. .. S1 S4 M2 M3 S5 S5 S4 S5 S4 S4 S3 S4 S3 S3 S3 S2 S2 S2 S1 M2 M1 S2 S1 S0 .. .. .. ..",
    # 28: flared stone plinth base foot molding (x=3..28)
    ".. .. .. S1 S4 S4 M1 M2 M2 S4 S3 S3 S4 S3 S2 S3 S2 S2 S2 S1 S1 S2 S1 M2 M1 S1 S1 S0 S0 .. .. ..",
    # 29: 2px opaque grounded contact shadow row 1 (x=4..27)
    ".. .. .. .. K1 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K1 .. .. .. ..",
    # 30: 2px opaque grounded contact shadow row 2 (x=5..26)
    ".. .. .. .. .. K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 K1 .. .. .. .. ..",
    # 31: 1px bottom margin
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
]


def build_sprite() -> Image.Image:
    assert len(ROWS) == 32, f"Expected 32 rows, got {len(ROWS)}"
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(ROWS):
        tokens = row.split()
        assert len(tokens) == 32, f"Row {y} has {len(tokens)} tokens, expected 32"
        for x, tok in enumerate(tokens):
            if tok not in PALETTE:
                raise KeyError(f"Unknown token {tok!r} at ({x}, {y})")
            px[x, y] = PALETTE[tok]
    return img


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img = build_sprite()
    img.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
