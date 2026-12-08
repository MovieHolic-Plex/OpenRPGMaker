#!/usr/bin/env python3
"""Wave 01 — Victorian Steampunk City (`steampunk_city`) Indoor Expansion Props (object-gen-v2 Pure 1-Pass).

Generates 4 authentic 3/4 top-down RM2000/RPG Maker pixel-art indoor sprites strictly locked
to `tiledata/steampunk-city/steampunk-fable-master.json` (zero #000000, binary alpha 0/255):
  1. `sp-ogv2-in-brass-arch-window.png`   (32x32)
  2. `sp-ogv2-in-porthole-sky-window.png` (32x32)
  3. `sp-ogv2-in-steam-tea-samovar.png`   (32x32)
  4. `sp-ogv2-in-gear-blueprint-board.png` (48x32)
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
OUT_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-indoor-expansion" / "pieces"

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
    "cream": ("portland_ivory", 6, 10),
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
# 1. sp-ogv2-in-brass-arch-window.png (32x32)
# ==============================================================================
def build_brass_arch_window() -> Image.Image:
    """Arched Victorian brass-and-iron mullion wall window looking out onto an
    amber/foggy London clocktower & chimney skyline with warm gaslight glow
    on the 3/4 arched stone/wood sill.
    """
    cv = Canvas(32, 32)
    cx = 15.5
    spring_y = 13.0
    rx_out, ry_out = 13.6, 12.2

    # Helper: normalized radial arch distance for y <= 13, or horizontal jamb distance for y > 13
    def arch_metric(x: int, y: int) -> float:
        px, py = x + 0.5, y + 0.5
        if py <= spring_y:
            return math.hypot((px - cx) / rx_out, (py - spring_y) / ry_out)
        return abs(px - cx) / rx_out

    glass_mask: set[tuple[int, int]] = set()

    # 1) Outer ashlar limestone arch surround, cast-iron channel & beveled gilded-brass frame
    for y in range(1, 24):
        for x in range(2, 30):
            d = arch_metric(x, y)
            if d > 1.01:
                continue
            px, py = x + 0.5, y + 0.5
            light_bias = -0.6 * ((px - cx) / rx_out) - 0.7 * ((py - 12.0) / 12.0)

            if d >= 0.91:
                # Material dark outline (warm dark stone top-left, deep boiler soot bottom-right)
                cv.set(x, y, R("warm_gas_stone", 1) if light_bias > 0.1 else R("boiler_soot", 1))
            elif d >= 0.75:
                # Carved Cotswold limestone voussoirs & jamb ashlar blocks
                if py <= spring_y:
                    ang = math.atan2(spring_y - py, px - cx)
                    sector = int((ang / math.pi) * 9.0)
                    joint = abs((ang / math.pi) * 9.0 - round((ang / math.pi) * 9.0)) < 0.065
                else:
                    sector = (y - 13) // 4
                    joint = (y in (16, 20))

                if joint:
                    cv.set(x, y, R("warm_gas_stone", 2))
                else:
                    base_idx = 9 if light_bias > 0.25 else (7 if light_bias > -0.1 else 5)
                    if sector % 2 == 1:
                        base_idx -= 1
                    cv.set(x, y, R("cotswold_limestone", base_idx))
            elif d >= 0.68:
                # Dark cast-iron outer casing channel
                cv.set(x, y, R("gunmetal_blue", 2) if light_bias > 0 else R("boiler_soot", 1))
            elif d >= 0.56:
                # Beveled gilded-brass inner arch molding
                b_idx = 10 if light_bias > 0.22 else (8 if light_bias > -0.1 else 5)
                cv.set(x, y, R("gilded_brass", b_idx))
            else:
                glass_mask.add((x, y))

    # 1b) Keystone with brass boss at arch crown (x=14..17, y=1..4)
    for ky in range(1, 5):
        for kx in range(14, 18):
            if kx in (14, 17) or ky == 1:
                cv.set(kx, ky, R("warm_gas_stone", 2) if kx == 17 else R("cotswold_limestone", 10))
            else:
                cv.set(kx, ky, R("cotswold_limestone", 11))
    cv.set(15, 2, R("gilded_brass", 12))
    cv.set(16, 2, R("gilded_brass", 9))
    cv.set(15, 3, R("gilded_brass", 8))
    cv.set(16, 3, R("gilded_brass", 4))

    # Brass rivets along the brass jambs & arch ring
    for rx, ry in ((5, 14), (5, 18), (5, 22), (26, 14), (26, 18), (26, 22), (7, 8), (24, 8), (10, 5), (21, 5)):
        if cv.get(rx, ry)[3] == 255:
            cv.set(rx, ry, R("gilded_brass", 12) if rx < 16 else R("gilded_brass", 9))

    # 2) Exterior Amber/Foggy London Skyline inside glass_mask
    sky_by_y: dict[int, RGBA] = {
        5: R("plum_slate", 3),
        6: R("plum_slate", 4),
        7: R("coal_smoke_haze", 5),
        8: R("porphyry_rose", 5),
        9: R("porphyry_rose", 6),
        10: R("ochre_stucco", 6),
        11: R("ochre_stucco", 7),
        12: R("gas_wash_amber", 7),
        13: R("gas_wash_amber", 8),
        14: R("gaslight_amber", 8),
        15: R("gaslight_amber", 9),
        16: R("gaslight_amber", 10),
        17: R("gaslight_amber", 11),
        18: R("gaslight_amber", 11),
        19: R("gas_wash_amber", 9),
        20: R("gas_wash_amber", 8),
        21: R("warm_gas_stone", 6),
        22: R("warm_gas_stone", 5),
        23: R("warm_gas_stone", 4),
    }
    for (gx, gy) in glass_mask:
        c = sky_by_y.get(gy, R("gaslight_amber", 9))
        # Subtle warm radial gaslight/sunset bloom behind the clocktower horizon
        if 12 <= gy <= 18 and 9 <= gx <= 21 and ((gx + gy) % 3 == 0):
            if gy in (16, 17):
                c = R("gaslight_amber", 12)
        cv.set(gx, gy, c)

    def set_glass(gx: int, gy: int, c: RGBA) -> None:
        if (gx, gy) in glass_mask:
            cv.set(gx, gy, c)

    # Distant misty Westminster roofline layer kept low (y=20..23) so amber fog sky breathes
    for gx in range(7, 25):
        roof_top = 20 if (gx % 4 != 0) else 21
        for gy in range(roof_top, 24):
            set_glass(gx, gy, R("plum_slate", 3) if gy == roof_top else R("coal_smoke_haze", 2))

    # Iconic London Clocktower (Big Ben silhouette) at x=9..13:
    # Spire rises into upper fanlight (y=8..10), glowing 3x3 clock dial sits cleanly inside pane (y=14..16)
    set_glass(11, 8, R("coal_smoke_haze", 3))
    set_glass(11, 9, R("coal_smoke_haze", 2))
    for gx in range(10, 13):
        set_glass(gx, 10, R("boiler_soot", 2))
        set_glass(gx, 12, R("gaslight_amber", 10) if gx == 11 else R("coal_smoke_haze", 2))
    # Clock stage housing (x=9..13, y=13..17)
    for gy in range(13, 18):
        for gx in range(9, 14):
            tone = R("warm_gas_stone", 4) if gx == 9 else R("boiler_soot", 2)
            set_glass(gx, gy, tone)
    # Unobstructed glowing 3x3 Victorian golden clock face (x=10..12, y=14..16)
    for gy in range(14, 17):
        for gx in range(10, 13):
            is_corner = (gx in (10, 12)) and (gy in (14, 16))
            set_glass(gx, gy, R("gaslight_amber", 10) if is_corner else R("gaslight_amber", 13))
    # Crisp dark clock hands inside the dial
    set_glass(11, 15, R("warm_gas_stone", 1))
    set_glass(11, 14, R("warm_gas_stone", 2))
    set_glass(12, 15, R("warm_gas_stone", 2))
    # Lower clocktower gothic shaft (x=10..12, y=18..23)
    for gy in range(18, 24):
        set_glass(10, gy, R("warm_gas_stone", 3))
        set_glass(11, gy, R("coal_smoke_haze", 2))
        set_glass(12, gy, R("boiler_soot", 1))

    # Right-side Victorian gabled roof & slender smoking brick/iron chimneys (x=18..23, y=14..23)
    for gy in range(19, 24):
        span = min(3, gy - 18)
        for gx in range(max(17, 20 - span), min(24, 21 + span)):
            rim = (gx == max(17, 20 - span)) and gy <= 21
            set_glass(gx, gy, R("gas_wash_amber", 8) if rim else R("boiler_soot", 1))
    # Slender chimney stack 1 (x=19..20, y=14..19) & distant chimney pot 2 (x=22, y=16..19)
    for gy in range(14, 20):
        set_glass(19, gy, R("warm_gas_stone", 5) if gy == 14 else R("coal_smoke_haze", 2))
        if gy >= 15:
            set_glass(20, gy, R("boiler_soot", 1))
    for gy in range(16, 20):
        set_glass(22, gy, R("coal_smoke_haze", 3))
    # Drifting warm amber-lit chimney smoke & London fog wisps across golden sky
    for sx, sy, s_col in (
        (20, 13, R("gas_wash_amber", 11)),
        (21, 13, R("warm_gas_stone", 9)),
        (21, 12, R("gaslight_amber", 12)),
        (22, 12, R("warm_gas_stone", 9)),
        (23, 15, R("gas_wash_amber", 10)),
        (14, 16, R("gaslight_amber", 11)),
        (17, 17, R("gaslight_amber", 11)),
    ):
        set_glass(sx, sy, s_col)
    # Tiny glowing distant gaslit windows in the lower skyline
    set_glass(19, 21, R("gaslight_amber", 11))
    set_glass(21, 22, R("gaslight_amber", 10))
    set_glass(8, 21, R("gaslight_amber", 10))

    # 3) 3/4 Upper Arch Inner Soffit Shadow (recessed wall depth overhang inside top of glass)
    for (gx, gy) in glass_mask:
        if (gx, gy - 1) not in glass_mask and gy <= 10:
            cv.set(gx, gy, R("boiler_soot", 1))

    # 4) Brass-and-Iron Mullions, Fanlight Transom & Casement Bars
    # Horizontal transom bar at y=11..12 (cleanly above the y=14..16 clock dial)
    for gx in range(7, 25):
        set_glass(gx, 11, R("gilded_brass", 10) if gx < 16 else R("gilded_brass", 8))
        set_glass(gx, 12, R("boiler_soot", 1))
    # Central vertical double-mullion (x=15 brass highlight, x=16 dark iron shadow)
    for gy in range(6, 24):
        set_glass(15, gy, R("gilded_brass", 10) if gy >= 11 else R("gilded_brass", 9))
        set_glass(16, gy, R("boiler_soot", 1))
    # Radial fanlight spokes in upper arch
    for step in range(1, 5):
        set_glass(15 - step, 11 - step, R("gilded_brass", 8))
        set_glass(16 + step, 11 - step, R("gunmetal_blue", 2))
    # Horizontal iron muntin bar at y=18 (cleanly below the y=14..16 clock dial)
    for gx in range(7, 25):
        if gx not in (15, 16):
            set_glass(gx, 18, R("gunmetal_blue", 2))
    # Brass casement handle latch at center mullion (y=17..18)
    set_glass(15, 17, R("gilded_brass", 13))
    set_glass(15, 18, R("gilded_brass", 11))

    # Subtle diagonal glass sheen glints
    set_glass(8, 13, R("gaslight_amber", 12))
    set_glass(9, 12, R("gaslight_amber", 13))
    set_glass(17, 14, R("gaslight_amber", 13))
    set_glass(18, 13, R("gaslight_amber", 12))

    # 5) 3/4 Projecting Stone-and-Mahogany Window Sill bathed in warm gaslight glow (y=24..30)
    # 4px deep horizontal 3/4 sill top plane (y=24..27)
    cv.hline(1, 30, 24, R("darkwood", 1))
    for sy in range(24, 28):
        for sx in range(1, 31):
            if sx in (1, 30):
                cv.set(sx, sy, R("darkwood", 0))
                continue
            # Warm amber gaslight/window light pooling across center of 3/4 sill top plane
            center_dist = abs(sx - 15.5)
            mullion_cast = (sx in (15, 16)) and sy in (24, 25)
            if sy == 27:
                # Crisp 1px front bullnose sill highlight
                if center_dist < 6.0:
                    cv.set(sx, sy, R("gaslight_amber", 12))
                elif center_dist < 10.5:
                    cv.set(sx, sy, R("gas_wash_amber", 10))
                else:
                    cv.set(sx, sy, R("teak_varnish", 8))
            else:
                if mullion_cast:
                    cv.set(sx, sy, R("teak_varnish", 5))
                elif center_dist < 5.5 and sy in (24, 25):
                    cv.set(sx, sy, R("gaslight_amber", 11))
                elif center_dist < 9.5:
                    cv.set(sx, sy, R("gas_wash_amber", 9) if sy <= 25 else R("gas_wash_amber", 8))
                else:
                    cv.set(sx, sy, R("teak_varnish", 6) if sx < 16 else R("teak_varnish", 4))

    # Molded front sill apron (y=28..29) & carved corbel brackets (y=29..30)
    for sx in range(2, 30):
        if sx in (2, 29):
            cv.set(sx, 28, R("darkwood", 0))
            cv.set(sx, 29, R("boiler_soot", 1))
        else:
            cv.set(sx, 28, R("walnut_burl", 4) if abs(sx - 15.5) > 7 else R("teak_varnish", 6))
            cv.set(sx, 29, R("darkwood", 0))

    # Twin carved stone-and-brass corbel brackets + under-sill wall drop shadow
    for bx0 in (4, 24):
        for dx in range(4):
            cv.set(bx0 + dx, 29, R("gilded_brass", 8 if dx < 2 else 5))
            cv.set(bx0 + dx, 30, R("darkwood", 0) if dx in (0, 3) else R("gilded_brass", 6))
    cv.hline(8, 23, 30, R("boiler_soot", 1))

    return cv.im


# ==============================================================================
# 2. sp-ogv2-in-porthole-sky-window.png (32x32)
# ==============================================================================
def build_porthole_sky_window() -> Image.Image:
    """Heavy riveted circular brass airship/boiler-deck porthole window with bolt
    heads around the brass ring, showing bright twilight sky clouds & distant steam
    plumes through curved glass with crisp specular highlight.
    """
    cv = Canvas(32, 32)
    cx, cy = 15.5, 15.5

    # 1) 3/4 Wall Relief Drop Shadow shifted (+1.0, +1.2)
    for y in range(1, 31):
        for x in range(1, 31):
            d_sh = math.hypot((x + 0.5) - (cx + 1.0), (y + 0.5) - (cy + 1.2))
            if d_sh <= 13.7:
                cv.set(x, y, R("boiler_soot", 1))

    # 2) Heavy Left Hinge Barrel (x=1..3, y=12..19) & Right Wing-Nut Dog Latch (x=28..30, y=13..18)
    for hy in range(12, 20):
        cv.set(1, hy, R("boiler_soot", 0))
        if hy in (12, 19):
            cv.set(2, hy, R("gilded_brass", 11))
            cv.set(3, hy, R("gilded_brass", 7))
        elif hy == 15:
            cv.set(2, hy, R("boiler_soot", 1))
            cv.set(3, hy, R("boiler_soot", 1))
        else:
            cv.set(2, hy, R("gunmetal_blue", 6))
            cv.set(3, hy, R("gunmetal_blue", 3))

    # Right swing-bolt brass dog-clamp lug
    for ly in range(13, 19):
        cv.set(30, ly, R("gilded_brass", 1))
        cv.set(29, ly, R("gilded_brass", 10 if ly <= 15 else 5))
        cv.set(28, ly, R("gilded_brass", 8 if ly <= 15 else 4))
    cv.set(30, 14, R("gilded_brass", 12))
    cv.set(30, 17, R("gilded_brass", 7))

    # Top & bottom auxiliary dog-ear lugs
    for lx in range(14, 18):
        cv.set(lx, 1, R("gilded_brass", 10 if lx < 16 else 7))
        cv.set(lx, 30, R("boiler_soot", 0))
        cv.set(lx, 29, R("gilded_brass", 5 if lx < 16 else 3))

    # 3) Main Circular Riveted Brass Flange & 3/4 Recessed Casement Ring
    glass_pixels: set[tuple[int, int]] = set()
    for y in range(1, 31):
        for x in range(1, 31):
            dx = (x + 0.5) - cx
            dy = (y + 0.5) - cy
            r = math.hypot(dx, dy)
            if r > 13.5:
                continue
            nx = dx / 13.5
            ny = dy / 13.5
            lit = -0.62 * nx - 0.78 * ny

            if r >= 12.6:
                # Outer brass-and-iron bevel edge (3/4 lit top-left rim, dark bronze bottom-right)
                if lit > 0.35:
                    cv.set(x, y, R("gilded_brass", 7))
                elif lit > -0.1:
                    cv.set(x, y, R("gilded_brass", 3))
                else:
                    cv.set(x, y, R("gilded_brass", 0))
            elif r >= 11.9:
                # Outer bevel catchlight ring
                b_idx = 12 if lit > 0.35 else (9 if lit > 0.0 else (6 if lit > -0.35 else 3))
                cv.set(x, y, R("gilded_brass", b_idx))
            elif r >= 9.5:
                # Broad brushed brass bolt-ring collar
                grain = ((x * 3 + y) % 5 == 0)
                if lit > 0.42:
                    idx = 11 if not grain else 10
                elif lit > 0.12:
                    idx = 9 if not grain else 8
                elif lit > -0.20:
                    idx = 7 if not grain else 6
                elif lit > -0.50:
                    idx = 5
                else:
                    idx = 3
                cv.set(x, y, R("gilded_brass", idx))
            elif r >= 8.3:
                # 3/4 Recessed inner barrel / casement depth:
                # Dark overhanging soffit at top (ny < -0.12), bright upward-facing brass sill at bottom (ny > 0.18)
                if ny < -0.18:
                    cv.set(x, y, R("gilded_brass", 1) if ny < -0.45 else R("gilded_brass", 2))
                elif ny > 0.20:
                    cv.set(x, y, R("gilded_brass", 11) if nx < 0.15 else R("gilded_brass", 9))
                else:
                    cv.set(x, y, R("gilded_brass", 6) if nx < 0 else R("gilded_brass", 4))
            else:
                glass_pixels.add((x, y))

    # 4) 12 Crisp Domed Brass Bolt Heads around the Brass Ring (r_bolt = 10.8, every 30 deg at 15, 45, ...)
    r_bolt = 10.8
    for k in range(12):
        ang = math.radians(15.0 + k * 30.0)
        bx = int(math.floor(cx + r_bolt * math.cos(ang) - 0.5))
        by = int(math.floor(cy + r_bolt * math.sin(ang) - 0.5))
        cv.set(bx, by, R("gilded_brass", 13))
        cv.set(bx + 1, by, R("gilded_brass", 9))
        cv.set(bx, by + 1, R("gilded_brass", 7))
        cv.set(bx + 1, by + 1, R("gilded_brass", 1))

    # 5) Curved Convex Glass Interior: Bright Twilight Sky, Clouds & Distant Steam Plumes
    twilight_sky: dict[int, RGBA] = {
        7: R("stained_sapphire", 7),
        8: R("stained_sapphire", 8),
        9: R("stained_sapphire", 9),
        10: R("aether_cyan", 7),
        11: R("aether_cyan", 8),
        12: R("aether_cyan", 9),
        13: R("glass", 6),
        14: R("kinari", 5),
        15: R("gaslight_amber", 12),
        16: R("gaslight_amber", 11),
        17: R("porphyry_rose", 10),
        18: R("porphyry_rose", 8),
        19: R("lavender_ashlar", 8),
        20: R("plum_slate", 6),
        21: R("plum_slate", 5),
        22: R("coal_smoke_haze", 5),
        23: R("coal_smoke_haze", 4),
    }
    for (gx, gy) in glass_pixels:
        cv.set(gx, gy, twilight_sky.get(gy, R("aether_cyan", 8)))

    def set_lens(gx: int, gy: int, c: RGBA) -> None:
        if (gx, gy) in glass_pixels:
            cv.set(gx, gy, c)

    # Distant industrial / airship horizon deck silhouette & boiler stack tip (y=21..23)
    for gx in range(8, 24):
        set_lens(gx, 22, R("coal_smoke_haze", 3))
        set_lens(gx, 23, R("coal_smoke_haze", 2))
    set_lens(12, 20, R("coal_smoke_haze", 3))
    set_lens(12, 21, R("coal_smoke_haze", 2))
    set_lens(19, 21, R("coal_smoke_haze", 3))

    # Rising distant white-ivory steam plumes (two billowing columns drifting right in upper wind)
    plume_main = [
        # (x, y, color)
        (12, 19, R("coolwhite", 4)), (13, 19, R("coolwhite", 3)),
        (12, 18, R("white", 6)), (13, 18, R("white", 5)), (14, 18, R("coolwhite", 3)),
        (12, 17, R("white", 6)), (13, 17, R("white", 6)), (14, 17, R("white", 4)), (15, 17, R("coolwhite", 3)),
        (13, 16, R("white", 6)), (14, 16, R("white", 5)), (15, 16, R("coolwhite", 4)),
        (13, 15, R("white", 6)), (14, 15, R("white", 6)), (15, 15, R("white", 5)), (16, 15, R("coolwhite", 3)),
        (14, 14, R("white", 6)), (15, 14, R("white", 5)), (16, 14, R("coolwhite", 4)),
        (15, 13, R("white", 6)), (16, 13, R("white", 5)), (17, 13, R("coolwhite", 4)),
        (16, 12, R("white", 5)), (17, 12, R("coolwhite", 4)),
    ]
    plume_far = [
        (19, 20, R("coolwhite", 3)), (20, 20, R("lavender_ashlar", 8)),
        (19, 19, R("white", 5)), (20, 19, R("coolwhite", 4)),
        (19, 18, R("white", 6)), (20, 18, R("white", 5)), (21, 18, R("coolwhite", 3)),
        (20, 17, R("white", 6)), (21, 17, R("kinari", 5)),
        (20, 16, R("white", 5)), (21, 16, R("coolwhite", 4)),
    ]
    for px, py, pc in plume_main + plume_far:
        set_lens(px, py, pc)

    # Billowing twilight cloud bank across y=18..21
    cloud_puffs = [
        (8, 19, R("kinari", 5)), (9, 18, R("white", 6)), (10, 18, R("kinari", 5)),
        (9, 19, R("white", 5)), (10, 19, R("coolwhite", 4)), (11, 19, R("lavender_ashlar", 9)),
        (8, 20, R("lavender_ashlar", 8)), (9, 20, R("lavender_ashlar", 8)), (10, 20, R("plum_slate", 7)),
        (15, 19, R("gaslight_amber", 12)), (16, 19, R("white", 6)), (17, 19, R("kinari", 5)),
        (15, 20, R("lavender_ashlar", 9)), (16, 20, R("coolwhite", 4)), (17, 20, R("lavender_ashlar", 8)),
        (18, 20, R("plum_slate", 7)), (21, 19, R("kinari", 5)), (22, 19, R("porphyry_rose", 10)),
        (21, 20, R("lavender_ashlar", 8)), (22, 20, R("plum_slate", 7)),
    ]
    for px, py, pc in cloud_puffs:
        set_lens(px, py, pc)

    # 6) Thick Pressurized Convex Glass Bevel Shadow & Crisp Curved Specular Highlights
    for (gx, gy) in glass_pixels:
        dx = (gx + 0.5) - cx
        dy = (gy + 0.5) - cy
        r = math.hypot(dx, dy)
        if r >= 7.5:
            if dy < -1.0:
                # Overhang shadow cast by top inner brass barrel onto glass edge
                cv.set(gx, gy, R("stained_sapphire", 3))
            elif dx > 2.5 and 1.0 < dy < 5.0:
                # Subtle warm twilight glass rim reflection at lower-right
                cv.set(gx, gy, R("coolwhite", 4))

    # Crisp curved bullseye specular highlight arc in upper-left quadrant + pinpoint glint
    for sx, sy, sc in (
        (10, 11, R("white", 6)),
        (10, 10, R("white", 6)),
        (11, 9, R("white", 6)),
        (12, 9, R("white", 6)),
        (13, 9, R("aether_cyan", 11)),
        (9, 12, R("aether_cyan", 11)),
        (11, 10, R("aether_cyan", 11)),
        (9, 14, R("white", 6)),
        (19, 20, R("coolwhite", 5)),
        (20, 19, R("coolwhite", 5)),
    ):
        set_lens(sx, sy, sc)

    return cv.im


# ==============================================================================
# 3. sp-ogv2-in-steam-tea-samovar.png (32x32)
# ==============================================================================
def build_steam_tea_samovar() -> Image.Image:
    """Ornate Victorian brass tea samovar urn resting on a compact mahogany serving
    trolley/side table with delicate porcelain teacups, saucer, and tiny white steam
    wisp rising from the urn chimney.
    """
    cv = Canvas(32, 32)

    # 1) Opaque Grounded Contact Shadow (x=4..28, y=28..30)
    for sy in range(28, 31):
        for sx in range(4, 29):
            if sx in (4, 28) and sy in (28, 30):
                continue
            cv.set(sx, sy, R("boiler_soot", 1))

    # 2) Compact Mahogany Serving Trolley / Side Table (Class A/B 3/4 geometry)
    # 2a) Recessed back legs (darker & ending higher at y=28 for true 3/4 depth)
    for lx in (7, 24):
        for ly in range(23, 28):
            cv.set(lx, ly, R("darkwood", 1))
            cv.set(lx + 1, ly, R("darkwood", 2))
        cv.set(lx, 28, R("antique_bronze", 4))

    # 2b) Lower Mahogany Serving Shelf (3/4 top plane at y=25..26 + front edge y=27)
    cv.hline(6, 26, 25, R("walnut_burl", 5))
    cv.hline(6, 26, 26, R("walnut_burl", 6))
    cv.hline(6, 26, 27, R("darkwood", 0))
    # Tiny copper tea caddy & folded linen napkin on the lower shelf
    for ty in range(23, 26):
        cv.set(13, ty, R("burnished_copper", 9 if ty == 23 else 8))
        cv.set(14, ty, R("burnished_copper", 6))
        cv.set(15, ty, R("burnished_copper", 3))
    cv.set(14, 23, R("gilded_brass", 11))
    for nx in range(18, 22):
        cv.set(nx, 25, R("parchment_linen", 13 if nx < 20 else 11))
        cv.set(nx, 26, R("parchment_linen", 10))

    # 2c) Left Brass Push-Handle Bar (x=2..4, y=16..19)
    cv.set(3, 16, R("gilded_brass", 9))
    cv.set(2, 16, R("gilded_brass", 12))
    cv.set(2, 17, R("gilded_brass", 10))
    cv.set(2, 18, R("gilded_brass", 8))
    cv.set(2, 19, R("gilded_brass", 3))
    cv.set(3, 19, R("gilded_brass", 5))

    # 2d) 3/4 Mahogany Tabletop Plane (x=4..28, y=15..21 -> 7px deep top + 1px front lip + 2px apron)
    cv.stroke_rect(4, 15, 25, 9, R("darkwood", 0))
    for ty in range(16, 21):
        for tx in range(5, 28):
            # Silky horizontal 3px mahogany burl woodgrain streaks
            grain = (((tx // 3) + ty * 2) % 5 == 0)
            if ty == 16:
                c = R("walnut_burl", 7) if tx < 22 else R("walnut_burl", 6)
            elif tx <= 6:
                c = R("walnut_burl", 7)
            elif tx >= 26:
                c = R("walnut_burl", 4)
            else:
                c = R("walnut_burl", 4) if grain else R("walnut_burl", 6 if ty <= 18 else 5)
            cv.set(tx, ty, c)

    # Raised brass gallery corner posts on back of trolley top
    for gx in (5, 16, 27):
        cv.set(gx, 14, R("gilded_brass", 11))
        cv.set(gx, 15, R("gilded_brass", 7))
    cv.hline(6, 26, 14, R("gilded_brass", 8))

    # Crisp 1px front bevel lip (y=21) with gilded-brass corner bindings
    for tx in range(5, 28):
        if tx in (5, 6, 26, 27):
            cv.set(tx, 21, R("gilded_brass", 11 if tx < 16 else 8))
        else:
            cv.set(tx, 21, R("teak_varnish", 8))

    # 2px carved mahogany front apron / drawer fascia (y=22..23)
    for tx in range(5, 28):
        cv.set(tx, 22, R("walnut_burl", 4) if 7 <= tx <= 25 else R("walnut_burl", 3))
        cv.set(tx, 23, R("darkwood", 0))
    # Brass drawer pull knob on front apron
    cv.set(15, 22, R("gilded_brass", 11))
    cv.set(16, 22, R("gilded_brass", 9))

    # 2e) Foreground Turned Mahogany Legs (x=5..6 and x=26..27, y=23..28) & Spoked Brass Caster Wheels
    for lx in (5, 26):
        for ly in range(23, 28):
            ring = (ly == 25)
            cv.set(lx, ly, R("gilded_brass", 9) if ring else R("walnut_burl", 6))
            cv.set(lx + 1, ly, R("gilded_brass", 5) if ring else R("darkwood", 1))
        # Brass caster wheel (y=28..30)
        cv.set(lx, 28, R("gilded_brass", 11))
        cv.set(lx + 1, 28, R("gilded_brass", 7))
        cv.set(lx, 29, R("gilded_brass", 9))
        cv.set(lx + 1, 29, R("darkwood", 0))
        cv.set(lx, 30, R("gilded_brass", 3))
        cv.set(lx + 1, 30, R("boiler_soot", 0))

    # 3) Ornate Victorian Brass Tea Samovar Urn (resting on left-center of tabletop, cx=12)
    # Contact shadow on mahogany tabletop
    cv.hline(9, 16, 19, R("darkwood", 1))
    cv.hline(10, 16, 18, R("darkwood", 2))

    # Footed brass pedestal & glowing charcoal-warmer firebox vents (y=16..18)
    for sx, c_idx in ((9, 8), (10, 11), (11, 9), (12, 8), (13, 6), (14, 4), (15, 2)):
        cv.set(sx, 18, R("gilded_brass", c_idx))
    for sx, c_idx in ((10, 9), (11, 7), (12, 7), (13, 5), (14, 3)):
        cv.set(sx, 17, R("gilded_brass", c_idx))
        cv.set(sx, 16, R("gilded_brass", max(2, c_idx - 1)))
    # Glowing ember pinpoints inside the samovar firebox grille
    cv.set(11, 17, R("gaslight_amber", 11))
    cv.set(13, 17, R("furnace_ember", 9))

    # Sculpted bulbous brass amphora urn body (y=8..15)
    urn_rows: list[tuple[int, int, int]] = [
        (8, 9, 15),
        (9, 8, 16),
        (10, 8, 16),
        (11, 8, 16),
        (12, 8, 16),
        (13, 9, 15),
        (14, 9, 15),
        (15, 10, 14),
    ]
    for uy, x_lo, x_hi in urn_rows:
        span = max(1, x_hi - x_lo)
        for ux in range(x_lo, x_hi + 1):
            t = (ux - x_lo) / span  # 0.0 left -> 1.0 right
            if ux == x_lo:
                col = R("gilded_brass", 3)
            elif ux == x_hi:
                col = R("gilded_brass", 1)
            elif t < 0.30:
                col = R("gilded_brass", 13 if uy in (9, 10, 11) else 12)
            elif t < 0.50:
                col = R("gilded_brass", 10)
            elif t < 0.72:
                col = R("gilded_brass", 8)
            else:
                col = R("gilded_brass", 5)
            # Decorative chased copper-and-gold horizontal belly band at y=10
            if uy == 10 and x_lo < ux < x_hi:
                col = R("burnished_copper", 10 if t < 0.35 else (7 if t < 0.7 else 4))
            cv.set(ux, uy, col)

    # Twin ornate curved scrollwork side handles with turned darkwood grips (y=9..13)
    # Left handle (x=6..7)
    cv.set(7, 9, R("gilded_brass", 11))
    cv.set(6, 9, R("gilded_brass", 10))
    cv.set(6, 10, R("darkwood", 3))
    cv.set(6, 11, R("darkwood", 1))
    cv.set(6, 12, R("gilded_brass", 7))
    cv.set(7, 13, R("gilded_brass", 5))
    # Right handle (x=17..18)
    cv.set(17, 9, R("gilded_brass", 9))
    cv.set(18, 9, R("gilded_brass", 7))
    cv.set(18, 10, R("darkwood", 2))
    cv.set(18, 11, R("darkwood", 0))
    cv.set(18, 12, R("gilded_brass", 4))
    cv.set(17, 13, R("gilded_brass", 3))

    # Front brass spigot tap & valve key (x=12..14, y=13..15)
    cv.set(12, 13, R("crimson_enamel", 8))
    cv.set(12, 14, R("gilded_brass", 12))
    cv.set(12, 15, R("gilded_brass", 9))

    # 3/4 Elliptical Domed Lid (y=6..8) & Crown Steam Chimney Collar (y=4..5)
    for sx, c_idx in ((9, 6), (10, 11), (11, 13), (12, 11), (13, 9), (14, 7), (15, 3)):
        cv.set(sx, 7, R("gilded_brass", c_idx))
    for sx, c_idx in ((10, 9), (11, 12), (12, 10), (13, 8), (14, 5)):
        cv.set(sx, 6, R("gilded_brass", c_idx))
    # Crown chimney ring with visible 3/4 dark flue opening at (12, 4)
    cv.set(11, 5, R("gilded_brass", 11))
    cv.set(12, 5, R("gilded_brass", 9))
    cv.set(13, 5, R("gilded_brass", 5))
    cv.set(11, 4, R("gilded_brass", 12))
    cv.set(12, 4, R("darkwood", 1))
    cv.set(13, 4, R("gilded_brass", 7))

    # 4) Tiny Crisp White Steam Wisp Rising from the Urn Chimney (y=0..3, binary alpha 255)
    for wx, wy, wc in (
        (12, 3, R("white", 6)),
        (13, 3, R("coolwhite", 4)),
        (13, 2, R("white", 6)),
        (14, 2, R("white", 5)),
        (12, 1, R("coolwhite", 4)),
        (13, 1, R("white", 6)),
        (14, 0, R("white", 5)),
    ):
        cv.set(wx, wy, wc)

    # 5) Delicate Porcelain Teacups & Saucer on Right Half of Tabletop (x=19..26, y=15..20)
    # 5a) Rear dainty porcelain teacup (x=19..21, y=15..17)
    cv.set(19, 15, R("white", 6))
    cv.set(20, 15, R("burnished_copper", 7))  # warm Ceylon tea inside rim
    cv.set(21, 15, R("coolwhite", 4))
    cv.set(19, 16, R("white", 6))
    cv.set(20, 16, R("cobalt_enamel", 7))     # delicate blue china motif
    cv.set(21, 16, R("coolwhite", 3))
    cv.hline(19, 21, 17, R("darkwood", 2))

    # 5b) Foreground Porcelain Teacup & Saucer with Gold-and-Cobalt Trim (x=20..26, y=16..20)
    # Tabletop contact shadow under saucer
    cv.hline(21, 25, 20, R("darkwood", 1))
    # 3/4 Elliptical porcelain saucer (x=20..25, y=18..19)
    cv.set(20, 19, R("white", 5))
    cv.set(21, 19, R("white", 6))
    cv.set(22, 19, R("gilded_brass", 10))
    cv.set(23, 19, R("white", 5))
    cv.set(24, 19, R("coolwhite", 3))
    cv.set(25, 19, R("coolwhite", 2))
    cv.set(20, 18, R("white", 6))
    cv.set(25, 18, R("coolwhite", 3))
    # Porcelain cup bowl & 3/4 amber tea surface (x=21..24, y=16..18) + dainty handle at x=25
    cv.set(21, 16, R("white", 6))
    cv.set(22, 16, R("burnished_copper", 8))
    cv.set(23, 16, R("gaslight_amber", 8))
    cv.set(24, 16, R("white", 5))
    cv.set(21, 17, R("white", 6))
    cv.set(22, 17, R("cobalt_enamel", 8))
    cv.set(23, 17, R("white", 5))
    cv.set(24, 17, R("coolwhite", 3))
    cv.set(25, 17, R("white", 5))             # curved porcelain ear handle
    cv.set(21, 18, R("white", 5))
    cv.set(22, 18, R("white", 6))
    cv.set(23, 18, R("coolwhite", 3))
    cv.set(24, 18, R("coolwhite", 2))
    cv.set(25, 18, R("coolwhite", 2))

    return cv.im


# ==============================================================================
# 4. sp-ogv2-in-gear-blueprint-board.png (48x32)
# ==============================================================================
def build_gear_blueprint_board() -> Image.Image:
    """Wall-mounted mahogany-and-brass framed drafting pinboard displaying pinned
    cyan engineering blueprints of interlocking clockwork gears, a brass pressure
    gauge dial, and brass calipers pinned to the corner.
    """
    cv = Canvas(48, 32)

    # 1) 3/4 Wall Relief Drop Shadow (bottom y=29..30, right x=46)
    cv.hline(3, 46, 29, R("boiler_soot", 1))
    cv.hline(4, 45, 30, R("boiler_soot", 1))
    cv.vline(46, 4, 29, R("boiler_soot", 1))

    # 2) Mahogany-and-Brass Frame (x=2..45, y=2..28) with Class-B 3/4 Top Bevel & Projecting Chalk Ledge
    cv.stroke_rect(2, 2, 44, 26, R("darkwood", 0))
    # Lit 3/4 upper mahogany frame top ledge (y=3) + inner brass bead molding (y=4)
    cv.hline(3, 44, 3, R("teak_varnish", 8))
    cv.hline(4, 43, 4, R("gilded_brass", 10))
    # Vertical mahogany stiles & inner brass fillets
    cv.vline(3, 4, 25, R("walnut_burl", 6))
    cv.vline(4, 4, 25, R("gilded_brass", 8))
    cv.vline(43, 4, 25, R("gilded_brass", 5))
    cv.vline(44, 4, 25, R("walnut_burl", 4))

    # 3) Recessed Victorian Cork / Saddle-Baize Pinboard Backing (x=5..42, y=5..24)
    for py in range(5, 25):
        for px in range(5, 43):
            if py == 5 or px == 5:
                # 3/4 top-left frame overhang shadow onto recessed corkboard
                cv.set(px, py, R("darkwood", 1))
            else:
                h = hash2d(px, py, 41) % 5
                c = R("oiled_leather", 4 if h in (0, 1) else (3 if h in (2, 3) else 5))
                cv.set(px, py, c)

    # 3/4 Projecting Bottom Instrument & Chalk Ledge (x=1..46, y=25..28)
    cv.hline(2, 45, 25, R("gilded_brass", 7))
    cv.hline(1, 46, 26, R("teak_varnish", 7))
    cv.hline(1, 46, 27, R("teak_varnish", 9))
    cv.hline(1, 46, 28, R("darkwood", 0))
    cv.set(1, 26, R("darkwood", 0))
    cv.set(1, 27, R("darkwood", 0))
    cv.set(46, 26, R("darkwood", 0))
    cv.set(46, 27, R("darkwood", 0))
    # White drafting chalk stick & brass scale rule resting on the 3/4 bottom ledge
    cv.hline(9, 13, 26, R("white", 6))
    cv.hline(21, 30, 26, R("gilded_brass", 12))

    # 4 Riveted Gilded-Brass Corner Gusset Brackets
    for cx0, cy0 in ((2, 2), (42, 2), (2, 23), (42, 23)):
        for dy in range(4):
            for dx in range(4):
                is_edge = (dx in (0, 3)) or (dy in (0, 3))
                cv.set(cx0 + dx, cy0 + dy, R("gilded_brass", 4 if is_edge else 9))
        cv.set(cx0 + 1, cy0 + 1, R("gilded_brass", 13))

    # 4) Main Pinned Cyanotype Engineering Blueprint of Interlocking Clockwork Gears (x=7..31, y=6..23)
    # 1px paper drop shadow on corkboard
    cv.hline(8, 32, 24, R("darkwood", 1))
    cv.vline(32, 7, 24, R("darkwood", 1))

    # Prussian-cyan blueprint field with subtle 4px engineering coordinate grid
    for by in range(6, 24):
        for bx in range(7, 32):
            grid = ((bx - 7) % 4 == 0) or ((by - 6) % 4 == 0)
            cv.set(bx, by, R("aether_cyan", 3) if grid else R("prussian_iron", 3))

    # Crisp 1px cyan technical border line inset (x=8..30, y=7..22) + lower-right title block
    cv.stroke_rect(8, 7, 23, 16, R("aether_cyan", 7))
    cv.stroke_rect(24, 19, 6, 3, R("aether_cyan", 8))
    cv.set(26, 20, R("aether_cyan", 10))
    cv.set(28, 20, R("aether_cyan", 10))
    # Slight dog-ear curl on bottom-left corner of sheet
    cv.set(7, 23, R("oiled_leather", 3))
    cv.set(7, 22, R("coolwhite", 4))
    cv.set(8, 23, R("coolwhite", 4))
    cv.set(8, 22, R("white", 6))

    # Interlocking Clockwork Gears Technical Linework:
    # 4a) Primary Large Spur Gear centered at (15, 14)
    gx1, gy1 = 15, 14
    # Outer pitch ring (radius ~3.2)
    ring1 = [
        (-2, -3), (-1, -3), (0, -3), (1, -3), (2, -3),
        (-2, 3), (-1, 3), (0, 3), (1, 3), (2, 3),
        (-3, -2), (-3, -1), (-3, 0), (-3, 1), (-3, 2),
        (3, -2), (3, -1), (3, 0), (3, 1), (3, 2),
        (-2, -2), (2, -2), (-2, 2), (2, 2),
    ]
    for dx, dy in ring1:
        cv.set(gx1 + dx, gy1 + dy, R("aether_cyan", 10))
    # 8 Crisp Orthogonal & Diagonal Spur Teeth
    teeth1 = [
        (0, -4), (0, -5), (0, 4), (0, 5),
        (-4, 0), (-5, 0), (4, 0),
        (-3, -3), (-4, -4), (3, -3), (4, -4),
        (-3, 3), (-4, 4), (3, 3), (4, 4),
    ]
    for dx, dy in teeth1:
        cv.set(gx1 + dx, gy1 + dy, R("aether_cyan", 11))
    # Inner spokes & bright white axle crosshair
    for s in (-2, -1, 1, 2):
        cv.set(gx1 + s, gy1, R("aether_cyan", 7))
        cv.set(gx1, gy1 + s, R("aether_cyan", 7))
    cv.set(gx1, gy1, R("white", 6))
    cv.set(gx1 - 1, gy1 - 3, R("white", 6))
    cv.set(gx1 - 3, gy1 - 1, R("white", 6))

    # 4b) Meshing Secondary Pinion Gear centered at (24, 12) (interlocks at x=19..20, y=13)
    gx2, gy2 = 24, 12
    ring2 = [
        (-1, -2), (0, -2), (1, -2),
        (-1, 2), (0, 2), (1, 2),
        (-2, -1), (-2, 0), (-2, 1),
        (2, -1), (2, 0), (2, 1),
    ]
    for dx, dy in ring2:
        cv.set(gx2 + dx, gy2 + dy, R("aether_cyan", 10))
    teeth2 = [
        (0, -3), (0, 3), (-3, 0), (3, 0),
        (-2, -2), (2, -2), (-2, 2), (2, 2),
        (-4, 1),  # meshing tooth engaged directly with Gear 1
    ]
    for dx, dy in teeth2:
        cv.set(gx2 + dx, gy2 + dy, R("aether_cyan", 11))
    cv.set(gx2, gy2, R("white", 6))
    cv.set(gx2, gy2 - 2, R("white", 6))

    # Technical dimension callout lines & ticks on blueprint
    cv.hline(11, 19, 20, R("aether_cyan", 6))
    cv.set(11, 19, R("aether_cyan", 8))
    cv.set(19, 19, R("aether_cyan", 8))

    # Brass thumbtack pins at corners of the blueprint sheet
    for tx, ty in ((9, 8), (29, 8), (29, 21)):
        cv.set(tx, ty, R("gilded_brass", 13))

    # 5) Overlapping Mini Parchment Gear-Ratio Note Card (x=28..33, y=16..23)
    cv.vline(34, 17, 23, R("darkwood", 1))
    for ny in range(16, 24):
        for nx in range(28, 34):
            cv.set(nx, ny, R("parchment_linen", 13 if (nx + ny) % 3 != 0 else 11))
    cv.hline(29, 32, 18, R("walnut_burl", 5))
    cv.hline(29, 31, 20, R("walnut_burl", 5))
    cv.hline(29, 32, 22, R("walnut_burl", 5))
    # Crimson-enamel pushpin holding the note card
    cv.set(31, 16, R("crimson_enamel", 8))

    # 6) Mounted Brass Pressure Gauge Dial (cx=37, cy=9 -> x=34..40, y=6..12)
    # Copper capillary reference stem rising to upper brass frame
    cv.set(37, 5, R("burnished_copper", 9))
    cv.set(38, 5, R("burnished_copper", 5))
    # Drop shadow on corkboard
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            if math.hypot(dx, dy) <= 3.5:
                cv.set(37 + dx + 1, 9 + dy + 1, R("darkwood", 1))
    # Circular brass bezel & ivory dial face
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d = math.hypot(dx, dy)
            if d > 3.5:
                continue
            if d >= 2.3:
                b_idx = 12 if (dx + dy) < -1 else (9 if (dx + dy) <= 1 else 4)
                cv.set(37 + dx, 9 + dy, R("gilded_brass", b_idx))
            else:
                cv.set(37 + dx, 9 + dy, R("white", 6) if (dx + dy) <= 0 else R("cream", 5))
    # Dial graduations & crisp crimson indicator needle
    cv.set(35, 9, R("ink", 1))
    cv.set(37, 7, R("ink", 1))
    cv.set(37, 9, R("crimson_enamel", 7))
    cv.set(38, 8, R("crimson_enamel", 8))
    cv.set(39, 8, R("crimson_enamel", 6))

    # 7) Brass Outside Calipers Pinned to the Bottom-Right Corner (x=35..42, y=14..23)
    caliper_pts: list[tuple[int, int, int]] = [
        # Pivot ring & mounting pin at top (38..39, 14..15)
        (38, 14, 13), (39, 14, 10),
        (38, 15, 11), (39, 15, 8),
        # Left bowed caliper jaw curving out then pinching inward at tip (37, 23)
        (37, 16, 12),
        (36, 17, 12),
        (35, 18, 11),
        (35, 19, 11),
        (35, 20, 10),
        (36, 21, 10),
        (36, 22, 9),
        (37, 23, 12),
        # Right bowed caliper jaw curving out then pinching inward at tip (40, 23)
        (40, 16, 9),
        (41, 17, 9),
        (42, 18, 8),
        (42, 19, 8),
        (42, 20, 7),
        (41, 21, 7),
        (41, 22, 6),
        (40, 23, 10),
        # Adjustment thumb-screw crossbar across y=17
        (37, 17, 7), (38, 17, 8), (39, 17, 7), (40, 17, 6),
    ]
    # 1px drop shadow on corkboard first
    for px, py, _ in caliper_pts:
        if py + 1 <= 24 and px + 1 <= 42:
            cv.set(px + 1, py + 1, R("darkwood", 1))
    for px, py, b_idx in caliper_pts:
        cv.set(px, py, R("gilded_brass", b_idx))

    return cv.im


SPRITE_BUILDERS = [
    ("sp-ogv2-in-brass-arch-window.png", build_brass_arch_window),
    ("sp-ogv2-in-porthole-sky-window.png", build_porthole_sky_window),
    ("sp-ogv2-in-steam-tea-samovar.png", build_steam_tea_samovar),
    ("sp-ogv2-in-gear-blueprint-board.png", build_gear_blueprint_board),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Palette: {PALETTE_PATH} ({len(ALLOWED_RGB)} locked colors)")
    print(f"Output : {OUT_DIR}\n")
    for filename, builder in SPRITE_BUILDERS:
        im = builder()
        rep = save_and_verify(im, filename, OUT_DIR)
        print(
            f"{filename:36s} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:3d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"dL={rep.oklab_dl_span:5.2f} adj_dL={rep.adj_oklab_dl:4.2f} | "
            f"sha256={rep.pixel_sha256}"
        )


if __name__ == "__main__":
    main()
