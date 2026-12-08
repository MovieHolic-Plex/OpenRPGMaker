#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for Modern Objects 2000 — Batch c08_b03.

Batch c08_b03: 임원실·대표이사 집무실·접견실 10종
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
Perspective: Strict Form-Class A/B/C 3/4 top-down orthographic projection.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
            assert rgb != (0, 0, 0), "Pure black forbidden"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()


class Canvas:
    """Deterministic pixel-art RGBA canvas locked to fable-city.json."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[RGBA]] = [[(0, 0, 0, 0) for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def px_under(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y][x][3] == 0:
            self.buf[y][x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def rect_under(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_under(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_under(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.px_under(x, y, c)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def wood_deck_h(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        tones: list[RGBA],
        seed: int = 7,
    ) -> None:
        """Render rich horizontal wood grain top deck with warm top-left falloff."""
        w = max(1, x1 - x0)
        h = max(1, y1 - y0)
        for y in range(y0, y1 + 1):
            ry = (y - y0) / h
            for x in range(x0, x1 + 1):
                rx = (x - x0) / w
                light = 1.0 - (0.45 * rx + 0.35 * ry)
                grain = ((x * 3 + y * 11 + seed) % 9) / 9.0
                if (y - y0) in (2, 5) and ((x + y * 5 + seed) % 7 != 0):
                    col = tones[1]
                elif light > 0.78 and grain > 0.45:
                    col = tones[4]
                elif light > 0.52:
                    col = tones[3] if grain > 0.28 else tones[2]
                elif light > 0.28:
                    col = tones[2] if grain > 0.25 else tones[1]
                else:
                    col = tones[1]
                self.px(x, y, col)

    def wood_panel_v(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        tones: list[RGBA],
        seed: int = 3,
    ) -> None:
        """Render recessed beveled vertical-grain wood door/pedestal panel."""
        self.rect(x0, y0, x1, y1, tones[2])
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                g = (x * 13 + y * 3 + seed) % 11
                if x < (x0 + x1) // 2 and y < (y0 + y1) // 2 and g < 4:
                    self.px(x, y, tones[3])
                elif g in (0, 5):
                    self.px(x, y, tones[1])
                elif g == 8 and x < x1 - 1:
                    self.px(x, y, tones[3])
        self.hline(x0, x1, y0, tones[0])
        self.vline(x0, y0, y1, tones[0])
        self.hline(x0 + 1, x1, y1, tones[1])
        self.vline(x1, y0 + 1, y1, tones[1])
        if x1 - x0 >= 4 and y1 - y0 >= 3:
            self.hline(x0 + 1, x1 - 1, y0 + 1, tones[3])
            self.vline(x0 + 1, y0 + 1, y1 - 1, tones[3])

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# 1. mo2k-c08-exec-desk-ceo (4x2 = 64x32, Form-Class B)
#    Prestigious dark mahogany executive CEO desk with leather blotter,
#    slim ultrawide display, brass nameplate, and lamp
# ---------------------------------------------------------------------------
def gen_exec_desk_ceo() -> Image.Image:
    c = Canvas(64, 32)
    mah = [
        R["darkwood"][0],  # 0 outline #140c14
        R["maple"][1],     # 1 deep mahogany #4c1428
        R["cha"][2],       # 2 dark mahogany #5a2e33
        R["cha"][3],       # 3 mid mahogany #77423a
        R["cha"][4],       # 4 warm lit mahogany #95593f
        R["cha"][5],       # 5 polished highlight #b47a4c
        R["cha"][6],       # 6 lamp warm sheen #d0a068
    ]
    kuro = R["kuro"]
    yel = R["yellow"]
    stl = R["steel"]
    grn = R["green"]
    gls = R["glass"]

    # Opaque floor drop shadow (bottom-right projection)
    c.rect_under(4, 29, 62, 30, R["asphalt"][1])
    c.rect_under(5, 29, 61, 29, R["asphalt"][0])
    c.vline(62, 12, 30, R["asphalt"][1])

    # --- Heavy Double-Pedestal Mahogany Desk Body (strictly vertical x=2..61) ---
    # 8px 3/4 Top Deck: y=9..16
    c.box(2, 8, 61, 17, mah[0])
    c.wood_deck_h(3, 9, 60, 16, [mah[0], mah[2], mah[3], mah[4], mah[5]], seed=11)
    c.hline(3, 45, 9, mah[5])
    c.vline(3, 9, 15, mah[5])
    # Warm golden pool of light from right-hand banker's lamp onto mahogany top
    for y in range(10, 16):
        for x in range(46, 59):
            dist = math.hypot(x - 52.5, (y - 12.5) * 1.4)
            if dist < 3.6:
                c.px(x, y, mah[6])
            elif dist < 6.0 and (x + y) % 2 == 0:
                c.px(x, y, mah[5])

    # 1px front bullnose edge (y=17) + central brass inlay strip + 1px eave shadow (y=18)
    c.hline(3, 60, 17, mah[5])
    c.hline(4, 24, 17, mah[6])
    c.hline(19, 44, 17, yel[3])
    c.hline(21, 35, 17, yel[4])
    c.hline(3, 60, 18, mah[0])

    # Front elevation (y=19..28, x=3..60) — strictly vertical outer walls
    c.rect(3, 19, 60, 28, mah[1])
    c.vline(3, 19, 28, mah[0])
    c.vline(60, 19, 28, mah[0])
    c.hline(3, 60, 28, mah[0])

    # Left Mahogany Drawer Pedestal (x=4..18, y=19..27)
    c.rect(4, 19, 18, 27, mah[2])
    c.wood_panel_v(5, 19, 17, 22, [mah[0], mah[1], mah[2], mah[3], mah[4]], seed=2)
    c.wood_panel_v(5, 24, 17, 27, [mah[0], mah[1], mah[2], mah[3], mah[4]], seed=5)
    c.hline(4, 18, 23, mah[0])
    c.hline(10, 12, 21, yel[4])
    c.px(13, 21, yel[2])
    c.hline(10, 12, 25, yel[4])
    c.px(13, 25, yel[2])

    # Right Mahogany Drawer Pedestal (x=45..59, y=19..27)
    c.rect(45, 19, 59, 27, mah[1])
    c.wood_panel_v(46, 19, 58, 22, [mah[0], mah[1], mah[2], mah[2], mah[3]], seed=8)
    c.wood_panel_v(46, 24, 58, 27, [mah[0], mah[1], mah[2], mah[2], mah[3]], seed=13)
    c.hline(45, 59, 23, mah[0])
    c.hline(51, 53, 21, yel[3])
    c.px(50, 21, yel[4])
    c.hline(51, 53, 25, yel[3])
    c.px(50, 25, yel[4])

    # Center Recessed Modesty Panel (x=19..44, y=19..27)
    c.vline(19, 19, 28, mah[0])
    c.vline(44, 19, 28, mah[0])
    c.rect(20, 19, 43, 27, mah[1])
    c.hline(20, 43, 19, mah[0])
    c.wood_panel_v(21, 20, 31, 26, [mah[0], mah[1], mah[2], mah[3], mah[4]], seed=19)
    c.wood_panel_v(32, 20, 42, 26, [mah[0], mah[1], mah[2], mah[3], mah[4]], seed=23)
    c.box(22, 21, 41, 25, yel[1])
    c.hline(22, 34, 21, yel[3])
    c.vline(22, 21, 24, yel[3])

    # Molded mahogany plinth feet (y=28..29)
    c.rect(3, 28, 18, 29, mah[1])
    c.hline(4, 17, 28, mah[3])
    c.box(3, 28, 18, 29, mah[0])
    c.rect(45, 28, 60, 29, mah[1])
    c.hline(46, 59, 28, mah[2])
    c.box(45, 28, 60, 29, mah[0])

    # --- Left Wing Executive Document Dossier & Fountain Pen (x=7..15, y=10..12) ---
    c.rect(8, 10, 14, 12, R["navy"][1])
    c.hline(9, 13, 10, R["cream"][5])
    c.hline(9, 12, 11, R["cream"][6])
    c.px(13, 11, R["red"][3])            # signature seal tab

    # --- Charcoal Leather Inlaid Blotter Pad (x=19..44, y=11..15) ---
    c.rect(19, 11, 44, 15, kuro[2])
    c.hline(19, 44, 11, kuro[3])
    c.vline(19, 11, 15, kuro[3])
    c.hline(19, 44, 15, kuro[0])
    for bx, by in ((19, 11), (44, 11), (19, 15), (44, 15)):
        c.px(bx, by, yel[3])
    # Slim executive keyboard & mouse on blotter
    c.rect(25, 13, 36, 14, kuro[1])
    c.hline(26, 35, 13, stl[4])
    for kx in range(26, 36, 2):
        c.px(kx, 14, stl[3])
    c.rect(39, 13, 40, 14, kuro[4])
    # Gold fountain pen in stand at left of blotter
    c.px(21, 13, yel[3])
    c.px(21, 12, yel[4])
    c.px(20, 11, yel[5])

    # --- Slim 21:9 Ultrawide Executive Monitor (Class B: 1px slim bezel!) ---
    # Rises cleanly at x=19..44 (26px wide!), y=2..9
    c.hline(28, 35, 11, stl[4])
    c.hline(29, 34, 11, stl[5])
    c.hline(28, 35, 12, kuro[1])
    c.rect(31, 9, 32, 10, stl[3])
    c.px(31, 9, stl[5])

    c.box(19, 2, 44, 9, kuro[0])
    c.hline(20, 43, 2, kuro[4])  # 1px ultra-slim top bezel sheen
    c.vline(19, 2, 8, kuro[3])
    # Ultrawide screen content (x=20..43, y=3..8): dual-pane CEO dashboard
    c.rect(20, 3, 43, 8, gls[0])
    c.rect(20, 3, 25, 8, R["navy"][1])
    c.hline(21, 24, 4, gls[5])
    c.hline(21, 23, 6, yel[4])
    c.hline(21, 24, 7, grn[4])
    # Revenue growth chart on main pane
    c.hline(27, 35, 3, gls[4])
    c.line(27, 7, 31, 6, grn[3])
    c.line(31, 6, 34, 7, grn[3])
    c.line(34, 7, 38, 4, grn[4])
    c.line(38, 4, 42, 3, grn[5])
    c.hline(36, 42, 7, gls[1])
    c.hline(38, 42, 6, gls[2])
    c.hline(40, 42, 5, gls[2])
    c.px(31, 9, stl[5])

    # --- Polished Brass CEO Nameplate (x=5..15, y=13..15) ---
    c.rect(5, 13, 15, 15, yel[2])
    c.hline(5, 15, 13, yel[4])
    c.hline(6, 11, 13, yel[5])
    c.hline(5, 15, 15, yel[0])
    c.vline(5, 13, 15, yel[3])
    c.vline(15, 13, 15, yel[0])
    for nx in (7, 9, 11, 13):
        c.px(nx, 14, yel[0])

    # --- Classic Brass & Emerald Banker's Desk Lamp (x=48..57, y=3..13) ---
    c.hline(50, 55, 13, yel[1])
    c.hline(50, 54, 12, yel[3])
    c.hline(51, 53, 12, yel[4])
    c.vline(52, 7, 11, yel[4])
    c.vline(53, 7, 11, yel[2])
    c.box(48, 3, 57, 7, grn[0])
    c.rect(49, 4, 56, 6, grn[2])
    c.hline(49, 55, 4, grn[4])
    c.hline(50, 53, 4, grn[5])
    c.px(51, 4, R["white"][6])
    c.hline(49, 56, 5, grn[3])
    c.hline(49, 56, 7, yel[4])

    return c.to_image()


# ---------------------------------------------------------------------------
# 2. mo2k-c08-exec-chair-leath (2x2 = 32x32, Form-Class C)
#    Plush high-back tufted charcoal-leather executive swivel armchair
#    with polished aluminum armrests and base
# ---------------------------------------------------------------------------
def gen_exec_chair_leath() -> Image.Image:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    ibu = R["ibushi"]
    stl = R["steel"]

    # Elliptical opaque ground shadow
    c.ellipse_under(16.0, 28.5, 10.2, 2.2, R["asphalt"][1])
    c.ellipse_under(16.0, 28.5, 6.8, 1.3, R["asphalt"][0])

    # --- 5-Star Polished Aluminum Caster Base (Class C depth offset) ---
    # Rear-left & rear-right aluminum spokes (higher y=25..26, shaded steel)
    c.line(15, 25, 9, 26, stl[4])
    c.line(15, 26, 9, 27, kuro[0])
    c.line(16, 25, 22, 26, stl[3])
    c.line(16, 26, 22, 27, kuro[0])
    c.rect(8, 26, 9, 27, kuro[1])        # rear-left caster
    c.px(8, 26, stl[3])
    c.rect(22, 26, 23, 27, kuro[0])      # rear-right caster
    c.px(22, 26, stl[2])

    # Center pneumatic column & swivel mechanism
    c.rect(14, 23, 17, 25, kuro[1])
    c.rect(15, 23, 16, 26, stl[3])
    c.vline(15, 23, 26, stl[5])

    # Front-left, front-right & front-center polished aluminum spokes
    c.line(15, 25, 7, 27, stl[6])
    c.line(15, 26, 7, 28, stl[4])
    c.line(16, 25, 24, 27, stl[5])
    c.line(16, 26, 24, 28, stl[3])
    c.rect(15, 26, 16, 27, stl[6])       # foreshortened center spoke
    # Front 3 dual-wheel casters
    for cx, cy in ((6, 28), (15, 28), (24, 28)):
        c.rect(cx, cy, cx + 1, cy + 1, kuro[0])
        c.px(cx, cy, stl[4])

    # --- Plush High-Back Charcoal Leather Body (3/4 front-facing) ---
    # Headrest cushion (x=9..22, y=2..7)
    c.rect(9, 2, 22, 7, kuro[2])
    c.box(9, 2, 22, 7, kuro[0])
    c.px(9, 2, (0, 0, 0, 0))
    c.px(22, 2, (0, 0, 0, 0))
    c.px(10, 2, kuro[0])
    c.px(21, 2, kuro[0])
    c.hline(11, 20, 2, kuro[0])
    c.hline(10, 19, 3, kuro[4])
    c.hline(11, 16, 3, kuro[5])
    c.hline(10, 21, 4, kuro[3])
    c.hline(11, 17, 4, kuro[4])
    c.hline(10, 21, 7, kuro[0])

    # High tufted backrest (x=8..23, y=8..17)
    c.rect(8, 8, 23, 17, kuro[2])
    c.vline(8, 8, 17, kuro[0])
    c.vline(23, 8, 17, kuro[0])
    # Contoured side lumbar bolsters
    c.rect(9, 8, 10, 16, kuro[3])
    c.vline(9, 8, 15, kuro[4])
    c.rect(21, 8, 22, 16, kuro[1])
    c.vline(11, 8, 16, kuro[1])
    c.vline(20, 8, 16, kuro[0])

    # Inner tufted leather panel (x=12..19, y=8..16)
    c.rect(12, 8, 19, 16, ibu[1])
    for bx, by in ((14, 10), (17, 10), (14, 14), (17, 14)):
        c.rect(bx - 1, by - 1, bx, by, kuro[3])
        c.px(bx - 1, by - 1, kuro[4])
        c.px(bx, by, kuro[0])
        c.px(bx + 1, by, kuro[1])
    c.hline(12, 19, 12, kuro[1])

    # --- Seat Cushion (x=7..24, y=17..22: 4px 3/4 seat top + 2px front waterfall lip) ---
    c.box(7, 17, 24, 22, kuro[0])
    c.rect(8, 17, 23, 20, kuro[3])
    c.hline(8, 21, 17, kuro[1])
    c.hline(8, 22, 18, kuro[4])
    c.hline(9, 18, 19, kuro[4])
    c.hline(9, 15, 18, kuro[5])
    c.hline(8, 23, 20, kuro[4])
    c.hline(8, 23, 21, kuro[1])
    c.hline(8, 23, 22, kuro[0])
    # Aluminum side seat-frame accents
    c.px(8, 21, stl[5])
    c.px(23, 21, stl[4])

    # --- Polished Aluminum Loop Armrests with Padded Leather Tops ---
    c.rect(5, 13, 7, 14, kuro[4])
    c.px(5, 13, kuro[5])
    c.hline(5, 7, 12, kuro[0])
    c.vline(4, 13, 19, kuro[0])
    c.vline(5, 15, 20, stl[6])
    c.vline(6, 15, 20, stl[3])
    c.hline(5, 7, 20, stl[5])
    c.hline(5, 7, 21, kuro[0])

    c.rect(24, 13, 26, 14, kuro[3])
    c.px(24, 13, kuro[4])
    c.hline(24, 26, 12, kuro[0])
    c.vline(27, 13, 19, kuro[0])
    c.vline(25, 15, 20, stl[5])
    c.vline(26, 15, 20, stl[2])
    c.hline(24, 26, 20, stl[4])
    c.hline(24, 26, 21, kuro[0])

    return c.to_image()


# ---------------------------------------------------------------------------
# 3. mo2k-c08-exec-credenza (3x2 = 48x32, Form-Class A)
#    Low walnut executive credenza cabinet displaying gold company awards,
#    framed diploma, and brass table lamp
# ---------------------------------------------------------------------------
def gen_exec_credenza() -> Image.Image:
    c = Canvas(48, 32)
    wal = [
        R["darkwood"][0],  # 0 outline
        R["darkwood"][2],  # 1 deep walnut
        R["wood"][2],      # 2 dark walnut
        R["wood"][3],      # 3 mid walnut
        R["wood"][4],      # 4 lit walnut
        R["wood"][5],      # 5 warm walnut top
        R["cedar"][5],     # 6 front bevel highlight
    ]
    yel = R["yellow"]
    crm = R["cream"]
    gls = R["glass"]

    # Ground shadow
    c.rect_under(3, 29, 46, 30, R["asphalt"][1])
    c.rect_under(4, 29, 45, 29, R["asphalt"][0])
    c.vline(46, 13, 30, R["asphalt"][1])

    # --- Class A Walnut Credenza Cabinet (strictly vertical walls x=2..45) ---
    # 6px parallel rectangular 3/4 walnut top deck (y=10..15)
    c.box(2, 9, 45, 16, wal[0])
    c.wood_deck_h(3, 10, 44, 15, [wal[0], wal[2], wal[3], wal[4], wal[5]], seed=4)
    c.hline(3, 34, 10, wal[5])
    for y in range(11, 16):
        for x in range(34, 44):
            if math.hypot(x - 39.0, (y - 13.0) * 1.3) < 4.5:
                c.px(x, y, wal[6])

    # Contact shadows for tabletop items on walnut deck
    c.hline(7, 11, 14, wal[1])
    c.hline(13, 17, 14, wal[1])
    c.hline(19, 32, 13, wal[1])
    c.hline(37, 42, 14, wal[2])

    # 1px front bevel edge (y=16) + 1px dark eave shadow (y=17)
    c.hline(3, 44, 16, wal[6])
    c.hline(3, 44, 17, wal[0])

    # Front 3-door cabinet facade (y=18..27, x=2..45)
    c.rect(2, 18, 45, 27, wal[1])
    c.vline(2, 18, 27, wal[0])
    c.vline(45, 18, 27, wal[0])
    c.hline(2, 45, 27, wal[0])

    c.wood_panel_v(4, 18, 15, 26, [wal[0], wal[1], wal[2], wal[3], wal[4]], seed=3)
    c.wood_panel_v(18, 18, 29, 26, [wal[0], wal[1], wal[2], wal[3], wal[4]], seed=9)
    c.wood_panel_v(32, 18, 43, 26, [wal[0], wal[1], wal[2], wal[3], wal[4]], seed=15)
    c.vline(16, 18, 27, wal[0])
    c.vline(17, 18, 27, wal[2])
    c.vline(30, 18, 27, wal[0])
    c.vline(31, 18, 27, wal[2])

    for hx in (8, 22, 36):
        c.hline(hx, hx + 3, 20, yel[4])
        c.px(hx + 3, 20, yel[2])
        c.hline(hx, hx + 3, 21, wal[0])

    # Brass-tipped walnut plinth legs (y=28..29)
    for lx in (4, 23, 42):
        c.rect(lx, 28, lx + 1, 28, wal[2])
        c.rect(lx, 29, lx + 1, 29, yel[3])
        c.px(lx - 1, 28, wal[0])
        c.px(lx + 2, 28, wal[0])

    # --- Display Items on Top Deck ---
    # 1) Gold Star/Chalice Company Trophy (x=6..11, y=3..13)
    c.rect(7, 11, 10, 13, R["kuro"][1])
    c.hline(7, 10, 11, R["kuro"][3])
    c.hline(8, 9, 12, yel[4])
    c.rect(8, 9, 9, 10, yel[3])
    c.rect(7, 5, 10, 8, yel[3])
    c.vline(7, 5, 7, yel[4])
    c.px(8, 4, yel[5])
    c.px(9, 4, yel[4])
    c.px(8, 5, R["white"][6])
    c.vline(6, 5, 6, yel[4])
    c.vline(11, 5, 6, yel[2])

    # 2) Crystal & Gold Obelisk Award (x=13..16, y=6..13)
    c.rect(13, 12, 16, 13, yel[2])
    c.hline(13, 15, 12, yel[4])
    c.rect(14, 7, 15, 11, gls[4])
    c.vline(14, 7, 11, gls[6])
    c.px(14, 6, R["white"][6])
    c.px(15, 9, yel[4])

    # 3) Framed Diploma / Corporate Charter (x=19..31, y=2..12)
    c.box(19, 2, 31, 12, wal[0])
    c.hline(20, 30, 2, wal[5])
    c.box(20, 3, 30, 11, yel[2])
    c.hline(20, 29, 3, yel[4])
    c.rect(21, 4, 29, 10, crm[6])
    c.hline(23, 27, 5, wal[2])
    c.hline(22, 28, 7, crm[2])
    c.hline(22, 26, 8, crm[2])
    c.hline(22, 25, 9, crm[3])
    c.rect(27, 8, 28, 9, R["red"][3])
    c.px(27, 10, yel[3])

    # 4) Brass Table Lamp with Pleated Cream Shade (x=35..43, y=2..13)
    c.hline(37, 41, 13, yel[1])
    c.hline(37, 40, 12, yel[4])
    c.px(41, 12, yel[2])
    c.vline(39, 8, 11, yel[4])
    c.vline(40, 8, 11, yel[2])
    c.box(35, 2, 43, 7, crm[1])
    c.rect(36, 3, 42, 6, crm[5])
    c.rect(36, 3, 39, 6, crm[6])
    for sx in (37, 39, 41):
        c.vline(sx, 3, 6, crm[4] if sx < 40 else crm[3])
    c.hline(36, 42, 7, yel[4])

    return c.to_image()


# ---------------------------------------------------------------------------
# 4. mo2k-c08-exec-sofa-set (4x2 = 64x32, Form-Class A)
#    Formal dark-leather 3-seat executive reception sofa paired with a
#    smoked-glass coffee table and tea service
# ---------------------------------------------------------------------------
def gen_exec_sofa_set() -> Image.Image:
    c = Canvas(64, 32)
    kuro = R["kuro"]
    ibu = R["ibushi"]
    wal = R["wood"]
    dwal = R["darkwood"]
    til = R["tile"]
    gls = R["glass"]
    stl = R["steel"]
    wht = R["white"]
    yel = R["yellow"]

    # Sofa ground shadow
    c.rect_under(4, 20, 61, 21, R["asphalt"][1])

    # --- Upper Volume: Formal 3-Seat Dark-Leather Tuxedo Sofa (x=3..60, y=1..20) ---
    # Strictly vertical outer box arms (x=3..8 and x=55..60)
    # 5px deep 3/4 backrest top deck (y=1..5, x=4..59)
    c.box(3, 1, 60, 19, kuro[0])
    c.rect(4, 2, 59, 5, kuro[3])
    c.hline(4, 58, 2, kuro[4])
    c.hline(5, 36, 3, kuro[4])
    c.hline(6, 22, 2, kuro[5])
    # 3 cushion division seams on backrest
    for sx in (24, 39):
        c.vline(sx, 2, 11, kuro[0])
        c.vline(sx + 1, 2, 10, kuro[4])

    # 1px backrest front piping edge (y=6) + tufted front backrest face (y=7..11)
    c.hline(9, 54, 6, kuro[4])
    c.rect(9, 7, 54, 11, ibu[1])
    for sx in (24, 39):
        c.vline(sx, 7, 11, kuro[0])
    c.hline(9, 54, 11, kuro[0])
    for tx in (14, 19, 29, 34, 44, 49):
        c.px(tx - 1, 8, kuro[4])
        c.px(tx, 9, kuro[0])

    # 3 Tailored Seat Cushions: 5px 3/4 seat top deck (y=12..16) + front boxing (y=17..19)
    c.rect(9, 12, 54, 16, kuro[3])
    c.hline(9, 54, 12, kuro[1])
    for sx in (24, 39):
        c.vline(sx, 12, 18, kuro[0])
    for cx0, cx1 in ((10, 23), (25, 38), (40, 53)):
        c.rect(cx0, 13, cx1 - 2, 15, kuro[4])
        c.hline(cx0 + 1, cx0 + 6, 13, kuro[5])
        c.hline(cx0, cx1, 16, kuro[4])
    c.rect(9, 17, 54, 18, kuro[1])
    for sx in (24, 39):
        c.vline(sx, 17, 18, kuro[0])
    c.hline(4, 59, 19, wal[2])
    c.hline(5, 30, 19, wal[3])
    for fx in (5, 23, 40, 57):
        c.rect(fx, 20, fx + 1, 20, stl[4])

    # Left & Right Squared Box Armrests (Class A: 5px flat 3/4 arm top y=5..9 + front y=10..18)
    for ax0, ax1, is_left in ((3, 8, True), (55, 60, False)):
        c.box(ax0, 5, ax1, 19, kuro[0])
        c.rect(ax0 + 1, 6, ax1 - 1, 9, kuro[4] if is_left else kuro[3])
        c.hline(ax0 + 1, ax1 - 1, 6, kuro[5] if is_left else kuro[4])
        c.hline(ax0 + 1, ax1 - 1, 10, kuro[5] if is_left else kuro[4])
        c.rect(ax0 + 1, 11, ax1 - 1, 18, kuro[2] if is_left else kuro[1])
        c.vline(ax0 + 1, 11, 17, kuro[3] if is_left else kuro[2])
        c.hline(ax0 + 1, ax1 - 1, 19, wal[3] if is_left else wal[2])

    # --- Foreground Volume: Smoked-Glass Coffee Table (x=13..50, y=17..30, Class A) ---
    c.rect_under(14, 29, 51, 31, R["asphalt"][1])
    c.rect_under(15, 29, 50, 30, R["asphalt"][0])

    # 7px deep 3/4 rectangular tabletop (y=17..23, strictly vertical sides x=13..50)
    c.box(13, 17, 50, 24, dwal[0])
    c.rect(14, 18, 49, 23, wal[4])
    c.hline(14, 49, 18, wal[5])
    c.vline(14, 18, 23, wal[5])
    # Recessed Smoked-Glass Panel (x=16..47, y=18..22)
    c.rect(16, 18, 47, 22, til[0])
    c.rect(17, 19, 46, 22, til[1])
    for gx, gy in ((18, 22), (19, 21), (20, 20), (21, 19), (41, 22), (42, 21), (43, 20), (44, 19)):
        c.px(gx, gy, til[3])
    for gx, gy in ((19, 22), (20, 21), (21, 20), (22, 19)):
        c.px(gx, gy, gls[5])

    # 1px bright front tabletop rim (y=24) + 1px under-table eave shadow (y=25)
    c.hline(14, 49, 24, wal[6])
    c.hline(17, 46, 24, stl[5])
    c.hline(13, 50, 25, dwal[0])

    # Vertical legs & lower walnut magazine shelf (y=26..29)
    c.rect(13, 26, 15, 29, wal[3])
    c.vline(13, 26, 29, dwal[0])
    c.vline(15, 26, 29, dwal[0])
    c.rect(48, 26, 50, 29, wal[2])
    c.vline(48, 26, 29, dwal[0])
    c.vline(50, 26, 29, dwal[0])
    c.hline(16, 47, 27, dwal[3])
    c.hline(16, 47, 28, dwal[0])
    c.hline(19, 25, 26, R["cream"][5])
    c.hline(20, 24, 26, R["navy"][3])

    # --- Distinct 3-Piece Porcelain VIP Tea Service on Walnut Tray (x=22..41, y=15..21) ---
    c.box(22, 18, 41, 21, dwal[0])
    c.rect(23, 19, 40, 20, dwal[3])
    c.hline(23, 40, 18, wal[5])

    # Center Porcelain Teapot (x=30..33, y=15..20) — separated clearly from both cups!
    c.rect(30, 16, 33, 19, wht[5])
    c.vline(30, 16, 19, wht[6])
    c.vline(33, 17, 19, wht[3])
    c.hline(30, 33, 20, wht[2])
    c.hline(31, 32, 15, yel[4])          # gold lid & knob
    c.px(29, 17, wht[6])                 # teapot spout left
    c.px(34, 17, wht[3])                 # teapot handle right
    c.px(34, 18, wht[2])

    # Left Teacup (x=24..26) & Right Teacup (x=37..39)
    for cx in (24, 37):
        c.hline(cx, cx + 2, 20, wht[3])  # saucer
        c.rect(cx, 18, cx + 2, 19, wht[6])
        c.px(cx + 2, 19, wht[3])
        c.px(cx + 1, 18, R["orange"][3]) # amber tea inside cup

    return c.to_image()


# ---------------------------------------------------------------------------
# 5. mo2k-c08-exec-bookcase (3x3 = 48x48, Form-Class A)
#    Tall dark-walnut executive glass-front bookcase filled with
#    leather-bound reference volumes, globe, and folders
# ---------------------------------------------------------------------------
def gen_exec_bookcase() -> Image.Image:
    c = Canvas(48, 48)
    wal = [
        R["darkwood"][0],  # 0 outline
        R["darkwood"][1],  # 1 deep interior shadow
        R["darkwood"][3],  # 2 dark walnut
        R["wood"][3],      # 3 mid walnut
        R["wood"][4],      # 4 lit walnut
        R["wood"][5],      # 5 bright walnut
        R["cedar"][5],     # 6 cornice highlight
    ]
    yel = R["yellow"]
    gls = R["glass"]
    red = R["red"]
    nav = R["navy"]
    flw = R["floorwood"]
    fol = R["foliage"]
    crm = R["cream"]

    # Ground shadow
    c.rect_under(3, 45, 46, 46, R["asphalt"][1])
    c.rect_under(4, 45, 45, 45, R["asphalt"][0])
    c.vline(46, 5, 46, R["asphalt"][1])

    # --- Strictly Vertical Outer Bookcase Body (x=2..45, y=1..45) ---
    # 7px parallel rectangular 3/4 walnut crown top deck (y=1..7)
    c.box(2, 1, 45, 8, wal[0])
    c.wood_deck_h(3, 2, 44, 7, [wal[0], wal[2], wal[3], wal[4], wal[5]], seed=17)
    c.hline(3, 38, 2, wal[5])
    c.vline(3, 2, 7, wal[5])
    # 1px bright cornice edge (y=8) + 2px molded cornice eave shadow (y=9..10)
    c.hline(3, 44, 8, wal[6])
    c.hline(2, 45, 9, wal[0])
    c.hline(3, 44, 10, wal[2])
    c.vline(2, 9, 45, wal[0])
    c.vline(45, 9, 45, wal[0])

    # Main walnut frame (y=11..45)
    c.rect(3, 11, 44, 44, wal[2])
    c.vline(3, 11, 44, wal[4])
    c.vline(4, 11, 35, wal[3])
    c.vline(43, 11, 35, wal[2])
    c.vline(44, 11, 44, wal[1])

    # 3 Upper Glass-Front Bays: Bay1 x=5..16, Bay2 x=18..29, Bay3 x=31..42 (y=11..34)
    bays = [(5, 16), (18, 29), (31, 42)]
    for bx0, bx1 in bays:
        c.rect(bx0, 11, bx1, 34, wal[1])
        c.hline(bx0, bx1, 19, wal[4])
        c.hline(bx0, bx1, 20, wal[0])
        c.hline(bx0, bx1, 27, wal[4])
        c.hline(bx0, bx1, 28, wal[0])

    for mx in (17, 30):
        c.vline(mx, 11, 44, wal[3])
        c.vline(mx, 35, 44, wal[0])

    def draw_books(x_start: int, x_end: int, y_bot: int, specs: list[tuple[int, int, list[RGBA], bool]]) -> None:
        cur = x_start
        for bw, bh, ramp, gold_dot in specs:
            if cur + bw - 1 > x_end:
                break
            yt = y_bot - bh + 1
            c.rect(cur, yt, cur + bw - 1, y_bot, ramp[2])
            c.vline(cur, yt, y_bot, ramp[3])
            if bw >= 2:
                c.vline(cur + bw - 1, yt, y_bot, ramp[1])
            c.px(cur, yt, crm[5])
            if gold_dot and bh >= 5:
                c.px(cur, yt + 2, yel[4])
            cur += bw

    # --- Tier 1 (y=12..18): Law volumes & Brass Globe in center bay ---
    draw_books(6, 15, 18, [
        (2, 6, red, True), (2, 7, nav, True), (2, 5, flw, True), (2, 7, red, True), (2, 6, fol, False),
    ])
    c.hline(20, 24, 18, yel[3])
    c.px(22, 17, yel[4])
    c.ellipse(22.0, 14.5, 2.2, 2.2, R["blue"][3])
    c.px(21, 13, R["blue"][5])
    c.px(22, 14, fol[4])
    c.px(21, 15, fol[3])
    c.px(23, 14, fol[4])
    for gx, gy in ((22, 12), (24, 13), (24, 15), (23, 16)):
        c.px(gx, gy, yel[4])
    draw_books(26, 28, 18, [(1, 6, flw, False), (2, 7, red, True)])
    draw_books(32, 41, 18, [
        (2, 7, nav, True), (2, 6, nav, True), (2, 5, flw, False), (2, 7, red, True), (2, 6, red, True),
    ])

    # --- Tier 2 (y=21..26): Ring Binders, Folders & Reference Volumes ---
    for bx, col in ((6, nav[2]), (8, nav[3]), (10, R["kuro"][3]), (12, nav[2]), (14, red[2])):
        c.rect(bx, 21, bx + 1, 26, col)
        c.px(bx, 22, R["white"][5])
        c.px(bx, 25, yel[3])
    c.hline(19, 23, 26, crm[4])
    c.hline(19, 23, 25, nav[3])
    c.hline(19, 22, 24, crm[5])
    c.rect(20, 22, 21, 23, yel[4])
    draw_books(24, 28, 26, [(2, 5, flw, True), (3, 6, red, True)])
    draw_books(32, 41, 26, [
        (2, 6, R["cha"], False), (2, 6, R["cha"], False), (2, 5, fol, True), (2, 6, nav, True), (2, 5, red, False),
    ])

    # --- Tier 3 (y=29..34): Varied Upright Corporate Ledgers & Folios ---
    draw_books(6, 15, 34, [
        (2, 6, flw, True), (2, 5, red, False), (2, 6, nav, True), (2, 6, nav, True), (2, 5, flw, True),
    ])
    draw_books(19, 28, 34, [
        (2, 6, nav, True), (2, 5, flw, False), (2, 6, red, True), (2, 6, red, True), (2, 5, fol, True),
    ])
    draw_books(32, 41, 34, [
        (2, 6, red, True), (2, 5, red, False), (2, 6, nav, True), (2, 5, flw, True), (2, 6, fol, True),
    ])

    # --- Glass Front Door Frames, Crisp Glass Glints & Brass Knobs ---
    for bx0, bx1 in bays:
        c.box(bx0, 11, bx1, 34, wal[3])
        # Subtle glass edge highlight on left inner pane + crisp diagonal specular streaks
        c.vline(bx0 + 1, 12, 33, gls[2])
        for d in range(4):
            c.px(bx0 + 2 + d, 12 + d, gls[5])
            c.px(bx0 + 4 + d, 21 + d, gls[5])
        c.px(bx0 + 2, 12, gls[6])
    c.px(15, 23, yel[4])
    c.px(19, 23, yel[4])
    c.px(32, 23, yel[4])

    # Waist molding ledge at y=35
    c.hline(3, 44, 35, wal[5])
    c.hline(3, 44, 36, wal[0])

    # --- Lower Closed Walnut Credenza Doors (y=37..43) ---
    c.wood_panel_v(5, 37, 16, 43, [wal[0], wal[1], wal[2], wal[3], wal[4]], seed=21)
    c.wood_panel_v(18, 37, 29, 43, [wal[0], wal[1], wal[2], wal[3], wal[4]], seed=25)
    c.wood_panel_v(31, 37, 42, 43, [wal[0], wal[1], wal[2], wal[3], wal[4]], seed=29)
    c.px(14, 39, yel[4])
    c.px(20, 39, yel[4])
    c.px(33, 39, yel[4])

    c.hline(3, 44, 44, wal[3])
    c.hline(2, 45, 45, wal[0])

    return c.to_image()


# ---------------------------------------------------------------------------
# 6. mo2k-c08-office-safe-box (2x2 = 32x32, Form-Class A)
#    Heavy slate-steel corporate fireproof safe with digital keypad,
#    brushed handle wheel, and bolted base
# ---------------------------------------------------------------------------
def gen_office_safe_box() -> Image.Image:
    c = Canvas(32, 32)
    stl = R["steel"]
    kaw = R["kawara"]
    kuro = R["kuro"]
    yel = R["yellow"]
    tel = R["teal"]
    grn = R["green"]

    # Ground shadow
    c.rect_under(3, 29, 30, 30, R["asphalt"][1])
    c.rect_under(4, 29, 29, 29, R["asphalt"][0])
    c.vline(29, 6, 29, R["asphalt"][1])

    # --- Class A Heavy Slate-Steel Cube (strictly vertical walls x=3..28) ---
    # 7px parallel rectangular 3/4 top armor plate (y=2..8)
    c.box(3, 2, 28, 9, kuro[0])
    for y in range(3, 9):
        for x in range(4, 28):
            tone = kaw[4] if (x + y < 18) else (kaw[3] if x < 23 else stl[2])
            if (x * 5 + y * 3) % 11 == 0:
                tone = stl[4] if x < 18 else kaw[2]
            c.px(x, y, tone)
    c.hline(4, 25, 3, stl[5])
    c.vline(4, 3, 8, stl[5])
    for rx, ry in ((5, 4), (26, 4), (5, 7), (26, 7)):
        c.px(rx, ry, stl[6])

    # 1px bright chamfered steel front edge (y=9) + 1px heavy recess shadow (y=10)
    c.hline(4, 27, 9, stl[5])
    c.hline(4, 16, 9, stl[6])
    c.hline(3, 28, 10, kuro[0])

    # --- Armored Front Chassis & Recessed Vault Door (y=11..26, x=3..28) ---
    c.rect(3, 11, 28, 26, stl[2])
    c.vline(3, 11, 26, kuro[0])
    c.vline(4, 11, 26, stl[4])
    c.vline(5, 11, 26, kaw[3])
    c.vline(27, 11, 26, stl[1])
    c.vline(28, 11, 26, kuro[0])

    c.box(6, 11, 25, 25, kuro[0])
    c.rect(7, 12, 24, 24, kaw[3])
    c.hline(7, 24, 12, stl[4])
    c.vline(7, 12, 24, stl[4])
    c.vline(24, 12, 24, stl[1])
    c.hline(7, 24, 24, stl[1])

    # Fireproof rating manufacturer badge plate (top-left of door x=8..11, y=13)
    c.hline(8, 11, 13, R["red"][2])
    c.px(8, 13, stl[6])

    # Twin heavy external barrel hinges on right side (x=25..27)
    for hy in (12, 21):
        c.rect(25, hy, 27, hy + 3, stl[2])
        c.vline(25, hy, hy + 3, stl[5])
        c.vline(26, hy, hy + 3, stl[4])
        c.hline(25, 27, hy, kuro[0])
        c.hline(25, 27, hy + 3, kuro[0])

    # --- Brushed 3-Spoke Vault Handle Wheel (x=8..13, y=15..20) ---
    c.rect(9, 16, 13, 20, kuro[1])       # circular recess shadow
    c.px(10, 15, stl[6])                 # top wheel rim & spoke
    c.px(11, 15, stl[5])
    c.px(8, 17, stl[6])                  # left spoke
    c.px(8, 18, stl[5])
    c.px(13, 17, stl[5])                 # right spoke
    c.px(13, 18, stl[3])
    c.px(10, 20, stl[4])                 # bottom rim
    c.px(11, 20, stl[3])
    c.px(9, 16, stl[5])
    c.px(12, 16, stl[4])
    c.px(9, 19, stl[4])
    c.px(12, 19, stl[2])
    c.rect(10, 17, 11, 18, R["white"][6])  # bright center hub
    c.px(11, 18, stl[5])
    # Brass keyhole escutcheon below wheel
    c.rect(10, 22, 11, 23, yel[3])
    c.px(10, 22, yel[4])

    # --- Digital Keypad & Glowing LCD Module (x=15..23, y=13..21) ---
    c.rect(15, 13, 23, 21, kuro[0])
    c.rect(16, 14, 22, 15, tel[1])
    c.hline(16, 20, 14, tel[4])
    c.px(17, 14, tel[5])
    c.px(22, 14, grn[4])
    for ky in (17, 19, 20):
        for kx in (16, 19, 22):
            c.px(kx, ky, stl[6] if ky < 20 else stl[4])

    # --- Bolted Heavy Base Flange (y=26..28, x=2..29) ---
    c.box(2, 26, 29, 28, kuro[0])
    c.hline(3, 28, 27, stl[3])
    c.hline(3, 18, 27, stl[4])
    for bx in (4, 11, 20, 27):
        c.px(bx, 27, R["white"][5])
        c.px(bx, 28, stl[4])

    return c.to_image()


# ---------------------------------------------------------------------------
# 7. mo2k-c08-flag-stand-corp (1x3 = 16x48, Form-Class C)
#    Polished brass indoor corporate flagpole stand draping a deep navy
#    company banner with gold finial
# ---------------------------------------------------------------------------
def gen_flag_stand_corp() -> Image.Image:
    c = Canvas(16, 48)
    yel = R["yellow"]
    nav = R["navy"]

    # Elliptical floor shadow
    c.ellipse_under(8.5, 44.8, 5.2, 1.8, R["asphalt"][1])
    c.ellipse_under(8.0, 44.8, 3.5, 1.1, R["asphalt"][0])

    # --- Domed 3/4 Elliptical Brass Pedestal Base (x=3..12, y=40..45) ---
    c.ellipse(7.5, 42.6, 4.6, 2.3, yel[0])
    c.ellipse(7.5, 42.2, 3.9, 1.7, yel[2])
    c.ellipse(7.0, 41.7, 2.9, 1.1, yel[4])
    c.px(6, 41, yel[5])
    c.px(7, 41, R["white"][6])
    c.rect(6, 39, 9, 41, yel[2])
    c.vline(7, 39, 41, yel[4])
    c.px(5, 40, yel[0])
    c.px(10, 40, yel[0])

    # --- Polished Brass Pole (x=7..8) ---
    for y in range(7, 40):
        c.px(7, y, yel[4])
        c.px(8, y, yel[1])
        c.px(6, y, yel[0])
        c.px(9, y, yel[0])

    # --- Sculpted Gold Spire Finial (y=1..7, x=6..9) ---
    c.px(7, 1, yel[5])
    c.px(8, 1, yel[3])
    c.rect(7, 2, 8, 3, yel[4])
    c.px(7, 2, R["white"][6])
    c.rect(6, 4, 9, 5, yel[3])
    c.px(6, 4, yel[5])
    c.px(7, 4, yel[5])
    c.px(9, 5, yel[1])
    c.rect(7, 6, 8, 6, yel[2])

    # --- Draped Deep Navy Ceremonial Corporate Banner (y=8..34, x=3..13) ---
    for y in range(8, 35):
        if y <= 11:
            xl = 6 - (y - 8) // 2
            xr = 9 + (y - 8)
        elif y <= 26:
            wave = 1 if (16 <= y <= 24) else 0
            xl = 3 + (1 if y < 13 else 0)
            xr = 12 + wave
        else:
            xl = 3 + (y - 26)
            xr = 13 - (y - 27) // 3
        if xl > xr:
            continue
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                col = nav[0]
            elif x in (4, 5):
                col = nav[3] if y < 25 else nav[2]
            elif x == 6:
                col = nav[4] if y < 22 else nav[3]
            elif x in (7, 8):
                col = nav[1]
            elif x in (9, 10):
                col = nav[3] if y < 28 else nav[2]
            else:
                col = nav[1] if x >= 11 else nav[2]
            c.px(x, y, col)

    c.hline(6, 9, 8, yel[4])

    # Smooth gold bullion fringe along diagonal lower hem & right border
    for y in range(27, 35):
        xl = 3 + (y - 26)
        c.px(xl, y + 1, yel[4] if y % 2 == 0 else yel[3])
    c.hline(11, 12, 35, yel[3])
    for y in range(13, 33, 2):
        xr = 13 if (16 <= y <= 24) else 12
        c.px(xr, y, yel[2])

    # Embroidered Gold Corporate Crest on front fold (x=6..10, y=15..20)
    c.px(8, 15, yel[5])
    c.hline(7, 9, 16, yel[4])
    c.px(6, 17, yel[4])
    c.px(8, 17, R["white"][6])
    c.px(10, 17, yel[3])
    c.hline(7, 9, 18, yel[4])
    c.px(8, 19, yel[3])
    c.hline(7, 10, 21, yel[2])
    c.px(7, 21, yel[4])

    # Braided golden cord & twin ceremonial tassels
    c.vline(5, 9, 19, yel[3])
    c.px(5, 11, yel[4])
    c.px(5, 15, yel[4])
    c.rect(4, 19, 5, 21, yel[4])
    c.px(4, 21, yel[2])

    return c.to_image()


# ---------------------------------------------------------------------------
# 8. mo2k-c08-golf-putt-mat (3x2 = 48x32, Form-Class C)
#    Roll-out emerald indoor office golf putting green with ball-return cup,
#    white golf balls, and leaning putter
# ---------------------------------------------------------------------------
def gen_golf_putt_mat() -> Image.Image:
    c = Canvas(48, 32)
    grn = R["green"]
    fol = R["foliage"]
    kuro = R["kuro"]
    dwal = R["darkwood"]
    wal = R["wood"]
    stl = R["steel"]
    yel = R["yellow"]
    wht = R["white"]
    red = R["red"]

    # Ground shadow under mat & ramp
    c.rect_under(4, 26, 46, 28, R["asphalt"][1])
    c.rect_under(5, 26, 45, 27, R["asphalt"][0])

    # --- Flat Orthographic Roll-Out Putting Turf (x=3..35, y=13..24) ---
    c.box(3, 13, 35, 25, grn[0])
    c.hline(3, 35, 25, kuro[1])
    for y in range(14, 24):
        for x in range(4, 35):
            stripe = ((x - 4) // 4) % 2
            base = grn[3] if stripe == 0 else grn[2]
            if (x * 7 + y * 5) % 13 == 0:
                base = grn[4] if stripe == 0 else fol[3]
            c.px(x, y, base)
    c.hline(4, 34, 14, grn[4])

    # Subtle mint-chalk putting alignment line + small distance ticks (keeps white golf ball 100% crisp!)
    for ax in range(10, 35):
        if ax % 4 != 1:
            c.px(ax, 18, grn[5])
    for tx in (13, 25, 31):
        c.px(tx, 17, grn[5])
        c.px(tx, 19, grn[5])

    # --- Elevated Contoured Walnut & Turf Cup Platform on Right (x=34..45, y=11..25) ---
    c.box(34, 11, 45, 25, dwal[0])
    c.rect(35, 23, 44, 24, wal[3])
    c.hline(35, 44, 23, wal[5])
    c.hline(35, 44, 25, dwal[0])
    for y in range(12, 23):
        for x in range(35, 45):
            col = grn[3] if x < 41 else grn[2]
            if x == 35:
                col = grn[4]
            c.px(x, y, col)
    for rx, ry in ((37, 13), (38, 13), (39, 13), (37, 21), (38, 21), (39, 21)):
        c.px(rx, ry, fol[1])

    # Circular putting hole cup (x=39..42, y=16..19)
    c.rect(39, 16, 42, 19, kuro[0])
    c.hline(39, 42, 16, wht[5])
    c.px(39, 17, wht[4])
    c.px(42, 17, wht[3])

    # Mini Brass Pin Flagstick rising from cup (x=41, y=4..17)
    c.vline(41, 4, 17, yel[4])
    c.px(41, 3, yel[5])
    c.rect(42, 4, 45, 7, red[3])
    c.hline(42, 44, 4, red[4])
    c.px(46, 5, red[2])
    c.px(46, 6, red[2])
    c.px(43, 5, yel[4])

    # --- Front Gravity Ball-Return Track (x=9..39, y=25..27) ---
    c.rect(9, 25, 39, 27, kuro[0])
    c.hline(10, 38, 26, kuro[2])
    c.hline(10, 38, 25, kuro[3])

    # Two returned white golf balls in track + one white golf ball rolling mid-putt on green!
    c.rect(18, 18, 19, 19, grn[0])       # crisp turf drop shadow under rolling ball
    for gx, gy in ((11, 25), (15, 25), (17, 17)):
        c.px(gx, gy, wht[6])
        c.px(gx + 1, gy, wht[5])
        c.px(gx, gy + 1, wht[5])
        c.px(gx + 1, gy + 1, R["coolwhite"][2])

    # --- Leaning Polished Steel/Brass Executive Putter (x=4..11, y=4..24) ---
    c.line(7, 23, 11, 22, grn[1])
    c.vline(5, 4, 9, kuro[3])
    c.vline(6, 4, 9, kuro[0])
    c.hline(5, 6, 4, red[3])
    c.line(6, 10, 8, 22, stl[6])
    c.line(7, 10, 9, 22, stl[2])
    c.rect(7, 22, 11, 24, kuro[0])
    c.hline(8, 10, 22, stl[6])
    c.hline(7, 10, 23, stl[4])
    c.px(9, 22, yel[4])

    return c.to_image()


# ---------------------------------------------------------------------------
# 9. mo2k-c08-coat-rack-exec (1x3 = 16x48, Form-Class C)
#    Refined walnut valet coat rack holding a tailored navy suit jacket,
#    striped tie, and leather briefcase at base
# ---------------------------------------------------------------------------
def gen_coat_rack_exec() -> Image.Image:
    c = Canvas(16, 48)
    wal = R["wood"]
    dwal = R["darkwood"]
    nav = R["navy"]
    red = R["red"]
    yel = R["yellow"]
    wht = R["white"]
    cha = R["cha"]

    # Ground shadow
    c.rect_under(2, 45, 15, 46, R["asphalt"][1])
    c.rect_under(3, 45, 14, 45, R["asphalt"][0])

    # --- 3/4 Walnut Valet Base Platform (x=2..13, y=41..45) ---
    c.box(2, 41, 13, 45, dwal[0])
    c.rect(3, 42, 12, 43, wal[4])
    c.hline(3, 10, 42, wal[5])
    c.hline(3, 12, 44, wal[2])

    # Twin walnut valet upright posts & trouser bar (visible y=27..41)
    for px_x in (5, 10):
        c.vline(px_x, 27, 41, wal[4])
        c.vline(px_x + 1, 27, 41, dwal[0])
        c.vline(px_x - 1, 27, 41, dwal[0])
    c.hline(5, 10, 31, wal[5])
    c.hline(5, 10, 32, dwal[0])

    # --- Turned Walnut Valet Top Finial & Contoured Hanger Yoke (x=5..10, y=1..6) ---
    c.hline(7, 8, 1, dwal[0])
    c.rect(7, 2, 8, 3, wal[5])
    c.px(6, 3, wal[4])
    c.px(9, 3, dwal[1])
    c.hline(6, 9, 4, yel[4])             # polished brass collar ring
    c.hline(5, 10, 5, wal[4])            # contoured walnut shoulder yoke peeking at collar

    # --- Tailored Deep-Navy Executive Suit Jacket & Striped Tie (x=2..13, y=6..28) ---
    c.hline(4, 11, 6, nav[0])
    c.rect(2, 7, 13, 25, nav[2])
    c.vline(2, 8, 25, nav[0])
    c.vline(13, 8, 25, nav[0])
    c.px(3, 7, nav[0])
    c.px(12, 7, nav[0])
    c.hline(4, 6, 7, nav[4])
    c.hline(9, 11, 7, nav[3])
    c.hline(3, 5, 8, nav[4])

    # Crisp white dress-shirt collar & V-opening (x=6..9, y=6..14)
    c.rect(6, 6, 9, 13, wht[5])
    c.px(6, 6, wht[6])
    c.px(9, 6, wht[4])
    c.rect(7, 13, 8, 15, wht[4])

    # Burgundy & gold diagonal-striped silk tie (x=7..8, y=7..16)
    for ty in range(7, 17):
        if ty == 7:
            c.hline(7, 8, ty, red[2])
        elif ty % 3 == 0:
            c.px(7, ty, yel[4])
            c.px(8, ty, red[3])
        elif ty % 3 == 1:
            c.px(7, ty, red[3])
            c.px(8, ty, yel[4])
        else:
            c.hline(7, 8, ty, red[1])

    # Notched suit lapels
    c.vline(5, 8, 15, nav[3])
    c.vline(6, 10, 16, nav[1])
    c.px(5, 11, nav[0])
    c.vline(10, 8, 15, nav[3])
    c.vline(9, 10, 16, nav[1])
    c.px(10, 11, nav[0])

    # Tailored sleeves & white shirt cuffs
    c.vline(3, 9, 24, nav[3])
    c.vline(4, 11, 25, nav[0])
    c.vline(11, 11, 25, nav[0])
    c.vline(12, 9, 24, nav[1])
    c.px(3, 25, wht[5])
    c.px(12, 25, wht[3])

    # Suit torso lower quarters (x=4..11, y=17..27)
    c.rect(4, 17, 11, 27, nav[2])
    c.vline(4, 17, 27, nav[0])
    c.vline(11, 17, 27, nav[0])
    c.vline(5, 17, 26, nav[3])
    c.vline(7, 17, 27, nav[0])
    c.px(10, 13, wht[6])                 # silk pocket square
    c.px(9, 14, red[4])
    c.px(8, 18, yel[3])                  # brass suit buttons
    c.px(8, 21, yel[3])
    c.hline(4, 6, 27, nav[0])
    c.hline(8, 11, 27, nav[0])

    # --- Structured Cognac-Leather Executive Briefcase at Base (x=5..14, y=33..45) ---
    c.vline(4, 36, 44, dwal[0])          # clean separation shadow against left post
    c.hline(8, 11, 33, cha[1])           # arched leather handle
    c.px(8, 34, cha[4])
    c.px(11, 34, cha[1])
    c.box(5, 35, 14, 44, dwal[0])
    c.hline(6, 13, 35, cha[6])           # 2px 3/4 top leather flap deck
    c.hline(6, 13, 36, cha[5])
    c.rect(6, 37, 13, 43, cha[3])
    c.vline(6, 37, 43, cha[4])
    c.vline(13, 37, 43, cha[2])
    c.hline(6, 13, 39, cha[1])
    c.px(7, 39, yel[4])
    c.px(7, 40, yel[3])
    c.px(12, 39, yel[4])
    c.px(12, 40, yel[3])

    return c.to_image()


# ---------------------------------------------------------------------------
# 10. mo2k-c08-art-frame-office (3x2 = 48x32, Form-Class B)
#     Bold mid-century modern framed geometric abstract canvas painting
#     in warm ochre, navy, and cream tones
# ---------------------------------------------------------------------------
def gen_art_frame_office() -> Image.Image:
    c = Canvas(48, 32)
    wal = R["wood"]
    dwal = R["darkwood"]
    yel = R["yellow"]
    org = R["orange"]
    nav = R["navy"]
    crm = R["cream"]
    brk = R["brick"]

    # Soft wall drop shadow (1-2px bottom & right)
    c.rect_under(5, 28, 46, 29, R["pavement"][1])
    c.rect_under(45, 5, 46, 28, R["pavement"][1])
    c.hline(5, 45, 28, R["pavement"][0])
    c.vline(45, 5, 28, R["pavement"][0])

    # --- Class B Slim Walnut-and-Brass Gallery Frame (x=3..44, y=3..27) ---
    c.box(3, 3, 44, 27, dwal[0])
    c.hline(4, 43, 3, wal[5])
    c.hline(4, 28, 3, wal[6])
    c.hline(4, 43, 4, wal[3])
    c.hline(4, 43, 26, wal[2])
    c.vline(4, 4, 26, wal[4])
    c.vline(43, 4, 26, wal[2])

    # 1px inner gleaming brass gallery fillet (x=5..42, y=5..25)
    c.box(5, 5, 42, 25, yel[2])
    c.hline(5, 41, 5, yel[4])
    c.vline(5, 5, 24, yel[4])
    c.hline(22, 25, 26, yel[4])          # brass title plaque on bottom rail

    # --- Warm Cream Gallery Linen Mat Board (x=6..41, y=6..24) ---
    c.rect(6, 6, 41, 24, crm[6])
    c.hline(6, 41, 24, crm[5])
    c.vline(41, 6, 24, crm[5])
    c.hline(7, 40, 7, crm[3])
    c.vline(7, 7, 23, crm[3])
    c.hline(7, 40, 23, R["white"][6])
    c.vline(40, 7, 23, R["white"][6])

    # --- Mid-Century Modern Geometric Abstract Canvas (x=8..39, y=8..22) ---
    # 1) Woven warm-cream canvas ground
    for y in range(8, 23):
        for x in range(8, 40):
            c.px(x, y, crm[5] if (x + y) % 3 == 0 else crm[6])

    # 2) Left Deep-Navy Bauhaus arch & monolith (x=8..18, y=8..22)
    for y in range(8, 23):
        for x in range(8, 19):
            dx = x - 8
            dy = y - 15
            if x <= 13 or (dx * dx + (dy * 1.25) ** 2 <= 84):
                tone = nav[2]
                if x <= 11 and y <= 13:
                    tone = nav[3]
                elif (x * 3 + y * 5) % 11 == 0:
                    tone = nav[1] if y > 15 else nav[4]
                c.px(x, y, tone)

    # Crisp warm-ochre & cream nested quarter-circle at bottom-left (x=8..14, y=16..22)
    for y in range(16, 23):
        for x in range(8, 15):
            r = math.hypot(x - 8.0, y - 22.0)
            if r <= 3.6:
                c.px(x, y, yel[3])
            elif r <= 5.4:
                c.px(x, y, crm[5])

    # 3) Center-right Warm Ochre color-field block (x=18..30, y=16..22)
    for y in range(16, 23):
        for x in range(18, 31):
            tone = org[3] if y < 20 else org[2]
            if x < 24 and y < 19 and (x + y) % 2 == 0:
                tone = org[4]
            c.px(x, y, tone)

    # 4) Iconic Golden-Ochre Solar Disc (cx=24.0, cy=12.2, r=3.6)
    for y in range(8, 17):
        for x in range(19, 30):
            d = math.hypot(x - 24.0, y - 12.2)
            if d <= 3.5:
                if x - 24.0 + (y - 12.2) < -1.1:
                    c.px(x, y, yel[4])
                elif d < 2.4:
                    c.px(x, y, yel[3])
                else:
                    c.px(x, y, org[3])

    # 5) Right Terracotta-Ochre upper block & Deep-Navy lower block (x=31..39)
    for y in range(8, 16):
        for x in range(31, 40):
            c.px(x, y, brk[4] if (x + y) % 4 != 0 else brk[5])
    for y in range(17, 23):
        for x in range(34, 40):
            c.px(x, y, nav[1] if (x + y) % 3 == 0 else nav[2])
    # Warm gold vertical stripe between structural line and lower navy block (x=31..33, y=17..22)
    for y in range(17, 23):
        for x in range(31, 34):
            c.px(x, y, yel[3] if x == 31 else crm[5])

    # 6) Crisp Bauhaus dark-navy structural linework & cream bar
    c.vline(30, 8, 22, nav[0])
    c.hline(14, 39, 16, nav[0])
    c.hline(20, 27, 19, crm[6])

    return c.to_image()


GENERATORS: list[tuple[str, int, int, str, Callable[[], Image.Image]]] = [
    ("mo2k-c08-exec-desk-ceo", 64, 32, "B", gen_exec_desk_ceo),
    ("mo2k-c08-exec-chair-leath", 32, 32, "C", gen_exec_chair_leath),
    ("mo2k-c08-exec-credenza", 48, 32, "A", gen_exec_credenza),
    ("mo2k-c08-exec-sofa-set", 64, 32, "A", gen_exec_sofa_set),
    ("mo2k-c08-exec-bookcase", 48, 48, "A", gen_exec_bookcase),
    ("mo2k-c08-office-safe-box", 32, 32, "A", gen_office_safe_box),
    ("mo2k-c08-flag-stand-corp", 16, 48, "C", gen_flag_stand_corp),
    ("mo2k-c08-golf-putt-mat", 48, 32, "C", gen_golf_putt_mat),
    ("mo2k-c08-coat-rack-exec", 16, 48, "C", gen_coat_rack_exec),
    ("mo2k-c08-art-frame-office", 48, 32, "B", gen_art_frame_office),
]


def assert_locked_palette(name: str, im: Image.Image, exp_w: int, exp_h: int) -> None:
    assert im.size == (exp_w, exp_h), f"{name}: expected {exp_w}x{exp_h}, got {im.size}"
    pixels = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
    opaque = 0
    for r, g, b, a in pixels:
        assert a in (0, 255), f"{name}: non-binary alpha {a}"
        if a == 255:
            opaque += 1
            assert (r, g, b) != (0, 0, 0), f"{name}: pure black #000000 pixel!"
            assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette color #{r:02x}{g:02x}{b:02x}"
    assert opaque > 0, f"{name}: empty sprite"


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    cols = 5
    rows = math.ceil(len(rendered) / cols)
    cell_w = 290
    cell_h = 264
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (26, 24, 36, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c08_b03 (Executive Suite & CEO Office 10 Sprites) - 4x QA Sheet (fable-city locked)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, w, h, fcls, im) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(38, 36, 52, 255), outline=(76, 74, 90, 255))
        stage_w = w * 4
        stage_h = h * 4
        sx0 = cx0 + (cell_w - stage_w) // 2
        sy0 = cy0 + 38 + (196 - stage_h) // 2

        for ty in range(0, stage_h, 16):
            for tx in range(0, stage_w, 16):
                chk = (52, 50, 68, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (44, 42, 58, 255)
                draw.rectangle([sx0 + tx, sy0 + ty, sx0 + min(tx + 16, stage_w) - 1, sy0 + min(ty + 16, stage_h) - 1], fill=chk)
        draw.rectangle([sx0 - 1, sy0 - 1, sx0 + stage_w, sy0 + stage_h], outline=(100, 104, 116, 255))

        up = im.resize((stage_w, stage_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx0, sy0))

        # 1x actual size thumbnail in top-right header strip of card
        sheet.alpha_composite(im, (cx0 + cell_w - w - 12, cy0 + 8))

        short_id = sid.replace("mo2k-c08-", "")
        draw.text((cx0 + 12, cy0 + 10), f"{idx + 1}. {short_id}", fill=(236, 208, 96, 255), font=font)
        draw.text(
            (cx0 + 12, cy0 + cell_h - 22),
            f"{w}x{h}px ({w // 16}x{h // 16}T) | Class {fcls}",
            fill=(180, 176, 190, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)
    print(f"Wrote 4x preview sheet -> {PREVIEW_PATH}")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_items = {it["id"]: it for it in cat["batches"]["c08_b03"]["items"]}
    assert len(GENERATORS) == 10 and len(batch_items) == 10

    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for sid, w, h, fcls, fn in GENERATORS:
        meta = batch_items[sid]
        assert (meta["w"] * 16, meta["h"] * 16) == (w, h), f"{sid}: catalog size mismatch"
        assert meta["formClass"] == fcls, f"{sid}: catalog formClass mismatch"
        im = fn()
        assert_locked_palette(sid, im, w, h)
        out_path = PIECES_DIR / f"{sid}.png"
        im.save(out_path)
        rendered.append((sid, w, h, fcls, im))
        print(f"Generated {out_path.name:34s} ({w:2d}x{h:2d}, Class {fcls})")

    build_preview_4x(rendered)


if __name__ == "__main__":
    main()
