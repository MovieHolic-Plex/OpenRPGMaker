#!/usr/bin/env python3
"""Generate complete 11-part 2-Layer Modular Stall Kit for `sky_island` (`si_stall2`, prefix `si-stall2`).

Theme:
  Floating Sky-Island cloud harbor bazaar stall — cream & azure-blue striped billowing
  sailcloth awning with gold-braid scallop valance & 0-degree horizontal ridge, carved
  pale-ivory timber pillars & gilded brass trim counter.

Parts generated (locked palette `sky-island.json`, pv=0, av=0, pure_black=0):
   1. parts/si-stall2-roof-l.png      (16x16, lower roof left)
   2. parts/si-stall2-roof-m.png      (16x16, lower roof mid, repeatable)
   3. parts/si-stall2-roof-r.png      (16x16, lower roof right)
   4. parts/si-stall2-bay-l.png       (16x32, lower bay left)
   5. parts/si-stall2-bay-m.png       (16x32, lower bay mid, repeatable)
   6. parts/si-stall2-bay-r.png       (16x32, lower bay right)
   7. parts/si-stall2-ov-crystals.png (16x32, upper overlay: cyan/teal aether crystals + prism charm)
   8. parts/si-stall2-ov-compass.png  (16x32, upper overlay: brass astrolabes, sky charts, spyglass)
   9. parts/si-stall2-ov-fruits.png   (16x32, upper overlay: golden cloud-melons & azure sky-berries)
  10. parts/si-stall2-ov-charms.png   (16x32, upper overlay: glass windchimes, white feathers, sky-vials)
  11. parts/si-stall2-seat-cloud.png  (32x32, lower courtyard snap: pale-timber sky-dock bench + round table)

Also generates `preview_4x.png` (4x nearest-neighbor composite showing 4x3 assembled stalls
with overlays + raw overlays + 32x32 bench on dark neutral ground).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
HARNESS_ROOT = REPO_ROOT / "harness" / "building-gen"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from building_gen.gates import verify_part_role_rules  # noqa: E402
from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "sky-island.json"
OUT_DIR = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "c2f81f53ebc571a1548f5de3c4176babc8991bdc76a0c9cb8ddf2b88dc91684f/"
    "antigravity-acp/brain/2045a1d0-069e-4da2-a5f4-5f88af2eb9f0/"
    "scratch/wave2c_draw/si_stall2"
)
PARTS_DIR = OUT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas bound to a locked building-gen palette."""

    def __init__(self, w: int, h: int, pal: LoadedPalette) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        if ramp not in self.pal.ramps:
            raise ValueError(f"Unknown ramp '{ramp}' in palette {self.pal.name}")
        ramp_cols = self.pal.ramps[ramp]
        if idx < 0 or idx >= len(ramp_cols):
            raise ValueError(f"Index {idx} out of range for ramp '{ramp}' (len={len(ramp_cols)})")
        rgb = ramp_cols[idx]
        if rgb == (0, 0, 0):
            raise ValueError(f"Pure black forbidden in {ramp}[{idx}]")
        if rgb not in self.pal.allowed_rgb:
            raise ValueError(f"RGB {rgb} not in allowed_rgb")
        return (int(rgb[0]), int(rgb[1]), int(rgb[2]), 255)

    def put(self, x: int, y: int, col: RGBA) -> None:
        if x < 0 or x >= self.w or y < 0 or y >= self.h:
            raise ValueError(f"Pixel ({x}, {y}) out of bounds for {self.w}x{self.h}")
        self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)


def pal_color(pal: LoadedPalette, ramp: str, idx: int) -> RGBA:
    if ramp not in pal.ramps:
        raise ValueError(f"Unknown ramp '{ramp}'")
    rgb = pal.ramps[ramp][idx]
    if rgb == (0, 0, 0):
        raise ValueError(f"Pure black forbidden in {ramp}[{idx}]")
    if rgb not in pal.allowed_rgb:
        raise ValueError(f"Color {rgb} not in locked palette {pal.name}")
    return (int(rgb[0]), int(rgb[1]), int(rgb[2]), 255)


# =============================================================================
# 1. Structural Canopy Parts: si-stall2-roof-{l,m,r}.png (16x16)
# =============================================================================
def stripe_spec(x: int) -> tuple[str, int]:
    """Map column x (0..15) to 4px alternating Cream & Azure-Blue sailcloth stripes.

    Layout across 16px tile:
      x = 14, 15, 0, 1 -> Cream sailcloth stripe (pos 0, 1, 2, 3)
      x = 2, 3, 4, 5   -> Azure-blue sailcloth stripe (pos 0, 1, 2, 3)
      x = 6, 7, 8, 9   -> Cream sailcloth stripe (pos 0, 1, 2, 3)
      x = 10, 11, 12,13-> Azure-blue sailcloth stripe (pos 0, 1, 2, 3)

    Since pos=1 (x=15) and pos=2 (x=0) share slot=1 on every row,
    col[15] == col[0] with zero RGB/alpha difference across all horizontal joins.
    """
    shifted = (x + 2) % 8
    if shifted < 4:
        return ("cream", shifted)
    return ("azure", shifted - 4)


def canopy_pixel(pal: LoadedPalette, x: int, y: int, *, shade_step: int = 0) -> RGBA:
    """Compute one RGBA pixel of the 0-deg horizontal ridge + billowing sailcloth + gold-braid valance."""
    c = lambda r, i: pal_color(pal, r, i)  # noqa: E731

    if y in (0, 1):
        return TRANSPARENT

    kind, pos = stripe_spec(x)
    slot = 0 if pos == 0 else (3 if pos == 3 else 1)

    # y=2..3: 0-degree horizontal pale-ivory timber ridge pole with gilded brass tie-rings at stripe seams
    if y == 2:
        if shade_step > 0:
            row2 = {0: c("cedar", 3), 1: c("cedar", 2), 3: c("orange", 2)}
        else:
            row2 = {0: c("cedar", 4), 1: c("cedar", 3), 3: c("orange", 3)}
        return row2[slot]
    if y == 3:
        if shade_step > 0:
            row3 = {0: c("yellow", 4), 1: c("cedar", 5), 3: c("orange", 4)}
        else:
            row3 = {0: c("yellow", 5), 1: c("yellow", 4), 3: c("orange", 5)}
        return row3[slot]

    # y=4..12: Billowing 3/4 striped sailcloth awning (NW sunlight, upper wind-swell highlight, front bar turn)
    if kind == "azure":
        rows_az: dict[int, tuple[RGBA, RGBA, RGBA]] = {
            4: (c("blue", 3), c("blue", 2), c("blue", 1)),       # tucked beneath ivory ridge pole
            5: (c("blue", 5), c("blue", 4), c("blue", 2)),       # upper sunlit sailcloth pitch
            6: (c("coolwhite", 5), c("blue", 5), c("blue", 3)),  # upper billowing wind-swell sheen
            7: (c("blue", 5), c("blue", 4), c("blue", 2)),       # upper-mid azure canvas
            8: (c("blue", 4), c("blue", 3), c("blue", 2)),       # mid billowing canvas body
            9: (c("blue", 4), c("blue", 3), c("blue", 1)),       # lower-mid azure slope
            10: (c("blue", 3), c("blue", 2), c("blue", 1)),      # soft catenary dip behind spreader rod
            11: (c("blue", 5), c("blue", 4), c("blue", 2)),      # crisp sunlit front spreader bar turn
            12: (c("orange", 4), c("blue", 1), c("navy", 1)),    # eave crease + gold braid stitch
        }
        sh_az: dict[int, tuple[RGBA, RGBA, RGBA]] = {
            4: (c("blue", 2), c("blue", 1), c("navy", 1)),
            5: (c("blue", 4), c("blue", 3), c("blue", 1)),
            6: (c("blue", 5), c("blue", 4), c("blue", 2)),
            7: (c("blue", 4), c("blue", 3), c("blue", 1)),
            8: (c("blue", 3), c("blue", 2), c("blue", 1)),
            9: (c("blue", 3), c("blue", 2), c("navy", 1)),
            10: (c("blue", 2), c("blue", 1), c("navy", 1)),
            11: (c("blue", 4), c("blue", 3), c("blue", 1)),
            12: (c("orange", 3), c("navy", 1), c("tile", 0)),
        }
        if 4 <= y <= 12:
            trio = sh_az[y] if shade_step > 0 else rows_az[y]
            return trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2])

        # y=13..15: Scalloped azure valance edged with gleaming gold braid
        if y == 13:
            trio = (
                (c("blue", 3), c("blue", 2), c("blue", 1))
                if shade_step > 0
                else (c("blue", 4), c("blue", 3), c("blue", 2))
            )
            return trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2])
        if y == 14:
            if slot == 1:
                return c("blue", 2) if shade_step > 0 else c("blue", 3)
            if slot == 0:
                return c("orange", 4) if shade_step > 0 else c("orange", 5)
            return c("orange", 2) if shade_step > 0 else c("orange", 3)
        if y == 15:
            if slot == 1:
                return c("orange", 4) if shade_step > 0 else c("orange", 5)
            return c("navy", 1)

    else:
        # Warm sunlit cloud-cream sailcloth stripe
        rows_cr: dict[int, tuple[RGBA, RGBA, RGBA]] = {
            4: (c("straw", 4), c("ibushi", 6), c("ibushi", 5)),      # tucked under ivory ridge
            5: (c("yellow", 5), c("straw", 5), c("ibushi", 6)),      # upper sunlit cream canvas
            6: (c("white", 6), c("yellow", 5), c("straw", 4)),       # upper taut sailcloth specular sheen
            7: (c("yellow", 5), c("ibushi", 7), c("ibushi", 6)),     # upper-mid cream canvas
            8: (c("straw", 5), c("cedar", 6), c("ibushi", 5)),       # mid warm sailcloth weave
            9: (c("ibushi", 7), c("cedar", 6), c("ibushi", 5)),      # lower-mid cream slope
            10: (c("straw", 4), c("ibushi", 6), c("ibushi", 4)),     # soft catenary dip behind spreader rod
            11: (c("white", 6), c("yellow", 5), c("straw", 4)),      # crisp sunlit front spreader turn
            12: (c("orange", 4), c("ibushi", 4), c("ibushi", 3)),    # eave crease + gold braid stitch
        }
        sh_cr: dict[int, tuple[RGBA, RGBA, RGBA]] = {
            4: (c("ibushi", 6), c("ibushi", 5), c("ibushi", 4)),
            5: (c("straw", 5), c("ibushi", 7), c("ibushi", 5)),
            6: (c("yellow", 5), c("straw", 5), c("ibushi", 6)),
            7: (c("straw", 5), c("cedar", 6), c("ibushi", 5)),
            8: (c("ibushi", 7), c("ibushi", 6), c("ibushi", 4)),
            9: (c("cedar", 6), c("ibushi", 6), c("ibushi", 4)),
            10: (c("ibushi", 6), c("ibushi", 5), c("ibushi", 3)),
            11: (c("yellow", 5), c("straw", 5), c("ibushi", 5)),
            12: (c("orange", 3), c("ibushi", 3), c("ibushi", 2)),
        }
        if 4 <= y <= 12:
            trio = sh_cr[y] if shade_step > 0 else rows_cr[y]
            return trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2])

        # y=13..15: Scalloped cream valance edged with gleaming gold braid
        if y == 13:
            trio = (
                (c("straw", 5), c("ibushi", 6), c("ibushi", 5))
                if shade_step > 0
                else (c("yellow", 5), c("straw", 5), c("ibushi", 6))
            )
            return trio[0] if slot == 0 else (trio[1] if slot == 1 else trio[2])
        if y == 14:
            if slot == 1:
                return c("ibushi", 6) if shade_step > 0 else c("straw", 5)
            if slot == 0:
                return c("orange", 4) if shade_step > 0 else c("orange", 5)
            return c("orange", 2) if shade_step > 0 else c("orange", 3)
        if y == 15:
            if slot == 1:
                return c("cha", 6) if shade_step > 0 else c("orange", 5)
            return c("navy", 1)

    return TRANSPARENT


