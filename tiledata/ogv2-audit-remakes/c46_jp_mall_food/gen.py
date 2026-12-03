#!/usr/bin/env python3
"""1-pass object-gen-v2 pixel-art generator for c46_jp_mall_food.

Authors 8 `jp_city` Japanese shopping-mall food-court kiosks, cinema concession,
department-store fitting room & kissaten/izakaya shelves (16px-grid 3/4 top-down):
  1. jp-ogv2-in-ml-food-stall.png   (32x48, 2x3) - Mall food-court Ramen shop kiosk
  2. jp-ogv2-in-ml-food-stall-b.png (32x48, 2x3) - Mall food-court Donburi rice-bowl kiosk
  3. jp-ogv2-in-ml-food-stall-c.png (32x48, 2x3) - Mall food-court Crepe & Sweets kiosk
  4. jp-ogv2-in-ml-food-stall-d.png (32x48, 2x3) - Mall food-court Burger & Fries kiosk
  5. jp-ogv2-in-ml-concession.png   (32x48, 2x3) - Cinema/mall concession popper & soda bay
  6. jp-ogv2-in-ml-fitting-room.png (16x48, 1x3) - Apparel fitting room booth w/ ceiling light & curtain
  7. jp-ogv2-in-fd-bean-shelf.png   (32x32, 2x2) - Kissaten cafe 3/4 wooden coffee-bean jar shelf
  8. jp-ogv2-in-fd-sake-shelf.png   (32x32, 2x2) - Izakaya 3/4 cedar sake & shochu bottle shelf

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`),
binary alpha 0/255 (`av=0`), material-tinted contours, and ZERO `#000000`.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

CLEAR = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in palette ramp {name}: {s}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


RAMPS = load_ramps(PALETTE_PATH)


class Canvas:
    """Bounds-checked RGBA pixel canvas exclusively drawing fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = RAMPS[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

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

    def shadow(self, x: int, y: int, core: bool = True) -> None:
        """Opaque 2-tone ground contact shadow only on transparent pixels."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = self.c("ink", 0) if core else self.c("pavement", 0)

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# Shared Modular 3/4 Mall Kiosk Shell Helper (32x48)
# =============================================================================
def paint_kiosk_shadow_and_frame(
    cv: Canvas,
    post_ramp: str,
    side_ramp: str,
    recess_ramp: str = "darkwood",
    counter_top_ramp: str = "cedar",
    counter_edge_ramp: str = "wood",
) -> None:
    """Paints grounded 3/4 mall kiosk floor shadow, recessed kitchen pass-through,
    side structural pilasters, 3/4 right-side return depth, and 3/4 counter slab.
    Each stall customizes canopy (y=1..14), backlit menu (y=14..19), counter props,
    and lower counter front (y=32..44).
    """
    c = cv.c

    # 1. Ground contact shadow (shifted right & down, y=44..46, x=2..30)
    for x in range(3, 30):
        cv.shadow(x, 45, core=(4 <= x <= 28))
    for x in range(4, 29):
        cv.shadow(x, 46, core=False)
    for y in range(36, 46):
        cv.shadow(29, y, core=(y >= 41))
        if y >= 42:
            cv.shadow(30, y, core=False)

    # 2. Recessed kitchen interior pass-through (x=4..27, y=13..25)
    cv.rect(4, 13, 27, 25, c(recess_ramp, 0))
    cv.rect(5, 14, 26, 24, c(recess_ramp, 1))
    # Subtle rear tiled/paneled kitchen wall line
    cv.hline(5, 26, 21, c(recess_ramp, 2))
    cv.hline(5, 26, 23, c(recess_ramp, 0))

    # 3. Left & right structural pillars (x=2..3 and x=27..28, y=12..25) + 3/4 right side wall (x=29)
    cv.vline(2, 12, 25, c(post_ramp, 0))
    cv.vline(3, 12, 25, c(post_ramp, 4))
    cv.vline(27, 12, 25, c(post_ramp, 3))
    cv.vline(28, 12, 25, c(post_ramp, 1))
    # Visible 3/4 right return wall along kiosk depth
    cv.vline(29, 6, 43, c(side_ramp, 0))
    cv.vline(28, 32, 43, c(side_ramp, 1))

    # 4. Deep 3/4 Service Counter Ledge (x=1..29, y=25..31)
    cv.hline(2, 28, 25, c(counter_edge_ramp, 1))
    for y in range(26, 30):
        cv.set(1, y, c(counter_edge_ramp, 0))
        cv.set(29, y, c(counter_edge_ramp, 0))
        for x in range(2, 29):
            if y == 26:
                col = c(counter_top_ramp, 5) if x < 20 else c(counter_top_ramp, 4)
            elif y == 28 and x % 7 == 0:
                col = c(counter_top_ramp, 3)
            else:
                col = c(counter_top_ramp, 4) if x < 18 else c(counter_top_ramp, 3)
            cv.set(x, y, col)
    # Sunlit overhanging 3/4 front bullnose bevel & under-lip (y=30..31)
    cv.set(1, 30, c(counter_edge_ramp, 0))
    cv.hline(2, 19, 30, c(counter_top_ramp, 6))
    cv.hline(20, 28, 30, c(counter_top_ramp, 5))
    cv.set(29, 30, c(counter_edge_ramp, 0))
    cv.hline(1, 29, 31, c(counter_edge_ramp, 0))


# =============================================================================
# 1. jp-ogv2-in-ml-food-stall.png (32x48) — Ramen Shop Kiosk
# =============================================================================
def gen_ramen_stall() -> Path:
    cv = Canvas(32, 48)
    c = cv.c

    paint_kiosk_shadow_and_frame(
        cv,
        post_ramp="wood",
        side_ramp="darkwood",
        recess_ramp="darkwood",
        counter_top_ramp="cedar",
        counter_edge_ramp="darkwood",
    )

    # --- 1) 3/4 Sloped Hinoki Wood Canopy Top + Exhaust Hood (y=1..10) ---
    cv.hline(3, 27, 2, c("darkwood", 0))
    for y in range(3, 10):
        inset = 1 if y <= 4 else 0
        x0, x1 = 1 + inset, 28 - inset
        cv.set(x0, y, c("darkwood", 0))
        cv.set(x1, y, c("darkwood", 0))
        for x in range(x0 + 1, x1):
            plank_seam = (x - 2) % 5 == 0
            if y == 3:
                col = c("cedar", 6) if x < 18 else c("cedar", 5)
            elif y == 9:
                col = c("cedar", 6) if x < 20 else c("cedar", 5)
            elif plank_seam:
                col = c("wood", 3) if y < 7 else c("wood", 2)
            elif y in (5, 7):
                col = c("cedar", 4) if x < 17 else c("wood", 5)
            else:
                col = c("cedar", 5) if x < 19 else c("cedar", 4)
            cv.set(x, y, col)
    # 3/4 right canopy eave return
    cv.vline(29, 4, 10, c("wood", 1))
    cv.set(29, 3, c("darkwood", 0))

    # Stainless steam exhaust hood on left canopy roof (x=4..9, y=1..5)
    cv.hline(5, 8, 1, c("steel", 1))
    cv.rect(4, 2, 9, 4, c("steel", 3))
    cv.hline(5, 8, 2, c("steel", 5))
    cv.vline(5, 2, 4, c("steel", 5))
    cv.vline(9, 2, 5, c("kuro", 1))
    cv.hline(4, 9, 5, c("kuro", 1))

    # Crimson & cream rooftop Ramen crest board (x=12..21, y=1..5)
    cv.hline(13, 20, 1, c("red", 0))
    cv.rect(12, 2, 21, 4, c("red", 3))
    cv.hline(13, 20, 2, c("red", 4))
    cv.rect(14, 2, 19, 4, c("cream", 6))
    # Mini red ramen swirl/kanji mark on crest
    cv.set(15, 3, c("red", 3))
    cv.set(17, 3, c("red", 3))
    cv.set(18, 3, c("navy", 2))
    cv.hline(12, 21, 5, c("darkwood", 1))

    # --- 2) Crimson & Navy Split Noren Valance (y=10..15) ---
    cv.hline(1, 28, 10, c("cedar", 5))  # bamboo noren rod
    cv.set(1, 10, c("darkwood", 0))
    cv.set(28, 10, c("darkwood", 0))
    noren_panels = [
        (2, 7, "red"),
        (9, 14, "navy"),
        (16, 21, "red"),
        (23, 28, "navy"),
    ]
    for px0, px1, nramp in noren_panels:
        for py in range(11, 15):
            for px in range(px0, px1 + 1):
                if px == px0:
                    col = c(nramp, 1)
                elif px == px1:
                    col = c(nramp, 0)
                elif py == 11:
                    col = c(nramp, 4)
                elif py == 14:
                    col = c(nramp, 2)
                else:
                    col = c(nramp, 3)
                cv.set(px, py, col)
        # Crisp cream crest / kana stroke on each noren flap
        mx = (px0 + px1) // 2
        cv.set(mx, 12, c("cream", 6))
        cv.set(mx + 1, 12, c("cream", 5))
        cv.set(mx, 13, c("cream", 6))
    # Slit gaps between noren flaps reveal darkwood lintel
    for gx in (8, 15, 22):
        cv.vline(gx, 11, 13, c("darkwood", 0))

    # --- 3) Warm Backlit Ramen Photo Menu Board (x=5..26, y=15..20) ---
    cv.rect(5, 15, 26, 20, c("wood", 1))
    cv.hline(5, 26, 20, c("yellow", 4))  # warm LED under-cabinet strip
    # 3 backlit ramen menu cards: Shoyu, Tonkotsu, Miso
    cards = [(6, 11, "red"), (13, 18, "cream"), (20, 25, "orange")]
    for cx0, cx1, bowl_r in cards:
        cv.rect(cx0, 16, cx1, 19, c("cream", 5))
        cv.hline(cx0, cx1, 16, c("white", 6))
        # Tiny ramen bowl icon on menu card
        cv.hline(cx0 + 1, cx1 - 1, 18, c(bowl_r, 3) if bowl_r != "cream" else c("navy", 3))
        cv.hline(cx0 + 1, cx1 - 1, 17, c("yellow", 4))
        cv.set(cx0 + 2, 17, c("pink", 4))
        cv.set(cx1 - 1, 17, c("foliage", 5))

    # Stacked spare red bowls on rear kitchen shelf (x=19..25, y=22..24)
    cv.hline(18, 25, 24, c("wood", 3))
    cv.rect(19, 22, 21, 23, c("red", 3))
    cv.hline(19, 21, 22, c("white", 5))
    cv.rect(23, 22, 25, 23, c("navy", 3))
    cv.hline(23, 25, 22, c("cream", 5))

    # --- 4) Counter Props: Steaming Noodle Boiler, 2 Ceramic Ramen Bowls & Chopsticks ---
    # A. Stainless Steaming Noodle Boiler on Left (x=3..11, y=22..29)
    cv.rect(3, 24, 11, 29, c("steel", 2))
    cv.hline(3, 11, 24, c("steel", 5))
    cv.vline(3, 24, 29, c("steel", 4))
    cv.vline(11, 24, 29, c("kuro", 1))
    cv.hline(3, 11, 29, c("kuro", 1))
    # Boiling water wells & 2 mesh tebo noodle baskets
    cv.rect(4, 25, 6, 27, c("glass", 5))
    cv.rect(8, 25, 10, 27, c("glass", 5))
    cv.set(5, 26, c("yellow", 4))   # noodles in basket 1
    cv.set(9, 26, c("yellow", 5))   # noodles in basket 2
    # Wooden tebo basket handles jutting forward
    cv.vline(5, 27, 29, c("cedar", 5))
    cv.vline(9, 27, 29, c("cedar", 5))
    # Rising savory white steam wisps (y=21..23)
    for sx, sy, si in [(5, 23, 5), (4, 22, 6), (6, 21, 4), (9, 23, 6), (10, 22, 5), (8, 21, 4)]:
        cv.set(sx, sy, c("white", si))

    # B. Two Ceramic Ramen Bowls on Tray in Center (x=13..22, y=25..29)
    # Bowl 1 (x=13..17, y=25..29) — Crimson bowl w/ golden broth, naruto, egg & negi
    cv.hline(14, 16, 25, c("white", 6))
    cv.rect(13, 26, 17, 28, c("red", 3))
    cv.hline(14, 16, 26, c("yellow", 4))  # golden broth & noodles
    cv.set(14, 26, c("white", 6))         # ajitama egg white
    cv.set(15, 26, c("orange", 4))        # egg yolk
    cv.set(16, 26, c("foliage", 5))       # chopped negi
    cv.set(14, 27, c("pink", 4))          # naruto swirl
    cv.hline(14, 16, 29, c("red", 1))

    # Bowl 2 (x=18..22, y=25..29) — Deep navy bowl w/ tonkotsu broth & chashu
    cv.hline(19, 21, 25, c("cream", 6))
    cv.rect(18, 26, 22, 28, c("navy", 3))
    cv.hline(19, 21, 26, c("cream", 5))
    cv.set(19, 26, c("aka", 5))           # chashu pork slice
    cv.set(20, 26, c("yellow", 4))
    cv.set(21, 26, c("foliage", 5))
    cv.hline(19, 21, 29, c("navy", 1))

    # C. Wooden Waribashi Chopstick Stand & Chili Oil Jar on Right (x=24..27, y=24..29)
    cv.rect(24, 26, 25, 29, c("wood", 2))
    cv.hline(24, 25, 24, c("cream", 6))   # bamboo chopsticks sticking up
    cv.hline(24, 25, 25, c("cream", 5))
    cv.rect(26, 27, 27, 29, c("white", 5))
    cv.hline(26, 27, 26, c("red", 4))     # rayu chili lid

    # --- 5) Paneled Hinoki Slatted Lower Counter Front & Raimon Plaque (y=32..44) ---
    cv.rect(2, 32, 28, 43, c("wood", 3))
    cv.hline(2, 28, 32, c("darkwood", 0))  # deep under-counter lip shadow
    cv.vline(2, 32, 44, c("darkwood", 0))
    cv.vline(28, 32, 44, c("darkwood", 0))

    # Vertical hinoki wood slats across front apron
    for x in range(3, 28):
        if x % 3 == 0:
            col = c("wood", 2)
        elif x % 3 == 1:
            col = c("cedar", 5) if x < 18 else c("cedar", 4)
        else:
            col = c("cedar", 4) if x < 18 else c("wood", 4)
        cv.vline(x, 33, 42, col)

    # Central crimson-and-cream Ramen emblem plaque (x=10..20, y=34..40)
    cv.rect(10, 34, 20, 40, c("darkwood", 1))
    cv.rect(11, 35, 19, 39, c("red", 3))
    cv.rect(12, 36, 18, 38, c("cream", 6))
    # Mini red spiral motif inside plaque
    cv.hline(14, 16, 36, c("red", 3))
    cv.set(14, 37, c("red", 3))
    cv.set(16, 37, c("navy", 2))
    cv.hline(14, 16, 38, c("red", 3))

    # Recessed darkwood kickplate plinth (y=43..44)
    cv.hline(2, 28, 43, c("darkwood", 2))
    cv.hline(2, 28, 44, c("darkwood", 0))

    return cv.save("jp-ogv2-in-ml-food-stall.png")


# =============================================================================
# 2. jp-ogv2-in-ml-food-stall-b.png (32x48) — Donburi (Rice Bowl) Kiosk
# =============================================================================
def gen_donburi_stall() -> Path:
    cv = Canvas(32, 48)
    c = cv.c

    paint_kiosk_shadow_and_frame(
        cv,
        post_ramp="cha",
        side_ramp="navy",
        recess_ramp="darkwood",
        counter_top_ramp="floorwood",
        counter_edge_ramp="darkwood",
    )

    # --- 1) 3/4 Ochre & Dark-Indigo Timber Awning & Header (y=1..13) ---
    # Rear ochre ridge beam (y=2..3)
    cv.hline(3, 27, 2, c("navy", 0))
    cv.hline(3, 27, 3, c("rooftile", 5))

    # Sloped dark-indigo ribbed awning deck framed by warm ochre timber rafters (y=4..9)
    for y in range(4, 10):
        x0, x1 = (2, 28) if y <= 5 else (1, 28)
        cv.set(x0, y, c("navy", 0))
        cv.set(x1, y, c("navy", 0))
        for x in range(x0 + 1, x1):
            if x in (2, 10, 19, 27):
                # Warm golden-ochre timber rafters running down the 3/4 slope
                col = c("rooftile", 6) if y < 7 else c("rooftile", 5)
            else:
                rib = (x + y) % 3
                if y == 4:
                    col = c("navy", 4)
                elif rib == 0:
                    col = c("kawara", 4) if y < 8 else c("kawara", 3)
                elif rib == 1:
                    col = c("navy", 3) if y < 8 else c("navy", 2)
                else:
                    col = c("navy", 1)
            cv.set(x, y, col)
    cv.vline(29, 4, 12, c("navy", 0))

    # Warm ochre-gold & dark-indigo timber fascia header band (y=10..13)
    cv.hline(1, 28, 10, c("rooftile", 6))
    cv.rect(1, 11, 28, 12, c("rooftile", 4))
    cv.set(1, 11, c("darkwood", 0)); cv.set(28, 11, c("darkwood", 0))
    cv.set(1, 12, c("darkwood", 0)); cv.set(28, 12, c("darkwood", 0))
    # Dark-indigo central Donburi signboard inset on fascia (x=9..21, y=9..12)
    cv.rect(9, 9, 21, 12, c("navy", 1))
    cv.hline(10, 20, 9, c("yellow", 5))
    # Crisp cream/ochre kanji-inspired strokes inside header sign
    for sx in (11, 12, 15, 16, 18, 19):
        cv.set(sx, 10, c("cream", 6))
    for sx in (11, 14, 15, 16, 19):
        cv.set(sx, 11, c("yellow", 4))
    cv.hline(1, 28, 13, c("navy", 0))

    # Hanging warm ochre chochin lantern at left post (x=4..6, y=14..18)
    cv.rect(4, 15, 6, 17, c("orange", 4))
    cv.set(5, 14, c("kuro", 1))
    cv.set(5, 16, c("yellow", 5))
    cv.set(5, 18, c("kuro", 1))

    # --- 2) Backlit Donburi Menu Board (x=8..26, y=14..19) ---
    cv.rect(8, 14, 26, 19, c("cha", 2))
    cv.hline(8, 26, 19, c("orange", 4))  # warm amber under-light
    # 3 backlit donburi photo panels: Katsudon, Gyudon, Tendon
    for idx_m, (mx0, mx1) in enumerate(((9, 13), (15, 19), (21, 25))):
        cv.rect(mx0, 15, mx1, 18, c("cream", 6))
        cv.hline(mx0 + 1, mx1 - 1, 18, c("kuro", 1))  # lacquer bowl base
        if idx_m == 0:
            cv.hline(mx0 + 1, mx1 - 1, 17, c("orange", 4))
            cv.set(mx0 + 2, 16, c("yellow", 5))
        elif idx_m == 1:
            cv.hline(mx0 + 1, mx1 - 1, 17, c("cha", 4))
            cv.set(mx0 + 2, 16, c("orange", 5))
        else:
            cv.hline(mx0 + 1, mx1 - 1, 17, c("yellow", 4))
            cv.set(mx0 + 1, 16, c("orange", 4))
            cv.set(mx0 + 3, 16, c("green", 4))

    # Stacked lacquer bowls & tea urn in recessed kitchen (y=21..24)
    cv.rect(9, 21, 12, 24, c("steel", 3))
    cv.hline(9, 12, 21, c("steel", 5))
    cv.rect(21, 22, 24, 24, c("red", 2))
    cv.hline(21, 24, 22, c("kuro", 1))

    # --- 3) Counter Props: Commercial Rice Cooker, Lacquered Donburi Bowls & Beni-Shoga ---
    # A. Round Commercial Rice Cooker / Warmer on Left (x=3..10, y=23..29)
    cv.hline(4, 9, 23, c("steel", 2))
    cv.hline(4, 9, 24, c("white", 6))     # domed lid highlight
    cv.set(6, 23, c("kuro", 2)); cv.set(7, 23, c("kuro", 2))  # lid handle
    cv.rect(3, 25, 10, 28, c("cream", 5))
    cv.vline(3, 25, 28, c("white", 6))
    cv.vline(10, 25, 28, c("stone", 2))
    cv.hline(4, 9, 26, c("rooftile", 5))  # ochre band around rice cooker
    cv.set(6, 27, c("orange", 5))         # glowing keep-warm indicator LED
    cv.hline(4, 9, 29, c("kuro", 1))
    # Wooden shamoji rice paddle resting beside cooker (x=11, y=25..28)
    cv.vline(11, 25, 27, c("cream", 6))
    cv.set(11, 28, c("cedar", 4))

    # B. Two Lacquered Donburi Bowls on Counter Center (x=13..22, y=25..29)
    # Bowl 1: Katsudon w/ golden cutlet, egg & green mitsuba (x=13..17)
    cv.hline(14, 16, 25, c("white", 6))   # fluffy steamed rice
    cv.set(14, 25, c("orange", 4))        # golden tonkatsu
    cv.set(15, 25, c("yellow", 5))        # egg glaze
    cv.set(16, 25, c("green", 4))         # mitsuba leaf
    cv.rect(13, 26, 17, 28, c("kuro", 1)) # black lacquer exterior
    cv.hline(14, 16, 26, c("red", 3))     # vermilion lacquer inner rim!
    cv.hline(14, 16, 29, c("kuro", 0))

    # Bowl 2: Gyudon w/ savory beef, raw egg yolk & ginger (x=18..22)
    cv.hline(19, 21, 25, c("cha", 5))
    cv.set(20, 25, c("orange", 5))        # bright egg yolk center
    cv.set(21, 25, c("white", 6))         # rice peek
    cv.rect(18, 26, 22, 28, c("kuro", 1))
    cv.hline(19, 21, 26, c("red", 3))
    cv.hline(19, 21, 29, c("kuro", 0))

    # C. Beni-Shoga Ginger Jar & Yunomi Green Tea Cups on Right (x=24..27, y=25..29)
    cv.rect(24, 26, 25, 29, c("glass", 4))
    cv.hline(24, 25, 27, c("red", 4))     # pickled red ginger visible inside
    cv.hline(24, 25, 25, c("darkwood", 2))
    cv.vline(27, 26, 29, c("midori", 4))  # celadon green tea cup stack
    cv.set(27, 26, c("midori", 6))

    # --- 4) Dark-Indigo & Ochre Kumiko Paneled Lower Counter Front (y=32..44) ---
    cv.rect(2, 32, 28, 43, c("navy", 1))
    cv.hline(2, 28, 32, c("darkwood", 0))
    cv.vline(2, 32, 44, c("navy", 0))
    cv.vline(28, 32, 44, c("navy", 0))
    # Ochre timber pilasters at left, center & right
    for px in (3, 15, 27):
        cv.vline(px, 33, 42, c("rooftile", 5) if px < 20 else c("rooftile", 4))

    # Twin warm ochre/cream kumiko lattice inset panels (x=5..13 and x=17..25, y=34..41)
    for px0, px1 in ((5, 13), (17, 25)):
        cv.rect(px0, 34, px1, 41, c("rooftile", 3))
        cv.rect(px0 + 1, 35, px1 - 1, 40, c("cream", 5))
        # Crisp ochre lattice crossbars
        cv.hline(px0 + 1, px1 - 1, 37, c("rooftile", 4))
        cv.vline((px0 + px1) // 2, 35, 40, c("rooftile", 4))
        cv.vline(px0 + 2, 35, 40, c("cream", 3))
        cv.vline(px1 - 2, 35, 40, c("cream", 3))

    cv.hline(2, 28, 43, c("navy", 2))
    cv.hline(2, 28, 44, c("navy", 0))

    return cv.save("jp-ogv2-in-ml-food-stall-b.png")


# =============================================================================
# 3. jp-ogv2-in-ml-food-stall-c.png (32x48) — Crepe & Sweets Kiosk
# =============================================================================
def gen_crepe_stall() -> Path:
    cv = Canvas(32, 48)
    c = cv.c

    paint_kiosk_shadow_and_frame(
        cv,
        post_ramp="kinari",
        side_ramp="pink",
        recess_ramp="kinari",
        counter_top_ramp="cream",
        counter_edge_ramp="soil",
    )
    # Lighten pastel patisserie interior recess so it feels airy & sweet
    cv.rect(5, 14, 26, 24, c("kinari", 2))
    cv.hline(5, 26, 21, c("kinari", 3))
    cv.vline(2, 12, 25, c("pink", 1))
    cv.vline(3, 12, 25, c("cream", 6))
    cv.vline(27, 12, 25, c("cream", 5))
    cv.vline(28, 12, 25, c("pink", 1))
    cv.vline(29, 5, 43, c("pink", 1))

    # --- 1) 3/4 Pastel-Pink & Cream Striped Awning Top + Scalloped Valance (y=1..13) ---
    cv.hline(3, 27, 2, c("pink", 1))
    for y in range(3, 11):
        inset = 1 if y <= 4 else 0
        x0, x1 = 1 + inset, 28 - inset
        cv.set(x0, y, c("pink", 1))
        cv.set(x1, y, c("pink", 1))
        for x in range(x0 + 1, x1):
            stripe = ((x - 2) // 3) % 2
            if stripe == 0:
                # Pastel strawberry-pink stripe
                col = c("pink", 5) if y <= 5 else (c("pink", 4) if y <= 8 else c("pink", 3))
            else:
                # Warm vanilla-cream stripe
                col = c("white", 6) if y <= 5 else (c("cream", 6) if y <= 8 else c("cream", 5))
            cv.set(x, y, col)

    # Cute rooftop Crepe-Heart Ribbon Sign Topper (x=11..19, y=1..4)
    cv.hline(12, 18, 1, c("pink", 1))
    cv.rect(11, 2, 19, 4, c("white", 6))
    cv.hline(12, 18, 2, c("pink", 4))
    cv.set(14, 3, c("red", 4))     # strawberry dot
    cv.set(15, 3, c("yellow", 4))  # crepe cone tip
    cv.set(16, 3, c("pink", 4))
    cv.hline(11, 19, 4, c("yellow", 4))  # brass trim bar

    # Scalloped alternating pink & cream awning valance (y=11..13)
    for x in range(2, 28):
        stripe = ((x - 2) // 3) % 2
        in_scallop = ((x - 2) % 3) in (0, 1)
        top_col = c("pink", 5) if stripe == 0 else c("white", 6)
        mid_col = c("pink", 4) if stripe == 0 else c("cream", 6)
        rim_col = c("pink", 1) if stripe == 0 else c("kinari", 1)
        cv.set(x, 11, top_col)
        cv.set(x, 12, mid_col)
        if in_scallop:
            cv.set(x, 13, rim_col)
        else:
            cv.set(x, 12, rim_col)

    # --- 2) Backlit Sweets Menu & Syrup Shelf (x=5..26, y=14..23) ---
    cv.rect(6, 14, 25, 19, c("pink", 2))
    cv.hline(6, 25, 19, c("white", 6))
    for idx_s, (sx0, sx1) in enumerate(((7, 11), (13, 18), (20, 24))):
        cv.rect(sx0, 15, sx1, 18, c("white", 6))
        if idx_s == 0:
            # Strawberry crepe icon
            cv.set(sx0 + 2, 16, c("red", 4))
            cv.hline(sx0 + 1, sx0 + 3, 17, c("yellow", 4))
        elif idx_s == 1:
            # Berry parfait icon
            cv.hline(sx0 + 2, sx0 + 3, 16, c("pink", 4))
            cv.hline(sx0 + 2, sx0 + 3, 17, c("cream", 5))
        else:
            # Matcha/melon crepe icon
            cv.set(sx0 + 2, 16, c("green", 4))
            cv.hline(sx0 + 1, sx0 + 3, 17, c("cream", 5))

    # Colorful syrup & topping bottles on rear shelf (x=16..25, y=21..24)
    for bx, bramp in ((17, "pink"), (19, "cha"), (21, "yellow"), (23, "green")):
        cv.vline(bx, 22, 23, c(bramp, 4))
        cv.set(bx, 21, c("white", 6))

    # --- 3) Counter Props: Glass Pastry/Fruit Showcase, Crepe Griddle & Cone Stand ---
    # A. Illuminated 3/4 Glass Pastry & Fruit Showcase on Left (x=3..14, y=22..29)
    cv.hline(4, 13, 22, c("steel", 4))
    cv.hline(3, 14, 23, c("white", 6))      # gleaming top glass edge
    cv.rect(3, 24, 14, 28, c("glass", 5))
    cv.vline(3, 23, 29, c("steel", 3))
    cv.vline(14, 23, 29, c("steel", 3))
    cv.hline(4, 13, 26, c("white", 5))      # interior middle glass shelf
    # Upper shelf: strawberry shortcake, kiwi/berry tarts
    cv.set(5, 25, c("white", 6)); cv.set(5, 24, c("red", 4))
    cv.set(7, 25, c("cream", 5)); cv.set(7, 24, c("yellow", 5))
    cv.set(9, 25, c("white", 6)); cv.set(9, 24, c("green", 4))
    cv.set(11, 25, c("pink", 4)); cv.set(12, 25, c("red", 4))
    # Lower shelf: fruit slices & rolled crepes
    cv.set(5, 28, c("yellow", 4)); cv.set(6, 28, c("red", 4))
    cv.set(8, 28, c("pink", 4)); cv.set(9, 28, c("white", 6))
    cv.set(11, 28, c("green", 4)); cv.set(12, 28, c("orange", 4))
    # Diagonal glass specular glint
    cv.set(4, 24, c("white", 6)); cv.set(5, 25, c("white", 6))
    cv.hline(3, 14, 29, c("yellow", 4))     # brass showcase base frame

    # B. Round Cast-Iron Crepe Griddle w/ Golden Crepe in Center-Right (x=16..22, y=25..29)
    cv.rect(16, 26, 22, 29, c("steel", 3))
    cv.hline(17, 21, 25, c("kuro", 2))
    cv.rect(17, 26, 21, 28, c("kuro", 1))   # dark cast-iron hotplate
    # Golden circular crepe cooking on griddle + wooden T-spreader
    cv.hline(18, 20, 26, c("cream", 6))
    cv.hline(18, 20, 27, c("yellow", 4))
    cv.set(19, 26, c("yellow", 5))
    cv.set(20, 25, c("cedar", 5))           # wooden tombo spreader handle

    # C. Cute Dessert Crepe Cone Display Stand on Right (x=24..27, y=23..29)
    cv.hline(24, 27, 28, c("yellow", 4))    # brass stand ring
    cv.hline(24, 27, 29, c("soil", 2))
    # Two upright crepe cones wrapped in pink paper w/ whipped cream & strawberry
    for cx in (24, 26):
        cv.set(cx, 24, c("red", 4) if cx == 24 else c("green", 4))
        cv.set(cx + 1, 24, c("white", 6))
        cv.hline(cx, cx + 1, 25, c("white", 6))
        cv.hline(cx, cx + 1, 26, c("pink", 4))
        cv.set(cx, 27, c("pink", 3))

    # --- 4) Pastel Cream & Pink Molded Patisserie Lower Counter Front (y=32..44) ---
    cv.rect(2, 32, 28, 43, c("cream", 5))
    cv.hline(2, 28, 32, c("kinari", 0))
    cv.vline(2, 32, 44, c("soil", 1))
    cv.vline(28, 32, 44, c("soil", 1))
    cv.hline(3, 27, 33, c("yellow", 4))     # delicate brass molding strip

    # Three pastel-pink recessed patisserie panels (x=4..9, 12..18, 21..26, y=35..41)
    for px0, px1 in ((4, 9), (12, 18), (21, 26)):
        cv.rect(px0, 35, px1, 41, c("pink", 3))
        cv.rect(px0 + 1, 36, px1 - 1, 40, c("pink", 5))
        cv.hline(px0 + 1, px1 - 1, 36, c("white", 6))
        # Tiny gold diamond accent in center panel
        if px0 == 12:
            cv.set(15, 37, c("yellow", 5))
            cv.hline(14, 16, 38, c("white", 6))
            cv.set(15, 39, c("red", 4))

    cv.hline(2, 28, 43, c("pink", 3))
    cv.hline(2, 28, 44, c("soil", 1))

    return cv.save("jp-ogv2-in-ml-food-stall-c.png")


# =============================================================================
# 4. jp-ogv2-in-ml-food-stall-d.png (32x48) — Burger & Fries Kiosk
# =============================================================================
def gen_burger_stall() -> Path:
    cv = Canvas(32, 48)
    c = cv.c

    paint_kiosk_shadow_and_frame(
        cv,
        post_ramp="steel",
        side_ramp="red",
        recess_ramp="kuro",
        counter_top_ramp="white",
        counter_edge_ramp="kuro",
    )
    # Brushed stainless kitchen backsplash inside Burger kiosk
    cv.rect(5, 20, 26, 24, c("steel", 2))
    cv.hline(5, 26, 21, c("steel", 4))
    cv.vline(29, 4, 43, c("red", 0))

    # --- 1) 3/4 Bright Red & Amber Modern Awning Header (y=1..12) ---
    cv.hline(2, 27, 2, c("red", 0))
    for y in range(3, 9):
        cv.set(1, y, c("red", 0))
        cv.set(28, y, c("red", 0))
        for x in range(2, 28):
            if y == 3:
                col = c("red", 5) if x < 19 else c("red", 4)
            elif x in (7, 8, 21, 22):
                # Bold golden-amber racing stripes across the 3/4 roof deck
                col = c("yellow", 5) if y < 6 else c("orange", 4)
            elif y == 8:
                col = c("orange", 5) if x < 18 else c("orange", 4)
            else:
                col = c("red", 4) if x < 17 else c("red", 3)
            cv.set(x, y, col)

    # Rooftop stainless HVAC vent box on right (x=22..26, y=1..4)
    cv.rect(22, 1, 26, 4, c("steel", 4))
    cv.hline(22, 26, 1, c("steel", 6))
    cv.vline(26, 1, 4, c("kuro", 1))
    cv.hline(23, 25, 3, c("steel", 2))

    # Glossy Red-and-Amber Modern Fascia Header w/ Burger Emblem (y=9..12)
    cv.rect(1, 9, 28, 12, c("red", 3))
    cv.hline(2, 27, 9, c("yellow", 5))
    cv.hline(2, 27, 11, c("orange", 4))
    cv.hline(1, 28, 12, c("red", 0))
    cv.set(1, 9, c("red", 0)); cv.set(28, 9, c("red", 0))
    cv.set(1, 10, c("red", 0)); cv.set(28, 10, c("red", 0))
    cv.set(1, 11, c("red", 0)); cv.set(28, 11, c("red", 0))

    # Central Burger Badge Medallion on Header (x=11..19, y=7..11)
    cv.rect(11, 7, 19, 11, c("kuro", 1))
    cv.rect(12, 8, 18, 10, c("cream", 6))
    cv.hline(13, 17, 8, c("orange", 4))   # top sesame bun
    cv.hline(13, 17, 9, c("green", 4))    # lettuce + cheese
    cv.set(15, 9, c("yellow", 5))
    cv.hline(13, 17, 10, c("cha", 3))     # burger patty + bottom bun

    # --- 2) Glowing Digital Menu Board Trio (x=4..27, y=13..19) ---
    cv.rect(4, 13, 27, 19, c("kuro", 0))
    # 3 bright backlit LCD menu screens
    for idx_b, (bx0, bx1) in enumerate(((5, 11), (13, 18), (20, 26))):
        cv.rect(bx0, 14, bx1, 18, c("navy", 1))
        cv.hline(bx0, bx1, 14, c("yellow", 4))
        if idx_b == 0:
            # Deluxe burger graphic
            cv.hline(bx0 + 1, bx0 + 4, 15, c("orange", 4))
            cv.hline(bx0 + 1, bx0 + 4, 16, c("yellow", 5))
            cv.hline(bx0 + 1, bx0 + 4, 17, c("cha", 3))
            cv.set(bx1 - 1, 17, c("white", 6))
        elif idx_b == 1:
            # Golden fries carton graphic
            cv.hline(bx0 + 1, bx0 + 3, 15, c("yellow", 5))
            cv.rect(bx0 + 1, 16, bx0 + 3, 17, c("red", 4))
        else:
            # Cola & shake combo graphic
            cv.vline(bx0 + 2, 15, 17, c("red", 4))
            cv.set(bx0 + 2, 15, c("white", 6))
            cv.vline(bx0 + 4, 15, 17, c("orange", 4))
            cv.set(bx0 + 4, 15, c("teal", 5))

    # --- 3) Counter Props: Warm Fry-Warmer Tray, Drink Cups & Burger, Cash Register ---
    # A. Warm Stainless Fry-Warmer Station on Left (x=3..11, y=22..29)
    cv.hline(3, 11, 22, c("steel", 5))       # overhead heat-lamp hood
    cv.hline(4, 10, 23, c("orange", 5))      # glowing amber heat lamp!
    cv.vline(3, 22, 28, c("steel", 3))
    cv.vline(11, 22, 28, c("steel", 2))
    cv.rect(4, 25, 10, 28, c("steel", 3))
    cv.hline(4, 10, 29, c("kuro", 1))
    # Heap of crispy golden French fries + red fry carton
    cv.hline(5, 8, 25, c("yellow", 5))
    cv.hline(4, 8, 26, c("yellow", 4))
    cv.set(6, 26, c("orange", 4))
    cv.rect(8, 26, 10, 28, c("red", 4))      # red fry box
    cv.hline(8, 10, 25, c("yellow", 5))      # fries sticking out of red box!

    # B. Combo Serving Tray w/ Burger & 2 Fountain Drink Cups (x=13..19, y=24..29)
    cv.rect(13, 27, 19, 29, c("red", 3))     # red plastic tray
    # Wrapped burger (x=13..15, y=25..28)
    cv.hline(13, 15, 25, c("orange", 4))
    cv.hline(13, 15, 26, c("yellow", 5))
    cv.set(14, 26, c("green", 4))
    cv.hline(13, 15, 27, c("white", 6))      # paper burger wrapper
    # Two drink cups w/ dome lids & straws (x=17 and x=19)
    cv.set(17, 24, c("teal", 4))             # straw 1
    cv.set(17, 25, c("white", 6))
    cv.vline(17, 26, 28, c("red", 4))
    cv.set(19, 24, c("yellow", 5))           # straw 2
    cv.set(19, 25, c("white", 6))
    cv.vline(19, 26, 28, c("orange", 4))

    # C. Sleek Touchscreen Cash Register on Right (x=21..27, y=23..29)
    cv.rect(21, 26, 27, 29, c("kuro", 2))    # cash drawer base
    cv.hline(21, 27, 26, c("steel", 4))
    cv.rect(22, 23, 26, 26, c("kuro", 1))    # angled POS screen housing
    cv.rect(23, 24, 25, 25, c("glass", 5))   # glowing cyan POS screen
    cv.set(23, 24, c("white", 6))
    cv.set(25, 25, c("teal", 5))
    cv.set(26, 28, c("green", 4))            # card tap reader LED

    # --- 4) Sleek Red, Amber & Brushed-Steel Diner Lower Counter Front (y=32..44) ---
    cv.rect(2, 32, 28, 43, c("red", 3))
    cv.hline(2, 28, 32, c("kuro", 0))
    cv.vline(2, 32, 44, c("kuro", 0))
    cv.vline(28, 32, 44, c("kuro", 0))
    # Brushed steel corner trim columns
    cv.vline(3, 33, 42, c("steel", 5))
    cv.vline(4, 33, 42, c("steel", 3))
    cv.vline(26, 33, 42, c("steel", 3))
    cv.vline(27, 33, 42, c("steel", 2))

    # Bold amber & white diner racing stripes across red front
    cv.hline(5, 25, 34, c("yellow", 5))
    cv.hline(5, 25, 35, c("orange", 4))
    cv.hline(5, 25, 41, c("orange", 4))

    # Central backlit menu-combo promo lightbox (x=10..20, y=36..40)
    cv.rect(10, 36, 20, 40, c("kuro", 1))
    cv.rect(11, 37, 19, 39, c("cream", 6))
    cv.hline(12, 14, 38, c("orange", 4))
    cv.set(16, 38, c("red", 4))
    cv.set(18, 38, c("yellow", 5))

    cv.hline(2, 28, 43, c("steel", 2))
    cv.hline(2, 28, 44, c("kuro", 0))

    return cv.save("jp-ogv2-in-ml-food-stall-d.png")


# =============================================================================
# 5. jp-ogv2-in-ml-concession.png (32x48) — Cinema / Mall Concession Equipment Bay
# =============================================================================
def gen_concession_bay() -> Path:
    cv = Canvas(32, 48)
    c = cv.c

    # 1. Ground contact shadow (y=44..46, right x=29..30)
    for x in range(3, 30):
        cv.shadow(x, 45, core=(4 <= x <= 28))
    for x in range(4, 29):
        cv.shadow(x, 46, core=False)
    for y in range(35, 46):
        cv.shadow(29, y, core=(y >= 40))
        if y >= 41:
            cv.shadow(30, y, core=False)

    # 2. Visible 3/4 Upper Cabinet Depth & Cinema Marquee Header (x=2..28, y=1..10)
    cv.hline(3, 27, 1, c("kuro", 0))
    for y in range(2, 8):
        cv.set(2, y, c("kuro", 0))
        cv.set(28, y, c("kuro", 0))
        for x in range(3, 28):
            if y == 2:
                col = c("steel", 5) if x < 18 else c("steel", 4)
            elif x in (3, 15, 27):
                col = c("steel", 4) if x < 20 else c("steel", 3)
            elif y == 3 or x in (4, 16):
                # Recessed coffer shadow bevel on 3/4 top cabinet deck
                col = c("red", 1)
            elif y == 7:
                col = c("yellow", 5) if x < 18 else c("yellow", 4)
            else:
                col = c("red", 3) if x < 17 else c("red", 2)
            cv.set(x, y, col)

    # Illuminated cinema concession fascia w/ warm marquee bulbs (y=8..10)
    cv.rect(2, 8, 28, 10, c("red", 2))
    cv.set(2, 8, c("kuro", 0)); cv.set(28, 8, c("kuro", 0))
    cv.set(2, 9, c("kuro", 0)); cv.set(28, 9, c("kuro", 0))
    for x in range(4, 27, 2):
        cv.set(x, 8, c("yellow", 5) if x % 4 == 0 else c("cream", 6))
        cv.set(x + 1, 8, c("orange", 4))
    cv.hline(3, 27, 9, c("red", 4))
    cv.hline(2, 28, 10, c("kuro", 0))

    # 3/4 Right Side Cabinet Wall (x=29, y=3..43)
    cv.vline(29, 3, 43, c("kuro", 0))
    cv.vline(28, 11, 43, c("kuro", 1))

    # Dark tiled equipment bay back wall (x=2..27, y=11..25)
    cv.rect(2, 11, 27, 25, c("kuro", 1))
    cv.vline(2, 11, 25, c("kuro", 0))
    for gx in range(6, 26, 4):
        cv.vline(gx, 11, 24, c("kuro", 2))
    cv.hline(3, 27, 18, c("kuro", 2))

    # 3. Left Equipment: Illuminated Glass Popcorn Popper Overflowing w/ Golden Popcorn (x=3..15, y=11..28)
    # Vintage crimson & gold popper roof cap (x=4..14, y=11..13)
    cv.hline(4, 14, 11, c("yellow", 5))
    cv.rect(4, 12, 14, 13, c("red", 4))
    cv.hline(5, 13, 12, c("red", 5))
    cv.hline(4, 14, 13, c("yellow", 4))

    # Clear glass popper enclosure w/ warm golden backlight (x=4..14, y=14..26)
    cv.rect(4, 14, 14, 26, c("orange", 1))
    cv.rect(5, 14, 13, 20, c("orange", 2))
    cv.hline(5, 13, 14, c("yellow", 5))   # warm overhead popper bulb!
    # Stainless corner posts & glass specular glints
    cv.vline(4, 14, 26, c("steel", 5))
    cv.vline(14, 14, 26, c("steel", 3))
    cv.set(5, 15, c("white", 6)); cv.set(6, 16, c("glass", 6)); cv.set(5, 17, c("glass", 6))

    # Hanging stainless popping kettle spilling popcorn (x=7..11, y=15..18)
    cv.vline(8, 14, 15, c("steel", 4))
    cv.vline(10, 14, 15, c("steel", 3))
    cv.rect(7, 16, 11, 18, c("steel", 5))
    cv.hline(7, 11, 18, c("steel", 3))
    cv.set(8, 16, c("white", 6))
    # Popping kernels cascading out of kettle!
    cv.set(7, 19, c("yellow", 5)); cv.set(9, 19, c("white", 6)); cv.set(11, 19, c("yellow", 4))

    # Overflowing golden-butter popcorn mound filling lower glass case (x=5..13, y=20..26)
    for py in range(20, 27):
        for px in range(5, 14):
            if py == 20 and px in (5, 13):
                continue
            hval = (px * 3 + py * 5) % 5
            if hval == 0:
                col = c("white", 6)
            elif hval in (1, 2):
                col = c("yellow", 5)
            elif hval == 3:
                col = c("cream", 6)
            else:
                col = c("orange", 4)
            cv.set(px, py, col)
    # Red popper base tray (x=4..14, y=27..28)
    cv.hline(4, 14, 27, c("red", 4))
    cv.hline(4, 14, 28, c("red", 1))

    # Striped red-and-white filled popcorn bucket at front-center (x=13..15, y=24..28)
    cv.hline(13, 15, 24, c("yellow", 5))
    cv.set(14, 23, c("white", 6))
    for bx in (13, 14, 15):
        cv.vline(bx, 25, 28, c("red", 4) if bx != 14 else c("white", 6))

    # 4. Right Equipment: Stainless Soda Fountain & Tall Cup Stack (x=16..27, y=12..28)
    # Stainless multi-tap soda fountain tower (x=16..23, y=12..27)
    cv.hline(16, 23, 12, c("steel", 5))   # 3/4 stainless top lid of dispenser
    cv.hline(16, 23, 13, c("steel", 6))
    cv.rect(16, 14, 23, 21, c("steel", 4))
    cv.vline(16, 13, 26, c("steel", 5))
    cv.vline(23, 13, 26, c("steel", 2))
    # 4 backlit soda flavor buttons (Cola, Orange, Melon, Blue Soda)
    flavors = [(17, "red", 4), (19, "orange", 4), (20, "green", 4), (22, "blue", 4)]
    cv.rect(17, 15, 22, 18, c("kuro", 1))
    for fx, fr, fi in flavors:
        cv.set(fx, 16, c(fr, fi))
        cv.set(fx, 17, c("white", 5) if fx in (17, 20) else c(fr, fi - 1))
    # Dispensing nozzles & dark recessed ice/cup alcove (y=21..25)
    cv.rect(17, 21, 22, 25, c("kuro", 0))
    for nx in (17, 19, 20, 22):
        cv.set(nx, 21, c("steel", 5))
        cv.set(nx, 22, c("kuro", 3))
    # Stainless slotted drip tray (y=26..28)
    cv.hline(16, 23, 26, c("steel", 5))
    cv.hline(16, 23, 27, c("kuro", 2))
    cv.hline(16, 23, 28, c("kuro", 0))

    # Tall Nested Cup Stack & Lids on Far Right (x=24..27, y=14..28)
    cv.hline(25, 26, 14, c("white", 6))   # clear dome lid topper
    for cy in range(15, 28):
        if cy % 3 == 0:
            cv.hline(24, 26, cy, c("white", 6))  # nested cup rims
            cv.set(27, cy, c("cream", 4))
        elif cy % 3 == 1:
            cv.hline(24, 26, cy, c("red", 4))
            cv.set(27, cy, c("red", 2))
        else:
            cv.hline(24, 26, cy, c("yellow", 4))
            cv.set(27, cy, c("orange", 3))
    cv.hline(24, 27, 28, c("kuro", 1))

    # 5. 3/4 Stainless Counter Ledge & Recessed Lower Cupboards (y=26..44)
    cv.hline(1, 28, 29, c("steel", 6))    # gleaming stainless counter bullnose
    cv.set(1, 29, c("kuro", 0)); cv.set(28, 29, c("kuro", 0))
    cv.hline(1, 28, 30, c("steel", 3))
    cv.hline(1, 29, 31, c("kuro", 0))

    # Lower cabinet body w/ 2 deep recessed supply cupboards (x=2..28, y=32..44)
    cv.rect(2, 32, 28, 43, c("kuro", 2))
    cv.vline(2, 32, 44, c("kuro", 0))
    cv.vline(28, 32, 44, c("kuro", 0))
    cv.vline(3, 32, 42, c("red", 3))
    cv.vline(15, 32, 42, c("steel", 3))
    cv.vline(27, 32, 42, c("red", 2))

    # Left & Right recessed stainless/charcoal cupboard doors (x=4..14 and x=16..26, y=33..41)
    for dx0, dx1, h_x in ((4, 14, 13), (16, 26, 17)):
        cv.hline(dx0, dx1, 33, c("kuro", 0))
        cv.vline(dx0, 33, 41, c("kuro", 0))
        cv.hline(dx0 + 1, dx1, 41, c("steel", 4))
        cv.vline(dx1, 34, 41, c("steel", 3))
        cv.rect(dx0 + 1, 34, dx1 - 1, 40, c("steel", 2))
        # Brushed vertical door handle & louver vents
        cv.vline(h_x, 35, 38, c("steel", 6))
        cv.hline(dx0 + 2, dx1 - 3, 39, c("kuro", 1))

    cv.hline(2, 28, 43, c("kuro", 1))
    cv.hline(2, 28, 44, c("kuro", 0))

    return cv.save("jp-ogv2-in-ml-concession.png")


# =============================================================================
# 6. jp-ogv2-in-ml-fitting-room.png (16x48) — Apparel Fitting Room Booth
# =============================================================================
def gen_fitting_room() -> Path:
    cv = Canvas(16, 48)
    c = cv.c

    # 1. Ground contact shadow (y=44..46, x=2..15)
    for x in range(2, 15):
        cv.shadow(x, 45, core=(3 <= x <= 13))
    for x in range(3, 14):
        cv.shadow(x, 46, core=False)
    for y in range(35, 45):
        cv.shadow(14, y, core=(y >= 40))
        if y >= 41:
            cv.shadow(15, y, core=False)

    # 2. Visible 3/4 Cream/Wood Booth Roof Depth w/ Warm Recessed Ceiling Downlight (x=1..14, y=1..12)
    cv.hline(2, 13, 1, c("darkwood", 0))
    for y in range(2, 10):
        cv.set(1, y, c("darkwood", 0))
        cv.set(13, y, c("darkwood", 0))
        cv.set(14, y, c("wood", 1) if y >= 3 else CLEAR)
        for x in range(2, 13):
            if y == 2 or x == 2:
                # Sunlit warm cedar outer roof molding
                col = c("cedar", 6) if x < 10 else c("cedar", 5)
            elif x == 12:
                col = c("cedar", 4)
            elif y == 3 or x == 3:
                # Recessed ceiling inner bevel so 3/4 roof depth is unmistakable
                col = c("cream", 2)
            elif y == 9:
                col = c("cream", 6)
            else:
                col = c("cream", 5) if x < 9 else c("cream", 4)
            cv.set(x, y, col)

    # Warm Recessed Ceiling Downlight Fixture on 3/4 Roof Deck (x=5..9, y=4..7)
    cv.hline(6, 8, 4, c("yellow", 3))
    cv.set(5, 5, c("yellow", 4)); cv.set(9, 5, c("yellow", 3))
    cv.set(5, 6, c("yellow", 4)); cv.set(9, 6, c("yellow", 2))
    cv.hline(6, 8, 7, c("orange", 4))
    # Bright warm glowing lamp core
    cv.hline(6, 8, 5, c("white", 6))
    cv.hline(6, 8, 6, c("yellow", 5))
    cv.set(7, 5, c("white", 6))

    # Overhanging Cream/Cedar Header Lintel & Vacant Indicator (y=10..12)
    cv.set(1, 10, c("darkwood", 0)); cv.set(13, 10, c("darkwood", 0)); cv.set(14, 10, c("darkwood", 0))
    cv.hline(2, 9, 10, c("cedar", 6))
    cv.hline(10, 12, 10, c("cedar", 5))
    cv.set(1, 11, c("darkwood", 0)); cv.set(13, 11, c("darkwood", 0)); cv.set(14, 11, c("wood", 0))
    cv.hline(2, 12, 11, c("cream", 5))
    # Small brass number/indicator plate in header center (x=6..8, y=11)
    cv.set(6, 11, c("yellow", 4))
    cv.set(7, 11, c("green", 4))          # vacant green dot
    cv.set(8, 11, c("yellow", 3))
    cv.hline(1, 14, 12, c("darkwood", 0))

    # 3. Cream & Wood Booth Side Jambs + 3/4 Right Side Wall (y=13..43)
    for y in range(13, 43):
        cv.set(1, y, c("darkwood", 0))
        cv.set(2, y, c("cream", 6) if y < 30 else c("cream", 5))
        cv.set(12, y, c("cream", 4) if y < 30 else c("cream", 3))
        cv.set(13, y, c("cedar", 4) if y < 28 else c("cedar", 3))
        cv.set(14, y, c("darkwood", 0))

    # 4. Warm Lit Booth Interior Sliver on Right (x=8..11, y=13..41): Mirror & Tiny Stool!
    cv.rect(3, 13, 11, 41, c("kinari", 1))
    # Warm downlight wash on upper interior wall
    cv.rect(8, 15, 11, 33, c("cream", 3))
    # Tall Wall Mirror Sliver on Right Interior Wall (x=9..11, y=16..30)
    cv.vline(9, 16, 30, c("cedar", 3))     # mirror wood frame
    for my in range(16, 31):
        if my in (16, 30):
            cv.hline(10, 11, my, c("cedar", 4))
        elif my in (19, 20, 24):
            cv.set(10, my, c("white", 6))  # crisp diagonal mirror reflection
            cv.set(11, my, c("glass", 6))
        else:
            cv.set(10, my, c("glass", 5))
            cv.set(11, my, c("coolwhite", 4))

    # Warm wooden booth floor & Tiny Fitting Stool peeking inside (x=8..11, y=33..41)
    cv.rect(8, 35, 11, 41, c("floorwood", 3))
    cv.hline(8, 11, 35, c("darkwood", 2))
    # Tiny upholstered crimson/terracotta stool inside (x=9..11, y=33..39)
    cv.hline(9, 11, 33, c("aka", 6))       # sunlit 3/4 stool cushion top
    cv.hline(9, 11, 34, c("red", 3))       # cushion front rim
    cv.hline(9, 11, 35, c("darkwood", 1))
    cv.vline(9, 36, 39, c("cedar", 4))     # left wooden stool leg
    cv.vline(11, 36, 39, c("wood", 2))     # right wooden stool leg
    cv.set(10, 39, c("darkwood", 1))       # stool shadow on booth floor

    # 5. Brass Curtain Rod & Pleated Dark-Blue / Beige Privacy Curtain (x=3..9, y=13..41)
    cv.hline(3, 11, 13, c("darkwood", 1))
    cv.hline(3, 11, 14, c("yellow", 5))    # gleaming brass curtain rod
    for rx in (3, 5, 7, 9):
        cv.set(rx, 14, c("orange", 4))     # curtain rings

    # Curtain drawn slightly aside to the left (width tapers cleanly around tieback y=27..28)
    for y in range(15, 41):
        if y < 22:
            max_x = 9 if y < 18 else 8
        elif y < 31:
            max_x = 7 if y in (26, 27, 28) else 8
        else:
            max_x = 8
        for x in range(3, max_x + 1):
            # Beige/cream woven accent bands near top (y=17..19) & bottom hem (y=37..39)
            is_beige_band = y in (17, 18, 37, 38, 39)
            pleat = (x - 3) % 2
            if x == max_x:
                col = c("cream", 2) if is_beige_band else c("navy", 0)
            elif is_beige_band:
                if y in (17, 37) and pleat == 0:
                    col = c("cream", 6)
                elif pleat == 0:
                    col = c("cream", 5)
                else:
                    col = c("cream", 3)
            else:
                # Deep navy-blue pleated fabric folds
                if pleat == 0:
                    col = c("navy", 4) if x <= 5 else c("navy", 3)
                else:
                    col = c("navy", 2) if x <= 5 else c("navy", 1)
            cv.set(x, y, col)
    # Beige curtain tieback strap at waist (x=3..7, y=27)
    cv.hline(3, 7, 27, c("cream", 5))
    cv.set(7, 27, c("yellow", 4))          # brass tieback clasp
    # Soft bottom curtain hem shadow
    cv.hline(3, 8, 41, c("darkwood", 1))

    # 6. Cedar Booth Threshold Step & Base Plinth (y=42..44)
    cv.set(1, 42, c("darkwood", 0)); cv.set(14, 42, c("darkwood", 0))
    cv.hline(2, 10, 42, c("cedar", 5))
    cv.hline(11, 13, 42, c("cedar", 4))
    cv.set(1, 43, c("darkwood", 0)); cv.set(14, 43, c("darkwood", 0))
    cv.hline(2, 13, 43, c("wood", 3))
    cv.hline(1, 14, 44, c("darkwood", 0))

    return cv.save("jp-ogv2-in-ml-fitting-room.png")


# =============================================================================
# 7. jp-ogv2-in-fd-bean-shelf.png (32x32) — Kissaten Cafe Coffee-Bean Jar Shelf
# =============================================================================
def gen_bean_shelf() -> Path:
    cv = Canvas(32, 32)
    c = cv.c

    # 1. Ground contact shadow (y=29..31 + right x=29..30)
    for x in range(3, 30):
        cv.shadow(x, 29, core=(4 <= x <= 28))
    for x in range(4, 29):
        cv.shadow(x, 30, core=False)
    for y in range(20, 30):
        cv.shadow(29, y, core=(y >= 25))
        if y >= 26:
            cv.shadow(30, y, core=False)

    # 2. Visible Dark Walnut 3/4 Top Shelf Ledge (x=2..28, y=3..9)
    cv.hline(3, 27, 3, c("darkwood", 0))
    for y in range(4, 9):
        cv.set(2, y, c("darkwood", 0))
        cv.set(28, y, c("darkwood", 0))
        for x in range(3, 28):
            if y == 4:
                col = c("cha", 5) if x < 18 else c("cha", 4)
            elif y == 6:
                col = c("darkwood", 3)     # walnut joinery plank seam
            elif y == 8:
                col = c("cha", 6) if x < 19 else c("cha", 5)  # sunlit front bullnose
            else:
                col = c("cha", 4) if x < 17 else c("darkwood", 5)
            cv.set(x, y, col)
    cv.hline(2, 28, 9, c("darkwood", 0))

    # 3/4 Right Walnut Side Cheek (x=28..29, y=5..28)
    cv.vline(28, 9, 28, c("darkwood", 2))
    cv.vline(29, 5, 28, c("darkwood", 0))

    # Top Ledge Prop A: Enamel/Copper Kissaten Coffee Canister on Left (x=5..10, y=1..7)
    cv.hline(6, 10, 7, c("darkwood", 2))   # contact shadow on top ledge
    cv.hline(7, 8, 1, c("yellow", 5))      # brass lid knob
    cv.hline(6, 9, 2, c("cha", 5))         # domed canister lid
    cv.rect(6, 3, 9, 6, c("red", 3))       # rich burgundy-red kissaten bean tin
    cv.vline(6, 3, 6, c("red", 4))
    cv.vline(9, 3, 6, c("red", 1))
    cv.rect(7, 4, 8, 5, c("cream", 6))     # cream coffee tin label

    # Top Ledge Prop B: Copper/Brass Gooseneck Pour-Over Kettle on Right (x=15..24, y=1..7)
    cv.hline(17, 23, 7, c("darkwood", 2))
    cv.set(20, 1, c("darkwood", 1))        # wooden lid finial
    cv.hline(19, 21, 2, c("yellow", 5))    # gleaming brass kettle lid
    cv.rect(18, 3, 22, 6, c("orange", 4))  # warm copper kettle body
    cv.vline(18, 3, 6, c("yellow", 5))     # sunlit copper sheen
    cv.vline(22, 3, 6, c("orange", 2))
    # Slender curved gooseneck spout on left (x=15..17, y=3..5)
    cv.set(15, 3, c("yellow", 5))
    cv.set(16, 4, c("orange", 4))
    cv.set(17, 5, c("orange", 3))
    # Angled darkwood handle on right (x=23..24, y=3..5)
    cv.set(23, 3, c("darkwood", 1))
    cv.set(24, 4, c("darkwood", 1))
    cv.set(23, 5, c("darkwood", 2))

    # 3. Walnut Shelf Frame & 2 Recessed Shelves (x=2..28, y=10..28)
    cv.rect(2, 10, 27, 27, c("darkwood", 1))
    cv.vline(2, 10, 28, c("darkwood", 0))
    cv.vline(3, 10, 27, c("cha", 4))
    cv.vline(27, 10, 27, c("cha", 3))
    # Warm subtle kissaten under-shelf glow strip at y=10 and y=19
    cv.hline(4, 26, 10, c("darkwood", 3))
    cv.hline(4, 26, 19, c("darkwood", 2))

    # Middle Walnut Shelf Plank (y=17..18)
    cv.hline(3, 27, 17, c("cha", 5))
    cv.hline(3, 27, 18, c("darkwood", 0))

    # --- Shelf 1 (y=11..16): 4 Amber/Green Glass Coffee-Bean Jars + Kraft Bag ---
    jars_top = [
        (5, 7, "orange"),    # Amber jar 1
        (9, 11, "green"),    # Emerald glass jar 2
        (13, 15, "yellow"),  # Honey-amber jar 3
        (17, 19, "midori"),  # Vintage green jar 4
    ]
    for jx0, jx1, jramp in jars_top:
        cv.hline(jx0, jx1, 11, c("cedar", 5))  # cork/wood stopper lid
        cv.rect(jx0, 12, jx1, 16, c(jramp, 3))
        cv.vline(jx0, 12, 16, c(jramp, 4))
        cv.vline(jx1, 12, 16, c(jramp, 1))
        # Dark roasted coffee beans visible in lower half + crisp cream origin label
        cv.set(jx0 + 1, 15, c("darkwood", 2))
        cv.set(jx0 + 1, 13, c("cream", 6))
        cv.set(jx0 + 1, 14, c("cream", 5))
        cv.set(jx0, 12, c("white", 6))         # crisp glass reflection dot

    # Kraft coffee valve bag on right of Shelf 1 (x=21..25, y=11..16)
    cv.hline(22, 24, 11, c("cedar", 6))        # folded kraft bag top
    cv.rect(21, 12, 25, 16, c("cedar", 4))
    cv.vline(21, 12, 16, c("cedar", 5))
    cv.vline(25, 12, 16, c("wood", 2))
    cv.rect(22, 13, 24, 15, c("cream", 6))
    cv.set(23, 14, c("red", 3))                # red roast seal

    # --- Shelf 2 (y=20..25): Paper Coffee Bags, Amber Jar & Tiny Ceramic Cups ---
    # Two coffee bean paper bags on left (x=5..8 and x=9..12, y=20..25)
    cv.hline(5, 7, 20, c("cream", 6))
    cv.rect(5, 21, 8, 25, c("cream", 5))
    cv.vline(8, 21, 25, c("cream", 2))
    cv.rect(6, 22, 7, 24, c("navy", 3))        # blue blend label

    cv.hline(10, 11, 20, c("cedar", 5))
    cv.rect(9, 21, 12, 25, c("cedar", 4))
    cv.vline(12, 21, 25, c("wood", 2))
    cv.rect(10, 22, 11, 24, c("teal", 4))

    # Amber glass bean jar in center (x=14..16, y=20..25)
    cv.hline(14, 16, 20, c("yellow", 4))
    cv.rect(14, 21, 16, 25, c("orange", 3))
    cv.vline(14, 21, 25, c("orange", 4))
    cv.set(14, 21, c("white", 6))
    cv.set(15, 23, c("cream", 6))
    cv.set(15, 24, c("darkwood", 2))

    # Row of 3 Tiny Kissaten Ceramic Cups & Saucers on right (x=18..25, y=22..25)
    # Cup 1: Ivory porcelain (x=18..19), Cup 2: Cobalt kissaten cup (x=21..22), Cup 3: Terracotta (x=24..25)
    for cx, cramp, cidx in ((18, "white", 6), (21, "blue", 4), (24, "aka", 5)):
        cv.hline(cx, cx + 1, 22, c("white", 6))
        cv.hline(cx, cx + 1, 23, c(cramp, cidx))
        cv.hline(cx, cx + 1, 24, c(cramp, max(1, cidx - 1)))
        cv.hline(cx, cx + 1, 25, c("cream", 5))  # tiny saucer

    # 4. Sturdy Walnut Base Plinth & Feet (y=26..29)
    cv.hline(3, 27, 26, c("cha", 5))
    cv.hline(2, 28, 27, c("cha", 3))
    cv.set(2, 27, c("darkwood", 0))
    cv.hline(2, 28, 28, c("darkwood", 0))
    # Corner walnut feet at y=29
    cv.hline(3, 6, 29, c("darkwood", 0))
    cv.hline(24, 27, 29, c("darkwood", 0))

    return cv.save("jp-ogv2-in-fd-bean-shelf.png")


# =============================================================================
# 8. jp-ogv2-in-fd-sake-shelf.png (32x32) — Traditional Izakaya Sake & Shochu Shelf
# =============================================================================
def gen_sake_shelf() -> Path:
    cv = Canvas(32, 32)
    c = cv.c

    # 1. Ground contact shadow (y=29..31 + right x=29..30)
    for x in range(3, 30):
        cv.shadow(x, 29, core=(4 <= x <= 28))
    for x in range(4, 29):
        cv.shadow(x, 30, core=False)
    for y in range(20, 30):
        cv.shadow(29, y, core=(y >= 25))
        if y >= 26:
            cv.shadow(30, y, core=False)

    # 2. Visible Warm Cedar 3/4 Top Depth (x=2..28, y=3..9)
    cv.hline(3, 27, 3, c("darkwood", 0))
    for y in range(4, 9):
        cv.set(2, y, c("darkwood", 0))
        cv.set(28, y, c("darkwood", 0))
        for x in range(3, 28):
            if y == 4:
                col = c("cedar", 6) if x < 19 else c("cedar", 5)
            elif y == 6:
                col = c("wood", 4)         # cedar plank joinery line
            elif y == 8:
                col = c("cedar", 6) if x < 20 else c("cedar", 5)  # sunlit front edge
            else:
                col = c("cedar", 5) if x < 18 else c("cedar", 4)
            cv.set(x, y, col)
    cv.hline(2, 28, 9, c("darkwood", 0))

    # 3/4 Right Cedar Side Cheek (x=28..29, y=5..28)
    cv.vline(28, 9, 28, c("wood", 3))
    cv.vline(29, 5, 28, c("darkwood", 0))

    # Top Prop A: Miniature Straw-Wrapped Komodaru Sake Cask on Left (x=5..11, y=1..7)
    cv.hline(6, 11, 7, c("wood", 3))       # contact shadow on cedar top
    cv.hline(6, 10, 1, c("straw", 2))
    cv.hline(6, 10, 2, c("straw", 5))      # sunlit straw barrel top
    cv.rect(5, 3, 11, 6, c("straw", 4))
    cv.vline(5, 3, 6, c("straw", 5))
    cv.vline(11, 3, 6, c("straw", 2))
    # Woven black/indigo binding ropes & white sake brewery crest
    cv.hline(5, 11, 4, c("navy", 1))
    cv.rect(7, 3, 9, 5, c("white", 6))
    cv.set(8, 4, c("red", 3))

    # Top Prop B: Stacked Hinoki Masu Sake Boxes on Right (x=19..25, y=3..7)
    cv.hline(19, 25, 7, c("wood", 3))
    cv.rect(19, 4, 22, 6, c("cedar", 6))
    cv.hline(20, 21, 4, c("wood", 2))      # hollow square interior of masu
    cv.vline(22, 4, 6, c("wood", 4))
    cv.rect(23, 5, 25, 6, c("cedar", 5))
    cv.set(25, 6, c("wood", 3))

    # 3. Backlit Warm Cedar Shelves Frame (x=2..28, y=10..28)
    cv.vline(2, 10, 28, c("darkwood", 0))
    cv.vline(3, 10, 27, c("cedar", 5))
    cv.vline(27, 10, 27, c("cedar", 4))

    # Warm amber backlit interior panels for Shelf 1 (y=10..16) and Shelf 2 (y=19..25)
    for sy0, sy1 in ((10, 16), (19, 25)):
        cv.hline(4, 26, sy0, c("yellow", 5))   # warm hidden LED strip at top of bay!
        cv.hline(4, 26, sy0 + 1, c("orange", 4))
        cv.rect(4, sy0 + 2, 26, sy1, c("cedar", 3))
        cv.hline(4, 26, sy1, c("wood", 3))

    # Middle Cedar Divider Shelf (y=17..18)
    cv.hline(3, 27, 17, c("cedar", 6))
    cv.hline(3, 27, 18, c("darkwood", 0))

    # Helper to draw a 3px-wide Japanese isshobin sake bottle with crisp cream label
    def draw_isshobin(bx: int, top_y: int, bot_y: int, bramp: str, cap_col: tuple[int, int, int, int]) -> None:
        # Narrow neck & foil cap (top_y .. top_y+1)
        cv.set(bx + 1, top_y, cap_col)
        cv.set(bx + 1, top_y + 1, c(bramp, 4))
        # Bottle shoulder & body (top_y+2 .. bot_y)
        for by in range(top_y + 2, bot_y + 1):
            cv.set(bx, by, c(bramp, 4))        # left glass highlight
            cv.set(bx + 1, by, c(bramp, 3))
            cv.set(bx + 2, by, c(bramp, 1))    # right shaded glass edge
        cv.set(bx, top_y + 2, c("white", 6))   # shoulder specular glint
        # Crisp vertical cream calligraphy label on front
        lbl_top = top_y + 3
        lbl_bot = min(bot_y - 1, top_y + 5)
        for ly in range(lbl_top, lbl_bot + 1):
            cv.set(bx + 1, ly, c("cream", 6) if ly == lbl_top else c("white", 6))
        cv.set(bx + 1, lbl_bot, c("ink", 1))   # tiny kanji/stamp accent on label

    # --- Shelf 1 (y=10..16): 5 Packed Emerald, Amber & Cobalt Isshobin Sake Bottles ---
    draw_isshobin(5, 10, 16, "green", c("white", 6))     # Emerald junmai
    draw_isshobin(9, 10, 16, "orange", c("yellow", 5))   # Amber genshu w/ gold foil
    draw_isshobin(13, 10, 16, "blue", c("coolwhite", 5)) # Cobalt daiginjo
    draw_isshobin(17, 10, 16, "foliage", c("red", 4))    # Forest-emerald ginjo w/ red seal
    draw_isshobin(21, 10, 16, "cha", c("straw", 5))      # Dark-amber shochu w/ paper wrap
    # Slender 2px cobalt half-bottle on far right (x=25..26)
    cv.set(25, 11, c("yellow", 4))
    cv.vline(25, 12, 16, c("navy", 4))
    cv.vline(26, 12, 16, c("navy", 2))
    cv.set(25, 14, c("cream", 6)); cv.set(25, 15, c("cream", 5))

    # --- Shelf 2 (y=19..25): 3 Shochu/Sake Bottles + Ceramic Tokkuri Flasks & Ochoko Cups ---
    draw_isshobin(5, 19, 25, "blue", c("white", 6))      # Cobalt bottle
    draw_isshobin(9, 19, 25, "green", c("yellow", 5))    # Emerald bottle
    draw_isshobin(13, 19, 25, "orange", c("red", 4))     # Amber shochu bottle

    # Small Ceramic Tokkuri Sake Flask 1: White porcelain w/ indigo band (x=17..19, y=20..25)
    cv.set(18, 20, c("white", 6))              # flared flask mouth
    cv.set(18, 21, c("blue", 4))               # narrow cobalt neck ring
    cv.rect(17, 22, 19, 25, c("white", 6))     # bulbous ceramic flask body
    cv.vline(19, 22, 25, c("coolwhite", 3))
    cv.hline(17, 19, 23, c("blue", 3))         # indigo glaze stripe

    # Small Ceramic Tokkuri Sake Flask 2: Celadon/Bizen stoneware (x=21..23, y=20..25)
    cv.set(22, 20, c("midori", 6))
    cv.set(22, 21, c("midori", 4))
    cv.rect(21, 22, 23, 25, c("midori", 5))
    cv.vline(23, 22, 25, c("midori", 2))
    cv.set(21, 22, c("white", 6))

    # Pair of tiny Ochoko Sake Cups on far right (x=24..26, y=23..25)
    cv.hline(24, 25, 23, c("white", 6))
    cv.set(24, 24, c("blue", 4)); cv.set(25, 24, c("white", 5))
    cv.hline(24, 25, 25, c("coolwhite", 3))
    cv.set(26, 24, c("cream", 6)); cv.set(26, 25, c("cedar", 4))

    # 4. Warm Cedar Base Plinth & Feet (y=26..29)
    cv.hline(3, 27, 26, c("cedar", 6))
    cv.hline(2, 28, 27, c("cedar", 4))
    cv.set(2, 27, c("darkwood", 0))
    cv.hline(2, 28, 28, c("darkwood", 0))
    cv.hline(3, 6, 29, c("darkwood", 0))
    cv.hline(24, 27, 29, c("darkwood", 0))

    return cv.save("jp-ogv2-in-fd-sake-shelf.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    builders = [
        gen_ramen_stall,
        gen_donburi_stall,
        gen_crepe_stall,
        gen_burger_stall,
        gen_concession_bay,
        gen_fitting_room,
        gen_bean_shelf,
        gen_sake_shelf,
    ]
    for fn in builders:
        p = fn()
        with Image.open(p) as im:
            print(f"wrote {p.name:30s} {im.size[0]:2d}x{im.size[1]:2d} {im.mode}")


if __name__ == "__main__":
    main()
