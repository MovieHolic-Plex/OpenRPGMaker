#!/usr/bin/env python3
"""Wave 03 — Victorian Steampunk City (`steampunk_city`) Indoor Inn, Tavern & Lounge Remake (object-gen-v2 Pure 1-Pass).

Generates 12 authentic 3/4 top-down RM2000/RPG Maker pixel-art indoor furniture sprites strictly locked
to `tiledata/steampunk-city/steampunk-fable-master.json` (pv=0, av=0, black=0, binary alpha 0/255):
  1.  `sp-ogv2-in-brass-beer-tap-backbar.png`  (64x48, 4x3 wall)
  2.  `sp-ogv2-in-cast-iron-potbelly-stove.png` (32x48, 2x3 wall)
  3.  `sp-ogv2-in-gas-chandelier-rug.png`      (48x48, 3x3 flat floor rug)
  4.  `sp-ogv2-in-gramophone-horn-stand.png`   (16x32, 1x2 floor)
  5.  `sp-ogv2-in-grandfather-gear-clock.png`  (16x48, 1x3 wall)
  6.  `sp-ogv2-in-iron-frame-bunk-bed.png`     (32x48, 2x3 floor)
  7.  `sp-ogv2-in-leather-chesterfield-sofa.png` (48x32, 3x2 floor)
  8.  `sp-ogv2-in-luggage-steamer-stack.png`   (32x32, 2x2 floor)
  9.  `sp-ogv2-in-mahogany-brass-bar.png`      (64x32, 4x2 floor)
  10. `sp-ogv2-in-oak-wardrobe-trunk.png`      (32x48, 2x3 wall)
  11. `sp-ogv2-in-pub-round-table-set.png`     (48x48, 3x3 floor)
  12. `sp-ogv2-in-victorian-canopy-bed.png`    (32x48, 2x3 floor)
"""
from __future__ import annotations

import json
import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "tiledata" / "steampunk-city" / "steampunk-fable-master.json"
OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-indoor-remake" / "pieces"

sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, cols in raw.items():
        out[k] = [(int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16), 255) for c in cols]
    return out


RAMPS: dict[str, list[RGBA]] = load_ramps()
ALLOWED_RGB: set[RGB] = load_palette(PALETTE_PATH)


_VICTORIAN_REMAP: dict[str, tuple[str, int, int]] = {
    "gilded_brass": ("antique_bronze", 13, 10),
    "gaslight_amber": ("warm_gas_stone", 13, 11),
    "gas_wash_amber": ("antique_bronze", 13, 10),
    "autumn_gold": ("antique_bronze", 13, 10),
    "marigold_awning": ("burnished_copper", 11, 9),
    "ochre_stucco": ("yorkstone_buff", 11, 10),
    "honey_bathstone": ("yorkstone_buff", 11, 10),
    "cream": ("portland_ivory", 6, 10),
    "cedar": ("walnut_burl", 5, 10),
}


def R(ramp: str, idx: int) -> RGBA:
    if ramp in _VICTORIAN_REMAP:
        target, src_max, dst_max = _VICTORIAN_REMAP[ramp]
        ramp = target
        idx = round(max(0, min(src_max, idx)) * dst_max / max(1, src_max))
    cols = RAMPS[ramp]
    c = cols[max(0, min(len(cols) - 1, idx))]
    if c[:3] not in ALLOWED_RGB or c[:3] == (0, 0, 0):
        raise ValueError(f"Invalid palette lookup {ramp}[{idx}] -> {c}")
    return c


def hash2d(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFFFF


class Canvas:
    def __init__(self, w: int, h: int, bg: RGBA = TRANSPARENT) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), bg)
        px = self.im.load()
        if px is None:
            raise RuntimeError("Failed to access PIL pixels")
        self.px = px

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def p(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = R(ramp, idx)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def fill_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y0 + h)):
            for x in range(max(0, x0), min(self.w, x0 + w)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, lo), min(self.w - 1, hi) + 1):
            self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, lo), min(self.h - 1, hi) + 1):
            self.px[x, y] = c

    def stroke_rect(self, x0: int, y0: int, w: int, h: int, c: RGBA) -> None:
        self.hline(x0, x0 + w - 1, y0, c)
        self.hline(x0, x0 + w - 1, y0 + h - 1, c)
        self.vline(x0, y0, y0 + h - 1, c)
        self.vline(x0 + w - 1, y0, y0 + h - 1, c)


def save_and_verify(im: Image.Image, filename: str, out_dir: Path = OUT_DIR) -> SpriteReport:
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / filename
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp_", suffix=".png", dir=str(out_dir))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        im.save(tmp_path, format="PNG")
        os.replace(tmp_path, target)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()
    rep = verify_sprite(target, ALLOWED_RGB, forbid_pure_black=True)
    if not rep.ok:
        raise RuntimeError(
            f"Verification failed for {filename}: pv={rep.palette_violations} "
            f"av={rep.alpha_violations} black={rep.pure_black_pixels} errors={rep.errors}"
        )
    return rep


# ==============================================================================
# Helper: Miniature Glowing Apothecary / Liqueur Bottle
# ==============================================================================
def draw_bottle(
    cv: Canvas,
    x: int,
    y_bot: int,
    w: int,
    body_h: int,
    ramp: str,
    cork_brass: bool = True,
) -> None:
    """Draws a crisp Victorian glass spirit bottle resting on y_bot."""
    y_top = y_bot - body_h + 1
    # Neck (1..2px wide depending on bottle width)
    neck_x = x + (w - 1) // 2
    cv.set(neck_x, y_top - 2, R("gilded_brass", 12) if cork_brass else R("oiled_leather", 9))
    cv.set(neck_x, y_top - 1, R(ramp, 9))
    if w >= 3:
        cv.set(neck_x + (1 if w == 4 else 0), y_top - 1, R(ramp, 7))
    for by in range(y_top, y_bot + 1):
        for dx in range(w):
            bx = x + dx
            if by == y_top and w >= 3 and dx in (0, w - 1):
                # Sloped bottle shoulder
                cv.set(bx, by, R(ramp, 6 if dx == 0 else 3))
            elif dx == 0:
                cv.set(bx, by, R(ramp, 11 if by == y_top + 1 else 9))
            elif dx == w - 1:
                cv.set(bx, by, R(ramp, 3))
            else:
                cv.set(bx, by, R(ramp, 8 if by < y_bot else 6))
    # Tiny parchment label on wider bottles
    if w >= 3 and body_h >= 4:
        ly = y_top + body_h // 2
        cv.set(x + 1, ly, R("parchment_linen", 13))
        if w >= 4:
            cv.set(x + 2, ly, R("parchment_linen", 11))
    # Bright glass glint at upper-left shoulder
    cv.set(x, y_top + (1 if body_h >= 3 else 0), R("white", 6))