def make_roof_mid(pal: LoadedPalette) -> Image.Image:
    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        for x in range(16):
            arr[y, x] = canopy_pixel(pal, x, y, shade_step=0)
    return Image.fromarray(arr, mode="RGBA")


def make_roof_left(pal: LoadedPalette) -> Image.Image:
    c = lambda r, i: pal_color(pal, r, i)  # noqa: E731
    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        arr[y, 0] = TRANSPARENT
        for x in range(2, 16):
            arr[y, x] = canopy_pixel(pal, x, y, shade_step=0)

    # Strictly vertical left carved pale-ivory verge rafter & winged brass ridge finial at x=1 (0 diagonal slant)
    arr[2, 1] = c("orange", 4)
    arr[3, 1] = c("orange", 5)
    arr[2, 2] = c("orange", 3)
    arr[3, 2] = c("orange", 5)  # gilded brass finial collar clasping left ridge end
    for y in range(4, 11):
        arr[y, 1] = c("cedar", 4) if y in (4, 10) else c("cedar", 6)
    arr[6, 1] = c("yellow", 5)   # NW sunlit ivory rafter highlight
    arr[7, 1] = c("orange", 5)   # decorative brass side rivet
    arr[11, 1] = c("orange", 5)  # front spreader rod gilded end-cap
    arr[12, 1] = c("cedar", 3)
    arr[13, 1] = c("cedar", 5)
    arr[14, 1] = c("orange", 4)  # corner gold-braid knot
    arr[15, 1] = c("navy", 1)    # under-eave corner shadow aligning with bay-l pillar top
    return Image.fromarray(arr, mode="RGBA")


def make_roof_right(pal: LoadedPalette) -> Image.Image:
    c = lambda r, i: pal_color(pal, r, i)  # noqa: E731
    arr = np.zeros((16, 16, 4), dtype=np.uint8)
    for y in range(16):
        for x in range(0, 14):
            # Subtle SE shade roll-off on rightmost azure stripe (x=10..13); x=0..9 matches roof-m identically
            shade = 1 if x >= 10 else 0
            arr[y, x] = canopy_pixel(pal, x, y, shade_step=shade)
        arr[y, 15] = TRANSPARENT

    # Strictly vertical SE-shaded right pale-ivory verge rafter & brass ridge finial at x=14 (0 diagonal slant)
    arr[2, 14] = c("orange", 2)
    arr[3, 14] = c("orange", 4)
    arr[2, 13] = c("orange", 2)
    arr[3, 13] = c("orange", 3)
    for y in range(4, 11):
        arr[y, 14] = c("cedar", 2) if y in (4, 10) else c("cedar", 4)
    arr[6, 14] = c("cedar", 5)
    arr[7, 14] = c("orange", 3)   # shaded brass side rivet
    arr[11, 14] = c("orange", 4)  # shaded front spreader brass end-cap
    arr[12, 14] = c("cedar", 1)
    arr[13, 14] = c("cedar", 3)
    arr[14, 14] = c("orange", 3)
    arr[15, 14] = c("navy", 1)
    return Image.fromarray(arr, mode="RGBA")


# =============================================================================
# 2. Structural Counter Bay Parts: si-stall2-bay-{l,m,r}.png (16x32)
# =============================================================================
# 12x6 Sky-Island Celeste & Gilded Brass Cloud-Crest Inlay for bay-m (x=2..13, y=21..26)
CREST_MID_12X6: tuple[tuple[str, ...], ...] = (
    ("N1", "B2", "B3", "N1", "B2", "G2", "G1", "B2", "N1", "B3", "B2", "N1"),
    ("B2", "B4", "G2", "B3", "C3", "G3", "G2", "C2", "B3", "G1", "B3", "B1"),
    ("B3", "G2", "C3", "C4", "G3", "A4", "A3", "G2", "C3", "C2", "G1", "B2"),
    ("B2", "G1", "C2", "C3", "G2", "A3", "A2", "G1", "C2", "C1", "G0", "B1"),
    ("N1", "B2", "G1", "B2", "C2", "G2", "G1", "C1", "B2", "G0", "B2", "N1"),
    ("N1", "B1", "B2", "N1", "B1", "G1", "G0", "B1", "N1", "B2", "B1", "N1"),
)

# 9x6 Sky-Island Celeste & Gilded Brass Cloud-Crest Inlay for bay-l (x=5..13) & bay-r (x=2..10)
CREST_SIDE_9X6: tuple[tuple[str, ...], ...] = (
    ("N1", "B2", "N1", "B2", "G2", "B2", "N1", "B2", "N1"),
    ("B2", "G2", "B3", "C3", "G3", "C2", "B2", "G1", "B1"),
    ("B3", "C3", "C4", "G3", "A4", "G2", "C3", "C2", "B2"),
    ("B2", "C2", "C3", "G2", "A2", "G1", "C2", "C1", "B1"),
    ("B1", "G1", "B2", "C2", "G1", "C1", "B1", "G0", "N1"),
    ("N1", "B1", "N1", "B1", "G0", "B1", "N1", "B1", "N1"),
)


def crest_token_map(pal: LoadedPalette) -> dict[str, RGBA]:
    c = lambda r, i: pal_color(pal, r, i)  # noqa: E731
    return {
        "N1": c("navy", 2),     # #262e6c deep royal sky-navy inlay ground
        "B1": c("blue", 1),     # #1c3068 shaded azure inlay
        "B2": c("blue", 2),     # #2c4c90 mid celeste-azure tile
        "B3": c("blue", 3),     # #4470b0 bright azure cloud relief
        "B4": c("blue", 4),     # #6c98cc sunlit sky-azure highlight
        "C1": c("glass", 3),    # #346a86 shaded sky-glass blue-teal
        "C2": c("glass", 4),    # #5490a8 mid celeste glass
        "C3": c("glass", 5),    # #86b8c8 luminous celeste wing feather
        "C4": c("glass", 6),    # #c4e0e4 crisp sky-ice specular
        "A2": c("teal", 3),     # #3c9888 shaded aether jewel core
        "A3": c("foliage", 5),  # #37bc8b radiant cyan-emerald aether heart
        "A4": c("foliage", 6),  # #7ed8ac pinpoint glowing aether jewel highlight
        "G0": c("cha", 4),      # #95593f bronze filigree shade
        "G1": c("orange", 3),   # #d07a2c burnished brass filigree
        "G2": c("orange", 4),   # #e8a448 polished gold-brass filigree
        "G3": c("orange", 5),   # #f6cc7c bright gilded-brass specular
    }


def draw_cloud_crest_panel(
    arr: np.ndarray,
    pal: LoadedPalette,
    x0: int,
    x1: int,
    grid: tuple[tuple[str, ...], ...],
) -> None:
    """Render a chamfered pale-ivory & gilded-brass framed celeste cloud-crest panel spanning x0..x1, y=21..26."""
    if (x1 - x0 - 1) != len(grid[0]):
        raise ValueError(f"Inner crest width mismatch: {x1 - x0 - 1} vs {len(grid[0])}")
    c = lambda r, i: pal_color(pal, r, i)  # noqa: E731
    toks = crest_token_map(pal)

    # Chamfered gilded-brass corner spandrels & recessed ivory-bevel inner frame at x0 and x1
    arr[21, x0] = c("orange", 4)
    arr[26, x0] = c("cha", 5)
    arr[21, x1] = c("orange", 4)
    arr[26, x1] = c("cha", 4)
    for ry in range(22, 26):
        arr[ry, x0] = c("tile", 1)   # recessed left shadow inside cartouche lip
        arr[ry, x1] = c("tile", 3)   # NW light catching right inner celeste lip

    for dy in range(6):
        y = 21 + dy
        for dx, tok in enumerate(grid[dy]):
            arr[y, x0 + 1 + dx] = toks[tok]


