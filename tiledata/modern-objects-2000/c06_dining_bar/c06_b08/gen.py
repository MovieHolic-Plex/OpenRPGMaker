#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c06_b08.

Commercial back-kitchen refrigeration, washing, prep, exhaust & bulk storage (10 items).
100% locked to fable-city.json, strict binary alpha (0 / 255), zero #000000,
and strict 3/4 top-down orthographic projection (Form Classes A / B / C).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
PALETTE_PATH = REPO / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Pixel-exact RGBA canvas with helper primitives (binary alpha only)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = c

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def brushed_panel(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: list[tuple[int, int, int, int]],
        base_idx: int = 4,
        phase: int = 0,
    ) -> None:
        """Satin brushed stainless steel shading: smooth wide specular band + subtle grain."""
        w = max(1, x1 - x0 + 1)
        h = max(1, y1 - y0 + 1)
        cx = x0 + (w * 0.34) + (phase % 3) - 1
        for y in range(y0, y1 + 1):
            # Wide diagonal sheen sweeping down-right from upper-left
            sheen_x = cx + (y - y0) * 0.55
            for x in range(x0, x1 + 1):
                dist = abs(x - sheen_x)
                idx = base_idx
                if dist < 1.3:
                    idx = min(len(ramp) - 1, base_idx + 2)
                elif dist < 3.4:
                    idx = min(len(ramp) - 1, base_idx + 1)
                elif x > x1 - max(2, w // 5) or y > y1 - max(1, h // 5):
                    idx = max(1, base_idx - 1)
                # Subtle horizontal brushed steel grain (non-stripy)
                if dist >= 3.4 and (x + y * 5 + phase) % 13 == 0:
                    idx = min(len(ramp) - 1, idx + 1)
                self.set(x, y, ramp[idx])

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
    ) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c06-fridge-com-4door (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------
def draw_fridge_com_4door() -> Path:
    c = Canvas(48, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    asph = R["asphalt"]

    # Ground contact shadow (bottom-right offset)
    c.rect(4, 45, 46, 46, asph[0])
    c.rect(45, 9, 46, 45, asph[0])

    # Heavy commercial casters / stainless legs (y=42..45)
    for lx in (5, 19, 27, 40):
        c.rect(lx, 42, lx + 2, 45, st[1])
        c.vline(lx, 42, 44, st[4])
        c.vline(lx + 1, 42, 45, st[3])
        c.hline(lx, lx + 2, 45, kr[0])
    # Under-chassis shadow skirt
    c.rect(4, 42, 43, 43, kr[1])

    # Main cabinet outer silhouette (x=2..44, y=2..42)
    c.box(2, 2, 44, 42, st[0], st[3])

    # Deep 3/4 rectangular top plane (y=3..8 -> 6px interior + 1px front rim = 7px top!)
    c.rect(3, 3, 43, 7, st[4])
    c.hline(3, 43, 3, st[5])
    c.hline(4, 30, 4, cw[4])
    # Rooftop condenser compressor shroud on top deck (x=6..27, y=1..6)
    c.box(6, 1, 27, 6, st[1], st[3])
    c.hline(7, 26, 2, st[5])
    c.rect(7, 3, 26, 4, st[4])
    # Condenser top fan grille & copper pipe detail
    c.rect(9, 2, 15, 4, st[2])
    for gx in (10, 12, 14):
        c.vline(gx, 2, 4, st[1])
    for gx in range(18, 25, 2):
        c.vline(gx, 3, 5, st[1])
    c.hline(28, 33, 5, R["orange"][3])
    c.hline(28, 33, 6, st[2])

    # Front top lip & 1px under-eave shadow
    c.hline(3, 43, 8, cw[4])
    c.hline(3, 24, 8, cw[5])
    c.hline(3, 43, 9, st[1])

    # Upper compressor control header fascia (y=10..14)
    c.rect(3, 10, 43, 14, st[3])
    c.hline(3, 43, 10, st[5])
    # Left brand badge plate
    c.rect(5, 11, 10, 13, st[1])
    c.hline(6, 9, 12, R["blue"][4])
    # Center digital temp controller (-02°C glowing teal/green LED)
    c.box(18, 10, 28, 14, kr[0], kr[1])
    c.hline(20, 21, 12, R["teal"][4])
    c.set(23, 11, R["teal"][5])
    c.set(23, 12, R["teal"][4])
    c.set(25, 12, R["green"][4])
    c.set(19, 12, R["red"][3])  # compressor active dot
    # Right louvered intake slots on header
    for vx in range(31, 42, 3):
        c.hline(vx, vx + 1, 11, st[1])
        c.hline(vx, vx + 1, 13, st[1])
        c.hline(vx, vx + 1, 12, st[4])

    # Header divider seam
    c.hline(2, 44, 15, st[0])

    # 4 Split Reach-In Doors (2 cols x 2 rows)
    # Cols: left=(4..21), center mullion=(22..24), right=(25..42)
    # Rows: top=(16..28), mid mullion=(29..30), bot=(31..41)
    c.rect(3, 16, 43, 41, st[2])  # frame bed
    # Center mullions
    c.rect(22, 16, 24, 41, st[3])
    c.vline(23, 16, 41, st[4])
    c.rect(3, 29, 43, 30, st[3])
    c.hline(3, 43, 29, st[1])
    c.hline(3, 43, 30, st[4])

    doors = [
        (4, 16, 21, 28, True, 0),    # Top-left
        (25, 16, 42, 28, False, 3),  # Top-right
        (4, 31, 21, 41, True, 5),    # Bottom-left
        (25, 31, 42, 41, False, 2),  # Bottom-right
    ]
    for dx0, dy0, dx1, dy1, is_left, ph in doors:
        c.box(dx0, dy0, dx1, dy1, st[1])
        c.brushed_panel(dx0 + 1, dy0 + 1, dx1 - 1, dy1 - 1, st, base_idx=4, phase=ph)
        # Bevel highlight top & left of each door
        c.hline(dx0 + 1, dx1 - 1, dy0 + 1, cw[4] if is_left else st[5])
        c.vline(dx0 + 1, dy0 + 1, dy1 - 1, st[5])
        c.hline(dx0 + 1, dx1 - 1, dy1 - 1, st[2])
        # Heavy recessed vertical pull handle near center mullion
        hx = dx1 - 3 if is_left else dx0 + 2
        hy0, hy1 = dy0 + 3, dy1 - 3
        c.rect(hx, hy0, hx + 1, hy1, kr[1])
        bar_x = hx + 1 if is_left else hx
        c.vline(bar_x, hy0, hy1, cw[5])
        c.set(bar_x, hy0, st[5])
        c.set(bar_x, hy1, st[3])
        # Outer heavy hinge knuckles
        hinge_x = dx0 if is_left else dx1
        c.vline(hinge_x, dy0 + 2, dy0 + 3, st[5])
        c.vline(hinge_x, dy1 - 3, dy1 - 2, st[5])
        # Keyhole lock at inner corner
        kx = dx1 - 2 if is_left else dx0 + 2
        c.set(kx, dy0 + 1, st[1])

    # Left outer highlight & right outer shaded edge
    c.vline(3, 3, 41, st[5])
    c.vline(43, 9, 41, st[2])
    return c.save("mo2k-c06-fridge-com-4door")


# ---------------------------------------------------------------------------
# 2. mo2k-c06-prep-table-steel (3x2 = 48x32, Class A)
# ---------------------------------------------------------------------------
def draw_prep_table_steel() -> Path:
    c = Canvas(48, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    cr = R["cream"]
    asph = R["asphalt"]

    # Ground shadow
    c.rect(3, 29, 45, 30, asph[0])
    c.rect(4, 28, 44, 28, asph[1])

    # Back legs (darker, shifted slightly inward/upward for 3/4 depth)
    for lx in (5, 40):
        c.rect(lx, 17, lx + 1, 27, st[1])
        c.vline(lx, 17, 26, st[2])

    # Lower stainless undershelf (3/4 plane y=21..26)
    c.box(4, 21, 43, 26, st[1], st[3])
    c.hline(5, 42, 22, st[4])
    c.hline(5, 42, 25, st[5])
    c.hline(5, 42, 26, st[1])

    # Items stored on lower shelf: stacked gastronorm pans & stainless mixing bowl
    # Left stack of hotel pans
    c.box(7, 19, 17, 24, st[1], st[4])
    c.hline(8, 16, 20, cw[4])
    c.hline(7, 17, 22, st[2])
    # Center stack
    c.box(19, 20, 27, 24, st[1], st[4])
    c.hline(20, 26, 21, st[5])
    # Right stainless prep bowl
    c.ellipse_fill(35, 22, 4.5, 2.5, st[2])
    c.ellipse_fill(35, 21, 4.0, 2.0, st[5])
    c.ellipse_fill(35, 20.6, 3.0, 1.2, st[3])
    c.hline(33, 37, 22, cw[4])

    # Front tubular stainless legs (bright chrome)
    for lx in (3, 42):
        c.rect(lx, 17, lx + 2, 29, st[1])
        c.vline(lx + 1, 17, 28, st[5])
        c.vline(lx, 17, 28, st[3])
        c.hline(lx, lx + 2, 29, st[2])  # bullet foot

    # Main commercial stainless worktop (Class A: rear splash y=3..5, top deck y=6..14, bullnose front y=15..17)
    # Rear 2.5px backsplash
    c.box(2, 3, 45, 6, st[0], st[4])
    c.hline(3, 44, 4, cw[5])
    c.hline(3, 44, 5, st[3])

    # Deep 3/4 worktable top plane (y=6..14 -> 9px deep!)
    c.box(2, 6, 45, 17, st[0], st[4])
    for y in range(7, 15):
        for x in range(3, 45):
            idx = 5 if (x + y * 2) % 9 in (0, 1) else 4
            if y == 7:
                idx = 3  # crease shadow below backsplash
            c.set(x, y, st[idx])

    # Bullnose front edge (y=15) + apron (y=16) + under-shadow (y=17)
    c.hline(3, 44, 14, cw[5])
    c.hline(3, 44, 15, st[5])
    c.hline(3, 44, 16, st[2])
    c.hline(3, 44, 17, st[0])

    # --- Top props: Thick HDPE cutting board + knife + fresh prep + 3 Cambro gastro-bins ---
    # Thick white/cream commercial cutting board (x=5..23, y=7..13)
    c.rect(5, 8, 23, 13, cr[2])       # board thickness & shadow
    c.rect(5, 7, 23, 12, cr[5])       # board top surface
    c.hline(6, 22, 7, cr[6])
    c.hline(5, 23, 12, cr[4])
    c.hline(5, 23, 13, st[2])         # shadow on steel
    # Chopped green scallions & diced red bell pepper on board
    for gx, gy in ((8, 9), (9, 8), (10, 9), (9, 10), (11, 9)):
        c.set(gx, gy, R["green"][4])
    c.set(8, 8, R["green"][5])
    for rx, ry in ((13, 10), (14, 9), (15, 10), (14, 11)):
        c.set(rx, ry, R["red"][3])
    c.set(14, 10, R["red"][4])
    # Chef's Santoku knife resting diagonally/horizontally on right side of board
    c.rect(17, 8, 21, 9, cw[5])
    c.hline(17, 21, 10, st[3])
    c.rect(21, 8, 23, 9, R["darkwood"][1])

    # Three commercial 1/6 Cambro prep pans along right rear/side (x=26..43, y=5..13)
    bins = [
        (26, 31, R["red"][3], R["red"][4]),        # Diced tomatoes
        (32, 37, R["foliage"][4], R["foliage"][5]), # Chopped herbs/lettuce
        (38, 43, R["yellow"][3], R["yellow"][4]),   # Lemon/garlic/corn mise
    ]
    for bx0, bx1, c_dark, c_lit in bins:
        # Stainless flange rim
        c.box(bx0, 6, bx1, 12, st[1], st[2])
        c.hline(bx0, bx1, 6, cw[4])
        # Food fill inside 3/4 pan opening
        c.rect(bx0 + 1, 8, bx1 - 1, 11, c_dark)
        c.hline(bx0 + 1, bx1 - 1, 8, c_lit)
        c.set(bx0 + 2, 9, c_lit)
        # Front pan lip
        c.hline(bx0, bx1, 12, st[5])
        c.hline(bx0 + 1, bx1 - 1, 13, st[2])

    return c.save("mo2k-c06-prep-table-steel")


# ---------------------------------------------------------------------------
# 3. mo2k-c06-sink-com-3comp (4x2 = 64x32, Class A)
# ---------------------------------------------------------------------------
def draw_sink_com_3comp() -> Path:
    c = Canvas(64, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    gl = R["glass"]
    wh = R["white"]
    bl = R["blue"]
    tl = R["teal"]
    asph = R["asphalt"]

    # Ground shadow
    c.rect(3, 29, 61, 30, asph[0])

    # Tubular stainless legs & crossbars (y=19..29)
    for lx in (5, 57):  # outer drainboard legs
        c.rect(lx, 19, lx + 1, 29, st[2])
        c.vline(lx, 19, 28, st[4])
    for lx in (14, 48):  # main tub front legs
        c.rect(lx, 23, lx + 2, 29, st[1])
        c.vline(lx + 1, 23, 28, st[5])
        c.vline(lx, 23, 28, st[3])
    # Side & rear stretcher bars
    c.hline(6, 14, 26, st[2])
    c.hline(50, 57, 26, st[2])
    c.hline(16, 48, 27, st[2])
    # Center drain manifold PVC/chrome pipes under the 3 bowls
    for px in (19, 31, 43):
        c.vline(px, 24, 27, st[3])
        c.vline(px + 1, 24, 27, st[1])
    c.hline(19, 44, 26, st[3])

    # Rear stainless backsplash across full 60px width (x=2..61, y=7..9)
    c.box(2, 7, 61, 10, st[0], st[4])
    c.hline(3, 60, 8, cw[5])
    c.hline(3, 60, 9, st[3])

    # --- Left & Right ribbed drainboards (x=2..12 and x=51..61, y=10..19) ---
    for dx0, dx1 in ((2, 12), (51, 61)):
        c.box(dx0, 10, dx1, 19, st[0], st[4])
        # 3/4 top ribbed plane (y=10..16)
        for ry in (11, 13, 15):
            c.hline(dx0 + 1, dx1 - 1, ry, st[3])
            c.hline(dx0 + 1, dx1 - 1, ry + 1, st[5])
        c.hline(dx0 + 1, dx1 - 1, 16, cw[4])
        # Short front apron (y=17..18)
        c.hline(dx0 + 1, dx1 - 1, 17, st[3])
        c.hline(dx0 + 1, dx1 - 1, 18, st[2])
    # Gusset brace triangles under drainboards
    c.set(12, 20, st[2])
    c.set(51, 20, st[2])

    # Dish rack with stacked clean white plates on Left Drainboard (x=3..11, y=6..15)
    c.box(3, 9, 11, 15, bl[1], bl[3])
    c.hline(4, 10, 10, bl[4])
    # Vertical white ceramic plates standing in rack
    for px in (4, 6, 8, 10):
        c.vline(px, 7, 12, wh[6])
        c.set(px, 12, wh[4])

    # Overturned drying steel stockpot on Right Drainboard (x=53..59, y=8..14)
    c.box(53, 9, 59, 14, st[1], st[4])
    c.hline(54, 58, 9, cw[5])
    c.vline(54, 10, 13, st[5])
    c.set(52, 11, st[2])  # pot ear handle
    c.set(60, 11, st[2])

    # --- Center 3-Compartment Deep Wash Sink Body (x=12..51, y=10..24) ---
    c.box(12, 10, 51, 24, st[0], st[4])
    # Top deck dividers & rim
    c.rect(13, 10, 50, 16, st[5])
    c.hline(13, 50, 16, cw[5])  # crisp front rim of sink deck

    # Front deep tub apron (y=17..23) with per-compartment satin sheen & vertical basin seams
    c.brushed_panel(13, 17, 24, 23, st, base_idx=4, phase=0)
    c.brushed_panel(26, 17, 37, 23, st, base_idx=4, phase=1)
    c.brushed_panel(39, 17, 50, 23, st, base_idx=4, phase=2)
    c.hline(13, 50, 17, st[2])  # overhang shadow below front rim
    c.hline(13, 50, 23, st[2])
    # Seam grooves between the 3 compartments on front apron
    for sx in (25, 38):
        c.vline(sx, 17, 23, st[1])
        c.vline(sx + 1, 17, 23, st[5])

    # Three deep recessed sink compartments in 3/4 view (y=11..15)
    # Tub 1: Soapy wash (x=14..23)
    c.box(14, 11, 24, 15, st[1], gl[4])
    c.hline(15, 23, 12, st[2])  # inner back tub wall visible in 3/4
    c.rect(15, 13, 23, 14, gl[5])
    # White soap foam clusters
    for fx, fy in ((15, 13), (16, 13), (17, 14), (20, 13), (21, 13), (22, 14)):
        c.set(fx, fy, wh[6])
    c.set(18, 13, wh[5])

    # Tub 2: Clear rinse water (x=26..36)
    c.box(26, 11, 37, 15, st[1], gl[3])
    c.hline(27, 36, 12, st[2])
    c.rect(27, 13, 36, 14, gl[4])
    c.hline(28, 32, 13, gl[6])  # water highlight ripple

    # Tub 3: Sanitize compartment (x=39..49)
    c.box(39, 11, 49, 15, st[1], tl[3])
    c.hline(40, 48, 12, st[2])
    c.rect(40, 13, 48, 14, tl[4])
    c.hline(41, 45, 13, tl[5])

    # --- Tall Iconic Commercial Spring Pre-Rinse Sprayer & Swivel Spout (x=26..38, y=0..11) ---
    # Wall/deck mixing valve body at y=7..9
    c.rect(28, 7, 33, 9, st[2])
    c.hline(29, 32, 7, cw[5])
    c.set(27, 8, R["red"][3])   # hot lever
    c.set(34, 8, bl[4])         # cold lever
    # Lower swivel add-on pot-filler spout reaching left-center
    c.hline(26, 30, 6, st[5])
    c.set(26, 7, cw[5])
    # Wall stabilizer bracket at y=4
    c.hline(28, 31, 4, st[3])
    # Tall coiled chrome spring riser & arched gooseneck (y=0..7)
    for sy in range(1, 7):
        col = cw[5] if sy % 2 == 1 else st[2]
        c.hline(30, 31, sy, col)
    c.hline(31, 35, 0, st[5])
    c.hline(32, 34, 0, cw[5])
    c.set(36, 1, st[4])
    c.vline(36, 2, 6, st[3])
    c.vline(37, 2, 6, st[1])
    # Hanging trigger pre-rinse spray valve + squeeze handle + blue bumper nozzle over center tub
    c.rect(35, 6, 37, 8, st[5])
    c.set(38, 6, st[4])         # squeeze lever
    c.hline(35, 37, 9, bl[3])   # blue rubber spray nozzle ring
    c.set(36, 10, gl[6])        # fine water jet droplet

    return c.save("mo2k-c06-sink-com-3comp")


# ---------------------------------------------------------------------------
# 4. mo2k-c06-dishwash-hood-com (2x3 = 32x48, Class A)
# ---------------------------------------------------------------------------
def draw_dishwash_hood_com() -> Path:
    c = Canvas(32, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]
    bl = R["blue"]
    asph = R["asphalt"]

    # Ground shadow
    c.rect(5, 45, 28, 46, asph[0])
    c.rect(27, 12, 28, 45, asph[0])

    # 4 heavy flanged stainless legs (y=41..45)
    for lx in (6, 23):
        c.rect(lx, 41, lx + 2, 45, st[1])
        c.vline(lx + 1, 41, 44, st[5])
        c.vline(lx, 41, 44, st[3])
        c.hline(lx, lx + 2, 45, st[2])
    # Chemical feed tubes & pump box under skirt (red rinse-aid / blue detergent)
    c.rect(11, 41, 19, 43, kr[1])
    c.vline(13, 41, 44, bl[4])
    c.vline(17, 41, 44, R["red"][3])

    # --- Upper Box & Hood (x=5..26, y=4..25) ---
    c.box(5, 4, 26, 25, st[0], st[4])

    # Deep 3/4 rectangular top plane (y=5..9 -> 5px interior + 1px front lip = 6px!)
    c.rect(6, 5, 25, 9, st[4])
    c.hline(6, 25, 5, st[5])
    c.hline(7, 20, 6, cw[4])
    # Top steam exhaust vent chimney on roof
    c.box(12, 3, 19, 6, st[1], st[3])
    c.hline(13, 18, 4, st[5])
    # Front top lip + 1px shadow
    c.hline(6, 25, 9, cw[5])
    c.hline(6, 25, 10, st[1])

    # Control fascia at top front (y=11..14)
    c.rect(6, 11, 25, 14, st[3])
    c.box(8, 11, 16, 14, kr[0], kr[1])
    c.hline(9, 11, 12, R["green"][4])   # 82C wash/rinse temp LED
    c.hline(13, 14, 12, R["orange"][4])
    c.set(19, 12, R["green"][4])        # cycle start button
    c.set(22, 12, R["red"][3])          # stop button
    c.hline(5, 26, 15, st[0])

    # Sliding stainless pass-through hood chamber (y=16..24)
    c.brushed_panel(6, 16, 25, 24, st, base_idx=4, phase=2)
    c.vline(6, 16, 24, cw[4])
    c.vline(25, 16, 24, st[2])

    # Wrap-around U-shaped stainless pull-down hood handle bar (x=2..29, y=19..24)
    # Side pivot arms attached to hood sides
    c.rect(2, 19, 4, 23, st[2])
    c.vline(3, 19, 23, st[5])
    c.rect(27, 19, 29, 23, st[1])
    c.vline(28, 19, 23, st[4])
    # Projecting horizontal front grab bar across y=22..23
    c.hline(2, 29, 22, cw[5])
    c.hline(2, 29, 23, st[3])
    c.hline(3, 28, 24, st[0])

    # --- Slightly open steaming wash gap / dish-rack rail (y=25..28) ---
    c.rect(5, 25, 26, 28, kr[1])
    # Blue peg commercial dish rack & white ceramic plates peeking inside
    c.rect(7, 27, 24, 28, bl[3])
    c.hline(7, 24, 27, bl[4])
    for px in range(8, 23, 3):
        c.vline(px, 25, 26, wh[6])
        c.set(px + 1, 26, wh[4])

    # --- Hot crisp steam wisps curling from top vent & hood opening (binary alpha!) ---
    steam_pts = [
        # Top vent wisps
        (10, 1, cw[4]), (11, 2, wh[6]), (11, 1, cw[5]),
        (15, 0, cw[4]), (16, 1, wh[6]), (15, 2, cw[5]),
        (20, 1, cw[5]), (21, 2, cw[4]),
        # Side steam puffs escaping from hot pass-through hood seam
        (2, 25, wh[6]), (1, 24, cw[5]), (1, 23, cw[4]), (3, 26, cw[5]),
        (29, 25, wh[6]), (30, 24, cw[5]), (30, 23, cw[4]), (28, 26, cw[4]),
    ]
    for sx, sy, sc in steam_pts:
        c.set(sx, sy, sc)

    # --- Lower wash tank & machine base cabinet (x=5..26, y=29..41) ---
    c.box(5, 29, 26, 41, st[0], st[3])
    c.hline(6, 25, 29, cw[4])  # catch tray lip
    c.brushed_panel(6, 30, 25, 40, st, base_idx=3, phase=4)
    # Recessed lower service panel & louver vents
    c.box(8, 32, 23, 39, st[1], st[3])
    for ly in (34, 36, 38):
        c.hline(10, 21, ly, st[1])
        c.hline(10, 21, ly - 1, st[4])

    return c.save("mo2k-c06-dishwash-hood-com")


# ---------------------------------------------------------------------------
# 5. mo2k-c06-metro-rack-kitchen (2x3 = 32x48, Class C)
# ---------------------------------------------------------------------------
def draw_metro_rack_kitchen() -> Path:
    c = Canvas(32, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    cr = R["cream"]
    wh = R["white"]
    asph = R["asphalt"]

    # Ground shadow
    c.rect(4, 45, 29, 46, asph[0])

    # Back chrome vertical posts (shifted inward/upward & darker for Class C 3/4 depth)
    for bx in (5, 25):
        c.vline(bx, 2, 43, st[2])
        c.vline(bx + 1, 2, 43, st[1])

    def draw_wire_shelf(y_top: int) -> None:
        """3/4 chrome wire-mesh shelf deck (3px top + 1px bright wire truss front)."""
        c.box(3, y_top, 28, y_top + 3, st[1], st[3])
        for x in range(4, 28):
            c.set(x, y_top + 1, st[4] if x % 2 == 0 else st[3])
            c.set(x, y_top + 2, st[5] if x % 2 == 1 else st[3])
        # Serrated chrome wire truss front edge
        for x in range(3, 29):
            c.set(x, y_top + 3, cw[5] if x % 2 == 0 else st[4])

    # Draw 5 wire shelves back-to-front with stocked pantry items on each!
    # --- Tier 5 (Bottom shelf y=41..44) ---
    draw_wire_shelf(41)
    # Brown burlap potato/onion sack (left, x=5..14, y=36..42)
    cd = R["cedar"]
    c.box(5, 37, 14, 42, cd[1], cd[3])
    c.hline(6, 13, 36, cd[4])
    c.rect(6, 37, 12, 39, cd[4])
    c.set(8, 38, cd[5])
    c.hline(7, 11, 40, R["red"][2])  # printed burlap band
    # Blue heavy plastic bottle/veg crate (right, x=16..26, y=36..42)
    nv = R["navy"]
    c.box(16, 36, 26, 42, nv[0], nv[3])
    c.hline(17, 25, 36, nv[4])
    c.hline(17, 25, 37, nv[2])
    for gx in (18, 21, 24):
        c.vline(gx, 39, 41, nv[1])

    # --- Tier 4 (y=32..35): Plump stacked 20kg bulk flour & rice sacks ---
    draw_wire_shelf(32)
    # Lower flour sack (x=5..16, y=30..33) + upper flour sack (x=5..15, y=27..30)
    c.box(5, 30, 16, 33, wh[1], wh[4])
    c.hline(6, 15, 31, wh[5])
    c.hline(8, 13, 32, R["blue"][3])
    c.box(5, 27, 15, 30, wh[1], wh[5])
    c.hline(6, 14, 27, wh[6])
    c.hline(6, 13, 28, wh[6])
    c.hline(7, 12, 29, R["red"][3])  # red bakery flour stripe
    # Cream sugar / rice sack on right (x=17..26, y=28..33)
    c.box(17, 28, 26, 33, cr[1], cr[4])
    c.hline(18, 25, 28, cr[6])
    c.rect(18, 29, 24, 30, cr[5])
    c.hline(19, 24, 31, R["green"][3])

    # --- Tier 3 (y=23..26): Dark soy sauce jugs & #10 tomato cans ---
    draw_wire_shelf(23)
    dw = R["darkwood"]
    # Two bulk commercial soy sauce gallon jugs (x=5..10, x=11..16)
    for jx in (5, 11):
        c.box(jx, 19, jx + 4, 24, dw[0], dw[2])
        c.vline(jx + 1, 20, 23, dw[3])
        c.rect(jx + 1, 18, jx + 3, 19, R["red"][3])  # red screw cap
        c.rect(jx + 1, 21, jx + 3, 22, cr[5])        # label
        c.set(jx + 2, 21, R["red"][3])
    # Two #10 commercial tomato cans (x=18..21, x=22..26)
    for cx0 in (18, 22):
        c.box(cx0, 19, cx0 + 3, 24, R["red"][0], R["red"][3])
        c.hline(cx0 + 1, cx0 + 2, 19, st[5])  # tin top lid
        c.vline(cx0 + 1, 20, 23, R["red"][4])
        c.set(cx0 + 2, 21, R["yellow"][4])

    # --- Tier 2 (y=14..17): Giant 18L rectangular steel cooking oil tins ---
    draw_wire_shelf(14)
    # Tin 1: Golden Canola/Tempura 18L rectangular steel can (x=5..14, y=8..15)
    c.box(5, 8, 14, 15, st[1], R["yellow"][3])
    c.hline(6, 13, 8, st[5])       # 3/4 tin top plane
    c.hline(6, 13, 9, cw[4])
    c.set(8, 8, R["red"][3])       # red pour spout cap
    c.rect(6, 10, 13, 14, R["yellow"][4])
    c.vline(13, 10, 14, R["yellow"][2])
    c.hline(7, 11, 12, R["red"][3])
    # Tin 2: Sesame / Olive oil 18L green-and-steel tin (x=16..25, y=8..15)
    c.box(16, 8, 25, 15, st[1], R["green"][3])
    c.hline(17, 24, 8, st[5])
    c.hline(17, 24, 9, st[4])
    c.set(22, 8, R["yellow"][4])
    c.rect(17, 10, 24, 14, R["green"][3])
    c.vline(17, 10, 14, R["green"][4])
    c.rect(19, 11, 22, 13, cr[5])

    # --- Tier 1 (Top shelf y=5..8): Stacked stainless gastronorm hotel pans & lids ---
    draw_wire_shelf(5)
    # Left stack of stainless hotel pans (x=5..15, y=2..6)
    c.box(5, 2, 15, 6, st[1], st[4])
    c.hline(6, 14, 2, cw[5])
    c.hline(5, 15, 4, st[2])
    c.hline(6, 14, 5, st[5])
    # Right clear/white Cambro storage tub with blue lid (x=17..26, y=2..6)
    c.box(17, 3, 26, 6, st[2], cw[4])
    c.hline(17, 26, 2, R["blue"][3])
    c.hline(18, 25, 2, R["blue"][4])

    # Front chrome vertical posts drawn over front corners (x=3..4 and x=27..28)
    for fx in (3, 27):
        c.vline(fx, 3, 45, cw[5] if fx == 3 else st[4])
        c.vline(fx + 1, 3, 45, st[2])
        # Black leveling feet / caster sockets
        c.hline(fx, fx + 1, 45, R["kuro"][0])
        # Shelf collar rings every 9px
        for sy in (8, 17, 26, 35, 44):
            c.set(fx, sy, st[5])
            c.set(fx + 1, sy, st[1])

    return c.save("mo2k-c06-metro-rack-kitchen")


# ---------------------------------------------------------------------------
# 6. mo2k-c06-grease-hood-wall (4x2 = 64x32, Class B)
# ---------------------------------------------------------------------------
def draw_grease_hood_wall() -> Path:
    c = Canvas(64, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    yl = R["yellow"]

    # Strict vertical sides (NO trapezoid!), Class B exhaust canopy mounted high
    # Two rectangular exhaust duct risers on top (x=13..23 and x=40..50, y=0..6)
    for dx0, dx1 in ((13, 23), (40, 50)):
        c.box(dx0, 0, dx1, 6, st[0], st[3])
        c.hline(dx0 + 1, dx1 - 1, 1, st[5])  # 3/4 duct collar rim
        c.hline(dx0 + 1, dx1 - 1, 2, st[2])
        c.brushed_panel(dx0 + 1, 3, dx1 - 1, 5, st, base_idx=4, phase=dx0)
        # Flange seam & bolts where duct meets canopy deck
        c.hline(dx0 - 1, dx1 + 1, 6, st[1])
        c.set(dx0, 5, cw[4])
        c.set(dx1, 5, st[2])

    # Ceiling threaded suspension rods at outer corners
    for rx in (5, 58):
        c.vline(rx, 0, 5, st[3])
        c.vline(rx + 1, 0, 5, st[1])

    # Main stainless exhaust canopy box (x=2..61, y=6..29)
    c.box(2, 6, 61, 29, st[0], st[3])

    # 3/4 Flat horizontal top deck of canopy (y=6..11 -> 6px deep!)
    c.rect(3, 7, 60, 10, st[4])
    c.hline(3, 60, 7, st[5])
    # Subtle welded panel seam lines on top deck
    for sx in (21, 42):
        c.vline(sx, 7, 10, st[3])
        c.vline(sx + 1, 7, 10, st[5])
    # Crisp front top edge of canopy + 1px bevel
    c.hline(3, 60, 11, cw[5])
    c.hline(3, 60, 12, st[2])

    # Vertical front brushed stainless canopy fascia (y=13..19) — 3 welded satin panels
    c.brushed_panel(3, 13, 20, 19, st, base_idx=4, phase=0)
    c.brushed_panel(22, 13, 41, 19, st, base_idx=4, phase=1)
    c.brushed_panel(43, 13, 60, 19, st, base_idx=4, phase=2)
    c.vline(3, 7, 28, st[5])
    c.vline(60, 12, 28, st[2])
    # Welded vertical fascia seams & corner rivets
    for sx in (21, 42):
        c.vline(sx, 13, 19, st[2])
        c.vline(sx + 1, 13, 19, cw[4])
    # Fire-suppression (Ansul) stainless conduit & status badge on left front
    c.rect(5, 15, 9, 17, R["red"][2])
    c.hline(6, 8, 16, R["red"][4])
    # Hood fan & light rocker switch plate on right front
    c.box(53, 14, 58, 18, st[1], st[2])
    c.set(55, 16, R["green"][4])
    c.set(57, 16, yl[4])

    # Front lower overhang lip (y=20)
    c.hline(2, 61, 20, st[1])
    c.hline(3, 60, 19, cw[4])

    # --- Recessed underside plenum with angled stainless grease baffle filters (y=21..28) ---
    c.rect(4, 21, 59, 28, kr[1])  # deep shaded hood interior cavity

    # 5 gleaming commercial ribbed stainless grease baffle filters inside cavity
    baffle_ranges = [(5, 13), (15, 23), (27, 36), (40, 48), (50, 58)]
    for bx0, bx1 in baffle_ranges:
        c.box(bx0, 21, bx1, 27, st[1], st[3])
        for x in range(bx0 + 1, bx1):
            col = st[5] if (x - bx0) % 2 == 1 else st[2]
            c.vline(x, 22, 26, col)
        # Small center filter pull-tab handle
        mx = (bx0 + bx1) // 2
        c.hline(mx - 1, mx + 1, 24, cw[5])

    # Two warm vapor-proof globe work lights mounted inside plenum (x=24..26 and x=37..39)
    for lx in (24, 37):
        c.rect(lx, 21, lx + 2, 25, yl[3])
        c.rect(lx, 22, lx + 1, 24, yl[5])
        c.set(lx + 1, 23, R["cream"][6])

    # Rear grease gutter rail & right-corner removable grease drip cup
    c.hline(3, 60, 28, st[3])
    c.hline(3, 60, 29, st[0])
    # Hanging stainless grease trap cup at right underside (x=56..60, y=28..31)
    c.box(56, 28, 60, 31, st[0], st[4])
    c.vline(57, 29, 30, cw[4])

    return c.save("mo2k-c06-grease-hood-wall")


# ---------------------------------------------------------------------------
# 7. mo2k-c06-handwash-sink-com (1x2 = 16x32, Class A)
# ---------------------------------------------------------------------------
def draw_handwash_sink_com() -> Path:
    c = Canvas(16, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["teal"]

    # Subtle wall/floor shadow below wall-hung P-trap
    c.rect(4, 29, 12, 30, R["asphalt"][1])

    # --- Upper Wall Hygiene Accessories (y=1..10) ---
    # Left: Wall-mounted liquid soap / sanitizer dispenser (x=2..5, y=3..9)
    c.box(2, 3, 5, 9, cw[1], wh[5])
    c.hline(3, 4, 3, wh[6])       # 2px mini top cap
    c.rect(3, 5, 4, 6, tl[4])     # green-teal sanitizer level window
    c.hline(3, 4, 8, cw[3])       # push bar

    # Right: Commercial paper-towel dispenser box (x=6..13, y=1..9)
    c.box(6, 1, 13, 8, cw[0], cw[3])
    # 3px 3/4 top lid of dispenser (y=2..3)
    c.rect(7, 2, 12, 3, cw[5])
    c.hline(7, 12, 4, cw[2])
    c.rect(7, 5, 12, 7, cw[4])
    # Dark dispense slot + crisp folded white paper towel sheet hanging out!
    c.hline(7, 12, 8, R["kuro"][1])
    c.rect(8, 8, 11, 10, wh[6])
    c.hline(9, 11, 10, wh[4])

    # --- Compact Wall-Hung Stainless Hand-Wash Sink (x=2..13, y=12..24) ---
    # Chrome gooseneck faucet rising above splashback (x=7..9, y=10..14)
    c.vline(7, 11, 14, cw[5])
    c.hline(7, 9, 10, st[5])
    c.set(9, 11, st[3])
    c.set(5, 13, R["red"][3])     # hot wrist blade
    c.set(10, 13, R["blue"][4])   # cold wrist blade

    # Stainless backsplash & side splash wings (y=12..14)
    c.box(2, 12, 13, 15, st[0], st[4])
    c.hline(3, 12, 13, cw[4])

    # Class A 3/4 sink deck & oval basin opening (y=15..19 -> 5px deep top plane!)
    c.box(2, 15, 13, 23, st[0], st[4])
    c.rect(3, 15, 12, 19, st[5])
    # Recessed dark stainless basin bowl interior
    c.rect(4, 16, 11, 18, st[2])
    c.hline(5, 10, 16, st[1])     # inner rear basin wall
    c.hline(5, 10, 18, st[3])
    c.set(7, 17, R["kuro"][0])    # drain hole
    c.set(9, 12, R["glass"][5])   # water droplet at nozzle
    # Front rim highlight + apron (y=19..23)
    c.hline(3, 12, 19, cw[5])
    c.hline(3, 12, 20, st[4])
    c.hline(3, 12, 21, st[3])
    c.hline(3, 12, 22, st[2])

    # Wall brackets & chrome P-trap drain pipe underneath (y=24..28)
    c.vline(3, 24, 26, st[2])
    c.vline(12, 24, 26, st[1])
    # Chrome P-trap
    c.vline(7, 24, 27, st[5])
    c.vline(8, 24, 28, st[2])
    c.hline(7, 10, 27, st[4])
    c.hline(8, 11, 26, st[2])

    return c.save("mo2k-c06-handwash-sink-com")


# ---------------------------------------------------------------------------
# 8. mo2k-c06-ingredient-bins (2x2 = 32x32, Class A)
# ---------------------------------------------------------------------------
def draw_ingredient_bins() -> Path:
    c = Canvas(32, 32)
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    gl = R["glass"]
    st = R["steel"]
    asph = R["asphalt"]

    # Ground shadow under both rolling bins
    c.rect(3, 29, 15, 30, asph[0])
    c.rect(18, 29, 30, 30, asph[0])

    bins = [
        # (x0, x1, is_flour)
        (2, 14, True),
        (17, 29, False),
    ]
    for x0, x1, is_flour in bins:
        # Caster wheels peeking below (y=27..29)
        for wx in (x0 + 2, x1 - 3):
            c.rect(wx, 27, wx + 1, 29, asph[1])
            c.set(wx, 28, asph[3])

        # Molded white polyethylene vertical body (strict vertical walls x0..x1, y=5..27)
        c.box(x0, 5, x1, 27, cw[0], wh[4])

        # --- Deep 3/4 Top Plane (y=5..12 -> 8px deep!) ---
        # Rear molded white top hood (y=6..8)
        c.rect(x0 + 1, 6, x1 - 1, 8, wh[5])
        c.hline(x0 + 1, x1 - 1, 6, wh[6])

        # Slanted/flat clear polycarbonate sliding access window lid (y=9..12)
        c.box(x0 + 1, 8, x1 - 1, 12, cw[1], gl[5])
        if is_flour:
            # Snowy white flour mound + blue/aluminum scoop visible inside window!
            c.rect(x0 + 2, 9, x1 - 2, 11, wh[6])
            c.hline(x0 + 2, x0 + 5, 9, gl[6])   # clear lid specular streak
            # Scoop handle inside flour bin
            c.hline(x0 + 6, x0 + 9, 10, R["blue"][4])
            c.set(x0 + 5, 10, st[5])
        else:
            # Warm cream-white rice grain fill visible through clear polycarbonate lid
            c.rect(x0 + 2, 9, x1 - 2, 11, cr[5])
            for rx in range(x0 + 2, x1 - 1, 2):
                c.set(rx, 10, cr[6])
            c.hline(x0 + 2, x0 + 5, 9, gl[6])   # clear lid reflection
            c.hline(x0 + 7, x0 + 9, 10, st[5])  # metal scoop

        # Molded front lid handle bar & 1px under-rim shadow (y=12..14)
        c.hline(x0 + 1, x1 - 1, 12, wh[6])
        c.hline(x0 + 3, x1 - 3, 13, cw[4])
        c.hline(x0 + 1, x1 - 1, 14, cw[1])

        # Front molded body shading (y=15..26): left lit, right shaded, corner rib
        for y in range(15, 27):
            c.set(x0 + 1, y, wh[6])
            c.set(x0 + 2, y, wh[5])
            for x in range(x0 + 3, x1 - 2):
                c.set(x, y, wh[4])
            c.set(x1 - 2, y, wh[3])
            c.set(x1 - 1, y, wh[2])

        # Color-coded commercial kitchen ingredient label plate on front (y=17..20)
        accent = R["blue"] if is_flour else R["orange"]
        c.box(x0 + 3, 17, x1 - 3, 20, cw[1], wh[6])
        c.hline(x0 + 4, x1 - 4, 18, accent[3])
        c.hline(x0 + 4, x0 + 6, 19, cw[2])

        # Molded lower bumper rib
        c.hline(x0 + 2, x1 - 2, 24, wh[5])
        c.hline(x0 + 2, x1 - 2, 25, wh[2])

    return c.save("mo2k-c06-ingredient-bins")


# ---------------------------------------------------------------------------
# 9. mo2k-c06-pot-rack-hanging (3x1 = 48x16, Class C)
# ---------------------------------------------------------------------------
def draw_pot_rack_hanging() -> Path:
    c = Canvas(48, 16)
    st = R["steel"]
    cw = R["coolwhite"]
    kr = R["kuro"]
    org = R["orange"]
    br = R["brick"]

    # --- Top Stainless Wall-Mounted Pot Shelf / Double Bar Rail (x=2..45, y=1..4) ---
    # Wall shadow under bar
    c.hline(3, 45, 5, st[1])
    # 3px 3/4 shelf rail (y=1..3) + front bar (y=4)
    c.box(2, 1, 45, 4, st[0], st[4])
    c.hline(3, 44, 2, st[5])
    c.hline(3, 44, 3, cw[5])
    # Heavy wall mounting brackets at ends & middle
    for bx in (3, 23, 43):
        c.rect(bx, 0, bx + 1, 4, st[2])
        c.set(bx, 1, cw[5])

    # S-hooks along the rail
    hook_xs = [7, 16, 25, 33, 37, 42]
    for hx in hook_xs:
        c.vline(hx, 3, 5, cw[5])

    # 1. Left: Gleaming round Copper Sauté Pan (cx=7.5, cy=10.5, r=4)
    c.ellipse_fill(8.5, 11.0, 4.0, 3.8, st[1])       # wall drop shadow
    c.vline(7, 5, 7, kr[1])                          # handle stem
    c.vline(8, 5, 7, st[4])
    c.ellipse_fill(7.5, 10.5, 4.2, 4.0, br[1])       # dark copper outline
    c.ellipse_fill(7.5, 10.5, 3.3, 3.1, org[3])      # copper body
    c.ellipse_fill(6.8, 9.8, 2.0, 1.8, org[4])       # warm left-top highlight
    c.set(6, 9, org[5])
    c.set(7, 9, R["rooftile"][6])                    # bright specular gleam

    # 2. Second: Seasoned Black Cast-Iron Skillet (cx=16.5, cy=10.5, r=4)
    c.ellipse_fill(17.5, 11.2, 3.8, 3.6, st[1])
    c.vline(16, 5, 7, kr[0])
    c.vline(17, 5, 7, kr[3])
    c.ellipse_fill(16.5, 10.5, 4.0, 3.8, kr[0])
    c.ellipse_fill(16.5, 10.5, 3.1, 2.9, kr[2])
    c.ellipse_fill(16.2, 10.2, 2.0, 1.8, kr[3])
    c.set(15, 9, st[4])                              # oiled iron sheen
    c.set(13, 10, kr[0])                             # cast-iron pour spout lip

    # 3. Third: Medium Copper Saucepan (x=22..28, y=7..14)
    c.rect(23, 8, 29, 14, st[1])                     # wall shadow
    c.vline(25, 5, 8, st[4])                         # brass/steel handle
    c.vline(26, 5, 8, org[2])
    c.box(22, 8, 28, 14, br[1], org[3])
    c.hline(23, 27, 9, st[5])                        # tinned/stainless inner rim
    c.vline(23, 10, 13, org[5])
    c.vline(24, 10, 13, org[4])
    c.vline(27, 10, 13, br[2])

    # 4. Fourth: Giant Commercial Stainless Soup Ladle (x=31..35, y=5..15)
    c.vline(33, 5, 11, cw[5])
    c.vline(34, 5, 11, st[2])
    # Rounded ladle bowl cup
    c.rect(31, 12, 35, 13, st[4])
    c.hline(32, 34, 11, st[1])
    c.hline(32, 34, 14, st[1])
    c.vline(31, 12, 13, st[1])
    c.vline(35, 12, 13, st[1])
    c.hline(32, 34, 12, cw[5])
    c.hline(32, 34, 13, st[3])

    # 5. Fifth: Perforated Stainless Skimmer / Mesh Strainer (x=36..39, y=5..14)
    c.vline(37, 5, 10, cw[4])
    c.vline(38, 5, 10, st[2])
    c.box(36, 10, 39, 14, st[1], st[4])
    c.set(37, 11, cw[5])
    c.set(38, 12, st[2])

    # 6. Sixth: Gleaming Small Copper/Steel Chef Pan on right (x=40..46, y=7..14)
    c.vline(42, 5, 7, st[4])
    c.vline(43, 5, 7, st[1])
    c.box(40, 7, 45, 14, st[0], st[4])
    c.hline(41, 44, 8, cw[5])
    c.vline(41, 9, 13, cw[4])
    c.vline(42, 9, 13, st[5])
    c.vline(44, 9, 13, st[2])

    return c.save("mo2k-c06-pot-rack-hanging")


# ---------------------------------------------------------------------------
# 10. mo2k-c06-ice-bin-rolling (2x2 = 32x32, Class A)
# ---------------------------------------------------------------------------
def draw_ice_bin_rolling() -> Path:
    c = Canvas(32, 32)
    kw = R["kawara"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    asph = R["asphalt"]

    # Ground shadow
    c.rect(4, 29, 29, 30, asph[0])
    c.rect(28, 14, 29, 29, asph[0])

    # Heavy commercial swivel & rear casters (y=26..29)
    for wx in (6, 23):
        c.rect(wx, 26, wx + 2, 29, asph[0])
        c.vline(wx + 1, 27, 28, st[3])
        c.set(wx, 26, st[4])

    # Molded rear ergonomic push handles rising at back corners (y=3..6)
    for hx in (4, 24):
        c.box(hx, 3, hx + 3, 6, kw[0], kw[3])
        c.hline(hx + 1, hx + 2, 4, kw[5])

    # Main insulated slate-grey polyethylene ice caddy body (x=4..27, y=5..27)
    c.box(4, 5, 27, 27, kw[0], kw[3])

    # --- Deep 3/4 Top Deck & Half-Open Sliding Hatch (y=5..13 -> 9px deep!) ---
    c.rect(5, 6, 26, 13, kw[4])
    # Rear slid-back ribbed hatch lid (y=6..9)
    c.box(6, 5, 25, 9, kw[1], kw[4])
    c.hline(7, 24, 6, kw[6])
    c.hline(7, 24, 7, kw[3])
    c.hline(7, 24, 8, kw[5])

    # Open chilled ice compartment (x=6..25, y=9..12) packed with clustered bar ice cubes!
    c.box(6, 9, 25, 13, kw[0], gl[3])
    # Clustered 2x2 / 2x1 crystalline ice chunks with cool blue crevices (no 1px checkerboard)
    ice_clusters = [
        (7, 10, 8, 11, gl[6], wh[6]),
        (10, 10, 11, 11, cw[5], wh[6]),
        (13, 10, 15, 11, gl[5], gl[6]),
        (16, 10, 17, 12, cw[5], wh[6]),
        (8, 12, 10, 12, gl[5], cw[5]),
        (12, 11, 13, 12, gl[6], wh[6]),
        (23, 10, 24, 12, gl[5], wh[6]),
    ]
    for ix0, iy0, ix1, iy1, c_body, c_hi in ice_clusters:
        c.rect(ix0, iy0, ix1, iy1, c_body)
        c.set(ix0, iy0, c_hi)
    # Blue polycarbonate sanitary ice scoop resting diagonally on right side of ice well
    c.rect(19, 10, 22, 12, bl[4])
    c.hline(19, 21, 10, bl[5])
    c.hline(21, 23, 11, bl[2])

    # Thick front molded rim & overhang shadow (y=13..15)
    c.hline(5, 26, 13, kw[6])
    c.hline(5, 20, 13, cw[4])
    c.hline(5, 26, 14, kw[4])
    c.hline(5, 26, 15, kw[1])

    # --- Front Insulated Body with Structural Ribs & Bottom Drain Spigot (y=16..26) ---
    for y in range(16, 27):
        c.set(5, y, kw[5])
        c.set(6, y, kw[4])
        for x in range(7, 25):
            c.set(x, y, kw[3])
        c.set(25, y, kw[2])
        c.set(26, y, kw[1])

    # Molded horizontal reinforcement belt & front latch recess
    c.hline(6, 25, 18, kw[5])
    c.hline(6, 25, 19, kw[1])
    c.box(12, 16, 19, 18, kw[1], kw[2])
    c.hline(13, 18, 17, kw[5])

    # Recessed lower water-drain alcove with brass/white drain valve spigot (x=13..18, y=22..26)
    c.box(13, 22, 18, 26, kw[0], kw[1])
    c.rect(15, 23, 16, 25, wh[5])
    c.set(15, 23, R["orange"][4])  # valve twist knob

    # Molded bumper skirt at bottom
    c.hline(5, 26, 26, kw[2])

    return c.save("mo2k-c06-ice-bin-rolling")


def build_preview_4x(paths: list[Path]) -> Path:
    """Render a crisp 4x nearest-neighbor inspection grid of all 10 sprites."""
    cols = 5
    rows = 2
    cell_w = 280
    cell_h = 220
    canvas = Image.new("RGBA", (cols * cell_w, rows * cell_h), (30, 34, 44, 255))
    from PIL import ImageDraw

    draw = ImageDraw.Draw(canvas)
    for idx, p in enumerate(paths):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = row * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(46, 52, 66, 255),
            outline=(78, 86, 108, 255),
        )
        im = Image.open(p).convert("RGBA")
        label = f"{idx + 1}. {p.stem} ({im.width}x{im.height})"
        draw.text((x0 + 10, y0 + 6), label, fill=(235, 240, 250, 255))
        up = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = x0 + (cell_w - up.width) // 2
        py = y0 + 24 + ((cell_h - 30) - up.height) // 2
        canvas.alpha_composite(up, (px, py))
    canvas.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    paths = [
        draw_fridge_com_4door(),
        draw_prep_table_steel(),
        draw_sink_com_3comp(),
        draw_dishwash_hood_com(),
        draw_metro_rack_kitchen(),
        draw_grease_hood_wall(),
        draw_handwash_sink_com(),
        draw_ingredient_bins(),
        draw_pot_rack_hanging(),
        draw_ice_bin_rolling(),
    ]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {OUT_DIR}")
    print(f"Preview 4x written to {preview}")


if __name__ == "__main__":
    main()
