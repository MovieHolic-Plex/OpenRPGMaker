#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c18_b01 (물류창고 파렛트랙·지게차·택배 분류 10종)
Blank-slate 1-Pass object-gen-v2 pixel art generator.
Locked palette: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(h) for h in hex_list]
        ramps[name] = cols
        for r, g, b, _ in cols:
            if (r, g, b) == (0, 0, 0):
                raise ValueError("Pure black found in palette")
            allowed.add((r, g, b))
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0) / 2.0 + 0.35)
        ry = max(0.5, (y1 - y0) / 2.0 + 0.35)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, col)

    def box34(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        top_h: int,
        ramp: list[tuple[int, int, int, int]],
        *,
        outline_idx: int = 0,
        front_idx: int = 3,
        top_idx: int = 5,
        rim_idx: int = 6,
        shadow_idx: int = 2,
    ) -> int:
        """Draw an orthographic 3/4 cuboid with crisp top plane, 1px front rim, eave shadow, and vertical walls."""
        out_c = ramp[min(outline_idx, len(ramp) - 1)]
        top_c = ramp[min(top_idx, len(ramp) - 1)]
        rim_c = ramp[min(rim_idx, len(ramp) - 1)]
        fr_c = ramp[min(front_idx, len(ramp) - 1)]
        sh_c = ramp[min(shadow_idx, len(ramp) - 1)]

        y_split = y0 + top_h
        # Outer contour (soft corners optional by caller, straight vertical sides)
        self.rect(x0, y0, x1, y1, out_c)
        # Top horizontal plane
        if y_split - 1 >= y0 + 1:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y_split - 1, top_c)
            # Subtle top-left highlight
            self.hline(x0 + 1, x1 - 2, y0 + 1, rim_c)
        # 1px crisp front rim
        self.hline(x0 + 1, x1 - 1, y_split, rim_c)
        # Front vertical face
        if y_split + 1 <= y1 - 1:
            self.rect(x0 + 1, y_split + 1, x1 - 1, y1 - 1, fr_c)
            # 1px under-rim shadow + right-side shade
            self.hline(x0 + 1, x1 - 1, y_split + 1, sh_c)
            if x1 - 1 > x0 + 1:
                self.vline(x1 - 1, y_split + 1, y1 - 1, sh_c)
        return y_split


def draw_shipping_label(c: Canvas, x: int, y: int, w: int = 4, h: int = 3, accent: tuple[int, int, int, int] | None = None) -> None:
    c.rect(x, y, x + w - 1, y + h - 1, R["white"][5])
    if accent is not None:
        c.hline(x, x + w - 1, y, accent)
    if w >= 4 and h >= 3:
        c.set(x + 1, y + h - 2, R["steel"][1])
        c.set(x + 2, y + h - 2, R["steel"][2])
        if w >= 5:
            c.set(x + 3, y + h - 2, R["steel"][1])