def draw_alcove_backdrop(
    arr: np.ndarray,
    pal: LoadedPalette,
    x0: int,
    x1: int,
) -> None:
    """Render a deep-shadowed sky-harbor wainscot alcove spanning x0..x1, y=3..11.

    Uses non-dark0 navy/slate/timber shades (luminance ~26..48) so `interior_dark0_ratio == 0.000`
    while upper merchandise overlays POP with crisp contrast.
    """
    c = lambda r, i: pal_color(pal, r, i)  # noqa: E731
    cx2 = x0 + x1

    for x in range(x0, x1 + 1):
        is_stud = ((x - x0) % 3 == 1)
        arr[3, x] = c("wood", 2) if is_stud else c("ibushi", 1)
        arr[11, x] = c("wood", 2) if is_stud else c("ibushi", 1)

        dx2 = abs(2 * x - cx2)
        for y in range(4, 11):
            dy2 = 2 * abs(y - 7)
            manhattan2 = dx2 + dy2
            if x in (x0, x1):
                col = c("tile", 0) if y % 2 == 0 else c("ibushi", 0)
            elif manhattan2 <= 1:
                col = c("tile", 2)    # faint recessed celestial compass heart
            elif manhattan2 <= 3:
                col = c("navy", 2)    # deep royal-navy ring
            elif manhattan2 <= 5:
                col = c("tile", 1)    # muted slate diamond contour
            elif ((x + y) % 2) == 0:
                col = c("ibushi", 1)
            else:
                col = c("tile", 0)
            arr[y, x] = col


def make_bay_mid(pal: LoadedPalette) -> Image.Image:
    c = lambda r, i: pal_color(pal, r, i)  # noqa: E731
    arr = np.zeros((32, 16, 4), dtype=np.uint8)

    for x in range(16):
        _, pos = stripe_spec(x)
        slot = 0 if pos == 0 else (3 if pos == 3 else 1)

        # y=0..1: Deep canopy under-shadow beneath scalloped gold-braid valance
        arr[0, x] = c("tile", 0) if slot == 1 else c("navy", 1)
        arr[1, x] = c("ibushi", 1) if slot == 1 else c("tile", 0)

        # y=2..13: Recessed dark timber header, wainscot seam stiles (x=0,15), and back counter crease
        arr[2, x] = c("wood", 2) if slot != 3 else c("ibushi", 1)
        for y in range(3, 12):
            arr[y, x] = c("tile", 0) if y in (3, 7, 11) else c("ibushi", 1)
        arr[12, x] = c("wood", 1) if x in (0, 15) else c("wood", 2)
        arr[13, x] = c("ibushi", 0)

        # y=14..18: Carved pale-ivory timber & gilded-brass trim counter top
        #   y=14: antique gilded-brass back counter rim
        #   y=15..17: sunlit pale-ivory timber counter plane
        #   y=18: gleaming gilded-brass bullnose front trim (col[0] == col[15])
        arr[14, x] = c("cha", 4) if x in (0, 8, 15) else c("cha", 5)

        if x in (0, 15):
            arr[15, x] = c("yellow", 4)
        elif x == 5:
            arr[15, x] = c("straw", 4)
        elif x in (2, 3, 10, 11):
            arr[15, x] = c("yellow", 5)
        else:
            arr[15, x] = c("straw", 5)

        if x in (0, 15):
            arr[16, x] = c("straw", 5)
        elif x in (5, 11):
            arr[16, x] = c("cedar", 5)
        elif x in (2, 7, 13):
            arr[16, x] = c("white", 6)
        else:
            arr[16, x] = c("yellow", 5)

        if x in (0, 15):
            arr[17, x] = c("cedar", 6)
        elif x == 11:
            arr[17, x] = c("cedar", 5)
        elif x in (2, 3, 6, 7, 13):
            arr[17, x] = c("yellow", 5)
        else:
            arr[17, x] = c("yellow", 4)

        if x in (0, 15):
            arr[18, x] = c("cha", 7)
        elif x in (4, 11):
            arr[18, x] = c("orange", 4)
        else:
            arr[18, x] = c("orange", 5)

        # y=19..28: Carved pale-ivory frame + gilded brass moldings + celeste cloud-crest apron
        arr[19, x] = c("wood", 2) if x in (0, 15) else c("wood", 1)
        arr[20, x] = c("cedar", 6) if x in (0, 15) else (c("cha", 6) if x in (1, 14) else c("floorwood", 5))
        arr[27, x] = c("cedar", 5) if x in (0, 15) else (c("cha", 5) if x in (1, 14) else c("floorwood", 4))
        arr[28, x] = c("floorwood", 2) if x in (0, 15) else c("cedar", 2)

        # Carved pale-ivory & gilded-stud divider pilaster halves at x=0 and x=15 (col[0] == col[15])
        if x in (0, 15):
            arr[21, x] = c("cedar", 6)
            arr[22, x] = c("cedar", 5)
            arr[23, x] = c("orange", 5)  # inlaid gilded-brass diamond stud top
            arr[24, x] = c("orange", 4)  # inlaid gilded-brass diamond stud bottom
            arr[25, x] = c("cedar", 5)
            arr[26, x] = c("cedar", 4)

        # y=29..31: Dressed celeste sky-stone plinth + grounded contact shadow (passes Gate P8 <= 95 lum)
        if x == 8:
            arr[29, x] = c("rooftile", 3)
        elif x in (0, 2, 3, 9, 10, 15):
            arr[29, x] = c("rooftile", 5)
        else:
            arr[29, x] = c("stone", 4)
        arr[30, x] = c("rooftile", 1) if x == 8 else c("rooftile", 2)
        arr[31, x] = c("ink", 1)

    draw_alcove_backdrop(arr, pal, 1, 14)
    draw_cloud_crest_panel(arr, pal, 1, 14, CREST_MID_12X6)
    return Image.fromarray(arr, mode="RGBA")


def make_bay_left(pal: LoadedPalette) -> Image.Image:
    c = lambda r, i: pal_color(pal, r, i)  # noqa: E731
    # Seed from bay_mid so x=15 matches bay-m[x=0] identically on all 32 rows
    arr = np.asarray(make_bay_mid(pal)).copy()
    arr[:, 0] = TRANSPARENT
    draw_alcove_backdrop(arr, pal, 4, 14)

    # x=1..3, y=0..13: Carved pale-ivory timber left pillar with gilded-brass ring collars
    arr[0, 1], arr[0, 2], arr[0, 3] = c("navy", 1), c("cedar", 2), c("tile", 0)
    arr[1, 1], arr[1, 2], arr[1, 3] = c("cedar", 2), c("cedar", 4), c("cedar", 3)
    for y in range(2, 14):
        arr[y, 1] = c("cedar", 3)
        arr[y, 2] = c("yellow", 5) if 5 <= y <= 9 else c("cedar", 6)
        arr[y, 3] = c("cedar", 4)

    # Fluted waist groove at y=7 and gleaming gilded-brass ring collars at y=3 & y=11..12
    arr[3, 1], arr[3, 2], arr[3, 3] = c("orange", 3), c("orange", 5), c("orange", 4)
    arr[7, 2], arr[7, 3] = c("cedar", 5), c("cedar", 3)
    arr[11, 1], arr[11, 2], arr[11, 3] = c("orange", 3), c("orange", 5), c("orange", 4)
    arr[12, 1], arr[12, 2], arr[12, 3] = c("cha", 4), c("orange", 4), c("orange", 3)

    # Carved sky-wing pale-ivory corbel bracket (x=4..6, y=2..4) with gilded brass rivet
    arr[2, 4], arr[2, 5], arr[2, 6] = c("cedar", 5), c("cedar", 6), c("cedar", 4)
    arr[3, 4], arr[3, 5] = c("orange", 4), c("cedar", 4)
    arr[4, 4] = c("cedar", 2)

    # Counter left gilded-brass & ivory end-molding at x=1..2 (y=14..18)
    arr[14, 1], arr[14, 2] = c("cha", 3), c("cha", 5)
    arr[15, 1], arr[15, 2] = c("cedar", 4), c("straw", 5)
    arr[16, 1], arr[16, 2] = c("cedar", 5), c("yellow", 5)
    arr[17, 1], arr[17, 2] = c("cedar", 5), c("cedar", 6)
    arr[18, 1], arr[18, 2] = c("orange", 4), c("orange", 5)

    # Lower carved pale-ivory pillar shaft (x=1..3, y=19..28) with gilded-brass cuff rings at y=20 & y=27
    arr[19, 1], arr[19, 2], arr[19, 3] = c("wood", 2), c("cedar", 2), c("wood", 1)
    arr[20, 1], arr[20, 2], arr[20, 3] = c("orange", 3), c("orange", 5), c("orange", 4)
    for y in range(21, 27):
        arr[y, 1] = c("cedar", 3)
        arr[y, 2] = c("yellow", 5) if y in (22, 23, 24) else c("cedar", 6)
        arr[y, 3] = c("cedar", 4)
    arr[27, 1], arr[27, 2], arr[27, 3] = c("cha", 4), c("orange", 4), c("orange", 3)
    arr[28, 1], arr[28, 2], arr[28, 3] = c("cedar", 2), c("cedar", 3), c("cedar", 2)

    # Ivory frame & 11px celeste cloud-crest cartouche spanning x=4..14 (x=15 stays identical to bay-m[0])
    for x in range(4, 15):
        arr[19, x] = c("wood", 1)
        arr[20, x] = c("cha", 6) if x in (4, 14) else c("floorwood", 5)
        arr[27, x] = c("cha", 5) if x in (4, 14) else c("floorwood", 4)
        arr[28, x] = c("cedar", 2)
    draw_cloud_crest_panel(arr, pal, 4, 14, CREST_SIDE_9X6)

    # Stepped celeste sky-stone pillar plinth base (x=1..3, y=29..31)
    arr[29, 1], arr[29, 2], arr[29, 3] = c("rooftile", 3), c("rooftile", 6), c("rooftile", 5)
    arr[30, 1], arr[30, 2], arr[30, 3] = c("rooftile", 1), c("rooftile", 3), c("rooftile", 2)
    arr[31, 1], arr[31, 2], arr[31, 3] = c("ink", 1), c("ink", 1), c("ink", 1)

    return Image.fromarray(arr, mode="RGBA")


