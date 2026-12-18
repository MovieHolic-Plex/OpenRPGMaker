#!/usr/bin/env python3
"""1-Pass generator for cyberpunk_city / cp01_neon_street_market_bar / cp01_b09.

Produces 10 3/4 top-down pixel-art alley props strictly locked to fable-city.json
(pv=0, av=0, pure_black=0) and renders preview_4x.png (5x2 grid, 4x NEAREST + 1x inset).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in raw["ramps"].items():
        cols: list[RGBA] = []
        for h in hex_list:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette: {name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps(PALETTE_PATH)


def c(ramp: str, idx: int) -> RGBA:
    seq = R[ramp]
    return seq[max(0, min(len(seq) - 1, idx))]


class Canvas:
    """Strict integer pixel canvas with binary alpha and locked palette enforcement."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] not in (0, 255):
                raise ValueError(f"Non-binary alpha: {col}")
            if col[3] == 255 and (col[0], col[1], col[2]) not in ALLOWED_RGB:
                raise ValueError(f"Palette violation: {col}")
            self.buf[y][x] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, outline: RGBA | None = None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0 + 1) / 2.0)
        ry = max(0.5, (y1 - y0 + 1) / 2.0)
        inside: set[tuple[int, int]] = set()
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    inside.add((x, y))
                    self.px(x, y, fill)
        if outline is not None:
            for x, y in inside:
                if (
                    (x - 1, y) not in inside
                    or (x + 1, y) not in inside
                    or (x, y - 1) not in inside
                    or (x, y + 1) not in inside
                ):
                    self.px(x, y, outline)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [col for row in self.buf for col in row]
        im.putdata(flat)
        return im

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path)


