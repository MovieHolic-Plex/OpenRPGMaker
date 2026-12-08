#!/usr/bin/env python3
"""Wave 02 — Victorian Steampunk City (`steampunk_city`) Indoor Lab / Airship / Station Props Remake
(object-gen-v2 Pure 1-Pass).

Generates 12 authentic 3/4 top-down RM2000/RPG Maker pixel-art indoor sprites strictly locked
to `tiledata/steampunk-city/steampunk-fable-master.json` (zero #000000, binary alpha 0/255):
  1.  `sp-ogv2-in-vertical-piston-press.png`     (32x48, 2x3 floor)
  2.  `sp-ogv2-in-voltaic-coil-rack.png`         (32x48, 2x3 wall)
  3.  `sp-ogv2-in-alchemical-glass-distiller.png`(48x32, 3x2 floor)
  4.  `sp-ogv2-in-battery-jar-bank.png`          (32x32, 2x2 floor)
  5.  `sp-ogv2-in-brass-orrery-globe.png`        (32x32, 2x2 floor)
  6.  `sp-ogv2-in-airship-helm-wheel.png`        (48x32, 3x2 floor)
  7.  `sp-ogv2-in-navigation-chart-table.png`    (48x32, 3x2 floor)
  8.  `sp-ogv2-in-pneumatic-tube-terminal.png`   (32x48, 2x3 wall)
  9.  `sp-ogv2-in-brass-ticket-booth.png`        (48x48, 3x3 wall)
  10. `sp-ogv2-in-departure-flap-board.png`      (48x32, 3x2 wall)
  11. `sp-ogv2-in-iron-catwalk-stairs.png`       (32x48, 2x3 flat walkable stair)
  12. `sp-ogv2-in-station-oak-bench.png`         (48x32, 3x2 floor)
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

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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


def draw_contact_shadow_rect(cv: Canvas, x0: int, y0: int, x1: int, y1: int, ramp: str = "boiler_soot", idx: int = 1) -> None:
    """Opaque grounded contact shadow with rounded corners."""
    c = R(ramp, idx)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            cv.set(x, y, c)


def draw_pressure_dial(cv: Canvas, cx: int, cy: int, size: int = 7, needle_dx: int = 1, needle_dy: int = -1) -> None:
    """Hand-tuned razor-sharp pixel-art circular brass gauge (size=5 or size=7)."""
    if size <= 5:
        # Crisp 5x5 round gauge (3-5-5-5-3)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                is_rim = (abs(dx) == 2 or abs(dy) == 2 or (abs(dx) == 1 and abs(dy) == 1 and (dx + dy) > 1))
                if abs(dx) == 2 or abs(dy) == 2:
                    lit = -(dx + dy)
                    b_idx = 12 if lit >= 1 else (9 if lit >= -1 else 5)
                    cv.set(cx + dx, cy + dy, R("gilded_brass", b_idx))
                else:
                    cv.set(cx + dx, cy + dy, R("white", 6) if (dx + dy) <= 0 else R("cream", 5))
        cv.set(cx, cy, R("crimson_enamel", 8))
        cv.set(cx + needle_dx, cy + needle_dy, R("ink", 0))
        return

    # Crisp 7x7 round gauge (3-5-7-7-7-5-3, zero cardinal spikes!)
    spans = {-3: 1, -2: 2, -1: 3, 0: 3, 1: 3, 2: 2, 3: 1}
    inner = {-2: 1, -1: 2, 0: 2, 1: 2, 2: 1}
    for dy, hw in spans.items():
        in_hw = inner.get(dy, -1)
        for dx in range(-hw, hw + 1):
            if abs(dx) <= in_hw:
                cv.set(cx + dx, cy + dy, R("white", 6) if (dx + dy) <= 0 else R("cream", 5))
            else:
                lit = -(dx + dy)
                b_idx = 13 if lit >= 3 else (10 if lit >= 0 else (7 if lit >= -2 else 4))
                cv.set(cx + dx, cy + dy, R("gilded_brass", b_idx))
    cv.set(cx, cy, R("crimson_enamel", 7))
    cv.set(cx + needle_dx, cy + needle_dy, R("crimson_enamel", 9))


def draw_wood_top(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "walnut_burl",
    base_idx: int = 6,
    seed: int = 7,
) -> None:
    """Silky horizontal woodgrain 3/4 top surface with top-left illumination."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            grain = (((x // 3) + y * 2 + seed) % 5 == 0)
            streak = (hash2d(x // 2, y, seed) % 7 == 0)
            idx = base_idx
            if y == y0 or x == x0:
                idx = base_idx + 1
            elif x >= x1 - 1:
                idx = base_idx - 1
            if grain:
                idx -= 1
            elif streak and x < (x0 + x1) // 2:
                idx += 1
            cv.set(x, y, R(ramp, idx))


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
# 1. sp-ogv2-in-vertical-piston-press.png (32x48, 2x3 floor)
# ==============================================================================
def build_vertical_piston_press() -> Image.Image:
    """Tall riveted iron hydraulic/steam stamping press with central gleaming
    brass piston rod, pressure gauge, and lower die anvil.
    """
    cv = Canvas(32, 48)

    # 1) Grounded contact shadow (x=3..29, y=44..46)
    draw_contact_shadow_rect(cv, 3, 44, 29, 46)

    # 2) Heavy Cast-Iron Machine Bed & Plinth (x=3..28, y=31..45)
    # 2a) 3/4 Top surface of press bed (y=31..36 -> 6px deep horizontal bed!)
    cv.stroke_rect(3, 31, 26, 14, R("gunmetal_blue", 0))
    for y in range(32, 37):
        for x in range(4, 28):
            lit = 6 if (x < 18 and y <= 34) else (5 if x < 24 else 4)
            # Machined T-slot channels across the steel bed
            if y in (33, 35) and 6 <= x <= 25:
                cv.set(x, y, R("gunmetal_blue", 2))
            else:
                cv.set(x, y, R("gunmetal_blue", lit))

    # Crisp 1px front bevel of machine bed (y=37) + 1px overhang shadow (y=38)
    for x in range(4, 28):
        cv.set(x, 37, R("gunmetal_blue", 9 if x < 18 else 7))
        cv.set(x, 38, R("boiler_soot", 0))

    # Front cast-iron pedestal skirt (y=39..44) with recessed arch & bolted floor lugs
    for y in range(39, 44):
        for x in range(4, 28):
            if 10 <= x <= 21 and y >= 40:
                # Recessed cast-iron arch cavity under the bed
                cv.set(x, y, R("boiler_soot", 1 if y > 40 else 0))
            else:
                tone = 5 if x < 10 else (4 if x < 23 else 3)
                cv.set(x, y, R("gunmetal_blue", tone))
    # Bolted floor-flange feet (left x=2..8, right x=23..29, y=43..45)
    for fx0 in (2, 23):
        cv.hline(fx0, fx0 + 6, 43, R("gunmetal_blue", 7))
        cv.hline(fx0, fx0 + 6, 44, R("gunmetal_blue", 4))
        cv.hline(fx0, fx0 + 6, 45, R("gunmetal_blue", 0))
        cv.set(fx0, 43, R("gunmetal_blue", 0))
        cv.set(fx0 + 6, 43, R("gunmetal_blue", 0))
        # Brass anchor bolts on feet
        cv.set(fx0 + 2, 43, R("gilded_brass", 11))
        cv.set(fx0 + 4, 43, R("gilded_brass", 9))

    # Brass builder plaque on upper front skirt
    cv.hline(12, 19, 39, R("gilded_brass", 9))
    cv.set(13, 39, R("gilded_brass", 12))

    # 2b) Lower Die Anvil Block seated in center of 3/4 bed (x=10..21, y=31..36)
    # Contact shadow of anvil on bed
    cv.hline(10, 22, 36, R("boiler_soot", 0))
    # 3/4 Top die face (y=31..33) + die front face (y=34..35)
    for x in range(10, 22):
        edge = x in (10, 21)
        cv.set(x, 31, R("pewter_zinc", 2 if edge else 8))
        cv.set(x, 32, R("pewter_zinc", 2 if edge else 9))
        cv.set(x, 33, R("pewter_zinc", 2 if edge else 10))
        cv.set(x, 34, R("pewter_zinc", 1 if edge else 5))
        cv.set(x, 35, R("pewter_zinc", 1 if edge else 3))
    # Gleaming stamped copper/brass workpiece seated inside lower die recess
    cv.hline(13, 18, 32, R("burnished_copper", 10))
    cv.hline(13, 18, 33, R("gilded_brass", 12))

    # 3) Twin Vertical Riveted Cast-Iron Column Uprights (x=4..8 and x=23..27, y=13..34)
    for cx0, is_left in ((4, True), (23, False)):
        for y in range(13, 35):
            cv.set(cx0, y, R("gunmetal_blue", 1))
            cv.set(cx0 + 1, y, R("gunmetal_blue", 7 if is_left else 5))
            cv.set(cx0 + 2, y, R("gunmetal_blue", 5 if is_left else 4))
            cv.set(cx0 + 3, y, R("gunmetal_blue", 3 if is_left else 2))
            cv.set(cx0 + 4, y, R("gunmetal_blue", 0))
            if y % 4 == 2 and y <= 31:
                cv.set(cx0 + 2, y, R("gilded_brass", 11 if is_left else 9))
        # Column base gusset collars on the 3/4 bed
        cv.hline(cx0, cx0 + 4, 34, R("gunmetal_blue", 6 if is_left else 4))
        cv.hline(cx0, cx0 + 4, 35, R("boiler_soot", 0))
        # Inner polished steel guide rails for the stamping ram (x=9 and x=22, y=14..31)
        gx = 9 if is_left else 22
        for y in range(14, 31):
            cv.set(gx, y, R("tarnished_silver", 9 if is_left else 6))

    # Left side manual steam valve wheel & copper supply pipe (x=1..3, y=11..25)
    for y in range(11, 21):
        cv.set(2, y, R("burnished_copper", 9))
        cv.set(3, y, R("burnished_copper", 5))
    # 3/4 Elliptical Crimson Valve Handwheel at x=1..3, y=20..25
    cv.set(2, 20, R("crimson_enamel", 10))
    cv.set(1, 21, R("crimson_enamel", 10))
    cv.set(2, 21, R("crimson_enamel", 7))
    cv.set(1, 22, R("crimson_enamel", 9))
    cv.set(2, 22, R("gilded_brass", 12))
    cv.set(3, 22, R("gilded_brass", 8))
    cv.set(1, 23, R("crimson_enamel", 8))
    cv.set(2, 23, R("gilded_brass", 10))
    cv.set(3, 23, R("gilded_brass", 6))
    cv.set(1, 24, R("crimson_enamel", 6))
    cv.set(2, 24, R("crimson_enamel", 5))

    # 4) Upper Press Crown Architrave & Steam Cylinder Head (x=3..28, y=3..14)
    cv.stroke_rect(3, 4, 26, 11, R("gunmetal_blue", 0))
    # 4a) 3/4 Top Plane of Crown Arch (x=4..27, y=5..8 -> 4px deep flat top + cylinder dome above)
    for y in range(5, 9):
        for x in range(4, 28):
            c_idx = 7 if (x < 18 and y <= 6) else (6 if x < 23 else 5)
            cv.set(x, y, R("gunmetal_blue", c_idx))
    # Crisp 1px front bevel of crown (y=9) + front riveted housing (y=10..13)
    for x in range(4, 28):
        cv.set(x, 9, R("gunmetal_blue", 10 if x < 18 else 8))
        for y in range(10, 14):
            cv.set(x, y, R("gunmetal_blue", 5 if x < 16 else (4 if x < 23 else 3)))
    cv.hline(4, 27, 14, R("boiler_soot", 0))
    # Rivet row across crown fascia
    for rx in (5, 8, 11, 20, 26):
        cv.set(rx, 11, R("gilded_brass", 11 if rx < 16 else 9))

    # 4b) Top Central Steam Cylinder Dome Cap (x=10..21, y=1..7) with 3/4 elliptical brass head
    for y in range(2, 8):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.8
            dy = (y - 4.0) / 2.6
            if y <= 4 and (dx * dx + dy * dy) > 1.05:
                continue
            if x in (10, 21) or y == 2:
                cv.set(x, y, R("gilded_brass", 3 if x == 21 else 6))
            elif y <= 4:
                # 3/4 Elliptical brass cylinder dome top
                cv.set(x, y, R("gilded_brass", 12 if x < 16 else 9))
            else:
                t = (x - 10) / 11.0
                idx = 8 if t < 0.25 else (10 if t < 0.45 else (6 if t < 0.75 else 3))
                cv.set(x, y, R("burnished_copper", idx))
    # Brass safety relief whistle at crown apex (x=15..16, y=0..2)
    cv.set(15, 0, R("gilded_brass", 13))
    cv.set(16, 0, R("gilded_brass", 9))
    cv.set(15, 1, R("gilded_brass", 11))
    cv.set(16, 1, R("gilded_brass", 7))

    # 5) Central Steam Cylinder Barrel, Gleaming Brass Piston Rod & Upper Stamping Ram
    # Upper copper-lagged steam cylinder barrel (x=11..20, y=14..20)
    for y in range(14, 21):
        for x in range(11, 21):
            t = (x - 11) / 9.0
            if x == 11:
                col = R("burnished_copper", 3)
            elif x == 20:
                col = R("burnished_copper", 1)
            elif y in (14, 20):
                # Brass gland collars
                b = 12 if t < 0.35 else (9 if t < 0.68 else 5)
                col = R("gilded_brass", b)
            else:
                c = 11 if (0.15 <= t <= 0.35) else (8 if t < 0.6 else (6 if t < 0.8 else 4))
                col = R("burnished_copper", c)
            cv.set(x, y, col)

    # Central Gleaming Polished Brass Piston Rod (x=13..18, y=21..26)
    for y in range(21, 27):
        cv.set(13, y, R("gilded_brass", 5))
        cv.set(14, y, R("gilded_brass", 11))
        cv.set(15, y, R("gilded_brass", 13))  # crisp cylindrical specular highlight
        cv.set(16, y, R("gilded_brass", 10))
        cv.set(17, y, R("gilded_brass", 7))
        cv.set(18, y, R("gilded_brass", 2))

    # Tiny crisp white steam wisp escaping piston packing gland (x=19..21, y=20..22)
    cv.set(20, 21, R("white", 6))
    cv.set(21, 20, R("coolwhite", 4))
    cv.set(21, 22, R("coolwhite", 3))

    # Guided Upper Stamping Ram / Crosshead (x=10..21, y=27..30) sliding between guide rails
    # 3/4 top ledge of ram (y=27) + front bevel (y=28) + heavy steel die holder (y=29..30)
    for x in range(10, 22):
        if x in (10, 21):
            for y in range(27, 31):
                cv.set(x, y, R("gunmetal_blue", 1))
        else:
            cv.set(x, 27, R("gunmetal_blue", 8 if x < 17 else 6))
            cv.set(x, 28, R("tarnished_silver", 11 if x < 16 else 8))
            cv.set(x, 29, R("gunmetal_blue", 5 if x < 17 else 3))
            cv.set(x, 30, R("boiler_soot", 0))
    # Brass guide shoes at x=10, 21
    cv.set(10, 28, R("gilded_brass", 11))
    cv.set(21, 28, R("gilded_brass", 7))

    # 6) Circular Brass Pressure Gauge mounted on right crown/column shoulder (cx=24, cy=11)
    draw_pressure_dial(cv, 24, 11, size=7, needle_dx=1, needle_dy=-1)

    return cv.im


# ==============================================================================
# 2. sp-ogv2-in-voltaic-coil-rack.png (32x48, 2x3 wall)
# ==============================================================================
def build_voltaic_coil_rack() -> Image.Image:
    """Twin copper-wound Tesla/voltaic coils on an ebony & brass insulator frame
    with crackling cyan-white electric arc between brass spheres.
    """
    cv = Canvas(32, 48)

    # 1) Grounded base shadow (x=3..29, y=44..46)
    draw_contact_shadow_rect(cv, 3, 44, 29, 46)

    # 2) Ebony & Brass Rear Wall Insulator Frame (x=3..28, y=14..32)
    # Kept open behind the top discharge spheres (y<14) so the cyan arc pops dramatically!
    cv.stroke_rect(3, 14, 26, 19, R("kuro", 0))
    # 3/4 Top rail bevel of ebony wall rack (y=14..15)
    cv.hline(4, 27, 14, R("kuro", 4))
    cv.hline(4, 27, 15, R("gilded_brass", 10))
    # Left, center, and right ebony stiles trimmed with brass fillets
    for sx in (3, 4, 15, 16, 27, 28):
        for y in range(15, 32):
            tone = R("kuro", 3 if sx in (4, 15) else 1)
            cv.set(sx, y, tone)
    # Recessed dark slate insulator backing inside twin bays (x=5..14 and x=17..26, y=16..31)
    for y in range(16, 32):
        for x in list(range(5, 15)) + list(range(17, 27)):
            cv.set(x, y, R("welsh_blue_slate", 1 if y > 17 else 0))
    # Brass corner bosses on rear frame
    for bx, by in ((4, 15), (27, 15)):
        cv.set(bx, by, R("gilded_brass", 13))

    # 3) Heavy Ebony & Brass Base Insulator Cabinet (x=2..29, y=31..45)
    cv.stroke_rect(2, 31, 28, 14, R("kuro", 0))
    # 3a) 6px Deep 3/4 Top Insulator Deck (y=31..36) in polished slate & ebony
    for y in range(31, 37):
        for x in range(3, 29):
            if y == 31:
                cv.set(x, y, R("welsh_blue_slate", 6))
            elif x in (3, 28):
                cv.set(x, y, R("gilded_brass", 9 if x == 3 else 6))
            else:
                # Subtle cyan arc radiosity cast onto the 3/4 polished slate deck!
                dist_c = abs(x - 15.5)
                if dist_c < 6.0 and y in (32, 33):
                    cv.set(x, y, R("welsh_blue_slate", 5))
                else:
                    cv.set(x, y, R("welsh_blue_slate", 4 if (x + y) % 4 != 0 else 3))

    # Central brass knife-switch & crimson handle on top deck (x=14..17, y=33..36)
    cv.set(15, 33, R("gilded_brass", 12))
    cv.set(16, 33, R("gilded_brass", 10))
    cv.set(15, 34, R("gilded_brass", 11))
    cv.set(16, 34, R("gilded_brass", 9))
    cv.hline(14, 17, 35, R("crimson_enamel", 9))

    # Crisp 1px front brass molding (y=37) + 1px overhang shadow (y=38)
    for x in range(3, 29):
        cv.set(x, 37, R("gilded_brass", 11 if x < 17 else 8))
        cv.set(x, 38, R("kuro", 0))

    # 3b) Front Switchgear Panel Face (y=39..44)
    for y in range(39, 44):
        for x in range(3, 29):
            if x in (3, 15, 16, 28):
                cv.set(x, y, R("kuro", 2))
            else:
                cv.set(x, y, R("welsh_blue_slate", 2 if y < 43 else 1))
    # Left front bay: recessed analog voltmeter dial (x=6..10, y=39..43)
    draw_pressure_dial(cv, 8, 41, size=5, needle_dx=1, needle_dy=-1)
    # Right front bay: glowing cyan pilot lamp, brass toggle switches & copper bus plate
    cv.set(19, 40, R("white", 6))
    cv.set(20, 40, R("aether_cyan", 11))
    cv.set(19, 41, R("aether_cyan", 10))
    cv.set(20, 41, R("aether_cyan", 8))
    for tx in (23, 25):
        cv.set(tx, 40, R("gilded_brass", 12))
        cv.set(tx, 41, R("gilded_brass", 8))
        cv.set(tx, 42, R("burnished_copper", 8))
    # Brass claw/insulator corner feet (y=44..45)
    for fx0 in (2, 26):
        cv.hline(fx0, fx0 + 3, 44, R("gilded_brass", 9 if fx0 == 2 else 7))
        cv.hline(fx0, fx0 + 3, 45, R("gilded_brass", 3))

    # 4) Twin Copper-Wound Tesla / Voltaic Coils (Left cx=9.5 -> x=6..13; Right cx=21.5 -> x=18..25)
    for x0, cx_coil, is_left in ((6, 9.5, True), (18, 21.5, False)):
        # Contact shadow on ebony top deck
        cv.hline(x0, x0 + 7, 34, R("kuro", 0))
        # Lower porcelain/brass mounting base ring (y=32..33)
        for x in range(x0, x0 + 8):
            t = (x - x0) / 7.0
            b_idx = 11 if t < 0.35 else (8 if t < 0.7 else 4)
            cv.set(x, 33, R("gilded_brass", b_idx))
            cv.set(x, 32, R("coolwhite", 5 if t < 0.45 else 3))

        # Tightly wound copper secondary solenoid barrel (y=17..31)
        for y in range(17, 32):
            rib = (y % 2 == 0)
            for x in range(x0, x0 + 8):
                t = (x - x0) / 7.0
                if x == x0:
                    c_idx = 3
                elif x == x0 + 7:
                    c_idx = 1
                elif 0.14 <= t <= 0.36:
                    c_idx = 11 if rib else 9
                elif t < 0.62:
                    c_idx = 9 if rib else 7
                elif t < 0.82:
                    c_idx = 6 if rib else 5
                else:
                    c_idx = 4
                # Subtle inner cyan arc glow reflection along inner side of upper coil windings!
                inner_edge = (x == x0 + 6 and is_left) or (x == x0 + 1 and not is_left)
                if inner_edge and y <= 21 and rib:
                    cv.set(x, y, R("aether_cyan", 9))
                else:
                    cv.set(x, y, R("burnished_copper", c_idx))

        # 3/4 Elliptical brass top cap of coil winding (y=15..16)
        for x in range(x0 + 1, x0 + 7):
            t = (x - (x0 + 1)) / 5.0
            cv.set(x, 16, R("gilded_brass", 12 if t < 0.4 else (9 if t < 0.75 else 5)))
            cv.set(x, 15, R("gilded_brass", 10 if t < 0.5 else 7))

        # Ribbed ceramic/glass high-voltage standoff neck (x0+2..x0+5, y=11..14)
        for y in range(11, 15):
            rib = (y % 2 == 1)
            cv.set(x0 + 2, y, R("aether_cyan", 10 if rib else 6))
            cv.set(x0 + 3, y, R("white", 6 if rib else 4))
            cv.set(x0 + 4, y, R("aether_cyan", 8 if rib else 5))
            cv.set(x0 + 5, y, R("glass", 3))

        # Gleaming 3D Brass Discharge Sphere at top (cx=cx_coil, cy=7.5, r=3.8 -> y=4..11)
        for y in range(4, 12):
            for x in range(x0, x0 + 8):
                dx = (x + 0.5) - cx_coil
                dy = (y + 0.5) - 7.5
                r = math.hypot(dx, dy)
                if r > 3.75:
                    continue
                nx, ny = dx / 3.75, dy / 3.75
                lit = -0.6 * nx - 0.7 * ny
                # Inner discharge face catches intense cyan-white arc radiosity!
                facing_arc = (nx > 0.35) if is_left else (nx < -0.35)
                if r >= 3.05 and not facing_arc:
                    cv.set(x, y, R("gilded_brass", 5 if lit > 0 else 2))
                elif facing_arc and abs(ny) < 0.55:
                    cv.set(x, y, R("aether_cyan", 11 if abs(ny) < 0.28 else 9))
                elif lit > 0.45:
                    cv.set(x, y, R("gilded_brass", 13))
                elif lit > 0.12:
                    cv.set(x, y, R("gilded_brass", 11))
                elif lit > -0.25:
                    cv.set(x, y, R("gilded_brass", 8))
                else:
                    cv.set(x, y, R("gilded_brass", 5))

    # 5) Crackling Cyan-White Electric Arc Bridging Between the Twin Brass Spheres (x=12..19, y=3..11)
    # Continuous luminous ionized plasma field (zero internal dark eye-holes, 100% opaque alpha 255!)
    corona_pts = [
        (13, 5, "voltaic_violet", 9), (14, 4, "aether_cyan", 8), (15, 3, "voltaic_violet", 10),
        (16, 4, "aether_cyan", 8), (17, 5, "voltaic_violet", 9), (18, 5, "aether_cyan", 7),
        (13, 8, "aether_cyan", 8), (14, 9, "voltaic_violet", 9), (15, 9, "aether_cyan", 8),
        (16, 10, "voltaic_violet", 9), (17, 9, "aether_cyan", 8), (18, 8, "voltaic_violet", 9),
        (14, 7, "aether_cyan", 10), (16, 7, "aether_cyan", 10), (17, 7, "aether_cyan", 10),
        (14, 8, "aether_cyan", 9), (15, 8, "aether_cyan", 10), (16, 6, "aether_cyan", 10),
    ]
    for ax, ay, ramp, idx in corona_pts:
        cv.set(ax, ay, R(ramp, idx))

    # Jagged high-voltage secondary forks above & below main plasma bolt
    branch_pts = [
        (13, 6, "aether_cyan", 11), (14, 5, "aether_cyan", 11), (15, 4, "aether_cyan", 11),
        (16, 5, "aether_cyan", 11), (17, 6, "aether_cyan", 11), (18, 6, "aether_cyan", 10),
        (15, 10, "aether_cyan", 11), (16, 9, "aether_cyan", 11), (18, 9, "aether_cyan", 10),
    ]
    for ax, ay, ramp, idx in branch_pts:
        cv.set(ax, ay, R(ramp, idx))

    # Blazing white-hot jagged main arc bolt from (12, 7) to (19, 7)
    core_arc = [
        (12, 7), (13, 7), (14, 6), (15, 6), (15, 7), (16, 8), (17, 8), (18, 7), (19, 7),
    ]
    for ax, ay in core_arc:
        cv.set(ax, ay, R("white", 6))

    return cv.im


# ==============================================================================
# 3. sp-ogv2-in-alchemical-glass-distiller.png (48x32, 3x2 floor)
# ==============================================================================
def build_alchemical_glass_distiller() -> Image.Image:
    """Mahogany lab bench holding blown-glass alembics, spiral condenser coils,
    glowing emerald & cyan flasks over a warm brass spirit burner.
    """
    cv = Canvas(48, 32)

    # 1) Grounded contact shadow (x=3..45, y=28..30)
    draw_contact_shadow_rect(cv, 3, 28, 45, 30)

    # 2) Wide Victorian Mahogany Lab Bench (x=2..45, y=14..29)
    # 2a) Recessed back legs (x=6..7, 40..41, y=24..28) & lower reagent shelf (y=25..27)
    for lx in (6, 40):
        for ly in range(24, 28):
            cv.set(lx, ly, R("darkwood", 1))
            cv.set(lx + 1, ly, R("darkwood", 2))
    cv.hline(5, 42, 25, R("walnut_burl", 5))
    cv.hline(5, 42, 26, R("walnut_burl", 6))
    cv.hline(5, 42, 27, R("darkwood", 0))
    # Small stoppered reagent bottles & copper kettle stored on lower shelf
    for bx, col_r in ((11, "stained_ruby"), (14, "stained_topaz"), (33, "cobalt_enamel")):
        cv.set(bx, 24, R("parchment_linen", 10))
        cv.set(bx, 25, R(col_r, 9))
        cv.set(bx + 1, 25, R(col_r, 6))
    for kx in range(20, 26):
        cv.set(kx, 25, R("parchment_linen", 12))

    # 2b) 3/4 Mahogany Tabletop (x=2..45, y=14..20 -> 7px deep flat 3/4 top!)
    cv.stroke_rect(2, 14, 44, 11, R("darkwood", 0))
    draw_wood_top(cv, 3, 15, 44, 20, ramp="walnut_burl", base_idx=7, seed=19)

    # Heat-resistant Welsh slate chemical work-mat inlaid in center of tabletop (x=7..40, y=16..19)
    for y in range(16, 20):
        for x in range(7, 41):
            # Local warm amber glow under burner (x=9..16) & emerald/cyan glow under flasks (x=22..38)
            if 9 <= x <= 16 and y in (17, 18):
                cv.set(x, y, R("warm_gas_stone", 5 if abs(x - 12.5) > 2 else 7))
            elif 31 <= x <= 38 and y in (17, 18):
                cv.set(x, y, R("gas_wash_emerald", 4 if abs(x - 34.5) > 2 else 6))
            elif 21 <= x <= 28 and y == 18:
                cv.set(x, y, R("thames_emerald", 4))
            else:
                cv.set(x, y, R("welsh_blue_slate", 4 if y == 16 else 3))

    # Crisp 1px front bevel lip (y=21) with brass corner plates
    for x in range(3, 45):
        if x in (3, 4, 43, 44):
            cv.set(x, 21, R("gilded_brass", 11 if x < 24 else 8))
        else:
            cv.set(x, 21, R("teak_varnish", 8))

    # 3px Front Mahogany Drawer Apron (y=22..24) with twin drawers & brass pulls
    for x in range(3, 45):
        cv.set(x, 22, R("walnut_burl", 5 if x < 24 else 4))
        cv.set(x, 23, R("walnut_burl", 4 if x not in (23, 24) else 2))
        cv.set(x, 24, R("darkwood", 0))
    for px in (13, 14, 33, 34):
        cv.set(px, 23, R("gilded_brass", 11 if px < 24 else 9))

    # Foreground Turned Mahogany Legs (x=3..4 and x=43..44, y=24..29) with brass feet
    for lx in (3, 43):
        for ly in range(24, 29):
            cv.set(lx, ly, R("gilded_brass", 10) if ly == 28 else R("walnut_burl", 6))
            cv.set(lx + 1, ly, R("gilded_brass", 6) if ly == 28 else R("darkwood", 1))
        cv.set(lx, 29, R("darkwood", 0))
        cv.set(lx + 1, 29, R("boiler_soot", 0))

    # 3) Alchemical Apparatus Train on the 3/4 Bench (y=1..18)
    # 3a) Left: Warm Brass Spirit Burner, Wrought-Iron Tripod & Boiling Cyan Alembic (x=7..17)
    # Brass spirit lamp reservoir sitting on slate mat (x=10..15, y=16..18)
    cv.hline(10, 15, 18, R("gilded_brass", 6))
    cv.hline(10, 15, 17, R("gilded_brass", 10))
    cv.set(11, 17, R("gilded_brass", 12))
    cv.set(12, 16, R("gilded_brass", 11))
    cv.set(13, 16, R("gilded_brass", 8))
    # Bright flickering spirit flame (x=11..14, y=13..15)
    cv.set(12, 15, R("white", 6))
    cv.set(13, 15, R("gaslight_amber", 13))
    cv.set(11, 14, R("furnace_ember", 9))
    cv.set(12, 14, R("gaslight_amber", 13))
    cv.set(13, 14, R("gaslight_amber", 11))
    cv.set(14, 14, R("furnace_ember", 8))
    cv.set(12, 13, R("furnace_ember", 10))
    cv.set(13, 13, R("gaslight_amber", 12))
    # Iron heating ring & tripod legs supporting the alembic (x=8..17, y=12..18)
    for ly in range(13, 19):
        cv.set(8, ly, R("gunmetal_blue", 4))
        cv.set(17, ly, R("gunmetal_blue", 2))
    cv.hline(8, 17, 12, R("gunmetal_blue", 6))

    # Blown-Glass Spherical Boiling Alembic (cx=12.5, cy=8.5, r=4.0 -> x=8..16, y=5..12)
    for y in range(5, 13):
        for x in range(8, 17):
            dx = (x + 0.5) - 12.5
            dy = (y + 0.5) - 8.5
            r = math.hypot(dx, dy)
            if r > 4.1:
                continue
            if r >= 3.15:
                # Crisp blown-glass rim
                cv.set(x, y, R("glass", 6 if (dx + dy) < 0 else 3))
            elif y >= 8:
                # Glowing bubbling Aether-Cyan liquid inside lower hemisphere
                if y == 8:
                    # 3/4 bright elliptical meniscus surface!
                    cv.set(x, y, R("aether_cyan", 11 if dx < 1 else 9))
                else:
                    c_idx = 10 if (dx < 0 and y < 11) else (8 if dx < 1.5 else 6)
                    cv.set(x, y, R("aether_cyan", c_idx))
            else:
                # Vapor-filled upper glass dome
                cv.set(x, y, R("glass", 4 if dx < 0 else 2))
    # Tiny rising vapor bubbles & curved white glass highlight on alembic
    cv.set(10, 7, R("white", 6))
    cv.set(10, 6, R("white", 6))
    cv.set(11, 10, R("white", 6))
    cv.set(13, 9, R("aether_cyan", 11))

    # Alembic brass collar & arching glass swan-neck vapor delivery tube (x=11..24, y=1..5)
    cv.hline(11, 14, 4, R("gilded_brass", 11))
    swan_pts = [
        (12, 3), (12, 2), (13, 2), (14, 1), (15, 1), (16, 1), (17, 1),
        (18, 2), (19, 2), (20, 3), (21, 3), (22, 4), (23, 4),
    ]
    for sx, sy in swan_pts:
        cv.set(sx, sy, R("aether_cyan", 10 if sx < 18 else 9))
        cv.set(sx, sy + 1, R("glass", 4))
    cv.set(15, 1, R("white", 6))

    # 3b) Center: Brass Retort Stand & Vertical Glass Spiral Graham Condenser (x=21..29, y=3..18)
    # Brass stand base & rod behind/beside condenser (x=20..22, y=4..18)
    cv.hline(19, 23, 18, R("gilded_brass", 8))
    cv.vline(20, 4, 18, R("gilded_brass", 10))
    cv.hline(20, 22, 8, R("gilded_brass", 9))
    cv.hline(20, 22, 13, R("gilded_brass", 8))

    # Outer cylindrical glass cooling jacket (x=22..28, y=4..15) with brass top/bottom end-caps
    cv.hline(23, 27, 4, R("gilded_brass", 11))
    cv.hline(23, 27, 15, R("gilded_brass", 9))
    for y in range(5, 15):
        cv.set(22, y, R("glass", 5))
        cv.set(28, y, R("glass", 3))
        for x in range(23, 28):
            cv.set(x, y, R("glass", 2))

    # Crisp Spiral Condenser Coil inside jacket (transitioning from cyan vapor at top to emerald condensate!)
    coil_pixels = [
        (24, 5, "aether_cyan", 11), (25, 5, "aether_cyan", 10),
        (26, 6, "aether_cyan", 10), (25, 7, "aether_cyan", 11), (24, 7, "aether_cyan", 9),
        (23, 8, "glazed_teal", 12), (24, 9, "glazed_teal", 12), (25, 9, "glazed_teal", 11),
        (26, 10, "alchem_emerald", 11), (25, 11, "alchem_emerald", 11), (24, 11, "alchem_emerald", 9),
        (23, 12, "alchem_emerald", 11), (24, 13, "alchem_emerald", 11), (25, 13, "alchem_emerald", 10),
        (26, 14, "alchem_emerald", 10),
    ]
    for cx_p, cy_p, r_name, r_idx in coil_pixels:
        cv.set(cx_p, cy_p, R(r_name, r_idx))
    # Specular sheen down left glass wall of condenser jacket
    cv.vline(23, 5, 7, R("white", 6))

    # Curved glass/copper distillate delivery gooseneck from condenser outlet into receiving flask side-arm!
    cv.set(27, 14, R("gilded_brass", 10))
    cv.set(28, 13, R("alchem_emerald", 10))
    cv.set(29, 12, R("alchem_emerald", 11))
    cv.set(30, 12, R("alchem_emerald", 10))
    cv.set(31, 12, R("alchem_emerald", 10))
    cv.set(32, 12, R("gilded_brass", 11))
    cv.hline(28, 31, 13, R("glass", 4))

    # 3c) Right: Glowing Emerald Erlenmeyer Receiving Flask (x=31..39, y=8..18)
    # Cork stopper & narrow glass neck (x=34..36, y=8..11)
    cv.hline(34, 36, 8, R("oiled_leather", 9))
    cv.set(34, 9, R("glass", 6))
    cv.set(35, 9, R("alchem_emerald", 10))
    cv.set(36, 9, R("glass", 3))
    cv.set(34, 10, R("glass", 6))
    cv.set(35, 10, R("glass", 2))
    cv.set(36, 10, R("glass", 3))
    # Falling emerald droplet inside flask!
    cv.set(35, 12, R("alchem_emerald", 11))

    # Conical Erlenmeyer body widening from y=11..18
    flask_spans = [
        (11, 33, 37),
        (12, 33, 37),
        (13, 32, 38),
        (14, 32, 38),
        (15, 31, 39),
        (16, 31, 39),
        (17, 31, 39),
        (18, 32, 38),
    ]
    for fy, x_lo, x_hi in flask_spans:
        for fx in range(x_lo, x_hi + 1):
            if fx == x_lo:
                cv.set(fx, fy, R("glass", 6 if fy < 16 else 5))
            elif fx == x_hi:
                cv.set(fx, fy, R("glass", 3))
            elif fy <= 13:
                cv.set(fx, fy, R("glass", 2))
            elif fy == 14:
                # Bright 3/4 elliptical emerald meniscus!
                cv.set(fx, fy, R("alchem_emerald", 11 if fx <= 35 else 9))
            else:
                e_idx = 10 if (fx <= 34 and fy <= 16) else (8 if fx <= 36 else 5)
                cv.set(fx, fy, R("alchem_emerald", e_idx))
    cv.set(32, 15, R("white", 6))
    cv.set(33, 16, R("white", 6))

    # 3d) Far-Right Mini Mahogany Test-Tube Rack with Glowing Amber & Violet Vials (x=40..44, y=12..18)
    cv.hline(40, 44, 15, R("teak_varnish", 8))
    cv.hline(40, 44, 18, R("darkwood", 1))
    cv.vline(40, 15, 18, R("teak_varnish", 6))
    cv.vline(44, 15, 18, R("darkwood", 2))
    # Two glowing test tubes (x=41 amber, x=43 violet)
    for ty, c1, c2 in ((12, "white", 6), (13, "gaslight_amber", 12), (14, "gaslight_amber", 11), (16, "gaslight_amber", 10), (17, "gaslight_amber", 8)):
        cv.set(41, ty, R(c1, c2))
    for ty, c1, c2 in ((12, "white", 6), (13, "voltaic_violet", 10), (14, "voltaic_violet", 9), (16, "voltaic_violet", 9), (17, "voltaic_violet", 7)):
        cv.set(43, ty, R(c1, c2))

    return cv.im


# ==============================================================================
# 4. sp-ogv2-in-battery-jar-bank.png (32x32, 2x2 floor)
# ==============================================================================
def build_battery_jar_bank() -> Image.Image:
    """Oak crate rack holding 6 glass Leyden/voltaic battery jars filled with
    glowing amber-cyan electrolyte wired together with copper busbars.
    """
    cv = Canvas(32, 32)

    # 1) Grounded contact shadow (x=3..29, y=28..30)
    draw_contact_shadow_rect(cv, 3, 28, 29, 30)

    # 2) Heavy Partitioned Oak Crate Rack (x=2..29, y=7..28)
    cv.stroke_rect(2, 7, 28, 22, R("darkwood", 1))
    # Back oak crate rim (y=7) + left/right 3/4 side rim tops (x=2..3 and x=28..29, y=7..20)
    cv.hline(3, 28, 7, R("cedar", 5))
    for y in range(8, 21):
        cv.set(2, y, R("darkwood", 1))
        cv.set(3, y, R("cedar", 5 if y < 15 else 4))
        cv.set(28, y, R("cedar", 4 if y < 15 else 3))
        cv.set(29, y, R("darkwood", 0))

    # Dark interior crate cavity before placing the 6 glass battery jars
    cv.fill_rect(4, 8, 24, 13, R("darkwood", 0))

    # Helper to draw one 7px-wide cylindrical glass Leyden/voltaic jar with distinct rounded bottle shoulders
    def draw_voltaic_jar(jx0: int, jy0: int, h: int, front_row: bool) -> None:
        # 1) 3/4 Elliptical dark slate/pitch insulator cap (jy0..jy0+1)
        for dx in range(1, 6):
            cv.set(jx0 + dx, jy0, R("gunmetal_blue", 7 if dx < 4 else 5))
            cv.set(jx0 + dx, jy0 + 1, R("gunmetal_blue", 4 if dx < 4 else 2))

        # 2) Glass jar cylinder filled with glowing cyan upper electrolyte & warm amber copper-foil anode base!
        for dy in range(2, h):
            y = jy0 + dy
            frac = (dy - 2) / max(1, h - 3)
            for dx in range(0, 7):
                x = jx0 + dx
                if dx == 0:
                    cv.set(x, y, R("glass", 5 if front_row else 4))
                elif dx == 6:
                    cv.set(x, y, R("glass", 2))
                elif dy == 2:
                    # Bright glowing cyan meniscus rim just below lid
                    cv.set(x, y, R("aether_cyan", 11 if dx <= 3 else 9))
                elif frac < 0.52:
                    # Upper luminous Aether-Cyan electrolyte + central copper electrode rod (dx==3)
                    if dx == 3:
                        cv.set(x, y, R("burnished_copper", 9))
                    elif dx == 1:
                        cv.set(x, y, R("white", 6) if dy == 3 else R("aether_cyan", 11))
                    else:
                        cv.set(x, y, R("aether_cyan", 10 if dx == 2 else (8 if dx == 4 else 6)))
                else:
                    # Lower glowing Golden-Amber Leyden foil / electrolyte zone!
                    if dx == 1:
                        cv.set(x, y, R("gaslight_amber", 13))
                    elif dx in (2, 3):
                        cv.set(x, y, R("gaslight_amber", 11 if front_row else 10))
                    elif dx == 4:
                        cv.set(x, y, R("gaslight_amber", 9))
                    else:
                        cv.set(x, y, R("stained_topaz", 7))

        # 3) Brass center electrode binding post protruding above lid (jx0+3, jy0-1..jy0)
        cv.set(jx0 + 3, jy0 - 1, R("gilded_brass", 13))
        cv.set(jx0 + 3, jy0, R("gilded_brass", 10))

    # 3) Back Row of 3 Glass Leyden/Voltaic Jars (Cols at x=4, 12, 20; y=4..12 -> 5 rows of glowing glass clearly visible!)
    col_xs = (4, 12, 20)
    for cx0 in col_xs:
        draw_voltaic_jar(cx0, 4, 9, front_row=False)

    # Interior oak egg-crate cross-divider between back & front rows (y=11) and vertical column dividers (x=11, 19)
    cv.hline(4, 27, 11, R("teak_varnish", 7))
    for dx_div in (11, 19):
        cv.vline(dx_div, 7, 20, R("teak_varnish", 5))

    # 4) Front Row of 3 Glass Leyden/Voltaic Jars (Cols at x=4, 12, 20; y=13..24)
    for cx0 in col_xs:
        draw_voltaic_jar(cx0, 13, 12, front_row=True)

    # Crisp 1px vertical column oak dividers separating the 3 columns of jars (x=11, 19)
    for dx_div in (11, 19):
        cv.vline(dx_div, 7, 20, R("teak_varnish", 6))

    # 5) Slatted Front Oak Crate Wall (y=20..28) — showing glowing amber jar bases through slatted window gap (y=23..24)!
    cv.hline(3, 28, 20, R("cedar", 6))
    for x in range(3, 29):
        cv.set(x, 21, R("teak_varnish", 7 if x < 18 else 6))
        cv.set(x, 22, R("darkwood", 2))
    for px in (2, 3, 11, 19, 28, 29):
        for py in (23, 24):
            cv.set(px, py, R("darkwood", 1 if px in (2, 29) else 3))
            if px in (3, 11, 19, 28):
                cv.set(px, py, R("teak_varnish", 5))
    cv.hline(3, 28, 25, R("cedar", 5))
    for y in range(26, 28):
        for x in range(3, 29):
            cv.set(x, y, R("teak_varnish", 6 if (x < 18 and y == 26) else 5))
    cv.hline(2, 29, 28, R("darkwood", 0))

    # Riveted Brass Corner Straps on Oak Crate
    for bx0 in (2, 27):
        for by in (7, 8, 20, 21, 26, 27):
            cv.set(bx0, by, R("gilded_brass", 7 if bx0 == 2 else 4))
            cv.set(bx0 + 1, by, R("gilded_brass", 11 if bx0 == 2 else 8))
    cv.hline(14, 17, 26, R("gilded_brass", 11))
    cv.set(15, 26, R("crimson_enamel", 8))

    # 6) Series-Parallel Burnished-Copper Busbars Wiring All 6 Jars Together!
    # Back row horizontal copper busbar connecting (7, 3) -> (15, 3) -> (23, 3)
    cv.hline(7, 24, 3, R("burnished_copper", 11))
    # Right-side series jumper bridge connecting back-right jar (24, 3) forward to front-right jar (24, 12)
    cv.vline(24, 3, 12, R("burnished_copper", 10))
    # Front row horizontal copper busbar connecting (5, 12) -> (7, 12) -> (15, 12) -> (24, 12)
    cv.hline(5, 24, 12, R("burnished_copper", 11))
    # Gleaming brass binding nuts at all 6 jar terminal posts!
    for tx, ty in ((7, 3), (15, 3), (23, 3), (7, 12), (15, 12), (23, 12)):
        cv.set(tx, ty, R("gilded_brass", 13))
        cv.set(tx, ty - 1, R("gilded_brass", 11))
    # Main positive/negative output binding posts on left crate rim (x=3..5, y=9..12) with tiny cyan spark!
    cv.set(4, 9, R("crimson_enamel", 9))
    cv.set(4, 12, R("cobalt_enamel", 9))
    cv.set(5, 10, R("white", 6))
    cv.set(5, 11, R("aether_cyan", 11))

    return cv.im


# ==============================================================================
# 5. sp-ogv2-in-brass-orrery-globe.png (32x32, 2x2 floor)
# ==============================================================================
def build_brass_orrery_globe() -> Image.Image:
    """Ornate Victorian astronomical brass orrery & celestial armillary sphere
    on turned walnut pedestal with miniature golden sun & orbiting planets.
    """
    cv = Canvas(32, 32)
    cx, cy = 15.5, 11.5

    # 1) Grounded elliptical contact shadow (cx=16.0, cy=28.5, rx=10.5, ry=2.3)
    for y in range(26, 31):
        for x in range(4, 28):
            if math.hypot((x + 0.5 - 16.0) / 10.5, (y + 0.5 - 28.5) / 2.3) <= 1.0:
                cv.set(x, y, R("boiler_soot", 1))

    # 2) Turned Walnut Pedestal & 3/4 Stepped Plinth with Brass Compass Inlay (y=19..29)
    # 3/4 Elliptical Walnut Base Plinth (cx=15.5, cy=26.8, rx=9.5, ry=2.6)
    for y in range(24, 30):
        for x in range(6, 26):
            dx = (x + 0.5 - 15.5) / 9.5
            dy = (y + 0.5 - 26.8) / 2.6
            d = math.hypot(dx, dy)
            if d > 1.02:
                continue
            if y >= 28 or d >= 0.88:
                cv.set(x, y, R("darkwood", 0 if y >= 28 else 2))
            elif 0.62 <= d < 0.78 and y <= 27:
                # Inlaid gilded-brass azimuth degree ring on top of walnut base!
                cv.set(x, y, R("gilded_brass", 11 if dx < 0 else 8))
            else:
                cv.set(x, y, R("walnut_burl", 7 if (dx < 0 and y <= 26) else 5))

    # Three carved brass-tipped claw feet on plinth (left x=5..6, front-center x=15..16, right x=25..26)
    for fx, fy in ((5, 27), (6, 28), (15, 29), (16, 29), (25, 27), (24, 28)):
        cv.set(fx, fy, R("gilded_brass", 10 if fx < 16 else 7))

    # Turned Walnut Baluster Column & Clockwork Gear Collar (x=13..18, y=20..26)
    for y in range(20, 26):
        ring = (y in (21, 24))
        w_half = 3 if y in (21, 25) else 2
        for x in range(16 - w_half, 16 + w_half):
            t = (x - (16 - w_half)) / max(1, 2 * w_half - 1)
            if ring:
                cv.set(x, y, R("gilded_brass", 12 if t < 0.4 else (8 if t < 0.75 else 4)))
            else:
                cv.set(x, y, R("walnut_burl", 8 if t < 0.35 else (6 if t < 0.7 else 3)))

    # 3) Rear Arcs of the Celestial Armillary Sphere & Ecliptic Zodiac Ring (drawn behind sun/planets)
    # 3a) Outer vertical meridian brass ring (r = 9.8)
    for y in range(1, 22):
        for x in range(4, 28):
            dx = (x + 0.5) - cx
            dy = (y + 0.5) - cy
            r = math.hypot(dx, dy)
            if 8.8 <= r <= 10.2:
                lit = -0.6 * (dx / 10.0) - 0.7 * (dy / 10.0)
                idx = 11 if lit > 0.3 else (8 if lit > -0.15 else 5)
                if r >= 9.75 or r <= 9.0:
                    idx = max(2, idx - 3)
                cv.set(x, y, R("gilded_brass", idx))

    # 3b) Rear half (y <= cy) of the 3/4 Horizontal Ecliptic Zodiac Band (rx=11.8, ry=4.4, cy_e=12.0)
    for y in range(7, 13):
        for x in range(3, 29):
            d_e = math.hypot((x + 0.5 - cx) / 11.8, (y + 0.5 - 12.0) / 4.4)
            if 0.84 <= d_e <= 1.03:
                cv.set(x, y, R("antique_bronze", 8 if x < 16 else 6))

    # 3c) Tilted Diagonal Colure Ring (rear rising left-to-right arc)
    for deg in range(0, 360, 4):
        rad_a = math.radians(deg)
        # Tilted ellipse rotated -32 deg
        u = 9.2 * math.cos(rad_a)
        v = 3.6 * math.sin(rad_a)
        rx_p = u * math.cos(-0.55) - v * math.sin(-0.55)
        ry_p = u * math.sin(-0.55) + v * math.cos(-0.55)
        if math.sin(rad_a) < 0:  # back half
            cv.set(int(cx + rx_p), int(cy + ry_p), R("antique_bronze", 7))

    # 4) Central Brass Spindle, Clockwork Spur Gears & Radial Planet Crank Arms
    cv.vline(15, 3, 20, R("gilded_brass", 9))
    cv.vline(16, 3, 20, R("gilded_brass", 5))
    # Meshing horizontal brass gear stack under the sun (x=13..18, y=15..16)
    cv.hline(13, 18, 15, R("gilded_brass", 11))
    cv.hline(14, 17, 16, R("gilded_brass", 7))
    # Delicate brass radial planet support arms
    cv.line(15, 13, 10, 14, R("gilded_brass", 8))   # to ringed Saturn
    cv.line(16, 13, 21, 13, R("gilded_brass", 9))   # to Earth
    cv.line(15, 11, 11, 9, R("gilded_brass", 9))    # to crimson Mars
    cv.line(16, 10, 20, 7, R("gilded_brass", 8))    # to sapphire Neptune

    # 5) Miniature Radiant Golden Sun at Center (cx=15.5, cy=10.5, crisp 4x4 golden orb)
    for y in range(9, 13):
        for x in range(14, 18):
            if (x in (14, 17)) and (y in (9, 12)):
                cv.set(x, y, R("gilded_brass", 12))
            elif x <= 15 and y <= 10:
                cv.set(x, y, R("white", 6))
            else:
                cv.set(x, y, R("gaslight_amber", 13 if (x + y) <= 26 else 11))

    # 6) Orbiting Planets Inside & Across the Armillary Sphere
    # 6a) Crimson-copper Mars (upper-left: x=10..11, y=8..9)
    cv.set(10, 8, R("burnished_copper", 11))
    cv.set(11, 8, R("burnished_copper", 8))
    cv.set(10, 9, R("burnished_copper", 8))
    cv.set(11, 9, R("crimson_enamel", 5))

    # 6b) Deep Sapphire outer planet (upper-right: x=19..20, y=6..7)
    cv.set(19, 6, R("cobalt_enamel", 11))
    cv.set(20, 6, R("cobalt_enamel", 8))
    cv.set(19, 7, R("cobalt_enamel", 8))
    cv.set(20, 7, R("cobalt_enamel", 5))

    # 6c) Luminous Cyan-Emerald Tellurian Earth + Silver Moon (right: x=20..22, y=11..13)
    for dy in range(3):
        for dx in range(3):
            if dx in (0, 2) and dy in (0, 2):
                continue
            cv.set(20 + dx, 11 + dy, R("aether_cyan", 10 if (dx + dy) <= 2 else 7))
    cv.set(21, 12, R("alchem_emerald", 9))  # emerald continent
    cv.set(20, 11, R("white", 6))           # polar glint
    cv.set(23, 10, R("white", 6))           # tiny orbiting silver Moon!

    # 6d) Ringed Golden-Topaz Saturn (lower-left: x=8..11, y=13..15)
    cv.set(9, 13, R("stained_topaz", 13))
    cv.set(10, 13, R("stained_topaz", 10))
    cv.set(9, 14, R("stained_topaz", 10))
    cv.set(10, 14, R("stained_topaz", 7))
    # Crisp diagonal golden ring around Saturn
    cv.set(8, 15, R("gilded_brass", 13))
    cv.set(9, 14, R("gilded_brass", 13))
    cv.set(11, 13, R("gilded_brass", 12))

    # 7) Foreground Arc of 3/4 Horizontal Ecliptic Zodiac Brass Band & Tilted Ring (drawn IN FRONT!)
    for deg in range(0, 181, 4):
        rad_a = math.radians(deg)
        u = 9.2 * math.cos(rad_a)
        v = 3.6 * math.sin(rad_a)
        rx_p = u * math.cos(-0.55) - v * math.sin(-0.55)
        ry_p = u * math.sin(-0.55) + v * math.cos(-0.55)
        cv.set(int(cx + rx_p), int(cy + ry_p), R("gilded_brass", 11 if rx_p < 0 else 8))

    for y in range(12, 18):
        for x in range(3, 29):
            d_e = math.hypot((x + 0.5 - cx) / 11.8, (y + 0.5 - 12.0) / 4.4)
            if 0.83 <= d_e <= 1.04:
                tick = (x % 3 == 0)
                if d_e >= 0.96:
                    cv.set(x, y, R("gilded_brass", 4))
                else:
                    b_idx = 13 if (x < 14 and not tick) else (11 if x < 19 else 8)
                    if tick:
                        b_idx -= 2
                    cv.set(x, y, R("gilded_brass", b_idx))

    # Top brass finial spire above outer meridian ring (x=15..16, y=0..2)
    cv.set(15, 0, R("gilded_brass", 13))
    cv.set(16, 0, R("gilded_brass", 9))
    cv.set(15, 1, R("gilded_brass", 12))
    cv.set(16, 1, R("gilded_brass", 8))

    return cv.im


# ==============================================================================
# 6. sp-ogv2-in-airship-helm-wheel.png (48x32, 3x2 floor)
# ==============================================================================
def build_airship_helm_wheel() -> Image.Image:
    """Grand airship bridge steering binnacle with spoked mahogany-and-brass
    ship's wheel, twin brass engine-order telegraphs, glowing glass compass housing.
    """
    cv = Canvas(48, 32)

    # 1) Grounded contact shadow (x=3..45, y=28..30)
    draw_contact_shadow_rect(cv, 3, 28, 45, 30)

    # 2) 3/4 Riveted Teak & Brass Bridge Control Dais Platform (x=4..43, y=22..29)
    # 5px deep 3/4 top deck surface (y=22..26) + 1px brass nosing (y=27) + 2px iron riser (y=28..29)
    cv.stroke_rect(4, 22, 40, 8, R("darkwood", 0))
    for y in range(23, 27):
        for x in range(5, 43):
            seam = (x % 6 == 0)
            cv.set(x, y, R("darkwood", 2) if seam else R("teak_varnish", 6 if y <= 24 else 5))
    for x in range(5, 43):
        rivet = (x % 5 == 2)
        cv.set(x, 27, R("gilded_brass", 12 if rivet else (10 if x < 26 else 8)))
        cv.set(x, 28, R("gunmetal_blue", 4 if x < 26 else 3))
        cv.set(x, 29, R("boiler_soot", 0))

    # 3) Central Steering Binnacle Pedestal & Glowing Glass Compass Hood (x=16..31, y=2..26)
    # Contact shadow on dais
    cv.hline(18, 30, 26, R("darkwood", 0))
    # Fluted Mahogany & Brass Binnacle Column (x=19..28, y=11..25)
    for y in range(11, 26):
        for x in range(19, 29):
            t = (x - 19) / 9.0
            if x in (19, 28):
                cv.set(x, y, R("darkwood", 0))
            elif y in (12, 24, 25):
                # Brass collar & base flange
                cv.set(x, y, R("gilded_brass", 11 if t < 0.4 else (8 if t < 0.75 else 5)))
            else:
                flute = (x % 2 == 0)
                w_idx = 7 if t < 0.35 else (5 if t < 0.7 else 3)
                cv.set(x, y, R("walnut_burl", w_idx - (1 if flute else 0)))

    # Domed Polished Brass Binnacle Compass Hood (x=19..28, y=2..11)
    for y in range(2, 12):
        for x in range(19, 29):
            dx = (x + 0.5 - 23.5) / 4.8
            dy = (y + 0.5 - 6.5) / 4.5
            if y <= 6 and (dx * dx + dy * dy) > 1.05:
                continue
            t = (x - 19) / 9.0
            if x in (19, 28) or (y == 2):
                cv.set(x, y, R("gilded_brass", 4 if x < 24 else 2))
            else:
                b_idx = 13 if (t < 0.35 and y <= 5) else (11 if t < 0.48 else (8 if t < 0.75 else 5))
                cv.set(x, y, R("gilded_brass", b_idx))
    # Top binnacle lamp chimney cap (x=23..24, y=1..2)
    cv.set(23, 1, R("gilded_brass", 13))
    cv.set(24, 1, R("gilded_brass", 9))

    # Glowing Glass Compass Viewing Window inside Binnacle Hood (x=21..26, y=5..9)
    cv.stroke_rect(20, 5, 8, 6, R("gilded_brass", 5))
    for gy in range(6, 10):
        for gx in range(21, 27):
            cv.set(gx, gy, R("aether_cyan", 10 if (gx + gy) <= 32 else 8))
    # Floating golden-white compass rose inside the glowing glass window!
    cv.set(23, 7, R("white", 6))
    cv.set(24, 7, R("gaslight_amber", 13))
    cv.set(23, 8, R("gaslight_amber", 12))
    cv.set(24, 8, R("crimson_enamel", 9))  # north cardinal pointer
    cv.set(21, 6, R("white", 6))           # curved glass specular

    # Authentic Port (Red) & Starboard (Green) Kelvin Compensating Spheres on Brass Brackets!
    # Left Port Red Sphere (x=16..18, y=6..8) + bracket arm at x=18, y=9
    cv.set(18, 9, R("gilded_brass", 9))
    for dy in range(3):
        for dx in range(3):
            if dx == 0 and dy in (0, 2):
                continue
            cv.set(16 + dx, 6 + dy, R("crimson_enamel", 10 if (dx + dy) <= 1 else 6))
    cv.set(16, 7, R("white", 6))
    # Right Starboard Emerald Sphere (x=29..31, y=6..8) + bracket arm at x=29, y=9
    cv.set(29, 9, R("gilded_brass", 7))
    for dy in range(3):
        for dx in range(3):
            if dx == 2 and dy in (0, 2):
                continue
            cv.set(29 + dx, 6 + dy, R("alchem_emerald", 10 if (dx + dy) <= 1 else 6))
    cv.set(29, 6, R("white", 6))

    # 4) Spoked Mahogany-and-Brass Ship's Wheel mounted on front of binnacle (cx=23.5, cy=18.0)
    w_cx, w_cy = 23.5, 18.0
    # 8 radial brass-and-mahogany spokes + outer turned grip handles at r=8.2
    for k in range(8):
        ang = math.radians(k * 45.0)
        ca, sa = math.cos(ang), math.sin(ang)
        # Spoke shadow on binnacle
        for step in (2, 3, 4, 5, 6, 7, 8):
            sx = int(round(w_cx + step * ca - 0.5))
            sy = int(round(w_cy + step * sa * 0.92 - 0.5))
            if step <= 5:
                cv.set(sx, sy, R("gilded_brass", 11 if ca <= 0.2 else 8))
            elif step >= 7:
                # Outer turned mahogany hand-grip pins protruding beyond the wheel rim!
                cv.set(sx, sy, R("teak_varnish", 10 if sa < 0 else 7))
                if step == 8:
                    cv.set(sx, sy, R("gilded_brass", 12 if sa <= 0 else 8))

    # Circular Mahogany Wheel Felloe Rim with Inlaid Brass Ring (r = 5.4..6.8)
    for y in range(10, 27):
        for x in range(15, 33):
            dx = (x + 0.5) - w_cx
            dy = ((y + 0.5) - w_cy) / 0.92
            r = math.hypot(dx, dy)
            if 5.1 <= r <= 6.8:
                lit = -0.6 * (dx / 6.8) - 0.7 * (dy / 6.8)
                if 5.75 <= r <= 6.2:
                    # Concentric inlaid brass strengthening ring inside the mahogany rim!
                    cv.set(x, y, R("gilded_brass", 12 if lit > 0.1 else 8))
                else:
                    cv.set(x, y, R("teak_varnish", 9 if lit > 0.2 else (6 if lit > -0.2 else 3)))

    # Central gleaming brass wheel axle hub (x=22..25, y=17..19)
    for hy in range(17, 20):
        for hx in range(22, 26):
            if (hx in (22, 25)) and (hy in (17, 19)):
                continue
            cv.set(hx, hy, R("gilded_brass", 13 if (hx <= 23 and hy <= 18) else 8))
    cv.set(23, 18, R("white", 6))

    # 5) Twin Brass Engine-Order Telegraphs (Chadburns) Flanking Left (cx=9) & Right (cx=38)
    for ix, lever_x, lever_dir in ((9, 4, -1), (38, 43, 1)):
        # Flared brass pedestal base on dais (y=22..25)
        cv.hline(ix - 2, ix + 2, 25, R("darkwood", 0))
        cv.hline(ix - 2, ix + 2, 24, R("gilded_brass", 10))
        cv.hline(ix - 1, ix + 1, 23, R("gilded_brass", 8))
        # Slender polished brass telegraph column (y=15..22)
        for y in range(15, 23):
            cv.set(ix - 1, y, R("gilded_brass", 12))
            cv.set(ix, y, R("gilded_brass", 9))
            cv.set(ix + 1, y, R("gilded_brass", 4))

        # 3/4 Cylindrical Brass Telegraph Drum Head & Crisp 7x7 Dial Face (cx=ix, cy=11)
        cv.hline(ix - 1, ix + 1, 7, R("gilded_brass", 11))
        draw_pressure_dial(cv, ix, 11, size=7, needle_dx=lever_dir, needle_dy=-1)

        # Side Brass Telegraph Operating Handle & Crimson Grip Knob (cleanly outside dial bezel!)
        arm_x = ix - 4 if lever_dir < 0 else ix + 4
        cv.set(arm_x, 11, R("gilded_brass", 11))
        cv.set(lever_x, 9, R("crimson_enamel", 10))
        cv.set(lever_x, 10, R("crimson_enamel", 8))
        cv.set(lever_x, 11, R("gilded_brass", 12))

    return cv.im


# ==============================================================================
# 7. sp-ogv2-in-navigation-chart-table.png (48x32, 3x2 floor)
# ==============================================================================
def build_navigation_chart_table() -> Image.Image:
    """Wide Victorian captain's map table draped with detailed parchment
    sky-route chart, brass dividers, spyglass, crimson wax weights.
    """
    cv = Canvas(48, 32)

    # 1) Grounded contact shadow (x=3..45, y=28..30)
    draw_contact_shadow_rect(cv, 3, 28, 45, 30)

    # 2) Wide Victorian Captain's Mahogany Chart Table (Class A: parallel vertical sides x=2..45!)
    # 2a) Raised brass rear gallery rail along back of table (x=4..43, y=4..5)
    for gx in (4, 16, 31, 43):
        cv.set(gx, 4, R("gilded_brass", 12))
        cv.set(gx, 5, R("gilded_brass", 8))
    cv.hline(5, 42, 4, R("gilded_brass", 9))

    # 2b) Broad 3/4 Rectangular Mahogany Tabletop (x=2..45, y=5..17 -> 13px deep 3/4 top!)
    cv.stroke_rect(2, 5, 44, 20, R("darkwood", 0))
    draw_wood_top(cv, 3, 6, 44, 17, ramp="walnut_burl", base_idx=6, seed=31)
    # Inlaid dark-tooled green/teal leather desk border inside the mahogany frame (x=5..42, y=7..16)
    cv.stroke_rect(5, 7, 38, 10, R("gilded_brass", 7))
    for y in range(8, 16):
        for x in range(6, 42):
            cv.set(x, y, R("british_racing_green", 3 if (x + y) % 3 != 0 else 2))

    # Crisp 1px front bullnose mahogany lip (y=18) with brass corner & center bindings
    for x in range(3, 45):
        if x in (3, 4, 23, 24, 43, 44):
            cv.set(x, 18, R("gilded_brass", 11 if x < 25 else 8))
        else:
            cv.set(x, 18, R("teak_varnish", 8))
    cv.hline(3, 44, 19, R("darkwood", 0))

    # 2c) Front Map-Chest Drawer Fascia (y=20..24) & Turned Legs (y=24..29)
    # Recessed back legs (x=7..8, 39..40, y=25..28) + lower stretcher shelf bar (y=26)
    for lx in (7, 39):
        for ly in range(25, 28):
            cv.set(lx, ly, R("darkwood", 1))
            cv.set(lx + 1, ly, R("darkwood", 2))
    cv.hline(7, 40, 26, R("walnut_burl", 4))

    # Twin wide flat chart-storage drawers across front apron (x=3..44, y=20..23)
    for y in range(20, 24):
        for x in range(3, 45):
            if x in (3, 23, 24, 44):
                cv.set(x, y, R("walnut_burl", 3))
            else:
                cv.set(x, y, R("walnut_burl", 5 if y <= 21 else 4))
    cv.hline(3, 44, 24, R("darkwood", 0))
    # Brass bail pulls on the twin map drawers
    for px in (12, 13, 14, 33, 34, 35):
        cv.set(px, 22, R("gilded_brass", 11 if px < 24 else 9))

    # Foreground Turned Mahogany Pedestal Legs (x=3..5 and x=42..44, y=24..29)
    for lx in (3, 42):
        for ly in range(24, 29):
            brass_shoe = (ly == 28)
            cv.set(lx, ly, R("gilded_brass", 11) if brass_shoe else R("walnut_burl", 7))
            cv.set(lx + 1, ly, R("gilded_brass", 9) if brass_shoe else R("walnut_burl", 5))
            cv.set(lx + 2, ly, R("gilded_brass", 5) if brass_shoe else R("darkwood", 1))
        cv.hline(lx, lx + 2, 29, R("darkwood", 0))

    # 3) Draped Detailed Parchment Sky-Route Chart (x=9..35, y=6..21 — draping 3px over front lip!)
    # 1px paper shadow on table & drawer front
    cv.vline(36, 7, 17, R("darkwood", 1))
    cv.hline(12, 32, 21, R("darkwood", 1))
    cv.vline(32, 18, 21, R("darkwood", 1))

    # Flat horizontal chart body on tabletop (x=9..35, y=6..17)
    for y in range(6, 18):
        for x in range(9, 36):
            h = hash2d(x, y, 53) % 6
            idx = 13 if h in (0, 1, 2) else (12 if h in (3, 4) else 11)
            if x == 9 or y == 6:
                idx = 13
            elif x == 35:
                idx = 10
            cv.set(x, y, R("parchment_linen", idx))

    # Draped front parchment flap hanging down over the front bullnose edge (x=11..31, y=18..20)
    for x in range(11, 32):
        cv.set(x, 18, R("cream", 6))                # bright highlight along front fold crease!
        cv.set(x, 19, R("parchment_linen", 10))     # vertical shaded paper drop
        if 12 <= x <= 30:
            cv.set(x, 20, R("parchment_linen", 8))

    # Detailed Cartography on the Parchment Chart:
    # Inner neatline border & faint coordinate rhumb lines
    cv.stroke_rect(11, 7, 23, 10, R("parchment_linen", 8))
    for rx in (17, 23, 29):
        cv.vline(rx, 8, 16, R("parchment_linen", 10))
    cv.hline(12, 33, 12, R("parchment_linen", 10))

    # Cloud-archipelago / coastline landmasses with sepia ink contour edges
    land_blobs = [
        (13, 10), (14, 10), (15, 10), (14, 11), (15, 11), (16, 11),
        (21, 8), (22, 8), (22, 9), (23, 9),
        (25, 13), (26, 13), (27, 13), (26, 14), (27, 14), (28, 14),
    ]
    for lx, ly in land_blobs:
        cv.set(lx, ly, R("sage_stucco", 7 if (lx + ly) % 2 == 0 else 6))
    for cx_b, cy_b in ((13, 11), (16, 10), (21, 9), (25, 14), (28, 13)):
        cv.set(cx_b, cy_b, R("parchment_linen", 6))
    # Sky-jetstream tint band
    for sx, sy in ((18, 13), (19, 12), (20, 12), (24, 10), (25, 10)):
        cv.set(sx, sy, R("gas_wash_cobalt", 9))

    # Compass rose on lower-left of chart (cx=14, cy=14)
    cv.set(14, 14, R("gilded_brass", 10))
    cv.set(14, 13, R("crimson_enamel", 8))
    cv.set(14, 15, R("parchment_linen", 5))
    cv.set(13, 14, R("parchment_linen", 5))
    cv.set(15, 14, R("parchment_linen", 5))

    # Crisp Dotted Crimson Airship Sky-Route Course Arc & Waypoint Crosses!
    for wx, wy in ((15, 11), (17, 10), (19, 10), (21, 10), (23, 11), (25, 12), (27, 13)):
        cv.set(wx, wy, R("crimson_enamel", 8))
    cv.set(15, 11, R("crimson_enamel", 10))
    cv.set(27, 13, R("crimson_enamel", 10))

    # 4) Four Crimson Wax / Enamel Chart Weights anchoring corners of the chart
    for wx, wy in ((10, 7), (33, 7), (10, 15), (33, 15)):
        cv.set(wx, wy, R("gilded_brass", 13))
        cv.set(wx + 1, wy, R("crimson_enamel", 9))
        cv.set(wx, wy + 1, R("crimson_enamel", 8))
        cv.set(wx + 1, wy + 1, R("crimson_enamel", 4))

    # 5) Brass Navigation Dividers resting on right side of chart (x=28..32, y=9..13)
    cv.set(30, 9, R("gilded_brass", 13))
    cv.set(29, 10, R("gilded_brass", 12))
    cv.set(29, 11, R("gilded_brass", 11))
    cv.set(28, 12, R("gilded_brass", 10))
    cv.set(31, 10, R("gilded_brass", 10))
    cv.set(31, 11, R("gilded_brass", 9))
    cv.set(32, 12, R("gilded_brass", 8))

    # 6) Captain's Collapsible Brass-and-Leather Spyglass on right green-leather inlay (x=37..42, y=9..15)
    # 1px dark contact shadow on green leather
    for sh_x, sh_y in ((38, 12), (39, 13), (40, 14), (41, 15)):
        cv.set(sh_x, sh_y, R("british_racing_green", 0))
    spy_pts = [
        # Objective brass hood & glowing cyan glass lens (top-left)
        (37, 10, "aether_cyan", 11), (37, 11, "aether_cyan", 9),
        (38, 9, "gilded_brass", 13), (38, 10, "gilded_brass", 11), (38, 11, "gilded_brass", 8),
        # Stitched leather main barrel
        (39, 10, "oiled_leather", 9), (39, 11, "oiled_leather", 6), (39, 12, "oiled_leather", 4),
        (40, 11, "oiled_leather", 8), (40, 12, "oiled_leather", 5),
        # Stepped brass drawtubes & eyepiece (bottom-right)
        (41, 12, "gilded_brass", 13), (41, 13, "gilded_brass", 8),
        (42, 13, "gilded_brass", 12), (42, 14, "gilded_brass", 7),
    ]
    for sx, sy, r_name, r_idx in spy_pts:
        cv.set(sx, sy, R(r_name, r_idx))

    # Small brass magnifying glass / inkpot on left mahogany border (x=6..7, y=10..12)
    cv.set(6, 10, R("aether_cyan", 10))
    cv.set(7, 10, R("gilded_brass", 12))
    cv.set(7, 11, R("gilded_brass", 9))
    cv.set(7, 12, R("darkwood", 2))

    return cv.im


# ==============================================================================
# 8. sp-ogv2-in-pneumatic-tube-terminal.png (32x48, 2x3 wall)
# ==============================================================================
def build_pneumatic_tube_terminal() -> Image.Image:
    """Polished brass pneumatic dispatch wall station with twin vertical copper
    message tubes, brass canister chute, receiving basket, pressure dial.
    """
    cv = Canvas(32, 48)

    # 1) Wall-relief & under-shelf drop shadow
    cv.vline(29, 7, 44, R("boiler_soot", 1))
    cv.hline(5, 28, 45, R("boiler_soot", 1))
    cv.hline(6, 27, 46, R("boiler_soot", 1))

    # 2) Carved Dark Mahogany Wall Backboard (x=3..28, y=5..44)
    cv.stroke_rect(3, 5, 26, 39, R("darkwood", 0))
    # 3/4 Top bevel of wall backboard (y=5..6)
    cv.hline(4, 27, 5, R("teak_varnish", 8))
    cv.hline(4, 27, 6, R("gilded_brass", 9))
    for y in range(7, 43):
        for x in range(4, 28):
            if x in (4, 27):
                cv.set(x, y, R("walnut_burl", 6 if x == 4 else 4))
            else:
                grain = ((x + y * 2) % 6 == 0)
                cv.set(x, y, R("walnut_burl", 4 if not grain else 3))

    # 3) Twin Vertical Copper Message Tubes rising from ceiling (y=0..22; Left x=6..11, Right x=20..25)
    for tx0, is_left in ((6, True), (20, False)):
        # Tube drop shadow on mahogany backboard
        cv.vline(tx0 + 6, 6, 22, R("darkwood", 0))
        for y in range(0, 22):
            # Clear glass sight-tube section on Left tube (y=8..13) showing a brass-and-crimson capsule shooting down!
            if is_left and 8 <= y <= 13:
                cv.set(tx0, y, R("glass", 5))
                cv.set(tx0 + 1, y, R("white", 6) if y in (9, 10) else R("glass", 6))
                if 9 <= y <= 12:
                    # Speeding brass & crimson pneumatic capsule inside sight glass!
                    cap_col = R("gilded_brass", 12) if y in (9, 12) else R("crimson_enamel", 9)
                    cv.set(tx0 + 2, y, cap_col)
                    cv.set(tx0 + 3, y, R("gilded_brass", 9) if y in (9, 12) else R("crimson_enamel", 7))
                else:
                    cv.set(tx0 + 2, y, R("aether_cyan", 8))
                    cv.set(tx0 + 3, y, R("glass", 3))
                cv.set(tx0 + 4, y, R("glass", 4))
                cv.set(tx0 + 5, y, R("glass", 2))
                continue

            # Cylindrical Burnished-Copper Tube shading
            cv.set(tx0, y, R("burnished_copper", 3))
            cv.set(tx0 + 1, y, R("burnished_copper", 9))
            cv.set(tx0 + 2, y, R("burnished_copper", 11))  # crisp vertical specular
            cv.set(tx0 + 3, y, R("burnished_copper", 8))
            cv.set(tx0 + 4, y, R("burnished_copper", 6))
            cv.set(tx0 + 5, y, R("burnished_copper", 2))

        # Riveted Gilded-Brass Ceiling Flange (y=0..2) & Sight-Ring Collars (y=7, 14)
        for ry in ((0, 1, 7, 14) if is_left else (0, 1, 14)):
            for dx in range(-1, 7):
                px = tx0 + dx
                b_idx = 12 if dx in (1, 2) else (9 if dx in (0, 3, 4) else 5)
                cv.set(px, ry, R("gilded_brass", b_idx))

    # 4) Central Brass Vacuum Pressure Dial between the Twin Copper Tubes (cx=15, cy=10)
    # Copper capillary tee connecting dial to both tubes
    cv.hline(12, 19, 14, R("burnished_copper", 8))
    cv.vline(15, 13, 21, R("gilded_brass", 9))
    draw_pressure_dial(cv, 15, 10, size=7, needle_dx=1, needle_dy=-1)

    # 5) Polished Brass Pneumatic Airlock Manifold & Canister Chutes (x=5..26, y=21..32)
    # 3/4 Top manifold ledge (y=21..22)
    cv.hline(5, 26, 21, R("gilded_brass", 12))
    cv.hline(5, 26, 22, R("gilded_brass", 9))
    for y in range(23, 30):
        for x in range(5, 27):
            if x in (5, 26):
                cv.set(x, y, R("gilded_brass", 4))
            else:
                cv.set(x, y, R("gilded_brass", 8 if x < 16 else 7))

    # Twin Hinged Brass Breech Doors / Chutes:
    # Left Receiving Drop Chute (x=6..12, y=23..32) & Right Outgoing Airlock Chamber (x=19..25, y=23..30)
    # Left open curved brass chute mouth dropping canisters into basket!
    cv.stroke_rect(6, 23, 7, 6, R("gilded_brass", 4))
    for y in range(24, 28):
        for x in range(7, 12):
            cv.set(x, y, R("gilded_brass", 11 if x <= 8 else 9))
    # Open dark curved chute throat at bottom of left tube (x=7..11, y=28..31)
    for y in range(28, 32):
        cv.set(6, y, R("gilded_brass", 10))
        cv.set(12, y, R("gilded_brass", 5))
        for x in range(7, 12):
            cv.set(x, y, R("boiler_soot", 0 if y <= 29 else 1))

    # Right sealed brass dispatch breech door with rotary locking wheel & emerald ready jewel
    cv.stroke_rect(19, 23, 7, 7, R("gilded_brass", 3))
    for y in range(24, 29):
        for x in range(20, 25):
            cv.set(x, y, R("gilded_brass", 10 if (x + y) <= 45 else 7))
    cv.set(22, 26, R("gilded_brass", 13))  # rotary lock wheel hub
    cv.set(21, 26, R("gilded_brass", 4))
    cv.set(23, 26, R("gilded_brass", 4))
    # Status jewels in center divider (x=15..16, y=24..27)
    cv.set(15, 24, R("alchem_emerald", 11))
    cv.set(16, 24, R("alchem_emerald", 8))
    cv.set(15, 27, R("crimson_enamel", 10))
    cv.set(16, 27, R("crimson_enamel", 7))

    # Right-side brass pull-lever air blast valve (x=27..30, y=22..27)
    cv.hline(27, 29, 26, R("gilded_brass", 9))
    cv.vline(29, 22, 26, R("gilded_brass", 12))
    cv.set(29, 21, R("crimson_enamel", 10))
    cv.set(30, 21, R("crimson_enamel", 7))

    # 6) 3/4 Projecting Mahogany Shelf & Woven Brass-Wire Receiving Basket (x=2..29, y=32..44)
    # 3/4 Shelf top plane (y=35..39) + front bullnose (y=40) + carved corbel brackets (y=41..44)
    cv.stroke_rect(2, 35, 28, 6, R("darkwood", 0))
    draw_wood_top(cv, 3, 36, 28, 39, ramp="teak_varnish", base_idx=7, seed=11)
    cv.hline(3, 28, 40, R("teak_varnish", 9))
    cv.hline(3, 28, 41, R("darkwood", 0))
    # Twin carved brass-and-mahogany wall corbels under shelf
    for cx0 in (5, 23):
        for dy in range(3):
            cv.set(cx0, 42 + dy, R("gilded_brass", 9 - dy))
            cv.set(cx0 + 1, 42 + dy, R("gilded_brass", 7 - dy))
            cv.set(cx0 + 2, 42 + dy, R("darkwood", 0))

    # Woven Brass-Wire Receiving Basket sitting on the 3/4 shelf (x=5..25, y=32..39)
    # Back wire rim (y=32) + interior dark cavity + delivered canisters + front woven wire lattice (y=35..38)!
    cv.hline(6, 24, 32, R("gilded_brass", 9))
    cv.fill_rect(6, 33, 19, 5, R("darkwood", 1))

    # Two delivered brass-and-crimson pneumatic canisters & rolled parchment scroll inside basket!
    # Canister 1 (x=8..13, y=33..35)
    for cx_p in range(8, 14):
        cap = cx_p in (8, 13)
        cv.set(cx_p, 33, R("gilded_brass", 12) if cap else R("crimson_enamel", 10))
        cv.set(cx_p, 34, R("gilded_brass", 9) if cap else R("crimson_enamel", 8))
    # Rolled parchment dispatch scroll (x=15..22, y=33..34) with red wax ribbon
    cv.hline(15, 22, 33, R("parchment_linen", 13))
    cv.hline(15, 22, 34, R("parchment_linen", 11))
    cv.set(18, 33, R("crimson_enamel", 9))
    cv.set(18, 34, R("crimson_enamel", 7))

    # Front & side 3/4 woven brass-wire basket rim & smooth golden wire lattice (y=35..38)
    cv.hline(5, 25, 35, R("gilded_brass", 13))  # bright front top wire rim
    for y in range(36, 39):
        cv.set(5, y, R("gilded_brass", 10))
        cv.set(25, y, R("gilded_brass", 6))
        for x in range(6, 25):
            if y == 38:
                cv.set(x, y, R("gilded_brass", 8 if x < 16 else 6))
            elif (x + y) % 2 == 0:
                cv.set(x, y, R("gilded_brass", 11 if x < 16 else 9))
            else:
                cv.set(x, y, R("antique_bronze", 4 if x < 16 else 3))
    cv.hline(6, 25, 39, R("darkwood", 1))

    return cv.im


# ==============================================================================
# 9. sp-ogv2-in-brass-ticket-booth.png (48x48, 3x3 wall)
# ==============================================================================
def build_brass_ticket_booth() -> Image.Image:
    """Grand Victorian rail/airship station ticket kiosk in dark mahogany &
    arched gilded brass grille window, glowing interior lamp, marble counter
    ledge, ornate cornice.
    """
    cv = Canvas(48, 48)

    # 1) Grounded contact shadow (x=2..46, y=45..47)
    draw_contact_shadow_rect(cv, 2, 45, 46, 47)

    # 2) Ornate 3/4 Mahogany & Gilded-Brass Cornice Crown (x=2..45, y=1..10)
    # 5px deep visible 3/4 flat kiosk roof plane (x=3..44, y=2..6) -> strict Class A/B 3/4 perspective!
    cv.stroke_rect(2, 2, 44, 8, R("darkwood", 0))
    draw_wood_top(cv, 3, 3, 44, 6, ramp="walnut_burl", base_idx=6, seed=43)
    # Brass roof perimeter gallery trim & corner acorn finials (x=3..4, 43..44, y=0..2)
    cv.hline(4, 43, 2, R("gilded_brass", 9))
    for fx in (3, 43):
        cv.set(fx, 0, R("gilded_brass", 13))
        cv.set(fx + 1, 0, R("gilded_brass", 9))
        cv.set(fx, 1, R("gilded_brass", 11))
        cv.set(fx + 1, 1, R("gilded_brass", 7))

    # Crisp 1px front cornice molding (y=7) + gilded-brass dentil frieze (y=8..9) + eave shadow (y=10)
    for x in range(3, 45):
        cv.set(x, 7, R("teak_varnish", 9 if x < 28 else 7))
        dentil = (x % 2 == 1)
        cv.set(x, 8, R("gilded_brass", 12 if dentil else 7))
        cv.set(x, 9, R("walnut_burl", 4))
        cv.set(x, 10, R("darkwood", 0))

    # Ornate Gilded-Brass Station Crest Pediment at front-center of cornice (x=19..28, y=1..8)
    for y in range(2, 8):
        span = 5 - abs(y - 5)
        for x in range(24 - span, 24 + span):
            edge = x in (24 - span, 24 + span - 1)
            cv.set(x, y, R("gilded_brass", 6 if edge else (12 if x < 24 else 9)))
    # Glowing ruby-and-gold winged emblem jewel at crest center
    cv.set(23, 4, R("white", 6))
    cv.set(24, 4, R("crimson_enamel", 10))
    cv.set(23, 5, R("crimson_enamel", 9))
    cv.set(24, 5, R("gilded_brass", 13))

    # 3) Upper Mahogany Kiosk Cabin & Flanking Pilasters (x=3..44, y=11..30)
    for y in range(11, 31):
        for x in range(3, 45):
            if x in (3, 44):
                cv.set(x, y, R("darkwood", 0))
            elif x <= 10 or x >= 37:
                # Flanking carved dark mahogany pilasters
                is_left = (x <= 10)
                if x in (4, 10, 37, 43):
                    cv.set(x, y, R("walnut_burl", 6 if (x in (4, 37)) else 3))
                else:
                    cv.set(x, y, R("walnut_burl", 4 if is_left else 3))

    # Flanking brass tariff plaques & warm mini brass wall-lanterns on left/right pilasters!
    for px0 in (5, 38):
        # Recessed brass-framed tariff notice plaque (y=19..27)
        cv.stroke_rect(px0, 19, 5, 9, R("gilded_brass", 8))
        for py in range(20, 27):
            for px in range(px0 + 1, px0 + 4):
                cv.set(px, py, R("parchment_linen", 12 if py % 2 == 0 else 9))
        # Warm glowing gas sconce globe above plaque (y=13..17)
        cv.set(px0 + 2, 13, R("gilded_brass", 12))
        cv.set(px0 + 1, 14, R("gaslight_amber", 12))
        cv.set(px0 + 2, 14, R("white", 6))
        cv.set(px0 + 3, 14, R("gaslight_amber", 11))
        cv.set(px0 + 1, 15, R("gaslight_amber", 11))
        cv.set(px0 + 2, 15, R("gaslight_amber", 13))
        cv.set(px0 + 3, 15, R("gaslight_amber", 9))
        cv.set(px0 + 2, 16, R("gilded_brass", 10))
        cv.set(px0 + 2, 17, R("gilded_brass", 6))

    # 4) Central Arched Gilded-Brass Grille Ticket Window & Glowing Interior (x=11..36, y=11..30)
    w_cx = 23.5
    spring_y = 18.0
    rx_a, ry_a = 12.5, 7.2
    interior_mask: set[tuple[int, int]] = set()

    for y in range(11, 31):
        for x in range(11, 37):
            px, py = x + 0.5, y + 0.5
            if py <= spring_y:
                d = math.hypot((px - w_cx) / rx_a, (py - spring_y) / ry_a)
            else:
                d = abs(px - w_cx) / rx_a
            if d > 1.03:
                cv.set(x, y, R("walnut_burl", 3))
            elif d >= 0.85:
                # Beveled gilded-brass arch molding surround
                lit = -(px - w_cx) / rx_a
                cv.set(x, y, R("gilded_brass", 12 if lit > 0.2 else (9 if lit > -0.2 else 6)))
            elif d >= 0.77:
                cv.set(x, y, R("darkwood", 1))
            else:
                interior_mask.add((x, y))

    # 4a) Warm Gaslit Ticket Booth Interior inside `interior_mask`
    for (ix, iy) in interior_mask:
        dist_lamp = math.hypot((ix + 0.5) - 23.5, (iy + 0.5) - 16.5)
        if dist_lamp < 2.2:
            c = R("white", 6) if dist_lamp < 1.1 else R("gaslight_amber", 13)
        elif dist_lamp < 4.8:
            c = R("gaslight_amber", 12)
        elif dist_lamp < 8.0:
            c = R("gaslight_amber", 10)
        elif dist_lamp < 11.0:
            c = R("gas_wash_amber", 8)
        else:
            c = R("ochre_stucco", 6)
        cv.set(ix, iy, c)

    # Hanging brass lamp chain & shade at top of interior (x=21..26, y=13..15)
    for lx in range(21, 27):
        if (lx, 15) in interior_mask:
            cv.set(lx, 15, R("gilded_brass", 11 if lx < 24 else 8))
    if (23, 14) in interior_mask:
        cv.set(23, 14, R("gilded_brass", 9))
        cv.set(24, 14, R("gilded_brass", 7))

    # Background wooden ticket-cubby pigeonhole shelves along rear booth wall (y=19..26)
    for (ix, iy) in interior_mask:
        if 20 <= iy <= 26 and (ix <= 18 or ix >= 29):
            cubby = ((ix % 2 == 0) and (iy % 2 == 1))
            cv.set(ix, iy, R("walnut_burl", 3 if cubby else 6))

    # 4b) Ornate Arched Gilded-Brass Teller Grille Bars & Open Pass-Through Cutout!
    for (ix, iy) in interior_mask:
        # Open semi-circular speaking & ticket pass-through arch at bottom-center (cx=23.5, cy=30.5, rx=4.2, ry=4.8)
        in_cutout = math.hypot((ix + 0.5 - 23.5) / 4.2, (iy + 0.5 - 30.5) / 4.8) <= 1.0
        if in_cutout:
            # Outline the brass arch rim of the pass-through opening
            d_cut = math.hypot((ix + 0.5 - 23.5) / 4.2, (iy + 0.5 - 30.5) / 4.8)
            if d_cut >= 0.78:
                cv.set(ix, iy, R("gilded_brass", 12 if ix < 24 else 9))
            continue

        # Horizontal ornate brass frieze bars at y=18 and y=23 (with rich antique-bronze contrast against backlit lamp!)
        if iy in (18, 23):
            cv.set(ix, iy, R("gilded_brass", 9 if ix < 24 else 7))
        # Vertical polished brass grille bars every 3px
        elif ix % 3 == 1:
            backlit = (15 <= iy <= 21 and 19 <= ix <= 28)
            cv.set(ix, iy, R("gilded_brass", 7 if backlit else (11 if ix < 24 else 8)))
        # Decorative brass diamond scrollwork points between bars at y=20..21
        elif iy == 20 and (ix % 3 == 2):
            cv.set(ix, iy, R("gilded_brass", 8))

    # 5) 3/4 Projecting Veined White-Marble Counter Ledge (x=1..46, y=31..36 -> 5px deep marble top!)
    cv.hline(1, 46, 31, R("portland_ivory", 5))
    for y in range(31, 35):
        for x in range(1, 47):
            if x in (1, 46):
                cv.set(x, y, R("portland_ivory", 3))
                continue
            vein = ((x * 2 + y * 3) % 11 == 0)
            # Golden interior lamp light spilling out through the pass-through arch onto center marble!
            if abs(x - 23.5) <= 4.5 and y <= 33:
                cv.set(x, y, R("gaslight_amber", 13 if y == 31 else 12))
            elif vein:
                cv.set(x, y, R("coolwhite", 3))
            else:
                cv.set(x, y, R("portland_ivory", 11 if x < 30 else 10))
    # Recessed brass coin-change dish at center (x=22..25, y=33) + brass ticket validator stamp & tickets (x=29..33, y=32..33)
    cv.hline(22, 25, 33, R("gilded_brass", 10))
    cv.set(29, 32, R("gilded_brass", 12))
    cv.set(29, 33, R("gilded_brass", 8))
    cv.hline(31, 33, 33, R("crimson_enamel", 9))  # red first-class airship ticket stub!

    # Crisp 1px marble front bullnose edge (y=35) + under-counter brass molding (y=36) + shadow (y=37)
    cv.hline(2, 45, 35, R("white", 6))
    cv.set(1, 35, R("portland_ivory", 4))
    cv.set(46, 35, R("portland_ivory", 4))
    cv.hline(2, 45, 36, R("gilded_brass", 8))
    cv.hline(3, 44, 37, R("darkwood", 0))

    # 6) Lower Dark Mahogany Fielded-Panel Wainscot Base (x=3..44, y=38..45)
    for y in range(38, 45):
        for x in range(3, 45):
            if x in (3, 44):
                cv.set(x, y, R("darkwood", 0))
            else:
                cv.set(x, y, R("walnut_burl", 4 if x < 24 else 3))

    # Three gilded-brass trimmed fielded burl panels across lower kiosk front
    for px0, pw in ((6, 10), (18, 12), (32, 10)):
        cv.stroke_rect(px0, 38, pw, 5, R("gilded_brass", 7))
        for py in range(39, 42):
            for px in range(px0 + 1, px0 + pw - 1):
                cv.set(px, py, R("walnut_burl", 6 if px < px0 + pw // 2 else 5))

    # Brass kickplate plinth at floor base (y=44..45)
    cv.hline(3, 44, 44, R("gilded_brass", 9))
    cv.hline(3, 44, 45, R("darkwood", 0))

    return cv.im


# ==============================================================================
# 10. sp-ogv2-in-departure-flap-board.png (48x32, 3x2 wall)
# ==============================================================================
def build_departure_flap_board() -> Image.Image:
    """Wall-mounted split-flap mechanical station timetable framed in riveted
    brass with crisp amber/cream schedule rows and top analog station clock.
    """
    cv = Canvas(48, 32)

    # 1) 3/4 Wall Relief Drop Shadow (bottom y=29..30, right x=46)
    cv.hline(3, 46, 29, R("boiler_soot", 1))
    cv.hline(4, 45, 30, R("boiler_soot", 1))
    cv.vline(46, 8, 29, R("boiler_soot", 1))

    # 2) Main Riveted Brass & Mahogany Timetable Case (x=2..45, y=6..28)
    cv.stroke_rect(2, 6, 44, 23, R("darkwood", 0))
    # 3px deep 3/4 Top Brass Case Hood Plane (y=6..8) + 1px bright front rim (y=9)
    cv.hline(3, 44, 6, R("antique_bronze", 8))
    cv.hline(3, 44, 7, R("gilded_brass", 9))
    cv.hline(3, 44, 8, R("gilded_brass", 12))
    # Riveted brass outer stiles & bottom projecting rail
    for y in range(8, 28):
        cv.set(3, y, R("gilded_brass", 10))
        cv.set(4, y, R("gilded_brass", 7))
        cv.set(43, y, R("gilded_brass", 7))
        cv.set(44, y, R("gilded_brass", 5))
        if y % 5 == 1:
            cv.set(3, y, R("gilded_brass", 13))
            cv.set(44, y, R("gilded_brass", 10))
    cv.hline(3, 44, 26, R("gilded_brass", 8))
    cv.hline(2, 45, 27, R("gilded_brass", 11))
    cv.hline(2, 45, 28, R("darkwood", 0))
    # Rivets along top & bottom brass rails
    for rx in range(5, 43, 5):
        cv.set(rx, 8, R("gilded_brass", 13))
        cv.set(rx, 27, R("gilded_brass", 13 if rx < 28 else 10))

    # Side mechanical split-flap drive gear housings (x=1, y=13..21 and x=46, y=13..21)
    for gy in range(13, 22):
        cv.set(1, gy, R("gilded_brass", 10 if gy < 17 else 6))
        cv.set(46, gy, R("gilded_brass", 7 if gy < 17 else 4))

    # 3) Recessed Dark Cast-Iron Mechanical Split-Flap Matrix Cavity (x=5..42, y=9..25)
    cv.fill_rect(5, 9, 38, 17, R("boiler_soot", 1))
    # 3/4 Top-left overhang shadow inside recessed display cavity
    cv.hline(5, 42, 9, R("boiler_soot", 0))
    cv.vline(5, 9, 25, R("boiler_soot", 0))
    # Vertical brass column divider fillets (separating Track | Destination | Time | Status)
    for dx_col in (10, 27, 35):
        cv.vline(dx_col, 10, 25, R("antique_bronze", 5))

    # Brass header strip inside top of matrix (y=11)
    for hx in range(6, 42):
        if hx not in (10, 27, 35):
            cv.set(hx, 11, R("gilded_brass", 8 if hx % 2 == 0 else 6))

    # 4) Scalloped Pediment Wings & Symmetric 11x11 Analog Station Clock (cx=23, cy=5, y=0..10)
    for sy in range(4, 7):
        span = 6 + (sy - 4) * 2
        for sx in range(23 - span, 24 + span):
            cv.set(sx, sy, R("gilded_brass", 11 if sy == 4 else (9 if sx <= 23 else 7)))

    # Crisp Symmetric 11x11 Pixel-Art Station Clock (5-7-9-11-11-11-11-11-9-7-5)
    clk_spans = {-5: 2, -4: 3, -3: 4, -2: 5, -1: 5, 0: 5, 1: 5, 2: 5, 3: 4, 4: 3, 5: 2}
    clk_inner = {-3: 2, -2: 3, -1: 3, 0: 3, 1: 3, 2: 3, 3: 2}
    for dy, hw in clk_spans.items():
        in_hw = clk_inner.get(dy, -1)
        for dx in range(-hw, hw + 1):
            lit = -(dx + dy)
            if abs(dx) <= in_hw:
                cv.set(23 + dx, 5 + dy, R("white", 6) if lit >= -1 else R("cream", 5))
            else:
                if abs(dx) == hw and abs(dy) >= 4:
                    b_idx = 7 if lit > 0 else 3
                else:
                    b_idx = 13 if lit >= 4 else (10 if lit >= 0 else (7 if lit >= -4 else 4))
                cv.set(23 + dx, 5 + dy, R("gilded_brass", b_idx))

    # Cardinal ticks & razor-sharp 1px clock hands (10:10 station time + gold center pin!)
    for tx, ty in ((23, 2), (23, 8), (20, 5), (26, 5)):
        cv.set(tx, ty, R("antique_bronze", 6))
    cv.set(21, 4, R("ink", 0))  # hour hand (10 o'clock)
    cv.set(22, 4, R("ink", 0))
    cv.set(24, 4, R("ink", 0))  # minute hand (2 o'clock)
    cv.set(25, 3, R("ink", 0))
    cv.set(23, 5, R("crimson_enamel", 8))  # center pivot pin

    # 5) Four Crisp Mechanical Split-Flap Schedule Rows (y=13..14, 16..17, 19..20, 22..23)
    rows_spec = [
        # (y_top, badge_ramp, dest_pattern, time_pattern, status_ramp, lamp_idx)
        (13, "crimson_enamel",  [1, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1], [1, 1, 0, 1, 1], "alchem_emerald", 11),
        (16, "cobalt_enamel",   [1, 1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 1, 0, 0], [1, 0, 0, 1, 1], "gaslight_amber", 12),
        (19, "alchem_emerald",  [1, 1, 0, 1, 1, 1, 1, 0, 1, 1, 0, 0, 0, 0], [1, 1, 0, 1, 0], "alchem_emerald", 10),
        (22, "stained_topaz",   [1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 1, 0], [1, 1, 0, 1, 1], "crimson_enamel", 9),
    ]
    for ry, b_ramp, dest_pat, time_pat, st_ramp, lamp_idx in rows_spec:
        # Col 1 (x=6..9): Colored Platform / Airship Berth Flap Badge with bright cream number dot
        for bx in range(6, 10):
            cv.set(bx, ry, R(b_ramp, 9))
            cv.set(bx, ry + 1, R(b_ramp, 6))
        cv.set(7, ry, R("cream", 6))
        cv.set(8, ry + 1, R("cream", 5))

        # Col 2 (x=12..25): Destination Split-Flap Letter Modules (top half cream/amber, bottom half warm shaded flap)
        for i, lit_char in enumerate(dest_pat):
            fx = 12 + i
            if lit_char:
                # Alternate bright cream & warm amber letter strokes against dark flap tile!
                top_c = R("gaslight_amber", 12) if (i % 3 == 0) else R("cream", 6)
                bot_c = R("gaslight_amber", 10) if (i % 2 == 0) else R("boiler_soot", 3)
                cv.set(fx, ry, top_c)
                cv.set(fx, ry + 1, bot_c)
            else:
                cv.set(fx, ry, R("boiler_soot", 3))
                cv.set(fx, ry + 1, R("boiler_soot", 2))

        # Col 3 (x=29..33): Departure Time Flaps (HH:MM)
        for i, lit_d in enumerate(time_pat):
            fx = 29 + i
            if i == 2:
                # Colon separator
                cv.set(fx, ry, R("gilded_brass", 11))
                cv.set(fx, ry + 1, R("gilded_brass", 9))
            elif lit_d:
                cv.set(fx, ry, R("gaslight_amber", 13))
                cv.set(fx, ry + 1, R("gaslight_amber", 10))
            else:
                cv.set(fx, ry, R("cream", 5))
                cv.set(fx, ry + 1, R("boiler_soot", 3))

        # Col 4 (x=37..41): Status Flap + Glowing Indicator Lamp at x=41
        for sx in range(37, 40):
            cv.set(sx, ry, R(st_ramp, 10))
            cv.set(sx, ry + 1, R(st_ramp, 7))
        cv.set(41, ry, R("white", 6))
        cv.set(41, ry + 1, R(st_ramp, lamp_idx))

    return cv.im


# ==============================================================================
# 11. sp-ogv2-in-iron-catwalk-stairs.png (32x48, 2x3 flat, walkable stair)
# ==============================================================================
def build_iron_catwalk_stairs() -> Image.Image:
    """Crisp 3/4 top-down riveted cast-iron industrial catwalk staircase
    ascending north with perforated metal treads, brass safety nosing,
    and side handrails.
    """
    cv = Canvas(32, 48)

    # Parallel vertical stringers & handrails (x=2..5 left, x=26..29 right — zero trapezoid!)
    # 1) Grounded base shadow under bottom step & newel posts (x=2..29, y=46..47)
    cv.hline(3, 28, 46, R("boiler_soot", 1))
    cv.hline(2, 29, 47, R("boiler_soot", 1))

    # Helper to render a perforated cast-iron tread plane + 1px brass safety nosing + 2px recessed riser
    def draw_catwalk_tread(y_top: int, tread_h: int, elev_boost: int) -> None:
        # Perforated metal grating surface: y_top .. y_top + tread_h - 2
        for ty in range(y_top, y_top + tread_h - 1):
            for tx in range(6, 26):
                # Crisp industrial perforated slot/diamond holes every (tx%3==1, ty%2==1)
                perf_hole = ((tx % 3 == 1) and ((ty - y_top) % 2 == 1))
                side_shadow = (tx == 6)
                if side_shadow:
                    cv.set(tx, ty, R("boiler_soot", 2))
                elif perf_hole:
                    cv.set(tx, ty, R("boiler_soot", 1))
                else:
                    base_g = 6 + elev_boost if tx < 20 else 5 + elev_boost
                    if (tx + ty) % 4 == 0:
                        base_g += 1
                    cv.set(tx, ty, R("gunmetal_blue", min(10, base_g)))

        # Crisp 1px Ribbed Gilded-Brass Safety Nosing along front edge of step!
        y_nose = y_top + tread_h - 1
        for tx in range(6, 26):
            rib = (tx % 2 == 0)
            b_idx = (12 if rib else 10) if tx < 19 else (10 if rib else 8)
            if tx in (6, 25):
                b_idx = 6
            cv.set(tx, y_nose, R("gilded_brass", b_idx))

        # 2px Recessed Cast-Iron Riser below nosing (1px deep overhang shadow + 1px riveted girder face)
        y_r1 = y_nose + 1
        y_r2 = y_nose + 2
        if y_r1 < 47:
            cv.hline(6, 25, y_r1, R("boiler_soot", 0))
        if y_r2 < 47:
            for tx in range(6, 26):
                rivet = tx in (8, 13, 18, 23)
                cv.set(tx, y_r2, R("gunmetal_blue", 5 if rivet else 2))

    # 2) Top Catwalk Landing Strip at North Exit (y=0..8: 7px perforated landing + 1px brass nosing at y=7 + 2px riser y=8..9)
    draw_catwalk_tread(y_top=0, tread_h=8, elev_boost=2)

    # 3) Seven Ascending Industrial Steps from y=10 down to y=44 (each step = 3px tread/nosing + 2px riser = 5px!)
    for step_idx in range(7):
        y0 = 10 + step_idx * 5
        boost = 1 if step_idx < 3 else 0
        draw_catwalk_tread(y_top=y0, tread_h=3, elev_boost=boost)

    # Bottom Floor Threshold Bolted Steel Toe-Plate (y=45..46)
    for tx in range(6, 26):
        bolt = tx in (8, 12, 19, 23)
        cv.set(tx, 45, R("gilded_brass", 10) if bolt else R("gunmetal_blue", 5))
        cv.set(tx, 46, R("boiler_soot", 0))

    # 4) Side Riveted Cast-Iron Stringer Channels & Elevated 3/4 Tubular Brass Handrails
    # Separating outer elevated brass handrail (x=1..3 left, x=28..30 right) from inner stringer (x=4..5 left, x=26..27 right)
    # reveals vertical stanchion posts and true 3/4 height!
    stanchion_ys = (2, 12, 22, 32)
    for is_left in (True, False):
        str_x = 4 if is_left else 26   # 2px inner riveted cast-iron stringer cheek along steps
        rail_x = 2 if is_left else 28  # 2px elevated tubular brass handrail

        # Inner riveted cast-iron stringer cheek plate (y=0..46)
        for y in range(0, 47):
            cv.set(str_x, y, R("gunmetal_blue", 6 if is_left else 4))
            cv.set(str_x + 1, y, R("boiler_soot", 0) if is_left else R("gunmetal_blue", 2))
            if y % 5 == 2 and y < 45:
                cv.set(str_x, y, R("tarnished_silver", 10 if is_left else 8))

        # Horizontal/angled iron stanchion brackets connecting vertical posts to stringer cheek!
        for sy in stanchion_ys:
            bx = 3 if is_left else 27
            cv.set(bx, sy + 2, R("gunmetal_blue", 7))
            cv.set(bx, sy + 3, R("boiler_soot", 0))

        # Outer dark edge of handrail (x=1 on left, x=30 on right) & continuous tubular brass handrail (y=0..41)
        out_edge = 1 if is_left else 30
        for y in range(0, 41):
            cv.set(out_edge, y, R("gunmetal_blue", 1))
            if y in stanchion_ys:
                # Gleaming 2x2 spherical brass stanchion ball-joint fitting!
                cv.set(rail_x, y, R("white", 6) if is_left else R("gilded_brass", 13))
                cv.set(rail_x + 1, y, R("gilded_brass", 11))
                cv.set(rail_x, y + 1, R("gilded_brass", 11))
                cv.set(rail_x + 1, y + 1, R("gilded_brass", 7))
            elif (y - 1) not in stanchion_ys:
                cv.set(rail_x, y, R("gilded_brass", 12 if is_left else 11))
                cv.set(rail_x + 1, y, R("gilded_brass", 8 if is_left else 7))

        # Standing Cast-Iron & Brass Newel Post at South Foot of Stairs (x=1..5 left, x=26..30 right, y=39..46)
        nx0 = 1 if is_left else 26
        cv.fill_rect(nx0, 41, 5, 6, R("gunmetal_blue", 3))
        cv.stroke_rect(nx0, 41, 5, 6, R("boiler_soot", 0))
        cv.vline(nx0 + 1, 42, 45, R("gunmetal_blue", 7 if is_left else 5))
        # Spherical gilded-brass newel finial orb crowning the south newel post (y=39..41)
        cv.set(nx0 + 1, 39, R("white", 6) if is_left else R("gilded_brass", 13))
        cv.set(nx0 + 2, 39, R("gilded_brass", 12))
        cv.set(nx0 + 1, 40, R("gilded_brass", 12))
        cv.set(nx0 + 2, 40, R("gilded_brass", 9))
        cv.set(nx0 + 3, 40, R("gilded_brass", 6))
        # Bolted brass base flange (y=45)
        cv.hline(nx0 + 1, nx0 + 3, 45, R("gilded_brass", 10 if is_left else 8))

    return cv.im


# ==============================================================================
# 12. sp-ogv2-in-station-oak-bench.png (48x32, 3x2 floor)
# ==============================================================================
def build_station_oak_bench() -> Image.Image:
    """Victorian railway waiting bench with curved slatted oak back & seat,
    ornate dark cast-iron scrollwork armrests and feet.
    """
    cv = Canvas(48, 32)

    # 1) Grounded contact shadow (x=3..45, y=27..29)
    draw_contact_shadow_rect(cv, 3, 27, 45, 29)

    # 2) Rear Cast-Iron Stanchion Posts & Recessed Back Legs (drawn behind oak slats!)
    for fx in (5, 23, 41):
        # Backrest vertical cast-iron spine (y=5..16)
        for y in range(5, 17):
            cv.set(fx, y, R("gunmetal_blue", 4))
            cv.set(fx + 1, y, R("boiler_soot", 1))
        # Recessed rear cast-iron foot (y=23..26 — ends higher & darker than front foot for 3/4 depth!)
        for y in range(23, 27):
            cv.set(fx + 1, y, R("boiler_soot", 1))
            cv.set(fx + 2, y, R("boiler_soot", 0))

    # Decorative cast-iron under-seat arched stretcher bar linking the 3 leg frames (y=23..25)
    for x in range(6, 42):
        arch_y = 23 if (10 <= x <= 19 or 28 <= x <= 37) else 24
        cv.set(x, arch_y, R("gunmetal_blue", 4))
        cv.set(x, arch_y + 1, R("boiler_soot", 0))
    # Tiny gilded-brass rosette bosses in center of the twin under-seat iron arches
    for rx in (14, 33):
        cv.set(rx, 23, R("gilded_brass", 10))

    # 3) Curved Slatted Golden-Oak Backrest (x=4..43, y=4..15)
    # 3a) Curved top oak crest rail with 2px visible 3/4 top edge (y=4..5) + front face (y=6..7)
    for x in range(4, 44):
        # Gentle Victorian arch curve at outer ends (x in 4..5 or 42..43 drop 1px)
        drop = 1 if x in (4, 5, 42, 43) else 0
        if x in (4, 43):
            cv.set(x, 5 + drop, R("darkwood", 1))
            cv.set(x, 6 + drop, R("darkwood", 0))
        else:
            cv.set(x, 4 + drop, R("cedar", 6 if x < 30 else 5))        # 3/4 lit top bevel
            cv.set(x, 5 + drop, R("teak_varnish", 9 if x < 30 else 8)) # upper crest roll
            cv.set(x, 6 + drop, R("teak_varnish", 7 if x < 28 else 6))
            cv.set(x, 7, R("darkwood", 2))

    # Ornate Cast-Iron & Brass Station Monogram Crest Medallion at Top Center (x=21..26, y=2..6)
    for x in range(21, 27):
        cv.set(x, 3, R("gunmetal_blue", 6 if x < 24 else 4))
        cv.set(x, 4, R("gunmetal_blue", 4))
    cv.hline(22, 25, 2, R("gunmetal_blue", 7))
    cv.set(23, 3, R("gilded_brass", 13))
    cv.set(24, 3, R("gilded_brass", 11))
    cv.set(23, 4, R("gilded_brass", 11))
    cv.set(24, 4, R("gilded_brass", 9))

    # 3b) Three Additional Horizontal Slatted Oak Back Planks (y=9..10, y=12..13, y=14..15)
    # Note: y=8 and y=11 remain open 1px gaps except where the 3 iron stanchions show through!
    for sy0, shade_top, shade_bot in ((9, 9, 7), (12, 8, 6), (14, 7, 5)):
        for x in range(4, 44):
            if x in (4, 43):
                cv.set(x, sy0, R("darkwood", 1))
                cv.set(x, sy0 + 1, R("darkwood", 0))
            else:
                grain = ((x // 4 + sy0) % 4 == 0)
                t_idx = shade_top - (1 if grain else 0) - (1 if x > 32 else 0)
                b_idx = shade_bot - (1 if x > 32 else 0)
                cv.set(x, sy0, R("teak_varnish", t_idx))
                cv.set(x, sy0 + 1, R("teak_varnish", b_idx))
        # Brass carriage-bolt heads securing each oak slat to left, center, and right iron spines!
        for bx in (6, 23, 24, 41):
            cv.set(bx, sy0, R("gilded_brass", 11 if bx < 25 else 9))

    # 4) Deep 6px 3/4 Horizontal Slatted Oak Seat Plane (x=4..43, y=16..21 -> strict view34-guide "seat top 5+"!)
    # Composed of 3 distinct 3/4 oak seat slats + rolled bullnose front edge at y=20..21 + 1px under-shadow y=22
    for x in range(4, 44):
        if x in (4, 43):
            for y in range(16, 23):
                cv.set(x, y, R("darkwood", 0))
            continue
        grain = ((x // 3) % 5 == 0)
        # Back seat slat (y=16..17, tucked in backrest contact shade at y=16)
        cv.set(x, 16, R("darkwood", 2))
        cv.set(x, 17, R("teak_varnish", 7 if not grain else 6))
        # Middle seat slat (y=18..19, full top-left warm illumination + subtle slat groove)
        cv.set(x, 18, R("teak_varnish", 5))  # 1px slat seam groove
        cv.set(x, 19, R("teak_varnish", 9 if x < 32 else 8))
        # Front bullnose seat slat (y=20 bright rolled oak highlight, y=21 front lip, y=22 eave shadow)
        cv.set(x, 20, R("cedar", 6 if (x < 30 and not grain) else 5))
        cv.set(x, 21, R("teak_varnish", 7 if x < 30 else 6))
        cv.set(x, 22, R("darkwood", 0))

    # 5) Three Ornate Dark Cast-Iron Scrollwork Armrests & Foreground Scrolled Feet
    # Left End Frame (x=2..5), Center Passenger Divider Armrest (x=23..24), Right End Frame (x=42..45)
    # 5a) Center Cast-Iron Scrollwork Divider Armrest & Leg (x=23..24, y=13..28)
    for y in range(13, 22):
        if y == 13:
            # Lit 3/4 top edge of center armrest loop
            cv.set(23, y, R("gunmetal_blue", 8))
            cv.set(24, y, R("gunmetal_blue", 6))
        elif y in (14, 15):
            cv.set(23, y, R("gunmetal_blue", 6))
            cv.set(24, y, R("boiler_soot", 1))
        elif y in (16, 17):
            # Open scroll loop over seat, front scroll knuckle at y=18..20
            if y == 16:
                cv.set(23, y, R("gunmetal_blue", 5))
        else:
            cv.set(23, y, R("gunmetal_blue", 7 if y == 18 else 5))
            cv.set(24, y, R("boiler_soot", 1))
    # Center foreground scrolled cast-iron leg (y=22..28)
    for y in range(22, 29):
        cv.set(23, y, R("gunmetal_blue", 6 if y < 27 else 8))
        cv.set(24, y, R("boiler_soot", 0))
    cv.set(23, 25, R("gilded_brass", 10))  # brass scroll boss

    # 5b) Left (x=2..5) & Right (x=42..45) Ornate Open-Filigree Cast-Iron Scrollwork Armrests & Cabriole Feet
    for x0, is_left in ((2, True), (42, False)):
        # Curved 3/4 Armrest Scroll Loop (y=12..21) — leaving open filigree window at y=16..18 so oak seat glimpses through!
        back_x = x0 + 2 if is_left else x0 + 1
        front_x = x0 + 1 if is_left else x0 + 2

        # Upper curved armrest bar sweeping forward from backrest (y=12) to front volute scroll (y=15)
        cv.set(back_x, 12, R("gunmetal_blue", 8 if is_left else 7))
        cv.set(x0 + 1, 13, R("gunmetal_blue", 8 if is_left else 7))
        cv.set(x0 + 2, 13, R("gunmetal_blue", 6))
        cv.set(x0, 14, R("boiler_soot", 1))
        cv.set(x0 + 1, 14, R("gunmetal_blue", 9 if is_left else 7))
        cv.set(x0 + 2, 14, R("gunmetal_blue", 5))
        cv.set(x0 + 3, 14, R("boiler_soot", 0))

        # Rolled front volute scroll head with brass rosette at y=15..16
        cv.set(x0, 15, R("boiler_soot", 1))
        cv.set(front_x, 15, R("gilded_brass", 12 if is_left else 10))
        cv.set(back_x, 15, R("gunmetal_blue", 5))
        cv.set(x0 + 3, 15, R("boiler_soot", 0))

        # Open filigree scroll support (y=16..21): front iron scroll pillar at front_x, open oak seat glimpse at back_x!
        for y in range(16, 22):
            cv.set(x0, y, R("boiler_soot", 1))
            cv.set(front_x, y, R("gunmetal_blue", 7 if y <= 18 else 6))
            if y >= 19:
                cv.set(back_x, y, R("gunmetal_blue", 4))
            cv.set(x0 + 3, y, R("boiler_soot", 0))

        # Ornate S-Scroll Foreground Leg & Lion-Paw Foot (y=22..28)
        for y in range(22, 29):
            if y <= 26:
                cv.set(x0 + 1, y, R("gunmetal_blue", 6 if is_left else 5))
                cv.set(x0 + 2, y, R("gunmetal_blue", 4 if is_left else 3))
                cv.set(x0 + 3, y, R("boiler_soot", 0))
            else:
                fx_lo = x0 if is_left else x0 + 1
                cv.set(fx_lo, y, R("gunmetal_blue", 7 if y == 27 else 2))
                cv.set(fx_lo + 1, y, R("gunmetal_blue", 8 if y == 27 else 3))
                cv.set(fx_lo + 2, y, R("boiler_soot", 0))
        # Gilded-brass rosette boss on hip of cast-iron leg (y=23)
        cv.set(x0 + 1, 23, R("gilded_brass", 11 if is_left else 9))

    return cv.im


SPRITE_BUILDERS = [
    ("sp-ogv2-in-vertical-piston-press.png", build_vertical_piston_press),
    ("sp-ogv2-in-voltaic-coil-rack.png", build_voltaic_coil_rack),
    ("sp-ogv2-in-alchemical-glass-distiller.png", build_alchemical_glass_distiller),
    ("sp-ogv2-in-battery-jar-bank.png", build_battery_jar_bank),
    ("sp-ogv2-in-brass-orrery-globe.png", build_brass_orrery_globe),
    ("sp-ogv2-in-airship-helm-wheel.png", build_airship_helm_wheel),
    ("sp-ogv2-in-navigation-chart-table.png", build_navigation_chart_table),
    ("sp-ogv2-in-pneumatic-tube-terminal.png", build_pneumatic_tube_terminal),
    ("sp-ogv2-in-brass-ticket-booth.png", build_brass_ticket_booth),
    ("sp-ogv2-in-departure-flap-board.png", build_departure_flap_board),
    ("sp-ogv2-in-iron-catwalk-stairs.png", build_iron_catwalk_stairs),
    ("sp-ogv2-in-station-oak-bench.png", build_station_oak_bench),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Palette: {PALETTE_PATH} ({len(ALLOWED_RGB)} locked colors)")
    print(f"Output : {OUT_DIR}\n")
    for filename, builder in SPRITE_BUILDERS:
        im = builder()
        rep = save_and_verify(im, filename, OUT_DIR)
        print(
            f"{filename:42s} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:3d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} black={rep.pure_black_pixels} | "
            f"dL={rep.oklab_dl_span:5.2f} adj_dL={rep.adj_oklab_dl:4.2f} | "
            f"sha256={rep.pixel_sha256}"
        )


if __name__ == "__main__":
    main()
