#!/usr/bin/env python3
"""1-pass 3/4 pixel-art generator for cyberpunk_city / cp02_corp_clinic_netrunner / cp02_b06.

Broadcast Station, Virtual Idol Motion-Capture Studio & Media Equipment (10 pieces).
Locked strictly to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"


def _find_repo_root() -> Path:
    for p in Path(__file__).resolve().parents:
        if (p / "harness/object-gen-v2/palettes/fable-city.json").exists():
            return p
    raise FileNotFoundError("Could not locate fable-city.json from batch path")


REPO_ROOT = _find_repo_root()
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            ramp.append((rgb[0], rgb[1], rgb[2], 255))
        out[name] = ramp
    return out


RAMPS = _load_ramps()
CLEAR = (0, 0, 0, 0)


def P(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    if idx < 0 or idx >= len(arr):
        raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(arr) - 1}")
    return arr[idx]


class Canvas:
    """Strict binary-alpha pixel canvas locked to fable-city ramps."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [CLEAR for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return CLEAR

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
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col_fn: Callable[[int, int, float], tuple[int, int, int, int] | None],
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d = nx * nx + ny * ny
                if d <= 1.0:
                    c = col_fn(x, y, d)
                    if c is not None:
                        self.px(x, y, c)

    def outline_silhouette(self, col: tuple[int, int, int, int]) -> None:
        """Add 4-connected exterior outline where transparent borders opaque."""
        to_set: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.buf[y][x][3] == 0:
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.buf[ny][nx][3] == 255:
                            to_set.append((x, y))
                            break
        for x, y in to_set:
            self.buf[y][x] = col

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.buf for px in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# 1. cp-w02-med-news.png — 64x32 (4x2, Class A)
#    Glossy curved broadcast desk with glowing red-cyan ticker band & dual mics
# ---------------------------------------------------------------------------
def draw_news_desk() -> Image.Image:
    cv = Canvas(64, 32)
    out = P("kuro", 0)

    # Curved U/C-shaped desk geometry:
    # For each x in 3..60, outer front rim y_front(x) curves forward in center,
    # inner anchor cutout y_back(x) curves inward in center.
    def front_y(x: int) -> int:
        nx = (x - 31.5) / 29.0
        return int(round(17.5 - 4.5 * (nx * nx)))

    def back_y(x: int) -> int:
        nx = (x - 31.5) / 29.0
        # Wing tips start at y=4; center cutout indents to y=9 for anchor seat well
        if abs(nx) < 0.56:
            inner = 1.0 - (nx / 0.56) ** 2
            return int(round(4.0 + 5.0 * inner))
        return int(round(4.0 + 3.0 * ((abs(nx) - 0.56) / 0.44) ** 2))

    # Ground shadow & cyan under-glow beneath curved apron
    for x in range(3, 61):
        fy = front_y(x)
        bot = fy + 12
        cv.px(x, min(30, bot + 1), out)
        if 8 <= x <= 55:
            cv.px(x, min(30, bot), P("teal", 2) if x % 2 == 0 else P("glass", 2))

    # Front curved facade / apron (height 12px below front_y(x))
    for x in range(3, 61):
        fy = front_y(x)
        nx = (x - 31.5) / 29.0
        # Directional shading: top-left brighter, right side deeper
        lit = nx < -0.15
        mid = -0.15 <= nx <= 0.35
        hull_hi = P("kuro", 3) if lit else (P("kuro", 2) if mid else P("kuro", 1))
        hull_lo = P("kuro", 2) if lit else P("kuro", 1)
        trim_col = P("steel", 6) if lit else (P("steel", 5) if mid else P("steel", 3))

        # Chrome upper lip & lower trim
        cv.px(x, fy + 1, trim_col)
        cv.px(x, fy + 2, P("steel", 3) if lit else P("steel", 2))
        cv.vline(x, fy + 3, fy + 11, hull_lo)
        cv.px(x, fy + 12, out)

        # Glowing red-cyan ticker band across curved front (fy+4 .. fy+8)
        cv.px(x, fy + 3, out)
        cv.px(x, fy + 9, out)
        for dy in range(4, 9):
            cv.px(x, fy + dy, P("navy", 0))

        # Scrolling LED ticker segments: left/center-left red-orange breaking badge, right cyan data stream
        if 6 <= x <= 57:
            if 8 <= x <= 23:
                # "LIVE / BREAKING" glowing red-amber banner block
                cv.px(x, fy + 4, P("red", 2))
                cv.px(x, fy + 8, P("red", 2))
                on = ((x + 1) % 3 != 0)
                cv.px(x, fy + 5, P("red", 4) if on else P("red", 2))
                cv.px(x, fy + 6, P("ee" if False else "orange", 5) if (on and x % 2 == 0) else P("red", 3))
                cv.px(x, fy + 7, P("red", 4) if (x % 4 != 0) else P("red", 1))
            elif x in (24, 25):
                cv.vline(x, fy + 5, fy + 7, P("yellow", 4))
            else:
                # Cyan holographic ticker text glyphs & waveform dots
                cv.px(x, fy + 4, P("glass", 2))
                cv.px(x, fy + 8, P("teal", 2))
                glyph_top = (x * 7) % 5 != 0
                glyph_bot = (x * 11 + 2) % 4 != 0
                if glyph_top:
                    cv.px(x, fy + 5, P("glass", 6) if x < 42 else P("glass", 5))
                if (x % 3) != 1:
                    cv.px(x, fy + 6, P("teal", 4))
                if glyph_bot:
                    cv.px(x, fy + 7, P("glass", 5) if x < 45 else P("teal", 3))

        # Lower kickplate ribs + cyan accent LEDs
        cv.px(x, fy + 10, hull_hi)
        if 9 <= x <= 54 and x % 4 in (0, 1):
            cv.px(x, fy + 11, P("teal", 4) if lit or mid else P("teal", 3))

    # Side vertical outline edges
    cv.vline(2, back_y(3), front_y(3) + 12, out)
    cv.vline(61, back_y(60), front_y(60) + 12, out)

    # Glossy curved top surface (top face!)
    for x in range(3, 61):
        by = back_y(x)
        fy = front_y(x)
        nx = (x - 31.5) / 29.0
        cv.px(x, by - 1, out)
        for y in range(by, fy + 1):
            # Glossy dark obsidian-navy top with diagonal specular reflection from top-left
            diag = (x - 10) + (y - 6) * 2
            if y == by:
                col = P("steel", 5) if nx < 0.2 else P("steel", 4)
            elif y == fy:
                col = out
            elif 10 <= diag <= 16:
                col = P("kawara", 5)
            elif 17 <= diag <= 23:
                col = P("kawara", 4)
            elif nx < -0.2:
                col = P("kawara", 3)
            elif nx < 0.35:
                col = P("kawara", 2)
            else:
                col = P("kuro", 2)
            cv.px(x, y, col)

    # Inlaid glowing cyan anchor script touchscreen glass panels on tabletop
    cv.box(13, 9, 23, 14, P("glass", 2), P("glass", 4))
    cv.hline(15, 21, 11, P("glass", 6))
    cv.hline(15, 19, 12, P("teal", 4))

    cv.box(40, 9, 50, 14, P("glass", 2), P("glass", 4))
    cv.hline(42, 48, 11, P("glass", 5))
    cv.hline(42, 46, 12, P("pink", 4))

    # Center inlaid holographic projector emitter slot + floating translucent-look holo news crest
    cv.rect(26, 11, 37, 15, P("navy", 1))
    cv.hline(27, 36, 12, P("glass", 5))
    cv.hline(28, 35, 13, P("glass", 6))
    cv.hline(27, 36, 14, P("pink", 4))
    # Floating holo globe / headline bars rising at y=5..10 above center slot
    cv.hline(28, 35, 6, P("glass", 5))
    cv.hline(27, 36, 7, P("glass", 6))
    cv.px(29, 7, P("pink", 5))
    cv.px(30, 7, P("red", 4))
    cv.hline(29, 34, 9, P("teal", 4))

    # Dual gooseneck broadcast microphones on weighted desk bases (left x=20, right x=43)
    for mx, tip_dx in ((11, 2), (52, -2)):
        # Weighted shock base
        cv.rect(mx - 1, 11, mx + 1, 13, P("kuro", 1))
        cv.px(mx, 11, P("steel", 5))
        # Gooseneck stem rising up & curving inward
        cv.px(mx, 9, P("steel", 4))
        cv.px(mx, 10, P("steel", 3))
        cv.px(mx + (1 if tip_dx > 0 else -1), 8, P("steel", 5))
        # Foam windscreen capsule + red tally ring
        tx = mx + tip_dx
        cv.rect(tx, 6, tx + (1 if tip_dx > 0 else -1), 7, P("kuro", 2))
        cv.px(tx, 6, P("steel", 5))
        cv.px(tx, 8, P("red", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 2. cp-w02-med-cam.png — 32x32 (2x2, Class A)
#    Heavy wheeled cinema broadcast camera dolly with tally light & monitor
# ---------------------------------------------------------------------------
def draw_broadcast_cam() -> Image.Image:
    cv = Canvas(32, 32)
    out = P("kuro", 0)

    # 3-legged wheeled spider dolly base (y=22..30)
    # Center spider hub at (15, 24)
    cv.line(15, 24, 5, 28, P("steel", 3))
    cv.line(15, 25, 5, 29, P("steel", 1))
    cv.line(15, 23, 6, 27, P("steel", 5))

    cv.line(16, 24, 26, 28, P("steel", 2))
    cv.line(16, 25, 26, 29, P("steel", 1))
    cv.line(16, 23, 25, 27, P("steel", 4))

    cv.line(15, 23, 19, 20, P("steel", 4))
    cv.line(16, 23, 20, 20, P("steel", 2))

    # Caster wheels with orange wheel-lock levers
    for wx, wy in ((4, 28), (26, 28), (20, 20)):
        cv.rect(wx, wy, wx + 2, wy + 2, out)
        cv.px(wx + 1, wy + 1, P("kuro", 3))
        cv.px(wx + 1, wy, P("orange", 4))

    # Central hydraulic pneumatic pedestal column (x=13..18, y=15..25)
    cv.box(12, 22, 19, 26, P("kuro", 2), out)
    cv.hline(13, 18, 23, P("steel", 4))
    cv.box(13, 15, 18, 22, P("kuro", 2), out)
    cv.vline(14, 16, 21, P("steel", 5))
    cv.vline(15, 16, 21, P("steel", 3))
    # Steering ring / fluid head collar
    cv.hline(11, 20, 18, P("steel", 4))
    cv.hline(11, 20, 19, out)

    # Pan-bar operator handles extending back-right
    cv.line(18, 14, 28, 18, out)
    cv.line(18, 13, 28, 17, P("steel", 4))
    cv.rect(27, 17, 29, 19, P("red", 3))

    # Main broadcast camera body (3/4 view, angled slightly front-left)
    # Visible top plane: x=9..23, y=4..8
    cv.box(8, 4, 24, 15, P("kuro", 2), out)
    cv.rect(9, 5, 23, 8, P("steel", 4))
    cv.hline(9, 22, 5, P("steel", 6))
    cv.hline(9, 23, 8, P("steel", 2))

    # Front/side elevation of camera chassis (y=9..14)
    cv.rect(9, 9, 18, 14, P("kuro", 2))
    cv.rect(19, 9, 23, 14, P("kuro", 1))  # Rear V-mount battery block
    cv.px(21, 10, P("green", 4))
    cv.px(21, 11, P("green", 5))
    cv.hline(11, 16, 11, P("teal", 4))  # Cyber-corp accent stripe
    cv.px(12, 13, P("yellow", 4))
    cv.px(14, 13, P("red", 4))

    # Top carry handle arch (x=12..20, y=2..4) + bright RED ON-AIR tally beacon
    cv.hline(12, 20, 2, P("steel", 5))
    cv.hline(12, 20, 1, out)
    cv.vline(12, 2, 4, P("steel", 4))
    cv.vline(20, 2, 4, P("steel", 3))
    # Glowing red tally light at front of handle (x=10..12, y=2..4)
    cv.rect(10, 2, 12, 4, P("red", 4))
    cv.px(11, 3, P("pink", 5))
    cv.px(10, 2, P("orange", 5))

    # Wide cinema matte-box & multi-coated glass lens barrel on front-left (x=2..10, y=6..15)
    cv.box(2, 6, 10, 15, P("kuro", 1), out)
    # Flared matte-box top hood plane
    cv.hline(3, 9, 7, P("steel", 4))
    cv.hline(3, 8, 8, P("kuro", 3))
    # Circular cyan/blue optical cinema lens inside matte box
    cv.rect(4, 9, 8, 13, P("glass", 1))
    cv.rect(5, 10, 7, 12, P("glass", 3))
    cv.px(5, 10, P("glass", 6))
    cv.px(6, 10, P("glass", 5))
    cv.px(7, 12, P("blue", 4))

    # Articulated operator field monitor on right side (x=21..29, y=6..13)
    cv.box(21, 6, 29, 13, P("navy", 1), out)
    cv.hline(22, 28, 7, P("steel", 5))  # Monitor top sunhood bevel
    cv.rect(22, 8, 28, 12, P("glass", 2))
    cv.hline(23, 27, 9, P("glass", 5))
    cv.px(24, 10, P("pink", 4))
    cv.px(25, 10, P("pink", 5))
    cv.hline(23, 27, 11, P("teal", 4))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 3. cp-w02-med-mix.png — 64x32 (4x2, Class A)
#    Wide illuminated broadcast mixing board with glowing faders & monitors
# ---------------------------------------------------------------------------
def draw_mixing_board() -> Image.Image:
    cv = Canvas(64, 32)
    out = P("kuro", 0)

    # Floor shadow & under-console neon cyan LED glow
    cv.rect(3, 29, 60, 30, out)
    for x in range(6, 58):
        if x % 2 == 0:
            cv.px(x, 29, P("teal", 3))

    # Lower console steel pedestal & rack bay (y=23..28)
    cv.box(3, 23, 60, 28, P("kuro", 1), out)
    cv.rect(5, 24, 20, 27, P("kuro", 2))
    cv.rect(43, 24, 58, 27, P("kuro", 2))
    for vx in range(7, 19, 2):
        cv.vline(vx, 25, 26, out)
    for vx in range(45, 57, 2):
        cv.vline(vx, 25, 26, out)
    # Center status strip & headphone jack coil
    cv.hline(24, 39, 25, P("teal", 4))
    cv.hline(24, 39, 26, P("glass", 2))
    cv.px(10, 25, P("yellow", 4))
    cv.line(10, 26, 12, 29, P("kuro", 3))

    # Padded front leather wrist-bolster armrest (y=21..23)
    cv.box(2, 21, 61, 23, P("kuro", 2), out)
    cv.hline(3, 60, 21, P("kawara", 4))
    cv.hline(3, 60, 22, P("kuro", 2))

    # Broad sloped mixing console TOP SURFACE (y=11..20, x=2..61)
    cv.box(2, 11, 61, 21, P("kuro", 2), out)
    cv.rect(3, 12, 60, 20, P("kawara", 2))
    # Aluminum cheek blocks on left & right ends
    cv.rect(3, 12, 4, 20, P("steel", 5))
    cv.rect(59, 12, 60, 20, P("steel", 3))

    # Section A (x=6..28): 12-channel illuminated motorized audio faders + rotary EQ pots
    fader_pos = [15, 17, 16, 14, 18, 15, 16, 19, 15, 17, 14, 16]
    fader_cols = [
        P("white", 5), P("white", 5), P("glass", 5), P("glass", 5),
        P("yellow", 4), P("yellow", 4), P("white", 5), P("white", 5),
        P("pink", 4), P("pink", 4), P("red", 4), P("red", 5),
    ]
    for idx, fx in enumerate(range(6, 29, 2)):
        # Top EQ rotary dot
        cv.px(fx, 12, P("teal", 4) if idx % 2 == 0 else P("yellow", 4))
        cv.px(fx, 13, P("glass", 5) if idx % 3 == 0 else P("steel", 4))
        # Dark vertical fader slot
        cv.vline(fx, 14, 19, out)
        # Motorized glowing fader cap
        cv.px(fx, fader_pos[idx], fader_cols[idx])

    # Divider rib
    cv.vline(29, 12, 20, P("steel", 4))

    # Section B (x=31..45): Broadcast video switcher PGM/PVW illuminated key matrix + T-Bar
    for bx in range(31, 41):
        # Program bus (glowing red/amber)
        cv.px(bx, 13, P("red", 4) if bx % 2 == 1 else P("red", 5))
        # Preview bus (glowing green/cyan)
        cv.px(bx, 15, P("green", 4) if bx % 3 != 0 else P("yellow", 4))
        # Key/AUX bus (cyan/magenta)
        cv.px(bx, 17, P("glass", 5) if bx < 37 else P("pink", 4))
        cv.px(bx, 19, P("kawara", 4) if bx % 2 == 0 else P("steel", 5))

    # Heavy chrome T-bar transition fader (x=42..45, y=13..19)
    cv.rect(42, 13, 45, 19, P("kuro", 1))
    cv.vline(43, 14, 19, P("steel", 4))
    cv.vline(44, 14, 19, P("steel", 3))
    cv.hline(42, 45, 15, P("steel", 6))
    cv.px(42, 15, P("orange", 4))

    # Divider rib
    cv.vline(46, 12, 20, P("steel", 4))

    # Section C (x=48..58): Jog/shuttle wheel + Master VU & Talkback gooseneck mic
    # Illuminated cyan jog wheel (x=48..53, y=14..19)
    cv.rect(48, 15, 53, 19, P("glass", 4))
    cv.rect(49, 16, 52, 18, P("steel", 5))
    cv.px(50, 17, P("kuro", 2))
    # Master stereo bar-graph + talkback mic
    cv.vline(55, 13, 19, P("green", 4))
    cv.px(55, 13, P("red", 4))
    cv.px(55, 14, P("yellow", 4))
    cv.vline(56, 13, 19, P("green", 4))
    cv.px(56, 13, P("yellow", 4))
    # Tiny talkback gooseneck
    cv.px(58, 18, P("kuro", 1))
    cv.vline(58, 14, 17, P("steel", 5))
    cv.px(57, 13, P("red", 4))

    # Elevated Rear Meter-Bridge & Triple Broadcast Preview Monitors (y=2..11, x=4..59)
    cv.box(4, 2, 59, 11, P("kuro", 1), out)
    # Visible 3/4 top bevel of monitor bridge hood (y=2..4)
    cv.hline(5, 58, 3, P("steel", 5))
    cv.hline(5, 58, 4, P("steel", 3))

    # Monitor 1 (Left x=6..21, y=5..10): Live Virtual Idol PGM feed + red ON-AIR tally bar
    cv.rect(6, 5, 21, 10, P("navy", 1))
    cv.hline(11, 16, 5, P("red", 4))  # Tally
    cv.rect(8, 6, 19, 9, P("glass", 2))
    cv.rect(12, 6, 15, 9, P("pink", 4))
    cv.px(13, 7, P("white", 6))
    cv.hline(8, 19, 9, P("teal", 4))

    # Monitor 2 (Center x=24..39, y=5..10): 4-way Multiview Camera Grid
    cv.rect(24, 5, 39, 10, P("kuro", 1))
    cv.rect(25, 6, 31, 7, P("glass", 4))
    cv.rect(32, 6, 38, 7, P("teal", 3))
    cv.rect(25, 8, 31, 9, P("green", 4))
    cv.rect(32, 8, 38, 9, P("pink", 3))
    cv.hline(29, 34, 5, P("green", 4))  # PVW tally

    # Monitor 3 (Right x=42..57, y=5..10): RGB Parade Waveform & Audio Spectrum
    cv.rect(42, 5, 57, 10, P("navy", 0))
    for wx in range(43, 57):
        wh = 6 + ((wx * 3) % 4)
        col = P("teal", 5) if wx < 48 else (P("green", 4) if wx < 53 else P("yellow", 4))
        cv.vline(wx, wh, 9, col)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 4. cp-w02-med-stage.png — 64x48 (4x3, Class A)
#    Circular glowing neon performance riser lined with optical mocap cameras
# ---------------------------------------------------------------------------
def draw_mocap_stage() -> Image.Image:
    cv = Canvas(64, 48)
    out = P("kuro", 0)
    cx, cy = 31.5, 21.0
    rx, ry = 26.5, 14.5
    riser_h = 8

    # Step 1: Front cylindrical riser skirt wall (extruded downward by riser_h)
    for x in range(4, 60):
        nx = (x - cx) / rx
        if abs(nx) <= 1.0:
            y_rim = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            lit = nx < -0.15
            mid = -0.15 <= nx <= 0.3
            wall_col = P("kuro", 3) if lit else (P("kuro", 2) if mid else P("kuro", 1))
            cv.vline(x, y_rim, y_rim + riser_h, wall_col)
            cv.px(x, y_rim + riser_h, out)
            cv.px(x, y_rim + riser_h + 1, P("pink", 2) if x % 2 == 0 else out)
            # Chrome top & bottom riser bands
            cv.px(x, y_rim + 1, P("steel", 5) if lit else P("steel", 3))
            # Neon EQ rhythm bars wrapping around riser drum
            if (x % 3) != 0:
                eq_col = P("glass", 5) if (x // 3) % 2 == 0 else P("pink", 4)
                cv.vline(x, y_rim + 3, y_rim + 6, eq_col)
                cv.px(x, y_rim + 4, P("white", 6) if (x // 3) % 2 == 0 else P("pink", 5))
            else:
                cv.vline(x, y_rim + 3, y_rim + 6, P("navy", 0))
    cv.vline(4, int(cy), int(cy) + riser_h, out)
    cv.vline(59, int(cy), int(cy) + riser_h, out)

    # Step 2: Top elliptical performance stage deck (3/4 circular platform)
    def stage_deck_col(x: int, y: int, d: float) -> tuple[int, int, int, int]:
        if d >= 0.93:
            return out
        if d >= 0.84:
            # Outer brushed steel & neon cyan bezel ring
            return P("glass", 5) if (x + y) % 2 == 0 else P("teal", 4)
        if d >= 0.76:
            return P("steel", 4) if (x - cx) < 4 else P("steel", 2)
        if 0.42 <= d <= 0.49:
            # Inner magenta idol choreography ring
            return P("pink", 4) if (x + y) % 3 != 0 else P("pink", 5)
        if d <= 0.10:
            # Center virtual idol hologram emitter core
            return P("white", 6) if d <= 0.03 else P("glass", 6)
        # Optical mocap calibration grid lines across dark carbon-glass stage
        if abs(x - int(cx)) == 0 or abs(y - int(cy)) == 0:
            return P("teal", 3)
        if (x % 6 == 0) or (y % 4 == 0):
            return P("navy", 2)
        # Subtle top-left specular sheen across stage deck
        if (x - cx) + (y - cy) * 1.4 < -10:
            return P("kawara", 2)
        return P("navy", 1) if (x + y) % 2 == 0 else P("kuro", 1)

    cv.ellipse_fill(cx, cy, rx, ry, stage_deck_col)

    # Step 3: Front step-up access stairs at bottom-center (x=25..38, y=35..45)
    cv.box(25, 35, 38, 45, P("kuro", 2), out)
    for sy, tread_col, led_col in (
        (36, P("steel", 4), P("glass", 5)),
        (39, P("steel", 4), P("pink", 4)),
        (42, P("steel", 3), P("yellow", 4)),
    ):
        cv.hline(26, 37, sy, tread_col)
        cv.hline(27, 36, sy + 1, led_col)
        cv.hline(26, 37, sy + 2, P("kuro", 1))

    # Step 4: 6 Perimeter Optical Motion-Capture IR/Cyan Camera Stanchion Pods
    def draw_mocap_pod(px: int, py: int, facing_right: bool, front_pod: bool = False) -> None:
        # Floor tripod plate & vertical stanchion post
        post_h = 6 if front_pod else 8
        cv.rect(px - 2, py, px + 2, py + 1, out)
        cv.hline(px - 1, px + 1, py, P("steel", 3))
        cv.vline(px, py - post_h, py, P("steel", 4))
        cv.vline(px - 1, py - post_h, py, out)
        cv.vline(px + 1, py - post_h, py, out)
        # Camera head housing at top of post
        hy = py - post_h - 3
        cv.box(px - 2, hy, px + 2, hy + 3, P("kuro", 2), out)
        cv.hline(px - 1, px + 1, hy, P("steel", 5))  # Top face of camera pod
        # Luminous optical tracking ring-LED lens aimed toward stage center
        lx = px + (1 if facing_right else -1)
        cv.px(lx, hy + 1, P("glass", 6))
        cv.px(px, hy + 1, P("pink", 5))
        cv.px(lx, hy + 2, P("teal", 4))

    # Back arc & mid-flank optical mocap cameras framing the circular stage
    draw_mocap_pod(12, 12, True)
    draw_mocap_pod(23, 8, True)
    draw_mocap_pod(40, 8, False)
    draw_mocap_pod(51, 12, False)
    draw_mocap_pod(5, 25, True, front_pod=True)
    draw_mocap_pod(58, 25, False, front_pod=True)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 5. cp-w02-med-light.png — 32x48 (2x3, Class A)
#    Tall studio lighting rig with luminous white softbox diffuser & sandbag base
# ---------------------------------------------------------------------------
def draw_studio_light() -> Image.Image:
    cv = Canvas(32, 48)
    out = P("kuro", 0)

    # Wide C-stand tripod base legs (y=36..46)
    # Hub at (15, 37)
    cv.line(15, 37, 5, 44, P("steel", 4))
    cv.line(15, 38, 5, 45, out)
    cv.line(15, 36, 6, 43, out)

    cv.line(16, 37, 26, 44, P("steel", 3))
    cv.line(16, 38, 26, 45, out)
    cv.line(16, 36, 25, 43, out)

    cv.line(15, 37, 20, 34, P("steel", 4))
    cv.line(15, 36, 20, 33, out)

    # Rubber feet tips
    for fx, fy in ((4, 44), (26, 44), (20, 33)):
        cv.rect(fx, fy, fx + 1, fy + 1, out)

    # Heavy yellow/amber studio saddlebag SANDBAG draped over front-left leg (x=7..14, y=39..45)
    cv.box(7, 39, 14, 45, P("yellow", 3), out)
    cv.hline(8, 13, 40, P("yellow", 5))  # Top lit saddle bulge
    cv.hline(8, 13, 41, P("yellow", 4))
    cv.vline(10, 40, 44, P("straw", 2))   # Center saddle seam
    cv.hline(9, 12, 38, P("kuro", 2))     # Carry strap handle

    # Coiled power cord & LED ballast brick attached to lower mast
    cv.box(17, 29, 21, 35, P("kuro", 2), out)
    cv.px(19, 30, P("green", 5))
    cv.px(19, 32, P("teal", 4))
    cv.line(18, 35, 22, 42, P("kuro", 1))

    # Telescoping vertical chrome/black stand column (x=14..17, y=20..39)
    cv.vline(14, 20, 38, out)
    cv.vline(15, 20, 38, P("steel", 5))
    cv.vline(16, 20, 38, P("kuro", 2))
    cv.vline(17, 20, 38, out)
    # Amber knurled height-lock collars
    for cy in (24, 31, 37):
        cv.hline(14, 17, cy, P("yellow", 4))

    # Secondary side boom arm holding a glowing neon magenta/cyan RING-LIGHT (x=20..29, y=12..23)
    cv.hline(17, 23, 22, P("steel", 4))
    cv.hline(17, 23, 23, out)
    # Ring light outer housing & luminous ring (center 25, 17)
    for y in range(12, 23):
        for x in range(20, 30):
            d = math.hypot(x - 24.5, y - 17.0)
            if 4.2 <= d <= 5.2:
                cv.px(x, y, out)
            elif 2.3 <= d < 4.2:
                cv.px(x, y, P("pink", 5) if (x + y) % 2 == 0 else P("glass", 6))
            elif 1.5 <= d < 2.3:
                cv.px(x, y, out)
            # Inner hole stays transparent so background shows through!

    # Primary Large Studio Softbox Diffuser Head (x=3..21, y=2..21) in 3/4 view
    # Dark rear flared fabric shroud + clearly visible 3/4 top hood (y=2..7)
    cv.poly_top = None
    cv.box(5, 2, 19, 7, P("kuro", 2), out)
    cv.hline(6, 18, 3, P("steel", 4))
    cv.hline(6, 18, 4, P("kuro", 3))
    # Flared left shroud side plane (x=3..5, y=5..19) showing 3/4 box depth
    cv.box(3, 5, 6, 20, P("kuro", 1), out)
    cv.vline(4, 6, 19, P("kuro", 2))

    # Luminous white rectangular front softbox diffuser face (x=6..21, y=6..21)
    cv.box(6, 6, 21, 21, P("coolwhite", 4), out)
    # Silver reflective rim bezel
    cv.rect(7, 7, 20, 20, P("coolwhite", 5))
    # Radiant hot-core white center + subtle eggcrate grid lines
    cv.rect(8, 8, 19, 19, P("white", 5))
    cv.rect(9, 9, 18, 17, P("white", 6))
    # Subtle eggcrate baffle grid lines so diffuser reads crisp & structured, not flat pillow
    for gx in (11, 15):
        cv.vline(gx, 7, 20, P("coolwhite", 3))
    for gy in (11, 16):
        cv.hline(7, 20, gy, P("coolwhite", 3))
    # Re-brighten central bulb hotspot intersection
    cv.rect(12, 12, 14, 15, P("white", 6))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 6. cp-w02-med-mic.png — 48x32 (3x2, Class A)
#    Sound-treated podcast/VO desk with suspended condenser mics, pop filters, headphones
# ---------------------------------------------------------------------------
def draw_podcast_booth_desk() -> Image.Image:
    cv = Canvas(48, 32)
    out = P("kuro", 0)

    # Floor shadow & side acoustic desk legs (y=21..29)
    cv.rect(4, 29, 43, 30, out)
    # Left & right heavy sound-damped steel legs
    cv.box(4, 20, 9, 29, P("kuro", 1), out)
    cv.vline(5, 21, 28, P("steel", 4))
    cv.box(38, 20, 43, 29, P("kuro", 1), out)
    cv.vline(39, 21, 28, P("steel", 3))

    # Recessed front modesty acoustic panel + under-desk neon magenta/cyan ON-AIR strip
    cv.box(9, 21, 38, 27, P("kuro", 2), out)
    cv.hline(10, 37, 22, P("teal", 4))
    for px in range(11, 37, 2):
        cv.px(px, 24, P("kuro", 1))
        cv.px(px, 25, out)
    cv.hline(19, 28, 24, P("red", 4))  # Center "ON AIR" tally strip under desk

    # Wrap-around Tabletop Acoustic Foam Isolation Baffle (back & side wings, y=3..13, x=4..43)
    cv.box(4, 3, 43, 12, P("kuro", 2), out)
    # Visible top rim of acoustic baffle (y=3..4) with brushed aluminum & cyan accent
    cv.hline(5, 42, 4, P("steel", 5))
    cv.hline(7, 40, 3, out)
    # Acoustic pyramid foam texture across inner baffle wall (y=5..11)
    for fy in range(5, 11):
        for fx in range(6, 42):
            cell = ((fx // 2) + (fy // 2)) % 2
            if cell == 0:
                cv.px(fx, fy, P("asphalt", 3) if fx % 2 == 0 else P("kuro", 2))
            else:
                cv.px(fx, fy, P("kuro", 1) if fy % 2 == 0 else P("asphalt", 2))
    # Side wings angled forward (x=4..7 and x=40..43, y=5..16)
    cv.box(3, 6, 7, 17, P("kuro", 2), out)
    cv.vline(4, 7, 16, P("steel", 4))
    cv.box(40, 6, 44, 17, P("kuro", 1), out)
    cv.vline(41, 7, 16, P("steel", 3))

    # Broad Studio Tabletop Surface (3/4 top face: x=4..43, y=11..20)
    cv.box(4, 11, 43, 21, P("darkwood", 3), out)
    cv.rect(5, 12, 42, 19, P("darkwood", 4))
    cv.hline(5, 42, 12, P("darkwood", 5))
    cv.hline(5, 42, 20, P("darkwood", 2))

    # Center dark neoprene sound-damping desk mat (x=10..37, y=13..19)
    cv.box(10, 13, 37, 19, P("navy", 1), P("kuro", 1))
    cv.hline(11, 36, 13, P("teal", 3))

    # Center USB/XLR Audio Interface Box (x=20..27, y=13..17)
    cv.box(20, 13, 27, 17, P("kuro", 2), out)
    cv.hline(21, 26, 14, P("steel", 5))
    cv.px(22, 15, P("green", 5))
    cv.px(23, 15, P("yellow", 4))
    cv.px(25, 15, P("red", 4))
    cv.hline(21, 26, 16, P("glass", 5))

    # Two Suspended Scissor-Boom Condenser Microphones + Circular Pop Filters
    # Left boom arm (base x=7,y=11 -> apex x=11,y=5 -> mic x=15,y=10..15)
    cv.line(7, 11, 11, 5, P("steel", 5))
    cv.line(8, 11, 12, 5, out)
    cv.line(11, 5, 15, 9, P("steel", 4))
    cv.px(11, 5, P("yellow", 4))  # Pivot knob
    # Left condenser mic body + shockmount + pop filter disc
    cv.rect(14, 9, 16, 13, P("steel", 5))
    cv.px(15, 10, P("red", 5))  # Live tally ring
    # Pop filter disc in front of capsule (x=14..17, y=13..16)
    cv.box(13, 13, 17, 16, P("kuro", 2), out)
    cv.px(14, 14, P("asphalt", 3))
    cv.px(15, 14, P("asphalt", 4))

    # Right boom arm (base x=40,y=11 -> apex x=36,y=5 -> mic x=32,y=10..15)
    cv.line(40, 11, 36, 5, P("steel", 4))
    cv.line(39, 11, 35, 5, out)
    cv.line(36, 5, 32, 9, P("steel", 5))
    cv.px(36, 5, P("yellow", 4))
    # Right condenser mic + pop filter
    cv.rect(31, 9, 33, 13, P("steel", 5))
    cv.px(32, 10, P("red", 5))
    cv.box(30, 13, 34, 16, P("kuro", 2), out)
    cv.px(31, 14, P("asphalt", 4))
    cv.px(32, 14, P("asphalt", 3))

    # Studio Monitor Headphones resting on right side of desk (x=34..40, y=15..19)
    cv.hline(35, 39, 15, P("steel", 5))
    cv.px(34, 16, P("steel", 4))
    cv.px(40, 16, P("steel", 3))
    # Left & right cushioned earcups with neon cyan ring accent
    cv.rect(34, 17, 36, 19, out)
    cv.px(35, 18, P("glass", 5))
    cv.rect(38, 17, 40, 19, out)
    cv.px(39, 18, P("glass", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 7. cp-w02-med-green.png — 64x48 (4x3, Class A)
#    Curved seamless bright-green chroma-key cyclorama frame on rolling casters
# ---------------------------------------------------------------------------
def draw_chroma_green_screen() -> Image.Image:
    cv = Canvas(64, 48)
    out = P("kuro", 0)

    # Outer rolling steel truss frame & forward outrigger legs on casters
    # Left & right forward base outriggers (y=33..45)
    for side_x, inward in ((4, 1), (57, -1)):
        # Outrigger horizontal sled leg extending forward in 3/4 perspective
        cv.box(side_x, 33, side_x + 2, 44, P("steel", 3), out)
        cv.vline(side_x + 1, 34, 43, P("steel", 5))
        # Diagonal brace strut up to vertical upright
        if inward > 0:
            cv.line(6, 33, 8, 25, P("steel", 4))
        else:
            cv.line(57, 33, 55, 25, P("steel", 3))
        # Front & rear locking studio caster wheels
        for wy in (34, 43):
            cv.rect(side_x, wy, side_x + 2, wy + 2, out)
            cv.px(side_x + 1, wy + 1, P("kuro", 3))
            cv.px(side_x + 1, wy, P("yellow", 4))

    # Upper tubular steel truss arch & overhead LED chroma wash bar (y=2..8, x=5..58)
    cv.box(5, 3, 58, 7, P("kuro", 2), out)
    cv.hline(6, 57, 4, P("steel", 6))  # Visible top plane of top crossbar
    cv.hline(6, 57, 5, P("steel", 4))
    # Truss diagonal lattice ticks & clamp brackets
    for tx in range(8, 56, 6):
        cv.px(tx, 5, P("kuro", 1))
        cv.px(tx + 1, 6, P("steel", 5))
    # Overhead LED wash fixture pods mounted at top
    for lx in (16, 30, 44):
        cv.box(lx, 2, lx + 4, 5, P("kuro", 2), out)
        cv.hline(lx + 1, lx + 3, 4, P("green", 5))

    # Left & right vertical tubular steel truss uprights (x=5..8 and x=55..58, y=6..35)
    cv.box(5, 6, 8, 35, P("steel", 3), out)
    cv.vline(6, 7, 34, P("steel", 5))
    cv.box(55, 6, 58, 35, P("steel", 2), out)
    cv.vline(56, 7, 34, P("steel", 4))

    # Curved Seamless Bright-Green Chroma-Key Cyclorama Fabric + Floor Cove Sweep
    # Side curve wings show 3/4 depth along x=9..12 and x=51..54, curving forward at bottom!
    # Vertical backdrop: x=9..54, y=8..27
    # Curved cove bend: y=28..32
    # Forward floor sweep apron: x=7..56, y=33..43
    cv.box(8, 7, 55, 33, P("foliage", 4), out)
    cv.box(7, 32, 56, 43, P("foliage", 5), out)

    # Smooth 3/4 directional lighting + curved cyclorama cove gradient (NO pillow shading!)
    for y in range(8, 43):
        x_left = 9 if y < 32 else 8
        x_right = 54 if y < 32 else 55
        for x in range(x_left, x_right + 1):
            # Top-left directional illumination + smooth cove transition around y=27..32
            if y < 17:
                col = P("foliage", 6) if x < 36 else P("foliage", 5)
            elif y < 26:
                col = P("foliage", 5) if x < 32 else P("green", 4)
            elif y <= 31:
                # Curved cove transition shadow-to-floor bend (concave radius)
                col = P("foliage", 4) if y in (28, 29) else P("green", 4)
            elif y <= 37:
                # Flat upward-facing floor sweep catching overhead studio light!
                col = P("foliage", 6) if x < 40 else P("green", 5)
            else:
                col = P("foliage", 5) if x < 38 else P("green", 4)

            # Curved side wing shading on left & right edges for 3/4 concavity
            if x <= x_left + 2:
                col = P("foliage", 4)
            elif x >= x_right - 2:
                col = P("foliage", 3)
            cv.px(x, y, col)

    # Tension bungee cord ties along left & right frame gaps
    for by in range(10, 32, 4):
        cv.px(8, by, P("kuro", 1))
        cv.px(9, by, P("steel", 5))
        cv.px(55, by, P("kuro", 1))
        cv.px(54, by, P("steel", 4))

    # Front weighted aluminum floor-sweep threshold bar (y=42..43, x=7..56)
    cv.hline(8, 55, 42, P("steel", 5))
    cv.hline(7, 56, 43, out)
    # Corner hazard tape tabs on floor bar
    cv.hline(9, 12, 42, P("yellow", 4))
    cv.hline(51, 54, 42, P("yellow", 4))

    # High-contrast VFX Optical Motion-Tracking '+' Cross Markers across backdrop & floor sweep
    def track_cross(mx: int, my: int, bright: bool = True) -> None:
        c = P("orange", 5) if bright else P("white", 6)
        cv.hline(mx - 1, mx + 1, my, c)
        cv.vline(mx, my - 1, my + 1, c)
        cv.px(mx, my, P("kuro", 1))

    for my in (12, 21):
        for mx in (16, 26, 37, 47):
            track_cross(mx, my, bright=(mx + my) % 2 == 0)
    # Floor sweep perspective tracking crosses
    for mx in (15, 26, 37, 48):
        track_cross(mx, 37, bright=True)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 8. cp-w02-med-rack.png — 32x48 (2x3, Class A)
#    Tall broadcast rack packed with glowing timecode decks & patch bays
# ---------------------------------------------------------------------------
def draw_broadcast_rack() -> Image.Image:
    cv = Canvas(32, 48)
    out = P("kuro", 0)

    # Heavy rack plinth base & casters/leveling feet (y=42..46)
    cv.rect(4, 45, 27, 46, out)
    cv.box(4, 41, 27, 45, P("kuro", 1), out)
    cv.hline(5, 26, 42, P("steel", 4))
    cv.rect(6, 44, 8, 46, P("kuro", 2))
    cv.rect(23, 44, 25, 46, P("kuro", 2))

    # Main 19-inch Broadcast Server Cabinet Body (x=4..27, y=3..42)
    cv.box(4, 3, 27, 42, P("kuro", 2), out)

    # Distinct 3/4 TOP FACE of rack cabinet (y=3..9, x=4..27)
    cv.rect(5, 4, 26, 9, P("steel", 3))
    cv.hline(5, 26, 4, P("steel", 5))
    cv.vline(5, 4, 9, P("steel", 5))
    cv.hline(5, 26, 9, out)
    # Twin recessed top exhaust fan grilles
    cv.box(8, 5, 13, 8, P("kuro", 1), P("steel", 2))
    cv.px(10, 6, P("steel", 4))
    cv.px(11, 7, P("steel", 4))
    cv.box(16, 5, 21, 8, P("kuro", 1), P("steel", 2))
    cv.px(18, 6, P("steel", 4))
    cv.px(19, 7, P("steel", 4))
    # Top-right glowing amber/red TX status beacon turret (x=23..25, y=2..5)
    cv.box(23, 2, 25, 5, P("red", 4), out)
    cv.px(24, 3, P("yellow", 5))

    # Front rack vertical mounting rails (x=5..6 and x=25..26, y=10..41) with rack-ear screws
    cv.vline(5, 10, 41, P("steel", 4))
    cv.vline(6, 10, 41, P("kuro", 1))
    cv.vline(25, 10, 41, P("kuro", 1))
    cv.vline(26, 10, 41, P("steel", 2))
    for sy in range(11, 41, 4):
        cv.px(5, sy, P("steel", 6))
        cv.px(26, sy, P("steel", 5))

    # Rack Unit 1 (y=10..15): Master SMPTE Timecode LED Deck
    cv.box(7, 10, 24, 15, P("navy", 0), out)
    # Glowing amber/red timecode digits "01:24:08"
    for tx in (9, 10, 12, 13, 15, 16, 18, 19):
        cv.vline(tx, 12, 13, P("yellow", 5) if tx < 15 else P("red", 4))
    cv.px(11, 12, P("orange", 4))
    cv.px(14, 13, P("orange", 4))
    cv.px(22, 12, P("glass", 6))  # Genlock cyan lock LED
    cv.px(22, 13, P("green", 5))

    # Rack Unit 2 (y=16..23): Dual Broadcast Tape / Optical VTR Deck
    cv.box(7, 16, 24, 23, P("kuro", 2), out)
    cv.hline(8, 23, 17, P("steel", 4))
    # Twin illuminated glass tape-spool windows
    cv.rect(8, 18, 13, 21, P("glass", 2))
    cv.px(9, 19, P("white", 5))
    cv.px(12, 19, P("white", 5))
    cv.rect(14, 18, 19, 21, P("glass", 2))
    cv.px(15, 19, P("white", 5))
    cv.px(18, 19, P("white", 5))
    # Transport LED buttons
    cv.px(21, 19, P("green", 5))
    cv.px(22, 19, P("red", 5))
    cv.px(21, 21, P("yellow", 4))
    cv.px(22, 21, P("glass", 5))

    # Rack Unit 3 (y=24..31): 8-Bay Hot-Swap NVMe SSD RAID Array
    cv.box(7, 24, 24, 31, P("kuro", 1), out)
    for idx, bx in enumerate(range(8, 24, 2)):
        cv.vline(bx, 25, 30, P("steel", 3))
        cv.vline(bx + 1, 25, 30, out)
        # Activity LEDs at top of each SSD sled
        led = P("glass", 6) if idx % 3 != 0 else P("green", 5)
        cv.px(bx, 25, led)
        cv.px(bx, 29, P("pink", 4) if idx == 5 else P("teal", 4))

    # Rack Unit 4 (y=32..40): SDI/BNC Coax Patch Bay with Draped Neon Patch Cables
    cv.box(7, 32, 24, 40, P("kuro", 2), out)
    for py in (33, 35):
        for px in range(8, 24, 2):
            cv.px(px, py, P("steel", 6))
    # Draped color-coded jumper patch cords (cyan, magenta, yellow)
    cv.line(9, 33, 11, 38, P("glass", 5))
    cv.line(11, 38, 14, 35, P("glass", 6))
    cv.line(13, 33, 16, 39, P("pink", 4))
    cv.line(16, 39, 20, 35, P("pink", 5))
    cv.line(18, 33, 21, 38, P("yellow", 4))
    cv.line(21, 38, 22, 35, P("yellow", 5))

    return cv.to_image()


# ---------------------------------------------------------------------------
# 9. cp-w02-med-van.png — 32x32 (2x2, Class A)
#    Aluminum-edged black studio road cases latched with yellow cable tags
# ---------------------------------------------------------------------------
def draw_flight_cases() -> Image.Image:
    cv = Canvas(32, 32)
    out = P("kuro", 0)

    # Blue/slate swivel caster wheels under main road trunk (y=27..30)
    for wx in (4, 22):
        cv.rect(wx, 28, wx + 3, 30, out)
        cv.px(wx + 1, 29, P("blue", 4))
        cv.px(wx + 2, 28, P("steel", 5))
    cv.hline(3, 26, 30, out)

    # Main Heavy Black Laminate Studio ATA Road Trunk (x=2..26, y=10..28)
    cv.box(2, 10, 26, 28, P("kuro", 1), out)

    # Visible 3/4 TOP LID PLANE of main trunk (y=10..16, x=2..26)
    cv.rect(3, 11, 25, 16, P("kuro", 2))
    # Extruded bright aluminum perimeter rails along top & front valence
    cv.hline(3, 25, 11, P("steel", 6))
    cv.vline(3, 11, 27, P("steel", 5))
    cv.vline(25, 11, 27, P("steel", 4))
    cv.hline(3, 25, 16, P("steel", 5))
    cv.hline(3, 25, 19, P("steel", 5))  # Split lid valence seam!
    cv.hline(3, 25, 27, P("steel", 4))

    # Polished chrome ball-corners at every 3D corner
    for cx, cy in ((3, 11), (25, 11), (3, 16), (25, 16), (3, 27), (25, 27)):
        cv.px(cx, cy, P("white", 6))

    # Front elevation of trunk (y=17..26, x=4..24)
    cv.rect(4, 17, 24, 18, P("kuro", 2))
    cv.rect(4, 20, 24, 26, P("kuro", 1))
    # Two recessed chrome butterfly twist-latches (x=7..9 and x=19..21, y=18..21)
    for lx in (7, 19):
        cv.box(lx, 18, lx + 2, 21, P("steel", 4), out)
        cv.px(lx + 1, 19, P("white", 5))
        cv.px(lx + 1, 20, P("steel", 2))

    # Center stenciled cyan OB broadcast ID badge ("OB-6")
    cv.rect(12, 22, 16, 24, P("navy", 1))
    cv.hline(12, 16, 22, P("glass", 5))
    cv.px(13, 23, P("glass", 6))
    cv.px(15, 23, P("glass", 6))

    # Bright YELLOW laminated cable/routing tag hanging from left latch!
    cv.rect(7, 22, 9, 25, P("yellow", 4))
    cv.px(8, 22, P("yellow", 5))
    cv.px(8, 24, P("orange", 4))

    # Coiled black SDI coax cable strapped with yellow Velcro on top-left of lid (x=5..10, y=12..15)
    cv.box(5, 12, 10, 15, P("kuro", 1), out)
    cv.hline(6, 9, 13, P("kuro", 3))
    cv.vline(7, 12, 15, P("yellow", 4))

    # Stacked Upper Pelican-Style Waterproof Field Transceiver Case (x=12..29, y=3..14)
    cv.box(12, 3, 29, 14, P("kawara", 2), out)
    # Visible 3/4 ribbed top face of upper case (y=4..8)
    cv.rect(13, 4, 28, 8, P("kawara", 3))
    cv.hline(13, 28, 4, P("kawara", 5))
    for rx in (16, 19, 22, 25):
        cv.vline(rx, 5, 7, P("kawara", 4))
    # Front face of upper case (y=9..13) with bright yellow double-throw latches & tag
    cv.hline(13, 28, 9, out)
    cv.rect(13, 10, 28, 13, P("kawara", 1))
    cv.rect(15, 9, 16, 11, P("yellow", 4))
    cv.rect(25, 9, 26, 11, P("yellow", 4))
    cv.hline(19, 22, 11, P("steel", 5))  # Front fold-down handle
    # Hanging yellow routing tag on right corner of upper case
    cv.rect(27, 11, 29, 15, P("yellow", 5))
    cv.px(28, 13, P("orange", 4))
    cv.px(28, 15, out)

    return cv.to_image()


# ---------------------------------------------------------------------------
# 10. cp-w02-med-mark.png — 32x32 (2x2, Class C, decal=true)
#     Walkable dark studio floor with neon gaffer-tape T-marks & camera lane arrows
# ---------------------------------------------------------------------------
def draw_floor_marks() -> Image.Image:
    cv = Canvas(32, 32)

    # Walkable low-contrast dark matte epoxy soundstage floor slab (full 32x32 tileable/decal pad)
    for y in range(32):
        for x in range(32):
            # Subtle brushed soundstage concrete/epoxy grain
            if x == 0 or y == 0:
                col = P("asphalt", 2)
            elif x == 31 or y == 31:
                col = P("kuro", 0)
            elif x == 16 or y == 16:
                # Subtle 16px studio tile expansion seam
                col = P("kuro", 1)
            else:
                h = (x * 13 + y * 7) % 11
                col = P("asphalt", 1) if h < 7 else (P("kuro", 1) if h < 9 else P("asphalt", 2))
            cv.px(x, y, col)

    # 1) Neon Cyan Gaffer-Tape Talent "T-MARK" (upper-center x=10..21, y=5..13)
    # Dark 1px gaffer-tape edge adhesive shadow for crisp floor separation without vertical height
    cv.rect(10, 5, 21, 7, P("teal", 4))
    cv.hline(10, 21, 5, P("glass", 6))
    cv.rect(15, 7, 16, 13, P("teal", 4))
    cv.vline(15, 6, 13, P("glass", 5))
    # Torn tape end notches
    cv.px(10, 6, P("teal", 2))
    cv.px(21, 6, P("teal", 2))

    # 2) Neon Magenta Secondary Talent / Camera-Framing Corner L-Brackets (upper corners)
    # Top-left L-mark
    cv.hline(4, 8, 4, P("pink", 5))
    cv.hline(4, 8, 5, P("pink", 3))
    cv.vline(4, 4, 8, P("pink", 5))
    cv.vline(5, 4, 8, P("pink", 3))
    # Top-right L-mark
    cv.hline(23, 27, 4, P("pink", 5))
    cv.hline(23, 27, 5, P("pink", 3))
    cv.vline(27, 4, 8, P("pink", 4))
    cv.vline(26, 4, 8, P("pink", 3))

    # 3) High-Vis Yellow/Amber Camera Dolly Lane Guide Rails & Directional Chevrons (y=19..29)
    # Upper & lower dashed dolly lane tape strips
    for seg_x in (3, 11, 19, 26):
        end_x = min(29, seg_x + 4)
        cv.hline(seg_x, end_x, 19, P("yellow", 5))
        cv.hline(seg_x, end_x, 20, P("yellow", 3))
        cv.hline(seg_x, end_x, 28, P("yellow", 4))
        cv.hline(seg_x, end_x, 29, P("yellow", 2))

    # Two crisp right-pointing gaffer-tape camera lane arrows inside lane (y=22..26)
    for ax in (7, 19):
        # Arrow shaft
        cv.rect(ax, 23, ax + 4, 25, P("yellow", 4))
        cv.hline(ax, ax + 4, 23, P("yellow", 5))
        # Arrowhead chevron
        cv.vline(ax + 5, 22, 26, P("yellow", 5))
        cv.vline(ax + 6, 23, 25, P("yellow", 5))
        cv.px(ax + 7, 24, P("orange", 4))

    return cv.to_image()


ITEMS: list[tuple[str, int, int, Callable[[], Image.Image]]] = [
    ("cp-w02-med-news.png", 64, 32, draw_news_desk),
    ("cp-w02-med-cam.png", 32, 32, draw_broadcast_cam),
    ("cp-w02-med-mix.png", 64, 32, draw_mixing_board),
    ("cp-w02-med-stage.png", 64, 48, draw_mocap_stage),
    ("cp-w02-med-light.png", 32, 48, draw_studio_light),
    ("cp-w02-med-mic.png", 48, 32, draw_podcast_booth_desk),
    ("cp-w02-med-green.png", 64, 48, draw_chroma_green_screen),
    ("cp-w02-med-rack.png", 32, 48, draw_broadcast_rack),
    ("cp-w02-med-van.png", 32, 32, draw_flight_cases),
    ("cp-w02-med-mark.png", 32, 32, draw_floor_marks),
]


def build_preview_sheet(saved: list[tuple[str, Image.Image]], out_path: Path) -> None:
    """Build 5x2 grid contact sheet with 4x NEAREST + 1x inset."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (fname, im) in enumerate(saved):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        # Card frame & subtle checkerboard stage
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 7, y0 + cell_h - 7],
            fill=(30, 28, 44, 255),
            outline=(65, 66, 87, 255),
        )
        stage_x0, stage_y0 = x0 + 12, y0 + 28
        stage_x1, stage_y1 = x0 + cell_w - 13, y0 + cell_h - 13
        tile_chk = 12
        for cy in range(stage_y0, stage_y1, tile_chk):
            for cx in range(stage_x0, stage_x1, tile_chk):
                even = ((cx - stage_x0) // tile_chk + (cy - stage_y0) // tile_chk) % 2 == 0
                fill = (38, 36, 54, 255) if even else (32, 30, 46, 255)
                draw.rectangle(
                    [cx, cy, min(stage_x1, cx + tile_chk - 1), min(stage_y1, cy + tile_chk - 1)],
                    fill=fill,
                )

        w, h = im.size
        stem = fname.replace(".png", "")
        draw.text((x0 + 12, y0 + 10), f"{idx + 1}. {stem} ({w}x{h})", fill=(221, 226, 232, 255))

        # 4x NEAREST centered in stage
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = stage_x0 + ((stage_x1 - stage_x0 + 1) - im4.width) // 2
        py = stage_y0 + ((stage_y1 - stage_y0 + 1) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        # 1x inset box in top-right of stage
        ins_w, ins_h = w + 8, h + 8
        ix0 = stage_x1 - ins_w - 4
        iy0 = stage_y0 + 4
        draw.rectangle(
            [ix0, iy0, ix0 + ins_w, iy0 + ins_h],
            fill=(20, 18, 31, 255),
            outline=(84, 144, 168, 255),
        )
        sheet.alpha_composite(im, (ix0 + 4, iy0 + 4))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, Image.Image]] = []
    for fname, exp_w, exp_h, fn in ITEMS:
        im = fn()
        if im.size != (exp_w, exp_h):
            raise ValueError(f"{fname}: expected {exp_w}x{exp_h}, got {im.size}")
        out_p = PIECES_DIR / fname
        im.save(out_p)
        saved.append((fname, im))
        print(f"Wrote {out_p.relative_to(REPO_ROOT)} ({exp_w}x{exp_h})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_sheet(saved, preview_path)
    print(f"Wrote {preview_path.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
