#!/usr/bin/env python3
"""Generate 6 structural `lower` modular parts for `de-bazaar2-*` (Desert/Arabian Silk Bazaar Stall Kit).

Parts generated (locked palette `desert_east/palette.json`, pv=0, av=0, pure_black=0):
  1. parts/de-bazaar2-roof-l.png (16x16)
  2. parts/de-bazaar2-roof-m.png (16x16)
  3. parts/de-bazaar2-roof-r.png (16x16)
  4. parts/de-bazaar2-bay-l.png  (16x32)
  5. parts/de-bazaar2-bay-m.png  (16x32)
  6. parts/de-bazaar2-bay-r.png  (16x32)

Also composites `preview_a_4x.png` (4x3 tiles = 64x48 -> 256x192 @ 4x) over warm sandstone (110, 88, 66, 255)
and verifies zero horizontal/vertical seam mismatches (`alphaMismatches=0`, exact RGB seam continuity).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
sys.path.insert(0, str(REPO_ROOT / "harness" / "building-gen"))

from building_gen.gates import verify_part_role_rules  # noqa: E402
from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "chipsets" / "desert_east" / "palette.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/c68b3411-c74f-4228-9fc4-72252a106bff/"
    "scratch/wave2b_draw/de_bazaar2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_rgba(pal: LoadedPalette, hex_code: str) -> RGBA:
    s = hex_code.strip().lstrip("#")
    rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
    assert rgb in pal.allowed_rgb, f"Color #{s} {rgb} not in locked palette {pal.name}"
    assert rgb != (0, 0, 0), "Pure black #000000 is forbidden"
    return (rgb[0], rgb[1], rgb[2], 255)


def stripe_spec(x: int) -> tuple[str, int]:
    """Map tile column x (0..15) to 4px alternating Royal-Crimson & Golden-Amber woven silk stripes.

    Layout across 16px tile:
      x = 14, 15, 0, 1 -> Golden-Amber stripe (pos 0, 1, 2, 3)
      x = 2, 3, 4, 5   -> Crimson silk stripe (pos 0, 1, 2, 3)
      x = 6, 7, 8, 9   -> Golden-Amber stripe (pos 0, 1, 2, 3)
      x = 10, 11, 12,13-> Crimson silk stripe (pos 0, 1, 2, 3)

    Because pos=1 (x=15) and pos=2 (x=0) share slot=1 at every row,
    roof-l[:,15] == roof-m[:,0] == roof-m[:,15] == roof-r[:,0] with 0 RGB diff,
    and an assembled 4-tile stall [L, M, M, R] forms 15 symmetric 4px silk stripes
    (8 Crimson, 7 Gold, Crimson on both outer flanks) framed by vertical cedar & brass side rafters.
    """
    shifted = (x + 2) % 8
    if shifted < 4:
        return ("gold", shifted)
    return ("crimson", shifted - 4)


def canopy_pixel(pal: LoadedPalette, x: int, y: int, *, shade_step: int = 0) -> RGBA:
    """Return RGBA for one pixel of the repeating striped silk bazaar canopy + cedar ridge + tasseled valance."""
    C = lambda h: hex_rgba(pal, h)  # noqa: E731

    if y in (0, 1):
        return TRANSPARENT

    kind, pos = stripe_spec(x)
    # Collapse pos 1 & 2 into slot=1 so col[15] and col[0] match pixel-for-pixel
    slot = 0 if pos == 0 else (3 if pos == 3 else 1)

    # y=2..3: Carved oiled cedar ridge pole with gleaming brass tie-rings at stripe seams (slot == 3)
    if y == 2:
        if shade_step > 0:
            cols = {0: "#8d5031", 1: "#753325", 3: "#5b1b1a"}
        else:
            cols = {0: "#ac5c34", 1: "#8d5031", 3: "#753325"}
        return C(cols[slot])
    if y == 3:
        if shade_step > 0:
            cols = {0: "#9f5539", 1: "#8d5031", 3: "#d4962a"}
        else:
            cols = {0: "#bb7751", 1: "#ac5c34", 3: "#f2b71d"}
        return C(cols[slot])

    # y=4..12: Sloped 3/4 ribbed woven silk awning (NW sunlight + upper silk specular sheen + front bar fold)
    if kind == "crimson":
        rows_crimson: dict[int, tuple[str, str, str]] = {
            4: ("#991c27", "#78191e", "#5b1b1a"),   # tucked under cedar ridge pole
            5: ("#d45e51", "#b9293f", "#78191e"),   # upper sunlit silk pitch
            6: ("#de8f92", "#d35460", "#991c27"),   # upper taut silk sheen highlight
            7: ("#d35460", "#b9293f", "#78191e"),   # upper-mid crimson silk slope
            8: ("#bf3128", "#991c27", "#711228"),   # mid woven brocade body
            9: ("#b9293f", "#991c27", "#711228"),   # lower-mid slope
            10: ("#991c27", "#78191e", "#5b1b1a"),  # soft catenary dip behind front eave rod
            11: ("#d45e51", "#bf3128", "#892c2a"),  # sunlit front eave rod turn
            12: ("#711228", "#5b1b1a", "#411119"),  # sharp eave fold crease above valance
        }
        sh_crimson: dict[int, tuple[str, str, str]] = {
            4: ("#78191e", "#5b1b1a", "#411119"),
            5: ("#b9293f", "#991c27", "#711228"),
            6: ("#d35460", "#b9293f", "#78191e"),
            7: ("#b9293f", "#991c27", "#711228"),
            8: ("#991c27", "#78191e", "#5b1b1a"),
            9: ("#991c27", "#78191e", "#5b1b1a"),
            10: ("#78191e", "#5b1b1a", "#411119"),
            11: ("#b9293f", "#991c27", "#711228"),
            12: ("#5b1b1a", "#411119", "#401219"),
        }
        if 4 <= y <= 12:
            trio = sh_crimson[y] if shade_step > 0 else rows_crimson[y]
            return C(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))

        # y=13..15: Scalloped crimson valance edged with gold braid & hanging gold silk tassel drops
        if y == 13:
            trio = ("#991c27", "#78191e", "#5b1b1a") if shade_step > 0 else ("#b9293f", "#991c27", "#711228")
            return C(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))
        if y == 14:
            if slot == 1:
                return C("#991c27" if shade_step > 0 else "#b9293f")
            # Gold-braid scallop border curving up into notch
            if slot == 0:
                return C("#c9912c" if shade_step > 0 else "#dba338")
            return C("#823014" if shade_step > 0 else "#a15a1f")
        if y == 15:
            # Gleaming hanging gold silk tassel tip on center 2px; deep canopy under-shadow in outer 1px notches
            if slot == 1:
                return C("#dba338" if shade_step > 0 else "#f2ca61")
            return C("#221835")

    else:
        rows_gold: dict[int, tuple[str, str, str]] = {
            4: ("#c9912c", "#bc681e", "#823014"),
            5: ("#f2ca61", "#e79a26", "#a15a1f"),
            6: ("#f5dea2", "#f2ca61", "#bc681e"),   # upper taut gold silk specular sheen
            7: ("#f2ca61", "#dba338", "#ac5d1e"),
            8: ("#f2b71d", "#d4962a", "#a15a1f"),
            9: ("#e79a26", "#c9912c", "#a15a1f"),
            10: ("#d4962a", "#bc681e", "#823014"),
            11: ("#f5dea2", "#f2b71d", "#bc681e"),  # crisp front eave rod highlight
            12: ("#ac5d1e", "#823014", "#5b1b1a"),  # sharp eave fold crease above valance
        }
        sh_gold: dict[int, tuple[str, str, str]] = {
            4: ("#bc681e", "#a15a1f", "#772f14"),
            5: ("#dba338", "#c9912c", "#823014"),
            6: ("#f2ca61", "#dba338", "#a15a1f"),
            7: ("#dba338", "#c9912c", "#823014"),
            8: ("#d4962a", "#bc681e", "#823014"),
            9: ("#c9912c", "#ac5d1e", "#772f14"),
            10: ("#bc681e", "#a15a1f", "#772f14"),
            11: ("#f2ca61", "#d4962a", "#a15a1f"),
            12: ("#823014", "#772f14", "#491214"),
        }
        if 4 <= y <= 12:
            trio = sh_gold[y] if shade_step > 0 else rows_gold[y]
            return C(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))

        if y == 13:
            trio = ("#d4962a", "#bc681e", "#823014") if shade_step > 0 else ("#f2b71d", "#d4962a", "#a15a1f")
            return C(trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2]))
        if y == 14:
            if slot == 1:
                return C("#c9912c" if shade_step > 0 else "#e79a26")
            if slot == 0:
                return C("#892c2a" if shade_step > 0 else "#991c27")
            return C("#5b1b1a" if shade_step > 0 else "#711228")
        if y == 15:
            if slot == 1:
                return C("#c9912c" if shade_step > 0 else "#f2b71d")
            return C("#221835")

    return TRANSPARENT


def make_roof_mid(pal: LoadedPalette) -> Image.Image:
    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        for x in range(16):
            arr[y, x] = canopy_pixel(pal, x, y, shade_step=0)
    return Image.fromarray(arr, mode="RGBA")


def make_roof_left(pal: LoadedPalette) -> Image.Image:
    C = lambda h: hex_rgba(pal, h)  # noqa: E731
    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        arr[y, 0] = TRANSPARENT
        for x in range(2, 16):
            arr[y, x] = canopy_pixel(pal, x, y, shade_step=0)

    # Strictly vertical left outer cedar eave rafter & gilded brass ridge finial at x=1 (ZERO diagonal slant)
    arr[2, 1] = C("#d4962a")
    arr[3, 1] = C("#f2ca61")
    arr[2, 2] = C("#c9912c")
    arr[3, 2] = C("#f2b71d")  # brass finial collar wrapping left ridge end
    for y in range(4, 11):
        arr[y, 1] = C("#8d5031" if y in (4, 10) else "#ac5c34")
    arr[6, 1] = C("#bb7751")   # NW sunlit cedar highlight
    arr[7, 1] = C("#f2b71d")   # decorative brass side stud
    arr[11, 1] = C("#f2ca61")  # front eave rod brass end-cap
    arr[12, 1] = C("#753325")
    arr[13, 1] = C("#8d5031")
    arr[14, 1] = C("#d4962a")  # corner gold braid knot
    arr[15, 1] = C("#221835")  # deep under-eave corner shadow meeting bay-l pillar top
    return Image.fromarray(arr, mode="RGBA")


def make_roof_right(pal: LoadedPalette) -> Image.Image:
    C = lambda h: hex_rgba(pal, h)  # noqa: E731
    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        for x in range(0, 14):
            # Right-side SE shade roll-off on rightmost crimson stripe (x=10..13); x=0..9 matches roof-m exactly
            shade = 1 if x >= 10 else 0
            arr[y, x] = canopy_pixel(pal, x, y, shade_step=shade)
        arr[y, 15] = TRANSPARENT

    # Strictly vertical SE-shaded right outer cedar eave rafter & brass ridge finial at x=14 (ZERO diagonal slant)
    arr[2, 14] = C("#a15a1f")
    arr[3, 14] = C("#d4962a")
    arr[2, 13] = C("#a15a1f")
    arr[3, 13] = C("#c9912c")
    for y in range(4, 11):
        arr[y, 14] = C("#5b1b1a" if y in (4, 10) else "#753325")
    arr[6, 14] = C("#8d5031")
    arr[7, 14] = C("#c9912c")   # shaded brass side stud
    arr[11, 14] = C("#d4962a")  # shaded front eave brass end-cap
    arr[12, 14] = C("#491214")
    arr[13, 14] = C("#5b1b1a")
    arr[14, 14] = C("#a15a1f")
    arr[15, 14] = C("#221835")
    return Image.fromarray(arr, mode="RGBA")


# 12x6 glazed turquoise, lapis & gold mosaic field for bay-m (x=2..13, y=21..26)
MOSAIC_MID_12X6: tuple[tuple[str, ...], ...] = (
    ("B1", "T2", "T3", "B0", "B2", "T4", "T3", "B1", "B0", "T2", "T1", "B0"),
    ("T2", "T4", "G2", "B2", "T4", "G3", "G2", "T3", "B1", "G1", "T2", "T1"),
    ("T3", "G3", "T4", "T4", "G3", "R1", "R2", "G2", "T3", "T3", "G2", "T2"),
    ("T2", "G2", "T3", "T3", "G2", "R2", "R0", "G1", "T2", "T2", "G1", "T1"),
    ("B1", "T2", "G1", "B1", "T3", "G2", "G1", "T2", "B0", "G0", "T1", "B0"),
    ("B0", "T1", "T2", "B0", "B1", "T2", "T1", "B0", "B0", "T1", "T0", "B0"),
)

# 9x6 glazed turquoise, lapis & gold mosaic field for bay-l (x=5..13) & bay-r (x=2..10)
MOSAIC_SIDE_9X6: tuple[tuple[str, ...], ...] = (
    ("B1", "T2", "B0", "B2", "T4", "B1", "B0", "T2", "B0"),
    ("T2", "G2", "B2", "T4", "G3", "T3", "B1", "G1", "T1"),
    ("T3", "T4", "T4", "G3", "R1", "G2", "T3", "T2", "T2"),
    ("T2", "T3", "T3", "G2", "R0", "G1", "T2", "T1", "T1"),
    ("T1", "G1", "B1", "T3", "G1", "T2", "B0", "G0", "T0"),
    ("B0", "T1", "B0", "B1", "T2", "B0", "B0", "T0", "B0"),
)

MOSAIC_TOKENS: dict[str, str] = {
    "T4": "#49d1b8",  # sunlit glazed turquoise ceramic
    "T3": "#39ceb6",  # vibrant turquoise tile
    "T2": "#229c96",  # mid Persian turquoise tile
    "T1": "#197d81",  # shaded turquoise tile
    "T0": "#105660",  # deep teal tile shadow
    "B2": "#2b5390",  # sunlit lapis lazuli tile
    "B1": "#204077",  # mid lapis lazuli tile
    "B0": "#172e5e",  # deep lapis lazuli tile
    "G3": "#f2ca61",  # bright gold tessera
    "G2": "#f2b71d",  # pure bazaar gold tessera
    "G1": "#d4962a",  # burnished gold tessera
    "G0": "#a15a1f",  # bronze-gold shadow tessera
    "R1": "#b9293f",  # sunlit ruby-crimson jewel heart
    "R2": "#991c27",  # mid crimson jewel heart
    "R0": "#711228",  # deep ruby shadow
}


def draw_mosaic_cartouche(
    arr: np.ndarray,
    pal: LoadedPalette,
    x0: int,
    x1: int,
    grid: tuple[tuple[str, ...], ...],
) -> None:
    """Render a chamfered sandstone-and-teal framed mosaic cartouche spanning x0..x1 (inclusive), y=21..26."""
    C = lambda h: hex_rgba(pal, h)  # noqa: E731
    assert (x1 - x0 - 1) == len(grid[0]), "Inner mosaic width mismatch"

    # Left & right recessed border columns (x0, x1) with Moorish chamfered sandstone corner spandrels
    arr[21, x0] = C("#c6976f")
    arr[26, x0] = C("#ac7751")
    arr[21, x1] = C("#c6976f")
    arr[26, x1] = C("#8c5334")
    for ry in range(22, 26):
        arr[ry, x0] = C("#0a3b48")  # recessed shadow inside left cartouche lip
        arr[ry, x1] = C("#167478")  # NW light catching right inner ceramic lip

    for dy in range(6):
        y = 21 + dy
        for dx, tok in enumerate(grid[dy]):
            arr[y, x0 + 1 + dx] = C(MOSAIC_TOKENS[tok])


def draw_carpet_panel(
    arr: np.ndarray,
    pal: LoadedPalette,
    x0: int,
    x1: int,
) -> None:
    """Render a deep-shadowed woven kilim carpet backdrop panel spanning x0..x1 (inclusive), y=3..11.

    Kept strictly dark & low-contrast (max lum < 50) so upper merchandise/NPC overlays POP cleanly,
    while aligning each tapestry panel 1-to-1 with the mosaic cartouche below the counter.
    """
    C = lambda h: hex_rgba(pal, h)  # noqa: E731
    cx2 = x0 + x1  # 2 * center_x (integer, handles both even and odd widths cleanly)

    for x in range(x0, x1 + 1):
        # Top & bottom shadowed kilim border bands (y=3, y=11)
        is_tooth = ((x - x0) % 3 == 1)
        arr[3, x] = C("#491214" if is_tooth else "#30202e")
        arr[11, x] = C("#491214" if is_tooth else "#30202e")

        dx2 = abs(2 * x - cx2)  # 0,1 at center; steps by 2 per pixel
        for y in range(4, 11):
            dy2 = 2 * abs(y - 7)
            manhattan2 = dx2 + dy2
            if x in (x0, x1):
                col_hex = "#20162e" if y % 2 == 0 else "#221835"
            elif manhattan2 <= 1:
                col_hex = "#5b1b1a"  # muted dark maroon medallion heart
            elif manhattan2 <= 3:
                col_hex = "#172e5e"  # deep indigo woven ring
            elif manhattan2 <= 5:
                col_hex = "#411119"  # dark burgundy diamond contour
            elif ((x + y) % 2) == 0:
                col_hex = "#2d2041"
            else:
                col_hex = "#221835"
            arr[y, x] = C(col_hex)


def make_bay_mid(pal: LoadedPalette) -> Image.Image:
    C = lambda h: hex_rgba(pal, h)  # noqa: E731
    arr = np.zeros((32, 16, 4), dtype=np.uint8)

    for x in range(16):
        _, pos = stripe_spec(x)
        slot = 0 if pos == 0 else (3 if pos == 3 else 1)

        # y=0..1: Deep canopy under-shadow below scalloped gold-tassel valance
        arr[0, x] = C("#221835" if slot == 1 else "#20162e")
        arr[1, x] = C("#30202e" if slot == 1 else "#221835")

        # y=2..13: Deep shadowed woven-carpet interior backdrop (low-contrast dark alcove so upper overlays POP)
        arr[2, x] = C("#411119" if slot != 3 else "#20162e")
        # Vertical tapestry divider border at x=0 and x=15 (col[0] == col[15])
        for y in range(3, 12):
            arr[y, x] = C("#20162e" if y in (3, 7, 11) else "#30202e")
        arr[12, x] = C("#411119" if x in (0, 15) else "#5b1b1a")  # recessed dark cedar back rail
        arr[13, x] = C("#20162e")  # deep crease behind counter back rim

        # y=14..18: Warm sandstone & cedar flat counter top (y=14 back rim, y=15..17 sunlit top, y=18 bright front lip)
        arr[14, x] = C("#753325" if x == 8 else "#9f5539")
        if x == 5:
            arr[15, x] = C("#d1ad86")
        elif x in (2, 3, 10, 11):
            arr[15, x] = C("#ead5ab")
        else:
            arr[15, x] = C("#e4cb9c")

        arr[16, x] = C("#d1ad86" if x in (5, 11) else ("#f1e6d0" if x in (2, 7, 13) else "#ead5ab"))

        if x == 11:
            arr[17, x] = C("#d1ad86")
        elif x in (2, 3, 6, 7, 13):
            arr[17, x] = C("#f2ead9")
        else:
            arr[17, x] = C("#efd1a0")

        arr[18, x] = C("#ead5ab" if x == 11 else "#f7ecd9")  # bright sunlit sandstone bullnose front lip

        # y=19..28: Carved sandstone frame + turquoise/lapis/gold mosaic apron
        arr[19, x] = C("#5b1b1a" if x in (0, 15) else "#491214")  # crisp overhang shadow under front lip
        arr[20, x] = C("#e4cb9c" if x in (0, 15) else ("#c6976f" if x in (1, 14) else "#d1ad86"))
        arr[27, x] = C("#e4cb9c" if x in (0, 15) else ("#c6976f" if x in (1, 14) else "#d1ad86"))
        arr[28, x] = C("#8c5334" if x in (0, 15) else "#753325")

        # Carved sandstone & gold-stud divider pilaster halves at x=0 and x=15 (col[0] == col[15])
        if x in (0, 15):
            arr[21, x] = C("#d1ad86")
            arr[22, x] = C("#c6976f")
            arr[23, x] = C("#f2b71d")  # inlaid gold diamond stud top
            arr[24, x] = C("#d4962a")  # inlaid gold diamond stud bottom
            arr[25, x] = C("#c6976f")
            arr[26, x] = C("#ac7751")

        # y=29..31: Dressed sandstone plinth + ground contact drop shadow
        arr[29, x] = C("#bfa782" if x == 8 else ("#ead5ab" if x in (0, 2, 3, 9, 10, 15) else "#e4cb9c"))
        arr[30, x] = C("#8c5334" if x == 8 else "#bfa782")
        arr[31, x] = C("#201422")

    draw_carpet_panel(arr, pal, 1, 14)
    draw_mosaic_cartouche(arr, pal, 1, 14, MOSAIC_MID_12X6)
    return Image.fromarray(arr, mode="RGBA")


def make_bay_left(pal: LoadedPalette) -> Image.Image:
    C = lambda h: hex_rgba(pal, h)  # noqa: E731
    # Seed from bay_mid so x=15 matches bay-m[x=0] pixel-for-pixel across all y=0..31
    arr = np.asarray(make_bay_mid(pal)).copy()
    arr[:, 0] = TRANSPARENT
    draw_carpet_panel(arr, pal, 4, 14)

    # x=1..3, y=0..13: Carved cedar left pillar with brass ring collars & corbel bracket
    arr[0, 1], arr[0, 2], arr[0, 3] = C("#221835"), C("#491214"), C("#30202e")
    arr[1, 1], arr[1, 2], arr[1, 3] = C("#491214"), C("#753325"), C("#5b1b1a")
    for y in range(2, 14):
        arr[y, 1] = C("#5b1b1a")
        arr[y, 2] = C("#bb7751" if 5 <= y <= 9 else "#ac5c34")
        arr[y, 3] = C("#753325")

    # Carved waist groove at y=7 and gleaming brass ring collars at y=3 & y=11..12
    arr[3, 1], arr[3, 2], arr[3, 3] = C("#a15a1f"), C("#f2ca61"), C("#d4962a")
    arr[7, 2], arr[7, 3] = C("#8d5031"), C("#5b1b1a")
    arr[11, 1], arr[11, 2], arr[11, 3] = C("#a15a1f"), C("#f2b71d"), C("#c9912c")
    arr[12, 1], arr[12, 2], arr[12, 3] = C("#772f14"), C("#d4962a"), C("#a15a1f")

    # Carved Arabian cedar arch-corbel bracket (x=4..6, y=2..4) with brass stud
    arr[2, 4], arr[2, 5], arr[2, 6] = C("#8d5031"), C("#9f5539"), C("#753325")
    arr[3, 4], arr[3, 5] = C("#d4962a"), C("#753325")
    arr[4, 4] = C("#5b1b1a")

    # Counter left carved cedar end-molding at x=1 (y=14..18) + soft bevel at x=2
    arr[14, 1] = C("#5b1b1a")
    arr[15, 1], arr[15, 2] = C("#8d5031"), C("#d1ad86")
    arr[16, 1], arr[16, 2] = C("#9f5539"), C("#e4cb9c")
    arr[17, 1], arr[17, 2] = C("#ac5c34"), C("#efd1a0")
    arr[18, 1], arr[18, 2] = C("#c8925a"), C("#f1e6d0")

    # Lower carved cedar pillar shaft (x=1..3, y=19..28) with brass cuff rings at y=20 & y=27
    arr[19, 1], arr[19, 2], arr[19, 3] = C("#491214"), C("#5b1b1a"), C("#491214")
    arr[20, 1], arr[20, 2], arr[20, 3] = C("#a15a1f"), C("#f2b71d"), C("#c9912c")
    for y in range(21, 27):
        arr[y, 1] = C("#5b1b1a")
        arr[y, 2] = C("#bb7751" if y in (22, 23, 24) else "#ac5c34")
        arr[y, 3] = C("#753325")
    arr[27, 1], arr[27, 2], arr[27, 3] = C("#a15a1f"), C("#e79a26"), C("#bc681e")
    arr[28, 1], arr[28, 2], arr[28, 3] = C("#491214"), C("#753325"), C("#5b1b1a")

    # Sandstone frame & 11px mosaic cartouche spanning x=4..14 (leaving x=15 identical to bay-m[15])
    for x in range(4, 15):
        arr[19, x] = C("#491214")
        arr[20, x] = C("#c6976f" if x in (4, 14) else "#d1ad86")
        arr[27, x] = C("#c6976f" if x in (4, 14) else "#d1ad86")
        arr[28, x] = C("#753325")
    draw_mosaic_cartouche(arr, pal, 4, 14, MOSAIC_SIDE_9X6)

    # Stepped sandstone pillar plinth base (x=1..3, y=29..31)
    arr[29, 1], arr[29, 2], arr[29, 3] = C("#ac7751"), C("#f1e6d0"), C("#e4cb9c")
    arr[30, 1], arr[30, 2], arr[30, 3] = C("#814a39"), C("#c6976f"), C("#ac7751")
    arr[31, 1], arr[31, 2], arr[31, 3] = C("#201422"), C("#201422"), C("#201422")

    return Image.fromarray(arr, mode="RGBA")


def make_bay_right(pal: LoadedPalette) -> Image.Image:
    C = lambda h: hex_rgba(pal, h)  # noqa: E731
    # Seed from bay_mid so x=0 matches bay-m[x=15] pixel-for-pixel across all y=0..31
    arr = np.asarray(make_bay_mid(pal)).copy()
    arr[:, 15] = TRANSPARENT
    draw_carpet_panel(arr, pal, 1, 11)

    # x=12..14, y=0..13: Carved cedar right pillar (NW-lit inner face x=12, SE-shaded outer edge x=14)
    arr[0, 12], arr[0, 13], arr[0, 14] = C("#30202e"), C("#491214"), C("#221835")
    arr[1, 12], arr[1, 13], arr[1, 14] = C("#753325"), C("#5b1b1a"), C("#491214")
    for y in range(2, 14):
        arr[y, 12] = C("#ac5c34" if 5 <= y <= 9 else "#9f5539")
        arr[y, 13] = C("#753325")
        arr[y, 14] = C("#491214")

    # Carved waist groove at y=7 and gleaming brass ring collars at y=3 & y=11..12
    arr[3, 12], arr[3, 13], arr[3, 14] = C("#e79a26"), C("#c9912c"), C("#823014")
    arr[7, 12], arr[7, 13] = C("#753325"), C("#5b1b1a")
    arr[11, 12], arr[11, 13], arr[11, 14] = C("#e79a26"), C("#c9912c"), C("#823014")
    arr[12, 12], arr[12, 13], arr[12, 14] = C("#c9912c"), C("#a15a1f"), C("#772f14")

    # Carved Arabian cedar arch-corbel bracket (x=9..11, y=2..4) with brass stud
    arr[2, 9], arr[2, 10], arr[2, 11] = C("#5b1b1a"), C("#753325"), C("#8d5031")
    arr[3, 10], arr[3, 11] = C("#5b1b1a"), C("#c9912c")
    arr[4, 11] = C("#491214")

    # Counter right carved cedar end-molding at x=14 (y=14..18, SE shaded)
    arr[14, 14] = C("#491214")
    arr[15, 14] = C("#5b1b1a")
    arr[16, 14] = C("#753325")
    arr[17, 13] = C("#e4cb9c")
    arr[17, 14] = C("#8d5031")
    arr[18, 13] = C("#efd1a0")
    arr[18, 14] = C("#9f5539")

    # Lower carved cedar pillar shaft (x=12..14, y=19..28) with brass cuff rings at y=20 & y=27
    arr[19, 12], arr[19, 13], arr[19, 14] = C("#491214"), C("#491214"), C("#411119")
    arr[20, 12], arr[20, 13], arr[20, 14] = C("#e79a26"), C("#c9912c"), C("#823014")
    for y in range(21, 27):
        arr[y, 12] = C("#ac5c34" if y in (22, 23, 24) else "#9f5539")
        arr[y, 13] = C("#753325")
        arr[y, 14] = C("#491214")
    arr[27, 12], arr[27, 13], arr[27, 14] = C("#d4962a"), C("#bc681e"), C("#772f14")
    arr[28, 12], arr[28, 13], arr[28, 14] = C("#753325"), C("#5b1b1a"), C("#491214")

    # Sandstone frame & 11px mosaic cartouche spanning x=1..11 (leaving x=0 identical to bay-m[15])
    for x in range(1, 12):
        arr[19, x] = C("#491214")
        arr[20, x] = C("#c6976f" if x in (1, 11) else "#d1ad86")
        arr[27, x] = C("#c6976f" if x in (1, 11) else "#d1ad86")
        arr[28, x] = C("#753325")
    draw_mosaic_cartouche(arr, pal, 1, 11, MOSAIC_SIDE_9X6)

    # Stepped sandstone pillar plinth base (x=12..14, y=29..31)
    arr[29, 12], arr[29, 13], arr[29, 14] = C("#e4cb9c"), C("#c6976f"), C("#8c5334")
    arr[30, 12], arr[30, 13], arr[30, 14] = C("#ac7751"), C("#8c5334"), C("#753325")
    arr[31, 12], arr[31, 13], arr[31, 14] = C("#201422"), C("#201422"), C("#201422")

    return Image.fromarray(arr, mode="RGBA")


def check_seam(left_im: Image.Image, right_im: Image.Image, label: str) -> tuple[int, int]:
    """Return (alpha_mismatches, rgb_mismatches) between left[:, -1] and right[:, 0]."""
    la = np.asarray(left_im)
    ra = np.asarray(right_im)
    assert la.shape[0] == ra.shape[0], f"height mismatch on {label}"
    l_op = la[:, -1, 3] == 255
    r_op = ra[:, 0, 3] == 255
    alpha_mm = int((l_op != r_op).sum())
    rgb_mm = int((la[:, -1, :] != ra[:, 0, :]).any(axis=-1).sum())
    return alpha_mm, rgb_mm


def build_preview_4x(parts: dict[str, Image.Image], out_path: Path) -> tuple[int, int]:
    """Assemble 4x3 (64x48) base stall over warm sandstone (110,88,66,255) and save 4x nearest-neighbor PNG."""
    bg_color = (110, 88, 66, 255)
    stall = Image.new("RGBA", (64, 48), (0, 0, 0, 0))

    roof_row = ["de-bazaar2-roof-l", "de-bazaar2-roof-m", "de-bazaar2-roof-m", "de-bazaar2-roof-r"]
    bay_row = ["de-bazaar2-bay-l", "de-bazaar2-bay-m", "de-bazaar2-bay-m", "de-bazaar2-bay-r"]

    for col, pid in enumerate(roof_row):
        stall.alpha_composite(parts[pid], (col * 16, 0))
    for col, pid in enumerate(bay_row):
        stall.alpha_composite(parts[pid], (col * 16, 16))

    s_arr = np.asarray(stall)
    v_alpha_mm = int(((s_arr[15, :, 3] == 255) != (s_arr[16, :, 3] == 255)).sum())
    interior_holes = int((s_arr[2:48, 1:63, 3] == 0).sum())

    canvas = Image.new("RGBA", (64, 48), bg_color)
    canvas.alpha_composite(stall, (0, 0))
    preview_4x = canvas.resize((64 * 4, 48 * 4), resample=Image.Resampling.NEAREST)
    preview_4x.save(out_path)
    return v_alpha_mm, interior_holes


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    specs = [
        ("de-bazaar2-roof-l", "roof_left", 1, 1, make_roof_left),
        ("de-bazaar2-roof-m", "roof_mid", 1, 1, make_roof_mid),
        ("de-bazaar2-roof-r", "roof_right", 1, 1, make_roof_right),
        ("de-bazaar2-bay-l", "wall_left", 1, 2, make_bay_left),
        ("de-bazaar2-bay-m", "wall_mid", 1, 2, make_bay_mid),
        ("de-bazaar2-bay-r", "wall_right", 1, 2, make_bay_right),
    ]

    images: dict[str, Image.Image] = {}
    print(f"Loaded palette: {pal.name} ({len(pal.allowed_rgb)} locked colors) from {PALETTE_PATH}")
    print("-" * 112)

    all_ok = True
    for pid, role, tw, th, fn in specs:
        im = fn(pal)
        out_png = PARTS_DIR / f"{pid}.png"
        im.save(out_png)
        images[pid] = im
        rep = verify_part_image(out_png, pal)
        role_errs = verify_part_role_rules({"id": pid, "role": role, "w": tw, "h": th}, out_png, pal)
        sha = pixel_sha256(im)[:12]
        print(
            f"{pid:20s} | {rep.width:2d}x{rep.height:2d} | ok={str(rep.ok and not role_errs):5s} | "
            f"opaque={rep.opaque_pixels:3d} | cols={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pure_black={rep.pure_black_pixels} | "
            f"dark0={rep.interior_dark0_ratio:.3f} | sha={sha}"
        )
        if not rep.ok or role_errs:
            print(f"  ERRORS: {list(rep.errors) + role_errs}")
            all_ok = False

    print("-" * 112)
    seam_pairs = [
        ("de-bazaar2-roof-l", "de-bazaar2-roof-m"),
        ("de-bazaar2-roof-m", "de-bazaar2-roof-m"),
        ("de-bazaar2-roof-m", "de-bazaar2-roof-r"),
        ("de-bazaar2-bay-l", "de-bazaar2-bay-m"),
        ("de-bazaar2-bay-m", "de-bazaar2-bay-m"),
        ("de-bazaar2-bay-m", "de-bazaar2-bay-r"),
    ]
    total_alpha_mm = 0
    total_rgb_mm = 0
    for lid, rid in seam_pairs:
        amm, rmm = check_seam(images[lid], images[rid], f"{lid} -> {rid}")
        total_alpha_mm += amm
        total_rgb_mm += rmm
        print(f"Seam {lid:19s} -> {rid:19s} | alphaMismatches={amm} | rgbMismatches={rmm}")

    preview_path = OUT_DIR / "preview_a_4x.png"
    v_alpha_mm, interior_holes = build_preview_4x(images, preview_path)
    print("-" * 112)
    print(
        f"Preview 4x saved: {preview_path} (256x192) | "
        f"totalHorizontalAlphaMismatches={total_alpha_mm} | totalHorizontalRgbMismatches={total_rgb_mm} | "
        f"roofToBayAlphaMismatches={v_alpha_mm} | interiorHoles={interior_holes}"
    )

    if not all_ok or total_alpha_mm > 0 or v_alpha_mm > 0 or interior_holes > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
