#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w3_jp_outdoor / b10_recipe-mixed.

Generates 6 Gold-standard 3/4 top-down Japanese commercial, office, and konbini buildings:
  1. jp-ogv2-recipe-mixed-tenant.png  (112x208, 7x13) - 5-story Tokyo mixed-tenant building + 1F konbini (door cols 4..5)
  2. jp-ogv2-recipe-office-slide.png  (80x176,  5x11) - 4-story cream-tiled neighborhood office building (door cols 1..2)
  3. jp-ogv2-recipe-office-shutter.png(96x176,  6x11) - 4-story cool-white urban office building (door cols 4..5)
  4. jp-ogv2-recipe-setback-shop.png  (96x256,  6x16) - 6-story Tokyo setback pencil-building + 1F shopfront (door cols 2..3)
  5. jp-ogv2-recipe-shutter-office.png(80x208,  5x13) - 5-story compact Tokyo concrete/tile office tower (door cols 0..1)
  6. jp-ogv2-recipe-wide-konbini.png  (128x208, 8x13) - Wide 8-tile apartment-over-konbini building (door cols 5..6)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0 or 255),
and material-tinted outlines (zero #000000 pure black pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# Shared Architectural Primitives (Tokyo Commercial / Office / Konbini Craft)
# =============================================================================

def draw_right_drop_shadow(c: Canvas, x_right: int, y0: int, y1: int, width: int = 2) -> None:
    """Cast 3/4 building mass shadow on right edge where transparent."""
    for y in range(y0, y1 + 1):
        c.shadow(x_right + 1, y, inner=True)
        if width >= 2:
            c.shadow(x_right + 2, y, inner=False)


def draw_rooftop_deck(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    parapet_ramp: list[RGBA],
    deck_style: str = "asphalt",
    coping_accent: RGBA | None = None,
) -> None:
    """3/4 top-down parapet wall + textured waterproofed roof slab + front coping cornice."""
    asph, pav, conc, kuro = R["asphalt"], R["pavement"], R["concrete"], R["kuro"]

    # Outer parapet outline (material-tinted dark, never #000000)
    c.rect(x0, y0, x1, y1, parapet_ramp[1])
    c.hline(x0, x1, y0, parapet_ramp[0])
    c.vline(x0, y0, y1, parapet_ramp[1])
    c.vline(x1, y0, y1, parapet_ramp[0])

    # Top parapet coping rim (back wall top plane, 2px)
    c.hline(x0 + 1, x1 - 1, y0 + 1, parapet_ramp[5])
    c.hline(x0 + 2, x1 - 2, y0 + 2, parapet_ramp[3])
    # Inner face of back parapet wall (visible in 3/4 view! 3px tall)
    c.hline(x0 + 3, x1 - 3, y0 + 3, parapet_ramp[2])
    c.hline(x0 + 3, x1 - 3, y0 + 4, parapet_ramp[1])
    c.hline(x0 + 3, x1 - 3, y0 + 5, asph[0])  # parapet base shadow on roof slab

    # Left & right parapet wall top planes (2px wide)
    c.vline(x0 + 1, y0 + 1, y1 - 2, parapet_ramp[5])
    c.vline(x0 + 2, y0 + 2, y1 - 3, parapet_ramp[3])
    c.vline(x1 - 2, y0 + 2, y1 - 3, parapet_ramp[3])
    c.vline(x1 - 1, y0 + 1, y1 - 2, parapet_ramp[4])

    # Coping stone seam ticks along parapet
    for sx in range(x0 + 8, x1 - 6, 12):
        c.set(sx, y0 + 1, parapet_ramp[3])
        c.set(sx, y1 - 2, parapet_ramp[3])
    for sy in range(y0 + 7, y1 - 5, 9):
        c.set(x0 + 1, sy, parapet_ramp[3])
        c.set(x1 - 1, sy, parapet_ramp[2])

    # Interior waterproofed roof deck (x0+3 .. x1-3, y0+6 .. y1-4)
    dx0, dx1 = x0 + 3, x1 - 3
    dy0, dy1 = y0 + 6, y1 - 4
    for y in range(dy0, dy1 + 1):
        for x in range(dx0, dx1 + 1):
            h_hash = (x * 7 + y * 13 + (x ^ y) * 3) % 11
            if deck_style == "concrete":
                col = pav[3] if h_hash < 5 else (pav[4] if h_hash < 8 else pav[2])
                if (x - dx0) % 16 == 0 or (y - dy0) % 10 == 0:
                    col = pav[1]
            elif deck_style == "green_urethane":
                mid = R["midori"]
                col = mid[2] if h_hash < 6 else (mid[3] if h_hash < 9 else mid[1])
                if (x - dx0) % 14 == 0 or (y - dy0) % 9 == 0:
                    col = mid[1]
            else:
                # Classic Japanese dark tar/gravel asphalt roof membrane
                col = asph[2] if h_hash < 5 else (asph[3] if h_hash < 8 else (asph[1] if h_hash < 10 else asph[4]))
                if (x - dx0) % 18 == 0 or (y - dy0) % 11 == 0:
                    col = asph[1]
            # Subtle left parapet cast shadow onto deck
            if x <= dx0 + 1:
                col = asph[0] if deck_style != "concrete" else pav[1]
            c.set(x, y, col)

    # Rooftop drainage scupper grates along front parapet inner edge
    for gx in (dx0 + 4, (dx0 + dx1) // 2, dx1 - 5):
        if dx0 + 2 <= gx <= dx1 - 3:
            c.set(gx, dy1, kuro[1])
            c.set(gx + 1, dy1, conc[4])

    # Front parapet wall top coping + front lip cornice (y1-3 .. y1)
    c.hline(x0 + 1, x1 - 1, y1 - 3, parapet_ramp[2])
    c.hline(x0, x1, y1 - 2, parapet_ramp[6] if len(parapet_ramp) > 6 else parapet_ramp[5])
    c.set(x0, y1 - 2, parapet_ramp[4])
    c.set(x1, y1 - 2, parapet_ramp[3])
    if coping_accent is not None:
        c.hline(x0 + 1, x1 - 1, y1 - 1, coping_accent)
    else:
        c.hline(x0 + 1, x1 - 1, y1 - 1, parapet_ramp[4])
    c.set(x0, y1 - 1, parapet_ramp[2])
    c.set(x1, y1 - 1, parapet_ramp[1])
    # Deep under-cornice shadow line
    c.hline(x0, x1, y1, parapet_ramp[0])


def draw_penthouse(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    wall_ramp: list[RGBA],
    roof_ramp: list[RGBA],
    door_side: str = "right",
) -> None:
    """3/4 elevator machine-room penthouse with overhanging cap slab, louver, steel door & cast shadow."""
    x1, y1 = x0 + w - 1, y0 + h - 1
    steel, kuro, yel = R["steel"], R["kuro"], R["yellow"]

    # Cast shadow on roof deck to right & bottom
    for sy in range(y0 + 5, y1 + 3):
        for sx in range(x0 + 3, x1 + 4):
            if sy > y1 or sx > x1:
                c.set(sx, sy, R["asphalt"][0])

    # Overhanging roof cap slab (y0 .. y0+5, protruding 1px left/right)
    c.rect(x0 - 1, y0, x1 + 1, y0 + 5, roof_ramp[3])
    c.hline(x0 - 1, x1 + 1, y0, roof_ramp[0])
    c.vline(x0 - 1, y0, y0 + 5, roof_ramp[1])
    c.vline(x1 + 1, y0, y0 + 5, roof_ramp[0])
    c.hline(x0, x1, y0 + 1, roof_ramp[5])
    for ry in range(y0 + 2, y0 + 4):
        for rx in range(x0, x1 + 1):
            c.set(rx, ry, roof_ramp[4] if (rx + ry) % 3 != 0 else roof_ramp[3])
    c.hline(x0 - 1, x1 + 1, y0 + 4, roof_ramp[6] if len(roof_ramp) > 6 else roof_ramp[5])
    c.hline(x0, x1, y0 + 5, roof_ramp[1])

    # Front & side penthouse body (y0+6 .. y1)
    for y in range(y0 + 6, y1 + 1):
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, wall_ramp[1])
            elif x == x1:
                c.set(x, y, wall_ramp[0])
            elif y == y1:
                c.set(x, y, wall_ramp[1])
            elif x >= x1 - 2:
                # Shaded right bevel of penthouse
                c.set(x, y, wall_ramp[2])
            elif y == y0 + 6:
                c.set(x, y, wall_ramp[1])
            else:
                c.set(x, y, wall_ramp[4] if (y % 3 != 0) else wall_ramp[3])

    # Steel maintenance door (5x9)
    dx = (x1 - 7) if door_side == "right" else (x0 + 2)
    dy0 = max(y0 + 8, y1 - 9)
    c.rect(dx, dy0, dx + 4, y1 - 1, kuro[1])
    c.rect(dx + 1, dy0 + 1, dx + 3, y1 - 1, steel[3])
    c.vline(dx + 1, dy0 + 1, y1 - 1, steel[4])
    c.set(dx + 3, (dy0 + y1) // 2, yel[4])  # brass handle / lock

    # Ventilation louver grille beside door
    lx = (x0 + 2) if door_side == "right" else (dx + 6)
    if lx + 4 < x1 - 2:
        for ly in range(y0 + 8, min(y0 + 14, y1 - 2)):
            c.hline(lx, lx + 4, ly, kuro[1] if (ly % 2 == 0) else steel[4])


def draw_ac_condenser(c: Canvas, x0: int, y0: int, w: int = 11, h: int = 8, cast_on_wall: bool = False) -> None:
    """Crisp Japanese outdoor HVAC condenser unit with circular dark fan grille & mounting feet."""
    cw, steel, kuro, grn = R["coolwhite"], R["steel"], R["kuro"], R["green"]
    x1, y1 = x0 + w - 1, y0 + h - 1

    # Shadow underneath / right
    sh_col = R["ink"][0] if cast_on_wall else R["asphalt"][0]
    c.hline(x0 + 1, x1 + 1, y1 + 1, sh_col)
    c.vline(x1 + 1, y0 + 1, y1 + 1, sh_col)

    # Top lid plane (2px) + front metal casing
    c.rect(x0, y0, x1, y1, cw[3])
    c.frame(x0, y0, x1, y1, steel[1])
    c.hline(x0 + 1, x1 - 1, y0 + 1, cw[5])
    c.vline(x0 + 1, y0 + 1, y1 - 1, cw[4])
    c.vline(x1 - 1, y0 + 2, y1 - 1, cw[2])

    # Circular fan housing on left side (5x5)
    fx, fy = x0 + 2, y0 + 2
    for dy in range(min(5, h - 3)):
        for dx in range(min(5, w - 5)):
            if (dx in (0, 4)) and (dy in (0, 4)):
                c.set(fx + dx, fy + dy, steel[2])
            else:
                c.set(fx + dx, fy + dy, kuro[0])
    # Fan hub & blade glint
    if h >= 7 and w >= 9:
        c.set(fx + 2, fy + 2, steel[4])
        c.set(fx + 1, fy + 2, steel[2])
        c.set(fx + 3, fy + 2, steel[2])
        c.set(fx + 2, fy + 1, steel[3])
        c.set(fx + 2, fy + 3, steel[2])
        # Right side vent slots + green power LED
        c.set(x1 - 2, y0 + 2, grn[4])
        for vy in range(y0 + 4, y1 - 1, 2):
            c.hline(x1 - 3, x1 - 2, vy, steel[2])

    # Mounting bracket feet
    c.set(x0 + 1, y1, steel[0])
    c.set(x1 - 1, y1, steel[0])


def draw_water_tank_cylindrical(c: Canvas, x0: int, y0: int, w: int = 16, h: int = 18) -> None:
    """Elevated Japanese FRP/stainless rooftop cylindrical water tank (受水槽) on steel frame."""
    cw, steel, kuro, blue = R["coolwhite"], R["steel"], R["kuro"], R["blue"]
    x1, y1 = x0 + w - 1, y0 + h - 1
    leg_y = y1 - 3

    # Cast shadow on roof deck
    for sy in range(leg_y, y1 + 2):
        c.hline(x0 + 1, x1 + 2, sy, R["asphalt"][0])

    # Steel I-beam support frame legs
    c.hline(x0 + 1, x1 - 1, leg_y, steel[2])
    for lx in (x0 + 2, (x0 + x1) // 2, x1 - 2):
        c.vline(lx, leg_y, y1, steel[1])
        c.set(lx, y1, kuro[1])

    # Cylindrical tank body (y0+2 .. leg_y-1)
    mid_x = x0 + w * 0.35
    for y in range(y0 + 1, leg_y):
        for x in range(x0 + 1, x1):
            # Rounded top dome & bottom ellipse
            if y == y0 + 1 and (x <= x0 + 2 or x >= x1 - 2):
                continue
            if x == x0 + 1 or x == x1 - 1:
                c.set(x, y, steel[1])
                continue
            # Specular cylindrical shading across width
            rel = (x - mid_x) / max(1.0, w * 0.5)
            if y == y0 + 1:
                col = cw[5]
            elif y == y0 + 2:
                col = cw[5] if rel < 0.3 else cw[4]
            elif rel < -0.35:
                col = cw[3]
            elif rel < 0.05:
                col = cw[5]
            elif rel < 0.45:
                col = cw[4]
            elif rel < 0.8:
                col = cw[2]
            else:
                col = cw[1]
            # Horizontal rib bands around tank
            if y in (y0 + 6, y0 + 10) and y < leg_y - 1:
                col = steel[3] if rel < 0.2 else steel[2]
            c.set(x, y, col)

    # Top inspection hatch cap
    cx = (x0 + x1) // 2
    c.hline(cx - 2, cx + 2, y0, steel[2])
    c.hline(cx - 1, cx + 1, y0 + 1, blue[3])

    # Steel inspection ladder up the front-right
    lx = x1 - 4
    for ly in range(y0 + 2, leg_y + 1):
        c.set(lx, ly, steel[1])
        c.set(lx + 2, ly, steel[1])
        if ly % 2 == 0:
            c.set(lx + 1, ly, steel[4])


def fill_tiled_wall(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: list[RGBA],
    *,
    tile_w: int = 6,
    tile_h: int = 4,
    right_shade_w: int = 5,
    pilaster_w: int = 4,
) -> None:
    """Rich Japanese porcelain-tile / precast-concrete exterior wall with mortar seams & 3/4 shading."""
    for y in range(y0, y1 + 1):
        row_idx = (y - y0) // tile_h
        is_h_seam = ((y - y0) % tile_h == 0)
        stagger = (tile_w // 2) if (row_idx % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if x == x0:
                c.set(x, y, ramp[1])
                continue
            if x == x1:
                c.set(x, y, ramp[0])
                continue
            # Left sunlit corner pilaster
            if x < x0 + pilaster_w:
                col = ramp[5] if x == x0 + 1 else ramp[4]
                if (y - y0) % 6 == 0:
                    col = ramp[3]
                c.set(x, y, col)
                continue
            # Right shaded 3/4 wall bevel / corner pilaster
            if x > x1 - right_shade_w:
                col = ramp[2] if x <= x1 - 3 else ramp[1]
                if (y - y0) % 6 == 0:
                    col = ramp[1] if x <= x1 - 3 else ramp[0]
                c.set(x, y, col)
                continue

            is_v_seam = ((x - x0 + stagger) % tile_w == 0)
            # Subtle left-to-right daylight falloff across façade
            span = max(1, x1 - x0)
            frac = (x - x0) / span
            base_i = 5 if frac < 0.32 else (4 if frac < 0.75 else 3)
            if is_h_seam:
                col = ramp[max(1, base_i - 1)]
            elif is_v_seam:
                col = ramp[max(2, base_i - 1)]
            else:
                # Subtle organic porcelain tile sheen variation
                micro = ((x * 5 + row_idx * 7) % 9 == 0)
                col = ramp[min(len(ramp) - 1, base_i + (1 if micro and frac < 0.5 else 0))]
            c.set(x, y, col)


def draw_floor_cornice(c: Canvas, x0: int, x1: int, y: int, ramp: list[RGBA], protrude: int = 0) -> None:
    """Crisp 3px architectural floor-slab cornice band: top highlight, fascia face, under-slab shadow."""
    lx0, lx1 = x0 - protrude, x1 + protrude
    c.hline(lx0, lx1, y, ramp[6] if len(ramp) > 6 else ramp[5])
    c.set(lx0, y, ramp[3])
    c.set(lx1, y, ramp[2])
    c.hline(lx0, lx1, y + 1, ramp[3])
    c.set(lx0, y + 1, ramp[1])
    c.set(lx1, y + 1, ramp[0])
    # Cast shadow on wall directly below cornice
    c.hline(x0 + 1, x1 - 1, y + 2, ramp[1])


def draw_downpipe(c: Canvas, x: int, y0: int, y1: int, pipe_ramp: list[RGBA] | None = None) -> None:
    """Exterior vertical rainwater downpipe with clamp brackets & shadow."""
    pr = pipe_ramp or R["steel"]
    for y in range(y0, y1 + 1):
        c.set(x, y, pr[5])
        c.set(x + 1, y, pr[2])
        if (y - y0) % 11 == 4:
            # Metal wall clamp band
            c.set(x - 1, y, pr[1])
            c.set(x, y, pr[6] if len(pr) > 6 else pr[5])
            c.set(x + 1, y, pr[1])


def draw_recessed_window(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    wall_ramp: list[RGBA],
    frame_ramp: list[RGBA] | None = None,
    panes: int = 2,
    blind_rows: int = 3,
    lit_mode: str = "warm",
    sill: bool = True,
    blind_ramp: list[RGBA] | None = None,
) -> None:
    """Deeply recessed 3/4 architectural window — NO flat gray boxes, NO white X-crosses!"""
    fr = frame_ramp or R["kuro"]
    br = blind_ramp or R["cream"]
    glass, yel, org, cw, fol, brk = R["glass"], R["yellow"], R["orange"], R["coolwhite"], R["foliage"], R["brick"]
    x1, y1 = x0 + w - 1, y0 + h - 1

    # Deep masonry reveal: dark soffit top & left recess shadow, sunlit right reveal edge
    c.hline(x0, x1, y0, wall_ramp[0])
    c.vline(x0, y0, y1, wall_ramp[1])
    c.vline(x1, y0, y1, wall_ramp[3])

    # Outer metal window frame (inset 1px from top/sides)
    fx0, fy0, fx1, fy1 = x0 + 1, y0 + 1, x1 - 1, y1 - (1 if sill else 0)
    c.rect(fx0, fy0, fx1, fy1, fr[1])
    c.hline(fx0, fx1, fy0, fr[0])

    # Interior glass area
    gx0, gy0, gx1, gy1 = fx0 + 1, fy0 + 1, fx1 - 1, fy1 - 1
    gw = max(1, gx1 - gx0 + 1)
    gh = max(1, gy1 - gy0 + 1)

    for gy in range(gy0, gy1 + 1):
        dy = gy - gy0
        for gx in range(gx0, gx1 + 1):
            dx = gx - gx0
            if dy < blind_rows:
                # Crisp horizontal Venetian / roller blind slats at top of window
                col = br[5] if (dy % 2 == 0) else br[3]
                if dx == gw - 1:
                    col = br[2]
                c.set(gx, gy, col)
                continue

            if lit_mode == "warm":
                # Smooth layered warm interior depth (lamp glow + curtains + desk/bookshelf silhouette)
                pane_w = max(4, gw // max(1, panes))
                pdx = dx % pane_w
                pmid = pane_w // 2
                dist_mid = abs(pdx - pmid)
                if dy == blind_rows:
                    col = R["cha"][3]
                elif dy <= blind_rows + 2:
                    col = yel[5] if dist_mid <= 1 else (yel[4] if dist_mid <= 2 else org[4])
                elif dy < gh - 3:
                    if pdx in (0, pane_w - 1) and pane_w >= 6:
                        col = R["cha"][5]  # warm side drape / interior wall reveal
                    else:
                        col = yel[4] if (dy <= blind_rows + 4 and dist_mid <= 1) else org[4]
                elif dy == gh - 3:
                    # Desktop / counter / plant top silhouette
                    col = fol[4] if (pdx == pmid and (gx0 + dx // pane_w) % 2 == 0) else org[3]
                else:
                    # Lower room furniture / desk / cabinet silhouette
                    col = R["wood"][2] if (1 <= pdx <= pane_w - 2) else R["cha"][2]
            elif lit_mode == "office_cool":
                # Deep tinted architectural glass with ceiling fluorescent strip & monitor hint
                if dy == blind_rows + 1 and (dx % 4 in (1, 2)):
                    col = cw[5]  # ceiling fluorescent tube reflection
                elif dy < gh // 2 + 1:
                    col = glass[2] if (dx + dy) % 4 != 0 else glass[3]
                elif dy == gh - 1 and (dx % 5 in (1, 2)):
                    col = glass[4]  # desk monitor glow
                else:
                    col = glass[1] if dx > gw // 2 else glass[2]
                # Subtle diagonal sky glint (1-2 pixels only, NOT an X-cross!)
                if dx in (1, 2) and dy == blind_rows + (dx - 1):
                    col = glass[5]
            elif lit_mode == "curtain":
                # Residential window with side curtains & warm lamp
                if dx <= 1 or dx >= gw - 2:
                    col = br[4] if dy % 2 == 0 else br[3]
                elif dy == blind_rows + 1 and dx == gw // 2:
                    col = yel[5]
                else:
                    col = glass[1] if dy > gh - 3 else R["navy"][1]
            else:
                # Deep dark tinted glass with subtle sky gradient + warm desk lamp
                col = glass[2] if dy < gh // 2 else glass[0]
                if dy == gh - 2 and dx == gw // 3:
                    col = yel[4]
                if dx == 1 and dy == blind_rows + 1:
                    col = glass[4]

            c.set(gx, gy, col)

    # Sliding sash vertical mullions + horizontal meeting rail
    if panes >= 2 and gw >= 5:
        for p_i in range(1, panes):
            mx = gx0 + (gw * p_i) // panes
            c.vline(mx, gy0, gy1, fr[1])
            if mx + 1 <= gx1:
                c.vline(mx + 1, gy0 + blind_rows, gy1, fr[3])  # aluminum sash glint
    if gh >= 8:
        ry = gy0 + max(blind_rows + 1, (gh * 3) // 5)
        if ry < gy1:
            c.hline(gx0, gx1, ry, fr[2])

    # Protruding stone/aluminum window sill with 1px drop shadow
    if sill:
        c.hline(x0 - 1, x1 + 1, y1, wall_ramp[6] if len(wall_ramp) > 6 else wall_ramp[5])
        c.set(x1 + 1, y1, wall_ramp[3])
        c.hline(x0, x1 + 1, y1 + 1, wall_ramp[1])


def draw_projecting_sign(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    bg_ramp: list[RGBA],
    fg_col: RGBA,
    accent_col: RGBA | None = None,
    mount_side: str = "left",
) -> None:
    """Projecting vertical Japanese sleeve sign (袖看板 / sode-kanban) with iron brackets & pixel glyphs."""
    kuro = R["kuro"]
    x1, y1 = x0 + w - 1, y0 + h - 1

    # Iron mounting brackets connecting to building wall
    bx0, bx1 = (x0 - 2, x0 - 1) if mount_side == "left" else (x1 + 1, x1 + 2)
    for by in (y0 + 2, y1 - 2):
        c.hline(bx0, bx1, by, kuro[1])
        c.hline(bx0, bx1, by + 1, kuro[0])

    # Drop shadow below & right of sign box
    c.hline(x0 + 1, x1 + 1, y1 + 1, R["ink"][0])

    # Sign frame & illuminated acrylic face
    c.rect(x0, y0, x1, y1, bg_ramp[3])
    c.frame(x0, y0, x1, y1, kuro[1])
    c.hline(x0 + 1, x1 - 1, y0 + 1, bg_ramp[5] if len(bg_ramp) > 5 else bg_ramp[4])
    if accent_col is not None and h >= 10:
        c.hline(x0 + 1, x1 - 1, y0 + 2, accent_col)
        c.hline(x0 + 1, x1 - 1, y1 - 1, accent_col)

    # Stylized crisp vertical Japanese kana/kanji pixel strokes
    cx = (x0 + x1) // 2
    top_glyph = y0 + (4 if accent_col else 3)
    for gy in range(top_glyph, y1 - 2, 4):
        if gy + 2 <= y1 - 2:
            c.hline(x0 + 2, x1 - 2, gy, fg_col)
            c.set(cx, gy + 1, fg_col)
            if (gy // 4) % 2 == 0 and x0 + 2 <= cx - 1:
                c.set(cx - 1, gy + 2, fg_col)
                c.set(min(x1 - 2, cx + 1), gy + 2, fg_col)
            else:
                c.hline(x0 + 2, x1 - 2, gy + 2, fg_col)


def draw_corrugated_shutter(c: Canvas, x0: int, y0: int, x1: int, y1: int, hood: bool = True) -> None:
    """Heavy Japanese commercial corrugated steel roll-up shutter with hood box & keyplate."""
    steel, ibu, kuro, yel = R["steel"], R["ibushi"], R["kuro"], R["yellow"]

    # Outer steel guide rails
    c.rect(x0, y0, x1, y1, steel[2])
    c.vline(x0, y0, y1, kuro[1])
    c.vline(x0 + 1, y0, y1, steel[4])
    c.vline(x1 - 1, y0, y1, steel[1])
    c.vline(x1, y0, y1, kuro[0])

    sy0 = y0
    if hood:
        # Protruding top roll-up shutter housing box (4px tall)
        c.rect(x0, y0, x1, y0 + 3, steel[3])
        c.hline(x0, x1, y0, steel[5])
        c.hline(x0, x1, y0 + 2, steel[2])
        c.hline(x0, x1, y0 + 3, kuro[0])
        sy0 = y0 + 4

    # Horizontal corrugated steel slats
    for y in range(sy0, y1 - 1):
        phase = (y - sy0) % 3
        for x in range(x0 + 2, x1 - 1):
            is_right_shade = (x > x1 - 5)
            if phase == 0:
                col = steel[4] if not is_right_shade else steel[3]
            elif phase == 1:
                col = ibu[3] if not is_right_shade else ibu[2]
            else:
                col = kuro[2] if not is_right_shade else kuro[1]
            c.set(x, y, col)

    # Center vertical mullion rail if shutter is wide (>= 26px)
    if x1 - x0 >= 26:
        mx = (x0 + x1) // 2
        c.vline(mx, sy0, y1 - 1, kuro[1])
        c.vline(mx + 1, sy0, y1 - 1, steel[4])

    # Brass lock escutcheon plates + bottom heavy rubber/steel threshold bar
    lock_y = max(sy0 + 2, y1 - 5)
    for lx in (x0 + 6, x1 - 7):
        if x0 + 3 <= lx <= x1 - 4:
            c.set(lx, lock_y, yel[4])
            c.set(lx + 1, lock_y, kuro[1])
    c.hline(x0 + 1, x1 - 1, y1 - 1, steel[4])
    c.hline(x0, x1, y1, kuro[1])


def draw_striped_awning(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    main_ramp: list[RGBA],
    alt_ramp: list[RGBA],
    stripe_w: int = 5,
) -> None:
    """3/4 sloped commercial shop awning with striped ribs, scalloped front valance & cast shadow."""
    valance_y = y1 - 2
    # Top mounting bar against wall
    c.hline(x0, x1, y0, R["kuro"][1])
    # Sloped top fabric plane (y0+1 .. valance_y-1)
    for y in range(y0 + 1, valance_y):
        t = (y - (y0 + 1)) / max(1, valance_y - y0 - 2)
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c.set(x, y, main_ramp[1])
                continue
            band = ((x - x0) // stripe_w) % 2
            rp = main_ramp if band == 0 else alt_ramp
            idx = 5 if t < 0.45 else 4
            if x > x1 - 5:
                idx = max(2, idx - 1)
            if (x - x0) % stripe_w == 0:
                idx = max(2, idx - 1)
            c.set(x, y, rp[min(len(rp) - 1, idx)])

    # Bright front fold crease + hanging scalloped valance
    for x in range(x0, x1 + 1):
        band = ((x - x0) // stripe_w) % 2
        rp = main_ramp if band == 0 else alt_ramp
        c.set(x, valance_y - 1, rp[min(len(rp) - 1, 5)])
        c.set(x, valance_y, rp[3])
        # Scalloped bottom fringe + dark under-awning shadow
        if (x - x0) % stripe_w not in (0, stripe_w - 1):
            c.set(x, y1 - 1, rp[2])
        else:
            c.set(x, y1 - 1, R["ink"][0])
        c.set(x, y1, R["ink"][0])


def draw_konbini_window_bay(c: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Bright glowing convenience-store plate-glass window showing stocked drink coolers & shelves."""
    kuro, steel, glass = R["kuro"], R["steel"], R["glass"]
    yel, org, red, grn, blue, cw, cream = (
        R["yellow"], R["orange"], R["red"], R["green"], R["blue"], R["coolwhite"], R["cream"]
    )

    # Dark anodized aluminum outer frame
    c.rect(x0, y0, x1, y1, kuro[1])
    c.hline(x0, x1, y0, kuro[0])

    gx0, gy0, gx1, gy1 = x0 + 1, y0 + 1, x1 - 1, y1 - 1
    gw = gx1 - gx0 + 1
    gh = gy1 - gy0 + 1

    # Warm brightly-lit interior ceiling & background
    for y in range(gy0, gy1 + 1):
        dy = y - gy0
        for x in range(gx0, gx1 + 1):
            if dy == 0:
                col = cw[5] if (x % 6 != 0) else yel[4]  # bright fluorescent ceiling tubes
            elif dy <= 2:
                col = yel[5] if (x + y) % 3 != 0 else cream[6]
            elif dy < gh - 4:
                col = cream[5]
            else:
                col = cream[3]
            c.set(x, y, col)

    # Interior stocked aisles / refrigerated drink cases & snack shelves!
    shelf_colors = [red[4], blue[4], grn[4], org[4], yel[4], R["teal"][4], R["pink"][3]]
    for sy_off in range(4, gh - 3, 4):
        sy = gy0 + sy_off
        if sy + 2 <= gy1:
            # Shelf plank
            c.hline(gx0 + 1, gx1 - 1, sy + 2, steel[3])
            # Colorful stocked products (cans, bento boxes, snack packs)
            for sx in range(gx0 + 1, gx1 - 1):
                if (sx - gx0) % 7 == 0:
                    c.set(sx, sy, steel[2])
                    c.set(sx, sy + 1, steel[2])
                else:
                    pcol = shelf_colors[(sx * 3 + sy_off) % len(shelf_colors)]
                    c.set(sx, sy, cw[5] if (sx % 2 == 0 and sy_off == 4) else pcol)
                    c.set(sx, sy + 1, pcol)

    # Promotional poster decals near top-left of glass + magazine rack along bottom-front
    if gw >= 14 and gh >= 12:
        # Red/yellow "SALE / 新発売" window poster
        c.rect(gx0 + 2, gy0 + 2, gx0 + 6, gy0 + 6, red[4])
        c.hline(gx0 + 3, gx0 + 5, gy0 + 3, cw[5])
        c.hline(gx0 + 3, gx0 + 5, gy0 + 5, yel[5])
        # Front-window slanted magazine rack along bottom 3 rows
        for mx in range(gx0 + 2, gx1 - 1):
            if mx % 3 != 0:
                c.set(mx, gy1 - 1, shelf_colors[(mx * 5) % len(shelf_colors)])
                c.set(mx, gy1, R["cedar"][4])

    # Vertical aluminum mullions every ~14px + subtle diagonal glass sheen
    for mx in range(gx0 + 14, gx1 - 6, 15):
        c.vline(mx, gy0, gy1, kuro[2])
        c.vline(mx + 1, gy0, gy1, glass[5])
    # Subtle glass specular glint
    if gw >= 8 and gh >= 8:
        c.set(gx0 + 1, gy0 + 2, cw[5])
        c.set(gx0 + 2, gy0 + 3, glass[6])
        c.set(gx0 + 1, gy0 + 4, glass[5])


def draw_konbini_auto_door(c: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Double sliding glass automatic door (自動ドア) exact to access tile columns."""
    kuro, steel, glass, blue, cw, yel, cream, pav = (
        R["kuro"], R["steel"], R["glass"], R["blue"], R["coolwhite"], R["yellow"], R["cream"], R["pavement"]
    )
    mid = (x0 + x1) // 2

    # Outer dark aluminum portal frame
    c.rect(x0, y0, x1, y1, kuro[1])
    c.vline(x0, y0, y1, steel[2])
    c.vline(x1, y0, y1, kuro[0])

    # Overhead automatic sensor header + transom glass (y0+1 .. y0+4)
    c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 3, steel[2])
    c.hline(x0 + 2, x1 - 2, y0 + 1, steel[4])
    # Black infrared motion sensor pod centered at top
    c.rect(mid - 3, y0 + 1, mid + 3, y0 + 2, kuro[0])
    c.set(mid, y0 + 1, R["green"][4])  # active sensor indicator LED
    c.hline(x0 + 1, x1 - 1, y0 + 4, kuro[0])

    # Double sliding glass door leaves: left (x0+2 .. mid-1), right (mid+2 .. x1-2)
    dy0, dy1 = y0 + 5, y1 - 3
    for lx0, lx1 in [(x0 + 2, mid - 1), (mid + 2, x1 - 2)]:
        c.frame(lx0 - 1, dy0, lx1 + 1, dy1, steel[3])
        for y in range(dy0 + 1, dy1):
            for x in range(lx0, lx1 + 1):
                # Warm bright konbini interior visible through glass doors
                if y <= dy0 + 3:
                    col = cw[5] if (x % 3 != 0) else yel[4]
                elif y < (dy0 + dy1) // 2:
                    col = glass[4] if (x + y) % 3 == 0 else cream[4]
                else:
                    col = glass[2] if (x + y) % 2 == 0 else glass[3]
                c.set(x, y, col)

        # Signature Japanese blue/white "自動ドア" safety band across waist height!
        band_y = (dy0 + dy1) // 2 + 1
        c.hline(lx0, lx1, band_y, blue[3])
        for bx in range(lx0 + 1, lx1, 2):
            c.set(bx, band_y, cw[5])
        # Diagonal glass reflection
        if lx1 - lx0 >= 4:
            c.set(lx0 + 1, dy0 + 2, cw[5])
            c.set(lx0 + 2, dy0 + 3, glass[6])
            c.set(lx0 + 1, dy0 + 4, glass[5])

    # Center meeting stile seam (2px dark rubber/metal seal)
    c.vline(mid, dy0, dy1, kuro[0])
    c.vline(mid + 1, dy0, dy1, kuro[1])

    # Stainless threshold + dark rubber welcome mat right at ground row (y1-2 .. y1)
    c.hline(x0, x1, y1 - 2, steel[4])
    c.hline(x0 + 2, x1 - 2, y1 - 1, kuro[2])
    c.hline(x0 + 1, x1 - 1, y1, pav[1])


def draw_office_lobby_door(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    style: str = "steel",
) -> None:
    """Recessed Japanese office building entrance (steel door + glass sidelight + intercom + step)."""
    kuro, steel, glass, yel, cw, pav, stone = (
        R["kuro"], R["steel"], R["glass"], R["yellow"], R["coolwhite"], R["pavement"], R["stone"]
    )

    # Deep recessed portal surround
    c.rect(x0, y0, x1, y1, stone[1])
    c.hline(x0, x1, y0, kuro[0])
    c.vline(x0, y0, y1, stone[2])
    c.vline(x1, y0, y1, kuro[0])

    # Overhead illuminated building nameplate / transom window (y0+1 .. y0+5)
    c.rect(x0 + 2, y0 + 1, x1 - 2, y0 + 5, kuro[1])
    for tx in range(x0 + 3, x1 - 2):
        c.set(tx, y0 + 2, cw[5] if tx % 3 != 0 else glass[5])
        c.set(tx, y0 + 3, yel[4] if (tx - x0) % 4 in (1, 2) else glass[3])
        c.set(tx, y0 + 4, glass[2])

    # Split into main door leaf (left 60%) + glass sidelight/directory pier (right 40%)
    dy0, dy1 = y0 + 6, y1 - 3
    split_x = x0 + ((x1 - x0) * 3) // 5

    if style == "steel":
        # Heavy brushed-steel office door with tall vertical vision glass slot
        c.rect(x0 + 2, dy0, split_x, dy1, steel[3])
        c.frame(x0 + 2, dy0, split_x, dy1, kuro[1])
        c.vline(x0 + 3, dy0 + 1, dy1 - 1, steel[5])
        # Narrow vertical wired-glass vision window inside steel door
        vx0 = x0 + 5
        vx1 = min(split_x - 3, vx0 + 3)
        if vx1 >= vx0:
            c.rect(vx0, dy0 + 2, vx1, dy1 - 5, kuro[1])
            for vy in range(dy0 + 3, dy1 - 5):
                for vx in range(vx0 + 1, vx1 + 1):
                    c.set(vx, vy, glass[4] if (vx + vy) % 3 == 0 else glass[2])
        # Stainless push-bar / lever handle
        hy = (dy0 + dy1) // 2 + 1
        c.vline(split_x - 2, hy - 1, hy + 1, yel[4])
    else:
        # Tempered glass lobby door in dark anodized frame
        c.rect(x0 + 2, dy0, split_x, dy1, kuro[1])
        for y in range(dy0 + 1, dy1):
            for x in range(x0 + 3, split_x):
                if y <= dy0 + 2:
                    col = yel[4]  # warm lobby ceiling downlight
                elif (x + y) % 5 == 0:
                    col = glass[4]
                else:
                    col = glass[2] if y < (dy0 + dy1) // 2 else glass[1]
                c.set(x, y, col)
        # Vertical stainless pull handle bar
        c.vline(split_x - 2, dy0 + 4, dy1 - 4, cw[5])

    # Right sidelight window + stainless intercom/tenant directory panel
    if split_x + 2 <= x1 - 2:
        c.rect(split_x + 1, dy0, x1 - 2, dy1, steel[2])
        # Glass sidelight strip
        sx1 = max(split_x + 2, x1 - 5)
        for y in range(dy0 + 1, dy1 - 1):
            for x in range(split_x + 2, sx1):
                c.set(x, y, yel[3] if y <= dy0 + 3 else glass[1])
        # Tenant directory & intercom buttons on right jamb
        if x1 - 3 >= sx1:
            c.rect(sx1, dy0 + 2, x1 - 2, dy0 + 8, cw[4])
            for py in range(dy0 + 3, dy0 + 8, 2):
                c.hline(sx1 + 1, x1 - 3, py, R["blue"][3])
            c.set(x1 - 3, dy0 + 10, steel[5])
            c.set(x1 - 3, dy0 + 11, R["red"][4])

    # Granite lobby threshold step (2 tiers at bottom y1-2 .. y1)
    c.hline(x0, x1, y1 - 2, pav[5])
    c.hline(x0, x1, y1 - 1, pav[3])
    c.hline(x0, x1, y1, pav[1])


# =============================================================================
# 1. jp-ogv2-recipe-mixed-tenant.png (112x208, 7x13)
#    5-story Tokyo mixed-tenant commercial building + 1F Konbini
#    Door access tiles: (4,13), (5,13) -> x = 64..95!
# =============================================================================
def gen_mixed_tenant() -> Path:
    c = Canvas(112, 208)
    cream, kinari, stone, conc, pav = R["cream"], R["kinari"], R["stone"], R["concrete"], R["pavement"]
    steel, kuro, glass, cw = R["steel"], R["kuro"], R["glass"], R["coolwhite"]
    blue, org, grn, red, yel = R["blue"], R["orange"], R["green"], R["red"], R["yellow"]

    bx0, bx1 = 3, 108  # 106px wide architectural body + 2px right cast shadow + left sign clearance

    # 3/4 building mass shadow on right
    draw_right_drop_shadow(c, bx1, 10, 207, width=2)

    # --- 1) 3/4 Rooftop Parapet, Deck, Elevator Penthouse & AC Condensers (y=4..48, 22% height) ---
    draw_rooftop_deck(c, bx0, 6, bx1, 48, parapet_ramp=conc, deck_style="asphalt", coping_accent=cream[5])

    # Elevator Penthouse on back-left protruding above parapet (x=8..35, y=1..27)
    draw_penthouse(c, 8, 1, 28, 27, wall_ramp=conc, roof_ramp=steel, door_side="right")

    # Steel refrigerant/cable tray bridge running across roof deck
    c.hline(36, 86, 22, steel[4])
    c.hline(36, 86, 23, steel[1])
    for px in range(40, 86, 10):
        c.set(px, 24, kuro[0])

    # Twin HVAC outdoor condenser units on right half of roof + rooftop vent hood
    draw_ac_condenser(c, 66, 13, w=14, h=9)
    draw_ac_condenser(c, 84, 13, w=14, h=9)
    draw_ac_condenser(c, 74, 28, w=13, h=8)
    # Small mushroom exhaust vent on center-left deck
    c.rect(45, 31, 50, 35, steel[3])
    c.hline(44, 51, 30, steel[5])
    c.hline(45, 50, 36, R["asphalt"][0])

    # --- 2) Upper 4 Warm Ceramic-Tiled Commercial Tenant Stories (5F..2F, y=49..166) ---
    fill_tiled_wall(c, bx0, 49, bx1, 166, cream, tile_w=6, tile_h=4, right_shade_w=6, pilaster_w=4)

    # Structural stone/concrete vertical piers dividing façade into bays + right exterior downpipe
    for px in (bx0 + 3, 38, 72, bx1 - 6):
        for y in range(49, 167):
            c.set(px, y, stone[5] if px < 80 else stone[3])
            c.set(px + 1, y, stone[3] if px < 80 else stone[2])
    draw_downpipe(c, bx1 - 3, 49, 166, steel)

    # Floor slab cornices between stories: 5F (49..76), 4F (79..106), 3F (109..136), 2F (139..166)
    for cy in (76, 106, 136):
        draw_floor_cornice(c, bx0, bx1, cy, stone, protrude=1)

    # 5F (y=52..74): Accounting / Law Office — 3 pairs of recessed dark-bronze windows
    draw_recessed_window(c, 11, 53, 23, 18, wall_ramp=cream, panes=2, blind_rows=3, lit_mode="office_cool")
    draw_recessed_window(c, 43, 53, 25, 18, wall_ramp=cream, panes=2, blind_rows=2, lit_mode="warm")
    draw_recessed_window(c, 77, 53, 22, 18, wall_ramp=cream, panes=2, blind_rows=4, lit_mode="office_cool")

    # 4F (y=82..104): Dental Clinic / Design Studio — wide windows + warm lights
    draw_recessed_window(c, 11, 83, 23, 18, wall_ramp=cream, panes=2, blind_rows=2, lit_mode="warm", blind_ramp=cw)
    draw_recessed_window(c, 43, 83, 25, 18, wall_ramp=cream, panes=3, blind_rows=2, lit_mode="office_cool", blind_ramp=cw)
    draw_recessed_window(c, 77, 83, 22, 18, wall_ramp=cream, panes=2, blind_rows=3, lit_mode="warm", blind_ramp=cw)

    # 3F (y=112..134): Cram School / Clinic Signboard on left bay + warm lit windows on center/right!
    # Left bay horizontal illuminated clinic/cram-school signboard (echoing before_strip_4x panel 1!)
    c.rect(9, 114, 36, 129, blue[2])
    c.frame(9, 114, 36, 129, kuro[1])
    c.hline(10, 35, 115, blue[4])
    c.hline(10, 35, 130, stone[1])  # drop shadow
    # Circular white emblem + crisp pixel text on 3F signboard
    c.rect(12, 118, 17, 124, cw[5])
    c.set(12, 118, blue[2]); c.set(17, 118, blue[2])
    c.set(12, 124, blue[2]); c.set(17, 124, blue[2])
    c.set(14, 121, blue[3]); c.set(15, 121, grn[4])
    for tx in range(20, 34, 3):
        c.hline(tx, tx + 1, 119, cw[5])
        c.hline(tx, tx + 1, 123, yel[5])
    draw_recessed_window(c, 43, 113, 25, 18, wall_ramp=cream, panes=2, blind_rows=2, lit_mode="warm")
    draw_recessed_window(c, 77, 113, 22, 18, wall_ramp=cream, panes=2, blind_rows=2, lit_mode="warm")

    # 2F (y=142..165): Cafe / Izakaya Tenant with continuous wrought-iron balcony railing + AC unit!
    draw_recessed_window(c, 11, 142, 24, 19, wall_ramp=cream, panes=2, blind_rows=1, lit_mode="warm", sill=False)
    draw_recessed_window(c, 43, 142, 25, 19, wall_ramp=cream, panes=3, blind_rows=1, lit_mode="warm", sill=False)
    draw_recessed_window(c, 77, 142, 18, 19, wall_ramp=cream, panes=2, blind_rows=2, lit_mode="curtain", sill=False)
    # 2F Balcony wrought-iron railing + flower pots + exterior AC condenser (echoing panel 1!)
    c.hline(9, 70, 156, kuro[2])
    c.hline(9, 70, 162, stone[5])
    c.hline(9, 70, 163, stone[1])
    for rx in range(10, 70, 3):
        c.vline(rx, 157, 161, kuro[1])
    # Potted balcony greenery on 2F rail
    for gx in (15, 28, 50, 61):
        c.rect(gx, 158, gx + 3, 160, R["foliage"][4])
        c.set(gx + 1, 157, R["foliage"][5])
        c.hline(gx, gx + 3, 161, R["brick"][4])
    draw_ac_condenser(c, 89, 155, w=11, h=7, cast_on_wall=True)

    # Projecting Vertical Tenant Signs (袖看板 / sode-kanban) on left & right!
    draw_projecting_sign(c, 0, 56, 6, 38, bg_ramp=yel, fg_col=kuro[0], accent_col=red[4], mount_side="right")
    draw_projecting_sign(c, 0, 102, 6, 34, bg_ramp=cw, fg_col=blue[1], accent_col=grn[4], mount_side="right")
    draw_projecting_sign(c, 105, 78, 7, 42, bg_ramp=red, fg_col=cw[5], accent_col=yel[5], mount_side="left")

    # --- 3) 1F Bright Convenience-Store Frontage (y=167..207, Door at cols 4..5: x=64..95!) ---
    # Projecting 3/4 Konbini Canopy & Tri-Color Illuminated Fascia (x=2..109, y=167..180)
    c.hline(2, 109, 167, steel[1])
    c.hline(2, 109, 168, cw[5])  # sunlit canopy top plane
    c.hline(2, 109, 169, cw[3])
    # Iconic Blue-White-Orange Konbini Fascia Signbox (y=170..178)
    c.rect(2, 170, 109, 178, cw[5])
    c.frame(2, 170, 109, 178, kuro[1])
    c.hline(3, 108, 171, blue[3])
    c.hline(3, 108, 172, blue[4])
    c.hline(3, 108, 173, cw[5])
    c.hline(3, 108, 174, cw[5])
    c.hline(3, 108, 175, grn[4])
    c.hline(3, 108, 176, org[4])
    c.hline(3, 108, 177, org[3])
    # Highlighted "24H" badge & stylized konbini logo text on fascia
    c.rect(6, 171, 16, 177, blue[1])
    c.hline(8, 14, 173, yel[5])
    c.hline(8, 14, 175, cw[5])
    for lx in range(24, 92, 5):
        c.hline(lx, lx + 2, 173, blue[2])
        c.hline(lx, lx + 2, 174, blue[1])
    # Under-fascia dark shadow + warm downlights at y=179..180
    c.hline(3, 108, 179, kuro[0])
    c.hline(3, 108, 180, kuro[1])
    for lx in range(12, 104, 14):
        c.hline(lx, lx + 2, 179, yel[5])

    # 1F Wall Base & Structural Piers (y=181..207)
    c.rect(bx0, 181, bx1, 207, conc[4])
    c.vline(bx0, 181, 207, kuro[1])
    c.vline(bx1, 181, 207, conc[0])

    # Left 4 tiles (cols 0..3, x=5..63): Glowing Konbini Display Windows + Kickplate!
    draw_konbini_window_bay(c, 6, 181, 63, 199)
    # Tiled lower apron / kickplate below konbini window (y=200..206) + 3 orange/red promo stands
    c.rect(5, 200, 63, 205, blue[2])
    c.hline(5, 63, 200, cw[5])
    for tx in range(6, 63, 4):
        c.vline(tx, 201, 205, blue[1])
    # Colorful red/orange newspaper & promo bins along window base (echoing panel 1!)
    for nx in (12, 28, 44):
        c.rect(nx, 197, nx + 7, 205, org[4])
        c.frame(nx, 197, nx + 7, 205, red[1])
        c.hline(nx + 1, nx + 6, 198, cw[5])
        c.hline(nx + 1, nx + 6, 200, red[3])

    # DOOR ACCESS AT COLS 4..5 (x = 64..95): Double Sliding Glass Automatic Door!
    draw_konbini_auto_door(c, 64, 181, 95, 207)

    # Right 1 tile (col 6, x=96..108): Tiled Corner Pier + Lit Konbini Stand Sign & Trash/Recycle Bin
    c.rect(96, 181, 107, 206, cream[4])
    c.vline(107, 181, 206, cream[2])
    # Illuminated ATM / Coffee vertical wall lightbox
    c.rect(98, 183, 105, 195, cw[5])
    c.frame(98, 183, 105, 195, kuro[1])
    c.rect(99, 184, 104, 187, grn[4])
    c.hline(100, 103, 190, org[4])
    c.hline(100, 103, 192, blue[3])
    # Neat silver store recycling bin at corner base
    c.rect(98, 198, 105, 206, steel[4])
    c.frame(98, 198, 105, 206, steel[1])
    c.hline(99, 104, 200, blue[3])

    # Ground sidewalk plinth line across non-door sections (y=206..207)
    c.hline(bx0, 63, 206, pav[4])
    c.hline(bx0, 63, 207, pav[1])
    c.hline(96, bx1, 206, pav[3])
    c.hline(96, bx1, 207, pav[1])

    return c.save("jp-ogv2-recipe-mixed-tenant.png")


# =============================================================================
# 2. jp-ogv2-recipe-office-slide.png (80x176, 5x11)
#    4-story cream-tiled Japanese neighborhood office building
#    Door access tiles: (1,11), (2,11) -> x = 16..47!
# =============================================================================
def gen_office_slide() -> Path:
    c = Canvas(80, 176)
    cream, kinari, stone, conc, pav = R["cream"], R["kinari"], R["stone"], R["concrete"], R["pavement"]
    steel, kuro, yel, org, cw = R["steel"], R["kuro"], R["yellow"], R["orange"], R["coolwhite"]

    bx0, bx1 = 3, 75
    draw_right_drop_shadow(c, bx1, 10, 175, width=2)

    # --- 1) 3/4 Rooftop Parapet, Cylindrical Water Tank & AC Unit (y=3..40, 22% height) ---
    draw_rooftop_deck(c, bx0, 6, bx1, 40, parapet_ramp=stone, deck_style="asphalt", coping_accent=cream[6])

    # Elevated Cylindrical Water Tank on steel frame on right side (x=47..67, y=2..27, matching panel 2!)
    draw_water_tank_cylindrical(c, 47, 2, w=20, h=25)
    # Horizontal supply pipe from water tank to compact stairwell penthouse on left
    c.hline(26, 47, 23, steel[4])
    c.hline(26, 47, 24, steel[1])

    # Compact 3/4 stairwell penthouse + AC condenser on left rooftop deck
    draw_penthouse(c, 8, 4, 18, 21, wall_ramp=stone, roof_ramp=steel, door_side="right")
    draw_ac_condenser(c, 29, 26, w=13, h=8)

    # --- 2) Upper 3 Cream-Tiled Office Floors (4F, 3F, 2F: y=41..136) ---
    fill_tiled_wall(c, bx0, 41, bx1, 136, cream, tile_w=5, tile_h=4, right_shade_w=6, pilaster_w=4)

    # Warm sandstone corner quoins on left edge & exterior rainwater downpipe on right!
    for y in range(41, 137):
        if ((y - 41) // 4) % 2 == 0:
            c.hline(bx0 + 1, bx0 + 4, y, kinari[5])
    draw_downpipe(c, bx1 - 3, 41, 136, steel)

    # Floor slab cornices between 4F (41..70), 3F (73..102), 2F (105..136)
    draw_floor_cornice(c, bx0, bx1, 70, cream, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 102, cream, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 135, stone, protrude=1)

    # Paired Japanese Aluminum Sliding Windows (引違い窓) with Venetian blinds & depth
    # 4F (y=46..65)
    draw_recessed_window(c, 12, 46, 23, 18, wall_ramp=cream, frame_ramp=steel, panes=2, blind_rows=3, lit_mode="office_cool")
    draw_recessed_window(c, 40, 46, 24, 18, wall_ramp=cream, frame_ramp=steel, panes=2, blind_rows=5, lit_mode="warm")

    # 3F (y=78..97) + small stainless exhaust hood
    draw_recessed_window(c, 12, 78, 23, 18, wall_ramp=cream, frame_ramp=steel, panes=2, blind_rows=2, lit_mode="warm")
    draw_recessed_window(c, 40, 78, 24, 18, wall_ramp=cream, frame_ramp=steel, panes=2, blind_rows=3, lit_mode="office_cool")
    c.rect(66, 82, 69, 86, steel[4])
    c.hline(66, 69, 86, kuro[1])

    # 2F (y=110..129) + Wall-mounted AC condenser + Projecting vertical office sign!
    draw_recessed_window(c, 12, 110, 23, 18, wall_ramp=cream, frame_ramp=steel, panes=2, blind_rows=2, lit_mode="warm")
    draw_recessed_window(c, 40, 110, 20, 18, wall_ramp=cream, frame_ramp=steel, panes=2, blind_rows=4, lit_mode="office_cool")
    draw_ac_condenser(c, 61, 121, w=10, h=7, cast_on_wall=True)
    draw_projecting_sign(c, 0, 74, 5, 34, bg_ramp=R["navy"], fg_col=cw[5], accent_col=yel[4], mount_side="right")

    # --- 3) 1F Yellow-Accented Shuttered Entrance & Steel Lobby Door (y=138..175) ---
    # Door access tiles: (1,11), (2,11) -> x = 16..47!
    c.rect(bx0, 138, bx1, 175, stone[3])
    c.vline(bx0, 138, 175, stone[1])
    c.vline(bx1, 138, 175, stone[0])

    # Projecting Yellow & Cream Striped Awning across 1F (x=2..76, y=138..148)
    draw_striped_awning(c, 2, 138, 76, 148, main_ramp=yel, alt_ramp=cream, stripe_w=6)

    # Left bay (col 0: x=4..16): Corrugated steel shutter
    draw_corrugated_shutter(c, 5, 149, 16, 174, hood=True)

    # Center-left Door bay (cols 1..2: x=17..46): Steel Lobby Door + Glass Sidelight!
    draw_office_lobby_door(c, 17, 149, 46, 175, style="steel")

    # Right bay (cols 3..4: x=47..73): Wide Corrugated Steel Shutter!
    draw_corrugated_shutter(c, 47, 149, 73, 174, hood=True)

    # Ground plinth below shutters
    c.hline(bx0, 16, 175, pav[1])
    c.hline(47, bx1, 175, pav[1])

    return c.save("jp-ogv2-recipe-office-slide.png")


# =============================================================================
# 3. jp-ogv2-recipe-office-shutter.png (96x176, 6x11)
#    4-story white/pale-gray urban Japanese office building
#    Door access tiles: (4,11), (5,11) -> x = 64..95!
# =============================================================================
def gen_office_shutter() -> Path:
    c = Canvas(96, 176)
    cw, white, ibu, conc, pav = R["coolwhite"], R["white"], R["ibushi"], R["concrete"], R["pavement"]
    steel, kuro, glass, yel, blue = R["steel"], R["kuro"], R["glass"], R["yellow"], R["blue"]

    bx0, bx1 = 3, 92
    draw_right_drop_shadow(c, bx1, 10, 175, width=2)

    # --- 1) 3/4 Rooftop Parapet, FRP Water Tank & Pipework Manifold (y=4..40, 22% height) ---
    draw_rooftop_deck(c, bx0, 5, bx1, 40, parapet_ramp=ibu, deck_style="concrete", coping_accent=white[6])

    # Elevated FRP Box/Cylindrical Water Tank + Steel Pipework on right (x=56..82, y=3..27)
    draw_water_tank_cylindrical(c, 60, 3, w=20, h=23)
    # Multi-pipe steel manifold running from tank across roof deck!
    c.hline(24, 60, 18, steel[5])
    c.hline(24, 60, 19, steel[2])
    c.hline(30, 60, 22, R["blue"][4])
    c.vline(24, 18, 28, steel[4])
    c.vline(30, 22, 30, R["blue"][3])
    # Left rooftop access penthouse / skylight hatch + AC unit
    draw_penthouse(c, 9, 3, 20, 22, wall_ramp=cw, roof_ramp=ibu, door_side="right")
    draw_ac_condenser(c, 36, 25, w=13, h=8)

    # --- 2) Upper 3 White / Pale-Gray Urban Office Floors (4F, 3F, 2F: y=41..136) ---
    fill_tiled_wall(c, bx0, 41, bx1, 136, white, tile_w=8, tile_h=5, right_shade_w=6, pilaster_w=5)
    draw_downpipe(c, bx1 - 3, 41, 136, steel)

    # Architectural horizontal spandrel reveals & cornices
    draw_floor_cornice(c, bx0, bx1, 71, ibu, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 103, ibu, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 135, ibu, protrude=1)

    # 4F (y=45..68): Crisp Dark Charcoal Curtain-Wall Ribbon Window Band (echoing panel 3, upgraded!)
    c.rect(9, 46, 84, 67, kuro[1])
    c.hline(9, 84, 46, kuro[0])
    c.hline(8, 85, 68, white[6])  # continuous stone sill
    c.hline(9, 85, 69, ibu[2])
    # 4 recessed curtain-wall bays inside the dark aluminum ribbon band
    for rx0, rx1, lmode in [(12, 27, "office_cool"), (30, 45, "warm"), (48, 63, "office_cool"), (66, 81, "warm")]:
        draw_recessed_window(
            c, rx0, 47, rx1 - rx0 + 1, 19,
            wall_ramp=kuro, frame_ramp=steel, panes=2, blind_rows=3, lit_mode=lmode, sill=False,
        )

    # 3F (y=75..100): Paired Windows + Center Wall-Mounted Split AC Unit (matching panel 3!)
    draw_recessed_window(c, 12, 77, 24, 19, wall_ramp=white, frame_ramp=kuro, panes=2, blind_rows=2, lit_mode="warm")
    draw_ac_condenser(c, 41, 84, w=12, h=8, cast_on_wall=True)
    # Refrigerant conduit pipe into wall
    c.hline(37, 41, 86, cream_pipe := R["cream"][4])
    c.vline(37, 81, 86, cream_pipe)
    draw_recessed_window(c, 57, 77, 24, 19, wall_ramp=white, frame_ramp=kuro, panes=2, blind_rows=3, lit_mode="office_cool")

    # 2F (y=107..133): Corporate Plaque + Paired Recessed Windows + Projecting Vertical Sign
    # Crisp corporate stainless/blue signboard on left bay (echoing panel 3!)
    c.rect(11, 114, 24, 124, cw[5])
    c.frame(11, 114, 24, 124, steel[2])
    c.hline(12, 23, 125, ibu[2])
    c.hline(13, 22, 116, blue[3])
    c.hline(13, 20, 119, kuro[2])
    c.hline(13, 22, 121, kuro[2])
    draw_recessed_window(c, 29, 109, 23, 19, wall_ramp=white, frame_ramp=kuro, panes=2, blind_rows=2, lit_mode="warm")
    draw_recessed_window(c, 57, 109, 24, 19, wall_ramp=white, frame_ramp=kuro, panes=2, blind_rows=2, lit_mode="warm")
    draw_projecting_sign(c, 0, 76, 5, 36, bg_ramp=blue, fg_col=cw[5], accent_col=yel[5], mount_side="right")

    # --- 3) 1F Wide Corrugated Shutter + Right-Side Glass Lobby Entrance (y=138..175) ---
    # Door access tiles: (4,11), (5,11) -> x = 64..95!
    c.rect(bx0, 138, bx1, 175, ibu[3])
    c.vline(bx0, 138, 175, ibu[1])
    c.vline(bx1, 138, 175, ibu[0])

    # Yellow & White Awning over the 4-tile shutter bay (cols 0..3: x=2..63)
    draw_striped_awning(c, 2, 138, 63, 148, main_ramp=yel, alt_ramp=white, stripe_w=6)
    draw_corrugated_shutter(c, 5, 149, 62, 174, hood=True)
    c.hline(bx0, 63, 175, pav[1])

    # Right-Side Modern Glass Office Lobby Entrance at cols 4..5 (x=64..91)!
    # Brushed steel entrance canopy hood above glass lobby door (y=139..144)
    c.rect(64, 139, 91, 143, steel[4])
    c.hline(64, 91, 139, cw[5])
    c.hline(64, 91, 143, kuro[0])
    draw_office_lobby_door(c, 64, 144, 91, 175, style="glass")

    return c.save("jp-ogv2-recipe-office-shutter.png")


# =============================================================================
# 4. jp-ogv2-recipe-setback-shop.png (96x256, 6x16)
#    Tall 6-story Tokyo setback pencil-building + glowing 1F retail shopfront
#    Door access tiles: (2,16), (3,16) -> x = 32..63!
# =============================================================================
def gen_setback_shop() -> Path:
    c = Canvas(96, 256)
    cream, kinari, stone, conc, pav = R["cream"], R["kinari"], R["stone"], R["concrete"], R["pavement"]
    wood, cedar, dw, fw = R["wood"], R["cedar"], R["darkwood"], R["floorwood"]
    steel, kuro, glass, cw = R["steel"], R["kuro"], R["glass"], R["coolwhite"]
    yel, org, red, grn, blue, fol = R["yellow"], R["orange"], R["red"], R["green"], R["blue"], R["foliage"]

    # Stepped Tokyo setback silhouette:
    #   Upper narrow tower (Roof + 6F + 5F): x = 18..76 (y = 6..85)
    #   Mid setback terrace + Lower 4 stories (4F..1F): x = 3..89 (y = 86..255) + projecting signs x=90..95!
    tx0, tx1 = 18, 76
    bx0, bx1 = 3, 89

    draw_right_drop_shadow(c, tx1, 10, 85, width=2)
    draw_right_drop_shadow(c, bx1, 90, 255, width=2)

    # --- 1) Upper Setback Roof Deck + Rooftop Illuminated Billboard Sign (y=2..36) ---
    draw_rooftop_deck(c, tx0, 8, tx1, 36, parapet_ramp=stone, deck_style="asphalt", coping_accent=cream[6])

    # Illuminated Rooftop Neon/Acrylic Signboard (屋上看板) on steel truss frame (x=23..56, y=2..16)
    c.vline(25, 13, 19, steel[2])
    c.vline(54, 13, 19, steel[2])
    c.hline(24, 55, 19, R["asphalt"][0])
    c.rect(23, 2, 56, 13, red[3])
    c.frame(23, 2, 56, 13, steel[4])
    c.hline(24, 55, 3, org[5])
    c.rect(25, 4, 54, 11, R["navy"][1])
    # Glowing warm pixel lettering + star icon on rooftop sign
    c.set(28, 6, yel[5]); c.hline(27, 29, 7, yel[5]); c.set(28, 8, org[4])
    for sx in range(32, 52, 4):
        c.hline(sx, sx + 2, 6, cw[5])
        c.hline(sx, sx + 1, 9, yel[4])
    # Compact rooftop AC condenser beside sign
    draw_ac_condenser(c, 60, 17, w=12, h=8)

    # --- 2) Upper Narrow Setback Stories: 6F (y=37..61) & 5F (y=62..85) ---
    fill_tiled_wall(c, tx0, 37, tx1, 85, cream, tile_w=5, tile_h=4, right_shade_w=5, pilaster_w=3)
    draw_floor_cornice(c, tx0, tx1, 60, stone, protrude=1)

    # 6F: Warm arched/paired studio loft window + flower box (matching panel 4's top window!)
    draw_recessed_window(c, 36, 41, 22, 16, wall_ramp=cream, frame_ramp=dw, panes=2, blind_rows=2, lit_mode="warm")
    # 5F: Dark-spandrel architect studio ribbon window band (matching panel 4!)
    c.rect(tx0 + 3, 65, tx1 - 4, 82, kuro[1])
    draw_recessed_window(c, 26, 66, 19, 15, wall_ramp=kuro, frame_ramp=steel, panes=2, blind_rows=2, lit_mode="office_cool", sill=False)
    draw_recessed_window(c, 49, 66, 19, 15, wall_ramp=kuro, frame_ramp=steel, panes=2, blind_rows=1, lit_mode="warm", sill=False)

    # --- 3) Mid-Level Setback Terrace Deck with Railings & Greenery (y=86..107, x=3..92) ---
    # 3/4 Tiled Terrace Deck stepping outward on left, front, and right!
    draw_rooftop_deck(c, bx0, 86, bx1, 107, parapet_ramp=stone, deck_style="green_urethane", coping_accent=cream[6])
    # Overlap the narrow upper tower's base onto the terrace deck (y=86..95, x=tx0..tx1) so it sits IN the terrace!
    fill_tiled_wall(c, tx0, 84, tx1, 95, cream, tile_w=5, tile_h=4, right_shade_w=5, pilaster_w=3)
    c.hline(tx0, tx1, 95, stone[1])  # tower base contact line on terrace floor
    # Cast shadow of narrow tower onto right terrace wing
    for sy in range(88, 97):
        c.hline(tx1 + 1, min(bx1 - 3, tx1 + 6), sy, R["midori"][0])

    # Terrace French door on 5F/terrace base + potted terrace shrubs + black metal safety railing!
    c.rect(43, 84, 51, 95, dw[1])
    c.rect(44, 85, 50, 94, yel[4])
    c.vline(47, 85, 94, dw[2])
    # Potted plants on left & right terrace wings
    for px in (9, 20, 68, 80):
        c.rect(px, 97, px + 4, 100, fol[4])
        c.set(px + 1, 96, fol[5])
        c.hline(px, px + 4, 101, R["brick"][4])
    # Tubular black iron safety railing along the entire front terrace parapet (y=99..104)
    c.hline(bx0 + 2, bx1 - 2, 99, kuro[1])
    for rx in range(bx0 + 3, bx1 - 2, 4):
        c.vline(rx, 100, 104, kuro[1])

    # --- 4) Full-Width Stories 4F, 3F, 2F (y=108..206) with Alternating Windows, Pipes & Side Signs ---
    fill_tiled_wall(c, bx0, 108, bx1, 206, cream, tile_w=6, tile_h=4, right_shade_w=6, pilaster_w=4)
    draw_downpipe(c, bx0 + 5, 108, 206, steel)  # exterior vertical utility pipe on left!

    draw_floor_cornice(c, bx0, bx1, 138, stone, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 171, stone, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 205, stone, protrude=1)

    # 4F (y=111..136): Dark spandrel 3-bay gallery windows (echoing panel 4!)
    c.rect(12, 113, 80, 133, kuro[1])
    draw_recessed_window(c, 15, 114, 18, 18, wall_ramp=kuro, frame_ramp=steel, panes=2, blind_rows=2, lit_mode="warm", sill=False)
    draw_recessed_window(c, 37, 114, 18, 18, wall_ramp=kuro, frame_ramp=steel, panes=2, blind_rows=3, lit_mode="office_cool", sill=False)
    draw_recessed_window(c, 59, 114, 18, 18, wall_ramp=kuro, frame_ramp=steel, panes=2, blind_rows=2, lit_mode="warm", sill=False)
    c.hline(11, 81, 134, cream[6])

    # 3F (y=142..169): Boutique Atelier Windows with wooden flower-box balcony & AC box!
    draw_recessed_window(c, 16, 144, 26, 19, wall_ramp=cream, frame_ramp=dw, panes=2, blind_rows=2, lit_mode="warm")
    draw_recessed_window(c, 48, 144, 22, 19, wall_ramp=cream, frame_ramp=dw, panes=2, blind_rows=1, lit_mode="curtain")
    # Lush flower box under 3F left window (matching panel 4!)
    c.rect(20, 161, 38, 165, wood[3])
    c.frame(20, 161, 38, 165, dw[1])
    for fx in range(21, 38, 2):
        c.set(fx, 159, fol[5] if fx % 4 == 1 else red[4])
        c.set(fx, 160, fol[3])
    draw_ac_condenser(c, 72, 155, w=10, h=7, cast_on_wall=True)

    # 2F (y=175..203): Warm Cafe / Salon Windows with glowing pendant lamps & curtains
    draw_recessed_window(c, 16, 177, 26, 20, wall_ramp=cream, frame_ramp=dw, panes=2, blind_rows=2, lit_mode="warm")
    draw_recessed_window(c, 48, 177, 28, 20, wall_ramp=cream, frame_ramp=dw, panes=3, blind_rows=2, lit_mode="warm")

    # Stacked colorful tenant sleeve signs projecting off right wall edge (4F, 3F, 2F)!
    draw_projecting_sign(c, 90, 113, 6, 22, bg_ramp=blue, fg_col=cw[5], mount_side="left")
    draw_projecting_sign(c, 90, 143, 6, 24, bg_ramp=grn, fg_col=cw[5], accent_col=yel[5], mount_side="left")
    draw_projecting_sign(c, 90, 175, 6, 26, bg_ramp=red, fg_col=cw[5], accent_col=yel[5], mount_side="left")

    # --- 5) 1F Warm Glowing Retail / Bakery / Zakka Shopfront (y=208..255) ---
    # Door access tiles: (2,16), (3,16) -> CENTERED x = 32..63!
    # Warm timber-and-brick retail shopfront façade
    c.rect(bx0, 208, bx1, 255, wood[3])
    c.vline(bx0, 208, 255, dw[0])
    c.vline(bx1, 208, 255, dw[0])

    # Warm wooden shop signboard fascia (y=208..215) + Yellow-and-Cream Striped Awning (y=216..226)
    c.rect(5, 208, 87, 215, dw[1])
    c.frame(5, 208, 87, 215, cedar[4])
    for sx in range(18, 76, 5):
        c.hline(sx, sx + 2, 211, yel[5])
        c.hline(sx, sx + 1, 213, cream[5])
    draw_striped_awning(c, 2, 216, 90, 226, main_ramp=yel, alt_ramp=cream, stripe_w=6)

    # Warm cedar/mahogany timber pilasters & dado kickplates
    for px in (4, 32, 62, 86):
        c.rect(px, 227, px + 2, 254, wood[2])
        c.vline(px, 227, 254, cedar[4])

    # Left Display Window (cols 0..1: x=7..31, y=228..246) + wooden wainscoting + potted plant!
    c.rect(7, 228, 31, 246, dw[0])
    c.frame(7, 228, 31, 246, cedar[5])
    for y in range(229, 246):
        for x in range(8, 31):
            c.set(x, y, yel[5] if y <= 231 else (cream[5] if y < 241 else fw[4]))
    # Warm pastry / craft display tiers inside left window
    c.hline(9, 29, 238, wood[3])
    c.hline(9, 29, 243, wood[3])
    for gx in range(10, 29, 4):
        c.rect(gx, 235, gx + 2, 237, org[4] if gx % 8 == 2 else red[4])
        c.rect(gx, 240, gx + 2, 242, cedar[5] if gx % 8 == 2 else yel[4])
    # Wainscoting dado + potted shrub on far left
    c.rect(7, 247, 31, 254, wood[2])
    for wx in range(8, 31, 3):
        c.vline(wx, 248, 253, cedar[3])
    c.rect(9, 244, 14, 249, fol[4])
    c.hline(10, 13, 243, fol[5])
    c.rect(10, 250, 13, 254, R["brick"][4])

    # CENTERED DOUBLE WOODEN-FRAMED SHOP DOOR at cols 2..3 (x=34..61, y=227..255)!
    c.rect(34, 227, 61, 254, dw[1])
    c.frame(34, 227, 61, 254, cedar[5])
    # Warm transom window above double doors
    c.rect(36, 228, 59, 232, yel[4])
    c.vline(47, 228, 232, dw[1])
    # Left & Right wooden shop doors (x=36..47 and x=48..59)
    for dx0, dx1 in [(36, 47), (48, 59)]:
        c.rect(dx0, 234, dx1, 253, wood[4])
        c.frame(dx0, 234, dx1, 253, dw[1])
        # Glazed upper panel glowing warmly inside
        c.rect(dx0 + 2, 236, dx1 - 2, 246, yel[4])
        for gy in range(237, 246):
            for gx in range(dx0 + 2, dx1 - 1):
                c.set(gx, gy, yel[5] if gy < 240 else org[4])
        # Lower carved wood kick panel
        c.rect(dx0 + 2, 248, dx1 - 2, 252, cedar[4])
    # Decorative welcome wreath on center of shop door (matching panel 4!) + brass handles
    c.frame(45, 238, 50, 243, fol[4])
    c.set(47, 238, red[4]); c.set(48, 238, red[4])
    c.set(46, 245, yel[5]); c.set(49, 245, yel[5])
    # Warm stone/tile entrance step at y=253..255 right above (2,16),(3,16)!
    c.hline(33, 62, 253, cream[5])
    c.hline(33, 62, 254, stone[3])
    c.hline(33, 62, 255, pav[1])

    # Right Display Window (cols 4..5: x=64..85, y=228..246) + A-frame menu chalkboard!
    c.rect(64, 228, 85, 246, dw[0])
    c.frame(64, 228, 85, 246, cedar[5])
    for y in range(229, 246):
        for x in range(65, 85):
            c.set(x, y, yel[5] if y <= 231 else (cream[5] if y < 241 else fw[4]))
    # Hanging brass pendant lamps + display goods in right window
    for lx in (69, 75, 81):
        c.vline(lx, 229, 232, dw[2])
        c.hline(lx - 1, lx + 1, 233, org[5])
    c.hline(66, 83, 241, wood[3])
    for gx in range(67, 82, 5):
        c.rect(gx, 238, gx + 2, 240, blue[4] if gx % 2 == 0 else grn[4])
    c.rect(64, 247, 85, 254, wood[2])
    for wx in range(65, 85, 3):
        c.vline(wx, 248, 253, cedar[3])
    # Wooden A-frame chalkboard sign in front of right window (x=76..83, y=245..254)
    c.rect(76, 245, 83, 254, cedar[5])
    c.rect(77, 246, 82, 252, kuro[1])
    c.hline(78, 81, 248, cw[5])
    c.hline(78, 80, 250, yel[4])

    # Ground line left & right of center door
    c.hline(bx0, 32, 255, pav[1])
    c.hline(63, bx1, 255, pav[1])

    return c.save("jp-ogv2-recipe-setback-shop.png")


# =============================================================================
# 5. jp-ogv2-recipe-shutter-office.png (80x208, 5x13)
#    5-story compact Tokyo concrete-and-tile commercial office tower
#    Door access tiles: (0,13), (1,13) -> LEFT SIDE x = 0..31!
# =============================================================================
def gen_shutter_office() -> Path:
    c = Canvas(80, 208)
    conc, stone, ibu, pav, cw = R["concrete"], R["stone"], R["ibushi"], R["pavement"], R["coolwhite"]
    steel, kuro, glass = R["steel"], R["kuro"], R["glass"]
    blue, tile, red, org, yel, brk = R["blue"], R["tile"], R["red"], R["orange"], R["yellow"], R["brick"]

    bx0, bx1 = 2, 76
    draw_right_drop_shadow(c, bx1, 10, 207, width=2)

    # --- 1) 3/4 Rooftop Parapet, Hatch Penthouse & Twin AC Units (y=4..45, 21% height) ---
    draw_rooftop_deck(c, bx0, 5, bx1, 45, parapet_ramp=conc, deck_style="asphalt", coping_accent=conc[6])

    draw_penthouse(c, 7, 2, 22, 23, wall_ramp=conc, roof_ramp=steel, door_side="right")
    draw_ac_condenser(c, 44, 11, w=13, h=8)
    draw_ac_condenser(c, 59, 11, w=12, h=8)
    # Galvanized ventilation duct across right deck
    c.rect(40, 26, 68, 30, steel[4])
    c.hline(40, 68, 26, steel[6] if len(steel) > 6 else steel[5])
    c.hline(40, 68, 30, steel[1])
    c.hline(41, 69, 31, R["asphalt"][0])

    # --- 2) Upper 4 Concrete-and-Tile Commercial Office Stories (5F..2F, y=46..166) ---
    fill_tiled_wall(c, bx0, 46, bx1, 166, conc, tile_w=7, tile_h=4, right_shade_w=6, pilaster_w=4)

    # Deep vertical architectural expansion joints + exterior steel downpipe down right pier!
    c.vline(bx0 + 4, 46, 166, conc[2])
    c.vline(bx1 - 6, 46, 166, conc[1])
    draw_downpipe(c, bx1 - 3, 46, 166, steel)

    # Floor slab cornices: 5F (46..74), 4F (77..105), 3F (108..136), 2F (139..166)
    draw_floor_cornice(c, bx0, bx1, 74, conc, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 105, conc, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 136, conc, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 166, ibu, protrude=1)

    # 5F (y=49..72): Dark Charcoal Spandrel Executive Ribbon Windows (matching panel 5!)
    c.rect(8, 50, 68, 70, kuro[1])
    draw_recessed_window(c, 11, 51, 24, 18, wall_ramp=kuro, frame_ramp=steel, panes=2, blind_rows=3, lit_mode="warm", sill=False)
    draw_recessed_window(c, 40, 51, 25, 18, wall_ramp=kuro, frame_ramp=steel, panes=2, blind_rows=2, lit_mode="office_cool", sill=False)
    c.hline(8, 69, 71, conc[6])

    # 4F (y=79..103): Deeply Recessed Left Window + Illuminated Cream/Yellow Office Signboard on Right!
    draw_recessed_window(c, 11, 81, 22, 19, wall_ramp=conc, frame_ramp=kuro, panes=2, blind_rows=2, lit_mode="warm")
    # Illuminated tenant signboard on 4F right (x=37..67, y=83..96, matching panel 5!)
    c.rect(37, 83, 67, 96, R["cream"][6])
    c.frame(37, 83, 67, 96, steel[2])
    c.hline(38, 66, 84, yel[5])
    c.hline(38, 68, 97, conc[1])  # drop shadow
    for tx in range(40, 64, 4):
        c.hline(tx, tx + 2, 88, kuro[1])
        c.hline(tx, tx + 1, 91, org[3])

    # 3F (y=108..135): Iconic Terracotta-Red Directional Commercial Signboard with Arrow + Windows!
    # (Directly honoring & upgrading panel 5's signature arrow billboard!)
    draw_recessed_window(c, 11, 109, 24, 12, wall_ramp=conc, frame_ramp=kuro, panes=2, blind_rows=1, lit_mode="office_cool", sill=False)
    draw_recessed_window(c, 41, 109, 24, 12, wall_ramp=conc, frame_ramp=kuro, panes=2, blind_rows=1, lit_mode="office_cool", sill=False)
    # Raised 3D Terracotta/Red Billboard with crisp white arrow pointing right (x=9..67, y=120..133)
    c.rect(9, 120, 67, 133, red[3])
    c.frame(9, 120, 67, 133, brk[1])
    c.hline(10, 66, 121, org[4])
    c.hline(10, 68, 134, conc[0])  # crisp drop shadow
    # Pixel text + bold directional arrow (y=124..130)
    for tx in range(13, 47, 4):
        c.hline(tx, tx + 2, 125, cw[5])
        c.hline(tx, tx + 2, 128, yel[5])
    # Crisp arrow shaft + arrowhead at x=49..63
    c.hline(49, 60, 126, yel[5])
    c.hline(49, 61, 127, cw[5])
    c.hline(49, 60, 128, yel[5])
    c.vline(59, 123, 131, cw[5])
    c.vline(60, 124, 130, cw[5])
    c.vline(61, 125, 129, yel[5])
    c.vline(62, 126, 128, yel[5])
    c.set(63, 127, cw[5])

    # 2F (y=139..165): Deeply Recessed Paired Dark-Mullion Windows + Wall AC Condenser
    draw_recessed_window(c, 11, 142, 22, 19, wall_ramp=conc, frame_ramp=kuro, panes=2, blind_rows=2, lit_mode="warm")
    draw_recessed_window(c, 37, 142, 20, 19, wall_ramp=conc, frame_ramp=kuro, panes=2, blind_rows=3, lit_mode="warm")
    draw_ac_condenser(c, 59, 152, w=10, h=7, cast_on_wall=True)

    # --- 3) 1F Sky-Blue Striped Awning, Left Office Entry & Right Steel Shutter (y=168..207) ---
    # Door access tiles: (0,13), (1,13) -> LEFT SIDE x = 0..31!
    c.rect(bx0, 168, bx1, 207, ibu[3])
    c.vline(bx0, 168, 207, ibu[1])
    c.vline(bx1, 168, 207, ibu[0])

    # Sky-Blue & Cool-White Striped Commercial Awning across 1F (x=1..77, y=168..178)
    draw_striped_awning(c, 1, 168, 77, 178, main_ramp=tile, alt_ramp=cw, stripe_w=5)

    # LEFT OFFICE ENTRY at cols 0..1 (x=3..31, y=179..207)!
    draw_office_lobby_door(c, 3, 179, 31, 207, style="steel")

    # RIGHT CORRUGATED STEEL ROLL-UP SHUTTER at cols 2..4 (x=32..74, y=179..206)!
    draw_corrugated_shutter(c, 32, 179, 74, 206, hood=True)
    c.hline(32, bx1, 207, pav[1])

    return c.save("jp-ogv2-recipe-shutter-office.png")


# =============================================================================
# 6. jp-ogv2-recipe-wide-konbini.png (128x208, 8x13)
#    Wide 8-tile Japanese apartment-over-konbini building
#    Door access tiles: (5,13), (6,13) -> x = 80..111!
# =============================================================================
def gen_wide_konbini() -> Path:
    c = Canvas(128, 208)
    cream, kinari, stone, conc, pav = R["cream"], R["kinari"], R["stone"], R["concrete"], R["pavement"]
    tile, kawara, steel, kuro, glass, cw = R["tile"], R["kawara"], R["steel"], R["kuro"], R["glass"], R["coolwhite"]
    org, grn, red, blue, yel, fol = R["orange"], R["green"], R["red"], R["blue"], R["yellow"], R["foliage"]

    bx0, bx1 = 3, 124
    draw_right_drop_shadow(c, bx1, 12, 207, width=2)

    # --- 1) 3/4 Rooftop Deck, Blue-Slate Mansard Penthouse, Railings & HVAC (y=2..48, 23% height) ---
    draw_rooftop_deck(c, bx0, 9, bx1, 48, parapet_ramp=conc, deck_style="asphalt", coping_accent=cream[6])

    # Wide Blue-Slate Pitched Rooftop Penthouse / Solar Canopy (x=10..100, y=2..24, honoring panel 6!)
    # Cast shadow on asphalt deck behind/right/below penthouse
    for sy in range(12, 27):
        c.hline(12, 104, sy, R["asphalt"][0])
    # Pitched blue-slate standing-seam metal roof (y=2..15)
    c.rect(10, 2, 100, 15, tile[3])
    c.frame(10, 2, 100, 15, kawara[0])
    c.hline(11, 99, 3, tile[6])  # ridge cap highlight
    for y in range(4, 15):
        for x in range(11, 100):
            is_seam = ((x - 11) % 6 == 0)
            if y == 14:
                col = tile[5]
            elif is_seam:
                col = kawara[1]
            else:
                col = tile[4] if (x < 65 and y < 10) else tile[3]
            c.set(x, y, col)
    # Penthouse front wall (y=16..24) with louver vents, stairwell door & solar inverter box
    c.rect(12, 16, 98, 24, conc[4])
    c.hline(12, 98, 16, kawara[0])
    c.vline(12, 16, 24, conc[2])
    c.vline(98, 16, 24, conc[1])
    c.rect(20, 17, 25, 24, steel[3])  # penthouse service door
    c.set(24, 20, yel[4])
    for lx in (34, 52, 70, 84):
        c.rect(lx, 18, lx + 7, 22, kuro[1])
        c.hline(lx + 1, lx + 6, 19, steel[4])
        c.hline(lx + 1, lx + 6, 21, steel[3])

    # Rooftop maintenance walkway + angled solar/equipment array + Twin AC Condensers (y=28..42)
    draw_ac_condenser(c, 82, 29, w=14, h=9)
    draw_ac_condenser(c, 100, 29, w=14, h=9)
    # 2 Rooftop angled solar collector / skylight modules on left-center deck (x=14..40, x=46..72, y=30..39)
    for sx0 in (14, 46):
        c.rect(sx0, 30, sx0 + 24, 38, kuro[1])
        c.frame(sx0, 30, sx0 + 24, 38, steel[4])
        c.hline(sx0 + 1, sx0 + 25, 39, R["asphalt"][0])
        for px in range(sx0 + 1, sx0 + 24):
            if (px - sx0) % 6 == 0:
                c.vline(px, 31, 37, steel[3])
            else:
                c.vline(px, 31, 33, glass[3])
                c.vline(px, 34, 37, R["navy"][2])

    # --- 2) 3 Residential Apartment Balcony Floors (4F, 3F, 2F: y=49..166) ---
    fill_tiled_wall(c, bx0, 49, bx1, 166, cream, tile_w=6, tile_h=4, right_shade_w=6, pilaster_w=4)
    draw_downpipe(c, bx1 - 3, 49, 166, steel)

    # Structural bay partition walls dividing the 3 apartment units per floor (x=43, x=82)
    for px in (43, 82):
        c.vline(px, 49, 166, stone[4])
        c.vline(px + 1, 49, 166, stone[1])

    draw_floor_cornice(c, bx0, bx1, 86, stone, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 125, stone, protrude=1)
    draw_floor_cornice(c, bx0, bx1, 165, stone, protrude=1)

    # 4F (y=50..85): Glazed Sunroom / Continuous Frosted-Glass Apartment Balcony Floor (honoring panel 6!)
    # Recessed dark apartment interior behind balcony (y=52..73)
    for ux0, uw, lmode in [(9, 31, "curtain"), (47, 32, "warm"), (86, 30, "office_cool")]:
        draw_recessed_window(c, ux0, 52, uw, 22, wall_ramp=cream, frame_ramp=kuro, panes=3, blind_rows=2, lit_mode=lmode, sill=False)

    # Hanging laundry on 4F center apartment balcony pole (x=50..66, y=58..66)!
    c.hline(49, 74, 57, steel[4])  # laundry pole (物干し竿)
    # Crisp white T-shirt, pink towel, blue shirt hanging in sunlight
    c.rect(52, 58, 56, 64, cw[5]); c.hline(51, 57, 58, cw[5])  # white shirt with sleeves
    c.rect(59, 58, 62, 65, R["pink"][4]); c.hline(59, 62, 64, cw[5])  # striped pink towel
    c.rect(65, 58, 69, 63, blue[4]); c.hline(64, 70, 58, blue[4])  # blue shirt

    # Continuous translucent blue-gray tempered glass balcony balustrade across 4F (y=72..84)
    c.hline(7, 118, 72, steel[5])  # top aluminum handrail
    for y in range(73, 84):
        for x in range(7, 119):
            if (x - 7) % 14 == 0 or x == 118:
                c.set(x, y, steel[2])  # vertical stanchion post
            else:
                c.set(x, y, glass[4] if (x + y) % 5 == 0 else tile[4])
    c.hline(7, 118, 84, stone[2])

    # 3F (y=89..124): Recessed Dark Balcony Loggia with Sliding Patio Doors, Laundry & AC Units!
    c.rect(8, 91, 117, 122, kuro[1])
    for ux0, uw, lmode in [(11, 28, "warm"), (48, 30, "curtain"), (87, 26, "warm")]:
        draw_recessed_window(c, ux0, 92, uw, 21, wall_ramp=kuro, frame_ramp=steel, panes=2, blind_rows=2, lit_mode=lmode, sill=False)
    # Laundry pole & towels on 3F left balcony + potted plants + AC box on right!
    c.hline(12, 36, 98, steel[4])
    c.rect(15, 99, 18, 105, yel[5])
    c.rect(21, 99, 25, 104, cw[5])
    draw_ac_condenser(c, 103, 105, w=10, h=7, cast_on_wall=True)
    # 3F Balcony metal slat railing (y=113..123)
    c.hline(8, 117, 113, steel[5])
    for y in range(114, 123):
        for x in range(8, 118):
            if (x - 8) % 3 == 0:
                c.set(x, y, steel[3] if x < 100 else steel[2])
            elif y == 122:
                c.set(x, y, stone[4])
    for gx in (52, 62, 91):
        c.rect(gx, 110, gx + 3, 112, fol[4])
        c.set(gx + 1, 109, fol[5])

    # 2F (y=128..164): Tenant Clinic Signboard on Left + Warm Apartment/Office Windows!
    # Left 2F illuminated medical/tutoring signboard (honoring panel 6!)
    c.rect(10, 134, 38, 148, cw[5])
    c.frame(10, 134, 38, 148, blue[2])
    c.hline(11, 37, 135, grn[4])
    c.hline(11, 38, 149, cream[1])
    # Green cross icon + pixel text
    c.vline(15, 138, 144, grn[4]); c.hline(13, 17, 141, grn[4])
    for tx in range(20, 35, 4):
        c.hline(tx, tx + 2, 139, blue[2])
        c.hline(tx, tx + 1, 143, kuro[2])
    draw_recessed_window(c, 48, 132, 30, 22, wall_ramp=cream, frame_ramp=R["darkwood"], panes=3, blind_rows=2, lit_mode="warm")
    draw_recessed_window(c, 87, 132, 27, 22, wall_ramp=cream, frame_ramp=R["darkwood"], panes=2, blind_rows=2, lit_mode="curtain")
    draw_projecting_sign(c, 0, 92, 5, 38, bg_ramp=grn, fg_col=cw[5], accent_col=org[4], mount_side="right")

    # --- 3) 1F Wide Glowing Convenience Store Facade (y=167..207) ---
    # Door access tiles: (5,13), (6,13) -> x = 80..111!
    # Overhanging 3/4 Konbini Canopy + Iconic Tri-Color Fascia Stripe (x=2..125, y=167..180)
    c.hline(2, 125, 167, steel[1])
    c.hline(2, 125, 168, cw[5])
    c.hline(2, 125, 169, cw[3])
    c.rect(2, 170, 125, 178, cw[5])
    c.frame(2, 170, 125, 178, kuro[1])
    # Signature Tri-Color Konbini Fascia Stripes: Orange + Green + Red on crisp white illuminated sign!
    c.hline(3, 124, 171, org[4])
    c.hline(3, 124, 172, org[5])
    c.hline(3, 124, 173, cw[5])
    c.hline(3, 124, 174, grn[4])
    c.hline(3, 124, 175, grn[3])
    c.hline(3, 124, 176, cw[5])
    c.hline(3, 124, 177, red[4])
    # Center-left illuminated Konbini Brand Emblem Plate on fascia (x=14..32, y=171..177)
    c.rect(14, 171, 32, 177, cw[5])
    c.frame(14, 171, 32, 177, grn[3])
    c.hline(17, 29, 173, org[4])
    c.hline(19, 27, 175, red[4])
    # Under-canopy shadow + recessed warm LED downlights (y=179..180)
    c.hline(3, 124, 179, kuro[0])
    c.hline(3, 124, 180, kuro[1])
    for lx in range(10, 120, 14):
        c.hline(lx, lx + 2, 179, yel[5])

    # 1F Konbini Wall & Tiled Base (y=181..207)
    c.rect(bx0, 181, bx1, 207, cream[4])
    c.vline(bx0, 181, 207, kuro[1])
    c.vline(bx1, 181, 207, stone[0])

    # Left 5 tiles (cols 0..4: x=6..79): Wide Bright Glass Windows Showing Interior Shelves!
    draw_konbini_window_bay(c, 6, 181, 41, 199)
    draw_konbini_window_bay(c, 43, 181, 79, 199)
    # Clean cream/brick-tile konbini kickplate below windows (y=200..205) + 4 exterior bollard/trash details
    c.rect(5, 200, 79, 205, cream[3])
    c.hline(5, 79, 200, cw[5])
    for tx in range(6, 79, 5):
        c.vline(tx, 201, 205, stone[3])
    # Exterior recycle bins & promotional stand flags along wide konbini front (echoing panel 6!)
    for rx, rcol in [(14, blue[3]), (28, grn[3]), (50, org[4]), (64, red[3])]:
        c.rect(rx, 198, rx + 5, 205, cw[4])
        c.frame(rx, 198, rx + 5, 205, steel[2])
        c.hline(rx + 1, rx + 4, 199, rcol)
        c.hline(rx + 1, rx + 4, 200, rcol)

    # WIDE AUTOMATIC SLIDING DOOR AT COLS 5..6 (x = 80..111)!
    draw_konbini_auto_door(c, 80, 181, 111, 207)

    # Right 1 tile (col 7: x=112..123): Narrow Right Display Window + Konbini Pole Sign
    draw_konbini_window_bay(c, 112, 181, 122, 199)
    c.rect(112, 200, 123, 205, cream[3])
    c.hline(112, 123, 200, cw[5])

    # Ground sidewalk threshold line
    c.hline(bx0, 79, 206, pav[4])
    c.hline(bx0, 79, 207, pav[1])
    c.hline(112, bx1, 206, pav[3])
    c.hline(112, bx1, 207, pav[1])

    return c.save("jp-ogv2-recipe-wide-konbini.png")


def main() -> None:
    outputs = [
        gen_mixed_tenant(),
        gen_office_slide(),
        gen_office_shutter(),
        gen_setback_shop(),
        gen_shutter_office(),
        gen_wide_konbini(),
    ]
    for p in outputs:
        im = Image.open(p)
        print(f"Generated {p.name:36s} -> {im.size[0]}x{im.size[1]} ({im.mode})")


if __name__ == "__main__":
    main()
