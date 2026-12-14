#!/usr/bin/env python3
"""wf03_b32 generator — wild_frontier living forest ecosystem (4 sprites, v5 + Derek Yu v3.1)."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
HARNESS_ROOT = REPO_ROOT / "harness/object-gen-v2"
sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes/fable-city.json"
OUT_DIR = (
    REPO_ROOT
    / "tiledata/world-objects/wild_frontier/wf03_hyrule_living_forest_ecosystem/wf03_b32/pieces"
)


def tuft(c: MaterialCanvas, x: int, y: int, rows: list[tuple[int, int, str, int]]) -> None:
    """Paint a crisp stepped multi-row pixel cluster: list of (dx, width, mat, tone)."""
    for dy, (dx, w, mat, tone) in enumerate(rows):
        c.HL(x + dx, y + dy, w, mat, tone)


def cairn_stone(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    mat: str,
    tones: tuple[int, int, int, int, int],
) -> None:
    """Sculpt a chunky 3/4 rounded trail stone (hi, mid, fr, sh, dk) with 40% top plane & sel-out."""
    hi, mid, fr, sh, dk = tones
    hi_cap = min(hi + 1, c.ramp_len(mat) - 1)
    for ty in range(top_h):
        ins = 1 if (ty == 0 and w >= 5) else 0
        rw, rx = w - ins * 2, x + ins
        c.HL(rx, y + ty, rw, mat, mid if ty == 0 else hi)
        if rw >= 3:
            c.HL(rx, y + ty, max(2, rw // 2), mat, hi if ty == 0 else hi_cap)
            c.P(rx + rw - 1, y + ty, mat, max(1, mid - 1))
    fy0 = y + top_h
    for fy in range(front_h):
        ins = 1 if (fy == front_h - 1 and w >= 6) else 0
        rw, rx = w - ins * 2, x + ins
        for dx in range(rw):
            frac = dx / max(1, rw - 1)
            t = fr + 1 if frac < 0.34 else fr if frac < 0.72 else sh
            if fy == front_h - 1:
                t = sh if frac < 0.45 else dk
            c.P(rx + dx, fy0 + fy, mat, t)


def build_traveler_cairn(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-ruin-traveler-cairn (16x32): Balanced stack of 5 3/4 mossy stones."""
    c = MaterialCanvas(16, 32, ramps)
    # 1. Broad anchor slab (y=22..28) + mossy left shoulder + trail pebble
    cairn_stone(c, 2, 22, 12, 3, 4, "stone", (5, 4, 2, 1, 0))
    c.R(4, 23, 3, 2, "stone", 5)
    c.R(9, 25, 3, 2, "stone", 1)
    tuft(c, 2, 22, [(1, 3, "moss", 4), (0, 4, "moss", 3), (1, 3, "moss", 2)])
    tuft(c, 1, 27, [(0, 2, "moss", 4), (0, 3, "moss", 3)])
    tuft(c, 12, 26, [(0, 2, "flagstone", 4), (0, 3, "flagstone", 3), (0, 3, "flagstone", 1)])
    # 2. Second staggered flagstone slab (y=17..22)
    c.HL(3, 22, 10, "stone", 0)
    cairn_stone(c, 3, 17, 10, 3, 2, "flagstone", (4, 3, 2, 1, 0))
    c.HL(4, 18, 4, "flagstone", 5)
    tuft(c, 9, 18, [(0, 3, "moss", 4), (0, 3, "moss", 2)])
    # 3. Third mossy granite stone shifted slightly right (y=12..17)
    c.HL(4, 17, 8, "flagstone", 0)
    cairn_stone(c, 4, 12, 9, 3, 2, "stone", (5, 4, 3, 1, 0))
    c.HL(5, 13, 3, "stone", 6)
    tuft(c, 4, 13, [(0, 2, "moss", 5), (0, 3, "moss", 3), (1, 2, "moss", 1)])
    # 4. Fourth flat river stone shifted left (y=8..12)
    c.HL(4, 12, 7, "stone", 0)
    cairn_stone(c, 4, 8, 7, 2, 2, "flagstone", (4, 3, 2, 1, 0))
    c.HL(5, 8, 3, "flagstone", 5)
    # 5. Fifth sunlit capstone pebble (y=4..8, sel-out top-left stays bright!)
    c.HL(5, 8, 5, "flagstone", 0)
    cairn_stone(c, 5, 4, 5, 2, 2, "stone", (6, 5, 3, 2, 1))
    c.P(6, 4, "stone", 6)
    c.foot_shadow(2, 29, 13, h=2, mat="ink", t=0)
    return c


