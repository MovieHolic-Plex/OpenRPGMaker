#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-art generator for wl-w06-tree-twisted-joshua (32x48).

Sculpts a twisted 3-arm wasteland Joshua tree (yucca) with:
- 3 asymmetric 3/4 radiating olive-sage spiky leaf-rosette crowns (2-5px stepped clusters,
  4 distinct foliage value steps + sel-out, zero 1px salt-and-pepper noise, open top-left sel-out)
- Crooked S-leaning trunk & staggered diagonal Y-forking yucca arms with cylindrical 45-deg
  top-left bark shading + diagonal twisted bark plates (zero flat horizontal stripes)
- Asymmetric beveled 3/4 desert boulder/slab & flaring root base with 2px contact shadow
- 100% locked to wasteland-ruins.json palette, binary alpha 0|255, zero #000000.
"""

from collections import deque
from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent / "pieces" / "wl-w06-tree-twisted-joshua.png"
)

# Locked hex colors from harness/object-gen-v2/palettes/wasteland-ruins.json
PALETTE = {
    ".": (0, 0, 0, 0),
    # Olive-sage yucca leaf-rosette ramp (midori)
    "H": (0xA8, 0xC4, 0x9A, 255),  # midori[6] bright top-left sun-lit blade wedge
    "L": (0x7E, 0xA6, 0x7E, 255),  # midori[5] lit olive-sage upper/left blade cluster
    "M": (0x58, 0x88, 0x68, 255),  # midori[4] mid olive-sage body & open top-left edge
    "S": (0x2A, 0x4E, 0x48, 255),  # midori[2] deep shaded lower-right blade & core pocket
    "O": (0x12, 0x22, 0x2C, 255),  # midori[0] dark olive-slate bottom/right sel-out
    # Cylindrical fibrous Joshua-tree bark ramp (floorwood + darkwood)
    "b": (0xA6, 0x93, 0x8C, 255),  # floorwood[4] lit 45-deg top-left bark ridge / diagonal plate
    "w": (0x87, 0x71, 0x6D, 255),  # floorwood[3] warm lit-mid bark
    "m": (0x67, 0x52, 0x50, 255),  # floorwood[2] mid fibrous bark core
    "d": (0x4A, 0x38, 0x3C, 255),  # floorwood[1] dark right cylinder & diagonal bark fissure
    "k": (0x1E, 0x16, 0x1D, 255),  # darkwood[1] dark bark right/underside sel-out
    # Beveled 3/4 desert rock outcrop ramp (stone) + 2px base shadow (ink)
    "R": (0xB4, 0xBB, 0xC3, 255),  # stone[5] 1px top-front bevel highlight lip
    "r": (0x97, 0x9F, 0xA7, 255),  # stone[4] flat 3/4 top lit rock plane
    "g": (0x5F, 0x67, 0x70, 255),  # stone[2] front vertical rock face
    "s": (0x3A, 0x42, 0x4B, 255),  # stone[1] right-facing shaded rock face
    "x": (0x20, 0x28, 0x31, 255),  # stone[0] dark rock base sel-out
    "_": (0x10, 0x17, 0x22, 255),  # ink[0] opaque 2px grounded contact shadow
}

# 32x48 pixel grid (each string is exactly 32 chars)
GRID = [
    # 01234567890123456789012345678901
    "................................",  # 00
    "................................",  # 01
    "............LL...LL.............",  # 02  Tall upper crown: spiky radiating yucca blades
    "...........LHHLL.HHLL..MM.......",  # 03
    ".........LLLHHMM.HHLLLLMMM......",  # 04
    ".........LHHHHMMMLLMLLMMSSO.....",  # 05
    "..........LLLMMSSMMMMMMSSOO.....",  # 06
    "........LLHHLLMSSMMLLLSSOO......",  # 07
    "........LLHHLLLLMMMMMMSSSSO.....",  # 08
    ".........MMMMLLLMMMSSMMSSSOO....",  # 09
    "..........MMMLLMMSSSMMMSSOOO....",  # 10
    "..........MMSSMMSSSSSSSOOO......",  # 11
    "..........OOSSOOOOSSOOOOO.......",  # 12  Drooping spiky yucca skirt tips
    "...........OO..ddOOOO...........",  # 13  Upper crooked limb emerges under crown shadow
    "...LL..LL.....wwmmddkk..........",  # 14  Mid-left rosette peaks + upper limb cylinder
    "..LHHLLLLM....bbwwmddk..........",  # 15
    "..LHHHLLMMM..wwbbwmmdk..........",  # 16  Upper limb twists down-left toward Y-fork
    ".LLLMMMSSMM..wbbwmmddk.LL..LL...",  # 17  Lower-right rosette spiky peaks
    ".LLLMMMSSMMM.bbwwmddkkLHHLLLLM..",  # 18
    "..MMMLLSSMMO.bbwmmdkk.LHHHLLMMM.",  # 19
    "..MMMMSSSSOO.wwmmdkk.LLLMMMSSMMM",  # 20  Diagonal bark plate seam on upper limb
    "..MMSSMMSOO..bbwwdk..LLLMMMSSMMO",  # 21
    "..OOSSOOOO...bbwwdk...MMMLLSSSOO",  # 22
    "...OOddkk...wwbbwdk...MMMMSSSSOO",  # 23  Left diagonal Y-arm emerges under left rosette
    "....wwdddkk.wbbwmdk...MMSSMMSSOO",  # 24
    "....bbwwddk.bbwwmdk...OOSSOOOO..",  # 25  Upper Y-fork: left diagonal arm meets main trunk
    ".....bbwwmmwbbwmmdk....OOddkk...",  # 26
    ".....wwbbwwwbwmmddk...wwmmddkk..",  # 27  Right diagonal crooked arm descends from right crown
    "......mmwwmmmwmddkk..wwbbmmddk..",  # 28
    ".......kkddddmmddkk.wwbbwmmddk..",  # 29  Diagonal bark fissure + right arm top lit ridge
    ".........kkkbbwmmdkwwbbwwmddkk..",  # 30  Lower Y-fork: right arm joins S-curved trunk
    "...........wbbwwmddmmwwmmddkk...",  # 31
    "...........wbbwwmmddddddddkk....",  # 32
    "...........mwwbbwwmmddkkkkk.....",  # 33  Trunk twists down-right with diagonal bark plate
    "...........mmwwbbwwmddk.........",  # 34
    "............mmwwbbwmddk.........",  # 35
    "............wmmwbbwmmdk.........",  # 36
    "...........wwmmwbbwmmddk........",  # 37  Root buttresses begin flaring onto 3/4 rocks
    "...........wwmmbbwwmmddk........",  # 38
    "........rrrrwwmbbwwmmddkk.......",  # 39  Left 3/4 desert boulder top lit plane
    ".......rrRRRRwmbbwmmdddkk.......",  # 40  1px bevel highlight lip R + central root flare
    "......rrRRRrrsmmwwmmddkrrrrs....",  # 41  Right lower 3/4 stone slab top plane
    "......gggggsssmmmmdddkkRRrrsx...",  # 42  Vertical front rock faces + right 1px bevel lip
    "......gggssssxxddddkkkkgggssx...",  # 43
    "......xxxxxxxxxkkkkkkkkxxxxxx...",  # 44  Crisp dark rock & root sel-out base
    ".....________________________...",  # 45  2px grounded opaque contact shadow
    ".......____________________.....",  # 46
    "................................",  # 47
]


def audit_clusters(grid: list[str]) -> list[tuple[str, int, int]]:
    """Find any 4-connected single-pixel islands (size == 1) so zero 1px noise exists."""
    h = len(grid)
    w = len(grid[0])
    seen = [[False] * w for _ in range(h)]
    singles = []
    for y in range(h):
        for x in range(w):
            ch = grid[y][x]
            if ch == "." or seen[y][x]:
                continue
            q = deque([(x, y)])
            seen[y][x] = True
            comp = []
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and grid[ny][nx] == ch:
                        seen[ny][nx] = True
                        q.append((nx, ny))
            if len(comp) == 1:
                singles.append((ch, comp[0][0], comp[0][1]))
    return singles


def main() -> None:
    assert len(GRID) == 48, f"Expected 48 rows, got {len(GRID)}"
    for idx, row in enumerate(GRID):
        assert len(row) == 32, f"Row {idx} length {len(row)} != 32"

    singles = audit_clusters(GRID)
    if singles:
        print(f"[AUDIT] Found {len(singles)} 4-connected 1px islands: {singles}")
    else:
        print("[AUDIT] ZERO 4-connected 1px islands across entire sprite!")

    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        for x, ch in enumerate(row):
            px[x, y] = PALETTE[ch]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH)
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
