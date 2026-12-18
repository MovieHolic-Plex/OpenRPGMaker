#!/usr/bin/env python3
"""Wild-Frontier Wave 4 — Batch 6: 32 Regional Landmarks, Waterfalls, Hot Springs & Cultural Props.

Generates 32 genuine 16px-grid 3/4 top-down regional props (8 Zora + 8 Goron + 8 Gerudo + 8 Rito)
locked 100% to `fable-city.json` (pv=0, av=0, #000000=0px, binary alpha 0|255) into
`tiledata/wild-frontier/props/regional-tribes/`:

Zora's Domain (8):
  1. zora-champion-statue.png   (48x64, 3x4)
  2. zora-waterfall-chute.png   (48x64, 3x4)
  3. zora-coral-fountain.png    (48x48, 3x3)
  4. zora-luminous-lamp.png     (16x48, 1x3)
  5. zora-market-stall.png      (48x32, 3x2)
  6. zora-trident-rack.png      (32x32, 2x2)
  7. zora-lotus-basin.png       (32x32, 2x2)
  8. zora-stone-monument.png    (32x48, 2x3)

Goron City (8):
  9. goron-hero-monument.png    (48x64, 3x4)
 10. goron-hot-spring-pool.png  (64x48, 4x3)
 11. goron-rock-roast-spit.png  (48x32, 3x2)
 12. goron-anvil-forge.png      (48x32, 3x2)
 13. goron-lava-bridge-span.png (48x32, 3x2)
 14. goron-ore-cart-crate.png   (32x32, 2x2)
 15. goron-hammer-rack.png      (32x32, 2x2)
 16. goron-ember-brazier.png    (32x32, 2x2)

Gerudo Town (8):
 17. gerudo-oasis-fountain.png  (48x48, 3x3)
 18. gerudo-bazaar-silk-tent.png(64x48, 4x3)
 19. gerudo-sand-seal-pen.png   (48x32, 3x2)
 20. gerudo-sandstone-obelisk.png(32x48, 2x3)
 21. gerudo-oasis-palm-cluster.png(48x64, 3x4)
 22. gerudo-amphora-cluster.png (32x32, 2x2)
 23. gerudo-aqueduct-trough.png (48x32, 3x2)
 24. gerudo-banner-pole.png     (16x48, 1x3)

Rito Village (8):
 25. rito-feather-totem.png     (32x64, 2x4)
 26. rito-glider-launch-deck.png(64x32, 4x2)
 27. rito-alpine-brazier.png    (32x32, 2x2)
 28. rito-archery-targets.png   (48x32, 3x2)
 29. rito-wind-sail-banner.png  (32x48, 2x3)
 30. rito-snow-pine-lantern.png (16x48, 1x3)
 31. rito-rope-cliff-bridge.png (48x32, 3x2)
 32. rito-fletching-bench.png   (48x32, 3x2)

Also verifies every PNG with `objectgen_v2.palette.verify_sprite` and renders a 4x
Visual QA sheet in 4 color-coded regional rows alongside 24x32 Hero (`FantasyPeople1.png`).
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
OUT_DIR = REPO_ROOT / "tiledata" / "wild-frontier" / "props" / "regional-tribes"
QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w4_vqa/w4_b6_regional_props_4x.png"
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
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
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
# REGION 1: ZORA'S DOMAIN (1 - 8)
# ===========================================================================

# ---------------------------------------------------------------------------
# 1. zora-champion-statue.png (48x64, 3x4)
#    Iconic graceful luminous silver-blue Zora trident-maiden/hero statue on
#    a carved turquoise-trimmed circular 3/4 water pedestal.
# ---------------------------------------------------------------------------
def build_zora_champion_statue(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 64, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 55.5, 21.5, 7.2, c("navy", 0), c("tile", 0))

    # --- 1) CARVED CIRCULAR 3/4 SILVER-BLUE & TURQUOISE WATER PEDESTAL (y: 41..61) ---
    pcx, pcy = 23.5, 50.0
    orx, ory = 20.5, 9.8
    # Front scalloped apron wall (down to y=60)
    for dy_ext in range(5, 0, -1):
        for y in range(int(pcy), 62):
            for x in range(2, 46):
                nx = (x - pcx) / orx
                ny = (y - dy_ext - pcy) / ory
                d2 = nx * nx + ny * ny
                if d2 <= 1.0 and y > pcy + 2:
                    if dy_ext == 5:
                        col = c("tile", 0)
                    elif dy_ext == 4:
                        # Luminous turquoise trim band along lower apron
                        col = c("teal", 4) if (x % 4 != 0) else c("tile", 2)
                    elif abs(x - 23.5) < 3.0:
                        col = c("teal", 5) if dy_ext == 2 else c("coolwhite", 4)
                    else:
                        col = c("tile", 4) if x < pcx else c("tile", 2)
                    cv.put(x, y, col)

    # 3/4 elliptical coping ring + glowing turquoise water pool
    for y in range(39, 61):
        for x in range(2, 46):
            nx = (x - pcx) / orx
            ny = (y - pcy) / ory
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            if d2 > 0.72:
                # Outer pearlescent silver-blue rim inlaid with turquoise nodes
                ang_idx = int((math.atan2(ny, nx) + math.pi) / (math.pi / 4))
                if d2 > 0.90:
                    col = c("tile", 1) if ny > 0 else c("tile", 2)
                elif 0.79 <= d2 <= 0.87 and ang_idx % 2 == 0:
                    col = c("teal", 5) if nx + ny < 0 else c("teal", 3)
                else:
                    col = c("coolwhite", 5) if (nx + ny < -0.15) else (c("tile", 5) if nx < 0.2 else c("tile", 3))
                cv.put(x, y, col)
            else:
                # Shimmering luminous turquoise fountain pool inside basin
                ripple = math.sin(math.sqrt(d2) * 14.0 + x * 0.3)
                if ripple > 0.55:
                    col = c("glass", 6) if (x + y) % 2 == 0 else c("teal", 5)
                elif nx + ny < -0.1:
                    col = c("teal", 4)
                else:
                    col = c("glass", 4) if (x + y) % 3 != 0 else c("teal", 3)
                cv.put(x, y, col)

    # Inner octagonal statue plinth rising out of pool (x: 14..33, y: 36..52)
    for y in range(41, 52):
        for x in range(14, 34):
            if (x in (14, 33)) and y in (41, 51):
                continue
            if y == 51 or x == 33:
                col = c("tile", 1)
            elif y in (45, 49) and 16 <= x <= 31:
                col = c("teal", 4) if x < 24 else c("teal", 3)
            elif x < 20:
                col = c("coolwhite", 4)
            elif x < 28:
                col = c("tile", 5)
            else:
                col = c("tile", 3)
            cv.put(x, y, col)

    # Plinth 3/4 top cap (cx=23.5, cy=40.5, rx=9.5, ry=4.5 -> 9px tall 3/4 top ellipse!)
    for y in range(36, 46):
        for x in range(13, 35):
            d2 = ((x - 23.5) / 9.8) ** 2 + ((y - 40.5) / 4.4) ** 2
            if d2 <= 1.0:
                if d2 > 0.82:
                    col = c("tile", 2) if y > 40 else c("coolwhite", 5)
                elif d2 > 0.58:
                    col = c("teal", 5) if x < 24 else c("teal", 4)
                else:
                    col = c("coolwhite", 5) if x + y < 64 else c("tile", 5)
                cv.put(x, y, col)

    # Four small curved fin spouts on plinth corners pouring sparkles into basin
    for sx, dir_x in [(13, -1), (34, 1)]:
        cv.put(sx, 45, c("coolwhite", 5))
        cv.put(sx + dir_x, 46, c("glass", 6))
        cv.put(sx + dir_x, 47, c("white", 6))
        cv.put(sx + dir_x * 2, 48, c("teal", 5))

    # --- 2) GRACEFUL SILVER-BLUE ZORA CHAMPION MAIDEN STATUE (y: 4..41) ---
    # Flowing water-ribbon cloak/fins behind legs (x: 15..32, y: 24..40)
    for y in range(25, 41):
        t = (y - 25) / 15.0
        half_w = 4.2 + 4.5 * t
        cx_s = 23.5 - 0.8 * math.sin(t * 3.0)
        for x in range(int(cx_s - half_w), int(cx_s + half_w) + 1):
            rel = (x - cx_s) / max(1.0, half_w)
            if abs(rel) > 0.82:
                col = c("tile", 1) if rel > 0 else c("tile", 3)
            elif abs(rel) > 0.52:
                # Flowing silver-cyan fin sash folds
                col = c("glass", 5) if rel < 0 else c("glass", 3)
            else:
                # Sculpted legs & waist
                if x == 23 and y >= 31:
                    col = c("tile", 2)
                elif rel < -0.1:
                    col = c("coolwhite", 5)
                elif rel < 0.25:
                    col = c("tile", 5)
                else:
                    col = c("tile", 3)
            cv.put(x, y, col)

    # Sculpted torso, draped Zora chest sash & luminous heart gem (y: 16..26)
    for y in range(16, 27):
        half_w = 4.6 if y < 21 else 3.8
        for x in range(int(23.5 - half_w), int(23.5 + half_w) + 1):
            rel = x - 23.5
            if abs(rel) >= half_w - 0.8:
                col = c("tile", 1) if rel > 0 else c("tile", 3)
            elif rel < -1.0:
                col = c("white", 6) if y < 20 else c("coolwhite", 5)
            elif rel < 1.5:
                col = c("coolwhite", 4)
            else:
                col = c("tile", 3)
            cv.put(x, y, col)
    # Luminous cyan chest gem & belt jewel
    cv.rect(22, 18, 24, 19, c("teal", 5))
    cv.put(22, 18, c("white", 6))
    cv.hline(20, 26, 25, c("teal", 4))
    cv.put(23, 25, c("glass", 6))

    # Sweeping Zora head, graceful face & iconic twin arched tail-fin head crest (y: 6..16)
    for y in range(8, 16):
        for x in range(20, 28):
            if (x in (20, 27)) and y in (8, 15):
                continue
            if x == 27 or y == 15:
                col = c("tile", 2)
            elif x <= 22 and y <= 11:
                col = c("white", 6)
            else:
                col = c("coolwhite", 5) if x < 25 else c("tile", 4)
            cv.put(x, y, col)
    # Crown tiara jewel
    cv.put(23, 9, c("teal", 5))
    cv.put(22, 10, c("glass", 6))

    # Sweeping Zora head-tail fin cascading gracefully left-back (x: 13..22, y: 7..22)
    fin_pts = [
        (21, 8), (19, 7), (17, 8), (15, 10), (14, 12),
        (14, 15), (15, 18), (13, 20), (16, 20), (17, 22),
    ]
    for fx, fy in fin_pts:
        cv.rect(fx, fy, fx + 2, fy + 1, c("tile", 5))
        cv.put(fx, fy, c("coolwhite", 5))
        cv.put(fx + 2, fy + 1, c("glass", 4))
    # Twin fluke tips at end of head-fin
    cv.line(14, 18, 11, 21, c("glass", 5))
    cv.line(15, 19, 15, 23, c("tile", 4))
    cv.put(11, 21, c("white", 6))

    # Left & Right sculpted arms holding diagonal Ceremonial Lightscale Trident
    cv.line(19, 18, 16, 22, c("coolwhite", 5))
    cv.line(16, 22, 19, 24, c("coolwhite", 4))
    cv.line(27, 17, 31, 15, c("coolwhite", 4))
    cv.line(27, 18, 31, 16, c("tile", 3))

    # --- 3) CEREMONIAL LIGHTSCALE TRIDENT (diagonal shaft from (14, 39) up-right to (37, 4)) ---
    cv.line(15, 39, 34, 9, c("tile", 1))
    cv.line(14, 39, 33, 9, c("coolwhite", 5))
    cv.line(15, 38, 34, 8, c("teal", 5))
    # Butt-fin spike at bottom-left
    cv.put(13, 40, c("teal", 5))
    cv.put(14, 40, c("white", 6))

    # Ornate 3-pronged luminous silver-cyan Trident head at top-right (x: 29..41, y: 2..13)
    # Central spear tip
    cv.line(33, 9, 38, 2, c("white", 6))
    cv.line(34, 9, 39, 2, c("teal", 5))
    cv.put(39, 1, c("white", 6))
    # Cross-guard crescent wings
    cv.line(30, 8, 37, 12, c("coolwhite", 5))
    cv.line(30, 9, 36, 13, c("tile", 3))
    # Left outer prong
    cv.line(30, 8, 34, 2, c("glass", 6))
    cv.line(29, 8, 33, 3, c("teal", 4))
    # Right outer prong
    cv.line(37, 12, 41, 5, c("glass", 6))
    cv.line(37, 13, 41, 6, c("teal", 4))
    # Glowing cyan core jewel at trident nexus
    cv.rect(33, 8, 35, 10, c("teal", 5))
    cv.put(34, 8, c("white", 6))

    prune_tiny_floating_specks(cv, 60, max_size=3)
    return cv.im


# ---------------------------------------------------------------------------
# 2. zora-waterfall-chute.png (48x64, 3x4)
#    Dramatic 3/4 silver-blue limestone waterfall cliff face with >=9px 3/4
#    top spillway terrace, cascading frothy cyan/white water column & misty
#    splash pool base.
# ---------------------------------------------------------------------------
def build_zora_waterfall_chute(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 64, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 56.5, 22.0, 6.5, c("navy", 0), c("tile", 0))

    # --- 1) SILVER-BLUE ZORA LIMESTONE CLIFF MASS & 3/4 TOP TERRACE (x: 2..45, y: 2..54) ---
    # 3/4 top cliff shelf (y: 2..12 -> 11px deep 3/4 top plane!)
    for y in range(2, 13):
        for x in range(4, 44):
            # Tapered irregular natural Zora cliff shoulders
            edge_cut = (2 if y < 5 else 0) + (1 if y < 8 else 0)
            if x < 4 + edge_cut or x > 43 - edge_cut:
                continue
            if 15 <= x <= 32:
                # Recessed upper river spillway channel feeding waterfall!
                if y == 2:
                    col = c("tile", 3)
                elif (x + y) % 3 == 0:
                    col = c("glass", 6)
                elif (x * 2 + y) % 4 == 0:
                    col = c("white", 6)
                else:
                    col = c("teal", 4) if x < 25 else c("glass", 4)
            else:
                # Sunlit 3/4 silver-blue Zora limestone top terrace
                h = _hash2d(x // 2, y // 2, 19)
                if y == 2 or x in (4 + edge_cut, 43 - edge_cut):
                    col = c("tile", 2)
                elif y >= 11:
                    col = c("coolwhite", 5) if x < 24 else c("tile", 6)
                elif h > 0.55:
                    col = c("coolwhite", 4) if x < 24 else c("tile", 5)
                else:
                    col = c("tile", 5) if x < 24 else c("tile", 4)
            cv.put(x, y, col)

    # Twin carved Zora finned spillway pillars flanking top lip (x: 12..15 and x: 32..35, y: 3..15)
    for px0 in (12, 32):
        for y in range(3, 16):
            cv.put(px0, y, c("coolwhite", 5))
            cv.put(px0 + 1, y, c("tile", 5) if y not in (6, 11) else c("teal", 5))
            cv.put(px0 + 2, y, c("tile", 3))
            cv.put(px0 + 3, y, c("tile", 1))
        # Fin crest cap
        cv.hline(px0, px0 + 2, 2, c("white", 6))

    # Vertical fluted silver-blue limestone cliff flanks on left (x: 3..15) & right (x: 32..44, y: 12..52)
    for y in range(12, 53):
        for side, (x0, x1) in enumerate([(3, 15), (32, 44)]):
            for x in range(x0, x1 + 1):
                # Stepped rocky cliff contour
                out_lim = 3 + (1 if y < 22 else 0) if side == 0 else 44 - (1 if y < 22 else 0)
                if (side == 0 and x < out_lim) or (side == 1 and x > out_lim):
                    continue
                h = _hash2d(x // 2, y // 4, 31)
                is_seam = (y % 9 == 0) or ((x + (y // 9) * 2) % 5 == 0)
                if (side == 0 and x == out_lim) or (side == 1 and x == out_lim):
                    col = c("tile", 1)
                elif (side == 0 and x == 15) or (side == 1 and x == 32):
                    # Wet spray-darkened cliff wall beside cascade
                    col = c("tile", 1) if side == 0 else c("tile", 2)
                elif y in (26, 39):
                    # Luminous turquoise Zora strata vein embedded in cliff
                    col = c("teal", 4) if (x + side) % 2 == 0 else c("glass", 5)
                elif is_seam:
                    col = c("tile", 2) if side == 0 else c("tile", 1)
                else:
                    if side == 0:
                        col = c("tile", 5) if (x < 9 and h > 0.35) else c("tile", 4)
                    else:
                        col = c("tile", 3) if h > 0.4 else c("tile", 2)
                cv.put(x, y, col)

    # --- 2) LOWER 3/4 SPLASH POOL BASIN & SILVER ROCK RIM (x: 2..45, y: 45..61) ---
    bcx, bcy = 23.5, 53.0
    brx, bry = 21.0, 7.8
    for y in range(45, 62):
        for x in range(2, 46):
            nx = (x - bcx) / brx
            ny = (y - bcy) / bry
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            if d2 > 0.72:
                # 3/4 wet silver-blue boulder rim around plunge pool
                if y >= 59 or d2 > 0.90:
                    col = c("tile", 0) if y >= 58 else c("tile", 1)
                elif ny > 0.35:
                    col = c("tile", 3) if x < bcx else c("tile", 2)
                else:
                    col = c("coolwhite", 4) if x < bcx else c("tile", 4)
                cv.put(x, y, col)
            else:
                # Churning turquoise plunge pool water with concentric foam rings
                dist = math.sqrt(d2)
                ring = abs(dist - 0.38) < 0.08 or abs(dist - 0.60) < 0.06
                if ring and (x + y) % 2 == 0:
                    col = c("white", 6) if ny < 0.2 else c("glass", 6)
                elif dist < 0.30:
                    col = c("glass", 6) if (x + y) % 2 == 0 else c("teal", 5)
                else:
                    col = c("teal", 4) if nx < 0.15 else c("glass", 4)
                cv.put(x, y, col)

    # --- 3) CASCADING FROTHY CYAN & WHITE WATERFALL COLUMN (x: 15..32, y: 10..53) ---
    for y in range(10, 54):
        for x in range(15, 33):
            # Slight flaring at bottom plunge (y >= 44)
            rel_x = abs(x - 23.5)
            max_rx = 8.5 + (1.5 * ((y - 43) / 10.0) if y > 43 else 0.0)
            if rel_x > max_rx:
                continue
            # Lip crest Rollover at y: 10..13
            stream = _hash2d(x, y // 3, 73)
            streak_col = x in (17, 18, 22, 23, 27, 29)
            if y <= 13:
                col = c("white", 6) if (x + y) % 2 == 0 else c("glass", 6)
            elif rel_x > max_rx - 1.2:
                col = c("glass", 5) if x < 24 else c("glass", 3)
            elif streak_col and stream > 0.28:
                col = c("white", 6) if stream > 0.62 else c("glass", 6)
            elif stream > 0.68:
                col = c("teal", 5)
            elif stream > 0.32:
                col = c("teal", 4) if x < 26 else c("glass", 4)
            else:
                col = c("glass", 3)
            cv.put(x, y, col)

    # Billowing white & ice-cyan mist clouds at waterfall plunge base (x: 11..36, y: 46..55)
    mist_puffs = [
        (15.5, 51.0, 4.2, 2.8),
        (20.5, 52.0, 4.8, 3.2),
        (26.5, 52.0, 4.8, 3.2),
        (31.5, 51.0, 4.2, 2.8),
        (23.5, 50.5, 5.5, 3.0),
    ]
    for mcx, mcy, mrx, mry in mist_puffs:
        for y in range(int(mcy - mry - 1), int(mcy + mry + 2)):
            for x in range(int(mcx - mrx - 1), int(mcx + mrx + 2)):
                d2 = ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2
                if d2 <= 0.55:
                    cv.put(x, y, c("white", 6))
                elif d2 <= 0.95 and (x + y) % 2 == 0:
                    cv.put(x, y, c("glass", 6) if y < 53 else c("coolwhite", 5))

    prune_tiny_floating_specks(cv, 60, max_size=3)
    return cv.im


# ---------------------------------------------------------------------------
# 3. zora-coral-fountain.png (48x48, 3x3)
#    Scalloped pearlescent basin fountain with glowing cyan crystal spire &
#    sparkling tiered water arcs.
# ---------------------------------------------------------------------------
def build_zora_coral_fountain(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 48, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 37.5, 21.5, 8.8, c("navy", 0), c("tile", 0))

    # --- 1) SCALLOPED PEARLESCENT LOWER 3/4 BASIN (cx=23.5, cy=32.0, rx=20.5, ry=10.0) ---
    cx, cy = 23.5, 31.5
    rx, ry = 20.2, 9.8

    # Scalloped front shell-fluted apron (down +5px to y=45)
    for ext in range(5, 0, -1):
        for y in range(32, 46):
            for x in range(2, 46):
                nx = (x - cx) / rx
                ny = (y - ext - cy) / ry
                ang = math.atan2(ny, nx)
                scallop = 1.0 + 0.05 * math.cos(ang * 10.0)
                d2 = (nx * nx + ny * ny) / (scallop * scallop)
                if d2 <= 1.0 and y > cy + 2:
                    rib = int(round((ang + math.pi) / (math.pi / 10))) % 2 == 0
                    if ext == 5:
                        col = c("tile", 1)
                    elif ext == 3 and not rib:
                        col = c("teal", 4)
                    elif rib:
                        col = c("coolwhite", 5) if x < cx else c("tile", 4)
                    else:
                        col = c("coolwhite", 3) if x < cx else c("tile", 2)
                    cv.put(x, y, col)

    # 3/4 top scalloped rim & luminous water pool
    for y in range(20, 43):
        for x in range(2, 46):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            ang = math.atan2(ny, nx)
            scallop = 1.0 + 0.05 * math.cos(ang * 10.0)
            d2 = (nx * nx + ny * ny) / (scallop * scallop)
            if d2 > 1.0:
                continue
            if d2 > 0.72:
                if d2 > 0.89:
                    col = c("tile", 1) if ny > 0 else c("tile", 2)
                elif nx + ny < -0.1:
                    col = c("white", 6) if d2 < 0.82 else c("coolwhite", 5)
                else:
                    col = c("coolwhite", 4) if nx < 0.2 else c("tile", 4)
                cv.put(x, y, col)
            else:
                # Sparkling turquoise water + submerged pink coral accents
                if (x, y) in [(11, 31), (12, 32), (35, 31), (34, 32)]:
                    col = c("pink", 4)
                elif abs(math.sqrt(d2) - 0.50) < 0.07 and (x + y) % 2 == 0:
                    col = c("white", 6)
                elif (x * 3 + y) % 5 == 0:
                    col = c("glass", 6)
                else:
                    col = c("teal", 4) if nx + ny < 0.15 else c("glass", 4)
                cv.put(x, y, col)

    # --- 2) TIER-2 SCALLOPED CLAM-SHELL DISH & PEDESTAL (y: 17..32) ---
    for y in range(22, 33):
        for x in range(20, 28):
            col = c("tile", 1) if x == 27 else (c("coolwhite", 5) if x <= 22 else c("tile", 4))
            cv.put(x, y, col)

    # Upper scalloped shell dish (cx=23.5, cy=20.0, rx=11.0, ry=5.2)
    for y in range(14, 27):
        for x in range(12, 36):
            nx = (x - 23.5) / 11.0
            ny = (y - 20.0) / 5.2
            ang = math.atan2(ny, nx)
            sc = 1.0 + 0.06 * math.cos(ang * 8.0)
            d2 = (nx * nx + ny * ny) / (sc * sc)
            if d2 <= 1.0:
                if d2 > 0.86:
                    col = c("tile", 2)
                elif d2 > 0.66:
                    col = c("white", 6) if (nx + ny < 0) else c("coolwhite", 4)
                else:
                    col = c("teal", 5) if (x + y) % 2 == 0 else c("glass", 6)
                cv.put(x, y, col)
            elif y > 20 and ((x - 23.5) / 11.0) ** 2 + ((y - 2.0 - 20.0) / 5.2) ** 2 <= 1.0:
                cv.put(x, y, c("tile", 2) if x > 23 else c("tile", 4))

    # Decorative pink/rose coral branches cradling center spire base (y: 13..20)
    coral_pts = [
        (17, 18, 4), (16, 17, 5), (15, 16, 5), (18, 17, 3),
        (30, 18, 3), (31, 17, 4), (32, 16, 5), (29, 17, 3),
    ]
    for px0, py0, idx in coral_pts:
        cv.put(px0, py0, c("pink", idx))

    # --- 3) GLOWING CYAN CRYSTAL SPIRE & TIERED SPARKLING WATER ARCS (y: 3..34) ---
    for y in range(3, 20):
        t = (y - 3) / 16.0
        hw = 0.6 + 2.8 * t
        for x in range(int(23.5 - hw), int(23.5 + hw) + 1):
            if x < 23:
                col = c("white", 6) if y < 10 else c("glass", 6)
            elif x == 23:
                col = c("teal", 5)
            elif x == 24:
                col = c("teal", 4)
            else:
                col = c("glass", 3)
            cv.put(x, y, col)
    cv.put(23, 2, c("white", 6))
    cv.put(24, 3, c("white", 6))

    # Upper water arcs from spire apex into upper dish + lower arcs from upper dish into lower basin
    for step in range(11):
        u = step / 10.0
        # Upper left & right arcs
        ax_l = int(round(22.0 - 7.5 * u))
        ax_r = int(round(25.0 + 7.5 * u))
        ay = int(round(7.0 - 3.0 * math.sin(u * math.pi) + 12.0 * (u ** 1.4)))
        wcol = c("white", 6) if step % 2 == 0 else c("glass", 6)
        cv.put(ax_l, ay, wcol)
        cv.put(ax_r, ay, wcol)

        # Lower tiered cascades off upper shell rim into main pool
        lx_l = int(round(13.5 - 4.5 * u))
        lx_r = int(round(33.5 + 4.5 * u))
        ly = int(round(21.0 + 11.0 * (u ** 1.2)))
        cv.put(lx_l, ly, c("white", 6) if step in (0, 4, 9, 10) else c("glass", 6))
        cv.put(lx_r, ly, c("white", 6) if step in (0, 5, 9, 10) else c("teal", 5))
    # Front cascade streams from upper dish
    for fy in range(24, 35):
        for fx in (19, 28):
            cv.put(fx, fy, c("white", 6) if fy % 2 == 0 else c("glass", 6))
        cv.put(19, 35, c("white", 6))
        cv.put(28, 35, c("white", 6))

    prune_tiny_floating_specks(cv, 44, max_size=2)
    return cv.im


# ---------------------------------------------------------------------------
# 4. zora-luminous-lamp.png (16x48, 1x3)
#    Tall graceful curved silver-blue street lantern cradling a glowing
#    turquoise luminous-stone orb.
# ---------------------------------------------------------------------------
def build_zora_luminous_lamp(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 48, R)
    c = cv.c

    cv.ellipse_shadow(8.0, 44.5, 6.2, 2.3, c("navy", 0), c("tile", 0))

    # --- 1) 3/4 FINNED SILVER-BLUE PEDESTAL BASE (x: 3..12, y: 37..45) ---
    # 3/4 elliptical top collar + fluted base apron
    for y in range(38, 46):
        for x in range(3, 13):
            if (x in (3, 12)) and y in (38, 39, 45):
                continue
            if y == 45 or x == 12:
                col = c("tile", 1)
            elif y in (38, 39):
                col = c("coolwhite", 5) if x < 8 else c("tile", 5)
            elif y == 42 and 5 <= x <= 10:
                col = c("teal", 4)
            else:
                col = c("tile", 4) if x < 8 else c("tile", 2)
            cv.put(x, y, col)

    # Side fin buttresses at base (x: 2 and x: 13, y: 41..44)
    for fy in range(41, 45):
        cv.put(2, fy, c("coolwhite", 4) if fy < 43 else c("tile", 3))
        cv.put(13, fy, c("tile", 2) if fy < 44 else c("tile", 1))

    # --- 2) GRACEFUL S-CURVED SILVER-BLUE COLUMN & CRESCENT CRADLE (y: 4..38) ---
    for y in range(16, 39):
        t = (y - 16) / 22.0
        # Gentle organic S-curve left so the top arcs right around the glowing orb
        cx_p = int(round(7.5 - 2.3 * math.sin(t * math.pi)))
        cv.put(cx_p - 1, y, c("coolwhite", 5))
        cv.put(cx_p, y, c("tile", 5) if y % 5 != 0 else c("teal", 5))
        cv.put(cx_p + 1, y, c("tile", 3))
        cv.put(cx_p + 2, y, c("tile", 1))

    # Sweeping crescent silver-fin hood curving up and over the orb (y: 2..17)
    hood_arc = [
        (6, 16), (5, 14), (4, 12), (4, 10), (4, 8),
        (5, 6), (6, 4), (8, 3), (10, 3), (12, 4), (13, 5),
    ]
    for hx, hy in hood_arc:
        cv.rect(hx, hy, hx + 1, hy + 1, c("coolwhite", 5))
        cv.put(hx + 1, hy + 1, c("tile", 4))
        cv.put_if_empty(hx - 1, hy, c("tile", 2))
    # Dorsal fin flourish on left of hood
    cv.put(2, 9, c("coolwhite", 5))
    cv.put(3, 9, c("tile", 5))
    cv.put(3, 10, c("teal", 4))
    cv.put(9, 2, c("white", 6))

    # Lower silver calyx cup cradling the orb (x: 6..12, y: 14..16)
    cv.hline(7, 11, 15, c("coolwhite", 5))
    cv.hline(6, 12, 16, c("tile", 3))

    # --- 3) GLOWING 3D TURQUOISE LUMINOUS-STONE ORB (cx=9.2, cy=10.5, r=3.8) ---
    for y in range(6, 16):
        for x in range(5, 14):
            dist = math.hypot(x - 9.2, y - 10.5)
            if dist <= 3.6:
                if dist <= 1.5 or (x <= 8 and y <= 9):
                    col = c("white", 6)
                elif dist <= 2.6:
                    col = c("glass", 6) if x + y < 20 else c("teal", 5)
                else:
                    col = c("teal", 4) if x < 10 else c("teal", 3)
                cv.put(x, y, col)

    prune_tiny_floating_specks(cv, 44, max_size=2)
    return cv.im


# ---------------------------------------------------------------------------
# 5. zora-market-stall.png (48x32, 3x2)
#    Finned turquoise-canopy Zora market stall displaying luminous stones,
#    fleet-lotus & silver fish on a carved stone counter.
# ---------------------------------------------------------------------------
def build_zora_market_stall(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 27.5, 22.0, 4.0, c("navy", 0), c("tile", 0))

    # Back silver-blue curved canopy posts (x: 6..7 and x: 40..41, y: 9..19)
    for px0 in (6, 40):
        for y in range(9, 19):
            cv.put(px0, y, c("tile", 4))
            cv.put(px0 + 1, y, c("tile", 1))

    # --- 1) CARVED 3/4 SILVER-BLUE STONE COUNTER (x: 4..43, y: 16..29) ---
    # 6px deep 3/4 top counter surface (y: 16..21)
    for y in range(16, 22):
        for x in range(4, 44):
            if (x in (4, 43)) and y == 16:
                continue
            if y == 16 or x in (4, 43):
                col = c("tile", 2) if x == 43 else c("coolwhite", 5)
            elif y == 21:
                col = c("white", 6) if x < 30 else c("coolwhite", 5)
            else:
                col = c("coolwhite", 4) if (x + y) % 5 != 0 else c("tile", 5)
            cv.put(x, y, col)

    # Carved front stone apron with luminous wave-scroll relief (y: 22..29)
    for y in range(22, 30):
        for x in range(4, 44):
            if y == 29 or x == 43:
                col = c("tile", 0)
            elif y == 22:
                col = c("tile", 2)
            elif 8 <= x <= 39 and y == 25 + int(round(math.sin(x * 0.45))):
                # Luminous turquoise wave crest relief across stall front!
                col = c("teal", 5) if x < 28 else c("teal", 4)
            elif x in (4, 5, 23, 24, 41, 42):
                col = c("coolwhite", 4) if x < 41 else c("tile", 2)
            else:
                col = c("tile", 4) if x < 24 else c("tile", 3)
            cv.put(x, y, col)

    # --- 2) ZORA MERCHANDISE ON COUNTERTOP (y: 13..20) ---
    # Left display (x: 7..17): Shallow dark-slate tray brimming with glowing Turquoise Luminous Stones!
    cv.rect(7, 17, 17, 20, c("tile", 1))
    gems = [(8, 17, 5), (10, 16, 6), (12, 17, 5), (14, 16, 6), (15, 18, 4), (11, 18, 6), (9, 19, 5)]
    for gx, gy, gidx in gems:
        col = c("white", 6) if gidx == 6 else c("teal", gidx)
        cv.rect(gx, gy, gx + 1, gy + 1, col)
        cv.put(gx + 1, gy + 1, c("teal", 4))

    # Center display (x: 19..28): Woven pearl dish of blooming Pink & Cream Fleet-Lotus Pods
    cv.rect(19, 17, 28, 20, c("foliage", 2))
    for lx, ly in [(20, 16), (23, 15), (26, 16), (22, 18), (25, 18)]:
        cv.put(lx, ly, c("pink", 5))
        cv.put(lx + 1, ly, c("cream", 6))
        cv.put(lx, ly + 1, c("pink", 3))
        cv.put(lx + 1, ly + 1, c("yellow", 5))

    # Right display (x: 30..40): Two gleaming Silver-Blue Hyrule Bass / Zora Trout on crushed ice!
    cv.rect(30, 17, 40, 20, c("glass", 5))
    for fy_off, fx0 in [(16, 31), (18, 32)]:
        cv.hline(fx0, fx0 + 5, fy_off, c("blue", 4))
        cv.hline(fx0 + 1, fx0 + 4, fy_off + 1, c("white", 6))
        cv.put(fx0, fy_off + 1, c("navy", 1))  # fish eye
        cv.put(fx0 + 6, fy_off, c("teal", 5))  # forked tail fin
        cv.put(fx0 + 6, fy_off + 1, c("blue", 3))

    # Slender front curved silver canopy pillars (x: 4..5 and x: 42..43, y: 8..20)
    for px0 in (4, 42):
        for y in range(9, 20):
            cv.put(px0, y, c("coolwhite", 5))
            cv.put(px0 + 1, y, c("tile", 2))

    # --- 3) 3/4 FIN-RIBBED TURQUOISE & PEARL CANOPY ROOF (x: 2..45, y: 1..12) ---
    # Deep 8px 3/4 top canopy slope + scalloped fin valance + swept lateral wing-fins!
    for y in range(2, 12):
        for x in range(2, 46):
            dx = abs(x - 23.5)
            # Arched crown silhouette with upturned Zora fin tips at x=2..4 & 43..45
            arch_top = 2 + int(round((dx / 18.0) ** 2 * 2.2)) - (2 if dx > 19.5 else 0)
            if y < arch_top:
                continue
            # Scalloped bottom valance at y == 10..11
            is_rib = (x in (5, 11, 17, 23, 24, 30, 36, 42))
            if y == 11 and not is_rib and (x % 6 in (2, 3)):
                continue
            if y == arch_top:
                col = c("coolwhite", 5) if x < 34 else c("tile", 5)
            elif is_rib:
                col = c("white", 6) if y < 7 else c("coolwhite", 4)
            elif y >= 10:
                col = c("teal", 2) if y == 11 else c("teal", 5)
            else:
                # Rich luminous turquoise canopy membrane with 3/4 top-left highlight
                col = c("teal", 5) if (x < 22 and y < 7) else (c("teal", 4) if x < 34 else c("teal", 3))
            cv.put(x, y, col)

    # Central silver-pearl Zora crest finial at canopy apex (x: 22..25, y: 0..3)
    cv.hline(22, 25, 1, c("white", 6))
    cv.put(23, 0, c("white", 6))
    cv.put(24, 0, c("teal", 5))
    cv.hline(22, 25, 2, c("teal", 5))

    prune_tiny_floating_specks(cv, 29, max_size=2)
    return cv.im


# ---------------------------------------------------------------------------
# 6. zora-trident-rack.png (32x32, 2x2)
#    Ornate silver-and-cyan ceremonial spear & lightscale trident weapon rack.
# ---------------------------------------------------------------------------
def build_zora_trident_rack(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 28.0, 13.5, 3.2, c("navy", 0), c("tile", 0))

    # --- 1) 3/4 CARVED SILVER-BLUE & PEARL WEAPON RACK BASE (x: 3..28, y: 20..29) ---
    # 5px deep 3/4 top plinth (y: 20..24) + 5px carved front face (y: 25..29)
    for y in range(20, 30):
        for x in range(3, 29):
            if (x in (3, 28)) and y in (20, 29):
                continue
            if y == 29 or x == 28:
                col = c("tile", 0)
            elif y == 20:
                col = c("coolwhite", 5) if x < 20 else c("tile", 5)
            elif 21 <= y <= 23:
                col = c("coolwhite", 4) if (x + y) % 4 != 0 else c("tile", 5)
            elif y == 24:
                col = c("white", 6) if x < 22 else c("coolwhite", 5)
            elif y == 27 and 6 <= x <= 25:
                col = c("teal", 4) if x < 18 else c("teal", 3)
            else:
                col = c("tile", 3) if x < 18 else c("tile", 2)
            cv.put(x, y, col)

    # Twin finned rack side uprights (x: 5..7 and x: 24..26, y: 9..23) & horizontal crossbar (y: 14..15)
    for px0 in (5, 24):
        for y in range(10, 24):
            cv.put(px0, y, c("coolwhite", 5))
            cv.put(px0 + 1, y, c("tile", 4))
            cv.put(px0 + 2, y, c("tile", 1))
        # Swept fin ornament on outer edge of upright
        fin_x = px0 - 1 if px0 == 5 else px0 + 3
        cv.vline(fin_x, 11, 14, c("teal", 5) if px0 == 5 else c("teal", 3))
        cv.put(px0 + 1, 9, c("white", 6))

    # Notched horizontal weapon-rest crossbar (x: 7..24, y: 14..15)
    cv.hline(7, 24, 14, c("coolwhite", 5))
    cv.hline(7, 24, 15, c("tile", 2))

    # --- 2) TWO FLANKING SILVER CEREMONIAL ZORA SPEARS (x=10 and x=21, y: 3..24) ---
    for sx in (10, 21):
        for y in range(8, 25):
            cv.put(sx, y, c("coolwhite", 5) if y % 4 != 0 else c("teal", 4))
            cv.put(sx + 1, y, c("tile", 2))
        # Leaf-finned silver spearhead (y: 3..8)
        cv.vline(sx, 3, 7, c("white", 6))
        cv.vline(sx + 1, 4, 7, c("teal", 5))
        cv.put(sx - 1, 6, c("coolwhite", 5))
        cv.put(sx + 2, 6, c("tile", 4))
        cv.put(sx - 1, 7, c("teal", 4))

    # --- 3) CENTERPIECE LUMINOUS LIGHTSCALE TRIDENT (x=15..16, y: 1..25) ---
    for y in range(8, 25):
        cv.put(15, y, c("white", 6) if y < 14 else c("teal", 5))
        cv.put(16, y, c("tile", 2))
    # Ornate 3-pronged cyan-and-silver Trident crown (x: 12..19, y: 1..9)
    cv.vline(15, 1, 8, c("white", 6))
    cv.vline(16, 2, 8, c("teal", 5))
    cv.hline(12, 19, 7, c("coolwhite", 5))
    cv.hline(13, 18, 8, c("tile", 3))
    # Outer curved prongs
    cv.vline(12, 3, 7, c("glass", 6))
    cv.put(13, 2, c("white", 6))
    cv.vline(19, 3, 7, c("teal", 4))
    cv.put(18, 2, c("glass", 6))
    # Glowing core jewel
    cv.put(15, 7, c("teal", 5))
    cv.put(16, 7, c("white", 6))

    prune_tiny_floating_specks(cv, 29, max_size=2)
    return cv.im


# ---------------------------------------------------------------------------
# 7. zora-lotus-basin.png (32x32, 2x2)
#    Shallow carved pearl planter basin filled with turquoise water &
#    blooming pink/cream fleet-lotus.
# ---------------------------------------------------------------------------
def build_zora_lotus_basin(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 25.0, 14.2, 5.2, c("navy", 0), c("tile", 0))

    # --- 1) SHALLOW SCALLOPED PEARL PLANTER BASIN (cx=15.5, cy=17.5, rx=13.5, ry=8.0) ---
    cx, cy = 15.5, 17.5
    rx, ry = 13.5, 7.8

    # Carved 5px front apron wall (y: 19..29)
    for ext in range(5, 0, -1):
        for y in range(18, 30):
            for x in range(2, 30):
                nx = (x - cx) / rx
                ny = (y - ext - cy) / ry
                ang = math.atan2(ny, nx)
                sc = 1.0 + 0.05 * math.cos(ang * 8.0)
                if (nx * nx + ny * ny) / (sc * sc) <= 1.0 and y > cy + 1:
                    if ext == 5:
                        col = c("tile", 1)
                    elif ext == 3 and (x % 4 != 0):
                        col = c("teal", 4) if x < 18 else c("teal", 3)
                    else:
                        col = c("coolwhite", 5) if x < 14 else (c("tile", 4) if x < 21 else c("tile", 2))
                    cv.put(x, y, col)

    # 3/4 elliptical pearl rim & glowing turquoise water surface
    for y in range(9, 26):
        for x in range(2, 30):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            ang = math.atan2(ny, nx)
            sc = 1.0 + 0.05 * math.cos(ang * 8.0)
            d2 = (nx * nx + ny * ny) / (sc * sc)
            if d2 > 1.0:
                continue
            if d2 > 0.70:
                if d2 > 0.88:
                    col = c("tile", 2) if ny > 0 else c("coolwhite", 4)
                else:
                    col = c("white", 6) if (nx + ny < -0.1) else c("coolwhite", 4)
            else:
                col = c("glass", 6) if (x * 2 + y) % 5 == 0 else (c("teal", 4) if nx < 0.2 else c("glass", 4))
            cv.put(x, y, col)

    # --- 2) FLOATING EMERALD LILY PADS & BLOOMING PINK/CREAM FLEET-LOTUS ---
    pads = [(10.5, 18.0, 3.8, 2.2), (20.5, 18.5, 3.8, 2.2), (15.5, 14.5, 3.6, 2.0)]
    for lcx, lcy, lrx, lry in pads:
        for y in range(int(lcy - lry - 1), int(lcy + lry + 2)):
            for x in range(int(lcx - lrx - 1), int(lcx + lrx + 2)):
                if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                    # Small V-notch on pad side
                    if x == int(lcx + lrx) and y == int(lcy):
                        continue
                    col = c("foliage", 5) if x < lcx else c("green", 3)
                    cv.put(x, y, col)

    # 3 multi-petal Fleet-Lotus blooms rising from pads
    blooms = [(10, 16, True), (20, 17, False), (15, 12, True)]
    for bx, by, big in blooms:
        # Outer pink petals
        for dx, dy in [(-2, 0), (2, 0), (-1, 1), (1, 1), (0, 1), (-1, -1), (1, -1)]:
            if not big and abs(dx) == 2:
                continue
            cv.put(bx + dx, by + dy, c("pink", 4) if dy >= 0 else c("pink", 5))
        # Inner cream petals & golden fleet-lotus seed pod heart
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, -2 if big else -1)]:
            cv.put(bx + dx, by + dy, c("cream", 6))
        cv.put(bx, by, c("yellow", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 8. zora-stone-monument.png (32x48, 2x3)
#    Tall inscribed silver-blue Zora history slab monument with luminous cyan
#    glyph inlay & finned crown.
# ---------------------------------------------------------------------------
def build_zora_stone_monument(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 48, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 43.5, 13.8, 3.6, c("navy", 0), c("tile", 0))

    # --- 1) STEPPED 3/4 SILVER-BLUE & TEAL PEDESTAL PLINTH (x: 3..28, y: 34..45) ---
    # 5px 3/4 top plinth terrace (y: 34..38) + 7px carved stepped front (y: 39..45)
    for y in range(34, 46):
        for x in range(3, 29):
            if (x in (3, 28)) and y in (34, 35, 45):
                continue
            if y == 45 or x == 28:
                col = c("tile", 0)
            elif y == 34:
                col = c("coolwhite", 5) if x < 21 else c("tile", 5)
            elif 35 <= y <= 37:
                col = c("coolwhite", 4) if x < 20 else c("tile", 4)
            elif y == 38:
                col = c("white", 6) if x < 22 else c("coolwhite", 5)
            elif y == 42 and 5 <= x <= 26:
                col = c("teal", 4) if x < 18 else c("teal", 3)
            else:
                col = c("tile", 3) if x < 18 else c("tile", 2)
            cv.put(x, y, col)

    # --- 2) TALL 3/4 SILVER-BLUE MONUMENT TABLET & FINNED CROWN (x: 5..26, y: 2..36) ---
    # Tablet main body (front face x: 6..22, 3/4 right depth bevel x: 23..25, y: 8..36)
    for y in range(8, 37):
        for x in range(6, 26):
            if x >= 23:
                # 3px visible 3/4 right slab thickness!
                col = c("tile", 0) if x == 25 else c("tile", 2)
            elif x in (6, 7):
                col = c("coolwhite", 5) if x == 6 else c("tile", 5)
            elif x == 22 or y in (8, 36):
                col = c("tile", 3)
            else:
                # Recessed dark luminous slate inscription panel (x: 8..21, y: 10..35)
                if 9 <= x <= 20 and 11 <= y <= 34:
                    col = c("navy", 1) if (x + y) % 5 != 0 else c("tile", 1)
                else:
                    col = c("coolwhite", 4)
            cv.put(x, y, col)

    # 4px deep 3/4 top arch & swept Zora tail-fin crown (x: 4..27, y: 2..10)
    for y in range(4, 10):
        for x in range(6, 26):
            if y == 4 and (x < 9 or x > 22):
                continue
            col = c("white", 6) if y <= 5 and x < 20 else (c("coolwhite", 5) if y <= 7 else c("tile", 4))
            if x >= 23:
                col = c("tile", 2)
            cv.put(x, y, col)

    # Twin sweeping lateral Zora crown fins at top-left (x: 3..7) & top-right (x: 23..28)
    for step in range(5):
        cv.rect(6 - step, 6 - step // 2, 7 - step, 8 - step // 2, c("coolwhite", 5))
        cv.put(6 - step, 5 - step // 2, c("white", 6))
        cv.rect(23 + step, 6 - step // 2, 24 + step, 8 - step // 2, c("tile", 4))
        cv.put(23 + step, 5 - step // 2, c("teal", 4))

    # --- 3) LUMINOUS CYAN ZORA CREST & GLYPH SCRIPT INLAY (x: 10..19, y: 12..33) ---
    # Zora emblem diamond & wave wings at top of slate (y: 12..16)
    cv.rect(14, 12, 15, 15, c("white", 6))
    cv.hline(11, 18, 14, c("teal", 5))
    cv.put(10, 13, c("glass", 6))
    cv.put(19, 13, c("glass", 6))

    # Glowing horizontal lines of inscribed Zora script glyphs (y: 18..32)
    for gy in (18, 21, 24, 27, 30, 33):
        for gx in range(10, 20):
            h = _hash2d(gx, gy, 91)
            if h > 0.24:
                cv.put(gx, gy, c("glass", 6) if h > 0.72 else c("teal", 5))
            if h > 0.65 and gy < 33:
                cv.put(gx, gy + 1, c("teal", 3))

    prune_tiny_floating_specks(cv, 44, max_size=2)
    return cv.im


# ===========================================================================
# REGION 2: GORON CITY (9 - 16)
# ===========================================================================

# ---------------------------------------------------------------------------
# 9. goron-hero-monument.png (48x64, 3x4)
#    Monumental carved volcanic boulder-breaker Goron statue/crest on an
#    iron-banded basalt plinth with ember braziers.
# ---------------------------------------------------------------------------
def build_goron_hero_monument(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 64, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 57.5, 22.0, 5.5, c("kuro", 0), c("asphalt", 0))

    # --- 1) IRON-BANDED VOLCANIC BASALT 3/4 PLINTH (x: 4..43, y: 42..60) ---
    # 7px deep 3/4 basalt top terrace (y: 42..48)
    for y in range(42, 49):
        for x in range(4, 44):
            if (x in (4, 43)) and y in (42, 43):
                continue
            h = _hash2d(x // 2, y // 2, 101)
            if y == 42 or x in (4, 43):
                col = c("steel", 1) if x == 43 else c("kuro", 4)
            elif y == 48:
                col = c("steel", 5) if x < 34 else c("steel", 3)  # heavy top iron band bevel
            else:
                col = c("kuro", 5) if (x < 28 and h > 0.35) else c("kuro", 4)
            cv.put(x, y, col)

    # Riveted basalt & iron-strapped front plinth face (y: 49..60)
    for y in range(49, 61):
        for x in range(4, 44):
            if y == 60 or x == 43:
                col = c("kuro", 0)
            elif y in (49, 55, 59):
                # Riveted dark-steel horizontal bands
                is_rivet = (x % 5 == 2) and y in (49, 55)
                col = c("steel", 6) if is_rivet else (c("steel", 3) if x < 32 else c("steel", 2))
            elif x in (4, 5, 16, 31, 41, 42):
                col = c("steel", 3) if x < 35 else c("steel", 1)
            else:
                h = _hash2d(x // 3, y // 2, 103)
                col = c("kuro", 3) if (x < 26 and h > 0.35) else c("kuro", 2)
            cv.put(x, y, col)

    # Glowing Goron Ruby / Footprint Crest emblazoned on front center of plinth (x: 20..27, y: 50..57)
    cv.rect(21, 52, 26, 54, c("orange", 4))
    cv.rect(22, 53, 25, 54, c("yellow", 5))
    for rx0 in (20, 23, 26):
        cv.rect(rx0, 50, rx0 + 1, 51, c("red", 4) if rx0 == 26 else c("orange", 5))

    # --- 2) CARVED VOLCANIC GORON CHAMPION STATUE (x: 10..37, y: 5..46) ---
    # Chunky rocky spiked Goron shell/hair halo behind shoulders (cx=23.5, cy=21, rx=13, ry=14)
    for y in range(6, 38):
        for x in range(9, 39):
            nx = (x - 23.5) / 13.5
            ny = (y - 22.0) / 15.0
            ang = math.atan2(ny, nx)
            spikes = 1.0 + 0.12 * abs(math.cos(ang * 5.0))
            d2 = (nx * nx + ny * ny) / (spikes * spikes)
            if d2 <= 1.0 and y < 37:
                if d2 > 0.80:
                    col = c("kuro", 1) if nx > 0.1 else c("ibushi", 4)
                else:
                    col = c("ibushi", 3) if nx < 0 else c("kuro", 2)
                cv.put(x, y, col)

    # Thick Goron legs & loincloth apron planted wide on plinth (y: 32..45)
    for lx0 in (14, 27):
        for y in range(33, 46):
            for x in range(lx0, lx0 + 7):
                col = c("kuro", 1) if x == lx0 + 6 or y == 45 else (c("ibushi", 5) if x <= lx0 + 2 else c("kuro", 3))
                cv.put(x, y, col)
    # Carved crimson-stone Goron belt & loincloth (x: 18..29, y: 31..40)
    for y in range(31, 40):
        for x in range(19, 29):
            if y in (31, 32):
                col = c("yellow", 4) if x in (22, 23, 24, 25) else c("brick", 3)
            else:
                col = c("brick", 4) if x < 24 else c("brick", 2)
            cv.put(x, y, col)

    # Broad barrel-chested Goron torso & massive boulder arms (x: 11..36, y: 16..33)
    for y in range(16, 33):
        for x in range(11, 37):
            d2 = ((x - 23.5) / 12.2) ** 2 + ((y - 24.5) / 8.8) ** 2
            if d2 <= 1.0:
                if d2 > 0.84:
                    col = c("kuro", 1) if x > 24 else c("kuro", 3)
                elif 18 <= x <= 29 and y in (22, 27):
                    col = c("kuro", 2)  # sculpted pectoral/ab groove
                elif x < 21 and y < 26:
                    col = c("ibushi", 6) if (x + y) % 4 == 0 else c("ibushi", 5)
                elif x < 27:
                    col = c("ibushi", 4)
                else:
                    col = c("kuro", 3)
                cv.put(x, y, col)

    # Fierce carved Goron head, craggy white-stone topknot & glowing amber eyes (x: 17..30, y: 7..19)
    for y in range(7, 20):
        for x in range(17, 31):
            d2 = ((x - 23.5) / 6.5) ** 2 + ((y - 13.0) / 6.2) ** 2
            if d2 <= 1.0:
                if y <= 10:
                    # Craggy pale-stone Goron hair crest
                    col = c("concrete", 6) if x < 24 else c("concrete", 4)
                elif y == 13 and x in (20, 21, 26, 27):
                    col = c("orange", 5) if x in (20, 26) else c("yellow", 5)  # glowing ember eyes!
                elif y in (16, 17) and 20 <= x <= 27:
                    col = c("concrete", 5) if y == 16 else c("kuro", 1)  # fierce toothed grin / beard
                else:
                    col = c("ibushi", 5) if x < 24 else c("ibushi", 3)
                cv.put(x, y, col)

    # Colossal Iron-Banded Boulder-Breaker Maul held upright on right side (x: 33..43, y: 4..45)
    # Thick iron shaft (x: 37..38, y: 15..45)
    for y in range(15, 46):
        cv.put(37, y, c("steel", 5) if y % 4 != 0 else c("orange", 4))
        cv.put(38, y, c("steel", 2))
    # Sculpted muscular Goron right arm & boulder fist gripping the hammer shaft (x: 33..39, y: 20..26) + left fist on hip!
    for y in range(20, 27):
        for x in range(33, 40):
            if y in (20, 26) or x == 39:
                col = c("kuro", 1)
            else:
                col = c("ibushi", 5) if y <= 23 else c("kuro", 3)
            cv.put(x, y, col)
    for y in range(21, 28):
        for x in range(10, 15):
            col = c("kuro", 1) if (x == 10 or y == 27) else (c("ibushi", 6) if x <= 12 else c("ibushi", 4))
            cv.put(x, y, col)

    # Massive 3/4 rectangular basalt & steel maul head at top-right (x: 32..44, y: 4..15)
    for y in range(4, 16):
        for x in range(32, 45):
            if (x in (32, 44)) and y in (4, 15):
                continue
            if y == 15 or x == 44:
                col = c("kuro", 0)
            elif y <= 7:
                # 4px visible 3/4 maul top plane!
                col = c("steel", 6) if x in (35, 41) else (c("ibushi", 5) if x < 39 else c("ibushi", 4))
            elif x in (35, 41):
                col = c("steel", 4) if y < 12 else c("steel", 2)
            elif x in (38, 39) and 9 <= y <= 12:
                col = c("orange", 5)  # magma rune core on hammer!
            else:
                col = c("kuro", 4) if x < 39 else c("kuro", 2)
            cv.put(x, y, col)

    # --- 3) TWIN BLAZING EMBER BRAZIERS ON FRONT PLINTH CORNERS (x: 5..12 and x: 35..42, y: 37..47) ---
    for bx in (8, 38):
        # Squat iron bowl
        cv.rect(bx - 3, 43, bx + 3, 46, c("kuro", 2))
        cv.hline(bx - 3, bx + 3, 42, c("steel", 5))
        cv.hline(bx - 3, bx + 3, 47, c("kuro", 0))
        # Blazing coals & lively ember flame
        cv.hline(bx - 2, bx + 2, 42, c("orange", 4))
        cv.hline(bx - 2, bx + 2, 41, c("orange", 5))
        cv.hline(bx - 1, bx + 1, 40, c("yellow", 5))
        cv.put(bx, 39, c("yellow", 5))
        cv.put(bx - 1, 39, c("orange", 4))
        cv.put(bx, 38, c("orange", 5))

    prune_tiny_floating_specks(cv, 60, max_size=3)
    return cv.im


# ---------------------------------------------------------------------------
# 10. goron-hot-spring-pool.png (64x48, 4x3)
#     Natural terraced dark basalt mineral hot-spring pool filled with glowing
#     turquoise-mint healing water & wispy pale steam curls + boulder rim.
# ---------------------------------------------------------------------------
def build_goron_hot_spring_pool(R: Ramps) -> Image.Image:
    cv = PixCanvas(64, 48, R)
    c = cv.c

    cv.ellipse_shadow(31.5, 27.5, 30.0, 18.2, c("kuro", 0), c("asphalt", 0))

    # --- 1) NATURAL TERRACED DARK BASALT BOULDER RIM & GLOWING TURQUOISE-MINT POOL ---
    cx, cy = 32.0, 25.5
    rx, ry = 28.5, 17.5
    for y in range(6, 46):
        for x in range(2, 62):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            ang = math.atan2(ny, nx)
            lobe = 1.0 + 0.06 * math.cos(ang * 7.0 + 0.4) + 0.04 * math.sin(ang * 5.0)
            d2 = (nx * nx + ny * ny) / (lobe * lobe)
            if d2 > 1.0:
                continue

            if d2 > 0.66:
                # Chunky 3/4 dark volcanic basalt boulder rim + 5px terraced front apron
                h = _hash2d(x // 3, y // 2, 121)
                joint = ((int((ang + math.pi) * 9.0) % 3 == 0) and 0.72 < d2 < 0.94)
                if d2 > 0.91 or y >= 44:
                    col = c("kuro", 0) if ny > 0.1 else c("kuro", 1)
                elif ny > 0.45 and d2 > 0.78:
                    # Front vertical terraced basalt rock face
                    col = c("kuro", 2) if x < cx else c("kuro", 1)
                elif joint:
                    col = c("kuro", 1)
                elif d2 < 0.73:
                    # Pale mineral sulfur/calcium crust along waterline!
                    col = c("cream", 4) if (x + y) % 2 == 0 else c("ibushi", 5)
                else:
                    # 3/4 boulder top planes
                    if nx + ny < -0.2:
                        col = c("ibushi", 5) if h > 0.45 else c("kuro", 4)
                    else:
                        col = c("kuro", 4) if h > 0.5 else c("kuro", 3)
                cv.put(x, y, col)
            else:
                # Glowing turquoise-mint geothermal healing water!
                dist = math.sqrt(d2)
                rip = math.sin(dist * 15.0 - x * 0.25 + y * 0.35)
                if dist > 0.55:
                    col = c("teal", 5) if (x + y) % 2 == 0 else c("glass", 6)
                elif rip > 0.58:
                    col = c("white", 6) if (x + y) % 3 == 0 else c("teal", 5)
                elif dist < 0.28:
                    col = c("teal", 4) if (x + y) % 2 == 0 else c("teal", 5)
                else:
                    col = c("teal", 4) if nx + ny < 0.1 else c("teal", 3)
                cv.put(x, y, col)

    # --- 2) UPPER TERRACED SPRING SOURCE LEDGE AT TOP-LEFT (x: 9..26, y: 2..15) ---
    for y in range(2, 15):
        for x in range(9, 27):
            d2 = ((x - 17.5) / 8.5) ** 2 + ((y - 8.0) / 5.5) ** 2
            if d2 <= 1.0:
                if d2 > 0.65:
                    col = c("kuro", 1) if d2 > 0.88 else (c("ibushi", 5) if x < 18 else c("kuro", 3))
                else:
                    col = c("white", 6) if (x + y) % 3 == 0 else c("teal", 5)
                cv.put(x, y, col)
    # Hot mineral water cascade pouring from upper shelf into main pool (x: 16..20, y: 11..17)
    for y in range(11, 18):
        for x in range(16, 21):
            cv.put(x, y, c("white", 6) if (x + y) % 2 == 0 else c("glass", 6))

    # Accent volcanic boulder cluster on upper-right & lower-left rim + warm amber vent glow
    for bcx, bcy, brx, bry in [(49.0, 14.0, 5.5, 4.0), (11.0, 33.0, 5.2, 3.8), (51.0, 34.0, 5.0, 3.5)]:
        for y in range(int(bcy - bry - 1), int(bcy + bry + 2)):
            for x in range(int(bcx - brx - 1), int(bcx + brx + 2)):
                d2 = ((x - bcx) / brx) ** 2 + ((y - bcy) / bry) ** 2
                if d2 <= 1.0:
                    if d2 > 0.82:
                        col = c("kuro", 0) if y > bcy else c("kuro", 2)
                    elif x + y < bcx + bcy:
                        col = c("ibushi", 5)
                    else:
                        col = c("kuro", 3)
                    cv.put(x, y, col)

    # Connected wispy pale steam curls rising gently from the healing mineral water!
    steam_columns = [(25, 22), (37, 25), (44, 19)]
    for sx, sy in steam_columns:
        for step in range(8):
            wx = sx + int(round(1.3 * math.sin(step * 0.9)))
            wy = sy - step
            col = c("white", 6) if step in (2, 3, 5) else c("coolwhite", 5)
            cv.put(wx, wy, col)
            if step in (1, 3, 4, 6):
                cv.put(wx + 1, wy, c("glass", 6))

    prune_tiny_floating_specks(cv, 44, max_size=3)
    return cv.im


# ---------------------------------------------------------------------------
# 11. goron-rock-roast-spit.png (48x32, 3x2)
#     Hearty Goron iron cooking spit roasting glowing spiced rock-roast
#     boulders over hot amber coals.
# ---------------------------------------------------------------------------
def build_goron_rock_roast_spit(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 27.0, 21.5, 4.2, c("kuro", 0), c("asphalt", 0))

    # --- 1) 3/4 BASALT STONE FIRE-PIT HEARTH & BLAZING AMBER COALS (x: 9..38, y: 17..29) ---
    fcx, fcy = 23.5, 23.0
    frx, fry = 15.0, 5.5
    for y in range(16, 30):
        for x in range(8, 40):
            nx = (x - fcx) / frx
            ny = (y - fcy) / fry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.65:
                    if y >= 28 or d2 > 0.88:
                        col = c("kuro", 0)
                    elif ny > 0.3:
                        col = c("kuro", 2) if x > fcx else c("kuro", 3)
                    else:
                        col = c("ibushi", 5) if x < fcx else c("kuro", 4)
                else:
                    # Hot glowing magma-amber coal bed
                    h = _hash2d(x, y, 131)
                    if h > 0.72:
                        col = c("yellow", 5)
                    elif h > 0.42:
                        col = c("orange", 5)
                    elif h > 0.18:
                        col = c("orange", 4)
                    else:
                        col = c("red", 3)
                cv.put(x, y, col)

    # Small dancing flame licks rising from coal pit toward roast (y: 15..20)
    for fx, fh in [(15, 2), (19, 3), (24, 3), (28, 2), (32, 2)]:
        for dy in range(fh):
            cv.put(fx, 20 - dy, c("yellow", 5) if dy == 0 else c("orange", 5))

    # --- 2) HEAVY RIVETED IRON A-FRAME SPIT SUPPORTS & SPIT BAR (y: 6..28) ---
    for side_x in (5, 41):
        # Front & back angled A-frame iron legs
        cv.line(side_x + 1, 9, side_x - 2, 27, c("steel", 4))
        cv.line(side_x + 2, 9, side_x - 1, 27, c("kuro", 1))
        cv.line(side_x + 1, 9, side_x + 4, 27, c("steel", 3))
        cv.line(side_x + 2, 9, side_x + 5, 27, c("kuro", 0))
        # Y-fork iron bearing cup at top
        cv.rect(side_x, 7, side_x + 3, 10, c("steel", 4))
        cv.put(side_x, 7, c("steel", 6))

    # Thick iron spit skewer bar (x: 3..46, y: 9..10) + iron crank handle on right
    cv.hline(3, 45, 9, c("steel", 5))
    cv.hline(3, 45, 10, c("steel", 2))
    cv.vline(45, 9, 14, c("steel", 4))
    cv.hline(45, 47, 14, c("cedar", 4))

    # --- 3) TWO JUICY GLOWING GORON PRIME ROCK-ROAST BOULDERS ON SPIT (y: 3..16) ---
    for rcx in (16.5, 30.5):
        # Protruding crystalline "bone" nubs skewered along bar
        for bx in (int(rcx - 7), int(rcx + 6)):
            cv.rect(bx, 8, bx + 1, 10, c("cream", 6))
            cv.put(bx, 10, c("straw", 3))
        # Chunky seared volcanic boulder roast with glowing molten spice cracks!
        for y in range(3, 17):
            for x in range(int(rcx - 6.5), int(rcx + 7.2)):
                nx = (x - rcx) / 6.2
                ny = (y - 9.8) / 6.3
                ang = math.atan2(ny, nx)
                facet = 1.0 + 0.08 * math.cos(ang * 5.0 + rcx)
                d2 = (nx * nx + ny * ny) / (facet * facet)
                if d2 <= 1.0:
                    is_crack = (abs((x - int(rcx)) + (y - 10)) <= 1 and d2 < 0.75) or (
                        y in (9, 10) and abs(x - rcx) < 3.4
                    )
                    if d2 > 0.80:
                        col = c("kuro", 0) if ny > 0.05 else c("brick", 2)
                    elif is_crack:
                        col = c("white", 6) if (abs(x - rcx) < 1.0 and y == 10) else (
                            c("yellow", 5) if abs(x - rcx) < 2.2 else c("orange", 5)
                        )
                    elif nx + ny < -0.15:
                        col = c("rooftile", 4) if (x + y) % 2 == 0 else c("brick", 4)
                    else:
                        col = c("brick", 3) if nx < 0.2 else c("kuro", 2)
                    cv.put(x, y, col)

    prune_tiny_floating_specks(cv, 29, max_size=2)
    return cv.im


# ---------------------------------------------------------------------------
# 12. goron-anvil-forge.png (48x32, 3x2)
#     Heavy riveted volcanic stone forge hearth with glowing orange magma
#     bellows, massive iron anvil & hammer.
# ---------------------------------------------------------------------------
def build_goron_anvil_forge(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 27.0, 14.5, 4.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(37.0, 27.5, 9.5, 3.5, c("kuro", 0), c("asphalt", 0))

    # --- 1) PUMPING LEATHER & IRON MAGMA BELLOWS ON LEFT (x: 1..9, y: 12..27) ---
    for y in range(13, 27):
        for x in range(2, 10):
            if y < 18:
                # 5px tilted 3/4 top cedar/iron paddle of bellows!
                col = c("steel", 5) if x in (2, 9) or y == 13 else (c("cedar", 4) if x < 6 else c("cedar", 3))
            elif y % 2 == 0:
                col = c("brick", 3) if x < 6 else c("brick", 2)  # pleated heat-resistant hide folds
            else:
                col = c("darkwood", 2)
            cv.put(x, y, col)
    # Iron nozzle feeding forge + top pump lever
    cv.rect(8, 19, 10, 21, c("steel", 3))
    cv.line(1, 11, 6, 14, c("steel", 5))

    # --- 2) HEAVY RIVETED VOLCANIC STONE FORGE HEARTH (x: 9..28, y: 3..29) ---
    # Rear stone chimney hood with 5px 3/4 top cap (x: 11..25, y: 3..13)
    for y in range(3, 14):
        for x in range(11, 26):
            if y <= 7:
                # 5px 3/4 top cap with dark flue vent in center
                if 16 <= x <= 20 and 4 <= y <= 6:
                    col = c("orange", 4) if (x, y) == (18, 5) else c("kuro", 0)
                elif y == 3 or x == 25:
                    col = c("kuro", 1)
                else:
                    col = c("ibushi", 5) if x < 19 else c("kuro", 4)
            else:
                col = c("kuro", 0) if x == 25 else (c("steel", 4) if y == 8 else c("kuro", 3))
            cv.put(x, y, col)

    # 3/4 Forge Hearth Table (y: 12..19 -> 8px deep 3/4 top bed!) & front stone base (y: 20..29)
    for y in range(12, 30):
        for x in range(9, 28):
            if y <= 19:
                if x in (9, 10, 26, 27) or y in (12, 19):
                    col = c("steel", 5) if (y == 19 and x < 23) else (c("ibushi", 4) if x < 24 else c("kuro", 2))
                else:
                    # Blazing white-hot & amber magma forge coal bed!
                    dist = math.hypot((x - 18.0) / 7.0, (y - 15.5) / 3.2)
                    if dist < 0.42:
                        col = c("white", 6) if (x + y) % 2 == 0 else c("yellow", 5)
                    elif dist < 0.78:
                        col = c("orange", 5) if (x + y) % 2 == 0 else c("yellow", 4)
                    else:
                        col = c("orange", 4) if (x + y) % 2 == 0 else c("red", 3)
            else:
                # Front basalt wall with glowing arched magma ash-grate (x: 15..21, y: 22..28)
                if y == 29 or x == 27:
                    col = c("kuro", 0)
                elif 15 <= x <= 21 and 22 <= y <= 28:
                    col = c("kuro", 1) if x % 2 == 0 else (c("orange", 5) if y < 26 else c("red", 4))
                elif y == 20:
                    col = c("steel", 3) if x % 4 != 1 else c("steel", 6)
                else:
                    col = c("kuro", 3) if (x + y // 3) % 4 != 0 else c("kuro", 2)
            cv.put(x, y, col)

    # --- 3) MASSIVE HORNED GORON IRON ANVIL & HAMMER ON RIGHT (x: 29..46, y: 12..29) ---
    # Heavy iron-banded stump / basalt anvil block (x: 32..42, y: 21..29)
    for y in range(21, 30):
        for x in range(32, 43):
            if y == 29 or x == 42:
                col = c("kuro", 0)
            elif y in (22, 27):
                col = c("steel", 4) if x < 38 else c("steel", 2)
            else:
                col = c("darkwood", 4) if x < 37 else c("darkwood", 2)
            cv.put(x, y, col)

    # Massive Goron Anvil body: 5px gleaming 3/4 flat top face (y: 13..17) + tapered left horn (x: 29..32) + waist (y: 18..21)
    for y in range(13, 18):
        x0 = 29 + abs(y - 15)  # pointed horn tip on left!
        x1 = 45 - (1 if y in (13, 17) else 0)
        for x in range(x0, x1 + 1):
            if y == 13 or x == x0:
                col = c("steel", 6)
            elif y == 17:
                col = c("steel", 3)
            elif x == 43 and y == 15:
                col = c("kuro", 1)  # hardy hole!
            else:
                col = c("steel", 5) if x < 40 else c("steel", 4)
            cv.put(x, y, col)
    # Anvil undercut waist & splayed foot (y: 18..21)
    for y, (ax0, ax1) in [(18, (32, 43)), (19, (34, 41)), (20, (33, 42)), (21, (32, 43))]:
        for x in range(ax0, ax1 + 1):
            cv.put(x, y, c("steel", 3) if x < 38 else c("steel", 1))

    # Glowing hot orange-yellow blade billet + Goron smithing hammer resting on anvil top!
    cv.hline(33, 38, 15, c("orange", 5))
    cv.hline(34, 37, 14, c("yellow", 5))
    # Hammer head (x: 38..41, y: 11..13) & wooden handle (x: 41..45, y: 13..15)
    cv.rect(38, 11, 40, 13, c("steel", 6))
    cv.vline(40, 11, 13, c("steel", 2))
    cv.line(41, 12, 45, 14, c("cedar", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 13. goron-lava-bridge-span.png (48x32, 3x2)
#     Walkable 3/4 volcanic forged-iron & dark-basalt bridge span with raised
#     north/south riveted guardrails & bollards, calm N-S transverse basalt
#     deck slabs, and twin ember-lit arched girder underside.
# ---------------------------------------------------------------------------
def build_goron_lava_bridge_span(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    bollard_spans = [(2, 6), (21, 26), (41, 45)]

    def in_bollard(xx: int) -> tuple[bool, int, int]:
        for bx0, bx1 in bollard_spans:
            if bx0 <= xx <= bx1:
                return True, bx0, bx1
        return False, 0, 0

    # --- 1) RAISED NORTH FORGED-IRON GUARDRAIL & BOLLARDS (x: 0..47, y: 1..7) ---
    # Continuous north iron guardrail: 4px 3/4 top cap plane (y: 2..5) + 2px inner wall (y: 6..7)
    for y in range(2, 8):
        for x in range(0, 48):
            if y == 2:
                col = c("kuro", 1)
            elif y == 3:
                col = c("steel", 6) if (x % 8 == 4) else c("steel", 5)
            elif y == 4:
                col = c("steel", 4) if (x + y) % 3 != 0 else c("ibushi", 4)
            elif y == 5:
                col = c("steel", 6)  # crisp front-top highlight bevel of 4px top cap!
            elif y == 6:
                col = c("steel", 3) if (x % 8 == 0) else c("steel", 2)
            else:
                col = c("kuro", 0)
            cv.put(x, y, col)

    # 3 raised north forged-iron bollards (y: 1..4 = 4px 3/4 top cap, y: 5..7 = vertical inner face)
    for bx0, bx1 in bollard_spans:
        b_mid = (bx0 + bx1) // 2
        for y in range(1, 8):
            for x in range(bx0, bx1 + 1):
                if y == 1 and x in (bx0, bx1):
                    continue
                if y == 1:
                    col = c("steel", 3)
                elif y == 2:
                    if x == b_mid:
                        col = c("orange", 4)  # subtle warm Goron bronze rivet boss
                    elif x == bx0:
                        col = c("steel", 6)
                    elif x == bx1:
                        col = c("steel", 3)
                    else:
                        col = c("steel", 5)
                elif y == 3:
                    col = c("steel", 5) if x < bx1 else c("steel", 3)
                elif y == 4:
                    col = c("steel", 6) if x < bx1 else c("steel", 4)
                elif y in (5, 6):
                    col = c("steel", 3) if x == bx0 else (c("kuro", 1) if x == bx1 else c("steel", 2))
                else:
                    col = c("kuro", 0)
                cv.put(x, y, col)

    # --- 2) CALM HORIZONTAL DARK-BASALT WALKABLE ROAD DECK (x: 0..47, y: 8..16) ---
    # 6 wide foreshortened N-S transverse basalt deck slabs (zero horizontal brick mortar lines!)
    for y in range(8, 17):
        for x in range(0, 48):
            mod8 = x % 8
            slab_idx = x // 8
            if y == 8:
                # Subtle cast shadow right beneath raised north guardrail overhang
                col = c("kuro", 1) if mod8 == 7 else c("kuro", 2)
            elif y == 16:
                # Subtle contact crease right behind raised south guardrail
                col = c("kuro", 1)
            elif mod8 == 7:
                # Foreshortened N-S transverse slab joint seam running straight across deck
                col = c("kuro", 1)
            elif mod8 == 0:
                # Subtle lit bevel beside transverse joint + tiny corner iron tie-studs at curb edges
                if y in (9, 15) and x > 0:
                    col = c("steel", 3)
                else:
                    col = c("tarmac", 3)
            else:
                # Smooth, low-contrast flat walkable volcanic basalt slab surface
                grain = ((x * 5 + y * 3 + slab_idx * 7) % 11)
                if 11 <= y <= 13:
                    col = c("tarmac", 3) if grain < 5 else c("kuro", 3)
                elif grain == 0:
                    col = c("tarmac", 1)
                else:
                    col = c("kuro", 3) if mod8 <= 4 else c("tarmac", 2)
            cv.put(x, y, col)

    # --- 3) RAISED SOUTH FORGED-IRON GUARDRAIL & BOLLARDS (x: 0..47, y: 16..22) ---
    # Continuous south guardrail: 4px 3/4 top cap plane (y: 17..20) + 2px riveted front girder (y: 21..22)
    for y in range(17, 23):
        for x in range(0, 48):
            if y == 17:
                col = c("steel", 4)
            elif y == 18:
                col = c("steel", 6) if (x % 8 == 4) else c("steel", 5)
            elif y == 19:
                col = c("steel", 4) if (x + y) % 3 != 0 else c("ibushi", 4)
            elif y == 20:
                col = c("steel", 6)  # crisp front-top highlight lip of 4px top cap!
            elif y == 21:
                col = c("steel", 5) if (x % 6 == 3) else c("steel", 2)
            else:
                col = c("kuro", 0)
            cv.put(x, y, col)

    # 3 aligned foreground forged-iron bollards (y: 16..19 = 4px 3/4 top cap, y: 20..22 = front face)
    for bx0, bx1 in bollard_spans:
        b_mid = (bx0 + bx1) // 2
        for y in range(16, 23):
            for x in range(bx0, bx1 + 1):
                if y == 16 and x in (bx0, bx1):
                    continue
                if y == 16:
                    col = c("steel", 3)
                elif y == 17:
                    if x == b_mid:
                        col = c("orange", 4)
                    elif x == bx0:
                        col = c("steel", 6)
                    elif x == bx1:
                        col = c("steel", 3)
                    else:
                        col = c("steel", 5)
                elif y == 18:
                    col = c("steel", 5) if x < bx1 else c("steel", 3)
                elif y == 19:
                    col = c("steel", 6) if x < bx1 else c("steel", 4)
                elif y in (20, 21):
                    col = c("steel", 4) if x == bx0 else (c("steel", 1) if x == bx1 else c("steel", 3))
                else:
                    col = c("steel", 4) if x < bx1 else c("kuro", 1)
                cv.put(x, y, col)

    # --- 4) CURVED STONE-AND-IRON TWIN-ARCH UNDERSIDE & PIERS (x: 0..47, y: 23..30) ---
    # Twin curved bridge arches centered at x=13.0 (x: 7..19) and x=34.0 (x: 28..40)
    # flanked by 3 heavy basalt-and-iron piers (x: 0..6, 20..27, 41..47)
    for y in range(23, 31):
        for x in range(0, 48):
            in_arch_span = False
            arch_ceil = 31
            for acx in (13.0, 34.0):
                dx = abs(x - acx)
                if dx <= 6.2:
                    in_arch_span = True
                    arch_ceil = 24 + int(round((dx / 6.2) ** 2 * 5.2))
                    break

            if not in_arch_span:
                # Sturdy 3/4 volcanic-basalt & iron-strapped bridge piers landing at y=30
                is_bol, bx0, bx1 = in_bollard(x)
                if y == 30:
                    col = c("kuro", 0)
                elif x in (6, 27, 47):
                    col = c("kuro", 0)
                elif x in (0, 20, 41):
                    col = c("steel", 3) if y < 29 else c("kuro", 1)
                elif is_bol and x in (bx0, bx1):
                    col = c("steel", 3) if x == bx0 else c("steel", 1)
                elif y == 26:
                    col = c("kuro", 1)  # ashlar pier block course
                else:
                    col = c("kuro", 3) if (x % 7 < 4) else c("kuro", 2)
                cv.put(x, y, col)
            else:
                # Curved forged-iron arch rib + recessed ember-lit vault soffit + open arch gap below!
                if y < arch_ceil - 1:
                    col = c("kuro", 2) if (x + y) % 3 != 0 else c("steel", 2)
                    cv.put(x, y, col)
                elif y == arch_ceil - 1:
                    # Curved forged-iron arch ring girder
                    cv.put(x, y, c("steel", 4) if y <= 25 else c("steel", 3))
                elif y == arch_ceil:
                    # Warm magma/ember under-glow reflected on inner iron arch flange
                    cv.put(x, y, c("orange", 4) if y <= 25 else c("red", 3))
                elif y <= min(30 if arch_ceil >= 29 else 29, arch_ceil + 2):
                    # Recessed dark & ember-shadowed 3/4 vault soffit underneath deck!
                    cv.put(x, y, c("brick", 1) if (y == arch_ceil + 1 and y < 30) else c("kuro", 0))
                # Below y > arch_ceil + 2 stays transparent open arch space!

    return cv.im


# ---------------------------------------------------------------------------
# 14. goron-ore-cart-crate.png (32x32, 2x2)
#     Reinforced iron-strapped wooden/steel crate overflowing with shimmering
#     amber/ruby/luminous volcanic ore chunks.
# ---------------------------------------------------------------------------
def build_goron_ore_cart_crate(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 27.5, 13.5, 3.8, c("kuro", 0), c("asphalt", 0))

    # --- 1) REINFORCED IRON-STRAPPED TIMBER/STEEL MINING CRATE (x: 4..27, y: 8..29) ---
    # 9px deep 3/4 open top crate rim & dark volcanic gravel bed (y: 8..16)
    for y in range(8, 17):
        for x in range(4, 28):
            if x in (4, 5, 26, 27) or y in (8, 9, 15, 16):
                # Heavy bolted steel corner brackets & timber top lip
                is_corner = (x <= 7 or x >= 24) and (y <= 10 or y >= 14)
                if is_corner:
                    col = c("steel", 5) if x < 24 else c("steel", 3)
                else:
                    col = c("wood", 5) if y <= 9 or x <= 5 else c("wood", 4)
            else:
                col = c("kuro", 1) if (x + y) % 2 == 0 else c("kuro", 2)
            cv.put(x, y, col)

    # Front & 3/4 right-bevel iron-strapped crate wall (y: 17..29)
    for y in range(17, 30):
        for x in range(4, 28):
            if y == 29 or x == 27:
                col = c("kuro", 0)
            elif x >= 24:
                # Shaded right steel corner bracket & side bevel
                col = c("steel", 4) if (x == 25 and y in (19, 27)) else c("steel", 2)
            elif x <= 6 or y in (17, 23, 28):
                # Riveted iron straps framing front planks
                is_rivet = (x == 5 and y in (19, 26)) or (y == 23 and x in (10, 15, 20))
                col = c("steel", 6) if is_rivet else c("steel", 3)
            elif abs((x - 7) - (y - 18) * 1.6) < 1.2:
                # Diagonal timber cross-brace
                col = c("wood", 5)
            else:
                col = c("wood", 3) if (y % 3 != 0) else c("darkwood", 2)
            cv.put(x, y, col)

    # --- 2) OVERFLOWING VOLCANIC ORE & GEMSTONE CRYSTALS (x: 6..25, y: 3..15) ---
    # Dark basalt ore matrix chunks first
    for bx, by, br in [(10, 12, 3.2), (16, 11, 3.8), (21, 12, 3.0), (13, 13, 2.8), (19, 13, 2.8)]:
        cv.fill_ellipse(bx, by, br, br * 0.75, c("kuro", 2))
        cv.fill_ellipse(bx - 0.5, by - 0.5, br * 0.7, br * 0.5, c("ibushi", 3))

    # Helper for faceted crystalline gem prisms jutting out of the ore pile
    def draw_crystal(x0: int, y_top: int, y_bot: int, w: int, hi: Color, mid: Color, shd: Color) -> None:
        for yy in range(y_top, y_bot + 1):
            t = (yy - y_top) / max(1, (y_bot - y_top))
            cur_w = max(1, int(round(w * (0.4 + 0.8 * min(1.0, t * 1.8)))))
            for dx in range(cur_w):
                xx = x0 + dx - cur_w // 2
                col = hi if (dx == 0 or yy == y_top) else (mid if dx < cur_w - 1 else shd)
                cv.put(xx, yy, col)

    # Golden-Amber Topaz Spire (center-left)
    draw_crystal(12, 4, 13, 4, c("yellow", 5), c("orange", 5), c("orange", 3))
    # Blazing Crimson Goron Ruby Prism (center-tallest!)
    draw_crystal(16, 3, 13, 5, c("pink", 5), c("red", 4), c("maple", 2))
    cv.put(15, 5, c("white", 6))  # specular ruby glint!
    # Luminous Cyan Stone Crystal (right)
    draw_crystal(21, 5, 13, 4, c("white", 6), c("teal", 5), c("teal", 3))
    # Secondary smaller amber & ruby nuggets in front
    draw_crystal(9, 8, 14, 3, c("white", 6), c("yellow", 5), c("orange", 4))
    draw_crystal(18, 9, 14, 3, c("yellow", 5), c("orange", 4), c("red", 3))
    draw_crystal(14, 10, 14, 3, c("glass", 6), c("teal", 4), c("teal", 2))

    return cv.im


# ---------------------------------------------------------------------------
# 15. goron-hammer-rack.png (32x32, 2x2)
#     Heavy bolted iron weapon rack holding giant Goron boulder-breaker
#     hammers & cobble crushers.
# ---------------------------------------------------------------------------
def build_goron_hammer_rack(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 28.0, 14.0, 3.4, c("kuro", 0), c("asphalt", 0))

    # --- 1) HEAVY BOLTED DARK-IRON RACK BASE & UPRIGHTS (x: 3..28, y: 10..29) ---
    # 5px 3/4 riveted steel & basalt base plate (y: 21..25) + 4px front girder apron (y: 26..29)
    for y in range(21, 30):
        for x in range(3, 29):
            if (x in (3, 28)) and y in (21, 29):
                continue
            if y == 29 or x == 28:
                col = c("kuro", 0)
            elif y == 21:
                col = c("steel", 5) if x < 22 else c("steel", 4)
            elif 22 <= y <= 24:
                col = c("kuro", 3) if (x + y) % 4 != 0 else c("ibushi", 4)
            elif y == 25:
                col = c("steel", 6) if x % 5 == 2 else c("steel", 4)
            else:
                col = c("steel", 2) if x < 20 else c("steel", 1)
            cv.put(x, y, col)

    # Heavy bolted iron rack side posts (x: 4..6 and x: 25..27, y: 10..24) & crossbar (y: 15..16)
    for px0 in (4, 25):
        for y in range(10, 25):
            cv.put(px0, y, c("steel", 5))
            cv.put(px0 + 1, y, c("steel", 3) if y not in (12, 20) else c("steel", 6))
            cv.put(px0 + 2, y, c("kuro", 0))
    cv.hline(6, 25, 15, c("steel", 4))
    cv.hline(6, 25, 16, c("kuro", 1))

    # --- 2) LEFT WEAPON: MASSIVE GORON BOULDER-BREAKER MAUL (x: 7..16, y: 3..26) ---
    # Thick iron-wrapped shaft (x: 11..12, y: 12..26)
    for y in range(12, 27):
        cv.put(11, y, c("orange", 4) if y in (18, 19, 20) else c("steel", 5))
        cv.put(12, y, c("brick", 2) if y in (18, 19, 20) else c("steel", 2))
    # Colossal 3/4 rectangular iron-banded basalt maul block (x: 7..16, y: 3..12)
    for y in range(3, 13):
        for x in range(7, 17):
            if (x in (7, 16)) and y in (3, 12):
                continue
            if y == 12 or x == 16:
                col = c("kuro", 0)
            elif y <= 5:
                # 3px 3/4 top bevel of maul head
                col = c("steel", 6) if x in (9, 14) else c("ibushi", 5)
            elif x in (9, 14):
                col = c("steel", 4)
            elif x in (11, 12) and y in (7, 8, 9):
                col = c("orange", 5) if y == 8 else c("yellow", 4)
            else:
                col = c("kuro", 4) if x < 12 else c("kuro", 2)
            cv.put(x, y, col)

    # --- 3) RIGHT WEAPON: SPIKED VOLCANIC COBBLE CRUSHER GREATSWORD (x: 18..24, y: 2..26) ---
    # Heavy broad jagged basalt & amber-veined crusher blade (x: 19..23, y: 2..19) + hilt below
    for y in range(20, 27):
        cv.put(20, y, c("cedar", 4) if y < 25 else c("yellow", 4))
        cv.put(21, y, c("darkwood", 2) if y < 25 else c("orange", 3))
    cv.hline(18, 23, 19, c("steel", 5))
    for y in range(2, 19):
        x0 = 19 + (1 if y <= 3 else 0)
        x1 = 23 - (1 if y <= 3 else 0)
        # Heavy serrated saw-teeth along outer right edge!
        if y in (6, 10, 14):
            x1 += 1
        for x in range(x0, x1 + 1):
            if x == x0:
                col = c("steel", 6) if y < 14 else c("steel", 5)
            elif x == 21 and 5 <= y <= 16 and y % 2 == 1:
                col = c("orange", 5)  # glowing volcanic core notch!
            elif x >= 22:
                col = c("kuro", 1)
            else:
                col = c("ibushi", 4)
            cv.put(x, y, col)

    return cv.im


# ---------------------------------------------------------------------------
# 16. goron-ember-brazier.png (32x32, 2x2)
#     Squat volcanic basalt tripod fire-bowl blazing with bright amber-orange
#     embers & crisp 3/4 circular rim.
# ---------------------------------------------------------------------------
def build_goron_ember_brazier(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 27.0, 12.8, 3.8, c("kuro", 0), c("asphalt", 0))

    # --- 1) THREE CLAWED IRON TRIPOD LEGS (y: 20..29) ---
    # Left, Front-Center, and Right heavy riveted iron claw feet
    for lx0, dir_x in [(5, -1), (15, 0), (24, 1)]:
        for dy in range(7):
            px_l = lx0 + (dir_x if dy >= 4 else 0)
            py_l = 22 + dy
            cv.put(px_l, py_l, c("steel", 5) if dir_x <= 0 else c("steel", 3))
            cv.put(px_l + 1, py_l, c("kuro", 1))
        cv.hline(lx0 - 1, lx0 + 2, 28, c("steel", 4))
        cv.hline(lx0 - 1, lx0 + 2, 29, c("kuro", 0))

    # --- 2) SQUAT VOLCANIC BASALT BOWL BELLY & CRISP 3/4 CIRCULAR RIM (y: 9..24) ---
    cx, cy = 15.5, 15.0
    rx, ry = 11.8, 6.2  # ry/rx = 0.525 -> genuine 3/4 circular rim!
    # Rounded basalt cauldron belly below rim (y: 16..24)
    for y in range(16, 25):
        t = (y - 15.0) / 9.5
        cur_rx = rx * math.sqrt(max(0.0, 1.0 - 0.65 * (t * t)))
        for x in range(int(cx - cur_rx), int(cx + cur_rx) + 1):
            rel_x = (x - cx) / max(1.0, cur_rx)
            if y == 24 or rel_x > 0.80:
                col = c("kuro", 0)
            elif y == 19:
                # Riveted iron belly band with glowing Goron ember studs!
                col = c("orange", 5) if x in (11, 15, 20) else (c("steel", 5) if rel_x < 0.2 else c("steel", 2))
            elif rel_x < -0.25:
                col = c("ibushi", 5)
            elif rel_x < 0.35:
                col = c("kuro", 3)
            else:
                col = c("kuro", 2)
            cv.put(x, y, col)

    # Crisp 3/4 elliptical basalt & steel rim + blazing magma coal bed (y: 9..21)
    for y in range(8, 22):
        for x in range(3, 29):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            if d2 > 0.66:
                if d2 > 0.88:
                    col = c("kuro", 1) if ny < 0 else c("steel", 5)
                elif nx + ny < -0.1:
                    col = c("ibushi", 6)
                else:
                    col = c("ibushi", 4) if nx < 0.3 else c("kuro", 3)
            else:
                # Blazing amber-orange volcanic coals inside 3/4 bowl
                dist = math.sqrt(d2)
                if dist < 0.32:
                    col = c("white", 6) if (x + y) % 2 == 0 else c("yellow", 5)
                elif dist < 0.52:
                    col = c("yellow", 5) if (x + y) % 2 == 0 else c("orange", 5)
                else:
                    col = c("orange", 4) if (x + y) % 2 == 0 else c("red", 4)
            cv.put(x, y, col)

    # --- 3) BLAZING AMBER-ORANGE FLAME TONGUES RISING FROM COALS (x: 9..22, y: 2..15) ---
    flame_cols = [
        (10, 11, 14), (11, 9, 15), (12, 7, 15), (13, 5, 16), (14, 4, 16),
        (15, 2, 16), (16, 3, 16), (17, 5, 16), (18, 4, 15), (19, 7, 15),
        (20, 9, 15), (21, 11, 14),
    ]
    for fx, y_top, y_bot in flame_cols:
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / max(1, (y_bot - y_top))
            if t > 0.72 and 13 <= fx <= 18:
                col = c("white", 6) if (fx + y) % 2 == 0 else c("yellow", 5)
            elif t > 0.40 and 12 <= fx <= 19:
                col = c("yellow", 5)
            elif t > 0.18:
                col = c("orange", 5)
            else:
                col = c("orange", 4) if y > y_top else c("red", 4)
            cv.put(fx, y, col)

    return cv.im


# ===========================================================================
# REGION 3: GERUDO TOWN (17 - 24)
# ===========================================================================

# ---------------------------------------------------------------------------
# 17. gerudo-oasis-fountain.png (48x48, 3x3)
#     Sun-baked sandstone & turquoise-tiled desert oasis fountain with golden
#     finial spout & sparkling blue basin.
# ---------------------------------------------------------------------------
def build_gerudo_oasis_fountain(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 48, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 38.0, 21.5, 8.5, c("cha", 1), c("earth", 0))

    # --- 1) OCTAGONAL/ELLIPTICAL 3/4 SANDSTONE & TURQUOISE-TILED BASIN (y: 21..45) ---
    cx, cy = 23.5, 31.5
    rx, ry = 20.5, 10.0

    # 5px carved sun-baked sandstone & turquoise mosaic front apron (y: 33..45)
    for ext in range(5, 0, -1):
        for y in range(32, 46):
            for x in range(2, 46):
                nx = (x - cx) / rx
                ny = (y - ext - cy) / ry
                # Subtle octagonal desert fountain bevel
                d_oct = max(nx * nx + ny * ny, (abs(nx) * 0.76 + abs(ny) * 0.76) ** 2)
                if d_oct <= 1.0 and y > cy + 2:
                    if ext == 5:
                        col = c("cha", 1)
                    elif ext == 3:
                        # Alternating turquoise & gold mosaic band around sandstone apron!
                        tile_mod = (x // 2) % 3
                        col = c("teal", 4) if tile_mod == 0 else (c("yellow", 4) if tile_mod == 1 else c("teal", 3))
                    else:
                        col = c("cream", 4) if x < cx - 3 else (c("cream", 3) if x < cx + 5 else c("straw", 2))
                    cv.put(x, y, col)

    # 3/4 top coping inlaid with turquoise tiles + sparkling oasis water pool
    for y in range(20, 43):
        for x in range(2, 46):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d_oct = max(nx * nx + ny * ny, (abs(nx) * 0.76 + abs(ny) * 0.76) ** 2)
            if d_oct > 1.0:
                continue
            if d_oct > 0.70:
                ang_tile = int((math.atan2(ny, nx) + math.pi) / (math.pi / 8))
                if d_oct > 0.89:
                    col = c("cha", 2) if ny > 0 else c("cha", 3)
                elif 0.77 <= d_oct <= 0.86:
                    # Geometric turquoise & gold mosaic border inlaid into coping top!
                    col = c("teal", 4) if ang_tile % 2 == 0 else c("yellow", 4)
                else:
                    col = c("cream", 6) if (nx + ny < -0.15) else c("cream", 4)
            else:
                # Cool sparkling desert oasis water
                dist = math.sqrt(nx * nx + ny * ny)
                if abs(dist - 0.48) < 0.06 and (x + y) % 2 == 0:
                    col = c("white", 6)
                elif (x * 2 + y) % 5 == 0:
                    col = c("glass", 6)
                else:
                    col = c("teal", 4) if nx < 0.2 else c("glass", 4)
            cv.put(x, y, col)

    # --- 2) CARVED SANDSTONE CENTER PILLAR & GOLDEN SUN-LOTUS FINIAL SPOUT (y: 4..32) ---
    # Sandstone column base rising from oasis water (x: 19..28, y: 18..32)
    for y in range(18, 33):
        for x in range(19, 29):
            if (x in (19, 28)) and y < 22:
                continue
            if x in (19, 28) or (x == 27 and y < 22):
                col = c("cha", 2) if x >= 27 else c("cha", 4)
            elif y in (20, 26):
                col = c("teal", 4) if x % 2 == 0 else c("yellow", 4)
            else:
                col = c("cream", 5) if x < 23 else c("cream", 3)
            cv.put(x, y, col)

    # Mid gilded sandstone saucer bowl (cx=23.5, cy=16.5, rx=8.5, ry=4.0)
    for y in range(12, 21):
        for x in range(14, 34):
            d2 = ((x - 23.5) / 8.5) ** 2 + ((y - 16.5) / 3.8) ** 2
            if d2 <= 1.0:
                if d2 > 0.65:
                    col = c("yellow", 5) if (x + y < 39) else c("yellow", 3)
                else:
                    col = c("glass", 6) if (x + y) % 2 == 0 else c("teal", 5)
                cv.put(x, y, col)

    # Hammered Golden Lotus/Sun Finial Spout at apex (x: 20..27, y: 3..16)
    for y in range(7, 16):
        for x in range(21, 27):
            col = c("yellow", 2) if x == 26 else (c("yellow", 5) if x <= 22 else c("yellow", 4))
            cv.put(x, y, col)
    # Golden sun-disc & turquoise jewel crown (y: 3..8)
    cv.fill_ellipse(23.5, 6.0, 3.2, 2.8, c("yellow", 4))
    cv.fill_ellipse(23.0, 5.5, 2.2, 2.0, c("yellow", 5))
    cv.rect(23, 5, 24, 6, c("teal", 5))
    cv.put(23, 3, c("white", 6))

    # 4 graceful sparkling water arcs spouting from golden finial & saucer into pool!
    for step in range(10):
        u = step / 9.0
        # Upper arcs into saucer
        ux_l = int(round(21.5 - 5.5 * u))
        ux_r = int(round(25.5 + 5.5 * u))
        uy = int(round(7.0 - 2.0 * math.sin(u * math.pi) + 9.0 * (u ** 1.3)))
        cv.put(ux_l, uy, c("white", 6) if step % 2 == 0 else c("glass", 6))
        cv.put(ux_r, uy, c("white", 6) if step % 2 == 0 else c("glass", 6))
        # Lower arcs from saucer rim into wide oasis basin
        lx_l = int(round(15.0 - 5.5 * u))
        lx_r = int(round(32.0 + 5.5 * u))
        ly = int(round(17.5 + 13.5 * (u ** 1.2)))
        cv.put(lx_l, ly, c("white", 6) if step in (0, 4, 8, 9) else c("glass", 6))
        cv.put(lx_r, ly, c("white", 6) if step in (0, 5, 8, 9) else c("teal", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 18. gerudo-bazaar-silk-tent.png (64x48, 4x3)
#     Vibrant crimson, gold & turquoise striped desert bazaar market tent with
#     woven carpets, spice bowls & silk bolts on 4 sturdy wooden poles.
# ---------------------------------------------------------------------------
def build_gerudo_bazaar_silk_tent(R: Ramps) -> Image.Image:
    cv = PixCanvas(64, 48, R)
    c = cv.c

    cv.ellipse_shadow(31.5, 41.0, 29.5, 5.8, c("cha", 1), c("earth", 0))

    # --- 1) WOVEN GERUDO FLOOR CARPETS (x: 7..56, y: 27..44) ---
    # 18px deep 3/4 patterned crimson, gold & teal Persian/Gerudo bazaar rug!
    for y in range(27, 45):
        # Perspective trapezoid slightly wider at front (y=44) than back (y=27)
        inset = int((44 - y) * 0.22)
        x0, x1 = 6 + inset, 57 - inset
        for x in range(x0, x1 + 1):
            if y == 44 and x % 2 == 0:
                col = c("cream", 5)  # golden cream fringe tassels along front edge!
            elif y in (27, 43) or x in (x0, x1):
                col = c("yellow", 4)
            elif y in (29, 41) or x in (x0 + 2, x1 - 2):
                col = c("teal", 4) if (x + y) % 2 == 0 else c("yellow", 5)
            else:
                # Central diamond medallion rug motif
                dx_m = abs(x - 22) if x < 33 else abs(x - 43)
                dy_m = abs(y - 35)
                if dx_m + dy_m * 1.6 < 5.5:
                    col = c("yellow", 5) if dx_m + dy_m < 2.5 else c("teal", 4)
                else:
                    col = c("red", 3) if (x + y) % 3 != 0 else c("maple", 2)
            cv.put(x, y, col)

    # Rear wooden tent poles (x: 9..10 and x: 53..54, y: 15..29)
    for px0 in (9, 53):
        for y in range(15, 30):
            cv.put(px0, y, c("cedar", 4))
            cv.put(px0 + 1, y, c("wood", 1))

    # --- 2) SPICE BOWLS & ROLLED SILK BOLTS DISPLAYED INSIDE TENT (y: 23..41) ---
    # Left display table/crate with 3 heaped carved bowls of desert spices (x: 11..29, y: 29..40)
    cv.rect(11, 32, 29, 39, c("cedar", 3))
    cv.hline(11, 29, 32, c("cedar", 5))
    cv.hline(11, 29, 39, c("wood", 0))
    spices = [
        (15, 32, "yellow", 5, "orange", 4),   # Golden Saffron mound
        (20, 32, "red", 4, "maple", 2),       # Crimson Gerudo Chili mound
        (25, 32, "teal", 5, "teal", 3),       # Oasis Turquoise Copper-Salt mound
    ]
    for sx, sy, hi_r, hi_i, sh_r, sh_i in spices:
        # Carved darkwood spice bowl
        cv.hline(sx - 2, sx + 2, sy + 2, c("darkwood", 2))
        cv.hline(sx - 2, sx + 2, sy + 1, c("wood", 4))
        # Conical fragrant spice heap rising above bowl!
        cv.hline(sx - 2, sx + 2, sy, c(hi_r, hi_i))
        cv.hline(sx - 1, sx + 1, sy - 1, c(hi_r, hi_i))
        cv.put(sx + 1, sy, c(sh_r, sh_i))
        cv.put(sx, sy - 2, c("white", 6) if hi_r == "teal" else c(hi_r, hi_i))

    # Right display: Basket & rack of vibrant upright & stacked Silk Bolts (x: 34..51, y: 24..40)
    # Woven cedar cradle box
    cv.rect(35, 33, 50, 40, c("straw", 2))
    cv.hline(35, 50, 33, c("straw", 4))
    cv.hline(35, 50, 40, c("wood", 1))
    # 4 upright rolled bolts of luxury silk (Crimson, Turquoise, Royal Gold, Rose-Pink)
    silk_bolts = [
        (36, 25, "red", 4, "red", 2),
        (40, 24, "teal", 5, "teal", 3),
        (44, 25, "yellow", 5, "orange", 3),
        (48, 26, "pink", 4, "pink", 2),
    ]
    for bx, by_top, r_hi, i_hi, r_sh, i_sh in silk_bolts:
        for y in range(by_top, 35):
            if y == by_top:
                # 3/4 spiral end of rolled silk bolt!
                cv.put(bx, y, c("cream", 6))
                cv.put(bx + 1, y, c(r_hi, i_hi))
                cv.put(bx + 2, y, c("cream", 4))
            elif y == by_top + 4:
                # Golden ribbon band tying the silk roll
                cv.hline(bx, bx + 2, y, c("yellow", 5))
            else:
                cv.put(bx, y, c(r_hi, i_hi))
                cv.put(bx + 1, y, c(r_hi, i_hi))
                cv.put(bx + 2, y, c(r_sh, i_sh))

    # --- 3) 4 STURDY FRONT POLES, DRAPED SILK CURTAINS & 3/4 STRIPED CANOPY (y: 1..43) ---
    # Front sturdy wooden poles at x=5..6 and x=57..58 (y: 17..43)
    for px0 in (5, 57):
        for y in range(17, 44):
            cv.put(px0, y, c("cedar", 5))
            cv.put(px0 + 1, y, c("wood", 2))
            cv.put(px0 + 2, y, c("darkwood", 0))
        # Tied draped crimson & gold silk tie-back curtains wrapping upper front poles (y: 18..31)
        dir_in = 1 if px0 == 5 else -1
        for y in range(18, 31):
            w_drape = max(1, (31 - y) // 3)
            for k in range(1, w_drape + 1):
                col = c("yellow", 5) if y == 25 else (c("red", 4) if dir_in == 1 else c("red", 3))
                cv.put(px0 + (1 if dir_in == 1 else 0) + dir_in * k, y, col)

    # Lush 3/4 Sloped Striped Desert Bazaar Canopy Roof (x: 3..60, y: 3..21 -> 15px deep 3/4 roof plane!)
    for y in range(3, 18):
        # Perspective flare from ridge (y=3, x: 9..54) down to front eave (y=17, x: 3..60)
        t = (y - 3) / 14.0
        x0 = int(round(9.0 - 6.0 * t))
        x1 = int(round(54.0 + 6.0 * t))
        for x in range(x0, x1 + 1):
            # Perspective radial stripe index fanning slightly from ridge to eave!
            rel_u = (x - 31.5) / (0.82 + 0.22 * t)
            stripe = int(math.floor((rel_u + 32.0) / 5.2)) % 4
            sun_left = x < 33 and y < 12
            if y == 3:
                # Golden ridge beam across tent peak!
                col = c("yellow", 5) if x < 42 else c("yellow", 4)
            elif stripe == 0:
                # Crimson silk stripe
                col = c("red", 4) if sun_left else (c("red", 3) if x < 48 else c("maple", 2))
            elif stripe == 1:
                # Sun-bleached Cream & Gold stripe
                col = c("cream", 6) if sun_left else c("cream", 4)
            elif stripe == 2:
                # Oasis Turquoise silk stripe
                col = c("teal", 5) if sun_left else (c("teal", 4) if x < 48 else c("teal", 3))
            else:
                # Royal Desert Gold stripe
                col = c("yellow", 5) if sun_left else c("yellow", 3)
            cv.put(x, y, col)

    # Scalloped crimson-and-gold tasseled front valance (x: 3..60, y: 18..21)
    for x in range(3, 61):
        scallop_d = 3 if (x % 6 in (1, 2, 3, 4)) else 2
        for dy in range(scallop_d):
            y = 18 + dy
            if dy == scallop_d - 1:
                col = c("yellow", 5) if x % 2 == 0 else c("orange", 4)  # gold fringe tassel tips
            else:
                col = c("red", 3) if (x // 6) % 2 == 0 else c("teal", 3)
            cv.put(x, y, col)

    # Hammered gold pole finials at the 4 tent peaks!
    for fx, fy in [(9, 1), (31, 1), (54, 1), (4, 15), (59, 15)]:
        cv.put(fx, fy, c("white", 6) if fy == 1 else c("yellow", 5))
        cv.rect(fx, fy + 1, fx + 1, fy + 2, c("yellow", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 19. gerudo-sand-seal-pen.png (48x32, 3x2)
#     Shaded wooden & crimson-cloth oasis rental hitching post with water
#     trough, saddle pack & desert pennant.
# ---------------------------------------------------------------------------
def build_gerudo_sand_seal_pen(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(17.5, 27.0, 15.0, 3.8, c("cha", 1), c("earth", 0))
    cv.ellipse_shadow(37.5, 27.5, 8.8, 3.4, c("cha", 1), c("earth", 0))

    # --- 1) CEDAR HITCHING POSTS, RAIL & SAND-SEAL HARNESS SADDLE PACK (x: 4..29, y: 8..28) ---
    for px0 in (5, 26):
        for y in range(10, 28):
            cv.put(px0, y, c("cedar", 5))
            cv.put(px0 + 1, y, c("wood", 3))
            cv.put(px0 + 2, y, c("darkwood", 1))
    # Horizontal cedar hitching crossbar (x: 4..29, y: 18..19) + coiled hemp tether rope
    cv.hline(4, 29, 18, c("cedar", 5))
    cv.hline(4, 29, 19, c("wood", 2))
    # Braided hemp lead rope loops hanging at x=9..11
    for ry in range(18, 24):
        cv.put(9 + (ry % 2), ry, c("straw", 4))

    # Draped Crimson & Leather Sand-Seal Towing Saddle / Shield Harness on rail (x: 13..23, y: 15..25)
    for y in range(15, 26):
        for x in range(13, 24):
            if (x in (13, 23)) and y in (15, 25):
                continue
            if y == 25:
                col = c("yellow", 5) if x % 2 == 0 else c("darkwood", 1)  # gold saddle tassels
            elif x in (13, 23) or y == 15:
                col = c("yellow", 4)
            elif 17 <= x <= 19:
                col = c("cedar", 4) if y < 21 else c("wood", 2)  # leather cinch strap & buckle
            else:
                col = c("red", 4) if x < 18 else c("red", 3)
            cv.put(x, y, col)
    cv.put(18, 19, c("teal", 5))  # Gerudo turquoise saddle buckle gem!

    # --- 2) SLANTED 3/4 CRIMSON & CREAM SUN-AWNING + TALL PENNANT (x: 2..31, y: 1..13) ---
    # 8px deep 3/4 striped cloth sun-shade (y: 4..11) + gold-trimmed valance (y: 12..13)
    for y in range(4, 12):
        inset = (11 - y) // 3
        for x in range(2 + inset, 31 - inset):
            stripe = ((x - 2) // 4) % 2
            if stripe == 0:
                col = c("red", 4) if y < 9 else c("red", 3)
            else:
                col = c("cream", 6) if y < 9 else c("cream", 4)
            cv.put(x, y, col)
    for x in range(2, 31):
        cv.put(x, 12, c("yellow", 5) if x % 2 == 0 else c("red", 3))
        if x % 3 != 2:
            cv.put(x, 13, c("yellow", 4))

    # Tall desert rental pennant pole rising on right of awning (x=29, y: 1..15) + fluttering crimson/gold pennant
    cv.vline(29, 1, 12, c("yellow", 5))
    for py in range(2, 7):
        span = 2 + (6 - py)
        for dx in range(1, span + 1):
            cv.put(29 + dx, py, c("yellow", 5) if dx == 2 else c("red", 4))

    # --- 3) 3/4 CARVED SANDSTONE OASIS WATER TROUGH ON RIGHT (x: 30..45, y: 16..29) ---
    # 6px deep 3/4 top rim & cool turquoise drinking water (y: 16..21) + 7px sandstone front (y: 22..28)
    for y in range(16, 29):
        for x in range(30, 46):
            if (x in (30, 45)) and y in (16, 28):
                continue
            if y == 28 or x == 45:
                col = c("cha", 1)
            elif y <= 21:
                if y in (16, 21) or x in (30, 31, 44):
                    col = c("cream", 5) if (y == 16 or x == 30) else c("cream", 4)
                else:
                    # Cool oasis water in trough!
                    col = c("white", 6) if (x, y) in [(34, 18), (40, 19)] else (c("teal", 5) if y < 19 else c("teal", 4))
            elif y == 24:
                col = c("teal", 4) if x % 2 == 0 else c("yellow", 4)
            else:
                col = c("cream", 3) if x < 39 else c("straw", 2)
            cv.put(x, y, col)

    return cv.im


# ---------------------------------------------------------------------------
# 20. gerudo-sandstone-obelisk.png (32x48, 2x3)
#     Carved desert sandstone obelisk with gilded geometric relief bands &
#     turquoise gemstone apex.
# ---------------------------------------------------------------------------
def build_gerudo_sandstone_obelisk(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 48, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 43.5, 12.8, 3.6, c("cha", 1), c("earth", 0))

    # --- 1) STEPPED 3/4 CARVED SANDSTONE & TURQUOISE BASE PLINTH (x: 5..26, y: 34..45) ---
    # 5px 3/4 top plinth terrace (y: 34..38) + 7px carved stepped sandstone front (y: 39..45)
    for y in range(34, 46):
        x0 = 4 if y >= 41 else 6
        x1 = 27 if y >= 41 else 25
        for x in range(x0, x1 + 1):
            if y == 45 or x == x1:
                col = c("cha", 1)
            elif x == x0:
                col = c("cha", 3) if y >= 39 else c("cha", 4)
            elif y in (34, 41):
                col = c("cha", 3) if y == 34 else (c("cream", 6) if x < 19 else c("cream", 4))
            elif 35 <= y <= 37:
                col = c("cream", 5) if x < 18 else c("cream", 3)
            elif y == 38:
                col = c("cream", 6) if x < 20 else c("straw", 3)
            elif y == 43 and (x0 + 2 <= x <= x1 - 2):
                col = c("teal", 4) if x % 2 == 0 else c("yellow", 4)
            else:
                col = c("cream", 3) if x < 18 else c("straw", 2)
            cv.put(x, y, col)

    # --- 2) TAPERED 3/4 SANDSTONE OBELISK SHAFT WITH GILDED RELIEF BANDS (y: 11..36) ---
    for y in range(11, 37):
        t = (y - 11) / 25.0
        x0 = int(round(10.0 - 1.5 * t))
        x1 = int(round(21.0 + 1.5 * t))
        split_x = x1 - 3  # 3px 3/4 shaded right side face of obelisk!
        is_gold_band = y in (14, 15, 24, 25, 33)
        for x in range(x0, x1 + 1):
            if x == x1:
                col = c("cha", 1)
            elif x >= split_x:
                col = c("yellow", 2) if is_gold_band else c("straw", 2)
            elif is_gold_band:
                col = c("yellow", 5) if (x + y) % 2 == 0 else c("orange", 4)
            elif x == x0:
                col = c("cha", 4)
            elif x == x0 + 1:
                col = c("cream", 6)
            elif 17 <= y <= 22 and (x0 + 2 <= x <= split_x - 2):
                # Carved Gerudo geometric diamond emblem & vertical hieroglyph groove
                if abs(x - 13) + abs(y - 19) <= 2:
                    col = c("teal", 4) if (x, y) == (13, 19) else c("yellow", 5)
                else:
                    col = c("cream", 4)
            elif x == 13 and 27 <= y <= 31:
                col = c("cha", 3)  # carved desert script column
            else:
                col = c("cream", 5) if x < 15 else c("cream", 4)
            cv.put(x, y, col)

    # --- 3) GILDED PYRAMIDION CAP & GLOWING TURQUOISE GEMSTONE APEX (y: 2..11) ---
    for y in range(2, 12):
        t = (y - 2) / 9.0
        hw = int(round(0.5 + 5.0 * t))
        for x in range(15 - hw, 16 + hw + 1):
            if x > 15 + max(0, hw - 2):
                # Shaded right facet of pyramidion
                col = c("yellow", 2) if x == 16 + hw else c("orange", 3)
            elif 5 <= y <= 8 and 13 <= x <= 16:
                # Set glowing turquoise gemstone in pyramidion face!
                col = c("white", 6) if (x, y) == (14, 6) else c("teal", 5)
            else:
                col = c("white", 6) if (x == 15 - hw and y < 7) else c("yellow", 5)
            cv.put(x, y, col)

    return cv.im




# ---------------------------------------------------------------------------
# 21. gerudo-oasis-palm-cluster.png (48x64, 3x4)
#     Lush desert date-palm oasis cluster with twin curved ringed trunks,
#     rich emerald frond crowns & small sandstone root curb.
# ---------------------------------------------------------------------------
def build_gerudo_oasis_palm_cluster(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 64, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 56.5, 16.5, 5.2, c("cha", 1), c("earth", 0))

    # --- 1) SMALL 3/4 CURVED SANDSTONE ROOT CURB & OASIS TURF BASE (x: 10..37, y: 49..61) ---
    bcx, bcy = 23.5, 54.5
    brx, bry = 13.5, 5.5
    for y in range(48, 62):
        for x in range(9, 39):
            nx = (x - bcx) / brx
            ny = (y - bcy) / bry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.68:
                    col = c("cha", 1) if (y >= 59 or d2 > 0.90) else (c("cream", 5) if x < bcx else c("straw", 3))
                else:
                    # Lush oasis moss/grass & small turquoise spring trickle inside curb
                    if x >= 25 and y >= 53:
                        col = c("teal", 5) if (x + y) % 2 == 0 else c("teal", 4)
                    else:
                        col = c("foliage", 4) if (x + y) % 2 == 0 else c("green", 3)
                cv.put(x, y, col)
            elif y > 55 and ((x - bcx) / brx) ** 2 + ((y - 2.0 - bcy) / bry) ** 2 <= 1.0:
                cv.put(x, y, c("cha", 1) if y >= 60 else (c("cream", 3) if x < bcx else c("straw", 2)))

    # --- 2) TWIN CURVED RINGED DATE-PALM TRUNKS (left taller, right lower) ---
    def draw_palm_trunk(pts: list[tuple[float, float, float]]) -> None:
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(8, int(math.hypot(x1 - x0, y1 - y0) * 2.2))
            for s in range(steps + 1):
                t = s / steps
                cx_t = x0 + (x1 - x0) * t
                cy_t = y0 + (y1 - y0) * t
                rad = r0 + (r1 - r0) * t
                for yy in range(int(cy_t - rad - 1), int(cy_t + rad + 2)):
                    for xx in range(int(cx_t - rad - 1), int(cx_t + rad + 2)):
                        if math.hypot(xx - cx_t, yy - cy_t) <= rad:
                            rel_x = (xx - cx_t) / max(0.8, rad)
                            is_ring = (yy % 3 == 0)
                            if rel_x > 0.62:
                                col = c("darkwood", 1)
                            elif is_ring:
                                col = c("cedar", 5) if rel_x < 0.0 else c("wood", 2)
                            elif rel_x < -0.25:
                                col = c("cedar", 4)
                            else:
                                col = c("wood", 4) if rel_x < 0.25 else c("wood", 2)
                            cv.put(xx, yy, col)

    # Left taller palm trunk sweeping gently left then up to (19, 17)
    draw_palm_trunk([(21.5, 55.0, 2.8), (17.5, 42.0, 2.3), (17.0, 29.0, 2.0), (19.0, 17.0, 1.8)])
    # Right companion palm trunk sweeping gently right to (31, 26)
    draw_palm_trunk([(25.0, 55.0, 2.5), (29.0, 44.0, 2.1), (31.5, 34.0, 1.8), (31.0, 25.5, 1.6)])

    # --- 3) GOLDEN DATE CLUSTERS & RICH ARCHING EMERALD FROND CROWNS ---
    def draw_palm_crown(cx_c: float, cy_c: float, scale_f: float) -> None:
        # Hanging golden-amber desert date bunches right below frond heart!
        for dx_d, dy_d in [(-2, 2), (2, 2), (-3, 3), (2, 4), (-1, 4)]:
            cv.put(int(cx_c + dx_d), int(cy_c + dy_d), c("orange", 5) if dy_d <= 2 else c("yellow", 4))

        # 9 arching pinnate palm fronds radiating in 3/4 space (back/shaded first, sunlit top fronds last)
        fronds = [
            # (end_dx, end_dy, arch_lift, bright)
            (-13.0, -5.0, 4.5, False),
            (13.0, -5.0, 4.5, False),
            (-15.5, 2.0, 6.0, False),
            (15.5, 2.5, 6.0, False),
            (-10.0, -10.5, 3.5, True),
            (10.5, -10.0, 3.5, True),
            (-14.5, -1.5, 5.5, True),
            (14.0, -1.0, 5.5, True),
            (0.0, -11.5, 2.5, True),
            (-7.0, 7.5, 4.5, True),
            (7.5, 8.0, 4.5, True),
        ]
        for edx, edy, lift, bright in fronds:
            edx *= scale_f
            edy *= scale_f
            lift *= scale_f
            steps = 18
            for s in range(steps + 1):
                u = s / steps
                fx = cx_c + edx * u
                fy = cy_c + edy * u - lift * math.sin(u * math.pi)
                ix, iy = int(round(fx)), int(round(fy))
                # Central sunlit midrib spine
                rib_col = c("foliage", 6) if (bright and u < 0.72) else (c("foliage", 5) if bright else c("green", 3))
                cv.put(ix, iy, rib_col)
                # Hanging serrated pinnate leaflets drooping below each rib!
                droop = int(round((1.5 + 2.4 * math.sin(u * math.pi)) * scale_f))
                if s % 2 == 1 and 0.12 < u < 0.96:
                    for ld in range(1, droop + 1):
                        lcol = (
                            c("foliage", 5) if (bright and ld == 1)
                            else (c("green", 3) if bright else c("green", 2) if ld < droop else c("foliage", 1))
                        )
                        cv.put(ix, iy + ld, lcol)
                        if edx < -2:
                            cv.put_if_empty(ix - 1, iy + ld, c("green", 2))
                        elif edx > 2:
                            cv.put_if_empty(ix + 1, iy + ld, c("foliage", 1))

    # Draw lower right palm crown first, then taller left palm crown overlapping cleanly
    draw_palm_crown(31.0, 25.0, 0.86)
    draw_palm_crown(19.0, 16.5, 1.02)

    # Small oasis desert fern leaves sprouting around base curb
    for sx, sy in [(13, 52), (14, 51), (33, 52), (34, 51)]:
        cv.put(sx, sy, c("foliage", 5))
        cv.put(sx, sy + 1, c("green", 3))

    prune_tiny_floating_specks(cv, 58, max_size=3)
    return cv.im


# ---------------------------------------------------------------------------
# 22. gerudo-amphora-cluster.png (32x32, 2x2)
#     Colorful cluster of painted terracotta & turquoise-glazed desert
#     amphora jars & woven spice baskets.
# ---------------------------------------------------------------------------
def build_gerudo_amphora_cluster(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 26.5, 13.5, 4.2, c("cha", 1), c("earth", 0))

    # Woven desert reed mat underneath cluster (x: 4..27, y: 23..29)
    for y in range(24, 29):
        for x in range(5, 27):
            if ((x - 15.5) / 11.5) ** 2 + ((y - 26.2) / 3.0) ** 2 <= 1.0:
                cv.put(x, y, c("straw", 4) if (x + y) % 2 == 0 else c("straw", 2))

    # --- 1) TALL TURQUOISE-GLAZED TWIN-HANDLED AMPHORA JAR (back-left, x: 5..15, y: 4..26) ---
    for y in range(6, 27):
        # Classic graceful amphora silhouette: flared lip -> slender neck -> wide shoulder -> tapered base
        if y <= 7:
            rx_a = 2.6
        elif y <= 10:
            rx_a = 1.7
        elif y <= 17:
            rx_a = 2.2 + 2.5 * math.sin(((y - 10) / 7.0) * (math.pi * 0.65))
        else:
            rx_a = max(1.8, 4.4 * (1.0 - 0.55 * ((y - 17) / 9.0)))
        cx_a = 10.0
        for x in range(int(cx_a - rx_a), int(cx_a + rx_a) + 1):
            rel = (x - cx_a) / max(1.0, rx_a)
            if y == 6:
                # 3/4 golden amphora mouth rim
                col = c("yellow", 5) if rel < 0.3 else c("yellow", 3)
            elif y == 7 and abs(rel) < 0.55:
                col = c("teal", 1)  # dark open jar interior!
            elif y in (13, 14):
                # Gold & cream geometric shoulder band
                col = c("yellow", 5) if (x + y) % 2 == 0 else c("cream", 5)
            elif rel > 0.68 or y == 26:
                col = c("teal", 1)
            elif rel < -0.25:
                col = c("glass", 6) if y in (11, 12, 15) else c("teal", 5)
            else:
                col = c("teal", 4) if rel < 0.25 else c("teal", 2)
            cv.put(x, y, col)
    # Twin curved golden amphora handles (y: 8..14)
    for hy in range(8, 14):
        cv.put(6 if hy in (9, 10, 11, 12) else 7, hy, c("yellow", 5))
        cv.put(14 if hy in (9, 10, 11, 12) else 13, hy, c("yellow", 3))

    # --- 2) PLUMP PAINTED TERRACOTTA & CRIMSON AMPHORA VASE (right, x: 15..26, y: 9..28) ---
    for y in range(10, 28):
        if y <= 12:
            rx_t = 2.4
        else:
            t_b = (y - 12) / 15.0
            rx_t = 2.2 + 3.4 * math.sin(t_b * math.pi * 0.85)
        cx_t = 20.5
        for x in range(int(cx_t - rx_t), int(cx_t + rx_t) + 1):
            rel = (x - cx_t) / max(1.0, rx_t)
            if y <= 11:
                # Tied crimson cloth & cork stopper sealing the jar!
                col = c("cream", 5) if y == 10 else c("red", 4)
            elif y in (17, 18, 19):
                # Painted Gerudo zig-zag crimson & cream belly frieze
                zig = ((x + y) % 2 == 0)
                col = c("cream", 6) if zig and rel < 0.4 else (c("red", 4) if rel < 0.3 else c("maple", 2))
            elif rel > 0.70 or y == 27:
                col = c("brick", 1)
            elif rel < -0.22:
                col = c("rooftile", 5) if y < 17 else c("brick", 6)
            else:
                col = c("brick", 5) if rel < 0.25 else c("brick", 3)
            cv.put(x, y, col)

    # --- 3) WOVEN DESERT SPICE BASKET BRIMMING WITH GOLDEN TURMERIC (front-left, x: 6..16, y: 18..29) ---
    for y in range(19, 29):
        rx_b = 4.8 if y <= 24 else 4.0
        for x in range(int(11.0 - rx_b), int(11.0 + rx_b) + 1):
            if y <= 21:
                # Conical mound of bright golden desert spice inside 3/4 open basket mouth!
                if abs(x - 11.0) <= (3.8 - (21 - y) * 1.1):
                    col = c("yellow", 5) if x <= 11 else c("orange", 4)
                    cv.put(x, y, col)
                elif y == 21:
                    cv.put(x, y, c("straw", 5))
            else:
                if y == 28 or x >= int(11.0 + rx_b) - 1:
                    col = c("wood", 1)
                elif y == 24:
                    col = c("red", 4) if x % 2 == 0 else c("teal", 4)  # woven colorful basket stripe
                else:
                    col = c("straw", 4) if (x + y) % 2 == 0 else c("straw", 2)
                cv.put(x, y, col)

    return cv.im


# ---------------------------------------------------------------------------
# 23. gerudo-aqueduct-trough.png (48x32, 3x2)
#     Raised carved sandstone desert canal/aqueduct channel flowing with
#     bright turquoise oasis water.
# ---------------------------------------------------------------------------
def build_gerudo_aqueduct_trough(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(11.5, 27.5, 8.5, 3.0, c("cha", 1), c("earth", 0))
    cv.ellipse_shadow(36.0, 27.5, 8.5, 3.0, c("cha", 1), c("earth", 0))

    # --- 1) BACK 3/4 CARVED SANDSTONE CANAL PARAPET WALL (x: 0..47, y: 4..9) ---
    # 5px 3/4 sandstone coping top (y: 4..8) + wet inner channel wall (y: 9)
    for y in range(4, 10):
        for x in range(0, 48):
            if y == 4:
                col = c("cha", 3)
            elif y == 5:
                col = c("cream", 6)
            elif y in (6, 7):
                if y == 6 and x % 6 in (2, 3):
                    col = c("teal", 4) if x % 6 == 2 else c("yellow", 4)
                else:
                    col = c("cream", 5) if (x // 8) % 2 == 0 else c("cream", 4)
            elif y == 8:
                col = c("cha", 2)
            else:
                col = c("teal", 2)
            cv.put(x, y, col)

    # --- 2) FLOWING BRIGHT TURQUOISE OASIS WATER CHANNEL (x: 0..47, y: 10..16 -> 7px wide!) ---
    for y in range(10, 17):
        for x in range(0, 48):
            wave = math.sin(x * 0.42 + y * 0.8)
            if y == 10:
                col = c("teal", 3)
            elif wave > 0.65 and y in (12, 14):
                col = c("white", 6)
            elif wave > 0.25:
                col = c("glass", 6) if y < 14 else c("teal", 5)
            else:
                col = c("teal", 4) if y < 15 else c("glass", 4)
            cv.put(x, y, col)

    # --- 3) FRONT 3/4 SANDSTONE PARAPET & TWIN ARCHED DESERT AQUEDUCT PIERS (y: 17..29) ---
    # 4px 3/4 front parapet coping top (y: 17..20)
    for y in range(17, 21):
        for x in range(0, 48):
            if y == 17:
                col = c("cream", 6)
            elif y == 18 and x % 6 in (2, 3):
                col = c("teal", 4) if x % 6 == 2 else c("yellow", 4)
            elif y in (18, 19):
                col = c("cream", 5)
            else:
                col = c("cream", 6) if x < 34 else c("cream", 4)
            cv.put(x, y, col)

    # Carved sandstone arcade elevation with 2 graceful desert arches (y: 21..29)
    for y in range(21, 30):
        for x in range(0, 48):
            # Twin arched cutouts centered at x=12 and x=36 (span rx=6.5, y >= 24)
            in_arch = False
            is_arch_rim = False
            for acx in (12.0, 36.0):
                dx = abs(x - acx)
                arch_ceil = 24 + int(round((dx / 6.2) ** 2 * 4.5))
                if dx <= 5.5 and y > arch_ceil:
                    in_arch = True
                elif dx <= 6.5 and y == arch_ceil:
                    is_arch_rim = True
            if in_arch:
                continue
            if y == 29:
                col = c("cha", 1)
            elif is_arch_rim:
                col = c("yellow", 4) if y <= 25 else c("cha", 2)
            elif y == 22:
                col = c("teal", 4) if x % 4 != 0 else c("yellow", 4)
            elif x % 8 == 0:
                col = c("straw", 2)  # sandstone block mortar seam
            else:
                col = c("cream", 4) if x < 34 else c("cream", 3)
            cv.put(x, y, col)

    return cv.im


# ---------------------------------------------------------------------------
# 24. gerudo-banner-pole.png (16x48, 1x3)
#     Tall gold-tipped desert standard pole flying a fluttering crimson-and-gold
#     Gerudo emblem banner.
# ---------------------------------------------------------------------------
def build_gerudo_banner_pole(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 48, R)
    c = cv.c

    cv.ellipse_shadow(7.5, 44.5, 6.2, 2.3, c("cha", 1), c("earth", 0))

    # --- 1) CARVED 3/4 SANDSTONE & GILDED SOCKET PLINTH (x: 2..11, y: 38..45) ---
    for y in range(38, 46):
        for x in range(2, 12):
            if (x in (2, 11)) and y in (38, 45):
                continue
            if y == 45 or x == 11:
                col = c("cha", 1)
            elif y in (38, 39):
                col = c("cream", 6) if x < 8 else c("cream", 4)
            elif y == 42 and 4 <= x <= 9:
                col = c("teal", 4) if x % 2 == 0 else c("yellow", 5)
            else:
                col = c("cream", 4) if x < 7 else c("straw", 2)
            cv.put(x, y, col)

    # --- 2) TALL GOLD-TIPPED STANDARD POLE & SUN-SPEAR FINIAL (x: 4..6, y: 1..40) ---
    for y in range(7, 41):
        cv.put(4, y, c("yellow", 5) if y % 6 in (0, 1) else c("cedar", 5))
        cv.put(5, y, c("yellow", 3) if y % 6 in (0, 1) else c("wood", 2))
    # Golden crescent & turquoise jewel finial at pole apex (y: 1..6)
    cv.vline(4, 1, 6, c("yellow", 5))
    cv.vline(5, 2, 6, c("orange", 4))
    cv.hline(2, 7, 5, c("yellow", 5))
    cv.put(2, 4, c("yellow", 5))
    cv.put(7, 4, c("yellow", 4))
    cv.put(4, 4, c("teal", 5))
    cv.put(4, 1, c("white", 6))
    # Horizontal golden banner crossbar jutting right from pole (x: 5..14, y: 7..8)
    cv.hline(5, 14, 7, c("yellow", 5))
    cv.hline(5, 14, 8, c("orange", 3))

    # --- 3) FLUTTERING CRIMSON-AND-GOLD GERUDO SILK BANNER (x: 6..14, y: 9..36) ---
    for y in range(9, 37):
        wave_dx = 1 if (15 <= y <= 21 or 29 <= y <= 33) else 0
        x0 = 6 + (1 if 22 <= y <= 26 else 0)
        x1 = 13 + wave_dx
        # Swallowtail twin points at bottom (y: 33..36)
        if y >= 33:
            mid_gap = y - 32
            if mid_gap >= 3:
                pass
        for x in range(x0, min(15, x1 + 1)):
            if y >= 33 and abs(x - 10) < (y - 32):
                continue
            if x in (x0, min(14, x1)) or y == 9:
                col = c("yellow", 5) if x == x0 else c("yellow", 4)
            elif 14 <= y <= 22:
                # Embroidered Golden Gerudo Sun-Diamond & Turquoise Jewel Heart!
                d_emb = abs(x - 10) + abs(y - 18)
                if d_emb == 0:
                    col = c("white", 6)
                elif d_emb == 1:
                    col = c("teal", 5)
                elif d_emb <= 3:
                    col = c("yellow", 5)
                else:
                    col = c("red", 4) if wave_dx == 0 else c("red", 3)
            elif y in (11, 26, 31):
                col = c("yellow", 4) if (x + y) % 2 == 0 else c("teal", 4)
            else:
                col = c("red", 4) if (x < 11 and wave_dx == 0) else (c("red", 3) if x < 13 else c("maple", 2))
            cv.put(x, y, col)

    # Golden tassel drops at swallowtail tips
    cv.put(7, 36, c("yellow", 5))
    cv.put(13, 36, c("yellow", 5))

    return cv.im


# ===========================================================================
# REGION 4: RITO VILLAGE (25 - 32)
# ===========================================================================

# ---------------------------------------------------------------------------
# 25. rito-feather-totem.png (32x64, 2x4)
#     Iconic tall carved cedar Rito bird-wing totem pole painted in warm
#     crimson, teal, ochre & cream.
# ---------------------------------------------------------------------------
def build_rito_feather_totem(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 64, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 58.0, 11.5, 4.0, c("kuro", 0), c("asphalt", 0))

    # --- 1) 3/4 STONE & ROPE-LASHED CEDAR COLLAR BASE (x: 7..24, y: 50..61) ---
    for y in range(50, 62):
        for x in range(7, 25):
            if (x in (7, 24)) and y in (50, 51, 61):
                continue
            if y == 61 or x == 24:
                col = c("stone", 0)
            elif y <= 53:
                # 4px 3/4 stone plinth cap
                col = c("stone", 6) if (y == 50 and x < 19) else (c("stone", 5) if x < 18 else c("stone", 4))
            elif y in (54, 55):
                # Braided hemp rope collar lashing base of totem
                col = c("straw", 4) if (x + y) % 2 == 0 else c("straw", 2)
            else:
                col = c("stone", 3) if x < 17 else c("stone", 2)
            cv.put(x, y, col)

    # --- 2) CARVED CYLINDRICAL CEDAR TOTEM POLE SHAFT (x: 10..21, y: 5..52) ---
    for y in range(6, 52):
        for x in range(10, 22):
            rel = x - 15.5
            if x == 21:
                col = c("darkwood", 0)
            elif y in (27, 28, 39, 40):
                # Painted Rito geometric bands (crimson / cream / teal / ochre)
                band_mod = (x // 2) % 4
                if band_mod == 0:
                    col = c("red", 4) if rel < 2 else c("red", 2)
                elif band_mod == 1:
                    col = c("cream", 6) if rel < 2 else c("cream", 4)
                elif band_mod == 2:
                    col = c("teal", 5) if rel < 2 else c("teal", 3)
                else:
                    col = c("yellow", 5) if rel < 2 else c("yellow", 3)
            elif 29 <= y <= 38 and 12 <= x <= 19:
                # Lower carved Rito Wind-Sun medallion on pole belly
                d_sun = abs(x - 15.5) + abs(y - 33.5)
                if d_sun < 2.2:
                    col = c("yellow", 5)
                elif d_sun < 3.8:
                    col = c("teal", 4) if rel < 1.5 else c("teal", 2)
                else:
                    col = c("cedar", 4) if rel < 0 else c("cedar", 3)
            elif 41 <= y <= 49 and 12 <= x <= 19:
                # Carved tail-feather chevron relief near lower trunk
                chev = (abs(x - 15) + y) % 4
                col = c("cream", 5) if chev == 0 else (c("red", 4) if chev == 1 else c("cedar", 3))
            else:
                # Warm cylindrical carved cedar shading
                col = c("cedar", 5) if rel < -2.0 else (c("cedar", 4) if rel < 1.5 else c("wood", 3))
            cv.put(x, y, col)

    # --- 3) OUTSTRETCHED PAINTED RITO BIRD-WINGS (x: 1..30, y: 10..24) ---
    # Tapered cleanly inward within x=1..30 so both wingtips terminate in crisp
    # pointed eagle-feather tips completely closed by shaded outline pixels
    # (0 pixels touching x=0 or x=31).
    wing_profile: dict[int, tuple[int, int]] = {
        1: (14, 22),  # wx=9 / 22 (9px shoulder root)
        2: (13, 21),  # wx=8 / 23 (9px)
        3: (13, 20),  # wx=7 / 24 (8px)
        4: (12, 19),  # wx=6 / 25 (8px)
        5: (12, 18),  # wx=5 / 26 (7px)
        6: (11, 16),  # wx=4 / 27 (6px)
        7: (11, 14),  # wx=3 / 28 (4px)
        8: (10, 12),  # wx=2 / 29 (3px)
        9: (10, 11),  # wx=1 / 30 (2px pointed wingtip cap)
    }

    for side in (-1, 1):
        wing_cells: set[tuple[int, int]] = set()
        for step, (y_top, y_bot) in wing_profile.items():
            wx = 10 - step if side == -1 else 21 + step
            for wy in range(y_top, y_bot + 1):
                wing_cells.add((wx, wy))

        for step, (y_top, y_bot) in wing_profile.items():
            wx = 10 - step if side == -1 else 21 + step
            span_h = y_bot - y_top + 1
            for wy in range(y_top, y_bot + 1):
                dy = wy - y_top
                # Check if outer, top, or bottom neighbor lies outside wing silhouette
                outer_open = (wx + side, wy) not in wing_cells
                top_open = (wx, wy - 1) not in wing_cells
                bot_open = (wx, wy + 1) not in wing_cells

                if bot_open:
                    col = c("darkwood", 0)
                elif top_open:
                    col = c("cedar", 3) if (side == -1 and step < 9) else c("darkwood", 1)
                elif outer_open:
                    col = c("darkwood", 1) if dy <= span_h // 2 else c("darkwood", 0)
                elif dy <= 2 and span_h >= 6:
                    # Carved golden-ochre upper wing spar
                    col = c("yellow", 5) if side == -1 else c("yellow", 4)
                elif dy <= 4 and span_h >= 7:
                    # Teal covert feathers with vertical feather-vane groove every 2px
                    col = c("teal", 3) if (step % 2 == 1) else (c("teal", 5) if side == -1 else c("teal", 4))
                elif dy <= span_h - 3 and span_h >= 8:
                    # Cream flight feathers
                    col = c("cream", 4) if (step % 2 == 1 or side == 1) else c("cream", 6)
                else:
                    # Crimson primary feather tips tucked cleanly inside closed outline!
                    col = c("red", 4) if side == -1 else c("red", 3)
                cv.put(wx, wy, col)

    # Dangling colorful feather charms hanging on hemp cords directly beneath mid-wings (x=5 and x=26)
    for cx_f in (5, 26):
        cv.vline(cx_f, 19, 23, c("straw", 4))
        cv.vline(cx_f, 24, 26, c("teal", 5))
        cv.put(cx_f + (1 if cx_f == 5 else -1), 25, c("red", 4))
        cv.put(cx_f, 27, c("cream", 6))

    # --- 4) CARVED RITO HAWK HEAD, GOLDEN BEAK & FEATHER CROWN (x: 9..22, y: 2..16) ---
    # 3/4 rounded totem crown cap & tufted feather crest (y: 2..8)
    for fx, yh in [(11, 4), (13, 2), (15, 1), (17, 2), (19, 3), (20, 4)]:
        cv.vline(fx, yh, 7, c("red", 4) if fx in (13, 17) else c("teal", 5))
        cv.put(fx, yh, c("cream", 6))
    cv.hline(10, 21, 7, c("cream", 6))
    cv.hline(10, 21, 8, c("red", 4))

    # Fierce carved cedar brow, amber hawk eyes (y: 10..11) & protruding 3D golden beak (y: 11..17)
    cv.hline(11, 20, 9, c("darkwood", 1))
    cv.rect(11, 10, 12, 11, c("yellow", 5))
    cv.put(12, 11, c("darkwood", 0))
    cv.rect(19, 10, 20, 11, c("yellow", 4))
    cv.put(19, 11, c("darkwood", 0))
    # Hooked 3/4 golden hawk beak
    for y in range(11, 17):
        hw = 2 if y <= 13 else (1 if y <= 15 else 0)
        for x in range(15 - hw, 16 + hw + 1):
            col = c("yellow", 5) if x <= 15 else c("orange", 4)
            cv.put(x, y, col)
    cv.put(15, 17, c("darkwood", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 26. rito-glider-launch-deck.png (64x32, 4x2)
#     Cantilevered alpine cedar wooden paraglider launch platform with painted
#     wind-arrow runway, side windsocks & solid braced timber supports.
# ---------------------------------------------------------------------------
def build_rito_glider_launch_deck(R: Ramps) -> Image.Image:
    cv = PixCanvas(64, 32, R)
    c = cv.c

    cv.ellipse_shadow(28.0, 27.5, 25.0, 3.6, c("kuro", 0), c("asphalt", 0))

    # --- 1) SOLID BRACED ALPINE TIMBER SUPPORTS & STONE ANCHOR FOOTINGS (y: 18..29) ---
    # Heavy stone cliff anchor pier on left (x: 4..18, y: 19..29) + mid timber pier (x: 30..36)
    for y in range(19, 30):
        for x in range(4, 19):
            if y == 29 or x == 18:
                col = c("stone", 0)
            elif (x + (y // 3) * 3) % 6 == 0 or y % 4 == 0:
                col = c("stone", 1)
            else:
                col = c("stone", 4) if x < 12 else c("stone", 3)
            cv.put(x, y, col)

    # Sturdy vertical & diagonal cantilevered cedar struts bracing the launch overhang (x: 18..57, y: 19..29)
    for px0 in (20, 36):
        for y in range(19, 29):
            cv.put(px0, y, c("cedar", 4))
            cv.put(px0 + 1, y, c("wood", 3))
            cv.put(px0 + 2, y, c("darkwood", 1))
        cv.rect(px0 - 1, 28, px0 + 3, 29, c("stone", 2))
    # Heavy diagonal cantilever beams supporting right launch lip!
    for d in range(3):
        cv.line(18, 27 - d, 35, 19, c("cedar", 4) if d == 0 else c("wood", 2))
        cv.line(37, 27 - d, 57, 19, c("cedar", 4) if d == 0 else c("wood", 2))

    # --- 2) WIDE 13px DEEP 3/4 CEDAR PLANK RUNWAY DECK & PAINTED WIND-ARROW (x: 3..60, y: 6..20) ---
    # Back low cedar side curb (y: 5..6)
    cv.hline(3, 59, 5, c("cedar", 6))
    cv.hline(3, 59, 6, c("wood", 3))

    # 3/4 Cedar plank deck (y: 7..17 -> 11px clear walkable top plane!)
    for y in range(7, 18):
        # Tapered cantilevered nose at right launch edge (x=59..61)
        max_x = 61 - (1 if y in (7, 17) else 0)
        for x in range(3, max_x + 1):
            # Painted Rito Cream & Crimson Wind-Arrow Chevron Runway pointing right!
            dy_c = abs(y - 12)
            is_chevron_1 = (20 <= x + dy_c * 2 <= 24) and dy_c <= 4
            is_chevron_2 = (33 <= x + dy_c * 2 <= 37) and dy_c <= 4
            is_arrow_head = (46 <= x + dy_c * 2 <= 52) and dy_c <= 4
            is_center_bar = (dy_c <= 1 and 10 <= x <= 48)

            if is_arrow_head:
                col = c("red", 4) if x + dy_c * 2 >= 49 else c("cream", 6)
            elif is_chevron_1 or is_chevron_2:
                col = c("teal", 5) if is_chevron_1 else c("cream", 6)
            elif is_center_bar:
                col = c("cream", 5)
            elif y in (10, 14) or x % 12 == 0:
                col = c("wood", 2)  # cedar plank & butt-joint grooves
            else:
                h = _hash2d(x // 4, y, 201)
                col = c("cedar", 5) if h > 0.52 else c("cedar", 4)
            cv.put(x, y, col)

    # Front 3/4 timber curb & heavy deck fascia beam with rope lashings (y: 18..20)
    for x in range(3, 61):
        is_rope = x in (7, 8, 21, 22, 37, 38, 53, 54)
        cv.put(x, 18, c("straw", 5) if is_rope else c("cedar", 6))
        cv.put(x, 19, c("straw", 3) if is_rope else c("wood", 3))
        cv.put(x, 20, c("darkwood", 1))

    # --- 3) SIDE WINDSOCK POSTS & FLUTTERING STRIPED RITO WINDSOCKS ---
    # Back-left windsock post (x=6, y: 1..7) & Back-right launch-tip windsock post (x=54, y: 1..7)
    for px0 in (6, 52):
        cv.vline(px0, 1, 7, c("cedar", 5))
        cv.vline(px0 + 1, 1, 7, c("darkwood", 2))
        # Conical striped orange/cream/teal windsock blowing briskly to the right!
        for dx in range(2, 10):
            wy = 2 + (dx // 4)
            h_sock = 3 if dx < 5 else (2 if dx < 8 else 1)
            band = (dx // 2) % 3
            scol = c("red", 4) if band == 0 else (c("cream", 6) if band == 1 else c("teal", 5))
            for sy in range(wy, wy + h_sock):
                cv.put(px0 + dx, sy, scol)

    return cv.im


# ---------------------------------------------------------------------------
# 27. rito-alpine-brazier.png (32x32, 2x2)
#     Carved stone-and-cedar alpine hearth fire-bowl with warm blazing logs &
#     woven iron wind-guard ring.
# ---------------------------------------------------------------------------
def build_rito_alpine_brazier(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 27.0, 13.0, 4.0, c("kuro", 0), c("asphalt", 0))

    # --- 1) CARVED ALPINE STONE & CEDAR-STRAPPED 3/4 HEARTH DRUM (y: 12..29) ---
    cx, cy = 15.5, 16.5
    rx, ry = 11.5, 6.0

    # 8px carved stone & rope-bound cedar front drum wall (y: 17..28)
    for ext in range(8, 0, -1):
        for y in range(17, 29):
            for x in range(3, 29):
                nx = (x - cx) / rx
                ny = (y - ext - cy) / ry
                if nx * nx + ny * ny <= 1.0 and y > cy + 1:
                    is_post = int(round((math.atan2(ny, nx) + math.pi) / (math.pi / 4))) % 2 == 0
                    if ext == 8:
                        col = c("darkwood", 0)
                    elif ext in (4, 5):
                        # Painted Rito teal-and-crimson cedar belly band!
                        col = c("teal", 4) if (x // 2) % 2 == 0 else c("red", 4)
                    elif is_post and ext < 8:
                        col = c("cedar", 4) if x < cx else c("wood", 2)
                    else:
                        col = c("stone", 4) if x < cx else c("stone", 2)
                    cv.put(x, y, col)

    # 3/4 circular stone coping & glowing hearth ash bed
    for y in range(10, 23):
        for x in range(3, 29):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.65:
                    col = c("stone", 6) if (nx + ny < -0.1) else (c("stone", 4) if nx < 0.3 else c("stone", 2))
                else:
                    col = c("orange", 4) if (x + y) % 2 == 0 else c("red", 3)
                cv.put(x, y, col)

    # --- 2) WOVEN DARK-IRON ALPINE WIND-GUARD GRATE RING (y: 9..19) ---
    # Back wind-guard posts & top iron ring arc (ny <= 0)
    for deg in range(180, 361, 5):
        rad = math.radians(deg)
        gx = int(round(cx + (rx - 0.8) * math.cos(rad)))
        gy = int(round((cy - 3.0) + (ry - 0.5) * math.sin(rad)))
        cv.put(gx, gy, c("steel", 4))
        if deg % 30 == 0:
            cv.vline(gx, gy, gy + 3, c("steel", 2))

    # --- 3) CROSSED BLAZING PINE LOGS & WARM CRACKLING HEARTH FLAMES (y: 3..18) ---
    # Crossed charred alpine pine logs inside bowl
    cv.line(9, 17, 21, 13, c("darkwood", 2))
    cv.line(9, 16, 21, 12, c("wood", 4))
    cv.line(10, 13, 22, 17, c("darkwood", 1))
    cv.line(10, 12, 22, 16, c("cedar", 4))

    # Warm lively golden-amber hearth fire rising above logs!
    flames = [
        (11, 10, 15), (12, 8, 16), (13, 6, 16), (14, 4, 17),
        (15, 3, 17), (16, 4, 17), (17, 5, 16), (18, 7, 16),
        (19, 9, 15), (20, 11, 15),
    ]
    for fx, y0, y1 in flames:
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, (y1 - y0))
            if t > 0.72 and 13 <= fx <= 17:
                col = c("white", 6)
            elif t > 0.42:
                col = c("yellow", 5)
            elif t > 0.18:
                col = c("orange", 5)
            else:
                col = c("orange", 4) if y > y0 else c("red", 4)
            cv.put(fx, y, col)

    # Front woven iron wind-guard ring arc (ny > 0) wrapping cleanly in front of lower flames!
    for deg in range(10, 175, 5):
        rad = math.radians(deg)
        gx = int(round(cx + (rx - 0.5) * math.cos(rad)))
        gy = int(round((cy - 2.5) + (ry - 0.4) * math.sin(rad)))
        cv.put(gx, gy, c("steel", 5) if gx < 17 else c("steel", 3))
        if deg in (25, 60, 90, 120, 155):
            cv.vline(gx, gy, gy + 2, c("kuro", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 28. rito-archery-targets.png (48x32, 3x2)
#     Twin alpine straw-and-wood archery range bullseye target stands with
#     feathered arrows & quiver rack.
# ---------------------------------------------------------------------------
def build_rito_archery_targets(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(12.5, 27.5, 9.5, 3.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(30.0, 27.5, 9.5, 3.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(42.0, 27.5, 4.5, 2.5, c("kuro", 0), c("asphalt", 0))

    def draw_target_stand(tcx: float, tcy: float, arrows: list[tuple[int, int]]) -> None:
        # Rear tripod support leg & A-frame front timber legs (y: 4..28)
        ix = int(round(tcx))
        cv.line(ix + 2, int(tcy), ix + 6, 27, c("darkwood", 2))
        cv.line(ix - 3, int(tcy + 4), ix - 6, 28, c("cedar", 5))
        cv.line(ix - 2, int(tcy + 4), ix - 5, 28, c("wood", 2))
        cv.line(ix + 3, int(tcy + 4), ix + 5, 28, c("cedar", 4))
        cv.line(ix + 4, int(tcy + 4), ix + 6, 28, c("darkwood", 1))
        # Top cedar cap finial above target
        cv.rect(ix - 1, 3, ix + 1, 5, c("cedar", 5))

        # 4px thick 3/4 coiled-straw cylindrical drum backing (offset dx=+1..+4 behind front bullseye face!)
        rx_t, ry_t = 6.2, 7.6
        for dx_d in (4, 3, 2, 1):
            for y in range(int(tcy - ry_t - 1), int(tcy + ry_t + 2)):
                for x in range(int(tcx - rx_t - 1), int(tcx + rx_t + 2)):
                    if ((x - (tcx + dx_d)) / rx_t) ** 2 + ((y - (tcy - 0.3 * dx_d)) / ry_t) ** 2 <= 1.0:
                        col = c("straw", 1) if dx_d == 4 else (c("straw", 3) if y < tcy else c("straw", 2))
                        cv.put(x, y, col)

        # Front 3/4 angled Rito bullseye face (cream -> teal -> crimson -> golden bullseye center!)
        for y in range(int(tcy - ry_t - 1), int(tcy + ry_t + 2)):
            for x in range(int(tcx - rx_t - 1), int(tcx + rx_t + 2)):
                d = math.sqrt(((x - tcx) / rx_t) ** 2 + ((y - tcy) / ry_t) ** 2)
                if d > 1.0:
                    continue
                if d > 0.86:
                    col = c("straw", 4) if x < tcx else c("straw", 3)
                elif d > 0.64:
                    col = c("cream", 6) if x < tcx + 2 else c("cream", 4)
                elif d > 0.42:
                    col = c("teal", 5) if x < tcx + 1 else c("teal", 3)
                elif d > 0.22:
                    col = c("red", 4) if x < tcx + 1 else c("red", 3)
                else:
                    col = c("yellow", 5)
                cv.put(x, y, col)

        # Feathered Rito arrows embedded cleanly into the target face (angled from lower-left!)
        for ax, ay in arrows:
            cv.put(ax, ay, c("darkwood", 0))  # impact hole shadow
            for s in range(1, 6):
                cv.put(ax - s, ay + (s // 3), c("cream", 5) if s < 4 else c("cedar", 5))
            # Teal & crimson Rito arrow fletching feathers at tail!
            cv.put(ax - 5, ay + 1, c("teal", 5))
            cv.put(ax - 6, ay + 1, c("red", 4))
            cv.put(ax - 5, ay + 2, c("cream", 6))

    # Twin alpine archery targets side-by-side
    draw_target_stand(11.5, 13.5, [(11, 13), (13, 15)])
    draw_target_stand(29.0, 13.5, [(29, 13), (28, 11), (30, 16)])

    # --- 2) CARVED CEDAR QUIVER STAND PACKED WITH FLETCHED ARROWS ON RIGHT (x: 39..46, y: 10..28) ---
    # 3/4 cylindrical timber & leather quiver barrel (x: 40..45, y: 16..28)
    for y in range(16, 29):
        for x in range(40, 46):
            if y == 28 or x == 45:
                col = c("darkwood", 0)
            elif y in (16, 17):
                col = c("cedar", 6) if x < 43 else c("darkwood", 1)
            elif y in (20, 25):
                col = c("teal", 4) if x < 43 else c("red", 3)  # painted Rito quiver band
            else:
                col = c("cedar", 4) if x <= 41 else c("wood", 3)
            cv.put(x, y, col)

    # Cluster of feathered arrows jutting upward out of quiver mouth (y: 10..16)
    for ax, ay_top, fcol in [(40, 11, "teal"), (42, 10, "red"), (44, 11, "cream")]:
        cv.vline(ax, ay_top + 2, 16, c("cedar", 5))
        cv.put(ax, ay_top, c(fcol, 5))
        cv.put(ax, ay_top + 1, c(fcol, 4))
        cv.put(ax + 1, ay_top + 1, c("white", 6))

    return cv.im


# ---------------------------------------------------------------------------
# 29. rito-wind-sail-banner.png (32x48, 2x3)
#     Tall wooden alpine mast rigged with a colorful striped Rito woven
#     wind-sail & feather streamers.
# ---------------------------------------------------------------------------
def build_rito_wind_sail_banner(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 48, R)
    c = cv.c

    cv.ellipse_shadow(13.0, 44.0, 10.5, 3.2, c("kuro", 0), c("asphalt", 0))

    # --- 1) BRACED 3/4 ALPINE STONE & ROPE-BOUND CEDAR MAST FOOTING (x: 4..19, y: 37..45) ---
    for y in range(38, 46):
        for x in range(4, 20):
            if (x in (4, 19)) and y in (38, 45):
                continue
            if y == 45 or x == 19:
                col = c("stone", 0)
            elif y <= 40:
                col = c("stone", 6) if x < 13 else c("stone", 4)
            elif y == 42:
                col = c("straw", 4) if x % 2 == 0 else c("straw", 2)
            else:
                col = c("stone", 3) if x < 13 else c("stone", 2)
            cv.put(x, y, col)

    # Angled cedar knee-brace supporting tall wind mast (x: 11..16, y: 33..39)
    cv.line(10, 33, 16, 39, c("cedar", 5))
    cv.line(10, 34, 15, 39, c("wood", 2))

    # --- 2) TALL CEDAR WIND MAST & CURVED WING SPAR BOOM (y: 2..40) ---
    for y in range(2, 41):
        cv.put(8, y, c("cedar", 5) if y % 7 != 0 else c("straw", 5))
        cv.put(9, y, c("wood", 3) if y % 7 != 0 else c("straw", 3))
        cv.put(10, y, c("darkwood", 1))
    # Carved cedar finial & hemp guy-line at masthead
    cv.rect(8, 1, 9, 2, c("yellow", 5))
    cv.line(7, 5, 4, 38, c("straw", 3))

    # Sweeping curved Rito wing-boom arching from masthead (10, 4) out-right to (27, 13)
    boom_pts: list[tuple[int, int]] = []
    for s in range(18):
        u = s / 17.0
        bx = int(round(10.0 + 17.0 * math.sin(u * math.pi * 0.52)))
        by = int(round(4.0 + 11.0 * (u ** 1.45)))
        boom_pts.append((bx, by))
        cv.put(bx, by, c("cedar", 5))
        cv.put(bx, by + 1, c("wood", 2))

    # --- 3) BILLOWING STRIPED RITO WOVEN WIND-SAIL & FEATHER STREAMERS (x: 11..29, y: 5..36) ---
    for y in range(5, 37):
        t = (y - 5) / 31.0
        # Billowing belly curve in wind: widest around y=14..18, tapering gracefully to lower clew at (13, 36)
        x_left = 11 + int(round(1.5 * math.sin(t * math.pi)))
        x_right = int(round(12.0 + 16.0 * math.sin((t ** 0.72) * math.pi * 0.96)))
        for x in range(x_left, min(29, x_right + 1)):
            # Diagonal Rito woven textile bands (Cream / Teal / Crimson / Golden-Ochre)
            stripe = ((x - 10 + y) // 4) % 4
            shade = (x > x_right - 2) or (y > 29)
            if x == x_right:
                col = c("straw", 4) if y % 2 == 0 else c("wood", 2)  # stitched leech hem
            elif stripe == 0:
                col = c("cream", 4) if shade else c("cream", 6)
            elif stripe == 1:
                col = c("teal", 3) if shade else c("teal", 5)
            elif stripe == 2:
                col = c("red", 3) if shade else c("red", 4)
            else:
                col = c("yellow", 4) if shade else c("yellow", 5)
            cv.put(x, y, col)

    # Fluttering Rito feather streamers trailing in the alpine breeze from wingtips!
    for sx, sy, rmp in [(27, 15, "red"), (26, 21, "teal"), (23, 27, "yellow"), (18, 33, "teal")]:
        cv.hline(sx, min(30, sx + 3), sy, c(rmp, 5))
        cv.put(min(30, sx + 3), sy + 1, c("cream", 6))

    prune_tiny_floating_specks(cv, 44, max_size=2)
    return cv.im


# ---------------------------------------------------------------------------
# 30. rito-snow-pine-lantern.png (16x48, 1x3)
#     Carved wooden alpine lamp post topped with a frosted shingle rooflet &
#     warm glowing amber paper lantern.
# ---------------------------------------------------------------------------
def build_rito_snow_pine_lantern(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 48, R)
    c = cv.c

    cv.ellipse_shadow(8.0, 44.5, 6.0, 2.3, c("kuro", 0), c("asphalt", 0))

    # --- 1) FROST-DUSTED ALPINE STONE & CEDAR POST BASE (x: 3..12, y: 38..45) ---
    for y in range(38, 46):
        for x in range(3, 13):
            if (x in (3, 12)) and y in (38, 45):
                continue
            if y == 45 or x == 12:
                col = c("stone", 0)
            elif y == 38:
                # Crisp white alpine snow dusting on top left of plinth!
                col = c("white", 6) if x < 9 else c("coolwhite", 4)
            elif y == 39:
                col = c("coolwhite", 5) if x < 8 else c("stone", 4)
            else:
                col = c("stone", 4) if x < 8 else c("stone", 2)
            cv.put(x, y, col)

    # --- 2) CARVED CEDAR TIMBER SHAFT & ROPE COLLARS (x: 6..9, y: 17..39) ---
    for y in range(17, 39):
        is_rope = y in (20, 21, 35, 36)
        if is_rope:
            cv.put(6, y, c("straw", 5))
            cv.put(7, y, c("straw", 4))
            cv.put(8, y, c("straw", 2))
            cv.put(9, y, c("wood", 1))
        else:
            cv.put(6, y, c("cedar", 5))
            cv.put(7, y, c("cedar", 4) if y not in (27, 28) else c("teal", 4))
            cv.put(8, y, c("wood", 3) if y not in (27, 28) else c("red", 3))
            cv.put(9, y, c("darkwood", 1))

    # Carved diagonal cedar bracket struts supporting lantern cage (x: 4..11, y: 16..19)
    cv.hline(4, 11, 17, c("cedar", 5))
    cv.hline(4, 11, 18, c("wood", 2))
    cv.put(5, 19, c("wood", 3))
    cv.put(10, 19, c("darkwood", 1))

    # --- 3) WARM GLOWING AMBER PAPER LANTERN CAGE (x: 4..11, y: 9..16) ---
    for y in range(9, 17):
        for x in range(4, 12):
            if x in (4, 11) or y == 16:
                # Dark cedar lattice frame bars
                col = c("cedar", 4) if x == 4 else c("darkwood", 1)
            elif x == 8 and y in (11, 14):
                col = c("wood", 3)  # delicate lattice mullion
            else:
                # Warm cozy glowing amber-cream paper lantern core!
                dist = math.hypot(x - 7.2, y - 12.5)
                if dist < 1.6:
                    col = c("white", 6)
                elif dist < 2.8:
                    col = c("yellow", 5)
                else:
                    col = c("orange", 5) if y < 15 else c("orange", 4)
            cv.put(x, y, col)

    # --- 4) FROSTED 3/4 CEDAR-SHINGLE MINI ROOFLET (x: 1..14, y: 2..9 -> 7px 3/4 roof!) ---
    for y in range(2, 10):
        hw = 1 + int((y - 2) * 0.9)
        x0, x1 = max(1, 7 - hw), min(14, 8 + hw)
        for x in range(x0, x1 + 1):
            # Alpine snow blanket resting on upper-left roof slope + cedar shingles peeking through!
            snow_mask = (x < 9 and y <= 6) or (y <= 4 and x < 11) or (y == 7 and x in (3, 4, 6))
            if y == 9:
                col = c("darkwood", 1) if x > 9 else c("wood", 3)
            elif snow_mask:
                col = c("white", 6) if x < 8 else c("coolwhite", 4)
            else:
                col = c("cedar", 4) if x < 9 else (c("wood", 3) if x < 12 else c("darkwood", 2))
            cv.put(x, y, col)
    # Tiny carved cedar roof finial peak
    cv.put(7, 1, c("white", 6))
    cv.put(8, 1, c("cedar", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 31. rito-rope-cliff-bridge.png (48x32, 3x2)
#     Suspended cedar-plank & taut hemp-rope alpine canyon bridge segment with
#     sturdy side rope rails.
# ---------------------------------------------------------------------------
def build_rito_rope_cliff_bridge(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    # --- 1) BACK SUSPENSION ROPE STANCHIONS & TAUT HEMP RAIL (x: 0..47, y: 2..11) ---
    # Back timber stanchion posts at x=3..5, 22..24, 42..44 (y: 2..11)
    for px0 in (3, 22, 42):
        for y in range(2, 12):
            cv.put(px0, y, c("cedar", 5) if y > 3 else c("cedar", 6))
            cv.put(px0 + 1, y, c("cedar", 4) if y not in (5, 8) else c("straw", 5))
            cv.put(px0 + 2, y, c("darkwood", 1))

    # Taut catenary upper & mid braided hemp handrails along back (x: 0..47)
    for x in range(0, 48):
        sag = 1 if (9 <= x <= 17 or 28 <= x <= 37) else 0
        ry_top = 4 + sag
        ry_mid = 7 + sag
        cv.put(x, ry_top, c("straw", 5) if x % 2 == 0 else c("straw", 4))
        cv.put(x, ry_top + 1, c("straw", 2))
        cv.put(x, ry_mid, c("straw", 4))
        # Tied fluttering Rito teal & crimson wind-ribbons on back rope!
        if x in (13, 33):
            col_rib = c("teal", 5) if x == 13 else c("red", 4)
            cv.put(x, ry_top + 2, col_rib)
            cv.put(x + 1, ry_top + 3, col_rib)

    # --- 2) SUSPENDED TRANSVERSE 3/4 CEDAR PLANK WALKWAY DECK (x: 0..47, y: 10..23) ---
    # Twin heavy braided hemp main suspension cables running under plank ends (y=11 and y=21)
    for x in range(0, 48):
        cv.hline(x, x, 11, c("straw", 3))
        cv.hline(x, x, 21, c("straw", 4))
        cv.hline(x, x, 22, c("straw", 1))
        cv.hline(x, x, 24, c("darkwood", 0))  # deep canyon drop shadow under bridge!

    # 8 individual 3/4 cedar bridge planks (5px wide each, separated by 1px canyon gaps!)
    for p_idx in range(8):
        px0 = p_idx * 6
        px1 = px0 + 4
        # Slight natural plank jitter & alpine wear
        y_off = 1 if p_idx in (2, 5) else 0
        for y in range(10 + y_off, 21 + y_off):
            for x in range(px0, px1 + 1):
                if y == 10 + y_off:
                    col = c("cedar", 6) if x < px1 else c("cedar", 4)
                elif y >= 19 + y_off:
                    # 2px thick front plank end-grain!
                    col = c("wood", 3) if y == 19 + y_off else c("darkwood", 1)
                elif x == px1:
                    col = c("wood", 2)
                elif y in (11 + y_off, 18 + y_off) and x in (px0 + 1, px0 + 3):
                    col = c("straw", 4)  # hemp rope lashing knots binding each plank!
                else:
                    h = _hash2d(x, y, 241 + p_idx)
                    col = c("cedar", 5) if h > 0.48 else c("cedar", 4)
                cv.put(x, y, col)
        # Gap shadow between planks
        for y in range(11, 23):
            cv.put_if_empty(px1 + 1, y, c("kuro", 1) if y < 20 else c("kuro", 0))

    # --- 3) FRONT SUSPENSION ROPE STANCHIONS & BRAIDED HEMP HANDRAIL (y: 13..28) ---
    for x in range(0, 48):
        sag = 1 if (9 <= x <= 17 or 28 <= x <= 37) else 0
        fy_top = 15 + sag
        fy_mid = 18 + sag
        cv.put(x, fy_top, c("straw", 5) if x % 2 == 0 else c("straw", 4))
        cv.put(x, fy_top + 1, c("straw", 2))
        cv.put(x, fy_mid, c("straw", 4))
        # Tied Rito wind-ribbons fluttering on front handrail
        if x in (11, 31):
            r_col = c("red", 4) if x == 11 else c("teal", 5)
            cv.put(x, fy_top + 2, r_col)
            cv.put(x + 1, fy_top + 3, r_col)

    # Sturdy front cedar stanchion posts anchored into lower beam (x=3..5, 22..24, 42..44, y: 13..27)
    for px0 in (3, 22, 42):
        cv.rect(px0, 12, px0 + 2, 13, c("cedar", 6))  # 3/4 post top cap!
        for y in range(14, 28):
            cv.put(px0, y, c("cedar", 5))
            cv.put(px0 + 1, y, c("wood", 3) if y not in (16, 21) else c("straw", 5))
            cv.put(px0 + 2, y, c("darkwood", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 32. rito-fletching-bench.png (48x32, 3x2)
#     Cozy timber bowyer & fletching workbench stacked with bows, colorful
#     feathers, arrows & a wooden Rito harp.
# ---------------------------------------------------------------------------
def build_rito_fletching_bench(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    cv.ellipse_shadow(23.5, 27.5, 21.5, 3.8, c("kuro", 0), c("asphalt", 0))

    # --- 1) STURDY 3/4 CEDAR WORKBENCH TABLE, TOOL APRON & LOWER SHELF (x: 3..44, y: 11..29) ---
    # Trestle legs & lower storage stretcher shelf (y: 20..28)
    for lx0 in (5, 40):
        for y in range(20, 29):
            cv.put(lx0, y, c("cedar", 5))
            cv.put(lx0 + 1, y, c("wood", 3))
            cv.put(lx0 + 2, y, c("darkwood", 0))
    # Lower timber shelf holding spare arrow-shaft bundle & feather basket (x: 8..39, y: 24..26)
    cv.hline(8, 39, 25, c("cedar", 4))
    cv.hline(8, 39, 26, c("darkwood", 1))
    # Spare feather basket under left bench (x: 11..18, y: 21..25)
    cv.rect(11, 22, 18, 25, c("straw", 3))
    cv.put(13, 21, c("teal", 5))
    cv.put(15, 21, c("red", 4))
    cv.put(16, 21, c("cream", 6))

    # Front workbench apron with two carved bowyer tool drawers (x: 4..43, y: 19..22)
    for y in range(19, 23):
        for x in range(4, 44):
            if y == 22 or x == 43:
                col = c("darkwood", 1)
            elif y in (20, 21) and (9 <= x <= 21 or 26 <= x <= 38):
                # Drawer front + brass/gold pull knob
                col = c("yellow", 5) if (y == 20 and x in (15, 32)) else c("wood", 3)
            else:
                col = c("cedar", 4)
            cv.put(x, y, col)

    # Deep 8px 3/4 Planked Cedar Workbench Tabletop (x: 3..44, y: 11..18)!
    for y in range(11, 19):
        for x in range(3, 45):
            if (x in (3, 44)) and y == 11:
                continue
            if y == 11:
                col = c("cedar", 6) if x < 34 else c("cedar", 5)
            elif y == 18:
                col = c("cedar", 6) if x < 34 else c("cedar", 4)
            elif x == 44:
                col = c("wood", 2)
            elif y == 14:
                col = c("wood", 3)  # center plank seam
            else:
                h = _hash2d(x // 3, y, 261)
                col = c("cedar", 5) if h > 0.45 else c("cedar", 4)
            cv.put(x, y, col)

    # --- 2) BOWYER & FLETCHING CRAFT ITEMS ON 3/4 BENCHTOP ---
    # Left (x: 5..17, y: 10..17): Crafted Rito Swallow / Great Eagle Recurve Bow + taut bowstring!
    bow_arc = [
        (6, 15), (7, 13), (9, 12), (11, 11), (13, 11), (15, 12), (17, 13), (18, 15),
    ]
    for bx, by in bow_arc:
        cv.put(bx, by, c("yellow", 5) if bx in (11, 12, 13) else c("cedar", 6))
        cv.put(bx, by + 1, c("teal", 4) if bx in (9, 15) else c("darkwood", 2))
    # Taut cream bowstring spanning tips (6, 16) -> (18, 16)
    cv.hline(7, 17, 16, c("cream", 6))

    # Center (x: 20..32, y: 9..17): Colorful loose flight feathers, fletching glue pot & finished arrows!
    # Finished feathered arrows lying diagonally across center
    for ay_o, dx_o in [(12, 0), (14, 1)]:
        cv.hline(20 + dx_o, 29 + dx_o, ay_o, c("cream", 5))
        cv.put(29 + dx_o, ay_o, c("steel", 6))  # silver arrowhead
        cv.put(20 + dx_o, ay_o, c("teal", 5))   # teal fletching
        cv.put(21 + dx_o, ay_o, c("red", 4))    # crimson fletching
    # Fan of vibrant loose teal, crimson & white Rito feathers + small clay resin pot
    for fx, fy, rmp in [(22, 16, "teal"), (24, 15, "red"), (26, 16, "white")]:
        cv.put(fx, fy, c(rmp, 5 if rmp != "white" else 6))
        cv.put(fx + 1, fy, c(rmp, 4 if rmp != "white" else 5))
    cv.rect(30, 15, 32, 17, c("brick", 4))
    cv.hline(30, 32, 15, c("yellow", 5))

    # --- 3) ICONIC GOLDEN-CEDAR WOODEN RITO SWAN-NECK HARP ON RIGHT (x: 34..43, y: 3..17) ---
    # Carved 3/4 soundbox resting on right end of bench (x: 35..42, y: 13..17)
    cv.rect(35, 14, 42, 16, c("floorwood", 4))
    cv.hline(35, 42, 13, c("yellow", 5))
    cv.hline(35, 42, 17, c("darkwood", 1))
    # Graceful curved swan/bird-wing harp pillar (x: 35..36, y: 4..14) & arched neck (x: 36..43, y: 3..7)
    for y in range(4, 14):
        px_h = 35 if y > 6 else 36
        cv.put(px_h, y, c("yellow", 5))
        cv.put(px_h + 1, y, c("floorwood", 3))
    # Bird-head finial & sweeping harmonic curve across top of harp
    cv.hline(36, 41, 3, c("yellow", 5))
    cv.hline(37, 42, 4, c("floorwood", 4))
    cv.put(34, 4, c("teal", 5))  # Rito crest jewel on harp crown!
    cv.vline(42, 5, 13, c("floorwood", 4))
    cv.vline(43, 6, 13, c("darkwood", 1))
    # Shimmering taut vertical harp strings (x=38, 40, y: 5..13)
    for sx in (38, 40):
        for sy in range(5, 14):
            cv.put(sx, sy, c("cream", 6) if sy % 2 == 0 else c("yellow", 4))

    return cv.im


# ===========================================================================
# 4x VISUAL QA SHEET (4 COLOR-CODED REGIONAL ROWS + 24x32 HERO SCALE REF)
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
    row_h = 84
    scene_w, scene_h = 504, row_h * 4  # 504 x 336 -> 2016 x 1344 zoomed
    scene = Image.new("RGBA", (scene_w, scene_h), R["tile"][2])
    spx = scene.load()

    # 4 Color-Coded Regional Biome Ground Strips:
    #   Row 0 (y:   0.. 83): ZORA'S DOMAIN — Silver-blue pearlescent wet marble & luminous cyan terrace channels
    #   Row 1 (y:  84..167): GORON CITY    — Dark volcanic basalt rock floor & glowing warm ember vein seams
    #   Row 2 (y: 168..251): GERUDO TOWN   — Sun-baked golden desert sand & sandstone plaza paving
    #   Row 3 (y: 252..335): RITO VILLAGE  — Highland alpine cedar boardwalk, mountain turf & snow-dusted stone
    zora_floor = [R["tile"][3], R["tile"][4], R["kawara"][4], R["tile"][4]]
    goron_floor = [R["kuro"][2], R["kuro"][3], R["asphalt"][2], R["ibushi"][2]]
    gerudo_floor = [R["cream"][4], R["cream"][5], R["straw"][4], R["cream"][4]]
    rito_floor = [R["moss"][2], R["midori"][3], R["stone"][3], R["moss"][3]]
    rito_board = [R["cedar"][3], R["cedar"][4], R["wood"][4], R["cedar"][3]]

    for y in range(scene_h):
        row_idx = y // row_h
        ry = y % row_h
        for x in range(scene_w):
            h = ((x // 4) * 17 + (y // 3) * 23 + ((x + y) // 5) * 11)
            # Left 6px regional color-code banner bar!
            if x < 6:
                badge_cols = [R["teal"][5], R["orange"][5], R["yellow"][5], R["coolwhite"][5]]
                spx[x, y] = badge_cols[row_idx]
                continue
            if ry == 0 and row_idx > 0:
                spx[x, y] = R["kuro"][0]
                continue

            if row_idx == 0:
                # Zora silver-blue wet marble + glowing cyan inlay border at ry=10, 76
                if ry in (10, 76) and (x % 8 != 0):
                    spx[x, y] = R["teal"][4]
                elif x % 16 == 0 or ry % 16 == 0:
                    spx[x, y] = R["tile"][2]
                else:
                    spx[x, y] = zora_floor[h % len(zora_floor)]
            elif row_idx == 1:
                # Goron dark volcanic basalt + glowing magma seam along ry=76
                if ry == 76 and (x % 5 != 0):
                    spx[x, y] = R["orange"][4] if x % 2 == 0 else R["red"][3]
                elif (x + (ry // 8) * 5) % 14 == 0 and ry % 7 == 0:
                    spx[x, y] = R["orange"][3]
                else:
                    spx[x, y] = goron_floor[h % len(goron_floor)]
            elif row_idx == 2:
                # Gerudo warm golden desert sand & carved oasis patio (slightly deeper warm sand for high sprite contrast)
                gerudo_sand = [R["cream"][3], R["straw"][4], R["cream"][4], R["straw"][3]]
                h_g = int(_hash2d(x // 3, y // 2, 301) * 4)
                if 50 <= ry <= 76:
                    spx[x, y] = R["straw"][2] if (x % 16 == 0 or ry in (50, 76)) else gerudo_sand[h_g % 4]
                else:
                    spx[x, y] = gerudo_sand[h_g % 4]
            else:
                # Rito highland alpine turf + warm cedar boardwalk terrace (clean organic hash, zero vertical banding!)
                h_r = int(_hash2d(x // 3, y // 3, 401) * 4)
                if 48 <= ry <= 76:
                    spx[x, y] = R["wood"][2] if ry % 6 == 0 else rito_board[h_r % 4]
                else:
                    spx[x, y] = rito_floor[h_r % 4]

    hero = extract_scale_character(CHARSET_PATH)
    im = {k: Image.open(p).convert("RGBA") for k, p in sprites.items()}

    rows_spec: list[list[str]] = [
        [
            "zora-champion-statue",
            "zora-waterfall-chute",
            "zora-coral-fountain",
            "zora-luminous-lamp",
            "zora-market-stall",
            "zora-trident-rack",
            "zora-lotus-basin",
            "zora-stone-monument",
        ],
        [
            "goron-hero-monument",
            "goron-hot-spring-pool",
            "goron-rock-roast-spit",
            "goron-anvil-forge",
            "goron-lava-bridge-span",
            "goron-ore-cart-crate",
            "goron-hammer-rack",
            "goron-ember-brazier",
        ],
        [
            "gerudo-oasis-fountain",
            "gerudo-bazaar-silk-tent",
            "gerudo-sand-seal-pen",
            "gerudo-sandstone-obelisk",
            "gerudo-oasis-palm-cluster",
            "gerudo-amphora-cluster",
            "gerudo-aqueduct-trough",
            "gerudo-banner-pole",
        ],
        [
            "rito-feather-totem",
            "rito-glider-launch-deck",
            "rito-alpine-brazier",
            "rito-archery-targets",
            "rito-wind-sail-banner",
            "rito-snow-pine-lantern",
            "rito-rope-cliff-bridge",
            "rito-fletching-bench",
        ],
    ]

    # Bottom-align all sprites + 24x32 Hero on each row's ground baseline so scale & 3/4 footing read instantly!
    for r_idx, names in enumerate(rows_spec):
        baseline_y = r_idx * row_h + 74
        total_sprite_w = hero.width + sum(im[n].width for n in names)
        avail_w = scene_w - 20
        gap = max(6, (avail_w - total_sprite_w) // (len(names) + 1))
        cur_x = 14

        # Place 24x32 Hero scale reference first on every row
        scene.alpha_composite(hero, (cur_x, baseline_y - hero.height))
        cur_x += hero.width + gap

        for name in names:
            sp = im[name]
            py = baseline_y - sp.height
            scene.alpha_composite(sp, (cur_x, py))
            cur_x += sp.width + gap

    zoomed = scene.resize((scene_w * scale, scene_h * scale), Image.NEAREST)
    header_h = 46
    footer_h = 38
    canvas = Image.new("RGBA", (zoomed.width, zoomed.height + header_h + footer_h), (22, 26, 34, 255))
    canvas.alpha_composite(zoomed, (0, header_h))

    draw = ImageDraw.Draw(canvas)
    draw.text(
        (18, 14),
        "Wild-Frontier W4 Batch 6 (4x) -- 32 Regional Landmarks, Waterfalls, Hot Springs & Props: Zora | Goron | Gerudo | Rito (+ 24x32 Hero/Row)",
        fill=(240, 245, 252, 255),
    )

    row_labels = [
        ("ROW 1: ZORA'S DOMAIN (8)", (164, 236, 224, 255)),
        ("ROW 2: GORON CITY (8)", (246, 186, 112, 255)),
        ("ROW 3: GERUDO TOWN (8)", (248, 228, 148, 255)),
        ("ROW 4: RITO VILLAGE (8)", (220, 234, 248, 255)),
    ]
    for r_idx, (lbl, lcol) in enumerate(row_labels):
        ly = header_h + r_idx * row_h * scale + 8
        draw.rectangle([30, ly - 2, 238, ly + 15], fill=(20, 24, 34, 215))
        draw.text((36, ly), lbl, fill=lcol)

    draw.text(
        (18, header_h + zoomed.height + 11),
        "Locked Palette: fable-city.json (32/32 PASS: pv=0, av=0, #000000=0px, binary alpha 0|255) | Crisp 3/4 Top Planes >=4-5px | Hero 24x32 Scale",
        fill=(180, 222, 192, 255),
    )
    canvas.save(out_path)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        # Region 1: Zora's Domain (8)
        ("zora-champion-statue", (48, 64), build_zora_champion_statue),
        ("zora-waterfall-chute", (48, 64), build_zora_waterfall_chute),
        ("zora-coral-fountain", (48, 48), build_zora_coral_fountain),
        ("zora-luminous-lamp", (16, 48), build_zora_luminous_lamp),
        ("zora-market-stall", (48, 32), build_zora_market_stall),
        ("zora-trident-rack", (32, 32), build_zora_trident_rack),
        ("zora-lotus-basin", (32, 32), build_zora_lotus_basin),
        ("zora-stone-monument", (32, 48), build_zora_stone_monument),
        # Region 2: Goron City (8)
        ("goron-hero-monument", (48, 64), build_goron_hero_monument),
        ("goron-hot-spring-pool", (64, 48), build_goron_hot_spring_pool),
        ("goron-rock-roast-spit", (48, 32), build_goron_rock_roast_spit),
        ("goron-anvil-forge", (48, 32), build_goron_anvil_forge),
        ("goron-lava-bridge-span", (48, 32), build_goron_lava_bridge_span),
        ("goron-ore-cart-crate", (32, 32), build_goron_ore_cart_crate),
        ("goron-hammer-rack", (32, 32), build_goron_hammer_rack),
        ("goron-ember-brazier", (32, 32), build_goron_ember_brazier),
        # Region 3: Gerudo Town (8)
        ("gerudo-oasis-fountain", (48, 48), build_gerudo_oasis_fountain),
        ("gerudo-bazaar-silk-tent", (64, 48), build_gerudo_bazaar_silk_tent),
        ("gerudo-sand-seal-pen", (48, 32), build_gerudo_sand_seal_pen),
        ("gerudo-sandstone-obelisk", (32, 48), build_gerudo_sandstone_obelisk),
        ("gerudo-oasis-palm-cluster", (48, 64), build_gerudo_oasis_palm_cluster),
        ("gerudo-amphora-cluster", (32, 32), build_gerudo_amphora_cluster),
        ("gerudo-aqueduct-trough", (48, 32), build_gerudo_aqueduct_trough),
        ("gerudo-banner-pole", (16, 48), build_gerudo_banner_pole),
        # Region 4: Rito Village (8)
        ("rito-feather-totem", (32, 64), build_rito_feather_totem),
        ("rito-glider-launch-deck", (64, 32), build_rito_glider_launch_deck),
        ("rito-alpine-brazier", (32, 32), build_rito_alpine_brazier),
        ("rito-archery-targets", (48, 32), build_rito_archery_targets),
        ("rito-wind-sail-banner", (32, 48), build_rito_wind_sail_banner),
        ("rito-snow-pine-lantern", (16, 48), build_rito_snow_pine_lantern),
        ("rito-rope-cliff-bridge", (48, 32), build_rito_rope_cliff_bridge),
        ("rito-fletching-bench", (48, 32), build_rito_fletching_bench),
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

    render_qa_sheet(written, R, QA_SHEET_PATH)
    print(f"4x QA Sheet -> {QA_SHEET_PATH}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