# ---------------------------------------------------------------------------
# 1. cp-w01-aly-dump.png — 48x32 (3x2, Class A)
# Weathered dark-green industrial dumpster overflowing with black trash bags and scrap
# ---------------------------------------------------------------------------
def gen_dump() -> Canvas:
    cv = Canvas(48, 32)
    out = c("kuro", 0)
    shd = c("asphalt", 0)

    # Ground contact shadow (shifted bottom-right for top-left light)
    cv.rect(4, 29, 45, 30, shd)
    cv.hline(6, 44, 31, out)
    cv.px(3, 29, shd)
    cv.px(46, 29, shd)

    # Caster wheel assemblies (front corners)
    for wx in (6, 39):
        cv.rect(wx, 28, wx + 3, 30, out)
        cv.rect(wx + 1, 28, wx + 2, 29, c("steel", 2))
        cv.px(wx + 1, 28, c("steel", 4))

    # Main Class-A rectangular dumpster body: x=3..44, y=6..28
    # Back open cavity on left (x=4..23, y=6..13) + closed ribbed flip-lid on right (x=24..43, y=5..13)
    cv.rect(3, 6, 44, 28, out)

    # Open cavity interior (left half, 8px deep 3/4 top opening)
    cv.rect(4, 7, 23, 13, c("kuro", 1))
    cv.hline(4, 23, 6, c("midori", 2))  # back rim

    # Overflowing black plastic trash bags & cyber scrap mound (x=5..24, y=2..13)
    # Bag 1 (left-back)
    cv.ellipse(5, 4, 13, 12, c("kuro", 2), out)
    cv.ellipse(7, 5, 11, 8, c("kuro", 3))
    cv.px(8, 6, c("steel", 5))  # glossy plastic highlight
    cv.px(9, 6, c("kuro", 4))
    # Tie knot on bag 1
    cv.px(9, 3, out)
    cv.px(8, 3, c("kuro", 3))
    cv.px(10, 3, c("kuro", 2))

    # Bag 2 (center-tall overflowing)
    cv.ellipse(12, 2, 22, 13, c("kuro", 1), out)
    cv.ellipse(13, 3, 19, 9, c("kuro", 2))
    cv.hline(15, 17, 4, c("kuro", 4))
    cv.px(15, 5, c("steel", 5))
    cv.px(17, 2, c("kuro", 3))  # knot

    # Scrap sticking out of trash: green PCB + copper coil + crushed red can + glowing cyan wire
    cv.rect(19, 5, 23, 9, c("green", 2))
    cv.px(20, 6, c("yellow", 4))
    cv.px(22, 7, c("yellow", 3))
    cv.px(21, 5, c("green", 4))
    # Crushed soda/energy can
    cv.rect(6, 10, 8, 12, c("red", 3))
    cv.px(7, 10, c("steel", 5))
    # Tangled neon cyan & copper wires hanging over front lip
    cv.line(11, 10, 13, 15, c("teal", 4))
    cv.px(13, 16, c("glass", 6))
    cv.line(18, 11, 20, 14, c("floorwood", 4))

    # Right half: closed black plastic ribbed 3/4 lid (x=24..43, y=5..13 -> 9px deep top plane)
    cv.rect(24, 5, 43, 13, out)
    cv.rect(25, 6, 42, 12, c("kuro", 2))
    cv.hline(25, 42, 6, c("kuro", 3))  # top-left lit back bevel
    # Raised structural ribs running front-to-back on 3/4 lid
    for rx in (27, 31, 35, 39):
        cv.vline(rx, 6, 12, c("kuro", 3))
        cv.vline(rx + 1, 6, 12, c("kuro", 1))
        cv.px(rx, 6, c("kuro", 4))
    cv.hline(25, 42, 12, c("kuro", 4))  # bright 1px lid front edge

    # Heavy steel upper rim channel across full dumpster width (y=13..15)
    cv.hline(3, 44, 13, c("midori", 4))
    cv.hline(4, 22, 13, c("midori", 5))  # bright left-lit steel lip
    cv.hline(3, 44, 14, c("midori", 2))
    cv.hline(4, 43, 15, out)  # 1px eave shadow under rim

    # Side fork-lift pockets (protruding 2px on left & right walls)
    for sx0, sx1 in ((1, 3), (44, 46)):
        cv.rect(sx0, 18, sx1, 22, out)
        cv.hline(sx0 + 1 if sx0 == 1 else sx0, sx1 - 1 if sx1 == 46 else sx1, 19, c("midori", 3))
        cv.hline(sx0 + 1 if sx0 == 1 else sx0, sx1 - 1 if sx1 == 46 else sx1, 20, c("cha", 2))

    # Front vertical steel wall (x=4..43, y=16..27)
    for y in range(16, 28):
        base = c("midori", 2) if y < 23 else c("midori", 1)
        cv.hline(4, 43, y, base)
    # Left-side directional illumination on front face
    cv.rect(4, 16, 15, 21, c("midori", 3))
    cv.hline(4, 43, 27, c("midori", 0))

    # Vertical pressed-steel reinforcement ribs on front wall
    for rx in (10, 18, 26, 34, 40):
        cv.vline(rx, 16, 26, c("midori", 4) if rx < 28 else c("midori", 3))
        cv.vline(rx + 1, 16, 26, c("midori", 0))

    # Weathered rust patches & weld grime along bottom & seams
    for rx, ry in ((5, 25), (6, 26), (11, 24), (19, 26), (27, 25), (35, 26), (41, 24), (42, 26)):
        cv.px(rx, ry, c("cha", 2))
        cv.px(rx, ry - 1, c("cha", 3))

    # Hazard yellow/black chevron sticker on right-front bay (x=35..39, y=17..19)
    for dx in range(5):
        cv.px(35 + dx, 17, c("yellow", 4) if dx % 2 == 0 else c("kuro", 1))
        cv.px(35 + dx, 18, c("kuro", 1) if dx % 2 == 0 else c("yellow", 3))

    # Neon magenta & cyan alley graffiti tag across center-left front panels (x=12..25, y=18..24)
    # Cyan drop-outline + hot pink stroke
    graffiti_pink = [
        (13, 19), (14, 18), (15, 19), (14, 20), (13, 21), (14, 22),
        (17, 18), (17, 19), (17, 20), (18, 19), (19, 18), (19, 20), (19, 21),
        (21, 19), (22, 18), (23, 18), (22, 20), (23, 21), (21, 22),
    ]
    for gx, gy in graffiti_pink:
        cv.px(gx + 1, gy + 1, c("teal", 3))
    for gx, gy in graffiti_pink:
        cv.px(gx, gy, c("pink", 4))
    cv.px(14, 18, c("pink", 5))
    cv.px(22, 18, c("pink", 5))
    cv.px(13, 23, c("pink", 3))  # paint drip

    # Small spilled black trash bag & broken neon tube at bottom-left corner (x=2..8, y=24..30)
    cv.ellipse(2, 24, 8, 30, c("kuro", 1), out)
    cv.px(4, 26, c("kuro", 3))
    cv.px(5, 25, c("steel", 4))
    cv.line(8, 29, 12, 30, c("glass", 5))
    cv.px(10, 29, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 2. cp-w01-aly-ac.png — 32x48 (2x3, Class A)
# Stacked rusted metal HVAC condenser fans with tangled insulated pipes
# ---------------------------------------------------------------------------
def gen_ac() -> Canvas:
    cv = Canvas(32, 48)
    out = c("kuro", 0)
    shd = c("asphalt", 0)

    # Ground contact shadow & concrete/steel wall-bracket pad
    cv.rect(3, 45, 30, 46, shd)
    cv.hline(4, 29, 47, out)
    # Iron mounting legs
    for lx in (4, 21):
        cv.rect(lx, 43, lx + 3, 46, out)
        cv.rect(lx + 1, 43, lx + 2, 45, c("steel", 2))

    # --- UPPER HVAC UNIT (x=2..24, y=3..24) ---
    cv.rect(2, 3, 24, 24, out)
    # Class-A 3/4 Top Plane: y=4..10 (7px deep parallel rectangle!)
    cv.rect(3, 4, 23, 10, c("ibushi", 4))
    cv.hline(3, 23, 4, c("ibushi", 5))
    cv.rect(3, 5, 13, 9, c("ibushi", 5))  # top-left sunlit metal sheet
    # Top seam & recessed bolt rivets + rust stain
    cv.vline(17, 4, 10, c("ibushi", 3))
    for bx in (4, 15, 22):
        cv.px(bx, 5, c("ibushi", 2))
        cv.px(bx, 9, c("ibushi", 2))
    cv.rect(18, 6, 21, 8, c("cha", 3))
    cv.px(19, 7, c("cha", 4))
    # 1px crisp front edge (y=10) + 1px eave shadow (y=11)
    cv.hline(3, 23, 10, c("ibushi", 6))
    cv.hline(3, 23, 11, c("kuro", 1))

    # Upper unit front face (y=12..23)
    cv.rect(3, 12, 23, 23, c("ibushi", 3))
    cv.rect(18, 12, 23, 23, c("ibushi", 2))  # right control panel bay
    cv.vline(17, 12, 23, out)

    # Circular condenser fan cavity & wire grille (x=4..15, y=12..23)
    cv.ellipse(4, 12, 15, 23, c("kuro", 1), out)
    # Fan blades inside dark shroud
    for bx, by in ((7, 15), (8, 15), (12, 15), (11, 16), (7, 20), (8, 19), (12, 20), (13, 19)):
        cv.px(bx, by, c("steel", 2))
    cv.rect(9, 17, 10, 18, c("steel", 4))  # center fan hub
    # Wire grille bars across fan
    for gy in (14, 17, 20):
        for gx in range(5, 15):
            if cv.get(gx, gy) != CLEAR:
                cv.px(gx, gy, c("ibushi", 4) if gx < 10 else c("ibushi", 3))
    cv.vline(9, 13, 22, c("ibushi", 4))

    # Right service bay on upper unit: glowing cyan status LEDs + hazard label
    cv.rect(19, 13, 22, 15, c("yellow", 3))
    cv.px(20, 14, c("kuro", 1))
    cv.px(19, 18, c("teal", 5))
    cv.px(20, 18, c("glass", 6))
    cv.px(22, 18, c("green", 5))
    cv.hline(19, 22, 21, c("ibushi", 1))
    cv.hline(19, 22, 22, c("cha", 2))

    # --- STACKING STEEL BRACKET SHELF (x=1..25, y=25..27) ---
    cv.rect(1, 25, 25, 27, out)
    cv.hline(2, 24, 25, c("steel", 4))  # 3/4 bracket ledge highlight
    cv.hline(2, 24, 26, c("steel", 2))
    cv.hline(2, 24, 27, out)  # overhang shadow onto lower unit

    # --- LOWER HVAC UNIT (x=2..24, y=28..43) ---
    cv.rect(2, 28, 24, 43, out)
    cv.rect(3, 28, 23, 42, c("kawara", 3))
    cv.rect(18, 28, 23, 42, c("kawara", 2))
    cv.vline(17, 28, 42, out)

    # Lower circular fan shroud (heavier rust & grime)
    cv.ellipse(4, 29, 15, 40, c("kuro", 1), out)
    for bx, by in ((6, 33), (7, 33), (12, 32), (12, 33), (7, 37), (8, 37), (12, 37), (13, 36)):
        cv.px(bx, by, c("steel", 2))
    cv.rect(9, 34, 10, 35, c("steel", 3))
    for gy in (31, 34, 37, 39):
        for gx in range(5, 15):
            if cv.get(gx, gy) != CLEAR:
                cv.px(gx, gy, c("kawara", 4) if gx < 9 else c("cha", 3))

    # Rust streaks dripping from bolts & lower vents
    for rx, ry0, ry1 in ((4, 39, 42), (15, 38, 42), (19, 37, 42), (22, 29, 33)):
        cv.vline(rx, ry0, ry1, c("cha", 2))
        cv.px(rx, ry0, c("cha", 3))

    # Lower right compressor panel: amber overload LED + louvers
    cv.rect(19, 30, 22, 32, c("kuro", 1))
    cv.px(20, 31, c("orange", 4))
    cv.px(21, 31, c("yellow", 5))
    for ly in (34, 36, 38, 40):
        cv.hline(19, 22, ly, c("kawara", 1))

    # --- TANGLED INSULATED PIPES & CONDUITS ON RIGHT (x=24..30, y=8..44) ---
    # Thick foam-insulated suction pipe
    cv.rect(25, 9, 28, 44, out)
    cv.vline(26, 10, 43, c("cream", 3))
    cv.vline(27, 10, 43, c("cream", 1))
    # Black duct-tape wraps along foam pipe
    for ty in (13, 20, 29, 37):
        cv.hline(26, 27, ty, c("kuro", 2))
    # Top pipe elbow into upper unit
    cv.rect(23, 9, 26, 11, out)
    cv.hline(23, 26, 10, c("cream", 3))
    # Secondary bare copper refrigerant line snaking alongside
    cv.vline(29, 15, 42, out)
    cv.vline(28, 16, 41, c("floorwood", 4))
    cv.hline(24, 28, 16, c("floorwood", 4))
    cv.hline(24, 28, 33, c("floorwood", 3))
    # Small electrical junction box at x=26..30, y=21..27 (with 2px 3/4 top cap)
    cv.rect(25, 21, 30, 27, out)
    cv.hline(26, 29, 22, c("steel", 5))
    cv.rect(26, 23, 29, 26, c("steel", 2))
    cv.px(27, 24, c("teal", 4))
    # Condensation water droplet at bottom of pipe
    cv.px(27, 45, c("glass", 5))
    cv.px(27, 44, c("glass", 6))

    return cv


# ---------------------------------------------------------------------------
# 3. cp-w01-aly-pipe.png — 48x32 (3x2, Class A)
# Cluster of heavy steel pipes, red shutoff valves, and pressure gauges
# ---------------------------------------------------------------------------
def gen_pipe() -> Canvas:
    cv = Canvas(48, 32)
    out = c("kuro", 0)
    shd = c("asphalt", 0)

    # Ground contact shadow
    cv.rect(3, 29, 45, 30, shd)
    cv.hline(5, 44, 31, out)

    # Heavy 3/4 Steel Skid Base Plate (x=2..44, y=23..29 -> 4px top face y=24..27 + 2px front beam)
    cv.rect(2, 23, 44, 29, out)
    cv.rect(3, 24, 43, 26, c("steel", 2))
    cv.hline(3, 43, 24, c("steel", 3))
    cv.hline(3, 43, 27, c("steel", 4))  # 1px front bevel of skid platform
    cv.hline(3, 43, 28, c("steel", 1))  # front beam face
    # Anchor bolts on skid
    for bx in (5, 15, 25, 35, 41):
        cv.px(bx, 25, c("steel", 5))

    # Left vertical surge tank cylinder (x=4..13, y=3..25) with 5px 3/4 ellipse top cap!
    cv.rect(4, 5, 13, 25, out)
    for y in range(6, 25):
        cv.px(5, y, c("kawara", 3))
        cv.px(6, y, c("kawara", 5))
        cv.px(7, y, c("kawara", 6))
        cv.px(8, y, c("kawara", 4))
        cv.px(9, y, c("kawara", 3))
        cv.px(10, y, c("kawara", 2))
        cv.px(11, y, c("kawara", 1))
        cv.px(12, y, c("kawara", 1))
    # Horizontal weld seam on tank
    cv.hline(5, 12, 15, c("kawara", 1))
    cv.hline(5, 12, 16, c("kawara", 4))
    # 5px 3/4 Ellipse Top Cap (y=3..7)
    cv.ellipse(4, 3, 13, 7, c("kawara", 5), out)
    cv.hline(6, 10, 4, c("kawara", 6))
    cv.rect(8, 2, 9, 4, c("steel", 4))  # top relief nipple

    # Upper back horizontal main header pipe (x=13..42, y=6..13)
    cv.rect(13, 6, 42, 13, out)
    cv.hline(14, 41, 7, c("steel", 4))
    cv.hline(14, 41, 8, c("steel", 6))  # cylindrical top highlight
    cv.hline(14, 41, 9, c("steel", 4))
    cv.hline(14, 41, 10, c("steel", 3))
    cv.hline(14, 41, 11, c("steel", 2))
    cv.hline(14, 41, 12, c("steel", 1))
    # Bolted pipe flanges along upper header
    for fx in (16, 26, 36):
        cv.rect(fx, 5, fx + 2, 14, out)
        cv.vline(fx + 1, 6, 13, c("steel", 4))
        cv.px(fx + 1, 7, c("steel", 6))

    # Three vertical riser pipes connecting upper header & lower front manifold
    for rx in (19, 29, 38):
        cv.rect(rx, 13, rx + 4, 25, out)
        cv.vline(rx + 1, 13, 24, c("steel", 5))
        cv.vline(rx + 2, 13, 24, c("steel", 3))
        cv.vline(rx + 3, 13, 24, c("steel", 1))

    # Secondary copper/amber bypass tube in middle depth
    cv.hline(14, 37, 15, out)
    cv.hline(14, 37, 16, c("floorwood", 4))
    cv.hline(14, 37, 17, out)

    # Lower front horizontal manifold pipe (x=11..43, y=18..24 -> sits forward in 3/4)
    cv.rect(11, 18, 43, 24, out)
    cv.hline(12, 42, 19, c("ibushi", 5))
    cv.hline(12, 42, 20, c("ibushi", 6))
    cv.hline(12, 42, 21, c("ibushi", 4))
    cv.hline(12, 42, 22, c("ibushi", 2))
    cv.hline(12, 42, 23, c("ibushi", 1))
    # Right end blind flange cap (3/4 rounded end)
    cv.ellipse(41, 18, 44, 24, c("steel", 3), out)
    cv.px(42, 20, c("steel", 5))

    # Analog round pressure gauge (x=21..25, y=2..6)
    cv.ellipse(21, 2, 25, 6, c("white", 6), out)
    cv.px(23, 4, c("red", 3))
    cv.px(24, 3, c("red", 4))
    cv.vline(23, 6, 7, c("yellow", 3))

    # Glowing cyberpunk digital flow-meter console (x=30..35, y=9..14)
    cv.rect(30, 9, 35, 14, out)
    cv.hline(31, 34, 10, c("steel", 4))  # 1px top bezel
    cv.rect(31, 11, 34, 13, c("glass", 1))
    cv.px(31, 12, c("teal", 5))
    cv.px(32, 11, c("glass", 6))
    cv.px(33, 12, c("teal", 4))
    cv.px(34, 12, c("green", 5))

    # Two prominent Red Handwheel Shutoff Valves: (x=15..20, y=14..19) & (x=25..30, y=17..22)
    for vx, vy in ((15, 14), (26, 17)):
        cv.ellipse(vx, vy, vx + 5, vy + 5, c("red", 3), out)
        cv.px(vx + 2, vy + 1, c("red", 5))
        cv.px(vx + 1, vy + 2, c("red", 4))
        cv.rect(vx + 2, vy + 2, vx + 3, vy + 3, c("yellow", 4))  # brass nut center
        cv.px(vx + 4, vy + 4, c("red", 1))

    # Pressurized steam jet puffing out of top-right relief valve (x=39..46, y=1..6, strictly opaque!)
    cv.rect(39, 4, 40, 6, c("yellow", 3))  # brass relief nozzle
    steam_clusters = [
        (40, 3, c("white", 6)), (41, 3, c("coolwhite", 5)), (41, 2, c("white", 6)),
        (42, 2, c("coolwhite", 4)), (42, 3, c("coolwhite", 3)), (43, 1, c("white", 6)),
        (43, 2, c("coolwhite", 5)), (44, 1, c("coolwhite", 4)), (44, 2, c("glass", 5)),
        (45, 2, c("coolwhite", 3)), (46, 1, c("coolwhite", 4)), (39, 2, c("coolwhite", 4)),
    ]
    for sx, sy, scol in steam_clusters:
        cv.px(sx, sy, scol)

    return cv


# ---------------------------------------------------------------------------
# 4. cp-w01-aly-gen.png — 48x32 (3x2, Class A)
# Boxy industrial yellow-and-grey backup generator with glowing output meter
# ---------------------------------------------------------------------------
def gen_generator() -> Canvas:
    cv = Canvas(48, 32)
    out = c("kuro", 0)
    shd = c("asphalt", 0)

    # Ground shadow
    cv.rect(3, 29, 45, 30, shd)
    cv.hline(5, 44, 31, out)

    # Heavy dark-steel skid base (x=2..43, y=25..29)
    cv.rect(2, 25, 43, 29, out)
    cv.hline(3, 42, 26, c("steel", 3))
    # Yellow/black hazard stripe bar along skid front (y=27..28)
    for x in range(3, 43):
        stripe = c("yellow", 4) if ((x // 2) % 2 == 0) else c("kuro", 1)
        cv.px(x, 27, stripe)
        cv.px(x, 28, c("steel", 1))

    # Main Class-A Generator Enclosure (x=3..42, y=5..25)
    cv.rect(3, 5, 42, 25, out)

    # Class-A 3/4 Top Roof Face: y=6..12 (7px deep parallel horizontal rectangle!)
    cv.rect(4, 6, 41, 12, c("yellow", 3))
    cv.hline(4, 41, 6, c("yellow", 4))
    cv.rect(4, 7, 25, 11, c("yellow", 4))  # top-left lit half
    # Grey steel battery-module roof section on right (x=30..41, y=6..12)
    cv.rect(30, 6, 41, 12, c("steel", 4))
    cv.vline(29, 6, 24, out)
    # Recessed rooftop access hatch & radiator cap
    cv.frame(18, 7, 26, 10, c("yellow", 2))
    cv.rect(34, 8, 37, 10, c("steel", 2))
    cv.px(35, 8, c("teal", 4))  # top battery bus LED

    # Crisp 1px bright front roof edge (y=12) + 1px dark overhang eave shadow (y=13)
    cv.hline(4, 28, 12, c("yellow", 5))
    cv.hline(30, 41, 12, c("steel", 6))
    cv.hline(4, 41, 13, c("kuro", 1))

    # Exhaust muffler cylinder & curved stack mounted on top-left roof (x=6..15, y=1..9)
    cv.rect(6, 5, 15, 9, out)
    cv.hline(7, 14, 6, c("steel", 5))
    cv.hline(7, 14, 7, c("steel", 3))
    cv.hline(7, 14, 8, c("steel", 1))
    # Vertical exhaust pipe + angled rain flap at top
    cv.rect(8, 1, 11, 5, out)
    cv.vline(9, 2, 5, c("steel", 4))
    cv.vline(10, 2, 5, c("steel", 2))
    cv.hline(7, 12, 1, c("steel", 5))  # rain cap
    cv.px(13, 1, c("kuro", 3))  # diesel soot puff

    # Front vertical face (y=14..24):
    # Bay 1 (Left x=4..15): Dark grey louvered radiator intake grille
    cv.rect(4, 14, 15, 24, c("steel", 2))
    cv.rect(5, 15, 14, 23, c("kuro", 1))
    for ly in (16, 18, 20, 22):
        cv.hline(6, 13, ly, c("steel", 3))
    cv.vline(15, 14, 24, out)

    # Bay 2 (Center x=16..28): Industrial yellow service doors
    cv.rect(16, 14, 28, 24, c("yellow", 2))
    cv.rect(16, 14, 22, 22, c("yellow", 3))
    cv.vline(22, 14, 24, c("yellow", 0))  # center door seam
    # Door latches
    cv.rect(20, 18, 21, 20, c("kuro", 1))
    cv.rect(23, 18, 24, 20, c("kuro", 1))
    # High-voltage warning triangle + rust grime at lower edge
    cv.px(18, 16, c("orange", 4))
    cv.hline(17, 19, 17, c("yellow", 5))
    cv.px(18, 17, c("red", 3))
    cv.hline(16, 28, 24, c("cha", 2))

    # Bay 3 (Right x=30..41): Cyber-battery & Glowing Output Meter Console
    cv.rect(30, 14, 41, 24, c("kawara", 2))
    # Recessed digital OLED meter screen (x=31..39, y=15..20)
    cv.rect(31, 15, 39, 20, out)
    cv.rect(32, 16, 38, 19, c("glass", 0))
    # Luminous cyan/green waveform & bar graph
    cv.vline(33, 17, 18, c("teal", 5))
    cv.vline(34, 16, 18, c("glass", 6))
    cv.vline(35, 17, 18, c("teal", 4))
    cv.vline(36, 16, 18, c("green", 5))
    cv.px(37, 16, c("white", 6))
    cv.px(38, 18, c("orange", 4))
    # Red emergency stop button & status LEDs below screen
    cv.rect(32, 21, 33, 22, c("red", 4))
    cv.px(35, 22, c("green", 5))
    cv.px(37, 22, c("yellow", 5))

    # Heavy orange & black armored power cables snaking out right side onto ground (x=42..46, y=20..29)
    cv.rect(42, 19, 44, 22, out)
    cv.px(43, 20, c("steel", 4))
    cv.line(44, 21, 46, 27, out)
    cv.line(43, 21, 45, 28, c("orange", 3))
    cv.line(42, 23, 46, 29, c("kuro", 2))

    return cv


# ---------------------------------------------------------------------------
# 5. cp-w01-aly-wire.png — 32x64 (2x4, Class A)
# Cluttered utility pole draped with thick cable bundles, transformer box, and neon sign
# ---------------------------------------------------------------------------
def gen_wire() -> Canvas:
    cv = Canvas(32, 64)
    out = c("kuro", 0)
    shd = c("asphalt", 0)

    # Ground contact shadow & bolted concrete pole base
    cv.ellipse(7, 58, 25, 62, shd)
    cv.rect(11, 52, 20, 60, out)
    for y in range(53, 60):
        cv.px(12, y, c("concrete", 3))
        cv.px(13, y, c("concrete", 5))
        cv.px(14, y, c("concrete", 4))
        cv.px(15, y, c("concrete", 3))
        cv.px(16, y, c("concrete", 2))
        cv.px(17, y, c("concrete", 1))
        cv.px(18, y, c("concrete", 1))
        cv.px(19, y, c("concrete", 0))
    # 3/4 bevel rim on concrete boot (y=52..53)
    cv.hline(12, 19, 52, c("concrete", 5))
    cv.hline(12, 16, 53, c("concrete", 6))

    # Coiled spare fiber-optic cable resting against left base (x=5..11, y=55..60)
    cv.ellipse(5, 55, 11, 60, c("kuro", 2), out)
    cv.px(7, 56, c("teal", 4))
    cv.px(8, 56, c("teal", 5))
    cv.px(6, 58, c("kuro", 3))

    # Main vertical utility pole cylinder (x=12..19, y=3..52)
    cv.rect(12, 4, 19, 52, out)
    for y in range(5, 52):
        cv.px(13, y, c("ibushi", 3))
        cv.px(14, y, c("ibushi", 5))
        cv.px(15, y, c("ibushi", 4))
        cv.px(16, y, c("ibushi", 3))
        cv.px(17, y, c("ibushi", 2))
        cv.px(18, y, c("ibushi", 1))
    # 4px 3/4 Ellipse Top Cap on pole (y=2..5, NEVER flat 1px band!)
    cv.ellipse(12, 2, 19, 5, c("ibushi", 5), out)
    cv.hline(14, 17, 3, c("ibushi", 6))

    # Yellow/black hazard bumper wrap near lower pole (y=46..50)
    for y in range(46, 51):
        for x in range(13, 19):
            stripe = c("yellow", 4) if ((x + y) % 3 != 0) else c("kuro", 1)
            if x >= 17 and stripe == c("yellow", 4):
                stripe = c("yellow", 2)
            cv.px(x, y, stripe)

    # Upper & second steel crossarms (y=8..10 and y=15..17)
    for ay in (8, 15):
        cv.rect(2, ay, 29, ay + 2, out)
        cv.hline(3, 28, ay, c("steel", 5))  # 3/4 top edge of crossarm
        cv.hline(3, 28, ay + 1, c("steel", 2))
        # Ceramic cyan insulators perched on crossarms
        for ix in (4, 8, 23, 27):
            cv.rect(ix, ay - 2, ix + 1, ay - 1, c("teal", 4))
            cv.px(ix, ay - 2, c("glass", 6))

    # Swooping thick cable bundles draping from crossarms to edges & down pole
    for dy, col in ((0, out), (1, c("kuro", 2))):
        cv.line(1, 12 + dy, 8, 10 + dy, col)
        cv.line(1, 19 + dy, 9, 17 + dy, col)
        cv.line(23, 10 + dy, 30, 13 + dy, col)
        cv.line(23, 17 + dy, 30, 21 + dy, col)
    # Bright orange & cyan fiber lines mixed into catenary bundles
    cv.line(1, 14, 12, 19, c("orange", 3))
    cv.line(19, 19, 30, 15, c("teal", 4))
    cv.line(1, 38, 11, 35, c("kuro", 1))
    cv.line(20, 39, 30, 43, c("kuro", 2))

    # Heavy 3/4 Pole-Mounted Transformer Box on left (x=3..13, y=21..35)
    cv.rect(3, 21, 13, 35, out)
    # 4px 3/4 Top Plane (y=22..25)
    cv.rect(4, 22, 12, 25, c("kawara", 5))
    cv.hline(4, 12, 22, c("kawara", 6))
    cv.hline(4, 12, 25, c("steel", 6))  # front bevel
    cv.hline(4, 12, 26, c("kuro", 1))   # eave shadow
    # Porcelain high-voltage bushings on top of transformer
    for bx in (5, 10):
        cv.rect(bx, 19, bx + 1, 22, c("cha", 4))
        cv.px(bx, 19, c("cha", 6))
    # Front cooling fins on transformer (y=27..34)
    cv.rect(4, 27, 12, 34, c("kawara", 3))
    for fx in (5, 7, 9, 11):
        cv.vline(fx, 27, 33, c("kawara", 1))
    cv.rect(6, 29, 8, 31, c("yellow", 4))  # HV sticker
    cv.px(10, 28, c("green", 5))           # live LED

    # Projecting Cyberpunk Mini Neon Sign on right (x=18..30, y=24..38)
    # Steel mounting bracket arms
    cv.hline(18, 21, 26, c("steel", 3))
    cv.hline(18, 21, 35, c("steel", 2))
    cv.rect(20, 24, 30, 38, out)
    # 3px 3/4 Top Housing Bevel (y=25..27)
    cv.rect(21, 25, 29, 27, c("kuro", 3))
    cv.hline(21, 29, 27, c("steel", 4))
    # Glowing neon sign face (y=28..37)
    cv.rect(21, 28, 29, 37, c("ink", 0))
    cv.frame(21, 28, 29, 37, c("pink", 2))
    # Bright neon magenta & cyan cyber glyph inside sign
    cv.hline(23, 27, 30, c("pink", 5))
    cv.px(25, 30, c("white", 6))
    cv.vline(25, 30, 35, c("pink", 4))
    cv.hline(23, 27, 33, c("glass", 6))
    cv.px(23, 35, c("teal", 5))
    cv.px(27, 35, c("pink", 5))
    # Neon magenta bounce light on pole right edge
    cv.vline(18, 28, 36, c("pink", 2))

    # Lower relay/meter box strapped to front of pole (x=10..21, y=38..45)
    cv.rect(10, 38, 21, 45, out)
    cv.rect(11, 39, 20, 40, c("steel", 5))  # 2px 3/4 top hood
    cv.rect(11, 41, 20, 44, c("steel", 2))
    cv.rect(12, 42, 15, 43, c("glass", 4))  # meter window
    cv.px(18, 42, c("orange", 4))
    # Vertical cable bundle running down pole into meter box
    cv.vline(15, 11, 38, c("kuro", 1))
    cv.vline(16, 11, 38, c("teal", 3))

    return cv


# ---------------------------------------------------------------------------
# 6. cp-w01-aly-drum.png — 32x32 (2x2, Class A)
# Trio of dented hazard drums with glowing green chemical leak warning labels
# ---------------------------------------------------------------------------
def draw_barrel(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    body_ramp: str,
    stripe_ramp: str | None = None,
) -> None:
    out = c("kuro", 0)
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    cap_h = 6  # >=5px 3/4 elliptical top lid per view34-guide!

    # Cylindrical body
    cv.rect(x0, y0 + 3, x1, y1 - 1, out)
    for y in range(y0 + 3, y1):
        for dx in range(1, w - 1):
            frac = dx / max(1, w - 2)
            if frac < 0.22:
                tone = 3
            elif frac < 0.45:
                tone = 4
            elif frac < 0.72:
                tone = 2
            else:
                tone = 1
            col = c(body_ramp, tone)
            if stripe_ramp and (y0 + cap_h + 3 <= y <= y0 + cap_h + 7):
                col = c(stripe_ramp, min(4, tone + 1))
            cv.px(x0 + dx, y, col)

    # Rounded bottom curve
    cv.hline(x0 + 2, x1 - 2, y1, out)
    cv.hline(x0 + 2, x1 - 2, y1 - 1, c(body_ramp, 1))

    # Horizontal rolling ribs on cylinder
    for ry in (y0 + cap_h + 2, y0 + cap_h + 8):
        if ry < y1 - 2:
            cv.hline(x0 + 1, x1 - 1, ry, c(body_ramp, 0))
            cv.hline(x0 + 2, x0 + w // 2, ry + 1, c(body_ramp, 4))

    # 6px 3/4 Elliptical Top Lid
    cv.ellipse(x0, y0, x1, y0 + cap_h - 1, c(body_ramp, 4), out)
    cv.ellipse(x0 + 2, y0 + 1, x1 - 2, y0 + cap_h - 2, c(body_ramp, 3))
    cv.hline(x0 + 3, x1 - 3, y0 + 2, c(body_ramp, 5))
    # Bung cap on lid
    cv.px(x0 + 3, y0 + 3, c("steel", 1))
    cv.px(x1 - 4, y0 + 2, c("steel", 5))


def gen_drum() -> Canvas:
    cv = Canvas(32, 32)
    out = c("kuro", 0)
    shd = c("asphalt", 0)

    # Ground shadow + glowing toxic green chemical leak puddle at bottom-right/center
    cv.ellipse(2, 23, 29, 30, shd)
    cv.ellipse(10, 24, 30, 30, c("green", 1), c("green", 0))
    cv.ellipse(13, 25, 28, 29, c("green", 3))
    cv.ellipse(16, 26, 25, 28, c("green", 4))
    cv.hline(18, 22, 27, c("green", 5))
    cv.px(20, 27, c("foliage", 6))

    # Drum 1: Back-left dark blue-slate steel drum (x=2..14, y=3..24)
    draw_barrel(cv, 2, 3, 13, 22, "kawara", "yellow")
    # Small hazard symbol on back-left drum
    cv.px(7, 13, c("kuro", 1))
    cv.px(8, 12, c("kuro", 1))
    cv.px(8, 14, c("kuro", 1))

    # Drum 2: Back-right rusted hazard-yellow drum (x=16..28, y=4..25)
    draw_barrel(cv, 16, 4, 13, 22, "yellow", "cha")
    # Dent notch on right profile + pooled glowing green acid on top lid
    cv.px(28, 14, CLEAR)
    cv.px(27, 14, out)
    cv.hline(20, 24, 7, c("green", 4))
    cv.px(22, 6, c("green", 5))

    # Drum 3: Front-center dark industrial green/steel drum (x=8..21, y=8..29)
    draw_barrel(cv, 8, 8, 14, 22, "midori")
    # Glowing green chemical hazard warning label on front (x=11..18, y=16..22)
    cv.rect(11, 16, 18, 22, out)
    cv.rect(12, 17, 17, 21, c("green", 4))
    cv.hline(12, 17, 17, c("green", 5))
    # Dark hazard trefoil / skull mark inside glowing label
    cv.px(14, 18, c("kuro", 1))
    cv.px(15, 18, c("kuro", 1))
    cv.px(13, 20, c("kuro", 1))
    cv.px(16, 20, c("kuro", 1))
    cv.px(14, 19, c("foliage", 6))

    # Leaking glowing green chemical trickle oozing from rim crack down into puddle
    cv.px(18, 13, c("green", 5))
    cv.vline(19, 13, 26, c("green", 4))
    cv.vline(18, 19, 25, c("green", 5))
    cv.px(19, 16, c("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 7. cp-w01-aly-fence.png — 48x32 (3x2, Class A)
# Grimy galvanized chain-link alley fence topped with coiled razor wire
# ---------------------------------------------------------------------------
def gen_fence() -> Canvas:
    cv = Canvas(48, 32)
    out = c("kuro", 0)
    shd = c("asphalt", 0)

    # Ground shadow along concrete curb blocks & fence line
    cv.rect(2, 28, 46, 30, shd)

    # Concrete 3/4 Anchor Curb Blocks under the 3 steel posts (4px top face y=24..26 + front face y=27..29)
    for px0 in (2, 21, 40):
        cv.rect(px0, 23, px0 + 6, 29, out)
        cv.rect(px0 + 1, 24, px0 + 5, 25, c("concrete", 4))
        cv.hline(px0 + 1, px0 + 5, 26, c("concrete", 5))  # bright 3/4 front bevel
        cv.rect(px0 + 1, 27, px0 + 5, 28, c("concrete", 2))

    # Bottom & Top Horizontal Galvanized Steel Rails
    # Bottom rail (y=24..25)
    for sx0, sx1 in ((8, 21), (27, 40)):
        cv.hline(sx0, sx1, 24, c("steel", 4))
        cv.hline(sx0, sx1, 25, out)
    # Top rail (y=8..10, cylindrical 3px bar)
    cv.rect(4, 8, 43, 10, out)
    cv.hline(5, 42, 8, c("steel", 5))
    cv.hline(5, 42, 9, c("steel", 3))

    # Grimy Diamond Chain-Link Mesh (y=11..23) with breached hole on right span (x=30..37, y=15..22)
    hole = set()
    for hy in range(15, 23):
        for hx in range(30, 38):
            if abs(hx - 33.5) + abs(hy - 18.5) < 5.2:
                hole.add((hx, hy))

    for y in range(11, 24):
        for x in range(7, 41):
            if 22 <= x <= 26:
                continue  # middle post
            if (x, y) in hole:
                continue
            # Crisp diagonal chain-link weave with transparent diamond apertures
            if (x + y) % 2 == 0:
                col = c("steel", 3) if ((x - y) % 4 == 0) else c("ibushi", 2)
                # Grime/rust near bottom
                if y >= 21 and (x * 3 + y) % 5 == 0:
                    col = c("cha", 3)
                cv.px(x, y, col)
    # Bent frayed wire tips around the breached hole
    for fx, fy in ((30, 17), (31, 15), (36, 16), (37, 19), (35, 22), (31, 21)):
        cv.px(fx, fy, c("steel", 5))

    # Three Heavy Vertical Steel Posts (x=3..7, 22..26, 41..45) with 3/4 elliptical post caps & Y-arms
    for px0 in (3, 22, 41):
        cv.rect(px0, 6, px0 + 4, 25, out)
        cv.vline(px0 + 1, 7, 24, c("steel", 5))
        cv.vline(px0 + 2, 7, 24, c("steel", 3))
        cv.vline(px0 + 3, 7, 24, c("steel", 1))
        # 3px 3/4 post cap
        cv.rect(px0, 5, px0 + 4, 7, out)
        cv.hline(px0 + 1, px0 + 3, 6, c("steel", 6))
        # Y-shaped razor-wire support struts at top
        cv.line(px0, 2, px0 + 1, 5, c("steel", 3))
        cv.line(px0 + 4, 2, px0 + 3, 5, c("steel", 4))

    # Coiled 3D Concertina Razor Wire across the top (x=2..45, y=1..8)
    for cx in range(4, 44, 5):
        # Back darker loop
        cv.ellipse(cx, 2, cx + 4, 7, CLEAR, c("ibushi", 2))
        # Front brighter helical loop
        cv.ellipse(cx - 1, 1, cx + 3, 7, CLEAR, c("steel", 4))
        cv.px(cx, 1, c("steel", 6))      # razor barb glint
        cv.px(cx + 2, 2, c("white", 5))  # sharp barb specular
        cv.px(cx + 1, 7, c("kuro", 1))
        if cx % 10 == 4:
            cv.px(cx + 3, 4, c("cha", 3))  # rust spot

    # Bolted Yellow/Red "DANGER / KEEP OUT" metal warning sign on left span (x=10..19, y=13..19)
    cv.rect(10, 13, 19, 19, out)
    cv.hline(11, 18, 14, c("red", 3))
    cv.rect(11, 15, 18, 18, c("yellow", 4))
    cv.hline(12, 17, 16, c("kuro", 1))
    cv.hline(13, 16, 17, c("kuro", 1))

    # Torn neon pink/cyan flyer remnant stuck to middle-right mesh (x=27..30, y=12..15)
    cv.rect(27, 12, 29, 15, c("pink", 4))
    cv.px(28, 13, c("glass", 6))
    cv.px(29, 15, CLEAR)

    return cv


# ---------------------------------------------------------------------------
# 8. cp-w01-aly-cart.png — 32x32 (2x2, Class A)
# Rusted metal alley cart piled with salvaged circuit boards and copper wire
# ---------------------------------------------------------------------------
def gen_cart() -> Canvas:
    cv = Canvas(32, 32)
    out = c("kuro", 0)
    shd = c("asphalt", 0)

    # Ground shadow
    cv.rect(5, 28, 28, 30, shd)

    # Back caster wheels (higher Y=24..27, darker for 3/4 depth)
    for wx in (9, 23):
        cv.rect(wx, 24, wx + 2, 27, out)
        cv.px(wx + 1, 25, c("kuro", 3))

    # Lower tubular undercarriage frame & salvaged copper pipe bundle (y=24..27)
    cv.hline(7, 26, 25, c("steel", 2))
    cv.hline(7, 26, 26, out)
    # Copper pipe resting on lower rack
    cv.hline(10, 22, 24, c("floorwood", 4))

    # Front caster wheels (lower Y=27..30, brighter steel forks)
    for wx in (7, 21):
        cv.rect(wx, 27, wx + 3, 30, out)
        cv.px(wx + 1, 27, c("steel", 5))
        cv.px(wx + 1, 28, c("steel", 3))
        cv.px(wx + 2, 28, c("kuro", 3))

    # Left push-handle bar (x=2..6, y=8..16) with red grip wrap
    cv.rect(2, 8, 4, 13, out)
    cv.vline(3, 9, 12, c("red", 4))
    cv.px(3, 9, c("red", 5))
    cv.line(4, 10, 6, 12, c("steel", 4))
    cv.line(4, 13, 6, 15, c("steel", 2))
    cv.vline(6, 12, 26, c("cha", 2))  # rear vertical frame tube

    # Class-A 3/4 Cart Basket & Overflowing Salvage Cargo Top Plane (x=6..27, y=5..14 -> 9px deep!)
    cv.rect(6, 7, 27, 23, out)
    # Back rim of wire basket (y=7..8)
    cv.hline(7, 26, 7, c("steel", 3))
    cv.rect(7, 8, 26, 13, c("kuro", 1))

    # Piled salvaged circuit boards (green/teal PCBs with gold pins), copper coils & cyber scrap!
    # Slanted green motherboard slab (x=8..17, y=5..12)
    cv.rect(8, 5, 16, 12, out)
    cv.rect(9, 6, 15, 11, c("green", 2))
    cv.hline(9, 15, 6, c("green", 4))
    cv.hline(9, 14, 11, c("yellow", 4))  # gold PCI edge fingers
    cv.rect(11, 8, 13, 9, c("kuro", 1))  # black IC chip
    cv.px(10, 7, c("steel", 6))          # solder pin
    cv.px(14, 8, c("teal", 5))

    # Coiled bright copper wire spool / tangle (x=16..22, y=6..13)
    cv.ellipse(15, 6, 22, 13, c("floorwood", 3), out)
    cv.ellipse(16, 7, 21, 11, c("floorwood", 4))
    cv.hline(17, 19, 7, c("floorwood", 5))
    cv.px(18, 9, c("kuro", 1))
    # Loose copper wire tail hanging over front rim
    cv.line(18, 12, 19, 17, c("floorwood", 5))

    # Right side: salvaged cyan cyber-module & glowing pink capacitor (x=21..26, y=7..13)
    cv.rect(21, 7, 26, 12, out)
    cv.rect(22, 8, 25, 11, c("kawara", 4))
    cv.px(23, 9, c("glass", 6))
    cv.px(24, 9, c("teal", 4))
    cv.px(25, 10, c("pink", 4))

    # Front horizontal top rim of cart basket (y=13..14)
    cv.hline(6, 27, 13, c("steel", 5))
    cv.hline(14, 17, 13, c("cha", 4))  # rusted section on rim
    cv.hline(6, 27, 14, out)

    # Front vertical wire-grid basket face (x=7..26, y=15..22)
    # Interior cargo colors visible through wire mesh
    for y in range(15, 23):
        for x in range(7, 27):
            if x < 15:
                bg = c("green", 1) if (x + y) % 3 else c("kuro", 1)
            elif x < 21:
                bg = c("floorwood", 2) if (x + y) % 2 == 0 else c("cha", 1)
            else:
                bg = c("kawara", 2)
            cv.px(x, y, bg)

    # Rusted vertical & horizontal steel basket bars over cargo
    for bx in range(7, 27, 3):
        bar_col = c("cha", 3) if bx in (13, 19) else c("steel", 3)
        cv.vline(bx, 15, 22, bar_col)
    for by in (17, 20):
        cv.hline(7, 26, by, c("steel", 4) if by == 17 else c("cha", 2))
    cv.hline(6, 27, 23, c("steel", 2))

    return cv


# ---------------------------------------------------------------------------
# 9. cp-w01-aly-sign.png — 32x32 (2x2, Class A)
# Fallen cracked neon tube sign leaning against crates with glowing pink sparks
# ---------------------------------------------------------------------------
def gen_sign() -> Canvas:
    cv = Canvas(32, 32)
    out = c("kuro", 0)
    shd = c("asphalt", 0)

    # Ground shadow + pink neon reflection on wet ground
    cv.rect(2, 26, 29, 29, shd)
    cv.hline(10, 22, 29, c("pink", 1))
    cv.hline(13, 18, 28, c("pink", 2))

    # Back-left Class-A Cyber Cargo Crate (x=2..17, y=3..22)
    cv.rect(2, 3, 17, 22, out)
    # 6px 3/4 Top Plane on crate (y=4..9)
    cv.rect(3, 4, 16, 9, c("wood", 4))
    cv.hline(3, 16, 4, c("wood", 5))
    cv.hline(3, 16, 6, c("wood", 3))  # plank seam
    cv.hline(3, 16, 9, c("wood", 6))  # bright 1px front bevel
    cv.hline(3, 16, 10, c("wood", 1)) # 1px eave shadow
    # Crate front vertical face (y=11..21)
    cv.rect(3, 11, 16, 21, c("wood", 3))
    cv.frame(4, 12, 15, 20, c("wood", 2))
    cv.line(5, 13, 10, 18, c("wood", 4))  # diagonal brace

    # Fallen Cracked Neon Sign Box leaning in foreground (x=7..29, y=11..27)
    cv.rect(7, 11, 29, 27, out)
    # 4px 3/4 Top Housing Bevel of fallen sign casing (y=12..15)
    cv.rect(8, 12, 28, 14, c("kawara", 3))
    cv.hline(8, 22, 12, c("kawara", 4))
    # Pink bounce light on top bezel above lit left tube
    cv.hline(9, 17, 14, c("pink", 3))
    cv.hline(18, 28, 14, c("steel", 4))
    cv.hline(8, 28, 15, out)

    # Shattered upper-right corner notch on sign housing
    cv.rect(26, 11, 29, 13, CLEAR)
    cv.px(25, 12, out)
    cv.px(26, 13, out)
    cv.px(27, 14, out)

    # Dark slate sign face (x=8..28, y=16..26)
    cv.rect(8, 16, 28, 26, c("ink", 0))
    cv.rect(9, 17, 18, 25, c("pink", 0))  # warm magenta halo around lit half

    # Left intact glowing neon pink tube glyph ("N" / cyber bar frame, x=10..17, y=17..24)
    cv.vline(10, 18, 24, c("pink", 4))
    cv.vline(11, 18, 24, c("pink", 5))
    cv.px(11, 19, c("white", 6))
    cv.hline(11, 16, 18, c("pink", 5))
    cv.px(13, 18, c("white", 6))
    cv.vline(16, 18, 24, c("pink", 4))
    cv.hline(12, 15, 22, c("glass", 5))  # surviving cyan underline accent
    cv.px(13, 22, c("glass", 6))

    # Right cracked & dead neon glass tubes (x=19..26, y=18..24)
    cv.hline(19, 25, 18, c("steel", 3))
    cv.vline(25, 19, 23, c("glass", 2))
    cv.hline(19, 21, 23, c("steel", 2))
    # Jagged crack across sign backing
    cv.line(20, 16, 24, 25, c("kuro", 2))

    # Bright Pink & Amber-White Electric Sparks arcing from broken tube end at (21, 20)!
    cv.px(21, 20, c("white", 6))
    cv.px(20, 20, c("pink", 5))
    cv.px(22, 19, c("yellow", 5))
    cv.px(21, 21, c("pink", 4))
    for sx, sy, scol in (
        (19, 18, c("pink", 5)),
        (23, 17, c("yellow", 5)),
        (24, 21, c("pink", 4)),
        (22, 23, c("white", 6)),
        (26, 20, c("pink", 5)),
        (27, 25, c("yellow", 4)),
    ):
        cv.px(sx, sy, scol)

    # Dangling torn power cable on left + broken glass shards on alley floor
    cv.line(3, 24, 7, 25, out)
    cv.px(4, 25, c("orange", 4))
    for gx, gy in ((23, 29), (25, 28), (27, 29), (8, 29)):
        cv.px(gx, gy, c("glass", 5))

    return cv


# ---------------------------------------------------------------------------
# 10. cp-w01-aly-oil.png — 32x32 (2x2, Class C, decal=true)
# Walkable rusted iron alley storm drain surrounded by iridescent oil slick
# ---------------------------------------------------------------------------
def gen_oil() -> Canvas:
    cv = Canvas(32, 32)
    out = c("kuro", 0)

    # Organic lobed iridescent oil-slick puddle (alpha=0 outside, alpha=255 inside)
    iridescent_ring = [
        c("kuro", 1),
        c("navy", 1),
        c("teal", 2),
        c("glass", 3),
        c("pink", 2),
        c("rooftile", 1),
        c("yellow", 2),
        c("green", 2),
        c("kuro", 2),
    ]

    for y in range(2, 30):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.2
            dy = (y - 15.8) / 12.2
            angle = math.atan2(dy, dx)
            # Smooth organic puddle boundary (3 gentle lobes, no noisy speckles)
            lobe = 0.14 * math.cos(2.0 * angle + 0.6) + 0.09 * math.sin(3.0 * angle - 0.8)
            r = math.sqrt(dx * dx + dy * dy)
            limit = 0.92 + lobe
            if r <= limit:
                if r > limit - 0.08:
                    cv.px(x, y, c("asphalt", 0))
                else:
                    # Concentric thin-film interference swirl
                    wave = r * 7.5 + 0.9 * math.sin(2.0 * angle + r * 3.0)
                    idx = int(wave) % len(iridescent_ring)
                    col = iridescent_ring[idx]
                    # Keep outer rim calm dark oil
                    if r > limit - 0.20:
                        col = c("kuro", 1) if idx % 2 == 0 else c("navy", 1)
                    cv.px(x, y, col)

    # Subtle bright iridescent oil sheen highlights (top-left wet glints)
    for hx, hy, hcol in (
        (6, 10, c("teal", 4)), (7, 9, c("glass", 5)),
        (10, 6, c("pink", 3)), (11, 6, c("pink", 4)),
        (24, 11, c("teal", 3)), (25, 12, c("green", 3)),
        (8, 23, c("pink", 3)), (22, 24, c("glass", 4)),
        (19, 25, c("yellow", 3)),
    ):
        if cv.get(hx, hy) != CLEAR:
            cv.px(hx, hy, hcol)

    # Center Walkable Rusted Cast-Iron Storm Drain Grate (x=9..22, y=10..21)
    cv.rect(9, 10, 22, 21, out)
    # Beveled cast-iron outer frame
    cv.rect(10, 11, 21, 20, c("steel", 2))
    cv.hline(10, 21, 11, c("steel", 3))  # top-lit bevel
    cv.vline(10, 11, 20, c("steel", 3))
    # Weathered rust patches on iron frame
    for rx, ry in ((10, 12), (11, 11), (19, 11), (21, 14), (20, 20), (12, 20), (15, 11)):
        cv.px(rx, ry, c("cha", 3))
    # Corner mounting bolts
    for bx, by in ((10, 11), (21, 11), (10, 20), (21, 20)):
        cv.px(bx, by, c("cha", 2))

    # Recessed drain interior with 6 vertical drainage slots + 1px 3/4 upper inner wall thickness!
    cv.rect(11, 12, 20, 19, c("steel", 1))
    for sx in (11, 13, 15, 16, 18, 20):
        # Upper 1px shows inner iron thickness in 3/4 view; lower 5px is dark drain shaft
        cv.px(sx, 13, c("cha", 1))
        cv.vline(sx, 14, 18, out)
    # Center horizontal iron cross-bar across grate
    cv.hline(11, 20, 16, c("steel", 2))
    cv.px(14, 16, c("cha", 3))
    cv.px(17, 16, c("cha", 2))
    # Tiny iridescent oil trickle slipping into top of grate
    cv.px(13, 12, c("teal", 3))
    cv.px(13, 13, c("teal", 2))

    return cv


# ---------------------------------------------------------------------------
# Batch Orchestration & 5x2 Preview Sheet (4x NEAREST + 1x inset)
# ---------------------------------------------------------------------------
SPECS: list[tuple[str, int, int, object]] = [
    ("cp-w01-aly-dump.png", 48, 32, gen_dump),
    ("cp-w01-aly-ac.png", 32, 48, gen_ac),
    ("cp-w01-aly-pipe.png", 48, 32, gen_pipe),
    ("cp-w01-aly-gen.png", 48, 32, gen_generator),
    ("cp-w01-aly-wire.png", 32, 64, gen_wire),
    ("cp-w01-aly-drum.png", 32, 32, gen_drum),
    ("cp-w01-aly-fence.png", 48, 32, gen_fence),
    ("cp-w01-aly-cart.png", 32, 32, gen_cart),
    ("cp-w01-aly-sign.png", 32, 32, gen_sign),
    ("cp-w01-aly-oil.png", 32, 32, gen_oil),
]


def build_preview_4x(saved: list[tuple[str, Image.Image]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 240, 300
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 24, 36, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (fname, im) in enumerate(saved):
        col_i = idx % cols
        row_i = idx // cols
        x0 = col_i * cell_w
        y0 = row_i * cell_h

        # Card background
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 7, y0 + cell_h - 7],
            fill=(36, 38, 54, 255),
            outline=(72, 78, 104, 255),
        )
        w, h = im.size
        stem = fname.removesuffix(".png")
        draw.text((x0 + 12, y0 + 11), f"{idx + 1}. {stem}", fill=(232, 236, 246, 255))
        draw.text((x0 + 12, y0 + 25), f"{w}x{h} (4x + 1x)", fill=(154, 164, 188, 255))

        # 4x NEAREST main preview centered in cell
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - im4.width) // 2
        py = y0 + 42 + ((cell_h - 54) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in top-right corner of cell
        ix0 = x0 + cell_w - max(w + 12, 46) - 10
        iy0 = y0 + 10
        iw = max(w + 8, 42)
        ih = max(h + 8, 36)
        if ih <= 72:
            draw.rectangle(
                [ix0, iy0, ix0 + iw, iy0 + ih],
                fill=(26, 28, 40, 255),
                outline=(92, 100, 128, 255),
            )
            sheet.alpha_composite(im, (ix0 + (iw - w) // 2, iy0 + (ih - h) // 2))
        else:
            # Tall 32x64 1x inset placed in bottom-right of cell so it doesn't overlap header
            by0 = y0 + cell_h - h - 18
            draw.rectangle(
                [x0 + cell_w - w - 18, by0, x0 + cell_w - 10, by0 + h + 8],
                fill=(26, 28, 40, 255),
                outline=(92, 100, 128, 255),
            )
            sheet.alpha_composite(im, (x0 + cell_w - w - 14, by0 + 4))

    PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, Image.Image]] = []
    for fname, exp_w, exp_h, fn in SPECS:
        cv: Canvas = fn()
        if (cv.w, cv.h) != (exp_w, exp_h):
            raise AssertionError(f"{fname}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}")
        out_path = PIECES_DIR / fname
        cv.save(out_path)
        saved.append((fname, cv.to_image()))
        print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")

    build_preview_4x(saved)
    print(f"Wrote {PREVIEW_PATH.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