def make_bay_right(pal: LoadedPalette) -> Image.Image:
    c = lambda r, i: pal_color(pal, r, i)  # noqa: E731
    # Seed from bay_mid so x=0 matches bay-m[x=15] identically on all 32 rows
    arr = np.asarray(make_bay_mid(pal)).copy()
    arr[:, 15] = TRANSPARENT
    draw_alcove_backdrop(arr, pal, 1, 11)

    # x=12..14, y=0..13: Carved pale-ivory right pillar (NW-lit inner face x=12, SE-shaded outer edge x=14)
    arr[0, 12], arr[0, 13], arr[0, 14] = c("tile", 0), c("cedar", 2), c("navy", 1)
    arr[1, 12], arr[1, 13], arr[1, 14] = c("cedar", 3), c("cedar", 2), c("cedar", 1)
    for y in range(2, 14):
        arr[y, 12] = c("cedar", 6) if 5 <= y <= 9 else c("cedar", 5)
        arr[y, 13] = c("cedar", 3)
        arr[y, 14] = c("cedar", 1)

    # Fluted waist groove at y=7 and gilded-brass ring collars at y=3 & y=11..12
    arr[3, 12], arr[3, 13], arr[3, 14] = c("orange", 4), c("orange", 3), c("orange", 1)
    arr[7, 12], arr[7, 13] = c("cedar", 4), c("cedar", 2)
    arr[11, 12], arr[11, 13], arr[11, 14] = c("orange", 4), c("orange", 3), c("orange", 1)
    arr[12, 12], arr[12, 13], arr[12, 14] = c("orange", 3), c("cha", 4), c("orange", 1)

    # Carved sky-wing pale-ivory corbel bracket (x=9..11, y=2..4) with gilded brass rivet
    arr[2, 9], arr[2, 10], arr[2, 11] = c("cedar", 3), c("cedar", 4), c("cedar", 5)
    arr[3, 10], arr[3, 11] = c("cedar", 3), c("orange", 3)
    arr[4, 11] = c("cedar", 2)

    # Counter right gilded-brass & ivory end-molding at x=13..14 (y=14..18, SE shaded)
    arr[14, 14] = c("cha", 2)
    arr[15, 14] = c("cedar", 2)
    arr[16, 14] = c("cedar", 3)
    arr[17, 13], arr[17, 14] = c("straw", 5), c("cedar", 3)
    arr[18, 13], arr[18, 14] = c("orange", 4), c("orange", 3)

    # Lower carved pale-ivory pillar shaft (x=12..14, y=19..28) with gilded-brass cuff rings at y=20 & y=27
    arr[19, 12], arr[19, 13], arr[19, 14] = c("wood", 1), c("wood", 2), c("wood", 1)
    arr[20, 12], arr[20, 13], arr[20, 14] = c("orange", 4), c("orange", 3), c("orange", 1)
    for y in range(21, 27):
        arr[y, 12] = c("cedar", 6) if y in (22, 23, 24) else c("cedar", 5)
        arr[y, 13] = c("cedar", 3)
        arr[y, 14] = c("cedar", 1)
    arr[27, 12], arr[27, 13], arr[27, 14] = c("orange", 3), c("cha", 4), c("orange", 1)
    arr[28, 12], arr[28, 13], arr[28, 14] = c("cedar", 3), c("cedar", 2), c("cedar", 1)

    # Ivory frame & 11px celeste cloud-crest cartouche spanning x=1..11 (x=0 stays identical to bay-m[15])
    for x in range(1, 12):
        arr[19, x] = c("wood", 1)
        arr[20, x] = c("cha", 6) if x in (1, 11) else c("floorwood", 5)
        arr[27, x] = c("cha", 5) if x in (1, 11) else c("floorwood", 4)
        arr[28, x] = c("cedar", 2)
    draw_cloud_crest_panel(arr, pal, 1, 11, CREST_SIDE_9X6)

    # Stepped celeste sky-stone pillar plinth base (x=12..14, y=29..31)
    arr[29, 12], arr[29, 13], arr[29, 14] = c("rooftile", 5), c("rooftile", 3), c("rooftile", 2)
    arr[30, 12], arr[30, 13], arr[30, 14] = c("rooftile", 2), c("rooftile", 1), c("rooftile", 1)
    arr[31, 12], arr[31, 13], arr[31, 14] = c("ink", 1), c("ink", 1), c("ink", 1)

    return Image.fromarray(arr, mode="RGBA")


