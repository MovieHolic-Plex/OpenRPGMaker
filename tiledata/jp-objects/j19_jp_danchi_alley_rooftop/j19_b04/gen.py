#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for batch j19_b04 (10 sprites).

Theme: 2층 목조 아파트(Apato) 외부 계단·복도·현관 (j19_jp_danchi_alley_rooftop)
Locked palette: harness/object-gen-v2/palettes/fable-city.json
Rules:
  - Binary alpha (0 or 255), zero #000000 pixels, pv=0, av=0
  - True 3/4 orthographic RPG perspective (top-left light, crisp material outlines)
  - 100% unmanned (zero people, faces, or human silhouettes)
"""
from __future__ import annotations

import json
from pathlib import Path
import numpy as np
from PIL import Image

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


RAMPS = _load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """Pixel-exact RGBA canvas locked to fable-city ramps."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, x0), min(self.w - 1, x1)
        ya, yb = max(0, y0), min(self.h - 1, y1)
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None = None) -> None:
        sc = col or C("asphalt", 1)
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if self.buf[y, x, 3] == 0:
                    self.buf[y, x] = sc

    def checker_dither(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        col_a: tuple[int, int, int, int],
        col_b: tuple[int, int, int, int],
        step: int = 2,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col_a if ((x // step + y // step) % 2 == 0) else col_b)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(out_path)


# ---------------------------------------------------------------------------
# 1. jp-j19-apato-steel-str (4x4 = 64x64, Class A)
#    일본 2층 아파트 외부 철제 계단
# ---------------------------------------------------------------------------
def build_apato_steel_str() -> Canvas:
    cv = Canvas(4, 4)
    sh = C("asphalt", 1)

    # Ground shadow under upper 2F landing & front stair footprint
    cv.rect(6, 56, 61, 61, sh)
    cv.rect(47, 46, 61, 56, sh)

    # Concrete footing pads for rear & front steel columns
    for px0 in (6, 51):
        cv.rect(px0, 52, px0 + 6, 57, C("concrete", 1))
        cv.rect(px0 + 1, 52, px0 + 5, 54, C("concrete", 4))
        cv.hline(px0 + 1, px0 + 5, 55, C("concrete", 5))
        cv.rect(px0 + 1, 56, px0 + 5, 57, C("concrete", 2))

    # Support columns under the 2F upper walkway landing (left & right wings)
    for col_x in (8, 53):
        cv.vline(col_x, 20, 53, C("tile", 1))
        cv.vline(col_x + 1, 20, 53, C("tile", 4))
        cv.vline(col_x + 2, 20, 53, C("tile", 3))
        cv.vline(col_x + 3, 20, 53, C("tile", 1))
        # Rust fleck near base bolt plate
        cv.px(col_x + 1, 51, C("rooftile", 3))
        cv.px(col_x + 2, 52, C("brick", 3))

    # Cross-brace diagonal rods under the upper landing wings
    for i in range(12):
        cv.px(11 + i // 2, 24 + i * 2, C("steel", 2))
        cv.px(52 - i // 2, 24 + i * 2, C("steel", 2))
        cv.px(11 + i // 2, 46 - i * 2, C("steel", 3))
        cv.px(52 - i // 2, 46 - i * 2, C("steel", 3))

    # Back railing along the 2F upper steel landing (y=2..10, x=5..58)
    cv.rect(5, 2, 58, 3, C("tile", 5))  # top pipe rail highlight
    cv.hline(5, 58, 2, C("tile", 6))
    cv.hline(5, 58, 4, C("tile", 2))
    cv.hline(6, 57, 7, C("tile", 3))  # mid sub-rail
    for bx in range(6, 58, 4):
        cv.vline(bx, 4, 10, C("tile", 4))
        cv.vline(bx + 1, 4, 10, C("tile", 1))
    # Main corner posts of upper landing
    for px0 in (5, 20, 42, 56):
        cv.rect(px0, 2, px0 + 2, 11, C("tile", 2))
        cv.vline(px0, 2, 11, C("tile", 5))

    # Small green "2F" floor plate mounted on upper right railing post
    cv.rect(49, 4, 55, 8, C("midori", 2))
    cv.frame(49, 4, 55, 8, C("white", 5))
    cv.px(51, 6, C("white", 6))
    cv.px(53, 6, C("white", 6))

    # 2F Upper Steel Landing Deck (8px deep 3/4 top plane: y=10..17, x=5..58)
    cv.rect(5, 10, 58, 17, C("steel", 4))
    cv.frame(5, 10, 58, 17, C("tile", 1))
    cv.hline(6, 57, 11, C("steel", 5))
    # Checkered diamond-plate texture on upper deck
    for y in range(11, 17):
        for x in range(7, 57):
            if (x + y) % 3 == 0:
                cv.px(x, y, C("steel", 5))
            elif (x * 2 + y) % 7 == 0:
                cv.px(x, y, C("steel", 3))
    # Front nosing lip & girder fascia of upper landing (y=17..20)
    cv.hline(6, 57, 17, C("steel", 6))
    cv.rect(5, 18, 58, 20, C("tile", 2))
    cv.hline(6, 57, 19, C("tile", 3))
    cv.hline(5, 58, 20, C("tile", 0))
    # Rivet bolts on girder fascia
    for rx in (9, 17, 46, 54):
        cv.px(rx, 19, C("steel", 5))
        cv.px(rx + 1, 19, C("rooftile", 3))

    # Left & right side return railings on upper landing wings (x=5..17, x=46..58)
    for sx0, sx1 in ((6, 16), (47, 57)):
        cv.hline(sx0, sx1, 12, C("tile", 5))
        cv.hline(sx0, sx1, 13, C("tile", 2))

    # Central Descending Steel Stair Flight (x=16..47, y=18..60) — 7 open-riser treads
    # Steel side stringer C-channels (left x=16..18, right x=45..47)
    cv.rect(16, 18, 18, 59, C("tile", 2))
    cv.vline(16, 18, 59, C("tile", 0))
    cv.vline(17, 18, 59, C("tile", 4))
    cv.rect(45, 18, 47, 59, C("tile", 1))
    cv.vline(46, 18, 59, C("tile", 3))
    cv.vline(47, 18, 59, C("tile", 0))

    # Dark recessed under-stair void (open risers reveal deep shadow & central spine beam)
    cv.rect(19, 19, 44, 58, C("kuro", 1))
    cv.rect(30, 19, 33, 58, C("tile", 1))  # central support spine under open treads

    # 7 crisp horizontal 3/4 treads (each 4px deep top + 1px anti-slip nosing + 1px open riser gap)
    for step_idx in range(7):
        ty = 19 + step_idx * 6
        # Shade slightly brighter toward upper-left, deeper lower-right
        top_main = C("steel", 4) if step_idx < 5 else C("steel", 3)
        top_hi = C("steel", 5)
        # 4px deep horizontal tread surface
        cv.rect(19, ty, 44, ty + 3, top_main)
        cv.hline(19, 38, ty, top_hi)
        # Diamond tread grip dots
        for gx in range(20, 44, 3):
            cv.px(gx, ty + 1, C("steel", 5))
            cv.px(gx + 1, ty + 2, C("steel", 3))
        # Front nosing edge (yellow safety strip on bottom & top steps, bright steel on middle steps)
        if step_idx in (0, 6):
            for nx in range(19, 45):
                cv.px(nx, ty + 3, C("yellow", 4) if (nx // 2) % 2 == 0 else C("kuro", 2))
        else:
            cv.hline(19, 44, ty + 3, C("steel", 6))
        # Underside lip of tread above open-riser gap
        cv.hline(19, 44, ty + 4, C("tile", 0))
        # Subtle rust spot near stringer weld
        if step_idx % 2 == 1:
            cv.px(19, ty + 2, C("rooftile", 3))
            cv.px(44, ty + 2, C("brick", 3))

    # Continuous stepped blue-grey tubular pipe handrails on left (x=14..17) & right (x=46..49)
    # First draw vertical baluster posts rising from the steel stringers up to the handrail line
    for step_idx in range(7):
        sy = 12 + step_idx * 6
        cv.vline(15, sy + 2, sy + 9, C("tile", 3))
        cv.vline(16, sy + 2, sy + 9, C("tile", 1))
        cv.vline(47, sy + 2, sy + 9, C("tile", 3))
        cv.vline(48, sy + 2, sy + 9, C("tile", 1))
    # Now draw a sleek continuous sloped/stepped pipe top rail + parallel mid rail
    for y in range(11, 53):
        # Smooth slight inward/stepped profile along the outer stringer guard
        cv.px(14, y, C("tile", 1))
        cv.px(15, y, C("tile", 6) if (y % 6 < 3) else C("tile", 5))
        cv.px(16, y, C("tile", 4))
        cv.px(17, y, C("tile", 1))

        cv.px(46, y, C("tile", 1))
        cv.px(47, y, C("tile", 6) if (y % 6 < 3) else C("tile", 5))
        cv.px(48, y, C("tile", 4))
        cv.px(49, y, C("tile", 1))
    # Handrail cap joints every 2 treads to emphasize 3/4 stepped descent
    for jy in (11, 23, 35, 47):
        cv.hline(14, 17, jy, C("white", 5))
        cv.hline(46, 49, jy, C("white", 5))

    # Bottom newel posts & concrete entry pad at foot of stairs
    cv.rect(14, 52, 17, 60, C("tile", 2))
    cv.vline(15, 52, 59, C("tile", 5))
    cv.rect(46, 52, 49, 60, C("tile", 2))
    cv.vline(47, 52, 59, C("tile", 5))
    cv.rect(18, 59, 45, 61, C("concrete", 4))
    cv.hline(18, 45, 59, C("concrete", 5))
    cv.hline(18, 45, 61, C("concrete", 1))

    return cv


# ---------------------------------------------------------------------------
# 2. jp-j19-apato-corridor-d (3x3 = 48x48, Class A)
#    아파트 복도 철제 현관문·우유투입구
# ---------------------------------------------------------------------------
def build_apato_corridor_d() -> Canvas:
    cv = Canvas(3, 3)

    # Drop shadow bottom-right
    cv.rect(6, 44, 45, 46, C("asphalt", 1))
    cv.rect(43, 10, 45, 45, C("asphalt", 1))

    # 3/4 Top plane of thick apato corridor wall block (y=2..9, 8px deep!)
    cv.rect(4, 2, 43, 9, C("cream", 5))
    cv.frame(4, 2, 43, 9, C("stone", 1))
    cv.hline(5, 42, 3, C("cream", 6))
    cv.hline(5, 42, 8, C("cream", 6))
    # Subtle mortar speckle on top coping
    for sx in (10, 19, 28, 36):
        cv.px(sx, 5, C("cream", 4))
        cv.px(sx + 2, 6, C("cream", 3))

    # Front wall elevation flanking piers (cream mortar clapboard siding, y=10..41)
    cv.rect(4, 10, 43, 41, C("cream", 4))
    cv.vline(4, 10, 41, C("stone", 1))
    cv.vline(43, 10, 41, C("stone", 1))
    for wy in range(13, 41, 4):
        cv.hline(5, 10, wy, C("cream", 3))
        cv.hline(37, 42, wy, C("cream", 3))
    # Right side wall slight shade
    cv.vline(42, 10, 41, C("cream", 2))

    # Protruding metal rain awning hood over doorway (y=8..12)
    cv.rect(9, 8, 38, 10, C("tile", 5))
    cv.hline(9, 38, 8, C("tile", 2))
    cv.hline(10, 37, 10, C("tile", 6))
    cv.hline(9, 38, 11, C("tile", 2))
    # Cast shadow under hood & lintel
    cv.hline(5, 42, 10, C("cream", 2))
    cv.hline(10, 37, 12, C("kuro", 1))

    # Recessed aluminum/steel outer door frame (x=11..36, y=12..41)
    cv.rect(11, 12, 36, 41, C("steel", 2))
    cv.frame(11, 12, 36, 41, C("kuro", 1))
    cv.vline(12, 13, 40, C("steel", 4))
    cv.vline(35, 13, 40, C("steel", 3))

    # Frosted wired-glass transom window above door (x=13..34, y=13..18)
    cv.rect(13, 13, 34, 18, C("glass", 4))
    cv.frame(13, 13, 34, 18, C("steel", 3))
    cv.rect(14, 14, 33, 17, C("glass", 5))
    # Diagonal frosted reflection streaks + subtle wire grid dots
    for gx in range(15, 33, 4):
        cv.px(gx, 15, C("glass", 6))
        cv.px(gx + 1, 14, C("white", 6))
        cv.px(gx + 2, 16, C("glass", 3))
    cv.hline(12, 35, 19, C("steel", 4))

    # Painted Showa mint-steel apato front door (x=13..34, y=20..41)
    cv.rect(13, 20, 34, 41, C("teal", 4))
    cv.vline(13, 20, 41, C("teal", 2))
    cv.vline(34, 20, 41, C("teal", 1))
    cv.hline(14, 33, 20, C("teal", 5))
    # Upper recessed panel bevel on mint door
    cv.frame(16, 22, 30, 30, C("teal", 3))
    cv.hline(17, 29, 22, C("teal", 2))
    cv.hline(17, 29, 30, C("teal", 5))

    # Door number plate "203" + peephole lens
    cv.rect(19, 24, 27, 27, C("white", 6))
    cv.frame(19, 24, 27, 27, C("teal", 1))
    cv.px(21, 25, C("kuro", 1))
    cv.px(23, 25, C("kuro", 1))
    cv.px(24, 26, C("kuro", 1))
    cv.px(25, 25, C("kuro", 1))
    cv.px(23, 29, C("kuro", 0))  # peephole
    cv.px(24, 29, C("steel", 5))

    # Cylindrical silver doorknob & deadbolt on right (cleanly separated from panel)
    cv.rect(31, 29, 33, 30, C("steel", 4))  # deadbolt
    cv.px(32, 29, C("kuro", 1))
    cv.rect(31, 32, 33, 34, C("steel", 5))  # knob
    cv.px(31, 32, C("white", 6))
    cv.px(33, 34, C("steel", 2))

    # Built-in aluminum mail & milk-delivery slot flap (x=17..28, y=33..36)
    cv.rect(17, 33, 28, 36, C("steel", 4))
    cv.frame(17, 33, 28, 36, C("teal", 1))
    cv.hline(18, 27, 34, C("steel", 6))
    cv.hline(18, 27, 35, C("kuro", 1))  # slot shadow
    cv.px(19, 34, C("red", 4))  # tiny mail sticker

    # Lower door ventilation louvers
    for ly in (38, 40):
        cv.hline(18, 29, ly, C("teal", 2))
        cv.hline(18, 29, ly - 1, C("teal", 5))

    # Corridor wall details: warm glowing porch light & intercom/bell on right pier
    cv.rect(38, 16, 41, 20, C("yellow", 4))
    cv.frame(38, 16, 41, 20, C("steel", 2))
    cv.rect(39, 17, 40, 19, C("yellow", 5))
    # Chime button & vertical family nameplate ("佐藤")
    cv.rect(38, 23, 41, 28, C("white", 5))
    cv.frame(38, 23, 41, 28, C("stone", 2))
    cv.px(39, 25, C("kuro", 1))
    cv.px(40, 26, C("kuro", 1))
    cv.rect(38, 30, 41, 33, C("concrete", 3))
    cv.px(39, 31, C("kuro", 2))

    # Left pier small gas/electric conduit pipe
    cv.vline(7, 11, 41, C("steel", 4))
    cv.vline(8, 11, 41, C("steel", 2))
    cv.hline(6, 9, 21, C("steel", 3))
    cv.hline(6, 9, 34, C("steel", 3))

    # Protruding 3/4 concrete threshold step at bottom (y=41..45)
    cv.rect(4, 41, 43, 43, C("concrete", 5))
    cv.hline(11, 36, 41, C("concrete", 4))
    cv.hline(5, 42, 43, C("concrete", 6))
    cv.rect(4, 44, 43, 45, C("concrete", 2))
    cv.frame(4, 41, 43, 45, C("concrete", 0))
    cv.hline(5, 42, 42, C("concrete", 5))

    return cv


# ---------------------------------------------------------------------------
# 3. jp-j19-apato-post-row (3x2 = 48x32, Class A)
#    아파트 계단 밑 벽걸이 우편함 열
# ---------------------------------------------------------------------------
def build_apato_post_row() -> Canvas:
    cv = Canvas(3, 2)

    # Ground contact shadow
    cv.rect(6, 27, 45, 30, C("asphalt", 1))

    # Twin sturdy dark-timber mounting posts + rear crossbeam under stairs
    for px0 in (7, 36):
        # Post concrete footing
        cv.rect(px0 - 1, 26, px0 + 5, 29, C("concrete", 2))
        cv.hline(px0, px0 + 4, 26, C("concrete", 5))
        # Timber post
        cv.rect(px0, 2, px0 + 4, 26, C("wood", 2))
        cv.vline(px0, 2, 26, C("wood", 0))
        cv.vline(px0 + 1, 2, 26, C("wood", 4))
        cv.vline(px0 + 2, 2, 26, C("wood", 3))
        cv.vline(px0 + 4, 2, 26, C("wood", 0))
        # Top end-grain of post
        cv.rect(px0 + 1, 2, px0 + 3, 3, C("cedar", 4))

    # Horizontal timber backing rail visible behind lower part of boxes
    cv.rect(5, 22, 42, 24, C("wood", 2))
    cv.hline(5, 42, 24, C("wood", 0))

    # Protective galvanized sloped 3/4 rain-hood & mailbox top plane (y=4..10, 7px deep!)
    cv.rect(4, 4, 42, 9, C("steel", 5))
    cv.frame(4, 4, 42, 9, C("steel", 1))
    cv.hline(5, 41, 5, C("steel", 6))
    # Ribbed seams across the 6-box galvanized top hood aligned 1:1 with the 6 boxes below!
    for sx in (11, 17, 23, 29, 35):
        cv.vline(sx, 5, 9, C("steel", 3))
        cv.vline(sx + 1, 5, 8, C("steel", 6))
    # Crisp 1px front drip lip + 1px cast eave shadow
    cv.hline(5, 41, 9, C("white", 6))
    cv.hline(4, 42, 10, C("steel", 1))

    # Row of 6 equal 6px-pitch galvanized-steel vertical apato mailboxes (x=5..41, y=10..23)
    cv.rect(5, 10, 41, 23, C("steel", 1))
    for idx in range(6):
        bx0 = 6 + idx * 6
        bx1 = bx0 + 4  # 5px wide box face separated by 1px steel[1] divider at 11,17,23,29,35
        cv.rect(bx0, 11, bx1, 22, C("steel", 4))
        cv.vline(bx0, 11, 22, C("steel", 5))
        cv.vline(bx1, 11, 22, C("steel", 3))
        cv.hline(bx0, bx1, 11, C("steel", 2))  # hood eave shadow
        # Mail insertion slot with rain flap
        cv.hline(bx0 + 1, bx1 - 1, 12, C("steel", 6))
        cv.hline(bx0 + 1, bx1 - 1, 13, C("kuro", 0))
        # Vertical white paper nameplate strip ("101".."203")
        cv.rect(bx0 + 1, 15, bx0 + 2, 19, C("white", 6))
        cv.px(bx0 + 1, 16, C("kuro", 2))
        cv.px(bx0 + 1, 18, C("kuro", 2))
        # Tiny round inspection peephole + bottom turn-latch
        cv.px(bx1 - 1, 16, C("kuro", 1))
        cv.px(bx1 - 1, 20, C("steel", 6))
        cv.px(bx1 - 1, 21, C("steel", 2))

        # Lived-in touches: white letter in box #2, red flyer peeking from box #5
        if idx == 1:
            cv.rect(bx0 + 1, 12, bx0 + 3, 13, C("white", 6))
            cv.px(bx0 + 3, 12, C("blue", 4))
        elif idx == 4:
            cv.rect(bx0 + 1, 12, bx0 + 3, 13, C("red", 4))
            cv.px(bx0 + 2, 12, C("yellow", 5))

    return cv


# ---------------------------------------------------------------------------
# 4. jp-j19-apato-shoe-cab (3x3 = 48x48, Class A)
#    좁은 현관 목재 신발장·열쇠 트레이
# ---------------------------------------------------------------------------
def build_apato_shoe_cab() -> Canvas:
    cv = Canvas(3, 3)

    # Floor shadow bottom-right
    cv.rect(7, 43, 44, 45, C("asphalt", 1))
    cv.rect(42, 14, 44, 44, C("asphalt", 1))

    # Main wooden getabako cabinet silhouette (x=5..42, y=10..43)
    # 1) Deep 3/4 Top Counter Plane (y=10..18, 9px deep!)
    cv.rect(5, 10, 42, 18, C("cedar", 5))
    cv.frame(5, 10, 42, 18, C("wood", 1))
    cv.hline(6, 41, 11, C("cedar", 6))
    # Subtle horizontal oak grain lines on top surface
    for gx, gy in ((9, 13), (22, 12), (28, 15), (14, 16), (34, 14)):
        cv.hline(gx, gx + 4, gy, C("cedar", 4))
    # Crisp 1px front bevel highlight + 2px eave shadow under overhang
    cv.hline(6, 41, 18, C("cream", 5))
    cv.hline(5, 42, 19, C("wood", 1))

    # 2) Cabinet body & doors (x=6..41, y=20..39)
    cv.rect(6, 20, 41, 39, C("cedar", 4))
    cv.vline(6, 20, 43, C("wood", 1))
    cv.vline(41, 20, 43, C("wood", 1))
    cv.hline(7, 40, 20, C("cedar", 2))  # under-top eave shadow
    cv.vline(7, 21, 39, C("cedar", 5))
    cv.vline(40, 21, 39, C("cedar", 3))

    # Left & center double louvered shoe doors (x=8..17 and x=18..27, y=21..38)
    for dx0, dx1 in ((8, 17), (19, 28)):
        cv.rect(dx0, 21, dx1, 38, C("cedar", 4))
        cv.frame(dx0, 21, dx1, 38, C("wood", 2))
        # Louvered horizontal ventilation slats
        for ly in range(23, 37, 2):
            cv.hline(dx0 + 2, dx1 - 2, ly, C("cedar", 2))
            cv.hline(dx0 + 2, dx1 - 2, ly + 1, C("cedar", 5))
    cv.vline(18, 21, 38, C("wood", 1))
    # Door handles
    cv.vline(16, 28, 31, C("steel", 5))
    cv.vline(20, 28, 31, C("steel", 5))

    # Right section (x=30..39): top utility drawer + tall umbrella/boot door
    cv.vline(29, 21, 38, C("wood", 2))
    cv.rect(30, 21, 39, 25, C("cedar", 5))
    cv.frame(30, 21, 39, 25, C("wood", 2))
    cv.rect(34, 23, 35, 23, C("yellow", 4))  # brass drawer knob
    cv.rect(30, 26, 39, 38, C("cedar", 4))
    cv.frame(30, 26, 39, 38, C("wood", 2))
    cv.rect(32, 28, 37, 36, C("cedar", 3))
    cv.vline(31, 30, 33, C("steel", 5))

    # 3) Bottom recessed open shoe cubby + short legs (y=39..43)
    cv.hline(6, 41, 39, C("wood", 1))
    cv.rect(7, 40, 9, 43, C("cedar", 3))
    cv.rect(38, 40, 40, 43, C("cedar", 2))
    cv.rect(10, 40, 37, 43, C("darkwood", 1))
    # Neatly parked pair of everyday sneakers under the cabinet
    for sx in (14, 20):
        cv.rect(sx, 41, sx + 4, 42, C("blue", 4))
        cv.hline(sx, sx + 4, 43, C("white", 5))
        cv.px(sx + 1, 41, C("white", 6))
    # Second pair of brown loafers on right
    for sx in (28, 33):
        cv.rect(sx, 41, sx + 3, 43, C("wood", 4))
        cv.hline(sx, sx + 3, 41, C("wood", 5))

    # 4) Props on top counter plane (ceramic key dish, hanko seal, potted succulent)
    # Cast shadows on counter top
    cv.rect(10, 15, 20, 16, C("cedar", 3))
    cv.rect(30, 14, 39, 16, C("cedar", 3))

    # Glazed blue-and-white ceramic key tray (x=9..19, y=11..15)
    cv.rect(9, 11, 19, 15, C("tile", 3))
    cv.hline(10, 18, 11, C("white", 6))
    cv.hline(10, 18, 15, C("tile", 5))
    cv.rect(10, 12, 18, 14, C("coolwhite", 4))
    # Brass keys & red leather keytag inside dish
    cv.hline(12, 15, 13, C("yellow", 4))
    cv.px(12, 12, C("yellow", 5))
    cv.rect(15, 12, 16, 13, C("red", 4))

    # Small wooden hanko delivery stamp case in middle (x=23..25, y=9..14)
    cv.rect(23, 9, 25, 14, C("wood", 2))
    cv.vline(23, 10, 14, C("wood", 4))
    cv.hline(23, 25, 9, C("red", 4))  # vermilion cap

    # Potted green rosette succulent on right (x=29..38, y=4..15)
    # Terracotta mini pot (y=10..15)
    cv.rect(31, 10, 36, 15, C("brick", 4))
    cv.vline(31, 10, 15, C("brick", 5))
    cv.vline(36, 10, 15, C("brick", 2))
    cv.hline(30, 37, 10, C("brick", 6))
    cv.hline(31, 36, 15, C("brick", 1))
    # Plump succulent leaves (y=4..10)
    cv.ellipse_fill(33.5, 7.5, 4.0, 3.0, C("foliage", 3))
    cv.px(32, 6, C("foliage", 5))
    cv.px(33, 5, C("foliage", 6))
    cv.px(35, 6, C("foliage", 5))
    cv.px(31, 7, C("foliage", 5))
    cv.px(34, 7, C("green", 5))
    cv.px(36, 8, C("foliage", 4))
    cv.px(33, 9, C("foliage", 4))
    cv.px(33, 7, C("foliage", 2))  # rosette center

    return cv


# ---------------------------------------------------------------------------
# 5. jp-j19-apato-umb-stand (2x2 = 32x32, Class A)
#    아파트 복도 비닐우산 꽂힌 우산꽂이
# ---------------------------------------------------------------------------
def build_apato_umb_stand() -> Canvas:
    cv = Canvas(2, 2)

    # Ground contact shadow
    cv.rect(8, 27, 27, 29, C("asphalt", 1))

    # Rear wire rim of dark-iron rectangular stand (x=7..24, y=12..16 -> 5px 3/4 opening!)
    cv.hline(8, 23, 12, C("kuro", 3))
    cv.vline(7, 13, 26, C("kuro", 1))
    cv.vline(24, 13, 26, C("kuro", 0))
    # Interior depth of bottom weighted steel drip pan (y=23..28, 4px 3/4 pan top + 2px front lip)
    cv.rect(7, 23, 24, 26, C("steel", 2))
    cv.rect(8, 24, 23, 25, C("steel", 3))
    cv.px(11, 24, C("glass", 4))  # rainwater droplet sheen in drip tray
    cv.px(18, 25, C("glass", 4))
    cv.hline(7, 24, 26, C("steel", 4))
    cv.rect(7, 27, 24, 28, C("kuro", 1))
    cv.hline(8, 23, 27, C("kuro", 2))

    # Umbrellas standing inside the wire rack (drawn before front wire grid so grid overlaps!)
    # Umbrella 1 (left): Classic Japanese clear vinyl umbrella with white curved J-handle
    # White J-hook handle (x=6..10, y=3..7)
    cv.hline(7, 9, 3, C("white", 6))
    cv.vline(6, 4, 5, C("white", 5))
    cv.vline(10, 4, 8, C("white", 6))
    cv.vline(9, 4, 7, C("white", 3))
    # Rolled translucent vinyl canopy (x=9..13, y=8..24)
    for y in range(8, 25):
        cv.px(9, y, C("glass", 3))
        cv.px(10, y, C("glass", 6))
        cv.px(11, y, C("coolwhite", 5))
        cv.px(12, y, C("glass", 4))
    cv.hline(9, 12, 15, C("white", 6))  # snap strap

    # Umbrella 2 (center): Second clear vinyl umbrella leaning slightly upright
    cv.hline(13, 15, 2, C("white", 6))
    cv.vline(12, 3, 4, C("white", 4))
    cv.vline(15, 3, 7, C("white", 6))
    for y in range(7, 25):
        cv.px(14, y, C("glass", 4))
        cv.px(15, y, C("coolwhite", 5))
        cv.px(16, y, C("glass", 5))
        cv.px(17, y, C("glass", 2))

    # Umbrella 3 (right): Navy umbrella with warm wooden curved handle
    cv.hline(19, 22, 4, C("cedar", 5))
    cv.px(23, 5, C("cedar", 4))
    cv.vline(19, 5, 9, C("cedar", 4))
    cv.vline(18, 5, 8, C("wood", 2))
    for y in range(9, 25):
        cv.px(18, y, C("navy", 2))
        cv.px(19, y, C("navy", 4))
        cv.px(20, y, C("navy", 3))
        cv.px(21, y, C("navy", 1))
    cv.hline(18, 21, 14, C("yellow", 4))  # brass button strap

    # Umbrella 4 (front-right): Compact navy/crimson folding umbrella tucked low
    cv.rect(21, 11, 23, 12, C("steel", 5))  # flat silver knob cap
    for y in range(13, 25):
        cv.px(21, y, C("red", 4))
        cv.px(22, y, C("red", 3))
        cv.px(23, y, C("red", 1))

    # Front wire rim & open mesh grid of the dark-iron stand (y=15..26)
    cv.px(7, 13, C("kuro", 4))
    cv.px(7, 14, C("kuro", 4))
    cv.px(24, 13, C("kuro", 3))
    cv.px(24, 14, C("kuro", 3))
    # Front top bar of the 3/4 rectangular rim at y=16
    cv.hline(7, 24, 16, C("steel", 3))
    cv.hline(8, 23, 17, C("kuro", 1))
    # Middle horizontal wire band
    cv.hline(7, 24, 21, C("kuro", 2))
    # Vertical front wire bars
    for wx in (11, 15, 20):
        cv.vline(wx, 17, 26, C("kuro", 2))

    return cv


# ---------------------------------------------------------------------------
# 6. jp-j19-apato-parcel-bx (3x3 = 48x48, Class A)
#    아파트 1층 무인 택배보관함(타쿠하이)
# ---------------------------------------------------------------------------
def build_apato_parcel_bx() -> Canvas:
    cv = Canvas(3, 3)

    # Drop shadow bottom-right
    cv.rect(7, 44, 45, 46, C("asphalt", 1))
    cv.rect(42, 10, 45, 45, C("asphalt", 1))

    # 1) Deep 3/4 weatherproof steel top roof cap (x=5..42, y=3..10 -> 8px deep!)
    cv.rect(5, 3, 42, 10, C("kuro", 4))
    cv.frame(5, 3, 42, 10, C("kuro", 0))
    cv.rect(6, 4, 41, 6, C("kuro", 5))
    cv.hline(6, 35, 4, C("steel", 5))  # top-left metallic sheen
    cv.vline(24, 4, 9, C("kuro", 3))  # panel seam on roof
    # 1px crisp front roof lip + 2px dark eave shadow
    cv.hline(6, 41, 10, C("steel", 5))
    cv.hline(5, 42, 11, C("kuro", 0))

    # 2) Main dark-charcoal steel locker body (x=5..42, y=12..42)
    cv.rect(5, 12, 42, 42, C("kuro", 2))
    cv.vline(5, 12, 44, C("kuro", 0))
    cv.vline(42, 12, 44, C("kuro", 0))
    cv.hline(6, 41, 12, C("kuro", 1))
    cv.vline(6, 13, 41, C("kuro", 4))
    cv.vline(41, 13, 41, C("kuro", 1))

    # Left column: 3 stacked parcel locker doors (x=8..23: S, M, M)
    left_doors = [(13, 19), (21, 30), (32, 41)]
    for idx, (dy0, dy1) in enumerate(left_doors):
        cv.rect(8, dy0, 23, dy1, C("kuro", 3))
        cv.frame(8, dy0, 23, dy1, C("kuro", 0))
        cv.hline(9, 22, dy0 + 1, C("kuro", 4))
        cv.vline(9, dy0 + 1, dy1 - 1, C("kuro", 4))
        # Number label tag top-left
        cv.rect(10, dy0 + 2, 12, dy0 + 3, C("white", 5))
        # Recessed latch & occupancy indicator window on right side of door
        mid_y = (dy0 + dy1) // 2
        cv.rect(20, mid_y - 1, 21, mid_y + 1, C("steel", 4))
        # Red "occupied" indicator on middle box, green "available" on others
        ind_col = C("red", 4) if idx == 1 else C("green", 4)
        cv.px(18, dy0 + 2, ind_col)

    # Center vertical frame divider
    cv.vline(24, 13, 41, C("kuro", 1))

    # Right column (x=25..40): Header sign + Touchscreen/Keypad console + Large bottom locker
    # Top blue/white "宅配BOX" header plate (y=13..16)
    cv.rect(25, 13, 40, 16, C("blue", 3))
    cv.frame(25, 13, 40, 16, C("kuro", 0))
    for tx in (27, 29, 32, 34, 37):
        cv.px(tx, 14, C("white", 6))
        cv.px(tx, 15, C("coolwhite", 4))

    # Control console unit (y=17..27)
    cv.rect(25, 17, 40, 27, C("steel", 2))
    cv.frame(25, 17, 40, 27, C("kuro", 0))
    # Glowing cyan LCD display (x=27..33, y=18..22)
    cv.rect(27, 18, 33, 22, C("glass", 2))
    cv.rect(28, 19, 32, 21, C("glass", 5))
    cv.px(28, 19, C("white", 6))
    cv.px(30, 20, C("glass", 6))
    # 3x3 silver numeric keypad (x=35..39, y=18..22)
    for ky in (18, 20, 22):
        for kx in (35, 37, 39):
            cv.px(kx, ky, C("white", 5))
    # Card reader / receipt printer slot & green status LED (y=24..26)
    cv.hline(27, 33, 25, C("kuro", 0))
    cv.hline(27, 33, 24, C("steel", 4))
    cv.rect(36, 24, 38, 25, C("green", 4))

    # Large lower parcel locker door (x=25..40, y=29..41)
    cv.rect(25, 29, 40, 41, C("kuro", 3))
    cv.frame(25, 29, 40, 41, C("kuro", 0))
    cv.hline(26, 39, 30, C("kuro", 4))
    cv.vline(26, 30, 40, C("kuro", 4))
    cv.rect(27, 31, 29, 32, C("white", 5))
    cv.px(35, 31, C("red", 4))  # occupied indicator
    cv.rect(27, 34, 28, 37, C("steel", 4))  # vertical recessed handle

    # 3) Heavy anchored steel/concrete plinth base (y=42..44)
    cv.rect(5, 42, 42, 44, C("kuro", 1))
    cv.hline(6, 41, 43, C("concrete", 3))
    cv.hline(5, 42, 44, C("kuro", 0))

    return cv


# ---------------------------------------------------------------------------
# 7. jp-j19-apato-cor-rail (4x2 = 64x32, Class A)
#    아파트 2층 개방 복도 철제 난간
# ---------------------------------------------------------------------------
def build_apato_cor_rail() -> Canvas:
    cv = Canvas(4, 2)

    # Bottom soffit / drop shadow
    cv.rect(2, 29, 62, 30, C("asphalt", 1))

    # 1) Concrete 2F Walkway Curb Base (x=1..62, y=19..29)
    # 5px deep 3/4 concrete curb top plane (y=19..23)
    cv.rect(1, 19, 62, 23, C("concrete", 5))
    cv.frame(1, 19, 62, 23, C("concrete", 1))
    cv.hline(2, 61, 20, C("concrete", 6))
    # Expansion slab joints & subtle moss weathering flecks
    for jx in (21, 42):
        cv.vline(jx, 20, 28, C("concrete", 2))
        cv.vline(jx + 1, 20, 23, C("concrete", 6))
    for mx, my in ((8, 22), (26, 21), (49, 22), (55, 27)):
        cv.px(mx, my, C("moss", 2))
    # 1px crisp front top bevel + 5px front vertical concrete slab fascia (y=24..29)
    cv.hline(2, 61, 24, C("concrete", 6))
    cv.rect(1, 25, 62, 29, C("concrete", 3))
    cv.frame(1, 25, 62, 29, C("concrete", 0))
    cv.hline(2, 61, 25, C("concrete", 2))
    cv.hline(2, 61, 26, C("concrete", 4))
    # Rainwater scupper weep holes in concrete curb
    for wx in (14, 48):
        cv.rect(wx, 27, wx + 2, 28, C("kuro", 0))
        cv.hline(wx, wx + 2, 29, C("concrete", 1))

    # 2) Open-air Showa painted blue-grey steel bar railing (x=1..62, y=3..21)
    # Broad 3/4 flat-top tubular steel handrail cap (y=3..6, 4px physical band)
    cv.rect(1, 3, 62, 6, C("tile", 4))
    cv.hline(1, 62, 3, C("tile", 1))
    cv.hline(2, 61, 4, C("tile", 6))  # sunlit top plane of handrail
    cv.hline(2, 61, 5, C("tile", 5))  # front bevel of handrail
    cv.hline(1, 62, 6, C("tile", 1))  # underside shade

    # Upper & lower horizontal sub-rails (y=8..9 and y=17..18)
    cv.hline(2, 61, 8, C("tile", 4))
    cv.hline(2, 61, 9, C("tile", 1))
    cv.hline(2, 61, 17, C("tile", 4))
    cv.hline(2, 61, 18, C("tile", 1))

    # Closely spaced vertical steel balusters (symmetric left & right spans)
    for bx in (8, 12, 16, 25, 29, 33, 37, 46, 50, 54):
        cv.vline(bx, 7, 17, C("tile", 5))
        cv.vline(bx + 1, 7, 17, C("tile", 1))

    # Central Showa geometric diamond/ring ironwork accent + small white caution plate
    cv.rect(28, 11, 35, 15, C("white", 5))
    cv.frame(28, 11, 35, 15, C("tile", 1))
    cv.hline(30, 33, 12, C("red", 4))
    cv.hline(30, 33, 14, C("kuro", 2))

    # 4 sturdy square steel main stanchion posts bolted symmetrically onto the 3/4 concrete top!
    for px0 in (3, 20, 41, 58):
        # Diagonal cast shadow on the concrete curb top
        if px0 + 4 <= 61:
            cv.rect(px0 + 2, 21, px0 + 4, 22, C("concrete", 3))
        # Bolted steel base flange plate sitting at y=20..21 inside the 5px concrete top
        cv.rect(max(2, px0 - 1), 20, min(61, px0 + 3), 21, C("steel", 3))
        cv.hline(max(2, px0 - 1), min(61, px0 + 3), 20, C("steel", 5))
        # Vertical square post rising to handrail
        cv.rect(px0, 6, px0 + 2, 20, C("tile", 2))
        cv.vline(px0, 6, 20, C("tile", 5))
        cv.vline(px0 + 2, 6, 20, C("tile", 0))
        # Small rust touch at weld joint
        cv.px(px0 + 1, 19, C("rooftile", 3))

    return cv


# ---------------------------------------------------------------------------
# 8. jp-j19-apato-shared-sk (3x3 = 48x48, Class A)
#    오래된 아파트 공용 복도 세면대
# ---------------------------------------------------------------------------
def build_apato_shared_sk() -> Canvas:
    cv = Canvas(3, 3)

    # Floor contact shadow
    cv.rect(7, 43, 45, 46, C("asphalt", 1))
    cv.rect(42, 12, 45, 44, C("asphalt", 1))

    # 1) Upper wooden-framed tiled backsplash wall block with 6px deep 3/4 top ledge (y=3..21)
    cv.rect(6, 3, 41, 8, C("cedar", 4))
    cv.frame(6, 3, 41, 8, C("wood", 1))
    cv.hline(7, 40, 4, C("cedar", 5))
    cv.hline(7, 40, 7, C("cedar", 6))
    cv.hline(6, 41, 8, C("wood", 1))

    # Pastel mint & cream mosaic tile backsplash (x=6..41, y=9..21)
    cv.rect(6, 9, 41, 21, C("coolwhite", 4))
    cv.vline(6, 9, 21, C("wood", 1))
    cv.vline(41, 9, 21, C("wood", 1))
    for ty in range(9, 22, 3):
        cv.hline(7, 40, ty, C("coolwhite", 2))
    for tx in range(7, 41, 3):
        cv.vline(tx, 9, 21, C("coolwhite", 2))
    # Checker mint mosaic accents
    for ty in range(10, 21, 3):
        for tx in range(8, 40, 6):
            cv.rect(tx, ty, tx + 1, ty + 1, C("teal", 5))
    cv.hline(7, 40, 9, C("coolwhite", 2))  # top ledge shadow

    # Wooden-framed wall mirror in center (x=16..31, y=10..19)
    cv.rect(16, 10, 31, 19, C("wood", 3))
    cv.frame(16, 10, 31, 19, C("wood", 0))
    cv.rect(18, 12, 29, 17, C("glass", 4))
    # Clean diagonal mirror reflection highlights (no X)
    for i in range(5):
        cv.px(19 + i, 16 - i, C("glass", 6))
        cv.px(20 + i, 16 - i, C("white", 6))
        cv.px(24 + i, 16 - (i // 2), C("glass", 5))

    # Hanging pastel hand towel on right wall ring (x=34..38, y=11..19)
    cv.rect(35, 11, 37, 12, C("steel", 4))  # towel ring
    cv.rect(34, 13, 38, 19, C("pink", 5))
    cv.vline(34, 13, 19, C("pink", 3))
    cv.vline(38, 13, 19, C("pink", 2))
    cv.hline(34, 38, 18, C("white", 6))  # white stripe near hem

    # Toothbrush mug on tiny shelf on left (x=9..12, y=17..21)
    cv.rect(9, 18, 11, 21, C("blue", 4))
    cv.px(9, 16, C("white", 6))
    cv.px(9, 17, C("red", 4))
    cv.px(11, 17, C("yellow", 4))

    # 2) Deep 3/4 Vintage Mosaic-Tiled Communal Sink Trough (x=5..42, y=21..34)
    # 8px deep 3/4 top rim & recessed wet basin (y=21..28)
    cv.rect(5, 21, 42, 28, C("coolwhite", 5))
    cv.frame(5, 21, 42, 28, C("tile", 1))
    # Colorful vintage Showa pebble-mosaic dots along the broad sink rim
    for mx, col in ((7, C("teal", 4)), (13, C("pink", 4)), (24, C("teal", 4)), (35, C("yellow", 4)), (39, C("teal", 4))):
        cv.px(mx, 22, col)
        cv.px(mx + 1, 27, col)

    # Sunken inner basin trough (x=9..33, y=23..26)
    cv.rect(9, 23, 33, 26, C("tile", 4))
    cv.hline(9, 33, 23, C("tile", 2))  # inner north wall of trough
    cv.vline(9, 23, 26, C("tile", 2))
    cv.rect(10, 24, 32, 26, C("coolwhite", 3))
    # Pooled water sheen & silver central drain
    cv.rect(18, 25, 24, 26, C("glass", 5))
    cv.rect(20, 25, 21, 25, C("kuro", 1))  # drain strainer

    # Twin vintage brass faucets mounted over trough (x=15 and x=27)
    for fx in (15, 27):
        cv.rect(fx, 19, fx + 2, 21, C("yellow", 3))
        cv.px(fx + 1, 18, C("yellow", 5))  # cross-handle tap top
        cv.hline(fx, fx + 2, 18, C("yellow", 4))
        cv.vline(fx + 1, 21, 23, C("orange", 3))  # curved brass spout
        cv.px(fx + 1, 24, C("glass", 6))  # water droplet

    # Blue soap dish + ivory/pink soap bar on wide right counter rim (x=35..40, y=23..26)
    cv.rect(35, 23, 40, 26, C("blue", 4))
    cv.rect(36, 23, 39, 25, C("pink", 5))
    cv.px(36, 23, C("white", 6))

    # Crisp 1px front rim highlight + 5px tiled front apron (y=28..34)
    cv.hline(6, 41, 28, C("white", 6))
    cv.rect(5, 29, 42, 34, C("coolwhite", 4))
    cv.frame(5, 29, 42, 34, C("tile", 1))
    for tx in range(8, 41, 3):
        cv.vline(tx, 30, 33, C("coolwhite", 2))
    cv.hline(6, 41, 31, C("coolwhite", 2))
    for tx in range(9, 40, 6):
        cv.px(tx, 30, C("teal", 4))
        if tx + 3 <= 40:
            cv.px(tx + 3, 32, C("teal", 4))

    # 3) Open underside legs, exposed S-trap drain pipe, and blue washbucket (y=35..44)
    # Recessed floor slab under sink
    cv.rect(7, 40, 40, 44, C("concrete", 2))
    cv.hline(7, 40, 40, C("concrete", 3))
    # Left & right tiled concrete support pillars
    for lx0 in (6, 37):
        cv.rect(lx0, 35, lx0 + 4, 44, C("concrete", 4))
        cv.frame(lx0, 35, lx0 + 4, 44, C("tile", 1))
        cv.vline(lx0 + 1, 36, 43, C("concrete", 5))

    # Exposed metal S-trap drain pipe in center (x=20..24, y=35..42)
    cv.vline(20, 35, 39, C("steel", 4))
    cv.vline(21, 35, 39, C("steel", 2))
    cv.hline(20, 23, 39, C("steel", 3))
    cv.vline(23, 37, 42, C("steel", 4))
    cv.vline(24, 37, 42, C("steel", 2))

    # Small blue plastic washbucket tucked under left side (x=12..17, y=38..43)
    cv.rect(12, 39, 17, 43, C("blue", 3))
    cv.vline(13, 39, 43, C("blue", 4))
    cv.hline(12, 17, 38, C("blue", 5))
    cv.hline(13, 16, 39, C("blue", 1))

    return cv


# ---------------------------------------------------------------------------
# 9. jp-j19-apato-fire-ext (2x3 = 32x48, Class A)
#    아파트 복도 소화기 거치대·게시판
# ---------------------------------------------------------------------------
def build_apato_fire_ext() -> Canvas:
    cv = Canvas(2, 3)

    # Floor contact shadow
    cv.rect(5, 44, 29, 46, C("asphalt", 1))
    cv.rect(27, 10, 29, 44, C("asphalt", 1))

    # 1) Physical 3/4 Apato Corridor Wall Pillar/Panel behind the station (x=4..27, y=3..42)
    # 6px deep 3/4 wooden/mortar top coping (y=3..8)
    cv.rect(4, 3, 27, 8, C("cream", 5))
    cv.frame(4, 3, 27, 8, C("stone", 1))
    cv.hline(5, 26, 4, C("cream", 6))
    cv.hline(5, 26, 7, C("cream", 6))
    cv.hline(4, 27, 8, C("stone", 1))

    # Cream plaster corridor wall face (y=9..42)
    cv.rect(4, 9, 27, 42, C("cream", 4))
    cv.vline(4, 9, 42, C("stone", 1))
    cv.vline(27, 9, 42, C("stone", 1))
    cv.hline(5, 26, 9, C("cream", 2))
    for wy in range(13, 39, 5):
        cv.hline(5, 26, wy, C("cream", 3))
    # Dark wood corridor baseboard (y=39..42)
    cv.rect(5, 39, 26, 41, C("wood", 3))
    cv.hline(5, 26, 39, C("wood", 4))
    cv.hline(4, 27, 42, C("wood", 1))

    # Small round red fire alarm bell on upper-left wall (x=7..11, y=11..15)
    cv.ellipse_fill(9.0, 13.0, 2.3, 2.3, C("red", 3))
    cv.px(8, 12, C("red", 5))
    cv.px(9, 13, C("steel", 5))

    # 2) Wooden-framed Apartment Rules & Garbage-Schedule Notice Board on right (x=15..25, y=11..29)
    cv.rect(15, 11, 25, 29, C("cedar", 3))
    cv.frame(15, 11, 25, 29, C("wood", 1))
    cv.rect(16, 12, 24, 28, C("white", 6))
    # Red top header banner ("火気厳禁 / 規則")
    cv.rect(16, 12, 24, 14, C("red", 4))
    cv.px(18, 13, C("white", 6))
    cv.px(20, 13, C("white", 6))
    cv.px(22, 13, C("white", 6))
    # Printed rule lines
    for ry in (16, 18, 20):
        cv.hline(17, 23, ry, C("kuro", 3))
    # Colorful recycling calendar grid at bottom of board (burnable/plastic/cans)
    cv.rect(17, 23, 18, 24, C("blue", 4))
    cv.rect(20, 23, 21, 24, C("yellow", 4))
    cv.rect(23, 23, 23, 24, C("green", 4))
    cv.hline(17, 23, 26, C("kuro", 4))

    # 3) Projecting White Steel Fire-Extinguisher Stand + Red Cylindrical Extinguisher (x=4..16, y=18..45)
    # Shadow cast by stand onto wall & floor
    cv.rect(16, 23, 18, 43, C("cream", 2))
    cv.rect(16, 40, 18, 42, C("wood", 1))

    # White steel stand box (x=4..15, y=29..45) with 5px deep 3/4 top cradle (y=29..33)
    cv.rect(4, 29, 15, 33, C("white", 5))
    cv.frame(4, 29, 15, 33, C("steel", 1))
    cv.rect(5, 30, 14, 32, C("steel", 2))  # hollow cradle interior around cylinder
    cv.hline(5, 14, 33, C("white", 6))
    # Stand front face (y=34..45)
    cv.rect(4, 34, 15, 45, C("white", 5))
    cv.frame(4, 34, 15, 45, C("steel", 1))
    cv.vline(5, 34, 44, C("white", 6))
    cv.vline(14, 34, 44, C("white", 3))
    # Vertical Japanese red safety stripe + white kanji strokes ("消火器")
    cv.rect(8, 35, 11, 43, C("red", 4))
    for ky in (36, 39, 42):
        cv.hline(9, 10, ky, C("white", 6))

    # Red cylindrical fire extinguisher rising from the cradle (x=6..13, y=18..32)
    # Cylinder body
    for y in range(22, 33):
        cv.px(6, y, C("red", 1))
        cv.px(7, y, C("red", 4))
        cv.px(8, y, C("red", 5))
        cv.px(9, y, C("red", 4))
        cv.px(10, y, C("red", 3))
        cv.px(11, y, C("red", 2))
        cv.px(12, y, C("red", 1))
    # 4px 3/4 elliptical domed shoulder cap (y=20..23)
    cv.ellipse_fill(9.0, 22.0, 3.2, 2.0, C("red", 4))
    cv.hline(7, 10, 21, C("red", 5))
    cv.px(8, 21, C("white", 6))  # glossy specular dot
    # White instruction label band around cylinder
    cv.rect(7, 26, 11, 29, C("white", 5))
    cv.px(8, 27, C("red", 4))
    cv.hline(8, 10, 28, C("kuro", 3))
    # Silver valve neck, dark metal outline, yellow safety pin, pressure gauge & squeeze lever (y=16..20)
    cv.rect(7, 16, 13, 20, C("kuro", 1))
    cv.rect(8, 18, 10, 20, C("steel", 5))
    cv.hline(8, 12, 17, C("steel", 6))  # top squeeze handle
    cv.px(7, 18, C("yellow", 5))  # safety pull-ring pin
    cv.px(9, 19, C("green", 4))  # pressure gauge dial
    # Black rubber discharge hose clipped down right side (x=12..14, y=19..31)
    cv.vline(12, 19, 21, C("kuro", 1))
    cv.vline(13, 21, 31, C("kuro", 1))
    cv.rect(13, 29, 14, 31, C("kuro", 0))  # flared nozzle horn
    cv.px(13, 29, C("kuro", 3))

    return cv


# ---------------------------------------------------------------------------
# 10. jp-j19-apato-mat-dc (2x1 = 32x16, Class C — flat walkable ground decal)
#     현관 앞 코코넛 섬유 도어매트(바닥)
# ---------------------------------------------------------------------------
def build_apato_mat_dc() -> Canvas:
    cv = Canvas(2, 1)

    # Flat walkable woven brown coir welcome mat on left/center (x=2..21, y=2..13)
    # Thin 1px floor contact edge on bottom/right only so it stays dead-flat walkable
    cv.hline(3, 22, 14, C("asphalt", 1))
    cv.vline(22, 3, 14, C("asphalt", 1))

    # Coir mat outer braided border (x=2..21, y=2..13)
    cv.rect(2, 2, 21, 13, C("cha", 4))
    cv.frame(2, 2, 21, 13, C("wood", 2))
    cv.hline(3, 20, 2, C("cedar", 4))
    cv.vline(2, 3, 12, C("cedar", 4))

    # Inner dark-brown stenciled frame border on coir mat
    cv.frame(4, 4, 19, 11, C("wood", 3))

    # Subtle low-contrast woven coir fiber bristle texture inside
    for y in range(3, 13):
        for x in range(3, 21):
            if (x in (4, 19) and 4 <= y <= 11) or (y in (4, 11) and 4 <= x <= 19):
                continue
            tone = C("cedar", 4) if (x + y) % 2 == 0 else C("straw", 3)
            if (x * 3 + y) % 7 == 0:
                tone = C("cedar", 5)
            cv.px(x, y, tone)

    # Small woven subtle emblem bar in center of mat (welcome motif)
    for mx in (8, 10, 12, 14):
        cv.px(mx, 7, C("wood", 3))
        cv.px(mx + 1, 8, C("wood", 2))

    # Paired apartment indoor/balcony slippers resting neatly beside the mat (x=23..30, y=3..12)
    for sx in (23, 27):
        # 1px flat contact shadow & crisp sole outline
        cv.hline(sx + 1, sx + 3, 12, C("asphalt", 1))
        cv.rect(sx, 3, sx + 3, 11, C("navy", 1))
        # Rounded navy cotton vamp strap at top (toe end y=4..7)
        cv.rect(sx + 1, 4, sx + 2, 7, C("navy", 4))
        cv.px(sx + 1, 4, C("navy", 5))
        # Exposed cream padded footbed at heel (y=8..10) framed by 1px sole edge
        cv.rect(sx + 1, 8, sx + 2, 10, C("cream", 5))
        cv.px(sx + 2, 10, C("cream", 3))

    return cv


def build_preview_4x(png_paths: list[Path], out_path: Path) -> None:
    """Build true 4x nearest-neighbor + 1x inset QA contact sheet (preview_4x.png)."""
    from PIL import ImageDraw

    cols = 5
    rows = (len(png_paths) + cols - 1) // cols
    cell_w, cell_h = 356, 304
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, sp in enumerate(png_paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(38, 43, 56, 255),
            outline=(68, 76, 96, 255),
        )
        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=(232, 236, 245, 255))

        # Exact 4x nearest-neighbor main render (never downscaled, zero overlap with 1x inset)
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        stage_w = cell_w - 94
        px = x0 + 10 + (stage_w - im4.width) // 2
        py = y0 + 28 + (cell_h - 38 - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # Dedicated 1x inset box in top-right of each cell
        ib_w, ib_h = 72, 82
        ix0 = x0 + cell_w - ib_w - 12
        iy0 = y0 + 30
        draw.rectangle([ix0, iy0, ix0 + ib_w, iy0 + ib_h], fill=(28, 32, 42, 255), outline=(88, 98, 122, 255))
        draw.text((ix0 + 6, iy0 + 3), "1x", fill=(168, 180, 204, 255))
        sheet.alpha_composite(im, (ix0 + (ib_w - w) // 2, iy0 + 16 + (ib_h - 18 - h) // 2))

    sheet.save(out_path)
    print(f"Wrote 4x+1x QA sheet: {out_path}")


BUILDERS = {
    "jp-j19-apato-steel-str": build_apato_steel_str,
    "jp-j19-apato-corridor-d": build_apato_corridor_d,
    "jp-j19-apato-post-row": build_apato_post_row,
    "jp-j19-apato-shoe-cab": build_apato_shoe_cab,
    "jp-j19-apato-umb-stand": build_apato_umb_stand,
    "jp-j19-apato-parcel-bx": build_apato_parcel_bx,
    "jp-j19-apato-cor-rail": build_apato_cor_rail,
    "jp-j19-apato-shared-sk": build_apato_shared_sk,
    "jp-j19-apato-fire-ext": build_apato_fire_ext,
    "jp-j19-apato-mat-dc": build_apato_mat_dc,
}


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for item_id, fn in BUILDERS.items():
        cv = fn()
        out = PIECES_DIR / f"{item_id}.png"
        cv.save(out)
        written.append(out)
        print(f"Generated {out.name} ({cv.w}x{cv.h})")
    build_preview_4x(sorted(written), BATCH_DIR / "preview_4x.png")


if __name__ == "__main__":
    main()
