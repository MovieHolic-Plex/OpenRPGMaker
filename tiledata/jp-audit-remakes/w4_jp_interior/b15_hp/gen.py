#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 4 Batch 15 (`b15_hp`).

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city` abandoned hospital:
  1. jp-ogv2-in-hp-ceiling-fallen.png (32x32, 2x2) - Fallen acoustic gypsum ceiling panel, bent T-bar & broken tube
  2. jp-ogv2-in-hp-light-flicker.png  (32x32, 2x2) - Tilted hanging fluorescent fixture (one broken, one flickering)
  3. jp-ogv2-in-hp-op-light.png       (32x32, 2x2) - Articulated ceiling surgical lamp (6 dark pods, 1 shattered)
  4. jp-ogv2-in-hp-pipes.png          (32x32, 2x2) - Exposed twin rusted wall pipes, flanges, red valve & leak stain
  5. jp-ogv2-in-hp-shelf-fallen.png   (32x32, 2x2) - Face-down toppled grey steel shelf over medicine boxes & shards
  6. jp-ogv2-in-hp-xray-box.png       (32x32, 2x2) - Wall 2-bay X-ray illuminator (left milky + plain film, right dark)

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint opaque contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-hp-ceiling-fallen.png (32x32, 2x2) - 떨어진 천장판
#    무너져 내린 흰 석고 천장판 2×1 — 벌레 먹은 듯한 구멍 무늬, 한쪽 끝이 잔해에 걸려 들렸고
#    위에 깨진 형광등 관과 휜 경량 철골. 지나갈 수 없다.
# =============================================================================
def gen_ceiling_fallen() -> Path:
    c = Canvas(32, 32)
    wh, cw, con, pav = R["white"], R["coolwhite"], R["concrete"], R["pavement"]
    crm, kin, stn = R["cream"], R["kinari"], R["stone"]
    stl, kur, ink = R["steel"], R["kuro"], R["ink"]
    gls, cha, ced, yel = R["glass"], R["cha"], R["cedar"], R["yellow"]

    # --- Ground contact shadow & dark under-slab rubble cavity (left side propped up) ---
    for y in range(25, 30):
        for x in range(3, 31):
            if y == 29 and (x < 5 or x > 29):
                continue
            if y == 25 and x > 28:
                continue
            c.shadow(x, y, inner=(y <= 28 and 4 <= x <= 29))
    for y in range(15, 27):
        c.shadow(29, y, inner=True)
        if y >= 17:
            c.shadow(30, y, inner=False)

    # Dark cavity under propped-up left half (x=3..17, y=24..28)
    for y in range(24, 29):
        for x in range(3, 18):
            if y == 28 and (x < 4 or x > 15):
                continue
            c.set(x, y, ink[0] if y < 28 else ink[1])

    # Rubble chunk propping up the left end (brick/mortar & timber lath at x=3..8, y=25..28)
    rubble_pts = [
        (3, 26, stn[2]), (4, 26, stn[4]), (5, 26, con[4]), (6, 26, ced[3]),
        (3, 27, stn[1]), (4, 27, stn[3]), (5, 27, stn[2]), (6, 27, ced[2]), (7, 27, con[2]),
        (4, 28, stn[0]), (5, 28, stn[1]),
        # Smaller gypsum crumbs under center/right
        (12, 27, wh[3]), (13, 27, con[3]),
        (25, 27, wh[4]), (26, 27, con[3]), (27, 28, con[2]),
    ]
    for rx, ry, rcol in rubble_pts:
        c.set(rx, ry, rcol)

    # --- Tilted 3/4 Acoustic Gypsum Ceiling Slab (x=2..28) ---
    # Left end is raised higher (y_top=10, y_front=23), sloping down right (y_top=14, y_front=25)
    for x in range(2, 29):
        t = (x - 2) / 26.0
        y_top = int(round(10.0 + 4.0 * t))
        y_front = int(round(23.0 + 2.2 * t))
        # Broken jagged notch on upper-right corner & bottom-left corner
        if x >= 25:
            y_top += (x - 24) // 2
        if x <= 3:
            y_front -= (4 - x)

        # Top surface of gypsum board (y_top .. y_front)
        for y in range(y_top, y_front + 1):
            if x == 2:
                c.set(x, y, con[2] if y < y_front else con[1])
                continue
            if x == 28:
                c.set(x, y, con[1] if y < y_front else con[0])
                continue
            if y == y_top:
                # Top-left lit bevel vs shaded right back edge
                c.set(x, y, con[2] if x < 16 else con[1])
                continue
            if y == y_top + 1 and x < 19:
                c.set(x, y, wh[6] if x < 11 else wh[5])
                continue
            if y == y_front:
                # Crisp bright upper-front lip before broken cross-section
                c.set(x, y, wh[5] if x < 14 else (crm[5] if x < 22 else wh[4]))
                continue

            # Base chalky acoustic plaster tone (top-left lit, water-stained patch on right-center)
            in_stain = (16 <= x <= 24 and y_top + 2 <= y <= y_front - 2 and ((x - 20) ** 2 + (y - 19) ** 2 <= 20))
            if in_stain:
                base = crm[4] if ((x + y) % 3 != 0) else kin[2]
            elif x + y < 23:
                base = wh[5] if ((x * 3 + y) % 5 != 0) else cw[5]
            elif x > 22:
                base = wh[3] if ((x + y) % 2 == 0) else con[5]
            else:
                base = wh[4] if ((x * 2 + y) % 4 != 0) else con[6]

            # Wormhole / fissured acoustic ceiling perforations ("벌레 먹은 듯한 구멍 무늬")
            # Deterministic organic stipple + tiny 2px fissure marks
            hval = (x * 17 + y * 31 + (x ^ y) * 7) % 19
            if hval in (0, 5):
                col = con[2] if x > 15 else con[3]
            elif hval == 11 and x + 1 < 27:
                col = pav[2]
            else:
                col = base
            c.set(x, y, col)

        # 2px-3px 3/4 Crumbly Gypsum Plaster Cross-Section Edge (y_front+1 .. y_front+2)
        c.set(x, y_front + 1, crm[4] if (x % 3 != 0 and x < 18) else con[3])
        c.set(x, y_front + 2, con[1] if x < 20 else con[0])

    # Mid-panel structural fracture crack across the gypsum board (from x=14,y=12 to x=18,y=24)
    crack_pts = [
        (14, 13, con[1]), (15, 14, con[2]), (15, 15, pav[1]), (16, 16, con[1]),
        (16, 17, con[2]), (17, 18, pav[1]), (17, 19, con[2]), (17, 20, con[1]),
        (18, 21, pav[1]), (18, 22, con[1]), (18, 23, con[2]), (18, 25, ink[0]),
    ]
    for cx_p, cy_p, ccol in crack_pts:
        c.set(cx_p, cy_p, ccol)

    # --- Bent Light-Gauge Steel Ceiling T-Bar Grid ("휜 경량 철골") ---
    # Main twisted T-runner lying diagonally from (4, 21) -> kink at (15, 17) -> (27, 13)
    runner_pts = [
        (4, 21), (5, 21), (6, 20), (7, 20), (8, 19), (9, 19), (10, 19),
        (11, 18), (12, 18), (13, 18), (14, 17), (15, 17), (16, 16),
        (17, 16), (18, 16), (19, 15), (20, 15), (21, 15), (22, 15),
        (23, 14), (24, 14), (25, 14), (26, 13), (27, 13),
    ]
    for rx, ry in runner_pts:
        c.set(rx, ry - 1, stl[5] if (rx % 4 != 0) else stl[6])  # bright top flange rib
        c.set(rx, ry, stl[2] if rx not in (14, 15) else cha[3])  # shaded web + slight rust at kink
        c.set(rx, ry + 1, pav[1])                                # crisp cast shadow on tile

    # Bent vertical cross-tee stub sticking up at right edge (x=27..28, y=9..15, matching before_strip_4x)
    for vy in range(9, 16):
        c.set(27, vy, stl[5] if vy < 13 else stl[4])
        c.set(28, vy, stl[1] if vy > 10 else stl[2])
    c.set(26, 9, stl[4]); c.set(27, 8, stl[3])  # twisted upper tab

    # --- Shattered Fluorescent Glass Tube on Top ("깨진 형광등 관") ---
    # Runs from upper-left socket end (6, 14) diagonally down-right to jagged break at (20, 21)
    # Metal bi-pin end cap at (6..7, 14..15)
    c.set(5, 14, yel[3])  # brass bi-pin prong
    c.set(6, 14, stl[4]); c.set(7, 14, stl[2])
    c.set(6, 15, stl[1]); c.set(7, 15, cha[2])

    tube_seg = [
        (8, 15), (9, 15), (10, 16), (11, 16), (12, 17), (13, 17),
        (14, 18), (15, 18), (16, 19), (17, 19), (18, 20), (19, 20), (20, 21),
    ]
    for tx, ty in tube_seg:
        c.set(tx, ty - 1, wh[6] if tx < 16 else cw[5])  # glossy phosphor glass highlight
        c.set(tx, ty, gls[5] if (tx % 3 != 0) else cw[3])  # cool glass body
        c.set(tx, ty + 1, stl[1] if tx in (14, 15) else con[2])  # tube contact shadow

    # Jagged broken tube mouth & scattered glittering glass shards around (20..25, 20..23)
    c.set(20, 20, gls[2]); c.set(21, 21, gls[6]); c.set(21, 22, gls[3])
    shards = [
        (22, 20, cw[5]), (23, 21, gls[6]), (22, 22, gls[4]),
        (24, 22, wh[6]), (19, 22, gls[5]), (25, 20, gls[5]),
    ]
    for sx, sy, scol in shards:
        c.set(sx, sy, scol)

    return c.save("jp-ogv2-in-hp-ceiling-fallen.png")


# =============================================================================
# 2. jp-ogv2-in-hp-light-flicker.png (32x32, 2x2) - 깨진 형광등
#    한쪽 줄이 끊겨 비스듬히 매달린 형광등 2칸 — 관 하나는 깨져 끝만 남았고
#    다른 하나는 희미하게 깜박인다. 늘어진 전선.
# =============================================================================
def gen_light_flicker() -> Path:
    c = Canvas(32, 32)
    stl, kur, ink = R["steel"], R["kuro"], R["ink"]
    wh, cw, gls = R["white"], R["coolwhite"], R["glass"]
    cha, red, org, yel = R["cha"], R["red"], R["orange"], R["yellow"]
    con = R["concrete"]

    # --- Ceiling Suspension Hardware (left intact at x=6, right snapped at x=25) ---
    # Left ceiling canopy & taut suspension chain/rod (x=5..7, y=1..7)
    c.hline(5, 7, 1, stl[2])
    c.set(5, 2, stl[4]); c.set(6, 2, stl[5]); c.set(7, 2, stl[1])
    for y in range(3, 8):
        c.set(6, y, stl[4] if (y % 2 == 1) else stl[2])
        c.set(7, y, kur[1])

    # Right ceiling canopy & snapped slack chain dangling in air (x=24..26, y=1..10)
    c.hline(24, 26, 1, stl[2])
    c.set(24, 2, stl[3]); c.set(25, 2, stl[4]); c.set(26, 2, stl[1])
    snapped_upper = [
        (25, 3, stl[3]), (25, 4, stl[2]), (26, 5, stl[4]), (25, 6, stl[1]),
        (25, 7, stl[3]), (26, 8, stl[2]), (25, 9, stl[4]), (26, 10, cha[3]),
    ]
    for sx, sy, scol in snapped_upper:
        c.set(sx, sy, scol)

    # --- Dangling Torn Electrical Wires Below Fixture ("늘어진 전선", x=16..23, y=16..28) ---
    # Drawn before hood/tubes where tucked behind, then foreground strand layered
    wire_a = [
        (17, 16, kur[1]), (17, 17, kur[0]), (18, 18, kur[1]), (18, 19, kur[0]),
        (18, 20, kur[1]), (19, 21, kur[0]), (19, 22, kur[1]), (19, 23, kur[0]),
        (20, 24, kur[1]), (20, 25, kur[0]), (19, 26, red[3]), (19, 27, org[4]),  # stripped live copper/red tip
    ]
    wire_b = [
        (20, 17, ink[1]), (21, 18, kur[1]), (21, 19, kur[2]), (22, 20, kur[1]),
        (22, 21, kur[0]), (22, 22, kur[1]), (21, 23, kur[0]), (22, 24, gls[3]),
    ]
    for wx, wy, wcol in wire_a + wire_b:
        c.set(wx, wy, wcol)

    # --- Tilted 2-Tube Steel Troffer Reflector Housing (diagonal from x=4,y=6 to x=28,y=21) ---
    # Spine y_s(x) = 6.5 + (x - 4) * 0.52 (slopes ~12.5px across 24px width, matching before_strip_4x)
    for x in range(4, 29):
        ys = int(round(6.5 + (x - 4) * 0.52))
        is_left_cap = (x <= 5)
        is_right_cap = (x >= 27)
        is_ballast = (13 <= x <= 18)

        # 1) Upper 3/4 Steel Reflector Hood Top Plane (ys - 2 .. ys)
        if is_left_cap or is_right_cap:
            c.set(x, ys - 1, stl[3] if is_left_cap else stl[2])
            c.set(x, ys, stl[2] if is_left_cap else stl[1])
            c.set(x, ys + 1, stl[1] if is_left_cap else stl[0])
            c.set(x, ys + 2, kur[1])
            c.set(x, ys + 3, kur[0])
            continue

        # Top outline of angled metal hood
        c.set(x, ys - 2, stl[1] if x < 20 else kur[1])
        # Sunlit enameled hood bevel + rusted/dusty weathering
        if x in (11, 12, 21):
            c.set(x, ys - 1, cha[4] if x == 11 else cha[3])  # rust patch on weathered hood
        elif is_ballast:
            c.set(x, ys - 2, stl[2])
            c.set(x, ys - 1, wh[5] if x < 16 else cw[4])     # raised central ballast housing
        else:
            c.set(x, ys - 1, wh[5] if x < 14 else (cw[4] if x < 22 else cw[3]))

        # Front-top hood lip ridge
        c.set(x, ys, cw[5] if x < 17 else stl[4])

        # 2) Dark Recessed Reflector Trough Underside (ys + 1 .. ys + 4)
        c.set(x, ys + 1, stl[2])
        c.set(x, ys + 2, kur[1])
        c.set(x, ys + 3, kur[0])
        c.set(x, ys + 4, stl[1])  # lower rear flange rim of trough

        # 3) Tube 1 (Upper-front slot at ys + 1 .. ys + 2): INTACT & DIMLY FLICKERING ("희미하게 깜박인다")
        if x in (6, 26):
            # Bi-pin metal end collars
            c.set(x, ys + 1, stl[3])
            c.set(x, ys + 2, cha[2])
        elif x in (7, 8, 25):
            # Sputtering darkened cathode ends (warm dying orange/amber flicker at left end!)
            c.set(x, ys + 1, org[4] if x == 7 else yel[4])
            c.set(x, ys + 2, stl[3] if x == 25 else con[4])
        else:
            # Ghostly uneven cool-cyan/white fluorescent flicker
            flicker_bright = (x in (10, 11, 12, 13, 16, 17, 18, 19, 20, 22, 23))
            c.set(x, ys + 1, wh[6] if flicker_bright else cw[4])
            c.set(x, ys + 2, gls[6] if flicker_bright else gls[4])
            # Subtle cool glow spill onto hood lip at ys
            if flicker_bright and x % 2 == 0:
                c.set(x, ys, wh[6])

        # 4) Tube 2 (Lower-back slot at ys + 3): SHATTERED, ONLY BROKEN STUBS AT ENDS ("관 하나는 깨져 끝만 남았고")
        if x in (6, 26):
            c.set(x, ys + 3, stl[2])  # metal socket
        elif x in (7, 8, 9):
            # Left jagged broken glass stub
            c.set(x, ys + 3, gls[6] if x == 8 else cw[4])
            if x == 9:
                c.set(x, ys + 4, gls[5])  # sharp glass tooth
        elif x in (23, 24, 25):
            # Right jagged broken glass stub
            c.set(x, ys + 3, gls[5] if x == 24 else cw[3])
            if x == 23:
                c.set(x, ys + 4, gls[6])
        else:
            # Empty dark channel with exposed starter socket at x=15
            c.set(x, ys + 3, yel[2] if x == 15 else kur[0])

    # Short broken chain stub still attached to right bracket of the fallen end (x=25..27, y=15..18)
    c.set(26, 16, stl[4]); c.set(26, 15, stl[2]); c.set(27, 15, cha[3])

    return c.save("jp-ogv2-in-hp-light-flicker.png")


# =============================================================================
# 3. jp-ogv2-in-hp-op-light.png (32x32, 2x2) - 무영등
#    천장에서 꺾인 팔로 내려온 둥근 무영등 2칸 — 흰 갓 안에 둥근 등알 여섯 개가
#    모두 꺼져 어둡고 하나는 깨졌다. 먼지 낀 손잡이.
# =============================================================================
def gen_op_light() -> Path:
    c = Canvas(32, 32)
    wh, cw, crm, con = R["white"], R["coolwhite"], R["cream"], R["concrete"]
    stl, kur, ink, stn = R["steel"], R["kuro"], R["ink"], R["stone"]
    gls, til, cha = R["glass"], R["tile"], R["cha"]

    # --- Ceiling Flange & Articulated Bent Arm ("천장에서 꺾인 팔로 내려온", y=1..10) ---
    # Ceiling canopy disk (x=12..18, y=1..2)
    c.hline(13, 17, 1, stl[2])
    c.hline(12, 18, 2, cw[4])
    c.set(12, 2, stl[2]); c.set(18, 2, stl[1])
    c.set(14, 2, wh[5])

    # Segment 1: upper arm angling down-right from (15,3) to elbow joint at (19,6)
    arm_seg1 = [
        (14, 3, stl[2]), (15, 3, wh[5]), (16, 3, stl[3]),
        (15, 4, stl[2]), (16, 4, cw[4]), (17, 4, stl[2]),
        (16, 5, stl[2]), (17, 5, cw[4]), (18, 5, stl[3]),
    ]
    for ax, ay, acol in arm_seg1:
        c.set(ax, ay, acol)

    # Articulated Friction Knuckle / Elbow Joint at (18..20, 5..7)
    c.rect(18, 5, 20, 7, kur[2])
    c.set(18, 5, stl[5]); c.set(19, 6, stl[4]); c.set(20, 7, kur[0])

    # Segment 2: lower forearm angling back down-left from (18,7) to yoke pivot at (15,9)
    arm_seg2 = [
        (17, 7, cw[4]), (18, 7, stl[3]),
        (15, 8, stl[4]), (16, 8, wh[5]), (17, 8, stl[2]),
        (14, 9, stl[3]), (15, 9, cw[4]), (16, 9, stl[1]),
    ]
    for ax, ay, acol in arm_seg2:
        c.set(ax, ay, acol)

    # C-Yoke gimbal bracket embracing top/sides of dome (x=8..23, y=9..12)
    c.hline(10, 21, 9, stl[3])
    c.hline(11, 20, 9, stl[5])
    c.set(9, 10, stl[4]); c.set(8, 11, stl[3]); c.set(7, 12, kur[2])
    c.set(22, 10, stl[2]); c.set(23, 11, stl[1]); c.set(24, 12, kur[1])

    # --- 3/4 Round Surgical Lamp Head (x=4..27, y=10..27) ---
    # Outer elliptical shell centered at (15.5, 18.5), rx=11.6, ry=8.4
    # Upper curved white enameled dome shell visible along top-left/top crescent,
    # recessed concave dark reflector dish centered slightly lower at (15.5, 19.6)
    for y in range(10, 28):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.6
            dy = (y - 18.5) / 8.4
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue

            # Outer rubber/steel bumper rim
            if d2 >= 0.83:
                if dx + dy < -0.35:
                    c.set(x, y, stl[3])
                elif dy > 0.45 or dx > 0.55:
                    c.set(x, y, kur[0])
                else:
                    c.set(x, y, kur[1])
                continue

            # Inner concave reflector dish test: shifted down so top shows thick 3/4 white dome!
            idx = (x - 15.5) / 9.8
            idy = (y - 19.7) / 6.5
            id2 = idx * idx + idy * idy

            if id2 > 1.0:
                # 3/4 White Enameled Surgical Hood Shell ("흰 갓") with dust & rust chips
                if (x, y) in [(21, 12), (23, 14), (8, 15)]:
                    col = cha[3] if x == 21 else con[3]  # dusty rust chip
                elif dx + dy < -0.55:
                    col = wh[6]  # crisp top-left enamel specular highlight
                elif dx + dy < -0.1:
                    col = wh[5] if ((x + y) % 4 != 0) else cw[5]
                elif dx > 0.45 or dy > 0.35:
                    col = con[3] if dy < 0.6 else con[2]
                else:
                    col = crm[5] if (x % 3 == 0) else wh[4]
                c.set(x, y, col)
            elif id2 >= 0.84:
                # Inner bevel lip separating white hood from dark reflector cavity
                c.set(x, y, wh[4] if idy > 0.3 else stl[1])
            else:
                # Concave dark brushed-metal reflector cavity
                ring = ((x + y) % 3 == 0)
                if idx + idy < -0.3:
                    c.set(x, y, stl[2] if ring else stl[1])
                else:
                    c.set(x, y, til[1] if ring else kur[1])

    # --- Six Circular Lamp Pods Inside Dish ("둥근 등알 여섯 개가 모두 꺼져 어둡고 하나는 깨졌다") ---
    # Arranged around center (15.5, 19.5); 5x4 px elliptical pods
    # Pod 5 (bottom-right: 19, 23) is SHATTERED!
    pods = [
        (11, 15, False),  # top-left
        (20, 15, False),  # top-right
        (8, 19, False),   # mid-left
        (23, 19, False),  # mid-right
        (11, 23, False),  # bottom-left
        (20, 23, True),   # bottom-right -> SHATTERED!
    ]
    for px0, py0, broken in pods:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                x, y = px0 + dx, py0 + dy
                is_rim = (abs(dx) == 2 or abs(dy) == 2)
                if not broken:
                    # Unlit dark surgical glass lens ("모두 꺼져 어둡고")
                    if is_rim:
                        c.set(x, y, stl[3] if (dx + dy < 0) else stl[0])
                    elif dx == -1 and dy == -1:
                        c.set(x, y, til[3])  # faint dead lens reflection
                    elif dx == 0 and dy == 0:
                        c.set(x, y, stl[2])  # dead cold bulb capsule
                    else:
                        c.set(x, y, gls[0] if (dx + dy >= 0) else til[0])
                else:
                    # Shattered lamp pod ("하나는 깨졌다"): hollow dark socket + jagged bright glass shards
                    if is_rim:
                        if (dx, dy) in [(-2, -1), (1, -2), (2, 0), (-1, 2)]:
                            c.set(x, y, gls[6] if dx < 0 else cw[5])  # sharp broken glass teeth!
                        else:
                            c.set(x, y, kur[0])
                    elif (dx, dy) == (0, 0):
                        c.set(x, y, cha[3])  # bent broken tungsten filament stub
                    elif (dx, dy) in [(1, -1), (-1, 1)]:
                        c.set(x, y, gls[5])  # inner jagged shard
                    else:
                        c.set(x, y, ink[0])  # deep hollow broken bulb cavity

    # --- Central Dusty Sterilizable Grip Handle ("먼지 낀 손잡이", x=14..17, y=18..25) ---
    # Collar plate at center of reflector dish
    c.rect(14, 18, 17, 20, stl[2])
    c.set(14, 18, stl[4]); c.set(15, 18, stn[4]); c.set(17, 20, kur[0])
    # Protruding dusty grip post hanging slightly down-forward (x=15..16, y=20..25)
    c.set(15, 20, stn[5]); c.set(16, 20, stn[3])
    c.set(15, 21, stn[4]); c.set(16, 21, stn[2])
    c.set(15, 22, con[4]); c.set(16, 22, stn[2])
    c.set(15, 23, stn[3]); c.set(16, 23, stn[1])
    c.set(15, 24, kur[1]); c.set(16, 24, kur[0])
    c.set(17, 22, ink[0]); c.set(17, 23, ink[0])  # handle cast shadow

    return c.save("jp-ogv2-in-hp-op-light.png")


# =============================================================================
# 4. jp-ogv2-in-hp-pipes.png (32x32, 2x2) - 드러난 배관
#    벽을 따라 가로로 지나는 녹슨 배관 두 줄 — 이음 플랜지와 빨간 밸브 바퀴,
#    이음에서 새어 벽을 타고 흐른 물때.
# =============================================================================
def gen_pipes() -> Path:
    c = Canvas(32, 32)
    stl, kur, ink = R["steel"], R["kuro"], R["ink"]
    cha, rft, org, brk = R["cha"], R["rooftile"], R["orange"], R["brick"]
    red, mpl, yel, stw = R["red"], R["maple"], R["yellow"], R["straw"]
    mos, mid, flg = R["moss"], R["midori"], R["flagstone"]
    gls, til = R["glass"], R["tile"]

    # --- Wall Leak Stain & Dripping Water Streak ("이음에서 새어 벽을 타고 흐른 물때") ---
    # Drawn first on the wall surface behind/below the pipes:
    # Primary heavy mineral/algae/rust stain beneath right flange (x=19..25, y=18..29)
    stain_pixels = [
        # Damp rust-and-moss mineral halo on wall under right joint
        (20, 19, flg[1]), (21, 19, mos[1]), (23, 19, cha[1]), (24, 19, flg[1]),
        (20, 20, flg[2]), (21, 20, mid[2]), (23, 20, mos[2]), (24, 20, flg[1]),
        (21, 21, mos[1]), (23, 21, mid[1]), (24, 21, cha[1]),
        (21, 22, flg[2]), (23, 22, mos[2]),
        (21, 23, mos[1]), (23, 23, flg[1]),
        (21, 24, mid[1]), (23, 24, flg[1]),
        (21, 25, flg[1]), (23, 25, cha[1]),
        (21, 26, mos[1]),
        # Secondary smaller rust stain under left flange (x=7..9, y=19..22)
        (7, 19, cha[1]), (8, 19, cha[2]), (9, 19, flg[1]),
        (8, 20, cha[1]), (8, 21, flg[1]), (7, 22, cha[1]),
        # Damp stain connecting upper right joint to lower right joint (x=21..23, y=11..14)
        (21, 12, cha[1]), (22, 12, mid[2]), (23, 12, mos[1]),
        (21, 13, mos[1]), (22, 13, til[3]), (23, 13, cha[1]),
    ]
    for sx, sy, scol in stain_pixels:
        c.set(sx, sy, scol)

    # Glistening wet water trickle running straight down from right flange x=22, y=19..29
    water_streak = [
        (22, 19, til[3]), (22, 20, gls[4]), (22, 21, gls[5]), (22, 22, til[4]),
        (22, 23, gls[4]), (22, 24, gls[5]), (22, 25, til[3]), (22, 26, gls[4]),
        (22, 27, til[3]), (22, 28, gls[5]), (22, 29, gls[6]),  # bright hanging water droplet tip
    ]
    for wx, wy, wcol in water_streak:
        c.set(wx, wy, wcol)

    # --- Helper to paint a weathered cylindrical horizontal pipe with rust patches ---
    def draw_pipe_run(y0: int, rust_seed: int) -> None:
        # y0..y0+4 = 5px cylindrical pipe, y0+5 = crisp wall drop shadow
        for x in range(1, 31):
            h = (x * 13 + rust_seed * 7) % 11
            is_heavy_rust = h in (0, 1, 5) or x in (6, 10, 20, 24)
            is_mid_rust = h in (2, 8)
            # End cut shading at x=1 and x=30
            if x in (1, 30):
                c.set(x, y0, kur[1])
                c.set(x, y0 + 1, stl[2] if x == 1 else stl[1])
                c.set(x, y0 + 2, stl[1] if x == 1 else kur[1])
                c.set(x, y0 + 3, kur[1] if x == 1 else kur[0])
                c.set(x, y0 + 4, kur[0])
                continue

            # Top outline (y0)
            c.set(x, y0, cha[1] if is_heavy_rust else stl[1])
            # Top-lit cylindrical specular band (y0+1)
            if is_heavy_rust:
                c.set(x, y0 + 1, rft[4] if (x % 2 == 0) else org[3])
            elif is_mid_rust:
                c.set(x, y0 + 1, cha[5])
            else:
                c.set(x, y0 + 1, stl[6] if (x < 19 and x % 3 != 0) else stl[5])

            # Core pipe cylinder (y0+2)
            if is_heavy_rust:
                c.set(x, y0 + 2, rft[2] if (x % 2 == 0) else brk[3])
            elif is_mid_rust:
                c.set(x, y0 + 2, cha[3])
            else:
                c.set(x, y0 + 2, stl[4] if x < 20 else stl[3])

            # Lower shaded cylinder curve (y0+3)
            c.set(x, y0 + 3, cha[1] if is_heavy_rust else stl[2])
            # Bottom dark rim (y0+4)
            c.set(x, y0 + 4, cha[0] if is_heavy_rust else stl[0])
            # Cast wall shadow right under pipe (y0+5)
            c.shadow(x, y0 + 5, inner=True)

    # Upper pipe (y=7..11) and Lower pipe (y=14..18)
    draw_pipe_run(7, rust_seed=3)
    draw_pipe_run(14, rust_seed=9)

    # Wall mounting U-clamps near outer ends (x=3 and x=28)
    for cx_m in (3, 28):
        for py in (7, 14):
            c.set(cx_m, py - 1, stl[2])
            c.vline(cx_m, py, py + 4, stl[3] if cx_m == 3 else stl[2])
            c.set(cx_m, py + 1, stl[5])
            c.set(cx_m, py + 5, kur[1])

    # --- Bolted Coupling Flanges ("이음 플랜지", x=7..9 and x=21..23 on both pipes) ---
    for fx in (7, 21):
        for py in (7, 14):
            # 3px wide, 7px tall bolted flange collar (fx..fx+2, py-1..py+5)
            for dy in range(-1, 6):
                y = py + dy
                if dy == -1:
                    c.set(fx, y, stl[2]); c.set(fx + 1, y, stl[4]); c.set(fx + 2, y, kur[1])
                elif dy == 0:
                    c.set(fx, y, stl[5]); c.set(fx + 1, y, cha[2]); c.set(fx + 2, y, stl[3])
                elif dy == 1:
                    # Upper hex bolt + rusted gasket seam in middle
                    c.set(fx, y, stl[6]); c.set(fx + 1, y, rft[2]); c.set(fx + 2, y, stl[4])
                elif dy == 2:
                    c.set(fx, y, stl[4]); c.set(fx + 1, y, cha[1]); c.set(fx + 2, y, stl[3])
                elif dy == 3:
                    # Lower hex bolt + rusted gasket seam
                    c.set(fx, y, stl[5]); c.set(fx + 1, y, rft[1]); c.set(fx + 2, y, stl[2])
                elif dy == 4:
                    c.set(fx, y, stl[2]); c.set(fx + 1, y, kur[1]); c.set(fx + 2, y, stl[1])
                else:
                    c.set(fx, y, kur[0]); c.set(fx + 1, y, ink[0]); c.set(fx + 2, y, kur[0])

    # Wet gleaming droplet right on the leaking lower-right flange seam (x=22, y=18)
    c.set(22, 18, gls[5])

    # --- Red Cast-Iron Valve Wheel on Upper Pipe ("빨간 밸브 바퀴", x=12..18, y=3..8) ---
    # T-valve body & brass stem mounted on upper pipe at x=14..16, y=6..10
    c.rect(14, 7, 16, 10, stl[2])
    c.set(14, 8, stl[5]); c.set(15, 8, cha[3]); c.set(16, 9, kur[1])
    # Brass packing nut & vertical stem (x=15, y=5..7)
    c.set(14, 6, stw[2]); c.set(15, 6, stw[4]); c.set(16, 6, stw[1])
    c.set(15, 5, yel[3])

    # 3/4 Elliptical Red Handwheel (x=12..18, y=3..5)
    wheel_pts = [
        (13, 3, red[3]), (14, 3, red[4]), (15, 3, red[5]), (16, 3, red[4]), (17, 3, red[2]),
        (12, 4, red[3]), (13, 4, mpl[1]), (14, 4, red[3]), (15, 4, yel[4]), (16, 4, red[2]), (17, 4, mpl[0]), (18, 4, mpl[1]),
        (13, 5, mpl[2]), (14, 5, red[2]), (15, 5, red[3]), (16, 5, mpl[2]), (17, 5, mpl[0]),
    ]
    for vx, vy, vcol in wheel_pts:
        c.set(vx, vy, vcol)

    return c.save("jp-ogv2-in-hp-pipes.png")


# =============================================================================
# 5. jp-ogv2-in-hp-shelf-fallen.png (32x32, 2x2) - 넘어진 쇠 선반
#    앞으로 엎어진 회색 쇠 선반 2×1 — 뒤판과 기둥이 위로 보이고,
#    밑으로 흘러나온 약 상자와 병 조각. 지나갈 수 없다.
# =============================================================================
def gen_shelf_fallen() -> Path:
    c = Canvas(32, 32)
    stl, ibu, kur, ink = R["steel"], R["ibushi"], R["kuro"], R["ink"]
    cha, rft, org = R["cha"], R["rooftile"], R["orange"]
    wh, cw, crm, stw = R["white"], R["coolwhite"], R["cream"], R["straw"]
    red, blu, til, gls, grn, tel = R["red"], R["blue"], R["tile"], R["glass"], R["green"], R["teal"]

    # --- Ground Contact Shadow & Deep Under-Shelf Cavity (y=23..30, x=2..30) ---
    for y in range(24, 30):
        for x in range(3, 31):
            if y == 29 and (x < 5 or x > 29):
                continue
            c.shadow(x, y, inner=(y <= 28 and 4 <= x <= 29))
    for y in range(12, 25):
        c.shadow(29, y, inner=True)
        if y >= 14:
            c.shadow(30, y, inner=False)

    # Dark recessed shadow cavity beneath the toppled steel rack (x=4..28, y=23..26)
    c.rect(4, 23, 28, 26, ink[0])

    # --- Spilled Medicine Boxes & Broken Bottles Underneath ("밑으로 흘러나온 약 상자와 병 조각") ---
    # 1) Left crushed yellowish-cream medicine carton (x=5..9, y=24..27, matching before_strip_4x)
    c.rect(5, 24, 9, 27, crm[3])
    c.hline(5, 8, 24, crm[6])      # lit 3/4 box top peeking out
    c.hline(5, 8, 25, crm[5])
    c.vline(9, 24, 27, stw[1])     # box right shaded side
    c.hline(5, 9, 27, stw[0])      # box bottom edge
    c.hline(6, 8, 26, red[3])      # red pharma label stripe

    # 2) Shattered amber vial & cyan glass shards (x=10..13, y=25..28)
    c.set(10, 26, org[3]); c.set(11, 26, org[4]); c.set(11, 27, cha[2])  # broken amber bottle neck
    c.set(10, 28, wh[6]); c.set(12, 28, wh[5])                           # spilled white tablets
    c.set(12, 26, gls[6]); c.set(13, 27, cw[5]); c.set(11, 28, gls[4])   # sharp glass shards

    # 3) Center white medical gauze / first-aid carton (x=14..18, y=25..28)
    c.rect(14, 25, 18, 28, cw[3])
    c.hline(14, 17, 25, wh[6])     # crisp 3/4 top face
    c.vline(18, 25, 28, cw[1])
    c.hline(14, 18, 28, stl[1])
    # Tiny red cross / medical emblem on front of box
    c.set(16, 26, red[4]); c.set(15, 27, red[3]); c.set(16, 27, red[4]); c.set(17, 27, red[3])

    # 4) Right-center spilled green antiseptic bottle + cream box + shards (x=20..24, y=24..28)
    # Cream medicine box peeking out (x=20..23, y=24..27, matching before_strip_4x)
    c.rect(20, 24, 23, 27, crm[4])
    c.hline(20, 22, 24, crm[6])
    c.vline(23, 24, 27, stw[1])
    c.hline(20, 23, 27, stw[0])
    # Broken green glass bottle & shards right in front (x=19..22, y=27..29)
    c.set(19, 27, grn[4]); c.set(20, 28, tel[4]); c.set(21, 28, wh[5]); c.set(22, 28, gls[6])

    # 5) Far-right blue plastic medical supply box (x=25..29, y=25..28, matching before_strip_4x)
    c.rect(25, 25, 29, 28, blu[3])
    c.hline(25, 28, 25, blu[5])    # lit 3/4 rim of blue bin
    c.hline(26, 28, 26, til[2])    # recessed bin interior
    c.vline(29, 25, 28, blu[1])
    c.hline(25, 29, 28, blu[0])

    # --- Toppled Grey Steel Shelving Unit Lying Face-Down (x=2..28, y=9..23) ---
    # Back sheet-metal panel ("뒤판") + L-angle corner uprights ("기둥") facing UP!
    # Protruding L-angle upright post ends at top (y=9) and bottom-front (y=21..23)
    # Main top plane of back panel: x=3..28, y=10..20
    c.rect(3, 10, 28, 20, ibu[3])

    # Subtle dented sheet-metal sheen + rust patches across the 6 back-panel bays
    # Divided horizontally by internal shelf weld seams at y=13 and y=17, vertically by center rib x=15..16
    for y in range(11, 20):
        for x in range(5, 27):
            if x in (15, 16):
                continue
            if y in (13, 17):
                # Spot-welded internal shelf backing seam
                c.set(x, y, ibu[2] if (x % 3 != 0) else stl[5])
                continue
            # Diagonal metallic sheen (top-left brighter, bottom-right darker)
            d = x + y
            if d < 24:
                col = stl[4] if ((x + y) % 5 != 0) else ibu[5]
            elif d > 36:
                col = ibu[2]
            else:
                col = ibu[3] if ((x * 2 + y) % 4 != 0) else stl[3]
            c.set(x, y, col)

    # Organic weathered rust blooms & peeling paint scratches on the steel back panel
    rust_clusters = [
        # Left upper & mid rust
        (6, 12, rft[3]), (7, 12, cha[4]), (6, 13, cha[2]),
        (8, 15, cha[3]), (9, 15, rft[2]),
        (6, 18, rft[2]), (7, 19, cha[3]),
        # Center rib rust
        (14, 14, cha[3]), (15, 14, rft[3]), (14, 15, cha[2]),
        (16, 18, rft[2]), (17, 18, cha[3]),
        # Right upper & lower rust
        (21, 11, cha[3]), (22, 11, org[2]), (22, 12, cha[2]),
        (19, 15, cha[2]), (20, 15, rft[3]),
        (23, 18, cha[3]), (24, 19, cha[2]), (25, 18, rft[2]),
    ]
    for rx, ry, rcol in rust_clusters:
        c.set(rx, ry, rcol)

    # Central vertical stiffening hat-channel rib on the back panel (x=15..16, y=10..20)
    for y in range(10, 21):
        c.set(15, y, stl[5] if y not in (14,) else rft[3])
        c.set(16, y, stl[2] if y not in (18,) else cha[2])

    # Outer Slotted L-Angle Steel Uprights ("기둥") & Frame Rails
    # Top rail (y=10, x=3..28) + protruding post feet at x=2..4 and x=27..29
    c.hline(3, 28, 10, stl[2])
    c.hline(4, 26, 10, stl[4])
    # Black rubber/plastic post caps at far back ends (x=3..4, y=9 and x=27..28, y=9)
    c.set(3, 9, kur[2]); c.set(4, 9, kur[1])
    c.set(27, 9, kur[2]); c.set(28, 9, kur[0])

    # Left upright post running along x=3..4, y=10..22 (with slotted keyholes!)
    for y in range(10, 22):
        c.set(3, y, stl[5] if (y % 2 == 0) else stl[2])  # bright outer rib + keyhole slot rhythm
        c.set(4, y, stl[3] if y < 19 else stl[2])
    c.vline(2, 10, 22, stl[1])  # left outer dark-steel silhouette edge

    # Right upright post running along x=27..28, y=10..22 (with slotted keyholes!)
    for y in range(10, 22):
        c.set(27, y, stl[4] if (y % 2 == 1) else stl[1])
        c.set(28, y, stl[1] if y < 18 else stl[0])

    # Bolted Triangular Corner Gusset Plates (4 corners of back frame, with bright rivet dots)
    for gx, gy in [(4, 11), (25, 11), (4, 19), (25, 19)]:
        c.rect(gx, gy, gx + 1, gy + 1, stl[4])
        c.set(gx, gy, stl[6])  # bright bolt head

    # Front-top horizontal angle-iron lip (y=20..21) + 3/4 vertical side depth of toppled rack (y=22..23)
    c.hline(3, 28, 20, stl[5])  # crisp top-front metal edge highlight
    c.set(28, 20, stl[3])
    c.hline(3, 28, 21, stl[2])  # vertical thickness row 1
    for x in range(4, 28, 3):
        c.set(x, 21, kur[1])    # slotted holes along front upright rail
    c.hline(3, 28, 22, stl[1])  # vertical thickness row 2
    c.hline(3, 28, 23, kur[0])  # dark underside edge above spilled boxes
    # Protruding front steel leg feet at left (x=2..4, y=22..24) & right (x=27..29, y=22..24)
    c.rect(2, 22, 4, 24, kur[1]); c.set(3, 22, stl[4]); c.set(2, 24, kur[0])
    c.rect(27, 22, 28, 24, kur[0]); c.set(27, 22, stl[3])

    return c.save("jp-ogv2-in-hp-shelf-fallen.png")


# =============================================================================
# 6. jp-ogv2-in-hp-xray-box.png (32x32, 2x2) - 엑스레이 판독 상자
#    벽의 필름 판독 상자 2칸 — 흰 틀에 판 둘, 왼쪽은 깜박이는 희뿌연 빛에
#    흐린 회색 필름 한 장(무늬 없는 판), 오른쪽은 꺼져 어둡다. 위 집게.
# =============================================================================
def gen_xray_box() -> Path:
    c = Canvas(32, 32)
    wh, cw, con, crm = R["white"], R["coolwhite"], R["concrete"], R["cream"]
    stl, ibu, asp, kur, ink = R["steel"], R["ibushi"], R["asphalt"], R["kuro"], R["ink"]
    gls, til, cha, yel = R["glass"], R["tile"], R["cha"], R["yellow"]

    # --- Subtle Wall Drop Shadow (right & bottom of wall-mounted cabinet, plus power box) ---
    for y in range(6, 25):
        c.shadow(29, y, inner=(y < 24))
    for x in range(4, 30):
        c.shadow(x, 24, inner=(x < 29))

    # Bottom junction switch block & dangling black power cord (x=14..17, y=24..29, matching before_strip_4x)
    c.rect(14, 24, 17, 25, kur[1])
    c.set(14, 24, kur[3]); c.set(17, 25, kur[0])
    c.set(15, 26, kur[1]); c.set(15, 27, kur[0]); c.set(16, 28, kur[1]); c.set(16, 29, kur[0])

    # --- 3/4 Wall-Mounted White Enameled Metal Cabinet ("흰 틀에 판 둘", x=3..28, y=5..23) ---
    # 1) Top 3/4 Cabinet Depth Plane (y=5..6, x=3..28) showing protruding box thickness from wall
    c.hline(3, 28, 5, con[2])
    c.hline(4, 25, 5, cw[3])
    c.hline(3, 28, 6, wh[6])     # sunlit top-front enameled cabinet bevel
    c.set(3, 6, wh[5]); c.set(27, 6, wh[4]); c.set(28, 6, con[3])
    # Dusty rust/grime flecks on top ledge
    c.set(10, 5, cha[3]); c.set(21, 6, con[4]); c.set(22, 5, cha[2])

    # 2) Front White Enameled Frame Body (x=3..28, y=7..23)
    for y in range(7, 24):
        for x in range(3, 29):
            if x == 3:
                c.set(x, y, con[3] if y < 18 else con[2])
            elif x == 28:
                c.set(x, y, con[1])
            elif y == 23:
                c.set(x, y, con[1])
            elif y == 22:
                # Protruding lower tray lip under the viewing panels
                c.set(x, y, wh[5] if x < 18 else wh[3])
            else:
                # Weathered hospital off-white enamel frame (stiles x=4, center x=15..16, right x=27)
                c.set(x, y, wh[4] if (x + y < 28) else con[5])

    # Subtle weathered chips/rust specks on the white frame
    c.set(4, 14, cha[3]); c.set(15, 12, con[3]); c.set(16, 19, cha[2]); c.set(27, 11, con[3])

    # 3) Top Stainless-Steel Film Roller Clip Bar & Gripping Clips ("위 집게", y=7..8)
    # Brushed steel clip rail across top of both bays
    c.hline(4, 27, 7, stl[4])
    c.hline(4, 27, 8, stl[2])
    # 4 Distinct Spring Film Clips ("집게"): two on left bay (x=7..8, 11..12) gripping the film, two on right (19..20, 23..24)
    for cx_clip in (7, 11, 19, 23):
        c.set(cx_clip, 7, wh[6])       # bright chrome clip tab highlight
        c.set(cx_clip + 1, 7, stl[5])
        c.set(cx_clip, 8, stl[3])
        c.set(cx_clip + 1, 8, kur[1])  # clip pinch shadow

    # --- Left Bay (x=5..14, y=9..21): Flickering Milky Light + Plain Cloudy Grey Film ---
    # ("왼쪽은 깜박이는 희뿌연 빛에 흐린 회색 필름 한 장(무늬 없는 판)")
    # Illuminated milky-white diffuser glowing around the outer border of the bay:
    for y in range(9, 22):
        for x in range(5, 15):
            # Flickering uneven milky white glow (slightly dimmer warm/cool sputter at bottom-right corner of bay)
            if x + y > 32:
                glow = crm[5] if (x + y == 34) else cw[4]
            elif (x + y) % 3 == 0:
                glow = gls[6]
            else:
                glow = wh[6] if y < 18 else cw[5]
            c.set(x, y, glow)

    # Subtle light spill onto inner left stile & center mullion from the lit left bay!
    c.vline(4, 9, 21, wh[5])
    c.vline(15, 9, 21, cw[5])

    # Plain Murky Grey Film Sheet ("흐린 회색 필름 한 장(무늬 없는 판)") clipped at y=9..20, x=6..13
    # Strictly NO skeleton/ribcage/pattern — smooth cloudy grey exposed film with subtle backlit translucency!
    for y in range(9, 21):
        for x in range(6, 14):
            # Film sheet border (darker translucent cellulose acetate edge)
            if x in (6, 13) or y == 20:
                c.set(x, y, stl[3] if (x == 6 and y < 16) else ibu[2])
                continue
            if y == 9:
                # Top edge pinched right under the two steel clips (x=7..8 and x=11..12)
                c.set(x, y, kur[2] if x in (7, 8, 11, 12) else ibu[3])
                continue
            # Smooth plain cloudy grey interior (backlit hazy center, slightly denser grey toward corners, zero motif)
            dist_center = abs(x - 9.5) + abs(y - 14.5) * 0.65
            if dist_center < 2.4:
                col = cw[3]      # soft backlit hazy grey center
            elif dist_center < 4.2:
                col = ibu[5]     # smooth mid-light murky grey
            else:
                col = ibu[4]     # murky grey outer vignette
            c.set(x, y, col)

    # Tiny clip jaw tips overlapping y=9 on the left film & empty right bay
    for cx_clip in (7, 11):
        c.set(cx_clip, 9, stl[4])

    # --- Right Bay (x=17..26, y=9..21): Powered OFF & Dark ("오른쪽은 꺼져 어둡다") ---
    for y in range(9, 22):
        for x in range(17, 27):
            # Deep recessed shadow along top & left inner bezel of the dead panel
            if y == 9 or x == 17:
                c.set(x, y, kur[0])
            elif y == 21 or x == 26:
                c.set(x, y, kur[2])
            else:
                # Unlit dark smoked diffuser acrylic + faint diagonal dead-glass reflection
                diag = x + y
                if diag in (31, 32) and 19 <= x <= 23 and 11 <= y <= 15:
                    c.set(x, y, asp[3])  # subtle dead glass glint
                elif diag == 36 and 21 <= x <= 24:
                    c.set(x, y, asp[2])
                else:
                    c.set(x, y, kur[1] if ((x + y) % 4 == 0) else asp[1])

    # Empty clip tips hanging over dark right screen at y=9
    for cx_clip in (19, 23):
        c.set(cx_clip, 9, stl[2])

    # Rocker power switches on bottom bezel (y=22): left ON (amber flicker indicator), right OFF (dark)
    c.set(12, 22, kur[2]); c.set(13, 22, yel[4])  # left bay switch ON
    c.set(18, 22, kur[1]); c.set(19, 22, kur[0])  # right bay switch OFF

    return c.save("jp-ogv2-in-hp-xray-box.png")


def main() -> None:
    outputs = [
        gen_ceiling_fallen(),
        gen_light_flicker(),
        gen_op_light(),
        gen_pipes(),
        gen_shelf_fallen(),
        gen_xray_box(),
    ]
    for p in outputs:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
