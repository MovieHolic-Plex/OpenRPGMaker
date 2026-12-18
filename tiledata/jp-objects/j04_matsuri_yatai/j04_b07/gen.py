#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Summer Festival Objects — J04 (j04_matsuri_yatai), Batch j04_b07
(마츠리 장식·유리 풍경 風鈴·유카타·게타·와가사·종이꽃 아치 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
Perspective: Form-Class Physical-Depth 3/4 top-down orthographic
  - Class A (uchiwa-stand, geta-sandal-rack): deep 5-6px 3/4 top planes, crisp front edge & eave shadow
  - Class B (mask-display-bd): heavy 3/4 wooden pedestal & cornice cap + slim framed vertical mask board
  - Class C (furin-tunnel-arch, furin-rack-wood, happi-coat-rack, yukata-display, kasa-umbrella-st,
             bamboo-pole-dec, paper-flower-arch): front/rear depth-offset legs, cylindrical shading,
             elliptical rims/canopies, clean walk-through alpha=0 openings, and crisp contact shadows.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

Color = tuple[int, int, int, int]
CLEAR: Color = (0, 0, 0, 0)

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j04-furin-tunnel-arch", 4, 3, "C"),
    ("jp-j04-furin-rack-wood", 3, 2, "C"),
    ("jp-j04-uchiwa-stand", 2, 2, "A"),
    ("jp-j04-happi-coat-rack", 2, 2, "C"),
    ("jp-j04-yukata-display", 2, 3, "C"),
    ("jp-j04-geta-sandal-rack", 2, 2, "A"),
    ("jp-j04-kasa-umbrella-st", 2, 2, "C"),
    ("jp-j04-mask-display-bd", 2, 2, "B"),
    ("jp-j04-bamboo-pole-dec", 2, 3, "C"),
    ("jp-j04-paper-flower-arch", 3, 3, "C"),
]


def load_palette() -> dict[str, list[Color]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[Color]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[Color] = []
        for h in hexes:
            hv = h.lstrip("#")
            cols.append((int(hv[0:2], 16), int(hv[2:4], 16), int(hv[4:6], 16), 255))
        ramps[name] = cols
    return ramps


PAL = load_palette()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.img = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = CLEAR

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, fill: Color, outline: Color | None = None) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, fill)
        if outline is not None:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


def draw_furin(
    cv: Canvas,
    cx: int,
    ty: int,
    ramp: list[Color],
    tanzaku_col: Color,
    tanzaku_hi: Color,
    string_len: int = 2,
    sway: int = 1,
    size: str = "md",
) -> None:
    """Draw a sparkling Edo glass furin wind chime with specular glint & fluttering tanzaku."""
    w_str = PAL["coolwhite"][2]
    for s in range(string_len):
        cv.set(cx, ty + s, w_str)
    by = ty + string_len
    if size == "sm":
        # 3x3 compact pastel glass dome (for dense rear/side clusters)
        cv.hline(cx - 1, cx + 1, by, ramp[2])
        cv.set(cx, by, ramp[4])
        cv.set(cx - 1, by + 1, ramp[5])
        cv.set(cx, by + 1, ramp[3])
        cv.set(cx + 1, by + 1, ramp[1])
        cv.set(cx - 1, by + 2, ramp[3])
        cv.set(cx, by + 2, PAL["kuro"][1])  # clapper bead
        cv.set(cx + 1, by + 2, ramp[1])
        cv.set(cx - 1, by + 1, PAL["white"][6])  # sparkle glint
        # String + fluttering tanzaku
        cv.set(cx, by + 3, w_str)
        tx = cx + sway
        cv.set(tx, by + 4, tanzaku_hi)
        cv.set(tx, by + 5, tanzaku_col)
        cv.set(tx, by + 6, tanzaku_hi)
    else:
        # 4x4 detailed hand-painted glass furin dome
        cv.hline(cx - 1, cx, by, ramp[3])
        cv.set(cx - 1, by, ramp[5])
        # Middle widest 4px rows
        cv.set(cx - 2, by + 1, ramp[4])
        cv.set(cx - 1, by + 1, PAL["white"][6])  # crisp glass specular glint
        cv.set(cx, by + 1, ramp[4])
        cv.set(cx + 1, by + 1, ramp[1])

        cv.set(cx - 2, by + 2, ramp[3])
        cv.set(cx - 1, by + 2, ramp[5])  # painted motif spot
        cv.set(cx, by + 2, ramp[2])
        cv.set(cx + 1, by + 2, ramp[1])

        # Lower rim with dark interior opening & clapper
        cv.set(cx - 2, by + 3, ramp[1])
        cv.set(cx - 1, by + 3, PAL["glass"][0])
        cv.set(cx, by + 3, PAL["yellow"][4])  # brass/glass clapper bead
        cv.set(cx + 1, by + 3, ramp[0])

        # String + 2x4 fluttering paper tanzaku
        cv.set(cx, by + 4, w_str)
        tx = cx if sway == 0 else cx + (1 if sway > 0 else -1)
        cv.set(tx, by + 5, tanzaku_hi)
        cv.set(tx + (1 if sway >= 0 else 0), by + 5, tanzaku_col)
        cv.set(tx, by + 6, tanzaku_col)
        cv.set(tx + 1, by + 6, tanzaku_hi)
        cv.set(tx + (1 if sway > 0 else 0), by + 7, tanzaku_col)
        cv.set(tx + (1 if sway > 0 else 0), by + 8, tanzaku_hi)


def draw_paper_flower(cv: Canvas, cx: int, cy: int, petal_hi: Color, petal_mid: Color, petal_sh: Color, center: Color) -> None:
    """Draw a fluffy 3x3 / 4x4 tissue-paper flower blossom."""
    cv.set(cx, cy - 1, petal_hi)
    cv.set(cx - 1, cy - 1, petal_hi)
    cv.set(cx + 1, cy - 1, petal_mid)
    cv.set(cx - 1, cy, petal_hi)
    cv.set(cx, cy, center)
    cv.set(cx + 1, cy, petal_mid)
    cv.set(cx - 1, cy + 1, petal_mid)
    cv.set(cx, cy + 1, petal_sh)
    cv.set(cx + 1, cy + 1, petal_sh)


