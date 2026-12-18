#!/usr/bin/env python3
"""
object-gen-v2 Gold Standard Worker F71 — Sengoku-Edo Seamless Indoor Walls & Castle Audience Interiors A
Produces ONLY these 6 strict 3/4 top-down pixel-art sprites locked 100% to
harness/object-gen-v2/palettes/sengoku-edo.json (pv=0, av=0, #000000=0, ZERO Kanji/Kana/Hangul/English text):

  1. se-f18-in-wall-shoin-fusuma.png         (64x48, 4x3, structure) — Daimyo Castle Shoin Audience Hall Indoor Wall (mod-64 seamless, 100% opaque)
  2. se-f18-in-wall-machiya-shoji.png        (64x48, 4x3, structure) — Edo Townhouse / Tea-Room Shoji & Tokonoma Indoor Wall (mod-64 seamless, 100% opaque)
  3. se-f18-in-daimyo-aibiki-dais.png        (64x48, 4x3, furniture) — Raised Daimyo Audience Tatami Dais with Aibiki Stool, Kyosoku, Gunbai & Kamon Banners
  4. se-f18-in-gusoku-samurai-armor-stand.png (48x64, 3x4, furniture) — Displayed Sengoku Tosei-Gusoku Full Samurai Armor on Yoroi-Bitsu Chest & Katana Stand
  5. se-f18-in-kinbyobu-tiger-pine-screen.png (80x48, 5x3, furniture) — 6-Panel Gold-Leaf Folding Screen (Kinbyobu) with Kano-School Gnarled Pine & Tiger
  6. se-f18-in-chado-irori-hearth-set.png    (64x48, 4x3, furniture) — Sunken Stone-Trimmed Irori Hearth with Jizai-Kagi Fish Hook, Chagama, Matcha & Zabuton
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(hex_code: str) -> RGBA:
    s = hex_code.strip().lstrip("#")
    r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is strictly forbidden!")
    return (r, g, b, 255)


def hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def load_sengoku_ramps(
    palette_path: Path,
) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    raw = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, colors in raw["ramps"].items():
        rgba_list = [hex_to_rgba(c) for c in colors]
        ramps[name] = rgba_list
        for r, g, b, _ in rgba_list:
            allowed_rgb.add((r, g, b))

    # Semantic Sengoku-Edo architectural & interior material aliases (100% locked to sengoku-edo.json):
    ramps["hinoki"] = [
        ramps["darkwood"][0],   # 0: deep hinoki timber contour (#130d13)
        ramps["cha"][1],        # 1: carved mortise recess shadow
        ramps["cha"][2],        # 2: shaded hinoki post turn-away
        ramps["cha"][3],        # 3: warm golden-cypress mid-dark
        ramps["cha"][4],        # 4: rich hinoki timber mid
        ramps["cha"][5],        # 5: sunlit hinoki beam / post face
        ramps["cha"][6],        # 6: golden cypress 3/4 top plane
        ramps["cha"][7],        # 7: pale blonde hinoki bevel catchlight
    ]
    ramps["keyaki"] = [
        ramps["darkwood"][0],   # 0: deep aged keyaki contour
        ramps["darkwood"][1],   # 1: dark mortise shadow
        ramps["darkwood"][2],   # 2: dark smoked keyaki face
        ramps["floorwood"][1],  # 3: rich reddish-brown keyaki mid-dark
        ramps["floorwood"][2],  # 4: polished keyaki heartwood
        ramps["floorwood"][3],  # 5: sunlit keyaki 3/4 rim
        ramps["floorwood"][4],  # 6: satin keyaki bevel highlight
        ramps["floorwood"][5],  # 7: pale keyaki grain glint
    ]
    ramps["urushi"] = [
        ramps["kuro"][0],       # 0: deepest kuro-urushi black lacquer (#0c1420)
        ramps["ink"][0],        # 1: shadow lacquer core
        ramps["kuro"][1],       # 2: glossy black lacquer body
        ramps["kuro"][2],       # 3: lacquer mid-dark turn
        ramps["kuro"][3],       # 4: satin lacquer reflection
        ramps["kuro"][4],       # 5: bright lacquer edge sheen
        ramps["kuro"][5],       # 6: crisp specular lacquer highlight
        ramps["kuro"][6],       # 7: high-gloss pinpoint glint
    ]
    ramps["kinpaku"] = [
        ramps["orange"][0],     # 0: dark gilded bronze contour
        ramps["orange"][1],     # 1: burnished gold shadow
        ramps["yellow"][2],     # 2: muted antique gold-leaf foil
        ramps["orange"][3],     # 3: warm Kano gold-leaf mid
        ramps["yellow"][3],     # 4: soft metallic kinpaku square A
        ramps["orange"][4],     # 5: rich radiant gold-leaf square B
        ramps["yellow"][4],     # 6: sunlit pale gold-leaf square C
        ramps["orange"][5],     # 7: brilliant gilded highlight (#f6cc7c)
        ramps["yellow"][5],     # 8: specular foil gleam (#eeecca)
    ]
    ramps["washi"] = [
        ramps["coolwhite"][0],  # 0: shoji paper / crane shadow contour
        ramps["coolwhite"][1],  # 1: cool foliage shadow on shoji
        ramps["coolwhite"][2],  # 2: soft bamboo silhouette cast on washi
        ramps["white"][3],      # 3: lower shoji translucent shade
        ramps["white"][4],      # 4: clean Edo kozo washi paper mid
        ramps["white"][5],      # 5: sunlit crisp white washi / crane body
        ramps["white"][6],      # 6: pure snow-white highlight (#f7faff)
    ]
    ramps["matsu"] = [
        ramps["foliage"][0],    # 0: deep pine needle shadow (#0b2027)
        ramps["green"][0],      # 1: dark Kano pine cluster under-shade
        ramps["green"][1],      # 2: rich Japanese black-pine green
        ramps["foliage"][2],    # 3: cool emerald pine mid
        ramps["green"][2],      # 4: sunlit pine needle cluster
        ramps["green"][3],      # 5: bright upper pine tuft
        ramps["green"][4],      # 6: fresh spring pine / matcha froth highlight
    ]
    ramps["tatami"] = [
        ramps["midori"][1],     # 0: deep tatami shadow
        ramps["midori"][3],     # 1: shaded igusa rush edge
        ramps["midori"][4],     # 2: woven green-straw tatami mid-dark
        ramps["midori"][5],     # 3: fresh igusa tatami main weave
        ramps["midori"][6],     # 4: sunlit pale-jade tatami weave
        ramps["midori"][7],     # 5: warm straw-jade highlight
        ramps["yellow"][4],     # 6: golden igusa catchlight
    ]
    ramps["shu"] = [
        ramps["maple"][0],      # 0: deep crimson silk / lacquer contour
        ramps["maple"][1],      # 1: dark crimson fold / odoshi shadow
        ramps["maple"][2],      # 2: rich Sengoku crimson lacing
        ramps["red"][2],        # 3: vibrant brocade / crane crown red
        ramps["maple"][4],      # 4: sunlit vermilion-crimson highlight
        ramps["red"][4],        # 5: bright silk tassel highlight
        ramps["aka"][7],        # 6: incandescent ember / silk sheen
    ]
    ramps["kachi"] = [
        ramps["navy"][0],       # 0: deep kachi-iro indigo contour
        ramps["navy"][1],       # 1: dark samurai indigo shadow
        ramps["navy"][2],       # 2: rich indigo banner / zabuton body
        ramps["navy"][3],       # 3: sunlit indigo cloth mid
        ramps["navy"][4],       # 4: bright indigo fold highlight
        ramps["navy"][5],       # 5: pale indigo-silver thread glint
    ]
    ramps["tetsu"] = [
        ramps["steel"][0],      # 0: forged iron contour (#1c1c2c)
        ramps["ibushi"][1],     # 1: dark cast-iron kettle / kabuto shadow
        ramps["ibushi"][2],     # 2: smoked iron body mid-dark
        ramps["ibushi"][3],     # 3: hobnail iron chagama mid
        ramps["ibushi"][4],     # 4: polished steel plate / blade edge
        ramps["ibushi"][5],     # 5: bright steel katana hamon
        ramps["ibushi"][7],     # 6: gleaming katana kissaki glint
    ]
    return ramps, allowed_rgb


class PixelCanvas:
    """Integer-coordinate RGBA pixel buffer locked strictly to sengoku-edo.json tuples."""

    def __init__(
        self,
        width: int,
        height: int,
        ramps: dict[str, list[RGBA]],
        allowed_rgb: set[tuple[int, int, int]],
    ) -> None:
        self.w = width
        self.h = height
        self.R = ramps
        self.allowed_rgb = allowed_rgb
        self.buf: list[list[RGBA]] = [
            [TRANSPARENT for _ in range(width)] for _ in range(height)
        ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def pset(self, x: int, y: int, col: RGBA) -> None:
        if self.in_bounds(x, y):
            self.buf[y][x] = col

    def pset_w(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            self.buf[y][x % self.w] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(max(0, xa), min(self.w - 1, xb) + 1):
            self.buf[y][x] = col

    def hline_w(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        for x in range(xa, xb + 1):
            self.buf[y][x % self.w] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if not (0 <= x < self.w):
            return
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][x] = col

    def vline_w(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        xw = x % self.w
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            self.buf[y][xw] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            row = self.buf[y]
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                row[x] = col

    def rect_w(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        xa, xb = (x0, x1) if x0 <= x1 else (x1, x0)
        ya, yb = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, ya), min(self.h - 1, yb) + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x % self.w] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA, wrap_x: bool = False) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            if wrap_x:
                self.pset_w(cx, cy, col)
            else:
                self.pset(cx, cy, col)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def draw_glyph_map(
        self, ox: int, oy: int, rows: list[str], legend: dict[str, RGBA], wrap_x: bool = False
    ) -> None:
        for dy, line_str in enumerate(rows):
            y = oy + dy
            if not (0 <= y < self.h):
                continue
            for dx, ch in enumerate(line_str):
                if ch in (".", " "):
                    continue
                col = legend.get(ch)
                if col is not None:
                    if wrap_x:
                        self.pset_w(ox + dx, y, col)
                    else:
                        self.pset(ox + dx, y, col)

    def assert_locked_invariants(self, require_opaque: bool = False) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a == 0:
                    if require_opaque:
                        raise AssertionError(f"Opaque wall violation at ({x},{y})")
                    continue
                if a != 255:
                    raise AssertionError(f"Alpha violation at ({x},{y}): a={a}")
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"Pure black violation at ({x},{y})")
                if (r, g, b) not in self.allowed_rgb:
                    raise AssertionError(f"Palette violation at ({x},{y}): {(r, g, b)}")

    def to_image(self, require_opaque: bool = False) -> Image.Image:
        self.assert_locked_invariants(require_opaque=require_opaque)
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata([px for row in self.buf for px in row])
        return img

    def save(self, out_path: Path, also_x4: bool = False, require_opaque: bool = False) -> None:
        img = self.to_image(require_opaque=require_opaque)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")
        if also_x4:
            x4 = img.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4.save(out_path.with_name(out_path.stem + "-x4.png"), format="PNG")


# =============================================================================
# 1. se-f18-in-wall-shoin-fusuma.png (64x48, 4x3 — Daimyo Shoin Audience Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..4: 3/4 hinoki ranma transom header tie-beam + kugikakushi medallions
#    - y=5..11: Pierced hinoki kumiko & golden cloud ranma transom over dark soffit
#    - y=12..13: Glossy black-lacquer kamoi upper rail + gold kanagu fittings
#    - Seam-straddling hinoki pillar (x=61..63, 0..2) framing two overlapping
#      gold-leaf fusuma panels painted with Kano green pine & white crane silhouettes
#    - y=43..47: 3/4 twin-groove black-lacquer & hinoki shikii sliding sill
# =============================================================================
def build_wall_shoin_fusuma(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 1A. 3/4 Hinoki Transom Header Tie-Beam (y=0..4, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("hinoki", 0))
    for y in (1, 2, 3):
        for x in range(64):
            gr = hnoise(x // 3, y, 71)
            if y == 1:
                col = c("hinoki", 5 if gr > 110 else 4)
            elif y == 2:
                col = c("hinoki", 7 if gr > 170 else 6)
            else:
                col = c("hinoki", 6 if gr > 90 else 5)
            cv.pset_w(x, y, col)
    cv.hline_w(0, 63, 4, c("hinoki", 2))

    # Gilded bronze kugikakushi (six-petal floral nail-cover medallions) every 16px
    for k in range(4):
        mx = k * 16 + 8
        cv.pset_w(mx - 1, 2, c("kinpaku", 4))
        cv.pset_w(mx, 1, c("kinpaku", 7))
        cv.pset_w(mx, 2, c("kinpaku", 8))
        cv.pset_w(mx + 1, 2, c("kinpaku", 5))
        cv.pset_w(mx, 3, c("kinpaku", 1))
        cv.pset_w(mx - 2, 2, c("hinoki", 3))
        cv.pset_w(mx + 2, 2, c("hinoki", 3))

    # --- 1B. Carved Hinoki Ranma Transom Lattice & Cloud Relief (y=5..11) ---
    cv.rect_w(0, 5, 63, 11, c("urushi", 0))
    cv.hline_w(0, 63, 5, c("hinoki", 3))
    cv.hline_w(0, 63, 11, c("hinoki", 4))
    for x in range(3, 61):
        if x in (31, 32):
            # Central vertical mullion dividing left & right ranma transom frames
            cv.vline_w(x, 5, 11, c("hinoki", 6 if x == 31 else 3))
            continue
        for y in range(6, 11):
            if (x % 4) == 0:
                cv.pset_w(x, y, c("hinoki", 5 if y <= 8 else 4))
            elif ((x + y) % 6) == 0:
                cv.pset_w(x, y, c("hinoki", 3))

    # Sculpted golden hinoki cloud-and-wave ranma plaques centered in each half-bay
    ranma_cloud = [
        "..46764....35653..",
        ".4678764334567763.",
        "..34543222334543..",
    ]
    ranma_leg = {
        "2": c("hinoki", 3),
        "3": c("hinoki", 4),
        "4": c("hinoki", 5),
        "5": c("hinoki", 6),
        "6": c("kinpaku", 6),
        "7": c("kinpaku", 7),
        "8": c("kinpaku", 8),
    }
    cv.draw_glyph_map(8, 7, ranma_cloud, ranma_leg)
    cv.draw_glyph_map(38, 7, ranma_cloud, ranma_leg)

    # --- 1C. Glossy Black-Lacquer Kamoi Upper Sliding Rail (y=12..13) ---
    cv.hline_w(0, 63, 12, c("urushi", 0))
    for x in range(64):
        spec = (x % 16) in (4, 5, 6, 7, 8)
        cv.pset_w(x, 13, c("urushi", 5 if spec else 3))
    # Gilded kanagu end-plates on kamoi rail next to posts & center mullion
    for gx in (3, 4, 30, 33, 59, 60):
        cv.pset_w(gx, 13, c("kinpaku", 6 if gx in (3, 33, 59) else 4))

    # --- 1D. Two Overlapping Gold-Leaf Fusuma Panels (x=3..31 and x=32..60, y=14..42) ---
    for px0, px1, is_front in ((3, 31, False), (32, 60, True)):
        cv.rect(px0, 14, px1, 42, c("urushi", 1))
        cv.vline(px0, 14, 42, c("urushi", 0))
        cv.vline(px1, 14, 42, c("urushi", 0))
        if is_front:
            cv.vline(px0 + 1, 14, 42, c("urushi", 4))
        else:
            cv.vline(px0 + 1, 14, 42, c("urushi", 3))
        cv.hline(px0 + 1, px1 - 1, 14, c("urushi", 3))
        cv.hline(px0 + 1, px1 - 1, 42, c("urushi", 0))

        # Inner indigo-silk brocade fillet + Kinpaku gold-leaf square grid ground
        for y in range(15, 42):
            for x in range(px0 + 2, px1):
                if y in (15, 41):
                    cv.pset(x, y, c("kachi", 1 if y == 41 else 2))
                    continue
                fx = (x - px0) // 7
                fy = (y - 16) // 6
                cell_h = hnoise(fx + (10 if is_front else 0), fy, 91)
                base_idx = 6 if is_front else 5
                if cell_h > 180:
                    idx = base_idx + 1
                elif cell_h < 70:
                    idx = base_idx - 1
                else:
                    idx = base_idx
                # Subtle 1px foil square overlap catchlight
                if (x - px0) % 7 == 0 and y % 2 == 0:
                    idx = min(8, idx + 1)
                # Suyari-gasumi horizontal scalloped golden mist bands
                if y in (16, 17) and ((x + y) % 11) < 7:
                    idx = 8 if y == 16 else 7
                elif y in (39, 40) and ((x * 2 + y) % 9) < 6:
                    idx = 4 if y == 40 else 7
                cv.pset(x, y, c("kinpaku", idx))
        if is_front:
            # Cast 1px overlap shadow from forward right fusuma onto recessed left fusuma
            cv.vline(30, 16, 40, c("kinpaku", 2))

    # --- 1E. Kano-School Painted Gnarled Pine & White Cranes (ZERO TEXT / ZERO SEALS!) ---
    # Mossy emerald bank on lower-left fusuma (x=5..18, y=37..40)
    for x in range(5, 19):
        top_y = 37 if 8 <= x <= 14 else 39
        for y in range(top_y, 41):
            cv.pset(x, y, c("matsu", 4 if y == top_y else (2 if y == 38 else 1)))

    # Gnarled scaly pine trunk rising on left panel & sweeping across onto right panel
    pine_trunk_pts = [
        (9, 39, 3), (10, 37, 3), (10, 35, 3), (11, 33, 3), (12, 31, 2),
        (14, 29, 2), (16, 28, 2), (19, 27, 2), (22, 26, 2), (25, 26, 2),
        (28, 25, 1), (34, 25, 2), (37, 24, 2), (40, 23, 1), (43, 22, 1),
        (12, 30, 1), (9, 28, 1), (7, 27, 1),
    ]
    for tx, ty, rad in pine_trunk_pts:
        for dy in range(rad):
            for dx in range(-rad + 1, rad + 1):
                px, py = tx + dx, ty + dy
                if px in (30, 31, 32, 33) or px <= 4 or px >= 59:
                    continue
                scale_h = hnoise(px, py, 131)
                bark_col = c(
                    "keyaki",
                    5 if (dy == 0 and dx <= 0) else (4 if scale_h > 150 else 2),
                )
                cv.pset(px, py, bark_col)

    # Multi-lobed Kano-school emerald pine needle fans (positioned below y=21 on left so crane sky is clear!)
    pine_clusters = [
        (8, 25, 4, 2),
        (15, 25, 5, 2),
        (23, 23, 5, 2),
        (38, 21, 5, 2),
        (44, 19, 4, 2),
        (18, 29, 4, 2),
    ]
    for cx, cy, rx, ry in pine_clusters:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                px, py = cx + dx, cy + dy
                if px in (30, 31, 32, 33) or px <= 4 or px >= 59:
                    continue
                ny = dy / max(1.0, float(ry))
                nx = dx / max(1.0, float(rx))
                lobe = 0.16 * math.cos(dx * 1.4)
                if nx * nx + (ny - lobe) * (ny - lobe) > 1.02:
                    continue
                if dy > 0 and (abs(dx) + dy * 2) > rx + ry:
                    continue
                h = hnoise(px, py, 311)
                tone = 5 if (dy < 0 and h > 95) else (4 if dy <= 0 else (2 if h > 90 else 0))
                cv.pset(px, py, c("matsu", tone))

    # Re-enforce central fusuma stile & gold border cleanliness at x=31..33
    cv.vline(31, 14, 42, c("urushi", 0))
    cv.vline(32, 14, 42, c("urushi", 0))
    cv.vline(33, 14, 42, c("urushi", 4))

    # Gliding White Crane (Tanchozuru #1) cleanly framed against gold sky (x=17..28, y=16..20)
    crane_leg = {
        "6": c("washi", 6),
        "5": c("washi", 5),
        "4": c("washi", 3),
        "0": c("urushi", 1),
        "R": c("shu", 3),
        "L": c("urushi", 2),
        "B": c("kinpaku", 2),
    }
    flying_crane = [
        "..6666.....",
        ".06666656RB",
        "00..56665..",
        ".....0550..",
    ]
    cv.draw_glyph_map(17, 16, flying_crane, crane_leg)

    # Standing Red-Crowned White Crane (Tanchozuru #2) on right gold fusuma (x=45..56, y=28..40)
    standing_crane = [
        "......R6B..",
        "......66...",
        "......56...",
        ".....566...",
        "..0056665..",
        ".000666665.",
        "..0556665..",
        "....4554...",
        ".....L.L...",
        ".....L.L...",
        ".....L.L...",
        "....LL.LL..",
    ]
    cv.draw_glyph_map(45, 29, standing_crane, crane_leg)

    # Recessed Black-Lacquer & Gold Oval Hikite Finger-Pulls (x=27..28 on left, x=35..36 on right)
    for hx in (27, 35):
        cv.rect(hx, 27, hx + 1, 30, c("kinpaku", 7))
        cv.pset(hx, 28, c("urushi", 0))
        cv.pset(hx + 1, 28, c("urushi", 2))
        cv.pset(hx, 29, c("urushi", 1))
        cv.pset(hx + 1, 29, c("kinpaku", 3))

    # --- 1F. Seam-Straddling Square Hinoki Structural Post (Hashira, x=61..63 & 0..2) ---
    post_tones = [0, 6, 7, 5, 4, 0]
    for dx, tone in enumerate(post_tones):
        px = (61 + dx) % 64
        for y in range(5, 43):
            if tone == 0:
                col = c("hinoki", 0)
            else:
                gr = hnoise(dx, y // 4, 19)
                adj = tone + (1 if gr > 205 and tone < 7 else (-1 if gr < 35 and tone > 2 else 0))
                col = c("hinoki", adj)
            cv.pset_w(px, y, col)
    # Gilded kanagu collar on pillar at kamoi level (y=12..13) and bronze base sock (y=41..42)
    for dx in range(1, 5):
        px = (61 + dx) % 64
        cv.pset_w(px, 12, c("kinpaku", 7 if dx in (1, 2) else 5))
        cv.pset_w(px, 13, c("kinpaku", 5 if dx in (1, 2) else 2))
        cv.pset_w(px, 41, c("urushi", 4 if dx in (1, 2) else 2))
        cv.pset_w(px, 42, c("urushi", 2))

    # --- 1G. 3/4 Twin-Groove Black-Lacquer & Hinoki Shikii Sill (y=43..47, 100% opaque) ---
    cv.hline_w(0, 63, 43, c("urushi", 5))
    cv.hline_w(0, 63, 44, c("urushi", 1))
    cv.hline_w(0, 63, 45, c("hinoki", 6))
    cv.hline_w(0, 63, 46, c("hinoki", 3))
    cv.hline_w(0, 63, 47, c("hinoki", 0))

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 2. se-f18-in-wall-machiya-shoji.png (64x48, 4x3 — Edo Machiya / Tea-Room Wall)
#    Horizontally seamless mod 64 & 100% opaque structure wall:
#    - y=0..4: 3/4 aged cedar/keyaki top tie-beam with wooden peg joinery
#    - y=5..10: Kyoto/Edo juraku earthen plaster frieze + smoked bamboo transom
#    - Left Bay (x=2..34): Crisp white washi shoji lattice sliding screens with
#      delicate kumiko muntins, outside foliage shadow & cedar koshita kickboard
#    - Right Bay (x=38..61): Recessed Tokonoma alcove with gnarled tokobashira post,
#      Sumi-e Mt. Fuji scroll (ZERO text!), celadon camellia vase & paper Andon lamp
# =============================================================================
def build_wall_machiya_shoji(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 2A. 3/4 Aged Cedar / Keyaki Wall Header Beam (y=0..4, mod-64 seamless) ---
    cv.hline_w(0, 63, 0, c("keyaki", 0))
    for y in (1, 2, 3):
        for x in range(64):
            gr = hnoise(x // 4, y, 203)
            tone = 6 if (y == 2 and gr > 120) else (5 if y in (1, 2) else 4)
            cv.pset_w(x, y, c("keyaki", tone))
    cv.hline_w(0, 63, 4, c("keyaki", 2))
    # Mortised hinoki spline pegs every 16px along top tie-beam
    for k in range(4):
        jx = k * 16 + 7
        cv.rect_w(jx, 1, jx + 1, 2, c("hinoki", 6))
        cv.pset_w(jx + 2, 2, c("keyaki", 1))

    # --- 2B. Juraku Earthen Clay Wall Frieze & Smoked-Bamboo Shitajimado Transom (y=5..10) ---
    for y in range(5, 11):
        for x in range(64):
            tex = hnoise(x, y, 211)
            plaster_idx = 4 if tex > 165 else (3 if tex > 65 else 2)
            cv.pset_w(x, y, c("straw", plaster_idx))
    # Smoked bamboo vertical reed transom window (x=5..31, y=6..9) over the shoji bay
    cv.rect(5, 6, 31, 9, c("keyaki", 1))
    for x in range(6, 31):
        if x % 2 == 0:
            cv.vline(x, 6, 9, c("hinoki", 5 if (x % 4 == 0) else 3))
    cv.hline(5, 31, 7, c("hinoki", 2))
    # Otoshigake cedar lintel beam above the Tokonoma bay (x=38..61, y=9..11)
    cv.hline(38, 61, 9, c("hinoki", 6))
    cv.hline(38, 61, 10, c("hinoki", 4))
    cv.hline(38, 61, 11, c("keyaki", 1))

    # Kamoi upper sliding rail above shoji bay (x=2..34, y=10..11)
    cv.hline(2, 34, 10, c("keyaki", 4))
    cv.hline(2, 34, 11, c("keyaki", 0))

    # --- 2C. Left Bay: Two Overlapping Crisp White Washi Shoji Screens (x=2..34, y=12..42) ---
    for sx0, sx1, is_right_panel in ((2, 18, False), (18, 34, True)):
        cv.rect(sx0, 12, sx1, 42, c("hinoki", 4 if is_right_panel else 3))
        cv.vline(sx0, 12, 42, c("keyaki", 1 if is_right_panel else 2))
        cv.vline(sx1, 12, 42, c("keyaki", 1))

        # Luminous white washi paper field (y=13..35) with daylight gradient & bamboo leaf shadow
        for y in range(13, 36):
            for x in range(sx0 + 1, sx1):
                dist_stem = abs((x - 7) * 2 + (y - 22))
                in_leaf_shadow = (
                    (5 <= x <= 15 and 14 <= y <= 26 and dist_stem <= 2)
                    or (10 <= x <= 23 and 16 <= y <= 22 and abs((x - 16) - (y - 18) * 2) <= 1)
                )
                if in_leaf_shadow:
                    wcol = c("washi", 2 if y < 21 else 3)
                elif y <= 18:
                    wcol = c("washi", 6 if is_right_panel else 5)
                elif y <= 28:
                    wcol = c("washi", 5 if is_right_panel else 4)
                else:
                    wcol = c("washi", 4 if is_right_panel else 3)
                cv.pset(x, y, wcol)

        # Crisp 1px golden hinoki kumiko lattice muntins (3 columns x 4 rows per shoji leaf)
        for mx in (sx0 + 5, sx0 + 11):
            if mx < sx1:
                cv.vline(mx, 13, 35, c("hinoki", 5 if is_right_panel else 4))
        for my in (18, 24, 30):
            cv.hline(sx0 + 1, sx1 - 1, my, c("hinoki", 5 if is_right_panel else 4))

        # Cedar Koshita lower kick-panel (y=36..41) with vertical plank joints & grain
        cv.hline(sx0 + 1, sx1 - 1, 36, c("hinoki", 6))
        for y in range(37, 42):
            for x in range(sx0 + 1, sx1):
                if (x - sx0) % 4 == 0:
                    cv.pset(x, y, c("keyaki", 2))
                else:
                    gr = hnoise(x, y, 239)
                    cv.pset(x, y, c("hinoki", (5 if gr > 180 else 4) if is_right_panel else 3))
        cv.hline(sx0, sx1, 42, c("keyaki", 0))

        # Small recessed dark cedar hikite finger pull on shoji rail (y=26..28)
        hx = sx1 - 2 if not is_right_panel else sx0 + 2
        cv.vline(hx, 26, 28, c("keyaki", 1))

    # --- 2D. Central Gnarled Natural-Bark Tokobashira Alcove Pillar (x=35..37, y=5..45) ---
    for y in range(5, 46):
        knot = hnoise(36, y // 3, 251)
        cv.pset(35, y, c("keyaki", 1))
        cv.pset(36, y, c("keyaki", 6 if knot > 165 else 5))
        cv.pset(37, y, c("keyaki", 3 if knot > 90 else 2))
    cv.pset(36, 22, c("keyaki", 2))
    cv.pset(36, 23, c("keyaki", 6))

    # --- 2E. Right Bay: Recessed Tokonoma Scroll Alcove (x=38..61, y=12..45) ---
    for y in range(12, 40):
        cv.pset(38, y, c("straw", 1))
        cv.pset(39, y, c("straw", 2))
        for x in range(40, 62):
            tex = hnoise(x, y, 277)
            d2 = (x - 57) * (x - 57) + (y - 35) * (y - 35)
            if d2 <= 26:
                cv.pset(x, y, c("kinpaku", 4 if d2 <= 11 else 2))
            else:
                cv.pset(x, y, c("kinari", 3 if tex > 130 else 2))

    # Raised Polished Dark Keyaki Toko-Ita Alcove Dais (x=38..61, y=39..45)
    cv.hline(38, 61, 39, c("keyaki", 1))
    for y in (40, 41, 42):
        for x in range(38, 62):
            d_glow = abs(x - 57) + abs(y - 41) * 2
            if d_glow <= 5:
                cv.pset(x, y, c("hinoki", 6 if d_glow <= 2 else 5))
            else:
                cv.pset(x, y, c("keyaki", 5 if y == 40 else 4))
    cv.hline(38, 61, 43, c("urushi", 4))
    cv.hline(38, 61, 44, c("urushi", 1))
    cv.hline(38, 61, 45, c("urushi", 0))

    # Pictorial Kakejiku Hanging Scroll with Sumi-e Mt. Fuji & Rising Sun (x=42..52, y=13..34, ZERO TEXT!)
    cv.pset(47, 13, c("hinoki", 6))
    cv.line(47, 13, 44, 15, c("hinoki", 4))
    cv.line(47, 13, 50, 15, c("hinoki", 4))
    cv.rect(42, 15, 52, 33, c("tile", 4))
    cv.vline(42, 15, 33, c("tile", 2))
    cv.vline(52, 15, 33, c("tile", 2))
    cv.hline(42, 52, 15, c("hinoki", 5))
    cv.hline(42, 52, 34, c("urushi", 1))
    cv.pset(41, 34, c("kinpaku", 7))
    cv.pset(53, 34, c("kinpaku", 7))

    fuji_rows = [
        "566666RR6",
        "666666RR6",
        "6666W6666",
        "666WWW666",
        "66WWWWW66",
        "66W3W2266",
        "633322216",
        "332221110",
        "556665544",
        "MM4455MMM",
        "0M0440M00",
    ]
    fuji_leg = {
        "6": c("washi", 6),
        "5": c("washi", 5),
        "4": c("washi", 3),
        "W": c("washi", 6),
        "R": c("shu", 3),
        "3": c("tile", 3),
        "2": c("tile", 2),
        "1": c("urushi", 3),
        "0": c("urushi", 1),
        "M": c("matsu", 2),
    }
    cv.draw_glyph_map(43, 18, fuji_rows, fuji_leg)

    # Small Bronze-Celadon Chabana Vase with Red & White Camellia (Tsubaki, x=39..43, y=35..41)
    chabana_rows = [
        "..W.R",
        ".MM4.",
        ".0CC0",
        "0CCC2",
        ".0220",
    ]
    cv.draw_glyph_map(
        39,
        36,
        chabana_rows,
        {
            "W": c("washi", 6),
            "R": c("shu", 4),
            "M": c("matsu", 4),
            "4": c("keyaki", 4),
            "0": c("urushi", 0),
            "C": c("teal", 4),
            "2": c("teal", 2),
        },
    )

    # Square Wood-Framed Paper Andon Floor Lamp (x=53..61, y=30..41)
    andon_rows = [
        "..05550..",
        ".0222220.",
        ".0678760.",
        ".0789870.",
        ".0799970.",
        ".0789870.",
        ".0678760.",
        ".0567650.",
        ".0222220.",
        ".0433340.",
        ".00...00.",
    ]
    andon_leg = {
        "0": c("keyaki", 0),
        "2": c("keyaki", 3),
        "3": c("keyaki", 2),
        "4": c("keyaki", 5),
        "5": c("hinoki", 5),
        "6": c("kinpaku", 5),
        "7": c("kinpaku", 7),
        "8": c("kinpaku", 8),
        "9": c("shu", 6),
    }
    cv.draw_glyph_map(53, 30, andon_rows, andon_leg)

    # --- 2F. Seam-Straddling Square Cedar Pillar (x=62..63, 0..1) & Sill (y=43..47) ---
    for dx, tone in enumerate((0, 6, 5, 0)):
        px = (62 + dx) % 64
        for y in range(5, 46):
            cv.pset_w(px, y, c("keyaki", tone))
    cv.hline(2, 34, 43, c("hinoki", 6))
    cv.hline(2, 34, 44, c("keyaki", 2))
    cv.hline(2, 34, 45, c("hinoki", 5))
    cv.hline_w(0, 63, 46, c("keyaki", 3))
    cv.hline_w(0, 63, 47, c("keyaki", 0))

    cv.assert_locked_invariants(require_opaque=True)
    return cv


# =============================================================================
# 3. se-f18-in-daimyo-aibiki-dais.png (64x48, 4x3 — Daimyo Audience Tatami Dais)
#    - Twin indoor Kamon silk banner stands (left x=3..11, right x=52..60) with
#      geometric Takeda-bishi 4-diamond crest (ZERO kanji!)
#    - Raised 3/4 Jodan tatami dais (x=11..52, y=16..45) with crimson/gold
#      tatami-beri brocade borders and black-lacquer kamachi fascia + kanagu
#    - Folding camp-stool (Aibiki, x=24..39, y=11..32), curved black-lacquer
#      armrest (Kyosoku, x=15..23, y=21..34) & golden war-fan (Gunbai, x=40..49)
# =============================================================================
def build_daimyo_aibiki_dais(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 3A. Soft Floor Contact Shadows (binary alpha, dark stone/tatami shadow) ---
    cv.rect(12, 45, 53, 46, c("urushi", 0))
    cv.hline(14, 52, 46, c("urushi", 1))
    cv.rect(3, 40, 11, 41, c("urushi", 0))
    cv.rect(53, 40, 61, 41, c("urushi", 0))

    # --- 3B. Raised Jodan Two-Mat Tatami Dais (x=11..52, y=16..44) ---
    cv.rect(11, 16, 52, 38, c("shu", 0))
    cv.rect(12, 17, 51, 37, c("shu", 3))
    cv.hline(12, 51, 17, c("shu", 4))
    # Gold geometric brocade pattern along all four tatami-beri edges
    for x in range(13, 51, 3):
        cv.pset(x, 17, c("kinpaku", 7))
        cv.pset(x, 37, c("kinpaku", 5))
    for y in range(18, 37, 3):
        cv.pset(12, y, c("kinpaku", 7))
        cv.pset(13, y, c("shu", 2))
        cv.pset(51, y, c("kinpaku", 5))
        cv.pset(50, y, c("shu", 2))

    # Woven igusa green-straw 3/4 tatami top surface (two mats meeting at x=31..32)
    for y in range(18, 37):
        for x in range(14, 50):
            if x in (31, 32):
                cv.pset(
                    x,
                    y,
                    c("kinpaku", 5) if (y % 3 == 0 and x == 31) else c("shu", 2 if x == 32 else 3),
                )
                continue
            weave = hnoise(x // 2, y, 307)
            if (y % 2) == 0:
                tone = 4 if (x < 31 and weave > 90) else (3 if weave > 70 else 2)
            else:
                tone = 3 if weave > 115 else 2
            cv.pset(x, y, c("tatami", tone))

    # 3/4 Front Black-Lacquer Kamachi Platform Fascia & Gilded Kanagu Corners (y=38..44)
    cv.hline(11, 52, 38, c("urushi", 5))
    cv.rect(11, 39, 52, 43, c("urushi", 2))
    cv.hline(12, 51, 40, c("urushi", 3))
    cv.hline(12, 51, 42, c("urushi", 1))
    cv.hline(11, 52, 44, c("urushi", 0))
    cv.vline(11, 38, 44, c("urushi", 0))
    cv.vline(52, 38, 44, c("urushi", 0))
    # Recessed decorative panels & gilded bronze corner/center fittings on fascia
    cv.rect(16, 40, 28, 42, c("urushi", 1))
    cv.rect(35, 40, 47, 42, c("urushi", 1))
    for kx in (12, 30, 49):
        cv.rect(kx, 39, kx + 2, 42, c("kinpaku", 5))
        cv.hline(kx, kx + 1, 39, c("kinpaku", 7))
        cv.pset(kx + 1, 41, c("kinpaku", 1))

    # --- 3C. Folding Daimyo Camp-Stool (Aibiki / Koshikake, x=24..39, y=11..31) ---
    cv.rect(25, 29, 39, 31, c("tatami", 0))
    # Crossed X-frame black-lacquer legs with gold pivot & floor stretchers
    cv.line(25, 20, 36, 30, c("urushi", 0))
    cv.line(26, 20, 37, 30, c("urushi", 4))
    cv.line(38, 20, 27, 30, c("urushi", 0))
    cv.line(37, 20, 26, 30, c("urushi", 3))
    cv.hline(25, 38, 30, c("urushi", 1))
    cv.pset(25, 30, c("kinpaku", 7))
    cv.pset(38, 30, c("kinpaku", 6))
    cv.rect(31, 24, 32, 25, c("kinpaku", 8))

    # 3/4 Curved Deerskin, Gold-Brocade & Crimson Silk Seat of Aibiki Stool (x=24..39, y=11..20)
    aibiki_seat = [
        ".07777777777770.",
        "0564444444444650",
        "043RRRRRRRRRR340",
        ".03RrrrGGrrrR30.",
        ".03RrrGGGGrrR30.",
        ".03RrrrGGrrrR30.",
        ".03RRRRRRRRRR30.",
        "0564444444444650",
        "0211111111111120",
        ".0T..........T0.",
    ]
    seat_leg = {
        "0": c("urushi", 0),
        "1": c("urushi", 2),
        "2": c("urushi", 4),
        "3": c("hinoki", 4),
        "4": c("hinoki", 5),
        "5": c("kinpaku", 6),
        "6": c("kinpaku", 7),
        "7": c("urushi", 6),
        "R": c("shu", 3),
        "r": c("shu", 4),
        "G": c("kinpaku", 7),
        "T": c("shu", 5),
    }
    cv.draw_glyph_map(24, 11, aibiki_seat, seat_leg)

    # --- 3D. Curved Black-Lacquer Armrest (Kyosoku, x=15..23, y=21..34) on Left ---
    cv.rect(16, 32, 23, 34, c("tatami", 0))
    cv.rect(15, 31, 22, 33, c("urushi", 1))
    cv.hline(16, 21, 31, c("urushi", 4))
    cv.pset(15, 32, c("kinpaku", 6))
    cv.pset(22, 32, c("kinpaku", 5))
    cv.vline(16, 24, 31, c("urushi", 4))
    cv.vline(17, 24, 31, c("urushi", 0))
    cv.vline(20, 25, 31, c("urushi", 3))
    cv.vline(21, 25, 31, c("urushi", 0))
    kyosoku_top = [
        ".066660..",
        "07RRRR50.",
        "064rrr650",
        ".0045650.",
    ]
    kyo_leg = {
        "0": c("urushi", 0),
        "4": c("urushi", 3),
        "5": c("urushi", 5),
        "6": c("kinpaku", 7),
        "7": c("urushi", 6),
        "R": c("shu", 3),
        "r": c("shu", 4),
    }
    cv.draw_glyph_map(15, 21, kyosoku_top, kyo_leg)

    # --- 3E. Golden War-Fan (Gunbai Uchiwa) on Low Black-Lacquer Sanbo Tray (x=40..49, y=23..34) ---
    cv.rect(41, 33, 49, 34, c("tatami", 0))
    cv.rect(40, 26, 49, 33, c("urushi", 0))
    cv.rect(41, 27, 48, 31, c("urushi", 2))
    cv.hline(41, 48, 27, c("urushi", 5))
    cv.hline(41, 48, 32, c("shu", 2))
    gunbai_rows = [
        "..07870..",
        ".068R860.",
        ".0670760.",
        "..05050..",
        "....0....",
        "....T....",
        "...TT....",
    ]
    gunbai_leg = {
        "0": c("kinpaku", 0),
        "5": c("kinpaku", 5),
        "6": c("kinpaku", 6),
        "7": c("kinpaku", 7),
        "8": c("kinpaku", 8),
        "R": c("shu", 3),
        "T": c("shu", 4),
    }
    cv.draw_glyph_map(40, 23, gunbai_rows, gunbai_leg)

    # --- 3F. Twin Indoor Kamon Silk Banner Stands (Left x=3..11, Right x=52..60, y=2..40) ---
    for bx in (3, 52):
        # Crossed 3/4 black-lacquer pedestal base + brass collar
        cv.rect(bx, 37, bx + 8, 39, c("urushi", 1))
        cv.hline(bx + 1, bx + 7, 37, c("urushi", 5))
        cv.rect(bx + 2, 34, bx + 6, 37, c("urushi", 2))
        cv.pset(bx + 4, 35, c("kinpaku", 7))
        # Tall black-lacquer banner mast + golden giboshi onion finial (y=2..34)
        cv.vline(bx + 4, 4, 34, c("urushi", 4))
        cv.vline(bx + 5, 4, 34, c("urushi", 0))
        cv.pset(bx + 4, 2, c("kinpaku", 8))
        cv.hline(bx + 3, bx + 5, 3, c("kinpaku", 7))
        cv.hline(bx + 1, bx + 7, 5, c("urushi", 5))
        cv.pset(bx, 5, c("kinpaku", 7))
        cv.pset(bx + 8, 5, c("kinpaku", 7))

        # Deep Kachi-Indigo Silk Banner (y=6..30) with geometric Takeda-Bishi 4-Diamond Kamon!
        banner_rows = [
            "0RRRRRRR0",
            "034332210",
            "034332210",
            "0333G3210",
            "033GGG210",
            "03GG2GG10",
            "033GGG210",
            "0333G3210",
            "034332210",
            "0333g3210",
            "033ggg210",
            "0333g3210",
            "034332210",
            "0RRRRRRR0",
            "0T.TTT.T0",
        ]
        banner_leg = {
            "0": c("kachi", 0),
            "1": c("kachi", 1),
            "2": c("kachi", 2),
            "3": c("kachi", 3),
            "4": c("kachi", 4),
            "R": c("shu", 3),
            "G": c("kinpaku", 8),
            "g": c("kinpaku", 6),
            "T": c("kinpaku", 5),
        }
        cv.draw_glyph_map(bx, 6, banner_rows, banner_leg)
        for ty in range(21, 29):
            cv.rect(bx + 1, ty, bx + 7, ty, c("kachi", 3 if ty < 26 else 2))
            cv.pset(bx, ty, c("kachi", 0))
            cv.pset(bx + 8, ty, c("kachi", 0))
        cv.hline(bx + 1, bx + 7, 29, c("shu", 3))
        cv.hline(bx + 1, bx + 7, 30, c("kinpaku", 6))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 4. se-f18-in-gusoku-samurai-armor-stand.png (48x64, 3x4 — Tosei-Gusoku Armor)
#    - Shared 3/4 tatami/keyaki display plinth (x=3..45, y=48..61)
#    - Yoroi-bitsu black-lacquer storage chest (x=6..28, y=38..58) with geometric
#      gold wheel crest (ZERO kanji!)
#    - Full Sengoku Tosei-Gusoku samurai armor (y=2..50): Suji-kabuto iron helmet
#      with sweeping golden kuwagata antlers, fierce crimson menpo mask, nodowa
#      throat guard, crimson & indigo laced o-sode shields, okegawa-do & kusazuri
#    - 2-tier Katanakake sword stand (x=29..45, y=31..58) with Katana & Wakizashi
# =============================================================================
def build_gusoku_samurai_armor_stand(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(48, 64, ramps, allowed_rgb)
    c = cv.c

    # --- 4A. Shared 3/4 Tatami & Keyaki Display Plinth + Contact Shadow (y=48..62) ---
    cv.rect(5, 60, 46, 62, c("urushi", 0))
    cv.hline(6, 45, 62, c("urushi", 1))
    cv.rect(3, 48, 45, 60, c("keyaki", 0))
    cv.rect(4, 49, 44, 57, c("tatami", 3))
    for y in range(49, 58):
        for x in range(5, 44):
            if (x + y) % 3 == 0:
                cv.pset(x, y, c("tatami", 4 if y < 54 else 2))
    cv.hline(4, 44, 49, c("shu", 3))
    cv.hline(4, 44, 57, c("shu", 2))
    cv.hline(4, 44, 58, c("keyaki", 5))
    cv.hline(4, 44, 59, c("keyaki", 3))

    # --- 4B. 3/4 Yoroi-Bitsu Black-Lacquer Armor Chest (x=7..27, y=39..57) ---
    cv.rect(7, 39, 27, 43, c("urushi", 0))
    cv.rect(8, 40, 26, 42, c("urushi", 4))
    cv.hline(8, 26, 40, c("urushi", 6))
    cv.rect(7, 44, 27, 57, c("urushi", 0))
    cv.rect(8, 44, 23, 56, c("urushi", 2))
    cv.rect(24, 44, 26, 56, c("urushi", 1))
    cv.vline(9, 45, 55, c("urushi", 5))
    for cx_b in (8, 22):
        cv.pset(cx_b, 44, c("kinpaku", 7))
        cv.pset(cx_b, 56, c("kinpaku", 6))
    cv.rect(25, 48, 26, 51, c("tetsu", 4))
    # Geometric Gold Sun-Wheel Kamon on front of Yoroi-Bitsu (x=13..19, y=48..52 — ZERO text!)
    chest_kamon = [
        "..686..",
        ".62826.",
        "6288826",
        ".62826.",
        "..686..",
    ]
    cv.draw_glyph_map(
        13, 48, chest_kamon, {"2": c("urushi", 2), "6": c("kinpaku", 6), "8": c("kinpaku", 8)}
    )

    # Flanking Suneate Shin-Guards standing at front corners of chest (x=6..9 and x=22..25, y=44..55)
    for gx in (6, 22):
        for y in range(44, 55):
            cv.pset(gx, y, c("tetsu", 0))
            cv.pset(gx + 1, y, c("tetsu", 4 if y % 3 != 0 else 2))
            cv.pset(gx + 2, y, c("shu", 3) if y % 3 == 0 else c("urushi", 3))
            cv.pset(gx + 3, y, c("tetsu", 0))

    # --- 4C. Displayed Tosei-Gusoku Cuirass, O-Sode Shields, Kote & Kusazuri (y=16..43) ---
    # Wooden yoroi-kake central neck-post & Nodowa armored throat-guard bridging kabuto to cuirass (y=16..18)
    cv.rect(14, 16, 20, 18, c("urushi", 0))
    cv.hline(15, 19, 16, c("hinoki", 5))
    cv.hline(14, 20, 17, c("shu", 3))
    cv.hline(15, 19, 18, c("kinpaku", 7))

    # Splayed 4-Tasset Kusazuri Skirt (x=8..26, y=32..42) laced in alternating crimson & indigo
    for ty in range(32, 43):
        dy = ty - 32
        spread = dy // 3
        xa = 9 - spread
        xb = 25 + spread
        for x in range(xa, xb + 1):
            if x in (xa, xb, 13, 17, 21):
                cv.pset(x, ty, c("urushi", 0))
            elif dy % 3 == 0:
                cv.pset(x, ty, c("urushi", 5 if x < 17 else 3))
            elif dy % 3 == 1:
                cv.pset(x, ty, c("shu", 4 if x < 17 else 3))
            else:
                cv.pset(x, ty, c("kachi", 3 if x < 17 else 2))
        if ty == 42:
            for x in range(xa + 1, xb):
                if x not in (13, 17, 21):
                    cv.pset(x, ty, c("kinpaku", 6))

    # Hinged Black-Lacquer Okegawa-Do Cuirass (x=10..24, y=18..31)
    for y in range(18, 32):
        for x in range(10, 25):
            if x in (10, 24) or y in (18, 31):
                cv.pset(x, y, c("urushi", 0))
            elif y % 3 == 0:
                cv.pset(x, y, c("kinpaku", 6 if x <= 16 else 3))
            else:
                tone = 6 if x in (13, 14) else (4 if x <= 17 else (2 if x <= 21 else 1))
                cv.pset(x, y, c("urushi", tone))
    # Crimson silk Agemaki bow knot & gilded Watagami shoulder straps
    cv.pset(12, 19, c("kinpaku", 7))
    cv.pset(22, 19, c("kinpaku", 6))
    cv.hline(15, 19, 21, c("shu", 4))
    cv.pset(17, 22, c("kinpaku", 8))
    cv.pset(16, 23, c("shu", 3))
    cv.pset(18, 23, c("shu", 3))

    # Large Curved O-Sode Shoulder Shields (Left x=4..10, Right x=24..30, y=18..30) + Kote Armored Sleeves
    for sx0, sx1, is_left in ((4, 10, True), (24, 30, False)):
        for y in range(18, 31):
            row_mod = (y - 18) % 3
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1) or y in (18, 30):
                    cv.pset(x, y, c("urushi", 0))
                elif y == 19:
                    cv.pset(x, y, c("kinpaku", 7 if is_left else 5))
                elif row_mod == 0:
                    cv.pset(x, y, c("shu", 4 if is_left else 3))
                elif row_mod == 1:
                    cv.pset(x, y, c("kachi", 4 if is_left else 2))
                else:
                    cv.pset(x, y, c("urushi", 4 if is_left else 2))
        # Chainmail & splint-iron Kote sleeve cuffs hanging beneath O-Sode (y=31..35)
        kx0 = sx0 + 1 if is_left else sx0 + 2
        cv.rect(kx0, 31, kx0 + 3, 35, c("tetsu", 0))
        cv.rect(kx0 + 1, 31, kx0 + 2, 34, c("tetsu", 4 if is_left else 3))
        cv.pset(kx0 + 1, 33, c("kachi", 3))

    # --- 4D. Horned Suji-Kabuto Helmet & Crimson Menpo Mask (x=9..25, y=3..16) ---
    kabuto_rows = [
        ".87..........78.",
        "876..........678",
        "875..........578",
        ".865...00...568.",
        "..865.0430.568..",
        "...8705432078...",
        "....05488320....",
        "...0454883210...",
        "..035543322110..",
        ".0RR44433222RR0.",
        "0kRRR0mRRm0bbbk0",
        "0kkkk0RRRR0bbbb0",
        ".0RRRR0220RRRR0.",
        "..0kkkkRRbbbb0..",
    ]
    kabuto_leg = {
        "0": c("tetsu", 0),
        "1": c("tetsu", 1),
        "2": c("tetsu", 2),
        "3": c("tetsu", 3),
        "4": c("tetsu", 4),
        "5": c("tetsu", 5),
        "6": c("kinpaku", 5),
        "7": c("kinpaku", 7),
        "8": c("kinpaku", 8),
        "R": c("shu", 3),
        "m": c("kinpaku", 8),
        "k": c("kachi", 3),
        "b": c("kachi", 2),
    }
    cv.draw_glyph_map(9, 3, kabuto_rows, kabuto_leg)

    # --- 4E. Two-Tier Black-Lacquer Katanakake Sword Stand (x=29..45, y=31..57) ---
    cv.rect(31, 53, 43, 56, c("urushi", 1))
    cv.hline(32, 42, 53, c("urushi", 5))
    cv.pset(37, 54, c("kinpaku", 7))
    for ux in (33, 41):
        cv.vline(ux, 33, 53, c("urushi", 4))
        cv.vline(ux + 1, 33, 53, c("urushi", 0))
        cv.pset(ux, 32, c("kinpaku", 7))
    cv.hline(34, 41, 48, c("urushi", 3))

    # Upper Sword: Curved Long Uchigatana (edge up, tsuka hilt on left x=29..34, saya x=35..44)
    katana_pts = [
        (29, 36, "kachi", 4), (30, 36, "washi", 5), (31, 36, "kachi", 3),
        (32, 37, "washi", 5), (33, 37, "kachi", 3),
        (34, 36, "kinpaku", 8), (34, 37, "kinpaku", 7), (34, 38, "kinpaku", 5),
        (35, 37, "shu", 4),
        (36, 37, "urushi", 5), (37, 37, "urushi", 6), (38, 37, "urushi", 5),
        (39, 37, "urushi", 4), (40, 36, "urushi", 5), (41, 36, "urushi", 4),
        (42, 36, "urushi", 5), (43, 35, "urushi", 4), (44, 35, "kinpaku", 7),
    ]
    for kx, ky, rmp, idx in katana_pts:
        cv.pset(kx, ky, c(rmp, idx))
        cv.pset(kx, ky + 1, c("urushi", 0))
    cv.vline(37, 38, 41, c("shu", 4))
    cv.pset(36, 42, c("shu", 3))

    # Lower Sword: Companion Wakizashi (x=31..42, y=41..44)
    wakizashi_pts = [
        (31, 42, "kachi", 4), (32, 42, "washi", 5), (33, 43, "kachi", 3),
        (34, 42, "kinpaku", 7), (34, 43, "kinpaku", 6),
        (35, 43, "urushi", 5), (36, 43, "urushi", 6), (37, 43, "urushi", 4),
        (38, 43, "urushi", 4), (39, 42, "urushi", 5), (40, 42, "urushi", 4),
        (41, 42, "urushi", 3), (42, 41, "kinpaku", 6),
    ]
    for kx, ky, rmp, idx in wakizashi_pts:
        cv.pset(kx, ky, c(rmp, idx))
        cv.pset(kx, ky + 1, c("urushi", 0))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 5. se-f18-in-kinbyobu-tiger-pine-screen.png (80x48, 5x3 — 6-Panel Kinbyobu)
#    6-Panel Gold-Leaf Folding Screen in 3/4 accordion zigzag (`/\ /\ /\`):
#    - Black-lacquer frame with 3/4 top bevels, gilded brass corner kanagu & hinges
#    - Continuous Kano-school panorama across all 6 gold-leaf panels (ZERO text!):
#      Panels 0-2: Sumi crag & gnarled ancient Japanese pine sweeping rightwards
#      Panels 3-5: Crouching tawny-gold & sumi-striped Tiger + emerald bamboo culms
# =============================================================================
def build_kinbyobu_tiger_pine_screen(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(80, 48, ramps, allowed_rgb)
    c = cv.c

    def panel_y_shift(x: int) -> tuple[int, int, bool]:
        """Return (panel_index 0..5, top_y 4..7, is_sunlit_forward_panel) for x in 4..75."""
        p = (x - 4) // 12
        lx = (x - 4) % 12
        if p % 2 == 0:
            dy = 3 - (lx * 3) // 11
            return p, 4 + dy, False
        dy = (lx * 3) // 11
        return p, 4 + dy, True

    # --- 5A. Watertight Zigzag 3/4 Floor Contact Shadow (ZERO 1px pinholes!) ---
    for x in range(4, 76):
        _, yt, _ = panel_y_shift(x)
        yb = yt + 35
        cv.vline(x, yb, yb + 2, c("urushi", 0))
        cv.vline(x + 1, yb, yb + 2, c("urushi", 0))
        cv.pset(x + 1, yb + 2, c("urushi", 1))

    # --- 5B. 6 Hinged Panels: Black-Lacquer Frame, Indigo Brocade Mat & Kinpaku Gold Foil ---
    for x in range(4, 76):
        p, yt, sunlit = panel_y_shift(x)
        yb = yt + 35
        lx = (x - 4) % 12
        is_outer_edge = x in (4, 75)
        is_fold_seam = lx in (0, 11)

        # 3/4 Top Bevel of Black-Lacquer Byobu Frame (yt-1 .. yt+1)
        cv.pset(x, yt - 1, c("urushi", 0))
        if lx in (0, 1, 10, 11):
            cv.pset(x, yt, c("kinpaku", 8 if sunlit else 6))
            cv.pset(x, yt + 1, c("kinpaku", 5))
        else:
            cv.pset(x, yt, c("urushi", 6 if sunlit else 4))
            cv.pset(x, yt + 1, c("urushi", 2))

        # Vertical interior span of panel
        for y in range(yt + 2, yb - 1):
            rel_y = y - (yt + 2)
            if is_outer_edge:
                col = c("urushi", 0)
            elif x in (5, 74):
                col = c("urushi", 4 if x == 5 else 2)
            elif is_fold_seam:
                if rel_y in (7, 17, 26):
                    col = c("kinpaku", 7 if sunlit else 5)
                else:
                    col = c("urushi", 1 if lx == 11 else 3)
            elif rel_y in (0, 31):
                col = c("shu", 2)
            else:
                foil_h = hnoise(p * 5 + lx // 4, rel_y // 5, 509)
                if sunlit:
                    idx = 7 if foil_h > 175 else (6 if foil_h > 65 else 5)
                else:
                    idx = 5 if foil_h > 170 else (4 if foil_h > 60 else 3)
                # Suyari-gasumi horizontal scalloped golden mist bands
                if rel_y in (1, 2) and ((x + rel_y) % 9) < 6:
                    idx = min(8, idx + 1)
                elif rel_y in (29, 30) and ((x * 2 + rel_y) % 8) < 5:
                    idx = max(2, idx - 1)
                col = c("kinpaku", idx)
            cv.pset(x, y, col)

        # Bottom Black-Lacquer Frame Rail & Brass Shoe Kanagu (yb-1 .. yb)
        if lx in (0, 1, 10, 11):
            cv.pset(x, yb - 1, c("kinpaku", 6 if sunlit else 4))
        else:
            cv.pset(x, yb - 1, c("urushi", 3 if sunlit else 2))
        cv.pset(x, yb, c("urushi", 0))

    def paint_on_screen(x: int, y: int, col: RGBA) -> None:
        """Paint Kano artwork strictly inside gold-leaf interior field while preserving fold seams."""
        if not (6 <= x <= 73):
            return
        _, yt, _ = panel_y_shift(x)
        lx = (x - 4) % 12
        if lx in (0, 11):
            return
        if (yt + 3) <= y <= (yt + 32):
            cv.pset(x, y, col)

    # --- 5C. Panels 0-2 (x=6..38): Craggy Sumi Rock & Gnarled Kano-School Pine ---
    for x in range(6, 25):
        rock_top = 31 - int(3 * math.sin((x - 6) * 0.3))
        for y in range(rock_top, 39):
            rk = hnoise(x, y, 523)
            rcol = c("matsu", 2) if (y == rock_top and rk > 120) else c("urushi", 3 if rk > 110 else 1)
            paint_on_screen(x, y, rcol)

    byobu_pine = [
        (16, 33, 2), (17, 30, 2), (18, 27, 2), (19, 24, 2), (21, 21, 2),
        (24, 19, 2), (27, 18, 2), (31, 17, 2), (35, 17, 2), (39, 18, 1),
        (43, 19, 1), (15, 23, 1), (12, 20, 1), (9, 18, 1),
    ]
    for tx, ty, rad in byobu_pine:
        for dy in range(-1, rad + 1):
            for dx in range(-rad, rad + 1):
                bcol = c("keyaki", 5 if dy < 0 else (3 if dy == 0 else 1))
                paint_on_screen(tx + dx, ty + dy, bcol)

    for cx, cy, rx, ry in (
        (10, 16, 4, 2),
        (18, 16, 5, 2),
        (26, 14, 5, 2),
        (34, 14, 5, 2),
        (43, 16, 4, 2),
        (23, 22, 4, 2),
    ):
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if dx * dx * ry * ry + dy * dy * rx * rx <= rx * rx * ry * ry:
                    tone = 5 if dy < 0 else (3 if dy == 0 else 1)
                    paint_on_screen(cx + dx, cy + dy, c("matsu", tone))

    # --- 5D. Panels 3-5 (x=41..73): Crouching Kano Tiger & Swaying Emerald Bamboo ---
    for x in range(41, 74):
        for y in range(35, 39):
            paint_on_screen(x, y, c("keyaki", 3 if y == 35 else 1))

    # Sculpted Crouching Kano Tiger facing left toward the pine (x=41..66, y=24..35)
    tiger_rows = [
        ".....................070..",
        "....................080...",
        "...080..080.........070...",
        "..087887870.........080...",
        ".08E07807878078780..070...",
        ".0WW808708780878780080....",
        "..0WW88707870787087870....",
        ".078W7887887887870870.....",
        "0870W77WWWWW778707870.....",
        "0WW0070.....0780..0WW0....",
    ]
    tiger_leg = {
        "0": c("urushi", 0),
        "7": c("kinpaku", 5),
        "8": c("kinpaku", 7),
        "W": c("washi", 6),
        "E": c("shu", 6),
    }
    for dy, row in enumerate(tiger_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                paint_on_screen(41 + dx, 25 + dy, tiger_leg[ch])

    # Slender Emerald Bamboo Culms & Sharp Leaf Sprays on Panel 5 (x=66..73, y=10..35)
    for bx_c, lean in ((68, 0), (71, 1)):
        for y in range(11, 35):
            px = bx_c + ((35 - y) // 9) * lean
            col = c("matsu", 1 if (y % 5 == 0) else 4)
            paint_on_screen(px, y, col)
    for lx_b, ly_b in ((66, 13), (70, 15), (67, 20), (71, 22), (66, 27)):
        paint_on_screen(lx_b, ly_b, c("matsu", 5))
        paint_on_screen(lx_b - 1, ly_b + 1, c("matsu", 4))
        paint_on_screen(lx_b + 1, ly_b + 1, c("matsu", 3))

    # --- 5E. Kano-School Moriage Raised Gold-Cloud Bands & Mossy Ledge Accents ---
    cloud_bands = [
        (46, 11, 8),
        (48, 12, 10),
        (56, 14, 7),
        (58, 15, 6),
        (29, 28, 8),
        (31, 29, 7),
    ]
    for cx_b, cy_b, span in cloud_bands:
        for dx in range(span):
            paint_on_screen(cx_b + dx, cy_b, c("kinpaku", 8 if dx % 3 != 0 else 7))
    # Emerald moss tufts along the rocky tiger ledge (Panels 3-5)
    for mx_t, my_t in ((43, 35), (50, 35), (59, 35), (69, 35)):
        paint_on_screen(mx_t, my_t, c("matsu", 4))
        paint_on_screen(mx_t + 1, my_t, c("matsu", 3))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# 6. se-f18-in-chado-irori-hearth-set.png (64x48, 4x3 — Chado Irori Hearth Set)
#    - Square sunken Keyaki & Granite-trimmed Irori floor hearth (x=15..48, y=15..44)
#      with raked white-grey ash bed, iron gotoku trivet & glowing sumi embers
#    - Overhead bamboo Jizai-Kagi pothook with carved vermilion/keyaki Koi fish lever
#      suspending a hobnail cast-iron Chagama tea kettle steaming over the coals
#    - Left indigo Zabuton & upper-right crimson Zabuton floor cushions
#    - Foreground-right lacquer Chado tea tray with frothy green Matcha Chawan,
#      crimson Natsume caddy, bamboo Chasen whisk + front-left Sumitori basket
# =============================================================================
def build_chado_irori_hearth_set(
    ramps: dict[str, list[RGBA]], allowed_rgb: set[tuple[int, int, int]]
) -> PixelCanvas:
    cv = PixelCanvas(64, 48, ramps, allowed_rgb)
    c = cv.c

    # --- 6A. Contact Shadows under Cushions, Hearth, Basket & Tea Tray ---
    cv.rect(16, 43, 49, 45, c("urushi", 0))
    cv.rect(3, 34, 15, 36, c("urushi", 0))
    cv.rect(50, 26, 62, 28, c("urushi", 0))
    cv.rect(45, 44, 62, 46, c("urushi", 0))
    cv.rect(4, 44, 14, 46, c("urushi", 0))

    # --- 6B. Two Plump 3/4 Square Zabuton Floor Cushions (Indigo Left & Crimson Upper-Right) ---
    # Left Kachi-Indigo Silk Zabuton (x=2..14, y=22..34) with 3/4 front thickness & stitch tuft
    cv.rect(2, 22, 14, 34, c("kachi", 0))
    for y in range(23, 34):
        for x in range(3, 14):
            if y >= 32:
                tone = 1
            elif y <= 26 and x <= 10:
                tone = 4
            else:
                tone = 3 if (x + y) % 5 != 0 else 2
            cv.pset(x, y, c("kachi", tone))
    cv.pset(8, 27, c("washi", 6))
    cv.pset(3, 23, c("kinpaku", 7))
    cv.pset(13, 23, c("kinpaku", 6))
    cv.pset(3, 31, c("kinpaku", 6))
    cv.pset(13, 31, c("kinpaku", 5))

    # Upper-Right Crimson Silk Zabuton (x=49..61, y=15..26)
    cv.rect(49, 15, 61, 26, c("shu", 0))
    for y in range(16, 26):
        for x in range(50, 61):
            if y >= 24:
                tone = 1
            elif y <= 19 and x <= 57:
                tone = 4
            else:
                tone = 3 if (x + y) % 5 != 0 else 2
            cv.pset(x, y, c("shu", tone))
    cv.pset(55, 20, c("kinpaku", 8))
    cv.pset(50, 16, c("kinpaku", 7))
    cv.pset(60, 16, c("kinpaku", 6))
    cv.pset(50, 23, c("kinpaku", 6))
    cv.pset(60, 23, c("kinpaku", 5))

    # --- 6C. Square Sunken Stone- & Keyaki-Trimmed Irori Floor Hearth (x=15..48, y=15..43) ---
    cv.rect(15, 15, 48, 43, c("keyaki", 0))
    for y in range(16, 40):
        for x in range(16, 48):
            if (x - 16 == y - 16 and x < 20) or (47 - x == y - 16 and x > 43):
                cv.pset(x, y, c("keyaki", 2))
            elif (x - 16 == 39 - y and x < 20) or (47 - x == 39 - y and x > 43):
                cv.pset(x, y, c("keyaki", 2))
            else:
                gr = hnoise(x // 3, y // 3, 601)
                cv.pset(x, y, c("keyaki", 6 if (y <= 18 or x <= 18 or gr > 195) else 5))
    cv.hline(16, 47, 40, c("keyaki", 6))
    cv.hline(16, 47, 41, c("keyaki", 4))
    cv.hline(16, 47, 42, c("keyaki", 2))

    # Inner Dressed Granite Stone Curb & 3/4 Sunken North Drop Wall (x=19..44, y=18..38)
    cv.rect(19, 18, 44, 38, c("stone", 0))
    for y in range(19, 38):
        for x in range(20, 44):
            if y == 19 or x == 20 or x == 43 or y == 37:
                joint = (x in (27, 35)) or (y in (25, 31))
                cv.pset(x, y, c("stone", 2 if joint else (6 if y == 19 or x == 20 else 4)))
            elif y in (20, 21):
                cv.pset(x, y, c("stone", 1 if (x % 6 == 0) else 2))

    # Raked Fine Grey-White Hearth Ash Bed (Hai, x=21..42, y=22..36)
    for y in range(22, 37):
        for x in range(21, 43):
            d2 = (x - 31.5) ** 2 + (y - 31.0) ** 2
            if d2 <= 14:
                cv.pset(x, y, c("shu", 6 if d2 <= 4 else 4))
            elif d2 <= 26:
                cv.pset(x, y, c("kinpaku", 5 if (y % 2 == 0) else 2))
            else:
                cv.pset(x, y, c("kinari", 4 if (y % 2 == 0) else 2))

    # Incandescent Binchotan Oak Charcoal Logs, Iron Gotoku Trivet Legs & Live Coals
    ember_rows = [
        "..T06960T..",
        "..0296920..",
        ".026999620.",
        "..0690960..",
        "...T464T...",
    ]
    ember_leg = {
        "T": c("tetsu", 1),
        "0": c("urushi", 0),
        "2": c("urushi", 2),
        "4": c("shu", 2),
        "6": c("shu", 4),
        "9": c("shu", 6),
    }
    cv.draw_glyph_map(26, 30, ember_rows, ember_leg)

    # Iron Hori-Bashi Ash Tongs resting neatly on right ash bed (x=38..41, y=25..34)
    cv.vline(39, 25, 33, c("tetsu", 3))
    cv.vline(40, 25, 33, c("tetsu", 1))
    cv.hline(39, 40, 25, c("kinpaku", 6))

    # --- 6D. Cast-Iron Chagama Tea Kettle (x=26..37, y=21..30) & Bamboo Jizai-Kagi Fish Hook ---
    chagama_rows = [
        "...04440...",
        "..04...40..",
        "..0.0B0.0..",
        ".034bbb420.",
        "S4543434210",
        ".0434343210",
        ".0343432210",
        "..0EEEEE10.",
        "...00000...",
    ]
    chagama_leg = {
        "0": c("tetsu", 0),
        "1": c("tetsu", 1),
        "2": c("tetsu", 2),
        "3": c("tetsu", 3),
        "4": c("tetsu", 4),
        "5": c("tetsu", 5),
        "S": c("tetsu", 5),
        "B": c("kinpaku", 7),
        "b": c("hinoki", 5),
        "E": c("kinpaku", 5),
    }
    cv.draw_glyph_map(26, 21, chagama_rows, chagama_leg)

    # Overhead Golden Bamboo Jizai-Kagi Tube & Carved Vermilion-Keyaki Koi Fish Lever (y=1..20)
    for y in range(1, 16):
        cv.pset(31, y, c("hinoki", 2 if y % 5 == 0 else 7))
        cv.pset(32, y, c("hinoki", 0 if y % 5 == 0 else 5))
    cv.vline(31, 16, 20, c("tetsu", 4))
    cv.line(32, 4, 37, 10, c("hinoki", 4))
    jizai_fish = [
        "...05650...05",
        ".056776540065",
        "06W7665543650",
        ".045544320040",
        "...03320...00",
    ]
    fish_leg = {
        "0": c("keyaki", 0),
        "2": c("shu", 1),
        "3": c("shu", 2),
        "4": c("shu", 3),
        "5": c("shu", 4),
        "6": c("kinpaku", 5),
        "7": c("kinpaku", 7),
        "W": c("washi", 6),
    }
    cv.draw_glyph_map(26, 9, jizai_fish, fish_leg)

    # Curling White Tea-Steam Wisps rising from kettle spout (x=23..25, y=17..23)
    for sx_s, sy_s, scol in (
        (25, 23, c("washi", 5)),
        (24, 21, c("washi", 6)),
        (24, 19, c("washi", 4)),
        (25, 17, c("washi", 5)),
    ):
        cv.pset(sx_s, sy_s, scol)

    # --- 6E. Foreground-Right Black-Lacquer Chado Tea Tray with Chawan, Natsume & Chasen ---
    cv.rect(44, 31, 61, 44, c("urushi", 0))
    cv.rect(45, 32, 60, 42, c("urushi", 2))
    cv.hline(45, 60, 32, c("urushi", 5))
    cv.vline(45, 32, 42, c("urushi", 4))
    cv.hline(45, 60, 43, c("shu", 2))

    # Raku Glazed Matcha Bowl (Chawan, x=46..52, y=34..38) filled with frothy emerald Matcha!
    chawan_rows = [
        ".046640",
        "04GGGG2",
        "03GgGG1",
        ".033210",
        "..0210.",
    ]
    cv.draw_glyph_map(
        46,
        34,
        chawan_rows,
        {
            "0": c("urushi", 0),
            "1": c("urushi", 2),
            "2": c("keyaki", 3),
            "3": c("keyaki", 4),
            "4": c("keyaki", 5),
            "6": c("keyaki", 6),
            "G": c("matsu", 6),
            "g": c("tatami", 5),
        },
    )

    # Golden Bamboo Tea Whisk (Chasen, x=55..59, y=33..38) + Crimson Natsume Tea Caddy + Chashaku
    chasen_rows = [
        ".787.",
        "68786",
        "67676",
        ".565.",
        ".040.",
        ".050.",
    ]
    cv.draw_glyph_map(
        55,
        33,
        chasen_rows,
        {
            "0": c("hinoki", 0),
            "4": c("urushi", 2),
            "5": c("hinoki", 5),
            "6": c("hinoki", 6),
            "7": c("hinoki", 7),
            "8": c("kinpaku", 8),
        },
    )
    # Small vermilion-gold Natsume matcha caddy (x=53..55, y=39..41) & bamboo scoop
    cv.rect(54, 39, 56, 41, c("shu", 3))
    cv.pset(55, 39, c("kinpaku", 7))
    cv.hline(47, 52, 41, c("hinoki", 6))
    cv.pset(47, 41, c("hinoki", 7))

    # --- 6F. Foreground-Left Woven Bamboo Sumitori Charcoal Basket & Feather Duster ---
    cv.rect(3, 37, 13, 44, c("keyaki", 0))
    for y in range(38, 44):
        for x in range(4, 13):
            cv.pset(x, y, c("hinoki", 5 if (x + y) % 2 == 0 else 3))
    cv.rect(5, 36, 9, 38, c("urushi", 1))
    cv.pset(6, 36, c("urushi", 5))
    cv.pset(8, 36, c("urushi", 4))
    cv.hline(9, 12, 37, c("washi", 6))
    cv.hline(10, 12, 38, c("washi", 5))

    cv.assert_locked_invariants(require_opaque=False)
    return cv


# =============================================================================
# Metadata & CLI Entry Point — Stage in TemporaryDirectory, Verify, Emit PNGs & Meta
# =============================================================================
BUILDERS = [
    ("se-f18-in-wall-shoin-fusuma.png", build_wall_shoin_fusuma, True),
    ("se-f18-in-wall-machiya-shoji.png", build_wall_machiya_shoji, True),
    ("se-f18-in-daimyo-aibiki-dais.png", build_daimyo_aibiki_dais, False),
    ("se-f18-in-gusoku-samurai-armor-stand.png", build_gusoku_samurai_armor_stand, False),
    ("se-f18-in-kinbyobu-tiger-pine-screen.png", build_kinbyobu_tiger_pine_screen, False),
    ("se-f18-in-chado-irori-hearth-set.png", build_chado_irori_hearth_set, False),
]

META_F71 = [
    {
        "id": "se-f18-in-wall-shoin-fusuma",
        "name": "다이묘 성곽 쇼인 알현실 금박 노송·백학 후스마 실내 벽체",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": [
            "sengoku-edo",
            "sengoku",
            "edo",
            "interior",
            "wall",
            "shoin",
            "fusuma",
            "kinpaku",
            "pine",
            "crane",
            "seamless",
        ],
        "description": "금장 쿠기카쿠시 못가리개를 박은 3/4 노송나무(히노키) 상단 인방보와 구름 투조 란마(欄間) 교창 아래 흑옻칠 가모이·시키이 미닫이 홈틀을 두고, 가노파 화풍의 푸른 노송과 단정학 두 마리를 무문자로 그려 넣은 금박 후스마 미닫이문 2짝을 배치한 좌우 심리스 쇼인 알현실 벽체.",
    },
    {
        "id": "se-f18-in-wall-machiya-shoji",
        "name": "에도 마치야·다실 백색 와시 쇼지 창호·후지산 도코노마 실내 벽체",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": [
            "sengoku-edo",
            "edo",
            "interior",
            "wall",
            "machiya",
            "tearoom",
            "shoji",
            "tokonoma",
            "mount-fuji",
            "andon",
            "seamless",
        ],
        "description": "그을린 대나무 하지막창(下地窓)과 주라쿠 황토 상단벽 아래 은은한 댓잎 그림자가 비치는 순백 와시(和紙) 쇼지 격자 미닫이문과 옹이 결 도코바시라 기둥을 세우고, 우측 오목한 도코노마 감실 안에 무문자 수묵 후지산·일출 족자와 동백 화병·사각 종이 안돈(行灯)을 배치한 좌우 심리스 실내 벽체.",
    },
    {
        "id": "se-f18-in-daimyo-aibiki-dais",
        "name": "다이묘 알현 다다미 상단 좌대·아이비키 교의·군바이·가몬 군기대",
        "type": "furniture",
        "w": 4,
        "h": 3,
        "tags": [
            "sengoku-edo",
            "sengoku",
            "edo",
            "interior",
            "furniture",
            "daimyo",
            "tatami",
            "aibiki",
            "kyosoku",
            "gunbai",
            "kamon",
        ],
        "description": "적금 비단 다다미베리 테두리와 흑칠 금구 기단을 두른 3/4 조단(上段) 다다미 연단 위로 접이식 아이비키 진중 교의, 곡선 흑옻칠 팔걸이 교소쿠(脇息), 흑칠 삼보 위 황금 군바이 지휘 부채를 갖추고 좌우에 무문자 황금 마름모 가몬(家紋) 남색 비단 실내 군기대를 세운 다이묘 알현 좌대.",
    },
    {
        "id": "se-f18-in-gusoku-samurai-armor-stand",
        "name": "전국 도세이구소쿠 사무라이 갑주 장식대·요로이비쓰 함·카타나카케",
        "type": "furniture",
        "w": 3,
        "h": 4,
        "tags": [
            "sengoku-edo",
            "sengoku",
            "edo",
            "interior",
            "furniture",
            "armor",
            "gusoku",
            "kabuto",
            "katana",
            "samurai",
        ],
        "description": "기하학 황금 태양륜 가몬이 새겨진 흑칠 요로이비쓰(鎧櫃) 갑주함 위로 웅장한 황금 쿠와가타 뿔 장식 스지카부토 투구·주홍 멘포 안면구·노도와 목가리개·진홍/남색 비단 오도시 오소데 견갑과 오케가와도 동갑을 거치하고, 우측에 우치가타나·와키자시 대소도를 얹은 2단 흑칠 카타나카케 도검걸이를 결합한 무가 갑주 장식대.",
    },
    {
        "id": "se-f18-in-kinbyobu-tiger-pine-screen",
        "name": "가노파 노송·맹호도 6폭 금박 병풍 (킨뵤부)",
        "type": "furniture",
        "w": 5,
        "h": 3,
        "tags": [
            "sengoku-edo",
            "sengoku",
            "edo",
            "interior",
            "furniture",
            "screen",
            "folding-screen",
            "kinbyobu",
            "tiger",
            "pine",
        ],
        "description": "황금 모서리 금구와 경첩을 박은 3/4 지그재그 흑옻칠 6폭 병풍 틀 안에 눈부신 금박(金箔) 바탕과 구름 안개 위로 수묵 기암절벽에서 뻗어 나온 천년 노송과 푸른 대나무 숲에 몸을 낮춘 줄무늬 맹호를 무문자 파노라마로 역동감 있게 그려낸 6폭 금병풍.",
    },
    {
        "id": "se-f18-in-chado-irori-hearth-set",
        "name": "다도 이로리 화로·지자이카기 물고기 걸이·무쇠 차가마·말차 다구 세트",
        "type": "furniture",
        "w": 4,
        "h": 3,
        "tags": [
            "sengoku-edo",
            "edo",
            "interior",
            "furniture",
            "irori",
            "hearth",
            "chagama",
            "matcha",
            "tea-ceremony",
            "zabuton",
        ],
        "description": "느티나무와 화강석 테두리로 마감한 3/4 사각 바닥 이로리 화로와 붉게 타오르는 비장탄 숯불·삼발이 고토쿠 위로 조각 목제 잉어 추 달린 대나무 지자이카기(自在鉤)에 무쇠 아라레 차가마 솥을 걸어 김을 피워 올리고, 좌우 남색·진홍 비단 자부톤 방석과 거품 낸 말차 다완·나쓰메 차통·대나무 차센 솔·숯바구니를 함께 구성한 다도 화로 세트.",
    },
]


def verify_staged_png(
    png_path: Path,
    pal_obj,
    allowed_rgb: set[tuple[int, int, int]],
    require_opaque: bool = False,
) -> dict[str, int]:
    res = verify_sprite(png_path, pal_obj, forbid_pure_black=True)
    if not res.ok:
        raise AssertionError(
            f"{png_path.name} failed verify_sprite: pv={res.palette_violations}, "
            f"av={res.alpha_violations}, black={res.pure_black_pixels}, errors={res.errors}"
        )
    with Image.open(png_path) as im:
        rgba = im.convert("RGBA")
        w, h = rgba.size
        pxs = (
            list(rgba.get_flattened_data())
            if hasattr(rgba, "get_flattened_data")
            else list(rgba.getdata())
        )
    transparent = sum(1 for _, _, _, a in pxs if a == 0)
    if require_opaque and transparent != 0:
        raise AssertionError(
            f"{png_path.name}: expected 100% opaque wall, found {transparent} transparent px"
        )
    for r, g, b, a in pxs:
        if a != 0 and (r, g, b) not in allowed_rgb:
            raise AssertionError(f"{png_path.name}: unlocked RGB {(r, g, b)}")
    return {
        "w": w,
        "h": h,
        "pv": res.palette_violations,
        "av": res.alpha_violations,
        "pure_black": res.pure_black_pixels,
        "transparent": transparent,
    }


def main() -> int:
    default_palette = ROOT / "harness" / "object-gen-v2" / "palettes" / "sengoku-edo.json"
    default_pieces = ROOT / "tiledata" / "sengoku-edo" / "ogv2-f180" / "pieces"
    default_meta = ROOT / "tiledata" / "sengoku-edo" / "ogv2-f180" / "meta_f71.json"

    ap = argparse.ArgumentParser(
        description="Generate F71 Sengoku-Edo Seamless Indoor Walls & Castle Audience Interiors A (6 Gold PNGs)"
    )
    ap.add_argument("--palette", type=Path, default=default_palette, help="Path to sengoku-edo.json")
    ap.add_argument("--out-dir", type=Path, default=default_pieces, help="Final 1x PNG destination directory")
    ap.add_argument("--meta-path", type=Path, default=default_meta, help="Path to write meta_f71.json")
    ap.add_argument("--preview-dir", type=Path, default=None, help="Optional directory to write 4x nearest previews")
    args = ap.parse_args()

    ramps, allowed_rgb = load_sengoku_ramps(args.palette)
    pal_obj = load_palette(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.preview_dir is not None:
        args.preview_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f71_sengoku_") as tmp:
        stage_dir = Path(tmp)
        for filename, builder_fn, req_opaque in BUILDERS:
            canvas = builder_fn(ramps, allowed_rgb)
            staged_png = stage_dir / filename
            canvas.save(staged_png, also_x4=(args.preview_dir is not None), require_opaque=req_opaque)
            stats = verify_staged_png(staged_png, pal_obj, allowed_rgb, require_opaque=req_opaque)
            shutil.copy2(staged_png, args.out_dir / filename)

            if args.preview_dir is not None:
                staged_x4 = stage_dir / (staged_png.stem + "-x4.png")
                shutil.copy2(staged_x4, args.preview_dir / staged_x4.name)
                if req_opaque:
                    with Image.open(staged_png) as im1:
                        tiled = Image.new("RGBA", (im1.width * 2, im1.height))
                        tiled.paste(im1, (0, 0))
                        tiled.paste(im1, (im1.width, 0))
                        tiled_x4 = tiled.resize(
                            (tiled.width * 4, tiled.height * 4),
                            resample=Image.Resampling.NEAREST,
                        )
                        tiled_x4.save(args.preview_dir / (staged_png.stem + "-seamless-x4.png"))

            print(
                f"OK {filename}: {stats['w']}x{stats['h']} "
                f"pv={stats['pv']} av={stats['av']} #000000={stats['pure_black']} "
                f"transparent={stats['transparent']}"
            )

    args.meta_path.parent.mkdir(parents=True, exist_ok=True)
    args.meta_path.write_text(json.dumps(META_F71, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {args.meta_path} ({len(META_F71)} items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
