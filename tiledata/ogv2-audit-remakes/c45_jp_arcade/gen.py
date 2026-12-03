#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) generator for c45_jp_arcade.

Authors all 9 jp_city Japanese game-center arcade, UFO catcher, purikura &
gachapon wall remake sprites on a strict 16px grid in 3/4 top-down view using
only the locked fable-city.json palette (pv=0), binary alpha 0/255 (av=0),
material-tinted outlines (zero #000000), and deep 4-8px+ 3/4 top planes.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden in palette {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.r = ramps
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.r[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def shadow_16x32(self) -> None:
        """Grounded 2-tone bottom-right cast shadow for 16x32 single cabinets."""
        c = self.c
        self.rect(2, 29, 14, 31, c("asphalt", 0))
        self.rect(3, 29, 13, 30, c("ink", 0))
        self.rect(13, 27, 15, 30, c("asphalt", 0))
        self.vline(14, 28, 29, c("ink", 0))
        self.px(2, 31, (0, 0, 0, 0))
        self.px(15, 27, (0, 0, 0, 0))

    def shadow_wide(self, x0: int, y0: int, x1: int, y1: int, side_y0: int) -> None:
        """Grounded 2-tone bottom-right cast shadow for multi-tile cabinets."""
        c = self.c
        self.rect(x0, y0, x1, y1, c("asphalt", 0))
        self.rect(x0 + 1, y0, x1 - 1, y1 - 1, c("ink", 0))
        self.rect(x1 - 2, side_y0, x1, y1 - 1, c("asphalt", 0))
        self.vline(x1 - 1, side_y0 + 1, y1 - 2, c("ink", 0))
        self.px(x0, y1, (0, 0, 0, 0))
        self.px(x1, side_y0, (0, 0, 0, 0))

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out_path = OUT_DIR / filename
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(out_path, format="PNG")
        return out_path


# ---------------------------------------------------------------------------
# 1. jp-ogv2-in-am-arcade-n.png (16x32, 1x2)
# Classic white Japanese candy-cab sit-down fighting arcade cabinet (Astro City)
# ---------------------------------------------------------------------------
def build_arcade_candy_cab(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded bottom-right floor shadow
    cv.shadow_16x32()

    # 2. Rounded candy-cab fiberglass silhouette & 3/4 right side return
    cv.hline(3, 10, 1, c("coolwhite", 1))
    cv.px(2, 2, c("coolwhite", 1))
    cv.px(11, 2, c("coolwhite", 1))
    cv.px(12, 3, c("coolwhite", 0))
    cv.vline(1, 3, 28, c("coolwhite", 0))
    cv.vline(13, 4, 28, c("kuro", 1))

    # 3. Curved Sunlit Top Roof & Backlit Marquee Header (y=2..7, 6px deep 3/4 top)
    cv.rect(2, 2, 11, 5, c("white", 5))
    cv.hline(3, 9, 2, c("white", 6))         # sunlit NW fiberglass crown
    cv.hline(2, 8, 3, c("white", 6))
    cv.vline(2, 3, 5, c("white", 6))
    cv.vline(11, 3, 5, c("coolwhite", 3))
    cv.vline(12, 4, 7, c("coolwhite", 2))    # 3/4 right side return of top hood
    # Iconic Astro City lime-green & magenta-pink top wing stripes
    cv.px(3, 4, c("green", 5))
    cv.px(4, 4, c("green", 4))
    cv.px(9, 4, c("pink", 4))
    cv.px(10, 4, c("green", 4))
    # Top rear speaker/vent seam
    cv.hline(5, 8, 3, c("coolwhite", 3))

    # Glowing backlit acrylic marquee header (y=6..7)
    cv.hline(2, 11, 6, c("yellow", 5))
    cv.hline(2, 11, 7, c("orange", 4))
    cv.px(2, 6, c("white", 6))
    cv.px(11, 6, c("orange", 3))
    # Fighting game title marquee pips
    cv.px(4, 6, c("red", 4))
    cv.px(5, 6, c("white", 6))
    cv.px(6, 7, c("white", 6))
    cv.px(7, 6, c("teal", 5))
    cv.px(8, 7, c("red", 4))
    cv.px(9, 6, c("white", 6))

    # 4. Stereo Speaker Brow & Recessed Glowing Fighting CRT Screen (y=8..16)
    cv.hline(2, 11, 8, c("white", 5))
    cv.vline(2, 8, 16, c("white", 6))        # sunlit left fiberglass cheek
    cv.vline(11, 8, 16, c("coolwhite", 4))   # right fiberglass cheek
    cv.vline(12, 8, 16, c("coolwhite", 2))   # 3/4 right side body
    # Stereo speaker grille dots at y=8
    for sx in (3, 4, 9, 10):
        cv.px(sx, 8, c("kuro", 2))

    # Dark recessed monitor bezel (x=3..10, y=9..16)
    cv.rect(3, 9, 10, 16, c("kuro", 0))
    # Curved 29" CRT screen (x=4..9, y=9..15): Cyan/Red retro 2D fighter!
    cv.rect(4, 10, 9, 14, c("glass", 3))
    cv.hline(4, 9, 10, c("glass", 5))        # bright sky-cyan stage upper glow
    # P1/P2 yellow & red health bars + KO timer at y=9
    cv.px(4, 9, c("yellow", 5))
    cv.px(5, 9, c("yellow", 4))
    cv.px(6, 9, c("red", 5))                 # center KO timer
    cv.px(7, 9, c("white", 6))
    cv.px(8, 9, c("yellow", 5))
    cv.px(9, 9, c("red", 4))
    # CRT glass corner catchlight
    cv.px(4, 10, c("white", 6))
    # P1 white/crimson fighter on left (x=4..5, y=12..14) + cyan fireball (x=6..7, y=12..13)
    cv.px(5, 12, c("red", 4))                # headband
    cv.px(4, 13, c("white", 6))              # gi torso
    cv.px(5, 13, c("white", 5))
    cv.px(4, 14, c("white", 4))
    cv.px(6, 12, c("glass", 6))              # glowing cyan hadouken aura
    cv.px(7, 12, c("white", 6))              # fireball core
    cv.px(6, 13, c("teal", 5))
    # P2 crimson/amber fighter on right (x=8..9, y=12..14)
    cv.px(8, 12, c("yellow", 5))
    cv.px(8, 13, c("red", 5))
    cv.px(9, 13, c("red", 3))
    cv.px(9, 14, c("orange", 4))
    # Stage floor at y=15
    cv.hline(4, 9, 15, c("steel", 3))
    cv.hline(5, 8, 15, c("teal", 4))

    # 5. Protruding Angled 2-Player Joystick/Button Control Deck (y=17..21, juts out!)
    cv.vline(0, 18, 21, c("coolwhite", 0))   # jutting left silhouette
    cv.px(1, 17, c("coolwhite", 1))
    cv.rect(1, 18, 12, 20, c("white", 6))    # sunlit 3/4 control panel surface
    cv.hline(2, 11, 17, c("coolwhite", 4))   # rear panel hinge seam
    cv.vline(12, 18, 20, c("coolwhite", 3))  # right deck edge
    cv.vline(13, 18, 21, c("coolwhite", 1))  # jutting right 3/4 side return
    cv.px(14, 19, c("kuro", 1))

    # Astro City lime-green trim & 2P joysticks + 6-button layouts
    cv.px(2, 18, c("green", 4))
    cv.px(11, 18, c("green", 4))
    # P1 (left): magenta-red balltop stick + lime buttons
    cv.px(3, 19, c("kuro", 2))               # stick shaft
    cv.px(3, 18, c("pink", 5))               # P1 balltop
    cv.px(5, 18, c("green", 5))              # P1 buttons
    cv.px(6, 18, c("green", 4))
    cv.px(5, 19, c("green", 4))
    cv.px(6, 19, c("teal", 5))
    # P2 (right): pink/cyan balltop stick + pink buttons
    cv.px(8, 19, c("kuro", 2))               # stick shaft
    cv.px(8, 18, c("red", 4))                # P2 balltop
    cv.px(10, 18, c("pink", 5))              # P2 buttons
    cv.px(11, 18, c("pink", 4))
    cv.px(10, 19, c("pink", 4))
    cv.px(11, 19, c("yellow", 5))

    # Rounded front lip & underside shadow of protruding control deck (y=20..22)
    cv.hline(1, 12, 20, c("white", 5))
    cv.hline(1, 6, 20, c("white", 6))
    cv.hline(1, 12, 21, c("coolwhite", 2))
    cv.hline(2, 11, 22, c("coolwhite", 1))   # cast shadow under jutting deck!

    # 6. Lower White Base, Service Hatch & 100-Yen Coin Door (y=23..29)
    cv.rect(2, 23, 11, 27, c("white", 5))
    cv.vline(2, 23, 27, c("white", 6))
    cv.vline(11, 23, 27, c("coolwhite", 4))
    cv.vline(12, 22, 28, c("coolwhite", 2))  # 3/4 right side wall

    # Left recessed steel PCB service door (x=3..6, y=23..27)
    cv.rect(3, 23, 6, 27, c("coolwhite", 3))
    cv.rect(4, 24, 5, 26, c("white", 4))
    cv.px(6, 25, c("steel", 2))              # key cylinder

    # Right coin door & glowing red 100-yen coin return (x=8..10, y=23..27)
    cv.rect(8, 23, 10, 27, c("kuro", 1))
    cv.px(9, 24, c("red", 5))                # glowing 100¥ coin reject button!
    cv.px(8, 24, c("steel", 4))
    cv.hline(8, 10, 26, c("steel", 3))       # coin return cup

    # Grounded dark plinth & leveling feet (y=28..29)
    cv.hline(2, 12, 28, c("kuro", 2))
    cv.hline(1, 13, 29, c("kuro", 0))
    cv.hline(5, 8, 29, c("asphalt", 0))

    return cv.save("jp-ogv2-in-am-arcade-n.png")


# ---------------------------------------------------------------------------
# 2. jp-ogv2-in-am-crane.png (16x32, 1x2)
# Single UFO Catcher claw machine in 3/4 top-down
# ---------------------------------------------------------------------------
def build_ufo_crane_single(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded floor shadow
    cv.shadow_16x32()

    # 2. Outer pastel-pink & white silhouette + 3/4 right depth
    cv.hline(2, 11, 1, c("pink", 1))
    cv.px(12, 2, c("pink", 1))
    cv.vline(1, 2, 28, c("pink", 0))
    cv.vline(13, 3, 28, c("pink", 0))

    # 3. Pastel-Pink & White Roof Cap with Clear 3/4 Top Depth (y=2..7, 6px deep)
    cv.rect(2, 2, 11, 6, c("pink", 4))
    cv.hline(2, 10, 2, c("pink", 5))         # sunlit NW pastel-pink crest
    cv.vline(2, 2, 6, c("pink", 5))
    cv.vline(11, 2, 6, c("pink", 3))
    cv.vline(12, 3, 7, c("pink", 2))         # 3/4 right side canopy return
    # Raised white acrylic skylight dome on 3/4 roof (x=4..9, y=3..5)
    cv.rect(4, 3, 9, 5, c("white", 5))
    cv.hline(4, 8, 3, c("white", 6))
    cv.px(5, 4, c("pink", 5))
    cv.px(8, 4, c("yellow", 5))

    # Glowing UFO Catcher marquee header (y=7..8)
    cv.hline(2, 11, 7, c("white", 6))
    cv.hline(2, 11, 8, c("pink", 4))
    cv.px(3, 8, c("yellow", 5))              # star pip
    cv.px(5, 8, c("white", 6))               # UFO lettering pips
    cv.px(6, 8, c("teal", 5))
    cv.px(7, 8, c("white", 6))
    cv.px(9, 8, c("yellow", 5))
    cv.px(12, 8, c("pink", 2))

    # 4. Clear Glass Showcase with Gantry Crane Claw & Cute Plush Prizes (y=9..19)
    cv.vline(2, 9, 19, c("white", 6))        # slim sunlit white front-left post
    cv.vline(11, 9, 19, c("white", 4))       # slim front-right post
    cv.vline(12, 9, 19, c("glass", 4))       # 3/4 clear side glass panel!
    cv.vline(13, 9, 19, c("glass", 1))       # glass-tinted right edge!

    # Bright airy showcase interior (x=3..10, y=9..19)
    cv.rect(3, 9, 10, 19, c("glass", 5))
    cv.rect(4, 10, 9, 14, c("glass", 6))     # bright upper showcase illumination
    cv.hline(3, 10, 9, c("white", 6))        # top fluorescent tube

    # Overhead XY chrome gantry rail (y=10) & open 3-prong UFO claw (x=5..8, y=10..13)
    cv.hline(3, 10, 10, c("steel", 3))
    cv.rect(6, 10, 7, 11, c("pink", 4))      # pink UFO carriage
    cv.px(6, 10, c("yellow", 5))
    cv.px(6, 12, c("steel", 4))              # central drop cable/hub
    cv.px(7, 12, c("white", 6))
    cv.px(5, 13, c("steel", 5))              # left claw prong
    cv.px(8, 13, c("steel", 5))              # right claw prong
    cv.px(5, 14, c("pink", 5))               # pink rubber claw tips!
    cv.px(8, 14, c("pink", 5))

    # Cute colorful plushies piled inside (y=15..19) + front-left acrylic drop fence
    # Plush 1: Sunny yellow chick/bear plush (x=6..8, y=15..17)
    cv.rect(6, 15, 8, 17, c("yellow", 5))
    cv.px(6, 15, c("white", 6))
    cv.px(7, 16, c("orange", 4))             # cute beak/snout
    cv.px(8, 17, c("yellow", 4))
    # Plush 2: Pastel pink bunny plush on right (x=8..10, y=16..18)
    cv.px(9, 15, c("pink", 5))               # bunny ear!
    cv.rect(8, 16, 10, 18, c("pink", 5))
    cv.px(9, 17, c("white", 6))              # white belly
    cv.px(10, 18, c("pink", 3))
    # Plush 3: Mint-aqua cat/slime plush on left (x=4..6, y=16..18)
    cv.rect(4, 16, 6, 18, c("teal", 5))
    cv.px(4, 16, c("white", 6))
    cv.px(5, 18, c("teal", 3))
    # Clear prize-chute partition fence on front-left (x=3..5, y=17..19)
    cv.hline(3, 5, 17, c("white", 6))
    cv.vline(5, 17, 19, c("coolwhite", 4))
    cv.rect(3, 18, 4, 19, c("glass", 3))     # dark drop hole opening
    cv.hline(6, 10, 19, c("pink", 5))        # plush display floor mat

    # 5. Protruding Angled Joystick/Button Panel (y=20..22, 3px 3/4 control deck)
    cv.vline(0, 20, 21, c("pink", 0))
    cv.rect(1, 20, 12, 21, c("white", 6))
    cv.hline(1, 11, 21, c("pink", 5))
    cv.px(3, 20, c("yellow", 5))             # Button 1 (Rightward)
    cv.px(4, 20, c("orange", 4))
    cv.px(6, 20, c("pink", 5))               # Button 2 (Backward)
    cv.px(7, 20, c("red", 4))
    cv.px(9, 20, c("teal", 5))               # 100¥ LED credit indicator
    cv.px(10, 20, c("steel", 4))             # coin slot
    cv.hline(2, 12, 22, c("pink", 2))        # deck underside lip

    # 6. Lower Pastel-Pink & White Base + Prize Drop Chute (y=23..29)
    cv.rect(2, 23, 11, 27, c("white", 5))
    cv.vline(2, 23, 27, c("pink", 5))        # pink decorative left trim
    cv.vline(11, 23, 27, c("pink", 4))       # pink right trim
    cv.vline(12, 22, 28, c("pink", 2))       # 3/4 right side return

    # Recessed prize retrieval chute on left (x=3..7, y=24..27)
    cv.rect(3, 24, 7, 27, c("kuro", 0))
    cv.hline(3, 7, 24, c("steel", 4))
    cv.hline(4, 6, 25, c("pink", 3))         # internal pink chute bounce
    cv.hline(3, 7, 27, c("steel", 5))

    # Coin door on right (x=9..10, y=24..26)
    cv.rect(9, 24, 10, 26, c("steel", 3))
    cv.px(9, 24, c("red", 4))                # 100¥ sticker

    # Grounded base & caster feet (y=28..29)
    cv.hline(2, 12, 28, c("pink", 1))
    cv.hline(1, 13, 29, c("kuro", 0))
    cv.hline(5, 8, 29, c("asphalt", 0))

    return cv.save("jp-ogv2-in-am-crane.png")


# ---------------------------------------------------------------------------
# 3. jp-ogv2-in-am-crane-big.png (32x32, 2x2)
# Wide double-wide UFO Catcher claw machine in 3/4 top-down
# ---------------------------------------------------------------------------
def build_ufo_crane_big(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # 1. Grounded 2-tile floor shadow
    cv.shadow_wide(2, 29, 30, 31, 26)

    # 2. Outer sky-blue & white silhouette + 3/4 right depth (x=1..30, y=1..29)
    cv.hline(2, 28, 1, c("blue", 1))
    cv.px(29, 2, c("blue", 1))
    cv.vline(1, 2, 28, c("navy", 0))
    cv.vline(30, 3, 28, c("navy", 0))

    # 3. Broad Sky-Blue & White Top Light Canopy (y=2..7, 6px deep 3/4 roof)
    cv.rect(2, 2, 28, 6, c("blue", 4))
    cv.hline(2, 27, 2, c("blue", 5))         # sunlit NW sky-blue canopy crest
    cv.vline(2, 2, 6, c("white", 6))         # bright left bevel
    cv.vline(15, 2, 6, c("blue", 3))         # center twin-unit seam
    cv.vline(28, 2, 6, c("blue", 3))
    cv.vline(29, 3, 7, c("blue", 2))         # 3/4 right canopy slope

    # Twin glowing white skylight domes on top roof (left x=4..13, right x=17..26)
    for dx0, dx1 in ((4, 13), (17, 26)):
        cv.rect(dx0, 3, dx1, 5, c("white", 5))
        cv.hline(dx0, dx1 - 1, 3, c("white", 6))
        cv.hline(dx0 + 2, dx1 - 2, 4, c("glass", 6))

    # Glowing twin marquee header fascia (y=7..8)
    cv.hline(2, 28, 7, c("white", 6))
    cv.hline(2, 28, 8, c("blue", 4))
    # Center winged UFO badge (x=13..17, y=7..8) + side lettering pips
    cv.hline(13, 17, 7, c("yellow", 5))
    cv.px(15, 7, c("white", 6))
    cv.hline(14, 16, 8, c("pink", 5))
    for lx in (4, 5, 7, 9, 10, 20, 21, 23, 25, 26):
        cv.px(lx, 8, c("white", 6))
    cv.px(6, 8, c("teal", 5))
    cv.px(22, 8, c("teal", 5))
    cv.px(29, 8, c("blue", 2))

    # 4. Panoramic Glass Showcase, Twin Claw Tracks & Prizes (y=9..19)
    cv.vline(2, 9, 19, c("white", 6))        # slim sunlit left post
    cv.vline(15, 9, 19, c("coolwhite", 5))   # slim center glass mullion
    cv.vline(28, 9, 19, c("coolwhite", 4))   # slim right post
    cv.vline(29, 9, 19, c("glass", 3))       # 3/4 side glass panel!
    cv.vline(30, 9, 19, c("glass", 1))

    # Illuminated showcase interior
    cv.rect(3, 9, 14, 19, c("glass", 5))
    cv.rect(16, 9, 27, 19, c("glass", 5))
    cv.hline(3, 14, 9, c("white", 6))
    cv.hline(16, 27, 9, c("white", 6))
    # Glass corner catchlights
    cv.px(3, 10, c("white", 6))
    cv.px(4, 10, c("glass", 6))
    cv.px(16, 10, c("white", 6))

    # --- LEFT BAY (x=3..14): Twin-Prong Claw over Giant Pastel Plushies ---
    cv.hline(3, 14, 10, c("steel", 3))       # left XY gantry track
    cv.rect(8, 10, 10, 11, c("blue", 4))     # sky-blue carriage
    cv.px(9, 10, c("yellow", 5))
    cv.px(9, 12, c("steel", 4))              # cable
    cv.px(7, 13, c("steel", 5))              # wide twin claw arms
    cv.px(8, 12, c("white", 6))
    cv.px(10, 12, c("white", 6))
    cv.px(11, 13, c("steel", 5))
    cv.px(7, 14, c("pink", 5))
    cv.px(11, 14, c("pink", 5))

    # Jumbo pastel plushies in Left Bay (y=15..19) + front-left chute guard (x=3..6)
    # Big pink round mascot plush (x=7..10, y=15..18)
    cv.rect(7, 15, 10, 18, c("pink", 5))
    cv.px(7, 15, c("white", 6))
    cv.px(8, 17, c("red", 4))                # rosy cheek
    cv.px(10, 18, c("pink", 3))
    # Golden-amber bear/dog plush (x=11..14, y=15..18)
    cv.rect(11, 15, 14, 18, c("yellow", 5))
    cv.px(11, 15, c("white", 6))
    cv.px(12, 16, c("orange", 4))
    cv.px(14, 18, c("orange", 3))
    # Mint plush peeking behind chute (x=4..6, y=15..16)
    cv.rect(4, 15, 6, 16, c("teal", 5))
    # Clear acrylic drop-box guard (x=3..6, y=17..19)
    cv.hline(3, 6, 17, c("white", 6))
    cv.vline(6, 17, 19, c("coolwhite", 4))
    cv.rect(3, 18, 5, 19, c("glass", 2))
    cv.hline(7, 14, 19, c("white", 5))

    # --- RIGHT BAY (x=16..27): Claw Track over Boxed Anime Figures ---
    cv.hline(16, 27, 10, c("steel", 3))      # right XY gantry track
    cv.rect(20, 10, 22, 11, c("pink", 4))    # carriage
    cv.px(21, 10, c("white", 6))
    cv.px(21, 12, c("steel", 4))
    cv.px(19, 13, c("steel", 5))
    cv.px(20, 12, c("white", 6))
    cv.px(22, 12, c("white", 6))
    cv.px(23, 13, c("steel", 5))
    cv.px(19, 14, c("yellow", 5))
    cv.px(23, 14, c("yellow", 5))

    # Pink/white tension bridge bars ("hashiwatashi") & colorful figure boxes (y=15..19)
    cv.hline(16, 23, 17, c("pink", 4))
    # Box 1: Crimson/gold mecha figure box (x=16..19, y=15..18)
    cv.rect(16, 15, 19, 18, c("red", 4))
    cv.hline(16, 19, 15, c("yellow", 5))
    cv.rect(17, 16, 18, 17, c("white", 6))
    # Box 2: Cobalt/aqua idol figure box tilted on bars (x=20..23, y=15..18)
    cv.rect(20, 15, 23, 18, c("blue", 4))
    cv.hline(20, 23, 15, c("white", 6))
    cv.px(21, 16, c("pink", 5))
    cv.px(22, 16, c("teal", 5))
    # Right prize drop chute (x=24..27, y=17..19)
    cv.hline(24, 27, 17, c("white", 6))
    cv.vline(24, 17, 19, c("coolwhite", 4))
    cv.rect(25, 18, 27, 19, c("glass", 2))
    cv.hline(16, 23, 19, c("white", 5))

    # 5. Dual Protruding Angled Control Decks (y=20..22, juts forward!)
    cv.vline(0, 20, 21, c("navy", 0))
    cv.rect(1, 20, 29, 21, c("white", 6))
    cv.hline(1, 28, 21, c("blue", 4))
    cv.px(15, 20, c("coolwhite", 4))
    # Left player controls (x=4..12)
    cv.px(4, 20, c("pink", 5))               # left joystick/button 1
    cv.px(5, 20, c("yellow", 5))
    cv.px(7, 20, c("teal", 5))               # button 2
    cv.px(8, 20, c("blue", 5))
    cv.px(11, 20, c("red", 4))               # 100¥ LED
    # Center IC card reader pad (x=14..16)
    cv.rect(14, 20, 16, 21, c("yellow", 4))
    cv.px(15, 20, c("yellow", 5))
    # Right player controls (x=19..26)
    cv.px(19, 20, c("red", 4))
    cv.px(21, 20, c("yellow", 5))
    cv.px(22, 20, c("pink", 5))
    cv.px(24, 20, c("teal", 5))
    cv.px(25, 20, c("blue", 5))
    cv.hline(2, 29, 22, c("blue", 2))        # deck underside shadow

    # 6. Lower White & Sky-Blue Base with Twin Prize Doors (y=23..29)
    cv.rect(2, 23, 28, 27, c("white", 5))
    cv.vline(2, 23, 27, c("blue", 5))
    cv.vline(3, 23, 27, c("white", 6))
    cv.vline(28, 23, 27, c("blue", 4))
    cv.vline(29, 22, 28, c("blue", 2))       # 3/4 right side wall

    # Left wide prize retrieval door (x=4..10, y=24..27)
    cv.rect(4, 24, 10, 27, c("kuro", 0))
    cv.hline(4, 10, 24, c("steel", 4))
    cv.hline(5, 9, 25, c("glass", 4))
    cv.hline(4, 10, 27, c("steel", 5))

    # Center dual chrome coin doors (x=12..18, y=24..27)
    cv.rect(12, 24, 14, 26, c("steel", 3))
    cv.px(13, 24, c("red", 4))
    cv.vline(15, 23, 27, c("blue", 4))
    cv.rect(16, 24, 18, 26, c("steel", 3))
    cv.px(17, 24, c("red", 4))

    # Right wide prize retrieval door (x=20..26, y=24..27)
    cv.rect(20, 24, 26, 27, c("kuro", 0))
    cv.hline(20, 26, 24, c("steel", 4))
    cv.hline(21, 25, 25, c("glass", 4))
    cv.hline(20, 26, 27, c("steel", 5))

    # Grounded plinth & caster feet (y=28..29)
    cv.hline(2, 29, 28, c("navy", 1))
    cv.hline(1, 30, 29, c("navy", 0))
    cv.hline(6, 12, 29, c("asphalt", 0))
    cv.hline(19, 25, 29, c("asphalt", 0))

    return cv.save("jp-ogv2-in-am-crane-big.png")


# ---------------------------------------------------------------------------
# 4. jp-ogv2-in-am-exchange.png (16x32, 1x2)
# Game-center yen-to-medal/coin changer machine in 3/4 top-down
# ---------------------------------------------------------------------------
def build_coin_exchange(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded floor shadow
    cv.shadow_16x32()

    # 2. Heavy steel cabinet silhouette & 3/4 right return
    cv.hline(2, 11, 1, c("steel", 1))
    cv.px(12, 2, c("steel", 1))
    cv.vline(1, 2, 28, c("kuro", 0))
    cv.vline(13, 3, 28, c("kuro", 0))

    # 3. Visible Metallic Top Roof Slab (y=2..6, 5px deep 3/4 slab + status beacon)
    cv.rect(2, 2, 11, 6, c("steel", 4))
    cv.hline(2, 10, 2, c("coolwhite", 5))    # sunlit NW brushed-steel crest
    cv.vline(2, 2, 6, c("coolwhite", 5))
    cv.vline(11, 2, 6, c("steel", 3))
    cv.vline(12, 3, 6, c("steel", 2))        # 3/4 right steel roof slope
    # Recessed top security lock seam & amber service lamp
    cv.hline(4, 9, 4, c("steel", 2))
    cv.hline(4, 9, 5, c("steel", 5))
    cv.rect(6, 2, 7, 3, c("orange", 5))      # glowing amber top indicator lamp
    cv.px(6, 2, c("yellow", 5))
    cv.hline(2, 11, 6, c("white", 6))        # crisp front top brow

    # 4. Bright Amber/Red "CHANGE / 両替" Header Bar (y=7..10)
    cv.rect(2, 7, 11, 10, c("red", 4))
    cv.hline(2, 11, 7, c("orange", 5))
    cv.hline(2, 11, 10, c("red", 2))
    cv.vline(12, 7, 10, c("red", 2))         # 3/4 right side return of header
    # Crisp glowing yellow/white "¥ CHANGE" lettering pips
    for lx, ly, col in (
        (3, 8, c("yellow", 5)),
        (3, 9, c("yellow", 4)),
        (5, 8, c("white", 6)),
        (6, 8, c("yellow", 5)),
        (6, 9, c("white", 6)),
        (8, 8, c("white", 6)),
        (9, 9, c("yellow", 5)),
        (10, 8, c("yellow", 5)),
    ):
        cv.px(lx, ly, col)

    # 5. Recessed Instrument Face: Glowing LCD Screen & Bill Acceptor (y=11..20)
    cv.vline(2, 11, 20, c("white", 6))       # sunlit white/metallic left frame
    cv.vline(11, 11, 20, c("steel", 4))      # right frame
    cv.vline(12, 11, 28, c("steel", 2))      # 3/4 brushed-steel right side wall
    cv.px(12, 16, c("steel", 1))

    cv.rect(3, 11, 10, 20, c("kuro", 1))     # dark recessed control bay
    # Glowing cyan LCD instruction screen on left (x=3..7, y=12..15)
    cv.rect(3, 12, 7, 15, c("glass", 5))
    cv.hline(3, 7, 12, c("white", 6))
    cv.px(4, 13, c("teal", 5))
    cv.px(5, 13, c("white", 6))
    cv.px(6, 14, c("yellow", 5))             # 1000¥ -> 10x100¥ icon
    cv.hline(3, 7, 15, c("teal", 3))

    # Red LED stock indicator on upper right (x=8..10, y=12..13)
    cv.rect(8, 12, 10, 13, c("kuro", 0))
    cv.px(8, 12, c("red", 5))
    cv.px(9, 12, c("orange", 5))
    cv.px(10, 13, c("green", 4))

    # Illuminated emerald-green bill acceptor bezel (x=7..10, y=15..17)
    cv.rect(7, 15, 10, 17, c("green", 4))
    cv.hline(8, 9, 16, c("kuro", 0))         # bill entry slit!
    cv.px(7, 15, c("green", 5))

    # 500-yen coin slot & medal/coin selection buttons (y=17..19)
    cv.px(4, 17, c("steel", 5))              # 500¥ slot
    cv.px(5, 17, c("yellow", 5))
    cv.hline(4, 9, 19, c("orange", 4))       # amber/gold medal payout bar
    cv.px(4, 19, c("yellow", 5))
    cv.px(7, 19, c("yellow", 5))

    # 6. Brushed Steel Coin Cup Tray & Heavy Lower Vault (y=21..29)
    cv.hline(2, 11, 21, c("orange", 4))      # amber waist accent band
    cv.hline(2, 5, 21, c("yellow", 5))

    cv.rect(2, 22, 11, 27, c("steel", 4))
    cv.vline(2, 22, 27, c("coolwhite", 5))
    cv.vline(11, 22, 27, c("steel", 3))

    # Protruding 3/4 Brushed-Steel Coin/Medal Cup Tray (x=3..10, y=22..25)
    cv.rect(3, 22, 10, 24, c("kuro", 0))     # deep coin hopper mouth
    cv.hline(3, 10, 22, c("steel", 3))
    # Gleaming gold medals & silver 100¥ coins sitting in the tray!
    cv.px(4, 24, c("yellow", 5))
    cv.px(5, 24, c("orange", 4))
    cv.px(6, 23, c("yellow", 5))
    cv.px(7, 24, c("white", 6))
    cv.px(8, 24, c("yellow", 4))
    # Curved protruding stainless cup lip (y=25)
    cv.hline(2, 10, 25, c("coolwhite", 5))
    cv.hline(3, 9, 26, c("steel", 2))        # underside shadow of cup lip

    # Vault keyhole & heavy steel base plinth (y=27..29)
    cv.px(9, 27, c("kuro", 1))
    cv.hline(2, 12, 28, c("steel", 1))
    cv.hline(1, 13, 29, c("kuro", 0))
    cv.hline(5, 8, 29, c("asphalt", 0))

    return cv.save("jp-ogv2-in-am-exchange.png")


# ---------------------------------------------------------------------------
# 5. jp-ogv2-in-am-medal-pusher.png (32x48, 2x3)
# Flashy multi-tier arcade medal-pusher machine in 3/4 top-down
# ---------------------------------------------------------------------------
def build_medal_pusher(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 48, ramps)
    c = cv.c

    # 1. Grounded bottom-right floor shadow
    cv.shadow_wide(2, 44, 30, 47, 39)

    # 2. Ornate Glowing Crimson-and-Gold Arch Crown Roof with Clear 3/4 Depth (y=1..11)
    # Central raised golden jackpot crown (x=9..21, y=1..4)
    cv.hline(11, 19, 1, c("yellow", 2))
    cv.rect(9, 2, 21, 4, c("yellow", 4))
    cv.hline(10, 20, 2, c("yellow", 5))
    cv.px(15, 2, c("white", 6))              # central crown diamond glint
    cv.px(13, 3, c("red", 5))                # ruby crown inlays
    cv.px(15, 3, c("teal", 5))               # cyan jewel
    cv.px(17, 3, c("red", 5))

    # Deep 3/4 Crimson & Gold Stepped Roof Canopy (x=2..28, y=4..10, 7px deep + crown = 10px!)
    cv.hline(3, 27, 3, c("maple", 1))
    cv.vline(1, 5, 44, c("maple", 0))
    cv.vline(30, 6, 44, c("maple", 0))
    cv.rect(2, 4, 28, 9, c("red", 3))
    cv.hline(3, 27, 4, c("yellow", 5))       # sunlit NW golden roof rim
    cv.hline(3, 27, 5, c("red", 4))
    # Golden radial ribs across the 3/4 crimson roof plane (proving unmistakable top surface!)
    for rx in (3, 8, 15, 22, 27):
        cv.vline(rx, 4, 9, c("yellow", 4) if rx < 20 else c("orange", 4))
    cv.vline(2, 4, 9, c("yellow", 5))        # sunlit left gold roof bezel
    cv.vline(29, 5, 11, c("maple", 2))       # 3/4 right side crown return

    # Chasing marquee bulb eave & crimson jackpot fascia (y=9..11)
    cv.hline(2, 28, 9, c("orange", 4))
    for bx in range(3, 28):
        bulb = c("white", 6) if bx % 4 == 0 else (c("yellow", 5) if bx % 2 == 0 else c("red", 4))
        cv.px(bx, 10, bulb)
    cv.hline(2, 28, 11, c("red", 2))
    cv.hline(10, 20, 11, c("yellow", 5))     # JACKPOT banner bar

    # 3. Central Jackpot Wheel Display & Twin Illuminated Turrets (y=12..23)
    # Flanking gold-and-crimson striped light columns (x=2..4 and x=26..28)
    for col_x, is_left in ((2, True), (26, False)):
        cv.rect(col_x, 12, col_x + 2, 23, c("red", 3))
        cv.vline(col_x + 1, 12, 23, c("yellow", 5) if is_left else c("yellow", 4))
        for ly in (13, 16, 19, 22):
            cv.px(col_x + 1, ly, c("white", 6))
    cv.vline(29, 12, 43, c("maple", 1))      # 3/4 right side cabinet return wall

    # Deep backlit upper display cabinet (x=5..25, y=12..23)
    cv.rect(5, 12, 25, 23, c("navy", 0))
    # Side bonus LED towers (x=6..8 and x=22..24)
    for tx in (6, 22):
        cv.rect(tx, 13, tx + 2, 22, c("navy", 2))
        cv.px(tx + 1, 14, c("pink", 5))
        cv.px(tx + 1, 16, c("teal", 5))
        cv.px(tx + 1, 18, c("yellow", 5))
        cv.px(tx + 1, 20, c("green", 5))
        cv.px(tx + 1, 21, c("orange", 5))

    # Central Circular Jackpot Roulette Wheel (x=10..20, y=12..22, 11x11 px!)
    # Outer golden ring
    cv.hline(12, 18, 12, c("yellow", 5))
    cv.hline(12, 18, 22, c("orange", 4))
    cv.vline(10, 14, 20, c("yellow", 5))
    cv.vline(20, 14, 20, c("orange", 4))
    for gx, gy in ((11, 13), (19, 13), (11, 21), (19, 21)):
        cv.px(gx, gy, c("yellow", 4))
    # Colorful roulette pie segments inside wheel (x=11..19, y=13..21)
    cv.rect(12, 13, 14, 16, c("red", 4))     # NW crimson wedge
    cv.rect(16, 13, 18, 16, c("teal", 5))    # NE cyan wedge
    cv.rect(11, 16, 13, 18, c("yellow", 5))  # W gold wedge
    cv.rect(17, 16, 19, 18, c("pink", 5))    # E magenta-pink wedge
    cv.rect(12, 18, 14, 21, c("blue", 4))    # SW cobalt wedge
    cv.rect(16, 18, 18, 21, c("green", 4))   # SE emerald wedge
    cv.vline(15, 13, 21, c("white", 6))      # vertical spoke highlight
    cv.hline(11, 19, 17, c("white", 5))      # horizontal spoke
    # Top crimson jackpot stopper arrow + glowing center hub
    cv.px(15, 12, c("red", 5))
    cv.px(15, 13, c("red", 5))
    cv.rect(14, 16, 16, 18, c("yellow", 5))
    cv.px(15, 17, c("white", 6))

    # 4. Terraced Gleaming Gold-Coin Pusher Bed Angled Forward in 3/4 (y=24..35)
    # Angled glass & gold side showcase rails (x=2..3 and x=27..28)
    cv.vline(2, 24, 35, c("yellow", 5))
    cv.vline(3, 24, 35, c("glass", 6))
    cv.vline(27, 24, 35, c("glass", 4))
    cv.vline(28, 24, 35, c("orange", 4))

    # Dark interior showcase playfield + side coin-drop house chutes (x=4..5 & x=25..26)
    cv.rect(4, 24, 26, 35, c("kuro", 0))
    # Side coin-drop chutes with metallic guide rails
    cv.vline(6, 25, 34, c("steel", 3))
    cv.vline(24, 25, 34, c("steel", 3))
    cv.px(5, 28, c("yellow", 4))             # stray falling medal in left chute
    cv.px(25, 31, c("yellow", 4))            # stray falling medal in right chute

    # --- TIER 1: Upper Moving Pusher Deck (x=7..23, y=24..29) ---
    cv.hline(7, 23, 24, c("red", 4))         # crimson pusher back-wall bar
    cv.rect(7, 25, 23, 28, c("yellow", 4))   # carpet of gold medals
    # Crisp overlapping coin highlights, shadows & glowing bonus orb!
    for cy in range(25, 29):
        for cx in range(7, 24):
            h_mod = (cx * 3 + cy * 5) % 7
            if h_mod in (0, 1):
                cv.px(cx, cy, c("yellow", 5))
            elif h_mod == 2:
                cv.px(cx, cy, c("cream", 6))
            elif h_mod in (3, 4):
                cv.px(cx, cy, c("orange", 4))
    # Shiny cyan & pink jackpot bonus orbs perched on upper coins!
    cv.rect(11, 26, 12, 27, c("teal", 5))
    cv.px(11, 26, c("white", 6))
    cv.rect(18, 25, 19, 26, c("pink", 5))
    cv.px(18, 25, c("white", 6))
    # Stepped 3/4 front cliff of upper pusher shelf (y=29)
    cv.hline(7, 23, 29, c("orange", 2))
    for cx in (8, 10, 13, 15, 17, 20, 22):
        cv.px(cx, 29, c("yellow", 5))        # overhanging coins on upper step!

    # --- TIER 2: Lower Main Pusher Bed (x=7..23, y=30..35) ---
    cv.rect(7, 30, 23, 34, c("yellow", 4))
    for cy in range(30, 35):
        for cx in range(7, 24):
            h_mod = (cx * 5 + cy * 3) % 6
            if h_mod in (0, 1):
                cv.px(cx, cy, c("yellow", 5))
            elif h_mod == 2:
                cv.px(cx, cy, c("white", 6) if cy == 31 and cx in (10, 16, 21) else c("cream", 6))
            elif h_mod == 3:
                cv.px(cx, cy, c("orange", 4))
            elif h_mod == 4:
                cv.px(cx, cy, c("yellow", 3))
    # Front stainless drop lip with teetering gold medals (y=35)
    cv.hline(4, 26, 35, c("steel", 4))
    for cx in (8, 9, 12, 14, 15, 18, 21, 22):
        cv.px(cx, 35, c("yellow", 5))

    # 5. Protruding Angled Player Control Bumper & Dual Coin Launchers (y=36..38)
    cv.vline(0, 36, 38, c("maple", 0))
    cv.rect(1, 36, 28, 37, c("red", 4))
    cv.hline(1, 27, 36, c("red", 5))         # sunlit cushioned red armrest
    # Left & Right swivel chrome medal-entry shooters + center spin button
    cv.rect(6, 36, 8, 37, c("steel", 5))
    cv.px(7, 36, c("white", 6))
    cv.rect(14, 36, 16, 37, c("teal", 5))    # glowing cyan spin/feature button
    cv.px(15, 36, c("white", 6))
    cv.rect(21, 36, 23, 37, c("steel", 5))
    cv.px(22, 36, c("white", 6))
    cv.hline(1, 28, 38, c("maple", 1))       # underside shadow of jutting rail

    # 6. Ornate Crimson & Gold Base Cabinet with Twin Payout Hoppers (y=39..45)
    cv.rect(2, 39, 28, 43, c("red", 2))
    cv.vline(2, 39, 43, c("yellow", 4))      # gold corner trim
    cv.vline(15, 39, 43, c("yellow", 3))     # center gold molding
    cv.vline(28, 39, 43, c("orange", 3))

    # Twin recessed medal payout hoppers (left x=5..11, right x=18..24, y=40..43)
    for hx0, hx1 in ((5, 11), (18, 24)):
        cv.rect(hx0, 40, hx1, 43, c("kuro", 0))
        cv.hline(hx0, hx1, 40, c("steel", 3))
        cv.px(hx0 + 2, 42, c("yellow", 5))   # won medals glinting in tray
        cv.px(hx0 + 4, 42, c("orange", 4))
        cv.hline(hx0, hx1, 43, c("steel", 5))

    # Grounded base plinth (y=44..45)
    cv.hline(2, 29, 44, c("maple", 1))
    cv.hline(1, 30, 45, c("kuro", 0))
    cv.hline(7, 13, 45, c("asphalt", 0))
    cv.hline(18, 24, 45, c("asphalt", 0))

    return cv.save("jp-ogv2-in-am-medal-pusher.png")


# ---------------------------------------------------------------------------
# 6. jp-ogv2-in-am-pachinko-n.png (16x32, 1x2)
# Japanese pachinko/pachislot parlor cabinet in 3/4 top-down
# ---------------------------------------------------------------------------
def build_pachinko_cabinet(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(16, 32, ramps)
    c = cv.c

    # 1. Grounded floor shadow
    cv.shadow_16x32()

    # 2. Overhead Parlor Data Lamp ("Data-Hyojiki") on Top Roof (x=4..9, y=1..3)
    cv.rect(4, 1, 9, 3, c("kuro", 1))
    cv.px(4, 1, c("red", 5))                 # left jackpot call bar
    cv.px(5, 1, c("yellow", 5))
    cv.hline(6, 7, 1, c("white", 6))
    cv.px(8, 1, c("yellow", 5))
    cv.px(9, 1, c("red", 5))                 # right jackpot call bar
    cv.hline(5, 8, 2, c("teal", 5))          # cyan digital spin counter

    # 3. Beveled Dark-Chrome Top Cap in 3/4 View (y=3..7, 5px slab + 2px lamp = 7px!)
    cv.vline(1, 3, 28, c("kuro", 0))
    cv.vline(13, 4, 28, c("kuro", 0))
    cv.px(12, 3, c("kuro", 1))

    cv.rect(2, 3, 11, 6, c("kuro", 4))
    cv.hline(2, 3, 3, c("steel", 5))         # sunlit NW dark-chrome bevel
    cv.hline(10, 11, 3, c("steel", 4))
    cv.vline(2, 3, 6, c("coolwhite", 5))     # bright chrome left edge
    cv.vline(11, 3, 6, c("kuro", 3))
    cv.vline(12, 4, 7, c("kuro", 2))         # 3/4 right dark-chrome return
    cv.hline(4, 9, 4, c("kuro", 2))          # recessed top speaker vent
    cv.hline(3, 10, 5, c("steel", 4))
    # Dazzling ruby-gold neon top brow (y=7)
    cv.hline(2, 11, 7, c("red", 5))
    cv.px(4, 7, c("yellow", 5))
    cv.px(6, 7, c("white", 6))
    cv.px(7, 7, c("white", 6))
    cv.px(9, 7, c("yellow", 5))

    # 4. Dazzling Ruby/Gold/Cyan Vertical Pinball-Reel Glass Front (y=8..19)
    # Chrome & rainbow LED side moldings (x=2 and x=11) + 3/4 wood-parlor island side (x=12)
    for py in range(8, 20):
        cv.px(2, py, c("red", 5) if py % 3 == 0 else (c("yellow", 5) if py % 3 == 1 else c("coolwhite", 5)))
        cv.px(11, py, c("red", 4) if py % 3 == 0 else c("steel", 4))
    cv.vline(12, 8, 28, c("darkwood", 2))    # 3/4 parlor island side return

    # Recessed glass playfield (x=3..10, y=8..19)
    cv.rect(3, 8, 10, 19, c("navy", 0))
    # Circular golden brass pin-gauge ring inside glass!
    cv.hline(5, 8, 8, c("yellow", 5))
    cv.px(4, 9, c("yellow", 4))
    cv.px(9, 9, c("yellow", 4))
    cv.vline(3, 10, 16, c("orange", 4))
    cv.vline(10, 10, 16, c("orange", 4))
    cv.px(4, 17, c("yellow", 4))
    cv.px(9, 17, c("yellow", 4))
    cv.hline(5, 8, 18, c("orange", 3))

    # Center glowing cyan LCD & fiery ruby "777" reel window (x=5..8, y=10..14)
    cv.rect(5, 10, 8, 14, c("glass", 5))
    cv.hline(5, 8, 10, c("teal", 5))
    cv.px(5, 11, c("red", 5))                # fiery 7-7-7 jackpot symbols!
    cv.px(6, 12, c("yellow", 5))
    cv.px(7, 11, c("white", 6))
    cv.px(7, 12, c("red", 5))
    cv.px(8, 12, c("yellow", 5))
    cv.hline(5, 8, 13, c("pink", 5))

    # Cascading silver pachinko balls & brass pins + bottom "tulip" start chucker
    cv.px(4, 11, c("white", 6))              # glass catchlight / silver ball
    cv.px(4, 14, c("coolwhite", 5))
    cv.px(9, 13, c("white", 6))
    cv.px(5, 15, c("yellow", 5))             # brass pin glints
    cv.px(8, 15, c("yellow", 5))
    # Glowing crimson & gold start pocket ("Heso" chucker) at x=6..7, y=16..17
    cv.rect(6, 16, 7, 17, c("red", 5))
    cv.px(6, 16, c("yellow", 5))
    cv.px(7, 17, c("teal", 5))

    # 5. Protruding Metallic Ball Tray ("Uwazara") & Waist Rotary Knob (y=20..29)
    # Upper protruding stainless ball tray (x=1..11, y=20..22)
    cv.vline(0, 20, 22, c("kuro", 0))
    cv.hline(1, 11, 20, c("coolwhite", 5))   # jutting chrome upper rim
    cv.rect(2, 21, 10, 21, c("kuro", 0))     # ball trough filled with silver balls!
    for bx in (4, 6, 7, 9):
        cv.px(bx, 21, c("white", 6) if bx in (4, 7) else c("steel", 5))
    cv.px(2, 21, c("red", 5))                # ball release button
    cv.hline(1, 11, 22, c("steel", 4))       # curved chrome tray front lip

    # Lower crimson/chrome belly, overflow tray & round rotary knob (y=23..28)
    cv.rect(2, 23, 11, 27, c("red", 2))
    cv.vline(2, 23, 27, c("steel", 4))

    # Left secondary overflow ball tray ("Shitazara", x=3..7, y=24..26)
    cv.rect(3, 24, 7, 25, c("kuro", 0))
    cv.px(5, 25, c("coolwhite", 5))
    cv.hline(3, 7, 26, c("steel", 5))

    # Iconic Protruding Round Chrome Rotary Launch Knob on Right (x=8..11, y=24..27)!
    cv.rect(8, 24, 11, 27, c("steel", 4))
    cv.px(8, 24, c("white", 6))              # NW chrome specular
    cv.px(9, 24, c("coolwhite", 5))
    cv.rect(9, 25, 10, 26, c("kuro", 2))     # ergonomic palm grip ring
    cv.px(9, 25, c("yellow", 5))             # gold center cap
    cv.px(11, 27, c("kuro", 1))

    # Base plinth (y=28..29)
    cv.hline(2, 12, 28, c("kuro", 2))
    cv.hline(1, 13, 29, c("kuro", 0))
    cv.hline(5, 8, 29, c("asphalt", 0))

    return cv.save("jp-ogv2-in-am-pachinko-n.png")


# ---------------------------------------------------------------------------
# 7. jp-ogv2-in-am-photo-booth.png (32x64, 2x4)
# Tall pastel-pink & lavender Japanese Purikura sticker photo booth in 3/4
# ---------------------------------------------------------------------------
def build_purikura_booth(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 64, ramps)
    c = cv.c

    # 1. Grounded bottom-right floor shadow
    cv.shadow_wide(2, 59, 30, 63, 52)

    # 2. Outer pastel-pink & lavender-tinted silhouette + 3/4 right wall (x=1..30, y=1..59)
    cv.hline(2, 28, 1, c("pink", 1))
    cv.px(29, 2, c("pink", 1))
    cv.vline(1, 2, 58, c("white", 0))        # soft plum-lavender tinted outline (#6e6a84)!
    cv.vline(30, 3, 58, c("pavement", 0))

    # 3. Broad Flat Roof Canopy in 3/4 View (y=2..12, 11px deep sunlit roof!)
    cv.rect(2, 2, 28, 11, c("white", 5))
    cv.hline(2, 27, 2, c("white", 6))        # sunlit NW roof edge
    cv.hline(2, 28, 3, c("pink", 5))         # pastel-pink outer roof trim
    cv.hline(2, 28, 11, c("pink", 5))        # front roof crown border
    cv.vline(2, 2, 11, c("white", 6))
    cv.vline(28, 2, 11, c("pink", 4))
    cv.vline(29, 3, 12, c("pink", 3))        # 3/4 right side roof return

    # Left studio flash diffuser skylight (x=5..13, y=4..9) & Right blower/light pod (x=17..25, y=4..9)
    cv.rect(5, 4, 13, 9, c("white", 3))      # soft lavender-white recess
    cv.rect(6, 5, 12, 8, c("white", 6))      # glowing studio flash skylight
    cv.hline(7, 11, 6, c("glass", 6))

    cv.rect(17, 4, 25, 9, c("white", 3))
    cv.rect(18, 5, 24, 8, c("coolwhite", 5))
    cv.hline(19, 23, 6, c("white", 2))       # roof vent louver
    cv.hline(19, 23, 8, c("white", 2))

    # 4. Glowing Heart/Star Marquee Header Fascia (y=12..20)
    cv.hline(2, 28, 12, c("white", 6))       # bright eave lip
    cv.rect(2, 13, 28, 19, c("pink", 4))
    # Soft lavender-lilac gradient band across middle of marquee (navy[5] + white[2..3])
    cv.rect(3, 14, 27, 18, c("white", 3))
    cv.hline(3, 27, 14, c("pink", 5))
    cv.hline(3, 27, 18, c("navy", 5))        # soft periwinkle-lavender ribbon (#8690c4)
    cv.vline(29, 13, 20, c("pink", 2))       # 3/4 right marquee return

    # Central Glowing Pixel Heart Emblem (x=12..18, y=13..19)!
    heart_pts = [
        (13, 14), (14, 14), (16, 14), (17, 14),
        (12, 15), (13, 15), (14, 15), (15, 15), (16, 15), (17, 15), (18, 15),
        (12, 16), (13, 16), (14, 16), (15, 16), (16, 16), (17, 16), (18, 16),
        (13, 17), (14, 17), (15, 17), (16, 17), (17, 17),
        (14, 18), (15, 18), (16, 18),
        (15, 19),
    ]
    for hx, hy in heart_pts:
        col = c("red", 4) if hy >= 17 else c("pink", 4)
        cv.px(hx, hy, col)
    for hx, hy in ((13, 15), (14, 15), (16, 15), (14, 16), (15, 16), (16, 16), (15, 17)):
        cv.px(hx, hy, c("pink", 5))
    cv.px(13, 15, c("white", 6))             # heart specular twinkle!

    # Flanking Glowing Golden Stars & Aqua Sparkles on Marquee
    for sx in (6, 24):
        cv.px(sx, 15, c("yellow", 5))
        cv.hline(sx - 1, sx + 1, 16, c("yellow", 5))
        cv.px(sx, 16, c("white", 6))
        cv.px(sx, 17, c("orange", 4))
    for ax, ay in ((9, 15), (10, 17), (20, 17), (21, 15)):
        cv.px(ax, ay, c("glass", 6))
    cv.hline(2, 28, 20, c("white", 6))       # bottom marquee trim

    # 5. Main Body (y=21..58): Left Lavender Curtain Booth + Right Touch-Screen Bay
    # 3/4 Right Side Wall in shaded lavender-pink (x=29, y=21..58)
    cv.vline(29, 21, 58, c("white", 1))
    cv.vline(28, 21, 58, c("pink", 4))

    # --- LEFT HALF (x=2..15, y=21..58): Photo-Curtain Entrance Booth ---
    cv.vline(2, 21, 58, c("white", 6))       # sunlit white left pillar
    cv.vline(3, 21, 58, c("pink", 5))        # pastel-pink inner arch trim
    cv.vline(15, 21, 58, c("white", 5))      # center divider post

    # Dark recessed photo-studio interior top & floor peek (x=4..14, y=21..58)
    cv.rect(4, 21, 14, 58, c("ink", 0))
    # Bright studio floor mat & green-screen backdrop peek at bottom (y=55..58)
    cv.rect(5, 56, 13, 58, c("pavement", 2))
    cv.hline(6, 12, 57, c("white", 2))
    # Chrome curtain rod & rings at y=22
    cv.hline(4, 14, 22, c("steel", 5))
    for rx in range(5, 14, 2):
        cv.px(rx, 22, c("white", 6))

    # Lush Draped Soft-Lavender Curtain (x=4..14, y=23..54)
    # Pleated vertical folds using lavender-lilac ramps: white[3], white[2], navy[5], white[1], pavement[2]
    fold_cols = [
        c("white", 1),     # x=4 deep fold
        c("white", 3),     # x=5 sunlit lavender pleat
        c("navy", 5),      # x=6 periwinkle-lavender midtone
        c("pavement", 2),  # x=7 shadow crease
        c("white", 3),     # x=8 sunlit lavender pleat
        c("white", 2),     # x=9 soft lilac
        c("navy", 5),      # x=10 periwinkle-lavender
        c("pavement", 2),  # x=11 shadow crease
        c("white", 3),     # x=12 sunlit lavender pleat
        c("navy", 5),      # x=13 midtone
        c("white", 0),     # x=14 inner shadow edge
    ]
    for cy in range(23, 54):
        # Gentle inward waist gather near tie-back ribbon (y=38..42)
        gather_right = 1 if 37 <= cy <= 43 else 0
        for idx_f, fx in enumerate(range(4, 15 - gather_right)):
            col = fold_cols[idx_f]
            if cy in (23, 24) and col == c("white", 3):
                col = c("white", 5)
            cv.px(fx, cy, col)

    # Cute pastel star/dot pattern printed on the lavender curtain
    for px_x, px_y, pcol in (
        (5, 27, c("pink", 5)),
        (8, 30, c("yellow", 5)),
        (12, 28, c("white", 6)),
        (6, 34, c("white", 6)),
        (10, 35, c("pink", 5)),
        (5, 46, c("yellow", 5)),
        (9, 48, c("white", 6)),
        (12, 45, c("pink", 5)),
        (8, 51, c("teal", 5)),
    ):
        cv.px(px_x, px_y, pcol)

    # Gathered Pastel-Pink Ribbon Sash & Bow on Curtain (x=4..13, y=39..41)
    cv.hline(4, 13, 40, c("pink", 5))
    cv.hline(5, 12, 41, c("pink", 3))
    cv.rect(7, 39, 10, 41, c("pink", 5))     # cute ribbon bow
    cv.px(8, 40, c("white", 6))
    cv.px(9, 40, c("red", 4))

    # Scalloped white-lace bottom curtain hem (y=53..55)
    for fx in range(4, 15):
        hem_y = 54 if fx % 2 == 0 else 53
        cv.px(fx, hem_y, c("pink", 5))
        cv.px(fx, hem_y + 1, c("white", 6))

    # --- RIGHT HALF (x=16..27, y=21..58): Touch-Screen Editing Bay & Print Slot ---
    cv.rect(16, 21, 27, 58, c("white", 5))
    cv.vline(16, 21, 58, c("white", 6))
    # Decorative pastel-pink & lavender side stripes
    cv.vline(27, 21, 58, c("pink", 5))
    cv.hline(17, 26, 22, c("pink", 5))

    # Upper Ring-Light Beauty Preview Header (x=18..25, y=24..28)
    cv.rect(18, 24, 25, 28, c("white", 6))
    cv.rect(19, 25, 24, 27, c("pink", 5))
    cv.px(20, 26, c("white", 6))
    cv.px(22, 26, c("glass", 6))
    cv.px(23, 25, c("yellow", 5))

    # Recessed Angled Glowing Touch-Screen "Rakugaki" Editing Monitor (x=17..26, y=30..41)
    cv.rect(17, 30, 26, 41, c("pavement", 1))
    cv.hline(17, 26, 30, c("pink", 4))
    # Bright touch screen UI (x=18..25, y=31..40)
    cv.rect(18, 31, 25, 40, c("white", 6))
    cv.hline(18, 25, 31, c("pink", 5))       # pink UI title bar
    cv.hline(18, 25, 32, c("glass", 6))
    # Dual sticker portrait preview boxes on screen (left x=19..21, right x=22..24, y=33..37)
    cv.rect(19, 33, 21, 37, c("pink", 5))
    cv.px(20, 34, c("cream", 6))             # portrait face 1
    cv.px(20, 36, c("teal", 5))
    cv.rect(22, 33, 24, 37, c("glass", 6))
    cv.px(23, 34, c("cream", 6))             # portrait face 2
    cv.px(23, 36, c("yellow", 5))
    # Pastel stamp/pen palette bar at bottom of touch screen (y=38..39)
    for px_c, col_c in (
        (19, c("red", 4)),
        (20, c("yellow", 5)),
        (21, c("green", 4)),
        (22, c("teal", 5)),
        (23, c("blue", 4)),
        (24, c("pink", 4)),
    ):
        cv.px(px_c, 39, col_c)

    # Protruding 3/4 Wrist Shelf + Dual Tethered Touch Pens (x=16..28, y=42..44)
    cv.rect(16, 42, 28, 43, c("pink", 5))
    cv.hline(16, 27, 42, c("white", 6))      # sunlit shelf top plane
    cv.px(18, 42, c("red", 4))               # left pink stylus pen in holder
    cv.px(18, 44, c("pink", 3))              # coiled pen cord
    cv.px(25, 42, c("teal", 5))              # right aqua stylus pen in holder
    cv.px(25, 44, c("teal", 3))
    cv.hline(16, 28, 44, c("white", 2))      # shelf underside shadow

    # Coin Acceptor & Illuminated Photo Sticker Print Slot (y=46..56)
    # 100¥ coin slot & green ready LED on right (x=24..26, y=46..49)
    cv.rect(24, 46, 26, 49, c("steel", 3))
    cv.px(25, 46, c("green", 5))             # 400¥/500¥ ready LED
    cv.px(25, 48, c("kuro", 1))              # coin slot

    # Illuminated Photo Print Dispenser Slot (x=18..22, y=48..54)
    cv.hline(18, 22, 47, c("pink", 4))       # "PRINT" label bar
    cv.rect(18, 48, 22, 53, c("kuro", 0))    # recessed dark print bay
    cv.hline(18, 22, 48, c("steel", 4))
    # Glossy printed Purikura sticker sheet peeking out of the slot (x=19..21, y=50..53)!
    cv.rect(19, 50, 21, 53, c("white", 6))
    cv.px(19, 51, c("pink", 5))
    cv.px(21, 51, c("teal", 5))
    cv.px(20, 52, c("yellow", 5))
    cv.hline(18, 22, 54, c("steel", 5))      # stainless tray lip

    # Pastel lavender-pink lower kickplate & grounded plinth (y=56..59)
    cv.rect(16, 56, 28, 57, c("navy", 5))
    cv.hline(2, 29, 58, c("pavement", 1))
    cv.hline(1, 30, 59, c("ink", 0))
    cv.hline(5, 13, 59, c("asphalt", 0))

    return cv.save("jp-ogv2-in-am-photo-booth.png")


# ---------------------------------------------------------------------------
# 8. jp-ogv2-in-am-prize-shelf.png (32x32, 2x2)
# Arcade redemption prize counter/shelf in 3/4 top-down
# ---------------------------------------------------------------------------
def build_prize_shelf(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(32, 32, ramps)
    c = cv.c

    # 1. Grounded floor shadow
    cv.shadow_wide(2, 29, 30, 31, 26)

    # 2. Outer warm-cedar & cream cabinet silhouette + 3/4 right return (x=1..30, y=2..29)
    cv.hline(2, 28, 2, c("wood", 2))
    cv.px(29, 3, c("wood", 1))
    cv.vline(1, 3, 28, c("wood", 0))
    cv.vline(30, 4, 28, c("wood", 0))

    # 3. Sunlit 3/4 Top Shelf Depth + Rooftop Display Prizes (y=1..8, 6px shelf + prizes!)
    cv.rect(2, 3, 28, 7, c("cedar", 5))
    cv.hline(2, 27, 3, c("cedar", 6))        # sunlit NW blonde-wood crest
    cv.vline(2, 3, 7, c("cream", 6))         # sunlit left bevel
    cv.vline(28, 3, 7, c("cedar", 4))
    cv.vline(29, 4, 28, c("cedar", 2))       # 3/4 right side wooden cabinet wall!
    cv.px(29, 14, c("wood", 2))
    cv.px(29, 20, c("wood", 2))

    # Top-of-cabinet display prizes sitting on the 3/4 roof plane (y=1..6)!
    # Left top: Boxed collector figurine (x=4..8, y=1..6)
    cv.rect(4, 2, 8, 6, c("pink", 4))
    cv.hline(4, 8, 2, c("pink", 5))          # 3/4 box lid
    cv.rect(5, 3, 7, 5, c("white", 6))       # window cutout
    cv.px(6, 4, c("teal", 5))
    # Center top: Jumbo golden bear plush / trophy (x=12..16, y=1..6)
    cv.px(12, 1, c("orange", 4))             # left bear ear
    cv.px(16, 1, c("orange", 4))             # right bear ear
    cv.rect(12, 2, 16, 6, c("yellow", 5))
    cv.px(13, 2, c("white", 6))
    cv.px(14, 4, c("red", 4))                # red bowtie!
    cv.px(16, 5, c("orange", 4))
    # Right top: Boxed blue/white game console (x=20..26, y=2..6)
    cv.rect(20, 2, 26, 6, c("blue", 4))
    cv.hline(20, 26, 2, c("white", 6))       # sunlit 3/4 top of console box
    cv.rect(22, 4, 25, 5, c("white", 5))
    cv.px(21, 4, c("red", 5))

    # Front header fascia with crimson/gold PRIZE trim (y=7..8)
    cv.hline(2, 28, 7, c("cream", 6))        # sunlit front lip of top slab
    cv.hline(2, 28, 8, c("red", 4))
    for tx in (6, 8, 12, 14, 15, 17, 22, 24):
        cv.px(tx, 8, c("yellow", 5) if tx in (12, 14, 15, 17) else c("white", 6))

    # 4. Three Recessed Glass-Trimmed Illuminated Shelves (y=9..26)
    cv.vline(2, 9, 27, c("cedar", 6))        # sunlit left wooden frame
    cv.vline(28, 9, 27, c("cedar", 4))       # right wooden frame

    # Warm-lit cream display interior (x=3..27, y=9..25)
    cv.rect(3, 9, 27, 25, c("cream", 5))
    cv.hline(3, 27, 9, c("white", 6))        # top warm LED strip

    # --- SHELF 1 (y=10..13): Boxed Anime Figurines & Mecha Models ---
    # Box A: Crimson/gold mecha kit (x=4..8, y=10..13)
    cv.rect(4, 10, 8, 13, c("red", 4))
    cv.hline(4, 8, 10, c("yellow", 5))
    cv.rect(5, 11, 7, 12, c("white", 6))
    cv.px(6, 12, c("red", 5))
    # Box B: Aqua/mint idol figurine box (x=10..13, y=10..13)
    cv.rect(10, 10, 13, 13, c("teal", 4))
    cv.hline(10, 13, 10, c("white", 6))
    cv.rect(11, 11, 12, 12, c("pink", 5))
    # Box C: Cobalt/amber hero figure box (x=15..19, y=10..13)
    cv.rect(15, 10, 19, 13, c("blue", 4))
    cv.hline(15, 19, 10, c("orange", 5))
    cv.rect(16, 11, 18, 12, c("glass", 6))
    cv.px(17, 11, c("yellow", 5))
    # Box D: Pastel-pink magical figurine box (x=21..26, y=10..13)
    cv.rect(21, 10, 26, 13, c("pink", 4))
    cv.hline(21, 26, 10, c("pink", 5))
    cv.rect(22, 11, 25, 12, c("white", 6))
    cv.px(23, 11, c("yellow", 5))

    # Recessed glass-trimmed Shelf 1 lip + ticket point tags (y=14)
    cv.hline(3, 27, 14, c("glass", 6))
    for px_t in (6, 11, 17, 23):
        cv.px(px_t, 14, c("white", 6))
        cv.px(px_t + 1, 14, c("red", 4))

    # --- SHELF 2 (y=15..19): Cute Plush Toys & Mascots ---
    cv.rect(3, 15, 27, 19, c("cream", 4))    # subtle recessed shelf shadow
    # Plush A: Mint-green frog plush (x=4..8, y=16..19)
    cv.px(5, 15, c("green", 5))
    cv.px(7, 15, c("green", 5))
    cv.rect(4, 16, 8, 19, c("green", 4))
    cv.hline(5, 7, 18, c("white", 6))
    # Plush B: Coral-pink kitty plush (x=10..14, y=16..19)
    cv.px(10, 15, c("pink", 5))
    cv.px(14, 15, c("pink", 5))
    cv.rect(10, 16, 14, 19, c("pink", 5))
    cv.px(12, 17, c("white", 6))
    cv.px(14, 18, c("pink", 3))
    # Plush C: Caramel shiba-inu plush (x=16..20, y=16..19)
    cv.px(16, 15, c("orange", 5))
    cv.px(20, 15, c("orange", 5))
    cv.rect(16, 16, 20, 19, c("orange", 4))
    cv.rect(17, 17, 19, 19, c("cream", 6))
    cv.px(18, 17, c("kuro", 2))
    # Plush D: Sky-blue round slime/whale plush (x=22..26, y=16..19)
    cv.rect(22, 16, 26, 19, c("glass", 5))
    cv.hline(23, 25, 16, c("white", 6))
    cv.px(26, 18, c("blue", 4))

    # Recessed glass-trimmed Shelf 2 lip + point tags (y=20)
    cv.hline(3, 27, 20, c("glass", 6))
    for px_t in (6, 12, 18, 24):
        cv.px(px_t, 20, c("white", 6))
        cv.px(px_t + 1, 20, c("orange", 4))

    # --- SHELF 3 (y=21..25): Boxed Consoles, Snacks & Retro Collectibles ---
    cv.rect(3, 21, 27, 25, c("cream", 3))
    # Red/Neon-Cyan handheld switch console box (x=4..10, y=22..25)
    cv.rect(4, 22, 10, 25, c("white", 6))
    cv.rect(4, 22, 5, 25, c("red", 5))
    cv.rect(9, 22, 10, 25, c("teal", 5))
    cv.rect(6, 23, 8, 24, c("kuro", 2))
    # Sleek white/cobalt home console box (x=12..18, y=21..25)
    cv.rect(12, 21, 18, 25, c("white", 6))
    cv.hline(12, 18, 21, c("blue", 5))
    cv.rect(14, 22, 16, 24, c("navy", 3))
    # Jumbo yellow snack tub & crimson retro game box (x=20..26, y=22..25)
    cv.rect(20, 22, 23, 25, c("yellow", 5))
    cv.hline(20, 23, 22, c("red", 5))
    cv.px(21, 24, c("orange", 4))
    cv.rect(24, 22, 26, 25, c("red", 4))
    cv.px(25, 23, c("white", 6))

    # Bottom glass track & warm cedar/crimson cabinet kickbase (y=26..29)
    cv.hline(3, 27, 26, c("steel", 5))       # sliding glass door track!
    cv.rect(2, 27, 28, 28, c("cedar", 3))
    cv.hline(2, 28, 27, c("red", 3))         # classic arcade counter red stripe
    cv.hline(1, 30, 29, c("wood", 0))
    cv.hline(6, 12, 29, c("asphalt", 0))
    cv.hline(19, 25, 29, c("asphalt", 0))

    return cv.save("jp-ogv2-in-am-prize-shelf.png")


# ---------------------------------------------------------------------------
# 9. jp-ogv2-prop-gacha-wall.png (64x32, 4x2)
# Long 4-tile-wide Japanese gachapon capsule-toy machine bank in 3/4 top-down
# ---------------------------------------------------------------------------
def build_gacha_wall(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Path:
    cv = Canvas(64, 32, ramps)
    c = cv.c

    # 1. Grounded continuous 4-tile bottom-right cast shadow
    cv.shadow_wide(2, 29, 63, 31, 26)

    # 2. Outer silhouette & 3/4 right side return (x=1..62, y=1..29)
    cv.hline(2, 59, 1, c("coolwhite", 1))
    cv.px(60, 2, c("coolwhite", 1))
    cv.vline(1, 2, 28, c("coolwhite", 0))
    cv.vline(62, 3, 28, c("kuro", 0))

    # 3. Continuous Sunlit White/Cream Top Roof Depth across 4 Columns (y=2..7, 6px deep!)
    cv.rect(2, 2, 59, 6, c("cream", 6))
    cv.hline(2, 58, 2, c("white", 6))        # sunlit continuous NW roof crest
    cv.hline(2, 59, 3, c("white", 5))
    cv.vline(2, 2, 6, c("white", 6))
    cv.vline(60, 3, 7, c("cream", 4))        # 3/4 right roof slope
    cv.vline(61, 4, 28, c("coolwhite", 2))   # 3/4 right side wall across entire height!

    # Modular column seam grooves & chrome top key-locks on each of the 4 columns
    col_specs = [
        (2, 15, "red", "pink"),              # Col 0: Classic Bandai Red
        (16, 30, "blue", "teal"),            # Col 1: Gashapon Sky-Blue
        (31, 45, "yellow", "orange"),        # Col 2: Pop Sunny-Yellow
        (46, 59, "pink", "teal"),            # Col 3: Pastel Pink/Mint
    ]
    for idx_col, (cx0, cx1, acc_r, sec_r) in enumerate(col_specs):
        if idx_col > 0:
            cv.vline(cx0, 2, 6, c("coolwhite", 3))  # 3/4 roof modular joint seam
        mid = (cx0 + cx1) // 2
        # Chrome top lid lock-cap & mini promo sign ridge on roof (y=4..5)
        cv.hline(cx0 + 3, cx1 - 3, 4, c(acc_r, 4))
        cv.px(mid, 4, c("steel", 5))
        cv.hline(cx0 + 2, cx1 - 2, 6, c("white", 6))  # sunlit front roof bevel
        # Colorful column header fascia at y=7
        cv.hline(cx0, cx1, 7, c(acc_r, 4))
        for lx in range(cx0 + 2, cx1 - 1, 2):
            cv.px(lx, 7, c("white", 6))
        cv.px(cx0 + 3, 7, c("yellow", 5))

    # Helper to draw a clear acrylic capsule globe + pastel capsules + chrome turn-dial + flap
    capsule_palettes = [
        [("pink", 5), ("teal", 5), ("yellow", 5), ("blue", 4), ("orange", 5), ("green", 4)],
        [("yellow", 5), ("red", 4), ("glass", 6), ("pink", 5), ("green", 5), ("blue", 4)],
        [("teal", 5), ("orange", 5), ("pink", 4), ("yellow", 5), ("blue", 5), ("red", 5)],
        [("pink", 5), ("yellow", 5), ("teal", 5), ("red", 4), ("glass", 6), ("orange", 4)],
    ]

    for idx_col, (cx0, cx1, acc_r, sec_r) in enumerate(col_specs):
        # Vertical chassis dividers between the 4 columns
        cv.vline(cx0, 8, 27, c("white", 6) if idx_col == 0 else c("coolwhite", 4))
        cv.vline(cx1, 8, 27, c("coolwhite", 3))

        # Two stacked gachapon machine tiers per column:
        #   Tier 0 (Upper): globe y=8..13 (6px), control pod y=14..17 (4px)
        #   Middle 3/4 shelf lip: y=18
        #   Tier 1 (Lower): globe y=19..23 (5px), control pod y=24..27 (4px)
        tiers = [
            (8, 13, 14, 17, 0),
            (19, 23, 24, 27, 1),
        ]
        for gy0, gy1, py0, py1, t_idx in tiers:
            gx0, gx1 = cx0 + 1, cx1 - 1

            # --- Clear Acrylic Capsule Globe (gx0..gx1, gy0..gy1) ---
            cv.rect(gx0, gy0, gx1, gy1, c("glass", 5))
            cv.hline(gx0, gx1, gy0, c("glass", 6))   # bright top acrylic rim
            # Specular corner reflection on clear globe
            cv.px(gx0, gy0, c("white", 6))
            cv.px(gx0 + 1, gy0, c("white", 6))
            cv.px(gx0, gy0 + 1, c("white", 6))

            # Overflowing multicolored pastel 2-tone capsules piled inside (gy0+1 .. gy1)!
            caps = capsule_palettes[(idx_col + t_idx * 2) % len(capsule_palettes)]
            cap_i = 0
            for cy in range(gy0 + 1, gy1 + 1):
                for cx in range(gx0, gx1 + 1, 2):
                    # Leave a tiny upper-right air pocket at gy0+1 for globe clarity
                    if cy == gy0 + 1 and cx >= gx1 - 2:
                        continue
                    cr, ci = caps[cap_i % len(caps)]
                    cap_i += 1
                    # Classic 2-tone gachapon capsule: white/clear top dome + pastel bottom!
                    if cx < gx1:
                        cv.px(cx, cy, c("white", 6) if (cx + cy) % 3 == 0 else c(cr, ci))
                        cv.px(cx + 1, cy, c(cr, ci))
                    else:
                        cv.px(cx, cy, c(cr, ci))

            # Mini illustrated series display card tucked inside right of globe!
            card_x0 = gx1 - 3
            cv.rect(card_x0, gy0 + 1, gx1 - 1, gy0 + 2, c("white", 6))
            cv.px(card_x0 + 1, gy0 + 1, c(acc_r, 4))
            cv.px(card_x0, gy0 + 2, c(sec_r, 5))

            # --- Lower Pod Faceplate: Dispensing Flap + Chrome Turn-Dial (py0..py1) ---
            cv.rect(gx0, py0, gx1, py1, c("white", 5))
            cv.hline(gx0, gx1, py0, c(acc_r, 4) if t_idx == 0 else c(sec_r, 4))

            # Left Recessed Capsule Dispensing Flap (gx0+1 .. gx0+4, py0+1 .. py1-1)
            cv.rect(gx0 + 1, py0 + 1, gx0 + 4, py1, c("kuro", 0))
            cv.hline(gx0 + 1, gx0 + 4, py0 + 1, c("steel", 3))
            cv.px(gx0 + 2, py1 - 1, c(sec_r, 5))     # pastel capsule peeking in chute!
            cv.hline(gx0 + 1, gx0 + 4, py1, c("steel", 5))

            # Center 100¥ coin slot & price sticker (gx0+6)
            cv.px(gx0 + 6, py0 + 1, c("red", 4))
            cv.px(gx0 + 6, py0 + 2, c("steel", 3))

            # Right Crisp 3x3 Chrome Rotary Turn-Dial (gx1-3 .. gx1-1, py0+1 .. py0+3)!
            dx = gx1 - 3
            dy = py0 + 1
            cv.rect(dx, dy, dx + 2, dy + 2, c("steel", 4))
            cv.px(dx, dy, c("white", 6))             # circular chrome bezel NW highlight
            cv.px(dx + 1, dy, c("coolwhite", 5))
            cv.hline(dx, dx + 2, dy + 1, c("white", 6))  # horizontal chrome crank bar!
            cv.px(dx + 2, dy + 2, c("steel", 2))     # dial drop shadow

        # Crisp 3/4 middle shelf lip separating Upper & Lower gachapon tiers (y=18)
        cv.hline(cx0, cx1, 18, c("white", 6))
        cv.px(cx1, 18, c("coolwhite", 4))

    # 4. Continuous Heavy Caster Base Plinth (y=28..29)
    cv.hline(2, 61, 28, c("steel", 2))
    cv.hline(1, 62, 29, c("kuro", 0))
    for wheel_x in (6, 15, 29, 44, 57):
        cv.px(wheel_x, 29, c("steel", 3))
    cv.px(61, 18, c("white", 4))             # side shelf seam on 3/4 return wall

    return cv.save("jp-ogv2-prop-gacha-wall.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    ramps = load_ramps(PALETTE_PATH)
    builders = [
        build_arcade_candy_cab,
        build_ufo_crane_single,
        build_ufo_crane_big,
        build_coin_exchange,
        build_medal_pusher,
        build_pachinko_cabinet,
        build_purikura_booth,
        build_prize_shelf,
        build_gacha_wall,
    ]
    for fn in builders:
        out = fn(ramps)
        print(f"Generated {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
