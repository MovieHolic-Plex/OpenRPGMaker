#!/usr/bin/env python3
"""Wild-Frontier Wave 2 — Batch 2: Shrine Trial Puzzles, Switches, Lasers & Guardian Scout (14 Hero Props).

Crafts 14 distinct BoTW-inspired 3/4 oblique top-down Shrine Trial puzzle, switch, laser, Magnesis,
trap, updraft turbine, mirror pedestal, and Guardian Scout props using genuine `object-gen-v2`
Carbon 4 Medium pixel craft locked 100% to `palettes/fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255):

  1. `shrine-terminal-console.png`      (32x32, 2x2)
  2. `shrine-crystal-switch-amber.png`  (16x32, 1x2)
  3. `shrine-crystal-switch-cyan.png`   (16x32, 1x2)
  4. `shrine-laser-emitter.png`         (32x32, 2x2)
  5. `shrine-laser-beam-h.png`          (32x16, 2x1)
  6. `shrine-laser-beam-v.png`          (32x32, 2x2)
  7. `shrine-boulder-dispenser.png`     (32x32, 2x2)
  8. `shrine-metal-cube-block.png`      (32x32, 2x2)
  9. `shrine-stone-orb-large.png`       (32x32, 2x2)
 10. `shrine-floor-spike-up.png`        (16x16, 1x1)
 11. `shrine-floor-spike-down.png`      (16x16, 1x1)
 12. `shrine-fan-turbine.png`           (32x32, 2x2)
 13. `shrine-mirror-pedestal.png`       (16x32, 1x2)
 14. `shrine-guardian-scout-statue.png` (32x32, 2x2)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
OUT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "props" / "shrine-interior"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w2_vqa/w2_b2_shrine_puzzles_4x.png"
)

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def load_ramps(palette_path: Path = PALETTE_PATH) -> Ramps:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))["ramps"]
    out: Ramps = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        out[name] = cols
    return out


class PixCanvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int, ramps: Ramps) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self._px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        return self.R[ramp][idx]

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            self._px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return CLEAR

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self._px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self._px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self._px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self._px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def ascii_stamp(self, x0: int, y0: int, rows: list[str], cmap: dict[str, RGBA]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                col = cmap.get(ch)
                if col is not None and col[3] != 0:
                    self.put(x0 + dx, y0 + dy, col)


# ===========================================================================
# 1. shrine-terminal-console.png (32x32, 2x2)
# ===========================================================================
def build_shrine_terminal_console(R: Ramps) -> Image.Image:
    """32x32 Sheikah slate pedestal console with 6px 3/4 oblique top cap deck and recessed cyan eye-drop monitor."""
    cv = PixCanvas(32, 32, R)
    c = cv.c

    k0, k1, k2, k3 = c("kuro", 0), c("kuro", 1), c("kuro", 2), c("kuro", 3)
    ink0 = c("ink", 0)
    tm2, tm3 = c("tarmac", 2), c("tarmac", 3)
    st3, st4, st5 = c("steel", 3), c("steel", 4), c("steel", 5)
    br0, br1, br2, br3, br4 = c("yellow", 0), c("straw", 1), c("straw", 2), c("straw", 3), c("straw", 4)
    au3, au4 = c("yellow", 3), c("yellow", 4)

    # Glowing Sheikah cyan ramp
    cy0 = c("glass", 0)
    cy1 = c("teal", 1)
    cy2 = c("teal", 2)
    cy3 = c("teal", 3)
    cy4 = c("teal", 4)
    cy5 = c("glass", 5)
    cy6 = c("glass", 6)
    cw5 = c("coolwhite", 5)

    # 1. Grounded SE Plinth Drop Shadow (x=5..29, y=26..30)
    cv.rect(6, 30, 28, 30, ink0)
    cv.rect(5, 29, 29, 29, k0)
    cv.rect(27, 26, 29, 28, ink0)
    cv.vline(28, 26, 28, k0)

    # 2. Stepped 3/4 Ancient Obsidian & Bronze Plinth Base (x=4..27, y=25..28)
    cv.rect(4, 25, 27, 28, k0)
    cv.hline(5, 26, 25, st3)         # plinth step top bevel
    cv.hline(5, 16, 25, st4)         # sunlit NW step lip
    cv.rect(5, 26, 16, 27, k2)
    cv.rect(17, 26, 26, 27, k1)
    # Bronze corner shoes & central glowing cyan ground conduit
    cv.rect(5, 26, 7, 27, br3)
    cv.put(5, 26, au3)
    cv.rect(24, 26, 26, 27, br1)
    cv.put(24, 26, br2)
    cv.rect(14, 26, 17, 27, cy1)
    cv.hline(15, 16, 26, cy4)
    cv.hline(15, 16, 27, cy3)

    # 3. Main Vertical Console Pedestal Column (parallel horizontal top/front edges, vertical L/R walls x=6..25, y=2..25)
    cv.rect(6, 2, 25, 25, k0)

    # --- DEEP 6px 3/4 OBLIQUE TOP CAP DECK (y=3..8, x=7..24: parallel horizontal top-back y=3 & front lip y=8!) ---
    cv.rect(7, 3, 24, 8, tm3)
    cv.hline(7, 24, 3, st4)          # parallel horizontal top-back stone edge
    cv.hline(7, 16, 3, st5)          # sunlit NW top-back highlight
    cv.vline(7, 4, 7, st4)           # sunlit left top bevel
    cv.vline(24, 4, 7, k2)           # shaded right top bevel
    cv.rect(8, 4, 23, 7, k3)         # carved dark-slate 3/4 oblique top deck interior

    # 4 Antique-Bronze Corner Brackets & Gold Rivets on the 6px 3/4 Top Deck
    cv.rect(7, 3, 9, 4, br4)
    cv.put(8, 4, au4)
    cv.rect(22, 3, 24, 4, br3)
    cv.put(23, 4, au3)
    cv.rect(7, 7, 9, 7, br3)
    cv.put(8, 7, au4)
    cv.rect(22, 7, 24, 7, br2)
    cv.put(23, 7, au3)

    # Recessed Horizontal Sheikah Slate Dock Slot on 3/4 Top Cap Deck (x=11..20, y=5..6)
    cv.hline(11, 20, 5, k0)          # dark recessed slate dock slot
    cv.hline(11, 20, 6, br2)         # sunlit bronze front slot rim
    cv.hline(14, 17, 5, cy3)         # subtle cyan Slate dock alignment glow
    cv.hline(15, 16, 5, cy5)

    # Crisp Bevelled Horizontal Front Lip (y=8) + 1px Overhang Shadow Trench (y=9)
    cv.hline(7, 24, 8, st4)
    cv.hline(10, 21, 8, br4)
    cv.hline(17, 21, 8, br3)
    cv.hline(7, 9, 8, au4)           # gleaming NW bronze corner lip
    cv.hline(22, 24, 8, br2)         # SE bronze corner lip
    cv.hline(7, 24, 9, k0)           # crisp under-lip overhang shadow!

    # --- ANGLED GLOWING CYAN SHEIKAH EYE-DROP MONITOR RECESSED BELOW THE LIP (y=10..17, x=7..24) ---
    # Vertical Bronze Corner Pilasters (x=7..8 and x=23..24, y=10..24)
    cv.rect(7, 10, 8, 24, br3)
    cv.vline(7, 10, 24, br4)
    cv.rect(23, 10, 24, 24, br1)
    cv.vline(24, 10, 24, br0)

    # Recessed Bevelled Bronze Monitor Housing (x=9..22, y=10..17)
    cv.hline(9, 22, 10, br0)         # shaded upper inner recess bevel under front lip
    cv.hline(10, 21, 10, k0)
    cv.rect(9, 11, 22, 16, cy0)      # deep dark-glass Sheikah monitor cavity
    cv.vline(9, 11, 16, k0)          # inner W recess shadow
    cv.vline(22, 11, 16, cy1)        # inner E glass catchlight
    cv.hline(9, 22, 17, br3)         # sunlit lower inner monitor sill
    cv.hline(13, 18, 17, cy4)        # cyan screen bounce glow on lower sill

    # Glowing Cyan Sheikah Eye-Drop Emblem on the Recessed Angled Monitor (x=10..21, y=11..16)
    screen_rows = [
        "..1.3443.1..",  # y=11 iconic 3 upper Sheikah eyelashes
        ".2456556542.",  # y=12 upper almond lid arc
        "25606WW60652",  # y=13 radiant white-cyan iris core!
        ".2456666542.",  # y=14 lower almond lid arc
        "....2562....",  # y=15 Sheikah teardrop upper drop
        ".....36.....",  # y=16 iconic Sheikah teardrop tip!
    ]
    cv.ascii_stamp(
        10,
        11,
        screen_rows,
        {
            ".": CLEAR,
            "0": cy0,
            "1": cy1,
            "2": cy2,
            "3": cy3,
            "4": cy4,
            "5": cy5,
            "6": cy6,
            "W": cw5,
        },
    )

    # --- LOWER FRONT CONSOLE COLUMN SKIRT (y=18..24, x=7..24) ---
    cv.hline(7, 24, 18, br2)         # horizontal bronze waist molding
    cv.hline(7, 15, 18, br3)
    cv.put(7, 18, br4)
    cv.hline(7, 24, 24, br1)

    # Recessed Carved Dark-Obsidian Lower Panel (x=9..22, y=19..23)
    cv.rect(9, 19, 15, 23, k2)
    cv.rect(16, 19, 22, 23, k1)
    skirt_rows = [
        ".....2442.....",  # y=19 vertical energy feed from monitor
        "..2342442432..",  # y=20 Sheikah square-knot circuit crossbar
        ".242.4WW4.242.",  # y=21 glowing central power node
        "..2342442432..",  # y=22 lower circuit crossbar
        "12...1331...21",  # y=23 feed into plinth base conduit
    ]
    cv.ascii_stamp(
        9,
        19,
        skirt_rows,
        {
            ".": CLEAR,
            "1": cy1,
            "2": cy2,
            "3": cy3,
            "4": cy4,
            "W": cw5,
        },
    )
    cv.hline(14, 17, 24, cy2)
    cv.hline(15, 16, 24, cy3)

    return cv.im


# ===========================================================================
# 2 & 3. shrine-crystal-switch-amber.png & shrine-crystal-switch-cyan.png (16x32, 1x2)
# ===========================================================================
def _build_shrine_crystal_switch(R: Ramps, *, mode: str) -> Image.Image:
    """Shared pixel-aligned 16x32 faceted glowing crystal switch on dark-bronze Sheikah plinth."""
    cv = PixCanvas(16, 32, R)
    c = cv.c

    k0, k1, k2, k3 = c("kuro", 0), c("kuro", 1), c("kuro", 2), c("kuro", 3)
    ink0 = c("ink", 0)
    st3 = c("steel", 3)
    br0 = c("yellow", 0)   # #4a3020 deep dark bronze shadow
    br1 = c("straw", 1)    # #5f5230 dark antique bronze
    br2 = c("straw", 2)    # #857644 mid Sheikah bronze
    br3 = c("straw", 3)    # #aa9c5c lit bronze
    br4 = c("straw", 4)    # #cabe7c bronze highlight
    au3 = c("yellow", 3)   # #d4ac38 warm gold accent

    if mode == "amber":
        g_out = c("red", 0)       # #3a1030 deep ember crystal contour
        g_dk = c("orange", 1)     # #783420 dark burnt-amber SE facet
        g_sh = c("orange", 2)     # #a85420 shaded amber facet
        g_md = c("orange", 3)     # #d07a2c rich glowing orange body
        g_lt = c("orange", 4)     # #e8a448 bright sunlit amber facet
        g_hi = c("orange", 5)     # #f6cc7c luminous golden-amber ridge
        g_cr = c("yellow", 5)     # #f8eca0 radiant lemon-gold inner core
        g_sp = c("cream", 6)      # #faf3dc pinpoint diamond specular!
        b_glow = c("orange", 2)
    else:
        g_out = c("teal", 0)      # #0c2a34 deep abyssal teal crystal contour
        g_dk = c("glass", 2)      # #224868 dark sapphire-cyan SE facet
        g_sh = c("glass", 3)      # #346a86 shaded cerulean crystal facet
        g_md = c("teal", 3)       # #3c9888 vibrant glowing Sheikah cyan body
        g_lt = c("teal", 4)       # #6cbca0 bright phosphorescent aqua facet
        g_hi = c("glass", 5)      # #86b8c8 luminous sky-cyan ridge
        g_cr = c("glass", 6)      # #c4e0e4 radiant ice-cyan inner core
        g_sp = c("coolwhite", 5)  # #eef2f2 pinpoint white-cyan specular!
        b_glow = c("teal", 2)

    # 1. Grounded SE Drop Shadow (y=27..30, x=2..14)
    cv.hline(4, 13, 30, ink0)
    cv.hline(3, 14, 29, k0)
    cv.hline(2, 14, 28, k0)

    # 2. Dark-Bronze & Obsidian 3/4 Sheikah Plinth Base (y=16..28, x=2..13)
    # 3/4 Elliptical Cradle Collar at top of plinth (y=16..20, 5px elliptical cap!)
    plinth_rows = [
        "..##########..",  # y=16 back rim of 3/4 bronze cradle bowl
        ".#B320000110#.",  # y=17 concave socket cradle holding crystal base
        ".#43gMMLLd10#.",  # y=18 warm/cool crystal bounce light on bronze rim!
        "..#B3322110#..",  # y=19 front lip of elliptical bronze collar
        "..#01100110#..",  # y=20 overhang shadow under collar
        "..#32kMLk10#..",  # y=21 fluted dark-bronze & obsidian pedestal shaft
        "..#32kMLk10#..",  # y=22 central vertical glowing status conduit (M,L)
        "..#32kmdk10#..",  # y=23
        "..#321gg110#..",  # y=24
        ".#B322111100#.",  # y=25 stepped 3/4 bronze plinth foot top bevel
        ".#4332211100#.",  # y=26 stepped plinth riser
        ".#1221100000#.",  # y=27 plinth base
        "..##########..",  # y=28 grounded contour
    ]
    cv.ascii_stamp(
        1,
        16,
        plinth_rows,
        {
            ".": CLEAR,
            "#": k0,
            "0": br0,
            "1": br1,
            "2": br2,
            "3": br3,
            "4": au3,
            "B": br4,
            "k": k2,
            "g": b_glow,
            "d": g_dk,
            "m": g_md,
            "M": g_lt,
            "L": g_cr,
        },
    )

    # 3. Large Faceted Octahedral Prism Crystal Switch (y=2..18, x=3..12 -> 10x17 crystal!)
    # Sculpted with 4 distinct 3D crystal planes (NW bright, NE mid-lit, SW warm mid, SE deep shade)
    # plus central vertical refractive ridge and inner glowing core!
    crystal_rows = [
        "....oo....",  # y=2  sharp crystal apex
        "...oSHo...",  # y=3
        "..oSHLmo..",  # y=4  upper pyramidal crown facets
        ".oSHHCLmo.",  # y=5
        ".oHLLCCmdo",  # y=6  shoulder ridge
        "oSHLCCMMdo",  # y=7  broad central prism facets + glowing diamond core
        "oHLLSWCMdo",  # y=8  brilliant inner core (S,W,C)
        "oHLCCWCMdo",  # y=9
        "oHLLCCMMdo",  # y=10
        "oMLLCMmsdo",  # y=11
        "oMMLMMmsdo",  # y=12 lower prism facets
        ".oMLMmsdo.",  # y=13 tapering lower octahedral cone
        ".oMMmsddo.",  # y=14
        "..oMmsdo..",  # y=15
        "..ommsdo..",  # y=16 plunged into bronze socket cradle
        "...omdo...",  # y=17
    ]
    cv.ascii_stamp(
        3,
        2,
        crystal_rows,
        {
            ".": CLEAR,
            "o": g_out,
            "d": g_dk,
            "s": g_sh,
            "m": g_md,
            "M": g_lt,
            "L": g_hi,
            "C": g_cr,
            "H": g_cr,
            "S": g_sp,
            "W": g_sp,
        },
    )

    # 4. Four Sculpted Dark-Bronze Claw Prongs gripping the lower crystal facets (y=13..18)
    # Front-left claw (x=3..4) & Front-right claw (x=11..12)
    for py, col_l, col_r in ((14, br4, br2), (15, br3, br1), (16, br3, br1), (17, br2, br0)):
        cv.put(3, py, col_l)
        cv.put(12, py, col_r)
    cv.put(4, 16, au3)
    cv.put(11, 16, br2)

    # Subtle binary-alpha energy resonance motes on activated cyan state (or warm ember pips on amber)
    if mode == "cyan":
        cv.put(2, 5, g_lt)
        cv.put(13, 4, g_cr)
        cv.put(2, 11, g_md)
        cv.put(13, 10, g_lt)
    else:
        cv.put(3, 4, g_hi)

    return cv.im


def build_shrine_crystal_switch_amber(R: Ramps) -> Image.Image:
    """16x32 Faceted glowing orange-amber crystal switch mounted on dark bronze Sheikah plinth."""
    return _build_shrine_crystal_switch(R, mode="amber")


def build_shrine_crystal_switch_cyan(R: Ramps) -> Image.Image:
    """16x32 Activated glowing cyan-blue state of the crystal switch."""
    return _build_shrine_crystal_switch(R, mode="cyan")


# ===========================================================================
# 4. shrine-laser-emitter.png (32x32, 2x2)
# ===========================================================================
def build_shrine_laser_emitter(R: Ramps) -> Image.Image:
    """32x32 Heavy faceted Sheikah dark-metal turret block with 6px 3/4 top deck, bronze rivets, and 16px-grid-locked H/V laser exits."""
    cv = PixCanvas(32, 32, R)
    c = cv.c

    k0, k1, k2, k3 = c("kuro", 0), c("kuro", 1), c("kuro", 2), c("kuro", 3)
    ink0 = c("ink", 0)
    st2, st3, st4, st5 = c("steel", 2), c("steel", 3), c("steel", 4), c("steel", 5)
    br0, br1, br2, br3, br4 = c("yellow", 0), c("straw", 1), c("straw", 2), c("straw", 3), c("straw", 4)
    au3, au4 = c("yellow", 3), c("yellow", 4)

    # Crimson-Amber Laser Emitter Lens & Plasma Ramp
    r0, r1, r2, r3, r4 = c("red", 0), c("red", 1), c("red", 2), c("red", 3), c("red", 4)
    or3, or4, or5 = c("orange", 3), c("orange", 4), c("orange", 5)
    yl5 = c("yellow", 5)
    cw = c("cream", 6)

    # 1. Grounded SE Drop Shadow (flanking the x=11..20 bottom laser exit port!)
    cv.hline(4, 10, 30, k0)
    cv.hline(5, 10, 31, ink0)
    cv.hline(21, 29, 30, k0)
    cv.hline(21, 28, 31, ink0)
    cv.rect(29, 28, 30, 29, ink0)
    cv.vline(29, 14, 19, ink0)

    # 2. Class A Heavy Faceted Dark-Metal Turret Silhouette (x=3..28, y=6..29, dead-center cx=15.5!)
    cv.rect(3, 6, 28, 29, k0)

    # --- CRISP 6px 3/4 TOP DECK WITH BRONZE RIVETS (y=7..12, x=4..27 -> 6px oblique top plane!) ---
    cv.rect(4, 7, 27, 12, k3)
    cv.hline(4, 27, 7, st4)           # parallel horizontal sunlit top-back edge
    cv.hline(4, 16, 7, st5)
    cv.vline(4, 8, 11, st4)           # sunlit left top bevel
    cv.vline(27, 8, 11, k2)           # shaded right top bevel

    # 4 Sculpted Bronze Corner Armor Plates + Gleaming Gold/Bronze Rivets on 6px Top Deck
    cv.rect(4, 7, 7, 8, br3)
    cv.put(5, 8, au4)                 # NW bronze rivet
    cv.rect(24, 7, 27, 8, br2)
    cv.put(26, 8, au3)                # NE bronze rivet
    cv.rect(4, 10, 7, 11, br3)
    cv.put(5, 10, au4)                # SW bronze rivet
    cv.rect(24, 10, 27, 11, br1)
    cv.put(26, 10, au3)               # SE bronze rivet

    # Recessed Top Dark-Gunmetal Reactor Heat Grate (x=9..22, y=8..10)
    cv.rect(9, 8, 22, 10, k1)
    cv.hline(9, 22, 8, k0)
    for vx in (11, 13, 15, 16, 18, 20):
        cv.put(vx, 9, st2 if vx < 16 else k2)
        cv.put(vx, 10, k2 if vx < 16 else k0)
    for gx, gcol in ((14, or3), (15, r4), (16, r4), (17, or3), (12, r2), (19, r2)):
        cv.put(gx, 9, gcol)

    # Crisp 1px Front Knuckle Ridge (y=12) + 1px Overhang Shadow Trench (y=13)
    cv.hline(4, 27, 12, st4)
    cv.hline(8, 18, 12, st5)
    cv.hline(4, 7, 12, br4)
    cv.hline(24, 27, 12, br2)
    cv.hline(4, 27, 13, k0)

    # --- FRONT VERTICAL TURRET ARMOR (y=14..28, x=4..27) ---
    cv.rect(4, 14, 15, 28, k2)
    cv.rect(16, 14, 27, 28, k1)
    cv.rect(4, 14, 7, 28, st2)
    cv.vline(4, 14, 28, st3)
    cv.rect(24, 14, 27, 28, k1)

    # Bronze front armor straps & corner rivets
    cv.hline(4, 8, 15, br3)
    cv.put(5, 15, au4)
    cv.hline(23, 27, 15, br2)
    cv.put(26, 15, au3)
    cv.hline(4, 10, 28, br2)
    cv.hline(4, 7, 28, br3)
    cv.put(5, 27, au3)
    cv.hline(21, 27, 28, br1)
    cv.put(26, 27, br2)

    # --- FLUSH BRONZE LEFT & RIGHT HORIZONTAL BEAM EXIT BARRELS (y=20..27, core y=23..24 = 16 + 7..8!) ---
    # Aligns pixel-for-pixel with `shrine-laser-beam-h.png` (32x16) placed at dy=+16 on 16px tile grid
    # while reading as clean sculpted bronze side-aperture ports when idle!
    cv.rect(1, 20, 2, 27, k0)
    cv.rect(29, 20, 30, 27, k0)
    # Left bronze barrel collar (x=0..2, y=21..26)
    cv.hline(1, 2, 21, br4)
    cv.rect(1, 22, 2, 25, br3)
    cv.hline(1, 2, 26, br2)
    cv.put(0, 21, k0)
    cv.put(0, 22, r3)
    cv.put(0, 23, or5)
    cv.put(0, 24, or4)
    cv.put(0, 25, r3)
    cv.put(0, 26, k0)
    cv.put(1, 23, r3)
    cv.put(1, 24, r2)

    # Right bronze barrel collar (x=29..31, y=21..26)
    cv.hline(29, 30, 21, br3)
    cv.rect(29, 22, 30, 25, br2)
    cv.hline(29, 30, 26, br1)
    cv.put(31, 21, r3)
    cv.put(31, 22, or5)
    cv.put(31, 23, cw)
    cv.put(31, 24, yl5)
    cv.put(31, 25, or4)
    cv.put(31, 26, r3)
    cv.put(30, 23, or4)
    cv.put(30, 24, r4)

    # Cheek targeting energy slits flanking the central lens at y=22..24
    for cx_s, col_hi, col_lo in ((7, or4, r3), (8, or3, r2), (23, or3, r2), (24, r3, r2)):
        cv.put(cx_s, 23, col_hi)
        cv.put(cx_s, 24, col_lo)

    # --- UNBROKEN DEAD-CENTER RECESSED CRIMSON/AMBER LASER LENS (cx=15.5, cy=21.5, r=6.1 -> x=9..22, y=15..27) ---
    cx_l, cy_l = 15.5, 21.5
    for y in range(15, 28):
        for x in range(9, 23):
            dx = x - cx_l
            dy = y - cy_l
            r = math.hypot(dx, dy)
            if r > 6.1:
                continue
            if r >= 4.9:
                # Complete round antique-bronze turret lens bezel
                if dx + dy < -2.0:
                    col = br4
                elif dx + dy < 2.2:
                    col = br3 if dx < 0 else br2
                else:
                    col = br0
            elif r >= 3.8:
                # Deep recessed obsidian barrel shadow ring
                col = k0 if (dx + dy < 1.2) else r0
            elif r >= 2.8:
                # Outer crimson plasma ring
                col = r3 if (dx + dy > -1.0) else r2
            elif r >= 1.8:
                # Intense glowing vermilion-amber focusing ring
                col = or4 if (dx + dy < 0.5) else r4
            elif r >= 0.95:
                # Hot golden-amber inner laser corona
                col = yl5 if (dx <= 0 and dy <= 0) else or5
            else:
                # Pinpoint white-hot 2x2 Guardian laser core at x=15..16, y=21..22!
                col = cw
            cv.put(x, y, col)

    # 4 Bronze Focusing Reticle Prongs (N, S, W, E) + NW specular lens glint
    cv.hline(15, 16, 16, br3)
    cv.hline(15, 16, 27, br2)
    cv.put(10, 21, br4)
    cv.put(21, 21, br1)
    cv.put(13, 19, cw)

    # --- LOWER BASE VERTICAL LASER EXIT PORT AT EXACT x=14..17 TOUCHING y=31 CLEANLY! ---
    # Sculpted bronze lower muzzle collar at y=28..30 flanking exact x=14..17 aperture
    cv.rect(11, 28, 20, 30, k0)
    cv.hline(12, 19, 28, br2)
    cv.hline(12, 15, 28, br3)
    cv.vline(12, 29, 30, br3)
    cv.vline(19, 29, 30, br1)
    # Recessed lower emitter aperture firing at exact x=14..17 through y=29..31 (zero gap at y=31!)
    for y_exit in (29, 30, 31):
        cv.put(13, y_exit, r3 if y_exit == 29 else r4)
        cv.put(14, y_exit, or4 if y_exit == 29 else or5)
        cv.put(15, y_exit, yl5 if y_exit == 29 else cw)
        cv.put(16, y_exit, cw)
        cv.put(17, y_exit, or4)
        cv.put(18, y_exit, r3)
    cv.put(12, 31, r2)
    cv.put(19, 31, r2)

    return cv.im


# ===========================================================================
# 5 & 6. shrine-laser-beam-h.png (32x16) & shrine-laser-beam-v.png (16x32)
# ===========================================================================
def build_shrine_laser_beam_h(R: Ramps) -> Image.Image:
    """32x16 Tileable horizontal glowing crimson/orange energy laser beam with bright core & binary-alpha dither fringe."""
    cv = PixCanvas(32, 16, R)
    c = cv.c

    r0 = c("red", 0)      # #3a1030 deep claret outer plasma speck
    r1 = c("red", 1)      # #641a30 dark crimson dither fringe
    r2 = c("red", 2)      # #8e2a30 mid crimson glow
    r3 = c("red", 3)      # #b84434 bright crimson aura
    r4 = c("red", 4)      # #d86a44 hot vermilion sheath
    or3 = c("orange", 3)  # #d07a2c glowing orange plasma
    or4 = c("orange", 4)  # #e8a448 bright amber-orange sheath
    or5 = c("orange", 5)  # #f6cc7c hot gold-orange core edge
    yl5 = c("yellow", 5)  # #f8eca0 intense laser core
    cw = c("cream", 6)    # #faf3dc white-hot energy beam core!

    # Periodic over 32px (period 8px / 16px) -> x=0 and x=31 tile seamlessly!
    for x in range(32):
        phase8 = x % 8
        phase4 = x % 4
        is_surge = phase8 in (2, 3, 6)

        # Core 2px beam (y=7..8): white-hot laser filament with subtle periodic energy pulse
        cv.put(x, 7, cw if phase4 != 0 else yl5)
        cv.put(x, 8, cw if phase4 != 2 else yl5)

        # Inner hot amber-orange plasma sheath (y=6 and y=9)
        cv.put(x, 6, or5 if is_surge else or4)
        cv.put(x, 9, or5 if (phase8 in (0, 5, 6)) else or4)

        # Mid vermilion-crimson continuous energy corona (y=5 and y=10)
        cv.put(x, 5, r4 if (x % 2 == 0) else or3)
        cv.put(x, 10, r4 if (x % 2 == 1) else r3)

        # Inner dithered crimson glow fringe (y=4 and y=11 — binary alpha checkerboard + wave!)
        if (x % 2 == 0) or is_surge:
            cv.put(x, 4, r3 if is_surge else r2)
        if (x % 2 == 1) or (phase8 in (1, 5)):
            cv.put(x, 11, r3 if (phase8 == 5) else r2)

        # Outer dithered crimson-ember aura & ionized sparks (y=3 and y=12 — binary alpha 0|255!)
        if phase8 in (0, 3, 6):
            cv.put(x, 3, or4 if phase8 == 3 else r1)
        if phase8 in (1, 4, 7):
            cv.put(x, 12, or3 if phase8 == 7 else r1)

        # Rare pinpoint plasma sparks at y=2 / y=13 for electric Shrine laser feel
        if x in (5, 21):
            cv.put(x, 2, r2)
        if x in (13, 29):
            cv.put(x, 13, r2)

        # Subtle dithered crimson ground-reflection trace along y=14 (3/4 floor hover cue!)
        if x % 4 in (0, 2):
            cv.put(x, 14, r0 if (x % 4 == 2) else r1)

    return cv.im


def build_shrine_laser_beam_v(R: Ramps) -> Image.Image:
    """32x32 Tileable vertical glowing crimson/orange energy laser beam centered at exact x=14..17 (binary alpha)."""
    cv = PixCanvas(32, 32, R)
    c = cv.c

    r1 = c("red", 1)
    r2 = c("red", 2)
    r3 = c("red", 3)
    r4 = c("red", 4)
    or3 = c("orange", 3)
    or4 = c("orange", 4)
    or5 = c("orange", 5)
    yl5 = c("yellow", 5)
    cw = c("cream", 6)

    # Periodic over 32px (y=0..31) -> y=0 and y=31 tile seamlessly beneath 32x32 emitter!
    for y in range(32):
        phase8 = y % 8
        phase4 = y % 4
        is_surge = phase8 in (2, 3, 6)

        # 2px white-hot vertical laser filament (x=15..16, dead center of 0..31)
        cv.put(15, y, cw if phase4 != 0 else yl5)
        cv.put(16, y, cw if phase4 != 2 else yl5)

        # Inner hot amber-orange plasma sheath (x=14 and x=17 -> exact 4px core+sheath x=14..17!)
        cv.put(14, y, or5 if is_surge else or4)
        cv.put(17, y, or5 if (phase8 in (0, 5, 6)) else or4)

        # Continuous vermilion-crimson corona (x=13 and x=18)
        cv.put(13, y, r4 if (y % 2 == 0) else or3)
        cv.put(18, y, r4 if (y % 2 == 1) else r3)

        # Binary-alpha dithered crimson fringe (x=12 and x=19)
        if (y % 2 == 0) or is_surge:
            cv.put(12, y, r3 if is_surge else r2)
        if (y % 2 == 1) or (phase8 in (1, 5)):
            cv.put(19, y, r3 if (phase8 == 5) else r2)

        # Outer binary-alpha dithered ember fringe & sparks (x=11 and x=20)
        if phase8 in (0, 3, 6):
            cv.put(11, y, or4 if phase8 == 3 else r1)
        if phase8 in (1, 4, 7):
            cv.put(20, y, or3 if phase8 == 7 else r1)

        # Pinpoint ionized plasma flecks (x=10 and x=21)
        if y in (5, 21):
            cv.put(10, y, r2)
        if y in (13, 29):
            cv.put(21, y, r2)

    return cv.im


# ===========================================================================
# 7. shrine-boulder-dispenser.png (32x32, 2x2)
# ===========================================================================
def build_shrine_boulder_dispenser(R: Ramps) -> Image.Image:
    """32x32 Dark-stone Sheikah chute cube with beveled 3/4 top cap and round dark bronze launcher aperture."""
    cv = PixCanvas(32, 32, R)
    c = cv.c

    k0, k1, k2, k3, k4 = c("kuro", 0), c("kuro", 1), c("kuro", 2), c("kuro", 3), c("kuro", 4)
    ink0 = c("ink", 0)
    tm1, tm2, tm3, tm4 = c("tarmac", 1), c("tarmac", 2), c("tarmac", 3), c("tarmac", 4)
    pave2, pave3 = c("pavement", 2), c("pavement", 3)
    st3, st4 = c("steel", 3), c("steel", 4)
    br0, br1, br2, br3, br4 = c("yellow", 0), c("straw", 1), c("straw", 2), c("straw", 3), c("straw", 4)
    au3 = c("yellow", 3)
    or2, or3, or4 = c("orange", 2), c("orange", 3), c("orange", 4)

    # 1. Grounded SE Drop Shadow (x=3..29, y=27..30)
    cv.rect(5, 30, 28, 30, ink0)
    cv.rect(4, 29, 29, 29, k0)
    cv.rect(28, 13, 29, 28, ink0)
    cv.vline(28, 13, 28, k0)

    # 2. Class A Heavy Carved Dark-Stone Cube Silhouette (x=3..27, y=2..28, parallel vertical walls!)
    cv.rect(4, 2, 26, 28, k0)
    cv.rect(3, 3, 27, 28, k0)

    # --- BEVELED 9px 3/4 TOP STONE CAP & FEED HOPPER HATCH (y=3..11, x=4..26) ---
    cv.rect(4, 3, 26, 11, tm3)
    cv.hline(5, 25, 3, st4)           # sunlit NW top stone chamfer
    cv.vline(4, 3, 10, st3)           # sunlit W stone chamfer
    cv.vline(26, 4, 10, tm1)          # shaded E stone chamfer
    # Stone ashlar block joints on top cap
    cv.vline(8, 3, 10, tm2)
    cv.vline(22, 3, 10, k2)

    # Recessed Top Bronze-Framed Chute Access Slab (x=8..22, y=4..9 — architectural Sheikah masonry, zero "two eyes" pareidolia!)
    cv.rect(8, 4, 22, 9, br2)
    cv.hline(8, 21, 4, br4)
    cv.vline(8, 4, 8, br3)
    cv.hline(8, 22, 9, br1)
    cv.rect(9, 5, 21, 8, k2)
    cv.hline(9, 21, 5, k0)            # inner north recess shadow
    # Carved stone feed seam + single central glowing amber Sheikah rune node
    cv.hline(10, 20, 7, k1)
    cv.vline(15, 5, 8, k0)
    cv.rect(14, 6, 16, 7, br2)
    cv.put(15, 6, or4)
    cv.put(15, 7, or3)

    # Crisp 1px Front Stone Eave Knuckle (y=11) + 1px Overhang Shadow (y=12)
    cv.hline(4, 26, 11, st4)
    cv.hline(4, 16, 11, pave3)
    cv.hline(9, 21, 11, br3)
    cv.hline(4, 26, 12, k0)

    # --- FRONT STONE CHUTE ELEVATION & ROUND BRONZE LAUNCHER APERTURE (y=13..28, x=4..26) ---
    cv.rect(4, 13, 26, 27, tm2)
    cv.rect(16, 13, 26, 27, k2)
    # Carved ancient basalt masonry courses & corner pilasters
    cv.rect(4, 13, 6, 27, pave2)
    cv.vline(4, 13, 27, pave3)
    cv.rect(24, 13, 26, 27, k1)
    for my in (17, 22):
        cv.hline(4, 8, my, k1)
        cv.hline(22, 26, my, k0)
    # Subtle glowing orange Sheikah rune conduits in upper front corners
    for gx, gy in ((5, 14), (6, 14), (5, 15)):
        cv.put(gx, gy, or4 if gx == 5 and gy == 14 else or2)
    for gx, gy in ((25, 14), (24, 14), (25, 15)):
        cv.put(gx, gy, or3 if gx == 25 and gy == 14 else or2)

    # Round Dark-Bronze Launcher Aperture Collar + Deep Concave Chute Bore (cx=15.0, cy=20.2, r=7.3)
    cx_b, cy_b = 15.0, 20.2
    for y in range(13, 28):
        for x in range(7, 24):
            dx = x - cx_b
            dy = y - cy_b
            r = math.hypot(dx, dy)
            if r > 7.3:
                continue
            if r >= 5.5:
                # Thick cast dark-bronze launcher collar ring with rivets
                is_rivet = (abs(dx) < 0.7 and abs(abs(dy) - 6.3) < 0.8) or (
                    abs(dy) < 0.7 and abs(abs(dx) - 6.3) < 0.8
                )
                if is_rivet:
                    col = au3 if (dx + dy <= 0) else br2
                elif dx + dy < -2.5:
                    col = br3
                elif dx + dy < 2.0:
                    col = br2
                elif dx + dy < 5.0:
                    col = br1
                else:
                    col = br0
            elif r >= 4.4:
                # Inner bronze bevel lip
                col = br0 if (dx + dy < 0.5) else br2
            else:
                # Deep pitch-dark boulder launcher bore!
                # Upper-left interior is in deep shadow (k0); lower-right chute barrel curves catch faint slate bounce
                if dy < -0.5 or dx < -1.0:
                    col = k0
                elif dy > 2.2 and abs(dx) <= 2.5:
                    # Curved stone boulder-guide track at bottom of bore
                    col = tm2 if abs(dx) > 1.0 else k2
                else:
                    col = ink0 if (x + y) % 3 != 0 else k1
            cv.put(x, y, col)

    # Heavy Twin Bronze Boulder-Guide Skid Rails at bottom lip of chute (y=26..28, x=10..20)
    cv.rect(10, 26, 12, 28, br2)
    cv.put(10, 26, br4)
    cv.rect(18, 26, 20, 28, br1)
    cv.put(18, 26, br3)
    cv.hline(13, 17, 27, k1)

    return cv.im


# ===========================================================================
# 8. shrine-metal-cube-block.png (32x32, 2x2)
# ===========================================================================
def build_shrine_metal_cube_block(R: Ramps) -> Image.Image:
    """32x32 Heavy riveted dark-steel Magnesis puzzle cube with deep 10px 3/4 top face and bronze corner braces."""
    cv = PixCanvas(32, 32, R)
    c = cv.c

    k0, k1, k2, k3 = c("kuro", 0), c("kuro", 1), c("kuro", 2), c("kuro", 3)
    ink0 = c("ink", 0)
    st0, st1, st2, st3, st4, st5, st6 = (
        c("steel", 0),
        c("steel", 1),
        c("steel", 2),
        c("steel", 3),
        c("steel", 4),
        c("steel", 5),
        c("steel", 6),
    )
    kw2, kw3 = c("kawara", 2), c("kawara", 3)
    br0, br1, br2, br3, br4 = c("yellow", 0), c("straw", 1), c("straw", 2), c("straw", 3), c("straw", 4)
    au2, au3, au4 = c("yellow", 2), c("yellow", 3), c("yellow", 4)

    # 1. Grounded SE Drop Shadow (x=4..29, y=28..30)
    cv.rect(5, 30, 28, 30, ink0)
    cv.rect(4, 29, 29, 29, k0)
    cv.rect(28, 13, 29, 28, ink0)
    cv.vline(28, 12, 28, k0)

    # 2. Class A Heavy Forged Magnesis Cube Silhouette (x=4..27, y=2..28, plus 1px side grip teeth at x=3, 28)
    cv.rect(4, 2, 27, 28, st0)
    for gy in (7, 8, 16, 17, 23, 24):
        cv.put(3, gy, st3)
        cv.put(28, gy, st1)

    # --- DEEP 10px 3/4 TOP FACE (y=2..11, x=4..27) ---
    cv.rect(4, 3, 27, 11, st3)
    cv.hline(5, 26, 2, st4)           # top rear chamfered steel edge
    cv.hline(5, 18, 3, st5)
    cv.vline(4, 3, 11, st4)
    cv.vline(27, 3, 11, st2)

    # Recessed Dark-Steel Top Grid Panel (x=7..24, y=5..10)
    cv.rect(7, 5, 24, 10, k2)
    cv.hline(7, 24, 5, st0)           # inner north recess drop shadow
    cv.vline(7, 5, 10, st1)
    # Engraved Sheikah Cross-Square Magnesis Relief on Top Face
    cv.rect(12, 6, 19, 9, st2)
    cv.rect(13, 7, 18, 8, kw3)
    cv.hline(8, 11, 7, st2)
    cv.hline(20, 23, 7, st2)

    # 4 Heavy L-Shaped Antique-Bronze Corner Braces on 3/4 Top Face!
    # NW brace (x=4..8, y=3..6)
    cv.rect(4, 3, 8, 4, br4)
    cv.rect(4, 3, 5, 6, br4)
    cv.put(5, 4, au4)                 # gold corner rivet
    # NE brace (x=23..27, y=3..6)
    cv.rect(23, 3, 27, 4, br3)
    cv.rect(26, 3, 27, 6, br2)
    cv.put(26, 4, au3)
    # SW top-front brace (x=4..8, y=9..11)
    cv.rect(4, 10, 8, 11, br3)
    cv.rect(4, 9, 5, 11, br4)
    cv.put(5, 10, au4)
    # SE top-front brace (x=23..27, y=9..11)
    cv.rect(23, 10, 27, 11, br2)
    cv.rect(26, 9, 27, 11, br1)
    cv.put(26, 10, au3)

    # --- FRONT HORIZONTAL KNUCKLE RIDGE (y=12) + 1px OVERHANG SHADOW (y=13) ---
    cv.hline(4, 27, 12, st5)
    cv.hline(9, 20, 12, st6)          # signature bright brushed-steel Magnesis knuckle!
    cv.hline(4, 8, 12, au4)           # gleaming bronze corner brace knuckle left
    cv.hline(23, 27, 12, au3)         # bronze corner brace knuckle right
    cv.hline(4, 27, 13, k0)           # crisp 1px overhang shadow separating top & front!

    # --- FRONT VERTICAL RIVETED STEEL FACE & BRONZE CORNER BRACES (y=14..28, x=4..27) ---
    cv.rect(4, 14, 27, 28, st2)
    cv.vline(4, 14, 27, st4)
    cv.vline(27, 14, 27, st1)
    cv.hline(4, 27, 28, k0)

    # Recessed Dark-Gunmetal Front Armor Panel (x=7..24, y=16..25)
    cv.rect(7, 16, 24, 25, k2)
    cv.rect(16, 16, 24, 25, k1)
    cv.hline(7, 24, 16, st0)          # inner shadow under top frame
    cv.vline(7, 16, 25, st0)

    # Riveted Steel Frame Rails & Central Sheikah Square-Spiral Medallion (x=11..20, y=18..23)
    for rx in (10, 13, 18, 21):
        cv.put(rx, 15, st5 if rx < 16 else st4)
        cv.put(rx, 26, st4 if rx < 16 else st3)

    # Central Magnesis Interlock Medallion on front panel
    cv.rect(11, 18, 20, 23, st3)
    cv.hline(11, 19, 18, st5)
    cv.vline(11, 18, 22, st4)
    cv.rect(12, 19, 19, 22, kw2)
    cv.rect(14, 20, 17, 21, au3)      # bronze-gold magnetic core plate
    cv.put(14, 20, au4)
    cv.put(17, 21, br1)

    # 4 Heavy L-Shaped Antique-Bronze Corner Braces on Front Face!
    # Upper-left front brace
    cv.rect(4, 14, 8, 15, br3)
    cv.rect(4, 14, 6, 18, br3)
    cv.vline(4, 14, 18, br4)
    cv.put(5, 15, au4)
    # Upper-right front brace
    cv.rect(23, 14, 27, 15, br2)
    cv.rect(25, 14, 27, 18, br2)
    cv.vline(27, 14, 18, br0)
    cv.put(26, 15, au3)
    # Lower-left front brace
    cv.rect(4, 26, 8, 27, br3)
    cv.rect(4, 23, 6, 27, br3)
    cv.vline(4, 23, 27, br4)
    cv.put(5, 26, au4)
    # Lower-right front brace
    cv.rect(23, 26, 27, 27, br1)
    cv.rect(25, 23, 27, 27, br1)
    cv.vline(27, 23, 27, br0)
    cv.put(26, 26, au2)

    return cv.im


# ===========================================================================
# 9. shrine-stone-orb-large.png (32x32, 2x2)
# ===========================================================================
def build_shrine_stone_orb_large(R: Ramps) -> Image.Image:
    """32x32 Large spherical ancient Sheikah trial orb with glowing amber/cyan concentric rune rings."""
    cv = PixCanvas(32, 32, R)
    c = cv.c

    k0, k1, k2, k3 = c("kuro", 0), c("kuro", 1), c("kuro", 2), c("kuro", 3)
    ink0 = c("ink", 0)
    kw1, kw2, kw3 = c("kawara", 1), c("kawara", 2), c("kawara", 3)
    st2, st3, st4, st5 = c("steel", 2), c("steel", 3), c("steel", 4), c("steel", 5)
    br2, br3 = c("straw", 2), c("straw", 3)

    # Cyan & Amber Rune Ramps
    cy1, cy2, cy3, cy4 = c("teal", 1), c("teal", 2), c("teal", 3), c("teal", 4)
    cy5, cy6 = c("glass", 5), c("glass", 6)
    cw5 = c("coolwhite", 5)

    or1, or2, or3, or4 = c("orange", 1), c("orange", 2), c("orange", 3), c("orange", 4)
    yl4, yl5 = c("yellow", 4), c("yellow", 5)

    cx, cy = 15.5, 14.5
    rad = 11.8

    # 1. Grounded 3/4 Elliptical Contact & SE Cast Shadow (y=21..29, x=5..29 — snugly hugs sphere base!)
    for y in range(21, 30):
        for x in range(5, 30):
            dx = (x - 16.4) / 11.2
            dy = (y - 25.0) / 3.9
            d = math.hypot(dx, dy)
            if d <= 1.0:
                cv.put(x, y, ink0 if d > 0.78 else k0)

    # 2. Large 24x24 Spherical Carved Dark-Obsidian Orb with 3D Concentric Rune Rings!
    # Focus axis of concentric Sheikah eye/target tilted toward upper-front-left (nx0=-0.28, ny0=-0.24, nz0=0.93)
    fx, fy, fz = -0.26, -0.22, math.sqrt(1.0 - 0.26 * 0.26 - 0.22 * 0.22)
    lx, ly, lz = -0.58, -0.58, 0.57

    for y in range(2, 28):
        for x in range(3, 29):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > rad:
                continue

            # Crisp material-colored spherical contour (lit slate NW, abyssal kuro SE)
            if r >= rad - 0.95:
                cv.put(x, y, k3 if (dx + dy < -5.0) else (k1 if dx + dy < 2.0 else k0))
                continue

            nx = dx / rad
            ny = dy / rad
            nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))

            # Lambertian NW spherical lighting
            ndotl = nx * lx + ny * ly + nz * lz
            # Angular distance `theta` from the tilted 3/4 rune pole (0 at pole .. pi at antipode)
            cos_th = max(-1.0, min(1.0, nx * fx + ny * fy + nz * fz))
            theta = math.acos(cos_th)  # radians: 0.0 .. ~2.2 visible

            # Azimuthal angle around rune axis for ancient Sheikah rune breaks & constellation nodes
            az = math.atan2(ny - fy * cos_th, nx - fx * cos_th)
            is_cardinal_spoke = abs(((az + math.pi) / (math.pi / 2.0)) % 1.0 - 0.5) < 0.09

            # Concentric Ring Architecture:
            #   theta < 0.16: Carved dark obsidian central pupil dot
            #   0.16..0.33:   Brilliant inner Cyan Core Ring!
            #   0.33..0.52:   Dark carved slate separator band
            #   0.52..0.68:   Outer Concentric Cyan Rune Ring (broken by 4 bronze clasps!)
            #   0.68..0.95:   Polished spherical dark-stone mid-band + specular sheen
            #   0.95..1.14:   Glowing Equatorial Amber-Orange Concentric Rune Band!
            #   1.14..1.34:   Carved lower dark-obsidian band
            #   1.34..1.48:   Secondary lower Amber Rune Meridian Ring!
            if theta < 0.15:
                col = kw1 if ndotl > 0.3 else k0
            elif theta < 0.33:
                col = cw5 if ndotl > 0.55 else (cy6 if ndotl > 0.2 else cy4)
            elif theta < 0.51:
                col = st3 if ndotl > 0.68 else (kw2 if ndotl > 0.25 else k1)
            elif theta < 0.67:
                if is_cardinal_spoke:
                    col = br3 if ndotl > 0.2 else br2
                else:
                    col = cy5 if ndotl > 0.45 else (cy4 if ndotl > 0.05 else cy2)
            elif theta < 0.96:
                if is_cardinal_spoke and 0.74 <= theta <= 0.88:
                    # Carved dark rune groove connecting cyan & amber rings
                    col = k1 if ndotl > 0.2 else k0
                elif ndotl > 0.78:
                    col = st4
                elif ndotl > 0.50:
                    col = st3
                elif ndotl > 0.20:
                    col = kw2
                elif ndotl > -0.15:
                    col = k2
                else:
                    col = k1
            elif theta < 1.15:
                # Glowing Equatorial Amber-Orange Concentric Rune Band!
                if is_cardinal_spoke:
                    col = yl5 if ndotl > 0.15 else yl4
                else:
                    col = yl4 if ndotl > 0.45 else (or4 if ndotl > 0.05 else (or3 if ndotl > -0.3 else or2))
            elif theta < 1.35:
                col = k2 if ndotl > 0.2 else (k1 if ndotl > -0.25 else k0)
            elif theta < 1.50:
                col = or3 if ndotl > 0.0 else (or2 if ndotl > -0.35 else or1)
            else:
                col = k1 if ndotl > -0.1 else k0

            cv.put(x, y, col)

    # Crisp 2px polished obsidian NW specular glint so stone surface reads unmistakably glossy/spherical
    cv.put(9, 7, st5)
    cv.put(10, 7, st4)
    cv.put(9, 8, st4)

    return cv.im


# ===========================================================================
# 10 & 11. shrine-floor-spike-up.png & shrine-floor-spike-down.png (16x16, 1x1)
# ===========================================================================
def _draw_spike_trap_plate(cv: PixCanvas) -> None:
    """Shared 16x16 sunken dark-iron Shrine spike trap floor plate (x=1..14, y=2..15)."""
    c = cv.c
    k0, k1, k2 = c("kuro", 0), c("kuro", 1), c("kuro", 2)
    st1, st2, st3, st4 = c("steel", 1), c("steel", 2), c("steel", 3), c("steel", 4)
    br2, br3 = c("straw", 2), c("straw", 3)

    # Chamfered 14x14 forged-iron floor plate frame (x=1..14, y=2..15)
    cv.hline(2, 13, 2, k0)
    cv.hline(2, 13, 15, k0)
    cv.vline(1, 3, 14, k0)
    cv.vline(14, 3, 14, k0)

    # Beveled outer iron rim (x=2..13, y=3..14)
    cv.hline(2, 13, 3, st3)           # sunlit NW iron rim
    cv.vline(2, 3, 13, st3)
    cv.hline(2, 13, 14, st1)          # shaded S iron rim
    cv.vline(13, 4, 14, k1)

    # Dark forged-iron inner plate deck (x=3..12, y=4..13)
    cv.rect(3, 4, 12, 13, k2)
    cv.hline(3, 12, 4, k1)            # subtle inner step shadow
    # Center cross seam dividing the 4 spike quadrants
    cv.hline(3, 12, 9, k1)
    cv.vline(7, 4, 13, k1)
    cv.vline(8, 4, 13, st1)

    # 4 Antique-Bronze corner warning rivets
    cv.put(3, 4, br3)
    cv.put(12, 4, br2)
    cv.put(3, 13, br3)
    cv.put(12, 13, br2)


def _draw_single_spike_up(cv: PixCanvas, cx_s: int, y_base: int) -> None:
    """Draw one razor-sharp 3/4 pyramidal steel spike rising 5px upward from port (cx_s, y_base)."""
    c = cv.c
    k0 = c("kuro", 0)
    st0, st1, st3, st4, st5, st6 = (
        c("steel", 0),
        c("steel", 1),
        c("steel", 3),
        c("steel", 4),
        c("steel", 5),
        c("steel", 6),
    )
    cw5 = c("coolwhite", 5)

    # Dark circular port collar + angled SE cast shadow across iron plate
    cv.hline(cx_s - 1, cx_s + 2, y_base, k0)
    cv.put(cx_s, y_base + 1, k0)
    cv.put(cx_s + 1, y_base + 1, k0)
    cv.put(cx_s + 2, y_base - 1, k0)

    # 5px tall tapered 3/4 metallic spike cone (y_base-4 .. y_base)
    # Lit razor NW edge (cw5/st6), brushed mid-facet (st4/st3), dark SE facet (st1/k0)
    cv.put(cx_s, y_base - 4, cw5)     # needle apex!

    cv.put(cx_s - 1, y_base - 3, st0)
    cv.put(cx_s, y_base - 3, st6)
    cv.put(cx_s + 1, y_base - 3, k0)

    cv.put(cx_s - 1, y_base - 2, st6)
    cv.put(cx_s, y_base - 2, st4)
    cv.put(cx_s + 1, y_base - 2, st1)
    cv.put(cx_s + 2, y_base - 2, k0)

    cv.put(cx_s - 2, y_base - 1, st0)
    cv.put(cx_s - 1, y_base - 1, st5)
    cv.put(cx_s, y_base - 1, st3)
    cv.put(cx_s + 1, y_base - 1, st1)

    cv.put(cx_s - 1, y_base, st4)
    cv.put(cx_s, y_base, st2 := c("steel", 2))
    cv.put(cx_s + 1, y_base, k0)


def build_shrine_floor_spike_up(R: Ramps) -> Image.Image:
    """16x16 Dark iron trap plate with 4 sharp raised metallic 3/4 spikes."""
    cv = PixCanvas(16, 16, R)
    _draw_spike_trap_plate(cv)

    # Back row spikes (cx=5, 10 at y_base=6 -> tips at y=2, cleanly separated from front row tips at y=8!)
    _draw_single_spike_up(cv, 5, 6)
    _draw_single_spike_up(cv, 10, 6)

    # Front row spikes (cx=5, 10 at y_base=12 -> tips at y=8, leaving y=7 dark cross-seam clearly visible!)
    _draw_single_spike_up(cv, 5, 12)
    _draw_single_spike_up(cv, 10, 12)

    return cv.im


def build_shrine_floor_spike_down(R: Ramps) -> Image.Image:
    """16x16 Recessed safe state of the iron spike trap plate (walkable)."""
    cv = PixCanvas(16, 16, R)
    c = cv.c
    _draw_spike_trap_plate(cv)

    k0, k1 = c("kuro", 0), c("kuro", 1)
    st2, st3, st4 = c("steel", 2), c("steel", 3), c("steel", 4)

    # 4 Flush Recessed Circular Spike Boreholes (pixel-aligned at (5,6), (10,6), (5,11), (10,11))
    for cx_s, cy_s in ((5, 6), (10, 6), (5, 11), (10, 11)):
        cv.rect(cx_s - 1, cy_s - 1, cx_s + 1, cy_s + 1, k0)
        cv.put(cx_s - 1, cy_s - 1, k1)
        cv.put(cx_s + 1, cy_s + 1, st3)   # SE bevel lip of recessed hole catching top-left light!
        cv.put(cx_s, cy_s + 1, st2)
        cv.put(cx_s, cy_s, st4)           # tiny 1px retracted steel point sitting flush/below floor

    return cv.im


# ===========================================================================
# 12. shrine-fan-turbine.png (32x32, 2x2)
# ===========================================================================
def build_shrine_fan_turbine(R: Ramps) -> Image.Image:
    """32x32 3/4 foreshortened elliptical cylindrical floor turbine (rx~13, ry~8.5, 5px bronze drum wall, angled blades, cyan wisps)."""
    cv = PixCanvas(32, 32, R)
    c = cv.c

    k0, k1, k2 = c("kuro", 0), c("kuro", 1), c("kuro", 2)
    ink0 = c("ink", 0)
    tm1, tm2 = c("tarmac", 1), c("tarmac", 2)
    st1, st3, st4, st5 = c("steel", 1), c("steel", 3), c("steel", 4), c("steel", 5)
    kw2 = c("kawara", 2)
    br0, br1, br2, br3, br4 = c("yellow", 0), c("straw", 1), c("straw", 2), c("straw", 3), c("straw", 4)
    au3, au4 = c("yellow", 3), c("yellow", 4)

    # Cyan updraft & rune colors
    cy2, cy3, cy4 = c("teal", 2), c("teal", 3), c("teal", 4)
    cy5, cy6 = c("glass", 5), c("glass", 6)
    cw5 = c("coolwhite", 5)

    # Genuine 3/4 foreshortened elliptical top rim (rx=13.2, ry=8.5 -> ratio ~0.644)
    cx, cy_top = 15.5, 13.5
    rx_out, ry_out = 13.2, 8.5
    h_wall = 5.0  # 5px visible dark-bronze outer cylindrical drum side wall below front lip!

    # 1. Grounded Dark SE Drop Shadow beneath the cylindrical drum base (y=17..30, x=3..30)
    for y in range(17, 31):
        for x in range(3, 31):
            dx_s = (x - 16.6) / 13.6
            dy_s = (y - 20.6) / 8.9
            ds = math.hypot(dx_s, dy_s)
            if ds <= 1.0:
                cv.put(x, y, ink0 if ds > 0.84 else k0)

    # 2. 5px Visible Dark-Bronze Outer Cylindrical Drum Side Wall below the front lip!
    for x in range(2, 30):
        nx = (x - cx) / rx_out
        if abs(nx) > 1.0:
            continue
        y_lip = cy_top + ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))
        y_base = y_lip + h_wall
        y_start = int(math.floor(y_lip))
        y_end = int(math.floor(y_base))
        is_flute = x in (7, 12, 19, 24)
        for y in range(y_start, y_end + 1):
            dy_w = y - y_lip
            if dy_w < -0.1:
                continue
            if y == y_end or abs(nx) > 0.93:
                col = k0
            elif dy_w < 1.05:
                # Crisp 1px overhang shadow directly beneath the bevelled front bronze lip
                col = br0 if (-0.72 <= nx <= -0.20) else k0
            elif dy_w > 3.85:
                # Grounded dark-obsidian & bronze drum base plinth ring
                col = k2 if nx < -0.25 else (k1 if nx < 0.35 else k0)
            else:
                # Curved cylindrical dark-bronze drum shading (NW lit highlight -> mid bronze -> SE deep shade)
                if nx < -0.78:
                    col = br2
                elif nx < -0.36:
                    col = br3 if is_flute else br4
                elif nx < 0.12:
                    col = br1 if is_flute else br2
                elif nx < 0.56:
                    col = br0 if is_flute else br1
                else:
                    col = k1 if is_flute else br0
                # Bronze drum rivets & front glowing cyan Sheikah vent slit on the cylindrical wall
                if is_flute and 1.8 <= dy_w <= 2.8:
                    col = au3 if nx < 0 else br2
                elif 14 <= x <= 17 and 1.9 <= dy_w <= 3.0:
                    col = cy5 if x in (15, 16) else cy3
            cv.put(x, y, col)

    # 3. 3/4 Foreshortened Elliptical Bronze Collar Rim & Deep Recessed Perspective Fan Pit!
    for y in range(4, 24):
        for x in range(2, 30):
            dx = (x - cx) / rx_out
            dy = (y - cy_top) / ry_out
            r = math.hypot(dx, dy)
            if r > 1.0:
                continue

            ang = math.atan2(dy, dx)
            is_cardinal = abs(dx) < 0.08 or abs(dy) < 0.11
            is_diag_rivet = abs(((ang + math.pi) / (math.pi / 2.0)) % 1.0 - 0.5) < 0.09

            if r >= 0.91:
                # Outer elliptical bevel rim: sunlit NW curb, crisp bright front bronze lip over drum wall, dark E contour
                if dy > 0.18:
                    col = au3 if dx < -0.25 else (br4 if dx < 0.20 else (br3 if dx < 0.62 else br1))
                elif dx + dy < -0.35:
                    col = st4
                elif dx + dy < 0.35:
                    col = tm2
                else:
                    col = k0
            elif r >= 0.74:
                # Sculpted 3/4 elliptical antique-bronze collar ring with 4 cyan rune ticks & 4 gold rivets
                if is_cardinal and 0.78 <= r <= 0.88:
                    col = cy5 if (dx + dy <= 0.1) else cy3
                elif is_diag_rivet and 0.79 <= r <= 0.87:
                    col = au4 if (dx + dy < 0.1) else br2
                else:
                    if dx + dy < -0.45:
                        col = br4
                    elif dx + dy < 0.20:
                        col = br3
                    elif dx + dy < 0.75:
                        col = br2
                    else:
                        col = br1
            elif r >= 0.68:
                # Overhanging inner bronze pit lip
                col = k0 if (dy < -0.05 and dx < 0.45) else (br0 if dy < 0.1 else br3)
            else:
                # RECESSED CYLINDRICAL TURBINE PIT + PERSPECTIVE-FORESHORTENED FAN BLADES!
                # Rotor plane sits 2.5px deeper inside the pit (`cy_rot = cy_top + 2.5 = 16.0`), exposing the curved 3px north inner wall!
                rx_p = (x - cx) / (rx_out * 0.70)
                ry_p = (y - (cy_top + 2.5)) / (ry_out * 0.66)
                rp = math.hypot(rx_p, ry_p)

                if rp > 0.97 and y < cy_top + 2.5:
                    # Exposed 3px curved inner back cylinder wall of the recessed pit!
                    if dx < -0.20:
                        col = k0
                    elif dx < 0.25:
                        col = k1 if (y - (cy_top - ry_out * 0.68)) > 1.2 else k0
                    else:
                        col = br0 if (y - (cy_top - ry_out * 0.68)) > 1.3 else tm1
                elif rp <= 0.26:
                    # Central 3/4 elliptical domed bronze & glowing cyan rotor hub
                    if rp <= 0.12:
                        col = cw5 if (rx_p + ry_p < 0.1) else cy6
                    elif rp <= 0.19:
                        col = cy4 if (rx_p + ry_p < 0.2) else cy2
                    else:
                        col = br4 if (rx_p + ry_p < 0) else br1
                elif rp <= 0.97:
                    # 6 Perspective-Foreshortened Pitched Metallic Fan Blades!
                    rot_ang = math.atan2(ry_p, rx_p) - rp * 0.52
                    sector = ((rot_ang + 2.0 * math.pi) / (2.0 * math.pi / 6.0)) % 1.0
                    if sector < 0.17:
                        col = st5 if (rx_p + ry_p < 0.3) else st4
                    elif sector < 0.44:
                        col = st3 if (rx_p + ry_p < 0.15) else kw2
                    elif sector < 0.61:
                        col = st1 if (rx_p + ry_p < 0.2) else k1
                    else:
                        col = k0 if (rx_p + ry_p < 0.3) else ink_or_k1(k0, k1, x, y)
                else:
                    col = k0
            cv.put(x, y, col)

    # 4. Subtle Binary-Alpha Cyan Updraft Pixel Wisps spiraling upward from the recessed 3/4 well (y=2..15)
    wind_wisps = [
        # Left rising helical updraft wisp
        (8, 13, cy3), (7, 11, cy4), (7, 9, cy5), (8, 7, cy6), (10, 5, cw5), (11, 3, cy5),
        # Center rising vortex wisp
        (14, 12, cy4), (13, 10, cy5), (14, 8, cy6), (16, 6, cw5), (16, 3, cy6), (15, 2, cy4),
        # Right rising helical updraft wisp
        (21, 14, cy3), (23, 12, cy4), (23, 10, cy5), (22, 8, cy6), (20, 6, cw5), (19, 4, cy5),
        # Delicate detached wind motes
        (9, 2, cy4), (22, 4, cy5),
    ]
    for wx, wy, wcol in wind_wisps:
        cv.put(wx, wy, wcol)

    return cv.im


def ink_or_k1(k0: RGBA, k1: RGBA, x: int, y: int) -> RGBA:
    return k1 if ((x + y) % 3 == 0) else k0


# ===========================================================================
# 13. shrine-mirror-pedestal.png (16x32, 1x2)
# ===========================================================================
def build_shrine_mirror_pedestal(R: Ramps) -> Image.Image:
    """16x32 Slender bronze Sheikah pedestal holding an angled polished silver mirror crystal for light puzzles."""
    cv = PixCanvas(16, 32, R)
    c = cv.c

    k0, k1, k2 = c("kuro", 0), c("kuro", 1), c("kuro", 2)
    ink0 = c("ink", 0)
    br0, br1, br2, br3, br4 = c("yellow", 0), c("straw", 1), c("straw", 2), c("straw", 3), c("straw", 4)
    au2, au3, au4 = c("yellow", 2), c("yellow", 3), c("yellow", 4)

    # Polished Silver Mirror Crystal Ramps
    st2, st3, st4, st5 = c("steel", 2), c("steel", 3), c("steel", 4), c("steel", 5)
    gl4, gl5, gl6 = c("glass", 4), c("glass", 5), c("glass", 6)
    cw3, cw4, cw5 = c("coolwhite", 3), c("coolwhite", 4), c("coolwhite", 5)
    w6 = c("white", 6)
    cy3, cy4 = c("teal", 3), c("teal", 4)

    # 1. Grounded SE Drop Shadow (y=27..30, x=3..14)
    cv.hline(4, 13, 30, ink0)
    cv.hline(3, 14, 29, k0)
    cv.hline(3, 13, 28, k0)

    # 2. Slender Sculpted Bronze Sheikah Pedestal Column & Gimbal Yoke (y=14..28, x=2..13)
    pedestal_rows = [
        ".b#........#d.",  # y=14 side gimbal pivot trunnions holding mirror frame!
        ".#4#......#2#.",  # y=15 crescent bronze yoke arms
        "..#4b####d2#..",  # y=16 yoke cradle arch
        "...#B43210#...",  # y=17 gimbal collar
        "....#4321#....",  # y=18 slender fluted bronze column upper neck
        "....#3cC1#....",  # y=19 glowing cyan Sheikah alignment ring!
        "....#4321#....",  # y=20 slender column shaft
        "....#3220#....",  # y=21
        "....#3k10#....",  # y=22 dark-slate inset band
        "...#B43210#...",  # y=23 flared column astragal
        "..#B4332210#..",  # y=24 3/4 elliptical bronze base top bevel
        ".#B432cc2110#.",  # y=25 stepped circular plinth with cyan rune pips
        ".#3221111000#.",  # y=26 front vertical plinth riser
        ".#1110000000#.",  # y=27 base rim
        "..##########..",  # y=28 grounded contour
    ]
    cv.ascii_stamp(
        1,
        14,
        pedestal_rows,
        {
            ".": CLEAR,
            "#": k0,
            "0": br0,
            "1": br1,
            "2": br2,
            "3": br3,
            "4": au3,
            "B": br4,
            "b": au4,
            "d": br2,
            "k": k2,
            "c": cy3,
            "C": cy4,
        },
    )

    # 3. Form-Class B Angled Octagonal Polished Silver Mirror Crystal (y=2..15, x=2..13)
    # Features a crisp 2px 3/4 top bronze/crystal thickness bevel (y=2..3) + dazzling angled silver mirror face!
    mirror_rows = [
        "...######...",  # y=2  top back edge of 2px thick angled mirror housing
        "..#BB4432#..",  # y=3  3/4 top bronze thickness bevel!
        ".#b4WWWW31#.",  # y=4  top inner bezel + gleaming silver crown
        "#b4WWCCSG20#",  # y=5  diagonal white-silver specular reflection band (W,C,S)
        "#4WCWWSSg30#",  # y=6  high-sheen polished silver-crystal face
        "#4CWWSSgg20#",  # y=7
        "#3WWSSggM20#",  # y=8  broad diagonal light beam glint across mirror!
        "#3WSSggMW20#",  # y=9
        "#3SSggMWC10#",  # y=10 secondary crisp reflection streak
        "#2SggMWCs10#",  # y=11
        ".#2gMWCs20#.",  # y=12 lower chamfered bronze bezel
        "..#232210#..",  # y=13 bottom bronze mirror rim resting in gimbal
    ]
    cv.ascii_stamp(
        2,
        2,
        mirror_rows,
        {
            ".": CLEAR,
            "#": k0,
            "0": br0,
            "1": br1,
            "2": br2,
            "3": br3,
            "4": au3,
            "b": au4,
            "B": br4,
            "W": w6,    # #fcfaf4 diamond mirror specular!
            "C": cw5,   # #eef2f2 bright silver reflection
            "S": gl6,   # #c4e0e4 ice-silver crystal sheen
            "G": cw4,   # #dde2e8 silver body
            "g": gl5,   # #86b8c8 cool sky-silver reflection
            "M": cw3,   # #c4cad6 mid polished silver
            "s": st4,   # #848a92 lower silver shade
        },
    )

    return cv.im


# ===========================================================================
# 14. shrine-guardian-scout-statue.png (32x32, 2x2)
# ===========================================================================
def build_shrine_guardian_scout_statue(R: Ramps) -> Image.Image:
    """32x32 Compact tripod Sheikah Guardian Scout combat automaton in sentry pose with cyan eye & energy blade."""
    cv = PixCanvas(32, 32, R)
    c = cv.c

    k0, k1, k2, k3, k4 = c("kuro", 0), c("kuro", 1), c("kuro", 2), c("kuro", 3), c("kuro", 4)
    ink0 = c("ink", 0)
    tm2, tm3 = c("tarmac", 2), c("tarmac", 3)
    st3, st4 = c("steel", 3), c("steel", 4)
    br0, br1, br2, br3, br4 = c("yellow", 0), c("straw", 1), c("straw", 2), c("straw", 3), c("straw", 4)
    au2, au3, au4 = c("yellow", 2), c("yellow", 3), c("yellow", 4)
    cr3, cr4 = c("cream", 3), c("cream", 4)

    # Glowing Sheikah Cyan Eye & Ancient Energy Blade Ramps
    cy0 = c("teal", 0)
    cy1 = c("teal", 1)
    cy2 = c("teal", 2)
    cy3 = c("teal", 3)
    cy4 = c("teal", 4)
    cy5 = c("glass", 5)
    cy6 = c("glass", 6)
    cw5 = c("coolwhite", 5)
    w6 = c("white", 6)

    # 1. Grounded 3/4 Tripod Contact & SE Drop Shadow (y=23..30, x=3..28)
    for y in range(23, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 11.8
            dy = (y - 26.8) / 3.5
            d = math.hypot(dx, dy)
            if d <= 1.0:
                cv.put(x, y, ink0 if d > 0.78 else k0)

    # Helper to draw segmented bronze/obsidian Guardian Scout legs & arms
    def draw_limb(pts: list[tuple[int, int]], *, lit: bool = True) -> None:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                px = int(round(x0 + (x1 - x0) * s / steps))
                py = int(round(y0 + (y1 - y0) * s / steps))
                for oy in (-1, 0, 1):
                    for ox in (-1, 0, 1):
                        cv.put_if_empty(px + ox, py + oy, k0)
            for s in range(steps + 1):
                px = int(round(x0 + (x1 - x0) * s / steps))
                py = int(round(y0 + (y1 - y0) * s / steps))
                is_cyan_ring = (s % 3 == 1)
                if is_cyan_ring:
                    cv.put(px, py, cy5 if lit else cy3)
                    cv.put(px - 1, py, cy3 if lit else cy2)
                else:
                    cv.put(px, py, br3 if lit else br1)
                    cv.put(px - 1, py, cr4 if lit else br2)

    # 2. Back-Center/Right Third Tripod Leg (drawn behind chassis for true 3/4 depth! y=19..25, x=15..20)
    draw_limb([(15, 20), (18, 22), (19, 25)], lit=False)

    # 3. Left Scout Arm + Compact Glowing Cyan Hard-Light Buckler Shield! (x=2..8, y=12..20)
    draw_limb([(9, 14), (5, 15), (4, 17)], lit=True)
    # Bronze shield emitter gauntlet + small cyan hard-light Guardian Scout buckler (x=2..5, y=13..19)
    buckler_rows = [
        ".24.",  # y=13
        "25W3",  # y=14
        "46b4",  # y=15 bronze boss (b) + radiant cyan energy rim!
        "4WW5",  # y=16
        "46b4",  # y=17
        "2563",  # y=18
        ".13.",  # y=19
    ]
    cv.ascii_stamp(
        2,
        13,
        buckler_rows,
        {
            ".": CLEAR,
            "1": cy2,
            "2": cy3,
            "3": cy4,
            "4": cy5,
            "5": cy6,
            "6": cw5,
            "W": w6,
            "b": au3,
        },
    )

    # 4. Integrated BoTW Guardian Scout Bell-Dome Head & Torso Chassis (cx=14, x=8..20, y=4..20)
    # Continuous conical/domed silhouette with 4px 3/4 flat bronze crown disc (y=4..7),
    # wide wrap-around dark visor slit + circular bronze eye bezel + cyan lens (y=8..11),
    # and sculpted bronze-scroll obsidian bell torso (y=12..20)!
    chassis_rows = [
        "...#######...",  # y=4  flat-domed 3/4 ancient head crown contour
        "..#CC43321#..",  # y=5  3/4 top bronze crown ring!
        ".#C4k3c3k21#.",  # y=6  top obsidian disc with glowing cyan center node (c)
        ".#BB4433221#.",  # y=7  sculpted overhanging bronze brow rim
        "#30004B30001#",  # y=8  wide dark visor trench + upper bronze eye bezel (4,B,3)!
        "#20046WW5200#",  # y=9  BRILLIANT CYAN GUARDIAN SCOUT EYE LENS!
        "#20035664100#",  # y=10 lower cyan iris glow
        ".#300232001#.",  # y=11 lower bronze eye bezel & visor chin
        ".#BB4333221#.",  # y=12 bronze neck collar ring
        "#C4k3B2Bk210#",  # y=13 flared bell torso with C-scroll bronze reliefs
        "#4k3B3c3Bk10#",  # y=14 central cyan core slot on chest
        "#3k33B2B2k10#",  # y=15
        "#B4433222110#",  # y=16 bronze waist belt
        "#3k32c2c2k10#",  # y=17 lower armored skirt with cyan vents
        "#B4332221100#",  # y=18 bronze lower skirt rim
        ".#12k211k10#.",  # y=19 undercarriage hip socket housing
        "..#########..",  # y=20
    ]
    cv.ascii_stamp(
        8,
        4,
        chassis_rows,
        {
            ".": CLEAR,
            "#": k0,
            "0": k0,
            "1": br1,
            "2": br2,
            "3": br3,
            "4": au3,
            "B": br4,
            "C": cr4,
            "k": k2,
            "c": cy4,
            "5": cy5,
            "6": cy6,
            "W": w6,
        },
    )

    # 5. Two Foreground Articulated Tripod Legs (Front-Left & Front-Right, planted wide in 3/4 stance!)
    # Front-Left Leg: hip (10,19) -> knee (6,22) -> claw foot (4,28)
    draw_limb([(10, 19), (6, 22), (5, 28)], lit=True)
    # Bronze knee ball-joint & twin anchor claws
    cv.rect(5, 21, 7, 22, br4)
    cv.put(6, 22, cy5)
    cv.hline(3, 6, 28, au3)
    cv.hline(3, 6, 29, k0)

    # Front-Right Leg: hip (18,19) -> knee (22,22) -> claw foot (23,28)
    draw_limb([(18, 19), (22, 22), (23, 28)], lit=False)
    cv.rect(21, 21, 23, 22, br3)
    cv.put(22, 22, cy4)
    cv.hline(22, 25, 28, br2)
    cv.hline(22, 25, 29, k0)

    # 6. Right Combat Arm + Upright Glowing Cyan Ancient Energy Blade! (x=20..30, y=3..18)
    draw_limb([(20, 14), (24, 16), (26, 15)], lit=True)
    # Ancient Bronze Hilt Emitter gripped at (25..27, 14..16)
    cv.rect(24, 13, 28, 16, k0)
    cv.rect(25, 14, 27, 15, au3)
    cv.hline(24, 28, 13, br4)        # crossguard emitter prongs

    # Radiant Hard-Light Cyan Ancient Battle Blade rising from y=2..12 at x=24..29!
    blade_rows = [
        "..14..",  # y=2  razor hard-light energy tip!
        ".15W2.",  # y=3
        ".36W4.",  # y=4  serrated ancient Guardian Scout sword silhouette
        "15WW51",  # y=5  protruding ancient hard-light tooth
        ".36W4.",  # y=6
        "15WW51",  # y=7  second hard-light tooth
        ".36W4.",  # y=8
        "15WW51",  # y=9  lower hard-light tooth
        ".26W5.",  # y=10
        ".15W4.",  # y=11
        "..46..",  # y=12 plasma tang entering bronze emitter hilt
    ]
    cv.ascii_stamp(
        23,
        2,
        blade_rows,
        {
            ".": CLEAR,
            "1": cy2,
            "2": cy3,
            "3": cy4,
            "4": cy5,
            "5": cy6,
            "6": cw5,
            "W": w6,
        },
    )

    return cv.im


# ===========================================================================
# 4x VISUAL QA SHEET BUILDER (Dark Shrine Checker Cards + Live Shrine Trial Diorama)
# ===========================================================================
def load_rpg_character(charset_path: Path) -> Image.Image:
    sheet = Image.open(charset_path).convert("RGBA")
    # Front-facing 24x32 RPG hero from FantasyPeople1.png
    return sheet.crop((24, 64, 48, 96))


def render_qa_sheet(
    written: list[tuple[str, Path]],
    R: Ramps,
    out_path: Path,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scale = 4
    actor = load_rpg_character(CHARSET_PATH)

    imgs: dict[str, Image.Image] = {name: Image.open(p).convert("RGBA") for name, p in written}

    # --- TOP SECTION: 4x Dark Shrine-Floor Checker Inspection Cards (5 cols x 3 rows = 15 slots) ---
    cards: list[tuple[str, Image.Image]] = [(name, imgs[name]) for name, _ in written]
    cards.append(("REF actor (24x32)", actor))

    cols = 5
    rows_n = (len(cards) + cols - 1) // cols
    cell_w, cell_h = 240, 188
    top_h = 40 + rows_n * cell_h

    # Dark shrine-floor checker colors (from fable-cityarmac/pavement/kuro tones)
    chk_a = R["tarmac"][0]    # #2a2838 dark shrine slate A
    chk_b = R["tarmac"][1]    # #3a3848 dark shrine slate B
    chk_bdr = R["steel"][2]   # #484a58 card border

    # --- BOTTOM SECTION: 4x Live Sheikah Shrine Trial Chamber Diorama (20x7 tiles = 320x112 -> 1280x448) ---
    # Shows horizontal & vertical tiled laser beams firing from emitters, amber/cyan switches,
    # spike up/down plates, terminal console, boulder dispenser + large orb, Magnesis cube,
    # updraft fan turbine, mirror pedestal, Guardian Scout, and 24x32 RPG character!
    dio_w, dio_h = 320, 112
    dio = Image.new("RGBA", (dio_w, dio_h), R["tarmac"][1])
    dpx = dio.load()

    shrine_cols = [R["tarmac"][1], R["tarmac"][2], R["tarmac"][2], R["pavement"][1]]
    for y in range(dio_h):
        for x in range(dio_w):
            tid = ((x // 4) * 9 + (y // 4) * 13 + ((x + y) // 8) * 3) % len(shrine_cols)
            col = shrine_cols[tid]
            if x % 16 == 0 or y % 16 == 0:
                col = R["tarmac"][0]
            elif (x % 32 == 16 and y % 32 == 16):
                col = R["kawara"][1]
            dpx[x, y] = col

    placements: list[tuple[Image.Image, int, int]] = [
        # Left Zone (exact 16px tile grid!): Terminal Console + Amber/Cyan Crystal Switches + Mirror Pedestal + RPG Hero
        (imgs["shrine-terminal-console"], 16, 16),
        (imgs["shrine-crystal-switch-amber"], 64, 16),
        (imgs["shrine-crystal-switch-cyan"], 80, 16),
        (imgs["shrine-mirror-pedestal"], 96, 16),
        (actor, 20, 64),
        (imgs["shrine-floor-spike-up"], 64, 80),
        (imgs["shrine-floor-spike-down"], 80, 80),
        # Center Zone (EXACT 16px tile grid!): Emitter (128,16) firing BOTH Horizontal (160,32)+(192,32) & Vertical (128,48)+(128,80) Beams!
        (imgs["shrine-laser-emitter"], 128, 16),
        (imgs["shrine-laser-beam-h"], 160, 32),
        (imgs["shrine-laser-beam-h"], 192, 32),
        (imgs["shrine-laser-beam-v"], 128, 48),
        (imgs["shrine-laser-beam-v"], 128, 80),
        (imgs["shrine-fan-turbine"], 160, 64),
        (actor, 196, 64),
        # Right Zone (exact 16px tile grid!): Magnesis Cube blocking H-laser + Guardian Scout + Boulder Dispenser + Large Stone Orb!
        (imgs["shrine-metal-cube-block"], 224, 16),
        (imgs["shrine-guardian-scout-statue"], 224, 64),
        (imgs["shrine-boulder-dispenser"], 272, 16),
        (imgs["shrine-stone-orb-large"], 272, 64),
    ]

    for im, px_x, px_y in placements:
        dio.alpha_composite(im, (px_x, px_y))

    dio_4x = dio.resize((dio_w * scale, dio_h * scale), Image.Resampling.NEAREST)

    sheet_w = max(cols * cell_w + 16, dio_4x.width + 24)
    sheet_h = top_h + dio_4x.height + 52
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (12, 10),
        "Wild-Frontier Wave 2 Batch 2 (4x QA) -- 14 Hero Shrine Trial Puzzles, Switches, Lasers & Guardian Scout",
        fill=(238, 242, 250, 255),
    )

    for idx, (label, im) in enumerate(cards):
        col_i, row_i = idx % cols, idx // cols
        x0 = 8 + col_i * cell_w
        y0 = 36 + row_i * cell_h
        bx0, by0, bx1, by1 = x0 + 6, y0 + 22, x0 + cell_w - 6, y0 + cell_h - 8
        draw.rectangle([bx0, by0, bx1, by1], fill=chk_a, outline=chk_bdr)
        for cy_i in range(by0 + 2, by1 - 1, 16):
            for cx_i in range(bx0 + 2, bx1 - 1, 16):
                if ((cx_i // 16) + (cy_i // 16)) % 2 == 0:
                    draw.rectangle(
                        [cx_i, cy_i, min(bx1 - 2, cx_i + 15), min(by1 - 2, cy_i + 15)],
                        fill=chk_b,
                    )
        short_lbl = label.replace("shrine-", "")
        draw.text((x0 + 8, y0 + 5), f"{short_lbl} ({im.width}x{im.height})", fill=(214, 228, 244, 255))
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        cx_p = bx0 + ((bx1 - bx0) - up.width) // 2
        cy_p = by0 + ((by1 - by0) - up.height) // 2
        sheet.alpha_composite(up, (cx_p, cy_p))

    dy0 = top_h + 8
    draw.text(
        (12, dy0),
        "4x Sheikah Shrine Trial Chamber Scale & Tiling QA (14 Props + Tiled H/V Lasers + 24x32 FantasyPeople1 Hero):",
        fill=(164, 220, 224, 255),
    )
    sheet.paste(dio_4x, (12, dy0 + 20))
    draw.rectangle(
        [11, dy0 + 19, 12 + dio_4x.width, dy0 + 20 + dio_4x.height],
        outline=chk_bdr,
    )

    sheet.save(out_path)
    return out_path


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    R = load_ramps(PALETTE_PATH)
    allowed = load_palette(PALETTE_PATH)

    specs: list[tuple[str, tuple[int, int], callable]] = [
        ("shrine-terminal-console", (32, 32), build_shrine_terminal_console),
        ("shrine-crystal-switch-amber", (16, 32), build_shrine_crystal_switch_amber),
        ("shrine-crystal-switch-cyan", (16, 32), build_shrine_crystal_switch_cyan),
        ("shrine-laser-emitter", (32, 32), build_shrine_laser_emitter),
        ("shrine-laser-beam-h", (32, 16), build_shrine_laser_beam_h),
        ("shrine-laser-beam-v", (32, 32), build_shrine_laser_beam_v),
        ("shrine-boulder-dispenser", (32, 32), build_shrine_boulder_dispenser),
        ("shrine-metal-cube-block", (32, 32), build_shrine_metal_cube_block),
        ("shrine-stone-orb-large", (32, 32), build_shrine_stone_orb_large),
        ("shrine-floor-spike-up", (16, 16), build_shrine_floor_spike_up),
        ("shrine-floor-spike-down", (16, 16), build_shrine_floor_spike_down),
        ("shrine-fan-turbine", (32, 32), build_shrine_fan_turbine),
        ("shrine-mirror-pedestal", (16, 32), build_shrine_mirror_pedestal),
        ("shrine-guardian-scout-statue", (32, 32), build_shrine_guardian_scout_statue),
    ]

    written: list[tuple[str, Path]] = []
    for name, expected_sz, builder in specs:
        im = builder(R)
        out_p = OUT_DIR / f"{name}.png"
        im.save(out_p)
        rep = verify_sprite(out_p, allowed, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"{name}.png failed verify_sprite: {rep.errors}")
        if (rep.width, rep.height) != expected_sz:
            raise AssertionError(f"{name}.png size {(rep.width, rep.height)} != {expected_sz}")
        if rep.opaque_pixels >= rep.width * rep.height:
            raise AssertionError(f"{name}.png must have transparent RGBA background")
        written.append((name, out_p))
        print(
            f"PASS | {out_p.name:34s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d} | cols={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} #000={rep.pure_black_pixels}"
        )

    qa_p = render_qa_sheet(written, R, QA_SHEET_PATH)
    print(f"QA_SHEET | {qa_p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
