#!/usr/bin/env python3
"""Gold Standard object-gen-v2 generator G19: Hunter-Gate Awakening & Guild Interiors B.

Produces 5 strict 3/4 top-down pixel-art sprites locked to palettes/hunter-gate.json:
  1. hg-in-quest-board.png        (4x3 = 64x48px)
  2. hg-in-guildmaster-desk.png   (4x2 = 64x32px)
  3. hg-in-mana-refiner.png       (3x3 = 48x48px)
  4. hg-in-training-dps-dummy.png (2x3 = 32x48px)
  5. hg-in-lounge-sofa-set.png    (4x2 = 64x32px)
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata" / "hunter-gate" / "ogv2-w12" / "_stage_g19"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Typed ramp accessor backed strictly by palettes/hunter-gate.json."""

    def __init__(self, palette_path: Path = DEFAULT_PALETTE) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {
            name: [hex_to_rgba(c) for c in cols]
            for name, cols in raw["ramps"].items()
        }
        self.allowed_rgb = {
            (c[0], c[1], c[2])
            for cols in self.ramps.values()
            for c in cols
        }

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]


class PixelCanvas:
    """Strict binary-alpha pixel canvas with 3/4 shading helpers."""

    def __init__(self, width: int, height: int, pal: PaletteBank) -> None:
        self.w = width
        self.h = height
        self.pal = pal
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.px = self.img.load()

    def set_px(self, x: int, y: int, color: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get_px(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def p(self, x: int, y: int, ramp: str, idx: int) -> None:
        self.set_px(x, y, self.pal.c(ramp, idx))

    def hline(self, x0: int, x1: int, y: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        col = self.pal.c(ramp, idx)
        for x in range(x0, x1 + 1):
            self.set_px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, ramp: str, idx: int) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        col = self.pal.c(ramp, idx)
        for y in range(y0, y1 + 1):
            self.set_px(x, y, col)

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        col = self.pal.c(ramp, idx)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set_px(x, y, col)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, ramp: str, idx: int) -> None:
        self.hline(x0, x1, y0, ramp, idx)
        self.hline(x0, x1, y1, ramp, idx)
        self.vline(x0, y0, y1, ramp, idx)
        self.vline(x1, y0, y1, ramp, idx)

    def beveled_panel(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str,
        fill_idx: int,
        hi_idx: int,
        sh_idx: int,
        outline_idx: int | None = None,
    ) -> None:
        self.fill_rect(x0, y0, x1, y1, ramp, fill_idx)
        self.hline(x0, x1 - 1, y0, ramp, hi_idx)
        self.vline(x0, y0, y1 - 1, ramp, hi_idx)
        self.hline(x0 + 1, x1, y1, ramp, sh_idx)
        self.vline(x1, y0 + 1, y1, ramp, sh_idx)
        if outline_idx is not None:
            self.p(x0, y0, ramp, outline_idx)
            self.p(x1, y0, ramp, outline_idx)
            self.p(x0, y1, ramp, outline_idx)
            self.p(x1, y1, ramp, outline_idx)

    def wood_plank_plane(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: str,
        base_idx: int,
        hi_idx: int,
        dark_idx: int,
        plank_h: int = 3,
        seed: int = 7,
    ) -> None:
        """Render a horizontal woodgrain plane with staggered board joints and subtle sheen."""
        for y in range(y0, y1 + 1):
            rel_y = y - y0
            is_seam = (rel_y > 0) and (rel_y % plank_h == 0)
            row_id = rel_y // plank_h
            joint_a = x0 + ((row_id * 13 + seed) % max(5, (x1 - x0 - 6))) + 3
            joint_b = x0 + ((row_id * 23 + seed * 3) % max(5, (x1 - x0 - 6))) + 3
            for x in range(x0, x1 + 1):
                if is_seam:
                    idx = dark_idx if ((x + row_id) % 5 != 0) else base_idx
                elif x in (joint_a, joint_b) and (x0 + 2 < x < x1 - 2):
                    idx = dark_idx
                else:
                    grain = (x * 3 + y * 7 + seed) % 11
                    if grain in (0, 1) and y < (y0 + y1) // 2 + 2:
                        idx = hi_idx
                    elif grain == 6:
                        idx = dark_idx
                    else:
                        idx = base_idx
                self.p(x, y, ramp, idx)

    def draw_glyph_3x5(self, x: int, y: int, ch: str, ramp: str, top_idx: int, bot_idx: int | None = None) -> None:
        """Draw crisp 3x5 pixel LED characters with optional vertical glow gradient."""
        glyphs: dict[str, list[str]] = {
            "S": ["111", "100", "111", "001", "111"],
            "A": ["010", "101", "111", "101", "101"],
            "B": ["110", "101", "110", "101", "110"],
            "9": ["111", "101", "111", "001", "111"],
            "8": ["111", "101", "111", "101", "111"],
            "0": ["111", "101", "101", "101", "111"],
            "2": ["111", "001", "111", "100", "111"],
        }
        rows = glyphs.get(ch)
        if not rows:
            return
        b_idx = top_idx if bot_idx is None else bot_idx
        for ry, row in enumerate(rows):
            t = ry / 4.0
            idx = round(top_idx * (1.0 - t) + b_idx * t)
            for rx, bit in enumerate(row):
                if bit == "1":
                    self.p(x + rx, y + ry, ramp, idx)

    def draw_contact_shadow(self, x0: int, x1: int, y_base: int, depth: int = 2) -> None:
        """Grounded 2-step bottom-right biased contact shadow using kuro[0] & asphalt[1]."""
        for dy in range(depth):
            y = y_base + dy
            ramp = "kuro" if dy == 0 else "asphalt"
            idx = 0 if dy == 0 else 1
            pad = dy
            for x in range(x0 + pad, x1 + 1 - pad):
                if self.get_px(x, y) == TRANSPARENT:
                    self.p(x, y, ramp, idx)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(out_path, format="PNG")


# ==============================================================================
# 1. hg-in-quest-board.png (4x3 = 64x48px)
# Grand Hunter Raid Commission Board + Side Kiosk Terminal
# ==============================================================================
def draw_quest_board(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(64, 48, pal)

    # --- Grounded contact shadow across board + side kiosk ---
    c.fill_rect(4, 45, 46, 46, "kuro", 0)
    c.hline(3, 47, 46, "asphalt", 0)
    c.p(2, 46, "asphalt", 1)
    c.p(47, 45, "asphalt", 0)
    c.fill_rect(49, 45, 61, 46, "kuro", 0)
    c.p(62, 46, "asphalt", 0)

    # --- 3/4 Sloped Top Canopy / Cornice of the Grand Board (x=2..47, y=2..8) ---
    # Perspective-tapered 3/4 top roof plane sloping forward (x=4..45 at y=2 -> x=2..47 at y=6..8)
    c.hline(4, 45, 2, "darkwood", 0)
    c.hline(4, 45, 3, "wood", 5)
    c.wood_plank_plane(3, 4, 46, 6, "darkwood", base_idx=4, hi_idx=5, dark_idx=3, plank_h=2, seed=5)
    c.hline(3, 46, 6, "wood", 5)
    # Front fascia lip of canopy (y=7..8) with brass trim bar & deep soffit shadow
    c.hline(2, 47, 7, "darkwood", 2)
    c.hline(3, 46, 7, "yellow", 3)
    c.hline(4, 18, 7, "yellow", 4)
    c.hline(31, 44, 7, "yellow", 3)
    c.hline(2, 47, 8, "darkwood", 0)
    # Stepped brushed-steel perspective end-caps on left & right of sloped canopy
    c.p(3, 3, "steel", 5)
    c.vline(3, 4, 8, "steel", 3)
    c.vline(2, 5, 8, "steel", 1)
    c.p(2, 5, "steel", 4)
    c.p(46, 3, "steel", 4)
    c.vline(46, 4, 8, "steel", 2)
    c.vline(47, 5, 8, "steel", 0)
    # Steel reinforcement roof straps + brass rivets along 3/4 roof slope
    for rx in (8, 14, 35, 41):
        c.p(rx, 3, "steel", 5)
        c.p(rx, 4, "steel", 4)
        c.p(rx, 5, "yellow", 4)

    # --- Central Raised Hunter Guild Crest Medallion (x=20..29, y=1..8) ---
    c.fill_rect(20, 1, 29, 8, "darkwood", 1)
    c.hline(21, 28, 1, "yellow", 4)
    c.hline(21, 28, 2, "yellow", 5)
    c.vline(20, 2, 7, "yellow", 3)
    c.vline(29, 2, 7, "yellow", 2)
    c.hline(21, 28, 8, "yellow", 2)
    c.fill_rect(21, 3, 28, 7, "navy", 1)
    # Crossed golden blades / S-guild star emblem inside crest
    c.vline(24, 3, 7, "yellow", 5)
    c.vline(25, 3, 7, "yellow", 4)
    c.hline(22, 27, 5, "yellow", 4)
    c.p(22, 3, "teal", 4)
    c.p(27, 3, "teal", 4)
    c.p(24, 5, "white", 6)
    c.p(25, 5, "yellow", 5)

    # --- Digital S / A / B Rank Header Ticker (x=4..45, y=9..15) ---
    c.fill_rect(3, 9, 46, 15, "steel", 1)
    c.hline(4, 45, 9, "steel", 3)
    c.hline(4, 45, 15, "steel", 2)
    c.fill_rect(5, 10, 44, 14, "kuro", 0)
    # Subtle vertical dividers separating S | A | B rank zones
    c.vline(18, 10, 14, "steel", 2)
    c.vline(31, 10, 14, "steel", 2)

    # Zone 1: S-RANK urgent crimson/gold ticker (x=6..17, y=10..14)
    c.draw_glyph_3x5(6, 10, "S", "red", top_idx=5, bot_idx=3)
    c.p(6, 10, "yellow", 5)  # hot core glint on S
    # Animated-look LED status bars beside S
    c.hline(10, 16, 10, "red", 4)
    c.hline(10, 14, 11, "red", 3)
    c.hline(10, 16, 13, "yellow", 4)
    c.p(16, 11, "red", 5)
    c.p(15, 13, "red", 4)

    # Zone 2: A-RANK gold/amber ticker (x=19..30, y=10..14)
    c.draw_glyph_3x5(20, 10, "A", "yellow", top_idx=5, bot_idx=3)
    c.hline(24, 29, 10, "yellow", 4)
    c.hline(24, 28, 12, "orange", 4)
    c.hline(24, 29, 13, "yellow", 3)
    c.p(29, 11, "yellow", 5)

    # Zone 3: B-RANK cyan/teal mana ticker (x=32..43, y=10..14)
    c.draw_glyph_3x5(33, 10, "B", "teal", top_idx=5, bot_idx=3)
    c.hline(37, 43, 10, "teal", 4)
    c.hline(37, 41, 12, "teal", 5)
    c.hline(37, 42, 13, "teal", 3)
    c.p(43, 12, "white", 5)

    # --- Main Cork & Felt Subjugation Notice Frame (x=3..46, y=16..35) ---
    # Heavy darkwood & steel outer pillars
    c.fill_rect(3, 16, 4, 35, "darkwood", 1)
    c.vline(3, 16, 35, "darkwood", 0)
    c.vline(4, 16, 35, "steel", 3)
    c.fill_rect(45, 16, 46, 35, "darkwood", 1)
    c.vline(45, 16, 35, "steel", 2)
    c.vline(46, 16, 35, "darkwood", 0)
    # steel bolts along vertical frame posts
    for by in (18, 24, 30, 34):
        c.p(4, by, "steel", 5)
        c.p(45, by, "steel", 4)

    # Corkboard backing across 3 bays with top shadow under ticker overhang
    c.wood_plank_plane(5, 16, 44, 35, "cedar", base_idx=2, hi_idx=3, dark_idx=1, plank_h=4, seed=11)
    c.hline(5, 44, 16, "darkwood", 1)
    c.hline(5, 44, 17, "darkwood", 2)
    # Bay mullions at x=18 and x=31
    for mx in (18, 31):
        c.vline(mx, 16, 35, "darkwood", 2)
        c.vline(mx + 1, 17, 35, "darkwood", 1)
        c.p(mx, 17, "yellow", 3)
        c.p(mx, 34, "yellow", 3)

    # --- BAY 1 (x=6..17): S-Rank Red Boss Subjugation Poster + Urgent Slip ---
    # Drop shadow behind S-Rank poster
    c.fill_rect(7, 19, 17, 30, "darkwood", 1)
    # Crimson-framed S-Rank parchment (x=6..16, y=18..29)
    c.fill_rect(6, 18, 16, 29, "cream", 5)
    c.stroke_rect(6, 18, 16, 29, "red", 2)
    c.hline(6, 16, 18, "red", 3)
    c.hline(7, 15, 19, "red", 4)
    # Gold brass tack at top center
    c.p(11, 18, "yellow", 5)
    # Monster boss portrait box (x=8..13, y=21..25) — horned gate beast with red eyes
    c.fill_rect(8, 21, 13, 25, "kuro", 1)
    c.p(8, 21, "cream", 4)
    c.p(13, 21, "cream", 4)
    c.p(9, 21, "steel", 5)   # left horn
    c.p(12, 21, "steel", 5)  # right horn
    c.p(9, 23, "red", 5)     # glowing eye L
    c.p(12, 23, "red", 5)    # glowing eye R
    c.hline(9, 12, 24, "kuro", 3)
    c.p(10, 25, "white", 5)  # fang
    c.p(11, 25, "white", 5)  # fang
    # Reward & subjugation text lines
    c.hline(8, 14, 27, "darkwood", 3)
    c.hline(8, 12, 28, "yellow", 3)
    # Red guild approval stamp seal at bottom-right of S-Rank poster!
    c.fill_rect(13, 26, 15, 28, "red", 3)
    c.p(14, 27, "red", 5)

    # Small urgent bounty strip below (x=7..16, y=31..34)
    c.fill_rect(7, 31, 16, 34, "cream", 6)
    c.hline(7, 16, 31, "orange", 4)
    c.p(11, 31, "red", 4)
    c.hline(8, 14, 32, "darkwood", 3)
    c.hline(8, 12, 33, "cedar", 3)
    c.p(15, 33, "red", 3)  # mini stamp

    # --- BAY 2 (x=20..30): A-Rank Gate Notices & Party Raid Form ---
    # Top-left white subjugation notice (x=20..25, y=18..25)
    c.fill_rect(21, 19, 26, 26, "darkwood", 1)
    c.fill_rect(20, 18, 25, 25, "white", 6)
    c.hline(20, 25, 18, "blue", 4)
    c.p(22, 18, "yellow", 5)  # pin
    c.hline(21, 24, 20, "steel", 3)
    c.hline(21, 24, 22, "steel", 2)
    c.fill_rect(23, 23, 24, 24, "red", 3)  # red stamp seal

    # Top-right parchment monster bounty (x=26..30, y=19..26)
    c.fill_rect(26, 19, 30, 26, "cream", 4)
    c.hline(26, 30, 19, "yellow", 4)
    c.p(28, 19, "teal", 4)
    c.fill_rect(27, 21, 29, 23, "kuro", 1)
    c.p(28, 22, "yellow", 4)
    c.hline(27, 29, 25, "red", 3)

    # Wide Raid Party Commission Sheet below (x=20..30, y=27..34)
    c.fill_rect(21, 28, 30, 34, "darkwood", 1)
    c.fill_rect(20, 27, 29, 34, "white", 5)
    c.hline(20, 29, 27, "teal", 3)
    c.p(24, 27, "red", 4)
    c.hline(21, 27, 29, "steel", 3)
    c.hline(21, 28, 31, "steel", 2)
    c.hline(21, 25, 32, "steel", 3)
    # Crisp double red stamp seals
    c.fill_rect(27, 31, 28, 33, "red", 4)
    c.p(27, 32, "red", 2)

    # --- BAY 3 (x=33..44): B-Rank, Dungeon Material & Special Requests ---
    # Poster B1 (x=33..38, y=18..24)
    c.fill_rect(33, 18, 38, 24, "cream", 6)
    c.hline(33, 38, 18, "teal", 4)
    c.p(35, 18, "yellow", 5)
    c.hline(34, 37, 20, "darkwood", 3)
    c.hline(34, 36, 22, "darkwood", 2)
    c.p(37, 23, "red", 3)

    # Poster B2 pink special guild request (x=39..43, y=18..25)
    c.fill_rect(39, 18, 43, 25, "pink", 5)
    c.hline(39, 43, 18, "pink", 3)
    c.p(41, 18, "yellow", 5)
    c.fill_rect(40, 20, 42, 22, "kuro", 2)
    c.p(41, 21, "teal", 5)
    c.p(42, 24, "red", 3)

    # Poster B3 (x=33..38, y=26..33)
    c.fill_rect(33, 26, 38, 33, "coolwhite", 5)
    c.hline(33, 38, 26, "green", 3)
    c.p(35, 26, "red", 4)
    c.hline(34, 37, 28, "steel", 3)
    c.hline(34, 37, 30, "steel", 2)
    c.fill_rect(36, 31, 37, 32, "red", 3)

    # Poster B4 (x=39..43, y=27..34)
    c.fill_rect(39, 27, 43, 34, "cream", 5)
    c.hline(39, 43, 27, "yellow", 3)
    c.p(41, 27, "teal", 4)
    c.hline(40, 42, 29, "darkwood", 3)
    c.hline(40, 42, 31, "darkwood", 2)
    c.p(42, 33, "red", 4)

    # --- 3/4 Projecting Counter Ledge & Heavy Pedestal Base (x=2..47, y=36..45) ---
    # Visible 3/4 top ledge surface (y=36..38)
    c.hline(3, 46, 36, "wood", 5)
    c.hline(2, 47, 37, "darkwood", 5)
    c.hline(2, 47, 38, "darkwood", 3)
    c.p(2, 36, "steel", 3)
    c.p(47, 36, "steel", 2)
    # Props resting on the 3/4 ledge:
    # 1) Stack of blank white quest claim forms (x=10..15, y=35..37)
    c.fill_rect(10, 35, 15, 36, "white", 6)
    c.hline(10, 15, 37, "white", 3)
    # 2) Official red stamp pad + brass seal handle (x=33..38, y=35..37)
    c.fill_rect(33, 36, 36, 37, "red", 3)
    c.hline(34, 35, 36, "red", 5)
    c.p(38, 35, "yellow", 5)
    c.p(38, 36, "darkwood", 2)

    # Lower pedestal apron, support legs & central lockbox (y=39..45)
    c.hline(3, 46, 39, "darkwood", 1)
    # Left leg block (x=4..10, y=40..45)
    c.beveled_panel(4, 40, 10, 44, "darkwood", fill_idx=3, hi_idx=4, sh_idx=1)
    c.hline(3, 11, 45, "steel", 2)
    c.hline(4, 9, 44, "yellow", 3)
    # Right leg block (x=39..45, y=40..45)
    c.beveled_panel(39, 40, 45, 44, "darkwood", fill_idx=2, hi_idx=4, sh_idx=1)
    c.hline(38, 46, 45, "steel", 1)
    c.hline(40, 44, 44, "yellow", 2)
    # Recessed stretcher bar + central submission drop-box (x=11..38, y=40..45)
    c.fill_rect(11, 40, 38, 42, "darkwood", 1)
    c.hline(11, 38, 43, "darkwood", 2)
    c.beveled_panel(20, 39, 29, 45, "darkwood", fill_idx=3, hi_idx=4, sh_idx=1)
    c.hline(22, 27, 41, "kuro", 0)    # drop slot for completed raid slips
    c.p(24, 43, "yellow", 5)          # brass lock
    c.p(25, 43, "yellow", 3)

    # --- Side Hunter Quest Kiosk Terminal (x=48..61, y=10..45) ---
    # 3/4 Top sloped steel hood (x=49..60, y=10..14)
    c.hline(50, 59, 10, "steel", 1)
    c.fill_rect(49, 11, 60, 13, "steel", 5)
    c.hline(50, 59, 11, "steel", 6)
    c.hline(49, 60, 14, "steel", 3)
    c.p(48, 12, "steel", 2)
    c.p(61, 12, "steel", 1)
    # Top beacon strip on kiosk
    c.hline(52, 57, 12, "teal", 4)
    c.p(53, 12, "teal", 5)

    # Kiosk upper screen housing (x=48..61, y=15..26)
    c.fill_rect(48, 15, 61, 26, "kuro", 2)
    c.vline(48, 15, 44, "steel", 2)
    c.vline(49, 15, 26, "steel", 4)
    c.vline(61, 15, 44, "kuro", 0)
    # Glowing cyan/teal hunter verification screen (x=50..59, y=16..24)
    c.fill_rect(50, 16, 59, 24, "glass", 1)
    c.stroke_rect(50, 16, 59, 24, "teal", 2)
    # Radar / rank UI inside kiosk screen
    c.fill_rect(51, 17, 54, 19, "teal", 4)
    c.p(52, 18, "white", 6)
    c.hline(56, 58, 17, "yellow", 4)
    c.hline(56, 58, 19, "teal", 5)
    c.hline(51, 58, 21, "teal", 3)
    c.hline(51, 56, 23, "glass", 5)
    # Diagonal screen glass glint
    c.p(51, 17, "white", 6)
    c.p(52, 17, "glass", 6)
    c.p(51, 18, "glass", 6)

    # 3/4 Slanted Kiosk Control Deck (x=48..61, y=26..31)
    c.fill_rect(48, 26, 60, 30, "steel", 4)
    c.hline(49, 60, 26, "steel", 5)
    c.hline(48, 61, 30, "steel", 2)
    # Hunter license card scanner slot (right) + glowing LED + keypad (left)
    c.fill_rect(50, 27, 54, 29, "kuro", 1)
    c.p(50, 27, "coolwhite", 5)
    c.p(52, 27, "coolwhite", 5)
    c.p(54, 27, "teal", 4)
    c.p(50, 29, "coolwhite", 4)
    c.p(52, 29, "yellow", 4)
    c.p(54, 29, "red", 4)
    # Hunter ID card reader slot + green ready LED
    c.hline(56, 59, 28, "kuro", 0)
    c.p(59, 27, "green", 5)

    # Lower armored kiosk body + receipt dispenser + vent grille (x=48..61, y=31..45)
    c.fill_rect(49, 31, 60, 44, "kuro", 2)
    c.vline(49, 31, 44, "steel", 3)
    c.vline(60, 31, 44, "kuro", 1)
    # Thermal quest slip dispenser with white paper tongue
    c.hline(51, 56, 33, "kuro", 0)
    c.fill_rect(52, 34, 55, 36, "white", 6)
    c.p(53, 35, "red", 4)
    # Brass guild stripe & cooling louvers
    c.hline(50, 59, 38, "yellow", 3)
    for vy in (40, 42):
        c.hline(51, 58, vy, "kuro", 0)
        c.hline(51, 58, vy + 1, "steel", 2)
    # Kiosk flared steel footplate
    c.hline(48, 61, 44, "steel", 3)
    c.hline(48, 61, 45, "steel", 1)

    return c


# ==============================================================================
# 2. hg-in-guildmaster-desk.png (4x2 = 64x32px)
# Executive Ebony-and-Gold Guildmaster Desk
# ==============================================================================
def draw_guildmaster_desk(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(64, 32, pal)

    # --- Grounded Floor Contact Shadow (x=4..60, y=29..31) ---
    c.fill_rect(5, 30, 59, 31, "kuro", 0)
    c.hline(4, 60, 30, "asphalt", 0)
    c.p(3, 30, "asphalt", 1)
    c.p(60, 31, "asphalt", 0)

    # --- High-Back Executive Tufted Black Leather Chair Top (x=21..42, y=1..10) ---
    # Carved ebony & brass outer crown of chair
    c.hline(24, 39, 1, "kuro", 1)
    c.hline(24, 39, 2, "kuro", 4)  # 3/4 top leather thickness catching overhead light
    c.p(23, 1, "yellow", 5)        # left brass finial
    c.p(23, 2, "yellow", 3)
    c.p(40, 1, "yellow", 4)        # right brass finial
    c.p(40, 2, "yellow", 2)
    # Chair side wings & gilded trim
    c.vline(23, 3, 9, "yellow", 3)
    c.vline(22, 3, 9, "darkwood", 2)
    c.vline(40, 3, 9, "yellow", 2)
    c.vline(41, 3, 9, "darkwood", 1)
    # Plush black leather backrest with diamond button-tufting (x=24..39, y=3..9)
    c.fill_rect(24, 3, 39, 9, "kuro", 2)
    for y in range(3, 9):
        for x in range(24, 40):
            if (x + y) % 4 == 0:
                c.p(x, y, "kuro", 3)
    # Deep tufted leather dimples + warm brass studs
    for ty in (4, 7):
        for tx in (26, 30, 33, 37):
            c.p(tx, ty, "kuro", 0)
            c.p(tx - 1, ty - 1, "kuro", 4)
            c.p(tx, ty - 1, "asphalt", 3)
    c.p(31, 5, "yellow", 4)
    c.p(32, 5, "yellow", 3)
    # Symmetric carved ebony & brass lower wing scrolls tucked cleanly behind desktop
    c.p(22, 8, "yellow", 4)
    c.p(41, 8, "yellow", 3)

    # --- Expansive 3/4 Ebony Tabletop (x=3..60, y=9..20 — 12px deep 3/4 plane!) ---
    # Slight perspective taper at back corners (x=5..58 at y=9 -> x=3..60 at y=12..20)
    c.hline(5, 58, 9, "darkwood", 0)
    c.wood_plank_plane(4, 10, 59, 11, "darkwood", base_idx=3, hi_idx=4, dark_idx=2, plank_h=2, seed=3)
    c.wood_plank_plane(3, 12, 60, 18, "darkwood", base_idx=2, hi_idx=3, dark_idx=1, plank_h=3, seed=9)
    # Soft outer ebony contours on left/right tabletop edges
    c.vline(3, 11, 19, "darkwood", 0)
    c.vline(4, 10, 18, "darkwood", 4)
    c.vline(60, 11, 19, "darkwood", 0)
    c.vline(59, 10, 18, "darkwood", 2)

    # --- Inlaid Gold/Brass Filigree Border Around Tabletop Perimeter ---
    c.hline(6, 57, 10, "yellow", 3)
    c.hline(12, 32, 10, "yellow", 4)
    c.hline(5, 58, 17, "yellow", 3)
    c.vline(5, 11, 17, "yellow", 4)
    c.vline(58, 11, 17, "yellow", 2)
    # Corner brass fleur inlays
    for cx_b, cy_b in ((6, 11), (57, 11), (6, 16), (57, 16)):
        c.p(cx_b, cy_b, "yellow", 5 if cx_b < 30 else 3)

    # Front 3/4 Bullnose Edge of Tabletop (y=19..20)
    c.hline(3, 60, 19, "darkwood", 4)
    c.hline(4, 28, 19, "darkwood", 5)
    c.hline(3, 60, 20, "darkwood", 1)
    # Brass edge trim molding along bullnose center
    c.hline(18, 45, 19, "yellow", 4)
    c.hline(24, 38, 19, "yellow", 5)

    # --- Desktop Prop 1: Dual Widescreen Guild Monitors (x=6..21, y=4..15) ---
    # Articulated dual-arm stand base on tabletop (x=12..15, y=13..15)
    c.fill_rect(12, 13, 15, 14, "steel", 3)
    c.hline(12, 15, 13, "steel", 5)
    c.vline(13, 10, 13, "kuro", 1)
    c.vline(14, 10, 13, "steel", 3)

    # Left Monitor (angled slightly inward: x=6..13, y=5..12)
    c.fill_rect(6, 5, 13, 11, "kuro", 1)
    c.hline(6, 13, 5, "steel", 5)   # 3/4 top bezel edge
    c.vline(6, 5, 11, "steel", 4)
    c.hline(6, 13, 12, "kuro", 0)
    # Glowing Teal Gate Radar Screen (x=7..12, y=6..10)
    c.fill_rect(7, 6, 12, 10, "glass", 2)
    c.hline(8, 11, 7, "teal", 4)
    c.hline(7, 11, 8, "teal", 5)
    c.p(9, 8, "white", 6)           # active S-Gate radar ping
    c.p(10, 9, "red", 4)            # red anomaly blip
    c.hline(8, 12, 10, "teal", 3)

    # Right Monitor (x=14..21, y=4..11)
    c.fill_rect(14, 4, 21, 10, "kuro", 1)
    c.hline(14, 21, 4, "steel", 5)  # 3/4 top bezel edge
    c.vline(21, 4, 10, "kuro", 0)
    c.hline(14, 21, 11, "kuro", 0)
    # Raid Guild Analytics Screen (x=15..20, y=5..9)
    c.fill_rect(15, 5, 20, 9, "navy", 1)
    c.vline(16, 7, 9, "teal", 4)
    c.vline(17, 6, 9, "yellow", 4)
    c.vline(18, 8, 9, "teal", 5)
    c.vline(19, 5, 9, "red", 4)
    c.p(15, 5, "glass", 6)

    # Compact mechanical keyboard in front of monitors (x=9..18, y=15..16)
    c.fill_rect(9, 15, 18, 16, "kuro", 2)
    for kx in range(10, 18, 2):
        c.p(kx, 15, "coolwhite", 4)
    c.p(19, 15, "kuro", 3)  # wireless mouse

    # --- Desktop Prop 2: Executive Leather Blotter & Charter (x=23..40, y=11..17) ---
    c.fill_rect(23, 11, 40, 17, "kuro", 1)
    c.stroke_rect(23, 11, 40, 17, "kuro", 3)
    # Gold corner protectors on blotter
    for bx, by in ((23, 11), (40, 11), (23, 17), (40, 17)):
        c.p(bx, by, "yellow", 4)
    # Open parchment raid authorization scroll on blotter (x=25..36, y=12..16)
    c.fill_rect(25, 12, 30, 16, "cream", 6)
    c.fill_rect(31, 12, 36, 16, "cream", 5)
    c.vline(30, 12, 16, "cream", 3)  # center fold
    c.hline(26, 29, 13, "darkwood", 3)
    c.hline(26, 29, 15, "darkwood", 2)
    c.hline(32, 35, 13, "darkwood", 3)
    # Red wax seal on right page + golden fountain pen nib
    c.fill_rect(34, 14, 35, 15, "red", 4)
    c.p(38, 12, "yellow", 5)
    c.p(38, 13, "yellow", 4)
    c.p(38, 14, "kuro", 4)

    # --- Desktop Prop 3: Glowing Mana Crystal Paperweight (x=41..48, y=7..16) ---
    # Subtle cyan mana pool glow cast onto darkwood surface around brass ring base
    c.hline(41, 48, 15, "teal", 1)
    c.hline(42, 47, 16, "teal", 2)
    # Beveled brass & obsidian ring cradle base (x=42..47, y=14..15)
    c.hline(42, 47, 14, "yellow", 4)
    c.hline(42, 47, 15, "yellow", 2)
    c.p(43, 14, "yellow", 5)
    c.p(44, 14, "yellow", 5)
    # Pointed multi-spired faceted mana crystal cluster (tapered apex + angled side shards!)
    c.p(45, 7, "white", 6)          # sharp crystal apex tip
    c.p(44, 8, "glass", 6)
    c.p(45, 8, "teal", 5)
    c.p(44, 9, "white", 6)          # sunlit left prism facet
    c.p(45, 9, "teal", 5)
    c.p(46, 9, "teal", 3)          # shaded right prism facet
    # Left angled crystal shard (x=42..43, y=10..13)
    c.p(42, 10, "glass", 6)
    c.p(43, 11, "teal", 5)
    c.fill_rect(43, 12, 44, 13, "teal", 4)
    # Central main prism body (x=44..46, y=10..13)
    c.vline(44, 10, 13, "glass", 6)
    c.vline(45, 10, 13, "teal", 5)
    c.vline(46, 10, 13, "teal", 3)
    # Right angled crystal shard (x=47..48, y=11..13)
    c.p(48, 11, "teal", 4)
    c.p(47, 12, "pink", 4)          # dichromatic mana refraction glint
    c.p(47, 13, "teal", 2)

    # --- Desktop Prop 4: Golden Winged Trophy & Brass Nameplate (x=49..58, y=5..17) ---
    # Golden Guildmaster chalice/winged sword trophy at back-right (x=52..57, y=5..12)
    c.fill_rect(53, 11, 56, 12, "kuro", 2)
    c.hline(53, 56, 10, "yellow", 3)
    c.vline(54, 6, 10, "yellow", 5)
    c.vline(55, 6, 10, "yellow", 3)
    c.p(52, 7, "yellow", 5)
    c.p(53, 8, "yellow", 4)
    c.p(57, 7, "yellow", 4)
    c.p(56, 8, "yellow", 3)
    c.p(54, 5, "white", 6)
    # Slanted executive brass nameplate at front-right (x=49..56, y=15..17)
    c.fill_rect(49, 15, 56, 16, "yellow", 4)
    c.hline(50, 55, 15, "yellow", 5)
    c.hline(49, 56, 17, "darkwood", 1)
    c.hline(51, 54, 16, "yellow", 2)

    # --- Front Pedestals & Ornate Modesty Panel (x=4..59, y=21..30) ---
    # Deep shadow directly beneath overhanging bullnose
    c.hline(4, 59, 21, "darkwood", 0)

    # Left Drawer Pedestal (x=5..20, y=22..29)
    c.fill_rect(5, 22, 20, 29, "darkwood", 2)
    c.vline(5, 22, 29, "darkwood", 3)
    c.vline(20, 22, 29, "darkwood", 0)
    # Upper drawer + brass inlay & pull
    c.stroke_rect(7, 22, 18, 25, "yellow", 2)
    c.fill_rect(8, 23, 17, 24, "darkwood", 1)
    c.hline(11, 14, 23, "yellow", 5)
    # Lower drawer + brass inlay & pull
    c.stroke_rect(7, 26, 18, 29, "yellow", 2)
    c.fill_rect(8, 27, 17, 28, "darkwood", 1)
    c.hline(11, 14, 27, "yellow", 4)

    # Right Drawer Pedestal (x=43..58, y=22..29)
    c.fill_rect(43, 22, 58, 29, "darkwood", 2)
    c.vline(43, 22, 29, "darkwood", 3)
    c.vline(58, 22, 29, "darkwood", 0)
    # Upper drawer
    c.stroke_rect(45, 22, 56, 25, "yellow", 2)
    c.fill_rect(46, 23, 55, 24, "darkwood", 1)
    c.hline(49, 52, 23, "yellow", 5)
    # Lower drawer
    c.stroke_rect(45, 26, 56, 29, "yellow", 2)
    c.fill_rect(46, 27, 55, 28, "darkwood", 1)
    c.hline(49, 52, 27, "yellow", 4)

    # Central Kneehole & Recessed Modesty Panel with Brass Guild Crest (x=21..42, y=22..29)
    c.fill_rect(21, 22, 42, 28, "kuro", 0)
    c.fill_rect(23, 22, 40, 27, "darkwood", 1)
    c.stroke_rect(24, 22, 39, 27, "yellow", 2)
    # Golden Guild Shield Emblem on front modesty panel (cx=31..32, y=23..26)
    c.fill_rect(30, 23, 33, 25, "yellow", 4)
    c.hline(31, 32, 23, "yellow", 5)
    c.hline(31, 32, 26, "yellow", 3)
    c.p(31, 24, "teal", 4)
    c.p(32, 24, "white", 6)

    # Brass plinth corner shoes (y=29..30)
    for fx0, fx1 in ((5, 8), (17, 20), (43, 46), (55, 58)):
        c.hline(fx0, fx1, 29, "yellow", 3)
        c.p(fx0, 29, "yellow", 4)

    return c


# ==============================================================================
# 3. hg-in-mana-refiner.png (3x3 = 48x48px)
# Vertical Centrifugal Mana-Stone Refinery
# ==============================================================================
def draw_mana_refiner(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(48, 48, pal)

    # --- Grounded Floor Contact Shadow (x=4..44, y=45..47) ---
    c.fill_rect(6, 45, 42, 46, "kuro", 0)
    c.hline(5, 43, 46, "asphalt", 0)
    c.hline(8, 40, 47, "asphalt", 0)
    c.p(4, 46, "asphalt", 1)
    c.p(44, 46, "asphalt", 1)

    # --- Top Centrifugal Rotor Spindle & Brass Pressure Cap (x=17..30, y=1..6) ---
    c.hline(20, 27, 1, "yellow", 2)
    c.hline(19, 28, 2, "yellow", 5)   # 3/4 elliptical top highlight of brass rotor cap
    c.hline(18, 29, 3, "yellow", 4)
    c.hline(18, 29, 4, "yellow", 2)
    c.p(21, 2, "white", 6)
    # Steel neck collar under rotor cap
    c.fill_rect(20, 5, 27, 6, "steel", 3)
    c.vline(21, 5, 6, "steel", 5)
    c.vline(26, 5, 6, "steel", 1)

    # --- Upper 3/4 Manifold Bridge & Twin Pressure Dial Gauges (x=8..39, y=6..13) ---
    # 3/4 top deck of manifold housing (y=6..8)
    c.hline(10, 37, 6, "steel", 1)
    c.fill_rect(9, 7, 38, 8, "steel", 5)
    c.hline(10, 36, 7, "steel", 6)
    # Front face of manifold bridge (y=9..13)
    c.beveled_panel(8, 9, 39, 13, "steel", fill_idx=2, hi_idx=4, sh_idx=0)
    # Brass distribution cross-bar connecting left & right cylinders
    c.hline(11, 36, 11, "yellow", 3)
    c.hline(12, 35, 10, "yellow", 4)

    # Twin Circular Brass-Rimmed Pressure Dial Gauges!
    # Left Gauge (cx=15..16, y=8..12) & Right Gauge (cx=31..32, y=8..12)
    for gx in (13, 29):
        c.fill_rect(gx, 8, gx + 5, 12, "yellow", 3)
        c.hline(gx + 1, gx + 4, 8, "yellow", 5)
        c.p(gx, 8, "steel", 2)
        c.p(gx + 5, 8, "steel", 2)
        c.p(gx, 12, "steel", 1)
        c.p(gx + 5, 12, "steel", 1)
        # Crisp white dial face + red pressure needle
        c.fill_rect(gx + 1, 9, gx + 4, 11, "white", 6)
        c.p(gx + 2, 10, "red", 3)
        c.p(gx + 3, 9, "red", 4)
        c.p(gx + 1, 11, "steel", 3)

    # Center centrifuge tachometer core indicator (x=22..25, y=8..12)
    c.fill_rect(22, 8, 25, 12, "kuro", 0)
    c.hline(23, 24, 9, "teal", 5)
    c.hline(23, 24, 11, "pink", 4)

    # --- Side Pressure Return Pipes & Shutoff Valve (x=3..7 & x=40..44, y=15..34) ---
    # Left copper/brass pipe + crimson valve wheel
    c.hline(4, 8, 15, "orange", 4)
    c.hline(4, 8, 16, "orange", 2)
    c.vline(4, 16, 34, "orange", 4)
    c.vline(5, 16, 34, "orange", 2)
    c.vline(3, 16, 34, "orange", 1)
    # Red circular handwheel valve (x=2..6, y=23..27)
    c.fill_rect(2, 23, 6, 27, "red", 3)
    c.set_px(2, 23, TRANSPARENT)
    c.set_px(6, 23, TRANSPARENT)
    c.set_px(2, 27, TRANSPARENT)
    c.set_px(6, 27, TRANSPARENT)
    c.hline(3, 5, 23, "red", 5)
    c.p(4, 25, "yellow", 5)

    # Right high-pressure steel & brass return conduit (x=40..44, y=15..34)
    c.hline(39, 43, 15, "steel", 5)
    c.hline(39, 43, 16, "steel", 2)
    c.vline(42, 16, 34, "steel", 5)
    c.vline(43, 16, 34, "steel", 3)
    c.vline(44, 16, 34, "steel", 1)
    for ry in (19, 25, 31):
        c.hline(42, 44, ry, "yellow", 4)

    # --- Twin Glowing Essence Cylinders (y=14..33) ---
    # Left Cylinder (x=8..21): Refined Cyan/Teal Mana Essence
    # Right Cylinder (x=26..39): Volatile Pink/Magenta Raw Essence
    for y in range(15, 33):
        # Left cylinder horizontal cylindrical shading
        l_shades = [1, 2, 3, 4, 5, 5, 4, 4, 3, 3, 2, 2, 1, 0]
        for dx, s_idx in enumerate(l_shades):
            c.p(8 + dx, y, "teal", s_idx)
        # Swirling centrifugal vortex ribbon inside left cylinder
        swirl_x = 11 + int(round(2.5 * math.sin((y - 15) * 0.55)))
        c.p(swirl_x, y, "teal", 5)
        if y % 3 == 0:
            c.p(swirl_x + 1, y, "white", 6)
        # Crisp vertical glass reflection bar at x=11
        if 16 <= y <= 30:
            c.p(11, y, "white", 6 if y < 24 else 5)

        # Right cylinder horizontal cylindrical shading (pink ramp)
        r_shades = [1, 2, 3, 4, 5, 5, 4, 4, 3, 3, 2, 2, 1, 0]
        for dx, s_idx in enumerate(r_shades):
            c.p(26 + dx, y, "pink", s_idx)
        # Bubbling pink mana core + suspended mana-stone shard (y=20..26)
        swirl_rx = 32 + int(round(2.2 * math.cos((y - 15) * 0.55)))
        c.p(swirl_rx, y, "pink", 5)
        if 19 <= y <= 26 and 31 <= swirl_rx <= 35:
            c.p(33, y, "pink", 5)
        if 16 <= y <= 30:
            c.p(29, y, "white", 6 if y < 24 else 5)

    # Suspended raw crystalline mana-stone core inside right cylinder (x=32..35, y=18..21)
    c.fill_rect(32, 18, 34, 20, "pink", 5)
    c.p(33, 17, "white", 6)
    c.p(33, 19, "white", 6)
    c.p(34, 21, "pink", 4)

    # Center armored drive-shaft spine between twin cylinders (x=22..25, y=14..33)
    for y in range(14, 34):
        c.p(22, y, "steel", 1)
        c.p(23, y, "steel", 5 if y % 2 == 0 else 4)
        c.p(24, y, "steel", 3)
        c.p(25, y, "steel", 1)

    # --- Curved 3/4 Brass Pressure Rings Binding Both Cylinders (top, mid, bottom) ---
    # Each ring curves down by 1px across the middle to read unmistakably as 3/4 cylindrical!
    for ring_y in (14, 23, 31):
        for cx0 in (7, 25):
            # cx0..cx0+15 covers width 16 around each 14px cylinder
            for dx in range(16):
                x = cx0 + dx
                dip = 1 if 3 <= dx <= 12 else 0
                # Shade across ring width: dark -> bright gold -> warm brass -> shadow
                if dx in (0, 15):
                    b_idx = 1
                elif dx in (1, 2):
                    b_idx = 3
                elif 3 <= dx <= 6:
                    b_idx = 5
                elif 7 <= dx <= 10:
                    b_idx = 4
                elif 11 <= dx <= 13:
                    b_idx = 3
                else:
                    b_idx = 2
                c.p(x, ring_y + dip, "yellow", b_idx)
                c.p(x, ring_y + dip + 1, "yellow", max(1, b_idx - 2))
            # Brass bolt studs on front of pressure rings
            c.p(cx0 + 4, ring_y + 1, "white", 6)
            c.p(cx0 + 11, ring_y + 1, "yellow", 5)
        # Central coupling clamp across drive spine
        c.hline(22, 25, ring_y + 1, "yellow", 4)

    # 3/4 Elliptical glowing fluid meniscus right beneath top brass ring (y=16)
    c.hline(9, 20, 16, "teal", 5)
    c.hline(11, 15, 16, "white", 6)
    c.hline(27, 38, 16, "pink", 5)
    c.hline(29, 33, 16, "white", 6)

    # --- 3/4 Slanted Control Console Deck & Heavy Base Plinth (x=4..43, y=34..45) ---
    # 3/4 Top slanted console deck (y=34..38)
    c.hline(5, 42, 34, "steel", 5)
    c.fill_rect(4, 35, 43, 38, "steel", 3)
    c.hline(5, 42, 35, "steel", 4)
    c.vline(4, 35, 44, "steel", 2)
    c.vline(43, 35, 44, "steel", 0)

    # Left side of console deck: Refined Mana Cartridge Output Slot + Status LEDs (x=7..22)
    c.fill_rect(7, 35, 18, 37, "kuro", 1)
    c.hline(8, 15, 36, "teal", 5)   # glowing refined mana vial ready in tray
    c.p(16, 36, "yellow", 4)
    # 3 status indicator LEDs
    c.p(20, 35, "green", 5)
    c.p(22, 35, "yellow", 5)
    c.p(20, 37, "teal", 4)

    # Right side of console deck: Control Keypad + Mini Waveform Readout (x=25..40, y=35..38)
    c.fill_rect(25, 35, 31, 37, "kuro", 0)
    c.p(26, 36, "teal", 5)
    c.p(27, 35, "teal", 4)
    c.p(28, 36, "pink", 4)
    c.p(29, 36, "teal", 5)
    c.p(30, 35, "white", 6)
    # Crisp 3x2 tactile keypad + red E-stop button
    c.fill_rect(33, 35, 40, 37, "kuro", 1)
    for kx in (34, 36, 38):
        c.p(kx, 35, "coolwhite", 5)
        c.p(kx, 37, "coolwhite", 4)
    c.p(40, 36, "red", 5)  # emergency stop button

    # Front vertical armored chassis & hazard chevron vent (x=4..43, y=39..45)
    c.hline(4, 43, 39, "steel", 1)
    c.fill_rect(5, 40, 42, 44, "kuro", 2)
    c.hline(5, 42, 40, "steel", 2)
    # Brass & dark industrial hazard stripes across lower grille (x=9..38, y=41..43)
    c.stroke_rect(8, 41, 39, 43, "steel", 1)
    for hx in range(9, 39):
        is_gold = ((hx + 1) // 2) % 2 == 0
        c.p(hx, 42, "yellow" if is_gold else "kuro", 4 if is_gold else 0)
    # Heavy bolted corner anchor feet (y=44..45)
    for fx0, fx1 in ((4, 10), (37, 43)):
        c.fill_rect(fx0, 44, fx1, 45, "steel", 3)
        c.hline(fx0, fx1, 45, "steel", 1)
        c.p(fx0 + 1, 44, "steel", 6)
    c.hline(11, 36, 44, "kuro", 1)
    c.hline(11, 36, 45, "kuro", 0)

    return c


# ==============================================================================
# 4. hg-in-training-dps-dummy.png (2x3 = 32x48px)
# Reinforced Shock-Absorbing Hunter DPS Combat Dummy + 9999 LED Meter
# ==============================================================================
def draw_training_dps_dummy(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(32, 48, pal)

    # --- Elliptical Grounded Contact Shadow Under Circular Floor Pad ---
    for y in range(43, 48):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.5
            dy = (y - 44.5) / 3.0
            if dx * dx + dy * dy <= 1.0:
                c.p(x, y, "kuro" if dy < 0.55 else "asphalt", 0)

    # --- Rear Steel Telemetry Gantry Mast (x=24..26, y=11..39) ---
    for y in range(11, 40):
        c.p(24, y, "steel", 4)
        c.p(25, y, "steel", 2)
        c.p(26, y, "kuro", 1)
    # Data cable clamps on mast
    for cy_m in (16, 24, 32):
        c.hline(24, 26, cy_m, "yellow", 3)

    # --- Overhead 3/4 Digital "9999" Damage LED Meter (x=2..29, y=1..12) ---
    # 3/4 Top steel hood of LED scoreboard (x=3..28, y=1..3)
    c.hline(4, 27, 1, "steel", 1)
    c.hline(3, 28, 2, "steel", 5)
    c.hline(4, 22, 2, "steel", 6)
    c.hline(2, 29, 3, "steel", 4)
    # Critical-hit strobe beacon on top-right of hood
    c.fill_rect(25, 0, 27, 1, "red", 4)
    c.p(26, 0, "red", 5)

    # Recessed LED Meter Housing (x=2..29, y=4..11)
    c.fill_rect(2, 4, 29, 11, "steel", 1)
    c.vline(2, 4, 11, "steel", 3)
    c.vline(29, 4, 11, "kuro", 0)
    c.hline(3, 28, 11, "kuro", 1)
    # Dark matrix cavity (x=4..27, y=4..10)
    c.fill_rect(4, 4, 27, 10, "kuro", 0)

    # Four Bold Crisp "9999" Damage LED Digits (each 3x5 px at y=5..9)!
    digit_xs = [5, 9, 13, 17]
    for idx_d, dx in enumerate(digit_xs):
        # Fiery critical-hit gradient: bright yellow[5] top -> orange/red bottom
        if idx_d < 2:
            c.draw_glyph_3x5(dx, 5, "9", "yellow", top_idx=5, bot_idx=3)
            c.p(dx + 1, 5, "white", 6)
        else:
            c.draw_glyph_3x5(dx, 5, "9", "orange", top_idx=5, bot_idx=3)
            c.hline(dx, dx + 2, 5, "yellow", 5)
            c.p(dx + 2, 9, "red", 4)

    # Vertical DPS Burst Bar-Graph at right of LED screen (x=22..26, y=5..9)
    c.vline(21, 5, 9, "asphalt", 2)
    c.vline(22, 8, 9, "green", 4)
    c.vline(23, 7, 9, "teal", 5)
    c.vline(24, 6, 9, "yellow", 4)
    c.vline(25, 5, 9, "orange", 4)
    c.vline(26, 5, 9, "red", 5)
    c.p(26, 5, "white", 6)

    # Central shock-neck mounting bracket under scoreboard
    c.fill_rect(14, 12, 17, 13, "steel", 2)
    c.p(15, 12, "steel", 4)

    # --- Reinforced Armored Dummy Helmet / Sensor Head (x=11..19, y=13..18) ---
    c.hline(13, 17, 13, "steel", 5)
    c.hline(12, 18, 14, "steel", 6)   # 3/4 top dome highlight
    c.fill_rect(11, 15, 19, 17, "asphalt", 3)
    c.vline(11, 15, 17, "steel", 4)
    c.vline(19, 15, 17, "asphalt", 1)
    # Glowing impact-sensor visor slit across helmet face (y=16)
    c.hline(12, 18, 16, "kuro", 0)
    c.hline(13, 17, 16, "red", 4)
    c.p(14, 16, "yellow", 5)
    c.p(15, 16, "red", 5)
    # Armored chin & hydraulic neck piston (y=18..19)
    c.hline(12, 18, 18, "steel", 2)
    c.hline(13, 17, 19, "kuro", 1)
    c.p(14, 19, "steel", 4)

    # --- Articulated Shock-Absorbing Pauldrons / Shoulder Pads (y=20..26) ---
    # Left Pauldron (x=5..8, y=20..26)
    c.hline(6, 8, 20, "steel", 5)
    c.fill_rect(5, 21, 8, 25, "steel", 3)
    c.vline(5, 21, 24, "steel", 5)
    c.vline(8, 21, 25, "asphalt", 1)
    c.hline(5, 8, 23, "yellow", 4)    # yellow impact hazard stripe
    c.hline(6, 8, 26, "asphalt", 1)

    # Right Pauldron (x=22..25, y=20..26)
    c.hline(22, 24, 20, "steel", 4)
    c.fill_rect(22, 21, 25, 25, "steel", 2)
    c.vline(22, 21, 25, "steel", 3)
    c.vline(25, 21, 25, "kuro", 1)
    c.hline(22, 25, 23, "yellow", 3)
    c.hline(22, 24, 26, "kuro", 1)

    # --- Reinforced Armored Torso with Glowing Red/Yellow Target Rings (x=9..21, y=19..32) ---
    # 3/4 Top collar / clavicular armor bevel (y=19..20)
    c.hline(10, 20, 19, "steel", 5)
    c.hline(9, 21, 20, "steel", 4)
    c.hline(10, 15, 20, "steel", 6)

    # Cylindrical armored chest & shock-absorbing dark polymer core (x=9..21, y=21..31)
    torso_shades = [4, 4, 3, 3, 2, 2, 2, 2, 1, 1, 1, 0, 0]
    for y in range(21, 32):
        for dx, s_idx in enumerate(torso_shades):
            c.p(9 + dx, y, "asphalt", min(5, s_idx + 1))
        # Brushed steel side rib plates
        c.p(9, y, "steel", 4 if y < 27 else 3)
        c.p(21, y, "steel", 1)

    # Glowing Concentric Target Rings on Armored Chest (center cx=15, cy=25)
    for y in range(21, 30):
        for x in range(11, 20):
            dist = math.hypot(x - 15.0, y - 25.0)
            if 3.4 <= dist <= 4.4:
                c.p(x, y, "red", 5 if (x + y < 40) else 4)
            elif 2.3 <= dist < 3.4:
                c.p(x, y, "kuro", 1)
            elif 1.2 <= dist < 2.3:
                c.p(x, y, "yellow", 5 if x <= 15 else 4)
            elif dist < 1.2:
                c.p(x, y, "white", 6)
    # Battle-tested slash / impact spark notch on chest plate
    c.p(13, 23, "yellow", 5)
    c.p(17, 27, "red", 5)

    # Armored Waist Belt & Telemetry Sensor Coupler (x=10..20, y=31..33)
    c.hline(10, 20, 31, "steel", 3)
    c.hline(10, 20, 32, "steel", 1)
    c.fill_rect(14, 31, 16, 32, "yellow", 4)
    c.hline(20, 24, 31, "teal", 4)    # glowing sensor fiber link into rear mast

    # --- Heavy-Duty Coiled Shock Spring Column (x=12..18, y=33..38) ---
    for y in range(33, 39):
        if y % 2 == 1:
            # Sunlit steel coil ridge
            c.p(12, y, "steel", 3)
            c.p(13, y, "steel", 6)
            c.p(14, y, "steel", 5)
            c.p(15, y, "steel", 4)
            c.p(16, y, "steel", 3)
            c.p(17, y, "steel", 2)
            c.p(18, y, "steel", 1)
        else:
            # Deep shadow between spring coils + inner piston rod
            c.hline(12, 18, y, "kuro", 0)
            c.p(14, y, "steel", 3)
            c.p(15, y, "steel", 2)

    # --- Spring-Loaded 3/4 Circular Floor Pad (cx=15.5, cy=41, rx=12, ry=4) ---
    # 3/4 Elliptical top plate (y=37..43)
    for y in range(37, 45):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.2
            dy = (y - 40.5) / 3.6
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 > 0.76:
                    # Hazard yellow/dark outer rim segments
                    seg = (int((math.atan2(dy, dx) + math.pi) * 4.5)) % 2
                    if seg == 0:
                        c.p(x, y, "yellow", 4 if y <= 40 else 3)
                    else:
                        c.p(x, y, "asphalt", 2 if y <= 40 else 1)
                elif r2 > 0.34:
                    # Brushed steel main circular deck lit clearly from top-left in 3/4 view
                    if x < 14 and y <= 40:
                        shade = 6 if (x + y) % 5 == 0 else 5
                    elif x < 19 and y <= 41:
                        shade = 4
                    else:
                        shade = 3
                    c.p(x, y, "steel", shade)
                else:
                    # Inner recessed shock collar ring around spring base
                    c.p(x, y, "steel", 2 if x < 16 else 1)

    # Radial deck seam lines on circular steel pad for crisp 3/4 disc geometry
    c.hline(7, 11, 40, "steel", 3)
    c.hline(20, 24, 40, "steel", 2)

    # Re-stamp bottom spring collar cleanly into center of floor pad (y=38..40)
    c.hline(12, 18, 38, "steel", 5)
    c.hline(13, 17, 39, "steel", 2)

    # Thick 3D front rim of circular pad + rubber shock feet (y=42..45)
    for x in range(4, 28):
        dist_x = abs(x - 15.5)
        y_front = 44 if dist_x < 7.5 else (43 if dist_x < 10.5 else 42)
        c.p(x, y_front, "steel", 2 if x < 16 else 1)
        c.p(x, y_front + 1, "kuro", 1)
    # 4 Bolted steel floor clamps around circular pad
    for bx, by in ((6, 41), (12, 43), (19, 43), (25, 41)):
        c.p(bx, by, "steel", 6)
        c.p(bx, by + 1, "yellow", 4)

    return c


# ==============================================================================
# 5. hg-in-lounge-sofa-set.png (4x2 = 64x32px)
# VIP Raid Standby Lounge Chesterfield Sofa, Glass Coffee Table & Blue Potion Fridge
# ==============================================================================
def draw_lounge_sofa_set(pal: PaletteBank) -> PixelCanvas:
    c = PixelCanvas(64, 32, pal)

    # --- Grounded Floor Shadows for Sofa, Coffee Table & Mini-Fridge ---
    c.fill_rect(3, 22, 44, 23, "kuro", 0)
    c.fill_rect(10, 29, 38, 30, "kuro", 0)
    c.hline(9, 39, 30, "asphalt", 0)
    c.fill_rect(48, 29, 62, 30, "kuro", 0)
    c.p(62, 30, "asphalt", 0)

    # ==========================================================================
    # PART A: Black Leather Chesterfield Sofa (x=2..44, y=2..22)
    # ==========================================================================
    # 1. 3/4 Top Rolled Leather Backrest Crest (x=4..42, y=2..6)
    c.hline(5, 41, 2, "kuro", 1)
    c.hline(4, 42, 3, "kuro", 5)      # bright top-left leather sheen along rolled crest!
    c.hline(6, 26, 3, "kuro", 6)
    c.hline(4, 42, 4, "kuro", 4)
    c.hline(4, 42, 5, "kuro", 3)
    # Subtle 3-section roll creases on top crest
    for cx_s in (16, 30):
        c.p(cx_s, 3, "kuro", 3)
        c.p(cx_s, 4, "kuro", 2)

    # 2. Diamond-Tufted Front Backrest Face (x=7..39, y=6..12)
    c.fill_rect(7, 6, 39, 12, "kuro", 2)
    for y in range(6, 13):
        for x in range(7, 40):
            # Diagonal diamond quilting folds in black leather
            d1 = (x + y) % 4
            d2 = (x - y) % 4
            if d1 == 0 and d2 == 0:
                c.p(x, y, "kuro", 0)       # deep button dimple
            elif d1 == 0 or d2 == 0:
                c.p(x, y, "asphalt", 3 if y < 10 else 2)  # quilted leather crease
            elif y <= 8 and (x + y) % 3 == 0:
                c.p(x, y, "kuro", 3)       # upper leather highlight

    # Subtle antique brass button glints inside deep tufts
    for bx in range(10, 39, 4):
        c.p(bx, 8, "kuro", 0)
        c.p(bx, 7, "kuro", 4)
        c.p(bx + 2, 10, "kuro", 0)

    # 3. 3/4 Seat Cushions (3 plush black leather cushions: x=7..17, 18..28, 29..39, y=13..18)
    for c_idx, (sx0, sx1) in enumerate(((7, 17), (18, 28), (29, 39))):
        # Visible 3/4 top seat plane (y=13..16)
        c.fill_rect(sx0, 13, sx1, 16, "asphalt", 2)
        c.hline(sx0 + 1, sx1 - 1, 13, "kuro", 1)  # shadow tucked against backrest
        c.hline(sx0 + 1, sx1 - 1, 14, "kuro", 3)
        c.hline(sx0 + 1, sx1 - 2, 15, "kuro", 4 if c_idx < 2 else 3)
        # Rounded front leather piping of seat cushion (y=17..18)
        c.hline(sx0, sx1, 17, "kuro", 5 if c_idx == 0 else 4)
        c.hline(sx0, sx1, 18, "kuro", 2)
        # Cushion seam shadow between cushions (NO white gaps!)
        if c_idx < 2:
            c.vline(sx1, 13, 18, "kuro", 0)

    # Crimson & Gold Guild Velvet Throw Pillow on left corner (x=8..13, y=8..14)
    c.fill_rect(8, 9, 13, 14, "red", 2)
    c.fill_rect(8, 9, 12, 13, "red", 3)
    c.hline(9, 12, 9, "red", 4)
    c.p(9, 10, "red", 5)
    c.p(8, 9, "yellow", 4)            # gold corner tassel
    c.p(13, 9, "yellow", 4)
    c.p(10, 11, "yellow", 5)          # embroidered guild pip

    # 4. Rolled Scroll Armrests with Brass Nailhead Studs (x=2..6 & x=40..44, y=5..20)
    # Left scroll armrest
    c.hline(3, 6, 5, "kuro", 1)
    c.fill_rect(2, 6, 6, 13, "kuro", 4)
    c.vline(2, 7, 19, "kuro", 1)
    c.vline(3, 6, 13, "kuro", 5)      # 3/4 top-left cylinder highlight on arm roll
    c.vline(6, 6, 14, "kuro", 2)
    # Front scroll face of left armrest with brass nailhead ring (y=13..19)
    c.fill_rect(3, 14, 6, 19, "kuro", 2)
    c.p(4, 14, "yellow", 4)
    c.p(5, 14, "yellow", 3)
    c.p(3, 16, "yellow", 4)
    c.p(6, 16, "yellow", 3)
    c.p(4, 18, "yellow", 3)

    # Right scroll armrest
    c.hline(40, 43, 5, "kuro", 1)
    c.fill_rect(40, 6, 44, 13, "kuro", 3)
    c.vline(40, 6, 14, "kuro", 4)
    c.vline(44, 7, 19, "kuro", 0)
    c.fill_rect(40, 14, 43, 19, "kuro", 1)
    c.p(41, 14, "yellow", 4)
    c.p(42, 14, "yellow", 3)
    c.p(40, 16, "yellow", 3)
    c.p(43, 16, "yellow", 2)
    c.p(41, 18, "yellow", 3)

    # 5. Lower Leather Apron, Brass Nailhead Trim & Darkwood Bun Feet (y=19..22)
    c.fill_rect(3, 19, 43, 20, "kuro", 1)
    for nx in range(5, 42, 3):
        c.p(nx, 19, "yellow", 3)
    # Carved darkwood bun feet at left, center, right
    for fx in (4, 22, 41):
        c.fill_rect(fx, 21, fx + 2, 22, "darkwood", 3)
        c.p(fx, 21, "darkwood", 4)

    # ==========================================================================
    # PART B: 3/4 Tempered Glass Coffee Table in Front (x=10..37, y=18..29)
    # ==========================================================================
    # 3/4 Tempered Glass Top Frame (x=10..37, y=19..25)
    c.stroke_rect(10, 19, 37, 25, "steel", 4)
    c.hline(11, 36, 19, "steel", 5)
    c.hline(10, 37, 25, "steel", 2)
    # Brass corner accents on coffee table frame
    for gx_c, gy_c in ((10, 19), (37, 19), (10, 25), (37, 25)):
        c.p(gx_c, gy_c, "yellow", 4)

    # Tinted translucent-reading blue-teal glass plane (x=11..36, y=20..24)
    c.fill_rect(11, 20, 36, 24, "glass", 2)
    c.hline(12, 35, 22, "glass", 3)   # subtle lower shelf visible through glass
    # Crisp diagonal glass reflection streaks
    for s_off in range(4):
        c.p(13 + s_off, 20 + min(3, s_off), "glass", 5)
        c.p(14 + s_off, 20 + min(3, s_off), "glass", 6)
        c.p(29 + s_off, 20 + min(3, s_off), "glass", 5)

    # Props on Glass Coffee Table:
    # 1) Tactical raid briefing tablet on left (x=13..18, y=20..23)
    c.fill_rect(13, 20, 18, 23, "kuro", 1)
    c.fill_rect(14, 21, 17, 22, "teal", 4)
    c.p(15, 21, "white", 6)
    # 2) Espresso cup on white saucer (x=20..22, y=21..23)
    c.hline(20, 22, 23, "white", 4)
    c.fill_rect(20, 21, 21, 22, "white", 6)
    c.p(21, 21, "darkwood", 2)
    # 3) Chilled potion flight tray on right (x=25..34, y=18..23)
    c.fill_rect(25, 22, 34, 23, "steel", 3)
    # Two glowing blue mana vials + one crimson stamina elixir standing up!
    for vx, vramp in ((26, "teal"), (29, "glass"), (32, "red")):
        c.p(vx, 18, "yellow", 4)      # cork stopper
        c.p(vx, 19, "white", 6)       # bottle neck glint
        c.fill_rect(vx, 20, vx + 1, 22, vramp, 5 if vramp != "red" else 4)
        c.p(vx + 1, 21, vramp, 3)

    # Coffee Table 3/4 Steel & Darkwood Legs + Lower Stretcher Shelf (y=26..29)
    c.fill_rect(11, 26, 12, 29, "steel", 3)
    c.vline(11, 26, 29, "steel", 5)
    c.fill_rect(35, 26, 36, 29, "steel", 2)
    c.vline(36, 26, 29, "kuro", 1)
    # Darkwood lower magazine shelf between legs (x=13..34, y=27..28)
    c.hline(13, 34, 27, "darkwood", 4)
    c.hline(13, 34, 28, "darkwood", 2)
    c.hline(16, 21, 27, "cream", 5)   # guild magazine resting on lower shelf

    # ==========================================================================
    # PART C: Illuminated Blue Potion Mini-Fridge (x=47..61, y=4..29)
    # ==========================================================================
    # 1. 3/4 Top Casing Plane (x=47..61, y=4..8)
    c.hline(48, 60, 4, "kuro", 1)
    c.fill_rect(47, 5, 61, 8, "kuro", 3)
    c.hline(48, 60, 5, "steel", 5)
    c.hline(48, 59, 6, "kuro", 4)
    c.vline(47, 5, 29, "kuro", 1)
    c.vline(61, 5, 29, "kuro", 0)
    # Spare potion flasks on top tray of mini-fridge (x=50..57, y=2..6)
    c.hline(49, 58, 7, "steel", 2)
    c.p(51, 2, "yellow", 4)
    c.fill_rect(51, 3, 52, 6, "teal", 4)
    c.p(51, 4, "white", 6)
    c.p(55, 3, "yellow", 4)
    c.fill_rect(55, 4, 56, 6, "blue", 5)
    c.p(55, 4, "white", 6)

    # 2. Front Digital Thermostat Header Bar (x=48..60, y=9..10)
    c.fill_rect(48, 9, 60, 10, "kuro", 1)
    c.hline(48, 60, 9, "steel", 4)
    # Glowing "-2C" cyan digital temperature indicator
    c.hline(53, 56, 10, "teal", 5)
    c.p(50, 10, "green", 5)

    # 3. Illuminated Glass Door & Chilled Blue Potion Interior (x=48..60, y=11..26)
    c.stroke_rect(48, 11, 60, 26, "steel", 3)
    # Glowing chilled blue/teal LED chamber (x=49..58, y=12..25)
    c.fill_rect(49, 12, 58, 25, "glass", 2)
    c.hline(49, 58, 12, "teal", 5)    # bright top interior LED strip!
    c.hline(49, 58, 13, "glass", 4)

    # Wire rack shelf 1 (y=18) & shelf 2 (y=24)
    c.hline(49, 58, 18, "steel", 5)
    c.hline(49, 58, 24, "steel", 4)

    # Top Shelf Chilled Potions (y=14..17): 3 crisp glowing blue/teal bottles
    for bx, bramp in ((50, "teal"), (53, "glass"), (56, "blue")):
        c.p(bx, 14, "white", 6)
        c.fill_rect(bx, 15, bx + 1, 17, bramp, 5)
        c.p(bx + 1, 16, bramp, 3)

    # Bottom Shelf Chilled Elixirs (y=20..23): 2 cyan mana canisters + 1 pink elixir
    for bx, bramp in ((50, "glass"), (53, "teal"), (56, "pink")):
        c.p(bx, 20, "white", 6)
        c.fill_rect(bx, 21, bx + 1, 23, bramp, 5 if bramp != "pink" else 4)
        c.p(bx + 1, 22, bramp, 3)

    # Crisp diagonal glass door reflection pixels over interior
    c.p(50, 13, "white", 6)
    c.p(51, 14, "glass", 6)
    c.p(52, 15, "glass", 6)
    c.p(55, 20, "glass", 6)
    c.p(56, 21, "white", 5)

    # Vertical brushed chrome door handle on right stile (x=59..60, y=14..22)
    c.vline(59, 14, 22, "steel", 6)
    c.vline(60, 14, 22, "steel", 3)

    # 4. Lower Compressor Grille & Status LED (x=48..60, y=27..29)
    c.fill_rect(48, 27, 60, 29, "kuro", 1)
    c.hline(49, 57, 28, "kuro", 0)
    c.p(59, 28, "teal", 5)

    return c


# ==============================================================================
# Batch Entry Point
# ==============================================================================
SPRITE_BUILDERS = [
    ("hg-in-quest-board.png", draw_quest_board),
    ("hg-in-guildmaster-desk.png", draw_guildmaster_desk),
    ("hg-in-mana-refiner.png", draw_mana_refiner),
    ("hg-in-training-dps-dummy.png", draw_training_dps_dummy),
    ("hg-in-lounge-sofa-set.png", draw_lounge_sofa_set),
]


def generate_all(out_dir: Path, palette_path: Path = DEFAULT_PALETTE) -> list[Path]:
    pal = PaletteBank(palette_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for filename, builder in SPRITE_BUILDERS:
        canvas = builder(pal)
        dest = out_dir / filename
        canvas.save(dest)
        written.append(dest)
        print(f"Wrote {dest} ({canvas.w}x{canvas.h})")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate G19 Hunter-Gate Interiors B sprites")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    args = parser.parse_args()
    generate_all(args.out_dir, args.palette)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
