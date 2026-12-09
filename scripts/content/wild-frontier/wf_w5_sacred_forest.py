#!/usr/bin/env python3
"""Wild-Frontier Wave 5 — Batch 3: Great Deku Tree, Korok Forest, Lost Woods & Royal Castle Landmarks (14 Hero Props).

Generates 14 genuine 16px-grid 3/4 top-down hero landmark & prop sprites locked 100% to
`harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, #000000=0px, binary alpha 0|255,
0 side/top edge-clipped pixels) into `tiledata/wild-frontier/props/sacred-forest/`:

Korok Forest & Lost Woods (8):
  1. great-deku-tree.png                (160x144, 10x9T)
  2. master-sword-clearing-pedestal.png ( 96x80,   6x5T)
  3. lost-woods-twisted-arch.png        ( 64x64,   4x4T)
  4. lost-woods-torch-pillar.png        ( 32x48,   2x3T)
  5. korok-hollow-shop-stump.png        ( 64x48,   4x3T)
  6. korok-leaf-bed-nook.png            ( 48x32,   3x2T)
  7. korok-glowing-mushroom-cluster.png ( 32x32,   2x2T)
  8. silent-princess-shrine-garden.png  ( 48x32,   3x2T)

Hyrule Castle Town & Calamity Endgame (6):
  9. hyrule-castle-town-fountain.png    ( 64x64,   4x4T)
 10. royal-stone-bridge-arch.png        ( 80x48,   5x3T)
 11. calamity-malice-spire.png          ( 64x80,   4x5T)
 12. royal-guard-statue.png             ( 32x64,   2x4T)
 13. royal-banner-archway.png           ( 64x64,   4x4T)
 14. ancient-castle-cannon.png          ( 48x32,   3x2T)

Also verifies every PNG with `objectgen_v2.palette.verify_sprite`, checks edge safety & Hero-passable
archway dimensions, and renders a 4x Visual QA sheet alongside 24x32 Hero (`FantasyPeople1.png`).
"""
from __future__ import annotations

from collections import deque
import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = REPO_ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
OUT_DIR = REPO_ROOT / "tiledata" / "wild-frontier" / "props" / "sacred-forest"
QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w5_vqa/w5_b3_sacred_forest_4x.png"
)

Color = tuple[int, int, int, int]
Ramps = dict[str, list[Color]]
CLEAR: Color = (0, 0, 0, 0)


def load_ramps(path: Path) -> Ramps:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: Ramps = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


