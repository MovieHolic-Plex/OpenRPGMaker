#!/usr/bin/env python3
"""Blank-slate fresh redraw of wl-w06-tree-car-banyan (64x64 px = 4x4 tiles).

3/4 RPG sprite for wasteland_ruins (wl06_mutant_overgrowth_forest):
- Type-C orthographic 3/4 rusted sedan wreck facing right:
  * Strictly horizontal 0-deg 7px-tall sunlit 3/4 cabin roof top plane (y=34..40)
  * Strictly horizontal 0-deg 6px-tall sunlit 3/4 front hood top plane (y=42..47)
  * Strictly horizontal 0-deg 5px-tall sunlit 3/4 rear trunk top plane (y=42..46)
  * Sloped 3/4 windshield & rear glass planes, dark side windows w/ glints,
    wheel arches + sunken tires, headlights/grille, oxidized rust clusters
- Gnarled mutant banyan trunk & organic curved 3-4px strangler aerial roots
  wrapping over the 3/4 car roof & hood while keeping top planes crystal-clear
- Canopy sculpted out of crisp stepped 2-5px olive-sage leaf tuft clusters
  (zero smooth balloon ovals, zero 1px noise, open top-left sel-out)
- Grounded with an opaque 2px base contact shadow; 100% locked to wasteland-ruins.json
"""

from pathlib import Path
from PIL import Image

W, H = 64, 64

TRANSPARENT = (0, 0, 0, 0)


def hx(s: str) -> tuple[int, int, int, int]:
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


# Ink & contact shadow (wasteland-ruins.json)
INK0 = hx("#101722")
INK1 = hx("#1f2734")
INK2 = hx("#2f3845")

# Olive-sage canopy (midori + moss)
LF_OUT = hx("#12222c")   # midori 0 - shaded sel-out / deep crevice
LF_SHD = hx("#1c3638")   # midori 1 - core shadow
LF_DRK = hx("#2a4e48")   # midori 2 - under-tuft shade & open top-left contour
LF_MID = hx("#3d6a5a")   # midori 3 - mid olive-sage
LF_LIT = hx("#588868")   # midori 4 - lit olive-sage
LF_BRI = hx("#7ea67e")   # midori 5 - sunlit olive-sage tuft
LF_HGL = hx("#a8c49a")   # midori 6 - top-left crisp apex glint

MS_DRK = hx("#304540")   # moss 1
MS_MID = hx("#486559")   # moss 2
MS_LIT = hx("#658776")   # moss 3
MS_BRI = hx("#85a995")   # moss 4

# Undergrowth mutant vine/fern accent (foliage)
VN_DRK = hx("#083434")
VN_MID = hx("#004d43")
VN_LIT = hx("#006b59")
VN_BRI = hx("#0e8e70")

# Banyan bark & aerial roots (wood)
BK_OUT = hx("#1b161e")   # wood 0
BK_SHD = hx("#2c232b")   # wood 1
BK_DRK = hx("#3f3238")   # wood 2
BK_MID = hx("#544547")   # wood 3
BK_LIT = hx("#6b5b5a")   # wood 4
BK_BRI = hx("#867572")   # wood 5
BK_HGL = hx("#a2928d")   # wood 6

# Rusted sedan body (weathered slate-blue steel: tile + steel)
CR_OUT = hx("#151f2a")   # steel 0
CR_SHD = hx("#1e2440")   # tile 0
CR_DRK = hx("#2c3858")   # tile 1
CR_MID = hx("#3e5070")   # tile 2
CR_LIT = hx("#546a88")   # tile 3
CR_TOP = hx("#7088a0")   # tile 4 - top plane mid/crease
CR_BRT = hx("#92a8b8")   # tile 5 - sunlit 3/4 roof/hood top plane
CR_HGL = hx("#b8c8d0")   # tile 6 - crisp 1px top-plane bevel & sun sheen

ST_DRK = hx("#29333e")   # steel 1
ST_MID = hx("#424c57")   # steel 2
ST_LIT = hx("#606a74")   # steel 3
ST_BRT = hx("#818b95")   # steel 4
ST_HGL = hx("#a4aeb8")   # steel 5

# Windshield & side windows (glass)
GL_OUT = hx("#0e1630")
GL_DRK = hx("#162a4a")
GL_MID = hx("#224868")
GL_LIT = hx("#346a86")
GL_HGL = hx("#5490a8")
GL_SKY = hx("#86b8c8")

# Tires & wheel wells (kuro)
TR_CAV = hx("#0e141e")
TR_DRK = hx("#1a212b")
TR_MID = hx("#2a313b")
TR_LIT = hx("#3d454f")

# Oxidized rust patches (cha + red/yellow lamps)
RS_DRK = hx("#5a2e33")
RS_MID = hx("#77423a")
RS_LIT = hx("#95593f")
RS_BRT = hx("#b47a4c")

TL_DRK = hx("#641a30")
TL_LIT = hx("#8e2a30")
TL_BRT = hx("#b84434")
HL_MID = hx("#918674")
HL_LIT = hx("#bab199")
HL_BRT = hx("#d7d2b8")

