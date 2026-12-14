#!/usr/bin/env python3
"""Standalone blank-slate 3/4 pixel-art generator for wf-w03-fauna-boar-wallow (32x32).

Sculpts a chunky 3/4 hollowed mossy oak trough log resting on mossy forest turf
with a 2px grounded contact shadow, elliptical 3/4 wood end-grain face on the left,
rounded oak butt on the right, sunlit upper bark rim with moss cushions, dark
hollowed interior cavity, and 5 distinct 4x5 / 5x4 plump amber-brown acorns
(3 nestled inside the hollow trough, 2 spilled sideways onto the front mossy turf).
100% locked to fable-city.json.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image


HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_PATH = HERE / "pieces" / "wf-w03-fauna-boar-wallow.png"


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


TRANSPARENT = (0, 0, 0, 0)

# Grounded 2px contact shadow (ink ramp)
SHD_DEEP = hex_rgba("#1a1226")   # ink[0]
SHD_EDGE = hex_rgba("#2b203f")   # ink[1]

# Mossy turf & rim moss cushions (foliage ramp, matching wild_frontier oak/birch anchors)
MOSS_OUT = hex_rgba("#163428")   # foliage[1] - deep moss sel-out / turf contact shade
MOSS_SHD = hex_rgba("#204c2c")   # foliage[2] - shaded turf
MOSS_MID = hex_rgba("#2f6a36")   # foliage[3] - mid forest moss
MOSS_LIT = hex_rgba("#4b8c3c")   # foliage[4] - sunlit moss
MOSS_HI = hex_rgba("#73b83e")    # foliage[5] - top-left moss highlight cluster

# Oak bark exterior (wood ramp)
BARK_CAV = hex_rgba("#1e1420")   # wood[0] - deepest under-rim hollow shadow
BARK_OUT = hex_rgba("#33202a")   # wood[1] - lower bark sel-out / bottom crease
BARK_SHD = hex_rgba("#4a2e2c")   # wood[2] - shaded lower bark / dark acorn cap shade
BARK_MID = hex_rgba("#633f2e")   # wood[3] - mid oak bark / open top-left bark sel-out
BARK_WARM = hex_rgba("#7e5536")  # wood[4] - upper-mid sunlit bark
BARK_LIT = hex_rgba("#9b6f44")   # wood[5] - sunlit upper bark ridge
BARK_HI = hex_rgba("#b88c5c")    # wood[6] - brightest upper bark crown

# Hollow cavity interior (darkwood ramp)
CAV_DEEP = hex_rgba("#22141c")   # darkwood[1] - deep hollow trough interior
CAV_MID = hex_rgba("#331e22")    # darkwood[2] - mid hollow cavity wall
CAV_LIT = hex_rgba("#462a28")    # darkwood[3] - curved inner right cavity bowl

# Cut end-grain face & carved inner trough bevel (cedar ramp)
CUT_DARK = hex_rgba("#5a3b38")   # cedar[1] - lower cut wood shade
CUT_CORE = hex_rgba("#7a543e")   # cedar[2] - heartwood core / acorn cupule cap lit
CUT_RING = hex_rgba("#9a7048")   # cedar[3] - inner wood ring
CUT_MID = hex_rgba("#b88e5c")    # cedar[4] - mid cut wood / carved trough lip
CUT_LIT = hex_rgba("#d2ac78")    # cedar[5] - sunlit sapwood / carved front bevel
CUT_HI = hex_rgba("#e6c898")     # cedar[6] - top-left sapwood highlight

# Plump amber-brown acorns/chestnuts (orange ramp, zero white speckles)
NUT_SHD = hex_rgba("#783420")    # orange[1] - deep chestnut lower-right shade
NUT_MID = hex_rgba("#d07a2c")    # orange[3] - rich plump amber-brown body
NUT_HI = hex_rgba("#e8a448")     # orange[4] - sunlit top-left warm amber highlight


def make_grid(w: int = 32, h: int = 32) -> list[list[tuple[int, int, int, int]]]:
    return [[TRANSPARENT for _ in range(w)] for _ in range(h)]


def put(grid: list[list[tuple[int, int, int, int]]], x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        grid[y][x] = c


def hspan(grid: list[list[tuple[int, int, int, int]]], y: int, x0: int, x1: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(grid, x, y, c)


def draw_acorn_upright_4x5(
    grid: list[list[tuple[int, int, int, int]]],
    ax: int,
    ay: int,
    tilt: str = "right",
) -> None:
    """Draw a 4x5px plump amber-brown acorn nestled upright inside the trough.

    2px dark cupule cap + 3px warm amber nut body; every color forms 3-5px 4-connected clusters.
    """
    if tilt == "left":
        rows = [
            [CUT_CORE, CUT_CORE, BARK_SHD, None],
            [CUT_CORE, CUT_CORE, BARK_SHD, BARK_SHD],
            [NUT_HI,   NUT_HI,   NUT_MID,  NUT_MID],
            [NUT_HI,   NUT_MID,  NUT_MID,  NUT_SHD],
            [None,     NUT_MID,  NUT_SHD,  NUT_SHD],
        ]
    else:
        rows = [
            [None,     CUT_CORE, CUT_CORE, BARK_SHD],
            [CUT_CORE, CUT_CORE, BARK_SHD, BARK_SHD],
            [NUT_HI,   NUT_HI,   NUT_MID,  NUT_MID],
            [NUT_HI,   NUT_MID,  NUT_MID,  NUT_SHD],
            [None,     NUT_MID,  NUT_SHD,  NUT_SHD],
        ]

    for dy, row in enumerate(rows):
        for dx, col in enumerate(row):
            if col is not None:
                put(grid, ax + dx, ay + dy, col)


def draw_acorn_sideways_5x4(
    grid: list[list[tuple[int, int, int, int]]],
    ax: int,
    ay: int,
    cap_side: str = "left",
) -> None:
    """Draw a 5x4px plump amber-brown acorn lying sideways on the mossy turf.

    2px wide dark cupule cap + 3px wide sunlit warm amber nut body; all clusters 3-5px.
    """
    if cap_side == "left":
        rows = [
            [CUT_CORE, CUT_CORE, NUT_HI,  NUT_HI,  None],
            [CUT_CORE, BARK_SHD, NUT_HI,  NUT_MID, NUT_MID],
            [BARK_SHD, BARK_SHD, NUT_MID, NUT_MID, NUT_SHD],
            [None,     BARK_SHD, NUT_MID, NUT_SHD, NUT_SHD],
        ]
    else:
        rows = [
            [None,    NUT_HI,  NUT_HI,  CUT_CORE, CUT_CORE],
            [NUT_HI,  NUT_MID, NUT_MID, CUT_CORE, BARK_SHD],
            [NUT_MID, NUT_MID, NUT_SHD, BARK_SHD, BARK_SHD],
            [NUT_MID, NUT_SHD, NUT_SHD, BARK_SHD, None],
        ]

    for dy, row in enumerate(rows):
        for dx, col in enumerate(row):
            if col is not None:
                put(grid, ax + dx, ay + dy, col)


def cleanup_singletons(grid: list[list[tuple[int, int, int, int]]]) -> None:
    """Merge any incidental 1px seam pixel into its closest opaque neighbor of the same ramp."""
    w, h = 32, 32
    for _ in range(4):
        vis = set()
        changed = False
        for y in range(h):
            for x in range(w):
                c = grid[y][x]
                if c[3] == 0 or (x, y) in vis:
                    continue
                comp = [(x, y)]
                vis.add((x, y))
                q = [(x, y)]
                while q:
                    cx, cy = q.pop()
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            if dx == 0 and dy == 0:
                                continue
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in vis and grid[ny][nx] == c:
                                vis.add((nx, ny))
                                comp.append((nx, ny))
                                q.append((nx, ny))
                if len(comp) == 1:
                    sx, sy = comp[0]
                    best = None
                    best_dist = 10**9
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = sx + dx, sy + dy
                        if 0 <= nx < w and 0 <= ny < h and grid[ny][nx][3] == 255:
                            nc = grid[ny][nx]
                            d = (c[0] - nc[0]) ** 2 + (c[1] - nc[1]) ** 2 + (c[2] - nc[2]) ** 2
                            if d < best_dist:
                                best_dist = d
                                best = nc
                    if best is not None:
                        grid[sy][sx] = best
                        changed = True
        if not changed:
            break


def build_sprite() -> Image.Image:
    g = make_grid(32, 32)

    # -------------------------------------------------------------------------
    # 1. Mossy forest turf mound + 2px grounded base contact shadow
    # -------------------------------------------------------------------------
    turf_spans: dict[int, tuple[int, int]] = {
        17: (24, 29),
        18: (22, 30),
        19: (1, 30),
        20: (1, 30),
        21: (1, 29),
        22: (1, 29),
        23: (2, 28),
        24: (3, 27),
        25: (4, 26),
        26: (6, 24),
        27: (9, 22),
    }

    max_turf_y_by_x: dict[int, int] = {}
    for ty, (x0, x1) in turf_spans.items():
        for x in range(x0, x1 + 1):
            if ty > max_turf_y_by_x.get(x, -1):
                max_turf_y_by_x[x] = ty

    # Clean 2px opaque grounded contact shadow directly under the mossy turf
    for x, y_bot in max_turf_y_by_x.items():
        is_outer = (x <= 3) or (x >= 28)
        c1 = SHD_EDGE if is_outer else SHD_DEEP
        c2 = SHD_EDGE
        put(g, x, y_bot + 1, c1)
        put(g, x, y_bot + 2, c2)

    # Fill mossy turf with stepped 2-5px clusters (top-left lit -> bottom-right shaded)
    for ty, (x0, x1) in turf_spans.items():
        for x in range(x0, x1 + 1):
            y_bot = max_turf_y_by_x[x]
            if ty == y_bot or x == x1 or (x == x0 and ty >= 23):
                put(g, x, ty, MOSS_OUT)
            elif ty >= y_bot - 1 or x >= x1 - 2:
                put(g, x, ty, MOSS_SHD)
            else:
                put(g, x, ty, MOSS_MID)

    # Sunlit mossy turf cushions framing the log and the 2 spilled front acorns
    hspan(g, 19, 1, 4, MOSS_LIT)
    hspan(g, 20, 1, 3, MOSS_HI)
    hspan(g, 21, 2, 4, MOSS_LIT)

    # Continuous lush moss strip along the front base of the log (separates acorns from log!)
    hspan(g, 21, 7, 19, MOSS_LIT)
    hspan(g, 22, 6, 15, MOSS_LIT)
    hspan(g, 23, 5, 8, MOSS_LIT)
    hspan(g, 20, 20, 24, MOSS_LIT)
    hspan(g, 21, 20, 23, MOSS_MID)

    hspan(g, 18, 27, 29, MOSS_LIT)
    hspan(g, 19, 26, 28, MOSS_LIT)

    # -------------------------------------------------------------------------
    # 2. Chunky 3/4 hollowed oak trough log (angled front-left -> back-right, y=5..20)
    # -------------------------------------------------------------------------
    def front_profile(x: int) -> tuple[int, int]:
        if x <= 13:
            return (16, 20)
        if x <= 19:
            # Shallow boar-worn spillway dip in the front trough rim
            return (17, 20)
        if x <= 22:
            return (15, 19)
        return (14, 18)

    # 2A. Upper / back sunlit bark rim (x=7..28, sloping from y=8 up to y=5)
    hspan(g, 8, 7, 10, BARK_MID)
    hspan(g, 9, 7, 10, BARK_LIT)

    hspan(g, 7, 14, 21, BARK_WARM)
    hspan(g, 8, 14, 17, BARK_HI)
    hspan(g, 8, 18, 21, BARK_LIT)
    hspan(g, 9, 14, 20, BARK_WARM)

    # Rounded cylindrical oak butt closing the back-right end (x=25..28, y=6..17)
    hspan(g, 6, 25, 26, BARK_WARM)
    hspan(g, 7, 25, 27, BARK_LIT)
    hspan(g, 8, 25, 28, BARK_LIT)
    hspan(g, 9, 25, 28, BARK_WARM)
    hspan(g, 10, 25, 27, BARK_WARM)
    put(g, 28, 10, BARK_MID)
    for ry in range(11, 15):
        hspan(g, ry, 25, 27, BARK_MID)
        put(g, 28, ry, BARK_SHD)
    hspan(g, 15, 25, 26, BARK_SHD)
    put(g, 27, 15, BARK_OUT)
    hspan(g, 16, 25, 27, BARK_OUT)

    # Lush moss cushion #1 draped over upper-left bark rim (x=9..14, y=6..9)
    hspan(g, 6, 10, 13, MOSS_LIT)
    hspan(g, 7, 9, 11, MOSS_HI)
    hspan(g, 7, 12, 14, MOSS_LIT)
    hspan(g, 8, 9, 12, MOSS_LIT)
    hspan(g, 8, 13, 14, MOSS_MID)
    hspan(g, 9, 10, 13, MOSS_MID)

    # Lush moss cushion #2 draped over upper-right bark shoulder (x=21..26, y=5..8)
    hspan(g, 5, 22, 25, MOSS_LIT)
    hspan(g, 6, 21, 23, MOSS_HI)
    hspan(g, 6, 24, 25, MOSS_LIT)
    hspan(g, 7, 21, 23, MOSS_LIT)
    hspan(g, 7, 24, 25, MOSS_MID)
    hspan(g, 8, 22, 24, MOSS_MID)

    # 2B. Deep dark hollowed interior cavity (x=8..25, zero gaps down to lip_y - 1)
    for x in range(8, 26):
        lip_y, _ = front_profile(x)
        cy0 = 10 if x <= 19 else 9
        cy1 = lip_y - 1
        for y in range(cy0, cy1 + 1):
            if y <= cy0 + 1:
                put(g, x, y, BARK_CAV)
            elif x >= 24:
                put(g, x, y, CAV_LIT)
            elif y >= cy1 - 1:
                put(g, x, y, CAV_MID)
            else:
                put(g, x, y, CAV_DEEP)

    # 2C. Front carved wood trough lip + chunky furrowed oak bark belly (x=8..25)
    for x in range(8, 26):
        lip_y, bot_y = front_profile(x)
        lip_col = CUT_LIT if x in (8, 9, 10, 11, 12, 20, 21, 22) else CUT_MID
        put(g, x, lip_y, lip_col)

        for y in range(lip_y + 1, bot_y + 1):
            dy = y - lip_y
            if y == bot_y:
                put(g, x, y, BARK_OUT)
            elif dy == 1:
                put(g, x, y, BARK_LIT if (x <= 13 or x in (20, 21, 22)) else BARK_WARM)
            elif dy == 2:
                put(g, x, y, BARK_WARM if x <= 12 else BARK_MID)
            else:
                put(g, x, y, BARK_SHD)

    # Small moss patch wrapping onto lower-right log side (x=23..26, y=15..17)
    hspan(g, 15, 24, 26, MOSS_LIT)
    hspan(g, 16, 23, 26, MOSS_MID)
    hspan(g, 17, 23, 25, MOSS_SHD)

    # -------------------------------------------------------------------------
    # 3. Elliptical 3/4 wood end-grain cut face on the left (x=2..8, y=9..21)
    # -------------------------------------------------------------------------
    end_face: dict[int, list[tuple[int, tuple[int, int, int, int]]]] = {
        9:  [(4, BARK_WARM), (5, BARK_WARM), (6, BARK_MID)],
        10: [(3, BARK_WARM), (4, CUT_HI), (5, CUT_HI), (6, CUT_LIT), (7, BARK_MID)],
        11: [(2, BARK_MID), (3, CUT_HI), (4, CUT_HI), (5, CUT_LIT), (6, CUT_LIT), (7, BARK_MID)],
        12: [(2, BARK_MID), (3, CUT_LIT), (4, CUT_LIT), (5, CUT_MID), (6, CUT_MID), (7, BARK_SHD)],
        13: [(2, BARK_MID), (3, CUT_LIT), (4, CUT_MID), (5, CUT_RING), (6, CUT_RING), (7, CUT_RING), (8, BARK_SHD)],
        14: [(2, BARK_MID), (3, CUT_LIT), (4, CUT_MID), (5, CUT_CORE), (6, CUT_CORE), (7, CUT_RING), (8, BARK_SHD)],
        15: [(2, BARK_SHD), (3, CUT_MID), (4, CUT_MID), (5, CUT_CORE), (6, CUT_CORE), (7, CUT_LIT), (8, CUT_LIT)],
        16: [(2, BARK_SHD), (3, CUT_MID), (4, CUT_MID), (5, CUT_RING), (6, CUT_LIT), (7, CUT_LIT), (8, CUT_LIT)],
        17: [(2, BARK_SHD), (3, CUT_MID), (4, CUT_RING), (5, CUT_RING), (6, CUT_CORE), (7, CUT_CORE), (8, BARK_WARM)],
        18: [(2, BARK_OUT), (3, CUT_RING), (4, CUT_RING), (5, CUT_CORE), (6, CUT_DARK), (7, CUT_DARK), (8, BARK_SHD)],
        19: [(3, BARK_OUT), (4, CUT_RING), (5, CUT_DARK), (6, CUT_DARK), (7, CUT_DARK), (8, BARK_OUT)],
        20: [(3, BARK_OUT), (4, CUT_DARK), (5, CUT_DARK), (6, CUT_DARK), (7, BARK_OUT)],
        21: [(4, BARK_OUT), (5, BARK_OUT), (6, BARK_OUT)],
    }
    for ey, pixels in end_face.items():
        for ex, col in pixels:
            put(g, ex, ey, col)

    # -------------------------------------------------------------------------
    # 4. Five large, distinct plump amber-brown acorns / chestnuts
    #    - 3 upright 4x5px acorns nestled inside the dark hollow trough
    #    - 2 sideways 5x4px acorns spilled onto the mossy turf in front
    # -------------------------------------------------------------------------
    # Acorn #1: inside left of hollow trough (x=9..12, y=11..15)
    draw_acorn_upright_4x5(g, 9, 11, tilt="left")
    put(g, 8, 15, CAV_DEEP)
    put(g, 9, 15, CAV_DEEP)

    # Acorn #2: inside center of hollow trough above spillway (x=15..18, y=11..15)
    draw_acorn_upright_4x5(g, 15, 11, tilt="right")

    # Acorn #3: inside upper-right of hollow trough (x=21..24, y=9..13)
    draw_acorn_upright_4x5(g, 21, 9, tilt="left")

    # Acorn #4: spilled sideways onto front-left mossy turf (x=9..13, y=22..25, 5x4px)
    # Separated from log bottom (y=20) by sunlit green moss at y=21!
    draw_acorn_sideways_5x4(g, 9, 22, cap_side="left")
    hspan(g, 26, 10, 13, MOSS_OUT)  # grounded turf contact shade under Acorn #4

    # Acorn #5: spilled sideways onto front-right mossy turf (x=16..20, y=21..24, 5x4px)
    # Separated from log bottom by green moss, cap on right, nut pointing left!
    draw_acorn_sideways_5x4(g, 16, 21, cap_side="right")
    hspan(g, 25, 16, 19, MOSS_OUT)  # grounded turf contact shade under Acorn #5

    # Clean up any incidental 1px seam singletons while keeping all 2-5px clusters crisp
    cleanup_singletons(g)

    im = Image.new("RGBA", (32, 32), TRANSPARENT)
    flat = [px for row in g for px in row]
    im.putdata(flat)

    pal_data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed = {
        (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
        for ramp in pal_data["ramps"].values()
        for h in ramp
    }
    for y in range(32):
        for x in range(32):
            r, gr, b, a = im.getpixel((x, y))
            assert a in (0, 255), f"Non-binary alpha at ({x},{y}): {a}"
            if a == 255:
                assert (r, gr, b) != (0, 0, 0), f"Pure black at ({x},{y})"
                assert (r, gr, b) in allowed, f"Off-palette {(r, gr, b)} at ({x},{y})"

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT_PATH)
    print(f"Wrote {OUT_PATH} ({im.size[0]}x{im.size[1]})")
    return im


if __name__ == "__main__":
    build_sprite()