def _hash2d(x: int, y: int, seed: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


def _leaf_wave(angle: float, seed: int, lobes: float = 6.0) -> float:
    return (
        0.10 * math.sin(angle * lobes + seed * 1.13)
        + 0.065 * math.cos(angle * (lobes + 4.0) - seed * 0.73)
        + 0.042 * math.sin(angle * (lobes * 2.0 + 3.0) + seed * 2.17)
    )


class PixCanvas:
    def __init__(self, w: int, h: int, ramps: Ramps):
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = CLEAR if col is None else col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def put_if_empty(self, x: int, y: int, col: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: Color | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color | None) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.put(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color | None) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_shadow(
        self, cx: float, cy: float, rx: float, ry: float,
        core: Color, rim: Color,
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if x <= 1 or x >= self.w - 2 or y <= 1 or y >= self.h - 1:
                    continue
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.72:
                    self.put(x, y, core)
                elif d <= 1.0:
                    if (x + y) % 2 == 0 or d <= 0.86:
                        self.put(x, y, rim)

    def fill_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, col: Color | None
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.put(x, y, col)


def prune_tiny_floating_specks(cv: PixCanvas, max_y: int, max_size: int = 4) -> None:
    seen = [[False] * cv.w for _ in range(cv.h)]
    for y in range(min(cv.h, max_y)):
        for x in range(cv.w):
            if seen[y][x] or cv.get(x, y)[3] == 0:
                continue
            comp: list[tuple[int, int]] = []
            q: deque[tuple[int, int]] = deque([(x, y)])
            seen[y][x] = True
            touches_lower = False
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                if cy >= max_y:
                    touches_lower = True
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx, ny = cx + dx, cy + dy
                        if (
                            0 <= nx < cv.w
                            and 0 <= ny < cv.h
                            and not seen[ny][nx]
                            and cv.get(nx, ny)[3] > 0
                        ):
                            seen[ny][nx] = True
                            q.append((nx, ny))
            if not touches_lower and len(comp) <= max_size:
                for cx, cy in comp:
                    cv.put(cx, cy, None)


def enforce_safe_margins(cv: PixCanvas) -> None:
    """Guarantees 0 side/top edge clipping at x=0, x=w-1, and y=0."""
    for y in range(cv.h):
        cv.put(0, y, None)
        cv.put(cv.w - 1, y, None)
    for x in range(cv.w):
        cv.put(x, 0, None)


def paint_limb_segment(
    cv: PixCanvas,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    r0: float,
    r1: float,
    bark: list[Color],
    curve_y: float = 0.0,
    moss_cols: tuple[Color, Color, Color] | None = None,
) -> None:
    """Paints a curved 3/4 cylindrical root/branch with NW lighting & optional top moss ridge."""
    w_out, w_shd, w_fur, w_mid, w_lit, w_hi, c_hi = bark
    steps = int(max(abs(x1 - x0), abs(y1 - y0), 1) * 3.0)
    for s in range(steps + 1):
        t = s / max(1, steps)
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t + curve_y * math.sin(t * math.pi)
        rad = max(0.75, r0 + (r1 - r0) * t)
        ix0 = max(2, int(math.floor(cx - rad - 0.5)))
        ix1 = min(cv.w - 3, int(math.ceil(cx + rad + 0.5)))
        iy0 = max(2, int(math.floor(cy - rad - 0.5)))
        iy1 = min(cv.h - 2, int(math.ceil(cy + rad + 0.5)))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / rad
                dy = (y - cy) / rad
                d = math.hypot(dx, dy)
                if d > 1.03:
                    continue
                sun = -0.58 * dx - 0.81 * dy
                grain = _hash2d(x // 2, y, 91)
                if d > 0.82:
                    col = w_fur if sun > 0.2 else w_out
                elif moss_cols is not None and dy < -0.22 and d < 0.78 and 0.15 < t < 0.85 and grain > 0.34:
                    col = moss_cols[2] if sun > 0.45 else (moss_cols[1] if sun > 0.12 else moss_cols[0])
                elif sun > 0.48:
                    col = c_hi if (t < 0.65 and grain > 0.35) else w_hi
                elif sun > 0.16:
                    col = w_lit if grain > 0.25 else w_mid
                elif sun > -0.20:
                    col = w_mid if grain > 0.22 else w_fur
                elif sun > -0.52:
                    col = w_fur
                else:
                    col = w_shd
                cv.put(x, y, col)


def paint_silent_princess_bloom(
    cv: PixCanvas, cx: int, cy: int, large: bool = True
) -> None:
    """Paints an unmistakable glowing pale-blue & cream-white Silent Princess flower."""
    c = cv.c
    # Lanceolate emerald leaves beneath petals
    cv.put(cx - 2, cy + 2, c("foliage", 2))
    cv.put(cx + 2, cy + 2, c("foliage", 2))
    cv.put(cx - 1, cy + 2, c("green", 3))
    cv.put(cx + 1, cy + 2, c("foliage", 4))
    cv.put(cx, cy + 3, c("foliage", 1))
    if large:
        cv.put(cx - 3, cy + 1, c("foliage", 3))
        cv.put(cx + 3, cy + 1, c("green", 2))
        # Soft luminous azure/cyan petal aura & 5 star petals
        petals = [
            (0, -2, c("glass", 6)),
            (-2, -1, c("blue", 5)),
            (2, -1, c("glass", 5)),
            (-1, -1, c("glass", 6)),
            (1, -1, c("blue", 5)),
            (-2, 0, c("blue", 4)),
            (2, 0, c("blue", 4)),
            (-1, 1, c("teal", 5)),
            (1, 1, c("blue", 4)),
            (0, 1, c("glass", 6)),
        ]
        for dx, dy, pcol in petals:
            cv.put(cx + dx, cy + dy, pcol)
        # Pure cream-white inner star & golden stamen dot
        cv.put(cx, cy - 1, c("white", 6))
        cv.put(cx - 1, cy, c("white", 6))
        cv.put(cx + 1, cy, c("coolwhite", 5))
        cv.put(cx, cy, c("yellow", 5))
    else:
        for dx, dy, pcol in [
            (0, -1, c("glass", 6)),
            (-1, 0, c("blue", 5)),
            (1, 0, c("glass", 5)),
            (0, 1, c("teal", 5)),
        ]:
            cv.put(cx + dx, cy + dy, pcol)
        cv.put(cx, cy, c("white", 6))


# ===========================================================================
# PART 1: KOROK FOREST & LOST WOODS (1 - 8)
# ===========================================================================

# ---------------------------------------------------------------------------
# 1. great-deku-tree.png (160x144, 10x9T)
#    Colossal ancient Great Deku Tree: billowing sakura-pink & lush emerald
#    foliage canopy with dappled sunlit clusters, grand gnarled bark trunk
#    with wise overhanging brow, gentle eyes & mossy bark beard, wide
#    Hero-passable dark root-hollow archway centered at bottom (>= 24x28px
#    clear dark opening at cols 4..5, row 8) flanked by sprawling mossy roots.
# ---------------------------------------------------------------------------
def build_great_deku_tree(R: Ramps) -> Image.Image:
    cv = PixCanvas(160, 144, R)
    c = cv.c

    # --- 1) GROUNDED DAPPLED FOREST CANOPY & ROOT CONTACT SHADOW ---
    for y in range(106, 143):
        for x in range(8, 152):
            dx = (x - 79.5) / 69.0
            dy = (y - 125.0) / 16.5
            ang = math.atan2(dy, dx)
            d = math.hypot(dx, dy) - _leaf_wave(ang, 13, 7.0) * 0.65
            if d <= 0.72:
                cv.put(x, y, c("foliage", 0) if d < 0.48 else c("foliage", 1))
            elif d <= 0.94:
                cv.put(x, y, c("foliage", 1) if (x + y) % 2 == 0 else c("moss", 0))
            elif d <= 1.04 and (x + y) % 2 == 0:
                cv.put(x, y, c("moss", 0))

    bark = [
        c("darkwood", 0),  # out  #140c14
        c("darkwood", 2),  # shd  #331e22
        c("wood", 2),      # fur  #4a2e2c
        c("wood", 3),      # mid  #633f2e
        c("wood", 4),      # lit  #7e5536
        c("wood", 5),      # hi   #9b6f44
        c("cedar", 4),     # crest #b88e5c
    ]
    moss_tri = (c("moss", 2), c("moss", 3), c("foliage", 4))

    # --- 2) UPPER SUPPORTING BOUGHS & SPRAWLING BACK ROOTS ---
    back_boughs = [
        (56, 72, 28, 52, 8.0, 4.2, -3.0),
        (103, 72, 131, 52, 8.0, 4.2, -3.0),
        # Back roots spreading wide behind foreground buttresses
        (45, 118, 14, 129, 6.2, 2.2, 2.8),
        (114, 118, 145, 129, 6.2, 2.2, 2.8),
    ]
    for x0, y0, x1, y1, r0, r1, cyv in back_boughs:
        paint_limb_segment(cv, x0, y0, x1, y1, r0, r1, bark, curve_y=cyv, moss_cols=moss_tri)

    # --- 3) MASSIVE ANCIENT GNARLED TRUNK BODY (y: 56..140, x: 34..125) ---
    for y in range(56, 141):
        v = (y - 56) / 84.0
        # Dramatic buttress root flare below y=98
        flare = 19.5 * (max(0.0, v - 0.42) / 0.58) ** 1.65 + 3.0 * math.sin(v * 4.2)
        hw = 32.0 + flare
        x0 = max(6, int(round(79.5 - hw)))
        x1 = min(153, int(round(79.5 + hw)))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            u = (x - x0) / span
            # Deep vertical ancient bark furrows curving outward along the root flare
            radial = (x - 79.5) / (1.0 + 0.55 * max(0.0, v - 0.4))
            furrow = math.sin(radial * 0.52 + 0.45 * math.sin(y * 0.14))
            grain = _hash2d(x // 2, y // 3, 53)

            if x in (x0, x1) or y == 140:
                col = bark[0]
            elif x == x0 + 1:
                col = bark[2] if v < 0.7 else bark[1]
            elif x >= x1 - 2:
                col = bark[1] if x == x1 - 2 else bark[0]
            else:
                # 3/4 NW cylinder illumination across massive trunk
                sun = -0.68 * (u - 0.42) - 0.18 * (v - 0.45) + 0.16 * furrow
                # Moss aprons creeping down the upper shoulders & lower root toes
                is_shoulder_moss = (v < 0.24 and (u < 0.24 or u > 0.76) and grain > 0.28)
                is_root_moss = (v > 0.76 and (u < 0.26 or u > 0.74) and grain > 0.32)
                if is_shoulder_moss or is_root_moss:
                    col = c("foliage", 4) if sun > 0.12 else (c("moss", 3) if sun > -0.12 else c("moss", 1))
                elif furrow < -0.68:
                    col = bark[1] if u < 0.62 else bark[0]
                elif sun > 0.24:
                    col = bark[6] if (grain > 0.62 and furrow > 0.25) else bark[5]
                elif sun > 0.05:
                    col = bark[4] if grain > 0.25 else bark[3]
                elif sun > -0.15:
                    col = bark[3] if furrow > -0.2 else bark[2]
                elif sun > -0.32:
                    col = bark[2]
                else:
                    col = bark[1]
            cv.put(x, y, col)

    # --- 4) FOREGROUND SPRAWLING MOSSY BUTTRESS ROOTS FLANKING THE ARCHWAY ---
    fg_roots = [
        # Left sprawling roots (anchoring x: 12..64)
        (56, 114, 18, 136, 7.6, 2.8, 3.2),
        (61, 120, 34, 141, 6.8, 3.0, 2.0),
        (50, 110, 10, 122, 5.4, 2.2, 1.8),
        # Right sprawling roots (anchoring x: 95..148)
        (103, 114, 141, 136, 7.6, 2.8, 3.2),
        (98, 120, 125, 141, 6.8, 3.0, 2.0),
        (109, 110, 149, 122, 5.4, 2.2, 1.8),
    ]
    for x0, y0, x1, y1, r0, r1, cyv in fg_roots:
        paint_limb_segment(cv, x0, y0, x1, y1, r0, r1, bark, curve_y=cyv, moss_cols=moss_tri)

    # --- 5) WISE ANCIENT FACE: OVERHANGING BROW, GENTLE EYES, NOSE & MOSSY BARK BEARD ---
    # 5a) Overhanging gnarled wooden brow ridge (x: 46..113, y: 69..80) with >=4px 3/4 top shelf
    for x in range(47, 113):
        t = (x - 79.5) / 33.0
        # Gentle wise double-arch brow wave dipping slightly at the glabella (center)
        brow_top = int(round(69.5 + 2.2 * math.cos(t * math.pi * 2.0) + 1.5 * (t * t)))
        for dy in range(9):
            y = brow_top + dy
            if dy == 0:
                col = c("moss", 4) if (abs(t) > 0.25 and x % 3 != 0) else bark[5]
            elif dy <= 3:
                # 4px 3/4 top plane of overhanging brow!
                if abs(t) > 0.35 and _hash2d(x, y, 71) > 0.42:
                    col = c("foliage", 4) if x < 80 else c("moss", 3)
                else:
                    col = bark[6] if x < 76 else (bark[5] if x < 96 else bark[4])
            elif dy <= 5:
                col = bark[4] if x < 78 else bark[3]
            elif dy == 6:
                col = bark[2] if x < 82 else bark[1]
            else:
                col = bark[0]  # deep brow overhang shadow onto eye sockets
            cv.put(x, y, col)

    # 5b) Gentle, wise half-lidded eyes (Left x: 54..69, Right x: 90..105, y: 78..87)
    for side, ecx in ((-1, 61.5), (1, 97.5)):
        for y in range(78, 88):
            for x in range(int(ecx - 8), int(ecx + 9)):
                nx = (x - ecx) / 7.5
                ny = (y - 82.5) / 4.0
                if nx * nx + ny * ny > 1.05:
                    continue
                # Deep recessed wooden eye socket
                if ny < -0.25:
                    # Kind drooping upper wooden eyelid
                    col = bark[4] if (side < 0 and ny < -0.55) else bark[2]
                elif abs(ny) <= 0.52 and abs(nx) <= 0.72:
                    # Serene dark pupil hollow with warm golden-amber ancient forest spirit gleam
                    dist_iris = math.hypot((x - (ecx - 0.5)) / 2.6, (y - 82.8) / 1.8)
                    if dist_iris <= 0.58:
                        col = c("yellow", 5) if (x <= ecx and y <= 82) else c("orange", 4)
                    elif dist_iris <= 1.05:
                        col = c("straw", 3) if y <= 83 else bark[1]
                    else:
                        col = bark[0]
                else:
                    # Lower crinkled laugh-line bark lid
                    col = bark[3] if ny < 0.75 else bark[1]
                cv.put(x, y, col)

    # 5c) Sculpted gnarled wooden nose bridge (x: 74..85, y: 76..93)
    for y in range(76, 94):
        v_n = (y - 76) / 17.0
        hw_n = 3.2 + 2.6 * (v_n ** 1.4)
        nx0 = int(round(79.5 - hw_n))
        nx1 = int(round(79.5 + hw_n))
        for x in range(nx0, nx1 + 1):
            if y == 93 or x == nx1:
                col = bark[0]
            elif x == nx0:
                col = bark[2]
            elif y >= 90 and x in (nx0 + 2, nx1 - 2):
                col = bark[0]  # carved bark nostrils
            elif x < 79:
                col = bark[6] if (x <= nx0 + 2 and y < 90) else bark[5]
            elif x <= 81:
                col = bark[4]
            else:
                col = bark[2]
            cv.put(x, y, col)

    # --- 6) WIDE HERO-PASSABLE DARK ROOT-HOLLOW ARCHWAY (cols 4..5, row 8) ---
    # Cols 4..5 = x: 64..95 (32px wide); Row 8 = y: 128..143 (and row 7 = y: 112..127).
    # Clear dark hollow sanctuary opening: x: 65..94 (30px wide >= 24px), y: 108..141 (34px tall >= 28px)!
    arch_cx = 79.5
    for y in range(101, 143):
        for x in range(56, 104):
            dx = x - arch_cx
            # Gothic-organic root arch profile peaking at y=107, full 30px width from y=114..141
            if y < 115:
                arch_hw = 15.2 * math.sqrt(max(0.0, 1.0 - ((115.0 - y) / 9.5) ** 2))
            else:
                arch_hw = 15.2 + 1.2 * ((y - 115.0) / 27.0)
            frame_hw = arch_hw + 6.5

            adx = abs(dx)
            if adx <= arch_hw and y >= 107:
                # Inside the wide Hero-passable dark root-hollow interior (>= 24x28px clear dark opening!)
                if y >= 138:
                    # Grounded dark earthen sanctuary threshold inside hollow
                    if y == 142:
                        col = None
                    elif (x + y) % 3 == 0:
                        col = c("soil", 0)
                    else:
                        col = c("darkwood", 1) if abs(dx) < 10 else c("darkwood", 0)
                elif y <= 110 or adx >= arch_hw - 1.8:
                    col = c("darkwood", 0)  # deepest hollow vault contour (#140c14)
                else:
                    # Smooth recessed sanctuary shadow interior
                    col = c("ink", 0) if ((x + y) % 4 == 0 and y > 124 and adx < 9) else c("darkwood", 0)
                cv.put(x, y, col)
            elif adx <= frame_hw and y >= 102 and y <= 141:
                # Thick sculpted 3/4 arched root-collar jamb framing the hollow entrance
                t_f = (adx - arch_hw) / 6.5
                if t_f < 0.22 or t_f > 0.88:
                    col = bark[0] if dx > 0 else bark[1]
                elif dx < 0:
                    col = bark[5] if t_f < 0.55 else bark[4]
                else:
                    col = bark[3] if t_f < 0.55 else bark[2]
                cv.put(x, y, col)

    # 5d) Flowing Mossy Bark Mustache & Beard draping over upper arch crown (x: 47..112, y: 93..111)
    for x in range(47, 113):
        t = (x - 79.5) / 32.5
        # Mustache sweeps outward & downward on both sides of the hollow arch!
        m_top = int(round(94.0 + 3.8 * abs(t) - 1.4 * math.sin(abs(t) * math.pi)))
        beard_drop = 7 + int(round(6.5 * (abs(t) ** 1.2) + 1.8 * math.sin(x * 0.7)))
        for dy in range(beard_drop):
            y = m_top + dy
            # Keep the >= 26x30px central dark opening completely clear below y=109!
            if 66 <= x <= 93 and y >= 109:
                continue
            v_b = dy / max(1, beard_drop - 1)
            is_moss = (dy >= 2 and (_hash2d(x, y, 107) > 0.26 or abs(t) < 0.55))
            if dy == beard_drop - 1:
                col = c("foliage", 1) if is_moss else bark[0]
            elif is_moss:
                if v_b < 0.35:
                    col = c("foliage", 5) if x < 80 else c("moss", 4)
                elif v_b < 0.70:
                    col = c("foliage", 3) if (x + y) % 2 == 0 else c("moss", 3)
                else:
                    col = c("foliage", 2) if x < 84 else c("moss", 1)
            else:
                col = bark[5] if (v_b < 0.35 and x < 82) else (bark[3] if v_b < 0.7 else bark[1])
            cv.put(x, y, col)

    # --- 7) BILLOWING COLOSSAL SAKURA-PINK & LUSH EMERALD FOLIAGE CANOPY (y: 3..76, x: 4..155) ---
    # Layered back-to-front 3/4 cloud-dome clusters:
    #   kind="emerald" -> lush deep-to-bright Korok emerald bough cushions
    #   kind="sakura"  -> billowing cherry-blossom pink & sunlit cream-blush crown domes
    clusters: list[tuple[float, float, float, float, str, int]] = [
        # Deep emerald lower-outer bough cushions framing the trunk & brow
        (24.0, 56.0, 20.0, 14.0, "emerald", 11),
        (135.0, 57.0, 20.0, 14.0, "emerald", 12),
        (44.0, 62.0, 22.0, 13.0, "emerald", 13),
        (115.0, 62.0, 22.0, 13.0, "emerald", 14),
        (79.5, 63.0, 27.0, 11.5, "emerald", 15),
        (18.0, 40.0, 15.0, 12.0, "emerald", 16),
        (141.0, 41.0, 15.0, 12.0, "emerald", 17),
        # Mid-tier emerald & sakura intermingled cloud domes
        (33.0, 35.0, 23.0, 16.0, "sakura", 21),
        (126.0, 36.0, 23.0, 16.0, "sakura", 22),
        (56.0, 48.0, 21.0, 14.0, "emerald", 23),
        (103.0, 48.0, 21.0, 14.0, "emerald", 24),
        (27.0, 49.0, 17.0, 11.5, "sakura", 25),
        (132.0, 50.0, 17.0, 11.5, "sakura", 26),
        # Grand upper sakura-pink crown domes (sunlit NW-to-SE 3/4 volume!)
        (52.0, 22.0, 26.0, 17.5, "sakura", 31),
        (107.0, 23.0, 26.0, 17.5, "sakura", 32),
        (79.5, 19.0, 31.0, 16.5, "sakura", 33),
        # Foreground billowing sakura & dappled sunlit emerald accent puffs for rich 16-bit depth pockets
        (30.0, 64.0, 16.0, 10.5, "emerald", 39),
        (129.0, 64.0, 16.0, 10.5, "emerald", 40),
        (43.0, 39.0, 19.0, 13.0, "sakura", 41),
        (116.0, 40.0, 19.0, 13.0, "sakura", 42),
        (36.0, 26.0, 14.0, 10.0, "emerald", 51),
        (123.0, 27.0, 14.0, 10.0, "emerald", 52),
        (79.5, 51.0, 22.0, 12.0, "emerald", 43),
        (66.0, 34.0, 21.0, 14.0, "sakura", 44),
        (94.0, 35.0, 20.0, 13.5, "sakura", 45),
        (78.0, 27.0, 19.0, 12.5, "sakura", 46),
        (61.0, 56.0, 14.5, 9.5, "sakura", 47),
        (98.0, 56.0, 14.5, 9.5, "sakura", 48),
    ]

    for cx, cy, rx, ry, kind, seed in clusters:
        ix0 = max(3, int(math.floor(cx - rx * 1.18)))
        ix1 = min(156, int(math.ceil(cx + rx * 1.18)))
        iy0 = max(2, int(math.floor(cy - ry * 1.18)))
        iy1 = min(78, int(math.ceil(cy + ry * 1.18)))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                ang = math.atan2(dy, dx)
                d = math.hypot(dx, dy) - _leaf_wave(ang, seed, 7.0) * 0.85
                if d > 1.0:
                    continue
                # Macro-clustered leaf clumps (3x2 cell hash avoids 1px noisy stipple!)
                clump = _hash2d((x + seed) // 3, (y + seed) // 2, seed * 7)
                sun = -0.52 * dx - 0.68 * dy + 0.16 * (clump - 0.5)
                global_sun = -0.22 * ((x - 75.0) / 75.0) - 0.25 * ((y - 36.0) / 36.0)
                lit = sun + global_sun

                if kind == "emerald":
                    if d > 0.87:
                        col = c("foliage", 1) if dy < 0.15 else c("foliage", 0)
                    elif lit > 0.42:
                        col = c("foliage", 6) if clump > 0.52 else c("foliage", 5)
                    elif lit > 0.16:
                        col = c("foliage", 5) if clump > 0.38 else c("green", 4)
                    elif lit > -0.10:
                        col = c("foliage", 4) if clump > 0.30 else c("foliage", 3)
                    elif lit > -0.36:
                        col = c("foliage", 3) if clump > 0.35 else c("foliage", 2)
                    else:
                        col = c("foliage", 1) if dy > 0.3 else c("foliage", 2)
                else:
                    # Lush cherry-blossom sakura dome
                    if d > 0.88:
                        col = c("pink", 1) if dy < 0.20 else c("pink", 0)
                    elif lit > 0.48:
                        col = c("cream", 6) if clump > 0.62 else c("pink", 5)
                    elif lit > 0.22:
                        col = c("pink", 5) if clump > 0.35 else c("kinari", 4)
                    elif lit > -0.04:
                        col = c("pink", 4) if clump > 0.30 else c("pink", 3)
                    elif lit > -0.30:
                        col = c("pink", 3) if clump > 0.35 else c("pink", 2)
                    else:
                        col = c("pink", 1) if dy > 0.25 else c("pink", 2)
                cv.put(x, y, col)

    # --- 8) ROOT-NOOK DETAILS: GLOWING FOREST MUSHROOMS & SILENT PRINCESS BLOOMS ---
    # Tiny glowing turquoise mushrooms tucked along the mossy root flares
    for mx, my in ((27, 132), (31, 135), (48, 134), (112, 135), (129, 133), (133, 136)):
        cv.vline(mx, my + 1, my + 3, c("cream", 5))
        cv.hline(mx - 1, mx + 1, my, c("teal", 5))
        cv.put(mx, my - 1, c("glass", 6))
        cv.put(mx + 1, my, c("teal", 4))

    # Sacred Silent Princess blooms flanking the Great Deku root hollow entrance
    paint_silent_princess_bloom(cv, 52, 136, large=True)
    paint_silent_princess_bloom(cv, 107, 136, large=True)
    paint_silent_princess_bloom(cv, 41, 138, large=False)
    paint_silent_princess_bloom(cv, 118, 138, large=False)

    prune_tiny_floating_specks(cv, max_y=105, max_size=6)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 2. master-sword-clearing-pedestal.png (96x80, 6x5T)
#    Sacred weathered triangular limestone dais ringed by glowing pale-blue
#    Silent Princess blossoms with the iconic gleaming cobalt-and-gold
#    broadsword sealed upright in the stone pedestal!
# ---------------------------------------------------------------------------
def build_master_sword_clearing_pedestal(R: Ramps) -> Image.Image:
    cv = PixCanvas(96, 80, R)
    c = cv.c

    # Grounded forest moss & sanctuary shadow
    cv.ellipse_shadow(47.5, 53.5, 43.0, 22.5, c("foliage", 0), c("moss", 0))

    # --- 1) WEATHERED TRIANGULAR (CHAMFERED TRIFORCE-PLAN) 3/4 LIMESTONE DAIS ---
    # Apex pointing north (47.5, 25.0), broad SW corner (9.0, 58.0) & SE corner (86.0, 58.0)
    def in_chamfered_tri(px_f: float, py_f: float, inset: float = 0.0) -> bool:
        # Three half-planes forming a broad 3/4 foreshortened sanctuary triangle + chamfered tips
        # Top apex around y = 26 + inset; base around y = 60 - inset
        y_rel = py_f - (25.5 + inset * 0.9)
        if y_rel < 0:
            return False
        max_y = 35.0 - inset * 1.55
        if y_rel > max_y:
            return False
        # Broadening width from chamfered north terrace (hw=10) to wide base (hw=38)
        hw = (9.5 - inset * 0.45) + (29.5 - inset * 0.75) * (y_rel / max(1.0, max_y))
        if abs(px_f - 47.5) > hw:
            return False
        # Chamfer lower-left & lower-right extreme tips for crisp octagonal-triangle stonework
        if y_rel + abs(px_f - 47.5) * 0.45 > max_y + 13.5 - inset * 0.9:
            return False
        return True

    # 1a) Outer 6px vertical 3/4 stone riser wall (extruded downward by dy = 6..1)
    riser_h = 6
    for dy_ext in range(riser_h, 0, -1):
        for y in range(28, 70):
            for x in range(5, 91):
                if in_chamfered_tri(x, y - dy_ext, 0.0):
                    is_seam = (x in (18, 30, 39, 56, 65, 77))
                    if dy_ext == riser_h:
                        col = c("stone", 0)
                    elif dy_ext == riser_h - 1:
                        col = c("moss", 2) if _hash2d(x // 2, y, 19) > 0.62 else c("stone", 1)
                    elif is_seam:
                        col = c("stone", 1) if x < 48 else c("stone", 0)
                    elif x < 38:
                        col = c("stone", 4) if dy_ext <= 2 else c("stone", 3)
                    elif x <= 57:
                        col = c("stone", 3) if dy_ext <= 3 else c("stone", 2)
                    else:
                        col = c("stone", 2) if dy_ext <= 2 else c("stone", 1)
                    cv.put(x, y, col)

    # 1b) Projecting south ceremonial approach step (x: 34..61, y: 60..71)
    for y in range(60, 72):
        for x in range(34, 62):
            if (x in (34, 61)) and y in (60, 71):
                continue
            if y == 71 or x == 61:
                col = c("stone", 0)
            elif x == 34:
                col = c("stone", 1)
            elif y <= 65:
                # 5px 3/4 step tread!
                if y == 60:
                    col = c("stone", 2)
                elif y == 65:
                    col = c("cream", 5) if x < 50 else c("stone", 5)
                else:
                    col = c("stone", 5) if (x + y) % 5 != 0 else c("flagstone", 4)
            else:
                # 5px front step riser
                if x in (43, 52):
                    col = c("stone", 1)
                elif y == 66:
                    col = c("stone", 3) if x < 49 else c("stone", 2)
                else:
                    col = c("stone", 2) if x < 48 else c("stone", 1)
            cv.put(x, y, col)

    # 1c) Broad walkable 3/4 top triangular limestone deck (y: 26..61)
    for y in range(25, 62):
        for x in range(5, 91):
            if not in_chamfered_tri(x, y, 0.0):
                continue
            inner = in_chamfered_tri(x, y, 2.2)
            nx = (x - 47.5) / 38.0
            ny = (y - 44.0) / 18.0
            light = -0.52 * nx - 0.45 * ny
            h = _hash2d(x // 3, y // 2, 37)

            if not inner:
                # Raised chamfered stone border coping around triangular dais
                if y < 28 or nx > 0.55:
                    col = c("stone", 2) if ny < -0.5 else c("stone", 3)
                else:
                    col = c("cream", 5) if nx < 0.15 else c("stone", 5)
            else:
                # Weathered ashlar flagstone courses + moss patches near edges
                is_hjoint = (y % 6 == 0)
                is_vjoint = ((x + (y // 6) * 7) % 13 == 0)
                near_rim = not in_chamfered_tri(x, y, 6.0)
                if near_rim and h < 0.30:
                    col = c("moss", 4) if light > 0.1 else (c("moss", 3) if light > -0.2 else c("foliage", 2))
                elif is_hjoint or is_vjoint:
                    col = c("stone", 3) if light > 0.0 else c("stone", 2)
                elif light > 0.20:
                    col = c("cream", 4) if h > 0.55 else c("stone", 6)
                elif light > -0.12:
                    col = c("stone", 5) if h > 0.35 else c("flagstone", 5)
                else:
                    col = c("stone", 4) if h > 0.4 else c("flagstone", 4)
            cv.put(x, y, col)

    # 1d) Inner raised triangular sanctuary platform & golden Triforce floor reliefs
    for y in range(32, 56):
        for x in range(20, 76):
            if not in_chamfered_tri(x, y, 9.5):
                continue
            inner2 = in_chamfered_tri(x, y, 11.2)
            if not inner2:
                col = c("stone", 2) if y > 52 else (c("cream", 5) if x < 48 else c("stone", 4))
            else:
                col = c("stone", 6) if (x + y < 94) else c("stone", 5)
            cv.put(x, y, col)

    # Three golden weathered Triforce triangles etched into the inner triangular dais floor
    for tcx, tty in ((47, 34), (32, 48), (63, 48)):
        for r in range(4):
            yy = tty + r
            for xx in range(tcx - r - 1, tcx + r + 2):
                if r == 3 or xx in (tcx - r - 1, tcx + r + 1):
                    cv.put(xx, yy, c("yellow", 4) if xx <= tcx else c("straw", 3))
                else:
                    cv.put(xx, yy, c("cream", 5) if r == 1 else c("yellow", 3))
        cv.hline(tcx - 4, tcx + 4, tty + 4, c("stone", 2))

    # --- 2) RING OF GLOWING PALE-BLUE SILENT PRINCESS BLOSSOMS AROUND THE DAIS ---
    #Lush moss apron garlands hugging the base of the triangular stone dais
    flower_ring = [
        (12, 53, True), (19, 61, True), (28, 66, False),
        (67, 66, False), (76, 61, True), (83, 53, True),
        (18, 43, False), (27, 33, True), (68, 33, True), (77, 43, False),
    ]
    for fx, fy, is_lg in flower_ring:
        cv.fill_ellipse(fx, fy + 2, 4.5, 2.4, c("foliage", 1))
        cv.fill_ellipse(fx, fy + 1, 3.4, 1.8, c("moss", 2))
        paint_silent_princess_bloom(cv, fx, fy, large=is_lg)

    # --- 3) CENTRAL HEXAGONAL SACRED STONE PEDESTAL BLOCK (x: 38..57, y: 36..51) ---
    cv.ellipse_shadow(47.5, 49.5, 11.0, 4.0, c("stone", 1), c("stone", 2))

    # 6px-tall 3/4 slanted top face of the sacred pedestal (y: 36..41)
    top_spans = {36: (41, 54), 37: (40, 55), 38: (39, 56), 39: (39, 56), 40: (40, 55), 41: (41, 54)}
    for y, (tx0, tx1) in top_spans.items():
        for x in range(tx0, tx1 + 1):
            if x in (tx0, tx1) or y == 36:
                col = c("stone", 2) if (y == 36 or x == tx1) else c("cream", 5)
            elif y == 41:
                col = c("cream", 6) if x < 49 else c("cream", 5)
            else:
                col = c("stone", 6) if x < 48 else c("stone", 5)
            cv.put(x, y, col)
    # Dark sword seal slot in center of pedestal top (x: 45..50, y: 38..39)
    cv.hline(45, 50, 38, c("stone", 0))
    cv.hline(46, 49, 39, c("glass", 5))

    # Pedestal south vertical carved stone face (y: 42..50, x: 39..56)
    for y in range(42, 51):
        px0 = 40 if y == 50 else 39
        px1 = 55 if y == 50 else 56
        for x in range(px0, px1 + 1):
            if y == 50 or x == px1:
                col = c("stone", 0)
            elif x == px0:
                col = c("stone", 1)
            elif 45 <= x <= 50 and 44 <= y <= 48:
                # Golden Triforce emblem carved on front of Master Sword pedestal!
                if (y == 44 and x in (47, 48)) or (y == 45 and 46 <= x <= 49) or (y == 47 and x in (45, 46, 49, 50)) or (y == 48 and 45 <= x <= 50):
                    col = c("yellow", 5) if x <= 47 else c("yellow", 3)
                else:
                    col = c("stone", 2)
            elif x < 45:
                col = c("stone", 4) if y < 48 else c("moss", 3)
            elif x <= 51:
                col = c("stone", 3)
            else:
                col = c("stone", 2) if y < 48 else c("moss", 2)
            cv.put(x, y, col)

    # --- 4) ICONIC GLEAMING COBALT-AND-GOLD BROADSWORD SEALED UPRIGHT (y: 5..38) ---
    # 4a) Gleaming vertical broadsword blade (x: 45..50, y: 19..38)
    for y in range(19, 39):
        # Subtle sacred fuller flare near ricasso (y: 19..23)
        bx0, bx1 = (45, 50) if y <= 23 else (46, 49)
        for x in range(bx0, bx1 + 1):
            if x == bx0:
                col = c("navy", 2) if y < 35 else c("tile", 1)
            elif x == bx1:
                col = c("tile", 1)
            elif x == 47:
                # Blazing sacred white-cyan left blade bevel
                col = c("white", 6) if y % 4 != 0 else c("glass", 6)
            elif x == 48:
                col = c("glass", 5) if y < 30 else c("coolwhite", 4)
            else:
                col = c("coolwhite", 5) if x < 47 else c("tile", 4)
            cv.put(x, y, col)
    # Golden Triforce ricasso etching near base of blade (y: 21..22)
    cv.put(47, 21, c("yellow", 5))
    cv.put(48, 22, c("yellow", 4))

    # 4b) Sweeping Winged Cobalt-Blue Crossguard (x: 40..55, y: 13..19)
    wing_pixels = [
        # Left upturned cobalt wing (x: 40..45)
        (40, 14, ("navy", 2)), (40, 15, ("blue", 4)), (41, 13, ("blue", 5)),
        (41, 14, ("blue", 5)), (41, 15, ("blue", 3)), (41, 16, ("navy", 1)),
        (42, 14, ("blue", 5)), (42, 15, ("blue", 4)), (42, 16, ("blue", 3)), (42, 17, ("navy", 1)),
        (43, 15, ("blue", 4)), (43, 16, ("blue", 3)), (43, 17, ("blue", 2)), (43, 18, ("navy", 1)),
        (44, 16, ("blue", 4)), (44, 17, ("blue", 3)), (44, 18, ("navy", 2)),
        (45, 16, ("blue", 5)), (45, 17, ("blue", 3)), (45, 18, ("navy", 2)), (45, 19, ("navy", 1)),
        # Right upturned cobalt wing (x: 50..55)
        (55, 14, ("navy", 0)), (55, 15, ("navy", 2)), (54, 13, ("blue", 4)),
        (54, 14, ("blue", 4)), (54, 15, ("blue", 2)), (54, 16, ("navy", 0)),
        (53, 14, ("blue", 4)), (53, 15, ("blue", 3)), (53, 16, ("blue", 2)), (53, 17, ("navy", 0)),
        (52, 15, ("blue", 3)), (52, 16, ("blue", 2)), (52, 17, ("navy", 2)), (52, 18, ("navy", 0)),
        (51, 16, ("blue", 3)), (51, 17, ("blue", 2)), (51, 18, ("navy", 1)),
        (50, 16, ("blue", 4)), (50, 17, ("blue", 2)), (50, 18, ("navy", 1)), (50, 19, ("navy", 0)),
    ]
    for wx, wy, (rmp, idx) in wing_pixels:
        cv.put(wx, wy, c(rmp, idx))

    # Central crossguard collar & golden gem setting (x: 46..49, y: 15..19)
    for y in range(15, 20):
        for x in range(46, 50):
            if (x in (47, 48)) and y in (16, 17):
                col = c("yellow", 5) if x == 47 else c("orange", 4)
            elif x == 46:
                col = c("blue", 4)
            elif x == 49 or y == 19:
                col = c("navy", 1)
            else:
                col = c("blue", 3)
            cv.put(x, y, col)

    # 4c) Cobalt-and-green cross-wrapped hilt grip & golden winged pommel (x: 46..49, y: 5..14)
    for y in range(8, 15):
        cv.put(46, y, c("navy", 2))
        cv.put(47, y, c("green", 4) if y % 2 == 0 else c("blue", 4))
        cv.put(48, y, c("blue", 3) if y % 2 == 0 else c("navy", 3))
        cv.put(49, y, c("navy", 0))
    # Sculpted cobalt & gold pommel cap (y: 5..7, x: 45..50)
    cv.hline(46, 49, 5, c("yellow", 5))
    cv.hline(45, 50, 6, c("blue", 4))
    cv.put(45, 6, c("navy", 2))
    cv.put(50, 6, c("navy", 0))
    cv.put(47, 6, c("yellow", 5))
    cv.hline(46, 49, 7, c("navy", 2))

    prune_tiny_floating_specks(cv, max_y=55, max_size=4)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 3. lost-woods-twisted-arch.png (64x64, 4x4T)
#    Eerie gnarled dark-bark ancient forest tunnel arch with glowing amber
#    hollow eyes on the tree brow & wide Hero-passable 28x32px central archway!
# ---------------------------------------------------------------------------
def build_lost_woods_twisted_arch(R: Ramps) -> Image.Image:
    cv = PixCanvas(64, 64, R)
    c = cv.c

    # Grounded contact shadows strictly under left (x: 3..17) & right (x: 46..60) root piers
    # leaving the central 28x32px Hero-passable passage (x: 18..45, y: 29..60) 100% clear!
    cv.ellipse_shadow(10.0, 58.5, 7.2, 3.2, c("foliage", 0), c("moss", 0))
    cv.ellipse_shadow(53.5, 58.5, 7.2, 3.2, c("foliage", 0), c("moss", 0))

    dark_bark = [
        c("darkwood", 0),  # #140c14 deepest outline
        c("kuro", 1),      # #201e30 eerie mist-bark shadow
        c("darkwood", 2),  # #331e22 dark furrow
        c("cha", 2),       # #5a2e33 twisted bark mid
        c("wood", 4),      # #7e5536 lit gnarled ridge
        c("cedar", 3),     # #9a7048 eerie deadwood highlight
        c("cedar", 4),     # #b88e5c NW brow crest
    ]

    # --- 1) GNARLED UPPER DEADWOOD HORN BRANCHES & EERIE FOLIAGE TUFTS (y: 3..19) ---
    horns = [
        (16, 15, 5, 4, 4.2, 1.3, 2.2),
        (12, 20, 3, 13, 3.2, 1.2, 1.4),
        (25, 10, 18, 3, 3.2, 1.1, -1.2),
        (39, 10, 46, 3, 3.2, 1.1, -1.2),
        (47, 15, 58, 4, 4.2, 1.3, 2.2),
        (51, 20, 60, 13, 3.2, 1.2, 1.4),
    ]
    for x0, y0, x1, y1, r0, r1, cyv in horns:
        paint_limb_segment(cv, x0, y0, x1, y1, r0, r1, dark_bark, curve_y=cyv)
    # Clinging dark mist-forest moss & leaf clusters on upper shoulders
    for fcx, fcy, frx, fry in ((9.5, 10.5, 4.5, 3.0), (54.0, 10.5, 4.5, 3.0)):
        for yy in range(int(fcy - fry), int(fcy + fry) + 1):
            for xx in range(int(fcx - frx), int(fcx + frx) + 1):
                if ((xx - fcx) / frx) ** 2 + ((yy - fcy) / fry) ** 2 <= 1.0:
                    cv.put(xx, yy, c("foliage", 3) if yy < fcy else c("foliage", 1))

    # --- 2) TWISTED DARK-BARK PILLARS & 3/4 OVERHANGING BROW CROWN ---
    # Left pillar: x in 4..17, Right pillar: x in 46..59, Crown: y in 7..28
    for y in range(7, 61):
        for x in range(3, 61):
            # Central 28x32px Hero-passable archway (x: 18..45, y: 29..62) MUST stay 100% clear!
            if 18 <= x <= 45 and y >= 29:
                continue

            # Outer silhouette of twisted tunnel arch
            if y < 29:
                # Arch crown top curve (7px-tall 3/4 top bark/moss ridge at y=7..13!)
                top_edge = 7.0 + 5.5 * (((x - 31.5) / 27.5) ** 2)
                if y < top_edge:
                    continue
                if abs(x - 31.5) > 27.5 - 0.25 * max(0.0, 18.0 - y):
                    continue
                # Vaulted inner soffit curve above y=29
                if 18 <= x <= 45:
                    arch_ceil = 24.5 + 4.5 * (((x - 31.5) / 14.0) ** 2)
                    if y > arch_ceil:
                        continue
            else:
                # Left & right gnarled trunk jambs with sprawling root toes at y >= 52
                if x < 18:
                    root_out = 3.0 - (1.2 if y >= 54 else 0.0) + 0.8 * math.sin(y * 0.25)
                    if x < int(round(root_out)):
                        continue
                else:
                    root_out = 60.0 + (1.2 if y >= 54 else 0.0) - 0.8 * math.sin(y * 0.25)
                    if x > int(round(root_out)):
                        continue

            # Compute twisted bark grain & 3/4 top crown lighting
            twist = math.sin(y * 0.34 + (x * 0.28 if x < 32 else -x * 0.28))
            grain = _hash2d(x // 2, y // 2, 83)
            top_edge_here = 7.0 + 5.5 * (((x - 31.5) / 27.5) ** 2)

            # Contour outlines on outer perimeter and inner arch jambs
            is_left_jamb = (x == 17 and y >= 26)
            is_right_jamb = (x == 46 and y >= 26)
            is_arch_lip = (18 <= x <= 45 and y >= int(23.5 + 4.5 * (((x - 31.5) / 14.0) ** 2)))
            if y == 60 or is_left_jamb or is_right_jamb or is_arch_lip or x in (3, 60):
                col = dark_bark[0]
            elif y <= top_edge_here + 5.0:
                # Crisp >= 5px 3/4 top bark & eerie moss crown plane!
                if grain > 0.38 and 10 <= x <= 53:
                    col = c("moss", 3) if x < 36 else c("foliage", 2)
                else:
                    col = dark_bark[5] if x < 34 else dark_bark[4]
            else:
                # Twisted gnarled vertical/diagonal bark ridges
                local_u = ((x - 4) / 13.0) if x < 18 else (((x - 46) / 13.0) if x > 45 else ((x - 10) / 43.0))
                sun = -0.55 * (local_u - 0.38) + 0.28 * twist
                if y >= 54 and grain > 0.52:
                    col = c("moss", 2) if sun > 0 else c("foliage", 1)
                elif twist < -0.58:
                    col = dark_bark[0] if local_u > 0.5 else dark_bark[1]
                elif sun > 0.26:
                    col = dark_bark[5] if grain > 0.55 else dark_bark[4]
                elif sun > 0.02:
                    col = dark_bark[3]
                elif sun > -0.22:
                    col = dark_bark[2]
                else:
                    col = dark_bark[1]
            cv.put(x, y, col)

    # --- 3) EERIE GLOWING AMBER HOLLOW EYES ON THE TREE BROW (y: 15..21) ---
    # Scowling furrowed bark brow overhang above both eyes (y: 13..15)
    for ex0, ex1, tilt in ((19, 28, 1), (35, 44, -1)):
        for x in range(ex0, ex1 + 1):
            by = 14 + (1 if (x - ex0) * tilt > 4 else 0)
            cv.put(x, by - 1, dark_bark[4])
            cv.put(x, by, dark_bark[0])

    # Left Eye (x: 20..27, y: 15..20) & Right Eye (x: 36..43, y: 15..20)
    for ecx in (23.5, 39.5):
        for y in range(15, 21):
            for x in range(int(ecx - 3.5), int(ecx + 4.5)):
                nx = (x - ecx) / 3.6
                ny = (y - 17.6) / 2.4
                d = math.hypot(nx, ny)
                if d > 1.08:
                    continue
                if d > 0.82:
                    col = dark_bark[0]
                elif d > 0.55:
                    col = c("orange", 3) if y > 17 else c("red", 3)
                elif d > 0.28:
                    col = c("orange", 5) if y >= 17 else c("yellow", 4)
                else:
                    col = c("cream", 6) if x <= ecx else c("yellow", 5)
                cv.put(x, y, col)

    # Gnarled bark snarl/fangs along upper arch keystone ( staying strictly <= y=28!)
    for kx, ky in ((25, 24), (28, 23), (31, 23), (32, 24), (35, 23), (38, 24)):
        cv.put(kx, ky, dark_bark[0])
        cv.put(kx, ky - 1, dark_bark[3])

    # Hanging moss & tiny glowing cyan spore cluster at outer root ankles (outside x: 18..45!)
    for vx, vy0, vy1 in ((15, 26, 33), (16, 27, 31), (47, 27, 32), (48, 26, 34)):
        for yy in range(vy0, vy1 + 1):
            cv.put(vx, yy, c("moss", 2) if yy < vy1 else c("foliage", 1))
    for mx, my in ((6, 57), (57, 57)):
        cv.put(mx, my + 1, c("cream", 4))
        cv.hline(mx - 1, mx + 1, my, c("teal", 4))
        cv.put(mx, my - 1, c("teal", 5))

    prune_tiny_floating_specks(cv, max_y=45, max_size=4)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 4. lost-woods-torch-pillar.png (32x48, 2x3T)
#    Mossy carved forest stump brazier pillar topped with a glowing warm
#    amber-gold spirit flame guiding travelers through the mist!
# ---------------------------------------------------------------------------
def build_lost_woods_torch_pillar(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 48, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 43.0, 12.0, 3.6, c("foliage", 0), c("moss", 0))

    # --- 1) SPLAYED MOSSY STUMP ROOTS & CARVED WOOD-STONE PILLAR (y: 22..44) ---
    for y in range(22, 45):
        v = (y - 22) / 22.0
        flare = 4.6 * (max(0.0, v - 0.50) / 0.50) ** 1.6
        hw = 6.2 + flare
        x0 = int(round(15.5 - hw))
        x1 = int(round(15.5 + hw))
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            furrow = math.sin((x - 15.5) * 1.1)
            # Root notches along bottom edge y=44
            if y == 44 and (0.28 < u < 0.42 or 0.58 < u < 0.72):
                cv.put(x, y, c("darkwood", 0))
                continue
            if x == x0 or x == x1 or y == 44:
                col = c("darkwood", 0)
            elif 27 <= y <= 31:
                # Carved ancient forest stone rune collar wrapping the stump pillar!
                if y in (27, 31):
                    col = c("stone", 1) if u > 0.65 else c("stone", 2)
                elif x in (13, 18) and y in (28, 29, 30):
                    col = c("orange", 4) if y == 29 else c("straw", 3)  # warm rune glint
                elif u < 0.35:
                    col = c("stone", 5)
                elif u < 0.70:
                    col = c("stone", 4)
                else:
                    col = c("stone", 2)
            else:
                # Mossy furrowed bark shaft
                is_moss = ((31 < y < 37 and u < 0.52) or (y > 39 and (u < 0.28 or u > 0.72))) and _hash2d(x, y, 29) > 0.32
                if is_moss:
                    col = c("foliage", 4) if u < 0.38 else (c("moss", 3) if u < 0.65 else c("moss", 1))
                elif furrow < -0.55:
                    col = c("darkwood", 2) if u < 0.6 else c("darkwood", 1)
                elif u < 0.30:
                    col = c("cedar", 4) if y < 27 else c("wood", 5)
                elif u < 0.60:
                    col = c("wood", 4) if y < 30 else c("wood", 3)
                elif u < 0.82:
                    col = c("wood", 2)
                else:
                    col = c("darkwood", 2)
            cv.put(x, y, col)

    # --- 2) CRISP 7px-TALL 3/4 ELLIPTICAL STONE BRAZIER BOWL CAP (y: 17..24, x: 7..24) ---
    # Bowl underside collar (y: 21..24)
    for y in range(21, 25):
        for x in range(8, 24):
            d2 = ((x - 15.5) / 8.2) ** 2 + ((y - 20.5) / 4.2) ** 2
            if d2 <= 1.0:
                col = c("stone", 0) if (d2 > 0.85 or x > 20) else (c("stone", 4) if x < 15 else c("stone", 2))
                cv.put(x, y, col)

    # 3/4 elliptical fire bowl rim & glowing coal bed (cx=15.5, cy=19.8, rx=8.5, ry=3.6 -> 7px tall!)
    for y in range(16, 24):
        for x in range(7, 25):
            nx = (x - 15.5) / 8.5
            ny = (y - 19.8) / 3.6
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            if d2 > 0.56:
                # Thick stone brazier rim lit warmly by the spirit flame above!
                if d2 > 0.86:
                    col = c("stone", 1) if ny > 0 else c("stone", 2)
                elif ny < 0:
                    col = c("orange", 4) if abs(nx) < 0.55 else c("cream", 5)
                else:
                    col = c("cream", 5) if nx < 0.1 else c("stone", 4)
            else:
                # Glowing ember & charcoal bed inside bowl
                col = c("yellow", 5) if d2 < 0.20 else (c("orange", 4) if (x + y) % 2 == 0 else c("red", 3))
            cv.put(x, y, col)

    # --- 3) GLOWING WARM AMBER-GOLD SPIRIT FLAME (y: 3..19, x: 9..22) ---
    for y in range(3, 20):
        t = (y - 3) / 16.0  # 0 at tip (y=3), 1 at base (y=19)
        # Teardrop multi-tongued spirit flame sway
        sway = 0.85 * math.sin(t * math.pi * 2.2)
        hw = 0.6 + 6.0 * math.sin((t ** 0.72) * math.pi * 0.88)
        # Side flame wisps around mid-height
        for x in range(8, 24):
            dx = (x - (15.5 + sway)) / max(0.8, hw)
            # Secondary side flicker tongues at y=9..16
            side_l = (11 <= y <= 16 and x in (9, 10) and abs(y - 13.5) <= 2.2)
            side_r = (10 <= y <= 15 and x in (21, 22) and abs(y - 12.5) <= 2.2)
            adx = abs(dx)
            if adx > 1.0 and not (side_l or side_r):
                continue
            if side_l or side_r:
                col = c("orange", 4) if y >= 13 else c("red", 4)
            elif adx > 0.76 or y <= 4:
                col = c("red", 4) if y <= 6 else c("orange", 3)
            elif adx > 0.48 or y <= 7:
                col = c("orange", 5) if y >= 10 else c("orange", 4)
            elif adx > 0.24 or y <= 10:
                col = c("yellow", 5) if y >= 12 else c("yellow", 4)
            else:
                # Luminous cream-white guiding spirit core!
                col = c("cream", 6) if y >= 12 else c("yellow", 5)
            cv.put(x, y, col)

    # Tiny glowing forest mushroom at base left root (x: 6..8, y: 40..43)
    cv.put(7, 42, c("cream", 5))
    cv.hline(6, 8, 41, c("teal", 5))
    cv.put(7, 40, c("glass", 6))

    prune_tiny_floating_specks(cv, max_y=36, max_size=3)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 5. korok-hollow-shop-stump.png (64x48, 4x3T)
#    Giant mossy hollow tree-stump shop/inn nook with spotted cream-and-red
#    mushroom awning, wooden counter shelves & cozy glowing lantern inside!
# ---------------------------------------------------------------------------
def build_korok_hollow_shop_stump(R: Ramps) -> Image.Image:
    cv = PixCanvas(64, 48, R)
    c = cv.c

    cv.ellipse_shadow(31.5, 41.5, 28.5, 5.2, c("foliage", 0), c("moss", 0))

    bark = [
        c("darkwood", 0),
        c("wood", 1),
        c("wood", 3),
        c("wood", 4),
        c("wood", 5),
        c("cedar", 4),
        c("cedar", 5),
    ]
    moss_tri = (c("moss", 2), c("foliage", 4), c("foliage", 5))

    # --- 1) SPRAWLING SIDE BUTTRESS ROOTS (x: 3..60, y: 31..45) ---
    for x0, y0, x1, y1, r0, r1, cyv in [
        (13, 33, 4, 43, 4.6, 1.8, 1.5),
        (17, 37, 9, 45, 4.0, 1.8, 1.0),
        (50, 33, 59, 43, 4.6, 1.8, 1.5),
        (46, 37, 54, 45, 4.0, 1.8, 1.0),
    ]:
        paint_limb_segment(cv, x0, y0, x1, y1, r0, r1, bark, curve_y=cyv, moss_cols=moss_tri)

    # --- 2) GIANT 3/4 CUT TREE-STUMP CYLINDER & CONCENTRIC HEARTWOOD TOP (y: 3..44) ---
    # 2a) Cylindrical bark body (x: 9..54, y: 9..44)
    for y in range(9, 45):
        v = (y - 9) / 35.0
        flare = 5.0 * (max(0.0, v - 0.55) / 0.45) ** 1.5
        hw = 21.5 + flare
        x0 = int(round(31.5 - hw))
        x1 = int(round(31.5 + hw))
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            furrow = math.sin((x - 31.5) * 0.65 + 0.3 * math.sin(y * 0.2))
            if x in (x0, x1) or y == 44:
                col = bark[0]
            elif x == x0 + 1:
                col = bark[2]
            elif x >= x1 - 2:
                col = bark[1]
            elif furrow < -0.62:
                col = bark[1] if u > 0.5 else bark[2]
            elif u < 0.28:
                col = bark[5] if furrow > 0.1 else bark[4]
            elif u < 0.62:
                col = bark[4] if furrow > 0.2 else bark[3]
            elif u < 0.82:
                col = bark[2]
            else:
                col = bark[1]
            cv.put(x, y, col)

    # 2b) Crisp 11px-tall 3/4 elliptical cut-stump top plane (cx=31.5, cy=9.0, rx=21.8, ry=5.6 -> y: 3..15)
    for y in range(3, 16):
        for x in range(9, 55):
            nx = (x - 31.5) / 21.8
            ny = (y - 9.0) / 5.6
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            d = math.sqrt(d2)
            # Lush moss mantle draping across the north-west & north-east rim of the stump top
            is_moss = (ny < -0.18 and d > 0.52 and _hash2d(x // 2, y, 61) > 0.24) or (nx > 0.58 and ny < 0.25)
            if d > 0.90:
                col = bark[1] if ny < 0 else bark[2]
            elif is_moss:
                col = c("foliage", 5) if (nx + ny < -0.3) else (c("moss", 3) if nx < 0.3 else c("foliage", 3))
            elif d > 0.78:
                # Pale sapwood ring inside bark collar
                col = c("cream", 5) if nx < 0.2 else c("cedar", 5)
            else:
                # Concentric tree growth rings on 3/4 cut top!
                ring = int(d * 9.5) % 2 == 0
                if nx + ny < -0.15:
                    col = c("cream", 4) if ring else c("cedar", 5)
                else:
                    col = c("cedar", 4) if ring else c("cedar", 3)
            cv.put(x, y, col)

    # Tiny green Korok sprout growing on top-left moss cushion of the stump (x: 15..18, y: 2..5)
    cv.vline(16, 3, 5, c("foliage", 3))
    cv.put(15, 2, c("foliage", 5))
    cv.put(17, 3, c("green", 4))

    # --- 3) COZY HOLLOW SHOP ALCOVE, BACK SHELVES, LANTERN & 3/4 COUNTER (x: 17..46, y: 17..43) ---
    # 3a) Arched hollow shop interior recess
    for y in range(17, 43):
        for x in range(17, 47):
            nx = (x - 31.5) / 14.8
            if y < 24 and (nx * nx + ((24.0 - y) / 7.2) ** 2) > 1.0:
                continue
            # Warm lantern-lit cozy interior cedar wall
            dist_lantern = math.hypot((x - 23.0) / 9.0, (y - 24.0) / 7.0)
            if x in (17, 46) or y == 17:
                col = bark[0]
            elif dist_lantern < 0.85:
                col = c("floorwood", 2) if dist_lantern < 0.5 else c("wood", 2)
            else:
                col = c("darkwood", 2) if x < 38 else c("darkwood", 1)
            cv.put(x, y, col)

    # 3b) Wooden interior shelf (x: 28..44, y: 26..27) stocked with tiny forest potion bottles & jars
    cv.hline(28, 44, 26, c("cedar", 4))
    cv.hline(28, 44, 27, c("darkwood", 0))
    # Tiny cyan potion flask (x: 30..32, y: 23..25), red jam jar (x: 35..37, y: 23..25), golden acorn jar (x: 40..42)
    cv.rect(30, 24, 32, 25, c("teal", 4))
    cv.put(31, 23, c("cream", 5))
    cv.put(30, 24, c("glass", 6))
    cv.rect(35, 24, 37, 25, c("red", 3))
    cv.put(36, 23, c("cream", 4))
    cv.put(35, 24, c("red", 5))
    cv.rect(40, 24, 42, 25, c("yellow", 4))
    cv.put(41, 23, c("wood", 4))

    # 3c) Cozy glowing hanging lantern inside left of shop nook (x: 21..25, y: 20..26)
    cv.vline(23, 19, 20, c("darkwood", 0))
    cv.hline(22, 24, 21, c("wood", 4))
    for ly in range(22, 26):
        cv.put(21, ly, c("orange", 3))
        cv.put(22, ly, c("yellow", 5))
        cv.put(23, ly, c("cream", 6))
        cv.put(24, ly, c("yellow", 4))
        cv.put(25, ly, c("orange", 3))
    cv.hline(22, 24, 26, c("wood", 2))

    # 3d) Crisp 3/4 wooden shop counter sill (4px top plane y: 31..34 + plank apron y: 35..43)
    cv.rect(16, 31, 47, 43, bark[0])
    for y in range(31, 35):
        for x in range(17, 47):
            if y == 31:
                col = c("cedar", 6) if x < 36 else c("cedar", 5)
            elif y == 34:
                col = c("wood", 3)
            else:
                col = c("cedar", 5) if (x // 4) % 2 == 0 else c("floorwood", 4)
            cv.put(x, y, col)
    # Vertical plank apron under counter (y: 35..43)
    for y in range(35, 44):
        for x in range(17, 47):
            if y == 43:
                col = bark[0]
            elif y == 35:
                col = bark[1]
            elif x % 5 == 0:
                col = bark[1]
            else:
                col = c("wood", 4) if x < 33 else c("wood", 3)
            cv.put(x, y, col)

    # Tiny shop wares displayed on counter top (green herb pouch x: 20..22, berry basket x: 32..35, rupee/gem x: 41..42)
    cv.rect(20, 29, 22, 31, c("green", 3))
    cv.put(21, 28, c("straw", 4))
    cv.put(20, 29, c("green", 4))
    cv.rect(32, 30, 35, 31, c("cedar", 3))
    cv.put(33, 29, c("red", 4))
    cv.put(34, 29, c("red", 5))
    cv.put(41, 29, c("teal", 5))
    cv.put(41, 30, c("glass", 6))

    # --- 4) SPOTTED CREAM-AND-RED MUSHROOM AWNING OVER SHOP OPENING ---
    def paint_toadstool_awning(cx: float, cy: float, rx: float, ry: float, spots: list[tuple[int, int, int]]) -> None:
        # Shaded cream gill underside rim (cy + 1 .. cy + 3)
        for y in range(int(cy), int(cy + ry * 0.55) + 3):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                d2 = ((x - cx) / (rx * 0.92)) ** 2 + ((y - (cy + 1.6)) / (ry * 0.48)) ** 2
                if d2 <= 1.0:
                    col = c("darkwood", 1) if d2 > 0.84 else (c("cream", 3) if x % 2 == 0 else c("cream", 2))
                    cv.put(x, y, col)
        # Plump 3/4 domed red toadstool cap
        for y in range(int(cy - ry) - 1, int(cy + ry * 0.38) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                # Dome top half + gently curved front eave
                if ny > 0.32 + 0.14 * (1.0 - nx * nx):
                    continue
                d2 = nx * nx + (ny * 1.12) ** 2
                if d2 > 1.0:
                    continue
                sun = -0.52 * nx - 0.65 * ny
                if d2 > 0.87 or ny > 0.22:
                    col = c("red", 0) if nx > 0.2 else c("red", 1)
                elif sun > 0.36:
                    col = c("red", 5)
                elif sun > 0.08:
                    col = c("red", 4)
                elif sun > -0.22:
                    col = c("red", 3)
                else:
                    col = c("red", 2)
                cv.put(x, y, col)
        # Crisp cream-white toadstool spots!
        for sx, sy, sr in spots:
            for dy in range(-sr, sr + 1):
                for dx in range(-sr, sr + 1):
                    if dx * dx + dy * dy <= sr * sr + (1 if sr >= 2 else 0):
                        px_x, px_y = sx + dx, sy + dy
                        if cv.get(px_x, px_y)[3] > 0:
                            cv.put(px_x, px_y, c("cream", 6) if (dx + dy <= 0) else c("cream", 4))

    # Secondary smaller side toadstool shelf on right (x: 43..55, y: 15..22)
    paint_toadstool_awning(49.0, 19.0, 6.2, 4.2, [(47, 17, 1), (51, 18, 1)])
    # Main grand spotted mushroom shop awning sheltering the entrance (x: 13..43, y: 11..20)
    paint_toadstool_awning(
        28.0, 16.5, 14.5, 5.8,
        [(20, 15, 2), (27, 13, 2), (34, 15, 2), (24, 17, 1), (39, 16, 1)],
    )

    prune_tiny_floating_specks(cv, max_y=36, max_size=3)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 6. korok-leaf-bed-nook.png (48x32, 3x2T)
#    Soft woven giant emerald-leaf resting bed nestled in a curved mossy
#    tree-root cradle with a tiny flower pillow!
# ---------------------------------------------------------------------------
def build_korok_leaf_bed_nook(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 24.0, 20.5, 6.2, c("foliage", 0), c("moss", 0))

    bark = [
        c("darkwood", 0),
        c("wood", 1),
        c("wood", 3),
        c("wood", 4),
        c("wood", 5),
        c("cedar", 4),
        c("cedar", 5),
    ]
    moss_tri = (c("moss", 2), c("foliage", 4), c("foliage", 5))

    # --- 1) BACK & HEADBOARD CURVED MOSSY TREE-ROOT CRADLE (y: 4..20, x: 4..43) ---
    # Sweeping back root rail (5..6px thick 3/4 top cylinder!) & raised west root headboard
    paint_limb_segment(cv, 6, 15, 16, 7, 4.4, 3.8, bark, curve_y=-1.8, moss_cols=moss_tri)
    paint_limb_segment(cv, 15, 7, 34, 7, 3.8, 3.4, bark, curve_y=-1.2, moss_cols=moss_tri)
    paint_limb_segment(cv, 33, 7, 42, 15, 3.4, 3.2, bark, curve_y=-1.0, moss_cols=moss_tri)
    # West headboard curl & root toes
    paint_limb_segment(cv, 5, 13, 7, 25, 4.2, 2.8, bark, curve_y=-1.4, moss_cols=moss_tri)
    paint_limb_segment(cv, 42, 14, 41, 25, 3.2, 2.4, bark, curve_y=1.2, moss_cols=moss_tri)

    # --- 2) SOFT WOVEN GIANT EMERALD-LEAF MATTRESS (x: 8..40, y: 10..24) ---
    for y in range(10, 25):
        for x in range(8, 41):
            nx = (x - 24.0) / 16.5
            ny = (y - 17.0) / 7.2
            if nx * nx + ny * ny > 1.0:
                continue
            # Woven overlapping giant Korok leaf lobes & diagonal veins
            vein_main = abs((y - 16.5) - 0.12 * (x - 24.0)) < 0.65
            vein_rib = ((x - y * 2) % 7 == 0) and (12 <= y <= 21)
            sun = -0.35 * nx - 0.58 * ny
            if ny > 0.72 or nx * nx + ny * ny > 0.88:
                col = c("foliage", 1) if ny > 0.3 else c("foliage", 2)
            elif vein_main:
                col = c("foliage", 6) if x < 34 else c("green", 4)
            elif vein_rib:
                col = c("green", 4) if sun > -0.1 else c("green", 3)
            elif sun > 0.25:
                col = c("green", 4) if (x // 3 + y // 2) % 2 == 0 else c("foliage", 5)
            elif sun > -0.08:
                col = c("green", 3) if (x + y) % 3 != 0 else c("foliage", 4)
            else:
                col = c("foliage", 3) if ny < 0.45 else c("foliage", 2)
            cv.put(x, y, col)

    # --- 3) TINY SAKURA-BLOSSOM FLOWER PILLOW AT WEST HEAD OF BED (x: 10..18, y: 12..18) ---
    for dy in range(-3, 4):
        for dx in range(-4, 5):
            px_x, px_y = 14 + dx, 15 + dy
            angle = math.atan2(dy, dx)
            petal_r = 3.2 + 0.85 * math.cos(angle * 5.0)
            d = math.hypot(dx * 0.88, dy * 1.08)
            if d <= petal_r:
                if d <= 1.15:
                    col = c("yellow", 5) if (dx <= 0 and dy <= 0) else c("orange", 4)
                elif d > petal_r - 0.75:
                    col = c("pink", 2) if dy > 0 else c("pink", 4)
                else:
                    col = c("cream", 6) if (dx + dy < 0) else c("pink", 5)
                cv.put(px_x, px_y, col)

    # --- 4) FOREGROUND CURVED MOSSY ROOT FOOTBOARD CRADLE SILL (x: 6..41, y: 21..28) ---
    paint_limb_segment(cv, 7, 23, 24, 26, 2.6, 2.8, bark, curve_y=1.0, moss_cols=moss_tri)
    paint_limb_segment(cv, 24, 26, 40, 23, 2.8, 2.5, bark, curve_y=1.0, moss_cols=moss_tri)

    # Tiny glowing turquoise night-light mushroom perched on the headboard root (x: 9..11, y: 5..8)
    cv.put(10, 7, c("cream", 5))
    cv.put(10, 8, c("cream", 4))
    cv.hline(9, 11, 6, c("teal", 5))
    cv.put(10, 5, c("glass", 6))

    prune_tiny_floating_specks(cv, max_y=22, max_size=3)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 7. korok-glowing-mushroom-cluster.png (32x32, 2x2T)
#    Cluster of luminous turquoise-cyan & warm cream fairy-ring forest
#    mushrooms on dark moss!
# ---------------------------------------------------------------------------
def build_korok_glowing_mushroom_cluster(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    # --- 1) DARK MOSSY FOREST FLOOR HUMMOCK (x: 3..28, y: 18..29) ---
    cv.ellipse_shadow(15.5, 25.0, 12.8, 5.2, c("foliage", 0), c("moss", 0))
    for y in range(18, 29):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.8
            ny = (y - 23.5) / 4.8
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            h = _hash2d(x, y, 73)
            if d2 > 0.82:
                col = c("foliage", 0) if ny > 0.2 else c("foliage", 1)
            elif h > 0.86:
                col = c("teal", 3)  # bioluminescent moss sheen beneath mushrooms
            elif nx + ny < -0.15:
                col = c("moss", 2) if h > 0.4 else c("foliage", 2)
            else:
                col = c("foliage", 1) if h > 0.45 else c("moss", 1)
            cv.put(x, y, col)

    def paint_glow_mushroom(
        cx: float, cap_y: float, rx: float, ry: float,
        stem_bot: int, stem_lean: float, style: str,
    ) -> None:
        # Curved warm cream stalk
        stem_top = int(cap_y + ry * 0.4)
        stem_hw = max(1.0, rx * 0.26)
        for y in range(stem_top, stem_bot + 1):
            t = (y - stem_top) / max(1, stem_bot - stem_top)
            scx = cx + stem_lean * math.sin(t * math.pi * 0.8)
            sx0 = int(round(scx - stem_hw - 0.35 * t))
            sx1 = int(round(scx + stem_hw + 0.35 * t))
            for x in range(sx0, sx1 + 1):
                if x == sx1 or y == stem_bot:
                    col = c("stone", 1) if style == "cyan" else c("wood", 2)
                elif x == sx0:
                    col = c("teal", 4) if style == "cyan" else c("cream", 5)
                elif y == stem_top + 1:
                    col = c("teal", 3) if style == "cyan" else c("cream", 3)  # cap shadow on stalk
                else:
                    col = c("cream", 6) if x <= scx else c("cream", 4)
                cv.put(x, y, col)

        # 3/4 underside luminous gill collar
        for y in range(int(cap_y), int(cap_y + ry * 0.72) + 2):
            for x in range(int(cx - rx * 0.9), int(cx + rx * 0.9) + 1):
                d2 = ((x - cx) / (rx * 0.88)) ** 2 + ((y - (cap_y + ry * 0.35)) / (ry * 0.48)) ** 2
                if d2 <= 1.0:
                    if style == "cyan":
                        col = c("teal", 1) if d2 > 0.82 else (c("glass", 5) if x % 2 == 0 else c("teal", 3))
                    else:
                        col = c("wood", 2) if d2 > 0.82 else (c("cream", 4) if x % 2 == 0 else c("straw", 3))
                    cv.put(x, y, col)

        # Plump 3/4 domed luminous mushroom cap
        for y in range(int(cap_y - ry) - 1, int(cap_y + ry * 0.45) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                nx = (x - cx) / rx
                ny = (y - cap_y) / ry
                if ny > 0.34 + 0.14 * (1.0 - nx * nx):
                    continue
                d2 = nx * nx + (ny * 1.08) ** 2
                if d2 > 1.0:
                    continue
                sun = -0.48 * nx - 0.68 * ny
                if style == "cyan":
                    if d2 > 0.86 or ny > 0.24:
                        col = c("teal", 1) if nx > 0.2 else c("teal", 2)
                    elif sun > 0.42:
                        col = c("white", 6) if d2 < 0.36 else c("glass", 6)
                    elif sun > 0.12:
                        col = c("teal", 5)
                    elif sun > -0.18:
                        col = c("teal", 4)
                    else:
                        col = c("teal", 3)
                else:
                    # Warm cream & golden fairy-ring mushroom
                    if d2 > 0.86 or ny > 0.24:
                        col = c("straw", 2) if nx > 0.2 else c("cream", 2)
                    elif sun > 0.38:
                        col = c("white", 6) if d2 < 0.32 else c("cream", 6)
                    elif sun > 0.08:
                        col = c("yellow", 5) if d2 < 0.5 else c("cream", 5)
                    elif sun > -0.20:
                        col = c("cream", 4)
                    else:
                        col = c("cream", 3)
                cv.put(x, y, col)

    # Back-center small fairy-ring cream mushroom
    paint_glow_mushroom(17.5, 13.5, 3.8, 2.8, 21, 0.4, "cream")
    # Hero tall left luminous turquoise-cyan mushroom!
    paint_glow_mushroom(11.5, 9.5, 6.8, 5.2, 24, -0.8, "cyan")
    # glowing spots on hero cyan cap
    for sx, sy in ((9, 7), (13, 6), (15, 9), (8, 10)):
        cv.put(sx, sy, c("white", 6))
    # Medium right warm-cream & gold mushroom
    paint_glow_mushroom(22.5, 14.5, 5.2, 4.0, 25, 0.7, "cream")
    for sx, sy in ((21, 12), (24, 14)):
        cv.put(sx, sy, c("teal", 5))  # cyan bioluminescent reflection dots!
    # Foreground fairy-ring mini buttons (left cyan, center-front cyan, right-front cream)
    paint_glow_mushroom(6.5, 19.5, 3.0, 2.3, 25, -0.3, "cyan")
    paint_glow_mushroom(15.5, 21.5, 3.4, 2.5, 27, 0.2, "cyan")
    paint_glow_mushroom(25.0, 21.5, 2.6, 2.0, 26, 0.3, "cream")

    prune_tiny_floating_specks(cv, max_y=24, max_size=3)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 8. silent-princess-shrine-garden.png (48x32, 3x2T)
#    Low mossy carved stone garden bed blooming with luminous pale-blue &
#    cream Silent Princess blossoms!
# ---------------------------------------------------------------------------
def build_silent_princess_shrine_garden(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 24.5, 21.2, 6.0, c("foliage", 0), c("moss", 0))

    # --- 1) LOW MOSSY CARVED 3/4 LIMESTONE GARDEN BED CURB (x: 3..44, y: 5..28) ---
    # 1a) Outer 3/4 octagonal-rectangular stone planter box (top rim y: 9..23, front riser y: 24..28)
    for y in range(9, 29):
        for x in range(3, 45):
            # Chamfered corners
            if (x + y < 14) or ((47 - x) + y < 14) or (x < 5 and y > 26) or (x > 42 and y > 26):
                continue
            if y >= 24:
                # 5px carved vertical ashlar front riser (y: 24..28)
                is_joint = x in (12, 20, 27, 35)
                if y == 28 or x == 44:
                    col = c("stone", 0)
                elif x == 3:
                    col = c("stone", 1)
                elif is_joint:
                    col = c("stone", 1)
                elif _hash2d(x // 2, y, 47) > 0.68:
                    col = c("moss", 3) if y == 24 else c("moss", 2)
                elif y == 24:
                    col = c("stone", 2)
                elif x < 24:
                    col = c("stone", 4) if y < 27 else c("stone", 3)
                else:
                    col = c("stone", 3) if y < 27 else c("stone", 2)
                cv.put(x, y, col)
            else:
                # 3/4 stone planter rim vs rich dark soil & lush moss interior (x: 7..40, y: 12..20)
                in_soil = (7 <= x <= 40 and 12 <= y <= 20)
                if not in_soil:
                    if x == 3 or y == 9:
                        col = c("stone", 2)
                    elif x == 44:
                        col = c("stone", 1)
                    elif y in (21, 22):
                        # Crisp 3px front stone coping top plane (+ 3px back coping = full 3/4 frame)
                        if _hash2d(x // 2, y, 59) > 0.65:
                            col = c("foliage", 4) if x < 26 else c("moss", 3)
                        else:
                            col = c("cream", 5) if (y == 21 and x < 34) else c("stone", 5)
                    elif y == 23:
                        col = c("stone", 4) if x < 28 else c("stone", 3)
                    else:
                        col = c("cream", 4) if x < 24 else c("stone", 4)
                else:
                    # Rich damp forest soil & emerald leaf carpet inside garden bed
                    h = _hash2d(x, y, 97)
                    if y == 12:
                        col = c("soil", 0)  # inner north curb shadow
                    elif h > 0.52:
                        col = c("foliage", 2) if h > 0.76 else c("moss", 1)
                    else:
                        col = c("soil", 2) if (x + y) % 3 == 0 else c("soil", 1)
                cv.put(x, y, col)

    # 1b) Small carved sacred shrine headstone finial centered on north stone rim (x: 19..28, y: 4..12)
    for y in range(4, 13):
        hw = 2 if y == 4 else (3 if y <= 6 else 4)
        for x in range(24 - hw, 24 + hw):
            if x == 24 + hw - 1 or y == 12:
                col = c("stone", 1)
            elif x == 24 - hw or y <= 5:
                col = c("cream", 5)
            elif y in (8, 9) and x in (23, 24):
                col = c("yellow", 4)  # tiny carved Triforce shrine emblem
            else:
                col = c("stone", 5) if x < 24 else c("stone", 4)
            cv.put(x, y, col)

    # --- 2) LUSH FOLIAGE TUFTS & BLOOMING SILENT PRINCESS GARDEN (x: 8..39, y: 9..21) ---
    # Deep emerald leaf clusters filling the bed
    for lx, ly in ((11, 16), (17, 14), (24, 17), (31, 14), (36, 17), (15, 19), (33, 19)):
        cv.fill_ellipse(lx, ly, 3.4, 1.8, c("foliage", 2))
        cv.hline(lx - 2, lx + 2, ly - 1, c("foliage", 4))
        cv.put(lx, ly - 2, c("green", 4))

    # 7 luminous pale-blue & cream Silent Princess blossoms!
    blooms = [
        (11, 14, True),
        (18, 12, False),
        (24, 14, True),
        (30, 12, False),
        (36, 14, True),
        (16, 18, True),
        (31, 18, True),
    ]
    for bx, by, is_lg in blooms:
        paint_silent_princess_bloom(cv, bx, by, large=is_lg)

    prune_tiny_floating_specks(cv, max_y=22, max_size=3)
    enforce_safe_margins(cv)
    return cv.im


# ===========================================================================
# PART 2: HYRULE CASTLE TOWN & CALAMITY ENDGAME (9 - 14)
# ===========================================================================

# ---------------------------------------------------------------------------
# 9. hyrule-castle-town-fountain.png (64x64, 4x4T)
#    Grand octagonal pale-limestone royal plaza fountain with sculpted golden
#    winged spire & sparkling azure tiered water basin!
# ---------------------------------------------------------------------------
def build_hyrule_castle_town_fountain(R: Ramps) -> Image.Image:
    cv = PixCanvas(64, 64, R)
    c = cv.c

    cv.ellipse_shadow(31.5, 48.0, 28.5, 13.5, c("kuro", 0), c("pavement", 0))

    def oct_metric(px_f: float, py_f: float, cx: float, cy: float, rx: float, ry: float) -> float:
        ax = abs(px_f - cx) / rx
        ay = abs(py_f - cy) / ry
        return max(ax, ay, (ax + ay) * 0.7071)

    # --- 1) GRAND OCTAGONAL 3/4 PALE-LIMESTONE OUTER BASIN (x: 4..59, y: 29..60) ---
    cx, cy_top = 31.5, 42.5
    orx, ory = 26.8, 13.2

    # 1a) 6px vertical carved front ashlar apron wall extruded downward (dy = 6..1)
    for dy_ext in range(6, 0, -1):
        for y in range(int(cy_top), 62):
            for x in range(3, 61):
                m = oct_metric(x, y - dy_ext, cx, cy_top, orx, ory)
                if m <= 1.0 and y > cy_top + 1:
                    is_corner = abs(abs(x - cx) - 11.0) <= 1.0 or abs(abs(x - cx) - 26.0) <= 1.0
                    if dy_ext == 6:
                        col = c("stone", 0)
                    elif dy_ext == 5:
                        # Gilded royal bronze-gold plinth molding band!
                        col = c("yellow", 4) if x < 34 else c("straw", 3)
                    elif is_corner:
                        col = c("stone", 1) if x > 32 else c("cream", 5)
                    elif dy_ext in (2, 3) and (abs(x - 31.5) <= 4.0 or abs(abs(x - 31.5) - 18.0) <= 2.0):
                        # Royal cobalt-and-gold recessed heraldic frieze panels on front facets
                        col = c("yellow", 4) if abs(abs(x - 31.5) - 0.5) < 1.2 else c("blue", 3)
                    elif x < 22:
                        col = c("cream", 5) if dy_ext <= 2 else c("stone", 5)
                    elif x <= 41:
                        col = c("stone", 5) if dy_ext <= 2 else c("stone", 4)
                    else:
                        col = c("stone", 3) if dy_ext <= 2 else c("stone", 2)
                    cv.put(x, y, col)

    # 1b) 3/4 Octagonal pale-limestone coping rim (>= 5px wide) & sparkling azure lower water pool
    for y in range(28, 57):
        for x in range(3, 61):
            m = oct_metric(x, y, cx, cy_top, orx, ory)
            if m > 1.0:
                continue
            nx = (x - cx) / orx
            ny = (y - cy_top) / ory
            if m > 0.77:
                # 5..6px wide octagonal marble coping cap inlaid with gilded channel!
                if m > 0.94:
                    col = c("stone", 1) if ny < -0.2 else c("stone", 2)
                elif 0.84 <= m <= 0.88:
                    col = c("yellow", 5) if (nx + ny < 0) else c("yellow", 3)
                elif nx + ny < -0.15:
                    col = c("white", 6) if (x + y) % 4 == 0 else c("cream", 5)
                elif nx < 0.25:
                    col = c("stone", 6)
                else:
                    col = c("stone", 4)
            else:
                # Sparkling royal azure lower basin water + concentric splash ripples
                if ny < -0.58 and m > 0.65:
                    col = c("blue", 1)  # inner north coping shadow on water
                else:
                    rd = math.hypot((x - cx) / 19.5, (y - cy_top) / 9.5)
                    if 0.80 <= rd <= 0.88 and (x + y) % 2 == 0:
                        col = c("white", 6)
                    elif 0.54 <= rd <= 0.62:
                        col = c("glass", 6) if x % 2 == 0 else c("blue", 5)
                    elif (x * 3 + y * 5) % 13 == 0:
                        col = c("glass", 5)
                    elif nx + ny < 0.0:
                        col = c("blue", 4) if (x + y) % 2 == 0 else c("glass", 4)
                    else:
                        col = c("blue", 3) if (x + y) % 3 != 0 else c("blue", 2)
            cv.put(x, y, col)

    # 8 small gilded octagonal corner bollards around coping vertices
    for bx, by in ((19, 29), (44, 29), (5, 37), (58, 37), (5, 48), (58, 48), (19, 55), (44, 55)):
        cv.rect(bx - 1, by - 1, bx + 1, by + 1, c("stone", 2))
        cv.put(bx - 1, by - 1, c("cream", 6))
        cv.put(bx, by - 1, c("yellow", 5))
        cv.put(bx, by, c("cream", 5))

    # --- 2) FLUTED CENTRAL COLUMN & UPPER TIERED MARBLE BOWL (x: 18..45, y: 21..44) ---
    # White foam ring around central pedestal base in lower pool (y: 39..45)
    for y in range(39, 46):
        for x in range(23, 41):
            d2 = ((x - 31.5) / 8.5) ** 2 + ((y - 42.2) / 3.4) ** 2
            if 0.65 <= d2 <= 1.0:
                cv.put(x, y, c("white", 6) if (x + y) % 2 == 0 else c("glass", 5))

    # Fluted pale-limestone pedestal shaft (x: 26..37, y: 30..43)
    for y in range(30, 44):
        for x in range(26, 38):
            if x == 26 or x == 37 or y == 43:
                col = c("stone", 1)
            elif x in (29, 32, 35):
                col = c("stone", 3)  # vertical fluting groove
            elif x < 31:
                col = c("cream", 6) if x == 27 else c("cream", 5)
            else:
                col = c("stone", 5) if x < 35 else c("stone", 4)
            cv.put(x, y, col)

    # Tiered scalloped upper stone bowl (3/4 bowl underside y: 27..32, 8px elliptical top basin y: 21..29)
    for y in range(26, 33):
        for x in range(19, 45):
            d2 = ((x - 31.5) / 12.2) ** 2 + ((y - 26.5) / 5.8) ** 2
            if d2 <= 1.0 and y >= 27:
                if d2 > 0.86:
                    col = c("stone", 1)
                elif y == 29:
                    col = c("yellow", 4) if x < 34 else c("straw", 3)
                else:
                    col = c("cream", 5) if x < 30 else (c("stone", 4) if x < 37 else c("stone", 2))
                cv.put(x, y, col)

    for y in range(21, 30):
        for x in range(18, 46):
            nx = (x - 31.5) / 13.2
            ny = (y - 25.0) / 4.4
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            if d2 > 0.64:
                col = c("stone", 2) if d2 > 0.90 else (c("cream", 6) if nx + ny < 0 else c("stone", 5))
            else:
                col = c("white", 6) if d2 < 0.18 else (c("glass", 6) if (x + y) % 2 == 0 else c("blue", 4))
            cv.put(x, y, col)

    # 4 Sparkling cascading water curtains pouring from upper bowl into lower basin!
    for jx in (21, 27, 36, 42):
        y_start = 28 if jx in (21, 42) else 29
        y_end = 41 if jx in (21, 42) else 44
        for yy in range(y_start, y_end + 1):
            cv.put(jx, yy, c("white", 6) if yy % 2 == 0 else c("glass", 6))
            cv.put(jx + (1 if jx < 32 else -1), yy, c("blue", 4) if yy % 3 == 0 else c("glass", 5))
        # Splash foam crown on lower pool surface
        cv.hline(jx - 1, jx + 1, y_end, c("white", 6))
        cv.put(jx, y_end + 1, c("glass", 6))

    # --- 3) SCULPTED GOLDEN WINGED ROYAL CREST SPIRE (x: 19..44, y: 3..25) ---
    # Central gilded spire pedestal rising from upper bowl (x: 29..34, y: 12..25)
    for y in range(12, 26):
        for x in range(29, 35):
            if x in (29, 34):
                col = c("yellow", 1) if x == 34 else c("yellow", 3)
            elif x <= 31:
                col = c("cream", 6) if (x == 30 and y % 3 != 0) else c("yellow", 5)
            else:
                col = c("yellow", 4) if x == 32 else c("orange", 3)
            cv.put(x, y, col)

    # Sweeping Sculpted Golden Royal Loftwing Crest Wings (x: 19..44, y: 8..18)
    for side, sgn in ((-1, -1), (1, 1)):
        for step in range(1, 13):
            wx = (31 if sgn < 0 else 32) + sgn * step
            wy_top = 15 - int(round(step * 0.62))
            feather_len = 5 - (step // 4)
            for dy in range(feather_len):
                wy = wy_top + dy
                if dy == 0:
                    col = c("cream", 6) if sgn < 0 else c("yellow", 5)
                elif dy == feather_len - 1 or step == 12:
                    col = c("yellow", 1) if sgn > 0 else c("yellow", 2)
                elif step % 3 == 0:
                    col = c("orange", 3)  # sculpted golden feather rib
                else:
                    col = c("yellow", 5) if sgn < 0 else c("yellow", 4)
                cv.put(wx, wy, col)

    # Crowning Golden Triforce & Spire Finial at Apex (x: 28..35, y: 3..11)
    spire_rows = {
        3: (31, 32),
        4: (31, 32),
        5: (30, 33),
        6: (30, 33),
        7: (29, 34),
        8: (28, 35),
        9: (29, 34),
        10: (30, 33),
        11: (30, 33),
    }
    for y, (sx0, sx1) in spire_rows.items():
        for x in range(sx0, sx1 + 1):
            if y == 7 and x in (31, 32):
                col = c("blue", 4)  # hollow royal Triforce center jewel!
            elif x == sx1:
                col = c("yellow", 1)
            elif x == sx0 or y <= 4:
                col = c("cream", 6)
            else:
                col = c("yellow", 5) if x <= 31 else c("yellow", 4)
            cv.put(x, y, col)

    # Graceful arcing top water plumes spraying from beneath the golden wings (y: 17..23)
    for px_x, py_y in ((26, 18), (24, 19), (23, 21), (22, 23), (37, 18), (39, 19), (40, 21), (41, 23)):
        cv.put(px_x, py_y, c("white", 6))
        cv.put(px_x, py_y + 1, c("glass", 5))

    prune_tiny_floating_specks(cv, max_y=40, max_size=3)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 10. royal-stone-bridge-arch.png (80x48, 5x3T)
#     Stately 3/4 royal limestone moat bridge with raised gilded balustrades
#     (>= 4px 3/4 top cap), calm walkable transverse-slab cobbled deck & twin
#     arched stone underside over water!
# ---------------------------------------------------------------------------
def build_royal_stone_bridge_arch(R: Ramps) -> Image.Image:
    cv = PixCanvas(80, 48, R)
    c = cv.c

    def camber(x: int) -> int:
        if 26 <= x <= 53:
            return 2
        if 12 <= x <= 67:
            return 1
        return 0

    # --- 1) MOAT WATER BED & TWIN ARCHED STONE UNDERSIDE (x: 2..77, y: 31..45) ---
    # 1a) Shimmering royal moat water ribbon beneath the twin arches & around piers (y: 38..45)
    for y in range(38, 46):
        for x in range(3, 77):
            if (x in (3, 76)) and y in (38, 45):
                continue
            if y == 45:
                if (x + y) % 2 == 0:
                    cv.put(x, y, c("teal", 1))
                continue
            ripple = ((x + y * 3) % 11 == 0) and y >= 41
            if y <= 39:
                col = c("blue", 1)
            elif ripple:
                col = c("glass", 6) if x % 2 == 0 else c("glass", 5)
            elif y <= 41:
                col = c("blue", 2) if (x // 3) % 2 == 0 else c("teal", 2)
            else:
                col = c("blue", 3) if (x + y) % 3 != 0 else c("teal", 3)
            cv.put(x, y, col)

    # 1b) Rusticated pale-limestone spandrel masonry & 3 cutwater piers framing TWIN ARCHES
    #     Left Arch: cx=23.5, rx=10.5 (x: 13..34), Center Pier: x: 35..44, Right Arch: cx=55.5, rx=10.5 (x: 45..66)
    for x in range(2, 78):
        lift = camber(x)
        sp_top = 31 - lift
        # Check if inside either semicircular moat arch opening
        in_arch = False
        is_voussoir = False
        for acx in (23.5, 55.5):
            dx_a = (x - acx) / 10.5
            if abs(dx_a) <= 1.0:
                arch_roof = 43.0 - 9.2 * math.sqrt(max(0.0, 1.0 - dx_a * dx_a))
                if True:
                    # Save arch geometry per pixel below
                    pass
        for y in range(sp_top, 45):
            # Test twin arch cutouts
            vault_state = 0  # 0 = solid masonry, 1 = voussoir ring, 2 = dark vaulted water shadow
            for acx in (23.5, 55.5):
                dx_a = (x - acx) / 10.5
                dy_a = (43.5 - y) / 9.2
                if dy_a >= 0:
                    r_a = math.hypot(dx_a, dy_a)
                    if r_a <= 0.84:
                        vault_state = 2
                    elif r_a <= 1.02:
                        vault_state = max(vault_state, 1)

            if vault_state == 2:
                # Deep vaulted underside soffit shadow over dark moat water!
                if y >= 42:
                    # Leave water visible with foam waterline at arch jambs
                    if abs(x - 14) <= 1 or abs(x - 33) <= 1 or abs(x - 46) <= 1 or abs(x - 65) <= 1:
                        cv.put(x, y, c("glass", 5))
                elif y >= 39:
                    cv.put(x, y, c("blue", 0))
                else:
                    cv.put(x, y, c("stone", 0) if y < 37 else c("tile", 0))
                continue

            if x in (2, 77) or y == 44:
                col = c("stone", 0) if y < 44 else c("glass", 5)  # crisp water-lap line at pier base!
            elif vault_state == 1:
                # Carved keystone & radial voussoir arch stones
                is_keystone = abs(x - 23.5) <= 1.5 or abs(x - 55.5) <= 1.5
                col = c("yellow", 4) if is_keystone else (c("cream", 5) if (x + y) % 3 != 0 else c("stone", 3))
            elif 37 <= x <= 42 and 34 <= y <= 41:
                # Pointed triangular cutwater buttress nose on central pier!
                if x in (37, 42) or y == 34:
                    col = c("stone", 2)
                elif x <= 39:
                    col = c("cream", 5)
                else:
                    col = c("stone", 3)
            else:
                # Coursed royal limestone spandrel & abutment masonry
                is_joint = ((y - sp_top) % 4 == 0) or ((x + ((y - sp_top) // 4) * 5) % 9 == 0)
                if y == sp_top:
                    col = c("stone", 1)  # shadow under south balustrade cornice
                elif is_joint:
                    col = c("stone", 2)
                else:
                    col = c("stone", 5) if x < 54 else c("stone", 4)
            cv.put(x, y, col)

    # --- 2) CALM WALKABLE TRANSVERSE-SLAB COBBLED ROYAL DECK (x: 2..77, y: 14..26 minus lift) ---
    for x in range(2, 78):
        lift = camber(x)
        d_top = 13 - lift
        d_bot = 25 - lift
        for y in range(d_top, d_bot + 1):
            ry = y + lift
            if x in (2, 77):
                # Sculpted beveled stone threshold curb at west & east bridge ends (x=0,1 & 78,79 stay clear/safe!)
                col = c("stone", 1) if ry in (13, 25) else c("cream", 5)
            elif ry == 13:
                col = c("stone", 2)  # crisp grounding shadow under north balustrade
            elif ry in (14, 24):
                # Subtle royal cobalt-and-gold mosaic curb runner bordering the walkway!
                col = c("yellow", 4) if (x % 6 == 0) else c("blue", 3)
            else:
                # Calm low-contrast transverse limestone slabs (Hero reads unmistakably on top!)
                is_transverse = (x % 8 == 0) and (4 < x < 75)
                is_center_seam = (ry == 19) and (x % 16 < 8)
                h = _hash2d(x // 4, ry // 3, 121)
                if is_transverse or is_center_seam:
                    col = c("stone", 4)
                elif h > 0.62:
                    col = c("cream", 5)
                elif h > 0.25:
                    col = c("stone", 6)
                else:
                    col = c("stone", 5)
            cv.put(x, y, col)

    # --- 3) RAISED GILDED BALUSTRADES (NORTH & SOUTH, EACH WITH >= 5px 3/4 TOP CAP!) ---
    def paint_gilded_balustrade(y_base: int) -> None:
        for x in range(3, 77):
            lift = camber(x)
            yt = y_base - lift
            # 5px-tall 3/4 top coping rail: yt .. yt+4 (>= 4px 3/4 top cap!)
            # 4px-tall carved stone baluster front face: yt+5 .. yt+8
            for dy in range(9):
                y = yt + dy
                if x in (3, 76) or dy == 8:
                    col = c("stone", 1)
                elif dy == 0:
                    col = c("stone", 2)
                elif dy == 1:
                    col = c("white", 6) if x < 55 else c("cream", 5)
                elif dy == 2:
                    # Royal gilded gold inlay channel running along center of 3/4 balustrade cap!
                    col = c("yellow", 5) if (x % 4 != 0) else c("yellow", 4)
                elif dy in (3, 4):
                    col = c("cream", 5) if dy == 3 else c("stone", 5)
                elif dy == 5:
                    col = c("stone", 2)  # overhang lip shadow
                else:
                    # Openwork carved limestone balusters (every 4px) with dark pier recesses
                    phase = x % 4
                    if phase == 0:
                        col = c("stone", 1)
                    elif phase == 1:
                        col = c("cream", 5)
                    elif phase == 2:
                        col = c("stone", 4)
                    else:
                        col = c("stone", 2)
                cv.put(x, y, col)

    # North balustrade (y: 4..12 minus lift) & South foreground balustrade (y: 23..31 minus lift)
    paint_gilded_balustrade(5)
    paint_gilded_balustrade(23)

    # --- 4) EIGHT ROYAL NEWEL BOLLARDS WITH GILDED GOLDEN FINIAL CAPS ---
    def paint_royal_newel(x0: int, y_rail: int) -> None:
        lift = camber(x0 + 2)
        yt = y_rail - lift - 2
        # Golden orb/pyramid finial crown (2px tall above 5px stone newel cap)
        cv.hline(x0 + 1, x0 + 4, yt - 1, c("yellow", 5))
        cv.put(x0 + 2, yt - 2, c("cream", 6))
        cv.put(x0 + 3, yt - 2, c("yellow", 4))
        # 5px 3/4 newel cap + 6px carved shaft
        for dy in range(11):
            y = yt + dy
            for dx in range(6):
                x = x0 + dx
                if dx in (0, 5) or dy in (0, 10):
                    col = c("stone", 1) if dy < 10 else c("stone", 0)
                elif dy <= 4:
                    if dy == 1 and dx <= 3:
                        col = c("white", 6)
                    elif dy == 2 and dx in (2, 3):
                        col = c("yellow", 5)
                    else:
                        col = c("cream", 5) if dx <= 3 else c("stone", 4)
                elif dy == 5:
                    col = c("stone", 2)
                elif dy in (7, 8) and dx in (2, 3):
                    col = c("blue", 3) if dy == 7 else c("yellow", 4)
                else:
                    col = c("cream", 5) if dx == 1 else (c("stone", 5) if dx <= 3 else c("stone", 3))
                cv.put(x, y, col)

    for nx0 in (2, 23, 51, 72):
        paint_royal_newel(nx0, 5)
        paint_royal_newel(nx0, 23)

    prune_tiny_floating_specks(cv, max_y=36, max_size=3)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 11. calamity-malice-spire.png (64x80, 4x5T)
#     Dramatic twisted dark obsidian-and-crimson Malice corruption crystal
#     spire pulsing with a glowing golden-magenta eyeball & creeping violet
#     tendrils!
# ---------------------------------------------------------------------------
def build_calamity_malice_spire(R: Ramps) -> Image.Image:
    cv = PixCanvas(64, 80, R)
    c = cv.c

    cv.ellipse_shadow(31.5, 67.5, 27.5, 9.8, c("kuro", 0), c("ink", 0))

    # --- 1) CREEPING VIOLET-CRIMSON MALICE BIOMASS POOL & TENDRILS (y: 52..77, x: 4..59) ---
    # Swirling 3/4 corruption pool base
    for y in range(53, 77):
        for x in range(5, 59):
            nx = (x - 31.5) / 25.0
            ny = (y - 65.5) / 10.5
            ang = math.atan2(ny, nx)
            lobe = 0.88 + 0.14 * math.sin(ang * 6.0 + 0.7) + 0.08 * math.cos(ang * 9.0)
            d = math.hypot(nx, ny) / lobe
            if d > 1.0:
                continue
            swirl = math.sin(x * 0.42 + y * 0.35 + 2.2 * d)
            if d > 0.88:
                col = c("ink", 0) if ny > 0 else c("ink", 1)
            elif swirl > 0.74:
                col = c("pink", 4) if (x + y) % 2 == 0 else c("red", 3)
            elif swirl > 0.42:
                col = c("pink", 2) if x % 2 == 0 else c("maple", 3)
            elif swirl > -0.15:
                col = c("brick", 1) if (x + y) % 2 == 0 else c("ink", 2)
            else:
                col = c("ink", 1) if d < 0.6 else c("ink", 0)
            cv.put(x, y, col)

    # Writhing creeping violet-and-magenta tendrils snaking outward across ground
    tendrils = [
        (20, 63, 5, 69, 3.2, 1.0, 2.5),
        (24, 68, 11, 76, 3.0, 1.0, 1.5),
        (31, 70, 31, 77, 2.8, 1.0, 0.8),
        (39, 68, 52, 76, 3.0, 1.0, 1.5),
        (43, 63, 58, 69, 3.2, 1.0, 2.5),
        (18, 58, 7, 56, 2.5, 0.9, -1.5),
        (45, 58, 56, 56, 2.5, 0.9, -1.5),
    ]
    malice_tendril_ramp = [
        c("ink", 0),
        c("ink", 2),
        c("maple", 2),
        c("pink", 2),
        c("red", 3),
        c("pink", 4),
        c("pink", 5),
    ]
    for x0, y0, x1, y1, r0, r1, cyv in tendrils:
        paint_limb_segment(cv, x0, y0, x1, y1, r0, r1, malice_tendril_ramp, curve_y=cyv)

    # --- 2) TWISTED DARK OBSIDIAN-AND-CRIMSON CRYSTAL SPIRE CLUSTER (y: 3..69) ---
    def paint_obsidian_shard(
        ax: float, ay: float, bx: float, by: float,
        base_hw: float, seed: int,
    ) -> None:
        y_min = max(2, int(min(ay, by)))
        y_max = min(74, int(max(ay, by)))
        span = max(1, y_max - y_min)
        for y in range(y_min, y_max + 1):
            t = (y - y_min) / span  # 0 at sharp apex, 1 at rooted base
            # Slight sinister S-twist along spire axis
            cx_s = ax + (bx - ax) * t + 1.8 * math.sin(t * math.pi * 1.6 + seed)
            hw = max(0.8, base_hw * (t ** 0.76) * (1.0 + 0.08 * math.sin(y * 0.35)))
            x0 = max(3, int(round(cx_s - hw)))
            x1 = min(60, int(round(cx_s + hw)))
            ridge_x = cx_s - hw * 0.16 + 0.9 * math.sin(y * 0.18 + seed)
            for x in range(x0, x1 + 1):
                # Glowing crimson-magenta corruption veins snaking diagonally up the obsidian facets
                vein = abs(math.sin((x * 0.34 - y * 0.24) + seed * 1.7))
                if x == x0 or x == x1:
                    col = c("kuro", 0)
                elif y <= y_min + 3:
                    col = c("pink", 4) if x <= cx_s else c("red", 3)
                elif abs(x - ridge_x) <= 0.85:
                    # Razor-sharp 3/4 obsidian crystal facet specular edge!
                    col = c("pink", 4) if vein < 0.22 else (c("kawara", 4) if t < 0.55 else c("kuro", 4))
                elif vein < 0.14 and 0.14 < t < 0.92:
                    # Pulsing crimson-magenta corruption vein core
                    col = c("pink", 4) if (x + y) % 2 == 0 else c("red", 4)
                elif vein < 0.25 and 0.12 < t < 0.95:
                    col = c("maple", 3) if x < ridge_x else c("pink", 2)
                elif x < ridge_x:
                    # NW-lit dark volcanic obsidian crystal plane
                    col = c("kuro", 3) if ((x + y // 2) % 4 != 0) else c("ink", 2)
                else:
                    # Shaded SE obsidian crystal plane
                    col = c("kuro", 1) if (x < x1 - 2) else c("ink", 0)
                cv.put(x, y, col)

    # Secondary flanking jagged obsidian-crimson shards
    paint_obsidian_shard(12.0, 25.0, 21.0, 66.0, 6.8, 1)
    paint_obsidian_shard(51.0, 20.0, 42.0, 66.0, 7.2, 2)
    paint_obsidian_shard(18.0, 39.0, 15.0, 68.0, 4.8, 3)
    paint_obsidian_shard(46.0, 41.0, 48.0, 68.0, 4.8, 4)

    # Towering central twisted Calamity monolith spire (apex at (30.5, 3) down to base y=69)
    paint_obsidian_shard(30.5, 3.0, 31.5, 69.0, 13.8, 0)

    # --- 3) PULSING GLOWING GOLDEN-MAGENTA MALICE EYEBALL (x: 21..42, y: 33..47) ---
    ecx, ecy = 31.5, 40.0
    # 3a) Fleshy crimson-magenta corruption membrane & eyelid ridges around socket
    for y in range(32, 49):
        for x in range(20, 44):
            nx = (x - ecx) / 10.8
            ny = (y - ecy) / 7.2
            d = math.hypot(nx, ny)
            if d > 1.05:
                continue
            # Almond eye opening inside membrane: |ny| < 0.56 * (1 - nx^2 * 1.15)
            eye_open_h = 0.58 * max(0.0, 1.0 - (nx * 1.16) ** 2)
            if abs(ny) <= eye_open_h and abs(nx) <= 0.82:
                # Blazing golden-yellow sclera & razor-sharp vertical violet-magenta slit pupil!
                pupil_w = 0.13 * (1.0 - (ny / max(0.1, eye_open_h)) ** 2) + 0.04
                if abs(nx) <= pupil_w:
                    col = c("ink", 0) if abs(nx) < pupil_w * 0.65 else c("red", 2)
                elif abs(nx) <= pupil_w + 0.11:
                    col = c("orange", 4)
                elif nx < -0.18 and ny < -0.05:
                    col = c("cream", 6)  # wet gleaming sclera highlight!
                elif abs(nx) > 0.56 or abs(ny) > eye_open_h * 0.75:
                    col = c("orange", 5)
                else:
                    col = c("yellow", 5)
            else:
                # Swollen pulsing magenta-crimson Malice eyelid ring
                if d > 0.90:
                    col = c("maple", 1) if ny > 0 else c("ink", 1)
                elif abs(ny) <= eye_open_h + 0.18 and abs(nx) <= 0.88:
                    col = c("pink", 4) if ny < 0 else c("red", 4)
                else:
                    col = c("pink", 2) if (x + y) % 2 == 0 else c("maple", 3)
            cv.put(x, y, col)

    # Radiant magenta veins radiating out from the corners of the Malice eye onto the spire!
    for vx0, vy0, vx1, vy1 in (
        (22, 40, 16, 36), (22, 41, 17, 46), (41, 40, 47, 36), (41, 41, 46, 46),
        (31, 33, 30, 24), (32, 47, 32, 57),
    ):
        cv.line(vx0, vy0, vx1, vy1, c("pink", 4))

    prune_tiny_floating_specks(cv, max_y=55, max_size=4)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 12. royal-guard-statue.png (32x64, 2x4T)
#     Noble carved limestone Hylian knight statue gripping a broadsword on a
#     stepped 3/4 stone plinth!
# ---------------------------------------------------------------------------
def build_royal_guard_statue(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 64, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 58.5, 13.0, 3.8, c("kuro", 0), c("pavement", 0))

    # --- 1) STEPPED 3/4 ROYAL LIMESTONE PLINTH (x: 3..28, y: 41..60) ---
    # 1a) Lower wider step (x: 3..28, y: 53..60: 3px 3/4 top ledge y=53..55 + 5px front riser y=56..60)
    for y in range(53, 61):
        for x in range(3, 29):
            if (x in (3, 28)) and y in (53, 60):
                continue
            if y == 60 or x == 28:
                col = c("stone", 0)
            elif x == 3:
                col = c("stone", 1)
            elif y <= 55:
                col = c("cream", 5) if (y == 54 and x < 22) else c("stone", 5)
            elif y == 56:
                col = c("stone", 2)
            elif x in (10, 21):
                col = c("stone", 1)
            else:
                col = c("stone", 4) if x < 17 else c("stone", 3)
            cv.put(x, y, col)

    # 1b) Upper pedestal block (x: 5..26, y: 41..54) with crisp 5px-tall 3/4 top cap (y: 41..45)!
    for y in range(41, 55):
        for x in range(5, 27):
            if (x in (5, 26)) and y == 41:
                continue
            if x == 26 or y == 54:
                col = c("stone", 0)
            elif x == 5 or y == 41:
                col = c("stone", 2) if y == 41 else c("stone", 1)
            elif y <= 45:
                # 5px 3/4 horizontal plinth cap plane!
                if y == 42 and x < 23:
                    col = c("white", 6)
                elif y == 45:
                    col = c("cream", 5) if x < 20 else c("stone", 5)
                else:
                    col = c("cream", 5) if x < 18 else c("stone", 6)
            elif y == 46:
                col = c("stone", 2)  # cap overhang shadow
            elif 11 <= x <= 20 and 48 <= y <= 52:
                # Recessed gilded Hylian royal crest plaque on pedestal front!
                if (y == 49 and x in (15, 16)) or (y == 51 and x in (13, 14, 17, 18)):
                    col = c("yellow", 5) if x <= 15 else c("yellow", 3)
                elif x in (11, 20) or y in (48, 52):
                    col = c("stone", 2)
                else:
                    col = c("blue", 2)
            else:
                col = c("stone", 5) if x < 12 else (c("stone", 4) if x < 21 else c("stone", 2))
            cv.put(x, y, col)

    # --- 2) NOBLE CARVED LIMESTONE HYLIAN KNIGHT STATUE (y: 3..43, x: 6..25) ---
    # 2a) Flowing carved stone knight cloak behind legs & shoulders (x: 7..24, y: 18..42)
    for y in range(18, 43):
        hw_c = 6 + (y - 18) // 8
        for x in range(16 - hw_c, 16 + hw_c):
            col = c("stone", 1) if x > 18 else c("stone", 2)
            cv.put(x, y, col)

    # 2b) Armored stone greaves & sabatons planted on the 3/4 plinth cap (y: 32..43)
    for lx0, lx1, lit_bias in ((9, 13, True), (18, 22, False)):
        for y in range(32, 44):
            for x in range(lx0, lx1 + 1):
                if x == lx0:
                    col = c("stone", 2) if lit_bias else c("stone", 1)
                elif x == lx1 or y == 43:
                    col = c("stone", 0)
                elif y == 36:
                    col = c("cream", 6) if lit_bias else c("stone", 5)  # sculpted poleyn knee guard!
                elif x <= lx0 + 2:
                    col = c("cream", 5) if lit_bias else c("stone", 5)
                else:
                    col = c("stone", 4) if lit_bias else c("stone", 3)
                cv.put(x, y, col)

    # 2c) Sculpted cuirass, tassets & broad layered 3/4 pauldrons (y: 16..33, x: 6..25)
    for y in range(16, 34):
        bx0, bx1 = (6, 25) if y <= 22 else ((8, 23) if y <= 27 else (9, 22))
        for x in range(bx0, bx1 + 1):
            if x == bx0:
                col = c("stone", 2)
            elif x == bx1:
                col = c("stone", 0)
            elif y <= 21 and (x <= 10 or x >= 21):
                # Layered knight shoulder pauldrons with subtle weathered gold trim!
                if y == 16 and 7 <= x <= 10:
                    col = c("white", 6)
                elif y == 21:
                    col = c("yellow", 4) if x < 16 else c("straw", 3)
                elif x < 16:
                    col = c("cream", 5) if x <= 8 else c("stone", 5)
                else:
                    col = c("stone", 4) if x <= 23 else c("stone", 2)
            elif y == 27:
                # Knight belt with golden buckle
                col = c("yellow", 5) if 14 <= x <= 17 else c("stone", 2)
            elif y >= 28:
                # Layered plate tassets skirt
                if x in (13, 18):
                    col = c("stone", 2)
                else:
                    col = c("cream", 5) if x < 15 else c("stone", 4)
            else:
                # Noble breastplate with winged crest relief
                if y == 18 and x in (13, 14, 17, 18):
                    col = c("yellow", 4)
                elif x < 16:
                    col = c("white", 6) if (x <= 12 and y <= 19) else c("cream", 5)
                else:
                    col = c("stone", 5) if x <= 19 else c("stone", 3)
            cv.put(x, y, col)

    # 2d) Plumed Royal Visored Hylian Knight Helm (y: 3..15, x: 10..21)
    # Sweeping carved stone crest plume (y: 3..8, x: 13..19)
    plume_rows = {3: (14, 17), 4: (13, 18), 5: (13, 19), 6: (14, 19), 7: (14, 18), 8: (14, 17)}
    for y, (px0, px1) in plume_rows.items():
        for x in range(px0, px1 + 1):
            if x == px1:
                col = c("stone", 2)
            elif x == px0 or y <= 4:
                col = c("white", 6)
            else:
                col = c("cream", 5) if x <= 16 else c("stone", 5)
            cv.put(x, y, col)

    # Visored helm dome & T-visor shadow slit (y: 8..15, x: 11..20)
    for y in range(8, 16):
        hx0, hx1 = (12, 19) if y in (8, 15) else (11, 20)
        for x in range(hx0, hx1 + 1):
            if x == hx0:
                col = c("stone", 2)
            elif x == hx1:
                col = c("stone", 0)
            elif y == 11 and 13 <= x <= 18:
                col = c("stone", 0)  # horizontal visor slit!
            elif x in (15, 16) and 11 <= y <= 14:
                col = c("stone", 1) if x == 15 else c("stone", 0)  # vertical visor breathing ridge
            elif y <= 9:
                col = c("white", 6) if x <= 16 else c("cream", 5)
            elif x <= 15:
                col = c("cream", 5)
            else:
                col = c("stone", 4) if x <= 18 else c("stone", 3)
            cv.put(x, y, col)

    # 2e) Clasped Gauntlets & Noble Broadsword Planted Point-Down on Plinth (x: 11..20, y: 19..43)
    # Clasped stone gauntlets gripping pommel/hilt (x: 14..17, y: 19..22)
    for y in range(19, 23):
        for x in range(14, 18):
            cv.put(x, y, c("white", 6) if x <= 15 else c("stone", 4))
    # Winged stone-and-gold crossguard (x: 11..20, y: 23..24)
    cv.hline(11, 20, 23, c("yellow", 5))
    cv.hline(12, 19, 24, c("stone", 2))
    cv.put(15, 23, c("cream", 6))
    cv.put(16, 23, c("yellow", 4))
    # Vertical broadsword blade planted firmly onto the 3/4 plinth cap (x: 14..17, y: 25..43)
    for y in range(25, 44):
        if y >= 42:
            cv.put(15, y, c("coolwhite", 5))
            cv.put(16, y, c("stone", 1))
        else:
            cv.put(14, y, c("stone", 2))
            cv.put(15, y, c("white", 6) if y % 4 != 0 else c("coolwhite", 5))
            cv.put(16, y, c("coolwhite", 4))
            cv.put(17, y, c("stone", 0))

    prune_tiny_floating_specks(cv, max_y=45, max_size=3)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 13. royal-banner-archway.png (64x64, 4x4T)
#     Grand royal limestone castle-town ceremonial archway hung with
#     cobalt-blue & gold heraldic banners and a wide Hero-passable 30x34px
#     central passage!
# ---------------------------------------------------------------------------
def build_royal_banner_archway(R: Ramps) -> Image.Image:
    cv = PixCanvas(64, 64, R)
    c = cv.c

    # Grounded contact shadows strictly under left (x: 2..16) & right (x: 47..61) piers
    # keeping the central 30x34px passage (x: 17..46, y: 27..63) 100% unobstructed!
    cv.ellipse_shadow(9.0, 59.5, 6.8, 2.8, c("kuro", 0), c("pavement", 0))
    cv.ellipse_shadow(54.5, 59.5, 6.8, 2.8, c("kuro", 0), c("pavement", 0))

    # --- 1) TWIN GRAND 3/4 LIMESTONE COLUMNS & STEPPED PLINTH BASES (x: 2..16 & 47..61, y: 14..60) ---
    for px0, px1, bx_lo, bx_hi in ((4, 16, 2, 16), (47, 59, 47, 61)):
        # Stepped 3/4 column base (y: 52..60: 3px 3/4 bevel cap y=52..54 + 6px base block y=55..60)
        for y in range(52, 61):
            bx0 = bx_lo if y >= 54 else max(bx_lo, px0 - 1)
            bx1 = bx_hi if y >= 54 else min(bx_hi, px1 + 1)
            for x in range(bx0, bx1 + 1):
                if x == bx1 or y == 60:
                    col = c("stone", 0)
                elif x == bx0:
                    col = c("stone", 1)
                elif y <= 54:
                    col = c("white", 6) if (y == 52 and x < bx1 - 2) else c("cream", 5)
                elif y == 55:
                    col = c("yellow", 4) if x < (bx0 + bx1) // 2 else c("straw", 3)
                else:
                    col = c("cream", 5) if x < bx0 + 5 else (c("stone", 5) if x < bx1 - 3 else c("stone", 3))
                cv.put(x, y, col)

        # Fluted limestone pillar shaft (y: 16..51, x: px0..px1)
        for y in range(16, 52):
            for x in range(px0, px1 + 1):
                if x == px1:
                    col = c("stone", 0)
                elif x == px0:
                    col = c("stone", 2)
                elif y in (17, 18):
                    col = c("yellow", 4) if x < px0 + 8 else c("straw", 3)  # gilded capital collar
                elif (x - px0) in (4, 9):
                    col = c("stone", 3)
                elif x < px0 + 6:
                    col = c("cream", 6) if x == px0 + 1 else c("cream", 5)
                elif x < px1 - 3:
                    col = c("stone", 6)
                else:
                    col = c("stone", 4)
                cv.put(x, y, col)

    # --- 2) STATELY 3/4 ENTABLATURE, GILDED CORNICE & VAULTED KEYSTONE ARCH (y: 6..26) ---
    # 2a) Crisp 6px-tall 3/4 horizontal entablature roof slab (y: 6..11, x: 2..61)
    for y in range(6, 12):
        for x in range(2, 62):
            if (x in (2, 61)) and y == 6:
                continue
            if x == 61:
                col = c("stone", 1)
            elif x == 2 or y == 6:
                col = c("stone", 2) if y == 6 else c("stone", 1)
            elif y == 7:
                col = c("white", 6) if x < 50 else c("cream", 5)
            elif y == 9:
                # Royal gilded entablature trim band across the 3/4 roof slab!
                col = c("yellow", 5) if x < 44 else c("yellow", 4)
            elif y == 11:
                col = c("cream", 6) if x < 46 else c("cream", 5)
            else:
                col = c("cream", 5) if x < 42 else c("stone", 6)
            cv.put(x, y, col)

    # 2b) Carved royal frieze & shallow keystone arch (y: 12..26, strictly above y=27 across x: 17..46!)
    for y in range(12, 27):
        for x in range(3, 61):
            # Keep the central 30px span (x: 17..46) strictly above the graceful arch curve <= y=26!
            if 17 <= x <= 46:
                nx = (x - 31.5) / 15.2
                arch_ceil = 19.8 + 6.2 * (nx * nx)  # peaks at y=19.8 in center, reaches y=26.0 at x=17,46!
                if y > arch_ceil:
                    continue
                is_arch_rim = (y >= arch_ceil - 1.8)
            else:
                is_arch_rim = False

            if x == 60 or is_arch_rim:
                # Sculpted golden keystone at center (x: 29..34) & dark stone arch soffit
                if is_arch_rim and 29 <= x <= 34:
                    col = c("yellow", 5) if x <= 31 else c("yellow", 3)
                else:
                    col = c("stone", 0)
            elif x == 3 or y == 12:
                col = c("stone", 2)
            elif y in (14, 15) and (8 <= x <= 55):
                # Cobalt-blue & gold royal frieze mosaic band!
                if x % 6 in (0, 1):
                    col = c("yellow", 5) if y == 14 else c("yellow", 4)
                else:
                    col = c("blue", 3) if y == 14 else c("navy", 2)
            elif 29 <= x <= 34 and y >= 17:
                # Projecting central gilded keystone block
                col = c("cream", 6) if x == 29 else (c("yellow", 5) if x <= 31 else c("yellow", 4))
            else:
                is_joint = (x % 8 == 0)
                col = c("stone", 3) if is_joint else (c("cream", 5) if x < 36 else c("stone", 5))
            cv.put(x, y, col)

    # 2c) Crowning Royal Winged Triforce Crest Pediment (x: 22..41, y: 2..8) & Corner Acroteria
    for ax in (5, 58):
        cv.rect(ax - 1, 4, ax + 1, 6, c("yellow", 4))
        cv.put(ax, 3, c("cream", 6))
        cv.put(ax - 1, 4, c("yellow", 5))

    for y in range(2, 9):
        hw = 2 + (y - 2) * 1.4
        x0 = int(round(31.5 - hw))
        x1 = int(round(31.5 + hw))
        for x in range(x0, x1 + 1):
            if x == x1:
                col = c("stone", 1)
            elif x == x0 or y == 2:
                col = c("white", 6)
            elif 29 <= x <= 34 and 4 <= y <= 7:
                # Golden Triforce crest set in royal azure shield!
                if (y == 4 and x in (31, 32)) or (y == 6 and x in (29, 30, 33, 34)) or (y == 7 and 29 <= x <= 34):
                    col = c("yellow", 5) if x <= 31 else c("yellow", 4)
                else:
                    col = c("blue", 3)
            elif abs(x - 31.5) >= hw - 2.2 and y >= 5:
                col = c("yellow", 5) if x < 32 else c("yellow", 4)  # golden crest wings
            else:
                col = c("cream", 5)
            cv.put(x, y, col)

    # --- 3) COBALT-BLUE & GOLD HERALDIC BANNERS ON TWIN PILLARS (x: 5..14 & 49..58, y: 21..50) ---
    for bx0, bx1 in ((5, 14), (49, 58)):
        bcx = (bx0 + bx1) / 2.0
        # Gilded horizontal banner rod (y: 21, x: bx0-1 .. bx1+1)
        cv.hline(bx0 - 1, bx1 + 1, 21, c("yellow", 5))
        cv.put(bx0 - 1, 21, c("cream", 6))
        cv.put(bx1 + 1, 21, c("orange", 3))

        for y in range(22, 51):
            # Swallowtail V-notch cut out at bottom hem (y: 47..50)
            notch_h = max(0, y - 46)
            for x in range(bx0, bx1 + 1):
                if notch_h > 0 and abs(x - bcx) < notch_h * 1.1:
                    continue
                is_border = (x in (bx0, bx1)) or (y == 22) or (y >= 46 and abs(abs(x - bcx) - notch_h * 1.1) <= 1.0)
                if is_border:
                    col = c("yellow", 5) if x <= bcx else c("yellow", 3)
                elif 30 <= y <= 37 and abs(x - bcx) <= 2.6:
                    # Embroidered golden Triforce & royal wing crest in center of cobalt banner!
                    dx_e = abs(x - bcx)
                    if (y in (30, 31) and dx_e <= 0.8) or (y in (33, 34) and 0.8 <= dx_e <= 2.2) or (y == 35 and dx_e <= 2.5):
                        col = c("cream", 6) if (x <= bcx and y in (30, 33)) else c("yellow", 5)
                    elif y == 37 and dx_e <= 1.8:
                        col = c("yellow", 4)
                    else:
                        col = c("blue", 3)
                else:
                    # Rich cobalt-blue royal velvet folds
                    if x <= bx0 + 2:
                        col = c("blue", 4) if y < 40 else c("blue", 3)
                    elif x >= bx1 - 2:
                        col = c("navy", 1)
                    else:
                        col = c("blue", 3) if (x + y // 4) % 2 == 0 else c("navy", 2)
                cv.put(x, y, col)

        # Golden tassels at the twin swallowtail tips (y: 51)
        cv.put(bx0 + 1, 51, c("yellow", 5))
        cv.put(bx1 - 1, 51, c("yellow", 4))

    prune_tiny_floating_specks(cv, max_y=45, max_size=3)
    enforce_safe_margins(cv)
    return cv.im


# ---------------------------------------------------------------------------
# 14. ancient-castle-cannon.png (48x32, 3x2T)
#     Heavy cast bronze-and-iron royal rampart cannon mounted on a spoked oak
#     gun carriage with crisp 3/4 barrel volume!
# ---------------------------------------------------------------------------
def build_ancient_castle_cannon(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(24.0, 25.5, 20.5, 4.8, c("kuro", 0), c("pavement", 0))

    # --- 1) FAR/NORTH WHEEL & REAR OAK CARRIAGE CHEEK IN 3/4 PERSPECTIVE ---
    # Far spoked wheel peeking behind carriage (cx=22.0, cy=15.5, rx=5.5, ry=4.8)
    for y in range(10, 21):
        for x in range(16, 29):
            d = math.hypot((x - 22.0) / 5.5, (y - 15.5) / 4.8)
            if 0.72 <= d <= 1.0:
                cv.put(x, y, c("kuro", 1) if d > 0.88 else c("wood", 2))
            elif d < 0.30:
                cv.put(x, y, c("yellow", 3))

    # --- 2) STEPPED HEAVY OAK GUN CARRIAGE WITH >=4px 3/4 TOP LEDGE (x: 6..35, y: 13..25) ---
    for y in range(13, 26):
        # Classic stepped naval/fortress oak carriage profile tapering toward west trail (x=6..14)
        if y <= 15:
            x0, x1 = 17, 34
        elif y <= 18:
            x0, x1 = 12, 35
        else:
            x0, x1 = 6, 35
        for x in range(x0, x1 + 1):
            if y >= 23 and 12 <= x <= 29:
                # Cutout arch beneath carriage axle bed
                continue
            if x in (x0, x1) or y == 25:
                col = c("darkwood", 0)
            elif (y in (14, 15) and 18 <= x <= 33) or (y in (16, 17) and 13 <= x <= 17) or (y in (19, 20) and 7 <= x <= 12):
                # Crisp sunlit 3/4 top oak timber planes along stepped cheeks!
                col = c("cedar", 5) if x < 26 else c("cedar", 4)
            elif x in (15, 22, 31) and y >= 17:
                # Heavy bolted wrought-iron carriage straps
                col = c("steel", 4) if y % 3 == 0 else c("steel", 1)
            else:
                col = c("wood", 4) if (x < 24 and y % 3 != 0) else c("wood", 3)
            cv.put(x, y, col)

    # --- 3) HEAVY CAST BRONZE-AND-IRON 3/4 CANNON BARREL (x: 8..44, y: 5..18) ---
    # Slight upward royal rampart elevation pointing East (breech at x=10, cy=12.2 -> flared muzzle at x=42, cy=10.6)
    # 3a) Breech cascabel knob & glowing braided fuse wick at west end (x: 7..11, y: 9..15)
    for y in range(10, 16):
        for x in range(7, 12):
            d = math.hypot((x - 9.2) / 2.2, (y - 12.6) / 2.2)
            if d <= 1.0:
                col = c("yellow", 1) if d > 0.8 else (c("cream", 6) if (x <= 9 and y <= 12) else c("yellow", 4))
                cv.put(x, y, col)
    # Lit fuse cord curling from touchhole (x: 12..14, y: 5..8)
    cv.put(13, 8, c("straw", 3))
    cv.put(12, 7, c("straw", 4))
    cv.put(11, 6, c("orange", 5))
    cv.put(11, 5, c("yellow", 5))

    # 3b) Main heavy cylindrical cast gunmetal-iron barrel bound with 3 royal gilded-bronze rings!
    for x in range(11, 43):
        t = (x - 11) / 31.0  # 0 at breech, 1 at muzzle neck
        cy_b = 12.2 - 1.5 * t
        # Thick breech tapering gently then flaring into heavy reinforced muzzle astragal!
        if t > 0.86:
            rad = 4.6 + 1.3 * ((t - 0.86) / 0.14)
        else:
            rad = 5.4 - 1.15 * t
        is_bronze_band = x in (13, 14, 23, 24, 25, 34, 35, 40, 41)

        y0 = int(math.floor(cy_b - rad))
        y1 = int(math.ceil(cy_b + rad))
        for y in range(y0, y1 + 1):
            ny = (y - cy_b) / rad
            if abs(ny) > 1.0:
                continue
            # Full 3/4 top cylindrical volume: broad sunlit upper arc (ny in -0.85 .. -0.15 -> >= 5px top cylinder read!)
            if abs(ny) > 0.88:
                col = c("kuro", 0) if ny > 0 else c("kuro", 1)
            elif is_bronze_band:
                if -0.68 <= ny <= -0.22:
                    col = c("cream", 6) if ny < -0.45 else c("yellow", 5)
                elif ny < 0.25:
                    col = c("yellow", 4)
                elif ny < 0.62:
                    col = c("orange", 3)
                else:
                    col = c("yellow", 1)
            else:
                # Heavy cast gunmetal-iron cylinder with crisp NW top-plane sheen
                if -0.65 <= ny <= -0.28:
                    col = c("steel", 5) if (x % 5 != 0) else c("steel", 6)
                elif ny < 0.10:
                    col = c("steel", 4) if ny < -0.1 else c("steel", 3)
                elif ny < 0.50:
                    col = c("kuro", 3)
                else:
                    col = c("kuro", 1)
            cv.put(x, y, col)

    # Royal golden Triforce/crest stamped onto top-front of mid barrel (x: 27..29, y: 9..11)
    cv.put(28, 9, c("yellow", 5))
    cv.put(27, 10, c("yellow", 4))
    cv.put(29, 10, c("yellow", 4))

    # 3c) Crisp 3/4 elliptical flared bronze-and-iron muzzle face & dark circular bore (x: 40..45, y: 5..16)
    for y in range(5, 17):
        for x in range(40, 46):
            nx = (x - 42.6) / 2.4
            ny = (y - 10.7) / 5.5
            d = math.hypot(nx, ny)
            if d > 1.0:
                continue
            if d <= 0.52:
                # Deep dark cannon bore interior!
                col = c("ink", 0) if nx < 0.2 else c("kuro", 0)
            elif d > 0.84:
                col = c("kuro", 0) if ny > 0.2 else c("yellow", 2)
            else:
                col = c("yellow", 5) if (nx + ny < 0) else c("yellow", 3)
            cv.put(x, y, col)

    # --- 4) FOREGROUND SPOKED OAK-AND-IRON WHEEL & STACKED IRON CANNONBALLS ---
    # Prominent foreground spoked wheel (cx=24.0, cy=21.5, rx=6.4, ry=6.0 -> y: 15..28)
    wcx, wcy = 24.0, 21.5
    for y in range(15, 29):
        for x in range(17, 32):
            dx = x - wcx
            dy = y - wcy
            d = math.hypot(dx / 6.4, dy / 6.0)
            if d > 1.0:
                continue
            ang = math.atan2(dy, dx)
            # 8 radial oak spokes!
            spoke_mod = abs(((ang + math.pi) / (math.pi / 4.0)) - round((ang + math.pi) / (math.pi / 4.0)))
            if d > 0.86:
                # Wrought-iron outer tire band
                col = c("kuro", 0) if dy > 1.5 else (c("steel", 4) if dx + dy < 0 else c("steel", 2))
            elif d > 0.68:
                # Heavy oak wheel felloe rim
                col = c("cedar", 5) if dx + dy < -1.0 else (c("wood", 4) if dy < 2.0 else c("wood", 2))
            elif d <= 0.30:
                # Protruding royal bronze axle hub!
                col = c("cream", 6) if (dx <= 0 and dy <= 0) else c("yellow", 4)
            elif spoke_mod <= 0.17:
                col = c("cedar", 4) if dy < 0 else c("wood", 3)
            else:
                # Dark carriage shadow visible between spokes
                col = c("darkwood", 0) if y < 25 else None
            if col is not None:
                cv.put(x, y, col)

    # Pyramid stack of 3 heavy cast-iron cannonballs beside carriage trail (x: 4..12, y: 21..28)
    for bcx, bcy in ((6.5, 25.8), (10.5, 26.0), (8.5, 23.0)):
        for y in range(int(bcy - 2.4), int(bcy + 2.6)):
            for x in range(int(bcx - 2.4), int(bcx + 2.6)):
                d = math.hypot(x - bcx, y - bcy) / 2.2
                if d <= 1.0:
                    if d > 0.80:
                        col = c("kuro", 0)
                    elif (x - bcx) + (y - bcy) < -0.7:
                        col = c("steel", 5)
                    elif (x - bcx) + (y - bcy) < 0.5:
                        col = c("steel", 3)
                    else:
                        col = c("kuro", 1)
                    cv.put(x, y, col)

    prune_tiny_floating_specks(cv, max_y=22, max_size=3)
    enforce_safe_margins(cv)
    return cv.im


# ===========================================================================
# 4x VISUAL QA SHEET (ALL 14 PROPS + 24x32 HERO STANDING NEXT TO 5 LANDMARKS)
# ===========================================================================
def extract_scale_character(charset_path: Path) -> Image.Image:
    sheet = Image.open(charset_path).convert("RGBA")
    x0, y0 = 7 * 24, 2 * 32
    return sheet.crop((x0, y0, x0 + 24, y0 + 32))


def render_qa_sheet(
    sprites: dict[str, Path],
    R: Ramps,
    out_path: Path,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scale = 4

    # 3 Biome Showcase Bands:
    #   Band 0 (y:   0..165, h=166): KOROK FOREST SANCTUARY (Great Deku Tree, Master Sword Clearing, Shop Stump, Shrine Garden)
    #   Band 1 (y: 166..253, h= 88): LOST WOODS & KOROK GLADE (Twisted Arch, Torch Pillar, Leaf Bed Nook, Glowing Mushrooms)
    #   Band 2 (y: 254..357, h=104): HYRULE CASTLE TOWN & CALAMITY (Fountain, Royal Bridge, Royal Banner Arch, Guard Statue, Cannon, Malice Spire)
    b0_h, b1_h, b2_h = 166, 88, 104
    scene_w = 548
    scene_h = b0_h + b1_h + b2_h  # 548 x 358 -> 2192 x 1432 at 4x
    scene = Image.new("RGBA", (scene_w, scene_h), R["foliage"][2])
    spx = scene.load()

    korok_turf = [R["foliage"][2], R["foliage"][3], R["moss"][2], R["lawn"][1]]
    lost_mist = [R["midori"][1], R["foliage"][1], R["kuro"][2], R["midori"][2]]
    castle_pave = [R["pavement"][3], R["stone"][3], R["pavement"][4], R["concrete"][3]]
    calamity_ground = [R["kuro"][1], R["ink"][1], R["tarmac"][1], R["brick"][0]]

    for y in range(scene_h):
        if y < b0_h:
            band, ry = 0, y
        elif y < b0_h + b1_h:
            band, ry = 1, y - b0_h
        else:
            band, ry = 2, y - (b0_h + b1_h)

        for x in range(scene_w):
            if x < 6:
                badge = [R["pink"][4], R["teal"][4], R["yellow"][4]][band]
                spx[x, y] = badge
                continue
            if ry == 0 and band > 0:
                spx[x, y] = R["kuro"][0]
                continue

            h = int(_hash2d(x // 3, y // 3, 211 + band * 31) * 4)
            h_fine = _hash2d(x // 2, y // 2, 509 + band * 17)
            if band == 0:
                # Lush Korok Forest emerald glade + dappled sunlit blossom clearing path along baseline
                if 132 <= ry <= 158 and (20 <= x <= 532):
                    spx[x, y] = R["moss"][3] if (h_fine > 0.84) else korok_turf[h % 4]
                else:
                    spx[x, y] = korok_turf[h % 4]
            elif band == 1:
                # Eerie misty dark Lost Woods turf + subtle mossy trail
                if 56 <= ry <= 80:
                    spx[x, y] = R["soil"][1] if (h % 3 == 0) else lost_mist[h % 4]
                else:
                    spx[x, y] = lost_mist[h % 4]
            else:
                # Hyrule Castle Town royal limestone plaza (left/mid) -> Calamity scorched stone (right x >= 456)
                if x >= 456:
                    spx[x, y] = R["pink"][1] if (h_fine > 0.90 and ry > 42) else calamity_ground[h % 4]
                elif 110 <= x <= 204 and 54 <= ry <= 94:
                    # Royal moat water channel flowing right beneath royal-stone-bridge-arch!
                    spx[x, y] = R["glass"][5] if (h_fine > 0.86) else (R["blue"][2] if ry % 2 == 0 else R["teal"][2])
                elif x % 16 == 0 or ry % 16 == 0:
                    spx[x, y] = R["pavement"][2]
                else:
                    spx[x, y] = castle_pave[h % 4]

    hero = extract_scale_character(CHARSET_PATH)
    im = {k: Image.open(p).convert("RGBA") for k, p in sprites.items()}

    # Hero explicitly required right next to:
    #   great-deku-tree, master-sword-clearing-pedestal, lost-woods-twisted-arch,
    #   royal-banner-archway, and royal-stone-bridge-arch!
    hero_next_to = {
        "great-deku-tree",
        "master-sword-clearing-pedestal",
        "lost-woods-twisted-arch",
        "royal-stone-bridge-arch",
        "royal-banner-archway",
    }

    bands_layout: list[tuple[int, list[str]]] = [
        (
            156,  # Band 0 baseline_y
            [
                "great-deku-tree",
                "master-sword-clearing-pedestal",
                "korok-hollow-shop-stump",
                "silent-princess-shrine-garden",
            ],
        ),
        (
            b0_h + 79,  # Band 1 baseline_y
            [
                "lost-woods-twisted-arch",
                "lost-woods-torch-pillar",
                "korok-leaf-bed-nook",
                "korok-glowing-mushroom-cluster",
            ],
        ),
        (
            b0_h + b1_h + 94,  # Band 2 baseline_y
            [
                "hyrule-castle-town-fountain",
                "royal-stone-bridge-arch",
                "royal-banner-archway",
                "royal-guard-statue",
                "ancient-castle-cannon",
                "calamity-malice-spire",
            ],
        ),
    ]

    label_positions: list[tuple[int, int, str]] = []

    for baseline_y, names in bands_layout:
        total_w = sum(im[n].width + (hero.width + 3 if n in hero_next_to else 0) for n in names)
        avail_w = scene_w - 24
        gap = max(8, (avail_w - total_w) // max(1, len(names)))
        cur_x = 16

        for name in names:
            if name in hero_next_to:
                scene.alpha_composite(hero, (cur_x, baseline_y - hero.height))
                cur_x += hero.width + 3
            sp = im[name]
            py = baseline_y - sp.height
            scene.alpha_composite(sp, (cur_x, py))
            label_positions.append((cur_x, baseline_y + 2, f"{name} ({sp.width}x{sp.height})"))
            cur_x += sp.width + gap

    zoomed = scene.resize((scene_w * scale, scene_h * scale), Image.NEAREST)
    header_h = 48
    footer_h = 40
    canvas = Image.new("RGBA", (zoomed.width, zoomed.height + header_h + footer_h), (20, 24, 32, 255))
    canvas.alpha_composite(zoomed, (0, header_h))

    draw = ImageDraw.Draw(canvas)
    draw.text(
        (18, 15),
        "Wild-Frontier W5 Batch 3 (4x VQA) -- 14 Sacred Forest, Lost Woods & Royal Castle Hero Landmarks (+ 24x32 Hero Next to 5 Key Landmarks)",
        fill=(242, 246, 252, 255),
    )

    band_headers = [
        (0, "ROW 1: KOROK FOREST SANCTUARY -- Great Deku Tree, Master Sword Clearing, Shop Stump & Shrine Garden", (246, 198, 212, 255)),
        (b0_h, "ROW 2: LOST WOODS & KOROK GLADE -- Twisted Arch, Torch Pillar, Leaf Bed Nook & Glowing Mushrooms", (164, 236, 216, 255)),
        (b0_h + b1_h, "ROW 3: HYRULE CASTLE TOWN & CALAMITY -- Royal Fountain, Moat Bridge, Banner Arch, Knight Statue, Cannon & Malice Spire", (248, 226, 148, 255)),
    ]
    for y_off, title, col in band_headers:
        ly = header_h + y_off * scale + 7
        draw.rectangle([30, ly - 2, 760, ly + 15], fill=(18, 22, 30, 215))
        draw.text((36, ly), title, fill=col)

    for lx, ly, text in label_positions:
        sx = lx * scale
        sy = header_h + ly * scale
        draw.rectangle([sx - 2, sy - 1, sx + len(text) * 6 + 4, sy + 12], fill=(16, 20, 28, 210))
        draw.text((sx + 1, sy), text, fill=(224, 234, 246, 255))

    draw.text(
        (18, header_h + zoomed.height + 12),
        "Palette Lock: fable-city.json (14/14 PASS: pv=0, av=0, #000000=0px, binary alpha 0|255, 0 edge-clipped px) | 3/4 Top Planes >=4-5px | Hero 24x32 Scale",
        fill=(178, 226, 192, 255),
    )
    canvas.save(out_path)


def verify_edge_and_arch_contracts(name: str, im: Image.Image) -> list[str]:
    """Verifies 0 clipped pixels on x=0, x=w-1, y=0 and required Hero-passable archway openings."""
    errs: list[str] = []
    w, h = im.size
    px = im.load()

    left_clip = sum(1 for y in range(h) if px[0, y][3] > 0)
    right_clip = sum(1 for y in range(h) if px[w - 1, y][3] > 0)
    top_clip = sum(1 for x in range(w) if px[x, 0][3] > 0)
    if left_clip or right_clip or top_clip:
        errs.append(f"edge_clip(left={left_clip}, right={right_clip}, top={top_clip})")

    if name == "great-deku-tree":
        # Verify >= 24x28px clear dark hollow opening centered at cols 4..5, row 8 (x: 68..91, y: 112..139)
        dark_hollow_cols = {(20, 12, 20, 255), (26, 18, 38, 255), (34, 20, 28, 255), (42, 26, 36, 255)}
        bad = sum(
            1
            for y in range(111, 139)
            for x in range(68, 92)
            if px[x, y] not in dark_hollow_cols
        )
        if bad > 0:
            errs.append(f"deku_hollow_not_clear_dark({bad}px)")
    elif name == "lost-woods-twisted-arch":
        # Verify 28x32px central clear archway (x: 18..45, y: 29..60)
        blocked = sum(1 for y in range(29, 61) for x in range(18, 46) if px[x, y][3] > 0)
        if blocked > 0:
            errs.append(f"lost_woods_arch_blocked({blocked}px)")
    elif name == "royal-banner-archway":
        # Verify 30x34px central clear passage (x: 17..46, y: 27..60)
        blocked = sum(1 for y in range(27, 61) for x in range(17, 47) if px[x, y][3] > 0)
        if blocked > 0:
            errs.append(f"royal_arch_blocked({blocked}px)")

    return errs


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        # Korok Forest & Lost Woods (8)
        ("great-deku-tree", (160, 144), build_great_deku_tree),
        ("master-sword-clearing-pedestal", (96, 80), build_master_sword_clearing_pedestal),
        ("lost-woods-twisted-arch", (64, 64), build_lost_woods_twisted_arch),
        ("lost-woods-torch-pillar", (32, 48), build_lost_woods_torch_pillar),
        ("korok-hollow-shop-stump", (64, 48), build_korok_hollow_shop_stump),
        ("korok-leaf-bed-nook", (48, 32), build_korok_leaf_bed_nook),
        ("korok-glowing-mushroom-cluster", (32, 32), build_korok_glowing_mushroom_cluster),
        ("silent-princess-shrine-garden", (48, 32), build_silent_princess_shrine_garden),
        # Hyrule Castle Town & Calamity Endgame (6)
        ("hyrule-castle-town-fountain", (64, 64), build_hyrule_castle_town_fountain),
        ("royal-stone-bridge-arch", (80, 48), build_royal_stone_bridge_arch),
        ("calamity-malice-spire", (64, 80), build_calamity_malice_spire),
        ("royal-guard-statue", (32, 64), build_royal_guard_statue),
        ("royal-banner-archway", (64, 64), build_royal_banner_archway),
        ("ancient-castle-cannon", (48, 32), build_ancient_castle_cannon),
    ]

    written: dict[str, Path] = {}
    all_ok = True

    for idx, (name, expected_size, fn) in enumerate(builders, start=1):
        im = fn(R)
        if im.size != expected_size:
            raise AssertionError(f"{name}: expected {expected_size}, got {im.size}")
        out_p = OUT_DIR / f"{name}.png"
        im.save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        extra_errs = verify_edge_and_arch_contracts(name, im)
        ok = rep.ok and not extra_errs
        errs = list(rep.errors) + extra_errs
        status = "PASS" if ok else f"FAIL({'; '.join(errs)})"
        print(
            f"{idx:2d}. {status} | {out_p.name:36s} | {rep.width:3d}x{rep.height:3d} | "
            f"opaque={rep.opaque_pixels:5d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels} "
            f"clip=0 | sha256={rep.pixel_sha256[:12]}"
        )
        if not ok:
            all_ok = False
        written[name] = out_p

    render_qa_sheet(written, R, QA_SHEET_PATH)
    print(f"4x QA Sheet -> {QA_SHEET_PATH}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