# =============================================================================
# 3. Four Transparent Upper Overlays: si-stall2-ov-*.png (16x32)
#    Aligns strictly with eave (y=2..8) and counter (y=11..17), >=45% transparent
# =============================================================================
def make_ov_crystals(pal: LoadedPalette) -> Image.Image:
    """7. si-stall2-ov-crystals.png (16x32):
    Glowing cyan/teal aether crystals on gilded royal-navy velvet tray (y=11..17)
    + hanging brass-framed cyan prism charm under eave (y=2..8).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=2..8): Hanging Gilded-Brass Diamond Prism Charm + Twin Star Drops ---
    # Center hanging prism charm (x=6..9, y=2..8)
    cv.put(7, 2, cv.c("orange", 5))
    cv.put(8, 2, cv.c("orange", 3))

    cv.put(6, 3, cv.c("orange", 4))
    cv.put(7, 3, cv.c("white", 6))
    cv.put(8, 3, cv.c("foliage", 6))
    cv.put(9, 3, cv.c("orange", 3))

    cv.put(5, 4, cv.c("orange", 5))
    cv.put(6, 4, cv.c("glass", 6))
    cv.put(7, 4, cv.c("white", 6))
    cv.put(8, 4, cv.c("foliage", 5))
    cv.put(9, 4, cv.c("teal", 3))
    cv.put(10, 4, cv.c("orange", 3))

    cv.put(5, 5, cv.c("orange", 4))
    cv.put(6, 5, cv.c("foliage", 6))
    cv.put(7, 5, cv.c("foliage", 5))
    cv.put(8, 5, cv.c("teal", 3))
    cv.put(9, 5, cv.c("teal", 2))
    cv.put(10, 5, cv.c("orange", 2))

    cv.put(6, 6, cv.c("orange", 4))
    cv.put(7, 6, cv.c("teal", 4))
    cv.put(8, 6, cv.c("teal", 2))
    cv.put(9, 6, cv.c("orange", 2))

    cv.put(7, 7, cv.c("orange", 5))
    cv.put(8, 7, cv.c("orange", 3))
    cv.put(7, 8, cv.c("foliage", 6))  # suspended cyan crystal tear-drop tip

    # Flanking miniature hanging crystal drops (x=3 and x=12, y=2..5)
    cv.put(3, 2, cv.c("cha", 6))
    cv.put(3, 3, cv.c("white", 6))
    cv.put(3, 4, cv.c("foliage", 5))
    cv.put(3, 5, cv.c("teal", 3))

    cv.put(12, 2, cv.c("cha", 5))
    cv.put(12, 3, cv.c("glass", 6))
    cv.put(12, 4, cv.c("foliage", 5))
    cv.put(12, 5, cv.c("teal", 2))

    # --- Counter (y=11..17): Glowing Cyan/Teal Aether Crystal Clusters on Velvet Tray ---
    # Left crystal cluster (x=3..5, y=12..15)
    cv.put(4, 12, cv.c("white", 6))
    cv.put(3, 13, cv.c("foliage", 6))
    cv.put(4, 13, cv.c("foliage", 5))
    cv.put(5, 13, cv.c("teal", 3))
    cv.put(3, 14, cv.c("foliage", 5))
    cv.put(4, 14, cv.c("teal", 3))
    cv.put(5, 14, cv.c("teal", 2))

    # Center tall radiant master aether crystal spire (x=6..9, y=11..15)
    cv.put(7, 11, cv.c("white", 6))
    cv.put(8, 11, cv.c("glass", 6))
    cv.put(6, 12, cv.c("glass", 6))
    cv.put(7, 12, cv.c("white", 6))
    cv.put(8, 12, cv.c("foliage", 6))
    cv.put(9, 12, cv.c("teal", 3))

    cv.put(6, 13, cv.c("foliage", 6))
    cv.put(7, 13, cv.c("foliage", 5))
    cv.put(8, 13, cv.c("teal", 4))
    cv.put(9, 13, cv.c("teal", 2))

    cv.put(6, 14, cv.c("foliage", 5))
    cv.put(7, 14, cv.c("teal", 3))
    cv.put(8, 14, cv.c("foliage", 4))
    cv.put(9, 14, cv.c("teal", 1))

    # Right twin aqua-cyan prism shards (x=10..13, y=12..15)
    cv.put(11, 12, cv.c("glass", 6))
    cv.put(12, 12, cv.c("teal", 4))
    cv.put(10, 13, cv.c("foliage", 6))
    cv.put(11, 13, cv.c("glass", 5))
    cv.put(12, 13, cv.c("teal", 3))
    cv.put(13, 13, cv.c("glass", 3))
    cv.put(10, 14, cv.c("teal", 4))
    cv.put(11, 14, cv.c("teal", 3))
    cv.put(12, 14, cv.c("glass", 3))
    cv.put(13, 14, cv.c("teal", 1))

    # Royal-navy velvet cushion & gilded-brass tray rim (x=2..13, y=14..16)
    cv.put(2, 14, cv.c("orange", 5))
    cv.put(14, 14, cv.c("orange", 3))

    cv.put(2, 15, cv.c("orange", 5))
    cv.put(3, 15, cv.c("navy", 2))
    cv.put(4, 15, cv.c("foliage", 4))
    cv.put(5, 15, cv.c("navy", 1))
    cv.put(6, 15, cv.c("navy", 2))
    cv.put(7, 15, cv.c("foliage", 5))
    cv.put(8, 15, cv.c("teal", 2))
    cv.put(9, 15, cv.c("navy", 1))
    cv.put(10, 15, cv.c("navy", 2))
    cv.put(11, 15, cv.c("teal", 3))
    cv.put(12, 15, cv.c("navy", 1))
    cv.put(13, 15, cv.c("navy", 1))
    cv.put(14, 15, cv.c("orange", 3))

    # Gilded-brass front tray molding (y=16) + 1px counter contact shadow (y=17)
    cv.put(2, 16, cv.c("orange", 5))
    for x in range(3, 14):
        cv.put(x, 16, cv.c("orange", 4) if x % 3 != 0 else cv.c("cha", 5))
    cv.put(14, 16, cv.c("orange", 2))
    cv.hline(2, 14, 17, cv.c("wood", 2))

    return cv.im


def make_ov_compass(pal: LoadedPalette) -> Image.Image:
    """8. si-stall2-ov-compass.png (16x32):
    Hanging open-ring brass armillary wind-compass (y=2..7) + counter standing brass
    astrolabe, rolled sky-navigation charts with azure ribbons, and brass spyglass (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=2..7): Hanging Open-Ring Brass Armillary Wind-Compass & Sextant ---
    cv.put(7, 2, cv.c("orange", 5))
    cv.put(8, 2, cv.c("orange", 3))

    cv.put(6, 3, cv.c("orange", 5))
    cv.put(7, 3, cv.c("orange", 4))
    cv.put(8, 3, cv.c("orange", 4))
    cv.put(9, 3, cv.c("orange", 3))

    cv.put(5, 4, cv.c("orange", 5))
    cv.put(6, 4, cv.c("navy", 1))      # open ring interior dark contrast
    cv.put(7, 4, cv.c("white", 6))     # north-star pointer glint
    cv.put(8, 4, cv.c("foliage", 6))   # glowing cyan magnetic needle
    cv.put(9, 4, cv.c("navy", 1))
    cv.put(10, 4, cv.c("orange", 3))

    cv.put(5, 5, cv.c("orange", 4))
    cv.put(6, 5, cv.c("navy", 1))
    cv.put(7, 5, cv.c("orange", 5))    # brass center gimbal pivot
    cv.put(8, 5, cv.c("teal", 3))
    cv.put(9, 5, cv.c("navy", 1))
    cv.put(10, 5, cv.c("orange", 2))

    cv.put(6, 6, cv.c("orange", 4))
    cv.put(7, 6, cv.c("orange", 3))
    cv.put(8, 6, cv.c("orange", 3))
    cv.put(9, 6, cv.c("orange", 2))

    cv.put(7, 7, cv.c("orange", 3))

    # Small hanging brass quadrant sextant on right (x=12..13, y=2..5)
    cv.put(12, 2, cv.c("cha", 6))
    cv.put(12, 3, cv.c("orange", 5))
    cv.put(13, 3, cv.c("orange", 3))
    cv.put(12, 4, cv.c("orange", 4))
    cv.put(13, 4, cv.c("glass", 6))
    cv.put(12, 5, cv.c("orange", 3))

    # --- Counter Left (x=1..5, y=11..17): Standing Open-Ring Gilded Brass Astrolabe ---
    cv.put(2, 11, cv.c("orange", 5))
    cv.put(3, 11, cv.c("orange", 5))
    cv.put(4, 11, cv.c("orange", 4))

    cv.put(1, 12, cv.c("orange", 5))
    cv.put(2, 12, cv.c("navy", 1))     # hollow ring interior
    cv.put(3, 12, cv.c("orange", 4))   # vertical meridian bar
    cv.put(4, 12, cv.c("navy", 1))
    cv.put(5, 12, cv.c("orange", 3))

    cv.put(1, 13, cv.c("orange", 5))
    cv.put(2, 13, cv.c("orange", 4))   # horizontal horizon bar
    cv.put(3, 13, cv.c("foliage", 6))  # glowing cyan star-sight core
    cv.put(4, 13, cv.c("orange", 4))
    cv.put(5, 13, cv.c("orange", 3))

    cv.put(1, 14, cv.c("orange", 4))
    cv.put(2, 14, cv.c("orange", 4))
    cv.put(3, 14, cv.c("orange", 3))
    cv.put(4, 14, cv.c("orange", 3))
    cv.put(5, 14, cv.c("orange", 2))

    cv.put(3, 15, cv.c("orange", 4))   # turned pedestal stem
    cv.hline(2, 4, 16, cv.c("orange", 3))
    cv.put(2, 16, cv.c("orange", 5))
    cv.hline(2, 4, 17, cv.c("wood", 2))

    # (x=6 left transparent at y=15..17 so pale-ivory counter separates astrolabe & charts)

    # --- Counter Center (x=6..10, y=12..17): Stacked Rolled Sky-Navigation Charts ---
    # Upper rolled parchment scroll with azure-blue ribbon band
    cv.put(6, 12, cv.c("soil", 3))     # spiral scroll end
    cv.put(7, 12, cv.c("white", 6))
    cv.put(8, 12, cv.c("blue", 4))     # azure silk ribbon
    cv.put(9, 12, cv.c("yellow", 5))
    cv.put(10, 12, cv.c("straw", 4))

    cv.put(6, 13, cv.c("yellow", 4))
    cv.put(7, 13, cv.c("yellow", 5))
    cv.put(8, 13, cv.c("blue", 3))
    cv.put(9, 13, cv.c("straw", 5))
    cv.put(10, 13, cv.c("yellow", 3))

    # Lower second rolled sky-chart resting on counter (y=14..16)
    cv.put(7, 14, cv.c("soil", 2))     # lower scroll spiral end
    cv.put(8, 14, cv.c("yellow", 5))
    cv.put(9, 14, cv.c("blue", 4))     # azure silk ribbon
    cv.put(10, 14, cv.c("yellow", 5))

    cv.put(7, 15, cv.c("yellow", 4))
    cv.put(8, 15, cv.c("straw", 5))
    cv.put(9, 15, cv.c("blue", 2))
    cv.put(10, 15, cv.c("straw", 4))

    cv.hline(7, 10, 16, cv.c("yellow", 3))
    cv.hline(7, 10, 17, cv.c("wood", 2))

    # --- Counter Right (x=11..14, y=13..17): Segmented Brass Spyglass on Cradle ---
    cv.put(11, 13, cv.c("orange", 5))
    cv.put(12, 13, cv.c("orange", 4))

    cv.put(11, 14, cv.c("white", 6))   # gleaming sky-glass objective lens glint
    cv.put(12, 14, cv.c("orange", 5))  # sunlit main brass barrel
    cv.put(13, 14, cv.c("orange", 4))  # mid draw-tube

    cv.put(11, 15, cv.c("glass", 5))   # cyan glass objective lens lower arc
    cv.put(12, 15, cv.c("orange", 3))
    cv.put(13, 15, cv.c("cha", 7))     # narrow draw-tube specular
    cv.put(14, 15, cv.c("orange", 4))  # brass eyepiece

    cv.put(12, 16, cv.c("cha", 4))     # compact brass cradle foot
    cv.put(13, 16, cv.c("orange", 2))
    cv.hline(12, 14, 17, cv.c("wood", 2))

    return cv.im