def draw_carton(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_h: int,
    ramp_name: str = "cedar",
    *,
    tape_col: tuple[int, int, int, int] | None = None,
    label_pos: tuple[int, int] | None = None,
    fragile: bool = False,
) -> None:
    ramp = R[ramp_name]
    ys = c.box34(
        x0,
        y0,
        x1,
        y1,
        top_h,
        ramp,
        outline_idx=1,
        front_idx=3,
        top_idx=5,
        rim_idx=min(6, len(ramp) - 1),
        shadow_idx=2,
    )
    # Darkest bottom edge
    c.hline(x0, x1, y1, ramp[0])
    mid_x = (x0 + x1) // 2
    if tape_col is None:
        tape_col = R["cream"][4]
    # Center packing tape across 3/4 top plane and 2px down front flap
    if y0 + 1 <= ys:
        c.vline(mid_x, y0 + 1, min(y1 - 1, ys + 2), tape_col)
    # Subtle box flap seam on top
    if x1 - x0 >= 7 and ys - y0 >= 3:
        c.set(mid_x - 1, (y0 + ys) // 2, ramp[4])
        c.set(mid_x + 1, (y0 + ys) // 2, ramp[4])
    if label_pos is not None:
        lx, ly = label_pos
        draw_shipping_label(c, lx, ly, w=min(4, x1 - lx), h=min(3, y1 - ly))
    if fragile and x1 - x0 >= 7 and y1 - ys >= 4:
        fx = x1 - 3
        fy = ys + 2
        c.rect(fx, fy, fx + 1, fy + 1, R["red"][3])
        c.set(fx, fy, R["red"][4])


def draw_euro_pallet_front(c: Canvas, x0: int, x1: int, y_top: int) -> None:
    """Draw a 3px-tall front edge of a timber Euro-pallet (top deck board, spacer blocks + fork pockets, runner)."""
    w = x1 - x0 + 1
    c.hline(x0, x1, y_top, R["cedar"][4])
    c.set(x0, y_top, R["wood"][1])
    c.set(x1, y_top, R["wood"][1])
    # Middle row: blocks + dark fork pockets
    c.hline(x0, x1, y_top + 1, R["ink"][0])
    # Left, middle, right blocks
    bw = max(2, w // 7)
    mx = (x0 + x1) // 2
    c.hline(x0, x0 + bw - 1, y_top + 1, R["wood"][3])
    c.hline(mx - bw // 2, mx + (bw - 1) // 2, y_top + 1, R["cedar"][3])
    c.hline(x1 - bw + 1, x1, y_top + 1, R["wood"][2])
    # Bottom runner board
    c.hline(x0, x1, y_top + 2, R["wood"][2])
    # Fork gap notches stay slightly recessed
    c.hline(x0 + bw, mx - bw // 2 - 1, y_top + 2, R["wood"][1])
    c.hline(mx + (bw - 1) // 2 + 1, x1 - bw, y_top + 2, R["wood"][1])


# ==============================================================================
# 1. mo2k-c18-pallet-rack-3t (4x3 -> 64x48, Class A)
# ==============================================================================
def gen_pallet_rack_3t() -> Image.Image:
    c = Canvas(64, 48)

    # Contact shadow on warehouse floor
    c.rect(2, 45, 62, 46, R["asphalt"][0])
    c.hline(3, 61, 47, R["asphalt"][1])

    # Rear recessed upright columns (5px higher/deeper inside bays — strictly vertical, no angled side wall)
    for rx in (5, 33, 56):
        c.rect(rx, 2, rx + 1, 42, R["blue"][1])
        c.vline(rx, 2, 42, R["blue"][0])

    # Rear horizontal orange beams (recessed 4px above front beams for 3/4 shelf depth)
    for ry in (13, 27, 39):
        c.hline(6, 56, ry, R["orange"][1])
        c.hline(6, 56, ry + 1, R["orange"][0])

    # Galvanized wire-mesh shelf decks visible between rear & front beams
    for sy in (14, 28, 40):
        c.rect(5, sy, 29, sy + 2, R["steel"][1])
        c.rect(33, sy, 57, sy + 2, R["steel"][1])
        for gx in range(6, 57, 3):
            c.vline(gx, sy, sy + 2, R["steel"][2])

    # Diagonal lattice steel bracing visible inside depth gap near uprights
    for ux_f, ux_r in ((4, 5), (32, 33), (57, 56)):
        for by in range(8, 40, 7):
            c.line(ux_f, by + 2, ux_r, by, R["steel"][2])

    # --- TIER 1 (Bottom Bay Cargo, y=32..44) ---
    # Left bottom: heavy banded master cartons on Euro-pallet
    draw_euro_pallet_front(c, 6, 28, 41)
    draw_carton(c, 6, 32, 17, 40, top_h=3, ramp_name="cedar", label_pos=(8, 37))
    draw_carton(c, 18, 33, 28, 40, top_h=3, ramp_name="floorwood", label_pos=(20, 37), fragile=True)
    # Yellow poly strapping around bottom left boxes
    c.vline(11, 32, 40, R["yellow"][4])
    c.vline(23, 33, 40, R["yellow"][4])

    # Right bottom: blue industrial logistics crates + kraft carton on Euro-pallet
    draw_euro_pallet_front(c, 34, 56, 41)
    c.box34(34, 34, 44, 40, 3, R["blue"], outline_idx=0, front_idx=3, top_idx=4, rim_idx=5, shadow_idx=1)
    c.hline(36, 42, 38, R["blue"][2])
    draw_carton(c, 45, 32, 56, 40, top_h=3, ramp_name="straw", label_pos=(48, 37))

    # Bottom front orange load beam (y=43..44)
    c.rect(4, 43, 58, 44, R["orange"][3])
    c.hline(4, 58, 43, R["orange"][4])
    c.hline(4, 58, 45, R["orange"][0])

    # --- TIER 2 (Middle Bay Cargo, y=19..30) ---
    # Left middle: 3 assorted courier boxes on pallet
    draw_euro_pallet_front(c, 6, 28, 28)
    draw_carton(c, 6, 19, 16, 27, top_h=3, ramp_name="floorwood", label_pos=(8, 24))
    draw_carton(c, 17, 20, 28, 27, top_h=3, ramp_name="cedar", label_pos=(21, 24), fragile=True)

    # Right middle: shrink-wrapped cream/white electronics cartons on pallet
    draw_euro_pallet_front(c, 34, 56, 28)
    draw_carton(c, 34, 19, 45, 27, top_h=3, ramp_name="cream", tape_col=R["blue"][4], label_pos=(36, 24))
    draw_carton(c, 45, 19, 56, 27, top_h=3, ramp_name="cream", tape_col=R["blue"][4], label_pos=(48, 24))
    # Shrink-wrap diagonal sheen across right-middle pallet load
    c.line(36, 26, 42, 20, R["white"][5])
    c.line(47, 26, 53, 20, R["white"][5])

    # Under-beam cast shadow from Tier 3 onto Tier 2 tops
    c.hline(6, 28, 20, R["wood"][1])
    c.hline(34, 56, 20, R["cream"][1])

    # Middle front orange step-beam (y=30..32)
    c.rect(4, 30, 58, 32, R["orange"][3])
    c.hline(4, 58, 30, R["orange"][5])
    c.hline(4, 58, 32, R["orange"][1])
    # Beam safety locking endplates
    for bx in (5, 29, 33, 57):
        c.vline(bx, 30, 32, R["orange"][2])
        c.set(bx, 31, R["steel"][4])

    # --- TIER 3 (Top Open Bay Cargo — full Class A 6px 3/4 top planes! y=1..16) ---
    # Left top: large shrink-wrapped twin pallet load (6px top plane y=2..7)
    draw_euro_pallet_front(c, 6, 28, 14)
    draw_carton(c, 6, 2, 17, 13, top_h=5, ramp_name="cedar", label_pos=(8, 9), fragile=True)
    draw_carton(c, 17, 2, 28, 13, top_h=5, ramp_name="cedar", label_pos=(20, 9))
    # Translucent stretch-film wrap sheen bands over top & front of left load
    for sx, sy in ((8, 3), (9, 3), (20, 4), (21, 4)):
        c.hline(sx, sx + 4, sy, R["coolwhite"][4])
    c.line(7, 12, 14, 5, R["coolwhite"][4])
    c.line(10, 12, 16, 6, R["white"][5])
    c.line(19, 12, 26, 5, R["coolwhite"][4])
    c.hline(7, 27, 7, R["white"][5])  # glossy film front rim glint

    # Right top: stepped pallet load — tall shrink-wrapped kraft stack + blue plastic tote stack (5-6px top plane)
    draw_euro_pallet_front(c, 34, 56, 14)
    draw_carton(c, 34, 1, 46, 13, top_h=6, ramp_name="straw", tape_col=R["cedar"][4], label_pos=(36, 9))
    c.line(36, 12, 43, 4, R["white"][5])
    c. box34(46, 4, 56, 13, 5, R["blue"], outline_idx=0, front_idx=3, top_idx=4, rim_idx=5, shadow_idx=2)
    c.rect(48, 5, 54, 7, R["blue"][3])  # recessed lid crate top
    draw_shipping_label(c, 49, 10, w=4, h=2)

    # Top front orange step-beam (y=16..18)
    c.rect(4, 16, 58, 18, R["orange"][3])
    c.hline(4, 58, 16, R["orange"][5])
    c.hline(4, 58, 18, R["orange"][1])
    # Load weight capacity stencil label on top beam
    c.rect(14, 17, 19, 17, R["white"][5])
    c.rect(42, 17, 47, 17, R["white"][5])
    for bx in (5, 29, 33, 57):
        c.vline(bx, 16, 18, R["orange"][2])
        c.set(bx, 17, R["steel"][4])

    # --- FRONT VERTICAL BLUE UPRIGHT COLUMNS (x=2..4, x=30..32, x=58..60) ---
    for ux in (2, 30, 58):
        # 2px 3/4 top post cap
        c.rect(ux, 4, ux + 2, 5, R["blue"][5])
        c.set(ux + 2, 4, R["blue"][2])
        # Vertical C-channel steel post
        c.vline(ux, 5, 45, R["blue"][1])
        c.vline(ux + 1, 6, 45, R["blue"][4])
        c.vline(ux + 2, 5, 45, R["blue"][2])
        # Punched teardrop mounting holes every 3px
        for hy in range(7, 41, 3):
            c.set(ux + 1, hy, R["blue"][0])
        # Heavy yellow/black steel column boot guards at floor base (y=41..46)
        c.rect(ux - 1 if ux > 2 else ux, 41, ux + 2, 46, R["yellow"][4])
        c.hline(ux - 1 if ux > 2 else ux, ux + 2, 41, R["yellow"][5])
        c.hline(ux - 1 if ux > 2 else ux, ux + 2, 43, R["kuro"][1])
        c.hline(ux - 1 if ux > 2 else ux, ux + 2, 46, R["kuro"][0])

    return c.img


# ==============================================================================
# 2. mo2k-c18-forklift-yellow (3x2 -> 48x32, Class A)
# ==============================================================================
def gen_forklift_yellow() -> Image.Image:
    c = Canvas(48, 32)

    # Ground contact shadow under body & forks
    c.rect(4, 28, 34, 30, R["asphalt"][0])
    c.rect(34, 28, 45, 29, R["asphalt"][1])
    c.hline(5, 33, 30, R["asphalt"][0])

    # Rear lifting Fork (3/4 depth offset higher: y=22..24)
    c.rect(33, 22, 43, 23, R["steel"][3])
    c.hline(34, 42, 22, R["steel"][4])
    c.hline(33, 44, 24, R["steel"][1])
    c.rect(42, 22, 44, 23, R["orange"][3])  # high-vis fork tip

    # Rear mast rail & backrest frame
    c.rect(28, 3, 30, 26, R["steel"][1])
    c.vline(29, 3, 25, R["steel"][3])

    # Rear cab ROPS pillars (recessed behind operator)
    c.vline(10, 6, 14, R["kuro"][1])
    c.vline(24, 6, 15, R["kuro"][1])

    # Operator compartment interior floor & black suspension seat
    c.rect(12, 16, 26, 23, R["kuro"][1])
    # Contoured operator seat (3/4 view)
    c.rect(12, 10, 14, 16, R["kuro"][2])  # backrest
    c.vline(13, 10, 15, R["kuro"][3])
    c.rect(13, 15, 18, 17, R["kuro"][3])  # seat cushion 3/4 top
    c.hline(14, 17, 15, R["kuro"][4])
    # Steering column, tilted wheel & hydraulic levers
    c.line(21, 17, 23, 12, R["kuro"][2])
    c.line(20, 11, 24, 12, R["kuro"][4])  # steering wheel rim
    c.set(22, 11, R["kuro"][3])
    c.vline(24, 13, 16, R["steel"][3])
    c.set(24, 12, R["red"][4])  # lift lever knob
    c.set(25, 13, R["orange"][4])  # tilt lever knob

    # --- CLASS A YELLOW COUNTERWEIGHT & BATTERY BODY (x=3..28, y=13..27) ---
    # 5px 3/4 Top Hood / Counterweight Deck (y=13..17)
    c.rect(4, 13, 16, 17, R["yellow"][4])
    c.hline(5, 15, 13, R["yellow"][5])
    c.vline(3, 14, 25, R["yellow"][1])  # rounded rear bumper outline
    c.vline(4, 14, 17, R["yellow"][5])
    # Dark battery vent grille on top hood
    c.rect(7, 14, 11, 16, R["kuro"][2])
    c.hline(8, 10, 15, R["kuro"][1])
    # Rear red LED tail/brake lamp + white reverse lens
    c.rect(3, 16, 4, 18, R["red"][4])
    c.set(4, 16, R["white"][5])
    # Crisp 1px front top edge of rear hood + cowl step
    c.hline(4, 17, 17, R["yellow"][5])
    c.hline(4, 17, 18, R["yellow"][2])
    # Front cowl / dashboard top (x=22..28, y=15..18)
    c.rect(22, 15, 28, 18, R["yellow"][4])
    c.hline(23, 27, 15, R["yellow"][5])

    # Main Side/Front Lower Chassis Body (y=18..26)
    c.rect(4, 19, 28, 26, R["yellow"][3])
    c.hline(15, 22, 19, R["kuro"][2])  # low step-in threshold
    c.rect(16, 20, 20, 23, R["kuro"][1])  # non-slip operator step pocket
    c.hline(17, 19, 20, R["steel"][3])
    # Yellow/black hazard stripe on counterweight flank
    for hx in range(6, 14, 2):
        c.set(hx, 21, R["kuro"][1])
        c.set(hx + 1, 22, R["kuro"][1])
    # Heavy charcoal lower counterweight skirt
    c.rect(4, 25, 28, 26, R["kuro"][1])
    c.hline(3, 28, 27, R["kuro"][0])

    # --- OVERHEAD ROLL CAGE (ROPS / FOPS) WITH 5px 3/4 SLOTTED ROOF (y=3..18) ---
    # 5px 3/4 Roof Guard Top Plane (x=8..26, y=3..7)
    c.rect(8, 3, 26, 7, R["kuro"][2])
    c.hline(9, 25, 3, R["kuro"][4])
    c.hline(8, 26, 7, R["kuro"][4])  # crisp front roof rim
    # Slotted FOPS overhead bars
    for ry in (4, 6):
        for rx in range(10, 25, 3):
            c.rect(rx, ry, rx + 1, ry, R["ink"][0])
    # Front-left & front-right ROPS pillars
    c.line(8, 7, 7, 13, R["kuro"][3])
    c.line(9, 7, 8, 13, R["kuro"][1])
    c.vline(25, 7, 15, R["kuro"][3])
    c.vline(26, 7, 15, R["kuro"][1])
    c.hline(4, 15, 12, R["yellow"][1])  # crisp top-rear hood contour
    # Front LED work headlight mounted on right pillar
    c.rect(26, 8, 28, 10, R["kuro"][1])
    c.set(28, 9, R["coolwhite"][5])
    c.set(27, 9, R["yellow"][5])

    # Flashing Amber Safety Beacon on Roof Rear-Left (x=9..12, y=0..3)
    c.rect(9, 3, 12, 3, R["kuro"][1])
    c.rect(9, 1, 12, 2, R["orange"][4])
    c.hline(10, 11, 0, R["orange"][3])
    c.set(10, 1, R["yellow"][5])  # bright strobe flash

    # --- HEAVY VERTICAL HYDRAULIC MAST & FRONT FORK (x=29..46, y=2..28) ---
    # Front mast I-beam + central chrome lift cylinder
    c.rect(30, 2, 33, 27, R["steel"][1])
    c.rect(30, 2, 33, 3, R["steel"][4])  # mast 3/4 top tie-bar
    c.vline(31, 3, 26, R["steel"][4])
    c.vline(32, 4, 25, R["coolwhite"][4])  # gleaming hydraulic piston
    # Lift chains & carriage backrest grille (x=33..34, y=13..27)
    c.rect(33, 13, 34, 27, R["kuro"][2])
    for gy in range(14, 26, 2):
        c.set(34, gy, R["kuro"][4])

    # Front Steel Lifting Fork (3/4 flat upper blade visible: y=25..27)
    c.rect(34, 25, 46, 26, R["steel"][4])
    c.hline(34, 45, 25, R["steel"][6])  # bright sunlit 3/4 top of fork blade
    c.hline(34, 46, 27, R["steel"][1])  # thick steel underside
    c.rect(44, 25, 46, 26, R["orange"][4])  # safety-orange tapered fork tip

    # --- INDUSTRIAL CUSHION TIRES (Rear Steer & Larger Front Drive) ---
    # Rear wheel arch & tire (x=5..12, y=22..29)
    c.ellipse_fill(5, 22, 12, 29, R["kuro"][0])
    c.ellipse_fill(6, 23, 11, 28, R["kuro"][2])
    c.rect(7, 24, 10, 27, R["yellow"][3])
    c.rect(8, 25, 9, 26, R["steel"][3])

    # Front drive wheel arch & heavy tire (x=20..28, y=20..29)
    c.ellipse_fill(20, 20, 28, 29, R["kuro"][0])
    c.ellipse_fill(21, 21, 27, 28, R["kuro"][2])
    c.ellipse_fill(22, 22, 26, 27, R["yellow"][3])
    c.rect(23, 24, 25, 25, R["steel"][4])
    c.set(24, 24, R["kuro"][1])

    return c.img


# ==============================================================================
# 3. mo2k-c18-pallet-jack-hand (2x2 -> 32x32, Class C)
# ==============================================================================
def gen_pallet_jack_hand() -> Image.Image:
    c = Canvas(32, 32)

    # Ground contact shadow
    c.rect(3, 28, 30, 30, R["asphalt"][0])
    c.hline(4, 29, 30, R["asphalt"][0])

    # Rear orange fork sliding into rear pallet tunnel (3/4 depth offset)
    c.rect(8, 22, 29, 24, R["orange"][2])
    c.rect(27, 22, 29, 23, R["orange"][4])  # protruding rear orange fork tip
    c.set(28, 24, R["kuro"][1])  # load roller

    # --- TIMBER SHIPPING PALLET (Lifted 2px off floor! x=9..29, y=21..27) ---
    # Visible 3/4 pallet right/front deck margin
    c.rect(9, 21, 28, 23, R["cedar"][4])
    c.hline(9, 28, 21, R["cedar"][5])
    draw_euro_pallet_front(c, 9, 28, 23)
    # Front bright-orange hydraulic fork protruding through front pallet pocket!
    c.rect(12, 24, 16, 25, R["orange"][3])
    c.rect(21, 24, 25, 25, R["orange"][3])
    c.rect(27, 25, 30, 26, R["orange"][4])  # front protruding fork tip (3/4 flat top)
    c.hline(27, 30, 25, R["orange"][5])
    c.hline(27, 30, 27, R["orange"][1])
    c.rect(28, 27, 29, 28, R["kuro"][1])  # front polyurethane roller

    # --- STACKED TAPED BROWN DELIVERY BOXES (3/4 Class A cartons on Class C jack) ---
    # Base wide corrugated master carton (x=10..28, y=13..22)
    draw_carton(c, 10, 13, 28, 22, top_h=3, ramp_name="cedar", label_pos=(12, 18), fragile=True)
    # Upper-left delivery box (x=10..19, y=4..14, 5px 3/4 top plane!)
    draw_carton(c, 10, 4, 19, 14, top_h=5, ramp_name="straw", tape_col=R["cedar"][4], label_pos=(12, 10))
    # Upper-right express carton (x=19..28, y=6..15, 5px 3/4 top plane!)
    draw_carton(c, 19, 6, 28, 15, top_h=5, ramp_name="floorwood", tape_col=R["cream"][4], label_pos=(21, 12))
    c.hline(21, 24, 12, R["blue"][4])  # courier blue header on label

    # --- BRIGHT-ORANGE HYDRAULIC PUMP & T-HANDLE TILLER (x=2..10, y=5..29) ---
    # Twin rear steering wheels (x=4..8, y=24..29)
    c.rect(4, 24, 8, 29, R["kuro"][0])
    c.rect(5, 25, 7, 28, R["red"][3])  # polyurethane wheel core
    c.set(6, 26, R["steel"][4])

    # Hydraulic pump cylinder & orange A-frame chassis (x=5..10, y=17..25)
    c.rect(5, 19, 10, 24, R["orange"][3])
    c.hline(5, 9, 19, R["orange"][5])  # 3/4 pump shoulder top
    c.vline(5, 19, 24, R["orange"][1])
    c.vline(9, 20, 25, R["orange"][2])
    # Chrome hydraulic ram piston
    c.rect(6, 16, 7, 19, R["steel"][5])
    c.set(6, 16, R["steel"][2])

    # Angled tubular steel steering tiller arm + loop handle (x=2..7, y=5..17)
    c.line(6, 16, 4, 9, R["kuro"][2])
    c.line(7, 16, 5, 9, R["kuro"][3])
    # Trapezoidal 3/4 ergonomic loop grip at top (x=2..7, y=5..9)
    c.rect(2, 5, 7, 8, R["orange"][3])
    c.hline(2, 6, 5, R["orange"][5])
    c.rect(3, 6, 5, 7, TRANSPARENT)  # open grip loop hole!
    c.hline(4, 5, 8, R["kuro"][1])   # solid steel neck collar
    c.set(5, 7, R["steel"][5])  # silver hydraulic release trigger lever
    c.vline(2, 5, 8, R["orange"][1])

    return c.img


# ==============================================================================
# 4. mo2k-c18-parcel-conveyor (4x2 -> 64x32, Class A)
# ==============================================================================
def gen_parcel_conveyor() -> Image.Image:
    c = Canvas(64, 32)

    # Continuous floor contact shadow
    c.rect(2, 28, 62, 30, R["asphalt"][0])
    for lx in (5, 29, 52):
        c.rect(lx, 27, lx + 6, 30, R["asphalt"][0])

    # --- SUPPORT TRESTLES & UNDER-SLUNG ELECTRIC DRIVE MOTOR (y=19..29) ---
    # Rear legs (recessed higher & darker for 3/4 depth)
    for rx in (8, 32, 55):
        c.rect(rx, 19, rx + 1, 27, R["steel"][1])
        c.hline(rx - 1, rx + 2, 27, R["steel"][2])

    # Electric conveyor drive motor + yellow belt guard (x=13..23, y=21..27)
    c.rect(13, 22, 19, 26, R["blue"][2])
    c.hline(13, 19, 22, R["blue"][4])  # cooling ribs
    c.hline(13, 19, 24, R["blue"][3])
    c.hline(13, 19, 26, R["blue"][0])
    c.rect(19, 21, 23, 27, R["yellow"][3])  # safety-yellow gearbox guard
    c.hline(19, 23, 21, R["yellow"][5])
    c.set(21, 24, R["kuro"][1])

    # Front H-frame legs with yellow leveling footplates
    for fx in (5, 29, 52):
        c.rect(fx, 21, fx + 1, 29, R["steel"][3])
        c.vline(fx, 21, 29, R["steel"][4])
        c.hline(fx - 1, fx + 2, 29, R["yellow"][3])
        # Depth cross-brace to rear leg
        c.line(fx + 1, 25, fx + 3, 23, R["steel"][2])

    # --- CLASS A ROLLER CONVEYOR BED (8px deep 3/4 top roller plane! x=1..62, y=10..21) ---
    # Rear steel guide rail (y=10..11)
    c.rect(1, 10, 62, 11, R["tile"][2])
    c.hline(1, 62, 10, R["steel"][4])

    # 8px 3/4 Galvanized Steel Roller Plane (y=11..18)
    c.rect(2, 11, 61, 18, R["steel"][1])
    for rx in range(3, 61, 2):
        c.vline(rx, 11, 18, R["steel"][4])
        c.set(rx, 12, R["steel"][6])  # top-left cylindrical glint on every roller!
        c.set(rx, 13, R["steel"][5])
        c.set(rx, 18, R["steel"][2])

    # Rear upright leg of barcode scanner arch (anchored behind rear rail: x=24..26, y=3..11)
    c.rect(24, 3, 26, 11, R["kuro"][1])
    c.vline(25, 3, 10, R["kuro"][3])

    # --- SORTED COURIER PARCELS RIDING ON ROLLERS ---
    # Parcel 1 (Left — brown kraft parcel, x=6..16, y=6..16)
    c.hline(6, 17, 17, R["steel"][0])  # cast shadow on rollers
    draw_carton(c, 6, 6, 16, 16, top_h=4, ramp_name="cedar", label_pos=(8, 12))

    # Parcel 2 (Center inside laser scanner — express cream box, x=28..37, y=8..17)
    c.hline(28, 38, 18, R["steel"][0])
    draw_carton(c, 28, 8, 37, 17, top_h=4, ramp_name="cream", tape_col=R["cedar"][4], label_pos=(30, 14))
    # Top barcode label being actively scanned by red laser!
    c.rect(31, 9, 35, 11, R["white"][6])
    c.set(32, 10, R["kuro"][2])
    c.set(34, 10, R["kuro"][2])
    # Vivid Red Laser Scan Line slicing across Parcel 2's 3/4 top!
    c.hline(29, 36, 10, R["red"][4])
    c.hline(31, 34, 10, R["pink"][4])  # hot laser core on white label
    c.set(33, 12, R["red"][4])

    # Parcel 3 (Right — larger heavy parcel with blue prime tape, x=46..58, y=5..16)
    c.hline(46, 59, 17, R["steel"][0])
    draw_carton(c, 46, 5, 58, 16, top_h=5, ramp_name="floorwood", tape_col=R["blue"][4], label_pos=(48, 12), fragile=True)

    # Front Conveyor Structural C-Channel Side Frame (y=18..21)
    c.rect(1, 18, 62, 21, R["tile"][2])
    c.hline(1, 62, 18, R["steel"][5])  # crisp 1px front top rim
    c.hline(1, 62, 19, R["blue"][3])
    c.hline(1, 62, 21, R["tile"][0])
    # Yellow photo-eye reflector sensors & push-button E-stop station along front rail
    for sx in (18, 43, 59):
        c.set(sx, 19, R["yellow"][4])
    c.rect(47, 19, 51, 20, R["coolwhite"][3])
    c.set(48, 19, R["green"][4])  # RUN button
    c.set(50, 19, R["red"][4])    # E-STOP button

    # --- OVERHEAD RED-LASER BARCODE SCANNER GANTRY ARCH (x=24..41, y=0..22) ---
    # 4px 3/4 Top Sensor Bridge Housing (x=24..41, y=0..4)
    c.box34(24, 0, 41, 5, 3, R["kuro"], outline_idx=0, front_idx=2, top_idx=4, rim_idx=5, shadow_idx=1)
    # Safety-yellow corner bumpers on scanner head
    c.rect(24, 0, 26, 4, R["yellow"][4])
    c.rect(39, 0, 41, 4, R["yellow"][4])
    c.hline(24, 26, 0, R["yellow"][5])
    c.hline(39, 41, 0, R["yellow"][5])
    # Status LEDs & red laser emitter window on scanner head
    c.set(29, 4, R["green"][4])  # GOOD READ LED
    c.set(31, 4, R["yellow"][5])
    c.hline(31, 35, 5, R["red"][4])  # downward laser aperture
    # Crisp diagonal red laser fan beams shooting down onto Parcel 2's top!
    c.set(31, 6, R["red"][3])
    c.set(33, 6, R["red"][4])
    c.set(35, 6, R["red"][3])
    c.set(30, 7, R["red"][3])
    c.set(33, 7, R["red"][4])
    c.set(36, 7, R["red"][3])
    c.set(33, 8, R["red"][4])

    # Front arch leg bolted to front conveyor rail (x=39..41, y=6..22)
    c.rect(39, 6, 41, 22, R["kuro"][2])
    c.vline(39, 6, 22, R["kuro"][4])
    c.vline(41, 6, 22, R["kuro"][0])
    # Yellow/black safety collar at base of front scanner post
    c.hline(39, 41, 18, R["yellow"][4])
    c.hline(39, 41, 20, R["yellow"][4])

    return c.img


# ==============================================================================
# 5. mo2k-c18-roll-cage-cart (2x3 -> 32x48, Class C)
# ==============================================================================
def gen_roll_cage_cart() -> Image.Image:
    c = Canvas(32, 48)

    # Floor contact shadow
    c.rect(4, 44, 29, 46, R["asphalt"][0])
    c.hline(5, 28, 46, R["asphalt"][0])

    # Rear swivel casters (recessed 2px higher for Class C 3/4 depth: y=40..44)
    for cx in (7, 22):
        c.rect(cx, 40, cx + 2, 41, R["steel"][2])
        c.rect(cx, 41, cx + 2, 44, R["kuro"][1])
        c.set(cx + 1, 42, R["red"][2])

    # --- 3/4 GALVANIZED TUBULAR BACK & TOP RIM (x=4..27, y=3..39) ---
    # Rear top horizontal pipe (y=3..4) & rear posts
    c.rect(6, 3, 25, 4, R["steel"][3])
    c.hline(6, 25, 3, R["steel"][5])
    c.vline(6, 4, 38, R["steel"][2])
    c.vline(25, 4, 38, R["steel"][2])
    # Rear wire-mesh lattice peeking behind top boxes
    for gx in range(8, 25, 3):
        c.vline(gx, 4, 10, R["steel"][2])
    # 3/4 depth top side bars connecting rear top (y=3) to front posts (y=7)
    c.line(6, 3, 4, 7, R["steel"][5])
    c.line(7, 4, 5, 7, R["steel"][3])
    c.line(25, 3, 27, 7, R["steel"][5])
    c.line(24, 4, 26, 7, R["steel"][3])

    # --- NEATLY STACKED SHIPPING CARTONS PACKED INSIDE CAGE (x=6..25, y=5..39) ---
    # Bottom tier (y=28..39): twin heavy brown parcels
    draw_carton(c, 6, 28, 15, 39, top_h=3, ramp_name="straw", label_pos=(8, 34))
    draw_carton(c, 16, 28, 25, 39, top_h=3, ramp_name="cedar", label_pos=(18, 34), fragile=True)

    # Middle tier (y=17..28): wide corrugated master box + blue plastic warehouse tote
    draw_carton(c, 6, 17, 18, 28, top_h=3, ramp_name="floorwood", label_pos=(8, 23), fragile=True)
    c.box34(18, 18, 25, 28, 3, R["blue"], outline_idx=0, front_idx=3, top_idx=4, rim_idx=5, shadow_idx=1)
    c.hline(20, 23, 23, R["white"][5])

    # Top tier (y=5..17): full 5px 3/4 top planes clearly visible through open top of rolltainer!
    draw_carton(c, 6, 5, 15, 17, top_h=5, ramp_name="cedar", tape_col=R["cream"][4], label_pos=(8, 12))
    draw_carton(c, 15, 6, 25, 17, top_h=5, ramp_name="cream", tape_col=R["cedar"][4], label_pos=(18, 13))

    # --- FOREGROUND GALVANIZED WIRE-MESH CAGE GATE & RETENTION STRAPS ---
    # Left & right vertical tubular steel front posts (x=4..5 and x=26..27, strictly vertical!)
    for px in (4, 26):
        c.vline(px, 7, 40, R["steel"][5])
        c.vline(px + 1, 7, 40, R["steel"][2])
        c.set(px, 7, R["steel"][6])

    # Front top safety latch bar (y=8) + crisp galvanized wire-mesh grid across front gate (y=9..38)
    c.hline(5, 26, 8, R["steel"][4])
    # Fine 1px galvanized mesh wires spaced every 5px so boxes & labels remain vividly readable
    for wx in (9, 14, 19, 23):
        for wy in range(9, 39):
            # Dashed/textured metallic sheen so wire looks slender & translucent over cartons
            c.set(wx, wy, R["steel"][5] if (wy % 4 != 0) else R["steel"][3])
    for hy in (14, 20, 27, 33, 38):
        c.hline(5, 26, hy, R["steel"][4])
        for wx in (9, 14, 19, 23):
            c.set(wx, hy, R["steel"][6])  # bright spot-weld glint

    # High-vis orange nylon safety retention strap + steel buckle across mid-height (y=21..22)
    c.rect(5, 21, 26, 22, R["orange"][3])
    c.hline(5, 26, 21, R["orange"][4])
    c.rect(14, 21, 17, 22, R["steel"][5])  # center steel cam buckle

    # Hanging white route manifest clipboard on upper-right mesh (x=19..24, y=11..17)
    c.rect(19, 11, 24, 17, R["wood"][2])
    c.rect(20, 12, 23, 16, R["white"][6])
    c.hline(20, 23, 11, R["steel"][5])  # metal clip
    c.hline(20, 22, 13, R["coolwhite"][2])
    c.set(20, 15, R["red"][3])
    c.hline(21, 22, 15, R["coolwhite"][2])

    # Heavy Royal-Blue Steel Roll Base Frame (x=4..27, y=39..41)
    c.rect(4, 39, 27, 41, R["blue"][3])
    c.hline(4, 27, 39, R["blue"][5])
    c.hline(4, 27, 41, R["blue"][0])
    # Corner grey rubber bumper guards
    c.rect(4, 39, 5, 41, R["kuro"][2])
    c.rect(26, 39, 27, 41, R["kuro"][2])

    # Front swivel red-polyurethane warehouse casters (y=42..46)
    for cx in (5, 23):
        c.rect(cx, 42, cx + 2, 43, R["steel"][4])
        c.rect(cx, 43, cx + 2, 46, R["kuro"][0])
        c.rect(cx + 1, 43, cx + 2, 45, R["red"][3])
        c.set(cx + 1, 44, R["steel"][5])

    return c.img


# ==============================================================================
# 6. mo2k-c18-loading-dock-b (4x3 -> 64x48, Class A)
# ==============================================================================
def gen_loading_dock_b() -> Image.Image:
    c = Canvas(64, 48)

    # Ground contact shadow along concrete dock apron, bumpers, and leveler
    c.rect(2, 45, 62, 46, R["asphalt"][0])
    c.hline(14, 50, 47, R["asphalt"][0])

    # --- CLASS A WAREHOUSE PRECAST CONCRETE & INSULATED WALL MODULE (x=2..61, y=2..43) ---
    # 6px 3/4 Roof Parapet / Coping Top Plane (y=2..7)
    c.box34(2, 2, 61, 42, 6, R["concrete"], outline_idx=1, front_idx=3, top_idx=5, rim_idx=6, shadow_idx=2)
    # Expansion joints on 3/4 concrete roof coping
    for jx in (16, 32, 48):
        c.vline(jx, 3, 7, R["concrete"][4])
    # Architectural horizontal precast wall panel courses
    for wy in (14, 20, 26, 32, 38):
        c.hline(3, 60, wy, R["concrete"][2])
        c.hline(3, 60, wy + 1, R["concrete"][4])

    # Yellow "BAY 04" Dock Number Plaque on upper-left wall (x=4..10, y=10..16)
    c.rect(4, 10, 10, 16, R["kuro"][1])
    c.rect(5, 11, 9, 15, R["yellow"][4])
    # Tiny crisp "4" glyph
    c.vline(8, 12, 14, R["kuro"][0])
    c.set(6, 12, R["kuro"][0])
    c.set(6, 13, R["kuro"][0])
    c.set(7, 13, R["kuro"][0])

    # --- PROJECTING 3/4 STEEL RAIN CANOPY OVER DOCK BAY (x=9..54, y=7..13) ---
    c.rect(9, 7, 54, 11, R["steel"][4])
    c.hline(9, 54, 7, R["steel"][2])
    c.hline(10, 53, 8, R["steel"][5])
    # Canopy ribs
    for rx in range(12, 53, 6):
        c.vline(rx, 8, 10, R["steel"][3])
    c.hline(9, 54, 11, R["steel"][6])  # crisp front canopy drip lip
    c.hline(9, 54, 12, R["steel"][1])
    c.hline(10, 53, 13, R["concrete"][0])  # deep eave shadow

    # --- BLACK FOAM DOCK SHELTER SEAL PADS WITH YELLOW ALIGNMENT STRIPES (x=11..52, y=13..38) ---
    # Top head curtain pad
    c.rect(11, 13, 52, 16, R["kuro"][1])
    c.hline(12, 51, 14, R["kuro"][2])
    for fx in (20, 32, 44):
        c.vline(fx, 14, 16, R["kuro"][0])  # pleated curtain slits
    # Left & right vertical compression cushion pads
    for sx in (11, 48):
        c.rect(sx, 16, sx + 4, 38, R["kuro"][1])
        c.vline(sx + 1, 16, 37, R["kuro"][3])
        c.vline(sx + 4, 16, 37, R["kuro"][0])
        # High-visibility yellow vertical truck-backing guide stripe & chevrons!
        gx = sx + 2
        c.vline(gx, 18, 36, R["yellow"][4])
        for cy in range(19, 36, 4):
            c.set(gx + 1, cy, R["yellow"][3])

    # --- RIBBED GREY OVERHEAD SECTIONAL SHUTTER DOOR (x=16..47, y=16..37) ---
    c.rect(16, 16, 47, 37, R["steel"][4])
    # Shadow just under top dock seal
    c.hline(16, 47, 16, R["steel"][1])
    c.hline(16, 47, 17, R["steel"][2])
    # Horizontal sectional door panel joints every 4px
    for dy in (20, 24, 28, 32):
        c.hline(16, 47, dy, R["steel"][1])
        c.hline(16, 47, dy + 1, R["steel"][5])
    # Left & right recessed door track shadow
    c.vline(16, 16, 37, R["steel"][1])
    c.vline(47, 16, 37, R["steel"][1])
    # Eye-level vision window lites (3 rectangular insulated glass windows at y=21..23)
    for wx in (19, 29, 39):
        c.rect(wx, 21, wx + 5, 23, R["glass"][1])
        c.rect(wx + 1, 21, wx + 4, 22, R["glass"][2])
        c.set(wx + 1, 21, R["glass"][5])  # diagonal reflection glint
        c.set(wx + 2, 22, R["glass"][4])
    # Center steel lift handle & latch bar (y=33..35)
    c.rect(30, 33, 33, 34, R["kuro"][2])
    c.hline(34, 38, 33, R["steel"][2])
    # Bottom black rubber weatherseal astragal
    c.rect(16, 36, 47, 37, R["kuro"][1])

    # --- DOCK TRAFFIC SIGNAL LIGHT & CONTROL STATION (x=54..59, y=16..34) ---
    # Yellow/charcoal 2-aspect LED dock traffic signal (Red STOP / Green GO)
    c.rect(54, 16, 58, 25, R["yellow"][3])
    c.rect(55, 17, 57, 24, R["kuro"][1])
    # Upper unlit/dim red lens
    c.rect(55, 18, 57, 19, R["red"][1])
    c.set(56, 18, R["red"][2])
    # Lower glowing GREEN "OK TO BACK / LOAD" LED lamp
    c.rect(55, 21, 57, 23, R["green"][4])
    c.set(56, 22, R["green"][5])
    # Conduit pipe & push-button control box below signal
    c.vline(56, 25, 28, R["steel"][2])
    c.rect(55, 28, 58, 32, R["steel"][3])
    c.set(56, 29, R["green"][4])
    c.set(56, 31, R["red"][4])

    # --- HYDRAULIC DOCK LEVELER, RUBBER BUMPERS & SAFETY BOLLARDS (y=35..45) ---
    # Yellow/black hazard striped concrete dock curb left & right
    for cx in range(3, 11):
        c.vline(cx, 40, 44, R["yellow"][4] if (cx % 3 != 0) else R["kuro"][1])
    for cx in range(53, 61):
        c.vline(cx, 40, 44, R["yellow"][4] if (cx % 3 != 0) else R["kuro"][1])
    c.hline(3, 10, 40, R["yellow"][5])
    c.hline(53, 60, 40, R["yellow"][5])

    # Projecting 3/4 Steel Hydraulic Dock Leveler Platform (x=16..47, y=38..44)
    c.rect(16, 38, 47, 42, R["steel"][3])
    c.hline(16, 47, 38, R["steel"][2])
    # Diamond-plate checker glints on leveler 3/4 deck
    for dy in range(39, 42):
        for dx in range(18 + (dy % 2) * 2, 46, 4):
            c.set(dx, dy, R["steel"][5])
    c.hline(16, 47, 42, R["steel"][5])  # hinge seam
    # Hinged front bevel lip + yellow/black side toe-guards
    c.rect(17, 43, 46, 44, R["steel"][2])
    c.hline(17, 46, 44, R["kuro"][0])
    c.vline(16, 39, 43, R["yellow"][4])
    c.vline(47, 39, 43, R["yellow"][4])

    # Twin Heavy Laminated Black Rubber Truck-Impact Dock Bumpers (x=11..15, x=48..52, y=38..45)
    for bx in (11, 48):
        c.rect(bx, 38, bx + 4, 45, R["kuro"][0])
        c.rect(bx + 1, 38, bx + 3, 44, R["kuro"][2])
        c.hline(bx + 1, bx + 3, 38, R["kuro"][3])  # 3/4 top edge of rubber block
        for ry in (40, 42):
            c.hline(bx + 1, bx + 3, ry, R["kuro"][1])

    # Twin Yellow Steel Pipe Safety Bollards protecting bay corners (x=5..7, x=56..58, y=34..45)
    for px in (5, 56):
        c.rect(px, 34, px + 2, 45, R["yellow"][3])
        c.vline(px, 35, 44, R["yellow"][5])
        c.vline(px + 2, 35, 44, R["yellow"][1])
        c.hline(px, px + 2, 34, R["yellow"][5])  # 3/4 cap
        c.hline(px, px + 2, 37, R["kuro"][1])
        c.hline(px, px + 2, 41, R["kuro"][1])

    return c.img


# ==============================================================================
# 7. mo2k-c18-packing-bench-w (3x2 -> 48x32, Class A)
# ==============================================================================
def gen_packing_bench_w() -> Image.Image:
    c = Canvas(48, 32)

    # Floor contact shadow
    c.rect(3, 28, 45, 30, R["asphalt"][0])
    c.hline(4, 44, 30, R["asphalt"][0])

    # --- LOWER WORKBENCH STEEL LEGS & UNDER-SHELF (x=4..43, y=20..29) ---
    # Rear legs recessed (x=6..7, x=40..41)
    for rx in (6, 40):
        c.rect(rx, 20, rx + 1, 27, R["blue"][0])

    # Lower storage shelf (x=6..41, y=24..28)
    c.rect(6, 24, 41, 28, R["steel"][1])
    c.hline(6, 41, 24, R["steel"][3])
    # Flat folded corrugated box blanks stacked on left of lower shelf
    c.rect(7, 23, 21, 27, R["cedar"][3])
    c.hline(7, 21, 23, R["cedar"][5])
    c.hline(7, 21, 25, R["wood"][2])
    c.hline(7, 21, 27, R["wood"][1])
    # Color-coded plastic hardware/label parts bins on right of lower shelf
    for bx, col_r in ((24, R["blue"]), (29, R["red"]), (34, R["yellow"])):
        c.rect(bx, 24, bx + 4, 27, col_r[3])
        c.hline(bx, bx + 4, 24, col_r[4])
        c.rect(bx + 1, 25, bx + 3, 25, R["ink"][0])

    # Front royal-blue steel workbench apron, utility drawer & front legs
    c.rect(3, 20, 44, 21, R["blue"][2])
    c.hline(3, 44, 21, R["blue"][0])
    # Under-table tool drawer on right (x=29..41, y=21..23)
    c.rect(29, 21, 41, 23, R["blue"][3])
    c.hline(33, 37, 22, R["steel"][5])  # drawer handle
    for fx in (4, 42):
        c.rect(fx, 20, fx + 1, 29, R["blue"][3])
        c.vline(fx, 20, 29, R["blue"][4])
        c.hline(fx, fx + 1, 29, R["steel"][4])

    # --- CLASS A 7px DEEP 3/4 BUTCHER-BLOCK MAPLE WORKBENCH TOP (x=2..45, y=13..19) ---
    c.rect(2, 13, 45, 19, R["cream"][4])
    c.hline(3, 44, 13, R["cream"][5])
    # Warm maple butcher-block lamination lines
    for ly in (15, 17):
        c.hline(3, 44, ly, R["cream"][3])
    c.vline(2, 13, 19, R["cedar"][2])
    c.vline(45, 13, 19, R["cedar"][2])
    c.hline(2, 45, 19, R["cream"][6])  # crisp 1px sunlit front edge bevel

    # Green/teal self-healing cutting mat in center of tabletop (x=16..29, y=14..18)
    c.rect(16, 14, 29, 18, R["teal"][2])
    c.hline(17, 28, 14, R["teal"][3])
    for gx in (19, 22, 25):
        c.vline(gx, 15, 17, R["teal"][3])

    # --- OVERHEAD GANTRY RISER, TOP SHELF & ROLL DISPENSERS (x=5..42, y=1..13) ---
    # Left & right vertical blue steel riser uprights
    for ux in (5, 41):
        c.rect(ux, 2, ux + 1, 14, R["blue"][2])
        c.vline(ux, 2, 14, R["blue"][4])
    # Crossbar axle at y=8
    c.hline(7, 40, 8, R["steel"][2])

    # Top riser shelf (3px 3/4 plane: x=4..43, y=2..4) + fulfillment supplies on top
    c.rect(4, 2, 43, 4, R["steel"][4])
    c.hline(4, 43, 2, R["steel"][5])
    c.hline(4, 43, 4, R["blue"][2])
    # Supplies on top shelf: red fragile tape rolls, white poly-mailers, small kraft mailers
    c.rect(8, 0, 11, 2, R["red"][3])
    c.set(9, 1, R["white"][5])
    c.rect(12, 1, 14, 2, R["red"][4])
    c.rect(17, 0, 23, 2, R["white"][5])
    c.hline(18, 22, 1, R["blue"][3])
    c.rect(26, 0, 32, 2, R["cedar"][4])
    c.hline(26, 32, 0, R["cedar"][5])
    c.rect(35, 1, 39, 2, R["yellow"][4])

    # Left Horizontal Kraft-Paper Roll Dispenser (x=8..22, y=6..10)
    c.rect(8, 6, 22, 10, R["cedar"][4])
    c.hline(8, 22, 6, R["cedar"][6])   # top cylindrical highlight
    c.hline(8, 22, 7, R["cedar"][5])
    c.hline(8, 22, 9, R["cedar"][3])
    c.hline(8, 22, 10, R["cedar"][2])  # underside roll shadow
    # Hanging kraft paper sheet edge + cutter bar
    c.hline(8, 22, 11, R["steel"][3])
    c.hline(9, 20, 12, R["cedar"][5])

    # Right Horizontal Translucent Bubble-Wrap Roll Dispenser (x=25..39, y=6..10)
    c.rect(25, 6, 39, 10, R["glass"][5])
    c.hline(25, 39, 6, R["coolwhite"][5])
    c.hline(25, 39, 7, R["glass"][6])
    c.hline(25, 39, 10, R["glass"][3])
    # Crisp bubbly air-cell glints across roll
    for bx in range(26, 39, 2):
        c.set(bx, 8, R["white"][6])
        c.set(bx + 1, 9, R["coolwhite"][4])
    c.hline(26, 38, 11, R["glass"][6])

    # --- WORKBENCH TABLETOP PROPS (Open Box, Tape Gun, Digital Scale, Label Printer) ---
    # 1) Open brown shipping carton being packed on left (x=5..14, y=10..17)
    c.rect(6, 11, 13, 17, R["cedar"][3])
    c.rect(7, 11, 12, 13, R["wood"][1])  # open interior
    # White bubble/air-pillow dunnage peeking inside open box!
    c.rect(8, 11, 11, 12, R["white"][5])
    c.set(9, 11, R["glass"][5])
    # Folded-out top cardboard flaps
    c.hline(5, 6, 11, R["cedar"][5])
    c.hline(13, 14, 11, R["cedar"][5])
    c.hline(6, 13, 14, R["cedar"][5])
    draw_shipping_label(c, 8, 15, w=4, h=2)
    # Handheld yellow/red packing tape gun resting next to carton (x=15..17, y=16..17)
    c.rect(15, 16, 16, 17, R["yellow"][4])
    c.set(17, 17, R["red"][4])

    # 2) Digital stainless shipping parcel scale (x=20..27, y=13..18)
    c.rect(20, 13, 27, 16, R["steel"][5])  # 4px 3/4 stainless weighing platter
    c.hline(21, 26, 13, R["steel"][6])
    c.rect(20, 17, 27, 18, R["kuro"][1])
    c.hline(22, 25, 17, R["green"][4])  # glowing green LCD weight digits

    # 3) Thermal Barcode Label Printer on right (Class A mini-cube: x=31..40, y=10..18)
    c.box34(31, 10, 40, 17, 3, R["kuro"], outline_idx=0, front_idx=2, top_idx=3, rim_idx=4, shadow_idx=1)
    # Smoke-blue media viewing window on top lid
    c.rect(33, 11, 38, 12, R["glass"][3])
    c.set(32, 14, R["green"][4])  # status LED
    # Crisp white shipping barcode label peeling out the front slot onto bench!
    c.rect(33, 15, 38, 18, R["white"][6])
    c.hline(34, 37, 16, R["kuro"][2])  # barcode bars
    c.set(35, 17, R["red"][4])

    return c.img


# ==============================================================================
# 8. mo2k-c18-pallet-stack-wd (2x2 -> 32x32, Class A)
# ==============================================================================
def gen_pallet_stack_wd() -> Image.Image:
    c = Canvas(32, 32)

    # Ground contact shadow under pallet stack & turntable
    c.rect(2, 28, 30, 30, R["asphalt"][0])
    c.hline(3, 29, 30, R["asphalt"][0])

    # --- RIGHT HALF: STRETCH-FILM PALLET-WRAPPING TURNTABLE STAND (x=15..30, y=2..29) ---
    # 3/4 Elliptical Steel Floor Turntable Disc (6px top ellipse: x=15..29, y=22..28)
    c.ellipse_fill(15, 23, 29, 29, R["steel"][1])  # 2px thick steel rim skirt
    c.ellipse_fill(15, 22, 29, 27, R["steel"][3])  # 6px 3/4 top turntable platter
    c.ellipse_fill(16, 23, 28, 26, R["steel"][4])
    # Center turntable cross-slot & fork entry notches
    c.hline(18, 26, 25, R["steel"][2])
    c.vline(22, 23, 26, R["steel"][2])
    # Yellow/black safety rim ticks on front curve of turntable
    for tx in range(17, 28, 2):
        c.set(tx, 27, R["yellow"][4] if (tx % 4 == 1) else R["kuro"][1])

    # Tall Vertical Blue/Steel Wrapper Mast Tower at Rear-Right (x=24..29, y=2..23)
    c.box34(24, 2, 29, 23, 2, R["blue"], outline_idx=0, front_idx=2, top_idx=4, rim_idx=5, shadow_idx=1)
    # Amber beacon on top of mast
    c.rect(26, 0, 27, 1, R["orange"][4])
    c.set(26, 0, R["yellow"][5])
    # Vertical carriage chain channel down mast front
    c.vline(25, 5, 22, R["kuro"][1])
    c.vline(26, 5, 22, R["steel"][3])
    # Operator PLC control box on right side of mast (x=27..30, y=9..14)
    c.rect(27, 9, 30, 14, R["coolwhite"][3])
    c.vline(30, 9, 14, R["steel"][1])
    c.set(28, 10, R["green"][4])
    c.set(28, 12, R["red"][4])

    # Sliding Stretch-Film Roll Carriage (x=20..25, y=9..18)
    c.rect(22, 9, 25, 10, R["steel"][4])   # top roll spindle arm
    c.rect(22, 17, 25, 18, R["steel"][3])  # bottom roll spindle arm
    # Glossy vertical cylinder of clear/cyan stretch-wrap film (x=20..23, y=10..17)
    c.rect(20, 10, 23, 17, R["glass"][5])
    c.vline(20, 10, 17, R["coolwhite"][5])
    c.vline(21, 10, 17, R["white"][6])  # bright vertical specular highlight
    c.vline(23, 10, 17, R["glass"][3])
    # Tensioned translucent film sheet stretching slightly toward turntable
    c.line(20, 12, 18, 16, R["coolwhite"][4])
    c.line(20, 16, 18, 22, R["glass"][5])

    # --- LEFT HALF: NEAT STACK OF 5 WEATHERED PINE EURO-PALLETS (x=2..17, y=9..29) ---
    # Drop shadow cast by pallet stack onto left edge of turntable
    c.vline(18, 22, 28, R["steel"][1])

    # Class A 6px 3/4 Top Pine Deck Plane (x=2..17, y=9..14)
    c.rect(2, 9, 17, 14, R["wood"][1])  # dark slat gaps between deck boards
    slat_tones = [R["cedar"][5], R["straw"][4], R["cedar"][4], R["cedar"][5], R["straw"][3]]
    for idx, sy in enumerate((9, 10, 12, 13, 14)):
        col = slat_tones[idx]
        c.hline(2, 17, sy, col)
        c.set(2, sy, R["wood"][2])
        c.set(17, sy, R["wood"][2])
        # Nail head dots along left, center, right stringers
        for nx in (3, 9, 16):
            c.set(nx, sy, R["wood"][3] if sy != 14 else R["cedar"][6])
    # Crisp sunlit front top plank edge at y=14
    c.hline(3, 16, 14, R["cedar"][6])

    # 5 Stacked Front Euro-Pallet Courses (y=15..29, 3px per pallet!)
    for p_idx, py in enumerate((15, 18, 21, 24, 27)):
        # Alternate slightly weathered pine vs cedar tones per pallet so all 5 layers read distinctly
        top_plank = R["cedar"][4] if (p_idx % 2 == 0) else R["straw"][3]
        block_col = R["cedar"][3] if (p_idx % 2 == 0) else R["wood"][4]
        c.hline(2, 17, py, top_plank)
        c.set(2, py, R["wood"][1])
        c.set(17, py, R["wood"][1])
        # Dark fork-entry tunnels
        c.hline(2, 17, py + 1, R["ink"][0])
        # 3 heavy timber spacer blocks (left x=2..4, center x=8..10, right x=15..17)
        c.hline(2, 4, py + 1, block_col)
        c.hline(8, 10, py + 1, R["cedar"][3])
        c.hline(15, 17, py + 1, R["wood"][3])
        # Tiny dark "EPAL" stamp dot on left/right block
        c.set(3, py + 1, R["wood"][1])
        # Bottom runner slats
        c.hline(2, 17, py + 2, R["wood"][2])
        c.hline(5, 7, py + 2, R["wood"][1])
        c.hline(11, 14, py + 2, R["wood"][1])

    return c.img


# ==============================================================================
# 9. mo2k-c18-warehouse-scale (2x2 -> 32x32, Class A)
# ==============================================================================
def gen_warehouse_scale() -> Image.Image:
    c = Canvas(32, 32)

    # Ground contact shadow
    c.rect(2, 28, 30, 30, R["asphalt"][0])
    c.hline(3, 29, 30, R["asphalt"][0])

    # --- TALL STAINLESS INDICATOR POLE & DIGITAL LED WEIGHT READOUT (x=15..28, y=2..16) ---
    # Rear floor mounting bracket & black armored load-cell cable
    c.rect(20, 13, 24, 16, R["kuro"][1])
    c.set(19, 14, R["kuro"][2])
    c.set(18, 15, R["kuro"][1])
    # Gleaming vertical stainless pole (x=21..22, y=8..15)
    c.vline(21, 8, 15, R["steel"][5])
    c.vline(22, 8, 15, R["steel"][2])

    # Angled Digital LED Weight Readout Head (x=14..28, y=2..8)
    c.box34(14, 2, 28, 8, 2, R["steel"], outline_idx=1, front_idx=3, top_idx=5, rim_idx=6, shadow_idx=2)
    # Recessed dark display bezel (x=15..27, y=5..7)
    c.rect(15, 5, 27, 7, R["ink"][0])
    # Distinct separated green LED weight digits ("1 4 8") + red TARE button
    for gx in (16, 18, 19, 21, 22):
        c.set(gx, 5, R["green"][5])
        c.set(gx, 6, R["green"][4])
    c.set(18, 5, R["ink"][0])  # shape '4' notch
    c.set(25, 6, R["red"][4])    # TARE key
    c.set(26, 6, R["yellow"][4]) # ZERO key

    # --- CLASS A HEAVY DIAMOND-PLATE STEEL FLOOR SCALE PLATFORM (x=2..29, y=15..29) ---
    # 10px Deep 3/4 Diamond-Plate Weighing Deck (x=2..29, y=15..24)
    c.rect(2, 15, 29, 24, R["tile"][2])
    c.rect(3, 16, 28, 23, R["tile"][3])
    c.hline(3, 28, 15, R["steel"][4])  # rear top bevel
    c.vline(2, 15, 25, R["steel"][1])
    c.vline(29, 15, 25, R["steel"][1])

    # Crisp industrial diamond-plate checker glints across exposed deck
    for dy in range(16, 24):
        offset = (dy % 2) * 2
        for dx in range(4 + offset, 28, 4):
            c.set(dx, dy, R["steel"][5])
            if dx + 1 <= 27:
                c.set(dx + 1, dy, R["tile"][2])

    # 4 Yellow corner load-cell leveling caps inset on scale deck
    for lx, ly in ((4, 16), (27, 16), (4, 23), (27, 23)):
        c.set(lx, ly, R["yellow"][4])

    # 1px Crisp Front Platform Bevel Edge (y=24)
    c.hline(3, 28, 24, R["steel"][6])

    # Heavy Steel Front Frame & Sloped Drive-On Approach Ramp Lip (y=25..28)
    c.rect(2, 25, 29, 26, R["steel"][1])
    c.hline(3, 28, 25, R["tile"][1])
    # Sloped front ramp apron with yellow/black safety edge stripes
    c.rect(2, 27, 29, 28, R["steel"][3])
    c.hline(2, 29, 27, R["steel"][4])
    for hx in (3, 4, 6, 7, 24, 25, 27, 28):
        c.set(hx, 28, R["yellow"][4] if (hx % 2 == 1) else R["kuro"][1])
    c.hline(8, 23, 28, R["steel"][2])

    # Heavy Banded Cargo Carton being weighed on left-rear of scale deck (x=5..13, y=10..19)
    # Keeps 65%+ of diamond-plate scale deck prominently visible while linking visually to live LED weight!
    c.hline(5, 14, 20, R["tile"][1])  # parcel shadow on steel deck
    draw_carton(c, 5, 10, 13, 19, top_h=4, ramp_name="cedar", label_pos=(7, 15))
    c.vline(9, 10, 19, R["yellow"][4])  # heavy yellow poly cargo strap

    return c.img


# ==============================================================================
# 10. mo2k-c18-hand-truck-dolly (2x2 -> 32x32, Class C)
# ==============================================================================
def gen_hand_truck_dolly() -> Image.Image:
    c = Canvas(32, 32)

    # Ground contact shadow
    c.rect(4, 28, 30, 30, R["asphalt"][0])
    c.hline(5, 29, 30, R["asphalt"][0])

    # Rear casters recessed 2px higher for Class C 3/4 depth (y=24..28)
    for rx in (8, 24):
        c.rect(rx, 24, rx + 2, 25, R["steel"][2])
        c.rect(rx, 25, rx + 2, 28, R["kuro"][1])

    # --- ROYAL-BLUE PLASTIC PLATFORM DECK WITH GREY RUBBER BUMPER RIM (x=4..29, y=20..25) ---
    c.rect(5, 20, 29, 23, R["blue"][3])
    c.hline(5, 28, 20, R["blue"][4])
    # Non-slip textured dots on visible blue deck perimeter
    for dx in range(6, 29, 2):
        c.set(dx, 22, R["blue"][2])
    # Wrap-around grey non-marking rubber bumper edge (y=24..25)
    c.rect(4, 24, 29, 25, R["coolwhite"][3])
    c.hline(4, 29, 24, R["coolwhite"][4])
    c.hline(4, 29, 25, R["steel"][2])

    # Front heavy rubber casters (y=26..30)
    for fx in (6, 23):
        c.rect(fx, 26, fx + 2, 27, R["steel"][4])
        c.rect(fx, 27, fx + 2, 30, R["kuro"][0])
        c.set(fx + 1, 28, R["kuro"][2])
        c.set(fx + 1, 27, R["steel"][5])

    # --- TALL STACK OF TAPED BROWN MOVING BOXES & CARGO STRAPS (x=8..27, y=3..23) ---
    # Lower-left heavy box (x=8..18, y=13..22)
    draw_carton(c, 8, 13, 18, 22, top_h=3, ramp_name="floorwood", label_pos=(10, 18))
    # Lower-right carton (x=18..27, y=14..23)
    draw_carton(c, 18, 14, 27, 23, top_h=3, ramp_name="cedar", label_pos=(21, 19), fragile=True)

    # Upper-left tall moving carton (x=9..18, y=3..13 — 5px 3/4 top plane!)
    draw_carton(c, 9, 3, 18, 13, top_h=5, ramp_name="cedar", tape_col=R["cream"][4], label_pos=(11, 9))
    # Upper-right parcel (x=18..26, y=6..14 — 4px 3/4 top plane!)
    draw_carton(c, 18, 6, 26, 14, top_h=4, ramp_name="cream", tape_col=R["cedar"][4], label_pos=(20, 11), fragile=True)

    # Taut High-Vis Orange/Yellow Ratchet Cargo Straps cinching over 3/4 box tops down to blue deck!
    # Left strap
    c.vline(14, 3, 23, R["orange"][4])
    c.vline(14, 3, 7, R["yellow"][4])  # sunlit strap across top plane
    c.rect(13, 14, 15, 15, R["steel"][5])  # metal ratchet tensioner buckle
    c.set(14, 24, R["kuro"][1])  # hook under deck rim
    # Right strap
    c.vline(22, 6, 23, R["orange"][3])
    c.vline(22, 6, 9, R["yellow"][4])
    c.set(22, 24, R["kuro"][1])

    # --- FOLDING TUBULAR STEEL PUSH HANDLE ON LEFT (Class C 3/4 depth bars: x=3..8, y=7..24) ---
    # Rear handle upright (recessed: x=6..7, y=7..20)
    c.vline(6, 7, 20, R["coolwhite"][3])
    c.vline(7, 7, 20, R["steel"][2])
    # Mid steel crossbar & kick-release folding bar
    c.line(4, 15, 6, 13, R["coolwhite"][4])
    c.line(4, 21, 6, 19, R["steel"][3])
    # Front handle upright (foreground: x=3..4, y=9..23)
    c.vline(3, 9, 23, R["coolwhite"][5])
    c.vline(4, 9, 23, R["steel"][3])
    # Hinged deck brackets
    c.rect(3, 22, 5, 23, R["kuro"][2])
    c.rect(6, 19, 7, 20, R["kuro"][2])
    # Cushioned black foam top push-grip bar (3/4 diagonal from rear-top to front-top: x=3..7, y=6..9)
    c.line(6, 6, 3, 9, R["kuro"][3])
    c.line(7, 7, 4, 9, R["kuro"][1])
    c.set(5, 7, R["kuro"][4])

    return c.img


GENERATORS = {
    "mo2k-c18-pallet-rack-3t": gen_pallet_rack_3t,
    "mo2k-c18-forklift-yellow": gen_forklift_yellow,
    "mo2k-c18-pallet-jack-hand": gen_pallet_jack_hand,
    "mo2k-c18-parcel-conveyor": gen_parcel_conveyor,
    "mo2k-c18-roll-cage-cart": gen_roll_cage_cart,
    "mo2k-c18-loading-dock-b": gen_loading_dock_b,
    "mo2k-c18-packing-bench-w": gen_packing_bench_w,
    "mo2k-c18-pallet-stack-wd": gen_pallet_stack_wd,
    "mo2k-c18-warehouse-scale": gen_warehouse_scale,
    "mo2k-c18-hand-truck-dolly": gen_hand_truck_dolly,
}


def verify_image(item_id: str, img: Image.Image, expected_w: int, expected_h: int) -> dict[str, int]:
    if img.size != (expected_w, expected_h):
        raise AssertionError(f"{item_id}: expected {(expected_w, expected_h)}, got {img.size}")
    pv = 0
    av = 0
    black = 0
    opaque = 0
    for r, g, b, a in img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata():
        if a == 0:
            continue
        if a != 255:
            av += 1
        opaque += 1
        if (r, g, b) == (0, 0, 0):
            black += 1
        if (r, g, b) not in ALLOWED_RGB:
            pv += 1
    if pv or av or black:
        raise AssertionError(f"{item_id} QA FAIL: pv={pv}, av={av}, pure_black={black}")
    return {"opaque": opaque, "pv": pv, "av": av, "black": black}


def build_preview_4x(items: list[dict], rendered: dict[str, Image.Image]) -> None:
    scale = 4
    cols = 2
    rows = (len(items) + cols - 1) // cols
    card_w = 340
    card_h = 248
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c18_b01 (Warehouse Racks, Forklift & Parcel Sorting) | 4x + 1x QA Sheet",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, item in enumerate(items):
        item_id = item["id"]
        img = rendered[item_id]
        col_i = idx % cols
        row_i = idx // cols
        cx = pad + col_i * (card_w + 12)
        cy = header_h + row_i * (card_h + 12)

        # Card background & border
        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(40, 40, 56, 255), outline=(84, 88, 110, 255))

        # Checkerboard stage area
        stage_x0, stage_y0 = cx + 10, cy + 34
        stage_w, stage_h = card_w - 20, card_h - 44
        for ty in range(stage_y0, stage_y0 + stage_h, 16):
            for tx in range(stage_x0, stage_x0 + stage_w, 16):
                c_bg = (52, 52, 70, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (46, 46, 62, 255)
                draw.rectangle(
                    [tx, ty, min(stage_x0 + stage_w - 1, tx + 15), min(stage_y0 + stage_h - 1, ty + 15)],
                    fill=c_bg,
                )

        # Label bar
        label = f"{idx + 1:02d}. {item_id}  [{item['w']}x{item['h']} | {img.width}x{img.height}px | Class {item['formClass']}]"
        draw.text((cx + 10, cy + 10), label, fill=(242, 232, 196, 255), font=font)

        # 4x sprite centered-left in stage
        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        ux = stage_x0 + (stage_w - 56 - up.width) // 2
        uy = stage_y0 + (stage_h - up.height) // 2
        # Subtle 16px tile grid outline around 4x footprint
        for gx in range(0, up.width + 1, 16 * scale):
            draw.line([(ux + gx, uy), (ux + gx, uy + up.height)], fill=(72, 76, 96, 255))
        for gy in range(0, up.height + 1, 16 * scale):
            draw.line([(ux, uy + gy), (ux + up.width, uy + gy)], fill=(72, 76, 96, 255))
        sheet.alpha_composite(up, (ux, uy))

        # 1x actual-size inset on right side of card
        ix = stage_x0 + stage_w - 52 + (44 - img.width) // 2
        iy = stage_y0 + (stage_h - img.height) // 2
        draw.text((stage_x0 + stage_w - 38, stage_y0 + 6), "1x", fill=(168, 174, 176, 255), font=font)
        sheet.alpha_composite(img, (ix, iy))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch = catalog["batches"]["c18_b01"]
    items = batch["items"]

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: dict[str, Image.Image] = {}

    for item in items:
        item_id = item["id"]
        w_px = item["w"] * 16
        h_px = item["h"] * 16
        img = GENERATORS[item_id]()
        stats = verify_image(item_id, img, w_px, h_px)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered[item_id] = img
        print(f"OK  {item_id:28s} {w_px:2d}x{h_px:2d}  Class {item['formClass']}  opaque={stats['opaque']:4d}  pv=0 av=0 black=0")

    build_preview_4x(items, rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
