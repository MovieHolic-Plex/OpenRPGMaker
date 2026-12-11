#!/usr/bin/env python3
"""Gold-standard 1-pass pixel art generator for batch jp_city-b26 (3 items — final jp_city batch).

Crafted with dedicated pixel-level routines and hand-placed pixel grids
strictly locked to harness/object-gen-v2/palettes/fable-city.json.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "jp_city-b26_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def grid(
        self,
        rows: list[str],
        legend: dict[str, tuple[int, int, int, int] | None],
        ox: int = 0,
        oy: int = 0,
    ) -> None:
        for dy, row in enumerate(rows):
            if len(row) != self.w and ox == 0:
                raise ValueError(f"Row {dy} length {len(row)} != canvas width {self.w}")
            for dx, ch in enumerate(row):
                if ch not in legend:
                    raise KeyError(f"Unknown legend symbol {ch!r} at ({dx}, {dy})")
                self.set(ox + dx, oy + dy, legend[ch])

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.im.save(OUT_DIR / f"{name}.png", format="PNG")


# ---------------------------------------------------------------------------
# 1. jp-subway-boarding-mark (16x16) — 승강장 승차 위치 표시(노란 삼각 + 점 2개, 바닥 칠)
# ---------------------------------------------------------------------------
def make_subway_boarding_mark(R: dict) -> None:
    """Walkable 2nd-layer thermoplastic floor paint right south of jp-subway-edge:
    - Bold North-pointing golden-yellow triangle (y=0..8, x=1..14) with 3/4 top-left
      specular bevel, subtle cream-white inner directional highlight chevron, warm
      amber front riser, and crisp dark-ochre contour so it pops cleanly on both
      light grey platform tiles and dark backgrounds.
    - Two symmetric 5x5 chamfered circular thermoplastic queue dots (x=1..5 and
      x=10..14, y=10..14) marking left/right 2-column boarding queues.
    """
    cv = Canvas(16, 16, R)
    leg = {
        ".": None,
        "d": cv.c("yellow", 0),     # #4a3020 deep bronze-ochre SE/bottom contour
        "o": cv.c("yellow", 1),     # #7a5420 dark ochre NW contour & rim
        "a": cv.c("orange", 2),     # #a85420 warm amber thermoplastic front bevel
        "y": cv.c("yellow", 2),     # #aa8024 shaded golden slope
        "Y": cv.c("yellow", 3),     # #d4ac38 mid yellow thermoplastic body
        "L": cv.c("yellow", 4),     # #ecd060 lit bright yellow face
        "H": cv.c("yellow", 5),     # #f8eca0 top-left specular yellow edge
        "W": cv.c("cream", 6),      # #faf3dc subtle crisp apex/chevron specular gleam
    }
    rows = [
        ".......oo.......",
        "......oWHo......",
        ".....oWHLYo.....",
        "....oHHLLLYd....",
        "...oHLLWWLLYd...",
        "..oHLLWLLWLLYd..",
        ".oHLLLLLLYYYYYd.",
        ".oyyyyyyaaaaaad.",
        "..dddddddddddd..",
        "................",
        "..ooo......ooo..",
        ".oWHLo....oWHLo.",
        ".oHLYd....oHLYd.",
        ".oyyad....oyyad.",
        "..ddd......ddd..",
        "................",
    ]
    cv.grid(rows, leg)
    cv.save("jp-subway-boarding-mark")


# ---------------------------------------------------------------------------
# 2. jp-subway-tactile-warn (16x16) — 점형 경고 블록(칸 가득, 바닥 칠)
# ---------------------------------------------------------------------------
def make_subway_tactile_warn(R: dict) -> None:
    """Full-tile (16x16, 칸 가득) JIS T 9251 yellow tactile warning blister slab:
    - 256/256 opaque pixels so side-by-side warning mats across stair entrances join
      seamlessly and N/S/E/W jp-tactile arms butt flush against every tile edge.
    - 4x4 = 16 individually separated 3D blister studs at exact 4px horizontal period
      (x=1..2, 5..6, 9..10, 13..14) and 3/4-foreshortened 3px vertical period
      (y=2..3, 5..6, 8..9, 11..12), with full flat Y base-plate valleys separating
      every single dome horizontally and vertically so all 16 dots pop cleanly.
    """
    cv = Canvas(16, 16, R)
    leg = {
        "d": cv.c("yellow", 0),     # #4a3020 deep SE corner joint anchor
        "o": cv.c("yellow", 1),     # #7a5420 3/4 slab front lip & dome SE drop shadow
        "a": cv.c("orange", 2),     # #a85420 warm amber dome lower-right slope
        "y": cv.c("yellow", 2),     # #aa8024 tile seam & dome front bevel
        "Y": cv.c("yellow", 3),     # #d4ac38 flat rubber slab base plate
        "L": cv.c("yellow", 4),     # #ecd060 lit dome crown & sunlit bevel
        "H": cv.c("yellow", 5),     # #f8eca0 NW dome specular highlight
    }
    rows = [
        "yyyyyyyyyyyyyyyo",
        "LLLLLLLLLLLLYYYy",
        "LHLYYHLYYHLYYHLy",
        "LaoYYaoYYaoYYaoy",
        "LYYYYYYYYYYYYYYy",
        "LHLYYHLYYHLYYHLy",
        "LaoYYaoYYaoYYaoy",
        "YYYYYYYYYYYYYYYy",
        "YHLYYHLYYHLYYHLy",
        "YaoYYaoYYaoYYaoy",
        "YYYYYYYYYYYYYYYy",
        "YHLYYHLYYHLYYHLy",
        "YaoYYaoYYaoYYaoy",
        "YYYYYYYYYYYYYYYy",
        "yyyyyyyyyyyyyyyo",
        "oooooooooooooood",
    ]
    cv.grid(rows, leg)
    cv.save("jp-subway-tactile-warn")


# ---------------------------------------------------------------------------
# 3. jp-tram-wire-h (32x16) — 노면전차 가선(가로)
# ---------------------------------------------------------------------------
def make_tram_wire_h(R: dict) -> None:
    """2-tile repeating overhead tramway simple-catenary span (32x16, 4th layer):
    - Taut horizontal contact wire (전차선) locked strictly at y=3 (29px above track
      top row, matching jp-tram pantograph collector shoe & jp-tram-pole-c insulators).
    - Darker upper messenger wire (조가선) curving in a smooth parabolic catenary arch
      from y=0 over the suspension peak (x=30..5) down to y=1 across mid-span (x=7..28).
    - Vertical droppers + weathered gunmetal/oxidized-bronze hanger ear clamps spaced
      exactly 16px apart (tall peak dropper at x=2, mid-span trough dropper at x=18)
      plus dark ceramic/steel inline tension sleeves at x=10..11 and x=25..26.
    - Strictly dark metals (zero white/bright reflection so it never confuses with
      white road lane markings) and zero road shadow (y=4..15 transparent).
    """
    cv = Canvas(32, 16, R)
    leg = {
        ".": None,
        "m": cv.c("kuro", 0),       # #14121f deepest carbon-ink messenger wire (조가선)
        "k": cv.c("kuro", 2),       # #2f2e42 dark slate catenary cable transition
        "s": cv.c("kuro", 3),       # #414257 muted dark gunmetal clamp & dropper
        "g": cv.c("steel", 2),      # #484a58 dark steel clamp collar
        "G": cv.c("steel", 3),      # #646874 muted mid-dark iron pin (L=51, non-bright)
        "i": cv.c("ink", 0),        # #1a1226 taut dark ink contact wire (전차선)
        "w": cv.c("ink", 1),        # #2b203f dark plum-iron wire tension tone
        "c": cv.c("cha", 2),        # #5a2e33 oxidized dark copper trolley ear
        "C": cv.c("cha", 3),        # #77423a muted weathered bronze ear boss
    }
    rows = [
        "mgGgmm........................mm",
        "..s...mmmmgsmmmmmgGgmmmmmmmmmm..",
        "..s...............s.............",
        "icCciiiiiwciiiiiicCciiiiiwciiiwi",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
        "................................",
    ]
    cv.grid(rows, leg)
    cv.save("jp-tram-wire-h")


def main() -> None:
    ramps = load_ramps()
    make_subway_boarding_mark(ramps)
    make_subway_tactile_warn(ramps)
    make_tram_wire_h(ramps)
    print(f"Generated 3 sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
