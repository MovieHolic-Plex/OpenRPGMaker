#!/usr/bin/env python3
"""
J11 Shibuya, Shinjuku, Livehouse, Koban & Nightlife District
(j11_shibuya_shinjuku_night) — Final Batch j11_b10
시부야·신주쿠·야간 도심 마이크로소품 10종 (1-Pass Blank-Slate Carbon Medium Authoring)

Strict Rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Zero pure black #000000 (0px)
- Zero baked-in people
- Strict 3/4 top-down RPG perspective (Form-Class C micro-vignettes, 32x16px)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as _f:
    _RAW = json.load(_f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in _RAW.items()
}

ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, color)

    def box(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.hline(x1, x2, y1, color)
        self.hline(x1, x2, y2, color)
        self.vline(x1, y1, y2, color)
        self.vline(x2, y1, y2, color)

    def line(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.set(x, y, color)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx if rx > 0 else 0.0
                dy = (y - cy) / ry if ry > 0 else 0.0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette RGB {(r, g, b)} at ({x},{y})"
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-j11-karaoke-mic-pad (32x16, 2x1, C)
# Two cordless black/silver karaoke microphones beside a glowing touchscreen song-selection tablet.
# ---------------------------------------------------------------------------
def gen_karaoke_mic_pad() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3, kr4 = P["kuro"][1:5]
    st3, st4, st5, st6 = P["steel"][3:7]
    w5, w6 = P["white"][5], P["white"][6]
    rd3, rd4, rd5 = P["red"][3:6]
    y3, y4, y5 = P["yellow"][3:6]
    gr5 = P["green"][5]
    tl4, tl5 = P["teal"][4], P["teal"][5]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    nv1, nv2, nv3 = P["navy"][1:4]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    o4, o5 = P["orange"][4], P["orange"][5]
    mp1, mp2, mp3 = P["maple"][1:4]

    # Contact shadows (two wireless karaoke mics + Denmoku touchscreen tablet)
    c.ellipse(5.0, 12.6, 3.0, 1.5, sh)
    c.ellipse(11.0, 13.4, 3.0, 1.5, sh)
    c.rect(16, 5, 31, 14, sh)

    # --- 1. Left: Cordless Karaoke Microphone A (Red ID Ring, x=2..6, y=2..12) ---
    # Silver wire-mesh ball grille head (x=2..6, y=2..5)
    c.hline(3, 5, 2, st6)
    c.rect(2, 3, 6, 5, st5)
    c.set(3, 2, w6)               # top-left chrome mesh glint
    c.set(2, 3, w6)
    c.set(4, 3, st3)              # micro grille mesh texture
    c.set(3, 4, st6)
    c.set(5, 4, st3)
    c.vline(6, 3, 5, st3)         # shaded right mesh side
    # Classic red anti-roll / singer-ID collar ring (y=6)
    c.hline(2, 6, 6, rd4)
    c.set(2, 6, rd5)
    c.set(3, 6, rd5)
    c.set(6, 6, rd3)
    # Tapered matte-black wireless body with power LED & IR charging tail (x=3..5, y=7..12)
    c.rect(3, 7, 5, 11, kr2)
    c.vline(3, 7, 11, kr3)        # left barrel highlight
    c.vline(5, 7, 11, kr1)        # right barrel shadow
    c.set(4, 8, gr5)              # tiny glowing green ON indicator LED
    c.hline(3, 5, 12, st4)        # silver bottom charging ring
    c.set(3, 12, st6)

    # --- 2. Center-Left: Cordless Karaoke Microphone B (Gold/Yellow ID Ring, x=8..12, y=3..13) ---
    # Silver wire-mesh ball grille head (x=8..12, y=3..6)
    c.hline(9, 11, 3, st6)
    c.rect(8, 4, 12, 6, st5)
    c.set(9, 3, w6)
    c.set(8, 4, w6)
    c.set(10, 4, st3)
    c.set(9, 5, st6)
    c.set(11, 5, st3)
    c.vline(12, 4, 6, st3)
    # Classic yellow/gold anti-roll / singer-ID collar ring (y=7)
    c.hline(8, 12, 7, y4)
    c.set(8, 7, y5)
    c.set(9, 7, y5)
    c.set(12, 7, y3)
    # Matte-black wireless body (x=9..11, y=8..13)
    c.rect(9, 8, 11, 12, kr2)
    c.vline(9, 8, 12, kr3)
    c.vline(11, 8, 12, kr1)
    c.set(10, 9, tl5)             # cyan channel-B LED dot
    c.hline(9, 11, 13, st4)
    c.set(9, 13, st6)

    # --- 3. Right: Glowing Karaoke Song-Selection Tablet ('Denmoku', x=15..30, y=3..13) ---
    # Angled dark-maroon / charcoal docking bezel & 3/4 front chin (x=15..29, y=3..13)
    c.rect(15, 3, 29, 13, kr1)
    c.rect(15, 3, 28, 11, kr3)
    c.hline(15, 28, 3, kr4)       # top bezel highlight
    c.vline(15, 3, 11, kr4)       # left ergonomic grip bezel
    c.hline(15, 29, 12, mp3)      # maroon-red DAM dock lower accent bar
    c.hline(16, 29, 13, mp1)

    # Bright Glowing Touchscreen UI Display (x=17..27, y=4..10)
    c.rect(17, 4, 27, 10, nv2)
    # Glowing electric-cyan top search/title header bar (y=4..5)
    c.hline(17, 27, 4, gl6)
    c.set(17, 4, w6)
    c.hline(17, 27, 5, tl4)
    # Vibrant genre/ranking touch buttons on left of screen (x=18..21, y=6..9)
    c.rect(18, 6, 19, 7, pk5)     # J-POP hot-pink tile
    c.set(18, 6, w6)
    c.rect(20, 6, 21, 7, y5)      # Anime/Ranking gold tile
    c.rect(18, 8, 19, 9, tl5)     # History cyan tile
    c.rect(20, 8, 21, 9, o5)      # Reserve orange button
    # Glowing song-selection list rows on right of screen (x=23..26, y=6..9)
    c.hline(23, 26, 6, w6)
    c.hline(23, 25, 8, gl5)
    c.hline(23, 26, 9, pk4)       # highlighted active song row

    # White touchscreen stylus pen clipped in right dock holder (x=29..30, y=5..11)
    c.vline(30, 5, 10, w5)
    c.set(30, 5, w6)
    c.set(30, 11, st5)            # stylus tip

    c.save("jp-j11-karaoke-mic-pad")


# ---------------------------------------------------------------------------
# 2. jp-j11-cocktail-shaker-s (32x16, 2x1, C)
# Chrome cocktail shaker beside a triangular martini glass with olive and an amber whiskey rocks glass.
# ---------------------------------------------------------------------------
def gen_cocktail_shaker_s() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    st2, st3, st4, st5, st6 = P["steel"][2:7]
    w5, w6 = P["white"][5], P["white"][6]
    cw4, cw5 = P["coolwhite"][4], P["coolwhite"][5]
    gl3, gl4, gl5, gl6 = P["glass"][3:7]
    fl4, fl5 = P["foliage"][4], P["foliage"][5]
    ms4 = P["moss"][4]
    rd5 = P["red"][5]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    o2, o3, o4, o5 = P["orange"][2:6]

    # Contact shadows (chrome cobbler shaker + martini stem foot + whiskey rocks tumbler)
    c.ellipse(6.0, 13.2, 3.6, 1.5, sh)
    c.ellipse(16.0, 13.3, 3.5, 1.4, sh)
    c.ellipse(26.0, 13.2, 4.0, 1.5, sh)

    # --- 1. Left: Gleaming 3-Piece Chrome Cobbler Cocktail Shaker (x=2..9, y=1..13) ---
    # Top cylindrical jigger cap (x=4..7, y=1..2)
    c.hline(4, 7, 1, w6)
    c.hline(4, 7, 2, st5)
    c.set(4, 2, w6)
    c.set(7, 2, st3)
    # Domed strainer shoulder (x=3..8, y=3..5)
    c.hline(3, 8, 3, st6)
    c.set(4, 3, w6)
    c.rect(3, 4, 8, 5, st5)
    c.vline(4, 4, 5, w6)          # vertical mirror-chrome highlight streak
    c.vline(6, 4, 5, st3)         # high-contrast dark chrome core reflection
    c.vline(8, 4, 5, st2)
    # Crisp horizontal mid-body separation seam (x=2..9, y=6)
    c.hline(2, 9, 6, st6)
    c.set(3, 6, w6)
    c.set(4, 6, w6)
    c.set(9, 6, st3)
    # Tapered stainless shaker tumbler body (x=3..8, y=7..12; base x=4..7, y=13)
    for sy in range(7, 13):
        c.set(3, sy, st6)
        c.set(4, sy, w6)          # bright specular chrome reflection bar
        c.set(5, sy, st5)
        c.set(6, sy, st3)         # dark metallic environment reflection
        c.set(7, sy, st5)         # secondary bounce highlight
        c.set(8, sy, st2)         # shaded right cylinder edge
    c.hline(4, 7, 13, st4)
    c.set(4, 13, st6)

    # --- 2. Center: Triangular Crystal Martini Glass with Skewer Olive (x=11..20, y=2..13) ---
    # Wide crystal rim at y=4 (x=11..20)
    c.hline(12, 19, 4, gl6)
    c.set(11, 4, w6)
    c.set(12, 4, w6)
    c.set(20, 4, gl5)
    # Inverted V-cone martini bowl tapering down to stem (y=5..8)
    c.hline(12, 19, 5, cw5)       # crisp dry-martini liquid meniscus
    c.set(12, 5, w6)
    c.set(19, 5, gl4)
    c.hline(13, 18, 6, gl5)
    c.set(13, 6, w6)
    c.hline(14, 17, 7, gl5)
    c.set(14, 7, gl6)
    c.hline(15, 16, 8, gl6)

    # Plump Green Martini Olive with Red Pimento on Gold Cocktail Pick (x=15..19, y=2..6)
    c.set(19, 2, y5)              # gold pick finial poking above rim!
    c.set(18, 3, y4)              # pick shaft
    c.rect(15, 5, 17, 6, fl5)     # green olive submerged/resting in bowl
    c.set(17, 6, fl4)
    c.set(15, 5, ms4)             # olive highlight
    c.set(16, 5, rd5)             # iconic red pimento stuffing dot!

    # Slender crystal stem (x=15..16, y=9..12) & wide flat glass base (x=13..18, y=13)
    c.vline(15, 9, 12, w6)
    c.vline(16, 9, 12, gl4)
    c.hline(13, 18, 13, gl6)
    c.set(13, 13, w6)
    c.set(18, 13, gl4)

    # --- 3. Right: Amber Single-Malt Whiskey Rocks Tumbler with Ice Sphere (x=22..29, y=6..13) ---
    # Crystal Old-Fashioned glass rim (x=22..29, y=6)
    c.hline(23, 28, 6, gl6)
    c.set(22, 6, w6)
    c.set(23, 6, w6)
    c.set(29, 6, gl4)
    # Glass upper wall & hand-carved translucent ice ball peeking above amber whiskey (y=7..8)
    c.vline(22, 7, 12, gl6)       # left crystal wall reflection
    c.vline(29, 7, 12, gl4)       # right crystal wall edge
    c.rect(24, 7, 26, 8, gl6)     # carved ice cube / ice sphere top
    c.set(24, 7, w6)
    c.set(25, 7, w6)
    c.set(23, 7, gl4)
    c.set(27, 7, gl4)
    c.set(28, 7, gl3)
    # Glowing golden-amber whiskey liquid filling lower bowl (x=23..28, y=8..11)
    c.hline(23, 28, 8, o5)
    c.set(25, 8, w6)              # ice cube refraction inside whiskey
    c.set(26, 8, y5)
    c.rect(23, 9, 28, 10, o4)
    c.set(23, 9, y5)              # warm golden backlit whiskey glow
    c.set(24, 9, o5)
    c.set(28, 10, o2)
    c.hline(23, 28, 11, o3)
    # Thick heavy cut-crystal sham base at bottom of rocks glass (x=22..29, y=12..13)
    c.hline(23, 28, 12, gl6)
    c.set(23, 12, w6)
    c.set(24, 12, w6)
    c.hline(23, 28, 13, gl5)
    c.set(23, 13, gl6)

    c.save("jp-j11-cocktail-shaker-s")


# ---------------------------------------------------------------------------
# 3. jp-j11-vinyl-headphones (32x16, 2x1, C)
# Black 12-inch vinyl record peeking from a bright sleeve beside coiled DJ headphones.
# ---------------------------------------------------------------------------
def gen_vinyl_headphones() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3, kr4, kr5 = P["kuro"][1:6]
    st4, st5, st6 = P["steel"][4:7]
    w5, w6 = P["white"][5], P["white"][6]
    pk3, pk4, pk5 = P["pink"][3:6]
    rd4, rd5 = P["red"][4], P["red"][5]
    y3, y4, y5 = P["yellow"][3:6]
    o4, o5 = P["orange"][4], P["orange"][5]
    tl4, tl5 = P["teal"][4], P["teal"][5]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    bl4, bl5 = P["blue"][4], P["blue"][5]
    nv1, nv2, nv3 = P["navy"][1:4]

    # Contact shadows (LP jacket + peeking vinyl disc + sticker + DJ headphones)
    c.rect(3, 4, 13, 14, sh)
    c.ellipse(14.0, 9.5, 4.8, 4.2, sh)
    c.ellipse(25.2, 11.8, 5.2, 2.5, sh)
    c.rect(17, 12, 21, 15, sh)

    # --- 1. Center-Left: Black 12-Inch Vinyl LP Disc Sliding Out of Sleeve (x=9..18, y=3..12) ---
    # Draw circular vinyl disc first so the bright album jacket overlaps its left half cleanly!
    c.ellipse(13.5, 7.5, 4.6, 4.6, kr1)
    c.ellipse(13.5, 7.5, 3.8, 3.8, kr2)
    c.ellipse(13.5, 7.5, 2.8, 2.8, kr1)
    # Iconic diagonal vinyl micro-groove light sheen on upper-right & lower-right arcs
    c.set(15, 4, kr4)
    c.set(16, 5, kr5)
    c.set(17, 6, kr4)
    c.set(16, 10, kr4)
    c.set(15, 11, kr3)
    # Bright crimson-and-gold round center record label (x=12..15, y=6..9) + spindle hole
    c.rect(12, 6, 15, 9, rd4)
    c.set(13, 6, rd5)
    c.set(14, 7, y5)
    c.set(13, 8, y4)
    c.set(13, 7, sh)              # 1px center turntable spindle hole!

    # --- 2. Left: Bright Shibuya City-Pop / Club 12-Inch LP Album Jacket (x=2..12, y=2..13) ---
    c.rect(2, 2, 12, 13, nv2)
    # Vivid sunset-magenta & electric-cyan Shibuya album cover artwork
    c.rect(2, 2, 11, 12, bl4)
    c.hline(2, 11, 2, gl6)        # glossy top sleeve edge highlight
    c.vline(2, 2, 12, pk5)        # bright spine highlight
    c.rect(3, 3, 11, 7, pk4)      # vibrant neon pink upper sky
    c.hline(3, 11, 3, pk5)
    # Golden retro sun / neon disc motif on cover (x=6..9, y=5..8)
    c.rect(6, 5, 9, 8, y5)
    c.hline(6, 9, 7, o5)
    # Night city skyline silhouette & cyan laser stripe across lower cover (y=8..11)
    c.hline(3, 11, 9, nv1)
    c.set(4, 8, nv1)
    c.set(8, 8, nv1)
    c.set(10, 8, nv1)
    c.hline(3, 11, 10, tl5)       # electric cyan synthwave grid bar
    c.hline(3, 11, 11, nv2)
    # Yellow Shibuya record-shop BPM / hype sticker on top-left corner of sleeve (x=3..4, y=3..4)
    c.rect(3, 3, 4, 4, y5)
    c.set(4, 4, rd5)
    # Shaded right sleeve opening lip casting 1px shadow onto vinyl disc (x=12)
    c.vline(12, 3, 12, nv1)

    # --- 3. Foreground Gap: Die-Cut Street Club Vinyl Sticker (x=16..19, y=11..14) ---
    c.rect(16, 11, 19, 14, w6)    # white die-cut sticker border
    c.rect(17, 12, 18, 13, tl5)   # neon cyan/yellow club logo core
    c.set(18, 12, y5)

    # --- 4. Right: Coiled Pro DJ Swivel Headphones (x=20..30, y=2..14) ---
    # Brushed-steel & padded leather headband arch at top (x=21..29, y=2..4)
    c.hline(23, 27, 2, st6)
    c.set(24, 2, w6)              # crisp metallic headband arch glint for 1x readability!
    c.hline(22, 28, 3, kr3)
    c.set(22, 3, st5)
    c.set(28, 3, kr4)
    c.set(21, 4, st5)
    c.set(29, 4, kr4)
    # Silver swivel yokes (y=5)
    c.set(21, 5, st6)
    c.set(29, 5, st5)

    # Left & Right Closed-Back DJ Earcups (x=20..23 and x=27..30, y=6..9)
    # Left earcup: silver-ringed outer shell + plush dark ear cushion facing inward
    c.rect(20, 6, 22, 9, kr2)
    c.vline(20, 6, 9, st6)        # brushed aluminum outer cup plate
    c.set(20, 6, w6)
    c.set(21, 7, tl5)             # neon cyan L-channel DJ ring accent
    c.vline(23, 6, 9, kr1)        # plush inward earpad cushion
    # Right earcup: inward pad + brushed silver outer housing
    c.vline(27, 6, 9, kr1)        # plush inward earpad cushion
    c.rect(28, 6, 30, 9, kr2)
    c.set(29, 7, pk5)             # neon pink R-channel DJ ring accent
    c.vline(30, 6, 9, st5)
    c.set(30, 6, st6)

    # Coiled DJ spiral cord & gleaming gold 1/4-inch stereo jack below cups (x=22..28, y=10..13)
    c.set(21, 10, kr3)
    c.set(22, 11, kr4)
    c.set(23, 12, kr2)
    c.set(24, 11, kr4)
    c.set(25, 12, kr2)
    c.set(26, 11, kr4)
    c.set(27, 12, st6)            # silver strain-relief sleeve
    c.hline(28, 29, 13, y5)       # gold-plated 6.3mm TRS stereo plug!
    c.set(27, 13, y4)

    c.save("jp-j11-vinyl-headphones")


# ---------------------------------------------------------------------------
# 4. jp-j11-detective-badge-f (32x16, 2x1, C)
# Open leather detective notebook, brass magnifying glass, white business card and silver key.
# ---------------------------------------------------------------------------
def gen_detective_badge_f() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3 = P["kuro"][1:4]
    dw1, dw2, dw3, dw4 = P["darkwood"][1:5]
    wd3, wd4, wd5, wd6 = P["wood"][3:7]
    cr4, cr5, cr6 = P["cream"][4:7]
    w5, w6 = P["white"][5], P["white"][6]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    y2, y3, y4, y5 = P["yellow"][2:6]
    o4 = P["orange"][4]
    gl4, gl5, gl6 = P["glass"][4:7]
    st3, st4, st5, st6 = P["steel"][3:7]
    rd4, rd5 = P["red"][4], P["red"][5]
    nv2, nv3 = P["navy"][2], P["navy"][3]

    # Contact shadows (open leather notebook + magnifying glass + business card + silver key)
    c.rect(3, 4, 14, 14, sh)
    c.ellipse(17.5, 7.2, 3.8, 3.6, sh)
    c.line(19, 10, 22, 14, sh)
    c.rect(24, 3, 31, 8, sh)
    c.rect(24, 10, 31, 14, sh)

    # --- 1. Left: Open Dark-Leather Private Detective Notebook with Gold Badge Flap (x=2..13, y=2..13) ---
    # Rich dark-brown leather cover exterior rim (x=2..13, y=2..13)
    c.rect(2, 2, 13, 13, dw2)
    c.hline(2, 12, 2, wd5)        # top-lit stitched leather edge
    c.vline(2, 2, 12, wd5)        # left-lit leather cover edge
    c.hline(2, 13, 12, dw3)

    # Left inner leather ID pocket / gold detective shield badge (x=3..7, y=3..11)
    c.rect(3, 3, 7, 11, dw4)
    # Gleaming gold detective shield badge pinned inside left flap (x=4..6, y=4..7)
    c.rect(4, 4, 6, 6, y5)
    c.set(4, 4, w6)               # metallic gold crest specular glint
    c.set(5, 5, o4)               # engraved star core
    c.set(6, 6, y3)
    c.set(5, 7, y4)               # pointed shield bottom tip!
    # Tiny white agency ID slip below badge (x=4..6, y=9..10)
    c.rect(4, 9, 6, 10, cr6)
    c.set(5, 9, nv3)

    # Center notebook binding crease & red ribbon bookmark tail (x=8, y=3..13)
    c.vline(8, 3, 11, dw1)
    c.vline(8, 12, 13, rd4)       # crimson bookmark ribbon tail!
    c.set(8, 12, rd5)

    # Right ruled cream investigation notepad page (x=9..12, y=3..11)
    c.rect(9, 3, 12, 11, cr6)
    c.vline(12, 3, 11, cr4)       # page fore-edge stack shading
    c.hline(9, 11, 4, kr3)        # handwritten clue line 1
    c.hline(9, 11, 6, kr3)        # handwritten clue line 2
    c.hline(9, 11, 8, rd4)        # red-underlined suspect note!
    c.hline(9, 10, 10, kr3)

    # --- 2. Center: Polished Brass Magnifying Glass (x=14..22, y=2..13) ---
    # Circular gleaming golden-brass outer lens frame (x=14..20, y=2..8)
    c.hline(16, 18, 2, y5)
    c.set(15, 3, w6)              # bright brass top-left glint
    c.set(19, 3, y4)
    c.vline(14, 4, 6, y5)
    c.vline(20, 4, 6, y3)
    c.set(15, 7, y4)
    c.set(19, 7, y3)
    c.hline(16, 18, 8, y3)

    # Translucent convex sky-cyan glass lens inside rim (x=15..19, y=4..6 + cross)
    c.rect(15, 4, 19, 6, gl5)
    c.hline(16, 18, 3, gl5)
    c.hline(16, 18, 7, gl4)
    # Crisp diagonal white specular glass lens reflection!
    c.set(16, 4, w6)
    c.set(17, 3, gl6)
    c.set(15, 5, w6)
    c.set(18, 6, gl6)

    # Brass collar ferrule & turned mahogany handle angled to bottom-right (x=19..22, y=8..13)
    c.set(19, 8, y5)              # brass neck collar
    c.set(20, 9, wd6)
    c.set(19, 9, y4)
    c.set(20, 10, wd5)
    c.set(21, 10, wd6)
    c.set(21, 11, wd5)
    c.set(22, 11, wd4)
    c.set(21, 12, wd3)
    c.set(22, 12, y4)             # brass pommel tip at end of handle!

    # --- 3. Top-Right: Crisp White Detective Agency Business Card / Meishi (x=23..30, y=2..6) ---
    c.rect(23, 2, 30, 6, cw3)
    c.rect(23, 2, 29, 5, w6)
    c.hline(24, 27, 3, nv2)       # printed agency name line
    c.hline(24, 26, 4, cw3)       # phone / Shinjuku address micro-text
    c.set(28, 4, rd5)             # authentic tiny red Japanese hanko seal stamp!

    # --- 4. Bottom-Right: Gleaming Silver Office / Locker Key (x=23..30, y=9..13) ---
    # Round silver key bow (head) on left with dark keyhole ring cutout (x=23..25, y=9..12)
    c.rect(23, 9, 25, 12, st6)
    c.set(23, 9, w6)              # bright silver glint
    c.set(24, 9, w6)
    c.vline(25, 10, 12, st4)
    c.hline(23, 25, 12, st4)
    c.set(24, 10, sh)             # dark hole punched through key bow!
    # Horizontal notched key blade & teeth pointing right (x=26..30, y=10..12)
    c.hline(26, 30, 10, w6)       # top-lit key shaft spine
    c.set(26, 11, st5)            # shoulder collar
    c.set(28, 11, st6)            # key tooth 1
    c.set(28, 12, st4)
    c.set(30, 11, st6)            # key tooth 2 at tip
    c.set(29, 11, st4)

    c.save("jp-j11-detective-badge-f")


# ---------------------------------------------------------------------------
# 5. jp-j11-live-ticket-band (32x16, 2x1, C)
# Printed rock livehouse paper ticket stub, neon wristband and metallic one-drink token.
# ---------------------------------------------------------------------------
def gen_live_ticket_band() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    w5, w6 = P["white"][5], P["white"][6]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    rd3, rd4, rd5 = P["red"][3:6]
    pk3, pk4, pk5 = P["pink"][3:6]
    nv1, nv2, nv3 = P["navy"][1:4]
    bl4, bl5 = P["blue"][4], P["blue"][5]
    tl3, tl4, tl5 = P["teal"][3:6]
    fl5, fl6 = P["foliage"][5], P["foliage"][6]
    y2, y3, y4, y5 = P["yellow"][2:6]
    o3, o4 = P["orange"][3], P["orange"][4]

    # Contact shadows (paper livehouse ticket + looped neon wristband + metallic drink coin)
    c.rect(3, 5, 17, 13, sh)
    c.ellipse(21.5, 6.8, 4.4, 3.2, sh)
    c.ellipse(27.0, 12.2, 3.6, 2.5, sh)

    # --- 1. Left: Printed Rock Livehouse Paper Ticket with Perforated Stub (x=2..16, y=4..12) ---
    c.rect(2, 4, 16, 12, cw3)     # 3/4 paper thickness under-edge
    c.rect(2, 4, 15, 11, w6)      # crisp white coated ticket stock
    # Bold crimson-and-indigo rock gig graphic banner on left end (x=2..5, y=4..11)
    c.rect(2, 4, 5, 11, nv2)
    c.vline(2, 4, 11, rd5)        # crimson livehouse accent stripe
    c.set(4, 5, y5)               # golden lightning / rock star emblem!
    c.set(3, 6, y5)
    c.set(4, 7, pk5)
    c.hline(3, 5, 9, tl5)
    # Main ticket body typography: band logo bar, date/door time & barcode (x=7..11, y=5..10)
    c.hline(7, 11, 5, rd4)        # bold red "LIVE!" headline bar
    c.set(7, 5, rd5)
    c.hline(7, 11, 7, nv2)        # band title row
    c.hline(7, 10, 9, cw3)        # venue / door open info
    c.set(11, 9, bl4)
    # Dotted vertical tear-off perforation seam at x=12 (y=4..11)
    for py in range(4, 12):
        c.set(12, py, cw2 if (py % 2 == 0) else cr5)
    # Detachable right admission stub (x=13..15, y=4..11) with torn notch teeth on x=16
    c.rect(13, 4, 15, 11, cr6)
    c.vline(14, 5, 9, nv3)        # vertical seat/serial number on stub
    c.set(14, 10, rd5)
    for py in (5, 7, 9, 11):
        c.set(16, py, cw4)        # crisp torn stub perforation teeth!

    # --- 2. Top-Right: Looped Neon Livehouse Admission Wristband (x=18..25, y=2..8) ---
    # 3D oval Tyvek/silicone band in electric neon lime-cyan + hot-pink VIP/barcode clasp!
    c.hline(19, 24, 2, fl6)       # glowing top neon green-cyan rim
    c.set(20, 2, w6)
    c.hline(19, 24, 3, tl5)       # inner back wall of band loop
    c.vline(18, 3, 7, fl6)        # bright left curved loop wall
    c.vline(25, 3, 7, tl4)        # shaded right curved loop wall
    # Hollow center opening (x=20..23, y=4..5) left dark/shadowed so 3D loop reads unmistakably!
    c.rect(19, 4, 24, 5, sh)
    c.set(19, 4, tl3)
    c.set(24, 4, tl3)
    # Front lower arc of neon wristband with hot-pink security clasp & white QR/serial tag (y=6..8)
    c.hline(18, 25, 6, fl6)
    c.hline(19, 24, 7, tl5)
    c.rect(20, 6, 22, 7, pk5)     # neon magenta tamper-seal clasp
    c.set(21, 6, w6)              # white barcode square on wristband
    c.hline(19, 24, 8, tl3)       # 3/4 lower edge thickness

    # --- 3. Bottom-Right: Metallic Brass '1 DRINK' Livehouse Token Coin (x=24..30, y=8..13) ---
    # Chunky stamped golden-brass drink medal handed out at Tokyo livehouse doors
    c.hline(25, 29, 8, y5)
    c.set(26, 8, w6)              # top-left metallic coin rim specular glint
    c.rect(24, 9, 30, 12, y4)
    c.vline(24, 9, 11, y5)
    c.set(24, 9, w6)
    c.vline(30, 9, 12, y2)
    # Recessed inner coin field & embossed '1' drink emblem (x=25..29, y=9..11)
    c.rect(25, 9, 29, 11, o4)
    c.vline(27, 9, 11, w6)        # crisp stamped numeral '1' in center of drink coin!
    c.set(26, 9, y5)
    # Milled 3/4 metallic coin thickness along bottom rim (y=12..13)
    c.hline(25, 29, 12, y5)
    c.hline(25, 29, 13, o3)
    c.set(25, 13, y3)

    c.save("jp-j11-live-ticket-band")


# ---------------------------------------------------------------------------
# 6. jp-j11-mahjong-tiles-set (32x16, 2x1, C)
# Ivory-and-green mahjong tiles lined neatly with spotted scoring sticks and tiny red-dot dice.
# ---------------------------------------------------------------------------
def gen_mahjong_tiles_set() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w5, w6 = P["white"][5], P["white"][6]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    cr4, cr5, cr6 = P["cream"][4:7]
    gr2, gr3, gr4, gr5 = P["green"][2:6]
    rd4, rd5 = P["red"][4], P["red"][5]
    bl4, bl5 = P["blue"][4], P["blue"][5]
    nv2 = P["navy"][2]

    # Contact shadows (row of 4 standing mahjong tiles + 2 tenbou sticks + 2 red-pip dice)
    c.rect(3, 4, 22, 10, sh)
    c.rect(3, 12, 21, 15, sh)
    c.rect(24, 5, 28, 9, sh)
    c.rect(26, 10, 31, 14, sh)

    # --- 1. Top-Left: Neat Wall of Four Ivory-and-Green Riichi Mahjong Tiles (x=2..21, y=2..9) ---
    # Each tile is 5px wide (x=2..6, 7..11, 12..16, 17..21):
    # - y=2..3: Emerald-green curved back/top plane (3/4 top depth!)
    # - y=4..8: Bone-ivory front carved face
    # - y=9: Shaded bottom ivory foot
    tile_xs = [2, 7, 12, 17]
    for tx in tile_xs:
        # Emerald-green acrylic tile back visible across 3/4 top (y=2..3)
        c.hline(tx, tx + 3, 2, gr5)
        c.set(tx, 2, gr5)
        c.set(tx + 4, 2, gr3)
        c.hline(tx, tx + 3, 3, gr4)
        c.set(tx + 4, 3, gr2)
        # Cream-ivory front face (y=4..8) with 1px vertical seam shadow at tx+4
        c.rect(tx, 4, tx + 3, 8, w6)
        c.hline(tx, tx + 3, 8, cr5)
        c.vline(tx + 4, 4, 8, cw3)    # crisp inter-tile bevel groove!
        c.hline(tx, tx + 4, 9, cw2)   # grounded bottom lip

    # Rightmost tile shows emerald-green right side-back thickness on x=21!
    c.vline(21, 2, 8, gr3)
    c.set(21, 9, gr2)

    # Distinct Iconic Carved Tile Glyphs on the 4 Ivory Faces (y=5..7):
    # Tile 1 (x=2..5): Chun (紅中 — Crimson Red Dragon glyph)
    c.vline(4, 4, 7, rd5)
    c.box(3, 5, 5, 6, rd4)
    c.set(4, 5, w6)

    # Tile 2 (x=7..10): Hatsu (綠發 — Emerald Green Dragon glyph)
    c.set(8, 5, gr4)
    c.set(9, 5, gr5)
    c.hline(8, 10, 6, gr3)
    c.set(8, 7, gr4)
    c.set(10, 7, gr4)

    # Tile 3 (x=12..15): Sansou / Pinzu Circles (Blue & Red circle pips)
    c.set(13, 5, bl4)
    c.set(14, 6, rd5)
    c.set(15, 7, gr4)
    c.set(13, 7, bl4)

    # Tile 4 (x=17..20): Manzu Character Tile (Black numeral top + crimson 萬 bottom)
    c.hline(18, 19, 5, nv2)
    c.rect(18, 6, 19, 7, rd5)
    c.set(19, 7, rd4)

    # --- 2. Bottom: Two Spotted Ivory Riichi Scoring Sticks / Tenbou (x=2..20, y=11..14) ---
    # Upper stick: Classic 1,000-pt Riichi stick with single bright crimson center dot (x=2..18, y=11..12)
    c.hline(2, 18, 11, w6)
    c.hline(2, 18, 12, cr4)
    c.rect(10, 11, 11, 11, rd5)   # iconic red center Riichi pip!

    # Lower stick: 10,000-pt / 5,000-pt spotted scoring stick offset right (x=4..20, y=13..14)
    c.hline(4, 20, 13, cr6)
    c.set(4, 13, w6)
    c.hline(4, 20, 14, cw2)
    c.set(9, 13, nv2)             # dark end pip cluster L
    c.set(11, 13, rd5)            # red center pip cluster
    c.set(12, 13, rd4)
    c.set(13, 13, rd5)
    c.set(15, 13, nv2)            # dark end pip cluster R

    # --- 3. Right: Pair of Tiny Bone-White Red-Dot Mahjong Dice (x=23..30, y=4..13) ---
    # Die 1 (Top-right, x=23..27, y=4..8): Showing oversized red '1' ace pip on top face!
    c.rect(23, 4, 27, 8, cw3)
    c.rect(23, 4, 26, 7, w6)
    c.set(24, 5, rd5)             # signature Japanese oversized red 1-dot!
    c.set(25, 5, rd4)
    c.set(27, 6, nv2)             # side pip on shaded right face

    # Die 2 (Bottom-right, x=25..30, y=9..13): Showing red '4' / dark pips
    c.rect(26, 9, 30, 13, cw3)
    c.rect(26, 9, 29, 12, w6)
    c.set(26, 9, rd5)             # red corner pip 1
    c.set(28, 9, rd5)             # red corner pip 2
    c.set(26, 11, rd4)            # red corner pip 3
    c.set(28, 11, rd4)            # red corner pip 4
    c.set(30, 11, nv2)            # side face pip

    c.save("jp-j11-mahjong-tiles-set")


# ---------------------------------------------------------------------------
# 7. jp-j11-vinyl-umbrella-st (32x16, 2x1, C)
# Classic Japanese clear plastic convenience-store vinyl umbrella lying folded beside a damp evening newspaper.
# ---------------------------------------------------------------------------
def gen_vinyl_umbrella_st() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w4, w5, w6 = P["white"][4:7]
    cw1, cw2, cw3, cw4, cw5 = P["coolwhite"][1:6]
    gl3, gl4, gl5, gl6 = P["glass"][3:7]
    st3, st4, st5, st6 = P["steel"][3:7]
    rd4, rd5 = P["red"][4], P["red"][5]
    bl3, bl4, bl5 = P["blue"][3:6]
    nv2 = P["navy"][2]

    # Contact shadows (horizontal J-hook vinyl umbrella + folded evening newspaper)
    c.hline(3, 6, 8, sh)
    c.rect(7, 5, 30, 8, sh)
    c.rect(9, 10, 27, 15, sh)

    # --- 1. Upper Span: Classic Konbini Clear Plastic Vinyl Umbrella Lying Folded (x=1..30, y=2..7) ---
    # Curved white matte-plastic J-hook handle on left (x=1..6, y=2..7) — hollow center so J-curve is unmistakable!
    c.hline(2, 4, 2, w6)          # top curve of J-hook
    c.set(1, 3, w6)
    c.set(1, 4, w6)
    c.set(1, 5, w5)
    c.set(2, 6, w5)
    c.hline(3, 6, 6, w6)          # main horizontal handle shaft into umbrella
    c.hline(2, 6, 7, cw3)         # shaded underside of J-hook
    c.set(4, 3, cw3)              # tip of J-hook return
    # Chrome snap runner collar at throat of canopy (x=7, y=4..6)
    c.vline(7, 4, 6, st6)
    c.set(7, 4, w6)

    # Rolled translucent clear-vinyl canopy tapering smoothly to right tip (x=8..27, y=3..7)
    c.rect(8, 3, 21, 6, gl5)
    c.rect(22, 4, 27, 6, gl5)
    # Crisp white fiberglass ribs & glossy wet vinyl highlights along upper canopy
    c.hline(8, 21, 3, gl6)
    c.hline(9, 25, 4, w6)         # bright wet vinyl specular highlight + white rib!
    c.hline(8, 24, 5, gl4)        # translucent mid-fold shadow pleat
    c.hline(8, 26, 6, gl6)        # lower clear PVC hem catchlight
    c.hline(8, 21, 7, gl3)        # damp underside crease
    # Classic white vinyl snap-button wrap strap cinched around mid-canopy (x=16..17, y=3..6)
    c.rect(16, 3, 17, 6, w6)
    c.set(17, 5, st5)             # tiny silver snap button!
    c.set(16, 6, cw4)
    # Raindrop glints on vinyl & nearby wet surface
    c.set(12, 3, w6)
    c.set(20, 3, w6)
    c.set(4, 11, gl6)             # tiny rainwater droplet on ground left of newspaper
    c.set(5, 12, gl5)
    # Pointed white/silver ferrule umbrella tip at far right (x=28..30, y=5)
    c.set(28, 5, st6)
    c.set(29, 5, w6)
    c.set(30, 5, cw4)

    # --- 2. Lower Center-Right: Folded Damp Tokyo Evening Newspaper (x=8..26, y=8..14) ---
    # 3/4 thick folded newsprint stack with slightly damp cool-grey right corner
    c.rect(8, 8, 26, 14, cw2)
    c.rect(8, 8, 25, 12, cw5)
    c.hline(8, 23, 8, w6)         # crisp top fold highlight
    c.vline(8, 8, 12, w6)         # left spine fold highlight
    # Damp rain-darkened top-right newsprint corner (x=22..25, y=8..10)
    c.rect(23, 8, 25, 10, cw3)
    c.set(25, 8, gl5)

    # Evening Sports/News Masthead Banner (red & blue Tokyo Yukan header, x=10..15, y=9)
    c.hline(10, 13, 9, rd5)
    c.hline(14, 15, 9, bl4)
    # Grayscale front-page news photograph box (x=17..21, y=9..11)
    c.rect(17, 9, 21, 11, st3)
    c.set(18, 9, st5)
    c.set(19, 10, st6)
    # Multi-column dark ink headline & text rows on left (x=10..15, y=10..11)
    c.hline(10, 15, 10, nv2)
    c.hline(10, 12, 11, st4)
    c.hline(14, 15, 11, st4)
    # Layered 3/4 folded newsprint page edges at bottom (y=13..14)
    c.hline(9, 25, 13, cw4)
    c.hline(8, 25, 14, cw1)

    c.save("jp-j11-vinyl-umbrella-st")


# ---------------------------------------------------------------------------
# 8. jp-j11-night-coffee-cig (32x16, 2x1, C)
# Boss-style canned coffee, silver tabletop ashtray, red lighter and glowing night smartphone.
# ---------------------------------------------------------------------------
def gen_night_coffee_cig() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3, kr4 = P["kuro"][1:5]
    st2, st3, st4, st5, st6 = P["steel"][2:7]
    w5, w6 = P["white"][5], P["white"][6]
    cw4 = P["coolwhite"][4]
    nv1, nv2, nv3, nv4 = P["navy"][1:5]
    bl4, bl5 = P["blue"][4], P["blue"][5]
    y3, y4, y5 = P["yellow"][3:6]
    o3, o4, o5 = P["orange"][3:6]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    tl4, tl5 = P["teal"][4], P["teal"][5]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    pk4, pk5 = P["pink"][4], P["pink"][5]

    # Contact shadows (canned coffee + silver ashtray + red 100-yen lighter + glowing smartphone)
    c.ellipse(5.0, 13.0, 3.3, 1.4, sh)
    c.ellipse(13.0, 12.6, 4.2, 2.0, sh)
    c.rect(18, 7, 21, 14, sh)
    c.rect(23, 4, 31, 14, sh)

    # --- 1. Far-Left: Classic Japanese Vending-Machine 'Boss'-Style Canned Coffee (x=2..7, y=2..13) ---
    # Brushed aluminum pull-tab top ellipse (x=2..7, y=2..3)
    c.hline(3, 6, 2, w6)
    c.hline(2, 7, 3, st6)
    c.set(5, 3, kr1)              # dark popped sip-hole!
    c.set(3, 3, w6)
    # Deep navy-and-gold hot coffee steel can body (x=2..7, y=4..12)
    c.rect(2, 4, 7, 12, nv2)
    c.vline(2, 4, 12, nv4)        # left cylindrical metallic sheen
    c.vline(7, 4, 12, nv1)        # right cylindrical shadow
    # Golden-amber brand medallion / emblem band across center (x=2..7, y=6..9)
    c.rect(3, 6, 6, 9, y4)
    c.vline(3, 6, 9, y5)
    c.set(4, 7, nv2)              # iconic silhouette crest inside gold shield!
    c.set(5, 7, nv2)
    c.hline(3, 6, 5, w6)          # bold white logo lettering above crest
    # Classic red 'HOT / 温かい' bottom vending stripe (y=11) & silver chime base (y=13)
    c.hline(2, 7, 11, rd4)
    c.set(2, 11, rd5)
    c.hline(3, 6, 13, st5)
    c.set(3, 13, st6)

    # --- 2. Center-Left: Brushed-Silver Round Izakaya Tabletop Ashtray (x=9..15, y=7..13) ---
    # 3/4 oval stainless steel ashtray body & notched top rim
    c.ellipse(12.2, 10.5, 3.3, 2.5, st3)
    c.ellipse(12.2, 9.6, 3.3, 2.3, st6)
    c.set(10, 8, w6)              # bright stainless rim glint
    c.set(11, 7, w6)
    # Dark recessed ash well in center (x=11..13, y=9..10)
    c.rect(11, 9, 13, 10, kr1)
    c.set(13, 10, st4)            # fleck of grey ash
    # Tiny filter cigarette resting horizontally in left ashtray notch (x=8..12, y=8..9)
    c.hline(8, 9, 8, o4)          # amber cork filter tip sticking out left
    c.hline(10, 11, 8, w6)        # white rolled paper shaft
    c.set(12, 9, rd5)             # tiny glowing red ember inside tray!

    # --- 3. Center-Right: Classic Red Disposable Pocket Lighter (x=18..20, y=6..13) ---
    # Chrome windguard hood & flint wheel at top (x=18..20, y=6..7)
    c.rect(18, 6, 19, 7, st6)
    c.set(18, 6, w6)
    c.set(20, 7, kr2)             # dark thumb gas-lever button
    # Glossy crimson-red slim vertical plastic body (x=18..20, y=8..13)
    c.rect(18, 8, 20, 13, rd4)
    c.vline(18, 8, 13, rd5)       # left plastic highlight
    c.set(18, 8, w6)
    c.vline(20, 8, 13, rd2)       # right shaded edge
    c.hline(18, 20, 13, rd3)

    # --- 4. Far-Right: Glowing Night-Mode Smartphone (x=23..30, y=3..13) ---
    # Sleek charcoal-slate bezel & 3/4 bottom chassis edge (x=23..30, y=3..13)
    c.rect(23, 3, 30, 13, kr1)
    c.rect(23, 3, 29, 12, kr3)
    c.hline(23, 29, 3, kr4)
    c.vline(23, 3, 12, kr4)
    # Vivid backlit OLED night screen (x=24..28, y=4..11)
    c.rect(24, 4, 28, 11, nv2)
    c.set(26, 4, kr1)             # tiny top earpiece / camera island
    # Bright glowing lockscreen clock & neon Shinjuku chat notifications!
    c.hline(25, 27, 5, w6)        # crisp white digital night clock "23:45"
    c.hline(25, 27, 6, gl6)
    c.hline(24, 27, 8, tl5)       # glowing cyan message notification pill 1
    c.set(24, 8, w6)
    c.hline(25, 28, 10, pk5)      # glowing neon-pink music/alert pill 2
    c.hline(25, 27, 11, w6)       # bottom white gesture bar

    c.save("jp-j11-night-coffee-cig")


# ---------------------------------------------------------------------------
# 9. jp-j11-koban-flashlight (32x16, 2x1, C)
# Glowing crimson traffic baton wand, heavy black patrol flashlight and silver police whistle.
# ---------------------------------------------------------------------------
def gen_koban_flashlight() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3, kr4, kr5 = P["kuro"][1:6]
    st2, st3, st4, st5, st6 = P["steel"][2:7]
    w5, w6 = P["white"][5], P["white"][6]
    cw3, cw4 = P["coolwhite"][3], P["coolwhite"][4]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    o4, o5 = P["orange"][4], P["orange"][5]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    nv2, nv3, nv4 = P["navy"][2:5]

    # Contact shadows (crimson LED traffic baton + heavy black flashlight + silver police whistle)
    c.rect(3, 4, 24, 7, sh)
    c.rect(4, 10, 20, 15, sh)
    c.ellipse(26.2, 12.6, 3.8, 2.2, sh)

    # --- 1. Upper Span: Glowing Crimson Koban Traffic Baton Wand / Yudoto (x=1..23, y=2..6) ---
    # White wrist-lanyard loop at far left tail (x=1, y=4..5)
    c.set(1, 4, cw4)
    c.set(1, 5, cw3)
    # Ribbed dark-charcoal grip handle with silver guard & yellow power switch (x=2..8, y=3..5)
    c.rect(2, 3, 7, 5, kr2)
    c.hline(2, 7, 3, kr4)         # top cylindrical grip sheen
    c.hline(2, 7, 5, kr1)
    c.set(6, 4, y5)               # yellow mode/power button on handle
    c.vline(8, 2, 6, st6)         # flared silver hand-stop collar ring!
    c.set(8, 2, w6)

    # Long glowing crimson-red LED marshaling wand tube (x=9..22, y=3..5) + white end cap (x=23)
    c.hline(9, 22, 3, rd5)        # upper glowing crimson neon edge
    c.hline(9, 22, 4, o5)         # blazing bright orange-white internal LED core!
    for lx in (10, 13, 16, 19, 21):
        c.set(lx, 4, w6)          # discrete super-bright internal LED emitter points!
    c.hline(9, 22, 5, rd4)        # lower crimson tube glow
    c.vline(23, 3, 5, w6)         # white reflective plastic end-cap tip
    c.set(23, 5, cw3)

    # --- 2. Bottom-Left: Heavy Black Anodized Aluminum Patrol Flashlight (x=2..18, y=8..14) ---
    # Knurled heavy cylindrical battery barrel on left (x=2..12, y=9..13)
    c.rect(2, 9, 12, 13, kr2)
    c.hline(2, 12, 9, kr5)        # crisp top anodized aluminum sheen
    c.set(2, 9, st6)              # tail-cap bevel highlight
    c.hline(2, 12, 12, kr1)
    c.hline(2, 12, 13, sh)
    # Knurled diamond-grip texture & silver tactile push-switch on barrel
    c.set(5, 10, kr3)
    c.set(7, 10, kr3)
    c.set(9, 10, kr3)
    c.rect(10, 9, 11, 10, st5)    # silver side thumb switch
    c.set(10, 9, w6)

    # Flared wider tactical bell-head bezel & bright glowing reflector lens on right (x=13..18, y=8..14)
    c.rect(13, 8, 17, 13, kr3)
    c.hline(13, 17, 8, kr5)       # top head highlight
    c.hline(13, 17, 12, kr1)
    c.hline(13, 17, 13, kr1)
    c.vline(16, 8, 13, st5)       # silver stainless strike-bezel ring
    # Bright illuminated glass reflector lens face aimed right (x=17..18, y=9..12)
    c.vline(17, 9, 12, gl6)
    c.vline(18, 9, 12, w6)
    c.set(17, 10, y5)             # warm halogen/LED bulb core glint!
    c.set(18, 10, w6)

    # --- 3. Right: Gleaming Chrome Police Pea-Whistle on Braided Lanyard Cord (x=21..30, y=5..13) ---
    # Coiled navy-and-white braided police lanyard loop above whistle (x=25..29, y=5..8)
    c.hline(26, 28, 5, nv4)
    c.set(25, 6, cw4)
    c.set(29, 6, nv3)
    c.set(25, 7, nv4)
    c.set(29, 7, cw3)
    c.set(26, 8, st6)             # whistle swivel lanyard ring

    # Classic snail-profile chrome police whistle drum & angled mouthpiece (x=21..29, y=9..13)
    # Tapered mouthpiece extending upper-left (x=21..23, y=9..11) — 2px clean gap from flashlight lens!
    c.rect(21, 9, 23, 10, st6)
    c.set(21, 9, w6)
    c.set(22, 9, w6)
    c.hline(22, 23, 11, st4)
    # Round gleaming chrome whistle resonance chamber (x=24..29, y=9..13)
    c.rect(24, 9, 29, 12, st6)
    c.hline(25, 28, 8, st5)
    c.set(25, 9, w6)              # dazzling mirror-chrome dome highlight!
    c.set(26, 9, w6)
    c.set(25, 10, w6)
    c.set(24, 10, kr1)            # dark whistle fipple air-slot notch!
    c.set(27, 11, st4)            # engraved police crest swirl in side of drum
    c.vline(29, 9, 12, st3)
    c.hline(25, 28, 13, st3)

    c.save("jp-j11-koban-flashlight")


# ---------------------------------------------------------------------------
# 10. jp-j11-street-flyers-can (32x16, 2x1, C)
# Scattered colorful club flyers, cyan graffiti spray-paint can and iced cafe takeout cup.
# ---------------------------------------------------------------------------
def gen_street_flyers_can() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    w5, w6 = P["white"][5], P["white"][6]
    cw3, cw4, cw5 = P["coolwhite"][3:6]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    st4, st5, st6 = P["steel"][4:7]
    y3, y4, y5 = P["yellow"][3:6]
    o4, o5 = P["orange"][4], P["orange"][5]
    pk3, pk4, pk5 = P["pink"][3:6]
    rd4, rd5 = P["red"][4], P["red"][5]
    bl3, bl4, bl5 = P["blue"][3:6]
    nv2 = P["navy"][2]
    tl2, tl3, tl4, tl5 = P["teal"][2:6]
    gl4, gl5, gl6 = P["glass"][4:7]
    gr4, gr5 = P["green"][4], P["green"][5]
    wd4, wd5 = P["wood"][4], P["wood"][5]
    cd4, cd5, cd6 = P["cedar"][4:7]

    # Contact shadows (3 scattered club flyers + cyan spray-paint can + iced cafe takeout cup)
    c.rect(3, 4, 10, 11, sh)
    c.rect(4, 8, 12, 15, sh)
    c.rect(9, 5, 16, 13, sh)
    c.ellipse(19.5, 13.0, 3.3, 1.4, sh)
    c.ellipse(27.0, 13.0, 3.4, 1.4, sh)

    # --- 1. Left: Three Scattered Overlapping Colorful Shibuya Club Flyers (x=2..15, y=3..14) ---
    # Flyer A (Top-left back: Sunny-Yellow & Red Electro/Hip-Hop Handbill, x=2..9, y=3..10)
    c.rect(2, 3, 9, 10, y4)
    c.hline(2, 8, 3, y5)
    c.vline(2, 3, 9, y5)
    c.hline(3, 7, 4, rd5)         # bold red club header
    c.rect(3, 5, 6, 7, kr1)       # high-contrast black vinyl/speaker graphic block
    c.set(4, 6, y5)

    # Flyer B (Bottom-left: Hot Neon-Pink Nightlife DJ Flyer, x=3..11, y=7..14)
    c.rect(3, 7, 11, 14, pk3)
    c.rect(3, 7, 10, 13, pk5)
    c.hline(3, 10, 7, w6)
    c.rect(4, 9, 8, 11, nv2)      # dark indigo club visual panel
    c.set(5, 10, tl5)             # neon cyan laser graphic
    c.set(7, 9, y5)
    c.hline(4, 9, 12, w6)

    # Flyer C (Center-left foreground: Crisp White & Cobalt-Blue Indie/Techno Flyer, x=8..15, y=4..12)
    c.rect(8, 4, 15, 12, cw3)
    c.rect(8, 4, 14, 11, w6)
    c.rect(9, 5, 13, 8, bl4)      # electric cobalt poster art block
    c.hline(9, 13, 5, bl5)
    c.set(10, 6, o5)              # vivid orange geometric accent
    c.set(11, 7, y5)
    c.set(12, 6, tl5)
    c.hline(9, 13, 9, nv2)        # club date & venue line
    c.hline(9, 11, 10, pk4)

    # --- 2. Center: Cyan Graffiti Aerosol Spray-Paint Can (x=17..22, y=2..13) ---
    # White plastic spray nozzle button at apex (x=19..20, y=2)
    c.set(19, 2, w6)
    c.set(20, 2, kr1)             # tiny dark spray nozzle orifice dot!
    # Domed brushed-steel aerosol top shoulder & mounting cup (x=17..22, y=3..4)
    c.hline(18, 21, 3, st6)
    c.set(18, 3, w6)
    c.hline(17, 22, 4, st5)
    c.set(17, 4, w6)
    c.set(22, 4, st4)
    # Electric cyan-teal spray can cylinder body (x=17..22, y=5..12)
    c.rect(17, 5, 22, 12, tl4)
    c.vline(17, 5, 12, gl6)       # glossy bright cyan-white left cylinder highlight
    c.vline(18, 5, 12, tl5)
    c.vline(22, 5, 12, tl2)       # shaded right cylinder edge
    # Street-art graffiti yellow & hot-pink label band across center of can (y=7..9)
    c.rect(18, 7, 21, 9, nv2)
    c.set(18, 8, y5)              # graffiti drip/tag motif
    c.set(19, 7, y5)
    c.set(20, 8, pk5)
    c.set(21, 9, o5)
    # Crimped silver bottom rim (x=17..22, y=13)
    c.hline(17, 22, 13, st5)
    c.set(17, 13, st6)
    c.set(22, 13, st4)

    # --- 3. Right: Iced Cafe Latte Clear Plastic Takeout Cup with Dome Lid & Straw (x=24..30, y=1..13) ---
    # Bright coral-pink drinking straw poking at an angle out of dome hole (x=27..29, y=1..3)
    c.set(29, 1, pk5)
    c.set(28, 2, pk5)
    c.set(27, 3, rd4)
    # Clear rounded plastic dome lid & white snap rim (x=24..30, y=3..6)
    c.hline(25, 29, 3, gl6)
    c.set(25, 3, w6)
    c.rect(24, 4, 30, 5, gl5)
    c.vline(25, 4, 5, w6)         # curved dome specular highlight
    c.vline(30, 4, 5, gl4)
    c.hline(24, 30, 6, w6)        # crisp snap-on lid collar rim!
    c.set(30, 6, cw4)

    # Clear tapered plastic cup showing swirled iced espresso & creamy milk + green cafe logo (y=7..13)
    # Upper dark roasted espresso + floating ice cubes layer (x=24..30, y=7..9)
    c.rect(24, 7, 30, 9, wd5)
    c.vline(24, 7, 11, gl6)       # clear plastic left specular wall
    c.vline(30, 7, 11, wd4)
    c.set(25, 7, w6)              # floating ice cube glint 1
    c.set(28, 8, cr6)             # floating ice cube glint 2
    # Lower swirled milk-latte layer (x=24..30, y=10..12) + tapered base (x=25..29, y=13)
    c.rect(25, 10, 29, 12, cd6)
    c.hline(25, 29, 12, cr5)
    c.set(24, 10, gl6)
    c.set(30, 10, cd4)
    # Iconic round emerald-green Shibuya cafe emblem sticker on cup front (x=26..28, y=9..10)
    c.rect(26, 9, 28, 10, gr4)
    c.set(27, 9, w6)
    c.set(26, 9, gr5)
    # Clear cup bottom rim (x=25..29, y=13)
    c.hline(25, 29, 13, cd5)
    c.set(25, 13, gl6)

    c.save("jp-j11-street-flyers-can")


ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j11-karaoke-mic-pad", 2, 1, "C"),
    ("jp-j11-cocktail-shaker-s", 2, 1, "C"),
    ("jp-j11-vinyl-headphones", 2, 1, "C"),
    ("jp-j11-detective-badge-f", 2, 1, "C"),
    ("jp-j11-live-ticket-band", 2, 1, "C"),
    ("jp-j11-mahjong-tiles-set", 2, 1, "C"),
    ("jp-j11-vinyl-umbrella-st", 2, 1, "C"),
    ("jp-j11-night-coffee-cig", 2, 1, "C"),
    ("jp-j11-koban-flashlight", 2, 1, "C"),
    ("jp-j11-street-flyers-can", 2, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 264
    cell_h = 200
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J11 Shibuya, Shinjuku, Livehouse, Koban & Nightlife - Final Batch j11_b10 (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 14 + (116 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 14
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j11-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_karaoke_mic_pad()
    gen_cocktail_shaker_s()
    gen_vinyl_headphones()
    gen_detective_badge_f()
    gen_live_ticket_band()
    gen_mahjong_tiles_set()
    gen_vinyl_umbrella_st()
    gen_night_coffee_cig()
    gen_koban_flashlight()
    gen_street_flyers_can()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
