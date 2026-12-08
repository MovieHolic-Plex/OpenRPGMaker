#!/usr/bin/env python3
"""Wild-Frontier Wave 1 — Round 2 Batch 1: Bridges, Wooden Raft & Lakeside Pier Kit.

Crafts 7 iconic 3/4 top-down Hyrule highland crossing & watercraft hero sprites
using genuine object-gen-v2 Carbon 4 Medium pixel craft locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255):
  1. stone-arch-bridge-ew.png      (48x32, 3x2)
  2. stone-arch-bridge-ns.png      (32x48, 2x3)
  3. wood-plank-bridge-ew.png      (48x32, 3x2)
  4. rope-suspension-bridge-ew.png (64x32, 4x2)
  5. log-footbridge-ew.png         (48x16, 3x1)
  6. korok-raft.png                (32x32, 2x2)
  7. lakeside-pier-ns.png          (32x48, 2x3)

Also renders a 4x zoomed Visual QA diorama (`r2_b1_bridges_4x.png`) over live
`crystal-brook` 47-blob water tiles alongside `ruined-temple-arch.png` and
`24x32` RPG characters from `FantasyPeople1.png`.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OBJGEN_ROOT = WORKSPACE / "harness" / "object-gen-v2"
sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain import canon_mask  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"
RUIN_ARCH_PATH = WORKSPACE / "tiledata" / "wild-frontier" / "props" / "ruins" / "ruined-temple-arch.png"
BROOK_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "terrain" / "crystal-brook"
OUT_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "props" / "bridges"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "1215d1df389046c18c14329ef8e6783cda7be00ee4378020db0a7caae29fa63b/"
    "antigravity-acp/brain/2a245a3e-da0d-44c2-91fa-33cfc9f91534/"
    "scratch/wild_frontier_vqa/r2_b1_bridges_4x.png"
)

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, hexes in raw.items():
        out[k] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


R = load_ramps()


def h2d(x: int, y: int, seed: int = 0) -> float:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65536.0


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = CLEAR if col is None else col

    def put_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hspan(self, y: int, x0: int, x1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vspan(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.put(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


# ==============================================================================
# Shared Palette Ramps (1:1 Material Harmony with Hyrule Ruins & Highland Timber)
# ==============================================================================
# Weathered Hyrule Limestone (matches ruined-temple-arch.png)
S_OUT = R["stone"][0]       # #2b203f deep stone contour / arch vault shadow
S_SHD = R["stone"][1]       # #4a3a52 carved mortar groove / arch soffit shade
S_DRK = R["stone"][2]       # #6d6363 shaded ashlar face
S_MID = R["stone"][3]       # #928484 weathered mid limestone
S_AGE = R["flagstone"][3]   # #7e7c68 olive-aged flagstone
S_WARM = R["flagstone"][4]  # #9c9a82 warm weathered ashlar
S_PALE = R["stone"][4]      # #aa9a94 pale limestone face
S_FLIT = R["flagstone"][5]  # #bab8a0 sunlit warm stone
S_LIT = R["stone"][5]       # #c4b8ac sunlit limestone
S_TOP = R["stone"][6]       # #dcd4c4 bright 3/4 coping top
S_CRM = R["cream"][4]       # #e4d6a8 warm sun-bleached crest
S_CREST = R["cream"][5]     # #f2e8c4 top-left specular stone bevel

# Highland Cedar, Weathered Timber & Bark
W_OUT = R["darkwood"][0]    # #140c14 deepest bark/timber shadow contour (non-black)
W_DP1 = R["darkwood"][1]    # #22141c deep under-plank / crevice shadow
W_DP2 = R["darkwood"][2]    # #331e22 dark wet timber / bark furrow
W_DRK = R["wood"][2]        # #4a2e2c shaded beam face
W_MID = R["wood"][3]        # #633f2e mid weathered oak/timber
W_WRM = R["wood"][4]        # #7e5536 warm weathered plank
W_LIT = R["wood"][5]        # #9b6f44 lit plank grain
W_HI = R["wood"][6]         # #b88c5c bright wood edge

C_SHD = R["cedar"][1]       # #5a3b38 shaded cedar rail
C_DRK = R["cedar"][2]       # #7a543e calm cedar deck base
C_MID = R["cedar"][3]       # #9a7048 mid cedar plank
C_LIT = R["cedar"][4]       # #b88e5c sunlit cedar rail
C_TOP = R["cedar"][5]       # #d2ac78 bright 3/4 post end-grain
C_CRE = R["cedar"][6]       # #e6c898 crisp sapwood highlight

# Braided Hemp Rope & Cloth Sail
RP_OUT = R["straw"][0]      # #3c3020 dark rope under-outline
RP_SHD = R["straw"][1]      # #5f5230 rope braid shadow
RP_MID = R["straw"][2]      # #857644 weathered hemp mid
RP_LIT = R["straw"][3]      # #aa9c5c sunlit hemp strand
RP_HI = R["straw"][4]       # #cabe7c golden hemp twist highlight
RP_TOP = R["straw"][5]      # #e4dca4 bright rope knot highlight

CL_SHD = R["cream"][1]      # #857466 deep sail fold shadow
CL_DRK = R["cream"][2]      # #ab9a78 shaded canvas
CL_MID = R["cream"][3]      # #cdbd92 mid cream sail cloth
CL_LIT = R["cream"][4]      # #e4d6a8 warm lit sail belly
CL_HI = R["cream"][5]       # #f2e8c4 sunlit cream canvas
CL_TOP = R["cream"][6]      # #faf3dc bright billowed sail crest

# Highland Moss, Emerald Foliage & Brook Water Contact
M_DEEP = R["moss"][0]       # #232a1c deep damp moss shadow
M_DRK = R["moss"][1]        # #3a4526 dark wet moss
M_MID = R["moss"][2]        # #566432 highland moss mid
M_LIT = R["moss"][3]        # #768644 sunlit moss tuft
M_HI = R["moss"][4]         # #98a85e bright moss crest

F_OUT = R["foliage"][0]     # #0e2024 deep ground/water contact shadow
F_DEEP = R["foliage"][1]    # #163428 deep leaf shadow
F_DRK = R["foliage"][2]     # #204c2c dark leaf
F_MID = R["foliage"][3]     # #2f6a36 emerald leaf mid
F_LIT = R["foliage"][4]     # #4b8c3c sunlit leaf
F_HI = R["foliage"][5]      # #73b83e bright sprout accent
G_EM = R["green"][3]        # #3c9858 Korok leaf emerald
G_HI = R["green"][4]        # #68bc74 Korok leaf bright vein

WT_SHD = R["teal"][0]       # #0c2a34 deep water piling/arch contact shadow
WT_DRK = R["teal"][1]       # #144a50 submerged piling waterline
WT_MID = R["teal"][2]       # #20706c brook water lap
WT_GLINT = R["glass"][5]    # #86b8c8 subtle water ripple glint

ST_OUT = R["steel"][0]      # #1c1c2c iron hardware contour
ST_DRK = R["steel"][2]      # #484a58 iron cleat shadow
ST_MID = R["steel"][3]      # #646874 iron bolt / cleat mid
ST_LIT = R["steel"][5]      # #a8aeb0 iron highlight


def paint_stone_newel_pier(
    cv: Canvas, x0: int, y0: int, w: int, top_h: int, front_h: int, *, mossy: bool = True
) -> None:
    """Sculpts a 3/4 carved weathered Hyrule limestone bridge newel bollard."""
    x1 = x0 + w - 1
    y_lip = y0 + top_h
    y1 = y_lip + front_h - 1

    # Outer contour
    cv.rect(x0, y0, x1, y1, S_OUT)

    # 3/4 horizontal cap plane
    for y in range(y0 + 1, y_lip):
        for x in range(x0 + 1, x1):
            if y == y0 + 1 and x < x1 - 1:
                c = S_CREST
            elif x == x0 + 1:
                c = S_CREST if y == y0 + 1 else S_TOP
            elif x == x1 - 1:
                c = S_MID
            elif y == y_lip - 1:
                c = S_LIT
            else:
                c = S_TOP
            cv.put(x, y, c)

    # Subtle carved finial pad in cap center
    if w >= 6 and top_h >= 4:
        cv.put(x0 + 2, y0 + 1, S_CREST)
        cv.put(x0 + 3, y0 + 2, S_FLIT)

    # South-facing vertical ashlar face
    for y in range(y_lip, y1):
        for x in range(x0 + 1, x1):
            if y == y_lip:
                c = S_SHD if x == x1 - 1 else S_DRK
            elif x == x0 + 1:
                c = S_LIT if y < y1 - 1 else S_PALE
            elif x == x1 - 1:
                c = S_DRK if y < y1 - 1 else S_SHD
            elif y == y_lip + (front_h // 2):
                c = S_AGE if (x + y) % 2 == 0 else S_DRK
            else:
                c = S_FLIT if (x + y) % 2 == 0 else S_PALE
            cv.put(x, y, c)

    if mossy and w >= 5:
        cv.put(x1 - 2, y0 + 1, M_HI)
        cv.put(x1 - 1, y0 + 1, M_LIT)
        cv.put(x1 - 1, y0 + 2, M_MID)
        if front_h >= 4:
            cv.put(x0 + 1, y1 - 1, M_MID)
            cv.put(x0 + 2, y1 - 1, M_DRK)


def paint_timber_post(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    *,
    rope_ys: tuple[int, ...] = (),
    moss_bottom: bool = False,
) -> None:
    """Sculpts a 3/4 cylindrical timber post with end-grain top cap & rope wraps."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    if h < 4 or w < 3:
        return

    # Top 3px: 3/4 cut end-grain cap
    cv.hspan(y0, x0 + 1, x1 - 1, W_DP2)
    cv.put(x0, y0 + 1, W_DP2)
    cv.put(x1, y0 + 1, W_OUT)
    for x in range(x0 + 1, x1):
        cv.put(x, y0 + 1, C_CRE if x == x0 + 1 else C_TOP)
    cv.put(x0, y0 + 2, W_DP2)
    cv.put(x1, y0 + 2, W_OUT)
    for x in range(x0 + 1, x1):
        cv.put(x, y0 + 2, C_MID if x == (x0 + x1) // 2 else C_LIT)

    # Vertical shaft
    for y in range(y0 + 3, y1 + 1):
        for x in range(x0, x1 + 1):
            if x == x0:
                c = W_DP2 if y < y1 else W_OUT
            elif x == x1:
                c = W_OUT
            elif x == x0 + 1:
                c = C_LIT if (y % 4 != 0) else W_LIT
            elif x == x1 - 1 and w >= 5:
                c = W_DRK
            else:
                c = W_WRM if (y + x) % 3 != 0 else W_MID
            cv.put(x, y, c)
    cv.hspan(y1, x0, x1, W_OUT)

    # Braided hemp rope wraps
    for ry in rope_ys:
        for dy in (0, 1):
            yy = ry + dy
            if y0 + 2 < yy < y1:
                cv.put(x0, yy, RP_OUT)
                cv.put(x1, yy, RP_OUT)
                for x in range(x0 + 1, x1):
                    twist = (x + dy) % 2 == 0
                    if x == x0 + 1:
                        rc = RP_TOP if twist else RP_HI
                    elif x == x1 - 1:
                        rc = RP_SHD if not twist else RP_MID
                    else:
                        rc = RP_HI if twist else RP_LIT
                    cv.put(x, yy, rc)

    if moss_bottom and h >= 7:
        cv.put(x0 + 1, y1 - 2, M_LIT)
        cv.put(x0 + 1, y1 - 1, M_MID)
        if w >= 4:
            cv.put(x0 + 2, y1 - 1, M_DRK)
            cv.put(x0 + 2, y1 - 2, M_MID)
        cv.hspan(y1, x0, x1, WT_SHD)


# ==============================================================================
# 1. stone-arch-bridge-ew.png (48x32, 3x2)
# ==============================================================================
def gen_stone_arch_bridge_ew() -> Image.Image:
    """Classic Hyrule weathered stone arch bridge spanning East–West (48x32)."""
    cv = Canvas(48, 32)

    def arch_lift(x: int) -> int:
        if 16 <= x <= 31:
            return 2
        if 8 <= x <= 39:
            return 1
        return 0

    # 1) Walkable cambered weathered flagstone deck + approach aprons (x=0..47)
    for x in range(48):
        lift = arch_lift(x)
        y_top = 8 - lift
        y_bot = 21 - lift
        for y in range(y_top, y_bot + 1):
            # Subtle low-contrast ashlar flagstone coursing (calm figure-ground!)
            ry = y + lift
            course = (ry - 8) // 3
            stagger = (course * 5) % 9
            is_vjoint = ((x + stagger) % 9 == 0) and (2 < x < 45)
            is_hjoint = ((ry - 8) % 3 == 0) and (ry > 8)

            if ry == 8:
                # Shadow cast by north parapet onto northern deck curb
                c = S_DRK if x % 6 != 0 else S_SHD
            elif ry == 9:
                c = M_MID if x in (9, 10, 35, 36) else S_AGE
            elif ry == 21:
                c = S_DRK
            elif is_hjoint or is_vjoint:
                c = S_AGE if (x + ry) % 3 != 0 else S_DRK
            else:
                h = h2d(x // 2, course, 17)
                if 15 <= x <= 32 and h > 0.45:
                    c = S_FLIT if h < 0.78 else S_LIT
                elif h < 0.28:
                    c = S_AGE
                elif h < 0.68:
                    c = S_WARM
                else:
                    c = S_PALE
            cv.put(x, y, c)

        # Beveled threshold curb stones at West (x=0..1) and East (x=46..47) approaches
        if x in (0, 47):
            cv.put(x, y_top, S_SHD)
            cv.put(x, y_bot, S_SHD)
            for y in range(y_top + 1, y_bot):
                cv.put(x, y, S_LIT if x == 0 and y % 3 != 0 else S_MID)
        elif x in (1, 46):
            for y in range(y_top + 1, y_bot):
                if y % 4 == 0:
                    cv.put(x, y, S_DRK)

    # 2) North curved mossy limestone low parapet (x=6..41)
    for x in range(6, 42):
        lift = arch_lift(x)
        yn = 3 - lift
        joint = x in (12, 18, 24, 30, 36)
        moss_spot = x in (13, 14, 29, 30, 31)

        cv.put(x, yn, S_OUT)
        if moss_spot:
            cv.put(x, yn + 1, M_HI if x in (13, 30) else M_LIT)
            cv.put(x, yn + 2, M_LIT if x in (13, 30) else M_MID)
            cv.put(x, yn + 3, M_DRK)
        elif joint:
            cv.put(x, yn + 1, S_MID)
            cv.put(x, yn + 2, S_DRK)
            cv.put(x, yn + 3, S_SHD)
        else:
            cv.put(x, yn + 1, S_CREST if (14 <= x <= 33 and x % 6 != 1) else S_TOP)
            cv.put(x, yn + 2, S_TOP if x < 34 else S_LIT)
            cv.put(x, yn + 3, S_PALE if x % 2 == 0 else S_FLIT)
        # Inner south-facing parapet cheek
        cv.put(x, yn + 4, S_DRK if not joint else S_SHD)

    # 3) South curved parapet + 3/4 spandrel wall + radial voussoir arch & shadowed soffit
    for x in range(6, 42):
        lift = arch_lift(x)
        ys = 20 - lift
        joint = x in (11, 17, 23, 25, 31, 37)
        moss_spot = x in (10, 11, 18, 35, 36)

        # Parapet coping top (ys..ys+3)
        cv.put(x, ys, S_SHD if joint else S_DRK)
        if moss_spot:
            cv.put(x, ys + 1, M_HI if x in (10, 35) else M_LIT)
            cv.put(x, ys + 2, M_MID)
        elif joint:
            cv.put(x, ys + 1, S_MID)
            cv.put(x, ys + 2, S_DRK)
        else:
            cv.put(x, ys + 1, S_CREST if 15 <= x <= 32 else S_TOP)
            cv.put(x, ys + 2, S_LIT if x % 3 != 0 else S_FLIT)
        cv.put(x, ys + 3, S_SHD)

        # Arch opening geometry across central water span (x=11..36)
        # Semicircular/segmental arch soffit rising from y=30 at x=11,36 up to y=24 at x=23..24
        dx = (x - 23.5) / 13.0
        if abs(dx) <= 1.0:
            arch_rise = int(round(6.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            y_soffit = 30 - arch_rise
        else:
            y_soffit = 32

        # Paint spandrel masonry down to arch ring
        for y in range(ys + 4, min(31, y_soffit)):
            is_keystone = (22 <= x <= 25) and (y >= y_soffit - 3)
            is_voussoir = (abs(dx) <= 1.02) and (y >= y_soffit - 2)
            if is_keystone:
                if x in (22, 25):
                    c = S_SHD
                else:
                    c = S_TOP if y == y_soffit - 3 else S_LIT
            elif is_voussoir:
                v_joint = int(round((dx + 1.0) * 5.5)) != int(round(((x - 1 - 23.5) / 13.0 + 1.0) * 5.5))
                if v_joint:
                    c = S_SHD
                else:
                    c = S_FLIT if dx < 0.2 else S_PALE
            else:
                # Spandrel ashlar courses
                sp_joint = ((y % 3 == 0) or ((x + (y // 3) * 4) % 7 == 0))
                if sp_joint:
                    c = S_DRK if y < 28 else S_SHD
                elif y >= 29 and x in (7, 8, 9, 38, 39, 40):
                    c = M_MID if y == 29 else M_DRK
                else:
                    c = S_WARM if (x + y) % 2 == 0 else S_MID
            cv.put(x, y, c)

        # Arch outer intrados contour + 3/4 recessed shadowed barrel-vault soffit beneath!
        if 11 <= x <= 36 and y_soffit <= 30:
            cv.put(x, y_soffit, S_OUT)
            # In 3/4 view with top-left light, the west inner arch cheek (x=12..21) shows deeper barrel vault thickness!
            vault_depth = 4 if x <= 17 else (3 if x <= 25 else 2)
            for vy in range(y_soffit + 1, min(32, y_soffit + 1 + vault_depth)):
                if vy == 31 and 17 <= x <= 30:
                    # Keep central bottom arch throat transparent so brook water flows cleanly underneath!
                    continue
                vc = S_OUT if (vy == y_soffit + 1 or x >= 31) else (S_SHD if x <= 20 else S_OUT)
                cv.put(x, vy, vc)

        # Abutment waterline footing on West (x=6..11) and East (x=36..41)
        if x <= 11 or x >= 36:
            cv.put(x, 30, M_DRK if x in (8, 9, 38, 39) else S_OUT)
            cv.put(x, 31, WT_SHD)

    # 4) Four carved Hyrule limestone corner newel bollards (West & East, North & South)
    paint_stone_newel_pier(cv, 1, 1, 6, 4, 5, mossy=True)    # NW bollard (y=1..9)
    paint_stone_newel_pier(cv, 41, 1, 6, 4, 5, mossy=True)   # NE bollard (y=1..9)
    paint_stone_newel_pier(cv, 1, 19, 6, 4, 8, mossy=True)   # SW bollard + abutment pier (y=19..30)
    paint_stone_newel_pier(cv, 41, 19, 6, 4, 8, mossy=True)  # SE bollard + abutment pier (y=19..30)
    cv.hspan(31, 1, 6, F_OUT)
    cv.hspan(31, 41, 46, F_OUT)

    # Trailing emerald ivy vine hanging off the SW spandrel & arch springer
    for vx, vy, vc in [
        (10, 22, F_LIT), (10, 23, F_MID), (11, 24, F_HI),
        (11, 25, F_MID), (12, 26, F_DRK), (36, 22, F_LIT), (36, 23, F_MID),
    ]:
        cv.put(vx, vy, vc)

    return cv.im


# ==============================================================================
# 2. stone-arch-bridge-ns.png (32x48, 2x3)
# ==============================================================================
def gen_stone_arch_bridge_ns() -> Image.Image:
    """Matching weathered Hyrule limestone arch bridge spanning North–South (32x48)."""
    cv = Canvas(32, 48)

    # 1) Walkable weathered flagstone deck (x=8..23, y=0..47)
    for y in range(48):
        # Camber lighting: sun-kissed central crown (y=16..31), cooler approaches at N & S
        crown = 1.0 - min(1.0, abs(y - 23.5) / 22.0)
        row_course = y // 4
        is_hjoint = (y % 4 == 0) and (2 < y < 45)
        stagger = (row_course * 5) % 7

        for x in range(8, 24):
            is_vjoint = ((x + stagger) % 7 == 0) and (9 < x < 22)
            if y in (0, 47):
                # Threshold curb sill
                c = S_SHD if x in (8, 23) else (S_LIT if y == 0 and x < 20 else S_MID)
            elif x == 8:
                # Soft shadow cast by West parapet onto western curb edge
                c = S_DRK if y % 5 != 0 else S_SHD
            elif x == 9 and y in (11, 12, 34, 35):
                c = M_MID if y in (11, 34) else M_DRK
            elif x == 23:
                # Crisp base seam against East inner parapet
                c = S_AGE
            elif is_hjoint or is_vjoint:
                c = S_AGE if (x + y) % 3 != 0 else S_DRK
            else:
                h = h2d(x // 2, row_course, 43)
                if crown > 0.55 and h > 0.35:
                    c = S_LIT if h > 0.72 else S_FLIT
                elif h < 0.25:
                    c = S_AGE
                elif h < 0.68:
                    c = S_WARM
                else:
                    c = S_PALE
            cv.put(x, y, c)

    # 2) West & East beveled curved/cambered stone parapets (y=7..40)
    for y in range(7, 41):
        # Slight outward arch swell over the central span (y=15..32)
        swell = 1 if 15 <= y <= 32 else 0
        joint = y in (13, 19, 24, 30, 36)
        moss_w = y in (14, 15, 31)
        moss_e = y in (18, 19, 35)

        # --- West Parapet (x = 3-swell .. 8) ---
        wx0 = 3 - swell
        cv.put(wx0, y, S_OUT)
        if moss_w:
            cv.put(wx0 + 1, y, M_HI if y == 14 else M_LIT)
            cv.put(wx0 + 2, y, M_LIT)
            cv.put(wx0 + 3, y, M_MID)
            cv.put(wx0 + 4, y, M_DRK)
        elif joint:
            for dx in range(1, 5):
                cv.put(wx0 + dx, y, S_DRK if dx >= 3 else S_MID)
        else:
            cv.put(wx0 + 1, y, S_CREST if 14 <= y <= 33 else S_TOP)
            cv.put(wx0 + 2, y, S_TOP)
            cv.put(wx0 + 3, y, S_LIT if y % 2 == 0 else S_FLIT)
            cv.put(wx0 + 4, y, S_PALE)
        if swell:
            cv.put(7, y, S_MID if not joint else S_DRK)
        # Inner east-facing curb cheek of west parapet
        cv.put(8, y, S_SHD if joint else S_DRK)

        # --- East Parapet (x = 23 .. 28+swell) ---
        ex1 = 28 + swell
        # Sunlit west-facing inner curb cheek facing the walkway
        cv.put(23, y, S_MID if joint else S_LIT)
        if moss_e:
            cv.put(24, y, M_HI if y == 18 else M_LIT)
            cv.put(25, y, M_LIT)
            cv.put(26, y, M_MID)
            cv.put(27, y, M_DRK)
        elif joint:
            for xx in range(24, ex1 - 1):
                cv.put(xx, y, S_MID if xx == 24 else S_DRK)
        else:
            cv.put(24, y, S_CREST if 15 <= y <= 32 else S_TOP)
            cv.put(25, y, S_TOP if y % 3 != 0 else S_LIT)
            cv.put(26, y, S_FLIT)
            if swell:
                cv.put(27, y, S_PALE)
        # Shaded outer east spandrel masonry + subtle side arch vault recess!
        if 17 <= y <= 30:
            # Recessed side arch shadow under the cambered east spandrel!
            cv.put(ex1 - 1, y, S_SHD if 20 <= y <= 27 else S_DRK)
            cv.put(ex1, y, S_OUT)
            if 19 <= y <= 28:
                cv.put(ex1 + 1, y, WT_SHD)
        else:
            cv.put(ex1 - 1, y, S_DRK if y % 3 != 0 else S_SHD)
            cv.put(ex1, y, S_OUT)
            cv.put(ex1 + 1, y, WT_SHD if 12 <= y <= 35 else F_OUT)

    # 3) Four carved Hyrule corner newel piers (NW, NE, SW, SE)
    paint_stone_newel_pier(cv, 2, 0, 6, 4, 5, mossy=True)    # NW (x=2..7, y=0..8)
    paint_stone_newel_pier(cv, 24, 0, 6, 4, 5, mossy=True)   # NE (x=24..29, y=0..8)
    paint_stone_newel_pier(cv, 2, 38, 6, 4, 5, mossy=True)   # SW (x=2..7, y=38..46)
    paint_stone_newel_pier(cv, 24, 38, 6, 4, 5, mossy=True)  # SE (x=24..29, y=38..46)
    cv.hspan(47, 2, 7, F_OUT)
    cv.hspan(47, 24, 29, F_OUT)

    # Subtle ivy leaves on SW/SE bollards
    cv.put(7, 41, F_LIT)
    cv.put(7, 42, F_MID)
    cv.put(24, 41, F_MID)

    return cv.im


# ==============================================================================
# 3. wood-plank-bridge-ew.png (48x32, 3x2)
# ==============================================================================
def gen_wood_plank_bridge_ew() -> Image.Image:
    """Rustic highland timber plank footbridge spanning East–West (48x32)."""
    cv = Canvas(48, 32)

    def camber(x: int) -> int:
        return 1 if 13 <= x <= 34 else 0

    # 1) Under-deck support stringer beam, knee braces & bank pilings (y=22..31)
    # Bank pilings (behind/under end posts at x=3..6 and x=41..44)
    paint_timber_post(cv, 3, 22, 4, 9, moss_bottom=True)
    paint_timber_post(cv, 41, 22, 4, 9, moss_bottom=True)

    # Diagonal timber knee-braces supporting the central span from the bank pilings
    for step in range(7):
        # West knee brace (x=7..13, y=29..24)
        bx_w = 7 + step
        by_w = 29 - (step * 5) // 6
        cv.put(bx_w, by_w - 1, W_MID)
        cv.put(bx_w, by_w, W_DRK)
        cv.put(bx_w, by_w + 1, W_OUT)
        # East knee brace (x=40..34, y=29..24)
        bx_e = 40 - step
        by_e = 29 - (step * 5) // 6
        cv.put(bx_e, by_e - 1, W_MID)
        cv.put(bx_e, by_e, W_DRK)
        cv.put(bx_e, by_e + 1, W_OUT)

    # Main longitudinal under-deck girder beam (x=3..44)
    for x in range(3, 45):
        cb = camber(x)
        yg = 23 - cb
        cv.put(x, yg, W_DP1)
        cv.put(x, yg + 1, W_MID if x % 5 != 0 else W_DRK)
        cv.put(x, yg + 2, W_DRK)
        cv.put(x, yg + 3, W_OUT)
        # Soft water/arch shadow just below central beam (leaving y=27..31 open for water!)
        if 14 <= x <= 33:
            cv.put(x, yg + 4, WT_SHD)

    # 2) North wooden side railing + balusters (y=2..9)
    # Mid-north post behind deck
    paint_timber_post(cv, 22, 1, 4, 9, rope_ys=(4,))
    for x in range(5, 43):
        cb = camber(x)
        yr = 3 - cb
        # Baluster uprights at x=13, 34
        if x in (13, 14, 33, 34):
            for by in range(yr + 2, 10 - cb):
                cv.put(x, by, C_MID if x in (13, 33) else W_DRK)
        # Top cedar handrail
        if not (22 <= x <= 25):
            cv.put(x, yr, W_DP2)
            cv.put(x, yr + 1, C_TOP if 12 <= x <= 35 else C_LIT)
            cv.put(x, yr + 2, C_MID)
            cv.put(x, yr + 3, W_DP1)
            # Lower north guard rail
            cv.put(x, yr + 5, C_DRK)

    # 3) Walkable lashed cedar plank deck + threshold ramps (x=0..47, y=9..22)
    # Threshold split-log approach ramps at x=0..2 and x=45..47
    for x in (0, 1, 2, 45, 46, 47):
        for y in range(10, 22):
            if y in (10, 21):
                cv.put(x, y, W_DP2)
            elif x in (0, 47):
                cv.put(x, y, W_DRK if y % 3 == 0 else C_DRK)
            else:
                cv.put(x, y, C_MID if (x + y) % 3 != 0 else W_WRM)

    # Transverse N–S cedar boards across x=3..44 (3px wide planks + 1px dark seam)
    plank_idx = 0
    for px0 in range(3, 45, 4):
        pw = min(3, 45 - px0)
        cb = camber(px0 + 1)
        # Subtle 1px hand-hewn board length variation on south skirt
        jit_n = 1 if (plank_idx % 5 == 2) else 0
        jit_s = 1 if (plank_idx % 4 == 1) else 0
        yn0 = 9 - cb + jit_n
        ys1 = 21 - cb + jit_s

        tone_shift = h2d(plank_idx, 3, 77)
        base_c = C_MID if tone_shift > 0.55 else (W_WRM if tone_shift > 0.22 else C_DRK)
        hi_c = C_LIT if tone_shift > 0.4 else W_LIT

        for dx in range(pw):
            x = px0 + dx
            for y in range(yn0, ys1 + 1):
                if y == yn0:
                    c = W_DP2
                elif y == yn0 + 1:
                    c = W_DRK  # north rail shadow on plank head
                elif dx == 0 and (12 <= y <= 18) and ((y + plank_idx) % 4 != 0):
                    c = hi_c
                elif (y + dx + plank_idx) % 6 == 0:
                    c = C_DRK if base_c != C_DRK else W_MID
                else:
                    c = base_c
                cv.put(x, y, c)
            # Crisp 3/4 plank south end-grain thickness
            cv.put(x, ys1 + 1, W_DRK if dx < pw - 1 else W_DP2)
            cv.put(x, ys1 + 2, W_OUT)

        # 1px dark gap seam between planks (px0 + 3)
        gx = px0 + 3
        if gx < 45:
            for y in range(9 - cb, 22 - cb):
                cv.put(gx, y, W_DP1 if 11 - cb <= y <= 19 - cb else W_OUT)

        plank_idx += 1

    # Longitudinal lashed binder poles + braided hemp lashings along N & S deck curbs
    for x in range(3, 45):
        cb = camber(x)
        yn_b = 10 - cb
        ys_b = 20 - cb
        is_lash = (x % 4 in (1, 2)) and (x % 8 < 4)
        if is_lash:
            cv.put(x, yn_b, RP_HI if x % 2 == 0 else RP_LIT)
            cv.put(x, yn_b + 1, RP_MID)
            cv.put(x, ys_b - 1, RP_HI if x % 2 == 0 else RP_LIT)
            cv.put(x, ys_b, RP_SHD)
        else:
            cv.put(x, yn_b, C_DRK)
            cv.put(x, ys_b, W_MID)

    # 4) North Corner Timber Posts (x=2..5, x=42..45)
    paint_timber_post(cv, 2, 1, 4, 10, rope_ys=(4, 8))
    paint_timber_post(cv, 42, 1, 4, 10, rope_ys=(4, 8))

    # 5) Foreground South Handrail + Corner/Mid Timber Posts overlapping front skirt
    for x in range(5, 43):
        cb = camber(x)
        yr = 19 - cb
        if x in (13, 14, 33, 34):
            for by in range(yr + 2, 23 - cb):
                cv.put(x, by, C_MID if x in (13, 33) else W_DRK)
        if not (22 <= x <= 25):
            cv.put(x, yr, W_DP2)
            cv.put(x, yr + 1, C_TOP if 12 <= x <= 35 else C_LIT)
            cv.put(x, yr + 2, C_MID)
            cv.put(x, yr + 3, W_OUT)

    paint_timber_post(cv, 22, 15, 4, 11, rope_ys=(18, 22))
    paint_timber_post(cv, 2, 15, 4, 12, rope_ys=(18, 22))
    paint_timber_post(cv, 42, 15, 4, 12, rope_ys=(18, 22))

    return cv.im


# ==============================================================================
# 4. rope-suspension-bridge-ew.png (64x32, 4x2)
# ==============================================================================
def gen_rope_suspension_bridge_ew() -> Image.Image:
    """Iconic BoTW ravine Rope Suspension Bridge spanning East–West (64x32)."""
    cv = Canvas(64, 32)

    def deck_sag(x: int) -> int:
        if x <= 7 or x >= 56:
            return 0
        t = (x - 31.5) / 24.5
        return int(round(3.0 * max(0.0, 1.0 - t * t)))

    def cable_y_north(x: int) -> int:
        t = (x - 31.5) / 25.0
        return int(round(8.0 - 5.6 * min(1.0, t * t)))

    def cable_y_south(x: int) -> int:
        t = (x - 31.5) / 25.0
        return int(round(21.2 - 5.8 * min(1.0, t * t)))

    # 1) West (x=0..7) and East (x=56..63) bank timber anchor sills & guy-rope pegs
    for side_x0, is_west in ((0, True), (56, False)):
        # Grounded timber threshold planks (y=9..20)
        for y in range(9, 21):
            for x in range(side_x0, side_x0 + 8):
                if (x in (0, 63)) and (y in (9, 20)):
                    continue
                if y in (9, 20):
                    cv.put(x, y, W_DP2)
                elif x in (side_x0 + 3, side_x0 + 7) and 10 <= y <= 19:
                    cv.put(x, y, W_DP1)
                else:
                    c = C_MID if (x + y) % 3 != 0 else W_WRM
                    if y == 10:
                        c = W_DRK
                    cv.put(x, y, c)
        cv.hspan(21, side_x0 + 1, side_x0 + 6, W_DRK)
        cv.hspan(22, side_x0 + 1, side_x0 + 6, F_OUT)

        # Compact pegged guy-rope stakes anchored into bank (x=1..2 and x=61..62)
        sx = 1 if is_west else 61
        for sy_stake in (5, 22):
            cv.rect(sx, sy_stake, sx + 1, sy_stake + 2, W_DRK)
            cv.put(sx, sy_stake, C_TOP)
            cv.put(sx + 1, sy_stake + 2, W_OUT)
            cv.put(sx, sy_stake + 3, F_OUT)

    # Taut guy-ropes tying bank stakes to the 4 tall lashed bollards
    cv.line(2, 5, 4, 3, RP_LIT)
    cv.line(2, 6, 4, 4, RP_SHD)
    cv.line(61, 5, 59, 3, RP_LIT)
    cv.line(61, 6, 59, 4, RP_SHD)
    cv.line(2, 22, 4, 17, RP_LIT)
    cv.line(2, 23, 4, 18, RP_SHD)
    cv.line(61, 22, 59, 17, RP_LIT)
    cv.line(61, 23, 59, 18, RP_SHD)

    # 2) North vertical hanger lines + North sagging braided suspension cable (behind deck)
    for hx in range(10, 55, 4):
        cy_n = cable_y_north(hx)
        dy_n = 9 + deck_sag(hx)
        for y in range(cy_n + 1, dy_n + 1):
            cv.put(hx, y, RP_MID if y % 2 == 0 else RP_SHD)

    for x in range(7, 57):
        cy = cable_y_north(x)
        twist = (x % 2 == 0)
        cv.put(x, cy - 1, RP_OUT)
        cv.put(x, cy, RP_TOP if (twist and 18 <= x <= 45) else (RP_HI if twist else RP_LIT))
        cv.put(x, cy + 1, RP_SHD if not twist else RP_MID)

    # 3) North tall lashed timber anchor bollards (NW: x=4..7, NE: x=56..59)
    paint_timber_post(cv, 4, 0, 4, 12, rope_ys=(2, 7))
    paint_timber_post(cv, 56, 0, 4, 12, rope_ys=(2, 7))

    # 4) Twin longitudinal braided hemp carry-ropes running continuously across x=8..55
    # (Spanning across the 1px alpha=0 air/water gaps between slats!)
    for x in range(8, 56):
        sg = deck_sag(x)
        yn_r = 10 + sg
        ys_r = 19 + sg
        cv.put(x, yn_r, RP_LIT if x % 2 == 0 else RP_MID)
        cv.put(x, yn_r + 1, RP_OUT)
        cv.put(x, ys_r, RP_HI if x % 2 == 0 else RP_LIT)
        cv.put(x, ys_r + 1, RP_OUT)

    # 5) Swaying weathered wooden slats (3px wide slats + genuine 1px alpha=0 air/water gaps!)
    slat_idx = 0
    for sx0 in range(9, 55, 4):
        sw = min(3, 56 - sx0)
        sg = deck_sag(sx0 + 1)

        n_off = 1 if slat_idx in (3, 8) else 0
        s_off = -1 if slat_idx == 5 else (1 if slat_idx in (2, 9) else 0)
        yn = 9 + sg + n_off
        ys = 20 + sg + s_off

        h = h2d(slat_idx, 11, 203)
        c_main = C_MID if h > 0.58 else (W_WRM if h > 0.25 else C_DRK)
        c_hi = C_LIT if h > 0.4 else W_LIT

        for dx in range(sw):
            x = sx0 + dx
            for y in range(yn, ys + 1):
                if y == yn:
                    c = W_DP2
                elif y in (10 + sg, 19 + sg) and dx == 1:
                    c = RP_HI if y == 19 + sg else RP_LIT
                elif dx == 0 and (yn + 2 <= y <= ys - 1):
                    c = c_hi
                elif dx == sw - 1:
                    c = W_MID if c_main != C_DRK else W_DRK
                else:
                    c = c_main
                cv.put(x, y, c)
            # 3/4 south slat end-grain thickness (2px)
            cv.put(x, ys + 1, W_DRK if dx < sw - 1 else W_DP2)
            cv.put(x, ys + 2, W_OUT)

        slat_idx += 1

    # 6) Foreground South vertical hanger ropes & sagging braided handrail cable
    # Sweeps cleanly along the southern edge of the deck without blocking the walkway!
    for hx in range(10, 55, 4):
        cy_s = cable_y_south(hx)
        dy_s = 21 + deck_sag(hx)
        if cy_s < dy_s:
            for y in range(cy_s + 1, dy_s + 1):
                cv.put(hx, y, RP_LIT if y % 2 == 0 else RP_SHD)

    for x in range(7, 57):
        cy = cable_y_south(x)
        twist = (x % 2 == 0)
        cv.put(x, cy - 1, RP_OUT)
        cv.put(x, cy, RP_TOP if (twist and 20 <= x <= 43) else (RP_HI if twist else RP_LIT))
        cv.put(x, cy + 1, RP_MID if twist else RP_SHD)
        cv.put(x, cy + 2, W_OUT)

    # 7) South foreground tall lashed timber anchor bollards (SW: x=4..7, SE: x=56..59)
    paint_timber_post(cv, 4, 13, 4, 14, rope_ys=(15, 20), moss_bottom=True)
    paint_timber_post(cv, 56, 13, 4, 14, rope_ys=(15, 20), moss_bottom=True)

    return cv.im


# ==============================================================================
# 5. log-footbridge-ew.png (48x16, 3x1)
# ==============================================================================
def gen_log_footbridge_ew() -> Image.Image:
    """Natural mossy felled giant tree-trunk footbridge spanning a narrow stream (48x16)."""
    cv = Canvas(48, 16)

    # 1) Bank ground contact shadows on West (x=1..10) & East (x=37..46) only
    # (Central stream span x=11..36 keeps y=15 transparent so brook water flows underneath!)
    for x in range(1, 11):
        cv.put(x, 14, M_DEEP if x < 8 else F_OUT)
        if x < 9:
            cv.put(x, 15, F_OUT)
    for x in range(37, 47):
        cv.put(x, 14, M_DEEP if x > 39 else F_OUT)
        if x > 38:
            cv.put(x, 15, F_OUT)

    # 2) Giant felled trunk cylinder + adze-flattened walkable top spine (x=4..43)
    for x in range(4, 44):
        # Slight natural organic trunk bow & taper from thick West buttress to East crown
        bow = -1 if 18 <= x <= 31 else 0
        yn = 2 + bow
        ys = 13 + (0 if x < 34 else -1 if x > 40 else 0)

        for y in range(yn, ys + 1):
            ry = y - bow
            if y == yn:
                # North upper bark contour
                c = W_DP2
            elif ry == 3:
                # North bark shoulder ridge
                c = W_DRK if (x % 5 != 0) else W_DP2
            elif 4 <= ry <= 8:
                # Walkable adze-hewn & boot-worn heartwood/sapwood path along top of log!
                grain = h2d(x // 3, ry, 511)
                if ry == 4:
                    c = C_TOP if (10 <= x <= 36 and grain > 0.35) else C_LIT
                elif ry == 8:
                    c = C_DRK if grain < 0.5 else W_WRM
                else:
                    c = C_LIT if grain > 0.68 else (C_MID if grain > 0.25 else W_WRM)
            elif ry == 9:
                # Transition lip into rounded front bark cylinder
                c = W_MID if (x % 4 != 0) else W_DRK
            elif ry in (10, 11):
                # Furrowed rough highland bark front cylinder
                furrow = ((x + (ry * 2)) % 6 == 0)
                c = W_DP2 if furrow else (W_DRK if ry == 11 else W_MID)
            elif ry == 12:
                c = W_DP1 if (x % 3 == 0) else W_DP2
            else:
                # Bottom cylinder contour over stream
                c = W_OUT
            cv.put(x, y, c)

        # Subtle dark water/arch reflection shadow under central trunk belly (y=14, x=13..34)
        if 13 <= x <= 34:
            cv.put(x, ys + 1, WT_SHD if 16 <= x <= 31 else W_OUT)

    # 3) West cross-cut trunk heartwood rings & flared root buttress (x=0..6, y=2..14)
    # Gnarled root toes gripping the west bank
    for rx, ry, rc in [
        (0, 11, W_DP2), (1, 10, W_DRK), (1, 11, W_MID), (1, 12, W_DP2), (0, 12, W_OUT),
        (2, 12, W_DRK), (2, 13, M_DRK), (3, 13, M_MID), (4, 13, M_DRK),
        (1, 4, W_DP2), (2, 3, W_DRK),
    ]:
        cv.put(rx, ry, rc)

    # 3/4 tilted oval cross-cut log face (x=1..5, y=3..12) showing concentric growth rings!
    for y in range(3, 13):
        for x in range(1, 6):
            dx = (x - 3.0) / 2.2
            dy = (y - 7.5) / 4.6
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.05:
                if d > 0.85:
                    c = W_DP2 if y < 11 else W_OUT
                elif d > 0.62:
                    c = C_CRE if (x <= 3 and y <= 7) else C_TOP
                elif d > 0.42:
                    c = C_MID
                elif d > 0.22:
                    c = C_TOP
                else:
                    c = W_MID  # dark pith center
                cv.put(x, y, c)

    # 4) East forked natural crown branches & mossy bank pocket (x=41..47)
    # Upper limb (y=2..6) and lower limb (y=8..13) anchoring into east bank turf
    for x in range(42, 47):
        # Upper branch stub
        if x <= 45:
            cv.put(x, 2, W_DP2)
            cv.put(x, 3, C_MID if x < 45 else C_TOP)
            cv.put(x, 4, W_DRK)
            cv.put(x, 5, W_OUT)
        # Lower main anchor limb
        cv.put(x, 8, W_DRK)
        cv.put(x, 9, W_MID if x < 46 else C_TOP)
        cv.put(x, 10, W_DRK)
        cv.put(x, 11, W_DP2)
        cv.put(x, 12, W_OUT)
    # Sprouting green highland fern twig on east limb
    for fx, fy, fc in [
        (44, 1, F_HI), (45, 1, F_LIT), (45, 2, F_MID),
        (46, 7, F_HI), (47, 7, F_LIT), (46, 8, F_MID),
    ]:
        cv.put(fx, fy, fc)

    # 5) Lush highland moss cushions, hanging moss & shelf mushrooms along trunk!
    moss_clusters = [
        # West damp moss cushion
        (6, 2, M_HI), (7, 2, M_LIT), (8, 2, M_MID), (7, 3, M_MID), (8, 3, M_DRK),
        (6, 10, M_LIT), (7, 10, M_MID), (7, 11, M_DRK), (8, 11, F_DRK),
        # Mid-span north shoulder moss + front hanging moss
        (19, 1, M_HI), (20, 1, M_LIT), (21, 1, M_LIT), (22, 1, M_MID),
        (20, 2, M_MID), (21, 2, F_MID), (22, 2, M_DRK),
        (21, 10, M_LIT), (22, 10, M_MID), (22, 11, F_MID), (23, 11, F_DRK), (22, 12, M_DEEP),
        # East moss cushion
        (36, 2, M_HI), (37, 2, M_LIT), (38, 2, M_MID), (37, 3, M_DRK),
        (39, 10, M_LIT), (40, 10, M_MID), (40, 11, M_DRK), (41, 11, M_MID),
    ]
    for mx, my, mc in moss_clusters:
        cv.put(mx, my, mc)

    # Stubby broken front branch knot (x=29..32, y=10..13) + tiny golden shelf fungi (x=14..16, y=2..3)
    cv.rect(29, 10, 31, 12, W_DRK)
    cv.put(29, 13, W_OUT)
    cv.put(31, 13, W_OUT)
    cv.put(30, 11, C_TOP)
    cv.put(30, 12, C_MID)
    cv.put(30, 13, W_DP2)

    # Golden bracket polypore mushrooms on north bark
    cv.put(14, 2, R["orange"][4])
    cv.put(15, 2, CL_HI)
    cv.put(15, 3, R["orange"][3])
    cv.put(16, 3, R["orange"][4])

    return cv.im


# ==============================================================================
# 6. korok-raft.png (32x32, 2x2)
# ==============================================================================
def gen_korok_raft() -> Image.Image:
    """Iconic BoTW Korok Leaf Wooden Raft (32x32): lashed logs, mast, cream leaf sail & rudder."""
    cv = Canvas(32, 32)

    # 1) Waterline contact shadow & subtle turquoise wake rim (y=29..31, x=3..26)
    for x in range(3, 26):
        cv.put(x, 30, WT_SHD)
        if x in (6, 7, 13, 14, 20, 21):
            cv.put(x, 31, WT_GLINT if x % 2 == 0 else WT_MID)
        elif 4 <= x <= 24:
            cv.put(x, 31, WT_DRK)

    # 2) Six lashed weathered N–S raft logs (x=3..26, y=18..29)
    # Shifted 1px left (x=3..26) to give clear breathing room for the starboard/stern wooden rudder (x=27..31)!
    log_spans = [(3, 6), (7, 10), (11, 14), (15, 18), (19, 22), (23, 26)]
    for idx, (lx0, lx1) in enumerate(log_spans):
        y_top = 18 if idx in (1, 2, 3, 4) else 19
        y_end = 29 if idx in (2, 3) else 28

        cv.hspan(y_top, lx0 + 1, lx1 - 1, W_DP2)
        for y in range(y_top + 1, y_end - 1):
            cv.put(lx0, y, C_LIT if (y + idx) % 4 != 0 else W_LIT)
            cv.put(lx0 + 1, y, C_MID if (idx % 2 == 0) else W_WRM)
            cv.put(lx0 + 2, y, W_MID if (y % 3 != 0) else C_DRK)
            cv.put(lx1, y, W_DP2)

        # Round 3/4 south end-grain log faces (y_end-2 .. y_end)
        cv.put(lx0, y_end - 1, W_DP2)
        cv.put(lx1, y_end - 1, W_OUT)
        cv.put(lx0 + 1, y_end - 2, C_CRE)
        cv.put(lx0 + 2, y_end - 2, C_TOP)
        cv.put(lx0 + 1, y_end - 1, C_TOP)
        cv.put(lx0 + 2, y_end - 1, W_WRM)
        cv.hspan(y_end, lx0 + 1, lx1 - 1, W_OUT)
        if idx in (0, 5):
            cv.put(lx0 + 1, y_end - 3, M_MID)
            cv.put(lx0 + 2, y_end - 3, M_DRK)

    # 3) Two transverse cross-beams & braided hemp rope bindings across all 6 logs (y=20..21 & y=25..26)
    for by in (20, 25):
        cv.hspan(by, 2, 26, C_DRK)
        cv.hspan(by + 1, 2, 26, W_DP2)
        cv.put(2, by, C_TOP)
        cv.put(26, by, W_DRK)
        for lx0, _lx1 in log_spans:
            cv.put(lx0 + 1, by, RP_TOP)
            cv.put(lx0 + 2, by, RP_HI)
            cv.put(lx0 + 1, by + 1, RP_LIT)
            cv.put(lx0 + 2, by + 1, RP_SHD)

    # 4) Distinct Wooden Steering Rudder, Pivot Post & Angled Tiller Handle (x=22..31, y=18..30)
    # Tiller steering handle sweeping diagonally onto aft deck (x=22..28, y=22..18)
    cv.line(22, 22, 28, 18, C_CRE)
    cv.line(22, 23, 28, 19, W_MID)
    # Rope oarlock bracket on starboard beam (x=26..28, y=20..21)
    cv.put(27, 20, RP_TOP)
    cv.put(27, 21, RP_MID)
    # Angled wooden rudder blade dipping into water (x=28..31, y=19..29)
    cv.vspan(28, 18, 25, C_LIT)
    cv.vspan(29, 19, 26, W_WRM)
    for ry in range(23, 30):
        rx0 = 28 if ry <= 26 else 29
        rx1 = 31 if 24 <= ry <= 28 else 30
        for rx in range(rx0, rx1 + 1):
            if rx == rx1 or ry == 29:
                c = WT_SHD if ry >= 28 else W_OUT
            elif ry >= 27:
                c = WT_DRK if rx == 30 else W_DP2
            elif rx == rx0:
                c = C_TOP if ry < 26 else C_MID
            else:
                c = C_MID if ry < 26 else W_DRK
            cv.put(rx, ry, c)
    cv.put(29, 30, WT_MID)
    cv.put(30, 30, WT_GLINT)

    # 5) Tall Central Wooden Mast + Sturdy Mast-Step Collar (clearly visible y=0..3 and y=16..23!)
    cv.rect(12, 21, 17, 24, W_DP2)
    cv.rect(13, 21, 16, 23, C_MID)
    cv.hspan(21, 13, 15, C_TOP)
    cv.put(13, 22, RP_HI)
    cv.put(16, 22, RP_MID)

    for y in range(1, 22):
        cv.put(14, y, C_TOP if y < 5 else C_LIT)
        cv.put(15, y, W_WRM if y < 18 else W_MID)
        cv.put(13, y, W_DP2)
        cv.put(16, y, W_OUT)
    cv.hspan(0, 14, 15, W_DP2)
    cv.hspan(1, 14, 15, C_CRE)
    # Little fluttering green Korok leaf pennant at masthead (x=16..19, y=1..2)
    cv.put(16, 1, F_HI)
    cv.put(17, 1, G_HI)
    cv.put(18, 2, G_EM)
    cv.put(17, 2, F_MID)

    # Taut hemp shroud guy-ropes bracing mast down to port & starboard logs (clearly visible below sail!)
    cv.line(5, 20, 9, 15, RP_LIT)
    cv.line(24, 20, 20, 15, RP_MID)
    # Bottom boom / clew tie-lines pulling sail corners to mast/logs
    cv.line(7, 15, 13, 18, RP_MID)
    cv.line(22, 15, 16, 18, RP_SHD)

    # 6) Horizontal wooden yardarm spar (x=5..24, y=3..4)
    cv.hspan(3, 5, 24, W_DP2)
    for x in range(5, 25):
        cv.put(x, 4, C_TOP if x < 19 else C_MID)
        if x in (7, 11, 14, 15, 18, 22):
            cv.put(x, 4, RP_TOP if x % 2 == 1 else RP_HI)
    cv.put(4, 4, W_DP2)
    cv.put(25, 4, W_OUT)

    # 7) Billowed pale-cream cloth sail (x=5..24, y=5..16) — leaves 4-5px bare mast visible below!
    for y in range(5, 17):
        bulge = 1 if 8 <= y <= 13 else 0
        sx0 = 6 - bulge
        sx1 = 23 + (1 if 9 <= y <= 12 else 0)
        if y == 16:
            sx0, sx1 = 9, 20

        for x in range(sx0, sx1 + 1):
            if x == sx0:
                c = CL_SHD if y < 15 else W_DP2
            elif x == sx1:
                c = CL_SHD
            elif y == 16 or (y == 15 and (x <= 8 or x >= 21)):
                c = CL_SHD
            else:
                nx = (x - sx0) / max(1.0, (sx1 - sx0))
                ny = (y - 5.0) / 11.0
                illum = (1.0 - nx * 0.65) + (0.28 - abs(ny - 0.40)) * 0.7
                if illum > 0.86:
                    c = CL_TOP
                elif illum > 0.68:
                    c = CL_HI
                elif illum > 0.48:
                    c = CL_LIT
                elif illum > 0.30:
                    c = CL_MID
                else:
                    c = CL_DRK
                if x in (9, 19) and (y % 2 == 0) and 6 <= y <= 14:
                    c = CL_MID if c in (CL_TOP, CL_HI) else CL_DRK
            cv.put(x, y, c)

    # 8) Subtle weathered forest-green Korok Leaf emblem painted onto the billowed cream canvas (x=11..18, y=7..14)
    leaf_pixels = [
        (12, 7, M_HI),  (13, 7, M_LIT),                 (16, 7, M_LIT), (17, 7, M_MID),
        (11, 8, M_HI),  (12, 8, F_LIT), (13, 8, F_MID), (14, 8, M_HI),  (15, 8, F_LIT), (16, 8, F_MID), (17, 8, M_MID),
        (11, 9, M_LIT), (12, 9, F_LIT), (13, 9, F_HI),  (14, 9, M_HI),  (15, 9, F_LIT), (16, 9, F_MID), (17, 9, M_DRK),
        (12, 10, M_LIT),(13, 10, F_MID),(14, 10, F_HI), (15, 10, F_LIT),(16, 10, M_MID),
        (13, 11, M_MID),(14, 11, F_LIT),(15, 11, F_MID),
        (14, 12, F_MID),
        (14, 13, M_DRK),(15, 14, M_MID),
    ]
    for lx, ly, lc in leaf_pixels:
        cv.put(lx, ly, lc)

    return cv.im


# ==============================================================================
# 7. lakeside-pier-ns.png (32x48, 2x3)
# ==============================================================================
def gen_lakeside_pier_ns() -> Image.Image:
    """Weathered timber lakeside dock/pier extending south into water on mossy pilings (32x48)."""
    cv = Canvas(32, 48)

    # 1) Under-deck side mossy pilings & submerged Southern pier-head pilings + X-bracing
    # Mid-span pilings visible along outer edges & under deck (y=18..28)
    paint_timber_post(cv, 3, 15, 4, 13, rope_ys=(18,), moss_bottom=True)
    paint_timber_post(cv, 25, 15, 4, 13, rope_ys=(18,), moss_bottom=True)

    # Under-deck cross-bracing & recessed water shadow under southern pier head (y=38..46)
    for ix in (10, 20):
        cv.vspan(ix, 40, 44, W_DP2)
        cv.vspan(ix + 1, 40, 44, M_DRK)
        cv.put(ix, 45, WT_DRK)
        cv.put(ix + 1, 45, WT_SHD)

    for step in range(9):
        cv.put(7 + step * 2, 40 + (step // 2), W_DRK)
        cv.put(7 + step * 2, 41 + (step // 2), W_OUT)
        cv.put(24 - step * 2, 40 + (step // 2), W_DP2)

    # 2) North shoreline abutment sill beam (y=0..2, x=5..26)
    cv.rect(5, 0, 26, 2, W_DP2)
    cv.hspan(0, 6, 25, C_LIT)
    cv.hspan(1, 6, 25, W_WRM)

    # 3) Walkable weathered horizontal timber plank deck (x=6..25, y=2..38)
    plank_n = 0
    for py0 in range(2, 38, 4):
        ph = min(3, 38 - py0)
        h = h2d(plank_n, 19, 809)
        c_base = C_MID if h > 0.62 else (W_WRM if h > 0.25 else C_DRK)
        c_hi = C_LIT if h > 0.45 else W_LIT

        for dy in range(ph):
            y = py0 + dy
            for x in range(6, 26):
                if x == 6:
                    c = W_DP2
                elif x == 25:
                    c = W_OUT
                elif x in (7, 24):
                    if dy == 1:
                        c = ST_LIT if x == 7 else ST_MID
                    else:
                        c = C_DRK if x == 7 else W_MID
                elif dy == 0 and ((x + plank_n) % 5 != 0):
                    c = c_hi if x < 21 else c_base
                elif (x + dy * 3 + plank_n * 2) % 9 == 0:
                    c = S_WARM if h > 0.7 else C_DRK
                else:
                    c = c_base
                cv.put(x, y, c)

        gy = py0 + 3
        if gy < 38:
            for x in range(6, 26):
                if x in (6, 25):
                    cv.put(x, gy, W_OUT)
                elif x in (11, 20):
                    cv.put(x, gy, W_DP2)
                else:
                    cv.put(x, gy, WT_SHD if gy >= 14 else W_DP1)
        plank_n += 1

    # 3/4 South pier-head plank front fascia & heavy header beam (y=38..40, x=6..25)
    for x in range(6, 26):
        cv.put(x, 38, C_LIT if x % 4 != 0 else W_MID)
        cv.put(x, 39, W_DRK)
        cv.put(x, 40, W_OUT)
        if 8 <= x <= 23:
            cv.put(x, 41, WT_SHD)

    # 4) North shore abutment bollards (y=0..8) & Southern pier-head mossy pilings (y=31..46)
    paint_timber_post(cv, 3, 0, 4, 9, rope_ys=(4,))
    paint_timber_post(cv, 25, 0, 4, 9, rope_ys=(4,))

    paint_timber_post(cv, 3, 31, 4, 16, rope_ys=(34, 35), moss_bottom=True)
    paint_timber_post(cv, 25, 31, 4, 16, rope_ys=(34, 35), moss_bottom=True)
    for px0 in (3, 25):
        cv.put(px0 + 1, 42, M_HI)
        cv.put(px0 + 2, 42, M_LIT)
        cv.put(px0 + 1, 43, M_LIT)
        cv.put(px0 + 2, 43, F_MID)
        cv.put(px0 + 1, 44, M_MID)
        cv.put(px0 + 2, 44, M_DRK)
        cv.hspan(46, px0, px0 + 3, WT_DRK)
        cv.put(px0 - 1 if px0 == 3 else px0 + 4, 46, WT_MID)
        cv.hspan(47, px0, px0 + 3, WT_GLINT if px0 == 3 else WT_MID)
        cv.put(px0 + 1, 47, WT_GLINT)

    cv.hspan(28, 3, 5, WT_MID)
    cv.put(3, 28, WT_GLINT)
    cv.hspan(28, 26, 28, WT_DRK)
    cv.put(28, 28, WT_MID)

    # 5) Crisp T-Horned Iron Mooring Cleats bolted along West & East deck curbs!
    # West T-horn cleat (x=7..10, y=10..14) + mooring line hitched to mid piling
    cv.vspan(7, 10, 14, ST_LIT)
    cv.vspan(8, 10, 14, ST_MID)
    cv.put(9, 11, ST_DRK)
    cv.put(9, 12, ST_OUT)
    cv.put(9, 13, ST_DRK)
    cv.put(7, 9, ST_OUT)
    cv.put(7, 15, ST_OUT)
    cv.put(9, 11, RP_HI)
    cv.line(6, 17, 9, 12, RP_LIT)

    # East T-horn cleat (x=21..24, y=23..27)
    cv.vspan(24, 23, 27, ST_OUT)
    cv.vspan(23, 23, 27, ST_LIT)
    cv.put(22, 24, ST_MID)
    cv.put(22, 25, ST_OUT)
    cv.put(22, 26, ST_DRK)
    cv.put(23, 22, ST_OUT)
    cv.put(23, 28, ST_OUT)

    # 6) Coiled Golden Hemp Mooring Rope resting on SE deck corner (x=18..24, y=31..36)
    rope_coil = [
        (19, 31, RP_HI), (20, 31, RP_TOP), (21, 31, RP_HI), (22, 31, RP_MID),
        (18, 32, RP_HI), (19, 32, RP_SHD), (20, 32, RP_TOP), (21, 32, RP_LIT), (22, 32, RP_SHD), (23, 32, RP_MID),
        (18, 33, RP_LIT), (19, 33, RP_TOP), (20, 33, RP_OUT), (21, 33, RP_HI), (22, 33, RP_LIT), (23, 33, RP_SHD),
        (18, 34, RP_MID), (19, 34, RP_LIT), (20, 34, RP_HI), (21, 34, RP_SHD), (22, 34, RP_MID), (23, 34, RP_OUT),
        (19, 35, RP_SHD), (20, 35, RP_MID), (21, 35, RP_LIT), (22, 35, RP_OUT),
        (23, 35, RP_HI), (24, 35, RP_LIT), (25, 35, RP_TOP),
    ]
    for rx, ry, rc in rope_coil:
        cv.put(rx, ry, rc)

    return cv.im


# ==============================================================================
# 4x Visual QA Diorama over Live `crystal-brook` Autotiles (`r2_b1_bridges_4x.png`)
# ==============================================================================
def build_qa_sheet_4x(sprites: dict[str, Image.Image], out_path: Path) -> None:
    """Renders all 7 bridge/raft/pier sprites over live 47-blob `crystal-brook` water
    alongside `ruined-temple-arch.png` and `24x32` RPG characters at 4x NEAREST zoom.
    """
    gw, gh = 22, 13  # 352 x 208 px @ 1x -> 1408 x 832 px @ 4x
    outer_tile = Image.open(BROOK_DIR / "outer.png").convert("RGBA")
    brook_masks: dict[int, Image.Image] = {}
    for p in BROOK_DIR.glob("m_*.png"):
        m_val = int(p.stem.split("_")[1])
        brook_masks[m_val] = Image.open(p).convert("RGBA")
    brook_vars = [
        Image.open(BROOK_DIR / f"v_{i}.png").convert("RGBA")
        for i in range(5)
        if (BROOK_DIR / f"v_{i}.png").is_file()
    ]

    # Build a rich Hyrule highland brook & lake grid:
    # - Left N-S brook channel (x=3) for stone-arch-bridge-ew (x=2..4, y=1..2),
    #   wood-plank-bridge-ew (x=2..4, y=5..6), and log-footbridge-ew (x=2..4, y=9)
    # - Upper-right 2-tile ravine river (x=10..11, y=0..5) for rope-suspension-bridge-ew (x=9..12, y=2..3)
    # - Mid-right E-W river channel (x=7..14, y=6) for stone-arch-bridge-ns (x=8..9, y=5..7)
    # - South-East lake basin (x=13..20, y=7..12) for lakeside-pier-ns (x=15..16, y=7..9) & korok-raft (x=18..19, y=9..10)
    water = [[False for _ in range(gw)] for _ in range(gh)]

    # Left N-S brook (x=3, y=0..12)
    for y in range(gh):
        water[y][3] = True

    # Upper-right 2-tile ravine river (x=10..11, y=0..6)
    for y in range(0, 7):
        water[y][10] = True
        water[y][11] = True

    # E-W connecting river channel (x=3..15, y=6..7? Let's make y=7 a 1-tile E-W stream at x=6..14 so stone-arch-bridge-ns (3 rows: y=6..8) spans cleanly from north bank y=6 over water y=7 to south bank y=8!)
    for x in range(3, 15):
        water[7][x] = True

    # South-East crystal lake (x=14..20, y=7..12)
    for y in range(7, 13):
        for x in range(14, 21):
            if y == 7 and x in (15, 16):
                # North shoreline pocket so lakeside-pier-ns (y=7..9) starts on dry shore at y=7 and extends into lake y=8..9!
                water[y][x] = False
            else:
                water[y][x] = True

    scene = Image.new("RGBA", (gw * 16, gh * 16), (0, 0, 0, 255))

    def is_w(gx: int, gy: int) -> bool:
        if gy < 0:
            return water[0][max(0, min(gw - 1, gx))]
        if gy >= gh:
            return water[gh - 1][max(0, min(gw - 1, gx))]
        if gx < 0:
            return water[gy][0]
        if gx >= gw:
            return water[gy][gw - 1]
        return water[gy][gx]

    for gy in range(gh):
        for gx in range(gw):
            scene.paste(outer_tile, (gx * 16, gy * 16))
            if water[gy][gx]:
                raw_m = 0
                if is_w(gx, gy - 1):
                    raw_m |= 1
                if is_w(gx + 1, gy):
                    raw_m |= 2
                if is_w(gx, gy + 1):
                    raw_m |= 4
                if is_w(gx - 1, gy):
                    raw_m |= 8
                if is_w(gx + 1, gy - 1):
                    raw_m |= 16
                if is_w(gx + 1, gy + 1):
                    raw_m |= 32
                if is_w(gx - 1, gy + 1):
                    raw_m |= 64
                if is_w(gx - 1, gy - 1):
                    raw_m |= 128
                cm = canon_mask(raw_m)
                if cm == 255 and brook_vars:
                    vi = int(h2d(gx, gy, 33) * len(brook_vars)) % len(brook_vars)
                    wtile = brook_vars[vi]
                else:
                    wtile = brook_masks.get(cm, brook_masks[255])
                scene.alpha_composite(wtile, (gx * 16, gy * 16))

    # Stamp reference ruined-temple-arch.png on highland meadow (x=15..17, y=1..3)
    if RUIN_ARCH_PATH.is_file():
        arch_ref = Image.open(RUIN_ARCH_PATH).convert("RGBA")
        scene.alpha_composite(arch_ref, (16 * 16, 1 * 16))

    # Stamp all 7 Hero Bridge / Raft / Pier Assets in natural crossing context!
    scene.alpha_composite(sprites["stone-arch-bridge-ew.png"], (2 * 16, 1 * 16))
    scene.alpha_composite(sprites["wood-plank-bridge-ew.png"], (2 * 16, 4 * 16))
    scene.alpha_composite(sprites["log-footbridge-ew.png"], (2 * 16, 10 * 16))
    scene.alpha_composite(sprites["rope-suspension-bridge-ew.png"], (9 * 16, 2 * 16))
    scene.alpha_composite(sprites["stone-arch-bridge-ns.png"], (7 * 16, 6 * 16))
    scene.alpha_composite(sprites["lakeside-pier-ns.png"], (15 * 16, 7 * 16))
    scene.alpha_composite(sprites["korok-raft.png"], (18 * 16, 9 * 16))

    # Stamp 24x32 RPG characters from FantasyPeople1.png for scale & walkability check!
    if CHARSET_PATH.is_file():
        charset = Image.open(CHARSET_PATH).convert("RGBA")
        hero_front = charset.crop((24, 64, 48, 96))   # 24x32 facing south
        hero_right = charset.crop((24, 32, 48, 64))   # 24x32 facing east/west
        scene.alpha_composite(hero_front, (5 * 16 + 2, 1 * 16 - 4))
        scene.alpha_composite(hero_right, (13 * 16 + 4, 2 * 16 - 4))
        scene.alpha_composite(hero_front, (15 * 16 + 4, 5 * 16))

    zoomed = scene.resize((scene.width * 4, scene.height * 4), Image.Resampling.NEAREST)
    draw = ImageDraw.Draw(zoomed)

    labels = [
        (2 * 64, 1 * 64 - 18, "1. stone-arch-bridge-ew (48x32)"),
        (2 * 64, 4 * 64 - 18, "3. wood-plank-bridge-ew (48x32)"),
        (2 * 64, 10 * 64 - 18, "5. log-footbridge-ew (48x16)"),
        (9 * 64, 2 * 64 - 18, "4. rope-suspension-bridge-ew (64x32)"),
        (16 * 64 - 12, 1 * 64 - 18, "Ref: ruined-temple-arch + Hero"),
        (7 * 64 - 16, 9 * 64 + 6, "2. stone-arch-bridge-ns (32x48)"),
        (14 * 64 + 8, 10 * 64 + 6, "7. lakeside-pier-ns (32x48)"),
        (18 * 64 - 8, 11 * 64 + 6, "6. korok-raft (32x32)"),
    ]
    for lx, ly, text in labels:
        draw.text((lx + 2, ly + 2), text, fill=(26, 18, 38, 255))
        draw.text((lx, ly), text, fill=(250, 243, 220, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    zoomed.save(out_path)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("stone-arch-bridge-ew.png", gen_stone_arch_bridge_ew),
        ("stone-arch-bridge-ns.png", gen_stone_arch_bridge_ns),
        ("wood-plank-bridge-ew.png", gen_wood_plank_bridge_ew),
        ("rope-suspension-bridge-ew.png", gen_rope_suspension_bridge_ew),
        ("log-footbridge-ew.png", gen_log_footbridge_ew),
        ("korok-raft.png", gen_korok_raft),
        ("lakeside-pier-ns.png", gen_lakeside_pier_ns),
    ]

    print("Wild-Frontier R2 B1 — Bridges, Wooden Raft & Lakeside Pier Kit (7 Hero Assets)")
    print("=" * 96)
    print(
        f"{'Asset':<32} {'Size':<8} {'Opaque':>7} {'Cols':>5} "
        f"{'pv':>3} {'av':>3} {'blk':>4} {'dL_span':>8} {'adj_dL':>7}  Status"
    )
    print("-" * 96)

    sprites: dict[str, Image.Image] = {}
    all_ok = True
    for fname, builder in builders:
        im = builder()
        out_p = OUT_DIR / fname
        im.save(out_p)
        sprites[fname] = im

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        ok = (
            rep.ok
            and rep.palette_violations == 0
            and rep.alpha_violations == 0
            and rep.pure_black_pixels == 0
        )
        if not ok:
            all_ok = False
        status = "PASS" if ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{fname:<32} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4} "
            f"{rep.oklab_dl_span:>8.2f} {rep.adj_oklab_dl:>7.2f}  {status}"
        )

    print("-" * 96)
    build_qa_sheet_4x(sprites, QA_SHEET_PATH)
    print(f"Summary: {sum(1 for _ in sprites)}/7 Hero Crossing & Watercraft Assets {'PASS' if all_ok else 'FAIL'}")
    print(f"QA Sheet (4x): {QA_SHEET_PATH}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
