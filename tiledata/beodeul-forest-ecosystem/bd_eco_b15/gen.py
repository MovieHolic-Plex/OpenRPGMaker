"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b15 (1 sprite)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/beodeul-forest-ecosystem/palette_oak_ecosystem_24.json"
)
OUT_DIR = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/beodeul-forest-ecosystem/bd_eco_b15/pieces"
)
RAMPS = PaletteRamps.from_json(PALETTE_PATH)


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Draw a chunky 2-6px stepped pixel tuft pad with optional corner notches (zero radial rings)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if (notch & 1) and dx == 0 and dy == 0:
                    continue
                if (notch & 2) and dx == w - 1 and dy == 0:
                    continue
                if (notch & 4) and dx == 0 and dy == h - 1:
                    continue
                if (notch & 8) and dx == w - 1 and dy == h - 1:
                    continue
            c.P(x + dx, y + dy, mat, t)


def leaf_tuft(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, mat: str, t: int) -> None:
    """Draw a serrated stepped diamond/octagonal 2-5px pixel leaf cluster (zero smooth radial rings)."""
    for dy in range(-ry, ry + 1):
        # Stepped integer bevel width (octagonal/serrated pixel-art leaf pad)
        shrink = (abs(dy) * max(1, rx // 2)) // max(1, ry)
        if abs(dy) == ry and rx >= 3:
            shrink = max(shrink, rx // 2)
        hw = max(1, rx - shrink)
        c.HL(cx - hw, cy + dy, hw * 2 + (1 if (dy + rx) % 2 == 0 else 0), mat, t)


def oak_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mat: str = "foliage",
    bright_crown: bool = True,
    deep_base: bool = True,
    variant: int = 0,
) -> None:
    """Sculpt an organic 3D clay broadleaf cluster from overlapping serrated keyaki leaf tufts.

    Lit from 45-deg top-left with strict selective outlining:
      - Open sunlit top-left serrated crowns (tones 4..5, zero dark outline ring)
      - Diagonal stepped mid-tone leaf clusters (tones 2..3)
      - Darkest shades (0..1) strictly on scalloped bottom-right overhangs & inter-lobe crevices
    """
    v = variant % 3
    cx, cy = x + w // 2, y + h // 2
    rx, ry = max(4, w // 2), max(3, h // 2)

    # 1. Scalloped bottom-right overhang & deep under-bough cups (tones 0..1)
    if deep_base:
        leaf_tuft(c, cx + 2, cy + 2, rx - 1, ry - 1, mat, 0)
        leaf_tuft(c, cx - rx // 2 + 1, cy + ry - 2, max(3, rx // 2), 2, mat, 0)
        leaf_tuft(c, cx + rx - 3, cy + 1, 3, max(2, ry // 2), mat, 0)
    leaf_tuft(c, cx + 1, cy + 1, rx - 1, ry - 1, mat, 1)

    # 2. Cool shadow-green & mid-forest serrated leaf sub-tufts breaking any rectangular silhouette (tones 2..3)
    leaf_tuft(c, cx, cy, rx - 1, ry - 1, mat, 2)
    leaf_tuft(c, cx - rx // 2, cy + 1 - (v == 1), max(3, rx // 2 + 1), max(2, ry // 2 + 1), mat, 3)
    leaf_tuft(c, cx + rx // 2 - 1, cy - 1 + (v == 2), max(3, rx // 2), max(2, ry // 2), mat, 2)
    leaf_tuft(c, cx - 1, cy - 1, max(4, rx - 2), max(3, ry - 2), mat, 3)
    # Protruding serrated keyaki leaf ears around crown perimeter
    pad(c, x, cy - 2 + v, 4, 4, mat, 3, notch=5)
    pad(c, x + w - 4, cy - 1 + (v % 2), 4, 4, mat, 1 if deep_base else 2, notch=10)
    pad(c, cx - 3 + v, y + h - 3, 5, 3, mat, 0 if deep_base else 1, notch=12)

    # Deep inter-tuft diagonal leaf pockets inside larger boughs (sculpted 3D sub-volumes)
    if w >= 16 and h >= 12:
        pad(c, cx + 1, cy + 1, 5, 3, mat, 1, notch=9)
        pad(c, cx - 5, cy + 2, 5, 2, mat, 2, notch=0)
        leaf_tuft(c, cx + 3, cy - 2, 4, 3, mat, 3)

    # 3. Sunlit 45-deg top-left olive-green stepped tuft clusters (tone 4, open silhouette edge)
    leaf_tuft(c, cx - 2, cy - 2, max(3, (rx * 3) // 5), max(2, (ry * 3) // 5), mat, 4)
    leaf_tuft(c, x + 4 + v, y + 3, max(3, rx // 2), max(2, ry // 2 - 1), mat, 4)
    pad(c, cx - 1, y + 1, max(4, rx // 2 + 1), 3, mat, 4, notch=3)

    # 4. Bright chartreuse crown tuft tips (tone 5, contiguous 3-5px clusters, zero 1px confetti)
    if bright_crown:
        pad(c, cx - rx // 2 - 1 + v, y + 1, max(3, rx // 2), 3, mat, 5, notch=3)
        pad(c, x + 3, y + 3 + (v % 2), max(3, rx // 3 + 1), 2, mat, 5, notch=1)
        if w >= 18:
            pad(c, cx + 1, y + 2, 4, 2, mat, 5, notch=2)


def bark_slices(
    c: MaterialCanvas,
    slices: list[tuple[int, int, int]],
    *,
    lit_left: bool = True,
    furrow_offset: int = 0,
) -> None:
    """Sculpt a massive gnarled 3/4 trunk, root, or bough from `(x_left, y, width)` rows."""
    for idx, (x, y, w) in enumerate(slices):
        band = (idx + furrow_offset) // 4
        for dx in range(w):
            frac = dx / float(max(1, w - 1))
            if w <= 3:
                t = (3 if lit_left else 2) if dx == 0 else (0 if dx == w - 1 else 2)
            else:
                if dx == 0:
                    t = 3 if (lit_left and (idx + furrow_offset) % 6 != 5) else 2
                elif dx == w - 1:
                    t = 0
                elif frac < 0.30:
                    t = 3 if (lit_left and (band + dx) % 2 == 0) else 2
                elif frac < 0.62:
                    # Contiguous 4px-tall vertical bark plates separated by deep bark furrows
                    if dx == (w // 2 - 1 + (band % 2)) and (idx + furrow_offset) % 5 != 0:
                        t = 1
                    else:
                        t = 2
                elif frac < 0.84:
                    t = 1 if (band + dx) % 3 != 0 else 0
                else:
                    t = 0 if (idx + furrow_offset) % 4 != 0 else 1
            c.P(x + dx, y, "bark", t)


def slate_boulder(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    moss_cap: bool = True,
    bright_top: bool = True,
    seed: int = 7,
) -> None:
    """Sculpt a 3/4 mossy slate boulder with a clear 35-45% top plane & faceted front wall."""
    pad(c, x + 1, y + top_h, max(3, w - 2), front_h, "stone", 1, notch=12)
    pad(c, x + w // 2, y + top_h, max(2, w - w // 2 - 1), front_h, "stone", 0, notch=8)
    pad(c, x + 1, y + top_h + max(1, front_h - 2), max(3, w - 2), min(2, front_h), "stone", 0, notch=12)
    pad(c, x, y + top_h - 1, max(3, w // 2), max(2, front_h - 1), "stone", 2, notch=4)

    # Clear 3/4 top plane with subtle 3px cluster stone grain
    c.F(
        x + 1,
        y,
        max(3, w - 2),
        top_h,
        lambda wx, wy, lx, ly: tex_cluster(wx, wy, "stone", 3, s=seed, scale=3, amt=0.22),
    )
    if bright_top:
        pad(c, x + 1, y, max(2, (w * 3) // 5), max(2, top_h - 1), "stone", 4, notch=1)
    c.HL(x + 2, y + top_h - 1, max(2, w // 2), "stone", 4 if bright_top else 3)
    if front_h >= 3:
        c.HL(x + w // 3, y + top_h, max(2, w // 2), "stone", 0)

    if moss_cap and w >= 7:
        mw = max(3, w // 2)
        pad(c, x + 1, y, mw, max(2, top_h // 2 + 1), "moss", 3, notch=1)
        pad(c, x + 2, y, max(2, mw - 2), 2, "moss", 4, notch=0)
        if mw >= 5:
            c.HL(x + 2, y, 2, "moss", 5)


def fern_clump(c: MaterialCanvas, cx: int, cy: int, *, large: bool = False) -> None:
    """Sculpt a 3/4 radiating woodland fern rosette with arched 2-3px serrated fronds."""
    reach = 6 if large else 4
    pad(c, cx - 3, cy - 1, 7, 3, "moss", 0, notch=12)
    blades = [
        ([-1, -2, -4, -5, -7, -8][:reach], [-1, -2, -3, -4, -4, -3][:reach], True),
        ([1, 2, 4, 5, 6, 7][:reach], [-1, -2, -3, -4, -3, -2][:reach], False),
        ([-2, -4, -6, -7, -9, -10][:reach], [0, -1, -1, 0, 1, 2][:reach], True),
        ([2, 4, 6, 7, 9, 10][:reach], [0, -1, -1, 0, 1, 2][:reach], False),
        ([-1, -3, -4, -6, -7][: max(3, reach - 1)], [1, 2, 3, 3, 4][: max(3, reach - 1)], True),
        ([1, 3, 4, 6, 7][: max(3, reach - 1)], [1, 2, 3, 3, 4][: max(3, reach - 1)], False),
    ]
    for dxs, dys, sun in blades:
        for idx, (dx, dy) in enumerate(zip(dxs, dys)):
            px, py = cx + dx, cy + dy
            c.R(px, py + 1, 2, 1, "moss", 1 if sun else 0)
            bw = 3 if idx < len(dxs) - 1 else 2
            tone = (5 if idx < 2 else 4) if sun else (4 if idx == 0 else 3 if idx < 3 else 2)
            c.R(px - (1 if dx < 0 else 0), py, bw, 2 if idx < 2 else 1, "moss", tone)
    c.R(cx - 1, cy - 1, 3, 2, "moss", 5)


def bracket_fungi(c: MaterialCanvas, x: int, y: int, *, flip: bool = False) -> None:
    """Sculpt tiered 3/4 shelf bracket fungi (3-5px wide caps with bright pore rim & amber top)."""
    ox = -2 if flip else 0
    # Upper shelf cap (5x3 with 3/4 top plane)
    c.R(x + ox, y, 5, 2, "fungi", 2)
    c.R(x + ox + (1 if flip else 0), y, 3, 1, "fungi", 3)
    c.R(x + ox + 1, y + 2, 4, 1, "fungi", 0)
    # Lower offset shelf cap (4x3)
    c.R(x + ox + (2 if not flip else -1), y + 3, 4, 2, "fungi", 1)
    c.R(x + ox + (2 if not flip else 0), y + 3, 3, 1, "fungi", 3)
    c.R(x + ox + (2 if not flip else -1), y + 5, 3, 1, "fungi", 0)


def draw_elder_twin_bridge() -> None:
    """bd-eco-elder-twin-bridge (96x80, 6x5): Two massive 3/4 ancient trunks joined by a living bridge limb."""
    c = MaterialCanvas(96, 80, RAMPS)

    # ── 1. Back-Right Matriarch Trunk & Anchored Slate Ledge (Staggered HIGHER in 3/4 Y-depth: base y=69) ──
    slate_boulder(c, 72, 58, 15, 5, 6, moss_cap=True, bright_top=True, seed=13)
    slate_boulder(c, 53, 60, 11, 4, 5, moss_cap=True, bright_top=False, seed=19)

    # Massive Back-Right Trunk rising from y=69 up into upper boughs y=32 (12-16px wide, leaning gently left)
    right_trunk: list[tuple[int, int, int]] = []
    for y in range(32, 70):
        dy = y - 32
        lean = (37 - dy) // 9  # leans slightly inward toward the bridge crown
        flare = max(0, dy - 29)
        x_left = 61 + lean - flare // 2
        width = 12 + (1 if dy > 16 else 0) + flare
        right_trunk.append((x_left, y, width))
    bark_slices(c, right_trunk, lit_left=True, furrow_offset=3)

    # Deep ancient bark furrow & mossy bark pocket on Back-Right Matriarch Trunk
    c.R(67, 45, 2, 16, "bark", 0)
    c.R(65, 47, 2, 11, "bark", 3)
    c.R(70, 52, 2, 13, "bark", 0)
    pad(c, 63, 60, 5, 3, "moss", 3, notch=2)
    c.R(64, 60, 3, 2, "moss", 4)

    # Chunky 3-5px sprawling root claws of Back-Right Trunk gripping stones & earth (y=64..70)
    bark_slices(c, [(58, 65, 5), (56, 66, 5), (55, 67, 5), (54, 68, 4), (54, 69, 3)], lit_left=True)
    bark_slices(c, [(65, 67, 5), (65, 68, 6), (64, 69, 6), (64, 70, 5)], lit_left=True)
    bark_slices(c, [(73, 63, 4), (75, 64, 4), (76, 65, 5), (78, 66, 4), (79, 67, 4)], lit_left=False)

    # Upper diverging primary boughs of Back-Right Trunk (continuous 5-6px rows tucking cleanly into canopy!)
    bark_slices(
        c,
        [(61, 38, 5), (60, 37, 5), (59, 36, 5), (58, 35, 5), (57, 34, 5), (56, 33, 5), (55, 32, 5)],
        lit_left=True,
    )
    bark_slices(
        c,
        [(69, 36, 5), (70, 35, 5), (71, 34, 5), (72, 33, 5), (73, 32, 5), (74, 31, 5)],
        lit_left=False,
    )

    # ── 2. Thick Horizontal Living Bridge Limb (연리지 Inosculated Bough, x=28..65, y=45..57) ──
    # Travels diagonally in 3/4 space from Front-Left graft (y=50..58) up-right to Back-Right graft (y=46..54)
    # Includes inner arch side-wall/soffit thickness and fused central graft burl!
    for x in range(28, 66):
        t_span = (x - 28) / 37.0
        # Gentle living arch curve + 3/4 depth rise from front-left (lower Y) to back-right (higher Y)
        arch_lift = int(round(3.2 * (1.0 - (2.0 * t_span - 1.0) ** 2)))
        y_top = int(round(50.5 - 3.5 * t_span)) - arch_lift
        # Swells thicker at both trunk graft collars and at the central fused burl (x=44..51)
        collar = 2 if (x < 34 or x > 59) else (2 if 44 <= x <= 51 else 0)
        thick = 8 + collar

        # 3/4 Top Plane of the living limb (2-3px bright sunlit bark ridge)
        c.P(x, y_top, "bark", 2 if x > 56 else 3)
        c.P(x, y_top + 1, "bark", 3)
        c.P(x, y_top + 2, "bark", 3 if (x // 3) % 2 == 0 else 2)

        # 3/4 Front Bark Wall (3-4px chunky horizontal living wood grain)
        for dy in range(3, thick - 2):
            grain_t = 2 if ((x + dy * 2) // 4) % 2 == 0 else 1
            if 45 <= x <= 50 and dy in (3, 4):
                grain_t = 3  # raised fused graft callus ridge
            c.P(x, y_top + dy, "bark", grain_t)

        # Shaded 2px Under-Arch Soffit Thickness (gives true 3D underside volume to the bridge!)
        c.P(x, y_top + thick - 2, "bark", 1 if x < 34 else 0)
        c.P(x, y_top + thick - 1, "bark", 0)

    # Inner right arch wall gusset where bridge grafts into Back-Right Matriarch (shows inner soffit depth)
    bark_slices(c, [(58, 52, 6), (59, 53, 6), (60, 54, 5), (61, 55, 5), (61, 56, 4)], lit_left=False)

    # Swirling 3D Fused Graft Burl (연리 마디) at center of bridge (x=44..51, y=45..53)
    pad(c, 44, 45, 8, 8, "bark", 2, notch=15)
    pad(c, 45, 45, 5, 3, "bark", 3, notch=1)
    c.R(45, 49, 6, 2, "bark", 1)
    c.R(46, 51, 5, 2, "bark", 0)
    c.R(47, 47, 3, 2, "bark", 1)

    # Lush Emerald Moss Saddle growing along the sunlit 3/4 top plane of the living bridge
    pad(c, 35, 45, 10, 3, "moss", 3, notch=3)
    c.R(36, 45, 7, 2, "moss", 4)
    c.R(37, 45, 4, 1, "moss", 5)
    pad(c, 50, 43, 9, 3, "moss", 3, notch=3)
    c.R(51, 43, 6, 2, "moss", 4)
    c.R(52, 43, 3, 1, "moss", 5)

    # Chunky 2-3px hanging moss/epiphyte beards drooping from the shaded bridge soffit (zero 1px noise)
    c.R(39, 53, 3, 3, "moss", 2)
    c.R(39, 53, 2, 2, "moss", 3)
    c.R(40, 56, 2, 2, "moss", 1)
    c.R(53, 51, 3, 3, "moss", 2)
    c.R(53, 51, 2, 2, "moss", 3)
    c.R(54, 54, 2, 3, "moss", 1)

    # ── 3. Front-Left Patriarch Trunk (Staggered FORWARD/LOWER in 3/4 Y-depth: base y=75) ──
    slate_boulder(c, 7, 64, 14, 5, 6, moss_cap=True, bright_top=True, seed=23)

    # Massive 14-18px ancient Patriarch Trunk rising from y=75 up into upper canopy forks y=33
    left_trunk: list[tuple[int, int, int]] = []
    for y in range(33, 75):
        dy = y - 33
        lean = -((41 - dy) // 12)
        flare = max(0, dy - 33)
        x_left = 19 + lean - (flare * 2) // 3
        width = 14 + (1 if dy > 18 else 0) + flare
        left_trunk.append((x_left, y, width))
    bark_slices(c, left_trunk, lit_left=True, furrow_offset=0)

    # Front-Left Bridge Graft Collar overlapping the front trunk's right flank seamlessly (x=27..35, y=48..58)
    pad(c, 27, 48, 8, 9, "bark", 2, notch=5)
    pad(c, 28, 48, 6, 3, "bark", 3, notch=1)
    c.R(29, 55, 6, 3, "bark", 1)
    c.R(31, 57, 5, 2, "bark", 0)

    # Ancient Dark Heartwood Hollow & Gnarled Lip Rim on Front-Left Patriarch (x=23..29, y=56..64)
    pad(c, 22, 55, 8, 10, "bark", 1, notch=15)
    pad(c, 24, 57, 4, 7, "bark", 0, notch=3)  # deep interior cavity
    c.VL(23, 56, 7, "bark", 2)                 # inner left wall thickness
    c.HL(23, 64, 5, "bark", 3)                 # sunlit bottom hollow lip bevel!
    c.VL(21, 54, 10, "bark", 3)                # sunlit outer bark ridge

    # Massive 3/4 Buttress Root Claws of Front-Left Patriarch (y=69..76)
    bark_slices(c, [(15, 69, 6), (13, 70, 6), (12, 71, 6), (11, 72, 5), (10, 73, 5), (10, 74, 4)], lit_left=True)
    bark_slices(c, [(22, 71, 6), (22, 72, 7), (21, 73, 7), (21, 74, 6), (21, 75, 5)], lit_left=True)
    bark_slices(c, [(30, 70, 5), (32, 71, 5), (33, 72, 6), (35, 73, 5), (36, 74, 4)], lit_left=False)
    pad(c, 18, 66, 6, 4, "moss", 3, notch=3)
    c.R(19, 66, 4, 2, "moss", 4)

    # Upper diverging boughs of Front-Left Patriarch (continuous 5-6px rows rising cleanly into grand canopy!)
    bark_slices(
        c,
        [(18, 38, 5), (17, 37, 5), (16, 36, 5), (15, 35, 5), (14, 34, 5), (13, 33, 5)],
        lit_left=True,
    )
    bark_slices(
        c,
        [(27, 40, 5), (28, 39, 5), (29, 38, 5), (30, 37, 5), (31, 36, 5), (32, 35, 5), (33, 34, 5), (34, 33, 5)],
        lit_left=True,
    )

    # ── 4. Grand Multi-Lobed United Thousand-Year Canopy (9 Overlapping 3D Clay Keyaki Lobes, y=2..43) ──
    # Back/lower skirt lobes first -> mid billowing shoulders -> towering sunlit twin-united crown!
    canopy_lobes = [
        # Lower shaded back & flank boughs (frame upper trunks while keeping bridge arch y=44..74 clear!)
        (70, 22, 23, 19, False, True, 2),   # Lobe 1: Far-right lower bough
        (34, 23, 25, 17, False, True, 1),   # Lobe 2: Central under-crown bridge shelter bough
        (3, 23, 23, 19, True, True, 0),     # Lobe 3: Far-left lower bough
        # Mid-tier expansive lateral shoulders
        (55, 13, 28, 21, True, True, 0),    # Lobe 4: Right matriarch mid-crown mass
        (12, 13, 27, 21, True, True, 2),    # Lobe 5: Left patriarch mid-crown mass
        (33, 14, 28, 20, True, True, 1),    # Lobe 6: Central heart union mass
        # Upper sunlit towering domes (45-deg top-left open chartreuse crowns, zero dark outline rings)
        (50, 4, 25, 18, True, False, 2),    # Lobe 7: Upper-right dome
        (18, 4, 25, 18, True, False, 1),    # Lobe 8: Upper-left dome
        (32, 1, 27, 18, True, False, 0),    # Lobe 9: Supreme central thousand-year apex crown
    ]
    for lx, ly, lw, lh, bc, db, var in canopy_lobes:
        oak_lobe(c, lx, ly, lw, lh, bright_crown=bc, deep_base=db, variant=var)

    # Intentional upper-bough bark peek-through glimpses inside the deep canopy pockets
    c.R(34, 28, 3, 4, "bark", 2)
    c.VL(37, 28, 4, "bark", 0)
    c.R(56, 27, 3, 4, "bark", 1)
    c.VL(58, 27, 4, "bark", 0)

    # Deep 2-3px under-canopy cast shadow across both upper trunks right where they emerge from foliage
    for y in range(34, 46):
        for x in range(14, 78):
            g = c.get(x, y)
            up = c.get(x, y - 1)
            if g and g[0] == "bark" and up and up[0] == "foliage":
                c.P(x, y, "bark", 0)
                if c.get(x, y + 1) and c.get(x, y + 1)[0] == "bark":
                    c.P(x, y + 1, "bark", 0)
                if c.get(x, y + 2) and c.get(x, y + 2)[0] == "bark":
                    c.P(x, y + 2, "bark", 1 if x < 26 or (58 < x < 66) else 0)

    # ── 5. Woodland Ecosystem Accents: Bracket Fungi, Mossy Stones, Ferns & Forest Blooms ──
    bracket_fungi(c, 32, 60, flip=False)
    bracket_fungi(c, 60, 57, flip=True)

    # Low foreground mossy slate anchor boulder on right root flank (staggered y=65..72)
    slate_boulder(c, 77, 64, 12, 4, 5, moss_cap=True, bright_top=True, seed=31)

    # Radiating 3/4 fern thickets & mossy shrubs tucked beside each staggered trunk base (leaving arch open!)
    fern_clump(c, 10, 71, large=True)
    fern_clump(c, 37, 72, large=False)
    fern_clump(c, 55, 67, large=False)
    fern_clump(c, 84, 68, large=True)

    # Contiguous 2-3px woodland violet-blue blooms at the twin root shrines (zero 1px speckles)
    c.R(15, 73, 3, 2, "bloom", 1)
    c.R(15, 72, 2, 2, "bloom", 2)
    c.R(16, 73, 2, 1, "bloom", 3)

    c.R(74, 68, 3, 2, "bloom", 1)
    c.R(74, 67, 2, 2, "bloom", 2)
    c.R(75, 68, 2, 1, "bloom", 3)

    # ── 6. Grounded 2px Opaque Contact Shadows under Each Staggered Trunk Base (Arch Stays Open!) ──
    c.foot_shadow(4, 74, 36, h=2, mat="foliage", t=0)
    c.foot_shadow(10, 75, 29, h=2, mat="bark", t=0)
    c.foot_shadow(52, 69, 38, h=2, mat="foliage", t=0)
    c.foot_shadow(54, 70, 34, h=2, mat="bark", t=0)

    out_path = OUT_DIR / "bd-eco-elder-twin-bridge.png"
    c.save(out_path)


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_elder_twin_bridge()