def make_ov_fruits(pal: LoadedPalette) -> Image.Image:
    """9. si-stall2-ov-fruits.png (16x32):
    Luminous golden cloud-melons & azure sky-berries in two separated woven reed baskets
    (y=11..17) + braided sky-vine swag garland with hanging fruit bunches (y=2..7).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=2..7): Continuous Braided Sky-Vine Garland + Hanging Fruit Bunches ---
    cv.put(3, 2, cv.c("cha", 6))
    cv.put(4, 2, cv.c("green", 4))
    cv.put(5, 2, cv.c("green", 3))
    cv.hline(6, 9, 3, cv.c("green", 3))
    cv.put(7, 3, cv.c("foliage", 5))
    cv.put(10, 2, cv.c("green", 3))
    cv.put(11, 2, cv.c("green", 4))
    cv.put(12, 2, cv.c("cha", 6))

    # Left hanging azure sky-berry bunch (x=3..5, y=3..7)
    cv.put(3, 3, cv.c("green", 5))
    cv.put(4, 3, cv.c("blue", 5))
    cv.put(5, 3, cv.c("blue", 3))
    cv.put(3, 4, cv.c("coolwhite", 5))
    cv.put(4, 4, cv.c("blue", 4))
    cv.put(5, 4, cv.c("blue", 2))
    cv.put(3, 5, cv.c("blue", 4))
    cv.put(4, 5, cv.c("blue", 5))
    cv.put(5, 5, cv.c("blue", 2))
    cv.put(4, 6, cv.c("blue", 3))
    cv.put(4, 7, cv.c("blue", 2))

    # Right hanging miniature golden cloud-melon (x=10..12, y=3..6)
    cv.put(11, 3, cv.c("foliage", 5))
    cv.put(10, 4, cv.c("yellow", 5))
    cv.put(11, 4, cv.c("orange", 5))
    cv.put(12, 4, cv.c("orange", 3))
    cv.put(10, 5, cv.c("orange", 5))
    cv.put(11, 5, cv.c("orange", 4))
    cv.put(12, 5, cv.c("orange", 2))
    cv.put(11, 6, cv.c("orange", 3))

    # --- Counter Left Basket (x=1..6, y=11..17): Luminous Golden Cloud-Melons ---
    cv.put(3, 11, cv.c("foliage", 5))  # teal-green melon stem crown
    cv.put(5, 11, cv.c("green", 4))

    cv.put(2, 12, cv.c("yellow", 5))   # plump golden melon 1
    cv.put(3, 12, cv.c("orange", 5))
    cv.put(4, 12, cv.c("yellow", 5))   # plump golden melon 2
    cv.put(5, 12, cv.c("orange", 5))

    cv.put(1, 13, cv.c("yellow", 5))
    cv.put(2, 13, cv.c("orange", 5))
    cv.put(3, 13, cv.c("orange", 3))   # rib crease between melons
    cv.put(4, 13, cv.c("orange", 5))
    cv.put(5, 13, cv.c("orange", 4))
    cv.put(6, 13, cv.c("orange", 3))

    # Braided reed rim (y=14) & checkered woven basket wall (y=15..16)
    cv.put(1, 14, cv.c("cha", 7))
    cv.put(2, 14, cv.c("orange", 4))
    cv.put(3, 14, cv.c("cha", 7))
    cv.put(4, 14, cv.c("orange", 4))
    cv.put(5, 14, cv.c("cha", 6))
    cv.put(6, 14, cv.c("cha", 5))

    for x in range(1, 7):
        even15 = ((x + 15) % 2 == 0)
        cv.put(x, 15, cv.c("cha", 7) if (even15 and x <= 3) else (cv.c("cha", 6) if even15 else cv.c("cha", 4)))
    for x in range(2, 6):
        even16 = ((x + 16) % 2 == 0)
        cv.put(x, 16, cv.c("cha", 5) if even16 else cv.c("soil", 3))
    cv.hline(2, 5, 17, cv.c("wood", 2))

    # (x=7..8 kept transparent so the two round reed baskets separate cleanly!)

    # --- Counter Right Basket (x=9..14, y=11..17): Glossy Azure Sky-Berries ---
    cv.put(11, 11, cv.c("coolwhite", 5))
    cv.put(12, 11, cv.c("blue", 4))
    cv.put(13, 11, cv.c("green", 5))

    cv.put(10, 12, cv.c("coolwhite", 5))
    cv.put(11, 12, cv.c("blue", 4))
    cv.put(12, 12, cv.c("blue", 5))
    cv.put(13, 12, cv.c("blue", 3))

    cv.put(9, 13, cv.c("green", 4))
    cv.put(10, 13, cv.c("blue", 5))
    cv.put(11, 13, cv.c("blue", 3))
    cv.put(12, 13, cv.c("coolwhite", 5))
    cv.put(13, 13, cv.c("blue", 4))
    cv.put(14, 13, cv.c("blue", 2))

    # Braided reed rim (y=14) & checkered woven basket wall (y=15..16)
    cv.put(9, 14, cv.c("cha", 7))
    cv.put(10, 14, cv.c("blue", 3))
    cv.put(11, 14, cv.c("cha", 7))
    cv.put(12, 14, cv.c("blue", 3))
    cv.put(13, 14, cv.c("cha", 6))
    cv.put(14, 14, cv.c("cha", 4))

    for x in range(9, 15):
        even15 = ((x + 15) % 2 == 0)
        cv.put(x, 15, cv.c("cha", 7) if (even15 and x <= 11) else (cv.c("cha", 6) if even15 else cv.c("cha", 4)))
    for x in range(10, 14):
        even16 = ((x + 16) % 2 == 0)
        cv.put(x, 16, cv.c("cha", 5) if even16 else cv.c("soil", 3))
    cv.hline(10, 13, 17, cv.c("wood", 2))

    return cv.im


def make_ov_charms(pal: LoadedPalette) -> Image.Image:
    """10. si-stall2-ov-charms.png (16x32):
    Hanging glass windchimes & white-feather talismans on eave rod (y=2..8)
    + stepped ivory/brass rack of luminous cyan, azure & gold sky-vials on counter (y=11..17).
    """
    cv = Canvas(16, 32, pal)

    # --- Eave (y=2..8): Brass Hanging Bar + Glass Windchimes + White-Feather Talismans ---
    cv.hline(2, 13, 2, cv.c("cha", 6))
    cv.put(2, 2, cv.c("orange", 5))
    cv.put(13, 2, cv.c("cha", 4))

    # 1) Left Glass Windchime Bell + Fluttering Azure Slip (x=3..5, y=3..8)
    cv.put(4, 3, cv.c("orange", 5))
    cv.put(3, 4, cv.c("white", 6))
    cv.put(4, 4, cv.c("glass", 6))
    cv.put(5, 4, cv.c("glass", 4))
    cv.put(3, 5, cv.c("glass", 6))
    cv.put(4, 5, cv.c("glass", 5))
    cv.put(5, 5, cv.c("glass", 3))
    cv.put(4, 6, cv.c("orange", 5))   # golden clapper bead
    cv.put(4, 7, cv.c("blue", 5))     # fluttering azure tanzaku wind-slip
    cv.put(3, 8, cv.c("blue", 4))

    # 2) Center Twin White-Feather Talismans with Gold/Coral Cord Knot (x=7..8, y=3..8)
    cv.put(7, 3, cv.c("red", 4))      # coral talisman bead
    cv.put(8, 3, cv.c("orange", 5))   # gold silk knot
    cv.put(7, 4, cv.c("white", 6))
    cv.put(8, 4, cv.c("coolwhite", 5))
    cv.put(6, 5, cv.c("white", 6))
    cv.put(7, 5, cv.c("white", 6))
    cv.put(8, 5, cv.c("coolwhite", 4))
    cv.put(7, 6, cv.c("white", 6))
    cv.put(8, 6, cv.c("coolwhite", 5))
    cv.put(7, 7, cv.c("coolwhite", 5))
    cv.put(8, 7, cv.c("coolwhite", 3))
    cv.put(7, 8, cv.c("white", 6))    # tapered white primary feather tip

    # 3) Right Glass Windchime + Small Wing Feather Talisman (x=10..13, y=3..8)
    cv.put(11, 3, cv.c("orange", 4))
    cv.put(10, 4, cv.c("white", 6))
    cv.put(11, 4, cv.c("teal", 5))
    cv.put(12, 4, cv.c("glass", 4))
    cv.put(10, 5, cv.c("glass", 6))
    cv.put(11, 5, cv.c("teal", 4))
    cv.put(12, 5, cv.c("glass", 3))
    cv.put(11, 6, cv.c("orange", 4))
    cv.put(11, 7, cv.c("coolwhite", 5))
    cv.put(12, 8, cv.c("blue", 4))

    cv.put(13, 3, cv.c("orange", 4))
    cv.put(13, 4, cv.c("white", 6))
    cv.put(13, 5, cv.c("coolwhite", 5))
    cv.put(13, 6, cv.c("coolwhite", 4))

    # --- Counter (y=11..17): Pale-Ivory & Brass Rack of 4 Luminous Sky-Vials ---
    # Vial 1 (x=2..4): Radiant Cyan Aether Flask
    cv.put(3, 12, cv.c("cha", 6))       # cork stopper
    cv.put(2, 13, cv.c("white", 6))     # glass glint
    cv.put(3, 13, cv.c("foliage", 6))
    cv.put(4, 13, cv.c("teal", 3))
    cv.put(2, 14, cv.c("foliage", 6))
    cv.put(3, 14, cv.c("foliage", 5))
    cv.put(4, 14, cv.c("teal", 2))
    cv.put(3, 15, cv.c("foliage", 4))

    # Vial 2 (x=5..7): Tall Azure Starlight Vial
    cv.put(6, 11, cv.c("orange", 5))    # gold stopper
    cv.put(6, 12, cv.c("glass", 6))     # slender neck
    cv.put(5, 13, cv.c("white", 6))
    cv.put(6, 13, cv.c("blue", 5))
    cv.put(7, 13, cv.c("blue", 3))
    cv.put(5, 14, cv.c("blue", 5))
    cv.put(6, 14, cv.c("blue", 4))
    cv.put(7, 14, cv.c("blue", 2))
    cv.put(6, 15, cv.c("blue", 3))

    # Vial 3 (x=8..10): Luminous Cloud-Gold Elixir Vial
    cv.put(9, 11, cv.c("cha", 6))       # cork stopper
    cv.put(9, 12, cv.c("white", 6))
    cv.put(8, 13, cv.c("yellow", 5))
    cv.put(9, 13, cv.c("orange", 5))
    cv.put(10, 13, cv.c("orange", 3))
    cv.put(8, 14, cv.c("orange", 5))
    cv.put(9, 14, cv.c("orange", 4))
    cv.put(10, 14, cv.c("orange", 2))
    cv.put(9, 15, cv.c("orange", 3))

    # Vial 4 (x=11..13): Mint-Teal Wind-Essence Bottle
    cv.put(12, 12, cv.c("orange", 4))
    cv.put(11, 13, cv.c("white", 6))
    cv.put(12, 13, cv.c("teal", 5))
    cv.put(13, 13, cv.c("glass", 4))
    cv.put(11, 14, cv.c("teal", 5))
    cv.put(12, 14, cv.c("teal", 4))
    cv.put(13, 14, cv.c("teal", 2))
    cv.put(12, 15, cv.c("teal", 3))

    # Carved pale-ivory & brass vial tray base (x=2..13, y=15..16) + contact shadow (y=17)
    cv.put(2, 15, cv.c("orange", 5))
    cv.put(5, 15, cv.c("cedar", 5))
    cv.put(8, 15, cv.c("cedar", 5))
    cv.put(11, 15, cv.c("cedar", 4))
    cv.put(13, 15, cv.c("orange", 3))

    cv.put(2, 16, cv.c("orange", 4))
    for x in range(3, 13):
        cv.put(x, 16, cv.c("cedar", 6) if x % 3 != 0 else cv.c("orange", 4))
    cv.put(13, 16, cv.c("orange", 2))
    cv.hline(2, 13, 17, cv.c("wood", 2))

    return cv.im


# =============================================================================
# 4. Lower Courtyard Snap: si-stall2-seat-cloud.png (32x32)
#    Carved pale-timber sky-dock bench + small brass-trimmed round table
#    with tea cup + grounded contact shadow
# =============================================================================
def make_seat_cloud(pal: LoadedPalette) -> Image.Image:
    """11. si-stall2-seat-cloud.png (32x32):
    True 3/4 orthographic carved pale-ivory timber sky-dock bench (x=3..26, y=4..16)
    behind a small brass-trimmed round sky-table (x=11..23, y=17..29) holding a
    steaming azure-and-white porcelain tea cup, anchored by grounded contact shadows.
    """
    cv = Canvas(32, 32, pal)

    # -------------------------------------------------------------------------
    # A. Bench Grounded Contact Shadow Footprint (x=3..26, y=15..17)
    # -------------------------------------------------------------------------
    cv.rect(4, 15, 25, 16, cv.c("pavement", 0))
    cv.hline(3, 26, 16, cv.c("asphalt", 1))
    cv.hline(5, 24, 17, cv.c("ink", 1))

    # -------------------------------------------------------------------------
    # B. Carved Pale-Timber Sky-Dock Bench (x=3..26, y=4..16)
    # -------------------------------------------------------------------------
    # Gilded-brass wing-scroll finials atop left (x=3..4) & right (x=25..26) posts
    cv.put(3, 4, cv.c("orange", 5))
    cv.put(4, 4, cv.c("orange", 4))
    cv.put(25, 4, cv.c("orange", 4))
    cv.put(26, 4, cv.c("orange", 2))

    # Carved pale-ivory upper backrest crest rail (x=5..24, y=4..5) with center brass cloud emblem
    cv.hline(5, 24, 4, cv.c("yellow", 5))
    cv.put(14, 4, cv.c("orange", 5))
    cv.put(15, 4, cv.c("orange", 4))
    cv.hline(5, 24, 5, cv.c("cedar", 5))
    cv.put(14, 5, cv.c("foliage", 6))  # tiny inlaid cyan sky-gem on backrest crest
    cv.put(15, 5, cv.c("teal", 3))

    # Open breezy balustrade backrest spindles (y=6..7) between sturdy side posts
    for y in (6, 7):
        cv.put(3, y, cv.c("cedar", 6))
        cv.put(4, y, cv.c("cedar", 4))
        cv.put(25, y, cv.c("cedar", 5))
        cv.put(26, y, cv.c("cedar", 2))
        for sx in (7, 10, 14, 15, 19, 22):
            cv.put(sx, y, cv.c("cedar", 5) if y == 6 else cv.c("cedar", 4))

    # Curved pale-timber armrests with gilded-brass cuffs at left (x=3..4) & right (x=25..26), y=8..12
    for y in range(8, 13):
        cv.put(3, y, cv.c("yellow", 5) if y == 8 else cv.c("cedar", 6))
        cv.put(4, y, cv.c("orange", 5) if y == 9 else cv.c("cedar", 4))
        cv.put(25, y, cv.c("yellow", 4) if y == 8 else cv.c("cedar", 5))
        cv.put(26, y, cv.c("orange", 3) if y == 9 else cv.c("cedar", 2))

    # Broad 3/4 horizontal pale-ivory planked bench seat plane (x=5..24, y=8..11)
    for y in range(8, 12):
        for x in range(5, 25):
            if y == 8:
                col = cv.c("cedar", 5)
            elif y == 9:
                col = cv.c("white", 6) if x <= 12 else cv.c("yellow", 5)
            elif y == 10:
                col = cv.c("straw", 4) if x in (9, 15, 20) else cv.c("straw", 5)
            else:
                col = cv.c("cedar", 6) if x <= 16 else cv.c("cedar", 5)
            cv.put(x, y, col)

    # Woven Azure-Blue & Gold-Piped Sky-Harbor Seat Cushion on left side of bench (x=6..13, y=8..11)
    cv.hline(6, 13, 8, cv.c("blue", 5))
    cv.put(6, 8, cv.c("orange", 5))
    cv.put(13, 8, cv.c("orange", 4))
    for x in range(6, 14):
        cv.put(x, 9, cv.c("blue", 4) if x < 12 else cv.c("blue", 3))
        cv.put(x, 10, cv.c("blue", 3) if x < 11 else cv.c("blue", 2))
    cv.put(9, 9, cv.c("orange", 5))    # quilted gold button tuft
    cv.hline(6, 13, 11, cv.c("blue", 2))
    cv.put(6, 11, cv.c("orange", 4))
    cv.put(13, 11, cv.c("orange", 3))

    # Sunlit gilded-brass & ivory seat front bullnose lip (y=12) + carved skirt apron (y=13)
    cv.put(3, 12, cv.c("orange", 5))
    cv.hline(4, 25, 12, cv.c("yellow", 5))
    for gx in (4, 11, 18, 25):
        cv.put(gx, 12, cv.c("orange", 5) if gx < 20 else cv.c("orange", 4))
    cv.put(26, 12, cv.c("orange", 3))

    cv.hline(3, 26, 13, cv.c("cedar", 3))
    cv.hline(5, 24, 13, cv.c("cha", 5))

    # Carved pale-timber bench legs & horizontal stretcher bar (y=14..16)
    for y in (14, 15, 16):
        # Left leg pair (x=4..5)
        cv.put(4, y, cv.c("cedar", 5) if y < 16 else cv.c("cedar", 3))
        cv.put(5, y, cv.c("cedar", 3) if y < 16 else cv.c("wood", 2))
        # Center recessed support leg (x=14..15)
        cv.put(14, y, cv.c("cedar", 4) if y < 16 else cv.c("wood", 2))
        cv.put(15, y, cv.c("cedar", 2))
        # Right leg pair (x=24..25)
        cv.put(24, y, cv.c("cedar", 4) if y < 16 else cv.c("wood", 2))
        cv.put(25, y, cv.c("cedar", 2) if y < 16 else cv.c("wood", 1))
    cv.hline(6, 13, 14, cv.c("cedar", 2))
    cv.hline(16, 23, 14, cv.c("cedar", 2))

    # -------------------------------------------------------------------------
    # C. Small Brass-Trimmed Round Table + Steaming Tea Cup (x=11..23, y=16..29)
    # -------------------------------------------------------------------------
    # Grounded elliptical contact shadow under round pedestal tripod (x=12..22, y=27..29)
    cv.hline(13, 21, 27, cv.c("pavement", 0))
    cv.hline(12, 22, 28, cv.c("ink", 1))
    cv.hline(14, 20, 29, cv.c("asphalt", 1))

    # Turned pale-ivory central pedestal & 3 gilded-brass splayed tripod feet (y=24..28)
    for y in (24, 25, 26):
        cv.put(16, y, cv.c("cedar", 5))
        cv.put(17, y, cv.c("cedar", 4))
        cv.put(18, y, cv.c("cedar", 2))
    # Left brass tripod foot (x=13..15, y=26..27)
    cv.put(14, 26, cv.c("orange", 4))
    cv.put(15, 26, cv.c("cedar", 4))
    cv.put(13, 27, cv.c("orange", 5))
    cv.put(14, 27, cv.c("orange", 3))
    # Center-front brass foot (x=17, y=27..28)
    cv.put(17, 27, cv.c("orange", 4))
    cv.put(17, 28, cv.c("cha", 4))
    # Right brass tripod foot (x=19..21, y=26..27)
    cv.put(19, 26, cv.c("cedar", 3))
    cv.put(20, 26, cv.c("orange", 3))
    cv.put(20, 27, cv.c("orange", 3))
    cv.put(21, 27, cv.c("orange", 2))

    # True 3/4 elliptical round tabletop (13px wide x 7px deep: x=11..23, y=18..24, ry/rx = 0.54)
    row_spans = {
        18: (14, 20),
        19: (12, 22),
        20: (11, 23),
        21: (11, 23),
        22: (11, 23),
        23: (12, 22),
        24: (14, 20),
    }
    for y, (rx0, rx1) in row_spans.items():
        for x in range(rx0, rx1 + 1):
            is_rim = (y in (18, 24)) or (x in (rx0, rx1))
            if is_rim:
                # Gleaming gilded-brass round rim molding (NW bright -> SE burnished)
                if y <= 20 and x <= 17:
                    col = cv.c("orange", 5)
                elif y <= 22 and x <= 20:
                    col = cv.c("orange", 4)
                else:
                    col = cv.c("orange", 3)
            else:
                # Pale-ivory & celeste-inlaid smooth tabletop interior
                if (x, y) in ((17, 20), (17, 21)):
                    col = cv.c("glass", 5)
                elif x <= 16 and y <= 20:
                    col = cv.c("white", 6)
                elif x <= 19 and y <= 21:
                    col = cv.c("yellow", 5)
                else:
                    col = cv.c("straw", 5)
            cv.put(x, y, col)

    # Shaded brass table apron thickness underneath front elliptical arc (y=24..25)
    cv.put(12, 24, cv.c("cha", 4))
    cv.put(13, 24, cv.c("orange", 2))
    cv.put(21, 24, cv.c("orange", 2))
    cv.put(22, 24, cv.c("cha", 3))
    cv.hline(14, 20, 25, cv.c("cha", 3))

    # Porcelain Sky-Tea Cup on Saucer (x=14..18, y=18..21) + Delicate Steam Wisp (y=16..17)
    cv.put(16, 16, cv.c("coolwhite", 5))  # upper curl of warm tea steam
    cv.put(15, 17, cv.c("white", 6))      # lower wisp of tea steam

    # Cup rim & glowing cyan-emerald sky-herb tea surface (y=18..19)
    cv.put(15, 18, cv.c("white", 6))
    cv.put(16, 18, cv.c("white", 6))
    cv.put(17, 18, cv.c("coolwhite", 4))

    cv.put(14, 19, cv.c("white", 6))
    cv.put(15, 19, cv.c("foliage", 6))    # luminous sky-tea brew highlight
    cv.put(16, 19, cv.c("foliage", 5))    # fragrant teal sky-tea
    cv.put(17, 19, cv.c("white", 5))
    cv.put(18, 19, cv.c("orange", 5))     # dainty gilded cup handle

    # Azure-banded porcelain cup body & saucer (y=20..21)
    cv.put(14, 20, cv.c("white", 6))
    cv.put(15, 20, cv.c("blue", 4))
    cv.put(16, 20, cv.c("blue", 3))
    cv.put(17, 20, cv.c("coolwhite", 3))

    cv.hline(14, 17, 21, cv.c("coolwhite", 4))
    cv.put(14, 21, cv.c("white", 6))
    cv.put(17, 21, cv.c("wood", 2))       # crisp 1px saucer contact shadow on table

    # Tiny golden honey-biscuit on small plate beside tea cup (x=19..20, y=20..21)
    cv.put(19, 20, cv.c("orange", 5))
    cv.put(20, 20, cv.c("orange", 4))
    cv.put(19, 21, cv.c("white", 5))
    cv.put(20, 21, cv.c("coolwhite", 3))

    return cv.im


# =============================================================================
# 5. Mechanical Seam, Overlay Transparency & Preview Composite Verification
# =============================================================================
def check_seam(left_im: Image.Image, right_im: Image.Image, label: str) -> tuple[int, int]:
    """Return (alpha_mismatches, rgb_mismatches) between left[:, -1] and right[:, 0]."""
    la = np.asarray(left_im)
    ra = np.asarray(right_im)
    if la.shape[0] != ra.shape[0]:
        raise ValueError(f"Height mismatch on seam {label}: {la.shape[0]} != {ra.shape[0]}")
    l_op = la[:, -1, 3] == 255
    r_op = ra[:, 0, 3] == 255
    alpha_mm = int((l_op != r_op).sum())
    rgb_mm = int((la[:, -1, :] != ra[:, 0, :]).any(axis=-1).sum())
    return alpha_mm, rgb_mm


def verify_overlay_contract(name: str, im: Image.Image) -> float:
    """Verify overlay transparency (>=45% transparent) and clean eave/counter alignment."""
    if im.size != (16, 32):
        raise ValueError(f"{name}: expected 16x32, got {im.size}")
    arr = np.asarray(im)
    alpha = arr[:, :, 3]
    total_px = 16 * 32
    trans_px = int((alpha == 0).sum())
    trans_ratio = trans_px / float(total_px)
    if trans_ratio < 0.45:
        raise ValueError(f"{name}: transparent ratio {trans_ratio:.3f} < 0.45 minimum")

    # Safe side margins x=0 and x=15 kept transparent
    if int(alpha[:, 0].sum()) != 0 or int(alpha[:, 15].sum()) != 0:
        raise ValueError(f"{name}: x=0 and x=15 must remain transparent")

    # Only eave (y=0..8) and counter (y=11..18) zones populated
    eave_opaque = int((alpha[0:9, :] == 255).sum())
    counter_opaque = int((alpha[11:19, :] == 255).sum())
    outside_opaque = int((alpha[9:11, :] == 255).sum()) + int((alpha[19:32, :] == 255).sum())
    if eave_opaque == 0 or counter_opaque == 0:
        raise ValueError(f"{name}: must populate both eave (y=0..8) and counter (y=11..18)")
    if outside_opaque != 0:
        raise ValueError(f"{name}: found {outside_opaque} stray pixels outside eave/counter zones")
    return trans_ratio


def build_preview_4x(
    pal: LoadedPalette,
    parts: dict[str, Image.Image],
    out_path: Path,
) -> tuple[int, int]:
    """Build 4x nearest-neighbor composite showing:
      - Top: two 4x3 assembled stalls featuring all 4 overlays + 32x32 sky-dock bench on dark neutral ground
      - Bottom: raw transparent overlays, raw roof tiles, and raw 32x32 bench on 2-tone dark neutral checker
    """
    scene_w, scene_h = 180, 96
    ground_a = pal_color(pal, "asphalt", 2)    # #313b49 dark neutral slate ground
    ground_b = pal_color(pal, "flagstone", 1)  # #3b4550 subtle stone fleck
    joint_c = pal_color(pal, "steel", 1)       # #273341 subtle 16px stone slab joint

    canvas = Image.new("RGBA", (scene_w, scene_h), ground_a)
    for y in range(0, 58):
        for x in range(0, scene_w):
            if (x % 16 == 0) or (y % 16 == 0):
                canvas.putpixel((x, y), joint_c)
            elif (x * 7 + y * 13) % 29 == 0:
                canvas.putpixel((x, y), ground_b)

    roof_seq = ["si-stall2-roof-l", "si-stall2-roof-m", "si-stall2-roof-m", "si-stall2-roof-r"]
    bay_seq = ["si-stall2-bay-l", "si-stall2-bay-m", "si-stall2-bay-m", "si-stall2-bay-r"]

    def make_base_stall() -> Image.Image:
        st = Image.new("RGBA", (64, 48), TRANSPARENT)
        for col, pid in enumerate(roof_seq):
            st.alpha_composite(parts[pid], (col * 16, 0))
        for col, pid in enumerate(bay_seq):
            st.alpha_composite(parts[pid], (col * 16, 16))
        return st

    base_stall = make_base_stall()
    s_arr = np.asarray(base_stall)
    v_alpha_mm = int(((s_arr[15, :, 3] == 255) != (s_arr[16, :, 3] == 255)).sum())
    interior_holes = int((s_arr[2:48, 1:63, 3] == 0).sum())

    # Stall A at (4, 5) with ov-crystals & ov-compass on middle bays (cols 1 & 2)
    stall_a = base_stall.copy()
    stall_a.alpha_composite(parts["si-stall2-ov-crystals"], (16, 16))
    stall_a.alpha_composite(parts["si-stall2-ov-compass"], (32, 16))
    canvas.alpha_composite(stall_a, (4, 5))

    # Stall B at (74, 5) with ov-fruits & ov-charms on middle bays (cols 1 & 2)
    stall_b = base_stall.copy()
    stall_b.alpha_composite(parts["si-stall2-ov-fruits"], (16, 16))
    stall_b.alpha_composite(parts["si-stall2-ov-charms"], (32, 16))
    canvas.alpha_composite(stall_b, (74, 5))

    # 32x32 Sky-dock bench & round table snapped on dark neutral courtyard ground at (143, 21)
    canvas.alpha_composite(parts["si-stall2-seat-cloud"], (143, 21))

    # Divider line at y=58
    div_c = pal_color(pal, "steel", 3)
    for x in range(scene_w):
        canvas.putpixel((x, 58), div_c)

    # Bottom strip (y=59..95): 2-tone dark neutral checker for raw overlay & bench inspection
    chk_a = pal_color(pal, "asphalt", 1)  # #212b39
    chk_b = pal_color(pal, "asphalt", 2)  # #313b49
    for y in range(59, scene_h):
        for x in range(scene_w):
            canvas.putpixel((x, y), chk_a if ((x // 2 + y // 2) % 2 == 0) else chk_b)

    raw_overlays = [
        "si-stall2-ov-crystals",
        "si-stall2-ov-compass",
        "si-stall2-ov-fruits",
        "si-stall2-ov-charms",
    ]
    for idx, pid in enumerate(raw_overlays):
        canvas.alpha_composite(parts[pid], (6 + idx * 20, 61))

    # Raw roof tiles + raw 32x32 seat-cloud on checker
    canvas.alpha_composite(parts["si-stall2-roof-l"], (90, 61))
    canvas.alpha_composite(parts["si-stall2-roof-m"], (108, 61))
    canvas.alpha_composite(parts["si-stall2-roof-r"], (126, 61))
    canvas.alpha_composite(parts["si-stall2-seat-cloud"], (143, 61))

    preview_4x = canvas.resize((scene_w * 4, scene_h * 4), resample=Image.Resampling.NEAREST)
    preview_4x.save(out_path)
    return v_alpha_mm, interior_holes


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)

    specs = [
        ("si-stall2-roof-l", "roof_left", 1, 1, False, make_roof_left),
        ("si-stall2-roof-m", "roof_mid", 1, 1, False, make_roof_mid),
        ("si-stall2-roof-r", "roof_right", 1, 1, False, make_roof_right),
        ("si-stall2-bay-l", "wall_left", 1, 2, True, make_bay_left),
        ("si-stall2-bay-m", "wall_mid", 1, 2, True, make_bay_mid),
        ("si-stall2-bay-r", "wall_right", 1, 2, True, make_bay_right),
        ("si-stall2-ov-crystals", "prop_addon", 1, 2, False, make_ov_crystals),
        ("si-stall2-ov-compass", "prop_addon", 1, 2, False, make_ov_compass),
        ("si-stall2-ov-fruits", "prop_addon", 1, 2, False, make_ov_fruits),
        ("si-stall2-ov-charms", "prop_addon", 1, 2, False, make_ov_charms),
        ("si-stall2-seat-cloud", "prop_addon", 2, 2, False, make_seat_cloud),
    ]

    images: dict[str, Image.Image] = {}
    print(f"Loaded palette: {pal.name} ({len(pal.allowed_rgb)} locked colors) from {PALETTE_PATH}")
    print("-" * 118)

    failures: list[str] = []
    for pid, role, tw, th, grounded, fn in specs:
        im = fn(pal)
        out_png = PARTS_DIR / f"{pid}.png"
        im.save(out_png)
        images[pid] = im

        rep = verify_part_image(out_png, pal)
        role_errs = verify_part_role_rules(
            {"id": pid, "role": role, "w": tw, "h": th, "grounded": grounded},
            out_png,
            pal,
        )
        trans_pct = 100.0 * (1.0 - rep.opaque_pixels / float(rep.width * rep.height))
        if pid.startswith("si-stall2-ov-"):
            verify_overlay_contract(pid, im)

        sha = pixel_sha256(im)[:12]
        ok = rep.ok and not role_errs and rep.palette_violations == 0 and rep.alpha_violations == 0 and rep.pure_black_pixels == 0
        print(
            f"{pid:22s} | {rep.width:2d}x{rep.height:2d} | ok={str(ok):5s} | "
            f"opaque={rep.opaque_pixels:3d} (trans={trans_pct:4.1f}%) | cols={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"dark0={rep.interior_dark0_ratio:.3f} | sha={sha}"
        )
        if not ok:
            err_msg = f"{pid}: {list(rep.errors) + role_errs}"
            print(f"  ERRORS: {err_msg}")
            failures.append(err_msg)

    print("-" * 118)
    seam_pairs = [
        ("si-stall2-roof-l", "si-stall2-roof-m"),
        ("si-stall2-roof-m", "si-stall2-roof-m"),
        ("si-stall2-roof-m", "si-stall2-roof-r"),
        ("si-stall2-bay-l", "si-stall2-bay-m"),
        ("si-stall2-bay-m", "si-stall2-bay-m"),
        ("si-stall2-bay-m", "si-stall2-bay-r"),
    ]
    total_alpha_mm = 0
    total_rgb_mm = 0
    for lid, rid in seam_pairs:
        amm, rmm = check_seam(images[lid], images[rid], f"{lid} -> {rid}")
        total_alpha_mm += amm
        total_rgb_mm += rmm
        print(f"Seam {lid:18s} -> {rid:18s} | alphaMismatches={amm} | rgbMismatches={rmm}")
        if amm != 0 or rmm != 0:
            failures.append(f"Seam mismatch {lid} -> {rid}: alpha={amm}, rgb={rmm}")

    preview_path = OUT_DIR / "preview_4x.png"
    v_alpha_mm, interior_holes = build_preview_4x(pal, images, preview_path)
    print("-" * 118)
    print(
        f"Preview 4x saved: {preview_path} ({180 * 4}x{96 * 4}) | "
        f"hAlphaMM={total_alpha_mm} | hRgbMM={total_rgb_mm} | "
        f"vAlphaMM={v_alpha_mm} | interiorHoles={interior_holes}"
    )

    if v_alpha_mm != 0 or interior_holes != 0:
        failures.append(f"Vertical/interior assembly mismatch: vAlphaMM={v_alpha_mm}, holes={interior_holes}")

    if failures:
        raise ValueError("Verification failed:\n  " + "\n  ".join(failures))


if __name__ == "__main__":
    main()
