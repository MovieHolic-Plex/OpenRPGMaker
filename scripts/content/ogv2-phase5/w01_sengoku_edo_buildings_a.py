#!/usr/bin/env python3
"""OGv2 Phase 5 Worker P5-01 — Sengoku / Edo Historical Buildings & Drum Bridge (Pure 1-Pass).

Generates 6 authentic 3/4 top-down Edo/Sengoku architectural sprites strictly locked to
`harness/object-gen-v2/palettes/fable-city.json`:
  1. se-ogv2-bld-kabuki-za.png          (112x112, 7x7) — Edo 芝居小屋 Kabuki theater (yagura, lanterns, nobori, dx=3 noren)
  2. se-ogv2-bld-bugyosho.png           (112x96,  7x6) — Edo 奉行所 Magistrate compound (karahafu, shikkui/namako-kabe, dx=3 gate)
  3. se-ogv2-bld-watchtower-hikeshi.png (48x112,  3x7) — Edo 火の見櫓 wooden fire-watch tower (4-post lattice, ladder, bell)
  4. se-ogv2-bld-ryotei-river.png       (96x96,   6x6) — 2-story Edo 料亭 banquet house (2F glowing shoji, 1F senbon-goshi, dx=2..3)
  5. se-ogv2-bld-kusuri-tonya.png       (80x96,   5x6) — Edo 薬種問屋 apothecary machiya (udatsu wing, gourd sign, drawers, dx=2)
  6. se-ogv2-bld-arched-drum-bridge.png (96x48,   6x3) — Edo 太鼓橋 vermilion & hinoki arched drum bridge (left-to-right, giboshi)
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "historical-ogv2-phase5" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and palette lock."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        self.rect(x0, y0, x1, y1, TRANSPARENT)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: int, cy: int, r: int, c: Color) -> None:
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.buf for c in row]
        im.putdata(flat)
        return im


# ==============================================================================
# Shared Edo Architectural Helpers
# ==============================================================================
def draw_kawara_roof_3q(
    c: Canvas,
    *,
    x_ridge0: int,
    x_ridge1: int,
    x_eave0: int,
    x_eave1: int,
    y_ridge: int,
    y_eave: int,
    ramp_name: str = "kawara",
    ridge_h: int = 5,
    irimoya_gable: bool = True,
) -> None:
    """Draw an authentic 3/4 sloped Edo kawara/ibushi tiled roof with omune ridge & eaves."""
    kuro = R["kuro"]
    ib = R["ibushi"]
    wh = R["white"]
    dw = R["darkwood"]
    ced = R["cedar"]
    tiles = R[ramp_name]

    y_slope0 = y_ridge + ridge_h
    span_y = max(1, y_eave - y_slope0)
    cx_mid = (x_eave0 + x_eave1) // 2

    # 1. Sloped 3/4 tile plane (visible top surface!)
    for y in range(y_slope0, y_eave + 1):
        t = (y - y_slope0) / span_y
        # Slight upward curve at Japanese eaves (terimune)
        flare = t ** 1.08
        lx = int(round(x_ridge0 - (x_ridge0 - x_eave0) * flare))
        rx = int(round(x_ridge1 + (x_eave1 - x_ridge1) * flare))
        c.px(lx, y, kuro[0])
        c.px(rx, y, kuro[0])
        if rx - lx >= 3:
            c.px(lx + 1, y, tiles[5])
            c.px(rx - 1, y, tiles[2])
        for x in range(lx + 2, rx - 1):
            rib = (x - cx_mid) % 4 == 0
            rib_side = (x - cx_mid) % 4 == 1
            course = (y - y_slope0) % 5 == 4
            lit = 1 if x < cx_mid - 2 else 0
            if course:
                col = tiles[1] if y < y_slope0 + span_y // 2 else tiles[2]
            elif rib:
                col = tiles[4 + lit] if y > y_slope0 + 3 else tiles[3 + lit]
            elif rib_side:
                col = tiles[3 + lit]
            else:
                col = tiles[2 + lit] if (x + y) % 7 != 0 else tiles[1 + lit]
            c.px(x, y, col)

    # 2. Optional Irimoya side gable recesses & diagonal hip ridges (sumimune)
    if irimoya_gable and (x_ridge0 - x_eave0) >= 8:
        gable_h = min(10, span_y // 2)
        for dy in range(1, gable_h + 1):
            half = max(1, dy // 2 + 1)
            gy = y_slope0 + dy
            # Left gable triangle (shikkui + dark lattice) & hip ridge
            for gx in range(x_ridge0 - half + 1, x_ridge0 + half):
                c.px(gx, gy, wh[5] if (gx + gy) % 2 == 0 else ced[3])
            c.px(x_ridge0 - half, gy, kuro[0])
            c.px(x_ridge0 + half, gy, tiles[5])
            # Right gable triangle
            for gx in range(x_ridge1 - half + 1, x_ridge1 + half):
                c.px(gx, gy, wh[4] if (gx + gy) % 2 == 0 else dw[2])
            c.px(x_ridge1 - half, gy, tiles[3])
            c.px(x_ridge1 + half, gy, kuro[0])

        # Diagonal hip ridges (sumimune) flaring to eave corners
        c.line(x_ridge0, y_slope0 + gable_h, x_eave0 + 1, y_eave - 1, kuro[1])
        c.line(x_ridge0 + 1, y_slope0 + gable_h, x_eave0 + 2, y_eave - 1, ib[5])
        c.line(x_ridge1, y_slope0 + gable_h, x_eave1 - 1, y_eave - 1, kuro[1])
        c.line(x_ridge1 - 1, y_slope0 + gable_h, x_eave1 - 2, y_eave - 1, ib[4])

    # 3. Main horizontal ridge (Omune) + Onigawara demon-tile end finials
    c.rect(x_ridge0, y_ridge, x_ridge1, y_slope0 - 1, kuro[1])
    c.hline(x_ridge0, x_ridge1, y_ridge, kuro[0])
    if ridge_h >= 4:
        c.hline(x_ridge0 + 1, x_ridge1 - 1, y_ridge + 1, ib[6])
        for x in range(x_ridge0 + 2, x_ridge1 - 1, 2):
            c.px(x, y_ridge + 2, ib[4])
        c.hline(x_ridge0 + 1, x_ridge1 - 1, y_slope0 - 2, ib[5])
    c.hline(x_ridge0, x_ridge1, y_slope0 - 1, kuro[0])

    # Onigawara end finials rising 2px at ridge ends
    for ox in (x_ridge0 - 1, x_ridge1 - 1):
        c.rect(ox, y_ridge - 2, ox + 2, y_slope0 - 1, kuro[0])
        c.px(ox + 1, y_ridge - 2, ib[5])
        c.px(ox + 1, y_ridge - 1, tiles[5])
        c.px(ox + 1, y_ridge + 1, ib[6])

    # 4. Horizontal Japanese eave lip (nokisaki) + white rafter tail dots (tarukibana)
    c.hline(x_eave0, x_eave1, y_eave, kuro[1])
    for x in range(x_eave0 + 2, x_eave1 - 1, 4):
        c.px(x, y_eave, ib[5])  # Nokimarugawara round eave-end tile dots
    c.hline(x_eave0 + 1, x_eave1 - 1, y_eave + 1, dw[1])
    for x in range(x_eave0 + 3, x_eave1 - 2, 3):
        c.px(x, y_eave + 1, wh[5])  # White-painted rafter ends
    c.hline(x_eave0 + 2, x_eave1 - 2, y_eave + 2, kuro[0])


def draw_pent_roof_3q(
    c: Canvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    ramp_name: str = "kawara",
) -> None:
    """Draw a 3/4 sloped lower awning/pent roof (hisashi) projecting forward."""
    kuro = R["kuro"]
    ib = R["ibushi"]
    dw = R["darkwood"]
    wh = R["white"]
    tiles = R[ramp_name]
    span = max(1, y1 - y0)
    cx = (x0 + x1) // 2

    c.hline(x0 + 2, x1 - 2, y0, kuro[0])
    for y in range(y0 + 1, y1):
        t = (y - y0) / span
        ins = int(round((1.0 - t) * 3))
        lx, rx = x0 + ins, x1 - ins
        c.px(lx, y, kuro[0])
        c.px(rx, y, kuro[0])
        for x in range(lx + 1, rx):
            rib = (x - cx) % 4 == 0
            lit = 1 if x < cx else 0
            col = tiles[4 + lit] if rib else (tiles[2 + lit] if (y - y0) % 3 != 0 else tiles[1 + lit])
            c.px(x, y, col)
    c.hline(x0, x1, y1, kuro[1])
    for x in range(x0 + 2, x1 - 1, 4):
        c.px(x, y1, ib[5])
    c.hline(x0 + 1, x1 - 1, y1 + 1, dw[1])
    for x in range(x0 + 3, x1 - 2, 4):
        c.px(x, y1 + 1, wh[4])
    c.hline(x0 + 2, x1 - 2, y1 + 2, kuro[0])


def draw_chochin(c: Canvas, cx: int, y_top: int, h: int = 7, accent: str = "red") -> None:
    """Draw a warm glowing oval Edo paper lantern (chochin) with zero letters."""
    kuro = R["kuro"]
    org = R["orange"]
    yel = R["yellow"]
    wh = R["white"]
    acc = R[accent]

    c.px(cx, y_top, kuro[1])
    c.hline(cx - 1, cx + 1, y_top + 1, kuro[0])
    body_h = max(3, h - 3)
    for dy in range(body_h):
        y = y_top + 2 + dy
        wide = 2 if 1 <= dy <= body_h - 2 else 1
        c.px(cx - wide - 1, y, kuro[0])
        c.px(cx + wide + 1, y, kuro[0])
        for dx in range(-wide, wide + 1):
            if dy == 0 or dy == body_h - 1:
                col = acc[3] if dx <= 0 else acc[2]
            elif dx == 0 and dy == body_h // 2:
                col = wh[6]
            elif abs(dx) <= 1:
                col = yel[5] if dy % 2 == 1 else org[5]
            else:
                col = org[4] if dx < 0 else org[3]
            c.px(cx + dx, y, col)
    c.hline(cx - 1, cx + 1, y_top + 2 + body_h, kuro[0])
    c.px(cx, y_top + 3 + body_h, acc[3])


def draw_noren(
    c: Canvas,
    x0: int,
    x1: int,
    y0: int,
    y1: int,
    *,
    panels: int = 4,
    ramp_name: str = "navy",
    crest: str = "ring",
) -> None:
    """Draw split Japanese noren curtains with geometric kamon crests (zero text)."""
    cloth = R[ramp_name]
    wh = R["white"]
    ced = R["cedar"]
    dw = R["darkwood"]

    # Top bamboo noren rod
    c.hline(x0 - 1, x1 + 1, y0, ced[5])
    total_w = x1 - x0 + 1
    pw = max(3, total_w // panels)

    for p in range(panels):
        px0 = x0 + p * pw
        px1 = x1 if p == panels - 1 else (px0 + pw - 2)
        if p < panels - 1:
            # Dark slit between curtain panels
            c.vline(px1 + 1, y0 + 1, y1, dw[0])
        for y in range(y0 + 1, y1 + 1):
            for x in range(px0, px1 + 1):
                edge = (x == px0 or x == px1 or y == y1)
                col = cloth[1] if edge else (cloth[3] if x < (px0 + px1) // 2 or y < y0 + 4 else cloth[2])
                c.px(x, y, col)
        # Geometric kamon crest centered on panel (strictly non-textual!)
        mcx = (px0 + px1) // 2
        mcy = (y0 + 1 + y1) // 2
        if crest == "ring" and px1 - px0 >= 3:
            c.px(mcx, mcy - 1, wh[6])
            c.px(mcx, mcy + 1, wh[6])
            c.px(mcx - 1, mcy, wh[6])
            c.px(mcx + 1, mcy, wh[6])
            c.px(mcx, mcy, cloth[4])
        elif crest == "diamond":
            c.px(mcx, mcy - 1, wh[6])
            c.hline(mcx - 1, mCX := mcx + 1, mcy, wh[5])
            c.px(mcx, mcy + 1, wh[6])
        elif crest == "mortar" and px1 - px0 >= 3:
            c.hline(mcx - 1, mcx + 1, mcy + 1, wh[6])
            c.hline(mcx - 1, mcx + 1, mcy, wh[5])
            c.px(mcx, mcy - 1, wh[6])


def draw_giboshi(c: Canvas, cx: int, y_base: int) -> None:
    """Draw a golden bronze giboshi (擬宝珠) onion-bud post finial sitting on y_base."""
    yel = R["yellow"]
    org = R["orange"]
    kuro = R["kuro"]

    # Base ring collar at y_base
    c.hline(cx - 1, cx + 1, y_base, yel[2])
    c.px(cx - 1, y_base, yel[4])
    # Onion bulb at y_base - 2 .. y_base - 1
    c.px(cx - 2, y_base - 1, kuro[0])
    c.px(cx - 1, y_base - 1, yel[5])
    c.px(cx, y_base - 1, yel[4])
    c.px(cx + 1, y_base - 1, org[3])
    c.px(cx + 2, y_base - 1, kuro[0])

    c.px(cx - 1, y_base - 2, yel[5])
    c.px(cx, y_base - 2, yel[4])
    c.px(cx + 1, y_base - 2, yel[2])
    # Pointed lotus tip at y_base - 3
    c.px(cx, y_base - 3, yel[5])


# ==============================================================================
# 1. se-ogv2-bld-kabuki-za.png (112x112, 7x7 tiles, dx=3)
# ==============================================================================
def build_kabuki_za() -> Canvas:
    c = Canvas(112, 112)
    kuro = R["kuro"]
    ib = R["ibushi"]
    kaw = R["kawara"]
    wh = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    flw = R["floorwood"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    nav = R["navy"]
    teal = R["teal"]
    pav = R["pavement"]
    st = R["stone"]

    # Ground shadow & front wooden/stone theater threshold (dx=3 -> x=48..63)
    c.rect(11, 99, 100, 105, pav[1])
    c.rect(13, 100, 98, 104, pav[0])
    c.rect(42, 103, 69, 109, pav[1])

    # Stone foundation plinth across theater width (x=13..98, y=96..102)
    c.rect(13, 96, 98, 102, kuro[0])
    for y in range(97, 102):
        for x in range(14, 98):
            seam = (x + (y // 2) * 5) % 10 == 0 or y == 99
            c.px(x, y, st[2] if seam else (st[4] if x < 56 else st[3]))
    c.hline(14, 97, 96, st[5])

    # --------------------------------------------------------------------------
    # 1F Timber Theater Facade & Indigo Noren Entrance at dx=3 (x=14..97, y=72..96)
    # --------------------------------------------------------------------------
    c.rect(14, 72, 97, 96, dw[0])
    c.box_outline(14, 72, 97, 96, kuro[0])

    # Left & Right 1F Ticket Booths (Fudauriba) & Cypress Koshi-kabe Wainscot
    for bx0, bx1 in ((17, 41), (70, 94)):
        # Lower hinoki vertical board wainscot (y=86..95)
        for y in range(86, 96):
            for x in range(bx0, bx1 + 1):
                c.px(x, y, wd[2] if x % 3 == 0 else (ced[3] if y < 91 else wd[3]))
        c.hline(bx0, bx1, 85, ced[5])
        # Upper ticket lattice window & counter shelf (y=75..84)
        c.rect(bx0 + 2, 75, bx1 - 2, 84, dw[1])
        c.box_outline(bx0 + 2, 75, bx1 - 2, 84, ced[4])
        for x in range(bx0 + 4, bx1 - 2, 2):
            c.vline(x, 76, 83, ced[4] if x < 56 else ced[3])
        c.hline(bx0 + 1, bx1 - 1, 84, flw[4])  # Polished ticket shelf
        # Warm interior glow behind ticket window center
        mid_bx = (bx0 + bx1) // 2
        c.rect(mid_bx - 2, 79, mid_bx + 2, 83, org[4])
        c.rect(mid_bx - 1, 80, mid_bx + 1, 82, yel[5])

    # Main Structural Hinoki Pillars across 1F
    for px in (14, 42, 67, 95):
        c.rect(px, 72, px + 2, 96, ced[4])
        c.vline(px, 72, 96, wd[1])
        c.vline(px + 1, 72, 96, ced[5])

    # Center dx=3 (x=45..66) Grand Theater Entrance (Kido) & Indigo Noren
    c.rect(45, 74, 66, 99, dw[0])
    # Warm glowing theater lobby floor & side red brocade drapes inside
    c.rect(47, 89, 64, 98, flw[2])
    c.hline(47, 64, 93, flw[3])
    c.vline(47, 85, 96, red[2])
    c.vline(64, 85, 96, red[2])
    c.rect(53, 88, 58, 93, org[3])
    # Stepped wooden entry threshold at dx=3 (x=45..66, y=99..106)
    c.rect(44, 99, 67, 106, kuro[0])
    c.rect(45, 100, 66, 102, flw[4])
    c.hline(45, 66, 100, ced[6])
    c.rect(46, 103, 65, 105, st[4])
    c.hline(46, 65, 103, st[5])

    # 4-panel Indigo Noren hanging across dx=3 entrance (x=46..65, y=76..88)
    draw_noren(c, 46, 65, 76, 88, panels=4, ramp_name="navy", crest="ring")

    # --------------------------------------------------------------------------
    # 2F Shikkui & Timber Gallery + Vivid Pictorial Kabuki E-Kanban (y=47..65)
    # --------------------------------------------------------------------------
    c.rect(15, 47, 96, 65, wh[5])
    c.box_outline(15, 47, 96, 65, kuro[0])
    for px in (15, 29, 45, 65, 81, 94):
        c.rect(px, 47, px + 1, 65, wd[2])
        c.vline(px, 47, 65, ced[4])

    # Side 2F lattice windows (x=18..27 and x=83..92, y=50..61)
    for wx0, wx1 in ((18, 27), (83, 92)):
        c.rect(wx0, 50, wx1, 61, dw[1])
        c.box_outline(wx0, 50, wx1, 61, ced[3])
        for x in range(wx0 + 2, wx1, 2):
            c.vline(x, 51, 60, ced[4])
        c.hline(wx0 + 1, wx1 - 1, 55, ced[3])

    # Three Vivid Pictorial Kabuki Scene Boards (E-Kanban — purely pictorial art, ZERO text!)
    # Left panel (x=32..43, y=49..62): Pine tree & kabuki actor silhouette
    c.rect(32, 49, 43, 62, crm[5])
    c.box_outline(32, 49, 43, 62, ced[3])
    c.disc(36, 53, 3, R["foliage"][3])
    c.disc(35, 52, 2, R["foliage"][5])
    c.rect(39, 55, 41, 60, red[3])
    c.px(40, 53, wh[6])
    c.hline(38, 41, 52, kuro[1])

    # Center panel (x=48..63, y=49..62): Dramatic samurai vs wave pictorial scene
    c.rect(48, 49, 63, 62, yel[4])
    c.box_outline(48, 49, 63, 62, ced[4])
    c.rect(49, 57, 62, 61, nav[3])  # Indigo ocean wave base
    c.hline(50, 56, 56, wh[6])      # White wave crest
    c.rect(54, 52, 57, 58, red[4])  # Heroic scarlet robe figure
    c.px(55, 51, wh[6])
    c.line(52, 51, 59, 54, ib[6])   # Gleaming blade arc

    # Right panel (x=68..79, y=49..62): Autumn maple & indigo kimono motif
    c.rect(68, 49, 79, 62, kin[4])
    c.box_outline(68, 49, 79, 62, ced[3])
    c.disc(75, 52, 2, red[4])
    c.disc(72, 54, 2, org[4])
    c.rect(71, 56, 74, 60, teal[3])
    c.px(73, 55, wh[6])

    # --------------------------------------------------------------------------
    # Lower 3/4 Kawara Pent Roof (Hisashi, x=8..103, y=64..72) + Lantern Row
    # --------------------------------------------------------------------------
    draw_pent_roof_3q(c, 8, 103, 64, 71, ramp_name="kawara")

    # Row of 9 Warm Paper Lanterns (Noki-chochin) hanging right under the eaves!
    for idx, lx in enumerate((19, 28, 37, 46, 55, 65, 74, 83, 92)):
        acc = "red" if idx % 2 == 0 else "navy"
        draw_chochin(c, lx, 72, h=7, accent=acc)

    # --------------------------------------------------------------------------
    # Main 3/4 Dark Kawara Theater Roof (x=5..106, y=20..46)
    # --------------------------------------------------------------------------
    draw_kawara_roof_3q(
        c,
        x_ridge0=20,
        x_ridge1=91,
        x_eave0=5,
        x_eave1=106,
        y_ridge=20,
        y_eave=45,
        ramp_name="kawara",
        ridge_h=5,
        irimoya_gable=True,
    )

    # --------------------------------------------------------------------------
    # Crown: Edo Shibai-Goya Wooden Yagura (櫓) Drum Turret (x=41..70, y=2..25)
    # --------------------------------------------------------------------------
    # Timber base sill straddling the main roof ridge (x=42..69, y=21..25)
    c.rect(42, 21, 69, 25, kuro[0])
    c.rect(43, 22, 68, 24, ced[4])
    c.hline(43, 68, 21, ced[6])

    # Open upper chamber housing the Yagura-daiko drum (x=45..66, y=8..14)
    c.rect(45, 8, 66, 14, dw[1])
    # Wooden taiko drum visible inside turret!
    c.rect(52, 9, 59, 13, red[2])
    c.hline(53, 58, 9, red[4])
    c.disc(53, 11, 2, crm[5])  # Drumhead hide face
    c.px(53, 11, crm[6])

    # Patterned Yagura Curtain (Yagura-maku: indigo & white geometric crest panels, y=14..21)
    c.rect(43, 14, 68, 21, nav[2])
    c.box_outline(43, 14, 68, 21, kuro[0])
    c.hline(44, 67, 14, red[4])  # Vermilion top valance cord
    for mx in (48, 55, 63):
        c.disc(mx, 18, 2, wh[6])
        c.px(mx, 18, nav[3])

    # Four cypress corner posts of turret + small 3/4 kawara turret cap
    for tx in (44, 67):
        c.vline(tx, 7, 21, ced[5])
    draw_pent_roof_3q(c, 41, 70, 4, 8, ramp_name="kawara")

    # Twin decorative Bonten (梵天) white pom-pom spears rising at turret back corners!
    for bx in (42, 69):
        c.vline(bx, 3, 12, ced[4])
        c.disc(bx, 3, 2, wh[6])
        c.px(bx + 1, 4, wh[4])
        c.px(bx, 5, red[4])

    # --------------------------------------------------------------------------
    # Colorful Vertical Actor Nobori Banners Flanking Front (Left & Right)
    # --------------------------------------------------------------------------
    # Each banner: tall bamboo pole + horizontal top arm + fluttering vertical dyed cloth (zero text!)
    nobori_specs = [
        # (pole_x, dir_to_cloth, y_top, y_bot, cloth_ramp, stripe_ramp)
        (4, 1, 43, 104, "red", "white"),
        (12, 1, 49, 107, "navy", "yellow"),
        (99, -1, 49, 107, "teal", "white"),
        (107, -1, 43, 104, "orange", "navy"),
    ]
    for px_pole, d, yt, yb, cr_name, sr_name in nobori_specs:
        cr = R[cr_name]
        sr = R[sr_name]
        # Bamboo vertical pole & stone/wood base weight
        c.vline(px_pole, yt - 2, yb, ced[5])
        c.vline(px_pole + (1 if d < 0 else -1), yt, yb, kuro[0])
        c.px(px_pole, yt - 3, yel[4])  # Brass pole tip
        c.rect(px_pole - 2, yb - 3, px_pole + 2, yb, st[3])
        c.box_outline(px_pole - 2, yb - 3, px_pole + 2, yb, kuro[0])

        # Horizontal top bamboo arm
        cx0 = px_pole + 1 if d > 0 else px_pole - 6
        cx1 = px_pole + 6 if d > 0 else px_pole - 1
        c.hline(cx0, cx1, yt, ced[5])
        c.hline(cx0, cx1, yt - 1, kuro[0])

        # Vertical cloth banner (6px wide, fluttering 1px wave, geometric stripes & crests ONLY)
        for y in range(yt + 1, yb - 7):
            wave = 1 if ((y - yt) // 8) % 2 == 1 else 0
            bx0 = cx0 + (wave if d > 0 else -wave)
            bx1 = cx1 + (wave if d > 0 else -wave)
            c.px(bx0 - 1 if d > 0 else bx1 + 1, y, kuro[0])
            c.px(bx1 + 1 if d > 0 else bx0 - 1, y, kuro[0])
            band = ((y - yt) % 14) in (3, 4, 5)
            crest_row = ((y - yt) % 14) in (9, 10, 11)
            for x in range(bx0, bx1 + 1):
                if band:
                    col = sr[5] if x < (bx0 + bx1) // 2 else sr[4]
                elif crest_row and (bx0 + 1 <= x <= bx1 - 1):
                    col = sr[5] if (x + y) % 2 == 0 else cr[4]
                else:
                    col = cr[4] if x <= (bx0 + bx1) // 2 else cr[2]
                c.px(x, y, col)
        c.hline(cx0, cx1, yb - 7, kuro[0])

    return c


# ==============================================================================
# 2. se-ogv2-bld-bugyosho.png (112x96, 7x6 tiles, dx=3)
# ==============================================================================
def build_bugyosho() -> Canvas:
    c = Canvas(112, 96)
    kuro = R["kuro"]
    ib = R["ibushi"]
    kaw = R["kawara"]
    wh = R["white"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    st = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    yel = R["yellow"]
    org = R["orange"]
    moss = R["moss"]

    # Ground shadow & formal granite entry flagstones through dx=3 (x=48..63)
    c.rect(7, 83, 104, 88, pav[1])
    c.rect(9, 84, 102, 87, pav[0])
    c.rect(41, 84, 70, 94, kuro[0])
    for y in range(85, 95):
        for x in range(42, 70):
            joint = (x - 42) % 7 == 0 or (y - 85) % 4 == 0
            c.px(x, y, flg[1] if joint else (flg[4] if (x + y) % 5 != 0 else flg[3]))

    # Cut-stone Ishigaki plinth under left & right magistrate wings (y=80..86)
    for sx0, sx1 in ((8, 42), (69, 103)):
        c.rect(sx0, 80, sx1, 86, kuro[0])
        for y in range(81, 86):
            for x in range(sx0 + 1, sx1):
                seam = (x + (y // 2) * 5) % 9 == 0 or y == 83
                c.px(x, y, st[1] if seam else (st[4] if y < 83 else st[3]))
        c.hline(sx0 + 1, sx1 - 1, 80, ib[5])
        c.px(sx0 + 4, 85, moss[2])
        c.px(sx1 - 5, 85, moss[2])

    # --------------------------------------------------------------------------
    # Left & Right Nagayamon Wings: Crisp White Shikkui + Dark Namako-Kabe Dado
    # --------------------------------------------------------------------------
    for wx0, wx1 in ((9, 41), (70, 102)):
        # Upper crisp white shikkui plaster wall (y=43..61)
        c.rect(wx0, 43, wx1, 61, wh[5])
        c.hline(wx0 + 1, wx1 - 1, 44, wh[3])  # Under-eave shadow band
        for y in range(45, 61):
            for x in range(wx0 + 1, wx1):
                if (x + y) % 11 == 0:
                    c.px(x, y, wh[6])
        c.box_outline(wx0, 43, wx1, 61, kuro[0])

        # Heavy barred Magistrate Musha-Mado window (y=48..57)
        mx0, mx1 = wx0 + 6, wx1 - 6
        c.rect(mx0 - 1, 47, mx1 + 1, 58, dw[2])
        c.rect(mx0, 48, mx1, 57, dw[0])
        for x in range(mx0 + 2, mx1, 3):
            c.vline(x, 48, 57, wh[5])      # White plaster-coated fireproof mullions!
            c.vline(x + 1, 48, 57, wh[3])
        c.hline(mx0 - 1, mx1 + 1, 58, ced[4])

        # Horizontal timber waist band (koshi-ita sill) at y=61..62
        c.hline(wx0 + 1, wx1 - 1, 61, dw[2])
        c.hline(wx0 + 1, wx1 - 1, 62, kuro[0])

        # Lower Dado: Authentic NAMAKO-KABE (なまこ壁) diamond slate tiles + raised white joints!
        c.rect(wx0, 63, wx1, 80, kuro[0])
        for y in range(64, 80):
            for x in range(wx0 + 1, wx1):
                diag_a = (x + y) % 6 == 0
                diag_b = (x - y) % 6 == 0
                if diag_a and diag_b:
                    col = wh[6]  # Bright plaster intersection knot
                elif diag_a or diag_b:
                    col = wh[5] if y % 2 == 0 else wh[4]  # Raised rounded namako lime joint
                else:
                    col = kuro[2] if ((x + y) % 6 in (1, 5)) else kuro[1]
                c.px(x, y, col)

        # Corner heavy timber posts
        c.vline(wx0 + 1, 44, 79, dw[2])
        c.vline(wx1 - 1, 44, 79, dw[2])

    # --------------------------------------------------------------------------
    # Center dx=3 Heavy Studded Timber Magistrate Gate (x=42..69, y=45..85)
    # --------------------------------------------------------------------------
    c.rect(42, 45, 69, 85, kuro[0])
    # Massive gateposts (kagami-bashira, x=42..45 and x=66..69)
    for gx in (42, 66):
        c.rect(gx, 45, gx + 3, 85, dw[2])
        c.vline(gx + 1, 45, 85, wd[4])
        c.vline(gx + 2, 45, 85, wd[2])
        # Black iron bracket bands (hassokanagu) with silver rivets
        for iy in (50, 63, 77):
            c.hline(gx, gx + 3, iy, kuro[0])
            c.px(gx + 1, iy, ib[5])
            c.px(gx + 2, iy, ib[4])

    # Heavy horizontal lintel beam (kabuki, x=42..69, y=46..50)
    c.rect(42, 46, 69, 50, dw[2])
    c.hline(42, 69, 46, wd[4])
    c.hline(42, 69, 50, kuro[0])
    # Central iron crest plate on lintel
    c.rect(54, 47, 57, 49, kuro[0])
    c.rect(55, 47, 56, 48, yel[4])

    # Double Heavy Studded Hinoki/Keyaki Timber Gate Leaves (x=46..55 and x=56..65, y=51..84)
    for lx0, lx1 in ((46, 55), (56, 65)):
        for y in range(51, 85):
            for x in range(lx0, lx1 + 1):
                plank = (x - lx0) % 3 == 0
                c.px(x, y, wd[2] if plank else (ced[3] if y < 68 else wd[3]))
        c.box_outline(lx0, 51, lx1, 84, kuro[0])
        # Horizontal iron-studded cross-rails (nuki) with rows of iron boss studs (chikanagu)!
        for ry in (55, 63, 71, 79):
            c.hline(lx0 + 1, lx1 - 1, ry, dw[2])
            for sx in (lx0 + 2, lx0 + 5, lx0 + 7):
                c.px(sx, ry, kuro[0])
                c.px(sx, ry - 1, ib[5])  # Gleaming iron boss highlight!

    # Small inset wicket door (kugurido) outline in right gate leaf (x=58..63, y=67..84)
    c.box_outline(58, 67, 63, 84, kuro[0])
    # Pair of bronze ring knockers at center seam
    c.px(54, 68, yel[4])
    c.px(57, 68, yel[4])

    # Wooden magistrate notice plaque (kosatsu emblem, zero text) on left gatepost
    c.rect(42, 56, 45, 62, ced[5])
    c.box_outline(42, 56, 45, 62, dw[1])
    c.hline(43, 44, 58, dw[2])
    c.hline(43, 44, 60, dw[2])

    # --------------------------------------------------------------------------
    # Main 3/4 Dark Kawara Magistrate Roof (x=4..107, y=4..43)
    # --------------------------------------------------------------------------
    draw_kawara_roof_3q(
        c,
        x_ridge0=17,
        x_ridge1=94,
        x_eave0=4,
        x_eave1=107,
        y_ridge=4,
        y_eave=41,
        ramp_name="kawara",
        ridge_h=6,
        irimoya_gable=True,
    )

    # --------------------------------------------------------------------------
    # Formal Curved Karahafu (唐破風) Entry Gable Centered over dx=3 (x=36..75, y=21..46)
    # --------------------------------------------------------------------------
    # Bell-curve arch profile: convex center peak at x=55..56 (y=23), sweeping smoothly down
    # with concave upturned tips to x=36 and x=75 (y=42)!
    def karahafu_y(x: int) -> int:
        u = abs(x - 55.5) / 19.5  # 0 at center, 1 at tips
        # Smooth S-bell curve (3*u^2 - 2*u^3) with gentle upturned outer flare
        s = (3 * u * u - 2 * u * u * u)
        return int(round(24 + 17 * s))

    # 3/4 sloped tile shoulders extending back from karahafu curve into main roof
    for x in range(37, 75):
        yk = karahafu_y(x)
        y_back = max(21, yk - 5)
        for y in range(y_back, yk):
            c.px(x, y, kaw[4] if (x + y) % 3 == 0 else kaw[3])
        # Thick arched karahafu kawara/ibushi bargeboard (y=yk..yk+3)
        c.px(x, yk - 1, kuro[0])
        c.px(x, yk, ib[6] if abs(x - 55.5) < 10 else ib[5])
        c.px(x, yk + 1, kaw[3])
        c.px(x, yk + 2, kuro[1])
        c.px(x, yk + 3, ced[5] if x % 2 == 0 else dw[1])  # Carved golden-cedar bargeboard trim
        c.px(x, yk + 4, kuro[0])

    # Recessed dark wood & sculpted golden frog-leg strut (Kaerumata + Gegyo) under the arch!
    for x in range(41, 71):
        yk = karahafu_y(x)
        for y in range(yk + 5, 45):
            c.px(x, y, dw[1] if (x + y) % 4 != 0 else dw[2])
    # Sculpted golden Gegyo pendant & Kaerumata centerpiece at x=52..59
    c.rect(53, 30, 58, 34, yel[4])
    c.px(55, 29, yel[5])
    c.px(56, 29, yel[5])
    c.px(55, 35, yel[3])
    c.px(56, 35, yel[3])
    c.hline(47, 64, 42, ced[4])
    c.hline(45, 66, 44, kuro[0])

    # Crown ornament (Onigawara + Toribusuma) atop Karahafu apex (x=54..57, y=19..23)
    c.rect(54, 19, 57, 23, kuro[0])
    c.rect(55, 20, 56, 22, ib[6])
    c.px(55, 19, yel[4])

    # --------------------------------------------------------------------------
    # Pair of Carved Stone Lantern Posts (Ishi-doro) Flanking dx=3 (x=33..39, x=72..78)
    # --------------------------------------------------------------------------
    for lcx in (36, 75):
        # Stepped granite pedestal base (y=86..91)
        c.rect(lcx - 3, 88, lcx + 3, 91, kuro[0])
        c.rect(lcx - 2, 88, lcx + 2, 90, st[3])
        c.hline(lcx - 2, lcx + 2, 88, st[5])
        # Stone shaft & middle platform (y=77..87)
        c.rect(lcx - 1, 79, lcx + 1, 87, st[4])
        c.vline(lcx + 1, 79, 87, st[2])
        c.hline(lcx - 2, lcx + 2, 78, st[5])
        c.hline(lcx - 2, lcx + 2, 79, kuro[0])
        # Glowing firebox (hibukuro, y=73..77)
        c.rect(lcx - 2, 73, lcx + 2, 77, kuro[0])
        c.rect(lcx - 1, 74, lcx + 1, 76, org[5])
        c.px(lcx, 75, yel[5])
        # Carved stone pyramid roof cap (kasa) + hoju finial (y=68..72)
        c.hline(lcx - 3, lcx + 3, 72, kuro[0])
        c.hline(lcx - 3, lcx + 3, 71, st[4])
        c.hline(lcx - 2, lcx + 2, 70, st[5])
        c.hline(lcx - 1, lcx + 1, 69, ib[5])
        c.px(lcx, 68, ib[6])

    return c


# ==============================================================================
# 3. se-ogv2-bld-watchtower-hikeshi.png (48x112, 3x7 tiles)
# ==============================================================================
def build_watchtower_hikeshi() -> Canvas:
    c = Canvas(48, 112)
    kuro = R["kuro"]
    ib = R["ibushi"]
    kaw = R["kawara"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    flw = R["floorwood"]
    st = R["stone"]
    pav = R["pavement"]
    yel = R["yellow"]
    org = R["orange"]
    gl = R["glass"]
    mid = R["midori"]

    # Subtle ground shadow around base stones (y=99..109)
    c.rect(7, 102, 41, 108, pav[1])
    c.rect(10, 97, 37, 102, pav[0])

    # --------------------------------------------------------------------------
    # 1. Back Pair of Tapered Timber Posts & Back Cross-Braces (3/4 Depth Layer!)
    # --------------------------------------------------------------------------
    # Back posts taper from x=13 & x=34 at y=97 inward to x=17 & x=30 at y=36
    def x_back_l(y: int) -> int:
        return int(round(17 - 4 * ((y - 36) / 61.0)))

    def x_back_r(y: int) -> int:
        return int(round(30 + 4 * ((y - 36) / 61.0)))

    def x_front_l(y: int) -> int:
        return int(round(15 - 6 * ((y - 36) / 68.0)))

    def x_front_r(y: int) -> int:
        return int(round(32 + 6 * ((y - 36) / 68.0)))

    # Back stone bases (x=11..15, x=32..36, y=95..100)
    for bx in (11, 32):
        c.rect(bx, 95, bx + 4, 100, kuro[0])
        c.rect(bx + 1, 96, bx + 3, 99, st[3])
        c.hline(bx + 1, bx + 3, 96, st[4])

    # Back X-braces & girts (dark recessed wood so front frame pops cleanly!)
    bay_ys = [36, 48, 61, 74, 87, 97]
    for i in range(len(bay_ys) - 1):
        ya, yb = bay_ys[i], bay_ys[i + 1]
        c.line(x_back_l(ya) + 1, ya, x_back_r(yb) - 1, yb, dw[2])
        c.line(x_back_r(ya) - 1, ya, x_back_l(yb) + 1, yb, dw[2])
        c.hline(x_back_l(yb), x_back_r(yb), yb, dw[3])

    for y in range(36, 97):
        xl, xr = x_back_l(y), x_back_r(y)
        c.px(xl, y, kuro[0])
        c.px(xl + 1, y, wd[2])
        c.px(xr - 1, y, wd[2])
        c.px(xr, y, kuro[0])

    # Side 3/4 depth girts & braces linking front and back posts
    for yg in (48, 61, 74, 87, 97):
        c.line(x_front_l(yg), yg + 3, x_back_l(yg), yg, wd[3])
        c.line(x_front_r(yg), yg + 3, x_back_r(yg), yg, wd[2])

    # --------------------------------------------------------------------------
    # 2. Central Vertical Wooden Ladder (梯子, x=21..26, y=35..105)
    # --------------------------------------------------------------------------
    c.vline(21, 35, 105, kuro[0])
    c.vline(22, 35, 105, ced[5])  # Left ladder rail
    c.vline(25, 35, 105, ced[4])  # Right ladder rail
    c.vline(26, 35, 105, kuro[0])
    for ry in range(38, 105, 4):
        c.hline(22, 25, ry, ced[6])
        c.hline(23, 24, ry + 1, dw[1])

    # --------------------------------------------------------------------------
    # 3. Foreground Tapered Timber Posts, Horizontal Girts & Cross-Bracing
    # --------------------------------------------------------------------------
    front_bays = [36, 49, 63, 77, 91, 103]
    for i in range(len(front_bays) - 1):
        ya, yb = front_bays[i], front_bays[i + 1]
        xl_a, xr_a = x_front_l(ya) + 2, x_front_r(ya) - 2
        xl_b, xr_b = x_front_l(yb) + 2, x_front_r(yb) - 2
        # Crisp diagonal X-bracing with dark shadow edge
        c.line(xl_a, ya + 1, xr_b, yb - 1, wd[2])
        c.line(xl_a, ya, xr_b, yb - 2, ced[4])
        c.line(xr_a, ya + 1, xl_b, yb - 1, wd[2])
        c.line(xr_a, ya, xl_b, yb - 2, ced[4])

    # Horizontal structural girts (nuki) across front face
    for yg in front_bays[1:-1]:
        xl, xr = x_front_l(yg), x_front_r(yg)
        c.hline(xl, xr, yg - 1, kuro[0])
        c.hline(xl, xr, yg, ced[5])
        c.hline(xl, xr, yg + 1, wd[3])
        c.hline(xl, xr, yg + 2, kuro[0])

    # Front pair of heavy tapered hinoki posts (y=35..104)
    for y in range(35, 105):
        xl = x_front_l(y)
        xr = x_front_r(y)
        # Left front post (3px wide + outline)
        c.px(xl - 1, y, kuro[0])
        c.px(xl, y, ced[5])
        c.px(xl + 1, y, ced[4])
        c.px(xl + 2, y, kuro[0])
        # Right front post
        c.px(xr - 2, y, kuro[0])
        c.px(xr - 1, y, ced[4])
        c.px(xr, y, wd[3])
        c.px(xr + 1, y, kuro[0])

    # Iron bolt plates (kanagu) at front post-girt intersections
    for yg in front_bays[1:-1]:
        for px_joint in (x_front_l(yg), x_front_r(yg) - 1):
            c.rect(px_joint, yg, px_joint + 1, yg + 1, kuro[1])
            c.px(px_joint, yg, ib[5])

    # Front carved stone foundation blocks (soseki, y=102..108)
    for fx in (7, 35):
        c.rect(fx, 102, fx + 5, 108, kuro[0])
        c.rect(fx + 1, 103, fx + 4, 107, st[4])
        c.hline(fx + 1, fx + 4, 103, st[5])
        c.vline(fx + 4, 104, 107, st[2])

    # Edo Fire-Water Barrel (Tensui-oke) beside left foot (x=2..7, y=99..107)
    c.rect(2, 99, 7, 107, kuro[0])
    c.rect(3, 100, 6, 100, gl[4])   # Water top plane!
    c.px(4, 100, gl[6])
    for y in range(101, 107):
        hoop = y in (102, 105)
        for x in range(3, 7):
            c.px(x, y, kuro[1] if hoop else (ced[4] if x < 5 else ced[3]))

    # --------------------------------------------------------------------------
    # 4. Top Railed 3/4 Lookout Platform (見張り台, x=10..37, y=24..37)
    # --------------------------------------------------------------------------
    # Supporting timber bracket corbels (udegi, y=35..37)
    c.rect(12, 35, 35, 37, kuro[0])
    c.hline(13, 34, 35, wd[3])
    c.hline(14, 33, 36, dw[2])

    # Visible 3/4 wooden platform floor plane (y=30..34)
    c.rect(10, 30, 37, 34, kuro[0])
    for y in range(31, 34):
        for x in range(11, 37):
            c.px(x, y, flw[4] if (x + y) % 3 != 0 else flw[3])
    c.hline(11, 36, 34, ced[5])

    # 3/4 Wrap-around Lookout Balustrade (Koran, x=10..37, y=24..33)
    # Back rail at y=24
    c.hline(12, 35, 24, wd[3])
    # Canopy corner posts rising from platform to roof cap (x=13, 34, y=14..32)
    for cx_post in (13, 34):
        c.vline(cx_post - 1, 15, 32, kuro[0])
        c.vline(cx_post, 15, 32, ced[5])
        c.vline(cx_post + 1, 15, 32, wd[3])
    # Front handrail & vertical balusters (y=26..33)
    c.hline(10, 37, 26, kuro[0])
    c.hline(10, 37, 27, ced[6])  # Crisp lit top handrail
    c.hline(11, 36, 30, ced[4])  # Middle rail
    for bx in range(11, 37, 3):
        c.vline(bx, 28, 33, ced[5] if bx < 24 else ced[4])
    c.vline(10, 26, 34, kuro[0])
    c.vline(37, 26, 34, kuro[0])

    # --------------------------------------------------------------------------
    # 5. Hanging Bronze Fire Bell (半鐘, x=20..27, y=15..23) & 3/4 Tiled Roof Cap
    # --------------------------------------------------------------------------
    # Bell suspension chain at x=23..24, y=15..16
    c.rect(23, 15, 24, 16, kuro[1])
    # Cast antique bronze Hansho bell (gleaming golden-bronze + subtle patina shade)
    c.rect(21, 17, 26, 21, yel[3])
    c.hline(22, 25, 16, yel[4])
    c.vline(20, 17, 21, kuro[0])
    c.vline(27, 17, 21, kuro[0])
    # Bell highlights, raised horizontal ribs (kesadasuki), and flared bottom rim (koma-no-tsume)
    c.vline(22, 17, 21, yel[5])
    c.vline(25, 17, 21, org[2])
    c.vline(26, 18, 21, mid[2])  # Subtle verdigris bronze shadow edge
    c.hline(21, 26, 19, yel[4])
    c.hline(20, 27, 22, yel[4])
    c.px(21, 22, yel[5])
    c.px(19, 22, kuro[0])
    c.px(28, 22, kuro[0])
    c.hline(20, 27, 23, kuro[0])
    # Wooden striker mallet (shumoku) hanging on right side of bell (x=29..31, y=18..20)
    c.vline(30, 15, 19, ced[4])
    c.hline(29, 31, 19, ced[6])

    # Small 4-Hipped (Hogyo) 3/4 Kawara Roof Cap (x=8..39, y=4..15)
    for y in range(5, 15):
        t = (y - 5) / 9.0
        hw = int(round(3 + t * 12))
        lx, rx = 23 - hw, 24 + hw
        c.px(lx, y, kuro[0])
        c.px(rx, y, kuro[0])
        for x in range(lx + 1, rx):
            rib = (x - 23) % 3 == 0
            lit = 1 if x < 24 else 0
            c.px(x, y, kaw[4 + lit] if rib else kaw[2 + lit])
    # Eave lip & roban-hoju finial at apex (x=22..25, y=2..5)
    c.hline(8, 39, 14, kuro[1])
    for x in range(10, 38, 3):
        c.px(x, 14, ib[5])
    c.hline(9, 38, 15, kuro[0])
    c.rect(22, 3, 25, 5, kuro[0])
    c.rect(23, 3, 24, 4, ib[5])
    c.px(23, 2, yel[4])
    c.px(24, 2, yel[3])

    return c


# ==============================================================================
# 4. se-ogv2-bld-ryotei-river.png (96x96, 6x6 tiles, dx=2..3)
# ==============================================================================
def build_ryotei_river() -> Canvas:
    c = Canvas(96, 96)
    kuro = R["kuro"]
    ib = R["ibushi"]
    kaw = R["kawara"]
    wh = R["white"]
    crm = R["cream"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    flw = R["floorwood"]
    yel = R["yellow"]
    org = R["orange"]
    st = R["stone"]
    flg = R["flagstone"]
    pav = R["pavement"]
    stw = R["straw"]
    moss = R["moss"]
    fol = R["foliage"]

    # Ground shadow & garden earth/gravel courtyard
    c.rect(8, 82, 87, 89, pav[1])
    c.rect(33, 84, 62, 94, pav[0])

    # Stone foundation base under main ryotei building (x=11..84, y=80..85)
    c.rect(11, 80, 84, 85, kuro[0])
    for y in range(81, 85):
        for x in range(12, 84):
            c.px(x, y, ib[4] if (x + y * 3) % 7 != 0 else ib[2])
    c.hline(12, 83, 80, ib[5])

    # --------------------------------------------------------------------------
    # 1F Facade: Cypress Senbon-Goshi Lattice + Refined Genkan at dx=2..3 (y=61..80)
    # --------------------------------------------------------------------------
    c.rect(12, 61, 83, 80, dw[0])
    c.box_outline(12, 61, 83, 80, kuro[0])

    # Left & Right 1F Senbon-Goshi (千本格子 — fine cypress vertical lattice bays)
    for lx0, lx1 in ((15, 34), (61, 80)):
        # Low stone/wood dado (y=77..80)
        c.rect(lx0, 77, lx1, 80, wd[3])
        c.hline(lx0, lx1, 76, ced[5])
        # Fine vertical cypress lattice (1px lit hinoki slat / 1px warm-lit dark slit)
        c.rect(lx0, 63, lx1, 75, dw[1])
        # Subtle warm interior banquet glow filtering through lattice center
        mid_x = (lx0 + lx1) // 2
        c.rect(mid_x - 4, 66, mid_x + 4, 73, org[2])
        for x in range(lx0 + 1, lx1, 2):
            c.vline(x, 63, 75, ced[5] if x < 48 else ced[4])
        for hy in (63, 69, 75):
            c.hline(lx0, lx1, hy, ced[4])

    # Main 1F Hinoki Pillars
    for px in (12, 35, 59, 81):
        c.rect(px, 61, px + 1, 80, ced[5])
        c.vline(px + 1, 61, 80, ced[3])

    # Center dx=2..3 Refined Genkan Vestibule (x=37..58, y=62..83)
    c.rect(37, 62, 58, 83, dw[0])
    # Warm glowing interior shoji sliding doors at back of genkan (x=40..55, y=67..80)
    c.rect(40, 67, 55, 80, crm[5])
    c.rect(42, 69, 53, 78, yel[5])
    for gx in range(40, 56, 3):
        c.vline(gx, 67, 80, ced[4])
    for gy in (67, 71, 75, 80):
        c.hline(40, 55, gy, ced[4])
    # Polished hinoki shikidai step (x=37..58, y=80..83)
    c.rect(37, 80, 58, 83, flw[4])
    c.hline(37, 58, 80, ced[6])
    c.hline(37, 58, 83, kuro[0])
    # Short refined indigo Mizuhiki-Noren across top of genkan (x=38..57, y=62..68)
    draw_noren(c, 38, 57, 62, 68, panels=4, ramp_name="navy", crest="diamond")

    # --------------------------------------------------------------------------
    # Garden Courtyard: Stone Stepping Path (dx=2..3), Bamboo Fence & Glowing Andon
    # --------------------------------------------------------------------------
    # Tobi-ishi (飛び石) wet river stepping stones across dx=2..3 (x=36..58, y=84..94)
    stones = [
        (45, 85, 51, 87),
        (41, 88, 46, 90),
        (49, 89, 54, 91),
        (43, 92, 49, 94),
    ]
    for sx0, sy0, sx1, sy1 in stones:
        c.rect(sx0 - 1, sy0, sx1 + 1, sy1 + 1, kuro[0])
        c.rect(sx0, sy0, sx1, sy1, flg[4])
        c.hline(sx0, sx1, sy0, ib[5])

    # Lush willow/garden foliage peeking over left bamboo fence (x=5..17, y=69..79)
    c.disc(10, 74, 5, fol[2])
    c.disc(9, 73, 4, fol[4])
    c.disc(13, 75, 3, fol[3])
    c.px(8, 71, fol[5])
    c.px(11, 72, fol[5])

    # Woven Bamboo Courtyard Fences (Kenninji-gaki, left x=4..32, right x=64..91, y=77..90)
    for fx0, fx1 in ((4, 32), (64, 91)):
        c.rect(fx0, 77, fx1, 90, kuro[0])
        for y in range(78, 90):
            for x in range(fx0 + 1, fx1):
                culm = (x - fx0) % 2 == 0
                c.px(x, y, stw[4] if culm else moss[3])
        # Top half-split bamboo coping rail & black hemp knot ties (otoko-musubi)
        c.hline(fx0 + 1, fx1 - 1, 77, stw[5])
        for ry in (80, 85, 88):
            c.hline(fx0 + 1, fx1 - 1, ry, stw[3])
            for kx in range(fx0 + 3, fx1 - 1, 5):
                c.px(kx, ry, kuro[0])

    # Warm Paper Standing Andon (行灯) beside stepping path at right of dx=3 (x=59..65, y=79..92)
    c.hline(58, 66, 79, kuro[0])
    c.hline(59, 65, 80, dw[2])  # Small wooden hood
    c.rect(59, 81, 65, 89, kuro[0])
    c.rect(60, 82, 64, 88, org[5])
    c.rect(61, 83, 63, 87, yel[5])
    c.px(62, 85, wh[6])
    c.hline(60, 64, 85, ced[3])  # Fine wooden crossbar on paper frame
    # 4-legged wooden stand base (y=90..92)
    c.vline(60, 90, 92, dw[1])
    c.vline(64, 90, 92, dw[1])
    c.hline(59, 65, 91, ced[4])

    # --------------------------------------------------------------------------
    # Lower 3/4 Smoked Ibushi Kawara Pent Roof (x=6..89, y=52..60)
    # --------------------------------------------------------------------------
    draw_pent_roof_3q(c, 6, 89, 52, 59, ramp_name="ibushi")

    # --------------------------------------------------------------------------
    # 2F Glowing Shoji Sliding Screens & Wooden Handrail Veranda (y=30..52)
    # --------------------------------------------------------------------------
    c.rect(12, 30, 83, 51, dw[1])
    c.box_outline(12, 30, 83, 51, kuro[0])

    # Cedar rain-shutter boxes (Tobukuro) at outer ends (x=13..16, x=79..82)
    for tx0 in (13, 79):
        for y in range(31, 49):
            c.hline(tx0, tx0 + 3, y, wd[3] if y % 2 == 0 else ced[3])
        c.box_outline(tx0, 31, tx0 + 3, 49, kuro[0])

    # Four Wide 2F Glowing Shoji Banquet Screens (warm golden candlelight inside!)
    for sx0, sx1 in ((18, 31), (33, 46), (49, 62), (64, 77)):
        for y in range(32, 48):
            for x in range(sx0, sx1 + 1):
                # Warm lantern glow brighter toward lower-center of shoji
                dist = abs(x - (sx0 + sx1) // 2)
                if y >= 40 and dist <= 3:
                    col = wh[6] if y >= 43 and dist <= 1 else yel[5]
                elif y >= 37:
                    col = org[5] if dist <= 4 else crm[5]
                else:
                    col = crm[6] if dist <= 3 else crm[4]
                c.px(x, y, col)
        # Delicate shoji kumiko wooden grid
        c.box_outline(sx0, 32, sx1, 48, ced[3])
        for gx in range(sx0 + 3, sx1, 3):
            c.vline(gx, 33, 47, ced[4])
        for gy in (36, 40, 44):
            c.hline(sx0 + 1, sx1 - 1, gy, ced[4])

    # Center 2F hinoki pillar
    c.rect(47, 31, 48, 48, ced[4])

    # 2F Projecting Wooden Handrail Veranda (Koran-tsuki Engawa, x=10..85, y=43..52)
    c.hline(10, 85, 43, kuro[0])
    c.hline(10, 85, 44, ced[6])  # Lit hinoki handrail top
    c.hline(11, 84, 48, ced[4])  # Lower rail
    for bx in range(12, 85, 3):
        c.vline(bx, 45, 49, ced[5] if bx < 48 else ced[4])
    # Visible 3/4 veranda deck edge (y=49..51)
    c.rect(10, 49, 85, 51, flw[4])
    c.hline(10, 85, 51, wd[2])
    c.vline(10, 43, 51, kuro[0])
    c.vline(85, 43, 51, kuro[0])

    # --------------------------------------------------------------------------
    # Upper 3/4 Smoked Ibushi Kawara Main Roof (x=5..90, y=4..29)
    # --------------------------------------------------------------------------
    draw_kawara_roof_3q(
        c,
        x_ridge0=16,
        x_ridge1=79,
        x_eave0=5,
        x_eave1=90,
        y_ridge=4,
        y_eave=28,
        ramp_name="ibushi",
        ridge_h=5,
        irimoya_gable=True,
    )

    return c


# ==============================================================================
# 5. se-ogv2-bld-kusuri-tonya.png (80x96, 5x6 tiles, dx=2)
# ==============================================================================
def build_kusuri_tonya() -> Canvas:
    c = Canvas(80, 96)
    kuro = R["kuro"]
    ib = R["ibushi"]
    kaw = R["kawara"]
    wh = R["white"]
    crm = R["cream"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    flw = R["floorwood"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    blu = R["blue"]
    st = R["stone"]
    pav = R["pavement"]
    stw = R["straw"]
    moss = R["moss"]

    # Ground shadow & stone threshold through dx=2 (x=32..47)
    c.rect(5, 84, 74, 90, pav[1])
    c.rect(31, 86, 48, 94, pav[0])

    # Stone foundation plinth (x=6..73, y=83..88)
    c.rect(6, 83, 73, 88, kuro[0])
    for y in range(84, 88):
        for x in range(7, 73):
            c.px(x, y, st[4] if (x + y * 3) % 8 != 0 else st[2])
    c.hline(7, 72, 83, st[5])

    # --------------------------------------------------------------------------
    # 1F Open Apothecary Shopfront (Hyakumi-dansu Drawers + dx=2 Indigo Noren)
    # --------------------------------------------------------------------------
    c.rect(9, 63, 70, 84, dw[0])
    c.box_outline(9, 63, 70, 84, kuro[0])

    # Left Open Shop Bay (x=11..30, y=64..83): Hyakumi-Dansu (百味箪笥) Medicine Drawer Chest!
    # Back wall grid of 5x3 tiny keyaki herb drawers with gleaming brass pull dots
    c.rect(12, 65, 29, 77, dw[1])
    c.box_outline(12, 65, 29, 77, wd[3])
    for dy_row in range(66, 77, 3):
        for dx_col in range(13, 28, 3):
            c.rect(dx_col, dy_row, dx_col + 1, dy_row + 1, ced[3])
            c.px(dx_col + 1, dy_row, yel[4])  # Brass drawer ring pull!
    # Raised tatami & hinoki shop counter (y=78..83) + porcelain herb jars & brass scale
    c.rect(11, 78, 30, 80, stw[4])
    c.hline(11, 30, 78, stw[5])
    c.rect(11, 81, 30, 83, flw[3])
    # Two white-and-cobalt apothecary ceramic jars on counter
    for jx in (14, 19):
        c.rect(jx, 75, jx + 2, 78, wh[6])
        c.hline(jx, jx + 2, 75, blu[3])
        c.px(jx + 2, 77, wh[4])
    # Brass apothecary balance scale at x=25..27
    c.vline(26, 74, 78, yel[4])
    c.hline(24, 28, 75, yel[5])
    c.px(24, 77, yel[3])
    c.px(28, 77, yel[3])

    # Center dx=2 Entrance (x=32..47, y=64..92): Earthen Doma Passage + Indigo Noren
    c.rect(32, 64, 47, 92, pav[1])
    for y in range(76, 92):
        for x in range(33, 47):
            c.px(x, y, pav[2] if (x + y) % 5 != 0 else pav[1])
    c.rect(35, 68, 44, 78, dw[1])
    c.rect(38, 70, 41, 75, org[4])  # Warm back-room lamp glow
    # Stone threshold curb at bottom of dx=2 (y=88..92)
    c.rect(32, 88, 47, 92, kuro[0])
    c.rect(33, 89, 46, 91, st[4])
    c.hline(33, 46, 89, st[5])
    # 3-panel Indigo Noren with white mortar-and-pestle crest (zero letters!)
    draw_noren(c, 33, 46, 64, 75, panels=3, ramp_name="navy", crest="mortar")

    # Right Bay (x=49..68, y=64..88): Dark Timber Degoshi Lattice + Battari-Shogi Display Bench
    c.rect(50, 65, 67, 79, dw[1])
    c.box_outline(50, 65, 67, 79, wd[3])
    for x in range(52, 67, 2):
        c.vline(x, 66, 78, wd[4])
    c.hline(51, 66, 72, wd[3])
    # Folding street display bench (battari-shogi, x=50..67, y=80..88) with dried herb bundles
    c.rect(50, 80, 67, 88, kuro[0])
    c.rect(51, 81, 66, 84, flw[4])
    c.hline(51, 66, 81, ced[6])
    c.vline(52, 85, 88, wd[3])
    c.vline(65, 85, 88, wd[3])
    # Dried herb bundles & ceramic ointment pot on display bench
    c.rect(53, 79, 56, 81, moss[4])
    c.px(54, 80, red[4])  # Red paper tie cord
    c.rect(58, 79, 61, 81, stw[4])
    c.px(59, 80, red[4])
    c.rect(63, 78, 65, 81, crm[5])
    c.hline(63, 65, 78, dw[2])

    # Heavy Dark Timber Pillars across 1F
    for px in (9, 31, 47, 69):
        c.rect(px, 63, px + 1, 84, dw[3])
        c.vline(px, 63, 84, wd[4])

    # Hanging 3D Carved Golden Gourd (瓢箪) Charm under Left Eave (x=11..15, y=63..70)
    c.px(13, 63, red[4])
    c.disc(13, 65, 1, yel[5])
    c.px(13, 66, org[3])  # Waist cinch
    c.disc(13, 68, 2, yel[4])
    c.px(12, 68, yel[5])
    c.px(13, 70, red[4])

    # --------------------------------------------------------------------------
    # Lower 3/4 Kawara Pent Roof (Hisashi, x=8..71, y=55..62)
    # --------------------------------------------------------------------------
    draw_pent_roof_3q(c, 8, 71, 55, 62, ramp_name="kawara")

    # --------------------------------------------------------------------------
    # 2F Tsushi-Nikai Mezzanine + Carved Wooden Gourd/Mortar Signboard (y=39..55)
    # --------------------------------------------------------------------------
    c.rect(11, 39, 68, 55, wh[5])
    c.box_outline(11, 39, 68, 55, kuro[0])
    c.hline(12, 67, 40, wh[3])

    # Left & Right Mushiko-Mado (虫籠窓) plaster-barred merchant mezzanine windows
    for wx0, wx1 in ((15, 27), (52, 64)):
        c.rect(wx0, 43, wx1, 52, dw[0])
        c.box_outline(wx0, 43, wx1, 52, wh[3])
        for x in range(wx0 + 2, wx1, 2):
            c.vline(x, 44, 51, wh[5])

    # Prominent Carved Wooden Gourd & Mortar Apothecary Signboard (x=31..48, y=40..54, ZERO text!)
    c.rect(31, 40, 48, 54, kuro[0])
    c.rect(32, 41, 47, 53, dw[2])
    c.box_outline(32, 41, 47, 53, ced[5])
    # Brass corner fittings
    for cx_b in (32, 47):
        for cy_b in (41, 53):
            c.px(cx_b, cy_b, yel[4])
    # Left emblem on plaque: Sculpted Golden Gourd (Hyotan, x=35..39, y=43..51)
    c.disc(37, 45, 1, yel[5])
    c.px(37, 46, red[4])       # Vermilion cord at gourd waist
    c.disc(37, 49, 2, yel[4])
    c.px(36, 48, yel[5])
    # Right emblem on plaque: White Stone Mortar & Pestle (Nyubachi, x=41..45, y=44..51)
    c.line(44, 44, 42, 48, ced[6])       # Diagonal wooden pestle
    c.rect(41, 48, 45, 50, wh[6])        # Mortar bowl
    c.hline(42, 44, 51, wh[4])           # Mortar foot

    # --------------------------------------------------------------------------
    # Main 3/4 Heavy Kawara Machiya Roof (x=10..69, y=7..39)
    # --------------------------------------------------------------------------
    draw_kawara_roof_3q(
        c,
        x_ridge0=12,
        x_ridge1=67,
        x_eave0=10,
        x_eave1=69,
        y_ridge=7,
        y_eave=38,
        ramp_name="kawara",
        ridge_h=6,
        irimoya_gable=False,
    )

    # --------------------------------------------------------------------------
    # Prominent Udatsu (うだつ) Fire-Wall Wings Rising & Projecting on Left & Right!
    # --------------------------------------------------------------------------
    # Grand Left Hon-Udatsu (x=3..11, y=5..56) + Matching Right Wing Wall (x=68..76, y=10..56)
    for ux0, ux1, uy_top in ((3, 11, 5), (68, 76, 10)):
        # Crisp white shikkui fire-wall body projecting forward of mezzanine & roof!
        c.rect(ux0 + 1, uy_top + 6, ux1 - 1, 55, kuro[0])
        for y in range(uy_top + 7, 55):
            for x in range(ux0 + 2, ux1 - 1):
                # 3/4 lit front edge vs shaded side cheek
                c.px(x, y, wh[6] if x <= (ux0 + ux1) // 2 else wh[4])
        # Decorative carved timber bracket (mochiguri) supporting bottom of udatsu at y=55..58
        c.rect(ux0 + 2, 55, ux1 - 2, 57, dw[2])
        c.hline(ux0 + 2, ux1 - 2, 55, ced[4])
        c.px((ux0 + ux1) // 2, 58, dw[1])

        # Stepped miniature 3/4 Kawara Udatsu Rooflet + Onigawara finial on top!
        for y in range(uy_top + 2, uy_top + 9):
            c.px(ux0, y, kuro[0])
            c.px(ux1, y, kuro[0])
            for x in range(ux0 + 1, ux1):
                c.px(x, y, kaw[5] if (x + y) % 2 == 0 else kaw[3])
        c.hline(ux0, ux1, uy_top + 9, kuro[1])
        c.hline(ux0 + 1, ux1 - 1, uy_top + 1, ib[6])
        c.hline(ux0 + 1, ux1 - 1, uy_top, kuro[0])
        # Mini onigawara finial
        mid_u = (ux0 + ux1) // 2
        c.rect(mid_u - 1, uy_top - 1, mid_u + 1, uy_top + 1, kuro[0])
        c.px(mid_u, uy_top - 1, ib[5])

    return c


# ==============================================================================
# 6. se-ogv2-bld-arched-drum-bridge.png (96x48, 6x3 tiles, walkable left-to-right)
# ==============================================================================
def build_arched_drum_bridge() -> Canvas:
    c = Canvas(96, 48)
    kuro = R["kuro"]
    ib = R["ibushi"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    flw = R["floorwood"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    st = R["stone"]
    flg = R["flagstone"]
    moss = R["moss"]

    # Smooth drum-arch profile arch(x): 0 at x=0/95, 2 at abutments x=12/83, peaking at 10 at x=47..48!
    def arch_lift(x: int) -> int:
        if x < 12:
            return int(round(2 * (x / 11.0)))
        if x > 83:
            return int(round(2 * ((95 - x) / 11.0)))
        u = (x - 47.5) / 36.0
        return 2 + int(round(8.0 * (1.0 - u * u)))

    # North & South deck edges (15px wide walkable 3/4 curved plank deck left-to-right!)
    def y_north(x: int) -> int:
        return 19 - arch_lift(x)

    def y_south(x: int) -> int:
        return y_north(x) + 15

    # --------------------------------------------------------------------------
    # 1. Left & Right Fitted-Stone Bridge Abutments (石垣橋台, x=0..16, x=79..95)
    # --------------------------------------------------------------------------
    for ax0, ax1 in ((0, 16), (79, 95)):
        for x in range(ax0, ax1 + 1):
            yt = y_south(x) + 1
            c.px(x, yt, kuro[0])
            for y in range(yt + 1, 46):
                seam = (x + (y // 3) * 5) % 7 == 0 or (y - yt) % 4 == 0
                if y >= 44 and (x + y) % 3 == 0:
                    col = moss[2]  # Subtle waterline moss on lower masonry
                elif seam:
                    col = st[1]
                else:
                    col = st[4] if x < 48 and y < 40 else st[3]
                c.px(x, y, col)
            c.px(x, 46, kuro[0])
        c.vline(16 if ax0 == 0 else 79, y_south(16 if ax0 == 0 else 79), 46, kuro[0])

    # --------------------------------------------------------------------------
    # 2. Curved Timber Arch Understructure (太鼓桁 / 虹梁, visible in 3/4 front elevation)
    #    Leaves vaulted space below arch (x=17..78, y > y_south+6) 100% TRANSPARENT!
    # --------------------------------------------------------------------------
    for x in range(13, 83):
        ys = y_south(x)
        # Vermilion & hinoki arched fascia beam + dark structural underside rib
        c.px(x, ys + 1, red[2])
        c.px(x, ys + 2, aka[2])
        c.px(x, ys + 3, kuro[0])
        c.px(x, ys + 4, ced[4] if 24 <= x <= 71 else wd[3])
        c.px(x, ys + 5, dw[2])
        c.px(x, ys + 6, kuro[0])
        # Spandrel struts near abutments (x=13..22 and x=73..82)
        if x <= 21 or x >= 74:
            extra = (22 - x) // 2 if x <= 21 else (x - 73) // 2
            for dy in range(7, 7 + extra):
                if ys + dy < 45:
                    c.px(x, ys + dy, dw[1] if dy < 6 + extra else kuro[0])

    # Decorative brass bracket plates on main arch beam
    for bx in (28, 47, 67):
        ys = y_south(bx)
        c.rect(bx - 1, ys + 1, bx + 1, ys + 2, yel[3])
        c.px(bx, ys + 1, yel[5])

    # --------------------------------------------------------------------------
    # 3. North (Back) Vermilion Railing (高欄) + Golden Bronze Giboshi Finials
    # --------------------------------------------------------------------------
    post_xs = [9, 28, 47, 67, 86]

    for x in range(5, 91):
        yn = y_north(x)
        # Top vermilion handrail (hoko, yn-5 .. yn-4)
        c.px(x, yn - 6, kuro[0])
        c.px(x, yn - 5, red[4] if x < 55 else red[3])
        c.px(x, yn - 4, red[2])
        # Open gap at yn-3 (vertical balusters every 4px)
        if x % 4 == 0:
            c.px(x, yn - 3, red[3])
            c.px(x, yn - 1, red[2])
        # Middle vermilion rail (hirageta, yn-2)
        c.px(x, yn - 2, red[3])
        # Bottom sill (jifuku, yn)
        c.px(x, yn, red[1])

    # North main posts (oyabashira & tsukabashira) + golden bronze Giboshi onion-bud finials!
    for px in post_xs:
        yn = y_north(px)
        c.rect(px - 1, yn - 6, px + 1, yn, red[3])
        c.vline(px - 1, yn - 6, yn, red[4])
        c.vline(px + 1, yn - 6, yn, kuro[0])
        draw_giboshi(c, px, yn - 6)

    # Flared vermilion end-scrolls (warabi-te) at outer railing ends (x=4, x=91)
    for ex in (4, 91):
        yn = y_north(ex)
        c.vline(ex, yn - 5, yn - 3, red[4])
        c.px(ex - 1 if ex < 50 else ex + 1, yn - 4, kuro[0])

    # --------------------------------------------------------------------------
    # 4. Walkable 3/4 Curved Hinoki Plank Deck (橋面, x=0..95, y=y_north+1 .. y_south)
    # --------------------------------------------------------------------------
    for x in range(0, 96):
        yn = y_north(x)
        ys = y_south(x)
        # Stone threshold approach slabs at very outer ends (x=0..5 and x=90..95)
        if x <= 5 or x >= 90:
            c.px(x, yn, kuro[0])
            for y in range(yn + 1, ys):
                joint = x in (3, 92) or (y - yn) in (5, 10)
                c.px(x, y, flg[2] if joint else (ib[5] if y < yn + 8 else flg[4]))
            c.px(x, ys, kuro[0])
        else:
            # Transverse cypress bridge planks + raised wooden anti-slip cleats (suberidome)
            seam = (x % 3 == 0)
            cleat = (x % 6 == 2) and (12 <= x <= 38 or 57 <= x <= 83)
            near_crown = 36 <= x <= 59
            for y in range(yn + 1, ys):
                if seam:
                    col = wd[3] if y > yn + 3 else wd[2]
                elif cleat:
                    col = ced[6] if near_crown else ced[5]
                else:
                    if near_crown:
                        col = ced[5] if (x + y) % 5 != 0 else flw[4]
                    elif x < 48:
                        col = ced[4] if (x + y) % 4 != 0 else flw[4]
                    else:
                        col = flw[3] if (x + y) % 4 != 0 else ced[3]
                c.px(x, y, col)
            # Subtle shadow along north sill edge so back railing sits crisply on deck
            c.px(x, yn + 1, wd[3] if seam else ced[3])

    # --------------------------------------------------------------------------
    # 5. South (Front) Vermilion Railing (高欄) + Golden Bronze Giboshi Finials
    # --------------------------------------------------------------------------
    for x in range(5, 91):
        ys = y_south(x)
        # Top vermilion handrail (ys-5 .. ys-4)
        c.px(x, ys - 6, kuro[0])
        c.px(x, ys - 5, red[5] if 28 <= x <= 62 else red[4])
        c.px(x, ys - 4, red[3])
        # Balusters at x % 4 == 0 leaving curved deck planks peeking between rails!
        if x % 4 == 0:
            c.px(x, ys - 3, red[3])
            c.px(x, ys - 1, red[2])
        # Middle vermilion rail (ys-2)
        c.px(x, ys - 2, red[3])
        # Bottom vermilion sill (ys)
        c.px(x, ys, red[2])

    for ex in (4, 91):
        ys = y_south(ex)
        c.vline(ex, ys - 5, ys - 2, red[4])
        c.px(ex - 1 if ex < 50 else ex + 1, ys - 4, kuro[0])

    # South main posts & golden bronze Giboshi onion-bud finials!
    for px in post_xs:
        ys = y_south(px)
        c.rect(px - 1, ys - 6, px + 1, ys, red[3])
        c.vline(px - 1, ys - 6, ys, red[4])
        c.vline(px + 1, ys - 6, ys, kuro[0])
        draw_giboshi(c, px, ys - 6)

    return c


# ==============================================================================
# Entrypoint & Strict 1-Pass Verification
# ==============================================================================
def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("se-ogv2-bld-kabuki-za.png", (112, 112), build_kabuki_za),
        ("se-ogv2-bld-bugyosho.png", (112, 96), build_bugyosho),
        ("se-ogv2-bld-watchtower-hikeshi.png", (48, 112), build_watchtower_hikeshi),
        ("se-ogv2-bld-ryotei-river.png", (96, 96), build_ryotei_river),
        ("se-ogv2-bld-kusuri-tonya.png", (80, 96), build_kusuri_tonya),
        ("se-ogv2-bld-arched-drum-bridge.png", (96, 48), build_arched_drum_bridge),
    ]

    for filename, expected_size, builder in specs:
        canvas = builder()
        im = canvas.to_image()
        assert im.size == expected_size, f"{filename}: expected {expected_size}, got {im.size}"

        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")

        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        file_sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{filename:36s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} "
            f"pixel_sha256={rep.pixel_sha256} file_sha256={file_sha} [{status}]"
        )
        if not rep.ok:
            raise SystemExit(f"Verification failed for {filename}: {rep.errors}")


if __name__ == "__main__":
    main()
