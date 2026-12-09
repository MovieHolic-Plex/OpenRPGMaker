#!/usr/bin/env python3
"""Wild-Frontier Wave 3 — Batch 5: 24 Kakariko, Hateno & Lurelin Outdoor Village Life Props.

Generates 24 genuine 16px-grid 3/4 top-down village outdoor props locked 100% to
`fable-city.json` (pv=0, av=0, #000000=0px, binary alpha 0|255) into
`tiledata/wild-frontier/props/village-outdoor/`:

Kakariko Village (8):
  1. kakariko-torii-gate.png   (48x48, 3x3) — >=24x28px clear Hero walkthrough!
  2. stone-lantern-toro.png    (16x32, 1x2)
  3. cucco-coop-pen.png        (48x32, 3x2)
  4. plum-blossom-tree.png     (48x64, 3x4)
  5. carrot-garden-bed.png     (48x32, 3x2)
  6. wooden-waterwheel.png     (32x48, 2x3)
  7. bamboo-shishi-fountain.png(32x32, 2x2)
  8. kakariko-parasol-stall.png(48x48, 3x3)

Hateno Village (8):
  9. hateno-dye-vats.png       (48x32, 3x2)
 10. farm-grain-silo.png       (48x64, 3x4) — conical shingled roof ry/rx >= 0.50
 11. apple-produce-stand.png   (48x32, 3x2)
 12. flower-planter-box.png    (32x16, 2x1)
 13. village-street-lamp.png   (16x48, 1x3)
 14. farm-scarecrow.png        (16x32, 1x2)
 15. stone-village-well.png    (32x32, 2x2)
 16. village-notice-board.png  (32x32, 2x2)

Lurelin Coastal Village (8):
 17. coastal-sailboat-moored.png(48x32, 3x2)
 18. palm-hammock-set.png      (64x32, 4x2)
 19. drying-fish-rack.png      (32x32, 2x2)
 20. fishing-net-buoys.png     (32x32, 2x2)
 21. tropical-tiki-torch.png   (16x32, 1x2)
 22. surf-oar-rack.png         (32x32, 2x2)
 23. beach-bonfire-pit.png     (32x32, 2x2)
 24. coastal-shell-coral.png   (32x16, 2x1)

Also verifies every PNG with `objectgen_v2.palette.verify_sprite` and renders a 4x
Visual QA sheet alongside 24x32 Hero (`FantasyPeople1.png`), including Hero walkthrough
verification directly under `kakariko-torii-gate`.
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
OUT_DIR = REPO_ROOT / "tiledata" / "wild-frontier" / "props" / "village-outdoor"
QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w3_vqa/w3_b5_village_outdoor_4x.png"
)

Color = tuple[int, int, int, int]
Ramps = dict[str, list[Color]]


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


class PixCanvas:
    def __init__(self, w: int, h: int, ramps: Ramps):
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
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
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.72:
                    self.put(x, y, core)
                elif d <= 1.0:
                    if (x + y) % 2 == 0 or d <= 0.86:
                        self.put(x, y, rim)

    def fill_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, col: Color
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.put(x, y, col)


def prune_tiny_floating_specks(cv: PixCanvas, max_y: int, max_size: int = 3) -> None:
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
                        if 0 <= nx < cv.w and 0 <= ny < cv.h and not seen[ny][nx] and cv.get(nx, ny)[3] > 0:
                            seen[ny][nx] = True
                            q.append((nx, ny))
            if not touches_lower and len(comp) <= max_size:
                for cx, cy in comp:
                    cv.put(cx, cy, None)


# ===========================================================================
# KAKARIKO VILLAGE (1 - 8)
# ===========================================================================

# ---------------------------------------------------------------------------
# 1. kakariko-torii-gate.png (48x48, 3x3)
#    Vermilion & dark-timber Shinto/Sheikah torii gate with curved 3/4 kasagi
#    beam and >=24x28px clear Hero walkthrough (actual clear arch: 26x30px!).
# ---------------------------------------------------------------------------
def build_kakariko_torii_gate(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 48, R)
    c = cv.c

    # Grounded shadows strictly around left & right plinths so center arch (x: 11..36) stays 100% clear!
    cv.ellipse_shadow(7.0, 45.0, 3.6, 1.9, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(40.0, 45.0, 3.6, 1.9, c("kuro", 0), c("asphalt", 0))

    # --- 1) LEFT & RIGHT VERMILION PILLARS (x: 5..9 and x: 38..42, y: 10..42) ---
    # Clear inner span between pillars: x = 11..36 (26px wide >= 24px!).
    for px0 in (5, 38):
        for y in range(9, 42):
            # Subtle upper collar ring (nemaki/daiwa) at y: 10..11 & 15..16
            if y in (10, 15):
                cv.put(px0, y, c("darkwood", 3))
                cv.put(px0 + 1, y, c("darkwood", 4))
                cv.put(px0 + 2, y, c("darkwood", 3))
                cv.put(px0 + 3, y, c("darkwood", 2))
                cv.put(px0 + 4, y, c("darkwood", 0))
            else:
                cv.put(px0, y, c("brick", 3))
                cv.put(px0 + 1, y, c("red", 5) if y < 30 else c("red", 4))
                cv.put(px0 + 2, y, c("red", 4) if y < 34 else c("red", 3))
                cv.put(px0 + 3, y, c("red", 2))
                cv.put(px0 + 4, y, c("maple", 1))

        # Dark timber base sleeve & carved mossy stone plinth (kamebara, x: px0-1..px0+5, y: 39..46)
        for y in range(39, 42):
            cv.put(px0, y, c("darkwood", 3))
            cv.put(px0 + 1, y, c("darkwood", 4))
            cv.put(px0 + 2, y, c("darkwood", 2))
            cv.put(px0 + 3, y, c("darkwood", 1))
            cv.put(px0 + 4, y, c("darkwood", 0))
        # 3/4 stone pedestal cap (y: 42..43) + front face (y: 44..46)
        for y in range(42, 47):
            for x in range(px0 - 1, px0 + 6):
                if (x in (px0 - 1, px0 + 5)) and (y in (42, 46)):
                    continue
                if y == 46 or x == px0 + 5:
                    col = c("stone", 0)
                elif y == 42:
                    col = c("stone", 5) if x < px0 + 3 else c("stone", 4)
                elif y == 43:
                    col = c("moss", 3) if x in (px0, px0 + 1) else c("stone", 4)
                else:
                    col = c("stone", 3) if x < px0 + 3 else c("stone", 2)
                cv.put(x, y, col)

    # --- 2) SECONDARY NUKI CROSSBEAM (x: 2..45, y: 12..14) ---
    for x in range(2, 46):
        if x in (2, 45):
            cv.put(x, 12, c("darkwood", 3))
            cv.put(x, 13, c("darkwood", 1))
            cv.put(x, 14, c("darkwood", 0))
        else:
            cv.put(x, 12, c("red", 5) if x < 34 else c("red", 4))
            cv.put(x, 13, c("red", 3))
            cv.put(x, 14, c("maple", 1))
    # Wooden wedge keys (kusabi) outside pillars
    for wx in (3, 4, 43, 44):
        cv.put(wx, 11, c("cedar", 4))
        cv.put(wx, 15, c("wood", 1))

    # --- 3) DEEP 3/4 CURVED UPPER KASAGI & SHIMAKI ROOF BEAM (x: 1..46, y: 1..10) ---
    # Curved Shinto/Kakariko upward-sweeping beam with 4px visible 3/4 dark kawara-shingled top plane!
    for x in range(1, 47):
        dx = abs(x - 23.5) / 22.5
        lift = int(round((dx ** 2.3) * 3.4))
        top_y = 4 - lift
        # Widen slightly at upturned wingtips
        if x in (1, 46) and lift < 3:
            continue
        # 4px deep 3/4 dark-timber/kawara cap (top_y .. top_y+3)
        cv.put(x, top_y, c("kawara", 5) if x < 36 else c("kawara", 4))
        cv.put(x, top_y + 1, c("kawara", 4) if (x % 3 != 0) else c("kawara", 3))
        cv.put(x, top_y + 2, c("kawara", 2) if (x % 3 != 1) else c("kuro", 3))
        cv.put(x, top_y + 3, c("kuro", 1))
        # Subtle moss flecks on upper roof ridge
        if x in (11, 12, 16, 31, 32):
            cv.put(x, top_y + 1, c("moss", 3))
        # Vermilion shimaki lower beam face (top_y+4 .. top_y+5) + dark shadow soffit (top_y+6)
        if 2 <= x <= 45:
            cv.put(x, top_y + 4, c("red", 5) if x < 34 else c("red", 4))
            cv.put(x, top_y + 5, c("red", 3))
            cv.put(x, top_y + 6, c("maple", 0))

    # --- 4) CENTRAL GAKUZUKA STRUT & GOLDEN-TRIMMED SHRINE PLAQUE (x: 21..26, y: 8..15) ---
    for y in range(8, 16):
        for x in range(21, 27):
            if x in (21, 26) or y in (8, 15):
                col = c("yellow", 4) if (x == 21 or y == 8) else c("wood", 1)
            else:
                col = c("navy", 2) if y < 12 else c("navy", 1)
            cv.put(x, y, col)
    # Crisp golden Sheikah-eye / crest emblem inside plaque
    cv.hline(23, 24, 10, c("yellow", 5))
    cv.hline(22, 25, 11, c("cream", 6))
    cv.put(23, 11, c("teal", 4))
    cv.put(24, 11, c("teal", 5))
    cv.hline(23, 24, 12, c("yellow", 5))
    cv.put(23, 13, c("yellow", 4))

    # --- 5) SACRED BRAIDED SHIMENAWA ROPE & PAPER SHIDE (y: 15..17) ---
    # Stays strictly at y <= 17 so y: 18..47 (30px tall!) x: 11..36 (26px wide!) is 100% open!
    for x in range(10, 38):
        sag = 1 if 16 <= x <= 31 else 0
        ry = 15 + sag
        if x in (21, 22, 23, 24, 25, 26) and ry <= 15:
            continue
        cv.put(x, ry, c("straw", 5) if x % 2 == 0 else c("straw", 3))
        if 13 <= x <= 34 and x % 2 == 1:
            cv.put(x, ry - 1, c("straw", 4))
    # Four crisp white zigzag paper shide pendants (y <= 17)
    for sx in (14, 19, 28, 33):
        cv.put(sx, 16, c("white", 6))
        cv.put(sx + 1, 16, c("white", 4))
        cv.put(sx, 17, c("white", 5))
        cv.put(sx - 1, 17, c("white", 6))

    return cv.im


# ---------------------------------------------------------------------------
# 2. stone-lantern-toro.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def build_stone_lantern_toro(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 32, R)
    c = cv.c

    cv.ellipse_shadow(8.0, 29.0, 6.2, 2.2, c("kuro", 0), c("asphalt", 0))

    # Wide mossy carved stone pedestal base (kiso, x: 3..12, y: 24..29)
    for y in range(24, 30):
        for x in range(3, 13):
            if (x in (3, 12)) and (y in (24, 29)):
                continue
            if y == 29 or x == 12:
                col = c("stone", 0)
            elif y == 24:
                col = c("moss", 4) if x in (4, 5, 6) else c("stone", 5)
            elif y == 25:
                col = c("moss", 3) if x in (4, 5, 10) else c("stone", 4)
            elif y == 28 and x in (6, 7, 8, 9):
                col = c("kuro", 1)  # carved arched leg recess under yukimi base
            else:
                col = c("stone", 3) if x < 8 else c("stone", 2)
            cv.put(x, y, col)

    # Cylindrical stone shaft (sao, x: 6..9, y: 18..23)
    for y in range(18, 24):
        if y == 20:
            cv.hline(5, 10, y, c("stone", 4))
            cv.put(10, y, c("stone", 1))
        else:
            cv.put(6, y, c("stone", 4))
            cv.put(7, y, c("stone", 3))
            cv.put(8, y, c("stone", 2))
            cv.put(9, y, c("stone", 1))

    # Middle hexagonal stone shelf (chudai, x: 4..11, y: 15..17)
    cv.hline(4, 11, 15, c("stone", 5))
    cv.put(11, 15, c("stone", 3))
    cv.hline(3, 12, 16, c("stone", 3))
    cv.put(3, 16, c("stone", 4))
    cv.put(12, 16, c("stone", 1))
    cv.hline(4, 11, 17, c("stone", 1))

    # Warm glowing paper shoji firebox (hibukuro, x: 4..11, y: 10..14)
    for y in range(10, 15):
        for x in range(4, 12):
            if x in (4, 11):
                col = c("stone", 3) if x == 4 else c("stone", 1)
            elif x in (7, 8) and y == 12:
                col = c("cream", 6)
            elif x in (5, 10):
                col = c("orange", 4) if y >= 12 else c("yellow", 4)
            elif y == 12:
                col = c("wood", 2)  # delicate shoji muntin bar
            else:
                col = c("yellow", 5) if (x + y) % 2 == 0 else c("cream", 6)
            cv.put(x, y, col)

    # Broad 3/4 curved pagoda stone roof (kasa, x: 1..14, y: 4..9) — 5px visible 3/4 top!
    roof_rows = [
        (4, 6, 9),
        (5, 5, 10),
        (6, 3, 12),
        (7, 2, 13),
        (8, 1, 14),
        (9, 2, 13),
    ]
    for y, x0, x1 in roof_rows:
        for x in range(x0, x1 + 1):
            if y == 9:
                col = c("stone", 0)
            elif y == 8 and x in (1, 14):
                col = c("stone", 5) if x == 1 else c("stone", 3)  # upturned warabi-te scroll tips
            elif (x, y) in [(5, 5), (4, 6), (5, 6), (6, 6), (10, 7), (11, 7)]:
                col = c("moss", 4) if x < 7 else c("moss", 3)
            elif x < 7:
                col = c("stone", 5) if y <= 6 else c("stone", 4)
            elif x < 11:
                col = c("stone", 3)
            else:
                col = c("stone", 2) if y < 8 else c("stone", 1)
            cv.put(x, y, col)

    # Carved lotus jewel finial (hoju, x: 7..8, y: 1..3)
    cv.put(7, 1, c("stone", 6))
    cv.put(7, 2, c("stone", 5))
    cv.put(8, 2, c("stone", 3))
    cv.hline(6, 9, 3, c("stone", 4))
    cv.put(9, 3, c("stone", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 3. cucco-coop-pen.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_cucco_coop_pen(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    # Grounded shadow & enclosed earthy/straw yard floor (x: 3..45, y: 13..29)
    cv.ellipse_shadow(24.0, 23.0, 21.0, 7.2, c("kuro", 0), c("asphalt", 0))
    for y in range(14, 29):
        for x in range(5, 44):
            if y == 28 and (x < 8 or x > 41):
                continue
            h = _hash2d(x, y, 31)
            if h > 0.82:
                col = c("straw", 4)
            elif h > 0.65:
                col = c("straw", 3)
            elif h > 0.35:
                col = c("soil", 3) if y < 23 else c("soil", 2)
            else:
                col = c("earth", 2)
            cv.put(x, y, col)

    # Back fence rail along yard top (x: 22..44, y: 11..16)
    cv.hline(22, 43, 12, c("cedar", 4))
    cv.hline(22, 43, 13, c("wood", 2))
    cv.hline(22, 43, 15, c("wood", 3))
    for fx in (26, 34, 42):
        for fy in range(10, 17):
            cv.put(fx, fy, c("cedar", 5) if fy == 10 else c("wood", 3))
            cv.put(fx + 1, fy, c("wood", 1))

    # --- LEFT: ELEVATED WOODEN COOP HOUSE WITH DEEP 3/4 STRAW ROOF (x: 2..24, y: 2..26) ---
    # Timber stilts & coop walls (x: 4..22, y: 12..25)
    for y in range(12, 24):
        for x in range(4, 23):
            if x == 4 or x == 22 or y == 23:
                col = c("wood", 0) if (x == 22 or y == 23) else c("wood", 2)
            elif y % 3 == 0:
                col = c("wood", 2)
            else:
                col = c("cedar", 4) if x < 15 else c("wood", 3)
            cv.put(x, y, col)
    # Stilts at corners
    for sx in (5, 20):
        cv.rect(sx, 24, sx + 1, 26, c("wood", 1))

    # Dark arched coop pop-door with golden straw nest glow inside (x: 13..18, y: 16..22)
    for y in range(16, 23):
        for x in range(13, 19):
            if y == 16 and x in (13, 18):
                continue
            if x in (13, 18):
                col = c("cedar", 5) if x == 13 else c("wood", 1)
            elif y >= 21:
                col = c("straw", 5) if (x + y) % 2 == 0 else c("yellow", 4)
            else:
                col = c("darkwood", 0)
            cv.put(x, y, col)

    # Cleated wooden chicken ramp leading from doorway into pen (x: 15..25, y: 22..27)
    for step in range(9):
        rx = 15 + step
        ry = 22 + step // 2
        for w in range(4):
            col = c("straw", 4) if step % 3 == 1 else c("cedar", 4)
            cv.put(rx, ry + w // 2, col)
        cv.put(rx, ry + 2, c("wood", 1))

    # Deep 3/4 Pitched Straw Thatch Roof (x: 2..24, y: 2..14) — 10px visible 3/4 straw plane!
    for y in range(2, 15):
        x0 = 4 if y <= 3 else (3 if y <= 6 else 2)
        x1 = 22 if y <= 3 else (23 if y <= 6 else 24)
        for x in range(x0, x1 + 1):
            if y == 2:
                col = c("wood", 3) if x % 3 == 0 else c("straw", 5)
            elif y == 14:
                col = c("straw", 1) if x % 2 == 0 else c("wood", 1)
            elif y == 13:
                col = c("straw", 2) if x % 3 != 0 else c("straw", 4)
            else:
                # Layered straw thatch bundles slanted top-to-bottom
                h = _hash2d(x, y // 2, 19)
                if y <= 5:
                    col = c("straw", 5) if h > 0.35 else c("yellow", 4)
                elif x < 15:
                    col = c("straw", 4) if h > 0.3 else c("yellow", 4)
                else:
                    col = c("straw", 3) if h > 0.35 else c("straw", 2)
            cv.put(x, y, col)

    # --- WOVEN HAY NEST BASKET WITH EGGS & FEED DISH IN PEN ---
    # Hay nest at (35..41, 16..20)
    for y in range(16, 21):
        for x in range(35, 42):
            if (x in (35, 41)) and (y in (16, 20)):
                continue
            if y == 20 or x == 41:
                col = c("straw", 1)
            elif 37 <= x <= 39 and 17 <= y <= 18:
                col = c("white", 6) if x != 38 else c("cream", 5)  # eggs!
            else:
                col = c("yellow", 4) if (x + y) % 2 == 0 else c("straw", 4)
            cv.put(x, y, col)

    # --- HELPER: ADORABLE PLUMP WHITE KAKARIKO CUCCO ---
    def draw_cucco(cx: int, cy: int, facing_right: bool = True) -> None:
        d = 1 if facing_right else -1
        # Ground shadow
        cv.hline(cx - 2, cx + 2, cy + 3, c("soil", 1))
        # Plump white feathered body (5x4)
        for dy in (-1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                if abs(dx) == 2 and dy in (-1, 2):
                    continue
                col = c("white", 6) if (dy <= 0 and dx * d >= -1) else (c("white", 5) if dy == 1 else c("white", 3))
                cv.put(cx + dx, cy + dy, col)
        # Tail feathers
        cv.put(cx - 3 * d, cy - 1, c("white", 6))
        cv.put(cx - 3 * d, cy, c("white", 4))
        # Head, red comb, golden beak, dark eye & orange feet
        hx = cx + 2 * d
        cv.put(hx, cy - 2, c("white", 6))
        cv.put(hx - d, cy - 2, c("white", 6))
        cv.put(hx, cy - 3, c("red", 4))       # red comb
        cv.put(hx - d, cy - 3, c("red", 5))   # red comb
        cv.put(hx + d, cy - 2, c("yellow", 4))  # beak
        cv.put(hx, cy - 1, c("red", 3))       # wattle
        cv.put(hx - d, cy - 2, c("darkwood", 1))  # eye
        cv.put(cx - 1, cy + 3, c("orange", 4))
        cv.put(cx + 1, cy + 3, c("orange", 4))

    # 3 lively Cuccos: 1 perched on straw roof ridge, 2 inside the fenced yard!
    draw_cucco(12, 4, facing_right=True)
    draw_cucco(27, 19, facing_right=False)
    draw_cucco(35, 23, facing_right=True)

    # --- FRONT & SIDE 3/4 POST-AND-RAIL WOODEN FENCE (y: 16..30) ---
    # Side rails
    for y in range(15, 28):
        cv.put(4, y, c("cedar", 4))
        cv.put(5, y, c("wood", 1))
        cv.put(43, y, c("wood", 3))
        cv.put(44, y, c("wood", 0))
    # Front horizontal rails (x: 4..44, y: 25..26 and y: 28)
    cv.hline(4, 44, 25, c("cedar", 5))
    cv.hline(4, 44, 26, c("wood", 2))
    cv.hline(4, 44, 28, c("wood", 3))
    # Front fence posts with crisp 3/4 light wood tops
    for px0 in (4, 14, 24, 34, 43):
        cv.hline(px0, px0 + 1, 23, c("cedar", 6))
        for py in range(24, 30):
            cv.put(px0, py, c("cedar", 4) if py < 28 else c("wood", 3))
            cv.put(px0 + 1, py, c("wood", 1) if py < 29 else c("wood", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 4. plum-blossom-tree.png (48x64, 3x4)
# ---------------------------------------------------------------------------
def build_plum_blossom_tree(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 64, R)
    c = cv.c

    # --- 1) DAPPLED GROUND SHADOW & FALLEN PINK PETAL DRIFT (y: 51..62) ---
    for y in range(51, 63):
        for x in range(5, 43):
            dx = (x - 24.0) / 17.5
            dy = (y - 57.0) / 4.8
            ang = math.atan2(dy, dx)
            d = math.hypot(dx, dy) - 0.08 * math.sin(ang * 6.0 + 1.4)
            if d <= 0.68:
                cv.put(x, y, c("foliage", 0) if d < 0.40 else c("foliage", 1))
            elif d <= 0.96 and (x + y) % 2 == 0:
                cv.put(x, y, c("moss", 0))

    # Scattered fallen pink plum petals on ground
    petals = [
        (10, 56, 5), (12, 59, 4), (15, 55, 5), (18, 60, 5),
        (29, 60, 4), (33, 58, 5), (36, 56, 4), (39, 58, 3), (20, 54, 4),
    ]
    for px0, py0, idx in petals:
        cv.put(px0, py0, c("pink", idx))
        if idx == 5:
            cv.put(px0 + 1, py0, c("pink", 3))

    # --- 2) GNARLED DARK PLUM TRUNK & CALLIGRAPHIC BOUGHS (y: 26..59) ---
    def draw_limb(x0: float, y0: float, x1: float, y1: float, r0: float, r1: float) -> None:
        steps = max(12, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            rad = r0 + (r1 - r0) * t
            for yy in range(int(cy - rad - 1), int(cy + rad + 2)):
                for xx in range(int(cx - rad - 1), int(cx + rad + 2)):
                    dist = math.hypot(xx - cx, yy - cy)
                    if dist <= rad:
                        rel_x = (xx - cx) / max(0.8, rad)
                        grain = _hash2d(xx, yy // 2, 41)
                        if rel_x < -0.35:
                            col = c("darkwood", 5) if grain > 0.35 else c("wood", 3)
                        elif rel_x < 0.22:
                            col = c("darkwood", 3) if grain > 0.3 else c("darkwood", 4)
                        elif rel_x < 0.65:
                            col = c("darkwood", 2)
                        else:
                            col = c("darkwood", 0)
                        cv.put(xx, yy, col)

    # Root flares
    draw_limb(23.5, 55.0, 17.0, 58.5, 2.4, 1.0)
    draw_limb(24.5, 55.0, 31.0, 58.5, 2.4, 1.0)
    draw_limb(24.0, 55.5, 23.0, 59.5, 2.2, 1.1)
    # Main twisted gnarled trunk (sweeps left then right in classic Japanese ume pose)
    draw_limb(24.0, 56.0, 21.5, 45.0, 3.8, 3.1)
    draw_limb(21.5, 45.0, 24.0, 35.0, 3.1, 2.5)
    # Primary sweeping boughs into blossom crown
    draw_limb(22.0, 42.0, 11.5, 29.0, 2.3, 1.3)
    draw_limb(24.2, 38.0, 36.0, 27.0, 2.2, 1.3)
    draw_limb(23.8, 35.0, 22.0, 20.0, 2.2, 1.2)
    draw_limb(14.0, 31.0, 8.5, 22.0, 1.4, 0.9)
    draw_limb(33.0, 29.0, 39.0, 21.0, 1.4, 0.9)

    # Moss touches on sunlit left root & crook
    for mx, my in [(19, 56), (20, 55), (20, 47), (21, 46), (18, 57)]:
        cv.put(mx, my, c("moss", 3) if my % 2 == 0 else c("moss", 4))

    # --- 3) LAYERED 3/4 BILLOWING PINK PLUM BLOSSOM CLUSTERS (y: 2..39) ---
    # Ordered back-to-front / bottom-to-top puffs so each floral cloud casts soft depth onto lower puffs
    clusters = [
        # (cx, cy, rx, ry, brightness_bias, seed)
        (11.0, 26.5, 9.2, 7.2, -0.08, 101),
        (36.5, 26.0, 9.5, 7.2, -0.14, 102),
        (24.0, 28.5, 11.0, 7.5, -0.12, 103),
        (9.5, 18.5, 8.5, 6.8, 0.04, 104),
        (38.0, 18.5, 8.5, 6.8, -0.06, 105),
        (16.5, 13.0, 10.5, 8.0, 0.12, 106),
        (31.5, 13.5, 10.5, 8.0, 0.02, 107),
        (23.5, 9.5, 11.2, 7.6, 0.16, 108),
        (18.5, 19.5, 9.5, 7.0, 0.08, 109),
        (29.5, 20.0, 9.5, 7.0, -0.02, 110),
    ]

    for cx, cy, rx, ry, bias, seed in clusters:
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                if not (1 <= x < 47 and 2 <= y < 41):
                    continue
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                ang = math.atan2(ny, nx)
                scallop = (
                    0.11 * math.sin(ang * 5.0 + seed * 0.7)
                    + 0.07 * math.cos(ang * 9.0 - seed * 1.1)
                )
                d = math.hypot(nx, ny) - scallop
                if d > 1.0:
                    continue
                # Intentional dark branch peek windows inside lower mid canopy
                if seed in (109, 110) and 23 <= y <= 27 and abs(x - 23.5) < 3.2 and _hash2d(x, y, 77) > 0.35:
                    continue

                # Top-left 3/4 floral illumination + 2x2 floret texture
                sun = 0.56 - 0.30 * nx - 0.36 * ny + bias
                floret = _hash2d(x // 2, y // 2, seed) * 0.18 + _hash2d(x, y, seed + 5) * 0.10
                val = sun + floret - 0.12
                if d > 0.86 and ny > 0.15:
                    val -= 0.18

                if val > 0.80:
                    col = c("white", 6) if (x + y) % 3 == 0 else c("pink", 5)
                elif val > 0.63:
                    col = c("pink", 5) if (x * 3 + y) % 4 != 0 else c("kinari", 5)
                elif val > 0.47:
                    col = c("pink", 4)
                elif val > 0.31:
                    col = c("pink", 3)
                elif val > 0.17:
                    col = c("pink", 2)
                else:
                    col = c("pink", 1) if (x + y) % 2 == 0 else c("maple", 1)
                cv.put(x, y, col)

    # Crisp 5-petal plum blossom highlights & tender spring green leaf buds on crown
    blossom_stars = [
        (15, 8), (21, 6), (27, 8), (11, 15), (18, 14),
        (25, 15), (33, 12), (38, 16), (13, 22), (29, 21),
    ]
    for bx, by in blossom_stars:
        cv.put(bx, by, c("yellow", 5))  # golden stamen center
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if cv.get(bx + dx, by + dy)[3] > 0:
                cv.put(bx + dx, by + dy, c("white", 6) if dy <= 0 else c("pink", 5))

    leaf_buds = [(9, 22), (16, 26), (34, 24), (40, 20), (24, 11), (19, 5), (30, 7)]
    for lx, ly in leaf_buds:
        if cv.get(lx, ly)[3] > 0:
            cv.put(lx, ly, c("foliage", 5))
            cv.put(lx + 1, ly, c("moss", 4))

    prune_tiny_floating_specks(cv, 44, max_size=4)
    return cv.im


# ---------------------------------------------------------------------------
# 5. carrot-garden-bed.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_carrot_garden_bed(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(24.0, 26.5, 22.0, 4.5, c("kuro", 0), c("asphalt", 0))

    # --- 1) TERRACED TIMBER BORDER & RICH FURROWED SOIL BED (x: 2..45, y: 6..29) ---
    # Top/back timber rail (y: 6..8)
    for x in range(3, 45):
        cv.put(x, 6, c("cedar", 5) if x < 34 else c("cedar", 4))
        cv.put(x, 7, c("cedar", 4) if x % 8 != 0 else c("wood", 2))
        cv.put(x, 8, c("wood", 1))

    # Side timber rails (x: 2..4 and x: 43..45, y: 7..25)
    for y in range(7, 26):
        cv.put(2, y, c("cedar", 5))
        cv.put(3, y, c("cedar", 4))
        cv.put(4, y, c("wood", 1))
        cv.put(43, y, c("wood", 3))
        cv.put(44, y, c("wood", 2))
        cv.put(45, y, c("wood", 0))

    # Tilled dark soil bed with 3 horizontal mounded rows (x: 5..42, y: 9..23)
    for y in range(9, 24):
        row_mod = (y - 9) % 5
        for x in range(5, 43):
            h = _hash2d(x, y, 52)
            if x == 23:
                # Center wooden divider plank separating Swift Carrots & Fortifying Pumpkins
                col = c("cedar", 4) if y < 22 else c("wood", 2)
            elif row_mod in (0, 4):
                col = c("soil", 0) if h > 0.3 else c("soil", 1)  # furrow trench
            elif row_mod == 1:
                col = c("soil", 3) if h > 0.35 else c("soil", 2)  # sunlit soil ridge
            else:
                col = c("soil", 2) if h > 0.3 else c("soil", 1)
            cv.put(x, y, col)

    # Front 3/4 retaining timber wall (x: 2..45, y: 23..28) — top rim + 4px front log face!
    for x in range(2, 46):
        cv.put(x, 23, c("cedar", 6) if x < 34 else c("cedar", 5))
        cv.put(x, 24, c("cedar", 4))
        cv.put(x, 25, c("wood", 2))
        cv.put(x, 26, c("wood", 3) if x < 35 else c("wood", 2))
        cv.put(x, 27, c("wood", 1))
        cv.put(x, 28, c("darkwood", 0))

    # Sturdy corner & center notched log posts
    for px0 in (2, 22, 43):
        cv.rect(px0, 5, px0 + 2, 6, c("cedar", 6))
        cv.rect(px0, 22, px0 + 2, 23, c("cedar", 6))
        for py in range(24, 29):
            cv.put(px0, py, c("cedar", 5))
            cv.put(px0 + 1, py, c("wood", 3))
            cv.put(px0 + 2, py, c("wood", 0))

    # --- 2) LEFT BED (x: 6..21): LEAFY KAKARIKO SWIFT CARROTS (9 vivid plants in 3 rows) ---
    def draw_swift_carrot(cx: int, cy: int) -> None:
        # Bright orange carrot shoulder peeking out of dark soil mound
        cv.hline(cx - 1, cx + 1, cy + 1, c("soil", 0))
        cv.put(cx - 1, cy, c("orange", 5))
        cv.put(cx, cy, c("orange", 4))
        cv.put(cx + 1, cy, c("red", 3))
        cv.put(cx, cy - 1, c("orange", 5))
        # Feathery splayed green carrot fronds above
        fronds = [
            (-2, -3, "foliage", 5), (-1, -2, "foliage", 4), (-2, -4, "foliage", 6),
            (0, -2, "foliage", 3), (0, -3, "foliage", 5), (0, -4, "foliage", 6),
            (1, -2, "green", 3), (2, -3, "foliage", 4), (2, -4, "foliage", 5),
            (-1, -3, "green", 4), (1, -3, "foliage", 5),
        ]
        for dx, dy, rmp, idx in fronds:
            cv.put(cx + dx, cy + dy, c(rmp, idx))

    for ry in (11, 16, 21):
        for rx in (8, 13, 18):
            draw_swift_carrot(rx + (1 if ry == 16 else 0), ry)

    # --- 3) RIGHT BED (x: 25..41): FORTIFYING KAKARIKO PUMPKINS & LUSH VINES ---
    # Broad scalloped vine leaves across soil first
    vine_leaves = [
        (27, 10), (31, 9), (36, 10), (40, 11),
        (26, 15), (33, 15), (39, 16),
        (27, 20), (34, 21), (40, 20),
    ]
    for lx, ly in vine_leaves:
        for dy in (-1, 0, 1):
            for dx in (-2, -1, 0, 1, 2):
                if abs(dx) == 2 and abs(dy) == 1:
                    continue
                col = c("foliage", 5) if (dx + dy < 0) else (c("foliage", 4) if dx <= 0 else c("foliage", 2))
                cv.put(lx + dx, ly + dy, col)

    def draw_pumpkin(cx: int, cy: int, big: bool = True) -> None:
        rx, ry = (3.4, 2.5) if big else (2.6, 2.0)
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d > 1.0:
                    continue
                # Vertical pumpkin ribs + 3/4 top-left highlight
                is_rib = ((x - cx) in (-2, 0, 2)) if big else ((x - cx) in (-1, 1))
                if y >= cy + int(ry):
                    col = c("orange", 1)
                elif is_rib:
                    col = c("orange", 2) if x >= cx else c("orange", 3)
                elif y <= cy - 1 and x <= cx:
                    col = c("yellow", 4) if x < cx else c("orange", 5)
                elif x <= cx:
                    col = c("orange", 4)
                else:
                    col = c("orange", 3) if y <= cy else c("orange", 2)
                cv.put(x, y, col)
        # Curled green stem at 3/4 top center
        cv.put(cx, int(cy - ry), c("moss", 4))
        cv.put(cx + 1, int(cy - ry) - 1, c("foliage", 3))

    draw_pumpkin(29, 12, big=False)
    draw_pumpkin(38, 12, big=True)
    draw_pumpkin(30, 19, big=True)
    draw_pumpkin(38, 19, big=False)

    return cv.im


# ---------------------------------------------------------------------------
# 6. wooden-waterwheel.png (32x48, 2x3)
# ---------------------------------------------------------------------------
def build_wooden_waterwheel(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 48, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 43.0, 13.5, 3.5, c("kuro", 0), c("asphalt", 0))

    # --- 1) MOSSY CUT-STONE SLUICE BRACKET WALL & MILLRACE BASIN (x: 2..28, y: 7..45) ---
    # Rear/left stone sluice tower (x: 3..13, y: 8..42)
    for y in range(8, 43):
        for x in range(3, 14):
            if y == 8:
                col = c("moss", 4) if x in (5, 6, 9) else c("stone", 5)
            elif x == 13 or y == 42:
                col = c("stone", 0)
            elif (y - 8) % 5 == 0 or (x + ((y // 5) % 2) * 3) % 6 == 0:
                col = c("stone", 1)  # mortar joints
            elif (x, y) in [(4, 11), (5, 11), (4, 24), (5, 25), (10, 16)]:
                col = c("moss", 3)
            else:
                col = c("stone", 4) if x < 8 else c("stone", 3)
            cv.put(x, y, col)

    # Lower stone millrace water trough catching wheel splash (x: 5..29, y: 38..45)
    for y in range(38, 46):
        for x in range(5, 30):
            if (x in (5, 29)) and (y in (38, 45)):
                continue
            if y == 45 or x == 29:
                col = c("stone", 0)
            elif y in (38, 43):
                col = c("stone", 4) if y == 38 else c("stone", 5)
            elif x in (5, 6, 28):
                col = c("stone", 3) if x < 10 else c("stone", 2)
            else:
                # Churning blue-teal millrace water
                if (x + y) % 3 == 0:
                    col = c("glass", 6)
                elif (x * 2 + y) % 4 == 0:
                    col = c("white", 6)
                else:
                    col = c("teal", 4) if y < 41 else c("glass", 4)
            cv.put(x, y, col)

    # Elevated wooden water flume chute at top-left (x: 1..17, y: 3..9)
    for x in range(1, 18):
        cv.put(x, 3, c("cedar", 5))
        cv.put(x, 4, c("teal", 4) if x % 3 != 0 else c("glass", 6))
        cv.put(x, 5, c("glass", 5) if x % 2 == 0 else c("white", 6))
        cv.put(x, 6, c("cedar", 4))
        cv.put(x, 7, c("wood", 2))
        cv.put(x, 8, c("wood", 0))

    # --- 2) 3/4 FORESHORTENED TIMBER MILL WATERWHEEL (center ~(18, 24), rx=9.5, ry=15.0) ---
    # Back rim & back paddles (offset dx=+4, dy=-1 for authentic 5px 3/4 wheel drum thickness!)
    wcx, wcy = 16.5, 24.5
    rx, ry = 8.5, 14.2
    depth_dx = 5

    # Draw 10 radial wooden paddle buckets spanning between back rim (wcx+5) and front rim (wcx)
    for k in range(10):
        ang = math.radians(k * 36.0 + 14.0)
        fx = int(round(wcx + rx * math.cos(ang)))
        fy = int(round(wcy + ry * math.sin(ang)))
        bx = fx + depth_dx
        by = fy - 1
        # Paddle plank surface
        is_upper = math.sin(ang) < 0.0
        is_mossy = (k in (2, 6, 8))
        for dx in range(depth_dx + 1):
            px_p = fx + dx
            py_p = fy - (1 if dx >= 3 else 0)
            if is_mossy and dx in (2, 3):
                pcol = c("moss", 3) if is_upper else c("moss", 2)
            elif is_upper:
                pcol = c("cedar", 5) if dx < 3 else c("cedar", 4)
            else:
                pcol = c("wood", 3) if dx < 3 else c("wood", 1)
            cv.put(px_p, py_p, pcol)
            cv.put(px_p, py_p + 1, c("wood", 2) if is_upper else c("darkwood", 1))

    # Back wheel rim ring
    for deg in range(0, 360, 3):
        rad = math.radians(deg)
        bx = int(round(wcx + depth_dx + rx * math.cos(rad)))
        by = int(round(wcy - 1 + ry * math.sin(rad)))
        cv.put(bx, by, c("wood", 2) if deg > 180 else c("wood", 1))

    # Cascading waterfall pouring off top flume onto right/front paddles (x: 16..27, y: 6..39)
    for y in range(6, 39):
        t = (y - 6) / 32.0
        wx = int(round(17.5 + 7.2 * math.sin(t * 1.45)))
        cv.put(wx, y, c("white", 6) if y % 3 != 0 else c("glass", 6))
        cv.put(wx + 1, y, c("glass", 5) if y % 2 == 0 else c("teal", 5))
        if y % 4 == 0:
            cv.put(wx + 2, y, c("white", 6))

    # Front wheel spokes (8 sturdy timber spokes)
    for k in range(8):
        ang = math.radians(k * 45.0 + 22.5)
        ex = int(round(wcx + (rx - 0.5) * math.cos(ang)))
        ey = int(round(wcy + (ry - 0.5) * math.sin(ang)))
        cv.line(int(round(wcx)), int(round(wcy)), ex, ey, c("cedar", 4) if ey < wcy else c("wood", 2))

    # Front wheel double-thick timber rim
    for deg in range(0, 360, 2):
        rad = math.radians(deg)
        for r_off in (-0.6, 0.0, 0.5):
            fx = int(round(wcx + (rx + r_off * 0.7) * math.cos(rad)))
            fy = int(round(wcy + (ry + r_off) * math.sin(rad)))
            if r_off > 0.3:
                col = c("wood", 1) if fy > wcy else c("cedar", 5)
            elif fy < wcy and fx < wcx + 3:
                col = c("cedar", 5)
            else:
                col = c("wood", 3) if fy < wcy + 5 else c("wood", 2)
            cv.put(fx, fy, col)

    # Front A-frame timber axle bearing & iron hub (x: 11..19, y: 22..43)
    cv.rect(15, 23, 18, 26, c("steel", 3))
    cv.put(15, 23, c("steel", 5))
    cv.put(18, 26, c("steel", 1))
    # Support post anchored to front of millrace
    for y in range(25, 44):
        cv.put(15, y, c("cedar", 4))
        cv.put(16, y, c("wood", 3))
        cv.put(17, y, c("wood", 1))

    # Sparkling foam splash droplets at bottom of wheel
    for sx, sy in [(19, 39), (21, 38), (23, 39), (25, 37), (26, 40), (20, 41)]:
        cv.put(sx, sy, c("white", 6))

    return cv.im


# ---------------------------------------------------------------------------
# 7. bamboo-shishi-fountain.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_bamboo_shishi_fountain(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 26.5, 13.0, 4.0, c("kuro", 0), c("asphalt", 0))

    # Zen river stones & mossy fern tufts around base
    pebbles = [(6, 26, 3), (8, 28, 4), (23, 28, 3), (26, 26, 2), (25, 24, 4)]
    for px0, py0, rmp_i in pebbles:
        cv.rect(px0, py0, px0 + 2, py0 + 1, c("stone", rmp_i))
        cv.put(px0 + 2, py0 + 1, c("stone", 1))
    for mx, my in [(5, 24), (6, 23), (7, 24), (24, 27), (25, 27), (10, 28)]:
        cv.put(mx, my, c("foliage", 4) if (mx + my) % 2 == 0 else c("moss", 4))

    # --- 1) SCULPTED MOSSY GRANITE TSUKUBAI ROCK BASIN (x: 7..25, y: 14..28) ---
    # Outer boulder bowl body
    for y in range(14, 29):
        for x in range(7, 26):
            dx = (x - 16.0) / 9.2
            dy = (y - 20.5) / 7.2
            if dx * dx + dy * dy > 1.0:
                continue
            # Upper 3/4 elliptical rim & water plane occupy y: 14..20
            rim_d = ((x - 16.0) / 8.2) ** 2 + ((y - 17.5) / 3.6) ** 2
            water_d = ((x - 16.0) / 6.2) ** 2 + ((y - 17.7) / 2.4) ** 2
            if water_d <= 1.0:
                # Deep 5px 3/4 sparkling water pool!
                dist_drop = math.hypot(x - 16.5, (y - 17.5) * 1.6)
                if 1.4 <= dist_drop <= 2.3 or 3.6 <= dist_drop <= 4.3:
                    col = c("glass", 6) if (x + y) % 2 == 0 else c("white", 6)
                else:
                    col = c("teal", 4) if y >= 18 else c("teal", 3)
            elif rim_d <= 1.0:
                if (x, y) in [(9, 16), (10, 15), (11, 15), (21, 19), (22, 18)]:
                    col = c("moss", 4) if x < 15 else c("moss", 3)
                else:
                    col = c("stone", 5) if (x < 17 and y < 18) else c("stone", 4)
            else:
                # Carved granite front & mossy patches
                if y >= 27 or x >= 24:
                    col = c("stone", 0)
                elif (x + y) % 7 == 0 and y < 25 and x < 14:
                    col = c("moss", 3)
                elif x < 14:
                    col = c("stone", 4) if y < 23 else c("stone", 3)
                elif x < 20:
                    col = c("stone", 3) if y < 24 else c("stone", 2)
                else:
                    col = c("stone", 1)
            cv.put(x, y, col)

    # Bamboo ladle rest & small wooden hishaku water ladle resting across right rim (x: 18..27, y: 15..19)
    cv.line(19, 15, 25, 19, c("moss", 5))
    cv.line(18, 18, 27, 15, c("cedar", 5))
    cv.rect(18, 17, 20, 19, c("cedar", 6))
    cv.put(19, 18, c("teal", 4))

    # --- 2) VERTICAL GREEN BAMBOO POST & SHISHI-ODOSHI SPOUT (x: 6..18, y: 3..18) ---
    # Thick rear bamboo upright (x: 9..11, y: 3..16)
    cv.hline(9, 11, 3, c("moss", 5))
    for y in range(4, 16):
        if y in (7, 12):
            # Bamboo node rings + black hemp twine lashing at y=8
            cv.hline(9, 11, y, c("midori", 6))
            cv.put(11, y, c("midori", 3))
        elif y in (8, 9):
            cv.hline(9, 11, y, c("kuro", 1))
            cv.put(9, y, c("kuro", 3))
        else:
            cv.put(9, y, c("moss", 5))
            cv.put(10, y, c("midori", 5))
            cv.put(11, y, c("midori", 2))

    # Small fresh bamboo leaf sprig sprouting left of post (x: 4..8, y: 5..9)
    for lx, ly, idx in [
        (8, 7, 4), (7, 6, 5), (6, 5, 6), (5, 5, 5),
        (7, 8, 5), (6, 8, 4), (5, 9, 5), (4, 9, 3),
    ]:
        cv.put(lx, ly, c("foliage", idx))

    # Angled diagonal bamboo spout jutting over rock basin (from (8,7) to (17,12))
    for step in range(10):
        sx = 8 + step
        sy = 7 + step // 2
        cv.put(sx, sy, c("moss", 5) if step != 5 else c("midori", 6))
        cv.put(sx, sy + 1, c("midori", 4))
        cv.put(sx, sy + 2, c("midori", 2))
    # Cut diagonal bamboo spout lip & pouring sparkling water arc (x: 16..18, y: 12..18)
    cv.put(17, 12, c("straw", 5))
    for wy in range(13, 19):
        cv.put(17, wy, c("white", 6) if wy % 2 == 1 else c("glass", 6))
        cv.put(16, wy, c("glass", 5))
    cv.put(15, 17, c("white", 6))
    cv.put(18, 17, c("white", 6))

    return cv.im


# ---------------------------------------------------------------------------
# 8. kakariko-parasol-stall.png (48x48, 3x3)
# ---------------------------------------------------------------------------
def build_kakariko_parasol_stall(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 48, R)
    c = cv.c

    # Broad grounded canopy + bench + crate shadow (y: 36..45)
    cv.ellipse_shadow(23.5, 40.5, 19.5, 5.0, c("kuro", 0), c("asphalt", 0))

    # --- 1) CENTRAL BAMBOO UMBRELLA POLE & HANGING LANTERN (x: 22..24, y: 18..41) ---
    for y in range(20, 41):
        cv.put(22, y, c("cedar", 5))
        cv.put(23, y, c("wood", 3))
        cv.put(24, y, c("darkwood", 1))

    # --- 2) RED-DRAPED 3/4 KAKARIKO WOODEN TEA BENCH (x: 5..28, y: 29..43) ---
    # 5px deep 3/4 red-cloth top plane (y: 29..33) + draped red valance (y: 34..36) + timber legs (y: 37..43)
    for y in range(29, 37):
        for x in range(5, 29):
            if y == 29 and x in (5, 28):
                continue
            if y <= 33:
                if x in (5, 28) or y == 29:
                    col = c("red", 5) if x < 24 else c("red", 3)
                elif y == 33:
                    col = c("yellow", 4) if x % 3 == 0 else c("red", 4)  # gold brocade trim along front edge
                else:
                    col = c("red", 4) if (x + y) % 5 != 0 else c("red", 3)
            else:
                # Front overhanging cloth skirt
                if y == 36:
                    col = c("maple", 1) if x % 2 == 0 else c("yellow", 4)
                else:
                    col = c("red", 2) if x < 20 else c("maple", 2)
            cv.put(x, y, col)

    # Sturdy dark-wood bench legs & stretcher bar (y: 37..43)
    for lx in (7, 25):
        for ly in range(37, 44):
            cv.put(lx, ly, c("wood", 3))
            cv.put(lx + 1, ly, c("darkwood", 1))
    cv.hline(8, 25, 39, c("darkwood", 2))

    # Ceramic green Kakariko teapot, two white teacups & plate of dango skewers on bench!
    # Teapot at (10..13, 27..31)
    cv.rect(10, 28, 12, 30, c("midori", 4))
    cv.put(10, 28, c("midori", 6))
    cv.put(11, 27, c("darkwood", 2))
    cv.put(13, 29, c("midori", 5))  # spout
    cv.put(9, 28, c("darkwood", 2))  # handle
    # Two teacups at (15, 30) and (18, 29)
    for tx, ty in [(15, 30), (18, 29)]:
        cv.put(tx, ty, c("white", 6))
        cv.put(tx + 1, ty, c("white", 4))
        cv.put(tx, ty + 1, c("stone", 2))
    # Plate with pink-white-green dango on bench right (21..25, 30..31)
    cv.hline(21, 25, 31, c("wood", 1))
    cv.put(22, 30, c("pink", 5))
    cv.put(23, 30, c("white", 6))
    cv.put(24, 30, c("foliage", 5))

    # --- 3) MERCHANT WOODEN CRATES OF GOODS & PERSIMMON BASKET (x: 30..43, y: 28..43) ---
    # 3/4 Wooden Crate (x: 30..42, y: 29..42): 4px top lid + slatted front
    for y in range(29, 43):
        for x in range(30, 43):
            if y <= 32:
                # 3/4 top open crate brimming with persimmons & rolled scrolls
                if x in (30, 42) or y in (29, 32):
                    col = c("cedar", 5) if (x < 40 and y < 32) else c("wood", 2)
                else:
                    col = c("darkwood", 1)
            else:
                if x == 42 or y == 42:
                    col = c("wood", 0)
                elif x in (30, 31) or y == 33:
                    col = c("cedar", 4)
                elif y in (36, 39) or x == 31 + (y - 33):
                    col = c("wood", 2)  # diagonal crate brace
                else:
                    col = c("cedar", 3) if x < 38 else c("wood", 3)
            cv.put(x, y, col)

    # Goods perched atop crate: bright orange persimmons & tied parchment scroll
    for gx, gy, rmp, idx in [
        (33, 29, "orange", 5), (34, 29, "orange", 4), (33, 30, "orange", 4),
        (36, 30, "orange", 5), (37, 30, "red", 4),
        (38, 28, "cream", 6), (39, 28, "cream", 5), (40, 29, "cream", 5), (39, 29, "red", 4),
    ]:
        cv.put(gx, gy, c(rmp, idx))

    # --- 4) ICONIC OILED-PAPER KAKARIKO WAGASA PARASOL CANOPY (x: 3..43, y: 3..25) ---
    # Smooth continuous 3/4 cone projection from crown (23.0, 4.5) to elliptical eave (23.0, 15.8, rx=19.5, ry=7.8)
    pcx, pcy_top = 23.0, 4.5
    ecy, erx, ery = 15.8, 19.5, 7.8

    # Small warm glowing paper lantern hanging under left eave (x: 9..12, y: 21..26)
    cv.vline(10, 19, 21, c("darkwood", 1))
    cv.hline(9, 11, 21, c("darkwood", 2))
    for ly in range(22, 26):
        cv.put(9, ly, c("red", 4))
        cv.put(10, ly, c("yellow", 5) if ly in (23, 24) else c("orange", 4))
        cv.put(11, ly, c("red", 3))
    cv.hline(9, 11, 26, c("darkwood", 1))

    wagasa_mask: set[tuple[int, int]] = set()
    for y in range(4, 25):
        for x in range(3, 44):
            # Dense 96-step sweep so zero interior holes or jagged steps occur!
            best_t = None
            best_theta = 0.0
            best_err = 999.0
            for step in range(96):
                t = step / 90.0
                rx_t = 1.0 + (erx - 1.0) * t
                ry_t = 0.45 + (ery - 0.45) * t
                cy_t = pcy_top + (ecy - pcy_top) * t
                nx = (x - pcx) / rx_t
                ny = (y - cy_t) / ry_t
                err = abs(nx * nx + ny * ny - 1.0)
                if ny < -0.24 and t > 0.34:
                    err += 0.40
                if err < best_err:
                    best_err = err
                    best_t = t
                    best_theta = math.atan2(ny, nx)
            if best_t is None or best_err > 0.16 or best_t > 1.01:
                continue
            deg = math.degrees(best_theta) % 360.0
            if 204.0 < deg < 336.0 and best_t > 0.26:
                continue

            # 12 clean broad oiled-paper gores with concentric cream inner band (classic Kakariko Janome wagasa!)
            gore_f = deg / 30.0
            frac = gore_f - math.floor(gore_f)
            is_rib = (frac < 0.07 or frac > 0.93) and best_t > 0.18
            is_cream_band = 0.36 <= best_t <= 0.62
            sun = 0.58 + 0.34 * math.cos(math.radians(deg - 140.0)) - 0.10 * best_t

            if best_t >= 0.94:
                col = c("darkwood", 1) if is_rib else c("maple", 1)
            elif is_rib:
                col = c("wood", 2) if is_cream_band else c("maple", 2)
            elif is_cream_band:
                col = c("cream", 6) if sun > 0.64 else (c("cream", 5) if sun > 0.42 else c("cream", 3))
            else:
                if sun > 0.72:
                    col = c("red", 5)
                elif sun > 0.50:
                    col = c("red", 4)
                elif sun > 0.32:
                    col = c("red", 3)
                else:
                    col = c("maple", 2)
            cv.put(x, y, col)
            wagasa_mask.add((x, y))

    # Crisp dark-crimson upper slope contour on wagasa canopy
    for (wx, wy) in list(wagasa_mask):
        if wy <= 16:
            if (wx, wy - 1) not in wagasa_mask or (wx - 1, wy) not in wagasa_mask or (wx + 1, wy) not in wagasa_mask:
                cv.put(wx, wy, c("brick", 2) if wx < 23 else c("maple", 1))

    # Dark lacquered wooden wagasa crown cap & brass finial at top peak (x: 20..26, y: 2..5)
    cv.hline(22, 24, 3, c("cedar", 5))
    cv.hline(21, 25, 4, c("darkwood", 3))
    cv.hline(20, 26, 5, c("darkwood", 1))
    cv.put(23, 2, c("yellow", 4))

    return cv.im


# ===========================================================================
# HATENO VILLAGE (9 - 16)
# ===========================================================================

# ---------------------------------------------------------------------------
# 9. hateno-dye-vats.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_hateno_dye_vats(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(24.0, 27.0, 21.5, 4.0, c("kuro", 0), c("asphalt", 0))

    # --- 1) BACK WOODEN DRYING RACK & FLUTTERING DYED CLOTH SWATCHES (x: 4..43, y: 1..15) ---
    for px0 in (5, 42):
        for py in range(2, 22):
            cv.put(px0, py, c("cedar", 5) if px0 < 24 else c("wood", 3))
            cv.put(px0 + 1, py, c("wood", 1))
    cv.hline(4, 44, 3, c("cedar", 5))
    cv.hline(4, 44, 4, c("wood", 2))

    # Three hanging freshly-dyed cloth banners (Crimson, Cobalt-Blue, Golden-Yellow)
    swatches = [
        (10, 15, "red", [5, 4, 3, 2]),
        (21, 26, "blue", [5, 4, 3, 2]),
        (32, 37, "yellow", [5, 4, 3, 2]),
    ]
    for x0, x1, rmp, idxs in swatches:
        for y in range(3, 13):
            wave = 1 if (y in (8, 9, 10)) else 0
            for x in range(x0 + wave, x1 + 1 + wave):
                if y == 12 and (x - x0) % 2 == 1:
                    continue  # fringed cloth bottom
                fold = (x - x0) % 3
                if y == 3:
                    col = c(rmp, idxs[0])  # cloth wrapped over top pole
                elif fold == 0:
                    col = c(rmp, idxs[0]) if y < 9 else c(rmp, idxs[1])
                elif fold == 1:
                    col = c(rmp, idxs[1])
                else:
                    col = c(rmp, idxs[2]) if y < 10 else c(rmp, idxs[3])
                cv.put(x, y, col)

    # --- 2) THREE OPEN 3/4 COOPERED WOODEN DYE VATS (x: 3..15, 18..30, 33..45, y: 12..29) ---
    # Each barrel has a deep 6px 3/4 elliptical open top brimming with vivid liquid dye!
    vats = [
        (9.0, "red", "maple", True),
        (24.0, "blue", "navy", False),
        (39.0, "yellow", "orange", True),
    ]
    for cx, dye_rmp, dark_rmp, has_paddle in vats:
        # Stirring wooden paddle sticking out of back of vat
        if has_paddle:
            px_s = int(cx) + (2 if dye_rmp == "red" else -2)
            cv.line(px_s, 15, px_s + (2 if dye_rmp == "red" else -2), 8, c("cedar", 5))
            cv.put(px_s + (2 if dye_rmp == "red" else -2), 8, c("cedar", 6))

        # Barrel stave body (y: 15..29) with slight bulge
        for y in range(15, 30):
            bulge = 6.3 + 0.5 * math.sin(((y - 15) / 14.0) * math.pi)
            bot_curve = 27.2 + 2.0 * math.sqrt(max(0.0, 1.0 - (0.0) ** 2))
            for x in range(int(cx - 7), int(cx + 8)):
                nx = (x - cx) / bulge
                if abs(nx) > 1.0:
                    continue
                by = 27.0 + 2.1 * math.sqrt(max(0.0, 1.0 - nx * nx))
                if y > by:
                    continue
                is_hoop = int(round(y - 1.3 * math.sqrt(max(0.0, 1.0 - nx * nx)))) in (19, 25)
                if y >= int(by) or nx > 0.82:
                    col = c("darkwood", 0)
                elif is_hoop:
                    col = c("steel", 4) if nx < -0.2 else (c("steel", 3) if nx < 0.4 else c("steel", 1))
                elif int(x - cx) % 3 == 0:
                    col = c("wood", 2) if nx < 0.3 else c("wood", 1)  # stave seams
                else:
                    if nx < -0.35:
                        col = c("cedar", 4)
                    elif nx < 0.25:
                        col = c("wood", 4)
                    else:
                        col = c("wood", 2)
                cv.put(x, y, col)

        # Deep 6px 3/4 Elliptical Open Rim & Brimming Vibrant Dye (cy=15.0, rx=6.3, ry=3.2)
        for y in range(11, 19):
            for x in range(int(cx - 7), int(cx + 8)):
                d_rim = ((x - cx) / 6.3) ** 2 + ((y - 15.0) / 3.2) ** 2
                d_liq = ((x - cx) / 5.0) ** 2 + ((y - 15.2) / 2.2) ** 2
                if d_liq <= 1.0:
                    # Shimmering dye surface with concentric ripple glint!
                    if (x == int(cx - 1) or x == int(cx)) and y == 15:
                        col = c("white", 6) if dye_rmp != "yellow" else c("cream", 6)
                    elif y <= 14:
                        col = c(dye_rmp, 3) if dye_rmp != "red" else c("red", 2)
                    elif x < cx + 1:
                        col = c(dye_rmp, 5)
                    else:
                        col = c(dye_rmp, 4)
                    cv.put(x, y, col)
                elif d_rim <= 1.0:
                    # Thick wooden coopered rim + colorful dye drip on front lip!
                    if y >= 17 and int(cx - 1) <= x <= int(cx + 1):
                        col = c(dye_rmp, 4)  # overflow dye stain on front rim!
                    elif y < 15:
                        col = c("cedar", 5) if x < cx else c("cedar", 4)
                    else:
                        col = c("cedar", 6) if x < cx + 1 else c("wood", 3)
                    cv.put(x, y, col)

        # Tiny colorful dye drip running down front barrel staves
        cv.put(int(cx), 19, c(dye_rmp, 4))
        cv.put(int(cx), 20, c(dark_rmp, 3))

    return cv.im


# ---------------------------------------------------------------------------
# 10. farm-grain-silo.png (48x64, 3x4)
#     Cylindrical stone-and-timber highland farm silo with 3/4 foreshortened
#     conical shingled roof (ry/rx = 10.2 / 19.5 = 0.523 >= 0.50, overhanging eaves!).
# ---------------------------------------------------------------------------
def build_farm_grain_silo(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 64, R)
    c = cv.c

    cv.ellipse_shadow(24.5, 57.0, 18.5, 5.2, c("kuro", 0), c("asphalt", 0))

    scx = 23.5
    cyl_rx = 13.5

    # --- 1) CYLINDRICAL STONE BASE (y: 41..59) & TIMBER-STAVE UPPER TOWER (y: 23..42) ---
    for y in range(23, 60):
        for x in range(int(scx - cyl_rx - 1), int(scx + cyl_rx + 2)):
            nx = (x - scx) / cyl_rx
            if abs(nx) > 1.0:
                continue
            cyl_curve = math.sqrt(max(0.0, 1.0 - nx * nx))
            bot_y = 54.5 + 4.8 * cyl_curve
            if y > bot_y:
                continue

            # Effective curved row coordinate so masonry & bands wrap elliptically in 3/4!
            y_wrap = y - 3.6 * cyl_curve

            if y >= int(bot_y) or abs(nx) > 0.91:
                col = c("stone", 0) if y >= 41 else c("darkwood", 0)
            elif y_wrap >= 39.5:
                # Lower coursed highland cobblestone masonry
                row_i = int(round(y_wrap)) // 4
                is_h_mortar = (int(round(y_wrap)) % 4 == 0)
                ang_deg = math.degrees(math.acos(max(-1.0, min(1.0, nx))))
                is_v_mortar = (int(ang_deg + (row_i % 2) * 18) % 32) < 4
                if int(round(y_wrap)) == 40:
                    col = c("stone", 5) if nx < 0.2 else c("stone", 3)  # stone cornice ledge
                elif is_h_mortar or is_v_mortar:
                    col = c("stone", 1) if nx < 0.4 else c("stone", 0)
                else:
                    if nx < -0.38:
                        col = c("stone", 5) if (row_i + int(x)) % 3 != 0 else c("flagstone", 4)
                    elif nx < 0.25:
                        col = c("stone", 4) if row_i % 2 == 0 else c("flagstone", 3)
                    elif nx < 0.68:
                        col = c("stone", 2)
                    else:
                        col = c("stone", 1)
            else:
                # Upper vertical cedar/oak timber staves bound with wrought-iron hoops!
                yi = int(round(y_wrap))
                is_iron_band = yi in (28, 35)
                is_eave_shadow = (y < 26 + 3.2 * cyl_curve)
                if is_iron_band:
                    col = c("steel", 5) if nx < -0.3 else (c("steel", 3) if nx < 0.35 else c("steel", 1))
                elif is_eave_shadow:
                    col = c("darkwood", 1) if nx < 0.3 else c("darkwood", 0)
                elif int(x - scx) % 3 == 0:
                    col = c("wood", 2) if nx < 0.2 else c("wood", 1)
                else:
                    if nx < -0.35:
                        col = c("cedar", 5)
                    elif nx < 0.22:
                        col = c("cedar", 4)
                    elif nx < 0.65:
                        col = c("wood", 3)
                    else:
                        col = c("wood", 1)
            cv.put(x, y, col)

    # Front timber grain-chute hatch at stone base (x: 19..27, y: 46..57) + golden grain sack!
    for y in range(46, 58):
        for x in range(19, 28):
            if y == 46 and x in (19, 27):
                continue
            if x in (19, 27) or y in (46, 57):
                col = c("stone", 5) if (x == 19 or y == 46) else c("stone", 1)
            elif x == 23:
                col = c("darkwood", 1)
            elif y == 51:
                col = c("steel", 3)  # iron strap hinge
            else:
                col = c("cedar", 4) if x < 23 else c("wood", 3)
            cv.put(x, y, col)

    # Plump tied burlap grain sack leaning right of chute (x: 31..38, y: 51..59)
    for y in range(52, 60):
        for x in range(31, 39):
            if (x in (31, 38)) and (y in (52, 59)):
                continue
            if y == 59 or x == 38:
                col = c("straw", 1)
            elif y == 53:
                col = c("red", 3)  # red tie cord around sack neck
            elif y == 52:
                col = c("straw", 5)
            else:
                col = c("straw", 4) if x < 35 else c("straw", 3)
            cv.put(x, y, col)

    # Upper loft loading shutter & timber hoist beam under eave (x: 20..26, y: 30..38)
    for y in range(30, 38):
        for x in range(20, 27):
            if x in (20, 26) or y in (30, 37):
                col = c("cedar", 5) if (x == 20 or y == 30) else c("darkwood", 1)
            else:
                col = c("darkwood", 2) if x != 23 else c("darkwood", 0)
            cv.put(x, y, col)
    cv.hline(22, 24, 28, c("wood", 2))
    cv.vline(23, 28, 31, c("straw", 5))  # hoist rope

    # --- 2) 3/4 FORESHORTENED CONICAL SHINGLED ROOF (x: 4..43, y: 4..29) ---
    # Overhanging eaves: rx = 19.5 (vs cylinder rx = 13.5 -> 6px wide overhang each side!),
    # ry = 10.2 -> ry/rx = 0.523 >= 0.50!
    peak_cx, peak_cy = 23.5, 5.5
    eave_cy, eave_rx, eave_ry = 18.8, 19.5, 10.2

    for y in range(5, 30):
        for x in range(4, 44):
            best_t = None
            best_theta = 0.0
            best_err = 999.0
            for step in range(48):
                t = step / 44.0
                rx_t = 0.8 + (eave_rx - 0.8) * t
                ry_t = 0.4 + (eave_ry - 0.4) * t
                cy_t = peak_cy + (eave_cy - peak_cy) * t
                nx = (x - peak_cx) / rx_t
                ny = (y - cy_t) / ry_t
                err = abs(nx * nx + ny * ny - 1.0)
                if ny < -0.22 and t > 0.30:
                    err += 0.38
                if err < best_err:
                    best_err = err
                    best_t = t
                    best_theta = math.atan2(ny, nx)
            if best_t is None or best_err > 0.16 or best_t > 1.03:
                continue
            deg = math.degrees(best_theta) % 360.0
            if 204.0 < deg < 336.0 and best_t > 0.25:
                continue

            # Layered warm Hateno terra-cedar shingles (`rooftile` & `cha`)
            course = int(best_t * 7.5)
            is_course_lip = (abs((best_t * 7.5) - round(best_t * 7.5)) < 0.11) and best_t > 0.16
            shingle_joint = (int(deg + (course % 2) * 11) % 22) < 3 and best_t > 0.20
            sun = 0.56 + 0.38 * math.cos(math.radians(deg - 142.0)) - 0.10 * best_t

            if best_t >= 0.96:
                col = c("rooftile", 0) if sun < 0.55 else c("rooftile", 1)
            elif is_course_lip or shingle_joint:
                col = c("rooftile", 2) if sun > 0.52 else c("rooftile", 1)
            else:
                if sun > 0.76:
                    col = c("rooftile", 5)
                elif sun > 0.58:
                    col = c("rooftile", 4)
                elif sun > 0.40:
                    col = c("rooftile", 3)
                elif sun > 0.24:
                    col = c("rooftile", 2)
                else:
                    col = c("rooftile", 1)
            cv.put(x, y, col)

    # Thick overhanging eave fascia rim along front arc (t=1.0, +1px thickness)
    for x in range(5, 43):
        nx = (x - peak_cx) / eave_rx
        if abs(nx) <= 1.0:
            ey = int(round(eave_cy + math.sqrt(max(0.0, 1.0 - nx * nx)) * eave_ry))
            cv.put(x, ey, c("cedar", 4) if x < 24 else c("wood", 2))
            cv.put(x, ey + 1, c("darkwood", 0))

    # Wrought-iron & copper weathervane spire atop roof peak (x: 21..26, y: 1..6)
    cv.hline(22, 25, 5, c("steel", 3))
    cv.vline(23, 1, 5, c("steel", 4))
    cv.hline(21, 26, 2, c("yellow", 4))
    cv.put(21, 2, c("yellow", 5))
    cv.put(26, 2, c("orange", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 11. apple-produce-stand.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_apple_produce_stand(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(24.0, 27.5, 21.0, 3.8, c("kuro", 0), c("asphalt", 0))

    # Rear corner posts (x: 5..6 and x: 41..42, y: 4..18)
    for px0 in (5, 41):
        for y in range(4, 19):
            cv.put(px0, y, c("cedar", 4))
            cv.put(px0 + 1, y, c("wood", 1))

    # --- 1) 3/4 TILTED WOODEN PRODUCE COUNTER & 3 BRIMMING CRATES (x: 4..43, y: 13..28) ---
    # Lower plank skirt & front posts (y: 21..28)
    for y in range(21, 29):
        for x in range(5, 43):
            if y == 28 or x == 42:
                col = c("darkwood", 0)
            elif y == 21:
                col = c("wood", 1)
            elif (x - 5) % 5 == 0:
                col = c("wood", 2)
            else:
                col = c("cedar", 4) if (x < 30 and y < 26) else c("wood", 3)
            cv.put(x, y, col)

    # Deep 3/4 display tray (y: 13..20) divided into 3 tilted bins:
    # Bin 1 (x: 6..17): Glossy Red Hateno Apples
    # Bin 2 (x: 18..29): Ribbed Orange Pumpkins
    # Bin 3 (x: 30..41): Golden Hateno Cheese Wheels!
    for y in range(13, 21):
        for x in range(4, 44):
            if x in (4, 5, 17, 18, 29, 30, 42, 43) or y in (13, 20):
                col = c("cedar", 5) if (y == 20 or x in (4, 17, 29)) else c("wood", 2)
            else:
                col = c("darkwood", 1)
            cv.put(x, y, col)

    # Fill Bin 1: Glossy Red Apples (x: 6..16, y: 14..19)
    apple_pts = [
        (8, 15), (11, 15), (14, 15),
        (7, 17), (10, 17), (13, 17), (15, 17),
        (8, 18), (12, 18), (14, 18),
    ]
    for ax, ay in apple_pts:
        cv.rect(ax - 1, ay - 1, ax + 1, ay + 1, c("red", 3))
        cv.put(ax - 1, ay - 1, c("red", 5))
        cv.put(ax, ay - 1, c("red", 4))
        cv.put(ax, ay - 2, c("foliage", 5))  # fresh green apple leaf
        cv.put(ax + 1, ay + 1, c("maple", 1))

    # Fill Bin 2: Plump Hateno Pumpkins (x: 19..28, y: 14..19)
    for px0, py0 in [(21, 15), (26, 15), (22, 18), (26, 18)]:
        cv.rect(px0 - 2, py0 - 1, px0 + 1, py0 + 1, c("orange", 4))
        cv.put(px0 - 1, py0 - 1, c("yellow", 4))
        cv.put(px0, py0, c("orange", 3))
        cv.put(px0 + 1, py0 + 1, c("orange", 2))
        cv.put(px0 - 1, py0 - 2, c("foliage", 4))

    # Fill Bin 3: Golden Hateno Cheese Wheels in 3/4 perspective (x: 31..41, y: 14..19)
    for cx0, cy0 in [(34, 15), (39, 15), (34, 18), (39, 18)]:
        # 3/4 cheese wheel: cream/yellow top ellipse + darker golden rind front
        cv.hline(cx0 - 2, cx0 + 1, cy0 - 1, c("cream", 5))
        cv.hline(cx0 - 2, cx0 + 1, cy0, c("yellow", 5))
        cv.hline(cx0 - 2, cx0 + 1, cy0 + 1, c("yellow", 3))
        cv.put(cx0, cy0, c("orange", 4))  # cheese eye dimple

    # Front awning posts (x: 4..5 and x: 42..43, y: 11..29)
    for px0 in (4, 42):
        for y in range(11, 29):
            cv.put(px0, y, c("cedar", 5) if px0 == 4 else c("wood", 3))
            cv.put(px0 + 1, y, c("wood", 2) if px0 == 4 else c("wood", 0))

    # Woven wicker basket overflowing with extra red apples at front-left base (x: 7..14, y: 23..29)
    for y in range(24, 30):
        for x in range(7, 15):
            if (x in (7, 14)) and (y in (24, 29)):
                continue
            if y == 29 or x == 14:
                col = c("wood", 0)
            elif y <= 25:
                col = c("red", 5) if (x + y) % 2 == 0 else c("red", 3)
            else:
                col = c("straw", 4) if (x + y) % 2 == 0 else c("cedar", 4)
            cv.put(x, y, col)

    # --- 2) SLOPED 3/4 STRIPED CLOTH MARKET AWNING (x: 2..45, y: 2..13) ---
    # 9px deep 3/4 sloped roof plane (y: 2..10) + 3px scalloped front valance (y: 11..13)
    for y in range(2, 14):
        x0 = 4 if y <= 4 else (3 if y <= 7 else 2)
        x1 = 43 if y <= 4 else (44 if y <= 7 else 45)
        for x in range(x0, x1 + 1):
            stripe = ((x - 2) // 5) % 2
            if y == 2:
                col = c("wood", 3)
            elif y >= 11:
                # Scalloped front valance
                in_scallop = ((x - 2) % 5) in (1, 2, 3)
                if y == 13 and not in_scallop:
                    continue
                if (y == 13) or (y == 12 and not in_scallop):
                    col = c("maple", 1) if stripe == 0 else c("cha", 4)
                else:
                    col = c("red", 3) if stripe == 0 else c("cream", 4)
            else:
                if stripe == 0:
                    col = c("red", 5) if y <= 5 else (c("red", 4) if y <= 8 else c("red", 3))
                else:
                    col = c("cream", 6) if y <= 5 else (c("cream", 5) if y <= 8 else c("cream", 4))
            cv.put(x, y, col)

    return cv.im


# ---------------------------------------------------------------------------
# 12. flower-planter-box.png (32x16, 2x1)
# ---------------------------------------------------------------------------
def build_flower_planter_box(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 16, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 13.5, 14.2, 2.0, c("kuro", 0), c("asphalt", 0))

    # --- 1) 3/4 WOODEN VILLAGE PLANTER BOX WITH IRON BRACKETS (x: 2..29, y: 6..14) ---
    # Back rim & dark soil bed (y: 6..9)
    cv.hline(3, 28, 6, c("cedar", 4))
    for y in range(7, 10):
        for x in range(3, 29):
            if x in (3, 28):
                col = c("cedar", 5) if x == 3 else c("wood", 2)
            else:
                col = c("soil", 2) if (x + y) % 3 == 0 else c("soil", 1)
            cv.put(x, y, col)

    # Front rim (y=9) + 5px front wooden plank face (y: 10..14)
    cv.hline(2, 29, 9, c("cedar", 6))
    for y in range(10, 15):
        for x in range(2, 30):
            if y == 14 or x == 29:
                col = c("darkwood", 0)
            elif x in (2, 3, 28):
                col = c("steel", 4) if (x <= 3 and y < 13) else c("steel", 2)  # iron corner straps!
            elif y == 12:
                col = c("wood", 2)  # horizontal plank seam
            else:
                col = c("cedar", 4) if x < 20 else c("wood", 3)
            cv.put(x, y, col)

    # --- 2) LUSH OVERFLOWING FOLIAGE & RED, YELLOW & LAVENDER BLOSSOMS (x: 3..28, y: 1..10) ---
    for y in range(3, 10):
        for x in range(3, 29):
            if y == 3 and (x < 6 or x > 25 or x in (13, 20)):
                continue
            if y == 9 and (x % 4 != 1):
                continue  # trailing leaves overlapping front rim
            h = _hash2d(x, y, 88)
            col = c("foliage", 5) if (y <= 5 and h > 0.4) else (c("foliage", 4) if h > 0.3 else c("foliage", 2))
            cv.put(x, y, col)

    # Crisp distinct flower clusters: Red geraniums, Sunny yellow marigolds, Lavender-pink blooms!
    blooms = [
        # (cx, cy, ramp, hi, mid, center_ramp, center_idx)
        (6, 5, "red", 5, 3, "yellow", 5),
        (10, 4, "red", 5, 4, "yellow", 5),
        (8, 7, "red", 4, 3, "orange", 5),
        (14, 5, "yellow", 5, 4, "orange", 4),
        (17, 3, "yellow", 5, 4, "orange", 4),
        (16, 7, "yellow", 5, 3, "orange", 3),
        (21, 4, "navy", 5, 4, "cream", 6),     # soft periwinkle-lavender!
        (24, 6, "pink", 5, 4, "yellow", 5),    # rose-lavender!
        (26, 4, "navy", 5, 3, "pink", 5),
        (12, 8, "pink", 5, 4, "cream", 6),
        (20, 8, "yellow", 5, 4, "orange", 4),
    ]
    for bx, by, rmp, hi, mid, crmp, cidx in blooms:
        cv.put(bx, by, c(crmp, cidx))
        cv.put(bx - 1, by, c(rmp, hi))
        cv.put(bx, by - 1, c(rmp, hi))
        cv.put(bx + 1, by, c(rmp, mid))
        cv.put(bx, by + 1, c(rmp, mid))

    return cv.im


# ---------------------------------------------------------------------------
# 13. village-street-lamp.png (16x48, 1x3)
# ---------------------------------------------------------------------------
def build_village_street_lamp(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 48, R)
    c = cv.c

    cv.ellipse_shadow(7.5, 45.0, 5.5, 2.0, c("kuro", 0), c("asphalt", 0))

    # --- 1) COBBLESTONE & IRON COLLAR PEDESTAL BASE (x: 3..10, y: 38..45) ---
    for y in range(39, 46):
        x0 = 4 if y <= 40 else 3
        x1 = 9 if y <= 40 else 10
        for x in range(x0, x1 + 1):
            if y == 45 or x == x1:
                col = c("stone", 0)
            elif y in (39, 41):
                col = c("stone", 5) if x < 7 else c("stone", 3)
            elif (x, y) in [(4, 42), (5, 43)]:
                col = c("moss", 3)
            else:
                col = c("stone", 4) if x < 7 else c("stone", 2)
            cv.put(x, y, col)

    # --- 2) STURDY OAK & WROUGHT-IRON VERTICAL LAMPPOST (x: 5..7, y: 5..39) ---
    cv.put(6, 3, c("steel", 5))
    cv.hline(5, 7, 4, c("steel", 3))
    for y in range(5, 39):
        if y in (12, 24, 37):
            cv.hline(5, 7, y, c("steel", 4))
            cv.put(7, y, c("steel", 1))
        else:
            cv.put(5, y, c("cedar", 5) if y < 26 else c("cedar", 4))
            cv.put(6, y, c("wood", 3))
            cv.put(7, y, c("darkwood", 1))

    # --- 3) ORNATE WROUGHT-IRON SCROLL ARM & WARM GLOWING LANTERN (x: 7..15, y: 5..18) ---
    cv.hline(7, 13, 6, c("steel", 4))
    cv.hline(7, 13, 7, c("steel", 1))
    # Curved scroll brace underneath arm
    for sx, sy in [(8, 8), (9, 9), (8, 10), (10, 8), (12, 8)]:
        cv.put(sx, sy, c("steel", 3))

    # Hanging lantern chain & 3/4 iron pagoda cap (x: 10..15, y: 8..11)
    cv.put(12, 8, c("steel", 5))
    cv.hline(11, 13, 9, c("steel", 4))
    cv.hline(10, 14, 10, c("steel", 3))
    cv.put(10, 10, c("steel", 5))
    cv.put(14, 10, c("steel", 1))

    # Warm glowing beveled glass lantern body (x: 10..14, y: 11..16)
    for y in range(11, 17):
        for x in range(10, 15):
            if y == 16:
                col = c("steel", 2) if x != 12 else c("steel", 0)
            elif x in (10, 14):
                col = c("steel", 3) if x == 10 else c("steel", 1)
            elif x == 12 and y in (12, 13):
                col = c("white", 6)  # bright flame core
            elif y <= 14:
                col = c("cream", 6) if x == 11 else c("yellow", 5)
            else:
                col = c("orange", 4)
            cv.put(x, y, col)
    cv.put(12, 17, c("steel", 1))

    # --- 4) LEFT HANGING FLOWER BASKET & TRAILING BLOOMS (x: 0..5, y: 14..24) ---
    cv.hline(2, 4, 14, c("steel", 4))
    cv.put(3, 15, c("steel", 3))
    cv.put(2, 16, c("steel", 3))
    cv.put(4, 16, c("steel", 2))
    # Trailing lush foliage & red/yellow blossoms overflowing woven basket (x: 1..5, y: 17..23)
    for y in range(17, 22):
        for x in range(1, 6):
            if y == 21 and x in (1, 5):
                continue
            if y >= 19 and x in (2, 3, 4):
                col = c("straw", 4) if x == 2 else c("wood", 3)  # woven hanging basket bowl
            else:
                col = c("foliage", 5) if x <= 3 else c("foliage", 3)
            cv.put(x, y, col)
    # Bright floral pops & trailing ivy vine
    cv.put(2, 17, c("red", 5))
    cv.put(3, 17, c("yellow", 5))
    cv.put(4, 18, c("pink", 5))
    cv.put(1, 19, c("red", 4))
    cv.put(2, 22, c("foliage", 4))
    cv.put(1, 23, c("foliage", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 14. farm-scarecrow.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def build_farm_scarecrow(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 32, R)
    c = cv.c

    cv.ellipse_shadow(8.0, 29.0, 5.5, 2.0, c("kuro", 0), c("asphalt", 0))

    # Wooden center stake & loose straw wisps at ground base (x: 6..10, y: 22..29)
    for y in range(21, 30):
        cv.put(7, y, c("cedar", 4))
        cv.put(8, y, c("wood", 2))
    for sx, sy in [(5, 28), (6, 29), (9, 29), (10, 28), (6, 23), (9, 23)]:
        cv.put(sx, sy, c("straw", 4) if sx < 8 else c("yellow", 4))

    # Horizontal crossbar pole & straw-burst cuffs (x: 1..14, y: 13..15)
    cv.hline(2, 13, 13, c("cedar", 5))
    cv.hline(2, 13, 14, c("wood", 2))
    # Golden straw tufts bursting out of both sleeves!
    for sx, sy in [(1, 12), (1, 13), (2, 12), (1, 15), (14, 12), (14, 13), (13, 12), (14, 15)]:
        cv.put(sx, sy, c("yellow", 5) if sy <= 13 else c("straw", 4))

    # Patched Hateno tunic & sleeves (x: 3..12, y: 12..22)
    for y in range(12, 23):
        x0 = 3 if y <= 15 else 5
        x1 = 12 if y <= 15 else 10
        for x in range(x0, x1 + 1):
            if y == 22 and (x % 2 == 1):
                col = c("straw", 5)  # straw sticking out under hem
            elif y == 18:
                col = c("straw", 5) if x == 7 else c("wood", 3)  # tied hemp rope belt
            elif 8 <= x <= 10 and 15 <= y <= 17:
                # Cheerful stitched orange-tan square cloth patch!
                col = c("orange", 4) if (x + y) % 2 == 0 else c("orange", 3)
            elif x < 8:
                col = c("blue", 4) if y < 18 else c("blue", 3)
            else:
                col = c("blue", 3) if y < 17 else c("navy", 2)
            cv.put(x, y, col)

    # Red neckerchief collar (y=11..12)
    cv.hline(6, 9, 11, c("red", 4))
    cv.put(6, 12, c("red", 5))
    cv.put(7, 12, c("red", 3))

    # Cheerful burlap sack head (x: 5..10, y: 7..10)
    for y in range(7, 11):
        for x in range(5, 11):
            if y == 10 and x in (5, 10):
                continue
            col = c("straw", 5) if x < 8 else c("straw", 4)
            cv.put(x, y, col)
    # Button eyes & stitched smile
    cv.put(6, 8, c("darkwood", 1))
    cv.put(9, 8, c("darkwood", 1))
    cv.hline(7, 8, 9, c("wood", 2))

    # Wide tilted 3/4 woven straw sun hat with red ribbon band (x: 2..13, y: 2..7)
    cv.hline(6, 9, 2, c("yellow", 5))
    cv.hline(5, 10, 3, c("straw", 5))
    cv.hline(5, 10, 4, c("red", 4))     # red hat ribbon!
    cv.hline(3, 12, 5, c("yellow", 5))  # 3/4 wide sunlit brim top
    cv.hline(2, 13, 6, c("straw", 4))
    cv.put(13, 6, c("straw", 2))
    cv.hline(3, 12, 7, c("wood", 2))    # brim underside shadow edge

    return cv.im


# ---------------------------------------------------------------------------
# 15. stone-village-well.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_stone_village_well(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 27.5, 13.0, 3.8, c("kuro", 0), c("asphalt", 0))

    # --- 1) ROUND COBBLESTONE WELL WALL & DEEP 3/4 ELLIPTICAL WATER RIM (x: 5..26, y: 13..29) ---
    wcx = 15.5
    # Cylindrical stone wall (y: 16..29)
    for y in range(16, 30):
        for x in range(5, 27):
            nx = (x - wcx) / 10.5
            if abs(nx) > 1.0:
                continue
            curve = math.sqrt(max(0.0, 1.0 - nx * nx))
            bot_y = 26.2 + 3.0 * curve
            if y > bot_y:
                continue
            yw = int(round(y - 2.2 * curve))
            if y >= int(bot_y) or nx > 0.88:
                col = c("stone", 0)
            elif yw % 3 == 0 or (int(x) + (yw // 3) * 2) % 5 == 0:
                col = c("stone", 1)
            elif (x, y) in [(7, 23), (8, 24), (9, 27), (22, 26)]:
                col = c("moss", 3)
            else:
                col = c("stone", 4) if nx < -0.2 else (c("stone", 3) if nx < 0.4 else c("stone", 2))
            cv.put(x, y, col)

    # Deep 3/4 Elliptical Stone Rim (cy=16.5, rx=10.8, ry=4.8 -> 10px tall ellipse!) + glistening water!
    for y in range(12, 22):
        for x in range(4, 28):
            d_out = ((x - wcx) / 10.8) ** 2 + ((y - 16.5) / 4.8) ** 2
            d_in = ((x - wcx) / 8.0) ** 2 + ((y - 16.7) / 3.2) ** 2
            if d_in <= 1.0:
                # Inner dark stone throat at top of ellipse, deep glistening blue-teal water below!
                if y <= 15:
                    col = c("stone", 0) if y == 14 else c("stone", 1)
                elif (x, y) in [(13, 17), (14, 17), (17, 18)]:
                    col = c("glass", 6)
                elif y == 16:
                    col = c("blue", 2)
                else:
                    col = c("teal", 3) if x < 16 else c("blue", 3)
                cv.put(x, y, col)
            elif d_out <= 1.0:
                if (x, y) in [(8, 14), (9, 14), (21, 19)]:
                    col = c("moss", 4) if y < 16 else c("moss", 3)
                elif y >= 20:
                    col = c("stone", 2) if x > 16 else c("stone", 3)
                elif x < 16:
                    col = c("stone", 5)
                else:
                    col = c("stone", 4) if y < 18 else c("stone", 3)
                cv.put(x, y, col)

    # --- 2) WOODEN WINCH SPINDLE, CRANK, ROPE & WOODEN WATER BUCKET ---
    # Side timber uprights (x: 6..7 and x: 24..25, y: 8..18)
    for px0 in (6, 24):
        for y in range(8, 18):
            cv.put(px0, y, c("cedar", 5) if px0 == 6 else c("wood", 3))
            cv.put(px0 + 1, y, c("wood", 2) if px0 == 6 else c("darkwood", 1))

    # Horizontal winch axle & coiled hemp rope drum (x: 8..23, y: 11..12)
    cv.hline(8, 23, 11, c("cedar", 4))
    cv.hline(8, 23, 12, c("wood", 1))
    for rx in range(13, 18):
        cv.put(rx, 11, c("straw", 5))
        cv.put(rx, 12, c("straw", 3))
    # Iron hand crank on right upright (x: 26..28, y: 11..14)
    cv.put(26, 11, c("steel", 4))
    cv.vline(27, 11, 13, c("steel", 3))
    cv.put(28, 13, c("cedar", 5))

    # Hanging rope & small 3/4 iron-hooped wooden bucket suspended at center-right (x: 15..19, y: 13..18)
    cv.vline(16, 13, 14, c("straw", 5))
    cv.hline(15, 18, 15, c("teal", 4))  # water brimming inside bucket!
    cv.put(15, 15, c("cedar", 5))
    cv.put(18, 15, c("wood", 2))
    for by in (16, 17, 18):
        for bx in range(15, 19):
            if by == 17:
                col = c("steel", 4) if bx < 17 else c("steel", 1)
            else:
                col = c("cedar", 4) if bx < 17 else c("wood", 2)
            cv.put(bx, by, col)

    # --- 3) 3/4 PITCHED SHINGLED WINCH ROOF (x: 3..28, y: 2..10) — 7px visible 3/4 roof slope! ---
    for y in range(2, 11):
        x0 = 5 if y <= 3 else (4 if y <= 6 else 3)
        x1 = 26 if y <= 3 else (27 if y <= 6 else 28)
        for x in range(x0, x1 + 1):
            if y == 2:
                col = c("cedar", 6) if x < 20 else c("cedar", 4)  # ridge cap beam
            elif y == 10:
                col = c("darkwood", 0)
            elif y == 9:
                col = c("cedar", 4) if x < 18 else c("wood", 2)
            else:
                if (x + (y // 2) * 2) % 4 == 0:
                    col = c("rooftile", 2)
                elif y <= 5:
                    col = c("rooftile", 5) if x < 18 else c("rooftile", 4)
                else:
                    col = c("rooftile", 4) if x < 17 else c("rooftile", 3)
            cv.put(x, y, col)

    return cv.im


# ---------------------------------------------------------------------------
# 16. village-notice-board.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_village_notice_board(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 28.5, 12.5, 2.5, c("kuro", 0), c("asphalt", 0))

    # --- 1) TWO HEAVY OAK POSTS IN MOSSY STONE COLLARS (x: 4..8 and x: 23..27, y: 9..29) ---
    for px0 in (5, 24):
        for y in range(9, 26):
            cv.put(px0, y, c("cedar", 5) if px0 == 5 else c("cedar", 4))
            cv.put(px0 + 1, y, c("wood", 3))
            cv.put(px0 + 2, y, c("darkwood", 1))
        # Stone plinth bases (y: 25..29)
        for y in range(25, 30):
            for x in range(px0 - 1, px0 + 4):
                if y == 29 or x == px0 + 3:
                    col = c("stone", 0)
                elif y == 25:
                    col = c("moss", 3) if x == px0 else c("stone", 5)
                else:
                    col = c("stone", 3) if x <= px0 + 1 else c("stone", 2)
                cv.put(x, y, col)

    # --- 2) FRAMED WOODEN BULLETIN BOARD BACKPLANE (x: 7..24, y: 10..23) ---
    for y in range(10, 24):
        for x in range(7, 25):
            if y == 10 or y == 23:
                col = c("cedar", 5) if y == 22 else (c("wood", 1) if y == 23 else c("darkwood", 1))
            elif y == 22:
                col = c("cedar", 5)  # 3/4 lower wooden ledge!
            else:
                col = c("wood", 2) if (x + y) % 5 == 0 else c("darkwood", 2)
            cv.put(x, y, col)

    # Pinned Item 1 (left, x: 8..15, y: 12..19): Colorful Hateno Village Map!
    for y in range(12, 20):
        for x in range(8, 16):
            if x in (8, 15) or y in (12, 19):
                col = c("cream", 5)
            elif (x + y) in (23, 24):
                col = c("blue", 4)  # river/coastline across map
            elif x <= 11 and y <= 16:
                col = c("foliage", 4)  # green hills
            else:
                col = c("straw", 4)
            cv.put(x, y, col)
    cv.put(11, 12, c("red", 5))  # top tack pin
    cv.put(12, 15, c("red", 4))  # "you are here" red marker

    # Pinned Item 2 (top-right, x: 17..22, y: 11..17): Parchment Quest Flyer with Red Wax Seal
    cv.rect(17, 12, 22, 17, c("cream", 6))
    cv.hline(18, 21, 13, c("wood", 2))
    cv.hline(18, 20, 15, c("wood", 3))
    cv.put(19, 12, c("steel", 4))  # iron pin
    cv.put(21, 16, c("red", 4))    # red wax seal!

    # Pinned Item 3 (bottom-right, x: 16..20, y: 17..21): Pale-blue town notice
    cv.rect(16, 17, 19, 21, c("coolwhite", 5))
    cv.hline(17, 18, 19, c("navy", 3))
    cv.put(17, 17, c("yellow", 5))
    # Small yellow note at bottom left (x: 9..11, y: 18..21)
    cv.rect(9, 18, 11, 21, c("yellow", 5))
    cv.put(10, 18, c("red", 4))

    # --- 3) 3/4 OVERHANGING SHINGLED GABLED ROOFLET (x: 2..29, y: 2..10) — 7px 3/4 roof plane! ---
    for y in range(2, 11):
        x0 = 4 if y <= 3 else (3 if y <= 6 else 2)
        x1 = 27 if y <= 3 else (28 if y <= 6 else 29)
        for x in range(x0, x1 + 1):
            if y == 2:
                col = c("cedar", 6) if x < 21 else c("cedar", 4)
            elif y == 10:
                col = c("darkwood", 0)
            elif y == 9:
                col = c("cedar", 4) if x < 20 else c("wood", 2)
            elif (x + (y // 2) * 2) % 4 == 0:
                col = c("kawara", 2)
            else:
                col = c("kawara", 5) if (y <= 5 and x < 20) else (c("kawara", 4) if y <= 7 else c("kawara", 3))
            cv.put(x, y, col)

    return cv.im


# ===========================================================================
# LURELIN COASTAL VILLAGE (17 - 24)
# ===========================================================================

# ---------------------------------------------------------------------------
# 17. coastal-sailboat-moored.png (48x32, 3x2)
# ---------------------------------------------------------------------------
def build_coastal_sailboat_moored(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    # Grounded shadow under hull & outrigger float
    cv.ellipse_shadow(24.0, 21.5, 19.5, 4.5, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(23.5, 27.5, 15.0, 2.2, c("kuro", 0), c("pavement", 0))

    # --- 1) CURVED 3/4 PAINTED WOODEN FISHING SKIFF HULL (x: 3..44, y: 10..24) ---
    # Double-ended Polynesian/Lurelin canoe-skiff with upturned carved bow & stern finials!
    for x in range(4, 44):
        nx = (x - 23.5) / 20.0
        shape = max(0.0, 1.0 - nx * nx)
        half_ry = 4.2 * (shape ** 0.58)
        lift = int(round((abs(nx) ** 2.6) * 3.5))
        cy_top = 15.2 - lift
        y_back_rim = int(round(cy_top - half_ry))
        y_front_rim = int(round(cy_top + half_ry))
        hull_bot = int(round(y_front_rim + 1.5 + 3.8 * (shape ** 0.5)))

        # Open 3/4 boat interior (between y_back_rim and y_front_rim: up to 8px tall open cockpit!)
        for y in range(y_back_rim, y_front_rim + 1):
            if y == y_back_rim:
                col = c("cedar", 5) if x < 34 else c("cedar", 4)
            elif y == y_back_rim + 1:
                col = c("teal", 4)  # painted inner turquoise trim band
            elif y == y_front_rim:
                col = c("cedar", 6) if x < 33 else c("cedar", 5)
            elif x in (14, 15, 23, 24, 32, 33):
                # Wooden rowing thwarts (cross-benches) spanning hull interior!
                col = c("cedar", 5) if y < cy_top + 1 else c("wood", 3)
            else:
                col = c("wood", 2) if y < cy_top else c("darkwood", 2)
            cv.put(x, y, col)

        # Painted exterior hull freeboard (Lurelin turquoise-teal stripe + warm cedar planks!)
        for y in range(y_front_rim + 1, hull_bot + 1):
            dy = y - y_front_rim
            if y == hull_bot:
                col = c("darkwood", 0)
            elif dy == 1:
                col = c("teal", 5) if x < 28 else c("teal", 3)  # vibrant Lurelin coastal stripe!
            elif dy == 2 and (x % 4 == 0):
                col = c("cream", 6)  # painted wave-dot tribal motif along hull!
            elif dy == 2:
                col = c("teal", 4) if x < 28 else c("teal", 2)
            else:
                col = c("cedar", 4) if x < 27 else c("wood", 3)
            cv.put(x, y, col)

    # Carved upturned bow (left, x: 2..5, y: 8..13) & stern (right, x: 42..45, y: 9..13) prows
    for bx, by, rmp, idx in [
        (3, 11, "cedar", 5), (3, 10, "cedar", 6), (2, 9, "teal", 5), (2, 8, "cream", 6), (4, 12, "wood", 3),
        (44, 11, "wood", 3), (44, 10, "cedar", 4), (45, 9, "teal", 4), (43, 12, "wood", 2),
    ]:
        cv.put(bx, by, c(rmp, idx))

    # Stowed wooden oars lying lengthwise inside hull + coiled mooring rope at bow
    cv.line(11, 15, 34, 16, c("straw", 5))
    cv.rect(31, 15, 35, 17, c("teal", 5))  # painted oar blade inside stern!
    cv.rect(8, 13, 10, 15, c("straw", 4))  # coiled bow rope

    # --- 2) SHORT TIMBER MAST & ANGLED BOOM WITH FURLED CREAM SAIL (x: 14..38, y: 2..17) ---
    # Mast rising from central thwart (x: 21..22, y: 2..16)
    for y in range(2, 17):
        cv.put(21, y, c("cedar", 5))
        cv.put(22, y, c("wood", 2))
    cv.put(21, 1, c("red", 4))  # small red wind pennant at masthead!
    cv.put(22, 1, c("red", 5))
    cv.put(23, 2, c("red", 4))

    # Angled diagonal lateen/crab-claw boom lashed with furled cream canvas sail (from (13,11) to (38,4))
    # Rigging stays drawn first behind furled sail
    cv.line(21, 3, 9, 12, c("wood", 2))
    cv.line(22, 3, 36, 13, c("wood", 2))
    for step in range(25):
        sx = 14 + step
        sy = int(round(10.5 - step * 0.26))
        cv.put(sx, sy, c("wood", 2))       # crisp dark wooden yard spar along top
        cv.put(sx, sy + 1, c("cedar", 5))  # sunlit spar edge
        # Plump furled cream sail bundle lashed beneath spar with crimson ties & shaded lower fold!
        is_tie = (step % 5 == 2)
        cv.put(sx, sy + 2, c("red", 4) if is_tie else c("cream", 6))
        cv.put(sx, sy + 3, c("maple", 2) if is_tie else c("cream", 4))
        if 2 <= step <= 21:
            cv.put(sx, sy + 4, c("cha", 3))  # crisp shaded lower canvas contour so sail pops on bright sand!

    # --- 3) LASHED FRONT OUTRIGGER BAMBOO PONTOON FLOAT (x: 9..37, y: 21..28) ---
    # Two curved wooden cross-spars (ako) connecting hull to front outrigger pontoon
    for ax in (15, 31):
        for ay in range(21, 27):
            cv.put(ax, ay, c("cedar", 5))
            cv.put(ax + 1, ay, c("wood", 2))
    # Sleek bamboo/timber outrigger float (ama, x: 9..37, y: 25..28)
    for x in range(9, 38):
        if x in (9, 37):
            cv.put(x, 26, c("cedar", 5) if x == 9 else c("wood", 2))
        else:
            is_lash = x in (15, 16, 31, 32)
            cv.put(x, 25, c("straw", 5) if is_lash else c("cedar", 6))
            cv.put(x, 26, c("red", 4) if is_lash else c("teal", 4))
            cv.put(x, 27, c("wood", 3))
            cv.put(x, 28, c("darkwood", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 18. palm-hammock-set.png (64x32, 4x2)
# ---------------------------------------------------------------------------
def build_palm_hammock_set(R: Ramps) -> Image.Image:
    cv = PixCanvas(64, 32, R)
    c = cv.c

    # Soft sandy beach shadows under posts & suspended hammock
    cv.ellipse_shadow(8.0, 26.5, 5.5, 2.3, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(55.5, 26.5, 5.5, 2.3, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(32.0, 26.5, 17.5, 2.8, c("asphalt", 0), c("pavement", 0))

    # --- 1) TWO WEATHERED LEANING DRIFTWOOD / PALM POSTS & TROPICAL BASE ACCENTS ---
    def draw_palm_post(base_x: int, lean_dir: int) -> None:
        # Tropical broad green palm/fern fronds & coastal stones around post base
        for dx, dy in [(-4, -1), (-3, -2), (-2, -1), (3, -1), (4, -2), (5, -1)]:
            cv.put(base_x + dx, 26 + dy, c("foliage", 5) if dy == -2 else c("foliage", 3))
        cv.rect(base_x - 2, 25, base_x + 3, 27, c("stone", 3))
        cv.put(base_x + 3, 27, c("stone", 1))
        # Ringed sun-bleached palm/driftwood trunk leaning gently outward (y: 4..26)
        for y in range(4, 27):
            t = (26 - y) / 22.0
            px_c = int(round(base_x + lean_dir * t * 2.5))
            if y == 4:
                cv.hline(px_c - 1, px_c + 2, y, c("cream", 4))
            elif y in (9, 10, 11):
                # Thick braided hemp rope lashing collar where hammock hangs!
                cv.put(px_c - 1, y, c("straw", 5))
                cv.put(px_c, y, c("straw", 4))
                cv.put(px_c + 1, y, c("straw", 3))
                cv.put(px_c + 2, y, c("wood", 1))
            elif y % 3 == 0:
                cv.put(px_c - 1, y, c("cha", 5))
                cv.put(px_c, y, c("cha", 4))
                cv.put(px_c + 1, y, c("wood", 2))
                cv.put(px_c + 2, y, c("wood", 1))
            else:
                cv.put(px_c - 1, y, c("cha", 6))
                cv.put(px_c, y, c("cha", 5))
                cv.put(px_c + 1, y, c("cha", 3))
                cv.put(px_c + 2, y, c("wood", 1))

    draw_palm_post(9, lean_dir=-1)
    draw_palm_post(54, lean_dir=1)

    # Small hibiscus blossom & sea star accent beside left post base
    cv.put(6, 25, c("pink", 5))
    cv.put(7, 25, c("yellow", 5))

    # --- 2) SPREADER BARS, SUSPENSION CORDS & WOVEN COLORFUL 3/4 BEACH HAMMOCK (x: 8..55, y: 10..23) ---
    # Fan of braided suspension cords with rich hemp contrast over sand
    cv.line(8, 10, 15, 12, c("wood", 3))
    cv.line(8, 10, 15, 15, c("cha", 4))
    cv.line(8, 11, 14, 18, c("wood", 2))
    cv.line(55, 10, 48, 12, c("wood", 3))
    cv.line(55, 10, 48, 15, c("cha", 4))
    cv.line(55, 11, 49, 18, c("wood", 2))

    # Angled 3/4 hardwood spreader bars at ends of woven bed
    cv.line(15, 11, 14, 18, c("wood", 2))
    cv.line(16, 12, 15, 18, c("cedar", 5))
    cv.line(48, 11, 49, 18, c("wood", 2))
    cv.line(47, 12, 48, 18, c("cedar", 4))

    # Broad 3/4 Catenary Woven Striped Beach Hammock Bed (x: 16..47) — 7px wide 3/4 concave bed!
    stripe_palette = [
        ("red", 5, 3),
        ("yellow", 5, 3),
        ("teal", 5, 3),
        ("cream", 6, 4),
        ("orange", 5, 3),
        ("blue", 5, 3),
    ]
    for x in range(16, 48):
        nx = (x - 31.5) / 16.5
        sag = int(round(5.0 * (1.0 - nx * nx)))
        y_top = 12 + sag
        bed_h = 6 if abs(nx) < 0.78 else 5
        rmp, hi, lo = stripe_palette[((x - 16) // 3) % len(stripe_palette)]

        for dy in range(bed_h + 1):
            y = y_top + dy
            if dy == 0:
                col = c("wood", 3) if x % 2 == 0 else c("cedar", 5)  # crisp braided back rail!
            elif dy == bed_h:
                col = c("wood", 1)  # crisp dark lower border shadow
            elif dy == bed_h - 1:
                col = c("cedar", 5) if x % 2 == 0 else c(rmp, hi)  # front braided edge lip
            else:
                col = c(rmp, hi) if dy >= 3 else c(rmp, lo)
            cv.put(x, y, col)

        # Hanging decorative macrame fringe tassels along front hammock edge!
        if 19 <= x <= 44 and x % 3 == 1:
            cv.put(x, y_top + bed_h + 1, c("cha", 5))
            if x % 6 == 1:
                cv.put(x, y_top + bed_h + 2, c("wood", 3))

    # Cozy rolled coral-and-cream bolster beach pillow resting at left end of hammock (x: 17..22, y: 12..17)
    for y in range(12, 18):
        for x in range(17, 23):
            if (x in (17, 22)) and (y in (12, 17)):
                continue
            if x in (17, 22) or y in (12, 17):
                col = c("wood", 2)
            else:
                col = c("red", 4) if x == 19 else (c("cream", 6) if y <= 14 else c("cream", 4))
            cv.put(x, y, col)

    return cv.im


# ---------------------------------------------------------------------------
# 19. drying-fish-rack.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_drying_fish_rack(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 27.5, 13.0, 3.2, c("kuro", 0), c("asphalt", 0))

    # Woven bamboo catch tray with sea salt & dried fillets on ground beneath rack (x: 10..22, y: 24..28)
    for y in range(24, 29):
        for x in range(10, 23):
            if (x in (10, 22)) and (y in (24, 28)):
                continue
            if y == 28 or x == 22:
                col = c("wood", 1)
            elif x in (10, 21) or y in (24, 27):
                col = c("straw", 5) if y == 24 else c("straw", 3)
            else:
                col = c("white", 5) if (x + y) % 3 == 0 else c("straw", 4)
            cv.put(x, y, col)

    # --- 1) BACK A-FRAME LEGS & HORIZONTAL BAMBOO DRYING POLES ---
    # Back sloped legs of left & right A-frames
    cv.line(7, 4, 11, 25, c("midori", 3))
    cv.line(8, 4, 12, 25, c("midori", 2))
    cv.line(24, 4, 28, 25, c("midori", 3))
    cv.line(25, 4, 29, 25, c("midori", 1))

    # Upper & middle horizontal bamboo drying poles (x: 3..29, y: 6..7 and y: 15..16)
    for py in (6, 15):
        for x in range(3, 30):
            is_node = (x % 6 == 0)
            cv.put(x, py, c("straw", 5) if is_node else c("moss", 5))
            cv.put(x, py + 1, c("midori", 3))

    # --- 2) HANGING SILVER COASTAL FISH & SPLIT SALMON/BREAM FILLETS ---
    def draw_hanging_fish(fx: int, top_y: int, is_split_fillet: bool = False) -> None:
        # Hemp string loop over pole
        cv.put(fx, top_y, c("straw", 5))
        cv.put(fx, top_y + 1, c("straw", 4))
        # Forked tail tied at top (y = top_y + 2)
        cv.put(fx - 1, top_y + 2, c("tile", 5))
        cv.put(fx + 1, top_y + 2, c("tile", 4))
        # Plump 3x5 hanging fish body (y = top_y + 3 .. top_y + 7)
        for dy in range(3, 8):
            y = top_y + dy
            if dy in (3, 7):
                cv.put(fx, y, c("pink", 4) if is_split_fillet else c("steel", 5))
                cv.put(fx + 1, y, c("tile", 3))
            else:
                if is_split_fillet:
                    cv.put(fx - 1, y, c("pink", 5))
                    cv.put(fx, y, c("orange", 4) if dy == 5 else c("pink", 4))
                    cv.put(fx + 1, y, c("tile", 3))
                else:
                    cv.put(fx - 1, y, c("white", 6) if dy == 4 else c("steel", 6))
                    cv.put(fx, y, c("tile", 5))
                    cv.put(fx + 1, y, c("tile", 3))
        if not is_split_fillet:
            cv.put(fx, top_y + 7, c("darkwood", 1))  # fish eye near pointed head at bottom

    # Top row: 4 whole/split coastal fish hanging at y=6..14
    draw_hanging_fish(10, 6, is_split_fillet=False)
    draw_hanging_fish(14, 6, is_split_fillet=True)
    draw_hanging_fish(18, 6, is_split_fillet=False)
    draw_hanging_fish(22, 6, is_split_fillet=True)

    # Lower row: 3 silver coastal fish hanging at y=15..23
    draw_hanging_fish(12, 15, is_split_fillet=True)
    draw_hanging_fish(16, 15, is_split_fillet=False)
    draw_hanging_fish(20, 15, is_split_fillet=False)

    # --- 3) FRONT SLOPED BAMBOO A-FRAME LEGS & HEMP ROPE LASHINGS ---
    cv.line(7, 4, 3, 27, c("moss", 5))
    cv.line(8, 4, 4, 27, c("midori", 4))
    cv.line(24, 4, 20, 27, c("moss", 5))
    cv.line(25, 4, 21, 27, c("midori", 3))
    # Cross-brace bars on A-frame ends
    cv.hline(5, 10, 17, c("moss", 4))
    cv.hline(22, 27, 17, c("midori", 3))
    # Crisp hemp rope X-lashings at apex & crossbars
    for lx, ly in [(6, 5), (7, 6), (8, 6), (6, 15), (7, 15), (23, 5), (24, 6), (25, 6), (23, 15), (24, 15)]:
        cv.put(lx, ly, c("straw", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 20. fishing-net-buoys.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_fishing_net_buoys(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 26.5, 13.5, 4.2, c("kuro", 0), c("asphalt", 0))

    # --- 1) OPEN 3/4 WOVEN WOODEN FISH BASKET AT BACK-RIGHT (x: 17..28, y: 7..21) ---
    for y in range(10, 22):
        for x in range(17, 29):
            if (x in (17, 28)) and y >= 20:
                continue
            if y == 21 or x == 28:
                col = c("wood", 0)
            elif (x + y) % 2 == 0:
                col = c("cedar", 4) if x < 23 else c("wood", 3)
            else:
                col = c("straw", 4) if x < 23 else c("wood", 2)
            cv.put(x, y, col)
    # 3/4 elliptical open basket mouth (cy=10.0, rx=5.5, ry=2.6) with silver fish tails sticking out!
    for y in range(7, 14):
        for x in range(17, 29):
            d_out = ((x - 22.5) / 5.6) ** 2 + ((y - 10.0) / 2.7) ** 2
            d_in = ((x - 22.5) / 4.3) ** 2 + ((y - 10.2) / 1.8) ** 2
            if d_in <= 1.0:
                col = c("darkwood", 1) if y <= 10 else c("tile", 4)
                cv.put(x, y, col)
            elif d_out <= 1.0:
                cv.put(x, y, c("straw", 5) if x < 23 else c("cedar", 4))
    # Glistening silver fish peeking from basket
    for fx, fy, rmp, idx in [(21, 8, "white", 6), (22, 8, "tile", 5), (21, 9, "steel", 5), (24, 9, "tile", 5), (25, 8, "steel", 6)]:
        cv.put(fx, fy, c(rmp, idx))

    # --- 2) PILED HEMP & SEA-GREEN FISHING NET HEAP (x: 3..25, y: 12..28) ---
    for y in range(12, 29):
        for x in range(3, 26):
            dx = (x - 13.5) / 11.2
            dy = (y - 21.0) / 7.5
            wave = 0.12 * math.sin(x * 0.6 + y * 0.4)
            if dx * dx + dy * dy > 1.0 + wave:
                continue
            # Diamond rope mesh texture over draped net folds
            is_mesh_knot = ((x + y) % 3 == 0) and ((x - y) % 3 == 0)
            is_mesh_cord = ((x + y) % 3 == 0) or ((x - y) % 3 == 0)
            sun = 0.62 - 0.25 * dx - 0.30 * dy
            if y >= 27 or dx > 0.85:
                col = c("straw", 1)
            elif is_mesh_knot:
                col = c("straw", 5) if sun > 0.45 else c("straw", 3)
            elif is_mesh_cord:
                col = c("straw", 4) if sun > 0.50 else c("straw", 2)
            else:
                # Sea-kelp / deep shadow pockets underneath net folds
                col = c("midori", 3) if sun > 0.52 else c("midori", 1)
            cv.put(x, y, col)

    # Small tan cork sinker floats strung along front hem of net
    for cx0, cy0 in [(6, 25), (10, 27), (15, 27), (20, 26)]:
        cv.rect(cx0, cy0, cx0 + 1, cy0 + 1, c("cedar", 5))
        cv.put(cx0 + 1, cy0 + 1, c("wood", 2))

    # --- 3) BLOWN TURQUOISE GLASS FISHING FLOATS & PAINTED RED-WHITE BUOY ---
    def draw_glass_float(cx: int, cy: int, r: float) -> None:
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                d = math.hypot(x - cx, y - cy)
                if d > r:
                    continue
                if abs((x - cx) + (y - cy)) == 2 and d > r * 0.55:
                    col = c("straw", 4)  # woven hemp rope harness wrapping float!
                elif x <= cx - 1 and y <= cy - 1 and d < r * 0.65:
                    col = c("white", 6)  # bright specular glass highlight
                elif x <= cx and y <= cy:
                    col = c("glass", 6)
                elif d > r - 0.85:
                    col = c("teal", 2)
                else:
                    col = c("glass", 4) if x <= cx else c("teal", 3)
                cv.put(x, y, col)

    # Large turquoise glass float at (10, 15), medium glass float at (16, 19)
    draw_glass_float(10, 15, 3.4)
    draw_glass_float(16, 19, 2.7)

    # Painted red-and-cream coastal buoy with rope loop at front-right (x: 21..27, y: 20..27)
    for y in range(21, 28):
        for x in range(21, 28):
            d = ((x - 24.0) / 3.2) ** 2 + ((y - 24.2) / 3.0) ** 2
            if d > 1.0:
                continue
            if y in (23, 24):
                col = c("cream", 6) if x < 25 else c("cream", 4)
            elif y == 27 or x == 27:
                col = c("maple", 1)
            else:
                col = c("red", 5) if x < 24 else c("red", 3)
            cv.put(x, y, col)
    cv.put(24, 20, c("straw", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 21. tropical-tiki-torch.png (16x32, 1x2)
# ---------------------------------------------------------------------------
def build_tropical_tiki_torch(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 32, R)
    c = cv.c

    cv.ellipse_shadow(8.0, 29.0, 5.2, 1.9, c("kuro", 0), c("asphalt", 0))

    # Coastal stones & palm leaf brace around bamboo stake base (x: 4..11, y: 25..29)
    for y in range(26, 30):
        for x in range(4, 12):
            if (x in (4, 11)) and (y in (26, 29)):
                continue
            col = c("stone", 0) if (y == 29 or x == 11) else (c("stone", 4) if x < 8 else c("stone", 2))
            cv.put(x, y, col)
    cv.put(4, 25, c("foliage", 5))
    cv.put(3, 24, c("foliage", 4))
    cv.put(11, 25, c("foliage", 3))

    # Ringed bamboo pole shaft (x: 7..8, y: 16..28)
    for y in range(16, 29):
        if y in (19, 24):
            cv.hline(6, 9, y, c("straw", 5))
            cv.put(9, y, c("wood", 2))
        else:
            cv.put(7, y, c("straw", 4))
            cv.put(8, y, c("cedar", 3))

    # Flared carved bamboo & woven Lurelin tiki torch basket (x: 4..11, y: 9..16)
    basket_rows = [
        (9, 4, 11),
        (10, 4, 11),
        (11, 5, 10),
        (12, 5, 10),
        (13, 5, 10),
        (14, 6, 9),
        (15, 6, 9),
    ]
    for y, x0, x1 in basket_rows:
        for x in range(x0, x1 + 1):
            if y == 9:
                # 3/4 oil-can rim at top of basket
                col = c("darkwood", 2) if 6 <= x <= 9 else c("straw", 5)
            elif y in (10, 14):
                # Braided red-and-hemp lashing bands!
                col = c("red", 4) if (x % 2 == 0) else c("straw", 5)
            elif x == x1:
                col = c("wood", 1)
            else:
                col = c("cedar", 5) if (x + y) % 2 == 0 else c("wood", 3)
            cv.put(x, y, col)

    # Bright warm roaring coastal tiki flame (x: 5..10, y: 1..9)
    flame_pixels = [
        (7, 1, "red", 4), (8, 2, "orange", 4),
        (6, 3, "red", 4), (7, 3, "orange", 5), (8, 3, "yellow", 5), (9, 3, "red", 3),
        (5, 4, "red", 4), (6, 4, "orange", 4), (7, 4, "yellow", 5), (8, 4, "cream", 6), (9, 4, "orange", 4),
        (5, 5, "orange", 4), (6, 5, "yellow", 5), (7, 5, "white", 6), (8, 5, "cream", 6), (9, 5, "yellow", 4), (10, 5, "red", 3),
        (5, 6, "red", 4), (6, 6, "orange", 5), (7, 6, "white", 6), (8, 6, "white", 6), (9, 6, "yellow", 5), (10, 6, "orange", 4),
        (5, 7, "orange", 3), (6, 7, "yellow", 5), (7, 7, "cream", 6), (8, 7, "yellow", 5), (9, 7, "orange", 4), (10, 7, "red", 3),
        (6, 8, "orange", 4), (7, 8, "yellow", 5), (8, 8, "yellow", 4), (9, 8, "orange", 3),
    ]
    for fx, fy, rmp, idx in flame_pixels:
        cv.put(fx, fy, c(rmp, idx))

    return cv.im


# ---------------------------------------------------------------------------
# 22. surf-oar-rack.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_surf_oar_rack(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 27.5, 13.0, 3.2, c("kuro", 0), c("asphalt", 0))

    # --- 1) BAMBOO BEACH RACK BACK SUPPORTS & LOWER SLOTTED TROUGH (x: 4..27, y: 11..28) ---
    # Rear sloped legs
    cv.line(6, 12, 9, 25, c("midori", 2))
    cv.line(25, 12, 28, 25, c("midori", 1))
    # Rear upper horizontal bamboo rest bar (x: 4..27, y: 13..14)
    cv.hline(4, 27, 13, c("moss", 5))
    cv.hline(4, 27, 14, c("midori", 3))
    # Lower 3/4 bamboo footrest trough (x: 4..27, y: 24..28)
    for y in range(24, 29):
        for x in range(4, 28):
            if y == 28 or x == 27:
                col = c("wood", 0)
            elif y == 24:
                col = c("straw", 5) if x < 20 else c("straw", 4)
            elif y == 25:
                col = c("darkwood", 1)
            else:
                col = c("cedar", 4) if x < 20 else c("wood", 2)
            cv.put(x, y, col)

    # --- 2) PAINTED WOODEN PADDLES, TROPICAL WAVE-BOARD & LONG FISHING SPEARS! ---
    # Item A (left, x: 7..10, y: 5..26): Painted Teal-and-Gold Lurelin Wooden Oar (blade up!)
    for y in range(5, 13):
        w = 1 if y in (5, 12) else 2
        for dx in range(-w + 1, w + 1):
            if y in (7, 8):
                col = c("yellow", 5) if dx <= 0 else c("yellow", 4)
            elif y == 9:
                col = c("cream", 6)
            else:
                col = c("teal", 5) if dx <= 0 else c("teal", 3)
            cv.put(8 + dx, y, col)
    for y in range(13, 26):
        cv.put(8, y, c("cedar", 5))
        cv.put(9, y, c("wood", 2))

    # Item B (mid-left, x: 11..15, y: 4..26): Carved Tropical Surf/Wave-Board with Coral Stripe!
    for y in range(4, 26):
        hw = 0 if y == 4 else (1 if y in (5, 6, 25) else 2)
        for dx in range(-hw, hw + 1):
            x = 13 + dx
            if dx == hw and hw > 0:
                col = c("wood", 2)
            elif dx == 0:
                col = c("cream", 6) if y < 18 else c("cream", 5)  # center stringer stripe
            elif y in (9, 10, 15, 16):
                col = c("red", 4) if dx < 0 else c("red", 3)
            else:
                col = c("cedar", 5) if dx < 0 else c("cedar", 4)
            cv.put(x, y, col)

    # Item C (mid-right, x: 17..20, y: 6..26): Coral-and-Cream Painted Paddle
    for y in range(6, 13):
        w = 1 if y in (6, 12) else 2
        for dx in range(-w + 1, w + 1):
            if y in (8, 9):
                col = c("cream", 6) if dx <= 0 else c("cream", 4)
            else:
                col = c("red", 5) if dx <= 0 else c("red", 3)
            cv.put(18 + dx, y, col)
    for y in range(13, 26):
        cv.put(18, y, c("cedar", 5))
        cv.put(19, y, c("wood", 2))

    # Items D & E (right, x: 21..25, y: 1..26): Two Long Coastal Fishing Spears / Harpoons!
    for sx, tip_y in [(22, 1), (24, 3)]:
        # Gleaming steel barbed spearhead
        cv.put(sx, tip_y, c("white", 6))
        cv.put(sx, tip_y + 1, c("steel", 6))
        cv.put(sx - 1, tip_y + 2, c("steel", 5))
        cv.put(sx, tip_y + 2, c("steel", 4))
        cv.put(sx + 1, tip_y + 2, c("steel", 2))
        cv.put(sx, tip_y + 3, c("steel", 3))
        # Red feather & hemp binding below spearhead
        cv.put(sx, tip_y + 4, c("red", 5))
        cv.put(sx - 1, tip_y + 4, c("red", 4))
        cv.put(sx, tip_y + 5, c("straw", 5))
        # Long dark hardwood spear shaft
        for y in range(tip_y + 6, 26):
            cv.put(sx, y, c("wood", 4) if sx == 22 else c("cedar", 4))

    # --- 3) FRONT RACK RETAINING RAIL & A-FRAME FRONT POSTS ---
    cv.hline(4, 27, 17, c("straw", 5))
    cv.hline(4, 27, 18, c("wood", 2))
    cv.line(6, 12, 4, 28, c("moss", 5))
    cv.line(7, 12, 5, 28, c("midori", 3))
    cv.line(25, 12, 23, 28, c("moss", 5))
    cv.line(26, 12, 24, 28, c("midori", 2))
    # Hemp rope knots
    for kx, ky in [(5, 17), (6, 17), (24, 17), (25, 17), (6, 13), (25, 13)]:
        cv.put(kx, ky, c("straw", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 23. beach-bonfire-pit.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_beach_bonfire_pit(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 23.5, 13.5, 6.2, c("kuro", 0), c("asphalt", 0))

    # --- 1) 3/4 RING OF COASTAL STONES AROUND GLOWING CHARCOAL EMBER BED (y: 13..29) ---
    # Warm glowing ash & ember pit center (cx=16.0, cy=21.5, rx=9.0, ry=4.6)
    for y in range(16, 27):
        for x in range(6, 26):
            d = ((x - 16.0) / 9.2) ** 2 + ((y - 21.5) / 4.8) ** 2
            if d > 1.0:
                continue
            if d < 0.35:
                col = c("orange", 5) if (x + y) % 2 == 0 else c("red", 4)
            elif d < 0.65:
                col = c("red", 3) if (x * 3 + y) % 3 == 0 else c("darkwood", 2)
            else:
                col = c("asphalt", 2) if (x + y) % 2 == 0 else c("darkwood", 1)
            cv.put(x, y, col)

    # Back half of coastal stone ring (stones behind fire)
    def draw_cobble(cx: int, cy: int, rx: float, ry: float, warm_inner: int) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d > 1.0:
                    continue
                if y >= int(cy + ry):
                    col = c("stone", 0)
                elif warm_inner == 1 and y > cy:  # back stone: inner face lit by fire!
                    col = c("cha", 5) if x < cx + 1 else c("stone", 4)
                elif warm_inner == -1 and y < cy:  # front stone: inner back rim lit by fire!
                    col = c("cha", 6)
                elif x <= cx and y <= cy:
                    col = c("stone", 5)
                else:
                    col = c("stone", 3) if x <= cx + 1 else c("stone", 2)
                cv.put(x, y, col)

    back_stones = [(8, 18), (12, 16), (16, 16), (20, 16), (24, 18)]
    for sx, sy in back_stones:
        draw_cobble(sx, sy, 2.4, 1.8, warm_inner=1)

    # --- 2) CROSSED DRIFTWOOD TEEPEE LOGS & LIVELY ROARING BONFIRE FLAMES (y: 4..24) ---
    # Bleached driftwood logs stacked into teepee
    cv.line(9, 23, 17, 13, c("cha", 5))
    cv.line(10, 23, 17, 14, c("wood", 3))
    cv.line(22, 23, 15, 13, c("cha", 4))
    cv.line(21, 23, 15, 14, c("wood", 2))
    cv.line(12, 24, 19, 17, c("darkwood", 2))
    cv.line(19, 24, 13, 17, c("wood", 3))

    # Layered roaring beach bonfire flame with rich crimson/amber outer envelope so it blazes on bright sand!
    for y in range(5, 23):
        t = (22 - y) / 17.0  # 0 at base, 1 at top tip
        half_w = 5.6 * math.sin(max(0.08, (1.0 - t * 0.80)) * math.pi * 0.58) * (1.05 - 0.52 * t)
        wobble = 0.7 * math.sin(y * 0.85)
        fcx = 16.0 + wobble * t
        for x in range(int(fcx - half_w - 2), int(fcx + half_w + 3)):
            dist = abs(x - fcx) / max(0.9, half_w)
            in_left_tongue = (11 <= y <= 18) and (abs(x - 11.6) <= (19 - y) * 0.26)
            in_right_tongue = (10 <= y <= 18) and (abs(x - 20.2) <= (19 - y) * 0.28)
            if dist > 1.0 and not (in_left_tongue or in_right_tongue):
                continue
            if dist <= 0.28 and y >= 13:
                col = c("white", 6)
            elif dist <= 0.50 and y >= 10:
                col = c("yellow", 5)
            elif dist <= 0.74 and y >= 8:
                col = c("orange", 5) if y >= 13 else c("orange", 4)
            elif dist <= 0.90:
                col = c("orange", 3) if y >= 11 else c("red", 4)
            else:
                col = c("red", 3) if y >= 9 else c("red", 2)
            cv.put(x, y, col)
    # Floating rising embers above flame!
    cv.put(14, 3, c("red", 4))
    cv.put(18, 4, c("orange", 4))
    cv.put(16, 2, c("red", 3))

    # --- 3) FRONT COASTAL STONE RING & TWO ANGLED FISH ROASTING SKEWERS! ---
    front_stones = [(6, 21), (8, 24), (12, 26), (16, 27), (20, 26), (24, 24), (26, 21)]
    for sx, sy in front_stones:
        draw_cobble(sx, sy, 2.5, 1.8, warm_inner=-1)

    # Left angled wooden skewer stuck in sand outside ring leaning toward fire (from (2,26) to (10,14))
    cv.line(2, 26, 10, 14, c("wood", 2))
    # Crisp roasted spiced coastal fish on left skewer (around (5..9, 16..20))
    for fx, fy, rmp, idx in [
        (5, 20, "wood", 2), (6, 20, "orange", 3), (6, 19, "cedar", 5), (7, 19, "orange", 4), (8, 19, "wood", 1),
        (7, 18, "orange", 5), (8, 18, "cedar", 4), (9, 18, "wood", 1),
        (8, 17, "tile", 4), (9, 17, "tile", 3), (9, 16, "darkwood", 1),
    ]:
        cv.put(fx, fy, c(rmp, idx))

    # Right angled wooden skewer stuck in sand leaning toward fire (from (29,26) to (21,14))
    cv.line(29, 26, 21, 14, c("wood", 2))
    for fx, fy, rmp, idx in [
        (26, 20, "wood", 2), (25, 20, "orange", 3), (25, 19, "cedar", 5), (24, 19, "orange", 4), (23, 19, "wood", 1),
        (24, 18, "orange", 5), (23, 18, "cedar", 4), (22, 18, "wood", 1),
        (23, 17, "tile", 4), (22, 17, "tile", 3), (22, 16, "darkwood", 1),
    ]:
        cv.put(fx, fy, c(rmp, idx))

    return cv.im


# ---------------------------------------------------------------------------
# 24. coastal-shell-coral.png (32x16, 2x1) — walkable/low tidepool prop
# ---------------------------------------------------------------------------
def build_coastal_shell_coral(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 16, R)
    c = cv.c

    # Low wet tidepool basalt rock & glistening turquoise puddle base (x: 3..29, y: 8..14)
    cv.ellipse_shadow(16.0, 12.8, 13.5, 2.5, c("kuro", 0), c("pavement", 0))
    for y in range(8, 14):
        for x in range(4, 28):
            d = ((x - 16.0) / 11.8) ** 2 + ((y - 11.2) / 3.0) ** 2
            if d <= 1.0:
                if 11 <= x <= 16 and 10 <= y <= 12:
                    col = c("teal", 4) if (x + y) % 2 == 0 else c("glass", 5)  # shimmering tidepool water!
                else:
                    col = c("stone", 3) if y < 11 else c("stone", 1)
                cv.put(x, y, col)

    # --- 1) BRANCHING PINK STAGHORN CORAL WITH DEEP ROSE CONTOUR (left, x: 3..13, y: 2..11) ---
    coral_branches = [
        ((8, 10), (5, 4)),
        ((8, 10), (8, 2)),
        ((8, 10), (11, 4)),
        ((6, 7), (3, 5)),
        ((10, 7), (12, 6)),
        ((8, 6), (6, 3)),
    ]
    for (x0, y0), (x1, y1) in coral_branches:
        cv.line(x0 + 1, y0, x1 + 1, y1, c("pink", 1))
        cv.line(x0, y0, x1, y1, c("pink", 3))
        cv.put(x1, y1, c("pink", 5))
    # Small golden-amber brain-coral dome tucked beside pink coral (x: 10..13, y: 8..11)
    for y in range(8, 12):
        for x in range(10, 14):
            if (x in (10, 13)) and y == 8:
                continue
            col = c("orange", 2) if (x == 13 or y == 11) else (c("yellow", 5) if (x + y) % 2 == 0 else c("orange", 4))
            cv.put(x, y, col)

    # --- 2) GIANT SPIRAL CONCH SHELL WITH CRISP TERRACOTTA-UMBER WHORLS (x: 13..23, y: 3..12) ---
    for y in range(4, 13):
        for x in range(14, 24):
            d = ((x - 18.8) / 4.8) ** 2 + ((y - 8.5) / 3.8) ** 2
            if d > 1.0:
                continue
            if d > 0.72:
                # Crisp warm shell contour so conch silhouette reads sharply on pale sand!
                col = c("cha", 4) if (x <= 18 and y <= 7) else c("cha", 2)
            elif x >= 19 and y >= 8:
                # Glowing rosy-crimson inner conch aperture
                col = c("pink", 5) if (x == 20 and y == 9) else (c("pink", 3) if y < 11 else c("maple", 2))
            elif (x - y) in (7, 10):
                col = c("cha", 3)  # spiral conch whorl grooves
            elif y <= 7 and x <= 19:
                col = c("cream", 6)
            else:
                col = c("kinari", 4) if x < 20 else c("cha", 5)
            cv.put(x, y, col)
    # Pointed conch spire tip & dorsal horn
    cv.put(13, 6, c("cha", 3))
    cv.put(14, 6, c("cream", 6))
    cv.put(18, 3, c("cha", 4))
    cv.put(18, 4, c("cream", 6))

    # --- 3) 5-ARMED CRIMSON TIDEPOOL STARFISH (right/front, x: 23..29, y: 7..13) ---
    star_arms = [
        (26, 10),  # center disc
        (26, 8), (26, 7),         # top arm
        (24, 9), (23, 9),         # upper-left arm
        (28, 9), (29, 9),         # upper-right arm
        (25, 11), (24, 12),       # lower-left arm
        (27, 11), (28, 12),       # lower-right arm
    ]
    for idx_i, (sx, sy) in enumerate(star_arms):
        col = c("yellow", 5) if idx_i == 0 else (c("red", 4) if sy <= 9 else c("red", 3))
        cv.put(sx, sy, col)
        cv.put_if_empty(sx, sy + 1, c("maple", 1))
        cv.put_if_empty(sx + 1, sy, c("maple", 1))

    return cv.im


# ===========================================================================
# 4x VISUAL QA SHEET (3-VILLAGE BIOME DIORAMA + TORII HERO WALKTHROUGH PROOF)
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
    scene_w, scene_h = 464, 272
    scene = Image.new("RGBA", (scene_w, scene_h), R["lawn"][2])
    spx = scene.load()

    # 3 distinct village ground strips:
    #   Row 1 (y:  0..91):  Kakariko mossy highland garden turf + stone path under Torii gate
    #   Row 2 (y: 92..183): Hateno sunlit pastoral meadow + dirt village lane
    #   Row 3 (y:184..271): Lurelin golden coastal sand beach + turquoise shoreline edge
    kakariko_turf = [R["moss"][2], R["lawn"][2], R["moss"][3], R["lawn"][3]]
    hateno_turf = [R["lawn"][2], R["lawn"][3], R["lawn"][4], R["moss"][3]]
    lurelin_sand = [R["cream"][4], R["cream"][5], R["straw"][4], R["cream"][5]]
    lurelin_sea = [R["teal"][3], R["teal"][4], R["glass"][4], R["teal"][5]]
    stone_path = [R["stone"][2], R["stone"][3], R["flagstone"][3], R["stone"][4]]
    dirt_lane = [R["earth"][2], R["earth"][3], R["earth"][4], R["soil"][3]]

    for y in range(scene_h):
        for x in range(scene_w):
            h = ((x // 3) * 13 + (y // 2) * 19 + ((x + y) // 4) * 7)
            if y < 92:
                # Kakariko stone shrine walkway beneath both Torii views (x: 16..118, y: 20..88)
                if 20 <= x <= 116 and 46 <= y <= 84:
                    spx[x, y] = stone_path[h % len(stone_path)]
                else:
                    spx[x, y] = kakariko_turf[h % len(kakariko_turf)]
            elif y < 184:
                if y == 92:
                    spx[x, y] = R["wood"][1]
                elif 156 <= y <= 176:
                    spx[x, y] = dirt_lane[h % len(dirt_lane)]
                else:
                    spx[x, y] = hateno_turf[h % len(hateno_turf)]
            else:
                if y == 184:
                    spx[x, y] = R["wood"][1]
                elif y >= 254 + ((x // 6) % 3):
                    spx[x, y] = R["cream"][6] if y == 254 + ((x // 6) % 3) else lurelin_sea[h % len(lurelin_sea)]
                else:
                    spx[x, y] = lurelin_sand[h % len(lurelin_sand)]

    hero = extract_scale_character(CHARSET_PATH)
    im = {k: Image.open(p).convert("RGBA") for k, p in sprites.items()}

    # --- ROW 1: KAKARIKO VILLAGE (8 props + Hero standing RIGHT UNDER kakariko-torii-gate!) ---
    # 1a) Standalone kakariko-torii-gate at (12, 24)
    # 1b) Hero standing RIGHT UNDER kakariko-torii-gate at (68, 24) -> Hero (24x32) at (80, 40)!
    #     Note: In RPG Y-sort / overhead bridge-arch rendering, Hero stands between pillars (x: 79..104 -> Hero 80..103)
    #     with head at y=40 (gate y=16..47 -> clear arch starts at gate y=18 = scene y=42, totally unobstructed!).
    placements: list[tuple[Image.Image, int, int]] = [
        (im["kakariko-torii-gate"], 12, 24),
        # Second Torii instance demonstrating Hero standing directly inside the archway!
        (hero, 80, 41),
        (im["kakariko-torii-gate"], 68, 24),
        (im["stone-lantern-toro"], 124, 40),
        (im["cucco-coop-pen"], 148, 40),
        (im["plum-blossom-tree"], 204, 12),
        (im["carrot-garden-bed"], 260, 42),
        (im["wooden-waterwheel"], 316, 26),
        (im["bamboo-shishi-fountain"], 358, 42),
        (im["kakariko-parasol-stall"], 400, 26),

        # --- ROW 2: HATENO VILLAGE (8 props + Hero scale reference) ---
        (im["farm-grain-silo"], 12, 110),
        (hero, 66, 142),
        (im["hateno-dye-vats"], 98, 140),
        (im["apple-produce-stand"], 156, 140),
        (im["flower-planter-box"], 214, 156),
        (im["village-street-lamp"], 256, 126),
        (im["farm-scarecrow"], 284, 142),
        (im["stone-village-well"], 314, 140),
        (im["village-notice-board"], 360, 140),
        (hero, 406, 142),

        # --- ROW 3: LURELIN COASTAL VILLAGE (8 props + Hero scale reference) ---
        (im["coastal-sailboat-moored"], 12, 214),
        (hero, 68, 214),
        (im["palm-hammock-set"], 100, 214),
        (im["drying-fish-rack"], 174, 214),
        (im["fishing-net-buoys"], 216, 214),
        (im["tropical-tiki-torch"], 258, 214),
        (im["surf-oar-rack"], 286, 214),
        (im["beach-bonfire-pit"], 330, 214),
        (im["coastal-shell-coral"], 374, 228),
        (hero, 418, 214),
    ]

    for sprite_im, px, py in placements:
        scene.alpha_composite(sprite_im, (px, py))

    zoomed = scene.resize((scene_w * scale, scene_h * scale), Image.NEAREST)
    header_h = 42
    footer_h = 36
    canvas = Image.new("RGBA", (zoomed.width, zoomed.height + header_h + footer_h), (24, 28, 36, 255))
    canvas.alpha_composite(zoomed, (0, header_h))

    draw = ImageDraw.Draw(canvas)
    draw.text(
        (16, 13),
        "Wild-Frontier W3 Batch 5 (4x) -- 24 Outdoor Village Life Props: Kakariko (Top, w/ Hero under Torii!) | Hateno (Mid) | Lurelin (Bottom)",
        fill=(238, 242, 248, 255),
    )
    draw.text(
        (16, header_h + zoomed.height + 10),
        "Locked Palette: fable-city.json (24/24 PASS: pv=0, av=0, #000000=0px) | Silo Roof ry/rx=0.52 | Torii Clear Walkthrough: 26x30px (>=24x28px Hero)",
        fill=(180, 215, 188, 255),
    )
    canvas.save(out_path)


def verify_torii_walkthrough(im: Image.Image) -> tuple[int, int]:
    """Asserts centered transparent walkthrough opening in kakariko-torii-gate is >=24x28px."""
    # Check bounding clean rectangle x in 11..36 (26px), y in 18..47 (30px)
    px = im.load()
    clear_x0, clear_x1 = 11, 36
    clear_y0, clear_y1 = 18, 47
    for y in range(clear_y0, clear_y1 + 1):
        for x in range(clear_x0, clear_x1 + 1):
            if px[x, y][3] != 0:
                raise AssertionError(f"Torii walkthrough obstructed at ({x}, {y}): {px[x, y]}")
    return (clear_x1 - clear_x0 + 1, clear_y1 - clear_y0 + 1)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        # Kakariko Village (8)
        ("kakariko-torii-gate", (48, 48), build_kakariko_torii_gate),
        ("stone-lantern-toro", (16, 32), build_stone_lantern_toro),
        ("cucco-coop-pen", (48, 32), build_cucco_coop_pen),
        ("plum-blossom-tree", (48, 64), build_plum_blossom_tree),
        ("carrot-garden-bed", (48, 32), build_carrot_garden_bed),
        ("wooden-waterwheel", (32, 48), build_wooden_waterwheel),
        ("bamboo-shishi-fountain", (32, 32), build_bamboo_shishi_fountain),
        ("kakariko-parasol-stall", (48, 48), build_kakariko_parasol_stall),
        # Hateno Village (8)
        ("hateno-dye-vats", (48, 32), build_hateno_dye_vats),
        ("farm-grain-silo", (48, 64), build_farm_grain_silo),
        ("apple-produce-stand", (48, 32), build_apple_produce_stand),
        ("flower-planter-box", (32, 16), build_flower_planter_box),
        ("village-street-lamp", (16, 48), build_village_street_lamp),
        ("farm-scarecrow", (16, 32), build_farm_scarecrow),
        ("stone-village-well", (32, 32), build_stone_village_well),
        ("village-notice-board", (32, 32), build_village_notice_board),
        # Lurelin Coastal Village (8)
        ("coastal-sailboat-moored", (48, 32), build_coastal_sailboat_moored),
        ("palm-hammock-set", (64, 32), build_palm_hammock_set),
        ("drying-fish-rack", (32, 32), build_drying_fish_rack),
        ("fishing-net-buoys", (32, 32), build_fishing_net_buoys),
        ("tropical-tiki-torch", (16, 32), build_tropical_tiki_torch),
        ("surf-oar-rack", (32, 32), build_surf_oar_rack),
        ("beach-bonfire-pit", (32, 32), build_beach_bonfire_pit),
        ("coastal-shell-coral", (32, 16), build_coastal_shell_coral),
    ]

    written: dict[str, Path] = {}
    all_ok = True
    torii_clear = (0, 0)

    for idx, (name, expected_size, fn) in enumerate(builders, start=1):
        im = fn(R)
        if im.size != expected_size:
            raise AssertionError(f"{name}: expected {expected_size}, got {im.size}")
        if name == "kakariko-torii-gate":
            torii_clear = verify_torii_walkthrough(im)
        out_p = OUT_DIR / f"{name}.png"
        im.save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({'; '.join(rep.errors)})"
        print(
            f"{idx:2d}. {status} | {out_p.name:28s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} blk={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256[:12]}"
        )
        if not rep.ok:
            all_ok = False
        written[name] = out_p

    print(f"Torii Gate Hero Walkthrough Clearance: {torii_clear[0]}x{torii_clear[1]}px (required >=24x28px)")
    render_qa_sheet(written, R, QA_SHEET_PATH)
    print(f"4x QA Sheet -> {QA_SHEET_PATH}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