# ==============================================================================
# 1. sp-ogv2-in-brass-beer-tap-backbar.png (64x48, 4x3 wall)
# ==============================================================================
def build_brass_beer_tap_backbar() -> Image.Image:
    """Grand Victorian tavern mahogany backbar cabinet with arched mirror,
    shelves of glowing amber/emerald bottles, copper beer casks, brass gas sconces.
    """
    cv = Canvas(64, 48)

    # 1) Grounded Base Contact Shadow (y=46..47)
    cv.hline(1, 62, 46, R("boiler_soot", 1))
    cv.hline(2, 61, 47, R("boiler_soot", 1))

    # 2) Upper Hutch Outer Body & 3/4 Stepped Architectural Cornice (x=2..61, y=2..28)
    # 3/4 Top plane of upper cabinet (y=3..4) + overhanging molded cornice (y=5..6)
    cv.hline(3, 60, 2, R("darkwood", 0))
    cv.hline(3, 60, 3, R("teak_varnish", 7))
    cv.hline(2, 61, 4, R("teak_varnish", 8))
    cv.set(2, 4, R("darkwood", 0))
    cv.set(61, 4, R("darkwood", 0))
    # Gilded-brass dentil molding frieze at y=5 & dark cornice soffit at y=6
    cv.hline(1, 62, 5, R("darkwood", 0))
    for x in range(2, 62):
        cv.set(x, 5, R("gilded_brass", 11 if x % 2 == 0 else 6))
    cv.hline(2, 61, 6, R("walnut_burl", 4))
    cv.set(2, 6, R("darkwood", 0))
    cv.set(61, 6, R("darkwood", 0))

    # Central Arched Cresting Pediment & Clockwork Brass Medallion (x=24..39, y=0..4)
    for py in range(0, 5):
        half = 8 - py
        x_lo, x_hi = 32 - half, 31 + half
        for px in range(x_lo, x_hi + 1):
            if py == 0 or px in (x_lo, x_hi):
                cv.set(px, py, R("darkwood", 0))
            elif py == 1:
                cv.set(px, py, R("teak_varnish", 9 if px < 32 else 7))
            else:
                cv.set(px, py, R("walnut_burl", 6 if px < 32 else 4))
    # Brass clockwork gear crest in pediment center (x=30..33, y=1..3)
    for gx in range(30, 34):
        for gy in range(1, 4):
            cv.set(gx, gy, R("gilded_brass", 12 if (gx + gy) <= 32 else 8))
    cv.set(31, 2, R("gilded_brass", 13))
    cv.set(32, 2, R("darkwood", 1))
    # Twin small turned brass finials at cabinet top corners (x=4, x=59)
    for fx in (4, 59):
        cv.set(fx, 0, R("gilded_brass", 12))
        cv.set(fx, 1, R("gilded_brass", 9))

    # 3) Deep Recessed Hutch Interior Backing (x=3..60, y=7..27)
    cv.fill_rect(3, 7, 58, 21, R("darkwood", 1))
    cv.vline(2, 7, 28, R("darkwood", 0))
    cv.vline(61, 7, 28, R("darkwood", 0))

    # Wainscoted darkwood paneling lines in left & right bottle bays
    for bx in range(6, 19, 3):
        cv.vline(bx, 7, 27, R("darkwood", 0))
    for bx in range(45, 58, 3):
        cv.vline(bx, 7, 27, R("darkwood", 0))

    # 4) Central Grand Arched Beveled Tavern Mirror (x=22..41, y=7..27)
    mcx = 31.5
    for my in range(7, 28):
        for mx in range(22, 42):
            dx = (mx + 0.5 - mcx) / 9.8
            dy = (my + 0.5 - 14.0) / 7.2 if my < 14 else 0.0
            d = math.hypot(dx, dy) if my < 14 else abs(dx)
            if d > 1.02:
                cv.set(mx, my, R("walnut_burl", 4))
                continue
            if d >= 0.88:
                # Beveled gilded-brass arch mirror frame
                lit = (mx < 32) and (my < 22)
                cv.set(mx, my, R("gilded_brass", 11 if lit else 6))
            elif d >= 0.79:
                # Inner dark bevel groove
                cv.set(mx, my, R("darkwood", 1) if my < 11 else R("gilded_brass", 4))
            else:
                # Silvery-blue beveled mirror glass with warm amber gaslight aura at sides
                edge_dist = min(mx - 24, 39 - mx)
                sheen = (mx + my)
                if sheen in (39, 40, 45):
                    c = R("coolwhite", 5) if sheen == 40 else R("canal_oil_sheen", 11)
                elif edge_dist <= 2 and 10 <= my <= 18:
                    # Warm reflection of the flanking brass gas sconces
                    c = R("gas_wash_amber", 9 if edge_dist == 0 else 7)
                elif my < 12:
                    c = R("canal_oil_sheen", 4)
                elif my < 19:
                    c = R("canal_oil_sheen", 6 if (mx + my) % 4 != 0 else 7)
                else:
                    c = R("coal_smoke_haze", 4)
                cv.set(mx, my, c)

    # 5) Left & Right Tiered Bottle Shelves (x=6..18 and x=45..57)
    # Upper shelf ledge at y=16..17, lower shelf is counter top at y=28
    for sx0, sx1 in ((6, 18), (45, 57)):
        cv.hline(sx0, sx1, 16, R("teak_varnish", 7))
        cv.hline(sx0, sx1, 17, R("darkwood", 0))
        # Subtle brass gallery rail across shelf front at y=15
        for rx in range(sx0, sx1 + 1, 2):
            cv.set(rx, 15, R("gilded_brass", 8))

    # Populate Upper Left Shelf (y_bot=15)
    draw_bottle(cv, 7, 15, 3, 5, "stained_topaz")
    draw_bottle(cv, 11, 15, 3, 6, "alchem_emerald")
    draw_bottle(cv, 15, 15, 3, 4, "stained_ruby")

    # Populate Lower Left Shelf (y_bot=27)
    draw_bottle(cv, 7, 27, 3, 6, "alchem_emerald")
    draw_bottle(cv, 11, 27, 3, 7, "gaslight_amber")
    draw_bottle(cv, 15, 27, 3, 5, "stained_sapphire")

    # Populate Upper Right Shelf (y_bot=15)
    draw_bottle(cv, 46, 15, 3, 5, "alchem_emerald")
    draw_bottle(cv, 50, 15, 3, 6, "gaslight_amber")
    draw_bottle(cv, 54, 15, 3, 5, "stained_topaz")

    # Populate Lower Right Shelf (y_bot=27)
    draw_bottle(cv, 46, 27, 3, 6, "stained_ruby")
    draw_bottle(cv, 50, 27, 3, 7, "alchem_emerald")
    draw_bottle(cv, 54, 27, 3, 5, "stained_topaz")

    # Foreground Jewel-Toned Liqueur Decanters in front of Mirror Base (y_bot=27, x=24..39)
    draw_bottle(cv, 25, 27, 3, 5, "stained_topaz")
    draw_bottle(cv, 29, 27, 3, 6, "alchem_emerald")
    draw_bottle(cv, 33, 27, 3, 5, "stained_ruby")
    draw_bottle(cv, 37, 27, 2, 4, "gaslight_amber")

    # 6) Four Turned Fluted Mahogany Columns (x=3..5, 19..21, 42..44, 58..60; y=7..27)
    for cx0 in (3, 19, 42, 58):
        # Brass Corinthian capital (y=7..8) & base plinth (y=26..27)
        for dx, b_idx in ((0, 11), (1, 9), (2, 5)):
            cv.set(cx0 + dx, 7, R("gilded_brass", b_idx))
            cv.set(cx0 + dx, 8, R("gilded_brass", max(3, b_idx - 2)))
            cv.set(cx0 + dx, 26, R("gilded_brass", b_idx))
            cv.set(cx0 + dx, 27, R("gilded_brass", max(3, b_idx - 2)))
        for cy in range(9, 26):
            ring = cy in (14, 21)
            if ring:
                cv.set(cx0, cy, R("gilded_brass", 10))
                cv.set(cx0 + 1, cy, R("gilded_brass", 8))
                cv.set(cx0 + 2, cy, R("gilded_brass", 4))
            else:
                cv.set(cx0, cy, R("teak_varnish", 7))
                cv.set(cx0 + 1, cy, R("walnut_burl", 5))
                cv.set(cx0 + 2, cy, R("darkwood", 1))

    # 7) Twin Brass Gas Sconces Mounted on Inner Columns (cx=20 and cx=43, y=10..16)
    for sx in (20, 43):
        # Warm radial gaslight halo wash on surrounding column pixels
        for hy in range(9, 15):
            for hx in range(sx - 2, sx + 3):
                d = math.hypot(hx - sx, hy - 11.5)
                if 1.8 < d <= 2.9:
                    cv.set(hx, hy, R("gas_wash_amber", 9))
        # Frosted glowing amber glass globe (3x3 at y=10..12)
        for gy in range(10, 13):
            for gx in range(sx - 1, sx + 2):
                is_core = (gx == sx and gy == 11)
                cv.set(gx, gy, R("gaslight_amber", 13 if is_core else 11))
        cv.set(sx, 9, R("gilded_brass", 12))   # top brass crown tip
        cv.set(sx, 13, R("gilded_brass", 11))  # brass burner cup
        cv.set(sx, 14, R("gilded_brass", 9))   # curved brass bracket arm
        cv.set(sx, 15, R("gilded_brass", 7))   # wall/column rosette

    # 8) 3/4 Projecting Polished Mahogany Credenza Countertop (x=1..62, y=28..32)
    cv.stroke_rect(1, 28, 62, 5, R("darkwood", 0))
    for cy in range(28, 32):
        for cx in range(2, 62):
            # Warm amber sconce pools around x=20 and x=43
            d_sconce = min(abs(cx - 20), abs(cx - 43))
            grain = ((cx // 4 + cy) % 4 == 0)
            if cy == 28:
                cv.set(cx, cy, R("darkwood", 1))
            elif cy == 31:
                # Crisp 1px front bullnose highlight
                if d_sconce <= 3:
                    cv.set(cx, cy, R("gaslight_amber", 11))
                else:
                    cv.set(cx, cy, R("teak_varnish", 9 if cx < 48 else 8))
            else:
                if d_sconce <= 3:
                    cv.set(cx, cy, R("gas_wash_amber", 9))
                elif grain:
                    cv.set(cx, cy, R("walnut_burl", 5))
                else:
                    cv.set(cx, cy, R("walnut_burl", 7 if cy == 29 else 6))
    # Brass corner caps on projecting counter lip
    for bx in (2, 3, 60, 61):
        cv.set(bx, 31, R("gilded_brass", 11 if bx < 32 else 8))

    # 9) Lower Credenza Base with Twin Copper Beer Casks & Center Cabinet (x=2..61, y=33..45)
    cv.fill_rect(2, 33, 60, 13, R("darkwood", 1))
    cv.stroke_rect(2, 33, 60, 13, R("darkwood", 0))
    # Overhang shadow at y=33
    cv.hline(3, 60, 33, R("darkwood", 0))

    # Lower structural mahogany pilasters (x=3..4, 20..21, 42..43, 59..60)
    for px0 in (3, 20, 42, 59):
        for py in range(34, 45):
            cv.set(px0, py, R("walnut_burl", 6))
            cv.set(px0 + 1, py, R("walnut_burl", 4))
        cv.set(px0, 34, R("gilded_brass", 9))
        cv.set(px0 + 1, 34, R("gilded_brass", 6))

    # Molded mahogany plinth kickboard at y=44..45
    cv.hline(3, 60, 44, R("walnut_burl", 4))
    cv.hline(2, 61, 45, R("darkwood", 0))

    # 9a) Twin Burnished Copper & Brass-Hooped Beer Casks in Left (x=6..18) & Right (x=45..57) Alcoves
    for ax0 in (6, 45):
        # Dark recessed cask cradle alcove (x=ax0..ax0+12, y=34..43)
        cv.fill_rect(ax0 - 1, 34, 15, 10, R("darkwood", 0))
        # Carved wooden cradle chocks at bottom corners
        cv.fill_rect(ax0, 42, 3, 2, R("walnut_burl", 5))
        cv.fill_rect(ax0 + 10, 42, 3, 2, R("walnut_burl", 4))
        # Front horizontal cylindrical copper beer cask in 3/4 view (x=ax0..ax0+12, y=35..42)
        for by in range(35, 43):
            inset = 1 if by in (35, 42) else 0
            for bx in range(ax0 + inset, ax0 + 13 - inset):
                dy = (by - 38.5) / 3.8
                # Vertical riveted gilded-brass barrel hoops at bx in (ax0+2, ax0+10)
                if bx in (ax0 + 2, ax0 + 10):
                    b_idx = 12 if dy < -0.2 else (9 if dy < 0.35 else 5)
                    cv.set(bx, by, R("gilded_brass", b_idx))
                elif bx in (ax0 + inset, ax0 + 12 - inset):
                    cv.set(bx, by, R("burnished_copper", 4))
                else:
                    seam = (by == 39)
                    if seam:
                        cv.set(bx, by, R("burnished_copper", 4))
                    else:
                        c_idx = 10 if dy < -0.25 else (8 if dy < 0.25 else 5)
                        cv.set(bx, by, R("burnished_copper", c_idx))
        # Gleaming brass beer tap spigot & T-key projecting at front-center of cask
        sx = ax0 + 6
        cv.set(sx, 38, R("darkwood", 0))  # bung collar shadow
        cv.set(sx - 1, 39, R("gilded_brass", 11))
        cv.set(sx, 39, R("gilded_brass", 13))
        cv.set(sx + 1, 39, R("gilded_brass", 9))
        cv.set(sx, 40, R("gilded_brass", 12))
        cv.set(sx, 41, R("gilded_brass", 9))
        # Tiny copper drip tray on plinth below tap
        cv.hline(sx - 2, sx + 2, 43, R("burnished_copper", 9))

    # 9b) Center Double Carved Mahogany Doors (x=22..41, y=34..43)
    for dx0, dx1 in ((22, 31), (32, 41)):
        cv.stroke_rect(dx0, 34, dx1 - dx0 + 1, 10, R("darkwood", 0))
        for dy in range(35, 43):
            for dx in range(dx0 + 1, dx1):
                cv.set(dx, dy, R("walnut_burl", 6 if (dx + dy) % 5 != 0 else 5))
        # Raised inner bevel panel
        cv.hline(dx0 + 2, dx1 - 2, 36, R("teak_varnish", 8))
        cv.vline(dx0 + 2, 36, 41, R("teak_varnish", 7))
        cv.hline(dx0 + 2, dx1 - 2, 41, R("darkwood", 1))
        cv.vline(dx1 - 2, 36, 41, R("darkwood", 1))
    # Twin brass escutcheon handles at center meeting stiles (x=30, x=33, y=38..39)
    cv.set(30, 38, R("gilded_brass", 12))
    cv.set(30, 39, R("gilded_brass", 8))
    cv.set(33, 38, R("gilded_brass", 11))
    cv.set(33, 39, R("gilded_brass", 7))

    return cv.im


# ==============================================================================
# 2. sp-ogv2-in-cast-iron-potbelly-stove.png (32x48, 2x3 wall)
# ==============================================================================
def build_cast_iron_potbelly_stove() -> Image.Image:
    """Classic ornate Victorian cast-iron potbelly stove with glowing orange ember
    grate window, curved brass warming rail, riveted vertical flue pipe rising to top.
    """
    cv = Canvas(32, 48)

    # 1) Grounded Floor Hearth Pad & Warm Ember Spill (x=3..28, y=39..47)
    cv.hline(4, 27, 46, R("boiler_soot", 1))
    cv.hline(5, 26, 47, R("boiler_soot", 0))
    # 3/4 Beveled Cast-Iron & Slate Fireproof Hearth Pad (x=3..28, y=39..45)
    for hy in range(39, 46):
        inset = 1 if hy in (39, 45) else 0
        for hx in range(3 + inset, 29 - inset):
            if hy == 39 or hx in (3 + inset, 28 - inset):
                cv.set(hx, hy, R("boiler_soot", 0))
            elif hy == 45:
                cv.set(hx, hy, R("boiler_soot", 0))
            elif hy == 44:
                # Front bevel edge of hearth plate
                cv.set(hx, hy, R("gunmetal_blue", 6 if abs(hx - 15.5) > 5 else 8))
            else:
                # Warm orange firelight spill across center-front of slate hearth!
                d_fire = math.hypot((hx - 15.5) / 6.5, (hy - 41.0) / 3.0)
                if d_fire < 0.65:
                    cv.set(hx, hy, R("furnace_ember", 7))
                elif d_fire < 1.0:
                    cv.set(hx, hy, R("gas_wash_amber", 5))
                else:
                    cv.set(hx, hy, R("boiler_soot", 4 if hx < 16 else 3))
    # Brass corner rivets on hearth pad
    for rx, ry in ((5, 40), (26, 40), (4, 43), (27, 43)):
        cv.set(rx, ry, R("gilded_brass", 10))

    # 2) Riveted Vertical Cast-Iron Flue Pipe Rising to Top (x=13..18, y=0..15)
    for fy in range(0, 16):
        if fy in (0, 1):
            # Ceiling/wall brass collar flange at top
            cv.set(12, fy, R("boiler_soot", 0))
            cv.set(13, fy, R("gilded_brass", 12))
            cv.set(14, fy, R("gilded_brass", 10))
            cv.set(15, fy, R("gilded_brass", 9))
            cv.set(16, fy, R("gilded_brass", 7))
            cv.set(17, fy, R("gilded_brass", 5))
            cv.set(18, fy, R("gilded_brass", 3))
            cv.set(19, fy, R("boiler_soot", 0))
        elif fy == 8:
            # Riveted pipe joint band
            cv.set(13, fy, R("boiler_soot", 0))
            cv.set(14, fy, R("gunmetal_blue", 10))
            cv.set(15, fy, R("gunmetal_blue", 7))
            cv.set(16, fy, R("boiler_soot", 5))
            cv.set(17, fy, R("boiler_soot", 2))
            cv.set(18, fy, R("boiler_soot", 0))
        else:
            cv.set(13, fy, R("boiler_soot", 0))
            cv.set(14, fy, R("gunmetal_blue", 8))
            cv.set(15, fy, R("gunmetal_blue", 5))
            cv.set(16, fy, R("boiler_soot", 4))
            cv.set(17, fy, R("boiler_soot", 2))
            cv.set(18, fy, R("boiler_soot", 0))
            # Vertical rivet seam dots
            if fy % 3 == 2:
                cv.set(16, fy, R("gunmetal_blue", 7))

    # Brass flue damper key projecting on right of pipe (x=19..21, y=6..7)
    cv.set(19, 7, R("gilded_brass", 10))
    cv.set(20, 7, R("gilded_brass", 12))
    cv.set(20, 6, R("gilded_brass", 11))
    cv.set(21, 6, R("gilded_brass", 8))
    cv.set(21, 7, R("gilded_brass", 6))

    # 3) 3/4 Elliptical Domed Cast-Iron Stove Top & Simmer Plate (x=8..23, y=14..19)
    for ty in range(14, 20):
        half = 6 if ty == 14 else (7 if ty in (15, 19) else 8)
        x_lo, x_hi = 16 - half, 15 + half
        for tx in range(x_lo, x_hi + 1):
            if tx in (x_lo, x_hi) or ty == 14:
                cv.set(tx, ty, R("boiler_soot", 0))
            elif ty == 19:
                # Moulded upper rim lip
                cv.set(tx, ty, R("gunmetal_blue", 8 if tx < 16 else 5))
            else:
                # 3/4 Visible flat cooking lid surface
                c_idx = 8 if tx < 14 else (6 if tx < 18 else 4)
                cv.set(tx, ty, R("gunmetal_blue", c_idx))
    # Gleaming brass stove-top simmer lid ring / mini brass finial on left of flue (x=10..12, y=15..17)
    cv.set(11, 14, R("gilded_brass", 13))
    cv.set(10, 16, R("gilded_brass", 11))
    cv.set(11, 16, R("gilded_brass", 9))
    cv.set(12, 16, R("gilded_brass", 6))
    # Flue collar base ring on stove top (x=13..18, y=15..16)
    for fx in range(13, 19):
        cv.set(fx, 15, R("gilded_brass", 11 if fx < 16 else 6))

    # 4) Back half of Curved Brass Warming Rail (tucked behind upper waist, y=19..20)
    for wx in (5, 6, 7, 24, 25, 26):
        cv.set(wx, 19, R("gilded_brass", 9 if wx < 16 else 6))
        cv.set(wx, 20, R("gilded_brass", 5 if wx < 16 else 3))

    # 5) Bulbous Potbelly Cast-Iron Firebox & Ash-Pit Body (y=20..38)
    belly_profile: dict[int, int] = {
        20: 7,
        21: 8,
        22: 8,
        23: 9,
        24: 9,
        25: 10,
        26: 10,
        27: 10,
        28: 10,
        29: 10,
        30: 10,
        31: 9,
        32: 9,
        33: 8,
        34: 9,   # 3/4 projecting ash-catcher apron fender!
        35: 8,
        36: 7,
        37: 7,
        38: 6,
    }
    for by, half in belly_profile.items():
        x_lo, x_hi = 16 - half, 15 + half
        span = max(1, x_hi - x_lo)
        for bx in range(x_lo, x_hi + 1):
            t = (bx - x_lo) / span
            if bx in (x_lo, x_hi) or by == 38:
                cv.set(bx, by, R("boiler_soot", 0))
            elif by == 34:
                # Projecting 3/4 ash-lip fender catching bright orange firelight from grate above!
                if 11 <= bx <= 20:
                    cv.set(bx, by, R("furnace_ember", 9 if 13 <= bx <= 18 else 6))
                else:
                    cv.set(bx, by, R("gunmetal_blue", 7 if bx < 16 else 4))
            elif by == 23:
                # Decorative cast-iron belly collar molding
                cv.set(bx, by, R("gunmetal_blue", 9 if t < 0.35 else (6 if t < 0.7 else 3)))
            else:
                if t < 0.22:
                    col = R("gunmetal_blue", 8 if 25 <= by <= 30 else 7)
                elif t < 0.48:
                    col = R("gunmetal_blue", 5)
                elif t < 0.76:
                    col = R("boiler_soot", 3)
                else:
                    col = R("boiler_soot", 1)
                cv.set(bx, by, col)

    # 6) Curved Wrap-Around Gleaming Brass Warming Rail in Foreground (x=3..28, y=20..23)
    rail_pts: list[tuple[int, int, int]] = [
        (4, 20, 12), (3, 21, 13), (4, 21, 11),
        (4, 22, 12), (5, 22, 13), (6, 22, 12), (7, 22, 11),
        (8, 23, 12), (9, 23, 13), (10, 23, 13), (11, 23, 12), (12, 23, 12),
        (13, 23, 11), (14, 23, 11), (15, 23, 10), (16, 23, 10), (17, 23, 9),
        (18, 23, 9), (19, 23, 8), (20, 23, 8), (21, 23, 7), (22, 23, 7), (23, 23, 6),
        (24, 22, 8), (25, 22, 7), (26, 22, 6), (27, 22, 5),
        (27, 21, 7), (28, 21, 5), (27, 20, 6),
    ]
    # 1px drop shadow of brass rail on cast-iron belly
    for rx, ry, _ in rail_pts:
        if 7 <= rx <= 24 and cv.get(rx, ry + 1)[3] == 255:
            cv.set(rx, ry + 1, R("boiler_soot", 0))
    for rx, ry, b_idx in rail_pts:
        cv.set(rx, ry, R("gilded_brass", b_idx))

    # 7) Arched Firebox Door & Blazing Glowing Orange Ember Grate Window (x=10..21, y=25..33)
    for gy in range(25, 34):
        arch_in = 1 if gy == 25 else 0
        for gx in range(10 + arch_in, 22 - arch_in):
            if gy in (25, 33) or gx in (10 + arch_in, 21 - arch_in):
                # Cast-iron firebox door frame
                cv.set(gx, gy, R("boiler_soot", 0) if gx > 16 else R("boiler_soot", 2))
            else:
                # Vertical iron grate bars at gx in (13, 16, 18) over glowing coals!
                if gx in (13, 16, 19) and gy >= 27:
                    cv.set(gx, gy, R("furnace_ember", 1) if gy >= 29 else R("furnace_ember", 3))
                else:
                    # Intense hot coal core at bottom-center, flickering orange-gold flames above
                    core_d = math.hypot((gx - 15.5) / 4.5, (gy - 30.5) / 3.2)
                    if core_d < 0.45:
                        cv.set(gx, gy, R("gaslight_amber", 13))
                    elif core_d < 0.75:
                        cv.set(gx, gy, R("furnace_ember", 11))
                    elif core_d < 1.05:
                        cv.set(gx, gy, R("furnace_ember", 9))
                    else:
                        cv.set(gx, gy, R("furnace_ember", 6))

    # Brass firebox door hinges (left x=9..10) & turn-latch handle (right x=21..22)
    cv.set(10, 27, R("gilded_brass", 11))
    cv.set(10, 31, R("gilded_brass", 10))
    cv.set(21, 29, R("gilded_brass", 12))
    cv.set(22, 29, R("gilded_brass", 8))

    # Lower Ash-Pit Draft Rosette Spinner (x=15..16, y=36..37)
    cv.set(15, 36, R("gilded_brass", 12))
    cv.set(16, 36, R("gilded_brass", 8))
    cv.set(15, 37, R("gilded_brass", 7))
    cv.set(16, 37, R("furnace_ember", 8))  # faint ember pinpoint through draft vent

    # 8) Four Curved Cabriole Cast-Iron Stove Legs (y=37..43)
    # Left front leg (x=6..9) & right front leg (x=22..25)
    leg_left = [
        (8, 37, 6), (9, 37, 4),
        (7, 38, 7), (8, 38, 5), (9, 38, 1),
        (6, 39, 8), (7, 39, 5), (8, 39, 0),
        (6, 40, 8), (7, 40, 4),
        (6, 41, 7), (7, 41, 2),
        (5, 42, 8), (6, 42, 6), (7, 42, 1),
        (5, 43, 0), (6, 43, 0), (7, 43, 0),
    ]
    for lx, ly, g_idx in leg_left:
        cv.set(lx, ly, R("boiler_soot", 0) if g_idx == 0 else R("gunmetal_blue", g_idx))
        # Mirror right leg
        rx = 31 - lx
        r_idx = max(1, g_idx - 3) if g_idx > 0 else 0
        cv.set(rx, ly, R("boiler_soot", 0) if r_idx == 0 else R("boiler_soot", r_idx))

    return cv.im


# ==============================================================================
# 3. sp-ogv2-in-gas-chandelier-rug.png (48x48, 3x3 flat floor rug)
# ==============================================================================
def build_gas_chandelier_rug() -> Image.Image:
    """Sumptuous Victorian Persian/clockwork-medallion crimson & gold-trimmed
    parlor carpet with woven border tassels — pure flat top-down floor rug with
    subtle warm golden light pool at center (zero floating chandelier body!).
    """
    cv = Canvas(48, 48)
    cx, cy = 23.5, 23.5

    # Helper to warm-shift rug colors smoothly inside the central chandelier light pool
    def pool_boost(base_ramp: str, base_idx: int, x: int, y: int) -> RGBA:
        r = math.hypot(x - cx, y - cy)
        if r < 6.5:
            return R(base_ramp, base_idx + 3)
        if r < 12.5:
            return R(base_ramp, base_idx + 2)
        if r < 18.0:
            return R(base_ramp, base_idx + 1)
        return R(base_ramp, base_idx)

    # 1) Woven Fringe Tassels on Left (x=0..1) and Right (x=46..47) Loom Ends (y=3..44)
    for y in range(3, 45):
        # Group tassels into neat 2px knotted clusters separated by 1px gaps
        if (y - 3) % 3 == 2:
            # Subtle floor shadow / knot gap at inner root only
            cv.set(1, y, R("darkwood", 1))
            cv.set(46, y, R("darkwood", 1))
            continue
        knot = ((y - 3) % 2 == 0)
        cv.set(0, y, R("parchment_linen", 12 if knot else 10))
        cv.set(1, y, R("gilded_brass", 9) if knot else R("parchment_linen", 11))
        cv.set(46, y, R("gilded_brass", 8) if knot else R("parchment_linen", 9))
        cv.set(47, y, R("parchment_linen", 10 if knot else 8))

    # 2) Flat 1px Grounded Selvedge Perimeter & Subtle Bottom-Right Pile Thickness (x=2..45, y=2..45)
    cv.hline(3, 45, 46, R("darkwood", 1))  # razor-thin 1px flat carpet edge shadow at bottom

    for y in range(2, 46):
        for x in range(2, 46):
            dx_edge = min(x - 2, 45 - x)
            dy_edge = min(y - 2, 45 - y)
            d_edge = min(dx_edge, dy_edge)
            weave = (hash2d(x, y, 77) % 3) - 1  # -1, 0, +1 fine wool pile texture

            # Band A: Outer dark oxblood selvedge binding (d_edge == 0)
            if d_edge == 0:
                lit = (x < 24 and y == 2) or (x == 2 and y < 24)
                cv.set(x, y, R("oxblood_brick", 4 if lit else 1))
                continue

            # Band B: Outer gilded-brass & crimson pearl guard stripe (d_edge == 1)
            if d_edge == 1:
                pearl = ((x + y) % 2 == 0)
                cv.set(x, y, R("gilded_brass", 9) if pearl else R("oxblood_brick", 4))
                continue

            # Band C: Wide Victorian Persian & Mini-Gear Scroll Border (2 <= d_edge <= 5)
            if 2 <= d_edge <= 5:
                # Repeating 6px floral/gear motif along the border channel
                ux = (x - 4) % 6
                uy = (y - 4) % 6
                is_corner = (dx_edge <= 5 and dy_edge <= 5)
                if is_corner:
                    # Corner rosette square
                    cd = max(abs(dx_edge - 3.5), abs(dy_edge - 3.5))
                    if cd < 0.8:
                        cv.set(x, y, R("crimson_enamel", 8))
                    elif cd < 1.8:
                        cv.set(x, y, R("gilded_brass", 10))
                    else:
                        cv.set(x, y, R("thames_emerald", 3))
                else:
                    along = ux if dy_edge <= 5 else uy
                    across = (dy_edge - 2) if dy_edge <= 5 else (dx_edge - 2)  # 0..3
                    if along in (2, 3) and across in (1, 2):
                        # Golden rosette / mini gear blossom center
                        cv.set(x, y, R("gilded_brass", 11 if (x + y) % 2 == 0 else 9))
                    elif (along in (1, 4) and across in (1, 2)) or (along in (2, 3) and across in (0, 3)):
                        # Crimson & emerald petals
                        cv.set(x, y, R("crimson_enamel", 7) if (along + across) % 2 == 0 else R("glazed_teal", 7))
                    elif along == 0 and across in (1, 2):
                        # Connecting gold vine tendril
                        cv.set(x, y, R("antique_bronze", 8))
                    else:
                        # Deep royal-navy / slate-teal Persian border ground
                        cv.set(x, y, R("royal_navy_cloth", 2 if (x + y) % 2 == 0 else 1))
                continue

            # Band D: Inner golden-emerald guard band (d_edge == 6)
            if d_edge == 6:
                cv.set(x, y, pool_boost("gilded_brass", 8 if (x + y) % 2 == 0 else 6, x, y))
                continue

            # Band E: Inner dark burgundy outline around main crimson field (d_edge == 7)
            if d_edge == 7:
                cv.set(x, y, pool_boost("oxblood_brick", 2, x, y))
                continue

            # Main Interior Field (x=10..37, y=10..37 -> 28x28 field)
            # Check 4 Corner Quarter-Rosette Spandrels first
            c_dist = min(
                math.hypot(x - 10, y - 10),
                math.hypot(x - 37, y - 10),
                math.hypot(x - 10, y - 37),
                math.hypot(x - 37, y - 37),
            )
            if c_dist <= 6.2:
                if abs(c_dist - 5.6) < 0.7:
                    cv.set(x, y, pool_boost("gilded_brass", 9, x, y))
                elif c_dist < 2.6:
                    cv.set(x, y, pool_boost("gilded_brass", 10, x, y))
                else:
                    cv.set(x, y, pool_boost("thames_emerald", 4 + max(0, weave), x, y))
                continue

            # Central Victorian Clockwork-Rose Medallion & Warm Golden Chandelier Light Pool
            rx = x - cx
            ry = y - cy
            r = math.hypot(rx, ry)
            ang = math.atan2(ry, rx)  # -pi..pi

            # 12-tooth woven Steampunk gear ring at r in [9.2, 12.6]
            tooth_wave = math.cos(12.0 * ang)
            gear_outer = 11.4 + (1.2 if tooth_wave > 0.25 else 0.0)

            if r <= 2.2:
                # Warm golden-amber center medallion jewel bathed in overhead chandelier light pool
                cv.set(x, y, R("gaslight_amber", 12 if r < 1.1 else 10))
            elif r <= 5.2:
                # 8-point Victorian clockwork compass rose in warm crimson, antique gold & emerald
                star8 = abs(math.cos(4.0 * ang))
                if star8 > 0.65:
                    cv.set(x, y, R("gaslight_amber", 11))
                elif r < 3.6:
                    cv.set(x, y, R("crimson_enamel", 9))
                else:
                    cv.set(x, y, R("thames_emerald", 7))
            elif r <= 7.8:
                # Rich warm burgundy-crimson inner medallion ring with 8 radial gold clockwork spokes
                spoke = (abs(rx) < 0.7) or (abs(ry) < 0.7) or (abs(abs(rx) - abs(ry)) < 0.8)
                if spoke:
                    cv.set(x, y, R("gilded_brass", 11))
                else:
                    cv.set(x, y, R("burgundy_velvet", 6 if r < 6.5 else 5))
            elif r <= 9.2:
                # Warm golden-amber inner pitch circle of the clockwork medallion
                cv.set(x, y, R("gilded_brass", 11 if (x + y) % 2 == 0 else 9))
            elif r <= gear_outer:
                # Woven golden-brass 12-tooth clockwork gear ring
                is_rim = (r >= gear_outer - 0.85)
                cv.set(x, y, R("oxblood_brick", 4) if is_rim else R("gilded_brass", 9 + max(0, weave)))
            else:
                # Sumptuous Crimson Damask Wool Field with subtle tone-on-tone diamond trellis
                # and warm golden chandelier light pool fading smoothly from center!
                trellis = ((abs(x - 24) + abs(y - 24)) % 6 == 0)
                fleur = ((x - 24) % 6 == 0) and ((y - 24) % 6 == 0)
                if fleur:
                    cv.set(x, y, pool_boost("gilded_brass", 8, x, y))
                elif trellis:
                    cv.set(x, y, pool_boost("burgundy_velvet", 5 + max(0, weave), x, y))
                else:
                    # Extra warm amber-crimson glow inside r < 15.5
                    if r < 14.8 and (x + y) % 2 == 0:
                        cv.set(x, y, R("crimson_enamel", 7))
                    else:
                        cv.set(x, y, pool_boost("crimson_enamel", 4 + max(0, weave), x, y))

    return cv.im


# ==============================================================================
# 4. sp-ogv2-in-gramophone-horn-stand.png (16x32, 1x2 floor)
# ==============================================================================
def build_gramophone_horn_stand() -> Image.Image:
    """Delicate Victorian phonograph with flaring scalloped brass horn atop a
    walnut cabinet turntable stand.
    """
    cv = Canvas(16, 32)

    # 1) Grounded Base Contact Shadow (x=2..14, y=29..31)
    cv.hline(2, 13, 30, R("boiler_soot", 1))
    cv.hline(3, 12, 31, R("boiler_soot", 1))

    # 2) Walnut Turntable Cabinet Stand (x=2..13, y=16..30)
    # 2a) Short turned cabriole corner feet (x=2..3 and x=12..13, y=28..30)
    for lx, lit in ((2, True), (12, False)):
        cv.set(lx, 28, R("walnut_burl", 6 if lit else 4))
        cv.set(lx + 1, 28, R("darkwood", 2 if lit else 0))
        cv.set(lx, 29, R("walnut_burl", 5 if lit else 3))
        cv.set(lx + 1, 29, R("darkwood", 0))
        cv.set(lx, 30, R("gilded_brass", 9 if lit else 6))  # brass foot ferrule
        cv.set(lx + 1, 30, R("darkwood", 0))
    # Scalloped bottom cabinet apron at y=28
    cv.hline(4, 11, 28, R("darkwood", 0))
    cv.hline(4, 11, 29, R("boiler_soot", 1))

    # 2b) Walnut Record-Storage Cabinet Body (x=2..13, y=19..27)
    cv.stroke_rect(2, 19, 12, 9, R("darkwood", 0))
    for cy in range(20, 27):
        cv.set(3, cy, R("walnut_burl", 7))   # lit left stile
        cv.set(12, cy, R("walnut_burl", 3))  # shaded right stile
        for cx in range(4, 12):
            # Recessed louvered/paneled acoustic speaker & record door
            if cy in (21, 23, 25) and 5 <= cx <= 10:
                cv.set(cx, cy, R("darkwood", 2))
            else:
                cv.set(cx, cy, R("walnut_burl", 6 if cx < 8 else 5))
    # Tiny brass door knob at (10, 24)
    cv.set(10, 24, R("gilded_brass", 13))

    # 2c) Molded 3/4 Phonograph Plinth & Top Deck (x=1..14, y=14..19)
    # 3/4 Top plane (y=14..16), front brass-inlaid bullnose (y=17), lower plinth molding (y=18)
    cv.hline(2, 13, 14, R("darkwood", 0))
    for px in range(2, 14):
        cv.set(px, 15, R("teak_varnish", 7 if px < 9 else 6))
        cv.set(px, 16, R("walnut_burl", 7 if px < 9 else 5))
        cv.set(px, 17, R("teak_varnish", 9 if 3 <= px <= 12 else 6))
        cv.set(px, 18, R("walnut_burl", 4))
    cv.set(1, 16, R("darkwood", 0))
    cv.set(1, 17, R("darkwood", 0))
    cv.set(14, 16, R("darkwood", 0))
    cv.set(14, 17, R("darkwood", 0))
    # Brass corner brackets on phonograph box
    for bx in (2, 13):
        cv.set(bx, 17, R("gilded_brass", 12 if bx == 2 else 8))
        cv.set(bx, 18, R("gilded_brass", 9 if bx == 2 else 5))

    # Winding Hand-Crank on Right Side (x=14..15, y=18..21)
    cv.set(14, 20, R("gilded_brass", 9))
    cv.set(15, 20, R("gilded_brass", 11))
    cv.set(15, 19, R("gilded_brass", 10))
    cv.set(15, 18, R("darkwood", 3))  # wooden crank handle knob

    # 3) Turntable Platter, 78-RPM Shellac Disc & Brass Tonearm (x=3..11, y=13..16)
    # 3/4 Elliptical shellac record disc
    for rx in range(4, 11):
        cv.set(rx, 14, R("boiler_soot", 2 if rx != 5 else 6))
        cv.set(rx, 15, R("boiler_soot", 1 if rx != 9 else 5))
    cv.set(3, 15, R("british_racing_green", 6))  # green felt platter rim glimpse
    cv.set(11, 15, R("british_racing_green", 4))
    # Crimson & gold center record label
    cv.set(7, 14, R("crimson_enamel", 8))
    cv.set(7, 15, R("gilded_brass", 13))
    cv.set(8, 15, R("crimson_enamel", 7))
    # Tonearm & soundbox needle resting on right groove (x=9..11, y=13..14)
    cv.set(9, 14, R("gilded_brass", 13))
    cv.set(10, 13, R("gilded_brass", 11))
    cv.set(11, 13, R("gilded_brass", 9))

    # 4) Curved Brass Gooseneck Bracket & Flaring Scalloped Morning-Glory Horn (y=1..13)
    # Rear gooseneck elbow rising smoothly at x=10..13, y=8..13
    for gy, gx0, gx1 in ((13, 11, 12), (12, 11, 13), (11, 11, 13), (10, 11, 13), (9, 10, 12), (8, 9, 11)):
        for gx in range(gx0, gx1 + 1):
            cv.set(gx, gy, R("gilded_brass", 10 if gx == gx0 else (7 if gx < gx1 else 3)))

    # Smooth curved trumpet exterior cone tapering from wide mouth (cx=5.8, cy=5.8) back to neck (10.5, 8.5)
    for t_step in range(12):
        t = t_step / 11.0  # 0.0 = neck -> 1.0 = bell mouth
        ccx = 10.4 * (1.0 - t) + 5.8 * t
        ccy = 8.4 * (1.0 - t) + 5.8 * t
        rad = 1.2 + 3.5 * (t ** 1.35)
        for hy in range(1, 12):
            for hx in range(1, 13):
                d = math.hypot(hx - ccx, hy - ccy)
                if d <= rad:
                    lit = (hy < ccy)
                    cv.set(hx, hy, R("gilded_brass", 11 if lit else 6))

    # Flaring Scalloped Morning-Glory Horn Bell Mouth opening toward front-left (cx=5.6, cy=5.8)
    hcx, hcy = 5.6, 5.8
    for hy in range(1, 12):
        for hx in range(1, 12):
            dx = (hx - hcx) / 4.5
            dy = (hy - hcy) / 4.5
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            scallop = 1.0 + 0.09 * math.cos(8.0 * ang)
            if r <= scallop:
                td = math.hypot((hx - 7.3) / 3.9, (hy - 6.9) / 3.9)
                if r >= scallop - 0.23:
                    # Gleaming scalloped brass petal lip rim!
                    lit_rim = (dx + dy) < 0.25
                    cv.set(hx, hy, R("gilded_brass", 13 if lit_rim else 9))
                elif td < 0.30:
                    # Deep acoustic brass throat core
                    cv.set(hx, hy, R("darkwood", 1))
                elif td < 0.54:
                    cv.set(hx, hy, R("burnished_copper", 5 if (hx + hy) % 2 == 0 else 4))
                else:
                    rib = int(((ang + math.pi) / (2 * math.pi)) * 8.0) % 2 == 0
                    if (dx + dy) > 0.15:
                        cv.set(hx, hy, R("gilded_brass", 11 if rib else 9))
                    else:
                        cv.set(hx, hy, R("gilded_brass", 8 if rib else 6))

    # Crisp dark bronze 1px outer contour along top-right bell & neck curve
    for ox, oy, b_idx in ((5, 0, 4), (6, 0, 4), (7, 1, 3), (9, 2, 4), (10, 4, 4), (11, 6, 3)):
        if cv.get(ox, oy)[3] == 0:
            cv.set(ox, oy, R("gilded_brass", b_idx))

    return cv.im


# ==============================================================================
# 5. sp-ogv2-in-grandfather-gear-clock.png (16x48, 1x3 wall)
# ==============================================================================
def build_grandfather_gear_clock() -> Image.Image:
    """Tall carved mahogany grandfather clock with glowing cream-and-brass dial face,
    visible swinging brass pendulum and exposed cogs behind glass door.
    """
    cv = Canvas(16, 48)

    # 1) Grounded Base Contact Shadow (x=1..14, y=46..47)
    cv.hline(1, 14, 46, R("boiler_soot", 1))
    cv.hline(2, 13, 47, R("boiler_soot", 1))

    # 2) Carved Mahogany Plinth Base (x=1..14, y=37..46)
    # 3/4 Top plinth bevel ledge (y=37..38)
    cv.hline(2, 13, 37, R("teak_varnish", 8))
    cv.set(1, 38, R("darkwood", 0))
    cv.hline(2, 13, 38, R("teak_varnish", 7))
    cv.set(14, 38, R("darkwood", 0))
    cv.stroke_rect(1, 39, 14, 7, R("darkwood", 0))
    for py in range(39, 45):
        cv.set(2, py, R("walnut_burl", 7))
        cv.set(13, py, R("walnut_burl", 3))
        for px in range(3, 13):
            if py == 40 and 4 <= px <= 11:
                cv.set(px, py, R("teak_varnish", 8))
            elif py == 43 and 4 <= px <= 11:
                cv.set(px, py, R("darkwood", 1))
            elif 4 <= px <= 11 and 41 <= py <= 42:
                # Burl mahogany inlaid medallion with tiny brass corner studs
                cv.set(px, py, R("walnut_burl", 6 if px < 8 else 5))
            else:
                cv.set(px, py, R("walnut_burl", 4))
    cv.set(4, 41, R("gilded_brass", 10))
    cv.set(11, 41, R("gilded_brass", 8))
    # Bracket feet notch at bottom center (x=5..10, y=45)
    cv.hline(5, 10, 45, R("boiler_soot", 1))

    # 3) Tall Waist Case & Glazed Pendulum/Clockwork Door (x=2..13, y=18..36)
    cv.stroke_rect(2, 18, 12, 19, R("darkwood", 0))
    for wy in range(18, 37):
        cv.set(2, wy, R("darkwood", 0))
        cv.set(3, wy, R("walnut_burl", 7 if wy < 30 else 6))   # lit left mahogany stile
        cv.set(12, wy, R("walnut_burl", 4))                     # shaded right mahogany stile
        cv.set(13, wy, R("darkwood", 0))
    # Inner gilded-brass glass bezel frame (x=4..11, y=19..35)
    cv.hline(4, 11, 18, R("darkwood", 1))  # hood overhang shadow
    cv.stroke_rect(4, 19, 8, 17, R("gilded_brass", 6))
    cv.vline(4, 19, 35, R("gilded_brass", 9))
    cv.hline(4, 11, 35, R("gilded_brass", 9))  # 3/4 upward-facing bottom brass sill!

    # Deep dark clockwork interior cavity behind glass (x=5..10, y=20..34)
    cv.fill_rect(5, 20, 6, 15, R("darkwood", 0))

    # 3a) Exposed Interlocking Brass & Copper Clockwork Cogs (y=20..25)
    # Upper-left brass cog centered at (6, 22)
    for dx, dy, b_idx in (
        (0, -1, 12), (-1, 0, 11), (1, 0, 9), (0, 1, 8),
        (-1, -1, 9), (1, -1, 10), (-1, 1, 7), (1, 1, 8),
    ):
        cv.set(6 + dx, 22 + dy, R("gilded_brass", b_idx))
    cv.set(6, 22, R("darkwood", 1))
    # Meshing copper escapement wheel centered at (9, 24)
    for dx, dy, c_idx in (
        (0, -1, 10), (-1, 0, 9), (1, 0, 7), (0, 1, 6),
        (-1, -1, 8), (1, 1, 5),
    ):
        cv.set(9 + dx, 24 + dy, R("burnished_copper", c_idx))
    cv.set(9, 24, R("gilded_brass", 12))

    # Hanging cylindrical bronze drive weight on left (x=5..6, y=25..29)
    for wy in range(25, 30):
        cv.set(5, wy, R("antique_bronze", 10 if wy == 25 else 9))
        cv.set(6, wy, R("antique_bronze", 5))

    # 3b) Swinging Gleaming Brass Pendulum Rod & Convex Bob (y=20..33)
    cv.set(8, 20, R("gilded_brass", 10))
    cv.set(8, 21, R("gilded_brass", 11))
    for ry in range(22, 30):
        px = 8 if ry < 26 else 9
        cv.set(px, ry, R("gilded_brass", 11))
    # Round 3x3/4x3 gleaming brass pendulum bob swung slightly right at (x=7..10, y=30..33)
    bob_pixels = [
        (8, 30, 13), (9, 30, 11),
        (7, 31, 13), (8, 31, 12), (9, 31, 10), (10, 31, 7),
        (7, 32, 11), (8, 32, 10), (9, 32, 8), (10, 32, 5),
        (8, 33, 8), (9, 33, 6),
    ]
    for bx, by, b_idx in bob_pixels:
        cv.set(bx, by, R("gilded_brass", b_idx))
    cv.set(8, 31, R("white", 6))  # crisp specular pinpoint on convex bob

    # 3c) Diagonal Glass Door Reflection Streaks & Brass Door Latch
    for gx, gy in ((5, 22), (6, 21), (5, 31), (6, 30), (7, 29)):
        cv.set(gx, gy, R("canal_oil_sheen", 11))
    cv.set(12, 27, R("gilded_brass", 12))  # brass waist-door keyhole

    # 4) Upper Clock Hood, Swan-Neck Pediment & Glowing Cream-and-Brass Dial (x=1..14, y=0..17)
    # Central gleaming brass spire finial (x=7..8, y=0..3)
    cv.set(7, 0, R("gilded_brass", 13))
    cv.set(8, 0, R("gilded_brass", 9))
    cv.set(7, 1, R("gilded_brass", 12))
    cv.set(8, 1, R("gilded_brass", 8))
    cv.set(7, 2, R("gilded_brass", 10))
    cv.set(8, 2, R("gilded_brass", 6))

    # Carved Twin Swan-Neck Mahogany Scrolls & 3/4 Stepped Hood Cornice (y=1..5)
    for hx in (2, 3, 4, 5, 10, 11, 12, 13):
        top_y = 1 if hx in (3, 4, 11, 12) else 2
        cv.set(hx, top_y, R("darkwood", 0))
        cv.set(hx, top_y + 1, R("teak_varnish", 8 if hx < 8 else 6))
        for fy in range(top_y + 2, 5):
            cv.set(hx, fy, R("walnut_burl", 6 if hx < 8 else 4))
    # Rosette brass bosses in swan-neck scroll eyes
    cv.set(4, 2, R("gilded_brass", 12))
    cv.set(11, 2, R("gilded_brass", 10))
    cv.hline(1, 14, 4, R("teak_varnish", 8))
    cv.set(1, 4, R("darkwood", 0))
    cv.set(14, 4, R("darkwood", 0))
    cv.hline(1, 14, 5, R("darkwood", 0))
    for gx in range(2, 14):
        cv.set(gx, 5, R("gilded_brass", 10 if gx < 8 else 7))

    # Hood Cabinet Frame & Turned Brass-Capped Colonnettes (x=1..14, y=6..17)
    cv.stroke_rect(1, 6, 14, 12, R("darkwood", 0))
    for hy in range(6, 17):
        # Left colonnette (x=2) & right colonnette (x=13)
        cap = hy in (6, 16)
        cv.set(2, hy, R("gilded_brass", 12) if cap else R("teak_varnish", 8))
        cv.set(3, hy, R("walnut_burl", 5))
        cv.set(12, hy, R("walnut_burl", 3))
        cv.set(13, hy, R("gilded_brass", 9) if cap else R("walnut_burl", 4))
    # Projecting 3/4 hood collar molding at y=16..17
    cv.hline(2, 13, 16, R("teak_varnish", 8))
    cv.hline(1, 14, 17, R("darkwood", 0))

    # Glowing Cream-and-Brass Clock Dial Face (x=4..11, y=6..15 -> 8x10 arched plate)
    # Upper moon-phase arched lunette (x=5..10, y=6..7)
    for lx in range(5, 11):
        cv.set(lx, 6, R("stained_sapphire", 5 if lx not in (7, 8) else 7))
        cv.set(lx, 7, R("stained_sapphire", 6))
    cv.set(4, 6, R("gilded_brass", 9))
    cv.set(11, 6, R("gilded_brass", 6))
    cv.set(4, 7, R("gilded_brass", 10))
    cv.set(11, 7, R("gilded_brass", 7))
    # Tiny golden moon & star in lunette
    cv.set(7, 6, R("gaslight_amber", 13))
    cv.set(8, 7, R("gaslight_amber", 12))
    cv.set(9, 6, R("gilded_brass", 11))

    # Main 8x8 Square Brass Plate with Circular Glowing Cream Dial (x=4..11, y=8..15)
    dcx, dcy = 7.5, 11.5
    for dy in range(8, 16):
        for dx in range(4, 12):
            r = math.hypot(dx - dcx, dy - dcy)
            if r >= 3.7:
                # Ornate gilded-brass spandrel corners
                cv.set(dx, dy, R("gilded_brass", 11 if (dx + dy) < 19 else 7))
            elif r >= 3.0:
                # Brass chapter-ring bezel
                cv.set(dx, dy, R("gilded_brass", 12 if dx < 8 else 8))
            else:
                # Illuminated warm cream-amber clock dial face
                cv.set(dx, dy, R("gaslight_amber", 13 if r < 1.8 else 12))

    # Crisp dark Roman-numeral cardinal ticks & clock hands (set at ~10:10)
    for tx, ty in ((7, 9), (8, 9), (5, 11), (10, 11), (7, 14), (8, 14)):
        cv.set(tx, ty, R("warm_gas_stone", 2))
    cv.set(7, 11, R("darkwood", 0))  # center arbor
    cv.set(8, 12, R("darkwood", 0))
    cv.set(6, 10, R("darkwood", 0))  # hour hand up-left (10 o'clock)
    cv.set(9, 10, R("darkwood", 0))  # minute hand up-right (2 o'clock)
    cv.set(10, 10, R("darkwood", 1))

    return cv.im


# ==============================================================================
# 6. sp-ogv2-in-iron-frame-bunk-bed.png (32x48, 2x3 floor)
# ==============================================================================
def build_iron_frame_bunk_bed() -> Image.Image:
    """Riveted dark iron crew/inn bunk bed with brass corner finials, neatly tucked
    crimson/cream wool blankets & plump pillows, side iron ladder.
    """
    cv = Canvas(32, 48)

    # 1) Grounded Base Contact Shadow (x=2..30, y=45..47)
    cv.hline(2, 29, 46, R("boiler_soot", 1))
    cv.hline(3, 29, 47, R("boiler_soot", 1))

    # Helper to draw a bunk mattress tier (pillow + cream sheet fold + tucked crimson wool blanket + iron frame)
    def draw_bunk_tier(y_top: int, shaded: bool) -> None:
        # y_top is top of pillow region; tier spans y_top .. y_top + 17 (18px tall)
        # 1) Mattress base block (x=4..25, y=y_top+1 .. y_top+15)
        for my in range(y_top + 1, y_top + 16):
            for mx in range(4, 26):
                if mx in (4, 25):
                    cv.set(mx, my, R("darkwood", 0))
                elif my <= y_top + 4:
                    # Shaded oatmeal/slate mattress ticking under-layer behind plump cream pillow
                    c_idx = (5 if mx < 16 else 4) if shaded else (8 if mx < 16 else 6)
                    cv.set(mx, my, R("parchment_linen", c_idx))
                elif my <= y_top + 6:
                    # Crisp 2px folded-back cream wool top sheet collar!
                    if my == y_top + 6:
                        cv.set(mx, my, R("oxblood_brick", 2))  # crisp fold shadow onto crimson blanket
                    else:
                        c_idx = (11 if mx < 18 else 9) if shaded else (13 if mx < 18 else 11)
                        cv.set(mx, my, R("parchment_linen", c_idx))
                else:
                    # Generous, neatly tucked rich crimson wool crew/inn blanket (y_top+7 .. y_top+15)
                    rel_y = my - (y_top + 7)
                    in_shadow = shaded and (rel_y < 2)
                    if my == y_top + 12:
                        # Woven golden-brass crew stripe near foot of crimson wool blanket
                        b_idx = 6 if in_shadow else (10 if mx < 18 else 8)
                        cv.set(mx, my, R("gilded_brass", b_idx))
                    elif my == y_top + 15:
                        cv.set(mx, my, R("oxblood_brick", 3 if mx >= 16 else 4))
                    else:
                        weave = ((mx + my) % 3 == 0)
                        base = 4 if in_shadow else (7 if rel_y <= 4 else 6)
                        if mx >= 21:
                            base -= 1
                        if weave:
                            base -= 1
                        cv.set(mx, my, R("crimson_enamel", max(2, base)))

        # 2) Twin Plump Cream Pillows resting side-by-side at head of bunk (x=6..14 & x=15..23, y=y_top .. y_top+4)
        for px0, px1 in ((6, 14), (15, 23)):
            for py in range(y_top, y_top + 5):
                inset = 1 if py in (y_top, y_top + 4) else 0
                for px in range(px0 + inset, px1 + 1 - inset):
                    if py == y_top or px in (px0 + inset, px1 - inset):
                        cv.set(px, py, R("parchment_linen", 4 if shaded else 6))
                    elif py == y_top + 4:
                        cv.set(px, py, R("parchment_linen", 5 if shaded else 7))
                    else:
                        hi = (py == y_top + 1 and px < px1 - 1)
                        if shaded:
                            cv.set(px, py, R("parchment_linen", 12 if hi else 10))
                        else:
                            cv.set(px, py, R("white", 6) if hi else R("parchment_linen", 13 if px < (px0 + px1) // 2 + 1 else 11))

        # 3) Riveted Dark Cast-Iron Side/Front Frame Rail (x=4..25, y=y_top+16 .. y_top+17)
        for rx in range(4, 26):
            cv.set(rx, y_top + 16, R("gunmetal_blue", 7 if rx < 16 else 5))
            cv.set(rx, y_top + 17, R("boiler_soot", 0))
            if rx % 4 == 2:
                # Gleaming iron/brass rivets along mattress girder
                cv.set(rx, y_top + 16, R("gilded_brass", 10 if rx < 16 else 7))

    # 2) Back Iron Headboard Spindles & Arched Rail (x=4..25, y=1..6 for upper, y=21..25 for lower)
    # Upper arched iron headboard
    for hx in range(4, 26):
        arch_y = 1 if 8 <= hx <= 21 else 2
        cv.set(hx, arch_y, R("boiler_soot", 0))
        cv.set(hx, arch_y + 1, R("gunmetal_blue", 8 if hx < 16 else 5))
        if hx % 3 == 0:
            cv.vline(hx, arch_y + 2, 6, R("boiler_soot", 3))
    cv.set(14, 2, R("gilded_brass", 11))  # center brass boss on headboard arch
    cv.set(15, 2, R("gilded_brass", 9))

    # 3) Draw Lower Bunk Tier first (y_top = 25 -> spans y=25..42), then cast upper-bunk shadow
    draw_bunk_tier(25, shaded=True)
    # Under-bunk shadow on floor between lower iron rail (y=42) and floor (y=45)
    cv.fill_rect(5, 43, 20, 3, R("boiler_soot", 1))

    # Lower arched iron footboard rail (x=5..24, y=38..42)
    cv.hline(5, 24, 38, R("gunmetal_blue", 7))
    cv.hline(5, 24, 39, R("boiler_soot", 1))
    for sx in range(7, 24, 4):
        cv.vline(sx, 39, 41, R("boiler_soot", 3))

    # 4) Draw Upper Bunk Tier (y_top = 5 -> spans y=5..22)
    draw_bunk_tier(5, shaded=False)
    # Drop shadow cast directly beneath upper bunk girder onto top of lower bunk cavity (y=23..24)
    cv.hline(5, 24, 23, R("darkwood", 0))
    cv.hline(5, 24, 24, R("darkwood", 1))

    # Upper Bunk Safety Guardrail & Arched Footboard Bar (x=5..22, y=17..21 — leaves x=22..25 open for ladder entry!)
    cv.hline(5, 21, 17, R("gunmetal_blue", 8))
    cv.hline(5, 21, 18, R("boiler_soot", 1))
    for sx in (8, 12, 16, 20):
        cv.vline(sx, 18, 21, R("gunmetal_blue", 5))
    cv.vline(21, 17, 21, R("gilded_brass", 9))  # brass entry post beside ladder opening

    # 5) Four Riveted Dark Cast-Iron Corner Posts & Gleaming Brass Finials
    # Back-left (x=2..3, y=2..26) & Front-left (x=2..3, y=13..46) share column x=2..3 in 3/4 view;
    # Wait: offsetting back posts inward by 1px (back at x=3..4, front at x=2..3; right back at x=25..26, front at x=26..27)
    # makes ALL FOUR brass corner finials (2 back at y=0..2, 2 front at y=13..15) clearly distinct in 3/4!
    # Back-Left Finial (x=4..5, y=0..2) & Back-Right Finial (x=24..25, y=0..2)
    for fx, lit in ((4, True), (24, False)):
        cv.set(fx, 0, R("gilded_brass", 13 if lit else 11))
        cv.set(fx + 1, 0, R("gilded_brass", 9 if lit else 7))
        cv.set(fx, 1, R("gilded_brass", 12 if lit else 10))
        cv.set(fx + 1, 1, R("gilded_brass", 7 if lit else 5))
        cv.set(fx, 2, R("boiler_soot", 2))
        cv.set(fx + 1, 2, R("boiler_soot", 0))

    # Full-height Left & Right Riveted Iron Structural Columns (x=2..3 left, x=25..26 right, y=3..46)
    for px0, lit in ((2, True), (25, False)):
        for py in range(3, 47):
            if py in (22, 42):
                # Brass structural collar joint rings at bunk girder levels
                cv.set(px0, py, R("gilded_brass", 12 if lit else 9))
                cv.set(px0 + 1, py, R("gilded_brass", 7 if lit else 5))
            elif py == 46:
                cv.set(px0, py, R("gilded_brass", 9 if lit else 6))  # brass floor foot pad
                cv.set(px0 + 1, py, R("boiler_soot", 0))
            else:
                cv.set(px0, py, R("gunmetal_blue", 8 if lit else 6))
                cv.set(px0 + 1, py, R("boiler_soot", 1 if lit else 0))
                if py % 5 == 0:
                    cv.set(px0, py, R("gunmetal_blue", 10 if lit else 8))
        # Upper Corner Brass Finials crowning main posts at y=1..2
        cv.set(px0, 1, R("gilded_brass", 13 if lit else 11))
        cv.set(px0 + 1, 1, R("gilded_brass", 9 if lit else 7))
        cv.set(px0, 2, R("gilded_brass", 11 if lit else 8))
        cv.set(px0 + 1, 2, R("gilded_brass", 6 if lit else 4))

    # Foreground Footboard Corner Finials (projected forward at y=14..16 on x=2..3 and x=25..26)
    for px0, lit in ((2, True), (25, False)):
        cv.set(px0, 14, R("gilded_brass", 13 if lit else 11))
        cv.set(px0 + 1, 14, R("gilded_brass", 10 if lit else 7))
        cv.set(px0, 15, R("gilded_brass", 11 if lit else 9))
        cv.set(px0 + 1, 15, R("gilded_brass", 6 if lit else 4))

    # 6) Side Riveted Iron & Brass-Rung Crew Ladder Mounted on Right Front-Side (x=23..29, y=18..46)
    # Hooked brass top brackets clipping onto upper girder at y=18..20
    cv.set(23, 18, R("gilded_brass", 12))
    cv.set(24, 18, R("gilded_brass", 10))
    cv.set(28, 18, R("gilded_brass", 10))
    cv.set(29, 18, R("gilded_brass", 7))
    # Twin vertical iron ladder stiles (x=24 and x=29, y=19..46)
    for ly in range(19, 47):
        cv.set(23, ly, R("boiler_soot", 0))
        cv.set(24, ly, R("gunmetal_blue", 9))
        cv.set(28, ly, R("gunmetal_blue", 7))
        cv.set(29, ly, R("boiler_soot", 0))
    # 5 Crisp Brass-Treaded Horizontal Rungs (y=22, 27, 32, 37, 42)
    for ry in (22, 27, 32, 37, 42):
        for rx in range(25, 28):
            cv.set(rx, ry, R("gilded_brass", 11 if rx < 27 else 8))
            cv.set(rx, ry + 1, R("boiler_soot", 0))

    return cv.im


# ==============================================================================
# 7. sp-ogv2-in-leather-chesterfield-sofa.png (48x32, 3x2 floor)
# ==============================================================================
def build_leather_chesterfield_sofa() -> Image.Image:
    """Plush tufted burgundy/mahogany leather Victorian Chesterfield sofa with
    rolled arms, brass nailhead studs, warm wooden feet.
    """
    cv = Canvas(48, 32)

    # 1) Grounded Base Contact Shadow (x=2..45, y=28..30)
    cv.hline(3, 44, 29, R("boiler_soot", 1))
    cv.hline(4, 43, 30, R("boiler_soot", 1))

    # 2) Four Warm Turned Mahogany Bun Feet with Brass Casters (y=26..29)
    for fx0, lit in ((4, True), (15, True), (30, False), (40, False)):
        if fx0 in (15, 30):
            # Subtle recessed center support feet
            cv.hline(fx0, fx0 + 2, 27, R("darkwood", 2))
            cv.hline(fx0, fx0 + 2, 28, R("darkwood", 0))
            continue
        for dy, w_idx in ((0, 7), (1, 6), (2, 4)):
            cv.set(fx0, 26 + dy, R("darkwood", 0))
            cv.set(fx0 + 1, 26 + dy, R("teak_varnish", w_idx if lit else w_idx - 1))
            cv.set(fx0 + 2, 26 + dy, R("walnut_burl", (w_idx - 1) if lit else (w_idx - 2)))
            cv.set(fx0 + 3, 26 + dy, R("darkwood", 0))
        # Gleaming brass caster wheel tip at y=29
        cv.set(fx0 + 1, 29, R("gilded_brass", 11 if lit else 8))
        cv.set(fx0 + 2, 29, R("gilded_brass", 7 if lit else 5))

    # 3) Deep Rolled Chesterfield Backrest Top Cylinder (x=4..43, y=3..8)
    for bx in range(4, 44):
        # Gentle camel-back rise at center and rolled corners
        top_y = 3 if 7 <= bx <= 40 else 4
        cv.set(bx, top_y, R("darkwood", 0))
        cv.set(bx, top_y + 1, R("oxblood_brick", 10 if bx < 34 else 8))  # glossy top-left leather highlight!
        cv.set(bx, top_y + 2, R("oxblood_brick", 8 if bx < 36 else 6))
        cv.set(bx, top_y + 3, R("oxblood_brick", 6))
        # Subtle vertical leather pleat creases along the top roll every 6px
        if bx % 6 == 2 and 8 <= bx <= 39:
            cv.set(bx, top_y + 1, R("oxblood_brick", 7))
            cv.set(bx, top_y + 2, R("oxblood_brick", 4))

    # 4) Diamond-Tufted Burgundy/Mahogany Leather Backrest Wall (x=8..39, y=7..16)
    for ty in range(7, 17):
        for tx in range(8, 40):
            # Diamond Chesterfield tufting lattice (period 6px x 4px)
            u = (tx - 9) % 6
            v = (ty - 8) % 4
            is_btn1 = (u == 0 and v == 0)
            is_btn2 = (u == 3 and v == 2)
            # Diagonal crease lines connecting buttons: |u - 1.5*v| ~ 0
            crease = (
                (u == 1 and v == 1)
                or (u == 2 and v == 1)
                or (u == 4 and v == 1)
                or (u == 5 and v == 1)
                or (u == 1 and v == 3)
                or (u == 2 and v == 3)
                or (u == 4 and v == 3)
                or (u == 5 and v == 3)
            )
            if is_btn1 or is_btn2:
                # Deep sunken button dimple
                cv.set(tx, ty, R("darkwood", 0))
            elif (u == 1 and v == 0) or (u == 4 and v == 2):
                # Puffed upper-left catchlight immediately right/below sunken button
                cv.set(tx, ty, R("oxblood_brick", 9 if ty < 14 else 7))
            elif crease:
                cv.set(tx, ty, R("oxblood_brick", 3))
            else:
                base = 7 if ty <= 11 else (6 if ty <= 14 else 4)
                if tx > 32:
                    base -= 1
                cv.set(tx, ty, R("oxblood_brick", base))

    # 5) Three Tailored Plump Bench Seat Cushions (x=9..38, y=15..22)
    for c_idx, (cx0, cx1) in enumerate(((9, 18), (19, 28), (29, 38))):
        for sy in range(15, 23):
            for sx in range(cx0, cx1 + 1):
                if sx in (cx0, cx1):
                    # Cushion piping seam
                    cv.set(sx, sy, R("darkwood", 1) if sx == cx1 else R("oxblood_brick", 8))
                elif sy == 15:
                    # Tucked shadow crease where seat meets tufted backrest
                    cv.set(sx, sy, R("darkwood", 1))
                elif sy == 16:
                    cv.set(sx, sy, R("oxblood_brick", 6))
                elif sy in (17, 18, 19):
                    # 3/4 Top plane of plush leather seat cushion with soft center sheen
                    mid_d = abs(sx - (cx0 + cx1) / 2.0)
                    hi = (mid_d < 2.8 and sy in (17, 18) and c_idx < 2)
                    cv.set(sx, sy, R("oxblood_brick", 9 if hi else (7 if sx < 32 else 6)))
                elif sy == 20:
                    # Rounded bullnose front piping highlight of seat cushion!
                    cv.set(sx, sy, R("oxblood_brick", 9 if sx < 33 else 8))
                elif sy == 21:
                    cv.set(sx, sy, R("oxblood_brick", 5))
                else:
                    cv.set(sx, sy, R("darkwood", 1))

    # 6) Tufted Front Apron Rail, Carved Mahogany Base Trim & Brass Nailhead Row (x=4..43, y=23..26)
    for ax in range(4, 44):
        cv.set(ax, 23, R("oxblood_brick", 5 if ax < 32 else 4))
        # Continuous horizontal row of gleaming brass nailhead tacks at y=24!
        if ax % 2 == 0 and 5 <= ax <= 42:
            cv.set(ax, 24, R("gilded_brass", 12 if ax < 28 else 9))
        else:
            cv.set(ax, 24, R("oxblood_brick", 3))
        # Warm carved mahogany lower rail molding at y=25..26
        cv.set(ax, 25, R("walnut_burl", 6 if ax < 30 else 4))
        cv.set(ax, 26, R("darkwood", 0))

    # 7) Plump Outward-Rolled Scroll Arms with Brass-Studded Front Spirals (Left x=1..9, Right x=38..46, y=6..23)
    # 7a) Left Rolled Arm (x=1..9, y=5..23)
    for ay in range(5, 15):
        x_lo = 3 if ay < 8 else (2 if ay < 11 else 1)
        for ax in range(x_lo, 9):
            if ax == x_lo or ay == 5:
                cv.set(ax, ay, R("darkwood", 0))
            elif ax <= x_lo + 2:
                cv.set(ax, ay, R("oxblood_brick", 10 if ay < 12 else 8))
            elif ax <= 6:
                cv.set(ax, ay, R("oxblood_brick", 7))
            else:
                cv.set(ax, ay, R("oxblood_brick", 4))
                if ax == 8 and ay >= 10:
                    cv.set(ax, ay, R("darkwood", 1))

    # Front Scroll Face of Left Arm (cx=5.0, cy=17.5, radius ~4.2 -> x=1..9, y=13..22)
    for ay in range(13, 23):
        for ax in range(1, 10):
            r = math.hypot(ax - 5.0, ay - 17.5)
            if r > 4.4:
                continue
            if r >= 3.5:
                cv.set(ax, ay, R("darkwood", 0) if (ax + ay) > 22 else R("oxblood_brick", 4))
            else:
                cv.set(ax, ay, R("oxblood_brick", 8 if (ax + ay) < 22 else 5))
    # Brass nailhead spiral ring on Left Scroll Face + Mahogany scroll rosette center
    cv.set(5, 17, R("walnut_burl", 6))
    cv.set(5, 18, R("darkwood", 1))
    for nx, ny, b_idx in (
        (4, 15, 13), (6, 15, 12), (7, 17, 11), (7, 19, 10),
        (5, 20, 11), (3, 19, 12), (3, 17, 13), (4, 22, 11), (6, 22, 10),
    ):
        cv.set(nx, ny, R("gilded_brass", b_idx))

    # 7b) Right Rolled Arm (x=38..46, y=5..23)
    for ay in range(5, 15):
        x_hi = 44 if ay < 8 else (45 if ay < 11 else 46)
        for ax in range(39, x_hi + 1):
            if ax == x_hi or ay == 5:
                cv.set(ax, ay, R("darkwood", 0))
            elif ax == 39:
                cv.set(ax, ay, R("oxblood_brick", 8))  # inner left edge catching top-left light!
            elif ax <= 42:
                cv.set(ax, ay, R("oxblood_brick", 7))
            else:
                cv.set(ax, ay, R("oxblood_brick", 4))

    # Front Scroll Face of Right Arm (cx=42.0, cy=17.5, radius ~4.2 -> x=38..46, y=13..22)
    for ay in range(13, 23):
        for ax in range(38, 47):
            r = math.hypot(ax - 42.0, ay - 17.5)
            if r > 4.4:
                continue
            if r >= 3.5:
                cv.set(ax, ay, R("darkwood", 0) if ax >= 44 or ay >= 20 else R("oxblood_brick", 4))
            else:
                cv.set(ax, ay, R("oxblood_brick", 7 if (ax - 38 + ay - 13) < 8 else 4))
    # Brass nailhead spiral ring on Right Scroll Face
    cv.set(42, 17, R("walnut_burl", 5))
    cv.set(42, 18, R("darkwood", 0))
    for nx, ny, b_idx in (
        (41, 15, 12), (43, 15, 10), (44, 17, 9), (44, 19, 8),
        (42, 20, 9), (40, 19, 11), (40, 17, 12), (41, 22, 9), (43, 22, 8),
    ):
        cv.set(nx, ny, R("gilded_brass", b_idx))

    return cv.im


# ==============================================================================
# 8. sp-ogv2-in-luggage-steamer-stack.png (32x32, 2x2 floor)
# ==============================================================================
def build_luggage_steamer_stack() -> Image.Image:
    """Stacked brass-bound leather Victorian steamer trunks & travel valise
    with buckled straps and brass corner plates.
    """
    cv = Canvas(32, 32)

    # 1) Grounded Base Contact Shadow (x=1..30, y=28..30)
    cv.hline(2, 29, 29, R("boiler_soot", 1))
    cv.hline(3, 28, 30, R("boiler_soot", 1))

    # 2) Bottom Large Brass-Bound Saddle-Leather & Walnut Steamer Trunk (x=2..29, y=15..28)
    # True 3/4 box: top lid plane (y=15..19, x=2..25 shifted to x=5..28), front face (x=2..24, y=20..28),
    # right side end-panel receding up-right (x=25..28, y=16..27)
    # 2a) 3/4 Top Lid Surface (y=15..19)
    for ty in range(15, 20):
        shift = 19 - ty  # 4..0
        x_lo = 2 + (shift // 2)
        x_hi = 25 + (shift + 1) // 2
        for tx in range(x_lo, x_hi + 1):
            if ty == 15 or tx in (x_lo, x_hi):
                cv.set(tx, ty, R("darkwood", 0))
            elif tx in (x_lo + 1, x_hi - 1):
                cv.set(tx, ty, R("gilded_brass", 10 if tx < 16 else 7))
            else:
                cv.set(tx, ty, R("oiled_leather", 7 if ty <= 17 else 8))

    # 2b) Front Face of Large Steamer Trunk (x=2..24, y=20..28)
    cv.stroke_rect(2, 20, 23, 9, R("darkwood", 0))
    for fy in range(21, 28):
        for fx in range(3, 24):
            # Horizontal wooden/brass slat batten across middle at fy == 24
            if fy == 24:
                cv.set(fx, fy, R("walnut_burl", 4))
            else:
                grain = ((fx + fy) % 4 == 0)
                cv.set(fx, fy, R("oiled_leather", 5 if grain else 6))
    # Gleaming gilded-brass front lid rim (y=20) & L-shaped corner plates
    cv.hline(3, 23, 20, R("gilded_brass", 11))
    for cx0, cy0, hi in ((2, 20, 13), (22, 20, 10), (2, 26, 11), (22, 26, 8)):
        for dy in range(3):
            for dx in range(3):
                if dx in (0, 2) and dy in (0, 2) and (cx0 in (2, 22) and dy == 2 and dx in (0, 2)):
                    continue
                cv.set(cx0 + dx, cy0 + dy, R("gilded_brass", hi if (dx + dy) <= 1 else hi - 4))
        cv.set(cx0, cy0, R("darkwood", 0) if cx0 == 2 and cy0 == 28 else R("gilded_brass", hi - 2))
    # Restore crisp 1px darkwood bottom outline on corners
    cv.hline(2, 24, 28, R("darkwood", 0))
    cv.vline(2, 20, 28, R("darkwood", 0))

    # Twin Vertical Oxblood Leather Buckled Straps on Large Trunk (x=7..8 and x=18..19)
    for sx in (7, 18):
        # Over top lid (y=16..19) & down front face (y=20..27)
        for sy in range(16, 20):
            cv.set(sx + 1, sy, R("oxblood_brick", 7))
            cv.set(sx + 2, sy, R("oxblood_brick", 5))
        for sy in range(20, 28):
            cv.set(sx, sy, R("oxblood_brick", 6))
            cv.set(sx + 1, sy, R("oxblood_brick", 4))
        # Square gilded-brass strap buckle at y=22..23
        cv.set(sx, 22, R("gilded_brass", 13))
        cv.set(sx + 1, 22, R("gilded_brass", 10))
        cv.set(sx, 23, R("gilded_brass", 10))
        cv.set(sx + 1, 23, R("gilded_brass", 7))

    # Central Ornate Brass Trunk Lock Hasp & Keyhole Plate (x=12..14, y=20..24)
    for ly in range(20, 25):
        for lx in range(12, 15):
            cv.set(lx, ly, R("gilded_brass", 12 if (lx == 12 and ly <= 22) else 9))
    cv.set(13, 22, R("darkwood", 0))  # keyhole slot
    cv.set(13, 23, R("darkwood", 0))

    # Vintage Airship/Port Travel Sticker Label on Front-Left (x=4..5, y=22..23)
    cv.set(4, 22, R("aether_cyan", 9))
    cv.set(5, 22, R("parchment_linen", 13))
    cv.set(4, 23, R("parchment_linen", 11))
    cv.set(5, 23, R("crimson_enamel", 8))

    # 2c) 3/4 Right End-Panel of Large Trunk with Leather Grab-Handle (x=25..28, y=16..27)
    for ey in range(16, 28):
        top_lim = 15 + (ey - 16) // 3
        for ex in range(25, 29):
            if ex == 28 or ey == 27:
                cv.set(ex, ey, R("darkwood", 0))
            elif ey <= 17:
                cv.set(ex, ey, R("gilded_brass", 7))
            else:
                cv.set(ex, ey, R("oiled_leather", 3 if ex == 27 else 4))
    # Side leather loop handle
    cv.set(26, 21, R("gilded_brass", 9))
    cv.set(27, 21, R("darkwood", 1))
    cv.set(26, 22, R("oiled_leather", 7))

    # 3) Middle Stacked Crimson-Burgundy Leather Trunk (x=4..21, y=8..17)
    # Contact shadow onto bottom trunk lid at y=18
    cv.hline(5, 21, 18, R("darkwood", 1))
    # 3/4 Top plane of middle trunk (x=5..21, y=8..11)
    for ty in range(8, 12):
        x_lo = 4 + (11 - ty) // 2
        x_hi = 20 + (11 - ty) // 2
        for tx in range(x_lo, x_hi + 1):
            if ty == 8 or tx in (x_lo, x_hi):
                cv.set(tx, ty, R("darkwood", 0))
            else:
                cv.set(tx, ty, R("oxblood_brick", 8 if ty <= 10 else 9))
    # Front face of middle trunk (x=4..19, y=12..17) + right side (x=20..21, y=9..16)
    cv.stroke_rect(4, 12, 16, 6, R("darkwood", 0))
    for fy in range(13, 17):
        for fx in range(5, 19):
            cv.set(fx, fy, R("oxblood_brick", 7 if fx < 13 else 6))
    for ey in range(10, 17):
        cv.set(20, ey, R("oxblood_brick", 4))
        cv.set(21, ey, R("darkwood", 0))
    # Brass corner caps & lid trim on middle trunk
    cv.hline(5, 18, 12, R("gilded_brass", 11))
    for bx, by, hi in ((4, 12, 13), (5, 12, 11), (18, 12, 10), (19, 12, 8), (4, 16, 10), (19, 16, 8)):
        cv.set(bx, by, R("gilded_brass", hi))
    # Twin tan leather straps & buckles on middle trunk (x=7 and x=16)
    for sx in (7, 16):
        for sy in range(9, 17):
            cv.set(sx, sy, R("oiled_leather", 10 if sy < 12 else 9))
        cv.set(sx, 14, R("gilded_brass", 13))
    # Center brass clasp on middle trunk (x=11..12, y=12..14)
    cv.set(11, 12, R("gilded_brass", 13))
    cv.set(12, 12, R("gilded_brass", 10))
    cv.set(11, 13, R("gilded_brass", 11))
    cv.set(12, 13, R("darkwood", 0))

    # 4) Rolled Emerald-Plaid Traveller's Wool Blanket Roll strapped on Right of Top Lid (x=21..27, y=11..16)
    cv.hline(22, 27, 17, R("darkwood", 1))
    for ry in range(11, 17):
        for rx in range(22, 28):
            if ry in (11, 16) or rx in (22, 27):
                cv.set(rx, ry, R("darkwood", 0) if ry == 16 or rx == 27 else R("british_racing_green", 3))
            elif rx == 24:
                # Leather harness strap around wool roll
                cv.set(rx, ry, R("gilded_brass", 12) if ry == 13 else R("oiled_leather", 8))
            else:
                plaid = ((rx + ry) % 2 == 0)
                cv.set(rx, ry, R("british_racing_green", 8 if ry <= 13 else 5) if plaid else R("thames_emerald", 6))

    # 5) Top Cognac-Leather Victorian Gladstone Travel Valise (x=7..18, y=1..9)
    cv.hline(8, 18, 10, R("darkwood", 1))  # contact shadow onto crimson trunk lid
    # Arched leather carry handle at top center (x=11..14, y=1..2)
    cv.set(11, 2, R("darkwood", 2))
    cv.set(12, 1, R("oiled_leather", 10))
    cv.set(13, 1, R("oiled_leather", 8))
    cv.set(14, 2, R("darkwood", 1))
    # Rounded doctor's Gladstone bag body (x=7..18, y=3..9)
    for vy in range(3, 10):
        inset = 1 if vy == 3 else 0
        for vx in range(7 + inset, 19 - inset):
            if vy in (3, 9) or vx in (7 + inset, 18 - inset):
                cv.set(vx, vy, R("darkwood", 0))
            elif vy == 4:
                # Gleaming brass doctor-bag top clasp frame!
                cv.set(vx, vy, R("gilded_brass", 13 if vx in (12, 13) else 10))
            elif vx in (9, 16):
                # Mini vertical buckle straps
                cv.set(vx, vy, R("gilded_brass", 12) if vy == 6 else R("walnut_burl", 4))
            else:
                cv.set(vx, vy, R("oiled_leather", 11 if (vy <= 6 and vx < 15) else 8))

    return cv.im


# ==============================================================================
# 9. sp-ogv2-in-mahogany-brass-bar.png (64x32, 4x2 floor)
# ==============================================================================
def build_mahogany_brass_bar() -> Image.Image:
    """Polished mahogany pub bar counter with gleaming brass footrail,
    twin curved brass beer tap towers, frothy amber ale mugs, front paneled facade.
    """
    cv = Canvas(64, 32)

    # 1) Grounded Base Contact Shadow (x=1..62, y=28..30)
    cv.hline(2, 61, 29, R("boiler_soot", 1))
    cv.hline(3, 60, 30, R("boiler_soot", 1))

    # 2) Carved Paneled Mahogany Front Facade (x=2..61, y=13..27)
    cv.stroke_rect(2, 13, 60, 15, R("darkwood", 0))
    # Deep overhang shadow under bar bullnose at y=13
    cv.hline(3, 60, 13, R("darkwood", 0))
    cv.hline(3, 60, 14, R("darkwood", 1))
    # Dark mahogany plinth kickboard at y=25..26
    cv.hline(3, 60, 25, R("walnut_burl", 3))
    cv.hline(3, 60, 26, R("darkwood", 1))

    # 5 Fluted Mahogany Pilasters with Gilded-Brass Corbel Capitals (x=3..4, 17..18, 31..32, 45..46, 59..60)
    for px0 in (3, 17, 31, 45, 59):
        cv.set(px0, 14, R("gilded_brass", 11))
        cv.set(px0 + 1, 14, R("gilded_brass", 7))
        cv.set(px0, 15, R("gilded_brass", 9))
        cv.set(px0 + 1, 15, R("gilded_brass", 5))
        for py in range(16, 26):
            cv.set(px0, py, R("teak_varnish", 7))
            cv.set(px0 + 1, py, R("walnut_burl", 4))

    # 4 Recessed Raised-Panel Burl Mahogany Wainscoting Bays (y=15..24)
    for bx0, bx1 in ((6, 15), (20, 29), (34, 43), (48, 57)):
        cv.stroke_rect(bx0, 15, bx1 - bx0 + 1, 10, R("darkwood", 0))
        for by in range(16, 24):
            for bx in range(bx0 + 1, bx1):
                burl = ((bx * 3 + by * 2) % 5 == 0)
                cv.set(bx, by, R("walnut_burl", 7 if burl else 5))
        # Inner raised bevel catchlight (top & left) and shadow (bottom & right)
        cv.hline(bx0 + 1, bx1 - 1, 16, R("teak_varnish", 8))
        cv.vline(bx0 + 1, 16, 23, R("teak_varnish", 7))
        cv.hline(bx0 + 1, bx1 - 1, 23, R("darkwood", 1))
        cv.vline(bx1 - 1, 16, 23, R("darkwood", 1))
        # Tiny brass diamond rosette in center of each panel
        mx = (bx0 + bx1) // 2
        cv.set(mx, 19, R("gilded_brass", 10))
        cv.set(mx + 1, 20, R("gilded_brass", 7))

    # 3) Gleaming Brass Footrail Projecting in Foreground (x=2..61, y=25..29)
    # 5 Curved Cast-Brass Stanchion Brackets anchoring footrail to plinth & floor
    for sx in (5, 18, 31, 45, 58):
        cv.set(sx, 25, R("gilded_brass", 9))
        cv.set(sx, 26, R("gilded_brass", 7))
        cv.set(sx, 29, R("gilded_brass", 8))
        cv.set(sx + 1, 29, R("darkwood", 0))
    # Continuous cylindrical brass footrail tube across y=27..28 with spherical end-caps!
    cv.set(1, 27, R("gilded_brass", 12))
    cv.set(1, 28, R("gilded_brass", 6))
    cv.set(62, 27, R("gilded_brass", 9))
    cv.set(62, 28, R("gilded_brass", 4))
    for fx in range(2, 62):
        spec = 13 if (fx % 11 in (2, 3, 4)) else 11
        cv.set(fx, 27, R("gilded_brass", spec))
        cv.set(fx, 28, R("gilded_brass", 6))

    # 4) Wide 3/4 Polished Mahogany Bar Countertop (x=1..62, y=5..12)
    cv.stroke_rect(1, 5, 62, 8, R("darkwood", 0))
    # Back brass gallery rail lip along bartender edge at y=5
    for rx in range(2, 62):
        cv.set(rx, 5, R("darkwood", 0) if rx in (1, 62) else R("walnut_burl", 4))
    for cy in range(6, 12):
        for cx in range(2, 62):
            if cy == 11:
                # Moulded front bullnose highlight across entire bar!
                sheen = (cx % 16 in (4, 5, 6))
                cv.set(cx, cy, R("teak_varnish", 10 if sheen else 8))
            else:
                # Glossy diagonal bar-top varnish sheen + fine mahogany burl streaks
                diag_sheen = ((cx + cy * 2) in (28, 29, 54, 55))
                grain = (((cx // 4) + cy) % 4 == 0)
                if diag_sheen:
                    cv.set(cx, cy, R("teak_varnish", 9))
                elif grain:
                    cv.set(cx, cy, R("walnut_burl", 5))
                else:
                    cv.set(cx, cy, R("walnut_burl", 7 if cy <= 8 else 6))
    # Brass corner bindings on front bar bullnose
    for bx in (2, 3, 60, 61):
        cv.set(bx, 11, R("gilded_brass", 12 if bx < 32 else 9))
        cv.set(bx, 10, R("gilded_brass", 10 if bx < 32 else 7))

    # Recessed Perforated Brass Drip-Tray Mats under the Twin Tap Towers (x=16..24 & x=39..47, y=7..9)
    for tx0 in (16, 39):
        cv.stroke_rect(tx0, 7, 9, 3, R("darkwood", 1))
        for dx in range(1, 8):
            cv.set(tx0 + dx, 8, R("gilded_brass", 10 if dx % 2 == 1 else 5))

    # 5) Twin Curved Brass Draft Beer Tap Towers (cx=20 and cx=43, y=0..7)
    for tcx in (20, 43):
        # Flanged brass column base on bar top (y=6..7)
        for dx, b_idx in ((-1, 11), (0, 12), (1, 8)):
            cv.set(tcx + dx, 7, R("gilded_brass", b_idx))
        # Vertical brass column shaft (y=2..6) with miniature pressure-gauge boss at y=4
        for ty in range(2, 7):
            cv.set(tcx, ty, R("gilded_brass", 12))
            cv.set(tcx + 1, ty, R("gilded_brass", 7))
        cv.set(tcx, 4, R("white", 6))  # mini pressure dial glint
        # Twin curved brass swan-neck spouts branching left & right (y=2..5)
        cv.set(tcx - 1, 2, R("gilded_brass", 13))
        cv.set(tcx - 2, 3, R("gilded_brass", 12))
        cv.set(tcx - 2, 4, R("gilded_brass", 10))  # left tap nozzle tip
        cv.set(tcx + 2, 2, R("gilded_brass", 10))
        cv.set(tcx + 3, 3, R("gilded_brass", 9))
        cv.set(tcx + 3, 4, R("gilded_brass", 7))   # right tap nozzle tip
        # Turned porcelain & crimson pull-handles rising at y=0..1!
        cv.set(tcx - 1, 0, R("parchment_linen", 13))
        cv.set(tcx - 1, 1, R("crimson_enamel", 8))
        cv.set(tcx + 2, 0, R("parchment_linen", 12))
        cv.set(tcx + 2, 1, R("alchem_emerald", 7))

    # 6) Frothy Amber Ale Mugs & Bartender Props on the Polished Bar Top
    def draw_ale_mug(mx: int, my_bot: int, stout: bool = False, handle_right: bool = True) -> None:
        # Contact shadow on bar top
        cv.hline(mx, mx + 3, my_bot + 1, R("darkwood", 1))
        # Billowing frothy white-cream beer foam crown (my_bot - 4 .. my_bot - 3)
        cv.set(mx, my_bot - 4, R("white", 6))
        cv.set(mx + 1, my_bot - 4, R("white", 6))
        cv.set(mx + 2, my_bot - 4, R("cream", 5))
        cv.set(mx, my_bot - 3, R("white", 6))
        cv.set(mx + 1, my_bot - 3, R("cream", 6))
        cv.set(mx + 2, my_bot - 3, R("cream", 4))
        # Glowing golden-amber ale (or dark ruby-porter stout) glass body (my_bot - 2 .. my_bot)
        for ay in range(my_bot - 2, my_bot + 1):
            if stout:
                cv.set(mx, ay, R("oxblood_brick", 7 if ay < my_bot else 5))
                cv.set(mx + 1, ay, R("darkwood", 3))
                cv.set(mx + 2, ay, R("darkwood", 1))
            else:
                cv.set(mx, ay, R("gaslight_amber", 12))
                cv.set(mx + 1, ay, R("stained_topaz", 10 if ay < my_bot else 8))
                cv.set(mx + 2, ay, R("stained_topaz", 6))
        # Pewter/glass base rim
        cv.set(mx, my_bot, R("pewter_zinc", 9))
        cv.set(mx + 2, my_bot, R("pewter_zinc", 5))
        # Curved mug ear handle
        hx = mx + 3 if handle_right else mx - 1
        cv.set(hx, my_bot - 2, R("pewter_zinc", 9))
        cv.set(hx, my_bot - 1, R("pewter_zinc", 6))

    # Left bar customer mugs (x=7, y_bot=9 and x=12, y_bot=8)
    draw_ale_mug(7, 9, stout=False, handle_right=False)
    draw_ale_mug(11, 8, stout=False, handle_right=True)

    # Center bar folded linen bar-cloth & gleaming brass service bell (x=29..35, y=7..9)
    for nx in range(29, 33):
        cv.set(nx, 8, R("parchment_linen", 13 if nx < 31 else 11))
        cv.set(nx, 9, R("parchment_linen", 9))
    cv.set(35, 7, R("gilded_brass", 13))
    cv.set(34, 8, R("gilded_brass", 12))
    cv.set(35, 8, R("gilded_brass", 10))
    cv.set(36, 8, R("gilded_brass", 6))
    cv.hline(34, 36, 9, R("darkwood", 1))

    # Right bar customer mugs: amber ale + dark Victorian stout (x=50, y_bot=9 and x=55, y_bot=8)
    draw_ale_mug(50, 9, stout=False, handle_right=True)
    draw_ale_mug(55, 8, stout=True, handle_right=True)

    return cv.im


# ==============================================================================
# 10. sp-ogv2-in-oak-wardrobe-trunk.png (32x48, 2x3 wall)
# ==============================================================================
def build_oak_wardrobe_trunk() -> Image.Image:
    """Tall Victorian oak & brass-strapped wardrobe cabinet with paneled double doors,
    ornate crown molding, lower drawer handles.
    """
    cv = Canvas(32, 48)

    # 1) Grounded Base Contact Shadow (x=2..29, y=46..47)
    cv.hline(2, 29, 46, R("boiler_soot", 1))
    cv.hline(3, 28, 47, R("boiler_soot", 1))

    # 2) Ornate 3/4 Victorian Crown Molding & Visible Top Plane (x=1..30, y=1..8)
    # 3/4 Flat oak top roof plane behind pediment (x=3..28, y=3..5)
    cv.hline(3, 28, 3, R("darkwood", 0))
    cv.hline(3, 28, 4, R("teak_varnish", 7))
    cv.hline(2, 29, 5, R("teak_varnish", 9))
    cv.set(2, 5, R("darkwood", 0))
    cv.set(29, 5, R("darkwood", 0))

    # Carved Central Arch Pediment Crest (x=10..21, y=1..4)
    for py in range(1, 5):
        half = 7 - py
        x_lo, x_hi = 16 - half, 15 + half
        for px in range(x_lo, x_hi + 1):
            if py == 1 or px in (x_lo, x_hi):
                cv.set(px, py, R("darkwood", 0))
            elif py == 2:
                cv.set(px, py, R("teak_varnish", 10 if px < 16 else 8))
            else:
                cv.set(px, py, R("teak_varnish", 7 if px < 16 else 6))
    # Gilded-brass cresting boss in pediment center
    cv.set(15, 2, R("gilded_brass", 13))
    cv.set(16, 2, R("gilded_brass", 10))
    cv.set(15, 3, R("gilded_brass", 10))
    cv.set(16, 3, R("gilded_brass", 7))

    # Overhanging Stepped Cornice Frieze & Dentils (x=1..30, y=6..8)
    cv.stroke_rect(1, 6, 30, 3, R("darkwood", 0))
    for cx in range(2, 30):
        cv.set(cx, 6, R("teak_varnish", 8 if cx < 18 else 6))
        cv.set(cx, 7, R("gilded_brass", 11 if cx % 2 == 0 else 6))
    # Brass corner brackets on cornice
    for bx in (2, 3, 28, 29):
        cv.set(bx, 6, R("gilded_brass", 12 if bx < 16 else 8))
        cv.set(bx, 7, R("gilded_brass", 9 if bx < 16 else 6))

    # 3) Main Oak Wardrobe Body & Paneled Double Doors (x=2..29, y=9..34)
    cv.stroke_rect(2, 9, 28, 26, R("darkwood", 0))
    # Overhang shadow under crown molding at y=9
    cv.hline(3, 28, 9, R("darkwood", 1))
    # Outer vertical quarter-sawn oak stiles (x=3..4 lit, x=27..28 shaded)
    for wy in range(10, 34):
        cv.set(3, wy, R("teak_varnish", 8))
        cv.set(4, wy, R("teak_varnish", 7))
        cv.set(27, wy, R("teak_varnish", 5))
        cv.set(28, wy, R("walnut_burl", 4))

    # Left Door (x=5..15) & Right Door (x=16..26) with Center Meeting Astragal
    for dy in range(10, 34):
        for dx in range(5, 27):
            if dx == 15:
                cv.set(dx, dy, R("teak_varnish", 8))  # center overlap astragal bead
            elif dx == 16:
                cv.set(dx, dy, R("darkwood", 0))      # crisp door parting seam
            else:
                # Warm golden-oak vertical woodgrain texture
                grain = ((dx * 3 + (dy // 3)) % 5 == 0)
                base = 7 if dx < 16 else 6
                if grain:
                    base -= 1
                cv.set(dx, dy, R("teak_varnish", base))

    # Raised Chamfered Cathedral Panels on Left (x=6..13) & Right (x=18..25) Doors (y=11..32)
    for px0, px1 in ((6, 13), (18, 25)):
        # Upper tall arched/chamfered panel (y=11..26) + lower square panel (y=28..32)
        for y0, y1 in ((11, 26), (28, 32)):
            cv.stroke_rect(px0, y0, px1 - px0 + 1, y1 - y0 + 1, R("walnut_burl", 3))
            cv.hline(px0 + 1, px1 - 1, y0 + 1, R("teak_varnish", 9))
            cv.vline(px0 + 1, y0 + 1, y1 - 1, R("teak_varnish", 8))
            cv.hline(px0 + 1, px1 - 1, y1 - 1, R("walnut_burl", 4))
            cv.vline(px1 - 1, y0 + 1, y1 - 1, R("walnut_burl", 4))
            for iy in range(y0 + 2, y1 - 1):
                for ix in range(px0 + 2, px1 - 1):
                    burl = ((ix + iy * 2) % 4 == 0)
                    cv.set(ix, iy, R("oiled_leather", 9 if burl else 8))

    # Steamer-Trunk Heritage Riveted Gilded-Brass Hinge Straps across Both Doors (y=13..14 and y=29..30)
    for sy in (13, 29):
        # Left strap (x=3..8) & Right strap (x=23..28)
        for sx in range(3, 9):
            cv.set(sx, sy, R("gilded_brass", 12 if sx % 2 == 1 else 10))
            cv.set(sx, sy + 1, R("gilded_brass", 7))
        for sx in range(23, 29):
            cv.set(sx, sy, R("gilded_brass", 10 if sx % 2 == 0 else 8))
            cv.set(sx, sy + 1, R("gilded_brass", 5))

    # Central Ornate Brass Escutcheon Lock Plates & Lever Handles (x=13..14 and x=17..18, y=20..23)
    for lx, hi in ((13, 13), (14, 10), (17, 12), (18, 8)):
        for ly in range(20, 24):
            cv.set(lx, ly, R("gilded_brass", hi if ly <= 21 else hi - 3))
    cv.set(14, 22, R("darkwood", 0))  # keyhole
    cv.set(17, 22, R("darkwood", 0))

    # 4) 3/4 Projecting Waist Molding & Lower Wide Linen Drawer (x=2..29, y=34..42)
    cv.hline(2, 29, 34, R("teak_varnish", 9))
    cv.set(2, 34, R("darkwood", 0))
    cv.set(29, 34, R("darkwood", 0))
    cv.stroke_rect(2, 35, 28, 8, R("darkwood", 0))
    for dy in range(36, 42):
        for dx in range(3, 29):
            if dy == 36 and 4 <= dx <= 27:
                cv.set(dx, dy, R("teak_varnish", 8))
            elif dy == 41:
                cv.set(dx, dy, R("walnut_burl", 4))
            else:
                cv.set(dx, dy, R("teak_varnish", 7 if dx < 17 else 6))
    # Brass corner trunk-plates on lower drawer corners
    for bx, by, hi in ((3, 36, 12), (4, 36, 10), (27, 36, 9), (28, 36, 7), (3, 41, 10), (28, 41, 7)):
        cv.set(bx, by, R("gilded_brass", hi))
    # Twin Gilded-Brass Bail Drop-Handles on Lower Drawer (x=8..11 and x=20..23, y=38..39)
    for hx0, hi in ((8, 13), (20, 11)):
        cv.set(hx0, 38, R("gilded_brass", hi))
        cv.set(hx0 + 3, 38, R("gilded_brass", hi - 2))
        for dx in range(4):
            cv.set(hx0 + dx, 39, R("gilded_brass", hi - 1 if dx < 2 else hi - 3))
            cv.set(hx0 + dx, 40, R("darkwood", 1))

    # 5) Carved Oak Bracket Plinth & Feet (x=2..29, y=43..46)
    cv.hline(2, 29, 43, R("walnut_burl", 5))
    cv.set(2, 43, R("darkwood", 0))
    cv.set(29, 43, R("darkwood", 0))
    # Left bracket foot (x=2..6, y=44..45) & Right bracket foot (x=25..29, y=44..45)
    for fx0, lit in ((2, True), (25, False)):
        for fy in (44, 45):
            for dx in range(5):
                is_border = (dx in (0, 4)) or (fy == 45)
                cv.set(
                    fx0 + dx,
                    fy,
                    R("darkwood", 0) if is_border else R("teak_varnish", 7 if lit else 5),
                )
    # Recessed under-skirt shadow between bracket feet
    cv.hline(7, 24, 44, R("darkwood", 0))
    cv.hline(7, 24, 45, R("boiler_soot", 1))

    return cv.im


# ==============================================================================
# 11. sp-ogv2-in-pub-round-table-set.png (48x48, 3x3 floor)
# ==============================================================================
def build_pub_round_table_set() -> Image.Image:
    """Warm circular oak pub table in 3/4 view set with a glowing brass oil lantern
    and two ale tankards, flanked by 3 matching bentwood tavern chairs.
    """
    cv = Canvas(48, 48)

    # ------------------------------------------------------------------
    # 1) Top-Back Bentwood Tavern Chair (x=18..29, y=2..16, tucked behind table)
    # ------------------------------------------------------------------
    # Steamed-walnut double-arch Thonet bentwood backrest hoop (x=18..29, y=2..12)
    for cy in range(2, 13):
        for cx in range(18, 30):
            dx = (cx - 23.5) / 5.5
            dy = (cy - 8.5) / 6.2
            r = math.hypot(dx, dy)
            # Outer bentwood hoop ring
            if 0.80 <= r <= 1.04:
                cv.set(cx, cy, R("darkwood", 0) if r >= 0.96 else R("teak_varnish", 8 if cx < 24 else 6))
            # Inner decorative bentwood loop arch
            r_in = math.hypot((cx - 23.5) / 3.2, (cy - 9.0) / 4.2)
            if 0.72 <= r_in <= 1.02 and cy >= 5:
                cv.set(cx, cy, R("walnut_burl", 7 if cx < 24 else 5))
    # Glimpse of cane seat peeking behind table north rim (x=19..28, y=12..14)
    for sx in range(19, 29):
        cv.set(sx, 12, R("darkwood", 0))
        cv.set(sx, 13, R("honey_bathstone", 8 if sx < 24 else 6))

    # ------------------------------------------------------------------
    # 2) Left & Right Matching Bentwood Tavern Chairs (Left x=1..12, Right x=35..46, y=16..39)
    # ------------------------------------------------------------------
    def draw_side_chair(left_side: bool) -> None:
        # Seat center: left chair at (7.0, 28.5), right chair at (40.0, 28.5)
        scx = 7.2 if left_side else 39.8
        scy = 28.5

        # Grounded floor contact shadow under chair legs (y=37..39)
        sx0, sx1 = (2, 12) if left_side else (35, 45)
        cv.hline(sx0, sx1, 38, R("boiler_soot", 1))
        cv.hline(sx0 + 1, sx1 - 1, 39, R("boiler_soot", 1))

        # 4 Splayed Bentwood Legs + Circular Leg-Stretcher Hoop (y=30..38)
        back_outer_x = 3 if left_side else 44
        front_outer_x = 2 if left_side else 45
        back_inner_x = 10 if left_side else 37
        front_inner_x = 11 if left_side else 36

        # Rear legs (darker, ending at y=36)
        for ly in range(30, 37):
            cv.set(back_outer_x, ly, R("darkwood", 1))
            cv.set(back_inner_x, ly, R("darkwood", 1))
        # Circular stretcher ring at y=34..35 connecting all 4 legs
        cv.hline(min(front_outer_x, front_inner_x) + 1, max(front_outer_x, front_inner_x) - 1, 34, R("walnut_burl", 5))
        cv.hline(min(front_outer_x, front_inner_x) + 1, max(front_outer_x, front_inner_x) - 1, 35, R("darkwood", 0))
        # Foreground legs (y=30..38)
        for lx in (front_outer_x, front_inner_x):
            for ly in range(30, 39):
                cv.set(lx, ly, R("walnut_burl", 7 if left_side else 5))
                cv.set(lx + (1 if left_side else -1), ly, R("darkwood", 0))

        # 3/4 Elliptical Embossed Cane-Weave Seat (rx=5.2, ry=3.0 around (scx, scy))
        for sy in range(25, 33):
            for sx in range(int(scx - 6), int(scx + 7)):
                dx = (sx - scx) / 5.2
                dy = (sy - scy) / 2.9
                r = math.hypot(dx, dy)
                if r > 1.05:
                    continue
                if sy >= 31 and r >= 0.72:
                    # Bentwood seat apron bottom outline
                    cv.set(sx, sy, R("darkwood", 0))
                elif r >= 0.78:
                    # Steamed walnut seat rim ring
                    cv.set(sx, sy, R("darkwood", 0) if r >= 0.94 else R("teak_varnish", 8 if sx < scx else 5))
                else:
                    # Woven golden-cane seat pad
                    weave = ((sx + sy) % 2 == 0)
                    cv.set(sx, sy, R("honey_bathstone", 9 if weave else 7))

        # Curved Outer Bentwood Hoop Backrest Rising on Outer Edge (y=16..29)
        # Left chair backrest rises along x=1..5; Right chair backrest rises along x=42..46
        for by in range(16, 29):
            t = (by - 16) / 12.0  # 0 top -> 1 seat
            # Slight graceful outward curve near top
            curve = int(round(1.4 * math.sin(t * math.pi)))
            bx_front = (2 - (1 if by < 21 else 0)) if left_side else (45 + (1 if by < 21 else 0))
            bx_back = (5 - (1 if by < 19 else 0)) if left_side else (42 + (1 if by < 19 else 0))
            if by == 16:
                lo, hi = min(bx_front, bx_back), max(bx_front, bx_back)
                for hx in range(lo, hi + 1):
                    cv.set(hx, by, R("darkwood", 0))
            elif by == 17:
                lo, hi = min(bx_front, bx_back), max(bx_front, bx_back)
                for hx in range(lo, hi + 1):
                    cv.set(hx, by, R("teak_varnish", 9 if left_side else 7))
            else:
                # Two open bentwood posts + central curved splat bar so air shows through!
                for px in (bx_front, bx_back):
                    cv.set(px, by, R("teak_varnish", 8 if px == bx_front and left_side else 6))
                    out_x = px - 1 if left_side and px == bx_front else (px + 1 if not left_side and px == bx_front else px)
                    if out_x != px:
                        cv.set(out_x, by, R("darkwood", 0))
                if by in (21, 22):
                    # Horizontal curved backrest cross-splat
                    lo, hi = min(bx_front, bx_back), max(bx_front, bx_back)
                    for hx in range(lo, hi + 1):
                        cv.set(hx, by, R("walnut_burl", 6 if by == 21 else 3))

    draw_side_chair(left_side=True)
    draw_side_chair(left_side=False)

    # ------------------------------------------------------------------
    # 3) Central Circular Oak Pub Table Pedestal & Tripod Claw Base (y=31..45)
    # ------------------------------------------------------------------
    # Grounded shadow under tripod base (x=15..32, y=43..45)
    for sy in range(43, 46):
        inset = sy - 42
        cv.hline(14 + inset, 33 - inset, sy, R("boiler_soot", 1))

    # Central Turned Heavy Oak Baluster Column (x=21..26, y=31..41)
    for py in range(31, 42):
        w_half = 2 if py in (32, 33, 39) else 3
        x_lo, x_hi = 24 - w_half, 23 + w_half
        for px in range(x_lo, x_hi + 1):
            if px in (x_lo, x_hi):
                cv.set(px, py, R("darkwood", 0))
            elif py == 36:
                # Gilded-brass baluster collar ring
                cv.set(px, py, R("gilded_brass", 12 if px < 24 else 7))
            else:
                cv.set(px, py, R("teak_varnish", 8 if px == x_lo + 1 else (6 if px < 24 else 4)))

    # 3 Splayed Carved Oak Tripod Cabriole Legs (Left x=15..21, Right x=26..32, Front x=22..25; y=40..44)
    for step in range(5):
        # Left leg sweeping down-left
        lx = 20 - step
        ly = 40 + (step * 3) // 4
        cv.set(lx, ly, R("teak_varnish", 8))
        cv.set(lx, ly + 1, R("walnut_burl", 5))
        cv.set(lx, ly + 2, R("darkwood", 0))
        # Right leg sweeping down-right
        rx = 27 + step
        cv.set(rx, ly, R("teak_varnish", 6))
        cv.set(rx, ly + 1, R("walnut_burl", 4))
        cv.set(rx, ly + 2, R("darkwood", 0))
    # Brass paw-caps at tripod tips + front center cabriole toe (x=22..25, y=41..44)
    cv.set(15, 43, R("gilded_brass", 11))
    cv.set(32, 43, R("gilded_brass", 8))
    for fy in range(41, 45):
        cv.set(22, fy, R("darkwood", 0))
        cv.set(23, fy, R("teak_varnish", 8 if fy < 44 else 10))
        cv.set(24, fy, R("walnut_burl", 5))
        cv.set(25, fy, R("darkwood", 0))
    cv.set(23, 44, R("gilded_brass", 12))
    cv.set(24, 44, R("gilded_brass", 9))

    # ------------------------------------------------------------------
    # 4) 3/4 Circular Oak Pub Tabletop & Molded Brass-Studded Rim (cx=23.5, cy=21.5, rx=13.5, ry=8.5)
    # ------------------------------------------------------------------
    tcx, tcy = 23.5, 21.5
    rx_t, ry_t = 13.6, 8.6

    # First draw thick 3px molded front oak apron below ellipse (y shifted +1..+3)
    for ay in range(20, 34):
        for ax in range(10, 38):
            d_top = math.hypot((ax - tcx) / rx_t, (ay - tcy) / ry_t)
            if d_top <= 1.0:
                continue
            # Check if (ax, ay - 1..3) is inside tabletop ellipse -> front apron skirt!
            d_s1 = math.hypot((ax - tcx) / rx_t, ((ay - 1) - tcy) / ry_t)
            d_s2 = math.hypot((ax - tcx) / rx_t, ((ay - 2) - tcy) / ry_t)
            d_s3 = math.hypot((ax - tcx) / rx_t, ((ay - 3) - tcy) / ry_t)
            if d_s1 <= 1.0:
                cv.set(ax, ay, R("teak_varnish", 9 if ax < 25 else 7))  # bright bullnose lip
            elif d_s2 <= 1.0:
                # Brass tack studs every 4px along the oak apron!
                if ax % 4 == 0 and 12 <= ax <= 35:
                    cv.set(ax, ay, R("gilded_brass", 12 if ax < 25 else 9))
                else:
                    cv.set(ax, ay, R("walnut_burl", 5 if ax < 25 else 4))
            elif d_s3 <= 1.0:
                cv.set(ax, ay, R("darkwood", 0))

    # Now paint 3/4 Oak Tabletop Plane bathed in warm golden lantern glow
    for ty in range(12, 31):
        for tx in range(9, 38):
            dx = (tx - tcx) / rx_t
            dy = (ty - tcy) / ry_t
            r = math.hypot(dx, dy)
            if r > 1.0:
                continue
            if r >= 0.91:
                # Outer darkwood tabletop contour (darker at back/sides, warm bevel at front)
                cv.set(tx, ty, R("darkwood", 0) if ty < 25 else R("teak_varnish", 9 if tx < 25 else 7))
            elif r >= 0.83:
                # Inlaid brass/oak marquetry ring inside tabletop edge
                cv.set(tx, ty, R("gilded_brass", 9 if (tx + ty) < 46 else 7))
            else:
                # Warm planked oak grain + warm golden radial light pool around center lantern (23.5, 20.0)
                # Kept rich amber-oak (gas_wash_amber 7..8) so the bright lantern flame & frothy tankards pop!
                d_glow = math.hypot((tx - 23.5) / 8.0, (ty - 20.0) / 5.2)
                plank_seam = (ty in (16, 22, 26))
                grain = (((tx // 3) + ty) % 4 == 0)
                if d_glow < 0.60:
                    cv.set(tx, ty, R("gas_wash_amber", 9 if not plank_seam else 7))
                elif d_glow < 1.0:
                    cv.set(tx, ty, R("gas_wash_amber", 8 if not plank_seam else 6))
                elif plank_seam:
                    cv.set(tx, ty, R("walnut_burl", 5))
                else:
                    cv.set(tx, ty, R("teak_varnish", 7 if (tx < 24 and not grain) else 6))

    # ------------------------------------------------------------------
    # 5) Glowing Brass Oil Lantern & Two Frothy Ale Tankards on Tabletop
    # ------------------------------------------------------------------
    # 5a) Centerpiece Brass Hurricane Oil Lantern (x=21..26, y=10..21)
    cv.hline(21, 26, 21, R("walnut_burl", 3))  # soft grounded fount shadow on oak top
    # Brass oil fount base with crisp dark-bronze contour (x=20..27, y=19..20)
    cv.set(20, 20, R("gilded_brass", 3))
    cv.set(27, 20, R("gilded_brass", 2))
    for lx, b_idx in ((21, 10), (22, 12), (23, 13), (24, 10), (25, 8), (26, 5)):
        cv.set(lx, 20, R("gilded_brass", b_idx))
        if 22 <= lx <= 25:
            cv.set(lx, 19, R("gilded_brass", max(4, b_idx - 2)))
    cv.set(21, 19, R("gilded_brass", 4))
    cv.set(26, 19, R("gilded_brass", 3))

    # Bulging glass hurricane globe framed by brass wire cage guards & blazing oil flame (x=21..26, y=14..18)
    for gy in range(14, 19):
        inset = 1 if gy in (14, 18) else 0
        x_lo, x_hi = 21 + inset, 26 - inset
        for gx in range(x_lo, x_hi + 1):
            if gx == x_lo:
                cv.set(gx, gy, R("gilded_brass", 6))  # left brass cage wire guard
            elif gx == x_hi:
                cv.set(gx, gy, R("gilded_brass", 3))  # right brass cage wire guard
            elif gx in (23, 24) and gy in (16, 17):
                cv.set(gx, gy, R("gaslight_amber", 13))  # white-hot wick flame core
            elif gy == 15:
                cv.set(gx, gy, R("furnace_ember", 10))
            else:
                cv.set(gx, gy, R("gaslight_amber", 12))
    cv.set(22, 15, R("white", 6))  # crisp curved glass glint

    # Brass vented dome chimney cap & wire bail handle (y=10..13)
    cv.set(21, 13, R("gilded_brass", 4))
    for lx, b_idx in ((22, 12), (23, 13), (24, 10), (25, 7)):
        cv.set(lx, 13, R("gilded_brass", b_idx))
    cv.set(26, 13, R("gilded_brass", 3))
    cv.set(22, 12, R("gilded_brass", 5))
    cv.set(23, 12, R("gilded_brass", 12))
    cv.set(24, 12, R("gilded_brass", 9))
    cv.set(25, 12, R("gilded_brass", 3))
    cv.set(23, 11, R("gilded_brass", 11))
    cv.set(24, 11, R("gilded_brass", 7))

    # 5b) Two Frothy Golden-Amber Ale Tankards with Crisp Pewter/Glass Contours
    def draw_table_tankard(mx: int, my_bot: int, handle_left: bool) -> None:
        cv.hline(mx, mx + 4, my_bot + 1, R("darkwood", 1))
        # Billowing frothy white foam head (my_bot - 5 .. my_bot - 4)
        cv.set(mx + 1, my_bot - 5, R("white", 6))
        cv.set(mx + 2, my_bot - 5, R("white", 6))
        cv.set(mx + 3, my_bot - 5, R("cream", 5))
        cv.set(mx, my_bot - 4, R("pewter_zinc", 4))
        cv.set(mx + 1, my_bot - 4, R("white", 6))
        cv.set(mx + 2, my_bot - 4, R("cream", 6))
        cv.set(mx + 3, my_bot - 4, R("cream", 4))
        cv.set(mx + 4, my_bot - 4, R("pewter_zinc", 3))
        # Glowing golden ale body framed by crisp dark-amber/pewter sides (my_bot - 3 .. my_bot)
        for ay in range(my_bot - 3, my_bot + 1):
            if ay == my_bot:
                cv.set(mx, ay, R("pewter_zinc", 3))
                cv.set(mx + 1, ay, R("pewter_zinc", 10))
                cv.set(mx + 2, ay, R("pewter_zinc", 8))
                cv.set(mx + 3, ay, R("pewter_zinc", 5))
                cv.set(mx + 4, ay, R("pewter_zinc", 2))
            else:
                cv.set(mx, ay, R("stained_topaz", 4))
                cv.set(mx + 1, ay, R("gaslight_amber", 13))
                cv.set(mx + 2, ay, R("stained_topaz", 10))
                cv.set(mx + 3, ay, R("stained_topaz", 7))
                cv.set(mx + 4, ay, R("darkwood", 2))
        # Tankard ear handle
        hx = mx - 1 if handle_left else mx + 5
        cv.set(hx, my_bot - 3, R("pewter_zinc", 9 if handle_left else 7))
        cv.set(hx, my_bot - 2, R("pewter_zinc", 8 if handle_left else 6))
        cv.set(hx, my_bot - 1, R("pewter_zinc", 4))

    draw_table_tankard(14, 22, handle_left=True)
    draw_table_tankard(29, 24, handle_left=False)

    return cv.im


# ==============================================================================
# 12. sp-ogv2-in-victorian-canopy-bed.png (32x48, 2x3 floor)
# ==============================================================================
def build_victorian_canopy_bed() -> Image.Image:
    """Luxurious Victorian four-poster brass & mahogany bed with draped crimson
    velvet canopy cornice, plush cream pillows & quilted teal/crimson duvet.
    """
    cv = Canvas(32, 48)

    # 1) Grounded Base Contact Shadow (x=2..29, y=45..47)
    cv.hline(2, 29, 46, R("boiler_soot", 1))
    cv.hline(3, 28, 47, R("boiler_soot", 1))

    # 2) Pleated Crimson Velvet Backdrop Curtain & Carved Mahogany Headboard (x=5..26, y=12..21)
    for hy in range(12, 18):
        for hx in range(5, 27):
            pleat = ((hx - 5) % 3)
            cv.set(hx, hy, R("burgundy_velvet", 5 if pleat == 0 else (3 if pleat == 1 else 2)))

    # Arched Carved Mahogany & Gilded-Brass Headboard Crest (x=6..25, y=14..20)
    for hx in range(6, 26):
        top_y = 14 if 11 <= hx <= 20 else (15 if 8 <= hx <= 23 else 16)
        cv.set(hx, top_y, R("darkwood", 0))
        cv.set(hx, top_y + 1, R("gilded_brass", 11 if hx < 17 else 8))
        for my in range(top_y + 2, 20):
            cv.set(hx, my, R("walnut_burl", 7 if hx < 16 else 5))
    # Gilded-brass crown medallion at center of headboard (x=15..16, y=15..16)
    cv.set(15, 15, R("gilded_brass", 13))
    cv.set(16, 15, R("gilded_brass", 10))

    # 3) Plush Twin Cream Linen & Gold-Piped Pillows (x=6..15 and x=16..25, y=19..24)
    cv.fill_rect(5, 19, 22, 7, R("parchment_linen", 10))
    for px0, px1 in ((6, 15), (16, 25)):
        for py in range(19, 25):
            inset = 1 if py in (19, 24) else 0
            for px in range(px0 + inset, px1 + 1 - inset):
                if py == 19 or px in (px0 + inset, px1 - inset):
                    cv.set(px, py, R("gilded_brass", 9) if py == 19 else R("parchment_linen", 8))
                elif py == 24:
                    cv.set(px, py, R("parchment_linen", 7))
                elif py in (20, 21) and px < px1 - 2:
                    cv.set(px, py, R("white", 6) if py == 20 else R("parchment_linen", 13))
                else:
                    cv.set(px, py, R("parchment_linen", 12 if px < (px0 + px1) // 2 else 10))

    # Turned-Down Cream Silk Sheet Collar & Gold Brocade Trim (x=5..26, y=25..26)
    for sx in range(5, 27):
        cv.set(sx, 25, R("parchment_linen", 13 if sx < 19 else 11))
        cv.set(sx, 26, R("gilded_brass", 11 if sx % 2 == 0 else 8))

    # 4) Sumptuous Diamond-Quilted Teal Silk & Crimson Velvet Duvet (x=4..27, y=27..41)
    for dy in range(27, 42):
        for dx in range(4, 28):
            if dx in (4, 27):
                cv.set(dx, dy, R("darkwood", 0))
            elif dx in (5, 6, 25, 26) or dy >= 37:
                # Rich Crimson-Burgundy Velvet Border & Folded Foot-Runner Throw Blanket!
                if dy == 37 and 6 <= dx <= 25:
                    # Gold cord trim where crimson velvet throw overlaps teal silk duvet
                    cv.set(dx, dy, R("gilded_brass", 11 if dx < 18 else 8))
                else:
                    brocade = ((dx + dy) % 4 == 0) and (7 <= dx <= 24)
                    if brocade and dy >= 38:
                        cv.set(dx, dy, R("gilded_brass", 9))
                    else:
                        v_idx = 8 if (dx < 18 and dy <= 39) else (6 if dx < 23 else 4)
                        cv.set(dx, dy, R("burgundy_velvet", v_idx))
            else:
                # Center Diamond-Quilted Glazed-Teal Silk Duvet (x=7..24, y=27..36)
                u = (dx - 7) % 4
                v = (dy - 27) % 4
                is_knot = (u == 0 and v == 0) or (u == 2 and v == 2)
                is_stitch = ((u + v) % 4 == 0) or ((u - v) % 4 == 0)
                if is_knot:
                    # Tiny golden-brass quilt tuft stitch
                    cv.set(dx, dy, R("gilded_brass", 11))
                elif is_stitch:
                    cv.set(dx, dy, R("glazed_teal", 4))
                else:
                    # Puffed quilted silk diamond catching top-left lustre
                    puffed = (u in (1, 3) and v == 1)
                    t_idx = 10 if (puffed and dx < 19) else (8 if dx < 19 else 6)
                    cv.set(dx, dy, R("glazed_teal", t_idx))

    # 5) Carved Mahogany & Brass-Spindle Footboard (x=4..27, y=40..45)
    cv.hline(4, 27, 40, R("darkwood", 0))
    cv.hline(5, 26, 41, R("teak_varnish", 9))  # 3/4 footboard top rail
    for fx in range(5, 27):
        # Inset brass spindle gallery at y=42
        if fx % 2 == 1:
            cv.set(fx, 42, R("gilded_brass", 11 if fx < 17 else 8))
        else:
            cv.set(fx, 42, R("darkwood", 1))
        cv.set(fx, 43, R("walnut_burl", 6 if fx < 17 else 4))
        cv.set(fx, 44, R("darkwood", 0))
    # Under-footboard floor shadow (x=6..25, y=45)
    cv.hline(6, 25, 45, R("boiler_soot", 1))

    # 6) Gathered Crimson Velvet Corner Tie-Back Drapes & Four Mahogany-Brass Poster Columns
    # Tie-back velvet curtains framing left (x=3..6, y=13..31) & right (x=25..28, y=13..31)
    for cy in range(13, 32):
        # Taper slightly inward toward golden tie-back cord at y=23, then flare subtly below
        w_drape = 3 if abs(cy - 23) >= 4 else 2
        # Left drape
        for dx in range(w_drape):
            x = 4 + dx
            if cy == 23:
                cv.set(x, cy, R("gilded_brass", 13 - dx * 2))  # golden tassel tie-back!
            else:
                cv.set(x, cy, R("crimson_enamel", 8 - dx * 2))
        # Right drape
        for dx in range(w_drape):
            x = 27 - dx
            if cy == 23:
                cv.set(x, cy, R("gilded_brass", 11 - dx * 2))
            else:
                cv.set(x, cy, R("burgundy_velvet", 7 - dx * 2))

    # Four Turned Mahogany & Brass Poster Columns (Front posts at x=2..3 and x=28..29, y=9..46;
    # Back upper posts visible at x=3..4 and x=27..28, y=2..10)
    for px0, lit in ((2, True), (28, False)):
        for py in range(10, 47):
            if py in (11, 26, 40):
                cv.set(px0, py, R("gilded_brass", 12 if lit else 9))
                cv.set(px0 + 1, py, R("gilded_brass", 8 if lit else 5))
            elif py == 46:
                cv.set(px0, py, R("gilded_brass", 10 if lit else 7))
                cv.set(px0 + 1, py, R("darkwood", 0))
            else:
                cv.set(px0, py, R("teak_varnish", 8 if lit else 6))
                cv.set(px0 + 1, py, R("darkwood", 1 if lit else 0))

    # 7) 3/4 Rectangular Canopy Tester Roof & Scalloped Crimson-Gold Pelmet Valance (y=0..13)
    # 3/4 Recessed Tufted Tester Roof Plane (x=3..28, y=2..8)
    for ty in range(2, 9):
        shift = (8 - ty) // 2  # subtle trapezoid 3/4 convergence toward back!
        x_lo, x_hi = 2 + shift, 29 - shift
        for tx in range(x_lo, x_hi + 1):
            if ty == 2 or tx in (x_lo, x_hi):
                cv.set(tx, ty, R("darkwood", 0))
            elif ty == 3 or tx in (x_lo + 1, x_hi - 1):
                # Carved mahogany & brass tester roof cornice frame
                cv.set(tx, ty, R("teak_varnish", 8 if tx < 16 else 6))
            else:
                # Coffered crimson-and-gold brocade canopy roof top!
                coffer = ((tx + ty) % 3 == 0)
                cv.set(tx, ty, R("gilded_brass", 9) if coffer else R("burgundy_velvet", 6 if tx < 18 else 4))

    # 4 Gleaming Brass Poster Spire Finials Crowning the 4 Canopy Corners!
    # Back finials (x=4..5 and x=26..27, y=0..2), Front finials (x=2..3 and x=28..29, y=6..8)
    for fx, fy, hi in ((4, 0, 12), (26, 0, 10), (2, 6, 13), (28, 6, 11)):
        cv.set(fx, fy, R("gilded_brass", hi))
        cv.set(fx + 1, fy, R("gilded_brass", hi - 3))
        cv.set(fx, fy + 1, R("gilded_brass", hi - 1))
        cv.set(fx + 1, fy + 1, R("gilded_brass", hi - 4))

    # Molded Mahogany & Brass Front Canopy Cornice Beam (x=2..29, y=8..9)
    cv.hline(2, 29, 8, R("teak_varnish", 9))
    cv.set(2, 8, R("darkwood", 0))
    cv.set(29, 8, R("darkwood", 0))
    for bx in range(3, 29):
        cv.set(bx, 9, R("gilded_brass", 12 if bx % 2 == 0 else 8))

    # Scalloped Draped Crimson Velvet Pelmet Valance with Gold Bullion Fringe (x=4..27, y=10..13)
    # High enough (y<=13) so headboard (y=14..18), cream pillows (y=19..24) & duvet (y=27..40) are 100% visible!
    for vx in range(4, 28):
        # 3 graceful festoon swags across width 24 (period 8px)
        phase = (vx - 4) % 8
        swag_bot = 12 if phase in (2, 3, 4, 5) else 11
        for vy in range(10, swag_bot + 1):
            cv.set(vx, vy, R("crimson_enamel", 8 if (vy == 10 and vx < 20) else 6))
        # Golden bullion tassel fringe hanging along bottom of scalloped pelmet!
        cv.set(vx, swag_bot + 1, R("gilded_brass", 12 if vx % 2 == 0 else 7))

    return cv.im


SPRITE_BUILDERS = [
    ("sp-ogv2-in-brass-beer-tap-backbar.png", build_brass_beer_tap_backbar),
    ("sp-ogv2-in-cast-iron-potbelly-stove.png", build_cast_iron_potbelly_stove),
    ("sp-ogv2-in-gas-chandelier-rug.png", build_gas_chandelier_rug),
    ("sp-ogv2-in-gramophone-horn-stand.png", build_gramophone_horn_stand),
    ("sp-ogv2-in-grandfather-gear-clock.png", build_grandfather_gear_clock),
    ("sp-ogv2-in-iron-frame-bunk-bed.png", build_iron_frame_bunk_bed),
    ("sp-ogv2-in-leather-chesterfield-sofa.png", build_leather_chesterfield_sofa),
    ("sp-ogv2-in-luggage-steamer-stack.png", build_luggage_steamer_stack),
    ("sp-ogv2-in-mahogany-brass-bar.png", build_mahogany_brass_bar),
    ("sp-ogv2-in-oak-wardrobe-trunk.png", build_oak_wardrobe_trunk),
    ("sp-ogv2-in-pub-round-table-set.png", build_pub_round_table_set),
    ("sp-ogv2-in-victorian-canopy-bed.png", build_victorian_canopy_bed),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Palette: {PALETTE_PATH} ({len(ALLOWED_RGB)} locked colors)")
    print(f"Output : {OUT_DIR}\n")
    for filename, builder in SPRITE_BUILDERS:
        im = builder()
        rep = save_and_verify(im, filename, OUT_DIR)
        print(
            f"{filename:42s} | {rep.width:2d}x{rep.height:2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:3d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"dL={rep.oklab_dl_span:5.2f} adj_dL={rep.adj_oklab_dl:4.2f} | "
            f"sha256={rep.pixel_sha256}"
        )


if __name__ == "__main__":
    main()
