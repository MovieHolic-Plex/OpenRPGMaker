#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 3 Batch 13 (`b13_sf-apartment`).

Generates 6 Gold-standard 3/4 top-down Japanese ground-floor facades (`jp-city`):
  1. jp-ogv2-sf-apartment-7-R.png (112x48, 7x3) - Warm ceramic-tile manshon facade (door RIGHT, x=64..95)
  2. jp-ogv2-sf-apartment-8-L.png (128x48, 8x3) - Stately sandstone-tile apartment facade (door LEFT, x=16..47)
  3. jp-ogv2-sf-apartment-8-R.png (128x48, 8x3) - Matching 8-tile apartment facade (door RIGHT, x=80..111)
  4. jp-ogv2-sf-apartment-9-L.png (144x48, 9x3) - Grand brick-and-granite manshon w/ bike alcove (door LEFT, x=16..47)
  5. jp-ogv2-sf-apartment-9-R.png (144x48, 9x3) - Matching 9-tile grand manshon facade (door RIGHT, x=96..127)
  6. jp-ogv2-sf-office-5-L.png    ( 80x48, 5x3) - Polished granite & aluminum office facade (door LEFT, x=16..47)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
exact door column alignment with `before_strip_4x.png`, strict top-left lighting, and zero #000000 pixels.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# Shared 3/4 Architectural Craft Primitives (Strict Top-Left Lighting)
# =============================================================================