# ==============================================================================
# 1. jp-j04-furin-tunnel-arch (64x48, 4x3, Class C)
# ==============================================================================
def gen_furin_tunnel_arch() -> None:
    cv = Canvas(4, 3)  # 64x48
    ced = PAL["cedar"]
    wd = PAL["wood"]
    st = PAL["stone"]
    sh = PAL["asphalt"][0]

    # Ground contact shadows ONLY under left & right pillar bases (center stays alpha=0!)
    cv.rect(4, 40, 15, 42, sh)
    cv.rect(4, 44, 16, 47, sh)
    cv.rect(49, 40, 60, 42, sh)
    cv.rect(48, 44, 60, 47, sh)

    # --- Left & Right 3/4 Shrine Lattice Pillar Bays (strictly vertical outer edges x=4 & x=59) ---
    # Rear posts sit directly behind in depth (visible via inner offset lattice bay & higher rear plinth y=38..41)
    for rear_x0 in (5, 55):
        cv.rect(rear_x0 - 1, 38, rear_x0 + 4, 41, st[2], outline=st[0])
        cv.hline(rear_x0, rear_x0 + 3, 38, st[4])
        for y in range(10, 38):
            cv.set(rear_x0, y, wd[0])
            cv.set(rear_x0 + 1, y, ced[2])
            cv.set(rear_x0 + 2, y, wd[2])
            cv.set(rear_x0 + 3, y, wd[0])

    # Lattice cross-bars inside left (x=5..12) and right (x=51..58) pillar bays
    for by in (18, 26, 34):
        cv.hline(5, 12, by, ced[3])
        cv.hline(5, 12, by + 1, wd[1])
        cv.hline(51, 58, by, ced[3])
        cv.hline(51, 58, by + 1, wd[1])

    # --- Overhead 3/4 cedar trellis canopy (x=3..60, y=2..14) ---
    # Rear beam (y=2..4)
    cv.hline(3, 60, 2, wd[0])
    cv.hline(3, 60, 3, ced[4])
    cv.hline(3, 60, 4, ced[2])

    # Recessed dark canopy shadow/rafter slots + front-to-back longitudinal rafters
    cv.rect(4, 5, 59, 10, wd[1])
    for rx in range(5, 59, 5):
        cv.vline(rx, 3, 11, ced[5])
        cv.vline(rx + 1, 3, 11, ced[3])
        cv.vline(rx + 2, 4, 11, wd[0])
    cv.hline(4, 59, 6, ced[4])
    cv.hline(4, 59, 9, ced[4])

    # Strictly vertical left & right top canopy eaves (zero trapezoid!)
    cv.vline(3, 2, 14, wd[0])
    cv.vline(4, 3, 13, ced[5])
    cv.vline(59, 3, 13, ced[2])
    cv.vline(60, 2, 14, wd[0])

    # Sparkling pastel glass furin domes visible through the overhead trellis rafters (y=4..11)
    rear_specs = [
        (8, PAL["pink"], PAL["white"][5], PAL["white"][6]),
        (13, PAL["blue"], PAL["pink"][4], PAL["pink"][5]),
        (18, PAL["glass"], PAL["pink"][4], PAL["pink"][5]),
        (23, PAL["pink"], PAL["coolwhite"][4], PAL["white"][6]),
        (28, PAL["yellow"], PAL["red"][4], PAL["white"][6]),
        (35, PAL["teal"], PAL["yellow"][4], PAL["yellow"][5]),
        (40, PAL["blue"], PAL["pink"][4], PAL["pink"][5]),
        (45, PAL["yellow"], PAL["teal"][4], PAL["teal"][5]),
        (50, PAL["red"], PAL["cream"][5], PAL["white"][6]),
        (55, PAL["glass"], PAL["blue"][4], PAL["blue"][5]),
    ]
    for cx, rmp, tc, thi in rear_specs:
        draw_furin(cv, cx, 4, rmp, tc, thi, string_len=1, sway=0, size="sm")

    # --- Front lintel beam (y=10..14) with 3/4 top edge & warm cedar front face ---
    cv.hline(3, 60, 10, ced[6])  # bright 3/4 top front bevel
    cv.hline(3, 60, 11, ced[4])
    cv.hline(3, 60, 12, ced[3])
    cv.hline(3, 60, 13, wd[2])
    cv.hline(3, 60, 14, wd[0])
    for bx in (8, 51):
        cv.rect(bx, 13, bx + 4, 16, ced[3], outline=wd[0])
        cv.hline(bx + 1, bx + 3, 13, ced[5])

    # --- Front pillars (depth-offset lower: y=11..46, x=9..13 on left, x=50..54 on right, plus outer front stiles) ---
    for px0 in (9, 50):
        # Front stone plinth base (y=42..46) showing 2px 3/4 top plane + front face
        cv.rect(px0 - 1, 42, px0 + 5, 43, st[5])
        cv.hline(px0 - 1, px0 + 5, 42, st[6])
        cv.rect(px0 - 1, 44, px0 + 5, 46, st[3], outline=st[0])
        cv.hline(px0, px0 + 4, 44, st[4])
        # Front cedar pillar shaft
        for y in range(11, 43):
            cv.set(px0, y, wd[0])
            cv.set(px0 + 1, y, ced[5])
            cv.set(px0 + 2, y, ced[4])
            cv.set(px0 + 3, y, ced[2])
            cv.set(px0 + 4, y, wd[0])
        # Shrine copper/gold band hardware (金具) on front posts
        for ky in (17, 36):
            cv.hline(px0 + 1, px0 + 3, ky, PAL["yellow"][4])
            cv.set(px0 + 1, ky, PAL["yellow"][5])
            cv.hline(px0 + 1, px0 + 3, ky + 1, PAL["yellow"][2])

    # --- Small central shrine wooden plaque ("風鈴") on the front lintel (x=28..35, y=9..15) ---
    cv.rect(28, 9, 35, 15, PAL["darkwood"][1], outline=wd[0])
    cv.rect(29, 10, 34, 14, PAL["cream"][5])
    cv.set(30, 11, PAL["navy"][1])
    cv.set(31, 11, PAL["navy"][1])
    cv.set(30, 13, PAL["navy"][2])
    cv.set(33, 11, PAL["red"][2])
    cv.set(33, 12, PAL["red"][2])
    cv.set(32, 13, PAL["red"][3])

    # --- Dense front row of sparkling glass furin across top arch (y=13..21, staying <= 21 in center!) ---
    front_arch_chimes = [
        (6, 13, PAL["pink"], PAL["white"][5], PAL["white"][6], "sm"),
        (15, 14, PAL["glass"], PAL["pink"][4], PAL["pink"][5], "sm"),
        (19, 13, PAL["red"], PAL["cream"][5], PAL["white"][6], "sm"),
        (23, 14, PAL["teal"], PAL["yellow"][4], PAL["yellow"][5], "sm"),
        (26, 13, PAL["blue"], PAL["coolwhite"][4], PAL["white"][6], "sm"),
        (37, 13, PAL["pink"], PAL["yellow"][4], PAL["yellow"][5], "sm"),
        (40, 14, PAL["glass"], PAL["blue"][4], PAL["blue"][5], "sm"),
        (44, 13, PAL["yellow"], PAL["pink"][4], PAL["pink"][5], "sm"),
        (48, 14, PAL["teal"], PAL["white"][5], PAL["white"][6], "sm"),
        (57, 13, PAL["blue"], PAL["pink"][4], PAL["pink"][5], "sm"),
    ]
    for cx, ty, rmp, tc, thi, sz in front_arch_chimes:
        draw_furin(cv, cx, ty, rmp, tc, thi, string_len=1, sway=1, size=sz)

    # --- Side vertical furin cascades flanking the pillars (x=6 & 14 on left, x=49 & 57 on right) ---
    # Small cedar outrigger pegs holding tiered chimes along the pillars
    for py, rmpL, rmpR in [
        (19, PAL["blue"], PAL["red"]),
        (26, PAL["pink"], PAL["glass"]),
        (33, PAL["teal"], PAL["yellow"]),
    ]:
        # Left outer & inner pillar chimes (stays within x<=16)
        cv.hline(6, 9, py, ced[3])
        draw_furin(cv, 6, py + 1, rmpL, PAL["cream"][5], PAL["white"][6], string_len=1, sway=0, size="sm")
        cv.hline(13, 15, py - 2, ced[4])
        draw_furin(cv, 15, py - 1, rmpR, PAL["pink"][4], PAL["pink"][5], string_len=1, sway=0, size="sm")

        # Right inner & outer pillar chimes (stays within x>=48)
        cv.hline(48, 50, py - 2, ced[4])
        draw_furin(cv, 48, py - 1, rmpL, PAL["yellow"][4], PAL["yellow"][5], string_len=1, sway=0, size="sm")
        cv.hline(54, 57, py, ced[3])
        draw_furin(cv, 57, py + 1, rmpR, PAL["coolwhite"][4], PAL["white"][6], string_len=1, sway=0, size="sm")

    # Guarantee clean 100% transparent walk-through portal in center (30px wide x 26px tall)
    cv.clear_rect(17, 22, 46, 47)
    cv.save("jp-j04-furin-tunnel-arch")


# ==============================================================================
# 2. jp-j04-furin-rack-wood (48x32, 3x2, Class C)
# ==============================================================================
def gen_furin_rack_wood() -> None:
    cv = Canvas(3, 2)  # 48x32
    ced = PAL["cedar"]
    wd = PAL["wood"]
    sh = PAL["asphalt"][0]

    # Ground contact shadow under rack base feet & bottom shelf
    cv.rect(4, 28, 44, 30, sh)
    cv.clear_rect(11, 29, 36, 30)  # open air gap under raised bottom shelf except under legs
    cv.hline(10, 38, 28, sh)

    # Rear support posts (x=5..6 and x=41..42, base y=27, shaded darker for 3/4 depth)
    for rx in (5, 41):
        cv.vline(rx, 6, 27, wd[0])
        cv.vline(rx + 1, 6, 27, ced[2])
        cv.vline(rx + 2, 6, 27, wd[1])

    # Bottom souvenir shelf plank (3/4 top surface at y=25..28, leaving clean open air below chimes!)
    cv.rect(6, 25, 41, 27, ced[4], outline=wd[0])
    cv.hline(7, 40, 26, ced[5])
    cv.hline(7, 40, 28, wd[0])

    # Compact gift-boxed furin boxes resting low on the bottom shelf (y=24..26, clear of tanzaku tips!)
    for bx, bcol, rcol in [
        (12, PAL["cream"], PAL["red"][3]),
        (20, PAL["coolwhite"], PAL["blue"][3]),
        (29, PAL["cream"], PAL["teal"][3]),
    ]:
        cv.rect(bx, 24, bx + 4, 26, bcol[4], outline=wd[1])
        cv.hline(bx + 1, bx + 3, 24, bcol[5])
        cv.vline(bx + 2, 24, 26, rcol)  # gift ribbon

    # Front support posts (x=8..10 and x=37..39, extending lower to y=29) + mortised base feet
    for fx, foot_x0 in ((8, 4), (37, 36)):
        cv.rect(foot_x0, 27, foot_x0 + 7, 29, ced[3], outline=wd[0])
        cv.hline(foot_x0 + 1, foot_x0 + 6, 27, ced[5])
        for y in range(7, 29):
            cv.set(fx, y, wd[0])
            cv.set(fx + 1, y, ced[5])
            cv.set(fx + 2, y, ced[3])
            cv.set(fx + 3, y, wd[0])

    # Top 3/4 slatted cedar sun-canopy roof (x=2..45, y=1..8) — 5px deep visible top roof plane!
    cv.rect(2, 1, 45, 6, ced[4], outline=wd[0])
    cv.hline(3, 44, 2, ced[3])
    cv.hline(3, 44, 3, ced[4])
    cv.hline(3, 44, 4, ced[5])
    cv.hline(3, 44, 5, ced[6])  # bright front bevel
    for sx in range(5, 44, 4):
        cv.vline(sx, 2, 5, ced[2])  # roof slat seams
    # Front eave fascia & shadow
    cv.hline(2, 45, 7, wd[2])
    cv.hline(2, 45, 8, wd[0])

    # Upper rear hanging bar (y=8) + Rear row of 4 pastel furin chimes
    cv.hline(7, 40, 8, ced[2])
    rear_chimes = [
        (15, PAL["blue"], PAL["coolwhite"][4], PAL["white"][6]),
        (21, PAL["pink"], PAL["pink"][4], PAL["pink"][5]),
        (27, PAL["glass"], PAL["yellow"][4], PAL["yellow"][5]),
        (33, PAL["red"], PAL["cream"][5], PAL["white"][6]),
    ]
    for cx, rmp, tc, thi in rear_chimes:
        draw_furin(cv, cx, 8, rmp, tc, thi, string_len=1, sway=0, size="sm")

    # Front mid hanging bar (y=11) + Prominent front row of 5 detailed Edo glass furin (tanzaku ends at y=21!)
    cv.hline(9, 39, 11, ced[5])
    cv.hline(9, 39, 12, wd[1])
    front_chimes = [
        (13, PAL["red"], PAL["cream"][5], PAL["white"][6]),       # Red goldfish furin
        (18, PAL["glass"], PAL["blue"][4], PAL["coolwhite"][5]),  # Clear sky furin
        (23, PAL["blue"], PAL["pink"][4], PAL["pink"][5]),        # Cobalt morning-glory furin
        (28, PAL["teal"], PAL["yellow"][4], PAL["yellow"][5]),    # Emerald bamboo furin
        (33, PAL["pink"], PAL["white"][5], PAL["white"][6]),      # Sakura glass furin
    ]
    for cx, rmp, tc, thi in front_chimes:
        draw_furin(cv, cx, 12, rmp, tc, thi, string_len=1, sway=1, size="md")

    # Hanging vertical wooden shop fuda sign on left outer eave ("江戸風鈴")
    cv.rect(2, 9, 6, 18, PAL["cream"][5], outline=wd[0])
    cv.vline(3, 10, 17, PAL["cream"][6])
    for sy in (11, 13, 15, 16):
        cv.set(4, sy, PAL["navy"][1])
    cv.set(4, 10, PAL["red"][3])

    cv.save("jp-j04-furin-rack-wood")


