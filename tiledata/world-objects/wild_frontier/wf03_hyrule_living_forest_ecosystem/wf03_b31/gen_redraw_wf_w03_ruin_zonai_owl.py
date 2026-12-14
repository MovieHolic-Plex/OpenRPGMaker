#!/usr/bin/env python3
"""Standalone blank-slate 3/4 redraw for wf-w03-ruin-zonai-owl (32x48 px = 2x3 tiles).

Sculpts an ancient carved Zonai stone owl totem turned in 3/4 perspective
(angled slightly toward bottom-right) on a beveled 3/4 mossy stone plinth:
- y=04..11: distinct sunlit 3/4 flat/beveled top crown plane & ear-horn tufts
- y=11..19: bold chunky 3/4 protruding brow ridge, recessed Zonai jade eyes,
  and triangular carved beak casting a clean shadow
- y=18..34: broad sunlit folded left wing + shoulder moss pad vs foreshortened
  shaded right wing, carved Zonai chest crest, and chunky talons
- y=33..37: visible sunlit 3/4 plinth top plane + second cohesive moss pad
- y=38..43: beveled 3/4 plinth front/right faces + base fern fronds
- y=44..45: 2px grounded base contact shadow
All pixels locked 100% to fable-city.json with zero 1px speckles.
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from PIL import Image

WIDTH = 32
HEIGHT = 48

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_PATH = SCRIPT_DIR / "pieces" / "wf-w03-ruin-zonai-owl.png"

# Every hex color below is an exact entry from fable-city.json
TOKENS: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),
    # Weathered olive-stone & highlight ramp (concrete + flagstone)
    "H": (0xCD, 0xC8, 0xBA, 255),  # #cdc8ba concrete[5] - bright top-left bevel lip
    "5": (0xBA, 0xB8, 0xA0, 255),  # #bab8a0 flagstone[5] - sunlit 3/4 top planes
    "4": (0x9C, 0x9A, 0x82, 255),  # #9c9a82 flagstone[4] - sunlit left-front stone
    "3": (0x7E, 0x7C, 0x68, 255),  # #7e7c68 flagstone[3] - mid stone & open top-left sel-out
    "2": (0x60, 0x5F, 0x52, 255),  # #605f52 flagstone[2] - mid-shaded stone & top sel-out
    "1": (0x44, 0x44, 0x3E, 255),  # #44443e flagstone[1] - dark stone shadow / right plane
    "0": (0x2A, 0x2A, 0x30, 255),  # #2a2a30 flagstone[0] - deep shaded right/bottom contour
    # Weathered Zonai carved jade-stone inlay (midori)
    "J": (0x58, 0x88, 0x68, 255),  # #588868 midori[4] - lit Zonai jade highlight
    "j": (0x3D, 0x6A, 0x5A, 255),  # #3d6a5a midori[3] - mid Zonai jade relief
    "t": (0x2A, 0x4E, 0x48, 255),  # #2a4e48 midori[2] - shaded Zonai jade groove
    "d": (0x1C, 0x36, 0x38, 255),  # #1c3638 midori[1] - deep carved eye socket
    # Cohesive chunky moss cushions (moss)
    "M": (0x98, 0xA8, 0x5E, 255),  # #98a85e moss[4] - sunlit moss top-left cluster
    "m": (0x76, 0x86, 0x44, 255),  # #768644 moss[3] - lit moss top
    "g": (0x56, 0x64, 0x32, 255),  # #566432 moss[2] - mid moss body & open sel-out
    "s": (0x3A, 0x45, 0x26, 255),  # #3a4526 moss[1] - shaded moss underside
    "u": (0x23, 0x2A, 0x1C, 255),  # #232a1c moss[0] - deep moss overhang lip
    # Base forest fern fronds (foliage)
    "F": (0x4B, 0x8C, 0x3C, 255),  # #4b8c3c foliage[4] - sunlit fern frond tip
    "f": (0x2F, 0x6A, 0x36, 255),  # #2f6a36 foliage[3] - lit fern blade
    "v": (0x20, 0x4C, 0x2C, 255),  # #204c2c foliage[2] - shaded fern leaf
    "k": (0x16, 0x34, 0x28, 255),  # #163428 foliage[1] - dark fern stem/base
    # Grounded 2px contact shadow (ink)
    "S": (0x1A, 0x12, 0x26, 255),  # #1a1226 ink[0] - core 2px contact shadow
    "z": (0x2B, 0x20, 0x3F, 255),  # #2b203f ink[1] - outer contact shadow edge
}

# 32x48 hand-sculpted pixel grid (x=0..31, y=0..47)
ROWS: list[str] = [
    "................................",  # y=00
    "................................",  # y=01
    "................................",  # y=02
    "................................",  # y=03
    ".....3333.......................",  # y=04 left ear-horn top-back open sel-out
    "....3HH553333222222...222211....",  # y=05 flared owl ear-horns + 3/4 crown back rim
    "....3HH5555555544422225544210...",  # y=06 broad sunlit 3/4 crown & ear top planes
    ".....344555555555444455442210...",  # y=07 flat/beveled sunlit 3/4 crown deck
    ".....334555555555444444332100...",  # y=08 deep 3/4 crown top plane
    "......34HHHH5555554444332210....",  # y=09 1px bright crown front bevel edge
    ".......33333222211223322110.....",  # y=10 carved cornice crease separating top plane from brow
    ".......34455443322334422210.....",  # y=11 protruding 3/4 V-brow ridge upper plane
    ".......34455443455333322110.....",  # y=12 bold overhanging 3/4 V-brow shelf
    ".......23411114455421111120.....",  # y=13 under-brow shadow + 6px wide top of triangular beak
    ".......2341ddjj5544210ddj20.....",  # y=14 recessed Zonai eyes + 5px 3/4 beak facets
    "........341dJJj5541100djj20.....",  # y=15 carved jade eyes + 4px tapering beak ridge
    "........343ttjj1541100ttt10.....",  # y=16 lower orbital jade rims + 3px tapering beak
    ".......33433221154002211110.....",  # y=17 chunky lower cheek rims + 2px hooked beak tip
    "......33ggmm43211100222110......",  # y=18 left shoulder moss top + crisp beak drop shadow
    ".....ggMMMmm43221100233210......",  # y=19 Moss Pad #1 on 3/4 left shoulder + chest shadow
    ".....ggMMMmmm3344322233210......",  # y=20 chunky sunlit moss pad + 3/4 right shoulder bevel
    ".....ggmmmggss344332222110......",  # y=21 moss cushion body + chest upper stone
    "......ssuuss2214JJj2212210......",  # y=22 moss overhang + carved Zonai jade chest crest
    ".....34422223214Jjjt212210......",  # y=23 sunlit left wing tier 1 + Zonai trefoil crest
    ".....35554443213jjtt212110......",  # y=24 broad sunlit left wing vs shaded right wing
    ".....355554432133tt2211110......",  # y=25 stepped 3/4 left wing plane + lower crest
    ".....345544332144332212210......",  # y=26 carved left wing tier 2 + 3/4 stone belly
    ".....245543321144332212100......",  # y=27 sunlit left wing bevel + shaded right wing tier
    ".....24443322113443221210.......",  # y=28 lower wing feather slabs (2-5px clusters)
    "......2443321113433211100.......",  # y=29 tapering 3/4 wing tips & lower torso
    "......233322112233221110........",  # y=30 wing tips & lower body transition
    ".......22211004554411330........",  # y=31 chunky carved 3/4 stone talons emerge
    "........22110045544103322.......",  # y=32 sunlit left talon + foreshortened right talon
    "......33555444455422033233......",  # y=33 sunlit 3/4 plinth top back rim + talons seated
    ".....33555552211122200114422....",  # y=34 plinth top widens + talon grounding shadows
    "....335555555554444ggMMmm441....",  # y=35 wide sunlit 3/4 plinth top deck + Moss Pad #2
    "....355555555544444gMMMmmgg1....",  # y=36 deep sunlit plinth top plane + moss cushion
    "....4HHHHH555555444ggmmmgg10....",  # y=37 1px bright plinth front bevel lip + moss roll
    "....433333222222222ssggsss10....",  # y=38 under-lip bevel + moss overhang + right side
    "....4444433333322211uuuu1100....",  # y=39 3/4 plinth sunlit left chamfer, front & right
    ".FFf44322333322112221111100ff...",  # y=40 carved front plinth relief + fern frond tips
    ".FFfff32233332211221111100fffvv.",  # y=41 arching base fern blades + shaded right face
    "..ffvvv4443333332221111100vvvkk.",  # y=42 plinth base molding + right chamfer step + ferns
    "...vvkkk44333322221111000kkkkzz.",  # y=43 bottom plinth stone course + dark fern bases
    "...zzSSSSSSSSSSSSSSSSSSSSSSSSzz.",  # y=44 2px opaque grounded base contact shadow (row 1)
    ".....zzSSSSSSSSSSSSSSSSSSSSzz...",  # y=45 2px opaque grounded base contact shadow (row 2)
    "................................",  # y=46
    "................................",  # y=47
]


def _load_allowed_rgb(palette_path: Path) -> set[tuple[int, int, int]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    allowed: set[tuple[int, int, int]] = set()
    for hex_list in raw["ramps"].values():
        for h in hex_list:
            s = h.lstrip("#")
            allowed.add((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)))
    return allowed


def _find_1px_singletons(rows: list[str]) -> list[tuple[int, int, str]]:
    h = len(rows)
    w = len(rows[0])
    visited = [[False] * w for _ in range(h)]
    singletons: list[tuple[int, int, str]] = []
    for y in range(h):
        for x in range(w):
            ch = rows[y][x]
            if ch == "." or visited[y][x]:
                continue
            comp: list[tuple[int, int]] = []
            q: deque[tuple[int, int]] = deque([(x, y)])
            visited[y][x] = True
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx] and rows[ny][nx] == ch:
                        visited[ny][nx] = True
                        q.append((nx, ny))
            if len(comp) == 1:
                singletons.append((x, y, ch))
    return singletons


def main() -> None:
    if len(ROWS) != HEIGHT:
        raise ValueError(f"Expected {HEIGHT} rows, got {len(ROWS)}")
    for y, row in enumerate(ROWS):
        if len(row) != WIDTH:
            raise ValueError(f"Row y={y:02d} has length {len(row)} != {WIDTH}: {row!r}")

    allowed_rgb = _load_allowed_rgb(PALETTE_PATH)
    for tok, rgba in TOKENS.items():
        if tok == ".":
            continue
        rgb = rgba[:3]
        if rgb not in allowed_rgb:
            raise ValueError(f"Token {tok!r} RGB {rgb} not in {PALETTE_PATH}")

    singletons = _find_1px_singletons(ROWS)
    if singletons:
        raise ValueError(f"Found {len(singletons)} isolated 1px speckles: {singletons}")

    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(ROWS):
        for x, ch in enumerate(row):
            px[x, y] = TOKENS[ch]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({WIDTH}x{HEIGHT}, 0 1px singletons)")


if __name__ == "__main__":
    main()