def draw_top_cornice(
    c: Canvas,
    deck_ramp: list[tuple[int, int, int, int]],
    trim_ramp: list[tuple[int, int, int, int]],
    joint_step: int = 8,
    ribbed: bool = False,
) -> None:
    """Render y=0..8 3/4 floor-ledge cornice with clear horizontal top surface (윗면)."""
    ink, kuro = R["ink"], R["kuro"]
    w = c.w
    # y=0: Structural seam under 2F wall
    for x in range(w):
        c.set(x, 0, kuro[0] if (x % 16 != 0) else ink[1])

    # y=1..5: Visible 3/4 slanted/horizontal top ledge plane (top-left lit)
    for y in range(1, 6):
        for x in range(w):
            # Subtle left-to-right falloff for top-left sun
            lr_bias = 0 if x < (w * 2 // 3) else -1
            if y == 1:
                col = deck_ramp[max(1, 3 + lr_bias)]
            elif y in (2, 3):
                col = deck_ramp[max(2, 4 + lr_bias)]
            elif y == 4:
                col = deck_ramp[max(3, 5 + lr_bias)]
            else:  # y == 5: bright sunlit front nosing of top surface
                col = deck_ramp[min(len(deck_ramp) - 1, 6 + lr_bias)]

            # Coping stone / metal expansion joints
            if x % joint_step == 0 and x > 0:
                col = deck_ramp[2] if y < 5 else deck_ramp[3]
            elif x % joint_step == 1 and y in (2, 3, 4):
                col = deck_ramp[min(len(deck_ramp) - 1, 6)]
            elif ribbed and (x % 4 == 2) and y in (2, 3, 4):
                col = deck_ramp[3]
            c.set(x, y, col)

    # Outer left sunlit bevel & right shaded end on cornice
    c.vline(0, 1, 7, kuro[1])
    c.vline(1, 1, 5, deck_ramp[min(len(deck_ramp) - 1, 6)])
    c.vline(w - 1, 1, 8, kuro[0])

    # y=6..7: Front fascia molding & dentil accents
    for x in range(1, w - 1):
        c.set(x, 6, trim_ramp[4] if (x % joint_step != 0) else trim_ramp[2])
        if x % 4 == 1:
            c.set(x, 7, trim_ramp[3])
        else:
            c.set(x, 7, trim_ramp[1])

    # y=8: Sharp underside drip shadow line
    c.hline(0, w - 1, 8, ink[0])


def fill_warm_ceramic_wall(c: Canvas, x0: int, x1: int, y0: int = 9, y1: int = 41) -> None:
    """Warm buff/terracotta Japanese manshon glazed porcelain tile courses (for 7-R)."""
    cha, kin, ced, aka, ink = R["cha"], R["kinari"], R["cedar"], R["aka"], R["ink"]
    for y in range(y0, y1 + 1):
        # Subtle pale-granite belt course at y=14..15 matching manshon trim
        if y == 14:
            for x in range(x0, x1 + 1):
                c.set(x, y, R["stone"][5] if (x % 8 != 0) else R["stone"][3])
            continue
        if y == 15:
            for x in range(x0, x1 + 1):
                c.set(x, y, cha[3])
            continue

        course = (y - y0) // 3
        dy = (y - y0) % 3
        stagger = (course % 2) * 4
        for x in range(x0, x1 + 1):
            if y == y0:
                c.set(x, y, cha[2])
                continue
            if y == y0 + 1:
                c.set(x, y, cha[3])
                continue
            dx = (x + stagger) % 8
            h_hash = (x * 7 + course * 13) % 11
            if dy == 2 or dx == 0:
                col = cha[3] if (dy == 2 and dx != 0) else cha[2]
            elif dy == 0 and dx == 1:
                col = cha[6]  # top-left glazed tile sheen
            elif dy == 0:
                col = cha[5] if h_hash < 8 else aka[5]
            else:
                if h_hash == 0:
                    col = aka[4]
                elif h_hash in (1, 2):
                    col = ced[4]
                elif h_hash == 3:
                    col = kin[2]
                else:
                    col = cha[4]
            c.set(x, y, col)
    c.vline(0, y0, y1, ink[1])
    c.vline(c.w - 1, y0, y1, ink[0])


def fill_sandstone_tile_wall(c: Canvas, x0: int, x1: int, y0: int = 9, y1: int = 41) -> None:
    """Stately warm cream/sandstone architectural tile courses (for 8-L / 8-R)."""
    crm, stn, kin, kaw, ink = R["cream"], R["stone"], R["kinari"], R["kawara"], R["ink"]
    for y in range(y0, y1 + 1):
        # Decorative slate/stone stringcourse at y=14..15
        if y == 14:
            for x in range(x0, x1 + 1):
                c.set(x, y, kaw[5] if (x % 8 != 0) else kaw[3])
            continue
        if y == 15:
            for x in range(x0, x1 + 1):
                c.set(x, y, kaw[2])
            continue

        course = (y - y0) // 3
        dy = (y - y0) % 3
        stagger = (course % 2) * 4
        for x in range(x0, x1 + 1):
            if y == y0:
                c.set(x, y, crm[1])
                continue
            if y == y0 + 1:
                c.set(x, y, crm[2] if ((x + stagger) % 8 != 0) else crm[1])
                continue
            dx = (x + stagger) % 8
            v_hash = (x * 5 + course * 11) % 9
            if dy == 2 or dx == 0:
                col = crm[2] if (dy == 2 and dx != 0) else stn[2]
            elif dy == 0 and dx == 1:
                col = crm[6]
            elif dy == 0:
                col = crm[5] if v_hash < 6 else kin[4]
            else:
                if v_hash == 0:
                    col = stn[5]
                elif v_hash == 1:
                    col = kin[3]
                else:
                    col = crm[4]
            c.set(x, y, col)
    c.vline(0, y0, y1, ink[1])
    c.vline(c.w - 1, y0, y1, ink[0])


def fill_heritage_brick_wall(c: Canvas, x0: int, x1: int, y0: int = 9, y1: int = 41) -> None:
    """Luxury crimson/russet vintage-manshon brick tile masonry (for 9-L / 9-R)."""
    brk, aka, cha, stn, ink = R["brick"], R["aka"], R["cha"], R["stone"], R["ink"]
    for y in range(y0, y1 + 1):
        # Carved pale-granite belt course at y=14..15
        if y == 14:
            for x in range(x0, x1 + 1):
                c.set(x, y, stn[6] if (x % 8 != 0) else stn[4])
            continue
        if y == 15:
            for x in range(x0, x1 + 1):
                c.set(x, y, stn[3])
            continue

        row = (y - y0) // 2
        is_mortar_h = ((y - y0) % 2 == 0)
        stagger = (row % 2) * 3
        for x in range(x0, x1 + 1):
            if y == y0:
                c.set(x, y, brk[1])
                continue
            if y == y0 + 1:
                c.set(x, y, brk[2])
                continue
            dx = (x + stagger) % 6
            b_hash = (x * 11 + row * 7) % 13
            if is_mortar_h and dx == 0:
                col = stn[2]
            elif is_mortar_h:
                col = stn[4] if b_hash < 4 else aka[3]
            elif dx == 0:
                col = brk[2]
            else:
                if b_hash == 0:
                    col = brk[2]  # kiln-dark clinker brick
                elif b_hash in (1, 2):
                    col = aka[6] if dx == 1 else aka[5]
                elif b_hash in (3, 4):
                    col = cha[5]
                elif dx == 1:
                    col = brk[5]
                else:
                    col = brk[4]
            c.set(x, y, col)
    c.vline(0, y0, y1, ink[1])
    c.vline(c.w - 1, y0, y1, ink[0])


def fill_polished_granite_wall(c: Canvas, x0: int, x1: int, y0: int = 9, y1: int = 41) -> None:
    """Polished cool granite & brushed steel architectural cladding (for office-5-L)."""
    cw, kaw, stl, wht, kuro = R["coolwhite"], R["kawara"], R["steel"], R["white"], R["kuro"]
    for y in range(y0, y1 + 1):
        course = (y - y0) // 4
        dy = (y - y0) % 4
        stagger = (course % 2) * 5
        for x in range(x0, x1 + 1):
            if y == y0:
                c.set(x, y, kuro[1])
                continue
            if y == y0 + 1:
                c.set(x, y, kaw[3])
                continue
            dx = (x + stagger) % 10
            g_hash = (x * 7 + y * 3) % 13
            if dy == 3 or dx == 0:
                col = kaw[3] if (dy == 3 and dx != 0) else kaw[2]
            elif dy == 0 and dx == 1:
                col = wht[5]
            elif dy == 0:
                col = cw[4]
            else:
                if g_hash == 0:
                    col = cw[5]  # crystalline granite fleck
                elif g_hash == 1:
                    col = kaw[5]
                elif g_hash == 2:
                    col = stl[5]
                else:
                    col = cw[3]
            c.set(x, y, col)
    c.vline(0, y0, y1, kuro[1])
    c.vline(c.w - 1, y0, y1, kuro[0])


def draw_granite_plinth(c: Canvas, x0: int, x1: int, dark: bool = False) -> None:
    """Draw y=42..47 3/4 projecting stone base plinth with top-lit ledge."""
    stn, pav, kuro, ink = R["stone"], R["pavement"], R["kuro"], R["ink"]
    ramp = kuro if dark else stn
    top_idx = 5 if dark else 5
    mid_idx = 3 if dark else 3
    shd_idx = 2 if dark else 2
    for x in range(x0, x1 + 1):
        joint = (x % 8 == 0 and x not in (0, c.w - 1))
        # y=42: Visible top ledge of base plinth
        c.set(x, 42, ramp[mid_idx] if joint else ramp[top_idx])
        c.set(x, 43, ramp[shd_idx] if joint else ramp[mid_idx + 1 if not dark else mid_idx])
        c.set(x, 44, ramp[shd_idx - 1] if joint else ramp[mid_idx])
        c.set(x, 45, ramp[shd_idx])
        c.set(x, 46, pav[1] if not dark else kuro[1])
        c.set(x, 47, ink[0] if not dark else kuro[0])
    if x0 == 0:
        c.vline(0, 42, 47, ink[0])
    if x1 == c.w - 1:
        c.vline(c.w - 1, 42, 47, ink[0])


def draw_granite_pilaster(c: Canvas, x0: int, w_px: int = 3, y0: int = 9, y1: int = 46, warm: bool = False) -> None:
    """Vertical rusticated stone pilaster with top-left bevel & block joints."""
    stn = R["cream"] if warm else R["stone"]
    ink = R["ink"]
    x1 = x0 + w_px - 1
    for y in range(y0, y1 + 1):
        is_joint = ((y - y0) % 5 == 0 and y > y0)
        for dx in range(w_px):
            x = x0 + dx
            if y == y0:
                col = stn[2]
            elif is_joint:
                col = stn[2] if dx == w_px - 1 else stn[3]
            elif dx == 0:
                col = stn[6] if (y - y0) % 5 == 1 else stn[5]
            elif dx == w_px - 1:
                col = stn[2]
            else:
                col = stn[5] if (y - y0) % 5 == 1 else stn[4]
            c.set(x, y, col)
    c.hline(x0, x1, 47, ink[0])


def draw_downspout_pipe(c: Canvas, x: int, y0: int = 8, y1: int = 46) -> None:
    """Vertical metallic rainwater downspout pipe with mounting brackets (like Gold tabako)."""
    stl, kuro = R["steel"], R["kuro"]
    for y in range(y0, y1 + 1):
        if (y - y0) % 9 == 3:
            # Mounting collar bracket
            c.set(x - 1, y, kuro[2])
            c.set(x, y, stl[6])
            c.set(x + 1, y, kuro[1])
        else:
            c.set(x, y, stl[5])
            c.set(x + 1, y, stl[2])
    # Drain shoe at bottom
    c.set(x, y1, stl[4])
    c.set(x + 1, y1, kuro[1])


def draw_manshon_plaque_and_sconce(c: Canvas, cx: int, style: str = "brass") -> None:
    """Draw wall sconce lantern + engraved manshon nameplate plaque on a 1-tile corner pier."""
    yel, org, wht, kuro, ced, cha, stl = (
        R["yellow"], R["orange"], R["white"], R["kuro"], R["cedar"], R["cha"], R["steel"]
    )
    # Warm wall sconce lamp (y=16..21)
    c.hline(cx - 1, cx + 1, 16, kuro[2])
    c.set(cx - 2, 17, kuro[2]); c.set(cx + 2, 17, kuro[1])
    c.hline(cx - 1, cx + 1, 17, yel[5])
    c.set(cx - 1, 18, wht[6]); c.set(cx, 18, yel[5]); c.set(cx + 1, 18, org[4])
    c.set(cx - 1, 19, yel[4]); c.set(cx, 19, org[4]); c.set(cx + 1, 19, org[3])
    c.hline(cx - 1, cx + 1, 20, kuro[1])
    c.set(cx, 21, kuro[2])
    # Soft warm halo dots on adjacent masonry
    c.set(cx - 2, 18, org[4]); c.set(cx + 2, 18, org[3])

    # Engraved nameplate plaque (y=24..30, x=cx-4..cx+4)
    if style == "brass":
        c.rect(cx - 4, 24, cx + 4, 30, cha[1])
        c.rect(cx - 3, 25, cx + 3, 29, ced[5])
        c.hline(cx - 3, cx + 3, 25, yel[4])
        # Faux kanji pixels
        for px in (cx - 2, cx, cx + 2):
            c.set(px, 27, cha[1])
        c.hline(cx - 2, cx + 1, 28, cha[2])
    else:
        c.rect(cx - 4, 24, cx + 4, 30, kuro[1])
        c.rect(cx - 3, 25, cx + 3, 29, stl[5])
        c.hline(cx - 3, cx + 3, 25, wht[6])
        for px in (cx - 2, cx, cx + 2):
            c.set(px, 27, kuro[2])
        c.hline(cx - 2, cx + 2, 28, kuro[3])


def draw_potted_shrub(c: Canvas, cx: int, y_bottom: int = 46, flower_col: tuple[int, int, int, int] | None = None) -> None:
    """Small 3/4 ceramic/terracotta pot with manicured round topiary shrub."""
    fol, grn, brk, stn, soil, ink = R["foliage"], R["green"], R["brick"], R["stone"], R["soil"], R["ink"]
    # Pot base (y_bottom-4 .. y_bottom)
    c.hline(cx - 3, cx + 3, y_bottom - 4, brk[5])  # 3/4 pot rim highlight
    c.set(cx + 3, y_bottom - 4, brk[3])
    c.hline(cx - 2, cx + 2, y_bottom - 4, soil[1])  # dark soil visible inside rim!
    for dy, w_half in enumerate((3, 2, 2, 2), start=1):
        yy = y_bottom - 4 + dy
        for dx in range(-w_half, w_half + 1):
            if dx == -w_half:
                col = brk[5] if dy < 3 else brk[4]
            elif dx == w_half:
                col = brk[2]
            else:
                col = brk[4] if dy < 3 else brk[3]
            c.set(cx + dx, yy, col)
    c.hline(cx - 2, cx + 2, y_bottom + 1, ink[0])

    # Round manicured foliage crown (y_bottom-10 .. y_bottom-4)
    crown = [
        (-1, -9, fol[5]), (0, -9, fol[6]), (1, -9, fol[4]),
        (-2, -8, fol[5]), (-1, -8, fol[6]), (0, -8, grn[4]), (1, -8, fol[4]), (2, -8, fol[3]),
        (-3, -7, fol[4]), (-2, -7, fol[5]), (-1, -7, grn[4]), (0, -7, fol[4]), (1, -7, fol[3]), (2, -7, fol[2]), (3, -7, fol[1]),
        (-3, -6, fol[3]), (-2, -6, fol[4]), (-1, -6, fol[3]), (0, -6, fol[2]), (1, -6, fol[2]), (2, -6, fol[1]), (3, -6, fol[0]),
        (-2, -5, fol[2]), (-1, -5, fol[2]), (0, -5, fol[1]), (1, -5, fol[1]), (2, -5, fol[0]),
    ]
    for dx, dy, col in crown:
        c.set(cx + dx, y_bottom + dy, col)
    if flower_col is not None:
        c.set(cx - 1, y_bottom - 7, flower_col)
        c.set(cx + 1, y_bottom - 6, flower_col)


def draw_mailbox_bank(c: Canvas, x0: int, x1: int, y0: int = 18, y1: int = 35, parcel_below: bool = False) -> None:
    """Brushed-stainless Japanese manshon multi-unit mailbox bank (+ optional parcel lockers)."""
    stl, kuro, wht, org, grn, stn = R["steel"], R["kuro"], R["white"], R["orange"], R["green"], R["stone"]
    # Recessed dark steel housing + 3/4 projecting rain hood
    c.hline(x0 - 1, x1 + 1, y0 - 2, stl[6])  # hood top surface
    c.set(x1 + 1, y0 - 2, stl[4])
    c.hline(x0 - 1, x1 + 1, y0 - 1, stl[3])  # hood front edge
    c.rect(x0, y0, x1, y1, kuro[1])

    # Individual mail slots (3px tall x 4px wide cells)
    cell_w = 4
    cols = max(2, (x1 - x0) // cell_w)
    start_x = x0 + 1
    rows_end = y0 + 12 if parcel_below else y1 - 1
    r_idx = 0
    for yy in range(y0 + 1, rows_end, 4):
        if yy + 2 > rows_end:
            break
        for ci in range(cols):
            cx0 = start_x + ci * cell_w
            if cx0 + 2 >= x1:
                break
            # Brushed aluminum door face
            c.rect(cx0, yy, cx0 + 2, yy + 2, stl[5] if (ci + r_idx) % 2 == 0 else stl[4])
            c.set(cx0, yy, stl[6])  # top-left glint
            # Mail slot & tiny nameplate/flyer peek
            c.hline(cx0, cx0 + 1, yy + 1, kuro[2])
            if (ci + r_idx) % 3 == 0:
                c.set(cx0 + 2, yy + 1, org[4])  # tiny room tag / flyer
            else:
                c.set(cx0 + 2, yy + 1, wht[5])
        r_idx += 1

    if parcel_below:
        # Lower 宅配ボックス (parcel lockers, y=rows_end+1 .. y1)
        py0 = rows_end + 1
        c.hline(x0 + 1, x1 - 1, py0 - 1, kuro[0])
        mid_x = (x0 + x1) // 2
        for lx0, lx1 in ((x0 + 1, mid_x - 1), (mid_x + 1, x1 - 1)):
            c.rect(lx0, py0, lx1, y1 - 1, stl[4])
            c.hline(lx0, lx1, py0, stl[6])
            c.vline(lx0, py0, y1 - 1, stl[5])
            # Digital release panel & handle
            c.set(lx1 - 1, (py0 + y1) // 2, kuro[2])
            c.set(lx0 + 1, py0 + 2, grn[4] if lx0 < mid_x else org[4])
        c.vline(mid_x, py0, y1 - 1, kuro[1])
        # Stone base sill under locker
        c.hline(x0, x1, y1 + 1, stn[5])
    else:
        # Projecting lower mail ledge
        c.hline(x0, x1, y1 + 1, stn[5])
        c.hline(x0, x1, y1 + 2, kuro[2])


def draw_residence_window(
    c: Canvas,
    x0: int,
    x1: int,
    y0: int = 17,
    y1: int = 34,
    louvers: bool = True,
    warm_lit: bool = False,
    frame_style: str = "bronze",
) -> None:
    """Recessed 1F manshon residence window with curtain depth, optional privacy louvers & 3/4 sill."""
    gls, kuro, cha, crm, yel, org, wht, stn, ink = (
        R["glass"], R["kuro"], R["cha"], R["cream"], R["yellow"], R["orange"], R["white"], R["stone"], R["ink"]
    )
    fr_dark = cha[1] if frame_style == "bronze" else kuro[1]
    fr_mid = cha[3] if frame_style == "bronze" else kuro[3]
    fr_hi = cha[5] if frame_style == "bronze" else kuro[5]

    # Deep masonry reveal (top & left cast shadow from top-left sun)
    c.hline(x0 - 1, x1 + 1, y0 - 1, stn[3])
    c.hline(x0, x1, y0, ink[0])
    c.vline(x0, y0, y1, ink[1])
    c.vline(x1, y0, y1, stn[5])  # sunlit right masonry reveal!

    # Outer metal sash
    c.rect(x0 + 1, y0 + 1, x1 - 1, y1, fr_dark)
    c.hline(x0 + 1, x1 - 1, y0 + 1, fr_mid)
    mid_x = (x0 + x1) // 2

    # Two sliding panes: left (x0+2 .. mid_x-1) and right (mid_x+1 .. x1-2)
    for pane_idx, (px0, px1) in enumerate(((x0 + 2, mid_x - 1), (mid_x + 1, x1 - 2))):
        for y in range(y0 + 2, y1):
            for x in range(px0, px1 + 1):
                # Upper curtain / valence & side drapes
                is_drape = (x in (px0, px1)) or (y <= y0 + 4)
                if warm_lit:
                    if is_drape:
                        col = crm[4] if (x + y) % 2 == 0 else org[4]
                    elif y >= y1 - 4:
                        col = org[2]
                    else:
                        col = yel[4] if (y < y0 + 9) else org[3]
                else:
                    if is_drape and y <= y0 + 4:
                        col = crm[3] if (x % 2 == 0) else crm[2]
                    elif x == px0 and y < y1 - 2:
                        col = crm[2]
                    else:
                        # Cool deep reflective glass gradient
                        col = gls[2] if y < (y0 + y1) // 2 else gls[1]
                # Crisp diagonal glass specular streak
                diag = (x - px0) + (y - (y0 + 2))
                if diag in (3, 4) and not warm_lit:
                    col = gls[5] if diag == 3 else gls[4]
                elif diag == 3 and warm_lit:
                    col = wht[6]
                c.set(x, y, col)

    # Center meeting mullion & horizontal transom bar
    c.vline(mid_x, y0 + 1, y1, fr_mid)
    c.hline(x0 + 1, x1 - 1, y0 + 6, fr_dark)

    # Privacy louver bars (面格子) across lower/main window if enabled
    if louvers:
        # Side brackets
        c.set(x0, y0 + 8, fr_dark); c.set(x1, y0 + 8, fr_dark)
        c.set(x0, y1 - 2, fr_dark); c.set(x1, y1 - 2, fr_dark)
        # Vertical louver pickets every 3px with top-left highlight dot
        for lx in range(x0 + 2, x1 - 1, 3):
            if lx == mid_x:
                continue
            for ly in range(y0 + 7, y1):
                c.set(lx, ly, fr_hi if ly == y0 + 7 else fr_mid)
        # Horizontal tie rails
        c.hline(x0 + 1, x1 - 1, y0 + 8, fr_hi)
        c.hline(x0 + 1, x1 - 1, y1 - 2, fr_mid)

    # 3/4 Projecting stone window sill (y1+1 .. y1+2)
    c.hline(x0 - 1, x1 + 1, y1 + 1, stn[6])
    c.set(x1 + 1, y1 + 1, stn[4])
    c.hline(x0 - 1, x1 + 1, y1 + 2, stn[3])


def draw_shrub_planter_box(
    c: Canvas,
    x0: int,
    x1: int,
    masonry: str = "stone",
    flower_ramp: list[tuple[int, int, int, int]] | None = None,
) -> None:
    """3/4 masonry planter box (y=37..47) with visible soil rim & manicured shrub mound."""
    fol, grn, mid, soil, stn, brk, ink = (
        R["foliage"], R["green"], R["midori"], R["soil"], R["stone"], R["brick"], R["ink"]
    )
    box = brk if masonry == "brick" else stn

    # 1. Planter masonry box (y=41..47) with visible 3/4 top rim at y=41
    c.hline(x0, x1, 41, box[6])
    c.set(x1, 41, box[4])
    # Dark rich soil visible inside the rim (x0+2..x1-2, y=40..41)
    c.hline(x0 + 2, x1 - 2, 41, soil[1])
    c.set(x0 + 1, 41, box[6])
    c.set(x1 - 1, 41, box[4])

    for y in range(42, 47):
        for x in range(x0, x1 + 1):
            if x == x0:
                col = box[5] if y < 45 else box[4]
            elif x == x1:
                col = box[1]
            elif y == 46:
                col = box[1]
            elif (x - x0) % 5 == 0 or y == 44:
                col = box[2]
            elif (x - x0) % 5 == 1 and y == 42:
                col = box[5]
            else:
                col = box[4] if y <= 43 else box[3]
            c.set(x, y, col)
    c.hline(x0, x1, 47, ink[0])

    # 2. Manicured Japanese boxwood / azalea hedge bushes (y=36..40)
    for x in range(x0 + 1, x1):
        # Scalloped bush mounds every ~6px
        mound_phase = (x - (x0 + 1)) % 6
        top_y = 36 if mound_phase in (1, 2, 3, 4) else 37
        for y in range(top_y, 41):
            l_hash = (x * 7 + y * 5) % 9
            if y == top_y:
                col = fol[6] if mound_phase in (1, 2) else fol[5]
            elif y == top_y + 1:
                if mound_phase in (0, 1):
                    col = fol[5]
                elif l_hash == 0:
                    col = grn[4]
                else:
                    col = fol[4]
            elif y == 39:
                col = fol[3] if l_hash < 5 else mid[3]
            else:  # y == 40: deep leaf shadow above soil
                col = fol[1] if (x % 2 == 0) else fol[2]
            c.set(x, y, col)

        # Occasional bright blossom accents
        if flower_ramp is not None and (x - x0) % 7 == 3:
            c.set(x, 37, flower_ramp[5])
            c.set(x + 1, 38, flower_ramp[3])


def draw_manshon_portal(
    c: Canvas,
    px0: int,
    style: str = "warm",
) -> None:
    """Render 2-tile (32px, x=px0..px0+31) Japanese manshon auto-lock lobby portal.

    Preserves exact `before_strip_4x.png` door alignment:
      - Portal outer frame: `px0 .. px0 + 31` (exact 2-tile column span)
      - Double glass door:  `px0 + 3 .. px0 + 22` (handles at `px0 + 10` & `px0 + 15`)
      - Intercom pier:      `px0 + 23 .. px0 + 28`
      - Threshold landing:  `px0 .. px0 + 31, y = 44..47`
    """
    px1 = px0 + 31
    stn, kaw, kuro, stl, gls, yel, org, crm, wht, fol, red, grn, tel, flr, cha, ink = (
        R["stone"], R["kawara"], R["kuro"], R["steel"], R["glass"],
        R["yellow"], R["orange"], R["cream"], R["white"], R["foliage"],
        R["red"], R["green"], R["teal"], R["floorwood"], R["cha"], R["ink"],
    )

    # --- 1. Outer Carved Stone / Granite Pilasters (x=px0..px0+2 and px1-2..px1, y=14..45) ---
    draw_granite_pilaster(c, px0, w_px=3, y0=14, y1=45, warm=(style == "sandstone"))
    draw_granite_pilaster(c, px1 - 2, w_px=3, y0=14, y1=45, warm=(style == "sandstone"))

    # --- 2. Projecting 3/4 Entrance Canopy Overhang (x=px0-2 .. px1+2, y=8..14) ---
    cx0 = max(0, px0 - 2)
    cx1 = min(c.w - 1, px1 + 2)
    canopy_ramp = cha if style == "warm" else (kaw if style == "sandstone" else kuro)
    c.hline(cx0, cx1, 8, ink[0])
    # Visible 3/4 canopy top plane (y=9..12) with standing-seam metal ribs!
    for y in range(9, 13):
        for x in range(cx0, cx1 + 1):
            if x in (cx0, cx1):
                col = canopy_ramp[2]
            elif (x - cx0) % 4 == 0:
                col = canopy_ramp[2] if y < 12 else canopy_ramp[3]  # standing seam shadow
            elif (x - cx0) % 4 == 1:
                col = canopy_ramp[6] if y >= 11 else canopy_ramp[5]  # sunlit seam ridge
            else:
                base_idx = 3 + (y - 9)
                if x > (cx0 + cx1) // 2 + 4:
                    base_idx -= 1
                col = canopy_ramp[max(2, min(6, base_idx))]
            c.set(x, y, col)
    # Front fascia nose (y=13) & underside soffit shadow (y=14)
    for x in range(cx0, cx1 + 1):
        c.set(x, 13, stn[6] if (style == "grand" and x < px0 + 20) else stl[5] if x < px0 + 20 else stl[3])
        c.set(x, 14, ink[0])
    # Cast drop-shadow from canopy side wings onto adjacent masonry (x=cx0-1..px0-1 and px1+1..cx1+1)
    if px1 + 2 < c.w:
        for yy in range(10, 17):
            c.set(min(c.w - 1, cx1 + 1), yy, ink[1])

    # --- 3. Recessed Lobby Vestibule & Glowing Auto-Lock Double Glass Doors (x=px0+3..px0+22) ---
    dx0, dx1 = px0 + 3, px0 + 22  # 20px wide (exact match to original!)
    mid_door = px0 + 12           # center meeting stile at px0+12..px0+13

    # Dark anodized bronze/charcoal door frame
    c.rect(dx0, 15, dx1, 43, kuro[1])
    c.hline(dx0, dx1, 15, kuro[0])  # deep soffit shadow under canopy
    # Warm recessed ceiling downlight fixture centered under canopy
    c.hline(px0 + 10, px0 + 15, 15, yel[5])
    c.set(px0 + 12, 15, wht[6]); c.set(px0 + 13, 15, wht[6])

    # Transom window (y=16..19): warm glowing lobby ceiling chandelier & cove light!
    for y in range(16, 20):
        for x in range(dx0 + 1, dx1):
            dist = abs(x - (px0 + 12.5))
            if y == 16:
                col = org[3] if dist > 5 else yel[4]
            elif dist < 3.0 and y in (17, 18):
                col = wht[6] if y == 17 else yel[5]
            elif dist < 6.5:
                col = yel[4] if y == 17 else org[4]
            else:
                col = gls[3] if (x + y) % 3 == 0 else org[2]
            c.set(x, y, col)
    # Transom horizontal mullion bar (y=20)
    c.hline(dx0, dx1, 20, kuro[2])

    # Double sliding/swinging glass door leaves:
    # Left leaf glass:  dx0+2 .. mid_door-1  (px0+5 .. px0+11, 7px wide)
    # Right leaf glass: mid_door+2 .. dx1-2  (px0+14 .. px0+20, 7px wide)
    for leaf_idx, (gx0, gx1) in enumerate(((dx0 + 2, mid_door - 1), (mid_door + 2, dx1 - 2))):
        for y in range(21, 42):
            for x in range(gx0, gx1 + 1):
                # Warm illuminated lobby interior visible through tinted architectural glass!
                if y >= 38:
                    # Warm terracotta/wood lobby floor inside
                    col = flr[4] if ((x + y) % 2 == 0) else org[3]
                elif leaf_idx == 0 and x <= gx0 + 2 and 31 <= y <= 37:
                    # Indoor potted lobby palm/fern silhouette inside left pane
                    col = fol[4] if y <= 33 else fol[2]
                elif y <= 25:
                    # Warm upper wall wash from chandelier
                    col = org[3] if (x - gx0) in (2, 3, 4) else gls[2]
                else:
                    # Mid lobby warm wall & glass depth
                    if style == "grand" and (x - gx0) in (2, 3, 4) and 26 <= y <= 35:
                        col = crm[3] if y < 31 else org[3]
                    else:
                        col = gls[2] if y < 32 else gls[1]

                # Crisp diagonal architectural glass reflection streak
                diag = (x - gx0) + (y - 21)
                if diag in (4, 5):
                    col = gls[6] if diag == 4 else gls[5]
                elif diag == 11:
                    col = gls[4]
                c.set(x, y, col)

    # Door stiles, center meeting seam & stainless kickplate
    c.vline(dx0 + 1, 21, 43, kuro[2])
    c.vline(mid_door, 21, 43, kuro[1])
    c.vline(mid_door + 1, 21, 43, kuro[2])
    c.vline(dx1 - 1, 21, 43, kuro[1])
    c.hline(dx0 + 1, dx1 - 1, 42, stl[4])
    c.hline(dx0 + 1, dx1 - 1, 43, stl[2])

    # Crisp vertical brushed-steel door handles (px0+10 and px0+15, y=29..36) with shadow backing
    for hx, shx in ((px0 + 10, px0 + 9), (px0 + 15, px0 + 16)):
        c.vline(shx, 30, 35, kuro[1])
        c.set(hx, 29, stl[4])
        c.vline(hx, 30, 35, wht[6])
        c.set(hx, 36, stl[4])

    # --- 4. Brushed-Stainless Auto-Lock Intercom & Access Pier (x=px0+23 .. px0+28, y=15..43) ---
    ix0, ix1 = px0 + 23, px0 + 28
    for y in range(15, 44):
        for x in range(ix0, ix1 + 1):
            if y == 15:
                col = kuro[0]
            elif x == ix0:
                col = stn[5]
            elif x == ix1:
                col = stn[2]
            else:
                col = stn[4] if (y % 6 != 0) else stn[3]
            c.set(x, y, col)

    # Recessed stainless auto-lock console (x=ix0+1..ix1-1, y=21..35)
    c.rect(ix0 + 1, 21, ix1 - 1, 35, kuro[1])
    c.rect(ix0 + 1, 22, ix1 - 1, 34, stl[4])
    c.hline(ix0 + 1, ix1 - 1, 22, stl[6])
    # Camera pinhole & glowing blue/teal LCD screen (y=24..26)
    c.set(ix0 + 2, 23, kuro[0])
    c.rect(ix0 + 2, 25, ix1 - 2, 26, tel[4])
    c.set(ix0 + 2, 25, gls[6])
    # Numeric keypad dots & status LEDs (y=28..32)
    c.set(ix0 + 2, 28, wht[6]); c.set(ix0 + 3, 28, stl[6])
    c.set(ix0 + 2, 30, wht[5]); c.set(ix0 + 3, 30, wht[5])
    c.set(ix0 + 2, 32, grn[4]); c.set(ix0 + 3, 32, red[4])

    # --- 5. 3/4 Granite Entrance Threshold Landing & Step (x=px0..px1, y=44..47) ---
    for y in range(44, 47):
        for x in range(px0, px1 + 1):
            if y in (44, 45) and (dx0 + 2 <= x <= dx1 - 2):
                # Recessed dark nonslip welcome mat directly in front of doors
                col = kuro[2] if ((x + y) % 2 == 0) else kuro[1]
            elif y == 44:
                col = stn[5] if (x % 4 != 0) else stn[3]
            elif y == 45:
                col = stn[6] if (x % 4 != 0) else stn[4]
            else:  # y == 46: bright sunlit step nosing!
                col = wht[5] if x < px0 + 22 else stn[5]
            c.set(x, y, col)
    # Step riser shadow on ground (y=47)
    c.hline(px0, px1, 47, ink[1])
    c.set(px0, 47, ink[0]); c.set(px1, 47, ink[0])


def draw_bicycle_alcove(c: Canvas, x0: int, x1: int) -> None:
    """Recessed ground-floor covered bicycle parking alcove (駐輪スペース) with 2 crisp 3/4 mamachari bikes."""
    pav, kuro, stl, stn, yel, org, blu, red, ced, wht, ink = (
        R["pavement"], R["kuro"], R["steel"], R["stone"], R["yellow"],
        R["orange"], R["blue"], R["red"], R["cedar"], R["white"], R["ink"],
    )
    # Stone lintel & side pilasters framing the alcove (y=15..46)
    c.hline(x0, x1, 15, stn[5])
    c.hline(x0, x1, 16, stn[3])
    c.vline(x0, 16, 46, stn[5])
    c.vline(x1, 16, 46, stn[2])

    # Calm recessed dark wall courses inside alcove so bike silhouettes read unmistakably (y=17..39)
    for y in range(17, 40):
        for x in range(x0 + 1, x1):
            if y <= 18:
                col = kuro[0]
            elif y <= 21:
                col = kuro[1]
            elif y % 4 == 0:
                col = kuro[1]
            else:
                col = kuro[2]
            c.set(x, y, col)

    # Warm bulkhead ceiling fixture inside alcove (y=18..19)
    mid_x = (x0 + x1) // 2
    c.hline(mid_x - 3, mid_x + 3, 18, yel[5])
    c.hline(mid_x - 2, mid_x + 2, 19, org[4])
    # Blue Bicycle Parking plaque (`駐輪`) on back wall (y=21..25)
    c.rect(x0 + 3, 21, x0 + 8, 25, blu[3])
    c.hline(x0 + 3, x0 + 8, 21, wht[5])
    c.set(x0 + 4, 23, wht[6]); c.set(x0 + 7, 23, wht[6])
    c.hline(x0 + 5, x0 + 6, 22, wht[5])

    # 3/4 Paved alcove floor & steel wheel racks (y=40..46)
    for y in range(40, 47):
        for x in range(x0 + 1, x1):
            if y == 40:
                col = pav[1]
            elif y <= 44:
                col = pav[3] if (x % 6 != 0) else pav[2]
            elif y == 45:
                col = pav[5]  # sunlit front step lip
            else:
                col = pav[2]
            c.set(x, y, col)
    c.hline(x0, x1, 47, ink[0])

    # Draw 2 unmistakable 3/4 angled Japanese mamachari bicycles (10px wide each!)
    bikes = [
        (x0 + 3, red),   # Left mamachari: crimson frame
        (x0 + 15, blu),  # Right mamachari: sky/cobalt blue frame
    ]
    for bx, fr in bikes:
        if bx + 9 >= x1:
            break
        # Contact shadow on floor (y=44)
        c.hline(bx + 1, bx + 9, 44, ink[0])
        # Front wheel (left, bx..bx+3, y=38..43) & Rear wheel (right, bx+6..bx+9, y=38..43)
        for wx in (bx, bx + 6):
            # Tire ring
            c.hline(wx + 1, wx + 2, 38, kuro[0])
            c.hline(wx + 1, wx + 2, 43, kuro[0])
            c.vline(wx, 39, 42, kuro[0])
            c.vline(wx + 3, 39, 42, kuro[0])
            # Silver alloy rim & spoke glint inside wheel
            c.set(wx + 1, 39, stl[6]); c.set(wx + 2, 40, stl[4])
            c.set(wx + 1, 41, stl[4]); c.set(wx + 2, 42, stl[5])
        # Colored rear fender over rear wheel
        c.hline(bx + 6, bx + 8, 37, fr[4])
        # Step-through mamachari diagonal frame + chainstay (y=36..41)
        c.set(bx + 2, 37, fr[5])
        c.set(bx + 3, 38, fr[5]); c.set(bx + 4, 39, fr[4])
        c.hline(bx + 5, bx + 7, 40, fr[4])
        c.vline(bx + 6, 36, 39, fr[5])  # seat tube
        # Tan leather saddle (bx+5..bx+7, y=35) + rear silver cargo rack (bx+7..bx+9, y=36)
        c.hline(bx + 5, bx + 6, 35, ced[5])
        c.set(bx + 7, 35, ced[3])
        c.hline(bx + 7, bx + 9, 36, stl[5])
        # Chrome steering stem & handlebars (bx+2..bx+3, y=32..36)
        c.vline(bx + 2, 33, 36, stl[5])
        c.hline(bx + 1, bx + 3, 32, wht[6])
        # Front wire basket (bx..bx+1, y=34..36)
        c.rect(bx, 34, bx + 1, 36, stl[4])
        c.set(bx, 34, stl[6])


# =============================================================================
# 1. jp-ogv2-sf-apartment-7-R.png (112x48, 7x3)
#    Warm ceramic tile & granite trim, door on RIGHT (tiles 4..5, x=64..95)
# =============================================================================
def gen_apartment_7_r() -> Path:
    c = Canvas(112, 48)
    # 1. Top 3/4 cornice & warm porcelain-tile masonry wall
    draw_top_cornice(c, R["stone"], R["cha"], joint_step=8)
    fill_warm_ceramic_wall(c, 0, 111)
    draw_granite_plinth(c, 0, 111)

    # 2. Structural granite corner & bay pilasters
    draw_granite_pilaster(c, 0, w_px=3, y0=9, y1=46)
    draw_granite_pilaster(c, 46, w_px=2, y0=9, y1=46)
    draw_granite_pilaster(c, 109, w_px=3, y0=9, y1=46)

    # 3. Left 4-tile residential bays (x=4..45): 2 recessed windows + shrub planter
    draw_residence_window(c, 5, 22, y0=17, y1=34, louvers=True, warm_lit=False, frame_style="bronze")
    draw_residence_window(c, 26, 43, y0=17, y1=34, louvers=True, warm_lit=True, frame_style="bronze")
    draw_shrub_planter_box(c, 4, 44, masonry="stone", flower_ramp=R["pink"])

    # 4. Silver wall mailbox bank adjacent to lobby (x=49..61)
    draw_mailbox_bank(c, 49, 61, y0=19, y1=35, parcel_below=False)

    # 5. Illuminated auto-lock manshon lobby portal at tiles 4..5 (x=64..95)
    draw_manshon_portal(c, px0=64, style="warm")

    # 6. Right 1-tile corner pier (x=96..111): brass manshon plaque, warm sconce, downspout & pot
    draw_manshon_plaque_and_sconce(c, cx=102, style="brass")
    draw_potted_shrub(c, cx=102, y_bottom=46, flower_col=R["orange"][4])
    draw_downspout_pipe(c, x=108, y0=8, y1=46)

    return c.save("jp-ogv2-sf-apartment-7-R.png")


# =============================================================================
# 2 & 3. jp-ogv2-sf-apartment-8-L.png & 8-R.png (128x48, 8x3)
#        Stately sandstone-tile apartment w/ canopy, louvers & planter boxes
# =============================================================================
def _build_apartment_8(door_side: str) -> Path:
    c = Canvas(128, 48)
    draw_top_cornice(c, R["kawara"], R["stone"], joint_step=8, ribbed=True)
    fill_sandstone_tile_wall(c, 0, 127)
    draw_granite_plinth(c, 0, 127)

    # Outer corner pilasters
    draw_granite_pilaster(c, 0, w_px=3, y0=9, y1=46, warm=True)
    draw_granite_pilaster(c, 125, w_px=3, y0=9, y1=46, warm=True)

    if door_side == "L":
        # Left 1-tile corner pier (x=0..15)
        draw_downspout_pipe(c, x=3, y0=8, y1=46)
        draw_manshon_plaque_and_sconce(c, cx=10, style="steel")
        draw_potted_shrub(c, cx=10, y_bottom=46, flower_col=R["yellow"][5])

        # Portal on LEFT: tiles 1..2 (x=16..47)
        draw_manshon_portal(c, px0=16, style="sandstone")

        # Right 5 tiles (x=48..127): mailbox bank (x=50..62) + 3 wide residence louver windows + planters
        draw_mailbox_bank(c, 50, 62, y0=19, y1=35, parcel_below=False)
        draw_granite_pilaster(c, 64, w_px=2, y0=9, y1=46, warm=True)

        win_spans = [(68, 84, True), (88, 104, False), (108, 123, False)]
        for wx0, wx1, lit in win_spans:
            draw_residence_window(c, wx0, wx1, y0=17, y1=34, louvers=True, warm_lit=lit, frame_style="charcoal")
            draw_shrub_planter_box(c, wx0 - 1, wx1 + 1, masonry="brick", flower_ramp=R["red"] if lit else R["yellow"])
    else:
        # Left 5 tiles (x=0..79): 3 wide residence louver windows + planters + mailbox bank (x=65..77)
        win_spans = [(4, 19, False), (23, 39, True), (43, 59, False)]
        for wx0, wx1, lit in win_spans:
            draw_residence_window(c, wx0, wx1, y0=17, y1=34, louvers=True, warm_lit=lit, frame_style="charcoal")
            draw_shrub_planter_box(c, wx0 - 1, wx1 + 1, masonry="brick", flower_ramp=R["red"] if lit else R["yellow"])

        draw_granite_pilaster(c, 62, w_px=2, y0=9, y1=46, warm=True)
        draw_mailbox_bank(c, 65, 77, y0=19, y1=35, parcel_below=False)

        # Portal on RIGHT: tiles 5..6 (x=80..111)
        draw_manshon_portal(c, px0=80, style="sandstone")

        # Right 1-tile corner pier (x=112..127)
        draw_manshon_plaque_and_sconce(c, cx=118, style="steel")
        draw_potted_shrub(c, cx=118, y_bottom=46, flower_col=R["yellow"][5])
        draw_downspout_pipe(c, x=124, y0=8, y1=46)

    return c.save(f"jp-ogv2-sf-apartment-8-{door_side}.png")


def gen_apartment_8_l() -> Path:
    return _build_apartment_8("L")


def gen_apartment_8_r() -> Path:
    return _build_apartment_8("R")


# =============================================================================
# 4 & 5. jp-ogv2-sf-apartment-9-L.png & 9-R.png (144x48, 9x3)
#        Grand heritage brick-and-granite manshon w/ parcel lockers & bike alcove
# =============================================================================
def _build_apartment_9(door_side: str) -> Path:
    c = Canvas(144, 48)
    draw_top_cornice(c, R["stone"], R["stone"], joint_step=8)
    fill_heritage_brick_wall(c, 0, 143)
    draw_granite_plinth(c, 0, 143)

    # Heavy carved-granite outer corner piers
    draw_granite_pilaster(c, 0, w_px=3, y0=9, y1=46)
    draw_granite_pilaster(c, 141, w_px=3, y0=9, y1=46)

    if door_side == "L":
        # Left 1-tile granite/brick pier (x=0..15)
        draw_downspout_pipe(c, x=3, y0=8, y1=46)
        draw_manshon_plaque_and_sconce(c, cx=10, style="brass")
        draw_potted_shrub(c, cx=10, y_bottom=46, flower_col=R["pink"][5])

        # Grand recessed stone lobby portal on LEFT: tiles 1..2 (x=16..47)
        draw_manshon_portal(c, px0=16, style="grand")

        # Bay A (x=49..62): Stainless mailbox + parcel locker console (宅配ボックス)
        draw_mailbox_bank(c, 50, 62, y0=18, y1=40, parcel_below=True)
        draw_granite_pilaster(c, 64, w_px=2, y0=9, y1=46)

        # Bay B (x=66..93): Recessed covered bicycle parking alcove (3 parked bikes!)
        draw_bicycle_alcove(c, 66, 93)
        draw_granite_pilaster(c, 94, w_px=2, y0=9, y1=46)

        # Bays C & D (x=97..140): Two grand residential window bays + neat landscaped shrub beds
        draw_residence_window(c, 98, 116, y0=17, y1=34, louvers=True, warm_lit=True, frame_style="bronze")
        draw_residence_window(c, 120, 138, y0=17, y1=34, louvers=True, warm_lit=False, frame_style="bronze")
        draw_shrub_planter_box(c, 97, 139, masonry="stone", flower_ramp=R["pink"])
    else:
        # Bays A & B on LEFT (x=4..46): Two residential window bays + neat landscaped shrub beds
        draw_residence_window(c, 5, 23, y0=17, y1=34, louvers=True, warm_lit=False, frame_style="bronze")
        draw_residence_window(c, 27, 45, y0=17, y1=34, louvers=True, warm_lit=True, frame_style="bronze")
        draw_shrub_planter_box(c, 4, 46, masonry="stone", flower_ramp=R["pink"])
        draw_granite_pilaster(c, 48, w_px=2, y0=9, y1=46)

        # Bay C (x=50..77): Recessed covered bicycle parking alcove (3 parked bikes!)
        draw_bicycle_alcove(c, 50, 77)
        draw_granite_pilaster(c, 78, w_px=2, y0=9, y1=46)

        # Bay D (x=81..93): Stainless mailbox + parcel locker console adjacent to lobby
        draw_mailbox_bank(c, 81, 93, y0=18, y1=40, parcel_below=True)

        # Grand recessed stone lobby portal on RIGHT: tiles 6..7 (x=96..127)
        draw_manshon_portal(c, px0=96, style="grand")

        # Right 1-tile corner pier (x=128..143)
        draw_manshon_plaque_and_sconce(c, cx=134, style="brass")
        draw_potted_shrub(c, cx=134, y_bottom=46, flower_col=R["pink"][5])
        draw_downspout_pipe(c, x=140, y0=8, y1=46)

    return c.save(f"jp-ogv2-sf-apartment-9-{door_side}.png")


def gen_apartment_9_l() -> Path:
    return _build_apartment_9("L")


def gen_apartment_9_r() -> Path:
    return _build_apartment_9("R")


# =============================================================================
# 6. jp-ogv2-sf-office-5-L.png (80x48, 5x3)
#    Polished granite & aluminum commercial office facade (door LEFT, x=16..47)
# =============================================================================
def gen_office_5_l() -> Path:
    c = Canvas(80, 48)
    cw, kaw, stl, kuro, gls, wht, blu, nav, tel, red, org, grn, yel, ced, fol, stn, ink = (
        R["coolwhite"], R["kawara"], R["steel"], R["kuro"], R["glass"],
        R["white"], R["blue"], R["navy"], R["teal"], R["red"], R["orange"],
        R["green"], R["yellow"], R["cedar"], R["foliage"], R["stone"], R["ink"],
    )

    # 1. Precision brushed-aluminum & granite 3/4 spandrel cornice (y=0..8)
    draw_top_cornice(c, stl, kaw, joint_step=8, ribbed=True)
    fill_polished_granite_wall(c, 0, 79)
    draw_granite_plinth(c, 0, 79, dark=True)

    # Polished steel/granite corner mullions
    c.vline(1, 9, 46, cw[5])
    c.vline(78, 9, 46, kuro[2])

    # 2. Left 1-tile Pier (x=0..15): Illuminated Multi-Tenant Directory Board + Sleek Office Planter
    # Aluminum directory frame (x=3..13, y=15..35)
    c.rect(3, 15, 13, 35, kuro[1])
    c.hline(3, 13, 15, stl[6])
    c.vline(3, 15, 35, stl[5])
    c.vline(13, 16, 35, kuro[2])
    # Backlit dark navy corporate header (y=16..18)
    c.rect(4, 16, 12, 18, nav[2])
    c.hline(5, 10, 17, wht[6])
    # 5 Illuminated floor tenant strips (5F..1F, y=20..33)
    logos = [blu[4], tel[4], red[4], org[4], grn[4]]
    for idx, ly in enumerate(range(20, 34, 3)):
        if ly + 1 > 34:
            break
        c.rect(4, ly, 12, ly + 1, cw[5])
        c.set(5, ly, logos[idx % len(logos)])
        c.hline(7, 11, ly, kuro[3])
        c.hline(7, 10, ly + 1, cw[2])

    # Sleek architectural dark-slate cube planter with upright ficus/snake-plant (x=4..12, y=37..46)
    c.hline(4, 12, 41, stl[5])
    c.rect(5, 42, 11, 46, kuro[2])
    c.vline(5, 42, 45, kuro[4])
    for sx, sy, scol in [
        (6, 38, fol[5]), (8, 37, grn[5]), (10, 38, fol[4]),
        (6, 39, fol[4]), (7, 39, grn[4]), (8, 38, fol[6]), (9, 39, fol[3]), (10, 39, fol[2]),
        (6, 40, fol[3]), (7, 40, fol[2]), (8, 40, grn[3]), (9, 40, fol[2]), (10, 40, fol[1]),
    ]:
        c.set(sx, sy, scol)

    # 3. Commercial Automatic Glass Lobby Portal on LEFT: tiles 1..2 (x=16..47)
    px0, px1 = 16, 47
    # Anodized dark-steel pilasters
    for x in (px0, px0 + 1, px1 - 1, px1):
        for y in range(14, 45):
            c.set(x, y, stl[5] if x == px0 else (kuro[3] if x in (px0 + 1, px1 - 1) else kuro[1]))

    # Brushed-aluminum 3/4 entrance canopy overhang (x=14..49, y=8..14)
    c.hline(14, 49, 8, kuro[0])
    for y in range(9, 13):
        for x in range(14, 50):
            if (x - 14) % 5 == 0:
                col = stl[3]
            elif (x - 14) % 5 == 1:
                col = wht[6] if y >= 11 else stl[6]
            else:
                col = stl[5] if y >= 11 else stl[4]
            c.set(x, y, col)
    c.hline(14, 49, 13, wht[5])
    c.hline(14, 49, 14, kuro[0])
    # Illuminated building emblem / security beacon centered on fascia (x=30..33, y=13)
    c.set(31, 13, red[4]); c.set(32, 13, org[5])

    # Recessed automatic sliding glass doors (x=18..45, center seam x=31..32, handles x=29 & x=34!)
    c.rect(18, 15, 45, 43, kuro[1])
    # Cool daylight LED cove ceiling inside office lobby (y=16..19)
    for y in range(16, 20):
        for x in range(19, 45):
            if y == 16 and 23 <= x <= 40:
                col = wht[6]
            elif y == 17 and 22 <= x <= 41:
                col = gls[6]
            else:
                col = gls[4] if 21 <= x <= 42 else gls[2]
            c.set(x, y, col)
    c.hline(18, 45, 20, stl[4])  # aluminum transom rail

    # Sliding glass door leaves (left: 20..30, right: 33..43) + side lights
    for gx0, gx1 in ((20, 30), (33, 43)):
        for y in range(21, 42):
            for x in range(gx0, gx1 + 1):
                if y >= 37:
                    # Polished light stone lobby floor inside
                    col = cw[3] if ((x + y) % 3 != 0) else gls[4]
                elif gx0 == 20 and 30 <= y <= 36 and 22 <= x <= 27:
                    # Sleek wood/white reception counter glimpsed inside left leaf
                    col = wht[5] if y == 30 else ced[4]
                elif gx0 == 33 and 24 <= y <= 36 and 36 <= x <= 40:
                    # Brushed steel elevator doors glimpsed inside right leaf
                    col = stl[4] if x != 38 else kuro[2]
                else:
                    col = gls[3] if y < 30 else gls[2]

                # Crisp diagonal commercial glass reflection
                diag = (x - gx0) + (y - 21)
                if diag in (5, 6):
                    col = wht[6] if diag == 5 else gls[6]
                elif diag == 13:
                    col = gls[5]
                c.set(x, y, col)

    # Center automatic door seam (x=31..32) & brushed vertical sensor/pull bars (x=29, x=34)
    c.vline(31, 21, 43, kuro[1])
    c.vline(32, 21, 43, stl[3])
    for hx, shx in ((29, 28), (34, 35)):
        c.vline(shx, 29, 35, kuro[1])
        c.set(hx, 28, stl[4])
        c.vline(hx, 29, 35, wht[6])
        c.set(hx, 36, stl[4])
    # Card reader on right portal jamb (x=45, y=28..31)
    c.set(45, 28, stl[5]); c.set(45, 29, tel[4]); c.set(45, 30, grn[4])
    # Stainless kickplate
    c.hline(19, 44, 42, stl[5])
    c.hline(19, 44, 43, stl[3])

    # 3/4 Polished granite threshold landing & nonslip mat (x=16..47, y=44..47)
    for y in range(44, 47):
        for x in range(px0, px1 + 1):
            if y in (44, 45) and 21 <= x <= 42:
                col = nav[1] if ((x + y) % 2 == 0) else kuro[2]
            elif y == 44:
                col = cw[4] if (x % 4 != 0) else kaw[4]
            elif y == 45:
                col = cw[5] if (x % 4 != 0) else cw[3]
            else:  # y == 46: bright sunlit granite step edge
                col = wht[6] if x < 36 else cw[5]
            c.set(x, y, col)
    c.hline(px0, px1, 47, kuro[0])

    # 4. Right 2-Tile Commercial Display Window Bay (x=48..79): Venetian Blinds & Interior Office Desks!
    wx0, wx1 = 50, 76
    mid_w = 63
    # Aluminum curtain-wall frame (y=15..40)
    c.rect(wx0, 15, wx1, 40, kuro[1])
    c.hline(wx0, wx1, 15, stl[5])
    c.vline(wx0, 15, 40, stl[5])
    c.vline(wx1, 15, 40, stl[3])

    for pane_idx, (gx0, gx1) in enumerate(((wx0 + 1, mid_w - 1), (mid_w + 1, wx1 - 1))):
        for y in range(16, 40):
            for x in range(gx0, gx1 + 1):
                if y <= 22:
                    # Crisp horizontal Venetian blinds!
                    if y % 2 == 0:
                        col = cw[5] if x < gx1 - 1 else cw[4]
                    else:
                        col = kaw[3]
                    # Vertical blind string cords
                    if x in (gx0 + 2, gx1 - 2):
                        col = wht[6] if (y % 2 == 0) else cw[3]
                elif y >= 34:
                    # Wooden/white office desks along window!
                    if y == 34:
                        col = ced[6] if pane_idx == 0 else cw[5]  # sunlit desk top surface!
                    elif y == 35:
                        col = ced[4] if pane_idx == 0 else cw[3]
                    else:
                        col = kuro[2]
                else:
                    # Deep office room interior (y=23..33)
                    col = gls[1] if y < 29 else nav[0]

                # Diagonal exterior glass reflection (subtle on blinds, crisp on glass)
                diag = (x - gx0) + (y - 23)
                if y >= 23 and diag in (3, 4):
                    col = gls[5] if diag == 3 else gls[4]
                c.set(x, y, col)

        # Interior PC Monitors, Warm Desk Lamp & Office Plant on desks (y=28..33)
        if pane_idx == 0:
            # Glowing wide PC monitor on left desk (x=gx0+3..gx0+7, y=29..32)
            c.rect(gx0 + 3, 29, gx0 + 7, 32, kuro[1])
            c.rect(gx0 + 4, 30, gx0 + 6, 31, gls[6])
            c.set(gx0 + 4, 30, wht[6])
            c.set(gx0 + 5, 33, stl[4])  # monitor stand
            # Warm brass desk lamp (x=gx0+9, y=30..33)
            c.set(gx0 + 9, 30, yel[5])
            c.set(gx0 + 9, 31, org[4])
            c.set(gx0 + 10, 32, ced[5])
            c.set(gx0 + 10, 33, ced[4])
        else:
            # Second glowing monitor (x=gx0+2..gx0+6, y=29..32) + potted office plant (x=gx0+8..gx0+10)
            c.rect(gx0 + 2, 29, gx0 + 6, 32, kuro[1])
            c.rect(gx0 + 3, 30, gx0 + 5, 31, tel[4])
            c.set(gx0 + 3, 30, wht[6])
            c.set(gx0 + 4, 33, stl[4])
            # Indoor desk plant
            c.set(gx0 + 9, 30, fol[5])
            c.set(gx0 + 8, 31, fol[4]); c.set(gx0 + 9, 31, grn[4]); c.set(gx0 + 10, 31, fol[3])
            c.hline(gx0 + 8, gx0 + 10, 32, wht[5])
            c.hline(gx0 + 8, gx0 + 10, 33, cw[3])

    # Central brushed-aluminum curtain-wall mullion (x=63)
    c.vline(mid_w, 15, 40, stl[5])
    # 3/4 Brushed-aluminum window sill (y=41..42)
    c.hline(wx0 - 1, wx1 + 1, 41, wht[6])
    c.set(wx1 + 1, 41, stl[4])
    c.hline(wx0 - 1, wx1 + 1, 42, stl[3])

    return c.save("jp-ogv2-sf-office-5-L.png")


def main() -> None:
    paths = [
        gen_apartment_7_r(),
        gen_apartment_8_l(),
        gen_apartment_8_r(),
        gen_apartment_9_l(),
        gen_apartment_9_r(),
        gen_office_5_l(),
    ]
    for p in paths:
        im = Image.open(p)
        print(f"Generated {p.name:34s} -> {im.size[0]}x{im.size[1]}")


if __name__ == "__main__":
    main()