# ==============================================================================
# 3. jp-j04-uchiwa-stand (32x32, 2x2, Class A)
# ==============================================================================
def draw_uchiwa(
    cv: Canvas,
    cx: int,
    cy: int,
    bg_hi: Color,
    bg_mid: Color,
    rim: Color,
    motif: str,
    handle_h: int = 4,
) -> None:
    """Draw a round 7x7 Japanese uchiwa paper fan with bamboo handle and painted summer motif."""
    # Bamboo handle sticking down into rack slot
    for hy in range(cy + 3, cy + 3 + handle_h):
        cv.set(cx, hy, PAL["straw"][4])
        cv.set(cx + 1, hy, PAL["cedar"][2])

    # Round fan silhouette (radius ~3.4 -> 7x7 pixel disc)
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if abs(dx) == 3 and abs(dy) == 3:
                continue
            px, py = cx + dx, cy + dy
            is_edge = (abs(dx) == 3 or abs(dy) == 3 or (abs(dx) == 2 and abs(dy) == 2))
            if is_edge:
                cv.set(px, py, rim)
            else:
                cv.set(px, py, bg_hi if (dx + dy <= 0) else bg_mid)

    # Fan neck binding (まど)
    cv.set(cx, cy + 3, PAL["straw"][5])

    # Painted summer festival motifs
    if motif == "hanabi":
        cv.set(cx, cy, PAL["yellow"][5])
        cv.set(cx - 1, cy - 1, PAL["orange"][4])
        cv.set(cx + 1, cy - 1, PAL["pink"][4])
        cv.set(cx - 1, cy + 1, PAL["pink"][5])
        cv.set(cx + 1, cy + 1, PAL["yellow"][4])
        cv.set(cx, cy - 2, PAL["coolwhite"][5])
    elif motif == "kingyo":
        # Red goldfish + pale aqua ripple
        cv.set(cx - 1, cy, PAL["red"][3])
        cv.set(cx, cy, PAL["red"][4])
        cv.set(cx + 1, cy - 1, PAL["red"][2])
        cv.set(cx + 1, cy + 1, PAL["teal"][4])
        cv.set(cx - 1, cy - 1, PAL["teal"][5])
    elif motif == "asagao":
        # Morning glory blossom + green leaf
        cv.set(cx - 1, cy - 1, PAL["blue"][4])
        cv.set(cx, cy - 1, PAL["pink"][3])
        cv.set(cx - 1, cy, PAL["pink"][4])
        cv.set(cx, cy, PAL["white"][6])
        cv.set(cx + 1, cy + 1, PAL["foliage"][4])
    elif motif == "wave":
        cv.hline(cx - 1, cx + 1, cy + 1, PAL["blue"][3])
        cv.set(cx - 1, cy, PAL["white"][6])
        cv.set(cx + 1, cy - 1, PAL["red"][3])  # red sun dot
    elif motif == "matsuri":
        # Bold white '祭' dot emblem on crimson
        cv.set(cx, cy - 1, PAL["white"][6])
        cv.hline(cx - 1, cx + 1, cy, PAL["white"][6])
        cv.set(cx, cy + 1, PAL["yellow"][5])


