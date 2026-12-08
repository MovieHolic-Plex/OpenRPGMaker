#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium generator for c02_b02 (싱크대·조리대·아일랜드 10종).

All colors strictly locked to harness/object-gen-v2/palettes/fable-city.json.
Binary alpha (0 or 255), 0 pure-black pixels, strict 3/4 orthographic projection.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
PREVIEW_PATH = Path(__file__).resolve().parent / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def save(self, name: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / f"{name}.png"
        self.im.save(out)
        return out


# --- Shared High-Craft Kitchen Detail Helpers ---

def draw_ground_shadow(cv: Canvas, x0: int, x1: int, y_base: int) -> None:
    """Grounded bottom-right contact shadow without angled iso side walls."""
    cv.hline(x0 + 1, min(cv.w - 1, x1 + 1), y_base, R["pavement"][0])
    if y_base + 1 < cv.h:
        cv.hline(x0 + 2, min(cv.w - 1, x1 + 1), y_base + 1, R["pavement"][1])
    # Subtle 1px floor-only right contact shadow on bottom 2 rows
    if x1 + 1 < cv.w:
        cv.set(x1 + 1, y_base - 1, R["pavement"][1])


def draw_oak_countertop(cv: Canvas, x0: int, y0: int, x1: int, y1: int, end_grain: bool = False) -> None:
    """Deep Class A warm butcher-block oak countertop (top plane y0..y1, front lip y1+1, thickness y1+2)."""
    out_c = R["wood"][1]
    cv.rect(x0, y0, x1, y1 + 2, out_c)
    # Interior top surface (y0+1 .. y1)
    for y in range(y0 + 1, y1 + 1):
        for x in range(x0 + 1, x1):
            if end_grain:
                blk = ((x - x0) // 3 + (y - y0) // 2) % 3
                tone = [R["cedar"][4], R["cedar"][5], R["floorwood"][4]][blk]
                if (x + y * 2) % 7 == 0:
                    tone = R["cedar"][3]
                elif y == y0 + 1 and (x % 4 != 0):
                    tone = R["cedar"][6]
            else:
                plank = (y - y0) % 3
                tone = [R["cedar"][5], R["cedar"][4], R["floorwood"][4]][plank]
                # Subtle wood grain streaks & plank joints
                if (x + plank * 5) % 11 == 0:
                    tone = R["cedar"][3]
                elif (x + plank * 3) % 9 == 0 and x < (x0 + x1) // 2 + 6:
                    tone = R["cedar"][6]
            # Top-left warm illumination bias
            if x == x0 + 1 and y < y1:
                tone = R["cedar"][6]
            cv.set(x, y, tone)
    # Back top highlight line inside dark outline
    cv.hline(x0 + 1, x1 - 1, y0 + 1, R["cedar"][6])
    # Crisp 1px bright front lip at y1 + 1
    cv.hline(x0 + 1, x1 - 1, y1 + 1, R["cedar"][6])
    cv.set(x0 + 1, y1 + 1, R["cream"][5])
    # 1px wood slab front thickness bevel at y1 + 2
    for x in range(x0 + 1, x1):
        c = R["wood"][4] if (x % 6 != 0) else R["wood"][3]
        cv.set(x, y1 + 2, c)


def draw_slate_countertop(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Deep Class A dark-slate stone countertop (top plane y0..y1, front bevel y1+1, slab face y1+2)."""
    cv.rect(x0, y0, x1, y1 + 2, R["kuro"][0])
    for y in range(y0 + 1, y1 + 1):
        for x in range(x0 + 1, x1):
            base = R["kuro"][3] if (x + y < (x0 + x1) // 2 + y0 + 4) else R["kuro"][2]
            if (x * 3 + y * 5) % 13 == 0:
                base = R["kuro"][4]
            elif (x * 7 + y * 3) % 17 == 0:
                base = R["ibushi"][2]
            cv.set(x, y, base)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, R["kuro"][4])
    # 1px crisp honed slate front bevel
    cv.hline(x0 + 1, x1 - 1, y1 + 1, R["kuro"][5])
    cv.hline(x0 + 2, (x0 + x1) // 2, y1 + 1, R["ibushi"][5])
    # 1px dark slate front edge
    cv.hline(x0 + 1, x1 - 1, y1 + 2, R["kuro"][1])


def draw_marble_countertop(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Luxury veined cream-white Calacatta marble countertop."""
    cv.rect(x0, y0, x1, y1 + 2, R["white"][0])
    for y in range(y0 + 1, y1 + 1):
        for x in range(x0 + 1, x1):
            c = R["white"][6] if (x - x0 + y - y0) < 22 else R["white"][5]
            # Delicate diagonal Calacatta veins
            v1 = (x - y * 2) % 14
            v2 = (x + y * 2) % 19
            if v1 in (0, 1) and (x + y) % 3 != 0:
                c = R["white"][3] if v1 == 0 else R["cream"][3]
            elif v2 == 0 and (x % 2 == 0):
                c = R["white"][4]
            cv.set(x, y, c)
    # 1px luminous bullnose front lip
    cv.hline(x0 + 1, x1 - 1, y1 + 1, R["white"][6])
    # 1px slab thickness with subtle vein continuity
    for x in range(x0 + 1, x1):
        c = R["white"][3] if (x % 7 != 0) else R["white"][2]
        cv.set(x, y1 + 2, c)


def draw_stainless_sink_bowl(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Recessed stainless basin with 3/4 inner north wall, metallic sheen, and drain."""
    # Outer rim shadow & bright lip
    cv.rect(x0, y0, x1, y1, R["steel"][1])
    cv.hline(x0 + 1, x1 - 1, y1, R["steel"][5])
    cv.vline(x1, y0 + 1, y1 - 1, R["steel"][4])
    # Inner vertical north wall (2px tall: y0+1..y0+2)
    for x in range(x0 + 1, x1):
        w1 = R["steel"][2] if x < (x0 + x1) // 2 else R["steel"][3]
        w2 = R["steel"][3] if x < (x0 + x1) // 2 else R["steel"][4]
        cv.set(x, y0 + 1, w1)
        cv.set(x, y0 + 2, w2)
    # Left inner wall shadow (1px)
    cv.vline(x0 + 1, y0 + 1, y1 - 1, R["steel"][2])
    # Overflow slot on north wall
    cx = (x0 + x1) // 2
    cv.hline(cx - 1, cx + 1, y0 + 1, R["steel"][0])
    # Recessed basin floor (y0+3 .. y1-1)
    for y in range(y0 + 3, y1):
        for x in range(x0 + 2, x1):
            t = R["steel"][4]
            if (x - x0) + (y - y0) > (x1 - x0) // 2 + 3:
                t = R["steel"][5]
            if x == x1 - 1 or y == y1 - 1:
                t = R["steel"][6]
            cv.set(x, y, t)
    # Center drain + water glint
    dy = (y0 + 3 + y1 - 1) // 2
    cv.rect(cx - 1, dy, cx + 1, dy + 1, R["steel"][2])
    cv.set(cx, dy, R["steel"][0])
    if x1 - x0 >= 10:
        cv.set(x0 + 3, y0 + 4, R["glass"][5])
        cv.set(x0 + 4, y0 + 4, R["glass"][6])


def draw_swan_faucet(cv: Canvas, cx: int, y_mount: int, tall: bool = False) -> None:
    """Curved chrome swan-neck kitchen faucet with mixer lever."""
    top_y = y_mount - (5 if tall else 4)
    # Base collar + mixer handle on right
    cv.rect(cx - 1, y_mount - 1, cx + 1, y_mount, R["steel"][2])
    cv.set(cx, y_mount - 1, R["steel"][5])
    cv.set(cx + 2, y_mount - 1, R["steel"][5])
    cv.set(cx + 2, y_mount, R["red"][3])
    cv.set(cx - 2, y_mount, R["blue"][3])
    # Vertical stem rising
    cv.vline(cx, top_y + 1, y_mount - 1, R["steel"][6])
    cv.vline(cx - 1, top_y + 1, y_mount - 1, R["steel"][3])
    # Graceful swan-neck arch curving forward/right over basin
    cv.hline(cx, cx + 2, top_y, R["steel"][6])
    cv.set(cx - 1, top_y + 1, R["steel"][4])
    cv.set(cx + 3, top_y + 1, R["steel"][5])
    cv.set(cx + 3, top_y + 2, R["steel"][4])
    cv.set(cx + 2, top_y + 1, R["steel"][2])
    # Aerator tip + tiny water droplet glint
    cv.set(cx + 3, top_y + 3, R["glass"][6])


def draw_chef_knife_horiz(cv: Canvas, x0: int, y0: int) -> None:
    """Crisp horizontal 9px French chef's knife (riveted darkwood handle + tapered steel blade)."""
    # Drop shadow on counter
    cv.hline(x0, x0 + 8, y0 + 2, R["wood"][1])
    # Riveted handle (3px)
    cv.hline(x0, x0 + 2, y0 + 1, R["darkwood"][1])
    cv.set(x0 + 1, y0 + 1, R["steel"][5])  # brass/steel rivet
    # Tapered gleaming blade (6px)
    cv.hline(x0 + 3, x0 + 8, y0, R["steel"][6])
    cv.hline(x0 + 3, x0 + 7, y0 + 1, R["steel"][4])
    cv.set(x0 + 3, y0 + 1, R["steel"][3])  # bolster


def draw_shaker_door(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp_name: str,
    handle_side: str = "right",
    brass_pull: bool = False,
) -> None:
    """Crisp 3/4 front shaker cabinet door with recessed inner panel & handle."""
    rmp = R[ramp_name]
    hi = rmp[min(len(rmp) - 1, 5)]
    mid = rmp[min(len(rmp) - 1, 4)]
    pan = rmp[min(len(rmp) - 1, 3)]
    sh = rmp[min(len(rmp) - 1, 1)]
    deep = rmp[0]

    # Door stile/rail frame
    cv.rect(x0, y0, x1, y1, mid)
    cv.hline(x0, x1, y0, hi)
    cv.vline(x0, y0, y1, hi)
    cv.hline(x0, x1, y1, sh)
    cv.vline(x1, y0, y1, sh)

    # Recessed center panel
    if x1 - x0 >= 5 and y1 - y0 >= 5:
        cv.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, pan)
        cv.hline(x0 + 2, x1 - 2, y0 + 2, sh)
        cv.vline(x0 + 2, y0 + 2, y1 - 2, sh)
        cv.hline(x0 + 3, x1 - 2, y1 - 2, hi)

    # Handle
    p_hi = R["yellow"][4] if brass_pull else R["steel"][5]
    p_sh = R["yellow"][1] if brass_pull else R["steel"][1]
    if handle_side == "top":
        hx0 = (x0 + x1) // 2 - 2
        hx1 = hx0 + 4
        cv.hline(hx0, hx1, y0 + 2, p_hi)
        cv.hline(hx0, hx1, y0 + 3, p_sh)
    else:
        hx = x1 - 1 if handle_side == "right" else x0 + 1
        hy0 = y0 + 2
        cv.vline(hx, hy0, hy0 + 3, p_hi)
        cv.set(hx, hy0 + 4, p_sh)
    _ = deep


# --- 10 Sprite Generators ---

def gen_01_sink_counter_oak() -> None:
    """mo2k-c02-sink-counter-oak (3x2 = 48x32, Class A):
    Modern kitchen sink counter with deep stainless basin, swan-neck faucet,
    dish soap bottle, and white shaker cabinets below.
    """
    cv = Canvas(48, 32)
    x0, x1 = 2, 45

    # Subtle shaded ceramic rear backsplash lip (y=4..5)
    cv.rect(x0, 4, x1, 5, R["coolwhite"][1])
    cv.hline(x0 + 1, x1 - 1, 4, R["white"][5])
    cv.hline(x0 + 1, 20, 4, R["white"][6])
    cv.hline(x0 + 1, x1 - 1, 5, R["coolwhite"][3])

    # Deep 9px oak countertop (y=5..13, lip y=14, thickness y=15)
    draw_oak_countertop(cv, x0, 5, x1, 13, end_grain=False)

    # Recessed stainless steel basin (x=15..32, y=7..13)
    draw_stainless_sink_bowl(cv, 15, 7, 32, 13)

    # Curved chrome swan-neck faucet mounted at x=22, y=6
    draw_swan_faucet(cv, 22, 6, tall=True)

    # Left counter prop: folded waffle dish cloth with crisp stripe
    cv.rect(5, 8, 11, 12, R["teal"][2])
    cv.rect(5, 8, 10, 11, R["teal"][4])
    cv.hline(5, 10, 8, R["teal"][5])
    cv.hline(5, 10, 10, R["white"][5])

    # Right counter props: dish soap pump bottle + yellow scrub sponge
    cv.rect(35, 5, 38, 11, R["green"][1])
    cv.rect(35, 6, 37, 10, R["green"][4])
    cv.vline(35, 6, 9, R["green"][5])
    cv.rect(36, 7, 37, 9, R["white"][5])  # label
    cv.vline(36, 3, 5, R["white"][5])      # pump neck
    cv.hline(34, 37, 3, R["white"][6])     # pump spout pointing toward sink
    # Sponge (x=40..43, y=9..12)
    cv.rect(40, 9, 43, 10, R["yellow"][5])
    cv.hline(40, 43, 11, R["green"][3])
    cv.hline(40, 43, 12, R["wood"][2])

    # Cabinet lower body (strictly vertical edges x=2..45, y=16..29)
    cv.rect(x0, 16, x1, 29, R["white"][0])
    # 1px deep eave shadow under oak overhang
    cv.hline(x0 + 1, x1 - 1, 16, R["coolwhite"][0])

    # 3 crisp white shaker cabinet doors
    draw_shaker_door(cv, 3, 17, 15, 27, "white", handle_side="right")
    draw_shaker_door(cv, 17, 17, 30, 27, "white", handle_side="right")
    draw_shaker_door(cv, 32, 17, 44, 27, "white", handle_side="left")

    # Recessed dark toe-kick (y=28..29) & grounded floor shadow (y=30..31)
    cv.rect(x0 + 1, 28, x1 - 1, 29, R["steel"][1])
    cv.hline(x0 + 1, x1 - 1, 28, R["steel"][0])
    draw_ground_shadow(cv, x0, x1, 30)

    cv.save("mo2k-c02-sink-counter-oak")


def gen_02_sink_double_bowl() -> None:
    """mo2k-c02-sink-double-bowl (4x2 = 64x32, Class A):
    Wide dark-slate kitchen counter with dual stainless sink bowls,
    drying rack with plates, and clean under-sink doors.
    """
    cv = Canvas(64, 32)
    x0, x1 = 2, 61

    # Slate rear backsplash (y=4..5)
    cv.rect(x0, 4, x1, 5, R["kuro"][0])
    cv.hline(x0 + 1, x1 - 1, 4, R["kuro"][4])
    cv.hline(x0 + 1, x1 - 1, 5, R["kuro"][2])

    # Deep 9px dark-slate countertop (y=5..13, bevel y=14, edge y=15)
    draw_slate_countertop(cv, x0, 5, x1, 13)

    # Dual stainless sink bowls (left: 15..27, right: 29..42, divider at 28)
    draw_stainless_sink_bowl(cv, 15, 7, 27, 13)
    draw_stainless_sink_bowl(cv, 29, 7, 42, 13)
    cv.vline(28, 7, 13, R["steel"][4])
    cv.set(28, 7, R["steel"][2])

    # High-arc chrome commercial faucet centered at x=28, y=6
    draw_swan_faucet(cv, 28, 6, tall=True)

    # Left counter: folded cream towel + distinct bottle soap dispenser
    cv.rect(4, 8, 9, 12, R["cream"][2])
    cv.rect(4, 8, 8, 11, R["cream"][5])
    cv.hline(4, 8, 9, R["red"][3])
    # Soap bottle with pump spout pointing toward left bowl
    cv.rect(11, 6, 13, 10, R["teal"][3])
    cv.vline(11, 6, 9, R["teal"][5])
    cv.set(12, 5, R["steel"][5])
    cv.hline(12, 14, 4, R["steel"][6])

    # Right counter (x=45..59): stainless wire drying rack with rounded plates & red mug
    cv.rect(45, 7, 59, 12, R["steel"][2])
    cv.hline(45, 59, 12, R["steel"][4])
    # 4 upright rounded ceramic plates standing in slots (y=3..11)
    for px in (46, 49, 52, 55):
        cv.vline(px, 4, 10, R["white"][6])
        cv.set(px + 1, 3, R["white"][5])
        cv.vline(px + 1, 4, 11, R["coolwhite"][3])
        cv.set(px, 5, R["tile"][4])
        cv.set(px, 9, R["tile"][4])
    # Bright red mug on front-right corner of drying rack
    cv.rect(56, 8, 58, 11, R["red"][4])
    cv.vline(56, 8, 10, R["red"][5])
    # Wire front rail across plates
    cv.hline(45, 55, 8, R["steel"][5])
    cv.vline(45, 6, 12, R["steel"][4])
    cv.vline(59, 6, 12, R["steel"][3])

    # Under-sink cabinet body (x=2..61, y=16..29)
    cv.rect(x0, 16, x1, 29, R["coolwhite"][0])
    cv.hline(x0 + 1, x1 - 1, 16, R["steel"][1])  # eave shadow

    # 4 clean coolwhite shaker doors
    draw_shaker_door(cv, 3, 17, 16, 27, "coolwhite", handle_side="top")
    draw_shaker_door(cv, 18, 17, 30, 27, "coolwhite", handle_side="right")
    draw_shaker_door(cv, 32, 17, 45, 27, "coolwhite", handle_side="left")
    draw_shaker_door(cv, 47, 17, 60, 27, "coolwhite", handle_side="top")

    # Recessed dark slate toe-kick (y=28..29) & floor shadow
    cv.rect(x0 + 1, 28, x1 - 1, 29, R["kuro"][1])
    cv.hline(x0 + 1, x1 - 1, 28, R["kuro"][0])
    draw_ground_shadow(cv, x0, x1, 30)

    cv.save("mo2k-c02-sink-double-bowl")


def gen_03_island_marble_3x2() -> None:
    """mo2k-c02-island-marble-3x2 (3x2 = 48x32, Class A):
    Luxury kitchen island with thick veined cream-marble 8px top,
    wooden cutting board, chef knife, herb pot, and navy base.
    """
    cv = Canvas(48, 32)
    # Thick veined cream-marble island top with 1px luxury overhang (x=2..45, y=4..12)
    draw_marble_countertop(cv, 2, 4, 45, 12)

    # Prop 1 (left, x=6..12): terracotta pot with lush green basil herb bush
    cv.hline(7, 12, 11, R["white"][2])  # shadow on marble
    cv.rect(7, 7, 11, 10, R["brick"][2])
    cv.rect(7, 7, 10, 10, R["brick"][4])
    cv.hline(6, 12, 7, R["brick"][5])
    cv.set(12, 7, R["brick"][3])
    leaves = [
        (7, 5, 3), (8, 4, 5), (9, 3, 5), (10, 4, 4), (11, 5, 3),
        (6, 5, 4), (8, 2, 6), (10, 3, 5), (9, 5, 2), (7, 3, 5),
        (11, 4, 4), (9, 6, 3), (8, 6, 4),
    ]
    for lx, ly, li in leaves:
        cv.set(lx, ly, R["foliage"][li])

    # Prop 2 (center, x=15..32, y=6..11): warm walnut cutting board + veggies + horizontal chef knife
    cv.rect(15, 6, 28, 11, R["wood"][1])
    cv.rect(16, 6, 27, 10, R["wood"][5])
    cv.hline(16, 27, 6, R["cedar"][5])
    cv.hline(16, 27, 10, R["wood"][3])
    # Sliced red tomatoes & chopped green herbs on board
    cv.rect(18, 7, 20, 8, R["red"][3])
    cv.set(18, 7, R["red"][5])
    cv.set(21, 8, R["red"][4])
    cv.set(24, 7, R["foliage"][4])
    cv.set(25, 7, R["foliage"][5])
    cv.set(23, 8, R["foliage"][3])
    # Distinct horizontal French chef knife resting across lower-right of cutting board (x=25..33, y=9..11)
    draw_chef_knife_horiz(cv, 25, 9)

    # Prop 3 (right, x=36..42): golden olive oil glass cruet & salt grinder
    cv.rect(37, 6, 39, 10, R["straw"][3])
    cv.vline(37, 6, 9, R["yellow"][4])
    cv.set(38, 5, R["glass"][5])
    cv.set(38, 4, R["wood"][4])  # cork
    cv.rect(41, 7, 42, 10, R["white"][4])
    cv.set(41, 6, R["steel"][5])

    # Navy island base (strictly vertical edges x=3..44, y=15..29)
    bx0, bx1 = 3, 44
    cv.rect(bx0, 15, bx1, 29, R["navy"][0])
    cv.hline(bx0 + 1, bx1 - 1, 15, R["navy"][0])

    # 3 luxury navy shaker panels with warm brass pulls
    draw_shaker_door(cv, 4, 16, 16, 27, "navy", handle_side="top", brass_pull=True)
    draw_shaker_door(cv, 18, 16, 29, 27, "navy", handle_side="top", brass_pull=True)
    draw_shaker_door(cv, 31, 16, 43, 27, "navy", handle_side="top", brass_pull=True)

    # Dark navy plinth & grounded floor shadow
    cv.rect(bx0 + 1, 28, bx1 - 1, 29, R["navy"][0])
    cv.hline(bx0 + 2, bx1 - 2, 28, R["navy"][1])
    draw_ground_shadow(cv, bx0, bx1, 30)

    cv.save("mo2k-c02-island-marble-3x2")


def draw_bar_stool(cv: Canvas, cx: int, y_top: int) -> None:
    """3/4 industrial black-steel & saddle-oak bar stool (5px seat top + offset legs)."""
    sx0, sx1 = cx - 5, cx + 4
    # 4px deep 3/4 horizontal wooden/leather seat top (y_top .. y_top+3) + 1px front lip + 1px underside
    cv.rect(sx0, y_top, sx1, y_top + 4, R["wood"][0])
    cv.rect(sx0 + 1, y_top + 1, sx1 - 1, y_top + 3, R["cha"][5])
    cv.hline(sx0 + 1, sx1 - 1, y_top + 1, R["cha"][6])
    cv.hline(sx0 + 1, sx1 - 1, y_top + 3, R["cha"][6])  # bright front rim
    cv.hline(sx0 + 1, sx1 - 1, y_top + 4, R["cha"][3])  # seat front thickness

    # Back legs (tucked inward & slightly darker, stopping 2px higher)
    cv.vline(sx0 + 2, y_top + 5, 28, R["kuro"][1])
    cv.vline(sx1 - 2, y_top + 5, 28, R["kuro"][1])

    # Front black-steel legs (outer, highlighted on left edge, reaching y=30)
    cv.vline(sx0 + 1, y_top + 5, 30, R["kuro"][3])
    cv.vline(sx0, y_top + 5, 30, R["kuro"][1])
    cv.vline(sx1 - 1, y_top + 5, 30, R["kuro"][2])
    cv.vline(sx1, y_top + 5, 30, R["kuro"][0])
    # Ground contact shadow pads under front stool legs
    cv.hline(sx0, sx0 + 2, 31, R["pavement"][0])
    cv.hline(sx1 - 1, sx1 + 1, 31, R["pavement"][0])

    # Horizontal steel footrest stretcher bar
    cv.hline(sx0 + 1, sx1 - 1, 26, R["steel"][3])
    cv.hline(sx0 + 1, sx1 - 1, 27, R["kuro"][0])


def gen_04_island_bar_stools() -> None:
    """mo2k-c02-island-bar-stools (4x2 = 64x32, Class A):
    Long oak-top kitchen breakfast island with 3 matching black-steel
    bar stools tucked in front and fruit bowl on top.
    """
    cv = Canvas(64, 32)
    # Long 9px oak breakfast island top (x=2..61, y=4..12, lip y=13, slab y=14)
    draw_oak_countertop(cv, 2, 4, 61, 12, end_grain=False)

    # Prop 1 (center-left, x=17..29): tapered ceramic fruit bowl piled with colorful fruit
    cv.hline(19, 27, 11, R["wood"][2])  # rounded contact shadow on oak
    cv.hline(19, 27, 10, R["white"][3])
    cv.rect(18, 8, 28, 9, R["white"][5])
    cv.set(28, 8, R["white"][3])
    cv.set(28, 9, R["white"][2])
    cv.hline(17, 29, 7, R["white"][6])
    # Apples, oranges, banana, grapes
    cv.rect(19, 4, 21, 6, R["red"][4])
    cv.set(19, 4, R["red"][5])
    cv.rect(22, 4, 24, 6, R["orange"][4])
    cv.set(23, 4, R["orange"][5])
    cv.hline(24, 27, 5, R["yellow"][5])
    cv.hline(25, 28, 6, R["yellow"][4])
    cv.set(21, 3, R["foliage"][4])
    cv.set(22, 3, R["foliage"][5])

    # Prop 2 (left, x=6..12): wooden pepper & salt mills
    cv.rect(7, 4, 8, 10, R["darkwood"][3])
    cv.set(7, 3, R["steel"][5])
    cv.rect(10, 5, 11, 10, R["white"][5])
    cv.set(10, 4, R["steel"][5])

    # Prop 3 (right, x=39..58): tapered coffee carafe + two mugs + croissant plate
    cv.rect(40, 5, 44, 10, R["white"][4])
    cv.rect(40, 5, 43, 9, R["white"][6])
    cv.hline(41, 43, 4, R["kuro"][2])
    cv.set(39, 5, R["white"][6])       # pour spout
    cv.vline(45, 5, 8, R["kuro"][2])   # carafe handle
    # Mugs
    cv.rect(48, 7, 50, 10, R["teal"][4])
    cv.set(49, 7, R["white"][6])
    cv.rect(52, 6, 54, 9, R["cream"][5])
    cv.set(53, 6, R["wood"][3])        # coffee inside
    # Small pastry plate with golden croissant
    cv.hline(56, 59, 10, R["white"][6])
    cv.hline(57, 58, 9, R["orange"][4])

    # Island cabinet body behind stools (strictly vertical x=3..60, y=15..29)
    bx0, bx1 = 3, 60
    cv.rect(bx0, 15, bx1, 29, R["kinari"][0])
    cv.rect(bx0 + 1, 15, bx1 - 1, 17, R["stone"][0])
    cv.rect(bx0 + 1, 18, bx1 - 1, 27, R["kinari"][3])
    for gx in (4, 22, 41, 59):
        cv.vline(gx, 18, 27, R["kinari"][1])
        if gx + 1 < bx1:
            cv.vline(gx + 1, 18, 27, R["kinari"][4])
    cv.rect(bx0 + 1, 28, bx1 - 1, 29, R["wood"][1])
    draw_ground_shadow(cv, bx0, bx1, 30)

    # 3 matching black-steel & wood bar stools neatly tucked in front (y=16..30)
    for scx in (13, 32, 51):
        draw_bar_stool(cv, scx, 16)

    cv.save("mo2k-c02-island-bar-stools")


def gen_05_prep_counter_wood() -> None:
    """mo2k-c02-prep-counter-wood (2x2 = 32x32, Class A):
    Warm butcher-block kitchen prep counter with fresh chopped carrots,
    ceramic mixing bowl, and lower drawer storage.
    """
    cv = Canvas(32, 32)
    x0, x1 = 2, 29

    # Thick end-grain butcher-block oak countertop (y=4..12, lip y=13, face y=14)
    draw_oak_countertop(cv, x0, 4, x1, 12, end_grain=True)

    # Dark slate / pale maple prep board insert on left (x=4..16, y=6..11) so chopped carrots pop crisply!
    cv.rect(4, 6, 16, 11, R["wood"][1])
    cv.rect(5, 6, 15, 10, R["cream"][5])
    cv.hline(5, 15, 6, R["cream"][6])

    # Fresh bright chopped carrots + leafy green tops on prep board
    for gx, gy, gi in [(5, 7, 3), (6, 7, 5), (6, 8, 4), (5, 8, 2)]:
        cv.set(gx, gy, R["foliage"][gi])
    # Whole carrot tip + sliced bright orange carrot coins
    cv.hline(7, 9, 7, R["orange"][4])
    cv.set(8, 7, R["orange"][5])
    for cx, cy in ((11, 7), (13, 7), (10, 9), (12, 8), (14, 9)):
        cv.set(cx, cy, R["orange"][4])
        cv.set(cx, cy + 1, R["orange"][2])  # crisp 1px slice shadow
    cv.set(11, 7, R["orange"][5])
    cv.set(12, 8, R["orange"][5])

    # Horizontal santoku chef knife resting at front of board (x=7..15, y=10..12)
    draw_chef_knife_horiz(cv, 7, 10)

    # Right side (x=18..27, y=2..11): rounded cream-and-blue ceramic mixing bowl + steel whisk
    cv.hline(20, 25, 11, R["wood"][2])  # rounded shadow
    cv.hline(19, 26, 10, R["white"][3])
    cv.rect(18, 6, 27, 9, R["white"][5])
    cv.vline(27, 6, 9, R["white"][3])
    cv.hline(18, 27, 8, R["blue"][3])   # classic blue mixing bowl stripe
    # Elliptical 3/4 rim & golden egg batter inside
    cv.hline(19, 26, 4, R["white"][6])
    cv.hline(18, 27, 5, R["white"][6])
    cv.hline(19, 26, 5, R["yellow"][4])
    cv.hline(20, 24, 5, R["yellow"][5])
    cv.hline(19, 26, 6, R["white"][6])
    # Whisk loop sticking out top-right
    cv.set(25, 4, R["steel"][4])
    cv.set(26, 3, R["steel"][6])
    cv.set(27, 2, R["steel"][4])
    cv.set(26, 2, R["steel"][5])

    # Lower 3-drawer cream storage cabinet (strictly vertical x=2..29, y=15..29)
    cv.rect(x0, 15, x1, 29, R["cream"][0])
    cv.hline(x0 + 1, x1 - 1, 15, R["wood"][1])  # eave shadow

    for dy0, dy1 in ((16, 19), (20, 23), (24, 27)):
        cv.rect(3, dy0, 28, dy1, R["cream"][4])
        cv.hline(3, 28, dy0, R["cream"][6])
        cv.hline(3, 28, dy1, R["cream"][1])
        for px in (8, 21):
            cv.hline(px, px + 2, dy0 + 1, R["kuro"][2])
            cv.set(px + 1, dy0 + 2, R["cream"][2])

    cv.rect(x0 + 1, 28, x1 - 1, 29, R["wood"][1])
    draw_ground_shadow(cv, x0, x1, 30)

    cv.save("mo2k-c02-prep-counter-wood")


def gen_06_counter_corner_l() -> None:
    """mo2k-c02-counter-corner-l (2x2 = 32x32, Class A):
    Modular white-and-walnut L-corner kitchen base cabinet with toaster
    and ceramic utensil crock on top.
    """
    cv = Canvas(32, 32)

    # 1) Back right recessed cabinet body (x=14..29, y=14..25)
    cv.rect(14, 14, 29, 25, R["white"][0])
    cv.hline(15, 28, 14, R["coolwhite"][0])
    draw_shaker_door(cv, 16, 15, 28, 23, "white", handle_side="left")
    cv.rect(15, 24, 28, 25, R["steel"][1])
    draw_ground_shadow(cv, 14, 29, 26)

    # 2) Left forward L-return cabinet body (x=2..14, y=20..29)
    cv.rect(2, 20, 14, 29, R["white"][0])
    cv.hline(3, 13, 20, R["coolwhite"][0])
    draw_shaker_door(cv, 3, 21, 13, 27, "white", handle_side="right")
    cv.rect(3, 28, 13, 29, R["steel"][1])
    cv.vline(15, 14, 25, R["coolwhite"][1])
    draw_ground_shadow(cv, 2, 14, 30)

    # 3) Rich walnut L-shaped countertop on top
    cv.rect(2, 4, 29, 13, R["darkwood"][0])
    cv.rect(2, 11, 14, 19, R["darkwood"][0])
    for y in range(5, 18):
        max_x = 28 if y <= 11 else 13
        for x in range(3, max_x + 1):
            c = R["wood"][4] if (y % 2 == 0) else R["darkwood"][5]
            if (x + y * 3) % 8 == 0:
                c = R["darkwood"][3]
            elif (x + y) < 16:
                c = R["wood"][5]
            cv.set(x, y, c)
    cv.hline(3, 28, 5, R["wood"][6])
    cv.vline(3, 5, 17, R["wood"][6])
    cv.hline(15, 28, 12, R["wood"][6])
    cv.hline(15, 28, 13, R["darkwood"][3])
    cv.hline(3, 13, 18, R["wood"][6])
    cv.hline(3, 13, 19, R["darkwood"][3])

    # Prop 1 (back-right, x=18..26, y=2..10): rounded retro cream 2-slot toaster with golden toast
    cv.hline(18, 26, 10, R["darkwood"][2])
    cv.rect(18, 5, 26, 9, R["cream"][2])
    cv.rect(18, 5, 25, 9, R["cream"][5])
    cv.hline(19, 25, 4, R["steel"][5])  # rounded top corners (19..25 instead of 18..26)
    cv.set(20, 7, R["steel"][3])        # retro chrome dial
    cv.set(21, 7, R["red"][4])          # indicator light
    # Two golden toast slices peeking out at y=2..3
    cv.rect(19, 2, 21, 3, R["orange"][4])
    cv.set(20, 2, R["yellow"][5])
    cv.rect(23, 2, 25, 3, R["orange"][5])
    cv.set(24, 2, R["yellow"][5])
    cv.set(26, 6, R["steel"][5])        # side lever

    # Prop 2 (corner x=6..10, y=1..10): rounded ceramic utensil crock with spoon, whisk, spatula
    cv.hline(7, 9, 10, R["teal"][2])
    cv.rect(6, 5, 10, 9, R["teal"][2])
    cv.rect(6, 5, 9, 9, R["teal"][4])
    cv.hline(6, 10, 5, R["white"][5])
    # Distinct utensil heads
    cv.vline(6, 2, 4, R["cedar"][5])
    cv.rect(5, 1, 6, 2, R["cedar"][6])  # wooden spoon oval head
    cv.vline(8, 2, 4, R["steel"][5])
    cv.set(8, 1, R["steel"][6])         # whisk tip
    cv.vline(10, 2, 4, R["kuro"][2])
    cv.rect(10, 1, 11, 2, R["kuro"][3]) # silicone spatula head

    # Prop 3 (left forward wing x=6..10, y=12..16): small terracotta coffee canister
    cv.rect(6, 12, 9, 16, R["brick"][3])
    cv.rect(6, 13, 8, 16, R["brick"][5])
    cv.hline(6, 9, 12, R["yellow"][4])

    cv.save("mo2k-c02-counter-corner-l")


def gen_07_butcher_block_cart() -> None:
    """mo2k-c02-butcher-block-cart (2x2 = 32x32, Class C):
    Rolling thick-oak butcher-block kitchen island cart with towel bar,
    slatted wine shelf, and metal casters.
    """
    cv = Canvas(32, 32)
    x0, x1 = 5, 28

    # Side towel bar on left (x=1..4, y=8..19) with hanging red-striped dish towel
    cv.hline(1, 4, 8, R["steel"][5])
    cv.set(1, 9, R["steel"][3])
    cv.rect(2, 9, 4, 18, R["white"][4])
    cv.vline(2, 9, 18, R["white"][6])
    cv.hline(2, 4, 12, R["red"][4])
    cv.hline(2, 4, 16, R["red"][4])

    # Thick butcher-block top (x=5..28, y=4..10 top plane + 3px thick end-grain slab y=11..13)
    draw_oak_countertop(cv, x0, 4, x1, 10, end_grain=True)
    cv.rect(x0, 11, x1, 13, R["wood"][1])
    for y in (11, 12):
        for x in range(x0 + 1, x1):
            blk = ((x - x0) // 2 + y) % 3
            c = [R["cedar"][5], R["cedar"][3], R["floorwood"][4]][blk]
            if y == 11 and blk == 0:
                c = R["cedar"][6]
            cv.set(x, y, c)

    # Top surface props: dark navy ceramic bowl with bright yellow lemons & pepper mill
    cv.hline(9, 14, 9, R["wood"][2])
    cv.hline(9, 14, 8, R["navy"][2])
    cv.rect(8, 6, 15, 7, R["navy"][3])
    # Bright yellow lemons + green leaf popping against navy bowl!
    cv.rect(9, 5, 11, 6, R["yellow"][5])
    cv.rect(12, 5, 14, 6, R["yellow"][4])
    cv.set(12, 5, R["yellow"][5])
    cv.set(11, 4, R["foliage"][5])
    # Tall walnut pepper mill on right
    cv.rect(21, 3, 22, 8, R["darkwood"][3])
    cv.vline(21, 3, 8, R["wood"][5])
    cv.set(21, 2, R["steel"][6])

    # Slim under-top utility drawer (y=14..16)
    cv.rect(x0 + 1, 14, x1 - 1, 16, R["wood"][3])
    cv.hline(x0 + 1, x1 - 1, 14, R["wood"][1])
    cv.hline(15, 18, 15, R["steel"][5])

    # Open Class C lower frame: back legs FIRST (darker, shorter y=17..25)
    cv.rect(7, 17, 8, 25, R["wood"][1])
    cv.rect(25, 17, 26, 25, R["wood"][1])
    for wx in (7, 25):
        cv.rect(wx, 26, wx + 1, 27, R["kuro"][1])
        cv.set(wx, 25, R["steel"][3])

    # Slatted lower wine shelf (y=20..25, open air above y=17..20!)
    cv.rect(6, 21, 27, 25, R["wood"][1])
    for sy in (21, 23, 25):
        cv.hline(7, 26, sy, R["cedar"][4] if sy == 21 else R["wood"][4])
    # 3 wine bottles lying horizontally on the slatted shelf
    for bx in (9, 13, 17):
        cv.rect(bx, 19, bx + 2, 23, R["foliage"][1])
        cv.vline(bx, 19, 22, R["foliage"][3])
        cv.set(bx + 1, 22, R["red"][4])     # foil capsule
        cv.set(bx + 1, 23, R["cream"][5])   # cork end
    # Folded linen stack on right side of shelf (x=21..24)
    cv.rect(21, 19, 24, 23, R["cream"][4])
    cv.hline(21, 24, 19, R["white"][6])
    cv.hline(21, 24, 21, R["blue"][4])

    # Front oak corner posts (brighter, reaching down to y=27)
    cv.rect(5, 14, 6, 27, R["wood"][2])
    cv.vline(5, 14, 27, R["cedar"][5])
    cv.rect(27, 14, 28, 27, R["wood"][1])
    cv.vline(27, 14, 27, R["cedar"][4])

    # Front metal swivel caster wheels (y=28..30) + grounded contact shadow
    for wx in (5, 27):
        cv.hline(wx, wx + 1, 28, R["steel"][5])
        cv.rect(wx, 29, wx + 1, 30, R["kuro"][1])
        cv.set(wx, 29, R["kuro"][3])
        cv.hline(wx, min(31, wx + 2), 31, R["pavement"][1])
    cv.hline(8, 26, 30, R["pavement"][1])

    cv.save("mo2k-c02-butcher-block-cart")


def gen_08_dish_rack_counter() -> None:
    """mo2k-c02-dish-rack-counter (2x2 = 32x32, Class A):
    Compact kitchen counter topped with a 2-tier stainless dish drying rack
    loaded with clean white plates and mugs.
    """
    cv = Canvas(32, 32)
    x0, x1 = 2, 29

    # 8px horizontal cool-white quartz countertop (y=7..13, lip y=14, thickness y=15)
    cv.rect(x0, 7, x1, 15, R["coolwhite"][0])
    cv.rect(x0 + 1, 8, x1 - 1, 13, R["white"][5])
    cv.hline(x0 + 1, x1 - 1, 8, R["white"][6])
    cv.hline(x0 + 1, x1 - 1, 14, R["white"][6])       # bright front lip
    cv.hline(x0 + 1, x1 - 1, 15, R["coolwhite"][2])   # slab edge

    # Dark drain mat under dish rack (x=4..27, y=10..13)
    cv.rect(4, 10, 27, 13, R["steel"][2])
    cv.hline(5, 26, 12, R["glass"][4])

    # Lower tier colorful mugs (y=8..11)
    mugs = [
        (6, R["red"][4], R["red"][5]),
        (10, R["teal"][4], R["teal"][5]),
        (14, R["yellow"][4], R["yellow"][5]),
        (18, R["blue"][4], R["blue"][5]),
    ]
    for mx, mc, mh in mugs:
        cv.rect(mx, 8, mx + 2, 11, mc)
        cv.vline(mx, 8, 10, mh)

    # Upper tier: 6 rounded white ceramic plates standing upright (y=1..7)
    for px in (6, 9, 12, 15, 18, 21):
        cv.vline(px, 2, 7, R["white"][6])
        cv.set(px + 1, 1, R["white"][5])
        cv.vline(px + 1, 2, 7, R["coolwhite"][3])
        cv.set(px, 3, R["tile"][5])

    # Side cutlery caddy on right (x=23..26, y=5..12) with utensils
    cv.rect(23, 7, 26, 12, R["steel"][3])
    cv.vline(23, 7, 12, R["steel"][5])
    cv.vline(24, 4, 6, R["steel"][6])   # fork
    cv.vline(25, 3, 6, R["cedar"][5])   # wooden chopsticks
    cv.set(26, 5, R["steel"][5])        # spoon

    # Stainless wire side A-frames & horizontal rails
    cv.vline(4, 3, 13, R["steel"][5])
    cv.vline(5, 3, 7, R["steel"][2])
    cv.vline(27, 3, 13, R["steel"][4])
    cv.hline(4, 23, 5, R["steel"][5])
    cv.hline(4, 27, 10, R["steel"][5])

    # Lower 2-door white modern base cabinet (y=16..29)
    cv.rect(x0, 16, x1, 29, R["coolwhite"][0])
    cv.hline(x0 + 1, x1 - 1, 16, R["coolwhite"][1])
    draw_shaker_door(cv, 3, 17, 15, 27, "white", handle_side="right")
    draw_shaker_door(cv, 17, 17, 28, 27, "white", handle_side="left")

    cv.rect(x0 + 1, 28, x1 - 1, 29, R["steel"][1])
    draw_ground_shadow(cv, x0, x1, 30)

    cv.save("mo2k-c02-dish-rack-counter")


def gen_09_kitchen_peninsula() -> None:
    """mo2k-c02-kitchen-peninsula (3x2 = 48x32, Class A):
    Modern slate-and-oak kitchen peninsula counter with pendant snack tray,
    olive oil bottles, and wine glasses.
    """
    cv = Canvas(48, 32)
    x0, x1 = 2, 45

    # Deep 9px dark-slate peninsula top (y=5..13, bevel y=14, edge y=15)
    draw_slate_countertop(cv, x0, 5, x1, 13)

    # Prop 1 (left, x=5..13): tall emerald olive oil bottle + dark balsamic bottle
    cv.rect(6, 4, 8, 11, R["foliage"][1])
    cv.vline(6, 4, 10, R["foliage"][4])
    cv.set(7, 7, R["yellow"][4])
    cv.vline(7, 2, 3, R["foliage"][3])
    cv.set(7, 1, R["cedar"][5])
    cv.rect(10, 6, 12, 11, R["maple"][1])
    cv.vline(10, 6, 10, R["maple"][3])
    cv.set(11, 8, R["cream"][5])
    cv.set(11, 5, R["red"][4])

    # Prop 2 (center, x=15..30, y=6..12): oak snack/charcuterie tray with cheese, berries, olives
    cv.rect(15, 7, 30, 12, R["wood"][1])
    cv.rect(16, 7, 29, 11, R["cedar"][4])
    cv.hline(16, 29, 7, R["cedar"][6])
    cv.rect(17, 8, 20, 10, R["yellow"][4])
    cv.hline(17, 19, 8, R["yellow"][5])
    cv.rect(22, 8, 24, 10, R["red"][3])
    cv.set(22, 8, R["red"][5])
    cv.rect(26, 8, 28, 10, R["white"][5])   # small olive ramekin on tray
    cv.set(27, 9, R["foliage"][4])

    # Prop 3 (right, x=33..43): two stemmed crystal wine glasses with ruby wine
    for gx in (34, 39):
        cv.hline(gx, gx + 2, 12, R["kuro"][1])  # base shadow on slate
        cv.hline(gx, gx + 2, 4, R["glass"][6])  # bright crystal rim
        cv.rect(gx, 5, gx + 2, 7, R["glass"][4])
        cv.set(gx, 5, R["glass"][6])
        cv.hline(gx, gx + 2, 6, R["maple"][3])  # ruby wine level
        cv.set(gx + 1, 7, R["maple"][2])
        cv.vline(gx + 1, 8, 10, R["glass"][5])
        cv.hline(gx, gx + 2, 11, R["glass"][6])

    # Peninsula lower body: dark slate waterfall frame + fluted vertical warm oak slats + lit bar niche
    cv.rect(x0, 16, x1, 29, R["kuro"][0])
    cv.hline(x0 + 1, x1 - 1, 16, R["kuro"][0])
    cv.rect(3, 16, 4, 28, R["kuro"][3])
    cv.rect(43, 16, 44, 28, R["kuro"][2])

    for x in range(5, 29):
        mod = (x - 5) % 3
        c = R["cedar"][5] if mod == 0 else (R["wood"][4] if mod == 1 else R["wood"][1])
        cv.vline(x, 17, 27, c)
    cv.hline(5, 28, 17, R["wood"][2])

    # Warm LED-lit wine & glassware open niche on right (x=30..42, y=17..27)
    cv.rect(30, 17, 42, 27, R["darkwood"][1])
    cv.hline(31, 41, 17, R["orange"][5])
    cv.hline(31, 41, 18, R["rooftile"][4])
    cv.hline(30, 42, 22, R["wood"][4])
    for bx in (32, 36, 39):
        cv.rect(bx, 19, bx + 1, 21, R["glass"][5])
        cv.rect(bx, 24, bx + 1, 26, R["foliage"][3])
        cv.set(bx, 25, R["yellow"][4])

    cv.rect(4, 28, 43, 29, R["kuro"][1])
    draw_ground_shadow(cv, x0, x1, 30)

    cv.save("mo2k-c02-kitchen-peninsula")


def gen_10_sink_utility_laundry() -> None:
    """mo2k-c02-sink-utility-laundry (2x2 = 32x32, Class A):
    Deep utilitarian white ceramic laundry washbasin cabinet with
    wall-style high faucet and detergent bottles.
    """
    cv = Canvas(32, 32)
    x0, x1 = 2, 29

    # Raised white ceramic rear backsplash (y=4..5)
    cv.rect(x0, 4, x1, 5, R["coolwhite"][1])
    cv.hline(x0 + 1, x1 - 1, 4, R["white"][6])
    cv.hline(x0 + 1, x1 - 1, 5, R["coolwhite"][4])

    # Deep 9px white ceramic washbasin top deck (y=6..14) + molded ceramic apron (y=15..18)
    cv.rect(x0, 6, x1, 18, R["coolwhite"][0])
    cv.rect(x0 + 1, 6, x1 - 1, 13, R["white"][5])
    cv.hline(x0 + 1, x1 - 1, 6, R["white"][6])

    # Deep utilitarian ceramic scrub tub on left-center (x=4..20, y=7..13)
    cv.rect(4, 7, 20, 13, R["coolwhite"][1])
    # Ribbed ceramic washboard inner north wall (y=8..10) + inner side wall shading
    cv.hline(5, 19, 8, R["coolwhite"][2])
    cv.hline(5, 19, 9, R["white"][5])
    cv.hline(5, 19, 10, R["coolwhite"][2])
    cv.vline(5, 8, 12, R["coolwhite"][2])
    cv.vline(19, 8, 12, R["coolwhite"][3])
    # Deep soapy water & white suds at bottom of tub (y=11..12)
    cv.rect(6, 11, 18, 12, R["glass"][5])
    for sx in (6, 7, 10, 14, 15, 17):
        cv.set(sx, 11, R["white"][6])
    cv.set(12, 12, R["steel"][2])  # drain

    # Wall-style high-arc chrome utility faucet with hot/cold cross-knobs (cx=12, y=5)
    cv.hline(9, 15, 4, R["steel"][4])
    cv.set(9, 4, R["red"][4])
    cv.set(15, 4, R["blue"][4])
    draw_swan_faucet(cv, 12, 5, tall=True)

    # Right utility ledge (x=22..28): blue detergent jug & pink fabric softener bottle
    cv.rect(22, 5, 25, 11, R["blue"][2])
    cv.rect(22, 5, 24, 10, R["blue"][4])
    cv.vline(22, 6, 9, R["blue"][5])
    cv.set(24, 6, R["white"][5])        # jug handle cutout
    cv.set(23, 8, R["orange"][4])       # detergent label
    cv.hline(23, 24, 4, R["white"][6])  # cap
    cv.rect(26, 7, 28, 12, R["pink"][3])
    cv.vline(26, 7, 11, R["pink"][5])
    cv.set(27, 6, R["white"][6])

    # Thick glossy ceramic sink front apron (y=14..18) + draped teal washcloth
    cv.hline(x0 + 1, x1 - 1, 14, R["white"][6])
    cv.rect(x0 + 1, 15, x1 - 1, 17, R["white"][5])
    cv.hline(x0 + 1, x1 - 1, 18, R["coolwhite"][2])
    # Draped hand-wash cloth over front-left apron lip (x=6..9, y=13..17)
    cv.rect(6, 13, 9, 17, R["teal"][3])
    cv.rect(6, 13, 8, 16, R["teal"][5])
    cv.hline(6, 9, 17, R["teal"][2])

    # Lower utility PVC/metal 2-door cabinet (y=19..29)
    cv.rect(x0, 19, x1, 29, R["coolwhite"][0])
    cv.hline(x0 + 1, x1 - 1, 19, R["steel"][1])
    draw_shaker_door(cv, 3, 20, 15, 27, "coolwhite", handle_side="right")
    draw_shaker_door(cv, 17, 20, 28, 27, "coolwhite", handle_side="left")

    cv.rect(x0 + 1, 28, x1 - 1, 29, R["steel"][1])
    cv.rect(3, 28, 5, 29, R["steel"][3])
    cv.rect(26, 28, 28, 29, R["steel"][3])
    draw_ground_shadow(cv, x0, x1, 30)

    cv.save("mo2k-c02-sink-utility-laundry")


def build_preview_4x() -> None:
    """Render clean 4x contact preview sheet to tiledata/.../c02_b02/preview_4x.png."""
    items = [
        "mo2k-c02-sink-counter-oak",
        "mo2k-c02-sink-double-bowl",
        "mo2k-c02-island-marble-3x2",
        "mo2k-c02-island-bar-stools",
        "mo2k-c02-prep-counter-wood",
        "mo2k-c02-counter-corner-l",
        "mo2k-c02-butcher-block-cart",
        "mo2k-c02-dish-rack-counter",
        "mo2k-c02-kitchen-peninsula",
        "mo2k-c02-sink-utility-laundry",
    ]
    scale = 4
    cell_w, cell_h = 68 * scale, 40 * scale
    cols, rows = 5, 2
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (48, 48, 63, 255))

    for idx, name in enumerate(items):
        sp = Image.open(OUT_DIR / f"{name}.png").convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.Resampling.NEAREST)
        cx = (idx % cols) * cell_w + (cell_w - up.width) // 2
        cy = (idx // cols) * cell_h + (cell_h - up.height) // 2
        # Checkerboard behind each sprite cell so alpha & silhouette pop clearly
        for ty in range(0, up.height, 8 * scale):
            for tx in range(0, up.width, 8 * scale):
                chk = (60, 62, 78, 255) if ((tx // (8 * scale) + ty // (8 * scale)) % 2 == 0) else (52, 54, 68, 255)
                box = Image.new("RGBA", (min(8 * scale, up.width - tx), min(8 * scale, up.height - ty)), chk)
                sheet.paste(box, (cx + tx, cy + ty))
        sheet.alpha_composite(up, (cx, cy))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_01_sink_counter_oak()
    gen_02_sink_double_bowl()
    gen_03_island_marble_3x2()
    gen_04_island_bar_stools()
    gen_05_prep_counter_wood()
    gen_06_counter_corner_l()
    gen_07_butcher_block_cart()
    gen_08_dish_rack_counter()
    gen_09_kitchen_peninsula()
    gen_10_sink_utility_laundry()
    build_preview_4x()
    print(f"Generated 10 sprites -> {OUT_DIR}")
    print(f"Generated 4x preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