# Soil & rubble stone
SL_DRK = hx("#271c24")
SL_MID = hx("#3d2b32")
SL_LIT = hx("#574345")


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.px = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.set(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.set(x, y, c)

    def stamp(self, x0: int, y0: int, rows: list[str], cmap: dict[str, tuple[int, int, int, int]]) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ch in cmap:
                    self.set(x0 + dx, y0 + dy, cmap[ch])


def draw_root_path(
    cv: Canvas,
    waypoints: list[tuple[int, int, int]],
    cast_shadow_right: tuple[int, int, int, int] | None = None,
) -> None:
    """Draw a gnarly organic tapering 3-4px banyan root along (x_left, y, width) rows.

    Shaded from 45-deg top-left: bright bark ridge on left, mid bark core, dark bark right edge.
    """
    for xl, y, w in waypoints:
        if w <= 2:
            cv.set(xl, y, BK_LIT)
            cv.set(xl + 1, y, BK_DRK)
        elif w == 3:
            cv.set(xl, y, BK_BRI)
            cv.set(xl + 1, y, BK_MID)
            cv.set(xl + 2, y, BK_SHD)
        elif w == 4:
            cv.set(xl, y, BK_BRI)
            cv.set(xl + 1, y, BK_LIT)
            cv.set(xl + 2, y, BK_MID)
            cv.set(xl + 3, y, BK_SHD)
        else:
            cv.set(xl, y, BK_HGL)
            cv.set(xl + 1, y, BK_BRI)
            for dx in range(2, w - 2):
                cv.set(xl + dx, y, BK_MID)
            cv.set(xl + w - 2, y, BK_DRK)
            cv.set(xl + w - 1, y, BK_SHD)
        if cast_shadow_right is not None:
            cv.set(xl + w, y, cast_shadow_right)


def draw_ground_and_shadow(cv: Canvas) -> None:
    """Opaque 2px base contact shadow + cracked root-bed soil under car & banyan flares."""
    # Opaque 2px grounded contact shadow (y=60..61 with stepped organic contour)
    cv.hline(5, 59, 60, INK1)
    cv.hline(6, 58, 61, INK0)
    cv.hline(9, 25, 62, INK0)
    cv.hline(29, 55, 62, INK0)

    # Deep undercarriage clearance shadow between wheels (y=56..59)
    cv.rect(9, 56, 56, 59, INK0)

    # Cracked soil beds under root flares
    cv.rect(6, 58, 16, 59, SL_DRK)
    cv.hline(7, 14, 58, SL_MID)
    cv.hline(8, 12, 57, SL_LIT)

    cv.rect(26, 58, 36, 59, SL_DRK)
    cv.hline(27, 34, 58, SL_MID)

    cv.rect(51, 58, 58, 59, SL_DRK)
    cv.hline(52, 57, 58, SL_MID)


def draw_back_banyan_trunks(cv: Canvas) -> None:
    """Massive gnarled banyan strangler trunk rising directly behind the 3/4 sedan."""
    # Core fused banyan trunk mass behind the sedan roof (x=17..37, y=24..36)
    for y in range(25, 36):
        cv.hline(17, 37, y, BK_DRK)

    # Left thick trunk column curving up from behind rear trunk/window into left bough
    left_trunk = [
        (13, 25, 6),
        (14, 26, 6),
        (14, 27, 6),
        (15, 28, 6),
        (15, 29, 6),
        (15, 30, 6),
        (14, 31, 6),
        (14, 32, 6),
        (13, 33, 6),
        (13, 34, 6),
        (12, 35, 6),
        (12, 36, 5),
        (11, 37, 5),
        (11, 38, 4),
        (10, 39, 4),
        (10, 40, 4),
        (9, 41, 4),
    ]
    draw_root_path(cv, left_trunk)

    # Center-main gnarled trunk column rising from behind cabin roof into crown (x=23..35)
    center_trunk = [
        (23, 24, 9),
        (23, 25, 10),
        (24, 26, 10),
        (24, 27, 10),
        (24, 28, 9),
        (25, 29, 9),
        (25, 30, 9),
        (25, 31, 9),
        (25, 32, 9),
        (25, 33, 9),
    ]
    draw_root_path(cv, center_trunk)
    # Bark furrow crease splitting the main trunk into braided banyan stems
    cv.vline(28, 25, 33, BK_SHD)
    cv.vline(29, 26, 33, BK_LIT)
    cv.vline(30, 27, 33, BK_BRI)

    # Right diagonal bough & aerial prop root descending behind windshield/hood (x=41..48)
    right_prop = [
        (40, 26, 5),
        (41, 27, 5),
        (41, 28, 5),
        (42, 29, 5),
        (43, 30, 5),
        (43, 31, 5),
        (44, 32, 5),
        (44, 33, 5),
        (45, 34, 4),
        (45, 35, 4),
        (46, 36, 4),
        (46, 37, 4),
        (46, 38, 4),
        (47, 39, 4),
        (47, 40, 4),
        (47, 41, 4),
    ]
    draw_root_path(cv, right_prop)

    # Outer hanging banyan aerial root tendrils framing left & right canopy eaves
    # Left hanging aerial root curving slightly inward toward rear bumper (x=7..9, y=28..43)
    hang_left = [
        (7, 28, 3),
        (7, 29, 3),
        (7, 30, 3),
        (8, 31, 3),
        (8, 32, 3),
        (8, 33, 3),
        (8, 34, 2),
        (8, 35, 2),
        (9, 36, 2),
        (9, 37, 2),
        (9, 38, 2),
        (9, 39, 2),
        (9, 40, 2),
        (9, 41, 2),
    ]
    draw_root_path(cv, hang_left)

    # Far-right hanging aerial root dangling above front headlight/hood tip (x=53..55, y=28..41)
    hang_right = [
        (53, 28, 3),
        (53, 29, 3),
        (53, 30, 3),
        (54, 31, 3),
        (54, 32, 2),
        (54, 33, 2),
        (54, 34, 2),
        (55, 35, 2),
        (55, 36, 2),
        (55, 37, 2),
        (55, 38, 2),
        (55, 39, 2),
    ]
    draw_root_path(cv, hang_right)


def draw_sedan_34(cv: Canvas) -> None:
    """Type-C orthographic 3/4 rusted sedan wreck facing right.

    Modeled strictly after mc-prop-kr-porter-blue-r.png & wl-w06-grove-van-jungle.png:
    - Cabin roof 3/4 horizontal top plane: y=33..40 (7px lit surface + contour = 8px tall!), x=19..40
    - Sloped 3/4 windshield plane: x=40..46, y=34..46
    - Sloped 3/4 rear window plane: x=15..19, y=35..42
    - Rear trunk 3/4 horizontal top plane: y=41..46 (5px lit surface!), x=8..15
    - Front hood 3/4 horizontal top plane: y=41..47 (6px lit surface!), x=45..57
    - Side windows & cabin pillars: y=41..46, x=19..41
    - Side doors, rust patches, headlights/grille, bumpers, wheel arches & tires: y=47..59
    """
    # ------------------------------------------------------------------
    # 1. CABIN ROOF 3/4 HORIZONTAL TOP PLANE (8px tall: y=33..40, x=19..40)
    # ------------------------------------------------------------------
    # Far horizontal roof edge (y=33)
    cv.hline(20, 39, 33, ST_MID)
    cv.hline(33, 40, 33, ST_DRK)
    # Broad sunlit 3/4 horizontal roof top surface (y=34..39 = 6 full horizontal lit rows!)
    cv.rect(19, 34, 40, 39, CR_BRT)
    # Top-left bright sun sheen clusters on horizontal roof plane
    cv.rect(20, 34, 27, 36, CR_HGL)
    cv.rect(33, 34, 38, 36, CR_HGL)
    # Horizontal stamped roof rib / sunroof seam (reinforces 0-deg horizontal 3/4 plane!)
    cv.hline(21, 39, 37, CR_TOP)
    cv.hline(21, 39, 38, CR_BRT)
    cv.hline(22, 27, 39, CR_TOP)
    cv.hline(33, 38, 39, CR_TOP)
    # Crisp 1px front/near bevel highlight lip at y=40 before side window header!
    cv.hline(19, 40, 40, CR_HGL)
    # Oxidized rust clusters on 3/4 roof top plane (2-5px coherent patches)
    cv.rect(23, 35, 26, 37, RS_LIT)
    cv.hline(24, 27, 37, RS_MID)
    cv.hline(23, 25, 35, RS_BRT)
    cv.rect(35, 36, 38, 38, RS_MID)
    cv.hline(35, 37, 36, RS_LIT)

    # ------------------------------------------------------------------
    # 2. WINDSHIELD 3/4 SLOPED PLANE (x=40..47, y=34..46)
    # ------------------------------------------------------------------
    # Seamless sloped A-pillar + 3/4 windshield polygon (zero internal gaps!)
    for y in range(34, 47):
        ap_x = 40 + (y - 34) // 4  # near A-pillar x: 40 -> 43 smoothly
        xr = min(47, 43 + (y - 33) // 2)  # far windshield edge: 43 -> 47
        # Fill solid cabin/pillar backing behind A-pillar so no sky leaks
        cv.hline(39, ap_x, y, CR_MID)
        cv.set(ap_x, y, CR_BRT if y < 43 else CR_HGL)
        for x in range(ap_x + 1, xr + 1):
            cv.set(x, y, GL_DRK)
        if y <= 42:
            cv.set(xr, y, ST_DRK)  # far right A-pillar border
    # Crisp diagonal sky reflection bands across 3/4 windshield
    cv.hline(42, 43, 36, GL_HGL)
    cv.hline(42, 44, 37, GL_SKY)
    cv.hline(43, 45, 38, GL_HGL)
    cv.hline(43, 45, 41, GL_LIT)
    cv.hline(44, 46, 42, GL_MID)

    # ------------------------------------------------------------------
    # 3. REAR WINDOW & 3/4 HORIZONTAL TRUNK TOP PLANE (x=8..19, y=34..46)
    # ------------------------------------------------------------------
    # Seamless sloped rear backlight glass + C-pillar (x=14..19, y=34..41)
    for y in range(34, 42):
        xl = max(14, 17 - (y - 34) // 2)
        cp_x = 19 - (y - 34) // 5  # C-pillar x: 19 -> 18
        for x in range(xl, cp_x):
            cv.set(x, y, GL_DRK)
        cv.hline(cp_x, 19, y, CR_TOP)
        cv.set(xl, y, ST_MID)
    cv.hline(16, 17, 36, GL_HGL)
    cv.hline(15, 17, 37, GL_LIT)

    # Rear Trunk 3/4 Horizontal Top Plane (6px tall: y=41..46, x=8..18)
    cv.rect(15, 41, 19, 46, CR_MID)  # solid C-pillar base junction (zero gaps!)
    cv.hline(9, 17, 41, ST_MID)      # far horizontal edge of trunk deck
    cv.rect(8, 42, 17, 45, CR_BRT)   # sunlit 3/4 horizontal trunk top plane!
    cv.rect(9, 42, 13, 43, CR_HGL)   # sunlit top-left sheen
    cv.hline(9, 16, 44, CR_TOP)      # trunk panel crease
    cv.hline(8, 17, 46, CR_HGL)      # 1px front bevel lip of trunk deck
    # Rust cluster on trunk top plane
    cv.rect(11, 43, 13, 45, RS_MID)
    cv.hline(10, 12, 43, RS_LIT)

    # ------------------------------------------------------------------
    # 4. FRONT HOOD 3/4 HORIZONTAL TOP PLANE (7px tall: y=41..47, x=45..57)
    # ------------------------------------------------------------------
    # Far horizontal edge of hood (y=41)
    cv.hline(46, 56, 41, ST_MID)
    cv.set(57, 42, ST_DRK)
    # Broad sunlit horizontal 3/4 hood top surface (y=42..46 = 5 solid lit rows + lip at y=47!)
    cv.rect(45, 42, 57, 46, CR_BRT)
    cv.rect(49, 42, 55, 43, CR_HGL)  # bright top-left sunlit hood plane sheen
    cv.hline(46, 56, 45, CR_TOP)     # horizontal 0-deg hood stamped crease line
    cv.hline(49, 56, 46, CR_BRT)
    # Crisp 1px front/near hood bevel highlight lip at y=47!
    cv.hline(43, 57, 47, CR_HGL)
    # Dark cowl air-intake slot at windshield base (x=45..46, y=42..45)
    cv.vline(45, 42, 45, CR_DRK)
    # Oxidized rust cluster on sunlit 3/4 hood top plane (x=52..55, y=43..45)
    cv.rect(52, 43, 55, 45, RS_MID)
    cv.hline(51, 53, 43, RS_BRT)
    cv.hline(52, 54, 44, RS_LIT)

    # ------------------------------------------------------------------
    # 5. SIDE WINDOWS & CABIN PILLARS (y=41..46, x=19..41)
    # ------------------------------------------------------------------
    cv.rect(19, 41, 41, 46, CR_MID)
    # Rear passenger side window (x=21..28, y=41..46)
    cv.rect(21, 41, 28, 46, GL_OUT)
    cv.rect(22, 42, 28, 45, GL_DRK)
    cv.hline(23, 25, 42, GL_HGL)
    cv.hline(22, 24, 43, GL_LIT)
    # B-pillar (x=29..30, y=41..46)
    cv.vline(29, 41, 46, CR_LIT)
    cv.vline(30, 41, 46, CR_DRK)
    # Front driver side window (x=32..40, y=41..46)
    cv.rect(32, 41, 40, 46, GL_OUT)
    cv.rect(33, 42, 39, 45, GL_DRK)
    cv.hline(34, 36, 42, GL_SKY)
    cv.hline(33, 35, 43, GL_HGL)
    cv.hline(33, 34, 44, GL_LIT)
    cv.rect(37, 43, 39, 45, INK0)    # broken open window gap
    # Side mirror (x=40..41, y=45..46)
    cv.rect(40, 45, 41, 46, ST_DRK)

    # ------------------------------------------------------------------
    # 6. SIDE DOORS, FENDERS, HEADLIGHTS/GRILLE, BUMPERS (y=47..56)
    # ------------------------------------------------------------------
    # Continuous horizontal beltline highlight at y=47
    cv.hline(8, 43, 47, CR_BRT)
    # Upper & mid door panels (y=48..53)
    cv.rect(8, 48, 57, 50, CR_LIT)
    cv.rect(8, 51, 57, 53, CR_MID)
    # Lower rocker shadow (y=54..55)
    cv.rect(9, 54, 56, 55, CR_DRK)
    cv.hline(10, 55, 56, CR_SHD)

    # Vertical door shutlines & door handles
    cv.vline(20, 48, 54, CR_DRK)
    cv.vline(30, 47, 55, CR_DRK)
    cv.vline(41, 48, 54, CR_DRK)
    cv.hline(23, 24, 49, ST_HGL)
    cv.hline(23, 24, 50, CR_SHD)
    cv.hline(34, 35, 49, ST_HGL)
    cv.hline(34, 35, 50, CR_SHD)

    # Oxidized rust clusters along side doors & wheel arches
    cv.rect(24, 52, 28, 54, RS_MID)
    cv.hline(25, 27, 52, RS_LIT)
    cv.hline(25, 28, 54, RS_DRK)

    cv.rect(35, 51, 39, 53, RS_MID)
    cv.hline(36, 38, 51, RS_BRT)
    cv.hline(34, 37, 54, RS_DRK)

    cv.rect(10, 49, 12, 51, RS_MID)
    cv.hline(10, 11, 49, RS_LIT)

    # Rear tail panel, red taillight & steel rear bumper (x=6..10, y=48..56)
    cv.vline(7, 47, 53, CR_OUT)
    cv.rect(8, 48, 9, 50, TL_BRT)
    cv.hline(8, 9, 51, TL_LIT)
    cv.hline(8, 9, 52, TL_DRK)
    cv.rect(6, 54, 10, 55, ST_BRT)
    cv.hline(6, 9, 54, ST_HGL)
    cv.hline(6, 10, 56, ST_DRK)

    # Front vertical grille, 3/4 headlights & front bumper (x=54..59, y=48..56)
    cv.rect(55, 48, 58, 54, ST_DRK)
    # Near headlight (x=54..55, y=48..50)
    cv.rect(54, 48, 55, 50, HL_LIT)
    cv.hline(54, 55, 48, HL_BRT)
    # Horizontal dark grille bars (x=56..57, y=49..53)
    cv.rect(56, 49, 57, 53, INK1)
    cv.hline(56, 57, 50, ST_LIT)
    cv.hline(56, 57, 52, ST_MID)
    # Far right headlight edge (x=58, y=48..50)
    cv.vline(58, 48, 50, HL_MID)
    cv.set(58, 48, HL_LIT)
    # Front steel bumper (x=54..59, y=54..56)
    cv.rect(54, 54, 59, 55, ST_BRT)
    cv.hline(55, 58, 54, ST_HGL)
    cv.hline(54, 59, 56, ST_DRK)

    # ------------------------------------------------------------------
    # 7. WHEEL ARCHES & SUNKEN TIRES (rear x=13..21, front x=43..51, y=51..59)
    # ------------------------------------------------------------------
    for wx in (13, 43):
        # Dark wheel well arch cutout
        cv.hline(wx + 2, wx + 6, 51, TR_CAV)
        cv.hline(wx + 1, wx + 7, 52, TR_CAV)
        cv.rect(wx, 53, wx + 8, 58, TR_CAV)
        # Rubber tire ring (properly bounded x1, y1, x2, y2!)
        cv.hline(wx + 2, wx + 6, 52, TR_MID)
        cv.rect(wx + 1, 53, wx + 7, 58, TR_DRK)
        cv.hline(wx + 2, wx + 6, 53, TR_LIT)
        cv.vline(wx + 1, 54, 57, TR_MID)
        cv.hline(wx + 2, wx + 6, 59, INK0)
        # Rusty steel wheel rim hub (3x3 center)
        cv.rect(wx + 3, 54, wx + 5, 57, ST_LIT)
        cv.hline(wx + 3, wx + 4, 54, ST_BRT)
        cv.set(wx + 4, 56, RS_MID)
        cv.set(wx + 5, 56, ST_DRK)


def draw_over_car_strangler_roots(cv: Canvas) -> None:
    """Organic curved 3-4px banyan strangler roots wrapping OVER the 3/4 car roof & hood.

    Carefully routed so wide sunlit expanses of the 8px-tall 3/4 roof top plane
    (x=21..27 and x=32..40) and 7px-tall 3/4 hood top plane (x=49..57) remain
    completely unobstructed and unmistakably horizontal!
    """
    # ------------------------------------------------------------------
    # ROOT 1: Rear-Left Strangler Buttress Root
    # Curves over rear-left corner of roof (x=17..20), snakes down C-pillar & rear fender
    # ------------------------------------------------------------------
    root1_roof = [
        (16, 31, 4),
        (16, 32, 4),
        (17, 33, 4),
        (17, 34, 4),
        (17, 35, 4),
        (18, 36, 3),
        (18, 37, 3),
        (18, 38, 3),
        (18, 39, 3),
        (17, 40, 4),
    ]
    draw_root_path(cv, root1_roof, cast_shadow_right=CR_TOP)

    root1_body = [
        (17, 41, 3),
        (16, 42, 3),
        (16, 43, 3),
        (15, 44, 3),
        (15, 45, 3),
        (14, 46, 3),
        (14, 47, 3),
        (13, 48, 3),
        (12, 49, 4),
        (12, 50, 3),
        (11, 51, 3),
        (11, 52, 3),
        (10, 53, 3),
        (10, 54, 4),
        (9, 55, 4),
        (9, 56, 5),
        (8, 57, 6),
        (7, 58, 7),
    ]
    draw_root_path(cv, root1_body)

    # ------------------------------------------------------------------
    # ROOT 2: Center Hero Strangler Aerial Root
    # Emerges from main trunk above roof (x=27..30), creeps diagonally across middle
    # of sunlit 3/4 roof top plane (x=28..31, y=33..40), bends over front bevel lip,
    # snakes down B-pillar (x=29..32, y=41..55), and forks into two ground roots!
    # ------------------------------------------------------------------
    root2_upper = [
        (27, 30, 4),
        (27, 31, 4),
        (28, 32, 4),
        (28, 33, 4),
    ]
    draw_root_path(cv, root2_upper)

    root2_roof = [
        (28, 34, 3),
        (28, 35, 4),
        (29, 36, 3),
        (29, 37, 3),
        (29, 38, 4),
        (29, 39, 4),
        (29, 40, 4),
    ]
    draw_root_path(cv, root2_roof, cast_shadow_right=CR_TOP)

    root2_pillar = [
        (30, 41, 3),
        (30, 42, 3),
        (29, 43, 3),
        (29, 44, 3),
        (29, 45, 3),
        (29, 46, 4),
        (29, 47, 4),
        (30, 48, 3),
        (30, 49, 3),
        (30, 50, 3),
        (29, 51, 4),
        (29, 52, 4),
        (29, 53, 4),
        (28, 54, 4),
        (28, 55, 5),
        (27, 56, 6),
        (26, 57, 7),
        (25, 58, 9),
    ]
    draw_root_path(cv, root2_pillar, cast_shadow_right=CR_SHD)
    # Secondary tendril branching off Root 2 onto lower front door (x=32..35, y=52..57)
    tendril2 = [
        (32, 53, 2),
        (33, 54, 2),
        (33, 55, 2),
        (34, 56, 3),
        (34, 57, 3),
    ]
    draw_root_path(cv, tendril2)

    # ------------------------------------------------------------------
    # ROOT 3: Hood-Wrapping Aerial Root
    # Descends from right bough onto windshield cowl & left edge of 3/4 hood top plane
    # (x=45..48, y=40..47 — leaving x=49..57 of sunlit hood top plane completely clear!),
    # then drapes diagonally down front fender just behind front wheel arch!
    # ------------------------------------------------------------------
    root3_hood = [
        (46, 40, 3),
        (46, 41, 3),
        (46, 42, 3),
        (46, 43, 3),
        (45, 44, 3),
        (45, 45, 3),
        (44, 46, 3),
        (43, 47, 3),
    ]
    draw_root_path(cv, root3_hood, cast_shadow_right=CR_TOP)

    root3_fender = [
        (42, 48, 3),
        (42, 49, 3),
        (41, 50, 3),
        (41, 51, 3),
        (40, 52, 3),
        (40, 53, 3),
        (40, 54, 3),
        (39, 55, 4),
        (39, 56, 4),
        (38, 57, 5),
        (38, 58, 5),
    ]
    draw_root_path(cv, root3_fender)


def stamp_leaf_tuft(cv: Canvas, x0: int, y0: int, variant: int, tone: str) -> None:
    """Stamp a crisp stepped 2-5px olive-sage leaf tuft cluster (keyaki craft style).

    Zero smooth arcs or concentric circles! Every tuft uses jagged/stepped 2-5px leaf
    blades lit strictly from 45-deg top-left.
    """
    if tone == "bright":
        cmap = {
            "o": LF_DRK,
            "d": LF_MID,
            "m": LF_LIT,
            "l": LF_BRI,
            "h": LF_HGL,
            "s": LF_SHD,
        }
    elif tone == "lit":
        cmap = {
            "o": LF_DRK,
            "d": LF_DRK,
            "m": LF_MID,
            "l": LF_LIT,
            "h": LF_BRI,
            "s": LF_SHD,
        }
    elif tone == "moss_lit":
        cmap = {
            "o": MS_DRK,
            "d": MS_DRK,
            "m": MS_MID,
            "l": MS_LIT,
            "h": MS_BRI,
            "s": LF_SHD,
        }
    elif tone == "mid":
        cmap = {
            "o": LF_SHD,
            "d": LF_DRK,
            "m": LF_MID,
            "l": LF_LIT,
            "h": LF_LIT,
            "s": LF_OUT,
        }
    else:  # "shade"
        cmap = {
            "o": LF_OUT,
            "d": LF_SHD,
            "m": LF_DRK,
            "l": LF_MID,
            "h": LF_MID,
            "s": LF_OUT,
        }

    templates = [
        # Variant 0: 9x6 stepped double-blade spray
        [
            "..oo..oo.",
            ".ohhllhmo",
            "ohllllmm.",
            "olllmmmds",
            ".ommddss.",
            "..ddss...",
        ],
        # Variant 1: 10x6 serrated fan tuft
        [
            "...ooo....",
            ".oohhhmoo.",
            "ohllllllmo",
            "ollmmmmdms",
            ".omdddddss",
            "...ss.sss.",
        ],
        # Variant 2: 8x5 compact stepped wedge tuft
        [
            "..ooo...",
            ".ohhlmoo",
            "ohlllmm.",
            ".ommmdds",
            "..ddsss.",
        ],
        # Variant 3: 11x6 wide banyan bough leaf shelf
        [
            "..ooo..ooo.",
            ".ohhlmohhmo",
            "ohlllllllmo",
            ".ommmmmddds",
            "..ddssddss.",
            "....ss..ss.",
        ],
        # Variant 4: 7x5 notched side-sprig
        [
            ".ooo...",
            "ohhlmo.",
            "olllmm.",
            ".ommdds",
            "..dsss.",
        ],
    ]
    cv.stamp(x0, y0, templates[variant % len(templates)], cmap)


def draw_banyan_canopy(cv: Canvas) -> None:
    """Wide spreading banyan crown (y=2..32, x=3..60) made of crisp stepped 2-5px tufts.

    Leaves y>=33 completely clear over the sunlit 3/4 car roof top plane (y=33..40)
    except where gnarled roots physically touch the roof!
    """
    # 1. Deep shaded interior crown foliage core (staggered, zero flat horizontal hedge cut!)
    cv.rect(20, 6, 39, 14, LF_SHD)
    cv.rect(12, 12, 50, 24, LF_OUT)
    cv.rect(7, 17, 19, 26, LF_OUT)
    cv.rect(22, 17, 38, 27, LF_OUT)
    cv.rect(42, 17, 56, 26, LF_OUT)
    cv.rect(16, 9, 45, 16, LF_SHD)

    # Gnarled wooden boughs visibly forking out from trunk into canopy crevices
    # Left interior bough branch (x=17..24, y=19..26)
    left_bough = [
        (17, 20, 3),
        (18, 21, 3),
        (19, 22, 4),
        (20, 23, 4),
        (21, 24, 4),
        (22, 25, 4),
    ]
    draw_root_path(cv, left_bough)
    # Right interior bough branch (x=35..43, y=19..26)
    right_bough = [
        (40, 20, 3),
        (39, 21, 3),
        (38, 22, 4),
        (37, 23, 4),
        (36, 24, 4),
        (35, 25, 4),
    ]
    draw_root_path(cv, right_bough)

    # 2. Lower shaded banyan bough eaves (undulating stepped tufts stopping at y=30..32 above roof y=33!)
    # Lower-right spreading eave (x=40..60, y=21..31)
    stamp_leaf_tuft(cv, 49, 20, 1, "shade")
    stamp_leaf_tuft(cv, 43, 25, 3, "shade")
    stamp_leaf_tuft(cv, 52, 24, 4, "shade")
    stamp_leaf_tuft(cv, 36, 23, 2, "shade")

    # Lower-left spreading eave (x=3..21, y=20..31)
    stamp_leaf_tuft(cv, 3, 21, 0, "mid")
    stamp_leaf_tuft(cv, 10, 25, 2, "shade")
    stamp_leaf_tuft(cv, 4, 25, 4, "shade")

    # Lower-center eave directly hugging upper banyan trunk (staggered y=24..31, above roof y=33!)
    stamp_leaf_tuft(cv, 21, 25, 2, "shade")
    stamp_leaf_tuft(cv, 29, 24, 0, "shade")

    # 3. Mid-tier spreading boughs (left & right wings)
    # Upper-right spreading bough (x=37..59, y=7..23)
    stamp_leaf_tuft(cv, 41, 8, 1, "lit")
    stamp_leaf_tuft(cv, 47, 11, 0, "mid")
    stamp_leaf_tuft(cv, 38, 13, 3, "moss_lit")
    stamp_leaf_tuft(cv, 50, 15, 2, "mid")
    stamp_leaf_tuft(cv, 45, 17, 3, "mid")
    stamp_leaf_tuft(cv, 52, 19, 4, "shade")

    # Upper-left spreading bough (x=4..25, y=7..23)
    stamp_leaf_tuft(cv, 11, 7, 1, "bright")
    stamp_leaf_tuft(cv, 5, 12, 0, "bright")
    stamp_leaf_tuft(cv, 12, 14, 3, "moss_lit")
    stamp_leaf_tuft(cv, 4, 17, 2, "lit")
    stamp_leaf_tuft(cv, 10, 19, 1, "mid")

    # 4. Carve crisp deep interior shadow clefts between major bough masses
    cv.rect(22, 13, 25, 16, LF_OUT)
    cv.rect(23, 15, 26, 18, LF_SHD)
    cv.rect(36, 13, 39, 16, LF_OUT)
    cv.rect(35, 15, 38, 18, LF_SHD)
    cv.rect(18, 22, 21, 24, LF_OUT)
    cv.rect(38, 22, 41, 24, LF_OUT)

    # 5. Top-center apex crown bough (x=19..42, y=2..14)
    stamp_leaf_tuft(cv, 23, 2, 3, "bright")
    stamp_leaf_tuft(cv, 18, 5, 0, "bright")
    stamp_leaf_tuft(cv, 31, 5, 1, "lit")
    stamp_leaf_tuft(cv, 24, 8, 3, "lit")
    stamp_leaf_tuft(cv, 33, 9, 2, "moss_lit")

    # 6. Front-center overlapping hero bough (x=21..40, y=15..25)
    stamp_leaf_tuft(cv, 24, 15, 1, "bright")
    stamp_leaf_tuft(cv, 31, 16, 0, "lit")
    stamp_leaf_tuft(cv, 20, 18, 2, "lit")
    stamp_leaf_tuft(cv, 27, 20, 2, "mid")

    # 7. Hanging banyan moss/leaf tendrils dripping at outer left & right eaves only
    # (kept away from x=20..40 so 3/4 car roof top plane stays 100% open & readable!)
    cv.rect(5, 28, 6, 30, LF_MID)
    cv.rect(5, 31, 6, 32, LF_DRK)
    cv.rect(12, 28, 13, 30, LF_DRK)
    cv.rect(12, 31, 13, 32, LF_SHD)
    cv.rect(56, 28, 57, 30, LF_DRK)
    cv.rect(56, 31, 57, 32, LF_OUT)

    # 8. Open top-left sel-out & contour cleanup on canopy (y <= 32)
    enforce_canopy_selout(cv, y_max=32)


def enforce_canopy_selout(cv: Canvas, y_max: int) -> None:
    """Open top-left sel-out (tinted mid-dark olive, zero dark ring on top-left)
    and crisp shaded bottom-right sel-out."""
    for _ in range(2):
        for y in range(1, y_max + 1):
            for x in range(1, W - 1):
                c = cv.get(x, y)
                n_solid = sum(
                    1
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if cv.get(x + dx, y + dy) != TRANSPARENT
                )
                if c == TRANSPARENT and n_solid == 4:
                    cv.set(x, y, LF_SHD)
                elif c != TRANSPARENT and n_solid <= 1:
                    cv.set(x, y, TRANSPARENT)

    for y in range(1, y_max + 1):
        for x in range(1, W - 1):
            c = cv.get(x, y)
            if c == TRANSPARENT:
                continue
            up_empty = cv.get(x, y - 1) == TRANSPARENT
            left_empty = cv.get(x - 1, y) == TRANSPARENT
            down_empty = cv.get(x, y + 1) == TRANSPARENT
            right_empty = cv.get(x + 1, y) == TRANSPARENT

            if (up_empty or left_empty) and not down_empty:
                if c in (LF_OUT, LF_SHD):
                    cv.set(x, y, LF_DRK)
            elif down_empty or right_empty:
                if c in (LF_HGL, LF_BRI, LF_LIT, MS_BRI, MS_LIT):
                    cv.set(x, y, LF_DRK if up_empty else LF_OUT)


def draw_undergrowth_and_vines(cv: Canvas) -> None:
    """Mutant vines & stepped olive-sage undergrowth tufts grounding the base."""
    # Mutant vine creeping from cracked earth up rear door seam (x=20..24, y=50..59)
    cv.rect(21, 56, 22, 59, VN_DRK)
    cv.rect(22, 53, 23, 56, VN_MID)
    cv.rect(22, 51, 23, 53, VN_LIT)
    cv.hline(23, 24, 50, VN_BRI)
    cv.hline(20, 21, 55, VN_LIT)

    shrub_map = {
        "d": LF_DRK,
        "m": LF_MID,
        "l": LF_LIT,
        "h": LF_BRI,
        "s": LF_OUT,
        "o": LF_SHD,
    }
    # Left base stepped shrub tuft around banyan root flare (x=3..11, y=54..59)
    cv.stamp(
        3,
        54,
        [
            "..dd.ll..",
            ".dllhhmo.",
            "dllmmmmso",
            "dmmddssss",
            ".ssssssss",
        ],
        shrub_map,
    )

    # Center-front low moss tuft beside center strangler root flare (x=32..40, y=55..59)
    cv.stamp(
        32,
        55,
        [
            "..ddll..",
            ".dlhhmmo",
            "dmmmddss",
            ".ssssss.",
        ],
        shrub_map,
    )

    # Right front bumper scrub tuft (x=52..60, y=54..59)
    cv.stamp(
        52,
        55,
        [
            "..dd.ll.",
            ".dllhhmo",
            "dmmmmdds",
            ".ssssss.",
        ],
        shrub_map,
    )


def clean_single_pixel_noise(cv: Canvas) -> None:
    """Eliminate any accidental 1px isolated color speckles (enforce >=2px clusters)."""
    for _ in range(2):
        updates: list[tuple[int, int, tuple[int, int, int, int]]] = []
        for y in range(H):
            for x in range(W):
                c = cv.get(x, y)
                if c == TRANSPARENT:
                    continue
                has_same = False
                neighbor_counts: dict[tuple[int, int, int, int], int] = {}
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nc = cv.get(x + dx, y + dy)
                        if nc == c:
                            has_same = True
                            break
                        if nc != TRANSPARENT:
                            neighbor_counts[nc] = neighbor_counts.get(nc, 0) + 1
                    if has_same:
                        break
                if not has_same and neighbor_counts:
                    best = max(neighbor_counts.items(), key=lambda kv: kv[1])[0]
                    updates.append((x, y, best))
        for x, y, best in updates:
            cv.set(x, y, best)


def main() -> None:
    cv = Canvas(W, H)

    draw_ground_and_shadow(cv)
    draw_back_banyan_trunks(cv)
    draw_sedan_34(cv)
    draw_over_car_strangler_roots(cv)
    draw_banyan_canopy(cv)
    draw_undergrowth_and_vines(cv)
    clean_single_pixel_noise(cv)

    out_path = (
        Path(__file__).resolve().parent
        / "pieces"
        / "wl-w06-tree-car-banyan.png"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGBA", (W, H))
    flat = [cv.px[y][x] for y in range(H) for x in range(W)]
    img.putdata(flat)
    img.save(out_path)
    print(f"Wrote {out_path} ({W}x{H})")


if __name__ == "__main__":
    main()