def gen_uchiwa_stand() -> None:
    cv = Canvas(2, 2)  # 32x32
    ced = PAL["cedar"]
    wd = PAL["wood"]
    sh = PAL["asphalt"][0]

    # Contact shadow (bottom-right)
    cv.rect(4, 28, 29, 30, sh)

    # --- Class A 3/4 Wooden Display Box Stand (x=3..27, y=14..29) ---
    # Strict vertical left/right walls, 6px deep 3/4 top plane (y=14..19), 1px front bevel (y=19),
    # 1px eave shadow (y=20), vertical front cabinet body (y=21..29)
    cv.rect(3, 14, 27, 29, ced[3], outline=wd[0])

    # 6px deep 3/4 top counter surface (y=14..19)
    cv.rect(4, 15, 26, 18, ced[5])
    cv.hline(4, 26, 15, ced[4])
    cv.hline(4, 26, 19, ced[6])  # crisp 1px front top highlight edge
    # Two dark horizontal display slots cut into the 3/4 top surface
    cv.hline(6, 24, 16, wd[0])
    cv.hline(6, 24, 18, wd[1])

    # 1px eave shadow directly beneath top overhang
    cv.hline(4, 26, 20, wd[1])

    # Front vertical face (y=21..28): cedar framing + festive red/white matsuri apron & plaque
    cv.rect(4, 21, 26, 28, ced[3])
    cv.vline(4, 21, 28, ced[4])  # left sun-lit stile
    cv.vline(26, 21, 28, ced[2])  # right shaded stile

    # Festive kohaku (red & white) shop bunting across upper front + wooden plaque
    for x in range(5, 26):
        band_col = PAL["red"][3] if ((x - 5) // 2) % 2 == 0 else PAL["white"][5]
        cv.set(x, 21, band_col)
        cv.set(x, 22, PAL["red"][2] if band_col == PAL["red"][3] else PAL["white"][3])

    # Center wooden shop plaque ("うちわ") on front panel
    cv.rect(9, 23, 21, 27, PAL["cream"][5], outline=wd[1])
    cv.hline(10, 20, 24, PAL["cream"][6])
    for px in (11, 14, 17, 19):
        cv.set(px, 25, PAL["navy"][1])
    cv.set(14, 24, PAL["red"][3])

    # --- Back row of 4 colorful round uchiwa fans rising from rear slot (y=16) ---
    draw_uchiwa(cv, 7, 7, PAL["navy"][2], PAL["navy"][1], PAL["navy"][0], "hanabi", handle_h=7)
    draw_uchiwa(cv, 13, 6, PAL["cream"][6], PAL["cream"][4], PAL["red"][2], "kingyo", handle_h=8)
    draw_uchiwa(cv, 19, 6, PAL["coolwhite"][5], PAL["blue"][4], PAL["blue"][1], "wave", handle_h=8)
    draw_uchiwa(cv, 24, 7, PAL["red"][4], PAL["red"][2], PAL["red"][0], "matsuri", handle_h=7)

    # --- Front staggered row of 3 uchiwa fans rising from front slot (y=18) ---
    draw_uchiwa(cv, 9, 11, PAL["white"][6], PAL["pink"][5], PAL["pink"][1], "asagao", handle_h=5)
    draw_uchiwa(cv, 16, 11, PAL["navy"][3], PAL["navy"][1], PAL["kuro"][1], "hanabi", handle_h=5)
    draw_uchiwa(cv, 22, 11, PAL["teal"][5], PAL["teal"][3], PAL["teal"][1], "kingyo", handle_h=5)

    # Neat pair of folded sensu fans resting diagonally on front-right of 3/4 top ledge
    cv.line(21, 18, 25, 17, PAL["yellow"][5])
    cv.line(21, 19, 25, 18, PAL["red"][3])

    cv.save("jp-j04-uchiwa-stand")


# ==============================================================================
# 4. jp-j04-happi-coat-rack (32x32, 2x2, Class C)
# ==============================================================================
def gen_happi_coat_rack() -> None:
    cv = Canvas(2, 2)  # 32x32
    ced = PAL["cedar"]
    wd = PAL["wood"]
    nv = PAL["navy"]
    rd = PAL["red"]
    wh = PAL["white"]
    sh = PAL["asphalt"][0]

    # Contact shadows under left & right trestle feet + soft bar shadow
    cv.rect(3, 27, 9, 30, sh)
    cv.rect(23, 27, 29, 30, sh)
    cv.hline(8, 24, 29, sh)

    # --- Class C Wooden Garment Rack with 3/4 Depth-Offset Trestle Feet ---
    # Rear leg posts (x=4..5 and x=25..26, stopping at y=27)
    for rx in (4, 25):
        cv.vline(rx, 4, 27, wd[0])
        cv.vline(rx + 1, 4, 27, ced[2])

    # Bottom slatted accessory shelf (3/4 top surface at y=25..27)
    cv.rect(5, 25, 26, 27, ced[4], outline=wd[0])
    cv.hline(6, 25, 25, ced[5])
    # Folded white sarashi cloth & coiled obi belts resting on bottom shelf
    cv.rect(9, 23, 14, 25, wh[5], outline=wh[2])
    cv.hline(10, 13, 23, wh[6])
    cv.rect(17, 23, 21, 25, nv[3], outline=nv[0])
    cv.hline(18, 20, 24, rd[3])

    # Front leg posts (x=6..7 and x=23..24, coming forward/down to y=29) + trestle shoe feet
    for fx, tx0 in ((6, 3), (23, 22)):
        cv.rect(tx0, 27, tx0 + 5, 29, ced[3], outline=wd[0])
        cv.hline(tx0 + 1, tx0 + 4, 27, ced[5])
        cv.vline(fx, 4, 28, wd[0])
        cv.vline(fx + 1, 4, 28, ced[5])
        cv.vline(fx + 2, 4, 28, wd[0])

    # Top horizontal cedar hanger pole (x=1..30, y=3..5) with protruding peg ends
    cv.hline(1, 30, 3, wd[0])
    cv.hline(1, 30, 4, ced[5])
    cv.hline(1, 30, 5, ced[2])
    cv.set(1, 4, ced[6])
    cv.set(30, 4, ced[3])

    # Wooden coat hangers under bar
    for hx in (11, 20):
        cv.set(hx, 5, PAL["steel"][5])  # metal hook
        cv.line(hx - 3, 7, hx, 6, PAL["straw"][4])
        cv.line(hx, 6, hx + 3, 7, PAL["straw"][3])

    # --- Left Jacket: Indigo Matsuri Happi (x=5..15, y=7..22) ---
    # Wide kimono sleeves (x=5..7 and x=14..15, y=8..15)
    cv.rect(5, 8, 7, 15, nv[2], outline=nv[0])
    cv.vline(6, 8, 14, nv[3])
    cv.rect(14, 8, 15, 15, nv[1], outline=nv[0])
    # Main indigo torso (x=7..14, y=7..22)
    cv.rect(7, 7, 14, 22, nv[2], outline=nv[0])
    cv.vline(8, 8, 20, nv[3])
    cv.vline(9, 8, 19, nv[4])  # fabric fold highlight
    cv.vline(13, 8, 20, nv[1])
    # Red-and-white checkered V-collar lapel (襟) down front center
    for cy_off, lx in enumerate([9, 10, 10, 11, 11]):
        y = 7 + cy_off
        col = rd[3] if cy_off % 2 == 0 else wh[6]
        cv.set(lx, y, col)
        cv.set(12 - (lx - 9), y, wh[6] if col == rd[3] else rd[3])
    cv.vline(10, 12, 21, PAL["kuro"][1])  # front placket seam
    cv.vline(11, 12, 21, rd[3])
    # White & sky-blue wave motif (青海波/波) along bottom hem (y=19..21)
    for wx in range(8, 14):
        cv.set(wx, 20, wh[5] if wx % 2 == 0 else PAL["blue"][4])
        cv.set(wx, 21, PAL["blue"][4] if wx % 2 == 0 else nv[3])

    # --- Right Jacket: Crimson '祭' Happi (x=15..26, y=7..22, turned showing back crest!) ---
    # Wide sleeves (x=15..17 and x=24..26, y=8..15)
    cv.rect(15, 8, 17, 15, rd[3], outline=rd[0])
    cv.vline(16, 8, 14, rd[4])
    cv.rect(24, 8, 26, 15, rd[1], outline=rd[0])
    # Main crimson back torso (x=17..24, y=7..22)
    cv.rect(17, 7, 24, 22, rd[2], outline=rd[0])
    cv.vline(18, 8, 20, rd[4])
    cv.vline(19, 8, 19, rd[3])
    cv.vline(23, 8, 20, rd[1])
    # Dark kuro collar band at neck
    cv.hline(19, 22, 7, PAL["kuro"][1])
    # Bold round white circle medallion crest with symmetrical '祭' motif on the back (x=18..22, y=10..14)
    cv.hline(19, 21, 10, wh[6])
    cv.rect(18, 11, 22, 13, wh[6])
    cv.hline(19, 21, 14, wh[5])
    # Symmetrical crimson '祭' pixel glyph inside round white crest
    cv.hline(19, 21, 11, rd[2])
    cv.set(20, 12, rd[1])
    cv.set(19, 13, rd[2])
    cv.set(21, 13, rd[2])
    # White/gold geometric Ichimatsu hem band (y=20..21)
    for wx in range(18, 24):
        cv.set(wx, 20, wh[6] if wx % 2 == 0 else PAL["yellow"][4])
        cv.set(wx, 21, rd[1] if wx % 2 == 0 else wh[5])

    # --- Twisted Kohaku Hachimaki Headbands hanging from left & right bar pegs ---
    # Left peg hachimaki (x=1..3, y=5..13)
    for hy in range(5, 13):
        cv.set(2, hy, wh[6] if hy % 2 == 0 else rd[3])
        if hy in (7, 8, 9):
            cv.set(3, hy, rd[4] if hy % 2 == 0 else wh[5])
    # Right peg hachimaki (x=28..30, y=5..13)
    for hy in range(5, 13):
        cv.set(29, hy, rd[3] if hy % 2 == 0 else wh[6])
        if hy in (7, 8, 9):
            cv.set(28, hy, wh[5] if hy % 2 == 0 else rd[4])

    cv.save("jp-j04-happi-coat-rack")


# ==============================================================================
# 5. jp-j04-yukata-display (32x48, 2x3, Class C)
# ==============================================================================
def gen_yukata_display() -> None:
    cv = Canvas(2, 3)  # 32x48
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    nv = PAL["navy"]
    rd = PAL["red"]
    yl = PAL["yellow"]
    pk = PAL["pink"]
    wh = PAL["white"]
    sh = PAL["asphalt"][0]

    # Contact shadows under left & right 3/4 cross-footed iko lacquer bases
    cv.rect(3, 43, 10, 46, sh)
    cv.rect(22, 43, 29, 46, sh)
    cv.hline(9, 24, 45, sh)

    # --- Traditional Lacquered Ikō (衣桁) Kimono Stand Frame ---
    # 3/4 cross-feet at bottom (rear foot y=41, front foot y=45)
    for side_x, fx0 in ((5, 3), (26, 23)):
        # Rear foot (darker)
        cv.rect(fx0, 41, fx0 + 4, 42, dw[2], outline=dw[0])
        # Diagonal shoe block connecting rear to front foot
        cv.rect(fx0 + 1, 42, fx0 + 5, 45, dw[3], outline=dw[0])
        cv.hline(fx0 + 2, fx0 + 4, 43, dw[4])
        # Vertical lacquer side post (y=5..43)
        cv.vline(side_x - 1, 5, 43, dw[0])
        cv.vline(side_x, 5, 43, dw[4])
        cv.vline(side_x + 1, 5, 43, dw[2])

    # Lower horizontal lacquer stretcher bar (y=41..42, visible below yukata hem)
    cv.hline(5, 26, 41, dw[4])
    cv.hline(5, 26, 42, dw[0])

    # Top wide horizontal ikō bar (x=1..30, y=4..6) with upward curved finials & gold metal fittings
    cv.hline(2, 29, 4, dw[0])
    cv.hline(2, 29, 5, dw[5])
    cv.hline(2, 29, 6, dw[2])
    # Upward curved finials at x=1..2 and x=29..30
    cv.set(1, 3, yl[4])
    cv.set(1, 4, dw[4])
    cv.set(30, 3, yl[3])
    cv.set(30, 4, dw[3])
    # Engraved gold corner fittings (錺金具)
    for gx in (4, 5, 26, 27):
        cv.set(gx, 5, yl[5])
        cv.set(gx, 8, yl[4])

    # --- Graceful Navy-and-Gold Firework Yukata Draped on the Ikō ---
    # Left long hanging kimono sleeve (袂 tamoto: x=3..9, y=6..23, rounded outer bottom corner)
    cv.rect(3, 6, 9, 22, nv[2], outline=nv[0])
    cv.set(3, 22, CLEAR)  # traditional rounded sleeve bottom corner!
    cv.set(4, 22, nv[0])
    cv.set(4, 23, nv[0])
    cv.hline(5, 8, 23, nv[0])
    cv.hline(5, 8, 22, nv[1])
    cv.vline(4, 7, 20, nv[4])  # sun-lit outer sleeve drape
    cv.vline(5, 7, 21, nv[3])
    cv.vline(8, 7, 21, nv[1])
    # Open left sleeve cuff showing soft sakura-pink juban lining
    cv.vline(3, 8, 14, pk[4])
    cv.vline(3, 15, 16, wh[5])

    # Right long hanging kimono sleeve (x=22..28, y=6..23, rounded outer bottom corner)
    cv.rect(22, 6, 28, 22, nv[2], outline=nv[0])
    cv.set(28, 22, CLEAR)
    cv.set(27, 22, nv[0])
    cv.set(27, 23, nv[0])
    cv.hline(23, 26, 23, nv[0])
    cv.hline(23, 26, 22, nv[1])
    cv.vline(23, 7, 20, nv[3])
    cv.vline(26, 7, 21, nv[1])
    cv.vline(28, 8, 14, pk[3])
    cv.vline(28, 15, 16, wh[4])

    # Central yukata body & long skirt (x=10..21, y=6..39)
    cv.rect(10, 6, 21, 39, nv[2], outline=nv[0])
    # Vertical cylindrical fabric folds
    cv.vline(11, 7, 38, nv[3])
    cv.vline(12, 7, 38, nv[4])
    cv.vline(15, 13, 38, nv[3])
    cv.vline(18, 13, 38, nv[1])
    cv.vline(20, 7, 38, nv[1])

    # Overlapping V-neck kimono collar (右前: left side overlaps over right from viewer's perspective!)
    # White hadajuban under-collar + lighter indigo outer eri collar
    cv.rect(13, 5, 18, 7, dw[1])  # neck opening above collar
    cv.line(12, 6, 16, 14, wh[6])
    cv.line(19, 6, 16, 12, wh[5])
    cv.line(11, 6, 16, 16, nv[4])
    cv.line(20, 6, 16, 13, nv[3])
    # Diagonal okumi front overlap seam down the skirt
    cv.vline(17, 24, 38, nv[0])
    cv.vline(16, 24, 38, nv[3])

    # --- Crimson & Gold Brocade Obi Sash (x=10..21, y=16..23) ---
    cv.rect(10, 16, 21, 23, rd[2], outline=rd[0])
    cv.hline(11, 20, 17, rd[4])
    cv.hline(11, 20, 18, rd[3])
    cv.hline(11, 20, 21, rd[1])
    # Pale pink obiaage peek at top of obi
    cv.hline(12, 19, 16, pk[4])
    # Decorative gold & white obijime cord + central floral obidome clasp
    cv.hline(11, 20, 19, wh[5])
    cv.hline(11, 20, 20, yl[3])
    cv.set(15, 19, yl[5])
    cv.set(16, 19, pk[5])
    cv.set(15, 20, yl[4])

    # --- Sparkling Gold & Sakura Firework Motifs (花火) on Sleeves & Skirt ---
    # Left sleeve firework
    cv.set(6, 12, yl[5])
    cv.set(5, 11, yl[4])
    cv.set(7, 11, pk[4])
    cv.set(5, 13, pk[5])
    cv.set(7, 13, PAL["orange"][4])
    cv.set(6, 17, PAL["coolwhite"][5])
    cv.set(7, 18, yl[4])

    # Right sleeve firework
    cv.set(25, 13, yl[5])
    cv.set(24, 12, pk[4])
    cv.set(26, 12, yl[4])
    cv.set(24, 14, PAL["orange"][4])
    cv.set(26, 14, pk[5])
    cv.set(24, 18, yl[4])

    # Lower skirt large golden hanabi burst (cx=13, cy=28) & sakura burst (cx=18, cy=33)
    cv.set(13, 28, wh[6])
    for dx, dy, col in [
        (-1, 0, yl[5]), (1, 0, yl[5]), (0, -1, yl[5]), (0, 1, yl[5]),
        (-2, -1, PAL["orange"][4]), (2, -1, pk[4]), (-1, 2, pk[5]), (2, 1, yl[4]),
        (0, -2, PAL["coolwhite"][5]), (-2, 1, yl[3]),
    ]:
        cv.set(13 + dx, 28 + dy, col)

    cv.set(18, 34, yl[5])
    for dx, dy, col in [
        (-1, -1, pk[5]), (1, -1, yl[4]), (-1, 1, yl[4]), (1, 1, pk[4]),
        (0, -2, wh[5]), (0, 2, PAL["orange"][4]),
    ]:
        cv.set(18 + dx, 34 + dy, col)

    # Subtle ankle wave dots near hem
    for hx in (11, 13, 15, 19):
        cv.set(hx, 37, PAL["blue"][5])
    # Padded裾 hem trim
    cv.hline(11, 20, 38, rd[3])

    cv.save("jp-j04-yukata-display")


# ==============================================================================
# 6. jp-j04-geta-sandal-rack (32x32, 2x2, Class A)
# ==============================================================================
def draw_geta_pair(
    cv: Canvas,
    x0: int,
    y0: int,
    wood_hi: Color,
    wood_mid: Color,
    wood_sh: Color,
    thong_hi: Color,
    thong_sh: Color,
) -> None:
    """Draw a pair of 3/4 Japanese wooden geta clogs (each 3x5px, pair 7x5px) with V-shaped hanao."""
    for shoe in (0, 1):
        sx = x0 + shoe * 4
        # Wooden rectangular/rounded clog block
        cv.rect(sx, y0, sx + 2, y0 + 3, wood_mid)
        cv.hline(sx, sx + 2, y0, wood_hi)
        cv.set(sx, y0 + 1, wood_hi)
        # Front edge + two wooden geta teeth shadow underneath
        cv.hline(sx, sx + 2, y0 + 4, wood_sh)
        # Vibrant V-shaped cloth hanao thong (front toe knot at y0+1, side straps at y0+2..3)
        cv.set(sx + 1, y0 + 1, thong_hi)
        cv.set(sx, y0 + 2, thong_hi)
        cv.set(sx + 2, y0 + 2, thong_sh)


def gen_geta_sandal_rack() -> None:
    cv = Canvas(2, 2)  # 32x32
    ced = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    sh = PAL["asphalt"][0]

    # Contact shadow
    cv.rect(4, 28, 29, 30, sh)

    # --- Class A 3/4 Wooden Display Shelf Cabinet (x=3..27, y=3..29) ---
    # Strict vertical side walls, 6px deep 3/4 top shelf plane (y=3..8), 1px front bevel (y=8),
    # 1px eave shadow (y=9), two recessed interior display tiers!
    cv.rect(3, 3, 27, 29, ced[3], outline=wd[0])

    # 6px deep 3/4 Top Shelf Plane (y=3..8)
    cv.rect(4, 4, 26, 7, ced[5])
    cv.hline(4, 26, 4, ced[4])
    cv.hline(4, 26, 8, ced[6])  # bright 1px front edge
    cv.hline(4, 26, 9, wd[1])   # 1px underside eave shadow

    # Left & right vertical cabinet stiles (2px thick solid cedar)
    cv.rect(4, 9, 5, 28, ced[4])
    cv.rect(25, 9, 26, 28, ced[2])

    # Recessed Shelf Cavities:
    # Tier 2 cavity (y=10..17) + middle shelf 3/4 board (y=17..19)
    cv.rect(6, 10, 24, 16, dw[1])
    cv.hline(6, 24, 15, ced[3])  # visible shelf floor depth
    cv.hline(6, 24, 16, ced[4])
    cv.hline(5, 25, 17, ced[6])  # middle shelf front edge
    cv.hline(5, 25, 18, wd[1])

    # Tier 3 cavity (y=19..25) + bottom plinth shelf (y=25..28)
    cv.rect(6, 19, 24, 25, dw[1])
    cv.hline(6, 24, 24, ced[3])
    cv.hline(6, 24, 25, ced[4])
    cv.hline(4, 26, 26, ced[5])  # bottom shelf front edge
    cv.hline(4, 26, 27, ced[2])
    cv.hline(4, 26, 28, wd[1])

    # --- 6 Pairs of Colorful Geta Clogs across the 3 tiers! ---
    # Top 3/4 surface (y=3..8):
    # Pair 1 (left): Warm paulownia wood + vibrant crimson hanao
    draw_geta_pair(cv, 7, 3, ced[6], ced[4], wd[1], PAL["red"][4], PAL["red"][2])
    # Pair 2 (right): Black-lacquered kuro geta + sakura pink hanao
    draw_geta_pair(cv, 17, 3, PAL["kuro"][3], PAL["kuro"][1], dw[0], PAL["pink"][5], PAL["pink"][3])

    # Middle shelf (y=12..16):
    # Pair 3 (left): Natural hinoki cream wood + indigo blue hanao
    draw_geta_pair(cv, 7, 12, PAL["cream"][6], PAL["cream"][4], ced[2], PAL["blue"][5], PAL["navy"][3])
    # Pair 4 (right): Cedar wood + sunset vermilion-orange hanao
    draw_geta_pair(cv, 17, 12, ced[6], ced[4], wd[1], PAL["orange"][5], PAL["red"][3])

    # Bottom shelf (y=21..25):
    # Pair 5 (left): Dark lacquer geta + golden-yellow hanao
    draw_geta_pair(cv, 7, 21, dw[4], dw[2], dw[0], PAL["yellow"][5], PAL["yellow"][3])
    # Pair 6 (right): Pale cedar geta + emerald-teal hanao
    draw_geta_pair(cv, 17, 21, PAL["cream"][5], ced[5], wd[1], PAL["teal"][5], PAL["teal"][3])

    # Crisp tiny white price tags hanging on front shelf edges
    cv.rect(14, 8, 15, 9, PAL["white"][6])
    cv.rect(14, 17, 15, 18, PAL["white"][6])

    cv.save("jp-j04-geta-sandal-rack")


# ==============================================================================
# 7. jp-j04-kasa-umbrella-st (32x32, 2x2, Class C)
# ==============================================================================
def gen_kasa_umbrella_st() -> None:
    cv = Canvas(2, 2)  # 32x32
    ced = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    rd = PAL["red"]
    cr = PAL["cream"]
    sh = PAL["asphalt"][0]

    # Ground contact shadow under wooden stand & open parasol overhang
    cv.rect(5, 27, 26, 30, sh)

    # --- Class C Wooden Lattice Umbrella Stand (x=4..20, y=16..29) ---
    # Solid darkwood drip-tray base (y=26..29) with 3/4 depth
    cv.rect(4, 26, 20, 29, dw[3], outline=dw[0])
    cv.hline(5, 19, 26, dw[5])

    # Rear posts (y=16..26, x=5 and x=18)
    cv.vline(5, 16, 26, wd[1])
    cv.vline(18, 16, 26, wd[1])

    # Dark interior cavity behind lattice
    cv.rect(6, 17, 18, 25, dw[0])

    # Folded Wagasa Parasols inserted upright into the lattice slots (drawn before front lattice bars!)
    # 1. Left folded Crimson Janome Wagasa (x=6..8, y=7..25)
    cv.set(7, 6, PAL["kuro"][1])  # topろくろ cap
    cv.rect(6, 7, 8, 22, rd[3], outline=rd[0])
    cv.vline(6, 8, 21, rd[4])
    cv.hline(6, 8, 12, cr[6])  # white janome bullseye band when folded!
    cv.hline(6, 8, 13, cr[4])
    cv.vline(7, 22, 25, PAL["straw"][4])  # bamboo handle inside stand

    # 2. Center-left folded Cream/Kinari Oiled-Paper Wagasa (x=9..11, y=9..25)
    cv.set(10, 8, PAL["kuro"][1])
    cv.rect(9, 9, 11, 23, cr[5], outline=wd[1])
    cv.vline(9, 10, 22, cr[6])
    cv.hline(9, 11, 14, rd[3])  # red accent stripe
    cv.vline(10, 23, 25, PAL["straw"][3])

    # 3. Center-right folded Edo Plum-Purple Wagasa (x=12..14, y=10..25)
    cv.set(13, 9, PAL["kuro"][1])
    cv.rect(12, 10, 14, 23, PAL["pink"][2], outline=PAL["ink"][0])
    cv.vline(12, 11, 22, PAL["pink"][3])
    cv.vline(14, 11, 22, PAL["rooftile"][1])
    cv.hline(12, 14, 15, cr[5])

    # Diagonal bamboo pole of the open wagasa extending down into the right slot of the stand!
    cv.line(20, 11, 16, 25, PAL["straw"][4])
    cv.line(21, 11, 17, 25, wd[2])

    # Front 3/4 rim & front lattice bars of the wooden stand (overlapping the inserted umbrella shafts!)
    # 4px deep 3/4 top rectangular rim (y=15..18)
    cv.hline(4, 20, 15, wd[0])
    cv.hline(5, 19, 16, ced[4])  # rear top rim bar
    cv.vline(4, 15, 28, wd[0])
    cv.vline(5, 16, 27, ced[5])  # front-left corner post
    cv.vline(19, 16, 27, ced[3])  # front-right corner post
    cv.vline(20, 15, 28, wd[0])
    cv.hline(4, 20, 18, ced[6])  # front top rim highlight
    cv.hline(4, 20, 19, wd[1])   # front rim underside
    # Middle horizontal front lattice slat & center vertical divider
    cv.hline(5, 19, 23, ced[4])
    cv.hline(5, 19, 24, wd[1])
    cv.vline(12, 18, 26, ced[4])

    # --- Spectacular Open 3/4 Janome Wagasa Parasol Canopy (cx=21, cy=9, rx=9, ry=7) ---
    cx, cy = 21, 9
    rx, ry = 9.2, 6.8
    for y in range(2, 17):
        for x in range(11, 31):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                dist = math.sqrt(d2)
                # Lighting bias from top-left
                lit = (dx + dy) < -0.15
                shade = (dx + dy) > 0.35
                if dist > 0.88:
                    # Scalloped dark crimson/lacquer outer edge
                    cv.set(x, y, rd[0] if shade else rd[1])
                elif 0.46 <= dist <= 0.68:
                    # Classic Janome (蛇の目) cream-white concentric ring!
                    cv.set(x, y, cr[6] if lit else (cr[4] if shade else cr[5]))
                else:
                    # Rich crimson & Edo plum oiled paper
                    cv.set(x, y, rd[4] if lit else (rd[2] if shade else rd[3]))

    # Delicate radial bamboo rib spokes radiating from off-center 3/4 apex hub (hx=21, hy=8)
    hx, hy = 21, 8
    spoke_tips = [
        (13, 7), (15, 4), (19, 3), (23, 3), (27, 5),
        (29, 9), (28, 13), (24, 15), (19, 15), (15, 13),
    ]
    for tx, ty in spoke_tips:
        # Step along spoke and tint slightly darker along rib lines without breaking janome ring readability
        steps = max(abs(tx - hx), abs(ty - hy))
        for s in range(1, steps):
            px = round(hx + (tx - hx) * s / steps)
            py = round(hy + (ty - hy) * s / steps)
            cur = cv.get(px, py)
            if cur in (cr[4], cr[5], cr[6]):
                cv.set(px, py, cr[3])
            elif cur != CLEAR:
                cv.set(px, py, rd[1])

    # Central lacquered rokuro hub cap + gold finial dot
    cv.rect(hx - 1, hy - 1, hx + 1, hy + 1, PAL["kuro"][1])
    cv.set(hx, hy, PAL["yellow"][5])

    cv.save("jp-j04-kasa-umbrella-st")


# ==============================================================================
# 8. jp-j04-mask-display-bd (32x32, 2x2, Class B)
# ==============================================================================
def gen_mask_display_bd() -> None:
    cv = Canvas(2, 2)  # 32x32
    dw = PAL["darkwood"]
    ced = PAL["cedar"]
    wd = PAL["wood"]
    wh = PAL["white"]
    rd = PAL["red"]
    pk = PAL["pink"]
    bl = PAL["blue"]
    yl = PAL["yellow"]
    sh = PAL["asphalt"][0]

    # Contact shadow
    cv.rect(3, 28, 29, 30, sh)

    # --- Class B Structure: Heavy 3/4 Lower Pedestal Box + Slim Vertical Framed Board + 3/4 Top Cap ---
    # 1. Heavy 3/4 Lower Base Pedestal (x=2..28, y=22..29) with 3px visible 3/4 top ledge (y=22..24)
    cv.rect(2, 22, 28, 29, dw[3], outline=dw[0])
    cv.rect(3, 22, 27, 24, ced[4])
    cv.hline(3, 27, 24, ced[6])  # crisp front ledge highlight
    cv.hline(3, 27, 25, dw[1])   # eave shadow
    # Festive red & white pleated skirt trim along pedestal front (y=26..28)
    for x in range(3, 28):
        c_top = rd[3] if ((x - 3) // 2) % 2 == 0 else wh[5]
        c_bot = rd[2] if c_top == rd[3] else wh[3]
        cv.set(x, 26, c_top)
        cv.set(x, 27, c_bot)
        cv.set(x, 28, dw[1])

    # 2. Vertical Dark-Wood Display Frame + Deep Indigo Cloth Backing (x=3..27, y=6..22)
    cv.rect(3, 6, 27, 22, dw[3], outline=dw[0])
    cv.vline(4, 7, 21, ced[3])
    cv.vline(26, 7, 21, dw[2])
    cv.rect(5, 7, 25, 21, PAL["navy"][0])
    # Subtle bamboo grid dividers behind the masks
    cv.hline(5, 25, 14, dw[2])
    cv.vline(11, 7, 21, dw[2])
    cv.vline(18, 7, 21, dw[2])

    # 3. Class B Top 3/4 Wooden Cornice Roof Cap (x=2..28, y=2..6: 4px top plane + 1px front fascia)
    cv.rect(2, 2, 28, 6, dw[4], outline=dw[0])
    cv.hline(3, 27, 3, dw[4])
    cv.hline(3, 27, 4, ced[4])
    cv.hline(3, 27, 5, ced[5])  # bright front bevel
    cv.hline(3, 27, 6, dw[1])

    # --- Top Row Traditional Festival Masks (y=8..13) ---
    # [Top-Left x=6..10] White Kitsune (Fox) Mask!
    # Pointed fox ears with red inner markings
    cv.set(6, 8, rd[3])
    cv.set(6, 7, wh[6])
    cv.set(10, 8, rd[3])
    cv.set(10, 7, wh[5])
    # White face + tapered fox snout
    cv.rect(6, 9, 10, 11, wh[6])
    cv.hline(7, 9, 8, wh[6])
    cv.hline(7, 9, 12, wh[5])
    cv.set(8, 13, wh[4])
    # Slit fox eyes, red forehead/whisker accents & black nose tip
    cv.set(7, 10, PAL["kuro"][0])
    cv.set(9, 10, PAL["kuro"][0])
    cv.set(8, 9, rd[3])
    cv.set(6, 11, rd[4])
    cv.set(10, 11, rd[3])
    cv.set(8, 13, PAL["kuro"][0])

    # [Top-Center x=13..17] Crimson Long-Nose Tengu Mask!
    cv.rect(13, 8, 17, 13, rd[3])
    cv.hline(14, 16, 8, rd[4])
    # Fierce angled white/dark eyebrows & glaring eyes
    cv.set(13, 9, wh[6])
    cv.set(17, 9, wh[5])
    cv.set(14, 10, PAL["kuro"][0])
    cv.set(16, 10, PAL["kuro"][0])
    # Protruding 3/4 long red Tengu nose sticking forward-left with highlight & cast shadow!
    cv.set(15, 10, rd[5])
    cv.set(14, 11, rd[5])
    cv.set(15, 11, rd[4])
    cv.set(15, 12, rd[1])  # under-nose shadow
    # Frowning mustache/mouth
    cv.hline(14, 16, 13, PAL["kuro"][0])

    # [Top-Right x=20..24] Smiling Okame (Otafuku) Mask — round plump oval face!
    cv.hline(21, 23, 8, wh[6])  # rounded top of plump white forehead
    cv.set(20, 9, PAL["kuro"][0])  # left black hair lock
    cv.hline(21, 23, 9, wh[6])
    cv.set(24, 9, PAL["kuro"][0])  # right black hair lock
    cv.rect(20, 10, 24, 12, wh[6])
    cv.hline(21, 23, 13, wh[5])
    # Imperial smudge eyebrows (麻呂眉), happy curved eyes, rosy pink cheeks, tiny red lips
    cv.set(21, 9, PAL["kuro"][2])
    cv.set(23, 9, PAL["kuro"][2])
    cv.set(21, 11, PAL["kuro"][0])
    cv.set(23, 11, PAL["kuro"][0])
    cv.set(20, 12, pk[4])
    cv.set(24, 12, pk[4])
    cv.set(22, 12, rd[3])

    # --- Bottom Row Festival Masks (y=15..20) ---
    # [Bottom-Left x=6..10] Comical Hyottoko Mask (blue/white dotted tenugui + puckered mouth)
    cv.hline(6, 10, 15, bl[4])
    cv.set(7, 15, wh[6])
    cv.set(9, 15, wh[6])
    cv.rect(6, 16, 10, 19, PAL["kinari"][4])
    cv.hline(7, 9, 20, PAL["kinari"][3])
    cv.set(7, 17, PAL["kuro"][0])
    cv.set(9, 17, PAL["kuro"][1])
    cv.set(8, 19, rd[3])  # asymmetrical puckered bamboo-blowing mouth

    # [Bottom-Center x=13..17] Blue Oni (Demon) Mask with Golden Horns!
    cv.set(13, 15, yl[5])
    cv.set(17, 15, yl[4])
    cv.rect(13, 16, 17, 20, bl[3])
    cv.hline(14, 16, 16, bl[4])
    cv.set(14, 17, yl[5])  # glowing demon eyes
    cv.set(16, 17, yl[5])
    cv.hline(14, 16, 19, wh[6])  # grinning white fangs
    cv.set(15, 19, PAL["kuro"][0])

    # [Bottom-Right x=20..24] Lucky Maneki-Neko / Gold-Eared Cat Mask!
    cv.set(20, 15, wh[6])
    cv.set(20, 16, rd[3])
    cv.set(24, 15, wh[5])
    cv.set(24, 16, rd[3])
    cv.rect(20, 17, 24, 20, wh[6])
    cv.set(21, 18, PAL["kuro"][0])
    cv.set(23, 18, PAL["kuro"][0])
    cv.set(22, 19, pk[3])
    cv.set(22, 17, yl[4])  # gold coin brow mark

    cv.save("jp-j04-mask-display-bd")


# ==============================================================================
# 9. jp-j04-bamboo-pole-dec (32x48, 2x3, Class C)
# ==============================================================================
def gen_bamboo_pole_dec() -> None:
    cv = Canvas(2, 3)  # 32x48
    st = PAL["stone"]
    fl = PAL["foliage"]
    rd = PAL["red"]
    wh = PAL["white"]
    pk = PAL["pink"]
    yl = PAL["yellow"]
    bl = PAL["blue"]
    tl = PAL["teal"]
    sh = PAL["asphalt"][0]

    # Ground contact shadow
    cv.rect(9, 43, 23, 46, sh)

    # --- 3/4 Cylindrical Concrete/Stone Pole Anchor Drum (x=8..19, y=37..45) ---
    # 4px elliptical top cap (y=37..40) per view34-guide column/barrel rule!
    cv.hline(10, 17, 37, st[0])
    cv.hline(9, 18, 38, st[5])
    cv.hline(10, 17, 38, st[6])
    cv.hline(8, 19, 39, st[4])
    cv.set(8, 39, st[0])
    cv.set(19, 39, st[0])
    cv.hline(9, 18, 40, st[5])  # front ellipse rim highlight
    # Vertical cylindrical body (y=41..44) + bottom ellipse curve (y=45)
    for y in range(41, 45):
        cv.set(8, y, st[0])
        cv.hline(9, 11, y, st[4])
        cv.hline(12, 15, y, st[3])
        cv.hline(16, 18, y, st[1])
        cv.set(19, y, st[0])
    cv.hline(9, 18, 45, st[0])
    # Traditional hemp rope lashing collar at pole socket (x=11..16, y=38..39)
    cv.rect(11, 38, 16, 39, PAL["straw"][3], outline=PAL["wood"][1])
    cv.hline(12, 15, 38, PAL["straw"][5])

    # --- Main Tall Festival Bamboo Pole (x=12..15, y=5..38) ---
    # Lower pole (y=23..38): wrapped in red & white spiral kohaku festival tape!
    for y in range(23, 38):
        cv.set(12, y, PAL["wood"][0])
        is_red = ((y // 2) % 2 == 0)
        cv.set(13, y, rd[4] if is_red else wh[6])
        cv.set(14, y, rd[2] if is_red else wh[4])
        cv.set(15, y, rd[0] if is_red else PAL["coolwhite"][1])

    # Upper pole (y=6..22): fresh green cylindrical bamboo culm with bright nodes
    for y in range(6, 23):
        if y in (9, 15, 21):
            # Bamboo node ring
            cv.set(12, y, fl[1])
            cv.set(13, y, fl[6])
            cv.set(14, y, fl[4])
            cv.set(15, y, fl[1])
        else:
            cv.set(12, y, fl[0])
            cv.set(13, y, fl[5])
            cv.set(14, y, fl[3])
            cv.set(15, y, fl[1])

    # Arching top bamboo crown curving gracefully right (x=13..25, y=3..8) + side left twig
    arch_pts = [(14, 5), (15, 4), (17, 3), (19, 3), (21, 4), (23, 5), (25, 7)]
    for ax, ay in arch_pts:
        cv.set(ax, ay, fl[5])
        cv.set(ax, ay + 1, fl[2])

    # Crisp clusters of green bamboo leaves (笹)
    leaf_clusters = [
        (11, 4), (9, 5), (10, 7), (7, 11), (8, 12), (6, 13),
        (17, 2), (22, 3), (26, 6), (27, 8), (10, 17), (8, 18),
    ]
    for lx, ly in leaf_clusters:
        cv.set(lx, ly, fl[4])
        cv.set(lx + 1, ly, fl[5])
        cv.set(lx, ly + 1, fl[2])

    # Left twig branch (y=11..14, x=6..12) hanging fluttering colorful tanzaku wish strips
    cv.line(12, 12, 6, 14, fl[3])
    for tx, ty, c_hi, c_mid in [
        (6, 15, pk[5], pk[3]),
        (9, 14, yl[5], yl[3]),
        (8, 20, bl[5], bl[3]),
    ]:
        cv.set(tx, ty - 1, wh[4])
        cv.rect(tx, ty, tx + 1, ty + 3, c_mid)
        cv.set(tx, ty, c_hi)
        cv.set(tx, ty + 1, c_hi)

    # --- Ornamental Kusudama Paper Flower Ball (cx=22, cy=12, 7x7 floral sphere) ---
    cv.vline(22, 6, 9, yl[4])  # gold braided hanging cord from arching tip
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if abs(dx) == 3 and abs(dy) == 3:
                continue
            px, py = 22 + dx, 12 + dy
            # Mosaic of pastel tissue-paper petals on the sphere
            q = (dx + dy) % 3
            if dx + dy > 2:
                col = pk[2] if q == 0 else (yl[2] if q == 1 else bl[2])
            elif dx + dy < -1:
                col = pk[5] if q == 0 else (wh[6] if q == 1 else yl[5])
            else:
                col = rd[4] if q == 0 else (bl[4] if q == 1 else pk[4])
            cv.set(px, py, col)

    # --- 5 Fluttering Colorful Fukinagashi Streamers Below Kusudama (x=18..26, y=16..34) ---
    streamers = [
        (18, pk[5], pk[3], 31),
        (20, yl[5], yl[3], 34),
        (22, wh[6], PAL["coolwhite"][3], 35),
        (24, tl[5], tl[3], 33),
        (26, bl[5], bl[3], 30),
    ]
    for sx, c_hi, c_sh, end_y in streamers:
        for y in range(16, end_y + 1):
            # Gentle summer breeze wave (+1px shift in middle/bottom)
            wx = sx + (1 if ((y // 4) % 2 == 1) else 0)
            cv.set(wx, y, c_hi if (y % 3 != 2) else c_sh)

    # Paper flower pom-poms spiraling down the bamboo pole itself
    draw_paper_flower(cv, 13, 10, pk[5], pk[4], pk[2], yl[5])
    draw_paper_flower(cv, 14, 17, yl[5], yl[4], yl[2], rd[4])
    draw_paper_flower(cv, 13, 24, bl[5], bl[4], bl[2], wh[6])
    draw_paper_flower(cv, 14, 31, pk[5], pk[4], pk[2], wh[6])

    cv.save("jp-j04-bamboo-pole-dec")


# ==============================================================================
# 10. jp-j04-paper-flower-arch (48x48, 3x3, Class C)
# ==============================================================================
def gen_paper_flower_arch() -> None:
    cv = Canvas(3, 3)  # 48x48
    fl = PAL["foliage"]
    st = PAL["steel"]
    rd = PAL["red"]
    wh = PAL["white"]
    pk = PAL["pink"]
    yl = PAL["yellow"]
    bl = PAL["blue"]
    cr = PAL["cream"]
    sh = PAL["asphalt"][0]

    # Contact shadows strictly under left & right pillar bases (center stays 100% alpha=0!)
    cv.rect(2, 44, 13, 47, sh)
    cv.rect(35, 44, 46, 47, sh)

    # --- Left & Right Showa Kōhaku (Red-White Striped) 3/4 Anchor Base Boxes ---
    # Left base: x=2..11, y=37..45; Right base: x=36..45, y=37..45
    for bx0 in (2, 36):
        # 4px deep 3/4 top lid (y=37..40)
        cv.rect(bx0, 37, bx0 + 9, 40, wh[5], outline= PAL["wood"][0])
        cv.hline(bx0 + 1, bx0 + 8, 38, cr[5])
        cv.hline(bx0 + 1, bx0 + 8, 39, cr[6])
        cv.hline(bx0 + 1, bx0 + 8, 40, wh[6])  # bright front bevel
        # Pleated red-and-white kohaku front panel (y=41..45)
        for x in range(bx0 + 1, bx0 + 9):
            is_red = (((x - bx0) // 2) % 2 == 0)
            cv.vline(x, 41, 44, rd[3] if is_red else wh[5])
            cv.set(x, 41, rd[2] if is_red else wh[3])  # under-lid shadow
        cv.hline(bx0, bx0 + 9, 45, PAL["wood"][0])
        cv.vline(bx0, 41, 45, PAL["wood"][0])
        cv.vline(bx0 + 9, 41, 45, PAL["wood"][0])

    # --- 3/4 Evergreen & Steel-Truss Arch Frame (Left column x=3..10, Right x=37..44, Arch Crown y=2..17) ---
    # Inner steel lattice depth edge on right side of left pillar & underside of arch
    cv.vline(10, 16, 37, st[2])
    cv.vline(37, 16, 37, st[1])

    # Vertical evergreen garland columns (y=13..37)
    for col_x0 in (3, 37):
        for y in range(13, 38):
            cv.set(col_x0, y, fl[0])
            cv.hline(col_x0 + 1, col_x0 + 3, y, fl[4])
            cv.hline(col_x0 + 4, col_x0 + 5, y, fl[2])
            cv.set(col_x0 + 6, y, fl[1])
            cv.set(col_x0 + 7, y, fl[0])

    # Curved Showa shopping-street welcome arch crown spanning x=3..44, y=2..17
    # Outer arch radius & inner arch cutout leaving y>=16 open in center!
    for y in range(2, 18):
        for x in range(3, 45):
            # Normalized ellipse coordinates centered at (23.5, 17.0)
            odx = (x - 23.5) / 21.0
            ody = (y - 17.0) / 15.2
            idx = (x - 23.5) / 13.2
            idy = (y - 18.0) / 8.0
            in_outer = (odx * odx + ody * ody) <= 1.0
            in_inner = (idx * idx + idy * idy) < 1.0 and y >= 11
            if in_outer and not in_inner:
                if y <= 4 or (odx * odx + ody * ody) > 0.88:
                    # 3/4 top edge & outline of garland arch
                    cv.set(x, y, fl[4] if y >= 3 else fl[0])
                elif (idx * idx + idy * idy) < 1.25 and y >= 10:
                    # Shaded underside thickness of the 3/4 arch
                    cv.set(x, y, fl[1] if (x + y) % 2 == 0 else st[1])
                else:
                    cv.set(x, y, fl[3] if (x + y) % 3 != 0 else fl[2])

    # --- Dense Pastel Tissue-Paper Flowers (花紙: Sakura Pink, Lemon Yellow, Sky Blue, Pure White) ---
    flower_Palette = [
        (pk[5], pk[4], pk[2], yl[5]),  # Pastel pink
        (yl[5], yl[4], yl[2], rd[4]),  # Pastel yellow
        (bl[5], bl[4], bl[2], wh[6]),  # Pastel sky blue
        (wh[6], PAL["coolwhite"][4], PAL["coolwhite"][2], pk[4]),  # Crisp white
    ]
    flower_coords = [
        # Left pillar staggered double-column of flowers
        (5, 35, 0), (8, 33, 2), (5, 30, 1), (8, 28, 3),
        (5, 25, 2), (8, 23, 0), (5, 20, 1), (8, 18, 2), (6, 15, 0),
        # Right pillar staggered double-column of flowers
        (40, 35, 1), (42, 33, 0), (39, 30, 2), (42, 28, 1),
        (39, 25, 0), (42, 23, 3), (39, 20, 2), (42, 18, 0), (41, 15, 1),
        # Curved arch crown blossoms surrounding the welcome plaque
        (7, 11, 1), (10, 8, 2), (13, 6, 0), (17, 4, 1), (21, 4, 2),
        (26, 4, 0), (30, 4, 3), (34, 6, 1), (37, 8, 0), (40, 11, 2),
        (11, 12, 3), (36, 12, 2),
    ]
    for fx, fy, pidx in flower_coords:
        phi, pmid, psh, pcen = flower_Palette[pidx]
        draw_paper_flower(cv, fx, fy, phi, pmid, psh, pcen)

    # --- Nostalgic Showa Welcome Plaque ("夏 祭") at Arch Apex (x=14..33, y=4..12) ---
    # 2px 3/4 red frame top bevel + cream signboard face (5px tall interior y=6..10)
    cv.rect(14, 4, 33, 12, rd[3], outline=rd[0])
    cv.hline(15, 32, 4, rd[5])  # 3/4 top edge of signboard
    cv.hline(15, 32, 5, rd[4])
    cv.rect(16, 6, 31, 11, cr[6])
    cv.hline(16, 31, 11, cr[4])
    # Left & right festive gold emblem dots
    cv.set(17, 8, yl[4])
    cv.set(30, 8, yl[4])
    # Balanced pixel kanji "夏" (x=19..22, y=7..10)
    cv.hline(19, 22, 7, rd[2])
    cv.rect(20, 8, 21, 9, rd[3])
    cv.set(19, 10, rd[2])
    cv.set(21, 10, rd[3])
    cv.set(22, 10, rd[2])
    # Balanced pixel kanji "祭" (x=25..28, y=7..10)
    cv.set(25, 7, PAL["navy"][2])
    cv.set(28, 7, PAL["navy"][2])
    cv.hline(25, 28, 8, PAL["navy"][1])
    cv.set(26, 9, PAL["navy"][1])
    cv.set(27, 9, PAL["navy"][2])
    cv.set(25, 10, rd[3])
    cv.set(27, 10, PAL["navy"][1])
    cv.set(28, 10, rd[3])

    # Pair of small festive red-and-white chochin lanterns tucked at inner upper corners (x=12..14, x=33..35, y=13..17)
    for lx in (13, 34):
        cv.hline(lx - 1, lx + 1, 13, PAL["kuro"][1])
        cv.hline(lx - 1, lx + 1, 14, rd[4])
        cv.hline(lx - 1, lx + 1, 15, wh[6])
        cv.hline(lx - 1, lx + 1, 16, rd[3])
        cv.set(lx, 17, yl[4])

    # Guarantee clean 100% transparent center walk-through opening (x=13..34, y=18..47)
    cv.clear_rect(13, 18, 34, 47)
    cv.save("jp-j04-paper-flower-arch")


# ==============================================================================
# 4x QA Contact Sheet Builder (matching J04 batch standard)
# ==============================================================================
def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 280
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J04 (j04_matsuri_yatai) / Batch j04_b07 - Furin Chimes, Yukata, Geta, Wagasa & Flower Arch 10x 4x QA Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 16 + (196 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 62, 76, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 96, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 96, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 146, 164, 255))

        # 1x corner thumbnail in bottom-right of card
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 114, 128, 255))

        short_label = name.replace("jp-j04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 26),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_furin_tunnel_arch()
    gen_furin_rack_wood()
    gen_uchiwa_stand()
    gen_happi_coat_rack()
    gen_yukata_display()
    gen_geta_sandal_rack()
    gen_kasa_umbrella_st()
    gen_mask_display_bd()
    gen_bamboo_pole_dec()
    gen_paper_flower_arch()
    build_preview_4x()
    print(f"Generated {len(ITEMS)} sprites in {PIECES_DIR} and 4x QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
