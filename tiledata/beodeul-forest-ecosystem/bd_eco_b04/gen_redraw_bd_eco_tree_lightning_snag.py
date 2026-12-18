#!/usr/bin/env python3
"""Blank-slate standalone pixel-cluster redraw for `bd-eco-tree-lightning-snag` (48x64 px = 3x4 tiles).

Craft & VQA Architecture:
- 100% locked to `palette_oak_ecosystem_24.json` (pv=0, av=0, #000000=0, binary alpha 0|255).
- ZERO `blob()`, `fillEllipse`, radial distance fields, smooth gumdrop contours, or 1px hash noise.
- True 3/4 veteran oak struck by lightning:
  1. Asymmetric gnarled 3/4 cylindrical bark trunk with splayed elliptical 3/4 root buttresses
     (NW flat-topped mossy root shelf, front-left sweeping root toe, center-front projecting root
     toe, and shaded right root buttress) grounded flush on opaque 2px `#071d1b` base contact shadows.
  2. Shattered upper-left/center pale-heartwood dead spire sculpted with true 3/4 cylindrical
     cross-section geometry: a downward-curving 3/4 U-shaped broken front bark rim (`y=14..20`)
     revealing a recessed dark charred hollow (`#2e2016`/`#4c3620`) in front of tall, asymmetric,
     razor-sharp 1px weathered/golden heartwood rear dagger splinters + a crooked 3/4 dead bark
     staghorn limb — ZERO flat 0-deg vertical comb and ZERO blunt cream caps!
  3. Jagged diagonal 3/4 lightning scar fissure spiraling down-right across the front-center of the
     rounded trunk cylinder (`x=19..24`, sunlit left bark lip -> cast charred shadow groove ->
     sunlit inner split heartwood -> wide shaded right bark wall).
  4. Two unified, vigorous, jagged serrated Keyaki/Beodeul-style living green oak boughs bursting
     out on the mid-left and lower-right, built strictly from interlocking stepped 2-5px leaf-tuft
     clusters with serrated outer leaf notches, open top-left sunlit `sel-out`, broken diagonal
     lobe-overlap crevices, visible supporting limbs & branchlet peeks, and `#071d1b` strictly on
     bottom-right overhangs & 2px grounded base shadows.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

WIDTH = 48
HEIGHT = 64

HERE = Path(__file__).resolve().parent
PALETTE_PATH = HERE.parent / "palette_oak_ecosystem_24.json"
OUT_PNG = HERE / "pieces" / "bd-eco-tree-lightning-snag.png"

# 100% locked colours from palette_oak_ecosystem_24.json
TOKENS: dict[str, tuple[int, int, int]] = {
    # Foliage / moss / grounded contact shadow ramp (6)
    "K": (0x07, 0x1D, 0x1B),  # #071d1b deepest ink (bottom-right overhang & 2px ground contact shadow)
    "D": (0x13, 0x31, 0x20),  # #133120 deep forest crevice shadow green
    "S": (0x25, 0x4D, 0x2C),  # #254d2c shaded inner leaf tufts
    "G": (0x36, 0x63, 0x24),  # #366324 rich mid oak green leaf clusters
    "M": (0x58, 0x79, 0x37),  # #587937 warm sunlit olive-green tufts
    "L": (0x94, 0xB3, 0x53),  # #94b353 bright sunlit top-left crown clusters (open sel-out)
    # Bark cylinder ramp (4)
    "b": (0x2E, 0x20, 0x16),  # #2e2016 darkest bark shadow / charred lightning cleft
    "d": (0x4C, 0x36, 0x20),  # #4c3620 shaded right bark cylinder & diagonal bark furrows
    "m": (0x70, 0x50, 0x2E),  # #70502e mid oak brown bark core
    "l": (0x96, 0x70, 0x42),  # #967042 sunlit top-left bark ridge & dorsal root ridges
    # Shattered pale heartwood & weathered deadwood ramp (4)
    "r": (0xA2, 0x5A, 0x30),  # #a25a30 warm russet split inner heartwood step
    "w": (0xDC, 0x9F, 0x5C),  # #dc9f5c golden freshly split heartwood plane
    "p": (0xD9, 0xD2, 0xBE),  # #d9d2be weathered bleached deadwood splinters
    "h": (0xFF, 0xF0, 0xC0),  # #fff0c0 razor-thin sunlit inner split edge streak (never on tips)
}


def _verify_palette_subset() -> None:
    pal = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed = {
        (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
        for h in pal["colors"]
    }
    for k, rgb in TOKENS.items():
        if rgb not in allowed:
            raise ValueError(f"Token {k!r} RGB {rgb} not in {PALETTE_PATH}")


def _stamp_rows(
    canvas: list[list[str]],
    rows: list[tuple[int, int, str]],
) -> None:
    """Stamp explicit `(y, x_start, pattern)` pixel rows onto `canvas` (`.` = skip/transparent)."""
    for y, x0, pat in rows:
        if not (0 <= y < HEIGHT):
            raise ValueError(f"Row y={y} out of bounds")
        for dx, ch in enumerate(pat):
            if ch == ".":
                continue
            x = x0 + dx
            if not (0 <= x < WIDTH):
                raise ValueError(f"Pixel ({x}, {y}) out of bounds in pattern {pat!r}")
            if ch not in TOKENS:
                raise ValueError(f"Unknown colour token {ch!r}")
            canvas[y][x] = ch


# ---------------------------------------------------------------------------
# Layer 1: 3/4 Shattered Upper Lightning Snag (U-curved 3/4 front break rim +
#          recessed charred hollow + sharp jagged rear splinters + dead staghorn)
#          + Veteran Cylindrical Trunk + Front-Center Diagonal Scar + Limbs + Roots
# ---------------------------------------------------------------------------
TRUNK_SNAG_AND_ROOTS: list[tuple[int, int, str]] = [
    # Tall asymmetric rear-left heartwood dagger spire + diverging right rear splinter (no blunt caps!)
    (2, 18, "w"),
    (3, 18, "pw"),
    (4, 17, "ppw"),
    (5, 17, "ppwr"),
    (6, 14, "w..pwwr.w"),
    (7, 14, "pw.pwwr.wr"),
    (8, 13, "lpw.pwwrbwrd"),
    (9, 10, "l..lwmmpwwrbwrd"),
    (10, 10, "lm.lwmrpwhrbbwrd"),
    (11, 9, "llm.lmwrpwhrbbwrdd"),
    (12, 7, "l.lmd.lmwrpwwrbbbwrd"),
    (13, 7, "lmlmd..mwrpdbbbbbpwdd"),
    # Downward-curving 3/4 U-shaped front broken rim (`y=14..20`) enclosing recessed `bbb` hollow!
    (14, 8, "llmmd.llmbbdbbbbppwdd"),
    (15, 9, "llmddllmbpdbbbbpwrdd"),
    (16, 11, "mddllmbppwbbbpwrddb"),
    (17, 13, "dllmmbppwbphwrddb"),
    (18, 15, "llmmbpwwphwrddb"),
    (19, 15, "llmmmbpwwhwrddbb"),
    (20, 15, "mllmmbpwhwrddbb"),
    # Diagonal 3/4 lightning fissure steps down front-center (`x=20..24`), leaving wide shaded right bark!
    (21, 16, "llmmbpwwrdddbb"),
    (22, 16, "llmmbpwwrdddbb"),
    (23, 16, "mllmbpwhrdddbb"),
    (24, 16, "lllmmbpwwrdddbb"),
    # Continuous visible 3/4 diagonal lightning fissure down exposed front-center trunk (`x=20..23`)!
    (25, 17, "llmbpwwrdddbbb"),
    (26, 17, "llmbpwrddddbbb"),
    (27, 17, "mlmbpwhrddddbb"),
    (28, 17, "lllmbpwwrddddb"),
    (29, 17, "llmmbpwrddddbb"),
    (30, 17, "lllmbpwrddddbb"),
    (31, 16, "mlllmbpwhrddddbb"),
    (32, 16, "llllmbpwwrddddbb"),
    (33, 16, "lllmmbbpwrddddbb"),
    (34, 15, "mlllmmmbpwrddddbbb"),
    # Gnarled left living branch (`x=12..17, y=35..38`) + exposed diagonal scar (`x=21..23`) + wide shaded right bark
    (35, 13, "llllmmmmmbpwrddddbbb"),
    (36, 12, "llllmmddllbpwrddddbbb"),
    (37, 12, "llmmddbbllmbpwrddddbb"),
    (38, 13, "mddbbmlllmbpwhrddddbb"),
    (39, 17, "mllmmbpwwrddddbb"),
    (40, 16, "mllllmbpwrddddbbb"),
    # Sturdy lower-right living limb (`x=28..36, y=41..45`) in pure shaded oak bark while scar tapers at `x=22..23`!
    (41, 16, "llllmmbbpwrddddbbbb"),
    (42, 16, "lllmmmmbpwrddddbbbbllmmmm"),
    (43, 16, "mllmmmmbwrdddddbbbllmmmdd"),
    (44, 16, "llllmmmdbrrddddbbbbmmddddb"),
    (45, 16, "lllmmmmmdbrdddddbbbbddbbbb"),
    (46, 16, "mllmmmmmmbddddddddbb"),
    (47, 15, "mllllmmmmmdmmdddddbb"),
    (48, 15, "llllmmmmmmddllmmdddddbbb"),
    (49, 14, "mllllmmmmmmmddllmmmdddddbbb"),
    (50, 13, "mllllmmmmmmmmddlllmmmdddddbbb"),
    # Splayed 3/4 elliptical root buttresses (explicit per-toe coordinates -> 100% flush 2px contact shadows!)
    (51, 11, "MMMGmllllmmmmmmddlllmmmdddmmddb"),
    (52, 10, "MMMGGGllllmmmmmmddlllmmmdddmmmddb"),
    (53, 10, "GGSSSSmllllmmmmmddlllmmmdddmmmmddb"),
    (54, 10, "mSSKKKmllllmmmmmdbbllmmmmddmmmddddb"),
    (55, 9, "mlllKKKlllllmmmmddbblllmmmddmdddddbb"),
    # Front-left root toe (`x=9..21`) + Center-front root toe (`x=22..32`) + Right root toe (`x=33..40`)
    (56, 9, "mllllmmmmmmddbbK"),
    (56, 22, "llllmmmdddd"),
    (56, 33, "dbbbbbbK"),
    (57, 9, "llmmmmdddddbbKK"),
    (57, 22, "llllmmmddddb"),
    (57, 33, "KKKKKKKK"),
    (58, 9, "mmdddddbbbKKK"),
    (58, 22, "mlllmmmdddbb"),
    (58, 33, "KKKKKKK"),
    (59, 9, "ddbbbbbKKKK"),
    (59, 22, "mmllmmmmddbb"),
    (60, 9, "KKKKKKKKK"),
    (60, 22, "dddbbbbbbKK"),
    (61, 10, "KKKKKKK"),
    (61, 22, "KKKKKKKKKKK"),
    (62, 23, "KKKKKKKKK"),
]


# ---------------------------------------------------------------------------
# Layer 2: Mid-Left Vigorous Living Green Bough — Unified asymmetric canopy
#          sculpted from jagged stepped 2-5px Keyaki/Beodeul leaf-tuft clusters
# ---------------------------------------------------------------------------
MID_LEFT_BOUGH: list[tuple[int, int, str]] = [
    # Serrated twin-tuft top silhouette (rich sunlit `L` clusters, zero dark top-left outline!)
    (19, 8, "LLLL"),
    (20, 6, "LLLLLL.LLL"),
    (21, 5, "LLLLLLLMLLLL"),
    (22, 4, "LLLLLLMMMLLLMM"),
    (23, 3, "LLLLLMMMMGGMMMGG"),
    (24, 4, "LLLMMGGMMGGGGGGS"),
    # Jagged outer-left leaf shelf bursts out (`x=2..5`) + broken diagonal `DDK` shelf crevice
    (25, 2, "LLLLLMMGGGGGGSSSDDD"),
    (26, 1, "LLLLLLMMMGGSSSDDKKDD"),
    (27, 1, "LLLLMMMMGGGGSDDKLLMM"),
    (28, 2, "LLLMMGGMMGGGSDMMMGGG"),
    # Second jagged left leaf projection (`x=1`) + interlocking 2-5px `M/G/S` tufts
    (29, 1, "LLLLMMGGGGGGSSDMMGGGG"),
    (30, 1, "LLMMMGGGGSSSSSDGGGGS"),
    (31, 2, "MMGGGGGGSSSDDDGGGSS"),
    (32, 1, "MMMGGGGSSSSDDKKGGGSS"),
    # 2x2 wooden branchlet peek (`mm`/`md`) + serrated hanging bottom leaf tufts
    (33, 1, "MMGGGSSSSSDDDKGmmSSD"),
    (34, 2, "GGGGSSSSDDDKKGmdSDD"),
    (35, 3, "GGSSSSDDDKKSSSDDD"),
    (36, 3, "SSSDDDKKK.SSSDDKK"),
    (37, 4, "DDKKK.....DDKKK"),
]


# ---------------------------------------------------------------------------
# Layer 3: Lower-Right Vigorous Living Green Bough — Unified heavy sweeping
#          canopy with serrated outer leaf notches & interlocking 2-5px tufts
# ---------------------------------------------------------------------------
LOWER_RIGHT_BOUGH: list[tuple[int, int, str]] = [
    # Serrated multi-tuft oak crown (3 jagged leaf peaks across y=24..28)
    (24, 29, "LLLLL"),
    (25, 27, "LLLLLLL.LLL"),
    (26, 26, "LLLLLLMMLLLLMM"),
    (27, 26, "LLLLLMMMLLLLMMMG..LL"),
    (28, 25, "LLLLLMMGGGGMMMGGGLLLL"),
    (29, 26, "LLLMMGGGGGMMGGGLLLLMM"),
    # Front-left 3/4 tuft juts over trunk edge (`x=24`) + broken `DDK` shelf crevices + far-right tuft
    (30, 24, "LLLLLGGGSSGGGSSDDLLLLMM"),
    (31, 24, "LLLLMMGGSSDDKDDDLLLLMMM"),
    (32, 24, "LLLMMMGGGSDKKKDDLLLMMMG"),
    (33, 25, "MMMGGMMGGSDKLLMMMMGGGG"),
    (34, 26, "MMGGGGGGSDMMMMGGGGGSD"),
    # Second serrated front-left tuft (`x=24`) + solid interior (zero pinholes!) + interlocking tufts
    (35, 24, "LLMGGGGSSSSDMMGGGSSGGSD"),
    (36, 24, "MMMGGGGSSSSDDGGGSSSGGS"),
    (37, 24, "MMGGGSSSSDDKDDGGGSDDGSD"),
    (38, 25, "GGGGSSSSDDKKDMMMGGSSDD"),
    (39, 25, "GGSSSSDDDKKKMMMMGGGSD"),
    (40, 26, "SSSDDDKKKKMMGGGmmGSSD"),
    # Left overhang clears sturdy lower-right limb (`x=28..35`) while serrated right skirt cascades
    (41, 27, "DDDDKKKKKMMGGGmdGSSD"),
    (42, 35, "MMGGGGSSSSD"),
    (43, 34, "GGGGGSSSSSDDK"),
    (44, 34, "GGGGSSSSDDKK"),
    (45, 34, "GGSSSSDDDKK"),
    (46, 34, "SSSDDDKKSSDDK"),
    (47, 35, "DDDKK..DDKK"),
    (48, 42, "DKK"),
]


def build_sprite() -> Image.Image:
    _verify_palette_subset()
    canvas: list[list[str]] = [["." for _ in range(WIDTH)] for _ in range(HEIGHT)]

    _stamp_rows(canvas, TRUNK_SNAG_AND_ROOTS)
    _stamp_rows(canvas, MID_LEFT_BOUGH)
    _stamp_rows(canvas, LOWER_RIGHT_BOUGH)

    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    px = img.load()
    for y in range(HEIGHT):
        for x in range(WIDTH):
            ch = canvas[y][x]
            if ch != ".":
                r, g, b = TOKENS[ch]
                px[x, y] = (r, g, b, 255)
    return img


def main() -> None:
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    img = build_sprite()
    img.save(OUT_PNG, format="PNG")
    print(f"Wrote {OUT_PNG} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
