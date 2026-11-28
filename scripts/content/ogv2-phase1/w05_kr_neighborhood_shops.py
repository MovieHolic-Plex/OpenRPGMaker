#!/usr/bin/env python3
"""Worker P1-05: Korean Neighborhood Shops (6 sprites, Carbon Medium 1-pass).

Generates 6 authentic 3/4 top-down Korean neighborhood commercial/sangga buildings
strictly locked to `fable-city.json` (pv=0, av=0, pure_black=0, zero English text):
  1. mc-bld-kr-hanokcafe.png  (80x96, 5x6) - 달빛다방 (renovated Bukchon/Ikseon Hanok cafe)
  2. mc-bld-kr-laundry.png    (64x96, 4x6) - 깨끗한세탁 / 세탁·수선 (clean urethane roof y=16..31)
  3. mc-bld-kr-realty.png     (64x96, 4x6) - 행복부동산 / 공인중개사 (listing grid window + water tank)
  4. mc-bld-kr-lotto.png      (64x80, 4x5) - 명당복권방 (1-story lotto & snack shop + clover sign)
  5. mc-bld-kr-stationery.png (64x96, 4x6) - 새싹문구 (school-front stationery + gacha & toy rack)
  6. mc-bld-kr-florist.png    (64x96, 4x6) - 향기화원 (rooftop greenhouse + cream brick + flower buckets)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Sequence

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/modern-city/ogv2-phase1-kr-blds/pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Typed accessor for `fable-city.json` color ramps."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [
                (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
                for h in hex_list
            ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """Integer-grid RGBA pixel canvas with zero alpha blending."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: Sequence[str],
        fg: RGBA,
        shadow: RGBA | None = None,
    ) -> int:
        if shadow is not None:
            for dy, r in enumerate(rows):
                for dx, ch in enumerate(r):
                    if ch == "1":
                        self.set(x0 + dx + 1, y0 + dy + 1, shadow)
                        self.set(x0 + dx, y0 + dy + 1, shadow)
        max_w = 0
        for dy, r in enumerate(rows):
            max_w = max(max_w, len(r))
            for dx, ch in enumerate(r):
                if ch == "1":
                    self.set(x0 + dx, y0 + dy, fg)
        return max_w

    def text_hangul(
        self,
        x0: int,
        y0: int,
        glyphs: Sequence[Sequence[str]],
        fg: RGBA,
        shadow: RGBA | None = None,
        gap: int = 1,
    ) -> None:
        cx = x0
        for g in glyphs:
            w = self.bitmap(cx, y0, g, fg, shadow=shadow)
            cx += w + gap

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [col for row in self.px for col in row]
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Hand-tuned crisp Korean Hangul pixel glyphs (zero Latin characters)
# ---------------------------------------------------------------------------
GLYPHS_10: dict[str, tuple[str, ...]] = {
    # 달빛다방 (9w x 10h)
    "달": (
        "111100100",
        "100000100",
        "100000111",
        "111100100",
        "000000000",
        "011111100",
        "000000100",
        "011111100",
        "010000000",
        "011111100",
    ),
    "빛": (
        "100010010",
        "111110010",
        "100010010",
        "111110010",
        "000000000",
        "000110000",
        "011111100",
        "000110000",
        "001001000",
        "010000100",
    ),
    "다": (
        "000000100",
        "111110100",
        "100000100",
        "100000100",
        "100000111",
        "100000100",
        "100000100",
        "111110100",
        "000000100",
        "000000000",
    ),
    "방9": (
        "100010100",
        "100010100",
        "111110111",
        "100010100",
        "111110100",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    # 세탁·수선 (8w x 10h)
    "세": (
        "00000101",
        "01000101",
        "01000101",
        "01001101",
        "10100101",
        "10100101",
        "10100101",
        "10100101",
        "00000101",
        "00000000",
    ),
    "탁": (
        "11110100",
        "10000100",
        "11100111",
        "10000100",
        "11110100",
        "00000000",
        "01111110",
        "00000010",
        "00000010",
        "00000010",
    ),
    "·": (
        "00",
        "00",
        "00",
        "00",
        "11",
        "11",
        "00",
        "00",
        "00",
        "00",
    ),
    "수": (
        "00011000",
        "00100100",
        "01000010",
        "10000001",
        "00000000",
        "11111111",
        "00011000",
        "00011000",
        "00011000",
        "00000000",
    ),
    "선": (
        "01000010",
        "01000010",
        "10101110",
        "10100010",
        "10100010",
        "00000000",
        "01000000",
        "01000000",
        "01000000",
        "01111110",
    ),
    # 공인중개사 (8w x 10h)
    "공": (
        "01111110",
        "00000010",
        "00010000",
        "00010000",
        "11111111",
        "00000000",
        "00111100",
        "01000010",
        "01000010",
        "00111100",
    ),
    "인": (
        "01110010",
        "10001010",
        "10001010",
        "10001010",
        "01110010",
        "00000000",
        "01000000",
        "01000000",
        "01000000",
        "01111110",
    ),
    "중": (
        "01111110",
        "00100100",
        "01000010",
        "00000000",
        "11111111",
        "00011000",
        "00000000",
        "00111100",
        "01000010",
        "00111100",
    ),
    "개": (
        "00001001",
        "11101001",
        "00101001",
        "00101001",
        "00101111",
        "00101001",
        "00101001",
        "00101001",
        "00001001",
        "00000000",
    ),
    "사": (
        "00000100",
        "01100100",
        "01100100",
        "01100100",
        "10010111",
        "10010100",
        "10010100",
        "10010100",
        "00000100",
        "00000000",
    ),
    # 새싹문구 (9w x 10h)
    "새": (
        "000010001",
        "010010001",
        "010010001",
        "010010001",
        "101011111",
        "101010001",
        "101010001",
        "101010001",
        "000010001",
        "000000000",
    ),
    "싹": (
        "010010010",
        "010010010",
        "101101011",
        "101101010",
        "101101010",
        "000000000",
        "011111110",
        "000000010",
        "000000010",
        "000000010",
    ),
    "문": (
        "011111110",
        "010000010",
        "011111110",
        "000000000",
        "111111111",
        "000010000",
        "000010000",
        "010000000",
        "010000000",
        "011111110",
    ),
    "구": (
        "011111110",
        "000000010",
        "000000010",
        "000000010",
        "000000000",
        "111111111",
        "000010000",
        "000010000",
        "000010000",
        "000000000",
    ),
    # 향기화원
    "향": (
        "011100100",
        "000000111",
        "011100100",
        "100010111",
        "011100100",
        "000000000",
        "001111100",
        "010000010",
        "010000010",
        "001111100",
    ),
    "기": (
        "00000010",
        "11111010",
        "00001010",
        "00001010",
        "00001010",
        "00001010",
        "00001010",
        "00001010",
        "00000010",
        "00000000",
    ),
    "화": (
        "011100100",
        "000000100",
        "011100100",
        "100010100",
        "011100111",
        "000000100",
        "001000100",
        "111110100",
        "000000100",
        "000000000",
    ),
    "원": (
        "011100010",
        "100010010",
        "011100010",
        "000000010",
        "111110010",
        "001001110",
        "000000000",
        "010000000",
        "010000000",
        "011111110",
    ),
}

# 11h glyphs for 명당복권방 (8w x 11h)
GLYPHS_11: dict[str, tuple[str, ...]] = {
    "명": (
        "11110001",
        "10010111",
        "10010001",
        "10010111",
        "11110001",
        "00000000",
        "00111100",
        "01000010",
        "01000010",
        "01000010",
        "00111100",
    ),
    "당": (
        "11110100",
        "10000100",
        "10000111",
        "10000100",
        "11110100",
        "00000000",
        "00111100",
        "01000010",
        "01000010",
        "01000010",
        "00111100",
    ),
    "복": (
        "01000010",
        "01111110",
        "01000010",
        "01111110",
        "00000000",
        "00011000",
        "11111111",
        "00000000",
        "01111110",
        "00000010",
        "00000010",
    ),
    "권": (
        "11111001",
        "00001001",
        "00001001",
        "00000001",
        "11111001",
        "00100111",
        "00100001",
        "00000000",
        "01000000",
        "01000000",
        "01111110",
    ),
    "방": (
        "10010100",
        "10010100",
        "11110111",
        "10010100",
        "11110100",
        "00000000",
        "00111100",
        "01000010",
        "01000010",
        "01000010",
        "00111100",
    ),
}

# 7h glyphs for 2F 세무사 sub-sign (7w x 7h)
GLYPHS_7: dict[str, tuple[str, ...]] = {
    "세": (
        "0100101",
        "0100101",
        "0101101",
        "1010101",
        "1010101",
        "1010101",
        "0000101",
    ),
    "무": (
        "0111110",
        "0100010",
        "0111110",
        "0000000",
        "1111111",
        "0001000",
        "0001000",
    ),
    "사": (
        "0100100",
        "0100100",
        "0100111",
        "1010100",
        "1010100",
        "1010100",
        "0000100",
    ),
}


def draw_glass_pane(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tint: str = "glass",
    bright: bool = False,
) -> None:
    """Fill a window pane with subtle top-to-bottom sky gradient and diagonal specular sheen."""
    h = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        rel = (y - y0) / h
        if bright:
            idx = 4 if rel < 0.45 else (3 if rel < 0.8 else 2)
        else:
            idx = 3 if rel < 0.4 else (2 if rel < 0.8 else 1)
        for x in range(x0, x1 + 1):
            cv.set(x, y, pb.c(tint, idx))
    # Crisp 2-line diagonal highlight
    span = min(x1 - x0, y1 - y0)
    for d in range(1, max(2, span - 1)):
        if x0 + d <= x1 and y0 + span - d <= y1:
            cv.set(x0 + d, y0 + max(0, min(h, 6 - d)), pb.c("white", 6))
        if x0 + d + 2 <= x1 and y0 + 1 + max(0, 5 - d) <= y1 and 5 - d >= 0:
            cv.set(x0 + d + 2, y0 + 1 + (5 - d), pb.c(tint, 5))


def draw_flat_parapet_roof(
    cv: Canvas,
    pb: PaletteBank,
    *,
    w: int,
    y_top: int,
    y_back_end: int,
    y_front_start: int,
    y_front_end: int,
    deck_ramp: str,
    deck_indices: tuple[int, int, int],
    parapet_ramp: str = "concrete",
) -> None:
    """Render an authentic 3/4 flat Korean sangga roof with stepped corners, inner shadows, and cornice."""
    # Back parapet coping
    cv.rect(2, y_top, w - 3, y_top + 2, pb.c(parapet_ramp, 5))
    cv.hline(3, w - 4, y_top, pb.c(parapet_ramp, 1))
    cv.hline(3, w - 4, y_top + 1, pb.c(parapet_ramp, 6))
    cv.hline(2, w - 3, y_top + 2, pb.c(parapet_ramp, 4))

    # Side parapet coping walls
    cv.rect(1, y_top + 1, 3, y_front_start, pb.c(parapet_ramp, 5))
    cv.vline(1, y_top + 1, y_front_start, pb.c(parapet_ramp, 0))
    cv.vline(3, y_top + 3, y_front_start, pb.c(parapet_ramp, 3))

    cv.rect(w - 4, y_top + 1, w - 2, y_front_start, pb.c(parapet_ramp, 4))
    cv.vline(w - 4, y_top + 3, y_front_start, pb.c(parapet_ramp, 2))
    cv.vline(w - 2, y_top + 1, y_front_start, pb.c(parapet_ramp, 0))

    # Inner south-facing back parapet face
    for y in range(y_top + 3, y_back_end + 1):
        shade = 3 if y < (y_top + y_back_end) // 2 else 2
        for x in range(4, w - 4):
            c = pb.c(parapet_ramp, shade + (1 if (x + y) % 7 == 0 else 0))
            cv.set(x, y, c)
    cv.hline(4, w - 5, y_back_end, pb.c(parapet_ramp, 1))

    # Flat 3/4 roof deck with expansion joint seams & top-left illumination
    lo, mid, hi = deck_indices
    for y in range(y_back_end + 1, y_front_start):
        for x in range(4, w - 4):
            # Subtle top-left to bottom-right light gradient
            bias = (1 if x < w // 2 and y < (y_back_end + y_front_start) // 2 else 0)
            idx = mid + bias
            # Seam grid every 12px horizontally & 7px vertically
            if (x - 4) % 13 == 0 or (y - y_back_end) % 7 == 0:
                idx = lo
            elif (x * 5 + y * 3) % 19 == 0:
                idx = hi
            # Inner north/west parapet cast shadow (top-left light -> shadow below north & right of west)
            if y == y_back_end + 1 or x == 4:
                idx = max(0, lo - 1) if lo > 0 else lo
            cv.set(x, y, pb.c(deck_ramp, idx))

    # Front parapet coping + cornice
    cv.hline(1, w - 2, y_front_start, pb.c(parapet_ramp, 6))
    cv.hline(1, w - 2, y_front_start + 1, pb.c(parapet_ramp, 4))
    if y_front_end >= y_front_start + 2:
        cv.rect(1, y_front_start + 2, w - 2, y_front_end - 1, pb.c(parapet_ramp, 3))
    cv.hline(1, w - 2, y_front_end, pb.c(parapet_ramp, 0))
    cv.vline(1, y_front_start, y_front_end, pb.c(parapet_ramp, 0))
    cv.vline(w - 2, y_front_start, y_front_end, pb.c(parapet_ramp, 0))
    # Cornice vertical joints
    for x in range(10, w - 6, 12):
        cv.set(x, y_front_start + 1, pb.c(parapet_ramp, 2))


# ---------------------------------------------------------------------------
# 1. mc-bld-kr-hanokcafe.png (80x96, 5x6 tiles) — 달빛다방
# ---------------------------------------------------------------------------
def build_hanokcafe(pb: PaletteBank) -> Canvas:
    w, h = 80, 96
    cv = Canvas(w, h)

    # --- A. Authentic Korean Giwa 3/4 Roof (y=3..37, straight horizontal ridge & eaves) ---
    # Main horizontal ridge (용마루) — straight across x=6..73, y=3..8
    cv.hline(7, 72, 3, pb.c("kawara", 0))
    cv.hline(6, 73, 4, pb.c("kawara", 6))
    cv.hline(6, 73, 5, pb.c("kawara", 4))
    cv.hline(6, 73, 6, pb.c("kawara", 2))
    cv.hline(6, 73, 7, pb.c("kawara", 5))
    cv.hline(6, 73, 8, pb.c("kawara", 1))
    # Ridge vertical tile course ticks
    for x in range(9, 71, 4):
        cv.set(x, 5, pb.c("kawara", 2))
        cv.set(x, 7, pb.c("kawara", 3))
    # Korean 망와 (straight flat ridge end-caps, NO upturned Chinese horns)
    for rx in (5, 6, 73, 74):
        cv.vline(rx, 3, 8, pb.c("kawara", 1))
    cv.rect(6, 3, 8, 8, pb.c("kawara", 3))
    cv.rect(71, 3, 73, 8, pb.c("kawara", 3))
    cv.set(7, 4, pb.c("kawara", 6))
    cv.set(72, 4, pb.c("kawara", 6))
    cv.frame(5, 3, 8, 8, pb.c("kawara", 0))
    cv.frame(71, 3, 74, 8, pb.c("kawara", 0))

    # Sloped 3/4 giwa tile plane (y=9..35) gently widening from x=4..75 to x=1..78
    for y in range(9, 36):
        inset = 4 if y < 14 else (3 if y < 21 else (2 if y < 28 else 1))
        xl, xr = inset, w - 1 - inset
        # Side descending ridges (내림마루)
        cv.set(xl, y, pb.c("kawara", 0))
        cv.set(xl + 1, y, pb.c("kawara", 5 if y % 3 != 0 else 3))
        cv.set(xl + 2, y, pb.c("kawara", 2))
        cv.set(xr, y, pb.c("kawara", 0))
        cv.set(xr - 1, y, pb.c("kawara", 3 if y % 3 != 0 else 1))
        cv.set(xr - 2, y, pb.c("kawara", 2))

        # Giwa tile channels (숫기와 convex rolls + 암기와 concave pans)
        sun_boost = 1 if y < 20 else 0
        for x in range(xl + 3, xr - 2):
            m = (x - 6) % 4
            if m == 0:
                # 숫기와 convex ridge (lit on left)
                idx = 4 + sun_boost if y % 4 != 0 else 3
                cv.set(x, y, pb.c("kawara", idx))
            elif m == 1:
                # 숫기와 shadow side
                cv.set(x, y, pb.c("kawara", 2 if y % 4 != 0 else 1))
            elif m == 2:
                # 암기와 concave pan
                cv.set(x, y, pb.c("ibushi", 2 + sun_boost if y % 4 != 3 else 1))
            else:
                # Tile trough crease
                cv.set(x, y, pb.c("kawara", 1 if y > 12 else 0))

    # Straight horizontal Korean eave line (처마 + 수막새 round end-tiles, y=36..37)
    cv.hline(1, 78, 36, pb.c("kawara", 1))
    cv.hline(1, 78, 37, pb.c("kawara", 0))
    for x in range(5, 75, 4):
        # Round 수막새 lotus end-cap
        cv.set(x, 35, pb.c("kawara", 5))
        cv.set(x + 1, 35, pb.c("kawara", 4))
        cv.set(x, 36, pb.c("kawara", 6))
        cv.set(x + 1, 36, pb.c("kawara", 3))

    # --- B. Exposed Pine Rafters (서까래) & Timber Beam (y=38..43) ---
    cv.rect(3, 38, 76, 40, pb.c("wood", 0))
    for x in range(5, 75, 4):
        cv.set(x, 38, pb.c("cedar", 5))
        cv.set(x + 1, 38, pb.c("cedar", 4))
        cv.set(x, 39, pb.c("cedar", 4))
        cv.set(x + 1, 39, pb.c("cedar", 2))
    # Main horizontal timber lintel beam (보/도리)
    cv.hline(3, 76, 41, pb.c("wood", 4))
    cv.hline(3, 76, 42, pb.c("wood", 3))
    cv.hline(3, 76, 43, pb.c("wood", 1))

    # --- C. Facade Body Frame (x=3..76, y=44..94) ---
    # White lime plaster (회벽) upper clerestory zone (y=44..57)
    for y in range(44, 58):
        for x in range(4, 76):
            idx = 6 if (x + y * 3) % 11 != 0 else 5
            if y == 44:
                idx = 4
            cv.set(x, y, pb.c("cream", idx))
    # Timber posts (기둥) dividing 5 bays
    post_xs = [3, 4, 18, 19, 31, 32, 47, 48, 60, 61, 75, 76]
    for px in post_xs:
        shade = 4 if px % 2 == 1 else 3
        cv.vline(px, 41, 93, pb.c("wood", shade))
    cv.vline(3, 41, 94, pb.c("wood", 0))
    cv.vline(76, 41, 94, pb.c("wood", 0))

    # Clerestory warm pine lattice transoms (완자살 광창) in 4 side bays + center medallion
    for bx0, bx1 in ((6, 16), (21, 29), (50, 58), (63, 73)):
        cv.frame(bx0, 46, bx1, 54, pb.c("wood", 2))
        cv.rect(bx0 + 1, 47, bx1 - 1, 53, pb.c("cream", 5))
        # Warm glowing hanji interior + pine lattice bars
        for y in range(47, 54):
            for x in range(bx0 + 1, bx1):
                if (x - bx0) % 3 == 0 or y == 50:
                    cv.set(x, y, pb.c("cedar", 4))
                else:
                    cv.set(x, y, pb.c("yellow", 5 if y < 50 else 4))
    # Center transom decorative roundel (태극/만자 목조 장식)
    cv.frame(34, 46, 45, 54, pb.c("wood", 2))
    cv.rect(35, 47, 44, 53, pb.c("cream", 6))
    for x in range(36, 44, 2):
        cv.vline(x, 47, 53, pb.c("cedar", 4))
    cv.hline(35, 44, 50, pb.c("cedar", 4))

    # Middle horizontal timber tie-beam (중방, y=55..57)
    cv.hline(3, 76, 55, pb.c("wood", 4))
    cv.hline(3, 76, 56, pb.c("wood", 2))
    cv.hline(3, 76, 57, pb.c("wood", 0))

    # --- D. Signboard Zone & White Plaster / Brick Frieze (y=58..70) ---
    for y in range(58, 71):
        for x in range(4, 76):
            if x not in post_xs:
                cv.set(x, y, pb.c("white", 6 if (x + y) % 5 != 0 else 5))

    # Warm hanging Korean cafe lantern sconces on side bays (x=9..13, x=66..70)
    for lx in (10, 68):
        cv.hline(lx - 1, lx + 2, 60, pb.c("wood", 1))
        cv.rect(lx - 1, 61, lx + 2, 66, pb.c("yellow", 5))
        cv.rect(lx, 62, lx + 1, 65, pb.c("orange", 4))
        cv.frame(lx - 2, 60, lx + 3, 67, pb.c("wood", 1))
        cv.hline(lx - 1, lx + 2, 68, pb.c("wood", 2))

    # Handcrafted zelkova/cedar wooden signboard (현판: 달빛다방) at x=15..64, y=57..70
    cv.rect(15, 57, 64, 70, pb.c("wood", 1))
    cv.frame(15, 57, 64, 70, pb.c("wood", 0))
    cv.frame(16, 58, 63, 69, pb.c("cedar", 4))
    for y in range(59, 69):
        for x in range(17, 63):
            grain = 2 if (x // 5 + y) % 3 == 0 else 1
            cv.set(x, y, pb.c("wood", grain))
    # Brass corner studs
    for cx, cy in ((16, 58), (63, 58), (16, 69), (63, 69)):
        cv.set(cx, cy, pb.c("yellow", 4))

    # Crescent moon emblem on left of signboard (x=18..21, y=60..66)
    moon = (
        "0110",
        "1100",
        "1100",
        "1100",
        "1100",
        "0110",
    )
    cv.bitmap(18, 61, moon, pb.c("yellow", 5))

    # Crisp Hangul 달빛다방 (x=23..61, y=59..68)
    cv.text_hangul(
        23,
        59,
        [GLYPHS_10["달"], GLYPHS_10["빛"], GLYPHS_10["다"], GLYPHS_10["방9"]],
        fg=pb.c("cream", 6),
        shadow=pb.c("wood", 0),
        gap=1,
    )

    # Lower horizontal lintel (인방, y=71..72)
    cv.hline(3, 76, 71, pb.c("wood", 3))
    cv.hline(3, 76, 72, pb.c("wood", 1))

    # --- E. 1F Renovated Hanok Cafe Storefront (y=73..95, entrance at dx=2: x=32..47) ---
    # Traditional Korean 화방벽 (grey brick & granite dado) along y=85..92 on side bays
    for y in range(85, 93):
        for x in range(4, 76):
            if 31 <= x <= 48:
                continue
            if y == 85:
                cv.set(x, y, pb.c("cedar", 3))
            elif (y - 86) % 3 == 0 or (x + (y // 3) * 3) % 6 == 0:
                cv.set(x, y, pb.c("stone", 5))
            else:
                cv.set(x, y, pb.c("kawara", 2 if (x + y) % 4 != 0 else 3))

    # Granite foundation plinth (기단, y=92..94) + ground contact shadow (y=95)
    cv.rect(2, 92, 77, 94, pb.c("stone", 4))
    cv.hline(2, 77, 92, pb.c("stone", 6))
    cv.hline(2, 77, 94, pb.c("stone", 1))
    for x in range(10, 72, 11):
        cv.vline(x, 92, 94, pb.c("stone", 2))
    cv.hline(2, 78, 95, pb.c("pavement", 0))
    cv.vline(77, 42, 95, pb.c("pavement", 0))

    # Left bay renovated Hanok picture window (x=6..29, y=73..85)
    cv.frame(6, 73, 29, 85, pb.c("cedar", 4))
    cv.frame(5, 73, 30, 85, pb.c("wood", 1))
    draw_glass_pane(cv, pb, 7, 74, 28, 84, bright=False)
    # Warm cafe interior: amber pendant lights + espresso drip counter + cups
    for lx in (12, 22):
        cv.vline(lx, 74, 76, pb.c("wood", 1))
        cv.hline(lx - 1, lx + 1, 77, pb.c("yellow", 5))
        cv.set(lx, 78, pb.c("orange", 4))
    cv.rect(8, 82, 27, 84, pb.c("cedar", 4))
    cv.rect(10, 80, 12, 81, pb.c("white", 6))
    cv.rect(15, 79, 18, 81, pb.c("steel", 5))
    cv.rect(21, 80, 23, 81, pb.c("midori", 5))
    # Traditional pine lattice side mullions (격자창 border)
    for x in (9, 26):
        cv.vline(x, 74, 84, pb.c("cedar", 4))
    cv.hline(7, 9, 78, pb.c("cedar", 4))
    cv.hline(26, 28, 78, pb.c("cedar", 4))

    # Right bay renovated Hanok picture window (x=50..73, y=73..85)
    cv.frame(50, 73, 73, 85, pb.c("cedar", 4))
    cv.frame(49, 73, 74, 85, pb.c("wood", 1))
    draw_glass_pane(cv, pb, 51, 74, 72, 84, bright=False)
    # Warm cafe interior seating + hanging scroll & tea table
    cv.vline(58, 74, 76, pb.c("wood", 1))
    cv.hline(57, 59, 77, pb.c("yellow", 5))
    cv.rect(64, 76, 68, 81, pb.c("cream", 5))
    cv.hline(65, 67, 78, pb.c("wood", 2))
    cv.rect(53, 82, 70, 84, pb.c("cedar", 4))
    cv.rect(56, 80, 58, 81, pb.c("cream", 6))
    cv.rect(61, 80, 62, 81, pb.c("foliage", 5))
    for x in (53, 70):
        cv.vline(x, 74, 84, pb.c("cedar", 4))
    cv.hline(51, 53, 78, pb.c("cedar", 4))
    cv.hline(70, 72, 78, pb.c("cedar", 4))

    # --- Center Entrance Door at dx=2 (x=32..47, y=73..94): Sliding Wooden-Glass Hanok Door ---
    cv.frame(31, 72, 48, 93, pb.c("wood", 0))
    cv.frame(32, 73, 47, 92, pb.c("cedar", 4))
    # Double sliding leaf split at x=39/40
    draw_glass_pane(cv, pb, 33, 74, 39, 88, bright=True)
    draw_glass_pane(cv, pb, 40, 74, 46, 88, bright=True)
    # Warm amber glow inside upper doorway
    cv.rect(34, 75, 38, 77, pb.c("yellow", 4))
    cv.rect(41, 75, 45, 77, pb.c("yellow", 4))
    # Pine lattice muntins & lower kickboard (세살 미서기문)
    cv.vline(39, 73, 92, pb.c("cedar", 3))
    cv.vline(40, 73, 92, pb.c("wood", 2))
    for hy in (78, 83):
        cv.hline(33, 46, hy, pb.c("cedar", 4))
    cv.vline(36, 74, 88, pb.c("cedar", 4))
    cv.vline(43, 74, 88, pb.c("cedar", 4))
    # Wooden bottom panel + sliding handles
    cv.rect(33, 89, 38, 91, pb.c("cedar", 3))
    cv.rect(41, 89, 46, 91, pb.c("cedar", 3))
    cv.vline(38, 84, 86, pb.c("wood", 0))
    cv.vline(41, 84, 86, pb.c("wood", 0))
    # Granite stepping stone (디딤돌) at dx=2
    cv.rect(31, 93, 48, 95, pb.c("stone", 5))
    cv.hline(31, 48, 93, pb.c("stone", 6))
    cv.frame(31, 93, 48, 95, pb.c("stone", 1))

    # Potted Korean pine/bamboo in Onggi jar & wooden cafe menu board beside entrance
    # Left Onggi planter (x=25..30, y=85..94)
    cv.rect(26, 89, 29, 93, pb.c("cha", 3))
    cv.vline(26, 89, 93, pb.c("cha", 1))
    cv.hline(25, 30, 89, pb.c("cha", 4))
    cv.rect(26, 85, 29, 88, pb.c("foliage", 3))
    cv.set(27, 84, pb.c("foliage", 5))
    cv.set(28, 85, pb.c("foliage", 5))
    cv.set(26, 86, pb.c("foliage", 4))

    # Right wooden menu easel (입간판, x=49..55, y=86..94)
    cv.rect(50, 86, 55, 93, pb.c("cedar", 4))
    cv.frame(50, 86, 55, 93, pb.c("wood", 1))
    cv.rect(51, 87, 54, 91, pb.c("cream", 6))
    cv.hline(51, 54, 88, pb.c("wood", 2))
    cv.hline(51, 53, 90, pb.c("orange", 3))
    cv.set(50, 94, pb.c("wood", 0))
    cv.set(55, 94, pb.c("wood", 0))

    return cv


# ---------------------------------------------------------------------------
# 2. mc-bld-kr-laundry.png (64x96, 4x6 tiles) — 깨끗한세탁 / 세탁·수선
#    CRITICAL: Clean unobstructed 3/4 green urethane roof surface in y=16..31!
# ---------------------------------------------------------------------------
def build_laundry(pb: PaletteBank) -> Canvas:
    w, h = 64, 96
    cv = Canvas(w, h)

    # --- A. Roof: Parapet along y=3..15, CLEAN Green Urethane Deck y=16..31 ---
    # Back parapet coping (y=3..5) & inner wall (y=6..14)
    cv.hline(3, w - 4, 3, pb.c("concrete", 1))
    cv.hline(2, w - 3, 4, pb.c("concrete", 6))
    cv.hline(2, w - 3, 5, pb.c("concrete", 4))
    for y in range(6, 14):
        shade = 3 if y < 10 else 2
        for x in range(4, w - 4):
            cv.set(x, y, pb.c("concrete", shade + (1 if (x + y) % 8 == 0 else 0)))
    # Two compact low wall vents strictly inside back parapet (y=8..12, NOT in y=16..31!)
    for vx in (14, 42):
        cv.frame(vx, 8, vx + 6, 12, pb.c("steel", 1))
        cv.rect(vx + 1, 9, vx + 5, 11, pb.c("steel", 4))
        cv.hline(vx + 1, vx + 5, 10, pb.c("steel", 2))
    # Urethane waterproof base cove (y=14..15)
    cv.hline(4, w - 5, 14, pb.c("green", 1))
    cv.hline(4, w - 5, 15, pb.c("green", 2))

    # Side parapet coping walls (x=1..3, x=60..62)
    cv.rect(1, 4, 3, 29, pb.c("concrete", 5))
    cv.vline(1, 4, 31, pb.c("concrete", 0))
    cv.vline(3, 6, 28, pb.c("concrete", 3))
    cv.rect(w - 4, 4, w - 2, 29, pb.c("concrete", 4))
    cv.vline(w - 4, 6, 28, pb.c("concrete", 2))
    cv.vline(w - 2, 4, 31, pb.c("concrete", 0))

    # CLEAN unobstructed flat green urethane roof surface (y=16..28)
    for y in range(16, 29):
        for x in range(4, w - 4):
            # Subtle urethane waterproof top-left highlight & expansion joint grid
            idx = 3 if (x < 34 and y < 23) else 2
            if (x - 4) % 14 == 0 or y == 22:
                col = pb.c("midori", 3)
            elif (x * 7 + y * 5) % 23 == 0:
                col = pb.c("green", 4)
            elif x == 4 or y == 16:
                col = pb.c("green", 1)
            else:
                col = pb.c("green", idx)
            cv.set(x, y, col)

    # Low front parapet coping (y=29..31)
    cv.hline(2, w - 3, 29, pb.c("concrete", 6))
    cv.hline(2, w - 3, 30, pb.c("concrete", 4))
    cv.hline(1, w - 2, 31, pb.c("concrete", 0))

    # --- B. 2F Sangga-Jutaek Apartment Facade (y=32..58) ---
    for y in range(32, 59):
        for x in range(2, w - 2):
            if y == 32:
                col = pb.c("cream", 1)
            elif (y - 33) % 4 == 0:
                col = pb.c("cream", 3)
            elif ((x + (y // 4) * 3) % 6 == 0):
                col = pb.c("cream", 3)
            else:
                col = pb.c("cream", 5 if x < 36 else 4)
            cv.set(x, y, col)
    cv.vline(1, 32, 94, pb.c("concrete", 0))
    cv.vline(w - 2, 32, 94, pb.c("concrete", 0))

    # Two 2F residential windows with white PVC frames & safety grilles (x=6..27, x=36..57, y=36..53)
    for wx0, wx1 in ((6, 27), (36, 57)):
        cv.frame(wx0, 36, wx1, 53, pb.c("concrete", 1))
        cv.frame(wx0 + 1, 37, wx1 - 1, 52, pb.c("coolwhite", 5))
        mid_x = (wx0 + wx1) // 2
        draw_glass_pane(cv, pb, wx0 + 2, 38, mid_x - 1, 51, bright=True)
        draw_glass_pane(cv, pb, mid_x + 1, 38, wx1 - 2, 51, bright=False)
        cv.vline(mid_x, 37, 52, pb.c("coolwhite", 5))
        # Subtle apartment safety bar railing along lower half (y=47..51)
        cv.hline(wx0 + 2, wx1 - 2, 47, pb.c("coolwhite", 4))
        for rx in range(wx0 + 4, wx1 - 2, 3):
            if rx != mid_x:
                cv.vline(rx, 48, 51, pb.c("coolwhite", 4))
        # Window sill + shadow
        cv.hline(wx0 - 1, wx1 + 1, 54, pb.c("concrete", 6))
        cv.hline(wx0 - 1, wx1 + 1, 55, pb.c("concrete", 1))

    # --- C. 1F Sky-Blue Hangul Signband (세탁·수선, y=59..72) ---
    cv.rect(1, 59, w - 2, 72, pb.c("blue", 1))
    cv.frame(1, 59, w - 2, 72, pb.c("navy", 0))
    cv.frame(3, 60, w - 4, 71, pb.c("coolwhite", 5))
    for y in range(61, 71):
        col = pb.c("blue", 4 if y < 65 else 3)
        cv.hline(4, w - 5, y, col)

    # Left coat-hanger emblem inside clean rounded badge (x=5..14, y=61..70)
    cv.rect(5, 61, 14, 70, pb.c("blue", 2))
    hanger = (
        "00011000",
        "00001000",
        "00111100",
        "01000010",
        "11111111",
        "00000000",
    )
    cv.bitmap(6, 63, hanger, pb.c("white", 6), shadow=pb.c("navy", 0))

    # Crisp white Hangul 세탁·수선 (x=17..58, y=61..70)
    cv.text_hangul(
        17,
        61,
        [
            GLYPHS_10["세"],
            GLYPHS_10["탁"],
            GLYPHS_10["·"],
            GLYPHS_10["수"],
            GLYPHS_10["선"],
        ],
        fg=pb.c("white", 6),
        shadow=pb.c("blue", 0),
        gap=1,
    )

    # Slim sky-blue & white striped rain awning (y=73..75)
    for x in range(2, w - 2):
        stripe = pb.c("blue", 4) if (x // 4) % 2 == 0 else pb.c("coolwhite", 5)
        cv.set(x, 73, stripe)
        cv.set(x, 74, pb.c("blue", 3) if (x // 4) % 2 == 0 else pb.c("coolwhite", 3))
    cv.hline(1, w - 2, 75, pb.c("navy", 0))

    # --- D. 1F Dry-Cleaner Storefront (y=76..95, sliding door at dx=1..2: x=24..39) ---
    # Clean light-blue/white ceramic tile facade & dado
    for y in range(76, 94):
        for x in range(2, w - 2):
            col = pb.c("coolwhite", 4 if (x + y) % 4 != 0 else 3)
            if y >= 90:
                col = pb.c("tile", 5 if (x % 4 != 0 and y != 92) else 3)
            cv.set(x, y, col)
    cv.hline(1, w - 2, 94, pb.c("pavement", 1))
    cv.hline(1, w - 1, 95, pb.c("pavement", 0))
    cv.vline(w - 1, 33, 95, pb.c("pavement", 0))

    # Left Display Window: Hanging Pressed Shirts & Coats on Rack (x=4..22, y=77..90)
    cv.frame(4, 77, 22, 90, pb.c("steel", 1))
    cv.rect(5, 78, 21, 89, pb.c("glass", 1))
    # Bright fluorescent ceiling strip + steel garment rail
    cv.hline(6, 20, 78, pb.c("white", 6))
    cv.hline(5, 21, 80, pb.c("steel", 5))
    # 4 pressed garments hanging side-by-side (white shirt, sky shirt, camel coat, navy suit)
    garments = [
        (6, 9, "white", 6, "white", 4, 87),
        (10, 13, "blue", 5, "blue", 3, 87),
        (14, 17, "cedar", 5, "cedar", 3, 89),
        (18, 20, "pink", 5, "pink", 3, 86),
    ]
    for gx0, gx1, r_hi, i_hi, r_sh, i_sh, gy1 in garments:
        mid = (gx0 + gx1) // 2
        cv.set(mid, 81, pb.c("steel", 5))  # hanger hook
        cv.rect(gx0, 82, gx1, gy1, pb.c(r_hi, i_hi))
        cv.vline(gx1, 82, gy1, pb.c(r_sh, i_sh))
        cv.set(mid, 82, pb.c("glass", 2))  # collar v-neck

    # Center Sliding Glass Door at dx=1..2 (x=24..39, y=76..94)
    cv.frame(24, 76, 39, 94, pb.c("steel", 1))
    cv.frame(25, 77, 38, 93, pb.c("steel", 5))
    draw_glass_pane(cv, pb, 26, 78, 31, 92, bright=True)
    draw_glass_pane(cv, pb, 32, 78, 37, 92, bright=False)
    cv.vline(31, 77, 93, pb.c("steel", 4))
    cv.vline(32, 77, 93, pb.c("steel", 2))
    # Sky-blue safety push band across sliding door
    cv.rect(26, 85, 31, 86, pb.c("blue", 4))
    cv.rect(33, 85, 37, 86, pb.c("blue", 4))
    cv.hline(27, 30, 85, pb.c("white", 6))
    # Door threshold step
    cv.rect(23, 94, 40, 95, pb.c("steel", 3))
    cv.hline(24, 39, 94, pb.c("steel", 5))

    # Right Window: Commercial Front-Load Drum Washer + Stacked Clean Laundry (x=41..59, y=77..90)
    cv.frame(41, 77, 59, 90, pb.c("steel", 1))
    cv.rect(42, 78, 58, 89, pb.c("glass", 2))
    cv.hline(43, 57, 78, pb.c("white", 6))
    # Front-load drum washer silhouette (x=43..50, y=80..89)
    cv.rect(43, 80, 50, 89, pb.c("coolwhite", 5))
    cv.hline(43, 50, 81, pb.c("blue", 4))
    cv.rect(45, 83, 48, 86, pb.c("steel", 2))
    cv.rect(46, 84, 47, 85, pb.c("glass", 5))
    # Neatly folded towel stacks on counter (x=52..57, y=81..89)
    cv.rect(52, 86, 57, 89, pb.c("wood", 3))
    cv.hline(52, 57, 85, pb.c("white", 6))
    cv.hline(52, 57, 84, pb.c("blue", 5))
    cv.hline(52, 57, 83, pb.c("white", 5))
    cv.hline(52, 57, 82, pb.c("pink", 5))

    # Blue plastic laundry basket outside right corner (x=54..60, y=90..94)
    cv.rect(54, 91, 59, 94, pb.c("blue", 4))
    cv.hline(53, 60, 90, pb.c("blue", 5))
    cv.hline(55, 58, 89, pb.c("white", 6))
    cv.vline(59, 91, 94, pb.c("blue", 2))

    return cv


# ---------------------------------------------------------------------------
# 3. mc-bld-kr-realty.png (64x96, 4x6 tiles) — 행복부동산 / 공인중개사
# ---------------------------------------------------------------------------
def build_realty(pb: PaletteBank) -> Canvas:
    w, h = 64, 96
    cv = Canvas(w, h)

    # --- A. Flat Concrete Roof + Iconic Korean Yellow Rooftop Water Tank & AC (y=1..30) ---
    draw_flat_parapet_roof(
        cv,
        pb,
        w=w,
        y_top=4,
        y_back_end=9,
        y_front_start=27,
        y_front_end=30,
        deck_ramp="pavement",
        deck_indices=(2, 3, 4),
        parapet_ramp="concrete",
    )

    # Cylindrical Korean yellow FRP water tank (옥상 노란 물탱크, x=7..22, y=1..21)
    # Cast shadow on roof deck
    cv.rect(10, 18, 25, 22, pb.c("pavement", 0))
    # Steel stand legs
    for lx in (9, 14, 20):
        cv.vline(lx, 17, 20, pb.c("steel", 1))
    cv.hline(8, 21, 17, pb.c("steel", 2))
    # Tank cylinder body with horizontal reinforcing ribs
    for y in range(4, 17):
        for x in range(8, 22):
            if x in (8, 21):
                col = pb.c("yellow", 1)
            elif x < 12:
                col = pb.c("yellow", 5)
            elif x < 17:
                col = pb.c("yellow", 4)
            else:
                col = pb.c("orange", 3)
            if y in (8, 12) and 8 < x < 21:
                col = pb.c("orange", 2 if x > 15 else 4)
            cv.set(x, y, col)
    # 3/4 elliptical tank dome + manway hatch
    cv.hline(9, 20, 2, pb.c("yellow", 1))
    cv.hline(9, 20, 3, pb.c("yellow", 5))
    cv.hline(8, 21, 4, pb.c("yellow", 5))
    cv.hline(9, 20, 16, pb.c("yellow", 1))
    cv.rect(13, 1, 16, 2, pb.c("steel", 3))
    cv.hline(13, 16, 1, pb.c("steel", 1))
    # Supply pipe going down into roof
    cv.vline(22, 12, 20, pb.c("steel", 4))
    cv.hline(21, 22, 12, pb.c("steel", 4))

    # Rooftop AC condenser on right (x=41..54, y=10..21)
    cv.rect(43, 19, 56, 22, pb.c("pavement", 0))
    cv.rect(41, 10, 53, 20, pb.c("coolwhite", 4))
    cv.hline(41, 53, 10, pb.c("coolwhite", 5))
    cv.frame(41, 10, 53, 20, pb.c("steel", 1))
    cv.rect(43, 13, 48, 18, pb.c("kuro", 1))
    cv.set(45, 15, pb.c("steel", 4))
    cv.set(46, 16, pb.c("steel", 4))
    cv.vline(51, 13, 18, pb.c("steel", 2))

    # --- B. 2F Tax Office Facade (세무사 + Cut-Granite Sangga Wall, y=31..58) ---
    for y in range(31, 59):
        for x in range(2, w - 2):
            if y == 31:
                col = pb.c("stone", 1)
            elif (y - 31) % 6 == 0 or (x + (y // 6) * 5) % 10 == 0:
                col = pb.c("stone", 4)
            else:
                col = pb.c("stone", 6 if x < 34 else 5)
            cv.set(x, y, col)
    cv.vline(1, 31, 94, pb.c("stone", 0))
    cv.vline(w - 2, 31, 94, pb.c("stone", 0))

    # 2F Tax Office Sub-Signband (세무사, x=6..57, y=33..41)
    cv.frame(6, 33, 57, 41, pb.c("blue", 2))
    cv.rect(7, 34, 56, 40, pb.c("white", 6))
    # Navy emblem on left (x=9..14, y=35..39)
    cv.rect(9, 35, 14, 39, pb.c("blue", 3))
    cv.hline(10, 13, 37, pb.c("white", 6))
    cv.vline(11, 35, 39, pb.c("white", 6))
    # Crisp 7h Hangul 세무사 (x=18..42, y=34..40)
    cv.text_hangul(
        18,
        34,
        [GLYPHS_7["세"], GLYPHS_7["무"], GLYPHS_7["사"]],
        fg=pb.c("blue", 1),
        gap=2,
    )
    # Decorative phone bar lines on right
    cv.hline(46, 54, 36, pb.c("teal", 3))
    cv.hline(46, 52, 38, pb.c("blue", 3))

    # Two 2F Tax Office Windows with Venetian Blinds (x=6..29, x=34..57, y=43..56)
    for wx0, wx1 in ((6, 29), (34, 57)):
        cv.frame(wx0, 43, wx1, 56, pb.c("steel", 1))
        cv.frame(wx0 + 1, 44, wx1 - 1, 55, pb.c("steel", 5))
        draw_glass_pane(cv, pb, wx0 + 2, 45, wx1 - 2, 54, bright=False)
        # Venetian blinds in upper section
        for by in (45, 47, 49):
            cv.hline(wx0 + 2, wx1 - 2, by, pb.c("coolwhite", 5))
        cv.vline((wx0 + wx1) // 2, 44, 55, pb.c("steel", 4))
        cv.hline(wx0, wx1, 57, pb.c("stone", 2))

    # --- C. 1F Bright Yellow Hangul Signband (공인중개사, y=59..72) ---
    cv.rect(1, 59, w - 2, 72, pb.c("yellow", 4))
    cv.frame(1, 59, w - 2, 72, pb.c("wood", 0))
    cv.hline(2, w - 3, 60, pb.c("yellow", 5))
    cv.hline(2, w - 3, 71, pb.c("orange", 3))
    for y in range(61, 71):
        cv.hline(2, w - 3, y, pb.c("yellow", 5 if y < 66 else 4))

    # Red/Navy House Roof Emblem on Left (x=4..12, y=61..70)
    house_icon = (
        "00011000",
        "00111100",
        "01111110",
        "11100111",
        "01100110",
        "01111110",
        "01111110",
    )
    cv.bitmap(4, 62, house_icon, pb.c("red", 3))
    cv.rect(7, 65, 8, 67, pb.c("white", 6))

    # Crisp dark Hangul 공인중개사 (x=14..58, y=61..70)
    cv.text_hangul(
        14,
        61,
        [
            GLYPHS_10["공"],
            GLYPHS_10["인"],
            GLYPHS_10["중"],
            GLYPHS_10["개"],
            GLYPHS_10["사"],
        ],
        fg=pb.c("ink", 0),
        shadow=pb.c("yellow", 3),
        gap=1,
    )

    # Dark aluminum storefront fascia bar (y=73..74)
    cv.hline(1, w - 2, 73, pb.c("steel", 3))
    cv.hline(1, w - 2, 74, pb.c("steel", 0))

    # --- D. 1F Storefront: Property Listing Grid Windows + Glass Door (dx=1..2) ---
    for y in range(75, 94):
        for x in range(2, w - 2):
            cv.set(x, y, pb.c("stone", 4 if y < 91 else 2))
    cv.hline(1, w - 2, 94, pb.c("pavement", 1))
    cv.hline(1, w - 1, 95, pb.c("pavement", 0))
    cv.vline(w - 1, 32, 95, pb.c("pavement", 0))

    # Left Wide Window Covered with Neat Grid of White/Yellow Property Listing Sheets (x=4..25, y=76..91)
    cv.frame(4, 76, 25, 91, pb.c("steel", 0))
    cv.rect(5, 77, 24, 90, pb.c("glass", 1))
    # 4 columns x 3 rows of crisp 4x3 listing sheets (급매/전세/월세 매물표)
    headers = [pb.c("red", 3), pb.c("blue", 3), pb.c("green", 3), pb.c("orange", 3)]
    for r_idx, sy in enumerate((78, 82, 86)):
        for c_idx, sx in enumerate((6, 11, 15, 20)):
            is_yellow = (r_idx + c_idx) % 2 == 1
            paper = pb.c("yellow", 5) if is_yellow else pb.c("white", 6)
            cv.rect(sx, sy, sx + 3, sy + 2, paper)
            # Colored header banner at top of sheet
            cv.hline(sx, sx + 3, sy, headers[(r_idx + c_idx) % 4])
            # Tiny price line accent
            cv.set(sx + 1, sy + 2, pb.c("steel", 3))

    # Glass Entrance Door at dx=1..2 (x=27..39, y=76..94)
    cv.frame(27, 76, 39, 94, pb.c("steel", 0))
    cv.frame(28, 77, 38, 93, pb.c("steel", 4))
    draw_glass_pane(cv, pb, 29, 78, 37, 92, bright=True)
    # Yellow mid-band + vertical pull handle
    cv.rect(29, 85, 37, 86, pb.c("yellow", 4))
    cv.vline(36, 82, 87, pb.c("steel", 1))
    # Threshold mat
    cv.rect(26, 94, 40, 95, pb.c("steel", 2))
    cv.hline(27, 39, 94, pb.c("steel", 5))

    # Right Window with More Yellow/White Listing Sheets + Consultation Desk Peek (x=41..59, y=76..91)
    cv.frame(41, 76, 59, 91, pb.c("steel", 0))
    cv.rect(42, 77, 58, 90, pb.c("glass", 1))
    # Glowing LED sign bar at top of right window
    cv.hline(43, 57, 78, pb.c("yellow", 5))
    for r_idx, sy in enumerate((80, 84)):
        for c_idx, sx in enumerate((43, 48, 53)):
            paper = pb.c("yellow", 4) if (r_idx + c_idx) % 2 == 0 else pb.c("white", 6)
            cv.rect(sx, sy, sx + 3, sy + 2, paper)
            cv.hline(sx, sx + 3, sy, headers[(r_idx * 2 + c_idx) % 4])
    # Warm consultation desk silhouette visible below listing cards
    cv.hline(43, 57, 89, pb.c("cedar", 4))

    # Potted lucky money-tree (금전수 화분) beside right window (x=55..60, y=87..94)
    cv.rect(56, 91, 59, 94, pb.c("white", 5))
    cv.vline(59, 91, 94, pb.c("white", 3))
    cv.rect(55, 87, 60, 90, pb.c("foliage", 3))
    cv.set(56, 86, pb.c("foliage", 5))
    cv.set(58, 87, pb.c("foliage", 5))

    return cv


# ---------------------------------------------------------------------------
# 4. mc-bld-kr-lotto.png (64x80, 4x5 tiles) — 명당복권방
# ---------------------------------------------------------------------------
def build_lotto(pb: PaletteBank) -> Canvas:
    w, h = 64, 80
    cv = Canvas(w, h)

    # --- A. Grey Parapet 3/4 Roof + AC Condenser Unit (y=3..29, 34% of 80px) ---
    draw_flat_parapet_roof(
        cv,
        pb,
        w=w,
        y_top=3,
        y_back_end=8,
        y_front_start=25,
        y_front_end=29,
        deck_ramp="concrete",
        deck_indices=(2, 3, 4),
        parapet_ramp="concrete",
    )

    # Low roof exhaust vent on left (x=10..18, y=10..17)
    cv.rect(12, 15, 20, 18, pb.c("concrete", 1))
    cv.rect(10, 11, 18, 16, pb.c("steel", 4))
    cv.hline(10, 18, 10, pb.c("steel", 5))
    cv.frame(10, 10, 18, 16, pb.c("steel", 1))
    cv.hline(11, 17, 13, pb.c("steel", 2))

    # Prominent 3/4 Rooftop AC Outdoor Unit on right (x=37..53, y=5..19)
    cv.rect(39, 17, 55, 21, pb.c("concrete", 1))
    # 3/4 top lid of AC unit
    cv.rect(37, 5, 52, 8, pb.c("coolwhite", 5))
    # Front body of AC unit
    cv.rect(37, 9, 52, 18, pb.c("coolwhite", 4))
    cv.frame(37, 5, 52, 18, pb.c("steel", 1))
    cv.hline(38, 51, 8, pb.c("coolwhite", 3))
    # Dark circular fan grille + fan blades
    cv.rect(39, 10, 46, 16, pb.c("kuro", 1))
    cv.set(39, 10, pb.c("coolwhite", 4))
    cv.set(46, 10, pb.c("coolwhite", 4))
    cv.set(39, 16, pb.c("coolwhite", 4))
    cv.set(46, 16, pb.c("coolwhite", 4))
    cv.rect(42, 12, 43, 14, pb.c("steel", 4))
    cv.set(41, 11, pb.c("steel", 3))
    cv.set(44, 15, pb.c("steel", 3))
    # Right service panel + copper refrigerant pipe
    cv.vline(48, 10, 17, pb.c("steel", 2))
    cv.hline(49, 51, 11, pb.c("blue", 3))
    cv.vline(53, 13, 19, pb.c("orange", 3))

    # --- B. Upper Fascia + Royal-Blue & Gold Hangul Signband (명당복권방, y=30..50) ---
    cv.rect(2, 30, w - 3, 32, pb.c("concrete", 4))
    cv.vline(1, 30, 78, pb.c("concrete", 0))
    cv.vline(w - 2, 30, 78, pb.c("concrete", 0))

    # Gold outer frame + Royal-blue field (y=33..49)
    cv.rect(1, 33, w - 2, 49, pb.c("navy", 0))
    cv.frame(2, 34, w - 3, 48, pb.c("yellow", 4))
    cv.hline(2, w - 3, 34, pb.c("yellow", 5))
    cv.hline(2, w - 3, 48, pb.c("yellow", 2))
    for y in range(35, 48):
        col = pb.c("blue", 3 if y < 39 else (2 if y < 45 else 1))
        cv.hline(3, w - 4, y, col)

    # Green Four-Leaf Clover Emblem on Golden Badge (x=4..14, y=36..46)
    cv.rect(5, 37, 13, 45, pb.c("yellow", 5))
    cv.frame(4, 36, 14, 46, pb.c("yellow", 3))
    clover = (
        "0110110",
        "1110111",
        "0111110",
        "1111111",
        "0110110",
        "1110111",
        "0001000",
    )
    cv.bitmap(6, 38, clover, pb.c("green", 3))
    # Bright leaf highlights
    cv.set(7, 38, pb.c("foliage", 6))
    cv.set(10, 38, pb.c("foliage", 5))
    cv.set(7, 42, pb.c("foliage", 5))
    cv.set(10, 42, pb.c("foliage", 5))

    # Crisp Gold & White Hangul 명당복권방 (x=16..59, y=36..46)
    cv.text_hangul(
        16,
        36,
        [
            GLYPHS_11["명"],
            GLYPHS_11["당"],
            GLYPHS_11["복"],
            GLYPHS_11["권"],
            GLYPHS_11["방"],
        ],
        fg=pb.c("yellow", 5),
        shadow=pb.c("navy", 0),
        gap=1,
    )

    # Gold & Blue spotlight awning bar (y=50..52)
    cv.hline(2, w - 3, 50, pb.c("blue", 4))
    cv.hline(2, w - 3, 51, pb.c("yellow", 4))
    for sx in range(8, 58, 10):
        cv.set(sx, 51, pb.c("white", 6))
    cv.hline(1, w - 2, 52, pb.c("navy", 0))

    # --- C. 1F Storefront: Lucky Winning Banners + Glass Door (dx=1..2, y=53..79) ---
    for y in range(53, 78):
        for x in range(2, w - 2):
            col = pb.c("coolwhite", 4) if y < 72 else pb.c("blue", 2 if (x + y) % 3 != 0 else 3)
            cv.set(x, y, col)
    cv.hline(1, w - 2, 78, pb.c("pavement", 1))
    cv.hline(1, w - 1, 79, pb.c("pavement", 0))
    cv.vline(w - 1, 31, 79, pb.c("pavement", 0))

    # Left Window with Lucky Winning Banners (1등 당첨 명당 현수막, x=4..22, y=55..72)
    cv.frame(4, 55, 22, 72, pb.c("steel", 1))
    cv.rect(5, 56, 21, 71, pb.c("glass", 1))
    # Red & Gold celebratory vertical banner 1 (x=6..12, y=57..70)
    cv.rect(6, 57, 12, 70, pb.c("red", 3))
    cv.hline(6, 12, 57, pb.c("yellow", 5))
    cv.hline(6, 12, 70, pb.c("yellow", 4))
    # Gold crown/medal motif + festive Korean bar strokes (zero English)
    cv.rect(8, 59, 10, 60, pb.c("yellow", 5))
    cv.set(7, 59, pb.c("yellow", 4))
    cv.set(11, 59, pb.c("yellow", 4))
    for by in (62, 64, 66, 68):
        cv.hline(7, 11, by, pb.c("white", 6) if by % 4 == 2 else pb.c("yellow", 5))

    # Yellow & Royal-Blue lucky banner 2 (x=14..20, y=57..70)
    cv.rect(14, 57, 20, 70, pb.c("yellow", 5))
    cv.hline(14, 20, 57, pb.c("blue", 3))
    cv.hline(14, 20, 58, pb.c("blue", 4))
    # Mini green clover on yellow banner + red celebration lines
    cv.rect(16, 60, 18, 62, pb.c("green", 3))
    cv.set(17, 60, pb.c("foliage", 5))
    for by in (64, 66, 68):
        cv.hline(15, 19, by, pb.c("red", 3) if by == 64 else pb.c("blue", 2))

    # Center Glass Door at dx=1..2 (x=24..39, y=55..78)
    cv.frame(24, 55, 39, 78, pb.c("steel", 1))
    cv.frame(25, 56, 38, 77, pb.c("steel", 5))
    draw_glass_pane(cv, pb, 26, 57, 31, 76, bright=True)
    draw_glass_pane(cv, pb, 32, 57, 37, 76, bright=False)
    cv.vline(31, 56, 77, pb.c("steel", 4))
    cv.vline(32, 56, 77, pb.c("steel", 2))
    # Green lucky clover decal on glass door + royal-blue band
    cv.rect(26, 67, 37, 68, pb.c("blue", 3))
    cv.rect(28, 62, 29, 63, pb.c("green", 4))
    cv.rect(34, 62, 35, 63, pb.c("green", 4))
    # Threshold step
    cv.rect(23, 78, 40, 79, pb.c("steel", 3))
    cv.hline(24, 39, 78, pb.c("steel", 5))

    # Right Window: Snack/Beverage Shelf + Lotto Slip Counter & Standing Lucky Banner (x=41..59)
    cv.frame(41, 55, 59, 71, pb.c("steel", 1))
    cv.rect(42, 56, 58, 70, pb.c("glass", 2))
    cv.hline(43, 57, 57, pb.c("yellow", 5))
    # Colorful snack/drink display shelves inside right window
    for sy, cols in (
        (61, ("red", "yellow", "blue", "green")),
        (65, ("orange", "pink", "teal", "yellow")),
        (69, ("blue", "red", "green", "orange")),
    ):
        cv.hline(43, 57, sy + 1, pb.c("steel", 4))
        for idx_c, cname in enumerate(cols):
            bx = 44 + idx_c * 3
            cv.rect(bx, sy - 1, bx + 1, sy, pb.c(cname, 4))

    # Sidewalk standing red/gold lucky banner (행운 입간판, x=52..59, y=66..78)
    cv.rect(53, 66, 58, 76, pb.c("red", 3))
    cv.frame(53, 66, 58, 76, pb.c("yellow", 4))
    cv.rect(55, 68, 56, 69, pb.c("yellow", 5))
    cv.hline(54, 57, 71, pb.c("white", 6))
    cv.hline(54, 57, 73, pb.c("yellow", 5))
    cv.hline(52, 59, 77, pb.c("steel", 2))
    cv.hline(52, 59, 78, pb.c("steel", 1))

    return cv


# ---------------------------------------------------------------------------
# 5. mc-bld-kr-stationery.png (64x96, 4x6 tiles) — 새싹문구
# ---------------------------------------------------------------------------
def build_stationery(pb: PaletteBank) -> Canvas:
    w, h = 64, 96
    cv = Canvas(w, h)

    # --- A. Green Waterproof Urethane 3/4 Roof + Rooftop Flowerpots (y=3..30) ---
    draw_flat_parapet_roof(
        cv,
        pb,
        w=w,
        y_top=4,
        y_back_end=9,
        y_front_start=27,
        y_front_end=30,
        deck_ramp="green",
        deck_indices=(2, 3, 4),
        parapet_ramp="concrete",
    )

    # Small rooftop vent cap on left (x=9..16, y=10..17)
    cv.rect(11, 15, 18, 18, pb.c("green", 1))
    cv.rect(9, 11, 16, 16, pb.c("steel", 4))
    cv.hline(9, 16, 10, pb.c("steel", 5))
    cv.frame(9, 10, 16, 16, pb.c("steel", 1))

    # Two warm residential terracotta flowerpots on green roof (x=42..55, y=8..20)
    for px in (43, 50):
        cv.rect(px + 1, 18, px + 6, 20, pb.c("green", 1))
        cv.rect(px + 1, 14, px + 4, 18, pb.c("brick", 4))
        cv.vline(px + 4, 14, 18, pb.c("brick", 2))
        cv.rect(px, 9, px + 5, 13, pb.c("foliage", 3))
        cv.set(px + 1, 9, pb.c("foliage", 5))
        cv.set(px + 3, 10, pb.c("yellow", 5) if px == 43 else pb.c("pink", 5))

    # --- B. 2F Warm Brick Residence Facade + Cozy Curtained Windows (y=31..58) ---
    for y in range(31, 59):
        for x in range(2, w - 2):
            if y == 31:
                col = pb.c("brick", 1)
            elif (y - 32) % 4 == 0:
                col = pb.c("cream", 3)
            elif (x + (y // 4) * 4) % 7 == 0:
                col = pb.c("cream", 3)
            else:
                col = pb.c("brick", 5 if (x + y) % 5 != 0 else 4)
            cv.set(x, y, col)
    # Cream stone corner quoins
    for qy in range(33, 57, 4):
        cv.rect(2, qy, 4, qy + 2, pb.c("cream", 5))
        cv.rect(w - 5, qy, w - 3, qy + 2, pb.c("cream", 4))
    cv.vline(1, 31, 94, pb.c("brick", 0))
    cv.vline(w - 2, 31, 94, pb.c("brick", 0))

    # Two 2F Residence Windows with Yellow Curtains & Flower Sill Boxes (x=7..27, x=36..56, y=35..52)
    for wx0, wx1 in ((7, 27), (36, 56)):
        cv.frame(wx0, 35, wx1, 52, pb.c("brick", 1))
        cv.frame(wx0 + 1, 36, wx1 - 1, 51, pb.c("white", 6))
        draw_glass_pane(cv, pb, wx0 + 2, 37, wx1 - 2, 50, bright=True)
        # Warm cheerful curtains along left & right edges
        cv.rect(wx0 + 2, 37, wx0 + 4, 50, pb.c("yellow", 5))
        cv.vline(wx0 + 4, 37, 50, pb.c("orange", 4))
        cv.rect(wx1 - 4, 37, wx1 - 2, 50, pb.c("yellow", 5))
        cv.vline(wx1 - 4, 37, 50, pb.c("orange", 4))
        cv.vline((wx0 + wx1) // 2, 36, 51, pb.c("white", 6))
        # Flower planter sill
        cv.hline(wx0 + 1, wx1 - 1, 52, pb.c("foliage", 4))
        for fx in range(wx0 + 3, wx1 - 2, 4):
            cv.set(fx, 51, pb.c("yellow", 5) if fx % 8 < 4 else pb.c("pink", 5))
        cv.rect(wx0, 53, wx1, 55, pb.c("wood", 3))
        cv.frame(wx0, 53, wx1, 55, pb.c("wood", 0))

    # --- C. 1F Cheerful Orange & Yellow Hangul Signband (새싹문구, y=59..71) ---
    cv.rect(1, 59, w - 2, 71, pb.c("orange", 3))
    cv.frame(1, 59, w - 2, 71, pb.c("wood", 0))
    cv.frame(2, 60, w - 3, 70, pb.c("orange", 4))
    for y in range(61, 70):
        cv.hline(3, w - 4, y, pb.c("yellow", 5 if y < 66 else 4))

    # Cute Sprout (새싹) + Red Pencil Icon on Left (x=4..14, y=61..69)
    cv.rect(4, 61, 14, 69, pb.c("white", 6))
    cv.frame(4, 61, 14, 69, pb.c("orange", 3))
    # Green twin-leaf sprout
    cv.rect(6, 63, 8, 65, pb.c("foliage", 5))
    cv.rect(9, 64, 11, 65, pb.c("foliage", 4))
    cv.vline(8, 65, 68, pb.c("green", 3))
    # Tiny red crayon/pencil next to sprout
    cv.vline(12, 63, 67, pb.c("red", 4))
    cv.set(12, 62, pb.c("yellow", 4))

    # Crisp playful Hangul 새싹문구 (x=17..57, y=61..70)
    cv.text_hangul(
        17,
        61,
        [GLYPHS_10["새"], GLYPHS_10["싹"], GLYPHS_10["문"], GLYPHS_10["구"]],
        fg=pb.c("red", 0),
        shadow=pb.c("white", 6),
        gap=1,
    )

    # Scalloped Orange & Yellow Striped Storefront Awning (y=72..76)
    for x in range(2, w - 2):
        is_org = ((x - 2) // 4) % 2 == 0
        c_top = pb.c("orange", 4) if is_org else pb.c("yellow", 5)
        c_mid = pb.c("orange", 3) if is_org else pb.c("yellow", 4)
        c_bot = pb.c("orange", 2) if is_org else pb.c("yellow", 3)
        cv.set(x, 72, c_top)
        cv.set(x, 73, c_mid)
        cv.set(x, 74, c_mid)
        cv.set(x, 75, c_bot)
        # Scalloped fringe at y=76
        if (x - 2) % 4 in (1, 2):
            cv.set(x, 76, c_bot)
        else:
            cv.set(x, 76, pb.c("wood", 0))

    # --- D. 1F Storefront: Capsule Gacha Bank + Entrance (dx=1..2) + Toy Rack (y=77..95) ---
    for y in range(77, 94):
        for x in range(2, w - 2):
            cv.set(x, y, pb.c("cream", 5 if y > 78 else 3))
    cv.hline(1, w - 2, 94, pb.c("pavement", 1))
    cv.hline(1, w - 1, 95, pb.c("pavement", 0))
    cv.vline(w - 1, 32, 95, pb.c("pavement", 0))

    # LEFT SIDE: 2x2 Bank of Colorful Capsule Gacha Machines (뽑기 기계, x=3..15, y=79..94)
    # Metal stand at bottom
    cv.rect(3, 93, 15, 94, pb.c("steel", 2))
    gacha_specs = [
        (3, 79, "red"),
        (9, 79, "blue"),
        (3, 86, "green"),
        (9, 86, "orange"),
    ]
    for gx, gy, gramp in gacha_specs:
        # Clear capsule dome filled with multicolor toy balls
        cv.frame(gx, gy, gx + 5, gy + 3, pb.c("steel", 2))
        cv.rect(gx + 1, gy + 1, gx + 4, gy + 2, pb.c("glass", 6))
        cv.set(gx + 1, gy + 2, pb.c("red", 4))
        cv.set(gx + 2, gy + 1, pb.c("yellow", 4))
        cv.set(gx + 3, gy + 2, pb.c("blue", 4))
        cv.set(gx + 4, gy + 1, pb.c("pink", 4))
        # Colored dispenser body + silver coin dial + prize chute
        cv.rect(gx, gy + 3, gx + 5, gy + 6, pb.c(gramp, 4))
        cv.vline(gx + 5, gy + 3, gy + 6, pb.c(gramp, 2))
        cv.set(gx + 2, gy + 4, pb.c("white", 6))  # coin turn dial
        cv.rect(gx + 3, gy + 5, gx + 4, gy + 6, pb.c("kuro", 1))  # capsule chute

    # Mini school-front arcade machine (미니 오락기, x=16..22, y=80..94)
    cv.rect(16, 80, 22, 94, pb.c("yellow", 4))
    cv.frame(16, 80, 22, 94, pb.c("orange", 2))
    cv.rect(17, 82, 21, 86, pb.c("glass", 2))
    cv.set(18, 83, pb.c("glass", 6))
    cv.set(20, 84, pb.c("green", 4))
    cv.hline(17, 21, 87, pb.c("red", 4))  # joystick & buttons
    cv.rect(18, 90, 20, 92, pb.c("steel", 2))

    # CENTER: Open Welcoming Stationery Entrance Door at dx=1..2 (x=24..39, y=77..94)
    cv.frame(24, 77, 39, 94, pb.c("wood", 1))
    cv.frame(25, 78, 38, 93, pb.c("orange", 4))
    # Warm lit shop interior + sliding glass panels
    cv.rect(26, 79, 37, 92, pb.c("glass", 2))
    cv.rect(28, 79, 35, 82, pb.c("yellow", 4))
    # Colorful hanging party/stationery items visible inside doorway
    cv.vline(29, 79, 84, pb.c("pink", 4))
    cv.vline(32, 79, 85, pb.c("teal", 4))
    cv.vline(34, 79, 83, pb.c("yellow", 5))
    cv.vline(31, 78, 93, pb.c("orange", 3))
    cv.rect(23, 94, 40, 95, pb.c("orange", 3))
    cv.hline(24, 39, 94, pb.c("yellow", 5))

    # RIGHT SIDE: Upper Stationery Display Window + Colorful Tiered Toy Rack (x=41..60, y=78..94)
    cv.frame(41, 78, 59, 86, pb.c("wood", 1))
    cv.rect(42, 79, 58, 85, pb.c("cream", 6))
    # Sketchbooks, color-pencil sets, and robot/plush display inside window
    cv.rect(43, 81, 46, 84, pb.c("blue", 4))
    cv.rect(48, 80, 51, 84, pb.c("pink", 4))
    cv.rect(53, 81, 57, 84, pb.c("green", 4))

    # Tiered Street Toy & Snack Display Rack (장난감·문구 진열대, x=41..60, y=85..94)
    cv.frame(41, 85, 60, 94, pb.c("blue", 1))
    cv.rect(42, 86, 59, 93, pb.c("blue", 3))
    # Shelf 1 (y=86..88): boxed board games, soccer ball, plushies
    cv.hline(42, 59, 89, pb.c("yellow", 4))
    toy_row_1 = [("red", 4), ("yellow", 5), ("green", 4), ("pink", 4), ("orange", 4)]
    for idx_t, (tr, ti) in enumerate(toy_row_1):
        tx = 43 + idx_t * 3
        cv.rect(tx, 86, tx + 2, 88, pb.c(tr, ti))
        cv.set(tx, 86, pb.c("white", 6))
    # Shelf 2 (y=90..92): colorful stationery packs, slime cups & toy cars
    cv.hline(42, 59, 93, pb.c("yellow", 4))
    toy_row_2 = [("teal", 4), ("orange", 4), ("white", 6), ("red", 4), ("yellow", 5)]
    for idx_t, (tr, ti) in enumerate(toy_row_2):
        tx = 43 + idx_t * 3
        cv.rect(tx, 90, tx + 2, 92, pb.c(tr, ti))

    return cv


# ---------------------------------------------------------------------------
# 6. mc-bld-kr-florist.png (64x96, 4x6 tiles) — 향기화원
# ---------------------------------------------------------------------------
def build_florist(pb: PaletteBank) -> Canvas:
    w, h = 64, 96
    cv = Canvas(w, h)

    # --- A. Flat Stone Roof + Small Glass Greenhouse Frame & Potted Shrubs (y=1..30) ---
    draw_flat_parapet_roof(
        cv,
        pb,
        w=w,
        y_top=4,
        y_back_end=9,
        y_front_start=27,
        y_front_end=30,
        deck_ramp="stone",
        deck_indices=(3, 4, 5),
        parapet_ramp="cream",
    )

    # Small Rooftop Glass Greenhouse Frame (옥상 미니 유리온실, x=7..33, y=1..22)
    cv.rect(9, 19, 36, 23, pb.c("stone", 1))
    # Pitched/3/4 glass conservatory roof (y=1..9)
    cv.hline(10, 30, 1, pb.c("midori", 1))
    for y in range(2, 10):
        inset = max(0, (6 - y) // 2)
        xl, xr = 7 + inset, 33 - inset
        for x in range(xl, xr + 1):
            if x in (xl, xr) or (x - 7) % 6 == 0:
                cv.set(x, y, pb.c("midori", 2))
            else:
                cv.set(x, y, pb.c("glass", 6 if (x + y) % 5 == 0 else 5))
    cv.hline(7, 33, 9, pb.c("midori", 1))
    # Greenhouse vertical front glass wall (y=10..20) with lush plants visible inside
    cv.frame(7, 10, 33, 20, pb.c("midori", 1))
    for y in range(11, 20):
        for x in range(8, 33):
            if (x - 7) % 6 == 0:
                cv.set(x, y, pb.c("midori", 3))
            elif y >= 15:
                #Lush greenhouse foliage & blooms inside glass
                if (x + y) % 7 == 0:
                    cv.set(x, y, pb.c("pink", 4))
                elif (x * 3 + y) % 9 == 0:
                    cv.set(x, y, pb.c("yellow", 5))
                else:
                    cv.set(x, y, pb.c("foliage", 4 if y < 18 else 3))
            else:
                cv.set(x, y, pb.c("glass", 5 if (x + y) % 4 != 0 else 6))

    # Two potted topiary shrubs on right side of roof (x=41..55, y=9..21)
    for sx in (42, 50):
        cv.rect(sx + 1, 19, sx + 6, 21, pb.c("stone", 1))
        cv.rect(sx + 1, 15, sx + 4, 19, pb.c("brick", 4))
        cv.vline(sx + 4, 15, 19, pb.c("brick", 2))
        cv.rect(sx, 10, sx + 5, 14, pb.c("foliage", 3))
        cv.rect(sx + 1, 9, sx + 4, 11, pb.c("foliage", 4))
        cv.set(sx + 1, 10, pb.c("foliage", 5))
        cv.set(sx + 3, 11, pb.c("pink", 5))

    # --- B. 2F Warm Cream Brick Facade & Three Boutique Arched Windows (y=31..58) ---
    for y in range(31, 59):
        for x in range(2, w - 2):
            if y == 31:
                col = pb.c("cream", 2)
            elif (y - 32) % 4 == 0:
                col = pb.c("cream", 4)
            elif (x + (y // 4) * 3) % 6 == 0:
                col = pb.c("cream", 4)
            else:
                col = pb.c("cream", 6 if (x + y) % 7 != 0 else 5)
            cv.set(x, y, col)
    cv.vline(1, 31, 94, pb.c("cream", 0))
    cv.vline(w - 2, 31, 94, pb.c("cream", 0))

    # Three graceful arched boutique windows (x=6..19, x=25..38, x=44..57, y=35..54)
    for ax0, ax1 in ((6, 19), (25, 38), (44, 57)):
        # Arch crown curve
        cv.hline(ax0 + 3, ax1 - 3, 35, pb.c("cream", 1))
        cv.hline(ax0 + 1, ax1 - 1, 36, pb.c("cream", 1))
        cv.vline(ax0, 37, 52, pb.c("cream", 1))
        cv.vline(ax1, 37, 52, pb.c("cream", 1))
        # Arched glass + lace curtains
        draw_glass_pane(cv, pb, ax0 + 2, 37, ax1 - 2, 51, bright=True)
        cv.hline(ax0 + 3, ax1 - 3, 36, pb.c("white", 6))
        cv.vline(ax0 + 1, 37, 51, pb.c("white", 6))
        cv.vline(ax1 - 1, 37, 51, pb.c("white", 6))
        # Cream muntin cross
        mid_x = (ax0 + ax1) // 2
        cv.vline(mid_x, 36, 51, pb.c("white", 6))
        cv.hline(ax0 + 2, ax1 - 2, 43, pb.c("white", 6))
        # Soft pink lace curtain borders
        for cy in range(38, 51, 2):
            cv.set(ax0 + 2, cy, pb.c("pink", 5))
            cv.set(ax1 - 2, cy, pb.c("pink", 5))
        # Blooming window flowerbox sill
        cv.hline(ax0 + 1, ax1 - 1, 52, pb.c("foliage", 4))
        for fx in range(ax0 + 2, ax1 - 1, 3):
            cv.set(fx, 51, pb.c("pink", 5) if fx % 2 == 0 else pb.c("yellow", 5))
        cv.rect(ax0, 53, ax1, 55, pb.c("wood", 3))
        cv.frame(ax0, 53, ax1, 55, pb.c("wood", 0))

    # --- C. 1F Sage-Green Signband & Striped Sage Awning (향기화원, y=59..76) ---
    cv.rect(1, 59, w - 2, 70, pb.c("midori", 2))
    cv.frame(1, 59, w - 2, 70, pb.c("midori", 0))
    cv.frame(2, 60, w - 3, 69, pb.c("midori", 5))
    for y in range(61, 69):
        cv.hline(3, w - 4, y, pb.c("midori", 3 if y > 64 else 4))

    # Left & right rose/tulip floral emblems on signband
    for fx, fcol in ((6, "pink"), (54, "yellow")):
        cv.rect(fx + 1, 62, fx + 3, 64, pb.c(fcol, 5))
        cv.set(fx + 2, 63, pb.c(fcol, 3))
        cv.vline(fx + 2, 65, 67, pb.c("foliage", 5))
        cv.set(fx + 1, 66, pb.c("foliage", 6))
        cv.set(fx + 3, 66, pb.c("foliage", 5))

    # Crisp Cream-White Hangul 향기화원 (x=14..51, y=60..69)
    cv.text_hangul(
        14,
        60,
        [GLYPHS_10["향"], GLYPHS_10["기"], GLYPHS_10["화"], GLYPHS_10["원"]],
        fg=pb.c("cream", 6),
        shadow=pb.c("midori", 0),
        gap=1,
    )

    # 3D Sloped Sage-Green & Cream Striped Awning (y=71..76)
    for x in range(2, w - 2):
        sage = ((x - 2) // 4) % 2 == 0
        c1 = pb.c("midori", 5) if sage else pb.c("cream", 6)
        c2 = pb.c("midori", 4) if sage else pb.c("cream", 5)
        c3 = pb.c("midori", 3) if sage else pb.c("midori", 6)
        cv.set(x, 71, c1)
        cv.set(x, 72, c2)
        cv.set(x, 73, c2)
        cv.set(x, 74, c3)
        cv.set(x, 75, pb.c("midori", 2) if sage else pb.c("midori", 5))
        if (x - 2) % 4 in (1, 2):
            cv.set(x, 76, pb.c("midori", 2) if sage else pb.c("midori", 4))
        else:
            cv.set(x, 76, pb.c("midori", 0))

    # --- D. 1F Boutique Storefront + Tiered Flower Buckets Framing Glass Door (dx=1..2) ---
    for y in range(77, 94):
        for x in range(2, w - 2):
            cv.set(x, y, pb.c("wood", 3 if y > 77 else 1))
    cv.hline(1, w - 2, 94, pb.c("pavement", 1))
    cv.hline(1, w - 1, 95, pb.c("pavement", 0))
    cv.vline(w - 1, 32, 95, pb.c("pavement", 0))

    # Warm glowing shop windows behind flower tiers (x=4..22 and x=41..59, y=78..87)
    for wx0, wx1 in ((4, 22), (41, 59)):
        cv.frame(wx0, 78, wx1, 87, pb.c("wood", 1))
        cv.rect(wx0 + 1, 79, wx1 - 1, 86, pb.c("cream", 5))
        # Hanging ferns + pastel wrapped bouquets inside window
        for hx in range(wx0 + 3, wx1 - 2, 5):
            cv.vline(hx, 79, 81, pb.c("foliage", 4))
            cv.rect(hx - 1, 80, hx + 1, 82, pb.c("foliage", 5))
            cv.rect(hx - 1, 84, hx + 1, 85, pb.c("pink", 5))

    # Center Wooden-Framed Glass Door at dx=1..2 (x=24..39, y=77..94)
    cv.frame(24, 77, 39, 94, pb.c("wood", 0))
    cv.frame(25, 78, 38, 93, pb.c("cedar", 4))
    draw_glass_pane(cv, pb, 26, 79, 37, 89, bright=True)
    # Charming floral wreath hung on glass door (x=30..34, y=81..85)
    wreath = (
        "01110",
        "10001",
        "10001",
        "10001",
        "01110",
    )
    cv.bitmap(29, 81, wreath, pb.c("foliage", 4))
    cv.set(31, 81, pb.c("pink", 5))
    cv.set(29, 83, pb.c("yellow", 5))
    cv.set(33, 83, pb.c("red", 4))
    cv.set(31, 85, pb.c("white", 6))
    # Lower wood kickpanel + brass handle + welcome step
    cv.rect(26, 90, 37, 92, pb.c("cedar", 3))
    cv.vline(36, 85, 88, pb.c("yellow", 4))
    cv.rect(23, 94, 40, 95, pb.c("stone", 5))
    cv.hline(24, 39, 94, pb.c("stone", 6))

    # Tiered Flower Buckets (Roses, Tulips, Baby's Breath, Foliage) Framing BOTH Sides of Door!
    def draw_flower_tier(tx0: int, left_side: bool) -> None:
        # 2-step wooden stand (back tier y=85..90, front tier y=89..94)
        cv.rect(tx0, 88, tx0 + 18, 94, pb.c("wood", 2))
        cv.hline(tx0, tx0 + 18, 89, pb.c("cedar", 4))
        cv.hline(tx0, tx0 + 18, 93, pb.c("wood", 1))

        # Back upper tier: 3 tall galvanized/white flower buckets (y=83..89)
        back_flowers = (
            [("red", 4, "red", 5), ("yellow", 5, "orange", 4), ("pink", 4, "pink", 5)]
            if left_side
            else [("pink", 5, "pink", 3), ("white", 6, "yellow", 5), ("red", 4, "red", 3)]
        )
        for idx_b, (r1, i1, r2, i2) in enumerate(back_flowers):
            bx = tx0 + 1 + idx_b * 6
            # Galvanized steel bucket
            cv.rect(bx + 1, 86, bx + 4, 89, pb.c("steel", 5))
            cv.vline(bx + 4, 86, 89, pb.c("steel", 3))
            # Foliage collar + colorful rose/tulip blooms
            cv.hline(bx, bx + 5, 85, pb.c("foliage", 3))
            cv.rect(bx, 83, bx + 4, 84, pb.c("foliage", 4))
            cv.set(bx + 1, 82, pb.c(r1, i1))
            cv.set(bx + 3, 82, pb.c(r2, i2))
            cv.set(bx, 83, pb.c(r2, i2))
            cv.set(bx + 2, 83, pb.c(r1, i1))
            cv.set(bx + 4, 83, pb.c(r1, i1))

        # Front lower tier: 3 lush flower & foliage buckets (y=88..94)
        front_flowers = (
            [("orange", 4, "yellow", 5), ("white", 6, "pink", 5), ("foliage", 5, "foliage", 6)]
            if left_side
            else [("yellow", 5, "orange", 4), ("red", 4, "pink", 5), ("foliage", 5, "green", 5)]
        )
        for idx_f, (r1, i1, r2, i2) in enumerate(front_flowers):
            bx = tx0 + 1 + idx_f * 6
            bucket_ramp = "white" if idx_f == 1 else ("brick" if idx_f == 2 else "steel")
            cv.rect(bx + 1, 91, bx + 4, 94, pb.c(bucket_ramp, 5))
            cv.vline(bx + 4, 91, 94, pb.c(bucket_ramp, 3))
            cv.hline(bx, bx + 5, 90, pb.c("foliage", 2))
            cv.rect(bx, 88, bx + 4, 89, pb.c("foliage", 4))
            cv.set(bx + 1, 87, pb.c(r1, i1))
            cv.set(bx + 3, 87, pb.c(r2, i2))
            cv.set(bx, 88, pb.c(r2, i2))
            cv.set(bx + 2, 88, pb.c(r1, i1))
            cv.set(bx + 4, 88, pb.c(r2, i2))

    draw_flower_tier(3, left_side=True)
    draw_flower_tier(41, left_side=False)

    return cv


def main() -> int:
    pb = PaletteBank(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("mc-bld-kr-hanokcafe.png", build_hanokcafe),
        ("mc-bld-kr-laundry.png", build_laundry),
        ("mc-bld-kr-realty.png", build_realty),
        ("mc-bld-kr-lotto.png", build_lotto),
        ("mc-bld-kr-stationery.png", build_stationery),
        ("mc-bld-kr-florist.png", build_florist),
    ]

    passed = 0
    for filename, fn in builders:
        out_path = OUT_DIR / filename
        cv = fn(pb)
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        if rep.ok:
            passed += 1
        print(
            f"[{status}] {filename:28s} {rep.width:2d}x{rep.height:2d} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256[:12]}"
        )

    print(f"\nSummary: {passed}/{len(builders)} PASS -> {OUT_DIR.relative_to(ROOT)}")
    return 0 if passed == len(builders) else 1


if __name__ == "__main__":
    raise SystemExit(main())