def canopy_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    tones: tuple[int, int, int, int],
    *,
    sun: bool = False,
    moss_kiss: bool = False,
) -> None:
    """Sculpt one stepped 3/4 Keyaki-style leaf cluster out of 3x2 tuft bricks (NO radial rings)."""
    hi_t, mid_t, sh_t, dk_t = tones
    offs = (-1, 0, 1, 1, 0, -1, 1, 0)
    for dy in range(-ry, ry + 1):
        ny = dy / max(1.0, float(ry))
        span = int(round(rx * max(0.30, (1.0 - ny * ny * 0.82) ** 0.5)))
        nl = offs[(dy + ry) % 8] if abs(dy) < ry else 0
        nr = offs[(dy + ry + 3) % 8] if abs(dy) < ry else 0
        x0, x1 = cx - span + max(0, nl), cx + span - max(0, nr)
        for px in range(x0, x1 + 1):
            nx = (px - cx) / max(1.0, float(rx))
            bx, by = (px - x0) // 3, (dy + ry) // 2
            lit = (-nx * 0.55 - ny * 0.75) + (((bx * 3 + by * 5) % 3) - 1) * 0.16
            if dy >= ry - 1 or (px >= x1 - 1 and dy >= 1):
                mat, t = "foliage", dk_t
            elif dy <= -ry + 1 and nx <= 0.25 and sun:
                mat = "moss" if (moss_kiss and bx % 2 == 0) else "foliage"
                t = 5 if mat == "moss" else hi_t
            elif lit > 0.36:
                mat = "moss" if (moss_kiss and dy < -1 and bx % 2 == 1) else "foliage"
                t = 4 if mat == "moss" else hi_t
            elif lit > -0.06:
                mat, t = "foliage", mid_t
            elif lit > -0.42:
                mat, t = "foliage", sh_t
            else:
                mat, t = "foliage", dk_t
            c.P(px, cy + dy, mat, t)
    if rx >= 5 and ry >= 4:
        c.R(cx - rx // 2, cy - ry // 2, 3, 2, "foliage", hi_t)
        c.HL(cx - rx // 2, cy - ry // 2 + 2, 3, "foliage", sh_t)
        c.R(cx + 1, cy - 1, 3, 2, "foliage", mid_t)
        c.HL(cx + 1, cy + 1, 3, "foliage", dk_t)


def build_honey_tree(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fauna-honey-tree (48x64): 3/4 leafy oak + golden ribbed beehive on lower bough."""
    c = MaterialCanvas(48, 64, ramps)
    # 1. Gnarled 3/4 oak trunk (waisted mid-trunk, solid grounded buttress roots, zero base holes)
    for y in range(32, 60):
        waist = 1 if 41 <= y <= 48 else 0
        flare = max(0, (y - 51) * 3 // 4)
        x0, x1 = 19 + waist - flare, 26 - waist + flare
        for x in range(x0, x1 + 1):
            frac = (x - x0) / max(1, x1 - x0)
            ridge = (x + (y // 4)) % 4
            if y < 37 or y == 59:
                mat, t = "darkwood", (1 if frac < 0.45 else 0)
            elif frac < 0.26:
                mat, t = "wood", (5 if 40 <= y <= 55 else 4)
            elif frac < 0.58:
                mat, t = "wood", (4 if ridge in (0, 1) else 3)
            elif frac < 0.82:
                mat, t = "wood", (2 if ridge != 3 else 1)
            else:
                mat, t = "darkwood", 1
            c.P(x, y, mat, t)
    # Sculpted overlapping 3-4px root ridges & mossy root pads
    tuft(c, 12, 57, [(1, 4, "wood", 4), (0, 5, "wood", 3), (0, 5, "darkwood", 1)])
    tuft(c, 28, 57, [(0, 4, "wood", 2), (1, 5, "darkwood", 1), (1, 5, "darkwood", 0)])
    tuft(c, 15, 54, [(0, 3, "moss", 4), (0, 4, "moss", 3), (1, 3, "moss", 2)])
    c.R(23, 55, 3, 2, "moss", 2)

    # 2. Chunky 4px lower-right bough holding beehive
    tuft(c, 25, 34, [(0, 13, "wood", 4), (1, 14, "wood", 3), (2, 14, "wood", 2), (3, 12, "darkwood", 1)])
    c.HL(29, 34, 8, "wood", 5)

    # 3. Multi-lobed 3D oak canopy (9 overlapping stepped Keyaki-style tuft clusters)
    for lx, ly, rx, ry, tones, sun, mk in (
        (12, 28, 8, 6, (4, 3, 1, 0), False, False),
        (35, 27, 9, 6, (3, 2, 1, 0), False, False),
        (23, 30, 10, 6, (3, 2, 1, 0), False, False),
        (11, 19, 8, 6, (5, 4, 2, 1), True, False),
        (34, 18, 9, 6, (4, 3, 2, 0), False, False),
        (23, 22, 10, 6, (5, 3, 2, 1), False, False),
        (17, 12, 9, 6, (6, 4, 2, 1), True, True),
        (28, 12, 8, 5, (5, 4, 2, 1), True, False),
        (22, 8, 7, 5, (6, 5, 3, 1), True, True),
    ):
        canopy_lobe(c, lx, ly, rx, ry, tones, sun=sun, moss_kiss=mk)
    c.HL(14, 17, 5, "foliage", 1)
    c.HL(24, 17, 6, "foliage", 1)
    c.HL(18, 26, 7, "foliage", 0)
    c.R(14, 9, 3, 2, "foliage", 6)
    c.R(19, 5, 4, 2, "foliage", 6)

    # 4. Plump Golden Ribbed Beehive (x=31..41, y=37..51) + 2px hanger & honey drip
    c.R(35, 37, 2, 3, "darkwood", 3)
    c.VL(35, 37, 3, "wood", 4)
    for idx, (ry, rx0, rw) in enumerate(((39, 33, 7), (42, 31, 11), (45, 31, 11), (48, 33, 7))):
        for dy in range(3):
            for dx in range(rw):
                frac = dx / max(1, rw - 1)
                if dy == 2:
                    mat, t = "orange", ((2 if frac < 0.55 else 1) if idx < 3 else (1 if frac < 0.5 else 0))
                elif frac < 0.28:
                    mat, t = "yellow", (5 if (dy == 0 and idx <= 1) else 4)
                elif frac < 0.62:
                    mat, t = ("yellow", 4) if dy == 0 else ("orange", 4)
                elif frac < 0.85:
                    mat, t = "orange", (3 if dy == 0 else 2)
                else:
                    mat, t = "orange", (1 if idx >= 2 else 2)
                c.P(rx0 + dx, ry + dy, mat, t)
    c.HL(35, 51, 3, "orange", 1)
    c.R(33, 47, 2, 3, "yellow", 5)
    c.P(33, 50, "yellow", 4)
    c.R(35, 45, 2, 2, "ink", 0)
    c.HL(34, 47, 3, "yellow", 5)
    c.foot_shadow(11, 60, 25, h=2, mat="ink", t=0)
    return c


def build_bird_nest_stump(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fauna-bird-nest-stump (32x32): 3/4 mossy fork stump + twig nest + 3 blue eggs."""
    c = MaterialCanvas(32, 32, ramps)
    # 1. Organic curved 3/4 Y-fork stump (tapered rounded bark horns cradling nest, flared base)
    for y in range(8, 28):
        top_taper = max(0, 12 - y)
        flare = max(0, (y - 20) * 2 // 3)
        x0, x1 = 5 + (top_taper // 2) - flare, 26 - (top_taper // 2) + flare
        for x in range(x0, x1 + 1):
            if y < 12 and (10 - (11 - y)) < x < (21 + (11 - y)):
                continue
            frac = (x - x0) / max(1, x1 - x0)
            ridge = (x + (y // 3)) % 5
            if y == 27:
                mat, t = "darkwood", (1 if frac < 0.4 else 0)
            elif frac < 0.24:
                mat, t = "wood", (5 if y < 22 else 4)
            elif frac < 0.56:
                mat, t = "wood", (4 if ridge in (0, 1) else 3)
            elif frac < 0.82:
                mat, t = "wood", (2 if ridge != 4 else 1)
            else:
                mat, t = "darkwood", (1 if y < 25 else 0)
            c.P(x, y, mat, t)
    # Rounded 3/4 cut-wood bevels on the left & right stump fork tips
    tuft(c, 6, 8, [(1, 3, "cedar", 6), (0, 4, "cedar", 5)])
    tuft(c, 21, 8, [(1, 3, "cedar", 5), (0, 5, "cedar", 4)])
    # Chunky 3-4px root toes & stepped moss pads draping left bark & lower right root
    tuft(c, 2, 25, [(1, 4, "wood", 4), (0, 5, "wood", 3), (0, 4, "darkwood", 1)])
    tuft(c, 25, 25, [(0, 4, "wood", 2), (1, 4, "darkwood", 1), (1, 4, "darkwood", 0)])
    tuft(c, 4, 15, [(1, 4, "moss", 5), (0, 5, "moss", 4), (0, 6, "moss", 3), (1, 5, "foliage", 3), (2, 3, "foliage", 2)])
    tuft(c, 21, 20, [(0, 4, "moss", 3), (0, 5, "moss", 2), (1, 4, "foliage", 1)])

    # 2. Woven 3/4 Twig Nest Bowl (x=7..24, y=8..19) showing 40% top opening & inner soffit wall
    for y in range(8, 20):
        ny = (y - 13.5) / 5.5
        for x in range(7, 25):
            nx = (x - 15.5) / 9.0
            if nx * nx + ny * ny > 1.05:
                continue
            if ((x - 15.5) / 6.2) ** 2 + ((y - 13.2) / 3.4) ** 2 < 1.0:
                c.P(x, y, "wood" if y <= 11 else "soil" if y <= 13 else "straw", 1 if x < 16 or y > 13 else 2)
            else:
                wv = ((x // 3) + (y // 2)) % 3
                if y <= 11 and x <= 18:
                    c.P(x, y, "straw" if wv != 0 else "cedar", 5 if (y <= 9 and x <= 14) else 4)
                elif y >= 17:
                    c.P(x, y, "wood" if x > 16 else "cedar", 1 if (y == 19 or x > 19) else 2)
                elif x >= 21:
                    c.P(x, y, "cedar", 2 if wv else 1)
                else:
                    c.P(x, y, "straw" if wv == 1 else "cedar", 3 if x < 16 else 2)
    c.HL(9, 20, 13, "darkwood", 1)
    c.HL(6, 13, 2, "straw", 4)
    c.HL(24, 13, 2, "cedar", 2)

    # 3. Three Distinct Plump Speckled Blue Bird Eggs (separated by 1px dark nest crease!)
    for ex, ey in ((10, 10), (17, 10), (13, 12)):
        c.HL(ex, ey + 4, 4, "soil", 0)  # nest pocket shadow separating overlapping eggs
        c.R(ex + 1, ey, 2, 4, "glass", 5)
        c.R(ex, ey + 1, 4, 2, "glass", 4)
        c.P(ex + 1, ey, "glass", 6)
        c.P(ex, ey + 1, "glass", 5)
        c.P(ex + 3, ey + 2, "glass", 2)
        c.P(ex + 2, ey + 3, "glass", 2)
        c.P(ex + 2, ey + 1, "teal", 2)

    c.foot_shadow(3, 28, 26, h=2, mat="ink", t=0)
    return c


def paint_nut(c: MaterialCanvas, x: int, y: int, kind: str) -> None:
    """Stamp a chunky 3x3 acorn or 4x3 glossy chestnut (zero 1px confetti)."""
    if kind == "acorn":
        c.HL(x, y, 3, "darkwood", 3)
        c.P(x, y, "wood", 4)
        c.HL(x, y + 1, 3, "cedar", 5)
        c.P(x + 2, y + 1, "cedar", 3)
        c.HL(x + 1, y + 2, 2, "cedar", 3)
        c.P(x + 2, y + 2, "wood", 1)
    else:
        c.HL(x + 1, y, 2, "rooftile", 4)
        c.P(x + 1, y, "rooftile", 5)
        c.HL(x, y + 1, 4, "rooftile", 3)
        c.P(x, y + 1, "rooftile", 4)
        c.P(x + 3, y + 1, "brick", 1)
        c.HL(x + 1, y + 2, 2, "cream", 4)
        c.P(x + 3, y + 2, "darkwood", 1)


def build_boar_wallow(ramps: PaletteRamps) -> MaterialCanvas:
    """wf-w03-fauna-boar-wallow (32x32): 3/4 mossy hollowed trough log heaped with acorns & chestnuts."""
    c = MaterialCanvas(32, 32, ramps)
    # 1. Solid 3/4 hollowed oak log body (x=5..28, y=10..26 — watertight seam to both end-caps!)
    c.F(6, 10, 22, 3, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "wood", 4 if ly < 2 else 3, s=7, scale=3))
    c.HL(7, 10, 18, "wood", 5)
    c.R(6, 12, 22, 6, "darkwood", 1)
    c.HL(6, 12, 21, "darkwood", 0)
    c.R(6, 13, 3, 5, "wood", 1)

    # Staggered front carved wood lip (y=18) + rounded front bark cylinder (y=19..26)
    c.HL(6, 18, 21, "cedar", 5)
    c.HL(19, 18, 8, "cedar", 4)
    for y in range(19, 27):
        for x in range(5, 29):
            if y == 26 and (x < 7 or x > 26):
                continue
            plate = ((x // 4) + y) % 3
            if y == 19:
                mat, t = "wood", (3 if x < 22 else 2)
            elif y <= 21:
                mat, t = "wood", (4 if (plate == 0 and x < 20) else 3)
            elif y <= 23:
                mat, t = "wood", (2 if plate != 2 else 1)
            elif y == 24:
                mat, t = "darkwood", (2 if x < 18 else 1)
            else:
                mat, t = "darkwood", (1 if (y == 25 and x < 15) else 0)
            c.P(x, y, mat, t)

    # 2. Visible 3/4 Cut Heartwood Left End-Cap (x=2..7, y=11..25) with carved U-trough notch
    for y in range(11, 26):
        for x in range(2, 8):
            dx, dy = (x - 4.8) / 3.0, (y - 18.2) / 7.0
            if dx * dx + dy * dy > 1.05:
                continue
            if y <= 16 and 4 <= x <= 6:
                if y >= 15:
                    c.P(x, y, "cedar", 3)
                continue
            if x == 2 or (y <= 12 and x <= 4):
                c.P(x, y, "wood", 4)
            elif y >= 24:
                c.P(x, y, "darkwood", 1)
            else:
                ring = int(round((dx * dx + dy * dy) * 3))
                c.P(x, y, "cedar", 5 if ring % 2 == 0 else 4)
    # Shaded rounded right log butt end (x=27..29, y=11..25)
    c.R(27, 11, 2, 14, "wood", 2)
    c.R(28, 13, 2, 11, "darkwood", 1)

    # 3. Organic Mounded Heap of Chunky Acorns & Glossy Chestnuts peaking in center of trough
    for nx, ny, kind in (
        (8, 12, "chestnut"),
        (12, 10, "acorn"),
        (15, 9, "chestnut"),
        (19, 10, "acorn"),
        (22, 12, "chestnut"),
        (7, 15, "acorn"),
        (10, 14, "chestnut"),
        (14, 13, "acorn"),
        (17, 14, "chestnut"),
        (21, 14, "acorn"),
        (24, 15, "acorn"),
    ):
        paint_nut(c, nx, ny, kind)

    # 4. Lush Stepped Moss Cushions draping log rims, damp belly & spilled forest nuts
    tuft(c, 7, 9, [(1, 4, "moss", 5), (0, 5, "moss", 4), (1, 3, "moss", 3)])
    tuft(c, 22, 17, [(1, 5, "moss", 4), (0, 6, "moss", 3), (0, 6, "foliage", 3), (1, 5, "foliage", 2), (2, 4, "foliage", 1)])
    tuft(c, 9, 21, [(0, 4, "moss", 4), (0, 5, "moss", 3), (1, 4, "moss", 2)])
    paint_nut(c, 7, 26, "acorn")
    paint_nut(c, 19, 26, "chestnut")
    c.foot_shadow(3, 27, 26, h=2, mat="ink", t=0)
    return c


TARGETS = {
    "wf-w03-ruin-traveler-cairn": build_traveler_cairn,
    "wf-w03-fauna-honey-tree": build_honey_tree,
    "wf-w03-fauna-bird-nest-stump": build_bird_nest_stump,
    "wf-w03-fauna-boar-wallow": build_boar_wallow,
}


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for sprite_id, builder in TARGETS.items():
        canvas = builder(ramps)
        canvas.save(OUT_DIR / f"{sprite_id}.png")


if __name__ == "__main__":
    main()
