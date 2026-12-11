#!/usr/bin/env python3
"""Gold-standard 1-pass pixel art generator for batch jp_city-b18 (10 items).

Crafted with dedicated pixel-level routines and hand-placed pixel grids
strictly locked to harness/object-gen-v2/palettes/fable-city.json.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "jp_city-b18_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def fill(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def grid(self, rows: list[str], legend: dict[str, tuple[int, int, int, int] | None], ox: int = 0, oy: int = 0) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in legend:
                    self.set(ox + dx, oy + dy, legend[ch])

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.im.save(OUT_DIR / f"{name}.png", format="PNG")


# ---------------------------------------------------------------------------
# 1. jp-in-st-boarding-mark (16x16) — 승차 위치 표시
# ---------------------------------------------------------------------------
def make_boarding_mark(R: dict) -> None:
    cv = Canvas(16, 16, R)
    leg = {
        ".": None,
        "b": cv.c("pavement", 0),   # outer dark decal rim
        "p": cv.c("asphalt", 1),    # dark thermoplastic base
        "s": cv.c("asphalt", 2),    # lit slate decal surface
        "t": cv.c("asphalt", 3),    # top-left bevel glint on decal
        "o": cv.c("yellow", 1),     # dark yellow shadow/rim
        "y": cv.c("yellow", 2),     # shaded yellow
        "Y": cv.c("yellow", 3),     # mid yellow
        "L": cv.c("yellow", 4),     # bright yellow
        "H": cv.c("yellow", 5),     # specular yellow
        "g": cv.c("green", 1),      # dark green badge rim
        "G": cv.c("green", 3),      # mid green badge
        "E": cv.c("green", 4),      # bright green badge
        "M": cv.c("green", 5),      # green top glint
        "W": cv.c("white", 6),      # tiny crisp car-mark pip
    }
    # Solid laminated platform decal (0 interior holes), perfectly symmetric:
    # - North yellow triangle (x=4..11, y=2..5, apex x=7..8)
    # - Centered green badge square (x=6..9, y=6..9)
    # - Two symmetric yellow queuing dots (x=3..5 and x=10..12, y=10..12)
    rows = [
        "................",
        "..bbbbbbbbbbbb..",
        ".btssssHHsssssb.",
        ".bsspsHLLYpsssb.",
        ".bsspHLLLLYpspb.",
        ".bspHLLLLLYYppb.",
        ".bppooMEEGooopb.",
        ".bssspEWGGpsspb.",
        ".bssspEGGGpsspb.",
        ".bspppggggpppsb.",
        ".bsYHppssppYHpb.",
        ".bsHLypssppHLyb.",
        ".bpyyopppppyyob.",
        ".bssppppppppppb.",
        "..bbbbbbbbbbbb..",
        "................",
    ]
    cv.grid(rows, leg)
    cv.save("jp-in-st-boarding-mark")


# ---------------------------------------------------------------------------
# 2. jp-in-st-door-line (16x16) — 출입문 앞 노란 줄
# ---------------------------------------------------------------------------
def make_door_line(R: dict) -> None:
    cv = Canvas(16, 16, R)
    leg = {
        ".": None,
        "S": cv.c("steel", 5),      # stainless door sill highlight
        "s": cv.c("steel", 4),      # stainless sill body
        "m": cv.c("steel", 3),      # sill joint notch
        "d": cv.c("steel", 1),      # sliding door track groove
        "r": cv.c("steel", 2),      # fastener rivet glint in retainer
        "k": cv.c("asphalt", 1),    # rubber retainer edge
        "H": cv.c("yellow", 5),     # yellow specular crest
        "L": cv.c("yellow", 4),     # bright yellow safety band
        "Y": cv.c("yellow", 3),     # mid yellow body
        "y": cv.c("yellow", 2),     # fine anti-slip groove
        "o": cv.c("yellow", 1),     # deeper groove shadow
    }
    # Seamlessly tileable horizontally (x=0..15) across 2-tile train doorway
    rows = [
        "SSsSSsmSSsSSsmSS",
        "dddddddddddddddd",
        "HHLLLLHHLLLLHHLL",
        "yoyyyyyoyyyyyoyy",
        "LLHLLLLLHLLLLLHL",
        "yyoyyyyyoyyyyyoy",
        "YYYYLYYYYYLYYYYY",
        "kkkkkkkkkkkkkkkk",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ]
    cv.grid(rows, leg)
    cv.save("jp-in-st-door-line")


# ---------------------------------------------------------------------------
# 3. jp-in-st-tactile (16x16) — 점자 블록(선형 유도)
# ---------------------------------------------------------------------------
def make_tactile(R: dict) -> None:
    cv = Canvas(16, 16, R)
    leg = {
        ".": None,
        "d": cv.c("yellow", 0),     # outer right dark bevel
        "o": cv.c("yellow", 1),     # mortar joint / bar drop shadow
        "y": cv.c("yellow", 2),     # right slope of raised rib / left bevel
        "Y": cv.c("yellow", 3),     # base yellow tile plate
        "L": cv.c("yellow", 4),     # lit yellow crest / top bevel
        "H": cv.c("yellow", 5),     # specular rib highlight
    }
    # Width x=1..14 (14px), height y=0..15 (16px) for unbroken N-S chains
    rows = [
        ".yLLLLLLLLLYYYd.",
        ".yLLYYYYYYYYYYd.",
        ".yYHyYHyYHyYHyd.",
        ".yYHyYHyYHyYHyd.",
        ".yYLyYLyYLyYLyd.",
        ".yYHyYHyYHyYHyd.",
        ".yYLyYLyYLyYLyd.",
        ".yYLyYLyYLyYLyd.",
        ".yYHyYHyYHyYHyd.",
        ".yYLyYLyYLyYLyd.",
        ".yYLyYLyYLyYLyd.",
        ".yYLyYLyYLyYLyd.",
        ".yYLyYLyYLyYLyd.",
        ".yYoyYoyYoyYoyd.",
        ".yYYYYYYYYYYYYd.",
        ".oooooooooooood.",
    ]
    cv.grid(rows, leg)
    cv.save("jp-in-st-tactile")


# ---------------------------------------------------------------------------
# 4. jp-in-st-tactile-dot (16x16) — 점자 블록(점형 경고)
# ---------------------------------------------------------------------------
def make_tactile_dot(R: dict) -> None:
    cv = Canvas(16, 16, R)
    leg = {
        ".": None,
        "d": cv.c("yellow", 0),     # outer right dark bevel
        "o": cv.c("yellow", 1),     # joint / stud cast shadow
        "y": cv.c("yellow", 2),     # stud bottom-right slope / left edge
        "Y": cv.c("yellow", 3),     # base yellow tile plate
        "L": cv.c("yellow", 4),     # lit stud body / top bevel
        "H": cv.c("yellow", 5),     # stud top-left specular dot
    }
    # Exact 14px width (x=1..14) matching linear block, dead-centered 3x3 blister studs (y=3..4, 7..8, 11..12)
    rows = [
        ".yLLLLLLLLLYYYd.",
        ".yLLYYYYYYYYYYd.",
        ".yLYYYYYYYYYYYd.",
        ".yYHLyYHLyYHLyd.",
        ".yYLyoYLyoYLyod.",
        ".yYooYYooYYooYd.",
        ".yYYYYYYYYYYYYd.",
        ".yYHLyYHLyYHLyd.",
        ".yYLyoYLyoYLyod.",
        ".yYooYYooYYooYd.",
        ".yYYYYYYYYYYYYd.",
        ".yYHLyYHLyYHLyd.",
        ".yYLyoYLyoYLyod.",
        ".yYooYYooYYooYd.",
        ".yYYYYYYYYYYYYd.",
        ".oooooooooooood.",
    ]
    cv.grid(rows, leg)
    cv.save("jp-in-st-tactile-dot")


# ---------------------------------------------------------------------------
# 5. jp-in-st-gate (16x32) — 자동 개찰기
# ---------------------------------------------------------------------------
def make_gate(R: dict) -> None:
    cv = Canvas(16, 32, R)
    # Main N-S console body: x=3..12 (10px wide), y=2..30
    # Sleek tapered barrier flap wings protruding on left (x=0..2) and right (x=13..15)

    # Ground contact & right-bottom cast shadow
    cv.hline(4, 13, 30, cv.c("pavement", 0))
    cv.hline(13, 14, 29, cv.c("pavement", 0))
    cv.set(13, 28, cv.c("pavement", 0))

    # Top deck outline & strictly parallel vertical walls (x=3..12, y=2..19) — Class A 18px deep top!
    cv.hline(4, 11, 2, cv.c("steel", 2))
    cv.vline(3, 3, 28, cv.c("steel", 1))
    cv.vline(12, 3, 28, cv.c("steel", 0))
    cv.set(3, 29, cv.c("pavement", 0))
    cv.set(12, 29, cv.c("kuro", 0))

    # Brushed white/coolwhite top surface (x=4..11, y=3..18)
    for y in range(3, 19):
        for x in range(4, 12):
            if x <= 6:
                col = cv.c("white", 6) if y >= 8 else cv.c("coolwhite", 5)
            elif x <= 9:
                col = cv.c("white", 5)
            else:
                col = cv.c("coolwhite", 4)
            cv.set(x, y, col)

    # Stainless side rail trims along top deck (x=4 and x=11)
    cv.vline(4, 3, 18, cv.c("coolwhite", 5))
    cv.vline(11, 3, 18, cv.c("coolwhite", 2))
    cv.set(4, 3, cv.c("steel", 4))
    cv.set(11, 3, cv.c("steel", 3))

    # North end fare display pod (북쪽 끝에 표시창, x=5..10, y=3..7)
    cv.hline(5, 10, 3, cv.c("steel", 4))
    cv.fill(5, 4, 10, 6, cv.c("kuro", 1))
    cv.hline(5, 10, 7, cv.c("coolwhite", 3))
    # Glowing OLED balance readout pixels inside display
    cv.set(6, 5, cv.c("green", 5))
    cv.set(7, 5, cv.c("glass", 6))
    cv.set(8, 5, cv.c("glass", 5))
    cv.set(9, 5, cv.c("glass", 6))
    cv.set(6, 4, cv.c("glass", 4))

    # Engineered seam + paper ticket exit slot on mid white deck (y=10..12)
    cv.hline(5, 10, 10, cv.c("coolwhite", 3))
    cv.hline(6, 7, 11, cv.c("steel", 2))
    cv.set(6, 12, cv.c("white", 6))

    # South end angled blue IC card reader pad (남쪽 끝에 파란 IC 판, x=5..10, y=14..18)
    cv.fill(5, 14, 10, 18, cv.c("blue", 2))
    cv.hline(5, 10, 14, cv.c("blue", 1))
    cv.fill(6, 15, 9, 17, cv.c("blue", 4))
    cv.set(6, 15, cv.c("glass", 6))
    cv.set(7, 15, cv.c("blue", 5))
    cv.set(6, 16, cv.c("blue", 5))
    cv.set(8, 16, cv.c("white", 6))
    cv.set(9, 17, cv.c("blue", 3))
    cv.hline(5, 10, 18, cv.c("blue", 3))

    # Crisp 1px rounded front nose lip of white top deck (y=19)
    cv.hline(4, 9, 19, cv.c("white", 6))
    cv.hline(10, 11, 19, cv.c("coolwhite", 4))

    # Sleek chamfered grey barrier flap doors on BOTH sides (양옆으로 회색 문짝이 조금 튀어나온다)
    # Left tapered barrier wing (x=0..2, y=10..22)
    cv.set(2, 10, cv.c("steel", 2))
    cv.set(1, 11, cv.c("steel", 2)); cv.set(2, 11, cv.c("steel", 6))
    cv.set(0, 12, cv.c("steel", 1)); cv.set(1, 12, cv.c("steel", 6)); cv.set(2, 12, cv.c("steel", 5))
    cv.vline(0, 13, 19, cv.c("steel", 1))
    cv.fill(1, 13, 2, 20, cv.c("steel", 4))
    cv.vline(1, 13, 19, cv.c("steel", 5))
    cv.hline(1, 2, 15, cv.c("red", 4))    # red safety chevron on wing
    cv.set(2, 16, cv.c("red", 3))
    cv.set(0, 20, cv.c("steel", 1)); cv.set(1, 21, cv.c("steel", 1)); cv.set(2, 21, cv.c("steel", 3))
    cv.set(2, 22, cv.c("steel", 1))

    # Right tapered barrier wing (x=13..15, y=10..22)
    cv.set(13, 10, cv.c("steel", 1))
    cv.set(13, 11, cv.c("steel", 5)); cv.set(14, 11, cv.c("steel", 1))
    cv.set(13, 12, cv.c("steel", 4)); cv.set(14, 12, cv.c("steel", 5)); cv.set(15, 12, cv.c("steel", 0))
    cv.vline(15, 13, 19, cv.c("steel", 0))
    cv.fill(13, 13, 14, 20, cv.c("steel", 3))
    cv.vline(14, 13, 19, cv.c("steel", 2))
    cv.hline(13, 14, 15, cv.c("red", 3))
    cv.set(13, 16, cv.c("red", 2))
    cv.set(15, 20, cv.c("steel", 0)); cv.set(13, 21, cv.c("steel", 2)); cv.set(14, 21, cv.c("steel", 0))
    cv.set(13, 22, cv.c("steel", 0))

    # Under-lip shadow (y=20)
    cv.hline(4, 11, 20, cv.c("navy", 0))

    # South vertical front face: deep navy panel + brushed steel pilasters (y=21..29)
    for y in range(21, 29):
        cv.set(4, y, cv.c("steel", 4))
        cv.set(11, y, cv.c("steel", 2))
        for x in range(5, 11):
            cv.set(x, y, cv.c("navy", 2 if x <= 7 else 1))
    cv.hline(5, 8, 21, cv.c("navy", 3))

    # Recessed LED status window with green entry arrow & red lamp (남색 앞면에 초록·빨강 불)
    cv.fill(5, 22, 10, 25, cv.c("kuro", 0))
    # Green indicator (left, x=5..7, y=23..24)
    cv.set(5, 23, cv.c("green", 3))
    cv.set(6, 23, cv.c("green", 5))
    cv.set(7, 23, cv.c("green", 4))
    cv.set(6, 24, cv.c("green", 4))
    cv.set(5, 24, cv.c("green", 2))
    # Red indicator (right, x=9..10, y=23..24)
    cv.set(9, 23, cv.c("red", 4))
    cv.set(10, 23, cv.c("red", 3))
    cv.set(9, 24, cv.c("red", 3))
    cv.set(10, 24, cv.c("red", 1))

    # Paper ticket insertion slot & stainless kickplate (y=26..29)
    cv.hline(6, 8, 26, cv.c("steel", 4))
    cv.hline(6, 8, 27, cv.c("kuro", 0))
    cv.hline(4, 11, 28, cv.c("steel", 3))
    cv.set(4, 28, cv.c("steel", 5))
    cv.hline(4, 11, 29, cv.c("kuro", 0))

    cv.save("jp-in-st-gate")


# ---------------------------------------------------------------------------
# 6. jp-in-st-sign-pole (16x48) — 역명 기둥 간판
# ---------------------------------------------------------------------------
def make_sign_pole(R: dict) -> None:
    cv = Canvas(16, 48, R)

    # 1. Illuminated station signboard housing (x=1..14, y=2..20)
    # 3/4 stainless top casing (y=2..4, proportional 3px slim lightbox top)
    cv.hline(2, 13, 2, cv.c("steel", 2))
    cv.hline(2, 13, 3, cv.c("steel", 5))
    cv.hline(3, 8, 3, cv.c("steel", 6))
    cv.set(4, 2, cv.c("steel", 4))
    cv.set(11, 2, cv.c("steel", 3))
    cv.hline(1, 14, 4, cv.c("steel", 3))
    cv.set(1, 4, cv.c("steel", 2))
    cv.set(14, 4, cv.c("steel", 1))

    # Signbox side & bottom aluminum bezel
    cv.vline(1, 5, 19, cv.c("steel", 2))
    cv.vline(14, 5, 19, cv.c("steel", 0))
    cv.hline(1, 14, 20, cv.c("steel", 1))
    cv.hline(2, 13, 20, cv.c("steel", 2))

    # Illuminated white acrylic face (x=2..13, y=5..19) — NO characters!
    for y in range(5, 20):
        for x in range(2, 14):
            if y == 5:
                col = cv.c("coolwhite", 4)
            elif x + y <= 16:
                col = cv.c("white", 6)
            elif x <= 11 and y <= 17:
                col = cv.c("white", 5)
            else:
                col = cv.c("coolwhite", 4)
            cv.set(x, y, col)

    # Green square station emblem in upper center (초록 네모 표, x=6..9, y=7..10)
    cv.fill(6, 7, 9, 10, cv.c("green", 2))
    cv.fill(6, 7, 8, 9, cv.c("green", 4))
    cv.set(6, 7, cv.c("green", 5))
    cv.set(7, 8, cv.c("white", 6))
    cv.set(8, 8, cv.c("green", 5))

    # Clean non-letter graphic ticks flanking the green square
    cv.hline(3, 4, 8, cv.c("coolwhite", 3))
    cv.hline(11, 12, 8, cv.c("coolwhite", 3))
    cv.hline(4, 11, 12, cv.c("coolwhite", 4))

    # Horizontal green line band across sign (초록 노선 띠, x=2..13, y=14..16)
    cv.fill(2, 14, 13, 16, cv.c("green", 3))
    cv.hline(2, 11, 14, cv.c("green", 4))
    cv.hline(3, 7, 14, cv.c("green", 5))
    cv.hline(2, 13, 16, cv.c("green", 2))
    cv.set(3, 15, cv.c("white", 6))
    cv.set(7, 15, cv.c("white", 6))
    cv.set(8, 15, cv.c("white", 5))
    cv.set(12, 15, cv.c("white", 5))

    cv.set(4, 18, cv.c("coolwhite", 3))
    cv.set(11, 18, cv.c("coolwhite", 3))

    # Under-sign mounting flange bracket (x=5..10, y=21)
    cv.hline(5, 10, 21, cv.c("steel", 2))
    cv.set(5, 21, cv.c("steel", 1))
    cv.set(6, 21, cv.c("steel", 4))
    cv.set(10, 21, cv.c("steel", 0))

    # 2. Cylindrical grey steel pole (아래 회색 기둥, x=6..9, y=22..41)
    for y in range(22, 42):
        if y == 22:
            cv.set(6, y, cv.c("steel", 0))
            cv.set(7, y, cv.c("steel", 2))
            cv.set(8, y, cv.c("steel", 1))
            cv.set(9, y, cv.c("steel", 0))
        else:
            cv.set(6, y, cv.c("steel", 1))
            cv.set(7, y, cv.c("steel", 5))
            cv.set(8, y, cv.c("steel", 3))
            cv.set(9, y, cv.c("steel", 0))

    # Mid-pole structural joint collar (y=31..32)
    cv.hline(5, 10, 31, cv.c("steel", 4))
    cv.set(5, 31, cv.c("steel", 2))
    cv.set(6, 31, cv.c("steel", 6))
    cv.set(10, 31, cv.c("steel", 0))
    cv.hline(5, 10, 32, cv.c("steel", 1))
    cv.set(7, 32, cv.c("steel", 3))

    # 3. 3/4 Flanged heavy pedestal base (받침, x=3..12, y=41..46)
    cv.hline(5, 10, 41, cv.c("steel", 5))
    cv.set(5, 41, cv.c("steel", 2))
    cv.set(10, 41, cv.c("steel", 1))
    cv.hline(4, 11, 42, cv.c("steel", 5))
    cv.set(4, 42, cv.c("steel", 3))
    cv.set(11, 42, cv.c("steel", 2))
    cv.fill(3, 43, 12, 44, cv.c("steel", 4))
    cv.fill(4, 43, 8, 43, cv.c("steel", 5))
    cv.vline(3, 43, 45, cv.c("steel", 2))
    cv.vline(12, 43, 45, cv.c("steel", 0))
    cv.set(4, 43, cv.c("steel", 2))
    cv.set(11, 43, cv.c("steel", 1))
    cv.set(4, 44, cv.c("steel", 6))
    cv.set(11, 44, cv.c("steel", 3))
    cv.hline(4, 11, 45, cv.c("steel", 2))
    cv.hline(9, 11, 45, cv.c("steel", 1))
    cv.hline(4, 13, 46, cv.c("pavement", 0))
    cv.set(13, 45, cv.c("pavement", 0))

    cv.save("jp-in-st-sign-pole")


# ---------------------------------------------------------------------------
# 7. jp-in-st-kiosk (32x32) — 역 매점
# ---------------------------------------------------------------------------
def make_kiosk(R: dict) -> None:
    cv = Canvas(32, 32, R)

    # Ground shadow (bottom + right cast shadow)
    cv.hline(2, 30, 31, cv.c("pavement", 0))
    cv.vline(31, 25, 30, cv.c("pavement", 0))

    # Outer strictly parallel vertical contour (x=1..30, y=1..30) — Class A kiosk!
    cv.hline(2, 29, 1, cv.c("steel", 2))
    cv.vline(1, 2, 30, cv.c("steel", 1))
    cv.vline(30, 2, 30, cv.c("steel", 0))
    cv.hline(1, 30, 30, cv.c("kuro", 0))

    # 1. Deep 3/4 Parapet + Recessed Roof Deck (y=2..6, 5px parallel top!)
    cv.hline(2, 29, 2, cv.c("coolwhite", 5))  # rear parapet top
    cv.vline(2, 2, 5, cv.c("coolwhite", 5))   # left parapet curb
    cv.vline(29, 2, 5, cv.c("coolwhite", 3))  # right parapet curb
    for y in range(3, 6):
        for x in range(3, 29):
            col = cv.c("coolwhite", 4 if x < 17 else 3)
            cv.set(x, y, col)
    cv.hline(3, 28, 3, cv.c("coolwhite", 2))  # inner parapet shadow on roof deck
    cv.vline(11, 3, 5, cv.c("coolwhite", 2))
    cv.vline(20, 3, 5, cv.c("coolwhite", 2))
    # Compact AC/exhaust unit on right of roof deck
    cv.fill(22, 3, 27, 5, cv.c("steel", 4))
    cv.hline(22, 27, 3, cv.c("steel", 5))
    cv.hline(23, 26, 4, cv.c("steel", 2))
    # Front roof cornice lip (y=6)
    cv.hline(2, 23, 6, cv.c("white", 6))
    cv.hline(24, 29, 6, cv.c("coolwhite", 5))

    # 2. Framed Backlit Orange Fascia Band (위 주황 간판 띠(글자 없음), y=7..11)
    cv.vline(2, 7, 11, cv.c("coolwhite", 4))
    cv.vline(29, 7, 11, cv.c("coolwhite", 2))
    cv.hline(3, 28, 7, cv.c("orange", 5))
    for y in range(8, 11):
        for x in range(3, 29):
            cv.set(x, y, cv.c("orange", 4 if x < 19 else 3))
    # Non-text KIOSK geometric emblem pill + cream accent stripe
    cv.fill(5, 8, 7, 9, cv.c("cream", 6))
    cv.set(6, 8, cv.c("orange", 4))
    cv.hline(9, 26, 9, cv.c("cream", 6))
    cv.hline(20, 26, 9, cv.c("orange", 5))
    cv.hline(2, 29, 11, cv.c("orange", 1))

    # 3. Kiosk Side Pillars & Recessed Interior Shelves (y=12..19)
    for y in range(12, 20):
        cv.set(2, y, cv.c("coolwhite", 5))
        cv.set(3, y, cv.c("coolwhite", 3))
        cv.set(28, y, cv.c("coolwhite", 3))
        cv.set(29, y, cv.c("coolwhite", 1))

    cv.fill(4, 12, 27, 19, cv.c("kuro", 1))
    cv.hline(4, 27, 12, cv.c("kuro", 0))  #rolled shutter / awning shadow
    cv.hline(5, 15, 13, cv.c("cream", 5))
    cv.hline(19, 26, 13, cv.c("coolwhite", 5))

    # Left back shelves (x=4..16): colorful snacks, candy boxes & chips (과자 색 덩이)
    cv.hline(4, 16, 16, cv.c("cedar", 4))
    # Top shelf snack packs (y=14..15)
    cv.fill(5, 14, 6, 15, cv.c("red", 4));    cv.set(5, 14, cv.c("red", 5))
    cv.fill(8, 14, 9, 15, cv.c("yellow", 4)); cv.set(8, 14, cv.c("yellow", 5))
    cv.fill(11, 14, 12, 15, cv.c("green", 4)); cv.set(11, 14, cv.c("green", 5))
    cv.fill(14, 14, 15, 15, cv.c("pink", 4)); cv.set(14, 14, cv.c("pink", 5))
    # Lower shelf snacks & gum/candy boxes (y=17..18)
    cv.fill(5, 17, 7, 18, cv.c("orange", 4)); cv.set(5, 17, cv.c("yellow", 5))
    cv.fill(9, 17, 10, 18, cv.c("blue", 4));  cv.set(9, 17, cv.c("blue", 5))
    cv.fill(12, 17, 13, 18, cv.c("red", 3));  cv.set(12, 17, cv.c("cream", 6))
    cv.fill(15, 17, 16, 18, cv.c("teal", 4)); cv.set(15, 17, cv.c("teal", 5))

    # Right back chiller cabinet (x=18..27, y=14..19): bottled drinks (음료 색 덩이)
    cv.fill(18, 14, 27, 19, cv.c("coolwhite", 2))
    cv.vline(18, 14, 19, cv.c("coolwhite", 4))
    cv.fill(19, 14, 26, 18, cv.c("glass", 1))
    cv.hline(19, 26, 16, cv.c("steel", 4))
    # Row 1 cans/PET bottles (y=14..15)
    cv.set(19, 15, cv.c("green", 4));  cv.set(19, 14, cv.c("green", 5))
    cv.set(21, 15, cv.c("blue", 4));   cv.set(21, 14, cv.c("glass", 6))
    cv.set(23, 15, cv.c("orange", 4)); cv.set(23, 14, cv.c("orange", 5))
    cv.set(25, 15, cv.c("white", 5));  cv.set(25, 14, cv.c("red", 4))
    # Row 2 cans/PET bottles (y=17..18)
    cv.set(19, 18, cv.c("blue", 4));   cv.set(19, 17, cv.c("blue", 5))
    cv.set(21, 18, cv.c("green", 3));  cv.set(21, 17, cv.c("green", 5))
    cv.set(23, 18, cv.c("pink", 4));   cv.set(23, 17, cv.c("pink", 5))
    cv.set(25, 18, cv.c("yellow", 4)); cv.set(25, 17, cv.c("yellow", 5))

    # 4. Deep 3/4 Front Service Counter Top (y=19..23, 5px deep parallel counter!)
    cv.hline(2, 29, 19, cv.c("cedar", 3))
    for y in range(20, 23):
        for x in range(2, 30):
            cv.set(x, y, cv.c("cream", 5 if x < 18 else 4))
    cv.hline(2, 22, 23, cv.c("cream", 6))
    cv.hline(23, 29, 23, cv.c("cream", 5))

    # Newspaper stack on left side of counter (앞 카운터 위에 신문 더미, x=4..11, y=18..22)
    cv.fill(4, 18, 10, 20, cv.c("white", 6))
    cv.hline(4, 10, 18, cv.c("coolwhite", 5))
    cv.hline(5, 7, 19, cv.c("blue", 4))
    cv.set(9, 19, cv.c("red", 4))
    cv.hline(5, 9, 20, cv.c("coolwhite", 3))
    cv.hline(4, 10, 21, cv.c("coolwhite", 3))
    cv.hline(4, 10, 22, cv.c("white", 4))
    cv.vline(11, 19, 22, cv.c("coolwhite", 2))
    cv.set(11, 22, cv.c("cream", 2))

    # Small blue coin tray on right of counter, leaving middle open for bento/props
    cv.fill(24, 20, 27, 21, cv.c("blue", 3))
    cv.hline(24, 26, 20, cv.c("blue", 5))

    # 5. Front Counter Skirt & Colorful Magazine Rack (앞면에 잡지 표지(색 덩이), y=24..29)
    cv.hline(2, 29, 24, cv.c("steel", 1))
    cv.fill(2, 25, 29, 29, cv.c("coolwhite", 2))
    cv.vline(2, 25, 29, cv.c("coolwhite", 4))
    cv.vline(29, 25, 29, cv.c("steel", 2))
    cv.fill(3, 25, 28, 29, cv.c("kuro", 1))

    # 4 distinct colorful magazine covers arranged across front rack
    mags = [
        (4,  cv.c("red", 4),    cv.c("red", 5),    cv.c("cream", 6), cv.c("yellow", 4)),
        (10, cv.c("yellow", 4), cv.c("yellow", 5), cv.c("blue", 4),  cv.c("red", 4)),
        (16, cv.c("blue", 4),   cv.c("blue", 5),   cv.c("white", 6), cv.c("orange", 4)),
        (22, cv.c("green", 4),  cv.c("green", 5),  cv.c("pink", 5),  cv.c("white", 6)),
    ]
    for mx, body_c, hi_c, acc_c, sub_c in mags:
        cv.fill(mx, 25, mx + 4, 29, body_c)
        cv.hline(mx, mx + 4, 25, hi_c)
        cv.hline(mx + 1, mx + 3, 26, acc_c)
        cv.set(mx + 1, 27, sub_c)
        cv.set(mx + 3, 27, cv.c("white", 5))

    # Chrome magazine retainer bars across y=28
    cv.hline(3, 28, 28, cv.c("steel", 5))
    cv.set(9, 28, cv.c("steel", 3))
    cv.set(15, 28, cv.c("steel", 3))
    cv.set(21, 28, cv.c("steel", 3))

    cv.save("jp-in-st-kiosk")


# ---------------------------------------------------------------------------
# 8. jp-in-st-platform-door (32x32) — 승강장 나가는 문(열린 통로)
# ---------------------------------------------------------------------------
def make_platform_door(R: dict) -> None:
    cv = Canvas(32, 32, R)

    # Outer stainless portal frame (x=0..31, y=0..31)
    cv.hline(1, 30, 0, cv.c("steel", 2))
    cv.vline(0, 1, 30, cv.c("steel", 1))
    cv.vline(31, 1, 30, cv.c("steel", 0))

    # 1. 3/4 Top Stainless Lintel Header (y=1..4, 4px top face + y=4 front lip)
    for y in range(1, 4):
        for x in range(1, 31):
            cv.set(x, y, cv.c("steel", 5 if x < 18 else 4))
    cv.vline(10, 1, 3, cv.c("steel", 3))
    cv.vline(21, 1, 3, cv.c("steel", 3))
    cv.hline(1, 24, 4, cv.c("steel", 6))
    cv.hline(25, 30, 4, cv.c("steel", 5))

    # 2. Overhead Green Direction Header Band (위에 초록 띠, y=5..8)
    cv.fill(1, 5, 30, 8, cv.c("steel", 3))
    cv.fill(3, 5, 28, 8, cv.c("green", 2))
    cv.fill(4, 6, 27, 7, cv.c("green", 3))
    cv.hline(4, 22, 6, cv.c("green", 4))
    cv.hline(5, 14, 6, cv.c("green", 5))
    # Non-text directional arrow & track icon pips on green band
    cv.set(6, 6, cv.c("white", 6)); cv.set(6, 7, cv.c("white", 5)); cv.set(7, 6, cv.c("white", 6))
    cv.set(15, 6, cv.c("white", 6)); cv.set(16, 6, cv.c("white", 6))
    cv.set(25, 6, cv.c("green", 5)); cv.set(25, 7, cv.c("white", 5))

    # Portal lintel underside soffit (y=9..10)
    cv.hline(1, 30, 9, cv.c("steel", 1))
    cv.hline(5, 26, 10, cv.c("steel", 2))

    # 3. Left & Right Brushed Stainless Jamb Pillars (문짝 없음!)
    for y in range(5, 31):
        cv.set(1, y, cv.c("steel", 5))
        cv.set(2, y, cv.c("steel", 6 if (y + 2) % 9 < 5 and y < 25 else 5))
        cv.set(3, y, cv.c("steel", 4))
        cv.set(4, y, cv.c("steel", 1))
        if y >= 10:
            cv.set(5, y, cv.c("steel", 3))  # 3/4 inner doorway reveal
            cv.set(6, y, cv.c("steel", 2))
        cv.set(27, y, cv.c("steel", 1))
        cv.set(28, y, cv.c("steel", 4))
        cv.set(29, y, cv.c("steel", 3))
        cv.set(30, y, cv.c("steel", 2))

    cv.hline(1, 3, 17, cv.c("steel", 3))
    cv.hline(28, 30, 17, cv.c("steel", 2))
    cv.fill(1, 28, 3, 30, cv.c("steel", 2))
    cv.fill(28, 28, 30, 30, cv.c("steel", 1))
    cv.hline(0, 4, 31, cv.c("kuro", 0))
    cv.hline(27, 31, 31, cv.c("kuro", 0))

    # 4. Luminous Open View Through Portal (x=7..26, y=11..31)
    # (a) Angled Platform Canopy Roof Eaves (승강장 지붕, y=11..14)
    cv.hline(7, 26, 11, cv.c("steel", 2))
    cv.hline(7, 26, 12, cv.c("coolwhite", 4))
    for x in range(7, 27):
        cv.set(x, 13, cv.c("coolwhite", 5 if x % 2 == 0 else 3))
    cv.hline(7, 26, 14, cv.c("white", 6))

    # (b) Bright Open Sky & Soft Horizon Clouds (하늘, y=15..19)
    for x in range(7, 27):
        cv.set(x, 15, cv.c("glass", 5))
        cv.set(x, 16, cv.c("glass", 6))
        cv.set(x, 17, cv.c("glass", 6))
        cv.set(x, 18, cv.c("white", 6))
    cv.hline(9, 14, 16, cv.c("white", 6))
    cv.hline(19, 24, 17, cv.c("white", 6))
    # Distant platform canopy I-beam post & trackside safety railing
    cv.vline(10, 15, 19, cv.c("steel", 4))
    cv.vline(11, 15, 19, cv.c("steel", 3))
    cv.hline(7, 26, 19, cv.c("tile", 5))

    # (c) Sunlit Platform Floor & Yellow Tactile Paving (노란 점자 블록, y=20..31)
    cv.hline(7, 26, 20, cv.c("white", 6))  # sunlit white platform curb edge
    for y in range(21, 32):
        for x in range(7, 27):
            if y <= 24:
                base = cv.c("concrete", 6)
            elif y <= 27:
                base = cv.c("concrete", 5)
            elif y <= 29:
                base = cv.c("concrete", 4)
            else:
                base = cv.c("concrete", 3 if x >= 10 else 2)
            if x <= 8 and y >= 23:
                base = cv.c("concrete", 3 if y <= 28 else 2)
            cv.set(x, y, base)

    # Distant E-W platform-edge yellow tactile warning line (y=22)
    for x in range(7, 27):
        cv.set(x, 22, cv.c("yellow", 5 if x % 2 == 1 else 3))

    # Central N-S yellow tactile guidance path leading straight out onto platform (x=14..18, y=22..31)
    for y in range(22, 32):
        sh = 0 if y <= 28 else -1
        if y in (25, 28):
            # Subtle tile joint line across tactile strip
            cv.hline(14, 18, y, cv.c("yellow", 2 + max(0, sh)))
        else:
            cv.set(14, y, cv.c("yellow", 3 + sh))
            cv.set(15, y, cv.c("yellow", 5 + sh))
            cv.set(16, y, cv.c("yellow", 3 + sh))
            cv.set(17, y, cv.c("yellow", 5 + sh))
            cv.set(18, y, cv.c("yellow", 2 + max(0, sh)))

    # Stainless threshold sill strip at y=30
    cv.hline(5, 13, 30, cv.c("steel", 3))
    cv.hline(19, 26, 30, cv.c("steel", 3))

    cv.save("jp-in-st-platform-door")


# ---------------------------------------------------------------------------
# 9. jp-in-stairwell-down-wood (32x48) — 내려가는 나무 계단 구멍(난간)
# ---------------------------------------------------------------------------
def make_stairwell_down_wood(R: dict) -> None:
    cv = Canvas(32, 48, R)

    # 1. North Wooden Balustrade (y=1..14) with transparent spaces between balusters!
    cv.hline(2, 29, 1, cv.c("wood", 1))
    cv.hline(2, 29, 2, cv.c("cedar", 6))   # 3/4 lit handrail top
    cv.hline(2, 29, 3, cv.c("cedar", 4))   # handrail front face
    cv.hline(5, 26, 4, cv.c("wood", 2))    # handrail underside

    # NW and NE corner wooden newel posts (x=1..4 and x=27..30, y=1..14)
    for px0, lit in ((1, True), (27, False)):
        cv.vline(px0, 2, 14, cv.c("wood", 1))
        cv.vline(px0 + 3, 2, 14, cv.c("darkwood", 0))
        cv.hline(px0 + 1, px0 + 2, 1, cv.c("wood", 1))
        cv.fill(px0 + 1, 2, px0 + 2, 3, cv.c("cedar", 6 if lit else 5))
        cv.fill(px0 + 1, 4, px0 + 2, 13, cv.c("cedar", 4 if lit else 3))
        cv.vline(px0 + 1, 4, 13, cv.c("cedar", 5 if lit else 4))
        cv.hline(px0 + 1, px0 + 2, 5, cv.c("wood", 3))

    # Mid horizontal tie rail (y=8)
    cv.hline(5, 26, 8, cv.c("cedar", 3))

    # 6 vertical wooden balusters (y=5..11), leaving transparent gaps between them!
    for bx in (6, 10, 14, 17, 21, 25):
        cv.vline(bx, 5, 11, cv.c("cedar", 5))
        cv.vline(bx + 1, 5, 11, cv.c("wood", 3))
        cv.set(bx, 5, cv.c("wood", 2))

    # North wooden floor curb (바닥 턱, x=2..29, y=12..14)
    cv.hline(4, 27, 12, cv.c("cedar", 5))
    cv.hline(4, 27, 13, cv.c("cedar", 4))
    cv.hline(4, 27, 14, cv.c("wood", 2))

    # 2. Stairwell Pit Interior (x=5..26, y=15..46)
    # (a) North exposed floor joist thickness & deep dark stairwell wall (북쪽 끝은 검은 구멍 벽, y=15..22)
    cv.hline(5, 26, 15, cv.c("wood", 2))
    cv.hline(5, 26, 16, cv.c("darkwood", 3))
    cv.fill(5, 17, 26, 22, cv.c("kuro", 0))
    cv.fill(10, 18, 25, 21, cv.c("darkwood", 0))
    cv.hline(11, 24, 22, cv.c("darkwood", 1))

    # (b) Descending wooden treads from South (y=44, top) down to North (y=23, deep shadow)
    steps = [
        (23, cv.c("darkwood", 2), cv.c("darkwood", 1), cv.c("kuro", 0),     cv.c("kuro", 0)),
        (26, cv.c("wood", 3),     cv.c("darkwood", 3), cv.c("darkwood", 0), cv.c("darkwood", 1)),
        (29, cv.c("wood", 4),     cv.c("wood", 3),     cv.c("darkwood", 1), cv.c("darkwood", 2)),
        (32, cv.c("cedar", 3),    cv.c("wood", 4),     cv.c("darkwood", 2), cv.c("wood", 2)),
        (35, cv.c("cedar", 4),    cv.c("cedar", 3),    cv.c("wood", 1),     cv.c("wood", 3)),
        (38, cv.c("cedar", 5),    cv.c("cedar", 4),    cv.c("wood", 2),     cv.c("wood", 4)),
        (41, cv.c("cedar", 6),    cv.c("cedar", 5),    cv.c("wood", 3),     cv.c("cedar", 3)),
    ]
    for idx, (yn, nose_c, tread_c, riser_c, sh_c) in enumerate(steps):
        cv.hline(5, 26, yn, nose_c)
        cv.hline(5, 26, yn + 1, tread_c)
        cv.hline(5, 26, yn + 2, riser_c)
        gx = 11 + (idx * 5) % 11
        cv.set(gx, yn + 1, sh_c)
        cv.set(gx + 1, yn + 1, nose_c)
        sh_w = max(2, 6 - idx // 2)
        for sx in range(5, 5 + sh_w):
            cv.set(sx, yn, sh_c)
            cv.set(sx, yn + 1, sh_c)

    # Top South threshold landing board (남쪽만 열린 입구, x=5..26, y=44..46)
    cv.hline(5, 26, 44, cv.c("cedar", 6))
    cv.hline(6, 25, 44, cv.c("floorwood", 5))
    cv.hline(5, 26, 45, cv.c("cedar", 5))
    cv.hline(5, 26, 46, cv.c("cedar", 4))
    cv.hline(4, 27, 47, cv.c("wood", 1))

    # Inner stairwell side stringer boards (x=5 and x=26, y=15..45)
    cv.vline(5, 15, 44, cv.c("darkwood", 2))
    cv.vline(26, 15, 44, cv.c("wood", 3))

    # 3. West & East Side Curbs + Balustrades with rhythmic side balusters (x=1..4 & x=27..30, y=14..37)
    for y in range(14, 38):
        is_spindle = (y - 14) % 4 in (1, 2)
        # West balustrade (x=1..4): continuous handrail at x=2 + side spindle/gap rhythm at x=3
        cv.set(1, y, cv.c("wood", 1))
        cv.set(2, y, cv.c("cedar", 6 if is_spindle else 5))
        cv.set(3, y, cv.c("cedar", 4) if is_spindle else cv.c("darkwood", 1))
        cv.set(4, y, cv.c("wood", 3 if is_spindle else 2))

        # East balustrade (x=27..30): side spindle/gap rhythm at x=28 + continuous handrail at x=29
        cv.set(27, y, cv.c("wood", 2 if is_spindle else 1))
        cv.set(28, y, cv.c("cedar", 4) if is_spindle else cv.c("darkwood", 1))
        cv.set(29, y, cv.c("cedar", 5 if is_spindle else 4))
        cv.set(30, y, cv.c("darkwood", 0))

    # SW and SE Terminating Wooden Newel Posts (x=1..4 and x=27..30, y=37..45)
    for px0, lit in ((1, True), (27, False)):
        cv.fill(px0, 37, px0 + 3, 45, cv.c("wood", 1))
        cv.fill(px0 + 1, 38, px0 + 2, 39, cv.c("cedar", 6 if lit else 5))
        cv.hline(px0 + 1, px0 + 2, 40, cv.c("wood", 3))
        cv.fill(px0 + 1, 41, px0 + 2, 44, cv.c("cedar", 4 if lit else 3))
        cv.vline(px0 + 1, 41, 44, cv.c("cedar", 5 if lit else 4))
        cv.hline(px0, px0 + 3, 45, cv.c("darkwood", 0))
    cv.vline(31, 40, 45, cv.c("pavement", 0))
    cv.set(4, 46, cv.c("wood", 1))
    cv.set(27, 46, cv.c("darkwood", 0))

    cv.save("jp-in-stairwell-down-wood")


# ---------------------------------------------------------------------------
# 10. jp-in-sx-timpani (16x16) — 팀파니
# ---------------------------------------------------------------------------
def make_timpani(R: dict) -> None:
    cv = Canvas(16, 16, R)
    leg = {
        ".": None,
        "s": cv.c("pavement", 0),   # grounded shadow
        "k": cv.c("steel", 0),      # dark steel leg/rim contour
        "d": cv.c("steel", 2),      # mid-dark steel counterhoop
        "m": cv.c("steel", 4),      # steel counterhoop / strut
        "M": cv.c("steel", 5),      # bright steel lug / rim glint
        "S": cv.c("steel", 6),      # specular chrome tension bolt
        "W": cv.c("white", 6),      # bright taut drumhead highlight
        "C": cv.c("cream", 6),      # warm calfskin/mylar membrane
        "c": cv.c("cream", 5),      # mid membrane tone
        "n": cv.c("cream", 3),      # subtle inner rim shading on membrane
        "b": cv.c("orange", 0),     # dark copper kettle contour
        "r": cv.c("orange", 1),     # deep copper core shadow
        "o": cv.c("orange", 2),     # rich copper mid-dark
        "O": cv.c("orange", 3),     # polished copper mid-bright
        "G": cv.c("orange", 4),     # copper belly highlight
        "H": cv.c("orange", 5),     # hot specular copper reflection
    }
    # 5px tall elliptical white drumhead + steel counterhoop w/ 4 T-bolts + rounded copper kettle + 3 struts/pedal
    rows = [
        "................",
        "....dMMMMMdd....",
        "..dMnWWCCCCmd...",
        "..mWWCCCCCCcmd..",
        ".SmWCCCCCCCccMS.",
        "..mCCCCCCCCccd..",
        "..dMmCCCCCCmMd..",
        "...bSmMMMMmSb...",
        "..bGHGOOOoorrb..",
        "..bGHOOOOoorrb..",
        "..mkbGOOOoOrbdk.",
        "..mk.bOOOOob.mk.",
        "..dk..boorb..dk.",
        "..ss..kMMdk..ss.",
        "...ssssMMkssss..",
        "......ssss......",
    ]
    cv.grid(rows, leg)
    cv.save("jp-in-sx-timpani")


def main() -> None:
    ramps = load_ramps()
    make_boarding_mark(ramps)
    make_door_line(ramps)
    make_tactile(ramps)
    make_tactile_dot(ramps)
    make_gate(ramps)
    make_sign_pole(ramps)
    make_kiosk(ramps)
    make_platform_door(ramps)
    make_stairwell_down_wood(ramps)
    make_timpani(ramps)
    print(f"Generated 10 sprites into {OUT_DIR}")


if __name__ == "__main__":
    main()
